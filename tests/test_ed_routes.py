"""The emergency department's visits drawn for a cohort's children (cohort/ed_visits.py): routes
1 and 2, route 3 on the GP's advice, and the days they keep clear of the GP's notes. Moved from
test_ed_visits.py, whose ed.toml checks stay there.
"""

from __future__ import annotations

import copy
import random
import re
from collections import defaultdict
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from math import sqrt
from string import ascii_uppercase
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort import children as child_draw
from synthetichealthdata.cohort.acute import MONTH_DAYS
from synthetichealthdata.cohort.ed_visits import (
    EdVisit,
    advised_notes,
    advised_visits,
    busy_days,
    draw_ed_visits,
    managed_by_illness,
    presentation_rate,
)
from synthetichealthdata.cohort.model import Clinician, Encounter, PatientRecord, _years_between
from synthetichealthdata.cohort.spec import CohortSpec, parameters, stream
from synthetichealthdata.cohort.workdays import is_working_day
from tests.test_acute_tests import children_tested
from tests.test_ed_visits import CFG, CONDITIONS, PRESENTATIONS
from tests.test_ward_routes import AS_OF, _note, _record

ACUTE = childdata.acute()
# With adults, so that a practice has several GPs (as tests/test_child_letters.py draws it).
SPEC = CohortSpec(seed=13, patients=1500)
ZONE = ZoneInfo("Australia/Sydney")
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
USUAL_GP = parameters()["encounters"]["usual_gp"]
MANAGED = CFG["visit"]["managed_days"]

# Drawing the visits: routes 1 and 2 ("Routes" in the design).


@pytest.fixture(scope="module")
def drawn() -> list[tuple[PatientRecord, tuple[EdVisit, ...]]]:
    """Every child of the cohort with the visits drawn for them over the history. A practice's
    GPs are the doctors seen at it in the cohort (the record does not hold the practice). The
    records are those before the department, as `children.draw_child` gives `ed_record` them
    (and so before the ward, which follows the department's visits)."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(child_draw, "ed_record", lambda _rng, r, *_: r)
        patch.setattr(child_draw, "ward_record", lambda _rng, r, *_: r)
        cohort = children_tested(SPEC)
    gps: dict[str, set[Clinician]] = defaultdict(set)
    for r in cohort:
        gps[r.gp.practice].add(r.gp)
        gps[r.gp.practice].update(e.clinician for e in r.encounters if e.clinician.role == "doctor")
    children = [r for r in cohort if _years_between(r.person.birth_date, SPEC.as_of) < 18]
    return [(r, _draw(r, tuple(sorted(gps[r.gp.practice], key=repr)))) for r in children]


def _start(r: PatientRecord) -> date:
    return max(START, r.person.birth_date)


def _draw(
    r: PatientRecord, gps: tuple[Clinician, ...], as_of: date = SPEC.as_of
) -> tuple[EdVisit, ...]:
    rng = stream(SPEC.seed, "test", r.person.id, "ed")
    return draw_ed_visits(rng, r, gps, ZONE, _start(r), as_of, CFG, CONDITIONS, USUAL_GP, ACUTE)


def test_no_visit_on_a_gp_day_or_inside_a_managed_illness(drawn) -> None:  # type: ignore[no-untyped-def]
    seen = 0
    for r, visits in drawn:
        gp_days, managed = busy_days(r, MANAGED)
        by_illness = managed_by_illness(r, MANAGED)
        for v in visits:
            # The day it arrives and the day it departs: a stay may run past midnight (#82).
            days = {v.arrived.date(), v.departed.date()}
            # Route 3 lies in its own illness's managed days, but not in a practice day.
            assert not days & (gp_days if v.route == "advised" else gp_days | managed)
            if v.route == "advised":  # nor inside another illness the GP manages
                own = v.follows.rsplit("-", 1)[1] if v.follows else ""
                assert all(not days & d for n, d in by_illness.items() if n != own)
            seen += 1
    assert seen > 100


def test_managed_days_run_from_the_first_note_to_the_last_contact(drawn) -> None:  # type: ignore[no-untyped-def]
    """Every first note of an acute illness starts managed days; a later note of it (a review
    -R, a result contact -C or a telephone call -T) extends them when later than
    `managed_days` on."""
    longer = 0
    for r, _ in drawn:
        _, managed = busy_days(r, MANAGED)
        notes = {d.id: d for d in r.documents if "-ACU-" in d.id}
        for nid, d in notes.items():
            first = notes[nid.rstrip(ascii_uppercase)].written.date()
            last = max(first + timedelta(MANAGED), d.written.date())
            assert {first, last, first + timedelta(MANAGED)} <= managed
            longer += last > first + timedelta(MANAGED)
    assert longer > 0


def test_one_visit_a_day(drawn) -> None:  # type: ignore[no-untyped-def]
    """No two visits share a day, the day a stay past midnight ends on among them (#82)."""
    for _, visits in drawn:
        days = [day for v in visits for day in sorted({v.arrived.date(), v.departed.date()})]
        assert len(days) == len(set(days))
        assert list(visits) == sorted(visits, key=lambda v: v.arrived)


def test_a_stay_past_midnight_keeps_clear_of_the_day_it_ends_on(drawn) -> None:  # type: ignore[no-untyped-def]
    """A visit is checked on the day it departs as on the day it arrives (#82): were the child
    seen by the GP on the day a stay past midnight ends, the note of that day would not know of
    the summary, so the visit is not drawn. Here each such visit's child is given a GP visit
    on the day the stay ends, and drawn again: the stream is the same, so only that visit, and
    what its day had kept out, can differ."""
    dropped: dict[str, int] = defaultdict(int)
    for r, _ in drawn:
        gps = (r.gp,)
        for v in _draw(r, gps):
            day = v.departed.date()
            if day == v.arrived.date():
                continue
            at = datetime.combine(day, time(9, 0), ZONE)
            seen = Encounter(f"{r.person.id}-X001", at, r.gp, "in_person", "review", None)
            again = _draw(replace(r, encounters=(*r.encounters, seen)), gps)
            assert all(day not in (x.arrived.date(), x.departed.date()) for x in again), v
            dropped[v.route] += 1
    assert dropped["direct"] > 10, dropped


def test_an_advised_stay_past_midnight_keeps_clear_of_the_day_it_ends_on(drawn) -> None:  # type: ignore[no-untyped-def]
    """Route 3 holds a stay past midnight to the day it departs too (#82). Such a visit is rare
    in one cohort, so route 3 is drawn here on 20 streams for each child, and each stay past
    midnight drawn again, on the same stream, for the child seen by the GP on the day it ends."""
    dropped = 0
    for r, _ in drawn:
        for seed in range(20):

            def advised(record: PatientRecord, seed: int = seed) -> list[EdVisit]:
                rng = random.Random(seed)
                return advised_visits(rng, record, ZONE, SPEC.as_of, CFG, ACUTE, "H", set())

            for v in advised(r):
                day = v.departed.date()
                if day == v.arrived.date():
                    continue
                at = datetime.combine(day, time(9, 0), ZONE)
                seen = Encounter(f"{r.person.id}-X001", at, r.gp, "in_person", "review", None)
                again = advised(replace(r, encounters=(*r.encounters, seen)))
                assert all(day not in (x.arrived.date(), x.departed.date()) for x in again), v
                dropped += 1
    assert dropped > 10


def test_each_visit_is_inside_its_age_bound_and_condition(drawn) -> None:  # type: ignore[no-untyped-def]
    """Drawn again with an infant's fever and asthma made fifty times as common, so that the
    cohort has enough of the two to check."""
    cfg = copy.deepcopy(CFG)
    for key in ("infant_fever", "asthma"):
        p = cfg["presentations"][key]
        p["weights"] = {band: 50 * w for band, w in p["weights"].items()}
    counts: dict[str, int] = defaultdict(int)
    for r, _ in drawn:
        birth = r.person.birth_date
        rng = stream(SPEC.seed, "test", r.person.id, "ed")
        visits = draw_ed_visits(
            rng, r, (r.gp,), ZONE, _start(r), SPEC.as_of, cfg, CONDITIONS, 1, ACUTE
        )
        for v in visits:
            if v.route == "advised":  # the GP has seen the illness: no age bound or condition
                continue
            p, day = PRESENTATIONS[v.presentation], v.arrived.date()
            age = (day - birth).days
            if "days" in p:
                assert p["days"][0] <= age < p["days"][1]
            low, high = p.get("months", [0, 216])
            assert low <= age / MONTH_DAYS < high
            if "condition" in p:
                assert any(c.concept == p["condition"] and c.active_on(day) for c in r.conditions)
            assert _start(r) <= day < SPEC.as_of
            counts[v.presentation] += 1
    assert counts["infant_fever"] > 5 and counts["asthma"] > 20


def test_a_visit_states_its_hospital_triage_and_stay(drawn) -> None:  # type: ignore[no-untyped-def]
    for r, visits in drawn:
        assert len({v.hospital for v in visits}) <= 1  # one hospital for the child
        for v in visits:
            p = PRESENTATIONS[v.presentation]
            names = (CFG["visit"]["childrens"], CFG["visit"]["general"])
            assert v.hospital in {n.format(state=r.person.state) for n in names}
            assert v.triage in {c for c, _ in p["triage"]}
            low, high = p["stay_hours"]
            stay = (v.departed - v.arrived) / timedelta(hours=1)
            assert low - 1 / 24 <= stay <= high + 1 / 24
            assert v.arrived.minute % 5 == 0 and v.departed.minute % 5 == 0
            assert (v.follows is not None) == (v.route == "advised")


def test_a_referral_is_on_a_working_day_after_the_gp_visit(drawn) -> None:  # type: ignore[no-untyped-def]
    referred = other = 0
    for r, visits in drawn:
        for v in visits:
            if v.route == "direct":
                assert v.gp is None and v.gp_seen is None
                continue
            if v.route == "advised":
                continue
            assert v.route == "referred"
            assert v.gp is not None and v.gp_seen is not None
            assert v.gp_seen < v.arrived and v.gp_seen.date() == v.arrived.date()
            assert is_working_day(v.gp_seen.date())
            assert time(8) <= v.gp_seen.time() <= time(17, 45) and v.gp_seen.minute % 15 == 0
            hours = (v.arrived - v.gp_seen) / timedelta(hours=1)
            low, high = CFG["visit"]["after_gp_hours"]
            assert low - 1 / 24 <= hours <= high + 1 / 24
            referred += 1
            other += v.gp != r.gp
    assert referred > 5 and 0 < other < referred


def _expected(r: PatientRecord) -> dict[tuple[str, str], float]:
    """The visits a child is expected to make over the history, by (kind, route): each
    presentation's rate on each day it is open to the child, less the days the drop rules take
    (a GP day, a managed illness, and for a referral a day that is not a working day). The few
    dropped as a second visit of a day, or for departing on or after the as-of date, are not
    taken off."""
    birth, sex = r.person.birth_date, r.person.sex
    gp_days, managed = busy_days(r, MANAGED)
    out: dict[tuple[str, str], float] = defaultdict(float)
    day = _start(r)
    while day < SPEC.as_of:
        if day not in gp_days | managed:
            years, age = _years_between(birth, day), (day - birth).days
            for key, p in PRESENTATIONS.items():
                low, high = (
                    p["days"]
                    if "days" in p
                    else (m * MONTH_DAYS for m in p.get("months", [0, 216]))
                )
                if not low <= age < high:
                    continue
                if "condition" in p and not any(
                    c.concept == p["condition"] and c.active_on(day) for c in r.conditions
                ):
                    continue
                rate = presentation_rate(key, years, sex, CFG, CONDITIONS) / 365.25
                out[p["kind"], "direct"] += rate * (1 - p["referred"])
                out[p["kind"], "referred"] += rate * p["referred"] * is_working_day(day)
        day += timedelta(days=1)
    return out


def test_routes_and_rate_match_the_parameters(drawn) -> None:  # type: ignore[no-untyped-def]
    """Over the cohort, the visits per child-year are the parameters' rate less the dropped
    days, within 4 standard errors of a Poisson count; and the share of each kind's visits
    that is referred is the toml's, less the referrals that fall on a day off, within 4
    standard errors of a binomial share."""
    expected: dict[tuple[str, str], float] = defaultdict(float)
    seen: dict[tuple[str, str], int] = defaultdict(int)
    for r, visits in drawn:
        for k, e in _expected(r).items():
            expected[k] += e
        for v in visits:
            if v.route != "advised":  # route 3 is not counted against the rate
                seen[PRESENTATIONS[v.presentation]["kind"], v.route] += 1
    total, wanted = sum(seen.values()), sum(expected.values())
    assert total == pytest.approx(wanted, abs=4 * sqrt(wanted))
    for kind in ("illness", "injury"):
        n = seen[kind, "direct"] + seen[kind, "referred"]
        share = expected[kind, "referred"] / (expected[kind, "referred"] + expected[kind, "direct"])
        assert seen[kind, "referred"] / n == pytest.approx(
            share, abs=4 * sqrt(share * (1 - share) / n)
        )


def test_no_history_no_visits(drawn) -> None:  # type: ignore[no-untyped-def]
    r, _ = drawn[0]
    rng = stream(SPEC.seed, "test", r.person.id, "ed")
    assert (
        draw_ed_visits(rng, r, (r.gp,), ZONE, SPEC.as_of, SPEC.as_of, CFG, CONDITIONS, 1.0, ACUTE)
        == ()
    )


def test_moving_as_of_only_drops_later_visits(drawn) -> None:  # type: ignore[no-untyped-def]
    """Every draw is made whatever the as-of date: an earlier one keeps a prefix of the same
    visits, whole, and leaves the stream where the later one does. Only the child's own GP is
    passed: which GP a referral names is not what this checks."""
    checked = 0
    for r, _ in drawn:
        full = _draw(r, (r.gp,))
        if not full:
            continue
        checked += 1
        as_of = full[0].departed.date() + timedelta(days=1)
        a = stream(SPEC.seed, "test", r.person.id, "ed")
        b = stream(SPEC.seed, "test", r.person.id, "ed")
        cut = draw_ed_visits(
            a, r, (r.gp,), ZONE, _start(r), as_of, CFG, CONDITIONS, USUAL_GP, ACUTE
        )
        again = draw_ed_visits(
            b, r, (r.gp,), ZONE, _start(r), SPEC.as_of, CFG, CONDITIONS, USUAL_GP, ACUTE
        )
        assert again == full
        assert cut == full[: len(cut)] and cut
        # But a child the GP sent before it who is still there (#96): the last visit, if any.
        end = datetime.combine(as_of, time(), ZONE)
        assert all(v.departed < end for v in cut[:-1])
        last = cut[-1]
        sent = last.route == "referred" and last.gp_seen is not None and last.gp_seen < end
        assert last.departed < end or sent
        assert a.getstate() == b.getstate()
    assert checked > 20


# Route 3: on the GP's advice.


def _notes(r: PatientRecord) -> dict[str, Any]:
    return {d.id: d for d in r.documents}


def test_an_advised_visit_follows_an_unreviewed_note_with_the_net(drawn) -> None:  # type: ignore[no-untyped-def]
    for r, visits in drawn:
        notes = _notes(r)
        for v in visits:
            if v.route != "advised":
                continue
            note = notes[v.follows]
            assert f"{note.id}R" not in notes and note.facts["safety_net"]
            assert (
                "emergency department"
                in ACUTE["presentations"][note.facts["presentation"]]["advice"]
            )
            assert v.gp == note.author and v.gp_seen == note.written
            assert 1 <= (v.arrived.date() - note.written.date()).days <= 3
            if note.facts["review_due"]:
                assert v.arrived.date() < date.fromisoformat(note.facts["review_due"])
            gp = note.facts["presentation"]
            assert v.presentation == {"asthma_flare": "asthma"}.get(gp, gp)


def test_no_advised_visit_after_an_attended_review(drawn) -> None:  # type: ignore[no-untyped-def]
    for r, visits in drawn:
        notes = _notes(r)
        for v in visits:
            assert v.route != "advised" or f"{v.follows}R" not in notes


def test_no_advised_visit_before_a_later_note_of_the_illness(drawn) -> None:  # type: ignore[no-untyped-def]
    """A later note of the illness (a result contact -C, a call -T, any suffix) written on or
    after the department day would not know of the visit: no such visit is drawn."""
    advised = 0
    for r, visits in drawn:
        for v in visits:
            if v.route != "advised":
                continue
            assert v.follows is not None
            of_illness = re.compile(re.escape(v.follows) + r"[A-Z]+$")
            notes = [d for d in r.documents if of_illness.match(d.id)]
            assert all(d.written.date() < v.arrived.date() for d in notes), v.follows
            advised += 1
    assert advised > 0


def test_advised_visits_are_at_most_after_advice_of_the_eligible_notes(drawn) -> None:  # type: ignore[no-untyped-def]
    """Each eligible note sends the child with `after_advice`, and a visit may then be dropped:
    over the cohort the visits on advice are some, and no more than that share of the notes
    (within 4 standard errors). It holds route 3's seed to the child's stream: one seed for
    every child would send them all, or none, after their first note."""
    notes = sum(len(list(advised_notes(r, ACUTE))) for r, _ in drawn)
    advised = sum(v.route == "advised" for _, visits in drawn for v in visits)
    p = CFG["visit"]["after_advice"]
    assert 0 < advised < notes * p + 4 * sqrt(notes * p * (1 - p))


def test_route_3_draws_on_a_stream_of_its_own(drawn, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """Route 3 takes a set of draws per eligible note of the record, so how many it takes moves
    with the as-of date: it draws on a stream of its own, and leaves the child's stream (which
    the summaries draw on next) in the same place however many draws it takes (#87). The child
    is one with an eligible note."""
    import synthetichealthdata.cohort.ed_visits as ed_visits

    r = next(r for r, _ in drawn if any(advised_notes(r, ACUTE)))
    args = (r, (r.gp,), ZONE, _start(r), SPEC.as_of, CFG, CONDITIONS, USUAL_GP, ACUTE)
    a = stream(SPEC.seed, "test", r.person.id, "ed")
    draw_ed_visits(a, *args)

    def greedy(rng: random.Random, *_: Any) -> list[EdVisit]:
        rng.random()
        return []

    monkeypatch.setattr(ed_visits, "advised_visits", greedy)
    b = stream(SPEC.seed, "test", r.person.id, "ed")
    draw_ed_visits(b, *args)
    assert a.getstate() == b.getstate()


def test_route_3_takes_its_draws_for_a_reviewed_note() -> None:
    """#86: a note's attended review (`-ACU-nR`) may fall after the as-of date, so whether the
    record holds it moves with it. A note dropped for it still takes its draws: the visits after
    the other notes are the same with it or without (the ward's own is in test_ward_routes.py).
    At this seed the child goes after note 0 when it was not reviewed."""
    notes = [_note(n, "pneumonia") for n in range(100)]

    def visits(record: PatientRecord) -> list[EdVisit]:
        hospital = "Sydney Children's Hospital"
        return advised_visits(random.Random(1), record, ZONE, AS_OF, CFG, ACUTE, hospital, set())

    plain = visits(_record(notes))
    others = [v for v in plain if not v.follows.endswith("-ACU-0")]
    assert others and len(others) < len(plain)
    reviewed = _record([*notes, _note(0, "pneumonia", "R", not_settling=None)])
    assert visits(reviewed) == others


def test_an_advised_visit_past_the_as_of_date_still_takes_its_days() -> None:
    """#100: a visit that departs past midnight into the as-of date is not in the record, and
    still keeps its days: a visit after a later note that shares one is dropped at this as-of
    date as it is at a later one. At `managed_days` 7 the two cannot share a day (each lies
    inside the other illness's managed days), so it is 0 here, and every child goes."""
    cfg = copy.deepcopy(CFG)
    cfg["visit"] |= {"managed_days": 0, "after_advice": 1.0}
    first = _note(0, "pneumonia")
    notes = [first, replace(_note(1, "croup"), written=first.written + timedelta(days=1))]
    record = _record(notes)
    as_of = first.written.date() + timedelta(days=3)
    midnight = datetime.combine(as_of, time(), ZONE)

    def visits(seed: int, as_of: date) -> list[EdVisit]:
        rng = random.Random(seed)
        return advised_visits(rng, record, ZONE, as_of, cfg, ACUTE, "H", set())

    past = 0
    for seed in range(1000):
        later = visits(seed, AS_OF)
        assert visits(seed, as_of) == [v for v in later if v.departed < midnight], seed
        past += any(v.arrived < midnight <= v.departed for v in later)
    assert past > 20
