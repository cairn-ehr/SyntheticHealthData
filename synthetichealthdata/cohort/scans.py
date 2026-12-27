"""The two scans that follow a chronic condition: the renal ultrasound for chronic kidney
disease, and the echocardiogram for heart failure. The other imaging reports are in reports.py.
"""

from __future__ import annotations

import random
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import kidney_cause
from synthetichealthdata.cohort.findings import plant
from synthetichealthdata.cohort.identity import HEART_CLINIC, IMAGING
from synthetichealthdata.cohort.model import Document
from synthetichealthdata.cohort.rendering import Context, _moment, _person, _planted_facts
from synthetichealthdata.cohort.spec import parameters


def renal_ultrasound(
    ctx: Context,
    rng: random.Random,
    zone: ZoneInfo,
    number: int,
    stage: str | None = None,
    normal: bool = False,
    history: str | None = None,
) -> Document:
    """The ultrasound of chronic kidney disease. `stage` is the stage the request gives,
    where it is not that of the latest eGFR, and `normal` a scan that shows nothing of it:
    most of those requested at a new diagnosis (kidney_notes.py). `history` is the request's
    reason where no kidney disease is known yet (glomerular_notes.py), and no stage is given.
    A patient whose kidney disease has a named structural cause (`kidney_cause`) has the scan of
    that cause."""
    record = ctx.record
    stage = stage or ctx.ckd_stage() or "G3b"
    small = stage in ("G4", "G5", "G5D") and not normal
    left = round(rng.uniform(8.0, 9.4) if small else rng.uniform(9.6, 11.2), 1)
    right = round(left + rng.uniform(-0.6, 0.6), 1)
    findings = [
        ("lengths", f"Right kidney {right} cm, left kidney {left} cm in length."),
        (
            "echogenicity",
            "Both kidneys show cortical thinning with increased echogenicity."
            if small
            else "Normal cortical thickness and echogenicity bilaterally."
            if normal
            else "Mildly increased cortical echogenicity bilaterally.",
        ),
        ("collecting_system", "No hydronephrosis. No calculi seen."),
        ("bladder", "The bladder is unremarkable."),
    ]
    conclusion = [
        (
            "kidneys",
            "Normal kidneys."
            if normal
            else ("Small echogenic kidneys" if small else "Mildly echogenic kidneys")
            + " in keeping with chronic medical renal disease.",
        ),
        ("collecting_system", "No obstruction."),
    ]
    # Polycystic kidneys and the scars of reflux are what the scan shows, whatever the stage.
    # Drawn after the lengths above, so that every other patient's scan is what it was.
    cause = kidney_cause.named(record, ctx.day)
    shown = cause.concept if cause and not normal else None
    sizes = parameters()["kidney_cause"]["ultrasound"]
    if shown == "polycystic_kidney_disease":
        left = round(rng.uniform(*sizes["polycystic_cm"]), 1)
        right = round(left + rng.uniform(-2.0, 2.0), 1)
        findings[:2] = [
            ("lengths", f"Right kidney {right} cm, left kidney {left} cm in length."),
            (
                "echogenicity",
                "Both kidneys are enlarged and largely replaced by numerous cysts of varying "
                "size. Little normal parenchyma remains.",
            ),
        ]
        conclusion[0] = (
            "kidneys",
            "Enlarged kidneys with numerous cysts, in keeping with autosomal dominant "
            "polycystic kidney disease.",
        )
    elif shown == "reflux_nephropathy":
        smaller = round(rng.uniform(*sizes["scarred_cm"]), 1)
        larger = round(smaller + rng.uniform(*sizes["scarred_difference_cm"]), 1)
        side = rng.choice(("right", "left"))
        right, left = (smaller, larger) if side == "right" else (larger, smaller)
        findings[:2] = [
            ("lengths", f"Right kidney {right} cm, left kidney {left} cm in length."),
            (
                "echogenicity",
                "Both kidneys have an irregular outline with focal cortical scarring, most "
                f"marked at the poles. The {side} kidney is the smaller.",
            ),
        ]
        conclusion[0] = (
            "kidneys",
            "Small kidneys of unequal size with cortical scarring, in keeping with reflux "
            "nephropathy.",
        )
    if shown == "polycystic_kidney_disease":
        # No incidental cyst or lesion is planted among the cysts.
        body, end = [text for _, text in findings], [text for _, text in conclusion]
        planted: list[dict[str, Any]] = []
    else:
        body, end, planted = plant(
            "renal_us", rng, findings, conclusion, {"small" if small else "normal_size"}
        )
    radiologist = _person(rng, IMAGING.format(state=record.person.state))
    known = f"Chronic kidney disease {stage}. Assess renal size and exclude obstruction."
    text = "\n".join(
        [
            "ULTRASOUND KIDNEYS AND BLADDER",
            f"Clinical history: {history or known}",
            "Technique: Real-time ultrasound of the kidneys and bladder.",
            "Findings:",
            *body,
            "Conclusion:",
            *end,
            f"Reported by Dr {radiologist.given} {radiologist.family}, radiologist.",
        ]
    )
    return Document(
        id=f"{record.person.id}-IMG-{number}",
        kind="imaging_report",
        written=_moment(rng, ctx.day, zone),
        author=radiologist,
        recipient=record.gp,
        specialty="Diagnostic Radiology",
        title="Ultrasound kidneys and bladder",
        text=text,
        facts={
            "modality": "US",
            "section": "RUS",
            "procedure": "USKIDNEY",
            "kidney_lengths_cm": [right, left],
            "stage": None if history else stage,
            **_planted_facts(planted),
        },
    )


def echocardiogram(ctx: Context, rng: random.Random, zone: ZoneInfo, number: int) -> Document:
    record = ctx.record
    # The record says which kind of heart failure it is, and treatment already follows it.
    reduced, lvef = bool(record.heart_failure_reduced), int(record.lvef or 55)
    af = record.has("atrial_fibrillation")
    findings = [
        (
            "lv",
            "Left ventricle: "
            + (
                "dilated, with global systolic dysfunction"
                if reduced
                else "normal size, with concentric remodelling"
            )
            + f". LVEF {lvef}% (biplane).",
        ),
        (
            "diastolic",
            "Diastolic function: "
            + (
                "not assessable in atrial fibrillation."
                if af
                else "grade II diastolic dysfunction (elevated filling pressures)."
            ),
        ),
        ("la", f"Left atrium: {'severely' if af else 'moderately'} dilated."),
        ("rv", "Right ventricle: normal size and function."),
        ("valves", "Valves: mild mitral regurgitation. No significant stenosis."),
    ]
    conclusion = [
        (
            "lv",
            f"Heart failure with {'reduced' if reduced else 'preserved'} ejection fraction "
            f"(LVEF {lvef}%).",
        )
    ]
    state = {"reduced" if reduced else "preserved", "af" if af else "sinus"}
    body, end, planted = plant("echo", rng, findings, conclusion, state)
    cardiologist = _person(rng, HEART_CLINIC.format(state=record.person.state))
    text = "\n".join(
        [
            "TRANSTHORACIC ECHOCARDIOGRAM",
            "Indication: Heart failure. Assess left ventricular function.",
            f"Rhythm during study: {'atrial fibrillation' if af else 'sinus rhythm'}.",
            "Findings:",
            *body,
            "Conclusion:",
            *end,
            f"Reported by Dr {cardiologist.given} {cardiologist.family}, cardiologist.",
        ]
    )
    return Document(
        id=f"{record.person.id}-IMG-{number}",
        kind="imaging_report",
        written=_moment(rng, ctx.day, zone),
        author=cardiologist,
        recipient=record.gp,
        specialty="Cardiology",
        title="Transthoracic echocardiogram",
        text=text,
        facts={
            "modality": "ECHO",
            "section": "CUS",
            "procedure": "ECHO",
            "lvef": lvef,
            "reduced": reduced,
            **_planted_facts(planted),
        },
    )
