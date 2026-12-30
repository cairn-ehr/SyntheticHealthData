"""One consultation with the GP on the day of the yearly review: it and a course's note are one.

The yearly review of results (notes.py) and the courses of a disease found during the history
(kidney_notes.py, fibrillation_notes.py and the others) choose their days apart, and once in some
30,000 adults they choose the same one. Ruled by the maintainer, 2026-12-30: "Yearly review would
include the review of the day, so only one consultation (unless the yearly review is handled by a
different clinic)". No other clinic writes one in a cohort. On any other day the notes of two
courses stay two.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from synthetichealthdata.cohort.model import Document
from synthetichealthdata.cohort.notes import hypertension_line

NO_SYMPTOMS = " No new symptoms reported."
ABOUT = {
    "New diagnosis: chronic kidney disease": ("CKD ", "eGFR "),
    "New diagnosis: type 2 diabetes": ("Type 2 diabetes",),
    "Diabetes review: remission": ("Type 2 diabetes",),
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
    if not beside:
        return documents
    both = _with(yearly, beside)
    return tuple(both if d is yearly else d for d in documents if d not in beside)


def _with(yearly: Document, notes: list[Document]) -> Document:
    """The yearly review with what `notes`, of the same day, say: what the patient came with, the
    one examination, all the results, and every plan, the notes' first. The reading and the pulse
    are those of the first of `notes`."""
    first = notes[0]
    systolic, diastolic = (int(x) for x in first.facts["bp"].split("/"))
    about = tuple(x for note in notes for x in ABOUT.get(note.title, ()))
    plan = [x for note in notes for x in note.facts["plan"]]
    plan += [
        # On the one reading, which the course has decided by.
        hypertension_line(systolic, diastolic) if line.startswith("Hypertension: ") else line
        for line in yearly.facts["plan"]
        if not line.startswith(about)
    ]
    said = [dict(_parts(note)) for note in notes]
    results = [x["Results: "] for x in said if "Results: " in x]
    lines = []
    for opening, text in _parts(yearly):
        if opening == "S: ":
            medicines = text.split(". ", 1)[1].replace(NO_SYMPTOMS, "")
            text = " ".join([*(x["S: "] for x in said), medicines])
        elif opening == "O: ":
            # Of a second note, what it has beside the reading.
            more = [x["O: "].partition(". ")[2] for x in said[1:]]
            text = "\n".join([said[0]["O: "], *(x for x in more if x)])
        elif opening == "Results: " and results:
            text = f"{' '.join(results)} Latest on file: {text}"
        elif opening == "A/P:":
            text = "".join(f"\n - {line}" for line in plan)
        lines.append(opening + text)
    facts: dict[str, Any] = {}
    for note in reversed(notes):
        facts |= note.facts
    facts |= yearly.facts
    facts["bp"], facts["pulse"], facts["plan"] = first.facts["bp"], first.facts["pulse"], plan
    facts["results"] = {k: v for d in (*notes, yearly) for k, v in d.facts["results"].items()}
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
