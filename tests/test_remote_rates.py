"""Disease in a remote community (step R2): whose rates they are, and that the draw gives them."""

from __future__ import annotations

import random
from collections import Counter
from datetime import timedelta

import pytest

from synthetichealthdata.cohort import adult_onset, people, remote
from synthetichealthdata.cohort.export import parameter_provenance
from synthetichealthdata.cohort.medicines import _medicines
from synthetichealthdata.cohort.prevalence import draw_conditions, marginal, prevalence
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, _band, parameters, remote_parameters

RATES = remote_parameters()["rates"]
TENNANT = CohortSpec(seed=1, patients=3000, remote="Tennant Creek", child_share=0.0)


def _own() -> dict[str, object]:
    """The rates of an Aboriginal or Torres Strait Islander patient in Aurukun."""
    spec = CohortSpec(seed=1, remote="Aurukun")
    return next(r for i in range(50) if (r := remote.rates(spec, i)) is not None)


def test_diabetes_has_the_rates_the_clinics_of_the_territory_print() -> None:
    # Hare 2022, Figure 3, per cent from the ages 10 to 19 up to 70 and over.
    table = RATES["prevalence"]["type_2_diabetes"]
    assert table["ages"] == [18, 20, 30, 40, 50, 60, 70]
    men = [0.79, 3.37, 15.6, 33.4, 49.9, 62.0, 40.4]
    women = [2.05, 7.20, 24.7, 44.9, 60.8, 68.0, 50.9]
    assert table["male"] == pytest.approx([p / 100 for p in men])
    assert table["female"] == pytest.approx([p / 100 for p in women])


def test_new_diabetes_is_the_printed_rate_over_the_people_without_it() -> None:
    # Figure 4 counts everyone; the prevalences are both sexes of remote residents.
    everyone = [3.0, 7.5, 15.1, 15.6, 16.4, 13.0, 6.7]
    has = [0.014, 0.053, 0.202, 0.393, 0.555, 0.652, 0.464]
    onset = RATES["onset"]["type_2_diabetes"]
    assert onset["ages"] == RATES["prevalence"]["type_2_diabetes"]["ages"]
    for sex in ("male", "female"):
        assert onset[sex] == pytest.approx(
            [n / (1 - p) for n, p in zip(everyone, has, strict=True)], abs=0.06
        )


def test_dialysis_is_half_of_stage_5_and_falls_with_age_as_nationally() -> None:
    cfg = parameters()["conditions"]["haemodialysis"]
    own = RATES["conditions"]["haemodialysis"]["share_of_g5"]
    # Residents aged 18 to 44, 45 to 54, 55 to 64, 65 to 74 and 75 and over, by the share with
    # kidney disease: who is at stage 5, as the stages do not depend on age.
    sick = [60_948 * 0.02 + 17_144 * 0.13, 12_327 * 0.13, 5_857 * 0.24, 2_088 * 0.24]
    national = cfg["share_of_g5"]
    mean = sum(n * s for n, s in zip(sick, national, strict=True)) / sum(sick)
    assert own == pytest.approx([s * 0.5 / mean for s in national], abs=0.006)


def test_a_place_that_is_not_very_remote_has_more_back_pain() -> None:
    kinds = Counter(c["remoteness"] for c in remote_parameters()["community"].values())
    assert kinds == {"Very Remote": 25, "Remote": 5, "Inner Regional": 1}
    national = marginal("chronic_back_pain", "female", _band(50))
    for place, factor in (("Aurukun", 0.55), ("Hope Vale", 0.9), ("Cherbourg", 0.9)):
        spec = CohortSpec(seed=1, remote=place)
        own = next(r for i in range(50) if (r := remote.rates(spec, i)) is not None)
        assert prevalence("chronic_back_pain", "female", 50, own) == factor * national
    # Everything without a figure of its own stays at the national rate (ruled 2026-12-19).
    assert prevalence("asthma", "female", 50, own) == marginal("asthma", "female", _band(50))


def test_the_draw_gives_the_rates_and_the_stages() -> None:
    own, rng = _own(), random.Random(3)
    concepts = ("type_2_diabetes", "hypertension", "ckd", "chronic_back_pain")
    stages: Counter[str] = Counter()
    dialysis = 0
    for age in (25, 42, 55, 68, 80):
        n = 12_000
        drawn = [draw_conditions(rng, age, "female", own) for _ in range(n)]
        for concept in concepts:
            found = sum(has[concept] for has, _ in drawn) / n
            target = prevalence(concept, "female", age, own)
            assert found == pytest.approx(target, abs=max(0.015, 0.06 * target)), (concept, age)
        stages.update(stage for _, stage in drawn if stage)
        dialysis += sum(has.get("haemodialysis", False) for has, _ in drawn)
    total = stages.total()
    expected = {"G3a": 0.49, "G3b": 0.23, "G4": 0.14, "G5": 0.14}
    assert {s: k / total for s, k in stages.items()} == pytest.approx(expected, abs=0.02)
    assert 0.3 < dialysis / stages["G5"] < 0.55


def test_only_the_aboriginal_and_torres_strait_islander_patients_have_them() -> None:
    own, status = {}, {}
    for i in range(1, 1200):
        related = people._relative(TENNANT, i)
        own[i] = remote.rates(TENNANT, i - 1 if related else i) is not None
        status[i] = draw_patient(TENNANT, i)[0].person.indigenous_status
    assert {own[i] for i, s in status.items() if s in "123"} == {True}
    assert {own[i] for i, s in status.items() if s == "4"} == {False}
    # Someone who did not state a status has the rates of the one they have: 60% there.
    unstated = [own[i] for i, s in status.items() if s == "9"]
    assert 0.5 < sum(unstated) / len(unstated) < 0.7


def test_an_ordinary_patient_has_the_national_rates() -> None:
    assert remote.rates(CohortSpec(), 1) is None
    a, b = random.Random(1), random.Random(1)
    assert draw_conditions(a, 60, "male") == draw_conditions(b, 60, "male", None)
    assert prevalence("ckd", "male", 60) == marginal("ckd", "male", _band(60))


def test_more_diabetes_is_found_during_the_history_than_nationally() -> None:
    own = _own()
    national = parameters()["onset"]["type_2_diabetes"]
    cfg = national | RATES["onset"]["type_2_diabetes"]
    for age in (25, 45, 65):
        here = prevalence("type_2_diabetes", "male", age, own)
        there = prevalence("type_2_diabetes", "male", age)
        # Of all people of that age, those newly diagnosed in a year.
        new = here * adult_onset.chance(age, "male", 1.0, here, cfg)
        assert new == pytest.approx(cfg["male"][_index(cfg, age)] / 1000 * (1 - here))
        assert new > 2 * there * adult_onset.chance(age, "male", 1.0, there, national)


def _index(cfg: dict[str, list[float]], age: int) -> int:
    return sum(age >= low for low in cfg["ages"]) - 1


def test_fewer_take_an_opioid_for_back_pain() -> None:
    spec = CohortSpec()
    start = spec.as_of - timedelta(days=730)
    has = {"chronic_back_pain": True}
    onsets = {"chronic_back_pain": start - timedelta(days=900)}

    def share(treatment: dict[str, dict[str, float]] | None) -> float:
        rng, n = random.Random(8), 6000
        taken = (
            _medicines(rng, has, onsets, spec.as_of, start, 90.0, treatment=treatment)
            for _ in range(n)
        )
        return sum(any(m.drug_class == "opioid" for m in t) for t in taken) / n

    assert share(None) == pytest.approx(0.11, abs=0.012)
    assert share(RATES["treatment"]) == pytest.approx(0.07, abs=0.012)


def test_the_manifest_says_where_the_rates_come_from() -> None:
    ordinary, here = parameter_provenance(), parameter_provenance("Aurukun")
    changed = {c for c in ordinary if ordinary[c] != here[c]}
    assert changed == {"type_2_diabetes", "hypertension", "ckd", "chronic_back_pain", "smoking"}
    assert "10.1136/bmjopen-2021-059716" in here["type_2_diabetes"]
