"""A child's growth along the charts Australian practice uses ([growth] in children.toml).

The WHO Child Growth Standards from birth to 24 months, the CDC 2000 charts from 24 months on;
under 24 months height is recumbent length. A chart gives L, M and S by age, interpolated
linearly between rows; a value lies at z-score z where value = M * (1 + L*S*z) ** (1/L).
Most children keep their z-scores; a few falter in infancy or gain weight in childhood.
The research is in "research_notes/Children, November 2026/growth.md".
"""

from __future__ import annotations

import math
import random
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from typing import Any

from synthetichealthdata.cohort.childdata import growth_table

# Beyond 3 SD the weight-based charts are not extended by the LMS curve but by the distance
# between 2 and 3 SD (WHO, "Computation of centiles and z-scores", 2007).
_RESTRICTED = ("weight", "bmi")


@dataclass(frozen=True)
class Growth:
    """Where a child sits on the charts. `change` is in z-units: all of it for `faltering`
    (lost over six months from `onset_months`), per year for `gaining` (from `onset_months`)."""

    z_height: float
    z_weight: float
    z_head: float
    kind: str  # "steady", "faltering" or "gaining"
    onset_months: float
    change: float


def _lms(chart: str, sex: str, months: float, who: bool = False) -> tuple[float, float, float]:
    """L, M and S at an age. At 24 months the CDC row applies, or WHO's if `who`."""
    rows = growth_table()[(chart, sex)]
    if not rows[0][0] <= months <= rows[-1][0]:
        raise ValueError(f"{chart} chart has no row for {months} months")
    i = min((bisect_left if who else bisect_right)([r[0] for r in rows], months), len(rows) - 1)
    (a0, *lo), (a1, *hi) = rows[i - 1], rows[i]
    t = (months - a0) / (a1 - a0)
    lam, mu, sigma = (x + (y - x) * t for x, y in zip(lo, hi, strict=True))
    return lam, mu, sigma


def _box_cox(lam: float, mu: float, sigma: float, z: float) -> float:
    if lam == 0:
        return mu * math.exp(sigma * z)
    base = 1 + lam * sigma * z
    if base <= 0:
        raise ValueError(f"z-score {z} lies beyond the chart's curve")
    return float(mu * base ** (1 / lam))


def value_at(chart: str, sex: str, months: float, z: float) -> float:
    """The value at z-score `z` on a chart: kg, cm or kg/m2."""
    return _value(chart, _lms(chart, sex, months), z)


def _value(chart: str, lms: tuple[float, float, float], z: float) -> float:
    lam, mu, sigma = lms
    if chart in _RESTRICTED and abs(z) > 3:
        sd3 = _box_cox(lam, mu, sigma, math.copysign(3, z))
        sd2 = _box_cox(lam, mu, sigma, math.copysign(2, z))
        return sd3 + (abs(z) - 3) * (sd3 - sd2)
    return _box_cox(lam, mu, sigma, z)


def z_of(chart: str, sex: str, months: float, value: float) -> float:
    """The z-score of a value on a chart: the inverse of `value_at`."""
    lam, mu, sigma = _lms(chart, sex, months)
    z = math.log(value / mu) / sigma if lam == 0 else ((value / mu) ** lam - 1) / (lam * sigma)
    if chart in _RESTRICTED and abs(z) > 3:
        sd3 = _box_cox(lam, mu, sigma, math.copysign(3, z))
        sd2 = _box_cox(lam, mu, sigma, math.copysign(2, z))
        return math.copysign(3 + (value - sd3) / (sd3 - sd2), z)
    return z


def centile(z: float) -> float:
    """The centile, 0 to 100, of a z-score."""
    return 50 * (1 + math.erf(z / math.sqrt(2)))


def draw_growth(rng: random.Random, cfg: dict[str, Any]) -> Growth:
    """A child's z-scores, correlated for weight and height, and the kind of their growth."""
    mean, sd, r = float(cfg["weight_z_mean"]), float(cfg["weight_z_sd"]), float(cfg["correlation"])
    z_weight = rng.gauss(mean, sd)
    z_height = r * (z_weight - mean) / sd + math.sqrt(1 - r * r) * rng.gauss(0, 1)
    z_head = rng.gauss(0, 1)
    u = rng.random()
    if u < cfg["faltering"]:
        return Growth(
            z_height, z_weight, z_head, "faltering", rng.uniform(0, 18), cfg["faltering_drop"]
        )
    if u < cfg["faltering"] + cfg["gaining"]:
        return Growth(
            z_height, z_weight, z_head, "gaining", rng.uniform(48, 144), cfg["gain_per_year"]
        )
    return Growth(z_height, z_weight, z_head, "steady", 0.0, 0.0)


def weight_z(g: Growth, months: float) -> float:
    """The child's weight z-score at an age."""
    since = max(0.0, months - g.onset_months)
    if g.kind == "faltering":
        return g.z_weight - g.change * min(1.0, since / 6)
    if g.kind == "gaining":
        return g.z_weight + g.change * since / 12
    return g.z_weight


def _size(
    chart: str, sex: str, months: float, z: float, z_at_24: float, cfg: dict[str, Any]
) -> float:
    """The value at z-score `z`, less a share of the step between the charts at 24 months: all of
    it at 24 months, none from `chart_blend_months` later, so that size is continuous."""
    size = value_at(chart, sex, months, z)
    share = 1 - (months - 24) / float(cfg["chart_blend_months"])
    if months < 24 or share <= 0:
        return size
    # shortcut: recumbent length over standing height is inside the step, not modelled apart;
    # upgrade if a chart needs the difference between length and height on its own.
    cdc = _value(chart, _lms(chart, sex, 24.0), z_at_24)
    who = _value(chart, _lms(chart, sex, 24.0, who=True), z_at_24)
    return size - share * (cdc - who)


def measure(
    g: Growth, sex: str, months: float, rng: random.Random, cfg: dict[str, Any]
) -> dict[str, float]:
    """Weight (kg), height (cm; recumbent length under 24 months) and, under 24 months, head
    circumference (cm), each as read at one visit. Weight goes no higher than `weight_z_max`."""
    sd, top = cfg["measurement_sd"], float(cfg["weight_z_max"])
    z, z_at_24 = min(top, weight_z(g, months)), min(top, weight_z(g, 24.0))
    weight = _size("weight", sex, months, z, z_at_24, cfg)
    height = _size("height", sex, months, g.z_height, g.z_height, cfg)
    out = {
        "weight": round(weight + rng.gauss(0, sd["weight"]), 2 if months < 24 else 1),
        "height": round(height + rng.gauss(0, sd["height"]), 1),
    }
    if months < 24:
        out["head"] = round(value_at("head", sex, months, g.z_head) + rng.gauss(0, sd["head"]), 1)
    return out
