"""Every LOINC code the cohort sends, checked against a local LOINC release.

LOINC is not distributed with the project (docs/refdata.md), so this runs only where a
release zip from loinc.org sits under seed_data/LOINC/ (git ignores it), and is skipped in CI.
"""

from __future__ import annotations

import csv
import io
import zipfile
from pathlib import Path

import pytest

from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.hl7_codes import COMMENT_LOINC, LOINC, REF_CODES

RELEASES = sorted((Path(__file__).parents[1] / "seed_data" / "LOINC").glob("**/Loinc_*.zip"))
pytestmark = pytest.mark.skipif(not RELEASES, reason="no LOINC release in seed_data/LOINC/")

# The LOINC property a result in each unit can have. A code fixes the kind of quantity, not
# the unit: g/L under a code whose example unit is g/dL is right.
PROPERTIES = {
    "mmol/L": {"SCnc"},
    "umol/L": {"SCnc"},
    "nmol/L": {"SCnc"},
    "pmol/L": {"SCnc"},
    "g/L": {"MCnc"},
    "mg/L": {"MCnc"},
    "ug/L": {"MCnc"},
    "U/L": {"CCnc"},
    "m[IU]/L": {"ACnc"},
    "10*9/L": {"NCnc"},
    "%": {"MFr", "SFr"},
    "mmol/mol": {"SFr"},
    "mg/mmol": {"Ratio", "MRto"},
    "U/mL": {"ACnc"},
    "[IU]/mL": {"ACnc"},
    "{INR}": {"RelTime"},
    "s": {"Time"},
    "mL/min/{1.73_m2}": {"ArVRat"},
}

# What each analyte is, in plain chemistry names of our own (US spelling, as LOINC writes them),
# so that no LOINC text is copied here. A code's component and method must name its analyte, and
# name it more specifically than any other analyte: cholesterol under the HDL code fails. The
# method is read too because the clotting times share one component.
WORDS = {
    "potassium": ("potassium",),
    "sodium": ("sodium",),
    "creatinine": ("creatinine",),
    "haemoglobin": ("hemoglobin",),
    "inr": ("coagulation", "tissue factor", "inr"),
    "pt": ("coagulation", "tissue factor"),
    "aptt": ("coagulation", "surface"),
    "fibrinogen": ("fibrinogen",),
    "neutrophils": ("neutrophils",),
    "platelets": ("platelets",),
    "white_cell_count": ("leukocytes",),
    "lymphocytes": ("lymphocytes",),
    "egfr": ("glomerular filtration rate",),
    "urea": ("urea",),
    "bilirubin": ("bilirubin",),
    "alp": ("alkaline phosphatase",),
    "ggt": ("glutamyl transferase",),
    "alt": ("alanine aminotransferase",),
    "ast": ("aspartate aminotransferase",),
    "albumin": ("albumin",),
    "cholesterol": ("cholesterol",),
    "triglycerides": ("triglyceride",),
    "hdl": ("cholesterol", "hdl"),
    "ldl": ("cholesterol", "ldl"),
    "hba1c_ngsp": ("hemoglobin a1c",),
    "hba1c_ifcc": ("hemoglobin a1c", "ifcc"),
    "uacr": ("albumin", "creatinine"),
    "tsh": ("thyrotropin",),
    "ft4": ("thyroxine", "free"),
    "ferritin": ("ferritin",),
    "iron": ("iron",),
    "transferrin": ("transferrin",),
    "transferrin_saturation": ("iron saturation",),
    "vitamin_d": ("calcidiol",),
    "b12": ("cobalamin",),
    "crp": ("c reactive protein",),
    "psa": ("prostate specific",),
    "ttg_iga": ("transglutaminase", "iga"),
    "iga": ("iga",),
    "c3": ("complement c3",),
    "c4": ("complement c4",),
    "asot": ("streptolysin o",),
    "anti_dnase_b": ("dnase b",),
    "anti_mpo": ("myeloperoxidase",),
    "anti_pr3": ("proteinase 3",),
    "anti_gbm": ("basement membrane",),
}


@pytest.fixture(scope="module")
def release() -> dict[str, dict[str, str]]:
    wanted = {*LOINC.values(), COMMENT_LOINC, *(code for code, _ in REF_CODES.values())}
    with zipfile.ZipFile(RELEASES[-1]) as z, z.open("LoincTable/Loinc.csv") as f:
        rows = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", newline=""))
        return {r["LOINC_NUM"]: r for r in rows if r["LOINC_NUM"] in wanted}


def test_every_code_sent_is_in_the_release_and_active(release) -> None:  # type: ignore[no-untyped-def]
    sent = {**LOINC, "comment": COMMENT_LOINC, **{k: c for k, (c, _) in REF_CODES.items()}}
    missing = {k: c for k, c in sent.items() if c not in release}
    assert not missing, f"not in {RELEASES[-1].name}: {missing}"
    inactive = {c: release[c]["STATUS"] for c in sent.values() if release[c]["STATUS"] != "ACTIVE"}
    assert not inactive, f"replace (see MapTo.csv): {inactive}"


def test_every_analyte_code_measures_what_its_unit_measures(release) -> None:  # type: ignore[no-untyped-def]
    for analyte, code in LOINC.items():
        row, unit = release[code], ANALYTES[analyte].unit
        assert row["SCALE_TYP"] == "Qn", (analyte, code, row["SCALE_TYP"])
        assert row["PROPERTY"] in PROPERTIES[unit], (analyte, code, unit, row["PROPERTY"])


def test_every_analyte_code_is_for_that_analyte(release) -> None:  # type: ignore[no-untyped-def]
    assert set(WORDS) == set(LOINC), "give each new analyte its words in WORDS"
    assert len(set(LOINC.values())) == len(LOINC), "two analytes share a code"
    for analyte, code in LOINC.items():
        named_by = f"{release[code]['COMPONENT']} {release[code]['METHOD_TYP']}".lower()
        named = {a for a, words in WORDS.items() if all(w in named_by for w in words)}
        assert analyte in named, (analyte, code, "neither component nor method names it")
        detail = sum(map(len, WORDS[analyte]))
        rivals = [a for a in named - {analyte} if sum(map(len, WORDS[a])) >= detail]
        assert not rivals, (analyte, code, "is at least as much a code for", rivals)
        # Every result is on blood, serum or plasma except the urine albumin/creatinine ratio.
        urine = release[code]["SYSTEM"] == "Urine"
        assert urine == (analyte == "uacr"), (analyte, code, release[code]["SYSTEM"])
        # A clotting test is done on platelet poor plasma.
        if analyte in ("pt", "inr", "aptt", "fibrinogen"):
            assert release[code]["SYSTEM"] == "PPP", (analyte, code, release[code]["SYSTEM"])
