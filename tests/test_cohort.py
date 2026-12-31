from __future__ import annotations

import json
import random
from datetime import timedelta
from functools import cache
from math import sqrt
from pathlib import Path

import pytest

from synthetichealthdata.cohort import childdata, glomerular
from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.equations import creatinine_for, egfr_ckd_epi
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.hl7 import encode_episode, encode_feed, escape
from synthetichealthdata.cohort.hl7_codes import LOINC, NARRATIVE_KINDS, SYNTHETIC_NOTE
from synthetichealthdata.cohort.medicines import calibration_medicines, moiety_of
from synthetichealthdata.cohort.people import _draw_self, _relative
from synthetichealthdata.cohort.simulate import draw_cohort, draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters
from synthetichealthdata.cohort.visits import REPEAT

SPEC = CohortSpec(seed=3, patients=60, child_share=0.0)


@pytest.fixture(scope="module")
def cohort():  # type: ignore[no-untyped-def]
    return draw_cohort(SPEC)


def test_identifier_algorithms_match_the_au_base_examples() -> None:
    assert ids.luhn_valid("8003608833357361") and not ids.luhn_valid("8003608833357362")
    assert ids.medicare_valid("32788511952") and not ids.medicare_valid("32788511852")
    assert ids.provider_valid("2426621B") and not ids.provider_valid("2426621C")
    rng = random.Random(1)
    for _ in range(200):
        assert ids.luhn_valid(ids.ihi(rng)) and ids.ihi(rng).startswith("800360")
        assert ids.medicare_valid(ids.medicare_card(rng))
        assert ids.provider_valid(ids.provider_number(rng))


def test_ckd_epi_2009_round_trips() -> None:
    for egfr in (8, 25, 52, 75, 105):
        for sex in ("female", "male"):
            creat = creatinine_for(egfr, 63, sex)
            assert egfr_ckd_epi(creat, 63, sex) == pytest.approx(egfr, abs=0.05)
    # CKD-EPI 2009 without the race coefficient, as Australian laboratories report it: a
    # 60-year-old man with creatinine 100 umol/L is at 70, a woman of 50 with 70 at 87.
    assert egfr_ckd_epi(100, 60, "male") == pytest.approx(70.2, abs=0.3)
    assert egfr_ckd_epi(70, 50, "female") == pytest.approx(87.3, abs=0.3)


def test_cohorts_are_reproducible_and_stable_as_they_grow(cohort) -> None:  # type: ignore[no-untyped-def]
    again = draw_cohort(SPEC)
    assert again == cohort
    bigger = draw_cohort(CohortSpec(seed=3, patients=80, child_share=0.0))
    assert bigger[:60] == cohort
    assert draw_cohort(CohortSpec(seed=4, patients=60, child_share=0.0)) != cohort


def test_records_are_internally_consistent(cohort) -> None:  # type: ignore[no-untyped-def]
    start = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
    chronic = 0
    for r in cohort:
        assert r.person.age_on(SPEC.as_of) >= 18
        assert ids.medicare_valid(r.person.medicare) and len(r.person.medicare) == 11
        chronic += bool(r.conditions)
        concepts = {c.concept for c in r.conditions}
        if "haemodialysis" in concepts:
            assert {"esrf", "ckd"} <= concepts and r.ckd_stage == "G5"
        for m in r.medications:
            assert m.started < SPEC.as_of
        days = [e.collected for e in r.episodes]
        assert days == sorted(days)
        for e in r.episodes:
            assert start <= e.collected.date() < SPEC.as_of
            assert e.issued > e.collected
            assert e.collected.utcoffset() is not None
    assert chronic >= 0.6 * len(cohort)


def test_electrolytes_follow_a_new_ace_inhibitor_or_mra() -> None:
    start = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
    seen = 0
    for i in range(1, 400):
        record, _ = draw_patient(SPEC, i)
        for m in record.medications:
            if m.drug_class in ("acei_arb", "mra") and m.started > start:
                checks = [
                    e
                    for e in record.episodes
                    # 7 to 14 days, or the next working day after a Sunday or holiday.
                    if 7 <= (e.collected.date() - m.started).days <= 14 + 3
                    and any(p.code == "EUC" for p in e.panels)
                ]
                if m.started + timedelta(days=14) < SPEC.as_of:
                    assert checks, f"{record.person.id}: no electrolytes after {m.drug}"
                    seen += 1
    assert seen > 5


def test_metformin_is_not_started_in_severe_ckd() -> None:
    for i in range(1, 500):
        record, baseline = draw_patient(SPEC, i)
        if any(m.drug == "metformin" and m.stopped is None for m in record.medications):
            assert baseline.egfr - baseline.egfr_decline * SPEC.history_years >= 30


def test_hl7_messages_carry_loinc_utc_offsets_and_synthetic_markers(cohort) -> None:  # type: ignore[no-untyped-def]
    record = next(r for r in cohort if r.episodes)
    message = encode_episode(record, record.episodes[0])
    segments = message.split("\r")
    msh = segments[0].split("|")
    assert msh[2] == "SHD^SYNTHETIC" and msh[10] == "T" and msh[11].startswith("2.4^AUS")
    # The receiving practice is the receiving facility (MSH-6), not the application (MSH-5).
    assert msh[4] == "" and msh[5].split("^")[0] == record.gp.practice
    assert msh[14:19] == ["AL", "AL", "AUS", "", "en^English^ISO639"]
    pv1 = next(s for s in segments if s.startswith("PV1|")).split("|")
    assert pv1[2] == "O" and pv1[9].startswith(record.gp.provider_number + "^")
    assert any(s.startswith("PID|1||" + record.person.id + "^^^SHDSYN^MR~") for s in segments)
    assert f"{record.person.medicare}^^^AUSHIC^MC" in message
    obx = [s.split("|") for s in segments if s.startswith("OBX|")]
    from synthetichealthdata.cohort.hl7_codes import LOCAL_CODES

    def coded(field: str) -> bool:
        code, *_, system = field.split("^")
        return (system == "LN" and code in LOINC.values()) or (
            system == "L" and code in LOCAL_CODES.values()
        )

    assert obx and all(coded(f[3]) for f in obx)
    assert all(f[14][-5] in "+-" for f in obx)
    assert all(f[6].endswith("^UCUM") for f in obx)
    assert message.count(SYNTHETIC_NOTE) == len(record.episodes[0].panels)


def test_feed_has_one_message_per_collection(cohort) -> None:  # type: ignore[no-untyped-def]
    feed = encode_feed(cohort)
    times = [line.split("|")[6] for line in feed.split("\r") if line.startswith("MSH|")]
    # Imaging and narrative pathology reports are in the feed too, each as one message.
    narrative = sum(1 for r in cohort for d in r.documents if d.kind in NARRATIVE_KINDS)
    assert narrative and len(times) == sum(len(r.episodes) for r in cohort) + narrative


def test_escape_protects_delimiters() -> None:
    assert escape("a|b^c&d~e\\f") == "a\\F\\b\\S\\c\\T\\d\\R\\e\\E\\f"


def test_write_cohort(cohort, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    manifest = write_cohort(cohort, SPEC, tmp_path)
    assert manifest["patients"] == 60 and manifest["labels"].startswith("none")
    lines = (tmp_path / "context.jsonl").read_text().splitlines()
    first = json.loads(lines[0])
    assert first["provenance"] == "synthetic"
    assert {
        c["coding"]["code"] for r in map(json.loads, lines) for c in r["conditions"] if c["coding"]
    } <= {c["icd11_entity"] for c in parameters()["conditions"].values()}
    assert (tmp_path / "feed.hl7").read_bytes().count(b"MSH|") == (
        manifest["collections"]
        + manifest["documents"]["imaging_report"]
        + manifest["documents"]["pathology_report"]
    )
    documents = (tmp_path / "documents.jsonl").read_text().splitlines()
    assert len(documents) == sum(manifest["documents"].values())
    assert len(list((tmp_path / "documents").glob("*.txt"))) == len(documents)


def _results(record):  # type: ignore[no-untyped-def]
    for e in record.episodes:
        for p in e.panels:
            yield e, p, {r.analyte: r for r in p.results}


def test_chemistry_is_internally_consistent(cohort) -> None:  # type: ignore[no-untyped-def]
    seen = set()
    for r in cohort:
        for _, p, res in _results(r):
            seen.add(p.code)
            if p.code == "HBA1C":
                ifcc, ngsp = res["hba1c_ifcc"].value, res["hba1c_ngsp"].value
                assert ngsp == pytest.approx(0.0915 * ifcc + 2.15, abs=0.1)
                assert ifcc >= 28
                assert [x.analyte for x in p.results] == ["hba1c_ngsp", "hba1c_ifcc"]
            if p.code == "LIPIDS":
                tc, hdl, tg = (res[k].value for k in ("cholesterol", "hdl", "triglycerides"))
                # A calculated LDL is not reported when triglycerides are above 4.5 mmol/L.
                assert ("ldl" in res) == (tg <= 4.5)
                if "ldl" in res:
                    assert res["ldl"].value == pytest.approx(tc - hdl - tg / 2.2, abs=0.2)
            if p.code == "ACR":
                assert p.specimen == "Urine"
    assert {"EUC", "FBC", "LFT", "LIPIDS", "HBA1C", "ACR"} <= seen


def test_panels_are_ordered_for_the_right_patients(cohort) -> None:  # type: ignore[no-untyped-def]
    for r in cohort:
        codes = {p.code for e in r.episodes for p in e.panels}
        if "HBA1C" in codes:
            assert r.has("type_2_diabetes")
        if "ACR" in codes:
            # With diabetes or kidney disease, to repeat a first low eGFR (kidney_onset.py), or
            # every year in some with high blood pressure (albuminuria_level.py).
            repeated = any(REPEAT in e.reasons for e in r.episodes)
            known = r.has("type_2_diabetes") or r.ckd_stage or r.has("ckd")
            assert known or repeated or r.has("hypertension")
        if "LIPIDS" in codes:
            assert (
                r.has("dyslipidaemia")
                or r.has("type_2_diabetes")
                or any(m.drug_class == "statin" for m in r.medications)
            )


def test_statins_lower_ldl() -> None:
    from synthetichealthdata.cohort.physiology import Chemistry, _chemistry

    c = Chemistry(
        5.0, 9, 80, 25, 25, 22, 41, cholesterol=6.5, hdl=1.3, triglycerides=1.5, hba1c=36, uacr=1.0
    )
    rng = random.Random(1)
    off = sum(_chemistry(c, {}, None, False, 80, rng)["ldl"] for _ in range(200)) / 200
    on = sum(_chemistry(c, {"statin": 1.0}, None, False, 80, rng)["ldl"] for _ in range(200)) / 200
    assert on == pytest.approx(off * 0.55, rel=0.08)


def test_every_result_is_coded() -> None:
    from synthetichealthdata.cohort.analytes import ANALYTES
    from synthetichealthdata.cohort.hl7_codes import LOCAL_CODES
    from synthetichealthdata.cohort.panels import PANELS

    in_panels = {a for _, _, analytes in PANELS.values() for a in analytes}
    assert in_panels <= set(ANALYTES)
    assert in_panels <= set(LOINC) | set(LOCAL_CODES)
    assert not set(LOINC) & set(LOCAL_CODES)


@cache
def _diabetes_cohort():  # type: ignore[no-untyped-def]
    """The diabetic patients of a cohort of 6,000, about 600: one patient in ten has
    diabetes since the further conditions of issue 27 were added, and a share that is held
    to within 8 points needs several hundred. Only they are drawn in full."""
    spec = CohortSpec(seed=3, patients=6000, child_share=0.0)
    found = []
    for i in range(1, spec.patients + 1):
        related = _relative(spec, i)
        has = _draw_self(spec, i, related[2:] if related else None)[3]
        if has.get("type_2_diabetes"):
            found.append(draw_patient(spec, i)[0])
    return found


def test_diabetic_control_matches_nhms_and_spans_good_and_poor() -> None:
    from synthetichealthdata.cohort.spec import parameters

    latest = []
    for r in _diabetes_cohort():
        if not r.has("type_2_diabetes"):
            continue
        values = [
            res.value
            for e in r.episodes
            for p in e.panels
            for res in p.results
            if res.analyte == "hba1c_ifcc"
        ]
        if values:
            latest.append(values[-1])
    target = parameters()["hba1c"]["target_share_at_or_below_53"]
    assert sum(v <= 53 for v in latest) / len(latest) == pytest.approx(target, abs=0.08)
    assert any(v < 42 for v in latest), "well-controlled treated diabetes should occur"
    assert any(v > 64 for v in latest), "poorly controlled diabetes should occur"


def test_diabetic_patients_meet_the_nhms_goals_in_the_same_shares() -> None:
    """The latest result of each diabetic patient, against ABS NHMS 2022-24's RACGP goals."""
    from synthetichealthdata.cohort.spec import parameters

    goals = parameters()["diabetes"]["nhms_goals"]

    def met(analyte: str, value: float, sex: str) -> bool:
        return {
            "hba1c_ifcc": value <= 53,
            "cholesterol": value < 4.0,
            "ldl": value < 2.0,
            "triglycerides": value < 2.0,
            "hdl": value >= 1.0,
            "uacr": value < (2.5 if sex == "male" else 3.5),
        }[analyte]

    hits: dict[str, list[bool]] = {}
    statin = []
    for r in _diabetes_cohort():
        if not r.has("type_2_diabetes"):
            continue
        statin.append(any(m.drug_class == "statin" for m in r.medications))
        latest = {x.analyte: x for e in r.episodes for p in e.panels for x in p.results}
        for analyte, x in latest.items():
            if analyte in ("hba1c_ifcc", "cholesterol", "ldl", "triglycerides", "hdl", "uacr"):
                hits.setdefault(analyte, []).append(met(analyte, x.value, r.person.sex))
    share = {k: sum(v) / len(v) for k, v in hits.items()}
    assert share["hba1c_ifcc"] == pytest.approx(goals["hba1c_at_or_below_7_percent"], abs=0.08)
    assert share["cholesterol"] == pytest.approx(goals["total_cholesterol_below_4"], abs=0.08)
    assert share["triglycerides"] == pytest.approx(goals["triglycerides_below_2_fasting"], abs=0.08)
    assert share["hdl"] == pytest.approx(goals["hdl_at_or_above_1"], abs=0.08)
    assert share["uacr"] == pytest.approx(goals["acr_below_2_5_male_3_5_female"], abs=0.08)
    # The survey's share of the people who fasted, not of all with diabetes (issue 133).
    assert share["ldl"] == pytest.approx(goals["ldl_below_2_fasting"], abs=0.08)
    assert 0.5 <= sum(statin) / len(statin) <= 0.75  # 62% in 2025 ([treatment_targets])


def test_albuminuria_is_staged_by_the_handbooks_fifth_edition() -> None:
    """A2 from 3.0 mg/mmol and A3 above 30, for men and women alike (issue 116): the 4th
    edition's cut-offs by sex (2.5 and 3.5, 25 and 35) are no longer the handbook's."""
    from dataclasses import replace
    from datetime import date

    from synthetichealthdata.cohort.monitoring import albuminuria

    spec = CohortSpec(seed=2, patients=40, child_share=0.0)
    seen = set()
    for i in range(1, 41):
        record, baseline = draw_patient(spec, i)
        seen.add(record.person.sex)

        assert baseline.chemistry is not None
        categories = [
            # A day before any medicine was started: nothing lowers the uACR.
            albuminuria(
                record,
                replace(baseline, chemistry=replace(baseline.chemistry, uacr=uacr)),
                date(1900, 1, 1),
            )
            for uacr in (2.9, 3.0, 30.0, 30.1)
        ]
        assert categories == ["A1", "A2", "A2", "A3"]
    assert seen == {"male", "female"}


def test_ckd_review_follows_the_kha_action_plans() -> None:
    from itertools import pairwise
    from statistics import median

    from synthetichealthdata.cohort.monitoring import ckd_plan
    from synthetichealthdata.cohort.spec import parameters

    assert ckd_plan("G3a", "A1") == "yellow"
    assert ckd_plan("G3a", "A2") == ckd_plan("G3b", "A1") == ckd_plan("G3b", "A2") == "orange"
    assert ckd_plan("G3a", "A3") == ckd_plan("G4", "A1") == ckd_plan("G5", "A2") == "red"
    plan_days = parameters()["monitoring"]["ckd_plan"]
    assert 365 >= plan_days["yellow"] > 180 >= plan_days["orange"] >= 90 >= plan_days["red"] >= 30

    gaps: dict[str, list[int]] = {}
    for r in draw_cohort(CohortSpec(seed=2, patients=1500, child_share=0.0)):
        if r.ckd_stage not in ("G3a", "G4") or r.has("haemodialysis"):
            continue
        if any(r.has(c) for c in ("type_2_diabetes", "heart_failure")):
            continue  # their own intervals are shorter
        routine = [e.collected.date() for e in r.episodes if "routine monitoring" in e.reasons]
        gaps.setdefault(r.ckd_stage, []).extend((b - a).days for a, b in pairwise(routine))
    # G4 is always red; G3a is yellow unless albuminuria makes it orange or red.
    assert median(gaps["G4"]) == pytest.approx(plan_days["red"], rel=0.25)
    assert plan_days["red"] < median(gaps["G3a"]) <= plan_days["yellow"] * 1.2


def test_a_moiety_id_is_derived_from_the_unii_as_drugref_derives_it() -> None:
    """The two ids ReportTriage's terminology seed holds, minted by drugref from the UNII."""
    assert ids.drugref_moiety("5Q7ZVV76EI") == "69b0b39c-a2f7-5b36-8983-37d97c823990"  # warfarin
    assert ids.drugref_moiety("73K4184T59") == "eb30f2e2-3218-5e47-b65e-d0085e99e0c1"  # digoxin
    assert ids.drugref_moiety(" 5q7zvv76ei ") == ids.drugref_moiety("5Q7ZVV76EI")


def test_every_drug_that_can_be_drawn_has_a_substance_or_is_a_named_combination() -> None:
    p = parameters()
    drawable = {d for cls in p["medicines"].values() for d in cls["drugs"]}
    drawable |= {d for cls in calibration_medicines().values() for d in cls["drugs"]}
    for conditions in p["prescribing"].get("added", {}).values():
        drawable |= {d for cls in conditions.values() for d in cls}
    drawable |= set(childdata.acute()["medicines"])  # a child's short courses
    drawable |= set(glomerular.parameters()["iga"]["medicines"])
    drawable |= set(glomerular.parameters()["anca"]["medicines"])
    combinations = set(p["coding"]["uncoded_combinations"])
    assert combinations <= drawable
    for drug in sorted(drawable):
        if drug in combinations:
            assert moiety_of(drug) is None
            assert " + " in drug
        else:
            unii = p["unii"][drug]
            assert len(unii) == 10 and unii.isalnum() and unii.isupper(), drug
            assert moiety_of(drug) == ids.drugref_moiety(unii)


def test_every_condition_has_an_icd11_entity() -> None:
    for concept, cfg in parameters()["conditions"].items():
        assert cfg["icd11_entity"].isdigit(), concept


def test_a_chosen_share_of_rows_is_left_uncoded_and_the_rest_are_coded() -> None:
    """[coding] in cohort.toml: combinations are never coded, and a share of everything else
    is left without its code, keeping its label and concept keys."""
    cfg = parameters()["coding"]
    records = draw_cohort(CohortSpec(seed=5, patients=1500, child_share=0.0))
    medicines = [m for r in records for m in r.medications]
    single = [m for m in medicines if m.drug not in cfg["uncoded_combinations"]]
    assert all(m.drugref is None for m in medicines if m.drug in cfg["uncoded_combinations"])
    assert all(m.drugref in (None, moiety_of(m.drug)) for m in single)
    assert all(m.concepts for m in medicines)
    uncoded = sum(m.drugref is None for m in single) / len(single)
    assert abs(uncoded - cfg["uncoded_medicines"]) < 0.02

    shares = cfg["uncoded_conditions"]
    conditions = [c for r in records for c in r.conditions]
    for concept in ("hypertension", "type_2_diabetes", "ckd"):
        rows = [c for c in conditions if c.concept == concept]
        found = sum(c.icd11_entity is None for c in rows) / len(rows)
        p = shares.get(concept, shares["default"])
        # Three standard errors where that is wider: 0.04 is 1.2 of them at about 150 rows.
        assert abs(found - p) < max(0.04, 3 * sqrt(p * (1 - p) / len(rows))), concept
    assert all(c.label and c.concept for c in conditions)


def test_an_ssri_or_snri_also_carries_reporttriages_key_for_them() -> None:
    """ReportTriage weighs a low sodium against an SSRI or SNRI under its concept key
    `ssri_snri` (read from its terminology on 2026-11-29). Mirtazapine is neither, and stays
    an antidepressant only."""
    concepts = parameters()["drug_concepts"]
    drugs = set(parameters()["medicines"]["antidepressant"]["drugs"])
    assert {d for d in drugs if "ssri_snri" in concepts.get(d, [])} == drugs - {"mirtazapine"}
    for record in draw_cohort(CohortSpec(seed=5, patients=400, child_share=0.0)):
        for m in record.medications:
            if m.drug_class == "antidepressant":
                assert m.concepts[0] == "antidepressant"
                assert ("ssri_snri" in m.concepts) == (m.drug != "mirtazapine"), m.drug
