"""Stage 5 kidney disease is on the record of every patient who is at it, on dialysis or not.

The maintainer, 2026-12-01 (issue 41): a patient at stage 5 who is not on dialysis has
end-stage renal failure on record. Before, only a patient on dialysis had, so a patient
whose eGFR had been below 15 for years was recorded as having chronic kidney disease and
no more.
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.physiology import Baseline, draw_baseline, kidney_failure_from
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

SPEC = CohortSpec(seed=1, patients=2000, child_share=0.0)
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
LAG = timedelta(days=parameters()["conditions"]["esrf"]["recorded_after_days"])


@pytest.fixture(scope="module")
def drawn() -> list[tuple[PatientRecord, Baseline]]:
    return [draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1)]


def _baseline(egfr: float, decline: float) -> Baseline:
    """Anyone's usual values, with this eGFR and this fall of it a year."""
    drawn = draw_baseline(random.Random(1), "female", 60, None, False)
    return replace(drawn, egfr=egfr, egfr_decline=decline)


def test_the_day_of_kidney_failure_follows_the_decline_of_the_egfr() -> None:
    start = date(2024, 1, 1)
    # 21 falling by 3 a year is below 15 after two years.
    assert kidney_failure_from(_baseline(21.0, 3.0), start) == date(2026, 1, 1)
    # Already below 15: from the first day.
    assert kidney_failure_from(_baseline(9.0, 2.0), start) == start
    # An eGFR that does not fall never gets there, nor one that would take centuries.
    assert kidney_failure_from(_baseline(21.0, 0.0), start) is None
    assert kidney_failure_from(_baseline(90.0, 1e-9), start) is None


def test_stage_5_at_entry_is_on_record_with_or_without_dialysis(drawn) -> None:  # type: ignore[no-untyped-def]
    without_dialysis = 0
    for r, _ in drawn:
        if r.ckd_stage != "G5":
            continue
        onset = {c.concept: c.onset for c in r.conditions}
        assert "esrf" in onset, r.person.id
        assert onset["ckd"] <= onset["esrf"] < START, r.person.id
        without_dialysis += "haemodialysis" not in onset
    assert without_dialysis


def test_stage_5_reached_during_the_history_is_recorded_three_months_on(drawn) -> None:  # type: ignore[no-untyped-def]
    reached = 0
    for r, b in drawn:
        onset = {c.concept: c.onset for c in r.conditions}
        if "ckd" not in onset or r.ckd_stage == "G5":
            # Without kidney disease there is no kidney failure; at entry is the test above.
            assert ("esrf" in onset) == (r.ckd_stage == "G5"), r.person.id
            continue
        end = r.person.death_date or SPEC.as_of
        failing = kidney_failure_from(b, START)
        due = failing is not None and failing + LAG < end
        assert ("esrf" in onset) == due, r.person.id
        if due:
            assert failing is not None
            reached += 1
            assert onset["esrf"] == failing + LAG >= START, r.person.id
            assert "haemodialysis" not in onset
    assert reached
