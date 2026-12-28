"""Stage 5 kidney disease on the record: at entry, and where the results come to show it."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime, timedelta

from synthetichealthdata.cohort.kidney_failure import (
    confirmed_on,
    egfr_results,
    lasted,
    recorded,
)
from synthetichealthdata.cohort.model import (
    Admission,
    ConditionEntry,
    Episode,
    Panel,
    PatientRecord,
    Result,
)
from synthetichealthdata.cohort.prevalence import dialysis_share, draw_conditions
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

START = date(2024, 1, 1)
ESRF = parameters()["conditions"]["esrf"]
CKD_ENTITY = parameters()["conditions"]["ckd"]["icd11_entity"]


def _at(day: int, hour: int = 9) -> datetime:
    return datetime(START.year, START.month, START.day, hour) + timedelta(days=day)


def _days(*results: tuple[int, float]) -> list[tuple[datetime, float]]:
    return [(_at(day), egfr) for day, egfr in results]


def test_stage_5_is_confirmed_by_a_second_low_result_three_months_on() -> None:
    assert confirmed_on(_days((0, 20), (10, 14), (60, 13), (105, 12)), 15, 90) == _at(105)
    # Exactly 90 days is three months; 89 is not. The days are counted, not the hours.
    assert confirmed_on([(_at(0, 14), 14), (_at(90, 8), 14)], 15, 90) == _at(90, 8)
    assert confirmed_on(_days((0, 14), (89, 14)), 15, 90) is None
    # In whatever order the results are given.
    assert confirmed_on(_days((105, 12), (0, 20), (60, 13), (10, 14)), 15, 90) == _at(105)


def test_a_result_before_a_given_day_counts_but_does_not_confirm() -> None:
    start = datetime(2025, 1, 6, 9)
    abnormal = [(start + timedelta(days=n), True) for n in (0, 100, 200)]
    assert lasted(abnormal, 90) == abnormal[1][0]
    # The second is before the day: the third confirms, counted from the first.
    assert lasted(abnormal, 90, not_before=date(2025, 6, 1)) == abnormal[2][0]
    assert lasted(abnormal[:2], 90, not_before=date(2025, 6, 1)) is None


def test_a_result_of_15_or_more_starts_the_three_months_again() -> None:
    results = _days((0, 14), (60, 15), (100, 14), (150, 13))
    assert confirmed_on(results, 15, 90) is None
    assert confirmed_on([*results, *_days((190, 13))], 15, 90) == _at(190)
    assert confirmed_on(_days((0, 12)), 15, 90) is None
    assert confirmed_on([], 15, 90) is None
    # Two results of one day are taken in the order collected: the count starts with the
    # second of them, which is below 15, and is not started again by the first.
    assert confirmed_on([(_at(0, 14), 14), (_at(0, 8), 16), (_at(90), 14)], 15, 90) == _at(90)


def _collection(n: int, day: date, egfr: float, issued_after_hours: int = 0) -> Episode:
    at = datetime(day.year, day.month, day.day, 9)
    issued = at + timedelta(hours=issued_after_hours)
    result = Result("egfr", egfr, "mL/min/{1.73_m2}", 60, None, "L")
    panels = (Panel("EUC", "Electrolytes", "CH", (result,)),)
    return Episode(f"E{n}", at, issued, panels, ("review",))


def _patient_with_ckd() -> PatientRecord:
    """A drawn patient with CKD and no stage 5 on record, to give other results to."""
    spec = CohortSpec(seed=3, patients=400, child_share=0.0)
    for i in range(1, spec.patients + 1):
        record, _ = draw_patient(spec, i)
        if record.has("ckd") and not record.has("esrf"):
            return record
    raise AssertionError("no such patient")


END = START + timedelta(days=400)
"""The end of the history in the tests below."""


def _with_ckd_coded(record: PatientRecord, entity: str | None) -> PatientRecord:
    """The record with its CKD row coded `entity` (None: typed without a code), and without
    its admissions, so that every result given to it counts."""
    rows = tuple(
        replace(c, icd11_entity=entity) if c.concept == "ckd" else c for c in record.conditions
    )
    return replace(record, conditions=rows, admissions=())


def _stage_5(record: PatientRecord) -> ConditionEntry | None:
    return next((c for c in record.conditions if c.concept == "esrf"), None)


def test_the_record_follows_the_results_and_is_coded_as_the_ckd_row_is() -> None:
    record = _with_ckd_coded(_patient_with_ckd(), CKD_ENTITY)
    low = tuple(_collection(n, START + timedelta(days=50 * n), 12.0) for n in range(4))
    followed = recorded(replace(record, episodes=low), ESRF, END)
    entry = _stage_5(followed)
    assert entry is not None
    assert entry.label == ESRF["label"]
    assert list(followed.conditions) == sorted(
        followed.conditions, key=lambda c: (c.onset, c.concept)
    )
    # A CKD row with a code is followed by a stage 5 row with its code, and one typed
    # without a code by one typed without.
    assert entry.icd11_entity == ESRF["icd11_entity"]
    typed = recorded(replace(_with_ckd_coded(record, None), episodes=low), ESRF, END)
    assert _stage_5(typed) == replace(entry, icd11_entity=None)
    # Recorded once: a record that has it is left as it is.
    assert recorded(followed, ESRF, END) == followed
    held = ConditionEntry("esrf", ESRF["label"], ESRF["icd11_entity"], date(2020, 1, 1))
    before = replace(record, episodes=low, conditions=(*record.conditions, held))
    assert recorded(before, ESRF, END) == before
    # Results that do not show it leave the record alone.
    assert recorded(replace(record, episodes=low[:2]), ESRF, END) == replace(
        record, episodes=low[:2]
    )


def test_stage_5_goes_on_record_the_working_day_after_the_result_is_issued() -> None:
    """The GP cannot record it before reading the result that confirms it: that result is
    still the result of a patient without stage 5 on record."""
    record = _with_ckd_coded(_patient_with_ckd(), None)
    first = _collection(0, START, 12.0)
    # START + 95 days is Friday 5 April 2024. Issued that afternoon: recorded on Saturday.
    confirming = START + timedelta(days=95)
    assert confirming.weekday() == 4
    friday = replace(record, episodes=(first, _collection(1, confirming, 12.0, 5)))
    entry = _stage_5(recorded(friday, ESRF, END))
    assert entry is not None and entry.onset == confirming + timedelta(days=1)
    # Issued the next day, a Saturday: Sunday is not a working day, so on Monday.
    saturday = replace(record, episodes=(first, _collection(1, confirming, 12.0, 26)))
    entry = _stage_5(recorded(saturday, ESRF, END))
    assert entry is not None and entry.onset == confirming + timedelta(days=3)
    # Nothing is recorded on or after the day the history ends.
    assert _stage_5(recorded(friday, ESRF, confirming + timedelta(days=2))) is not None
    assert recorded(friday, ESRF, confirming + timedelta(days=1)) == friday


def test_results_of_an_acute_admission_and_its_recovery_do_not_count() -> None:
    """`rendering.unsettled`: an eGFR of an acute kidney injury or the weeks after it is not
    the patient's usual kidney function, so it neither counts towards the three months nor
    starts them again."""
    record = _with_ckd_coded(_patient_with_ckd(), None)
    stay = Admission(
        "acute_kidney_injury",
        START + timedelta(days=95),
        START + timedelta(days=100),
        creatinine_factors=(2.5, 1.4),
    )
    low = [_collection(n, START + timedelta(days=day), 12.0) for n, day in enumerate((0, 50, 105))]
    injured = replace(record, episodes=tuple(low), admissions=(stay,))
    # The third result is five days after discharge: without the admission it would confirm.
    assert _stage_5(recorded(replace(injured, admissions=()), ESRF, END)) is not None
    assert recorded(injured, ESRF, END) == injured
    # A result of 20 during the recovery does not start the count again either.
    low[2] = _collection(2, START + timedelta(days=105), 20.0)
    low.append(_collection(3, START + timedelta(days=200), 12.0))
    entry = _stage_5(recorded(replace(injured, episodes=tuple(low)), ESRF, END))
    assert entry is not None and entry.onset == START + timedelta(days=201)


def test_a_patient_with_no_ckd_on_record_gets_a_coded_row() -> None:
    record = _with_ckd_coded(_patient_with_ckd(), None)
    bare = replace(record, conditions=tuple(c for c in record.conditions if c.concept != "ckd"))
    low = tuple(_collection(n, START + timedelta(days=50 * n), 12.0) for n in range(4))
    entry = _stage_5(recorded(replace(bare, episodes=low), ESRF, END))
    assert entry is not None and entry.icd11_entity == ESRF["icd11_entity"]


def test_every_patient_at_g5_has_stage_5_on_record_and_the_old_are_seldom_on_dialysis() -> None:
    rng = random.Random(7)
    share = {}
    for age in (60, 80):
        g5 = dialysis = 0
        for _ in range(120_000):
            has, stage = draw_conditions(rng, age, "male")
            assert bool(has.get("esrf")) == (stage == "G5")
            assert not has.get("haemodialysis") or has.get("esrf")
            g5 += stage == "G5"
            dialysis += bool(has.get("haemodialysis"))
        assert g5 > 50
        share[age] = dialysis / g5
    assert 0.72 < share[60] < 0.97  # 0.85 at 55 to 64
    assert 0.10 < share[80] < 0.26  # 0.18 at 75 and over


def test_the_share_on_dialysis_is_the_treated_share_of_new_kidney_failure_at_that_age() -> None:
    """AIHW's rates per 100,000 in 2021, with and without dialysis or a transplant."""
    cfg = parameters()["conditions"]["haemodialysis"]
    rates = {18: (5.6, 0.4), 55: (22.6, 4.0), 65: (36.7, 13.1), 75: (32.7, 145.3)}
    assert cfg["from_age"] == list(rates)
    for age, (treated, untreated) in rates.items():
        assert dialysis_share(age, cfg) == round(treated / (treated + untreated), 2)
    assert dialysis_share(54, cfg) == dialysis_share(18, cfg) > dialysis_share(55, cfg)
    assert dialysis_share(74, cfg) == dialysis_share(65, cfg) > dialysis_share(75, cfg)
    assert dialysis_share(101, cfg) == dialysis_share(75, cfg)


def test_in_a_cohort_the_record_has_stage_5_wherever_the_results_confirm_it() -> None:
    spec = CohortSpec(seed=3, patients=1500, child_share=0.0)
    followed = before = after = 0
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
        if record.ckd_stage == "G5" or "esrf" not in onsets:
            # Confirmed with no row: only where the GP's next working day is after the end.
            assert (
                confirmed is None
                or record.ckd_stage == "G5"
                or (
                    confirmed.date() >= (record.person.death_date or spec.as_of) - timedelta(days=7)
                )
            )
            continue
        followed += 1
        # On record after the result that confirms it, and within a week of it (the result is
        # issued up to two days on, and Christmas, Boxing Day and a Sunday can follow).
        assert confirmed is not None
        assert 0 < (onsets["esrf"] - confirmed.date()).days <= 7
        # A note or a discharge summary lists it from that day, and not before.
        for d in record.documents:
            if "problems" in d.facts:
                listed = any("End-stage kidney disease" in p for p in d.facts["problems"])
                assert listed == (d.written.date() >= onsets["esrf"]), (i, d.kind, d.written)
                before += not listed
                after += listed
    assert followed > 0  # some patients reach stage 5 during the history
    assert before > 0 and after > 0


def test_vasculitis_named_as_the_cause_of_old_kidney_disease_does_not_hide_stage_5() -> None:
    """Only the admission with vasculitis marks the acute illness whose low results are passed
    over. The condition alone may be the named cause of kidney disease of years ago
    (`kidney_cause`), and that patient's kidneys may fail."""
    record = _with_ckd_coded(_patient_with_ckd(), CKD_ENTITY)
    low = tuple(_collection(n, START + timedelta(days=50 * n), 12.0) for n in range(4))
    cause = ConditionEntry("anca_vasculitis", "ANCA-associated vasculitis", None, date(2015, 3, 2))
    named = replace(record, episodes=low, conditions=(cause, *record.conditions))
    assert _stage_5(recorded(named, ESRF, END)) is not None
    stay = Admission("anca_vasculitis", START + timedelta(days=200), START + timedelta(days=210))
    found = replace(named, admissions=(stay,))
    assert recorded(found, ESRF, END) == found
