"""The imaging reports a child's acute illness brings: a chest X-ray, and an X-ray of an injured
ankle or wrist.

What a film finds is decided before it is rendered (acute_tests.py draws one of
[[tests.<kind>.findings]] in acute.toml), so that the notes can follow it: the report here only
says it. No incidental finding is planted in a child's film (reports.py plants them in an
adult's). The wording is illustrative and for clinical review; no priority band is generated.
"""

from __future__ import annotations

import random
from datetime import date
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.rendering import _planted_facts
from synthetichealthdata.cohort.reports import _imaging

LIMBS = {
    # site: (the sender's code for the request in hl7_codes.IMAGING_SERVICES, the views taken)
    "ankle": ("XRANKLE", "AP, mortise and lateral views."),
    "wrist": ("XRWRIST", "PA and lateral views."),
}


def _stated(finding: dict[str, Any]) -> dict[str, Any]:
    """The facts of what the film found: `outcome` is the finding's key in acute.toml. A
    finding with a name of its own (`finding`: a fracture, a consolidation) is the report's
    actionable finding, stated in the conclusion; a normal film has none."""
    planted = []
    if "finding" in finding:
        planted.append(
            {
                "key": finding["key"],
                "finding": finding["finding"],
                "term": finding["term"],
                "actionable": True,
                "decoy": False,
                "placement": "conclusion",
            }
        )
    return {"outcome": finding["key"], **_planted_facts(planted)}


def chest_xray(
    record: PatientRecord,
    rng: random.Random,
    zone: ZoneInfo,
    day: date,
    number: int,
    test: dict[str, Any],
    finding: dict[str, Any],
) -> Document:
    """A child's chest X-ray, reported on `day`. `test` is [tests.chest_xray] of acute.toml and
    `finding` the one of its findings that the film shows."""
    lines = [
        "CHEST X-RAY",
        f"Clinical history: {test['history']}",
        "Technique: Frontal view.",
        "Findings:",
        finding["lungs"],
        "No pleural effusion or pneumothorax.",
        "Heart size is normal.",
        "Conclusion:",
        finding["conclusion"],
    ]
    facts = {
        "modality": "XR",
        "section": "RAD",
        "procedure": "CXR",
        "indication": "pneumonia",
        **_stated(finding),
    }
    return _imaging(record, rng, zone, day, number, "Chest X-ray", lines, facts)


def limb_xray(
    record: PatientRecord,
    rng: random.Random,
    zone: ZoneInfo,
    day: date,
    number: int,
    site: str,
    test: dict[str, Any],
    finding: dict[str, Any],
) -> Document:
    """An X-ray of a child's injured `site` (a key of LIMBS), reported on `day`. `test` is
    [tests.<site>_xray] of acute.toml and `finding` the one of its findings the film shows. The
    side is drawn here: the notes of the visit do not state one."""
    side = rng.choice(("left", "right"))
    procedure, views = LIMBS[site]
    lines = [
        f"X-RAY {side.upper()} {site.upper()}",
        f"Clinical history: {test['history']}",
        f"Technique: {views}",
        "Findings:",
        finding["bones"],
        "Conclusion:",
        finding["conclusion"],
    ]
    facts = {
        "modality": "XR",
        "section": "RAD",
        "procedure": procedure,
        "side": side,
        **_stated(finding),
    }
    return _imaging(record, rng, zone, day, number, f"X-ray {side} {site}", lines, facts)
