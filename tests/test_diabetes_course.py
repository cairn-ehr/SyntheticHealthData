"""The diabetes course of a child with type 1 diabetes (cohort/diabetes_course.py): the route,
the team, the visits with their HbA1c, and the complications screen with what it finds."""

from __future__ import annotations

import math
import random
from dataclasses import replace
from datetime import date, timedelta
from itertools import pairwise
from statistics import mean, pstdev
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.child_results import years_old
from synthetichealthdata.cohort.diabetes_course import (
    DiabetesCourse,
    DiabetesVisit,
    _coeliac_onset,
    _tft,
    _thyroid_onset,
    diabetes_course,
)
from synthetichealthdata.cohort.growth import Growth
from synthetichealthdata.cohort.model import Person
from synthetichealthdata.cohort.workdays import FIXED_HOLIDAYS

CFG = childdata.diabetes()
HBA1C = childdata.conditions()["hba1c"]
GROWTH_CFG = childdata.parameters()["growth"]
ZONE = ZoneInfo("Australia/Sydney")
STEADY = Growth(0.0, 0.0, 0.0, "steady", 0.0, 0.0)
FAR = date(2060, 1, 1)  # an as-of date after every child's 18th birthday
# The most a clinic day (or a collection day before it) moves a day: a weekend, then Christmas
# and Boxing Day.
SHIFT = 4


def _person(seed: int) -> Person:
    return Person(
        id=f"SHD{seed:06d}",
        family="Nguyen",
        given="Mia",
        sex=("female", "male")[seed % 2],
        birth_date=date(2006, 1, 1) + timedelta(days=(seed * 97) % 3650),
        ihi=None,
        medicare=None,
        street="1 High Street",
        suburb="Newtown",
        state="NSW",
        postcode="2042",
    )


def _diagnosed(seed: int, person: Person) -> date:
    """A diagnosis between the first and the 17th birthday, by the seed."""
    return person.birth_date + timedelta(days=random.Random(-seed).randrange(365, 17 * 365))


def _course(
    seed: int,
    diagnosed: date | None = None,
    as_of: date = FAR,
    childrens: bool = True,
    cfg: dict[str, Any] = CFG,
) -> DiabetesCourse:
    person = _person(seed)
    day = diagnosed or _diagnosed(seed, person)
    return diabetes_course(
        random.Random(seed), person, STEADY, day, as_of, childrens, person.state, cfg, HBA1C,
        GROWTH_CFG, ZONE,
    )  # fmt: skip


@pytest.fixture(scope="module")
def many() -> list[tuple[Person, date, DiabetesCourse]]:
    """1,500 children, diagnosed at every age, followed to their 18th birthday."""
    out = []
    for seed in range(1500):
        person = _person(seed)
        out.append((person, _diagnosed(seed, person), _course(seed)))
    return out


def _years(n: float) -> timedelta:
    return timedelta(days=round(n * 365.25))


def _tests(visit: DiabetesVisit) -> set[str]:
    return {s.test for s in visit.screen}


def _sampled(visit: DiabetesVisit) -> date:
    """The day the screen's samples are taken: the collection's, else the visit's."""
    return visit.collected.date() if visit.collected else visit.day


def _within_3_se(count: int, n: int, p: float) -> bool:
    return abs(count / n - p) < 3 * math.sqrt(p * (1 - p) / n)


def test_route_shares() -> None:
    n = 4000
    late = [_course(s, diagnosed=_person(s).birth_date + _years(17.7)) for s in range(n)]
    hospital = sum(c.route == "hospital" for c in late)
    assert _within_3_se(hospital, n, CFG["routes"]["hospital"])


def test_team_by_route() -> None:
    courses = [_course(s, diagnosed=_person(s).birth_date + _years(17.7)) for s in range(300)]
    for c in courses:
        assert c.team.practice == c.clinic
        if c.route == "hospital":
            assert c.clinic == "Diabetes Service, Synthetic Children's Hospital NSW"
            assert c.specialty == "Paediatric Endocrinology"
        else:
            assert c.specialty in ("Paediatric Endocrinology", "Paediatrics")
            assert "Hospital" not in c.clinic and c.clinic.endswith("NSW")
    assert {c.specialty for c in courses if c.route == "private"} == {
        "Paediatric Endocrinology",
        "Paediatrics",
    }
    general = [_course(s, childrens=False) for s in range(40)]
    for c in general:
        if c.route == "hospital":
            assert c.specialty == "Paediatrics"
            assert c.clinic.endswith("Synthetic General Hospital NSW")


def test_visits_per_year(many: list[tuple[Person, date, DiabetesCourse]]) -> None:
    low, high = CFG["visits"]["first_visit_days"]
    gaps: list[int] = []
    for person, diagnosed, c in many:
        if not c.visits:
            continue
        assert low <= (c.visits[0].day - diagnosed).days <= high + SHIFT
        for v in c.visits:
            assert v.day.weekday() < 5 and (v.day.month, v.day.day) not in FIXED_HOLIDAYS
            assert person.age_on(v.day) < 18
        assert [v.n for v in c.visits] == list(range(1, len(c.visits) + 1))
        for v, w in pairwise(c.visits):
            assert v.day < w.day and v.next_day == w.day
            gaps.append((w.day - v.day).days)
    # The mean gap is the year over `per_year`, within three standard errors of the gaps.
    target = 365.25 / CFG["visits"]["per_year"]
    assert len(gaps) > 10_000
    assert abs(mean(gaps) - target) < 3 * pstdev(gaps) / math.sqrt(len(gaps))


def test_hba1c_from_the_model(many: list[tuple[Person, date, DiabetesCourse]]) -> None:
    assert min(v.hba1c for _, _, c in many for v in c.visits) >= HBA1C["floor"]
    # Without the floor (a test setting), one value per child, the first visit's distance from
    # its age's mean, has the spread of the child's own level and the visit's together. The
    # standard error of a standard deviation is about sd / sqrt(2n): within three of them.
    unfloored = {**HBA1C, "floor": -1000}
    distances = []
    for seed in range(1500):
        person = _person(seed)
        c = diabetes_course(
            random.Random(seed), person, STEADY, _diagnosed(seed, person), FAR, True,
            person.state, CFG, unfloored, GROWTH_CFG, ZONE,
        )  # fmt: skip
        if c.visits:
            first = c.visits[0]
            age = years_old(person.birth_date, _sampled(first))
            expected = next(m for y, m in reversed(HBA1C["mean_by_age"]) if age >= y)
            distances.append(first.hba1c - expected)
    spread = math.hypot(HBA1C["between_sd"], HBA1C["within_sd"])
    n = len(distances)
    assert n > 1000
    assert abs(mean(distances)) < 3 * spread / math.sqrt(n)
    assert abs(pstdev(distances) - spread) < 3 * spread / math.sqrt(2 * n)


def test_own_level_carries_from_visit_to_visit(
    many: list[tuple[Person, date, DiabetesCourse]],
) -> None:
    """The child's own distance from the age's mean is drawn once: within a child the HbA1c
    spreads by the visit's SD only, less than the children's spread from one another."""
    within, own = [], []
    for person, _, c in many:
        distances = []
        for v in c.visits:
            age = years_old(person.birth_date, _sampled(v))
            expected = next(m for y, m in reversed(HBA1C["mean_by_age"]) if age >= y)
            if v.hba1c > HBA1C["floor"]:
                distances.append(v.hba1c - expected)
        if len(distances) >= 10:
            within.append(pstdev(distances))
            own.append(mean(distances))
    assert len(within) > 500
    assert mean(within) < HBA1C["within_sd"] * 1.1
    assert pstdev(own) > HBA1C["between_sd"] * 0.9


def test_hypothyroid_at_diagnosis_confirmed_at_the_first_visit(
    many: list[tuple[Person, date, DiabetesCourse]],
) -> None:
    confirmed = 0
    for _, _, c in many:
        if c.visits and any(x.test == "tft" and x.abnormal for x in c.at_diagnosis):
            first = c.visits[0]
            tft = next(x for x in first.screen if x.test == "tft")
            assert tft.abnormal and first.starts_thyroxine
            confirmed += 1
    assert confirmed > 3


def test_same_rng_same_course() -> None:
    for seed in range(20):
        assert _course(seed) == _course(seed)


def test_as_of_moves_only_the_end() -> None:
    for seed in range(60):
        person = _person(seed)
        diagnosed = _diagnosed(seed, person)
        a, b = diagnosed + _years(1.3), diagnosed + _years(4.1)
        course_a, course_b = _course(seed, as_of=a), _course(seed, as_of=b)
        # A visit stays while its samples were taken before as_of: its report may be out.
        assert course_a.visits == tuple(v for v in course_b.visits if _sampled(v) < a)
        assert all(_sampled(v) < b for v in course_b.visits)
        for field in ("route", "clinic", "team", "specialty", "diagnosed", "at_diagnosis"):
            assert getattr(course_a, field) == getattr(course_b, field)
        assert course_a.hypothyroid_from == course_b.hypothyroid_from
        assert course_a.coeliac_from == course_b.coeliac_from


def test_diagnosed_just_before_as_of() -> None:
    as_of = date(2026, 12, 7)
    for seed in range(20):
        assert _course(seed, diagnosed=as_of - timedelta(days=3), as_of=as_of).visits == ()


def test_screen_schedule(many: list[tuple[Person, date, DiabetesCourse]]) -> None:
    s = CFG["screen"]
    for person, diagnosed, c in many:
        assert {x.test for x in c.at_diagnosis} in (set(), {"tft", "coeliac"})
        last_tft = diagnosed if c.at_diagnosis else None
        last_acr = last_lipids = last_eyes = None
        # Coeliac serology: none after a positive, else 2 to 5 years apart (the child's own).
        positive = any(x.test == "coeliac" and x.abnormal for x in c.at_diagnosis)
        last_coeliac = diagnosed if c.at_diagnosis else None
        before = diagnosed  # the visit before, or the diagnosis
        for v in c.visits:
            tests = _tests(v)
            lipids = next((x for x in v.screen if x.test == "lipids"), None)
            # Lipids from 11, again 3 years after the last when normal (a raised LDL is repeated
            # at the next visit).
            if lipids is not None and not lipids.repeat and last_lipids is not None:
                assert v.day >= last_lipids + _years(s["lipids_years"])
            if person.age_on(v.day) >= s["lipids_from"] and (
                last_lipids is None or v.day >= last_lipids + _years(s["lipids_years"])
            ):
                assert "lipids" in tests
            if lipids is not None:
                last_lipids = v.day
            # The eyes from the first ACR, then every 2 years.
            if last_eyes is None:
                assert ("eyes" in tests) == ("acr" in tests)
            elif v.day >= last_eyes + _years(s["eyes_years"]):
                assert "eyes" in tests
            if "eyes" in tests:
                assert last_eyes is None or v.day >= last_eyes + _years(s["eyes_years"])
                last_eyes = v.day
            if "coeliac" in tests:
                assert not positive
                if last_coeliac is not None:
                    low, high = s["coeliac_years"]
                    assert v.day >= last_coeliac + _years(low)
                    assert before < last_coeliac + _years(high)
                last_coeliac = v.day
                positive = any(x.test == "coeliac" and x.abnormal for x in v.screen)
            before = v.day
            if last_tft is None or v.day >= last_tft + _years(s["thyroid_years"]):
                assert "tft" in tests
            if "tft" in tests:
                last_tft = v.day
            if "lipids" in tests:
                assert person.age_on(v.day) >= s["lipids_from"]
            if tests & {"acr", "eyes"}:
                assert person.age_on(v.day) >= s["acr_from"]
                assert v.day >= diagnosed + _years(s["acr_after_years"][0])
            if last_acr is not None and v.day >= last_acr + _years(s["acr_years"]):
                assert "acr" in tests
            if "acr" in tests:
                last_acr = v.day
            for x in v.screen:
                assert (x.values == {}) == (x.test == "eyes")


def test_collection_by_route(many: list[tuple[Person, date, DiabetesCourse]]) -> None:
    low, high = CFG["visits"]["collected_days_before"]
    hospital = collected = 0
    for _, _, c in many:
        for v in c.visits:
            if c.route == "private":
                assert v.collected is not None
            else:
                hospital += 1
                collected += v.collected is not None
            if v.collected is not None:
                day = v.collected.date()
                assert low <= (v.day - day).days <= high + SHIFT
                assert day.weekday() < 5 and (day.month, day.day) not in FIXED_HOLIDAYS
                assert v.collected.tzinfo == ZONE
    assert hospital > 10_000
    assert _within_3_se(collected, hospital, HBA1C["to_gp"])


def test_abnormal_states_persist(many: list[tuple[Person, date, DiabetesCourse]]) -> None:
    hypothyroid = positive = 0
    for person, diagnosed, c in many:
        tfts = [(v, x) for v in c.visits for x in v.screen if x.test == "tft"]
        starts = [v for v in c.visits if v.starts_thyroxine]
        for x in c.at_diagnosis:
            if x.test == "tft":
                assert x.abnormal == (c.hypothyroid_from == diagnosed)
        if c.hypothyroid_from is None:
            assert not starts and not any(x.abnormal for _, x in tfts)
        else:
            abnormal = [v for v, x in tfts if x.abnormal]
            if abnormal:
                hypothyroid += 1
                assert starts == [abnormal[0]]
            else:
                assert not starts
            start = starts[0].day if starts else FAR
            for v, x in tfts:
                if c.hypothyroid_from <= v.day <= start:
                    assert x.abnormal
                if v.day > start:
                    assert not x.abnormal
                    age = years_old(person.birth_date, _sampled(v))
                    tsh = round(x.values["tsh"], ANALYTES["tsh"].decimals)
                    assert ANALYTES["tsh"].flag(tsh, person.sex, age) == "N"
        coeliac = [(diagnosed, x) for x in c.at_diagnosis if x.test == "coeliac"]
        coeliac += [(v.day, x) for v in c.visits for x in v.screen if x.test == "coeliac"]
        found = [day for day, x in coeliac if x.abnormal]
        if found:
            positive += 1
            assert c.coeliac_from is not None and c.coeliac_from <= found[0]
            assert all(day <= found[0] for day, _ in coeliac)
        for day, x in coeliac:
            assert x.abnormal == (
                c.coeliac_from is not None and day >= c.coeliac_from and x.values["iga"] > 0.5
            )
    assert hypothyroid > 20 and positive > 40


def test_raised_acr_or_ldl_repeats(many: list[tuple[Person, date, DiabetesCourse]]) -> None:
    for _, _, c in many:
        for v, w in pairwise(c.visits):
            raised = {x.test for x in v.screen if x.test in ("acr", "lipids") and x.abnormal}
            repeats = {x.test for x in w.screen if x.repeat}
            assert repeats == raised
        if c.visits:
            assert not any(x.repeat for x in c.visits[0].screen)
        for v in c.visits:
            for x in v.screen:
                if x.test == "acr":
                    # As printed (#90): 2.96 prints as 3.0, which the letter calls raised.
                    printed = round(x.values["uacr"], ANALYTES["uacr"].decimals)
                    assert x.abnormal == (printed >= CFG["abnormal"]["acr"]["threshold"])
                elif x.test == "lipids":
                    assert x.abnormal == (x.values["ldl"] > CFG["abnormal"]["ldl"]["threshold"])


def test_raised_shares(many: list[tuple[Person, date, DiabetesCourse]]) -> None:
    """The shares of raised ACR and LDL are the toml's, within three standard errors."""
    a = CFG["abnormal"]["acr"]
    early, late, ldl = [], [], []
    for _, diagnosed, c in many:
        for v in c.visits:
            for x in v.screen:
                if x.test == "acr":
                    years = (_sampled(v) - diagnosed).days / 365.25
                    (late if years >= a["late_from_years"] else early).append(x.abnormal)
                elif x.test == "lipids":
                    ldl.append(x.abnormal)
    assert _within_3_se(sum(early), len(early), a["raised_early"])
    assert _within_3_se(sum(late), len(late), a["raised_late"])
    assert _within_3_se(sum(ldl), len(ldl), CFG["abnormal"]["ldl"]["raised"])


# The rates of what the screen finds, against diabetes.toml (#91). The onsets are drawn by two
# small functions, called here directly: 1,500 courses are too few to tell a girl's rate from
# a boy's.


def test_coeliac_onsets_at_the_rates_of_the_toml() -> None:
    """For each sex, diagnosed under 5 and from 5 (either side of the fifth birthday): the
    share positive at the diagnosis, the share positive by 2, 5 and 10 years of diabetes, and
    the share ever positive. The yearly rate of the age, times the sex's factor, over 10 years
    is the new cases of those years; `cumulative_by_years` says how many of them are found by 2
    and by 5, and how many more after 10. Each sex against its own target also holds the ratio
    of girls to boys. Within 4 standard errors, not 3: of 20 checks at 3, one fails by chance in
    one run of 20 (as seed 91 did at 30,000 draws, while 600,000 draws were within 0.6 standard
    errors)."""
    cfg = CFG["abnormal"]["coeliac"]
    rng = random.Random(91)
    n = 100_000

    def near(count: int, p: float) -> bool:
        return abs(count / n - p) < 4 * math.sqrt(p * (1 - p) / n)

    for sex in ("female", "male"):
        for years, rate in ((4.9, cfg["per_year_under_5"]), (5.1, cfg["per_year_from_5"])):
            person = replace(_person(0), sex=sex)
            diagnosed = person.birth_date + _years(years)
            onsets = [_coeliac_onset(rng, person, diagnosed, cfg) for _ in range(n)]
            factor = cfg["sex_factor"][sex]
            first = cfg["at_diagnosis"] * factor
            assert near(sum(x == diagnosed for x in onsets), first)
            ever = rate * factor * 10 / cfg["cumulative_by_years"]["10"]
            for by in (2, 5, 10):
                new = ever * cfg["cumulative_by_years"][str(by)]
                count = sum(x is not None and x <= diagnosed + _years(by) for x in onsets)
                assert near(count, first + (1 - first) * new), (sex, years, by)
            assert near(sum(x is not None for x in onsets), first + (1 - first) * ever)


def test_thyroid_onsets_at_the_rate_of_the_toml() -> None:
    """The share hypothyroid at the diagnosis, and by 10 years of diabetes at the constant
    yearly rate `per_year`."""
    cfg = CFG["abnormal"]["thyroid"]
    rng = random.Random(91)
    n = 100_000
    diagnosed = date(2015, 6, 1)
    onsets = [_thyroid_onset(rng, diagnosed, cfg) for _ in range(n)]
    first = cfg["at_diagnosis"]
    assert _within_3_se(sum(x == diagnosed for x in onsets), n, first)
    by_10 = first + (1 - first) * (1 - math.exp(-cfg["per_year"] * 10))
    assert _within_3_se(sum(x <= diagnosed + _years(10) for x in onsets), n, by_10)


def test_screened_at_diagnosis_and_overt_shares(
    many: list[tuple[Person, date, DiabetesCourse]],
) -> None:
    """`share_at_diagnosis` of children have the hospital's screen at the diagnosis; and of the
    children whose thyroid function shows hypothyroidism, `overt` have a low free T4 with it.
    For the second every child is hypothyroid at the diagnosis (`many` has about 56 of them,
    too few to tell 0.2 from 0.1), diagnosed late so that the courses are short."""
    screened = sum(bool(c.at_diagnosis) for _, _, c in many)
    assert _within_3_se(screened, len(many), CFG["screen"]["share_at_diagnosis"])
    thyroid = CFG["abnormal"]["thyroid"]
    cfg = {**CFG, "abnormal": {**CFG["abnormal"], "thyroid": {**thyroid, "at_diagnosis": 1.0}}}
    found = []  # each child's first abnormal result
    for seed in range(1500):
        c = _course(seed, diagnosed=_person(seed).birth_date + _years(17.5), cfg=cfg)
        results = [*c.at_diagnosis, *(x for v in c.visits for x in v.screen)]
        found += [x for x in results if x.test == "tft" and x.abnormal][:1]
    overt = sum(x.values["ft4"] <= thyroid["overt_ft4"]["high"] for x in found)
    assert len(found) > 1200
    assert _within_3_se(overt, len(found), thyroid["overt"])


def test_an_abnormal_screen_is_flagged_by_the_laboratory(
    many: list[tuple[Person, date, DiabetesCourse]],
) -> None:
    """A TSH is over the interval of the age exactly where the thyroid function is abnormal, and
    a tTG-IgA over its cut-off exactly where the serology is positive: the report copied to the
    GP flags what the letter calls abnormal, and nothing else."""
    keys = {"tft": "tsh", "coeliac": "ttg_iga"}
    flagged = dict.fromkeys(keys, 0)
    for person, diagnosed, c in many:
        screens = [(diagnosed, x) for x in c.at_diagnosis]
        screens += [(_sampled(v), x) for v in c.visits for x in v.screen]
        for day, x in screens:
            if x.test not in keys:
                continue
            analyte = ANALYTES[keys[x.test]]
            value = round(x.values[analyte.key], analyte.decimals)
            flag = analyte.flag(value, person.sex, years_old(person.birth_date, day))
            assert (flag == "H") == x.abnormal, (person.id, day, x)
            flagged[x.test] += x.abnormal
    assert min(flagged.values()) > 40


def test_a_value_that_can_never_be_drawn_is_an_error() -> None:
    """A redraw loop gives up with an error, and does not hang, when diabetes.toml is edited so
    that no draw can be accepted: here a subclinical TSH that is always 1 mIU/L, never over the
    interval."""
    thyroid = {**CFG["abnormal"]["thyroid"], "subclinical_tsh": {"low": 1, "high": 1, "median": 1}}
    with pytest.raises(ValueError, match=r"diabetes\.toml"):
        _tft(random.Random(1), "subclinical", "female", 10.0, thyroid)
