"""A child's chest and limb X-rays (cohort/child_reports.py), and a child's urine culture: each
report says what its finding of acute.toml says, and is sent in the feed."""

from __future__ import annotations

import random
from datetime import date
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.child_reports import LIMBS, chest_xray, limb_xray
from synthetichealthdata.cohort.children import draw_child
from synthetichealthdata.cohort.hl7 import encode_imaging
from synthetichealthdata.cohort.hl7_codes import IMAGING_SERVICES
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.reports import urine_culture
from synthetichealthdata.cohort.spec import CohortSpec

TESTS = childdata.acute()["tests"]
ZONE = ZoneInfo("Australia/Sydney")
DAY = date(2025, 5, 6)


@pytest.fixture(scope="module")
def child() -> PatientRecord:
    return draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), 1)


def _sent(record: PatientRecord, document) -> None:  # type: ignore[no-untyped-def]
    """The report goes into the feed under its request's code, in both profiles."""
    assert document.facts["procedure"] in IMAGING_SERVICES
    for strict in (False, True):
        obr = next(
            s for s in encode_imaging(record, document, strict).split("\r") if s[:4] == "OBR|"
        )
        assert obr.split("|")[4].split("^")[0] == document.facts["procedure"]
        assert obr.split("|")[24] == document.facts["section"]


@pytest.mark.parametrize("finding", TESTS["chest_xray"]["findings"], ids=lambda f: f["key"])
def test_a_chest_xray_says_what_it_found(child: PatientRecord, finding) -> None:  # type: ignore[no-untyped-def]
    d = chest_xray(child, random.Random(1), ZONE, DAY, 1, TESTS["chest_xray"], finding)
    assert d.kind == "imaging_report" and d.recipient == child.gp and d.written.date() == DAY
    assert finding["lungs"] in d.text and d.text.split("Conclusion:\n")[1].startswith(
        finding["conclusion"]
    )
    assert (d.facts["procedure"], d.facts["section"], d.facts["modality"]) == ("CXR", "RAD", "XR")
    assert d.facts["outcome"] == finding["key"]
    # A consolidation is the report's actionable finding; a film without one has none.
    consolidated = finding["key"].startswith("consolidation")
    assert (d.facts["incidental"] is not None) == consolidated
    assert [f["key"] for f in d.facts["findings"]] == ([finding["key"]] if consolidated else [])
    _sent(child, d)


@pytest.mark.parametrize(
    "site,finding",
    [(site, f) for site in LIMBS for f in TESTS[f"{site}_xray"]["findings"]],
    ids=lambda v: v if isinstance(v, str) else v["key"],
)
def test_a_limb_xray_says_what_it_found(child: PatientRecord, site: str, finding) -> None:  # type: ignore[no-untyped-def]
    d = limb_xray(child, random.Random(2), ZONE, DAY, 3, site, TESTS[f"{site}_xray"], finding)
    side = d.facts["side"]
    assert side in ("left", "right") and d.title == f"X-ray {side} {site}"
    assert d.text.startswith(f"X-RAY {side.upper()} {site.upper()}\n")
    assert finding["bones"] in d.text and finding["conclusion"] in d.text
    assert d.id == f"{child.person.id}-IMG-3" and d.facts["outcome"] == finding["key"]
    fracture = "fracture" in finding["key"] and finding["key"] != "no_fracture"
    assert (d.facts["incidental"] is not None) == fracture
    if fracture:
        assert d.facts["incidental"]["finding"] == finding["finding"]
    _sent(child, d)


def test_both_sides_are_drawn(child: PatientRecord) -> None:
    finding = TESTS["ankle_xray"]["findings"][0]
    sides = {
        limb_xray(
            child, random.Random(s), ZONE, DAY, 1, "ankle", TESTS["ankle_xray"], finding
        ).facts["side"]
        for s in range(20)
    }
    assert sides == {"left", "right"}


@pytest.mark.parametrize("finding", TESTS["urine_culture"]["findings"], ids=lambda f: f["key"])
def test_a_childs_urine_culture_is_rendered_from_its_finding(child: PatientRecord, finding) -> None:  # type: ignore[no-untyped-def]
    """The adult's renderer, given the one finding already drawn, the specimen and the notes."""
    d = urine_culture(
        child, random.Random(3), ZONE, DAY, 2, {"results": [finding]}, "Clean catch urine",
        TESTS["urine_culture"]["notes"],
    )  # fmt: skip
    assert "Specimen: Clean catch urine. Collected 06/05/2025." in d.text
    assert f"Clinical notes: {TESTS['urine_culture']['notes']}" in d.text
    assert f"Culture: {finding['culture']}" in d.text and d.facts["outcome"] == finding["key"]
    assert d.facts["organism"] == finding.get("organism")
    assert (d.facts["incidental"] is not None) == ("organism" in finding)
    assert d.author.practice == child.laboratory
    _sent(child, d)


def test_an_adults_urine_culture_reads_as_before(child: PatientRecord) -> None:
    finding = TESTS["urine_culture"]["findings"][0]
    d = urine_culture(child, random.Random(3), ZONE, DAY, 2, {"results": [finding]})
    assert "Specimen: Midstream urine. Collected" in d.text
    assert "Clinical notes: Dysuria and frequency." in d.text
