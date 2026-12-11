"""The maintainer's rulings of 2026-12-09 on the ward's examples (children's 4d), each pinned:

- a child may go home on no medicine: a course the ward has given in full sends none home
  (`home_days` has no floor of 1 day), and the summary's advice then asks to finish nothing;
- a child goes home at the time the stay was drawn, day or night (no move to the morning);
- prednisolone has no age floor: the ward gives it at every age (ward.toml), and 4c's department
  sends about half of the under-6s with moderate asthma home on 1 to 3 days of it (ed.toml's
  `young`), where RCH's "Avoid steroids" had sent none.
"""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import date, datetime, timedelta

import pytest

from synthetichealthdata.cohort.ed_summaries import department_line, young_regimen
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.spec import stream
from synthetichealthdata.cohort.ward_stays import _discharge
from synthetichealthdata.cohort.ward_summaries import home_days, ward_record, wording
from synthetichealthdata.cohort.workdays import working_day
from tests.test_ward_routes import FIRST, GP, _reviewed
from tests.test_ward_summaries import (
    ACUTE,
    CONDITIONS,
    ED,
    GROWTH_CFG,
    UNCODED,
    WARD,
    ZONE,
)
from tests.test_ward_takeover import R4_AS_OF, _amoxicillin

ASTHMA = ED["presentations"]["asthma"]


def test_a_course_given_in_full_on_the_ward_sends_none_home() -> None:
    """`total_days` less the whole days on the ward, with no floor: 0 or less sends none home."""
    three = {"total_days": 3}
    admitted = date(2020, 3, 1)
    assert home_days(three, admitted, admitted + timedelta(days=1), None) == 2
    assert home_days(three, admitted, admitted + timedelta(days=3), None) == 0
    assert home_days(three, admitted, admitted + timedelta(days=4), None) == -1


def test_a_discharge_keeps_the_time_it_was_drawn() -> None:
    """A discharge drawn at night stays at night; it is still at least an hour after the child
    reached the ward, on 5 minutes."""
    arrived = datetime(2020, 3, 1, 22, 0, tzinfo=ZONE)
    admitted = arrived + timedelta(hours=3)
    assert "day_hours" not in WARD["ward"] and "morning" not in WARD["ward"]
    assert _discharge(arrived, admitted, 6) == datetime(2020, 3, 2, 4, 0, tzinfo=ZONE)
    assert _discharge(arrived, admitted, 2) == admitted + timedelta(hours=1)
    assert _discharge(arrived, admitted, 26.02) == datetime(2020, 3, 3, 0, 0, tzinfo=ZONE)


def test_every_course_sent_home_says_what_to_do_when_none_is() -> None:
    """A course with `continues` has `information_done`, the advice when the ward gave it all:
    as long as `information` (one index for all), and asking to finish nothing."""
    for key, p in WARD["presentations"].items():
        for name, c in p["courses"].items():
            if "continues" not in c:
                assert "information_done" not in c, (key, name)
                continue
            done = c["information_done"]
            assert len(done) in (1, len(c["information"])), (key, name)
            for line in (
                *done,
                *(w for rows in c.get("recommendations_done", []) for _, w in rows),
            ):
                assert line and "finish" not in line.lower(), (key, name, line)


def test_a_severe_attack_is_reviewed_the_next_day() -> None:
    """The maintainer, 2026-12-11: "in severe cases, review always next day"; a moderate attack
    admitted is reviewed within 3 days, as it goes home on prednisolone."""
    asthma = WARD["presentations"]["asthma"]["courses"]
    for name, review in (("escalated", "the next day"), ("weaned", "within 3 days")):
        (rows,) = asthma[name]["recommendations"]
        assert rows[0] == ["GP", f"Please review {review}."], name


def _route4(seed: int) -> PatientRecord:
    """Route 4's infant (test_ward_routes.py), the GP's 6 days of amoxicillin before the ward's 7
    in all, counted from the GP's start (`counting_home`)."""
    growth = draw_growth(stream(seed, "test", "r4", "growth"), GROWTH_CFG)
    record = replace(_reviewed(), medications=(_amoxicillin(6),))
    return ward_record(
        random.Random(seed), record, growth, (GP,), ZONE, FIRST.date(), R4_AS_OF, True,
        ED, WARD, ACUTE, CONDITIONS, GROWTH_CFG, 1.0, UNCODED,
    )  # fmt: skip


def test_a_stay_past_the_course_stops_the_gps_and_starts_none() -> None:
    """Route 4's stays that reach day 7 of the GP's course: the ward gave the rest, so nothing
    is sent home, the GP's course is ceased on admission, the advice is `information_done`'s,
    and the GP files the summary with a note that says so. A shorter stay sends the rest home."""
    gp = _amoxicillin(6)
    seen = Counter[str]()
    for seed in range(60):
        after = _route4(seed)
        s = next(d for d in after.documents if "-WARD-" in d.id)
        home = datetime.fromisoformat(s.facts["ward"]["discharged"]).date()
        days = 7 - (home - gp.started).days
        assert s.facts["ward"]["stopped"] == gp.line
        if days > 0:
            seen["sent home"] += 1
            assert "New: amoxicillin" in s.text and "Finish the course" in s.text
            continue
        seen["none"] += 1
        assert "New: none." in s.text and "finish" not in s.text.lower()
        assert s.facts["ward"]["continues"] is None
        assert [m.drug for m in after.medications] == ["amoxicillin"]  # the GP's own, stopped
        assert (
            after.medications[0].stopped
            == datetime.fromisoformat(s.facts["ward"]["admitted"]).date()
        )
        note = next(d for d in after.documents if "-WF-" in d.id)
        assert note.written.date() == working_day(home + timedelta(days=1))
        assert note.text.splitlines()[1] == (
            f"Ceased: {gp.line}, stopped on admission; the course was completed in hospital."
        )
        assert note.facts["medicine"] == "amoxicillin"
    assert seen["sent home"] and seen["none"], seen


def test_the_ward_says_none_to_finish_with_the_done_wording() -> None:
    """`wording` reads `information_done` with the course's other lists, by the same index."""
    course = WARD["presentations"]["asthma"]["courses"]["escalated"]
    words = wording(ASTHMA, course, 0)
    assert words["information_done"] == course["information_done"][0]


def test_about_half_the_under_sixes_go_home_on_prednisolone() -> None:
    """ed.toml's asthma: under `from_years` (6), `young`'s share is sent home on prednisolone
    for `young`'s days; from 6 the draw is not taken, so the older children's draws are as they
    were."""
    continues = ASTHMA["continues"]
    young = continues["prednisolone"]["young"]
    assert young == {"share": 0.5, "days": [1, 3]}
    rng = random.Random(4)
    drawn = [young_regimen(rng, continues, 3) for _ in range(4000)]
    started = [r for r in drawn if r]
    assert len(started) / len(drawn) == pytest.approx(0.5, abs=0.03)
    assert {r[0] for r in started} == {"prednisolone"}
    assert {r[1]["days"] for r in started} == {1, 2, 3}
    state = random.Random(9)
    before = state.getstate()
    assert young_regimen(state, continues, 6) is None
    assert state.getstate() == before


def test_the_department_gives_the_dose_to_a_young_child_it_starts() -> None:
    """A child under 6 sent home on prednisolone was given it in the department too."""
    words = {k: v[0] for k, v in ASTHMA.items() if k in ("department", "department_young")}
    assert department_line(ASTHMA, words, 15, 4) == ASTHMA["department_young"][0]
    assert "Prednisolone 15 mg orally" in department_line(ASTHMA, words, 15, 4, started=True)
