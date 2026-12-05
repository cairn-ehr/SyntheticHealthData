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
    outstanding,
)
from synthetichealthdata.cohort.model import Immunisation
from synthetichealthdata.cohort.spec import ZONES
from synthetichealthdata.cohort.workdays import is_working_day

rows = childdata.schedule()
cfg = childdata.parameters()["immunisation"]


def test_the_schedule_is_whole() -> None:
    known = {"vaccine", "label", "dose", "point", "due_days", "brands", "from", "until", "who",
             "states", "setting", "oral", "max_days", "register"}  # fmt: skip
    for row in rows:
        assert row["brands"] and sum(row["brands"].values()) == pytest.approx(1.0)
        assert "from" not in row or "until" not in row or row["from"] < row["until"]
        # A misspelt key or value is not refused when a dose is drawn: it is read as its default,
        # and a dose for some children becomes a dose for all.
        assert set(row) <= known, row
        assert row["dose"] >= 1 and row["due_days"] >= 0
        assert row.get("who", "indigenous") in ("indigenous", "non_indigenous"), row
        assert row.get("setting", "school") in ("school", "hospital"), row
        assert set(row.get("states", ())) <= set(ZONES), row
        assert set(row.get("register", ())) <= {12, 24, 60}, row
        assert ("oral" in row) == ("max_days" in row), row
    flu = childdata.influenza()
    for season in flu["brands"].values():
        assert sum(season.values()) == pytest.approx(1.0)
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


def test_a_later_dose_of_a_course_stands_for_an_earlier_one_of_another_vaccine() -> None:
    # A child given only the 4-year DTPa-IPV. The 18-month DTPa is not outstanding: a later dose of
    # the DTP course stands for it. The 6-month hexavalent dose is: its hepatitis B and its Hib are
    # not given by any later dose.
    birth = date(2021, 3, 1)
    on = birth + timedelta(days=1500)
    row = next(r for r in due(birth, False, "NSW", on, rows) if r["vaccine"] == "dtpa_ipv")
    given = Immunisation(
        given=row["due"],
        vaccine="dtpa_ipv",
        label=row["label"],
        dose=row["dose"],
        point=row["point"],
        brand=next(iter(row["brands"])),
        setting="practice",
    )
    owed = {(r["vaccine"], r["dose"]) for r in outstanding((given,), birth, False, "NSW", on, rows)}
    assert row["dose"] == 5 and ("dtpa", 4) not in owed
    assert {("dtpa_hepb_ipv_hib", 3), ("hib", 4), ("mmr", 1)} <= owed


def test_influenza_is_given_in_its_ages_and_twice_in_the_first_season_only() -> None:
    flu = childdata.influenza()
    youngest, oldest = flu["ages_days"]
    near, seen, twice = cfg["influenza_with_schedule_days"], 0, 0
    for birth, _, _, entries in _drawn_children(23, 3000):
        seasons: dict[str, list[Immunisation]] = {}
        for i in entries:
            if i.vaccine == "influenza":
                seen += 1
                seasons.setdefault(i.point, []).append(i)
                # A dose given with a schedule visit may fall that many days after the season.
                assert youngest <= (i.given - birth).days < oldest + near, (birth, i)
        for n, doses in enumerate(seasons.values()):
            assert [i.dose for i in doses] in ([1], [1, 2]), (birth, doses)
            if len(doses) == 2:
                twice += 1
                year = int(doses[0].point.split()[1])
                limit = flu["two_doses_under_days"][
                    max(k for k in flu["two_doses_under_days"] if int(k) <= year)
                ]
                assert n == 0 and (doses[0].given - birth).days < limit, (birth, doses)
                assert (doses[1].given - doses[0].given).days >= 28
    assert seen > 1000 and twice > 100


def test_no_dose_is_dated_after_the_day_the_cohort_is_drawn() -> None:
    # In the influenza season, and at an age when schedule doses are falling due.
    rng, end, flu = random.Random(31), date(2026, 5, 15), 0
    for _ in range(2000):
        birth = end - timedelta(days=rng.randint(0, 1800))
        entries = draw_immunisations(rng, birth, False, "NSW", birth, end, cfg, rows)[0]
        assert all(birth <= i.given <= end for i in entries), birth
        flu += sum(i.point == "influenza 2026" for i in entries)
    assert flu > 50


END = date(2026, 11, 1)


def _seasons(entries: tuple[Immunisation, ...]) -> dict[int, list[Immunisation]]:
    """A child's influenza doses by season year."""
    out: dict[int, list[Immunisation]] = {}
    for i in entries:
        if i.vaccine == "influenza":
            out.setdefault(int(i.point.split()[1]), []).append(i)
    return out


def _at_risk(seed: int, n: int, first_birth: date, risks: list, span: int = 1825):  # type: ignore[no-untyped-def, type-arg]
    """(birth, influenza doses by season) of the children who take vaccines among `n` born
    within `span` days of `first_birth` and drawn with `risks`."""
    rng, out = random.Random(seed), []
    for _ in range(n):
        birth = first_birth + timedelta(days=rng.randrange(span))
        entries, _ = draw_immunisations(rng, birth, False, "NSW", birth, END, cfg, rows, risks)
        if entries:  # a child of the kind with no dose at all takes none for a risk either
            out.append((birth, _seasons(entries)))
    return out


def test_a_child_at_risk_is_offered_influenza_at_any_age() -> None:
    """Children of 3 to 8 in 2020, medically at risk from then: a dose in 0.6 of the seasons
    since, whatever their age; two doses only in the first season and under 9 years."""
    flu = childdata.influenza()
    under_9 = flu["two_doses_under_days_at_risk"]["2015"]
    children = _at_risk(41, 3000, date(2012, 1, 1), [(date(2020, 1, 1), None, 0.6)])
    given = past_five = 0
    for birth, seasons in children:
        for n, (year, doses) in enumerate(sorted(seasons.items())):
            age = (doses[0].given - birth).days
            if year < 2020:  # not yet at risk: the routine doses, to under 5 years
                assert age < flu["ages_days"][1] + cfg["influenza_with_schedule_days"]
                continue
            given += 1
            past_five += age >= flu["ages_days"][1]
            first = n == 0 and age < under_9
            assert [i.dose for i in doses] == ([1, 2] if first else [1]), (birth, doses)
    offered = 7 * len(children)  # the seasons 2020 to 2026
    assert given / offered == pytest.approx(0.6, abs=3 * (0.6 * 0.4 / offered) ** 0.5)
    assert past_five > 5000


def test_at_risk_two_doses_stay_the_rule_under_nine_in_2026() -> None:
    """From 2026 a healthy child has two doses in a first season only under 2 years; a child
    with a risk condition still under 9 (immunisation.toml, `two_doses_under_days_at_risk`)."""
    twice = 0
    for _, seasons in _at_risk(7, 400, date(2019, 6, 1), [(date(2026, 1, 1), None, 1.0)], 300):
        assert 2026 in seasons
        if list(seasons) == [2026]:
            twice += 1
            assert [i.dose for i in seasons[2026]] == [1, 2]
    assert twice > 50


def test_a_risk_changes_nothing_else() -> None:
    """The same child with and without a risk has the same doses but for influenza."""
    risk = [(date(2015, 1, 1), None, 0.9)]
    for seed in range(60):
        birth = date(2010, 1, 1) + timedelta(days=97 * seed)
        args = (birth, False, "VIC", birth, END, cfg, rows)
        plain = draw_immunisations(random.Random(seed), *args)
        risky = draw_immunisations(random.Random(seed), *args, risk)
        assert [i for i in plain[0] if i.vaccine != "influenza"] == [
            i for i in risky[0] if i.vaccine != "influenza"
        ]
        assert plain[1] == risky[1]


def test_a_risk_must_be_open_when_the_season_opens() -> None:
    """A condition diagnosed after the season opened waits for the next season, and one that
    ended before it brings no dose. The uptake of 1.0 makes every season at risk certain."""
    born = date(2017, 1, 1)  # 7 years old in the 2024 season
    late = _at_risk(3, 200, born, [(date(2024, 5, 1), None, 1.0)], 60)
    over = _at_risk(3, 200, born, [(date(2020, 1, 1), date(2023, 12, 31), 1.0)], 60)
    assert len(late) > 150 and len(over) > 150
    for _, seasons in late:
        assert 2024 not in seasons and 2025 in seasons and 2026 in seasons
    for _, seasons in over:
        assert 2023 in seasons and not {2024, 2025, 2026} & set(seasons)
    # The days themselves: a risk that begins on the day the season opens counts, and one
    # that ends on it does not.
    opens, before = date(2024, 4, 1), date(2020, 1, 1)
    for risk, counts in (
        ((opens, None, 1.0), True),
        ((before, opens, 1.0), False),
        ((before, opens + timedelta(days=1), 1.0), True),
    ):
        drawn = _at_risk(3, 50, born, [risk], 60)
        assert drawn and all((2024 in seasons) == counts for _, seasons in drawn), risk
    # Of two risks at once, the higher uptake.
    both = _at_risk(3, 50, born, [(before, None, 0.05), (before, None, 1.0)], 60)
    assert both and all({2024, 2025, 2026} <= set(seasons) for _, seasons in both)


def test_a_dose_at_risk_is_not_brought_forward_to_before_the_risk() -> None:
    """A dose joins a schedule visit within four weeks of it, but not one before the child was
    at risk: here the 4-year visit of March 2024, with a risk that begins on the 31st."""
    began = date(2024, 3, 31)
    children = _at_risk(5, 300, date(2020, 3, 5), [(began, None, 1.0)], 20)
    assert len(children) > 200 and all(s[2024][0].given >= began for _, s in children)


def test_under_five_the_higher_uptake_is_offered_once() -> None:
    """A child at risk and under 5 is offered the season's dose once, at the higher uptake."""
    risk = [(date(2021, 1, 1), None, 1.0)]
    for birth, seasons in _at_risk(9, 200, date(2021, 3, 1), risk, 30):
        # Six months old only after the 2021 season; then every season, once.
        assert sorted(seasons) == [2022, 2023, 2024, 2025, 2026], birth
        assert [[i.dose for i in doses] for doses in seasons.values()] == [[1, 2], *[[1]] * 4]


def test_a_risk_with_a_low_uptake_does_not_lower_the_routine_one() -> None:
    """Under 5 the uptake is the higher of the routine one and the risk's."""
    children = _at_risk(13, 3000, date(2022, 7, 1), [(date(2022, 1, 1), None, 0.05)], 300)
    given = sum(year in seasons for _, seasons in children for year in (2024, 2025, 2026))
    routine, offered = cfg["influenza_uptake"], 3 * len(children)
    assert given / offered == pytest.approx(
        routine, abs=3 * (routine * (1 - routine) / offered) ** 0.5
    )


def test_a_child_at_risk_who_turns_five_in_the_season_has_the_whole_season() -> None:
    """The routine window closes on the fifth birthday; a child at risk has to the season's end."""
    risk = [(date(2025, 1, 1), None, 1.0)]
    children = _at_risk(17, 300, date(2021, 4, 5), risk, 20)  # five in April 2026
    late = sum((s[2026][0].given - birth).days >= 1826 + 28 for birth, s in children)
    assert all(2026 in s for _, s in children) and late > len(children) / 3
