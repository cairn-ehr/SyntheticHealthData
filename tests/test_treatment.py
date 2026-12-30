"""Who takes what: the cohort against the 2025 shares it is set to (cohort.toml)."""

from __future__ import annotations

import re
from collections import Counter
from math import sqrt

import pytest

from synthetichealthdata.cohort.medicines import intensity
from synthetichealthdata.cohort.model import WITHHELD, PatientRecord
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.prevalence import calibration
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

SPEC = CohortSpec(seed=11, patients=5000, child_share=0.0)
GLUCOSE_LOWERING = frozenset(
    {"metformin", "sulfonylurea", "dpp4_inhibitor", "sglt2_inhibitor", "glp1_ra", "insulin"}
)


@pytest.fixture(scope="module")
def drawn() -> list[tuple[PatientRecord, Baseline]]:
    return [draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1)]


OUTLIERS = {("copd", "saba"): 0.10}
"""The slack of a share that is a sampling outlier at this seed. A short-acting beta agonist
is taken by 183 of the 264 patients with COPD here (0.693, 3.1 standard errors above the 0.60
it is fitted to) and by 0.606 of 487 and 0.605 of 473 at seeds 4 and 3 with 9,000 adults
(2026-12-18). It was 182 before kidney disease could be found in the history
(kidney_onset.py), which gave one of these patients other draws. Accepted by the maintainer
that day, as the project's rules require of a widened tolerance."""


def _classes(record: PatientRecord) -> set[str]:
    """The classes the patient takes, or took until a hospital withheld them: not those of a
    medicine stopped or replaced before ([past_medicines])."""
    return {
        m.drug_class
        for m in record.medications
        if m.stopped is None or m.reason_stopped == WITHHELD
    }


def test_each_condition_is_treated_in_the_2025_shares(drawn) -> None:  # type: ignore[no-untyped-def]
    """The share of patients with a condition who take a class, whatever it was prescribed
    for, against [treatment_targets]: within 5 points, or sampling error if that is wider.
    Diabetes diagnosed during the history is left out: it has metformin or nothing yet. With
    it the shares among 2,037 people with diabetes were still within 5 points (2026-12-17).
    Likewise atrial fibrillation found by the GP during the history, whose course starts what the
    stroke score and the pulse ask for (fibrillation_course.py).
    Kidney disease is that of the targets, with an eGFR below 60: not the stages 1 and 2 that
    the urine albumin shows (kidney_albuminuria.py)."""
    targets = parameters()["treatment_targets"]
    assert set(targets) == set(parameters()["treatment"])
    for condition, wanted in targets.items():
        patients = [
            r
            for r, b in drawn
            if _has(r, condition)
            and not (condition == "type_2_diabetes" and b.diabetes)
            and not (condition == "ckd" and _by_albumin(r, b))
            and not (condition == "atrial_fibrillation" and b.fibrillation)
        ]
        taking = Counter(c for r in patients for c in _classes(r))
        assert set(wanted) >= set(parameters()["treatment"][condition]), condition
        for drug_class, share in wanted.items():
            slack = max(0.05, 3 * sqrt(share * (1 - share) / len(patients)))
            slack = OUTLIERS.get((condition, drug_class), slack)
            assert taking[drug_class] / len(patients) == pytest.approx(share, abs=slack), (
                condition,
                drug_class,
            )


def _by_albumin(record: PatientRecord, usual: Baseline) -> bool:
    """Whether the patient's kidney disease is known by the urine albumin alone: on record at
    stage 1 or 2 when the history starts, or found by a ratio that stayed raised."""
    course = usual.kidney
    return record.ckd_stage in ("G1", "G2") or (course is not None and course.crosses is None)


def _has(record: PatientRecord, condition: str) -> bool:
    """Whether the patient has the condition, or the kind of heart failure it names."""
    kinds = {"heart_failure_reduced": True, "heart_failure_preserved": False}
    if condition in kinds:
        return record.heart_failure_reduced is kinds[condition]
    return record.has(condition)


def test_heart_failure_is_treated_by_its_ejection_fraction(drawn) -> None:  # type: ignore[no-untyped-def]
    """Issue 27: a beta blocker and an MRA are commoner where the ejection fraction is
    reduced. The cohort has few such patients, so only the direction is held here; the
    shares are fitted on larger cohorts."""
    share = {}
    for kind in ("heart_failure_reduced", "heart_failure_preserved"):
        patients = [r for r, _ in drawn if _has(r, kind)]
        assert len(patients) > 20
        for drug_class in ("beta_blocker", "mra"):
            taking = sum(drug_class in _classes(r) for r in patients)
            share[kind, drug_class] = taking / len(patients)
    for drug_class in ("beta_blocker", "mra"):
        assert (
            share["heart_failure_reduced", drug_class]
            > share["heart_failure_preserved", drug_class]
        )


def test_second_line_diabetes_medicines_follow_the_untreated_hba1c(drawn) -> None:  # type: ignore[no-untyped-def]
    graded = set(parameters()["treatment_intensity"]["type_2_diabetes"]["classes"])
    diabetic = [(r, b) for r, b in drawn if r.has("type_2_diabetes") and not b.diabetes]
    factors = [intensity(b.chemistry.hba1c) for _, b in diabetic if b.chemistry]
    assert sum(factors) / len(factors) == pytest.approx(1.0, abs=0.06)
    ranked = sorted(diabetic, key=lambda rb: rb[1].chemistry.hba1c if rb[1].chemistry else 0)
    third = len(ranked) // 3

    def mean_second_line(group) -> float:  # type: ignore[no-untyped-def]
        return sum(len(_classes(r) & graded) for r, _ in group) / len(group)

    assert mean_second_line(ranked[-third:]) > 2 * mean_second_line(ranked[:third])
    none = sum(not _classes(r) & GLUCOSE_LOWERING for r, _ in diabetic) / len(diabetic)
    assert none == pytest.approx(parameters()["treatment_untreated"]["type_2_diabetes"], abs=0.05)
    limit = parameters()["treatment_intensity"]["type_2_diabetes"]["diet_alone_below"]
    mild = [r for r, b in diabetic if b.chemistry and b.chemistry.hba1c < limit]
    # An SGLT2 inhibitor may still be taken for kidney disease or heart failure.
    assert mild and not any(_classes(r) & (GLUCOSE_LOWERING - {"sglt2_inhibitor"}) for r in mild)


def test_a_dpp4_inhibitor_and_a_glp1_agonist_are_not_taken_together(drawn) -> None:  # type: ignore[no-untyped-def]
    assert ["dpp4_inhibitor", "glp1_ra"] in parameters()["prescribing"]["not_together"]
    both = [r for r, _ in drawn if {"dpp4_inhibitor", "glp1_ra"} <= _classes(r)]
    assert not both
    assert any("glp1_ra" in _classes(r) for r, _ in drawn)


def test_untreated_hypertension_exists_and_treatment_is_often_combined(drawn) -> None:  # type: ignore[no-untyped-def]
    lowering = {"acei_arb", "ccb", "thiazide_diuretic", "beta_blocker", "loop_diuretic", "mra"}
    patients = [r for r, _ in drawn if r.has("hypertension")]
    counts = Counter(min(3, len(_classes(r) & lowering)) for r in patients)
    untreated = counts[0] / len(patients)
    assert untreated == pytest.approx(parameters()["treatment_untreated"]["hypertension"], abs=0.04)
    # PBS antihypertensive utilisation report (July 2023): 50% one class, 35% two, 15% more.
    treated = len(patients) - counts[0]
    assert counts[1] / treated == pytest.approx(0.50, abs=0.08)
    assert counts[3] / treated == pytest.approx(0.15, abs=0.06)


def test_new_classes_reach_the_record_and_the_notes(drawn) -> None:  # type: ignore[no-untyped-def]
    seen = Counter(m.drug_class for r, _ in drawn for m in r.medications)
    for drug_class in ("sulfonylurea", "dpp4_inhibitor", "glp1_ra", "insulin"):
        assert seen[drug_class] > 10, drug_class
    # Digoxin is the rarest: 10 to 28 among these patients, by seed (seeds 11 to 13).
    assert seen["digoxin"] > 3
    coded = {m.drugref for r, _ in drawn for m in r.medications if m.drug == "digoxin"}
    assert coded - {None} == {"eb30f2e2-3218-5e47-b65e-d0085e99e0c1"}
    lines = {
        line.strip(" -")
        for r, _ in drawn
        for d in r.documents
        if d.kind == "progress_note"
        for line in d.text.split("\n")
    }
    assert "semaglutide subcutaneously once weekly" in lines
    assert "insulin glargine subcutaneously as directed" in lines
    assert "gliclazide 60 mg daily" in lines and "digoxin 62.5 micrograms daily" in lines


def test_sacubitril_with_valsartan_is_for_heart_failure_alone(drawn) -> None:  # type: ignore[no-untyped-def]
    arni = "sacubitril + valsartan"
    cfg = parameters()
    # Drawn only with a reduced ejection fraction, so its share of all heart failure is the
    # share there times the share of heart failure that is reduced.
    share = (
        cfg["prescribing"]["added"]["heart_failure_reduced"]["acei_arb"][arni]
        * cfg["conditions"]["heart_failure"]["reduced_share"]
    )
    blocked = [
        m.drug
        for r, _ in drawn
        if r.has("heart_failure")
        for m in r.medications
        if m.stopped is None or m.reason_stopped == WITHHELD
    ]
    blocked = [d for d in blocked if d in calibration_drugs("acei_arb") or d == arni]
    assert blocked.count(arni) / len(blocked) == pytest.approx(share, abs=0.12)
    for r, b in drawn:
        if any(m.drug == arni for m in r.medications):
            # The PBS restricts it to a reduced ejection fraction.
            assert r.has("heart_failure") and r.heart_failure_reduced
            assert b.egfr - b.egfr_decline * SPEC.history_years >= 30
            note = next((d for d in r.documents if d.id.endswith("-NOTE-1")), None)
            if note and any(m.drug == arni for m in r.taking(note.written.date())):
                assert re.search(rf"{re.escape(arni)} \d+ mg/\d+ mg twice daily", note.text)


def calibration_drugs(drug_class: str) -> set[str]:
    from synthetichealthdata.cohort.medicines import calibration_medicines

    return set(calibration_medicines()[drug_class]["drugs"])


def test_diabetes_is_calibrated_to_type_2_alone() -> None:
    found = calibration()["type_2_diabetes"]
    assert found["row"] == "Type 2" and "type 2" in found["measure"]
    # ABS NHS 2022: 1.18 million with type 2 of 1.35 million with any diabetes.
    assert found["male"][3] == pytest.approx(0.194, abs=0.002)


def test_insulin_is_titrated_and_stops_at_its_target() -> None:
    import random

    from synthetichealthdata.cohort.physiology import Chemistry, _chemistry

    effects = parameters()["effects"]
    falls, floors = effects["hba1c"], effects["hba1c_titrated_to"]
    rng = random.Random(4)

    def usual(untreated: float, *classes: str) -> float:
        c = Chemistry(5.0, 9, 80, 25, 25, 22, 41, 5.0, 1.3, 1.5, hba1c=untreated, uacr=1.0)
        on = dict.fromkeys(classes, 1.0)
        draws = [_chemistry(c, on, None, False, 80, rng, falls, floors) for _ in range(400)]
        return sum(d["hba1c_ifcc"] for d in draws) / len(draws)

    assert usual(90, "insulin") == pytest.approx(90 - falls["insulin"], abs=0.5)
    # 70 less 12 and 8 is 50: insulin adds nothing more, where the plain sum would give 36.
    assert usual(70, "glp1_ra", "metformin", "insulin") == pytest.approx(floors["insulin"], abs=0.5)
    assert usual(70, "glp1_ra", "metformin") == pytest.approx(50, abs=0.5)
    # Already below the target without it: insulin does not raise it either.
    assert usual(52, "metformin", "insulin") == pytest.approx(44, abs=0.5)
