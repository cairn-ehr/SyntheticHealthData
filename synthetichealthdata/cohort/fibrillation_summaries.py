"""What a hospital that finds an atrial fibrillation writes to the GP (issue 20, step F2): the
emergency department's summary of a patient it sends home, the discharge summary of an admission
for it, and what the summary of another admission says of it (`added`, which discharge.py writes
into that one). After the example documents 1, 4 and 6 of
docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md.

Rendered from the record and its course (fibrillation_course.py): what the hospital measured and
started is the course's (fibrillation_stay.py), and no other document states it before the GP's
note of the visit after it (fibrillation_after.py). The two differ in one place on purpose: an NSAID
that the hospital stops is stopped here, and runs on in the record until the GP stops it, where the
patient goes on with it. Wording for test data, not clinical guidance (see documents.py).
"""

from __future__ import annotations

import random
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.discharge import Added, laid_out
from synthetichealthdata.cohort.ed_summaries import summary_lines
from synthetichealthdata.cohort.ed_visits import EdVisit
from synthetichealthdata.cohort.fibrillation import CONCEPT, FOR_THE_RATE, Course, Hospital
from synthetichealthdata.cohort.fibrillation_decision import STOPS
from synthetichealthdata.cohort.fibrillation_notes import SHOWN, _flagged, _scored, scan_said
from synthetichealthdata.cohort.fibrillation_stay import stay_of
from synthetichealthdata.cohort.identity import HOSPITAL
from synthetichealthdata.cohort.kidney_notes import printed
from synthetichealthdata.cohort.model import Document, MedicationEntry, PatientRecord, Result
from synthetichealthdata.cohort.rendering import Context, _moment, _person
from synthetichealthdata.cohort.scans import NO_ATRIAL_THROMBUS
from synthetichealthdata.cohort.spec import parameters

UNIT = "Cardiology"
TERM = "atrial fibrillation"
LASTED = ("a few days", "a week", "two weeks")
"""How long the symptom has lasted, at equal chances (call 13 of the plan)."""
COMES_AND_GOES = ("palpitations", "dizziness")
"""The symptoms that are there "on and off"."""
TO_DISCUSS = "lease discuss the options and the risks with the patient in more detail."
"""What is asked of the GP where no anticoagulant started, without its first letter."""
DISCUSS = "discuss the options"
"""The term of that request that a reader looks for."""
NONE_STARTED = f"No anticoagulant was started: p{TO_DISCUSS}"
TO_ARRANGE = "lease arrange thyroid function and an echocardiogram."
"""What is asked of the GP where the hospital did neither, without its first letter."""
SETTLING = f"No anticoagulant was started while the kidney function settles: p{TO_DISCUSS}"
"""In place of `NONE_STARTED` after a stay that moved the creatinine."""
FIGURES = {
    "haemoglobin": "haemoglobin_g_l",
    "creatinine": "creatinine_umol_l",
    "potassium": "potassium_mmol_l",
    "tsh": "tsh_miu_l",
    "alt": "alt_u_l",
    "pt": "pt_s",
    "inr": "inr",
    "aptt": "aptt_s",
    "fibrinogen": "fibrinogen_g_l",
}
"""The results a summary always states, by the key of `hospital_results` in its facts."""


def emergency_summary(
    record: PatientRecord,
    course: Course,
    sent_by: Document | None,
    rng: random.Random,
    zone: ZoneInfo,
) -> Document:
    """The emergency department's summary of the patient it sends home, in the layout of the
    children's (ed_summaries.py). `sent_by` is the note of the GP who sent the patient in."""
    onset, hospital = course.onset, _hospital(course)
    day = onset.due
    arrived = (
        sent_by.written + timedelta(minutes=5 * rng.randint(9, 24))
        if sent_by is not None
        # shortcut: nobody comes in the evening, so that the hours in the department end on the day
        # the course has for both; a visit over midnight needs two days in `Hospital`.
        else datetime.combine(day, time(rng.randint(7, 15), 5 * rng.randrange(12)), zone)
    )
    least, most = course.cfg["hospital"]["hours_in_department"]
    stayed = 5 * round(12 * (least + hospital.length * (most - least)))
    visit = EdVisit(
        presentation=CONCEPT, route="referred" if sent_by else "direct", arrived=arrived,
        departed=arrived + timedelta(minutes=stayed), triage=3,
        hospital=HOSPITAL.format(state=record.person.state),
        gp=sent_by.author if sent_by else None, gp_seen=sent_by.written if sent_by else None,
        follows=None,
    )  # fmt: skip
    doctor = _person(rng, visit.hospital)
    began, ceased = _began(course), _ceased(record, course)
    new = {(m.drug, m.started) for m in began}  # the record's own may have an end by now
    usual = [m for m in record.taking(day) if (m.drug, m.started) not in new and m not in ceased]
    anticoagulated = any(m.drug_class == "anticoagulant" for m in began)

    for_rate = next((m for m in began if m.drug_class in FOR_THE_RATE), None)
    given = f"{_first_dose(for_rate)} orally" if for_rate else "No new medicine for the rate needed"
    given += f". Ventricular rate {hospital.rate_out} at discharge."
    medicines = "no new medicines."
    if began:
        lines = [m.line + (_score(course) if m.drug_class == "anticoagulant" else "")
                 for m in began]  # fmt: skip
        medicines = f"Started {'; '.join(lines)}."
    medicines += "".join(f" {m.drug.capitalize()} stopped." for m in ceased)
    actions = _requests(f"P{TO_ARRANGE}", None if anticoagulated else NONE_STARTED)
    follow_up = f"GP within 1 week. {_sentences(actions)}"

    assert onset.symptom is not None and course.hospital_pressure is not None
    lasted = f"{'on and off ' if onset.symptom in COMES_AND_GOES else ''}for {rng.choice(LASTED)}"
    systolic, diastolic = course.hospital_pressure
    ecg = f"ECG: atrial fibrillation, ventricular rate {onset.rate}, no acute ST changes."
    words = {
        "history": f"{onset.symptom.capitalize()} {lasted}; onset uncertain. No chest pain, no "
        "faint.",
        "investigations": " ".join(
            [ecg, *_measured(course), "Troponin not raised.", "Chest X-ray clear."]
        ),
        "diagnosis": f"New {TERM}",
        "advice": "Return at once with chest pain, breathlessness"
        + (", a faint or bleeding." if anticoagulated else " or a faint."),
        "follow_up": follow_up,
    }
    examined = (
        f"BP {systolic}/{diastolic}. Pulse {onset.rate}, irregularly irregular. Chest clear, no "
        "ankle oedema."
    )
    allergies = Context(record, day).allergies()
    lines = summary_lines(
        record, visit, words, examined, given, medicines, [m.line for m in usual], allergies, doctor
    )
    return Document(
        id=f"{record.person.id}-ED-1",
        kind="discharge_summary",
        written=visit.departed,
        author=doctor,
        recipient=record.gp,
        specialty="Emergency medicine",
        title="Emergency department discharge summary",
        text="\n".join([f"Emergency Department, {visit.hospital}", *lines[1:]]),
        facts={
            "emergency": {
                "route": visit.route,
                "presentation": visit.presentation,
                "hospital": visit.hospital,
                "arrived": visit.arrived.isoformat(),
                "departed": visit.departed.isoformat(),
                "triage": visit.triage,
                "bp": f"{systolic}/{diastolic}",
                "diagnosis": words["diagnosis"],
                "given": given,
                "follow_up": follow_up,
                "answers": sent_by.id if sent_by else None,
            },
            "medications": [m.line for m in (*usual, *began)],
            "allergies": allergies,
            **_facts(record, course, "diagnosis", actions),
        },
    )


def admission_summary(
    record: PatientRecord, course: Course, scan: Document, rng: random.Random, zone: ZoneInfo
) -> Document:
    """The discharge summary of an admission for the atrial fibrillation, in the layout of the
    adults' others. `scan` is the echocardiogram done in hospital: this summary is all the GP gets
    of it."""
    onset, hospital = course.onset, _hospital(course)
    a = stay_of(record, hospital)
    assert a is not None and onset.symptom is not None
    number = record.admissions.index(a) + 1  # as documents.py numbers the others
    at = HOSPITAL.format(state=record.person.state)
    rmo, consultant = _person(rng, at), _person(rng, at)
    rapid = onset.rate > course.cfg["rate_at_most"]
    diagnosis = f"New {TERM}" + (" with a rapid ventricular rate" if rapid else "")
    began, ceased = _began(course), _ceased(record, course)

    lasted = rng.choice(LASTED)
    presenting = f"{lasted.capitalize()} of {onset.symptom}; onset uncertain."
    if hospital.sent_in:
        presenting += (
            f" Referred by the GP the same day with a ventricular rate of {onset.rate} on the ECG."
        )
    else:
        presenting += f" Ventricular rate on arrival {onset.rate}."
    told = [_rate_told(record, course, began), f"The patient remained in {TERM}."]
    changes = []
    for m in began:
        if m.drug_class == "anticoagulant":
            told.append(f"{m.drug.capitalize()} was started{_score(course)}.")
        changes.append(f"NEW: {m.drug}, {_what_for(m)}.")
    for m in ceased:
        told.append(f"{m.drug.capitalize()} was stopped.")
        changes.append(f"CEASED: {m.drug}, not taken beside an anticoagulant.")
    follow_up, actions = ["GP review within 1 week of discharge."], []
    buried = rng.random() < parameters()["admissions"]["buried_share"]
    if not any(m.drug_class == "anticoagulant" for m in began):
        told.append("An anticoagulant was discussed and not started in hospital.")
        # In the course it follows the sentence above; on its own it says what it is about.
        asked = f"P{TO_DISCUSS}" if buried else NONE_STARTED
        (told if buried else follow_up).append(asked)
        placement = "course_only" if buried else "follow_up"
        actions.append(_action("discuss_anticoagulant", asked, DISCUSS, placement))

    said, echo, _ = scan_said(scan)
    if NO_ATRIAL_THROMBUS in scan.text:
        said += f" {NO_ATRIAL_THROMBUS}"
    first, *others = _measured(course)
    investigations = [
        first,
        " ".join([*others, "Troponin not raised."]),
        f"Echocardiogram: {said}",
    ]
    new = {(m.drug, m.started) for m in began}  # the record's own may have an end by now
    medicines = [
        m.line + (" [NEW]" if (m.drug, m.started) in new else "")
        for m in record.taking(a.discharged)
        if m not in ceased
    ]
    # From the day before, as the atrial fibrillation is on the record from the day it is found.
    problems = Context(record, a.admitted - timedelta(days=1)).problems()
    return Document(
        id=f"{record.person.id}-DS-{number}",
        kind="discharge_summary",
        written=_moment(rng, a.discharged, zone),
        author=rmo,
        recipient=record.gp,
        specialty=UNIT,
        title="Discharge summary",
        text=laid_out(
            record, a, at, UNIT, consultant, rmo, diagnosis, None, problems, presenting, told,
            investigations, medicines, changes, follow_up,
        ),
        facts={
            "admission": {
                "reason": a.reason,
                "diagnosis": diagnosis,
                "hospital": at,
                "unit": UNIT,
                "admitted": a.admitted.isoformat(),
                "discharged": a.discharged.isoformat(),
                "length_of_stay_days": (a.discharged - a.admitted).days,
                "arrived_as": None,
            },
            "problems": problems,
            "medications": medicines,
            "allergies": Context(record, a.discharged).allergies(),
            "antibiotics": [],
            "echocardiogram": echo,
            **_facts(record, course, "diagnosis", actions),
        },
    )  # fmt: skip


def added(record: PatientRecord, course: Course | None) -> dict[date, Added]:
    """What an atrial fibrillation found during another admission adds to its summary, by the day
    of that admission; empty for every other course. Where the summary does not name it among the
    diagnoses, it is in the clinical course alone and nothing is asked of the GP: only what the
    hospital started and stopped is also among the medicines and their changes."""
    if course is None or course.onset.hospital is None or course.diagnosed is None:
        return {}
    onset, hospital = course.onset, course.onset.hospital
    if hospital.route != "other admission":
        return {}
    a = stay_of(record, hospital)
    assert a is not None
    began, ceased = _began(course), _ceased(record, course)
    nth = (onset.due - a.admitted).days + 1
    opening = f"New {TERM} was found" if hospital.named else f"{TERM.capitalize()} was noted"
    told = [f"{opening} on day {nth}, ventricular rate {onset.rate}"]
    for m in began:
        if m.drug_class == "anticoagulant":
            told.append(f"{m.drug.capitalize()} was started{_score(course)}.")
        else:
            told[0] += f"; {_short(m).lower()} was started"
    told[0] += "."
    told += [f"{m.drug.capitalize()} was stopped." for m in ceased]
    requests: list[dict[str, Any]] = []
    if hospital.named:
        out = f"The patient remained in {TERM} at discharge, rate {hospital.rate_out}."
        told.insert(1, out)
        started = any(m.drug_class == "anticoagulant" for m in began)
        none = NONE_STARTED if a.creatinine_factors is None else SETTLING
        requests = _requests(f"p{TO_ARRANGE}", None if started else none)
    named = "diagnosis" if hospital.named else "course_only"
    return {
        a.admitted: Added(
            diagnosis=f"New {TERM}" if hospital.named else None,
            course=tuple(told),
            investigations=tuple(_measured(course)),
            requests=tuple(requests),
            follow_up=f"New {TERM}: {_sentences(requests)}" if requests else None,
            started=tuple((m, _what_for(m)) for m in began),
            stopped=tuple(ceased),
            results=_figures(course),
            facts={"new_condition": new_condition(record, course, named, bool(requests))},
        )
    }


def new_condition(record: PatientRecord, course: Course, named: str, asked: bool) -> dict[str, Any]:
    """What a summary says of the atrial fibrillation, as facts. `named`: "diagnosis", or
    "course_only" where only the clinical course has it. `asked`: whether the summary asks
    something of the GP about it."""
    hospital, decision = _hospital(course), course.decision
    by_hospital = decision is not None and decision.by_hospital
    return {
        "concept": CONCEPT,
        "term": TERM,
        "route": hospital.route,
        "found": course.onset.due.isoformat(),
        "tested": course.onset.due.isoformat() if course.tests else None,
        "rate": course.onset.rate,
        "rate_out": hospital.rate_out if named == "diagnosis" else None,  # else not stated
        "sent_in": hospital.sent_in,
        "named": named,
        "asked_of_gp": asked,
        "started": [m.drug for m in _began(course)],
        "stopped": [m.drug for m in _ceased(record, course)],
        "stroke_score": decision.stroke[0] if decision and by_hospital else None,
    }


def _hospital(course: Course) -> Hospital:
    """The hospital that found it, which every course of this module has."""
    assert course.onset.hospital is not None
    return course.onset.hospital


def _left(course: Course) -> date:
    left = _hospital(course).left
    assert left is not None
    return left


def _began(course: Course) -> list[MedicationEntry]:
    """What the hospital started: on the day the patient left."""
    return [m for m in course.started if m.started == _left(course)]


def _ceased(record: PatientRecord, course: Course) -> list[MedicationEntry]:
    """What the hospital stopped for the anticoagulant it started, from `record`, one with the
    course on it: also what the patient went on taking (`Hospital.keeps_nsaid`)."""
    if course.decision is None or not course.decision.by_hospital:
        return []
    left, why = _left(course), course.cfg["reason_stopped"]
    return [
        m
        for m in record.medications
        if m.drug_class in STOPS
        and (m.active_on(left) or (m.stopped == left and m.reason_stopped == why))
    ]


def _rate_told(record: PatientRecord, course: Course, began: list[MedicationEntry]) -> str:
    """Why the patient was admitted, and what was done about the rate."""
    left, out = _left(course), _hospital(course).rate_out
    new = next((m for m in began if m.drug_class in FOR_THE_RATE), None)
    went_on = next((m for m in record.taking(left) if m.drug_class in FOR_THE_RATE), None)
    was = f"the ventricular rate was {out} at discharge."
    if new is not None:
        return f"Admitted for rate control. {_short(new)} was started, and {was}"
    done = f"{_short(went_on)} was continued" if went_on else "No medicine for the rate was started"
    return f"Admitted for monitoring and investigation. {done}, and {was}"


def _short(m: MedicationEntry) -> str:
    """A medicine for the rate without its salt: "Metoprolol"."""
    return m.drug.split()[0].capitalize()


def _first_dose(m: MedicationEntry) -> str:
    """One dose of it: "Metoprolol 25 mg" for half a tablet of 50 mg."""
    assert m.strength is not None
    dose = m.strength
    if "half a tablet" in (m.directions or ""):
        amount, unit = dose.split(" ", 1)
        dose = f"{float(amount) / 2:g} {unit}"
    return f"{_short(m)} {dose}"


def _score(course: Course) -> str:
    """The stroke score behind a start, with its items."""
    assert course.decision is not None
    return f" ({_scored('CHA2DS2-VA', course.decision.stroke).replace(' (', ': ').rstrip(')')})"


def _what_for(m: MedicationEntry) -> str:
    """What a medicine that the hospital started is for, as the changes have it."""
    what = "to prevent stroke" if m.drug_class == "anticoagulant" else "for the rate"
    return f"{what} in {TERM}"


def _results(course: Course) -> dict[str, Result]:
    """What the hospital measured, by analyte: nothing during a stay for an acute kidney injury or
    heart failure, whose summary has results of its own."""
    return {r.analyte: r for p in (course.tests.panels if course.tests else ()) for r in p.results}


def _figures(course: Course) -> dict[str, float]:
    """The results that a summary always states, as facts."""
    results = _results(course)
    return {name: results[k].value for k, name in FIGURES.items() if k in results}


def _measured(course: Course) -> list[str]:
    """The sentences of the hospital's results: the blood count and the kidneys; where they were
    measured the thyroid, the liver and the coagulation; and what else is outside its interval,
    which the GP's note names too (`fibrillation_notes.outside`). None without results."""
    results = _results(course)
    if not results:
        return []
    out = [
        f"Haemoglobin {printed(results['haemoglobin'])} g/L, creatinine "
        f"{printed(results['creatinine'])} umol/L (eGFR {printed(results['egfr'])}), potassium "
        f"{printed(results['potassium'])} mmol/L."
    ]
    later = [
        f"{name} {printed(results[key])}{unit}"
        for key, name, unit in SHOWN
        if key in results and key not in ("haemoglobin", "creatinine")
    ]
    if later:
        out.append(f"{', '.join(later)}.")
    stated = {*FIGURES, "egfr"}
    if others := [r for k, r in results.items() if r.flag != "N" and k not in stated]:
        out.append(f"Outside the interval: {_flagged(others)}.")
    return out


def _requests(to_arrange: str, to_discuss: str | None) -> list[dict[str, Any]]:
    """The requests of a summary whose hospital did neither the thyroid test nor the
    echocardiogram: one sentence for both, and one about an anticoagulant where none started."""
    requests = [
        _action("thyroid_function", to_arrange, "thyroid function"),
        _action("echocardiogram", to_arrange, "echocardiogram"),
    ]
    if to_discuss is not None:
        requests.append(_action("discuss_anticoagulant", to_discuss, DISCUSS))
    return requests


def _sentences(requests: list[dict[str, Any]]) -> str:
    """The requests as the follow-up writes them, each sentence once."""
    return " ".join(dict.fromkeys(x["action"] for x in requests))


def _action(key: str, text: str, term: str, placement: str = "follow_up") -> dict[str, Any]:
    """A request to the GP, as discharge.py has them: the sentence, and the term in it that a
    reader looks for."""
    return {
        "key": key, "action": text, "term": term, "within_days": None, "placement": placement,
    }  # fmt: skip


def _facts(
    record: PatientRecord, course: Course, named: str, actions: list[dict[str, Any]]
) -> dict[str, Any]:
    """The facts that every summary of the course has."""
    return {
        "medication_changes": [
            {"drug": m.drug, "drug_class": m.drug_class, "change": change}
            for change, entries in (
                ("started", _began(course)),
                ("ceased", _ceased(record, course)),
            )
            for m in entries
        ],
        "hospital_results": _figures(course),
        "gp_actions": actions,
        "new_condition": new_condition(record, course, named, bool(actions)),
    }
