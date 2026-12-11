"""Who the narrator is told wrote a document (#78), and that a rewritten discharge summary keeps
its diagnosis (#83).

The documents here are made by hand: only their kind, specialty, text and facts matter."""

from datetime import datetime

import pytest

from synthetichealthdata.cohort.model import Clinician, Document
from synthetichealthdata.cohort.narrate import missing_facts, narrate

DOCTOR = Clinician("Hodges", "Keeley", "", "", "Synthetic Children's Hospital QLD")


def _doc(kind: str, specialty: str | None, text: str = "", facts: dict | None = None) -> Document:  # type: ignore[type-arg]
    return Document(
        "SHD000001-X-1", kind, datetime(2026, 1, 5, 10), DOCTOR, "A title", text, facts or {},
        specialty=specialty,
    )  # fmt: skip


def _author_told(doc: Document) -> str:
    """The author named in the prompt's first sentence."""
    prompts: list[str] = []
    narrate(doc, lambda prompt: prompts.append(prompt) or doc.text)
    return prompts[0].split("You are an experienced Australian ")[1].split(".")[0]


@pytest.mark.parametrize(
    ("kind", "specialty", "author"),
    [
        # The adult clinics' letters and summaries are as before.
        ("specialist_letter", "Cardiology", "specialist physician"),
        ("specialist_letter", "Nephrology", "specialist physician"),
        ("specialist_letter", "Endocrinology", "specialist physician"),
        ("discharge_summary", "General Medicine", "hospital resident medical officer"),
        ("discharge_summary", "Cardiology", "hospital resident medical officer"),
        # A GP's own note.
        ("progress_note", None, "general practitioner"),
        # A child's: the person who signs each.
        ("specialist_letter", "Orthopaedics", "orthopaedic registrar"),
        ("specialist_letter", "Paediatrics", "consultant paediatrician"),
        ("specialist_letter", "Paediatric Endocrinology", "paediatric endocrinologist"),
        ("discharge_summary", "Paediatrics", "paediatric resident"),
        ("discharge_summary", "Emergency medicine", "emergency medicine registrar"),
    ],
)
def test_the_narrator_is_told_who_signs_the_document(
    kind: str, specialty: str, author: str
) -> None:
    assert _author_told(_doc(kind, specialty)) == author


@pytest.mark.parametrize(
    ("facts_key", "diagnosis", "kept"),
    [
        ("emergency", "Mild croup", "Mild croup"),
        ("ward", "Fever in an infant under 3 months; no serious bacterial infection found",
         "Fever in an infant under 3 months"),
        ("admission",
         "Acute kidney injury (prerenal), secondary to dehydration from gastroenteritis",
         "acute kidney injury"),
        ("admission", "Community-acquired pneumonia, right lower lobe",
         "community-acquired pneumonia"),
    ],
)  # fmt: skip
def test_a_rewritten_discharge_summary_keeps_its_diagnosis(
    facts_key: str, diagnosis: str, kept: str
) -> None:
    """The diagnosis's head, before a comma, semicolon or bracket, in any case: what follows may
    be reworded."""
    facts = {facts_key: {"diagnosis": diagnosis}}
    doc = _doc("discharge_summary", None, f"Diagnosis: {diagnosis}", facts)
    assert missing_facts(doc, doc.text) == []
    assert missing_facts(doc, f"Seen and diagnosed with {kept}, now well.") == []
    assert f"diagnosis dropped: {kept.lower()}" in missing_facts(doc, "Seen and now well.")


def test_a_diagnosis_with_no_comma_semicolon_or_bracket_is_kept_whole() -> None:
    """Most of the department's and the ward's: their severity or site is part of the head. A
    hyphen may be written as a space."""
    doc = _doc(
        "discharge_summary",
        None,
        "",
        {"ward": {"diagnosis": "Gastroenteritis with moderate dehydration"}},
    )
    assert missing_facts(doc, "Admitted with gastroenteritis with moderate dehydration.") == []
    assert missing_facts(doc, "Admitted with gastroenteritis, moderately dehydrated.") == [
        "diagnosis dropped: gastroenteritis with moderate dehydration"
    ]
    doc = _doc(
        "discharge_summary",
        None,
        "",
        {"admission": {"diagnosis": "Community-acquired pneumonia, left"}},
    )
    assert missing_facts(doc, "Treated for community acquired pneumonia.") == []
