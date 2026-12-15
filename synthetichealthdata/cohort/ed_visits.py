"""A child's emergency department visits: how often each presentation brings a child there.

Pure functions over ed.toml (`cfg`, the whole file, from `childdata.ed()`) and
child_conditions.toml (`conditions`, from `childdata.conditions()`). The design is
docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md, "The rate"; the
research is "research_notes/Children, November 2026/emergency_department.md".

Each presentation is its own Poisson process. An unrestricted one comes at the child's own rate
of all presentations (under 1 and 1-4 apart) x its weight / 100 x the share sent home. One
restricted by age (`months`, `days`) or by a `condition` comes at the band's average rate x its
weight / 100 x home, divided by the share of the band's children it is open to: so it comes as
often over the whole band as its weight says, neither diluted over children who cannot have it
nor raised because the few it is open to are infants, whose rate is the band's highest.

`given_mg` is the dose of a presentation's `given` (or of a `continues` regimen) for a child's
weight and age, for the summary to write.

`draw_ed_visits` draws the visits themselves, by "Routes" in the design: straight there (route 1)
or sent by the GP the same day (route 2). Route 3, on the GP's advice, is read from the GP's notes.
"""

from __future__ import annotations

import random
import re
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import BANDS, MONTH_DAYS, _years, band_of
from synthetichealthdata.cohort.model import Clinician, Document, PatientRecord
from synthetichealthdata.cohort.visits import _poisson
from synthetichealthdata.cohort.workdays import is_working_day

_LAST_MONTH = 18 * 12
"""A child's history ends at 18: the top of the last band, in months."""


def band_rate(years: int, sex: str, cfg: dict[str, Any]) -> float:
    """Visits a child of `years` and `sex` makes to the department in a year, for any
    presentation and whatever its end ([rate] in ed.toml). Under 5 the rate is split at the
    first birthday; from 5 the bands are acute.py's."""
    rates = cfg["rate"][sex]
    if years < 5:
        return float(rates["under_1" if years < 1 else "1-4"])
    return float(rates[band_of(years)])


def _band_average(band: str, sex: str, cfg: dict[str, Any]) -> float:
    """The band's rate of all presentations, each year of age alike: for 0-4, a fifth at the
    rate under 1 and four fifths at that of 1-4."""
    first, last = _band_months(band)
    ages = range(first // 12, last // 12)
    return sum(band_rate(years, sex, cfg) for years in ages) / len(ages)


def _band_months(band: str) -> tuple[int, int]:
    """The ages in months a band of acute.py's `BANDS` spans: "5-9" is 60 to 120."""
    lows = [low * 12 for _, low in BANDS] + [_LAST_MONTH]
    i = [name for name, _ in BANDS].index(band)
    return lows[i], lows[i + 1]


def open_share(
    key: str, band: str, sex: str, cfg: dict[str, Any], conditions: dict[str, Any]
) -> float:
    """The share of a band's children (of `sex`) the presentation `key` is open to: the share of
    the band's months within its age span (`months`, or `days` for an infant), times the band's
    prevalence of its `condition` where it has one. `band` is a band of the weights: a child
    under 1 is in "0-4"."""
    p = cfg["presentations"][key]
    if "days" in p:
        low, high = (d / MONTH_DAYS for d in p["days"])
    else:
        low, high = p.get("months", [0, _LAST_MONTH])
    first, last = _band_months(band)
    share = max(0.0, min(high, last) - max(low, first)) / (last - first)
    if "condition" in p:
        # The condition's prevalence rows are [first year, year after the last, share]; the
        # band's row is the one that starts at its first year.
        rows = conditions["conditions"][p["condition"]]["prevalence"][sex]
        share *= next(value for start, _, value in rows if start * 12 == first)
    return float(share)


def presentation_rate(
    key: str, years: int, sex: str, cfg: dict[str, Any], conditions: dict[str, Any]
) -> float:
    """Visits a year for the presentation `key` that end in going home, for a child of `years`
    and `sex` it is open to (its age span and condition are the caller's to check). Unrestricted:
    the child's own rate x weight / 100 x `home`. Restricted by age or condition: the band's
    average rate x weight / 100 x `home` / `open_share`. 0 where the band gives it no weight."""
    p = cfg["presentations"][key]
    band = band_of(years)
    weight = float(p["weights"].get(band, 0.0))
    if weight == 0:
        return 0.0
    share = float(p["home"]) * weight / 100
    if not {"months", "days", "condition"} & set(p):
        return band_rate(years, sex, cfg) * share
    return _band_average(band, sex, cfg) * share / open_share(key, band, sex, cfg, conditions)


def given_mg(given: dict[str, Any], kg: float, years: int) -> float | None:
    """The milligrams of one dose of `given` (a presentation's `given`, or a regimen of its
    `continues`) for a child of `kg` and `years`: `mg_per_kg` x kg rounded to 0.1 mg, at most
    `max_mg`; or, with `by_weight` ([[from kg, mg], ...], ascending), the dose of the heaviest
    band the child has reached. None where none is given: under `from_years`, or lighter than
    the first band. The summary then writes the department line of `department_young`."""
    if years < given.get("from_years", 0):
        return None
    if "by_weight" in given:
        doses = [float(mg) for least, mg in given["by_weight"] if kg >= least]
        return doses[-1] if doses else None
    return min(round(float(given["mg_per_kg"]) * kg, 1), float(given["max_mg"]))


@dataclass(frozen=True)
class EdVisit:
    """One visit to the emergency department that ends in going home, for a summary to tell."""

    presentation: str
    """The key of [presentations] in ed.toml."""
    route: str
    """"direct" (straight there), "referred" (sent by the GP) or "advised" (on the GP's advice)."""
    arrived: datetime
    departed: datetime
    """On or after the as-of date only for a child the GP sent before it who is still there
    (#96): the GP's visit is told, and no summary yet."""
    triage: int
    """The Australasian Triage Scale category, 1 (most urgent) to 5."""
    hospital: str
    """The department's name, formatted with the child's state."""
    gp: Clinician | None
    """Who referred (route 2) or saw the child (route 3); None for route 1."""
    gp_seen: datetime | None
    """The GP visit: the same day (route 2), or the GP's first note of the illness (route 3)."""
    follows: str | None
    """Route 3: the id of the GP's first note of the illness (`-ACU-n`)."""


_ACU = re.compile(r"-ACU-(\d+)([A-Z]*)$")
"""An acute illness's GP notes: the first `<pid>-ACU-n`, its review `-ACU-nR`, a result
contact `-ACU-nC`, a telephone call `-ACU-nT`."""


def busy_days(record: PatientRecord, managed_days: int) -> tuple[set[date], set[date]]:
    """(days with a GP encounter, days inside an acute illness the GP manages). An encounter is
    any practice visit already in the record; see `managed_by_illness`. A child seen in the
    department on such a day would be in the GP's notes ("Routes", route 1). The record's
    `kept_free` days count as encounter days."""
    encounters = {e.when.date() for e in record.encounters} | record.kept_free
    return encounters, set().union(*managed_by_illness(record, managed_days).values())


def managed_by_illness(record: PatientRecord, managed_days: int) -> dict[str, set[date]]:
    """The days the GP manages each acute illness (its `n` of `-ACU-n`): from its first note to
    `managed_days` after, or to its last later note (review, result contact or call) if later,
    both days in."""
    first: dict[str, date] = {}
    last: dict[str, date] = {}
    for d in record.documents:
        match = _ACU.search(d.id)
        if match is None:
            continue
        n, day = match[1], d.written.date()
        if not match[2]:
            first[n] = day
        last[n] = max(last.get(n, day), day)
    out: dict[str, set[date]] = {}
    for n, day in first.items():
        end = max(day + timedelta(days=managed_days), last[n])
        out[n] = {day + timedelta(days=k) for k in range((end - day).days + 1)}
    return out


def _birthday(birth: date, years: int) -> date:
    """The day a child born on `birth` turns `years`: 1 March for 29 February in a common year,
    as `acute._years` counts it."""
    try:
        return birth.replace(year=birth.year + years)
    except ValueError:
        return date(birth.year + years, 3, 1)


def _open_on(p: dict[str, Any], record: PatientRecord, day: date) -> bool:
    """Whether presentation `p` is open to the child on `day`: within its age span (`days` of
    age, or `months` of age), and with its `condition` current if it has one."""
    age = (day - record.person.birth_date).days
    low, high = p["days"] if "days" in p else (m * MONTH_DAYS for m in p.get("months", [0, 216]))
    if not low <= age < high:
        return False
    if "condition" not in p:
        return True
    return any(c.concept == p["condition"] and c.active_on(day) for c in record.conditions)


def _five_minutes(hours: float) -> timedelta:
    return timedelta(minutes=5 * round(hours * 12))


def childrens_hospital(rng: random.Random, cfg: dict[str, Any]) -> bool:
    """Whether the child goes to the state's children's hospital (else the general one).

    It takes exactly one `rng.random()`: the first draw of the child's "ed" stream, which
    `draw_ed_visits` makes first. The ward, a later step, draws the same answer from a fresh
    "ed" stream, so a child admitted from the department is admitted to the hospital that
    the department named.
    """
    return bool(rng.random() < cfg["visit"]["childrens_hospital"])


def draw_ed_visits(
    rng: random.Random,
    record: PatientRecord,
    gps: tuple[Clinician, ...],
    zone: ZoneInfo,
    start: date,
    as_of: date,
    cfg: dict[str, Any],
    conditions: dict[str, Any],
    usual_gp: float,
    acute: dict[str, Any],
) -> tuple[EdVisit, ...]:
    """Routes 1 and 2, then route 3 (`advised_visits`; `acute` is acute.toml), oldest first.
    A visit departing on or after as_of is dropped, but one the GP sent before it (#96, below).
    Route 3 draws on a stream of its own, seeded by one draw from `rng` after routes 1 and 2, so
    that `rng` is left in the same place whatever `as_of` is (#87).

    The hospital is drawn first, once for the child: the state's children's hospital for
    `childrens_hospital` of children, else the general hospital. Then for each year of age, from
    the one `max(start, birth)` falls in to the 18th birthday whatever `as_of` is (so that moving
    it only drops later visits and leaves the stream where it was), and each presentation in key
    order: a Poisson count at `presentation_rate` x the year's days / 365.25, and for each visit,
    always and in this order, its day, route (`referred`), triage, stay (`stay_hours`), arrival
    (`arrival`'s curve, on the quarter hour), GP visit (08:00 to 17:45 on the quarter hour, with
    the child's own GP for `usual_gp` of visits) and the hours after it (`after_gp_hours`). Only
    then is it dropped: before `start`, outside its age span or condition, on a GP day or inside
    a managed illness (`busy_days`), on a day already taken by a visit, or a referral on a day
    that is not a working day. A stay that runs past midnight is held to its day of departure as
    to its day of arrival, and takes both (#82): a GP's note of that day would not know of the
    summary. A visit that departs on or after `as_of` is dropped last, so that it still takes
    its days. A referral whose GP visit is before `as_of` is kept though the child is still in
    the department then (#96): the GP's visit happened, so `ed_summaries.ed_record` writes it
    and its note, and no summary. It is the last visit: its days are taken, and a later one
    arrives on or after `as_of`.
    """
    v = cfg["visit"]
    birth = record.person.birth_date
    name = v["childrens"] if childrens_hospital(rng, cfg) else v["general"]
    hospital = name.format(state=record.person.state)
    if start >= as_of:
        return ()
    gp_days, managed = busy_days(record, v["managed_days"])
    closed = gp_days | managed
    others = [g for g in gps if g != record.gp]
    hours = [range(low, high) for low, high, _ in v["arrival"]]
    hour_shares = [share for _, _, share in v["arrival"]]
    end = datetime.combine(as_of, time(), zone)
    taken: set[date] = set()
    out: list[EdVisit] = []
    for years in range(_years(birth, max(start, birth)), 18):
        first, last = _birthday(birth, years), _birthday(birth, years + 1)
        length = (last - first).days
        for key in sorted(cfg["presentations"]):
            p = cfg["presentations"][key]
            rate = presentation_rate(key, years, record.person.sex, cfg, conditions)
            for _ in range(_poisson(rng, rate * length / 365.25)):
                day = first + timedelta(days=rng.randrange(length))
                referred = rng.random() < p["referred"]
                triage = rng.choices([c for c, _ in p["triage"]], [s for _, s in p["triage"]])[0]
                stay = _five_minutes(rng.uniform(*p["stay_hours"]))
                hour = rng.choice(rng.choices(hours, hour_shares)[0])
                arrival = datetime.combine(day, time(hour, rng.choice((0, 15, 30, 45))), zone)
                seen = datetime.combine(
                    day, time(rng.randint(8, 17), rng.choice((0, 15, 30, 45))), zone
                )
                after = _five_minutes(rng.uniform(*v["after_gp_hours"]))
                gp = record.gp
                if others and rng.random() >= usual_gp:
                    gp = others[rng.randrange(len(others))]
                arrived = seen + after if referred else arrival
                # The day it arrives and the day it departs: a stay past midnight is checked
                # on both, and takes both (#82).
                days = {day, (arrived + stay).date()}
                if (
                    day < start
                    or days & closed
                    or days & taken
                    or not _open_on(p, record, day)
                    or (referred and not is_working_day(day))
                ):
                    continue
                taken |= days
                if referred:
                    visit = EdVisit(
                        presentation=key,
                        route="referred",
                        arrived=arrived,
                        departed=arrived + stay,
                        triage=triage,
                        hospital=hospital,
                        gp=gp,
                        gp_seen=seen,
                        follows=None,
                    )
                else:
                    visit = EdVisit(
                        presentation=key,
                        route="direct",
                        arrived=arrived,
                        departed=arrived + stay,
                        triage=triage,
                        hospital=hospital,
                        gp=None,
                        gp_seen=None,
                        follows=None,
                    )
                if visit.departed < end or (referred and seen < end):
                    out.append(visit)
    # Seeded whether or not a note is eligible: the summaries are drawn after it on `rng`.
    advised = random.Random(rng.getrandbits(64))
    out += advised_visits(advised, record, zone, as_of, cfg, acute, hospital, taken)
    return tuple(sorted(out, key=lambda x: x.arrived))


def later_notes(record: PatientRecord) -> dict[str, list[datetime]]:
    """When each acute illness's later notes (a review -R, a result contact -C, a call -T, any
    suffix) were written, by the illness's `n` of `-ACU-n`."""
    out: dict[str, list[datetime]] = {}
    for d in record.documents:
        if (m := _ACU.search(d.id)) and m[2]:
            out.setdefault(m[1], []).append(d.written)
    return out


def advised_notes(
    record: PatientRecord, acute: dict[str, Any]
) -> Iterator[tuple[Document, str, str]]:
    """The GP's notes a child may go to the department after on the GP's advice (route 3),
    oldest first: (the note, its illness's `n`, the ed.toml presentation). The ward's route 3
    reads the same notes, so that those who go split between home and admitted as the
    presentation does: a change here moves both.

    Eligible is a first note `<pid>-ACU-n` whose presentation's acute.toml `advice` names the
    emergency department, with `safety_net` true (the plan gave the advice). The ED
    presentation is the GP's, but acute.toml's `asthma_flare` is ed.toml's `asthma`.

    A note whose review was attended (`reviewed`) is given too: the review would know of the
    visit, so the caller drops it, but only after taking its draws. The review may fall after
    the as-of date, so whether the record holds it moves with that date (#86)."""
    for note in sorted(record.documents, key=lambda d: d.written):
        m = _ACU.search(note.id)
        if m is None or m[2] or note.kind != "progress_note":
            continue
        key = note.facts["presentation"]
        if "emergency department" not in acute["presentations"][key]["advice"]:
            continue
        if note.facts["safety_net"]:
            yield note, m[1], {"asthma_flare": "asthma"}.get(key, key)


def reviewed(record: PatientRecord, note: Document) -> bool:
    """Whether the child came back for the review `note` asked for: its review note `-ACU-nR`
    is in the record."""
    return any(d.id == f"{note.id}R" for d in record.documents)


def advised_visits(
    rng: random.Random,
    record: PatientRecord,
    zone: ZoneInfo,
    as_of: date,
    cfg: dict[str, Any],
    acute: dict[str, Any],
    hospital: str,
    taken: set[date],
) -> list[EdVisit]:
    """Route 3: the child goes on the GP's advice after an acute illness ("Routes", route 3).

    For each note `advised_notes` finds eligible, oldest first, always in this order: go
    (`after_advice`), days after the note (1 to 3), triage, stay, arrival hour and minute (as
    route 1). Then it is dropped if not go; if the review was attended (`reviewed`); on or
    after the note's `review_due`; on or before the day of any later note of the illness
    (`-ACU-nC`, `-ACU-nT`, any suffix), which would not know of the visit; on a day with a
    practice encounter, or inside another illness's managed days; on a day in `taken` (a route
    1 or 2 visit's day, or an earlier route 3's), a stay past midnight being held to the day it
    departs as well (#82). One that departs on or after `as_of` is dropped last, still taking
    its days (#100). These visits are not counted against the rate, and apply no age bound or
    condition: the GP has already seen the illness."""
    v = cfg["visit"]
    managed = managed_by_illness(record, v["managed_days"])
    encounters = {e.when.date() for e in record.encounters} | record.kept_free
    hours = [range(low, high) for low, high, _ in v["arrival"]]
    hour_shares = [share for _, _, share in v["arrival"]]
    end = datetime.combine(as_of, time(), zone)
    # The last day of each illness's later notes (any suffix), by its `n`.
    later = {n: max(when).date() for n, when in later_notes(record).items()}
    out: list[EdVisit] = []
    for note, n, key in advised_notes(record, acute):
        p = cfg["presentations"][key]  # KeyError if ed.toml lacks the GP's presentation
        go = rng.random() < v["after_advice"]
        day = note.written.date() + timedelta(days=rng.randint(1, 3))
        triage = rng.choices([c for c, _ in p["triage"]], [s for _, s in p["triage"]])[0]
        stay = _five_minutes(rng.uniform(*p["stay_hours"]))
        hour = rng.choice(rng.choices(hours, hour_shares)[0])
        arrival = datetime.combine(day, time(hour, rng.choice((0, 15, 30, 45))), zone)
        due = note.facts["review_due"]
        elsewhere = set().union(*(s for k, s in managed.items() if k != n))
        days = {day, (arrival + stay).date()}  # a stay past midnight ends on the next day (#82)
        if (
            not go
            or reviewed(record, note)
            or (due and day >= date.fromisoformat(due))
            or day <= later.get(n, date.min)
            or days & encounters
            or days & elsewhere
            or days & taken
        ):
            continue
        taken |= days
        if arrival + stay >= end:
            continue
        out.append(
            EdVisit(
                presentation=key,
                route="advised",
                arrived=arrival,
                departed=arrival + stay,
                triage=triage,
                hospital=hospital,
                gp=note.author,
                gp_seen=note.written,
                follows=note.id,
            )
        )
    return out
