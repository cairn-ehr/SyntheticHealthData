"""The paediatrician's course of a child with ADHD (cohort/adhd_course.py): the visits, the
treatment after each, and the days the GP files the letters."""

from __future__ import annotations

import random
from datetime import date, timedelta
from itertools import pairwise

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.acute import MONTH_DAYS
from synthetichealthdata.cohort.adhd_course import (
    AdhdCourse,
    adhd_course,
    atomoxetine_step,
    ceiling_step,
    clinic_day_before,
)
from synthetichealthdata.cohort.child_conditions import Treatment
from synthetichealthdata.cohort.growth import Growth
from synthetichealthdata.cohort.model import Person
from synthetichealthdata.cohort.workdays import FIXED_HOLIDAYS, is_working_day, working_day

CFG = childdata.letters()["paediatrician"]
CONDITIONS = childdata.conditions()
GROWTH_CFG = childdata.parameters()["growth"]
STIMULANTS = ("methylphenidate", "lisdexamfetamine", "dexamfetamine")
BIRTH = date(2015, 5, 2)
ONSET = date(2023, 3, 6)
AS_OF = date(2026, 12, 7)
PERSON = Person(
    id="SHD000001",
    family="Nguyen",
    given="Mia",
    sex="female",
    birth_date=BIRTH,
    ihi=None,
    medicare=None,
    street="1 High Street",
    suburb="Newtown",
    state="NSW",
    postcode="2042",
)
STEADY = Growth(0.0, 0.0, 0.0, "steady", 0.0, 0.0)
HEAVY = Growth(0.0, 2.5, 0.0, "steady", 0.0, 0.0)  # about 40 kg at 8: no stimulant ceiling binds
GAINING = Growth(0.0, 0.5, 0.0, "gaining", 96.0, 0.3)
SEEDS = range(60)
# The most a clinic day moves a planned day: a Saturday and Sunday, then Christmas and Boxing Day.
SHIFT = 4


def _course(
    seed: int,
    medicine: str | None = "methylphenidate",
    stops: date | None = None,
    reviewed: bool = True,
    as_of: date = AS_OF,
    growth: Growth = STEADY,
    gps: int = 3,
) -> AdhdCourse:
    plan = Treatment(medicine, stops, reviewed)
    return adhd_course(
        random.Random(seed), ONSET, plan, PERSON, growth, gps, 0.8, as_of, CFG, CONDITIONS,
        GROWTH_CFG,
    )  # fmt: skip


def _is_clinic_day(day: date) -> bool:
    return day.weekday() < 5 and (day.month, day.day) not in FIXED_HOLIDAYS


def test_the_last_clinic_day_on_or_before_steps_back_over_weekends_and_holidays() -> None:
    assert clinic_day_before(date(2026, 12, 9)) == date(2026, 12, 9)  # a Wednesday
    assert clinic_day_before(date(2026, 12, 6)) == date(2026, 12, 4)  # Sunday to Friday
    assert clinic_day_before(date(2026, 12, 27)) == date(
        2026, 12, 24
    )  # Sunday, Boxing Day, Christmas


def test_the_assessment_is_filed_on_the_diagnosis_day() -> None:
    low, high = CFG["filed_days"]
    for seed in SEEDS:
        first = _course(seed).visits[0]
        assert first.n == 1 and first.kind == "assessment" and first.filed == ONSET
        assert _is_clinic_day(first.day)
        assert low <= (ONSET - first.day).days <= high + SHIFT
        assert (first.medicine, first.step, first.change) == ("methylphenidate", 0, "start")
        assert first.scripts_by == "paediatrician"


def test_titration_raises_one_step_a_visit_to_the_settled_step() -> None:
    settled = {}
    for medicine in STIMULANTS:
        top = len(CONDITIONS["medicines"][medicine]["steps"]) - 1
        for seed in SEEDS:
            visits = _course(seed, medicine, growth=HEAVY).visits
            titration = [v for v in visits if v.kind == "titration"]
            # Each titration visit but the last raises the dose one step; the last confirms it.
            steps = [visits[0].step] + [v.step for v in titration]
            assert all(b == a + 1 for a, b in pairwise(steps[:-1]))
            assert steps[-1] == steps[-2] and titration[-1].change is None
            assert all(v.change == "increase" for v in titration[:-1])
            assert visits[1 + len(titration)].kind == "review"
            low, high = CFG["titration_days"]
            for a, b in pairwise([visits[0], *titration]):
                assert low <= (b.day - a.day).days <= high + SHIFT
            assert steps[-1] <= top
            settled.setdefault(medicine, set()).add(steps[-1])
    # The settled step is drawn: over 60 children it is not always the same.
    assert all(len(s) > 1 for s in settled.values())


def test_the_gp_takes_the_scripts_at_the_visit_after_the_settled_dose() -> None:
    for seed in SEEDS:
        course = _course(seed, reviewed=True)
        confirm = next(v for v in course.visits if v.kind == "titration" and v.change is None)
        assert course.handover == confirm.filed
        assert all(v.scripts_by == "paediatrician" for v in course.visits[: confirm.n - 1])
        assert all(v.scripts_by == "gp" for v in course.visits[confirm.n - 1 :])
        kept = _course(seed, reviewed=False)
        assert kept.handover is None
        assert all(v.scripts_by == "paediatrician" for v in kept.visits)


@pytest.mark.parametrize("reviewed", [True, False])
def test_reviews_follow_who_writes_the_scripts(reviewed: bool) -> None:
    months = CFG["review_months"]
    for seed in SEEDS:
        visits = _course(seed, reviewed=reviewed).visits
        reviews = [(a, b) for a, b in pairwise(visits) if b.kind == "review"]
        assert reviews
        for a, b in reviews:
            planned = round(months[a.scripts_by] * MONTH_DAYS)
            assert planned <= (b.day - a.day).days <= planned + SHIFT
            assert a.next_day == b.day


def test_the_stop_is_filed_on_the_treatments_stop_day_and_ends_the_visits() -> None:
    """The stop is filed on the next working day on or after `Treatment.stops` (a Wednesday
    here, so on the day itself)."""
    stops = ONSET + timedelta(days=800)
    assert is_working_day(stops)
    for seed in SEEDS:
        visits = _course(seed, stops=stops).visits
        last = visits[-1]
        assert last.kind == "stop" and last.filed == stops and last.next_day is None
        assert (last.medicine, last.step, last.change) == (None, None, "stop")
        assert visits[-2].next_day == last.day
        assert all(v.day < last.day and v.kind != "stop" for v in visits[:-1])


def test_a_stop_during_titration_keeps_the_visits_in_order() -> None:
    for seed in SEEDS:
        stops = ONSET + timedelta(days=1 + seed % 40)
        visits = _course(seed, stops=stops).visits
        last = visits[-1]
        assert last.kind == "stop" and last.filed == working_day(max(stops, last.day))
        assert all(a.day < b.day for a, b in pairwise(visits))
        assert [v.n for v in visits] == list(range(1, len(visits) + 1))


@pytest.mark.parametrize("medicine", [*STIMULANTS, "atomoxetine"])
def test_the_letters_stay_in_order_around_a_stop(medicine: str) -> None:
    """Visit days and filing days strictly increase, and no letter is filed before its visit,
    for stops a few days after the onset, during titration and later; the stop is filed on the
    next working day on or after the treatment's stop day, or of its visit where that had to
    come later."""
    for seed in range(40):
        for after in (None, 1, 2, 3, 5, 8, 13, 20, 30, 45, 60, 100, 400):
            stops = None if after is None else ONSET + timedelta(days=after)
            visits = _course(seed, medicine, stops=stops).visits
            assert all(a.day < b.day and a.filed < b.filed for a, b in pairwise(visits))
            assert all(v.filed >= v.day for v in visits)
            if stops is not None:
                last = visits[-1]
                assert last.kind == "stop" and last.filed == working_day(max(stops, last.day))
                assert all(v.filed < stops for v in visits[:-1])


@pytest.mark.parametrize("medicine", [*STIMULANTS, "atomoxetine"])
def test_every_letter_is_filed_on_a_working_day(medicine: str) -> None:
    """No letter is filed on a Sunday or a fixed holiday, a stop's included: one drawn on such a
    day is filed on the next working day. The stops run over a Christmas and a New Year."""
    christmas = date(2024, 12, 20)
    for seed in range(20):
        for after in range(16):
            stops = christmas + timedelta(days=after)
            visits = _course(seed, medicine, stops=stops).visits
            assert all(is_working_day(v.filed) for v in visits), (seed, stops)
            assert all(_is_clinic_day(v.day) for v in visits), (seed, stops)
            assert visits[-1].filed == working_day(max(stops, visits[-1].day))


def test_an_untreated_child_is_reviewed_yearly_without_a_medicine() -> None:
    planned = round(CFG["untreated_review_months"] * MONTH_DAYS)
    for seed in SEEDS:
        course = _course(seed, medicine=None, reviewed=False)
        assert course.handover is None
        assert [v.kind for v in course.visits[1:]] == ["review"] * (len(course.visits) - 1)
        assert all((v.medicine, v.step, v.change) == (None, None, None) for v in course.visits)
        for a, b in pairwise(course.visits):
            assert planned <= (b.day - a.day).days <= planned + SHIFT


def test_atomoxetine_is_dosed_by_weight_to_the_nearest_capsule() -> None:
    med = CONDITIONS["medicines"]["atomoxetine"]
    assert atomoxetine_step(20.0, 0, med) == 0  # 10 mg
    assert atomoxetine_step(20.0, 1, med) == 2  # 24 mg: 25 mg
    assert atomoxetine_step(80.0, 0, med) == 3  # over 70 kg: 40 mg
    assert atomoxetine_step(80.0, 1, med) == 5  # over 70 kg: 80 mg
    assert atomoxetine_step(5.0, 0, med) == 0  # no capsule is under 1.4 mg/kg: the smallest
    # The nearest capsule is over 1.4 mg/kg: the nearest under it instead.
    assert atomoxetine_step(28.0, 1, med) == 2  # 33.6 mg: 40 mg is 1.43 mg/kg, so 25 mg
    assert atomoxetine_step(12.0, 1, med) == 0  # 14.4 mg: 18 mg is 1.5 mg/kg, so 10 mg


def test_a_stimulant_ceiling_is_the_steps_under_its_mg_per_kg() -> None:
    """The highest step at most `max_mg_per_kg` a kg; the first where none is. The top step is
    the adult dose, the ceiling above it."""
    meds = CONDITIONS["medicines"]
    assert ceiling_step(20.0, meds["methylphenidate"]) == 2  # 40 mg: 36 mg
    assert ceiling_step(30.0, meds["methylphenidate"]) == 3  # 60 mg: 54 mg, the top
    assert ceiling_step(25.0, meds["lisdexamfetamine"]) == 0  # 25 mg: 20 mg
    assert ceiling_step(15.0, meds["lisdexamfetamine"]) == 0  # under 20 mg: the first step
    assert ceiling_step(55.0, meds["lisdexamfetamine"]) == 3  # 55 mg: 50 mg
    assert ceiling_step(20.0, meds["dexamfetamine"]) == 5  # 15 mg
    assert ceiling_step(80.0, meds["dexamfetamine"]) == 7  # 60 mg: 20 mg, the top


@pytest.mark.parametrize("medicine", STIMULANTS)
def test_a_stimulant_is_raised_no_higher_than_its_ceiling(medicine: str) -> None:
    """No titration or review raises a stimulant over its ceiling at the visit's weight, and a
    light child's dose is held below the step it would settle on."""
    med = CONDITIONS["medicines"][medicine]
    raised = 0
    for seed in SEEDS:
        for growth in (STEADY, GAINING):
            for v in _course(seed, medicine, growth=growth).visits:
                if v.change == "increase":
                    assert v.step is not None and v.step <= ceiling_step(v.weight, med), seed
                    raised += 1
    assert raised > 0
    year = ONSET + timedelta(days=365)

    def highest(growth: Growth) -> int:
        courses = [_course(seed, medicine, growth=growth) for seed in SEEDS]
        return max(v.step or 0 for c in courses for v in c.visits if v.day < year)

    assert highest(STEADY) < highest(HEAVY)


def test_atomoxetine_changes_only_when_its_capsule_changes() -> None:
    med = CONDITIONS["medicines"]["atomoxetine"]
    changed = 0
    for seed in SEEDS:
        visits = _course(seed, "atomoxetine", growth=GAINING).visits
        first, titration = visits[0], visits[1]
        assert first.step == atomoxetine_step(first.weight, 0, med)
        assert titration.step == max(first.step, atomoxetine_step(titration.weight, 1, med))
        for a, b in pairwise(visits):
            if b.kind != "review":
                continue
            by_weight = atomoxetine_step(b.weight, 1, med)
            assert b.step == max(a.step, by_weight)
            assert (b.change == "increase") == (b.step != a.step)
            changed += b.step != a.step
    assert changed > 0


def test_an_undosed_atomoxetine_start_is_dosed_by_weight() -> None:
    """The lowest recommended starting dose of atomoxetine is 0.5 mg/kg: an undosed start is
    filed at that capsule, as a dosed one is."""
    med = CONDITIONS["medicines"]["atomoxetine"]
    heavy = Growth(0.0, 2.5, 0.0, "steady", 0.0, 0.0)  # about 40 kg at 8: a start of 18 mg
    starts = [_course(seed, "atomoxetine", growth=heavy).visits[0] for seed in range(400)]
    undosed = [v for v in starts if not v.dose_stated]
    assert undosed
    assert all(v.step == atomoxetine_step(v.weight, 0, med) for v in starts)
    assert any(v.step != 0 for v in undosed)


def test_an_undosed_start_is_filed_at_the_first_step() -> None:
    starts = [_course(seed, medicine).visits[0] for seed in range(400) for medicine in STIMULANTS]
    undosed = [v for v in starts if not v.dose_stated]
    assert 0 < len(undosed) < 0.15 * len(starts)
    assert all(v.step == 0 and v.change == "start" for v in undosed)


@pytest.mark.parametrize(
    ("medicine", "stops"),
    [("methylphenidate", None), ("atomoxetine", None), ("lisdexamfetamine", date(2027, 1, 4))],
)
def test_moving_as_of_changes_no_visit(medicine: str, stops: date | None) -> None:
    for seed in SEEDS:
        early = _course(seed, medicine, stops=stops, as_of=ONSET + timedelta(days=200))
        late = _course(seed, medicine, stops=stops, as_of=ONSET + timedelta(days=2000))
        assert early.paediatrician == late.paediatrician
        assert early.visits == late.visits[: len(early.visits)]
        assert len(late.visits) > len(early.visits)
        # One visit past the as-of date is drawn, for the last letter's next visit.
        assert [v.day >= ONSET + timedelta(days=200) for v in early.visits].count(True) == 1


def test_no_visit_is_drawn_from_the_eighteenth_birthday() -> None:
    """The last visit is the last review before 18: within a review's interval of it."""
    adult = date(BIRTH.year + 18, BIRTH.month, BIRTH.day)
    for seed in range(10):
        course = _course(seed, as_of=date(2040, 1, 1))
        last = course.visits[-1]
        assert last.day < adult and last.next_day is None and last.kind == "review"
        interval = round(CFG["review_months"][last.scripts_by] * MONTH_DAYS) + SHIFT
        assert (adult - last.day).days <= interval


@pytest.mark.parametrize("medicine", STIMULANTS)
def test_a_review_raises_a_stimulant_one_step_at_most_to_its_top(medicine: str) -> None:
    top = len(CONDITIONS["medicines"][medicine]["steps"]) - 1
    rises = 0
    for seed in SEEDS:
        visits = _course(seed, medicine).visits
        for a, b in pairwise(visits):
            if b.kind != "review":
                continue
            assert a.step is not None and b.step is not None
            assert b.step - a.step in (0, 1) and b.step <= top
            assert (b.change == "increase") == (b.step > a.step)
            rises += b.step > a.step
    assert rises > 0


def test_the_filer_is_one_of_the_practices_gps() -> None:
    filers = [v.filer for seed in SEEDS for v in _course(seed, gps=3).visits]
    assert set(filers) == {0, 1, 2} and filers.count(0) > len(filers) / 2
    assert {v.filer for seed in SEEDS for v in _course(seed, gps=1).visits} == {0}


def test_the_same_rng_gives_the_same_course() -> None:
    stops = ONSET + timedelta(days=900)
    assert _course(7, stops=stops) == _course(7, stops=stops)


def test_the_paediatrician_table_holds_shares_and_chances() -> None:
    assert 0 <= CFG["undosed"] <= 1 and 0 <= CFG["growth_step"] <= 1
    assert all(share >= 0 for shares in CFG["settled"].values() for share in shares)


@pytest.mark.parametrize("medicine", STIMULANTS)
def test_every_settled_share_list_matches_its_ladder(medicine: str) -> None:
    assert len(CFG["settled"][medicine]) == len(CONDITIONS["medicines"][medicine]["steps"])
    assert "atomoxetine" not in CFG["settled"]
