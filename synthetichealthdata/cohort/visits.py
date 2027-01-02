"""Visits to the GP, and what is measured at them.

Blood pressure is in the record, and follows the medicines the patient takes on the day
([blood_pressure] in cohort.toml). A progress note states the reading of its own visit, so
the note and the record cannot differ.
"""

from __future__ import annotations

import math
import random
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    Encounter,
    Observation,
    PatientRecord,
)
from synthetichealthdata.cohort.workdays import working_day

REPEAT = "repeat of a low eGFR"
"""The reason of a repeat that the GP asked for a few days before it (kidney_onset.py)."""

REPEAT_UACR = "repeat of a raised uACR"
"""The same of a first raised albumin/creatinine ratio (kidney_albuminuria.py)."""

REQUESTED_AT_A_VISIT = frozenset(
    {"routine monitoring", "diabetes review", "symptoms of diabetes", REPEAT, REPEAT_UACR}
)
"""The reasons of a collection that a GP requested at a visit up to a week before it; a
repeat of a low eGFR up to 3 days before, so that the visit is after the result it repeats."""

BP_UNIT, RATE_UNIT = "mm[Hg]", "/min"


def untreated_pressure(
    rng: random.Random, hypertensive: bool, cfg: dict[str, Any]
) -> tuple[float, float]:
    """A patient's usual blood pressure without medicines. Systolic and diastolic move
    together: one draw places the patient in both distributions, a second adds to diastolic."""
    usual = cfg["with_hypertension" if hypertensive else "without_hypertension"]
    z, own = rng.gauss(0, 1), rng.gauss(0, 1)
    systolic = usual["systolic"][0] + usual["systolic"][1] * z
    diastolic = usual["diastolic"][0] + usual["diastolic"][1] * (0.6 * z + 0.8 * own)
    return systolic, diastolic


def blood_pressure(
    record: PatientRecord, day: date, rng: random.Random, cfg: dict[str, Any]
) -> tuple[int, int]:
    """A reading on `day`: the usual untreated pressure, less the fall for each lowering
    class taken until the day before, with the variation of one reading. A medicine that
    starts on `day` has not lowered it, and one that stops on `day` still has: the reading is
    the one that the change was made on."""
    taken = {m.drug_class for m in record.taking(day - timedelta(days=1))}
    classes = taken & set(cfg["classes"])
    fall_s, fall_d = cfg["fall_per_class"]
    sd_s, sd_d = cfg["reading_sd"]
    low_s, low_d = cfg["floor"]
    systolic = record.untreated_bp[0] - fall_s * len(classes) + rng.gauss(0, sd_s)
    diastolic = record.untreated_bp[1] - fall_d * len(classes) + rng.gauss(0, sd_d)
    systolic = max(low_s, systolic)
    return round(systolic), round(min(systolic - 20, max(low_d, diastolic)))


HOSPITAL_RESULTS = {
    # key of a discharge summary's hospital_results: (kind, unit). A pair of values is the
    # one on admission and the one at discharge.
    "creatinine_umol_l": ("hospital_creatinine", "umol/L"),
    "potassium_mmol_l": ("hospital_potassium", "mmol/L"),
    "nt_probnp_ng_l": ("nt_probnp", "ng/L"),
    "weight_kg": ("weight", "kg"),
    "crp_mg_l": ("hospital_crp", "mg/L"),
    "white_cell_count": ("hospital_white_cell_count", "10*9/L"),
    "curb65": ("curb65", "{score}"),
}


TESTED = ("creatinine_umol_l", "potassium_mmol_l")
"""The results that are of the day a new condition was tested, where it was."""


def hospital_observations(summary: Document) -> list[Observation]:
    """What a discharge summary reports the hospital measured, as observations of the record
    (issue 27: they were in the summary's text and facts only). Each carries the summary's
    id. A result on admission is dated the day of admission and one at discharge the day of
    discharge, at the time the summary was written: the summary gives no times. The kidney tests
    for a condition found there (`new_condition`) are of the day it was tested."""
    tested = (summary.facts.get("new_condition") or {}).get("tested")
    found = []

    def on(day: str) -> datetime:
        return summary.written - (summary.written.date() - date.fromisoformat(day))

    for key, value in summary.facts["hospital_results"].items():
        if key not in HOSPITAL_RESULTS:
            continue  # the baseline creatinine is the GP's own earlier result
        kind, unit = HOSPITAL_RESULTS[key]
        values = value if isinstance(value, list) else [value]
        if tested and key in TESTED:
            first = on(tested)
        else:
            first = on(summary.facts["admission"]["admitted"])
        for taken, v in zip((first, summary.written), values, strict=False):
            found.append(Observation(taken, kind, float(v), unit, None, None, summary.id))
    return found


def _poisson(rng: random.Random, mean: float) -> int:
    limit, k, p = math.exp(-mean), 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def visits(
    rng: random.Random,
    record: PatientRecord,
    colleagues: tuple[Clinician, ...],
    age: int,
    zone: ZoneInfo,
    history_start: date,
    end: date,
    cfg: dict[str, Any],
    pressure: dict[str, Any],
) -> PatientRecord:
    """Give the record its encounters and observations.

    A visit for each routine collection (the request, up to a week before), one for each
    progress note (carrying the pressure and pulse the note states), and further
    consultations to bring the yearly number near the figure for the patient's age.
    """
    planned: list[tuple[datetime, str, str | None]] = []
    for e in record.episodes:
        if REQUESTED_AT_A_VISIT & set(e.reasons):
            latest = 3 if REPEAT in e.reasons else 7
            day = working_day(e.collected.date() - timedelta(days=rng.randint(0, latest)))
            if day > e.collected.date() or day < history_start:
                day = e.collected.date()  # requested and collected on the one day
            hour, minute = rng.randint(9, 16), rng.choice((0, 15, 30, 45))
            when = datetime.combine(day, time(hour, minute), zone)
            planned.append((min(when, e.collected), "pathology request", None))
    noted: dict[str, Any] = {}
    for d in record.documents:
        if d.kind == "progress_note":
            # A note says so where its visit was not about results.
            planned.append((d.written, d.facts.get("visit", "results review"), d.id))
            noted[d.id] = d.facts
    years = max(0.1, (end - history_start).days / 365.25)
    i = max(0, sum(age >= low for low in cfg["ages"]) - 1)
    more = _poisson(rng, max(0.0, cfg["per_year"][i] * years - len(planned)))
    span = (end - history_start).days
    for _ in range(more):
        day = working_day(history_start + timedelta(days=rng.randrange(max(1, span))))
        if day < end:
            hour, minute = rng.randint(9, 16), rng.choice((0, 15, 30, 45))
            planned.append((datetime.combine(day, time(hour, minute), zone), "consultation", None))
    others = [c for c in colleagues if c != record.gp]
    encounters: list[Encounter] = []
    observations: list[Observation] = []
    for n, (when, reason, document_id) in enumerate(sorted(planned, key=lambda x: x[0]), 1):
        draws = [rng.random() for _ in range(3)]
        clinician = record.gp
        # A visit with a note is with its author, in person: the note states an examination.
        walk_in = reason == "consultation" and document_id is None
        if others and walk_in and draws[0] >= cfg["usual_gp"]:
            clinician = others[rng.randrange(len(others))]
        remote = walk_in and draws[1] < cfg["telehealth"]
        encounter = Encounter(
            id=f"{record.person.id}-V{n:03d}",
            when=when,
            clinician=clinician,
            mode="telehealth" if remote else "in_person",
            reason=reason,
            document_id=document_id,
        )
        encounters.append(encounter)
        reading: tuple[int, int] | None = None
        pulse: int | None = None
        if document_id is not None:
            systolic, diastolic = noted[document_id]["bp"].split("/")
            reading, pulse = (int(systolic), int(diastolic)), int(noted[document_id]["pulse"])
        elif not remote and draws[2] < cfg["blood_pressure_recorded"]:
            reading = blood_pressure(record, when.date(), rng, pressure)
        if reading is not None:
            observations.append(
                Observation(when, "blood_pressure", reading[0], BP_UNIT, reading[1],
                            encounter.id, document_id)
            )  # fmt: skip
        if pulse is not None:
            observations.append(
                Observation(when, "heart_rate", pulse, RATE_UNIT, None, encounter.id, document_id)
            )
    for d in record.documents:
        if d.kind == "imaging_report" and "lvef" in d.facts:
            observations.append(
                Observation(d.written, "lvef", d.facts["lvef"], "%", None, None, d.id)
            )
        # An emergency department or ward summary of a child has no results of a laboratory; any
        # other summary without them is an error and must fail.
        child = ("emergency" in d.facts or "ward" in d.facts) and "hospital_results" not in d.facts
        if d.kind == "discharge_summary" and not child:
            observations.extend(hospital_observations(d))
    return replace(
        record,
        encounters=tuple(encounters),
        observations=tuple(sorted(observations, key=lambda o: (o.taken, o.kind))),
    )
