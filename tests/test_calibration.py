from __future__ import annotations

import random
from collections import Counter
from pathlib import Path

import pytest

from synthetichealthdata.cohort.calibrate import (
    BANDS,
    MEASURES,
    NHMS_COLUMNS,
    NHS_COLUMNS,
    nhms_rows,
    nhs_rows,
    prevalence,
    render,
)
from synthetichealthdata.cohort.export import parameter_provenance
from synthetichealthdata.cohort.prevalence import CHRONIC, calibration, draw_conditions, marginal

openpyxl = pytest.importorskip("openpyxl")

NHS_AGES = [
    "0–14",
    "15–24",
    "25–34",
    "35–44",
    "45–54",
    "55–64",
    "65 years and over",
    "15–44",
    "25–44",
    "45–64",
    "65–74",
    "75 years and over",
]
NHMS_AGES = [
    "12–17",
    "18–24",
    "25–34",
    "35–44",
    "45–54",
    "55–64",
    "65–74",
    "75 years and over",
    "18–29",
    "30–44",
    "45–64",
    "65 years and over",
]


def nhs_book(tmp_path: Path) -> object:
    wb = openpyxl.Workbook()
    for title, footnote, total in (
        ("Table 3.5_Estimates Males", "(o)", "Total males, all ages(y)"),
        ("Table 3.9_Estimates Females", "(o)", "Total females, all ages(y)"),
    ):
        ws = wb.create_sheet(title)
        ws.append(["Australian Bureau of Statistics"])
        ws.append(["National Health Survey, 2022 — Australia"])
        ws.append([None, *NHS_AGES])
        ws.append([f"Hypertension{footnote}", *[0] * 7, 30, 0, 200, 300, 400])
        ws.append([total, *[0] * 7, 1000, 0, 1000, 1000, 1000])
    path = tmp_path / "nhs.xlsx"
    wb.save(path)
    return openpyxl.load_workbook(path, read_only=True, data_only=True)


def nhms_book(tmp_path: Path) -> object:
    wb = openpyxl.Workbook()
    ws = wb.create_sheet("Table 3.1_Estimates")
    ws.append(["Table 3.1 Chronic disease biomarkers, by age and sex — 2022–24"])
    ws.append([None, *NHMS_AGES])
    for block, abnormal in (("Persons(b)", 9), ("Males", 4), ("Females", 5)):
        ws.append([block])
        ws.append(["eGFR"])
        ws.append(
            [
                "Abnormal (<60 mL/min/1.73 m²)",
                "na",
                0,
                "#1.0",
                3,
                0,
                0,
                20,
                abnormal * 10,
                0,
                0,
                10,
                0,
            ]
        )
        ws.append(
            ["Total blood test results(c)", "na", 100, 100, 100, 0, 0, 100, 100, 0, 0, 100, 0]
        )
    path = tmp_path / "nhms.xlsx"
    wb.save(path)
    return openpyxl.load_workbook(path, read_only=True, data_only=True)


def test_nhs_bands_ignore_footnotes_and_use_each_sheets_total(tmp_path: Path) -> None:
    book = nhs_book(tmp_path)
    m = next(x for x in MEASURES if x.concept == "hypertension")
    assert prevalence(nhs_rows(book, "male"), m) == [0.03, 0.2, 0.3, 0.4]


def test_nhms_bands_sum_estimates_across_age_groups(tmp_path: Path) -> None:
    book = nhms_book(tmp_path)
    m = next(x for x in MEASURES if x.concept == "ckd")
    # 18-44 is 18-24, 25-34 and 35-44 summed: (0 + 1 + 3) / 300.
    assert prevalence(nhms_rows(book, "female"), m) == [round(4 / 300, 4), 0.1, 0.2, 0.5]
    assert prevalence(nhms_rows(book, "male"), m)[3] == 0.4


def test_band_columns_cover_every_band() -> None:
    assert set(NHS_COLUMNS) == set(NHMS_COLUMNS) == set(BANDS)


def test_committed_calibration_is_complete_and_plausible() -> None:
    found = calibration()
    # Every condition but the two the ABS surveys do not ask about.
    assert set(found) == set(CHRONIC) - {"atrial_fibrillation", "gord"}
    # Asthma is as common at every age, and depression and anxiety are commoner in the young.
    level = {"asthma", "depression", "anxiety"}
    for concept, entry in found.items():
        for sex in ("female", "male"):
            values = entry[sex]
            assert len(values) == 4 and all(0 <= v < 0.6 for v in values)
            if concept not in level:
                assert values[3] >= values[0], f"{concept} should be commoner in old age"
    assert found["depression"]["scale"] == 0.65 and "scale" not in found["asthma"]
    assert parameter_provenance()["gord"].startswith("Harrison et al.")
    assert parameter_provenance()["atrial_fibrillation"].startswith("Ball et al.")
    assert parameter_provenance()["ckd"].startswith("abs-nhms-2022-24")


def test_render_round_trips(tmp_path: Path) -> None:
    import tomllib

    result = {
        "ckd": {
            "source": "abs-nhms-2022-24",
            "release": "2022-24",
            "table": "T",
            "measure": "m",
            "row": "r",
            "columns": {b: ["x"] for b in BANDS},
            "female": [0.0, 0.03, 0.12, 0.32],
            "male": [0.005, 0.02, 0.12, 0.29],
        }
    }
    parsed = tomllib.loads(render(result, __import__("datetime").date(2026, 11, 27)))
    assert parsed["conditions"]["ckd"]["male"] == [0.005, 0.02, 0.12, 0.29]


def test_simulated_prevalence_matches_the_calibration() -> None:
    rng = random.Random(11)
    n = 20000
    for sex in ("female", "male"):
        for age, band in ((70, 2), (82, 3)):
            seen: Counter[str] = Counter()
            for _ in range(n):
                has, _ = draw_conditions(rng, age, sex)
                seen.update(k for k in CHRONIC if has.get(k))
            for concept in CHRONIC:
                target = marginal(concept, sex, band)
                assert seen[concept] / n == pytest.approx(target, abs=0.015), (concept, sex, age)


def test_a_row_wider_than_the_condition_is_scaled(tmp_path: Path) -> None:
    from dataclasses import replace

    book = nhs_book(tmp_path)
    m = next(x for x in MEASURES if x.concept == "hypertension")
    assert prevalence(nhs_rows(book, "male"), replace(m, scale=0.5)) == [0.015, 0.1, 0.15, 0.2]
    scaled = {x.concept: x.scale for x in MEASURES if x.scale != 1.0}
    assert scaled == {
        "chronic_back_pain": 0.3,
        "depression": 0.65,
        "anxiety": 0.34,
        "hypothyroidism": 0.8,
    }


def test_a_listed_class_keeps_its_drugs_at_the_weights_given() -> None:
    from collections import Counter

    from synthetichealthdata.cohort.pbs_calibration import listed_shares, medicine_shares

    # Aspirin is bought over the counter: 1% of the class's prescriptions, most of its users.
    counts = Counter({"0001A": 10, "0002B": 900, "0003C": 90})
    items = {
        "0001A": ("ASPIRIN", "Tablet 100 mg", "B01AC06"),
        "0002B": ("CLOPIDOGREL", "Tablet 75 mg", "B01AC04"),
        "0003C": ("PRASUGREL", "Tablet 10 mg", "B01AC22"),
    }
    weights = {"aspirin": 0.75, "clopidogrel": 0.25}
    found = medicine_shares(counts, items, {"antiplatelet": ["B01AC"]}, {"antiplatelet": weights})
    assert found["antiplatelet"]["drugs"] == weights and found["antiplatelet"]["listed"]
    assert set(found["antiplatelet"]["strengths"]) == set(weights)
    assert found["antiplatelet"]["items"]["aspirin"] == {"code": "1A", "form": "Tablet 100 mg"}
    with pytest.raises(ValueError, match="no PBS supply of ticagrelor"):
        medicine_shares(
            counts, items, {"antiplatelet": ["B01AC"]}, {"antiplatelet": {"ticagrelor": 1}}
        )
    listed = listed_shares()
    assert set(listed) == {"antiplatelet", "bone_medicine"}
    assert all(sum(w.values()) == pytest.approx(1.0) for w in listed.values())


def test_medicine_shares_follow_prescriptions_and_drop_rare_drugs() -> None:
    from collections import Counter

    from synthetichealthdata.cohort.pbs_calibration import medicine_shares

    counts = Counter({"009007C": 600, "01946K": 300, "02000X": 5, "08215J": 1000, "99999Z": 7})
    items = {
        "009007C": ("PERINDOPRIL", "Tablet 5 mg", "C09AA04"),
        "01946K": ("RAMIPRIL", "Tablet 5 mg", "C09AA05"),
        "02000X": ("FOSINOPRIL", "Tablet 10 mg", "C09AA09"),
        "08215J": ("ATORVASTATIN", "Tablet 40 mg", "C10AA05"),
    }
    shares = medicine_shares(counts, items, {"acei_arb": ["C09AA", "C09CA"], "statin": ["C10AA"]})
    acei = shares["acei_arb"]
    assert acei["prescriptions"] == 905
    assert acei["drugs"] == {"perindopril": round(600 / 900, 4), "ramipril": round(300 / 900, 4)}
    assert acei["items"]["perindopril"] == {"code": "9007C", "form": "Tablet 5 mg"}
    assert shares["statin"]["drugs"] == {"atorvastatin": 1.0}


def test_strengths_sum_items_of_one_form_and_drop_rare_ones() -> None:
    from collections import Counter

    from synthetichealthdata.cohort.pbs_calibration import medicine_shares

    # Two items of apixaban 5 mg (different packs), one of 2.5 mg, and a rare oral liquid.
    counts = Counter({"0001A": 500, "0002B": 220, "0003C": 280, "0004D": 10})
    items = {
        "0001A": ("APIXABAN", "Tablet 5 mg", "B01AF02"),
        "0002B": ("APIXABAN", "Tablet 5 mg", "B01AF02"),
        "0003C": ("APIXABAN", "Tablet 2.5 mg", "B01AF02"),
        "0004D": ("APIXABAN", "Oral liquid 5 mg per mL", "B01AF02"),
    }
    found = medicine_shares(counts, items, {"anticoagulant": ["B01AF"]})["anticoagulant"]
    assert found["strengths"]["apixaban"] == [
        {"code": "1A", "form": "Tablet 5 mg", "share": 0.72},
        {"code": "3C", "form": "Tablet 2.5 mg", "share": 0.28},
    ]


def test_committed_medicine_calibration_drives_prescribing() -> None:
    from synthetichealthdata.cohort.export import medicine_provenance
    from synthetichealthdata.cohort.fibrillation import pbs_met
    from synthetichealthdata.cohort.medicines import calibration_medicines
    from synthetichealthdata.cohort.simulate import draw_cohort
    from synthetichealthdata.cohort.spec import CohortSpec, parameters

    meds = calibration_medicines()
    assert {"acei_arb", "statin", "anticoagulant", "sglt2_inhibitor"} <= set(meds)
    for cls, m in meds.items():
        assert abs(sum(m["drugs"].values()) - 1) < 0.001, cls
        assert set(m["items"]) == set(m["drugs"])
        assert set(m["strengths"]) == set(m["drugs"])
        for found in m["strengths"].values():
            assert abs(sum(s["share"] for s in found) - 1) < 0.001, cls
    assert medicine_provenance()["statin"].startswith("pbs-date-of-supply")
    cohort = draw_cohort(CohortSpec(seed=5, patients=120, child_share=0.0))
    drawn = [m for r in cohort for m in r.medications]
    assert drawn
    # A direct anticoagulant the GP started without a risk factor of the PBS restriction is a
    # private script, without an item (fibrillation.pbs_met).
    private = [
        m
        for r in cohort
        for m in r.medications
        if m.drug_class == "anticoagulant" and m.drug != "warfarin" and not pbs_met(r, m.started)
    ]
    added = {
        drug
        for classes in parameters()["prescribing"]["added"].values()
        for drugs in classes.values()
        for drug in drugs
    }
    for m in drawn:
        if m.drug in added:  # drawn only with a condition, at a share cohort.toml gives
            continue
        # By rule, not by dispensing share of a class (#105; [risk_factors.quitting]).
        if m.drug_class in ("adrenaline_autoinjector", "smoking_cessation"):
            continue
        assert m.drug in meds[m.drug_class]["drugs"]
        if m.pbs_code is None and m in private:
            continue
        assert m.pbs_code in {s["code"] for s in meds[m.drug_class]["strengths"][m.drug]}


def test_af_prevalence_is_published_and_by_sex() -> None:
    from synthetichealthdata.cohort.prevalence import marginal
    from synthetichealthdata.cohort.spec import parameters

    by_sex = parameters()["conditions"]["atrial_fibrillation"]["prevalence_by_sex"]
    for band in range(4):
        assert marginal("atrial_fibrillation", "male", band) == by_sex["male"][band]
        assert marginal("atrial_fibrillation", "female", band) >= 0
    # Ball et al. 2015, Box 1: commoner in men, rising steeply with age.
    assert all(m >= f for m, f in zip(by_sex["male"], by_sex["female"], strict=True))
    assert by_sex["male"] == sorted(by_sex["male"]) and by_sex["female"] == sorted(by_sex["female"])
    assert 0.12 <= by_sex["female"][3] <= by_sex["male"][3] <= 0.18
