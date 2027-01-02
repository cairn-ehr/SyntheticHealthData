"""What the GP does about a slow pulse in an atrial fibrillation found during the history
(fibrillation_slow.py; ruled 2027-01-02)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta
from typing import Any

import pytest

from synthetichealthdata.cohort import fibrillation, fibrillation_course
from synthetichealthdata.cohort.fibrillation import FOR_THE_RATE, NEW, SLOW, Course
from synthetichealthdata.cohort.medicines import _entry, at_strength
from synthetichealthdata.cohort.model import (
    ConditionEntry,
    Document,
    MedicationEntry,
    PatientRecord,
)
from tests.fibrillation_cohort import (
    DUE,
    Drawn,
    before_end,
    drawn,
    drawn_by_hospital,
    forced,
    forced_on_all,
    found_at,
    hospital_on_all,
    plain_patient,
)

OLD = date(2020, 1, 1)
STARTED = "metoprolol tartrate 50 mg half a tablet twice daily"
"""What the GP starts for the rate (`fibrillation.rate_control`)."""


def _pulses(monkeypatch: pytest.MonkeyPatch, rate: Callable[[PatientRecord, int], int]) -> None:
    """Gives every note after the diagnosis the pulse that `rate` says for the record and the days
    since then, in place of the one drawn."""
    usual = fibrillation.pulse

    def stand_in(record: PatientRecord, day: date, drawn: int) -> tuple[int, str]:
        found = record.irregular_from
        if found is None or day <= found[0]:
            return usual(record, day, drawn)
        return rate(record, (day - found[0]).days), "irregularly irregular"

    monkeypatch.setattr(fibrillation, "pulse", stand_in)


def _with(monkeypatch: pytest.MonkeyPatch, medicine: MedicationEntry, failing: bool) -> None:
    """Gives every patient this medicine of old, and with `failing` heart failure."""
    beside = fibrillation_course.beside

    def with_it(onset: Any, others: Any, play: Any, record: PatientRecord) -> Any:
        """In the record that the courses are played on, where every medicine has its dose."""
        taken = tuple(sorted((*record.medications, medicine), key=lambda m: m.started))
        old = ConditionEntry("heart_failure", "Heart failure", None, OLD)
        conditions = (*record.conditions, *((old,) if failing else ()))
        record = replace(record, medications=taken, conditions=conditions)
        return beside(onset, others, play, record)

    monkeypatch.setattr(fibrillation_course, "beside", with_it)


def _gp_notes(r: PatientRecord, c: Course) -> list[Document]:
    """The GP's notes from the diagnosis on."""
    assert c.diagnosed is not None
    notes = (d for d in r.documents if d.kind == "progress_note")
    return [d for d in notes if d.written.date() >= c.diagnosed]


def _said(r: PatientRecord, c: Course) -> list[tuple[int, str]]:
    """The pulse of each note that speaks of the ventricular rate, and what it says of it."""
    return [
        (d.facts["pulse"], line)
        for d in _gp_notes(r, c)
        for line in d.facts["plan"]
        if line.startswith(("Slow ventricular rate", "Ventricular rate"))
    ]


def _for_the_rate(r: PatientRecord, day: date) -> list[str]:
    return [m.line for m in r.taking(day) if m.drug_class in FOR_THE_RATE]


def _all() -> Drawn:
    return [*drawn(), *drawn_by_hospital(), *forced_on_all(), *hospital_on_all()]


def test_a_first_slow_pulse_has_the_medicine_reviewed(monkeypatch: pytest.MonkeyPatch) -> None:
    """A one-off: nothing changes, and the next visit within two weeks says that it has passed."""
    index = plain_patient()
    _pulses(monkeypatch, lambda r, n: 47 if n < 9 else 68)
    r, _, c = forced(monkeypatch, index, DUE, rate=100)
    (slow, first), (later, second) = _said(r, c)
    assert slow == 47 and "on metoprolol tartrate: medicine reviewed" in first
    assert later == 68 and "no longer slow. Continue metoprolol tartrate." in second
    days = [a.day for a in c.answers]
    assert days[-1] - days[0] <= timedelta(days=18)  # a working day, from at most 14 days on
    assert _for_the_rate(r, before_end(1)) == [STARTED]


def test_a_pulse_that_stays_slow_stops_a_medicine_at_its_starting_dose(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ruled 2027-01-02: "most of us would stop it at that stage"."""
    index = plain_patient()

    def rate(r: PatientRecord, n: int) -> int:
        """Slow as long as the medicine is taken."""
        assert r.irregular_from is not None
        return 46 if _for_the_rate(r, r.irregular_from[0] + timedelta(days=n - 1)) else 64

    _pulses(monkeypatch, rate)
    r, _, c = forced(monkeypatch, index, DUE, rate=100)
    said = _said(r, c)
    assert [p for p, _ in said] == [46, 46, 64]
    assert "still slow (46): stop metoprolol tartrate." in said[1][1]
    assert "since metoprolol tartrate was stopped: it stays off." in said[2][1]
    (ours,) = [m for m in r.medications if m.drug_class == "beta_blocker"]
    assert ours.stopped is not None and ours.reason_stopped == "slow ventricular rate"


@pytest.mark.parametrize(
    ("drug", "strength", "directions", "lower"),
    [
        ("bisoprolol", "10 mg", None, "bisoprolol 5 mg daily"),
        ("bisoprolol", "2.5 mg", None, None),
        ("metoprolol tartrate", "50 mg", None, STARTED),
        ("metoprolol tartrate", "50 mg", "half a tablet twice daily", None),
        ("atenolol", "50 mg", None, "atenolol 50 mg half a tablet daily"),
    ],
)
def test_a_higher_dose_is_reduced_by_one_step(
    monkeypatch: pytest.MonkeyPatch,
    drug: str,
    strength: str,
    directions: str | None,
    lower: str | None,
) -> None:
    index = plain_patient()
    old = at_strength(_entry(drug, "beta_blocker", OLD, None), strength, directions)
    _with(monkeypatch, old, failing=False)
    _pulses(monkeypatch, lambda r, n: 46 if n < 20 else 66)
    r, _, c = forced(monkeypatch, index, DUE, rate=45)
    change = f"{drug} reduced to {lower.removeprefix(drug)[1:]}." if lower else f"stop {drug}."
    assert change in _said(r, c)[1][1]
    (before,) = [m for m in r.medications if m.drug == drug and m.started == OLD]
    words = "dose reduced for a slow ventricular rate" if lower else "slow ventricular rate"
    assert before.reason_stopped == words and before.stopped is not None
    new = [m.line for m in r.medications if m.drug == drug and m.started == before.stopped]
    assert new == ([lower] if lower else [])


@pytest.mark.parametrize(("strength", "done"), [("5 mg", "reduced to"), ("2.5 mg", "stop")])
def test_with_heart_failure_the_gp_calls_the_cardiologist(
    monkeypatch: pytest.MonkeyPatch, strength: str, done: str
) -> None:
    """Ruled 2027-01-02: "pick up the phone and briefly discuss options with the cardiologist"."""
    index = plain_patient()
    old = at_strength(_entry("bisoprolol", "beta_blocker", OLD, None), strength)
    _with(monkeypatch, old, failing=True)
    _pulses(monkeypatch, lambda r, n: 46 if n < 20 else 66)
    r, _, c = forced(monkeypatch, index, DUE, rate=45)
    line = _said(r, c)[1][1]
    assert "Discussed with the cardiologist by phone today" in line and done in line


def test_below_40_the_medicine_stops_and_the_cause_is_looked_for(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    index = plain_patient()
    _pulses(monkeypatch, lambda r, n: 37 if 12 < n < 40 else 63)
    r, _, c = forced(monkeypatch, index, DUE, rate=100)
    pulse, line = _said(r, c)[0]
    assert pulse == 37 and "on metoprolol tartrate: stop metoprolol tartrate today." in line
    assert "Electrolytes requested." in line and "?AV block" in line
    answer = c.answers[0]
    assert answer.tests is not None and answer.again is not None
    assert answer.day < answer.tests < answer.again
    asked = [e for e in r.episodes if e.collected.date() == answer.tests]
    assert "EUC" in {p.code for e in asked for p in e.panels}
    (check,) = [d for d in _gp_notes(r, c) if d.written.date() == answer.again]
    assert check.title == "Atrial fibrillation: pulse check"
    assert "potassium" in check.text
    assert not _for_the_rate(r, answer.day)


def test_below_40_nothing_is_asked_for_twice(monkeypatch: pytest.MonkeyPatch) -> None:
    """At the visit after another admission the ECG is done, the hospital has tested the kidneys
    that week, and the thyroid test is asked for already: they serve. So do the tests of the
    diagnosis at the visit for the results, which has no ECG."""
    index = plain_patient()
    _pulses(monkeypatch, lambda r, n: 37 if n < 12 else 63)
    r, _, c = found_at(monkeypatch, "other admission", index=index, rate=100, visit=0.0)
    (_, line), note = _said(r, c)[0], _gp_notes(r, c)[0]
    assert "ECG (in practice)" in note.text and "TFT" in note.text.split("requested")[0]
    assert "today. Cardiology review requested" in line and not c.answers[0].panels
    # The next visit waits for the tests that are coming.
    assert c.answers[0].tests == next(day for day, _, why in c.collections if why == NEW)
    said = note.text.lower()
    assert "no rate control" not in said and "ventricular rate slow" in said

    r, _, c = forced(monkeypatch, index, DUE, rate=100)
    assert "ST changes. Cardiology review requested" in _said(r, c)[0][1]
    assert not c.answers[0].panels and not any(why == SLOW for _, _, why in c.collections)


def test_an_ecg_below_40_is_looked_into_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """Its tests and its ECG are those of the diagnosis."""
    index = plain_patient()
    _pulses(monkeypatch, lambda r, n: 62)
    r, _, c = forced(monkeypatch, index, DUE, rate=36)
    pulse, line = _said(r, c)[0]
    assert pulse == 36 and "Cardiology review requested: ?AV block." in line
    assert "electrolytes" not in line and c.answers[0].tests is None


def test_a_slow_pulse_without_a_medicine_goes_to_the_cardiologist_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    index = plain_patient()
    _pulses(monkeypatch, lambda r, n: 44)
    r, _, c = forced(monkeypatch, index, DUE, rate=70)
    said = [line for _, line in _said(r, c)]
    assert "no medicine that slows it" in said[0]
    assert "Cardiology review requested: ?AV block." in said[1]
    assert said[2:] and all("cardiology review awaited" in line for line in said[2:])


def test_no_slow_pulse_is_passed_over() -> None:
    """In every cohort drawn for the tests: the answer is in the note of the pulse, none goes on
    with a medicine below 40, and "rate controlled" is not said of a slow one."""
    slow = 0
    for r, c in _all():
        notes = _gp_notes(r, c)
        days = [d.written.date() for d in notes]
        for d, day in zip(notes, days, strict=True):
            pulse = d.facts["pulse"]
            if pulse >= 50 or days.count(day) > 1:
                continue
            slow += 1
            about = [x for x in d.facts["plan"] if "entricular rate" in x and str(pulse) in x]
            assert len(about) == 1 and d.text.count(about[0]) == 1, d.id
            assert "rate controlled" not in d.text, d.id
            assert pulse >= 40 or not _for_the_rate(r, day), d.id
    assert slow > 5


def test_the_visits_for_the_pulse_are_on_days_of_their_own() -> None:
    own = 0
    for r, c in _all():
        own += sum(a.again is not None for a in c.answers)
        visits = [v.day for v in c.visits]
        assert len(visits) == len(set(visits)), r.person.id
        ids = [d.id for d in r.documents if "-NOTE-AF" in d.id]
        assert ids == sorted(set(ids), key=lambda x: int(x.split("-AF")[1])), r.person.id
        for d in _gp_notes(r, c):
            assert d.facts["plan"] and d.text.rstrip().split("\n")[-1] != "A/P:", d.id
    assert own > 3


def test_the_pulse_rises_once_the_medicine_is_stopped(monkeypatch: pytest.MonkeyPatch) -> None:
    """From a rate at discharge with the medicine in it, by what it had taken off, from the day
    after."""
    r, _, c = found_at(monkeypatch, "emergency", rate=128, rate_out=89)
    assert c.diagnosed is not None and r.irregular_from is not None
    day = c.diagnosed + timedelta(days=40)
    raised = replace(r, irregular_from=(*r.irregular_from[:4], ((day, 15.0),)))
    days = [day, day + timedelta(days=1)]
    assert [fibrillation.pulse(raised, on, 72)[0] for on in days] == [89, 104]
