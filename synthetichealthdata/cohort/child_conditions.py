"""A child's long-term conditions: asthma (severe in some), eczema, food allergy, allergic
rhinitis, ADHD, a teenager's anxiety and depression, and type 1 diabetes.

Pure functions over child_conditions.toml (`cfg`, the whole file) and a stream. Each condition
has a course: the day it was diagnosed and, for some, the day it resolved. Its onset follows a
curve of the cumulative share diagnosed by each age, and its remission a curve of the share in
remission by the years since diagnosis; `prevalence_at` gives the share with it current at an
age, which a test holds to the figures the research cites. ADHD, anxiety, depression and type 1
diabetes have a `Treatment`: the medicine started at diagnosis, when it stops, and whether the
GP reviews them.
What a course puts in the record (the GP's visits, the medicines, the allergy list) is drawn in
condition_visits.py. The research is in
"research_notes/Children, November 2026/childhood_conditions.md".
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from itertools import pairwise
from typing import Any

from synthetichealthdata.cohort.immunisation import Risk
from synthetichealthdata.cohort.spec import weighted

YEAR_DAYS = 365.25
Curve = list[list[float]]
"""[[x, share], ...], ascending in x, linear between the points and flat beyond the last."""


@dataclass(frozen=True)
class Course:
    """One condition of one child, from diagnosis to resolution."""

    condition: str
    """A key of [conditions] in child_conditions.toml."""
    onset: date
    resolved: date | None
    adrenaline: bool = False
    """For a food allergy: whether the child is given an adrenaline device for it."""
    reaction: str | None = None
    """For a food allergy: the reaction the allergy list records."""
    severe: bool = False
    """For asthma: whether it is severe, for as long as the asthma lasts. A severe child takes
    the regimens marked `severe` and is medically at risk for influenza."""


def at(curve: Curve, x: float) -> float:
    """The curve's share at `x`: 0 before its first point, its last share after its last."""
    if not curve or x < curve[0][0]:
        return 0.0
    for (x0, y0), (x1, y1) in pairwise(curve):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x1 > x0 else y1
    return curve[-1][1]


def inverse(curve: Curve, share: float) -> float | None:
    """The first `x` at which the curve reaches `share`, or None where it never does."""
    if not curve or share > curve[-1][1]:
        return None
    for (x0, y0), (x1, y1) in pairwise(curve):
        if share <= y1:
            return x0 + (x1 - x0) * (share - y0) / (y1 - y0) if y1 > y0 else x0
    return curve[0][0]


def onset_curve(c: dict[str, Any], sex: str) -> Curve:
    """A condition's onset curve for a sex: its own for each sex, or one for both."""
    onset = c["onset"]
    curve: Curve = onset[sex] if isinstance(onset, dict) else onset
    return curve


def prevalence_at(c: dict[str, Any], sex: str, years: float, factor: float = 1.0) -> float:
    """The share of children of `years` with the condition current: diagnosed by then and not
    yet in remission. `factor` scales the onset curve, as `draw_course` does."""
    onset, remission, step = onset_curve(c, sex), c.get("remission", []), 0.01
    total, x = 0.0, 0.0
    while x < years:
        new = (at(onset, min(x + step, years)) - at(onset, x)) * factor
        total += new * (1 - at(remission, years - x - step / 2))
        x += step
    return total


def treated_at(c: dict[str, Any], t: dict[str, Any], sex: str, years: float) -> float:
    """The share of children of `years` on the medicine of treatment `t` ([treatment]): what
    `draw_treatment` gives over many children diagnosed on condition `c`'s onset curve, a
    share `t["share"]` starting at diagnosis and stopping on `t["stops"]` by age at starting."""
    onset, step = onset_curve(c, sex), 0.01
    total, x = 0.0, 0.0
    while x < years:
        started = min(x + step / 2, years)
        new = at(onset, min(x + step, years)) - at(onset, x)
        total += new * t["share"] * (1 - at(by_age(t["stops"], started), years - started))
        x += step
    return total


def sex_factor(c: dict[str, Any], sex: str) -> float:
    """`boys` is how many times a girl's risk a boy's is; the factors keep the curve's mean."""
    boys = float(c.get("boys", 1.0))
    return (2 * boys if sex == "male" else 2.0) / (1 + boys)


def eczema_factor(c: dict[str, Any], infant_eczema: bool, eczema: dict[str, Any]) -> float:
    """How a food allergy's risk follows eczema before 2 years ([conditions]
    `with_infant_eczema`, a risk ratio), keeping the curve's mean over all children."""
    k = float(c.get("with_infant_eczema", 1.0))
    q = at(onset_curve(eczema, "male"), 2.0)
    return (k if infant_eczema else 1.0) / (k * q + 1 - q)


def draw_course(
    rng: random.Random, key: str, birth: date, c: dict[str, Any], sex: str, factor: float
) -> Course | None:
    """The condition's course for a child born on `birth`, or None where they never have it.
    Every draw is taken whether or not the child has it."""
    u, v, w, r = rng.random(), rng.random(), rng.random(), rng.random()
    other = weighted(rng, c["reactions"]) if "reactions" in c else None
    years = inverse(onset_curve(c, sex), u / factor)
    if years is None:
        return None
    onset = birth + timedelta(days=round(years * YEAR_DAYS))
    after = inverse(c.get("remission", []), v)
    resolved = None if after is None else onset + timedelta(days=max(1, round(after * YEAR_DAYS)))
    reaction = "anaphylaxis" if r < c.get("anaphylaxis", 0.0) else other
    # `w` decides the one yes-or-no a condition has: a food allergy's device, asthma's severity.
    # An allergy recorded as anaphylaxis always brings a device (ASCIA; the maintainer, #59).
    adrenaline = w < c.get("adrenaline", 0.0) or reaction == "anaphylaxis"
    severe = w < c.get("severe", 0.0)
    return Course(key, onset, resolved, adrenaline, reaction, severe)


def draw_courses(
    rng: random.Random, birth: date, sex: str, end: date, cfg: dict[str, Any]
) -> list[Course]:
    """Every condition a child has been diagnosed with before `end`, in the file's order:
    eczema before the food allergies, which follow eczema before 2 years (diagnosed before
    `end` or not). A resolution on or after `end` is not yet known."""
    conditions = cfg["conditions"]
    out: list[Course] = []
    infant_eczema = False
    for key, c in conditions.items():
        factor = sex_factor(c, sex)
        if "with_infant_eczema" in c:
            factor *= eczema_factor(c, infant_eczema, conditions["eczema"])
        cohort = c.get("born_from")
        if cohort and birth.year >= cohort[0]:
            factor *= cohort[1]
        course = draw_course(rng, key, birth, c, sex, factor)
        if key == "eczema" and course is not None:
            infant_eczema = course.onset < birth + timedelta(days=round(2 * YEAR_DAYS))
        if course is None or course.onset >= end:
            continue
        if course.resolved is not None and course.resolved >= end:
            course = replace(course, resolved=None)
        out.append(course)
    return out


def influenza_risks(courses: Sequence[Course], cfg: dict[str, Any]) -> list[Risk]:
    """The periods in which a child's conditions put them medically at risk for influenza, each
    with the share given the vaccine in a season ([conditions] `influenza_uptake`): type 1
    diabetes from diagnosis, and asthma while it lasts where it is severe (a condition with a
    `severe` share is a risk only for the children who have it severe)."""
    out: list[Risk] = []
    for c in courses:
        cc = cfg["conditions"][c.condition]
        if "influenza_uptake" in cc and (c.severe or "severe" not in cc):
            out.append((c.onset, c.resolved, cc["influenza_uptake"]))
    return out


def asthma_band(years: int, cfg: dict[str, Any]) -> str:
    """The Asthma Handbook's age band of a child: "1-5", "6-11" or "12-17"."""
    bands = cfg["asthma"]["bands"]
    # A diagnosis at 1.0 years can fall a day before the first birthday (a 29 February).
    return str(next((b for b in bands if years >= int(b.split("-")[0])), bands[-1]))


def asthma_medicines(
    rng: random.Random, years: int, cfg: dict[str, Any], severe: bool = False
) -> list[str]:
    """The medicines (keys of [medicines]) of the regimen a child of `years` is put on, drawn
    among the regimens of the child's age band and severity. A medicine not yet given at this
    age (`from_years`) is left out: montelukast before 2."""
    band = cfg["asthma"]["regimens"][asthma_band(years, cfg)]
    shares = {k: r["share"] for k, r in band.items() if r.get("severe", False) == severe}
    keys: list[str] = band[weighted(rng, shares)]["medicines"]
    return [k for k in keys if years >= cfg["medicines"][k].get("from_years", 0)]


def asthma_keys(cfg: dict[str, Any]) -> set[str]:
    """Every medicine (key of [medicines]) any asthma regimen gives."""
    return {
        k for band in cfg["asthma"]["regimens"].values() for r in band.values()
        for k in r["medicines"]
    }  # fmt: skip


def eczema_steroid(rng: random.Random, years: int, cfg: dict[str, Any]) -> str:
    """The topical steroid (a key of [medicines]) written at diagnosis."""
    table = cfg["eczema"]["under_2" if years < 2 else "from_2"]
    return str(weighted(rng, table))


def adrenaline_device(kg: float, cfg: dict[str, Any]) -> str:
    """The adrenaline device (a key of [medicines]) for a child of `kg`."""
    low, high = cfg["food_allergy"]["devices"]
    return str(high if kg >= cfg["food_allergy"]["larger_from_kg"] else low)


@dataclass(frozen=True)
class Treatment:
    """The medicine of one child's condition, from [treatment] in child_conditions.toml."""

    medicine: str | None
    """The key of [medicines] started at diagnosis, or None where none is."""
    stops: date | None
    """The day the medicine is stopped, or None where it is taken through childhood."""
    reviewed: bool
    """Whether the GP reviews the condition: for ADHD only while writing its scripts."""


def by_age(table: dict[str, Any], years: float) -> Any:
    """The entry for `years` of a table keyed by the first year of each age band."""
    return table[max((k for k in table if int(k) <= years), key=int, default=min(table, key=int))]


def draw_treatment(
    rng: random.Random, c: Course, birth: date, state: str, cfg: dict[str, Any]
) -> Treatment | None:
    """The treatment of course `c` for a child born on `birth` in `state`, or None for a
    condition without one (no draw is taken then). Otherwise every draw is taken whether or
    not a medicine is started, so that whether one is started does not shift the draws that
    follow in this child's stream."""
    name = cfg["conditions"][c.condition].get("treatment")
    if name is None:
        return None
    t, years = cfg["treatment"][name], (c.onset - birth).days / YEAR_DAYS
    u, v, w = rng.random(), rng.random(), rng.random()
    medicine = weighted(rng, by_age(t["medicines"], years))
    scripted = t.get("reviewed_while_scripted", False)
    if u >= t["share"]:
        return Treatment(None, None, not scripted)
    after = inverse(by_age(t["stops"], years), v) if "stops" in t else None
    stops = None if after is None else c.onset + timedelta(days=max(1, round(after * YEAR_DAYS)))
    scripts = t.get("gp_scripts")
    by_gp = scripts is None or w < scripts.get(state, scripts["default"])
    return Treatment(medicine, stops, by_gp or not scripted)
