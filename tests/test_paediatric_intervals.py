"""The reference intervals and alert limits of a child's age (children's pull request 3).

The bands are SA Pathology's (PUB-0816 v5, 30 July 2026) for the full blood count and urea, and
the Australasian harmonised paediatric intervals (Tate et al. 2014, Table 2) for sodium,
potassium (the serum set) and creatinine: the maintainer's choice of 2026-12-06. Each band is
tested on its first day and just before it.
"""

from __future__ import annotations

import pytest

from synthetichealthdata.cohort.analytes import ADULT, ANALYTES, DAY, MONTH, WEEK

JUST = DAY / 10
"""A little less than a day, in years: the age just before a band begins."""

# (analyte, the age a band begins at in years, female interval, male interval)
BANDS = [
    ("haemoglobin", 0, (145, 225), (145, 225)),
    ("haemoglobin", 5 * DAY, (135, 215), (135, 215)),
    ("haemoglobin", 9 * DAY, (125, 205), (125, 205)),
    ("haemoglobin", 16 * DAY, (100, 180), (100, 180)),
    ("haemoglobin", 9 * WEEK, (90, 140), (90, 140)),
    ("haemoglobin", 15 * WEEK, (95, 135), (95, 135)),
    ("haemoglobin", 8 * MONTH, (105, 135), (105, 135)),
    ("haemoglobin", 4, (115, 135), (115, 135)),
    ("haemoglobin", 8, (115, 155), (115, 155)),
    ("haemoglobin", 15, (115, 155), (135, 175)),
    ("haemoglobin", 18, (115, 165), (130, 180)),
    ("white_cell_count", 0, (9.0, 34.0), (9.0, 34.0)),
    ("white_cell_count", 3 * DAY, (5.0, 21.0), (5.0, 21.0)),
    ("white_cell_count", 9 * DAY, (5.0, 20.0), (5.0, 20.0)),
    ("white_cell_count", 16 * DAY, (5.0, 19.5), (5.0, 19.5)),
    ("white_cell_count", 28 * DAY, (6.0, 17.5), (6.0, 17.5)),
    ("white_cell_count", 13 * MONTH, (6.0, 17.0), (6.0, 17.0)),
    ("white_cell_count", 4, (5.5, 15.5), (5.5, 15.5)),
    ("white_cell_count", 6, (4.5, 13.0), (4.5, 13.0)),
    ("white_cell_count", 13, (4.0, 11.0), (4.0, 11.0)),
    ("neutrophils", 0, (5.0, 21.0), (5.0, 21.0)),
    ("neutrophils", 3 * DAY, (1.5, 10.0), (1.5, 10.0)),
    ("neutrophils", 9 * DAY, (1.0, 9.5), (1.0, 9.5)),
    ("neutrophils", 16 * DAY, (1.0, 9.0), (1.0, 9.0)),
    ("neutrophils", 28 * DAY, (1.8, 8.5), (1.8, 8.5)),
    ("neutrophils", 8 * MONTH, (1.5, 8.5), (1.5, 8.5)),
    ("neutrophils", 6, (2.0, 8.0), (2.0, 8.0)),
    ("neutrophils", 13, (1.8, 7.5), (1.8, 7.5)),
    ("neutrophils", 18, (2.0, 7.5), (2.0, 7.5)),
    ("lymphocytes", 0, (2.0, 11.0), (2.0, 11.0)),
    ("lymphocytes", 3 * DAY, (2.0, 17.0), (2.0, 17.0)),
    ("lymphocytes", 16 * DAY, (2.5, 16.5), (2.5, 16.5)),
    ("lymphocytes", 28 * DAY, (4.0, 13.5), (4.0, 13.5)),
    ("lymphocytes", 8 * MONTH, (4.0, 10.5), (4.0, 10.5)),
    ("lymphocytes", 13 * MONTH, (3.0, 9.5), (3.0, 9.5)),
    ("lymphocytes", 4, (2.0, 8.0), (2.0, 8.0)),
    ("lymphocytes", 6, (1.5, 5.0), (1.5, 5.0)),
    ("lymphocytes", 13, (1.1, 3.5), (1.1, 3.5)),
    ("lymphocytes", 18, (1.0, 4.0), (1.0, 4.0)),
    ("platelets", 0, (150, 550), (150, 550)),
    ("platelets", 4, (150, 500), (150, 500)),
    ("platelets", 15, (150, 450), (150, 450)),
    ("platelets", 18, (150, 400), (150, 400)),
    ("sodium", 0, (132, 147), (132, 147)),
    ("sodium", WEEK, (133, 144), (133, 144)),
    ("sodium", 18, (135, 145), (135, 145)),
    ("potassium", 0, (3.8, 6.5), (3.8, 6.5)),
    ("potassium", WEEK, (4.2, 6.7), (4.2, 6.7)),
    ("potassium", 26 * WEEK, (3.9, 5.6), (3.9, 5.6)),
    ("potassium", 2, (3.6, 5.3), (3.6, 5.3)),
    ("potassium", 18, (3.5, 5.2), (3.5, 5.2)),
    ("urea", 0, (1.0, 6.0), (1.0, 6.0)),
    ("urea", 30 * DAY, (0.7, 5.0), (0.7, 5.0)),
    ("urea", 1, (1.1, 5.7), (1.1, 5.7)),
    ("urea", 10, (1.8, 7.1), (1.8, 7.1)),
    ("urea", 18, (3.0, 7.0), (3.5, 8.0)),
    ("urea", 50, (3.5, 8.0), (4.0, 9.0)),
    ("urea", 70, (4.0, 9.0), (4.5, 10.0)),
    ("creatinine", 0, (22, 93), (22, 93)),
    ("creatinine", WEEK, (17, 50), (17, 50)),
    ("creatinine", 4 * WEEK, (11, 36), (11, 36)),
    ("creatinine", 2, (20, 44), (20, 44)),
    ("creatinine", 6, (27, 58), (27, 58)),
    ("creatinine", 12, (35, 74), (35, 83)),
    ("creatinine", 15, (38, 82), (50, 100)),
    ("creatinine", 19, (45, 90), (60, 110)),
]


@pytest.mark.parametrize("n", range(len(BANDS)))
def test_each_band_begins_on_its_day_and_not_before(n: int) -> None:
    key, start, female, male = BANDS[n]
    a = ANALYTES[key]
    assert a.interval("female", start) == female and a.interval("male", start) == male
    if start > 0:
        before = BANDS[n - 1]
        assert before[0] == key, "the bands of an analyte are listed youngest first"
        assert a.interval("female", start - JUST) == before[2]
        assert a.interval("male", start - JUST) == before[3]


def test_the_table_names_every_band_there_is() -> None:
    for key in {b[0] for b in BANDS}:
        assert len(ANALYTES[key].by_age) + 1 == sum(b[0] == key for b in BANDS), key


def test_without_an_age_the_interval_is_an_adults() -> None:
    assert ADULT == 19
    assert ANALYTES["creatinine"].interval("male") == (60, 110)
    assert ANALYTES["haemoglobin"].interval("female") == (115, 165)
    assert ANALYTES["urea"].interval("male") == (3.5, 8.0)
    assert ANALYTES["psa"].interval("male") == (None, 2.5)


def test_hba1c_has_no_interval_under_18_and_crp_one_for_every_age() -> None:
    for key, adult in (("hba1c_ifcc", (20, 41)), ("hba1c_ngsp", (4.0, 5.9))):
        assert ANALYTES[key].interval("female", 17.9) == (None, None)
        assert ANALYTES[key].flag(90, "female", 12) == "N"
        assert ANALYTES[key].interval("male", 18) == adult
    assert (
        ANALYTES["crp"].interval("male", 0.5) == ANALYTES["crp"].interval("male", 40) == (None, 5)
    )


# (analyte, age in years, a value, the flag it must carry)
FLAGS = [
    # SA Pathology's haematology alert limits under 18; the adult's from 18, as before.
    ("haemoglobin", 3 * DAY, 140, "LL"),
    ("haemoglobin", 3 * DAY, 141, "L"),
    ("haemoglobin", 10 * DAY, 120, "LL"),
    ("haemoglobin", 20 * DAY, 90, "LL"),
    ("haemoglobin", 10 * WEEK, 190, "HH"),
    ("haemoglobin", 7 * MONTH, 91, "L"),
    ("haemoglobin", 7 * MONTH, 90, "LL"),
    ("haemoglobin", 8 * MONTH, 81, "L"),
    ("haemoglobin", 8 * MONTH, 80, "LL"),
    ("haemoglobin", 10, 200, "HH"),
    ("haemoglobin", 17, 75, "LL"),
    ("haemoglobin", 18, 75, "L"),
    ("haemoglobin", 18, 70, "LL"),
    ("white_cell_count", 1, 25.0, "HH"),
    ("white_cell_count", 13 * MONTH, 25.0, "H"),
    ("white_cell_count", 5, 50.0, "HH"),
    ("white_cell_count", 5, 1.0, "L"),  # SA Pathology gives no low alert for a child
    ("white_cell_count", 18, 1.0, "LL"),
    ("neutrophils", 7 * MONTH, 1.0, "LL"),
    ("neutrophils", 8 * MONTH, 1.0, "L"),
    ("neutrophils", 8 * MONTH, 0.5, "LL"),
    ("platelets", 2, 50, "LL"),
    ("platelets", 2, 800, "HH"),
    ("platelets", 4, 800, "H"),
    ("platelets", 4, 1000, "HH"),
    ("platelets", 17, 40, "LL"),
    ("platelets", 18, 40, "L"),
    ("platelets", 18, 20, "LL"),
    # An infant's normal lymphocyte count is above the adult's alert limit of 10.
    ("lymphocytes", 0.5, 11.0, "N"),
    ("lymphocytes", 0.5, 14.0, "H"),
    ("lymphocytes", 30, 10.0, "HH"),
    # RCPA-AACB draft, 28 August 2025: under 6 months, below 3.0 or above the upper limit.
    ("potassium", 3 * DAY, 6.6, "HH"),
    ("potassium", 3 * DAY, 6.5, "N"),
    ("potassium", 10 * WEEK, 6.8, "HH"),
    ("potassium", 10 * WEEK, 6.3, "N"),
    ("potassium", 10 * WEEK, 2.9, "LL"),
    ("potassium", 26 * WEEK, 2.9, "L"),
    ("potassium", 26 * WEEK, 6.3, "HH"),
    ("potassium", 26 * WEEK, 2.7, "LL"),
    ("sodium", 2, 119, "LL"),
    ("sodium", 2, 156, "HH"),
]


@pytest.mark.parametrize("key,age,value,flag", FLAGS)
def test_alert_limits_are_those_of_the_age(key: str, age: float, value: float, flag: str) -> None:
    assert ANALYTES[key].flag(value, "female", age) == flag
