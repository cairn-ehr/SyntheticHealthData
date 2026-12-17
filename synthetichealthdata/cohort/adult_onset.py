"""Type 2 diabetes that begins during an adult's history (issue 20).

Most of an adult's conditions that have tests and letters of their own predate the history. A
few patients are diagnosed with type 2 diabetes inside it, at the published rate for their age
and sex: a blood test finds it, the GP reads the result and records the diagnosis, and the
tests and medicines follow. The maintainer's rulings (2026-12-17) are in the design,
docs/superpowers/specs/2026-12-16-adult-onset-diabetes-design.md, and every value is in
cohort.toml, `[onset.type_2_diabetes]`.

`draw` decides what kind of course a patient has (`Onset`). `unfold` then plays it out: what
the GP does depends on the results, so each step reads the results so far and the collections
are measured again with the next step in place. Every collection of such a patient is measured
from a stream of its own day (`monitoring._episodes`), so a later step never changes an earlier
result, and the steps can be taken one after the other.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from synthetichealthdata.cohort.model import (
    ConditionEntry,
    Episode,
    PatientRecord,
    Result,
)
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.workdays import working_day

if TYPE_CHECKING:
    from synthetichealthdata.cohort.physiology import Baseline

CONCEPT = "type_2_diabetes"


@dataclass(frozen=True)
class Onset:
    """What is drawn for a patient whose diabetes is found during the history."""

    due: date
    """The day it can first be found."""
    level: int
    """The HbA1c that finds it, mmol/mol."""
    symptoms: bool
    overlooked: bool
    """The first raised result is not acted on until the next routine collection."""
    metformin_after: int | None
    """0: started at the diagnosis; n: after the nth 3-monthly test; None: not started."""
    reverts: bool
    """HbA1c returns to normal with diet and activity."""


@dataclass(frozen=True)
class Visit:
    """A visit about the results, for `onset_notes`."""

    day: date
    kind: str
    """diagnosis, overlooked (a diagnosis made late), doubt (an abnormal red cell check),
    below (a repeat test that is not raised) or remission."""
    tests: tuple[date, ...]
    """The collections whose HbA1c the note states, oldest first."""
    checked: date | None = None
    """The collection whose red cell check the note states."""


@dataclass(frozen=True)
class Course:
    """How far the course has got. `unfold` adds to it step by step."""

    onset: Onset
    cfg: dict[str, Any]
    tests: tuple[date, ...] = ()
    """The collections with an HbA1c and a red cell check, until the diagnosis."""
    visits: tuple[Visit, ...] = ()
    iron_from: date | None = None
    diagnosed: date | None = None
    overlooked: bool = False
    first_tests: tuple[date, tuple[str, ...]] | None = None
    """The collection requested at the diagnosis, and its panels."""
    follow_ups: tuple[date, ...] = ()
    """The four 3-monthly tests; those after the end of the history are never collected."""
    remission: date | None = None

    def usual(
        self, baseline: Baseline, record: PatientRecord, day: date, falls: dict[str, float]
    ) -> Baseline:
        """The patient's usual values on `day`: the HbA1c this course gives them, before any
        medicine started since it was found, and the iron stores and haemoglobin of one who
        is treated for iron deficiency. `falls` is cohort.toml's [effects.hba1c]."""
        cfg = self.cfg
        assert baseline.chemistry is not None and baseline.extras is not None
        level = float(self.onset.level)
        if self.tests:
            untreated = min(day, self.diagnosed or day) - self.tests[0]
            level += cfg["rise_per_year"] * max(0, untreated.days) / 365.25
            # The HbA1c that found it was measured on the medicines of that day, so their
            # effect is in it already: an SGLT2 inhibitor taken for heart failure.
            then = {m.drug_class for m in record.taking(self.tests[0])}
            level += sum(fall for cls, fall in falls.items() if cls in then)
        if self.diagnosed and day > self.diagnosed:
            since = (day - self.diagnosed).days
            if self.onset.reverts:
                gone = min(1.0, since / cfg["reverted_after_days"])
                level -= gone * (level - cfg["reverted_level"])
            else:
                gone = min(1.0, since / cfg["diet_days"])
                level -= gone * cfg["diet_share"] * max(0.0, level - cfg["diet_target"])
        ferritin, haemoglobin = baseline.extras.ferritin, baseline.haemoglobin
        if self.iron_from and day > self.iron_from:
            gone = min(1.0, (day - self.iron_from).days / cfg["iron_days"])
            ferritin += gone * max(0.0, cfg["replete_ferritin"] - ferritin)
            full = cfg["replete_haemoglobin"][record.person.sex]
            haemoglobin += gone * max(0.0, full - haemoglobin)
        return replace(
            baseline,
            haemoglobin=haemoglobin,
            chemistry=replace(baseline.chemistry, hba1c=level),
            extras=replace(baseline.extras, ferritin=ferritin),
        )

    def settled_on(self, day: date) -> bool:
        """Whether the 3-monthly tests of the first year are over, and the routine ones due."""
        return bool(self.follow_ups) and day >= self.follow_ups[-1] + timedelta(
            days=self.cfg["recent_test_days"]
        )


def chance(age: int, sex: str, years: float, prevalence: float, cfg: dict[str, Any]) -> float:
    """The chance that a person who has diabetes was diagnosed in the last `years`: the new
    diagnoses of those years among the people at risk, over the people who have it."""
    band = max(0, sum(age >= low for low in cfg["ages"]) - 1)
    return float(min(1.0, years * cfg[sex][band] / 1000 * (1 - prevalence) / prevalence))


def draw(rng: random.Random, due: date, cfg: dict[str, Any]) -> Onset:
    """Six draws, whatever the patient."""
    band_u, level_u, symptoms_u, overlooked_u, metformin_u, reverts_u = (
        rng.random() for _ in range(6)
    )
    band = cfg["bands"][-1]
    for b in cfg["bands"]:
        band_u -= b["share"]
        if band_u < 0:
            band = b
            break
    low, high = band["level"]
    if "tail_mean" in band:
        level = min(high, low + int(random.Random(level_u).expovariate(1 / band["tail_mean"])))
    else:
        level = low + int(level_u * (high - low + 1))
    by_3, by_12 = band["metformin"]
    after = None
    if metformin_u < by_3:
        after = 0 if band.get("at_once") or metformin_u < by_3 / 2 else 1
    elif metformin_u < by_12:
        after = 2 if metformin_u < (by_3 + by_12) / 2 else 3
    symptoms = symptoms_u < band["symptoms"]
    return Onset(
        due=due,
        level=level,
        symptoms=symptoms,
        overlooked=not symptoms and overlooked_u < cfg["overlooked_without_symptoms"],
        metformin_after=after,
        # Among those who start no metformin, so that both shares hold.
        reverts=after is None and reverts_u < cfg["reverts"] / (1 - by_12),
    )


def results(e: Episode) -> dict[str, Result]:
    return {r.analyte: r for p in e.panels for r in p.results}


def red_cell_doubt(found: dict[str, Result], checked: Sequence[str]) -> str | None:
    """What makes an HbA1c unreliable: the first of `checked` that is below its interval."""
    return next((a for a in checked if a in found and found[a].flag.startswith("L")), None)


def trend(readings: Sequence[float], change: float) -> str:
    """rising, steady or falling, from the first HbA1c to the last: less than `change` is
    taken for the variation from test to test."""
    moved = readings[-1] - readings[0]
    return "rising" if moved >= change else "falling" if moved <= -change else "steady"


def _collected(episodes: Sequence[Episode], day: date) -> Episode | None:
    return next((e for e in episodes if e.collected.date() == day), None)


def unfold(
    onset: Onset,
    record: PatientRecord,
    cfg: dict[str, Any],
    end: date,
    measured: Callable[[PatientRecord, Course], tuple[Episode, ...]],
    draws: random.Random,
    entry: ConditionEntry,
    metformin: Callable[[PatientRecord, date], PatientRecord],
) -> tuple[PatientRecord, Course]:
    """The record with the diagnosis and metformin, where the course gets that far before
    `end`, and the course.

    `measured` gives the collections of a record and a course so far, `entry` is the condition
    as it is recorded (its onset is set here), and `metformin` adds it to a record from a day.
    """
    # A fixed number of draws, so that no step depends on how many came before it.
    waits = [draws.random() for _ in range(40)]
    gaps = [draws.randint(*cfg["three_monthly_days"]) for _ in range(40)]

    def free(day: date) -> date:
        """The next working day on which the patient is not in hospital."""
        day = working_day(day)
        while any(a.admitted <= day <= a.discharged for a in record.admissions):
            day = working_day(day + timedelta(days=1))
        return day

    def seen(issued: datetime, n: int) -> date:
        low, high = cfg["seen_with_symptoms_days" if onset.symptoms else "seen_days"]
        return free(issued.date() + timedelta(days=low + int(waits[n] * (high - low + 1))))

    course = Course(onset, cfg)
    routine = [
        e.collected.date() for e in measured(record, course) if "routine monitoring" in e.reasons
    ]
    if onset.symptoms or not routine:
        found = free(onset.due)
    else:
        # At or last before the day it can be found, so that waiting for the next routine
        # collection does not lose the diagnoses at the end of the history.
        found = max((d for d in routine if d <= onset.due), default=routine[0])
    course = replace(course, tests=(found,))
    while course.diagnosed is None:
        n = len(course.tests) - 1
        e = _collected(measured(record, course), course.tests[-1])
        if e is None:
            return record, course  # after the end of the history
        values = results(e)
        doubt = red_cell_doubt(values, cfg["checked"])
        if onset.overlooked and n == 0 and doubt is None:
            later = [d for d in routine if d > found]
            if not later:
                return record, course
            course = replace(course, tests=(found, later[0]), overlooked=True)
            continue
        day = seen(e.issued, n)
        if day >= end:
            return record, course
        if course.overlooked:
            visit = Visit(day, "overlooked", course.tests, found)
        elif doubt is not None:
            visit = Visit(day, "doubt", course.tests, course.tests[-1])
        elif values["hba1c_ifcc"].value >= cfg["raised"]:
            visit = Visit(day, "diagnosis", course.tests, course.tests[-1])
        else:
            visit = Visit(day, "below", course.tests, course.tests[-1])
        course = replace(course, visits=(*course.visits, visit))
        if visit.kind in ("diagnosis", "overlooked"):
            course = replace(course, diagnosed=day)
        else:
            if doubt == "ferritin" and course.iron_from is None:
                course = replace(course, iron_from=day)
            again = free(course.tests[-1] + timedelta(days=gaps[n]))
            course = replace(course, tests=(*course.tests, again))
    return _after_diagnosis(
        record, course, end, measured, seen, free, gaps[-4:], waits[-2], entry, metformin
    )


def _after_diagnosis(
    record: PatientRecord,
    course: Course,
    end: date,
    measured: Callable[[PatientRecord, Course], tuple[Episode, ...]],
    seen: Callable[[datetime, int], date],
    free: Callable[[date], date],
    gaps: list[int],
    wait: float,
    entry: ConditionEntry,
    metformin: Callable[[PatientRecord, date], PatientRecord],
) -> tuple[PatientRecord, Course]:
    """The diagnosis on record, its first tests, the four 3-monthly ones, metformin and, where
    the results allow it, remission."""
    cfg, day = course.cfg, course.diagnosed
    assert day is not None
    recent = {
        p.code
        for e in measured(record, course)
        for p in e.panels
        if 0 <= (day - e.collected.date()).days <= cfg["recent_test_days"]
    }
    wanted = tuple(p for p in ("ACR", "EUC", "LIPIDS") if p not in recent)
    low, high = cfg["first_tests_days"]
    follow_ups = []
    last = day
    for gap in gaps:
        last = free(last + timedelta(days=gap))
        follow_ups.append(last)
    course = replace(
        course,
        first_tests=(free(day + timedelta(days=low + int(wait * (high - low + 1)))), wanted),
        follow_ups=tuple(follow_ups),
    )
    entry = replace(entry, onset=day)
    record = with_condition(record, entry)
    after = course.onset.metformin_after
    if after == 0:
        record = metformin(record, day)
    elif after is not None:
        e = _collected(measured(record, course), follow_ups[after - 1])
        start = seen(e.issued, after) if e else end
        if start < end:
            record = metformin(record, start)
    normal = _normal_results(record, measured(record, course), day, cfg)
    if len(normal) == cfg["normal_results"]:
        off = seen(normal[-1].issued, -1)
        if off < end:
            tests = tuple(e.collected.date() for e in normal)
            course = replace(
                course,
                remission=off,
                visits=(*course.visits, Visit(off, "remission", tests)),
            )
            record = with_condition(record, replace(entry, resolved=off))
    return record, course


def _normal_results(
    record: PatientRecord, episodes: Sequence[Episode], since: date, cfg: dict[str, Any]
) -> list[Episode]:
    """The first run of normal HbA1c results after `since` that is long enough to leave the
    diagnosis, or the run at the end of `episodes`. One collected while a glucose-lowering
    medicine is taken, or not normal, starts the count again; one collected too soon after
    the last is not counted."""
    lowering = set(parameters()["effects"]["hba1c"])
    run: list[Episode] = []
    for e in episodes:
        day = e.collected.date()
        found = results(e).get("hba1c_ifcc")
        if found is None or day <= since:
            continue
        if found.value >= cfg["normal_below"] or any(
            m.drug_class in lowering for m in record.taking(day)
        ):
            run = []
        elif not run or (day - run[-1].collected.date()).days >= cfg["months_apart_days"]:
            run.append(e)
            if len(run) == cfg["normal_results"]:
                break
    return run


def with_condition(record: PatientRecord, entry: ConditionEntry) -> PatientRecord:
    """The record with `entry` in its place by date, instead of any earlier one of it."""
    others = [c for c in record.conditions if c.concept != entry.concept]
    rows = sorted((*others, entry), key=lambda c: (c.onset, c.concept))
    return replace(record, conditions=tuple(rows))
