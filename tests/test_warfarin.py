"""The first weeks on warfarin (monitoring.py, physiology.py, issue 20). Ruled 2027-01-01: the INR
climbs from the patient's own to the range, tested as CARPA's protocol has it."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from itertools import pairwise
from statistics import mean

import pytest

from synthetichealthdata.cohort.medicines import _entry
from synthetichealthdata.cohort.model import MedicationEntry, PatientRecord
from synthetichealthdata.cohort.monitoring import _collection_times
from synthetichealthdata.cohort.physiology import Baseline, measure, warfarin_since
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.workdays import working_day
from tests.fibrillation_cohort import SPEC, START, anticoagulant_of, before_end, forced, panel_of

BEGUN = date(2025, 3, 3)  # a Monday


def _warfarin(started: date, stopped: date | None = None) -> MedicationEntry:
    return replace(_entry("warfarin", "anticoagulant", started, None), stopped=stopped)


def _taking(*medicines: MedicationEntry) -> tuple[PatientRecord, Baseline]:
    r, b = draw_patient(SPEC, 1)
    return replace(r, medications=medicines, admissions=()), b


def _inr_days(r: PatientRecord) -> list[date]:
    times = _collection_times(random.Random(1), r, START, SPEC.as_of)
    return [day for day, panels, _, _ in times if "INR" in panels]


def _mean_inr(r: PatientRecord, b: Baseline, day: date) -> float:
    effects = parameters()["effects"]
    draws = (measure(r, b, START, day, ("inr",), effects, random.Random(n)) for n in range(300))
    return mean(x.value for (x,) in draws)


def test_the_inr_is_tested_daily_then_twice_weekly_then_weekly_then_monthly() -> None:
    days = _inr_days(_taking(_warfarin(BEGUN))[0])
    due = [BEGUN + timedelta(days=n) for n in (1, 2, 3, 4, 5, 8, 11, 15, 18, 25, 32, 39, 46)]
    first = sorted({working_day(day) for day in due})
    assert days[: len(first)] == first
    gaps = [(b - a).days for a, b in pairwise(days[len(first) - 1 :])]
    assert gaps and all(17 <= gap <= 41 for gap in gaps)


def test_the_first_weeks_end_where_warfarin_does() -> None:
    days = _inr_days(_taking(_warfarin(BEGUN, BEGUN + timedelta(days=9)))[0])
    assert days and max(days) < BEGUN + timedelta(days=9)


def test_warfarin_taken_before_the_history_is_tested_monthly_from_the_start() -> None:
    days = _inr_days(_taking(_warfarin(START - timedelta(days=400)))[0])
    assert all((b - a).days >= 17 for a, b in pairwise(days))


def test_the_inr_climbs_from_the_patients_own_to_the_range() -> None:
    r, b = _taking(_warfarin(BEGUN))
    means = [_mean_inr(r, b, BEGUN + timedelta(days=n)) for n in (0, 5, 11, 14, 60)]
    assert means[0] == pytest.approx(b.inr, abs=0.1)
    assert means[0] < means[1] < 2.0 <= means[2] <= means[3]
    assert means[3] == pytest.approx(2.5, abs=0.1) and means[4] == pytest.approx(2.5, abs=0.1)


def test_another_strength_is_no_new_start() -> None:
    changed = BEGUN + timedelta(days=100)
    r, b = _taking(_warfarin(BEGUN, changed), _warfarin(changed))
    assert warfarin_since(r, changed) == BEGUN
    assert _mean_inr(r, b, changed) == pytest.approx(2.5, abs=0.1)
    after = [day for day in _inr_days(r) if changed < day <= changed + timedelta(days=14)]
    assert len(after) <= 1


def test_warfarin_taken_again_after_a_gap_is_a_new_start() -> None:
    again = BEGUN + timedelta(days=100)
    r, _ = _taking(_warfarin(BEGUN, again - timedelta(days=30)), _warfarin(again))
    assert warfarin_since(r, again) == again
    assert warfarin_since(r, again - timedelta(days=5)) is None


def test_a_new_atrial_fibrillation_shows_the_climb(monkeypatch: pytest.MonkeyPatch) -> None:
    r, _, c = forced(monkeypatch, 2420, before_end(900), start=0.0)
    since = anticoagulant_of(c).started
    early = [
        panel_of(e, "INR")["inr"].value
        for e in r.episodes
        if panel_of(e, "INR") and (e.collected.date() - since).days <= 4
    ]
    assert len(early) >= 2 and max(early) < 2.0
