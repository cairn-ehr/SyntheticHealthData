"""The course of an atrial fibrillation that a hospital finds (issue 20, step F2): what the hospital
does (cohort/fibrillation_stay.py) and how the GP goes on from there (fibrillation_course.py), on
adults of the cohort with the event forced to a day."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from typing import Any

import pytest

from synthetichealthdata.cohort import record_past
from synthetichealthdata.cohort.fibrillation import (
    CONCEPT,
    FOR_THE_RATE,
    Course,
    Route,
    bleeding_score,
    chance,
    score,
)
from synthetichealthdata.cohort.fibrillation_course import REPEAT
from synthetichealthdata.cohort.fibrillation_stay import IN_HOSPITAL, PANELS
from synthetichealthdata.cohort.medicines import _entry
from synthetichealthdata.cohort.model import Admission, PatientRecord
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.repeats import kidney_disease, sorted_out
from tests.fibrillation_cohort import (
    CFG,
    SPEC,
    Drawn,
    anticoagulant_of,
    at,
    before_end,
    days_of,
    end_of,
    everyone,
    forced,
    hospital_on_all,
)

DUE = before_end(300)
ROUTES: tuple[Route, ...] = ("emergency", "admission", "other admission")


@pytest.fixture(scope="module")
def many_hospital() -> Drawn:
    return hospital_on_all()


@cache
def plain_patient() -> int:
    """The first adult of SPEC with atrial fibrillation who is 75 or over with hypertension and
    nothing that changes what a hospital does: no admission, no heart failure, asthma or kidney
    disease, no medicine for the rate, NSAID or antiplatelet, and no result to repeat."""
    for index in everyone()[2]:
        with pytest.MonkeyPatch.context() as patch:
            r, b, c = forced(patch, index, DUE)
        has = {x.concept for x in r.conditions}
        takes = {m.drug_class for m in r.medications}
        if (
            "hypertension" in has
            and not has & {"heart_failure", "asthma", "ckd", "haemodialysis"}
            and not takes & {*FOR_THE_RATE, "nsaid", "antiplatelet"}
            and not r.admissions
            and r.person.death_date is None
            and r.person.age_on(DUE) >= 75
            and b.kidney is b.diabetes is None
            and not any(why == REPEAT for _, _, why in c.collections)
        ):
            return index
    raise AssertionError("no such adult")


def found_at(
    monkeypatch: pytest.MonkeyPatch,
    route: Route,
    due: date = DUE,
    index: int | None = None,
    admission: str | None = None,
    after: int = 0,
    stay_starts: str | None = None,
    takes_nsaid: bool = False,
    rate: int = 80,
    start: float = 0.0,
    **hospital: Any,
) -> tuple[PatientRecord, Baseline, Course]:
    """`plain_patient` (or `index`), whose atrial fibrillation a hospital finds by `route` on `due`.
    With `admission`, an admission of 4 nights for it begins `after` days later; it moves the
    creatinine, and starts a medicine of the class `stay_starts`. `hospital`: its draws."""
    admit: Callable[..., PatientRecord] = record_past._admit

    def with_these(*args: Any) -> PatientRecord:
        record = admit(*args)
        medicines = list(record.medications)
        if takes_nsaid:
            medicines.append(_entry("meloxicam", "nsaid", date(2020, 1, 1), None))
        if admission:
            into = due + timedelta(days=after)
            out = into + timedelta(days=4)
            began = (stay_starts,) if stay_starts else ()
            if stay_starts:
                medicines.append(_entry("bisoprolol", stay_starts, out, None))
            stay = Admission(admission, into, out, began, creatinine_factors=(2.5, 1.4))
            record = replace(record, admissions=(stay,))
        medicines.sort(key=lambda m: (m.started, m.drug))
        return replace(record, medications=tuple(medicines))

    monkeypatch.setattr(record_past, "_admit", with_these)
    return forced(
        monkeypatch, index or plain_patient(), due, rate=rate, start=start,
        symptom=None if route == "other admission" else "palpitations",
        hospital=at(route, **hospital),
    )  # fmt: skip


def by_hospital(c: Course) -> bool:
    return c.decision is not None and c.decision.by_hospital


def test_the_hospital_starts_and_the_gp_sees_the_patient_3_to_10_days_later(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, _, c = found_at(monkeypatch, "emergency", rate=128, starts=0.59)
    assert c.onset.hospital and c.onset.hospital.left and c.decision and c.entry
    left = c.onset.hospital.left
    assert c.diagnosed == c.onset.due == c.entry.onset == DUE
    assert c.decision.by_hospital and c.decision.day == left
    today = {m.drug_class for m in c.started if m.started == left}
    assert today == {"beta_blocker", "anticoagulant"}
    after, *later = c.visits
    assert after.kind == "after hospital"
    assert 3 <= (after.day - left).days <= 14  # a Sunday may move it
    assert not [v for v in later if v.kind == "results"]
    assert c.collections[0][1] == ("TFT",)  # blood count and kidneys were the hospital's


@pytest.mark.parametrize(
    ("route", "starts", "hospital"),
    [
        ("emergency", 0.59, True), ("emergency", 0.61, False),
        ("admission", 0.79, True), ("admission", 0.81, False),
        ("other admission", 0.59, True), ("other admission", 0.61, False),
    ],
)  # fmt: skip
def test_who_starts_the_anticoagulant(
    monkeypatch: pytest.MonkeyPatch, route: Route, starts: float, hospital: bool
) -> None:
    _, _, c = found_at(monkeypatch, route, starts=starts)
    assert c.decision and c.decision.started and c.decision.by_hospital is hospital
    assert len([m for m in c.started if m.drug_class == "anticoagulant"]) == 1


def test_the_hospital_never_starts_where_the_stroke_score_is_not_the_higher(
    many_hospital: Drawn,
) -> None:
    lower = started = 0
    for r, c in many_hospital:
        if c.tests is None or c.hospital_pressure is None:
            assert not by_hospital(c)
            continue
        assert c.onset.hospital and c.onset.hospital.left
        left = c.onset.hospital.left
        results = {x.analyte: x for p in c.tests.panels for x in p.results}
        stroke = score(r, left)[0]
        bleeding = bleeding_score(r, left, c.hospital_pressure[0], results)[0]
        lower += stroke <= bleeding
        started += by_hospital(c)
        assert stroke > bleeding or not by_hospital(c), r.person.id
    assert lower > 10 and started > 30


def test_the_share_treated_is_f1s(many_hospital: Drawn) -> None:
    for r, c in many_hospital:
        d = c.decision
        if d is not None:
            likely = chance(d.stroke[0], d.bleeding[0], r.person.age_on(d.day), CFG)
            assert bool(d.started) == (c.onset.start < likely), r.person.id


def test_after_an_admission_for_it_nothing_is_left_to_ask(monkeypatch: pytest.MonkeyPatch) -> None:
    r, _, c = found_at(monkeypatch, "admission", starts=0.99)
    assert c.collections == () and c.echo == c.onset.due
    assert c.decision and c.decision.day == c.visits[0].day and not c.decision.by_hospital
    assert not any("after hospital discharge" in e.reasons for e in r.episodes)


def test_sent_in_by_the_gp_it_begins_with_that_visit(monkeypatch: pytest.MonkeyPatch) -> None:
    _, _, c = found_at(monkeypatch, "admission", rate=134, sent_in=True)
    assert [v.kind for v in c.visits] == ["sent in", "after hospital"]
    assert c.visits[0].day == c.onset.due


def test_the_hospitals_tests_are_not_in_the_feed(many_hospital: Drawn) -> None:
    for r, c in many_hospital:
        assert c.tests is None or c.tests not in r.episodes
        assert IN_HOSPITAL not in {x for e in r.episodes for x in e.reasons}


@pytest.mark.parametrize("reason", ["acute_kidney_injury", "heart_failure"])
def test_after_a_stay_that_moves_the_creatinine_the_gp_waits_28_days(
    monkeypatch: pytest.MonkeyPatch, reason: str
) -> None:
    _, _, c = found_at(monkeypatch, "other admission", admission=reason, starts=0.0)
    assert c.onset.hospital and c.onset.hospital.left and c.decision
    assert c.tests is None and not c.decision.by_hospital
    collected, panels, _ = c.collections[0]
    assert "EUC" in panels and (collected - c.onset.hospital.left).days >= 28
    assert c.decision.day > collected


def test_a_kidney_injury_before_the_decision_makes_it_wait(monkeypatch: pytest.MonkeyPatch) -> None:
    """Also after an admission for it, where the GP would otherwise decide at the first visit."""
    for route, after in (("emergency", 1), ("emergency", 12), ("admission", 5)):
        with monkeypatch.context() as patch:
            r, _, c = found_at(patch, route, admission="acute_kidney_injury", after=after,
                               starts=0.99, length=0.5)  # fmt: skip
        (injury,) = [a for a in r.admissions if a.reason == "acute_kidney_injury"]
        assert c.decision and c.decision.started
        assert (c.decision.day - injury.discharged).days > 28, route


@pytest.mark.parametrize("keeps", [True, False])
def test_an_nsaid_goes_on_until_the_gp_stops_it(
    monkeypatch: pytest.MonkeyPatch, keeps: bool
) -> None:
    r, _, c = found_at(monkeypatch, "emergency", takes_nsaid=True, keeps_nsaid=keeps)
    (row,) = [m for m in r.medications if m.drug_class == "nsaid"]
    assert c.onset.hospital
    assert row.stopped == (c.visits[0].day if keeps else c.onset.hospital.left)
    assert row.reason_stopped == CFG["reason_stopped_after" if keeps else "reason_stopped"]
    (review,) = [v for v in c.visits if v.kind == "pain review"]
    assert 14 <= (review.day - c.visits[0].day).days <= 35


def test_an_nsaid_taken_on_past_the_end_is_not_stopped(monkeypatch: pytest.MonkeyPatch) -> None:
    r, _, c = found_at(monkeypatch, "emergency", due=before_end(2), takes_nsaid=True)
    (row,) = [m for m in r.medications if m.drug_class == "nsaid"]
    assert by_hospital(c) and c.visits == () and row.stopped is None


def test_on_dialysis_the_hospital_starts_warfarin_and_its_inr_follows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dialysed = next(
        i for i in (2420, 6636) if forced(monkeypatch, i, DUE)[0].person.age_on(DUE) >= 65
    )
    r, _, c = found_at(monkeypatch, "admission", index=dialysed, length=0.0)
    drug = anticoagulant_of(c)
    if c.decision and not c.decision.by_hospital:  # the stroke score is not above the bleeding's
        assert c.decision.stroke[0] <= c.decision.bleeding[0]
    assert r.has("haemodialysis") and drug.drug == "warfarin"
    first = [e.collected.date() for e in r.episodes if "warfarin monitoring" in e.reasons]
    assert 0 < (min(first) - drug.started).days <= 14


def test_a_beta_blocker_of_the_heart_failure_stay_is_the_medicine_for_the_rate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, _, c = found_at(
        monkeypatch, "other admission", admission="heart_failure",
        stay_starts="beta_blocker", rate=130,
    )  # fmt: skip
    assert not [m for m in c.started if m.drug_class in FOR_THE_RATE]


@pytest.mark.parametrize("days", range(1, 15))
def test_found_in_the_last_days_it_is_whole_or_not_there(
    monkeypatch: pytest.MonkeyPatch, days: int
) -> None:
    for route in ROUTES:
        with monkeypatch.context() as patch:
            r, _, c = found_at(patch, route, due=before_end(days))
        if c.diagnosed is None:
            assert route != "emergency" and not r.has(CONCEPT) and not r.admissions
        else:
            assert c.tests and {p.code for p in c.tests.panels} == set(PANELS[route])
            assert c.tests.collected.date() == c.onset.due
            assert all(day < end_of(r) for day in days_of(c))


def test_nothing_shows_it_before_the_hospitals_day(many_hospital: Drawn) -> None:
    for r, c in many_hospital:
        assert c.diagnosed is not None
        ours = {(m.drug, m.started) for m in c.started}
        assert all(m.started >= c.diagnosed for m in r.medications if (m.drug, m.started) in ours)
        assert [x.onset for x in r.conditions if x.concept == CONCEPT] == [c.diagnosed]
        for d in r.documents:
            if d.written.date() < c.diagnosed:
                assert "fibrillation" not in d.text and "irregularly" not in d.text, d.id


def test_later_pulses_go_by_the_rate_at_discharge(many_hospital: Drawn) -> None:
    for r, c in many_hospital:
        assert r.irregular_from and c.onset.hospital
        assert r.irregular_from[1] == c.onset.rate
        assert r.irregular_from[3] == c.onset.hospital.rate_out


def test_a_clear_abnormality_of_the_hospitals_is_repeated(many_hospital: Drawn) -> None:
    """Ruled 2027-01-01 for the GP's own tests. Six weeks after the GP's tests, or after the visit
    where the GP asks for none."""
    seen = 0
    for r, c in many_hospital:
        after = [v.day for v in c.visits if v.kind == "after hospital"]
        if c.tests is None or not after:
            continue
        ill = kidney_disease(r, c.onset.due)
        clear = {p.code for p in c.tests.panels if sorted_out(p.results, ill)[0]}
        again = {p for _, panels, why in c.collections if why == REPEAT for p in panels}
        if clear and after[0] < end_of(r) - timedelta(days=70):
            seen += 1
            assert clear <= again, r.person.id
    assert seen > 10


def test_every_day_of_the_course_is_in_order_and_out_of_hospital(many_hospital: Drawn) -> None:
    for r, c in many_hospital:
        assert c.onset.hospital and c.onset.hospital.left
        mine = [v for v in c.visits if v.kind != "sent in"]
        days = [v.day for v in mine]
        assert len(set(days)) == len(days) and min(days, default=SPEC.as_of) == (
            mine[0].day if mine else SPEC.as_of
        )
        for day in [*days, *(d for d, _, _ in c.collections)]:
            assert day > c.onset.hospital.left
            assert not any(a.admitted <= day <= a.discharged for a in r.admissions), r.person.id
