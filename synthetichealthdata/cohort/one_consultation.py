"""One consultation a day with the GP: the yearly review and the note of a course on one note.

The yearly review of results (notes.py) and the courses of a disease found during the history
(kidney_notes.py, fibrillation_notes.py and the others) choose their days apart, and once in some
30,000 adults they choose the same one. Ruled by the maintainer, 2026-12-30: "Yearly review would
include the review of the day, so only one consultation (unless the yearly review is handled by a
different clinic)". No other clinic writes one in a cohort.
"""

from __future__ import annotations

from dataclasses import replace

from synthetichealthdata.cohort.model import Document
from synthetichealthdata.cohort.notes import hypertension_line

NO_SYMPTOMS = " No new symptoms reported."
ABOUT = {
    "New diagnosis: chronic kidney disease": ("CKD ", "eGFR "),
    "New diagnosis: type 2 diabetes": ("Type 2 diabetes",),
}
"""By the title of a course's note, how the lines of the yearly plan open that it says in its
own words."""


def one_consultation(documents: tuple[Document, ...]) -> tuple[Document, ...]:
    """`documents` with the yearly review and any other note of its day as one, the review."""
    yearly = next((d for d in documents if d.id.endswith("-NOTE-1")), None)
    if yearly is None:
        return documents
    beside = [
        d
        for d in documents
        if d.kind == "progress_note"
        and d is not yearly
        and d.written.date() == yearly.written.date()
    ]
    both = yearly
    for note in beside:
        both = _with(both, note)
    return tuple(both if d is yearly else d for d in documents if d not in beside)


def _with(yearly: Document, note: Document) -> Document:
    """The yearly review with what `note`, of the same day, says: what the patient came with, the
    one examination, both results, and the plan of both, the note's first."""
    systolic, diastolic = (int(x) for x in note.facts["bp"].split("/"))
    plan = [
        # On the one reading, which the course has decided by.
        hypertension_line(systolic, diastolic) if line.startswith("Hypertension: ") else line
        for line in yearly.facts["plan"]
        if not line.startswith(ABOUT.get(note.title, ()))
    ]
    plan = [*note.facts["plan"], *plan]
    said = dict(_parts(note))
    lines = []
    for opening, text in _parts(yearly):
        if opening == "S: ":
            medicines = text.split(". ", 1)[1].replace(NO_SYMPTOMS, "")
            text = f"{said['S: ']} {medicines}"
        elif opening == "O: ":
            text = said["O: "]
        elif opening == "Results: " and "Results: " in said:
            text = f"{said['Results: ']} Latest on file: {text}"
        elif opening == "A/P:":
            text = "".join(f"\n - {line}" for line in plan)
        lines.append(opening + text)
    facts = {
        **note.facts,
        **yearly.facts,
        "bp": note.facts["bp"],
        "pulse": note.facts["pulse"],
        "results": {**note.facts["results"], **yearly.facts["results"]},
        "plan": plan,
    }
    return replace(yearly, text="\n".join(lines), facts=facts)


def _parts(note: Document) -> list[tuple[str, str]]:
    """The parts of a GP's note as (opening, the rest, over as many lines as it has)."""
    parts: list[tuple[str, str]] = []
    for line in note.text.split("\n"):
        opening = next((x for x in ("S: ", "O: ", "Results: ", "A/P:") if line.startswith(x)), "")
        if opening or not parts:
            parts.append((opening, line.removeprefix(opening)))
        else:
            parts[-1] = (parts[-1][0], f"{parts[-1][1]}\n{line}")
    return parts
