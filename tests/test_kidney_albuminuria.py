"""Kidney disease found by an albumin/creatinine ratio (ACR) that stays raised, in an adult of a
remote community who had post-streptococcal glomerulonephritis as a child (issue 120, step R3).
Ruled 2026-12-24: "Document CKD according to KDIGO", and the pattern of the other conditions guides
the tests without establishing the cause. See docs/superpowers/specs/2026-12-23-apsgn-design.md."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import date

import pytest

from synthetichealthdata.cohort import apsgn_adult, childdata, kidney_albuminuria
from synthetichealthdata.cohort.kidney_diagnosis import Course
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord, Result
from synthetichealthdata.cohort.monitoring import ckd_plan
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context, unsettled
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

CFG = childdata.apsgn()
AURUKUN = CohortSpec(seed=1, patients=300, remote="Aurukun", child_share=0.0)
A2 = parameters()["monitoring"]["albuminuria_a2"]
Drawn = list[tuple[PatientRecord, Baseline]]
Found = list[tuple[PatientRecord, Course]]


def _of(e: Episode, analyte: str) -> Result | None:
    return next((r for p in e.panels for r in p.results if r.analyte == analyte), None)


def _raised(record: PatientRecord, until: date = date.max) -> list[tuple[date, bool]]:
    """(collected, whether raised) of every ACR that counts, oldest first."""
    return [
        (e.collected.date(), r.value >= A2)
        for e in record.episodes
        if (r := _of(e, "uacr")) is not None
        and unsettled(record, e.collected.date()) is None
        and e.collected.date() <= until
        and record.person.age_on(e.collected.date()) >= 18
    ]


def _note(record: PatientRecord) -> Document:
    return next(d for d in record.documents if d.id.endswith("-NOTE-CKD1"))


@pytest.fixture(scope="module")
def everyone() -> Drawn:
    """Adults of Aurukun, every Aboriginal or Torres Strait Islander one with the history."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(CFG["adult"], "share", 1.0)
        return [draw_patient(AURUKUN, i) for i in range(1, 301)]


@pytest.fixture(scope="module")
def found(everyone: Drawn) -> Found:
    """Those whose kidney disease is found by a raised ACR during the history."""
    return [
        (r, b.kidney)
        for r, b in everyone
        if b.kidney is not None and b.kidney.crosses is None and b.kidney.diagnosed
    ]


def test_only_those_with_the_history_and_no_kidney_disease_have_the_course(everyone: Drawn) -> None:
    for r, b in everyone:
        if b.kidney is not None and b.kidney.crosses is None:
            assert r.has(apsgn_adult.CONCEPT)
            assert r.ckd_stage is None


def test_it_takes_two_raised_ratios_three_months_apart(everyone: Drawn, found: Found) -> None:
    assert len(found) > 40
    for r, c in found:
        assert c.diagnosed is not None and c.confirmed is not None
        stated = c.visits[0].tests
        results = dict(_raised(r))
        assert len(stated) >= 2 and all(results[d] for d in stated)
        assert (stated[-1] - stated[0]).days >= 90
        # None between the first and the last that was not raised.
        assert [d for d, _ in _raised(r) if stated[0] <= d <= stated[-1]] == list(stated)
        assert stated[-1] == c.confirmed < c.diagnosed
        ckd = next(x for x in r.conditions if x.concept == "ckd")
        assert ckd.onset == c.diagnosed
    # And one raised ratio is never kidney disease.
    for r, b in everyone:
        if b.kidney is not None and b.kidney.crosses is None and not b.kidney.diagnosed:
            assert not r.has("ckd")


def test_a_first_raised_ratio_is_repeated_at_three_months_or_left(found: Found) -> None:
    answers: Counter[str] = Counter()
    for r, c in found:
        on = {e.collected.date(): e for e in r.episodes}
        for first, answer in c.responses:
            answers[answer] += 1
            repeats = [
                d
                for d, e in on.items()
                if kidney_albuminuria.REPEAT in e.reasons and 0 < (d - first).days <= 115
            ]
            assert len(repeats) == (answer == "repeat")
            for d in repeats:
                assert (d - first).days >= 90
                assert _of(on[d], "uacr") is not None and _of(on[d], "egfr") is not None
    assert answers["repeat"] and answers["none"]


def test_it_is_staged_by_cause_function_and_albuminuria(found: Found) -> None:
    seen = Counter((c.stage, c.category) for _, c in found)
    assert {s for s, _ in seen} >= {"G1", "G2"}
    assert {a for _, a in seen} == {"A2", "A3"}
    for r, c in found:
        on = next(e for e in r.episodes if e.collected.date() == c.confirmed)
        ratio = _of(on, "uacr")
        assert ratio is not None and c.diagnosed is not None
        egfr, _ = Context(r, c.diagnosed).results()["egfr"]
        if egfr.value >= 60:
            assert c.stage == ("G1" if egfr.value >= 90 else "G2")
        note = _note(r)
        assert f"CKD {c.stage} {c.category} by KDIGO, cause not established" in note.text
        assert f"{ratio.value:.1f}" in note.text


def test_the_pattern_is_named_and_the_tests_are_asked_for(found: Found) -> None:
    names = {
        "type_2_diabetes": "type 2 diabetes",
        "hypertension": "hypertension",
        "heart_failure": "heart failure",
        apsgn_adult.CONCEPT: "post-streptococcal glomerulonephritis in childhood",
    }
    for r, c in found:
        assert c.diagnosed is not None and c.urine is not None and c.ultrasound is not None
        note = _note(r)
        line = next(x for x in note.text.splitlines() if "cause not established" in x)
        for concept, name in names.items():
            held = any(x.concept == concept and x.active_on(c.diagnosed) for x in r.conditions)
            assert (name in line) == held, (r.person.id, name)
        assert "Kidney ultrasound" in note.text
        assert "urine M/C/S (?red cells ?casts)" in note.text
        # What the note asks for is done, unless the history ends first.
        reports = [d for d in r.documents if d.title == "Urine microscopy and culture"]
        if (AURUKUN.as_of - c.urine).days > 10 and r.person.death_date is None:
            assert any(d.facts["collected"] == c.urine.isoformat() for d in reports)


def test_an_ace_inhibitor_started_in_a_woman_who_may_conceive_is_discussed(found: Found) -> None:
    started = {True: 0, False: 0}
    for r, c in found:
        begun = [m for m in c.started if m.drug_class == "acei_arb"]
        assert c.diagnosed is not None
        may = r.person.sex == "female" and r.person.age_on(c.diagnosed) < 50
        assert ("contraception" in _note(r).text) == bool(begun and may)
        started[may] += len(begun)
    assert all(started.values())


def test_the_record_shows_the_stage_afterwards(found: Found) -> None:
    lines = 0
    for r, c in found:
        assert c.diagnosed is not None
        after = Context(r, AURUKUN.as_of)
        stage = after.ckd_stage() or after.kdigo_stage()
        assert stage is not None
        problem = next(p for p in after.problems() if p.startswith("Chronic kidney disease"))
        assert f"stage {stage} " in problem
        review = next((d for d in r.documents if d.id.endswith("-NOTE-1")), None)
        if review is not None and review.written.date() > c.diagnosed and stage[:2] in ("G1", "G2"):
            lines += "CKD G1 A" in review.text or "CKD G2 A" in review.text
            assert "no CKD recorded" not in review.text
    assert lines


def test_the_action_plan_of_stages_1_and_2() -> None:
    # Kidney Health Australia's handbook, 5th edition, p26 and p28.
    assert ckd_plan("G1", "A2") == ckd_plan("G2", "A2") == "yellow"
    assert ckd_plan("G1", "A3") == ckd_plan("G2", "A3") == "red"


def test_a_step_changes_no_earlier_result(found: Found) -> None:
    record, course = found[0]
    first = course.responses[0][0]
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(CFG["adult"], "share", 1.0)
        # The same patient, whose GP never repeats the ratio.
        patch.setitem(course.cfg, "by_the_handbook", 0.0)
        patch.setitem(course.cfg, "one_repeat", 0.0)
        index = int(record.person.id.removeprefix("SHD"))
        other, _ = draw_patient(AURUKUN, index)
    before = [replace(e, reasons=()) for e in record.episodes if e.collected.date() <= first]
    assert before == [replace(e, reasons=()) for e in other.episodes if e.collected.date() <= first]


def _urine(record: PatientRecord, course: Course) -> Document | None:
    assert course.urine is not None
    collected = course.urine.isoformat()
    return next(
        (
            d
            for d in record.documents
            if d.title == "Urine microscopy and culture" and d.facts["collected"] == collected
        ),
        None,
    )


def _letter(record: PatientRecord) -> Document | None:
    found = [d for d in record.documents if d.specialty == "Nephrology"]
    assert len(found) <= 1
    return found[0] if found else None


def test_red_cells_have_the_shares_of_the_study() -> None:
    # Hoy 2012, Table 3: blood on the dipstick of 12 of 92 men and 16 of 85 women with the history.
    rng = random.Random(3)
    for sex, share in (("male", 12 / 92), ("female", 16 / 85)):
        drawn = [apsgn_adult.red_cells(rng, sex, CFG["adult"]) for _ in range(20_000)]
        seen = [n for n in drawn if n is not None]
        assert len(seen) / len(drawn) == pytest.approx(share, abs=0.01)
        assert min(seen) > 10 and all(n % 10 == 0 for n in seen)


def test_the_urine_report_states_the_red_cells(found: Found) -> None:
    seen = Counter[bool]()
    for r, c in found:
        report = _urine(r, c)
        if report is None:
            continue
        findings = report.facts["findings"]
        seen[bool(findings)] += 1
        assert ("Erythrocytes <10 x10^6/L" in report.text) == (not findings)
        assert "Culture: No growth." in report.text and "Casts: none seen." in report.text
        for f in findings:
            assert f["key"] == "red_cells" and f["actionable"]
            assert f["term"] in report.text.lower()
    assert seen[True] and seen[False] > seen[True]


def test_the_gp_refers_by_the_criteria_of_kdigo(found: Found) -> None:
    # KDIGO 2024, Figure 48: the cause uncertain, an ACR that stays above 70 mg/mmol, or one that
    # stays at 30 or more with red cells in the urine.
    why = Counter[str]()
    for r, c in found:
        assert c.diagnosed is not None and c.ultrasound is not None
        on = {e.collected.date(): e for e in r.episodes}
        stated = [x.value for d in c.visits[0].tests if (x := _of(on[d], "uacr")) is not None]
        held = {x.concept for x in r.conditions if x.active_on(c.diagnosed)}
        high = min(stated) > 70
        uncertain = not held & {"type_2_diabetes", "hypertension", "heart_failure"}
        plan, letter, urine = _note(r).text, _letter(r), _urine(r, c)
        assert ("Refer to nephrology: " in plan) == (high or uncertain)
        assert ("uACR stays above 70 mg/mmol" in plan) == high
        assert ("cause uncertain" in plan) == uncertain
        waits = min(stated) >= 30 and not (high or uncertain)
        assert ("Refer to nephrology if the urine shows red cells." in plan) == waits
        red = urine is not None and bool(urine.facts["findings"])
        if not (high or uncertain or (waits and red)):
            assert letter is None, r.person.id
            why["not referred"] += 1
            continue
        why["high" if high else "uncertain" if uncertain else "red cells"] += 1
        if (AURUKUN.as_of - c.diagnosed).days > 130 and r.person.death_date is None:
            assert letter is not None, r.person.id
        if letter is None:
            continue
        # After the urine and the scan the GP asked for, and it says what they showed.
        assert urine is not None and letter.written > urine.written
        assert letter.written.date() > c.ultrasound[0]
        assert ("showed red cells" in letter.facts["impression"]) == red
        assert ("normal size" in letter.facts["impression"]) == c.ultrasound[1]
        assert "rogressive" not in letter.text
        assert "post-streptococcal glomerulonephritis in childhood" in letter.facts["impression"]
    assert why["not referred"] and why["high"] and why["uncertain"], why


def test_the_nephrologist_suggests_an_sglt2_inhibitor_only_where_the_pbs_has_it(
    found: Found,
) -> None:
    # The criteria of the PBS at an eGFR of 45 to 90 (item 13106T): an ACR of 22.6 mg/mmol or more,
    # and an ACE inhibitor or ARB taken for four weeks.
    suggested = 0
    for r, _ in found:
        letter = _letter(r)
        if letter is None:
            continue
        results = Context(r, letter.written.date()).results()
        egfr, uacr = results["egfr"][0].value, results["uacr"][0].value
        taken = [m for m in r.taking(letter.written.date()) if m.drug_class == "acei_arb"]
        advice = " ".join(letter.facts["recommendations"])
        assert ("Consider an ACE inhibitor or ARB" in advice) == (not taken)
        if "Suggest an SGLT2 inhibitor" in advice:
            suggested += 1
            assert 20 <= egfr <= 90 and uacr >= 22.6
            assert (letter.written.date() - taken[0].started).days >= 28
    assert suggested
