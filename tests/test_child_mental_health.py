"""A child's ADHD and a teenager's anxiety and depression (child_conditions.py's
`draw_treatment`, condition_visits.py): the medicine at diagnosis, how long it is taken, and
the GP's visits, against [treatment] in child_conditions.toml."""

from __future__ import annotations

import math
import random
from collections import Counter
from datetime import date, timedelta
from itertools import pairwise

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.adhd_letters import CHANGED_ON_ADVICE, STOPPED_ON_ADVICE
from synthetichealthdata.cohort.child_conditions import (
    Course,
    by_age,
    draw_course,
    draw_treatment,
    prevalence_at,
    sex_factor,
    treated_at,
)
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


def test_treated_at_follows_onset_share_and_stopping() -> None:
    """Diagnosed between 4 and 5, half started, half of those stopped within 5 years."""
    c = {"onset": [[4, 0.0], [5, 0.1]]}
    t = {"share": 0.5, "stops": {"0": [[0, 0.0], [5, 0.5]]}}
    assert treated_at(c, t, "male", 3.9) == 0
    assert treated_at(c, t, "male", 5.0) == pytest.approx(0.1 * 0.5 * (1 - 0.05), rel=0.02)
    assert treated_at(c, t, "male", 10.0) == pytest.approx(0.1 * 0.5 * 0.5, rel=0.01)


WOOD = {  # per child on a stimulant, 2021 (Wood et al., Med J Aust 2023, Box 1 and 2)
    "male": [(0, 7, 0.0073), (7, 13, 0.0726), (13, 19, 0.0572)],
    "female": [(0, 7, 0.00215), (7, 13, 0.0259), (13, 19, 0.0265)],
}


@pytest.mark.parametrize("sex", ["male", "female"])
def test_adhd_medicine_meets_dispensing_by_age(sex: str) -> None:
    """Issue 63: the share on an ADHD medicine at 0-6, 7-12 and 13-18 is dispensing's, within
    the 15% of the other derived curves."""
    c, t = CFG["conditions"]["adhd"], CFG["treatment"]["adhd"]
    for low, high, rate in WOOD[sex]:
        ages = [low + (high - low) * (i + 0.5) / 60 for i in range(60)]
        mean = sum(treated_at(c, t, sex, a) for a in ages) / len(ages)
        assert mean == pytest.approx(rate, rel=0.15), (low, high)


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
        for key, share in t["medicines"]["6"].items():
            assert shares[key] / len(treated) == pytest.approx(share, abs=0.015), key
        # Started at 8: 0.31 stopped within 5 years (Bruno et al.), more after.
        onset = date(2010, 1, 1) + timedelta(days=round(8 * 365.25) + 10)
        within = sum(d.stops is not None and d.stops <= onset + timedelta(days=1827)
                     for d in treated)  # fmt: skip
        assert within / len(treated) == pytest.approx(0.31, abs=0.015)
        assert all(d.stops is None or d.stops > onset for d in treated)
    # Started at 14 most stop (19% persist at 5 years).
    teens = [d for d in _draws("adhd", 14, "VIC") if d.medicine]
    assert sum(d.stops is not None for d in teens) / len(teens) == pytest.approx(0.81, abs=0.015)


def test_no_adhd_medicine_is_started_below_its_age() -> None:
    """Before 6 only dexamfetamine is both subsidised and registered; lisdexamfetamine,
    atomoxetine and modified-release methylphenidate are subsidised from a diagnosis at 6
    (research note, ADHD, "Age limits")."""
    started = {d.medicine for d in _draws("adhd", 4, "NSW") if d.medicine}
    assert started == {"dexamfetamine"}
    assert {d.medicine for d in _draws("adhd", 6, "NSW") if d.medicine} == set(
        CFG["treatment"]["adhd"]["medicines"]["6"]
    )


def test_a_teenagers_mood_medicine_follows_its_table() -> None:
    t = CFG["treatment"]["mood"]
    for condition in ("anxiety", "depression"):
        draws = _draws(condition, 16, "NSW")
        treated = [d for d in draws if d.medicine]
        assert len(treated) / len(draws) == pytest.approx(t["share"], abs=0.015)
        assert all(d.reviewed and d.stops is None for d in draws)
        assert {d.medicine for d in treated} == set(t["medicines"]["0"])


def test_adhd_is_diagnosed_and_treated_at_the_curves_rates(children) -> None:  # type: ignore[no-untyped-def]
    """Boys 10-14: as many diagnosed as the onset curve gives for their ages, and of those as
    many on a medicine as the treated share and the stopping allow (Bruno et al.: at least 19%
    persist), each within four standard deviations of the sample."""
    c, t = CFG["conditions"]["adhd"], CFG["treatment"]["adhd"]
    boys = [
        r for r in children if r.person.sex == "male" and 10 <= r.person.age_on(SPEC.as_of) < 15
    ]
    p = [
        prevalence_at(c, "male", (SPEC.as_of - r.person.born).days / 365.25, sex_factor(c, "male"))
        for r in boys
    ]
    diagnosed = [r for r in boys if any(c.concept == "adhd" for c in r.conditions)]
    assert abs(len(diagnosed) - sum(p)) < 4 * math.sqrt(sum(x * (1 - x) for x in p))
    treated = [r for r in diagnosed
               if any(m.drug_class in ADHD for m in r.taking(SPEC.as_of))]  # fmt: skip
    n = len(diagnosed)
    for share, below in ((t["share"], False), (0.19 * t["share"], True)):
        margin = 4 * math.sqrt(n * share * (1 - share))
        assert (len(treated) > n * share - margin) if below else (len(treated) < n * share + margin)


def test_an_adhd_medicine_starts_at_diagnosis_and_stops_on_its_day(children) -> None:  # type: ignore[no-untyped-def]
    """The first entry starts on the diagnosis day; each later one starts the day the one before
    it was changed on the paediatrician's advice, and the last stops on the treatment's stop
    day (test_condition_visits.py pins the day) on the paediatrician's advice."""
    stopped = 0
    for r in children:
        adhd = next((c for c in r.conditions if c.concept == "adhd"), None)
        meds = sorted((m for m in r.medications if m.drug_class in ADHD), key=lambda m: m.started)
        assert adhd is not None or not meds, r.person.id
        if not meds:
            continue
        assert adhd is not None and meds[0].started == adhd.onset
        assert len({m.drug for m in meds}) == 1, r.person.id
        for a, b in pairwise(meds):
            assert (a.stopped, a.reason_stopped) == (b.started, CHANGED_ON_ADVICE), r.person.id
        last = meds[-1]
        if last.stopped is not None:
            stopped += 1
            assert last.reason_stopped == STOPPED_ON_ADVICE and last.stopped > last.started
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
    assert seen["anxiety"] + seen["depression"] > 0  # their rates: the test below


@pytest.mark.parametrize("condition", ["anxiety", "depression"])
@pytest.mark.parametrize("sex", ["male", "female"])
def test_a_teenagers_mood_condition_follows_its_curve(condition: str, sex: str) -> None:
    """Over many drawn courses, the share diagnosed by 16 and a half is the curve's, within
    four standard deviations."""
    c, birth, n = CFG["conditions"][condition], date(2008, 1, 1), 20_000
    rng, factor = random.Random(7), sex_factor(c, sex)
    courses = [draw_course(rng, condition, birth, c, sex, factor) for _ in range(n)]
    day = birth + timedelta(days=round(16.5 * 365.25))
    share = sum(1 for x in courses if x and x.onset <= day) / n
    p = prevalence_at(c, sex, 16.5, factor)
    assert abs(share - p) < 4 * math.sqrt(p * (1 - p) / n)
