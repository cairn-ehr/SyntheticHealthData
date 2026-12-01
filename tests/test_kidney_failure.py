"""Stage 5 kidney disease on the record: at entry, and where the results come to show it."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime, timedelta

from synthetichealthdata.cohort.kidney_failure import confirmed_on, egfr_results, recorded
from synthetichealthdata.cohort.model import ConditionEntry, Episode, Panel, PatientRecord, Result
from synthetichealthdata.cohort.prevalence import draw_conditions
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

START = date(2024, 1, 1)
ESRF = parameters()["conditions"]["esrf"]


def _days(*results: tuple[int, float]) -> list[tuple[date, float]]:
    return [(START + timedelta(days=day), egfr) for day, egfr in results]


def test_stage_5_is_confirmed_by_a_second_low_result_three_months_on() -> None:
    assert confirmed_on(_days((0, 20), (10, 14), (60, 13), (105, 12)), 15, 90) == START + timedelta(
        days=105
    )
    # Exactly 90 days is three months; 89 is not.
    assert confirmed_on(_days((0, 14), (90, 14)), 15, 90) == START + timedelta(days=90)
    assert confirmed_on(_days((0, 14), (89, 14)), 15, 90) is None


def test_a_result_of_15_or_more_starts_the_three_months_again() -> None:
    results = _days((0, 14), (60, 15), (100, 14), (150, 13))
    assert confirmed_on(results, 15, 90) is None
    assert confirmed_on([*results, *_days((190, 13))], 15, 90) == START + timedelta(days=190)
    assert confirmed_on(_days((0, 12)), 15, 90) is None
    assert confirmed_on([], 15, 90) is None


def _collection(n: int, day: date, egfr: float) -> Episode:
    at = datetime(day.year, day.month, day.day, 9)
    result = Result("egfr", egfr, "mL/min/{1.73_m2}", 60, None, "L")
    return Episode(f"E{n}", at, at, (Panel("EUC", "Electrolytes", "CH", (result,)),), ("review",))


def _patient_with_ckd() -> PatientRecord:
    """A drawn patient with CKD and no stage 5 on record, to give other results to."""
    spec = CohortSpec(seed=3, patients=400, child_share=0.0)
    for i in range(1, spec.patients + 1):
        record, _ = draw_patient(spec, i)
        if record.has("ckd") and not record.has("esrf"):
            return record
    raise AssertionError("no such patient")


def test_the_record_follows_the_results_and_is_coded_as_the_ckd_row_is() -> None:
    record = _patient_with_ckd()
    low = tuple(_collection(n, START + timedelta(days=50 * n), 12.0) for n in range(4))
    followed = recorded(replace(record, episodes=low), ESRF)
    entry = next(c for c in followed.conditions if c.concept == "esrf")
    assert entry.onset == START + timedelta(days=100)
    assert entry.label == ESRF["label"]
    assert list(followed.conditions) == sorted(
        followed.conditions, key=lambda c: (c.onset, c.concept)
    )
    ckd = next(c for c in record.conditions if c.concept == "ckd")
    assert entry.icd11_entity == (ESRF["icd11_entity"] if ckd.icd11_entity else None)
    # A CKD row typed without a code is followed by a stage 5 row typed without one.
    uncoded = tuple(
        replace(c, icd11_entity=None) if c.concept == "ckd" else c for c in record.conditions
    )
    typed = recorded(replace(record, episodes=low, conditions=uncoded), ESRF)
    assert next(c for c in typed.conditions if c.concept == "esrf").icd11_entity is None
    # Recorded once: a record that has it is left as it is.
    assert recorded(followed, ESRF) == followed
    held = ConditionEntry("esrf", ESRF["label"], ESRF["icd11_entity"], date(2020, 1, 1))
    before = replace(record, episodes=low, conditions=(*record.conditions, held))
    assert recorded(before, ESRF) == before
    # Results that do not show it leave the record alone.
    assert recorded(record, ESRF) == record


def test_every_patient_at_g5_has_stage_5_on_record_and_half_are_on_dialysis() -> None:
    rng = random.Random(7)
    g5 = dialysis = 0
    for _ in range(60_000):
        has, stage = draw_conditions(rng, 75, "male")
        assert bool(has.get("esrf")) == (stage == "G5")
        assert not has.get("haemodialysis") or has.get("esrf")
        g5 += stage == "G5"
        dialysis += bool(has.get("haemodialysis"))
    assert g5 > 100
    assert 0.4 < dialysis / g5 < 0.6


def test_in_a_cohort_the_record_has_stage_5_wherever_the_results_confirm_it() -> None:
    spec = CohortSpec(seed=3, patients=1500, child_share=0.0)
    followed = 0
    for i in range(1, spec.patients + 1):
        record, _ = draw_patient(spec, i)
        confirmed = confirmed_on(
            egfr_results(record), ESRF["egfr_below"], ESRF["confirmed_after_days"]
        )
        onsets = {c.concept: c.onset for c in record.conditions}
        if record.ckd_stage == "G5":
            assert "esrf" in onsets and onsets["esrf"] >= onsets["ckd"]
        if "haemodialysis" in onsets:
            assert onsets["haemodialysis"] >= onsets["esrf"]
        if confirmed is not None:
            assert "esrf" in onsets and onsets["esrf"] <= confirmed
            followed += record.ckd_stage != "G5"
    assert followed > 0  # some patients reach stage 5 during the history
