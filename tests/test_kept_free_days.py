"""No one else sees a child in hospital for the admission at the diagnosis of type 1 diabetes
(#108): the fracture clinic, the paediatrician, the collection centre and the X-ray rooms leave
the days of `PatientRecord.kept_free` alone.

Such a meeting needs a child with type 1 diabetes and the other event in the same few days, and a
cohort of 60,000 children had none. So each test draws the event first, keeps free the days about
it, and draws it again on the same stream.
"""

from __future__ import annotations

import copy
import random
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import acute_tests, condition_visits
from synthetichealthdata.cohort.adhd_course import adhd_course, clinic_day_before
from synthetichealthdata.cohort.child_conditions import Course, Treatment
from synthetichealthdata.cohort.child_letters import clinic_day, fracture_letters
from synthetichealthdata.cohort.children import draw_child
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord
from synthetichealthdata.cohort.spec import CohortSpec, stream
from synthetichealthdata.cohort.workdays import is_working_day, working_day
from tests.test_acute_tests import CFG as ACUTE
from tests.test_acute_tests import _illnesses, children_tested
from tests.test_adhd_course import (
    AS_OF,
    CONDITIONS,
    GROWTH_CFG,
    HEAVY,
    ONSET,
    PERSON,
)
from tests.test_child_letters import CFG as LETTERS
from tests.test_child_letters import SPEC, ZONE
from tests.test_condition_visits import _visits


def _stay(day: date, before: int = 1, after: int = 3) -> frozenset[date]:
    """The days of a stay that holds `day`."""
    return frozenset(day + timedelta(days=k) for k in range(-before, after + 1))


def test_a_day_kept_free_is_passed_over_like_a_holiday() -> None:
    friday = date(2026, 12, 4)
    stay = _stay(friday, before=2, after=0)  # Wednesday to Friday
    assert working_day(friday, stay) == date(2026, 12, 5)  # Saturday
    assert clinic_day(friday, stay) == date(2026, 12, 7)  # Monday: a clinic runs no Saturday
    assert clinic_day_before(friday, stay) == date(2026, 12, 1)  # Tuesday
    assert working_day(friday) == clinic_day(friday) == clinic_day_before(friday) == friday


def test_the_fracture_clinic_sees_the_child_after_the_stay() -> None:
    """The visit due in hospital is the next clinic day after it, and the letter before names that
    day; every other visit, and all that is drawn, is as it was."""

    def letters(r: PatientRecord) -> dict[str, Document]:
        rng = stream(SPEC.seed, "test", r.person.id)
        return {d.id: d for d in fracture_letters(rng, r, ZONE, SPEC.as_of, LETTERS)}

    moved = 0
    for r in children_tested(SPEC):
        usual = letters(r)
        for letter in usual.values():
            due = letter.written.date()
            stay = _stay(due)
            after = clinic_day(due, stay)
            if after >= SPEC.as_of:
                continue
            again = letters(replace(r, kept_free=stay))
            assert again.keys() == usual.keys()
            assert again[letter.id].written.date() == after
            for a, b in zip(again.values(), map(usual.get, again), strict=True):
                assert b is not None and a.author == b.author
                assert a.written.time() == b.written.time()
                assert a.written.date() not in stay
                assert a.written == b.written or b.written.date() in stay
                following = a.facts["next_visit"]
                assert following is None or date.fromisoformat(following) not in stay
            moved += 1
    assert moved > 20


@pytest.mark.parametrize("stops", [None, date(2024, 6, 12)])
def test_the_paediatrician_sees_the_child_outside_the_stay(stops: date | None) -> None:
    """Every visit in turn, the assessment and the stop among them, is due in hospital. The course
    up to it is unchanged, the visits stay in order, and none is on a day of the stay. The
    assessment comes before the stay, as the GP files its letter on the diagnosis day; a visit
    after it is later, and the stop earlier or, with no day left before it, later."""
    kinds = set()
    for seed in range(20):

        def course(away: frozenset[date] = frozenset(), seed: int = seed):  # type: ignore[no-untyped-def]
            return adhd_course(
                random.Random(seed), ONSET, Treatment("methylphenidate", stops, True), PERSON,
                HEAVY, 3, 0.8, AS_OF, LETTERS["paediatrician"], CONDITIONS, GROWTH_CFG, away,
            ).visits  # fmt: skip

        usual = course()
        for n, visit in enumerate(usual):
            stay = _stay(visit.day, before=0 if n else 1, after=2 if n else 0)
            again = course(stay)
            assert not {v.day for v in again} & stay
            assert not {v.next_day for v in again} & stay
            days = [v.day for v in again]
            assert days == sorted(set(days))
            assert [v.day for v in again[:n]] == [v.day for v in usual[:n]]
            if n == 0:
                assert again[0].day == clinic_day_before(visit.day, stay)
                assert again[0].filed == ONSET
            elif again[n].kind != "stop":  # a visit moved to the stop's day or past it becomes it
                assert again[n].day == clinic_day(visit.day, stay)
            if stops and visit.kind == "stop":
                assert again[-1].kind == "stop" and again[-1].filed >= stops
            kinds.add(visit.kind)
    assert kinds == {"assessment", "titration", "review"} | ({"stop"} if stops else set())


def test_the_record_gives_the_paediatrician_the_days_of_the_stay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`condition_visits` passes the record's days on to the paediatrician's course."""
    handed = []

    def keeping(*args):  # type: ignore[no-untyped-def]
        handed.append(args[-1])
        return adhd_course(*args)

    monkeypatch.setattr(condition_visits, "adhd_course", keeping)
    child = draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), 1)
    onset = child.person.birth_date + timedelta(days=round(6 * 365.25))
    stay = _stay(onset - timedelta(days=5))
    _visits(
        replace(child, kept_free=stay),
        [Course("adhd", onset, None)],
        onset - timedelta(days=30),
        onset + timedelta(days=300),
    )
    assert handed == [stay]


@pytest.mark.parametrize(
    ("illness", "kind"),
    [("pneumonia", "fbc_crp"), ("pneumonia", "chest_xray"), ("wrist_injury", "wrist_xray")],
)
def test_a_test_sent_before_the_stay_waits_for_the_discharge(illness: str, kind: str) -> None:
    """Blood is collected, and a film taken (its message dates it by its report), on a working day
    after the stay; what they find is unchanged."""
    cfg = copy.deepcopy(ACUTE)
    cfg["presentations"][illness]["tests"] = {kind: 1.0}
    child = draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), 1)

    def sent(r: PatientRecord, k: int) -> tuple[date, object]:
        ill = [_illnesses(child, illness, 200)[k]]
        ((test,),) = acute_tests.tests_for(random.Random(k), r, ill, ZONE, date(2100, 1, 1), cfg)
        assert test.report is not None
        if isinstance(test.report, Episode):
            return test.report.collected.date(), test.report.panels
        return test.report.written.date(), test.report.facts

    for k in range(0, 200, 5):
        usual, found = sent(child, k)
        stay = _stay(usual, before=0)
        day, found_again = sent(replace(child, kept_free=stay), k)
        assert day == working_day(usual, stay) and is_working_day(day)
        assert day > max(stay) and found_again == found
