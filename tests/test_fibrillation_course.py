"""Atrial fibrillation that the GP finds during an adult's history: when it begins, and the
course played on the record (cohort/fibrillation_course.py, issue 20)."""

from __future__ import annotations

import math
import random
import statistics
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import onset_age
from synthetichealthdata.cohort.fibrillation import (
    CONCEPT,
    NEW,
    Onset,
    anticoagulant,
    chance,
    label_dose,
    pbs_met,
    reason,
    score,
)
from synthetichealthdata.cohort.fibrillation_course import REPEAT, begins, draw
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.repeats import kidney_disease, sorted_out
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import stream
from tests import fibrillation_cohort
from tests.fibrillation_cohort import (
    CFG,
    SPEC,
    START,
    Drawn,
    anticoagulant_of,
    before_end,
    collection_on,
    days_of,
    end_of,
    forced,
    panel_of,
    read_on,
)

GRID = [(i + 0.5) / 2000 for i in range(2000)]
RATE_CLASSES = {"beta_blocker", "digoxin", "rate_ccb"}


def born(age: int, days: int = 0) -> date:
    """The birth of one who turned `age` so many days before the as-of date."""
    return SPEC.as_of.replace(year=SPEC.as_of.year - age) - timedelta(days=days)


@pytest.fixture(scope="module")
def everyone() -> tuple[list[tuple[PatientRecord, Baseline]], list[str]]:
    """Every adult with a course, and the ids of those without one who have a coagulation
    profile all the same."""
    return fibrillation_cohort.everyone()[:2]


@pytest.fixture(scope="module")
def drawn() -> Drawn:
    """Every adult whose atrial fibrillation the GP finds, with the course as it was played."""
    return fibrillation_cohort.drawn()


# --- who, and when ---------------------------------------------------------------------------


def route_of(onset: Onset | None) -> str | None:
    """Who finds it, by the names of `found_by`; None where it began before the history."""
    if onset is None:
        return None
    return onset.hospital.route if onset.hospital else "gp"


@pytest.mark.parametrize("city", [True, False])
@pytest.mark.parametrize(
    ("age", "sex"), [(58, "male"), (70, "female"), (80, "male"), (90, "female")]
)
def test_each_route_has_the_ruled_share_of_the_curve_inside_the_history(
    age: int, sex: str, city: bool
) -> None:
    w = onset_age.weights(CFG, CFG["excess_deaths"], sex, age, 25)
    inside = onset_age.share(w, 0, SPEC.history_years)
    found = Counter(
        route_of(begins(SPEC, i, age, sex, p, 9.0, SPEC.as_of, born(age), city)[0])
        for i, p in enumerate(GRID, 1)
    )
    for route, share in CFG["found_by"]["city" if city else "elsewhere"].items():
        expected = inside * share
        if route == "gp":
            expected *= CFG["without_symptoms"] if age < 65 else 1.0
        elif age < 65:
            expected = 0.0
        elif route == "other admission":
            expected *= CFG["during_other"]
        error = math.sqrt(expected * (1 - expected) / len(GRID))
        assert abs(found[route] / len(GRID) - expected) <= 3 * error + 1 / len(GRID), route


def test_the_shares_of_each_kind_of_practice_add_up_to_one() -> None:
    assert [*CFG["found_by"]] == ["city", "elsewhere"]
    for shares in CFG["found_by"].values():
        assert [*shares] == ["gp", "emergency", "admission", "other admission"]
        assert sum(shares.values()) == pytest.approx(1.0)


def test_each_route_has_days_over_the_whole_history() -> None:
    """Each reads its day off the curve at its own quantile: none has a part of the years."""
    years: dict[str | None, set[int]] = {}
    for i, p in enumerate(GRID, 1):
        found, _ = begins(SPEC, i, 80, "male", p, 9.0, SPEC.as_of, born(80), True)
        if found is not None:
            years.setdefault(route_of(found), set()).add((found.due - START).days // 366)
    assert len(years) == 4 and all(x == {0, 1, 2} for x in years.values())


def test_the_draws_of_the_gps_event_are_the_same_whoever_finds_it() -> None:
    """A hospital's draws come after them, from the same stream."""
    for i, p in enumerate(GRID[::20], 1):
        found, _ = begins(SPEC, i, 80, "male", p, 9.0, SPEC.as_of, born(80), True)
        if found is None:
            continue
        gps = draw(stream(SPEC.seed, "fibrillation onset", i), found.due, CFG)
        same = replace(found, hospital=None, rate=gps.rate, symptom=gps.symptom)
        assert same == gps and (found.hospital is not None or found == gps)


def test_nobody_under_65_is_found_by_a_hospital() -> None:
    """By the age on the day, as the GP's with a symptom below."""
    after = Counter[int]()
    for age in (58, 65, 66, 67):
        for days in (0, 200, 364):
            birth = born(age, days)
            turned = birth.replace(year=birth.year + 65)
            for i, p in enumerate(GRID[::4], 1):
                found, ago = begins(SPEC, i, age, "male", p, 9.0, SPEC.as_of, birth, True)
                if found is None:
                    assert SPEC.history_years <= ago <= 25
                elif found.hospital is not None:
                    assert found.due >= turned, (age, days, p)
                    after[age] += 1
    assert not after[58] and after[65] and after[67]


@pytest.mark.parametrize("city", [True, False])
@pytest.mark.parametrize("years", [1.0, 3.0, 5.0])
def test_every_onset_is_where_todays_draw_could_put_it(years: float, city: bool) -> None:
    spec = replace(SPEC, history_years=years)
    start = spec.as_of - timedelta(days=round(years * 365.25))
    for age in range(18, 101):
        longest = min(25.0, max(1.0, age - 18))
        for place in (0.0, 0.01, 0.2, 0.5, 0.99, 1.0):
            found, ago = begins(
                spec, age, age, "female", place, years + 0.5, spec.as_of, born(age), city
            )
            if found is not None:
                assert start <= found.due < spec.as_of
            elif longest > years:
                assert years <= ago <= longest
            else:
                assert ago == years + 0.5


@pytest.mark.parametrize("years", [1.0, 3.0, 5.0])
def test_nobody_is_found_on_a_day_under_18(years: float) -> None:
    """Call 11 of the plan: the onset is read before the history, as that of one under 65 with a
    symptom is, or stays where the draw put it. From the 18th birthday on the GP may find it."""
    spec = replace(SPEC, history_years=years)
    found_at = Counter[int]()
    for age in range(18, 22):
        for days in (0, 200, 364):
            birth = born(age, days)
            for i, place in enumerate(GRID[::10], 1):
                found, ago = begins(spec, i, age, "male", place, 9.0, spec.as_of, birth, False)
                if found is None:
                    assert ago == 9.0 or years <= ago <= max(1, age - 18)
                    continue
                at = (found.due.year - birth.year) - (
                    (found.due.month, found.due.day) < (birth.month, birth.day)
                )
                assert at >= 18, (age, days, place)
                found_at[days if age == 18 else -1] += 1
    assert found_at[0] == 0 and found_at[200] and found_at[364] and found_at[-1]


def test_one_who_died_was_diagnosed_before_the_death() -> None:
    """The years after the death are no part of the curve: nobody is found in them, and one who
    died before any year of it could have begun keeps the day that was drawn."""
    end = SPEC.as_of - timedelta(days=400)
    for i, place in enumerate(GRID[::20], 1):
        found, _ = begins(SPEC, i, 82, "male", place, 9.0, end, born(82), True)
        assert found is None or START <= found.due < end
    assert begins(SPEC, 1, 18, "male", 0.0, 9.0, end, born(18), True) == (None, 9.0)


def test_nobody_under_65_is_found_with_a_symptom() -> None:
    """By the age on the day, not today's less whole years: one of 65 to 67 was 64 on some of the
    days. From the 65th birthday on the GP finds one with a symptom too."""
    under = Counter[bool]()
    with_symptom = Counter[int]()
    for age in (58, 65, 66, 67):
        for days in (0, 200, 364):
            birth = born(age, days)
            turned = birth.replace(year=birth.year + 65)
            for i, p in enumerate(GRID[::4], 1):
                found, _ = begins(SPEC, i, age, "male", p, 9.0, SPEC.as_of, birth, False)
                if found is None or found.hospital is not None:
                    continue
                if found.due < turned:
                    assert found.symptom is None, (age, days, p)
                    under[age > 58] += 1
                elif found.symptom:
                    with_symptom[(found.due - turned).days // 366] += 1
    assert under[False] and under[True] and with_symptom[0] and with_symptom[1]


def test_the_rate_at_the_ecg_is_110_or_under_and_its_median_is_that_of_the_cut_curve() -> None:
    events = [draw(random.Random(i), date(2025, 3, 3), CFG) for i in range(4000)]
    assert max(e.rate for e in events) <= 110
    assert sum(e.symptom is None for e in events) / 4000 == pytest.approx(0.4, abs=0.03)
    assert statistics.median(e.rate for e in events if e.symptom) == pytest.approx(79, abs=2)
    assert sum(e.rate == 110 for e in events) / 4000 < 0.02  # cut, not clamped


def test_an_event_is_ten_draws_whatever_the_patient() -> None:
    after = set()
    for seed in range(20):
        rng, expected = random.Random(seed), random.Random(seed)
        draw(rng, date(2025, 3, 3), CFG)
        for _ in range(10):
            expected.random()
        after.add(rng.random() == expected.random())
    assert after == {True}


# --- the course of everyone drawn ------------------------------------------------------------


def test_nothing_of_the_course_is_before_the_diagnosis_or_after_the_end(drawn: Drawn) -> None:
    assert drawn
    for r, c in drawn:
        assert c.diagnosed is not None
        assert all(c.diagnosed <= day < end_of(r) for day in days_of(c)), r.person.id
        assert [x.onset for x in r.conditions if x.concept == CONCEPT] == [c.diagnosed]
        # Nor is a medicine for it on the record before.
        early = [m for m in r.medications if m.drug_class in ("anticoagulant", "digoxin")]
        assert all(m.started >= c.diagnosed for m in early), r.person.id


def test_each_step_is_its_days_after_the_diagnosis_and_after_what_it_reads(drawn: Drawn) -> None:
    for r, c in drawn:
        assert c.diagnosed is not None
        for day, _, why in c.collections:
            assert (day - c.diagnosed).days >= CFG["collected_days"][0], r.person.id
            assert why == NEW or (day - c.collections[0][0]).days >= CFG["repeat_days"]
        assert c.echo is None or (c.echo - c.diagnosed).days >= CFG["echo_days"][0], r.person.id
        kinds = [v.kind for v in c.visits if v.kind not in ("pain review", "kidneys")]
        assert kinds in (["diagnosis"], ["diagnosis", "results"]), r.person.id
        for v in c.visits[1 : len(kinds)]:
            (tests,) = v.tests
            assert (v.day - c.diagnosed).days >= CFG["results_days"][0], r.person.id
            assert v.day > collection_on(r, tests).issued.date(), r.person.id
            # What starts and stops at the visit would move a result of that day; an INR on
            # warfarin follows from the start.
            on = {p.code for e in r.episodes if e.collected.date() == v.day for p in e.panels}
            assert on <= {"INR"}, r.person.id


def test_the_course_asks_for_nothing_on_a_day_it_was_not_collected(drawn: Drawn) -> None:
    for r, c in drawn:
        for day, panels, why in c.collections:
            e = collection_on(r, day)
            assert set(panels) <= {p.code for p in e.panels} and why in e.reasons, r.person.id
        for v in c.visits:
            assert all(day < v.day for day in v.tests), r.person.id


def test_nobody_with_a_score_of_0_starts_an_anticoagulant(
    drawn: Drawn, monkeypatch: pytest.MonkeyPatch
) -> None:
    none = [c.decision for _, c in drawn if c.decision and c.decision.stroke[0] == 0]
    assert all(d.started is None for d in none)
    # They are one in ten, and nobody of the few drawn need be one: this adult of 45 is, at the
    # draw at which anyone else starts.
    r, _, c = forced(monkeypatch, 1855, before_end(500), start=0.0)
    assert c.decision is not None and c.decision.stroke == (0, ())
    assert (c.decision.started, c.decision.reason, c.started) == (None, "score 0", ())
    assert c.collections[0][1] == ("FBC", "EUC", "TFT")
    assert not any(p.code == "COAG" for e in r.episodes for p in e.panels)


def test_a_medicine_for_the_rate_starts_from_90_and_no_beta_blocker_with_asthma(
    drawn: Drawn,
) -> None:
    for r, c in drawn:
        assert c.diagnosed is not None
        for_rate = [m for m in c.started if m.drug_class in RATE_CLASSES]
        assert not for_rate or c.onset.rate >= 90, r.person.id
        asthma = any(x.concept == "asthma" and x.active_on(c.diagnosed) for x in r.conditions)
        assert not (asthma and any(m.drug_class == "beta_blocker" for m in for_rate)), r.person.id
    assert any(m.drug_class in RATE_CLASSES for _, c in drawn for m in c.started)


def test_nobody_takes_two_medicines_of_one_class_for_the_rate(drawn: Drawn) -> None:
    """On every day a medicine starts, not the last alone (ruled 2026-12-30)."""
    for r, _ in drawn:
        for day in {m.started for m in r.medications}:
            taken = Counter(m.drug_class for m in r.taking(day))
            assert all(taken[k] <= 1 for k in (*RATE_CLASSES, "anticoagulant")), (r.person.id, day)


def test_a_medicine_for_the_rate_stops_only_for_the_next_one_of_its_class(drawn: Drawn) -> None:
    for r, c in drawn:
        for m in c.started:
            row = next(x for x in r.medications if (x.drug, x.started) == (m.drug, m.started))
            if m.drug_class not in RATE_CLASSES or row.stopped is None:
                continue
            (following,) = [
                x
                for x in r.medications
                if x.drug_class == m.drug_class and x.started == row.stopped
            ]
            assert row.reason_stopped == (
                "dose changed" if following.drug == m.drug else f"changed to {following.drug}"
            )


def test_no_antiplatelet_or_nsaid_from_the_day_an_anticoagulant_starts(drawn: Drawn) -> None:
    for r, c in drawn:
        started = anticoagulant_of(c)
        if started is None:
            assert c.stopped == ()
            continue
        assert c.stopped == (("antiplatelet", started.started), ("nsaid", started.started))
        for m in r.medications:
            if m.drug_class in ("antiplatelet", "nsaid"):
                assert m.stopped is not None and m.stopped <= started.started, r.person.id


def test_the_number_started_is_that_of_the_chances(drawn: Drawn) -> None:
    groups: dict[str, list[tuple[float, bool]]] = {"1": [], "2 or more": [], "from 85": []}
    for r, c in drawn:
        d = c.decision
        if d is None:
            continue
        age = r.person.age_on(d.day)
        p = chance(d.stroke[0], d.bleeding[0], age, CFG)
        if d.stroke[0]:
            key = "1" if d.stroke[0] == 1 else "from 85" if age >= 85 else "2 or more"
            groups[key].append((p, d.started is not None))
        # Exact for each, whatever the number of patients in a group.
        assert (d.started is not None) == (c.onset.start < p), r.person.id
        why = reason(d.stroke[0], d.bleeding[0], age)
        assert d.reason == (None if d.started else why), r.person.id
        assert d.stroke == score(r, d.day), r.person.id
        assert (d.started is not None) == (anticoagulant_of(c) is not None), r.person.id
    for key, rows in groups.items():
        assert rows, key
        error = math.sqrt(sum(p * (1 - p) for p, _ in rows))
        assert abs(sum(started for _, started in rows) - sum(p for p, _ in rows)) <= 3 * error, key


def test_the_tests_are_those_owed(drawn: Drawn) -> None:
    for r, c in drawn:
        assert c.diagnosed is not None
        first = next((x for x in c.collections if x[2] == NEW), None)
        asked = first[1] if first else ()
        if first is not None:
            assert ("COAG" in asked) == (score(r, c.diagnosed)[0] >= 1), r.person.id
        recent = {
            p.code
            for e in r.episodes
            if 0 <= (c.diagnosed - e.collected.date()).days <= CFG["recent_test_days"]
            for p in e.panels
        }
        assert not recent & set(asked), r.person.id
    assert any("COAG" in panels for _, c in drawn for _, panels, _ in c.collections)


def test_a_coagulation_profile_reports_its_four_tests(drawn: Drawn) -> None:
    seen = 0
    for r, _ in drawn:
        for e in r.episodes:
            if profile := panel_of(e, "COAG"):
                assert set(profile) == {"pt", "inr", "aptt", "fibrinogen"}, r.person.id
                seen += 1
    assert seen


def test_nobody_without_the_course_has_a_coagulation_profile(
    everyone: tuple[list[tuple[PatientRecord, Baseline]], list[str]],
) -> None:
    """Theirs would be measured from the stream of all their tests, and move the later ones."""
    assert everyone[1] == []


def test_a_panel_is_repeated_where_a_result_of_it_was_clearly_abnormal(drawn: Drawn) -> None:
    repeats = 0
    for r, c in drawn:
        if not c.collections:
            continue
        day, panels, why = c.collections[0]
        assert why == NEW
        ill, e = kidney_disease(r, day), collection_on(r, day)
        outside = {code for code in panels if sorted_out(panel_of(e, code).values(), ill)[0]}
        later = {code for _, codes, _ in c.collections[1:] for code in codes}
        assert all(x[2] == REPEAT for x in c.collections[1:])
        if day + timedelta(days=CFG["repeat_days"] + 14) < end_of(r):
            assert later == outside, r.person.id
        assert later <= outside, r.person.id
        repeats += bool(later)
    assert repeats


def test_the_anticoagulant_is_the_labels_for_the_results_that_were_read(
    everyone: tuple[list[tuple[PatientRecord, Baseline]], list[str]],
) -> None:
    started = 0
    for r, b in everyone[0]:
        c = b.fibrillation
        assert c is not None
        entry = anticoagulant_of(c)
        if entry is None:
            continue
        assert c.decision is not None and c.decision.day == entry.started
        started += 1
        age, results = r.person.age_on(entry.started), read_on(r, entry.started)
        if c.decision.by_hospital:  # on what it measured itself
            assert c.tests is not None
            results = {x.analyte: x for p in c.tests.panels for x in p.results}
        elif c.tests is not None:
            results = read_on(replace(r, episodes=c.known(r.episodes)), entry.started)
        creatinine, egfr = results["creatinine"].value, results["egfr"].value
        drug = anticoagulant(c.onset.drug, age, creatinine, egfr)
        assert entry.drug == drug == c.decision.started, r.person.id
        if drug != "warfarin":
            assert entry.strength == label_dose(drug, age, creatinine, egfr), r.person.id
            assert (entry.pbs_code is not None) == pbs_met(r, entry.started), r.person.id
    assert started > 10


def test_the_same_seed_gives_the_same_course(drawn: Drawn) -> None:
    """The course is played many times while a specialist's advice is weighed (advice.followed)."""
    for r, c in drawn[:8]:
        again, usual = draw_patient(SPEC, int(r.person.id[3:]))
        assert again == r and usual.fibrillation == c
