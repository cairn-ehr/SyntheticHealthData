"""Chronic kidney disease found by an albumin/creatinine ratio (ACR) that stays raised.

KDIGO (2024, doi:10.1016/j.kint.2023.10.018) calls an ACR of 3 mg/mmol or more kidney disease once
it has lasted three months, whatever the eGFR, and warns against taking one raised ratio for it
(practice points 1.1.3.1 and 1.1.3.2). The course follows that: a GP repeats a first raised ratio at
about three months or leaves it to the next yearly one, a ratio below 3 starts the count again, and
two raised ones three months apart make the diagnosis. The rest is that of any kidney disease found
during a history (`kidney_diagnosis`), and the note names what may have caused it, but no cause.

Every adult without kidney disease who has an ACR each year is followed so (ruled 2026-12-25, issue
134): those with diabetes, a share of those with high blood pressure alone (`albuminuria_level`),
and an adult of a remote community who had post-streptococcal glomerulonephritis as a child, for
whom the GP repeats more often and passes nothing over (ruled the same day; [adult.ratio] of
apsgn.toml). Of those whose ratio is usually raised when the history begins, a share has the
kidney disease on record already (`followed`).

The steps here are taken by `kidney_onset.played`, which reads the eGFR too for a patient drawn to
cross 60: one course, and the first rule met makes the diagnosis. As there, every collection is
measured from a stream of its own day, so no step changes an earlier result.
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime
from typing import Any

from synthetichealthdata.cohort import albuminuria_level, apsgn_adult, childdata, kidney_failure
from synthetichealthdata.cohort.equations import kdigo_g
from synthetichealthdata.cohort.kidney_diagnosis import (
    CONCEPT,
    Course,
    Visit,
    added,
    diagnosed,
    free_day,
    span,
    visit_day,
)
from synthetichealthdata.cohort.model import Episode, PatientRecord
from synthetichealthdata.cohort.monitoring import albuminuria
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.spec import parameters, stream
from synthetichealthdata.cohort.visits import REPEAT_UACR as REPEAT

ALBUMINURIA = "albuminuria"
"""The kind of the visit at which the diagnosis is made (`kidney_diagnosis.Visit`)."""

YEARS = 12
"""How many times in a row a ratio that comes in some years only is drawn to come or not: once
for each routine collection at which it is due, about one a year.

shortcut: a history of more than about 9 years has the last of them for every later collection;
draw as many as the history has years if one that long is ever wanted (the default is 3)."""


def raised_at_start(record: PatientRecord, baseline: Baseline, start: date) -> bool:
    """Whether the patient's usual ratio is 3 mg/mmol or more on `start`, the first day of the
    history, on the medicines taken that day."""
    return albuminuria(record, baseline, start) != "A1"


def followed(
    rng: random.Random,
    record: PatientRecord,
    baseline: Baseline,
    yearly: float,
    diabetic: bool,
    start: date,
    remote: dict[str, Any] | None = None,
) -> tuple[PatientRecord, Baseline]:
    """The record and the usual values of a patient whose ratio is followed from `start`, the
    first day of the history: with the course at its start or, for a share of those whose ratio
    is usually raised that day, with the kidney disease on record already
    (`albuminuria_level.known`). Unchanged for everyone else.

    `yearly`: the chance of an ACR each year it is due (`albuminuria_level.usual`): 1 with high
    blood pressure alone and one every year, and 0 for everyone else in a city, where diabetes
    brings one every year. Between 0 and 1 in a remote community, with diabetes or without: which
    years have one is drawn here. `diabetic`: with type 2 diabetes, on record or found during the
    history. `remote`: [rates.albuminuria] of remote.toml for an adult of a remote community, whose
    shares on record already (`known_at_start`) take the place of the city's one. An adult who had
    glomerulonephritis as a child is followed whatever else they have, every year. A patient with
    kidney disease on record is not: the action plan asks for the ratio.
    """
    childhood = record.has(apsgn_adult.CONCEPT)
    place = rng.random()  # always drawn
    if record.has(CONCEPT) or not (yearly or diabetic or childhood):
        return record, baseline
    shares = parameters()["onset"]["albuminuria"]
    if childhood:
        shares = shares | childdata.apsgn()["adult"]["ratio"]
    on_record = record.has("type_2_diabetes")
    # One whose diabetes is yet to be found has no ratio before it is, and one drawn to cross an
    # eGFR of 60 has kidney disease to be found: neither is known already.
    before = yearly if on_record or not diabetic else 0.0
    share = shares["known_at_start"]
    if remote is not None and not childhood:
        share = remote["known_at_start"]["with_diabetes" if on_record else "others"]
    if (
        baseline.kidney is None
        and (childhood or on_record or before)
        and place < share
        and raised_at_start(record, baseline, start)
    ):
        return albuminuria_level.known(rng, record, baseline, start), baseline
    course = baseline.kidney or Course(None, parameters()["onset"][CONCEPT])
    some = not childhood and 0 < yearly < 1
    years = tuple(rng.random() < yearly for _ in range(YEARS)) if some else ()
    course = replace(course, ratio=shares, yearly=bool(before) or childhood, years=years)
    return record, replace(baseline, kidney=course)


def repeated(course: Course | None) -> frozenset[date]:
    """The days on which a first raised ratio was collected that the GP repeats at three months:
    what the review of those results says (`note_plans.result_plans`)."""
    answers = course.ratio_responses if course is not None else ()
    return frozenset(day for day, answer in answers if answer == "repeat")


def _ratios(record: PatientRecord, episodes: tuple[Episode, ...]) -> list[tuple[datetime, bool]]:
    """Whether each ratio that counts is raised, oldest first: none of an acute admission or the
    weeks after it."""
    limit = parameters()["monitoring"]["albuminuria_a2"]
    results = kidney_failure.usual_results(replace(record, episodes=episodes), "uacr")
    return [(at, value >= limit) for at, value in sorted(results)]


def read(
    course: Course, record: PatientRecord, episodes: tuple[Episode, ...]
) -> tuple[datetime | None, datetime | None]:
    """Where the course stands on the results so far: when the first raised ratio that the GP has
    not yet answered was collected, and when the one that meets KDIGO's rule was; None for either
    that is not there.

    A ratio raised before the 18th birthday counts towards the three months, but the diagnosis is
    made from 18 on: the age from which the check is asked for, and the laboratory reports an eGFR
    to stage it by.
    """
    ratios = _ratios(record, episodes)
    person = record.person
    adult = next((at.date() for at, _ in ratios if person.age_on(at.date()) >= 18), date.max)
    confirmed = kidney_failure.lasted(ratios, course.cfg["confirmed_after_days"], adult)
    answered = course.ratio_responses[-1][0] if course.ratio_responses else date.min
    starts = kidney_failure.run_starts(ratios)
    return next((s for s in starts if s.date() > answered), None), confirmed


def respond(seed: int, record: PatientRecord, course: Course, first: datetime) -> Course:
    """The course with what the GP does about a first raised ratio collected at `first`: a repeat
    at about three months, or nothing until the next yearly one."""
    assert course.ratio is not None
    # From a stream of the result's own day: the draws of one do not depend on how many came
    # before it.
    rng = stream(seed, "albuminuria course", record.person.id, first.date().isoformat())
    repeats = rng.random() < course.ratio["repeated"]
    days = span(rng.random(), course.cfg["second_repeat_days"])
    answer = (first.date(), "repeat" if repeats else "none")
    course = replace(course, ratio_responses=(*course.ratio_responses, answer))
    if repeats:
        course = added(course, free_day(record, first.date() + days), ("ACR", "EUC"), REPEAT)
    return course


def diagnose(
    seed: int,
    record: PatientRecord,
    baseline: Baseline,
    course: Course,
    episodes: tuple[Episode, ...],
    confirmed: datetime,
    end: date,
    egfr_now: float,
) -> tuple[PatientRecord, Baseline]:
    """The record and the usual values once the ratio collected at `confirmed` has met the rule:
    with the diagnosis, if its visit is before `end`. In a share the two raised ratios are passed
    over, and the diagnosis is made at the next raised routine one, if any comes."""
    assert course.ratio is not None
    person = record.person
    rng = stream(seed, "albuminuria course", person.id, "diagnosis")
    # A stream of its own: an adult who had glomerulonephritis is passed over in none, and has
    # the draws of the diagnosis as before there was this one.
    passed = stream(seed, "albuminuria course", person.id, "overlooked").random()
    ratios = _ratios(record, episodes)
    began = max(s for s in kidney_failure.run_starts(ratios) if s <= confirmed)
    stated = [at for at, _ in ratios if began <= at <= confirmed]
    course = replace(
        course, confirmed=confirmed.date(), overlooked=passed < course.ratio["overlooked"]
    )
    if course.overlooked:
        routine = {e.collected for e in episodes if "routine monitoring" in e.reasons}
        later = [at for at, raised in ratios if at > confirmed and raised and at in routine]
        if not later:
            return record, replace(baseline, kidney=course)
        stated.append(later[0])
    on = next(e for e in episodes if e.collected == stated[-1])
    day = visit_day(record, episodes, on, rng.random())
    if day >= end:
        return record, replace(baseline, kidney=course)
    visit = Visit(day, ALBUMINURIA, tuple(at.date() for at in stated))
    # The latest eGFR: a ratio requested at a new diagnosis of diabetes comes without one.
    known = Context(replace(record, episodes=episodes), day)
    stage = kdigo_g((known.settled("egfr") or known.results()["egfr"][0]).value)
    return diagnosed(rng, record, baseline, course, episodes, visit, stage, end, egfr_now)
