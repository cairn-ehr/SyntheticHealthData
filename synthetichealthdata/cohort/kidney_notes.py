"""The documents of chronic kidney disease found during an adult's history: the GP's note of
the diagnosis, the pain management review after an NSAID is stopped, the urine report and
ultrasound requested at the diagnosis, and the nephrologist's letter where the GP refers
(kidney_referral.py).

Rendered from the record and its course (kidney_diagnosis.py), after the example notes of the
design (docs/superpowers/specs/2026-12-17-adult-onset-ckd-design.md). The maintainer judged
the wording on drawn examples on 2026-12-18, and had the advice on fluids and salt added.
Wording for test data, not clinical guidance (see documents.py).
"""

from __future__ import annotations

import random
from datetime import date
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import apsgn_adult, childdata, fibrillation, kidney_referral
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.kidney_albuminuria import ALBUMINURIA as ALBUMINURIA_LASTED
from synthetichealthdata.cohort.kidney_diagnosis import NEW, Course, Visit, free_day, span
from synthetichealthdata.cohort.model import Document, PatientRecord, Result
from synthetichealthdata.cohort.monitoring import ckd_plan
from synthetichealthdata.cohort.note_plans import CONDITION_NAMES
from synthetichealthdata.cohort.onset_notes import _listed, beside_the_notes
from synthetichealthdata.cohort.rendering import Context, _day, _moment
from synthetichealthdata.cohort.reports import urine_culture
from synthetichealthdata.cohort.scans import renal_ultrasound
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.visits import blood_pressure

ALBUMINURIA = {
    "A1": ", no albuminuria (A1)",
    "A2": " with microalbuminuria (A2)",
    "A3": " with macroalbuminuria (A3)",
    None: ", albuminuria not yet known",
}
PLANS = {
    "yellow": "Yellow action plan: review with eGFR and uACR every 12 months.",
    "orange": "Orange action plan: review every 3 to 6 months.",
    "red": "Red action plan: review every 1 to 3 months.",
}
"""The handbook's action plans, as the note names them; the intervals between collections
are [monitoring] `ckd_plan` in cohort.toml."""
AT_THE_DIAGNOSIS = "at the diagnosis of chronic kidney disease"
"""When an NSAID stopped, as the note of its pain management review says it."""
TEST_NAMES = {"ACR": "uACR", "FBC": "FBC", "LIPIDS": "lipids"}
ADVICE = "Advised to stay well hydrated and to restrict salt in the diet."
"""The advice the note of a diagnosis gives (ruled 2026-12-18)."""
ADVICE_IN_HEART_FAILURE = (
    "Fluid restriction reinforced, and the signs of dehydration explained (darker urine, dry "
    "mucous membranes, reduced skin turgor). Salt restriction emphasised."
)
"""And to a patient with heart failure, who is not told to drink more (ruled 2026-12-18)."""


CONTRACEPTION_UNTIL = 50
"""The age to which a woman who starts an ACE inhibitor or ARB has contraception discussed (KDIGO
2024, practice point 4.1.4, for "child-bearing potential"; the age is a judgement)."""


def printed(r: Result) -> str:
    """A result's value as the laboratory prints it."""
    return f"{r.comparator or ''}{r.value:.{ANALYTES[r.analyte].decimals}f}"


def kidney_documents(
    record: PatientRecord,
    course: Course,
    written: tuple[Document, ...],
    rng: random.Random,
    zone: ZoneInfo,
    end: date,
) -> tuple[Document, ...]:
    """`written` with the documents of the course that are written before `end`, and without
    the yearly review of the results that the note of the diagnosis is already about."""
    if course.diagnosed is None:
        return written
    assert course.urine is not None and course.ultrasound is not None
    # Each from a stream of its own, so that none moves the draws of another.
    for_notes, for_urine, for_scan = (random.Random(rng.random()) for _ in range(3))
    notes = [
        _diagnosis(record, course, v, for_notes, zone)
        if v.tests
        else pain_review_note(
            record, 2, v.day, course.stopped, course.diagnosed, AT_THE_DIAGNOSIS, for_notes, zone
        )
        for v in course.visits
    ]
    lasts = {v.tests[-1] for v in course.visits if v.tests}
    out = [*beside_the_notes(written, record, lasts), *notes]
    # The urine of the diagnosis: no casts and no growth, and red cells only in some of those found
    # by their albuminuria who had glomerulonephritis as a child: no share for anyone else was
    # found, and a glomerular disease found in an adult is a part of its own (issue 120).
    adult = childdata.apsgn()["adult"]
    for_red_cells, for_letter = random.Random(rng.random()), random.Random(rng.random())
    red_cells = (
        apsgn_adult.red_cells(for_red_cells, record.person.sex, adult)
        if _by_ratio(course) and record.has(apsgn_adult.CONCEPT)
        else None
    )
    cfg = parameters()["reports"]["urine_culture"]
    urine = urine_culture(
        record,
        for_urine,
        zone,
        course.urine,
        1 + sum(d.kind == "pathology_report" for d in out),
        {"results": [o for o in cfg["results"] if o["key"] == "no_growth"]},
        notes="New diagnosis of chronic kidney disease. "
        + ("?red cells ?casts." if _by_ratio(course) else "?casts."),
        casts="none seen",
        red_cells=red_cells,
    )
    if urine.written.date() < end:
        out.append(urine)
    day, normal = course.ultrasound
    obstructed = False
    if day < end:
        number = 1 + sum(d.kind == "imaging_report" for d in out)
        scan = renal_ultrasound(Context(record, day), for_scan, zone, number, course.stage, normal)
        obstructed = any(f["key"] == "hydronephrosis" for f in scan.facts["findings"])
        out.append(scan)
    # Seen once both reports are there: the letter quotes them.
    wait = span(for_letter.random(), adult["referral"]["seen_days"])
    seen = free_day(record, max(day, urine.written.date()) + wait)
    if _by_ratio(course) and seen < end and not any(d.specialty == "Nephrology" for d in out):
        number = 1 + sum(d.kind == "specialist_letter" for d in out)
        letter = kidney_referral.referral_letter(
            record,
            course,
            seen,
            red_cells,
            obstructed,
            adult["referral"],
            number,
            for_letter,
            zone,
        )
        if letter is not None:
            out.append(letter)
    return tuple(sorted(out, key=lambda d: d.written))


def _by_ratio(course: Course) -> bool:
    """Whether the disease was found by a ratio that stayed raised (`kidney_albuminuria`)."""
    return bool(course.visits) and course.visits[0].kind == ALBUMINURIA_LASTED


def _note(
    record: PatientRecord,
    n: int,
    day: date,
    title: str,
    subjective: str,
    shown: str | None,
    plan: list[str],
    facts: dict[str, Any],
    rng: random.Random,
    zone: ZoneInfo,
    pressure: tuple[int, int] | None = None,
    key: str = "CKD",
    examined: str = "",
    source: str = "Results",
) -> Document:
    """A note of a course (kidney disease, or another by its `key`, which its id has), with the
    reading of its own visit: `pressure`, where the course took one at it (the diagnosis, before
    any medicine started). `examined` is what else the GP found, after the pulse; "{pulse}" in it
    is the pulse this note states. `source` is what the line of the results `shown` is called."""
    cfg = parameters()["blood_pressure"]
    systolic, diastolic = pressure or blood_pressure(record, day, rng, cfg)
    pulse, rhythm = fibrillation.pulse(record, day, round(rng.gauss(72, 9)))
    examined = examined.replace("{pulse}", str(pulse))
    text = "\n".join(
        [
            title,
            f"S: {subjective}",
            *([f"{source}: {shown}"] if shown else []),
            f"O: BP {systolic}/{diastolic}, HR {pulse} {rhythm}."
            + (f" {examined}" if examined else ""),
            "A/P:",
            *(f" - {line}" for line in plan),
        ]
    )
    return Document(
        id=f"{record.person.id}-NOTE-{key}{n}",
        kind="progress_note",
        written=_moment(rng, day, zone),
        author=record.gp,
        title=title,
        text=text,
        facts={"bp": f"{systolic}/{diastolic}", "pulse": pulse, "plan": plan, **facts},
    )


def _diagnosis(
    record: PatientRecord, course: Course, visit: Visit, rng: random.Random, zone: ZoneInfo
) -> Document:
    day = visit.day
    assert course.stage is not None
    on = {e.collected.date(): e for e in record.episodes}
    known = Context(record, day).results()

    def value(at: date, analyte: str) -> str:
        found = next(r for p in on[at].panels for r in p.results if r.analyte == analyte)
        return f"{printed(found)} on {_day(at)}"

    by_ratio = _by_ratio(course)
    stated = "uacr" if by_ratio else "egfr"
    values = [value(at, stated) for at in visit.tests]
    if by_ratio:
        months = (visit.tests[-1] - visit.tests[0]).days // 30
        latest, taken_at = known["egfr"]
        egfr = f"{printed(latest)} on {_day(taken_at.collected)}"
        shown = f"uACR (mg/mmol) {_listed(values)}: raised for {months} months. eGFR {egfr}."
        if course.overlooked:  # as for a low eGFR that was passed over, below
            verb = "was" if len(values) == 2 else "were"
            passed = f"{values[-1]}; {_listed(values[:-1])} {verb} not acted on"
            shown = f"uACR (mg/mmol) {passed}. eGFR {egfr}."
    elif visit.kind == "diagnosis":
        shown = f"eGFR {_listed(values)}: below 60 for 3 months."
    else:
        verb = "was" if len(values) == 2 else "were"
        fault = "acted on" if visit.kind == "overlooked" else "repeated at the time"
        shown = f"eGFR {values[-1]}; {_listed(values[:-1])} {verb} not {fault}."
    # Each as the note states it: "57 on 03/03/2025".
    facts: dict[str, Any] = {f"{stated}_{n}": v for n, v in enumerate(values, 1)}
    if by_ratio:
        facts["egfr"] = egfr
    elif course.category is None:
        shown += " No uACR in the last 12 months."
    else:
        uacr, collected = known["uacr"]
        facts["uacr"] = printed(uacr)
        shown += f" uACR {printed(uacr)} mg/mmol on {_day(collected.collected)}."
    potassium = known["potassium"][0]
    albuminuric = course.category in ("A2", "A3")
    if albuminuric:
        facts["potassium"] = printed(potassium)
        shown += f" Potassium {printed(potassium)} mmol/L."
    beside = [
        CONDITION_NAMES.get(c.concept, c.label).lower()
        for c in record.conditions
        if c.concept in ("hypertension", "type_2_diabetes") and c.active_on(day)
    ]
    opening = f"CKD stage {course.stage[1:]}{ALBUMINURIA[course.category]}"
    opening += f", with {_listed(beside)}." if beside else "."
    if by_ratio:
        consider = kidney_referral.to_consider(record, day)
        opening = f"CKD {course.stage} {course.category} by KDIGO, cause not established."
        if consider:  # none for one whose diabetes has gone into remission
            opening += f" To consider: {_listed(consider)}."
    opening += (
        " Diagnosis discussed, and the delay explained."
        if course.overlooked
        else " Diagnosis discussed."
    )
    panels = next((p for _, p, reason in course.collections if reason == NEW), ())
    urine = "urine M/C/S (?red cells ?casts)" if by_ratio else "urine M/C/S (?casts)"
    asked = ["Kidney ultrasound", urine, *(TEST_NAMES[p] for p in panels)]
    target = "BP target below 130/80."
    taken = [m for m in record.taking(day) if m.drug_class == "acei_arb"]
    limit = parameters()["advice"]["acei_arb_potassium_below"]
    if taken and taken[0].started == day:
        pressure = f"Start {taken[0].line}. EUC in 1 to 2 weeks. {target}"
        fertile = record.person.sex == "female" and record.person.age_on(day) < CONTRACEPTION_UNTIL
        if by_ratio and fertile:
            pressure += " Not to be taken in pregnancy: contraception discussed."
    elif taken:
        pressure = f"Already on {taken[0].drug}. {target}"
    elif albuminuric and potassium.value >= limit:
        pressure = f"Potassium {printed(potassium)}: no ACE inhibitor or ARB for now. {target}"
    elif course.barred and course.pressure is not None:
        reading = f"{course.pressure[0]}/{course.pressure[1]}"
        pressure = f"BP {reading}: no ACE inhibitor or ARB for now. {target}"
    else:
        pressure = target
    colour = ckd_plan(course.stage, course.category) if course.category else None
    failing = any(c.concept == "heart_failure" and c.active_on(day) for c in record.conditions)
    plan = [
        opening,
        f"{_listed(asked)} requested.",
        *(
            kidney_referral.plan_line(record, course, childdata.apsgn()["adult"]["referral"])
            if by_ratio
            else ()
        ),
        pressure,
        f"Stop {course.stopped}: NSAIDs to be avoided from now on. Pain management review in "
        "2 to 4 weeks."
        if course.stopped
        else "Avoid NSAIDs.",
        ADVICE_IN_HEART_FAILURE if failing else ADVICE,
        "Sick day plan explained.",
        PLANS[colour] if colour else "Action plan to be set when the uACR is back.",
    ]
    late = visit.kind == "late" or course.overlooked
    return _note(
        record,
        1,
        day,
        "New diagnosis: chronic kidney disease",
        f"Attends {'to review' if late else 'for'} results. Well. No urinary symptoms.",
        shown,
        plan,
        {"results": facts},
        rng,
        zone,
        course.pressure,
    )


def pain_review_note(
    record: PatientRecord,
    n: int,
    day: date,
    drug: str | None,
    stopped: date,
    when: str,
    rng: random.Random,
    zone: ZoneInfo,
    key: str = "CKD",
) -> Document:
    """The review that follows a stopped NSAID (confirmed 2026-12-18): what it was taken for,
    and the alternatives. Regular paracetamol starts here where the patient takes none.

    `drug` stopped on `stopped`, and `when` says at what. `key` is the course's, as in `_note`:
    atrial fibrillation has the same review."""
    assert drug is not None
    # What an NSAID is prescribed for in the cohort: the conditions whose treatment has one.
    treatment = parameters()["treatment"]
    for_ = [
        CONDITION_NAMES.get(c.concept, c.label).lower()
        for c in record.conditions
        if c.active_on(day) and "nsaid" in treatment.get(c.concept, {})
    ]
    paracetamol = next((m for m in record.taking(day) if "paracetamol" in m.drug), None)
    plan = ["No NSAIDs from now on, including those bought without a prescription."]
    if paracetamol is not None and paracetamol.started == day:
        plan.append(f"Start {paracetamol.line}.")
    elif paracetamol is not None:
        plan.append(f"Continue {paracetamol.line}.")
    plan += [
        "Exercise, heat and pacing of activity discussed; physiotherapy offered.",
        "Review if the pain is not controlled.",
    ]
    return _note(
        record,
        n,
        day,
        "Pain management review",
        f"{drug.capitalize()} stopped on {_day(stopped)} {when}"
        + (f"; was taking it for {_listed(for_)}. " if for_ else ". ")
        + "Pain since then, and what it limits, discussed.",
        None,
        plan,
        # Not a review of results: `visits` gives the encounter this reason.
        {"visit": "consultation", "stopped": drug, "results": {}},
        rng,
        zone,
        key=key,
    )
