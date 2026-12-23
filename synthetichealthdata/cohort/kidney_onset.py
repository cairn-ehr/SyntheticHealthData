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

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from typing import Any

from synthetichealthdata.cohort import adult_onset, kidney_failure
from synthetichealthdata.cohort.advice import _started_on_advice
from synthetichealthdata.cohort.equations import creatinine_for, egfr_ckd_epi, stage_of
from synthetichealthdata.cohort.medicines import _choose_drug, _dosed, _entry
from synthetichealthdata.cohort.model import (
    ConditionEntry,
    Episode,
    MedicationEntry,
    PatientRecord,
)
from synthetichealthdata.cohort.monitoring import _episodes, albuminuria
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.spec import parameters, stream
from synthetichealthdata.cohort.visits import REPEAT as REPEAT  # the reason of a repeat
from synthetichealthdata.cohort.workdays import working_day

CONCEPT = "ckd"
NEW = "new diagnosis of chronic kidney disease"
"""The reason of the collection requested at the diagnosis."""


@dataclass(frozen=True)
class Visit:
    """A visit of the course, for `kidney_notes`."""

    day: date
    kind: str
    """diagnosis (after the repeats), late (the first low result was left to the next routine
    collection), overlooked (two low results were in front of the GP and passed over) or
    pain review."""
    tests: tuple[date, ...] = ()
    """The collections whose eGFR the note states, oldest first: every one below 60."""


@dataclass(frozen=True)
class Course:
    """How far the course has got. `played` adds to it step by step."""

    crosses: date
    """The day the usual eGFR is 60."""
    cfg: dict[str, Any]
    responses: tuple[tuple[date, str], ...] = ()
    """(the collection of a first low result, what the GP does with it: `response`)."""
    collections: tuple[tuple[date, tuple[str, ...], str], ...] = ()
    """(day, panels, reason) of the collections the course adds: the repeats, and the tests
    requested at the diagnosis."""
    confirmed: date | None = None
    """The collection of the result that met the handbook's rule."""
    overlooked: bool = False
    visits: tuple[Visit, ...] = ()
    diagnosed: date | None = None
    stage: str | None = None
    """G3a or worse, by the eGFR the diagnosis was made on."""
    category: str | None = None
    """A1 to A3 by the uACR on file at the diagnosis; None where none is recent."""
    plan_category: str = "A1"
    """The albuminuria the action plan goes by: `category`, or where no uACR is on file the
    patient's usual one, which the uACR requested at the diagnosis will show."""
    urine: date | None = None
    """The day the midstream urine of the diagnosis is collected."""
    ultrasound: tuple[date, bool] | None = None
    """The day of the ultrasound requested at the diagnosis, and whether it reads as normal."""
    stopped: str | None = None
    """The NSAID stopped at the diagnosis."""
    entry: ConditionEntry | None = None
    """The condition as the diagnosis puts it on record."""
    started: tuple[MedicationEntry, ...] = ()
    """The medicines the course starts, oldest first: `applied` puts them on a record."""

    def staged(self, day: date) -> tuple[str, str] | None:
        """The stage and albuminuria the routine collections of `day` go by: none before the
        diagnosis, when the patient is monitored as one without kidney disease."""
        if self.diagnosed is None or self.stage is None or day < self.diagnosed:
            return None
        return self.stage, self.plan_category

    def planned(self, plan: Callable[[date, str, str], None]) -> None:
        """The collections the course adds, for `monitoring._collection_times`."""
        for day, panels, reason in self.collections:
            for panel in panels:
                plan(day, panel, reason)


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
    return replace(baseline, egfr=egfr, egfr_decline=decline, kidney=Course(day, cfg))


def response(u: float, cfg: dict[str, Any]) -> str:
    """What the GP does with a first low result, from a uniform draw: handbook (a repeat
    within 7 days and another at 3 months), repeat (the second of those alone) or none."""
    if u < cfg["by_the_handbook"]:
        return "handbook"
    return "repeat" if u < cfg["by_the_handbook"] + cfg["one_repeat"] else "none"


def _span(u: float, days: Sequence[int]) -> timedelta:
    """A number of days between the two of `days`, from a uniform draw."""
    return timedelta(days=days[0] + int(u * (days[1] - days[0] + 1)))


def _run_starts(egfrs: list[tuple[datetime, float]], below: float) -> list[datetime]:
    """When each run of low results began: a result below `below` after one that was not,
    or after none. `egfrs` are oldest first."""
    starts, low = [], False
    for at, value in egfrs:
        if value < below and not low:
            starts.append(at)
        low = value < below
    return starts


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

    `baseline.kidney` is the course at its start (`crossing`), and `egfr_now` the kidney
    function at the end of the history, which a medicine started must allow.
    """
    course = baseline.kidney
    assert course is not None
    cfg, person = course.cfg, record.person
    below = cfg["egfr_below"]

    def measured(course: Course) -> tuple[Episode, ...]:
        return _episodes(seed, record, replace(baseline, kidney=course), history_start, end)

    def settled(episodes: tuple[Episode, ...]) -> list[tuple[datetime, float]]:
        """The eGFRs that count, oldest first: none of an acute admission or the weeks after."""
        return sorted(kidney_failure.egfr_results(replace(record, episodes=episodes)))

    def free(day: date) -> date:
        """The next working day on which the patient is not in hospital."""
        day = working_day(day)
        while any(a.admitted <= day <= a.discharged for a in record.admissions):
            day = working_day(day + timedelta(days=1))
        return day

    def added(course: Course, day: date, panels: tuple[str, ...], reason: str) -> Course:
        return replace(course, collections=(*course.collections, (day, panels, reason)))

    def respond(course: Course, first: datetime) -> Course:
        """The course with what the GP does about a first low result collected at `first`."""
        # From a stream of the result's own day: the draws of one do not depend on how many
        # came before it.
        rng = stream(seed, "kidney course", person.id, first.date().isoformat())
        kind, soon, later = response(rng.random(), cfg), rng.random(), rng.random()
        course = replace(course, responses=(*course.responses, (first.date(), kind)))
        if kind == "none":
            return course
        raised = True  # one repeat alone has its uACR
        if kind == "handbook":
            issued = next(e.issued for e in measured(course) if e.collected == first)
            again = free(issued.date() + _span(soon, cfg["first_repeat_days"]))
            course = added(course, again, ("ACR", "EUC"), REPEAT)
            episodes = measured(course)
            found = next((v for at, v in settled(episodes) if at.date() == again), None)
            if again >= end or (found is not None and found >= below):
                return course  # not collected, or 60 or more: nothing further
            uacr = Context(replace(record, episodes=episodes), again).results().get("uacr")
            a2 = parameters()["monitoring"]["albuminuria_a2"]
            raised = uacr is not None and uacr[0].value >= a2
        at_3_months = free(first.date() + _span(later, cfg["second_repeat_days"]))
        return added(course, at_3_months, ("ACR", "EUC") if raised else ("EUC",), REPEAT)

    # Each first low result is responded to before the results after it are read: a repeat
    # of 60 or more starts the count again.
    while True:
        egfrs = settled(measured(course))
        confirmed = kidney_failure.confirmed_on(egfrs, below, cfg["confirmed_after_days"])
        answered = course.responses[-1][0] if course.responses else date.min
        first = next((s for s in _run_starts(egfrs, below) if s.date() > answered), None)
        if first is not None and (confirmed is None or first <= confirmed):
            course = respond(course, first)
        elif confirmed is None:
            return record, replace(baseline, kidney=course)
        else:
            break

    # The diagnosis: every draw is taken here, whatever comes of it.
    rng = stream(seed, "kidney course", person.id, "diagnosis")
    overlooked, wait, tests, scan, normal, review, uncoded = (rng.random() for _ in range(7))
    # A stream each for the two medicines that may start, so that neither moves the other.
    for_acei, for_paracetamol = random.Random(rng.random()), random.Random(rng.random())
    episodes = measured(course)
    began = max(s for s in _run_starts(egfrs, below) if s <= confirmed)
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
    day = free(on.issued.date() + _span(wait, cfg["seen_days"]))
    # Not a day blood is collected: what starts and stops at the diagnosis acts from its day
    # on, and would move a result of that day after the GP had read it.
    while any(e.collected.date() == day for e in episodes):
        day = free(day + timedelta(days=1))
    if day >= end:
        return record, replace(baseline, kidney=course)
    known = Context(replace(record, episodes=episodes), day).results()
    base = record  # as it was given: `applied` makes the course's changes to it
    monitoring = parameters()["monitoring"]
    uacr = known.get("uacr")
    if uacr is not None and (day - uacr[1].collected.date()).days > monitoring["fbc_every"]:
        uacr = None  # more than a year old: not what the kidney is doing now
    category = None
    if uacr is not None:
        a2, a3 = monitoring["albuminuria_a2"], monitoring["albuminuria_a3"]
        category = "A3" if uacr[0].value > a3 else "A2" if uacr[0].value >= a2 else "A1"
    row = parameters()["conditions"][CONCEPT]
    share = parameters()["coding"]["uncoded_conditions"][CONCEPT]
    entity = None if uncoded < share else row["icd11_entity"]
    entry = ConditionEntry(CONCEPT, row["label"], entity, day)
    record = adult_onset.with_condition(record, entry)
    record, stopped = _without_nsaids(record, day, cfg["nsaid_stopped"])
    started: list[MedicationEntry] = []
    # An ACE inhibitor or ARB for albuminuria, where the potassium allows it and the patient
    # has had neither: one that was stopped is not tried again, as on a specialist's advice.
    had = any(m.drug_class == "acei_arb" for m in record.medications)
    allowed = known["potassium"][0].value < _potassium_limit()
    if category in ("A2", "A3") and allowed and not had:
        started += _start(record, "acei_arb", day, for_acei, egfr_now, low=True)
        for begun in started:
            record = _started_on_advice(record, begun)
    recent = {
        p.code
        for e in episodes
        if 0 <= (day - e.collected.date()).days <= cfg["recent_test_days"]
        for p in e.panels
    }
    wanted = tuple(
        p for p in ("ACR", "FBC", "LIPIDS") if p not in recent and (p != "ACR" or uacr is None)
    )
    requested = free(day + _span(tests, cfg["first_tests_days"]))
    if wanted:
        course = added(course, requested, wanted, NEW)
    kind = "overlooked" if course.overlooked else "late" if left else "diagnosis"
    visits = [Visit(day, kind, tuple(at.date() for at in stated))]
    if stopped is not None:
        reviewed = free(day + _span(review, cfg["pain_review_days"]))
        if reviewed < end:
            visits.append(Visit(reviewed, "pain review"))
            if not _takes_paracetamol(record, reviewed):
                started += _start(record, "paracetamol", reviewed, for_paracetamol, egfr_now)
    course = replace(
        course,
        visits=tuple(visits),
        diagnosed=day,
        stage=stage_of(_egfr(on)),
        category=category,
        plan_category=category or albuminuria(record, baseline, day),
        urine=requested,
        ultrasound=(
            free(day + _span(scan, cfg["ultrasound_days"])),
            normal < cfg["normal_ultrasound"],
        ),
        stopped=stopped,
        entry=entry,
        started=tuple(started),
    )
    return applied(base, course), replace(baseline, kidney=course)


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


def applied(record: PatientRecord, course: Course) -> PatientRecord:
    """`record` with what the course's diagnosis changes in it: the condition, no NSAID from
    that day on, and the medicines started. The record itself before the diagnosis.

    A function of its own, so that the course of diabetes found in the same history can read
    the tests of a record that has these changes (simulate.py)."""
    if course.diagnosed is None or course.entry is None:
        return record
    record = adult_onset.with_condition(record, course.entry)
    record, _ = _without_nsaids(record, course.diagnosed, course.cfg["nsaid_stopped"])
    for entry in course.started:
        record = _started_on_advice(record, entry)
    return record


def _egfr(e: Episode) -> float:
    return next(r.value for p in e.panels for r in p.results if r.analyte == "egfr")


def _potassium_limit() -> float:
    """The potassium below which an ACE inhibitor or ARB is started: the limit a GP holds a
    nephrologist's advice to ([advice], confirmed 2026-12-01)."""
    return float(parameters()["advice"]["acei_arb_potassium_below"])


def _without_nsaids(
    record: PatientRecord, day: date, reason: str
) -> tuple[PatientRecord, str | None]:
    """The record with no NSAID from `day` on, and the one stopped that day, if any. One that
    would have started later is never prescribed."""
    kept: list[MedicationEntry] = []
    stopped = None
    for m in record.medications:
        if m.drug_class != "nsaid" or (m.stopped is not None and m.stopped <= day):
            kept.append(m)
        elif m.started < day:
            kept.append(replace(m, stopped=day, reason_stopped=reason))
            stopped = m.drug
    return replace(record, medications=tuple(kept)), stopped


def _takes_paracetamol(record: PatientRecord, day: date) -> bool:
    """Whether a medicine with paracetamol in it is taken on `day` or starts after it."""
    return any(
        "paracetamol" in m.drug and (m.stopped is None or m.stopped > day)
        for m in record.medications
    )


def _start(
    record: PatientRecord,
    drug_class: str,
    day: date,
    rng: random.Random,
    egfr_now: float,
    low: bool = False,
) -> list[MedicationEntry]:
    """A medicine of `drug_class` for the GP to start on `day`, as a list of one.

    Empty where the patient takes a class that is not used with it
    ([prescribing.not_together]), or no drug of it may be taken at the kidney function of the
    end of the history. `low`: it starts at its lowest strength (ruled 2026-12-18), and
    electrolytes are checked after the start, on a day drawn here
    (`MedicationEntry.check_after`), as for a medicine started on a specialist's advice.
    """
    p = parameters()
    choice, strength, coded = random.Random(rng.random()), rng.random(), rng.random()
    taken = {m.drug_class for m in record.taking(day)}
    apart = [set(pair) for pair in p["prescribing"].get("not_together", [])]
    if any(drug_class in pair and pair & taken for pair in apart):
        return []
    # The conditions of the day that are the cohort's own: none narrows the class to a
    # medicine of heart failure alone (advice._advised says why).
    held = frozenset(c.concept for c in record.conditions if c.active_on(day))
    found = _choose_drug(choice, drug_class, held & frozenset(p["conditions"]), egfr_now)
    if found is None:
        return []
    entry = _dosed(_entry(found[0], drug_class, day, found[1]), strength, lowest=low)
    if low:
        entry = replace(entry, check_after=choice.randint(*p["monitoring"]["after_start_days"]))
    if coded < p["coding"]["uncoded_medicines"]:
        entry = replace(entry, drugref=None)
    return [entry]
