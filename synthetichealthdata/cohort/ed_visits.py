"""A child's emergency department visits: how often each presentation brings a child there.

Pure functions over ed.toml (`cfg`, the whole file, from `childdata.ed()`) and
child_conditions.toml (`conditions`, from `childdata.conditions()`). The design is
docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md, "The rate"; the
research is "research_notes/Children, November 2026/emergency_department.md".

Each presentation is its own Poisson process. Its rate for a child it is open to is the band's
rate of all presentations x its weight / 100 x the share sent home, divided by the share of the
band's children it is open to: so a presentation open to a few (bronchiolitis under 24 months,
asthma for a child with asthma) comes as often over the whole band as its weight says, instead
of being diluted over children who cannot have it.
"""

from __future__ import annotations

from typing import Any

from synthetichealthdata.cohort.acute import BANDS, MONTH_DAYS, band_of

_LAST_MONTH = 18 * 12
"""A child's history ends at 18: the top of the last band, in months."""


def band_rate(years: int, sex: str, cfg: dict[str, Any]) -> float:
    """Visits a child of `years` and `sex` makes to the department in a year, for any
    presentation and whatever its end ([rate] in ed.toml). Under 5 the rate is split at the
    first birthday; from 5 the bands are acute.py's."""
    rates = cfg["rate"][sex]
    if years < 5:
        return float(rates["under_1" if years < 1 else "1-4"])
    return float(rates[band_of(years)])


def _band_months(band: str) -> tuple[int, int]:
    """The ages in months a band of acute.py's `BANDS` spans: "5-9" is 60 to 120."""
    lows = [low * 12 for _, low in BANDS] + [_LAST_MONTH]
    i = [name for name, _ in BANDS].index(band)
    return lows[i], lows[i + 1]


def open_share(
    key: str, band: str, sex: str, cfg: dict[str, Any], conditions: dict[str, Any]
) -> float:
    """The share of a band's children (of `sex`) the presentation `key` is open to: the share of
    the band's months within its age span (`months`, or `days` for an infant), times the band's
    prevalence of its `condition` where it has one. `band` is a band of the weights: a child
    under 1 is in "0-4"."""
    p = cfg["presentations"][key]
    if "days" in p:
        low, high = (d / MONTH_DAYS for d in p["days"])
    else:
        low, high = p.get("months", [0, _LAST_MONTH])
    first, last = _band_months(band)
    share = max(0.0, min(high, last) - max(low, first)) / (last - first)
    if "condition" in p:
        # The condition's prevalence rows are [first year, year after the last, share]; the
        # band's row is the one that starts at its first year.
        rows = conditions["conditions"][p["condition"]]["prevalence"][sex]
        share *= next(value for start, _, value in rows if start * 12 == first)
    return float(share)


def presentation_rate(
    key: str, years: int, sex: str, cfg: dict[str, Any], conditions: dict[str, Any]
) -> float:
    """Visits a year for the presentation `key` that end in going home, for a child of `years`
    and `sex` it is open to (its age span and condition are the caller's to check): the band's
    rate x weight / 100 x `home` / `open_share`. 0 where the band gives it no weight."""
    p = cfg["presentations"][key]
    band = band_of(years)
    weight = float(p["weights"].get(band, 0.0))
    if weight == 0:
        return 0.0
    share = open_share(key, band, sex, cfg, conditions)
    return band_rate(years, sex, cfg) * weight / 100 * float(p["home"]) / share
