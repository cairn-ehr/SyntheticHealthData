"""A result that asks for no change in management "can be answered by phone", and most are
never told: about 1 in 20 is, for an anxious carer (the maintainer's rulings of 2026-12-06).
A review that happens anyway states it; a result that needs action still brings the child in
(test_acute_tests.py)."""

from __future__ import annotations

from datetime import timedelta
from math import sqrt

import pytest

from synthetichealthdata.cohort.acute_visits import NOT_IMPROVING
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.ward_summaries import TAKEN_OVER
from synthetichealthdata.cohort.workdays import is_working_day
from tests.test_acute_tests import (
    CFG,
    SPEC,
    _calls_for_action,
    _issued,
    _notes,
    _sent,
    _words,
    children_tested,
)

TOLD = CFG["results"]["told"]


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    return children_tested()


def _calls(r: PatientRecord) -> dict[str, Document]:
    """The telephone note that states each report, by the report's id."""
    return {rid: d for d in _notes(r).values() if d.id.endswith("T") for rid in d.facts["results"]}


def test_a_result_that_asks_for_nothing_is_seldom_told_by_telephone(children) -> None:  # type: ignore[no-untyped-def]
    owed = told = at_review = 0
    for r in children:
        notes, calls = _notes(r), _calls(r)
        for first, kind, rid, report in _sent(r):
            if report is None or _calls_for_action(first, kind, report):
                assert rid not in calls  # not yet in, or it brings the child in
                continue
            call, review = calls.get(rid), notes.get(first.id + "R")
            stated = review is not None and rid in review.facts["results"]
            if stated and call is None:
                at_review += 1
            # A review that states a result on or before the day a call would be made spares
            # the call: so a call that is made comes before any review that states it too.
            assert call is None or not stated or call.written < review.written
            # A report of the last days may not have been told yet.
            if not stated and _issued(report).date() < SPEC.as_of - timedelta(days=10):
                owed += 1
                told += call is not None
    assert owed > 300 and at_review > 50
    share = CFG["results"]["told_share"]
    assert told / owed == pytest.approx(share, abs=4 * sqrt(share * (1 - share) / owed))
    assert 0 < told < owed / 5  # a few are told; most never are


def test_a_call_is_by_telehealth_states_its_results_and_changes_nothing(
    children,
) -> None:  # type: ignore[no-untyped-def]
    calls = several = 0
    for r in children:
        reports = {rid: (first, kind, report) for first, kind, rid, report in _sent(r)}
        days = [e.when.date() for e in r.encounters]
        visits = {e.document_id: e for e in r.encounters}
        for note in _notes(r).values():
            if not note.id.endswith("T"):
                continue
            calls += 1
            several += len(note.facts["results"]) > 1
            visit = visits[note.id]
            assert visit.mode == "telehealth" and visit.reason == "results review"
            day = visit.when.date()
            assert is_working_day(day) and days.count(day) == 1 and day < SPEC.as_of
            assert note.id == note.facts["first_visit"] + "T"
            assert note.facts["action"] is None and note.facts["medications"] == []
            assert f" - {TOLD}" in note.text
            assert not any(m.started == day for m in r.medications)
            for rid in note.facts["results"]:
                first, kind, report = reports[rid]
                assert report is not None and note.written > _issued(report)
                assert note.author == first.author
                assert _words(kind, report) in note.text
    assert calls > 20 and several > 0


def test_a_review_not_settling_says_what_is_done_about_it(children) -> None:  # type: ignore[no-untyped-def]
    """The maintainer, 2026-12-06: within 2 days the current approach continues and the child is
    reviewed again; later the diagnosis is reviewed; and an infant under 12 months whose
    pneumonia is not settling on its antibiotic is sent to hospital. The maintainer, 2026-12-15:
    a late review changes otitis media's amoxicillin, and adds azithromycin to pneumonia's."""
    words = CFG["unsettled"]
    seen = {"early": 0, "late": 0, "hospital": 0, "changed": 0, "added": 0}
    for r in children:
        notes = _notes(r)
        for d in notes.values():
            if not d.id.endswith("R"):
                continue
            key = d.facts["not_settling"]
            starts_something = d.facts["medications"] or d.facts["action"]
            second = key in ("changed", "added")  # the review's own second medicine
            unsettled = not d.facts["settling"] and (second or not starts_something)
            assert (key is not None) == unsettled, d.id
            if key is None:
                continue
            seen[key] += 1
            first = notes[d.facts["review_of"]]
            days = (d.written.date() - first.written.date()).days
            months = (d.written.date() - r.person.birth_date).days / 30.4375
            on = [m.drug for m in r.medications if m.started == first.written.date()]
            if second:
                assert days > words["early_days"] and len(d.facts["medications"]) == 1, d.id
                presentation = {"changed": "aom", "added": "pneumonia"}[key]
                assert d.facts["presentation"] == presentation, d.id
            elif key == "hospital":
                assert d.facts["presentation"] == "pneumonia" and months < 12 and on, d.id
                assert (
                    f" - Not settling on {on[0]}: referred to the emergency department." in d.text
                )
                # Sent to hospital, the child is not given the advice for watching at home.
                advice = CFG["presentations"][d.facts["presentation"]]["advice"]
                assert advice not in d.text, d.id
            else:
                assert key == ("early" if days <= words["early_days"] else "late"), d.id
                infant = d.facts["presentation"] == "pneumonia" and months < 12
                assert not (infant and first.facts["medications"]), d.id
            # A child still on a course is not said to have supportive care only. A course the
            # ward took over ran until the admission, which is on or after the review; one the
            # review itself changed ran until it.
            running = [m.drug for m in r.medications if m.started == first.written.date()
                       and (m.stopped is None or m.stopped > d.written.date()
                            or m.reason_stopped in (TAKEN_OVER, NOT_IMPROVING))]  # fmt: skip
            assert ("supportive care" in d.text) == (not running), d.id
    assert min(seen.values()) > 0, seen
