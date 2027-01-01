"""Which results of a new atrial fibrillation are repeated (cohort/repeats.py, issue 20). Ruled
2027-01-01: only clear abnormalities, and not what known kidney disease explains."""

from __future__ import annotations

import pytest

from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.model import Result
from synthetichealthdata.cohort.panels import PANELS
from synthetichealthdata.cohort.repeats import KIDNEY, sorted_out, variation


def _result(key: str, value: float, sex: str = "male", age: int = 70) -> Result:
    a = ANALYTES[key]
    return Result(key, value, a.unit, *a.interval(sex, age), a.flag(value, sex, age))


def _place(r: Result, kidney_disease: bool = False) -> str:
    """ "repeat", "minor" or "known": where the rule puts one result."""
    repeat, minor, known = sorted_out([r], kidney_disease)
    assert len(repeat) + len(minor) + len(known) == 1
    return "repeat" if repeat else "minor" if minor else "known"


@pytest.mark.parametrize(
    ("key", "minor", "repeated"),
    [  # the limits shown to the maintainer, for a man of 70
        ("alt", 46, 47),
        ("ast", 40, 41),
        ("ggt", 57, 58),
        ("alp", 119, 120),
        ("bilirubin", 26, 27),
        ("albumin", 34, 33),
        ("tsh", 5.24, 5.25),
        ("tsh", 0.28, 0.27),
        ("ft4", 9.3, 9.2),
        ("haemoglobin", 125, 124),
        ("lymphocytes", 0.9, 0.8),
        ("sodium", 134, 133),
        ("sodium", 146, 147),
        ("potassium", 5.5, 5.6),
        ("aptt", 39, 40),
        ("fibrinogen", 1.5, 1.4),
        ("fibrinogen", 5.2, 5.3),
    ],
)
def test_only_a_clear_abnormality_is_repeated(key: str, minor: float, repeated: float) -> None:
    assert _place(_result(key, minor)) == "minor"
    assert _place(_result(key, repeated)) == "repeat"


def test_a_result_inside_its_interval_is_nowhere() -> None:
    assert sorted_out([_result("alt", 30), _result("egfr", 75)], False) == ([], [], [])


@pytest.mark.parametrize(
    ("key", "value"), [("aptt", 15), ("pt", 5), ("inr", 0.5), ("creatinine", 30), ("urea", 1.0)]
)
def test_a_low_value_that_asks_for_nothing_is_never_repeated(key: str, value: float) -> None:
    assert _result(key, value).flag != "N"
    assert _place(_result(key, value)) == "minor"


def test_known_kidney_disease_explains_the_kidneys_and_nothing_else() -> None:
    for key, value in (("creatinine", 300), ("urea", 30.0), ("egfr", 17)):
        assert _place(_result(key, value), kidney_disease=True) == "known"
    assert _place(_result("potassium", 5.6), kidney_disease=True) == "repeat"
    assert _place(_result("sodium", 134), kidney_disease=True) == "minor"


def test_an_egfr_below_60_without_kidney_disease_is_repeated_however_near() -> None:
    assert _place(_result("egfr", 59)) == "repeat"


def test_every_test_a_gp_asks_for_has_its_variation() -> None:
    asked = {key for panel in ("FBC", "EUC", "TFT", "LFT", "COAG") for key in PANELS[panel][2]}
    assert set(variation()) == asked - {"egfr"} and set(KIDNEY) <= asked
