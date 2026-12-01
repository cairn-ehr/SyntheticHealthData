"""A hospital admission and what it does to the record's medicines.

`_admit` draws at most one admission ([admissions] in cohort.toml): heart failure starts a missing
medicine at discharge, acute kidney injury withholds some. `_restart` restarts what was withheld on
the day the admission gives. `_not_before_diagnosis` keeps every medicine from beginning before
the condition it treats. The discharge summary is rendered from the record in
`cohort/discharge.py`.
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from functools import cache

from synthetichealthdata.cohort.history import adverse_effects
from synthetichealthdata.cohort.medicines import _choose_drug, _entry
from synthetichealthdata.cohort.model import CEASED, WITHHELD, Admission, PatientRecord
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.workdays import working_day


def _admit(
    rng: random.Random,
    record: PatientRecord,
    baseline: Baseline,
    history_start: date,
    as_of: date,
) -> PatientRecord:
    """At most one hospital admission, and what it changes in the record's medicines.

    The first eligible event in the history wins; each reason's time is exponential at its
    yearly rate. Heart failure starts the first missing class of its list at discharge, as
    kidney function allows; acute kidney injury withholds the listed classes from admission
    onwards (the record never restarts them, as a GP may not have).
    """
    cfg = parameters()["admissions"]
    age = record.person.age_on(history_start)
    dialysis = record.has("haemodialysis")
    classes = {m.drug_class for m in record.medications if m.stopped is None}
    eligible = {
        "heart_failure": record.has("heart_failure"),
        "acute_kidney_injury": not dialysis
        and (
            record.has("ckd")
            or (
                age >= cfg["acute_kidney_injury"]["min_age_without_ckd"]
                and bool(classes & {"acei_arb", "loop_diuretic", "thiazide_diuretic", "nsaid"})
            )
        ),
        "pneumonia": age >= cfg["pneumonia"]["min_age"],
    }
    span = (as_of - history_start).days
    times = {
        reason: round(rng.expovariate(cfg[reason]["rate"]) * 365.25)
        for reason, ok in eligible.items()
        if ok
    }
    times = {r: t for r, t in times.items() if 30 <= t <= span - 45}
    if not times:
        return record
    reason = min(times, key=lambda r: (times[r], r))
    admitted = history_start + timedelta(days=times[reason])
    low, high = cfg[reason]["stay"]
    discharged = admitted + timedelta(days=rng.randint(low, high))
    medications = list(record.medications)
    started: list[str] = []
    withheld: list[str] = []
    if reason == "heart_failure" and not dialysis:
        # The lowest eGFR of the history, as in _medicines: the medicine is never outgrown.
        egfr = baseline.egfr - baseline.egfr_decline * span / 365.25
        conditions = {c.concept for c in record.conditions}
        if record.heart_failure_reduced:
            conditions.add("heart_failure_reduced")
        taking = {m.drug_class for m in medications if m.active_on(discharged)}
        # A class the patient stopped for an adverse effect is not started again.
        effects = adverse_effects(parameters()["past_medicines"])
        taking |= {m.drug_class for m in medications if m.reason_stopped in effects}
        for drug_class in cfg[reason]["start_first_missing"]:
            if drug_class in taking:
                continue
            found = _choose_drug(rng, drug_class, conditions, egfr)
            later = next(
                (
                    i
                    for i, m in enumerate(medications)
                    if m.drug_class == drug_class and m.stopped is None
                ),
                None,
            )
            if later is not None:
                # The record starts this class later in the history: the admission brings
                # that start forward, so the class is never in the record twice.
                medications[later] = replace(medications[later], started=discharged)
                started.append(drug_class)
                break
            if found is not None:
                medications.append(_entry(found[0], drug_class, discharged, found[1]))
                started.append(drug_class)
                break
    if reason == "acute_kidney_injury":
        for i, m in enumerate(medications):
            if m.drug_class in cfg[reason]["withhold"] and m.active_on(admitted):
                why = CEASED if m.drug_class in cfg[reason]["cease"] else WITHHELD
                medications[i] = replace(m, stopped=admitted, reason_stopped=why)
                withheld.append(m.drug_class)
    admission = Admission(reason, admitted, discharged, tuple(started), tuple(withheld))
    if reason == "acute_kidney_injury":
        # How high the creatinine went and where it was at discharge, and whether and when
        # the GP restarts what was withheld. Four draws, taken last.
        aki = cfg[reason]
        peak, out = rng.uniform(*aki["peak_creatinine"]), rng.uniform(*aki["discharge_creatinine"])
        restart, after = rng.random(), rng.randint(*aki["restart_days"])
        day = working_day(discharged + timedelta(days=after))
        to_restart = [c for c in withheld if c not in aki["cease"]]
        would = restart < aki["restart_share"] and day < as_of - timedelta(days=7)
        admission = replace(
            admission,
            creatinine_factors=(peak, out),
            restarted=day if to_restart and would else None,
            restart_planned=day if would else None,
        )
    if reason == "heart_failure" and not dialysis:
        # The creatinine on admission and at discharge, which the GP's results then settle
        # from. Two draws, taken last. Not on dialysis, where creatinine means nothing.
        arrived = rng.uniform(*cfg[reason]["admission_creatinine"])
        left = rng.uniform(*cfg[reason]["discharge_creatinine"])
        admission = replace(admission, creatinine_factors=(arrived, left))
    return replace(
        record,
        medications=tuple(sorted(medications, key=lambda m: (m.started, m.drug))),
        admissions=(admission,),
    )


@cache
def _treated_for() -> dict[str, frozenset[str]]:
    """For each class, the conditions it is drawn for ([treatment] and [treatment_regimen])."""
    p = parameters()
    found: dict[str, set[str]] = {}
    for condition, classes in p["treatment"].items():
        for drug_class in classes:
            found.setdefault(drug_class, set()).add(condition)
    for group, regimen in p.get("treatment_regimen", {}).items():
        for drug_class in regimen:
            found.setdefault(drug_class, set()).update(p["treatment_groups"][group]["with"])
    # A kind of a condition (heart_failure_reduced) stands for the condition.
    known = p["conditions"]
    return {
        drug_class: frozenset(c if c in known else c.rsplit("_", 1)[0] for c in conditions)
        for drug_class, conditions in found.items()
    }


def _not_before_diagnosis(record: PatientRecord) -> PatientRecord:
    """No medicine begins before the first of the conditions it treats was diagnosed.

    An earlier medicine of a class (one that was stopped or changed for another) is dated
    back from the current one, and could fall before a condition that began during the
    history: it is moved to the day of the diagnosis, or dropped if it had ended by then.
    Nothing is drawn.
    """
    onset = {c.concept: c.onset for c in record.conditions}
    kept = []
    for m in record.medications:
        days = [onset[c] for c in _treated_for().get(m.drug_class, ()) if c in onset]
        first = min(days) if days else m.started
        if m.started >= first:
            kept.append(m)
        elif m.stopped is None or m.stopped > first + timedelta(days=30):
            kept.append(replace(m, started=first))
    return replace(record, medications=tuple(sorted(kept, key=lambda m: (m.started, m.drug))))


def _restart(record: PatientRecord) -> PatientRecord:
    """Restart the medicines a hospital withheld, on the day the admission gives.

    Each is the same medicine as before, with its strength, directions and coding: the
    withheld entry stays in the record, stopped on the day of admission, and a new one
    begins. Nothing is drawn.
    """
    medications = list(record.medications)
    for a in record.admissions:
        if a.restarted is None:
            continue
        for m in record.medications:
            # Not a medicine the record replaces after the admission: an ACE inhibitor that
            # was to be changed for an ARB is not restarted beside it.
            replaced = any(
                x.drug_class == m.drug_class and x.started > a.admitted for x in record.medications
            )
            if m.reason_stopped == WITHHELD and m.stopped == a.admitted and not replaced:
                medications.append(
                    replace(m, started=a.restarted, stopped=None, reason_stopped=None)
                )
    return replace(
        record, medications=tuple(sorted(medications, key=lambda m: (m.started, m.drug)))
    )
