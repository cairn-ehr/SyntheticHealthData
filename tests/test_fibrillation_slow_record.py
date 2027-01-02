"""What an answer to a slow pulse leaves in the record (fibrillation_slow.py): nothing before its
day changes, the notes agree with the medicines and the tests, and a later slow pulse is a new one.
The answers themselves are in test_fibrillation_slow.py."""

from __future__ import annotations

from datetime import date, timedelta
from itertools import pairwise
from typing import Any

import pytest

from synthetichealthdata.cohort import fibrillation, fibrillation_slow
from synthetichealthdata.cohort.fibrillation import FOR_THE_RATE, SLOW, Course
from synthetichealthdata.cohort.medicines import _entry, at_strength
from synthetichealthdata.cohort.model import Document, MedicationEntry, PatientRecord
from synthetichealthdata.cohort.rendering import _day
from tests.fibrillation_cohort import (
    DUE,
    SPEC,
    before_end,
    everyone,
    forced,
    found_at,
    plain_patient,
)
from tests.test_fibrillation_slow import OLD, _for_the_rate, _gp_notes, _pulses, _said, _with

AFTER = timedelta(days=1)


def _beta_blocker(drug: str, strength: str, directions: str | None = None) -> MedicationEntry:
    """One the patient has taken for years."""
    return at_strength(_entry(drug, "beta_blocker", OLD, None), strength, directions)


def _on(r: PatientRecord, c: Course, day: date) -> Document:
    """The GP's note of `day`."""
    (note,) = [d for d in _gp_notes(r, c) if d.written.date() == day]
    return note


def _steps(monkeypatch: pytest.MonkeyPatch) -> list[tuple[PatientRecord, Any]]:
    """Fills, as a patient is drawn, with the record of each time it is played and the answer that
    was then given."""
    steps: list[tuple[PatientRecord, Any]] = []
    usual = fibrillation_slow.next_answer

    def seen(seed: int, record: PatientRecord, course: Course, end: date) -> Any:
        answer = usual(seed, record, course, end)
        steps.append((record, answer))
        return answer

    monkeypatch.setattr(fibrillation_slow, "next_answer", seen)
    return steps


def test_an_answer_changes_nothing_before_its_day(monkeypatch: pytest.MonkeyPatch) -> None:
    """The kidney test asked for below 40 is this adult's first eGFR under 30. It brings no
    nephrology letter, whose draws would move the yearly review that the answer stands in."""
    steps = _steps(monkeypatch)
    _pulses(monkeypatch, lambda r, n: 35 if n == 541 else 66)  # the day of the yearly review
    r, _, c = forced(monkeypatch, 3678, before_end(555), rate=100)
    (yearly,) = [d.written.date() for d in r.documents if d.id.endswith("-NOTE-1")]
    assert c.answers[0].day == yearly and "EUC" in c.answers[0].panels
    (asked,) = [e for e in r.episodes if e.collected.date() == c.answers[0].tests]
    assert any(x.analyte == "egfr" and x.value < 30 for p in asked.panels for x in p.results)
    for answer in c.answers:
        assert sum(d.text.count(answer.line) for d in _gp_notes(r, c)) == 1, answer
    assert len(steps) > 1
    for (before, answer), (after, _) in pairwise(steps):
        if answer is None:
            continue  # the whole course is played once more
        old, new = (
            [(d.id, d.written, d.text) for d in x.documents if d.written.date() < answer.day]
            for x in (before, after)
        )
        assert old == new


def test_a_slow_pulse_after_a_normal_one_is_a_new_one(monkeypatch: pytest.MonkeyPatch) -> None:
    """Below 40 the cause is looked for again, and the note does not say "still"."""
    index = plain_patient()
    _pulses(monkeypatch, lambda r, n: 37 if n < 12 or n > 60 else 66)
    r, _, c = forced(monkeypatch, index, DUE, rate=70)
    found = [line for pulse, line in _said(r, c) if pulse == 37]
    assert len(found) >= 2
    assert all(line.startswith("Slow ventricular rate today (37)") for line in found[:2])
    assert "Cardiology review requested: ?AV block." in found[0]
    assert "requested. Cardiology" in found[1] and c.answers[-2].panels
    assert "Cardiology review requested again: ?AV block." in found[1]


def test_a_pulse_that_falls_below_40_is_looked_into_after_a_referral(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Two of 40 to 49 had the cardiologist asked, and no tests of their own."""
    index = plain_patient()
    _pulses(monkeypatch, lambda r, n: 46 if n < 25 else 37)
    r, _, c = forced(monkeypatch, index, DUE, rate=70)
    said = _said(r, c)
    assert [pulse for pulse, _ in said[:3]] == [46, 46, 37]
    assert "Cardiology review requested: ?AV block." in said[1][1]
    assert "lectrolytes" in said[2][1] and "Cardiology review awaited." in said[2][1]
    assert any(a.panels for a in c.answers)


def test_the_yearly_review_lists_the_medicine_it_stops(monkeypatch: pytest.MonkeyPatch) -> None:
    index = plain_patient()
    _with(monkeypatch, _beta_blocker("metoprolol tartrate", "50 mg"), failing=False)
    _pulses(monkeypatch, lambda r, n: 66)
    r, _, _ = forced(monkeypatch, index, DUE, rate=70)
    (yearly,) = [d.written.date() for d in r.documents if d.id.endswith("-NOTE-1")]
    slow_on = (yearly - DUE).days
    before = next(d for d in r.documents if d.id.endswith("-NOTE-1"))

    _pulses(monkeypatch, lambda r, n: 35 if n == slow_on else 66)
    r, _, c = forced(monkeypatch, index, DUE, rate=70)
    note = _on(r, c, yearly)
    stopped = "metoprolol tartrate 50 mg twice daily (stopped today)"
    assert f"\n - {stopped}\n" in note.text and stopped in note.facts["medications"]
    assert "No regular medicines" not in note.text and "nil regular" not in note.text
    # The reading is of the medicines taken until then.
    assert note.facts["bp"] == before.facts["bp"]


def test_nothing_is_asked_for_that_was_done_or_is_coming(monkeypatch: pytest.MonkeyPatch) -> None:
    """An EUC collected in the week before or after the visit serves, whoever asked for it. The
    visit for the pulse waits for its report, and the yearly review of it is written as ever."""
    asked = served = 0
    for index in everyone()[2][:40]:
        reviews = []
        for slow in (66, 36):
            with pytest.MonkeyPatch.context() as patch:
                _pulses(patch, lambda r, n, slow=slow: slow if n > 30 else 66)
                r, _, c = forced(patch, index, before_end(500), rate=70)
            reviews.append([d.id for d in r.documents if d.id.endswith("-NOTE-1")])
        assert reviews[0] == reviews[1]
        for a in c.answers:
            near = [
                e
                for e in r.episodes
                if abs((e.collected.date() - a.day).days) <= 7
                and e.collected.date() != (a.tests if "EUC" in a.panels else None)
                and any(p.code == "EUC" for p in e.panels)
            ]
            if "EUC" in a.panels:
                asked += 1
                assert not near, (r.person.id, a)
            if a.tests and a.again:
                read = [e.issued.date() for e in r.episodes if e.collected.date() == a.tests]
                assert read and max(read) < a.again, (r.person.id, a)
            served += bool(near) and "Slow ventricular rate today (36)" in a.line
    assert asked > 3 and served > 1


def test_the_ecg_is_done_at_the_visit(monkeypatch: pytest.MonkeyPatch) -> None:
    index = plain_patient()
    _pulses(monkeypatch, lambda r, n: 37 if 12 < n < 40 else 63)
    r, _, c = forced(monkeypatch, index, DUE, rate=100)
    line = _said(r, c)[0][1]
    assert "ECG today: atrial fibrillation, no acute ST changes. Electrolytes requested." in line


@pytest.mark.parametrize(
    ("medicine", "slow_days", "rise"),
    [
        (("bisoprolol", "2.5 mg"), 20, 15),  # stopped
        (("bisoprolol", "10 mg"), 12, 7.5),  # reduced
        (None, 20, 15),  # the course's own, stopped
    ],
)
def test_the_pulse_rises_by_what_the_medicine_took_off(
    monkeypatch: pytest.MonkeyPatch, medicine: Any, slow_days: int, rise: float
) -> None:
    """Also below `usual_rate`, where a slow pulse is."""
    index, usual = plain_patient(), fibrillation.pulse
    if medicine:
        _with(monkeypatch, _beta_blocker(*medicine), failing=False)
    _pulses(monkeypatch, lambda r, n: 46 if n < slow_days else 66)
    r, _, c = forced(monkeypatch, index, DUE, rate=45 if medicine else 100)
    (change,) = [a for a in c.answers if a.stopped or a.reduced]
    assert r.irregular_from is not None
    # 30 days on, when the medicine of the course would have lowered the pulse too.
    later = change.day + timedelta(days=30)
    with_it = 100 - 15 if not medicine else 60
    assert usual(r, later, 72)[0] - with_it == pytest.approx(rise, abs=0.6)
    assert usual(r, change.day, 72)[0] == with_it  # not before the day after


def test_the_pulse_rises_after_the_beta_blocker_of_a_heart_failure_stay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The rate on leaving has it in it."""
    index = plain_patient()
    _pulses(monkeypatch, lambda r, n: 36 if n < 12 else 66)
    _, _, c = found_at(
        monkeypatch, "other admission", index=index, admission="heart_failure",
        stay_starts="beta_blocker", rate=105, rate_out=60, visit=0.0,
    )  # fmt: skip
    assert c.answers[0].stopped and c.answers[0].rise == 15


def test_of_two_medicines_the_one_started_for_it_goes_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """In heart failure the course adds digoxin to the beta blocker. Without it half of the fall is
    left, and a lower dose of the other gives back half of that."""
    index = plain_patient()
    _with(monkeypatch, _beta_blocker("bisoprolol", "5 mg"), failing=True)
    _pulses(monkeypatch, lambda r, n: 46 if n < 30 else 66)
    r, _, c = forced(monkeypatch, index, DUE, rate=100)
    change, second = [a for a in c.answers if a.stopped or a.reduced]
    assert change.stopped == ("digoxin",) and change.rise == 7.5
    assert "stop digoxin." in change.line and "cardiologist" not in change.line
    assert _for_the_rate(r, change.day) == ["bisoprolol 5 mg daily"]
    assert second.reduced is not None and second.rise == 3.75


def test_below_40_the_gp_calls_the_cardiologist_too(monkeypatch: pytest.MonkeyPatch) -> None:
    index = plain_patient()
    _with(monkeypatch, _beta_blocker("bisoprolol", "5 mg"), failing=True)
    _pulses(monkeypatch, lambda r, n: 37 if n < 12 else 66)
    r, _, c = forced(monkeypatch, index, DUE, rate=70)
    assert (
        "on bisoprolol. Discussed with the cardiologist by phone today: stop bisoprolol today."
        in _said(r, c)[0][1]
    )


def test_a_stopped_medicine_is_not_started_again(monkeypatch: pytest.MonkeyPatch) -> None:
    """The record would start one for high blood pressure later: not after "?AV block"."""
    index = plain_patient()
    later = at_strength(_entry("atenolol", "beta_blocker", DUE + timedelta(days=60), None), "50 mg")
    _with(monkeypatch, later, failing=False)
    _pulses(monkeypatch, lambda r, n: 37 if n < 12 else 66)
    r, _, c = forced(monkeypatch, index, DUE, rate=100)
    assert c.answers[0].stopped
    assert not [m for m in r.medications if m.drug_class in FOR_THE_RATE and m.started > DUE]


def test_a_reduced_medicine_goes_on_until_the_record_changes_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Nobody has two beta blockers (ruled 2026-12-30)."""
    index, changed = plain_patient(), DUE + timedelta(days=90)
    _with(monkeypatch, _beta_blocker("bisoprolol", "10 mg"), failing=False)
    _with(
        monkeypatch,
        at_strength(_entry("carvedilol", "beta_blocker", changed, None), "6.25 mg"),
        failing=False,
    )
    _pulses(monkeypatch, lambda r, n: 46 if n < 12 else 66)
    r, _, _ = forced(monkeypatch, index, DUE, rate=45)
    (lower,) = [m for m in r.medications if m.strength == "5 mg" and m.drug == "bisoprolol"]
    assert lower.stopped == changed and lower.reason_stopped == "changed to carvedilol"


def test_the_tests_are_read_at_the_visit_after_them(monkeypatch: pytest.MonkeyPatch) -> None:
    """After the laboratory's report, with what is outside its interval; and nothing is planned for
    after the end of the record."""
    _pulses(monkeypatch, lambda r, n: 37 if 12 < n < 40 else 66)
    read = named = 0
    for n, index in enumerate(everyone()[2][:60]):
        with pytest.MonkeyPatch.context() as patch:
            r, _, c = forced(patch, index, before_end(12 + n * 9), rate=100)
        assert all(v.day < SPEC.as_of for v in c.visits), r.person.id
        for a, b in pairwise(c.answers):  # a visit to come serves for the pulses before it
            if a.again and b.day < a.again and b.looks_again:
                assert b.again is not None, b
        for a in c.answers:
            if not (a.tests and "EUC" in a.panels and a.again):
                continue
            note = _on(r, c, a.again)
            (e,) = [e for e in r.episodes if e.collected.date() == a.tests]
            assert SLOW in e.reasons and e.issued.date() < a.again
            assert "potassium" in note.facts["results"] and _day(a.tests) in note.text
            read += 1
            for x in (x for p in e.panels if p.code in a.panels for x in p.results):
                if x.analyte in ("sodium", "potassium") and x.flag != "N":
                    named += 1
                    assert f"{x.analyte} {x.value:g}" in "".join(note.facts["plan"]), note.text
    assert read > 10 and named > 0


def test_a_pulse_check_without_results_is_a_consultation(monkeypatch: pytest.MonkeyPatch) -> None:
    index = plain_patient()
    for slow, last, reason in ((47, 9, "consultation"), (37, 40, "results review")):
        _pulses(monkeypatch, lambda r, n, x=slow, last=last: x if last - 28 < n < last else 66)
        r, _, c = forced(monkeypatch, index, DUE, rate=100)
        (check,) = [d for d in _gp_notes(r, c) if d.title.endswith("pulse check")]
        assert [e.reason for e in r.encounters if e.document_id == check.id] == [reason]
        assert check.written.date() > DUE + AFTER
