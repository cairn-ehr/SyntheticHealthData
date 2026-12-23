"""The parameters of a child's type 1 diabetes care (data/diabetes.toml), the intervals of the
complications screen by age, and thyroxine. The research is "research_notes/Children, November
2026/diabetes_screening.md" and "diabetes_care_routes.md"."""

from __future__ import annotations

import re
from datetime import date
from importlib.resources import files

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.condition_notes import _medicine
from synthetichealthdata.cohort.hl7_codes import LOINC
from synthetichealthdata.cohort.medicines import moiety_of
from synthetichealthdata.cohort.panels import PANELS

CITED = re.compile(r"judgement|knob|section \d|doi:|https?://", re.I)
ASSIGNMENT = re.compile(r"^[A-Za-z_][\w\-\"]*\s*=")


def _uncited(text: str) -> list[str]:
    """The `key = value` lines whose block (the run of keys, or the table, they sit in) has no
    comment above it naming a notes section, a DOI, a URL, `judgement` or `knob`."""
    lines = text.splitlines()
    cited: list[bool] = []  # per line: the comment run that covers it names a source
    bad: list[str] = []
    for i, line in enumerate(lines):
        s = line.strip()
        prev = lines[i - 1].strip() if i else ""
        if s.startswith("#"):
            run = prev.startswith("#") and cited[i - 1]
            cited.append(run or bool(CITED.search(s)))
        elif ASSIGNMENT.match(s):
            if prev.startswith("#") or ASSIGNMENT.match(prev) or prev.startswith("["):
                cited.append(cited[i - 1])  # a header repeats the run above it, see below
            else:
                cited.append(False)
            if not cited[i]:
                bad.append(s)
        elif s.startswith("["):
            cited.append(prev.startswith("#") and cited[i - 1])
        else:
            cited.append(False)
    return bad


def test_the_helper_sees_an_uncited_value() -> None:
    assert _uncited("# a thing\nx = 1\n") == ["x = 1"]
    assert _uncited("# a judgement\nx = 1\ny = 2\n\n[t]\nz = 3\n") == ["z = 3"]
    assert _uncited("# knob\n[t]\nz = 3\nw = 4\n") == []
    assert _uncited("# diabetes_screening.md, section 3\n[t]\n# x\nz = 3\n") == ["z = 3"]


def test_routes_sum_to_one() -> None:
    assert sum(childdata.diabetes()["routes"].values()) == pytest.approx(1)


def test_every_value_is_cited_or_marked() -> None:
    text = files("synthetichealthdata.data").joinpath("diabetes.toml").read_text("utf-8")
    assert _uncited(text) == []


# (analyte, an age in years, interval for both sexes): SA Pathology PUB-0816 v5 (notes 4.1)
BANDS = [
    ("tsh", 0.1, (1.0, 12.5)),
    ("tsh", 0.5, (0.8, 7.3)),
    ("tsh", 3, (0.8, 6.6)),
    ("tsh", 7, (0.8, 6.0)),
    ("tsh", 12, (0.7, 5.8)),
    ("tsh", 16, (0.6, 5.4)),
    ("ft4", 0.1, (12, 27)),
    ("ft4", 0.5, (12, 22)),
    ("ft4", 3, (11, 20)),
    ("ft4", 16, (11, 20)),
    ("cholesterol", 0.5, (None, 4.5)),
    ("cholesterol", 16, (None, 4.5)),
    ("triglycerides", 0.5, (None, 1.7)),
    ("triglycerides", 16, (None, 1.7)),
    ("hdl", 0.5, (0.1, 1.3)),
    ("hdl", 1.5, (0.5, 2.0)),
    ("hdl", 3, (1.0, 1.9)),
    ("hdl", 16, (1.0, 1.9)),
    ("ldl", 0.5, (0.3, 0.9)),
    ("ldl", 1.5, (0.7, 3.7)),
    ("ldl", 3, (None, 2.9)),
    ("ldl", 16, (None, 2.9)),
]


@pytest.mark.parametrize(("key", "age", "interval"), BANDS)
def test_child_intervals_by_age(key: str, age: float, interval: tuple) -> None:  # type: ignore[type-arg]
    assert ANALYTES[key].interval("female", age) == interval
    assert ANALYTES[key].interval("male", age) == interval


def test_acr_interval_is_by_sex_and_age() -> None:
    a = ANALYTES["uacr"]
    assert (a.interval("male", 8), a.interval("female", 8)) == ((None, 2.9), (None, 3.3))
    assert (a.interval("male", 15), a.interval("female", 15)) == ((None, 2.4), (None, 3.4))


def test_adult_intervals_are_as_they_were() -> None:
    expected = {
        "tsh": ((0.4, 4.0), (0.4, 4.0)),
        "ft4": ((10, 20), (10, 20)),
        "cholesterol": ((None, 5.5), (None, 5.5)),
        "triglycerides": ((None, 2.0), (None, 2.0)),
        "hdl": ((1.2, None), (1.0, None)),
        "ldl": ((None, 3.0), (None, 3.0)),
        "uacr": ((None, 3.5), (None, 2.5)),
    }
    for key, (female, male) in expected.items():
        for age in (None, 18, 40, 90):
            assert (ANALYTES[key].interval("female", age), ANALYTES[key].interval("male", age)) == (
                female,
                male,
            ), (key, age)


def test_coeliac_serology_has_the_adult_interval_at_every_age() -> None:
    for key in ("ttg_iga", "iga"):
        assert not ANALYTES[key].by_age
        assert ANALYTES[key].interval("female", 10) == ANALYTES[key].interval("male")


def test_coeliac_panel() -> None:
    assert PANELS["COELIAC"] == ("Coeliac serology", "CH", ("ttg_iga", "iga"))
    assert {"ttg_iga", "iga"} <= set(LOINC) and {"ttg_iga", "iga"} <= set(ANALYTES)


def test_levothyroxine_entry() -> None:
    cfg = childdata.conditions()
    assert moiety_of("levothyroxine")  # the drug is coded
    day = date(2025, 3, 3)
    young, older = (_medicine("levothyroxine", day, True, cfg, s) for s in (0, 1))
    assert (young.pbs_code, older.pbs_code) == ("2174K", "2174K")
    assert young.form == older.form == "Tablet 50 microgram"
    assert (young.directions, older.directions) == (
        "half a 50 microgram tablet in the morning",
        "1 tablet in the morning",
    )
    # The strength is the daily dose, so every line states it.
    assert (young.strength, older.strength) == ("25 microgram", "50 microgram")
    assert young.line == "levothyroxine 25 microgram half a 50 microgram tablet in the morning"
    assert young.drugref and young.drugref == older.drugref
    assert childdata.diabetes()["thyroxine"]["from_age"] == 5


def test_diabetes_notes_name_no_hospital() -> None:
    notes = childdata.conditions()["notes"]["type_1_diabetes"]
    for kind in notes.values():
        for variants in kind.values():
            assert not any("hospital's" in v for v in variants)
