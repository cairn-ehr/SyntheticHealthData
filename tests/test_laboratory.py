"""How the synthetic laboratory reports: intervals, critical limits, codes and equations."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import monitoring
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.equations import LDL_MAX_TRIGLYCERIDES, ldl_friedewald, ldl_sampson
from synthetichealthdata.cohort.hl7 import encode_episode
from synthetichealthdata.cohort.hl7_codes import LOCAL_CODES, LOINC
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.physiology import measure
from synthetichealthdata.cohort.simulate import draw_cohort, draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

SPEC = CohortSpec(seed=1, patients=2000, child_share=0.0)


@pytest.fixture(scope="module")
def cohort() -> list[PatientRecord]:
    return draw_cohort(SPEC)


def _results(cohort, analyte):  # type: ignore[no-untyped-def]
    for r in cohort:
        for e in r.episodes:
            for p in e.panels:
                for x in p.results:
                    if x.analyte == analyte:
                        yield r, e, x


def test_urea_intervals_follow_age_and_sex(cohort) -> None:  # type: ignore[no-untyped-def]
    """The AACB's recommended intervals (Koerbin et al., Clin Chem Lab Med 2019)."""
    urea = ANALYTES["urea"]
    assert urea.interval("male", 49) == (3.5, 8.0) and urea.interval("female", 49) == (3.0, 7.0)
    assert urea.interval("male", 50) == (4.0, 9.0) and urea.interval("female", 69) == (3.5, 8.0)
    assert urea.interval("male", 70) == (4.5, 10.0) and urea.interval("female", 88) == (4.0, 9.0)
    assert urea.flag(9.5, "male", 75) == "N" and urea.flag(9.5, "male", 45) == "H"
    flagged = []
    for r, e, x in _results(cohort, "urea"):
        age = r.person.age_on(e.collected.date())
        assert (x.reference_low, x.reference_high) == urea.interval(r.person.sex, age)
        if r.ckd_stage is None:
            flagged.append(x.flag != "N")
    # A reference interval holds most of the people without the disease it is read for.
    assert sum(flagged) / len(flagged) < 0.10


def test_critical_limits_are_the_rcpa_aacb_alert_thresholds() -> None:
    """Draft position statement, 28 August 2025: potassium below 2.8 and above 6.2 mmol/L,
    sodium below 120 and above 155 mmol/L."""
    k, na = ANALYTES["potassium"], ANALYTES["sodium"]
    assert [k.flag(v, "female") for v in (2.7, 2.8, 6.2, 6.3)] == ["LL", "L", "H", "HH"]
    assert [na.flag(v, "male") for v in (119, 120, 155, 156)] == ["LL", "L", "H", "HH"]


def test_inr_on_warfarin_has_no_interval_and_is_not_flagged_for_being_anticoagulated(
    cohort,  # type: ignore[no-untyped-def]
) -> None:
    seen = 0
    for r, e, x in _results(cohort, "inr"):
        if not any(m.drug == "warfarin" for m in r.taking(e.collected.date())):
            # Off warfarin an INR is one of a coagulation profile, with the usual interval.
            assert "COAG" in {p.code for p in e.panels}, r.person.id
            assert (x.reference_low, x.reference_high) == ANALYTES["inr"].interval(
                r.person.sex, r.person.recorded_age_on(e.collected.date())
            )
            continue
        assert x.reference_low is None and x.reference_high is None
        assert x.flag == ("HH" if x.value >= 8.0 else "N")
        segments = encode_episode(r, e).split("\r")
        obx = next(s for s in segments if s.startswith("OBX|") and "^INR^" in s).split("|")
        assert obx[7] == "" and obx[8] == ""
        seen += 1
    assert seen > 50
    # Off warfarin the usual interval stands.
    assert ANALYTES["inr"].flag(1.5, "female") == "H"


def test_hba1c_in_mmol_mol_is_sent_under_its_spia_loinc_code(cohort) -> None:  # type: ignore[no-untyped-def]
    assert LOINC["hba1c_ifcc"] == "59261-8" and LOINC["hba1c_ngsp"] == "4548-4"
    assert not LOCAL_CODES
    r, e, _ = next(_results(cohort, "hba1c_ifcc"))
    message = encode_episode(r, e)
    assert "|59261-8^HbA1c (IFCC)^LN|" in message and "HBA1CIFCC" not in message


def test_ldl_equations() -> None:
    # Friedewald: 5.0 - 1.2 - 1.5/2.2.
    assert ldl_friedewald(5.0, 1.2, 1.5) == pytest.approx(3.12, abs=0.005)
    # Sampson-NIH agrees closely at ordinary values, and reads higher than Friedewald when
    # LDL is low and triglycerides are high (Sampson et al., JAMA Cardiol 2020).
    assert ldl_sampson(5.0, 1.2, 1.5) == pytest.approx(ldl_friedewald(5.0, 1.2, 1.5), abs=0.1)
    assert ldl_sampson(3.6, 1.0, 4.0) > ldl_friedewald(3.6, 1.0, 4.0) + 0.3
    # In mg/dL, by hand from the published equation: TC 200, HDL 50, TG 150 gives
    # 210.97 - 51.49 - (17.52 + 10.51 - 1.40) - 9.44 = 123.4, where Friedewald gives 120.
    in_mg_dl = ldl_sampson(200 / 38.67, 50 / 38.67, 150 / 88.57) * 38.67
    assert in_mg_dl == pytest.approx(123.4, abs=0.1)
    assert LDL_MAX_TRIGLYCERIDES == {"friedewald": 4.5, "sampson": 9.0}


def test_the_laboratory_can_report_ldl_by_sampson(monkeypatch: pytest.MonkeyPatch) -> None:
    assert parameters()["laboratory"]["ldl_equation"] == "friedewald"
    changed = {**parameters(), "laboratory": {"ldl_equation": "sampson"}}
    monkeypatch.setattr(monitoring, "parameters", lambda: changed)
    reported = high_tg = 0
    for i in range(1, 400):
        record, _ = draw_patient(replace(SPEC, patients=400), i)
        for e in record.episodes:
            for p in e.panels:
                if p.code != "LIPIDS":
                    continue
                res = {x.analyte: x.value for x in p.results}
                tc, hdl, tg = res["cholesterol"], res["hdl"], res["triglycerides"]
                assert ("ldl" in res) == (tg <= 9.0)
                if "ldl" in res:
                    reported += 1
                    high_tg += tg > 4.5
                    assert res["ldl"] == pytest.approx(max(0.3, ldl_sampson(tc, hdl, tg)), abs=0.2)
    assert reported > 100 and high_tg > 0


def test_no_egfr_is_reported_before_18(cohort) -> None:  # type: ignore[no-untyped-def]
    """Issue 57: Australian laboratories report an eGFR for adults only (Australasian
    Creatinine Consensus Working Group; Johnson et al., Med J Aust 2012;197:224-5). A patient
    whose history began before 18 has renal panels then: the creatinine without the eGFR.
    From the 18th birthday every renal panel has one."""
    young = adult = 0
    for r, e, _ in _results(cohort, "creatinine"):
        analytes = {x.analyte for p in e.panels for x in p.results}
        if r.person.recorded_age_on(e.collected.date()) < 18:
            young += 1
            assert "egfr" not in analytes
        else:
            adult += 1
            assert "egfr" in analytes
    assert young >= 50 and adult > 1000


def test_the_age_for_an_egfr_is_the_recorded_one() -> None:
    """The age 18 goes by the practice's recorded date of birth, the age the eGFR is
    calculated with (issue 45), not by the day the person was born."""
    record, baseline = draw_patient(SPEC, 1)
    day = date(2024, 6, 1)

    def reported(recorded: date, born: date, precision: str) -> set[str]:
        person = replace(
            record.person, birth_date=recorded, birth_precision=precision, true_birth_date=born
        )
        results = measure(
            replace(record, person=person),
            baseline,
            day - timedelta(days=365),
            day,
            ("creatinine", "egfr"),
            {},
            random.Random(0),
        )
        return {x.analyte for x in results}

    # Known to the year only: recorded as 1 January 2006, 18 on the day; born in September, 17.
    assert "egfr" in reported(date(2006, 1, 1), date(2006, 9, 1), "year")
    # A default day: recorded as 1 September 2006, 17 on the day; born in January, 18.
    assert "egfr" not in reported(date(2006, 9, 1), date(2006, 1, 1), "default")
