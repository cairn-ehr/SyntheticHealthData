"""Route 4's course taken over by the ward (children's admissions, 4d): the GP's amoxicillin
stops on admission or runs on, and no course of a drug overlaps another of the same drug
(cohort/ward_summaries.py). Moved from test_ward_summaries.py, whose helpers it uses."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime, timedelta
from itertools import pairwise

from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.model import MedicationEntry, PatientRecord
from synthetichealthdata.cohort.rendering import _day
from synthetichealthdata.cohort.spec import stream
from synthetichealthdata.cohort.ward_summaries import TAKEN_OVER, ward_record
from tests.test_ward_routes import FIRST, GP, _reviewed
from tests.test_ward_summaries import (
    ACUTE,
    CONDITIONS,
    ED,
    GROWTH_CFG,
    UNCODED,
    WARD,
    ZONE,
    Admitted,
    _course_of,
    _shown,
    _ward_docs,
    _ward_summaries,
)
from tests.test_ward_summaries import admitted as _admitted

admitted = _admitted


# Route 4, built as test_ward_routes.py builds it: the GP's amoxicillin, a review, and the ward.

R4_AS_OF = date(2017, 1, 1)


def _amoxicillin(days: int) -> MedicationEntry:
    """The GP's amoxicillin of the first visit (`-ACU-0`, on FIRST), for `days`."""
    return MedicationEntry(
        drug="amoxicillin",
        drug_class="antibiotic",
        concepts=("antibiotic",),
        started=FIRST.date(),
        stopped=FIRST.date() + timedelta(days=days),
        form="Powder for oral liquid 250 mg per 5 mL",
        strength="250 mg/5 mL",
        directions="7 mL (350 mg) three times daily for 5 days",
        reason_stopped="course completed",
    )


def _review_ward(
    gp_days: int, seed: int, as_of: date = R4_AS_OF
) -> tuple[PatientRecord, PatientRecord]:
    """(before, after) the ward for the infant whose pneumonia is not settling at the review,
    the GP's amoxicillin running `gp_days`; nothing else drawn (history from the day before)."""
    record = replace(_reviewed(), medications=(_amoxicillin(gp_days),))
    growth = draw_growth(stream(seed, "test", "r4", "growth"), GROWTH_CFG)
    after = ward_record(
        random.Random(seed), record, growth, (GP,), ZONE, as_of - timedelta(days=1), as_of, True,
        ED, WARD, ACUTE, CONDITIONS, GROWTH_CFG, 1.0, UNCODED,
    )  # fmt: skip
    return record, after


def test_a_review_summary_names_the_review() -> None:
    for seed in range(10):
        before, after = _review_ward(5, seed)
        review = before.documents[1]
        (s,) = _ward_summaries(after)
        assert s.recipient == GP and s.facts["ward"]["route"] == "review"
        assert s.facts["ward"]["follows"] == review.id
        assert (
            f"Referred by Dr {GP.given} {GP.family}, {GP.practice}, from the review on "
            f"{_day(review.written)}." in s.text
        )


def _overlap(entries: list[MedicationEntry]) -> bool:
    spans = sorted((m.started, m.stopped or date.max) for m in entries)
    return any(b[0] < a[1] for a, b in pairwise(spans))


def test_a_course_taken_over_stops_on_admission_and_no_drug_overlaps() -> None:
    """The GP's 5 days of amoxicillin stop on admission and the ward's run 7 days in all from
    their start; 30 days of the GP's already run past the ward's: kept, and continued."""
    total = WARD["presentations"]["pneumonia_not_settling"]["courses"]["intravenous"]
    total = total["continues"]["total_days"]
    for seed in range(10):
        before, after = _review_ward(5, seed)
        (s,) = _ward_summaries(after)
        w = s.facts["ward"]
        admitted = datetime.fromisoformat(w["admitted"]).date()
        home = datetime.fromisoformat(w["discharged"]).date()
        gp = next(m for m in after.medications if m.started == FIRST.date())
        assert (gp.stopped, gp.reason_stopped) == (admitted, "changed in hospital")
        if (home - FIRST.date()).days >= total:  # the whole course given on the ward
            assert after.medications == (gp,) and "New: none." in s.text
            assert w["stopped"] == gp.line and w["continues"] is None
            continue
        (ward,) = [m for m in after.medications if m is not gp]
        assert ward.drug == "amoxicillin" and ward.started == home
        assert (ward.stopped - home).days == total - (home - FIRST.date()).days
        assert (w["stopped"], w["continues"]) == (gp.line, ward.line)
        assert f"Ceased: {gp.line}, stopped on admission." in s.text
        assert not _overlap(list(after.medications))
        note = _ward_docs(after)[s.id.replace("-WARD-", "-WF-")]
        assert note.text.splitlines()[1] == (
            f"Changed: {gp.line} stopped on admission; {ward.line} from discharge, as advised."
        )

        before, after = _review_ward(30, seed)
        (s,) = _ward_summaries(after)
        assert after.medications == before.medications
        line = before.medications[0].line
        assert f"Continue {line}, already started by the GP." in s.text
        assert (s.facts["ward"]["continues"], s.facts["ward"]["stopped"]) == (line, None)
        assert "No medicines ceased." in s.text
        assert s.id.replace("-WARD-", "-WF-") not in _ward_docs(after)


def test_a_course_running_to_the_wards_last_day_is_kept() -> None:
    """The GP's amoxicillin ending on the day the ward's would (both `total_days` from its start,
    `counting_home`) runs as long: kept and continued, the ward adding none. (A stay to that day
    or past it gives the whole course on the ward, and stops the GP's.)"""
    course = WARD["presentations"]["pneumonia_not_settling"]["courses"]["intravenous"]
    total = course["continues"]["total_days"]
    checked = 0
    for seed in range(20):
        before, after = _review_ward(total, seed)
        (s,) = _ward_summaries(after)
        home = datetime.fromisoformat(s.facts["ward"]["discharged"]).date()
        if (home - FIRST.date()).days >= total:
            continue
        checked += 1
        assert after.medications == before.medications
        assert f"Continue {before.medications[0].line}, already started by the GP." in s.text
    assert checked > 5


def test_no_course_of_the_wards_overlaps_another_of_its_drug(admitted: list[Admitted]) -> None:
    """A course the ward started or stopped (one it took over, its own earlier one among them)
    overlaps no other course of the same drug, open courses running to their drawn end."""
    checked = 0
    for x in admitted:
        meds = x.after.medications
        ward = [m for m in meds if m not in x.before.medications or m.reason_stopped == TAKEN_OVER]
        for m in ward:
            checked += 1
            for other in meds:
                if other is m or other.drug != m.drug:
                    continue
                ends = [e.stopped or e.planned_end or date.max for e in (m, other)]
                assert not (m.started < ends[1] and other.started < ends[0]), (m, other)
    assert checked > 50


def test_a_course_given_whole_on_the_ward_sends_none_home(admitted: list[Admitted]) -> None:
    """A stay whose course has a medicine to continue but gave all of it on the ward: nothing
    new, kept or ceased, no filing note, and the advice does not ask to finish it."""
    seen = 0
    for x in admitted:
        docs = _ward_docs(x.after)
        for stay, s in _shown(x):
            w = s.facts["ward"]
            if "continues" not in _course_of(stay) or "New: none." not in s.text:
                continue
            if w["stopped"] is not None or "already started by the GP" in s.text:
                continue
            seen += 1
            assert w["continues"] is None
            assert s.id.replace("-WARD-", "-WF-") not in docs
            assert "Finish the" not in s.text, s.text
    assert seen > 3
