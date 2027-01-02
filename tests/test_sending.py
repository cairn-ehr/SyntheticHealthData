"""What each holder sends under its registration of a patient: the heading of a letter, the
PID of a message, and the registrations dropped because nothing was sent under them
(`cohort/sending.py`). The registrations themselves are tested in test_registrations.py."""

from __future__ import annotations

import json
import re
import sqlite3
from collections import Counter
from dataclasses import replace
from datetime import date
from pathlib import Path

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.hl7 import encode_imaging
from synthetichealthdata.cohort.hl7_letters import encode_letter
from synthetichealthdata.cohort.model import PatientRecord, Person, Registration
from synthetichealthdata.cohort.rendering import patient_named
from synthetichealthdata.cohort.sending import SENDER_KINDS, addressed, sent_under
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec
from tests.test_registrations import _held, _person, _pid_of, _says, noisy  # noqa: F401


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
    noisy = draw_cohort(CohortSpec(seed=4, patients=60, identity_noise=1.0, child_share=0.0))  # noqa: F811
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


def test_every_document_is_sent_under_its_senders_registration(noisy) -> None:  # type: ignore[no-untyped-def]  # noqa: F811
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


def test_histology_and_cultures_carry_the_laboratorys_registration_of_the_day(noisy) -> None:  # type: ignore[no-untyped-def]  # noqa: F811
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


def _emergencies(r) -> list[date]:  # type: ignore[no-untyped-def]
    """The days on which an adult was sent home from the emergency department."""
    return [d.written.date() for d in r.documents if "emergency" in d.facts]


def test_a_senders_registration_begins_with_its_first_message(noisy) -> None:  # type: ignore[no-untyped-def]  # noqa: F811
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
                unknown = [y for y in r.registrations if y.kind == "unidentified"]
                # The hospital's own record of them begins when it knew who they were: at an
                # admission, or at a visit to the emergency department before one.
                assert x.valid_from == min(
                    [y.valid_to for y in unknown]
                    or [a.admitted for a in r.admissions] + _emergencies(r)
                )
                assert x.holder == f"Synthetic General Hospital {p.state}"
                assert all(d.kind == "discharge_summary" for d in sent)
        known = bool(r.admissions or _emergencies(r))
        assert any(x.kind == "hospital" for x in r.registrations) == known
    assert hospitals > 50


def test_a_letter_names_the_patient_as_its_sender_holds_them(noisy) -> None:  # type: ignore[no-untyped-def]  # noqa: F811
    differs = 0
    for r in noisy:
        for d in r.documents:
            if d.kind not in ("specialist_letter", "discharge_summary"):
                continue
            x = r.registrations[d.registration]
            name = " ".join(n for n in (x.given, x.family) if n)
            born = date.fromisoformat(x.birth).strftime("%d/%m/%Y") if len(x.birth) > 4 else x.birth
            to_the_gp = d.kind == "specialist_letter" or "emergency" in d.facts
            line = f"{'Re' if to_the_gp else 'Patient'}: {name}, DOB {born}"
            # An emergency department adds the age.
            assert (
                f"{line}\n" in d.text
                or f"{line}, age {r.person.age_on(d.written.date())}\n" in d.text
            )
            differs += (x.given, x.family) != (r.person.given, r.person.family)
    assert differs > 50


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
                assert re.search(
                    rf": {re.escape(f'{p.given} {p.family}')}, DOB {born}(, age \d+)?\n", d.text
                )
