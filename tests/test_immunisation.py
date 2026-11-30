from __future__ import annotations

import random
from collections import Counter
from datetime import date, timedelta
from itertools import pairwise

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
    # For births every ten days from 1995, each (vaccine, dose) is due at most once, and no dose of
    # a series is due without the series' earlier doses (no lone later dose where a program begins).
    for day in (date(1995, 1, 1) + timedelta(days=10 * k) for k in range(32 * 37)):
        for state in ZONES:
            for indigenous in (True, False):
                rs = due(day, indigenous, state, day + timedelta(days=7000), rows)
                due_then = [(r["vaccine"], r["dose"]) for r in rs]
                assert len(due_then) == len(set(due_then)), (day, state, indigenous)
                have = {(s, r["dose"]) for r in rs for s in _series(r["vaccine"])}
                for r in rs:
                    for s in _series(r["vaccine"]):
                        missing = [k for k in range(1, r["dose"]) if (s, k) not in have]
                        assert not missing, (day, state, indigenous, r["vaccine"], r["dose"])


def _series(vaccine: str) -> tuple[str, ...]:
    """The series a dose counts in: the hexavalent vaccine is DTP and Hib doses 1-3, the
    18-month and 4-year doses continue DTP, the 12- or 18-month Hib continues Hib, and conjugate
    pneumococcal vaccines of every valency are one series."""
    named = {
        "dtpa_hepb_ipv_hib": ("dtp", "hib"),
        "dtpa_ipv": ("dtp",),
        "dtpa": ("dtp",),
        "hib_hepb": ("hib",),
        "hib": ("hib",),
    }
    if vaccine.startswith("pneumococcal_") and vaccine != "pneumococcal_23":
        return ("pcv",)
    return named.get(vaccine, (vaccine,))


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


def _drawn_children(seed: int, n: int) -> list[tuple[date, bool, str, tuple[Immunisation, ...]]]:
    rng, end, out = random.Random(seed), date(2026, 11, 1), []
    for _ in range(n):
        birth = date(2009, 1, 1) + timedelta(days=rng.randint(0, 6000))
        indigenous, state = rng.random() < 0.5, rng.choice(sorted(ZONES))
        entries, _ = draw_immunisations(rng, birth, indigenous, state, birth, end, cfg, rows)
        out.append((birth, indigenous, state, entries))
    return out


def test_doses_come_in_order_and_at_least_four_weeks_apart() -> None:
    for birth, indigenous, state, entries in _drawn_children(4, 3000):
        series: dict[str, list[Immunisation]] = {}
        for i in entries:
            series.setdefault(i.point if i.vaccine == "influenza" else i.vaccine, []).append(i)
        for doses in series.values():
            doses.sort(key=lambda i: i.given)
            for a, b in pairwise(doses):
                assert a.dose < b.dose and (b.given - a.given).days >= 28, (birth, state, a, b)
        rota = sorted(i.dose for i in entries if i.vaccine == "rotavirus")
        assert rota == list(range(1, len(rota) + 1)), (birth, state, rota)
        when = {
            (r["vaccine"], r["dose"], r["point"]): r["due"]
            for r in due(birth, indigenous, state, date(2026, 11, 1), rows)
        }
        # School programs keep their own order: a school dose is not held back by a late visit.
        for school in (True, False):
            scheduled = sorted(
                (when[(i.vaccine, i.dose, i.point)], i.given)
                for i in entries
                if i.vaccine != "influenza" and (i.setting == "school") == school
            )
            assert [g for _, g in scheduled] == sorted(g for _, g in scheduled), (birth, state)


def test_a_child_s_visits_for_immunisation_are_at_least_four_weeks_apart() -> None:
    # Influenza is given with a schedule visit near it, not ten days before or after one; but not
    # at a visit before the child is old enough for it (3 pairs in these 3,000 children).
    youngest, residual = childdata.influenza()["ages_days"][0], 0
    for birth, _, state, entries in _drawn_children(14, 3000):
        days = sorted({i.given for i in entries if i.setting in ("practice", "other_provider")})
        for a, b in pairwise(days):
            if (a - birth).days < youngest:
                residual += (b - a).days < 28
                continue
            assert (b - a).days >= 28, (birth, state, a, b)
    assert residual < 10


def test_a_school_dose_is_given_in_the_school_year_it_is_due() -> None:
    # A dose falling in the summer holidays (10 December to 31 January, 53 days) is moved to the
    # first working day of February (at most 3 days on) and as many days on as it was into them.
    seen, holidays = 0, 53 + 3 + 2
    for birth, indigenous, state, entries in _drawn_children(6, 3000):
        when = {
            (r["vaccine"], r["dose"], r["point"]): r["due"]
            for r in due(birth, indigenous, state, date(2026, 11, 1), rows)
        }
        for i in entries:
            if i.setting == "school":
                seen += 1
                late = (i.given - when[(i.vaccine, i.dose, i.point)]).days
                assert 0 <= late <= cfg["school_spread_days"] + holidays, (birth, i)
                assert not (i.given.month == 1 or (i.given.month, i.given.day) >= (12, 10)), i
    assert seen > 500


def test_a_course_keeps_its_brand_where_the_schedule_allows_it() -> None:
    kept = 0
    for birth, indigenous, state, entries in _drawn_children(15, 3000):
        brands = {
            (r["vaccine"], r["dose"], r["point"]): r["brands"]
            for r in due(birth, indigenous, state, date(2026, 11, 1), rows)
        }
        course = [i for i in entries if i.vaccine == "dtpa_hepb_ipv_hib"]
        for a, b in pairwise(course):
            if a.brand in brands[(b.vaccine, b.dose, b.point)]:
                kept += 1
                assert b.brand == a.brand, (birth, state, a, b)
    assert kept > 1000


def test_on_time_doses_are_as_the_register_reports() -> None:
    rng, end = random.Random(21), date(2026, 11, 1)
    on_time = Counter[str]()
    for _ in range(3000):
        birth = end - timedelta(days=rng.randint(31 * 13 + 100, 31 * 13 + 700))
        for i in draw_immunisations(rng, birth, False, "NSW", birth, end, cfg, rows)[0]:
            late = (i.given - birth).days - {"4 months": 122, "12 months": 365}.get(i.point, 0)
            if (i.vaccine, i.dose) == ("dtpa_hepb_ipv_hib", 2) and late <= 30:
                on_time["dtp_dose_2"] += 1
            if (i.vaccine, i.dose) == ("mmr", 1) and late <= 30:
                on_time["mmr_dose_1"] += 1
    for key, share in cfg["timeliness"].items():
        assert on_time[key] / 3000 == pytest.approx(share, abs=0.05), key


def test_the_injections_of_one_visit_alternate_sides() -> None:
    rng, end, visits = random.Random(13), date(2026, 11, 1), 0
    for _ in range(400):
        birth = end - timedelta(days=rng.randint(30, 6000))
        entries = draw_immunisations(rng, birth, False, "NSW", birth, end, cfg, rows)[0]
        sides = Counter[tuple[date, str]](
            (i.given, i.site.split()[0]) for i in entries if i.site is not None
        )
        for day in {d for d, _ in sides}:
            visits += 1
            assert abs(sides[(day, "left")] - sides[(day, "right")]) <= 1
    assert visits > 500
