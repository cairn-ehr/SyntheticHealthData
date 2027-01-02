"""The hospital that finds an atrial fibrillation during an adult's history (issue 20, step F2): an
emergency department that sends the patient home, an admission for it, or an admission for
something else.

`at_hospital` takes the draws of a hospital's find, and `settled` puts its stay on the record before
any course is played, so that the tests, the other courses and the hospital's registration of the
patient all know of it. `tested` and `treated` say what the hospital measured and started, and
`seen_after` when the GP sees the patient; fibrillation_course.py goes on from there. A visit to the
department has no entry in the record, as a child's has none: its days are in the event
(`fibrillation.Hospital`), and its summary is written with the course's documents. The values are in
cohort.toml, `[onset.atrial_fibrillation.hospital]`, and the rulings in
docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Collection, Sequence
from dataclasses import replace
from datetime import date, datetime, timedelta
from statistics import NormalDist
from typing import Any

from synthetichealthdata.cohort.child_results import Z_QUARTILE
from synthetichealthdata.cohort.fibrillation import (
    CONCEPT,
    FOR_THE_RATE,
    Course,
    Hospital,
    Onset,
    Route,
    applied,
    rate_control,
)
from synthetichealthdata.cohort.fibrillation_decision import decided
from synthetichealthdata.cohort.kidney_diagnosis import free_day, span
from synthetichealthdata.cohort.model import Admission, Episode, PatientRecord
from synthetichealthdata.cohort.spec import _pick, parameters
from synthetichealthdata.cohort.workdays import working_day

LEAST_AGE = 65
"""A hospital's find is for patients from this age on, until cardioversion is built (call 1 of the
design): younger ones are the likeliest to have one."""
PANELS: dict[Route, tuple[str, ...]] = {
    "emergency": ("FBC", "EUC"),
    "admission": ("FBC", "EUC", "TFT", "LFT", "COAG"),
    "other admission": ("FBC", "EUC"),
}
"""The panels the hospital measures on each route (design, "The visit or stay")."""
WHITE_CELLS = {"white_cell_count", "neutrophils", "lymphocytes"}
"""Left out of them during a pneumonia: the patient's usual values are not those of that day, and
the summary of the stay has a white cell count of its own."""
OWN_RESULTS = ("acute_kidney_injury", "heart_failure")
"""The stays whose summary has the kidney results of the stay itself: none are added."""
IN_HOSPITAL = "in hospital"
"""The reason of the collection that `tested` has measured. No record holds it."""


FAST = 100
"""The rate at which the curve of the rate on arrival was fitted (`rate_on_arrival`)."""


def _curve(quartiles: Sequence[float]) -> NormalDist:
    """The logarithm of a rate with this median, lower and upper quartile."""
    median, low, high = quartiles
    return NormalDist(math.log(median), math.log(high / low) / (2 * Z_QUARTILE))


def _by_themselves(quartiles: Sequence[float], sent_in: float) -> list[float]:
    """The quartiles of those who come without a GP's referral, where `quartiles` are everyone's:
    the same curve moved down, until the share at `FAST` or more is everyone's again once the share
    `sent_in`, who are all faster, is added (ruled 2027-01-02)."""
    curve = _curve(quartiles)
    fast = 1 - curve.cdf(math.log(FAST))
    theirs = (fast - sent_in) / (1 - sent_in)
    middle = math.log(FAST) + curve.stdev * NormalDist().inv_cdf(theirs)
    return [q * math.exp(middle - curve.mean) for q in quartiles]


def _rate(quartiles: Sequence[float], u: float, over: float = 0, at_most: float = math.inf) -> int:
    """A ventricular rate a minute, at the uniform point `u` of the log-normal curve with this
    median, lower and upper quartile, of its part over one rate and at most another."""
    curve = _curve(quartiles)
    # From half a beat above `over`, so that no rate is rounded down to it.
    start = curve.cdf(math.log(over + 0.5)) if over else 0.0
    end = curve.cdf(math.log(at_most)) if at_most < math.inf else 1.0
    return round(math.exp(curve.inv_cdf(start + u * (end - start))))


def at_hospital(
    rng: random.Random, onset: Onset, route: Route, city: bool, cfg: dict[str, Any]
) -> Onset:
    """The event `onset`, found by a hospital by this `route` in place of the GP: ten draws,
    whatever the route. `city`: whether the patient's practice is in a major city, where fewer are
    sent in by their GP. `cfg` is `[onset.atrial_fibrillation]` of cohort.toml.

    One who comes for it has a symptom, and one sent in by the GP a rate over `rate_at_most`, which
    the GP does not treat; the others' curve leaves room for those. Found during another admission
    it gives none.
    """
    ours, own = cfg["hospital"], route != "other admission"
    # A draw of 0 has no point on a curve: the middle in its place, once in 2**53.
    sent, which, arriving, leaving = (rng.random() or 0.5 for _ in range(4))
    share = ours["sent_in"]["city" if city else "elsewhere"]
    sent_in, curve = own and sent < share, ours["rate_on_arrival"]
    if own and not sent_in:
        curve = _by_themselves(curve, share)
    rate = _rate(curve, arriving, over=cfg["rate_at_most"] if sent_in else 0)
    rate_out = _rate(
        cfg["rate_with_symptoms"],
        leaving,
        over=ours["rate_out_from"] - 1,
        at_most=cfg["rate_at_most"],
    )
    hospital = Hospital(
        route=route,
        sent_in=sent_in,
        rate_out=min(rate, rate_out),
        length=rng.random(),
        found=rng.random(),
        starts=rng.random(),
        keeps_nsaid=rng.random() < ours["goes_on_with_nsaid"],
        visit=rng.random(),
        named=rng.random() < ours["named_share"],
    )
    symptom = _pick(which, cfg["symptoms"]) if own else None
    return replace(onset, symptom=symptom, rate=rate, hospital=hospital)


def _apart(record: PatientRecord, day: date, nights: timedelta) -> date:
    """`day`, or where a stay from then on of so many `nights` would overlap a stay on `record` or
    begin within `apart_days` after it, the first day after those."""
    wait = timedelta(days=parameters()["onset"][CONCEPT]["hospital"]["apart_days"])
    for a in record.admissions:
        if day <= a.discharged + wait and day + nights >= a.admitted:
            day = a.discharged + wait + timedelta(days=1)
    return day


def _with_stay(
    record: PatientRecord, onset: Onset, stay: Admission, found: date
) -> tuple[PatientRecord, Onset]:
    """The record with `stay`, where it does not hold it yet, and the event with its days."""
    assert onset.hospital is not None
    hospital = replace(onset.hospital, arrived=stay.admitted, left=stay.discharged)
    stays = {*record.admissions, stay}
    return (
        replace(record, admissions=tuple(sorted(stays, key=lambda a: a.admitted))),
        replace(onset, due=found, hospital=hospital),
    )


def settled(record: PatientRecord, onset: Onset, end: date) -> tuple[PatientRecord, Onset]:
    """`record` with the stay in which a hospital finds the atrial fibrillation, and `onset` with
    its days: `due` is then the day it is found. Both as they are for a find of the GP, and where
    the visit or stay would not be over before `end`, the last day of the record: the patient's
    atrial fibrillation is then not known yet (call 3 of the plan), and `Hospital.left` is None.

    An admission for something else is one the record has, from `LEAST_AGE` on, or a pneumonia
    brought on the day drawn. Nothing is drawn here.
    """
    hospital = onset.hospital
    if hospital is None:
        return record, onset
    cfg = parameters()["onset"][CONCEPT]["hospital"]
    if hospital.route != "other admission":
        admitted = hospital.route == "admission"
        nights = span(hospital.length, cfg["nights"]) if admitted else timedelta(0)
        # A GP sends a patient in from a visit, so on a working day (call 4 of the plan).
        day = working_day(onset.due) if hospital.sent_in else onset.due
        moved = _apart(record, day, nights)
        if moved != day and hospital.sent_in:
            moved = working_day(moved)
        if moved + nights < end and admitted:
            return _with_stay(record, onset, Admission(CONCEPT, moved, moved + nights), moved)
        if moved + nights < end:
            hospital = replace(hospital, arrived=moved, left=moved)
            return record, replace(onset, due=moved, hospital=hospital)
        if moved == day:
            return record, onset
        # Another stay is in the way and leaves no room after it: found at that one.
        hospital = replace(hospital, route="other admission", sent_in=False)
        onset = replace(onset, symptom=None, hospital=hospital)

    person, after = record.person, span(hospital.found, cfg["found_on_day"]) - timedelta(days=1)
    for a in record.admissions:
        # Both ages, as in `fibrillation_course.begins`.
        age = min(person.age_on(a.admitted), person.recorded_age_on(a.admitted))
        if age >= LEAST_AGE and a.discharged < end:
            return _with_stay(record, onset, a, min(a.admitted + after, a.discharged))
    nights = span(hospital.length, parameters()["admissions"]["pneumonia"]["stay"])
    day = _apart(record, onset.due, nights)
    if day + nights >= end:
        return record, onset
    return _with_stay(record, onset, Admission("pneumonia", day, day + nights), day + after)


def stay_of(record: PatientRecord, hospital: Hospital) -> Admission | None:
    """The admission in which it was found; None for a visit to the emergency department."""
    if hospital.route == "emergency":
        return None
    return next(a for a in record.admissions if a.admitted == hospital.arrived)


def tested(course: Course, measured: Callable[[Course], tuple[Episode, ...]]) -> Episode:
    """What the hospital measured on the day it found the atrial fibrillation: what the patient's
    own laboratory would have found that day (call 1 of the plan). `measured` gives the episodes of
    the record with a course on it, up to a week past the end of the history: a collection planned
    for a Sunday or a public holiday falls on the next working day."""
    assert course.onset.hospital is not None
    day, panels = course.onset.due, PANELS[course.onset.hospital.route]
    asking = replace(course, collections=((day, panels, IN_HOSPITAL),))
    (found,) = [e for e in measured(asking) if IN_HOSPITAL in e.reasons]
    taken = datetime.combine(day, found.collected.timetz())
    ours = tuple(p for p in found.panels if p.code in panels)
    # A pneumonia: the other stays (OWN_RESULTS) have no tests.
    if course.onset.hospital.route == "other admission":
        ours = tuple(
            replace(p, results=tuple(r for r in p.results if r.analyte not in WHITE_CELLS))
            for p in ours
        )
    return replace(found, collected=taken, issued=taken, panels=ours, reasons=(IN_HOSPITAL,))


def treated(
    record: PatientRecord,
    course: Course,
    tests: Episode | None,
    rng: random.Random,
    strength: float,
    coded: float,
    egfr_now: float,
) -> Course:
    """The course with what the hospital starts on the day the patient leaves: a medicine for the
    rate on arrival, by the GP's rule (`rate_control`), and on its `tests` perhaps the
    anticoagulant. `record` is the one without the course; `strength`, `coded` and `egfr_now` are
    as in `fibrillation_course.played`.

    The patient's own draw decides whether one starts at all, as with the GP; whether the hospital
    starts it is a second draw, so that two places to start one raise no share. Never where the
    stroke score is not above the bleeding score, nor without `tests`: after a stay of `OWN_RESULTS`
    the decision is left to the GP.
    """
    onset, hospital = course.onset, course.onset.hospital
    assert hospital is not None and hospital.left is not None
    for_rate, for_pressure = random.Random(rng.random()), random.Random(rng.random())
    stay = stay_of(record, hospital)
    course = replace(course, tests=tests)
    # A beta blocker that a stay for heart failure starts is the medicine for the rate (call 5 of
    # the plan): no digoxin beside it.
    if stay is None or not FOR_THE_RATE & set(stay.started):
        entries = rate_control(
            applied(record, course), hospital.left, onset.rate, for_rate, egfr_now
        )
        course = replace(course, started=tuple(entries))
    if tests is None:
        return course
    results = {r.analyte: r for p in tests.panels for r in p.results}
    outcome = decided(
        applied(record, course), course, results, hospital.left, for_pressure, strength, coded
    )
    decision, pressure = outcome.decision, outcome.pressure
    assert decision is not None
    share = course.cfg["hospital"]["starts"][hospital.route]
    higher = decision.stroke[0] > decision.bleeding[0]
    if decision.started is None or not higher or hospital.starts >= share:
        return replace(course, hospital_pressure=pressure)
    decision = replace(decision, by_hospital=True)
    return replace(outcome, decision=decision, pressure=None, hospital_pressure=pressure)


def seen_after(
    record: PatientRecord, hospital: Hospital, taken: Collection[date], cfg: dict[str, Any]
) -> date:
    """The day of the GP's visit after the hospital: on none of the days `taken`, on which the
    patient has blood collected or another visit. `cfg` is `[onset.atrial_fibrillation]`."""
    assert hospital.left is not None
    day = free_day(record, hospital.left + span(hospital.visit, cfg["hospital"]["visit_days"]))
    while day in taken:
        day = free_day(record, day + timedelta(days=1))
    return day


def nsaid_taken_on(course: Course, seen: date, end: date) -> Course:
    """The course where the patient went on with the NSAID that the hospital stopped, until the GP
    stops it on the day `seen`; to the `end` of the record where that visit is not before it."""
    hospital, decision = course.onset.hospital, course.decision
    if hospital is None or not hospital.keeps_nsaid or decision is None:
        return course
    stopped = tuple(x for x in course.stopped if x[0] != "nsaid")
    return replace(course, stopped=(*stopped, *((("nsaid", seen),) if seen < end else ())))


def kidneys_settled(
    record: PatientRecord, asked: date, decides: date, cfg: dict[str, Any]
) -> date | None:
    """The day from which the GP tests the kidneys for the decision about an anticoagulant, where a
    stay that moved the creatinine began by the day `decides`, on which the GP would decide: some
    weeks after its discharge (`kidneys_settle_days`). None where there was no such stay, or the
    tests asked for on `asked` are late enough."""
    wait = timedelta(days=cfg["hospital"]["kidneys_settle_days"])
    days = [
        a.discharged + wait
        for a in record.admissions
        if a.creatinine_factors is not None and a.admitted <= decides
    ]
    return max((day for day in days if day > asked), default=None)
