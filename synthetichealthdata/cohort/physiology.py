"""Each patient's usual results, and how conditions, medicines and time move them.

How the laboratory reports is in `analytes.py`, what it calculates in `equations.py`, and
the tests a GP adds to a routine collection in `extras.py`. Effect sizes come from
cohort.toml and are illustrative.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING, Any

from synthetichealthdata.cohort.analytes import ANALYTES, EGFR_FROM_AGE, EGFR_REPORT_CAP
from synthetichealthdata.cohort.equations import (
    LDL_EQUATIONS,
    LDL_MAX_TRIGLYCERIDES,
    creatinine_for,
    egfr_ckd_epi,
    stage_of,
)
from synthetichealthdata.cohort.model import MedicationEntry, PatientRecord, Result

if TYPE_CHECKING:
    from synthetichealthdata.cohort import fibrillation, glomerular, kidney_diagnosis, vasculitis
    from synthetichealthdata.cohort.adult_onset import Course

STAGE_RANGES = {"G3a": (45, 59), "G3b": (30, 44), "G4": (15, 29), "G5": (6, 14)}
NON_CKD_FLOOR = 70.0
"""Usual eGFR at the start of the history of a patient without CKD is drawn above this. CKD
prevalence is calibrated to measured eGFR below 60 (ABS NHMS), so the patients without it
must measure 60 or more nearly always: the margin leaves room for three years' decline, the
creatinine rise on an ACE inhibitor or ARB, and test-to-test variation. A few still dip
below 60, as unrecognised early CKD does in practice."""


@dataclass(frozen=True)
class Baseline:
    """A patient's own usual values when no condition or medicine moves them."""

    egfr: float
    """At the start of the history."""
    egfr_decline: float
    """mL/min/1.73 m2 a year."""
    potassium: float
    sodium: float
    haemoglobin: float
    white_cell_count: float
    neutrophil_share: float
    lymphocytes: float
    platelets: float
    inr: float
    chemistry: Chemistry | None = None
    """Baselines of the analytes added later, drawn from a stream of their own so that adding
    them changed nothing already drawn."""
    extras: Extras | None = None
    """Usual values of the tests a GP adds to a routine collection, likewise."""
    diabetes: Course | None = None
    """The course of type 2 diabetes found during the history; None where it predates the
    history, and for everyone without it."""
    kidney: kidney_diagnosis.Course | None = None
    """The course of chronic kidney disease found during the history, likewise; also that of a
    patient whose albumin/creatinine ratio is followed, found or not (kidney_albuminuria.py)."""
    glomerular: glomerular.Course | vasculitis.Course | None = None
    """The course of a glomerular disease found during the history, whose collections and action
    plan are in `kidney`: IgA nephropathy (glomerular_course.py) or ANCA-associated vasculitis
    (vasculitis_course.py)."""
    fibrillation: fibrillation.Course | None = None
    """The course of atrial fibrillation that the GP finds during the history
    (fibrillation_course.py); None where it predates the history, and for everyone without it."""


@dataclass(frozen=True)
class Chemistry:
    urea: float
    bilirubin: float
    alp: float
    ggt: float
    alt: float
    ast: float
    albumin: float
    cholesterol: float
    """Total cholesterol, untreated."""
    hdl: float
    triglycerides: float
    hba1c: float
    """IFCC mmol/mol, untreated: the level metformin and SGLT2 inhibitors bring down."""
    uacr: float
    """mg/mmol, before ACE inhibitors, ARBs or SGLT2 inhibitors."""


@dataclass(frozen=True)
class Extras:
    """A patient's usual thyroid function, iron stores, vitamins, CRP and PSA.

    Illustrative distributions, set so that the share of results outside each interval is
    about what Australian surveys and laboratories find; each figure is beside its draw in
    `extras.draw_extras`. They are for clinical review like everything else in this package.
    """

    tsh_z: float
    """Where the patient sits in the TSH distribution of their thyroid state, in standard
    deviations: the state (no thyroid disease, treated, untreated) sets the distribution."""
    ft4: float
    ferritin: float
    """ug/L, before chronic kidney disease raises it."""
    iron: float
    """umol/L, with iron stores replete."""
    transferrin: float
    vitamin_d: float
    b12: float
    """pmol/L, before metformin lowers it."""
    crp: float
    psa: float | None
    """ug/L at the start of the history, for a man; None for a woman."""


def draw_chemistry(
    rng: random.Random,
    sex: str,
    age: int,
    ckd_stage: str | None,
    diabetic: bool,
    dyslipidaemic: bool,
    diabetic_hba1c: tuple[float, float] = (59.0, 10.0),
    diabetic_range: tuple[float, float] = (48.0, 100.0),
    diabetic_triglyceride_factor: float = 1.3,
    diabetic_hdl_shift: float = 0.0,
    diabetic_uacr_factor: float = 2.0,
    diabetic_cholesterol_shift: float = 0.0,
) -> Chemistry:
    """diabetic_hba1c is the (mean, sd) of untreated diabetic HbA1c; the diabetic_* factors
    move triglycerides (median, times), HDL and total cholesterol (mmol/L, plus) and uACR
    (median, times) in diabetes. All come from cohort.toml's [diabetes]; the defaults are
    the values used before it existed."""
    male = sex == "male"
    # Usual urea rises with age, as its reference interval does: drawn within the interval
    # of the patient's age and sex, before kidney disease and medicines move it.
    urea_low, urea_high = ANALYTES["urea"].interval(sex, age)
    assert urea_low is not None and urea_high is not None
    urea_mid = (urea_low + urea_high) / 2
    tc = rng.gauss(5.2 + (0.3 if age >= 45 else 0.0), 0.8) + (1.1 if dyslipidaemic else 0.0)
    tc += diabetic_cholesterol_shift if diabetic else 0.0
    uacr_median = {"G3a": 3.0, "G3b": 5.0, "G4": 15.0, "G5": 40.0}.get(ckd_stage or "", 0.8)
    if diabetic:
        uacr_median *= diabetic_uacr_factor
    return Chemistry(
        urea=min(urea_high, max(urea_low, rng.gauss(urea_mid, (urea_high - urea_low) / 4))),
        bilirubin=rng.lognormvariate(math.log(9), 0.35),
        alp=max(35.0, rng.gauss(78, 18)),
        ggt=rng.lognormvariate(math.log(30 if male else 20), 0.45),
        alt=rng.lognormvariate(math.log(26 if male else 19), 0.35),
        ast=rng.lognormvariate(math.log(23 if male else 20), 0.25),
        albumin=rng.gauss(41, 2.5),
        cholesterol=max(3.0, tc),
        hdl=max(
            0.6, rng.gauss((1.25 if male else 1.55) + (diabetic_hdl_shift if diabetic else 0), 0.3)
        ),
        triglycerides=rng.lognormvariate(
            math.log(1.3 * (diabetic_triglyceride_factor if diabetic else 1.0)), 0.4
        ),
        hba1c=(
            min(diabetic_range[1], max(diabetic_range[0], rng.gauss(*diabetic_hba1c)))
            if diabetic
            else rng.gauss(36, 2.5)
        ),
        uacr=rng.lognormvariate(math.log(uacr_median), 0.6),
    )


def draw_baseline(
    rng: random.Random, sex: str, age: int, ckd_stage: str | None, diabetic: bool
) -> Baseline:
    if ckd_stage:
        low, high = STAGE_RANGES[ckd_stage]
        egfr = rng.uniform(low, high)
        decline = max(0.0, rng.gauss(2.5, 1.5)) + (1.0 if diabetic else 0.0)
    else:
        egfr = rng.gauss(115 - 0.9 * max(0, age - 30), 10)
        if egfr < NON_CKD_FLOOR:
            # Fold the low tail back above the floor, compressed, so no value piles up on it.
            egfr = NON_CKD_FLOOR + 0.4 * (NON_CKD_FLOOR - egfr)
        decline = max(0.0, rng.gauss(1.0, 0.5))
    return Baseline(
        egfr=egfr,
        egfr_decline=decline,
        potassium=rng.gauss(4.3, 0.25),
        sodium=rng.gauss(140, 1.5),
        haemoglobin=rng.gauss(135 if sex == "female" else 150, 9),
        white_cell_count=max(3.5, rng.gauss(7.0, 1.4)),
        neutrophil_share=min(0.75, max(0.45, rng.gauss(0.6, 0.06))),
        lymphocytes=max(1.0, rng.gauss(2.0, 0.45)),
        platelets=max(150.0, rng.gauss(260, 45)),
        inr=rng.gauss(1.0, 0.05),
    )


def _ramp(med: MedicationEntry, day: date, days_to_full: int = 14) -> float:
    """How much of a medicine's effect is present: it builds up over its first fortnight."""
    elapsed = (day - med.started).days
    return 0.0 if elapsed < 0 else min(1.0, elapsed / days_to_full)


def warfarin_since(record: PatientRecord, day: date) -> date | None:
    """The day the warfarin taken on `day` was begun; None where none is. Another strength from the
    day the one before stops is the same treatment running on."""
    taken = [m for m in record.medications if m.drug == "warfarin"]
    since = min((m.started for m in taken if m.active_on(day)), default=None)
    while since and (before := [m.started for m in taken if m.started < since == m.stopped]):
        since = min(before)
    return since


def measure(
    record: PatientRecord,
    baseline: Baseline,
    history_start: date,
    day: date,
    analytes: tuple[str, ...],
    effects: dict[str, Any],
    rng: random.Random,
    laboratory: dict[str, Any] | None = None,
) -> tuple[Result, ...]:
    """The results a collection on this day would give, with test-to-test variation.

    `laboratory` is cohort.toml's [laboratory]: how the synthetic laboratory reports
    (which equation it calculates LDL by).
    """
    equation = (laboratory or {}).get("ldl_equation", "friedewald")
    person = record.person
    age, reported_age = person.age_on(day), person.recorded_age_on(day)  # real; the lab's (#45)
    meds = record.taking(day)
    classes = {m.drug_class: _ramp(m, day) for m in meds}
    dialysis = record.has("haemodialysis")

    years = (day - history_start).days / 365.25
    egfr_true = baseline.egfr - baseline.egfr_decline * years
    egfr_true = max(5.0, egfr_true)
    stage = "G5" if dialysis else stage_of(egfr_true)

    def shift(analyte: str) -> float:
        table = effects.get(analyte, {})
        total = sum(table.get(cls, 0.0) * weight for cls, weight in classes.items())
        return float(total + (table.get(stage, 0.0) if stage else 0.0))

    values: dict[str, float] = {}
    if dialysis:
        creatinine = rng.gauss(750, 120)
    else:
        creatinine = creatinine_for(egfr_true, age, person.sex)
        creatinine *= 1 + sum(
            effects.get("creatinine_relative", {}).get(cls, 0.0) * w for cls, w in classes.items()
        )
        creatinine *= rng.gauss(1.0, 0.05)
        creatinine *= _after_kidney_injury(record, day)
    values["creatinine"] = creatinine
    values["egfr"] = egfr_ckd_epi(creatinine, reported_age, person.sex)
    values["potassium"] = baseline.potassium + shift("potassium") + rng.gauss(0, 0.2)
    values["sodium"] = baseline.sodium + shift("sodium") + rng.gauss(0, 1.0)
    values["haemoglobin"] = baseline.haemoglobin + shift("haemoglobin") + rng.gauss(0, 4)
    wcc = max(1.5, baseline.white_cell_count + rng.gauss(0, 0.6))
    values["white_cell_count"] = wcc
    values["neutrophils"] = wcc * min(
        0.85, max(0.3, baseline.neutrophil_share + rng.gauss(0, 0.04))
    )
    values["lymphocytes"] = max(0.4, baseline.lymphocytes + rng.gauss(0, 0.25))
    values["platelets"] = max(30.0, baseline.platelets + rng.gauss(0, 15))
    since = warfarin_since(record, day)
    on_warfarin = since is not None
    values["inr"] = (
        max(0.8, rng.gauss(2.5, 0.45)) if on_warfarin else baseline.inr + rng.gauss(0, 0.05)
    )
    if since is not None and (day - since).days < WARFARIN_DAYS:
        # It climbs from the patient's own (ruled 2027-01-01).
        climbed = (day - since).days / WARFARIN_DAYS
        values["inr"] = baseline.inr + (values["inr"] - baseline.inr) * climbed
    if baseline.chemistry is not None:
        values.update(
            _chemistry(
                baseline.chemistry,
                classes,
                stage,
                dialysis,
                egfr_ckd_epi(creatinine, age, person.sex),  # the kidneys', for the urea
                rng,
                effects.get("hba1c"),
                effects.get("hba1c_titrated_to"),
            )
        )

    results = []
    for key in analytes:
        if key not in values:
            continue  # an analyte added after this baseline was drawn
        if key == "egfr" and reported_age < EGFR_FROM_AGE:
            continue  # by the recorded date of birth, as the eGFR itself (#45)
        a = ANALYTES[key]
        if key == "ldl":
            if round(values["triglycerides"], 1) > LDL_MAX_TRIGLYCERIDES[equation]:
                continue  # not calculated: the report carries the other three lipids only
            calculated = LDL_EQUATIONS[equation](
                values["cholesterol"], values["hdl"], values["triglycerides"]
            )
            values["ldl"] = max(0.3, calculated)
        value = round(values[key], a.decimals)
        comparator = None
        if key == "egfr" and value > EGFR_REPORT_CAP:
            value, comparator = float(EGFR_REPORT_CAP), ">"
        low, high = a.interval(person.sex, reported_age)
        flag = "N" if comparator else a.flag(value, person.sex, reported_age)
        if key == "inr" and on_warfarin:
            # The request says warfarin: the interval of people not anticoagulated does not
            # apply, so none is printed and only a critical result is flagged.
            low = high = None
            flag = flag if flag == "HH" else "N"
        results.append(Result(key, float(value), a.unit, low, high, flag, comparator))
    return tuple(results)


WARFARIN_DAYS = 14
"""Days until the INR is at its level on warfarin, climbing evenly from the patient's own: in the
range of 2 to 3 from about the tenth. Illustrative, as the other medicines' effects build up
(`_ramp`)."""
AKI_RECOVERY_DAYS = 10.0
"""After an acute kidney injury the creatinine falls back to the patient's usual level with
this time constant: a third of the excess at discharge remains after 10 days, and a
twentieth after a month. Illustrative; recovery is always complete here."""


def _after_kidney_injury(record: PatientRecord, day: date) -> float:
    """What the creatinine is multiplied by on `day` because of an admission that moved it
    (an acute kidney injury, or a decompensation of heart failure and its diuresis): its
    level during the admission, and afterwards the level at discharge falling back to 1."""
    factor = 1.0
    for a in record.admissions:
        if a.creatinine_factors is None or day < a.admitted:
            continue
        peak, out = a.creatinine_factors
        if day < a.discharged:
            factor *= peak
        else:
            factor *= 1 + (out - 1) * math.exp(-(day - a.discharged).days / AKI_RECOVERY_DAYS)
    return factor


HBA1C_EFFECTS = {"metformin": 8.0, "sglt2_inhibitor": 6.0}
"""The fall in HbA1c (mmol/mol) on each class when cohort.toml's [effects.hba1c] is not given."""


def _chemistry(
    c: Chemistry,
    classes: dict[str, float],
    stage: str | None,
    dialysis: bool,
    egfr: float,
    rng: random.Random,
    hba1c_effects: dict[str, float] | None = None,
    hba1c_floors: dict[str, float] | None = None,
) -> dict[str, float]:
    """Today's chemistry: each baseline moved by kidney function and medicines, plus noise.

    hba1c_effects is the fall in HbA1c (mmol/mol) on each glucose-lowering class taken.
    A class in hba1c_floors is titrated: its fall stops at that HbA1c (insulin is dosed to a
    target, and is not pushed on once control is tight).
    """

    def on(drug_class: str) -> float:
        return classes.get(drug_class, 0.0)

    if dialysis:
        urea = rng.gauss(18, 4)
    else:
        urea = c.urea * (75 / max(egfr, 5)) ** 0.6 if egfr < 75 else c.urea
        urea += 1.0 * on("loop_diuretic")
    statin = on("statin")
    hdl = c.hdl * rng.gauss(1.0, 0.04)
    trig = c.triglycerides * (1 - 0.15 * statin) * rng.lognormvariate(0, 0.15)
    ldl_untreated = max(0.8, c.cholesterol - c.hdl - c.triglycerides / 2.2)
    ldl = ldl_untreated * (1 - 0.45 * statin) * rng.gauss(1.0, 0.06)
    cholesterol = ldl + hdl + trig / 2.2  # Friedewald, in mmol/L, the other way round
    lowering = HBA1C_EFFECTS if hba1c_effects is None else hba1c_effects
    floors = hba1c_floors or {}
    usual = c.hba1c - sum(fall * on(cls) for cls, fall in lowering.items() if cls not in floors)
    for cls, floor in floors.items():
        usual = min(usual, max(floor, usual - lowering.get(cls, 0.0) * on(cls)))
    hba1c = usual + rng.gauss(0, 2.5)
    # No floor at the diagnostic threshold: with intensive treatment, well-controlled diabetic
    # patients below 42 mmol/mol are common in Australia (maintainer's correction, 2026-11-27).
    hba1c = max(28.0, hba1c)
    uacr = c.uacr * (1 - 0.35 * on("acei_arb")) * (1 - 0.3 * on("sglt2_inhibitor"))
    albumin_drop = {"G4": 2.0, "G5": 4.0}.get(stage or "", 0.0)
    return {
        "urea": max(1.5, urea * rng.gauss(1.0, 0.08)),
        "bilirubin": c.bilirubin * rng.lognormvariate(0, 0.15),
        "alp": c.alp * rng.gauss(1.0, 0.06),
        "ggt": c.ggt * rng.lognormvariate(0, 0.15),
        "alt": c.alt * rng.lognormvariate(0, 0.15),
        "ast": c.ast * rng.lognormvariate(0, 0.12),
        "albumin": c.albumin - albumin_drop + rng.gauss(0, 1.2),
        "cholesterol": cholesterol,
        "triglycerides": trig,
        "hdl": hdl,
        "ldl": max(0.3, ldl),
        "hba1c_ifcc": hba1c,
        "hba1c_ngsp": 0.0915 * hba1c + 2.15,  # the IFCC-NGSP master equation
        "uacr": max(0.1, uacr * rng.lognormvariate(0, 0.35)),
    }
