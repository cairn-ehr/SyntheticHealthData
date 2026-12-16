"""Type 1 diabetes in the GP's record: diagnosed at a hospital admission, its medicines started
there, the GP's first visit after the discharge, and the later change to a pump
(cohort/condition_visits.py with cohort/diabetes_admission.py)."""

from __future__ import annotations

import random
from datetime import date, timedelta
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.child_conditions import Course
from synthetichealthdata.cohort.condition_visits import TO_PUMP
from synthetichealthdata.cohort.diabetes_admission import DiabetesAdmission, draw_admission
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec
from synthetichealthdata.cohort.workdays import working_day
from tests.test_condition_visits import _at, _notes, _visits

SPEC = CohortSpec(seed=11, patients=60, child_share=1.0)


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    return draw_cohort(SPEC)


def _stay(r: PatientRecord, onset: date, seed: int) -> DiabetesAdmission:
    return draw_admission(
        random.Random(seed), r.person.birth_date, onset, frozenset(),
        ZoneInfo("Australia/Brisbane"), childdata.diabetes(), childdata.ed(), childdata.ward(),
    )  # fmt: skip


def test_type_1_diabetes_starts_in_hospital_and_is_reviewed(children) -> None:  # type: ignore[no-untyped-def]
    """Type 1 diabetes is on record from the day of arrival at the admission that diagnosed it,
    with insulin glargine, insulin aspart and a glucagon kit started that day (no insulin dose
    written). The GP's first note is the visit after the discharge, which starts nothing; the
    reviews, about once in two years, continue what the child is on that day. A child drawn for
    a pump changes on the day its letter is filed: the pens stop, the glucagon stays."""
    r = next(c for c in children if 10 <= c.person.age_on(SPEC.as_of) < 11)
    onset = _at(r, 6.0)
    reviews = 0
    for seed in range(40):
        stay = _stay(r, onset, seed)
        pump = working_day(onset + timedelta(days=400)) if seed % 2 else None
        course = Course("type_1_diabetes", onset, None)
        record = _visits(r, [course], onset - timedelta(days=30), SPEC.as_of, stay.away, seed,
                         admission=stay, pump=pump)  # fmt: skip
        (entry,) = record.conditions
        assert entry.onset == stay.arrived.date()
        started = [m for m in record.medications if m.started == entry.onset]
        assert {m.drug for m in started} == {"insulin glargine", "insulin aspart", "glucagon"}
        for m in started:
            assert m.pbs_code and (m.strength is None) == (m.drug_class == "insulin"), m
            assert m.drug_class == "glucagon" or "diabetes team" in m.directions
        now = record.taking(SPEC.as_of)
        if pump:
            assert {(m.drug, m.started) for m in now} == {
                ("insulin aspart", pump),
                ("glucagon", entry.onset),
            }
            assert all("pump" in m.directions for m in now if m.drug_class == "insulin")
            stopped = [m for m in record.medications if m.stopped]
            assert {m.drug for m in stopped} == {"insulin glargine", "insulin aspart"}
            assert all((m.stopped, m.reason_stopped) == (pump, TO_PUMP) for m in stopped)
        else:
            assert sorted(m.line for m in now) == sorted(m.line for m in started)
        first, *later = _notes(record)
        assert first.facts["visit"] == "diagnosis"
        assert first.written.date() >= stay.gp_visit > stay.home
        assert sorted(first.facts["plan_medicines"]) == sorted(
            f"Continue {m.line} (started in hospital)." for m in started
        )
        assert not any(d.written.date() in stay.away for d in record.documents)
        for note in later:
            day = note.written.date()
            assert note.facts["visit"] == "review" and day > first.written.date()
            assert sorted(note.facts["plan_medicines"]) == sorted(
                f"Continue {m.line}." for m in record.medications if m.active_on(day)
            )
        reviews += len(later)
    # 0.5 reviews a year over 40 records of 4 years.
    # (The child is 10: 4 to 5 years of reviews, so 80 to 100 expected; half the rate fails.)
    assert 60 <= reviews <= 125


def test_type_1_diabetes_is_not_on_record_while_the_child_is_in_hospital(children) -> None:  # type: ignore[no-untyped-def]
    """The condition and its medicines join the record at the discharge (#96: the summary is
    written then); the first visit is not yet made the day after."""
    r = next(c for c in children if 10 <= c.person.age_on(SPEC.as_of) < 11)
    onset = _at(r, 6.0)
    stay = _stay(r, onset, 3)
    course = Course("type_1_diabetes", onset, None)
    start = onset - timedelta(days=30)
    inside = _visits(r, [course], start, stay.home, stay.away, admission=stay)
    assert inside.conditions == () and inside.medications == () and inside.documents == ()
    home = _visits(r, [course], start, stay.home + timedelta(days=1), stay.away, admission=stay)
    assert [c.concept for c in home.conditions] == ["type_1_diabetes"]
    assert len(home.medications) == 3 and home.documents == ()
