"""The diagnosis of chronic kidney disease during an adult's history: what it brings.

Two modules find the disease: `kidney_onset` by an eGFR that stays below 60, and
`kidney_albuminuria` by an albumin/creatinine ratio (ACR) that stays raised. Each plays a `Course`
up to the diagnosis and calls `diagnosed` here for the rest: the condition, an NSAID stopped, an ACE
inhibitor or ARB started for albuminuria, the tests, the ultrasound and the review. `applied` puts
those changes on a record.
The rulings are in docs/superpowers/specs/2026-12-17-adult-onset-ckd-design.md, the values in
cohort.toml, `[onset.ckd]`, and the notes and reports in `kidney_notes`.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from typing import Any

from synthetichealthdata.cohort import adult_onset
from synthetichealthdata.cohort.advice import _started_on_advice
from synthetichealthdata.cohort.medicines import _choose_drug, _dosed, _entry
from synthetichealthdata.cohort.model import (
    ConditionEntry,
    Episode,
    MedicationEntry,
    PatientRecord,
)
from synthetichealthdata.cohort.monitoring import albuminuria
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context, albuminuria_category
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.visits import blood_pressure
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
    collection), overlooked (two low results were in front of the GP and passed over),
    albuminuria (by a ratio that stayed raised) or pain review."""
    tests: tuple[date, ...] = ()
    """The collections whose eGFR the note states, oldest first: every one below 60. For
    albuminuria, those whose ratio it states, every one raised."""


@dataclass(frozen=True)
class Course:
    """How far the course has got. `played` adds to it step by step."""

    crosses: date | None
    """The day the usual eGFR is 60; None for a course that follows the albumin/creatinine ratio
    alone (`kidney_albuminuria`)."""
    cfg: dict[str, Any]
    responses: tuple[tuple[date, str], ...] = ()
    """(the collection of a first low result, what the GP does with it: `kidney_onset.response`)."""
    ratio: dict[str, Any] | None = None
    """The shares by which the patient's albumin/creatinine ratio is followed ([onset.albuminuria],
    or those of an adult who had glomerulonephritis as a child); None where it is not followed."""
    yearly: bool = False
    """Whether a ratio is added to the routine collections every year from the first day, for a
    patient who would have none otherwise (`kidney_albuminuria.followed`)."""
    years: tuple[bool, ...] = ()
    """For one who has a ratio in some years only (an adult of a remote community, with diabetes
    or without): whether it comes with each routine collection at which it is due, in turn: one a
    year, and none within 11 months of a ratio. Empty for every year."""
    ratio_responses: tuple[tuple[date, str], ...] = ()
    """(the collection of a first raised ratio, what the GP does with it: "repeat" or "none")."""
    collections: tuple[tuple[date, tuple[str, ...], str], ...] = ()
    """(day, panels, reason) of the collections the course adds: the repeats, and the tests
    requested at the diagnosis."""
    confirmed: date | None = None
    """The collection of the result that met the handbook's rule."""
    overlooked: bool = False
    visits: tuple[Visit, ...] = ()
    diagnosed: date | None = None
    stage: str | None = None
    """By the eGFR the diagnosis was made on, or for a ratio the latest usual one: G3a or worse, or
    with albuminuria G1 or G2 too."""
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
    pressure: tuple[int, int] | None = None
    """The blood pressure read at the visit of the diagnosis, before any medicine starts at it:
    what `pressure_allows` goes by, and the reading the note of the visit states."""
    barred: bool = False
    """Whether that pressure alone kept an ACE inhibitor or ARB from starting: the note says so."""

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


def span(u: float, days: Sequence[int]) -> timedelta:
    """A number of days between the two of `days`, from a uniform draw."""
    return timedelta(days=days[0] + int(u * (days[1] - days[0] + 1)))


def free_day(record: PatientRecord, day: date) -> date:
    """The next working day on which the patient is not in hospital."""
    day = working_day(day)
    while any(a.admitted <= day <= a.discharged for a in record.admissions):
        day = working_day(day + timedelta(days=1))
    return day


def visit_day(
    record: PatientRecord, episodes: tuple[Episode, ...], on: Episode, wait: float
) -> date:
    """The day of the visit about the result of `on`, from the uniform draw `wait`.

    Not a day blood is collected: what starts and stops at the diagnosis acts from its day
    on, and would move a result of that day after the GP had read it.
    """
    seen = parameters()["onset"][CONCEPT]["seen_days"]
    day = free_day(record, on.issued.date() + span(wait, seen))
    while any(e.collected.date() == day for e in episodes):
        day = free_day(record, day + timedelta(days=1))
    return day


def added(course: Course, day: date, panels: tuple[str, ...], reason: str) -> Course:
    """The course with one more collection."""
    return replace(course, collections=(*course.collections, (day, panels, reason)))


def diagnosed(
    rng: random.Random,
    record: PatientRecord,
    baseline: Baseline,
    course: Course,
    episodes: tuple[Episode, ...],
    visit: Visit,
    stage: str | None,
    end: date,
    egfr_now: float,
) -> tuple[PatientRecord, Baseline]:
    """The record and the usual values with the diagnosis made at `visit`, at `stage`.

    `episodes` are the results so far, `end` the last day of the history and `egfr_now` the
    kidney function on it, which a medicine started must allow. Every draw is taken from `rng`,
    whatever comes of it.
    """
    cfg, day = course.cfg, visit.day
    tests, scan, normal, review, uncoded = (rng.random() for _ in range(5))
    # A stream each for the two medicines that may start, so that neither moves the other.
    for_acei, for_paracetamol = random.Random(rng.random()), random.Random(rng.random())
    # And one for the blood pressure of the visit and what the GP makes of it: drawn last, so
    # that the draws above are as they were before there was this one.
    for_pressure = random.Random(rng.random())
    known = Context(replace(record, episodes=episodes), day).results()
    base = record  # as it was given: `applied` makes the course's changes to it
    monitoring = parameters()["monitoring"]
    uacr = known.get("uacr")
    if uacr is not None and (day - uacr[1].collected.date()).days > monitoring["fbc_every"]:
        uacr = None  # more than a year old: not what the kidney is doing now
    category = albuminuria_category(uacr[0].value) if uacr is not None else None
    row = parameters()["conditions"][CONCEPT]
    share = parameters()["coding"]["uncoded_conditions"][CONCEPT]
    entity = None if uncoded < share else row["icd11_entity"]
    entry = ConditionEntry(CONCEPT, row["label"], entity, day)
    record = adult_onset.with_condition(record, entry)
    record, stopped = without(record, "nsaid", day, cfg["nsaid_stopped"])
    started: list[MedicationEntry] = []
    # An ACE inhibitor or ARB for albuminuria, where the potassium and the blood pressure allow
    # it and the patient has had neither: one that was stopped is not tried again, as on a
    # specialist's advice. Of those who may start, a share do at this visit (ruled 2026-12-25).
    had = any(m.drug_class == "acei_arb" for m in record.medications)
    allowed = known["potassium"][0].value < _potassium_limit()
    pressure = blood_pressure(record, day, for_pressure, parameters()["blood_pressure"])
    high = any(c.concept == "hypertension" and c.active_on(day) for c in record.conditions)
    prescribed = for_pressure.random() < cfg["acei_arb_started"]
    considered = category in ("A2", "A3") and allowed and not had
    barred = considered and not pressure_allows(high, pressure, category, cfg)
    if considered and not barred and prescribed:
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
    requested = free_day(record, day + span(tests, cfg["first_tests_days"]))
    if wanted:
        course = added(course, requested, wanted, NEW)
    visits = [visit]
    if stopped is not None:
        reviewed, relief = pain_review(record, day, review, for_paracetamol, egfr_now)
        if reviewed < end:
            visits.append(Visit(reviewed, "pain review"))
            started += relief
    course = replace(
        course,
        visits=tuple(visits),
        diagnosed=day,
        stage=stage,
        category=category,
        plan_category=category or albuminuria(record, baseline, day),
        urine=requested,
        ultrasound=(
            free_day(record, day + span(scan, cfg["ultrasound_days"])),
            normal < cfg["normal_ultrasound"],
        ),
        stopped=stopped,
        entry=entry,
        started=tuple(started),
        pressure=pressure,
        barred=barred,
    )
    return applied(base, course), replace(baseline, kidney=course)


def pressure_allows(
    hypertensive: bool, pressure: tuple[int, int], category: str | None, cfg: dict[str, Any]
) -> bool:
    """Whether a blood pressure of `pressure` (systolic, diastolic) allows an ACE inhibitor or
    ARB to start for albuminuria of `category` (ruled 2026-12-25).

    With high blood pressure on record (`hypertensive`), or a reading at or over
    `acei_arb_from_pressure` in either number; with A3 at a normal pressure too; and never
    with a systolic under `acei_arb_not_below_systolic` ([onset.ckd] gives the sources).
    """
    systolic, diastolic = pressure
    from_systolic, from_diastolic = cfg["acei_arb_from_pressure"]
    raised = hypertensive or systolic >= from_systolic or diastolic >= from_diastolic
    return systolic >= cfg["acei_arb_not_below_systolic"] and (raised or category == "A3")


def applied(record: PatientRecord, course: Course) -> PatientRecord:
    """`record` with what the course's diagnosis changes in it: the condition, no NSAID from
    that day on, and the medicines started. The record itself before the diagnosis.

    A function of its own, so that the course of diabetes found in the same history can read
    the tests of a record that has these changes (simulate.py)."""
    if course.diagnosed is None or course.entry is None:
        return record
    record = adult_onset.with_condition(record, course.entry)
    record, _ = without(record, "nsaid", course.diagnosed, course.cfg["nsaid_stopped"])
    # Atrial fibrillation has the words for a medicine that is changed, as this has its pain review.
    reasons = parameters()["onset"]["atrial_fibrillation"]
    for entry in course.started:
        record = with_started(record, entry, reasons)
    return record


def with_started(
    record: PatientRecord, entry: MedicationEntry, reasons: Mapping[str, Any]
) -> PatientRecord:
    """The record with `entry`, a medicine a course starts, until the record itself changes it.
    `reasons` has the words for why it then stops. For this course and that of atrial fibrillation.

    Ruled by the maintainer, 2026-12-30: "a patient's history must match chronology. If a beta
    blocke is introduced for rate control at an earlier time, it may be changed to a different one
    (e.g. with more emphasis on heart failure rather than rate control), but not a second one added.
    The future must not inform the past - it must be the other way around." So the choice of the
    course's medicine never looks at a later one of its class. Where the record starts one, the
    course's stops that day: for another drug, or for the same drug at another strength or with
    other directions. The very same prescription is no change: the course's row runs on, and the
    record's own, which would only say it again, is left out. Two later medicines are of another
    class and change the course's all the same: paracetamol with codeine a regular paracetamol, and
    a beta blocker the diltiazem started for the rate.
    """
    later = [
        m
        for m in record.medications
        if m.started > entry.started
        and (
            m.drug_class == entry.drug_class
            or (m.drug_class, entry.drug_class) == ("beta_blocker", "rate_ccb")
            or ("paracetamol" in m.drug and "paracetamol" in entry.drug)
        )
    ]
    for m in sorted(later, key=lambda m: m.started):
        if entry.stopped is not None:
            break
        if (m.drug, m.strength, m.directions) == (entry.drug, entry.strength, entry.directions):
            # The one prescription ends when the record's own would have.
            entry = replace(entry, stopped=m.stopped, reason_stopped=m.reason_stopped)
            kept = tuple(x for x in record.medications if x is not m)
            record = replace(record, medications=kept)
        else:
            why = reasons["reason_dose_changed" if m.drug == entry.drug else "reason_changed"]
            entry = replace(entry, stopped=m.started, reason_stopped=why.format(drug=m.drug))
    return _started_on_advice(record, entry)


def _egfr(e: Episode) -> float:
    return next(r.value for p in e.panels for r in p.results if r.analyte == "egfr")


def _potassium_limit() -> float:
    """The potassium below which an ACE inhibitor or ARB is started: the limit a GP holds a
    nephrologist's advice to ([advice], confirmed 2026-12-01)."""
    return float(parameters()["advice"]["acei_arb_potassium_below"])


def without(
    record: PatientRecord, drug_class: str, day: date, reason: str
) -> tuple[PatientRecord, str | None]:
    """The record with no medicine of `drug_class` from `day` on, and the drug stopped that day,
    if any, with `reason` on its row. One that would have started later is never prescribed."""
    kept: list[MedicationEntry] = []
    stopped = None
    for m in record.medications:
        if m.drug_class != drug_class or (m.stopped is not None and m.stopped <= day):
            kept.append(m)
        elif m.started < day:
            kept.append(replace(m, stopped=day, reason_stopped=reason))
            stopped = m.drug
    return replace(record, medications=tuple(kept)), stopped


def pain_review(
    record: PatientRecord, stopped: date, wait: float, rng: random.Random, egfr_now: float
) -> tuple[date, list[MedicationEntry]]:
    """The day of the pain management review that follows an NSAID stopped on `stopped`, from the
    uniform draw `wait`, and the paracetamol the GP starts at it, as a list of one: empty where
    the patient takes some that day. One that the record starts later decides nothing here (ruled
    2026-12-30); `with_started` makes the two agree. For this course and that of atrial
    fibrillation."""
    days = parameters()["onset"][CONCEPT]["pain_review_days"]
    day = free_day(record, stopped + span(wait, days))
    if any("paracetamol" in m.drug for m in record.taking(day)):
        return day, []
    return day, _start(record, "paracetamol", day, rng, egfr_now)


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
    # Extrapolated, it is below 0 for some with stage 5, which would bar a drug without a limit.
    kidneys = max(0.0, egfr_now)
    found = _choose_drug(choice, drug_class, held & frozenset(p["conditions"]), kidneys)
    if found is None:
        return []
    entry = _dosed(_entry(found[0], drug_class, day, found[1]), strength, lowest=low)
    if low:
        entry = replace(entry, check_after=choice.randint(*p["monitoring"]["after_start_days"]))
    if coded < p["coding"]["uncoded_medicines"]:
        entry = replace(entry, drugref=None)
    return [entry]
