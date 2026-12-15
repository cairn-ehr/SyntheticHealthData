"""What the admission at diagnosis changes in the diabetes course (cohort/diabetes_course.py):
the first clinic visit counts from the discharge, the HbA1c falls from its value at diagnosis,
and a child drawn for a pump changes to it at a visit 6 to 12 months on (the maintainer's
rulings of 2026-12-16)."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime, time, timedelta

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.diabetes_admission import DiabetesAdmission, draw_admission
from synthetichealthdata.cohort.diabetes_course import DiabetesCourse, diabetes_course
from synthetichealthdata.cohort.workdays import is_working_day
from tests.test_diabetes_admission import _within
from tests.test_diabetes_course import (
    CFG,
    FAR,
    GROWTH_CFG,
    HBA1C,
    SHIFT,
    STEADY,
    ZONE,
    _diagnosed,
    _person,
)

P, V = CFG["pump"], CFG["visits"]


def _admission(seed: int, diagnosed: date, born: date) -> DiabetesAdmission:
    return draw_admission(
        random.Random(seed), born, diagnosed, (), ZONE, CFG, childdata.ed(), childdata.ward()
    )


def _course(
    seed: int, diagnosed: date | None = None, admission: DiabetesAdmission | None = None
) -> DiabetesCourse:
    person = _person(seed)
    day = diagnosed or _diagnosed(seed, person)
    return diabetes_course(
        random.Random(seed), person, STEADY, day, FAR, True, person.state, CFG, HBA1C,
        GROWTH_CFG, ZONE, admission,
    )  # fmt: skip


def test_the_first_visit_counts_from_the_discharge() -> None:
    low, high = V["first_visit_days"]
    for seed in range(300):
        person = _person(seed)
        diagnosed = _diagnosed(seed, person)
        stay = _admission(seed, diagnosed, person.birth_date)
        course = _course(seed, stay.arrived.date(), stay)
        if course.visits:
            after = (course.visits[0].day - stay.home).days
            assert low <= after <= high + SHIFT
            sampled = course.visits[0].collected
            assert sampled is None or sampled.date() > stay.home


def test_the_hba1c_falls_from_the_value_at_diagnosis_over_six_months() -> None:
    """A stay that ends the day it began leaves the visits' days where they were, so each value
    can be set beside the same visit's without a stay: early on it lies between the two by the
    share of the six months left, and from six months it is the child's own."""
    fall = V["hba1c_fall_days"]
    early = 0
    for seed in range(300):
        person = _person(seed)
        diagnosed = _diagnosed(seed, person)
        stay = _admission(seed, diagnosed, person.birth_date)
        at = datetime.combine(diagnosed, time(10), ZONE)
        stay = replace(stay, arrived=at, admitted=at, discharged=at, hba1c=120.0)
        plain, falling = _course(seed, diagnosed), _course(seed, diagnosed, stay)
        assert [v.day for v in plain.visits] == [v.day for v in falling.visits]
        for own, seen in zip(plain.visits, falling.visits, strict=True):
            sampled = seen.collected.date() if seen.collected else seen.day
            left = max(0.0, 1 - (sampled - diagnosed).days / fall)
            assert seen.hba1c == pytest.approx(own.hba1c + max(0.0, 120.0 - own.hba1c) * left)
            early += left > 0
    assert early > 300  # the fall is seen: most children have a visit or two inside it


def test_a_value_at_diagnosis_under_the_childs_own_level_raises_nothing() -> None:
    person = _person(3)
    diagnosed = _diagnosed(3, person)
    stay = replace(_admission(3, diagnosed, person.birth_date), hba1c=30.0)
    at = datetime.combine(diagnosed, time(10), ZONE)
    stay = replace(stay, arrived=at, admitted=at, discharged=at)
    plain, low = _course(3, diagnosed), _course(3, diagnosed, stay)
    assert [v.hba1c for v in plain.visits] == [v.hba1c for v in low.visits]


@pytest.mark.parametrize("years", [1, 3, 8])
def test_the_share_who_change_to_a_pump_follows_the_age_at_diagnosis(years: int) -> None:
    share = next((s for age, s in reversed(P["share_by_age"]) if years >= age), 0.0)
    n, pumps = 1500, 0
    for seed in range(n):
        person = _person(seed)
        diagnosed = person.birth_date + timedelta(days=round((years + 0.5) * 365.25))
        pumps += _course(seed, diagnosed).pump_visit is not None
    assert pumps / n == pytest.approx(share, abs=_within(share, n))


def test_the_pump_starts_at_the_first_visit_six_to_twelve_months_on() -> None:
    low, high = P["after_days"]
    filed_low, filed_high = P["filed_days"]
    seen = 0
    for seed in range(600):
        person = _person(seed)
        diagnosed = person.birth_date + timedelta(days=round(6.5 * 365.25))
        course = _course(seed, diagnosed)
        if course.pump_visit is None:
            assert course.pump_filed is None
            continue
        seen += 1
        visit = course.visits[course.pump_visit - 1]
        assert visit.n == course.pump_visit
        after = (visit.day - diagnosed).days
        assert after >= low
        # No earlier visit was late enough to be the one: the pump did not wait.
        earlier = [v for v in course.visits if v.n < visit.n]
        assert not earlier or (earlier[-1].day - diagnosed).days < high
        assert course.pump_filed is not None and is_working_day(course.pump_filed)
        assert filed_low <= (course.pump_filed - visit.day).days <= filed_high + SHIFT
    assert seen > 200


def test_a_child_diagnosed_too_late_for_a_visit_six_months_on_keeps_the_injections() -> None:
    """The pump starts at a paediatric visit: none is left for a diagnosis weeks before 18."""
    person = _person(5)
    diagnosed = person.birth_date + timedelta(days=round(17.9 * 365.25))
    for seed in range(50):
        course = diabetes_course(
            random.Random(seed), person, STEADY, diagnosed, FAR, True, "NSW", CFG, HBA1C,
            GROWTH_CFG, ZONE,
        )  # fmt: skip
        assert course.pump_visit is None and course.pump_filed is None
