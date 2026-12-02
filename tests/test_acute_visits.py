"""The GP's visits for a child's acute illnesses (cohort/acute_visits.py): each note says what
the record holds, reviews pick up their illness, and some planned reviews are left open."""

from __future__ import annotations

from collections import Counter
from datetime import date

import pytest

from synthetichealthdata.cohort.acute_visits import COURSE_DONE
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec

SPEC = CohortSpec(seed=11, patients=600, child_share=1.0)


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    return draw_cohort(SPEC)


def _acute(r: PatientRecord) -> list:  # type: ignore[type-arg]
    return [d for d in r.documents if "-ACU-" in d.id]


def test_children_have_acute_visits_with_notes(children) -> None:  # type: ignore[no-untyped-def]
    notes = [d for r in children for d in _acute(r)]
    assert len(notes) > 2 * len(children)
    for r in children:
        notes_by_id = {d.id: d for d in r.documents}
        for e in r.encounters:
            if e.reason in ("acute illness", "review"):
                note = notes_by_id[e.document_id]
                assert note.written == e.when and note.author == e.clinician
                assert e.clinician.role == "doctor" and e.clinician.practice == r.gp.practice


def test_every_course_is_in_one_note_and_every_note_course_in_the_record(children) -> None:  # type: ignore[no-untyped-def]
    courses = 0
    for r in children:
        written = Counter((m.started, m.line) for m in r.medications)
        stated = Counter((d.written.date(), x) for d in _acute(r) for x in d.facts["medications"])
        assert written == stated
        for d in _acute(r):
            assert all(line in d.text for line in d.facts["medications"])
        for m in r.medications:
            assert m.reason_stopped == COURSE_DONE and m.stopped is not None
            assert (m.stopped - m.started).days in (1, 2, 5, 10)
            courses += 1
    assert courses > 200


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
        assert not nurse & {e.when.date() for e in r.encounters if e.reason == "acute illness"}


def test_no_young_infant_is_febrile_at_the_practice(children) -> None:  # type: ignore[no-untyped-def]
    for r in children:
        for d in _acute(r):
            if (d.written.date() - r.person.birth_date).days < 3 * 30.4375:
                assert (d.facts["temperature_c"] or 0) < 38.0


def test_narration_refuses_a_note_that_drops_its_medicine(children) -> None:  # type: ignore[no-untyped-def]
    from synthetichealthdata.cohort.narrate import narrate

    note = next(d for r in children for d in _acute(r) if d.facts["medications"])
    drug = note.facts["medications"][0].split(" ")[0]
    out = narrate(note, lambda prompt: note.text.replace(drug, "the antibiotic"))
    assert out.text == note.text and f"medicine dropped: {drug}" in out.facts["narration"]


def test_the_same_seed_gives_the_same_illnesses() -> None:
    spec = CohortSpec(seed=3, patients=40, child_share=1.0, as_of=date(2025, 6, 1))
    assert draw_cohort(spec) == draw_cohort(spec)
