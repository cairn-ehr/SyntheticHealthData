"""A new glomerular disease of an adult: who has one, which, and when it shows (issue 120, part D).

IgA nephropathy and ANCA-associated vasculitis come at the published rates for the patient's age and
sex, times `CohortSpec.glomerular_disease`. At the published rates about one default cohort in six
has a patient with either; a user who needs them for a test asks for more.

The design is docs/superpowers/specs/2026-12-27-glomerular-adult-design.md, and every value is in
data/glomerular.toml.
"""

from __future__ import annotations

import math
import random
import tomllib
from bisect import bisect_right
from dataclasses import dataclass
from datetime import date, timedelta
from functools import cache
from importlib.resources import files
from statistics import NormalDist
from typing import Any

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
