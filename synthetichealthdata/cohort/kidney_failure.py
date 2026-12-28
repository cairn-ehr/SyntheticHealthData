"""Stage 5 chronic kidney disease on the record, where the patient's results come to show it.

A patient at G5 when the history starts has it on record from the start (`draw_conditions`).
The eGFR of the others declines during the history, and the record follows it: once the eGFR
has stayed below 15 for three months, the GP records stage 5. Without that, a patient whose
eGFR has been 8 every month for two years would have only "chronic kidney disease" on record.

What "stayed below 15 for three months" means is in cohort.toml, `[conditions.esrf]`.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace
from datetime import date, datetime, timedelta
from typing import Any

from synthetichealthdata.cohort import glomerular
from synthetichealthdata.cohort.model import ConditionEntry, PatientRecord
from synthetichealthdata.cohort.rendering import unsettled
from synthetichealthdata.cohort.workdays import working_day


def lasted(
    results: Iterable[tuple[datetime, bool]], days: int, not_before: date = date.min
) -> datetime | None:
    """When the result was collected that shows an abnormality to have lasted, or None.

    `results` are (when collected, whether abnormal), in any order. It is the first abnormal one
    collected `days` or more days after an earlier one, with every result between them abnormal too.
    A normal result starts the count again. A result before `not_before` counts towards the days
    but does not show it: the next abnormal one from that day on does.
    """
    since: datetime | None = None
    for at, abnormal in sorted(results):
        if not abnormal:
            since = None
        elif since is None:
            since = at
        elif (at.date() - since.date()).days >= days and at.date() >= not_before:
            return at
    return None


def run_starts(results: Iterable[tuple[datetime, bool]]) -> list[datetime]:
    """When each run of abnormal results began: an abnormal one after one that was not, or after
    none. `results` are (when collected, whether abnormal), oldest first."""
    starts, before = [], False
    for at, abnormal in results:
        if abnormal and not before:
            starts.append(at)
        before = abnormal
    return starts


def confirmed_on(
    results: Iterable[tuple[datetime, float]], below: float, days: int
) -> datetime | None:
    """When the result that confirms stage 5 was collected, or None if `results` confirm none:
    (when collected, eGFR), in any order, that stay below `below` for `days` (`lasted`)."""
    return lasted(((at, egfr < below) for at, egfr in results), days)


def egfr_results(record: PatientRecord) -> list[tuple[datetime, float]]:
    """The eGFRs that show the patient's usual kidney function (`usual_results`)."""
    return usual_results(record, "egfr")


def usual_results(record: PatientRecord, analyte: str) -> list[tuple[datetime, float]]:
    """The results of a kidney test that show the patient's usual state, as (when collected, value
    as the laboratory reported it).

    One collected during an admission that moves the creatinine, or in the weeks after it, is
    left out (`rendering.unsettled`): a dip during an acute illness is not chronic disease.
    """
    return [
        (e.collected, r.value)
        for e in record.episodes
        if unsettled(record, e.collected.date()) is None
        for p in e.panels
        for r in p.results
        if r.analyte == analyte
    ]


def recorded(record: PatientRecord, esrf: dict[str, Any], end: date) -> PatientRecord:
    """The record with stage 5 added once its results confirm it, if they do before `end`.

    `esrf` is cohort.toml's `[conditions.esrf]`, and `end` is the day the history ends. A
    record that has stage 5 already is left as it is, and so is one of a patient admitted with
    ANCA-associated vasculitis.

    The row is dated the working day after the confirming result was issued: the GP reads the
    result, then records the diagnosis. So that result is still one of a patient without
    stage 5 on record, and the results after it are not.

    The row is coded where the patient's CKD row is, and typed without a code where that one
    was (`medicines._leave_uncoded`): the same clinician recorded both. A patient with no CKD
    row gets a coded one.
    """
    # Nor one with ANCA-associated vasculitis: its kidneys settle above stage 5 (glomerular.toml,
    # `[anca]` `egfr_least`), and the low results of its first months are an acute illness.
    # The admission marks it, not the condition: that may be the named cause of kidney disease of
    # years ago (`kidney_cause`), whose kidneys may fail.
    if record.has("esrf") or any(a.reason == glomerular.ANCA for a in record.admissions):
        return record
    at = confirmed_on(egfr_results(record), esrf["egfr_below"], esrf["confirmed_after_days"])
    if at is None:
        return record
    issued = next(e.issued for e in record.episodes if e.collected == at)
    onset = working_day(issued.date() + timedelta(days=1))
    if onset >= end:
        return record
    ckd = next((c for c in record.conditions if c.concept == "ckd"), None)
    coded = ckd is None or ckd.icd11_entity is not None
    entry = ConditionEntry("esrf", esrf["label"], esrf["icd11_entity"] if coded else None, onset)
    conditions = sorted((*record.conditions, entry), key=lambda c: (c.onset, c.concept))
    return replace(record, conditions=tuple(conditions))
