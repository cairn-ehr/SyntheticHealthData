"""The emergency department's visits (cohort/ed_visits.py, data/ed.toml): the rate of each
presentation for a child of an age and sex, and the toml every later step reads. The design is
docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md, "The rate" and
"Presentations".
"""

from __future__ import annotations

import re
from typing import Any

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.acute import BANDS, MONTH_DAYS
from synthetichealthdata.cohort.ed_summaries import alternatives, wording
from synthetichealthdata.cohort.ed_visits import (
    band_rate,
    given_mg,
    open_share,
    presentation_rate,
)

CFG = childdata.ed()
CONDITIONS = childdata.conditions()
PRESENTATIONS = CFG["presentations"]
REQUIRED = {
    "label", "kind", "weights", "home", "referred", "triage", "stay_hours", "febrile",
    "history", "findings", "investigations", "department", "diagnosis", "advice", "follow_up",
    "gp",
}  # fmt: skip
OPTIONAL = {
    "months", "days", "condition", "given", "continues", "department_young", "follow_up_course",
}  # fmt: skip
GP = {"history", "findings", "reason"}
# A `given` dose is by weight (mg_per_kg, at most max_mg) or by band (by_weight); either may
# have `from_years`, as may a `continues` regimen, which may have `young` (test_ward_rulings.py).
GIVEN = ({"drug", "mg_per_kg", "max_mg"}, {"drug", "by_weight"})
REGIMEN = {"share", "mg_per_kg", "max_mg", "times", "days"}
VISIT = {
    "arrival", "after_gp_hours", "childrens_hospital", "childrens", "general",
    "after_advice", "managed_days",
}  # fmt: skip
# The lists of wording a summary draws one of; see the header of ed.toml.
WORDING = (
    "history", "findings", "investigations", "department", "diagnosis", "advice", "follow_up",
)  # fmt: skip


def test_band_rate_matches_aihw() -> None:
    assert band_rate(2, "male", CFG) == CFG["rate"]["male"]["1-4"]
    assert band_rate(0, "female", CFG) == CFG["rate"]["female"]["under_1"]
    assert band_rate(4, "male", CFG) == CFG["rate"]["male"]["1-4"]
    assert band_rate(5, "male", CFG) == CFG["rate"]["male"]["5-9"]
    assert band_rate(17, "female", CFG) == CFG["rate"]["female"]["15-17"]


def test_under_5_rates_rebuild_the_aihw_0_4_rate() -> None:
    """Under 1 is a fifth of the 0-4 population: the two rates together are AIHW's 0-4 rate by
    sex, 645.3 and 534.6 per 1,000 (ED notes, section 1)."""
    for sex, aihw in (("male", 0.645), ("female", 0.535)):
        rate = CFG["rate"][sex]
        assert 0.2 * rate["under_1"] + 0.8 * rate["1-4"] == pytest.approx(aihw, abs=0.01)


def _open_in_year(p: dict[str, Any], years: int) -> float:
    """The fraction of a year of age a presentation's age span covers, months spread evenly."""
    if "days" in p:
        low, high = (d / MONTH_DAYS for d in p["days"])
    else:
        low, high = p.get("months", [0, 216])
    return max(0.0, min(high, 12 * years + 12) - max(low, 12 * years)) / 12


def _prevalence(p: dict[str, Any], band: str, sex: str) -> float:
    """The band's prevalence of the presentation's condition, 1 where it has none."""
    if "condition" not in p:
        return 1.0
    rows = CONDITIONS["conditions"][p["condition"]]["prevalence"][sex]
    first = int(band.split("-")[0])
    return float(next(value for start, _, value in rows if start == first))


def test_the_mix_is_kept_for_a_presentation_open_to_few() -> None:
    """Over the children of a band, each year of age alike, each presentation comes at its
    weight x home of the band's average rate, however few of them it is open to: an infant's
    fever, open to 2 months of 60, comes as often over 0-4 as its weight says, not more
    because the rate under 1 is the band's highest."""
    for band, low in BANDS:
        ages = range(low, low + 5 if low < 15 else 18)
        for sex in ("male", "female"):
            average = sum(band_rate(y, sex, CFG) for y in ages) / len(ages)
            for key, p in PRESENTATIONS.items():
                drawn = (
                    sum(
                        presentation_rate(key, y, sex, CFG, CONDITIONS) * _open_in_year(p, y)
                        for y in ages
                    )
                    / len(ages)
                    * _prevalence(p, band, sex)
                )
                wanted = average * p["weights"].get(band, 0.0) * p["home"] / 100
                assert drawn == pytest.approx(wanted, rel=0.01), (band, sex, key)


def test_asthma_is_open_to_children_with_asthma() -> None:
    assert open_share("asthma", "5-9", "male", CFG, CONDITIONS) == 0.131
    assert open_share("asthma", "15-17", "female", CFG, CONDITIONS) == 0.11


def test_a_span_is_its_share_of_the_band() -> None:
    """Bronchiolitis is open under 24 months, 24 of the 60 months of 0-4; a fever at 29 to 90
    days to about a thirtieth of them; and neither to an older band."""
    assert open_share("bronchiolitis", "0-4", "female", CFG, CONDITIONS) == pytest.approx(0.4)
    fever = open_share("infant_fever", "0-4", "male", CFG, CONDITIONS)
    assert fever == pytest.approx((91 - 29) / 30.4375 / 60)
    assert open_share("bronchiolitis", "5-9", "male", CFG, CONDITIONS) == 0.0
    assert presentation_rate("bronchiolitis", 6, "male", CFG, CONDITIONS) == 0.0


def test_every_presentation_is_complete() -> None:
    medicines = childdata.acute()["medicines"]
    bands = {band for band, _ in BANDS}
    assert len(PRESENTATIONS) == 17
    for key, p in PRESENTATIONS.items():
        assert set(p) >= REQUIRED, (key, REQUIRED - set(p))
        assert p["kind"] in ("illness", "injury"), key
        assert set(p["weights"]) <= bands, key
        assert not ("months" in p and "days" in p), key
        assert 0 < p["home"] <= 1 and 0 < p["referred"] < 1, key
        assert 0 <= p["febrile"] <= 1, key
        assert sum(share for _, share in p["triage"]) == pytest.approx(1), key
        assert {category for category, _ in p["triage"]} <= {1, 2, 3, 4, 5}, key
        low, high = p["stay_hours"]
        assert 0 < low <= high, key
        # Read in key order against the shares added up: past 1, a later drug is cut short.
        assert sum(r["share"] for r in p.get("continues", {}).values()) <= 1, key
        for drug, regimen in p.get("continues", {}).items():
            assert drug in medicines, (key, drug)
            assert set(regimen) - {"from_years", "young"} == REGIMEN, (key, drug)
        if "given" in p:
            assert set(p["given"]) - {"from_years"} in GIVEN, key
            kgs = [least for least, _ in p["given"].get("by_weight", [])]
            assert kgs == sorted(kgs), key
    asthma = PRESENTATIONS["asthma"]
    assert asthma["condition"] == "asthma"
    # RCH, Acute asthma: "Avoid steroids" at first under 6.
    assert asthma["given"]["from_years"] == 6
    assert asthma["continues"]["prednisolone"]["from_years"] == 6
    # Otitis media carries the antibiotic of the row it was split from; URTI none.
    assert "continues" not in PRESENTATIONS["urti"]
    assert "amoxicillin" in PRESENTATIONS["otitis_media"]["continues"]
    # The fever of an infant takes its weight from the viral illness of 0-4 (9 -> 8).
    assert PRESENTATIONS["viral"]["weights"]["0-4"] + PRESENTATIONS["infant_fever"]["weights"][
        "0-4"
    ] == pytest.approx(9)


def test_every_wording_list_draws_with_one_index() -> None:
    """One index is drawn per visit: every list of a presentation has the same length N or
    length 1, so that the site of a wound or the kind of a fracture is the same in every
    section. The only placeholder is {dose}, in every department line of a presentation with a
    `given` dose and in none without. A presentation whose dose may not be given (`from_years`,
    `by_weight`) has `department_young`, without it, for a child given none."""
    for key, p in PRESENTATIONS.items():
        young = p.get("department_young", [])
        lists = [p[name] for name in WORDING] + [p["gp"][name] for name in sorted(GP)]
        lists += [young] if young else []
        lists += [p["follow_up_course"]] if "follow_up_course" in p else []
        lengths = {len(w) for w in lists} - {1}
        assert len(lengths) <= 1, (key, [len(w) for w in lists])
        for line in (line for w in lists for line in w):
            assert isinstance(line, str) and line, key
            assert "{" not in line.replace("{dose}", ""), (key, line)
        for line in (line for w in lists if w is not p["department"] for line in w):
            assert "{dose}" not in line, (key, line)
        assert all(("{dose}" in line) == ("given" in p) for line in p["department"]), key
        withheld = "given" in p and bool({"from_years", "by_weight"} & set(p["given"]))
        assert ("department_young" in p) == withheld, key


def test_the_department_history_agrees_with_the_gp_note() -> None:
    """Route 2: the carer's account in the summary of a child the GP sent must not contradict the
    GP's referral note of the same day, at any index of the wording: on intake ("drinking well"
    where the GP wrote "not drinking") or on onset (a start "today", "since this morning" or
    "since last night" where the GP wrote "since yesterday" or a number of days)."""
    for key, p in PRESENTATIONS.items():
        for i in range(alternatives(p)):
            words = wording(p, i)
            gp = " ".join(v for k, v in words.items() if k.startswith("gp.")).lower()
            history = words["history"].lower()
            if "not drinking" in gp:
                assert "drinking well" not in history, (key, i)
            if re.search(r"since yesterday|\bdays\b", gp):
                assert not re.search(r"since this morning|since last night|\btoday\b", history), (
                    key, i,
                )  # fmt: skip


ADVISED = ("bronchiolitis", "croup", "asthma", "pneumonia")
"""The presentations a GP's safety net sends to the department (route 3)."""


def test_a_route_3_history_states_no_onset() -> None:
    """A child sent on the GP's advice was seen by the GP for this illness 1 to 3 days before, so
    the history of a presentation route 3 can bring states no onset (ed.toml's header)."""
    onset = re.compile(r"since|today|this morning|tonight|overnight|yesterday|\bdays?\b")
    # ed_visits.advised_visits reads route 3 from the advice's wording: an edit there moves it.
    acute = childdata.acute()["presentations"]
    named = {k for k, p in acute.items() if "emergency department" in p["advice"]}
    assert {{"asthma_flare": "asthma"}.get(k, k) for k in named} == set(ADVISED)
    for key in ADVISED:
        for line in PRESENTATIONS[key]["history"]:
            assert not onset.search(line.lower()), (key, line)


def test_the_arrival_curve_covers_the_day() -> None:
    """The arrival rows tile 00:00 to 24:00 with shares that sum to 1, and give the after-hours
    share the header states (18:00 to 05:59: 0.44, Crilly 2024's)."""
    rows = CFG["visit"]["arrival"]
    assert [low for low, _, _ in rows] == [0] + [high for _, high, _ in rows[:-1]]
    assert rows[-1][1] == 24
    assert sum(share for *_, share in rows) == pytest.approx(1)
    assert sum(s for low, high, s in rows if low >= 18 or high <= 6) == pytest.approx(0.44)


def test_a_dose_by_weight_is_rounded_and_capped() -> None:
    croup = PRESENTATIONS["croup"]["given"]
    assert given_mg(croup, 13.4, 2) == 2.0  # 0.15 x 13.4 = 2.01
    assert given_mg(croup, 90.0, 5) == 12.0
    assert given_mg({"mg_per_kg": 1, "max_mg": 50}, 23.46, 7) == 23.5


def test_a_dose_by_band_is_the_heaviest_band_reached() -> None:
    """Ondansetron by RCH's bands, none under 8 kg, 2 mg to 15 kg, then 4 mg: RCH's 8 mg over
    30 kg is capped at 4 mg (the maintainer, 2026-12-15: 8 mg "only under exceptional
    circumstances", "4mg usually suffices")."""
    ondansetron = PRESENTATIONS["gastroenteritis"]["given"]
    doses = [given_mg(ondansetron, kg, 3) for kg in (7.9, 8.0, 14.9, 15.0, 29.9, 30.0, 70.0)]
    assert doses == [None, 2.0, 2.0, 4.0, 4.0, 4.0, 4.0]


def test_no_steroid_for_asthma_under_6() -> None:
    asthma = PRESENTATIONS["asthma"]
    assert given_mg(asthma["given"], 18.0, 5) is None
    assert given_mg(asthma["given"], 21.0, 6) == 21.0
    assert given_mg(asthma["continues"]["prednisolone"], 18.0, 5) is None


def test_every_key_is_read() -> None:
    """A key of ed.toml that no step reads would mislead whoever edits it."""
    assert set(CFG) == {"rate", "visit", "presentations"}
    assert set(CFG["rate"]) == {"male", "female"}
    for sex in ("male", "female"):
        assert set(CFG["rate"][sex]) == {"under_1", "1-4", "5-9", "10-14", "15-17"}
    assert set(CFG["visit"]) == VISIT
    for key, p in PRESENTATIONS.items():
        assert set(p) <= REQUIRED | OPTIONAL, (key, set(p) - REQUIRED - OPTIONAL)
        assert set(p["gp"]) == GP, key
