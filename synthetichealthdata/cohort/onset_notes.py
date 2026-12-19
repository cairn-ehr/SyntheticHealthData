"""The GP's notes of type 2 diabetes found during an adult's history: the diagnosis, and the day
it is lifted.

Rendered from the record and its course (adult_onset.py), after the example notes the
maintainer read on 2026-12-17 (docs/superpowers/specs/2026-12-16-adult-onset-diabetes-design.md).
Wording for test data, not clinical guidance (see documents.py).
"""

from __future__ import annotations

import random
from collections.abc import Collection
from datetime import date
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.adult_onset import Course, Visit, results
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord
from synthetichealthdata.cohort.note_plans import result_plans
from synthetichealthdata.cohort.rendering import Context, _day, _moment
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.visits import blood_pressure

DENIED = "No polyuria, polydipsia or weight loss."
TEST_NAMES = {"ACR": "uACR", "EUC": "EUC", "LIPIDS": "lipids"}


def onset_notes(
    record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo
) -> list[Document]:
    """A note for each visit of the course, oldest first."""
    return [_note(record, course, v, n, rng, zone) for n, v in enumerate(course.visits, 1)]


def _on(record: PatientRecord, day: date) -> Episode:
    return next(e for e in record.episodes if e.collected.date() == day)


def _hba1c(record: PatientRecord, day: date) -> tuple[str, str]:
    """The HbA1c of a collection as the laboratory prints it: ("6.8", "51")."""
    found = results(_on(record, day))
    return f"{found['hba1c_ngsp'].value:.1f}", f"{found['hba1c_ifcc'].value:.0f}"


def _both(record: PatientRecord, day: date) -> str:
    return "HbA1c {}% ({} mmol/mol)".format(*_hba1c(record, day))


def _listed(names: list[str]) -> str:
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def _red_cells(record: PatientRecord, day: date) -> tuple[str, list[str], dict[str, str]]:
    """The red cell check of a collection: (what the results line says, what the plan does about
    it, the values as facts). An abnormal one is named and followed up but does not hold up the
    diagnosis: anaemia lowers HbA1c, and iron deficiency raises it by about 0.1 percentage
    points (Ford 2011, doi:10.1111/j.1753-0407.2010.00100.x)."""
    found = results(_on(record, day))
    facts = {a: f"{found[a].value:.0f}" for a in ("haemoglobin", "ferritin")}
    words = f"Haemoglobin {facts['haemoglobin']} g/L, ferritin {facts['ferritin']} ug/L: "
    if found["ferritin"].flag.startswith("L"):
        plan = result_plans(record, day, {"ferritin": found["ferritin"]})
        return f"{words}iron deficiency, which raises HbA1c only slightly.", plan, facts
    if found["haemoglobin"].flag.startswith("L"):
        advanced = Context(record, day).ckd_stage() in ("G4", "G5", "G5D")
        cause = "likely of chronic kidney disease" if advanced else "cause to be established"
        plan = [f"Anaemia with normal iron stores, {cause}."]
        return f"{words}anaemia, which lowers HbA1c and does not explain it.", plan, facts
    return f"{words}no anaemia or iron deficiency to explain it.", [], facts


def _note(
    record: PatientRecord, course: Course, visit: Visit, n: int, rng: random.Random, zone: ZoneInfo
) -> Document:
    over = visit.kind == "remission"
    title = "Diabetes review: remission" if over else "New diagnosis: type 2 diabetes"
    systolic, diastolic = blood_pressure(record, visit.day, rng, parameters()["blood_pressure"])
    pulse = round(rng.gauss(72, 9))
    fibrillation = any(
        c.concept == "atrial_fibrillation" and c.active_on(visit.day) for c in record.conditions
    )
    latest = visit.tests[-1]
    pct, ifcc = _hba1c(record, latest)
    facts: dict[str, Any] = {"hba1c_ngsp": pct, "hba1c_ifcc": ifcc}
    if over:
        subjective, shown, plan = _remission(record, visit)
    else:
        check, about_it, values = _red_cells(record, latest)
        facts |= values
        subjective, shown, plan = _diagnosis(record, course, visit, check, about_it)
    text = "\n".join(
        [
            title,
            f"S: {subjective}",
            f"Results: {shown}",
            f"O: BP {systolic}/{diastolic}, HR {pulse} "
            f"{'irregularly irregular' if fibrillation else 'regular'}.",
            "A/P:",
            *(f" - {line}" for line in plan),
        ]
    )
    return Document(
        id=f"{record.person.id}-NOTE-DM{n}",
        kind="progress_note",
        written=_moment(rng, visit.day, zone),
        author=record.gp,
        title=title,
        text=text,
        facts={"bp": f"{systolic}/{diastolic}", "pulse": pulse, "results": facts, "plan": plan},
    )


def _complaint(course: Course) -> str:
    if not course.onset.symptoms:
        return f"Attends for results. {DENIED}"
    return (
        "Thirst and passing urine often for some weeks, some weight loss. Attends for the result."
        if course.onset.level >= 64
        else "Tired, and passing urine more often for some weeks. Attends for the result."
    )


def _diagnosis(
    record: PatientRecord, course: Course, visit: Visit, check: str, about_it: list[str]
) -> tuple[str, str, list[str]]:
    late = visit.kind == "overlooked"
    first, latest = visit.tests[0], visit.tests[-1]
    started = next(
        (m for m in record.medications if m.drug == "metformin" and m.started == visit.day), None
    )
    if late:
        year = first.year
        subjective = "Attends to review results."
        shown = (
            f"{_both(record, latest)} on {_day(latest)}; {_both(record, first)} on {_day(first)} "
            f"was not followed up. {check}"
        )
        opening = (
            f"Type 2 diabetes, present since the {year} result. The delay explained to the patient."
        )
    else:
        subjective = _complaint(course)
        shown = f"{_both(record, latest)} on {_day(latest)}. {check}"
        opening = (
            "Type 2 diabetes with symptoms. Diagnosis discussed."
            if course.onset.symptoms
            else "Type 2 diabetes on HbA1c. Diagnosis discussed, and that early change can reverse "
            "it."
        )
    plan = [opening]
    lifestyle = "Diet, activity and weight plan started today"
    if started:
        plan += [f"{lifestyle}.", f"Start {started.line}."]
    else:
        plan.append(f"{lifestyle}; no new medicine for now.")
    plan += about_it
    asked = [TEST_NAMES[p] for p in course.first_tests[1]] if course.first_tests else []
    educator = " and to a diabetes educator" if course.onset.symptoms else ""
    tests = (
        f"{_listed(asked)} requested. " if asked else "Kidney, urine and lipid tests are recent. "
    )
    plan += [
        f"{tests}Referred for an eye check{educator}.",
        "Registered with the NDSS.",
        "HbA1c in 3 months; sooner if symptoms do not settle."
        if course.onset.symptoms
        else "HbA1c in 3 months."
        if started
        else "HbA1c in 3 months, then decide on medicine.",
    ]
    return subjective, shown, plan


def _remission(record: PatientRecord, visit: Visit) -> tuple[str, str, list[str]]:
    values = [f"{_hba1c(record, d)[0]}%" for d in visit.tests]
    return (
        "Attends for results. Has kept to the diet and activity plan. No glucose-lowering "
        "medicine.",
        f"HbA1c {_listed(values)} at {len(values)} tests, each 3 months or more apart, the last "
        f"on {_day(visit.tests[-1])}.",
        [
            "Type 2 diabetes in remission, taken off the current problem list.",
            "Diet and activity to continue: it often returns when they stop.",
            "HbA1c every 12 months.",
        ],
    )


def beside_the_notes(
    documents: tuple[Document, ...], record: PatientRecord, lasts: Collection[date]
) -> tuple[Document, ...]:
    """`documents` without the yearly review of results that one of a course's notes is
    already about: the GP writes one note of them, not two. `lasts` are the collections
    those notes are about, the latest of each."""
    routine = [e for e in record.episodes if "routine monitoring" in e.reasons]
    if not routine:
        return documents
    last = routine[-1].collected.date()
    if last not in lasts:
        return documents
    return tuple(d for d in documents if d.id != f"{record.person.id}-NOTE-1")
