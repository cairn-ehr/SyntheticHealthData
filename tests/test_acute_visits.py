"""The GP's visits for a child's acute illnesses (cohort/acute_visits.py): each note says what
the record holds, reviews pick up their illness, and some planned reviews are left open."""

from __future__ import annotations

import random
import re
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import child_reports, childdata
from synthetichealthdata.cohort import children as cohort_children
from synthetichealthdata.cohort.acute import Illness
from synthetichealthdata.cohort.acute_tests import Sent
from synthetichealthdata.cohort.acute_visits import (
    NOT_IMPROVING,
    RESISTANT,
    _weight_based,
    acute_visits,
)
from synthetichealthdata.cohort.children import draw_child
from synthetichealthdata.cohort.courses import COURSE_DONE
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec

SPEC = CohortSpec(seed=11, patients=600, child_share=1.0)
CFG = childdata.acute()
VISITS = ("acute illness", "review", "results review")
"""The reasons of the GP's visits for an acute illness: the first, its review, and a visit that
answers a result."""
LONG_TERM = {m["drug_class"] for m in childdata.conditions()["medicines"].values()}
"""The classes of a child's long-term medicines (child_conditions.toml): not acute courses."""


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    """Without the emergency department and the ward: their courses are in no GP note
    (test_ed_summaries.py, test_ward_records.py)."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cohort_children, "ed_record", lambda _rng, r, *_: r)
        patch.setattr(cohort_children, "ward_record", lambda _rng, r, *_: r)
        return draw_cohort(SPEC)


def _acute(r: PatientRecord) -> list:  # type: ignore[type-arg]
    return [d for d in r.documents if "-ACU-" in d.id]


def test_children_have_acute_visits_with_notes(children) -> None:  # type: ignore[no-untyped-def]
    notes = [d for r in children for d in _acute(r)]
    assert len(notes) > 2 * len(children)
    for r in children:
        notes_by_id = {d.id: d for d in r.documents}
        for e in r.encounters:
            if e.reason in VISITS:
                note = notes_by_id[e.document_id]
                assert note.written == e.when and note.author == e.clinician
                assert e.clinician.role == "doctor" and e.clinician.practice == r.gp.practice


def test_every_course_is_in_one_note_and_every_note_course_in_the_record(children) -> None:  # type: ignore[no-untyped-def]
    courses = 0
    for r in children:
        acute = [m for m in r.medications if m.drug_class not in LONG_TERM]
        written = Counter((m.started, m.line) for m in acute)
        stated = Counter((d.written.date(), x) for d in _acute(r) for x in d.facts["medications"])
        assert written == stated
        for d in _acute(r):
            assert all(line in d.text for line in d.facts["medications"])
        for m in acute:
            courses += 1
            if m.stopped is None:  # still running at the as-of date
                assert m.reason_stopped is None and m.started > SPEC.as_of - timedelta(days=10)
                continue
            assert m.stopped <= SPEC.as_of
            # Changed after a urine culture, or at a review not improving, before its end.
            if m.reason_stopped in (RESISTANT, NOT_IMPROVING):
                assert (m.stopped - m.started).days < 5
                continue
            assert m.reason_stopped == COURSE_DONE
            assert (m.stopped - m.started).days in (1, 2, 3, 5, 10)  # 3: an asthma flare
    assert courses > 200


def test_a_course_still_running_at_the_as_of_date_is_left_open(children) -> None:  # type: ignore[no-untyped-def]
    running = [
        m for r in children for m in r.medications
        if m.stopped is None and m.drug_class not in LONG_TERM
    ]  # fmt: skip
    assert running and all(m.reason_stopped is None for m in running)


def test_a_dose_by_weight_is_written_with_the_weight_in_the_note(children) -> None:  # type: ignore[no-untyped-def]
    reviews = 0
    for r in children:
        for d in _acute(r):
            if any(_weight_based(x.split(" ")[0], CFG) for x in d.facts["medications"]):
                assert d.facts["weight_kg"] is not None
                assert f"Weight {d.facts['weight_kg']:g} kg." in d.text
                reviews += "review_of" in d.facts
    # Some reviews of an illness not settling write the course the first visit held back.
    assert reviews > 5


def test_a_note_says_no_fever_it_did_not_measure(children) -> None:  # type: ignore[no-untyped-def]
    for r in children:
        for d in _acute(r):
            # A visit for a result examines nothing unless it writes a dose.
            examination = next((x for x in d.text.split("\n") if x[:12] == "Examination:"), "")
            if "febrile" in examination:
                assert d.facts["temperature_c"] >= 38.0, d.text


def test_a_history_gives_its_days_in_words(children) -> None:  # type: ignore[no-untyped-def]
    assert not [d.text for r in children for d in _acute(r) if re.search(r"\b1 days", d.text)]


def test_a_note_states_the_measurements_of_its_visit(children) -> None:  # type: ignore[no-untyped-def]
    for r in children:
        for d in _acute(r):
            taken = {o.kind: o.value for o in r.observations if o.document_id == d.id}
            assert taken.get("temperature") == d.facts["temperature_c"]
            assert taken.get("weight") == d.facts.get("weight_kg")
            if "temperature" in taken:
                assert f"Temperature {taken['temperature']:.1f} C." in d.text


def test_a_review_picks_up_its_illness_on_the_day_asked(children) -> None:  # type: ignore[no-untyped-def]
    reviews = open_items = 0
    for r in children:
        notes = {d.id: d for d in _acute(r)}
        reviewed = set()
        for d in notes.values():
            if "review_of" in d.facts:
                first = notes[d.facts["review_of"]]
                assert d.written.date().isoformat() == first.facts["review_due"]
                assert first.facts["presentation"] == d.facts["presentation"]
                assert d.author == first.author
                reviewed.add(first.id)
                reviews += 1
        open_items += sum(
            1 for d in notes.values() if d.facts.get("review_due") and d.id not in reviewed
        )
    # Some reviews are attended, and a share is left open for a reader to find.
    assert reviews > 50 and open_items > 10


def test_no_acute_visit_falls_on_an_immunisation_day(children) -> None:  # type: ignore[no-untyped-def]
    for r in children:
        nurse = {e.when.date() for e in r.encounters if e.reason == "immunisation"}
        gp = {e.when.date() for e in r.encounters if e.reason in VISITS}
        assert not nurse & gp


def test_no_two_gp_visits_of_a_child_fall_on_one_day(children) -> None:  # type: ignore[no-untyped-def]
    """Issue 55: a practice sees a child once a day and writes one note."""
    for r in children:
        days = [e.when.date() for e in r.encounters if e.reason in VISITS]
        assert len(days) == len(set(days)), r.person.id


def test_no_young_infant_is_febrile_at_the_practice(children) -> None:  # type: ignore[no-untyped-def]
    for r in children:
        for d in _acute(r):
            if (d.written.date() - r.person.birth_date).days < 3 * 30.4375:
                assert (d.facts["temperature_c"] or 0) < 38.0
                # Nor does the history give one: a GP sends a febrile infant to hospital.
                history = next((x for x in d.text.split("\n") if x.startswith("History:")), "")
                assert "fever" not in history, d.text


def test_narration_refuses_a_note_that_drops_its_medicine(children) -> None:  # type: ignore[no-untyped-def]
    from synthetichealthdata.cohort.narrate import narrate

    note = next(d for r in children for d in _acute(r) if d.facts["medications"])
    drug = note.facts["medications"][0].split(" ")[0]
    out = narrate(note, lambda prompt: note.text.replace(drug, "the antibiotic"))
    assert out.text == note.text and f"medicine dropped: {drug}" in out.facts["narration"]


def test_the_same_seed_gives_the_same_illnesses() -> None:
    spec = CohortSpec(seed=3, patients=40, child_share=1.0, as_of=date(2025, 6, 1))
    assert draw_cohort(spec) == draw_cohort(spec)


def _pneumonia_with_a_late_film(settling: bool) -> PatientRecord:
    """A child of 5 seen on a Tuesday with pneumonia and sent home without an antibiotic,
    reviewed on the Wednesday, whose chest X-ray, reported on the Thursday, shows a
    consolidation: the record after the visits are written."""
    zone = ZoneInfo("Australia/Sydney")
    record = draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), 1)
    record = replace(
        record, encounters=(), medications=(), documents=(), episodes=(), observations=()
    )
    growth_cfg = childdata.parameters()["growth"]
    day = record.person.birth_date + timedelta(days=5 * 365)
    while day.weekday() != 1:
        day += timedelta(days=1)
    ill = Illness(
        day=day,
        presentation="pneumonia",
        days_ill=2,
        febrile=True,
        treatment=None,
        review=day + timedelta(days=1),
        reviewed=True,
        settling=settling,
    )
    test = CFG["tests"]["chest_xray"]
    finding = next(f for f in test["findings"] if f.get("action") == "treat")
    film = child_reports.chest_xray(
        record, random.Random(2), zone, day + timedelta(days=2), 1, test, finding
    )
    return acute_visits(
        random.Random(3),
        record,
        [ill],
        draw_growth(random.Random(1), growth_cfg),
        (record.gp,),
        zone,
        day + timedelta(days=60),
        CFG,
        growth_cfg,
        1.0,
        0.0,
        [(Sent("chest_xray", finding, film.written, film, True),)],
        lambda n, *more: random.Random(str((n, *more))),
    )


def test_a_film_reported_after_the_review_starts_no_second_antibiotic() -> None:
    """A consolidation calls for an antibiotic in a child who has none. Where the review found
    the child no better and started one before the film was reported, the film asks for no
    more: one course, and no visit for the result (it changes nothing, so it is seldom told at
    all). Where the review found the child settling, the visit for the result starts the only
    course."""
    for settling, wrote in ((False, "R"), (True, "C")):
        record = _pneumonia_with_a_late_film(settling)
        notes = {d.id.rsplit("-", 1)[1]: d for d in record.documents if d.kind == "progress_note"}
        assert len(record.medications) == 1, settling
        assert set(notes) - {"1T"} == {"1", "1R"} | ({"1C"} if settling else set()), settling
        assert notes[f"1{wrote}"].facts["medications"] == [record.medications[0].line]
        for told in ("C", "T"):
            if f"1{told}" in notes:
                assert "lower lobe consolidation" in notes[f"1{told}"].text


def _first_notes(record: PatientRecord) -> list[tuple[object, ...]]:
    """Each first-visit note of the record (`-ACU-n`) without what a test adds to it: the plan
    lines that send the tests, and the `tests` of its facts."""
    asks = {f" - {t['plan']}" for t in CFG["tests"].values()}
    return [
        (
            d.id,
            d.written,
            d.author,
            [line for line in d.text.split("\n") if line not in asks],
            {k: v for k, v in d.facts.items() if k != "tests"},
        )
        for d in record.documents
        if re.fullmatch(r".*-ACU-\d+", d.id)
    ]


def test_what_follows_a_test_moves_no_first_visit(monkeypatch: pytest.MonkeyPatch) -> None:
    """Sending a test moves no first visit of the child (#94). What follows a test (the visit
    or the telephone call that answers a result, the course a result starts at the review) is
    drawn on a stream of the illness's own, so the first-visit notes of a child whose tests are
    sent are those of the same child with none sent, apart from the lines that send them."""
    spec = CohortSpec(seed=5, patients=150, child_share=1.0)
    sent = [draw_child(spec, i) for i in range(1, 151)]
    monkeypatch.setattr(
        cohort_children, "tests_for", lambda _rng, _record, ill, *_: [() for _ in ill]
    )
    quiet = [draw_child(spec, i) for i in range(1, 151)]
    # Enough children with a test sent (about a quarter of the 150), each followed by a draw at
    # least: whether a result that changes nothing is told by telephone.
    tested = [r for r in sent if any(d.facts.get("tests") for d in r.documents)]
    assert len(tested) >= 20
    assert [_first_notes(r) for r in sent] == [_first_notes(r) for r in quiet]


def test_a_course_still_running_is_open_in_the_record() -> None:
    """`MedicationEntry.recorded_on`: a course that has ended by the as-of date is as drawn; one
    ending after it is open (no end, no reason), its drawn end kept in `planned_end`, which no
    export writes."""
    course = next(
        m
        for i in range(1, 40)
        for m in draw_child(CohortSpec(seed=5, patients=40, child_share=1.0), i).medications
        if m.reason_stopped == COURSE_DONE
    )
    assert course.stopped is not None and course.planned_end is None
    assert course.recorded_on(course.stopped) == course
    running = course.recorded_on(course.stopped - timedelta(days=1))
    assert (running.stopped, running.reason_stopped) == (None, None)
    assert running.planned_end == course.stopped
    assert replace(
        running, stopped=course.stopped, reason_stopped=COURSE_DONE, planned_end=None
    ) == (course)


def _late_review(presentation: str) -> PatientRecord:
    """A child of 5 seen on a Monday with `presentation`, given amoxicillin, and reviewed not
    settling on the Thursday, 3 days on: a late review ([unsettled] in acute.toml)."""
    zone = ZoneInfo("Australia/Sydney")
    record = draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), 1)
    record = replace(
        record, encounters=(), medications=(), documents=(), episodes=(), observations=()
    )
    growth_cfg = childdata.parameters()["growth"]
    day = record.person.birth_date + timedelta(days=5 * 365)
    while day.weekday() != 0:
        day += timedelta(days=1)
    ill = Illness(day, presentation, 2, True, "amoxicillin", day + timedelta(days=3), True, False)
    return acute_visits(
        random.Random(3), record, [ill], draw_growth(random.Random(1), growth_cfg),
        (record.gp,), zone, day + timedelta(days=60), CFG, growth_cfg, 1.0, 0.0, [()],
        lambda n, *more: random.Random(str((n, *more))),
    )  # fmt: skip


def test_a_late_review_changes_otitis_and_adds_to_pneumonia() -> None:
    """Otitis media not improving on amoxicillin at a late review: amoxicillin stops that day
    and amoxicillin with clavulanic acid starts; pneumonia keeps its amoxicillin and adds
    azithromycin (the maintainer, 2026-12-15). The note states both."""
    for presentation, kind, second, stops in (
        ("aom", "changed", "amoxicillin + clavulanic acid", True),
        ("pneumonia", "added", "azithromycin", False),
    ):
        record = _late_review(presentation)
        review = next(d for d in record.documents if d.id.endswith("R"))
        assert review.facts["not_settling"] == kind
        first, new = sorted(record.medications, key=lambda m: m.started)
        day = review.written.date()
        assert (new.drug, new.started) == (second, day)
        assert review.facts["medications"] == [new.line] and new.line in review.text
        if stops:
            assert (first.stopped, first.reason_stopped) == (day, NOT_IMPROVING)
        else:
            assert first.stopped is not None and first.stopped > day
            assert first.reason_stopped == COURSE_DONE
