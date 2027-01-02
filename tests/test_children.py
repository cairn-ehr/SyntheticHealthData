from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from collections import Counter
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.children import child_self
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.immunisation import KINDS, due
from synthetichealthdata.cohort.model import NextOfKin
from synthetichealthdata.cohort.people import _relation, cohort_practices
from synthetichealthdata.cohort.practice import number_of_practices
from synthetichealthdata.cohort.risk_factors import QUITTING
from synthetichealthdata.cohort.simulate import draw_cohort, draw_patient
from synthetichealthdata.cohort.spec import ZONES, CohortSpec, child_share, is_child, parameters


def _adult_digest(records) -> str:  # type: ignore[no-untyped-def]
    """What this work must not move. Clinicians are left out: they gain a field. So is smoking
    (risk_factors.py, 2026-12-25): a course to stop, and each line that names it or smoking."""

    def text(r, d) -> str:  # type: ignore[no-untyped-def]
        named = ["Smoking: ", *(m.line for m in r.medications if m.drug_class == QUITTING)]
        return "\n".join(x for x in d.text.split("\n") if not any(n in x for n in named))

    kept = [
        (r.person, r.conditions, tuple(m for m in r.medications if m.drug_class != QUITTING),
         r.allergies, r.episodes, r.observations,
         [(d.id, d.written, text(r, d)) for d in r.documents],
         [(e.id, e.when, e.mode, e.reason) for e in r.encounters],
         [(a.admitted, a.discharged) for a in r.admissions], r.registrations)
        for r in records
    ]  # fmt: skip
    return hashlib.sha256(repr(kept).encode()).hexdigest()


def test_without_children_the_cohort_is_what_it_was() -> None:
    # Pinned again on 2026-12-01, when the name lists were replaced (issue 42) and stage 5
    # kidney disease came to follow the results (issue 41): both change the adults. Before
    # that the digest was the one taken before children were added. And on 2026-12-02 (issue
    # 45): every person gained the field `true_birth_date`, and SHD000067, whose date of birth
    # is recorded as 1 July, has the results of their real age. The other 119 patients were
    # compared one by one, with the new field left out, and are what they were. And on
    # 2026-12-03: a condition gained the field `resolved` (None for every adult); with it left
    # out, the digest is the one pinned before. And on 2026-12-04 (issue 57): no eGFR before
    # 18, which removes it from 4 renal panels; with every eGFR left out, all 120 patients
    # are what they were. And on 2026-12-06 (children's pull request 3): a result collected
    # under 19 carries the interval and alert limits of that age, and a usual urea is drawn
    # within the interval of the age. 5 patients differ, each with a collection under 19;
    # with the interval and flag of every result collected under 19 left out, and urea's
    # value with them, all 120 are what they were (and so are 1,500 of seed 7). And the same
    # day (issue 73): a collection gained the field `requested_by`, None for every adult; with
    # it left out, the digest is the one pinned before, and the files of 300 and of 1,500
    # adults (seed 2) differ only by the new column and the new field of context.jsonl. And on
    # 2026-12-08 (children's pull request 4d): a medicine gained the field `planned_end` (None
    # for every adult); with it left out, the digest is the one pinned before. And on
    # 2026-12-09 (children's pull request 4e): the TSH, free T4, lipids and urine albumin/
    # creatinine ratio collected under 18 carry the interval of that age. One result of the
    # 120, SHD000079's TSH collected at 17, differs, in its interval and nothing else; with that
    # interval left out the digest is the one pinned before. And on 2026-12-16 (issue 105): an
    # adult with food anaphylaxis has an adrenaline device. SHD000001 and SHD000079 gain one;
    # with it left out the digest is the one pinned before. And on 2026-12-17 (issue 20): a few
    # adults are diagnosed with type 2 diabetes during the history. SHD000100 is the only one
    # of the 120; the other 119 were compared one by one and are what they were. And the same
    # day (issue 116): albuminuria is A2 from 3.0 mg/mmol for both sexes, where a woman's was
    # from 3.5. SHD000011, a woman at G3a with a usual uACR between the two, is now on the
    # orange plan and has a collection before her death where she had none; the other 119 were
    # compared one by one and are what they were. And on 2026-12-18 (issue 20): the eGFR of a
    # few adults at stage 3a crosses 60 during the history, and their kidney disease is found in
    # it or not yet (kidney_onset.py). SHD000049, SHD000110 and SHD000113 are those of the 120.
    # An ACE inhibitor or ARB a GP starts during the history starts at its lowest strength
    # (ruled that day): the perindopril of SHD000057, started on a nephrologist's advice. The
    # other 116 were compared one by one and are what they were. And on 2026-12-19 (issue 120):
    # a patient with kidney failure or an eGFR below 30 may have a named cause of it
    # (kidney_cause.py). SHD000057 is the only one of the 120: polycystic kidney disease on the
    # problem list, in the nephrologist's letter and on the ultrasound. The other 119 were
    # compared one by one and are what they were. And on 2026-12-20 (issue 120): that letter no
    # longer suggests an SGLT2 inhibitor, which the PBS does not list for polycystic kidney
    # disease; one line of SHD000057's letter, and the other 119 are what they were. And the same
    # day: the cause follows the patient's age and sex. SHD000057, a man of 66, has IgA
    # nephropathy where he had polycystic kidney disease; the other 119 are what they were.
    # And on 2026-12-23 (issue 133): the cholesterol, triglycerides and LDL of the 13 patients
    # with diabetes who have lipids, and the notes that quote them; the other 107 were compared
    # one by one and are what they were. And on 2026-12-25 (issue 134, step K1): every adult
    # with a yearly uACR and no kidney disease is followed for a ratio that stays raised
    # (kidney_albuminuria.py), and the probability of an ACE inhibitor or ARB in type 2
    # diabetes was fitted again. 15 differ. Twelve have diabetes and had no kidney disease on
    # record: SHD000022's is now known when the history begins, SHD000087's and SHD000108's
    # is found in it, and so is that of SHD000110, whose eGFR also crosses 60 later; the
    # other eight are followed and not found. SHD000001, SHD000071 and SHD000103 have high
    # blood pressure alone and now a yearly uACR. The other 105 were compared one by one and
    # are what they were. And the same day, on the maintainer's ruling: an ACE inhibitor or ARB
    # starts at the diagnosis only where the blood pressure allows it, and then in 0.4
    # ([onset.ckd]); the note of the diagnosis states the reading taken before it; a medicine
    # started at a visit has not lowered that visit's reading (visits.blood_pressure); and the
    # probability in type 2 diabetes was fitted once more. Three more differ: SHD000049 and
    # SHD000113 (the reading, pulse and time of the note of their diagnosis) and SHD000088 (the
    # reading of the day indapamide starts). The other 102 are what they were. And on 2026-12-30
    # (issue 20): the age at which atrial fibrillation began follows published yearly rates, and
    # a GP finds some of it in the history. The seven who have it differ, by the day it began
    # and the medicines that follow it: SHD000016, 29, 40 (found by the GP), 71, 86, 109 and
    # 117. The other 113 were compared one by one and are what they were. And the same day: a
    # note of that course gives the unit of a result outside its interval. One line of
    # SHD000040's differs, and the other 119 are what they were. And the same day, on the
    # maintainer's ruling: the review of that course repeats the conclusion of the echocardiogram.
    # One line of SHD000040's differs again, and the other 119 are what they were. And on
    # 2027-01-01 (issue 165): the maintainer's rulings on that course, among them which results
    # are repeated, what the echocardiogram looks for and the words of the plan. SHD000040 is the
    # only one of the 120 that differs. And on 2027-01-02 (issue 20): the pulse of its later notes
    # varies as much as it does in practice (`fibrillation.pulse`). It is again the only one. And
    # the same day, on the maintainer's ruling of who finds a new atrial fibrillation (the GP or a
    # hospital): the same draw gives another day of its onset, and the medicines that follow it, for
    # the seven who have it: SHD000016, 29, 40, 71, 86, 109 and 117, whose is now found during an
    # admission. The other 113 were compared one by one and are what they were. And the same day,
    # on the maintainer's ruling of the slow pulse: a low usual rate is brought halfway to 75. Four
    # notes of SHD000117 state a pulse 14 higher, and the other 119 are what they were.
    records = draw_cohort(CohortSpec(seed=3, patients=120, identity_noise=1.0, child_share=0.0))
    assert (
        _adult_digest(records) == "e737329b4537152ee820354a6a17e01915a636c5ac1d7a9a63516e6f1844b1fe"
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


def test_the_child_share_asked_for_is_the_one_drawn(tmp_path: Path) -> None:
    from synthetichealthdata.cohort.__main__ import main

    assert main([str(tmp_path), "--patients", "40", "--child-share", "0"]) == 0
    assert json.loads((tmp_path / "manifest.json").read_text())["children"]["total"] == 0


def test_the_file_s_own_share_is_held_to_the_same_range(monkeypatch: pytest.MonkeyPatch) -> None:
    percent = {"population": {"share": 20.2}}
    monkeypatch.setattr(childdata, "parameters", lambda: percent)
    with pytest.raises(ValueError, match="child_share"):
        child_share(CohortSpec(seed=1, patients=10))


def test_the_paediatric_parameters_are_whole() -> None:
    p = childdata.parameters()["population"]
    assert 0.1 < p["share"] < 0.3
    assert sum(p["age_weights"].values()) == pytest.approx(1.0, abs=0.005)
    assert set(p["age_weights"]) == set(p["female_share"]) == {"0-4", "5-9", "10-14", "15-17"}
    # A misspelt kind would be a child who is never late; a share as a percentage, everyone.
    cfg = childdata.parameters()
    imm = cfg["immunisation"]
    assert set(imm["kinds"]) == set(KINDS) and sum(imm["kinds"].values()) == pytest.approx(1.0)
    assert set(imm["delay_days"]) == set(KINDS) - {"none"} and set(imm["skip"]) == {"partial"}
    assert set(imm["elsewhere"]) == set(ZONES)
    shares = [
        *p["female_share"].values(),
        cfg["practice"]["female_nurse_share"],
        cfg["families"]["mother_named"],
        *(cfg["growth"][k] for k in ("overweight_share", "faltering", "gaining")),
        *(
            imm[k]
            for k in ("declined_of_none", "birth_dose", "influenza_uptake", "school_recorded")
        ),
        *imm["skip"].values(),
        *imm["elsewhere"].values(),
        *imm["coverage"].values(),
        *imm["timeliness"].values(),
        *cfg["nurse_visits"]["measured"].values(),
    ]
    assert all(0 <= share <= 1 for share in shares)
    assert cfg["practice"]["nurses_per_gp"] > 0


def test_children_are_of_the_ages_that_attend() -> None:
    spec, bands = CohortSpec(seed=4, patients=20000), Counter[str]()
    for i in range(1, 20001):
        if is_child(spec, i):
            age = (spec.as_of - child_self(spec, i)[1]).days / 365.25
            bands[
                next(b for b in ("0-4", "5-9", "10-14", "15-17") if age < int(b.split("-")[1]) + 1)
            ] += 1
    for band, weight in childdata.parameters()["population"]["age_weights"].items():
        assert bands[band] / sum(bands.values()) == pytest.approx(weight, abs=0.03), band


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


def test_a_twin_or_a_namesake_is_an_adult_of_an_adult(mixed, by_id) -> None:  # type: ignore[no-untyped-def]
    spec, seen = CohortSpec(seed=5, patients=1500), 0
    for r in mixed:
        if r.person.relation in ("twin", "same_name"):
            seen += 1
            assert r.person.age_on(spec.as_of) >= 18
            assert by_id[r.person.relative_of].person.age_on(spec.as_of) >= 18
    assert seen


def test_a_child_s_doses_are_those_of_their_own_state_and_status(mixed) -> None:  # type: ignore[no-untyped-def]
    spec, rows = CohortSpec(seed=5, patients=1500), childdata.schedule()
    own_program = by_state = 0
    for r in mixed:
        p = r.person
        indigenous = p.indigenous_status in ("1", "2", "3")
        own = {
            (x["vaccine"], x["dose"], x["point"]): x
            for x in due(p.birth_date, indigenous, p.state, spec.as_of, rows)
        }
        other = {
            (x["vaccine"], x["dose"], x["point"])
            for state in ZONES
            for x in due(p.birth_date, not indigenous, state, spec.as_of, rows)
        }
        for i in r.immunisations:
            if i.vaccine != "influenza":
                row = own[(i.vaccine, i.dose, i.point)]
                own_program += row.get("who") == "indigenous"
                by_state += "states" in row and (i.vaccine, i.dose, i.point) not in other
    # Doses of the program for Aboriginal and Torres Strait Islander children, and doses no
    # child of the other status is due in any state: they reached the children they are for.
    assert own_program and by_state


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
        # This cohort comes from one practice with or without its children: nothing else moves.
        assert (r.episodes, r.observations, r.encounters, r.documents, r.admissions) == (
            alone.episodes,
            alone.observations,
            alone.encounters,
            alone.documents,
            alone.admissions,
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
    # A child's reports are in the feed, under the practice's own number for the child (a child
    # is registered nowhere else). The only letters about a child are the fracture clinic's and
    # the paediatrician's, and the emergency department's and the ward's summaries.
    feed, letters = ((tmp_path / f).read_text() for f in ("feed.hl7", "letters.hl7"))
    adults = [r.person.id for r in records if r.person.age_on(spec.as_of) >= 18]
    children = [r.person.id for r in records if r.person.age_on(spec.as_of) < 18]
    assert any(i in feed for i in adults) and any(i in letters for i in adults)
    assert any(i in feed for i in children)
    for message in letters.split("MSH|")[1:]:
        if any(i in message for i in children):
            assert any(k in message for k in ("-FRX-", "-PAED-", "-ED-", "-WARD-"))


def test_identity_noise_gives_no_child_another_parent() -> None:
    """Issue 47, and the maintainer's decision of 2026-12-02: a person with only one name can
    be a parent, and the one name is then their child's family name. So the families are the
    same with and without noise. The noise is turned up forty times here, so that about one
    adult in eight has one name: at its usual rate there would be too few to say anything."""
    spec = CohortSpec(seed=5, patients=600)
    clean = draw_cohort(spec)
    noisy = draw_cohort(replace(spec, identity_noise=40.0))
    parents = {r.person.id: r.person for r in noisy}
    of_one_name = 0
    for a, b in zip(clean, noisy, strict=True):
        if a.person.relation != "child":
            assert b.person.relation != "child"
            continue
        child, parent = b.person, parents[b.person.relative_of]
        assert child.relative_of == a.person.relative_of
        assert (child.given, child.sex, child.birth_date) == (
            a.person.given,
            a.person.sex,
            a.person.birth_date,
        )
        assert child.indigenous_status == a.person.indigenous_status
        assert (b.immunisations, b.observations) == (a.immunisations, a.observations)
        # The family name is the parent's: their one name, where they have only one.
        assert child.family == parent.family
        assert child.next_of_kin == NextOfKin(parent.family, parent.given, "parent", parent.id)
        if parent.given:
            assert child.family == a.person.family
        else:
            of_one_name += 1
    assert of_one_name >= 5


def test_the_cohort_does_not_depend_on_the_order_of_a_hash(tmp_path: Path) -> None:
    digests = []
    for seed in ("1", "2"):
        out = tmp_path / seed
        subprocess.run(
            [sys.executable, "-m", "synthetichealthdata.cohort", str(out), "--patients", "150",
             "--seed", "5", "--identity-noise", "1"],
            check=True,
            capture_output=True,
            env={**os.environ, "PYTHONHASHSEED": seed},
        )  # fmt: skip
        digests.append(
            (
                json.loads((out / "manifest.json").read_text())["content_digest"],
                (out / "documents.jsonl").read_bytes(),
                (out / "context.jsonl").read_bytes(),
            )
        )
    assert digests[0] == digests[1]


def test_without_children_the_files_are_what_they_were(tmp_path: Path) -> None:
    """The messages and documents of an adults-only cohort, as written (#75):
    `test_without_children_the_cohort_is_what_it_was` holds the records, this the writers,
    which a change for a child's report also passes through. Pinned on 2026-12-09, on `main`
    after children's pull request 4e, and again on 2026-12-16 (issue 105: the adrenaline device of
    two adults, in their documents; `feed.hl7` did not change), and on 2026-12-17 (issue 20: the new
    type 2 diabetes of SHD000100; issue 116: the one more collection of SHD000011, whose albuminuria
    is A2 by the handbook's 5th edition), and on 2026-12-18 (issue 20: SHD000049, SHD000110 and
    SHD000113, whose kidney disease is found during the history or not yet; SHD000057, whose
    perindopril starts at its lowest strength), and on 2026-12-19 (issue 120: the polycystic
    kidney disease of SHD000057, in the letter and the ultrasound), and on 2026-12-20 (that letter
    suggests no SGLT2 inhibitor: the PBS does not list one for polycystic kidney disease; and the
    cause follows age and sex, so SHD000057 has IgA nephropathy and not polycystic kidneys), and on
    2026-12-23 (issue 133: the lipids of the 13 patients with diabetes who have them), and on
    2026-12-25 (issue 134, step K1: the 15 patients whose urine albumin is followed for kidney
    disease, named in the test above, and the note of the diagnosis of SHD000049 and SHD000113;
    and the smoking lines of the 117 yearly reviews, with the nicotine patches of SHD000084:
    `feed.hl7` did not change), and on 2026-12-30 (issue 20: the seven with atrial fibrillation,
    named in the test above, which began on another day; SHD000040's is found by the GP, with its
    notes, tests and echocardiogram; and the same day the units in one line of those notes, and the
    conclusion of the echocardiogram in another), and on 2027-01-01 (issue 165: the rulings on
    SHD000040's course), and on 2027-01-02 (the pulse of its later notes; and the seven patients
    named in the test above, by who finds an atrial fibrillation; and the four pulses of SHD000117).
    Not pinned: `context.jsonl`, `cohort.sqlite` and the manifest, which gain a field or a code when
    a child's record does."""
    from synthetichealthdata.cohort.__main__ import main

    assert main([str(tmp_path), "--patients", "120", "--seed", "3", "--child-share", "0"]) == 0
    digest = hashlib.sha256(
        (tmp_path / "feed.hl7").read_bytes() + (tmp_path / "documents.jsonl").read_bytes()
    ).hexdigest()
    assert digest == "49158d64931453ae6e09dd58913e86a5811f4741d7c0e561a876a6f47ea7ebde"
