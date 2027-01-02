"""Identity noise with the truth kept (issue 19), against [identity] in cohort.toml."""

from __future__ import annotations

import random
import sqlite3
from collections import Counter
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.hl7 import authority, encode_episode
from synthetichealthdata.cohort.identity import misdate, misnumber, mistype
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec, parameters

CLEAN = CohortSpec(seed=4, patients=400, child_share=0.0)
NOISY = CohortSpec(seed=4, patients=3000, identity_noise=1.0, child_share=0.0)


@pytest.fixture(scope="module")
def noisy():  # type: ignore[no-untyped-def]
    return draw_cohort(NOISY)


def _pid(record, episode) -> list[str]:  # type: ignore[no-untyped-def]
    return encode_episode(record, episode).split("\r")[1].split("|")


def test_errors_are_the_kinds_real_records_have() -> None:
    rng = random.Random(1)
    kinds = parameters()["identity"]["typing_errors"]
    assert sum(kinds.values()) == pytest.approx(1.0)
    for word in ("Nguyen", "Smith", "Papadopoulos", "Li"):
        for _ in range(200):
            wrong = mistype(rng, word, kinds)
            assert wrong != word and abs(len(wrong) - len(word)) <= 2 and wrong[0] == word[0]
    born = date(1950, 3, 7)
    seen = {misdate(rng, born) for _ in range(300)}
    assert born not in seen and date(1950, 7, 3) in seen  # day and month swapped
    assert all(abs((d - born).days) < 400 for d in seen)
    for _ in range(200):
        wrong = misnumber(rng, "47925056034")
        assert wrong != "47925056034" and len(wrong) == 11 and wrong.isdigit()


def test_without_noise_every_identity_is_clean_and_complete() -> None:
    for r in draw_cohort(CLEAN):
        p = r.person
        assert not r.registrations and all(e.registration is None for e in r.episodes)
        assert p.medicare and p.ihi and p.birth_precision == "day"
        if r.episodes:
            pid = _pid(r, r.episodes[0])
            assert pid[3].startswith(f"{p.id}^^^SHDSYN^MR~{p.ihi}^^^AUSHIC^NI~{p.medicare}^^^")
            assert pid[7] == p.birth_date.strftime("%Y%m%d")


def _measured(record, but=()) -> list[tuple[str, float]]:  # type: ignore[no-untyped-def]
    """Every value measured for a patient, in order, but for the analytes named."""
    return [
        (r.analyte, r.value)
        for e in record.episodes
        for panel in e.panels
        for r in panel.results
        if r.analyte not in but
    ]


def _same_person(a, b) -> None:  # type: ignore[no-untyped-def]
    """Assert that `b`, drawn with noise, is the patient `a` drawn without it.

    Two things may differ where the practice holds an imprecise date of birth, because the
    laboratory has that date too. The eGFR, which it calculates from the creatinine and the
    age it believes, and what follows from it: the reference intervals of that age, and
    whether stage 5 kidney disease is on record. Nothing measured may differ (issue 45)."""
    named = (
        (b.person.family, b.person.given) if b.person.given else (a.person.family, b.person.family)
    )
    assert (a.person.family, a.person.given, a.person.sex) == (*named, b.person.sex)
    assert a.medications == b.medications and a.allergies == b.allergies
    if a.person.birth_date == b.person.birth_date:
        assert a.conditions == b.conditions
        assert [e.panels for e in a.episodes] == [e.panels for e in b.episodes]
        return
    assert [c for c in a.conditions if c.concept != "esrf"] == [
        c for c in b.conditions if c.concept != "esrf"
    ]
    assert _measured(a, but=("egfr",)) == _measured(b, but=("egfr",))
    for x, y in zip(a.episodes, b.episodes, strict=True):
        day = x.collected.date()
        # On a day the recorded date gives the patient's real age, the report is the same.
        if b.person.recorded_age_on(day) == a.person.age_on(day):
            assert x.panels == y.panels


def test_noise_leaves_the_practice_record_the_same_person(noisy) -> None:  # type: ignore[no-untyped-def]
    """The patients, their conditions, medicines and results do not depend on the noise.
    One thing about who they are does: with noise a few have only one name, the name they
    were given, which the practice records as the family name (tests/test_registrations.py)."""
    clean = draw_cohort(CohortSpec(seed=4, patients=300, child_share=0.0))
    for a, b in zip(clean, noisy[:300], strict=True):
        _same_person(a, b)


def test_a_person_has_their_real_age_whatever_date_is_recorded() -> None:
    """A date of birth known to the year only is recorded as 1 January. The person is as old
    as they are; the recorded date gives the age a laboratory calculates with."""
    person = draw_cohort(CohortSpec(seed=4, patients=1, child_share=0.0))[0].person
    born = date(1956, 8, 29)
    person = replace(person, birth_date=born)
    recorded = replace(
        person, birth_date=date(1956, 1, 1), birth_precision="year", true_birth_date=born
    )
    day = date(2024, 2, 10)  # between 1 January and the birthday
    assert person.age_on(day) == person.recorded_age_on(day) == 67
    assert recorded.age_on(day) == 67
    assert recorded.recorded_age_on(day) == 68


def test_an_imprecise_date_of_birth_changes_no_measurement() -> None:
    """Issue 45: the creatinine followed the recorded date of birth, so it moved with the
    noise. The noise is turned up forty times here so that about a quarter of the patients
    have an imprecise date, enough to say something."""
    spec = CohortSpec(seed=4, patients=300, child_share=0.0)
    clean = draw_cohort(spec)
    noisy = draw_cohort(replace(spec, identity_noise=40.0))
    imprecise = 0
    egfr_moved = 0
    for a, b in zip(clean, noisy, strict=True):
        _same_person(a, b)
        # Two cohorts of one size have the same practices, so the visits can be compared too.
        assert a.admissions == b.admissions and a.encounters == b.encounters
        assert a.observations == b.observations
        if b.person.birth_precision != "day":
            imprecise += 1
            assert b.person.true_birth_date == a.person.birth_date
            egfr_moved += _measured(a) != _measured(b)
        else:
            assert b.person.true_birth_date is None
    assert imprecise >= 40
    # The laboratory calculates the eGFR with the age it has, so some do move.
    assert egfr_moved >= 5


def test_incomplete_facts_follow_their_rates(noisy) -> None:  # type: ignore[no-untyped-def]
    cfg = parameters()["identity"]
    n = len(noisy)
    assert sum(r.person.medicare is None for r in noisy) / n == pytest.approx(
        cfg["no_medicare"], abs=0.012
    )
    assert sum(r.person.ihi is None for r in noisy) / n == pytest.approx(
        cfg["no_ihi_at_practice"], abs=0.025
    )
    assert sum(bool(r.person.middle) for r in noisy) / n == pytest.approx(
        cfg["middle_name"], abs=0.04
    )
    precision = Counter(r.person.birth_precision for r in noisy)
    assert 0 < precision["year"] + precision["default"] < 0.02 * n
    for r in noisy:
        p = r.person
        if p.birth_precision == "year":
            assert p.birth_text == str(p.birth_date.year)
            if r.episodes and r.episodes[0].registration is None:
                assert _pid(r, r.episodes[0])[7] == p.birth_text
        if p.birth_precision == "default":
            assert p.birth_date.strftime("%m-%d") in cfg["default_days"]


def test_each_registration_says_how_it_differs(noisy) -> None:  # type: ignore[no-untyped-def]
    cfg = parameters()["identity"]
    n = len(noisy)
    second = duplicate = 0
    for r in noisy:
        p = r.person
        labs = [x for x in r.registrations if x.kind == "laboratory"]
        assert labs and labs[0].holder == r.laboratory and labs[0].valid_from is not None
        second += len(labs) > 1
        duplicate += any(x.kind == "duplicate" for x in r.registrations)
        for x in r.registrations:
            said = " ".join(x.differences)
            # What is said to differ does, and what is not said to differ does not. Names
            # held in each other's place are put back first, and are then compared in
            # capitals, as a family name is.
            family, given = x.family, x.given
            if "name order:" in said:
                family, given = given.upper(), family.upper()
                assert (given != p.given.upper()) == ("given:" in said), (p.id, x)
            else:
                assert (given != p.given) == ("given:" in said), (p.id, x)
            # Capitals are compared in capitals: a dotless i has no lower-case way back.
            assert (family.upper() != p.family.upper()) == any(
                f"family: {how}" in said
                for how in ("misspelt", "former", "not known", "a placeholder")
            )
            if "family: in capitals" in said:
                assert x.family == x.family.upper()
            assert (x.birth != p.birth_text) == ("birth date:" in said)
            assert (x.sex != p.sex) == ("sex:" in said)
            assert (x.middle != p.middle) == ("middle:" in said)
            if "Medicare number:" in said:
                assert x.medicare != p.medicare
            if "IHI:" in said:
                assert x.ihi is None and p.ihi
            if "identifiers:" in said:
                assert (x.medicare, x.ihi) == (None, None) != (p.medicare, p.ihi)
            if x.medicare != p.medicare:
                assert "Medicare number:" in said or "identifiers:" in said
            if x.ihi != p.ihi:
                assert "IHI:" in said or "identifiers:" in said
            assert ((x.street, x.postcode) != (p.street, p.postcode)) == ("address:" in said)
            if x.kind == "duplicate":
                assert x.holder == r.gp.practice and x.id == f"{p.id}D" and x.differences
    assert second / n == pytest.approx(cfg["duplicates"]["laboratory"], abs=0.015)
    assert duplicate / n == pytest.approx(cfg["duplicates"]["practice"], abs=0.015)
    kinds = Counter(d for r in noisy for x in r.registrations for d in x.differences)
    for wanted in (
        "given: misspelt",
        "family: former name",
        "birth date: mistyped",
        "Medicare number: mistyped",
        "Medicare number: expired card",
        "address: a former one",
        "IHI: not held",
    ):
        assert kinds[wanted] > 5, wanted


def test_a_message_carries_the_laboratorys_registration_of_the_day(noisy) -> None:  # type: ignore[no-untyped-def]
    changed = 0
    for r in noisy[:800]:
        labs = [(k, x) for k, x in enumerate(r.registrations) if x.kind == "laboratory"]
        for e in r.episodes:
            assert e.registration is not None
            x = r.registrations[e.registration]
            assert x.kind == "laboratory" and x.valid_from <= e.collected.date()
            later = [y for _, y in labs if y.valid_from > x.valid_from]
            assert all(y.valid_from > e.collected.date() for y in later)
            pid = _pid(r, e)
            assert pid[3].split("~")[0] == f"{x.id}^^^{authority(x.holder)}^MR"
            assert r.person.id not in pid[3]
            assert (f"{x.ihi}^^^AUSHIC^NI" in pid[3]) == bool(x.ihi)
            assert (f"{x.medicare}^^^AUSHIC^MC" in pid[3]) == bool(x.medicare)
            assert pid[7] == x.birth.replace("-", "")
            assert pid[8] == ("F" if x.sex == "female" else "M")
        changed += len({e.registration for e in r.episodes}) > 1
    assert changed > 10  # some patients' later results arrive under a second number


def test_relatives_look_alike_and_are_different_people() -> None:
    records = draw_cohort(CohortSpec(seed=4, patients=3000, child_share=0.0))
    by_id = {r.person.id: r for r in records}
    cfg = parameters()["identity"]["relatives"]
    found = Counter(r.person.relation for r in records)
    assert found["twin"] / len(records) == pytest.approx(cfg["twin"], abs=0.006)
    assert found["same_name"] / len(records) == pytest.approx(cfg["same_name"], abs=0.005)
    same_sex = 0
    for r in records:
        p = r.person
        if p.relation is None:
            assert p.relative_of is None
            continue
        other = by_id[p.relative_of].person
        assert other.relative_of is None and int(other.id[3:]) == int(p.id[3:]) - 1
        assert p.family == other.family and r.gp.practice == by_id[other.id].gp.practice
        assert (p.street, p.suburb, p.postcode) == (other.street, other.suburb, other.postcode)
        assert p.ihi != other.ihi
        if p.relation == "twin":
            assert p.birth_date == other.birth_date
            assert p.medicare[:10] == other.medicare[:10] and p.medicare[10] != other.medicare[10]
            assert ids.medicare_valid(p.medicare)
            same_sex += p.sex == other.sex
        else:
            assert p.given == other.given and p.sex == other.sex
            low, high = cfg["generation"]
            assert low <= abs(p.birth_date.year - other.birth_date.year) <= high + 1
            assert p.medicare[:10] != other.medicare[:10]
    assert 0.45 < same_sex / found["twin"] < 0.9


def test_the_database_holds_the_truth_beside_each_registration(tmp_path: Path) -> None:
    spec = CohortSpec(seed=4, patients=400, identity_noise=1.0, child_share=0.0)
    records = draw_cohort(spec)
    manifest = write_cohort(records, spec, tmp_path)
    assert manifest["registrations"]["laboratory"] >= 400
    assert manifest["registrations"]["duplicate"] > 5
    db = sqlite3.connect(f"file:{tmp_path / 'cohort.sqlite'}?mode=ro", uri=True)
    assert db.execute("SELECT count(*) FROM patient WHERE person_id != id").fetchone()[0] == 0
    rows = db.execute(
        "SELECT c.id, c.patient_id, g.person_id, g.id, g.hl7, m.hl7 FROM collection c "
        "JOIN registration g ON g.patient_id = c.patient_id AND g.n = c.registration_n "
        "JOIN message m ON m.collection_id = c.id"
    ).fetchall()
    assert len(rows) == manifest["collections"]
    for _, patient_id, person_id, number, hl7, message in rows:
        assert person_id == patient_id
        pid = message.decode("ascii").split("\r")[1]
        assert f"|{number}^^^{hl7}" in pid and patient_id not in pid
    kinds = dict(db.execute("SELECT kind, count(*) FROM registration GROUP BY kind"))
    assert kinds == manifest["registrations"]


def test_some_patients_arrive_at_hospital_unidentified_and_are_identified(noisy) -> None:  # type: ignore[no-untyped-def]
    """Issue 19: the unidentified patient who is identified later. The hospital's
    placeholder is a registration of the same person, which ends when they are identified."""
    rule = parameters()["identity"]["unidentified"]
    admitted = [r for r in noisy if r.admissions]
    found = [(r, x) for r in admitted for x in r.registrations if x.kind == "unidentified"]
    assert len(found) / len(admitted) == pytest.approx(rule["share_of_admissions"], abs=0.06)
    assert not any(
        x.kind == "unidentified" for r in noisy if not r.admissions for x in r.registrations
    )
    for r, x in found:
        [a] = r.admissions
        p = r.person
        assert x.holder == f"Synthetic General Hospital {p.state}"
        assert (x.family, x.given) == ("UNKNOWN", f"UNKNOWN {p.sex.upper()}")
        assert x.ihi is None and x.medicare is None and x.street == "" and x.middle is None
        # Only a year of birth, and that a guess.
        assert len(x.birth) == 4 and abs(int(x.birth) - p.birth_date.year) <= rule["year_out_by"]
        assert x.valid_from == a.admitted and x.valid_to is not None
        assert a.admitted <= x.valid_to <= a.discharged
        assert (x.valid_to - a.admitted).days <= rule["identified_within_days"]
        assert {"family: not known", "address: not known"} <= set(x.differences)
        assert ids.luhn_valid(x.id) and x.id != p.id
        # It comes after the laboratory's registrations and a second chart, so those keep
        # their places, and before the registrations of those who send documents.
        k = r.registrations.index(x)
        assert all(y.kind in ("laboratory", "duplicate") for y in r.registrations[:k])
        assert all(y.kind in ("imaging", "clinic", "hospital") for y in r.registrations[k + 1 :])
        # No message is sent under it. The discharge summary is written after the patient
        # was identified, and carries the hospital's own registration of them.
        assert all(
            e.registration is None or r.registrations[e.registration].kind == "laboratory"
            for e in r.episodes
        )
        assert all(d.registration != k for d in r.documents)
        own = next(y for y in r.registrations if y.kind == "hospital")
        assert own.holder == x.holder and own.id != x.id and own.valid_from == x.valid_to
        # The discharge summary says how the hospital first held the patient.
        summary = next(d for d in r.documents if d.kind == "discharge_summary")
        assert r.registrations[summary.registration] is own
        assert f"registered as UNKNOWN, {x.given} (hospital number {x.id})" in summary.text
        assert summary.facts["admission"]["arrived_as"] == {
            "family": "UNKNOWN",
            "given": x.given,
            "hospital_number": x.id,
            "identified": x.valid_to.isoformat(),
        }
    for r in admitted:
        if not any(x.kind == "unidentified" for x in r.registrations):
            summary = next((d for d in r.documents if d.kind == "discharge_summary"), None)
            if summary is not None:
                assert summary.facts["admission"]["arrived_as"] is None
                assert "UNKNOWN" not in summary.text


def test_clean_identities_have_no_placeholder() -> None:
    clean = draw_cohort(CohortSpec(seed=4, patients=1500, child_share=0.0))
    assert any(r.admissions for r in clean)
    assert not any(r.registrations for r in clean)
    summaries = [d for r in clean for d in r.documents if d.kind == "discharge_summary"]
    stays = [d for d in summaries if "emergency" not in d.facts]
    assert stays and all(d.facts["admission"]["arrived_as"] is None for d in stays)
