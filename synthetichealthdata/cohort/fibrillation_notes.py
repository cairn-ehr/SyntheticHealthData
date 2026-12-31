"""The documents of atrial fibrillation that the GP finds during an adult's history (issue 20): the
notes of the diagnosis, of the results, of the pain management review after an NSAID is stopped, of
the review and of a change of the anticoagulant for the kidneys (`-NOTE-AF1` and so on, in the order
of their days), and the echocardiogram asked for at the diagnosis (scans.py).

Rendered from the record and its course (fibrillation_course.py), after the example notes A to G of
the design (docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md). Every
number, drug and finding of a note is one the record holds on its day. Wording for test data, not
clinical guidance (see documents.py).
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.fibrillation import (
    FOR_THE_RATE,
    Course,
    Visit,
    nsaid_stopped,
    score,
)
from synthetichealthdata.cohort.fibrillation_course import owed
from synthetichealthdata.cohort.kidney_diagnosis import free_day, span
from synthetichealthdata.cohort.kidney_notes import _note, pain_review_note, printed
from synthetichealthdata.cohort.medicines import min_egfr
from synthetichealthdata.cohort.model import Document, PatientRecord, Result
from synthetichealthdata.cohort.onset_notes import _listed, beside_the_notes
from synthetichealthdata.cohort.rendering import Context, _day
from synthetichealthdata.cohort.scans import (
    NO_VALVE_DISEASE,
    conclusion,
    echocardiogram,
    left_atrium,
)

KEY = "AF"
"""What the notes' ids say of the course, as kidney_notes.py has "CKD"."""
WHEN = "when an anticoagulant started"
"""When an NSAID stopped, as the note of its pain management review says it."""
SHOWN = (
    ("haemoglobin", "haemoglobin", " g/L"),
    ("creatinine", "creatinine", " umol/L"),
    ("tsh", "TSH", " mIU/L"),
    ("alt", "ALT", " U/L"),
    ("pt", "PT", " s"),
    ("inr", "INR", ""),
    ("aptt", "APTT", " s"),
    ("fibrinogen", "fibrinogen", " g/L"),
)
"""The results a note quotes: the analyte, what the note calls it, and its unit as written."""
WRITTEN = {"10*": "x10^", "[IU]": "IU", "{1.73_m2}": "1.73 m2", "{INR}": ""}
"""What a note writes for a part of a unit that UCUM writes in its own way."""
NOT_STARTED = {
    "score 0": "no anticoagulant is recommended at this score.",
    "bleeding": "the bleeding risk weighs against an anticoagulant at this score; not started.",
    "fall": "an anticoagulant is recommended on the score. The risk of bleeding with a fall was "
    "weighed with the patient; not started.",
    "score 1": "the benefit of an anticoagulant is less certain at this score. Risks and benefit "
    "discussed; not started.",
    "prefers": "an anticoagulant is recommended on the score. The patient prefers not to start "
    "one; not started.",
}
"""What the deciding note says for each reason of `fibrillation.reason`: the design's examples E, F
and G, and call 8 of the plan."""
ACTIONS = {
    "severe_aortic_stenosis": "Severe aortic stenosis: referred to cardiology for consideration of "
    "aortic valve intervention.",
    "lv_thrombus": "Left ventricular thrombus: to be discussed with the treating cardiologist "
    "today.",
}
"""What the review does about a finding that the conclusion of the echocardiogram states, by its key
in imaging_findings.toml: what the report itself recommends. Ruled 2026-12-30: "the note should
repeat the findings and action should be taken"."""


def fibrillation_documents(
    record: PatientRecord,
    course: Course,
    written: tuple[Document, ...],
    rng: random.Random,
    zone: ZoneInfo,
    end: date,
) -> tuple[Document, ...]:
    """`written` with the documents of the course that are written before `end`, and without the
    yearly review of the results that a note of the course is already about."""
    if course.diagnosed is None:
        return written
    # Each from a stream of its own, so that none moves the draws of another.
    for_notes, for_scan = random.Random(rng.random()), random.Random(rng.random())
    # Not the "kidneys" note: it states the kidney function alone of a routine collection.
    about = {t for v in course.visits if v.kind != "kidneys" for t in v.tests}
    out = list(beside_the_notes(written, record, about))
    scan = _recent_echocardiogram(course, written, end)
    if scan is None and course.echo is not None:
        at = Context(record, course.echo)
        failing = any(c.concept == "heart_failure" and c.active_on(at.day)
                      for c in record.conditions)  # fmt: skip
        number = 1 + sum(d.kind == "imaging_report" for d in out)
        scan = echocardiogram(at, for_scan, zone, number, failing)
        out.append(scan)
    # One there already at the diagnosis is not asked for again; one from the end on is not in the
    # history, but was asked for.
    on_file = scan is not None and scan.written.date() < course.diagnosed
    review = None
    if scan is not None and course.decision is not None:
        day = _review_day(record, course, scan, on_file)
        review = day if day < end else None
    # Each note has the number of its place, whatever the order they are written in here.
    days = sorted([v.day for v in course.visits] + ([review] if review else []))
    place = {day: n for n, day in enumerate(days, 1)}
    for visit in course.visits:
        n = place[visit.day]
        if visit.kind == "diagnosis":
            out.append(_diagnosis(record, course, visit, n, on_file, for_notes, zone))
        elif visit.kind == "results":
            out.append(_results_visit(record, course, visit, n, scan, on_file, for_notes, zone))
    if scan is not None and review is not None:
        out.append(_review(record, course, review, place[review], scan, for_notes, zone))
    # Drawn last, so that the notes above are as they were without them.
    for visit in course.visits:
        n = place[visit.day]
        if visit.kind == "pain review":
            assert course.decision is not None
            drug, since = nsaid_stopped(record, course), course.decision.day
            out.append(
                pain_review_note(record, n, visit.day, drug, since, WHEN, for_notes, zone, key=KEY)
            )
        elif visit.kind == "kidneys":
            out.append(_kidneys(record, course, visit, n, for_notes, zone))
    return tuple(sorted(out, key=lambda d: d.written))


def _recent_echocardiogram(
    course: Course, written: tuple[Document, ...], end: date
) -> Document | None:
    """The latest echocardiogram among `written` in the 24 months before the course's would be due:
    then the patient has no second one (call 6 of the plan)."""
    due = course.echo or end
    since = due - timedelta(days=course.cfg["echo_recent_days"])
    recent = [
        d
        for d in written
        if d.facts.get("procedure") == "ECHO" and since <= d.written.date() <= due
    ]
    return max(recent, key=lambda d: d.written, default=None)


def _review_day(record: PatientRecord, course: Course, scan: Document, on_file: bool) -> date:
    """The day of the review: soon after the report of the echocardiogram that was asked for, or
    some weeks after the diagnosis where one was on file; after the visit that decided about an
    anticoagulant, which a stay in hospital may have moved, and not before a medicine the course
    started for the rate has lowered it (`fibrillation.pulse`). Not on the day of another visit
    of the course."""
    assert course.diagnosed is not None and course.decision is not None
    since, key = course.diagnosed, "review_days"
    if not on_file:
        since, key = scan.written.date(), "review_after_echo_days"
    day = since + span(course.onset.days[3], course.cfg[key])
    day = max(day, course.decision.day + timedelta(days=1))
    for m in course.started:
        if m.drug_class in FOR_THE_RATE:
            day = max(day, m.started + timedelta(days=course.cfg["pulse_fall_days"]))
    day = free_day(record, day)
    while day in {v.day for v in course.visits}:
        day = free_day(record, day + timedelta(days=1))
    return day


def _results(record: PatientRecord, course: Course, day: date) -> tuple[str | None, dict[str, str]]:
    """The results on which the visit of `day` decides, as the note prints them and as facts: the
    latest of each reported before it, with the day it was collected. Only those as recent as the
    course asks for (`recent_test_days`); None where there are none."""
    assert course.diagnosed is not None
    since = course.diagnosed - timedelta(days=course.cfg["recent_test_days"])
    known = replace(record, episodes=tuple(e for e in record.episodes if e.issued.date() < day))
    latest = {
        key: (r, e.collected.date())
        for key, (r, e) in Context(known, day).results().items()
        if e.collected.date() >= since
    }
    facts: dict[str, str] = {}
    by_day: dict[date, list[str]] = {}
    for key, name, unit in SHOWN:
        if key not in latest:
            continue
        found, on = latest[key]
        facts[key] = printed(found)
        words = f"{name} {facts[key]}{unit}"
        if key == "creatinine" and "egfr" in latest:  # none is reported before 18
            facts["egfr"] = printed(latest["egfr"][0])
            words += f" (eGFR {facts['egfr']})"
        by_day.setdefault(on, []).append(words)
    shown = "; ".join(f"{', '.join(words)} on {_day(on)}" for on, words in by_day.items())
    return f"{shown}." if shown else None, facts


def _with_unit(r: Result) -> str:
    """A result with its unit as a note writes it: `WRITTEN` for the parts of UCUM it does not."""
    unit = r.unit
    for ucum, words in WRITTEN.items():
        unit = unit.replace(ucum, words)
    return f"{printed(r)} {unit}".rstrip()


def _outside(record: PatientRecord, course: Course, visit: Visit) -> list[str]:
    """The plan line for the results of the course's own tests that are outside their interval, as
    a list of one, or of none. Their panels are the ones `fibrillation_course.played` repeats."""
    ((collected, asked, _), *_) = course.collections
    assert visit.tests == (collected,)
    named = []
    for e in record.episodes:
        if e.collected.date() != collected:
            continue
        for r in (r for p in e.panels if p.code in asked for r in p.results if r.flag != "N"):
            name = ANALYTES[r.analyte].display
            name = name if name[:2].isupper() else name[0].lower() + name[1:]
            side = "high" if r.flag.startswith("H") else "low"
            named.append(f"{name} {_with_unit(r)} ({side})")
    if not named:
        return []
    return [f"Outside the interval on {_day(collected)}: {', '.join(named)}; to be repeated in six "
            "weeks."]  # fmt: skip


def _scored(name: str, counted: tuple[int, tuple[str, ...]]) -> str:
    """A score as a note states it: "CHA2DS2-VA 2 (age 65 to 74, hypertension)"."""
    points, items = counted
    return f"{name} {points}" + (f" ({', '.join(items)})" if items else "")


def decision_line(record: PatientRecord, course: Course) -> str:
    """The plan line of the visit that decides about an anticoagulant: both scores with their
    items, then the medicine that starts and what stops for it, or why none starts."""
    d = course.decision
    assert d is not None
    opening = f"Atrial fibrillation, {_scored('CHA2DS2-VA', d.stroke)}, "
    opening += f"{_scored('HAS-BLED', d.bleeding)}: "
    if d.reason is not None:
        return opening + NOT_STARTED[d.reason]
    entry = next(m for m in course.started if m.drug_class == "anticoagulant")
    ceased = [
        f" {m.drug.capitalize()} stopped."
        for m in record.medications
        if m.stopped == d.day and m.reason_stopped == course.cfg["reason_stopped"]
    ]
    if nsaid_stopped(record, course) is not None:  # as the kidney note says it
        ceased.append(" NSAIDs to be avoided from now on. Pain management review in 2 to 4 weeks.")
    # Ruling 4 of the design's second round, in its words.
    higher = d.bleeding[0] > d.stroke[0]
    weighed = " The bleeding risk was weighed against the benefit." if higher else ""
    return f"{opening}start {entry.line}.{weighed} Bleeding advice given.{''.join(ceased)}"


def _diagnosis(
    record: PatientRecord,
    course: Course,
    visit: Visit,
    n: int,
    on_file: bool,
    rng: random.Random,
    zone: ZoneInfo,
) -> Document:
    """The note of the ECG (examples A and C): what the patient came with, the rate, a medicine for
    it, the stroke score and what is asked for. It decides about an anticoagulant too where every
    test was done lately."""
    day, onset = visit.day, course.onset
    deciding = course.decision is not None and course.decision.day == day
    asked = [
        "coagulation profile" if p == "COAG" else p for p in owed(record, day, record.episodes)
    ]
    opening = f"New atrial fibrillation{' with symptoms' if onset.symptom else ', well'}"
    started = next((m for m in course.started if m.drug_class in FOR_THE_RATE), None)
    taken = {m.drug_class: m.drug for m in record.taking(day)}
    limit = course.cfg["rate_treated_from"]
    if started is not None:
        asthma = any(c.concept == "asthma" and c.active_on(day) for c in record.conditions)
        why = " (asthma: no beta blocker)" if asthma and "beta_blocker" not in taken else ""
        plan = [f"{opening}.", f"Start {started.line} for the rate{why}."]
    elif onset.rate < limit:
        plan = [f"{opening}, rate under {limit}: no medicine for the rate."]
    else:  # call 7 of the plan
        plan = [f"{opening}.", f"Already takes {taken['digoxin']}: no medicine for the rate."]
    if deciding:
        plan.append(decision_line(record, course))
    else:
        points, items = score(record, day)
        recommended = (
            "no anticoagulant is recommended at this score."
            if points == 0
            else "an anticoagulant may be considered; the benefit is less certain at this score. "
            "Discussed; to decide with the results."
            if points == 1
            else "an anticoagulant is recommended. Discussed; to decide with the results."
        )
        plan.append(f"{_scored('CHA2DS2-VA', (points, items))}: {recommended}")
    names = _listed(asked) if asked else ""
    requested = [f"{names[0].upper()}{names[1:]} requested."] if asked else []
    requested += [] if on_file else ["Echocardiogram requested."]
    if requested:
        plan.append(" ".join(requested))
    review = "Review at 4 to 6 weeks" if on_file else "Review when the echocardiogram is back"
    review = "Review with results in one week" if asked else review
    at_once = "; to attend at once with chest pain, breathlessness or a faint."
    plan.append(review + ("." if onset.symptom else at_once))
    shown, facts = _results(record, course, day) if deciding else (None, {})
    return _note(
        record, n, day, "New diagnosis: atrial fibrillation",
        f"Attends with {onset.symptom}. No chest pain, no faint."
        if onset.symptom
        else "Attends for a blood pressure check. No palpitations, breathlessness, chest pain or "
        "dizziness.",
        shown, plan,
        {"visit": onset.symptom or "blood pressure check", "results": facts}, rng, zone,
        course.pressure if deciding else None, KEY,
        "Chest clear, no ankle oedema.\nECG (in practice): atrial fibrillation, ventricular rate "
        f"{onset.rate}, no acute ST changes.",
    )  # fmt: skip


def _results_visit(
    record: PatientRecord,
    course: Course,
    visit: Visit,
    n: int,
    scan: Document | None,
    on_file: bool,
    rng: random.Random,
    zone: ZoneInfo,
) -> Document:
    """The note of the visit for the results, which decides about an anticoagulant (examples B, E, F
    and G)."""
    shown, facts = _results(record, course, visit.day)
    plan = [decision_line(record, course), *_outside(record, course, visit)]
    if on_file:
        plan.append("Review at 4 to 6 weeks.")
    elif scan is None or scan.written.date() > visit.day:
        plan.append("Echocardiogram booked. Review when it is back.")
    return _note(
        record, n, visit.day, "Atrial fibrillation: results",
        "Attends for results." + ("" if course.onset.symptom else " Remains well."),
        shown, plan, {"results": facts}, rng, zone, course.pressure, KEY,
    )  # fmt: skip


def _review(
    record: PatientRecord,
    course: Course,
    day: date,
    n: int,
    scan: Document,
    rng: random.Random,
    zone: ZoneInfo,
) -> Document:
    """The review with the echocardiogram (example D): the report's conclusion and the left atrium,
    what is done about a finding (`ACTIONS`) or a reduced ejection fraction, how the medicines are
    tolerated, and what goes on. A finding that the conclusion leaves out stays unremarked: whether
    a reader sees it is what it is there to test."""
    taken = record.taking(day)
    ours = {m.drug for m in course.started if m.drug_class != "paracetamol"}
    symptom = course.onset.symptom
    for_the_rate = [m.drug for m in taken if m.drug_class in FOR_THE_RATE]
    subjective = "Attends for review." if symptom else "Remains well."
    if symptom and any(m.drug_class in FOR_THE_RATE for m in course.started):
        verb = "have" if symptom == "palpitations" else "has"
        subjective = f"{symptom.capitalize()} {verb} settled."
    if tolerated := [m.drug for m in taken if m.drug in ours]:
        subjective += f" Tolerating {_listed(tolerated)}."
    facts = {"lvef": str(scan.facts["lvef"]), "left_atrium": left_atrium(scan)}
    on = _day(scan.written)
    atrium = f"{facts['left_atrium']} dilated"
    # Joined to the sentence before it, so that the note prints the fact as it is recorded.
    said = conclusion(scan).replace(f". {atrium.capitalize()}", f", {atrium}")
    shown = f"echocardiogram of {on}: {said[0].lower()}{said[1:]}"
    if "left atrium" not in shown:
        shown += f" Left atrium {atrium}."
    if NO_VALVE_DISEASE in scan.text:
        shown += f" {NO_VALVE_DISEASE}"
    found = scan.facts["incidental"]
    actions = [ACTIONS[found["key"]]] if found and found["placement"] == "conclusion" else []
    if scan.facts["reduced"]:
        actions.append(
            f"Ejection fraction {facts['lvef']}% with new atrial fibrillation: cardiology review "
            "requested."
        )
    going_on = for_the_rate + [m.drug for m in taken if m.drug_class == "anticoagulant"]
    controlled = "rate controlled" if for_the_rate else "no medicine for the rate"
    continued = f" Continue {_listed(going_on)}." if going_on else ""
    return _note(
        record, n, day, "Atrial fibrillation: review", subjective, shown,
        [
            f"Atrial fibrillation, {controlled}.{continued}",
            *actions,
            "Alcohol and exercise discussed.",
        ],
        {"results": {"echocardiogram": on, **facts}}, rng, zone, key=KEY,
    )  # fmt: skip


def _kidneys(
    record: PatientRecord, course: Course, visit: Visit, n: int, rng: random.Random, zone: ZoneInfo
) -> Document:
    """The note of the visit that changes the anticoagulant, because the kidneys no longer allow
    the one taken (`fibrillation_course.barred`)."""
    (collected,) = visit.tests
    values = {
        r.analyte: printed(r)
        for e in record.episodes
        if e.collected.date() == collected
        for p in e.panels
        for r in p.results
        if r.analyte in ("creatinine", "egfr")
    }
    old = next(m for m in course.started if m.stopped == visit.day)
    new = next(m for m in course.started if m.started == visit.day)
    limit = min_egfr(old.drug, "anticoagulant")
    return _note(
        record, n, visit.day, "Atrial fibrillation: kidney function", "Attends for results.",
        f"creatinine {values['creatinine']} umol/L (eGFR {values['egfr']}) on {_day(collected)}.",
        [
            f"Atrial fibrillation: {old.drug} is not taken below an eGFR of {limit:g}. Stopped; "
            f"start {new.line}.",
            "Bleeding advice given.",
        ],
        {"results": values}, rng, zone, key=KEY,
    )  # fmt: skip
