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
(route 1) or sent by the GP the same day (route 2), the newborn among them; then on the GP's
advice after an acute illness (route 3, `advised_stays`) and from the GP's review of a pneumonia
not settling (route 4, `review_stays`), both read from the GP's notes.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import MONTH_DAYS, _years, band_of
from synthetichealthdata.cohort.ed_visits import (
    _ACU,
    _LAST_MONTH,
    _band_average,
    _birthday,
    _five_minutes,
    _open_on,
    advised_notes,
    band_rate,
    busy_days,
    later_notes,
    managed_by_illness,
    open_share,
    reviewed,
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
    """On or after the as-of date only for a child the GP sent before it who is still in
    hospital (#96): the GP's visit is told, and no summary yet."""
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
    carry `emergency`): every day from arrival to departure.

    shortcut: a visit straight there that departs past midnight into the as-of date has no
    summary yet, so its arrival day is not here, and a stay within that one day is kept which a
    later as-of date drops (#86). Pass the days from `draw_ed_visits` if that is ever seen.

    The record's `kept_free` days are among them: the child is in hospital already."""
    out: set[date] = set(record.kept_free)
    for d in record.documents:
        if "emergency" in d.facts:
            e = d.facts["emergency"]
            out |= _days(
                datetime.fromisoformat(e["arrived"]), datetime.fromisoformat(e["departed"])
            )
    return out


def elsewhere(record: PatientRecord) -> list[datetime]:
    """When the child was seen outside the practice and the hospital's wards: at a clinic (the
    fracture clinic, the paediatrician, the diabetes team), whose letter is written at the visit,
    or where a laboratory collected blood. No stay holds such a moment (#86). One on the day of
    a stay but before the arrival or after the discharge is no contradiction."""
    return [
        *(d.written for d in record.documents if d.kind == "specialist_letter"),
        *(e.collected for e in record.episodes),
    ]


def _discharge(arrived: datetime, admitted: datetime, hours: float) -> datetime:
    """`hours` after arrival on 5 minutes; one drawn before the child reached the ward is an hour
    after it. Day or night: the maintainer's ruling of 2026-12-09, a child goes home when the
    clinician judges, at any hour."""
    out = arrived + _five_minutes(hours)
    return out if out > admitted else admitted + timedelta(hours=1)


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
    """Routes 1 and 2, the newborn among them, then route 3 (`advised_stays`; `acute` is
    acute.toml) and route 4 (`review_stays`), oldest first, each on a stream seeded by a draw
    of `rng` taken after routes 1 and 2. A stay discharged on or after as_of is dropped, but
    one the GP sent before it (#96, below).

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

    Only then is a stay dropped: before `start`; outside its age span or condition; if a day from
    arrival to discharge has a practice encounter, a department visit already in the record
    (`department_days`) or lies inside an illness the GP manages (`busy_days`), or is a day of a
    stay already kept; if the child was at a clinic or a collection during it (`elsewhere`); or a
    referral on a day that is not a working day. A stay discharged on or after `as_of` is dropped
    last, so that it still takes its days. A referral whose GP visit is before `as_of` is kept
    though the child is still in hospital then (#96): the GP's visit happened, so
    `ward_summaries.ward_record` writes it and its note, and no summary. It is the last stay: its
    days are taken, and a later one arrives on or after `as_of`.
    """
    v, w = ed["visit"], ward["ward"]
    birth = record.person.birth_date
    hospital = w["childrens" if childrens else "general"].format(state=record.person.state)
    if start >= as_of:
        return ()
    encounters, managed = busy_days(record, v["managed_days"])
    closed = encounters | managed | department_days(record)
    away = elsewhere(record)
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
                discharged = _discharge(arrival, arrival + to_ward, stay)
                days = _days(arrival, discharged)
                if (
                    day < start
                    or not _open_on(p, record, day)
                    or days & (closed | taken)
                    or any(arrival <= when <= discharged for when in away)
                    or (referred and not is_working_day(day))
                ):
                    continue
                taken |= days
                if discharged >= end and not (referred and seen < end):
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
    # Routes 3 and 4 draw per note of the record, whose count moves with the as-of date: each
    # on a stream of its own, so that what is drawn after them does not move with it.
    advised, reviews = random.Random(rng.getrandbits(64)), random.Random(rng.getrandbits(64))
    out += advised_stays(advised, record, zone, as_of, ed, ward, acute, hospital, taken)
    out += review_stays(reviews, record, zone, as_of, ed, ward, hospital, taken)
    return tuple(sorted(out, key=lambda x: x.arrived))


def _managers(record: PatientRecord, managed_days: int) -> dict[date, set[str]]:
    """The acute illnesses (their `n` of `-ACU-n`) the GP manages on each day."""
    out: dict[date, set[str]] = {}
    for n, days in managed_by_illness(record, managed_days).items():
        for day in days:
            out.setdefault(day, set()).add(n)
    return out


def advised_stays(
    rng: random.Random,
    record: PatientRecord,
    zone: ZoneInfo,
    as_of: date,
    ed: dict[str, Any],
    ward: dict[str, Any],
    acute: dict[str, Any],
    hospital: str,
    taken: set[date],
) -> list[WardStay]:
    """Route 3: the child is admitted after going to the department on the GP's advice, as
    ed_visits.advised_visits draws the visits that go home ("The rate", "Routes and days").

    Eligible are the notes ed_visits.advised_notes gives, 4c's own. The presentation must be
    one of ward.toml's (a KeyError if not). For each, oldest first, always in this order: go (at
    ed.toml's `after_advice` x (1 - home) / home, so that those who go split as the
    presentation does), days after the note (1 to 3), triage (ed.toml's), course
    (`draw_course`), hours (`stay_hours`), arrival hour and minute (ed.toml's `arrival`) and
    the hours to the ward (`ward_after_hours`).

    Then it is dropped if not go; if the review was attended (`ed_visits.reviewed`) or a 4c
    summary's `emergency` facts say it `follows` the note (4c already sent that child home), either
    of which may fall after the as-of date, so that they are read after the draws (#86); on or
    after the note's `review_due`; on or before the day of a later note of the illness, which would
    not know of the stay; or if a day from arrival to discharge has a practice encounter or a
    department visit (`department_days`), lies inside another illness the GP manages, or is in
    `taken` (the days of the stays kept so far, which this adds to); or if the child was at a
    clinic or a collection during it (`elsewhere`). One discharged on or after `as_of` is dropped
    last, still taking its days. Not counted against the rate; no age bound or condition: the GP
    has seen the illness."""
    v, w = ed["visit"], ward["ward"]
    followed = {d.facts["emergency"]["follows"] for d in record.documents if "emergency" in d.facts}
    managers = _managers(record, v["managed_days"])
    closed = {e.when.date() for e in record.encounters} | department_days(record)
    away = elsewhere(record)
    later = {n: max(when).date() for n, when in later_notes(record).items()}
    hours = [range(low, high) for low, high, _ in v["arrival"]]
    hour_shares = [share for _, _, share in v["arrival"]]
    end = datetime.combine(as_of, time(), zone)
    out: list[WardStay] = []
    for note, n, key in advised_notes(record, acute):
        p, own = ed["presentations"][key], ward["presentations"][key]
        go = rng.random() < v["after_advice"] * (1 - p["home"]) / p["home"]
        day = note.written.date() + timedelta(days=rng.randint(1, 3))
        triage = rng.choices([c for c, _ in p["triage"]], [s for _, s in p["triage"]])[0]
        course = draw_course(rng, own)
        stay = stay_hours(rng, own["courses"][course])
        hour = rng.choice(rng.choices(hours, hour_shares)[0])
        arrival = datetime.combine(day, time(hour, rng.choice((0, 15, 30, 45))), zone)
        to_ward = _five_minutes(rng.uniform(*w["ward_after_hours"]))
        discharged = _discharge(arrival, arrival + to_ward, stay)
        days = _days(arrival, discharged)
        due = note.facts["review_due"]
        if (
            not go
            or reviewed(record, note)
            or note.id in followed
            or (due and day >= date.fromisoformat(due))
            or day <= later.get(n, date.min)
            or days & (closed | taken)
            or any(arrival <= when <= discharged for when in away)
            or any(managers.get(d, set()) - {n} for d in days)
        ):
            continue
        taken |= days
        if discharged >= end:
            continue
        out.append(
            WardStay(
                presentation=key,
                course=course,
                route="advised",
                arrived=arrival,
                admitted=arrival + to_ward,
                discharged=discharged,
                triage=triage,
                hospital=hospital,
                gp=note.author,
                gp_seen=note.written,
                follows=note.id,
            )
        )
    return out


def review_stays(
    rng: random.Random,
    record: PatientRecord,
    zone: ZoneInfo,
    as_of: date,
    ed: dict[str, Any],
    ward: dict[str, Any],
    hospital: str,
    taken: set[date],
) -> list[WardStay]:
    """Route 4: the infant whose pneumonia is not settling at the GP's review, sent in by it.

    Every review note `-ACU-nR` of a pneumonia whose facts say `not_settling` is "hospital",
    oldest first; such a review of another presentation is a ValueError, as ward.toml has no
    admission to follow it (only pneumonia has acute.toml's `hospital_under_months`). For
    each, always and in this order: triage (ward.toml's `pneumonia_not_settling`), course
    (`draw_course`), hours (`stay_hours`), the hours after the review (`after_gp_hours`), when
    the child arrives, and the hours to the ward (`ward_after_hours`). The GP is its author.

    It is dropped if a day from arrival to discharge has a practice encounter other than the
    review's own (one on the review's day at or before its time is not counted), a later note of
    any illness written after the review (a result contact, a call), a department visit
    (`department_days`), or a day in `taken` (which this adds to); or if the child was at a clinic
    or a collection during it (`elsewhere`); not for a day inside another illness the GP manages,
    as routes 1 to 3 are, for the GP sent the child in. One discharged on or after `as_of` is
    dropped last, still taking its days. Rare, and not counted against any rate."""
    v, w = ed["visit"], ward["ward"]
    own = ward["presentations"]["pneumonia_not_settling"]
    department = department_days(record)
    away = elsewhere(record)
    later = [when for notes in later_notes(record).values() for when in notes]
    end = datetime.combine(as_of, time(), zone)
    out: list[WardStay] = []
    for review in sorted(record.documents, key=lambda d: d.written):
        m = _ACU.search(review.id)
        if m is None or m[2] != "R" or review.facts.get("not_settling") != "hospital":
            continue
        if review.facts.get("presentation") != "pneumonia":
            # Its note says the child was sent in: with no admission to draw, fail and say so.
            raise ValueError(
                f"{review.id}: a review of {review.facts.get('presentation')} sends the child to "
                "hospital, and ward.toml has an admission from a review for pneumonia only "
                "(pneumonia_not_settling)"
            )
        triage = rng.choices([c for c, _ in own["triage"]], [s for _, s in own["triage"]])[0]
        course = draw_course(rng, own)
        stay = stay_hours(rng, own["courses"][course])
        arrival = review.written + _five_minutes(rng.uniform(*v["after_gp_hours"]))
        to_ward = _five_minutes(rng.uniform(*w["ward_after_hours"]))
        discharged = _discharge(arrival, arrival + to_ward, stay)
        days = _days(arrival, discharged)
        # A visit or note before the review (its own visit among them) is before the stay.
        after = [e.when for e in record.encounters] + later
        crossed = {when.date() for when in after if when > review.written} | department
        if days & (crossed | taken) or any(arrival <= when <= discharged for when in away):
            continue
        taken |= days
        if discharged >= end:
            continue
        out.append(
            WardStay(
                presentation="pneumonia_not_settling",
                course=course,
                route="review",
                arrived=arrival,
                admitted=arrival + to_ward,
                discharged=discharged,
                triage=triage,
                hospital=hospital,
                gp=review.author,
                gp_seen=review.written,
                follows=review.id,
            )
        )
    return out
