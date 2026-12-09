"""The ADHD medicines' dose ladders (child_conditions.toml): each rises from the product
information's starting dose, and `_medicine` writes the entry at a step."""

from __future__ import annotations

import re
from datetime import date
from itertools import pairwise

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.condition_notes import _medicine

CFG = childdata.conditions()
ADHD = ("methylphenidate", "lisdexamfetamine", "dexamfetamine", "atomoxetine")
# The daily dose at step 1 and at the top of the ladder, each from the product information
# (research_notes/Children, November 2026/adhd_doses.md), except dexamfetamine's top: 20 mg, the
# cap child_conditions.toml marks a judgement below the PI's 40 mg. Atomoxetine's step 1 is its
# smallest capsule.
START_MAX = {
    "methylphenidate": (18, 54),
    "lisdexamfetamine": (20, 70),
    "dexamfetamine": (2.5, 20),
    "atomoxetine": (10, 100),
}


@pytest.mark.parametrize("key", ADHD)
def test_every_adhd_medicine_has_a_ladder_rising_from_its_starting_dose(key: str) -> None:
    """`mg` strictly increases, from the product information's start to its top."""
    doses = [s["mg"] for s in CFG["medicines"][key]["steps"]]
    start, top = START_MAX[key]
    assert (doses[0], doses[-1]) == (start, top)
    assert all(a < b for a, b in pairwise(doses))


@pytest.mark.parametrize("key", ADHD)
def test_every_step_has_a_pbs_item_and_a_form(key: str) -> None:
    """A step is an entry: form, strength, PBS item and directions, and the daily dose."""
    for step in CFG["medicines"][key]["steps"]:
        assert set(step) == {"form", "strength", "pbs", "directions", "mg"}
        assert re.fullmatch(r"\d{4,5}[A-Z]", step["pbs"])
        assert step["form"] and step["strength"] and step["directions"]


def test_atomoxetine_is_dosed_by_weight_to_its_maximum() -> None:
    """The Strattera product information's per-kilogram doses and its 100 mg ceiling."""
    m = CFG["medicines"]["atomoxetine"]
    assert (m["mg_per_kg"], m["max_mg_per_kg"], m["max_mg"]) == ([0.5, 1.2], 1.4, 100)
    assert (m["adult_kg"], m["adult_mg"]) == (70, [40, 80])


def test_a_step_becomes_a_medicine_entry() -> None:
    """`_medicine` writes the entry at `step` (0 by default, the lowest)."""
    day = date(2025, 1, 6)
    steps = CFG["medicines"]["methylphenidate"]["steps"]
    assert _medicine("methylphenidate", day, True, CFG).strength == steps[0]["strength"]
    second = _medicine("methylphenidate", day, True, CFG, 1)
    assert (second.strength, second.pbs_code, second.form) == (
        steps[1]["strength"], steps[1]["pbs"], steps[1]["form"],
    )  # fmt: skip
    # A medicine without steps is unchanged.
    assert _medicine("fluoxetine", day, True, CFG).strength


def test_a_step_of_a_medicine_without_steps_is_refused() -> None:
    with pytest.raises(ValueError, match="fluoxetine"):
        _medicine("fluoxetine", date(2025, 1, 6), True, CFG, 1)


def test_each_stimulant_has_its_ceiling_by_weight() -> None:
    """NSW Health, criteria for continuation prescribers, November 2026: doses over these a kg "are
    not required" for children and young people."""
    ceilings = {m: CFG["medicines"][m]["max_mg_per_kg"] for m in ADHD}
    assert ceilings == {
        "methylphenidate": 2, "lisdexamfetamine": 1, "dexamfetamine": 0.75, "atomoxetine": 1.4,
    }  # fmt: skip


def test_dexamfetamine_states_each_dose_in_mg() -> None:
    """The 5 mg of a dexamfetamine line is the tablet, cut in half for some doses: every dose
    states its mg in brackets, as an acute course's capsules do, and the doses add up to the
    step's daily dose (#88; the wording is the maintainer's choice). Each bracket is the mg of
    the tablets before it."""
    tablets = {"half a": 0.5, "1": 1, "1 and a half": 1.5, "2": 2}
    dose = re.compile(r"(half a|\d(?: and a half)?)(?: tablets?)? \((\d+(?:\.\d)?) mg\)")
    for step in CFG["medicines"]["dexamfetamine"]["steps"]:
        assert (step["form"], step["strength"]) == ("Tablet 5 mg", "5 mg")
        doses = [(tablets[n], float(mg)) for n, mg in dose.findall(step["directions"])]
        assert len(doses) == 1 + ("at midday" in step["directions"]), step["directions"]
        assert all(n * 5 == mg for n, mg in doses), step["directions"]
        assert sum(mg for _, mg in doses) == step["mg"], step["directions"]
