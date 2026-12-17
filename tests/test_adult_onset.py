"""Type 2 diabetes that begins during an adult's history (issue 20): the maintainer's rulings
of 2026-12-17 (docs/superpowers/specs/2026-12-16-adult-onset-diabetes-design.md), held over a
cohort with enough new patients to show the rare courses."""

from __future__ import annotations

import random
from collections import Counter
from datetime import date, timedelta
from statistics import mean

import pytest

from synthetichealthdata.cohort import adult_onset
from synthetichealthdata.cohort.adult_onset import Course
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord, Result
from synthetichealthdata.cohort.physiology import HBA1C_EFFECTS
from synthetichealthdata.cohort.prevalence import marginal
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, _band, parameters

SPEC = CohortSpec(seed=4, patients=9000, child_share=0.0)
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
CFG = parameters()["onset"]["type_2_diabetes"]
LOWERING = set(parameters()["effects"]["hba1c"]) | set(HBA1C_EFFECTS)

Drawn = list[tuple[PatientRecord, Course | None]]


@pytest.fixture(scope="module")
def everyone() -> Drawn:
    return [
        (r, b.diabetes)
        for r, b in (draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1))
        if r.has("type_2_diabetes") or b.diabetes is not None
    ]


@pytest.fixture(scope="module")
def new(everyone: Drawn) -> list[tuple[PatientRecord, Course]]:
    """The patients whose diabetes is found during the history, diagnosed in it or not."""
    return [(r, c) for r, c in everyone if c is not None]


def _onset(r: PatientRecord) -> date | None:
    return next((c.onset for c in r.conditions if c.concept == "type_2_diabetes"), None)


def _resolved(r: PatientRecord) -> date | None:
    return next((c.resolved for c in r.conditions if c.concept == "type_2_diabetes"), None)


def _results(e: Episode) -> dict[str, Result]:
    return {x.analyte: x for p in e.panels for x in p.results}


def _hba1c(r: PatientRecord) -> list[tuple[date, float, Episode]]:
    return [
        (e.collected.date(), _results(e)["hba1c_ifcc"].value, e)
        for e in r.episodes
        if "hba1c_ifcc" in _results(e)
    ]


def _sound(e: Episode) -> bool:
    found = _results(e)
    return all(not found[a].flag.startswith("L") for a in ("haemoglobin", "ferritin"))


def _notes(r: PatientRecord, c: Course) -> list[Document]:
    return [d for d in r.documents if "-NOTE-DM" in d.id]


def test_the_chance_is_the_rate_at_risk_over_the_people_who_have_it() -> None:
    # Men of 65 to 69: 6.1 per 1,000 at risk a year, against the prevalence at 65 to 74.
    p = marginal("type_2_diabetes", "male", _band(67))
    expected = 3 * 0.0061 * (1 - p) / p
    assert adult_onset.chance(67, "male", 3.0, p, CFG) == pytest.approx(expected)
    assert adult_onset.chance(30, "male", 3.0, 0.0001, CFG) == 1.0


def test_the_share_newly_diagnosed_is_the_published_one(everyone: Drawn) -> None:
    expected = variance = 0.0
    for r, _ in everyone:
        end = r.person.death_date or SPEC.as_of
        age = r.person.age_on(SPEC.as_of)
        prevalence = marginal("type_2_diabetes", r.person.sex, _band(age))
        years = (end - START).days / 365.25
        p = adult_onset.chance(age, r.person.sex, years, prevalence, CFG)
        expected += p
        variance += p * (1 - p)
    found = sum(c is not None for _, c in everyone)
    assert abs(found - expected) < 3 * variance**0.5, (found, expected)
    assert found > 50


def test_nothing_treats_the_patient_as_diabetic_before_the_diagnosis(
    new: list[tuple[PatientRecord, Course]],
) -> None:
    diagnosed = open_ = 0
    for r, c in new:
        onset = _onset(r)
        assert onset == c.diagnosed
        known = onset or date.max
        diagnosed += onset is not None
        open_ += onset is None
        assert known == date.max or START <= known < (r.person.death_date or SPEC.as_of)
        for e in r.episodes:
            assert "diabetes review" not in e.reasons or e.collected.date() >= known
        for m in r.medications:
            if m.drug_class in LOWERING - {"sglt2_inhibitor"}:  # also for heart and kidney
                assert m.started >= known, (r.person.id, m.drug)
        for d in r.documents:
            if d.written.date() < known:
                assert "Type 2 diabetes" not in d.facts.get("problems", []), d.id
                assert not any("ype 2 diabetes" in p for p in d.facts.get("problems", []))
                assert "Type 2 diabetes" not in d.text, (d.id, d.text)
            if d.specialty == "Endocrinology":
                assert d.written.date() >= known + timedelta(days=182)
    assert diagnosed > 50 and open_ > 0


def test_the_first_raised_hba1c_with_a_sound_red_cell_check_makes_the_diagnosis(
    new: list[tuple[PatientRecord, Course]],
) -> None:
    overlooked, doubted = 0, 0
    for r, c in new:
        readings = _hba1c(r)
        if not readings:
            continue  # collected on the last day
        first, value, _ = readings[0]
        assert value == c.onset.level >= 48
        assert first >= START
        deciding = next(((d, e) for d, v, e in readings if v >= 48 and _sound(e)), None)
        doubted += not _sound(readings[0][2])
        if c.diagnosed is None:
            continue
        assert deciding is not None
        day, e = deciding
        if c.overlooked:
            overlooked += 1
            assert day == first and len(c.tests) == 2 and not c.onset.symptoms
            assert (c.diagnosed - c.tests[1]).days <= 14
        else:
            assert 0 < (c.diagnosed - day).days <= 14
        assert e.issued.date() <= c.diagnosed
    assert overlooked and doubted


def test_a_note_states_each_result_as_printed(new: list[tuple[PatientRecord, Course]]) -> None:
    kinds: Counter[str] = Counter()
    for r, c in new:
        notes = _notes(r, c)
        assert [d.written.date() for d in notes] == [v.day for v in c.visits]
        for note, visit in zip(notes, c.visits, strict=True):
            kinds[visit.kind] += 1
            e = next(e for e in r.episodes if e.collected.date() == visit.tests[-1])
            pct = _results(e)["hba1c_ngsp"].value
            assert f"{pct:.1f}%" in note.text
            if visit.kind != "remission":
                basis = next(e for e in r.episodes if e.collected.date() == visit.checked)
                for analyte, unit in (("haemoglobin", "g/L"), ("ferritin", "ug/L")):
                    assert f"{_results(basis)[analyte].value:.0f} {unit}" in note.text
            for m in r.medications:
                if m.drug == "metformin" and m.started == visit.day == c.diagnosed:
                    assert f"Start {m.line}." in note.text
            visits = [x for x in r.encounters if x.document_id == note.id]
            assert len(visits) == 1 and visits[0].when == note.written
    assert kinds["diagnosis"] > 50 and kinds["doubt"] and kinds["overlooked"]


def test_one_review_of_the_results_that_made_the_diagnosis(
    new: list[tuple[PatientRecord, Course]],
) -> None:
    """The yearly review is not written beside the note of the same results."""
    for r, c in new:
        routine = [e for e in r.episodes if "routine monitoring" in e.reasons]
        review = [d for d in r.documents if d.id.endswith("-NOTE-1")]
        if routine and any(routine[-1].collected.date() == v.tests[-1] for v in c.visits):
            assert not review


def test_the_first_year_has_four_tests_three_months_apart(
    new: list[tuple[PatientRecord, Course]],
) -> None:
    whole = 0
    for r, c in new:
        end = r.person.death_date or SPEC.as_of
        if c.diagnosed is None or (end - c.diagnosed).days < 440 or c.remission:
            continue
        whole += 1
        after = [d for d, _, _ in _hba1c(r) if d > c.diagnosed]
        gaps = [(b - a).days for a, b in zip([c.diagnosed, *after[:3]], after[:4], strict=True)]
        assert all(92 <= g <= 110 for g in gaps), (r.person.id, gaps)
        # The kidney, urine and lipid tests of the diagnosis are on file by two weeks after it.
        known = {
            p.code
            for e in r.episodes
            for p in e.panels
            if -100 <= (e.collected.date() - c.diagnosed).days <= 14
        }
        assert {"EUC", "ACR", "LIPIDS"} <= known, r.person.id
    assert whole > 20


def test_nobody_leaves_the_diagnosis_without_four_normal_results_off_medicine(
    everyone: Drawn,
) -> None:
    resolved = 0
    for r, c in everyone:
        day = _resolved(r)
        if day is None:
            continue
        resolved += 1
        assert c is not None and c.diagnosed is not None
        last = [(d, v) for d, v, _ in _hba1c(r) if c.diagnosed < d <= day]
        counted = [last[-1][0]]
        for d, v in reversed(last):
            if v >= 42:
                break
            if (counted[-1] - d).days >= 92:
                counted.append(d)
        assert len(counted) >= 4, (r.person.id, last)
        assert not any(m.drug_class in LOWERING for m in r.taking(counted[3]))
        assert not any(
            "Type 2 diabetes" in p
            for d in r.documents
            if d.written.date() >= day
            for p in d.facts.get("problems", [])
        )
        assert not [e for e in r.episodes if "diabetes review" in e.reasons
                    and e.collected.date() >= day]  # fmt: skip
    assert resolved


def test_metformin_remission_and_overlooked_shares_are_the_parameters() -> None:
    rng = random.Random(1)
    drawn = [adult_onset.draw(rng, START, CFG) for _ in range(40_000)]
    by_3 = mean(o.metformin_after in (0, 1) for o in drawn)
    by_12 = mean(o.metformin_after is not None for o in drawn)
    # Zheng 2024: 38.8% within 3 months and 48.9% within 12; the bands make 0.38 and 0.48.
    assert by_3 == pytest.approx(0.378, abs=0.01) and by_12 == pytest.approx(0.483, abs=0.01)
    assert mean(o.reverts for o in drawn) == pytest.approx(0.05, abs=0.005)
    assert not any(o.reverts and o.metformin_after is not None for o in drawn)
    assert mean(o.overlooked for o in drawn) == pytest.approx(0.10, abs=0.01)
    assert not any(o.overlooked and o.symptoms for o in drawn)
    assert mean(o.symptoms for o in drawn) == pytest.approx(0.39, abs=0.01)
    for low, high, share in ((48, 52, 0.618), (53, 63, 0.236), (64, 74, 0.045), (75, 120, 0.102)):
        assert mean(low <= o.level <= high for o in drawn) == pytest.approx(share, abs=0.01)


def test_an_abnormal_check_leads_to_care_and_not_to_a_diagnosis(
    new: list[tuple[PatientRecord, Course]],
) -> None:
    doubts = 0
    for r, c in new:
        for note, visit in zip(_notes(r, c), c.visits, strict=True):
            if visit.kind != "doubt":
                continue
            doubts += 1
            assert c.diagnosed is None or c.diagnosed > visit.day
            assert "not reliable" in note.text and "3 months" in note.text
            assert ("trend: " in note.text) == (len(visit.tests) > 1)
    assert doubts


def test_the_trend_is_read_from_first_to_last() -> None:
    assert adult_onset.trend([49, 54], 5) == "rising"
    assert adult_onset.trend([49, 54, 53], 5) == "steady"
    assert adult_onset.trend([54, 49], 5) == "falling"


def test_metformin_brings_the_hba1c_down_as_in_general_practice(
    new: list[tuple[PatientRecord, Course]],
) -> None:
    """Zheng 2024: a fall of 12 mmol/mol by 3 to 6 months in those who started within 3."""
    falls = []
    for r, c in new:
        started = [m.started for m in r.medications if m.drug == "metformin"]
        if not c.diagnosed or not started or (started[0] - c.diagnosed).days > 120:
            continue
        later = [v for d, v, _ in _hba1c(r) if 90 <= (d - started[0]).days <= 190]
        if later:
            falls.append(c.onset.level - mean(later))
    assert len(falls) > 20 and mean(falls) == pytest.approx(12, abs=3)


def test_the_same_seed_gives_the_same_course(new: list[tuple[PatientRecord, Course]]) -> None:
    record, course = next((r, c) for r, c in new if len(c.visits) > 1)
    again, baseline = draw_patient(SPEC, int(record.person.id.removeprefix("SHD")))
    assert again == record and baseline.diabetes == course


def test_the_yearly_review_follows_the_course(new: list[tuple[PatientRecord, Course]]) -> None:
    """It says remission once the diagnosis is lifted, says an HbA1c taken with an abnormal
    red cell check was not relied on, and is silent about a raised one nobody followed up."""
    said: Counter[str] = Counter()
    for r, c in new:
        for d in r.documents:
            if not d.id.endswith("-NOTE-1"):
                continue
            day = d.written.date()
            over = c.remission is not None and c.remission <= day
            held = c.diagnosed is not None and c.diagnosed <= day and not over
            quoted = "hba1c_ifcc" in d.facts["results"]
            assert ("Type 2 diabetes in remission since" in d.text) == over
            assert ("Type 2 diabetes: HbA1c" in d.text) == (held and quoted), d.id
            said["remission"] += over
            said["not relied on"] += "not relied on" in d.text
            said["silent"] += quoted and not held and not over and "not relied on" not in d.text
    assert all(said[k] for k in ("remission", "silent")), said
