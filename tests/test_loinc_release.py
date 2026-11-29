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

from synthetichealthdata.cohort.hl7 import COMMENT_LOINC, LOINC, REF_CODES
from synthetichealthdata.cohort.physiology import ANALYTES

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
    "{INR}": {"RelTime"},
    "mL/min/{1.73_m2}": {"ArVRat"},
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
