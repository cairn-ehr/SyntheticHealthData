"""A medicine a visit would write that the child is already taking (issue 101). The maintainer,
2026-12-11: usually it is continued; with residual symptoms late in its course, a change is
considered. The record never holds two courses of one medicine at once, whoever started them."""

from __future__ import annotations

import copy
import random
from dataclasses import replace
from datetime import date, timedelta
from itertools import pairwise
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.acute import Illness
from synthetichealthdata.cohort.acute_visits import acute_visits
from synthetichealthdata.cohort.children import draw_child
from synthetichealthdata.cohort.courses import late_in, restarted
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.model import Document, MedicationEntry, PatientRecord
from synthetichealthdata.cohort.narrate import missing_facts
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec

CFG = childdata.acute()
ZONE = ZoneInfo("Australia/Sydney")
DAY = date(2025, 3, 3)
AOM, URTI, TONSILLITIS = "aom", "urti", "tonsillitis"
ANTIBIOTIC = {AOM: "amoxicillin", URTI: "amoxicillin", TONSILLITIS: "phenoxymethylpenicillin"}


def _ill(presentation: str, after: int, treated: bool = True, review: int | None = None) -> Illness:
    """An illness seen `after` days from DAY; its review, `review` days later, finds it no
    better."""
    day = DAY + timedelta(days=after)
    back = day + timedelta(days=review) if review else None
    drug = ANTIBIOTIC[presentation] if treated else None
    return Illness(day, presentation, 2, True, drug, back, bool(review), settling=False)


@pytest.fixture(scope="module")
def child() -> PatientRecord:
    r = draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), 1)
    return replace(
        r,
        person=replace(r.person, birth_date=DAY - timedelta(days=4 * 365)),
        medications=(), documents=(), encounters=(), observations=(), episodes=(),
    )  # fmt: skip


def _seen(child: PatientRecord, *ills: Illness) -> tuple[PatientRecord, dict[str, Document]]:
    """The record after the GP's visits for `ills`, and its notes by what follows `-ACU-`."""
    growth_cfg = childdata.parameters()["growth"]
    record = acute_visits(
        random.Random(3), child, list(ills), draw_growth(random.Random(1), growth_cfg),
        (child.gp,), ZONE, DAY + timedelta(days=90), CFG, growth_cfg, 1.0, 0.0,
        [()] * len(ills), lambda n, *more: random.Random(str((n, *more))),
    )  # fmt: skip
    return record, {d.id.split("-ACU-")[1]: d for d in record.documents}


def test_another_illness_continues_the_course(child: PatientRecord) -> None:
    record, notes = _seen(child, _ill(AOM, 0), _ill(URTI, 3))
    (course,) = record.medications
    assert course.started == DAY
    assert f" - Continue {course.line}, already started on 3 March 2025." in notes["2"].text
    assert notes["2"].facts["medications"] == []
    assert notes["2"].facts["continued"] == course.line
    assert "consider" not in notes["2"].text
    assert notes["1"].facts.get("continued") is None


def test_the_same_illness_late_in_the_course_considers_a_change(child: PatientRecord) -> None:
    """Late is less than 2 days or 25% of the course left (the maintainer, 2026-12-11): the last
    day of a 5-day course, the last two of a 10-day one."""
    for illness, after, late in (
        (AOM, 3, False), (AOM, 4, True),
        (TONSILLITIS, 2, False), (TONSILLITIS, 7, False), (TONSILLITIS, 8, True),
    ):  # fmt: skip
        record, notes = _seen(child, _ill(illness, 0), _ill(illness, after))
        (course,) = record.medications
        assert ("consider a change of medicine" in notes["2"].text) == late, (illness, after)
        assert (f"Day {after + 1} of {course.drug}" in notes["2"].text) == late


def test_late_is_the_same_whatever_the_as_of_date() -> None:
    """A course still running on the as-of date is open in the record; its drawn end is kept."""
    course = _course("amoxicillin", DAY, 5)
    for days, late in ((3, False), (4, True)):
        day = DAY + timedelta(days=days)
        for entry in (course, course.recorded_on(day)):
            assert late_in(entry, day, CFG) == late
    assert not late_in(replace(course, stopped=None), DAY + timedelta(days=99), CFG)


def test_a_course_that_has_ended_is_written_again(child: PatientRecord) -> None:
    record, notes = _seen(child, _ill(AOM, 0), _ill(URTI, 5))
    assert [m.started for m in record.medications] == [DAY, DAY + timedelta(days=5)]
    assert notes["2"].facts.get("continued") is None


def test_a_review_starts_no_medicine_another_visit_wrote(child: PatientRecord) -> None:
    """The review of the first illness falls after the visit for the second, which wrote the
    medicine the review would start: the review says it continues. So does one whose medicine
    was running before the illness began."""
    untreated = _ill(URTI, 1, treated=False, review=3)
    for ills in ((untreated, _ill(AOM, 2)), (_ill(AOM, 0), untreated)):
        record, notes = _seen(child, *ills)
        (course,) = record.medications
        (review,) = [d for k, d in notes.items() if k.endswith("R")]
        assert course.active_on(review.written.date())
        assert "amoxicillin continues" in review.text and review.facts["medications"] == []
        assert review.facts["not_settling"] == "late"


def test_a_rewrite_may_not_drop_a_medicine_continued(child: PatientRecord) -> None:
    _, notes = _seen(child, _ill(AOM, 0), _ill(URTI, 3))
    text = notes["2"].text.replace("amoxicillin", "the antibiotic")
    assert "medicine dropped: amoxicillin" in missing_facts(notes["2"], text)


def _course(drug: str, started: date, days: int) -> MedicationEntry:
    return MedicationEntry(drug, "antibiotic", ("antibiotic",), started,
                           started + timedelta(days=days))  # fmt: skip


def test_a_course_is_restarted_by_one_that_begins_while_it_runs() -> None:
    """What drops a department visit or a ward stay: its own course would overlap one the GP
    wrote later, whose note does not know of it."""
    own = _course("amoxicillin", DAY, 5)
    for after, drug, expected in (
        (1, "amoxicillin", True), (4, "amoxicillin", True), (5, "amoxicillin", False),
        (-9, "amoxicillin", False), (1, "cefalexin", False),
    ):  # fmt: skip
        assert restarted(own, [_course(drug, DAY + timedelta(days=after), 5)]) == expected


def test_no_child_takes_two_courses_of_a_medicine_at_once(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """Over a cohort whose children are ill three times as often, with the department and the
    ward: no two entries of one medicine overlap."""
    cfg = copy.deepcopy(CFG)
    share = cfg["visits"]["acute_share"]
    cfg["visits"]["acute_share"] = 3 * share
    monkeypatch.setattr(childdata, "acute", lambda: cfg)
    records = draw_cohort(CohortSpec(seed=3, patients=1500, child_share=1.0))
    continued = 0
    for r in records:
        by_drug: dict[str, list[MedicationEntry]] = {}
        for m in r.medications:
            by_drug.setdefault(m.drug, []).append(m)
        for entries in by_drug.values():
            spans = sorted((m.started, m.stopped or date.max) for m in entries)
            assert all(b[0] >= a[1] for a, b in pairwise(spans)), (r.person.id, spans)
        for d in r.documents:
            line = d.facts.get("continued")
            if line:
                continued += 1
                day = d.written.date()
                assert any(m.line == line and m.active_on(day) and m.started < day
                           for m in r.medications), d.id  # fmt: skip
    assert continued > 50
