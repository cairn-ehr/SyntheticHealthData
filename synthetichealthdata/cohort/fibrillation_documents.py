"""Which documents an atrial fibrillation found during an adult's history brings, and when (issue
20): the GP's notes (`-NOTE-AF1` and so on, in the order of their days; fibrillation_notes.py, and
around a hospital that finds it fibrillation_after.py), its echocardiogram (scans.py), and the
summary of a hospital that the patient came to for it (fibrillation_summaries.py).
"""

from __future__ import annotations

import random
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.fibrillation import FOR_THE_RATE, NEW, Course, nsaid_stopped
from synthetichealthdata.cohort.fibrillation_after import WHEN_AFTER, after_note, sent_in_note
from synthetichealthdata.cohort.fibrillation_notes import (
    KEY,
    WHEN,
    _diagnosis,
    _kidneys,
    _results_visit,
    _review,
)
from synthetichealthdata.cohort.fibrillation_slow import pulse_note
from synthetichealthdata.cohort.fibrillation_summaries import admission_summary, emergency_summary
from synthetichealthdata.cohort.kidney_diagnosis import free_day, span
from synthetichealthdata.cohort.kidney_notes import pain_review_note
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.onset_notes import beside_the_notes
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.scans import echocardiogram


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
    for_notes, for_scan, for_summary = (random.Random(rng.random()) for _ in range(3))
    # Not the "kidneys" note: it states the kidney function alone of a routine collection. Nor that
    # of a pulse taken again.
    about = {t for v in course.visits if v.kind not in ("kidneys", "pulse") for t in v.tests}
    out = list(beside_the_notes(written, record, about))
    found_by = course.onset.hospital
    in_hospital = found_by is not None and found_by.route == "admission"
    scan = _echocardiogram_since(course, written, end)
    if scan is None and course.echo is not None:
        at = Context(record, course.echo)
        failing = any(c.concept == "heart_failure" and c.active_on(at.day)
                      for c in record.conditions)  # fmt: skip
        number = 1 + sum(d.kind == "imaging_report" for d in out)
        echoes = [d for d in written if d.facts.get("procedure") == "ECHO"]
        before = max(echoes, key=lambda d: d.written, default=None)
        scan = echocardiogram(at, for_scan, zone, number, failing, True, before)
        if not in_hospital:
            out.append(scan)
    # An echocardiogram from the end on was asked for, and is not in the history. That of an
    # admission for it is the hospital's: its summary quotes it, and no report goes to the GP, whose
    # first visit is the review too.
    review = None
    if scan is not None and course.decision is not None and not in_hospital:
        day = _review_day(record, course, scan)
        review = day if day < end else None
    # Each note has the number of its place, whatever the order they are written in here.
    days = sorted([v.day for v in course.visits] + ([review] if review else []))
    place = {day: n for n, day in enumerate(days, 1)}
    for visit in course.visits:
        n = place[visit.day]
        if visit.kind == "diagnosis":
            out.append(_diagnosis(record, course, visit, n, for_notes, zone))
        elif visit.kind == "sent in":
            out.append(sent_in_note(record, course, visit, n, for_notes, zone))
        elif visit.kind == "after hospital":
            out.append(after_note(record, course, visit, n, scan, for_notes, zone))
        elif visit.kind == "results":
            out.append(_results_visit(record, course, visit, n, scan, for_notes, zone))
    if scan is not None and review is not None:
        out.append(_review(record, course, review, place[review], scan, for_notes, zone))
    # Drawn last, so that the notes above are as they were without them.
    for visit in course.visits:
        n = place[visit.day]
        if visit.kind == "pain review":
            assert course.decision is not None
            drug = nsaid_stopped(record, course)
            since = next(day for drug_class, day in course.stopped if drug_class == "nsaid")
            when = WHEN if since == course.decision.day else WHEN_AFTER
            out.append(
                pain_review_note(record, n, visit.day, drug, since, when, for_notes, zone, key=KEY)
            )
        elif visit.kind == "kidneys":
            out.append(_kidneys(record, course, visit, n, for_notes, zone))
    for visit in course.visits:
        if visit.kind == "pulse":
            out.append(pulse_note(record, course, visit, place[visit.day], for_notes, zone))
    if in_hospital:
        assert scan is not None
        out.append(admission_summary(record, course, scan, for_summary, zone))
    elif found_by is not None and found_by.route == "emergency":
        first = f"{record.person.id}-NOTE-{KEY}1"  # the GP's of that day, where one sent them in
        sent_by = next(d for d in out if d.id == first) if found_by.sent_in else None
        out.append(emergency_summary(record, course, sent_by, for_summary, zone))
    return tuple(sorted(out, key=lambda d: d.written))


def _echocardiogram_since(
    course: Course, written: tuple[Document, ...], end: date
) -> Document | None:
    """The echocardiogram of heart failure among `written` that falls between the diagnosis and the
    day of the course's own: then it is the one that was asked for. One from before the diagnosis
    is not: a new atrial fibrillation has its own (ruled 2027-01-01)."""
    assert course.diagnosed is not None
    due = course.echo or end
    since = [
        d
        for d in written
        if d.facts.get("procedure") == "ECHO" and course.diagnosed <= d.written.date() <= due
    ]
    return max(since, key=lambda d: d.written, default=None)


def _review_day(record: PatientRecord, course: Course, scan: Document) -> date:
    """The day of the review: soon after the report of the echocardiogram; after the visit that
    decided about an anticoagulant, which a stay in hospital may have moved, and after the first one
    after the hospital that found it; with the report of the tests it asked for; and not before a
    medicine the course started for the rate has lowered it (`fibrillation.pulse`). Not on the day
    of another visit of the course."""
    assert course.decision is not None
    day = scan.written.date() + span(course.onset.days[3], course.cfg["review_after_echo_days"])
    day = max(day, course.decision.day + timedelta(days=1))
    for v in course.visits:
        if v.kind == "after hospital":
            day = max(day, v.day + timedelta(days=1))
    for e in record.episodes:
        if any(e.collected.date() == on and why == NEW for on, _, why in course.collections):
            day = max(day, e.issued.date() + timedelta(days=1))
    for m in course.started:
        if m.drug_class in FOR_THE_RATE:
            day = max(day, m.started + timedelta(days=course.cfg["pulse_fall_days"]))
    day = free_day(record, day)
    while day in {v.day for v in course.visits}:
        day = free_day(record, day + timedelta(days=1))
    return day
