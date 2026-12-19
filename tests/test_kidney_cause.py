"""The cause of known kidney disease (issue 120, part A1): the maintainer's rulings of
2026-12-19 (docs/superpowers/specs/2026-12-19-kidney-cause-design.md). A patient with kidney
failure, or with an eGFR below 30, may have a named cause, and the record agrees with it."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import timedelta
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import kidney_cause
from synthetichealthdata.cohort.kidney_failure import egfr_results
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.scans import renal_ultrasound
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

SPEC = CohortSpec(seed=7, patients=6000, child_share=0.0)
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
CFG = parameters()["kidney_cause"]
CONDITIONS = parameters()["conditions"]
DRAWS = 200_000


def _shares(group: str, diabetes: bool) -> Counter[str | None]:
    rng = random.Random(1)
    return Counter(kidney_cause.cause_of(rng, CFG[group], diabetes, CFG) for _ in range(DRAWS))


def _glomerular(drawn: Counter[str | None]) -> int:
    return sum(drawn[c] for c in CFG["glomerular"])


def test_without_diabetes_a_named_cause_keeps_its_share_of_the_causes_not_diabetic() -> None:
    table = CFG["failure"]
    drawn = _shares("failure", diabetes=False)
    rest = 1 - table["diabetic"]
    assert _glomerular(drawn) / DRAWS == pytest.approx(table["glomerular"] / rest, abs=0.005)
    for cause in ("polycystic_kidney_disease", "reflux_nephropathy"):
        assert drawn[cause] / DRAWS == pytest.approx(table[cause] / rest, abs=0.003)


def test_with_diabetes_most_causes_are_diabetic_and_not_named() -> None:
    table = CFG["failure"]
    drawn = _shares("failure", diabetes=True)
    left = (1 - table["diabetic_given_diabetes"]) / (1 - table["diabetic"])
    assert _glomerular(drawn) / DRAWS == pytest.approx(table["glomerular"] * left, abs=0.004)
    assert drawn[None] / DRAWS > table["diabetic_given_diabetes"]


def test_the_glomerular_diseases_keep_the_registrys_shares() -> None:
    drawn = _shares("clinic", diabetes=False)
    total = _glomerular(drawn)
    for cause, share in CFG["glomerular"].items():
        assert drawn[cause] / total == pytest.approx(share, abs=0.01)
    assert sum(CFG["glomerular"].values()) == pytest.approx(1.0)


def test_first_nations_patients_with_kidney_failure_have_their_own_shares() -> None:
    ours, theirs = CFG["failure_first_nations"], CFG["failure"]
    assert ours["diabetic"] > theirs["diabetic"] and ours["glomerular"] < theirs["glomerular"]
    assert kidney_cause.table_for(failure=True, first_nations=True, cfg=CFG) is ours
    assert kidney_cause.table_for(failure=True, first_nations=False, cfg=CFG) is theirs
    # The clinic's registry has no such column.
    assert kidney_cause.table_for(failure=False, first_nations=True, cfg=CFG) is CFG["clinic"]


def test_every_named_cause_is_a_condition_with_an_entity() -> None:
    assert set(kidney_cause.CONCEPTS) == {
        *CFG["glomerular"],
        "polycystic_kidney_disease",
        "reflux_nephropathy",
    }
    for concept in kidney_cause.CONCEPTS:
        assert CONDITIONS[concept]["label"] and CONDITIONS[concept]["icd11_entity"].isdigit()
        assert concept in kidney_cause.PHRASES


# The cohort.


@pytest.fixture(scope="module")
def cohort() -> list[PatientRecord]:
    return [draw_patient(SPEC, i)[0] for i in range(1, SPEC.patients + 1)]


def _cause(r: PatientRecord) -> str | None:
    found = [c.concept for c in r.conditions if c.concept in kidney_cause.CONCEPTS]
    assert len(found) <= 1, r.person.id
    return found[0] if found else None


def _low(r: PatientRecord) -> bool:
    return any(value < CFG["seen_below"] for _, value in egfr_results(r))


def _letters(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if d.specialty == "Nephrology"]


@pytest.fixture(scope="module")
def named(cohort: list[PatientRecord]) -> list[PatientRecord]:
    found = [r for r in cohort if _cause(r)]
    assert len(found) >= 25, len(found)
    return found


def test_a_named_cause_is_only_for_kidney_failure_or_an_egfr_below_30(
    cohort: list[PatientRecord], named: list[PatientRecord]
) -> None:
    for r in named:
        assert r.has("esrf") or _low(r), r.person.id
    eligible = [r for r in cohort if kidney_cause.eligible(r, START, CFG)]
    assert all(r.has("esrf") or _low(r) for r in eligible)
    # About a quarter to two fifths of them have a named cause, by the shares.
    assert 0.15 < len(named) / len(eligible) < 0.45, (len(named), len(eligible))


def test_every_patient_a_nephrologist_writes_about_could_have_a_cause(
    cohort: list[PatientRecord],
) -> None:
    for r in cohort:
        if _letters(r) and any(c.concept == "ckd" and c.onset < START for c in r.conditions):
            assert kidney_cause.eligible(r, START, CFG), r.person.id


def test_the_cause_was_found_before_the_history_as_an_adult_and_not_after_the_kidney_disease(
    named: list[PatientRecord],
) -> None:
    for r in named:
        cause = next(c for c in r.conditions if c.concept in kidney_cause.CONCEPTS)
        ckd = next(c for c in r.conditions if c.concept == "ckd")
        born = r.person.true_birth_date or r.person.birth_date
        assert cause.onset < START and cause.onset <= ckd.onset, r.person.id
        assert cause.onset >= born.replace(year=born.year + 18, day=min(born.day, 28)), r.person.id
        # The same clinician recorded both: coded where the kidney disease is.
        assert (cause.icd11_entity is None) == (ckd.icd11_entity is None)
        assert cause.label == CONDITIONS[cause.concept]["label"]


def test_kidney_disease_found_during_the_history_has_no_cause_from_before_it(
    cohort: list[PatientRecord],
) -> None:
    for r in cohort:
        ckd = next((c for c in r.conditions if c.concept == "ckd"), None)
        if ckd is None or ckd.onset >= START:
            assert _cause(r) is None, r.person.id


def test_the_nephrologist_names_the_cause(named: list[PatientRecord]) -> None:
    written = 0
    for r in named:
        cause = next(c for c in r.conditions if c.concept in kidney_cause.CONCEPTS)
        phrase = kidney_cause.PHRASES[cause.concept].format(year=cause.onset.year)
        for letter in _letters(r):
            written += 1
            assert phrase in letter.text and phrase in letter.facts["impression"], letter.id
            assert "related to" not in letter.text and "uncertain cause" not in letter.text
    assert written >= 15


def test_other_letters_read_as_they_did(cohort: list[PatientRecord]) -> None:
    for r in cohort:
        if _cause(r) is None:
            for letter in _letters(r):
                assert "related to" in letter.text or "uncertain cause" in letter.text, letter.id


def _scans(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if d.kind == "imaging_report" and "KIDNEYS" in d.text]


def test_the_ultrasound_shows_polycystic_kidneys(cohort: list[PatientRecord]) -> None:
    low, high = CFG["ultrasound"]["polycystic_cm"]
    seen = 0
    for r in cohort:
        for d in _scans(r):
            if _cause(r) == "polycystic_kidney_disease":
                seen += 1
                assert "cysts" in d.text and "polycystic kidney disease" in d.text, d.id
                assert "echogenic" not in d.text and "Bosniak" not in d.text, d.id
                right, left = d.facts["kidney_lengths_cm"]
                assert low <= left <= high and abs(right - left) <= 2.1, d.id
            else:
                assert "polycystic" not in d.text and "scarring" not in d.text, d.id
    assert seen >= 3, seen


def test_the_ultrasound_shows_the_scars_of_reflux(named: list[PatientRecord]) -> None:
    # Reflux nephropathy is too rare to meet in this cohort: a patient with another cause
    # is given it, and the scan written again.
    zone = ZoneInfo("Australia/Sydney")
    low, high = CFG["ultrasound"]["scarred_cm"]
    for r in named[:10]:
        conditions = tuple(
            replace(c, concept="reflux_nephropathy") if c.concept in kidney_cause.CONCEPTS else c
            for c in r.conditions
        )
        ctx = Context(replace(r, conditions=conditions), SPEC.as_of - timedelta(days=30))
        d = renal_ultrasound(ctx, random.Random(r.person.id), zone, 1)
        assert "scarring" in d.text and "in keeping with reflux nephropathy" in d.text
        assert "chronic medical renal disease" not in d.text
        right, left = d.facts["kidney_lengths_cm"]
        assert low <= min(right, left) <= high and 0.9 <= abs(right - left) <= 2.1
        smaller = "right" if right < left else "left"
        assert f"The {smaller} kidney is the smaller." in d.text
