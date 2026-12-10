"""The ward's discharge summaries in the children's cohort (children's admissions, 4d):
`children.draw_child` calls `ward_record` after the department's summaries, so the cohort, the
letters feed and the database carry them, and no other draw of the cohort moves."""

from __future__ import annotations

import random
import re
import sqlite3
from collections import defaultdict
from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from synthetichealthdata.cohort import children
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.hl7_codes import REF_SNOMED
from synthetichealthdata.cohort.model import Document, MedicationEntry, PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec, stream
from synthetichealthdata.cohort.ward_summaries import TAKEN_OVER, ward_record
from tests.test_acute_tests import children_tested
from tests.test_ed_cohort import ED_DOC
from tests.test_ward_routes import FIRST, GP, _reviewed
from tests.test_ward_summaries import (
    ACUTE,
    CONDITIONS,
    ED,
    GROWTH_CFG,
    UNCODED,
    WARD,
    ZONE,
)
from tests.test_ward_takeover import R4_AS_OF, _amoxicillin

SPEC = CohortSpec(seed=13, patients=1500)
WARD_DOC = re.compile(r"-(WARD|WR|WF)-")
WARD_VISIT = re.compile(r"-W\d{3}$")
DEPARTMENT = "Emergency Department, "
"""How ed.toml's hospital names begin: the rest is the hospital's name, as ward.toml's."""


@pytest.fixture(scope="module")
def cohort() -> tuple[list[PatientRecord], dict[str, tuple]]:  # type: ignore[type-arg]
    """The cohort with `ward_record` called through a recorder, so that a test can call it
    again: the records, and for each child the arguments `draw_child` gave it."""
    seen: dict[str, tuple] = {}  # type: ignore[type-arg]
    real = children.ward_record

    def record(rng, r, *args):  # type: ignore[no-untyped-def]
        seen[r.person.id] = (r, *args)
        return real(rng, r, *args)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(children, "ward_record", record)
        return children_tested(SPEC), seen


@pytest.fixture(scope="module")
def without() -> list[PatientRecord]:
    """The same cohort with `ward_record` returning the record it is given: every record as it
    is before the ward."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(children, "ward_record", lambda _rng, r, *_: r)
        return children_tested(SPEC)


def _ward_docs(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if WARD_DOC.search(d.id)]


def _summaries(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if "-WARD-" in d.id]


def test_the_cohort_carries_the_ward_summaries(cohort) -> None:  # type: ignore[no-untyped-def]
    records, seen = cohort
    held: dict[str, int] = defaultdict(int)
    for r in records:
        if r.person.id not in seen:
            assert not _ward_docs(r)  # an adult: the ward never sees one
            continue
        before, *args = seen[r.person.id]
        fresh = ward_record(stream(SPEC.seed, "child", int(r.person.id[3:]), "ward"), before, *args)
        assert [d.id for d in _ward_docs(r)] == [d.id for d in _ward_docs(fresh)]
        assert list(r.documents) == sorted(r.documents, key=lambda d: d.written)
        for d in _summaries(r):
            held[d.facts["ward"]["route"]] += 1
    print(dict(held))  # the summaries by route, for the record (pytest -s)
    assert sum(held.values()) > 10


def test_the_ward_and_the_department_name_one_hospital(cohort) -> None:  # type: ignore[no-untyped-def]
    """A child seen in the department and admitted to a ward is admitted to the hospital whose
    department saw them: the department's name less "Emergency Department, "."""
    records, _ = cohort
    both = 0
    for r in records:
        ward = {d.facts["ward"]["hospital"] for d in _summaries(r)}
        department = {
            d.facts["emergency"]["hospital"] for d in r.documents if "emergency" in d.facts
        }
        if ward and department:
            both += 1
            assert len(ward) == len(department) == 1, r.person.id
            (name,) = department
            assert name.startswith(DEPARTMENT)
            assert ward == {name.removeprefix(DEPARTMENT)}, r.person.id
    assert both


def _without_ward(r: PatientRecord, w: PatientRecord) -> PatientRecord:
    """`r` less the ward's documents, route 2's GP encounters, their observations and the ward's
    courses, with each GP course the ward took over as it was before (`w`'s)."""
    gone = {d.id for d in _ward_docs(r)}
    visits = {e.id for e in r.encounters if WARD_VISIT.search(e.id)}
    # The ward's discharge days: a course it sends home starts on its discharge day.
    days = {datetime.fromisoformat(d.facts["ward"]["discharged"]).date() for d in _summaries(r)}
    extra = list(w.medications)  # a multiset: what the record has without the ward
    courses = []
    for m in r.medications:
        if m in extra:
            extra.remove(m)
            courses.append(m)
            continue
        # A GP course the ward took over: `w`'s course, stopped on admission.
        before = next(
            (
                x
                for x in extra
                if m.reason_stopped == TAKEN_OVER
                and replace(x, stopped=m.stopped, reason_stopped=TAKEN_OVER) == m
            ),
            None,
        )
        if before is not None:
            extra.remove(before)
            courses.append(before)
        elif m.started not in days:  # not the ward's: kept, so that the test fails on it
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


def test_the_ward_moves_no_other_draw(cohort, without) -> None:  # type: ignore[no-untyped-def]
    records, _ = cohort
    assert any(_ward_docs(r) for r in records)
    for r, w in zip(records, without, strict=True):
        # The department's documents are exactly what they were.
        department = [d for d in r.documents if ED_DOC.search(d.id)]
        assert department == [d for d in w.documents if ED_DOC.search(d.id)], r.person.id
        assert _without_ward(r, w) == w, r.person.id


def test_a_course_the_ward_took_over_is_its_only_change() -> None:
    """A GP course the ward took over is stopped on admission and changes nothing else. The
    cohort of SPEC has none, so a larger one of the same seed (it has a few)."""
    spec = replace(SPEC, patients=6000)
    records = children_tested(spec)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(children, "ward_record", lambda _rng, r, *_: r)
        without = children_tested(spec)
    taken = [r for r in records if any(m.reason_stopped == TAKEN_OVER for m in r.medications)]
    assert taken
    for r, w in zip(records, without, strict=True):
        assert _without_ward(r, w) == w, r.person.id


def test_an_adults_only_cohort_is_unchanged() -> None:
    """An adults-only cohort never calls the ward, and is the same with it left out."""
    spec = CohortSpec(seed=2, patients=60, child_share=0.0)
    calls = []

    def record(rng, r, *args):  # type: ignore[no-untyped-def]
        calls.append(r.person.id)
        return r

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(children, "ward_record", record)
        without = draw_cohort(spec)
    assert not calls
    assert draw_cohort(spec) == without


def test_the_adults_of_a_mixed_cohort_are_unchanged(cohort, without) -> None:  # type: ignore[no-untyped-def]
    """The adults of a cohort with children (whose records `ward_record` never sees) are the
    same record for record whether or not the ward's summaries are drawn."""
    records, seen = cohort
    adults = [(r, w) for r, w in zip(records, without, strict=True) if r.person.id not in seen]
    assert adults and any(_ward_docs(r) for r in records)
    for r, w in adults:
        assert r == w, r.person.id


def test_the_ward_summaries_are_in_the_feed_and_the_database(  # type: ignore[no-untyped-def]
    cohort, tmp_path: Path
) -> None:
    records, _ = cohort
    some = [r for r in records if _summaries(r)][:5]
    assert some
    parents = {r.person.relative_of for r in some}
    write_cohort([r for r in records if r in some or r.person.id in parents], SPEC, tmp_path, True)
    letters = (tmp_path / "letters.hl7").read_bytes().decode("ascii")
    with sqlite3.connect(tmp_path / "cohort.sqlite") as db:
        stored = {i for (i,) in db.execute("SELECT document_id FROM letter_message")}
    for r in some:
        for d in _summaries(r):
            assert d.id in stored
            message = next(m for m in letters.split("MSH|")[1:] if d.id in m)
            segments = message.split("\r")
            prd = next(s for s in segments if s.startswith("PRD|IR^"))
            assert d.recipient is not None and d.recipient.provider_number in prd
            obr = next(s for s in segments if s.startswith("OBR|"))
            assert obr.split("|")[4].startswith(REF_SNOMED["discharge_summary"][0])


def _route4_summary(seed: int, gp: MedicationEntry, as_of: date) -> Document:
    """Route 4's summary of the infant whose review sends them in (test_ward_routes.py), with
    `gp` the GP's course; the history starts on the GP's first visit whatever `as_of` is, so
    that the stays are drawn alike."""
    growth = draw_growth(stream(seed, "test", "r4", "growth"), GROWTH_CFG)
    record = replace(_reviewed(), medications=(gp,))
    after = ward_record(
        random.Random(seed), record, growth, (GP,), ZONE, FIRST.date(), as_of, True,
        ED, WARD, ACUTE, CONDITIONS, GROWTH_CFG, 1.0, UNCODED,
    )  # fmt: skip
    return next(d for d in after.documents if "-WARD-" in d.id)


def test_a_summary_is_the_same_whatever_the_as_of_date() -> None:
    """Route 4's infant, the GP's 6 days of amoxicillin ending a day before the ward's 7: taken
    over. Drawn again with the as-of date a day after discharge, the GP's course is still running
    then and the record holds it open, as acute_visits leaves it; the summary is the same."""
    gp = _amoxicillin(6)
    checked = 0
    for seed in range(10):
        full = _route4_summary(seed, gp, R4_AS_OF)
        assert full.facts["ward"]["stopped"] == gp.line
        short = datetime.fromisoformat(full.facts["ward"]["discharged"]).date() + timedelta(days=1)
        if gp.stopped is None or short >= gp.stopped:
            continue  # a long stay: the GP's course has ended by the shorter as-of date
        assert _route4_summary(seed, gp.recorded_on(short), short) == full
        checked += 1
    assert checked
