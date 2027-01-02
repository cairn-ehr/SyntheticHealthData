"""The practices of a cohort: where they are, their GPs and nurses, and the laboratories they use.

Practices are sized for the adults a cohort is expected to hold, so the number of practices and
of GPs follows from the number of adult patients ([practice] in cohort.toml); the cohort's
children are on the same practices' books. Practices are placed by state in proportion to
population, and within a state by the people the Census counted in each suburb's postal area.
"""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass
from functools import cache
from importlib.resources import files
from typing import Any

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.model import Clinician

PRACTICE_KINDS = ("Medical Centre", "Family Practice", "Medical Practice", "Family Medical Centre")


@dataclass(frozen=True)
class Locality:
    suburb: str
    state: str
    postcode: str
    people: int
    remoteness: str = ""
    """The ABS's remoteness area, such as "Major Cities"; empty where the data has none."""

    @property
    def city(self) -> bool:
        """Whether it is in a major city; the four other areas are "elsewhere"."""
        return self.remoteness == "Major Cities"


@dataclass(frozen=True)
class Practice:
    name: str
    locality: Locality
    gps: tuple[Clinician, ...]
    nurses: tuple[Clinician, ...]
    """The practice nurses who give and note the children's immunisations; never empty."""
    workloads: tuple[float, ...]
    """Each GP's share of a full-time load, by which patients are shared among them."""
    laboratories: tuple[str, ...]
    """The main laboratory first, then the other one the practice's patients use."""
    catchment: tuple[Locality, ...]
    """The practice's own suburb first, then the nearest ones patients also come from."""


@cache
def localities() -> tuple[Locality, ...]:
    """Every suburb a practice or patient can be placed in (data/localities.csv)."""
    text = files("synthetichealthdata.data").joinpath("localities.csv").read_text("utf-8")
    rows = csv.DictReader(line for line in text.splitlines() if not line.startswith("#"))
    return tuple(
        Locality(r["suburb"], r["state"], r["postcode"], int(r["people"]), r.get("remoteness", ""))
        for r in rows
    )


def number_of_practices(patients: int, cfg: dict[str, Any]) -> int:
    """How many practices a cohort of this many adult patients comes from."""
    gps = patients / float(cfg["adults_per_gp_fte"]) / float(cfg["fte_per_gp"])
    return max(1, round(gps / float(cfg["gps_per_practice"])))


def _nearby(home: Locality, count: int) -> tuple[Locality, ...]:
    """The suburbs of the same state nearest to `home` by postcode, nearest first."""
    others = [x for x in localities() if x.state == home.state and x != home]
    others.sort(key=lambda x: (abs(int(x.postcode) - int(home.postcode)), x.suburb))
    return tuple(others[:count])


def draw_practice(
    rng: random.Random,
    cfg: dict[str, Any],
    states: dict[str, float],
    patients: float,
    names: tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]],
    streets: tuple[str, ...],
    taken: set[str],
    nurse_cfg: dict[str, Any],
    home: Locality | None = None,
    kinds: tuple[str, ...] = PRACTICE_KINDS,
) -> Practice:
    """One practice with about `patients` adult patients. `taken` holds the names already
    used in the cohort: an organisation's identifier is derived from its name, so two
    practices must never share one.

    `home` places the practice instead of the draw, and its patients all live there: a remote
    community's clinic (`cohort/remote.py`), which `kinds` names.
    """
    female, male, surnames = names
    if home is None:
        state = rng.choices(sorted(states), weights=[states[s] for s in sorted(states)])[0]
        pool = [x for x in localities() if x.state == state]
        home = rng.choices(pool, weights=[x.people for x in pool])[0]
        near = _nearby(home, int(cfg["nearby_suburbs"]))
    else:
        state, near = home.state, ()
    name = f"{home.suburb} {rng.choice(kinds)}"
    while name in taken:
        name = f"{rng.choice(streets)} {rng.choice(('Street', 'Road'))} {name}"
    taken.add(name)
    count = max(1, round(patients / cfg["adults_per_gp_fte"] / cfg["fte_per_gp"]))
    gps = tuple(
        Clinician(
            family=rng.choice(surnames),
            given=rng.choice(female if rng.random() < cfg["female_gp_share"] else male),
            provider_number=ids.provider_number(rng),
            hpii=ids.hpii(rng),
            practice=name,
        )
        for _ in range(count)
    )
    # Workloads from three sessions a week to full time; their mean is near fte_per_gp.
    workloads = tuple(rng.uniform(0.45, 1.0) for _ in gps)
    networks = cfg["laboratories"]
    ordered = sorted(networks)
    main = rng.choices(ordered, weights=[networks[n] for n in ordered])[0]
    other = rng.choice([n for n in ordered if n != main])
    # Drawn last so that nothing drawn above moves.
    nurses = tuple(
        Clinician(
            family=rng.choice(surnames),
            given=rng.choice(female if rng.random() < nurse_cfg["female_nurse_share"] else male),
            provider_number="",
            hpii=ids.hpii(rng),
            practice=name,
            role="practice_nurse",
        )
        for _ in range(max(1, round(len(gps) * nurse_cfg["nurses_per_gp"])))
    )
    return Practice(
        name=name,
        locality=home,
        gps=gps,
        nurses=nurses,
        workloads=workloads,
        laboratories=(f"{main} {state}", f"{other} {state}"),
        catchment=(home, *near),
    )
