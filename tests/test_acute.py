"""A child's acute illnesses (cohort/acute.py): how many, which, and the doses written."""

from __future__ import annotations

import random
from collections import Counter
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.acute import (
    band_of,
    draw_illnesses,
    first_visits_per_year,
    not_settling,
    prescription,
    second_line,
)
from synthetichealthdata.cohort.acute_tests import weight_at
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.workdays import is_working_day

CFG = childdata.acute()


def test_band_of() -> None:
    assert [band_of(y) for y in (0, 4, 5, 9, 10, 14, 15, 17)] == [
        "0-4", "0-4", "5-9", "5-9", "10-14", "10-14", "15-17", "15-17",
    ]  # fmt: skip


def test_first_visits_leave_room_for_their_reviews() -> None:
    """First visits and their attended reviews together are the acute share of the visits."""
    for band in ("0-4", "5-9", "10-14"):
        first = first_visits_per_year(band, "male", CFG)
        whole = CFG["visits"]["per_year"][band] * CFG["visits"]["acute_share"]
        assert 0.8 * whole < first < whole
        assert first == first_visits_per_year(band, "female", CFG)


def test_girls_of_15_to_17_come_more_often_than_boys() -> None:
    girls = first_visits_per_year("15-17", "female", CFG)
    boys = first_visits_per_year("15-17", "male", CFG)
    assert girls / boys == pytest.approx(CFG["visits"]["girls_15_17"])
    # Together they keep the band's rate: an equal number of each.
    assert (girls + boys) / 2 == pytest.approx(first_visits_per_year("15-17", None, CFG), rel=1e-9)


def _draw(seed: int, birth: date, start: date, end: date, busy: frozenset[date] = frozenset()):  # type: ignore[no-untyped-def]
    return draw_illnesses(random.Random(seed), birth, "female", start, end, busy, CFG)


def test_illnesses_fall_on_working_days_within_the_history_and_not_on_busy_days() -> None:
    birth, start, end = date(2019, 3, 1), date(2020, 6, 1), date(2025, 6, 1)
    busy = frozenset(start + timedelta(days=k) for k in range(0, 1800, 3))
    for seed in range(20):
        for i in _draw(seed, birth, start, end, busy):
            assert start <= i.day < end and is_working_day(i.day) and i.day not in busy
            if i.review is not None:
                assert i.review > i.day and is_working_day(i.review)
            assert not i.reviewed or (i.review is not None and i.review < end)


def test_presentations_keep_to_their_ages() -> None:
    """Bronchiolitis only under 24 months, croup from 6 months to 6 years, acute bronchitis
    from 24 months."""
    birth = date(2018, 1, 1)
    seen: Counter[str] = Counter()
    for seed in range(300):
        for i in _draw(seed, birth, birth, date(2025, 12, 31)):
            months = (i.day - birth).days / 30.4375
            seen[i.presentation] += 1
            low, high = CFG["presentations"][i.presentation].get("months", [0, 216])
            assert low <= months < high, (i.presentation, months)
    assert seen["bronchiolitis"] and seen["croup"] and seen["acute_bronchitis"]
    assert seen["uti"] and seen["pneumonia"] and seen["ankle_sprain"] and seen["wrist_injury"]


def test_no_urinary_infection_or_pneumonia_under_3_months() -> None:
    """A younger infant with either is sent to hospital, not treated at the practice."""
    for key in ("uti", "pneumonia"):
        assert CFG["presentations"][key]["months"][0] == 3


def test_the_number_of_illnesses_meets_the_rate() -> None:
    """A 5-year history of a child aged 5 to 9 has about five years of that band's first visits."""
    birth = date(2015, 1, 1)
    counts = [len(_draw(seed, birth, date(2020, 1, 1), date(2025, 1, 1))) for seed in range(400)]
    expected = 5 * first_visits_per_year("5-9", "female", CFG)
    mean = sum(counts) / len(counts)
    # The mean of 400 Poisson counts has a standard error of sqrt(expected / 400).
    assert abs(mean - expected) < 4 * (expected / 400) ** 0.5


def test_a_treatment_is_one_the_presentation_allows() -> None:
    for seed in range(100):
        for i in _draw(seed, date(2012, 5, 1), date(2020, 1, 1), date(2025, 1, 1)):
            options = CFG["presentations"][i.presentation].get("treatments", {})
            assert i.treatment is None or i.treatment in options


def test_respiratory_illness_is_a_larger_share_in_winter() -> None:
    """The season moves the mix, not the rate ([visits].season in acute.toml)."""
    seen = {"winter": Counter[bool](), "summer": Counter[bool]()}
    for seed in range(300):
        for i in _draw(seed, date(2021, 1, 1), date(2021, 1, 1), date(2025, 12, 31)):
            season = {6: "winter", 7: "winter", 8: "winter", 12: "summer", 1: "summer", 2: "summer"}
            if i.day.month in season:
                seen[season[i.day.month]][
                    bool(CFG["presentations"][i.presentation].get("respiratory"))
                ] += 1
    share = {s: c[True] / c.total() for s, c in seen.items()}
    # About 0.73 against 0.64 for a young child's mix.
    assert share["winter"] > share["summer"] + 0.05


# Doses: the regimens of acute.toml, written as a GP writes them.
AOM = CFG["presentations"]["aom"]["treatments"]["amoxicillin"]


def test_a_liquid_dose_is_rounded_to_half_a_millilitre() -> None:
    # 30 mg/kg of 14 kg is 420 mg: 8.4 mL of 250 mg/5 mL, written 8.5 mL (425 mg).
    form, strength, directions, pbs = prescription("amoxicillin", AOM, 14.0, 3, False, CFG)
    assert (strength, pbs) == ("250 mg/5 mL", "1887H")
    assert directions == "8.5 mL (425 mg) twice daily for 5 days"
    assert form == "Powder for oral liquid 250 mg per 5 mL"


def test_a_large_volume_moves_to_the_stronger_liquid_and_the_maximum_holds() -> None:
    # 30 mg/kg of 30 kg is 900 mg: 18 mL of 250 mg/5 mL, so 9 mL of 500 mg/5 mL.
    _, strength, directions, pbs = prescription("amoxicillin", AOM, 30.0, 9, False, CFG)
    assert (strength, pbs, directions) == (
        "500 mg/5 mL",
        "8705E",
        "9 mL (900 mg) twice daily for 5 days",
    )
    # 30 mg/kg of 40 kg is 1200 mg, held at the 1 g maximum.
    _, _, directions, _ = prescription("amoxicillin", AOM, 40.0, 11, False, CFG)
    assert directions == "10 mL (1000 mg) twice daily for 5 days"


def test_an_adolescent_is_given_capsules() -> None:
    form, strength, directions, pbs = prescription("amoxicillin", AOM, 52.0, 14, False, CFG)
    assert (form, strength, pbs) == ("Capsule 500 mg", "500 mg", "1889K")
    assert directions == "2 capsules (1000 mg) twice daily for 5 days"
    tonsils = CFG["presentations"]["tonsillitis"]["treatments"]["phenoxymethylpenicillin"]
    _, _, directions, _ = prescription("phenoxymethylpenicillin", tonsils, 60.0, 16, False, CFG)
    assert directions == "1 capsule (500 mg) twice daily for 10 days"


def test_a_single_dose_and_a_fixed_dose() -> None:
    croup = CFG["presentations"]["croup"]["treatments"]["prednisolone"]
    _, strength, directions, pbs = prescription("prednisolone", croup, 13.0, 2, False, CFG)
    assert (strength, pbs, directions) == ("5 mg/mL", "8285C", "2.5 mL (12.5 mg) once")
    drops = CFG["presentations"]["conjunctivitis"]["treatments"]["chloramphenicol"]
    _, _, directions, pbs = prescription("chloramphenicol", drops, 12.0, 2, False, CFG)
    assert directions.startswith("1 drop") and pbs is None
    assert prescription("chloramphenicol", drops, 12.0, 2, True, CFG)[3] == "11112W"


def test_ondansetron_is_half_the_hospital_dose_and_keeps_to_its_pack() -> None:
    """The maintainer, 2026-12-15: 2 to 4 mg "every 8 hours prn for max 2 days (max 6 doses in
    total)", half of RCH's dose by weight; a 4 mg wafer is half a wafer at 2 mg, and the PBS
    pack of 4 wafers (5470X) holds 6 doses of 2 mg but only 4 of 4 mg. None under RCH's 8 kg."""
    gastro = CFG["presentations"]["gastroenteritis"]["treatments"]["ondansetron"]
    assert prescription("ondansetron", gastro, 7.9, 0, False, CFG) is None
    tail = "on the tongue every 8 hours if vomiting, up to {} doses in 2 days"
    for kg, years, dose, doses in (
        (8.0, 0, "half a tablet (2 mg)", 6),
        (29.9, 9, "half a tablet (2 mg)", 6),
        (30.0, 9, "1 tablet (4 mg)", 4),
        (70.0, 16, "1 tablet (4 mg)", 4),
    ):
        form, _, directions, pbs = prescription("ondansetron", gastro, kg, years, False, CFG)
        assert directions == f"{dose} {tail.format(doses)}", kg
        assert (form, pbs) == ("Tablet (orally disintegrating) 4 mg", "5470X")


def test_capsules_from_12_years_and_a_maximum_off_the_half_millilitre() -> None:
    assert prescription("amoxicillin", AOM, 40.0, 11, False, CFG)[1] == "500 mg/5 mL"
    assert prescription("amoxicillin", AOM, 40.0, 12, False, CFG)[1] == "500 mg"
    # A 980 mg maximum is 9.8 mL: written down to 9.5 mL, never rounded up past it.
    _, _, directions, _ = prescription("amoxicillin", {**AOM, "max_mg": 980}, 40.0, 11, False, CFG)
    assert directions == "9.5 mL (950 mg) twice daily for 5 days"


def test_tablets_from_50_kg_at_any_age_and_the_combinations_tablet() -> None:
    """The maintainer, 2026-12-06: "As a rule, at least from a body weight of 50 kg onwards,
    tablets preferred over liquid"."""
    assert prescription("amoxicillin", AOM, 49.9, 11, False, CFG)[1] == "500 mg/5 mL"
    assert prescription("amoxicillin", AOM, 50.0, 11, False, CFG)[1] == "500 mg"
    drug = "trimethoprim + sulfamethoxazole"
    uti = CFG["presentations"]["uti"]["treatments"][drug]
    form, strength, directions, pbs = prescription(drug, uti, 43.1, 12, False, CFG)
    assert (form, strength, pbs) == ("Tablet 160 mg-800 mg", "160 mg + 800 mg", "2951H")
    assert directions == "1 tablet (160 mg) twice daily for 5 days"
    assert prescription(drug, uti, 55.0, 10, False, CFG)[3] == "2951H"
    # Under 40 kg the dose is less than a tablet, which is not cut: the liquid, at any age.
    assert prescription(drug, uti, 39.9, 13, False, CFG)[3] == "3103H"
    assert prescription(drug, uti, 40.0, 11, False, CFG)[3] == "3103H"


def test_a_review_not_settling_goes_by_its_timing_and_an_infant_to_hospital() -> None:
    """The maintainer, 2026-12-06: within 2 days the current approach continues and the child
    is reviewed again; later the diagnosis is reviewed; an infant under 12 months whose
    pneumonia is not settling on the antibiotic is sent to hospital."""
    words, pneumonia = CFG["unsettled"], CFG["presentations"]["pneumonia"]
    urti = CFG["presentations"]["urti"]
    assert not_settling(pneumonia, "amoxicillin", 2, 11, CFG) == (
        words["hospital"].format(care="amoxicillin"),
        "hospital",
    )
    # From 12 months, and an infant on no antibiotic, by the timing like any other illness.
    early = words["early"].format(care="amoxicillin")
    assert not_settling(pneumonia, "amoxicillin", 2, 12, CFG) == (early, "early")
    assert not_settling(pneumonia, None, 1, 5, CFG)[1] == "early"
    assert not_settling(urti, None, 2, 30, CFG) == (
        words["early"].format(care="supportive care"),
        "early",
    )
    assert not_settling(urti, None, 3, 30, CFG) == (
        words["late"].format(care="supportive care", days=3),
        "late",
    )
    assert "emergency department" in words["hospital"] and "eview again" in words["early"]
    assert "iagnosis reviewed" in words["late"]


def test_a_late_review_not_improving_changes_otitis_and_adds_to_pneumonia() -> None:
    """The maintainer, 2026-12-15: otitis media not improving on amoxicillin is switched to
    amoxicillin with clavulanic acid (RCH's flowchart), pneumonia has azithromycin added
    (Children's Health Queensland). Only at a late review (`late`, more than 2 days) on the
    first medicine; an early review, one on no medicine and an infant sent to hospital, never."""
    aom, pneumonia = CFG["presentations"]["aom"], CFG["presentations"]["pneumonia"]
    words = CFG["unsettled"]
    line, regimen, kind = second_line(aom, ["amoxicillin"], "late", 3, CFG)
    assert (regimen["drug"], kind) == ("amoxicillin + clavulanic acid", "changed")
    assert line == words["changed"].format(care="amoxicillin", drug=regimen["drug"], days=3)
    line, regimen, kind = second_line(pneumonia, ["amoxicillin"], "late", 4, CFG)
    assert (regimen["drug"], kind) == ("azithromycin", "added")
    assert "iagnosis reviewed" in line and "azithromycin" in line
    assert second_line(aom, ["amoxicillin"], "early", 2, CFG) is None
    assert second_line(aom, [], "late", 3, CFG) is None
    assert second_line(pneumonia, ["amoxicillin"], "hospital", 4, CFG) is None
    assert second_line(CFG["presentations"]["urti"], ["amoxicillin"], "late", 4, CFG) is None


def test_the_second_medicines_doses() -> None:
    """Amoxicillin with clavulanic acid 22.5 mg/kg (max 875 mg) twice daily for 5 days: the 7:1
    liquid (8319W) or the 875 mg tablet (8254K); azithromycin 10 mg/kg (max 500 mg) once daily
    for 3 days: the liquid (8201P) or the 500 mg tablet (4115N)."""
    p = CFG["presentations"]
    coamox, azith = p["aom"]["second"], p["pneumonia"]["second"]
    assert prescription(coamox["drug"], coamox, 20.0, 5, False, CFG)[2:] == (
        "5.5 mL (440 mg) twice daily for 5 days", "8319W",
    )  # fmt: skip
    assert prescription(coamox["drug"], coamox, 55.0, 14, False, CFG)[2:] == (
        "1 tablet (875 mg) twice daily for 5 days", "8254K",
    )  # fmt: skip
    assert prescription(azith["drug"], azith, 14.0, 3, False, CFG)[2:] == (
        "3.5 mL (140 mg) once daily for 3 days", "8201P",
    )  # fmt: skip
    assert prescription(azith["drug"], azith, 50.0, 13, False, CFG)[2:] == (
        "1 tablet (500 mg) once daily for 3 days", "4115N",
    )  # fmt: skip


def test_acute_toml_holds_together() -> None:
    """A typo in acute.toml would otherwise drop a presentation or a medicine without a word."""
    from synthetichealthdata.cohort.acute import BANDS, TIMES
    from synthetichealthdata.cohort.medicines import moiety_of

    bands = {band for band, _ in BANDS}
    for key, p in CFG["presentations"].items():
        assert set(p["weights"]) <= bands, key
        assert p["review_days"][0] <= p["review_days"][1], key
        assert all(h.format(days="2 days") for h in p["history"]), key
        assert all(h.format(days="2 days") for h in p.get("history_young", ["-"])), key
        treatments = p.get("treatments", {})
        assert sum(t["share"] for t in treatments.values()) <= 1, key
        for drug, regimen in treatments.items():
            med = CFG["medicines"][drug]
            assert sum(k in med for k in ("liquids", "by_weight", "directions")) == 1, drug
            if "liquids" in med:
                assert regimen["times"] in TIMES and regimen["max_mg"] > 0, drug
    for band in bands:
        assert any(p["weights"].get(band, 0) > 0 for p in CFG["presentations"].values()), band
    combinations = parameters()["coding"]["uncoded_combinations"]
    for drug in CFG["medicines"]:
        assert moiety_of(drug) or drug in combinations


ACTIONS = {"switch", "treat", "splint", "refer"}


def test_a_result_that_calls_for_an_antibiotic_can_be_given_one() -> None:
    """A presentation whose test can call for a switch treats every child, with medicines a
    culture reports against, and an organism resisting one is susceptible to another; one whose
    test can call for treatment has a course to start. At most one test a presentation sends
    can call for action: acute_visits answers one result per illness."""
    meds = CFG["medicines"]
    for key, p in CFG["presentations"].items():
        treatments = p.get("treatments", {})
        by_kind = [
            [f for f in CFG["tests"][kind].get("findings", []) if "action" in f]
            for kind in p.get("tests", {})
        ]
        assert sum(bool(fs) for fs in by_kind) <= 1, key
        acting = [f for fs in by_kind for f in fs]
        if any(f["action"] == "treat" for f in acting):
            assert treatments and "by_weight" not in meds[next(iter(treatments))], key
        switches = [f for f in acting if f["action"] == "switch"]
        if switches:
            assert sum(t["share"] for t in treatments.values()) == pytest.approx(1), key
            names = [meds[d]["susceptibility"] for d in treatments]
            for f in switches:
                if any(n in f["resistant"] for n in names):
                    assert any(n in f["susceptible"] for n in names), (key, f["key"])


def test_the_tests_of_acute_toml_hold_together() -> None:
    """Every test a presentation sends is described, its findings' weights make 1, and a
    finding that calls for action says which, in what words and how the child is seen."""
    tests = CFG["tests"]
    for key, p in CFG["presentations"].items():
        for kind, share in p.get("tests", {}).items():
            assert kind in tests and 0 < share <= 1, (key, kind)
    for kind, t in tests.items():
        assert t["plan"] and t["awaited"], kind
        assert ("findings" in t) != ("values" in t), kind
        for f in t.get("findings", []):
            assert f["says"], (kind, f["key"])
            if "action" in f:
                assert f["action"] in ACTIONS, (kind, f["key"])
                assert f["act"], (kind, f["key"])
        if "findings" in t:
            assert sum(f["weight"] for f in t["findings"]) == pytest.approx(1), kind
            assert len({f["key"] for f in t["findings"]}) == len(t["findings"]), kind
    assert 0 <= CFG["results"]["missed"] < 1
    # A chest film's finding names the blood values that go with it.
    for f in tests["chest_xray"]["findings"]:
        assert f["bloods"] in tests["fbc_crp"]["values"], f["key"]
    for median, low, high in (
        v[k] for v in tests["fbc_crp"]["values"].values() for k in ("neutrophils", "crp")
    ):
        assert low < median < high


def test_a_wrist_films_fracture_follows_the_age() -> None:
    """A buckle fracture is a younger child's (the maintainer, 2026-12-06): its weight never
    rises with age, and a fracture of either kind is on 0.35 of films at every age."""
    rows = {f["key"]: f for f in CFG["tests"]["wrist_xray"]["findings"]}
    at = [
        {k: weight_at(f, age) for k, f in rows.items()} for age in (2, 7.9, 8, 12.9, 13, 16, 17.9)
    ]
    for w in at:
        assert sum(w.values()) == pytest.approx(1)
        assert w["buckle_fracture"] + w["distal_radius_fracture"] == pytest.approx(0.35)
    buckle = [w["buckle_fracture"] for w in at]
    assert buckle == sorted(buckle, reverse=True) and buckle[0] > 5 * buckle[-1]


def test_a_urine_cultures_weights_by_age_make_one_at_every_age() -> None:
    findings = CFG["tests"]["urine_culture"]["findings"]
    ages = {age for f in findings for age, _ in f.get("by_age", [])}
    assert ages == {0, 3, 5}
    for age in ages:
        total = sum(
            next((w for a, w in reversed(f["by_age"]) if age >= a), f["weight"])
            if "by_age" in f
            else f["weight"]
            for f in findings
        )
        assert total == pytest.approx(1), age


def test_escherichia_coli_is_resistant_as_often_as_the_national_figures() -> None:
    """AURA 2023: urinary E. coli resistant to amoxicillin 42%, trimethoprim 22%, amoxicillin
    with clavulanic acid 12%, cefalexin 8%. And 0.85 of the single organisms are E. coli."""
    rows = [f for f in CFG["tests"]["urine_culture"]["findings"] if f.get("organism")]
    coli = [f for f in rows if f["organism"] == "Escherichia coli"]
    whole = sum(f["weight"] for f in coli)
    assert whole / sum(f["weight"] for f in rows) == pytest.approx(0.85)
    for drug, share in (
        ("amoxicillin", 0.42),
        ("trimethoprim", 0.22),
        ("amoxicillin with clavulanic acid", 0.12),
        ("cefalexin", 0.08),
    ):
        resistant = sum(f["weight"] for f in coli if drug in f["resistant"])
        assert resistant / whole == pytest.approx(share), drug


def test_an_oral_antibiotic_is_left_for_every_organism() -> None:
    """Each antibiotic written for a urinary infection names what a culture reports it as, and
    no organism resists them all: a resistant infection can always be changed to another."""
    names = [
        CFG["medicines"][drug]["susceptibility"]
        for drug in CFG["presentations"]["uti"]["treatments"]
    ]
    assert len(names) == len(set(names)) > 1
    for f in CFG["tests"]["urine_culture"]["findings"]:
        if f.get("organism"):
            assert any(n in f["susceptible"] for n in names), f["key"]
            assert not set(f["susceptible"]) & set(f["resistant"]), f["key"]


def test_a_child_too_young_to_say_what_hurts_has_the_parents_history() -> None:
    from synthetichealthdata.cohort.acute import histories

    uti, tells = CFG["presentations"]["uti"], CFG["visits"]["tells_from_months"]
    assert histories(uti, tells - 1, tells) == uti["history_young"]
    assert histories(uti, tells, tells) == uti["history"]
    assert not any("pain" in h for h in uti["history_young"])
    # A presentation without young histories keeps its own, less those of a fever under 3 months.
    aom = CFG["presentations"]["aom"]
    assert histories(aom, 12, tells) == aom["history"]
    assert all("fever" not in h for h in histories(aom, 2, tells))
