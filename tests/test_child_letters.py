"""The fracture clinic's letters (cohort/child_letters.py): a child whose fracture the GP refers
has a letter from the clinic after each visit, to the GP who referred, until the clinic
discharges them. The design is docs/superpowers/specs/2026-12-07-fracture-clinic-letters-design.md.
"""

from __future__ import annotations

import sqlite3
from dataclasses import replace
from datetime import date, timedelta
from itertools import pairwise
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata, children
from synthetichealthdata.cohort.child_letters import (
    Referral,
    clinic_day,
    fracture_letters,
    referrals,
)
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.narrate import SIGNED_BY
from synthetichealthdata.cohort.rendering import _day
from synthetichealthdata.cohort.spec import CohortSpec, stream
from tests.test_acute_tests import children_tested

# With adults, so that a practice has several GPs and a quarter of a child's visits are with
# another GP than their own (as tests/test_child_requester.py draws it).
SPEC = CohortSpec(seed=13, patients=1500)
CFG = childdata.letters()
CLINIC = CFG["fracture_clinic"]
FRACTURES = {k for k, v in CLINIC.items() if isinstance(v, dict)}  # the tables of fractures
ZONE = ZoneInfo("Australia/Sydney")


@pytest.fixture(scope="module")
def referred() -> list[tuple[PatientRecord, Referral]]:
    """Every referral of the cohort, with the child's record."""
    return [(r, x) for r in children_tested(SPEC) for x in referrals(r, FRACTURES)]


def _letters(r: PatientRecord, as_of: date = SPEC.as_of) -> tuple[Document, ...]:
    return fracture_letters(stream(SPEC.seed, "test", r.person.id), r, ZONE, as_of, CFG)


def _of(letters: tuple[Document, ...], x: Referral, r: PatientRecord) -> list[Document]:
    return [d for d in letters if d.id.startswith(f"{r.person.id}-FRX-{x.n}-")]


def test_referrals_of_both_fractures_are_found(referred) -> None:  # type: ignore[no-untyped-def]
    assert {x.outcome for _, x in referred} == FRACTURES
    for _, x in referred:
        assert x.first_seen <= x.referred


def test_a_referral_made_at_the_review_is_found(referred) -> None:  # type: ignore[no-untyped-def]
    """An injury's review is 5 to 10 days on and its film is answered the next working day,
    so the cohort refers at a result contact (-ACU-nC). A review that answers the result
    (-ACU-nR) names the report among its `results` instead: the same referral is found."""
    r, x = referred[0]
    note = next(d for d in r.documents if d.id == x.note)
    report = note.facts["result_of"]
    facts = {k: v for k, v in note.facts.items() if k not in ("result_of", "first_visit")}
    review = replace(
        note,
        id=x.note[:-1] + "R",
        facts={**facts, "review_of": note.facts["first_visit"], "results": [report]},
    )
    docs = tuple(review if d.id == x.note else d for d in r.documents)
    (found,) = [y for y in referrals(replace(r, documents=docs), FRACTURES) if y.n == x.n]
    assert found == replace(x, note=review.id)


def test_each_referral_brings_a_letter_per_visit(referred) -> None:  # type: ignore[no-untyped-def]
    for r, x in referred:
        mine = _of(_letters(r), x, r)
        visits = CLINIC[x.outcome]["visits"]
        assert [d.id for d in mine] == [
            f"{r.person.id}-FRX-{x.n}-{v}" for v in range(1, len(mine) + 1)
        ]
        for d, visit in zip(mine, visits, strict=False):
            low, high = visit["days"]
            day = d.written.date()
            assert clinic_day(x.referred + timedelta(low)) <= day
            assert day <= clinic_day(x.referred + timedelta(high))
            assert day.weekday() < 5  # a clinic sees no one at the weekend
            assert day < SPEC.as_of
        if not mine:  # the first visit falls on or after the as-of date
            assert clinic_day(x.referred + timedelta(visits[0]["days"][1])) >= SPEC.as_of
        elif len(mine) < len(visits):  # the next visit falls on or after it
            assert date.fromisoformat(mine[-1].facts["next_visit"]) >= SPEC.as_of


def test_a_letter_goes_to_the_gp_who_referred(referred) -> None:  # type: ignore[no-untyped-def]
    other = 0
    for r, x in referred:
        for d in _of(_letters(r), x, r):
            assert d.recipient == x.referrer
            assert (d.kind, d.specialty) == ("specialist_letter", "Orthopaedics")
            assert (d.kind, d.specialty) in SIGNED_BY  # whom the narrator is told signs it
        other += x.referrer != r.gp
    assert other > 0


def test_a_letter_states_the_record(referred) -> None:  # type: ignore[no-untyped-def]
    for r, x in referred:
        mine = _of(_letters(r), x, r)
        visits = CLINIC[x.outcome]["visits"]
        for v, d in enumerate(mine, 1):
            f, last = d.facts, v == len(visits)
            assert f["fracture"] == x.outcome and f["visit"] == v
            assert f["referred"] == x.referred.isoformat()
            assert f["first_seen"] == x.first_seen.isoformat()
            assert CLINIC[x.outcome]["label"] in d.text
            assert _day(x.referred) in d.text
            if v == 1:
                assert _day(x.first_seen) in d.text
            for line in (f["xray"], f["management"], *f["plan"]):
                assert line in d.text
            assert f["discharged"] is last
            if last:
                assert f["next_visit"] is None
            else:
                following = date.fromisoformat(f["next_visit"])
                assert following > d.written.date()
                assert _day(following) in d.text


def test_a_visit_on_or_after_the_as_of_date_is_not_written(referred) -> None:  # type: ignore[no-untyped-def]
    r, x = referred[0]
    full = _of(_letters(r), x, r)
    assert len(full) >= 2
    as_of = full[0].written.date() + timedelta(days=1)
    cut = _of(_letters(r, as_of), x, r)
    assert [d.id for d in cut] == [full[0].id]
    assert cut[0].facts["next_visit"] == full[0].facts["next_visit"]


def test_moving_the_as_of_date_changes_only_which_letters_are_written(referred) -> None:  # type: ignore[no-untyped-def]
    """Every draw is made whatever the as-of date: an earlier one keeps a prefix of the same
    letters, whole, and leaves the stream where the later one does."""
    checked = 0
    for r in {r.person.id: r for r, _ in referred}.values():
        full = _letters(r)
        if not full:  # the first visit falls on or after the as-of date
            continue
        checked += 1
        as_of = full[0].written.date() + timedelta(days=1)
        a, b = stream(SPEC.seed, "test", r.person.id), stream(SPEC.seed, "test", r.person.id)
        cut = fracture_letters(a, r, ZONE, as_of, CFG)
        assert fracture_letters(b, r, ZONE, SPEC.as_of, CFG) == full
        assert cut == full[: len(cut)] and cut
        assert a.getstate() == b.getstate()
    assert checked > 20


@pytest.mark.parametrize(
    ("day", "clinic"),
    [
        (date(2026, 3, 4), date(2026, 3, 4)),  # a Wednesday
        (date(2026, 3, 7), date(2026, 3, 9)),  # a Saturday: the Monday
        (date(2026, 3, 8), date(2026, 3, 9)),  # a Sunday: the Monday
        (date(2025, 12, 25), date(2025, 12, 29)),  # Christmas, Boxing Day, then the weekend
        (date(2026, 4, 25), date(2026, 4, 27)),  # Anzac Day on a Saturday
        (date(2027, 1, 1), date(2027, 1, 4)),  # New Year's Day on a Friday
    ],
)
def test_a_clinic_runs_on_a_weekday_that_is_not_a_holiday(day: date, clinic: date) -> None:
    assert clinic_day(day) == clinic


# The cohort: the letters in a child's record, and in the files.


@pytest.fixture(scope="module")
def cohort() -> list[PatientRecord]:
    return children_tested(SPEC)


def _frx(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if "-FRX-" in d.id]


def test_the_cohort_carries_the_letters(cohort) -> None:  # type: ignore[no-untyped-def]
    held = 0
    for r in cohort:
        expected = fracture_letters(
            stream(SPEC.seed, "child", int(r.person.id[3:]), "letters"),
            r,
            ZONE,
            SPEC.as_of,
            CFG,
        )
        assert [d.id for d in _frx(r)] == [d.id for d in expected]
        assert list(r.documents) == sorted(r.documents, key=lambda d: d.written)
        held += len(expected)
        if not referrals(r, FRACTURES):  # a buckle fracture, none, or a missed one
            assert not _frx(r)
    assert held > 30


def test_letters_move_no_other_draw(cohort) -> None:  # type: ignore[no-untyped-def]
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(children, "fracture_letters", lambda *_: ())
        without = children_tested(SPEC)
    assert any(_frx(r) for r in cohort)
    for r, w in zip(cohort, without, strict=True):
        assert replace(r, documents=tuple(d for d in r.documents if "-FRX-" not in d.id)) == w


def test_the_letters_are_in_the_feed(cohort, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    some = [r for r in cohort if _frx(r)][:5]
    assert some
    parents = {r.person.relative_of for r in some}  # a child's record names its parent's
    write_cohort([r for r in cohort if r in some or r.person.id in parents], SPEC, tmp_path, True)
    letters = (tmp_path / "letters.hl7").read_bytes().decode("ascii")
    with sqlite3.connect(tmp_path / "cohort.sqlite") as db:
        stored = {i for (i,) in db.execute("SELECT document_id FROM letter_message")}
    for r in some:
        for d in _frx(r):
            assert d.id in stored and d.id in letters
            message = next(m for m in letters.split("MSH|")[1:] if d.id in m)
            prd = next(s for s in message.split("\r") if s.startswith("PRD|IR^"))
            assert d.recipient is not None and d.recipient.provider_number in prd


def test_every_key_of_a_visit_is_read() -> None:
    """A key of child_letters.toml that the code does not read would mislead whoever edits it:
    the last visit discharges the child, so no row says so."""
    read = {"days", "xray", "management", "advice", "next"}
    for fracture in FRACTURES:
        for row in CLINIC[fracture]["visits"]:
            assert set(row) <= read, set(row) - read
        assert "next" not in CLINIC[fracture]["visits"][-1]


def test_a_schedule_names_each_next_visit_and_keeps_its_order() -> None:
    """Every visit but the last says why the child comes back, and its window ends a week before
    the next one opens: a clinic day moves a drawn day on by at most four days (Christmas)."""
    for fracture in FRACTURES:
        visits = CLINIC[fracture]["visits"]
        assert visits
        for row, following in pairwise(visits):
            assert row["next"]
            assert row["days"][1] + 7 <= following["days"][0]
        for row in visits:
            assert row["days"][0] <= row["days"][1]


def _refer_keys(node: object) -> set[str]:
    """The keys of every finding of acute.toml that the GP refers (`action = "refer"`)."""
    if isinstance(node, dict):
        own = {node["key"]} if node.get("action") == "refer" else set()
        return own.union(*(_refer_keys(v) for v in node.values()))
    if isinstance(node, list):
        return set().union(*(_refer_keys(v) for v in node))
    return set()


def test_every_finding_the_gp_refers_has_its_clinic() -> None:
    """A finding referred to the fracture clinic without its table would have no letter, and
    nothing else would say so."""
    assert _refer_keys(childdata.acute()) == FRACTURES


# The wording of the paediatrician's ADHD letters ([paediatrician] of child_letters.toml).


def test_a_wording_for_no_medicine_names_no_drug() -> None:
    """The assessment and an untreated review may have no medicine: their wording has no
    `{drug}`, which would read "on ." for such a child."""
    wording = childdata.letters()["paediatrician"]["wording"]
    for kind in ("assessment", "untreated"):
        assert all("{drug}" not in text for text in wording[kind]), kind


def test_a_wording_names_the_child_once() -> None:
    """A variant that says the child's name twice in a row reads badly ("Jack was seen today.
    Jack has been ...")."""
    for kind, variants in childdata.letters()["paediatrician"]["wording"].items():
        for text in variants:
            assert text.count("{called}") == 1, (kind, text)
