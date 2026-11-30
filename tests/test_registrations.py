"""Identity noise in everything a patient's other holders send (issue 19): histology and
cultures under the laboratory's registration, imaging reports, letters and discharge
summaries under the sender's own; a name in a different order; people with one name."""

from __future__ import annotations

import json
import random
import sqlite3
from collections import Counter
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.documents import patient_named
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.hl7 import (
    authority,
    encode_episode,
    encode_imaging,
    encode_letter,
)
from synthetichealthdata.cohort.identity import (
    KINDS,
    SENDER_KINDS,
    addressed,
    elsewhere,
    misname,
    registrations,
    senders,
    sent_under,
)
from synthetichealthdata.cohort.model import PatientRecord, Person, Registration
from synthetichealthdata.cohort.simulate import CohortSpec, draw_cohort, name_pool, parameters

NOISY = CohortSpec(seed=4, patients=3000, identity_noise=1.0, child_share=0.0)
SWAPPED = "name order: family and given names in each other's place"
OLD_HOME = ("1 Old Road", "Oldtown", "NSW", "2000")


@pytest.fixture(scope="module")
def noisy():  # type: ignore[no-untyped-def]
    return draw_cohort(NOISY)


def _person(family: str = "Nguyen", given: str = "Thi", middle: str | None = None) -> Person:
    return Person(
        id="SHD000001",
        family=family,
        given=given,
        sex="female",
        birth_date=date(1960, 3, 7),
        ihi="8003608166690503",
        medicare="29501234511",
        street="1 High Street",
        suburb="Newtown",
        state="NSW",
        postcode="2042",
        middle=middle,
    )


def _held(person: Person, kind: str = "laboratory", **changes: object) -> Registration:
    base = Registration(
        kind=kind,
        holder="Synthetic Pathology",
        id="12345674",
        family=person.family,
        given=person.given,
        middle=person.middle,
        sex=person.sex,
        birth=person.birth_text,
        ihi=person.ihi,
        medicare=person.medicare,
        street=person.street,
        suburb=person.suburb,
        state=person.state,
        postcode=person.postcode,
    )
    return replace(base, **changes)  # type: ignore[arg-type]


def _cfg(**changes: object) -> dict[str, object]:
    return {**parameters()["identity"], **changes}


def _pid_of(message: str) -> list[str]:
    return next(s for s in message.split("\r") if s.startswith("PID|")).split("|")


def _says(pid: list[str], x: Registration) -> None:
    """The PID is this registration: its number, its name, its date of birth and sex."""
    assert pid[3].split("~")[0] == f"{x.id}^^^{authority(x.holder)}^MR"
    assert (f"{x.ihi}^^^AUSHIC^NI" in pid[3]) == bool(x.ihi)
    assert (f"{x.medicare}^^^AUSHIC^MC" in pid[3]) == bool(x.medicare)
    assert pid[7] == x.birth.replace("-", "")
    assert pid[8] == ("F" if x.sex == "female" else "M")


# A name in a different order.


def test_a_registration_may_hold_the_names_in_each_others_place() -> None:
    person = _person()
    always = _cfg(names_swapped=1.0)
    swapped = misname(random.Random(1), _held(person), person, 1.0, always)
    assert (swapped.family, swapped.given) == ("Thi", "Nguyen")
    assert swapped.differences == (SWAPPED,)
    # Nothing else moved.
    assert replace(swapped, family="Nguyen", given="Thi", differences=()) == _held(person)
    # A holder that writes family names in capitals writes what is in that field so, and
    # the family name, now in the other field, as it is written elsewhere.
    capitals = _held(person, family="NGUYEN", differences=("family: in capitals",))
    swapped = misname(random.Random(1), capitals, person, 1.0, always)
    assert (swapped.family, swapped.given) == ("THI", "Nguyen")
    assert swapped.differences == ("family: in capitals", SWAPPED)
    # A family name that was already wrong is known only in capitals.
    wrong = _held(person, family="NGUYAN", differences=("family: in capitals", "family: misspelt"))
    assert misname(random.Random(1), wrong, person, 1.0, always).given == "Nguyan"


def test_names_are_not_swapped_where_it_would_not_show_or_was_never_typed() -> None:
    always = _cfg(names_swapped=1.0)
    same = _person(family="James", given="James")
    assert misname(random.Random(1), _held(same), same, 1.0, always) == _held(same)
    person = _person()
    placeholder = _held(person, kind="unidentified", family="UNKNOWN", given="UNKNOWN FEMALE")
    assert misname(random.Random(1), placeholder, person, 1.0, always) == placeholder
    never = _cfg(names_swapped=0.0)
    assert misname(random.Random(1), _held(person), person, 1.0, never) == _held(person)


def test_names_are_swapped_at_the_rate_of_the_knob() -> None:
    person = _person()
    cfg = _cfg(names_swapped=0.2)
    swapped = sum(
        SWAPPED in misname(random.Random(k), _held(person), person, 1.0, cfg).differences
        for k in range(2000)
    )
    assert swapped / 2000 == pytest.approx(0.2, abs=0.03)
    # The rate follows the noise, as every rate of [identity] does.
    half = sum(
        SWAPPED in misname(random.Random(k), _held(person), person, 0.5, cfg).differences
        for k in range(2000)
    )
    assert half / 2000 == pytest.approx(0.1, abs=0.03)


# People with one name.


def test_one_name_is_held_as_the_convention_says_or_in_one_of_two_other_ways() -> None:
    person = _person(family="Sukarno", given="")
    rule = parameters()["identity"]["single_name"]
    kept = _cfg(single_name={**rule, "held_differently": 0.0})
    assert misname(random.Random(1), _held(person), person, 1.0, kept) == _held(person)

    repeated = _cfg(single_name={**rule, "held_differently": 1.0, "ways": {"repeated": 1.0}})
    x = misname(random.Random(1), _held(person), person, 1.0, repeated)
    assert (x.family, x.given) == ("Sukarno", "Sukarno")
    assert x.differences == ("given: the only name repeated",)

    as_given = _cfg(single_name={**rule, "held_differently": 1.0, "ways": {"as_given": 1.0}})
    x = misname(random.Random(1), _held(person), person, 1.0, as_given)
    assert (x.family, x.given) == (rule["family_placeholder"], "Sukarno")
    assert x.differences == ("family: a placeholder", "given: the only name")
    # In capitals at a holder that writes family names so: the given name is not.
    capitals = _held(person, family="SUKARNO", differences=("family: in capitals",))
    x = misname(random.Random(1), capitals, person, 1.0, repeated)
    assert (x.family, x.given) == ("SUKARNO", "Sukarno")
    # A person with one name has no order to get wrong.
    swapping = _cfg(names_swapped=1.0, single_name={**rule, "held_differently": 0.0})
    assert misname(random.Random(1), _held(person), person, 1.0, swapping) == _held(person)

    both = _cfg(single_name={**rule, "held_differently": 1.0})
    ways = Counter(
        misname(random.Random(k), _held(person), person, 1.0, both).differences[-1]
        for k in range(400)
    )
    assert set(ways) == {"given: the only name repeated", "given: the only name"}
    assert min(ways.values()) > 100


def test_a_person_with_one_name_can_be_registered_like_anyone_else() -> None:
    """Every difference a registration can have is drawn for a person with no given name,
    and none of them leaves a difference that says nothing or a name that is empty."""
    person = _person(family="Sukarno", given="")
    cfg = parameters()["identity"]
    seen: Counter[str] = Counter()
    for k in range(600):
        found = registrations(
            random.Random(k),
            person,
            1,
            "Synthetic Practice",
            "Synthetic Pathology",
            "12345674",
            "SHD000001D",
            8.0,  # far more noise than a cohort has, so every branch is taken
            cfg,
            name_pool()[2],
            OLD_HOME,
            date(2023, 11, 1),
            date(2026, 11, 1),
        )
        for x in found:
            assert x.family and x.given == "" and x.middle is None
            assert len(set(x.differences)) == len(x.differences)
            assert (x.family.upper() != "SUKARNO") == any(
                d in ("family: misspelt", "family: former name") for d in x.differences
            )
            if x.kind == "duplicate":
                assert x.differences
            seen.update(x.differences)
    assert not any(d.startswith(("given:", "middle:")) for d in seen)
    assert seen["family: misspelt"] > 50


def test_a_few_patients_have_one_name_and_only_with_noise(noisy) -> None:  # type: ignore[no-untyped-def]
    rule = parameters()["identity"]["single_name"]
    clean = draw_cohort(CohortSpec(seed=4, patients=3000, child_share=0.0))
    assert all(r.person.given for r in clean)
    single = [(a, b) for a, b in zip(clean, noisy, strict=True) if not b.person.given]
    assert len(single) / len(noisy) == pytest.approx(rule["share"], abs=0.003)
    assert single
    alone = 0
    for a, b in single:
        p = b.person
        # The convention: the one name is the family name, and the given name is blank.
        # It is the name they were given, which the clean record holds as their given name.
        assert (p.family, p.given, p.middle) == (a.person.given, "", None)
        # Nobody shares it as a family name: no twin, no parent or child, no next of kin.
        assert p.relative_of is None and p.preferred_name != ""
        assert not any(r.person.relative_of == p.id for r in noisy)
        if p.next_of_kin is not None:
            assert p.next_of_kin.family != p.family
        for x in b.registrations:
            if x.kind == "unidentified":
                continue
            said = " ".join(x.differences)
            assert (x.given != "") == ("given: the only name" in said)
            assert (x.family == rule["family_placeholder"]) == ("family: a placeholder" in said)
        # PID-5 of a person held under one name is that name alone, with no empty given
        # name after it.
        for e in b.episodes:
            x = b.registrations[e.registration]
            pid = _pid_of(encode_episode(b, e))
            assert pid[5] and ("^" in pid[5]) == bool(x.given)
            alone += not x.given
    assert alone > 5
    # Everyone else is who they were.
    for a, b in zip(clean, noisy, strict=True):
        if b.person.given:
            assert (a.person.family, a.person.given) == (b.person.family, b.person.given)


def test_everything_written_copes_with_one_name(tmp_path: Path) -> None:
    """A cohort with far more one-name people than there are, written whole: the messages,
    the documents, the files and the database."""
    spec = CohortSpec(seed=4, patients=400, identity_noise=40.0, child_share=0.0)
    records = draw_cohort(spec)
    single = [r for r in records if not r.person.given]
    assert len(single) > 20
    write_cohort(records, spec, tmp_path, letters_hl7=True)
    held: Counter[bool] = Counter()
    for r in single:
        for d in r.documents:
            if d.kind not in ("specialist_letter", "discharge_summary"):
                continue
            assert d.registration is not None
            x = r.registrations[d.registration]
            # One name is written once, with no gap where the other would be.
            name = " ".join(n for n in (x.given, x.family) if n)
            line = "Re" if d.kind == "specialist_letter" else "Patient"
            assert f"{line}: {name}, DOB " in d.text, d.id
            if d.kind == "specialist_letter":
                assert f"Thank you for referring {x.given or x.family}, whom" in d.text
            held[bool(x.given)] += 1
            pid = _pid_of(encode_letter(r, d))
            assert pid[5] and not pid[5].startswith("^") and "^^" not in pid[5]
    assert sum(held.values()) > 5
    db = sqlite3.connect(f"file:{tmp_path / 'cohort.sqlite'}?mode=ro", uri=True)
    rows = db.execute("SELECT id, family FROM patient WHERE given = ''").fetchall()
    assert sorted(rows) == sorted((r.person.id, r.person.family) for r in single)
    context = [json.loads(line) for line in (tmp_path / "context.jsonl").read_text().splitlines()]
    assert sum(c["patient"]["given"] == "" for c in context) == len(single)
    feed = (tmp_path / "feed.hl7").read_bytes() + (tmp_path / "letters.hl7").read_bytes()
    assert feed.isascii()


# The other holders' registrations, and what is sent under them.


def test_each_sender_holds_the_patient_in_its_own_way() -> None:
    person = _person(middle="Mai")
    cfg = parameters()["identity"]
    assert senders("NSW") == (
        ("imaging", "Synthetic Imaging NSW"),
        ("clinic", "Synthetic Heart Clinic NSW"),
        ("clinic", "Synthetic Renal Clinic NSW"),
        ("clinic", "Synthetic Diabetes Centre NSW"),
        ("hospital", "Synthetic General Hospital NSW"),
    )
    assert set(SENDER_KINDS) == {"laboratory", "imaging", "clinic", "hospital"}
    assert set(KINDS) == {*SENDER_KINDS, "duplicate", "unidentified"}
    seen: Counter[str] = Counter()
    for k in range(400):
        x = elsewhere(
            random.Random(k),
            person,
            "imaging",
            "Synthetic Imaging NSW",
            "12345674",
            0,
            1.0,
            cfg,
            name_pool()[2],
            OLD_HOME,
        )
        assert (x.kind, x.holder, x.id) == ("imaging", "Synthetic Imaging NSW", "12345674")
        assert (x.valid_from, x.valid_to) == (None, None)
        seen.update(x.differences)
        assert (x.street == "1 Old Road") == ("address: a former one" in x.differences)
        assert (x.ihi is None) == ("IHI: not held" in x.differences)
    # The same kinds of difference as a laboratory's registration has, at the same rates.
    assert seen["IHI: not held"] / 400 == pytest.approx(1 - cfg["laboratory"]["ihi"], abs=0.08)
    assert seen["middle: missing"] and seen["address: a former one"] and seen["given: misspelt"]
    # With no noise the differences that are errors are not made.
    quiet = elsewhere(
        random.Random(1), person, "clinic", "X", "1", 0, 0.0, cfg, name_pool()[2], OLD_HOME
    )
    assert not any(d.startswith(("given:", "family: m", "address:")) for d in quiet.differences)


def _record(person: Person, *held: Registration) -> PatientRecord:
    gp = draw_cohort(CohortSpec(seed=4, patients=1, child_share=0.0))[0].gp
    return PatientRecord(
        person=person,
        gp=gp,
        laboratory="Synthetic Pathology",
        conditions=(),
        medications=(),
        ckd_stage=None,
        registrations=held,
    )


def test_a_heading_names_the_patient_as_the_sender_holds_them() -> None:
    day = date(2025, 6, 1)
    clinic = "Synthetic Renal Clinic NSW"
    person = _person()
    # With no registration it is the practice's record.
    assert patient_named(_record(person), clinic, day) == ("Thi Nguyen, DOB 07/03/1960", "Thi")
    held = _held(person, kind="clinic", holder=clinic, family="NGUYEN", given="Tee")
    other = _held(person, kind="imaging", holder="Synthetic Imaging NSW", given="Other")
    record = _record(person, other, held)
    assert patient_named(record, clinic, day) == ("Tee NGUYEN, DOB 07/03/1960", "Tee")
    # A date of birth known only to the year is not given a day and a month.
    year = replace(held, birth="1961")
    assert patient_named(_record(person, year), clinic, day)[0] == "Tee NGUYEN, DOB 1961"
    unsure = replace(person, birth_date=date(1960, 1, 1), birth_precision="year")
    assert patient_named(_record(unsure), clinic, day)[0] == "Thi Nguyen, DOB 1960"
    # One name is written once, and is what the writer calls them.
    single = _person(family="Sukarno", given="")
    assert patient_named(_record(single), clinic, day) == ("Sukarno, DOB 07/03/1960", "Sukarno")
    twice = _held(single, kind="clinic", holder=clinic, given="Sukarno")
    assert patient_named(_record(single, twice), clinic, day) == (
        "Sukarno Sukarno, DOB 07/03/1960",
        "Sukarno",
    )


def test_a_holder_sends_under_its_latest_registration_of_the_day() -> None:
    person = _person()
    first = _held(person, valid_from=date(2024, 1, 1))
    second = _held(person, id="22222226", valid_from=date(2025, 6, 1))
    chart = _held(person, kind="duplicate", holder="Synthetic Practice", id="SHD000001D")
    unknown = _held(
        person,
        kind="unidentified",
        holder="Synthetic General Hospital NSW",
        valid_from=date(2025, 2, 1),
        valid_to=date(2025, 2, 2),
    )
    hospital = _held(
        person,
        kind="hospital",
        holder="Synthetic General Hospital NSW",
        valid_from=date(2025, 2, 2),
    )
    imaging = _held(person, kind="imaging", holder="Synthetic Imaging NSW")
    record = _record(person, first, second, chart, unknown, imaging, hospital)
    lab = "Synthetic Pathology"
    assert sent_under(record, lab, date(2023, 12, 31)) is None
    assert sent_under(record, lab, date(2024, 1, 1)) == 0
    assert sent_under(record, lab, date(2025, 5, 31)) == 0
    assert sent_under(record, lab, date(2025, 6, 1)) == 1
    # A second chart is not what the practice sends under, nor a placeholder the hospital.
    assert sent_under(record, "Synthetic Practice", date(2025, 6, 1)) is None
    assert sent_under(record, "Synthetic General Hospital NSW", date(2025, 2, 1)) is None
    assert sent_under(record, "Synthetic General Hospital NSW", date(2025, 2, 9)) == 5
    # A registration with no first day is held on any day.
    assert sent_under(record, "Synthetic Imaging NSW", date(2020, 1, 1)) == 4
    assert sent_under(record, "Synthetic Renal Clinic NSW", date(2025, 1, 1)) is None


def test_registrations_nothing_was_sent_under_are_dropped() -> None:
    noisy = draw_cohort(CohortSpec(seed=4, patients=60, identity_noise=1.0, child_share=0.0))
    r = next(x for x in noisy if any(d.kind == "imaging_report" for d in x.documents))
    person = r.person
    unused = _held(person, kind="clinic", holder="Synthetic Nowhere Clinic")
    # Put an unused registration before the others, and send every document again.
    before = replace(
        r,
        registrations=(unused, *r.registrations),
        documents=tuple(replace(d, registration=None) for d in r.documents),
        episodes=tuple(
            replace(e, registration=None if e.registration is None else e.registration + 1)
            for e in r.episodes
        ),
    )
    after = addressed(before)
    assert after.registrations == r.registrations
    assert [d.registration for d in after.documents] == [d.registration for d in r.documents]
    assert [e.registration for e in after.episodes] == [e.registration for e in r.episodes]
    # Without registrations nothing is done.
    clean = draw_cohort(CohortSpec(seed=4, patients=5, child_share=0.0))
    assert all(addressed(c) is c for c in clean)


def test_every_document_is_sent_under_its_senders_registration(noisy) -> None:  # type: ignore[no-untyped-def]
    kinds: Counter[tuple[str, str]] = Counter()
    for r in noisy:
        p = r.person
        for d in r.documents:
            if d.kind == "progress_note":
                assert d.registration is None  # the practice's own record
                continue
            assert d.registration is not None, d.id
            x = r.registrations[d.registration]
            kinds[d.kind, x.kind] += 1
            assert x.holder == d.author.practice and x.kind in SENDER_KINDS
            encode = (
                encode_letter
                if d.kind in ("specialist_letter", "discharge_summary")
                else (encode_imaging)
            )
            for strict in (False, True):
                pid = _pid_of(encode(r, d, strict))
                _says(pid, x)
                assert p.id not in pid[3]
    assert set(kinds) == {
        ("pathology_report", "laboratory"),
        ("imaging_report", "imaging"),
        ("imaging_report", "clinic"),  # an echocardiogram, which the heart clinic reports
        ("specialist_letter", "clinic"),
        ("discharge_summary", "hospital"),
    }
    assert min(kinds.values()) > 20


def test_histology_and_cultures_carry_the_laboratorys_registration_of_the_day(noisy) -> None:  # type: ignore[no-untyped-def]
    later = 0
    for r in noisy:
        labs = [(k, x) for k, x in enumerate(r.registrations) if x.kind == "laboratory"]
        for d in r.documents:
            if d.kind != "pathology_report":
                continue
            collected = date.fromisoformat(d.facts["collected"])
            k = max(k for k, x in labs if x.valid_from <= collected)
            assert d.registration == k
            later += k != labs[0][0]
            # As a collection of the same day is.
            same_day = [e for e in r.episodes if e.collected.date() == collected]
            assert all(e.registration == k for e in same_day)
    assert later > 3  # some arrive under the laboratory's second number


def test_a_senders_registration_begins_with_its_first_message(noisy) -> None:  # type: ignore[no-untyped-def]
    hospitals = 0
    for r in noisy:
        p = r.person
        order = [x.kind for x in r.registrations]
        # The registrations there were before keep their places: the laboratory's, a second
        # chart, a hospital's placeholder; then the senders'.
        rank = {"laboratory": 0, "duplicate": 1, "unidentified": 2}
        assert order == sorted(order, key=lambda kind: rank.get(kind, 3))
        assert len({(x.holder, x.id) for x in r.registrations}) == len(r.registrations)
        for k, x in enumerate(r.registrations):
            sent = [d for d in r.documents if d.registration == k]
            if x.kind in ("imaging", "clinic"):
                assert sent and x.valid_from == min(d.written.date() for d in sent)
                assert x.valid_to is None and ids.luhn_valid(x.id) and x.id != p.id
            if x.kind == "hospital":
                hospitals += 1
                [a] = r.admissions
                unknown = [y for y in r.registrations if y.kind == "unidentified"]
                # The hospital's own record of them begins when it knew who they were.
                assert x.valid_from == (unknown[0].valid_to if unknown else a.admitted)
                assert x.holder == f"Synthetic General Hospital {p.state}"
                assert all(d.kind == "discharge_summary" for d in sent)
        assert any(x.kind == "hospital" for x in r.registrations) == bool(r.admissions)
    assert hospitals > 50


def test_a_letter_names_the_patient_as_its_sender_holds_them(noisy) -> None:  # type: ignore[no-untyped-def]
    differs = 0
    for r in noisy:
        for d in r.documents:
            if d.kind not in ("specialist_letter", "discharge_summary"):
                continue
            x = r.registrations[d.registration]
            name = " ".join(n for n in (x.given, x.family) if n)
            born = date.fromisoformat(x.birth).strftime("%d/%m/%Y") if len(x.birth) > 4 else x.birth
            line = "Re" if d.kind == "specialist_letter" else "Patient"
            assert f"{line}: {name}, DOB {born}\n" in d.text, d.id
            differs += (x.given, x.family) != (r.person.given, r.person.family)
    assert differs > 50


def test_names_in_a_different_order_are_in_the_cohort(noisy) -> None:  # type: ignore[no-untyped-def]
    rate = parameters()["identity"]["names_swapped"]
    held = [(r.person, x) for r in noisy for x in r.registrations if x.kind != "unidentified"]
    swapped = [(p, x) for p, x in held if SWAPPED in x.differences]
    assert len(swapped) / len(held) == pytest.approx(rate, abs=0.006)
    assert len({x.kind for _, x in swapped}) > 2
    for p, x in swapped:
        said = " ".join(x.differences)
        # Put back, the names are the person's unless the registration says otherwise.
        assert (x.family.upper() != p.given.upper()) == ("given:" in said)
        assert (x.given.upper() != p.family.upper()) == any(
            f"family: {how}" in said for how in ("misspelt", "former")
        )


def test_the_manifest_counts_every_kind_of_registration(tmp_path: Path) -> None:
    spec = CohortSpec(seed=4, patients=400, identity_noise=1.0, child_share=0.0)
    manifest = write_cohort(draw_cohort(spec), spec, tmp_path)
    assert set(manifest["registrations"]) == set(KINDS)
    db = sqlite3.connect(f"file:{tmp_path / 'cohort.sqlite'}?mode=ro", uri=True)
    kinds = dict(db.execute("SELECT kind, count(*) FROM registration GROUP BY kind"))
    assert kinds == manifest["registrations"]
    # Without noise every kind is counted, at none.
    clean = CohortSpec(seed=4, patients=20, child_share=0.0)
    manifest = write_cohort(draw_cohort(clean), clean, tmp_path / "clean")
    assert manifest["registrations"] == dict.fromkeys(KINDS, 0)


def test_the_database_says_which_registration_each_document_was_sent_under(
    tmp_path: Path,
) -> None:
    spec = CohortSpec(seed=4, patients=400, identity_noise=1.0, child_share=0.0)
    write_cohort(draw_cohort(spec), spec, tmp_path, letters_hl7=True)
    db = sqlite3.connect(f"file:{tmp_path / 'cohort.sqlite'}?mode=ro", uri=True)
    for table in ("message", "letter_message"):
        rows = db.execute(
            "SELECT d.id, d.patient_id, g.person_id, g.id, g.hl7, m.hl7 FROM document d "
            "JOIN registration g ON g.patient_id = d.patient_id AND g.n = d.registration_n "
            f"JOIN {table} m ON m.document_id = d.id"
        ).fetchall()
        sent = db.execute(f"SELECT count(*) FROM {table} WHERE document_id IS NOT NULL")
        assert len(rows) == sent.fetchone()[0] > 20
        for _, patient_id, person_id, number, hl7, message in rows:
            assert person_id == patient_id
            pid = _pid_of(message.decode("ascii"))
            assert pid[3].startswith(f"{number}^^^{hl7}") and patient_id not in pid[3]
    notes = db.execute(
        "SELECT count(*), count(registration_n) FROM document WHERE kind = 'progress_note'"
    ).fetchone()
    assert notes[0] > 0 and notes[1] == 0
    documents = [
        json.loads(line) for line in (tmp_path / "documents.jsonl").read_text().splitlines()
    ]
    in_db = dict(db.execute("SELECT id, registration_n FROM document"))
    assert {d["id"]: d["registration"] for d in documents} == in_db
    # Without noise the column is there, and empty.
    clean = CohortSpec(seed=4, patients=20, child_share=0.0)
    write_cohort(draw_cohort(clean), clean, tmp_path / "clean")
    db = sqlite3.connect(f"file:{tmp_path / 'clean' / 'cohort.sqlite'}?mode=ro", uri=True)
    assert db.execute("SELECT count(*), count(registration_n) FROM document").fetchone()[1] == 0


def test_without_noise_every_document_carries_the_practices_record() -> None:
    for r in draw_cohort(CohortSpec(seed=4, patients=400, child_share=0.0)):
        p = r.person
        assert not r.registrations
        for d in r.documents:
            assert d.registration is None
            if d.kind == "progress_note":
                continue
            letter = d.kind in ("specialist_letter", "discharge_summary")
            pid = _pid_of((encode_letter if letter else encode_imaging)(r, d))
            assert pid[3].startswith(f"{p.id}^^^SHDSYN^MR~{p.ihi}^^^AUSHIC^NI~{p.medicare}^^^")
            if letter:
                born = p.birth_date.strftime("%d/%m/%Y")
                assert f": {p.given} {p.family}, DOB {born}\n" in d.text


def test_a_name_moved_to_the_given_field_takes_what_differs_about_it_along() -> None:
    """Found in review: a one-name person held as a given name beside a placeholder kept
    "family: in capitals" and "family: misspelt", though the family field held only "-" and
    the misspelling was in the given field."""
    import random
    from dataclasses import replace

    from synthetichealthdata.cohort.identity import misname
    from synthetichealthdata.cohort.simulate import CohortSpec, draw_patient, parameters

    cfg = parameters()["identity"]
    forced = {**cfg, "single_name": {**cfg["single_name"], "held_differently": 1.0,
                                     "ways": {"as_given": 1.0}}}  # fmt: skip
    person = replace(draw_patient(CohortSpec(seed=1, patients=5, child_share=0.0), 1)[0].person,
                     family="Henry", given="", middle=None)  # fmt: skip
    record = draw_patient(CohortSpec(seed=1, patients=5, identity_noise=1.0, child_share=0.0), 1)[0]
    held = replace(
        record.registrations[0],
        family="HENJY",
        given="",
        differences=("family: in capitals", "family: misspelt", "ihi: not held"),
    )
    out = misname(random.Random(1), held, person, 1.0, forced)
    assert (out.family, out.given) == (cfg["single_name"]["family_placeholder"], "Henjy")
    assert out.differences == (
        "given: misspelt",
        "ihi: not held",
        "family: a placeholder",
        "given: the only name",
    )


def test_a_middle_name_is_not_both_missing_and_an_initial() -> None:
    """Found in review, in older code: a second registration that left the middle name out
    and then had an initial put there said both."""
    from synthetichealthdata.cohort.simulate import CohortSpec, draw_cohort

    seen = 0
    for record in draw_cohort(
        CohortSpec(seed=1, patients=1500, identity_noise=1.0, child_share=0.0)
    ):
        for x in record.registrations:
            if "middle: an initial added" in x.differences:
                seen += 1
                assert x.middle and "middle: missing" not in x.differences
            if "middle: missing" in x.differences:
                assert not x.middle
    assert seen > 5
