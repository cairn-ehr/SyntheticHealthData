"""The GP's progress note: the chronic condition review written after routine results.

Rendered from the record on the day (see rendering.py), with the plan lines of note_plans.py.
"""

from __future__ import annotations

import random
from collections.abc import Collection
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import apsgn_adult, fibrillation
from synthetichealthdata.cohort.model import WITHHELD, Document
from synthetichealthdata.cohort.note_plans import GPCCMP_START, condition_plans, result_plans
from synthetichealthdata.cohort.rendering import (
    Context,
    _day,
    _listed,
    _moment,
    recovering,
    result_summary,
)
from synthetichealthdata.cohort.spec import parameters


def hypertension_line(systolic: int, diastolic: int) -> str:
    """The plan line for high blood pressure on record, on the reading of the visit."""
    if systolic < 140 and diastolic < 90:
        return "Hypertension: BP at target."
    return "Hypertension: BP above target; home BP readings requested."


def progress_note(
    ctx: Context, rng: random.Random, zone: ZoneInfo, repeated: Collection[date] = ()
) -> Document:
    """The yearly review of the latest results. `repeated`: the days on which a first raised
    albumin/creatinine ratio was collected that the GP repeats at three months."""
    record = ctx.record
    results = ctx.results()
    collected = max((e.collected for _, e in results.values()), default=None)
    from synthetichealthdata.cohort.visits import blood_pressure

    hypertensive = any(
        c.concept == "hypertension" and c.active_on(ctx.day) for c in record.conditions
    )
    # The reading follows the medicines taken on the day ([blood_pressure] in cohort.toml).
    systolic, diastolic = blood_pressure(record, ctx.day, rng, parameters()["blood_pressure"])
    pulse, rhythm = fibrillation.pulse(record, ctx.day, round(rng.gauss(72, 9)))
    # A care plan is for a patient with a chronic condition; without one this is a plain
    # review of results, and no chronic condition management item is claimed. An illness of
    # childhood on the problem list is past history, not such a condition.
    chronic = any(
        c.active_on(ctx.day) and c.concept != apsgn_adult.CONCEPT for c in record.conditions
    )
    title = "Chronic condition management review" if chronic else "Results review"
    plan_item = (
        "GPCCMP reviewed (MBS item 967)"
        if ctx.day >= GPCCMP_START
        else ("GPMP reviewed (MBS item 732)")
    )
    plan: list[str] = []
    # The added tests of the last year: older ones are not this review's business.
    since = ctx.day - timedelta(days=365)
    shown, facts_results = result_summary(results, since)
    recent = {a: r for a, (r, e) in results.items() if e.collected.date() >= since}
    stage = ctx.ckd_stage() or ctx.kdigo_stage()
    first_egfr = ctx.first("egfr")
    injury = recovering(record, ctx.day)
    if injury is not None and injury.discharged <= ctx.day:
        # The latest results are those of a kidney that is recovering: say so, and say what
        # is still withheld. The stage is left for a later review.
        waiting = sorted(
            m.drug
            for m in record.medications
            if m.reason_stopped == WITHHELD
            and m.stopped == injury.admitted
            and (injury.restarted is None or ctx.day < injury.restarted)
        )
        plan.append(
            f"Acute kidney injury, discharged {_day(injury.discharged)}: kidney function "
            "recovering; repeat EUC in 2 weeks"
            + (f"; {', '.join(waiting)} still withheld." if waiting else ".")
        )
    elif stage and stage != "G5D":
        trend = ""
        if first_egfr and "egfr" in results and not first_egfr[0].comparator:
            trend = f" (was {first_egfr[0].value:g} on {_day(first_egfr[1].collected)})"
        # A patient who takes an NSAID is told so: the note must not advise against a
        # medicine it lists without a word.
        nsaid = next((m.drug for m in record.taking(ctx.day) if m.drug_class == "nsaid"), None)
        nsaids = f"on {nsaid}: NSAID use to be reviewed" if nsaid else "avoid NSAIDs"
        if any(c.concept == "ckd" and c.active_on(ctx.day) for c in record.conditions):
            plan.append(f"CKD {stage}{trend}: repeat EUC and uACR at next review; {nsaids}.")
        else:
            # One eGFR below 60 is not yet CKD: it has to persist for three months.
            plan.append(
                f"eGFR {results['egfr'][0].value:g}{trend}, no CKD recorded: repeat EUC with "
                f"uACR to confirm, CKD if it persists beyond 3 months; {nsaids}."
            )
    diabetes = next((c for c in record.conditions if c.concept == "type_2_diabetes"), None)
    if diabetes and diabetes.resolved and diabetes.resolved <= ctx.day:
        plan.append(
            f"Type 2 diabetes in remission since {_day(diabetes.resolved)}: HbA1c every 12 months."
        )
    elif diabetes and diabetes.active_on(ctx.day) and "hba1c_ifcc" in results:
        # With no diabetes on record, a raised HbA1c that nobody has followed up passes without
        # a word: that is the fault a reader is to find.
        hba1c = results["hba1c_ifcc"][0].value
        if hba1c <= 53:
            plan.append("Type 2 diabetes: HbA1c at target; continue current management.")
        else:
            plan.append(
                "Type 2 diabetes: HbA1c above target; discussed diet and activity, "
                "medication review at next visit."
            )
    if "potassium" in results and results["potassium"][0].value > 5.2:
        plan.append("Potassium above range: repeat EUC in 1-2 weeks.")
    if hypertensive:
        plan.append(hypertension_line(systolic, diastolic))
    # An NSAID with an anticoagulant or heart failure is said to need review, as it is with
    # reduced kidney function above.
    taken = {m.drug_class: m.drug for m in record.taking(ctx.day)}
    reviewed = any("NSAID use to be reviewed" in line for line in plan)
    if "nsaid" in taken and not reviewed:
        failing = any(
            c.concept == "heart_failure" and c.active_on(ctx.day) for c in record.conditions
        )
        beside = "an anticoagulant" if "anticoagulant" in taken else None
        beside = beside or ("heart failure" if failing else None)
        if beside:
            plan.append(f"On {taken['nsaid']} with {beside}: NSAID use to be reviewed.")
    plan.extend(condition_plans(record, ctx.day, recent))
    repeat_uacr = "uacr" in results and results["uacr"][1].collected.date() in repeated
    plan.extend(result_plans(record, ctx.day, recent, repeat_uacr))
    if chronic:
        plan.append(plan_item + "; review in 3 months.")
    else:
        plan.append("No chronic condition recorded; routine review in 12 months.")
    medicines = "Taking medicines as prescribed." if ctx.medicines() else "No regular medicines."
    text = "\n".join(
        [
            title,
            f"S: Attends to review results{' collected ' + _day(collected) if collected else ''}. "
            f"{medicines} No new symptoms reported.",
            "Problems:",
            *_listed(ctx.problems(), "none recorded"),
            "Medications:",
            *_listed(ctx.medicines(), "nil regular medications"),
            "Allergies and adverse reactions:",
            *_listed(ctx.allergies(), "no known allergies"),
            f"O: BP {systolic}/{diastolic}, HR {pulse} {rhythm}.",
            "Results: " + ("; ".join(shown) if shown else "none on file."),
            "A/P:",
            *(f" - {p}" for p in plan),
        ]
    )
    return Document(
        id=f"{record.person.id}-NOTE-1",
        kind="progress_note",
        written=_moment(rng, ctx.day, zone),
        author=record.gp,
        title=title,
        text=text,
        facts={
            "problems": ctx.problems(),
            "medications": ctx.medicines(),
            "allergies": ctx.allergies(),
            "bp": f"{systolic}/{diastolic}",
            "pulse": pulse,
            "results": facts_results,
            "plan": plan,
        },
    )
