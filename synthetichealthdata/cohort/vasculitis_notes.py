"""The documents of ANCA-associated vasculitis found in an adult's history (issue 120, step D2): the
GP's notes of the first visit (`-NOTE-AAV1`), of the visit about the creatinine, which sends the
patient to hospital (`AAV2`), of the visit after the discharge (`AAV3`) and of the kidney review
three months on (`AAV4`), and the urine's microscopy and culture (`-AAVU-1`). The discharge summary
and the nephrologist's letters are in vasculitis_summary.py.

Rendered from the record and its course (vasculitis_course.py), after the draft notes of the design
(docs/superpowers/specs/2026-12-27-glomerular-adult-design.md), ruled on 2026-12-27. No document
names the disease before the discharge summary, nor chronic kidney disease before the note of the
kidney review: the note that sends the patient in says "?ANCA vasculitis". Wording for test data,
not clinical guidance (see documents.py).
"""

from __future__ import annotations

import random
from collections.abc import Callable
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import glomerular
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.glomerular_notes import urine_report
from synthetichealthdata.cohort.kidney_notes import PLANS, _note, printed
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.monitoring import ckd_plan
from synthetichealthdata.cohort.onset_notes import _listed
from synthetichealthdata.cohort.rendering import Context, _day
from synthetichealthdata.cohort.vasculitis import Course
from synthetichealthdata.cohort.vasculitis_summary import letters, summary

KEY = "AAV"
"""What the notes' ids say of the course, as kidney_notes.py has "CKD"."""
FIRST_TESTS = ("creatinine", "egfr", "potassium", "crp", "haemoglobin")
"""What the note about the first results quotes of them."""


def documents(
    record: PatientRecord,
    course: Course,
    written: tuple[Document, ...],
    rng: random.Random,
    zone: ZoneInfo,
    end: date,
) -> tuple[Document, ...]:
    """`written` with the documents of the course that are written before `end`, and without two
    that the course has its own of: the yearly review of results that its visits already follow,
    and a letter from a nephrologist who would not know of the illness. `record` is the played
    one, with the course's episodes and the report of the antibodies."""
    # Each from a stream of its own, so that none moves the draws of another.
    streams = [random.Random(rng.random()) for _ in range(6)]
    out = [
        d
        for d in written
        if d.specialty != "Nephrology" and not _followed_already(record, course, d)
    ]
    planned: tuple[tuple[date, Callable[[random.Random], Document]], ...] = (
        (course.first, lambda r: _first_visit(record, course, r, zone)),
        (course.urine, lambda r: _urine(record, course, r, zone)),
        (course.admitted, lambda r: _called_back(record, course, r, zone)),
        (course.discharged, lambda r: summary(record, course, r, zone)),
        (course.review, lambda r: _after_hospital(record, course, r, zone)),
        (course.kidney_review, lambda r: _kidney_review(record, course, r, zone)),
    )
    out += [write(r) for (day, write), r in zip(planned, streams, strict=True) if day < end]
    numbers = [int(d.id.rsplit("-", 1)[1]) for d in out if d.kind == "specialist_letter"]
    out += letters(record, course, rng.random(), zone, end, 1 + max(numbers, default=0))
    return tuple(sorted(out, key=lambda d: d.written))


def _followed_already(record: PatientRecord, course: Course, d: Document) -> bool:
    """Whether `d` is the yearly review (`-NOTE-1`), written since the first visit, of a routine
    collection before the kidney review: the illness would be news in it, and it is not."""
    if d.id != f"{record.person.id}-NOTE-1" or d.written.date() < course.first:
        return False
    routine = [e.collected.date() for e in record.episodes if "routine monitoring" in e.reasons]
    return routine[-1] < course.kidney_review


def cultures(course: Course, reports: tuple[Document, ...]) -> tuple[Document, ...]:
    """`reports`, those of the patient's other illnesses (reports.further_reports), without a urine
    culture from the weeks before the first visit to the admission: its microscopy would have
    shown the blood, and the illness would have been found by it."""
    unseen = course.first - timedelta(days=glomerular.parameters()["anca"]["no_culture_days"])
    return tuple(
        d
        for d in reports
        if d.facts.get("procedure") != "URINEMCS"
        or not unseen <= date.fromisoformat(d.facts["collected"]) <= course.admitted
    )


def _first_visit(
    record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo
) -> Document:
    """Weeks of tiredness and weight loss, with nothing to explain them: the GP asks for tests."""
    nose = " Blood-stained crusts from the nose." if course.nose else ""
    subjective = (
        f"Tired and off food for {course.weeks} weeks, lost about {course.weight_loss} kg. Aching "
        f"shoulders and knees.{nose} {'Dry cough.' if course.cough else 'No cough.'} Passing urine "
        "normally."
    )
    rash = "Purpuric rash on both shins." if course.rash else "No rash."
    examined = f"T {round(rng.uniform(37.2, 37.8), 1)}. Pale. Chest clear. {rash}"
    plan = [
        "Unwell with weight loss, cause not clear.",
        "EUC, LFT, FBC, CRP and urine M/C/S requested.",
        "Review with the results.",
    ]
    return _note(
        record, 1, course.first, f"Tired for {course.weeks} weeks", subjective, None, plan,
        {"visit": "consultation", "results": {}}, rng, zone, key=KEY, examined=examined,
    )  # fmt: skip


def _urine(record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo) -> Document:
    """The microscopy and culture of the first urine: red cells and casts from the glomeruli."""
    return urine_report(
        record, rng, zone, f"{record.person.id}-{KEY}U-1", course.urine, course.collected,
        course.red_cells, True, "Tired, weight loss. ?cause",
    )  # fmt: skip


def _called_back(
    record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo
) -> Document:
    """The visit about the first results, the working day after them: to hospital the same day."""
    of_day = {
        r.analyte: r
        for e in record.episodes
        if e.collected.date() == course.collected
        for p in e.panels
        for r in p.results
    }
    # The latest creatinine before these tests, if the practice has one, shows how fast it rose.
    earlier = [
        (r, e)
        for e in record.episodes
        if e.collected.date() < course.collected
        for p in e.panels
        for r in p.results
        if r.analyte == "creatinine"
    ]
    value = {k: printed(of_day[k]) for k in FIRST_TESTS}
    before = ""
    if earlier:
        last, taken = earlier[-1]
        before = f" (creatinine {printed(last)} umol/L on {_day(taken.collected)})"
    shown = (
        f"creatinine {value['creatinine']} umol/L, eGFR {value['egfr']} on "
        f"{_day(course.collected)}{before}. Potassium {value['potassium']} mmol/L, CRP "
        f"{value['crp']} mg/L, haemoglobin {value['haemoglobin']} g/L."
    )
    plan = [
        "Rapidly failing kidneys with blood in the urine: ?ANCA vasculitis.",
        "Discussed with the renal registrar: to the emergency department now, letter given.",
        f"ANCA and anti-GBM added to the sample of {_day(course.collected)}.",
    ]
    if course.stopped:
        plan.append(f"{_listed(list(course.stopped)).capitalize()} not to be taken.")
    facts = {"results": value | {"creatinine_before": printed(earlier[-1][0]) if earlier else None}}
    return _note(
        record, 2, course.admitted, "Urgent result: creatinine",
        f"Called back about the result of {_day(course.collected)}. No worse.", shown, plan, facts,
        rng, zone, key=KEY, examined="Urine dipstick: blood +++, protein ++.",
    )  # fmt: skip


def _after_hospital(
    record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo
) -> Document:
    """The visit after the discharge, at which the practice files the summary: the disease goes on
    the problem list and the medicine list is brought up to date (vasculitis_course.played)."""
    days = (course.review - course.discharged).days
    plan = [
        "ANCA-associated vasculitis, on prednisolone (reducing) and rituximab with the renal unit. "
        "Medicine list updated.",
    ]
    # The antibodies came to the practice while the patient was in hospital.
    raised = [
        r
        for e in record.episodes
        if e.id.endswith("-G001")
        for p in e.panels
        for r in p.results
        if r.analyte == course.antibody
    ]
    value = {}
    if raised:
        name, titre = ANALYTES[course.antibody].display, printed(raised[0])
        value = {course.antibody: titre}
        plan.append(
            f"{name} {titre} IU/mL on the result that came while in hospital: known to the renal "
            "team."
        )
    plan += [
        "EUC, FBC and CRP every 2 weeks; forms given.",
        "Fever or breathlessness: to be seen the same day. No NSAIDs.",
    ]
    subjective = (
        f"Home for {days} day{'s' if days > 1 else ''}. Stronger, eating. Sleeping badly on the "
        "prednisolone."
    )
    return _note(
        record, 3, course.review, "Review after hospital", subjective, None, plan,
        {"results": value}, rng, zone, key=KEY,
    )  # fmt: skip


def _kidney_review(
    record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo
) -> Document:
    """The visit three months on: kidney disease that has lasted is chronic, and is on record with
    its stage (vasculitis_course.played); kidneys that recovered are said to have."""
    latest = {k: Context(record, course.kidney_review).results()[k] for k in ("egfr", "uacr")}
    value = {k: printed(r) for k, (r, _) in latest.items()}
    on = {k: _day(e.collected) for k, (_, e) in latest.items()}
    shown = f"eGFR {value['egfr']} on {on['egfr']}. uACR {value['uacr']} mg/mmol on {on['uacr']}."
    if course.stage is None:
        plan = [f"Kidney function recovered: eGFR {value['egfr']}. No chronic kidney disease."]
    else:
        stage, category = course.stage
        plan = [
            f"Chronic kidney disease {stage} {category} by KDIGO, after ANCA-associated "
            "vasculitis: on the problem list. No further tests for a cause: under the renal unit.",
            "Avoid NSAIDs.",
            PLANS[ckd_plan(stage, category)],
        ]
    return _note(
        record, 4, course.kidney_review, "Kidney function after vasculitis",
        "Attends for review. Well.", shown, plan, {"results": value}, rng, zone, key=KEY,
    )  # fmt: skip
