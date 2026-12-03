"""What a child's conditions put in the record (cohort/condition_visits.py): the condition and
allergy lists, the medicines, and the GP's visits, each note saying what the record holds."""

from __future__ import annotations

import random
import sqlite3
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.child_conditions import Course
from synthetichealthdata.cohort.condition_visits import CHANGED, LARGER_DEVICE, condition_visits
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec, parameters

SPEC = CohortSpec(seed=11, patients=600, child_share=1.0)
CFG = childdata.conditions()


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    return draw_cohort(SPEC)


def _notes(r: PatientRecord) -> list:  # type: ignore[type-arg]
    return [d for d in r.documents if "-CON-" in d.id]


def _years(r: PatientRecord, day: date) -> int:
    return r.person.age_on(day)


def test_children_have_conditions_at_about_their_prevalence(children) -> None:  # type: ignore[no-untyped-def]
    n = len(children)
    current = Counter(c.concept for r in children for c in r.conditions if c.active_on(SPEC.as_of))
    # Wide bounds: 600 children of all ages, the curves themselves are tested on their own.
    assert 0.06 < current["asthma"] / n < 0.14
    assert 0.09 < current["eczema"] / n < 0.20
    assert 0.10 < current["allergic_rhinitis"] / n < 0.22
    assert 0.005 < current["peanut_allergy"] / n < 0.05


def test_a_condition_visit_is_a_gp_consultation_with_its_note(children) -> None:  # type: ignore[no-untyped-def]
    notes = 0
    for r in children:
        by_id = {d.id: d for d in r.documents}
        for e in r.encounters:
            if e.reason == "consultation":
                note = by_id[e.document_id]
                assert note.written == e.when and note.author.role == "doctor"
                notes += 1
    assert notes > 300


def test_a_child_is_seen_by_the_gp_once_a_day(children) -> None:  # type: ignore[no-untyped-def]
    """Condition visits, acute visits, reviews and flares never share a day (issue 55), nor
    fall on an immunisation day."""
    for r in children:
        days = [e.when.date() for e in r.encounters]
        assert len(days) == len(set(days)), r.person.id


def test_a_diagnosis_or_resolution_in_the_history_has_its_visit(children) -> None:  # type: ignore[no-untyped-def]
    start = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
    for r in children:
        notes = {(d.facts["condition"], d.facts["visit"], d.written.date()) for d in _notes(r)}
        for c in r.conditions:
            if c.onset >= start:
                assert (c.concept, "diagnosis", c.onset) in notes
            if c.resolved and c.resolved >= start:
                assert (c.concept, "resolved", c.resolved) in notes


def test_every_condition_and_its_notes_fall_within_the_history(children) -> None:  # type: ignore[no-untyped-def]
    """A change with age before the history has no note; nothing is dated from the end on."""
    start = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
    for r in children:
        assert all(c.onset < SPEC.as_of for c in r.conditions), r.person.id
        for d in _notes(r):
            assert max(start, r.person.birth_date) <= d.written.date() < SPEC.as_of, d.id


def test_every_medicine_a_note_names_is_in_the_record_that_day(children) -> None:  # type: ignore[no-untyped-def]
    checked = 0
    for r in children:
        for d in _notes(r):
            day = d.written.date()
            taking = {m.line for m in r.taking(day)}
            stopped = {m.line for m in r.medications if m.stopped == day}
            for line in d.facts["plan_medicines"]:
                verb, what = line.split(" ", 1)
                what = what.rstrip(".")
                assert what in (stopped if verb == "Stop" else taking), (d.id, line)
                assert line in d.text
                checked += 1
    assert checked > 300


def test_asthma_medicines_fit_the_age_they_are_taken_at(children) -> None:  # type: ignore[no-untyped-def]
    for r in children:
        for m in r.medications:
            if m.pbs_code == "8627C":  # montelukast 4 mg: 2 to 5 years
                assert 2 <= _years(r, m.started) <= 5
            if m.pbs_code == "8516F":  # fluticasone 50: not started over 6
                assert _years(r, m.started) < 6
            if m.reason_stopped == CHANGED:
                assert _years(r, m.stopped) in (6, 7, 12, 13)
            if m.pbs_code == "8627C":  # replaced within the band change's days of turning 6
                assert _years(r, (m.stopped or SPEC.as_of) - timedelta(days=91)) < 6


def test_the_adrenaline_device_follows_the_weight_written(children) -> None:  # type: ignore[no-untyped-def]
    larger = 0
    for r in children:
        for d in _notes(r):
            started = any("Start adrenaline 300" in x for x in d.facts["plan_medicines"])
            if started and d.facts["visit"] == "review":
                assert d.facts["weight_kg"] >= CFG["food_allergy"]["larger_from_kg"]
                larger += 1
        for m in r.medications:
            if m.reason_stopped == LARGER_DEVICE:
                assert m.strength == "150 micrograms"
    assert larger > 0


def test_the_allergy_list_holds_the_current_food_allergies(children) -> None:  # type: ignore[no-untyped-def]
    allergens = {k: c["allergen"] for k, c in CFG["conditions"].items() if "allergen" in c}
    for r in children:
        now = {allergens[c.concept] for c in r.conditions if c.concept in allergens
               and c.resolved is None}  # fmt: skip
        assert {a.substance for a in r.allergies} == now
        assert (r.allergy_status == "recorded") == bool(now)
        for a in r.allergies:
            assert a.category == "food" and a.reaction
            assert (a.severity == "severe") == (a.reaction == "anaphylaxis")
    assert Counter(r.allergy_status for r in children)["none_known"] > 0.8 * len(children)


def test_a_resolved_condition_stops_its_medicines(children) -> None:  # type: ignore[no-untyped-def]
    for r in children:
        for c in r.conditions:
            if c.resolved and c.concept in ("asthma", "eczema"):
                kinds = {"asthma": ("saba", "ics", "ltra", "ics_laba"),
                         "eczema": ("topical_corticosteroid",)}[c.concept]  # fmt: skip
                assert not [m for m in r.taking(c.resolved) if m.drug_class in kinds]


def test_flares_come_only_while_asthma_is_current(children) -> None:  # type: ignore[no-untyped-def]
    flares = 0
    for r in children:
        asthma = next((c for c in r.conditions if c.concept == "asthma"), None)
        for d in r.documents:
            if d.title == "Asthma flare":
                assert asthma is not None and asthma.active_on(d.written.date())
                flares += 1
    assert flares > 10


def test_a_preventer_started_is_reviewed_or_left_open(children) -> None:  # type: ignore[no-untyped-def]
    asked = attended = 0
    for r in children:
        notes = _notes(r)
        days = {d.written.date() for d in notes}
        for d in notes:
            if d.facts["review_due"]:
                asked += 1
                attended += date.fromisoformat(d.facts["review_due"]) in days
    assert asked > 5 and 0 < attended < asked


def test_resolved_is_written_to_the_database(children, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    write_cohort(children, SPEC, tmp_path)
    with sqlite3.connect(tmp_path / "cohort.sqlite") as db:
        resolved = db.execute("SELECT count(*) FROM condition WHERE resolved IS NOT NULL")
        assert resolved.fetchone()[0] == sum(
            1 for r in children for c in r.conditions if c.resolved
        )


def _visits(r: PatientRecord, courses: list[Course], start: date, as_of: date,
            busy: frozenset[date] = frozenset(), seed: int = 0,
            not_asked: float = 0.0) -> PatientRecord:  # fmt: skip
    """condition_visits on child `r` stripped of its conditions, with the cohort's parameters."""
    bare = replace(r, conditions=(), medications=(), allergies=(), documents=(), encounters=(),
                   observations=())  # fmt: skip
    paediatric = childdata.parameters()
    growth = draw_growth(random.Random(seed), paediatric["growth"])
    record, _ = condition_visits(
        random.Random(seed), bare, courses, growth, ZoneInfo("Australia/Brisbane"), set(busy),
        start, as_of, CFG, childdata.acute(), paediatric["growth"],
        parameters()["encounters"]["usual_gp"], (r.gp,), parameters()["coding"], not_asked,
    )  # fmt: skip
    return record


def _child_born_by(children: list[PatientRecord], day: date) -> PatientRecord:
    return next(r for r in children if r.person.birth_date <= day)


def test_a_diagnosis_moved_onto_the_end_is_not_yet_made(children) -> None:  # type: ignore[no-untyped-def]
    """The day of a diagnosis moves past a busy day; one moved onto `as_of` is not made yet."""
    r = _child_born_by(children, date(2023, 1, 1))
    saturday = date(2025, 6, 7)
    course = Course("eczema", saturday, None, False, None)
    record = _visits(r, [course], date(2024, 1, 1), date(2025, 6, 9), busy=frozenset({saturday}))
    assert record.conditions == () and record.medications == () and _notes(record) == []


def test_a_device_given_before_five_is_changed_for_the_larger_one(children) -> None:  # type: ignore[no-untyped-def]
    r = _child_born_by(children, SPEC.as_of - timedelta(days=9 * 365))
    birth = r.person.birth_date
    course = Course("peanut_allergy", birth + timedelta(days=400), None, True, "anaphylaxis")
    start = birth + timedelta(days=8 * 365)  # the history begins at 8, after the change at 5
    record = _visits(r, [course], start, SPEC.as_of)
    changed = [m for m in record.medications if m.reason_stopped == LARGER_DEVICE]
    assert len(changed) == 1 and changed[0].stopped is not None
    assert 5 <= _years(record, changed[0].stopped) < 6
    assert [m.strength for m in record.taking(SPEC.as_of)] == ["300 micrograms"]


def test_no_preventer_review_comes_after_the_asthma_resolved(children) -> None:  # type: ignore[no-untyped-def]
    r = _child_born_by(children, date(2016, 1, 1))
    onset = date(2025, 3, 4)
    asked = 0
    for seed in range(60):
        course = Course("asthma", onset, onset + timedelta(days=20), False, None)
        record = _visits(r, [course], date(2024, 1, 1), SPEC.as_of, seed=seed)
        (asthma,) = record.conditions
        assert asthma.resolved is not None
        notes = _notes(record)
        assert all(d.written.date() <= asthma.resolved for d in notes), seed
        asked += any(d.facts["review_due"] for d in notes)
    assert asked > 0


def test_a_child_with_an_allergy_recorded_was_asked_about_allergies(children) -> None:  # type: ignore[no-untyped-def]
    r = _child_born_by(children, date(2020, 1, 1))
    course = Course("egg_allergy", date(2024, 3, 5), date(2025, 3, 4), False, "urticaria")
    record = _visits(r, [course], date(2024, 1, 1), SPEC.as_of, not_asked=1.0)
    assert record.allergies == () and record.allergy_status == "none_known"


def test_a_device_is_kept_while_another_allergy_it_is_for_is_current(children) -> None:  # type: ignore[no-untyped-def]
    r = _child_born_by(children, date(2019, 1, 1))
    egg = Course("egg_allergy", date(2024, 3, 5), date(2025, 3, 4), True, "anaphylaxis")
    peanut = Course("peanut_allergy", date(2024, 4, 2), None, True, "anaphylaxis")
    record = _visits(r, [egg, peanut], date(2024, 1, 1), SPEC.as_of)
    assert [m.drug_class for m in record.taking(SPEC.as_of)] == ["adrenaline_autoinjector"]
    gone = replace(peanut, resolved=date(2025, 9, 2))
    record = _visits(r, [egg, gone], date(2024, 1, 1), SPEC.as_of)
    (last,) = [m for m in record.medications if m.reason_stopped == "food allergy resolved"]
    (resolved,) = [c.resolved for c in record.conditions if c.concept == "peanut_allergy"]
    assert record.taking(SPEC.as_of) == [] and last.stopped == resolved
