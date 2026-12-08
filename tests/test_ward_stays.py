"""The ward's stays (cohort/ward_stays.py, data/ward.toml): the rate of admission of each
presentation, the course the ward gives and the hours it takes. The design is
docs/superpowers/specs/2026-12-08-children-admissions-design.md, "The rate" and "The stay".
"""

from __future__ import annotations

import random
from collections import Counter
from typing import Any

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.ed_visits import presentation_rate
from synthetichealthdata.cohort.ward_stays import admission_rate, draw_course, stay_hours

ED = childdata.ed()
WARD = childdata.ward()
CONDITIONS = childdata.conditions()
PRESENTATIONS = WARD["presentations"]
# The lists of wording a summary draws one of, by one index for all; see the header of ward.toml.
WORDING = ("course", "investigations", "diagnosis", "recommendations", "information")
SEXES = ("male", "female")


def _years_open(p: dict[str, Any]) -> range:
    """The years of age a presentation's span touches: [0, 18) if it has none."""
    if "days" in p:
        low, high = (d / 365.25 for d in p["days"])
    else:
        low, high = (m / 12 for m in p.get("months", [0, 216]))
    return range(int(low), int(-(-high // 1)))


def test_admission_rate_is_the_complement_of_home() -> None:
    """For a presentation of ed.toml the ward admits at the rate the department does not send
    home: the department's rate of going home x (1 - home) / home ("The rate")."""
    shared = [key for key in PRESENTATIONS if key in ED["presentations"]]
    assert len(shared) == 9
    for key in shared:
        home = ED["presentations"][key]["home"]
        for years in _years_open(ED["presentations"][key]):
            for sex in SEXES:
                admitted = admission_rate(key, years, sex, ED, WARD, CONDITIONS)
                went_home = presentation_rate(key, years, sex, ED, CONDITIONS)
                assert admitted * home == pytest.approx(went_home * (1 - home)), (key, years)
                assert admitted > 0 or went_home == 0, (key, years)


def test_the_newborn_is_always_admitted_and_never_sent_home() -> None:
    """Every febrile infant of 28 days or under is admitted (admission notes, section 3): the
    newborn's fever, in two presentations split at RCH's 22 days, is ward.toml's alone, 4c never
    draws it, and it comes only in the first year."""
    spans = {"newborn_fever": [0, 22], "newborn_fever_late": [22, 29]}
    for key, days in spans.items():
        assert key not in ED["presentations"]
        newborn = PRESENTATIONS[key]
        assert newborn["home"] == 0
        assert newborn["days"] == days
        for sex in SEXES:
            assert admission_rate(key, 0, sex, ED, WARD, CONDITIONS) > 0
            for years in range(1, 18):
                assert admission_rate(key, years, sex, ED, WARD, CONDITIONS) == 0
    # The two share FIDO's 0.3 by days of age.
    weights = sum(PRESENTATIONS[key]["weights"]["0-4"] for key in spans)
    assert weights == pytest.approx(0.3)


def test_the_infant_not_settling_comes_only_from_the_review() -> None:
    """Route 4 alone brings the infant whose pneumonia is not settling: it has no rate."""
    assert "pneumonia_not_settling" not in ED["presentations"]
    assert "weights" not in PRESENTATIONS["pneumonia_not_settling"]
    # Amoxicillin to 7 days in all, counting the GP's doses at home ("The stay").
    amoxicillin = PRESENTATIONS["pneumonia_not_settling"]["courses"]["intravenous"]["continues"]
    assert (amoxicillin["total_days"], amoxicillin["counting_home"]) == (7, True)
    for years in (0, 5):
        rate = admission_rate("pneumonia_not_settling", years, "male", ED, WARD, CONDITIONS)
        assert rate == 0


def test_every_course_share_sums_to_one_and_every_wording_list_is_even() -> None:
    """One index is drawn per stay: within a course every list of wording has the same length N
    or length 1 (as ed_summaries.alternatives), and so do the history and the GP's note it is
    read with (ed.toml's, or the presentation's own). An alternative of `recommendations` is a
    list of rows [who acts, what]. "{iv}" is the only placeholder, in every course line of a
    course with `iv` and in no other line."""
    assert len(PRESENTATIONS) == 12
    for key, p in PRESENTATIONS.items():
        courses = p["courses"]
        assert sum(c["share"] for c in courses.values()) == pytest.approx(1), key
        told = ED["presentations"].get(key, p)
        notes = [told["history"], *told.get("gp", {}).values()]
        for name, c in courses.items():
            lists = [c[w] for w in WORDING]
            assert len({len(w) for w in lists + notes} - {1}) <= 1, (key, name)
            for rows in c["recommendations"]:
                assert rows and all(who in ("GP", "Hospital team") for who, _ in rows), key
            lists[WORDING.index("recommendations")] = [
                what for rows in c["recommendations"] for _, what in rows
            ]
            for line in (line for w in lists for line in w):
                assert isinstance(line, str) and line, (key, name)
                assert "{" not in line.replace("{iv}", ""), (key, name, line)
            for line in (line for w in lists[1:] for line in w):
                assert "{iv}" not in line, (key, name, line)
            assert all(("{iv}" in line) == ("iv" in c) for line in c["course"]), (key, name)


def test_every_continued_drug_is_an_acute_medicine() -> None:
    """A medicine the ward sends home joins the medicine list as acute.toml's does, so its drug
    must be one acute.toml writes; an intravenous drug is text only."""
    medicines = childdata.acute()["medicines"]
    regimen = {"drug", "mg_per_kg", "max_mg", "times", "total_days"}
    for key, p in PRESENTATIONS.items():
        for name, c in p["courses"].items():
            if "continues" in c:
                assert set(c["continues"]) - {"young", "counting_home"} == regimen, (key, name)
                assert c["continues"]["drug"] in medicines, (key, name)
                if "young" in c["continues"]:
                    young = c["continues"]["young"]
                    assert set(young) == {"below_months", "mg_per_kg", "max_mg", "times"}
            for drug in c.get("iv", []):
                assert drug["drug"] not in medicines, (key, name)


def test_stay_hours_stay_in_their_rows() -> None:
    rng = random.Random(4)
    for key, p in PRESENTATIONS.items():
        for name, c in p["courses"].items():
            rows = c["stay_hours"]
            assert sum(share for _, _, share in rows) == pytest.approx(1), (key, name)
            assert all(0 < low < high for low, high, _ in rows), (key, name)
            low, high = min(r[0] for r in rows), max(r[1] for r in rows)
            for _ in range(200):
                assert low <= stay_hours(rng, c) <= high, (key, name)


def test_draw_course_draws_by_share() -> None:
    rng = random.Random(7)
    p = PRESENTATIONS["infant_fever"]
    drawn = Counter(draw_course(rng, p) for _ in range(4000))
    assert set(drawn) == set(p["courses"])
    for name, c in p["courses"].items():
        assert drawn[name] / 4000 == pytest.approx(c["share"], abs=0.03), name
