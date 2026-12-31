"""The anticoagulant of atrial fibrillation that the GP finds, once the kidneys no longer allow it
(cohort/fibrillation_course.py, issue 20): chosen by the kidney function of its day, and changed at
the first result below its limit (ruled 2026-12-30)."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from typing import Any

import pytest

from synthetichealthdata.cohort import fibrillation_course
from synthetichealthdata.cohort.fibrillation import Course, label_dose
from synthetichealthdata.cohort.fibrillation_course import barred
from synthetichealthdata.cohort.medicines import min_egfr
from synthetichealthdata.cohort.model import Admission, PatientRecord
from tests.fibrillation_cohort import before_end, collection_on, end_of, forced, panel_of

ABOVE_ALL, LAST = 0.0, 0.999  # draws for the drug: apixaban, and dabigatran where it is allowed


def _changed(
    monkeypatch: pytest.MonkeyPatch, index: int, drug: float
) -> tuple[PatientRecord, Course]:
    r, _, c = forced(monkeypatch, index, before_end(1000), start=0.0, drug=drug)
    return r, c


@pytest.mark.parametrize(
    ("index", "draw", "drugs"),
    [
        (4265, ABOVE_ALL, ["apixaban", "warfarin"]),
        (1021, LAST, ["dabigatran", "apixaban"]),
        (3278, LAST, ["dabigatran", "apixaban", "warfarin"]),
        (5791, ABOVE_ALL, ["apixaban", "warfarin"]),  # with a stay in hospital
    ],
)
def test_the_anticoagulant_changes_when_the_kidneys_no_longer_allow_it(
    monkeypatch: pytest.MonkeyPatch, index: int, draw: float, drugs: list[str]
) -> None:
    r, c = _changed(monkeypatch, index, draw)
    taken = [m for m in r.medications if m.drug_class == "anticoagulant"]
    assert [m.drug for m in taken] == drugs
    visits = [v for v in c.visits if v.kind == "kidneys"]
    assert len(visits) == len(drugs) - 1
    for old, new, visit in zip(taken, taken[1:], visits, strict=False):
        assert old.stopped == new.started == visit.day
        assert old.reason_stopped == f"changed to {new.drug}"
        (collected,) = visit.tests
        limit = min_egfr(old.drug, "anticoagulant")
        low = panel_of(collection_on(r, collected), "EUC")["egfr"].value
        assert min_egfr(new.drug, "anticoagulant") <= low < limit
        if new.drug != "warfarin":
            creatinine = panel_of(collection_on(r, collected), "EUC")["creatinine"].value
            age = r.person.age_on(visit.day)
            assert new.strength == label_dose(new.drug, age, creatinine, low)
        # At the first such result, and the GP had it by then.
        assert collection_on(r, collected).issued.date() < visit.day <= collected + timedelta(14)
        between = [e for e in r.episodes if old.started < e.collected.date() < collected]
        assert all(x.value >= limit for e in between for k, x in panel_of(e, "EUC").items()
                   if k == "egfr")  # fmt: skip
        (note,) = [d for d in r.documents if d.title.endswith("kidney function")
                   and d.written.date() == visit.day]  # fmt: skip
        assert f"(eGFR {low:.0f}) on {collected:%d/%m/%Y}" in note.text
        assert f"{old.drug} is not taken below an eGFR of {limit:g}. Stopped; start " in note.text
        assert f"start {new.line}." in note.text
    own = [d for d in r.documents if "-NOTE-AF" in d.id]
    assert [d.id[-4:] for d in own] == [f"-AF{n}" for n in range(1, len(own) + 1)]
    if drugs[-1] == "warfarin":
        after = [e for e in r.episodes if e.collected.date() > taken[-1].started]
        assert any(panel_of(e, "INR") for e in after)
    assert taken[-1].stopped is None and taken[-1].started < end_of(r)


def test_the_result_of_a_kidney_that_recovers_from_an_injury_changes_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The guideline of the ruling: unreliable "while creatinine is changing rapidly"."""
    r, c = _changed(monkeypatch, 4265, ABOVE_ALL)
    first = next(m for m in c.started if m.drug_class == "anticoagulant")
    course = replace(c, started=(replace(first, stopped=None, reason_stopped=None),))
    (visit,) = [v for v in c.visits if v.kind == "kidneys"]
    before = replace(r, medications=course.started)
    due = barred(before, course, r.episodes)
    assert due is not None and due[0].collected.date() == visit.tests[0]
    home = visit.tests[0] - timedelta(days=3)
    stay = Admission(
        "acute_kidney_injury", home - timedelta(days=4), home, creatinine_factors=(2.5, 1.3)
    )
    later = barred(replace(before, admissions=(stay,)), course, r.episodes)
    assert later is None or later[0].collected.date() > visit.tests[0]


def test_one_whose_medicine_the_record_stopped_already_is_not_changed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    r, c = _changed(monkeypatch, 4265, ABOVE_ALL)
    first = next(m for m in c.started if m.drug_class == "anticoagulant")
    gone = replace(first, stopped=first.started + timedelta(days=1), reason_stopped="ceased")
    course = replace(c, started=(replace(first, stopped=None, reason_stopped=None),))
    assert barred(replace(r, medications=(gone,)), course, r.episodes) is None


def test_nothing_is_changed_on_the_day_the_history_ends(monkeypatch: pytest.MonkeyPatch) -> None:
    _, c = _changed(monkeypatch, 4265, ABOVE_ALL)
    (visit,) = [v for v in c.visits if v.kind == "kidneys"]
    whole = fibrillation_course.played

    def shorter(*args: Any) -> Any:
        return whole(*args[:5], visit.day, args[6])  # `end`

    monkeypatch.setattr(fibrillation_course, "played", shorter)
    _, cut = _changed(monkeypatch, 4265, ABOVE_ALL)
    assert [v for v in c.visits if v is not visit] == list(cut.visits)
    (only,) = [m for m in cut.started if m.drug_class == "anticoagulant"]
    assert (only.drug, only.stopped) == ("apixaban", None)


def test_a_result_that_came_after_the_decision_counts_whenever_it_was_collected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Collected the day before the start and reported on its day: the deciding visit has not read
    it, so the first result below the limit is this one."""
    r, c = _changed(monkeypatch, 4265, ABOVE_ALL)
    first = next(m for m in c.started if m.drug_class == "anticoagulant")
    course = replace(c, started=(replace(first, stopped=None, reason_stopped=None),))
    (visit,) = [v for v in c.visits if v.kind == "kidneys"]
    low = collection_on(r, visit.tests[0])
    before = replace(r, medications=course.started)
    for reported, acted_on in ((0, True), (-1, False)):  # the day before: the visit read it
        early = replace(
            low,
            collected=low.collected.replace(
                year=first.started.year, month=first.started.month, day=first.started.day
            )
            - timedelta(days=1),
            issued=low.issued.replace(
                year=first.started.year, month=first.started.month, day=first.started.day
            )
            + timedelta(days=reported),
        )
        due = barred(before, course, (early,))
        assert (due is not None) == acted_on
        assert due is None or due[1] > first.started


def test_the_yearly_review_stays_beside_the_note_about_the_kidneys(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """That note rests on a routine collection, the last one here, and states its kidney function
    alone: the other results and the lists are in the yearly review."""
    r, _, c = forced(monkeypatch, 681, before_end(1000), start=0.0, drug=ABOVE_ALL)
    (visit,) = [v for v in c.visits if v.kind == "kidneys"]
    routine = [e.collected.date() for e in r.episodes if "routine monitoring" in e.reasons]
    assert visit.tests == (routine[-1],)
    ids = [d.id.split("-NOTE-")[1] for d in r.documents if d.kind == "progress_note"]
    assert "1" in ids and "AF4" in ids
