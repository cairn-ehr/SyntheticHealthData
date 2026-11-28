"""Who takes what: the cohort against the 2025 shares it is set to (cohort.toml)."""

from __future__ import annotations

from collections import Counter
from math import sqrt

import pytest

from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.simulate import (
    CohortSpec,
    calibration,
    draw_patient,
    intensity,
    parameters,
)

SPEC = CohortSpec(seed=11, patients=5000)
GLUCOSE_LOWERING = frozenset(
    {"metformin", "sulfonylurea", "dpp4_inhibitor", "sglt2_inhibitor", "glp1_ra", "insulin"}
)


@pytest.fixture(scope="module")
def drawn() -> list[tuple[PatientRecord, Baseline]]:
    return [draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1)]


def _classes(record: PatientRecord) -> set[str]:
    return {m.drug_class for m in record.medications}


def test_each_condition_is_treated_in_the_2025_shares(drawn) -> None:  # type: ignore[no-untyped-def]
    """The share of patients with a condition who take a class, whatever it was prescribed
    for, against [treatment_targets]: within 5 points, or sampling error if that is wider."""
    targets = parameters()["treatment_targets"]
    assert set(targets) == set(parameters()["treatment"])
    for condition, wanted in targets.items():
        patients = [r for r, _ in drawn if r.has(condition)]
        taking = Counter(c for r in patients for c in _classes(r))
        assert set(wanted) >= set(parameters()["treatment"][condition]), condition
        for drug_class, share in wanted.items():
            slack = max(0.05, 3 * sqrt(share * (1 - share) / len(patients)))
            assert taking[drug_class] / len(patients) == pytest.approx(share, abs=slack), (
                condition,
                drug_class,
            )


def test_second_line_diabetes_medicines_follow_the_untreated_hba1c(drawn) -> None:  # type: ignore[no-untyped-def]
    graded = set(parameters()["treatment_intensity"]["type_2_diabetes"]["classes"])
    diabetic = [(r, b) for r, b in drawn if r.has("type_2_diabetes")]
    factors = [intensity(b.chemistry.hba1c) for _, b in diabetic if b.chemistry]
    assert sum(factors) / len(factors) == pytest.approx(1.0, abs=0.06)
    ranked = sorted(diabetic, key=lambda rb: rb[1].chemistry.hba1c if rb[1].chemistry else 0)
    third = len(ranked) // 3

    def mean_second_line(group) -> float:  # type: ignore[no-untyped-def]
        return sum(len(_classes(r) & graded) for r, _ in group) / len(group)

    assert mean_second_line(ranked[-third:]) > 2 * mean_second_line(ranked[:third])
    none = sum(not _classes(r) & GLUCOSE_LOWERING for r, _ in diabetic) / len(diabetic)
    assert 0.10 <= none <= 0.25, "diet alone: 15% (BEACH 2015) to 24% (Marson 2021)"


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
    gate = parameters()["treatment_gate"]["hypertension"]
    assert untreated == pytest.approx(1 - gate, abs=0.08)
    treated = len(patients) - counts[0]
    assert 0.35 <= counts[1] / treated <= 0.65, "about half of treated patients take one class"


def test_new_classes_reach_the_record_and_the_notes(drawn) -> None:  # type: ignore[no-untyped-def]
    seen = Counter(m.drug_class for r, _ in drawn for m in r.medications)
    for drug_class in ("sulfonylurea", "dpp4_inhibitor", "glp1_ra", "insulin", "digoxin"):
        assert seen[drug_class] > 10, drug_class
    digoxin = next(m for r, _ in drawn for m in r.medications if m.drug == "digoxin")
    assert digoxin.drugref == parameters()["drugref"]["digoxin"]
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


def test_diabetes_is_calibrated_to_type_2_alone() -> None:
    found = calibration()["type_2_diabetes"]
    assert found["row"] == "Type 2" and "type 2" in found["measure"]
    # ABS NHS 2022: 1.18 million with type 2 of 1.35 million with any diabetes.
    assert found["male"][3] == pytest.approx(0.194, abs=0.002)
