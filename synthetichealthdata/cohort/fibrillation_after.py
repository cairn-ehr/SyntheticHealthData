"""The GP's notes around a hospital that finds an atrial fibrillation (issue 20, step F2): of the
visit that sends the patient in, and of the first visit after it. After the example documents 2, 3,
5 and 7 of docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md; the notes that
follow are those of a diagnosis the GP makes (fibrillation_notes.py). Wording for test data, not
clinical guidance (see documents.py).
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.fibrillation import (
    FOR_THE_RATE,
    Course,
    Hospital,
    Visit,
    nsaid_stopped,
)
from synthetichealthdata.cohort.fibrillation_decision import BEFORE_AN_ANTICOAGULANT, TESTS, owed
from synthetichealthdata.cohort.fibrillation_notes import (
    ECHO_REQUEST,
    IN_HOSPITAL,
    KEY,
    NO_RATE_CONTROL,
    _results,
    decision_line,
    outside,
    recommendation,
    requested,
    scan_said,
    settled,
)
from synthetichealthdata.cohort.fibrillation_stay import kidneys_settled, stay_of
from synthetichealthdata.cohort.kidney_notes import _note
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.onset_notes import _listed
from synthetichealthdata.cohort.rendering import _day
from synthetichealthdata.cohort.repeats import kidney_disease

WHEN_AFTER = "because an anticoagulant had started"
"""When an NSAID stopped that the patient went on with after the hospital had stopped it, as the
note of its pain management review says it."""
EXAMINED = "Chest clear, no ankle oedema."
ECG = "\nECG (in practice): atrial fibrillation, ventricular rate {}, no acute ST changes."
FAST = (
    "New atrial fibrillation with a fast rate: to the emergency department today, with this note "
    "and the ECG."
)
SETTLE_FIRST = "Kidney function to settle first: tests four weeks after the discharge, then review."
"""After a stay that moved the creatinine (`fibrillation_stay.kidneys_settled`)."""
OTHER_STAYS = {
    "pneumonia": ("pneumonia", "the pneumonia"),
    "acute_kidney_injury": ("an acute kidney injury", "the acute kidney injury"),
    "heart_failure": ("heart failure", "the stay for heart failure"),
}
"""By the reason of another admission, what the patient was there with, and after what the atrial
fibrillation is still present."""


def sent_in_note(
    record: PatientRecord,
    course: Course,
    visit: Visit,
    n: int,
    rng: random.Random,
    zone: ZoneInfo,
) -> Document:
    """The note of the ECG at a rate that the GP does not treat (example 3): nothing is started or
    asked for. Written in the morning, so that hours in the department end on the same day."""
    onset = course.onset
    note = _note(
        record, n, visit.day, "New diagnosis: atrial fibrillation",
        f"Attends with {onset.symptom}. No chest pain, no faint.", None, [FAST],
        {"visit": onset.symptom, "results": {}}, rng, zone, key=KEY,
        examined=EXAMINED + ECG.format(onset.rate),
    )  # fmt: skip
    return replace(note, written=note.written.replace(hour=9 + note.written.hour % 3))


def after_note(
    record: PatientRecord,
    course: Course,
    visit: Visit,
    n: int,
    scan: Document | None,
    rng: random.Random,
    zone: ZoneInfo,
) -> Document:
    """The note of the first visit after the hospital (examples 2, 5 and 7): what it found and
    started, as its summary says, what the patient still takes that it stopped, what goes on, and
    what is still to be asked for. It decides about an anticoagulant where the hospital has not and
    no test is owed. `scan` is the echocardiogram of an admission for it, which this note quotes and
    acts on, as the review does for the others."""
    day, decision, hospital = visit.day, course.decision, course.onset.hospital
    assert hospital is not None
    by_hospital = decision is not None and decision.by_hospital
    deciding = decision is not None and decision.day == day
    opening, still_takes = _told(record, course, hospital, day)

    taken = record.taking(day)
    for_the_rate = [m.drug for m in taken if m.drug_class in FOR_THE_RATE]
    going_on = for_the_rate + [
        m.drug for m in taken if m.drug_class == "anticoagulant" and m.started < day
    ]
    controlled = "rate controlled" if for_the_rate else NO_RATE_CONTROL
    first = f"Atrial fibrillation, {controlled}."
    stay = stay_of(record, hospital)
    other, in_hospital = hospital.route == "other admission", hospital.route == "admission"
    if other:
        assert stay is not None
        since = OTHER_STAYS[stay.reason][1]
        first = f"New atrial fibrillation, still present after {since}. "
        first += f"{controlled[0].upper()}{controlled[1:]}."
    if going_on:
        first += f" Continue {_listed(going_on)}."
    plan = [first + (" Bleeding advice given." if by_hospital else "")]
    stopped = nsaid_stopped(record, course) if by_hospital else None
    if stopped is not None:
        why = "not with an anticoagulant." if still_takes else "in hospital."
        plan.append(
            f"{stopped.capitalize()} stopped: {why} Pain management review in 2 to 4 weeks."
        )
    if deciding:
        plan.append(decision_line(record, course).removeprefix("Atrial fibrillation, "))
    elif not by_hospital:
        plan.append(recommendation(record, day))

    asked = owed(record, day, course.known(record.episodes), not by_hospital)
    # Known by this day: a stay that moved the creatinine, this one or another since.
    settling = kidneys_settled(record, day, day, course.cfg) is not None
    unsettled = settling and not by_hospital and not deciding
    if unsettled:
        plan.append(SETTLE_FIRST)
        asked = tuple(p for p in (*TESTS, *BEFORE_AN_ANTICOAGULANT) if p in {*asked, "EUC"})
    if course.tests is not None:
        results = [r for p in course.tests.panels if p.code not in asked for r in p.results]
        plan += outside(
            results, kidney_disease(record, day), f"in hospital on {_day(course.onset.due)}"
        )

    shown, facts = _results(record, course, day) if deciding or in_hospital else (None, {})
    source = "Results"
    only = f" on {_day(course.onset.due)}{IN_HOSPITAL}."
    if shown is not None and shown.endswith(only) and ";" not in shown:
        source, shown = "Results (hospital)", shown.removesuffix(only) + "."
    if in_hospital:
        assert scan is not None
        said, figures, actions = scan_said(scan)
        shown = f"{shown or ''} Echocardiogram: {said}".lstrip()
        facts |= figures
        plan += actions
        if asked:
            plan += requested(asked)
    else:
        plan.append(" ".join([*requested(asked), ECHO_REQUEST]))
    well = course.onset.symptom is None
    at_once = "to attend at once with chest pain, breathlessness or a faint."
    if unsettled:
        plan += [f"{at_once[0].upper()}{at_once[1:]}"] if well else []
    elif asked and not by_hospital:
        plan.append("Review with results in one week" + (f"; {at_once}" if well else "."))
    elif not in_hospital:
        plan.append("Review when the echocardiogram is back" + (f"; {at_once}" if well else "."))
    where = "the emergency department" if hospital.route == "emergency" else "discharge"
    return _note(
        record, n, day, f"Atrial fibrillation: after {where}", opening, shown, plan,
        {"visit": "after hospital", "results": facts, "still_takes": still_takes}, rng, zone,
        course.pressure if deciding else None, KEY,
        EXAMINED + (ECG.format("{pulse}") if other else ""), source,
    )  # fmt: skip


def _told(
    record: PatientRecord, course: Course, hospital: Hospital, day: date
) -> tuple[str, str | None]:
    """What the patient and the hospital's summary tell the GP on `day`, and the NSAID that the
    patient still takes though the hospital stopped it, or None."""
    assert hospital.arrived is not None and hospital.left is not None
    stay, symptom = stay_of(record, hospital), course.onset.symptom
    began = [m for m in course.started if m.started < day]
    if stay is None:
        told = [f"Sent home from the emergency department on {_day(hospital.left)} with new atrial "
                "fibrillation."]  # fmt: skip
    else:
        where = f"In hospital from {_day(stay.admitted)} to {_day(stay.discharged)} with"
        if hospital.route == "admission":
            told = [f"{where} new atrial fibrillation."]
        else:
            nth = (course.onset.due - stay.admitted).days + 1
            told = [f"{where} {OTHER_STAYS[stay.reason][0]}. The discharge summary reports new "
                    f"atrial fibrillation on day {nth}."]  # fmt: skip
            # Breathlessness is what heart failure came with.
            breath = "" if stay.reason == "heart_failure" else "breathlessness, "
            told.append(f"No palpitations, {breath}chest pain or dizziness.")
    if symptom and any(m.drug_class in FOR_THE_RATE for m in began):
        told.append(settled(symptom))
    taken = {m.drug for m in record.taking(day)}
    if tolerated := [m.drug for m in began if m.drug in taken]:
        told.append(f"Tolerating {_listed(tolerated)}.")
    still = None
    if ("nsaid", day) in course.stopped and course.decision and course.decision.by_hospital:
        still = nsaid_stopped(record, course)
    if still is not None:
        told.append(f"Still takes {still}, which the hospital stopped.")
    return " ".join(told), still
