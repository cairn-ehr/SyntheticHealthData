"""The household of a child with post-streptococcal glomerulonephritis (issue 120, step R3): the
brothers and sisters who are patients of the clinic are examined, and given penicillin by their
state's rule."""

from __future__ import annotations

import random
from collections.abc import Iterator
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import apsgn, apsgn_household, childdata
from synthetichealthdata.cohort.apsgn_household import Contact
from synthetichealthdata.cohort.children import draw_child, with_households
from synthetichealthdata.cohort.courses import _course
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.model import Document, Encounter, MedicationEntry, PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.skin_sores import INJECTION, with_medicines
from synthetichealthdata.cohort.spec import CohortSpec, is_child
from synthetichealthdata.cohort.workdays import is_working_day

CFG = childdata.apsgn()
SORES = childdata.skin_sores()
SPEC = CohortSpec(seed=4, patients=600, remote="Aurukun")
ZONE = ZoneInfo("Australia/Brisbane")
END = date(2026, 1, 1)
DUE = date(2025, 3, 4)
"""A Tuesday: the day the household is asked to come."""
CASE = "SHD000999-GN-1"
"""The note of the brother's or sister's diagnosis."""


def _child(base: PatientRecord, state: str = "QLD", years: float = 9) -> PatientRecord:
    """`base` as a child of `years` on `DUE` in `state`, with nothing in the record."""
    birth = DUE - timedelta(days=round(years * 365.25) + 100)
    return replace(
        base, person=replace(base.person, state=state, birth_date=birth), encounters=(),
        documents=(), medications=(), observations=(), episodes=(), conditions=(),
        immunisations=(), kept_free=frozenset(),
    )  # fmt: skip


def _seen(record: PatientRecord, n: int, contacts: tuple[Contact, ...] = (Contact(CASE, DUE),),
          as_of: date = END) -> PatientRecord:  # fmt: skip
    """`record` seen as a household contact, drawn on the streams of `n`."""
    growth_cfg = childdata.parameters()["growth"]
    return apsgn_household.contact_record(
        lambda *step: random.Random(f"{n} {step}"), record,
        draw_growth(random.Random(n), growth_cfg), (record.gp,), ZONE, as_of, contacts, CFG, SORES,
        childdata.acute(), growth_cfg, 0.75, 0.0,
    )  # fmt: skip


@pytest.fixture(scope="module")
def base() -> PatientRecord:
    return next(draw_child(SPEC, i) for i in range(1, SPEC.patients + 1) if is_child(SPEC, i))


def _injection(day: date) -> MedicationEntry:
    """An injection of penicillin given for skin sores on `day`."""
    given = _course(random.Random(0), INJECTION, SORES["regimens"][INJECTION], 27.8, 9, day, True,
                    with_medicines(childdata.acute(), SORES), 0.0)  # fmt: skip
    assert given is not None
    return given


def test_the_household_comes_for_the_share_of_the_series_within_five_days(
    base: PatientRecord,
) -> None:
    at = datetime.combine(DUE, time(9), ZONE)
    note = Document(CASE, "progress_note", at, base.gp, "", "", {"notified": True})
    found = [apsgn_household.drawn(random.Random(k), note, CFG) for k in range(4000)]
    came = [c for c in found if c is not None]
    # Cropp 2025: household contacts were documented for 43 of the 68 cases traced.
    assert len(came) / 4000 == pytest.approx(43 / 68, abs=0.03)
    assert {c.of for c in came} == {CASE}
    assert {(c.due - DUE).days for c in came} == {1, 2, 3, 4, 5}
    # No contact is traced where the illness is not notifiable (ruled 2026-12-19).
    quiet = replace(note, facts={"notified": False})
    assert not any(apsgn_household.drawn(random.Random(k), quiet, CFG) for k in range(200))


def test_a_contact_is_examined_and_nothing_is_found(base: PatientRecord) -> None:
    child = _child(base)
    records = [_seen(child, n) for n in range(300)]
    sores = 0
    for r in records:
        [visit], [note] = r.encounters, r.documents
        day = visit.when.date()
        assert visit.id == f"{r.person.id}-K001" and visit.document_id == note.id
        assert note.id == f"{r.person.id}-GNH-1" and note.written == visit.when
        assert is_working_day(day) and DUE <= day < END
        assert note.facts["contact_of"] == CASE
        assert (
            "Household contact of a child with post-streptococcal glomerulonephritis" in note.text
        )
        assert "Urine dipstick: no blood, no protein." in note.text
        measured = {o.kind: o for o in r.observations}
        assert set(measured) == {"weight", "blood_pressure"}
        assert f"Weight {measured['weight'].value:g} kg" in note.text
        pressure = measured["blood_pressure"]
        assert f"BP {pressure.value}/{pressure.value2}" in note.text
        age = (day - r.person.birth_date).days / 365.25
        assert pressure.value < apsgn.p95(r.person.sex, age, CFG)
        sores += note.facts["sores"]
        assert ("crusted sores" in note.text) == note.facts["sores"]
    # Bowen 2015: at any time 44.5% of the children of remote communities have skin sores.
    assert sores / 300 == pytest.approx(0.445, abs=4 * (0.445 * 0.555 / 300) ** 0.5)


@pytest.mark.parametrize(
    ("state", "years", "without_sores"),
    [
        ("QLD", 9, True), ("QLD", 16, True), ("QLD", 0.3, False),
        ("NT", 9, True), ("NT", 16, False), ("NT", 0.3, False), ("WA", 9, False),
    ],
)  # fmt: skip
def test_penicillin_is_given_by_the_states_rule(
    base: PatientRecord, state: str, years: float, without_sores: bool
) -> None:
    """Every state treats a contact with sores; the Territory also every contact aged 1 to 14,
    Queensland every contact aged 1 to 17, the Kimberley no other."""
    child = _child(base, state, years)
    seen = [_seen(child, n) for n in range(40)]
    assert {r.documents[0].facts["sores"] for r in seen} == {True, False}
    for r in seen:
        note = r.documents[0]
        given = note.facts["sores"] or without_sores
        assert [m.drug for m in r.medications] == [INJECTION] * given
        assert note.facts["medications"] == [m.line for m in r.medications]
        assert ("given today" in note.text) == given
        if given:
            assert r.medications[0].started == note.written.date()
            assert r.medications[0].line in note.text


def test_an_injection_of_the_last_four_weeks_is_not_given_again(base: PatientRecord) -> None:
    recent, old = _injection(DUE - timedelta(days=10)), _injection(DUE - timedelta(days=40))
    for n in range(10):
        again = _seen(replace(_child(base), medications=(recent,)), n)
        assert again.medications == (recent,)
        assert "not repeated" in again.documents[0].text
        assert again.documents[0].facts["medications"] == []
        assert len(_seen(replace(_child(base), medications=(old,)), n).medications) == 2
        # Only a child who would have had it is told so: the Kimberley gives none without sores.
        west = _seen(replace(_child(base, "WA"), medications=(recent,)), n).documents[0]
        assert ("not repeated" in west.text) == west.facts["sores"]
        assert ("No penicillin needed" in west.text) != west.facts["sores"]


def test_a_child_with_the_illness_is_no_contact(base: PatientRecord) -> None:
    child = _child(base)
    before = datetime.combine(DUE - timedelta(days=60), time(9), ZONE)
    own = Document(f"{child.person.id}-GN-1", "progress_note", before, child.gp, "", "", {})
    ill = replace(child, documents=(own,))
    assert _seen(ill, 1) is ill


def test_a_child_born_after_the_illness_is_no_contact(base: PatientRecord) -> None:
    unborn = _child(base, years=-1)
    assert unborn.person.birth_date > DUE + timedelta(days=30)
    assert _seen(unborn, 1) is unborn


def test_the_visit_is_on_a_free_day_before_the_as_of_date(base: PatientRecord) -> None:
    child = _child(base)
    busy = Encounter("x", datetime.combine(DUE, time(9), ZONE), child.gp, "in_person", "review")
    later = _seen(replace(child, encounters=(busy,)), 1)
    assert [e.when.date() for e in later.encounters] == [DUE, DUE + timedelta(days=1)]
    assert _seen(child, 1, as_of=DUE) is child


def test_two_cases_in_a_household_bring_two_visits(base: PatientRecord) -> None:
    second = Contact("SHD000998-GN-1", DUE + timedelta(days=200))
    both = _seen(_child(base), 1, (second, Contact(CASE, DUE)))
    assert [e.id[-5:] for e in both.encounters] == ["-K001", "-K002"]
    assert [d.id[-6:] for d in both.documents] == ["-GNH-1", "-GNH-2"]
    assert [d.facts["contact_of"] for d in both.documents] == [CASE, second.of]
    # Each visit has a stream of its own: the first is as it is without the second.
    assert both.documents[0] == _seen(_child(base), 1).documents[0]


@pytest.fixture(scope="module")
def cohort() -> Iterator[list[PatientRecord]]:
    """A community with fifty times the illness, so that many households have a case. The
    figure stays patched for the module: the tests below draw children again."""
    patch = pytest.MonkeyPatch()
    often = CFG | {"rate": CFG["rate"] | {"cape_york_torres_strait": 20_000}}
    patch.setattr(childdata, "apsgn", lambda: often)
    yield draw_cohort(SPEC)
    patch.undo()


def _own(record: PatientRecord, part: str) -> list[Document]:
    return [d for d in record.documents if part in d.id]


def test_the_brothers_and_sisters_of_a_case_are_seen(cohort: list[PatientRecord]) -> None:
    by_id = {r.person.id: r for r in cohort}
    seen = [(r, d) for r in cohort for d in _own(r, "-GNH-")]
    assert len(seen) >= 10
    for r, note in seen:
        case = by_id[note.facts["contact_of"].split("-")[0]]
        [first] = _own(case, "-GN-1")
        assert first.id == note.facts["contact_of"] and case is not r
        assert case.person.relative_of == r.person.relative_of is not None
        assert (note.written.date() - first.written.date()).days >= 1
        assert not _own(r, "-GN-1")
    # A household comes whole or not at all (but for a visit that the as-of date cuts off).
    came = {note.facts["contact_of"] for _, note in seen}
    households = 0
    for case in cohort:
        first = next(iter(_own(case, "-GN-1")), None)
        if first is None or first.written.date() > SPEC.as_of - timedelta(days=30):
            continue
        # The brothers and sisters born by then, but for one with the illness or type 1 diabetes.
        others = [
            r for r in cohort
            if r is not case and case.person.relative_of and not _own(r, "-GN-1")
            and r.person.relative_of == case.person.relative_of and r.person.relation == "child"
            and r.person.birth_date < first.written.date()
            and not any(c.concept == "type_1_diabetes" for c in r.conditions)
        ]  # fmt: skip
        households += bool(others)
        for r in others:
            asked = any(d.facts["contact_of"] == first.id for d in _own(r, "-GNH-"))
            assert asked == (first.id in came), (case.person.id, r.person.id)
    assert 0 < len(came) < households


def test_no_two_visits_of_a_contact_share_a_day(cohort: list[PatientRecord]) -> None:
    for r in cohort:
        if _own(r, "-GNH-"):
            days = [e.when.date() for e in r.encounters]
            assert len(days) == len(set(days)), r.person.id


def test_a_child_who_is_no_contact_is_as_drawn_alone(cohort: list[PatientRecord]) -> None:
    alone = [i for i in range(1, 121) if is_child(SPEC, i) and not _own(cohort[i - 1], "-GNH-")]
    assert len(alone) >= 10
    for i in alone[:25]:
        assert cohort[i - 1] == draw_child(SPEC, i)


def test_an_ordinary_cohort_has_no_households_to_see() -> None:
    spec = CohortSpec(seed=4, patients=40)
    records = draw_cohort(spec)
    assert with_households(spec, records) is records
    assert not any(_own(r, "-GNH-") for r in records)
