"""The tests a GP adds to a routine collection (issue 27): thyroid function, iron studies,
vitamin D, vitamin B12, CRP and PSA."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.extras import draw_extras, measure_extras
from synthetichealthdata.cohort.hl7 import encode_episode
from synthetichealthdata.cohort.hl7_codes import LOINC
from synthetichealthdata.cohort.model import PatientRecord, Result
from synthetichealthdata.cohort.monitoring import _collection_times, albuminuria
from synthetichealthdata.cohort.note_plans import result_plans
from synthetichealthdata.cohort.panels import PANELS, REQUESTED
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters, stream

SPEC = CohortSpec(seed=9, patients=2500, child_share=0.0)
ADDED = {a for code in REQUESTED for a in PANELS[code][2]}


@pytest.fixture(scope="module")
def drawn() -> list[tuple[PatientRecord, Baseline]]:
    return [draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1)]


def _results(record: PatientRecord):  # type: ignore[no-untyped-def]
    for e in record.episodes:
        for p in e.panels:
            for x in p.results:
                yield e, p, x


def test_every_added_test_is_coded_and_has_a_request_rule() -> None:
    assert set(REQUESTED) == set(parameters()["requests"])
    for analyte in ADDED:
        assert analyte in ANALYTES and analyte in LOINC
    # One LOINC code for one analyte.
    assert len(set(LOINC.values())) == len(LOINC)
    for rule in parameters()["requests"].values():
        assert len(rule["female"]) == len(rule["male"]) == 4 and rule["reason"]
    assert parameters()["requests"]["PSA"]["female"] == [0.0] * 4


def test_added_tests_ride_on_routine_collections_and_change_nothing_else(drawn) -> None:  # type: ignore[no-untyped-def]
    """No collection is created for them, and a collection's other results are those it
    would have had without them."""
    history_start = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
    seen = 0
    for record, baseline in drawn[:300]:
        if baseline.diabetes or baseline.kidney or baseline.fibrillation:
            continue  # its collections follow the course of a condition found in the history
        end = record.person.death_date or SPEC.as_of
        plain = list(
            _collection_times(
                stream(SPEC.seed, "tests", record.person.id),
                replace(record, episodes=()),
                history_start,
                end,
                albuminuria(record, baseline, history_start),
            )
        )
        assert [d for d, _, _, _ in plain] == [e.collected.date() for e in record.episodes]
        for (_, panels, _, _), e in zip(plain, record.episodes, strict=True):
            codes = [p.code for p in e.panels]
            assert [c for c in codes if c not in REQUESTED] == list(panels)
            if set(codes) & set(REQUESTED):
                seen += 1
                assert "routine monitoring" in e.reasons
    assert seen > 100


def test_people_are_tested_at_about_the_yearly_rates(drawn) -> None:  # type: ignore[no-untyped-def]
    last_year = SPEC.as_of - timedelta(days=365)
    tested: Counter[tuple[str, str]] = Counter()
    people = Counter(r.person.sex for r, _ in drawn)
    for r, _ in drawn:
        codes = {p.code for e, p, _ in _results(r) if e.collected.date() >= last_year}
        tested.update((code, r.person.sex) for code in codes & set(REQUESTED))
    share = {k: n / people[k[1]] for k, n in tested.items()}
    # Research note, section 6.2: thyroid function in about a quarter of adults a year, more
    # in women; iron studies a fifth; vitamin D 19% of women and 10% of men.
    assert share["TFT", "female"] == pytest.approx(0.33, abs=0.06)
    assert share["TFT", "female"] > share["TFT", "male"]
    assert share["IRON", "female"] == pytest.approx(0.20, abs=0.05)
    assert share["VITD", "female"] == pytest.approx(0.20, abs=0.05)
    assert share["VITD", "male"] == pytest.approx(0.10, abs=0.04)
    assert ("PSA", "female") not in share and 0.06 < share["PSA", "male"] < 0.18
    # A patient on levothyroxine has a TSH every year.
    for r, _ in drawn:
        on_it = [m for m in r.medications if m.drug_class == "levothyroxine"]
        long_on = [
            m for m in on_it if m.started < last_year - timedelta(days=400) and not m.stopped
        ]
        routine = [e for e in r.episodes if e.collected.date() >= last_year]
        if long_on and routine and r.person.death_date is None:
            assert any(p.code == "TFT" for e in routine for p in e.panels), r.person.id


def test_results_fall_outside_their_intervals_about_as_often_as_in_practice(drawn) -> None:  # type: ignore[no-untyped-def]
    flags: dict[str, Counter[str]] = {}
    for r, _ in drawn:
        for e, _, x in _results(r):
            if x.analyte not in ADDED:
                continue
            day = e.collected.date()
            group = x.analyte
            if x.analyte == "tsh":
                treated = any(m.drug_class == "levothyroxine" for m in r.taking(day))
                group = "tsh treated" if treated else "tsh"
            if x.analyte == "ferritin":
                young = r.person.sex == "female" and r.person.age_on(day) < 50
                group = "ferritin women under 50" if young else "ferritin others"
            flags.setdefault(group, Counter())[x.flag] += 1

    def share(group: str, *which: str) -> float:
        return sum(flags[group][f] for f in which) / sum(flags[group].values())

    # A quarter of people on levothyroxine had a TSH outside the interval (Empson 2007).
    assert share("tsh treated", "L", "H") == pytest.approx(0.25, abs=0.07)
    assert share("tsh", "H") < 0.12
    # 23% of adults were vitamin D deficient (ABS, 2011-12).
    assert share("vitamin_d", "L") == pytest.approx(0.23, abs=0.05)
    assert share("ferritin women under 50", "L") > 4 * share("ferritin others", "L")
    # The age-related limits are 95th percentiles.
    assert share("psa", "H") == pytest.approx(0.05, abs=0.04)
    assert share("crp", "H") == pytest.approx(0.10, abs=0.05)


def test_free_t4_is_reported_only_with_thyroid_disease_or_an_abnormal_tsh(drawn) -> None:  # type: ignore[no-untyped-def]
    with_ft4 = without = 0
    for r, _ in drawn:
        for e in r.episodes:
            for p in e.panels:
                if p.code != "TFT":
                    continue
                found = {x.analyte: x for x in p.results}
                assert "tsh" in found
                known = any(
                    c.concept == "hypothyroidism" and c.onset <= e.collected.date()
                    for c in r.conditions
                )
                expected = known or found["tsh"].flag != "N"
                assert ("ft4" in found) == expected, r.person.id
                with_ft4 += "ft4" in found
                without += "ft4" not in found
    assert with_ft4 > 50 and without > 200


def test_iron_studies_agree_with_each_other_and_psa_is_for_men(drawn) -> None:  # type: ignore[no-untyped-def]
    panels = 0
    for r, _ in drawn:
        for e in r.episodes:
            for p in e.panels:
                found = {x.analyte: x.value for x in p.results}
                if p.code == "PSA":
                    assert r.person.sex == "male"
                if p.code != "IRON":
                    continue
                panels += 1
                saturation = 100 * found["iron"] / (found["transferrin"] * 25.1)
                assert found["transferrin_saturation"] == pytest.approx(saturation, abs=0.51)
                if found["ferritin"] < 12:
                    assert found["transferrin_saturation"] < 25
    assert panels > 300


def test_metformin_lowers_b12_and_levothyroxine_settles_tsh() -> None:
    record = next(
        r
        for i in range(1, 400)
        for r, _ in [draw_patient(CohortSpec(seed=9, patients=400, child_share=0.0), i)]
        if r.person.sex == "female" and not r.medications
    )
    effects = parameters()["effects"]
    extras = replace(draw_extras(random.Random(1), "female", 60), tsh_z=0.0)
    day = date(2026, 6, 1)

    def mean(analyte: str, record: PatientRecord) -> float:
        rng = random.Random(3)
        values = [
            measure_extras(record, extras, date(2024, 1, 1), day, (analyte,), effects, rng)[0].value
            for _ in range(300)
        ]
        return sum(values) / len(values)

    from synthetichealthdata.cohort.model import ConditionEntry, MedicationEntry

    metformin = MedicationEntry("metformin", "metformin", ("metformin",), date(2020, 1, 1))
    assert mean("b12", replace(record, medications=(metformin,))) == pytest.approx(
        0.81 * mean("b12", record), rel=0.03
    )
    hypothyroid = replace(
        record,
        conditions=(ConditionEntry("hypothyroidism", "Hypothyroidism", None, date(2015, 1, 1)),),
    )
    thyroxine = MedicationEntry("levothyroxine", "levothyroxine", ("levothyroxine",), day)
    assert mean("tsh", hypothyroid) == pytest.approx(7.0, rel=0.1)
    # Six weeks after it starts TSH has settled.
    started = replace(thyroxine, started=day - timedelta(days=50))
    assert mean("tsh", replace(hypothyroid, medications=(started,))) == pytest.approx(1.8, rel=0.1)
    just = replace(thyroxine, started=day - timedelta(days=7))
    assert 4.0 < mean("tsh", replace(hypothyroid, medications=(just,))) < 7.0
    assert mean("tsh", record) == pytest.approx(1.5, rel=0.1)
    # No PSA for a woman, whatever is asked.
    assert (
        measure_extras(record, extras, date(2024, 1, 1), day, ("psa",), effects, random.Random(1))
        == ()
    )


def test_messages_carry_the_added_tests_with_their_codes_and_units(drawn) -> None:  # type: ignore[no-untyped-def]
    r, e = next(
        (r, e) for r, _ in drawn for e in r.episodes if any(p.code == "IRON" for p in e.panels)
    )
    message = encode_episode(r, e)
    assert "2276-4^Ferritin^LN" in message and "^ug/L^UCUM" in message
    assert "14801-5^Transferrin saturation^LN" in message
    r, e = next(
        (r, e) for r, _ in drawn for e in r.episodes if any(p.code == "TFT" for p in e.panels)
    )
    assert "3016-3^TSH^LN" in encode_episode(r, e) and "m[IU]/L" in encode_episode(r, e)


def test_the_review_quotes_recent_added_tests_and_acts_on_abnormal_ones(drawn) -> None:  # type: ignore[no-untyped-def]
    quoted = acted = thyroid = 0
    for r, _ in drawn:
        note = next((d for d in r.documents if d.id.endswith("-NOTE-1")), None)
        if note is None:
            continue
        day = note.written.date()
        latest = {x.analyte: (x, e) for e, _, x in _results(r) if e.collected.date() <= day}
        for analyte, label in (("ferritin", "ferritin"), ("vitamin_d", "vitamin D")):
            recent = analyte in latest and latest[analyte][1].collected.date() >= day - timedelta(
                days=365
            )
            assert (analyte in note.facts["results"]) == recent, r.person.id
            assert (f"; {label} " in note.text) == recent
            quoted += recent
        if "ferritin" in note.facts["results"] and latest["ferritin"][0].flag == "L":
            acted += 1
            [line] = [x for x in note.facts["plan"] if x.startswith("Ferritin low")]
            referred = r.person.sex == "male" or r.person.age_on(day) >= 50
            assert ("gastroscopy and colonoscopy" in line) == referred
        if "tsh" in note.facts["results"] and any(
            m.drug_class == "levothyroxine" for m in r.taking(day)
        ):
            thyroid += 1
            [line] = [x for x in note.facts["plan"] if x.startswith("Hypothyroidism:")]
            in_range = latest["tsh"][0].flag == "N"
            assert ("TSH in range" in line) == in_range and "clinically euthyroid" not in line
    assert quoted > 100 and acted > 5 and thyroid > 20
    # A specialist's letter does not quote them.
    letters = [d for r, _ in drawn for d in r.documents if d.kind == "specialist_letter"]
    assert letters and not any("ferritin" in d.text for d in letters)


def test_a_raised_psa_and_a_low_tsh_have_their_plan_lines(drawn) -> None:  # type: ignore[no-untyped-def]
    man = next(r for r, _ in drawn if r.person.sex == "male" and not r.has("hypothyroidism"))
    recent = {
        "psa": Result("psa", 9.2, "ug/L", None, 4.5, "H"),
        "tsh": Result("tsh", 0.05, "m[IU]/L", 0.4, 4.0, "L"),
        "vitamin_d": Result("vitamin_d", 31, "nmol/L", 50, None, "L"),
    }
    plans = result_plans(man, SPEC.as_of, recent)
    assert any(x.startswith("PSA above the range for age") for x in plans)
    assert any(x.startswith("TSH below range, no thyroid disease recorded") for x in plans)
    assert "Vitamin D low: supplement advised." in plans
    assert result_plans(man, SPEC.as_of, {}) == []
