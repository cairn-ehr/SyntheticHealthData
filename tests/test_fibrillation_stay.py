"""Atrial fibrillation found by a hospital (issue 20, step F2): the draws of a hospital route and
the visit or stay it puts on the record (cohort/fibrillation_stay.py), on hand-made records, and
how the hospital then holds the patient."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from typing import Any

import pytest

from synthetichealthdata.cohort import fibrillation_course
from synthetichealthdata.cohort.fibrillation import CONCEPT, Onset, Route
from synthetichealthdata.cohort.fibrillation_stay import at_hospital, settled
from synthetichealthdata.cohort.model import Admission, PatientRecord
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import parameters
from tests.fibrillation_cohort import CFG, SPEC, at, before_end, everyone
from tests.test_fibrillation import _record

END = date(2025, 12, 1)
DUE = date(2025, 5, 13)
EVENT = Onset(DUE, None, 80, 0.5, 0.5, (0.5, 0.5, 0.5, 0.5), 0.5)


def onset(**draws: Any) -> Onset:
    """A hospital's find: with palpitations, on `DUE`, but for `draws`."""
    return replace(EVENT, symptom="palpitations", **draws)


def _adult(age: int, admissions: tuple[Admission, ...] = ()) -> PatientRecord:
    """An adult of that age from January 2025 on, with these admissions."""
    return replace(_record(age), admissions=admissions)


def test_the_rate_found_during_another_admission_has_the_ruled_curve() -> None:
    found = [
        at_hospital(random.Random(i), EVENT, "other admission", True, CFG) for i in range(20000)
    ]
    rates = sorted(o.rate for o in found)
    quartiles = [rates[int(q * len(rates))] for q in (0.25, 0.5, 0.75)]
    assert quartiles == pytest.approx([98, 111, 125], abs=2)


@pytest.mark.parametrize(("city", "sent"), [(True, 0.3), (False, 0.5)])
def test_of_those_who_come_for_it_as_many_are_fast_as_published(city: bool, sent: float) -> None:
    """72% at 100 or more, with those a GP sends in, who are all over 110 (ruled 2027-01-02)."""
    onsets = [at_hospital(random.Random(i), EVENT, "emergency", city, CFG) for i in range(20000)]
    hospitals = [(o, o.hospital) for o in onsets if o.hospital]
    assert len(hospitals) == 20000
    assert sum(o.rate >= 100 for o in onsets) / 20000 == pytest.approx(0.72, abs=0.015)
    assert all(o.rate > 110 for o, h in hospitals if h.sent_in)
    # Some come by themselves with a fast rate, in the cities and outside them.
    assert sum(o.rate > 110 for o, h in hospitals if not h.sent_in) > 2000
    assert all(h.rate_out <= min(110, o.rate) for o, h in hospitals)
    # Nobody is sent home on a new medicine for the rate with a slow pulse (ruled 2027-01-02).
    assert all(h.rate_out >= 50 for o, h in hospitals if o.rate >= 50)
    assert sum(h.sent_in for _, h in hospitals) / 20000 == pytest.approx(sent, abs=0.01)
    assert None not in {o.symptom for o in onsets}


def test_outside_the_cities_more_are_sent_in() -> None:
    onsets = [at_hospital(random.Random(i), EVENT, "admission", False, CFG) for i in range(5000)]
    sent = sum(o.hospital.sent_in for o in onsets if o.hospital)
    assert sent / 5000 == pytest.approx(0.5, abs=0.02)


def test_found_during_another_admission_is_without_symptoms_and_never_sent_in() -> None:
    for i in range(500):
        o = at_hospital(random.Random(i), EVENT, "other admission", False, CFG)
        assert o.symptom is None and o.hospital and not o.hospital.sent_in


def test_an_admission_for_it_is_1_to_5_nights_and_a_department_visit_is_no_admission() -> None:
    nights: Counter[int] = Counter()
    for u in (0.0, 0.3, 0.5, 0.7, 0.99):
        r, o = settled(_adult(74), onset(hospital=at("admission", length=u)), END)
        (a,) = r.admissions
        assert o.hospital
        assert (a.reason, a.admitted, a.discharged) == (
            CONCEPT, o.hospital.arrived, o.hospital.left,
        )  # fmt: skip
        nights[(a.discharged - a.admitted).days] += 1
    assert set(nights) == {1, 2, 3, 4, 5}
    r, o = settled(_adult(74), onset(hospital=at("emergency")), END)
    assert r.admissions == () and o.hospital
    assert o.hospital.arrived == o.hospital.left == o.due


def test_another_admission_is_the_one_there_is_or_a_pneumonia() -> None:
    there = Admission("heart_failure", DUE - timedelta(days=60), DUE - timedelta(days=55))
    r, o = settled(_adult(74, (there,)), onset(hospital=at("other admission", found=0.99)), END)
    assert r.admissions == (there,) and o.due == there.admitted + timedelta(days=2)
    r, o = settled(_adult(74), onset(hospital=at("other admission", found=0.0)), END)
    (brought,) = r.admissions
    assert brought.reason == "pneumonia" and o.due == brought.admitted == DUE
    assert 3 <= (brought.discharged - brought.admitted).days <= 7


def test_an_admission_from_before_65_is_not_the_one() -> None:
    early = Admission("heart_failure", DUE - timedelta(days=700), DUE - timedelta(days=695))
    r, o = settled(_adult(66, (early,)), onset(hospital=at("other admission")), END)
    assert [a.reason for a in r.admissions] == ["heart_failure", "pneumonia"]
    assert r.person.age_on(o.due) >= 65


@pytest.mark.parametrize("route", ["emergency", "admission"])
@pytest.mark.parametrize("gap", [-70, -61, -60, -10, 0, 2, 4, 6])
def test_stays_do_not_overlap_or_crowd(route: Route, gap: int) -> None:
    """`gap`: from the day drawn to the own admission, 4 days long."""
    own = Admission("acute_kidney_injury", DUE + timedelta(days=gap), DUE + timedelta(days=gap + 4))
    r, o = settled(_adult(74, (own,)), onset(hospital=at(route)), END)
    h = o.hospital
    assert h and h.arrived and h.left
    assert h.left < own.admitted or h.arrived > own.discharged + timedelta(days=60)
    assert list(r.admissions) == sorted(r.admissions, key=lambda a: a.admitted)


def test_a_pneumonia_brought_soon_after_a_stay_from_before_65_is_moved_too() -> None:
    """65 on 1 January 2025, out of hospital three days before, and the day drawn 12 later."""
    early = Admission("acute_kidney_injury", date(2024, 12, 24), date(2024, 12, 29))
    drawn = onset(due=date(2025, 1, 10), hospital=at("other admission", found=0.0))
    r, o = settled(_adult(65, (early,)), drawn, END)
    assert [a.reason for a in r.admissions] == ["acute_kidney_injury", "pneumonia"]
    assert o.due == r.admissions[1].admitted == early.discharged + timedelta(days=61)


def test_a_stay_moved_past_the_end_is_found_at_the_other_one() -> None:
    own = Admission("pneumonia", END - timedelta(days=50), END - timedelta(days=46))
    drawn = onset(due=END - timedelta(days=20), hospital=at("admission"))
    r, o = settled(_adult(74, (own,)), drawn, END)
    assert r.admissions == (own,) and o.symptom is None
    assert o.hospital and o.hospital.route == "other admission"
    assert own.admitted <= o.due <= own.discharged


def test_a_stay_that_is_not_over_at_the_end_leaves_no_trace() -> None:
    record = _adult(74)
    routes: tuple[Route, ...] = ("admission", "other admission")
    for route in routes:
        r, o = settled(record, onset(due=END - timedelta(days=1), hospital=at(route)), END)
        assert r == record and o.hospital and o.hospital.arrived is None


def test_a_gp_sends_in_on_a_working_day() -> None:
    sunday, monday = date(2025, 3, 16), date(2025, 3, 17)
    _, o = settled(_adult(74), onset(due=sunday, hospital=at("emergency", sent_in=True)), END)
    assert o.hospital and o.due == o.hospital.arrived == monday
    _, o = settled(_adult(74), onset(due=sunday, hospital=at("emergency")), END)
    assert o.due == sunday


def test_a_find_of_the_gp_is_left_as_it_is() -> None:
    record = _adult(74)
    assert settled(record, EVENT, END) == (record, EVENT)


# --- On a drawn patient: how the hospital holds them. ---


def _at_hospital(
    monkeypatch: pytest.MonkeyPatch, index: int, route: Route, due: date
) -> tuple[PatientRecord, Onset]:
    """The adult `index` of SPEC with identity noise, whose atrial fibrillation this route finds on
    `due`, and the event as it is settled."""
    drawn = onset(due=due, hospital=at(route))
    seen: list[Onset] = []

    def played(seed: int, event: Onset, record: PatientRecord, usual: Any, *_: Any) -> Any:
        seen.append(event)
        return record, usual

    monkeypatch.setattr(fibrillation_course, "begins", lambda *_, **__: (drawn, 9.0))
    monkeypatch.setattr(fibrillation_course, "played", played)
    record, _ = draw_patient(replace(SPEC, identity_noise=1.0), index)
    return record, seen[-1]


def _older(admitted: bool) -> list[int]:
    """The adults with atrial fibrillation who are 75 or over, with an admission of their own in
    the history or without one."""
    wanted = []
    for i in everyone()[2]:
        record, _ = draw_patient(SPEC, i)
        own = [a for a in record.admissions if a.discharged < before_end(400)]
        alive = record.person.death_date is None
        fits = bool(own) if admitted else not record.admissions
        if alive and fits and record.person.age_on(SPEC.as_of) >= 75:
            wanted.append(i)
    return wanted


def test_an_emergency_visit_makes_the_patient_known_to_the_hospital(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def since(record: PatientRecord) -> date | None:
        (held,) = [x for x in record.registrations if x.kind == "hospital"]
        return held.valid_from

    record, event = _at_hospital(monkeypatch, _older(False)[0], "emergency", before_end(200))
    assert record.admissions == () and event.hospital
    assert since(record) == event.hospital.arrived == before_end(200)
    record, event = _at_hospital(monkeypatch, _older(True)[0], "emergency", before_end(200))
    assert event.hospital and event.hospital.arrived == before_end(200)
    (own,) = record.admissions
    assert since(record) in {own.admitted, own.admitted + timedelta(days=1),
                             own.admitted + timedelta(days=2)}  # fmt: skip


def test_nobody_is_admitted_for_it_unidentified(monkeypatch: pytest.MonkeyPatch) -> None:
    """Were every admission one of an unidentified patient, an admission for atrial fibrillation
    would still not be: the patient comes with a symptom they describe. A pneumonia's is."""
    monkeypatch.setitem(parameters()["identity"]["unidentified"], "share_of_admissions", 1.0)
    indices = _older(False)[:20]
    routes: tuple[Route, ...] = ("admission", "other admission")
    for route in routes:
        for i in indices:
            record, event = _at_hospital(monkeypatch, i, route, before_end(200))
            assert event.hospital and event.hospital.arrived
            unknown = {x.valid_from for x in record.registrations if x.kind == "unidentified"}
            assert (event.hospital.arrived in unknown) is (route == "other admission")
