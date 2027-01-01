"""The rules of atrial fibrillation found by the GP (cohort/fibrillation.py), on hand-made
records."""

from __future__ import annotations

import random
from collections import Counter
from collections.abc import Sequence
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort.fibrillation import (
    CONCEPT,
    Course,
    Onset,
    anticoagulant,
    anticoagulated,
    applied,
    bleeding_score,
    chance,
    label_dose,
    pbs_met,
    rate_control,
    reason,
    score,
)
from synthetichealthdata.cohort.medicines import _entry, at_strength
from synthetichealthdata.cohort.model import (
    Clinician,
    ConditionEntry,
    MedicationEntry,
    PatientRecord,
    Person,
    Result,
)
from synthetichealthdata.cohort.spec import parameters
from tests.test_kidney_onset import _lowest

GP = Clinician("Lee", "Anna", "2345678A", "8003610000000001", "Synthetic Family Practice")
LONG_AGO = date(2000, 1, 1)
DAY = date(2025, 3, 3)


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


def _onset(due: date) -> Onset:
    """The draws of an event found by the pulse alone, all in the middle."""
    return Onset(due, None, 80, 0.5, 0.5, (0.5, 0.5, 0.5, 0.5), 0.5)


CFG = parameters()["onset"]["atrial_fibrillation"]


def test_the_stroke_score_counts_what_is_on_record_that_day() -> None:
    day = date(2025, 3, 3)
    assert score(_record(age=60), day) == (0, ())
    assert score(_record(age=64), day) == (0, ())
    assert score(_record(age=65), day) == (1, ("age 65 to 74",))
    assert score(_record(age=74), day) == (1, ("age 65 to 74",))
    assert score(_record(age=75), day) == (2, ("age 75 or over",))
    assert score(_record(age=72, has=["hypertension"]), day) == (
        2,
        ("age 65 to 74", "hypertension"),
    )
    assert score(
        _record(age=88, has=["heart_failure", "type_2_diabetes", "ischaemic_heart_disease"]), day
    ) == (5, ("age 75 or over", "heart failure", "diabetes", "coronary disease"))
    assert score(_record(age=60, has=["type_1_diabetes"]), day) == (1, ("diabetes",))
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


def test_the_drug_is_one_the_kidneys_allow_that_day_and_warfarin_where_none_is() -> None:
    assert anticoagulant(0.0, 70, 90, 74) == "apixaban"
    assert anticoagulant(0.999, 70, 90, 74) == "dabigatran"
    # The guideline quoted in the ruling of 2026-12-30: from 25 to 29 apixaban is an option; at
    # 15 to 24 only rivaroxaban, with a specialist's review, so the GP's is warfarin.
    assert {anticoagulant(u / 10, 70, 200, 27) for u in range(10)} == {"apixaban"}
    assert {anticoagulant(u / 10, 70, 250, 20) for u in range(10)} == {"warfarin"}
    assert anticoagulant(0.5, 70, 300, 12) == "warfarin"
    drugs = Counter(anticoagulant((i + 0.5) / 1000, 70, 90, 74) for i in range(1000))
    assert drugs["apixaban"] / 1000 == pytest.approx(0.63, abs=0.005)
    assert drugs["rivaroxaban"] / 1000 == pytest.approx(0.32, abs=0.005)
    assert "warfarin" not in drugs


def test_the_pbs_item_needs_one_of_the_restrictions_risk_factors() -> None:
    day = date(2025, 3, 3)
    assert not pbs_met(_record(age=70, has=["ischaemic_heart_disease"]), day)
    assert pbs_met(_record(age=75), day)
    for concept in ("hypertension", "type_1_diabetes", "type_2_diabetes", "heart_failure"):
        assert pbs_met(_record(age=50, has=[concept]), day), concept


def test_a_rate_under_90_is_left_alone() -> None:
    assert rate_control(_record(age=70), DAY, 89, random.Random(1), 70.0) == []


def test_metoprolol_starts_as_half_a_50_mg_tablet_twice_a_day() -> None:
    (m,) = rate_control(_record(age=70), DAY, 90, random.Random(1), 70.0)
    assert (m.drug, m.pbs_code, m.directions) == (
        "metoprolol tartrate",
        "1324Q",
        "half a tablet twice daily",
    )
    assert (m.strength, m.started) == ("50 mg", DAY)


def test_with_asthma_it_is_diltiazem_and_never_a_beta_blocker() -> None:
    (m,) = rate_control(_record(age=70, has=["asthma"]), DAY, 104, random.Random(1), 70.0)
    assert (m.drug, m.strength, m.directions) == ("diltiazem", "CR 180 mg", "daily")
    # The controlled release 180 mg item (care note 3.2; the calibration has it).
    assert m.pbs_code == "1312C"


def test_one_who_takes_a_beta_blocker_or_has_asthma_and_heart_failure_gets_digoxin() -> None:
    for record in (
        _record(age=70, takes=["beta_blocker"]),
        _record(age=70, has=["asthma", "heart_failure"]),
    ):
        (m,) = rate_control(record, DAY, 100, random.Random(1), 70.0)
        assert (m.drug, m.pbs_code, m.directions) == (
            "digoxin",
            "2605D",
            "daily",
        )  # 62.5 micrograms
    assert rate_control(_record(age=70, takes=["digoxin"]), DAY, 100, random.Random(1), 70.0) == []


def test_heart_failure_without_a_beta_blocker_gets_one_for_it_at_its_lowest_strength() -> None:
    allowed = parameters()["prescribing"]["indicated"]["heart_failure"]["beta_blocker"]
    for seed in range(40):
        (m,) = rate_control(
            _record(age=70, has=["heart_failure"]), DAY, 100, random.Random(seed), 70.0
        )
        assert m.drug in allowed
        assert m.strength == _lowest(m.drug)  # as test_kidney_onset finds the lowest strength


def test_heart_failure_gets_its_beta_blocker_whatever_the_kidneys_come_to() -> None:
    """The kidney function at the end of the history is extrapolated, and below 0 for some: a drug
    without a limit is not ruled out by it."""
    record = _record(age=70, has=["heart_failure"])
    for egfr in (0.0, -0.5, -10.0):
        assert rate_control(record, DAY, 100, random.Random(1), egfr) == rate_control(
            record, DAY, 100, random.Random(1), 70.0
        )


def test_rate_control_takes_one_draw_whatever_the_patient() -> None:
    cases = [
        (_record(age=70), 89),
        (_record(age=70, takes=["digoxin"]), 100),
        (_record(age=70, takes=["beta_blocker"]), 100),
        (_record(age=70, has=["asthma"]), 100),
        (_record(age=70, has=["asthma", "heart_failure"]), 100),
        (_record(age=70, has=["heart_failure"]), 100),
        (_record(age=70), 100),
    ]
    after = []
    for record, rate in cases:
        rng = random.Random(7)
        rate_control(record, DAY, rate, rng, 70.0)
        after.append(rng.random())
    expected = random.Random(7)
    expected.random()
    assert set(after) == {expected.random()}


def test_the_anticoagulant_has_its_item_only_where_the_restriction_is_met() -> None:
    covered = anticoagulated(_record(age=76), DAY, "apixaban", "5 mg", 0.5)
    assert (covered.strength, covered.directions, covered.pbs_code) == (
        "5 mg",
        "twice daily",
        "2735Y",
    )
    private = anticoagulated(
        _record(age=70, has=["ischaemic_heart_disease"]), DAY, "apixaban", "5 mg", 0.5
    )
    assert private.pbs_code is None and private.strength == "5 mg"
    assert anticoagulated(_record(age=60), DAY, "warfarin", None, 0.5).pbs_code is not None


def test_applied_puts_the_course_on_a_record_and_nothing_before_its_days() -> None:
    record = _record(age=72, has=["hypertension"], takes=["antiplatelet", "nsaid"])
    entry = ConditionEntry(CONCEPT, "Atrial fibrillation", None, DAY)
    drug = anticoagulated(record, DAY + timedelta(days=6), "apixaban", "5 mg", 0.5)
    stops = (("antiplatelet", drug.started), ("nsaid", drug.started))
    course = Course(_onset(DAY), CFG, diagnosed=DAY, entry=entry, started=(drug,), stopped=stops)
    after = applied(record, course)
    # By drug: the row of a medicine that stops later has its stop and the reason already.
    assert [m.drug for m in after.taking(DAY)] == [m.drug for m in record.taking(DAY)]
    halted = [m for m in after.medications if m.drug_class in ("antiplatelet", "nsaid")]
    assert [m.reason_stopped for m in halted] == [CFG["reason_stopped"]] * 2
    assert {m.drug_class for m in after.taking(drug.started)} == {"anticoagulant"}
    assert any(c.concept == CONCEPT and c.onset == DAY for c in after.conditions)
    assert applied(record, Course(_onset(DAY), CFG)) == record
    # An NSAID that the record would start after the anticoagulant is never prescribed.
    never = MedicationEntry("celecoxib", "nsaid", ("nsaid",), drug.started + timedelta(days=90))
    with_later = replace(record, medications=(*record.medications, never))
    assert applied(with_later, course).medications == after.medications


@pytest.mark.parametrize(
    ("drug", "strength", "why"),
    [
        ("bisoprolol", "5 mg", "changed to bisoprolol"),
        ("metoprolol tartrate", "100 mg", "dose changed"),
    ],
)
def test_the_records_later_beta_blocker_replaces_the_courses_and_is_not_added(
    drug: str, strength: str, why: str
) -> None:
    """Ruled 2026-12-30: "it may be changed to a different one [...] but not a second one added"."""
    later = DAY + timedelta(days=200)
    own = at_strength(_entry(drug, "beta_blocker", later, None), strength)
    record = replace(_record(age=70), medications=(own,))
    (begun,) = rate_control(record, DAY, 100, random.Random(1), 70.0)
    assert begun.drug == "metoprolol tartrate"  # the choice does not look at the later one
    entry = ConditionEntry(CONCEPT, "Atrial fibrillation", None, DAY)
    course = Course(_onset(DAY), CFG, diagnosed=DAY, entry=entry, started=(begun,))
    after = applied(record, course)
    assert after.medications == (replace(begun, stopped=later, reason_stopped=why), own)
    for n in range(400):
        taken = after.taking(DAY + timedelta(days=n))
        assert [m.drug_class for m in taken] == ["beta_blocker"]


def test_the_records_later_beta_blocker_replaces_diltiazem_too() -> None:
    """The same ruling: both are for the rate, though of two classes."""
    later = DAY + timedelta(days=200)
    own = at_strength(_entry("bisoprolol", "beta_blocker", later, None), "5 mg")
    record = replace(_record(age=70, has=["asthma"]), medications=(own,))
    (begun,) = rate_control(record, DAY, 100, random.Random(1), 70.0)
    assert begun.drug == "diltiazem"
    entry = ConditionEntry(CONCEPT, "Atrial fibrillation", None, DAY)
    course = Course(_onset(DAY), CFG, diagnosed=DAY, entry=entry, started=(begun,))
    ended = replace(begun, stopped=later, reason_stopped="changed to bisoprolol")
    assert applied(record, course).medications == (ended, own)


@pytest.mark.parametrize("then", [None, "bisoprolol"])
def test_the_same_prescription_later_is_the_courses_running_on(then: str | None) -> None:
    """The record starts the same drug, strength and directions as the course did: nothing changed,
    so it is one row. A different one after it takes its place as ever."""
    (begun,) = rate_control(_record(age=70), DAY, 100, random.Random(1), 70.0)
    again, later = DAY + timedelta(days=200), DAY + timedelta(days=300)
    own = [replace(begun, started=again, drugref=None)]
    if then is not None:
        own.append(at_strength(_entry(then, "beta_blocker", later, None), "5 mg"))
    record = replace(_record(age=70), medications=tuple(own))
    entry = ConditionEntry(CONCEPT, "Atrial fibrillation", None, DAY)
    course = Course(_onset(DAY), CFG, diagnosed=DAY, entry=entry, started=(begun,))
    after = applied(record, course)
    if then is None:
        assert after.medications == (begun,)
    else:
        ended = replace(begun, stopped=later, reason_stopped=f"changed to {then}")
        assert after.medications == (ended, own[1])
    for n in range(400):
        taken = after.taking(DAY + timedelta(days=n))
        assert [m.drug_class for m in taken] == ["beta_blocker"]


def test_a_strength_the_pbs_does_not_list_is_refused() -> None:
    entry = _entry("apixaban", "anticoagulant", DAY, None)
    with pytest.raises(ValueError, match="apixaban"):
        at_strength(entry, "10 mg")
