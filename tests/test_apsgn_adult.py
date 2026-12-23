"""The adult of a remote community who had post-streptococcal glomerulonephritis as a child
(issue 120, step R3): one in twenty, with a line of the problem list, a yearly urine
albumin/creatinine ratio (ACR) and more often a raised one. The rulings are in
docs/superpowers/specs/2026-12-23-apsgn-design.md."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date
from itertools import pairwise

import pytest

from synthetichealthdata.cohort import apsgn_adult, childdata
from synthetichealthdata.cohort.model import ConditionEntry, PatientRecord, Result
from synthetichealthdata.cohort.note_plans import result_plans
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec

CFG = childdata.apsgn()
AURUKUN = CohortSpec(seed=1, patients=300, remote="Aurukun", child_share=0.0)
DRAWS = 20_000


def _history(record: PatientRecord) -> ConditionEntry | None:
    return next((c for c in record.conditions if c.concept == apsgn_adult.CONCEPT), None)


def _uacrs(record: PatientRecord) -> list[tuple[date, Result]]:
    return [
        (e.collected.date(), r)
        for e in record.episodes
        for p in e.panels
        for r in p.results
        if r.analyte == "uacr"
    ]


@pytest.fixture(scope="module")
def everyone() -> list[tuple[PatientRecord, Baseline]]:
    """Adults of Aurukun, every Aboriginal or Torres Strait Islander one with the history."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(CFG["adult"], "share", 1.0)
        return [draw_patient(AURUKUN, i) for i in range(1, 301)]


def test_one_in_twenty_had_it_at_the_ages_of_the_cases() -> None:
    record, baseline = draw_patient(CohortSpec(seed=1, child_share=0.0), 1)
    born = record.person.true_birth_date or record.person.birth_date
    rng, ages = random.Random(1), []
    for _ in range(DRAWS):
        found = _history(apsgn_adult.with_history(rng, record, baseline, CFG)[0])
        if found is not None:
            ages.append((found.onset - born).days / 365.25)
    assert len(ages) / DRAWS == pytest.approx(0.05, abs=0.006)
    assert min(ages) >= 0.99 and max(ages) < 15
    for low, high, share in CFG["rate"]["ages"]:
        drawn = sum(low <= a < high for a in ages) / len(ages)
        assert drawn == pytest.approx(share, abs=0.06)


def test_the_usual_ratio_has_the_shares_of_the_study() -> None:
    # White 2001, Box 3: 13% at 34 mg/mmol or more, 32% at 3.4 or more.
    rng = random.Random(2)
    drawn = [apsgn_adult.usual_uacr(rng, CFG["adult"]["uacr"]) for _ in range(DRAWS)]
    assert sum(u >= 34 for u in drawn) / DRAWS == pytest.approx(0.13, abs=0.01)
    assert sum(u >= 3.4 for u in drawn) / DRAWS == pytest.approx(0.32, abs=0.013)
    assert max(drawn) <= 250


def test_the_history_never_lowers_a_ratio(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(CFG["adult"], "share", 1.0)
    record, baseline = draw_patient(CohortSpec(seed=1, child_share=0.0), 1)
    assert baseline.chemistry is not None
    high = replace(baseline, chemistry=replace(baseline.chemistry, uacr=400.0))
    for seed in range(50):
        _, usual = apsgn_adult.with_history(random.Random(seed), record, high, CFG)
        assert usual == high


def test_only_aboriginal_and_torres_strait_islander_adults_have_it(
    everyone: list[tuple[PatientRecord, Baseline]],
) -> None:
    had = {r.person.indigenous_status: set[bool]() for r, _ in everyone}
    for r, _ in everyone:
        had[r.person.indigenous_status].add(_history(r) is not None)
    assert had["4"] == {False}
    assert all(had[s] == {True} for s in had if s in "123")


def test_an_ordinary_cohort_has_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(CFG["adult"], "share", 1.0)
    spec = CohortSpec(seed=1, child_share=0.0)
    assert not any(_history(draw_patient(spec, i)[0]) for i in range(1, 60))


def test_the_ratio_is_measured_every_year_and_is_often_raised(
    everyone: list[tuple[PatientRecord, Baseline]],
) -> None:
    with_it = [r for r, _ in everyone if _history(r) and not r.person.death_date]
    for r in with_it:
        days = [d for d, _ in _uacrs(r)]
        assert days, r.person.id
        # As the yearly blood count: not again within 335 days of the last, and the collection
        # after one that came too soon is up to 438 days later, and a weekend.
        assert all((b - a).days <= 334 + 438 + 3 for a, b in pairwise(days))
    alone = [r for r in with_it if not (r.has("type_2_diabetes") or r.has("ckd"))]
    raised = sum(_uacrs(r)[0][1].value >= 3.4 for r in alone) / len(alone)
    assert len(alone) > 60
    assert raised == pytest.approx(0.32, abs=2.5 * (0.32 * 0.68 / len(alone)) ** 0.5)


def test_the_problem_list_says_when_and_is_no_care_plan(
    everyone: list[tuple[PatientRecord, Baseline]],
) -> None:
    plain = 0
    for r, _ in everyone:
        found = _history(r)
        note = next((d for d in r.documents if d.id.endswith("-NOTE-1")), None)
        if found is None or note is None:
            continue
        line = f"Post-streptococcal glomerulonephritis in childhood ({found.onset.year})"
        assert line in Context(r, note.written.date()).problems()
        assert line in note.text
        if note.facts["problems"] == [line]:
            # Past history alone is not a chronic condition to plan for.
            plain += 1
            assert note.title == "Results review"
            assert "MBS item" not in note.text
    assert plain


def test_the_note_repeats_a_raised_ratio() -> None:
    record, _ = draw_patient(CohortSpec(seed=1, child_share=0.0), 1)
    day = record.episodes[-1].collected.date()
    past = ConditionEntry(apsgn_adult.CONCEPT, CFG["adult"]["label"], None, date(1990, 5, 1))
    ckd = ConditionEntry("ckd", "Chronic kidney disease", None, date(2015, 5, 1))

    def plans(value: float, *conditions: ConditionEntry) -> list[str]:
        found = Result("uacr", value, "mg/mmol", None, 3.5, "H")
        return [
            p
            for p in result_plans(replace(record, conditions=conditions), day, {"uacr": found})
            if "uACR" in p
        ]

    assert len(plans(3.0, past)) == 1
    assert "within 3 months" in plans(45.0, past)[0]
    assert plans(2.9, past) == []
    assert plans(45.0, past, ckd) == []  # the line of the kidney disease has it
    assert plans(45.0) == []
