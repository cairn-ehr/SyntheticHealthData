"""What a laboratory calculates from a result: the eGFR (and the creatinine behind one),
the CKD stage it falls in, and calculated LDL cholesterol."""

from __future__ import annotations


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


def kdigo_g(egfr: float) -> str:
    """KDIGO's category of kidney function, G1 to G5: `stage_of`, with G1 from 90 and G2 from 60.
    Neither is kidney disease without another sign of it, such as albuminuria."""
    return stage_of(egfr) or ("G1" if egfr >= 90 else "G2")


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
