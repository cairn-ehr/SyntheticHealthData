"""Chronic kidney disease found during an adult's history (issue 20): the maintainer's rulings
of 2026-12-17 and 18 (docs/superpowers/specs/2026-12-17-adult-onset-ckd-design.md), held over a
cohort with enough new patients to show the rare courses."""

from __future__ import annotations

from collections import Counter
from datetime import date, timedelta
from itertools import pairwise

import pytest

from synthetichealthdata.cohort import (
    adult_onset,
    kidney_diagnosis,
    kidney_failure,
    kidney_notes,
    kidney_onset,
    visits,
)
from synthetichealthdata.cohort.equations import creatinine_for, egfr_ckd_epi
from synthetichealthdata.cohort.kidney_diagnosis import Course
from synthetichealthdata.cohort.medicines import _dosed, _entry, _strengths, strength_of
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord, Result
from synthetichealthdata.cohort.monitoring import ckd_plan
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.prevalence import marginal
from synthetichealthdata.cohort.rendering import Context, _day, unsettled
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, _band, parameters

SPEC = CohortSpec(seed=4, patients=9000, child_share=0.0)
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
CFG = parameters()["onset"]["ckd"]
MONITORING = parameters()["monitoring"]
BELOW, APART = CFG["egfr_below"], CFG["confirmed_after_days"]

New = list[tuple[PatientRecord, Course]]


@pytest.fixture(scope="module")
def everyone() -> list[tuple[PatientRecord, Baseline]]:
    """Every adult who could have been drawn: at stage 3a when the history starts, or drawn."""
    drawn = (draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1))
    return [(r, b) for r, b in drawn if r.ckd_stage == "G3a" or _crosses(b)]


@pytest.fixture(scope="module")
def new(everyone: list[tuple[PatientRecord, Baseline]]) -> New:
    """The patients whose eGFR crosses 60 during the history, diagnosed in it or not."""
    return [(r, b.kidney) for r, b in everyone if b.kidney is not None and _crosses(b)]


@pytest.fixture(scope="module")
def diagnosed(new: New) -> New:
    """Those diagnosed by their eGFR: one who has a urine albumin/creatinine ratio every year may
    be diagnosed by that first (kidney_albuminuria.py, test_albuminuria_course.py)."""
    return [(r, c) for r, c in new if c.diagnosed is not None and not _by_ratio(c)]


def _crosses(b: Baseline) -> bool:
    return b.kidney is not None and b.kidney.crosses is not None


def _by_ratio(c: Course) -> bool:
    return bool(c.visits) and c.visits[0].kind == "albuminuria"


def _onset(r: PatientRecord) -> date | None:
    return next((c.onset for c in r.conditions if c.concept == "ckd"), None)


def _end(r: PatientRecord) -> date:
    return r.person.death_date or SPEC.as_of


def _results(e: Episode) -> dict[str, Result]:
    return {x.analyte: x for p in e.panels for x in p.results}


def _on(r: PatientRecord, day: date) -> Episode:
    return next(e for e in r.episodes if e.collected.date() == day)


def _note(r: PatientRecord, n: int) -> Document:
    return next(d for d in r.documents if d.id.endswith(f"-NOTE-CKD{n}"))


def _within(found: int, of: int, share: float) -> bool:
    """Whether `found` of `of` is within 3 standard errors of `share`."""
    return abs(found - of * share) < 3 * (of * share * (1 - share)) ** 0.5


def test_the_share_drawn_is_the_published_rate(
    everyone: list[tuple[PatientRecord, Baseline]],
) -> None:
    share = parameters()["conditions"]["ckd"]["stages"]["G3a"]
    expected = variance = 0.0
    for r, b in everyone:
        if b.diabetes is not None:
            continue  # one course at a time: the kidney disease of these predates the history
        age, sex = r.person.age_on(SPEC.as_of), r.person.sex
        years = (_end(r) - START).days / 365.25
        p = adult_onset.chance(age, sex, years / share, marginal("ckd", sex, _band(age)), CFG)
        expected += p
        variance += p * (1 - p)
    found = sum(_crosses(b) for _, b in everyone)
    assert abs(found - expected) < 3 * variance**0.5, (found, expected)
    assert found > 150


def test_the_usual_egfr_is_60_on_the_drawn_day(
    everyone: list[tuple[PatientRecord, Baseline]],
) -> None:
    """As a laboratory would measure it on the medicines of that day."""
    raised = parameters()["effects"]["creatinine_relative"]
    plain = treated = 0
    for r, b in everyone:
        if b.kidney is None or not _crosses(b):
            continue
        assert b.egfr_decline >= CFG["least_decline"]
        day = b.kidney.crosses
        moving = [m for m in r.medications if m.drug_class in raised]
        if any(m.started >= START for m in moving):
            continue  # started on advice or by the course: not known when the day was set
        factor = 1 + sum(raised[m.drug_class] for m in moving if m.active_on(day))
        age, sex = r.person.age_on(day), r.person.sex
        usual = b.egfr - b.egfr_decline * (day - START).days / 365.25
        measured = egfr_ckd_epi(creatinine_for(usual, age, sex) * factor, age, sex)
        assert measured == pytest.approx(CFG["crosses_at"], abs=0.01), r.person.id
        plain += factor == 1
        treated += factor > 1
    assert plain > 20 and treated > 20


def test_nothing_treats_the_patient_as_having_kidney_disease_before_the_diagnosis(
    new: New,
) -> None:
    open_ = 0
    for r, c in new:
        onset = _onset(r)
        assert onset == c.diagnosed
        assert r.ckd_stage is None
        known = onset or date.max
        open_ += onset is None
        assert known == date.max or START <= known < _end(r)
        for d in r.documents:
            if d.written.date() >= known:
                continue
            assert not any("kidney disease" in p for p in d.facts.get("problems", [])), d.id
            assert "CKD G" not in d.text and "CKD stage" not in d.text, (d.id, d.text)
            assert "hronic kidney disease" not in d.text, (d.id, d.text)
            assert d.title != "Ultrasound kidneys and bladder", d.id
        for e in r.episodes:
            if e.collected.date() < known:
                assert kidney_diagnosis.NEW not in e.reasons
    assert open_ > 20 and len(new) - open_ > 50


def test_the_plan_of_kidney_disease_starts_at_the_diagnosis(new: New) -> None:
    yearly = reviewed = 0
    for r, c in new:
        known = c.diagnosed or date.max
        routine = [e for e in r.episodes if "routine monitoring" in e.reasons]
        alone = not any(x.concept in ("type_2_diabetes", "heart_failure") for x in r.conditions)
        if alone and not c.yearly:  # nor one with high blood pressure who has a yearly uACR
            # Before the diagnosis: once a year, and no uACR with it.
            before = [e.collected.date() for e in routine if e.collected.date() < known]
            for a, b in pairwise(before):
                assert (b - a).days >= 0.8 * MONITORING["default"] - 5, r.person.id
                yearly += 1
            for e in routine:
                if e.collected.date() < known and set(e.reasons) == {"routine monitoring"}:
                    assert "ACR" not in {p.code for p in e.panels}, e.id
        if c.diagnosed is None:
            continue
        assert c.stage is not None
        # From the diagnosis: the next review within the interval of the action plan.
        interval = MONITORING["ckd_plan"][ckd_plan(c.stage, c.plan_category)]
        due = c.diagnosed + timedelta(days=round(interval * 1.2) + 7)
        if due < _end(r):
            after = [e.collected.date() for e in routine if c.diagnosed < e.collected.date()]
            assert after and after[0] <= due, (r.person.id, c.diagnosed, after[:1], interval)
            reviewed += 1
    assert yearly > 50 and reviewed > 20


def test_every_diagnosis_rests_on_results_that_meet_the_handbooks_rule(diagnosed: New) -> None:
    for r, c in diagnosed:
        assert c.diagnosed is not None
        settled = [x for x in kidney_failure.egfr_results(r) if x[0].date() < c.diagnosed]
        assert kidney_failure.confirmed_on(settled, BELOW, APART) is not None, r.person.id
        visit, note = c.visits[0], _note(r, 1)
        assert visit.day == c.diagnosed == note.written.date()
        assert note.title == "New diagnosis: chronic kidney disease"
        values = []
        for day in visit.tests:
            # Not one of an acute admission or of the weeks after it.
            assert unsettled(r, day) is None, (r.person.id, day)
            e = _on(r, day)
            assert e.issued.date() <= c.diagnosed
            values.append(_results(e)["egfr"].value)
            # As the laboratory printed it.
            assert f"{values[-1]:g} on {_day(day)}" in note.text, (note.id, note.text)
        assert all(v < BELOW for v in values), (r.person.id, values)
        assert (visit.tests[-1] - visit.tests[0]).days >= APART
        assert f"CKD stage {c.stage[1:] if c.stage else ''}" in note.text


def test_the_note_states_the_uacr_as_printed_and_stages_by_it(diagnosed: New) -> None:
    staged = unstaged = 0
    for r, c in diagnosed:
        assert c.diagnosed is not None
        note = _note(r, 1)
        found = Context(r, c.diagnosed).results().get("uacr")
        if found is not None and (c.diagnosed - found[1].collected.date()).days > 365:
            found = None  # too old to stage by
        if found is None:
            assert c.category is None and "No uACR in the last 12 months" in note.text
            assert "uACR" in note.facts["plan"][1]  # requested with the other tests
            unstaged += 1
        else:
            # As the laboratory prints it, to one decimal place.
            shown = f"uACR {found[0].value:.1f} mg/mmol on {_day(found[1].collected)}"
            assert shown in note.text, (note.id, note.text)
            a2, a3 = MONITORING["albuminuria_a2"], MONITORING["albuminuria_a3"]
            value = found[0].value
            assert c.category == ("A3" if value > a3 else "A2" if value >= a2 else "A1")
            assert f"({c.category})" in note.text
            staged += 1
    assert staged > 20 and unstaged > 5


def test_without_two_low_results_three_months_apart_there_is_no_diagnosis(new: New) -> None:
    ended = cut = 0
    for r, c in new:
        confirmed = kidney_failure.confirmed_on(kidney_failure.egfr_results(r), BELOW, APART)
        if confirmed is None:
            assert _onset(r) is None or _by_ratio(c), r.person.id
        elif c.diagnosed is None:
            cut += 1  # confirmed too late for the visit, or overlooked and not seen again
        for e in r.episodes:
            if visits.REPEAT in e.reasons and "egfr" in _results(e):
                ended += _results(e)["egfr"].value >= BELOW
    assert ended > 10 and cut > 0


def test_the_shares_of_the_responses_are_the_parameters() -> None:
    drawn = Counter(kidney_onset.response(i / 1000, CFG) for i in range(1000))
    assert drawn["handbook"] == round(1000 * CFG["by_the_handbook"])
    assert drawn["repeat"] == round(1000 * CFG["one_repeat"])
    assert drawn["none"] == 1000 - drawn["handbook"] - drawn["repeat"]


def test_each_response_is_what_the_handbook_or_the_gp_does(new: New) -> None:
    seen: Counter[str] = Counter()
    for r, c in new:
        for first, kind in c.responses:
            seen[kind] += 1
            issued = _on(r, first).issued.date()
            repeats = [d for d, _, reason in c.collections if reason == visits.REPEAT]
            mine = [d for d in repeats if first < d <= first + timedelta(days=120)]
            if kind == "none":
                assert not mine
            if kind == "handbook" and mine:
                # Within 7 days of the result, but for a weekend, a holiday or a hospital stay.
                assert 5 <= (mine[0] - issued).days <= 14, (r.person.id, first, mine)
                assert {"EUC", "ACR"} <= {p.code for p in _on(r, mine[0]).panels}
            if kind == "repeat" and mine:
                assert (mine[0] - first).days >= 90
    total = sum(seen.values())
    assert total > 200
    assert _within(seen["handbook"], total, CFG["by_the_handbook"]), seen
    assert _within(seen["repeat"], total, CFG["one_repeat"]), seen


def test_one_confirmed_result_in_ten_is_overlooked(new: New) -> None:
    confirmed = [c for _, c in new if c.confirmed is not None]
    assert len(confirmed) > 80
    assert _within(sum(c.overlooked for c in confirmed), len(confirmed), CFG["overlooked"])
    assert any(c.overlooked and c.diagnosed for c in confirmed)


def test_an_ace_inhibitor_starts_only_with_albuminuria_and_a_potassium_that_allows_it(
    new: New,
) -> None:
    """Over everyone diagnosed, by the eGFR or by the ratio: the blood pressure allows a start in
    some, and four in ten of those have one (ruled 2026-12-25; test_albuminuria_course.py)."""
    started = 0
    limit = parameters()["advice"]["acei_arb_potassium_below"]
    for r, c in new:
        if c.diagnosed is None:
            continue
        new_ones = [
            m for m in r.medications if m.drug_class == "acei_arb" and m.started == c.diagnosed
        ]
        if not new_ones:
            continue
        started += 1
        latest = Context(r, c.diagnosed).results()
        assert latest["uacr"][0].value >= MONITORING["albuminuria_a2"]
        assert latest["potassium"][0].value < limit
        before = c.diagnosed - timedelta(days=1)
        assert not any(m.drug_class == "acei_arb" for m in r.taking(before))
        note = _note(r, 1)
        assert f"Start {new_ones[0].line}" in note.text, note.text
        assert new_ones[0].strength == _lowest(new_ones[0].drug), r.person.id
        low, high = MONITORING["after_start_days"]
        if c.diagnosed + timedelta(days=high + 7) < _end(r):
            checks = [
                (e.collected.date() - c.diagnosed).days
                for e in r.episodes
                if f"after starting {new_ones[0].drug}" in e.reasons
            ]
            assert checks and low <= checks[0] <= high + 7, (r.person.id, checks)
    assert started > 3


def _lowest(drug: str) -> str:
    """The lowest strength the PBS lists for `drug`, as a record states it: "75 mg"."""
    stated = [strength_of(o["form"], drug) for o in _strengths()[drug]]
    return min((s for s in stated if s), key=lambda s: float(s.split()[0]))


@pytest.mark.parametrize("u", [0.0, 0.5, 0.999])
def test_a_medicine_started_low_has_its_lowest_strength_whatever_the_draw(u: float) -> None:
    """Ruled 2026-12-18: an ACE inhibitor or ARB starts low, irbesartan at 75 mg."""
    entry = _entry("irbesartan", "acei_arb", date(2025, 3, 3), None)
    assert _dosed(entry, u, lowest=True).strength == "75 mg"
    assert {_dosed(entry, x / 10).strength for x in range(10)} == {"75 mg", "150 mg", "300 mg"}


def test_the_note_of_the_diagnosis_advises_on_fluids_and_salt(diagnosed: New) -> None:
    """Ruled 2026-12-18: the advice to stay well hydrated and to restrict salt. A patient with
    heart failure has their fluid restriction reinforced instead, with the signs of
    dehydration, and the salt restriction emphasised."""
    failing = 0
    for r, c in diagnosed:
        assert c.diagnosed is not None
        plan = _note(r, 1).facts["plan"]
        heart = any(x.concept == "heart_failure" and x.active_on(c.diagnosed) for x in r.conditions)
        failing += heart
        given, other = kidney_notes.ADVICE_IN_HEART_FAILURE, kidney_notes.ADVICE
        if not heart:
            given, other = other, given
        assert given in plan and other not in plan, r.person.id
    assert failing
    for words in ("Fluid restriction", "darker urine", "mucous membranes", "skin turgor", "Salt"):
        assert words in kidney_notes.ADVICE_IN_HEART_FAILURE


def test_kidney_disease_is_found_beside_diabetes_found_in_the_same_history(
    everyone: list[tuple[PatientRecord, Baseline]],
) -> None:
    """Ruled 2026-12-18. Each course reads what the other did: every collection either states
    is in the record, with the result it is about."""
    both = [(r, b) for r, b in everyone if b.kidney is not None and b.diabetes is not None]
    assert both
    for r, b in both:
        assert b.kidney is not None and b.diabetes is not None
        on = {e.collected.date(): _results(e) for e in r.episodes}
        for seen in b.diabetes.visits:
            assert all("hba1c_ifcc" in on[day] for day in seen.tests), r.person.id
        for visit in b.kidney.visits:
            assert all("egfr" in on[day] for day in visit.tests), r.person.id
        planned = [day for day, _, _ in b.kidney.collections]
        planned += [*b.diabetes.tests, *b.diabetes.follow_ups]
        if b.diabetes.first_tests and b.diabetes.first_tests[1]:
            planned.append(b.diabetes.first_tests[0])
        assert all(day in on for day in planned if day < _end(r)), r.person.id
    assert any(b.kidney and b.kidney.diagnosed for _, b in both)


def test_the_two_courses_settle_where_finding_diabetes_changes_the_kidney_plan() -> None:
    """This patient's did not: diabetes found in November made the uACR A2 and the plan
    orange, whose July collection was then where the diabetes was found, and so on in turn.
    The day diabetes is found on is chosen beside the kidney course without it, and is a
    routine collection whatever follows."""
    record, usual = draw_patient(CohortSpec(seed=9, patients=2500, child_share=0.0), 220)
    assert usual.diabetes is not None and usual.kidney is not None
    assert usual.diabetes.diagnosed and usual.kidney.diagnosed
    found = next(e for e in record.episodes if e.collected.date() == usual.diabetes.tests[0])
    assert "routine monitoring" in found.reasons


def test_nobody_takes_an_nsaid_from_the_diagnosis_on(diagnosed: New) -> None:
    stopped = 0
    for r, c in diagnosed:
        assert c.diagnosed is not None
        for m in r.medications:
            if m.drug_class != "nsaid":
                continue
            assert m.started < c.diagnosed, (r.person.id, m.drug)
            assert m.stopped is not None and m.stopped <= c.diagnosed, (r.person.id, m.drug)
            if m.stopped == c.diagnosed:
                assert m.reason_stopped == CFG["nsaid_stopped"]
                assert f"Stop {m.drug}" in _note(r, 1).text
                assert c.stopped == m.drug
                stopped += 1
    assert stopped > 3


def test_a_pain_management_review_follows_every_stopped_nsaid(new: New) -> None:
    reviewed = started = 0
    low, high = CFG["pain_review_days"]
    for r, c in new:  # however the disease was found
        if c.diagnosed is None:
            continue
        assert c.diagnosed is not None
        reviews = [v for v in c.visits if v.kind == "pain review"]
        if c.stopped is None:
            assert not reviews
            continue
        if c.diagnosed + timedelta(days=high + 7) >= _end(r):
            continue  # the history may end first
        (visit,) = reviews
        assert low <= (visit.day - c.diagnosed).days <= high + 7
        note = _note(r, 2)
        assert note.title == "Pain management review" and note.written.date() == visit.day
        assert c.stopped in note.text.lower()
        taken = [
            m
            for m in r.medications
            if "paracetamol" in m.drug and (m.stopped is None or m.stopped > visit.day)
        ]
        assert taken, r.person.id
        started += any(m.started == visit.day for m in taken)
        if any(m.started == visit.day for m in taken):
            assert f"Start {taken[-1].line}" in note.text
        reviewed += 1
    assert reviewed > 3 and started > 0


def test_every_diagnosis_has_its_urine_report_and_its_ultrasound(diagnosed: New) -> None:
    normal = scanned = sent = 0
    for r, c in diagnosed:
        assert c.diagnosed is not None and c.urine is not None and c.ultrasound is not None
        assert c.urine >= c.diagnosed and c.ultrasound[0] >= c.diagnosed
        urines = [
            d
            for d in r.documents
            if d.title == "Urine microscopy and culture"
            and d.facts["collected"] == c.urine.isoformat()
        ]
        if c.urine + timedelta(days=7) < _end(r):
            (urine,) = urines
            assert "Casts: none seen." in urine.text and "No growth." in urine.text
            assert "Erythrocytes <10" in urine.text and "?casts" in urine.text
            assert urine.facts["outcome"] == "no_growth"
            sent += 1
        scans = [
            d
            for d in r.documents
            if d.title == "Ultrasound kidneys and bladder" and d.written.date() == c.ultrasound[0]
        ]
        if c.ultrasound[0] < _end(r):
            (scan,) = scans
            assert ("Normal kidneys." in scan.text) == c.ultrasound[1]
            assert ("chronic medical renal disease" in scan.text) != c.ultrasound[1]
            normal += c.ultrasound[1]
            scanned += 1
    assert sent > 50 and scanned > 50
    assert _within(normal, scanned, CFG["normal_ultrasound"]), (normal, scanned)
    # No two documents of a patient share an id.
    for r, _ in diagnosed:
        assert len({d.id for d in r.documents}) == len(r.documents)


def test_the_tests_of_the_diagnosis_are_not_repeats_of_recent_ones(diagnosed: New) -> None:
    for r, c in diagnosed:
        assert c.diagnosed is not None
        mine = [
            (d, panels) for d, panels, reason in c.collections if reason == kidney_diagnosis.NEW
        ]
        for day, panels in mine:
            for e in r.episodes:
                gap = (c.diagnosed - e.collected.date()).days
                if 0 <= gap <= CFG["recent_test_days"]:
                    assert not {p.code for p in e.panels} & set(panels), (r.person.id, day)


@pytest.mark.parametrize(("seed", "index"), [(1, 137), (2, 10828), (6, 15746)])
def test_no_blood_is_collected_on_the_day_of_the_diagnosis(seed: int, index: int) -> None:
    """What the diagnosis starts and stops acts from its day on, so a collection of that day
    would not be the result the GP read. These three had one there, before the visit moved
    on to the next free day."""
    record, baseline = draw_patient(CohortSpec(seed=seed, patients=20000, child_share=0.0), index)
    course = baseline.kidney
    assert course is not None and course.diagnosed is not None
    assert course.diagnosed not in {e.collected.date() for e in record.episodes}


def test_the_same_seed_gives_the_same_course(new: New) -> None:
    for r, c in new[:5]:
        again, usual = draw_patient(SPEC, int(r.person.id[3:]))
        assert again == r and usual.kidney == c
