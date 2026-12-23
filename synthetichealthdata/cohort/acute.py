"""A child's acute illnesses: how many a child brings to the GP, which, and the doses written.

Pure functions over acute.toml (`cfg`, the whole file) and a stream. `draw_illnesses` decides
each illness and its course; `prescription` writes a medicine for the child's weight. The visits
and notes are drawn from them in acute_visits.py. The research is in
"research_notes/Children, November 2026/acute_episodes.md".
"""

from __future__ import annotations

import math
import random
from collections.abc import Collection
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

from synthetichealthdata.cohort.spec import weighted
from synthetichealthdata.cohort.visits import _poisson
from synthetichealthdata.cohort.workdays import working_day

BANDS = (("0-4", 0), ("5-9", 5), ("10-14", 10), ("15-17", 15))
"""The age bands of acute.toml, by the first year of each."""
MONTH_DAYS = 30.4375
TIMES = {1: "once daily", 2: "twice daily", 3: "three times daily", 4: "four times daily"}


@dataclass(frozen=True)
class Illness:
    """One acute illness, as first seen by the GP, and how it went on."""

    day: date
    presentation: str
    """A key of [presentations] in acute.toml."""
    days_ill: int
    """Days ill before the first visit; the history states it where its wording has `{days}`."""
    febrile: bool
    treatment: str | None
    """The medicine chosen, a key of the presentation's treatments; None for none. A medicine
    not given at the child's weight is chosen but not written (acute_visits.py)."""
    review: date | None
    """The day of the review the first note asks for, or None."""
    reviewed: bool
    """Whether the child came back for it: a review not attended is left open."""
    settling: bool
    """At the review: whether the illness is settling."""


def band_of(years: int) -> str:
    return next(band for band, low in reversed(BANDS) if years >= low)


def first_visits_per_year(band: str, sex: str | None, cfg: dict[str, Any]) -> float:
    """First visits for an acute illness a child of the band makes in a year: the band's acute
    visits, less the reviews that the band's mix of presentations brings ([visits] in
    acute.toml). A girl of 15 to 17 comes `girls_15_17` times as often as a boy, keeping the
    band's rate between them; sex None gives the band's rate."""
    v, presentations = cfg["visits"], cfg["presentations"]
    weights = {k: p["weights"].get(band, 0.0) for k, p in presentations.items()}
    reviews = sum(w * presentations[k]["review"] for k, w in weights.items())
    reviews /= sum(weights.values())
    rate: float = v["per_year"][band] * v["acute_share"] / (1 + reviews * v["review_attended"])
    if band == "15-17" and sex is not None:
        g = float(v["girls_15_17"])
        rate *= 2 * (g if sex == "female" else 1) / (1 + g)
    return rate


def _years(birth: date, day: date) -> int:
    return day.year - birth.year - ((day.month, day.day) < (birth.month, birth.day))


def _season(day: date) -> str | None:
    """Southern hemisphere: winter June to August, summer December to February."""
    return {6: "winter", 7: "winter", 8: "winter", 12: "summer", 1: "summer", 2: "summer"}.get(
        day.month
    )


def histories(p: dict[str, Any], months: float, tells_from: float) -> list[str]:
    """The histories a presentation's note may give a child of `months`: none that states a
    fever under 3 months, as a GP sends a febrile infant to hospital ([visits] in acute.toml).
    `tells_from` is the age in months from which a child can say what hurts: a younger child's
    come from `history_young`, what the parent has seen, where the presentation has one."""
    young = months < tells_from and "history_young" in p
    return [
        h for h in p["history_young" if young else "history"] if months >= 3 or "fever" not in h
    ]


def _illness(
    rng: random.Random,
    birth: date,
    day: date,
    end: date,
    busy: Collection[date],
    cfg: dict[str, Any],
    key: str | None = None,
) -> Illness:
    """One illness on `day`: of the presentation `key`, or one drawn from the mix."""
    v = cfg["visits"]
    months = (day - birth).days / MONTH_DAYS
    band, season = band_of(_years(birth, day)), _season(day)
    options: dict[str, float] = {}
    for name, p in cfg["presentations"].items():
        low, high = p.get("months", [0, 216])
        weight = float(p["weights"].get(band, 0.0))
        if low <= months < high and weight > 0 and histories(p, months, v["tells_from_months"]):
            options[name] = weight * (v["season"][season] if season and p.get("respiratory") else 1)
    key = key or weighted(rng, options)
    p = cfg["presentations"][key]
    # Every draw is taken whatever the earlier ones gave.
    days_ill = rng.randint(*v["days_ill"])
    # An infant under 3 months with a fever is sent to hospital, not treated at the practice
    # (acute.toml, [visits]); those referrals are left for the emergency department's letters.
    febrile = rng.random() < p["febrile"] and months >= 3
    u, treatment, total = rng.random(), None, 0.0
    for name, t in p.get("treatments", {}).items():
        total += t["share"]
        if treatment is None and u < total:
            treatment = name
    planned, after = rng.random() < p["review"], rng.randint(*p["review_days"])
    attended, settling = rng.random() < v["review_attended"], rng.random() >= v["not_settling"]
    review = working_day(day + timedelta(days=after)) if planned else None
    while review is not None and review in busy:
        review = working_day(review + timedelta(days=1))
    return Illness(
        day=day,
        presentation=key,
        days_ill=days_ill,
        febrile=febrile,
        treatment=treatment,
        review=review,
        reviewed=review is not None and review < end and attended,
        settling=settling,
    )


def draw_flares(
    rng: random.Random,
    birth: date,
    periods: list[tuple[date, date]],
    rate: float,
    busy: Collection[date],
    cfg: dict[str, Any],
) -> list[Illness]:
    """The asthma flares a child brings to the GP: a Poisson count of `rate` a year in each
    of `periods` (from, before; the days asthma is current within the history), each on a
    working day that is not `busy` nor an earlier flare's day or review."""
    out: list[Illness] = []
    taken = set(busy)
    for start, end in periods:
        for _ in range(_poisson(rng, rate * (end - start).days / 365.25)):
            day = working_day(start + timedelta(days=rng.randrange(max(1, (end - start).days))))
            while day in taken:
                day = working_day(day + timedelta(days=1))
            if day < end:
                flare = _illness(rng, birth, day, end, taken, cfg, "asthma_flare")
                out.append(flare)
                taken.update(d for d in (flare.day, flare.review) if d is not None)
    return sorted(out, key=lambda i: i.day)


def draw_illnesses(
    rng: random.Random,
    birth: date,
    sex: str,
    start: date,
    end: date,
    busy: Collection[date],
    cfg: dict[str, Any],
) -> list[Illness]:
    """The acute illnesses a child brings to the GP from `start` to before `end`, oldest first:
    a Poisson count in each 30 days at the rate of the child's age then, each on a working day
    that is not one of `busy` (the days of the nurse's visits, the condition visits and the
    asthma flares: a sick child is not vaccinated), and so is its review. Nor is it the day or
    the review of an earlier illness: a practice sees a child once a day (issue 55)."""
    out: list[Illness] = []
    taken = set(busy)
    block = start
    while block < end:
        length = min(30, (end - block).days)
        rate = first_visits_per_year(band_of(_years(birth, block)), sex, cfg)
        for _ in range(_poisson(rng, rate * length / 365.25)):
            day = working_day(block + timedelta(days=rng.randrange(length)))
            while day in taken:
                day = working_day(day + timedelta(days=1))
            if day < end:
                illness = _illness(rng, birth, day, end, taken, cfg)
                out.append(illness)
                taken.update(d for d in (illness.day, illness.review) if d is not None)
        block += timedelta(days=length)
    return sorted(out, key=lambda i: i.day)


def not_settling(
    p: dict[str, Any], care: str | None, days: int, months: float, cfg: dict[str, Any]
) -> tuple[str, str]:
    """The plan line of a review that finds the illness not settling and starts nothing new,
    and which of [unsettled] in acute.toml it is. `p` is the presentation, `care` the medicine
    the child is on (None: supportive care), `days` the days since the first visit, `months`
    the child's age. A child on a medicine and younger than the presentation's
    `hospital_under_months` is sent to hospital; otherwise the line goes by the timing."""
    words = cfg["unsettled"]
    if care and months < p.get("hospital_under_months", 0):
        key = "hospital"
    else:
        key = "early" if days <= words["early_days"] else "late"
    return words[key].format(care=care or "supportive care", days=days), key


def second_line(
    p: dict[str, Any], on: list[str], key: str, days: int, cfg: dict[str, Any]
) -> tuple[str, dict[str, Any], str] | None:
    """What a review not settling does with the presentation's `second` medicine (acute.toml),
    where it has one: only at a `late` review (`key`, of `not_settling`) of a child still on the
    medicine it follows (`on`, the medicines running). The plan line, the second medicine's
    regimen, and which line of [unsettled] it is: `changed` stops the first, `added` keeps it.
    None where the review starts nothing."""
    second = p.get("second")
    if key != "late" or not second or second["after"] not in on:
        return None
    kind = "changed" if second["replaces"] else "added"
    words = cfg["unsettled"][kind]
    return words.format(care=" and ".join(on), drug=second["drug"], days=days), second, kind


def _count(n: int, unit: str) -> str:
    return f"{n} {unit}" + ("" if n == 1 else "s")


def prescription(
    drug: str,
    regimen: dict[str, Any],
    kg: float,
    years: int,
    indigenous: bool,
    cfg: dict[str, Any],
) -> tuple[str, str | None, str, str | None] | None:
    """(form, strength, directions, PBS item) of `drug` for a child of `kg` and `years`, by the
    presentation's `regimen` and [medicines] in acute.toml; None where the medicine is not
    given at this weight. The PBS item is None for a private script, and the strength None for an
    injection, whose dose is in the directions."""
    med = cfg["medicines"][drug]
    days = regimen["days"]
    pbs = None if med.get("pbs_indigenous_only") and not indigenous else med.get("pbs")
    if "by_weight" in med:
        mg = next((mg for low, mg in reversed(med["by_weight"]) if kg >= low), None)
        if mg is None:
            return None
        # Half a wafer where the dose is half of one; as many doses as the pack holds, at most
        # `most_doses` (acute.toml, [medicines.ondansetron]).
        unit = med["unit_mg"]
        tablets = "half a tablet" if 2 * mg == unit else _count(mg // unit, "tablet")
        doses = min(med["most_doses"], med["pack"] * unit // mg)
        directions = (
            f"{tablets} ({mg} mg) on the tongue every 8 hours if vomiting,"
            f" up to {doses} doses in {days} days"
        )
        return med["form"], med["strength"], directions, pbs
    if "injection" in med:
        dose = next(dose for low, dose in reversed(med["injection"]) if kg >= low)
        return med["form"], None, f"{dose} IM, one dose", pbs
    if "directions" in med:
        return med["form"], med["strength"], med["directions"], pbs
    most = regimen["max_mg"]
    mg = min(regimen["mg_per_kg"] * kg, most)
    once = regimen["times"] == 1 and days == 1
    how = "once" if once else f"{TIMES[regimen['times']]} for {days} days"
    v = cfg["visits"]
    solid = years >= v["capsules_from_years"] or kg >= v["capsules_from_kg"]
    # A medicine without a liquid is given in capsules at any age (clindamycin, skin_sores.toml).
    if "capsule" in med and (solid or "liquids" not in med):
        unit, item = med["capsule"]
        n = max(1, min(round(mg / unit), most // unit))
        return (
            f"Capsule {unit} mg",
            f"{unit} mg",
            f"{_count(n, 'capsule')} ({n * unit} mg) {how}",
            item,
        )
    tablet = med.get("tablet")
    if solid and tablet and mg >= tablet["mg"]:  # a tablet is not cut: the liquid below one
        n = int(mg // tablet["mg"])
        directions = f"{_count(n, 'tablet')} ({n * tablet['mg']} mg) {how}"
        return tablet["form"], tablet["strength"], directions, tablet["pbs"]
    for liquid in med["liquids"]:
        per_ml = liquid["per_5_ml"] / 5
        # To the nearest half millilitre, never above the maximum.
        ml = max(0.5, round(mg / per_ml * 2) / 2)
        if ml * per_ml > most:
            ml = math.floor(most / per_ml * 2) / 2
        if ml <= 10:
            break
    directions = f"{ml:g} mL ({ml * per_ml:g} mg) {how}"
    return liquid["form"], liquid["strength"], directions, liquid["pbs"]
