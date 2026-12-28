"""The kidneys of a patient with ANCA-associated vasculitis, day by day, and the values of
`data/glomerular.toml`, `[anca]` (issue 120, step D2). The design, ruled on 2026-12-27, is
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import glomerular, vasculitis
from synthetichealthdata.cohort.equations import creatinine_for
from synthetichealthdata.cohort.extras import draw_extras
from synthetichealthdata.cohort.physiology import Baseline, draw_baseline
from synthetichealthdata.cohort.spec import stream

START = date(2023, 1, 2)
COLLECTED = date(2024, 3, 5)
DISCHARGED = date(2024, 3, 18)


def course(**changes: object) -> vasculitis.Course:
    """A course written by hand: the creatinine three times the patient's own at the first tests,
    1.8 times at the discharge and 1.4 times once settled."""
    made = vasculitis.Course(
        start=START,
        sex="female",
        age=71,
        first=date(2024, 3, 4),
        weeks=6,
        weight_loss=4,
        nose=True,
        cough=False,
        rash=False,
        collected=COLLECTED,
        urine=date(2024, 3, 7),
        admitted=date(2024, 3, 6),
        serology=date(2024, 3, 11),
        antibody="anti_mpo",
        titre=62.0,
        discharged=DISCHARGED,
        rituximab=date(2024, 3, 10),
        review=date(2024, 3, 21),
        tests=(date(2024, 4, 2),),
        letters=(date(2024, 5, 2), date(2024, 9, 12)),
        kidney_review=date(2024, 6, 20),
        times=3.0,
        out=1.8,
        leaves_with=120.0,
        settled=1.4,
        settles_days=90,
        haemoglobin=95.0,
        crp=60.0,
        red_cells=300,
        glomeruli=21,
        crescents=9,
    )
    return replace(made, **changes)  # type: ignore[arg-type]


def usual_values() -> Baseline:
    """The usual values of a woman of 71 without kidney disease, with this course."""
    rng = stream(1, "a test of vasculitis")
    drawn = draw_baseline(rng, "female", 71, None, False)
    return replace(drawn, extras=draw_extras(rng, "female", 71), glomerular=course())


def test_the_creatinine_is_the_patient_s_own_until_the_first_tests() -> None:
    assert vasculitis.multiple(course(), COLLECTED - timedelta(days=1)) == 1.0
    assert vasculitis.multiple(course(), START) == 1.0


def test_it_is_the_drawn_multiple_until_the_discharge() -> None:
    assert vasculitis.multiple(course(), COLLECTED) == 3.0
    assert vasculitis.multiple(course(), DISCHARGED - timedelta(days=1)) == 3.0


def test_it_settles_over_three_months() -> None:
    c = course()
    assert vasculitis.multiple(c, DISCHARGED) == pytest.approx(1.8)
    assert vasculitis.multiple(c, DISCHARGED + timedelta(days=45)) == pytest.approx(1.6)
    assert vasculitis.multiple(c, DISCHARGED + timedelta(days=90)) == pytest.approx(1.4)
    assert vasculitis.multiple(c, DISCHARGED + timedelta(days=400)) == pytest.approx(1.4)


def test_the_egfr_is_that_of_the_creatinine() -> None:
    c = course()
    own = creatinine_for(85.0, c.age, c.sex)
    low = vasculitis.egfr(c, 85.0, COLLECTED)
    assert creatinine_for(low, c.age, c.sex) == pytest.approx(3 * own, rel=1e-3)
    assert vasculitis.egfr(c, 85.0, COLLECTED - timedelta(days=1)) == pytest.approx(85.0, rel=1e-3)


def test_usual_changes_nothing_before_the_first_tests() -> None:
    b = usual_values()
    assert vasculitis.usual(b, COLLECTED - timedelta(days=1)) is b
    assert glomerular.usual(b, COLLECTED - timedelta(days=1)) is b


def test_usual_gives_the_egfr_of_the_day_without_a_further_fall() -> None:
    b = usual_values()
    years = (COLLECTED - START).days / 365.25
    own = b.egfr - b.egfr_decline * years
    ill = glomerular.usual(b, COLLECTED)  # as monitoring.py asks for it
    assert ill.egfr == pytest.approx(vasculitis.egfr(course(), own, COLLECTED))
    assert ill.egfr_decline == 0.0  # physiology.measure would count the fall a second time
    assert ill.egfr < own / 2


def test_usual_gives_the_illness_its_haemoglobin_and_crp() -> None:
    b = usual_values()
    assert b.extras is not None
    ill = vasculitis.usual(b, COLLECTED)
    assert ill.extras is not None
    assert (ill.haemoglobin, ill.extras.crp) == (95.0, 60.0)
    # The haemoglobin comes back over the three months; the CRP is the patient's own from the
    # discharge on, as treatment has settled the inflammation.
    half = vasculitis.usual(b, DISCHARGED + timedelta(days=45))
    assert half.haemoglobin == pytest.approx((95.0 + b.haemoglobin) / 2)
    assert half.extras is not None and half.extras.crp == b.extras.crp
    late = vasculitis.usual(b, DISCHARGED + timedelta(days=200))
    assert late.haemoglobin == pytest.approx(b.haemoglobin)


def test_the_parameters_are_in_order() -> None:
    cfg = glomerular.parameters()["anca"]
    ranges = (
        "symptom_weeks",
        "weight_loss_kg",
        "creatinine_times",
        "crp",
        "haemoglobin",
        "red_cells",
        "positive",
        "stay",
        "discharge_creatinine",
        "glomeruli",
        "crescents",
        "rituximab_day",
    )
    days = ("collected", "admitted", "urine", "serology", "review", "kidney_review")
    for low, high in (*(cfg[k] for k in ranges), *(cfg["days"][k] for k in days)):
        assert low <= high
    assert all(low <= high for low, high in cfg["days"]["letters"])
    for share in ("nose", "cough", "rash", "mpo"):
        assert 0 < cfg[share] < 1
    assert cfg["creatinine_times"][0] > 1  # the kidneys fail
    # The classes the design names: a list that lost one would let that medicine run on.
    withheld = ["acei_arb", "loop_diuretic", "metformin", "mra", "thiazide_diuretic"]
    assert sorted(cfg["withheld"]) == withheld
    assert sorted(cfg["ceased"]) == ["nsaid", "sglt2_inhibitor"]
    assert cfg["discharge_creatinine"][1] < 1  # and are better at the discharge
    assert not set(cfg["withheld"]) & set(cfg["ceased"])
