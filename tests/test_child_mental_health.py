"""A child's ADHD and a teenager's anxiety and depression (child_conditions.py's
`draw_treatment`, condition_visits.py): the medicine at diagnosis, how long it is taken, and
the GP's visits, against [treatment] in child_conditions.toml."""

from __future__ import annotations

import random
from collections import Counter
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.child_conditions import Course, by_age, draw_treatment
from synthetichealthdata.cohort.condition_visits import NO_LONGER_TAKEN
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec

CFG = childdata.conditions()
SPEC = CohortSpec(seed=12, patients=1500, child_share=1.0)
ADHD = {"psychostimulant", "adhd_non_stimulant"}


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    return draw_cohort(SPEC)


def _draws(condition: str, years: int, state: str, n: int = 20_000) -> list:  # type: ignore[type-arg]
    rng, birth = random.Random(5), date(2010, 1, 1)
    onset = birth + timedelta(days=round(years * 365.25) + 10)
    return [
        draw_treatment(rng, Course(condition, onset, None), birth, state, CFG) for _ in range(n)
    ]


def test_by_age_takes_the_band_a_child_is_in() -> None:
    table = {"0": "young", "6": "middle", "13": "teen"}
    assert [by_age(table, y) for y in (0, 5.9, 6, 12.99, 13, 17)] == [
        "young", "young", "middle", "middle", "teen", "teen"
    ]  # fmt: skip


def test_a_condition_without_treatment_takes_no_draw() -> None:
    rng = random.Random(1)
    before = rng.getstate()
    course = Course("asthma", date(2020, 1, 1), None)
    assert draw_treatment(rng, course, date(2015, 1, 1), "NSW", CFG) is None
    assert rng.getstate() == before


def test_adhd_treatment_follows_its_table() -> None:
    t = CFG["treatment"]["adhd"]
    for state, gp in (("NSW", 0.5), ("QLD", 0.8)):
        draws = _draws("adhd", 8, state)
        treated = [d for d in draws if d.medicine]
        assert len(treated) / len(draws) == pytest.approx(t["share"], abs=0.015)
        # The GP reviews a treated child only while writing the scripts; an untreated one never.
        assert not any(d.reviewed for d in draws if not d.medicine)
        assert sum(d.reviewed for d in treated) / len(treated) == pytest.approx(gp, abs=0.02)
        shares = Counter(d.medicine for d in treated)
        for key, share in t["medicines"]["0"].items():
            assert shares[key] / len(treated) == pytest.approx(share, abs=0.015), key
        # Started at 8: 0.31 stopped within 5 years, none later (Bruno et al.).
        onset = date(2010, 1, 1) + timedelta(days=round(8 * 365.25) + 10)
        within = sum(d.stops is not None and d.stops <= onset + timedelta(days=1827)
                     for d in treated)  # fmt: skip
        assert within / len(treated) == pytest.approx(0.31, abs=0.015)
        assert all(d.stops is None or d.stops > onset for d in treated)
    # Started at 14 most stop (19% persist at 5 years).
    teens = [d for d in _draws("adhd", 14, "VIC") if d.medicine]
    assert sum(d.stops is not None for d in teens) / len(teens) == pytest.approx(0.81, abs=0.015)


def test_a_teenagers_mood_medicine_follows_its_table() -> None:
    t = CFG["treatment"]["mood"]
    for condition in ("anxiety", "depression"):
        draws = _draws(condition, 16, "NSW")
        treated = [d for d in draws if d.medicine]
        assert len(treated) / len(draws) == pytest.approx(t["share"], abs=0.015)
        assert all(d.reviewed and d.stops is None for d in draws)
        assert {d.medicine for d in treated} == set(t["medicines"]["0"])


def test_adhd_is_diagnosed_and_treated_at_about_the_cited_rates(children) -> None:  # type: ignore[no-untyped-def]
    """Boys 10-14: 10% diagnosed, 7.5% on a medicine (PBS dispensing, Wood et al.); wide
    bounds for a sample of this size."""
    boys = [
        r for r in children if r.person.sex == "male" and 10 <= r.person.age_on(SPEC.as_of) < 15
    ]
    diagnosed = [r for r in boys if any(c.concept == "adhd" for c in r.conditions)]
    treated = [r for r in diagnosed
               if any(m.drug_class in ADHD for m in r.taking(SPEC.as_of))]  # fmt: skip
    assert 0.05 < len(diagnosed) / len(boys) < 0.16
    assert 0.03 < len(treated) / len(boys) < 0.13


def test_an_adhd_medicine_starts_at_diagnosis_and_stops_without_a_visit(children) -> None:  # type: ignore[no-untyped-def]
    stopped = 0
    for r in children:
        adhd = next((c for c in r.conditions if c.concept == "adhd"), None)
        meds = [m for m in r.medications if m.drug_class in ADHD]
        assert len(meds) <= 1 and (adhd is not None or not meds), r.person.id
        for m in meds:
            assert adhd is not None and m.started == adhd.onset
            if m.stopped is not None:
                stopped += 1
                assert m.reason_stopped == NO_LONGER_TAKEN and m.stopped > m.started
    assert stopped > 5


def test_adhd_is_reviewed_only_while_the_gp_writes_its_scripts(children) -> None:  # type: ignore[no-untyped-def]
    reviews = 0
    for r in children:
        for d in r.documents:
            if d.facts.get("condition") == "adhd" and d.facts["visit"] == "review":
                reviews += 1
                taken = [m for m in r.taking(d.written.date()) if m.drug_class in ADHD]
                assert len(taken) == 1, r.person.id
                assert d.facts["plan_medicines"] == [f"Continue {taken[0].line}."]
    assert reviews > 20


def test_anxiety_and_depression_are_diagnosed_from_15_with_one_medicine(children) -> None:  # type: ignore[no-untyped-def]
    seen = Counter()  # type: ignore[var-annotated]
    for r in children:
        for c in r.conditions:
            if c.concept in ("anxiety", "depression"):
                seen[c.concept] += 1
                assert r.person.age_on(c.onset) >= 15
        for day in {m.started for m in r.medications}:
            antidepressants = [m for m in r.taking(day) if m.drug_class == "antidepressant"]
            assert len(antidepressants) <= 1, r.person.id
            assert all("ssri_snri" in m.concepts for m in antidepressants)
    assert seen["anxiety"] >= 3 and seen["depression"] >= 3
