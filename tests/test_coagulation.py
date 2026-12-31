"""The coagulation profile: PT, INR, APTT and fibrinogen (cohort/coagulation.py)."""

from __future__ import annotations

import random
import statistics
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import coagulation
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.hl7_codes import LOINC
from synthetichealthdata.cohort.model import PatientRecord, Result
from synthetichealthdata.cohort.panels import PANELS
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters, stream

SPEC = CohortSpec(seed=4, patients=400, child_share=0.0)
START = date(2026, 1, 5)

Drawn = tuple[PatientRecord, Baseline]


@pytest.fixture(scope="module")
def patients() -> list[Drawn]:
    return [draw_patient(SPEC, i) for i in range(SPEC.patients)]


@pytest.fixture(scope="module")
def patient(patients: list[Drawn]) -> Drawn:
    return patients[0]


def _profile(record: PatientRecord, usual: Baseline, n: int) -> tuple[Result, ...]:
    """The profile of one patient `n` days after START, from the streams of the cohort."""
    day = START + timedelta(days=n)
    history_start = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
    return coagulation.measured(
        record,
        usual,
        history_start,
        day,
        PANELS["COAG"][2],
        parameters()["effects"],
        stream(4, "advised check", record.person.id, day.isoformat(), "COAG"),
        None,
        stream(4, "coagulation", record.person.id),
    )


def _value(record: PatientRecord, usual: Baseline, n: int, key: str) -> float:
    return next(r.value for r in _profile(record, usual, n) if r.analyte == key)


def test_the_profile_is_four_tests_in_the_haematology_section() -> None:
    assert PANELS["COAG"] == ("Coagulation profile", "HM", ("pt", "inr", "aptt", "fibrinogen"))
    assert ANALYTES["pt"].interval("female", 70) == (9, 13)
    assert ANALYTES["aptt"].interval("male", 70) == (25, 38)
    assert ANALYTES["fibrinogen"].interval("male", 70) == (1.7, 4.5)
    assert all(key in LOINC for key in PANELS["COAG"][2])


def test_the_pt_follows_the_inr_as_printed(patient: Drawn) -> None:
    record, usual = patient
    for n in range(200):
        by = {r.analyte: r for r in _profile(record, usual, n)}
        assert by["pt"].value == round(by["inr"].value * 11)
        assert [r.analyte for r in _profile(record, usual, n)] == [
            "pt",
            "inr",
            "aptt",
            "fibrinogen",
        ]


def test_about_one_result_in_twenty_is_outside_its_interval(patients: list[Drawn]) -> None:
    for key in ("aptt", "fibrinogen"):
        flags = [
            r.flag
            for record, usual in patients
            for r in _profile(record, usual, 0)
            if r.analyte == key
        ]
        assert 0.90 <= flags.count("N") / len(flags) <= 0.99


def test_no_fibrinogen_is_below_1_without_a_cause(patient: Drawn) -> None:
    """Ruled 2026-12-30: "without a cause, a GP would not expect such low fibrinogen"."""

    class Lowest(random.Random):
        def gauss(self, mu: float = 0.0, sigma: float = 1.0) -> float:
            return mu - 5 * sigma

    record, usual = patient
    day, effects = START, parameters()["effects"]
    names, drawn = PANELS["COAG"][2], (Lowest(1), None, Lowest(1))
    found = coagulation.measured(record, usual, START, day, names, effects, *drawn)
    (low,) = [r for r in found if r.analyte == "fibrinogen"]
    assert (low.value, low.flag[0]) == (1.0, "L")


def test_a_patient_has_a_usual_value_of_their_own(patients: list[Drawn]) -> None:
    """Two profiles of one patient are nearer each other than those of two patients."""
    first = [_value(record, usual, 0, "aptt") for record, usual in patients]
    second = [_value(record, usual, 1, "aptt") for record, usual in patients]
    assert statistics.correlation(first, second) > 0.4
