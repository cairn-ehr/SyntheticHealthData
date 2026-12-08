"""A child's admissions to a ward from the emergency department: how often each presentation
brings one, the course the ward gives, and how long the child stays.

Pure functions over ed.toml (`ed`, from `childdata.ed()`), ward.toml (`ward`, from
`childdata.ward()`) and child_conditions.toml (`conditions`). The design is
docs/superpowers/specs/2026-12-08-children-admissions-design.md, "The rate" and "The stay"; the
research is "research_notes/Children, November 2026/admissions.md".

A presentation the department also sends home (an ed.toml one) is admitted at the rate its visits
do not end in going home: the same Poisson process as ed_visits.presentation_rate, with the same
weights, age spans, conditions and open shares, taken x (1 - home) where 4c takes x home. So home
and admitted together come as often as the presentation's weight says. The newborn's fever is
ward.toml's alone, with `home` 0: every one is admitted.

`draw_stays` draws the stays themselves, by "Routes and days" in the design: straight there
(route 1) or sent by the GP the same day (route 2), the newborn among them.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import MONTH_DAYS, _years, band_of
from synthetichealthdata.cohort.ed_visits import (
    _LAST_MONTH,
    _band_average,
    _birthday,
    _five_minutes,
    _open_on,
    band_rate,
    busy_days,
    open_share,
)
from synthetichealthdata.cohort.model import Clinician, PatientRecord
from synthetichealthdata.cohort.visits import _poisson
from synthetichealthdata.cohort.workdays import is_working_day


def admission_rate(
    key: str,
    years: int,
    sex: str,
    ed: dict[str, Any],
    ward: dict[str, Any],
    conditions: dict[str, Any],
) -> float:
    """Admissions a year for presentation `key` for a child of `years` and `sex`.

    `key` is a key of ward.toml's [presentations]. Its weights, age span (`months` or `days`),
    `condition` and `home` are ed.toml's where ed.toml has it, else ward.toml's own (the
    newborn's fever). The rate is the one ed_visits.presentation_rate draws, before its x `home`:
    unrestricted, the child's own rate x weight / 100; restricted by age or condition, the band's
    average rate x weight / 100 / `open_share`. Then x (1 - `home`), the share admitted.

    0 where the band gives it no weight (or it has none: the infant whose pneumonia is not
    settling comes only from the GP's review, route 4), and 0 in a year of age its span does not
    reach, so that the newborn's fever comes only in the first year. Whether the child has the
    condition on the day is the caller's to check, as the day within the span is.
    """
    p = ed["presentations"].get(key) or ward["presentations"][key]
    band = band_of(years)
    weight = float(p.get("weights", {}).get(band, 0.0))
    if weight == 0 or not _reaches(p, years):
        return 0.0
    share = (1 - float(p["home"])) * weight / 100
    if not {"months", "days", "condition"} & set(p):
        return band_rate(years, sex, ed) * share
    # open_share reads the presentation from its cfg: give it this one, wherever it is from.
    own = {"presentations": {key: p}}
    return _band_average(band, sex, ed) * share / open_share(key, band, sex, own, conditions)


def _reaches(p: dict[str, Any], years: int) -> bool:
    """Whether presentation `p`'s age span ([from, to) in `months`, or `days`) reaches into the
    year of age `years` at all."""
    if "days" in p:
        low, high = (d / MONTH_DAYS for d in p["days"])
    else:
        low, high = p.get("months", [0, _LAST_MONTH])
    return bool(min(high, 12 * years + 12) > max(low, 12 * years))


def draw_course(rng: random.Random, p: dict[str, Any]) -> str:
    """A course key of ward.toml's presentation `p`, drawn by the shares of its [courses], the
    keys in sorted order. It takes exactly one `rng.random()`."""
    keys = sorted(p["courses"])
    return str(rng.choices(keys, [p["courses"][k]["share"] for k in keys])[0])


def stay_hours(rng: random.Random, course: dict[str, Any]) -> float:
    """Hours from arrival in the department to discharge from the ward: a row of the course's
    `stay_hours` ([[from, to, share], ...]) drawn by its share, then an hour drawn evenly within
    it. Two draws, always."""
    rows = course["stay_hours"]
    low, high, _ = rng.choices(rows, [share for _, _, share in rows])[0]
    return rng.uniform(low, high)


@dataclass(frozen=True)
class WardStay:
    """One admission to a ward from the emergency department, for a discharge summary to tell."""

    presentation: str
    """The key of [presentations] in ward.toml."""
    course: str
    """The key of the presentation's [courses]: what the ward found and did."""
    route: str
    """"direct" (straight there), "referred" (sent by the GP), "advised" (on the GP's advice) or
    "review" (sent in from the GP's review)."""
    arrived: datetime
    """Arrival in the department."""
    admitted: datetime
    """Arrival on the ward."""
    discharged: datetime
    triage: int
    """The Australasian Triage Scale category, 1 (most urgent) to 5."""
    hospital: str
    """The hospital's name, formatted with the child's state."""
    gp: Clinician | None
    """Who referred or saw the child (routes 2 to 4); None for route 1."""
    gp_seen: datetime | None
    """The GP visit that sent the child (route 2), or the GP's note the stay follows."""
    follows: str | None
    """Route 3: the id of the GP's first note of the illness (`-ACU-n`); route 4: the review's
    (`-ACU-nR`)."""


def _days(first: datetime, last: datetime) -> set[date]:
    """The calendar days from `first` to `last`, both in."""
    return {first.date() + timedelta(days=k) for k in range((last.date() - first.date()).days + 1)}


def department_days(record: PatientRecord) -> set[date]:
    """The days of the department visits already in the record (4c's summaries, whose facts
    carry `emergency`): every day from arrival to departure."""
    out: set[date] = set()
    for d in record.documents:
        if "emergency" in d.facts:
            e = d.facts["emergency"]
            out |= _days(
                datetime.fromisoformat(e["arrived"]), datetime.fromisoformat(e["departed"])
            )
    return out


def _discharge(arrived: datetime, admitted: datetime, hours: float, w: dict[str, Any]) -> datetime:
    """`hours` after arrival on 5 minutes, at least an hour after reaching the ward, and in the
    day hours (ward.toml's `day_hours`, [from, to)): a discharge drawn before them is moved to
    `morning` that day, one drawn at or after their end to `morning` the next, as the morning
    ward round sends a child home."""
    out = arrived + _five_minutes(hours)
    if out <= admitted:
        out = admitted + timedelta(hours=1)
    low, high = w["day_hours"]
    if low <= out.hour < high:
        return out
    day = out.date() + timedelta(days=out.hour >= high)
    return datetime.combine(day, time(w["morning"]), out.tzinfo)


def draw_stays(
    rng: random.Random,
    record: PatientRecord,
    gps: tuple[Clinician, ...],
    zone: ZoneInfo,
    start: date,
    as_of: date,
    childrens: bool,
    ed: dict[str, Any],
    ward: dict[str, Any],
    conditions: dict[str, Any],
    usual_gp: float,
    acute: dict[str, Any],
) -> tuple[WardStay, ...]:
    """Routes 1 and 2, the newborn among them, oldest first. A stay discharged on or after
    as_of is dropped.

    The hospital is the state's children's hospital if `childrens` (drawn by the caller with
    `childrens_hospital`, as the department did), else the general one.
    For each year of age, from the one `max(start, birth)` falls in to the 18th birthday
    whatever `as_of` is (so that moving it only drops later stays and leaves the stream where it
    was), and each presentation of ward.toml in key order but `pneumonia_not_settling` (route 4
    alone brings it): a Poisson count at `admission_rate` x the year's days / 365.25, and for
    each stay, always and in this order, its day, route (`referred`), triage, course
    (`draw_course`), hours (`stay_hours`), arrival (ed.toml's `arrival` curve, on the quarter
    hour), GP visit (08:00 to 17:45 on the quarter hour, with the child's own GP for `usual_gp`
    of stays), the hours after it (`after_gp_hours`) and the hours to the ward
    (`ward_after_hours`). A referral arrives the hours after the GP visit; the discharge is
    `_discharge`'s. `referred`, `triage`, the age span and condition are ed.toml's for a
    presentation it shares, else ward.toml's own.

    Only then is a stay dropped: before `start`; outside its age span or condition; if a day
    from arrival to discharge has a practice encounter, a department visit already in the record
    (`department_days`) or lies inside an illness the GP manages (`busy_days`), or is a day of a
    stay already kept; or a referral on a day that is not a working day. A stay discharged on or
    after `as_of` is dropped last, so that it still takes its days.
    """
    v, w = ed["visit"], ward["ward"]
    birth = record.person.birth_date
    hospital = w["childrens" if childrens else "general"].format(state=record.person.state)
    if start >= as_of:
        return ()
    encounters, managed = busy_days(record, v["managed_days"])
    closed = encounters | managed | department_days(record)
    others = [g for g in gps if g != record.gp]
    hours = [range(low, high) for low, high, _ in v["arrival"]]
    hour_shares = [share for _, _, share in v["arrival"]]
    end = datetime.combine(as_of, time(), zone)
    keys = sorted(set(ward["presentations"]) - {"pneumonia_not_settling"})
    taken: set[date] = set()
    out: list[WardStay] = []
    for years in range(_years(birth, max(start, birth)), 18):
        first, last = _birthday(birth, years), _birthday(birth, years + 1)
        length = (last - first).days
        for key in keys:
            own = ward["presentations"][key]
            p = ed["presentations"].get(key, own)
            rate = admission_rate(key, years, record.person.sex, ed, ward, conditions)
            for _ in range(_poisson(rng, rate * length / 365.25)):
                day = first + timedelta(days=rng.randrange(length))
                referred = rng.random() < p["referred"]
                triage = rng.choices([c for c, _ in p["triage"]], [s for _, s in p["triage"]])[0]
                course = draw_course(rng, own)
                stay = stay_hours(rng, own["courses"][course])
                hour = rng.choice(rng.choices(hours, hour_shares)[0])
                arrival = datetime.combine(day, time(hour, rng.choice((0, 15, 30, 45))), zone)
                seen = datetime.combine(
                    day, time(rng.randint(8, 17), rng.choice((0, 15, 30, 45))), zone
                )
                gp = record.gp
                if others and rng.random() >= usual_gp:
                    gp = others[rng.randrange(len(others))]
                after = _five_minutes(rng.uniform(*v["after_gp_hours"]))
                to_ward = _five_minutes(rng.uniform(*w["ward_after_hours"]))
                if referred:
                    arrival = seen + after
                discharged = _discharge(arrival, arrival + to_ward, stay, w)
                days = _days(arrival, discharged)
                if (
                    day < start
                    or not _open_on(p, record, day)
                    or days & (closed | taken)
                    or (referred and not is_working_day(day))
                ):
                    continue
                taken |= days
                if discharged >= end:
                    continue
                out.append(
                    WardStay(
                        presentation=key,
                        course=course,
                        route="referred" if referred else "direct",
                        arrived=arrival,
                        admitted=arrival + to_ward,
                        discharged=discharged,
                        triage=triage,
                        hospital=hospital,
                        gp=gp if referred else None,
                        gp_seen=seen if referred else None,
                        follows=None,
                    )
                )
    return tuple(sorted(out, key=lambda x: x.arrived))
