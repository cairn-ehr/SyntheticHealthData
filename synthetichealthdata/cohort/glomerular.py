"""A new glomerular disease of an adult: who has one, which, and when it shows (issue 120, part D).

IgA nephropathy and ANCA-associated vasculitis come at the published rates for the patient's age and
sex, times `CohortSpec.glomerular_disease`. At the published rates about one default cohort in six
has a patient with either; a user who needs them for a test asks for more.

This module also holds what the later steps share: the `Course` of IgA nephropathy, which
`glomerular_course` draws and plays, and the usual values it changes (`usual`).

The design is docs/superpowers/specs/2026-12-27-glomerular-adult-design.md, and every value is in
data/glomerular.toml.
"""

from __future__ import annotations

import math
import random
import tomllib
from bisect import bisect_right
from dataclasses import dataclass, replace
from datetime import date, timedelta
from functools import cache
from importlib.resources import files
from statistics import NormalDist
from typing import TYPE_CHECKING, Any

from synthetichealthdata.cohort import vasculitis
from synthetichealthdata.cohort.model import MedicationEntry

if TYPE_CHECKING:  # physiology.py holds a Course, so it is only needed for the type
    from synthetichealthdata.cohort.physiology import Baseline

IGA = "iga_nephropathy"
ANCA = "anca_vasculitis"
"""The concept keys of the two diseases, as cohort.toml's [conditions] has them."""


@cache
def parameters() -> dict[str, Any]:
    text = files("synthetichealthdata.data").joinpath("glomerular.toml").read_text("utf-8")
    return tomllib.loads(text)


@dataclass(frozen=True)
class Onset:
    """A disease and the day it shows: the patient's first visit about it."""

    disease: str
    day: date


@cache
def rate(disease: str, age: int, sex: str) -> float:
    """New cases per person a year at an adult's `age` and `sex`, as published.

    The published rate is of all adults together, and the ages of the patients are given by their
    median and quartiles. So the cases of a year are shared out by age band and sex, and each share
    is divided by the people in it. The ages are read as a normal distribution cut at 18, whose
    standard deviation is the distance of the quartiles over 1.349 (as in
    `kidney_cause.glomerular_weights`).
    """
    cfg, people = parameters()["rates"][disease], parameters()["population"]
    from_age = people["from_age"]
    band = bisect_right(from_age, age) - 1
    median, lower, upper = cfg["ages"]
    ages = NormalDist(median, (upper - lower) / 1.349)
    below = [ages.cdf(a) for a in from_age] + [1.0]  # the last band has no upper end
    of_age = (below[band + 1] - below[band]) / (1 - below[0])
    of_sex = cfg["male"] if sex == "male" else 1 - cfg["male"]
    cases = cfg["per_100000_adults"] / 100_000 * (sum(people["male"]) + sum(people["female"]))
    return float(cases * of_age * of_sex / people[sex][band])


def drawn(
    rng: random.Random, times: float, age: int, sex: str, start: date, end: date
) -> Onset | None:
    """The glomerular disease that shows in an adult between `start` and `end`, if one does, at
    `times` the published rates.

    For each disease the first draw gives the multiplier at which this patient would just have it
    (cases that come at a constant rate, so the chance over the years is 1 - exp(-rate * years *
    times)), and the second the day. Neither depends on `times`, so a higher multiplier keeps every
    patient a lower one had, on the same day. Someone with both has the one that a lower multiplier
    gives first. Four numbers are always taken.
    """
    days = (end - start).days
    found: list[tuple[float, Onset]] = []
    for disease in (IGA, ANCA):
        chance, place = rng.random(), rng.random()
        if days <= 0:
            continue
        needs = -math.log(1 - chance) / (rate(disease, age, sex) * days / 365.25)
        if needs < times:  # so 0 draws nobody
            found.append((needs, Onset(disease, start + timedelta(days=int(place * days)))))
    return min(found, key=lambda f: f[0])[1] if found else None


@dataclass(frozen=True)
class Course:
    """IgA nephropathy found in the history: its days, and what the documents state of it.

    The days are drawn at the start (`glomerular_course.begun`), whether or not the history lasts
    that long. What depends on results is added when the course is played up to the diagnosis.
    """

    first: date
    """The first visit. The urine's albumin is raised from this day on."""
    visible: bool
    """Whether the patient came with visible blood; if not, a dipstick at a visit found it."""
    collected: date
    """The first tests: blood, and urine for its ratio and for microscopy."""
    serology: date
    """The day the complement and the antibodies are reported."""
    urine: date
    """The day the microscopy and culture of the urine are reported."""
    ultrasound: date
    results: date
    """The visit about all of these, at which the GP refers and an NSAID stops."""
    repeat: date
    """EUC and uACR again, four weeks later."""
    letters: tuple[date, date, date]
    """The nephrologist's: before the biopsy, with its result, and three months later."""
    biopsy: date
    diagnosis: date
    """The visit about the second letter: both conditions go on record, and treatment starts."""
    before_third: date
    """The tests before the third letter."""
    uacr: float
    """The usual uACR from `first` on, before any medicine lowers it (`usual`)."""
    casts: bool
    red_cells: int
    """x10^6/L, in the first urine."""
    stopped: str | None = None
    """The NSAID stopped at `results`."""
    pressure: tuple[int, int] | None = None
    """The blood pressure at the diagnosis, before a medicine started; None until it is made."""
    started: tuple[MedicationEntry, ...] = ()
    """The medicines the course started, oldest first."""
    steroid: bool = False
    """Whether the nephrologist started prednisolone at the third letter."""


def usual(baseline: Baseline, day: date) -> Baseline:
    """The patient's usual values on `day`: with the disease's albumin from its first day on. The
    eGFR is not changed here: the disease was there before it showed, so one line runs through the
    whole history (`Baseline.egfr`). A patient with vasculitis has the values of
    `vasculitis.usual`."""
    course, chemistry = baseline.glomerular, baseline.chemistry
    if isinstance(course, vasculitis.Course):
        return vasculitis.usual(baseline, day)
    if course is None or chemistry is None or day < course.first:
        return baseline
    return replace(baseline, chemistry=replace(chemistry, uacr=course.uacr))
