from __future__ import annotations

import random
from collections import Counter
from itertools import pairwise
from typing import Any

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.growth import (
    Growth,
    centile,
    draw_growth,
    measure,
    value_at,
    z_of,
)


def test_the_tables_cover_birth_to_eighteen_for_both_sexes() -> None:
    for sex in ("female", "male"):
        for chart, first, last in (
            ("weight", 0, 216),
            ("height", 0, 216),
            ("head", 0, 24),
            ("bmi", 24, 216),
        ):
            for months in (first, (first + last) / 2, last):
                assert value_at(chart, sex, months, 0.0) > 0


def test_the_medians_are_the_published_ones() -> None:
    # WHO Child Growth Standards, weight-for-age at 12 months: median 9.6 kg (boys), 8.9 kg (girls).
    assert value_at("weight", "male", 12, 0.0) == pytest.approx(9.6, abs=0.1)
    assert value_at("weight", "female", 12, 0.0) == pytest.approx(8.9, abs=0.1)
    # CDC 2000 stature-for-age percentile table (www.cdc.gov/growthcharts/data/zscore/statage.csv),
    # boys, Agemos 120.5: P50 138.8234114 cm.
    assert value_at("height", "male", 120.5, 0.0) == pytest.approx(138.82, abs=0.01)
    # CDC 2000 BMI-for-age percentile table (www.cdc.gov/growthcharts/data/zscore/bmiagerev.csv),
    # girls, Agemos 120.5: P85 19.98399779 kg/m2; the 85th centile is z = 1.0364.
    assert value_at("bmi", "female", 120.5, 1.0364) == pytest.approx(19.98, abs=0.01)


def test_a_value_and_its_z_score_round_trip() -> None:
    for chart, months in (
        ("weight", 3.5),
        ("height", 23.9),
        ("height", 24.0),
        ("bmi", 130.0),
        ("head", 9),
    ):
        for z in (-2.5, -0.4, 0.0, 1.3, 2.8):
            assert z_of(
                chart, "female", months, value_at(chart, "female", months, z)
            ) == pytest.approx(z, abs=1e-6)
    assert centile(0.0) == pytest.approx(50.0) and centile(1.645) == pytest.approx(95.0, abs=0.1)


def test_a_steady_child_keeps_to_their_centile_and_some_children_cross() -> None:
    cfg = childdata.parameters()["growth"]
    rng = random.Random(7)
    drawn = [draw_growth(rng, cfg) for _ in range(4000)]
    kinds = Counter(g.kind for g in drawn)
    assert kinds["faltering"] / 4000 == pytest.approx(cfg["faltering"], abs=0.01)
    assert kinds["gaining"] / 4000 == pytest.approx(cfg["gaining"], abs=0.015)
    for g in drawn[:300]:
        zs = [
            z_of("weight", "male", m, measure(g, "male", m, rng, cfg)["weight"])
            for m in (2, 4, 6, 12, 18)
        ]
        if g.kind == "steady":
            assert max(zs) - min(zs) < 0.67  # within one centile band of the chart
        if g.kind == "faltering" and g.onset_months < 6:
            assert zs[0] - zs[-1] > 1.0


def test_as_many_children_are_overweight_as_the_survey_found() -> None:
    cfg = childdata.parameters()["growth"]
    rng = random.Random(11)
    over = 0
    for _ in range(4000):
        g, months = draw_growth(rng, cfg), rng.uniform(60, 215)
        m = measure(g, "female", months, rng, cfg)
        over += (
            z_of("bmi", "female", months, m["weight"] / (m["height"] / 100) ** 2) >= 1.036
        )  # 85th centile
    assert over / 4000 == pytest.approx(cfg["overweight_share"], abs=0.04)


def test_a_newborn_and_a_seventeen_year_old_can_be_measured() -> None:
    cfg, rng = childdata.parameters()["growth"], random.Random(3)
    g = draw_growth(rng, cfg)
    assert set(measure(g, "male", 0.0, rng, cfg)) == {"weight", "height", "head"}
    assert set(measure(g, "male", 215.9, rng, cfg)) == {"weight", "height"}


def test_no_teenager_weighs_beyond_the_ceiling() -> None:
    # The CDC weight curve's upper tail runs to 300 kg for girls of 17; a gaining child stops at
    # weight_z_max.
    cfg, rng = childdata.parameters()["growth"], random.Random(17)
    noise = 5 * cfg["measurement_sd"]["weight"]
    for _ in range(4000):
        g, sex = draw_growth(rng, cfg), rng.choice(("female", "male"))
        ceiling = value_at("weight", sex, 215, cfg["weight_z_max"]) + noise
        assert measure(g, sex, 215, rng, cfg)["weight"] <= ceiling, g


def test_beyond_three_the_weight_charts_go_on_by_the_distance_between_two_and_three() -> None:
    # A girl's CDC weight curve at 216 months has no LMS value above z = 3.36; WHO's rule goes on.
    for chart, months in (("weight", 216.0), ("bmi", 60.0), ("weight", 6.0)):
        for z in (-4.0, -3.5, 3.5, 4.0):
            assert z_of(
                chart, "female", months, value_at(chart, "female", months, z)
            ) == pytest.approx(z, abs=1e-6)
    sd2, sd3 = (value_at("weight", "female", 216.0, z) for z in (2.0, 3.0))
    assert value_at("weight", "female", 216.0, 4.0) == pytest.approx(sd3 + (sd3 - sd2))


def _steady_children(cfg: dict[str, Any], count: int) -> list[Growth]:
    rng = random.Random(5)
    return [g for g in (draw_growth(rng, cfg) for _ in range(count * 2)) if g.kind == "steady"][
        :count
    ]


def test_a_steady_child_does_not_jump_where_the_charts_meet() -> None:
    cfg = dict(
        childdata.parameters()["growth"], measurement_sd={"weight": 0, "height": 0, "head": 0}
    )
    rng = random.Random(1)
    for g in _steady_children(cfg, 20):
        for sex in ("female", "male"):
            before, after = measure(g, sex, 23.99, rng, cfg), measure(g, sex, 24.0, rng, cfg)
            # Weight is rounded to 0.01 kg before 24 months and to 0.1 kg after: 0.05 kg apart.
            assert abs(after["weight"] - before["weight"]) < 0.06
            assert abs(after["height"] - before["height"]) < 0.2


def test_a_steady_child_never_gets_shorter() -> None:
    cfg = dict(
        childdata.parameters()["growth"], measurement_sd={"weight": 0, "height": 0, "head": 0}
    )
    rng = random.Random(1)
    for g in _steady_children(cfg, 20):
        for sex in ("female", "male"):
            heights = [measure(g, sex, float(m), rng, cfg)["height"] for m in range(18, 49)]
            assert all(b >= a for a, b in pairwise(heights))


def test_after_the_blend_a_child_is_where_their_z_score_puts_them_on_the_cdc_chart() -> None:
    cfg = dict(
        childdata.parameters()["growth"], measurement_sd={"weight": 0, "height": 0, "head": 0}
    )
    rng = random.Random(1)
    first = 24 + cfg["chart_blend_months"]
    for g in _steady_children(cfg, 20):
        for months in (first, first + 0.5, 100.0, 215.0):
            m = measure(g, "male", months, rng, cfg)
            assert m["weight"] == round(value_at("weight", "male", months, g.z_weight), 1)
            assert m["height"] == round(value_at("height", "male", months, g.z_height), 1)


def test_no_chart_has_a_month_missing() -> None:
    # A value between two rows is interpolated, so a missing row would pass for a measurement.
    for key, rows in childdata.growth_table().items():
        assert all(b[0] - a[0] <= 1 for a, b in pairwise(rows)), key
