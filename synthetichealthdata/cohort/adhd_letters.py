"""The paediatrician's ADHD letters to a child's GP, and the GP's notes filing them.

Each visit of the child's course (adhd_course.py) brings a letter: how the child is doing, the
weight and height, and a plan of the medicine after the visit, who writes its scripts and when
the child is seen next. A letter that changes the medicine is filed by the GP with a short note
on the day the medicine list changes (`filing_note`). The assessment's start is filed by the
GP's diagnosis note instead, whose plan line (`start_line`) names the letter. A letter that
names a medicine without its dose is filed at the lowest recommended starting dose, as the
maintainer does (2026-12-07), and the diagnosis note says so.

Pure functions over the course, the record and the [paediatrician] table of child_letters.toml.
The wording is illustrative, for test data. The design is
docs/superpowers/specs/2026-12-07-adhd-paediatrician-letters-design.md.
"""

from __future__ import annotations

from datetime import datetime, time
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.adhd_course import AdhdCourse, PaedVisit
from synthetichealthdata.cohort.condition_notes import _medicine
from synthetichealthdata.cohort.model import Clinician, Document, MedicationEntry, PatientRecord
from synthetichealthdata.cohort.rendering import _day, patient_named

CHANGED_ON_ADVICE = "changed on the paediatrician's advice"
"""The reason_stopped of an ADHD medicine entry replaced by a new dose that a letter advised."""
STOPPED_ON_ADVICE = "stopped on the paediatrician's advice"
"""The reason_stopped of an ADHD medicine a letter stopped."""
FILED_EARLY = time(8, 0)
"""When the GP writes a filing note: at the start of the GP's day, whose visits are from 8:00, so
that the note is no later than any visit of its day and is processed before it, as the change it
records is. Fixed, not drawn, so that the course's stream is unchanged."""
FILED_SAME_DAY = time(17, 0)
"""When the GP writes the filing note of a letter filed on the day it is written (only a stop's
can be): after the paediatrician's letters, written from 9:00 to 16:45."""


def _doctor(letter: Document) -> str:
    return f"Dr {letter.author.given} {letter.author.family}"


def paediatrician_letter(
    record: PatientRecord,
    course: AdhdCourse,
    visit: PaedVisit,
    zone: ZoneInfo,
    cfg: dict[str, Any],
    conditions: dict[str, Any],
) -> Document:
    """The letter after `visit` of `course` to the child's GP. `cfg` is [paediatrician] of
    child_letters.toml, `conditions` the whole of child_conditions.toml.

    The facts' `dose` is the line the letter states, None where it states none. `step` is the
    step the GP files, so a letter naming a medicine without its dose has `dose` None and the
    `step` of the lowest recommended starting dose (the maintainer's rule, 2026-12-07)."""
    gp, doctor = record.gp, course.paediatrician
    written = datetime.combine(visit.day, time(visit.hour, visit.minute), zone)
    clinic = cfg["clinic"].format(state=record.person.state)
    heading, called = patient_named(record, clinic, visit.day)
    # A stop names the medicine taken before it; every other visit the one taken after it.
    before = course.visits[visit.n - 2] if visit.n > 1 else None
    key = before.medicine if visit.change == "stop" and before else visit.medicine
    drug = conditions["medicines"][key]["drug"] if key else ""
    dose = None
    if visit.medicine and visit.step is not None and visit.dose_stated:
        dose = _medicine(visit.medicine, visit.day, False, conditions, visit.step).line
    wording = cfg["wording"]["untreated" if key is None and visit.kind == "review" else visit.kind]
    # Chosen by the day, not drawn, so that the letters take no draw of the course's stream.
    history = wording[visit.day.toordinal() % len(wording)].format(called=called, drug=drug)
    if visit.change == "stop":
        plan = [f"Stop {drug}."]
    elif key is None:
        plan = ["No medicine for now; support at school and strategies at home to continue."]
    else:
        verb = {"start": "Start", "increase": "Increase to"}.get(visit.change or "", "Continue")
        plan = [f"{verb} {dose or drug}."]
    scripts_by = visit.scripts_by if visit.medicine else None
    if scripts_by == "paediatrician":
        plan.append("I will continue the scripts.")
    elif scripts_by == "gp":
        handover = before is not None and before.scripts_by == "paediatrician"
        plan.append(f"Dr {gp.family} {'may now' if handover else 'to'} continue the scripts.")
    if visit.next_day is not None:
        plan.append(f"Review on {_day(visit.next_day)}.")
    elif visit.change != "stop":
        plan.append("No further paediatric review: care passes to adult services at 18.")
    else:
        plan.append("No further review planned.")
    examined = f"Weight {visit.weight:g} kg, height {visit.height:g} cm."
    if key is not None:
        examined += " Blood pressure and pulse normal for age."
    text = "\n".join(
        [
            clinic,
            _day(written),
            "",
            f"Dr {gp.given} {gp.family}",
            gp.practice,
            "",
            f"Dear Dr {gp.family},",
            "",
            f"Re: {heading}",
            "",
            history,
            "",
            examined,
            "",
            "Plan:",
            *(f" - {line}" for line in plan),
            "",
            "Kind regards,",
            "",
            f"Dr {doctor.given} {doctor.family}",
            cfg["signed"],
        ]
    )
    return Document(
        id=f"{record.person.id}-PAED-{visit.n}",
        kind="specialist_letter",
        written=written,
        author=doctor,
        title="Paediatrician's letter",
        text=text,
        facts={
            "visit": visit.kind,
            "medicine": key,
            "step": visit.step,
            "dose": dose,
            "change": visit.change,
            "scripts_by": scripts_by,
            "weight_kg": visit.weight,
            "height_cm": visit.height,
            "next_visit": visit.next_day.isoformat() if visit.next_day else None,
        },
        recipient=gp,
        specialty="Paediatrics",
    )


def filing_note(
    letter: Document,
    visit: PaedVisit,
    before: MedicationEntry | None,
    after: MedicationEntry | None,
    author: Clinician,
    n: int,
    zone: ZoneInfo,
) -> Document:
    """The GP's note filing `letter`, whose `visit` changed the medicine from `before` to
    `after` (either None for a start or a stop), as the `n`-th condition note of the child,
    written on the filing day at `FILED_EARLY`, or `FILED_SAME_DAY` on the letter's own day."""
    patient = letter.id.rsplit("-PAED-", 1)[0]
    when = FILED_SAME_DAY if visit.filed == visit.day else FILED_EARLY
    entry = after or before
    if entry is None:
        raise ValueError(f"{letter.id} changes nothing")
    if after is None:
        change = f"Stopped {entry.line}, as advised."
    elif before is None:
        change = f"Started {after.line}, as advised."
    else:
        change = f"Increased from {before.line} to {after.line}, as advised."
    lines = [
        f"Correspondence: letter from {_doctor(letter)}, paediatrician, of {_day(letter.written)}.",
        change,
        "Medication list updated.",
    ]
    return Document(
        id=f"{patient}-CON-{n}",
        kind="progress_note",
        written=datetime.combine(visit.filed, when, zone),
        author=author,
        title="Correspondence: paediatrician",
        text="\n".join(lines),
        facts={
            "condition": "adhd",
            "visit": "correspondence",
            "letter": letter.id,
            "change": visit.change,
            "medicine": entry.drug,
            "dose_stated": visit.dose_stated,
        },
    )


def start_line(entry: MedicationEntry, letter: Document, dose_stated: bool) -> str:
    """The diagnosis note's plan line for the medicine the assessment's `letter` started."""
    of = f"{_doctor(letter)}'s letter of {_day(letter.written)}"
    if dose_stated:
        return f"Start {entry.line}, as advised in {of}."
    return (
        f"Start {entry.line}: {of} advised "
        f"{entry.drug} with no dose stated, so started at the lowest recommended starting dose."
    )
