"""What is asked for at a new atrial fibrillation (issue 20) and what is decided about an
anticoagulant: the tests owed, the decision on the results read, and the prescription.

Pure functions over a record and its course, for whoever decides: the GP (fibrillation_course.py)
or a hospital (fibrillation_stay.py). The rules are in `fibrillation`, the values in cohort.toml,
`[onset.atrial_fibrillation]`.
"""

from __future__ import annotations

import random
from collections.abc import Mapping
from dataclasses import replace
from datetime import date

from synthetichealthdata.cohort.fibrillation import (
    CONCEPT,
    Course,
    Decision,
    anticoagulant,
    anticoagulated,
    bleeding_score,
    chance,
    label_dose,
    reason,
    score,
)
from synthetichealthdata.cohort.model import Episode, MedicationEntry, PatientRecord, Result
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.visits import blood_pressure

TESTS = ("FBC", "EUC", "TFT")
"""The panels requested for everyone newly found (design, question 5)."""
BEFORE_AN_ANTICOAGULANT = ("LFT", "COAG")
"""The panels added where an anticoagulant is considered: at a stroke score of 1 or more."""
STOPS = ("antiplatelet", "nsaid")
"""The classes that are not taken beside an anticoagulant: they stop the day it starts."""


def owed(
    record: PatientRecord, day: date, episodes: tuple[Episode, ...], deciding: bool = True
) -> tuple[str, ...]:
    """The panels the GP asks for at a diagnosis on `day`: those of everyone, and at a stroke score
    of 1 or more those before an anticoagulant, but for one collected lately (`recent_test_days`)
    in `episodes`. Empty where all of them were. Those before an anticoagulant only where one is
    still to be decided on (`deciding`): a hospital may have started it.

    A kidney panel that reports no eGFR, as one from before 18, is not recent (part of call 11 of
    the plan): the GP needs the kidney function to choose the anticoagulant and its dose."""
    lately = parameters()["onset"][CONCEPT]["recent_test_days"]
    recent = {
        p.code
        for e in episodes
        if 0 <= (day - e.collected.date()).days <= lately
        for p in e.panels
        if p.code != "EUC" or any(r.analyte == "egfr" for r in p.results)
    }
    wanted = TESTS + (BEFORE_AN_ANTICOAGULANT if deciding and score(record, day)[0] >= 1 else ())
    return tuple(p for p in wanted if p not in recent)


def read(record: PatientRecord, episodes: tuple[Episode, ...], day: date) -> dict[str, Result]:
    """The latest result of each analyte in `episodes` that was reported before `day`."""
    known = replace(record, episodes=tuple(e for e in episodes if e.issued.date() < day))
    return {key: found for key, (found, _) in Context(known, day).results().items()}


def decided(
    record: PatientRecord,
    course: Course,
    results: Mapping[str, Result],
    day: date,
    for_pressure: random.Random,
    strength: float,
    coded: float,
) -> Course:
    """The course with what the GP decides about an anticoagulant on `day`, on `record` as the
    course has left it, and what follows from a start: what stops, and the kidneys watched.

    `results` are those read by then (`read`). `for_pressure` gives the blood pressure of the
    visit, `strength` a warfarin tablet's strength and `coded` whether the medicine is written
    without a code: drawn in every case.
    """
    cfg, onset, age = course.cfg, course.onset, record.person.age_on(day)
    pressure = blood_pressure(record, day, for_pressure, parameters()["blood_pressure"])
    stroke, bleeding = score(record, day), bleeding_score(record, day, pressure[0], results)
    drug = None
    if onset.start < chance(stroke[0], bleeding[0], age, cfg):
        creatinine, egfr = results["creatinine"].value, results["egfr"].value
        entry = prescribed(record, day, onset.drug, creatinine, egfr, strength, coded)
        drug = entry.drug
        low, high = cfg["kidney_every_egfr"]
        watched = drug != "warfarin" and low <= egfr <= high
        course = replace(
            course,
            started=(*course.started, entry),
            # Both, taken or not, so that the course is the same on a record in which they have
            # stopped already (`beside`).
            stopped=tuple((drug_class, day) for drug_class in STOPS),
            kidney_every=(day, cfg["kidney_every_days"]) if watched else None,
        )
    why = None if drug else reason(stroke[0], bleeding[0], age)
    return replace(course, pressure=pressure, decision=Decision(day, stroke, bleeding, drug, why))


def prescribed(
    record: PatientRecord,
    day: date,
    which: float,
    creatinine: float,
    egfr: float,
    strength: float,
    coded: float,
) -> MedicationEntry:
    """The anticoagulant for a patient with these results on `day`, at the label's dose. `which`,
    `strength` and `coded` are the patient's draws: for the drug, for a warfarin tablet's strength
    and for whether it is written without a code."""
    age = record.person.age_on(day)
    drug = anticoagulant(which, age, creatinine, egfr)
    dose = label_dose(drug, age, creatinine, egfr) if drug != "warfarin" else None
    entry = anticoagulated(record, day, drug, dose, strength)
    if coded < parameters()["coding"]["uncoded_medicines"]:
        entry = replace(entry, drugref=None)
    return entry
