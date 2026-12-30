"""Atrial fibrillation that the GP finds during an adult's history: the rare cases, each an adult of
the cohort with the event forced to a day (cohort/fibrillation_course.py, issue 20)."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from itertools import pairwise
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import fibrillation_course
from synthetichealthdata.cohort.fibrillation import (
    CONCEPT,
    NEW,
    Course,
    bleeding_score,
)
from synthetichealthdata.cohort.fibrillation_course import REPEAT
from synthetichealthdata.cohort.fibrillation_notes import fibrillation_documents
from synthetichealthdata.cohort.medicines import _entry
from synthetichealthdata.cohort.model import PatientRecord, Result
from synthetichealthdata.cohort.monitoring import _collection_times, _episodes
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.workdays import working_day
from tests.fibrillation_cohort import (
    CFG,
    SPEC,
    START,
    anticoagulant_of,
    before_end,
    collection_on,
    days_of,
    forced,
    panel_of,
    read_on,
)


def test_a_diagnosis_days_before_the_end_has_its_tests_and_no_decision(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    r, _, c = forced(monkeypatch, 1353, before_end(5), start=0.0)
    assert c.diagnosed is not None and c.diagnosed >= before_end(5)
    assert [x.onset for x in r.conditions if x.concept == CONCEPT] == [c.diagnosed]
    assert [v.kind for v in c.visits] == ["diagnosis"]
    ((day, panels, why),) = c.collections
    assert why == NEW and set(panels) <= {p.code for p in collection_on(r, day).panels}
    assert c.decision is c.pressure is c.echo is c.kidney_every is None
    assert not any(m.drug_class == "anticoagulant" for m in r.medications)
    assert all(d < SPEC.as_of for d in days_of(c))


def test_a_diagnosis_that_would_be_after_the_end_is_not_made(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """As where the next working day out of hospital is no longer in the history."""
    r, _, c = forced(monkeypatch, 1353, SPEC.as_of)
    assert (c.diagnosed, c.visits, c.collections, c.started) == (None, (), (), ())
    assert not r.has(CONCEPT)


def test_a_diagnosis_due_in_hospital_is_made_after_the_discharge(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    due = before_end(900)
    r, _, c = forced(monkeypatch, 8783, due, rate=100, start=0.0)
    (stay,) = r.admissions
    assert stay.admitted <= due <= stay.discharged
    assert c.diagnosed == working_day(stay.discharged + timedelta(days=1))
    assert not any(stay.admitted <= day <= stay.discharged for day in days_of(c))


@pytest.mark.parametrize(("index", "dialysis"), [(2420, True), (6636, True), (527, False)])
def test_warfarin_starts_where_the_kidneys_allow_no_direct_anticoagulant(
    monkeypatch: pytest.MonkeyPatch, index: int, dialysis: bool
) -> None:
    r, b, c = forced(monkeypatch, index, before_end(900), start=0.0)
    assert r.has("haemodialysis") == dialysis
    assert dialysis or b.egfr - b.egfr_decline * SPEC.history_years < 15
    entry = anticoagulant_of(c)
    assert entry.drug == "warfarin" and entry.pbs_code is not None
    assert c.decision is not None and c.kidney_every is None
    assert ("dialysis" in c.decision.bleeding[1]) == dialysis
    after = [e for e in r.episodes if e.collected.date() >= entry.started]
    assert sum(bool(panel_of(e, "INR")) for e in after) > 10
    before = [e for e in r.episodes if e.collected.date() < entry.started]
    assert not any(panel_of(e, "INR") for e in before)


def test_a_collection_with_the_profile_reports_its_inr_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The profile is repeated on a day that the INR of a patient on warfarin falls on."""
    r, _, c = forced(monkeypatch, 2420, before_end(900), start=0.0)
    alone = replace(c, collections=())

    def collected(course: Course) -> dict[date, tuple[str, ...]]:
        times = _collection_times(
            random.Random(1), r, START, SPEC.as_of, routine=random.Random(2), fibrillation=course
        )
        return {day: panels for day, panels, _, _ in times}

    day = next(d for d, panels in collected(alone).items() if panels == ("INR",))
    both = collected(replace(alone, collections=((day, ("COAG",), REPEAT),)))
    assert both[day] == ("COAG",)
    assert any(panels == ("INR",) for panels in both.values())


@pytest.mark.parametrize("index", [681, 899, 1021])
def test_the_kidneys_are_watched_twice_a_year_at_an_egfr_of_30_to_50(
    monkeypatch: pytest.MonkeyPatch, index: int
) -> None:
    r, _, c = forced(monkeypatch, index, before_end(900), start=0.0)
    assert c.kidney_every is not None and c.decision is not None
    since, every = c.kidney_every
    assert (since, every) == (c.decision.day, 182)
    assert 30 <= read_on(r, since)["egfr"].value <= 50
    days = [e.collected.date() for e in r.episodes if panel_of(e, "EUC")]
    days = [since, *(d for d in days if d > since), SPEC.as_of]
    # The spread of a routine interval is a fifth of it, and the next working day a few more.
    assert max(b - a for a, b in pairwise(days)).days <= every * 1.2 + 3


def test_kidney_disease_found_in_the_history_reads_the_tests_of_this_course(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for index, back in ((7131, 900), (1779, 500), (2778, 500)):
        r, b, c = forced(monkeypatch, index, before_end(back))
        assert b.kidney is not None and b.kidney.crosses is not None and b.kidney.diagnosed
        read = {day for day, _ in b.kidney.responses}
        read |= {day for v in b.kidney.visits for day in v.tests}
        assert all(panel_of(collection_on(r, day), "EUC")["egfr"].value < 60 for day in read)
        assert read & {day for day, _, _ in c.collections}, r.person.id


def test_no_result_after_the_nsaid_stops_shows_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """The kidney disease of this patient of another seed is found after the NSAID stopped for
    the anticoagulant: on results without it."""
    r, b, c = forced(monkeypatch, 1676, before_end(900), seed=7, start=0.0)
    assert c.decision is not None and b.kidney is not None and b.kidney.diagnosed
    (nsaid,) = [m for m in r.medications if m.drug_class == "nsaid"]
    assert (nsaid.stopped, nsaid.reason_stopped) == (c.decision.day, CFG["reason_stopped"])
    never = replace(r, medications=tuple(m for m in r.medications if m is not nsaid))
    without = {e.id: panel_of(e, "EUC") for e in _episodes(7, never, b, START, SPEC.as_of)}
    kidneys = [(e.collected.date(), panel_of(e, "EUC"), without[e.id]) for e in r.episodes]
    taken = [day for day, found, other in kidneys if found != other]
    assert taken and max(taken) < nsaid.stopped
    assert b.kidney.diagnosed > nsaid.stopped and b.kidney.stopped is None
    read = {day for v in b.kidney.visits for day in v.tests}
    assert all(found["egfr"].value < 60 for day, found, _ in kidneys if day in read)


@pytest.mark.parametrize(("back", "counts"), [(900, False), (700, True)])
def test_diabetes_found_in_the_history_counts_from_its_diagnosis(
    monkeypatch: pytest.MonkeyPatch, back: int, counts: bool
) -> None:
    r, b, c = forced(monkeypatch, 1854, before_end(back))
    assert b.diabetes is not None and b.diabetes.diagnosed and c.decision is not None
    assert (b.diabetes.diagnosed <= c.decision.day) == counts
    assert ("diabetes" in c.decision.stroke[1]) == counts
    assert r.has(CONCEPT) and r.has("type_2_diabetes")


@pytest.mark.parametrize(
    ("index", "why"), [(3789, "changed to bisoprolol"), (4277, "dose changed")]
)
def test_the_records_own_later_beta_blocker_takes_the_place_of_the_courses(
    monkeypatch: pytest.MonkeyPatch, index: int, why: str
) -> None:
    """Ruled 2026-12-30: one is changed for another, never a second one added."""
    r, _, c = forced(monkeypatch, index, before_end(900), rate=100)
    (begun,) = [m for m in c.started if m.drug_class == "beta_blocker"]
    first, second = [m for m in r.medications if m.drug_class == "beta_blocker"]
    assert (first.drug, first.started) == (begun.drug, begun.started)
    assert (first.stopped, first.reason_stopped) == (second.started, why)
    assert second.stopped is None


def test_the_draws_of_the_course_do_not_depend_on_what_starts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The pressure of the deciding visit is the same whether or not a medicine started at it."""
    _, _, one = forced(monkeypatch, 1353, before_end(500), start=0.0)
    monkeypatch.undo()
    _, _, other = forced(monkeypatch, 1353, before_end(500), start=0.999)
    assert one.started and not other.started
    assert one.pressure == other.pressure and one.collections == other.collections


def test_the_deciding_visit_reads_only_what_was_reported_before_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Of this patient a routine collection of the day before is reported on the day itself."""
    seen: list[dict[str, Result]] = []

    def spy(record: PatientRecord, day: date, systolic: int, results: dict[str, Result]) -> Any:
        seen.append(results)
        return bleeding_score(record, day, systolic, results)

    monkeypatch.setattr(fibrillation_course, "bleeding_score", spy)
    r, _, c = forced(monkeypatch, 5114, before_end(400), start=0.0)
    assert c.decision is not None
    late = collection_on(r, c.decision.day - timedelta(days=1))
    assert late.issued.date() == c.decision.day
    assert seen[-1]["creatinine"] == read_on(r, c.decision.day)["creatinine"]
    assert seen[-1]["creatinine"] != panel_of(late, "EUC")["creatinine"]


def test_the_deciding_visit_is_not_on_a_day_of_a_collection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Of this patient one is collected on the day the visit was drawn for."""
    r, _, c = forced(monkeypatch, 4067, before_end(800), start=0.0)
    assert c.diagnosed is not None and c.decision is not None
    drawn_for = working_day(c.diagnosed + timedelta(days=6))
    assert collection_on(r, drawn_for).reasons and c.decision.day == drawn_for + timedelta(days=1)


def test_the_deciding_visit_is_not_on_the_day_of_a_visit_of_another_course(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """This patient's kidney disease is found on the day the visit was drawn for, by the eGFR of
    this course's own tests, and its first tests are collected on the next day."""
    r, b, c = forced(monkeypatch, 1779, before_end(500), start=0.0)
    assert c.diagnosed is not None and c.decision is not None and b.kidney is not None
    drawn_for = working_day(c.diagnosed + timedelta(days=6))
    assert [v.day for v in b.kidney.visits] == [b.kidney.diagnosed] == [drawn_for]
    assert collection_on(r, drawn_for + timedelta(days=1)).reasons
    assert c.decision.day == drawn_for + timedelta(days=2)


@pytest.mark.parametrize(("share", "coded"), [(1.0, False), (0.0, True)])
def test_an_anticoagulant_is_left_uncoded_at_the_share_of_every_medicine(
    monkeypatch: pytest.MonkeyPatch, share: float, coded: bool
) -> None:
    monkeypatch.setitem(parameters()["coding"], "uncoded_medicines", share)
    r, _, c = forced(monkeypatch, 1353, before_end(500), start=0.0)
    entry = anticoagulant_of(c)
    assert (entry.drugref is not None) == coded
    assert entry in r.medications


# --- the notes of the rare cases ---------------------------------------------------------------


def test_the_yearly_review_of_the_results_a_note_is_about_is_not_written_too(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The last routine collection of this patient is the one of the course."""
    r, _, c = forced(monkeypatch, 139, before_end(183))
    routine = [e.collected.date() for e in r.episodes if "routine monitoring" in e.reasons]
    assert c.visits[1].tests == (routine[-1],)
    assert [d.id[-4:] for d in r.documents if d.kind == "progress_note"] == ["-AF1", "-AF2", "-AF3"]


@pytest.mark.parametrize(("index", "back", "other"), [(15, 996, "CKD1"), (872, 855, "DM1")])
def test_the_notes_of_two_courses_can_be_of_one_day(
    monkeypatch: pytest.MonkeyPatch, index: int, back: int, other: str
) -> None:
    """Each course writes its own, as those of kidney disease and diabetes do; both state the pulse
    of the ECG of that day."""
    r, _, c = forced(monkeypatch, index, before_end(back), rate=100)
    notes = [
        d for d in r.documents if d.kind == "progress_note" and d.written.date() == c.diagnosed
    ]
    assert {d.id.split("-NOTE-")[1] for d in notes} == {"AF1", other}
    assert [d.facts["pulse"] for d in notes] == [100, 100]


def test_a_patient_who_takes_digoxin_gets_no_medicine_for_the_rate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Call 7 of the plan. Nobody of the cohort takes it for anything else: written by hand."""
    r, _, c = forced(monkeypatch, 1353, before_end(500))
    assert c.diagnosed is not None
    digoxin = _entry("digoxin", "digoxin", c.diagnosed - timedelta(days=900), None)
    taking = replace(r, medications=(digoxin,), documents=())
    course = replace(c, onset=replace(c.onset, rate=100), visits=c.visits[:1], decision=None)
    course = replace(course, started=())
    zone = ZoneInfo("Australia/Sydney")
    first = fibrillation_documents(taking, course, (), random.Random(1), zone, SPEC.as_of)[0]
    assert first.facts["plan"][:2] == [
        "New atrial fibrillation, well.",
        "Already takes digoxin: no medicine for the rate.",
    ]


def test_a_patient_found_before_18_has_no_egfr_to_quote(monkeypatch: pytest.MonkeyPatch) -> None:
    """The laboratory reports none before 18, and this patient of another seed is 15."""
    r, _, c = forced(monkeypatch, 6592, before_end(849), seed=21)
    note = next(d for d in r.documents if d.id.endswith("-NOTE-AF2"))
    assert r.person.age_on(c.visits[1].day) == 15
    assert " umol/L, TSH " in note.text and "eGFR" not in note.text
    assert "egfr" not in note.facts["results"]
