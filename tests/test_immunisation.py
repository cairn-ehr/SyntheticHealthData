from __future__ import annotations

import random
from collections import Counter
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.immunisation import (
    draw_immunisations,
    due,
    fully_immunised,
    next_due,
)
from synthetichealthdata.cohort.model import Immunisation
from synthetichealthdata.cohort.simulate import ZONES
from synthetichealthdata.cohort.workdays import is_working_day

rows = childdata.schedule()
cfg = childdata.parameters()["immunisation"]


def test_the_schedule_is_whole() -> None:
    for row in rows:
        assert row["brands"] and sum(row["brands"].values()) == pytest.approx(1.0)
        assert "from" not in row or "until" not in row or row["from"] < row["until"]
    # At every date from 2008, each (vaccine, dose, who, state) has at most one row in force.
    for day in (date(y, m, 15) for y in range(2008, 2027) for m in (1, 7)):
        for state in ZONES:
            for indigenous in (True, False):
                due_then = [
                    (r["vaccine"], r["dose"])
                    for r in due(day, indigenous, state, day + timedelta(days=7000), rows)
                ]
                assert len(due_then) == len(set(due_then))


def test_a_dose_follows_the_schedule_of_the_day_it_was_due() -> None:
    def brand_at_2_months(birth: date) -> set[str]:
        return {
            b
            for r in due(birth, False, "NSW", birth + timedelta(days=90), rows)
            if r["vaccine"].startswith("pneumococcal")
            for b in r["brands"]
        }

    old, middle, new = (brand_at_2_months(date(y, 3, 1)) for y in (2009, 2018, 2026))
    assert old.isdisjoint(middle) and middle.isdisjoint(new)  # 7-valent, 13-valent, 20-valent

    def at_12(birth: date) -> set[str]:
        return {r["vaccine"] for r in due(birth, False, "NSW", birth + timedelta(days=400), rows)}

    assert "meningococcal_acwy" in at_12(date(2019, 1, 1))
    assert "meningococcal_acwy" not in at_12(date(2012, 1, 1))

    def extra(ind: bool) -> set[str]:
        return {r["vaccine"] for r in due(date(2022, 1, 1), ind, "NT", date(2026, 1, 1), rows)}

    assert extra(True) > extra(False)


def test_the_whole_history_is_there_whatever_the_length_of_the_cohorts() -> None:
    birth, end = date(2010, 5, 20), date(2026, 11, 1)

    def history(start: date) -> tuple[Immunisation, ...]:
        return draw_immunisations(random.Random(5), birth, False, "VIC", start, end, cfg, rows)[0]

    short, long = history(date(2026, 5, 1)), history(date(2006, 1, 1))
    assert [(i.given, i.vaccine, i.dose, i.brand, i.setting) for i in short] == [
        (i.given, i.vaccine, i.dose, i.brand, i.setting) for i in long
    ]
    assert min(i.given for i in long) >= birth and max(i.given for i in long) <= end
    for i in short:
        assert (i.batch is not None) == (i.setting == "practice" and i.given >= date(2026, 5, 1))
    assert list(short) == sorted(short, key=lambda i: i.given)


def test_coverage_is_what_the_register_reports() -> None:
    rng, end = random.Random(9), date(2026, 11, 1)
    for months, key in ((12, "at_12_months"), (24, "at_24_months"), (60, "at_60_months")):
        births = [
            end - timedelta(days=rng.randint(months * 31 + 100, months * 31 + 700))
            for _ in range(3000)
        ]
        full = sum(
            fully_immunised(
                draw_immunisations(rng, b, False, "NSW", b, end, cfg, rows)[0],
                b,
                False,
                "NSW",
                months,
                rows,
            )
            for b in births
        )
        assert full / 3000 == pytest.approx(cfg["coverage"][key], abs=0.03)


def test_statuses_and_no_dose_on_a_day_the_practice_is_shut() -> None:
    rng, end, seen = random.Random(2), date(2026, 11, 1), Counter[str]()
    for _ in range(3000):
        entries, status = draw_immunisations(
            rng, date(2021, 2, 28), False, "QLD", date(2023, 11, 1), end, cfg, rows
        )
        seen[status] += 1
        assert (status == "recorded") == bool(entries)
        assert all(is_working_day(i.given) for i in entries if i.setting == "practice")
        assert len({(i.vaccine, i.dose, i.point) for i in entries}) == len(entries)
    assert seen["declined"] and seen["none_recorded"] and seen["recorded"] > 2700


def test_a_newborn_a_leap_day_birth_and_a_cohort_of_long_ago() -> None:
    end = date(2026, 11, 1)
    for birth in (end, end - timedelta(days=3), date(2024, 2, 29)):
        _, status = draw_immunisations(random.Random(1), birth, True, "WA", birth, end, cfg, rows)
        assert status in ("recorded", "none_recorded", "declined")
    old = draw_immunisations(
        random.Random(1),
        date(1998, 4, 2),
        False,
        "TAS",
        date(2012, 6, 1),
        date(2015, 6, 1),
        cfg,
        rows,
    )
    assert old[1] in ("recorded", "none_recorded", "declined")


def test_a_rotavirus_dose_is_never_given_past_its_age_limit_and_the_next_dose_is_named() -> None:
    rng, end = random.Random(3), date(2026, 11, 1)
    limits = {(r["dose"], *r["brands"]): r["max_days"] for r in rows if r["vaccine"] == "rotavirus"}
    for _ in range(500):
        birth = date(2016, 1, 1) + timedelta(days=rng.randint(0, 3000))
        entries, _ = draw_immunisations(rng, birth, False, "SA", birth, end, cfg, rows)
        for i in entries:
            if i.vaccine == "rotavirus":
                assert (i.given - birth).days <= limits[(i.dose, i.brand)]
    birth = date(2026, 1, 10)
    nxt = next_due((), birth, False, "NSW", birth + timedelta(days=130), rows)
    assert nxt is not None and nxt[1] == "6 months"
