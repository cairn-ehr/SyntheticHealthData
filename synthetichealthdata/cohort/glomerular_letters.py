"""The nephrologist's three letters of IgA nephropathy found in an adult's history (issue 120, step
D1): before the biopsy, with its result, and three to five months after treatment began.

After the draft of docs/superpowers/specs/2026-12-27-glomerular-adult-design.md, which the
maintainer accepted on 2026-12-27. The first letter names no disease; the second reports the biopsy,
and is what the GP's diagnosis follows. Wording for test data, not clinical guidance (see
documents.py).
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import childdata, glomerular
from synthetichealthdata.cohort.glomerular import Course
from synthetichealthdata.cohort.glomerular_course import staged
from synthetichealthdata.cohort.identity import RENAL_CLINIC
from synthetichealthdata.cohort.kidney_notes import printed
from synthetichealthdata.cohort.kidney_referral import sglt2_advice
from synthetichealthdata.cohort.letters import _letter
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.monitoring import ckd_plan
from synthetichealthdata.cohort.rendering import Context, _day, _moment

PRESSURE = "BP target 120/70. Salt restriction."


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
    nephrologist writes all three; the hours and the biopsy come from a stream beside it."""
    beside = random.Random(rng_seed + 1)
    moments = [_moment(beside, day, zone) for day in course.letters]
    biopsy = _biopsy(beside, course)
    clinic = RENAL_CLINIC.format(state=record.person.state)
    first = ("blood and albumin in the urine", None)
    out = []
    for n, (day, moment) in enumerate(zip(course.letters, moments, strict=True)):
        if day >= end:
            break
        known = Context(record, day)
        if n == 0:
            (reason, opening), (impression, advice) = first, _before_the_biopsy()
        elif n == 1:
            reason = "the result of the kidney biopsy"
            opening = "I reviewed {called} today with the result of the biopsy."
            impression, advice = _with_the_biopsy(known, biopsy)
        else:
            reason, opening = "IgA nephropathy", "I reviewed {called} today."
            impression, advice = _on_treatment(known, course)
        letter = _letter(
            known, random.Random(rng_seed), zone, "Nephrology", clinic, reason, impression, advice,
            first_number + n, opening,
        )  # fmt: skip
        out.append(replace(letter, written=moment))
    return out


def _biopsy(rng: random.Random, course: Course) -> str:
    """The result of the biopsy, as the second letter gives it: the number of glomeruli and the
    Oxford score, each lesion drawn by its own share ([iga] `oxford`)."""
    cfg = glomerular.parameters()["iga"]
    share = cfg["oxford"]
    glomeruli = rng.randint(*cfg["glomeruli"])
    m, e, s, t, c = (rng.random() for _ in range(5))
    tubules = 2 if t < share["t2"] else int(t < share["t"])
    return (
        f"Kidney biopsy {_day(course.biopsy)}: {glomeruli} glomeruli, mesangial IgA deposits, "
        f"Oxford score M{int(m < share['m'])} E{int(e < share['e'])} S{int(s < share['s'])} "
        f"T{tubules} C{int(c < share['c'])}."
    )


def _before_the_biopsy() -> tuple[str, list[str]]:
    """The impression and the advice of the first letter."""
    impression = (
        "Blood and albumin in the urine, likely glomerular. C3, C4, ANCA and anti-GBM normal."
    )
    return impression, [
        "Kidney biopsy as a day case, to be arranged by the renal unit.",
        "No NSAIDs.",
        "Review in renal clinic with the result.",
    ]


def _tests(stage: str, category: str) -> str:
    """How often the practice tests, by the action plan it follows (monitoring.ckd_plan)."""
    every = "3 months" if ckd_plan(stage, category) == "red" else "12 months"
    return f"EUC and uACR every {every} with the practice."


def _with_the_biopsy(known: Context, biopsy: str) -> tuple[str, list[str]]:
    """The impression and the advice of the second letter.

    It never says "Consider an ACE inhibitor or ARB": the GP's side reads those words
    (advice._nephrologist_advises), and the one this letter asks for is the course's own."""
    stage, category = staged(known)
    above = glomerular.parameters()["iga"]["steroid"]["uacr_above"]
    taking = any(m.drug_class == "acei_arb" for m in known.record.taking(known.day))
    treat = (
        "Continue the ACE inhibitor or ARB, increased to the highest dose tolerated."
        if taking
        else "Please start an ACE inhibitor or ARB if the potassium allows, increased to the "
        "highest dose tolerated."
    )
    review = "Review in renal clinic in 4 months"
    if known.results()["uacr"][0].value > above:
        review += f": corticosteroids to be discussed if the uACR stays above {above}"
    return f"{biopsy} IgA nephropathy, CKD {stage} {category} by KDIGO.", [
        treat,
        PRESSURE,
        _tests(stage, category),
        f"{review}.",
    ]


def _on_treatment(known: Context, course: Course) -> tuple[str, list[str]]:
    """The impression and the advice of the third letter: prednisolone, or an SGLT2 inhibitor by the
    rule of every nephrologist's letter (kidney_referral.sglt2_advice), never both."""
    record, day, latest = known.record, known.day, known.results()
    stage, category = staged(known)
    (egfr, _), (uacr, on) = latest["egfr"], latest["uacr"]
    taking = any(m.drug_class == "acei_arb" for m in record.taking(day))
    impression = (
        f"IgA nephropathy, CKD {stage} {category} by KDIGO. uACR {printed(uacr)} mg/mmol on "
        f"{_day(on.collected)}{', on an ACE inhibitor or ARB' if taking else ''}."
    )
    recommendations = [
        "Continue the ACE inhibitor or ARB if potassium remains below 5.5 mmol/L."
        if taking
        else "No ACE inhibitor or ARB for now: to be discussed again at the next review."
    ]
    if course.steroid:
        recommendations += _prednisolone(course)
    else:
        if uacr.value > glomerular.parameters()["iga"]["steroid"]["uacr_above"]:
            recommendations.append("Corticosteroids discussed: not for now.")
        rule: dict[str, Any] = childdata.apsgn()["adult"]["referral"]["sglt2_inhibitor"]
        recommendations += sglt2_advice(record, day, egfr, uacr.value, rule)
    return impression, [
        *recommendations,
        PRESSURE,
        _tests(stage, category),
        "Review in renal clinic in 4 months.",
    ]


def _prednisolone(course: Course) -> list[str]:
    """What the third letter says of the prednisolone and of the medicines that start with it: just
    those the record has."""
    given = {m.drug for m in course.started}
    prophylaxis = "trimethoprim + sulfamethoxazole" in given
    beside = "trimethoprim with sulfamethoxazole, " if prophylaxis else ""
    out = [
        "Prednisolone 40 mg daily for 2 months, then 5 mg less each month, 9 months in all, "
        f"started today, with {beside}calcium and vitamin D.",
        "EUC and FBC every month while on prednisolone.",
    ]
    if not prophylaxis:
        out.insert(1, "No trimethoprim with sulfamethoxazole: allergy list has sulfonamides.")
    return out
