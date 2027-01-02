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

from synthetichealthdata.cohort import fibrillation_decision
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.fibrillation import (
    CONCEPT,
    FOR_THE_RATE,
    NEW,
    Course,
    bleeding_score,
)
from synthetichealthdata.cohort.fibrillation_course import REPEAT
from synthetichealthdata.cohort.fibrillation_documents import fibrillation_documents
from synthetichealthdata.cohort.fibrillation_notes import (
    SHOWN,
    _results,
    _with_unit,
    decision_line,
)
from synthetichealthdata.cohort.medicines import _entry
from synthetichealthdata.cohort.model import Document, PatientRecord, Result
from synthetichealthdata.cohort.monitoring import _collection_times, _episodes
from synthetichealthdata.cohort.people import _draw_self
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.workdays import working_day
from tests import fibrillation_cohort
from tests.fibrillation_cohort import (
    CFG,
    SPEC,
    START,
    anticoagulant_of,
    before_end,
    collection_on,
    common,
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

    monkeypatch.setattr(fibrillation_decision, "bleeding_score", spy)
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
def test_what_the_course_puts_on_record_is_left_uncoded_at_the_share_of_every_entry(
    monkeypatch: pytest.MonkeyPatch, share: float, coded: bool
) -> None:
    monkeypatch.setitem(parameters()["coding"], "uncoded_medicines", share)
    monkeypatch.setitem(parameters()["coding"]["uncoded_conditions"], CONCEPT, share)
    r, _, c = forced(monkeypatch, 1779, before_end(300), start=0.0, rate=100)
    assert [m.drug for m in c.started] == ["metoprolol tartrate", "apixaban"]
    for entry in c.started:
        assert (entry.drugref is not None) == coded
        assert entry in r.medications
    assert c.entry is not None and (c.entry.icd11_entity is not None) == coded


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
        "Already takes digoxin: no further rate control medication required at this stage.",
    ]


def test_a_review_waits_for_the_pulse_to_fall(monkeypatch: pytest.MonkeyPatch) -> None:
    """Adults of another seed, every one with heart failure, found at 110 a minute 2 days before
    their echocardiogram: the review follows the medicine for the rate by 14 days, and not the
    report by a few. SHD000018's was once 11 days after it."""
    common(monkeypatch, {CONCEPT: 1.0, "heart_failure": 1.0, "asthma": 0.4})
    reviews: dict[str, Document] = {}
    for i in range(1, 150):
        if not draw_patient(replace(SPEC, seed=12), i)[0].has(CONCEPT):
            continue
        r, _, _ = forced(monkeypatch, i, before_end(3), seed=12)
        scans = [d.written.date() for d in r.documents if d.facts.get("procedure") == "ECHO"]
        due = min(scans, default=START) - timedelta(days=2)
        if not scans or r.person.age_on(due) < 18:
            continue
        r, _, c = forced(monkeypatch, i, due, seed=12, rate=110, symptom="palpitations")
        begun = [m.started for m in c.started if m.drug_class in FOR_THE_RATE]
        for d in r.documents:
            if d.title == "Atrial fibrillation: review":
                assert (d.written.date() - begun[0]).days >= CFG["pulse_fall_days"], d.id
                assert "S: Palpitations have settled." in d.text, d.id
                assert "rate controlled" in d.text, d.id
                reviews[r.person.id] = d
    assert len(reviews) > 100 and "Tolerating digoxin" in reviews["SHD000018"].text
    # 15 under the 110 of the ECG and varied by 9: about 1 in 20 is at 110 or over that day.
    fast = [d for d in reviews.values() if d.facts["pulse"] >= 110]
    assert 0 < len(fast) < 0.2 * len(reviews)


def test_every_line_of_a_plan_starts_with_a_capital() -> None:
    """As where only the coagulation profile is still to be done."""
    alone = 0
    for r, _ in fibrillation_cohort.drawn() + fibrillation_cohort.forced_on_all():
        for d in r.documents:
            if "-NOTE-AF" in d.id:
                assert all(line[0].isupper() for line in d.facts["plan"]), d.id
                alone += any(
                    x.startswith("Coagulation profile requested.") for x in d.facts["plan"]
                )
    assert alone


def test_a_start_against_the_bleeding_score_says_the_risk_was_weighed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ruling 4 of the second round: only where the bleeding score is the higher. Seldom: written on
    decisions made by hand."""
    r, _, c = forced(monkeypatch, 1353, before_end(500), start=0.0)
    assert c.decision is not None and c.decision.started
    entry = anticoagulant_of(c)
    for points, weighed in (
        (1, ""),
        (2, ""),
        (3, " The bleeding risk was weighed against the benefit."),
    ):
        decided = replace(c.decision, stroke=(2, ()), bleeding=(points, ()))
        line = decision_line(r, replace(c, decision=decided))
        assert line.startswith(
            f"Atrial fibrillation, CHA2DS2-VA 2, HAS-BLED {points}: start {entry.line}.{weighed} "
            "Bleeding advice given."
        )
        assert ("weighed" in line) == (points == 3)


def test_a_result_has_its_unit_as_a_note_writes_it() -> None:
    def written(key: str) -> str:
        unit = ANALYTES[key].unit
        return _with_unit(Result(key, 59.0, unit, None, None, "H"))

    assert written("ggt") == "59 U/L" and written("white_cell_count") == "59.0 x10^9/L"
    assert written("egfr") == "59 mL/min/1.73 m2" and written("inr") == "59.0"
    for key, _, unit in SHOWN:
        assert written(key).split(" ")[1:] == unit.split()


def test_a_creatinine_from_before_18_is_quoted_without_an_egfr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """As at a diagnosis that decides at once, days after the 18th birthday, whose own kidney panel
    is collected and not reported yet: what the GP has is this patient's panel of 17."""
    common(monkeypatch, {CONCEPT: 1.0})
    r, _, c = forced(monkeypatch, 133, date(2024, 8, 13))
    assert c.diagnosed is not None and r.person.age_on(c.diagnosed) == 18
    shown, facts = _results(r, c, c.diagnosed)
    assert shown is not None and "creatinine" in shown and "eGFR" not in shown
    assert "creatinine" in facts and "egfr" not in facts


def test_a_kidney_panel_without_an_egfr_is_asked_again(monkeypatch: pytest.MonkeyPatch) -> None:
    """This patient turned 18 three days before the diagnosis, had the kidney tests at 17 in the 90
    days before it, and starts an anticoagulant: its choice and dose need an eGFR."""
    common(monkeypatch, {CONCEPT: 1.0})
    r, _, c = forced(monkeypatch, 2693, date(2024, 2, 14), start=0.0)
    assert c.diagnosed is not None and r.person.age_on(c.diagnosed) == 18
    lately = [
        e
        for e in r.episodes
        if 0 <= (c.diagnosed - e.collected.date()).days <= CFG["recent_test_days"]
    ]
    before = [panel_of(e, "EUC") for e in lately if panel_of(e, "EUC")]
    assert before and not any("egfr" in kidneys for kidneys in before)
    ((day, panels, why), *_) = c.collections
    assert why == NEW and "EUC" in panels and "FBC" not in panels  # the others are recent
    assert c.decision is not None and c.decision.started is not None
    assert read_on(r, c.decision.day)["egfr"] == panel_of(collection_on(r, day), "EUC")["egfr"]


def test_nobody_recorded_as_under_18_is_found(monkeypatch: pytest.MonkeyPatch) -> None:
    """Call 11 of the plan, by both dates of birth: with identity noise the recorded one can be some
    months after the real one, and the laboratory reports an eGFR by it. The onsets are drawn, not
    forced, with an anticoagulant for everyone who can have one."""
    common(monkeypatch, {CONCEPT: 1.0, "hypertension": 1.0})
    monkeypatch.setitem(parameters()["identity"], "birth_default_day", 0.9)
    gp_alone = {"gp": 1.0, "emergency": 0.0, "admission": 0.0, "other admission": 0.0}
    shares = {"city": gp_alone, "elsewhere": gp_alone}
    monkeypatch.setitem(parameters()["onset"][CONCEPT], "found_by", shares)
    monkeypatch.setitem(parameters()["onset"][CONCEPT], "without_symptoms", 1.0)
    monkeypatch.setitem(parameters()["onset"][CONCEPT], "anticoagulant_at", [0.0, 1.0, 1.0])
    spec = replace(SPEC, identity_noise=1.0)
    found = later = 0
    for i in range(1, 9001):
        if _draw_self(spec, i)[1] > 19:
            continue
        r, usual = draw_patient(spec, i)
        later += r.person.birth_date > r.person.born
        if usual.fibrillation is not None and (day := usual.fibrillation.diagnosed):
            assert r.person.age_on(day) >= 18 and r.person.recorded_age_on(day) >= 18, r.person.id
            found += usual.fibrillation.decision is not None
    assert found > 20 and later > 50
