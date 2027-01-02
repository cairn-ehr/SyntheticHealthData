"""Narrative documents rendered from a patient's record: notes, letters, imaging reports.

Every document is rendered from the record, so it can never disagree with the results,
conditions or medicines. Each carries a facts sidecar listing what its text states, for
checking a rewritten version (see narrate.py) and for labelling.

This module decides which documents a record calls for, and when (`documents_for`). The
renderers are in notes.py, letters.py, scans.py, reports.py and discharge.py; what they share
is in rendering.py, and the plan lines of a GP's note are in note_plans.py.

The renderers are deterministic templates written in Australian general-practice and
specialist style. Their clinical statements are deliberately conservative and descriptive.
They are illustrative wording for test data, not clinical guidance, and are for review like
everything else in the cohort.
"""

from __future__ import annotations

import random
from collections.abc import Collection, Mapping
from datetime import date, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import glomerular
from synthetichealthdata.cohort.discharge import Added, discharge_summary
from synthetichealthdata.cohort.identity import DIABETES_CENTRE, HEART_CLINIC
from synthetichealthdata.cohort.letters import _letter, _nephrology_letter
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord
from synthetichealthdata.cohort.notes import progress_note
from synthetichealthdata.cohort.rendering import Context, _day, unsettled
from synthetichealthdata.cohort.scans import echocardiogram, renal_ultrasound
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.workdays import working_day


def _first_below(
    record: PatientRecord, analyte: str, limit: float, aside: Collection[date] = ()
) -> Episode | None:
    """The first collection with the analyte below the limit, leaving out those of an acute
    kidney injury and its recovery and of the weeks after a decompensation of heart failure,
    when a low eGFR is not chronic kidney disease, and those of the days `aside`."""
    for e in record.episodes:
        if e.collected.date() in aside or unsettled(record, e.collected.date()) is not None:
            continue
        for p in e.panels:
            for r in p.results:
                if r.analyte == analyte and not r.comparator and r.value < limit:
                    return e
    return None


def _first_above(record: PatientRecord, analyte: str, limit: float, since: date) -> Episode | None:
    for e in record.episodes:
        if e.collected.date() < since:
            continue
        for p in e.panels:
            for r in p.results:
                if r.analyte == analyte and r.value > limit:
                    return e
    return None


def documents_for(
    record: PatientRecord,
    rng: random.Random,
    zone: ZoneInfo,
    as_of: date,
    diabetes_letter_from: date = date.min,
    repeated: Collection[date] = (),
    echoed: date | None = None,
    stay: date | None = None,
    during: Mapping[date, Added] | None = None,
    aside: Collection[date] = (),
) -> tuple[Document, ...]:
    """Every document the record calls for, oldest first. No endocrinologist is written to
    about an HbA1c collected before `diabetes_letter_from`: diabetes found during the history
    has its first months with the GP. `repeated`: the days on which a first raised
    albumin/creatinine ratio was collected that the GP repeats (`kidney_albuminuria.repeated`),
    for the review's plan. `echoed`: the day of the echocardiogram of an atrial fibrillation that
    the GP found, whose document is written elsewhere (fibrillation_notes.py): no routine one of
    heart failure is done within 24 months after it, and the cardiologist quotes that one.
    `stay`: the day of the admission whose summary the course of that atrial fibrillation writes.
    `during`: by the day of another admission, what an atrial fibrillation found during it adds to
    its summary. `aside`: the days of kidney tests that a slow pulse in it asked for. They bring no
    nephrology letter, whose draws would move documents from before that pulse."""
    docs: list[Document] = []
    counts = {"imaging": 0, "letters": 0}

    def after(e: Episode, low: int, high: int) -> date | None:
        day = working_day(e.collected.date() + timedelta(days=rng.randint(low, high)))
        return day if day < as_of else None

    def next_number(kind: str) -> int:
        counts[kind] += 1
        return counts[kind]

    # Renal ultrasound early in the history, for CKD G3b and worse.
    if record.episodes and (record.ckd_stage in ("G3b", "G4", "G5") or record.has("haemodialysis")):
        scan_day = after(record.episodes[0], 10, 60)
        if scan_day is not None:
            docs.append(
                renal_ultrasound(Context(record, scan_day), rng, zone, next_number("imaging"))
            )

    # Heart failure: an echocardiogram, then the cardiologist's letter that quotes it.
    if record.has("heart_failure") and record.episodes:
        echo_day = after(record.episodes[min(1, len(record.episodes) - 1)], 5, 30)
        if echo_day is not None:
            found = record.irregular_from[0] if record.irregular_from else None
            lately = timedelta(
                days=parameters()["onset"]["atrial_fibrillation"]["echo_recent_days"]
            )
            done = echoed is not None and echoed <= echo_day <= echoed + lately
            # Between the diagnosis and the one asked for then: it takes the place of that one.
            new = found is not None and found <= echo_day and (echoed is None or echo_day < echoed)
            # Drawn in any case, so that the draws after it are the same.
            number = counts["imaging"] + 1
            echo = echocardiogram(Context(record, echo_day), rng, zone, number, new=new)
            if not done:
                docs.append(echo)
                counts["imaging"] = number
            quoted = echoed if done and echoed is not None else echo_day
            seen = working_day(echo_day + timedelta(days=rng.randint(14, 45)))
            if seen < as_of:
                kind = "reduced" if echo.facts["reduced"] else "preserved"
                docs.append(
                    _letter(
                        Context(record, seen),
                        rng,
                        zone,
                        "Cardiology",
                        HEART_CLINIC.format(state=record.person.state),
                        "heart failure",
                        f"Heart failure with {kind} ejection fraction, LVEF "
                        f"{echo.facts['lvef']}% on echocardiogram of {_day(quoted)}.",
                        [
                            "Continue current heart failure therapy; up-titrate as tolerated.",
                            "Daily weights; contact the GP if weight rises more than 2 kg in "
                            "3 days.",
                            "EUC 1-2 weeks after any dose change.",
                            "Review in cardiology clinic in 3 months.",
                        ],
                        next_number("letters"),
                    )
                )

    # Nephrology once eGFR first falls below 30.
    low_egfr = _first_below(record, "egfr", 30, aside)
    renal_day = after(low_egfr, 28, 70) if low_egfr is not None else None
    if renal_day is not None:
        docs.append(_nephrology_letter(Context(record, renal_day), rng, zone, next_number))

    # Endocrinology once HbA1c first rises above 64 mmol/mol.
    high_hba1c = (
        _first_above(record, "hba1c_ifcc", 64, diabetes_letter_from)
        if record.has("type_2_diabetes")
        else None
    )
    diabetes_day = after(high_hba1c, 30, 90) if high_hba1c is not None else None
    if diabetes_day is not None:
        docs.append(
            _letter(
                Context(record, diabetes_day),
                rng,
                zone,
                "Endocrinology",
                DIABETES_CENTRE.format(state=record.person.state),
                "type 2 diabetes above target",
                "Type 2 diabetes with HbA1c above target despite current therapy.",
                [
                    "Intensify glucose-lowering therapy; options discussed include a GLP-1 "
                    "receptor agonist.",
                    "Diabetes educator and dietitian review.",
                    "HbA1c in 3 months; annual uACR, lipids and retinal screening.",
                    "Review in diabetes clinic in 4 months.",
                ],
                next_number("letters"),
            )
        )

    # A discharge summary for each hospital admission, on the day of discharge. Not for the one
    # whose course writes its own (vasculitis_summary.py), nor for `stay`. Any other reason has a
    # diagnosis in discharge.py, or fails there.
    for n, admission in enumerate(record.admissions, 1):
        elsewhere = admission.reason == glomerular.ANCA or admission.admitted == stay
        if admission.discharged < as_of and not elsewhere:
            known = Context(record, admission.discharged)
            more = (during or {}).get(admission.admitted)
            docs.append(discharge_summary(known, admission, rng, zone, n, more))

    # The GP's chronic condition review after the latest routine results.
    routine = [e for e in record.episodes if "routine monitoring" in e.reasons]
    review_day = after(routine[-1], 3, 10) if routine else None
    if review_day is not None:
        docs.append(progress_note(Context(record, review_day), rng, zone, repeated))

    return tuple(sorted(docs, key=lambda d: d.written))


def as_facts(record: PatientRecord) -> list[dict[str, Any]]:
    return [{"id": d.id, "kind": d.kind, "facts": d.facts} for d in record.documents]
