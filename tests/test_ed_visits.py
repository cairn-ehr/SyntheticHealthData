"""The emergency department's visits (cohort/ed_visits.py, data/ed.toml): the rate of each
presentation for a child of an age and sex, and the toml every later step reads. The design is
docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md, "The rate" and
"Presentations".
"""

from __future__ import annotations

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.acute import BANDS, band_of
from synthetichealthdata.cohort.ed_visits import band_rate, open_share, presentation_rate

CFG = childdata.ed()
CONDITIONS = childdata.conditions()
PRESENTATIONS = CFG["presentations"]
# One age in years from each band of [rate]: under 1, 1-4, 5-9, 10-14, 15-17.
AGES = (0, 2, 7, 12, 16)

REQUIRED = {
    "label", "kind", "weights", "home", "referred", "triage", "stay_hours", "febrile",
    "history", "findings", "investigations", "department", "diagnosis", "advice", "follow_up",
    "gp",
}  # fmt: skip
OPTIONAL = {"months", "days", "condition", "given", "continues"}
GP = {"history", "findings", "reason"}
GIVEN = {"drug", "mg_per_kg", "max_mg"}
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


def test_the_mix_is_kept_for_a_presentation_open_to_few() -> None:
    """Over the children of a band, each presentation comes at its weight x home of the band's
    rate, however few of them it is open to."""
    for years in AGES:
        band = band_of(years)
        for sex in ("male", "female"):
            drawn = sum(
                presentation_rate(key, years, sex, CFG, CONDITIONS)
                * open_share(key, band, sex, CFG, CONDITIONS)
                for key in PRESENTATIONS
            )
            mix = sum(p["weights"].get(band, 0.0) * p["home"] for p in PRESENTATIONS.values())
            assert drawn == pytest.approx(band_rate(years, sex, CFG) * mix / 100, rel=1e-9)


def test_asthma_is_open_to_children_with_asthma() -> None:
    assert open_share("asthma", "5-9", "male", CFG, CONDITIONS) == 0.131
    assert open_share("asthma", "15-17", "female", CFG, CONDITIONS) == 0.11


def test_a_span_is_its_share_of_the_band() -> None:
    """Bronchiolitis is open under 24 months, 24 of the 60 months of 0-4; a fever at 29 to 90
    days to about a thirtieth of them; and neither to an older band."""
    assert open_share("bronchiolitis", "0-4", "female", CFG, CONDITIONS) == pytest.approx(0.4)
    fever = open_share("infant_fever", "0-4", "male", CFG, CONDITIONS)
    assert fever == pytest.approx((90 - 29) / 30.4375 / 60)
    assert open_share("bronchiolitis", "5-9", "male", CFG, CONDITIONS) == 0.0
    assert presentation_rate("bronchiolitis", 6, "male", CFG, CONDITIONS) == 0.0


def test_every_presentation_is_complete() -> None:
    medicines = childdata.acute()["medicines"]
    bands = {band for band, _ in BANDS}
    assert len(PRESENTATIONS) == 16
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
        for drug, regimen in p.get("continues", {}).items():
            assert drug in medicines, (key, drug)
            assert set(regimen) == REGIMEN, (key, drug)
        if "given" in p:
            assert set(p["given"]) == GIVEN, key
    assert PRESENTATIONS["asthma"]["condition"] == "asthma"
    # The fever of an infant takes its weight from the viral illness of 0-4 (9 -> 8).
    assert PRESENTATIONS["viral"]["weights"]["0-4"] + PRESENTATIONS["infant_fever"]["weights"][
        "0-4"
    ] == pytest.approx(9)


def test_every_wording_list_draws_with_one_index() -> None:
    """One index is drawn per visit: every list of a presentation has the same length N or
    length 1, so that the site of a wound or the kind of a fracture is the same in every
    section. The only placeholder is {dose}, in every department line of a presentation with a
    `given` dose and in none without."""
    for key, p in PRESENTATIONS.items():
        lists = [p[name] for name in WORDING] + [p["gp"][name] for name in sorted(GP)]
        lengths = {len(w) for w in lists} - {1}
        assert len(lengths) <= 1, (key, [len(w) for w in lists])
        for line in (line for w in lists for line in w):
            assert isinstance(line, str) and line, key
            assert "{" not in line.replace("{dose}", ""), (key, line)
        for line in (line for w in lists if w is not p["department"] for line in w):
            assert "{dose}" not in line, (key, line)
        assert all(("{dose}" in line) == ("given" in p) for line in p["department"]), key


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
