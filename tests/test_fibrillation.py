"""The rules of atrial fibrillation found by the GP (cohort/fibrillation.py), on hand-made
records."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort.fibrillation import (
    anticoagulant,
    bleeding_score,
    chance,
    label_dose,
    pbs_met,
    reason,
    score,
)
from synthetichealthdata.cohort.model import (
    Clinician,
    ConditionEntry,
    MedicationEntry,
    PatientRecord,
    Person,
    Result,
)
from synthetichealthdata.cohort.spec import parameters

GP = Clinician("Lee", "Anna", "2345678A", "8003610000000001", "Synthetic Family Practice")
LONG_AGO = date(2000, 1, 1)


def _record(
    age: int, has: Sequence[str] = (), takes: Sequence[str] = (), onset: date = LONG_AGO
) -> PatientRecord:
    """An adult who is `age` in 2025, with the conditions `has` from `onset` and a medicine of
    each class in `takes`."""
    person = Person(
        id="SHD000001", family="Brown", given="Jack", sex="male",
        birth_date=date(2025 - age, 1, 1), ihi=None, medicare=None,
        street="1 High Street", suburb="Newtown", state="NSW", postcode="2042",
    )  # fmt: skip
    conditions = tuple(ConditionEntry(c, c, None, onset) for c in has)
    medicines = tuple(MedicationEntry(c, c, (c,), LONG_AGO) for c in takes)
    return PatientRecord(person, GP, "Synthetic Pathology NSW", conditions, medicines, None)


def _result(analyte: str, value: float, flag: str = "N") -> Result:
    return Result(analyte, value, "", None, None, flag)


CFG = parameters()["onset"]["atrial_fibrillation"]


def test_the_stroke_score_counts_what_is_on_record_that_day() -> None:
    day = date(2025, 3, 3)
    assert score(_record(age=60), day) == (0, ())
    assert score(_record(age=72, has=["hypertension"]), day) == (
        2,
        ("age 65 to 74", "hypertension"),
    )
    assert score(
        _record(age=88, has=["heart_failure", "type_2_diabetes", "ischaemic_heart_disease"]), day
    ) == (5, ("age 75 or over", "heart failure", "diabetes", "coronary disease"))
    later = _record(age=60, has=["hypertension"], onset=day + timedelta(days=1))
    assert score(later, day) == (0, ())  # not yet on record


def test_the_bleeding_score_counts_what_stays_after_what_can_be_corrected() -> None:
    day = date(2025, 3, 3)
    well = {
        "creatinine": _result("creatinine", 88),
        "haemoglobin": _result("haemoglobin", 139, flag="N"),
    }
    assert bleeding_score(_record(age=65), day, 150, well) == (0, ())
    assert bleeding_score(_record(age=66), day, 160, well) == (1, ("age over 65",))
    low = well | {"haemoglobin": _result("haemoglobin", 108, flag="L")}
    assert bleeding_score(_record(age=68), day, 161, low) == (
        3,
        ("age over 65", "systolic pressure over 160", "haemoglobin 108 g/L"),
    )
    high = well | {"creatinine": _result("creatinine", 200)}
    assert bleeding_score(_record(age=50), day, 120, high) == (
        1,
        ("creatinine 200 umol/L or more",),
    )
    assert bleeding_score(_record(age=50, has=["haemodialysis"]), day, 120, {}) == (
        1,
        ("dialysis",),
    )
    on_aspirin = _record(age=50, takes=["antiplatelet", "nsaid"])
    assert bleeding_score(on_aspirin, day, 120, well) == (0, ())  # both stop with the start


def test_the_chance_of_an_anticoagulant_is_the_ruled_one() -> None:
    assert chance(0, 0, 70, CFG) == 0.0
    assert chance(1, 1, 70, CFG) == 0.2
    assert chance(2, 1, 70, CFG) == 0.85
    assert chance(4, 2, 84, CFG) == 0.85
    assert chance(3, 1, 85, CFG) == 0.63
    assert chance(1, 2, 70, CFG) == pytest.approx(0.117, abs=0.001)  # the odds times 0.53
    assert chance(2, 3, 70, CFG) == pytest.approx(0.750, abs=0.001)
    assert chance(2, 3, 86, CFG) == pytest.approx(0.474, abs=0.001)
    assert chance(0, 1, 70, CFG) == 0.0


def test_the_reason_where_none_starts_is_the_first_that_applies() -> None:
    assert reason(0, 1, 90) == "score 0"
    assert reason(1, 2, 90) == "bleeding"
    assert reason(3, 1, 85) == "fall"
    assert reason(1, 1, 70) == "score 1"
    assert reason(2, 1, 84) == "prefers"


def test_the_dose_is_the_labels_for_the_age_and_the_kidneys() -> None:
    assert label_dose("apixaban", 70, 90, 74) == "5 mg"
    assert label_dose("apixaban", 80, 133, 40) == "2.5 mg"
    assert label_dose("apixaban", 80, 132, 40) == "5 mg"
    assert label_dose("apixaban", 79, 150, 40) == "5 mg"
    assert label_dose("apixaban", 70, 250, 24) is None
    assert label_dose("rivaroxaban", 70, 90, 50) == "20 mg"
    assert label_dose("rivaroxaban", 70, 110, 49) == "15 mg"
    assert label_dose("rivaroxaban", 70, 150, 30) == "15 mg"
    assert label_dose("rivaroxaban", 70, 180, 29) is None
    assert label_dose("dabigatran", 74, 90, 51) == "150 mg"
    assert label_dose("dabigatran", 75, 90, 80) == "110 mg"
    assert label_dose("dabigatran", 60, 120, 50) == "110 mg"
    assert label_dose("dabigatran", 60, 200, 29) is None


def test_the_drug_is_one_the_kidneys_allow_then_and_at_the_end_and_warfarin_where_none_is() -> None:
    assert anticoagulant(0.0, 70, 90, 74, 70) == "apixaban"
    assert anticoagulant(0.999, 70, 90, 74, 70) == "dabigatran"
    # dabigatran is not allowed at the end of the history
    assert anticoagulant(0.999, 70, 110, 45, 28) == "rivaroxaban"
    assert anticoagulant(0.5, 70, 300, 12, 10) == "warfarin"
    drugs = Counter(anticoagulant((i + 0.5) / 1000, 70, 90, 74, 70) for i in range(1000))
    assert drugs["apixaban"] / 1000 == pytest.approx(0.63, abs=0.005)
    assert drugs["rivaroxaban"] / 1000 == pytest.approx(0.32, abs=0.005)
    assert "warfarin" not in drugs


def test_the_pbs_item_needs_one_of_the_restrictions_risk_factors() -> None:
    day = date(2025, 3, 3)
    assert not pbs_met(_record(age=70, has=["ischaemic_heart_disease"]), day)
    assert pbs_met(_record(age=75), day)
    assert pbs_met(_record(age=50, has=["hypertension"]), day)
