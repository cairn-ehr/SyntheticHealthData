"""Atrial fibrillation that the GP finds during an adult's history (issue 20): the course's
dataclasses and its rules.

The rules are pure functions: the stroke score (CHA2DS2-VA) and the bleeding score, the chance
of an anticoagulant and the reason where none starts, which anticoagulant and at what dose, and
whether the PBS restriction is met. The design, with the maintainer's rulings, is
docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md; the values, with
their sources, are in cohort.toml, `[onset.atrial_fibrillation]`.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from typing import Any

from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.medicines import calibration_medicines, min_egfr
from synthetichealthdata.cohort.model import (
    ConditionEntry,
    MedicationEntry,
    PatientRecord,
    Result,
)
from synthetichealthdata.cohort.spec import parameters

CONCEPT = "atrial_fibrillation"
NEW = "new atrial fibrillation"
"""The reason of the collection requested at the diagnosis."""


@dataclass(frozen=True)
class Onset:
    """Every draw of one patient's event, taken before anything is read off the record."""

    due: date
    """The day drawn for the diagnosis."""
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


@dataclass(frozen=True)
class Visit:
    """A visit of the course, for its note."""

    day: date
    kind: str
    """"diagnosis" (the ECG) or "results" (the visit about the tests)."""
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
    """The blood pressure of the deciding visit, which the bleeding score goes by."""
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
    if age >= 85 and stroke >= top:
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
    if age >= 85:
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


def anticoagulant(u: float, age: int, creatinine: float, egfr: float, egfr_now: float) -> str:
    """The anticoagulant, from the uniform draw `u`: a direct one by the cohort's PBS shares,
    among those that have a `label_dose` at `egfr`, the start, and are allowed at `egfr_now`,
    the end of the history (the drug is not changed later); "warfarin" where none is."""
    shares = calibration_medicines()["anticoagulant"]["drugs"]
    options = [
        (drug, share)
        # The commonest first, whatever order the calibration file lists them in.
        for drug, share in sorted(shares.items(), key=lambda item: -item[1])
        if drug != "warfarin"
        and label_dose(drug, age, creatinine, egfr) is not None
        and egfr_now >= min_egfr(drug, "anticoagulant")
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
