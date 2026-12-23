"""Which chronic conditions an adult has: prevalence by age and sex, and the draw.

A condition's prevalence comes from `data/cohort_calibration.toml` (ABS-calibrated, written by
`cohort/calibrate.py`) where there is one, else from [conditions] in `data/cohort.toml`.
Conditions are drawn in the order of `CHRONIC`, so that one can be more likely with another
(`more_likely_with`) while each keeps its overall prevalence.

An Aboriginal or Torres Strait Islander patient of a remote practice has rates of their own for a
few conditions: `own` below, [rates] of `data/remote.toml` (`remote.rates`); None is everyone else.
"""

from __future__ import annotations

import random
import tomllib
from bisect import bisect_right
from functools import cache
from importlib.resources import files
from typing import Any

from synthetichealthdata.cohort.spec import _band, parameters, weighted

CHRONIC = (
    "hypertension",
    "type_2_diabetes",
    "dyslipidaemia",
    "ckd",
    "atrial_fibrillation",
    "heart_failure",
    "ischaemic_heart_disease",
    "asthma",
    "copd",
    "osteoarthritis",
    "chronic_back_pain",
    "depression",
    "anxiety",
    "gord",
    "hypothyroidism",
    "osteoporosis",
)
"""Drawn in this order, so a condition can depend on those before it."""


@cache
def calibration() -> dict[str, Any]:
    """ABS-calibrated prevalences (cohort_calibration.toml), or {} if none were generated."""
    path = files("synthetichealthdata.data").joinpath("cohort_calibration.toml")
    return tomllib.loads(path.read_text("utf-8")).get("conditions", {}) if path.is_file() else {}


def marginal(concept: str, sex: str, band: int) -> float:
    """A condition's prevalence in the population: ABS-calibrated where possible, then a
    published figure by sex, else illustrative."""
    found = calibration().get(concept)
    if found is not None:
        return float(found[sex][band])
    cfg = parameters()["conditions"][concept]
    if "prevalence_by_sex" in cfg:
        return float(cfg["prevalence_by_sex"][sex][band])
    return float(cfg["prevalence"][band])


def prevalence(concept: str, sex: str, age: int, own: dict[str, Any] | None = None) -> float:
    """A condition's prevalence at an age: the patient's `own` rate where there is one, else the
    national one (`marginal`), times the factor of `own` where it has one."""
    own = own or {}
    if table := own.get("prevalence", {}).get(concept):
        return float(table[sex][bisect_right(table["ages"], age) - 1])
    factor = own.get("times_national", {}).get(concept, 1.0)
    return marginal(concept, sex, _band(age)) * float(factor)


def _expected_factor(concept: str, sex: str, age: int, own: dict[str, Any] | None) -> float:
    """The mean of a condition's comorbidity multiplier across the population.

    Dividing the base rate by it keeps the overall prevalence at the marginal: without it,
    "CKD is twice as likely with diabetes" would inflate CKD above the ABS figure. The
    conditions it depends on are treated as independent of each other, an approximation.
    """
    factor = 1.0
    for other, f in parameters()["conditions"][concept].get("more_likely_with", {}).items():
        factor *= 1 + prevalence(other, sex, age, own) * (f - 1)
    return factor


def dialysis_share(age: float, cfg: dict[str, Any]) -> float:
    """The share of patients at stage 5 who are on dialysis, at this age.

    `cfg` is [conditions.haemodialysis]: `share_of_g5` has one share for each age band, and
    `from_age` the age each band starts at. An older patient is more often managed without
    dialysis, so the share falls steeply from 75.
    """
    return float(cfg["share_of_g5"][max(bisect_right(cfg["from_age"], age) - 1, 0)])


def draw_conditions(
    rng: random.Random, age: int, sex: str = "female", own: dict[str, Any] | None = None
) -> tuple[dict[str, bool], str | None]:
    cfg = parameters()["conditions"]
    has: dict[str, bool] = {}
    for concept in CHRONIC:
        p = prevalence(concept, sex, age, own) / _expected_factor(concept, sex, age, own)
        for other, factor in cfg[concept].get("more_likely_with", {}).items():
            if has.get(other):
                p *= factor
        has[concept] = rng.random() < min(p, 0.95)
    stage = None
    if has["ckd"]:
        mine = (own or {}).get("conditions", {})
        stage = weighted(rng, (cfg["ckd"] | mine.get("ckd", {}))["stages"])
        if stage == "G5":
            # Stage 5 is on record for every patient at G5, on dialysis or not (issue 41).
            dialysis = cfg["haemodialysis"] | mine.get("haemodialysis", {})
            has["haemodialysis"] = rng.random() < dialysis_share(age, dialysis)
            has["esrf"] = True
    return has, stage
