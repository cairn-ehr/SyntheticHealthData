"""A child's long-term conditions (cohort/child_conditions.py): the curves meet the figures the
research cites, and the draws follow the curves."""

from __future__ import annotations

import random
from collections import Counter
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
from synthetichealthdata.cohort.spec import parameters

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
    keys = asthma_medicines(random.Random(0), 0, CFG)
    assert "salbutamol" in keys
    assert set(keys) <= {
        k for r in CFG["asthma"]["regimens"]["1-5"].values() for k in r["medicines"]
    }


def test_a_childs_past_does_not_change_with_the_end() -> None:
    """What was diagnosed before an earlier end is what a later end gives before it: infant
    eczema diagnosed after the end still counts towards a food allergy before it, and asthma
    whose remission is not yet known is as severe as it will be (the child of 2015)."""
    for birth, near, far in (
        (date(2024, 2, 1), date(2024, 11, 1), date(2030, 1, 1)),
        (date(2015, 2, 1), date(2021, 11, 1), date(2032, 1, 1)),
    ):
        for seed in range(4_000):
            early = draw_courses(random.Random(seed), birth, "male", near, CFG)
            later = [
                replace(c, resolved=c.resolved if c.resolved and c.resolved < near else None)
                for c in draw_courses(random.Random(seed), birth, "male", far, CFG)
                if c.onset < near
            ]
            assert early == later, (birth, seed)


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
    no_strength = parameters()["dosing"]["no_strength"]
    for key, m in CFG["medicines"].items():
        assert set(m) <= {
            "drug", "drug_class", "form", "strength", "pbs", "directions", "from_years", "with",
            "steps", "mg_per_kg", "max_mg_per_kg", "max_mg", "adult_kg", "adult_mg",
        }, key  # fmt: skip
        # Only insulin, as an adult's, has no strength: a misspelt key would drop any other's.
        assert ("strength" in m or "steps" in m) == (m["drug_class"] not in no_strength), key
        # A medicine always taken with another names medicines of the file.
        assert set(m.get("with", ())) <= medicines, key
    treatments = CFG["treatment"]
    assert {c["treatment"] for c in conditions.values() if "treatment" in c} == set(treatments)
    for t in treatments.values():
        assert set(t) <= {
            "share", "medicines", "stops", "gp_scripts", "reviewed_while_scripted", "pump",
        }  # fmt: skip
        assert t.get("pump", "insulin_pump") in medicines
        for table in t["medicines"].values():
            assert set(table) <= medicines and sum(table.values()) == pytest.approx(1.0)
        assert 0 <= t["share"] <= 1 and "0" in t["medicines"] and "0" in t.get("stops", {"0": 0})
        # A stop ends one medicine (condition_visits.py): none that stops comes with another.
        if "stops" in t:
            assert not any(
                "with" in CFG["medicines"][k] for x in t["medicines"].values() for k in x
            )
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


def test_only_adhd_stops_its_medicine() -> None:
    """Only ADHD's medicine stops: the paediatrician's stop letter (adhd_course.py) is what ends
    the medicine entry. condition_visits.py still ends the GP's reviews at `Treatment.stops` for
    any condition, so a `stops` given to another treatment would end its reviews and leave its
    medicine open: that needs a stop of its own first."""
    assert [k for k, t in CFG["treatment"].items() if "stops" in t] == ["adhd"]


def test_type_1_diabetes_is_treated_with_insulin_by_age_at_diagnosis() -> None:
    """Every child is started on insulin at diagnosis and keeps it: by pump for every child
    diagnosed before 2 (glargine is not studied under 2 in its Australian product information:
    the maintainer, 2026-12-15, #68), by injections for every child diagnosed from 2 (the
    maintainer, 2026-12-16: a pump comes later, tests/test_diabetes_pump.py), and each with a
    glucagon kit (child_conditions.toml, [treatment.type_1_diabetes])."""
    rng, birth, n = random.Random(4), date(2012, 1, 1), 2_000
    for years, medicine in (
        (0.6, "insulin_pump"), (1.9, "insulin_pump"), (2.1, "insulin_glargine"),
        (4.9, "insulin_glargine"), (5.1, "insulin_glargine"),
    ):  # fmt: skip
        course = Course("type_1_diabetes", birth + timedelta(days=round(years * 365.25)), None)
        drawn = [draw_treatment(rng, course, birth, "NSW", CFG) for _ in range(n)]
        assert all(t and t.stops is None and t.reviewed for t in drawn)
        assert {t.medicine for t in drawn if t} == {medicine}
        assert "glucagon" in CFG["medicines"][medicine]["with"]
    assert CFG["treatment"]["type_1_diabetes"]["pump"] == "insulin_pump"


def test_a_food_allergy_recorded_as_anaphylaxis_always_brings_a_device() -> None:
    """ASCIA (2026) recommends a device for a "History of anaphylaxis", with no exception for
    egg or milk: the maintainer, 2026-12-15 (#59). Other reactions keep the drawn share."""
    birth, n = date(2015, 1, 1), 20_000
    for key in ("egg_allergy", "milk_allergy", "peanut_allergy"):
        c = CFG["conditions"][key]
        rng = random.Random(9)
        courses = [draw_course(rng, key, birth, c, "male", 50.0) for _ in range(n)]
        drawn = [x for x in courses if x]
        anaphylaxis = [x for x in drawn if x.reaction == "anaphylaxis"]
        other = [x for x in drawn if x.reaction != "anaphylaxis"]
        assert len(anaphylaxis) > 100 and all(x.adrenaline for x in anaphylaxis), key
        share, k = c["adrenaline"], len(other)
        devices = sum(x.adrenaline for x in other) / k
        assert devices == pytest.approx(share, abs=3 * (share * (1 - share) / k) ** 0.5), key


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


def test_severe_asthma_takes_the_severe_regimen_of_its_age() -> None:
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


def test_the_regimens_drawn_overall_keep_the_researched_shares() -> None:
    """With a fifth of children severe, half of those drawn under 12 take a reliever alone, and
    at 12-17 the shares are the research's 0.6, 0.2 and 0.2 (child_conditions.toml, [asthma])."""
    rng, n = random.Random(12), 20_000
    severe = CFG["conditions"]["asthma"]["severe"]

    def shares(years: int) -> dict[str, float]:
        regimens = (asthma_medicines(rng, years, CFG, rng.random() < severe) for _ in range(n))
        return {k: v / n for k, v in Counter("+".join(keys) for keys in regimens).items()}

    for years in (3, 8):
        assert shares(years)["salbutamol"] == pytest.approx(0.5, abs=0.015), years
    assert shares(14) == pytest.approx(
        {
            "budesonide_formoterol_as_needed": 0.6,
            "salbutamol+budesonide_200": 0.2,
            "budesonide_formoterol_maintenance": 0.2,
        },
        abs=0.015,
    )


def test_type_1_diabetes_is_drawn_at_its_prevalence() -> None:
    """Rare as it is, it is drawn: among many children of 16, at the share of its curve (the
    cohorts the other tests draw are too small to hold a child with it)."""
    c, birth = CFG["conditions"]["type_1_diabetes"], date(2010, 1, 1)
    rng, n = random.Random(6), 200_000
    factor = sex_factor(c, "male")
    courses = [draw_course(rng, "type_1_diabetes", birth, c, "male", factor) for _ in range(n)]
    have = sum(x is not None and x.onset <= date(2026, 1, 1) for x in courses) / n
    assert have == pytest.approx(prevalence_at(c, "male", 16, factor), rel=0.15)


def test_influenza_risks_are_severe_asthma_and_type_1_diabetes() -> None:
    """Asthma is a risk only where severe, and while it lasts; type 1 diabetes from diagnosis."""
    day, later = date(2019, 3, 1), date(2023, 3, 1)
    mild = Course("asthma", day, None)
    assert influenza_risks([mild, Course("eczema", day, None)], CFG) == []
    courses = [replace(mild, severe=True, resolved=later), Course("type_1_diabetes", later, None)]
    assert influenza_risks(courses, CFG) == [(day, later, 0.4), (later, None, 0.6)]
