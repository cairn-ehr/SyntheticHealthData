"""The documents of IgA nephropathy found in an adult's history (issue 120, step D1): the GP's notes
of the first visit (`-NOTE-GN1`), of the visit for the results (`GN2`) and of the one for the
nephrologist's second letter (`GN3`), the urine's microscopy and culture (`-GNU-1`) and the
ultrasound. The nephrologist's letters are in glomerular_letters.py.

Rendered from the record and its course (glomerular_course.py), after the draft notes of the design
(docs/superpowers/specs/2026-12-27-glomerular-adult-design.md), which the maintainer accepted on
2026-12-27. No document names the disease, or a stage of kidney disease, before the nephrologist's
second letter: until then it is only "to be considered". Wording for test data, not clinical
guidance (see documents.py).
"""

from __future__ import annotations

import random
import re
from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import glomerular, vasculitis
from synthetichealthdata.cohort.glomerular import Course
from synthetichealthdata.cohort.glomerular_course import staged
from synthetichealthdata.cohort.glomerular_letters import letters
from synthetichealthdata.cohort.kidney_diagnosis import _potassium_limit, pressure_allows
from synthetichealthdata.cohort.kidney_notes import (
    ADVICE,
    ADVICE_IN_HEART_FAILURE,
    CONTRACEPTION_UNTIL,
    PLANS,
    _note,
    printed,
)
from synthetichealthdata.cohort.model import Document, PatientRecord, Result
from synthetichealthdata.cohort.monitoring import ckd_plan
from synthetichealthdata.cohort.rendering import (
    Context,
    _day,
    _moment,
    _person,
    _planted_facts,
)
from synthetichealthdata.cohort.scans import renal_ultrasound
from synthetichealthdata.cohort.spec import parameters

KEY = "GN"
"""What the notes' ids say of the course, as kidney_notes.py has "CKD"."""
NO_NSAIDS = "NSAIDs to be avoided from now on"


def glomerular_documents(
    record: PatientRecord,
    course: Course | vasculitis.Course,
    written: tuple[Document, ...],
    rng: random.Random,
    zone: ZoneInfo,
    end: date,
) -> tuple[Document, ...]:
    """`written` with the documents of the course that are written before `end`, and without two
    that the course has its own of: the yearly review of results that its visits already follow,
    and another nephrologist's letter."""
    if isinstance(course, vasculitis.Course):
        # Imported here: that module uses this one's urine report.
        from synthetichealthdata.cohort import vasculitis_notes

        return vasculitis_notes.documents(record, course, written, rng, zone, end)
    # Each from a stream of its own, so that none moves the draws of another.
    streams = [random.Random(rng.random()) for _ in range(5)]
    # The course's nephrologist is the only one: no letter of an eGFR under 30 (letters.py).
    out = [
        d
        for d in written
        if d.specialty != "Nephrology" and not _followed_already(record, course, d)
    ]
    scans = 1 + sum(d.kind == "imaging_report" for d in out)
    planned: tuple[tuple[date, Callable[[random.Random], Document]], ...] = (
        (course.first, lambda r: _first_visit(record, course, r, zone)),
        (course.urine, lambda r: _urine(record, course, r, zone)),
        (course.ultrasound, lambda r: _ultrasound(record, course, r, zone, scans)),
        (course.results, lambda r: _results(record, course, r, zone)),
        (course.diagnosis, lambda r: _diagnosis(record, course, r, zone)),
    )
    out += [write(r) for (day, write), r in zip(planned, streams, strict=True) if day < end]
    numbers = [int(d.id.rsplit("-", 1)[1]) for d in out if d.kind == "specialist_letter"]
    out += letters(record, course, rng.random(), zone, end, 1 + max(numbers, default=0))
    return tuple(sorted(out, key=lambda d: d.written))


def _followed_already(record: PatientRecord, course: Course, d: Document) -> bool:
    """Whether `d` is the yearly review (`-NOTE-1`), written since the first visit, of a routine
    collection before the diagnosis: its raised uACR would be news in it, and it is not."""
    if d.id != f"{record.person.id}-NOTE-1" or d.written.date() < course.first:
        return False
    routine = [e.collected.date() for e in record.episodes if "routine monitoring" in e.reasons]
    return routine[-1] < course.diagnosis


def _first_visit(
    record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo
) -> Document:
    """Visible blood with a sore throat, or blood and protein on the dipstick of a visit for
    something else."""
    context = Context(record, course.first)
    nsaid = next((m.drug for m in record.taking(course.first) if m.drug_class == "nsaid"), None)
    reviewed = f"On {nsaid}: NSAID use to be reviewed with the results."
    if course.visible:
        title = "Dark urine"
        medicines = (
            "Taking medicines as prescribed." if context.medicines() else "No regular medicines."
        )
        subjective = (
            "Sore throat and fever for 3 days. Since yesterday urine the colour of cola, no pain, "
            "no clots. Had the same with a cold last year and did not come. No rash or joint "
            f"pains. {medicines}"
        )
        temperature = round(rng.uniform(37.5, 38.4), 1)
        examined = (
            f"T {temperature}. Throat red, no exudate. No oedema. Urine dipstick: blood +++, "
            "protein ++."
        )
        likely = "Visible blood in the urine with a throat infection: likely glomerular."
        relieved = any("paracetamol" in m.drug for m in record.taking(course.first))
        throat = "The paracetamol taken already will do" if relieved else "Paracetamol"
        pain = f"{throat} for the throat. {reviewed if nsaid else 'Avoid NSAIDs.'}"
    else:
        title = "Blood and protein in the urine"
        subjective = (
            "Attends for a blood pressure check. Dipstick done. No visible blood in the urine, no "
            "urinary symptoms."
        )
        examined = "No oedema. Urine dipstick: blood ++, protein ++."
        likely = "Blood and protein in the urine without symptoms: likely glomerular."
        pain = reviewed if nsaid else "Avoid NSAIDs."
    plan = [
        f"{likely} IgA nephropathy to be considered.",
        "Urine M/C/S with red cell morphology, uACR, EUC, FBC, C3, C4, ANCA and anti-GBM "
        "requested. Kidney ultrasound too.",
        pain,
        "Review with the results. Sooner if passing little urine, swelling or headache.",
    ]
    facts: dict[str, Any] = {"visit": "consultation", "results": {}}
    return _note(
        record, 1, course.first, title, subjective, None, plan, facts, rng, zone,
        key=KEY, examined=examined,
    )  # fmt: skip


def _urine(record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo) -> Document:
    """The microscopy and culture of the first urine: red cells from the glomeruli, no growth."""
    asked = (
        "Visible haematuria with sore throat" if course.visible else "Blood, protein on dipstick"
    )
    return urine_report(
        record, rng, zone, f"{record.person.id}-GNU-1", course.urine, course.collected,
        course.red_cells, course.casts, f"{asked}. ?glomerular",
    )  # fmt: skip


def urine_report(
    record: PatientRecord,
    rng: random.Random,
    zone: ZoneInfo,
    id_: str,
    reported: date,
    collected: date,
    red_cells: int,
    casts: bool,
    asked: str,
) -> Document:
    """A urine's microscopy and culture with `red_cells` from the glomeruli and no growth, of
    either glomerular disease: `asked` is the request's clinical notes."""
    by = _person(rng, record.laboratory)
    cells = "Dysmorphic red cells" + (" and casts suggest" if casts else " suggest")
    finding = {
        "key": "dysmorphic_red_cells",
        "finding": f"Dysmorphic red cells in the urine, {red_cells} x10^6/L",
        "term": "dysmorphic",
        "actionable": True,
        "decoy": False,
        "placement": "conclusion",
    }
    title = "Urine microscopy and culture"
    return Document(
        id=id_,
        kind="pathology_report",
        written=_moment(rng, reported, zone),
        author=by,
        recipient=record.gp,
        specialty="Microbiology",
        title=title,
        text="\n".join(
            [
                title.upper(),
                f"Specimen: Midstream urine. Collected {_day(collected)}.",
                f"Clinical notes: {asked}",
                f"Microscopy: Leucocytes <10 x10^6/L. Erythrocytes {red_cells} x10^6/L, "
                f"dysmorphic. {'Red cell casts' if casts else 'No casts'} seen.",
                "Culture: No growth.",
                f"Comment: {cells} bleeding from the glomeruli.",
                f"Reported by Dr {by.given} {by.family}, microbiologist.",
            ]
        ),
        facts={
            "section": "MB",
            "procedure": "URINEMCS",
            "collected": collected.isoformat(),
            "outcome": finding["key"],
            "organism": None,
            "susceptible": [],
            "resistant": [],
            **_planted_facts([finding]),
        },
    )


def cultures(
    course: Course | vasculitis.Course, reports: tuple[Document, ...], rng: random.Random
) -> tuple[Document, ...]:
    """`reports`, those of the patient's other illnesses (reports.further_reports), with urine
    cultures that agree with the disease: none around the first visit, which would have found it
    sooner, and red cells in each one since. They are known by then: no finding of the report.
    For vasculitis only the first holds (`vasculitis_notes.cultures`)."""
    if isinstance(course, vasculitis.Course):
        from synthetichealthdata.cohort import vasculitis_notes

        return vasculitis_notes.cultures(course, reports)
    cfg = glomerular.parameters()["iga"]
    low, high = (n // 10 for n in cfg["red_cells"])
    unseen = course.first - timedelta(days=cfg["no_culture_days"])
    out = []
    for d in reports:
        if d.facts.get("procedure") == "URINEMCS":
            cells, day = rng.randint(low, high) * 10, date.fromisoformat(d.facts["collected"])
            if unseen <= day <= course.results:
                continue
            if day > course.results:
                text = re.sub(r"Erythrocytes <?\d+", f"Erythrocytes {cells}", d.text)
                d = replace(d, text=text, facts=d.facts | {"red_cells": cells})
        out.append(d)
    return tuple(out)


def _ultrasound(
    record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo, number: int
) -> Document:
    """The ultrasound, normal, drawn until it has none of the findings that would stop a biopsy."""
    history = "Blood and protein in the urine. Assess renal size and exclude obstruction."
    context = Context(record, course.ultrasound)
    never = glomerular.parameters()["iga"]["not_on_ultrasound"]
    while True:
        scan = renal_ultrasound(context, rng, zone, number, normal=True, history=history)
        if not any(f["key"] in never for f in scan.facts["findings"]):
            return scan


def _first_results(record: PatientRecord, course: Course) -> dict[str, Result]:
    """The results of the first tests, by analyte."""
    return {
        r.analyte: r
        for e in record.episodes
        if e.collected.date() == course.collected
        for p in e.panels
        for r in p.results
    }


def _results(record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo) -> Document:
    """The visit about the first tests: the GP refers, and an NSAID stops."""
    of_day = _first_results(record, course)
    value = {k: printed(of_day[k]) for k in ("uacr", "egfr", "creatinine")}
    casts = "with casts" if course.casts else "no casts"
    # The size and the echo only: the scan may show something else beside them (findings.py), which
    # the note does not deny.
    shown = (
        f"urine red cells {course.red_cells} x10^6/L, dysmorphic, {casts}; no growth. "
        f"uACR {value['uacr']} mg/mmol. eGFR {value['egfr']}, creatinine {value['creatinine']} "
        "umol/L. C3, C4, ANCA and anti-GBM normal. Ultrasound: kidneys of normal size and "
        "echogenicity."
    )
    reduced = f" and eGFR {value['egfr']}" if of_day["egfr"].value < 60 else ""
    stop = f"Stop {course.stopped}: {NO_NSAIDS}." if course.stopped else "Avoid NSAIDs."
    plan = [
        "Blood and albumin in the urine from the glomeruli, cause not established. Explained.",
        f"Refer to nephrology: glomerular haematuria with uACR {value['uacr']}{reduced}.",
        f"{stop} Repeat EUC and uACR in 4 weeks.",
    ]
    subjective = (
        "Throat better, urine clear again. Well."
        if course.visible
        else "Attends for results. Well. No urinary symptoms."
    )
    facts = {"results": value | {"red_cells": str(course.red_cells)}}
    return _note(
        record, 2, course.results, "Review of results", subjective, shown, plan, facts, rng, zone,
        key=KEY,
    )  # fmt: skip


def _acei_line(record: PatientRecord, course: Course, potassium: Result) -> str:
    """What the note of the diagnosis says of the ACE inhibitor or ARB the nephrologist asked for:
    started, already taken, or why not."""
    day = course.diagnosis
    # By the record: the course's own, or one it starts that day for something else.
    begun = next(
        (m for m in record.medications if m.drug_class == "acei_arb" and m.started == day), None
    )
    if begun is not None:
        fertile = record.person.sex == "female" and record.person.age_on(day) < CONTRACEPTION_UNTIL
        pregnancy = " Not to be taken in pregnancy: contraception discussed." if fertile else ""
        return f"Start {begun.line}. EUC in 1 to 2 weeks.{pregnancy}"
    had = [m for m in record.medications if m.drug_class == "acei_arb" and m.started < day]
    if taken := next((m for m in had if m.active_on(day)), None):
        return f"Already on {taken.drug}."
    if had:
        return f"{had[-1].drug.capitalize()} stopped before: no ACE inhibitor or ARB for now."
    if potassium.value >= _potassium_limit():
        return f"Potassium {printed(potassium)}: no ACE inhibitor or ARB for now."
    assert course.pressure is not None  # read at the visit (glomerular_course.played)
    if not pressure_allows(False, course.pressure, "A3", parameters()["onset"]["ckd"]):
        return f"BP {course.pressure[0]}/{course.pressure[1]}: no ACE inhibitor or ARB for now."
    return "ACE inhibitor or ARB discussed, not started today."


def _diagnosis(
    record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo
) -> Document:
    """The visit about the nephrologist's second letter, at which both conditions go on record."""
    day = course.diagnosis
    known = Context(record, day)
    stage, category = staged(known)
    latest = {k: known.results()[k] for k in ("egfr", "uacr", "potassium")}
    value = {k: printed(r) for k, (r, _) in latest.items()}
    on = {k: _day(e.collected) for k, (_, e) in latest.items()}
    shown = (
        f"eGFR {value['egfr']} on {on['egfr']}. uACR {value['uacr']} mg/mmol on {on['uacr']}. "
        f"Potassium {value['potassium']} mmol/L."
    )
    failing = any(c.concept == "heart_failure" and c.active_on(day) for c in record.conditions)
    plan = [
        f"Kidney biopsy of {_day(course.biopsy)}: IgA nephropathy. CKD {stage} {category} by "
        "KDIGO. Diagnosis discussed.",
        f"{_acei_line(record, course, latest['potassium'][0])} BP target 120/70.",
        "Avoid NSAIDs.",
        ADVICE_IN_HEART_FAILURE if failing else ADVICE,
        "Sick day plan explained.",
        PLANS[ckd_plan(stage, category)],
    ]
    return _note(
        record, 3, day, "IgA nephropathy", "Attends about the nephrologist's letter. Well.", shown,
        plan, {"results": value}, rng, zone, course.pressure, key=KEY,
    )  # fmt: skip
