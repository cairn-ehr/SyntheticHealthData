"""Who the patients are, where they live and who looks after them (issue 27)."""

from __future__ import annotations

from collections import Counter

import pytest

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.practice import localities, number_of_practices
from synthetichealthdata.cohort.simulate import (
    CohortSpec,
    _script,
    cohort_practices,
    draw_cohort,
    parameters,
)

SPEC = CohortSpec(seed=3, patients=3000, chronic_share=0.0)
"""No redrawing for a chronic condition, so the cohort follows [population] itself."""


@pytest.fixture(scope="module")
def plain():  # type: ignore[no-untyped-def]
    return draw_cohort(SPEC)


@pytest.fixture(scope="module")
def monitored():  # type: ignore[no-untyped-def]
    return draw_cohort(CohortSpec(seed=3, patients=3000))


def _band(age: int) -> str:
    for label in parameters()["population"]["age_weights"]:
        low, high = (int(x) for x in label.split("-"))
        if low <= age <= high:
            return label
    raise AssertionError(age)


def test_ages_and_sexes_follow_the_people_who_saw_a_gp_in_2025(plain) -> None:  # type: ignore[no-untyped-def]
    population = parameters()["population"]
    assert sum(population["age_weights"].values()) == pytest.approx(1.0, abs=0.002)
    bands = Counter(_band(r.person.age_on(SPEC.as_of)) for r in plain)
    for label, share in population["age_weights"].items():
        assert bands[label] / len(plain) == pytest.approx(share, abs=0.03), label
    women = sum(r.person.sex == "female" for r in plain) / len(plain)
    assert women == pytest.approx(0.54, abs=0.03)


def test_the_monitored_cohort_is_a_little_older_and_more_female_as_documented(monitored) -> None:  # type: ignore[no-untyped-def]
    """Drawing most patients until they have one of the sixteen conditions makes the cohort
    older than the people who saw a GP (27% aged 65 and over) and a little more female."""
    old = sum(r.person.age_on(SPEC.as_of) >= 65 for r in monitored) / len(monitored)
    women = sum(r.person.sex == "female" for r in monitored) / len(monitored)
    assert 0.33 < old < 0.41 and 0.53 < women < 0.59


def test_practices_and_gps_follow_from_the_size_of_the_cohort() -> None:
    cfg = parameters()["practice"]
    assert [number_of_practices(n, cfg) for n in (300, 2000, 10000, 100000)] == [1, 1, 4, 37]
    for patients, practices, gps in ((300, 1, 1), (2000, 1, 4), (10000, 4, 22)):
        found = cohort_practices(CohortSpec(seed=7, patients=patients))
        assert len(found) == practices
        assert sum(len(p.gps) for p in found) == pytest.approx(gps, abs=2)
    asked = cohort_practices(CohortSpec(seed=7, patients=600, practices=5))
    assert len(asked) == 5 and len({p.name for p in asked}) == 5
    assert len({ids.hpio_for(p.name) for p in asked}) == 5


def test_patients_live_near_their_practice_and_share_its_gps(monitored) -> None:  # type: ignore[no-untyped-def]
    spec = CohortSpec(seed=3, patients=3000)
    (practice,) = cohort_practices(spec)
    cfg = parameters()["practice"]
    assert {r.gp for r in monitored} == set(practice.gps) and len(practice.gps) > 3
    assert {r.gp.practice for r in monitored} == {practice.name}
    near = {(x.suburb, x.state, x.postcode) for x in practice.catchment}
    assert {(r.person.suburb, r.person.state, r.person.postcode) for r in monitored} <= near
    own = sum(r.person.suburb == practice.locality.suburb for r in monitored) / len(monitored)
    assert own == pytest.approx(cfg["own_suburb"], abs=0.04)
    labs = Counter(r.laboratory for r in monitored)
    assert set(labs) == set(practice.laboratories)
    assert labs[practice.laboratories[0]] / len(monitored) == pytest.approx(
        cfg["main_laboratory_share"], abs=0.04
    )
    # No GP has the practice to themselves.
    per_gp = Counter(r.gp for r in monitored)
    assert max(per_gp.values()) < 0.5 * len(monitored)


def test_practices_are_placed_by_population() -> None:
    places = localities()
    assert len(places) > 800 and all(x.people > 0 and len(x.postcode) == 4 for x in places)
    states = parameters()["population"]["states"]
    assert sum(states.values()) == pytest.approx(1.0, abs=0.002)
    found = Counter(
        cohort_practices(CohortSpec(seed=s, patients=100))[0].locality.state for s in range(600)
    )
    for state in ("NSW", "VIC", "QLD", "WA"):
        assert found[state] / 600 == pytest.approx(states[state], abs=0.06), state


def test_a_name_in_another_script_takes_a_surname_in_that_script(monitored) -> None:  # type: ignore[no-untyped-def]
    scripts = Counter()  # type: ignore[var-annotated]
    for r in monitored:
        given, family = _script(r.person.given), _script(r.person.family)
        scripts[given] += 1
        if given != "latin":
            assert family == given, (r.person.given, r.person.family)
    assert scripts["latin"] > 0.9 * len(monitored)


def test_status_cards_and_deaths(monitored) -> None:  # type: ignore[no-untyped-def]
    spec = CohortSpec(seed=3, patients=3000)
    population = parameters()["population"]
    n = len(monitored)
    status = Counter(r.person.indigenous_status for r in monitored)
    assert set(status) <= {"1", "2", "3", "4", "9"}
    assert status["9"] / n == pytest.approx(population["indigenous_status"]["not_stated"], abs=0.03)
    assert 0 < (status["1"] + status["2"] + status["3"]) / n < 0.06
    # Concession cards: most patients of 65 and over hold one, few younger adults do.
    old = [r for r in monitored if r.person.age_on(spec.as_of) >= 65]
    young = [r for r in monitored if r.person.age_on(spec.as_of) < 65]
    held = population["concession"]
    assert sum(bool(r.person.concession_card) for r in old) / len(old) == pytest.approx(
        held["PCC"][-1] + held["CSHC"][-1] + held["HCC"][-1], abs=0.04
    )
    assert sum(bool(r.person.concession_card) for r in young) / len(young) < 0.3
    assert not any(r.person.concession_card == "CSHC" for r in young)
    # Deaths: a few per cent over three years, mostly the old, and nothing afterwards.
    dead = [r for r in monitored if r.person.death_date]
    assert 0.02 < len(dead) / n < 0.10
    assert sum(r.person.age_on(spec.as_of) >= 75 for r in dead) > 0.5 * len(dead)
    for r in dead:
        day = r.person.death_date
        assert day < spec.as_of
        assert all(e.collected.date() < day for e in r.episodes)
        assert all(d.written.date() <= day for d in r.documents)
        assert all(m.started <= day for m in r.medications)
        assert all(a.discharged <= day for a in r.admissions)
