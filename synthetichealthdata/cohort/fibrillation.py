"""Atrial fibrillation found during an adult's history, by the GP or a hospital (issue 20): the
course's dataclasses, its rules and its medicines.

The rules are pure functions: the stroke score (CHA2DS2-VA) and the bleeding score, the chance
of an anticoagulant and the reason where none starts, which anticoagulant and at what dose, and
whether the PBS restriction is met. `rate_control` and `anticoagulated` make the medicines that
start, and `applied` puts what the course has done so far on a record. The design, with the
maintainer's rulings, is
docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md; the values, with
their sources, are in cohort.toml, `[onset.atrial_fibrillation]`.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import date, timedelta
from typing import Any, Literal

from synthetichealthdata.cohort.adult_onset import with_condition
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.kidney_diagnosis import _start, with_started, without
from synthetichealthdata.cohort.medicines import (
    _dosed,
    _entry,
    at_strength,
    calibration_medicines,
    min_egfr,
)
from synthetichealthdata.cohort.model import (
    ConditionEntry,
    Episode,
    MedicationEntry,
    PatientRecord,
    Result,
)
from synthetichealthdata.cohort.spec import parameters

CONCEPT = "atrial_fibrillation"
NEW = "new atrial fibrillation"
"""The reason of the collection requested at the diagnosis."""
SLOW = "slow ventricular rate"
"""The reason of the collection requested at a pulse below 40 (fibrillation_slow.py)."""
FOR_THE_RATE = frozenset({"beta_blocker", "digoxin", "rate_ccb"})
"""The classes that slow the ventricular rate."""
FEWER_FROM = 85
"""The age from which fewer start an anticoagulant (`anticoagulant_from_85` in cohort.toml)."""


Route = Literal["emergency", "admission", "other admission"]
"""How a hospital finds it: an emergency department that sends the patient home, an admission for
it, or an admission for something else."""


@dataclass(frozen=True)
class Hospital:
    """The hospital that finds an atrial fibrillation in place of the GP: its draws, and its days
    once `fibrillation_stay.settled` has given them. A "uniform" is a draw between 0 and 1."""

    route: Route
    sent_in: bool
    """Whether the GP sent the patient in, the same day."""
    rate_out: int
    """The ventricular rate on leaving, a minute."""
    length: float
    """A uniform for the hours in the department, or the nights of the stay."""
    found: float
    """A uniform for the day of another admission on which it is found."""
    starts: float
    """A uniform for whether the hospital starts the anticoagulant of a patient who gets one,
    against `starts` of the route in cohort.toml."""
    keeps_nsaid: bool
    """Whether the patient goes on taking an NSAID that the hospital stops."""
    visit: float
    """A uniform for the days until the GP's visit."""
    named: bool
    """Whether the summary of another admission names it among the diagnoses."""
    arrived: date | None = None
    """The day of the visit to the department or of the admission; None until it is settled, and
    where the record ends before the patient has left."""
    left: date | None = None
    """The day the patient went home; None as `arrived`."""


@dataclass(frozen=True)
class Onset:
    """Every draw of one patient's event, taken before anything is read off the record."""

    due: date
    """The day drawn for the diagnosis; for one a hospital makes, the day it is found once that
    is settled."""
    symptom: str | None
    """What the patient comes with; None where the pulse is found at a visit for something else."""
    rate: int
    """The ventricular rate on the ECG of the diagnosis, a minute."""
    start: float
    """A uniform draw for whether an anticoagulant starts, against `chance`."""
    drug: float
    """A uniform draw for which anticoagulant (`anticoagulant`)."""
    days: tuple[float, float, float, float]
    """Uniform draws for the days of the collection, the results visit, the echocardiogram and
    the review."""
    uncoded: float
    """A uniform draw for whether the condition is written without a code."""
    hospital: Hospital | None = None
    """The hospital that finds it; None where the GP does."""


@dataclass(frozen=True)
class Visit:
    """A visit of the course, for its note."""

    day: date
    kind: Literal[
        "diagnosis", "sent in", "after hospital", "results", "pain review", "kidneys", "pulse"
    ]
    """"diagnosis" (the ECG), or where a hospital finds it "sent in" (to it, the same day) and
    "after hospital"; "results" (the visit about the tests), "pain review" (after an NSAID that
    stopped for the anticoagulant), "kidneys" (the anticoagulant changed for them) or "pulse" (taken
    again after a slow one)."""
    tests: tuple[date, ...] = ()
    """The collections whose results the note states, oldest first."""


@dataclass(frozen=True)
class Decision:
    """Whether an anticoagulant starts, and what the deciding note says about it."""

    day: date
    """The day of the visit that decides."""
    stroke: tuple[int, tuple[str, ...]]
    """The stroke score and its items (`score`)."""
    bleeding: tuple[int, tuple[str, ...]]
    """The bleeding score and its items (`bleeding_score`)."""
    started: str | None
    """The anticoagulant that starts; None where none does."""
    reason: str | None
    """Why none starts (`reason`); None where one does."""
    by_hospital: bool = False
    """Whether the hospital that found it started the anticoagulant, in place of the GP."""


@dataclass(frozen=True)
class Answer:
    """What the GP does about one pulse: a slow one, or the one taken again after it
    (fibrillation_slow.py)."""

    day: date
    """The day of the note that states the pulse."""
    line: str
    """What its plan says."""
    stopped: tuple[str, ...] = ()
    """The medicines for the rate that stop."""
    reduced: MedicationEntry | None = None
    """The medicine that goes on at a lower dose, from `day` on."""
    rise: float = 0.0
    """How much faster the later pulses are for it, a minute."""
    looks_again: bool = False
    """Whether the next pulse is read as the one taken again after this one."""
    referred: bool = False
    """Whether a cardiologist's review is asked for."""
    again: date | None = None
    """The day of a visit for the pulse alone; None where another visit serves."""
    tests: date | None = None
    """The day blood is collected to look for the cause."""
    panels: tuple[str, ...] = ()
    """What is asked for of it, beside what is collected that day anyway."""


@dataclass(frozen=True)
class Course:
    """How far the course has got."""

    onset: Onset
    """The draws of the event."""
    cfg: dict[str, Any]
    """`[onset.atrial_fibrillation]` of cohort.toml."""
    diagnosed: date | None = None
    """The day of the ECG; None before the diagnosis is played."""
    entry: ConditionEntry | None = None
    """The condition as the diagnosis puts it on record."""
    collections: tuple[tuple[date, tuple[str, ...], str], ...] = ()
    """(day, panels, reason) of the collections the course adds."""
    visits: tuple[Visit, ...] = ()
    """The visits that get a note of their own, oldest first."""
    pressure: tuple[int, int] | None = None
    """The blood pressure of the GP's deciding visit, which the bleeding score goes by; None where
    the hospital decided (`hospital_pressure`)."""
    decision: Decision | None = None
    """What was decided about an anticoagulant; None where the history ends before."""
    started: tuple[MedicationEntry, ...] = ()
    """The medicines the course starts, oldest first."""
    stopped: tuple[tuple[str, date], ...] = ()
    """(drug class, day) of what stops because an anticoagulant starts."""
    echo: date | None = None
    """The day of the echocardiogram."""
    kidney_every: tuple[date, int] | None = None
    """(from this day, days between tests): the closer watch on the kidneys."""
    tests: Episode | None = None
    """What the hospital that found it measured that day. Its summary states it, and the GP reads
    it there: it is not among the record's episodes, as no laboratory sends it to the GP."""
    hospital_pressure: tuple[int, int] | None = None
    """The blood pressure in hospital, by which it weighed the bleeding risk."""
    answers: tuple[Answer, ...] = ()
    """What the GP did about slow pulses, oldest first."""

    def known(self, episodes: tuple[Episode, ...]) -> tuple[Episode, ...]:
        """What the GP has to go by: `episodes` and the hospital's own tests, in the order they
        were collected, as `rendering.Context` reads them."""
        if self.tests is None:
            return episodes
        return tuple(sorted((*episodes, self.tests), key=lambda e: e.collected))

    def planned(self, plan: Callable[[date, str, str], None]) -> None:
        """The collections the course adds, for `monitoring._collection_times`."""
        for day, panels, reason in self.collections:
            for panel in panels:
                plan(day, panel, reason)


def _active(record: PatientRecord, day: date) -> set[str]:
    """The conditions on record and current on `day`."""
    return {c.concept for c in record.conditions if c.active_on(day)}


def score(record: PatientRecord, day: date) -> tuple[int, tuple[str, ...]]:
    """The stroke score on `day` (CHA2DS2-VA, without the stroke, which no adult of the cohort
    has), and the items it counts, in the words of the note."""
    age = record.person.age_on(day)
    has = _active(record, day)
    points = 0
    items = []
    if age >= 75:
        points, items = 2, ["age 75 or over"]
    elif age >= 65:
        points, items = 1, ["age 65 to 74"]
    for item, concepts in (
        ("heart failure", {"heart_failure"}),
        ("hypertension", {"hypertension"}),
        ("diabetes", {"type_1_diabetes", "type_2_diabetes"}),
        ("coronary disease", {"ischaemic_heart_disease"}),
    ):
        if has & concepts:
            points += 1
            items.append(item)
    return points, tuple(items)


def bleeding_score(
    record: PatientRecord, day: date, systolic: int, results: Mapping[str, Result]
) -> tuple[int, tuple[str, ...]]:
    """The bleeding score on `day` (HAS-BLED, only what stays after what can be corrected is
    corrected; call 4 of the design) and its items, 1 point each.

    `systolic` is the last blood pressure read up to `day`, and `results` the latest result of
    each analyte; one that is not there counts nothing. An antiplatelet or NSAID counts nothing,
    because it stops when the anticoagulant starts.
    """
    items = []
    if record.person.age_on(day) > 65:
        items.append("age over 65")
    if systolic > 160:
        items.append("systolic pressure over 160")
    creatinine = results.get("creatinine")
    if "haemodialysis" in _active(record, day):
        items.append("dialysis")
    elif creatinine is not None and creatinine.value >= 200:
        items.append("creatinine 200 umol/L or more")
    haemoglobin = results.get("haemoglobin")
    if haemoglobin is not None and haemoglobin.flag.startswith("L"):
        printed = f"{haemoglobin.value:.{ANALYTES['haemoglobin'].decimals}f}"
        items.append(f"haemoglobin {printed} g/L")
    return len(items), tuple(items)


def chance(stroke: int, bleeding: int, age: int, cfg: Mapping[str, Any]) -> float:
    """The chance that an anticoagulant starts: by the stroke score, lower from 85, and with
    the odds lowered where the bleeding score is the higher."""
    shares = cfg["anticoagulant_at"]
    top = len(shares) - 1
    p = float(shares[min(stroke, top)])
    if age >= FEWER_FROM and stroke >= top:
        p = float(cfg["anticoagulant_from_85"])
    if bleeding > stroke:
        odds = cfg["bleeding_higher_odds"] * p / (1 - p)
        p = odds / (1 + odds)
    return p


def reason(stroke: int, bleeding: int, age: int) -> str:
    """Why the note says none starts: the first of these that applies (call 5 of the design,
    call 8 of the plan)."""
    if stroke == 0:
        return "score 0"
    if bleeding > stroke:
        return "bleeding"
    if age >= FEWER_FROM:
        return "fall"
    return "score 1" if stroke == 1 else "prefers"


def label_dose(drug: str, age: int, creatinine: float, egfr: float) -> str | None:
    """The strength a direct anticoagulant starts at (`[onset.atrial_fibrillation.dose]`), or
    None where the drug does not start at this kidney function."""
    rule = parameters()["onset"][CONCEPT]["dose"][drug]
    if egfr < rule.get("least_egfr", min_egfr(drug, "anticoagulant")):
        return None
    if drug == "apixaban":
        reduced = age >= rule["age"] and creatinine >= rule["creatinine"]
    elif drug == "rivaroxaban":
        reduced = egfr < rule["egfr_below"]
    else:
        reduced = age >= rule["age"] or egfr <= rule["egfr_at_most"]
    return str(rule["reduced" if reduced else "usual"])


def anticoagulant(u: float, age: int, creatinine: float, egfr: float) -> str:
    """The anticoagulant, from the uniform draw `u`: a direct one by the cohort's PBS shares,
    among those that have a `label_dose` at `egfr`, the kidney function the GP reads that day;
    "warfarin" where none has. What it is later decides nothing here (ruled 2026-12-30):
    `fibrillation_course` changes the drug when the kidneys no longer allow it."""
    shares = calibration_medicines()["anticoagulant"]["drugs"]
    options = [
        (drug, share)
        # The commonest first and equal shares by name, whatever the calibration file's order.
        for drug, share in sorted(shares.items(), key=lambda item: (-item[1], item[0]))
        if drug != "warfarin" and label_dose(drug, age, creatinine, egfr) is not None
    ]
    left = u * sum(share for _, share in options)
    for drug, share in options:
        left -= share
        if left < 0:
            return str(drug)
    return str(options[-1][0]) if options else "warfarin"


def pbs_met(record: PatientRecord, day: date) -> bool:
    """Whether a direct anticoagulant can be a PBS script on `day`: age 75 or over,
    hypertension, diabetes or heart failure (the restriction also names a prior stroke or TIA,
    which no adult of the cohort has)."""
    listed = {"hypertension", "type_1_diabetes", "type_2_diabetes", "heart_failure"}
    return record.person.age_on(day) >= 75 or bool(_active(record, day) & listed)


def rate_control(
    record: PatientRecord, day: date, rate: int, rng: random.Random, egfr_now: float
) -> list[MedicationEntry]:
    """The medicine the GP starts on `day` for a ventricular rate of `rate` a minute, as a list
    of one; empty below `rate_treated_from`, and for a patient who takes digoxin already (call 7
    of the plan).

    Digoxin beside a beta blocker that is taken already, and for asthma with heart failure, which
    bars both a beta blocker and diltiazem; diltiazem for asthma; for heart failure one of its
    own beta blockers (call 6 of the design); metoprolol for everyone else. `egfr_now` is the
    kidney function at the end of the history. One draw is taken from `rng` in every case.
    """
    p, own = parameters(), random.Random(rng.random())
    has, takes = _active(record, day), {m.drug_class for m in record.taking(day)}
    if rate < p["onset"][CONCEPT]["rate_treated_from"] or "digoxin" in takes:
        return []
    if "beta_blocker" in takes or {"asthma", "heart_failure"} <= has:
        entry = at_strength(_entry("digoxin", "digoxin", day, None), "62.5 micrograms")
    elif "asthma" in has:
        entry = at_strength(_entry("diltiazem", "rate_ccb", day, None), "180 mg")
        entry = replace(entry, strength=f"CR {entry.strength}")  # ruled 2027-01-01, as "XR"
    elif "heart_failure" in has:
        return _start(record, "beta_blocker", day, own, egfr_now, low=True)
    else:
        entry = _entry("metoprolol tartrate", "beta_blocker", day, None)
        entry = at_strength(entry, "50 mg", "half a tablet twice daily")
    if own.random() < p["coding"]["uncoded_medicines"]:
        entry = replace(entry, drugref=None)
    return [entry]


def anticoagulated(
    record: PatientRecord, day: date, drug: str, strength: str | None, u: float
) -> MedicationEntry:
    """The anticoagulant `drug` started on `day`: a direct one at `strength` (`label_dose`), with
    its PBS item only where `pbs_met`; warfarin, whose `strength` is None and whose item has no
    restriction, at the strength the uniform draw `u` picks."""
    entry = _entry(drug, "anticoagulant", day, None)
    if strength is None:
        return _dosed(entry, u)
    entry = at_strength(entry, strength)
    return entry if pbs_met(record, day) else replace(entry, pbs_code=None)


def stopped(record: PatientRecord, course: Course) -> PatientRecord:
    """`record` without the classes the course stops, each from its day on."""
    for drug_class, day in course.stopped:
        record, _ = without(record, drug_class, day, _why_stopped(course, day))
    return record


def _why_stopped(course: Course, day: date) -> str:
    """The reason on record of a medicine that the course stops on `day`: the anticoagulant that
    starts, or has started before, where a patient went on with what the hospital stopped."""
    after = course.decision is not None and course.decision.day < day
    return str(course.cfg["reason_stopped_after" if after else "reason_stopped"])


def nsaid_stopped(record: PatientRecord, course: Course) -> str | None:
    """The NSAID that stopped on `record`, one with the course on it, because the anticoagulant
    started; None where none was taken. `Course.stopped` names the class in either case."""
    whys = {d: _why_stopped(course, d) for drug_class, d in course.stopped if drug_class == "nsaid"}
    return next(
        (
            m.drug
            for m in record.medications
            if m.drug_class == "nsaid" and m.stopped in whys and m.reason_stopped == whys[m.stopped]
        ),
        None,
    )


def applied(record: PatientRecord, course: Course) -> PatientRecord:
    """`record` with what the course changes in it so far: the condition, what the pulse follows
    from then on, the medicines that stop and those that start, each until the record itself
    changes it (`with_started`). The record itself before the diagnosis."""
    if course.diagnosed is None or course.entry is None:
        return record
    record = stopped(with_condition(record, course.entry), course)
    begun = next((m.started for m in course.started if m.drug_class in FOR_THE_RATE), None)
    onset = course.onset
    later = onset.hospital.rate_out if onset.hospital is not None else onset.rate
    record = replace(record, irregular_from=(course.diagnosed, onset.rate, begun, later, ()))
    for entry in course.started:
        record = with_started(record, entry, course.cfg)
    return record


def slowed(record: PatientRecord, day: date) -> bool:
    """Whether a medicine that the course started for the rate has lowered the pulse of `day`: from
    `pulse_fall_days` after its start, where the rate it follows is one the GP treats, and while
    one was taken until the day before, whichever it is by then."""
    if record.irregular_from is None:
        return False
    _, _, begun, later, _ = record.irregular_from
    cfg = parameters()["onset"][CONCEPT]
    return (
        begun is not None
        and later >= cfg["rate_treated_from"]
        and (day - begun).days >= cfg["pulse_fall_days"]
        and any(m.drug_class in FOR_THE_RATE for m in record.taking(day - timedelta(days=1)))
    )


def pulse(record: PatientRecord, day: date, drawn: int) -> tuple[int, str]:
    """The pulse a note of `day` states, and its rhythm: "regular" or "irregularly irregular".

    `drawn` is the usual draw, about 72 a minute, which each note writer takes from its own stream;
    no draw is taken here. It is the pulse itself but for a patient whose atrial fibrillation was
    found in the history (`PatientRecord.irregular_from`), from that day on. Then it is the rate of
    the ECG on the day itself, and later the same rate, or the one on leaving the hospital that
    found it, varied by the distance of the draw from 72. It is `pulse_fall` lower where the course
    started a medicine for the rate (`slowed`), and only from `rate_treated_from`: a lower rate on
    leaving the hospital has the medicine in it already. What is then below `usual_rate` is brought
    nearer to it (`slow_kept`): a slow reading is partly chance, which the draw adds again. It is
    higher again from the day after the GP stopped or reduced a medicine for a slow pulse
    (`Answer.rise`). A treated pulse can so be over 110 on a day (ruled 2027-01-02).
    The draw has a standard deviation of 9; in 2,812 outpatients with permanent atrial fibrillation
    one patient's varied between visits by 9.7 (a variance of 95). "Increased Heart Rate Is
    Associated With Higher Mortality in Patients With Atrial Fibrillation (AF)"
    https://doi.org/10.1161/JAHA.115.002031
    """
    irregular = "irregularly irregular"
    if record.irregular_from is None or day < record.irregular_from[0]:
        return drawn, irregular if CONCEPT in _active(record, day) else "regular"
    found, rate, _, later, raised = record.irregular_from
    if day == found:
        return rate, irregular
    cfg = parameters()["onset"][CONCEPT]
    usual: float = later - (cfg["pulse_fall"] if slowed(record, day) else 0)
    usual -= (1 - cfg["slow_kept"]) * min(0, usual - cfg["usual_rate"])
    usual += sum(rise for on, rise in raised if on < day)
    return round(usual + drawn - 72), irregular
