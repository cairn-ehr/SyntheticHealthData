"""Encounters and observations (issues 20 and 27), against [blood_pressure] and [encounters]."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec, parameters
from synthetichealthdata.cohort.visits import blood_pressure

SPEC = CohortSpec(seed=6, patients=3000, child_share=0.0)


@pytest.fixture(scope="module")
def cohort():  # type: ignore[no-untyped-def]
    return draw_cohort(SPEC)


def _pressures(record):  # type: ignore[no-untyped-def]
    return [o for o in record.observations if o.kind == "blood_pressure"]


def test_treated_blood_pressure_is_controlled_as_often_as_in_australia(cohort) -> None:  # type: ignore[no-untyped-def]
    cfg = parameters()["blood_pressure"]
    lowering = set(cfg["classes"])
    latest = [
        o
        for r in cohort
        if r.has("hypertension")
        for o in _pressures(r)[-1:]
        if {m.drug_class for m in r.taking(o.taken.date())} & lowering
    ]
    controlled = sum(o.value < 140 and o.value2 < 90 for o in latest) / len(latest)
    assert controlled == pytest.approx(cfg["target_treated_controlled"], abs=0.05)
    # May Measurement Month Australia 2019: 135.1 mmHg systolic on antihypertensives.
    assert sum(o.value for o in latest) / len(latest) == pytest.approx(135, abs=4)
    for o in latest:
        assert o.value2 <= o.value - 20 and o.unit == "mm[Hg]"


def test_blood_pressure_follows_the_medicines_taken(cohort) -> None:  # type: ignore[no-untyped-def]
    lowering = set(parameters()["blood_pressure"]["classes"])
    by_count: dict[int, list[float]] = {}
    for r in cohort:
        if r.has("hypertension"):
            for o in _pressures(r)[-1:]:
                n = len({m.drug_class for m in r.taking(o.taken.date())} & lowering)
                by_count.setdefault(min(n, 2), []).append(o.value)
    means = {n: sum(v) / len(v) for n, v in by_count.items()}
    assert means[0] > means[1] + 5 > means[2] + 10
    without = [o.value for r in cohort if not r.has("hypertension") for o in _pressures(r)[-1:]]
    assert sum(without) / len(without) < means[1]


def test_a_medicine_started_at_a_visit_has_not_lowered_its_reading(cohort) -> None:  # type: ignore[no-untyped-def]
    """The reading of the day a medicine starts is the one it was started on."""
    cfg = parameters()["blood_pressure"]
    drawn = next(r for r in cohort if any(m.drug_class in cfg["classes"] for m in r.medications))
    entry = next(m for m in drawn.medications if m.drug_class in cfg["classes"])
    day = SPEC.as_of - timedelta(days=30)
    record = replace(drawn, medications=(replace(entry, started=day, stopped=None),))

    def mean(on: date) -> float:
        rng = random.Random(1)  # the same draws for each day: only the medicine differs
        return sum(blood_pressure(record, on, rng, cfg)[0] for _ in range(200)) / 200

    assert mean(day) == mean(day - timedelta(days=1))
    assert mean(day) > mean(day + timedelta(days=1)) + 5


def test_a_note_states_the_reading_of_its_own_visit(cohort) -> None:  # type: ignore[no-untyped-def]
    notes = 0
    for r in cohort:
        visits = {v.id: v for v in r.encounters}
        for d in r.documents:
            if d.kind != "progress_note":
                continue
            notes += 1
            (visit,) = [v for v in r.encounters if v.document_id == d.id]
            assert visit.when == d.written and visit.clinician == r.gp
            # The note of an ECG says what the patient came with (fibrillation_notes.py).
            ecg = d.facts.get("visit") if "-NOTE-AF" in d.id else None
            assert visit.reason == (ecg or "results review"), d.id
            assert visit.mode == "in_person"
            pressure = next(
                o for o in r.observations if o.document_id == d.id and o.kind == "blood_pressure"
            )
            pulse = next(
                o for o in r.observations if o.document_id == d.id and o.kind == "heart_rate"
            )
            assert d.facts["bp"] == f"{pressure.value:g}/{pressure.value2:g}"
            assert f"BP {d.facts['bp']}, HR {pulse.value:g}" in d.text
            assert pressure.encounter_id == visit.id
            at_target = "BP at target." in d.text
            if r.has("hypertension") and d.id.endswith("-NOTE-1"):
                assert at_target == (pressure.value < 140 and pressure.value2 < 90)
        for o in r.observations:
            assert o.encounter_id is None or o.encounter_id in visits
    assert notes > 2000


def test_visits_come_as_often_as_medicare_counts_and_stop_at_death(cohort) -> None:  # type: ignore[no-untyped-def]
    cfg = parameters()["encounters"]
    alive = [r for r in cohort if not r.person.death_date]
    years = SPEC.history_years
    for low, high, index in ((25, 34, 2), (65, 74, 6), (75, 84, 7)):
        group = [r for r in alive if low <= r.person.age_on(SPEC.as_of) <= high]
        per_year = sum(len(r.encounters) for r in group) / len(group) / years
        assert per_year == pytest.approx(cfg["per_year"][index], rel=0.2), (low, per_year)
    modes = Counter(v.mode for r in cohort for v in r.encounters if v.reason == "consultation")
    assert modes["telehealth"] / sum(modes.values()) == pytest.approx(cfg["telehealth"], abs=0.02)
    for r in cohort:
        end = r.person.death_date or SPEC.as_of
        assert all(v.when.date() <= end for v in r.encounters)
        assert [v.when for v in r.encounters] == sorted(v.when for v in r.encounters)
        assert len({v.id for v in r.encounters}) == len(r.encounters)
        # Each routine collection was requested at a visit on or before the day.
        asked = [v.when for v in r.encounters if v.reason == "pathology request"]
        for e in r.episodes:
            if "routine monitoring" in e.reasons:
                assert any(
                    timedelta(0) <= e.collected - when <= timedelta(days=11) for when in asked
                ), e.id
        # No reading is taken by telehealth.
        remote = {v.id for v in r.encounters if v.mode == "telehealth"}
        assert not any(o.encounter_id in remote for o in r.observations)
    # A practice with several GPs: most visits are with the usual one, not all.
    usual = Counter(v.clinician == r.gp for r in cohort for v in r.encounters)
    assert 0.75 < usual[True] / sum(usual.values()) < 0.95


def test_the_kind_of_heart_failure_is_in_the_record_and_the_echo_reports_it(cohort) -> None:  # type: ignore[no-untyped-def]
    cfg = parameters()["conditions"]["heart_failure"]
    failing = [r for r in cohort if r.has("heart_failure")]
    reduced = sum(bool(r.heart_failure_reduced) for r in failing) / len(failing)
    assert reduced == pytest.approx(cfg["reduced_share"], abs=0.15)
    echoes = 0
    for r in cohort:
        if not r.has("heart_failure"):
            assert r.heart_failure_reduced is None and r.lvef is None
            continue
        low, high = cfg["lvef_reduced" if r.heart_failure_reduced else "lvef_preserved"]
        assert low <= r.lvef <= high
        for d in r.documents:
            if d.kind == "imaging_report" and "lvef" in d.facts:
                echoes += 1
                assert d.facts["lvef"] == r.lvef and d.facts["reduced"] == r.heart_failure_reduced
                assert f"LVEF {r.lvef}%" in d.text
                # A new atrial fibrillation brings a second one.
                measured = [o for o in r.observations if o.document_id == d.id]
                assert [(o.kind, o.value) for o in measured] == [("lvef", r.lvef)]
    assert echoes > 20
