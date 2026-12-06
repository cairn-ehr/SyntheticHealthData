"""The HbA1c of a child with type 1 diabetes (cohort/child_monitoring.py): how often a laboratory
reports one to the GP, at what level, and that only such a child has one."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date
from math import sqrt
from statistics import mean, pstdev
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.child_monitoring import REASON, hba1c_episodes, ngsp
from synthetichealthdata.cohort.children import draw_child
from synthetichealthdata.cohort.model import Episode, Person
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec

CFG = childdata.conditions()["hba1c"]
ZONE = ZoneInfo("Australia/Sydney")
START, AS_OF = date(2020, 6, 1), date(2025, 6, 1)


@pytest.fixture(scope="module")
def person() -> Person:
    child = draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), 1).person
    return replace(child, birth_date=date(2012, 6, 1))  # 8 to 12 years old over the history


def _draw(seed: int, person: Person, diagnosed: date) -> tuple[Episode, ...]:
    return hba1c_episodes(random.Random(seed), person, diagnosed, START, AS_OF, ZONE, CFG)


def _ifcc(e: Episode) -> float:
    return next(r.value for r in e.panels[0].results if r.analyte == "hba1c_ifcc")


def test_none_before_the_diagnosis_or_the_history_and_none_not_yet_reported(person: Person) -> None:
    diagnosed = date(2023, 3, 1)
    for seed in range(300):
        for e in _draw(seed, person, diagnosed):
            assert diagnosed <= e.collected.date() and e.collected < e.issued
            assert e.issued.date() < AS_OF
        for e in _draw(seed, person, date(2015, 1, 1)):  # diagnosed before the history
            assert e.collected.date() >= START
        assert _draw(seed, person, AS_OF) == ()
    assert _draw(1, person, diagnosed) == _draw(1, person, diagnosed)


def test_a_laboratory_reports_a_fifth_of_the_years_measurements(person: Person) -> None:
    n = 2000
    counts = [len(_draw(seed, person, date(2015, 1, 1))) for seed in range(n)]
    expected = CFG["per_year"] * CFG["to_gp"] * (AS_OF - START).days / 365.25
    assert mean(counts) == pytest.approx(expected, abs=4 * sqrt(expected / n))


def test_a_report_gives_both_units_without_an_interval_or_a_flag(person: Person) -> None:
    seen = 0
    for seed in range(200):
        episodes = _draw(seed, person, date(2015, 1, 1))
        assert [e.id for e in episodes] == [
            f"{person.id}-H{k:03d}" for k in range(1, len(episodes) + 1)
        ]
        assert [e.collected for e in episodes] == sorted(e.collected for e in episodes)
        for e in episodes:
            seen += 1
            (panel,) = e.panels
            pct, ifcc = panel.results
            assert panel.code == "HBA1C" and e.reasons == (REASON,)
            assert (pct.analyte, ifcc.analyte) == ("hba1c_ngsp", "hba1c_ifcc")
            for r in panel.results:
                assert (r.reference_low, r.reference_high, r.flag) == (None, None, "N")
            # The two agree by the master equation, each rounded as it is reported.
            assert pct.value == pytest.approx(ngsp(ifcc.value), abs=0.05 + 0.0915 * 0.5 + 1e-9)
            assert ifcc.value >= CFG["floor"]
    assert seen > 400


@pytest.mark.parametrize("born,band_mean", [(2014, 58), (2009, 62), (2005, 66)])
def test_the_level_is_that_of_the_childs_age(person: Person, born: int, band_mean: int) -> None:
    """Under 10, at 10 to 14 and at 15 to 17: a history that begins after the band's first
    birthday and ends before its last."""
    child = replace(person, birth_date=date(born, 6, 1))
    start, end = date(2020, 7, 1), date(2023, 5, 1)
    levels: list[float] = []
    within: list[float] = []
    for seed in range(1500):
        own = [
            _ifcc(e)
            for e in hba1c_episodes(random.Random(seed), child, start, start, end, ZONE, CFG)
        ]
        levels += own
        if len(own) > 1:
            within += [x - mean(own) for x in own]
    ages = [(day - child.birth_date).days / 365.25 for day in (start, end)]
    means = {next(m for a, m in reversed(CFG["mean_by_age"]) if age >= a) for age in ages}
    assert means == {band_mean}  # the whole history lies in the one band
    # The floor lifts the mean a little and trims the spread: a total SD of about 14.
    assert mean(levels) == pytest.approx(band_mean, abs=1.5)
    assert pstdev(levels) == pytest.approx(
        sqrt(CFG["between_sd"] ** 2 + CFG["within_sd"] ** 2), abs=1.5
    )
    # One child's measurements lie closer to each other than children do to one another.
    assert pstdev(within) < CFG["within_sd"] < CFG["between_sd"] < pstdev(levels)


def test_only_a_child_with_type_1_diabetes_has_an_hba1c() -> None:
    spec = CohortSpec(seed=21, patients=3000, child_share=1.0)
    reports = 0
    for r in draw_cohort(spec):
        hba1c = [e for e in r.episodes if e.panels[0].code == "HBA1C"]
        diabetes = [c for c in r.conditions if c.concept == "type_1_diabetes"]
        assert not hba1c or diabetes
        for e in hba1c:
            reports += 1
            assert diabetes[0].onset <= e.collected.date() < spec.as_of
            assert e.id.startswith(f"{r.person.id}-H")
        assert len({e.id for e in r.episodes}) == len(r.episodes)
    assert reports > 3
