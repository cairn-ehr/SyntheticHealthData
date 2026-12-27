"""Specialists' letters to the GP: the template every letter follows, and the
nephrologist's letter, whose advice depends on the record on the day.

The cardiologist's and the endocrinologist's letters are written through the same template
from documents.py, which decides when each is due.
"""

from __future__ import annotations

import random
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import kidney_cause
from synthetichealthdata.cohort.identity import RENAL_CLINIC
from synthetichealthdata.cohort.model import Document
from synthetichealthdata.cohort.rendering import (
    Context,
    _day,
    _listed,
    _moment,
    _person,
    patient_named,
    result_summary,
)


def _letter(
    ctx: Context,
    rng: random.Random,
    zone: ZoneInfo,
    specialty: str,
    clinic: str,
    reason: str,
    impression: str,
    recommendations: list[str],
    number: int,
    opening: str | None = None,
) -> Document:
    """A specialist's letter, as every specialty writes it. `opening` is the first sentence of a
    review, with "{called}" for the patient's name; None for a first letter, which thanks the GP for
    the referral about `reason`."""
    record = ctx.record
    p = record.person
    specialist = _person(rng, clinic)
    heading, called = patient_named(record, clinic, ctx.day)
    results = ctx.results()
    investigations, _ = result_summary(results)
    opening = opening or f"Thank you for referring {{called}}, whom I saw today regarding {reason}."
    text = "\n".join(
        [
            f"{clinic}",
            f"{_day(ctx.day)}",
            "",
            f"Dr {record.gp.given} {record.gp.family}",
            f"{record.gp.practice}",
            "",
            f"Dear Dr {record.gp.family},",
            "",
            f"Re: {heading}",
            "",
            opening.format(called=called),
            "",
            "Diagnoses:",
            *_listed(ctx.problems(), "none recorded"),
            "",
            "Current medications:",
            *_listed(ctx.medicines(), "nil regular medications"),
            "",
            "Investigations: " + ("; ".join(investigations) if investigations else "none to hand."),
            "",
            f"Impression: {impression}",
            "",
            "Recommendations:",
            *(f" - {r}" for r in recommendations),
            "",
            "Kind regards,",
            "",
            f"Dr {specialist.given} {specialist.family}",
            f"{specialty}",
        ]
    )
    return Document(
        id=f"{p.id}-LETTER-{number}",
        kind="specialist_letter",
        written=_moment(rng, ctx.day, zone),
        author=specialist,
        recipient=record.gp,
        specialty=specialty,
        title=f"{specialty} consultation letter",
        text=text,
        facts={
            "reason": reason,
            "problems": ctx.problems(),
            "medications": ctx.medicines(),
            "investigations": investigations,
            "impression": impression,
            "recommendations": recommendations,
        },
    )


def _nephrology_letter(
    ctx: Context, rng: random.Random, zone: ZoneInfo, next_number: Any
) -> Document:
    """The nephrologist's letter, from the record on the day: what is advised depends on
    whether the patient is on dialysis, the eGFR then, and the medicines then taken. The
    cause is the named one on the problem list (`kidney_cause`), or else read off it."""
    record = ctx.record
    taking = {m.drug_class for m in record.taking(ctx.day)}
    found = ctx.results().get("egfr")
    egfr = found[0].value if found else 0.0
    causes = [
        name
        for concept, name in (("type_2_diabetes", "diabetes"), ("hypertension", "hypertension"))
        if any(c.concept == concept and c.active_on(ctx.day) for c in record.conditions)
    ]
    cause = (
        "most likely related to " + " and ".join(causes)
        if causes
        else "of uncertain cause; urine microscopy and renal ultrasound reviewed"
    )
    # A named cause on the problem list is the cause: found years ago, by biopsy or scan.
    if named := kidney_cause.named(record, ctx.day):
        cause = kidney_cause.PHRASES[named.concept].format(year=named.onset.year)
    # The PBS does not subsidise an SGLT2 inhibitor for the kidney disease of some causes.
    listed = named is None or named.concept not in kidney_cause.no_sglt2_inhibitor()
    if record.has("haemodialysis"):
        reason = "kidney failure on dialysis"
        impression = f"Dialysis-dependent kidney failure, {cause}. Stable on dialysis."
        recs = [
            "Continue dialysis as scheduled; fluid, potassium and phosphate restriction "
            "reviewed with the renal dietitian.",
            "Routine dialysis bloods are taken through the unit; please copy us in on "
            "results from the practice.",
            "Avoid NSAIDs; check doses of renally cleared medicines before prescribing.",
            "Review in renal clinic in 3 months.",
        ]
    else:
        reason = "progressive chronic kidney disease"
        impression = (
            f"Progressive chronic kidney disease, {cause}. No features to suggest a rapidly "
            "progressive process."
        )
        recs = [
            "Continue ACE inhibitor or ARB if potassium remains below 5.5 mmol/L."
            if "acei_arb" in taking
            else "Consider an ACE inhibitor or ARB if albuminuric and potassium allows."
        ]
        if "sglt2_inhibitor" in taking and egfr < 20:
            recs.append(
                "The SGLT2 inhibitor would not be started at this eGFR, but may continue "
                "until dialysis if tolerated."
            )
        elif "sglt2_inhibitor" in taking and listed:
            recs.append("Continue the SGLT2 inhibitor for kidney protection.")
        elif egfr >= 20 and listed:
            recs.append(
                "Suggest an SGLT2 inhibitor for kidney protection while eGFR is 20 or above."
            )
        recs.append("EUC, FBC and uACR every 3 months.")
        if egfr < 20:
            recs.append("Discussed kidney replacement therapy options; education session arranged.")
        recs.append("Review in renal clinic in 3 months.")
    return _letter(
        ctx,
        rng,
        zone,
        "Nephrology",
        RENAL_CLINIC.format(state=record.person.state),
        reason,
        impression,
        recs,
        next_number("letters"),
    )
