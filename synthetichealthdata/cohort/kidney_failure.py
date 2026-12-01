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
from datetime import date
from typing import Any

from synthetichealthdata.cohort.model import ConditionEntry, PatientRecord


def confirmed_on(results: Iterable[tuple[date, float]], below: float, days: int) -> date | None:
    """The day stage 5 is confirmed by `results`, each a (day collected, eGFR), or None.

    That is the day of the first result below `below` that comes `days` or more after an
    earlier one, with every result between them below it too. A result at or above `below`
    starts the count again: a dip during an acute illness is not chronic disease.
    """
    since: date | None = None
    for day, egfr in sorted(results):
        if egfr >= below:
            since = None
        elif since is None:
            since = day
        elif (day - since).days >= days:
            return day
    return None


def egfr_results(record: PatientRecord) -> list[tuple[date, float]]:
    """Every eGFR the record holds, as (day collected, value as the laboratory reported it)."""
    return [
        (e.collected.date(), r.value)
        for e in record.episodes
        for p in e.panels
        for r in p.results
        if r.analyte == "egfr"
    ]


def recorded(record: PatientRecord, esrf: dict[str, Any]) -> PatientRecord:
    """The record with stage 5 added from the day its results confirm it, if they do.

    `esrf` is cohort.toml's `[conditions.esrf]`. A record that has stage 5 already is left as
    it is. The new row is coded where the patient's CKD row is, and typed without a code where
    that one was (see `_leave_uncoded`): the same clinician recorded both.
    """
    if record.has("esrf"):
        return record
    onset = confirmed_on(egfr_results(record), esrf["egfr_below"], esrf["confirmed_after_days"])
    if onset is None:
        return record
    ckd = next((c for c in record.conditions if c.concept == "ckd"), None)
    coded = ckd is None or ckd.icd11_entity is not None
    entry = ConditionEntry("esrf", esrf["label"], esrf["icd11_entity"] if coded else None, onset)
    conditions = sorted((*record.conditions, entry), key=lambda c: (c.onset, c.concept))
    return replace(record, conditions=tuple(conditions))
