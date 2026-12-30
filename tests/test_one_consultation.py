"""The yearly review and a course's note of the same day as one consultation
(cohort/one_consultation.py). The two patients are the examples among the 100,000 adults of seeds 4
to 8."""

from __future__ import annotations

import re
from collections import Counter

import pytest

from synthetichealthdata.cohort import one_consultation
from synthetichealthdata.cohort import simulate as simulated
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.notes import hypertension_line
from synthetichealthdata.cohort.spec import CohortSpec

AF, CKD = (8, 12738), (6, 15635)


def _drawn(key: tuple[int, int]) -> PatientRecord:
    spec = CohortSpec(seed=key[0], patients=20000, child_share=0.0)
    return simulated.draw_patient(spec, key[1])[0]


def _notes(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if d.kind == "progress_note"]


@pytest.mark.parametrize("key", [AF, CKD])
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
