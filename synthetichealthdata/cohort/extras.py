"""The tests a GP adds to a routine collection (thyroid function, iron studies, vitamin D,
B12, CRP and PSA): each patient's usual values, and the results on a day."""

from __future__ import annotations

import math
import random
from datetime import date
from typing import Any

from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.model import PatientRecord, Result
from synthetichealthdata.cohort.physiology import Extras, _ramp


def draw_extras(rng: random.Random, sex: str, age: int) -> Extras:
    """Nine draws, whatever the patient, so that the stream reads the same for everyone."""
    male = sex == "male"
    # Ferritin: about a quarter of women under 50 are drawn below 30 ug/L and few men are,
    # and about one man in eight above 300. Illustrative: no Australian figure for adults
    # was read when this was written (2026-11-29).
    if male:
        ferritin_median, ferritin_sd = 150.0, 0.6
    elif age < 50:
        ferritin_median, ferritin_sd = 50.0, 0.75
    else:
        ferritin_median, ferritin_sd = 95.0, 0.6
    draws = [rng.gauss(0, 1) for _ in range(9)]
    return Extras(
        tsh_z=draws[0],
        ft4=min(19.0, max(11.0, 15.0 + 1.8 * draws[1])),
        ferritin=max(4.0, ferritin_median * math.exp(ferritin_sd * draws[2])),
        iron=max(6.0, 17.0 + 4.5 * draws[3]),
        transferrin=max(1.8, 2.7 + 0.3 * draws[4]),
        # Vitamin D: 23% of adults were deficient, below 50 nmol/L (ABS, Australian Health
        # Survey: Biomedical Results for Nutrients, 2011-12). Seasons and supplements are
        # not modelled.
        vitamin_d=max(15.0, 68.0 + 24.0 * draws[5]),
        # B12 falls a little with age.
        b12=380.0 * (0.9 if age >= 75 else 1.0) * math.exp(0.35 * draws[6]),
        # CRP: about one result in ten is above 5 mg/L in people who are well.
        crp=max(0.3, 1.5 * math.exp(0.9 * draws[7])),
        # PSA rises 3.2% a year (Oesterling 1993), here from a median of 0.7 ug/L at 45,
        # with a spread that puts about 5% of men above the limit of their age: the limits
        # are that study's 95th percentiles.
        psa=(0.7 * math.exp(0.032 * (age - 45)) * math.exp(0.85 * draws[8]) if male else None),
    )


TSH_STATES = {"none": (1.5, 0.55), "treated": (1.8, 0.9), "untreated": (7.0, 0.35)}
"""(median mIU/L, spread of its logarithm) of usual TSH. Without thyroid disease about 4% of
adults are above 4.0 (subclinical hypothyroidism 5%: Walsh et al., Med J Aust 2016). On
levothyroxine about a quarter are outside the interval at any time (25% in Empson et al.,
Intern Med J 2007), most of them above it. Untreated recorded hypothyroidism is mostly
subclinical."""
LEVOTHYROXINE_WEEKS = 6
"""TSH takes about six weeks to settle after levothyroxine starts."""


def measure_extras(
    record: PatientRecord,
    extras: Extras,
    history_start: date,
    day: date,
    analytes: tuple[str, ...],
    effects: dict[str, Any],
    rng: random.Random,
) -> tuple[Result, ...]:
    """The results of the added tests on this day. The same draws are taken whichever
    analytes are asked for."""
    person = record.person
    age = person.recorded_age_on(day)  # the laboratory's, for its intervals (issue 45)
    classes = {m.drug_class: _ramp(m, day, 90) for m in record.taking(day)}
    noise = [rng.gauss(0, 1) for _ in range(8)]
    hypothyroid = any(c.concept == "hypothyroidism" and c.active_on(day) for c in record.conditions)
    settled = min(
        (
            _ramp(m, day, 7 * LEVOTHYROXINE_WEEKS)
            for m in record.taking(day)
            if m.drug_class == "levothyroxine"
        ),
        default=0.0,
    )
    before = TSH_STATES["untreated" if hypothyroid else "none"]
    after = TSH_STATES["treated"]
    median = math.exp((1 - settled) * math.log(before[0]) + settled * math.log(after[0]))
    spread = (1 - settled) * before[1] + settled * after[1]
    tsh = max(0.01, median * math.exp(spread * extras.tsh_z + 0.15 * noise[0]))
    # Free T4 moves against TSH: low when TSH is well above its interval, high when it is
    # suppressed.
    ft4 = extras.ft4 - 2.2 * math.log(max(tsh, 0.02) / 1.6) / math.log(4) + 0.6 * noise[1]
    stage = "G5" if record.has("haemodialysis") else record.ckd_stage
    relative = effects.get("extras_relative", {})

    def moved(analyte: str) -> float:
        table = relative.get(analyte, {})
        factor = 1.0 + sum(table.get(cls, 0.0) * w for cls, w in classes.items())
        return float(factor * (1.0 + table.get(stage or "", 0.0)))

    ferritin = extras.ferritin * moved("ferritin") * math.exp(0.12 * noise[2])
    # Iron and transferrin follow the stores: with ferritin below 30 iron is low and
    # transferrin high, so the saturation falls with them.
    deplete = min(1.0, max(0.0, (30.0 - ferritin) / 20.0))
    iron = max(2.0, extras.iron * (1 - 0.5 * deplete) * (1 + 0.2 * noise[3]))
    transferrin = (extras.transferrin + 0.6 * deplete) * (1 + 0.04 * noise[4])
    years = (day - history_start).days / 365.25
    values = {
        "tsh": tsh,
        "ft4": max(3.0, ft4),
        "ferritin": ferritin,
        "iron": iron,
        "transferrin": transferrin,
        # Saturation of the iron-binding capacity, 25.1 umol of iron per gram of transferrin.
        "transferrin_saturation": 100 * round(iron) / (round(transferrin, 1) * 25.1),
        "vitamin_d": max(10.0, extras.vitamin_d * (1 + 0.1 * noise[5])),
        "b12": extras.b12 * moved("b12") * (1 + 0.08 * noise[6]),
        "crp": max(0.3, extras.crp * math.exp(0.35 * noise[7])),
    }
    if extras.psa is not None:
        values["psa"] = extras.psa * math.exp(0.032 * years) * math.exp(0.1 * noise[0])
    tsh_flag = ANALYTES["tsh"].flag(round(tsh, 2), person.sex, age)
    results = []
    for key in analytes:
        if key not in values:
            continue  # PSA in a woman
        if key == "ft4" and not hypothyroid and tsh_flag == "N":
            continue  # reported only with known thyroid disease or an abnormal TSH
        a = ANALYTES[key]
        value = round(values[key], a.decimals)
        low, high = a.interval(person.sex, age)
        results.append(Result(key, float(value), a.unit, low, high, a.flag(value, person.sex, age)))
    return tuple(results)
