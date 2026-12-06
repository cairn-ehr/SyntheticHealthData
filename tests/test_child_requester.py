"""Who requested a child's test: the GP who saw the child that day, who is another GP of the
practice at a quarter of visits (the maintainer's ruling of 2026-12-06, issue 73). The report
is addressed to that GP, in the record, in the message and in cohort.sqlite (format 10)."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from synthetichealthdata.cohort.database import FORMAT
from synthetichealthdata.cohort.export import context_of, write_cohort
from synthetichealthdata.cohort.hl7 import encode_episode, encode_imaging
from synthetichealthdata.cohort.model import Clinician, Document, Episode, PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec
from tests.test_acute_tests import _sent, tested_children


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    """With adults: a practice has as many GPs as its adult patients need, so a cohort of
    children alone has one GP to a practice and no child ever sees another."""
    return tested_children(CohortSpec(seed=13, patients=1500))


def _requester(report: Document | Episode) -> Clinician | None:
    return report.requested_by if isinstance(report, Episode) else report.recipient


def test_a_report_is_addressed_to_the_gp_who_sent_the_test(children) -> None:  # type: ignore[no-untyped-def]
    usual = other = 0
    for r in children:
        for first, _, _, report in _sent(r):
            if report is not None:
                assert _requester(report) == first.author
                other += first.author != r.gp
                usual += first.author == r.gp
    assert other > 50 and usual > other  # a quarter of visits are with another GP


def _fields(message: str, segment: str) -> list[list[str]]:
    return [s.split("|") for s in message.split("\r") if s.startswith(segment + "|")]


@pytest.mark.parametrize("kind", [Document, Episode])
@pytest.mark.parametrize("strict", [False, True])
def test_the_message_names_the_requester_and_not_the_usual_gp(children, kind, strict) -> None:  # type: ignore[no-untyped-def]
    record, report = next(
        (r, report)
        for r in children
        for first, _, _, report in _sent(r)
        if isinstance(report, kind) and first.author.provider_number != r.gp.provider_number
    )
    requester = _requester(report)
    assert requester is not None
    encode = encode_episode if isinstance(report, Episode) else encode_imaging
    message = encode(record, report, strict)
    named = [
        *[f[9] for f in _fields(message, "PV1")],
        *[f[12] for f in _fields(message, "ORC")],
        *[f[16] for f in _fields(message, "OBR")],
    ]
    assert len(named) >= 3
    for field in named:
        assert field.startswith(requester.provider_number + "^")
    assert record.gp.provider_number not in message


def test_an_adults_collection_is_requested_by_their_usual_gp() -> None:
    for r in draw_cohort(CohortSpec(seed=3, patients=20, child_share=0.0)):
        assert all(e.requested_by is None for e in r.episodes)
        assert all(c["requested_by"] == r.gp.titled for c in context_of(r)["collections"])


def test_format_10_holds_who_requested_each_collection(tmp_path: Path) -> None:
    spec = CohortSpec(seed=5, patients=300)
    records = draw_cohort(spec)
    write_cohort(records, spec, tmp_path)
    db = sqlite3.connect(f"file:{tmp_path / 'cohort.sqlite'}?mode=ro", uri=True)
    assert db.execute("PRAGMA user_version").fetchone()[0] == FORMAT == 10
    stored = dict(
        db.execute(
            "SELECT c.id, k.provider_number FROM collection c "
            "JOIN clinician k ON k.id = c.requested_by_id"
        )
    )
    expected = {e.id: (e.requested_by or r.gp).provider_number for r in records for e in r.episodes}
    assert stored == expected and len(stored) > 500
