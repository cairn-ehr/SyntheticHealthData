"""The GP's notes of type 2 diabetes found during an adult's history: the diagnosis, a result
that cannot be relied on, a repeat that is not raised, and the day the diagnosis is lifted.

Rendered from the record and its course (adult_onset.py), after the example notes the
maintainer read on 2026-12-17 (docs/superpowers/specs/2026-12-16-adult-onset-diabetes-design.md).
Wording for test data, not clinical guidance (see documents.py).
"""

from __future__ import annotations

import random
from datetime import date
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.adult_onset import Course, Visit, red_cell_doubt, results, trend
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord
from synthetichealthdata.cohort.note_plans import result_plans
from synthetichealthdata.cohort.rendering import Context, _day, _moment
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.visits import blood_pressure

DENIED = "No polyuria, polydipsia or weight loss."
DOUBT = {"ferritin": "iron deficiency", "haemoglobin": "anaemia"}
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


def _checked(record: PatientRecord, visit: Visit) -> tuple[str, str | None, dict[str, str]]:
    """(the red cell check in words, what it found wrong, the values as facts)."""
    assert visit.checked is not None
    found = results(_on(record, visit.checked))
    facts = {a: f"{found[a].value:.0f}" for a in ("haemoglobin", "ferritin")}
    doubt = red_cell_doubt(found, parameters()["onset"]["type_2_diabetes"]["checked"])
    words = f"Haemoglobin {facts['haemoglobin']} g/L, ferritin {facts['ferritin']} ug/L"
    return words, DOUBT.get(doubt or ""), facts


def _note(
    record: PatientRecord, course: Course, visit: Visit, n: int, rng: random.Random, zone: ZoneInfo
) -> Document:
    title = {
        "diagnosis": "New diagnosis: type 2 diabetes",
        "overlooked": "New diagnosis: type 2 diabetes",
        "remission": "Diabetes review: remission",
    }.get(visit.kind, "Results review: HbA1c")
    systolic, diastolic = blood_pressure(record, visit.day, rng, parameters()["blood_pressure"])
    pulse = round(rng.gauss(72, 9))
    fibrillation = any(
        c.concept == "atrial_fibrillation" and c.active_on(visit.day) for c in record.conditions
    )
    latest = visit.tests[-1]
    pct, ifcc = _hba1c(record, latest)
    facts: dict[str, Any] = {"hba1c_ngsp": pct, "hba1c_ifcc": ifcc}
    if visit.kind == "remission":
        subjective, shown, plan = _remission(record, visit)
    else:
        check, doubt, values = _checked(record, visit)
        facts |= values
        if visit.kind in ("diagnosis", "overlooked"):
            subjective, shown, plan = _diagnosis(record, course, visit, check)
        else:
            subjective, shown, plan = _undecided(record, course, visit, check, doubt)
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


def _complaint(course: Course, again: bool) -> str:
    if again:
        symptoms = "Symptoms continue." if course.onset.symptoms else DENIED
        return f"Attends for the repeat results. {symptoms}"
    if not course.onset.symptoms:
        return f"Attends for results. {DENIED}"
    return (
        "Thirst and passing urine often for some weeks, some weight loss. Attends for the result."
        if course.onset.level >= 64
        else "Tired, and passing urine more often for some weeks. Attends for the result."
    )


def _diagnosis(
    record: PatientRecord, course: Course, visit: Visit, check: str
) -> tuple[str, str, list[str]]:
    late = visit.kind == "overlooked"
    first, latest = visit.tests[0], visit.tests[-1]
    started = next(
        (m for m in record.medications if m.drug == "metformin" and m.started == visit.day), None
    )
    sound = "no anaemia or iron deficiency to explain it."
    if late:
        year = first.year
        subjective = "Attends to review results."
        shown = (
            f"{_both(record, latest)} on {_day(latest)}; {_both(record, first)} on {_day(first)} "
            f"was not followed up. {check} on {_day(first)}: {sound}"
        )
        opening = (
            f"Type 2 diabetes, present since the {year} result. The delay explained to the patient."
        )
    else:
        subjective = _complaint(course, len(visit.tests) > 1)
        shown = f"{_both(record, latest)} on {_day(latest)}. {check}: {sound}"
        if len(visit.tests) > 1:
            pct = _hba1c(record, first)[0]
            shown += f" Earlier HbA1c {pct}% on {_day(first)} was not relied on."
        opening = (
            "Type 2 diabetes with symptoms. Diagnosis discussed."
            if course.onset.symptoms
            else "Type 2 diabetes on HbA1c. Diagnosis discussed, and that early change can reverse "
            "it."
        )
    plan = [opening]
    # After a result that was not relied on, the plan was started at that visit.
    going = len(visit.tests) > 1 and not late
    lifestyle = f"Diet, activity and weight plan {'to continue' if going else 'started today'}"
    if started:
        plan += [f"{lifestyle}.", f"Start {started.line}."]
    else:
        plan.append(f"{lifestyle}; no new medicine for now.")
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


def _undecided(
    record: PatientRecord, course: Course, visit: Visit, check: str, doubt: str | None
) -> tuple[str, str, list[str]]:
    """An HbA1c on which no diagnosis is made: the red cell check is abnormal (ruling 7), or a
    repeat is not raised."""
    latest, earlier = visit.tests[-1], visit.tests[:-1]
    shown = f"{_both(record, latest)} on {_day(latest)}. {check}."
    if earlier:
        shown += " Earlier HbA1c " + ", ".join(
            f"{_hba1c(record, d)[0]}% on {_day(d)}" for d in earlier
        )
        shown += "."
    if doubt:
        plan = [
            f"HbA1c not reliable with {doubt}: the figure is not used, and no diagnosis of "
            "diabetes is made on it."
        ]
    else:
        plan = ["Red cell check normal and HbA1c below 6.5%: no diagnosis of diabetes."]
    if earlier:
        readings = [results(_on(record, d))["hba1c_ifcc"].value for d in visit.tests]
        plan.append(f"HbA1c trend: {trend(readings, course.cfg['trend_change'])}.")
    found = results(_on(record, latest))
    if doubt == DOUBT["ferritin"]:
        plan += result_plans(record, visit.day, {"ferritin": found["ferritin"]})
    elif doubt:
        advanced = Context(record, visit.day).ckd_stage() in ("G4", "G5", "G5D")
        plan.append(
            "Anaemia with normal iron stores, "
            + ("likely of chronic kidney disease." if advanced else "cause to be established.")
        )
    plan.append(
        "Diet, activity and weight plan. HbA1c, full blood count and iron studies in 3 months."
    )
    return _complaint(course, bool(earlier)), shown, plan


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
    documents: tuple[Document, ...], record: PatientRecord, course: Course
) -> tuple[Document, ...]:
    """`documents` without the yearly review of results that one of the course's notes is
    already about: the GP writes one note of them, not two."""
    routine = [e for e in record.episodes if "routine monitoring" in e.reasons]
    if not routine:
        return documents
    last = routine[-1].collected.date()
    if not any(v.tests[-1] == last for v in course.visits):
        return documents
    return tuple(d for d in documents if d.id != f"{record.person.id}-NOTE-1")
