"""A child's emergency department visits: how often each presentation brings a child there.

Pure functions over ed.toml (`cfg`, the whole file, from `childdata.ed()`) and
child_conditions.toml (`conditions`, from `childdata.conditions()`). The design is
docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md, "The rate"; the
research is "research_notes/Children, November 2026/emergency_department.md".

Each presentation is its own Poisson process. An unrestricted one comes at the child's own rate
of all presentations (under 1 and 1-4 apart) x its weight / 100 x the share sent home. One
restricted by age (`months`, `days`) or by a `condition` comes at the band's average rate x its
weight / 100 x home, divided by the share of the band's children it is open to: so it comes as
often over the whole band as its weight says, neither diluted over children who cannot have it
nor raised because the few it is open to are infants, whose rate is the band's highest.

`given_mg` is the dose of a presentation's `given` (or of a `continues` regimen) for a child's
weight and age, for the summary to write.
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


def _band_average(band: str, sex: str, cfg: dict[str, Any]) -> float:
    """The band's rate of all presentations, each year of age alike: for 0-4, a fifth at the
    rate under 1 and four fifths at that of 1-4."""
    first, last = _band_months(band)
    ages = range(first // 12, last // 12)
    return sum(band_rate(years, sex, cfg) for years in ages) / len(ages)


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
    and `sex` it is open to (its age span and condition are the caller's to check). Unrestricted:
    the child's own rate x weight / 100 x `home`. Restricted by age or condition: the band's
    average rate x weight / 100 x `home` / `open_share`. 0 where the band gives it no weight."""
    p = cfg["presentations"][key]
    band = band_of(years)
    weight = float(p["weights"].get(band, 0.0))
    if weight == 0:
        return 0.0
    share = float(p["home"]) * weight / 100
    if not {"months", "days", "condition"} & set(p):
        return band_rate(years, sex, cfg) * share
    return _band_average(band, sex, cfg) * share / open_share(key, band, sex, cfg, conditions)


def given_mg(given: dict[str, Any], kg: float, years: int) -> float | None:
    """The milligrams of one dose of `given` (a presentation's `given`, or a regimen of its
    `continues`) for a child of `kg` and `years`: `mg_per_kg` x kg rounded to 0.1 mg, at most
    `max_mg`; or, with `by_weight` ([[from kg, mg], ...], ascending), the dose of the heaviest
    band the child has reached. None where none is given: under `from_years`, or lighter than
    the first band. The summary then writes the department line of `department_young`."""
    if years < given.get("from_years", 0):
        return None
    if "by_weight" in given:
        doses = [float(mg) for least, mg in given["by_weight"] if kg >= least]
        return doses[-1] if doses else None
    return min(round(float(given["mg_per_kg"]) * kg, 1), float(given["max_mg"]))
