"""Emergency department discharge summaries for children (cohort/ed_summaries.py): each visit's
summary to the GP, the GP's referral note of route 2, the course the department starts and the
GP's note filing it; and the adult readers skip a summary without an admission."""

from __future__ import annotations

import re
import sqlite3
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import acute_visits, childdata, children
from synthetichealthdata.cohort.acute import _years as _age
from synthetichealthdata.cohort.adhd_letters import FILED_EARLY
from synthetichealthdata.cohort.ed_summaries import ed_record
from synthetichealthdata.cohort.ed_visits import EdVisit, draw_ed_visits
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.hl7_codes import REF_SNOMED
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    MedicationEntry,
    PatientRecord,
    _years_between,
)
from synthetichealthdata.cohort.narrate import missing_facts
from synthetichealthdata.cohort.nurse_visits import age_in_words
from synthetichealthdata.cohort.rendering import Context, _day, patient_named
from synthetichealthdata.cohort.reports import further_reports
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters, stream
from synthetichealthdata.cohort.workdays import working_day
from tests.test_acute_tests import children_tested

SPEC = CohortSpec(seed=2, patients=200, child_share=0.0)
ZONE = ZoneInfo("Australia/Sydney")
HISTORY_START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))


def _with_emergency_summary() -> tuple[PatientRecord, PatientRecord, Document]:
    """An adult record with a pneumonia admission, and the same record with an emergency
    department summary (facts have "emergency", no "admission") added to its documents."""
    for i in range(1, SPEC.patients + 1):
        record = draw_patient(SPEC, i)[0]
        if any(a.reason == "pneumonia" for a in record.admissions):
            break
    else:
        raise AssertionError("no adult with a pneumonia admission in the sample")
    summary = next(d for d in record.documents if d.kind == "discharge_summary")
    emergency = replace(
        summary,
        id=summary.id + "-ed",
        facts={"emergency": {"presentation": "pneumonia"}},
    )
    return record, replace(record, documents=(*record.documents, emergency)), emergency


def test_hospital_observations_skip_an_emergency_summary() -> None:
    from synthetichealthdata.cohort.visits import visits

    plain, with_ed, emergency = _with_emergency_summary()

    def run(record: PatientRecord) -> PatientRecord:
        return visits(
            stream(SPEC.seed, "visits", record.person.id),
            record,
            (),
            50,
            ZONE,
            HISTORY_START,
            SPEC.as_of,
            parameters()["encounters"],
            parameters()["blood_pressure"],
        )

    assert not [o for o in run(with_ed).observations if o.document_id == emergency.id]
    assert run(with_ed).observations == run(plain).observations


def test_no_chest_xray_follows_an_emergency_summary() -> None:
    plain, with_ed, _ = _with_emergency_summary()

    def run(record: PatientRecord) -> tuple[Document, ...]:
        return further_reports(
            record,
            stream(SPEC.seed, "reports", record.person.id),
            ZONE,
            HISTORY_START,
            SPEC.as_of,
            3,
            parameters()["reports"],
        )

    # The emergency summary draws nothing, so the films are exactly what they were.
    assert run(with_ed) == run(plain)


# The summaries of a child's visits, the GP's referral note and the filing note
# (cohort/ed_summaries.py; the design's "The summary" and "Decided", 2).

SPEC_ED = CohortSpec(seed=13, patients=1500)
ED = childdata.ed()
ACUTE = childdata.acute()
CONDITIONS = childdata.conditions()
GROWTH_CFG = childdata.parameters()["growth"]
CHILD_START = SPEC_ED.as_of - timedelta(days=round(SPEC_ED.history_years * 365.25))
USUAL_GP = parameters()["encounters"]["usual_gp"]
UNCODED = parameters()["coding"]["uncoded_medicines"]


@dataclass(frozen=True)
class Drawn:
    """A child's record before the department, its visits, and the record after."""

    before: PatientRecord
    gps: tuple[Clinician, ...]
    visits: tuple[EdVisit, ...]
    after: PatientRecord


def _ed(r: PatientRecord, gps: tuple[Clinician, ...], as_of: date = SPEC_ED.as_of) -> PatientRecord:
    """`ed_record` over `r` with the stream test_ed_visits.py draws the visits from, so that the
    visits are those of `draw_ed_visits` with the same seed."""
    growth = draw_growth(stream(SPEC_ED.seed, "test", r.person.id, "growth"), GROWTH_CFG)
    start = max(CHILD_START, r.person.birth_date)
    return ed_record(
        stream(SPEC_ED.seed, "test", r.person.id, "ed"), r, growth, gps, ZONE, start, as_of,
        ED, ACUTE, CONDITIONS, GROWTH_CFG, USUAL_GP, UNCODED,
    )  # fmt: skip


def _visits(r: PatientRecord, gps: tuple[Clinician, ...]) -> tuple[EdVisit, ...]:
    start = max(CHILD_START, r.person.birth_date)
    rng = stream(SPEC_ED.seed, "test", r.person.id, "ed")
    return draw_ed_visits(rng, r, gps, ZONE, start, SPEC_ED.as_of, ED, CONDITIONS, USUAL_GP, ACUTE)


@pytest.fixture(scope="module")
def without() -> list[PatientRecord]:
    """test_ed_visits.py's cohort with `ed_record` returning the record it is given: every
    record as it is before the department (and so before the ward, which follows its visits)."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(children, "ed_record", lambda _rng, r, *_: r)
        patch.setattr(children, "ward_record", lambda _rng, r, *_: r)
        return children_tested(SPEC_ED)


@pytest.fixture(scope="module")
def drawn(without: list[PatientRecord]) -> list[Drawn]:
    """Every child of test_ed_visits.py's cohort with a visit, before and after `ed_record`."""
    cohort = without
    by_practice: dict[str, set[Clinician]] = defaultdict(set)
    for r in cohort:
        by_practice[r.gp.practice].add(r.gp)
        by_practice[r.gp.practice].update(
            e.clinician for e in r.encounters if e.clinician.role == "doctor"
        )
    out = []
    for r in cohort:
        if _years_between(r.person.birth_date, SPEC_ED.as_of) >= 18:
            continue
        gps = tuple(sorted(by_practice[r.gp.practice], key=repr))
        visits = _visits(r, gps)
        if visits:
            out.append(Drawn(r, gps, visits, _ed(r, gps)))
    return out


def _summaries(r: PatientRecord) -> list[Document]:
    return sorted(
        (d for d in r.documents if "-ED-" in d.id), key=lambda d: int(d.id.rsplit("-", 1)[1])
    )


def _docs(r: PatientRecord) -> dict[str, Document]:
    return {d.id: d for d in r.documents}


def test_every_visit_has_a_summary_to_the_right_gp(drawn: list[Drawn]) -> None:
    for x in drawn:
        summaries = _summaries(x.after)
        assert len(summaries) == len(x.visits)
        for n, (visit, s) in enumerate(zip(x.visits, summaries, strict=True), 1):
            assert s.id == f"{x.before.person.id}-ED-{n}"
            assert s.kind == "discharge_summary"
            assert s.title == "Emergency department discharge summary"
            assert s.specialty == "Emergency medicine"
            assert s.written == visit.departed
            assert s.recipient == (visit.gp if visit.route == "referred" else x.before.gp)
            assert s.author.practice == visit.hospital
            assert "admission" not in s.facts
            e = s.facts["emergency"]
            assert (e["route"], e["presentation"], e["hospital"]) == (
                visit.route, visit.presentation, visit.hospital,
            )  # fmt: skip
            assert e["triage"] == visit.triage
            assert f"Triage category {visit.triage}." in s.text


def test_a_summary_states_the_record(drawn: list[Drawn]) -> None:
    dosed = 0
    for x in drawn:
        person = x.before.person
        for visit, s in zip(x.visits, _summaries(x.after), strict=True):
            p = ED["presentations"][visit.presentation]
            e = s.facts["emergency"]
            day = visit.arrived.date()
            heading, _ = patient_named(x.before, visit.hospital, day)
            assert f"Re: {heading}" in s.text
            assert f"age {age_in_words(person.birth_date, day)}" in s.text
            assert e["diagnosis"] in p["diagnosis"]
            assert f"Diagnosis: {e['diagnosis']}" in s.text
            assert e["follow_up"] in p["follow_up"]
            kg = e["weight_kg"]
            assert f"Weight {kg:g} kg." in s.text
            assert s.facts["allergies"] == Context(x.before, day).allergies()
            assert f"Allergies: {'; '.join(s.facts['allergies'])}." in s.text
            given = p.get("given")
            if (
                given
                and "mg_per_kg" in given
                and _age(person.birth_date, day) >= given.get("from_years", 0)
            ):
                mg = min(round(given["mg_per_kg"] * kg, 1), given["max_mg"])
                assert f" {mg:g} mg" in e["given"]
                assert f"Treatment in the department: {e['given']}" in s.text
                dosed += 1
            for m in s.facts["medications"]:
                assert isinstance(m, str)
    assert dosed > 0


def test_a_referral_note_precedes_its_summary_and_is_answered(drawn: list[Drawn]) -> None:
    referred = 0
    for x in drawn:
        docs, pid = _docs(x.after), x.before.person.id
        encounters = {e.id: e for e in x.after.encounters}
        for n, (visit, s) in enumerate(zip(x.visits, _summaries(x.after), strict=True), 1):
            note_id = f"{pid}-EDR-{n}"
            if visit.route != "referred":
                assert note_id not in docs
                assert s.facts["emergency"]["answers"] is None
                continue
            referred += 1
            note = docs[note_id]
            assert visit.gp_seen is not None and visit.gp is not None
            assert note.written == visit.gp_seen < visit.arrived <= s.written
            assert note.author == visit.gp and note.kind == "progress_note"
            assert s.facts["emergency"]["answers"] == note_id
            assert " - Referred to the emergency department " in note.text
            assert note.facts["referred_to"] == "emergency department"
            assert note.facts["weight_kg"] == s.facts["emergency"]["weight_kg"]
            assert note.facts["temperature_c"] == s.facts["emergency"]["temperature_c"]
            visit_id = f"{pid}-E{n:03d}"
            e = encounters[visit_id]
            assert (e.when, e.clinician, e.mode, e.reason, e.document_id) == (
                visit.gp_seen, visit.gp, "in_person", "acute illness", note_id,
            )  # fmt: skip
            weights = [o for o in x.after.observations if o.encounter_id == visit_id]
            assert {o.kind for o in weights} >= {"weight"}
            assert all(o.document_id == note_id and o.taken == visit.gp_seen for o in weights)
    assert referred > 0


def test_an_advised_summary_names_the_gp_visit(drawn: list[Drawn]) -> None:
    advised = 0
    for x in drawn:
        for visit, s in zip(x.visits, _summaries(x.after), strict=True):
            if visit.route != "advised":
                assert s.facts["emergency"]["follows"] is None
                continue
            advised += 1
            assert visit.gp is not None and visit.gp_seen is not None
            assert f"Dr {visit.gp.given} {visit.gp.family}" in s.text
            assert _day(visit.gp_seen) in s.text
            assert s.facts["emergency"]["follows"] == visit.follows
    assert advised > 0


def _started(x: Drawn) -> list[tuple[EdVisit, Document, MedicationEntry]]:
    """(visit, summary, the entry it started) of each summary that started a course."""
    new = [m for m in x.after.medications if m not in x.before.medications]
    out = []
    for visit, s in zip(x.visits, _summaries(x.after), strict=True):
        line = s.facts["emergency"]["continues"]
        if line is not None and f"Medicines: Started {line}." in s.text:
            entry = next(m for m in new if m.started == visit.arrived.date() and m.line == line)
            out.append((visit, s, entry))
    return out


def test_a_started_course_joins_the_list_with_a_filing_note(drawn: list[Drawn]) -> None:
    started = 0
    for x in drawn:
        docs = _docs(x.after)
        for visit, s, entry in _started(x):
            started += 1
            assert entry.drug in ED["presentations"][visit.presentation]["continues"]
            assert entry.line in s.facts["medications"]
            filed = working_day(visit.departed.date() + timedelta(days=1))
            note_id = s.id.replace("-ED-", "-EDF-")
            if filed >= SPEC_ED.as_of:
                assert note_id not in docs
                continue
            note = docs[note_id]
            assert note.written == datetime.combine(filed, FILED_EARLY, ZONE)
            assert note.author == x.before.gp and note.kind == "progress_note"
            assert note.facts == {"visit": "correspondence", "letter": s.id, "medicine": entry.drug}
            assert note.text.splitlines() == [
                f"Correspondence: emergency department summary of {_day(s.written)}, "
                f"{visit.hospital}.",
                f"Started {entry.line}, as advised.",
                "Medication list updated.",
            ]
        # Only a course started has a filing note.
        assert len([d for d in x.after.documents if "-EDF-" in d.id]) <= len(_started(x))
    assert started > 0


def test_no_course_no_filing_note(drawn: list[Drawn], monkeypatch: pytest.MonkeyPatch) -> None:
    """A medicine not given at the child's weight: the summary starts none, and no note files it."""
    monkeypatch.setattr(acute_visits, "prescription", lambda *args: None)
    with_course = [x for x in drawn if _started(x)][:20]
    assert with_course
    for x in with_course:
        after = _ed(x.before, x.gps)
        assert not [d for d in after.documents if "-EDF-" in d.id]
        assert after.medications == x.before.medications
        for s in _summaries(after):
            assert "Medicines: Started" not in s.text


def test_a_child_not_asked_about_allergies_is_not_said_to_have_none(drawn: list[Drawn]) -> None:
    """The summary states the record's allergies as discharge.py does: a child never asked is
    not said to have no known allergies (the design's anti-goals: no fact not in the record)."""
    x = drawn[0]
    asked_not = replace(x.before, allergies=(), allergy_status="not_asked")
    for s in _summaries(_ed(asked_not, x.gps)):
        assert s.facts["allergies"] == ["allergy status not recorded"]
        assert "Allergies: allergy status not recorded." in s.text


def test_a_medicine_already_started_is_continued_not_started_again(drawn: list[Drawn]) -> None:
    """A route 3 child the GP already has on the medicine the department would start: the
    summary says to continue it, and no second course or filing note is written. Built from
    each route 3 visit that started a course, with the GP's course of that drug added."""
    checked = 0
    for x in drawn:
        for visit, s, entry in _started(x):
            if visit.route != "advised":
                continue
            assert visit.gp_seen is not None
            gp_course = replace(entry, started=visit.gp_seen.date())
            before = replace(x.before, medications=(*x.before.medications, gp_course))
            after = _ed(before, x.gps)
            again = _docs(after)[s.id]
            assert f"Medicines: Continue {gp_course.line}, already started by the GP." in again.text
            assert again.facts["emergency"]["continues"] == gp_course.line
            new = [m for m in after.medications if m not in before.medications]
            assert not [m for m in new if m.drug == entry.drug and m.started == entry.started]
            assert s.id.replace("-ED-", "-EDF-") not in _docs(after)
            checked += 1
    assert checked > 0


def test_a_filing_day_at_or_after_as_of_is_not_written_and_a_running_course_is_open(
    drawn: list[Drawn],
) -> None:
    checked = 0
    for x in drawn:
        for visit, s, entry in _started(x):
            filed = working_day(visit.departed.date() + timedelta(days=1))
            if entry.stopped is None or entry.stopped <= filed:
                continue  # a course that ends by the filing day is not running then
            after = _ed(x.before, x.gps, as_of=filed)
            docs = _docs(after)
            assert s.id in docs
            assert s.id.replace("-ED-", "-EDF-") not in docs
            kept = next(
                m
                for m in after.medications
                if m.started == entry.started
                and m.drug == entry.drug
                and m not in x.before.medications
            )
            assert kept.stopped is None and kept.reason_stopped is None
            checked += 1
            break
        if checked >= 10:
            break
    assert checked > 0


def test_the_summary_passes_the_readers(drawn: list[Drawn]) -> None:
    """Task 1's guard, over summaries ed_record writes: the adult readers (which a child's
    record never meets, its notes having no blood pressure) skip a discharge summary without an
    admission, so the summaries added to an adult's record change nothing they draw."""
    from synthetichealthdata.cohort.visits import visits

    x = next(x for x in drawn if len(_summaries(x.after)) >= 2)
    plain, _, _ = _with_emergency_summary()
    with_ed = replace(plain, documents=(*plain.documents, *_summaries(x.after)))

    def seen(record: PatientRecord) -> PatientRecord:
        return visits(
            stream(SPEC.seed, "visits", record.person.id), record, (), 50, ZONE, HISTORY_START,
            SPEC.as_of, parameters()["encounters"], parameters()["blood_pressure"],
        )  # fmt: skip

    def films(record: PatientRecord) -> tuple[Document, ...]:
        return further_reports(
            record, stream(SPEC.seed, "reports", record.person.id), ZONE, HISTORY_START,
            SPEC.as_of, 3, parameters()["reports"],
        )  # fmt: skip

    assert seen(with_ed).observations == seen(plain).observations
    assert films(with_ed) == films(plain)


# The cohort: the summaries in a child's record, and in the files.

ED_DOC = re.compile(r"-(ED|EDR|EDF)-")
ED_VISIT = re.compile(r"-E\d{3}$")


@pytest.fixture(scope="module")
def cohort() -> tuple[list[PatientRecord], dict[str, tuple]]:  # type: ignore[type-arg]
    """The cohort with `ed_record` called through a recorder, so that a test can call it again:
    the children's records, and for each the arguments `draw_child` gave it. The ward is left
    out (tests/test_ward_records.py has it), so that the department is compared alone."""
    seen: dict[str, tuple] = {}  # type: ignore[type-arg]
    real = children.ed_record

    def record(rng, r, *args):  # type: ignore[no-untyped-def]
        seen[r.person.id] = (r, *args)
        return real(rng, r, *args)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(children, "ed_record", record)
        patch.setattr(children, "ward_record", lambda _rng, r, *_: r)
        return children_tested(SPEC_ED), seen


def _ed_docs(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if ED_DOC.search(d.id)]


def test_the_cohort_carries_the_summaries(cohort) -> None:  # type: ignore[no-untyped-def]
    records, seen = cohort
    held: dict[str, int] = defaultdict(int)
    for r in records:
        if r.person.id not in seen:
            continue
        before, *args = seen[r.person.id]
        fresh = ed_record(stream(SPEC_ED.seed, "child", int(r.person.id[3:]), "ed"), before, *args)
        assert [d.id for d in _ed_docs(r)] == [d.id for d in _ed_docs(fresh)]
        assert list(r.documents) == sorted(r.documents, key=lambda d: d.written)
        for d in _ed_docs(r):
            if d.id.rsplit("-", 2)[1] == "ED":
                held[d.facts["emergency"]["route"]] += 1
    assert sum(held.values()) > 20


def test_every_department_document_states_its_facts(cohort) -> None:  # type: ignore[no-untyped-def]
    """Each summary, referral note and filing note states every medicine, allergy and problem
    of its facts, so that a rewrite (narrate.py) is checked against facts its own text holds:
    a summary lists the medicines the child takes besides the one started or continued."""
    records, _ = cohort
    kinds: dict[str, int] = defaultdict(int)
    for r in records:
        for d in _ed_docs(r):
            assert missing_facts(d, d.text) == [], d.id
            kinds[d.id.rsplit("-", 2)[1]] += 1
    assert kinds["ED"] and kinds["EDR"] and kinds["EDF"]


def _without_ed(r: PatientRecord, w: PatientRecord) -> PatientRecord:
    """`r` less the department's documents, GP encounters, their observations and courses."""
    gone = {d.id for d in _ed_docs(r)}
    visits = {e.id for e in r.encounters if ED_VISIT.search(e.id)}
    # The department's visit days: a course it starts has its start day, arrival (not departure).
    days = {
        datetime.fromisoformat(d.facts["emergency"]["arrived"]).date()
        for d in _ed_docs(r)
        if "emergency" in d.facts
    }
    extra = list(w.medications)  # a multiset: what the record has without the department
    courses = []
    for m in r.medications:
        if m in extra:
            extra.remove(m)
            courses.append(m)
        elif m.started not in days:  # not the department's: kept, so that the test fails on it
            courses.append(m)
    return replace(
        r,
        documents=tuple(d for d in r.documents if d.id not in gone),
        encounters=tuple(e for e in r.encounters if e.id not in visits),
        observations=tuple(
            o for o in r.observations if o.encounter_id not in visits and o.document_id not in gone
        ),
        medications=tuple(courses),
    )


def test_summaries_move_no_other_draw(cohort, without) -> None:  # type: ignore[no-untyped-def]
    records, _ = cohort
    assert any(_ed_docs(r) for r in records)
    for r, w in zip(records, without, strict=True):
        assert _without_ed(r, w) == w


def test_the_adults_of_a_mixed_cohort_are_unchanged(cohort, without) -> None:  # type: ignore[no-untyped-def]
    """The adults of a cohort with children (whose records `ed_record` never sees) are the same
    record for record whether or not the department's summaries are drawn."""
    records, seen = cohort
    adults = [(r, w) for r, w in zip(records, without, strict=True) if r.person.id not in seen]
    assert adults and any(_ed_docs(r) for r in records)
    for r, w in adults:
        assert r == w, r.person.id


def test_the_summaries_are_in_the_feed_and_the_database(  # type: ignore[no-untyped-def]
    cohort, tmp_path: Path
) -> None:
    records, _ = cohort
    some = [r for r in records if any(d.id.rsplit("-", 2)[1] == "ED" for d in _ed_docs(r))][:5]
    assert some
    parents = {r.person.relative_of for r in some}
    write_cohort(
        [r for r in records if r in some or r.person.id in parents], SPEC_ED, tmp_path, True
    )
    letters = (tmp_path / "letters.hl7").read_bytes().decode("ascii")
    with sqlite3.connect(tmp_path / "cohort.sqlite") as db:
        stored = {i for (i,) in db.execute("SELECT document_id FROM letter_message")}
    for r in some:
        for d in _ed_docs(r):
            if d.kind != "discharge_summary":  # the notes are the GP's own, not sent
                continue
            assert d.id in stored
            message = next(m for m in letters.split("MSH|")[1:] if d.id in m)
            segments = message.split("\r")
            prd = next(s for s in segments if s.startswith("PRD|IR^"))
            assert d.recipient is not None and d.recipient.provider_number in prd
            obr = next(s for s in segments if s.startswith("OBR|"))
            assert obr.split("|")[4].startswith(REF_SNOMED["discharge_summary"][0])
