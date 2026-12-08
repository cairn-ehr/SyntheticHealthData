"""A child's admissions to a ward from the emergency department: how often each presentation
brings one, the course the ward gives, and how long the child stays.

Pure functions over ed.toml (`ed`, from `childdata.ed()`), ward.toml (`ward`, from
`childdata.ward()`) and child_conditions.toml (`conditions`). The design is
docs/superpowers/specs/2026-12-08-children-admissions-design.md, "The rate" and "The stay"; the
research is "research_notes/Children, November 2026/admissions.md".

A presentation the department also sends home (an ed.toml one) is admitted at the rate its visits
do not end in going home: the same Poisson process as ed_visits.presentation_rate, with the same
weights, age spans, conditions and open shares, taken x (1 - home) where 4c takes x home. So home
and admitted together come as often as the presentation's weight says. The newborn's fever is
ward.toml's alone, with `home` 0: every one is admitted.
"""

from __future__ import annotations

import random
from typing import Any

from synthetichealthdata.cohort.acute import MONTH_DAYS, band_of
from synthetichealthdata.cohort.ed_visits import _LAST_MONTH, _band_average, band_rate, open_share


def admission_rate(
    key: str,
    years: int,
    sex: str,
    ed: dict[str, Any],
    ward: dict[str, Any],
    conditions: dict[str, Any],
) -> float:
    """Admissions a year for presentation `key` for a child of `years` and `sex`.

    `key` is a key of ward.toml's [presentations]. Its weights, age span (`months` or `days`),
    `condition` and `home` are ed.toml's where ed.toml has it, else ward.toml's own (the
    newborn's fever). The rate is the one ed_visits.presentation_rate draws, before its x `home`:
    unrestricted, the child's own rate x weight / 100; restricted by age or condition, the band's
    average rate x weight / 100 / `open_share`. Then x (1 - `home`), the share admitted.

    0 where the band gives it no weight (or it has none: the infant whose pneumonia is not
    settling comes only from the GP's review, route 4), and 0 in a year of age its span does not
    reach, so that the newborn's fever comes only in the first year. Whether the child has the
    condition on the day is the caller's to check, as the day within the span is.
    """
    p = ed["presentations"].get(key) or ward["presentations"][key]
    band = band_of(years)
    weight = float(p.get("weights", {}).get(band, 0.0))
    if weight == 0 or not _reaches(p, years):
        return 0.0
    share = (1 - float(p["home"])) * weight / 100
    if not {"months", "days", "condition"} & set(p):
        return band_rate(years, sex, ed) * share
    # open_share reads the presentation from its cfg: give it this one, wherever it is from.
    own = {"presentations": {key: p}}
    return _band_average(band, sex, ed) * share / open_share(key, band, sex, own, conditions)


def _reaches(p: dict[str, Any], years: int) -> bool:
    """Whether presentation `p`'s age span ([from, to) in `months`, or `days`) reaches into the
    year of age `years` at all."""
    if "days" in p:
        low, high = (d / MONTH_DAYS for d in p["days"])
    else:
        low, high = p.get("months", [0, _LAST_MONTH])
    return bool(min(high, 12 * years + 12) > max(low, 12 * years))


def draw_course(rng: random.Random, p: dict[str, Any]) -> str:
    """A course key of ward.toml's presentation `p`, drawn by the shares of its [courses], the
    keys in sorted order. It takes exactly one `rng.random()`."""
    keys = sorted(p["courses"])
    return str(rng.choices(keys, [p["courses"][k]["share"] for k in keys])[0])


def stay_hours(rng: random.Random, course: dict[str, Any]) -> float:
    """Hours from arrival in the department to discharge from the ward: a row of the course's
    `stay_hours` ([[from, to, share], ...]) drawn by its share, then an hour drawn evenly within
    it. Two draws, always."""
    rows = course["stay_hours"]
    low, high, _ = rng.choices(rows, [share for _, _, share in rows])[0]
    return rng.uniform(low, high)
