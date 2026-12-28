"""The rules of ANCA-associated vasculitis that few patients of the test cohort meet, or none, each
replayed by hand on a patient of it (issue 120, step D2): a rule that is only checked where the
cohort has a case passes without one. The rulings are of 2026-12-27; see
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import glomerular, vasculitis, vasculitis_course, vasculitis_notes
from synthetichealthdata.cohort.documents import documents_for
from synthetichealthdata.cohort.medicines import _entry
from synthetichealthdata.cohort.model import Admission
from synthetichealthdata.cohort.monitoring import _episodes
from synthetichealthdata.cohort.vasculitis_course import _days, discharge_medicines, played
from tests.glomerular_cohort import SPEC, START, Anca, anca, end_of
from tests.test_vasculitis_course import (
    DISCHARGE_DRUGS,
    PROPHYLAXIS,
    as_begun,
    own_egfr,
    usual_egfr,
)

CFG = glomerular.parameters()["anca"]


@pytest.fixture(scope="module")
def ill() -> Anca:
    return anca()


class Told(random.Random):
    """A stream that gives the uniform draws it is told, then 0.5."""

    def __init__(self, draws: list[float]) -> None:
        super().__init__()
        self._draws = list(draws)

    def random(self) -> float:
        return self._draws.pop(0) if self._draws else 0.5


def test_the_antibodies_are_reported_before_the_discharge(ill: Anca) -> None:
    """Whatever the first day: also where the shortest stay meets the slowest report over
    Christmas, which no patient of the cohort has."""
    record = replace(next(iter(ill.values()))[0], admissions=())
    first = date(2015, 1, 1)
    while first < date(2031, 1, 1):
        # In the order of `_days`: collected, admitted, the stay, urine, serology.
        days, admission = _days(Told([0.0, 0.0, 0.0, 0.0, 0.999]), record, first, CFG)
        assert days["serology"] < days["discharged"] == admission.discharged, first
        assert 8 <= (days["discharged"] - days["admitted"]).days <= 16, first
        assert days["admitted"] < days["rituximab"] < days["discharged"], first
        first += timedelta(days=1)


def test_the_kidney_review_is_not_on_a_day_with_a_result_to_come(ill: Anca) -> None:
    """The review stages the kidneys by the latest results on file: it moves past a day on which
    blood is collected, or a result of an earlier collection is still to be issued."""
    moved = 0
    for i, (r, _, c) in ill.items():
        end = end_of(r)
        if c.kidney_review >= end:
            continue
        record, usual = as_begun(i, c, end)
        # A medicine whose check of electrolytes is collected on the day of the review.
        started = c.kidney_review - timedelta(days=7)
        made_up = replace(
            _entry("hydrochlorothiazide", "thiazide_diuretic", started, None), check_after=7
        )
        record = replace(record, medications=(*record.medications, made_up))
        record, usual = played(SPEC.seed, record, usual, START, end)
        course = usual.glomerular
        assert isinstance(course, vasculitis.Course)
        if not any(m.started == started for m in record.medications):
            continue  # the kidneys did not allow it
        day = course.kidney_review
        episodes = _episodes(SPEC.seed, record, usual, START, end)
        assert not any(e.collected.date() <= day <= e.issued.date() for e in episodes), i
        assert day > c.kidney_review
        dated = [x.onset for x in record.conditions if x.concept == "ckd"]
        assert dated == [day] * (course.stage is not None and day < end)
        moved += 1
    assert moved > 10


def test_an_admission_without_a_diagnosis_is_an_error(ill: Anca) -> None:
    """Only the vasculitis has a summary of its own: another reason that discharge.py does not
    know must fail, not go without a summary."""
    record = next(r for r, _, c in ill.values() if c.discharged < end_of(r))
    odd = Admission("heart_failur", record.admissions[0].admitted, record.admissions[0].discharged)
    zone = ZoneInfo("Australia/Brisbane")
    with pytest.raises(KeyError, match="heart_failur"):
        documents_for(replace(record, admissions=(odd,)), random.Random(1), zone, SPEC.as_of)


def test_no_ace_inhibitor_or_arb_comes_back_with_a_high_potassium(
    ill: Anca, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nobody in the cohort has a potassium over the limit at the first letter: with a limit of
    0 everybody has. What else was withheld still comes back by its eGFR."""
    monkeypatch.setattr(vasculitis_course, "_potassium_limit", lambda: 0.0)
    refused = others = 0
    for i, (r, _, c) in ill.items():
        end = end_of(r)
        classes = {m.drug: m.drug_class for m in r.medications if m.stopped == c.admitted}
        blockers = [drug for drug in c.back if classes[drug] == "acei_arb"]
        if not blockers:
            continue
        record, usual = as_begun(i, c, end)
        record, usual = played(SPEC.seed, record, usual, START, end)
        course = usual.glomerular
        assert isinstance(course, vasculitis.Course)
        assert set(course.back) == set(c.back) - set(blockers)
        for drug in blockers:
            rows = [m for m in record.medications if m.drug == drug and m.stopped == c.admitted]
            assert [m.reason_stopped for m in rows] == [CFG["not_restarted"]]
            assert not any(
                m.drug_class == "acei_arb" and m.started >= c.admitted for m in record.medications
            )
        refused += len(blockers)
        others += len(course.back)
    assert refused > 5 and others > 0


def test_no_prophylaxis_at_a_low_egfr(ill: Anca) -> None:
    """Nobody in the cohort leaves hospital with an eGFR under 15, so by hand."""
    r, c = next(
        (r, c)
        for r, _, c in ill.values()
        if c.discharged < end_of(r) and not r.allergic_to("sulfonamide_antibiotics")
    )
    for low in (True, False):
        drugs = {m.drug for m in discharge_medicines(r, c, low, [1.0] * len(CFG["medicines"]))}
        assert drugs == {*DISCHARGE_DRUGS} | (set() if low else {PROPHYLAXIS})


def test_each_class_the_design_names_stops_at_the_admission(ill: Anca) -> None:
    """No patient of the cohort takes a diuretic or a mineralocorticoid antagonist at the
    admission, so each is taken by hand: withheld, and an NSAID stopped for good."""
    made_up = {
        "furosemide": ("loop_diuretic", "withheld_reason"),
        "spironolactone": ("mra", "withheld_reason"),
        "hydrochlorothiazide": ("thiazide_diuretic", "withheld_reason"),
        "ibuprofen": ("nsaid", "ceased_reason"),
    }
    tried = 0
    for i, (r, _, c) in ill.items():
        end = end_of(r)
        if c.admitted >= end:
            continue
        record, usual = as_begun(i, c, end)
        before = c.admitted - timedelta(days=100)
        entries = tuple(_entry(drug, cls, before, None) for drug, (cls, _) in made_up.items())
        record = replace(record, medications=(*record.medications, *entries))
        record, usual = played(SPEC.seed, record, usual, START, end)
        course = usual.glomerular
        assert isinstance(course, vasculitis.Course)
        for drug, (_, reason) in made_up.items():
            (row,) = [m for m in record.medications if m.drug == drug and m.started == before]
            assert row.stopped == c.admitted and drug in course.stopped
            # One that does not come back with the first letter has that as its reason.
            assert row.reason_stopped in (CFG[reason], CFG["not_restarted"])
        assert not any(
            m.drug == "ibuprofen" and m.started >= c.admitted for m in record.medications
        )
        tried += 1
    assert tried > 40


def test_the_kidneys_settle_no_lower_than_the_least(
    ill: Anca, monkeypatch: pytest.MonkeyPatch
) -> None:
    """In the cohort no patient's draw reaches the least eGFR the kidneys settle at (15). With a
    least of 45 many do: none settles under it, but for a patient whose own kidneys give less."""
    least = 45
    monkeypatch.setitem(CFG, "egfr_least", least)
    held = 0
    for i, (r, b, c) in ill.items():
        end = end_of(r)
        _, usual = as_begun(i, c, end)
        course = usual.glomerular
        assert isinstance(course, vasculitis.Course)
        if course.discharged + timedelta(days=course.settles_days) > end:
            continue  # the history ends before the kidneys have settled
        assert usual_egfr(usual, course, end) >= min(least, own_egfr(usual, end)) - 1e-6
        held += usual_egfr(b, c, end) < least - 1 <= own_egfr(usual, end)
    assert held > 10


def test_a_urine_culture_of_the_weeks_before_is_left_out(ill: Anca) -> None:
    """None of the cohort's other cultures falls in those weeks, so three made up: only the one
    from 14 days before the first visit to the admission goes, and no other kind of report."""
    r, c = next((r, c) for r, _, c in ill.values() if r.documents)
    days = {"long before": -15, "just before": -3, "after": 60}
    reports = tuple(
        replace(
            r.documents[0],
            id=name,
            facts={"procedure": kind, "collected": (c.first + timedelta(days=n)).isoformat()},
        )
        for kind in ("URINEMCS", "CXR")
        for name, n in days.items()
    )
    kept = vasculitis_notes.cultures(c, reports)
    assert [(d.facts["procedure"], d.id) for d in kept] == [
        ("URINEMCS", "long before"),
        ("URINEMCS", "after"),
        *(("CXR", name) for name in days),
    ]
