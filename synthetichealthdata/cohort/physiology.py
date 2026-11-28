"""Each patient's usual results, and how conditions, medicines and time move them.

The synthetic laboratory reports as an Australian one does. Reference intervals are the
Australasian harmonised ones where there are any (AACB; Koerbin et al., Clin Chem Lab Med
2019), and elsewhere typical of Australian laboratories, which differ from each other.
Critical limits for sodium and potassium are the RCPA-AACB alert thresholds. ReportTriage
decides on a result's value with limits of its own, so the two need not agree, and a
laboratory whose critical flag differs from its limits is the case it has to handle.
Effect sizes come from cohort.toml and are illustrative.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from datetime import date
from typing import Any

from synthetichealthdata.cohort.model import MedicationEntry, PatientRecord, Result

Interval = tuple[float | None, float | None]
"""A reference interval as (low, high); None where the laboratory prints no limit."""


@dataclass(frozen=True)
class Analyte:
    key: str
    """ReportTriage's concept key, or ours where it has none (egfr)."""
    display: str
    unit: str
    female: Interval
    male: Interval
    critical_low: float | None = None
    """At or below this the laboratory flags the result LL."""
    critical_high: float | None = None
    """At or above this the laboratory flags the result HH."""
    decimals: int = 0
    by_age: tuple[tuple[int, Interval, Interval], ...] = ()
    """Where the interval changes with age: (from this age, female, male), youngest first.
    `female` and `male` are then the interval below the first age given."""

    def interval(self, sex: str, age: int | None = None) -> Interval:
        """The reference interval for a patient; without an age, that of the youngest."""
        female, male = self.female, self.male
        for from_age, f, m in self.by_age:
            if age is not None and age >= from_age:
                female, male = f, m
        return female if sex == "female" else male

    def flag(self, value: float, sex: str, age: int | None = None) -> str:
        low, high = self.interval(sex, age)
        if self.critical_high is not None and value >= self.critical_high:
            return "HH"
        if self.critical_low is not None and value <= self.critical_low:
            return "LL"
        if high is not None and value > high:
            return "H"
        if low is not None and value < low:
            return "L"
        return "N"


ANALYTES: dict[str, Analyte] = {
    a.key: a
    for a in (
        # Critical below 120 and above 155 (sodium), below 2.8 and above 6.2 (potassium):
        # the alert thresholds of the RCPA-AACB High-Risk Results Working Party (draft
        # position statement, 28 August 2025), written here as the nearest reported value.
        Analyte("sodium", "Sodium", "mmol/L", (135, 145), (135, 145), 119, 156),
        Analyte("potassium", "Potassium", "mmol/L", (3.5, 5.2), (3.5, 5.2), 2.7, 6.3, 1),
        Analyte("creatinine", "Creatinine", "umol/L", (45, 90), (60, 110)),
        Analyte("egfr", "eGFR", "mL/min/{1.73_m2}", (60, None), (60, None)),
        Analyte("haemoglobin", "Haemoglobin", "g/L", (115, 165), (130, 180), critical_low=70),
        Analyte(
            "white_cell_count", "White cell count", "10*9/L", (4.0, 11.0), (4.0, 11.0), 1.0, 50, 1
        ),
        Analyte("neutrophils", "Neutrophils", "10*9/L", (2.0, 7.5), (2.0, 7.5), 0.5, None, 1),
        Analyte("lymphocytes", "Lymphocytes", "10*9/L", (1.0, 4.0), (1.0, 4.0), 0.5, 10, 1),
        Analyte("platelets", "Platelets", "10*9/L", (150, 400), (150, 400), 20),
        Analyte("inr", "INR", "{INR}", (0.9, 1.3), (0.9, 1.3), critical_high=8.0, decimals=1),
        # Added for chronic disease monitoring. ALP, ALT, AST and GGT follow the Australasian
        # harmonised reference intervals for adults (AACB; Koerbin et al., Clin Chem Lab Med
        # 2019), ALT and AST as measured without pyridoxal phosphate. Urea follows the AACB's
        # recommended intervals by age and sex (same paper), which NSW Health Pathology
        # among others has adopted. Bilirubin and albumin are typical Australian adult
        # values: the AACB has proposed no interval for albumin.
        Analyte(
            "urea",
            "Urea",
            "mmol/L",
            (3.0, 7.0),
            (3.5, 8.0),
            decimals=1,
            by_age=((50, (3.5, 8.0), (4.0, 9.0)), (70, (4.0, 9.0), (4.5, 10.0))),
        ),
        Analyte("bilirubin", "Bilirubin", "umol/L", (None, 20), (None, 20)),
        Analyte("alp", "Alkaline phosphatase", "U/L", (30, 110), (30, 110)),
        Analyte("ggt", "Gamma GT", "U/L", (5, 35), (5, 50)),
        Analyte("alt", "ALT", "U/L", (5, 35), (5, 40)),
        Analyte("ast", "AST", "U/L", (5, 30), (5, 35)),
        Analyte("albumin", "Albumin", "g/L", (35, 50), (35, 50)),
        # Lipids are flagged at the decision limits of the AACB guideline for harmonised
        # lipid reporting (2018), which are neither reference intervals nor treatment targets.
        Analyte("cholesterol", "Cholesterol", "mmol/L", (None, 5.5), (None, 5.5), decimals=1),
        Analyte("triglycerides", "Triglycerides", "mmol/L", (None, 2.0), (None, 2.0), decimals=1),
        Analyte("hdl", "HDL cholesterol", "mmol/L", (1.2, None), (1.0, None), decimals=1),
        Analyte("ldl", "LDL cholesterol (calc)", "mmol/L", (None, 3.0), (None, 3.0), decimals=1),
        Analyte("hba1c_ifcc", "HbA1c (IFCC)", "mmol/mol", (20, 41), (20, 41)),
        Analyte("hba1c_ngsp", "HbA1c (NGSP)", "%", (4.0, 5.9), (4.0, 5.9), decimals=1),
        # Kidney Health Australia: albuminuria from 2.5 mg/mmol in men, 3.5 in women.
        Analyte(
            "uacr",
            "Urine albumin/creatinine ratio",
            "mg/mmol",
            (None, 3.5),
            (None, 2.5),
            decimals=1,
        ),
    )
}

PANELS = {
    "EUC": (
        "Electrolytes, urea and creatinine",
        "CH",
        ("sodium", "potassium", "urea", "creatinine", "egfr"),
    ),
    "LFT": (
        "Liver function tests",
        "CH",
        ("bilirubin", "alp", "ggt", "alt", "ast", "albumin"),
    ),
    "LIPIDS": ("Lipid studies", "CH", ("cholesterol", "triglycerides", "hdl", "ldl")),
    # Both units, % first: Australian reports still mostly lead with it.
    "HBA1C": ("Haemoglobin A1c", "CH", ("hba1c_ngsp", "hba1c_ifcc")),
    "ACR": ("Urine albumin/creatinine ratio", "CH", ("uacr",)),
    "FBC": (
        "Full blood count",
        "HM",
        ("haemoglobin", "white_cell_count", "neutrophils", "lymphocytes", "platelets"),
    ),
    "INR": ("INR", "HM", ("inr",)),
}
EGFR_REPORT_CAP = 90
"""Australian laboratories report an eGFR above 90 as ">90"."""


def egfr_ckd_epi(creatinine_umol: float, age: int, sex: str) -> float:
    """eGFR in mL/min/1.73 m2 from serum creatinine in umol/L, by the CKD-EPI 2009 equation
    without its race coefficient.

    This is the equation Australian laboratories report (Australasian Creatinine Consensus
    Working Group, Med J Aust 2012;197:224-5; still "the default equation used by pathology
    laboratories" in Med J Aust 2025;222:74-81). The 2021 refit, used in the United States,
    has not been adopted in Australia, and reads a few mL/min higher.
    """
    scr = creatinine_umol / 88.4
    kappa, alpha = (0.7, -0.329) if sex == "female" else (0.9, -0.411)
    ratio = scr / kappa
    egfr = 141 * min(ratio, 1) ** alpha * max(ratio, 1) ** -1.209 * 0.993**age
    return float(egfr) * (1.018 if sex == "female" else 1.0)


def creatinine_for(egfr: float, age: int, sex: str) -> float:
    """The creatinine (umol/L) that CKD-EPI turns into this eGFR, by bisection."""
    low, high = 10.0, 3000.0
    for _ in range(60):
        mid = (low + high) / 2
        if egfr_ckd_epi(mid, age, sex) > egfr:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def stage_of(egfr: float) -> str | None:
    if egfr >= 60:
        return None
    if egfr >= 45:
        return "G3a"
    if egfr >= 30:
        return "G3b"
    if egfr >= 15:
        return "G4"
    return "G5"


STAGE_RANGES = {"G3a": (45, 59), "G3b": (30, 44), "G4": (15, 29), "G5": (6, 14)}
NON_CKD_FLOOR = 70.0
"""Usual eGFR at the start of the history of a patient without CKD is drawn above this. CKD
prevalence is calibrated to measured eGFR below 60 (ABS NHMS), so the patients without it
must measure 60 or more nearly always: the margin leaves room for three years' decline, the
creatinine rise on an ACE inhibitor or ARB, and test-to-test variation. A few still dip
below 60, as unrecognised early CKD does in practice."""
LDL_MAX_TRIGLYCERIDES = {"friedewald": 4.5, "sampson": 9.0}
"""mmol/L. Above this the equation is invalid and the laboratory reports no calculated LDL."""
CHOLESTEROL_MG_DL = 38.67
TRIGLYCERIDE_MG_DL = 88.57
"""mg/dL per mmol/L, for the Sampson-NIH equation, which is fitted in mg/dL."""


def ldl_friedewald(cholesterol: float, hdl: float, triglycerides: float) -> float:
    """Calculated LDL cholesterol, all in mmol/L (Friedewald 1972)."""
    return cholesterol - hdl - triglycerides / 2.2


def ldl_sampson(cholesterol: float, hdl: float, triglycerides: float) -> float:
    """Calculated LDL cholesterol by the Sampson-NIH equation, all in mmol/L (Sampson et al.,
    JAMA Cardiol 2020;5:540-8). It reads a little higher than Friedewald when LDL is low and
    triglycerides are high, and holds to a triglyceride of 9.0 mmol/L."""
    tc, h = cholesterol * CHOLESTEROL_MG_DL, hdl * CHOLESTEROL_MG_DL
    tg = triglycerides * TRIGLYCERIDE_MG_DL
    ldl = tc / 0.948 - h / 0.971 - (tg / 8.56 + tg * (tc - h) / 2140 - tg * tg / 16100) - 9.44
    return ldl / CHOLESTEROL_MG_DL


LDL_EQUATIONS = {"friedewald": ldl_friedewald, "sampson": ldl_sampson}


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
    age = person.age_on(day)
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
    values["creatinine"] = creatinine
    values["egfr"] = egfr_ckd_epi(creatinine, age, person.sex)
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
    on_warfarin = any(m.drug == "warfarin" for m in meds)
    values["inr"] = (
        max(0.8, rng.gauss(2.5, 0.45)) if on_warfarin else baseline.inr + rng.gauss(0, 0.05)
    )
    if baseline.chemistry is not None:
        values.update(
            _chemistry(
                baseline.chemistry,
                classes,
                stage,
                dialysis,
                values["egfr"],
                rng,
                effects.get("hba1c"),
                effects.get("hba1c_titrated_to"),
            )
        )

    results = []
    for key in analytes:
        if key not in values:
            continue  # an analyte added after this baseline was drawn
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
        low, high = a.interval(person.sex, age)
        flag = "N" if comparator else a.flag(value, person.sex, age)
        if key == "inr" and on_warfarin:
            # The request says warfarin: the interval of people not anticoagulated does not
            # apply, so none is printed and only a critical result is flagged.
            low = high = None
            flag = flag if flag == "HH" else "N"
        results.append(Result(key, float(value), a.unit, low, high, flag, comparator))
    return tuple(results)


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
