"""The cause of known kidney disease (issue 120, part A).

A patient with kidney failure, or with an eGFR below 30 (whom the cohort's nephrologist
writes about), may have a named cause: a glomerular disease, polycystic kidney disease or
reflux nephropathy. It is one more line of the problem list, found years before the history
started, and the nephrologist's letter and the renal ultrasound read it from there.

A diabetic or hypertensive cause is not a line of its own (the maintainer's ruling of
2026-12-19): the letter reads it off the problem list, as it always did. So this module only
decides whether a patient has a named cause, and which, and what is taken for it: lupus
nephritis alone has medicines (`medicines_for`; ruled 2026-12-20).

The shares and their sources are in cohort.toml, `[kidney_cause]`. The design is
docs/superpowers/specs/2026-12-19-kidney-cause-design.md.
"""

from __future__ import annotations

import math
import random
from bisect import bisect_right
from dataclasses import replace
from datetime import date, timedelta
from typing import Any

from synthetichealthdata.cohort import kidney_failure
from synthetichealthdata.cohort.kidney_failure import egfr_results
from synthetichealthdata.cohort.medicines import moiety_of
from synthetichealthdata.cohort.model import ConditionEntry, MedicationEntry, PatientRecord
from synthetichealthdata.cohort.spec import parameters, stream, weighted

PHRASES = {
    "iga_nephropathy": "due to IgA nephropathy, biopsy-proven in {year}",
    "fsgs": "due to focal segmental glomerulosclerosis, biopsy-proven in {year}",
    "anca_vasculitis": "due to ANCA-associated vasculitis, biopsy-proven in {year}",
    "lupus_nephritis": "due to lupus nephritis, biopsy-proven in {year}",
    "membranous_nephropathy": "due to membranous nephropathy, biopsy-proven in {year}",
    "glomerulonephritis": "due to chronic glomerulonephritis, diagnosed in {year}",
    "polycystic_kidney_disease": "due to autosomal dominant polycystic kidney disease",
    "reflux_nephropathy": "due to reflux nephropathy",
}
"""How the nephrologist's letter states each named cause. `{year}` is the year it was found:
the condition's onset."""

CONCEPTS = tuple(PHRASES)
"""The concept keys of the named causes. Each is a condition of cohort.toml."""

STRUCTURAL = ("polycystic_kidney_disease", "reflux_nephropathy")
"""The named causes that are not glomerular: each has a share of its own in a table."""


def table_for(
    dialysis: bool, first_nations: bool, age: float, cfg: dict[str, Any]
) -> dict[str, float]:
    """The shares that describe this patient: those of the registry of people starting
    dialysis, with its column for Aboriginal and Torres Strait Islander patients, or the
    kidney clinics' for a patient not on dialysis; each at the patient's `age` in years.

    A share with a row in [kidney_cause.by_age] is multiplied by the factor of the age band:
    a glomerular or polycystic cause is commoner in the young, a diabetic one in middle age.
    """
    key = ("failure_first_nations" if first_nations else "failure") if dialysis else "clinic"
    by_age = cfg["by_age"]["failure" if dialysis else "clinic"]
    band = max(bisect_right(by_age["from_age"], age) - 1, 0)
    table: dict[str, float] = cfg[key]
    return table | {c: table[c] * factors[band] for c, factors in by_age["factor"].items()}


def glomerular_weights(age: float, sex: str, cfg: dict[str, Any]) -> dict[str, float]:
    """How likely each glomerular disease is for a patient of this age in years and this sex
    ("male" or "female"), as weights: the registry's share of the disease, times how common
    the age is among its patients, times the share of its patients who are of this sex.

    The ages of a disease's patients are read as a normal distribution from the median and
    quartiles in [kidney_cause.glomerular_age]: the quartiles lie 0.6745 standard deviations
    either side of the median, so the standard deviation is their distance over 1.349.
    """
    weights = {}
    for cause, share in cfg["glomerular"].items():
        median, lower, upper = cfg["glomerular_age"][cause]
        sd = (upper - lower) / 1.349
        at_age = math.exp(-0.5 * ((age - median) / sd) ** 2) / sd
        male = cfg["glomerular_male"][cause]
        weights[cause] = share * at_age * (male if sex == "male" else 1 - male)
    return weights


def cause_of(
    rng: random.Random,
    table: dict[str, float],
    diabetes: bool,
    age: float,
    sex: str,
    cfg: dict[str, Any],
) -> str | None:
    """The concept key of a named cause, or None for a cause that is not named (diabetic,
    hypertensive, other or uncertain).

    `table` is the patient's (`table_for`). With diabetes the cause is diabetic with the
    chance `diabetic_given_diabetes`. Otherwise each named cause has its share of the causes
    that are not diabetic. Two numbers are always drawn, and a third only for a glomerular
    cause, to say which: by the patient's `age` and `sex` (`glomerular_weights`).
    """
    diabetic, among_others = rng.random(), rng.random() * (1 - table["diabetic"])
    if diabetes and diabetic < table["diabetic_given_diabetes"]:
        return None
    if among_others < table["glomerular"]:
        return weighted(rng, glomerular_weights(age, sex, cfg))
    among_others -= table["glomerular"]
    for cause in STRUCTURAL:
        if among_others < table[cause]:
            return cause
        among_others -= table[cause]
    return None


def eligible(record: PatientRecord, start: date, cfg: dict[str, Any]) -> bool:
    """Whether the patient is one a cause is drawn for: kidney disease on record before the
    history started (on `start`), and kidney failure or an eGFR below `seen_below`.

    The eGFRs are those `documents.py` reads when it decides that the nephrologist writes:
    one of an acute illness is left out (`kidney_failure.egfr_results`).
    """
    if not any(c.concept == "ckd" and c.onset < start for c in record.conditions):
        return False
    return record.has("esrf") or any(v < cfg["seen_below"] for _, v in egfr_results(record))


def _found(rng: random.Random, record: PatientRecord, start: date, cfg: dict[str, Any]) -> date:
    """The day the cause was found: some years before the history, in adult life, and not
    after the kidney disease was recorded, even where that was before the 18th birthday."""
    low, high = cfg["found_years_before"]
    drawn = start - timedelta(days=round(rng.uniform(low, high) * 365.25))
    born = record.person.true_birth_date or record.person.birth_date
    adult = date(born.year + 18, born.month, min(born.day, 28))
    ckd = next(c.onset for c in record.conditions if c.concept == "ckd")
    return min(max(drawn, adult), ckd)


def medicines_for(
    rng: random.Random, cause: ConditionEntry, dialysis: bool, cfg: dict[str, Any]
) -> tuple[MedicationEntry, ...]:
    """The medicines taken for a named cause ([kidney_cause.medicines]), each at its one
    dose since the day the cause was found. None for a cause without a table.

    A medicine is taken by one share of patients on dialysis and by another off it. Two
    numbers are drawn for each medicine, taken or not: whether it is taken, and whether its
    row is left uncoded, as a share of all medicines are ([coding] `uncoded_medicines`).
    """
    p = parameters()
    taken = []
    for drug, m in cfg["medicines"].get(cause.concept, {}).items():
        takes, typed = rng.random(), rng.random() < p["coding"]["uncoded_medicines"]
        if takes >= m["share_on_dialysis" if dialysis else "share"]:
            continue
        taken.append(
            MedicationEntry(
                drug=drug,
                drug_class=m["drug_class"],
                concepts=tuple(p["drug_concepts"].get(drug, [m["drug_class"]])),
                started=cause.onset,
                drugref=None if typed else moiety_of(drug),
                pbs_code=m["pbs"],
                form=m["form"],
                strength=m["strength"],
                directions=m["directions"],
            )
        )
    return tuple(taken)


def recorded(record: PatientRecord, seed: int, start: date) -> PatientRecord:
    """The record with its named cause of kidney disease as a condition, if it has one, and
    the medicines taken for it on the medicine list.

    `start` is the first day of the history. The draw comes from a stream of the patient's
    own, so no other patient moves. This one's later documents may: the scan of a polycystic
    or scarred kidney takes other draws, and the nephrologist's advice follows the cause. The
    row is coded where the kidney disease's row is: the same clinician recorded both (as
    `kidney_failure`).
    """
    cfg = parameters()["kidney_cause"]
    if not eligible(record, start, cfg):
        return record
    rng = stream(seed, "kidney cause", record.person.id)
    person = record.person
    age = (start - (person.true_birth_date or person.birth_date)).days / 365.25
    first_nations = person.indigenous_status in ("1", "2", "3")
    table = table_for(record.has("haemodialysis"), first_nations, age, cfg)
    diabetes = any(c.concept == "type_2_diabetes" and c.onset < start for c in record.conditions)
    cause = cause_of(rng, table, diabetes, age, person.sex, cfg)
    if cause is None:
        return record
    row = parameters()["conditions"][cause]
    coded = next(c for c in record.conditions if c.concept == "ckd").icd11_entity is not None
    entry = ConditionEntry(
        cause, row["label"], row["icd11_entity"] if coded else None, _found(rng, record, start, cfg)
    )
    conditions = sorted((*record.conditions, entry), key=lambda c: (c.onset, c.concept))
    # Drawn last, so that the cause and its day are what they were before part A2.
    ours = medicines_for(rng, entry, record.has("haemodialysis"), cfg)
    medications = sorted((*record.medications, *ours), key=lambda m: (m.started, m.drug))
    return replace(record, conditions=tuple(conditions), medications=tuple(medications))


def on_record(record: PatientRecord, seed: int, start: date, end: date) -> PatientRecord:
    """The record once its results are known, with what they add to the problem list: stage 5
    kidney disease where they confirm it before `end` (`kidney_failure.recorded`), then the
    named cause of advanced kidney disease (`recorded`). In that order: kidney failure that
    the results confirm makes a patient one a cause is drawn for."""
    record = kidney_failure.recorded(record, parameters()["conditions"]["esrf"], end)
    return recorded(record, seed, start)


def no_sglt2_inhibitor() -> tuple[str, ...]:
    """The named causes with which no SGLT2 inhibitor is suggested for the kidneys: the PBS
    items for chronic kidney disease exclude them ([kidney_cause] `no_sglt2_inhibitor`)."""
    return tuple(parameters()["kidney_cause"]["no_sglt2_inhibitor"])


def named(record: PatientRecord, day: date) -> ConditionEntry | None:
    """The patient's named cause of kidney disease as the record has it on `day`, if any."""
    return next((c for c in record.conditions if c.concept in CONCEPTS and c.active_on(day)), None)
