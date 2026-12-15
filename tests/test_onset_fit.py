"""The fit of a derived onset curve (cohort/onset_fit.py): it finds a curve it is given the
figures of, and it gives the curves child_conditions.toml holds (issue 59)."""

from __future__ import annotations

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.child_conditions import onset_curve, prevalence_at, treated_at
from synthetichealthdata.cohort.onset_fit import (
    ADHD_DISPENSING,
    ADHD_POINTS,
    band_mean,
    fit_onset,
    is_unique,
    nnls,
    targets_of,
)

CFG = childdata.conditions()


def test_band_mean_is_the_value_at_one_age_or_the_mean_over_a_band() -> None:
    assert band_mean(lambda age: age * 2, 3, 3) == 6
    assert band_mean(lambda age: age * 2, 0, 10) == pytest.approx(10)


def test_nnls_solves_a_system_and_holds_a_share_at_zero() -> None:
    # 2x = 1 and 4y = 1: an exact answer.
    assert nnls([[2.0, 0.0], [0.0, 4.0]]) == pytest.approx([0.5, 0.25])
    # x + y = 1 and x + 2y = 3 has y = 2, x = -1: x is held at 0, and y = 15/13 fits best.
    x, y = nnls([[1.0, 1.0], [1 / 3, 2 / 3]])
    assert x == 0 and y == pytest.approx(15 / 13)


def test_the_fit_finds_a_curve_from_its_own_figures() -> None:
    """A curve's prevalence at three ages, given back to the fit with its ages, gives the curve."""
    c = {"onset": [[1, 0.0], [3, 0.04], [6, 0.04], [10, 0.1]], "remission": [[0, 0.0], [5, 0.4]]}
    targets = [(age, age, prevalence_at(c, "male", age)) for age in (3, 6, 10)]
    got = fit_onset(c, "male", [1, 3, 6, 10], prevalence_at, targets)
    assert [age for age, _ in got] == [1, 3, 6, 10]
    assert [share for _, share in got] == pytest.approx([0.0, 0.04, 0.04, 0.1], abs=1e-4)


def test_a_fit_is_unique_only_with_a_figure_for_each_step() -> None:
    assert is_unique([1, 3, 6], [(0, 5, 0.1), (5, 10, 0.2)])
    assert not is_unique([1, 3, 6, 10], [(0, 5, 0.1), (5, 10, 0.2)])


SEXES = ("male", "female")
# Every curve the cited figures settle. Eczema's has five steps for three figures, so its shape
# between them is a judgement no fit can give back; ADHD's is fitted to dispensing (below).
SETTLED = [
    (key, sex)
    for key, c in CFG["conditions"].items()
    for sex in (SEXES if isinstance(c["onset"], dict) else SEXES[:1])  # one curve for both: once
    if key != "adhd" and is_unique([age for age, _ in onset_curve(c, sex)], targets_of(c, sex))
]


def test_only_eczema_and_adhd_are_not_settled_by_their_figures() -> None:
    settled = {key for key, _ in SETTLED}
    assert {key for key in CFG["conditions"] if key not in settled} == {"eczema", "adhd"}


@pytest.mark.parametrize(("key", "sex"), SETTLED)
def test_the_curves_in_the_file_are_the_fits(key: str, sex: str) -> None:
    """Issue 59: a curve marked "derived" can be made again. At the ages the file gives, the fit
    to the cited prevalence is the file's curve, within 2% of each share (the file's are rounded,
    and two were made with a coarser sum)."""
    c = CFG["conditions"][key]
    have = onset_curve(c, sex)
    got = fit_onset(c, sex, [age for age, _ in have], prevalence_at, targets_of(c, sex))
    for (age, share), (_, fitted) in zip(have, got, strict=True):
        assert fitted == pytest.approx(share, rel=0.02, abs=1e-5), age


@pytest.mark.parametrize("sex", SEXES)
def test_adhd_fitted_to_dispensing_meets_it(sex: str) -> None:
    """ADHD's onset is fitted to the share on a stimulant by age (issue 63), three figures for
    eight or eleven yearly steps: the fit is one of many, and the file's is a smoothed one. The
    fit meets the figures, and so does the file's curve (test_child_mental_health.py)."""
    c, t = CFG["conditions"]["adhd"], CFG["treatment"]["adhd"]

    def on_a_medicine(cc: dict, s: str, age: float) -> float:  # type: ignore[type-arg]
        return treated_at(cc, t, s, age)

    ages = [age for age, _ in onset_curve(c, sex)]
    got = fit_onset(c, sex, ages, on_a_medicine, ADHD_DISPENSING[sex], ADHD_POINTS)
    fitted = dict(c, onset=got)
    for low, high, rate in ADHD_DISPENSING[sex]:
        mean = band_mean(lambda age: on_a_medicine(fitted, sex, age), low, high, ADHD_POINTS)
        assert mean == pytest.approx(rate, rel=0.02), (low, high)
