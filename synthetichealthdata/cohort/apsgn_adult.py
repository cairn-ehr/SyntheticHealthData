"""An adult of a remote community who had post-streptococcal glomerulonephritis as a child.

`with_history` gives one in twenty of the community's Aboriginal and Torres Strait Islander adults
a line of the problem list, and draws their usual urine albumin/creatinine ratio (ACR) again: years
later it is raised in a third of them. Nothing else changes, as the one study with a comparison
group found no difference in blood pressure, creatinine or kidney function.

These adults have the ACR once a year (monitoring.py): Kidney Health Australia's handbook (5th
edition, 2024, p15) and the Kimberley's guideline (April 2025) ask for it in every Aboriginal and
Torres Strait Islander adult. The others of the community wait for the part that brings albuminuria
with a normal eGFR (ruled 2026-12-19).

The figures are [adult] of data/apsgn.toml, with their sources; the design is
docs/superpowers/specs/2026-12-23-apsgn-design.md.
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from typing import TYPE_CHECKING, Any

from synthetichealthdata.cohort.model import ConditionEntry, PatientRecord

if TYPE_CHECKING:  # physiology.py is only needed for the type
    from synthetichealthdata.cohort.physiology import Baseline

CONCEPT = "apsgn_in_childhood"
"""The concept key of the problem list's line. Not the child's `apsgn`: that is the illness
itself, and this one is past history."""


def usual_uacr(rng: random.Random, table: list[list[float]]) -> float:
    """A usual ACR in mg/mmol from `table`, rows of [share, from, to], or 0.0 for the rest, who
    have no raised one. Within a row every doubling is as likely as another. Both numbers are
    always drawn."""
    among, place = rng.random(), rng.random()
    for share, low, high in table:
        if among < share:
            return float(low * (high / low) ** place)
        among -= share
    return 0.0


def with_history(
    rng: random.Random, record: PatientRecord, baseline: Baseline, cfg: dict[str, Any]
) -> tuple[PatientRecord, Baseline]:
    """The record and the usual values of an adult who may have had the illness as a child.
    `cfg` is apsgn.toml. Unchanged for the 19 in 20 who did not.

    The ACR is the higher of the one drawn here and the one the patient has already, from
    diabetes or kidney disease: the history never lowers it.
    """
    adult = cfg["adult"]
    if rng.random() >= adult["share"]:
        return record, baseline
    ages = cfg["rate"]["ages"]
    low, high, _ = rng.choices(ages, [share for _, _, share in ages])[0]
    born: date = record.person.true_birth_date or record.person.birth_date
    had = born + timedelta(days=int(rng.uniform(low, high) * 365.25))
    entry = ConditionEntry(CONCEPT, adult["label"], None, had)
    conditions = sorted((*record.conditions, entry), key=lambda c: (c.onset, c.concept))
    chemistry = baseline.chemistry
    assert chemistry is not None  # every adult's is drawn (simulate.draw_patient)
    raised = max(chemistry.uacr, usual_uacr(rng, adult["uacr"]))
    return (
        replace(record, conditions=tuple(conditions)),
        replace(baseline, chemistry=replace(chemistry, uacr=raised)),
    )
