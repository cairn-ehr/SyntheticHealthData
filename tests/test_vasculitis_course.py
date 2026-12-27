"""The course of ANCA-associated vasculitis found in an adult: its days, its tests, the admission
and its medicines (issue 120, step D2). The rulings are of 2026-12-27; see
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import glomerular, vasculitis
from synthetichealthdata.cohort.equations import creatinine_for, kdigo_g
from synthetichealthdata.cohort.glomerular import ANCA, Onset
from synthetichealthdata.cohort.medicines import _entry, min_egfr
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.monitoring import _episodes
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context, albuminuria_category
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.vasculitis_course import REASON, begun, played, with_reports
from tests.glomerular_cohort import SPEC, START, Anca, Drawn, anca, end_of, near, results

CFG = glomerular.parameters()["anca"]
DISCHARGE_DRUGS = ("prednisolone", "calcium + colecalciferol", "rituximab")
TESTS_AFTER = (14, 28, 42, 56, 70, 84, 114, 144, 174)
"""The days after the discharge of the tests the design asks for."""
PROPHYLAXIS = "trimethoprim + sulfamethoxazole"


@pytest.fixture(scope="module")
def ill() -> Anca:
    return anca()


@pytest.fixture(scope="module")
def without(ill: Anca) -> Drawn:
    """The patients of `ill` as they are where nobody has the disease."""
    return {i: draw_patient(replace(SPEC, glomerular_disease=0), i) for i in ill}


def own_egfr(b: Baseline, day: date) -> float:
    """What the patient's own kidneys would give on `day`: the line the illness departs from."""
    return b.egfr - b.egfr_decline * (day - START).days / 365.25


def usual_egfr(b: Baseline, c: vasculitis.Course, day: date) -> float:
    return vasculitis.egfr(c, own_egfr(b, day), day)


def test_who_is_left_out(ill: Anca, without: Drawn) -> None:
    assert len(ill) > 40
    for i, (r, b, c) in ill.items():
        assert b.diabetes is None and not without[i][0].admissions
        assert not any(x.concept == "ckd" and x.onset < c.first for x in r.conditions)
        assert not without[i][0].has("ckd") or without[i][0].ckd_stage is None
        assert [a.reason for a in r.admissions] == [REASON] * (c.admitted < end_of(r))


def test_the_days_follow_each_other(ill: Anca) -> None:
    for r, _, c in ill.values():
        assert START <= c.first < end_of(r)
        assert r.person.age_on(c.first) >= 18
        # Each day is so many days after another, then up to 4 more to the next working day
        # (a weekend and Christmas), and a letter or the kidney review 2 more past a collection.
        assert c.first < c.collected <= c.first + timedelta(days=1 + 4)
        assert c.collected < c.admitted <= c.collected + timedelta(days=1 + 4)
        assert c.collected < c.urine <= c.collected + timedelta(days=3 + 4)
        assert c.collected < c.serology <= c.collected + timedelta(days=7 + 4)
        assert 8 <= (c.discharged - c.admitted).days <= 16
        assert c.admitted < c.rituximab < c.discharged
        assert c.discharged < c.review <= c.discharged + timedelta(days=7 + 4)
        # Every 2 weeks for 3 months, then monthly to 6 months.
        assert len(c.tests) == len(TESTS_AFTER)
        for after, day in zip(TESTS_AFTER, c.tests, strict=True):
            assert 0 <= (day - c.discharged).days - after <= 4
        first, second = ((day - c.discharged).days for day in c.letters)
        assert 42 <= first <= 56 + 6 and 175 <= second <= 195 + 6
        late = min(t for t in c.tests if t >= c.admitted + timedelta(days=90))
        assert late + timedelta(days=3) <= c.kidney_review <= late + timedelta(days=10 + 6)


def test_the_first_creatinine_is_two_to_five_times_the_patient_s_own(ill: Anca) -> None:
    ratios = []
    for r, b, c in ill.values():
        first = [x for e, x in results(r, "creatinine") if e.collected.date() == c.collected]
        if c.collected >= end_of(r):
            assert not first
            continue
        own = creatinine_for(own_egfr(b, c.collected), r.person.age_on(c.collected), r.person.sex)
        ratios.append(first[0].value / own)
        # The test's own scatter and what a medicine adds to the creatinine lie on top.
        assert 2 * 0.8 < ratios[-1] < 5 * 1.4
        assert 2 <= c.times <= 5
    assert len(ratios) > 40 and 2.7 < sorted(ratios)[len(ratios) // 2] < 4.3


def test_the_first_result_is_out_the_day_it_is_collected(ill: Anca) -> None:
    for r, _, c in ill.values():
        for e in r.episodes:
            if e.collected.date() == c.collected and not e.id.endswith("-G001"):
                assert e.issued.date() == c.collected and e.issued > e.collected
                assert {"EUC", "FBC", "LFT", "CRP"} <= {p.code for p in e.panels}


def test_the_first_crp_and_haemoglobin(ill: Anca) -> None:
    crp, haemoglobin = (
        [x.value for r, _, c in ill.values() for e, x in results(r, analyte)
         if e.collected.date() == c.collected]
        for analyte in ("crp", "haemoglobin")
    )  # fmt: skip
    assert len(crp) > 40 and len(haemoglobin) > 40
    low, high = CFG["crp"]
    assert low < sorted(crp)[len(crp) // 2] < high and min(crp) > 3
    low, high = CFG["haemoglobin"]
    assert all(low - 12 <= value <= high + 12 for value in haemoglobin)


def test_exactly_one_antibody_is_raised(ill: Anca) -> None:
    seen = mpo = 0
    for r, _, c in ill.values():
        reports = [e for e in r.episodes if e.id.endswith("-G001")]
        assert len(reports) == (c.serology < end_of(r))
        for e in reports:
            seen += 1
            mpo += c.antibody == "anti_mpo"
            assert (e.collected.date(), e.issued.date()) == (c.collected, c.serology)
            assert [p.code for p in e.panels] == ["ANCA", "GBM"]
            flags = {x.analyte: (x.flag, x.value) for p in e.panels for x in p.results}
            assert flags[c.antibody] == ("H", round(c.titre, 1)) and 10 <= c.titre <= 100
            others = {"anti_mpo", "anti_pr3", "anti_gbm"} - {c.antibody}
            assert {flags[k][0] for k in others} == {"N"}
    assert seen > 40 and near(mpo, seen, CFG["mpo"])


def test_the_antibodies_come_back_during_the_stay(ill: Anca) -> None:
    assert all(c.admitted < c.serology < c.discharged for _, _, c in ill.values())


def test_what_stops_at_the_admission(ill: Anca) -> None:
    classes = {*CFG["withheld"], *CFG["ceased"]}
    stopped = 0
    for r, _, c in ill.values():
        if c.admitted >= end_of(r):
            assert not c.stopped
            continue
        assert not any(m.drug_class in classes for m in r.taking(c.admitted))
        that_day = [m for m in r.medications if m.stopped == c.admitted and m.drug_class in classes]
        assert sorted(m.drug for m in that_day) == sorted(c.stopped)
        assert set(r.admissions[0].withheld) == {m.drug_class for m in that_day}
        for m in that_day:
            held = m.drug_class in CFG["withheld"]
            reasons = (CFG["withheld_reason"], CFG["not_restarted"]) if held else ()
            assert m.reason_stopped in (reasons or (CFG["ceased_reason"],))
        stopped += bool(that_day)
    assert stopped > 10


def test_no_nsaid_or_sglt2_inhibitor_ever_again(ill: Anca) -> None:
    for r, _, c in ill.values():
        later = [m for m in r.medications if m.stopped is None or m.stopped > c.admitted]
        assert c.admitted >= end_of(r) or not any(m.drug_class in CFG["ceased"] for m in later)


def as_begun(i: int, c: vasculitis.Course, end: date) -> tuple[PatientRecord, Baseline]:
    """Patient `i` with the course at its start, for a history that ends on `end`: drawn without
    the disease, which is then begun on the day it was."""
    record, usual = draw_patient(replace(SPEC, glomerular_disease=0), i)
    return begun(SPEC.seed, replace(record, documents=()), usual, Onset(ANCA, c.first), START, end)


def _in_the_window(record: PatientRecord, c: vasculitis.Course) -> list[str]:
    """The medicines of a class the hospital withholds or ceases that are taken on some day from
    the admission to the nephrologist's first letter."""
    return [
        m.drug
        for m in record.medications
        if m.drug_class in (*CFG["withheld"], *CFG["ceased"])
        and m.started < c.letters[0]
        and (m.stopped is None or m.stopped > c.admitted)
    ]


def test_nothing_withheld_starts_before_the_first_letter(ill: Anca) -> None:
    """A medicine of a class the hospital withholds, which the record was to start during the stay
    or soon after it, is not started: the nephrologist's first letter decides on that class."""
    tried = 0
    for i, (r, _, c) in ill.items():
        end = end_of(r)
        assert c.admitted >= end or not _in_the_window(r, c)
        if c.discharged >= end:
            continue
        record, usual = as_begun(i, c, end)
        in_hospital, soon_after = c.admitted + timedelta(days=2), c.discharged + timedelta(days=5)
        made_up = (
            _entry("hydrochlorothiazide", "thiazide_diuretic", in_hospital, None),
            _entry("irbesartan", "acei_arb", soon_after, None),
        )
        record = replace(record, medications=(*record.medications, *made_up))
        record, _ = played(SPEC.seed, record, usual, START, end)
        assert not _in_the_window(record, c)
        tried += 1
    assert tried > 20


def test_a_medicine_that_comes_back_keeps_the_stop_it_had(ill: Anca) -> None:
    """A withheld medicine that was to stop later (changed for another of its class, say) stops
    that day once it is back, and the other follows it. One that was to stop before the first
    letter does not come back, and nothing follows it."""
    kept = gone = 0
    for i, (r, b, c) in ill.items():
        end = end_of(r)
        for days, comes_back in (((c.letters[0] - c.admitted).days + 30, True), (10, False)):
            change = c.admitted + timedelta(days=days)
            if not c.back or change >= end:
                continue
            record, usual = as_begun(i, c, end)
            old = next(
                m for m in record.medications if m.drug == c.back[0] and m.active_on(c.admitted)
            )
            other = replace(old, drug="another of its class", started=change)
            rest = [
                m
                for m in record.medications
                if m.drug_class != old.drug_class or m.started < old.started
            ]
            changed = replace(old, stopped=change, reason_stopped="adverse effect")
            record = replace(record, medications=(*rest, changed, other))
            record, _ = played(SPEC.seed, record, usual, START, end)
            later = [
                m
                for m in record.medications
                if m.drug_class == old.drug_class and m.started >= c.admitted
            ]
            if not comes_back:
                assert not later
                gone += 1
            elif any(m.drug == old.drug for m in later):
                again = next(m for m in later if m.drug == old.drug)
                assert (again.started, again.stopped) == (c.letters[0], change)
                assert again.reason_stopped == "adverse effect"
                lowest = min(usual_egfr(b, c, change), usual_egfr(b, c, end))
                allowed = lowest >= min_egfr(other.drug, other.drug_class)
                assert [m.drug for m in later if m is not again] == [other.drug] * allowed
                kept += 1
    assert kept > 3 and gone > 3


def test_no_letter_is_written_on_a_day_of_the_tests_or_the_day_after(ill: Anca) -> None:
    """A letter quotes the results on file: none of the course's own is collected on its day,
    nor the day before, when the laboratory may not have issued it yet."""
    for _, _, c in ill.values():
        assert not any(0 <= (day - t).days <= 1 for day in c.letters for t in c.tests)


def test_nothing_starts_below_its_kidney_limit(ill: Anca) -> None:
    """A medicine that would start after the nephrologist's first letter (on a specialist's advice,
    say) is not started below its kidney limit, and an SGLT2 inhibitor never."""
    kept = dropped = 0
    for i, (r, b, c) in ill.items():
        end = end_of(r)
        day = c.letters[0] + timedelta(days=20)
        if day >= end:
            continue
        record, usual = as_begun(i, c, end)
        made_up = (
            _entry("metformin", "metformin", day, None),
            _entry("dapagliflozin", "sglt2_inhibitor", day, None),
        )
        record = replace(record, medications=(*record.medications, *made_up))
        record, _ = played(SPEC.seed, record, usual, START, end)
        lowest = min(usual_egfr(b, c, day), usual_egfr(b, c, end))
        starts = {m.drug for m in record.medications if m.started == day}
        assert "dapagliflozin" not in starts
        # Not where metformin was withheld and did not come back either.
        refused = "metformin" in c.stopped and "metformin" not in c.back
        allowed = lowest >= min_egfr("metformin", "metformin") and not refused
        assert ("metformin" in starts) == allowed
        kept += "metformin" in starts
        dropped += "metformin" not in starts
    assert kept and dropped


def test_the_medicines_of_the_discharge(ill: Anca) -> None:
    done = running = 0
    for r, _, c in ill.values():
        ours = {m.drug: m for m in r.medications if m.drug in (*DISCHARGE_DRUGS, PROPHYLAXIS)}
        if c.discharged >= end_of(r):
            assert not ours
            continue
        assert set(DISCHARGE_DRUGS) <= set(ours)
        assert {m.started for m in ours.values()} == {c.discharged}
        last = c.admitted + timedelta(days=1 + CFG["prednisolone_days"])
        # A stop the history does not reach is planned, not on record (`recorded_on`).
        reached = last <= end_of(r)
        for name in ("prednisolone", "calcium + colecalciferol"):
            m = ours[name]
            assert (m.stopped, m.planned_end) == ((last, None) if reached else (None, last))
            assert m.reason_stopped == (CFG["completed"] if reached else None)
        done += reached
        running += not reached
        assert "30 mg daily in week 2" in str(ours["prednisolone"].directions)
        rituximab = ours["rituximab"]
        assert (rituximab.stopped, rituximab.pbs_code) == (None, None)
        assert rituximab.directions == "six-monthly, renal unit"
    assert done and running


def test_no_prophylaxis_with_the_allergy_or_a_low_egfr(ill: Anca) -> None:
    given = withheld = 0
    for r, b, c in ill.values():
        if c.discharged >= end_of(r):
            continue
        low = usual_egfr(b, c, c.discharged) < CFG["no_prophylaxis_below_egfr"]
        allergic = r.allergic_to("sulfonamide_antibiotics")
        has = any(m.drug == PROPHYLAXIS for m in r.medications)
        assert has == (not low and not allergic)
        given += has
        withheld += not has
    assert given > 10 and withheld > 0


def test_the_condition_is_dated_at_the_visit_after_the_discharge(ill: Anca) -> None:
    told = 0
    for r, _, c in ill.values():
        dated = [x.onset for x in r.conditions if x.concept == ANCA]
        assert dated == [c.review] * (c.review < end_of(r))
        told += len(dated)
    assert told > 30


def test_what_comes_back_at_the_first_letter(ill: Anca) -> None:
    back = stays = 0
    for r, _, c in ill.values():
        held = [
            m for m in r.medications
            if m.stopped == c.admitted and m.drug_class in CFG["withheld"]
        ]  # fmt: skip
        if c.letters[0] >= end_of(r):
            assert not c.back
            assert all(m.reason_stopped == CFG["withheld_reason"] for m in held)
            continue
        latest = Context(r, c.letters[0]).results()
        egfr, potassium = latest["egfr"][0].value, latest["potassium"][0].value
        for m in held:
            allowed = egfr >= min_egfr(m.drug, m.drug_class)
            allowed = allowed and (m.drug_class != "acei_arb" or potassium < 5.0)
            again = [x for x in r.medications if x.drug == m.drug and x.started == c.letters[0]]
            assert len(again) == allowed and (m.drug in c.back) == allowed
            wanted = CFG["withheld_reason"] if allowed else CFG["not_restarted"]
            assert m.reason_stopped == wanted
            for x in again:
                assert (x.strength, x.stopped) == (m.strength, None)
                assert x.drug_class != "acei_arb" or x.check_after is not None
            back += allowed
            stays += not allowed
    assert back > 5 and stays > 0


def test_nobody_takes_two_of_a_class_at_once(ill: Anca) -> None:
    for r, _, _ in ill.values():
        for day in {m.started for m in r.medications}:
            taken = [m.drug_class for m in r.taking(day) if m.drug_class in CFG["withheld"]]
            assert len(taken) == len(set(taken))


def test_the_tests_after_the_discharge(ill: Anca) -> None:
    for r, _, c in ill.values():
        by_day = {e.collected.date(): {p.code for p in e.panels} for e in r.episodes}
        for day in c.tests:
            if day < end_of(r):
                assert {"EUC", "FBC", "CRP"} <= by_day[day]
        assert not any(c.admitted < day < c.discharged for day in c.tests)


def test_kidney_disease_is_on_record_only_if_it_lasts(ill: Anca) -> None:
    lasting = recovered = 0
    for r, b, c in ill.values():
        dated = [x.onset for x in r.conditions if x.concept == "ckd"]
        assert b.kidney is not None
        if c.kidney_review >= end_of(r):
            assert not dated and c.stage is None and b.kidney.diagnosed is None
            continue
        latest = Context(r, c.kidney_review).results()
        low = latest["egfr"][0].value < 60
        assert dated == [c.kidney_review] * low
        assert (c.stage is not None) == low == (b.kidney.diagnosed == c.kidney_review)
        assert "uacr" in latest  # collected for the stage
        # Read at the visit: each was issued on an earlier day.
        assert all(latest[k][1].issued.date() < c.kidney_review for k in ("egfr", "uacr"))
        if low:
            egfr, uacr = (latest[k][0].value for k in ("egfr", "uacr"))
            assert c.stage == (kdigo_g(egfr), albuminuria_category(uacr))
            assert (b.kidney.stage, b.kidney.category) == c.stage
        lasting += low
        recovered += not low
    assert lasting > 10 and recovered > 0


def test_no_kidney_failure_on_record(ill: Anca) -> None:
    for r, b, c in ill.values():
        assert not r.has("esrf") and not r.has("haemodialysis")
        settled = c.discharged + timedelta(days=c.settles_days)
        assert usual_egfr(b, c, settled) >= CFG["egfr_least"] - 1e-6
        assert usual_egfr(b, c, max(settled, end_of(r))) >= CFG["egfr_least"] - 1e-6


def test_a_history_that_ends_early(ill: Anca) -> None:
    """One patient's course, with the history ending in each of its gaps: only what came before."""
    i, whole = next(
        (i, c) for i, (r, _, c) in ill.items() if c.kidney_review < end_of(r) and c.stopped
    )
    days = (
        whole.collected,
        whole.admitted,
        whole.serology,
        whole.discharged,
        whole.review,
        whole.letters[0],
        whole.kidney_review,
        whole.letters[1],
        SPEC.as_of,
    )
    seen = set()
    for end in sorted(set(days)):
        r, b = as_begun(i, whole, end)
        c = b.glomerular
        assert isinstance(c, vasculitis.Course)
        # The patient was drawn with a whole history: what that planned for later is not ours.
        planned = {(m.drug, m.started) for m in r.medications}
        r, b = played(SPEC.seed, r, b, START, end)
        c = b.glomerular
        assert isinstance(c, vasculitis.Course)
        episodes = with_reports(random.Random(1), r, c, _episodes(SPEC.seed, r, b, START, end), end)
        assert all(e.collected.date() < end for e in episodes)
        assert any(e.id.endswith("-G001") for e in episodes) == (c.serology < end)
        assert all(m.started < end for m in r.medications if (m.drug, m.started) not in planned)
        assert all(x.onset < end for x in r.conditions)
        assert bool(r.admissions) == (c.admitted < end)
        assert bool(c.stopped) == (c.admitted < end)
        assert any(m.drug == "rituximab" for m in r.medications) == (c.discharged < end)
        assert r.has(ANCA) == (c.review < end)
        assert not c.back or c.letters[0] < end
        assert c.stage is None or c.kidney_review < end
        seen.add((len(r.admissions), r.has(ANCA), bool(c.back), c.stage is not None))
    assert len(seen) >= 3
