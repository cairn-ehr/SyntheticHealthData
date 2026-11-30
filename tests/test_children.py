from __future__ import annotations

import hashlib
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.model import NextOfKin
from synthetichealthdata.cohort.practice import number_of_practices
from synthetichealthdata.cohort.simulate import (
    CohortSpec,
    _relation,
    child_share,
    cohort_practices,
    draw_cohort,
    draw_patient,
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


def test_a_child_share_outside_nought_to_one_is_refused(capsys: pytest.CaptureFixture[str]) -> None:
    from synthetichealthdata.cohort.__main__ import main

    for share in (1.5, -0.2, float("nan")):
        with pytest.raises(ValueError, match="child_share"):
            child_share(CohortSpec(seed=1, patients=10, child_share=share))
        with pytest.raises(SystemExit) as stop:
            main(["/nonexistent", "--child-share", str(share)])
        assert stop.value.code == 2 and "--child-share" in capsys.readouterr().err
    assert child_share(CohortSpec(seed=1, patients=10, child_share=1.0)) == 1.0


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


@pytest.fixture(scope="module")
def mixed():  # type: ignore[no-untyped-def]
    return draw_cohort(CohortSpec(seed=5, patients=1500))


@pytest.fixture(scope="module")
def by_id(mixed):  # type: ignore[no-untyped-def]
    return {r.person.id: r for r in mixed}


def test_children_are_under_18_and_adults_are_not(mixed) -> None:  # type: ignore[no-untyped-def]
    spec = CohortSpec(seed=5, patients=1500)
    for i, r in enumerate(mixed, 1):
        assert (r.person.age_on(spec.as_of) < 18) == is_child(spec, i)


def test_a_linked_child_lives_with_a_parent_of_a_fitting_age(mixed, by_id) -> None:  # type: ignore[no-untyped-def]
    cfg = childdata.parameters()["families"]
    linked = [r for r in mixed if r.person.relation == "child"]
    children = [r for r in mixed if r.person.age_on(date(2026, 11, 1)) < 18]
    assert len(linked) > 0.8 * len(children)
    for r in linked:
        child, parent = r.person, by_id[r.person.relative_of]
        low, high = cfg["parent_age_at_birth"][parent.person.sex]
        assert parent.person.death_date is None
        assert low <= parent.person.age_on(child.birth_date) <= high
        assert (child.family, child.street, child.suburb, child.postcode) == (
            parent.person.family,
            parent.person.street,
            parent.person.suburb,
            parent.person.postcode,
        )
        assert r.gp.practice == parent.gp.practice
        assert child.next_of_kin == NextOfKin(
            parent.person.family, parent.person.given, "parent", parent.person.id
        )
        assert child.indigenous_status == parent.person.indigenous_status
        assert child.concession_card == (
            parent.person.concession_card
            if parent.person.concession_card in ("PCC", "HCC")
            else None
        )


def test_a_family_shares_one_medicare_card_with_a_number_each(mixed, by_id) -> None:  # type: ignore[no-untyped-def]
    cards: dict[str, list[str]] = {}
    for r in mixed:
        if r.person.relation == "child" and by_id[r.person.relative_of].person.medicare:
            parent = by_id[r.person.relative_of].person
            assert r.person.medicare[:10] == parent.medicare[:10]
            cards.setdefault(parent.medicare, [parent.medicare]).append(r.person.medicare)
    assert cards and all(len(set(held)) == len(held) for held in cards.values())


def test_a_child_s_reference_number_follows_the_parent_s_and_a_twin_s() -> None:
    # Seed 1 has a parent (SHD000045) whose adult twin shares the card, with three children.
    people = {r.person.id: r.person for r in draw_cohort(CohortSpec(seed=1, patients=1500))}
    twins = 0
    for parent in people.values():
        kids = sorted(
            p.id for p in people.values() if p.relation == "child" and p.relative_of == parent.id
        )
        if not kids or not parent.medicare:
            continue
        held = {
            p.medicare[10]
            for p in people.values()
            if p.medicare and p.relation != "child" and p.medicare[:10] == parent.medicare[:10]
        }
        first = int(parent.medicare[10])
        after = [str((first + k - 1) % 9 + 1) for k in range(1, 9)]  # the next digits, 9 to 1
        assert [people[k].medicare[10] for k in kids] == [d for d in after if d not in held][
            : len(kids)
        ]
        twins += len(held) > 1
    assert twins


def test_siblings_are_born_far_enough_apart(mixed) -> None:  # type: ignore[no-untyped-def]
    gap = childdata.parameters()["families"]["min_sibling_gap_days"]
    births: dict[str, list[date]] = {}
    for r in mixed:
        if r.person.relation == "child":
            births.setdefault(r.person.relative_of, []).append(r.person.birth_date)
    assert any(len(b) > 1 for b in births.values())
    for b in births.values():
        assert len(b) <= childdata.parameters()["families"]["max_children"]
        assert all(abs((x - y).days) >= gap for x in b for y in b if x is not y)


def test_a_child_with_nobody_before_them_is_drawn_unlinked() -> None:
    for spec in (CohortSpec(seed=1, patients=1, child_share=1.0),
                 CohortSpec(seed=1, patients=40, child_share=1.0)):  # fmt: skip
        for r in draw_cohort(spec):
            assert r.person.relation is None and r.person.next_of_kin.relationship == "parent"
            assert r.person.next_of_kin.patient_id is None and r.person.medicare


def test_a_larger_cohort_keeps_the_children_it_had(mixed) -> None:  # type: ignore[no-untyped-def]
    small = draw_cohort(CohortSpec(seed=5, patients=200))
    assert [r.person for r in small] == [r.person for r in mixed[:200]]


def test_the_adults_of_a_mixed_cohort_are_drawn_as_adults_alone_would_be(mixed) -> None:  # type: ignore[no-untyped-def]
    spec = CohortSpec(seed=5, patients=1500)
    adults, compared = replace(spec, child_share=0.0), 0
    # Where the number of practices changes, an adult's enrolment does: suburb, state, postcode
    # and the state-dependent Indigenous status. Nothing clinical may change.
    home = {"suburb": "", "state": "", "postcode": "", "indigenous_status": ""}
    for i, r in enumerate(mixed, 1):
        if is_child(spec, i) or _relation(spec, i) != _relation(adults, i):
            continue
        alone = draw_patient(adults, i)[0]
        assert (r.conditions, r.medications, r.allergies) == (
            alone.conditions,
            alone.medications,
            alone.allergies,
        )
        assert replace(r.person, **home) == replace(alone.person, **home)
        compared += 1
    assert compared > 1000


def test_identity_noise_leaves_children_writable(tmp_path: Path) -> None:
    spec = CohortSpec(seed=6, patients=200, identity_noise=1.0)
    records = draw_cohort(spec)
    assert all(not r.registrations for r in records if r.person.age_on(spec.as_of) < 18)
    manifest = write_cohort(records, spec, tmp_path, letters_hl7=True, hl7_profile="strict")
    assert manifest["children"]["total"] > 0
