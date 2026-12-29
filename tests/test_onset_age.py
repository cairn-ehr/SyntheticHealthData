"""The age at onset from yearly rates (`cohort/onset_age.py`)."""

import math
from collections import Counter

import pytest

from synthetichealthdata.cohort.onset_age import rate, share, weights, years_ago
from synthetichealthdata.cohort.spec import parameters

TABLE = parameters()["onset"]["atrial_fibrillation"]
FLAT = {"ages": [18], "male": [10.0], "female": [10.0]}  # 10 per 1,000 a year at every age
W = [4.0, 3.0, 2.0, 1.0]


def test_a_rate_is_the_figure_of_its_age_band_for_one_person() -> None:
    assert rate(TABLE, "male", 18) == pytest.approx(0.00014)
    assert rate(TABLE, "male", 70) == pytest.approx(0.0116)
    assert rate(TABLE, "female", 84) == pytest.approx(0.0185)
    assert rate(TABLE, "female", 85) == pytest.approx(0.0274)


def test_without_deaths_an_earlier_year_weighs_more_by_those_still_at_risk() -> None:
    w = weights(FLAT, 0.0, "male", 60, 25)
    assert len(w) == 25
    assert w[1] / w[0] == pytest.approx(math.exp(0.010))


def test_deaths_move_the_onset_towards_today() -> None:
    w = weights(FLAT, 0.07, "male", 60, 25)
    assert w[1] / w[0] == pytest.approx(math.exp(0.010 - 0.07))


def test_no_year_of_life_before_18_has_a_weight() -> None:
    w = weights(FLAT, 0.07, "male", 20, 5)
    assert [x > 0 for x in w] == [True, True, True, False, False]


def test_a_share_counts_a_part_of_a_year_in_proportion() -> None:
    assert share(W, 0, 4) == pytest.approx(1.0)
    assert share(W, 0, 2.5) == pytest.approx(0.8)
    assert share(W, 3, 4) == pytest.approx(0.1)
    assert share(W, 2, 2) == 0.0


def test_a_quantile_is_counted_from_the_oldest_day_of_the_part() -> None:
    assert years_ago(W, 0, 4, 0.0) == pytest.approx(4.0)
    assert years_ago(W, 0, 4, 1.0) == pytest.approx(0.0)
    assert years_ago(W, 0, 4, 0.1) == pytest.approx(3.0)
    assert years_ago(W, 1, 3, 0.4) == pytest.approx(2.0)
    for q in (0.05, 0.3, 0.77):
        t = years_ago(W, 0.5, 3.5, q)
        assert share(W, t, 3.5) / share(W, 0.5, 3.5) == pytest.approx(q)


def test_the_years_drawn_follow_the_weights_and_none_is_further_back_than_the_curve() -> None:
    w = weights(TABLE, 0.07, "male", 80, 25)
    n = 20000
    years = Counter(int(years_ago(w, 0, 25, (i + 0.5) / n)) for i in range(n))
    for k, weight in enumerate(w):
        assert years[k] / n == pytest.approx(weight / sum(w), abs=0.001)
    assert max(years) == 24
