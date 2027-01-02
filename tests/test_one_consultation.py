"""The yearly review and a course's note of the same day as one consultation
(cohort/one_consultation.py). The patients are examples among the 140,000 adults of seeds 1 to 7:
one whose atrial fibrillation the GP finds, one whose an emergency department does, and one with
kidney disease."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import replace

import pytest

from synthetichealthdata.cohort import one_consultation
from synthetichealthdata.cohort import simulate as simulated
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.notes import hypertension_line
from synthetichealthdata.cohort.spec import CohortSpec
from tests.fibrillation_cohort import before_end, forced

AF, EMERGENCY, CKD = (2, 10279), (2, 11372), (6, 15635)


def _drawn(key: tuple[int, int]) -> PatientRecord:
    spec = CohortSpec(seed=key[0], patients=20000, child_share=0.0)
    return simulated.draw_patient(spec, key[1])[0]


def _notes(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if d.kind == "progress_note"]


@pytest.mark.parametrize("key", [AF, EMERGENCY, CKD])
def test_the_two_notes_of_a_day_are_one(
    monkeypatch: pytest.MonkeyPatch, key: tuple[int, int]
) -> None:
    r = _drawn(key)
    with monkeypatch.context() as patch:
        patch.setattr(simulated, "one_consultation", lambda documents: documents)
        apart = _drawn(key)
    twice = Counter(d.written.date() for d in _notes(apart)).most_common(1)[0]
    assert twice[1] == 2
    yearly, note = sorted(
        (d for d in _notes(apart) if d.written.date() == twice[0]),
        key=lambda d: not d.id.endswith("-NOTE-1"),
    )
    (one,) = [d for d in _notes(r) if d.written.date() == twice[0]]
    assert (one.id, one.title, one.written) == (yearly.id, yearly.title, yearly.written)
    # One of each part, and nothing of a second visit.
    for part in ("S: ", "O: BP ", "Results: ", "A/P:"):
        assert len(re.findall(rf"^{part}", one.text, re.M)) == 1, part
    assert "No new symptoms" not in one.text and one.text.count("Smoking: ") == 1
    assert f"O: BP {note.facts['bp']}, HR {note.facts['pulse']} " in one.text
    # Everything of the course's note, and of the review what the note does not say itself.
    assert one.facts["plan"][: len(note.facts["plan"])] == note.facts["plan"]
    assert one.text.split("A/P:\n")[1] == "\n".join(f" - {x}" for x in one.facts["plan"])
    assert set(note.facts["results"]) | set(yearly.facts["results"]) == set(one.facts["results"])
    on_file = yearly.text.split("\nResults: ")[1].split("\n")[0]
    assert re.search(rf"^Results: .*{re.escape(on_file)}$", one.text, re.M)
    assert one.facts["medications"] == yearly.facts["medications"]
    assert one.facts["plan"][-1] == yearly.facts["plan"][-1]
    systolic, diastolic = map(int, one.facts["bp"].split("/"))
    for line in one.facts["plan"]:
        if line.startswith("Hypertension: "):
            assert line == hypertension_line(systolic, diastolic)
    assert sum(x.startswith("CKD ") for x in one.facts["plan"]) == 1
    # And one encounter for it, with nothing else of the record gone.
    assert sum(e.document_id == one.id for e in r.encounters) == 1
    assert {d.id for d in apart.documents} - {d.id for d in r.documents} == {note.id}


def test_notes_of_different_days_stay_as_they_are() -> None:
    documents = _drawn(CKD).documents
    assert one_consultation.one_consultation(documents) == documents
    without = tuple(d for d in documents if not d.id.endswith("-NOTE-1"))
    assert one_consultation.one_consultation(without) == without


def test_the_notes_of_two_courses_and_the_yearly_review_lose_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Two courses can have a visit on one day. No review is known to fall on such a day, so this
    one is moved there."""
    r, _, c = forced(monkeypatch, 775, before_end(944), symptom="palpitations")
    two = [d for d in _notes(r) if d.written.date() == c.diagnosed]
    assert [d.id.split("-NOTE-")[1] for d in two] == ["AF1", "CKD1"]
    (yearly,) = [d for d in _notes(r) if d.id.endswith("-NOTE-1")]
    moved = replace(yearly, written=two[1].written)
    (one,) = one_consultation.one_consultation((*two, moved))
    for note in two:
        assert note.text.split("\nS: ")[1].split("\n")[0] in one.text
        assert set(note.facts["plan"]) <= set(one.facts["plan"])
        assert set(note.facts["results"]) <= set(one.facts["results"])
    assert "Chest clear, no ankle oedema.\nECG (in practice): atrial fibrillation" in one.text
    assert "Results: uACR (mg/mmol) 4.3 on" in one.text and " Latest on file: eGFR 74" in one.text
    assert "Taking medicines as prescribed." in one.text
    # On one reading, that of the first.
    assert re.findall(r"BP (\d+/\d+)", one.text) == [two[0].facts["bp"]] == [one.facts["bp"]]


@pytest.mark.parametrize(
    ("title", "own", "again"),
    [
        (
            "Diabetes review: remission",
            "Type 2 diabetes in remission, taken off the current problem list.",
            "Type 2 diabetes in remission since 01/02/2025: HbA1c every 12 months.",
        ),
        (
            "New diagnosis: type 2 diabetes",
            "New type 2 diabetes.",
            "Type 2 diabetes: HbA1c at target; continue current management.",
        ),
        ("New diagnosis: chronic kidney disease", "CKD G3a A1 by KDIGO.", "CKD G3a: repeat EUC."),
        ("New diagnosis: chronic kidney disease", "CKD G3a A1 by KDIGO.", "eGFR 52: repeat EUC."),
    ],
)
def test_what_a_note_says_in_its_own_words_is_not_said_again(
    title: str, own: str, again: str
) -> None:
    """The line of the yearly plan about the same disease gives way to the note's."""
    (yearly,) = [d for d in _notes(_drawn(CKD)) if d.id.endswith("-NOTE-1")]
    yearly = replace(yearly, facts={**yearly.facts, "plan": [again, "Reflux: no change."]})
    note = replace(
        yearly,
        id="X-NOTE-X1",
        title=title,
        text="S: Attends for results.\nO: BP 120/70, HR 70 regular.\nA/P:\n - x",
        facts={"bp": "120/70", "pulse": 70, "results": {}, "plan": [own]},
    )
    (one,) = one_consultation.one_consultation((yearly, note))
    assert one.facts["plan"] == [own, "Reflux: no change."]
