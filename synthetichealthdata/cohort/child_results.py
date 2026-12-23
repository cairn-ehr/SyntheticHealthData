"""A child's laboratory values: drawn from the reference interval of the child's age.

A reference interval is the central 95% of healthy children of that age, so a healthy child's
value is drawn log-normally with the interval's two limits as its 2.5th and 97.5th centiles.
One value in twenty then falls outside its interval, which is what an interval means, and no
value can contradict the interval printed beside it. An illness replaces what it moves (the
neutrophils, the CRP) with a draw from a median and quartiles (`from_quartiles`).

A child has no usual level of their own here: two collections are two independent draws. The
adults' values come from physiology.py, which children do not use. The design is
docs/superpowers/specs/2026-12-06-paediatric-reports-design.md.
"""

from __future__ import annotations

import math
import random
from datetime import date

from synthetichealthdata.cohort.analytes import ANALYTES, DAY, MONTH
from synthetichealthdata.cohort.model import Panel, Result
from synthetichealthdata.cohort.panels import PANELS

OTHER_CELLS = 0.9
"""The share of the white cells that are neutrophils or lymphocytes; monocytes, eosinophils
and basophils are the other tenth. A judgement, so that a count agrees with its differential."""
Z_95 = 1.959964
"""Standard deviations from the middle to the 2.5th and 97.5th centiles of a normal curve."""
Z_QUARTILE = 0.674490
"""Standard deviations from the middle to a quartile."""
MONTH_BANDS_FROM = 8
"""Months: the youngest age at which an interval changes on a month of age (analytes.py). Every
band younger than that begins at a number of days or weeks, every band from then on a whole
month: a test holds analytes.py to it."""
NUDGE = 1e-9
"""Years (a thirtieth of a second), added to an age so that the day a band begins is never
below the band's limit by the last digit of a floating-point product (`26 * WEEK`)."""


def years_old(birth: date, day: date) -> float:
    """Age on `day` in years, counted as a laboratory counts it to choose an interval: by the
    day until 8 months, where an infant's intervals change at so many days or weeks, and in
    whole calendar months from then. A band that begins at 13 months or at 6 years so begins
    on that day of the month or on the birthday, and not up to three days late, as the days
    divided by 365.25 would have it."""
    months = (day.year - birth.year) * 12 + day.month - birth.month - (day.day < birth.day)
    if months < MONTH_BANDS_FROM:
        return min((day - birth).days * DAY, MONTH_BANDS_FROM * MONTH - 2 * NUDGE) + NUDGE
    return months / 12 + NUDGE


def healthy(rng: random.Random, key: str, sex: str, age: float) -> float:
    """A healthy child's value of analyte `key` at `age` years: log-normal, with the limits of
    the reference interval as its 2.5th and 97.5th centiles. One draw."""
    low, high = ANALYTES[key].interval(sex, age)
    assert low is not None and high is not None, f"{key} has no two-sided interval at {age}"
    middle = (math.log(low) + math.log(high)) / 2
    spread = (math.log(high) - math.log(low)) / (2 * Z_95)
    return rng.lognormvariate(middle, spread)


def from_quartiles(rng: random.Random, median: float, q1: float, q3: float) -> float:
    """A value from a log-normal curve with this median and the spread of these quartiles, as
    a study reports them ("median 20, interquartile range 8 to 45"). One draw."""
    spread = math.log(q3 / q1) / (2 * Z_QUARTILE)
    return rng.lognormvariate(math.log(median), spread)


def result(key: str, value: float, sex: str, age: float) -> Result:
    """`value` as the laboratory reports it for a child of `age` years: rounded as the analyte
    is, with the reference interval and the flag of that age."""
    analyte = ANALYTES[key]
    reported = float(round(value, analyte.decimals))
    low, high = analyte.interval(sex, age)
    return Result(key, reported, analyte.unit, low, high, analyte.flag(reported, sex, age))


def panel(code: str, results: tuple[Result, ...]) -> Panel:
    """The panel `code` of panels.PANELS (FBC, CRP, HBA1C) with these results."""
    title, section, _ = PANELS[code]
    return Panel(code=code, title=title, section=section, results=results)


def blood_count(
    rng: random.Random, sex: str, age: float, neutrophils: float | None = None
) -> Panel:
    """A full blood count for a child of `age` years. Haemoglobin, lymphocytes and platelets
    are a healthy child's; so are the neutrophils, unless an illness gives them. The white
    cell count is the neutrophils and lymphocytes over OTHER_CELLS, so the three agree. Four
    draws, whether or not `neutrophils` is given."""
    values = {
        key: healthy(rng, key, sex, age)
        for key in ("haemoglobin", "neutrophils", "lymphocytes", "platelets")
    }
    if neutrophils is not None:
        values["neutrophils"] = neutrophils
    values["white_cell_count"] = (values["neutrophils"] + values["lymphocytes"]) / OTHER_CELLS
    return panel("FBC", tuple(result(key, values[key], sex, age) for key in PANELS["FBC"][2]))
