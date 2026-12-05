"""A child's immunisations since birth, each dose under the schedule of the day it fell due.

The schedule is the dated table of immunisation.toml (`childdata.schedule()`): a row applies to
doses due in [from, until). A child is one kind for life: on time, late, partial (some doses never
given) or none. The doses of one schedule point are given together, on a working day after a
log-normal delay; a school dose within `school_spread_days` of the day it is due, whatever the
child's lateness, and one falling in the summer holidays in the first term after them. A course
keeps its first brand where the schedule allows it. Influenza is drawn in its season, from 6
months to under 5 years for every child and at any age for one medically at risk (`Risk`: severe
asthma, type 1 diabetes), and given at a schedule visit within four weeks of that day if there is
one. A practice dose given within the history carries a batch and a site; one given before it is a
register entry with less detail. The knobs are [immunisation] in children.toml; the research is in
"research_notes/Children, November 2026/immunisation.md".

Every random number a dose needs is drawn whether or not it is used, so that the history's start
changes the detail of the entries only, never which doses there are or when.
"""

from __future__ import annotations

import math
import random
import string
from collections.abc import Callable, Sequence
from datetime import date, timedelta
from typing import Any

from synthetichealthdata.cohort.childdata import influenza
from synthetichealthdata.cohort.model import Immunisation
from synthetichealthdata.cohort.workdays import working_day

KINDS = ("on_time", "late", "partial", "none")
Risk = tuple[date, date | None, float]
"""A period in which a child is medically at risk for influenza: its first day, the day it ends
(None while it lasts), and the share given the vaccine in a season
(`child_conditions.influenza_risks`)."""
_SITES = ("anterolateral thigh", "deltoid")


def due(
    birth: date, indigenous: bool, state: str, on: date, rows: Sequence[dict[str, Any]]
) -> list[dict[str, Any]]:
    """The schedule rows this child was due by `on`, each with its "due" date, oldest first."""
    out = []
    for r in rows:
        who = r.get("who", "all")
        if (who == "indigenous" and not indigenous) or (who == "non_indigenous" and indigenous):
            continue
        if state not in r.get("states", (state,)):
            continue
        day = birth + timedelta(days=r["due_days"])
        if day <= on and r.get("from", day) <= day < r.get("until", date.max):
            out.append({**r, "due": day})
    return sorted(out, key=lambda r: r["due"])


def _pick(u: float, weights: dict[str, float]) -> str:
    for name, share in weights.items():
        u -= share
        if u < 0:
            return name
    return name  # rounding: the last


def _batch(rng: random.Random) -> str:
    """Two capital letters and four digits: never a real batch number."""
    letters = "".join(rng.choice(string.ascii_uppercase) for _ in range(2))
    return f"{letters}{rng.randrange(10000):04d}"


def _site(given: date, birth: date, left: bool, oral: bool) -> str | None:
    if oral:
        return None
    muscle = _SITES[0] if (given - birth).days < 365 else _SITES[1]
    return f"{'left' if left else 'right'} {muscle}"


def _in_term(day: date) -> date:
    """A school visit dated in the summer holidays, 10 December to 31 January (a judgement: the
    states' holidays fall within it), moved as far into the school year: to the first working day
    of February and as many days on as it was into the holidays."""
    start = date(day.year - (day.month == 1), 12, 10)
    if not start <= day <= date(start.year + 1, 1, 31):
        return day
    return working_day(working_day(date(start.year + 1, 2, 1)) + (day - start))


def _lapsed(r: dict[str, Any], age_days: int, given: set[tuple[str, int]]) -> bool:
    """An oral rotavirus dose (a row with `max_days`) is not given past its age limit, and its
    course is not continued once a dose is missed."""
    return "max_days" in r and (
        age_days > r["max_days"] or any((r["vaccine"], d) not in given for d in range(1, r["dose"]))
    )


def _in_force(table: dict[str, Any], year: int) -> Any:
    """The entry of `table` (keyed by season year as text) in force in `year`."""
    return table[max(k for k in table if int(k) <= year)]


def draw_immunisations(
    rng: random.Random,
    birth: date,
    indigenous: bool,
    state: str,
    history_start: date,
    end: date,
    cfg: dict[str, Any],
    rows: Sequence[dict[str, Any]],
    risks: Sequence[Risk] = (),
) -> tuple[tuple[Immunisation, ...], str]:
    """The child's doses given by `end`, oldest first, and the status of their record. `risks`
    are the periods in which the child is medically at risk for influenza."""
    kind = _pick(rng.random(), cfg["kinds"])
    declined = rng.random() < cfg["declined_of_none"]
    elsewhere = rng.random() < cfg["elsewhere"][state]
    median, sigma = (0, 0) if kind == "none" else cfg["delay_days"][kind]
    # A late child is late throughout: one lateness for life, a little more at each point.
    lateness = math.exp(sigma * rng.gauss(0, 1))
    practice = "other_provider" if elsewhere else "practice"
    entries: list[Immunisation] = []
    shots: dict[date, tuple[bool, int]] = {}  # each day's first side, and injections so far

    def add(
        r: dict[str, Any], given: date, setting: str, brand: str, batch: str, left: bool
    ) -> None:
        detail = setting == "practice" and given >= history_start
        if not r.get("oral", False):
            # The injections of one visit alternate sides, the first as drawn.
            first, n = shots.get(given, (left, 0))
            left, shots[given] = first != (n % 2 == 1), (first, n + 1)
        entries.append(
            Immunisation(
                given=given,
                vaccine=r["vaccine"],
                label=r["label"],
                dose=r["dose"],
                point=r["point"],
                brand=brand,
                setting=setting,
                batch=batch if detail else None,
                site=_site(given, birth, left, r.get("oral", False)) if detail else None,
            )
        )

    visits: dict[tuple[str, date], date] = {}
    last: dict[bool, date] = {}  # the last visit, at school and elsewhere
    given_doses: set[tuple[str, int]] = set()
    chosen: dict[str, str] = {}  # the brand of each vaccine's latest dose
    for r in due(birth, indigenous, state, end, rows):
        group = (r["point"], r["due"])
        if group not in visits:
            z, school = rng.gauss(0, 1), r.get("setting") == "school"
            if school:
                # At school soon after it is due, whatever the child's lateness.
                spread = cfg["school_spread_days"] * (1 + math.erf(z / math.sqrt(2))) / 2
                visit = working_day(r["due"] + timedelta(days=round(spread)))
            elif r.get("setting") == "hospital":
                visit = r["due"]
            else:
                years = r["due_days"] / 365.25
                delay = median * (1 + cfg["delay_growth"] * years) * lateness
                delay *= math.exp(cfg["point_sigma"] * z)
                visit = working_day(r["due"] + timedelta(days=round(delay)))
            if school in last:
                # Points come in schedule order, each at least four weeks after the one before.
                visit = max(visit, working_day(last[school] + timedelta(days=28)))
            if school:
                visit = _in_term(visit)
            visits[group] = last[school] = visit
        given_u, recorded_u = rng.random(), rng.random()
        brand, batch, left = _pick(rng.random(), r["brands"]), _batch(rng), rng.random() < 0.5
        setting, given = r.get("setting", "practice"), visits[group]
        if setting == "hospital":
            wanted = given_u < cfg["birth_dose"]
        else:
            wanted = not (kind == "partial" and given_u < cfg["skip"]["partial"])
        if setting == "school":
            wanted = wanted and recorded_u < cfg["school_recorded"]
        if _lapsed(r, (given - birth).days, given_doses):
            wanted = False
        if kind == "none" or not wanted or given > end:
            continue
        # A course keeps the brand it began with where the row offers it.
        if chosen.get(r["vaccine"]) in r["brands"]:
            brand = chosen[r["vaccine"]]
        chosen[r["vaccine"]] = brand
        given_doses.add((r["vaccine"], r["dose"]))
        add(r, given, practice if setting == "practice" else setting, brand, batch, left)

    own = sorted({i.given for i in entries if i.setting == practice})
    _draw_influenza(rng, birth, end, cfg, kind != "none", practice, add, own, risks)
    entries.sort(key=lambda i: (i.given, i.vaccine, i.dose))
    if kind == "none":
        return (), "declined" if declined else "none_recorded"
    return tuple(entries), "recorded" if entries else "none_recorded"


def _draw_influenza(
    rng: random.Random,
    birth: date,
    end: date,
    cfg: dict[str, Any],
    takes: bool,
    setting: str,
    add: Callable[..., None],
    visits: Sequence[date],
    risks: Sequence[Risk],
) -> None:
    """Yearly influenza from 6 months to under 5 years: two doses in a child's first season while
    young enough, then one. A dose falling within `influenza_with_schedule_days` of one of
    `visits` (the days of the child's schedule doses in its own setting) is given at the nearest,
    as a nurse gives what is due at the one visit.

    A child medically at risk (`risks`) on the day their season opens is offered the dose at any
    age, to the season's end: at the higher of the routine uptake (under 5) and the risk's, and
    twice in a first season under the age of `two_doses_under_days_at_risk`. A risk that begins
    after the season opened waits for the next season, and the dose is not brought forward to a
    schedule visit before the child was at risk."""
    flu = influenza()
    first, last = flu["months"]
    youngest, oldest = flu["ages_days"]
    vaccinated_before = False

    def with_schedule(day: date, earliest: date) -> date:
        near = [
            v
            for v in visits
            if abs((v - day).days) <= cfg["influenza_with_schedule_days"]
            and (v - birth).days >= youngest
            and earliest <= v <= end
        ]
        return min(near, key=lambda v: (abs((v - day).days), v), default=day)

    for year in range(flu["from"].year, end.year + 1):
        opens = max(date(year, first, 1), birth + timedelta(days=youngest))
        season_end = date(year, last + 1, 1) - timedelta(days=1)
        closes = min(season_end, birth + timedelta(days=oldest - 1))
        uptake = cfg["influenza_uptake"] if opens <= closes else 0.0
        # The first day and the uptake of each risk the child is under when their season opens.
        at_risk = [
            (start, share)
            for start, until, share in risks
            if start <= opens and (until is None or until > opens)
        ]
        since = min((start for start, _ in at_risk), default=date.min)
        if at_risk and opens <= season_end:
            closes, uptake = season_end, max(uptake, *(share for _, share in at_risk))
        if opens > closes:
            continue
        u, offset_u, brand_u = rng.random(), rng.random(), rng.random()
        batches, sides = (_batch(rng), _batch(rng)), (rng.random() < 0.5, rng.random() < 0.5)
        if not takes or u >= uptake:
            continue
        given = working_day(opens + timedelta(days=round(offset_u * (closes - opens).days)))
        given = with_schedule(given, since)
        if given > end:
            continue
        row = {"vaccine": "influenza", "label": "Influenza", "point": f"influenza {year}"}
        brand = _pick(brand_u, _in_force(flu["brands"], year))
        add({**row, "dose": 1}, given, setting, brand, batches[0], sides[0])
        rule = "two_doses_under_days_at_risk" if at_risk else "two_doses_under_days"
        two = (given - birth).days < _in_force(flu[rule], year)
        second = with_schedule(working_day(given + timedelta(days=28)), given + timedelta(days=28))
        if not vaccinated_before and two and second <= end:
            add({**row, "dose": 2}, second, setting, brand, batches[1], sides[1])
        vaccinated_before = True


def fully_immunised(
    entries: Sequence[Immunisation],
    birth: date,
    indigenous: bool,
    state: str,
    months: int,
    rows: Sequence[dict[str, Any]],
) -> bool:
    """Fully vaccinated as the register assesses it (NCIRS, Annual Immunisation Coverage Report
    2024, Methods and Table A2): status "is assessed at 12 months of age (for vaccines due at 4 and
    6 months), 24 months of age (for vaccines due at 6, 12 and 18 months) and 60 months of age (for
    vaccines due at 48 months). Only vaccines given on or before a child's first, second or fifth
    birthday, respectively, are included"; and "If a child's records indicate receipt of the last
    dose of a vaccine that required more than one dose to complete the series, it is assumed that
    earlier vaccines in the sequence were given." The rows a milestone counts list it in
    `register`; a later dose of the same series stands for an earlier one."""
    birthday = _years_on(birth, months // 12)
    given = [(_series(i.vaccine), i.dose) for i in entries if i.given <= birthday]
    return all(
        any(v == _series(r["vaccine"]) and d >= r["dose"] for v, d in given)
        for r in due(birth, indigenous, state, birthday, rows)
        if months in r.get("register", ())
    )


def _series(vaccine: str) -> str:
    """Pneumococcal conjugate vaccines of every valency are one series."""
    return (
        "pcv" if vaccine.startswith("pneumococcal_") and vaccine != "pneumococcal_23" else vaccine
    )


_COURSES = {
    "dtpa_hepb_ipv_hib": ("dtp", "hepb", "ipv", "hib"),
    "dtpa_ipv": ("dtp", "ipv"),
    "dtpa": ("dtp",),
    "hib_hepb": ("hib", "hepb"),
    "hib": ("hib",),
}


def _courses(vaccine: str) -> tuple[str, ...]:
    """The courses a dose counts in. A combined vaccine's dose is one of each of its antigens,
    numbered along courses that run across vaccines: the 18-month DTPa is dose 4 after the
    hexavalent vaccine's three. The hospital's birth dose of hepatitis B and the Hib and
    meningococcal C vaccine (dose 1 of its own) are numbered apart and stay so."""
    return _COURSES.get(vaccine, (_series(vaccine),))


def _years_on(day: date, years: int) -> date:
    try:
        return day.replace(year=day.year + years)
    except ValueError:  # 29 February in a year without one
        return day.replace(year=day.year + years, day=28)


def next_due(
    entries: Sequence[Immunisation],
    birth: date,
    indigenous: bool,
    state: str,
    after: date,
    rows: Sequence[dict[str, Any]],
) -> tuple[date, str] | None:
    """The date and schedule point of the first dose due after `after` not yet given."""
    given = {(i.vaccine, i.dose) for i in entries}
    for r in due(birth, indigenous, state, date.max, rows):
        if r["due"] > after and (r["vaccine"], r["dose"]) not in given:
            return r["due"], r["point"]
    return None


def outstanding(
    entries: Sequence[Immunisation],
    birth: date,
    indigenous: bool,
    state: str,
    on: date,
    rows: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    """The schedule rows due by `on` whose dose is not among `entries` and that the practice would
    still give: not the hospital's birth dose or a school dose, nor a rotavirus dose past its age
    limit or after a missed earlier dose of its course, nor a dose each of whose courses has the
    same or a later dose given (the register's rule, quoted in `fully_immunised`, by antigen). So
    the 18-month DTPa is not outstanding once the 4-year DTPa and polio dose is given, but a
    missed hexavalent dose is, for its hepatitis B, until that too has a later dose."""
    given = {(i.vaccine, i.dose) for i in entries}
    latest: dict[str, int] = {}
    for i in entries:
        for course in _courses(i.vaccine):
            latest[course] = max(latest.get(course, 0), i.dose)
    return [
        r
        for r in due(birth, indigenous, state, on, rows)
        if r.get("setting", "practice") == "practice"
        and (r["vaccine"], r["dose"]) not in given
        and any(latest.get(course, 0) < r["dose"] for course in _courses(r["vaccine"]))
        and not _lapsed(r, (on - birth).days, given)
    ]
