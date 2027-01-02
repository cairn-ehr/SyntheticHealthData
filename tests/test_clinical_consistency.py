"""Clinical consistency of the cohort: what a reviewing clinician would call an error.

Each test holds a fault found in the review of 2026-11-28, on a cohort large enough to
contain the rare cases (a patient on dialysis, heart failure with atrial fibrillation).
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort.medicines import _strengths, min_egfr
from synthetichealthdata.cohort.model import WITHHELD, PatientRecord
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.simulate import draw_cohort, draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters
from synthetichealthdata.cohort.workdays import is_working_day, working_day

SPEC = CohortSpec(seed=1, patients=2000, child_share=0.0)
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))


@pytest.fixture(scope="module")
def drawn() -> list[tuple[PatientRecord, Baseline]]:
    return [draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1)]


def _latest(record: PatientRecord, analyte: str) -> float | None:
    values = [
        x.value
        for e in record.episodes
        for p in e.panels
        for x in p.results
        if x.analyte == analyte and not x.comparator
    ]
    return values[-1] if values else None


def test_only_the_conditions_that_may_begin_in_the_history_do(drawn) -> None:  # type: ignore[no-untyped-def]
    """Issue 20: conditions never developed during the history. Those with no tests or
    letters of their own now may; the rest still predate it, but for stage 5 kidney disease,
    which goes on record once the results confirm it (issue 41), and type 2 diabetes and
    chronic kidney disease, which are diagnosed during it in a few (adult_onset.py and
    kidney_onset.py, whose tests say when), as atrial fibrillation is (fibrillation_course.py)."""
    may = set(parameters()["may_begin_in_history"])
    assert "hypertension" in may and not may & {"type_2_diabetes", "ckd", "heart_failure"}
    dialysis = followed = 0
    began: list[bool] = []
    for r, b in drawn:
        onset = {c.concept: c.onset for c in r.conditions}
        end = r.person.death_date or SPEC.as_of
        for concept, day in onset.items():
            assert day < end, r.person.id
            if concept in may:
                began.append(day >= START)
            elif concept == "esrf" and r.ckd_stage != "G5":
                # Not at stage 5 at entry: recorded once the results confirmed it, which is
                # in the history.
                followed += 1
                assert day >= START, (r.person.id, concept)
            elif (
                (concept == "type_2_diabetes" and b.diabetes)
                or (concept == "ckd" and b.kidney)
                or (concept == "atrial_fibrillation" and b.fibrillation)
            ):
                assert day >= START, (r.person.id, concept)
            else:
                assert day < START, (r.person.id, concept)
        if "haemodialysis" in onset:
            dialysis += 1
            assert onset["ckd"] <= onset["esrf"] <= onset["haemodialysis"]
    assert dialysis and followed
    # Onsets spread over up to 25 adult years: about an eighth fall in a three-year history,
    # more among the young, whose adult years are few.
    assert 0.10 < sum(began) / len(began) < 0.25


def test_medicines_reports_and_plans_follow_the_diagnosis(drawn) -> None:  # type: ignore[no-untyped-def]
    from synthetichealthdata.cohort.admissions import _treated_for

    late = 0
    for r, _ in drawn:
        onset = {c.concept: c.onset for c in r.conditions}
        for m in r.medications:
            days = [onset[c] for c in _treated_for().get(m.drug_class, ()) if c in onset]
            if days:
                assert m.started >= min(days), (r.person.id, m.drug)
                late += min(days) >= START
        for d in r.documents:
            day = d.written.date()
            if d.title.startswith("X-ray"):
                assert onset["osteoarthritis"] <= day
            if d.title == "CT lumbar spine":
                assert onset["chronic_back_pain"] <= day
            if d.id.endswith("-NOTE-1"):
                for concept, opening in (("depression", "Depression:"), ("gord", "Reflux:")):
                    known = concept in onset and onset[concept] <= day
                    assert (f" - {opening}" in d.text) == known, r.person.id
                known = "hypertension" in onset and onset["hypertension"] <= day
                assert (" - Hypertension: BP " in d.text) == known
    assert late > 50


def test_nothing_is_dated_before_the_diagnosis_it_is_about(drawn) -> None:  # type: ignore[no-untyped-def]
    about = {"Cardiology": "heart_failure", "Nephrology": "ckd", "Endocrinology": "type_2_diabetes"}
    for r, _ in drawn:
        onset = {c.concept: c.onset for c in r.conditions}
        for e in r.episodes:
            if "diabetes review" in e.reasons:
                assert onset["type_2_diabetes"] <= e.collected.date()
        for d in r.documents:
            if d.specialty in about and d.kind != "discharge_summary":
                # A cardiologist also reports the echocardiogram of new atrial fibrillation.
                rhythm = "Indication: New atrial fibrillation" in d.text
                concept = "atrial_fibrillation" if rhythm else about[d.specialty]
                assert onset[concept] <= d.written.date()


def test_heart_failure_is_treated_with_the_drugs_indicated_for_it(drawn) -> None:  # type: ignore[no-untyped-def]
    indicated = parameters()["prescribing"]["indicated"]["heart_failure"]
    seen = set()
    for r, _ in drawn:
        for m in r.medications:
            if r.has("heart_failure") and m.drug_class in indicated:
                assert m.drug in indicated[m.drug_class], (r.person.id, m.drug)
                seen.add(m.drug_class)
            elif m.drug_class == "beta_blocker":
                seen.add(m.drug)
    assert {"beta_blocker", "mra"} <= seen
    # Without heart failure the whole class is drawn, atenolol included.
    assert {"atenolol", "metoprolol tartrate"} & seen


def test_no_medicine_is_taken_below_its_egfr_limit(drawn) -> None:  # type: ignore[no-untyped-def]
    limited = 0
    despite = parameters()["prescribing"]["below_limit"]
    below: dict[str, list[bool]] = {c: [] for c in despite}
    for r, b in drawn:
        lowest = b.egfr - b.egfr_decline * SPEC.history_years
        taken = [m for m in r.medications if m.stopped is None or m.reason_stopped == WITHHELD]
        for m in taken:
            limit = min_egfr(m.drug, m.drug_class)
            limited += limit > 0
            if m.drug_class in despite and not r.has("haemodialysis"):
                below[m.drug_class].append(lowest < limit)
            else:
                assert lowest >= limit, (r.person.id, m.drug, lowest)
        if r.has("haemodialysis"):
            classes = {m.drug_class for m in taken}
            assert not classes & {"metformin", "sglt2_inhibitor", "mra"}
            assert all(m.drug == "warfarin" for m in taken if m.drug_class == "anticoagulant")
    # A few take an SGLT2 inhibitor below its limit, as is seen in practice: a knob.
    assert set(despite) == {"sglt2_inhibitor"} and 0 < despite["sglt2_inhibitor"] <= 0.3
    assert 0 < sum(below["sglt2_inhibitor"]) < 0.05 * len(below["sglt2_inhibitor"])
    assert limited > 100
    assert (
        min_egfr("apixaban", "anticoagulant") == 25 and min_egfr("warfarin", "anticoagulant") == 0
    )


def test_outpatient_care_keeps_to_working_days(drawn) -> None:  # type: ignore[no-untyped-def]
    assert working_day(date(2025, 12, 25)) == date(2025, 12, 27)  # Christmas, Boxing Day
    assert working_day(date(2026, 1, 25)) == date(2026, 1, 27)  # a Sunday, then Australia Day
    assert working_day(date(2026, 11, 28)) == date(2026, 11, 28)  # Saturdays stay
    for r, _ in drawn:
        for e in r.episodes:
            assert is_working_day(e.collected.date()), e.id
        for d in r.documents:
            if d.kind != "discharge_summary":  # hospitals discharge every day
                assert is_working_day(d.written.date()), d.id


def test_patients_without_ckd_rarely_measure_below_60(drawn) -> None:  # type: ignore[no-untyped-def]
    """CKD prevalence is calibrated to measured eGFR below 60, so the rest must not add to it.
    Kidney disease found by the urine albumin during the history is not the rest: it starts an
    ACE inhibitor or ARB, which lowers the eGFR (kidney_albuminuria.py)."""
    low = [
        (v := _latest(r, "egfr")) is not None and v < 60  # None: every eGFR was ">90"
        for r, b in drawn
        if r.ckd_stage is None
        and r.person.age_on(SPEC.as_of) >= 65
        and r.episodes
        and not (b.kidney is not None and b.kidney.crosses is None and b.kidney.diagnosed)
    ]
    assert len(low) > 500 and sum(low) / len(low) < 0.08


def test_a_care_plan_item_is_claimed_only_with_a_chronic_condition(drawn) -> None:  # type: ignore[no-untyped-def]
    titles = set()
    for r, _ in drawn:
        for d in r.documents:
            if not d.id.endswith("-NOTE-1"):
                continue  # the yearly review; the notes of a new diabetes claim no item
            titles.add(d.title)
            # A condition counts from the day it was diagnosed.
            held = [c for c in r.conditions if c.active_on(d.written.date())]
            assert ("MBS item" in d.text) == bool(held), d.id
            assert (d.title == "Results review") == (not held)
            # Kidney disease counts from its diagnosis too (kidney_onset.py).
            known = any(c.concept == "ckd" for c in held)
            if "no CKD recorded" in d.text:
                assert not known
            if "CKD G" in d.text:
                assert known
    assert titles == {"Chronic condition management review", "Results review"}


def test_the_nephrologist_advises_what_the_kidney_function_allows(drawn) -> None:  # type: ignore[no-untyped-def]
    dialysis = suggested = 0
    for r, _ in drawn:
        for d in r.documents:
            if d.specialty != "Nephrology" or d.kind != "specialist_letter":
                continue
            egfr = float(d.facts["investigations"][0].removeprefix("eGFR "))
            if r.has("haemodialysis"):
                dialysis += 1
                assert "dialysis" in d.facts["impression"]
                assert "SGLT2" not in d.text and "education session" not in d.text
            if "Suggest an SGLT2 inhibitor" in d.text:
                suggested += 1
                assert egfr >= 20
            if "diabetes" in d.facts["impression"]:
                assert r.has("type_2_diabetes")
    assert dialysis and suggested


def test_dose_is_in_the_record_and_follows_pbs_strength_shares() -> None:
    """Issue 20: strength and directions are data, drawn from PBS shares, and the note's
    medicine line is rendered from them."""
    records = draw_cohort(CohortSpec(seed=5, patients=1500, child_share=0.0))
    medicines = [m for r in records for m in r.medications]
    assert all(m.directions for m in medicines)
    no_strength = set(parameters()["dosing"]["no_strength"])
    patches = parameters()["dosing"]["no_strength_forms"]
    for m in medicines:
        # An injected class and a patch have no strength: the PBS item gives a content.
        without = m.drug_class in no_strength or any(x in (m.form or "") for x in patches)
        assert (m.strength is None) == without, m
        assert m.line == " ".join(x for x in (m.drug, m.strength, m.directions) if x)
    lines = {m.line for m in medicines}
    assert "bisoprolol 2.5 mg daily" in lines
    carvedilol = {x for x in lines if x.startswith("carvedilol")}
    assert carvedilol and all(x.endswith(" mg twice daily") for x in carvedilol)
    assert "metformin XR 1 g daily with the evening meal" in lines
    assert "metformin 500 mg twice daily with meals" in lines
    assert "semaglutide subcutaneously once weekly" in lines
    assert "sacubitril + valsartan 49 mg/51 mg twice daily" in lines
    # Apixaban: 72% of 2025-26 prescriptions were 5 mg and 28% 2.5 mg.
    shares = {s["form"]: s["share"] for s in _strengths()["apixaban"]}
    apixaban = [m for m in medicines if m.drug == "apixaban"]
    low = sum(m.strength == "2.5 mg" for m in apixaban) / len(apixaban)
    share = shares["Tablet 2.5 mg"]
    # Within 8 points, or sampling error where few of the cohort take it.
    slack = max(0.08, 3 * (share * (1 - share) / len(apixaban)) ** 0.5)
    assert low == pytest.approx(share, abs=slack)
    # The PBS item is the one for the strength taken.
    for m in apixaban:
        assert m.pbs_code in {s["code"] for s in _strengths()["apixaban"] if s["form"] == m.form}
    # Every review lists the medicines as the record has them.
    for r in records[:200]:
        for d in r.documents:
            if d.id.endswith("-NOTE-1"):
                day = d.written.date()
                assert d.facts["medications"] == [m.line for m in r.taking(day)]


def test_ward_pneumonia_is_not_scored_severe(drawn) -> None:  # type: ignore[no-untyped-def]
    scores = {
        d.facts["hospital_results"]["curb65"]
        for r, _ in drawn
        for d in r.documents
        if d.kind == "discharge_summary"
        and "emergency" not in d.facts
        and d.facts["admission"]["reason"] == "pneumonia"
    }
    assert scores and scores <= {1, 2}
