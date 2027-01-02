"""The hospital that finds an atrial fibrillation during an adult's history (issue 20, step F2): an
emergency department that sends the patient home, an admission for it, or an admission for
something else.

`at_hospital` takes the draws of a hospital's find, and `settled` puts its stay on the record before
any course is played, so that the tests, the other courses and the hospital's registration of the
patient all know of it. A visit to the department has no entry in the record, as a child's has none:
its days are in the event (`fibrillation.Hospital`), and its summary is written with the course's
documents. The values are in cohort.toml, `[onset.atrial_fibrillation.hospital]`, and the rulings in
docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import replace
from datetime import date, timedelta
from statistics import NormalDist
from typing import Any

from synthetichealthdata.cohort.child_results import Z_QUARTILE
from synthetichealthdata.cohort.fibrillation import CONCEPT, Hospital, Onset, Route
from synthetichealthdata.cohort.kidney_diagnosis import span
from synthetichealthdata.cohort.model import Admission, PatientRecord
from synthetichealthdata.cohort.spec import _pick, parameters
from synthetichealthdata.cohort.workdays import working_day

LEAST_AGE = 65
"""A hospital's find is for patients from this age on, until cardioversion is built (call 1 of the
design): younger ones are the likeliest to have one."""


def _rate(quartiles: Sequence[float], u: float, over: float = 0, at_most: float = math.inf) -> int:
    """A ventricular rate a minute, at the uniform point `u` of the log-normal curve with this
    median, lower and upper quartile, of its part over one rate and at most another."""
    median, low, high = quartiles
    curve = NormalDist(math.log(median), math.log(high / low) / (2 * Z_QUARTILE))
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
    the GP does not treat. Found during another admission it gives none.
    """
    ours, own = cfg["hospital"], route != "other admission"
    # A draw of 0 has no point on a curve: the middle in its place, once in 2**53.
    sent, which, arriving, leaving = (rng.random() or 0.5 for _ in range(4))
    sent_in = own and sent < ours["sent_in"]["city" if city else "elsewhere"]
    rate = _rate(ours["rate_on_arrival"], arriving, over=cfg["rate_at_most"] if sent_in else 0)
    rate_out = _rate(cfg["rate_with_symptoms"], leaving, at_most=cfg["rate_at_most"])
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
