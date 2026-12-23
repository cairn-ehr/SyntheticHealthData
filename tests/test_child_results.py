"""A child's laboratory values, drawn from the reference interval of their age (children's
pull request 3; docs/superpowers/specs/2026-12-06-paediatric-reports-design.md)."""

from __future__ import annotations

import math
import random
import statistics
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort.analytes import ANALYTES, DAY, MONTH, WEEK
from synthetichealthdata.cohort.child_results import (
    OTHER_CELLS,
    blood_count,
    from_quartiles,
    healthy,
    panel,
    result,
    years_old,
)
from synthetichealthdata.cohort.panels import PANELS

N = 4000


def _tolerance(p: float, n: int = N) -> float:
    """Four standard errors of a share `p` counted in `n` draws."""
    return 4 * math.sqrt(p * (1 - p) / n)


def test_years_old_is_a_fraction_for_an_infant() -> None:
    assert years_old(date(2025, 1, 1), date(2025, 7, 2)) == pytest.approx(0.5, abs=0.002)
    assert years_old(date(2015, 3, 1), date(2025, 3, 1)) == pytest.approx(10, abs=0.01)


def test_an_age_reaches_a_band_on_its_calendar_day() -> None:
    """A laboratory counts an age by the calendar: a band that begins at 6 years begins on the
    sixth birthday, one at 8 months on that day of the month, one at 28 days on the 28th day,
    and none begins a day early."""
    for birth, day, band in (
        (date(2020, 6, 1), date(2026, 6, 1), 6),
        (date(2025, 2, 1), date(2026, 2, 1), 1),
        (date(2024, 3, 15), date(2026, 3, 15), 2),
        (date(2025, 1, 1), date(2025, 9, 1), 8 * MONTH),
        (date(2025, 3, 1), date(2025, 11, 1), 8 * MONTH),  # 245 days: more than 8/12 of a year
        (date(2025, 2, 1), date(2026, 3, 1), 13 * MONTH),
        (date(2025, 3, 1), date(2025, 3, 6), 5 * DAY),
        (date(2025, 2, 1), date(2025, 3, 1), 28 * DAY),
        (date(2025, 2, 1), date(2025, 3, 3), 30 * DAY),
        (date(2025, 3, 1), date(2025, 8, 30), 26 * WEEK),
    ):
        assert years_old(birth, day) >= band, (birth, day, band)
        assert years_old(birth, day - timedelta(days=1)) < band, (birth, day, band)


def test_from_eight_months_every_band_begins_on_a_whole_month() -> None:
    """`years_old` counts days until 8 months and whole months from then: so no interval or
    alert limit may change at a number of days or weeks from 8 months on."""
    for analyte in ANALYTES.values():
        for limit, *_ in (*analyte.by_age, *analyte.critical_by_age):
            if limit > 26 * WEEK:
                assert limit * 12 == pytest.approx(round(limit * 12), abs=1e-6), analyte.key


@pytest.mark.parametrize("key", ["haemoglobin", "neutrophils", "lymphocytes", "platelets"])
@pytest.mark.parametrize("age", [0.5, 5.0, 15.0])
def test_one_healthy_value_in_twenty_falls_outside_the_interval(key: str, age: float) -> None:
    rng = random.Random(f"{key} {age}")
    low, high = ANALYTES[key].interval("male", age)
    assert low is not None and high is not None
    values = [healthy(rng, key, "male", age) for _ in range(N)]
    outside = sum(v < low or v > high for v in values) / N
    assert abs(outside - 0.05) < _tolerance(0.05)
    assert sum(v < low for v in values) / N == pytest.approx(0.025, abs=_tolerance(0.025))


def test_a_result_is_rounded_and_carries_the_interval_and_flag_of_its_age() -> None:
    infant = result("haemoglobin", 101.4, "female", 0.5)
    assert (infant.value, infant.reference_low, infant.reference_high) == (101.0, 95, 135)
    assert infant.flag == "N" and infant.unit == "g/L"
    # The same value is low for a girl of 9 and critical for nobody.
    assert result("haemoglobin", 101.4, "female", 9).flag == "L"
    assert result("neutrophils", 0.94, "male", 0.5).flag == "LL"  # 1.0 or less under 8 months
    assert result("neutrophils", 0.94, "male", 3).flag == "L"


def test_the_white_cell_count_agrees_with_its_differential() -> None:
    rng = random.Random(4)
    for age in (0.3, 2, 7, 16):
        for _ in range(200):
            fbc = blood_count(rng, "female", age)
            assert fbc.code == "FBC" and fbc.section == "HM"
            assert tuple(r.analyte for r in fbc.results) == PANELS["FBC"][2]
            by = {r.analyte: r.value for r in fbc.results}
            parts = by["neutrophils"] + by["lymphocytes"]
            assert by["white_cell_count"] == pytest.approx(parts / OTHER_CELLS, abs=0.15)
            assert parts <= by["white_cell_count"]
            for r in fbc.results:
                assert (r.reference_low, r.reference_high) == ANALYTES[r.analyte].interval(
                    "female", age
                )


def test_an_illness_gives_the_neutrophils_and_the_count_follows() -> None:
    fbc = blood_count(random.Random(1), "male", 4, neutrophils=14.2)
    by = {r.analyte: r for r in fbc.results}
    assert by["neutrophils"].value == 14.2 and by["neutrophils"].flag == "H"
    assert by["white_cell_count"].value > 14.2 / OTHER_CELLS


def test_the_same_draws_are_taken_whether_or_not_neutrophils_are_given() -> None:
    a, b = random.Random(9), random.Random(9)
    blood_count(a, "male", 4)
    blood_count(b, "male", 4, neutrophils=9.0)
    assert a.random() == b.random()


def test_quartile_draws_have_the_median_and_quartiles_asked_for() -> None:
    rng = random.Random(2)
    values = sorted(from_quartiles(rng, 20, 8, 45) for _ in range(N))
    q1, median, q3 = statistics.quantiles(values, n=4)
    # A log-normal through the median with the spread of the quartiles: 8 and 45 are not
    # symmetric about 20 on the log scale, so each quartile is met to within a fifth.
    assert median == pytest.approx(20, rel=0.08)
    assert q1 == pytest.approx(8, rel=0.2) and q3 == pytest.approx(45, rel=0.2)
    assert q3 / q1 == pytest.approx(45 / 8, rel=0.12)


def test_a_panel_takes_its_title_and_section_from_the_laboratorys_list() -> None:
    crp = panel("CRP", (result("crp", 23.44, "male", 2),))
    assert (crp.code, crp.title, crp.section, crp.specimen) == (
        "CRP",
        "C-reactive protein",
        "CH",
        "Blood",
    )
    assert crp.results[0].value == 23.4 and crp.results[0].flag == "H"
