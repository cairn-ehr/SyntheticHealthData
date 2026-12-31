"""The age at which a condition began, from yearly rates of new diagnoses, given that the
person has it today.

Each year of life `a`, from 18 to today's age, has a weight: the rate of new diagnoses at `a`,
times the chance of having had no diagnosis in the years before `a` (exp of minus the sum of
their yearly rates), times the chance of not having died of the condition since. The onset
falls in a year in proportion to its weight, evenly within the year.

The last factor is `exp(-excess_deaths * k)` for an onset `k` years ago: people with the
condition die faster than others of their age, so of those alive with it today, fewer began
long ago.

The year of life `age - k` is taken to lie k to k+1 years before today, for k from 0 to
`longest - 1`; "years ago" below counts on that scale.

A rate table has `ages` (where each band starts, from 18) and, for `male` and `female`, new
diagnoses a year per 1,000 people without the condition, as `[onset.atrial_fibrillation]` in
`cohort.toml`.
"""

import math
from bisect import bisect_right
from collections.abc import Mapping, Sequence
from typing import Any


def rate(table: Mapping[str, Any], sex: str, age: int) -> float:
    """New diagnoses a year for one person of `age`: the figure of the age band, over 1,000."""
    return float(table[sex][max(bisect_right(table["ages"], age) - 1, 0)]) / 1000


def weights(
    table: Mapping[str, Any], excess_deaths: float, sex: str, age: int, longest: int
) -> list[float]:
    """The weight of the year of life `age - k`, for k from 0 to `longest - 1`; a year before
    18 has none."""
    result = []
    for k in range(longest):
        a = age - k
        undiagnosed = math.exp(-sum(rate(table, sex, before) for before in range(18, a)))
        onset = rate(table, sex, a) * undiagnosed if a >= 18 else 0.0
        result.append(onset * math.exp(-excess_deaths * k))
    return result


def _within(k: int, start: float, stop: float) -> float:
    """How much of the year from k to k+1 years ago lies between `start` and `stop`."""
    return max(0.0, min(stop, k + 1) - max(start, k))


def share(weights: Sequence[float], start: float, stop: float) -> float:
    """The share of the whole curve between `start` and `stop` years ago; a part of a year
    counts in proportion. Needs a weight above 0: an age of 18 or over."""
    return sum(w * _within(k, start, stop) for k, w in enumerate(weights)) / sum(weights)


def years_ago(weights: Sequence[float], start: float, stop: float, quantile: float) -> float:
    """How many years ago is the point, between `start` and `stop` years ago, with `quantile`
    of that part's weight on its older side: 0 gives the oldest point of the part that has
    weight, 1 gives `start`; a part with no weight gives `start`."""
    left = quantile * share(weights, start, stop) * sum(weights)
    for k in reversed(range(len(weights))):
        mass = weights[k] * _within(k, start, stop)
        if mass > 0 and left <= mass:
            return min(stop, k + 1) - left / weights[k]
        left -= mass
    return start  # quantile 1, where rounding leaves a trace over
