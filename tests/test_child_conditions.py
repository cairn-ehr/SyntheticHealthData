"""A child's long-term conditions (cohort/child_conditions.py): the curves meet the figures the
research cites, and the draws follow the curves."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.child_conditions import (
    Course,
    adrenaline_device,
    asthma_medicines,
    at,
    draw_course,
    draw_courses,
    draw_treatment,
    eczema_factor,
    influenza_risks,
    inverse,
    onset_curve,
    prevalence_at,
    sex_factor,
)

CFG = childdata.conditions()


def test_a_curve_is_linear_between_its_points_and_flat_beyond() -> None:
    curve = [[1.0, 0.0], [3.0, 0.2], [6.0, 0.2], [10.0, 0.4]]
    assert at(curve, 0.5) == 0 and at(curve, 2) == pytest.approx(0.1) and at(curve, 20) == 0.4
    assert inverse(curve, 0.1) == pytest.approx(2) and inverse(curve, 0.3) == pytest.approx(8)
    assert inverse(curve, 0.2) == pytest.approx(3) and inverse(curve, 0.5) is None
    assert at([], 5) == 0 and inverse([], 0.1) is None


def _mean(c: dict, sex: str, low: float, high: float) -> float:  # type: ignore[type-arg]
    if low == high:
        return prevalence_at(c, sex, low)
    return sum(prevalence_at(c, sex, low + (high - low) * (i + 0.5) / 10) for i in range(10)) / 10


@pytest.mark.parametrize("key", list(CFG["conditions"]))
def test_the_curves_meet_the_cited_prevalence(key: str) -> None:
    """Each condition's onset and remission give the share with it current that the research
    cites, within 15% (boys' asthma, whose fall at 15-17 the remission cannot fully give, is
    the furthest: child_conditions.toml says so)."""
    c = CFG["conditions"][key]
    for sex in ("male", "female"):
        targets = c["prevalence"][sex] if isinstance(c["prevalence"], dict) else c["prevalence"]
        for low, high, share in targets:
            assert _mean(c, sex, low, high) == pytest.approx(share, rel=0.15), (sex, low, high)


def test_the_factors_keep_the_mean() -> None:
    c = CFG["conditions"]["peanut_allergy"]
    assert (sex_factor(c, "male") + sex_factor(c, "female")) / 2 == pytest.approx(1)
    assert sex_factor(c, "male") / sex_factor(c, "female") == pytest.approx(c["boys"])
    eczema = CFG["conditions"]["eczema"]
    q = at(onset_curve(eczema, "male"), 2.0)
    with_, without = eczema_factor(c, True, eczema), eczema_factor(c, False, eczema)
    assert q * with_ + (1 - q) * without == pytest.approx(1)
    assert with_ / without == pytest.approx(c["with_infant_eczema"])


def test_a_drawn_course_follows_its_curves() -> None:
    """Over many children, the share with egg allergy at 1 year and at 6 is the curve's."""
    c, birth = CFG["conditions"]["egg_allergy"], date(2015, 1, 1)
    rng, n = random.Random(3), 40_000
    courses = [draw_course(rng, "egg_allergy", birth, c, "male", 1.0) for _ in range(n)]

    def current(day: date) -> float:
        return sum(
            1 for x in courses
            if x and x.onset <= day and (x.resolved is None or day < x.resolved)
        ) / n  # fmt: skip

    assert current(date(2016, 1, 1)) == pytest.approx(prevalence_at(c, "male", 1), rel=0.1)
    assert current(date(2021, 1, 1)) == pytest.approx(prevalence_at(c, "male", 6), rel=0.25)


def test_food_allergy_follows_infant_eczema() -> None:
    rng = random.Random(5)
    with_eczema = without = allergic_with = allergic_without = 0
    for _ in range(20_000):
        courses = draw_courses(rng, date(2012, 6, 1), "male", date(2025, 6, 1), CFG)
        names = {c.condition for c in courses}
        eczema = next((c for c in courses if c.condition == "eczema"), None)
        infant = eczema is not None and (eczema.onset - date(2012, 6, 1)).days < 730
        allergic = any(n.endswith("_allergy") for n in names)
        with_eczema += infant
        without += not infant
        allergic_with += infant and allergic
        allergic_without += allergic and not infant
    assert allergic_with / with_eczema > 5 * allergic_without / without


def test_a_course_ends_unresolved_where_its_resolution_is_not_yet_known() -> None:
    rng = random.Random(9)
    for _ in range(2_000):
        for c in draw_courses(rng, date(2020, 1, 1), "female", date(2023, 1, 1), CFG):
            assert c.onset < date(2023, 1, 1)
            assert c.resolved is None or c.onset < c.resolved < date(2023, 1, 1)


def test_asthma_medicines_follow_the_handbook_by_age() -> None:
    rng = random.Random(1)
    for years in range(1, 18):
        for _ in range(200):
            keys = asthma_medicines(rng, years, CFG)
            for k in keys:
                assert years >= CFG["medicines"][k].get("from_years", 0)
            # A child under 12 always has a reliever; montelukast's strength is its age's.
            if years < 12:
                assert "salbutamol" in keys
            assert "montelukast_4" not in keys or years < 6
            assert "montelukast_5" not in keys or 6 <= years < 12
            assert "fluticasone_50" not in keys or years < 6


def test_the_adrenaline_device_follows_weight() -> None:
    assert adrenaline_device(19.9, CFG) == "adrenaline_150"
    assert adrenaline_device(20.0, CFG) == "adrenaline_300"


def test_a_child_diagnosed_with_asthma_before_1_takes_the_youngest_regimen() -> None:
    """A diagnosis at 1.0 years falls a day before the first birthday across a 29 February."""
    assert set(asthma_medicines(random.Random(0), 0, CFG)) <= {
        k for r in CFG["asthma"]["regimens"]["1-5"].values() for k in r["medicines"]
    }


def test_a_childs_past_does_not_change_with_the_end() -> None:
    """What was diagnosed before an earlier end is what a later end gives before it: infant
    eczema diagnosed after the end still counts towards a food allergy before it."""
    birth, near, far = date(2024, 2, 1), date(2024, 11, 1), date(2030, 1, 1)
    for seed in range(4_000):
        early = draw_courses(random.Random(seed), birth, "male", near, CFG)
        later = [
            replace(c, resolved=c.resolved if c.resolved and c.resolved < near else None)
            for c in draw_courses(random.Random(seed), birth, "male", far, CFG)
            if c.onset < near
        ]
        assert early == later, seed


def test_the_condition_parameters_are_whole() -> None:
    """A misspelt optional key would silently mean "off": no devices, no reviews, no eczema link."""
    conditions = CFG["conditions"]
    allowed = {
        "label", "icd11_entity", "onset", "remission", "boys", "with_infant_eczema",
        "born_from", "allergen", "reactions", "anaphylaxis", "adrenaline", "prevalence",
        "treatment", "severe", "influenza_uptake",
    }  # fmt: skip
    for key, c in conditions.items():
        assert set(c) <= allowed, (key, set(c) - allowed)
        if "allergen" in c:
            assert {"reactions", "anaphylaxis", "adrenaline", "with_infant_eczema"} <= set(c), key
            assert sum(c["reactions"].values()) == pytest.approx(1.0), key
            assert 0 <= c["anaphylaxis"] <= 1 and 0 <= c["adrenaline"] <= 1, key
    # A food allergy reads the eczema drawn before it.
    order = list(conditions)
    assert all(order.index("eczema") < order.index(k)
               for k, c in conditions.items() if "with_infant_eczema" in c)  # fmt: skip
    medicines = set(CFG["medicines"])
    for band in CFG["asthma"]["regimens"].values():
        # The shares are among the children of one severity: each severity's sum to 1.
        for severe in (False, True):
            shares = [r["share"] for r in band.values() if r.get("severe", False) == severe]
            assert sum(shares) == pytest.approx(1.0)
        assert all(set(r) <= {"share", "medicines", "severe"} for r in band.values())
        assert all(set(r["medicines"]) <= medicines for r in band.values())
    for table in CFG["eczema"].values():
        assert set(table) <= medicines and sum(table.values()) == pytest.approx(1.0)
    assert set(CFG["food_allergy"]["devices"]) <= medicines
    # A medicine always taken with another names medicines of the file.
    assert all(set(m.get("with", ())) <= medicines for m in CFG["medicines"].values())
    treatments = CFG["treatment"]
    assert {c["treatment"] for c in conditions.values() if "treatment" in c} == set(treatments)
    for t in treatments.values():
        assert set(t) <= {"share", "medicines", "stops", "gp_scripts", "reviewed_while_scripted"}
        for table in t["medicines"].values():
            assert set(table) <= medicines and sum(table.values()) == pytest.approx(1.0)
        assert 0 <= t["share"] <= 1 and "0" in t["medicines"] and "0" in t.get("stops", {"0": 0})
    groups = {"food_allergy" if k.endswith("_allergy") else k for k in conditions}
    reviews = CFG["visits"]["reviews"]
    assert set(CFG["notes"]) == groups and set(reviews) <= groups
    for group in reviews:
        members = [c for k, c in conditions.items()
                   if group in (k, "food_allergy" if k.endswith("_allergy") else k)]  # fmt: skip
        # A note for a resolution only where the condition remits.
        remits = any("remission" in c for c in members)
        wanted = {"diagnosis", "review", "resolved"} if remits else {"diagnosis", "review"}
        assert set(CFG["notes"][group]) == wanted, group
        # A rate for every age band from the first age of onset on.
        first = min(onset_curve(c, sex)[0][0] for c in members for sex in ("male", "female"))
        bands = [b for b in ("0-4", "5-9", "10-14", "15-17") if int(b.split("-")[1]) >= first]
        assert set(reviews[group]) == set(bands), group
    assert set(CFG["notes"]["allergic_rhinitis"]) == {"diagnosis"}


def test_type_1_diabetes_is_treated_with_insulin_by_age_at_diagnosis() -> None:
    """Every child is started on insulin at diagnosis and keeps it: by pump for 0.4 of those
    diagnosed before 5 and 0.5 from 5 (child_conditions.toml, [treatment.type_1_diabetes])."""
    rng, birth, n = random.Random(4), date(2012, 1, 1), 20_000
    for years, share in ((3, 0.4), (8, 0.5)):
        course = Course("type_1_diabetes", birth + timedelta(days=round(years * 365.25)), None)
        drawn = [draw_treatment(rng, course, birth, "NSW", CFG) for _ in range(n)]
        assert all(t and t.medicine and t.stops is None and t.reviewed for t in drawn)
        pumps = sum(t.medicine == "insulin_pump" for t in drawn if t) / n
        assert pumps == pytest.approx(share, abs=3 * (share * (1 - share) / n) ** 0.5)
        assert {t.medicine for t in drawn if t} == {"insulin_pump", "insulin_glargine"}


def test_a_fifth_of_children_with_asthma_have_it_severe() -> None:
    """Severity is drawn with the course, for asthma alone ([conditions.asthma] `severe`)."""
    rng, asthma, severe = random.Random(8), 0, 0
    for _ in range(20_000):
        # Born in 2016: many a remission falls after the end, and is then not yet known.
        for c in draw_courses(rng, date(2016, 1, 1), "male", date(2026, 1, 1), CFG):
            assert c.condition == "asthma" or not c.severe
            asthma += c.condition == "asthma"
            severe += c.severe
    share = CFG["conditions"]["asthma"]["severe"]
    assert asthma > 2_000
    assert severe / asthma == pytest.approx(share, abs=3 * (share * (1 - share) / asthma) ** 0.5)


def test_severe_asthma_takes_the_level_3_regimen_of_its_age() -> None:
    """The maintainer's choice of 2026-12-05; montelukast is not given before 2."""
    rng = random.Random(2)
    wanted = {
        1: ["salbutamol", "fluticasone_50"],
        3: ["salbutamol", "fluticasone_50", "montelukast_4"],
        8: ["salbutamol", "fluticasone_salmeterol"],
        14: ["budesonide_formoterol_maintenance"],
    }
    for years, keys in wanted.items():
        assert asthma_medicines(rng, years, CFG, severe=True) == keys, years
        # A child whose asthma is not severe is never given the severe regimen of an age at
        # which it differs from the others.
        if years != 1:
            assert all(asthma_medicines(rng, years, CFG) != keys for _ in range(300)), years


def test_the_regimen_shares_overall_are_the_handbooks() -> None:
    """With a fifth of children severe, half of those under 12 take a reliever alone, and at
    12-17 the shares are the Handbook's 0.6, 0.2 and 0.2 (child_conditions.toml, [asthma])."""
    severe = CFG["conditions"]["asthma"]["severe"]
    for band, regimens in CFG["asthma"]["regimens"].items():
        overall = {
            k: r["share"] * (severe if r.get("severe") else 1 - severe) for k, r in regimens.items()
        }
        if band == "12-17":
            assert overall == pytest.approx(
                {"as_needed": 0.6, "inhaled_steroid": 0.2, "maintenance_and_reliever": 0.2}
            )
        else:
            assert overall["reliever_only"] == pytest.approx(0.5), band


def test_influenza_risks_are_severe_asthma_and_type_1_diabetes() -> None:
    """Asthma is a risk only where severe, and while it lasts; type 1 diabetes from diagnosis."""
    day, later = date(2019, 3, 1), date(2023, 3, 1)
    mild = Course("asthma", day, None)
    assert influenza_risks([mild, Course("eczema", day, None)], CFG) == []
    courses = [replace(mild, severe=True, resolved=later), Course("type_1_diabetes", later, None)]
    assert influenza_risks(courses, CFG) == [(day, later, 0.4), (later, None, 0.6)]
