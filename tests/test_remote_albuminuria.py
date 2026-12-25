"""Albuminuria with a normal eGFR in a remote community (issue 134, step K2). Ruling 6 of
2026-12-25, "all three figures", for the Aboriginal and Torres Strait Islander adults of a remote
practice: half of those with diabetes raised on one test, all adults of an age as many as the
survey's share made remote, and a ratio in a given year at the rate of health checks for those
without diabetes or kidney disease. See docs/superpowers/specs/2026-12-24-albuminuria-design.md."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import timedelta
from itertools import pairwise

import pytest

from synthetichealthdata.cohort import albuminuria_level, apsgn_adult, kidney_albuminuria
from synthetichealthdata.cohort.kidney_diagnosis import Course
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.monitoring import _collection_times
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters, remote_parameters

TABLE = remote_parameters()["rates"]["albuminuria"]
CFG = parameters()["onset"]["albuminuria"]
A2 = parameters()["monitoring"]["albuminuria_a2"]
CITY = CohortSpec(seed=2, patients=400, child_share=0.0)
START = CITY.as_of - timedelta(days=round(CITY.history_years * 365.25))
Drawn = list[tuple[PatientRecord, Baseline]]


class _Draws(random.Random):
    """A stream that gives the numbers it was made with, in turn."""

    def __init__(self, *numbers: float) -> None:
        super().__init__(0)
        self.numbers = list(numbers)

    def random(self) -> float:
        return self.numbers.pop(0)


@pytest.fixture(scope="module")
def city() -> Drawn:
    return [draw_patient(CITY, i) for i in range(1, CITY.patients + 1)]


def _plain(city: Drawn, *held: str) -> tuple[PatientRecord, Baseline]:
    """A patient with exactly `held` of diabetes, high blood pressure and kidney disease, before
    anything follows the ratio, with a usual ratio of 1.0 mg/mmol."""
    concepts = ("type_2_diabetes", "hypertension", "ckd")
    for record, baseline in city:
        old = baseline.diabetes is None and all(record.has(c) == (c in held) for c in concepts)
        if old and baseline.chemistry is not None:
            chemistry = replace(baseline.chemistry, uacr=1.0)
            return record, replace(baseline, chemistry=chemistry, kidney=None)
    raise AssertionError(held)


def test_all_adults_of_an_age_have_the_survey_s_share_made_remote() -> None:
    # NATSIHMS 2022-24: albuminuria in 8.5%, 19.3% and 27.0% of adults nationally at 18 to 34, 35 to
    # 54 and from 55 (Table 3.3), and in 30.5% of remote adults against 16.5% of all (Table 5.3).
    assert TABLE["ages"] == [18, 35, 55]
    national = (8.5, 19.3, 27.0)
    assert TABLE["all_adults"] == pytest.approx([p * 30.5 / 16.5 / 100 for p in national], abs=6e-4)
    assert TABLE["with_diabetes"] == pytest.approx(69 / 140, abs=0.01)  # Hayes 2025


def test_a_ratio_in_a_year_is_as_likely_as_a_health_check() -> None:
    # HPF Table D3.04.25: a health check in the last 24 months for 42.8% of the regular clients of
    # Very Remote services from 15, and 53.0% from 55; each year taken as likely as the other.
    tested = TABLE["tested"]
    assert tested["ages"] == [18, 55]
    in_a_year = [1 - (1 - share) ** 0.5 for share in (0.428, 0.530)]
    for sex in ("male", "female"):
        assert tested[sex] == pytest.approx(in_a_year, abs=0.01)


def test_the_usual_ratio_has_the_factor_of_the_community_by_age(city: Drawn) -> None:
    record, baseline = _plain(city)  # neither diabetes nor high blood pressure: followed too
    for age in (25, 40, 70):
        chance, usual = albuminuria_level.usual(
            _Draws(0.9, 0.9, 0.9), record, baseline, age, False, None, START, TABLE
        )
        assert usual.chemistry is not None
        by_age = albuminuria_level.factor(age, record.person.sex, TABLE["factor"])
        assert usual.chemistry.uacr == pytest.approx(by_age)
        assert chance == albuminuria_level.factor(age, record.person.sex, TABLE["tested"])
    assert TABLE["factor"]["male"] == sorted(TABLE["factor"]["male"])  # more with age


def test_diabetes_has_a_factor_of_its_own_and_the_chance_of_remote_services(city: Drawn) -> None:
    # AIHW nKPI PI18, June 2025: an ACR recorded in the last 12 months for 53.5% of the regular
    # clients with type 2 diabetes of Remote services and 54.2% of Very Remote ones.
    assert TABLE["tested_with_diabetes"] == pytest.approx(0.54, abs=0.01)
    record, baseline = _plain(city, "type_2_diabetes")
    chance, usual = albuminuria_level.usual(
        _Draws(0.9, 0.9, 0.9), record, baseline, 50, True, None, START, TABLE
    )
    assert usual.chemistry is not None
    assert usual.chemistry.uacr == pytest.approx(TABLE["diabetes_factor"])
    assert TABLE["diabetes_factor"] > 1.0
    assert chance == TABLE["tested_with_diabetes"]
    # In a city the ratio comes with the review of diabetes, every year: no chance of its own.
    chance, _ = albuminuria_level.usual(
        _Draws(0.9, 0.9, 0.9), record, baseline, 50, True, None, START, None
    )
    assert chance == 0.0


def test_kidney_disease_keeps_its_ratio(city: Drawn) -> None:
    record, baseline = _plain(city, "hypertension", "ckd")
    chance, usual = albuminuria_level.usual(
        _Draws(0.0, 0.9, 0.9), record, baseline, 60, False, "G3a", START, TABLE
    )
    assert (chance, usual) == (0.0, baseline)


def test_the_other_patients_of_the_practice_are_as_in_a_city(city: Drawn) -> None:
    record, baseline = _plain(city, "hypertension")
    share = CFG["tested_with_hypertension"]
    for draw, yearly in ((share - 0.001, 1.0), (share, 0.0)):
        chance, usual = albuminuria_level.usual(
            _Draws(draw, 0.9, 0.9), record, baseline, 60, False, None, START, None
        )
        assert chance == yearly
        assert (usual != baseline) == bool(yearly)  # the factor of high blood pressure, if tested


def test_which_years_have_a_ratio_is_drawn_once(city: Drawn) -> None:
    record, baseline = _plain(city)
    draws = (0.9, 0.2, 0.3, 0.1, *[0.5] * (kidney_albuminuria.YEARS - 3))
    _, usual = kidney_albuminuria.followed(_Draws(*draws), record, baseline, 0.25, False, START)
    assert usual.kidney is not None and usual.kidney.yearly
    assert usual.kidney.years[:4] == (True, False, True, False)
    assert len(usual.kidney.years) == kidney_albuminuria.YEARS
    # One with a ratio every year has none drawn.
    _, usual = kidney_albuminuria.followed(_Draws(0.9), record, baseline, 1.0, False, START)
    assert usual.kidney is not None and usual.kidney.yearly and usual.kidney.years == ()


def test_diabetes_on_record_has_the_ratio_in_some_years_from_the_first_day(city: Drawn) -> None:
    record, baseline = _plain(city, "type_2_diabetes")
    draws = (0.99, 0.2, 0.9, *[0.5] * (kidney_albuminuria.YEARS - 2))
    _, usual = kidney_albuminuria.followed(_Draws(*draws), record, baseline, 0.54, True, START)
    assert usual.kidney is not None and usual.kidney.yearly
    assert usual.kidney.years[:3] == (True, False, True)
    # In a city: every year, by the review of diabetes, and no years drawn.
    _, usual = kidney_albuminuria.followed(_Draws(0.99), record, baseline, 0.0, True, START)
    assert usual.kidney is not None and usual.kidney.years == () and not usual.kidney.yearly


def test_diabetes_yet_to_be_found_has_no_ratio_before_it_is(city: Drawn) -> None:
    record, baseline = _plain(city)  # no diabetes on record on the first day
    assert baseline.chemistry is not None
    raised = replace(baseline, chemistry=replace(baseline.chemistry, uacr=A2 * 3))
    draws = (0.0, 0.2, 0.9, *[0.5] * (kidney_albuminuria.YEARS - 2))
    found, usual = kidney_albuminuria.followed(_Draws(*draws), record, raised, 0.54, True, START)
    assert not found.has("ckd")  # never known already, however low the draw
    assert usual.kidney is not None and not usual.kidney.yearly
    assert usual.kidney.years[:2] == (True, False)  # those of the years after the diagnosis


def test_the_community_s_share_is_known_already(city: Drawn) -> None:
    known = TABLE["known_at_start"]
    assert known["with_diabetes"] > known["others"] > 0
    later = [0.5] * kidney_albuminuria.YEARS
    for held, yearly, diabetic in (
        (("type_2_diabetes",), 0.54, True),
        ((), 0.25, False),
    ):
        record, baseline = _plain(city, *held)
        assert baseline.chemistry is not None
        raised = replace(baseline, chemistry=replace(baseline.chemistry, uacr=A2 * 3))
        limit = known["with_diabetes" if diabetic else "others"]
        for place, on_record in ((limit - 0.001, True), (limit + 0.001, False)):
            # `known` takes two more numbers: how long ago, and whether coded.
            found, _ = kidney_albuminuria.followed(
                _Draws(place, 0.5, 0.5, *later), record, raised, yearly, diabetic, START, TABLE
            )
            assert found.has("ckd") == on_record, held


def _routine_ratios(record: PatientRecord, years: tuple[bool, ...]) -> list[tuple[int, bool]]:
    """(days into the history, whether it has a ratio) of each routine collection 11 months or
    more after the last ratio, for a course with `years`."""
    course = Course(None, parameters()["onset"]["ckd"], ratio=CFG, yearly=True, years=years)
    out: list[tuple[int, bool]] = []
    last = None
    for day, panels, reasons, _ in _collection_times(
        random.Random(5), record, START, CITY.as_of, kidney=course
    ):
        if "routine monitoring" in reasons and (last is None or (day - last).days >= 335):
            out.append(((day - START).days, "ACR" in panels))
            last = day if out[-1][1] else last
    return out


def test_the_ratio_comes_only_in_the_years_drawn(city: Drawn) -> None:
    record, _ = _plain(city)

    def ratios(years: tuple[bool, ...]) -> list[bool]:
        return [had for _, had in _routine_ratios(record, years)]

    every = ratios(())
    assert len(every) >= 2 and all(every)
    # Each such collection is one chance, in turn: a year without a ratio uses up no other.
    for years in ((False, True, True, True), (True, False, True, True), (False, False, True, True)):
        had = ratios(years)
        assert len(had) >= 2 and had == list(years[: len(had)])
    assert not any(ratios((False,) * 6))


def test_with_diabetes_a_year_without_a_ratio_puts_off_the_next_for_a_year(city: Drawn) -> None:
    """The reviews of diabetes come twice a year: the chance is one a year, not one a review."""
    record, _ = _plain(city, "type_2_diabetes")
    days = [day for day, had in _routine_ratios(record, (False, True, True)) if had]
    passed = [day for day, had in _routine_ratios(record, (False, True, True)) if not had]
    assert len(passed) >= 2  # the first review, and the one half a year later
    assert days and days[0] >= passed[0] + 335
    every = _routine_ratios(record, (True, True, True))
    assert next(day for day, had in every if had) == passed[0]


REMOTE = CohortSpec(seed=9, patients=4000, remote="Aurukun", child_share=0.0)  # not the fit's seed
FIRST = REMOTE.as_of - timedelta(days=round(REMOTE.history_years * 365.25))
"""The first day of its history."""


@pytest.fixture(scope="module")
def own() -> Drawn:
    """The Aboriginal and Torres Strait Islander adults of a remote practice."""
    drawn = [draw_patient(REMOTE, i) for i in range(1, REMOTE.patients + 1)]
    return [(r, b) for r, b in drawn if r.person.indigenous_status in ("1", "2", "3")]


def _ratios(record: PatientRecord) -> list[float]:
    """Every uACR of the record, oldest first."""
    return [
        x.value for e in record.episodes for p in e.panels for x in p.results if x.analyte == "uacr"
    ]


def _raised(record: PatientRecord) -> bool:
    """Whether the first ratio is raised as the survey counts it."""
    cut = CFG["hypertension_factor"]["survey_cut"][record.person.sex]
    return bool(_ratios(record)[0] >= cut)


def _first_day(record: PatientRecord, baseline: Baseline) -> tuple[bool, bool]:
    """Whether the patient had diabetes, and kidney disease by the eGFR, when the history began.
    Kidney disease on record at stage G1 or G2 was found by the ratio (`albuminuria_level.known`)
    and does not count: such a patient is one of those whose ratio is raised."""
    held = {c.concept for c in record.conditions if c.onset <= FIRST}
    by_ratio = "ckd" in held and record.ckd_stage in ("G1", "G2")
    crosses = baseline.kidney is not None and baseline.kidney.crosses is not None
    return "type_2_diabetes" in held, ("ckd" in held and not by_ratio) or crosses


def test_half_of_those_with_diabetes_are_raised_on_one_test(own: Drawn) -> None:
    group = [r for r, b in own if _first_day(r, b) == (True, False) and _ratios(r)]
    assert len(group) > 600
    assert sum(map(_raised, group)) / len(group) == pytest.approx(TABLE["with_diabetes"], abs=0.05)


def test_all_adults_of_an_age_are_raised_as_often_as_the_survey_made_remote(own: Drawn) -> None:
    """Those with diabetes or kidney disease are all tested; of the others the ones who happen to
    be, who stand for the rest."""
    for (low, high), goal in zip(pairwise([*TABLE["ages"], 200]), TABLE["all_adults"], strict=True):
        band = [(r, b) for r, b in own if low <= r.person.age_on(REMOTE.as_of) < high]
        free = [r for r, b in band if _first_day(r, b) == (False, False)]
        others = [r for r, b in band if _first_day(r, b) != (False, False) and _ratios(r)]
        tested = [r for r in free if _ratios(r)]
        assert len(tested) > 80, low
        share = sum(map(_raised, tested)) / len(tested) * len(free) + sum(map(_raised, others))
        assert share / (len(free) + len(others)) == pytest.approx(goal, abs=0.06), low


def test_those_without_diabetes_or_kidney_disease_have_a_ratio_in_some_years(own: Drawn) -> None:
    for old in (False, True):
        courses = [
            b.kidney
            for r, b in own
            if _first_day(r, b) == (False, False)
            and (r.person.age_on(REMOTE.as_of) >= 55) == old
            and not r.has(apsgn_adult.CONCEPT)
            and b.kidney is not None
            and b.diabetes is None
        ]
        assert len(courses) > 300
        chance = TABLE["tested"]["male"][old]
        years = [c.years[0] for c in courses]
        assert sum(years) / len(years) == pytest.approx(chance, abs=0.06)
        assert all(c.yearly and len(c.years) == kidney_albuminuria.YEARS for c in courses)


def test_those_with_diabetes_have_a_ratio_in_some_years(own: Drawn) -> None:
    courses = [
        b.kidney
        for r, b in own
        if _first_day(r, b) == (True, False)
        and not r.has(apsgn_adult.CONCEPT)
        and b.kidney is not None
        and b.kidney.diagnosed is None
    ]
    assert len(courses) > 400
    assert all(c.yearly and len(c.years) == kidney_albuminuria.YEARS for c in courses)
    # The years are drawn after the place among those known already: the first of those left.
    share = sum(c.years[0] for c in courses) / len(courses)
    assert share == pytest.approx(TABLE["tested_with_diabetes"], abs=0.05)


def test_the_community_s_shares_have_kidney_disease_on_record_already(own: Drawn) -> None:
    """Of those whose ratio is usually raised on the first day: more with diabetes, who have
    had a ratio in most years, than without."""
    for diabetes, name in ((True, "with_diabetes"), (False, "others")):
        raised = [
            r
            for r, b in own
            if _first_day(r, b) == (diabetes, False)
            and b.diabetes is None
            and not r.has(apsgn_adult.CONCEPT)
            and kidney_albuminuria.raised_at_start(r, b, FIRST)
        ]
        assert len(raised) > 60, name
        dated = [[c.onset for c in r.conditions if c.concept == "ckd"] for r in raised]
        known = [onsets for onsets in dated if onsets and onsets[0] <= FIRST]
        assert len(known) / len(raised) == pytest.approx(TABLE["known_at_start"][name], abs=0.1)


def test_an_adult_who_had_glomerulonephritis_as_a_child_has_one_every_year(own: Drawn) -> None:
    courses = [b.kidney for r, b in own if r.has(apsgn_adult.CONCEPT) and b.kidney is not None]
    assert len(courses) > 30
    assert all(c.yearly and c.years == () for c in courses)
