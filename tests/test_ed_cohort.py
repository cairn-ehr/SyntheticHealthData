"""Emergency department summaries in a drawn cohort (cohort/ed_summaries.py): in a child's
record, in no other draw, and in the feed and the database. Moved from test_ed_summaries.py,
whose fixture `without` (the cohort drawn without the department) it uses."""

from __future__ import annotations

import re
import sqlite3
from collections import defaultdict
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import pytest

from synthetichealthdata.cohort import children
from synthetichealthdata.cohort.ed_summaries import ed_record
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.hl7_codes import REF_SNOMED
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.narrate import missing_facts
from synthetichealthdata.cohort.spec import stream
from tests.test_acute_tests import children_tested
from tests.test_ed_summaries import SPEC_ED
from tests.test_ed_summaries import without as _without

# test_ed_summaries.py's fixture, by the name its tests take.
without = _without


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
    """Those of a child: an adult's (fibrillation_summaries.py) has the same kind of id."""
    return [d for d in r.documents if ED_DOC.search(d.id) and "new_condition" not in d.facts]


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
