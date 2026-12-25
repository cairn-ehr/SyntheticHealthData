"""How high the urine albumin/creatinine ratio (uACR) usually is in an adult without kidney disease
who has one every year, and who has one (issue 134, step K1). The rulings of 2026-12-25 are in
docs/superpowers/specs/2026-12-24-albuminuria-design.md."""

from __future__ import annotations

import pytest

from synthetichealthdata.cohort import albuminuria_level
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

CFG = parameters()["onset"]["albuminuria"]
A2 = parameters()["monitoring"]["albuminuria_a2"]


def test_the_factor_of_high_blood_pressure_follows_age_and_sex() -> None:
    table = {"ages": [18, 45, 65], "male": [1.0, 2.0, 3.0], "female": [4.0, 5.0, 6.0]}
    assert albuminuria_level.factor(18, "male", table) == 1.0
    assert albuminuria_level.factor(44, "female", table) == 4.0
    assert albuminuria_level.factor(45, "male", table) == 2.0
    assert albuminuria_level.factor(90, "female", table) == 6.0


def test_one_raised_ratio_in_eight_is_above_30() -> None:
    low, high = CFG["above_30_range"]
    share = CFG["above_30"]
    # A raised one, by where the draw falls: under the share it is drawn again between the two.
    assert albuminuria_level.level(5.0, share - 0.001, 0.0, CFG, A2) == pytest.approx(low)
    assert albuminuria_level.level(5.0, share - 0.001, 1.0, CFG, A2) == pytest.approx(high)
    assert albuminuria_level.level(5.0, share, 0.5, CFG, A2) == 5.0
    # Every doubling is as likely as another: half way is the geometric mean.
    middle = albuminuria_level.level(5.0, 0.0, 0.5, CFG, A2)
    assert middle == pytest.approx((low * high) ** 0.5)


def test_a_ratio_that_is_not_raised_stays_as_it_is() -> None:
    assert albuminuria_level.level(A2 - 0.01, 0.0, 0.5, CFG, A2) == A2 - 0.01


SPEC = CohortSpec(seed=9, patients=6000, child_share=0.0)  # not the seed of the fit
Drawn = list[tuple[PatientRecord, Baseline]]


@pytest.fixture(scope="module")
def tested() -> Drawn:
    """Adults with everyone who has high blood pressure alone tested, and none known at the start:
    enough of them to count."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(CFG, "tested_with_hypertension", 1.0)
        patch.setitem(CFG, "known_at_start", 0.0)
        return [draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1)]


def _ratios(record: PatientRecord) -> list[float]:
    """Every uACR of the record, oldest first."""
    return [
        x.value for e in record.episodes for p in e.panels for x in p.results if x.analyte == "uacr"
    ]


def _alone(drawn: Drawn) -> list[PatientRecord]:
    """Those with high blood pressure alone who have a ratio: tested for it, not for a low eGFR."""
    return [
        r
        for r, b in drawn
        if b.kidney is not None and b.kidney.yearly and b.kidney.crosses is None and _ratios(r)
    ]


def test_high_blood_pressure_alone_is_raised_on_one_test_as_often_as_fitted(tested: Drawn) -> None:
    table = CFG["hypertension_factor"]
    alone = _alone(tested)
    assert len(alone) > 1000
    raised = sum(_ratios(r)[0] >= table["survey_cut"][r.person.sex] for r in alone)
    assert raised / len(alone) == pytest.approx(table["raised_on_one_test"], abs=0.02)


def test_it_is_raised_more_often_in_the_old_as_in_the_survey(tested: Drawn) -> None:
    table = CFG["hypertension_factor"]
    for sex in ("male", "female"):
        shares = []
        for old in (False, True):
            group = [
                r for r in _alone(tested)
                if r.person.sex == sex and (r.person.age_on(SPEC.as_of) >= 65) == old
            ]  # fmt: skip
            assert len(group) > 150
            shares.append(
                sum(_ratios(r)[0] >= table["survey_cut"][sex] for r in group) / len(group)
            )
        assert shares[0] < shares[1], (sex, shares)


def test_some_first_raised_ratios_are_severely_raised(tested: Drawn) -> None:
    """Li 2025: 13.2% of first raised ratios in general practice are above 30 mg/mmol."""
    firsts = []
    for r, b in tested:
        if b.kidney is None or b.kidney.ratio is None or b.kidney.crosses is not None:
            continue
        firsts += [v for v in _ratios(r) if v >= A2][:1]
    assert len(firsts) > 300
    assert 0.06 < sum(v > 30 for v in firsts) / len(firsts) < 0.18
