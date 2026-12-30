"""The anticoagulant of atrial fibrillation that the GP finds, once the kidneys no longer allow it
(cohort/fibrillation_course.py, issue 20): chosen by the kidney function of its day, and changed at
the first result below its limit (ruled 2026-12-30)."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta

import pytest

from synthetichealthdata.cohort.fibrillation import Course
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
