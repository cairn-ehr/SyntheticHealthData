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
from synthetichealthdata.cohort import children as child
from synthetichealthdata.cohort import condition_visits as visits
from synthetichealthdata.cohort.adhd_letters import STOPPED_ON_ADVICE
from synthetichealthdata.cohort.child_conditions import (
    Course,
    Treatment,
    draw_courses,
    influenza_risks,
)
from synthetichealthdata.cohort.condition_visits import (
    CHANGED,
    LARGER_DEVICE,
    condition_visits,
)
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec, parameters, stream
from synthetichealthdata.cohort.workdays import working_day

SPEC = CohortSpec(seed=11, patients=600, child_share=1.0)
CFG = childdata.conditions()


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    return draw_cohort(SPEC)


def _notes(r: PatientRecord) -> list:  # type: ignore[type-arg]
    """The notes of the GP's condition visits (not the notes filing a letter)."""
    return [d for d in r.documents if "-CON-" in d.id and d.facts["visit"] != "correspondence"]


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
                # An ADHD start goes on to name the paediatrician's letter.
                what = what.rstrip(".").split(", as advised")[0].split(": Dr ")[0]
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
        random.Random(seed),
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


def test_a_device_is_changed_for_the_allergy_still_current_at_five(children) -> None:  # type: ignore[no-untyped-def]
    """The first allergy given a device may have resolved by the fifth birthday, or come after
    it: the review is then drawn for the next one, and the small device is not kept for years."""
    r = _child_born_by(children, SPEC.as_of - timedelta(days=9 * 365))
    peanut = Course("peanut_allergy", _at(r, 1.5), None, True, "anaphylaxis")
    gone = Course("egg_allergy", _at(r, 1.0), _at(r, 4.0), True, "anaphylaxis")
    late = Course("tree_nut_allergy", _at(r, 5.02), None, True, "anaphylaxis")
    for other in (gone, late):
        record = _visits(r, [other, peanut], _at(r, 8.0), SPEC.as_of)
        assert [m.strength for m in record.taking(_at(r, 8.0))] == ["300 micrograms"], other


def test_a_diagnosis_past_the_birthday_brings_no_review_for_it(children, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """A child diagnosed just past a birthday that changes the regimen or the device was given
    the new one at the diagnosis (#69): no review follows for the birthday. With no routine
    reviews, every later visit is the one a preventer asked for, and no medicine is changed."""
    none = {band: 0.0 for band in ("0-4", "5-9", "10-14", "15-17")}
    for group in ("asthma", "food_allergy"):
        monkeypatch.setitem(CFG["visits"]["reviews"], group, none)
    r = _child_born_by(children, SPEC.as_of - timedelta(days=14 * 365))
    cases = [
        (2, Course("asthma", _at(r, 2.02), None, severe=True)),
        (5, Course("peanut_allergy", _at(r, 5.02), None, True, "anaphylaxis")),
        (6, Course("asthma", _at(r, 6.02), None)),
        (12, Course("asthma", _at(r, 12.02), None)),
    ]
    for years, course in cases:
        for seed in range(20):
            record = _visits(r, [course], _at(r, years - 1), _at(r, years + 0.9), seed=seed)
            first, *later = _notes(record)
            asked = {d.facts["review_due"] for d in (first, *later)}
            assert all(d.written.date().isoformat() in asked for d in later), (years, seed)
            assert not [m for m in record.medications if m.reason_stopped], (years, seed)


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


def _at(r: PatientRecord, years: float) -> date:
    return r.person.birth_date + timedelta(days=round(years * 365.25))


def test_one_antidepressant_serves_anxiety_and_depression(children, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """A teenager diagnosed with depression while taking an SSRI for anxiety is not started on
    a second one."""
    r = next(c for c in children if 16 <= c.person.age_on(date(2025, 1, 1)) < 17)
    drugs = iter(["fluoxetine", "sertraline"])
    monkeypatch.setattr(visits, "draw_treatment", lambda *a: Treatment(next(drugs), None, True))
    first = _at(r, 15.2)
    courses = [Course("anxiety", first, None), Course("depression", _at(r, 15.6), None)]
    record = _visits(r, courses, first - timedelta(days=30), _at(r, 17.5))
    taken = [(m.drug, m.started) for m in record.medications if m.drug_class == "antidepressant"]
    assert taken == [("fluoxetine", record.conditions[0].onset)]


def test_an_adhd_medicine_stops_on_its_day_and_its_reviews_with_it(children, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """The medicine stops on the next working day on or after the day the treatment drew, on
    the paediatrician's advice, and the GP's reviews end before the day drawn."""
    r = next(c for c in children if 9 <= c.person.age_on(date(2025, 1, 1)) < 10)
    onset = _at(r, 6.5)
    stops = onset + timedelta(days=700)
    monkeypatch.setattr(
        visits, "draw_treatment", lambda *a: Treatment("methylphenidate", stops, True)
    )
    record = _visits(
        r, [Course("adhd", onset, None)], onset - timedelta(days=30), onset + timedelta(days=1500)
    )
    meds = sorted((m for m in record.medications if m.drug == "methylphenidate"),
                  key=lambda m: m.started)  # fmt: skip
    assert meds[0].started == record.conditions[0].onset
    assert (meds[-1].stopped, meds[-1].reason_stopped) == (working_day(stops), STOPPED_ON_ADVICE)
    reviews = [d.written.date() for d in record.documents
               if "-CON-" in d.id and d.facts["visit"] == "review"]  # fmt: skip
    assert reviews and all(d < stops for d in reviews)


def test_type_1_diabetes_brings_insulin_by_regimen_and_reviews(children) -> None:  # type: ignore[no-untyped-def]
    """A child with type 1 diabetes takes insulin aspart by pump, or insulin glargine with
    insulin aspart, from the day of diagnosis, with no dose written; the GP reviews it about
    once in two years, each note continuing the insulin."""
    r = next(c for c in children if 10 <= c.person.age_on(SPEC.as_of) < 11)
    onset = _at(r, 6.0)
    pumps, reviews = 0, 0
    for seed in range(40):
        course = Course("type_1_diabetes", onset, None)
        record = _visits(r, [course], onset - timedelta(days=30), SPEC.as_of, seed=seed)
        (entry,) = record.conditions
        insulin = record.taking(SPEC.as_of)
        assert {m.drug for m in insulin} in (
            {"insulin aspart"},
            {"insulin glargine", "insulin aspart"},
        )
        pump = len(insulin) == 1
        pumps += pump
        assert pump == any("pump" in m.directions for m in insulin)
        for m in insulin:
            assert m.started == entry.onset and m.strength is None, m
            assert m.drug_class == "insulin" and m.pbs_code and "diabetes team" in m.directions
        first, *later = _notes(record)
        assert first.facts["visit"] == "diagnosis" and first.written.date() == entry.onset
        assert sorted(first.facts["plan_medicines"]) == sorted(f"Start {m.line}." for m in insulin)
        for note in later:
            assert note.facts["visit"] == "review"
            assert sorted(note.facts["plan_medicines"]) == sorted(
                f"Continue {m.line}." for m in insulin
            )
        reviews += len(later)
    # Both regimens at 0.5 each from 5 years; 0.5 reviews a year over 40 records of 4 years.
    # (The child is 10: 4 to 5 years of reviews, so 80 to 100 expected; half the rate fails.)
    assert 8 <= pumps <= 32 and 60 <= reviews <= 125


def test_a_severe_child_is_stepped_up_to_montelukast_after_two(children) -> None:  # type: ignore[no-untyped-def]
    """Severe asthma diagnosed before 2 starts on the inhaled steroid alone; montelukast is
    added at a review after the second birthday, or on the day with no visit where that is
    before the history, and not at all once the asthma has resolved or where it is not severe."""
    r = _child_born_by(children, SPEC.as_of - timedelta(days=6 * 365))
    end = _at(r, 5.0)
    severe = Course("asthma", _at(r, 1.2), None, severe=True)

    def montelukast(record: PatientRecord) -> list:  # type: ignore[type-arg]
        return [m for m in record.medications if m.drug == "montelukast"]

    record = _visits(r, [severe], _at(r, 1.0), end)
    first = [m.drug for m in record.medications if m.started == record.conditions[0].onset]
    assert sorted(first) == ["fluticasone propionate", "salbutamol"]
    (m,) = montelukast(record)
    assert _at(r, 2.0) < m.started < _at(r, 2.0) + timedelta(days=100) and m.strength == "4 mg"
    (note,) = [d for d in _notes(record) if d.written.date() == m.started]
    assert note.facts["visit"] == "review" and note.facts["plan_medicines"] == [f"Start {m.line}."]

    record = _visits(r, [severe], _at(r, 4.0), end)
    (m,) = montelukast(record)
    assert _at(r, 2.0) < m.started < _at(r, 2.0) + timedelta(days=100)
    assert all(d.written.date() >= _at(r, 4.0) for d in _notes(record))

    gone = replace(severe, resolved=_at(r, 1.8))
    assert montelukast(_visits(r, [gone], _at(r, 1.0), end)) == []
    assert montelukast(_visits(r, [gone], _at(r, 4.0), end)) == []  # nor before the history
    for seed in range(20):
        mild = replace(severe, severe=False)
        assert montelukast(_visits(r, [mild], _at(r, 1.0), end, seed=seed)) == []


def test_only_children_at_risk_have_influenza_past_five(children) -> None:  # type: ignore[no-untyped-def]
    """An influenza dose past the routine ages is of a season that opened while the child was
    at risk (severe asthma, not asthma of any kind: the risks of the child's own courses), and
    the nurse's visit for it is in the record like any other."""
    late, month = 0, childdata.influenza()["months"][0]
    for index, r in enumerate(children, 1):
        birth = r.person.birth_date
        start = max(SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25)), birth)
        rng = stream(SPEC.seed, "child", index, "conditions")
        risks = influenza_risks(draw_courses(rng, birth, r.person.sex, SPEC.as_of, CFG), CFG)
        for i in r.immunisations:
            if i.vaccine != "influenza" or (i.given - birth).days < 1826 + 28:
                continue
            late += 1
            opens = date(int(i.point.split()[1]), month, 1)
            assert any(a <= opens and (b is None or b > opens) for a, b, _ in risks), (index, i)
            if i.setting == "practice" and i.given >= start:
                assert i.encounter_id and i.given_by, (r.person.id, i)
    assert late > 5


def test_type_1_diabetes_brings_influenza_past_five(children, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """No child of this cohort has type 1 diabetes, so twelve of the older ones are drawn again
    with it from 5 years: most have had a dose in a season since."""
    older = [i for i, r in enumerate(children, 1) if r.person.age_on(SPEC.as_of) >= 10][:12]
    monkeypatch.setattr(
        child,
        "draw_courses",
        lambda rng, birth, *rest: [Course("type_1_diabetes", birth + timedelta(days=1830), None)],
    )
    dosed = 0
    for index in older:
        r = child.draw_child(SPEC, index)
        assert [c.concept for c in r.conditions] == ["type_1_diabetes"]
        dosed += any(
            i.vaccine == "influenza" and (i.given - r.person.birth_date).days >= 1826 + 28
            for i in r.immunisations
        )
    assert len(older) == 12 and dosed >= 8


def test_a_severe_childs_combination_inhaler_is_reviewed_like_any_preventer(children) -> None:  # type: ignore[no-untyped-def]
    """Fluticasone with salmeterol started at 6 to 11 is reviewed in 4 to 6 weeks, as an inhaled
    steroid alone is: the sickest children are not the only ones without a follow-up."""
    r = next(c for c in children if 9 <= c.person.age_on(SPEC.as_of) < 10)
    onset = _at(r, 7.0)
    for seed in range(40):
        # Eczema first, as the file's order has it: the severity read is the asthma's.
        courses = [Course("eczema", _at(r, 1.0), None), Course("asthma", onset, None, severe=True)]
        record = _visits(r, courses, onset - timedelta(days=30), _at(r, 8.5), seed=seed)
        first = next(d for d in _notes(record) if d.facts["condition"] == "asthma")
        assert first.facts["visit"] == "diagnosis" and first.facts["review_due"], seed
        gap = date.fromisoformat(first.facts["review_due"]) - first.written.date()
        assert 28 <= gap.days <= 50, (seed, gap)
