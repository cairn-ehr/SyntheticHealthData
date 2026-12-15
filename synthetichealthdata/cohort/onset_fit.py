"""How a "derived" onset curve of child_conditions.toml is made, so that it can be made again.

A condition's `onset` is the cumulative share of children diagnosed by each age. No source gives
it: the research cites how many children have the condition at some ages (`prevalence`), and the
curve is fitted so that, with the condition's `remission`, it gives those figures. This module is
that fit. Nothing in a cohort calls it: a cohort reads the curves the file holds.

The method. The ages of a curve's points are chosen by hand (a judgement of the shape, said
beside each curve). Between two neighbouring ages the curve rises by a step, and the share with
the condition at any age is a sum over the steps, each step times what one whole step would
give. So the steps that best meet the figures are a least-squares problem, with one condition:
no step is below zero, as a cumulative share never falls ("non-negative least squares"). Each
figure counts by its relative miss, so that a figure of 0.4% counts as much as one of 20%.

Where a curve has more steps than cited figures (eczema, ADHD), many curves meet the figures and
the fit gives only one of them: the file's shape is then a judgement, or was smoothed by hand.

Run `uv run python -m synthetichealthdata.cohort.onset_fit` to see each curve of the file beside
its fit. A test holds the file's curves to the fit (tests/test_onset_fit.py).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from functools import partial
from typing import Any

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.child_conditions import (
    Curve,
    onset_curve,
    prevalence_at,
    treated_at,
)

Measure = Callable[[dict[str, Any], str, float], float]
"""What a figure counts, of a condition, a sex and an age in years: `prevalence_at`, or for ADHD
the share on a medicine."""

Targets = Sequence[Sequence[float]]
"""The cited figures, [[from, to, share], ...]: the share averaged over ages `from` to `to`, or
at one age where the two are equal."""

ADHD_DISPENSING: dict[str, Targets] = {
    "male": [(0, 7, 0.0073), (7, 13, 0.0726), (13, 19, 0.0572)],
    "female": [(0, 7, 0.00215), (7, 13, 0.0259), (13, 19, 0.0265)],
}
"""The share of children on a stimulant in 2021 at 0-6, 7-12 and 13-18 (Wood et al., Med J Aust
2023, Box 1 and 2). ADHD's onset is fitted to these, not to a prevalence (issue 63)."""

ADHD_POINTS = 60
"""Ages summed over in each of ADHD's bands: they are 6 or 7 years wide."""


def band_mean(value: Callable[[float], float], low: float, high: float, points: int = 10) -> float:
    """`value` at age `low`, or its mean over `points` evenly spaced ages from `low` to `high`."""
    if low == high:
        return value(low)
    return sum(value(low + (high - low) * (i + 0.5) / points) for i in range(points)) / points


def nnls(rows: Sequence[Sequence[float]], sweeps: int = 20000) -> list[float]:
    """The `x`, none below zero, for which every `row . x` is as near 1 as possible (least
    squares). Each unknown in turn is set to its best value with the others held, and to zero
    where that would be negative, until nothing moves: this always reaches the best answer."""
    count = len(rows[0])
    x = [0.0] * count
    squares = [sum(row[j] ** 2 for row in rows) for j in range(count)]
    lacking = [1.0] * len(rows)  # 1 - row . x, kept up to date
    for _ in range(sweeps):
        moved = 0.0
        for j in range(count):
            if not squares[j]:
                continue  # no figure sees this unknown
            pull = sum(row[j] * gap for row, gap in zip(rows, lacking, strict=True))
            step = max(0.0, x[j] + pull / squares[j]) - x[j]
            lacking = [gap - row[j] * step for row, gap in zip(rows, lacking, strict=True)]
            x[j] += step
            moved = max(moved, abs(step))
        if moved < 1e-12:
            break
    return x


def fit_onset(
    c: dict[str, Any],
    sex: str,
    ages: Sequence[float],
    measure: Measure,
    targets: Targets,
    points: int = 10,
) -> Curve:
    """The onset curve with points at `ages` (0 at the first) that best meets `targets`, for
    condition `c` (its `remission` and the rest are read by `measure`; its `onset` is not)."""

    def one_step(j: int) -> dict[str, Any]:
        # The condition with a curve of one whole step, from ages[j - 1] to ages[j].
        return dict(c, onset=[[age, 1.0 if i >= j else 0.0] for i, age in enumerate(ages)])

    steps = [one_step(j) for j in range(1, len(ages))]
    rows = [
        [band_mean(partial(measure, step, sex), low, high, points) / share for step in steps]
        for low, high, share in targets
    ]
    curve, total = [[float(ages[0]), 0.0]], 0.0
    for age, step in zip(ages[1:], nnls(rows), strict=True):
        total += step
        curve.append([float(age), total])
    return curve


def targets_of(c: dict[str, Any], sex: str) -> Targets:
    """A condition's cited `prevalence` for a sex: its own for each sex, or one for both."""
    prevalence = c["prevalence"]
    targets: Targets = prevalence[sex] if isinstance(prevalence, dict) else prevalence
    return targets


def is_unique(ages: Sequence[float], targets: Targets) -> bool:
    """Whether the figures can settle the curve: at least one figure for each step."""
    return len(targets) >= len(ages) - 1


def worst_miss(
    c: dict[str, Any], sex: str, measure: Measure, targets: Targets, points: int = 10
) -> float:
    """The largest relative miss of condition `c`'s curve against its figures."""
    return max(
        abs(band_mean(lambda age: measure(c, sex, age), low, high, points) / share - 1)
        for low, high, share in targets
    )


def main() -> None:
    """Print each curve of child_conditions.toml beside its fit at the same ages."""
    cfg = childdata.conditions()
    adhd = cfg["treatment"]["adhd"]

    def on_a_medicine(c: dict[str, Any], sex: str, years: float) -> float:
        return treated_at(c, adhd, sex, years)

    for key, c in cfg["conditions"].items():
        for sex in ("male", "female") if isinstance(c["onset"], dict) else ("male",):
            have = onset_curve(c, sex)
            ages = [age for age, _ in have]
            if key == "adhd":
                measure, targets, points = on_a_medicine, ADHD_DISPENSING[sex], ADHD_POINTS
            else:
                measure, targets, points = prevalence_at, targets_of(c, sex), 10
            got = fit_onset(c, sex, ages, measure, targets, points)
            fitted = dict(c, onset=got)
            print(key, sex if isinstance(c["onset"], dict) else "both sexes")
            if not is_unique(ages, targets):
                print(f"  {len(ages) - 1} steps for {len(targets)} figures: one fit of many")
            for name, curve, condition in (("file", have, c), ("fit", got, fitted)):
                shares = ", ".join(f"[{age:g}, {share:.4g}]" for age, share in curve)
                miss = worst_miss(condition, sex, measure, targets, points)
                print(f"  {name:4} worst miss {miss:6.1%}  {shares}")


if __name__ == "__main__":
    main()
