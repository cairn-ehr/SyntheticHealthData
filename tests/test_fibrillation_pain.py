"""The pain management review that follows an NSAID stopped for an anticoagulant, in the course of
atrial fibrillation that the GP finds (cohort/fibrillation_course.py, issue 20): the review of the
kidney course (`kidney_diagnosis.pain_review`), after a ruling of 2026-12-18."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import fibrillation, kidney_diagnosis
from synthetichealthdata.cohort.fibrillation import CONCEPT, Course
from synthetichealthdata.cohort.kidney_diagnosis import pain_review
from synthetichealthdata.cohort.model import Admission, MedicationEntry, PatientRecord
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import parameters
from tests.fibrillation_cohort import (
    CFG,
    SPEC,
    anticoagulant_of,
    before_end,
    common,
    end_of,
    forced,
)

LOW, HIGH = parameters()["onset"]["ckd"]["pain_review_days"]
Played = list[tuple[PatientRecord, Baseline, Course]]


@pytest.fixture(scope="module")
def played() -> Played:
    """Adults who have an NSAID on record, every one with hypertension, the GP finding atrial
    fibrillation on a day from 10 to 909 days before the end. Two in three start an anticoagulant,
    where the deciding visit is before the end; every other one has an early echocardiogram.

    That each is drawn at all says that the course settles (`beside` raises where it does not), with
    the NSAID stopped already on the record it is played on from the second round on."""
    out = []
    with pytest.MonkeyPatch.context() as patch:
        common(patch, {CONCEPT: 1.0, "hypertension": 1.0, "osteoarthritis": 0.8})
        patch.setitem(parameters()["treatment"]["osteoarthritis"], "nsaid", 0.8)
        for i in range(1, 500):
            r, _ = draw_patient(SPEC, i)
            had = any(m.drug_class == "nsaid" for m in r.medications)
            if had and r.has(CONCEPT) and r.person.age_on(before_end(1200)) >= 18:
                due = min(before_end(10 + i * 37 % 900), end_of(r) - timedelta(days=10))
                start, echo = 0.0 if i % 3 else 0.999, 0.0 if i % 2 else 0.5
                draws = {"start": start, "days": (0.5, 0.5, echo, echo), "rate": 80 + i % 31}
                out.append(forced(patch, i, due, **draws))
    return out


def _ended(r: PatientRecord) -> MedicationEntry | None:
    """The NSAID that stopped for the anticoagulant of the course."""
    return next(
        (
            m
            for m in r.medications
            if m.drug_class == "nsaid" and m.reason_stopped == CFG["reason_stopped"]
        ),
        None,
    )


def _paracetamol(r: PatientRecord) -> list[MedicationEntry]:
    return [m for m in r.medications if "paracetamol" in m.drug]


def test_a_pain_management_review_follows_every_nsaid_stopped_for_an_anticoagulant(
    played: Played,
) -> None:
    seen = Counter[str]()
    for r, _, c in played:
        who = r.person.id
        visits = [v for v in c.visits if v.kind == "pain review"]
        notes = [d for d in r.documents if d.title == "Pain management review"]
        nsaid = _ended(r)
        if nsaid is None:  # none taken that day, or no anticoagulant started
            assert not visits and not [d for d in notes if "-NOTE-AF" in d.id], who
            seen["none stopped"] += 1
            continue
        started = anticoagulant_of(c)
        assert nsaid.stopped == started.started, who
        if not visits:
            # As long as a stay in hospital or a weekend may have moved it past the end.
            assert started.started + timedelta(days=HIGH + 14) >= end_of(r) and not notes, who
            seen["after the end"] += 1
            continue
        (visit,), (note,) = visits, notes
        assert LOW <= (visit.day - nsaid.stopped).days <= HIGH + 7, who
        assert visit.day < end_of(r) and note.written.date() == visit.day, who
        assert not any(a.admitted <= visit.day <= a.discharged for a in r.admissions), who
        assert f"S: {nsaid.drug.capitalize()} stopped on {nsaid.stopped:%d/%m/%Y} when an " in (
            note.text
        )
        assert "kidney" not in note.text.split("was taking it for")[0], who
        taken = [m for m in _paracetamol(r) if m in r.taking(visit.day)]
        begun = [m for m in taken if m.started == visit.day]
        ours = [m for m in c.started if "paracetamol" in m.drug]
        assert [m.drug for m in begun] == [m.drug for m in ours], who
        assert taken, who  # whatever the record starts later (ruled 2026-12-30)
        for m in taken:
            assert f"{'Start' if begun else 'Continue'} {m.line}." in note.text, who
        seen["reviewed"] += 1
        seen["paracetamol started" if begun else "taken already"] += 1
    assert seen["reviewed"] > 30 and seen["none stopped"] > 10
    assert min(seen[k] for k in ("after the end", "paracetamol started", "taken already")) > 0


def test_the_review_waits_for_the_end_of_a_stay_in_hospital(played: Played) -> None:
    r = played[0][0]
    stopped = date(2025, 3, 3)  # a Monday, and so is the day two weeks later
    drawn, home = stopped + timedelta(days=LOW), stopped + timedelta(days=LOW + 3)
    stay = Admission("pneumonia", drawn - timedelta(days=2), home)
    for admissions, expected in (((), drawn), ((stay,), home + timedelta(days=1))):
        there = replace(r, admissions=admissions)
        assert pain_review(there, stopped, 0.0, random.Random(1), 80.0)[0] == expected


def test_the_deciding_note_announces_the_review_where_an_nsaid_stops(played: Played) -> None:
    """As the kidney note does: also where the history ends before the review."""
    told = "NSAIDs to be avoided from now on. Pain management review in 2 to 4 weeks."
    announced = 0
    for r, _, c in played:
        notes = [d for d in r.documents if "-NOTE-AF" in d.id and told in d.text]
        nsaid = _ended(r)
        if nsaid is None:
            assert not notes, r.person.id
            continue
        (note,) = notes
        assert c.decision is not None and note.written.date() == c.decision.day
        assert f"{nsaid.drug.capitalize()} stopped." in note.text, note.id
        announced += 1
    assert announced > 30


def test_nobody_takes_paracetamol_twice(played: Played) -> None:
    for r, _, _ in played:
        for m in _paracetamol(r):
            assert len([x for x in _paracetamol(r) if x in r.taking(m.started)]) == 1, r.person.id


@pytest.mark.parametrize("course", ["atrial fibrillation", "kidney disease"])
@pytest.mark.parametrize(
    ("drug", "drug_class", "same", "why"),
    [
        ("paracetamol", "paracetamol", True, None),
        ("paracetamol", "paracetamol", False, "dose changed"),
        ("paracetamol + codeine", "opioid", False, "changed to paracetamol + codeine"),
    ],
)
def test_a_paracetamol_started_later_goes_on_from_the_one_of_the_review(
    played: Played, course: str, drug: str, drug_class: str, same: bool, why: str | None
) -> None:
    """Ruled 2026-12-30: it starts at the review whatever comes later, and the later record "has to
    stay congruent [...] (either ceased or continued, but not prescribed twice)"."""
    r, _, c = next(x for x in played if any("paracetamol" in m.drug for m in x[2].started))
    (ours,) = [m for m in c.started if "paracetamol" in m.drug]
    later = replace(ours, drug=drug, drug_class=drug_class, started=ours.started + timedelta(300))
    if not same:
        later = replace(later, strength="another")
    others = tuple(m for m in r.medications if "paracetamol" not in m.drug)
    before = replace(r, medications=(*others, later))
    review = pain_review(before, ours.started - timedelta(LOW), 0.0, random.Random(1), 80.0)
    assert [m.drug for m in review[1]] == ["paracetamol"]
    if course == "kidney disease":
        entry = replace(c.entry, concept="ckd") if c.entry else None
        kidney = kidney_diagnosis.Course(
            None, parameters()["onset"]["ckd"], diagnosed=c.diagnosed, entry=entry, started=(ours,)
        )  # type: ignore[arg-type]
        after = kidney_diagnosis.applied(before, kidney)
    else:
        after = fibrillation.applied(before, replace(c, started=(ours,)))
    if same:
        assert _paracetamol(after) == [ours]
    else:
        assert _paracetamol(after) == [
            replace(ours, stopped=later.started, reason_stopped=why),
            later,
        ]


def test_the_review_with_the_echocardiogram_is_on_another_day_and_not_about_paracetamol(
    played: Played,
) -> None:
    both = Counter[bool]()
    for r, _, c in played:
        own = [d for d in r.documents if "-NOTE-AF" in d.id]
        days = [d.written.date() for d in own]
        assert days == sorted(set(days)), r.person.id
        # One of the day of the yearly review is on that one note (one_consultation.py).
        yearly = {d.written.date() for d in r.documents if d.id.endswith("-NOTE-1")}
        gone = sum(v.day in yearly for v in c.visits)
        numbers = [int(d.id.split("-AF")[1]) for d in own]
        assert numbers == sorted(set(numbers)) and numbers[-1] <= len(own) + gone, r.person.id
        titles = [d.title for d in own]
        if {"Pain management review", "Atrial fibrillation: review"} <= set(titles):
            seen = own[titles.index("Atrial fibrillation: review")]
            assert "paracetamol" not in seen.text, r.person.id
            both[titles[-1] == "Pain management review"] += 1
    assert both[True] and both[False]


def test_the_course_of_kidney_disease_has_the_one_review_where_it_stopped_the_nsaid(
    played: Played,
) -> None:
    """Whichever course comes first stops it, and the other finds none to stop."""
    by_kidneys = 0
    for r, usual, c in played:
        if usual.kidney is None or usual.kidney.stopped is None:
            continue
        assert _ended(r) is None and not any(v.kind == "pain review" for v in c.visits)
        by_kidneys += 1
    assert by_kidneys
