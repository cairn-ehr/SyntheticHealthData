"""The referral to a nephrologist of kidney disease found by its albuminuria: whether the GP refers
at the diagnosis, and the letter that comes back.

The GP refers by KDIGO's criteria (2024, doi:10.1016/j.kint.2023.10.018, Figure 48; ruled
2026-12-24): an albumin/creatinine ratio (ACR) that stays above 70 mg/mmol, one that stays at 30 or
more with red cells in the urine, or an uncertain cause. No note calls a cause established, so
"uncertain" is read as: the patient has none of the major causes, diabetes, hypertension or heart
failure (a judgement). The figures are [adult.referral] of data/apsgn.toml.

The letter of an eGFR below 30 is another one (letters.py). Wording for test data, not clinical
guidance (see documents.py).
"""

from __future__ import annotations

import random
from datetime import date
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import apsgn_adult
from synthetichealthdata.cohort.identity import RENAL_CLINIC
from synthetichealthdata.cohort.kidney_diagnosis import Course
from synthetichealthdata.cohort.letters import _letter
from synthetichealthdata.cohort.model import Document, PatientRecord, Result
from synthetichealthdata.cohort.monitoring import ckd_plan
from synthetichealthdata.cohort.note_plans import CONDITION_NAMES
from synthetichealthdata.cohort.onset_notes import _listed
from synthetichealthdata.cohort.rendering import Context, albuminuria_category

MAJOR_CAUSES = ("type_2_diabetes", "hypertension", "heart_failure")
MAY_HAVE_CAUSED = (*MAJOR_CAUSES, apsgn_adult.CONCEPT)
"""The major causes of chronic kidney disease, in the note's order (ruled 2026-12-24): those the
patient has are named as what to consider, and never as the cause."""


def to_consider(record: PatientRecord, day: date) -> list[str]:
    """What the patient has that may have caused the kidney disease, as a note names it."""
    held = {c.concept: c.label for c in record.conditions if c.active_on(day)}
    return [CONDITION_NAMES.get(k, held[k]).lower() for k in MAY_HAVE_CAUSED if k in held]


def _lowest(record: PatientRecord, course: Course) -> float:
    """The lowest of the ratios the diagnosis was made on: what the ACR stays at or above."""
    stated = course.visits[0].tests
    return min(
        r.value
        for e in record.episodes
        if e.collected.date() in stated
        for p in e.panels
        for r in p.results
        if r.analyte == "uacr"
    )


def reasons(record: PatientRecord, course: Course, cfg: dict[str, Any]) -> list[str]:
    """Why the GP refers on the day of the diagnosis; empty where nothing asks for it then."""
    assert course.diagnosed is not None
    held = {c.concept for c in record.conditions if c.active_on(course.diagnosed)}
    found = []
    if _lowest(record, course) > cfg["uacr_alone"]:
        found.append(f"uACR stays above {cfg['uacr_alone']} mg/mmol")
    if not held & set(MAJOR_CAUSES):
        found.append("cause uncertain")
    return found


def if_red_cells(record: PatientRecord, course: Course, cfg: dict[str, Any]) -> bool:
    """Whether red cells in the urine sent at the diagnosis would be a reason to refer."""
    return _lowest(record, course) >= float(cfg["uacr_with_red_cells"])


def plan_line(record: PatientRecord, course: Course, cfg: dict[str, Any]) -> list[str]:
    """The referral as the plan of the diagnosis has it: one line, or none."""
    if why := reasons(record, course, cfg):
        return [f"Refer to nephrology: {_listed(why)}."]
    if if_red_cells(record, course, cfg):
        return ["Refer to nephrology if the urine shows red cells."]
    return []


def sglt2_advice(
    record: PatientRecord, day: date, egfr: Result, uacr: float, rule: dict[str, Any]
) -> list[str]:
    """What a nephrologist's letter of `day` says of an SGLT2 inhibitor for the kidneys: one line,
    or none. `rule` is [adult.referral] `sglt2_inhibitor`, the PBS's: an eGFR and a uACR in its
    limits, and an ACE inhibitor or ARB for long enough. The words are those the GP's side reads the
    advice by (advice._nephrologist_advises)."""
    low, high = rule["egfr"]
    taking = record.taking(day)
    if any(m.drug_class == "sglt2_inhibitor" for m in taking):
        return ["Continue the SGLT2 inhibitor for kidney protection."]
    if (
        egfr.comparator is None  # ">90" is held as 90 with a comparator
        and low <= egfr.value <= high
        and uacr >= rule["uacr"]
        and any(
            m.drug_class == "acei_arb" and (day - m.started).days >= rule["after_days"]
            for m in taking
        )
    ):
        return ["Suggest an SGLT2 inhibitor for kidney protection."]
    return []


def referral_letter(
    record: PatientRecord,
    course: Course,
    day: date,
    red_cells: int | None,
    obstructed: bool,
    cfg: dict[str, Any],
    number: int,
    rng: random.Random,
    zone: ZoneInfo,
) -> Document | None:
    """The nephrologist's letter of `day`, after the urine report and the ultrasound it quotes; None
    for a patient who was not referred. `obstructed`: the ultrasound reports hydronephrosis."""
    why = reasons(record, course, cfg)
    if not why and red_cells is not None and if_red_cells(record, course, cfg):
        why = ["albuminuria with red cells in the urine"]
    if not why:
        return None
    assert course.ultrasound is not None
    ctx = Context(record, day)
    results = ctx.results()
    egfr, uacr = results["egfr"][0], results["uacr"][0].value
    stage, usual = ctx.ckd_stage() or ctx.kdigo_stage(), ctx.settled("uacr")
    assert stage is not None and usual is not None  # both on file since the diagnosis
    category = albuminuria_category(usual.value)
    stage = stage.split()[0]
    urine = "showed red cells" if red_cells is not None else "showed no red cells"
    # Only of the kidney disease: the scan may report something else beside it (findings.py). The
    # letter leaves that out (to rule), but does not deny it.
    scan = "normal size and echogenicity" if course.ultrasound[1] else "mildly echogenic kidneys"
    consider = to_consider(record, day)
    cause = f"; {_listed(consider)} to be considered" if consider else ""
    clear = "" if obstructed else ", no obstruction"
    impression = (
        f"CKD {stage} {category} by KDIGO. The cause remains uncertain{cause}. Urine microscopy "
        f"{urine} and no casts. Kidney ultrasound: {scan}{clear}."
    )
    taken = [m for m in record.taking(day) if m.drug_class == "acei_arb"]
    # The words the GP's side reads the advice by (advice._nephrologist_advises).
    recommendations = [
        "Continue ACE inhibitor or ARB if potassium remains below 5.5 mmol/L."
        if taken
        else "Consider an ACE inhibitor or ARB if albuminuric and potassium allows."
    ]
    recommendations += sglt2_advice(record, day, egfr, uacr, cfg["sglt2_inhibitor"])
    every = "3 months" if ckd_plan(stage, category) == "red" else "12 months"
    recommendations += [
        f"EUC and uACR every {every} with the practice.",
        "Please refer again if the uACR doubles or the eGFR falls by more than 20%.",
    ]
    clinic = RENAL_CLINIC.format(state=record.person.state)
    reason = f"chronic kidney disease ({_listed(why)})"
    return _letter(
        ctx, rng, zone, "Nephrology", clinic, reason, impression, recommendations, number
    )
