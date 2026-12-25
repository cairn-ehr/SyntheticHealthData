"""Chronic kidney disease that is found during an adult's history (issue 20).

Most kidney disease in the cohort predates the history. A few patients at stage 3a are drawn,
at the published rate for their age and sex, to cross an eGFR of 60 during it (`day_drawn`,
`crossing`). Their results then hover around 60, and the record follows what the GP does with
them (`played`): a first low result is repeated by the handbook, once, or not at all; two low
results three months apart make the diagnosis; and at the diagnosis come the tests, the
medicine changes and the reviews. The maintainer's rulings (2026-12-17, 2026-12-18) are in the
design, docs/superpowers/specs/2026-12-17-adult-onset-ckd-design.md, and every value is in
cohort.toml, `[onset.ckd]`. The notes and reports are in `kidney_notes`.

As for diabetes (adult_onset.py), every collection of such a patient is measured from a stream
of its own day, so a later step never changes an earlier result, and the steps can be taken
one after the other, each reading the results so far.

A patient whose diabetes is found during the history is not also drawn here: each course
plans collections that the other reads, so the two cannot be played one after the other.
shortcut: their kidney disease predates the history (a few patients in 6,000); play the two
together if that share comes to matter.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from datetime import date, datetime, timedelta
from typing import Any

from synthetichealthdata.cohort import adult_onset, kidney_albuminuria, kidney_failure
from synthetichealthdata.cohort.equations import creatinine_for, egfr_ckd_epi, stage_of
from synthetichealthdata.cohort.kidney_diagnosis import (
    CONCEPT,
    Course,
    Visit,
    _egfr,
    added,
    diagnosed,
    free_day,
    span,
    visit_day,
)
from synthetichealthdata.cohort.model import Episode, PatientRecord
from synthetichealthdata.cohort.monitoring import _episodes
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.spec import parameters, stream
from synthetichealthdata.cohort.visits import REPEAT


def day_drawn(
    place: float,
    age: int,
    sex: str,
    start: date,
    end: date,
    prevalence: float,
    own: dict[str, Any] | None = None,
) -> date | None:
    """The day a patient at stage 3a crosses an eGFR of 60, if it is during the history.

    `place` is where the draw already taken for the condition's onset fell, between 0 and 1,
    so no draw is added. The chance is that of `adult_onset.chance` over the share of kidney
    disease that is at stage 3a: only they are drawn, so each is that much likelier. `own` holds
    the patient's own rates, with the stages of their community (`remote.rates`).
    """
    mine = (own or {}).get("conditions", {}).get(CONCEPT, {})
    share = (parameters()["conditions"][CONCEPT] | mine)["stages"]["G3a"]
    span = (end - start).days
    likely = adult_onset.chance(
        age, sex, span / 365.25 / share, prevalence, parameters()["onset"][CONCEPT]
    )
    return start + timedelta(days=int(place / likely * span)) if place < likely else None


def crossing(
    baseline: Baseline, start: date, day: date, record: PatientRecord | None = None
) -> Baseline:
    """`baseline` with a usual eGFR that is 60 on `day`, falling at the patient's own rate
    before and after it, and the course that follows it.

    With `record`, it is 60 as a laboratory would measure it on the medicines taken that
    day: an ACE inhibitor or ARB raises the creatinine by a tenth ([effects]
    `creatinine_relative`), which is 6 or 7 off an eGFR of 60, and the published rate counts
    measured results. Without it (before the medicines are drawn), 60 with none.
    """
    cfg = parameters()["onset"][CONCEPT]
    target = float(cfg["crosses_at"])
    if record is not None:
        raised = parameters()["effects"]["creatinine_relative"]
        factor = 1 + sum(raised.get(m.drug_class, 0.0) for m in record.taking(day))
        age, sex = record.person.age_on(day), record.person.sex
        target = egfr_ckd_epi(creatinine_for(target, age, sex) / factor, age, sex)
    decline = max(float(cfg["least_decline"]), baseline.egfr_decline)
    egfr = target + decline * (day - start).days / 365.25
    # Called again once the medicines are known: what the course was given since stays.
    course = replace(baseline.kidney or Course(day, cfg), crosses=day)
    return replace(baseline, egfr=egfr, egfr_decline=decline, kidney=course)


def response(u: float, cfg: dict[str, Any]) -> str:
    """What the GP does with a first low result, from a uniform draw: handbook (a repeat
    within 7 days and another at 3 months), repeat (the second of those alone) or none."""
    if u < cfg["by_the_handbook"]:
        return "handbook"
    return "repeat" if u < cfg["by_the_handbook"] + cfg["one_repeat"] else "none"


def _low(
    course: Course, record: PatientRecord, episodes: tuple[Episode, ...]
) -> tuple[datetime | None, datetime | None]:
    """Where the course stands on the eGFRs so far: when the first low one that the GP has not
    yet responded to was collected, and when the one that meets the handbook's rule was; None for
    either that is not there. A repeat of 60 or more starts the count again."""
    cfg = course.cfg
    egfrs = _settled(record, episodes)
    confirmed = kidney_failure.confirmed_on(egfrs, cfg["egfr_below"], cfg["confirmed_after_days"])
    answered = course.responses[-1][0] if course.responses else date.min
    starts = kidney_failure.run_starts((at, v < cfg["egfr_below"]) for at, v in egfrs)
    return next((s for s in starts if s.date() > answered), None), confirmed


def _settled(record: PatientRecord, episodes: tuple[Episode, ...]) -> list[tuple[datetime, float]]:
    """The eGFRs that count, oldest first: none of an acute admission or the weeks after."""
    return sorted(kidney_failure.egfr_results(replace(record, episodes=episodes)))


def _respond(
    seed: int,
    record: PatientRecord,
    course: Course,
    first: datetime,
    end: date,
    measured: Callable[[Course], tuple[Episode, ...]],
) -> Course:
    """The course with what the GP does about a first low result collected at `first`.
    `measured` gives the collections of a course as far as it has got."""
    cfg, below = course.cfg, course.cfg["egfr_below"]
    # From a stream of the result's own day: the draws of one do not depend on how many
    # came before it.
    rng = stream(seed, "kidney course", record.person.id, first.date().isoformat())
    kind, soon, later = response(rng.random(), cfg), rng.random(), rng.random()
    course = replace(course, responses=(*course.responses, (first.date(), kind)))
    if kind == "none":
        return course
    raised = True  # one repeat alone has its uACR
    if kind == "handbook":
        issued = next(e.issued for e in measured(course) if e.collected == first)
        again = free_day(record, issued.date() + span(soon, cfg["first_repeat_days"]))
        course = added(course, again, ("ACR", "EUC"), REPEAT)
        episodes = measured(course)
        found = next((v for at, v in _settled(record, episodes) if at.date() == again), None)
        if again >= end or (found is not None and found >= below):
            return course  # not collected, or 60 or more: nothing further
        uacr = Context(replace(record, episodes=episodes), again).results().get("uacr")
        a2 = parameters()["monitoring"]["albuminuria_a2"]
        raised = uacr is not None and uacr[0].value >= a2
    at_3_months = free_day(record, first.date() + span(later, cfg["second_repeat_days"]))
    return added(course, at_3_months, ("ACR", "EUC") if raised else ("EUC",), REPEAT)


def _diagnose(
    seed: int,
    record: PatientRecord,
    baseline: Baseline,
    course: Course,
    episodes: tuple[Episode, ...],
    confirmed: datetime,
    end: date,
    egfr_now: float,
) -> tuple[PatientRecord, Baseline]:
    """The record and the usual values once the eGFR collected at `confirmed` has met the rule:
    with the diagnosis, if its visit is before `end`."""
    cfg, below = course.cfg, course.cfg["egfr_below"]
    # Every draw is taken here, whatever comes of it.
    rng = stream(seed, "kidney course", record.person.id, "diagnosis")
    overlooked, wait = rng.random(), rng.random()
    egfrs = _settled(record, episodes)
    starts = kidney_failure.run_starts((at, v < below) for at, v in egfrs)
    began = max(s for s in starts if s <= confirmed)
    stated = [at for at, _ in egfrs if began <= at <= confirmed]
    left = dict(course.responses).get(began.date()) == "none"
    course = replace(course, confirmed=confirmed.date(), overlooked=overlooked < cfg["overlooked"])
    if course.overlooked:
        # Passed over until the next routine collection with another low result.
        routine = {e.collected for e in episodes if "routine monitoring" in e.reasons}
        later = [at for at, v in egfrs if at > confirmed and v < below and at in routine]
        if not later:
            return record, replace(baseline, kidney=course)
        stated.append(later[0])
    on = next(e for e in episodes if e.collected == stated[-1])
    day = visit_day(record, episodes, on, wait)
    if day >= end:
        return record, replace(baseline, kidney=course)
    kind = "overlooked" if course.overlooked else "late" if left else "diagnosis"
    visit = Visit(day, kind, tuple(at.date() for at in stated))
    stage = stage_of(_egfr(on))
    return diagnosed(rng, record, baseline, course, episodes, visit, stage, end, egfr_now)


def played(
    seed: int,
    record: PatientRecord,
    baseline: Baseline,
    history_start: date,
    end: date,
    egfr_now: float,
) -> tuple[PatientRecord, Baseline]:
    """The record with what the course brings before `end` (the diagnosis, the medicines
    stopped and started), and the usual values with the course as far as it got.

    `baseline.kidney` is the course at its start (`crossing`, `kidney_albuminuria.followed` or
    both), and `egfr_now` the kidney function at the end of the history, which a medicine started
    must allow.

    One course reads both tests (issue 134): the eGFR of a patient drawn to cross 60, and the
    albumin/creatinine ratio of one who has it every year. Each first abnormal result of either is
    responded to, oldest first, before the results after it are read; the first rule met makes
    the diagnosis, the eGFR's if one collection meets both.
    shortcut: a diagnosis that is passed over waits for the next abnormal result of its own
    test, though the other test may meet its rule in between; join them if that comes to matter
    (one course in ten is passed over, and few patients are followed by both tests).
    """
    course = baseline.kidney
    assert course is not None
    none: tuple[datetime | None, datetime | None] = (None, None)

    def measured(course: Course) -> tuple[Episode, ...]:
        return _episodes(seed, record, replace(baseline, kidney=course), history_start, end)

    while True:
        episodes = measured(course)
        low = _low(course, record, episodes) if course.crosses is not None else none
        ratio = kidney_albuminuria.read(course, record, episodes) if course.ratio else none
        confirmed = min((at for at in (low[1], ratio[1]) if at is not None), default=None)
        due = [
            (first, test)
            for test, (first, _) in enumerate((low, ratio))
            if first is not None and (confirmed is None or first <= confirmed)
        ]
        if not due:
            break
        first, test = min(due)
        if test == 0:
            course = _respond(seed, record, course, first, end, measured)
        else:
            course = kidney_albuminuria.respond(seed, record, course, first)
    if confirmed is None:
        return record, replace(baseline, kidney=course)
    diagnose = _diagnose if low[1] == confirmed else kidney_albuminuria.diagnose
    return diagnose(seed, record, baseline, course, episodes, confirmed, end, egfr_now)


ROUNDS = 12
"""How often the courses of diabetes and kidney disease found in one history are played
before giving up: each round settles at least one more step of either, and they have fewer."""

Played = tuple[PatientRecord, Baseline]


def beside(
    diabetes: Callable[[Course | None, Course | None], Played],
    kidney: Callable[[PatientRecord, Baseline], Played],
    record: PatientRecord,
    usual: Baseline,
) -> Played:
    """`record` and `usual` with the courses of both diabetes and kidney disease found in the
    history, either or neither (ruled 2026-12-18: both are managed).

    `kidney` plays the course of kidney disease from its start on a record and its usual
    values; `usual` has the course of diabetes at its own start, nothing found yet, so that
    the routine collections are those of a patient with both from the first.

    `diabetes` plays the course of diabetes beside two courses of kidney disease: the one as
    it would be were the diabetes not found, beside which the day it is found on is chosen,
    and the one whose tests and changes to the record it reads after that day. It gives the
    record and usual values as they are where no diabetes is to be found.

    With both, each is played again until the kidney course is the one the diabetes course
    read. A step changes nothing before its own day, so this settles in a few rounds.
    """
    if usual.kidney is None:
        return diabetes(None, None)
    alone = played = kidney(record, usual)
    for _ in range(ROUNDS):
        course = played[1].kidney
        found = diabetes(alone[1].kidney, course)
        if found[1].diabetes is None:
            return alone
        played = kidney(*found)
        if played[1].kidney == course:
            return played
    raise RuntimeError(f"{record.person.id}: the courses of diabetes and kidney disease differ")
