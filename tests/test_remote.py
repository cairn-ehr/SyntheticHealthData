"""A remote practice: the clinic of a remote Aboriginal and Torres Strait Islander community."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest

from synthetichealthdata.cohort import people, remote
from synthetichealthdata.cohort.__main__ import main
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.people import cohort_practices
from synthetichealthdata.cohort.practice import localities
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec, child_share, is_child, remote_parameters

COMMUNITIES = remote_parameters()["community"]
AGES = remote_parameters()["ages"]
BAMAGA = CohortSpec(seed=5, patients=300, remote="Bamaga")


@pytest.fixture(scope="module")
def bamaga() -> list[PatientRecord]:
    return draw_cohort(BAMAGA)


def test_every_community_has_its_place_its_people_and_their_origin() -> None:
    assert len(COMMUNITIES) == 25
    known = {(x.suburb, x.state): x.postcode for x in localities()}
    for name, c in COMMUNITIES.items():
        assert c["state"] in ("WA", "QLD", "NT") and len(c["postcode"]) == 4
        # A town the generator already knows keeps the postcode it has there.
        assert known.get((name, c["state"]), c["postcode"]) == c["postcode"]
        assert c["indigenous"] + c["non_indigenous"] <= c["people"]
        # The ruling: half or more of the residents are Aboriginal or Torres Strait Islander.
        assert c["indigenous"] / c["people"] > 0.5
        assert 0.6 <= remote.indigenous_share(c) < 1
        assert set(c["origin"]) == {"1", "2", "3"} and sum(c["origin"].values()) > 0
    assert sum((n, c["state"]) in known for n, c in COMMUNITIES.items()) == 11


def test_the_ages_are_those_of_remote_residents() -> None:
    adults = {"18-44": 60_948, "45-64": 29_471, "65-74": 5_857, "75+": 2_088}
    total = sum(adults.values())
    weights = AGES["age_weights"]
    assert AGES["child_share"] == round(52_509 / 150_873, 3)
    for band in ("18-44", "45-64", "65-74"):
        assert weights[band] == round(adults[band] / total, 3)
    # 75 and over is split by the communities' own Census: 387 aged 75 to 84, 61 older.
    assert weights["75-84"] == round(adults["75+"] / total * 387 / 448, 3)
    assert weights["85-98"] == round(adults["75+"] / total * 61 / 448, 3)
    assert set(AGES["female_share"]) == set(weights)


def test_a_named_community_is_the_one_practice_and_its_patients_live_there() -> None:
    (practice,) = cohort_practices(CohortSpec(seed=2, patients=5000, remote="Looma"))
    home = practice.locality
    assert (home.suburb, home.state, home.postcode, home.people) == ("Looma", "WA", "6728", 412)
    assert practice.catchment == (home,)
    assert practice.name in {f"Looma {kind}" for kind in remote_parameters()["practice"]["kinds"]}
    assert practice.laboratories[0].endswith(" WA") and practice.gps and practice.nurses


def test_the_seed_draws_a_community_when_none_is_named() -> None:
    drawn = {remote.drawn(seed) for seed in range(40)}
    assert drawn <= set(COMMUNITIES) and len(drawn) > 5
    assert remote.drawn(7) == remote.drawn(7)


def test_an_unknown_community_and_more_than_one_practice_are_refused() -> None:
    with pytest.raises(ValueError, match="Halls Creek"):
        cohort_practices(CohortSpec(remote="Nowhere"))
    with pytest.raises(ValueError, match="one practice"):
        cohort_practices(CohortSpec(remote="Looma", practices=2))


def test_a_third_of_a_remote_practice_are_children_unless_the_share_is_given() -> None:
    assert child_share(CohortSpec(remote="Looma")) == AGES["child_share"]
    assert child_share(CohortSpec(remote="Looma", child_share=0.1)) == 0.1
    assert child_share(CohortSpec()) < 0.25
    spec = CohortSpec(seed=3, patients=4000, remote="Looma")
    assert 0.32 < sum(is_child(spec, i) for i in range(1, 4001)) / 4000 < 0.375


def test_the_adults_are_young() -> None:
    # Without the redrawing for a chronic condition, which makes any cohort older.
    spec = CohortSpec(seed=3, patients=4000, remote="Looma", chronic_share=0.0, child_share=0.0)
    drawn = [people._draw_self(spec, i)[1:3] for i in range(1, 4001)]
    ages = [age for age, _ in drawn]
    assert 0.59 < sum(a < 45 for a in ages) / 4000 < 0.65
    assert 0.27 < sum(45 <= a < 65 for a in ages) / 4000 < 0.33
    assert sum(a >= 75 for a in ages) / 4000 < 0.04
    assert 0.48 < sum(sex == "female" for _, sex in drawn) / 4000 < 0.54


def test_the_patients_of_bamaga_are_its_people(bamaga: list[PatientRecord]) -> None:
    persons = [r.person for r in bamaga]
    assert {(p.suburb, p.state, p.postcode) for p in persons} == {("Bamaga", "QLD", "4876")}
    assert len({r.gp.practice for r in bamaga}) == 1
    status = Counter(p.indigenous_status for p in persons)
    stated = len(persons) - status["9"]
    # 929 of the 1,070 residents with a stated status: 87%.
    assert 0.80 < (stated - status["4"]) / stated < 0.93
    # Of Bamaga's people 506 are Torres Strait Islander, 410 both and 13 Aboriginal only.
    assert min(status["2"], status["3"]) > 10 * status["1"]
    assert 0.27 < sum(p.age_on(BAMAGA.as_of) < 18 for p in persons) / len(persons) < 0.43


def test_an_ordinary_cohort_has_no_community() -> None:
    assert CohortSpec().remote is None
    (practice,) = cohort_practices(CohortSpec(seed=1, patients=100))
    assert len(practice.catchment) > 1


def test_the_command_line_names_the_community_in_the_manifest(tmp_path: Path) -> None:
    assert main([str(tmp_path / "a"), "--patients", "12", "--remote", "Halls Creek"]) == 0
    spec = json.loads((tmp_path / "a" / "manifest.json").read_text())["spec"]
    assert spec["remote"] == "Halls Creek"
    # Alone, the seed draws the community, and the manifest still names it.
    assert main([str(tmp_path / "b"), "--patients", "12", "--seed", "9", "--remote"]) == 0
    spec = json.loads((tmp_path / "b" / "manifest.json").read_text())["spec"]
    assert spec["remote"] == remote.drawn(9)
    assert json.loads((tmp_path / "b" / "manifest.json").read_text())["practices"] == 1


@pytest.mark.parametrize(
    "extra", (["--remote", "Nowhere"], ["--remote", "Looma", "--practices", "2"])
)
def test_the_command_line_refuses_what_a_remote_practice_cannot_be(
    tmp_path: Path, extra: list[str]
) -> None:
    with pytest.raises(SystemExit):
        main([str(tmp_path), "--patients", "5", *extra])
