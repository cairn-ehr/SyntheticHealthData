from __future__ import annotations

import hashlib
from dataclasses import replace

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.practice import number_of_practices
from synthetichealthdata.cohort.simulate import (
    CohortSpec,
    child_share,
    cohort_practices,
    draw_cohort,
    is_child,
    parameters,
)


def _adult_digest(records) -> str:  # type: ignore[no-untyped-def]
    """What this work must not move. Clinicians are left out: they gain a field."""
    kept = [
        (r.person, r.conditions, r.medications, r.allergies, r.episodes, r.observations,
         [(d.id, d.written, d.text) for d in r.documents],
         [(e.id, e.when, e.mode, e.reason) for e in r.encounters],
         [(a.admitted, a.discharged) for a in r.admissions], r.registrations)
        for r in records
    ]  # fmt: skip
    return hashlib.sha256(repr(kept).encode()).hexdigest()


def test_without_children_the_cohort_is_what_it_was() -> None:
    records = draw_cohort(CohortSpec(seed=3, patients=120, identity_noise=1.0, child_share=0.0))
    assert (
        _adult_digest(records) == "148f16b25d9afeae6f9a764349c667d61bd0d50cc0ccd1e4038cc9172c1d3482"
    )


def test_children_are_drawn_in_the_share_that_attends() -> None:
    spec = CohortSpec(seed=4, patients=4000)
    share = sum(is_child(spec, i) for i in range(1, 4001)) / 4000
    assert share == pytest.approx(childdata.parameters()["population"]["share"], abs=0.02)
    assert not any(is_child(replace(spec, child_share=0.0), i) for i in range(1, 400))


def test_a_patient_number_is_a_child_whatever_the_size_of_the_cohort() -> None:
    small, large = CohortSpec(seed=4, patients=50), CohortSpec(seed=4, patients=5000)
    assert [is_child(small, i) for i in range(1, 51)] == [is_child(large, i) for i in range(1, 51)]


def test_the_paediatric_parameters_are_whole() -> None:
    p = childdata.parameters()["population"]
    assert 0.1 < p["share"] < 0.3
    assert sum(p["age_weights"].values()) == pytest.approx(1.0, abs=0.005)
    assert set(p["age_weights"]) == set(p["female_share"]) == {"0-4", "5-9", "10-14", "15-17"}


def test_practices_are_sized_for_their_adults() -> None:
    cfg = parameters()["practice"]
    spec = CohortSpec(seed=1, patients=20000)
    adults = 20000 * (1 - child_share(spec))
    assert len(cohort_practices(spec)) == number_of_practices(round(adults), cfg)


def test_every_practice_has_a_nurse_and_its_gps_are_who_they_were() -> None:
    spec = CohortSpec(seed=2, patients=9000)
    for practice in cohort_practices(spec):
        assert practice.nurses
        for nurse in practice.nurses:
            assert nurse.role == "practice_nurse" and nurse.provider_number == ""
            assert ids.luhn_valid(nurse.hpii) and nurse.practice == practice.name
            assert nurse.titled == f"{nurse.given} {nurse.family}, RN"
        assert all(gp.role == "doctor" and gp.titled.startswith("Dr ") for gp in practice.gps)
