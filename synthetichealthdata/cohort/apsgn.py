"""Acute post-streptococcal glomerulonephritis (APSGN) in a child of a remote community: whether
and when a child has it, and how badly.

Some weeks after skin sores or a sore throat a child has a puffy face, dark urine and a high
blood pressure. `draw_case` draws all of that for one child, before anything is written:
apsgn_record.py puts it in the record. A child has it once at most, as nearly every child does.

Every figure is in data/apsgn.toml (`cfg`) with its source or marked as a judgement; the design is
docs/superpowers/specs/2026-12-23-apsgn-design.md. Pure functions over a stream of their own.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from itertools import pairwise
from statistics import NormalDist
from typing import Any

from synthetichealthdata.cohort.child_conditions import YEAR_DAYS
from synthetichealthdata.cohort.child_results import Z_QUARTILE, from_quartiles
from synthetichealthdata.cohort.visits import _poisson
from synthetichealthdata.cohort.workdays import is_working_day

UNWELL = 4
"""Days the child may have been puffy before the clinic sees it: another visit on one of them would
have seen it."""


@dataclass(frozen=True)
class Case:
    """One child's illness, as it is on the day the clinic sees the child."""

    day: date
    """The day the child is brought to the clinic."""
    home: date | None
    """The day the child leaves hospital; None for one who is kept in the community."""
    had_sores: bool
    sores_seen: date | None
    """The clinic's visit for the skin sores it follows, where there was one."""
    sores_weeks: int
    """Weeks since the sores began, for those the clinic did not see."""
    throat_weeks: int | None
    """Weeks since a sore throat; None for a child who had none."""
    visible_haematuria: bool
    face: bool
    legs: bool
    p95: float
    """The 95th centile of the systolic pressure at the child's age."""
    over: int | None
    """mmHg above it; None for a child whose pressure is normal."""


def per_year(place: str, cfg: dict[str, Any]) -> float:
    """New cases a year per child under 15 in the community `place`."""
    r = cfg["rate"]
    cape = place in r["communities"]
    return float(r["cape_york_torres_strait"] if cape else r["others"]) / 100_000


def times(age: float, sex: str, cfg: dict[str, Any]) -> float:
    """How many times the mean rate of children under 15 a child of `age` and `sex` has: the
    share of the cases in the child's ages over the share of the children."""
    r = cfg["rate"]
    total = sum(share for _, _, share in r["ages"])
    of_age = next(
        (share / total * 15 / (to - low) for low, to, share in r["ages"] if low <= age < to), 0.0
    )
    return float(of_age * 2 * (r["boys"] if sex == "male" else 1 - r["boys"]))


def p95(sex: str, age: float, cfg: dict[str, Any]) -> float:
    """The 95th centile of the systolic pressure at `age` years, on the line between the ages
    that [pressure].p95 gives; below the first of them, the first's."""
    k = 0 if sex == "male" else 1
    rows = [(float(a), float(v[k])) for a, v in cfg["pressure"]["p95"].items()]
    for (a, low), (b, high) in pairwise(rows):
        if age < b:
            return low + (high - low) * max(0.0, age - a) / (b - a)
    return rows[-1][1]


def first_day(
    rng: random.Random,
    birth: date,
    sex: str,
    start: date,
    end: date,
    rate: float,
    cfg: dict[str, Any],
) -> date | None:
    """The day from `start` to before `end` on which a child first has it, at `rate` (`per_year`)
    times that of the child's age and sex, 30 days at a time; None for a child who does not."""
    block = start
    while block < end:
        length = min(30, (end - block).days)
        here = rate * times((block - birth).days / YEAR_DAYS, sex, cfg)
        if _poisson(rng, here * length / YEAR_DAYS):
            return block + timedelta(days=rng.randrange(length))
        block += timedelta(days=length)
    return None


def after_sores(
    rng: random.Random, day: date, seen: Sequence[date], cfg: dict[str, Any]
) -> tuple[date, date | None]:
    """The day of an illness that follows skin sores, drawn for `day`, and the visit it follows:
    some weeks after the nearest of the clinic's visits for them (`seen`), or `day` itself and
    None where none is within `near_days`."""
    b = cfg["before"]
    near = min(seen, key=lambda d: abs((day - d).days), default=None)
    if near is None or abs((day - near).days) > b["near_days"]:
        return day, None
    low, high = b["sores_weeks"]
    return near + timedelta(days=rng.randint(low * 7, high * 7)), near


def _over(share: float, cfg: dict[str, Any]) -> int | None:
    """mmHg above the 95th centile for the child who is at `share` of all cases by blood
    pressure, the lowest first; None for the part of them whose pressure is normal."""
    normal, p = 1 - cfg["signs"]["hypertension"], cfg["pressure"]
    if share < normal:
        return None
    median, q1, q3 = p["above"]
    place = min(max((share - normal) / (1 - normal), 0.001), 0.999)
    spread = math.log(q3 / q1) / (2 * Z_QUARTILE)
    above = median * math.exp(spread * NormalDist().inv_cdf(place))
    return int(max(1, min(round(above), p["most_above"])))


def draw_case(
    rng: random.Random,
    birth: date,
    sex: str,
    state: str,
    start: date,
    end: date,
    rate: float,
    seen: Sequence[date],
    taken: Callable[[date], bool],
    cfg: dict[str, Any],
) -> Case | None:
    """The illness of a child in the history from `start` to before `end`, or None. `rate` is
    `per_year` of the child's community and `seen` the days the clinic saw the child's skin
    sores. The day moves on until none of the days before it (`UNWELL`), itself and those of the
    stay in hospital is `taken`."""
    day = first_day(rng, birth, sex, start, end, rate, cfg)
    if day is None:
        return None
    b, s = cfg["before"], cfg["signs"]
    had_sores, visit = rng.random() < b["sores"], None
    if had_sores:
        day, visit = after_sores(rng, day, seen, cfg)
    severity = rng.random()
    stays = severity < 1 - cfg["admitted"][state]  # the lowest pressures are kept at home
    length = round(from_quartiles(rng, *cfg["stay"]["days"]))
    nights = 0 if stays else min(max(length, cfg["stay"]["least"]), cfg["stay"]["most"])
    while day < end and (
        not is_working_day(day)
        or any(taken(day + timedelta(days=k)) for k in range(-UNWELL, nights + 1))
    ):
        day += timedelta(days=1)
    if not start <= day < end:
        return None
    face = rng.random() < s["face"]
    throat = rng.randint(*b["throat_weeks"])
    return Case(
        day=day,
        home=None if stays else day + timedelta(days=nights),
        had_sores=had_sores,
        sores_seen=visit,
        sores_weeks=rng.randint(*b["sores_weeks"]),
        throat_weeks=throat if rng.random() < b["throat"] else None,
        visible_haematuria=rng.random() < s["visible_haematuria"] or not face,
        face=face,
        legs=rng.random() < s["legs"],
        p95=p95(sex, (day - birth).days / YEAR_DAYS, cfg),
        over=_over(severity, cfg),
    )
