"""The hospital's side of ANCA-associated vasculitis found in an adult's history (issue 120, step
D2): the discharge summary of the admission, and the nephrologist's two letters, six to eight
weeks and six months after the discharge.

Rendered from the record and its course (vasculitis_course.py), after the draft of the design
(docs/superpowers/specs/2026-12-27-glomerular-adult-design.md), ruled on 2026-12-27. The summary is
laid out as the adults' other summaries are (discharge.py) and is the first document that names
the disease. Neither letter uses the words advice.py reads as a nephrologist's advice to start a
medicine: what restarts is in the record already (vasculitis_course.played). Wording for test data,
not clinical guidance (see documents.py).
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import glomerular
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.discharge import _names
from synthetichealthdata.cohort.equations import kdigo_g
from synthetichealthdata.cohort.identity import HOSPITAL, RENAL_CLINIC
from synthetichealthdata.cohort.kidney_notes import printed
from synthetichealthdata.cohort.letters import _letter
from synthetichealthdata.cohort.model import Document, PatientRecord, Result
from synthetichealthdata.cohort.rendering import (
    Context,
    _day,
    _listed,
    _moment,
    _person,
    albuminuria_category,
    patient_named,
)
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.vasculitis import Course
from synthetichealthdata.cohort.vasculitis_course import REASON
from synthetichealthdata.cohort.workdays import working_day

UNIT = "Nephrology"
DISEASE = "ANCA-associated vasculitis"
NAMED = {
    "anti_mpo": "microscopic polyangiitis, anti-MPO positive",
    "anti_pr3": "granulomatosis with polyangiitis, anti-PR3 positive",
}
"""The disease by its antibody, as the summary names it, for everyone: the two are not drawn
apart from the antibody (the design's "As built: D2", call 12)."""
ACTIONS = (
    ("repeat_bloods", "Please check EUC, FBC and CRP every 2 weeks, results to the renal clinic.",
     "EUC, FBC and CRP", 14),
    ("no_live_vaccines", "No live vaccines while on rituximab and prednisolone.",
     "live vaccines", None),
    ("avoid_nsaids", "Please avoid NSAIDs in future.", "avoid NSAIDs", None),
)  # fmt: skip
"""What the summary asks of the GP: (key, the words, the term a reader looks for, within days)."""


def _first_tests(record: PatientRecord, course: Course) -> dict[str, Result]:
    """The results of the GP's first tests and of the antibodies added to them, by analyte."""
    return {
        r.analyte: r
        for e in record.episodes
        if e.collected.date() == course.collected
        for p in e.panels
        for r in p.results
    }


def summary(record: PatientRecord, course: Course, rng: random.Random, zone: ZoneInfo) -> Document:
    """The discharge summary of the admission, written on the day of the discharge. `record` has
    the admission, the first tests and the report of the antibodies (`vasculitis_course`)."""
    cfg, p = glomerular.parameters()["anca"], record.person
    # Numbered by the admission's place among the record's, as documents.py numbers the others.
    number, a = next((n, a) for n, a in enumerate(record.admissions, 1) if a.reason == REASON)
    hospital = HOSPITAL.format(state=p.state)
    rmo, consultant = _person(rng, hospital), _person(rng, hospital)
    stay = (a.discharged - a.admitted).days
    known, tests = Context(record, a.discharged), _first_tests(record, course)
    # The hospital's own creatinines are not the practice's results. The highest is the GP's
    # first, which was taken at the level the illness held it at ([anca] `creatinine_times`);
    # the one at the discharge is the usual one of that day, which the GP's next tests start from.
    highest, out = round(tests["creatinine"].value), round(course.leaves_with)
    diagnosis = f"{DISEASE} ({NAMED[course.antibody]}) with kidney involvement"

    taken = record.taking(a.discharged)
    started = [m for m in taken if m.started == a.discharged and m.drug in cfg["medicines"]]
    stopped = [
        m for m in record.medications if m.drug_class in a.withheld and m.stopped == a.admitted
    ]
    ceased = [m for m in stopped if m.drug_class in cfg["ceased"]]
    withheld = [m for m in stopped if m.drug_class not in cfg["ceased"]]

    symptoms = "".join(
        text
        for present, text in (
            (course.nose, ", blood-stained nasal crusts"),
            (course.cough, ", a dry cough"),
            (course.rash, ", a purpuric rash on the shins"),
        )
        if present
    )
    presenting = (
        f"{course.weeks} weeks of tiredness, poor appetite and weight loss of about "
        f"{course.weight_loss} kg, with aching joints{symptoms}. Referred by the GP with a "
        f"creatinine of {printed(tests['creatinine'])} umol/L."
    )
    told = [
        f"Kidney biopsy: pauci-immune crescentic glomerulonephritis, crescents in "
        f"{course.crescents} of {course.glomeruli} glomeruli. Methylprednisolone 500 mg IV daily "
        f"for 3 days, then prednisolone. First dose of rituximab 1 g on {_day(course.rituximab)}. "
        f"Creatinine {highest} umol/L at its highest, {out} at discharge. No dialysis needed."
    ]
    if any("sulfamethoxazole" in m.drug for m in started):
        told.append("Trimethoprim with sulfamethoxazole started against Pneumocystis.")
    for drugs, verb in ((withheld, "withheld on admission"), (ceased, "stopped for good")):
        if drugs:
            names = _names([m.drug for m in drugs])
            told.append(f"{names.capitalize()} {'was' if len(drugs) == 1 else 'were'} {verb}.")
    antibody = ANALYTES[course.antibody].display
    other = ANALYTES["anti_pr3" if course.antibody == "anti_mpo" else "anti_mpo"].display
    investigations = [
        f"{antibody} {printed(tests[course.antibody])} IU/mL; {other} and anti-GBM negative.",
        f"CRP {printed(tests['crp'])} mg/L and haemoglobin {printed(tests['haemoglobin'])} g/L "
        f"on the GP's tests of {_day(course.collected)}.",
        "Urine: red cells and red cell casts.",
    ]

    buried_share = parameters()["admissions"]["buried_share"]
    actions: list[dict[str, Any]] = []
    follow_up = ["GP review within 1 week of discharge."]
    for key, text, term, within in ACTIONS:
        placement = "course_only" if rng.random() < buried_share else "follow_up"
        (told if placement == "course_only" else follow_up).append(text)
        actions.append(
            {
                "key": key,
                "action": text,
                "term": term,
                "within_days": within,
                "placement": placement,
            }
        )
    # Two weeks after the first, as an outpatient: on a day the day unit works.
    second = working_day(course.rituximab + timedelta(days=14))
    follow_up += [
        f"Rituximab: second dose {_day(second)}, day unit, then every six months.",
        "Renal clinic in 6 weeks.",
    ]

    new = {m.drug for m in started}
    medicines = [m.line + (" [NEW]" if m.drug in new else "") for m in taken]
    changes = (
        [f"NEW: {m.drug}, for vasculitis." for m in started]
        + [f"WITHHELD: {m.drug}, kidney function." for m in withheld]
        + [f"CEASED: {m.drug}, vasculitis of the kidneys." for m in ceased]
    )
    problems = Context(record, a.admitted).problems()
    text = "\n".join(
        [
            f"{hospital.upper()}",
            "DISCHARGE SUMMARY",
            f"Patient: {patient_named(record, hospital, a.discharged)[0]}",
            f"Admitted: {_day(a.admitted)}  Discharged: {_day(a.discharged)}  "
            f"Length of stay: {stay} days",
            f"Unit: {UNIT}, under Dr {consultant.given} {consultant.family}",
            f"GP: Dr {record.gp.given} {record.gp.family}, {record.gp.practice}",
            "",
            f"Principal diagnosis: {diagnosis}",
            "Comorbidities:",
            *_listed(problems, "nil"),
            "",
            f"Presenting complaint: {presenting}",
            "",
            "Clinical course:",
            " ".join(told),
            "",
            "Investigations:",
            *_listed(investigations, "nil"),
            "",
            "Allergies and adverse reactions:",
            *_listed(known.allergies(), "no known allergies"),
            "",
            "Medications on discharge:",
            *_listed(medicines, "nil regular"),
            "Medication changes:",
            *_listed(changes, "no changes to regular medicines"),
            "",
            "Follow-up:",
            *_listed(follow_up, "nil"),
            "",
            f"Dr {rmo.given} {rmo.family}, Resident Medical Officer, for Dr {consultant.given} "
            f"{consultant.family}, {UNIT}",
        ]
    )

    def change(kind: str, entries: list[Any]) -> list[dict[str, str]]:
        return [{"drug": m.drug, "drug_class": m.drug_class, "change": kind} for m in entries]

    return Document(
        id=f"{p.id}-DS-{number}",
        kind="discharge_summary",
        written=_moment(rng, a.discharged, zone),
        author=rmo,
        recipient=record.gp,
        specialty=UNIT,
        title="Discharge summary",
        text=text,
        facts={
            "admission": {
                "reason": a.reason,
                "diagnosis": diagnosis,
                "hospital": hospital,
                "unit": UNIT,
                "admitted": a.admitted.isoformat(),
                "discharged": a.discharged.isoformat(),
                "length_of_stay_days": stay,
                "arrived_as": None,
            },
            "problems": problems,
            "medications": medicines,
            "allergies": known.allergies(),
            "antibiotics": [],
            "medication_changes": change("started", started)
            + change("withheld", withheld)
            + change("ceased", ceased),
            "hospital_results": {"creatinine_umol_l": [highest, out]},
            "gp_actions": actions,
        },
    )


def letters(
    record: PatientRecord,
    course: Course,
    rng_seed: float,
    zone: ZoneInfo,
    end: date,
    first_number: int,
) -> list[Document]:
    """The letters of the course written before `end`, numbered from `first_number`.

    `rng_seed` is a uniform draw. Each letter's specialist is drawn from the same start, so one
    nephrologist writes both; the hours come from a stream beside it (as glomerular_letters.py).
    """
    beside = random.Random(rng_seed + 1)
    moments = [_moment(beside, day, zone) for day in course.letters]
    clinic = RENAL_CLINIC.format(state=record.person.state)
    out: list[Document] = []
    for write, day, moment in zip((_first, _second), course.letters, moments, strict=True):
        if day >= end:
            break
        known = Context(record, day)
        impression, advice = write(known, course)
        letter = _letter(
            known, random.Random(rng_seed), zone, UNIT, clinic, DISEASE, impression, advice,
            first_number + len(out), "I reviewed {called} today.",
        )  # fmt: skip
        out.append(replace(letter, written=moment))
    return out


def _latest(known: Context, analyte: str) -> str:
    """The latest result on file, as the letters quote it: "41 on 03/05/2026"."""
    result, taken = known.results()[analyte]
    return f"{printed(result)} on {_day(taken.collected)}"


def _first(known: Context, course: Course) -> tuple[str, list[str]]:
    """Six to eight weeks on: what was withheld comes back, or stays off
    (vasculitis_course.played)."""
    record, cfg = known.record, glomerular.parameters()["anca"]
    weeks = (known.day - course.rituximab).days // 7
    creatinine = printed(known.results()["creatinine"][0])
    impression = (
        f"{DISEASE} with kidney involvement, {weeks} weeks after rituximab. Creatinine "
        f"{creatinine} umol/L, eGFR {_latest(known, 'egfr')}."
    )
    held = [
        m.drug
        for m in record.medications
        if m.stopped == course.admitted and m.drug_class in cfg["withheld"]
    ]
    off = [drug for drug in held if drug not in course.back]
    advice = [
        *([f"Restarted today: {_names(list(course.back))}."] if course.back else []),
        *([f"Not restarted: {_names(off)}, stopped."] if off else []),
        "Prednisolone reducing by the plan.",
        "EUC, FBC and CRP every 2 weeks until 3 months after discharge, then monthly.",
        "No NSAIDs. No live vaccines.",
        "Review in renal clinic in 4 months.",
    ]
    return impression, advice


def _second(known: Context, course: Course) -> tuple[str, list[str]]:
    """Six months on: in remission, with the stage of the day where kidney disease has lasted."""
    record = known.record
    chronic = ""
    if course.stage is not None:  # on record since the GP's kidney review
        egfr, uacr = (known.results()[k][0].value for k in ("egfr", "uacr"))
        chronic = f", CKD {kdigo_g(egfr)} {albuminuria_category(uacr)} by KDIGO"
    impression = f"{DISEASE} in remission on rituximab. eGFR {_latest(known, 'egfr')}{chronic}."
    last = next(
        m.stopped or m.planned_end  # planned: the history ends before the prednisolone does
        for m in record.medications
        if m.drug == "prednisolone" and m.started == course.discharged
    )
    assert last is not None  # the course of a year (vasculitis_course.discharge_medicines)
    covered = any("sulfamethoxazole" in m.drug for m in record.taking(known.day))
    advice = [
        f"Prednisolone 5 mg daily until {_day(last)}.",
        "Rituximab every six months with the renal unit.",
        *(["Trimethoprim with sulfamethoxazole to continue."] if covered else []),
        "EUC and FBC every 3 months with the practice.",
        "Review in renal clinic in 6 months.",
    ]
    return impression, advice
