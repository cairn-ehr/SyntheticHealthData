"""What the ward's stays keep clear of outside the practice, and how often they come
(cohort/ward_stays.py): the two checks issue 86 asked for of stays drawn with their parameters as
they are. The other rules of "Routes and days" are in test_ward_stays.py and test_ward_routes.py.
"""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import datetime, timedelta
from math import sqrt

import pytest

from synthetichealthdata.cohort.acute import MONTH_DAYS
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord
from synthetichealthdata.cohort.ward_stays import admission_rate, draw_stays
from synthetichealthdata.cohort.workdays import is_working_day
from tests.test_ward_routes import GP, PERSON, _record
from tests.test_ward_stays import (
    ACUTE,
    CONDITIONS,
    ED,
    SPEC,
    USUAL_GP,
    WARD,
    ZONE,
    _draw,
    drawn,  # noqa: F401  (a fixture)
)


def test_no_stay_holds_a_clinic_visit_or_a_collection(drawn) -> None:  # type: ignore[no-untyped-def]  # noqa: F811
    """A child on the ward is not also at a clinic or a collection centre (#86): each stay is
    drawn again, on the same stream, for the child seen at a clinic, or bled by the community
    laboratory, halfway through it, and no stay then holds that moment. One an hour before the
    child arrives changes nothing: the child was well enough for it, and was admitted later."""
    checked: Counter[str] = Counter()
    for r, _ in drawn:
        for s in (stays := _draw(r, (r.gp,))):

            def seen(when: datetime, r: PatientRecord = r) -> list[PatientRecord]:
                letter = Document("X-1", "specialist_letter", when, r.gp, "Clinic", "", {})
                blood = Episode("X-2", when, when, (), ("diabetes review",))
                return [
                    replace(r, documents=(*r.documents, letter)),
                    replace(r, episodes=(*r.episodes, blood)),
                ]

            middle = s.arrived + (s.discharged - s.arrived) / 2
            for record in seen(middle):
                again = _draw(record, (r.gp,))
                assert not any(x.arrived <= middle <= x.discharged for x in again), s
            for record in seen(s.arrived - timedelta(hours=1)):
                assert s in _draw(record, (r.gp,)), s
            checked[s.route] += 1
        assert stays == _draw(r, (r.gp,))
    assert checked["direct"] > 10 and checked["advised"] > 0, checked


def test_the_stays_drawn_come_at_the_admission_rate() -> None:
    """Routes 1 and 2 of one child, with nothing in the record to keep clear of, over many
    streams: as many stays as `admission_rate` gives over the years drawn (#86). What is drawn
    and then dropped is taken out of the expectation: a referral on a day that is not a working
    day. Stays on each other's days are too few to show at these rates."""
    person = replace(PERSON, birth_date=SPEC.as_of - timedelta(days=round(3 * 365.25)))
    record = replace(_record([]), person=person)
    start, n = person.birth_date, 3000
    working = sum(is_working_day(start + timedelta(days=k)) for k in range(3 * 365)) / (3 * 365)
    expected = 0.0
    for key, own in WARD["presentations"].items():
        p = ED["presentations"].get(key, own)
        if key == "pneumonia_not_settling" or "condition" in p:
            continue  # route 4's alone; asthma, which this child does not have
        kept = 1 - p["referred"] * (1 - working)
        for years in range(3):
            # The part of the year of age the presentation is open in: its rate is the open days'.
            low, high = (
                p["days"] if "days" in p else (m * MONTH_DAYS for m in p.get("months", [0, 216]))
            )
            inside = max(0.0, min(high, (years + 1) * 365.25) - max(low, years * 365.25)) / 365.25
            rate = admission_rate(key, years, person.sex, ED, WARD, CONDITIONS)
            expected += n * rate * inside * kept
    kept_stays = sum(
        len(draw_stays(random.Random(seed), record, (GP,), ZONE, start, SPEC.as_of, True, ED, WARD,
                       CONDITIONS, USUAL_GP, ACUTE))
        for seed in range(n)
    )  # fmt: skip
    assert expected > 300
    assert kept_stays == pytest.approx(expected, abs=4 * sqrt(expected))
