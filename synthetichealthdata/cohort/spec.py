"""What a cohort is drawn from: its specification, its parameters and its random streams.

Every other module of the generator reads these, and this one reads none of them, so it can be
imported from anywhere without a circular import.

- `CohortSpec` says which cohort is wanted: the seed, how many patients, the day it ends.
- `parameters()` is `data/cohort.toml`, read once. Every clinical value lives there, never in code.
- `stream(seed, ...)` gives each draw a random stream of its own, named by its labels. That is
  what makes a cohort deterministic: the same seed gives the same cohort, and a patient does not
  change when the cohort grows or when another part of the record is drawn differently.
"""

from __future__ import annotations

import hashlib
import random
import sqlite3
import tomllib
from dataclasses import dataclass
from datetime import date
from functools import cache
from importlib.resources import files
from pathlib import Path
from typing import Any

from synthetichealthdata.cohort import childdata

SEED_DIR = Path(__file__).resolve().parents[2] / "seed_data"
NAMES_DB = SEED_DIR.parent / "address_book.db"
ZONES = {
    "NSW": "Australia/Sydney",
    "ACT": "Australia/Sydney",
    "VIC": "Australia/Melbourne",
    "QLD": "Australia/Brisbane",
    "SA": "Australia/Adelaide",
    "WA": "Australia/Perth",
    "TAS": "Australia/Hobart",
    "NT": "Australia/Darwin",
}
STREETS = (
    "Banksia",
    "Wattle",
    "Jacaranda",
    "Ironbark",
    "Grevillea",
    "Bottlebrush",
    "Waratah",
    "Kurrajong",
    "Boronia",
    "Callistemon",
    "Melaleuca",
    "Casuarina",
)
STREET_KINDS = ("Street", "Road", "Avenue", "Court", "Crescent", "Drive", "Place")


@cache
def parameters() -> dict[str, Any]:
    text = files("synthetichealthdata.data").joinpath("cohort.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def name_pool() -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    """(female given names, male given names, surnames) from the bundled name list.

    Given names and surnames are drawn independently, so no output pairs a row's names.
    """
    with sqlite3.connect(f"file:{NAMES_DB}?mode=ro", uri=True) as db:
        rows = db.execute("SELECT firstname, surname, gender FROM addresses").fetchall()
    female = tuple(sorted({g for f, _, sex in rows if sex == "F" and (g := _given(f))}))
    male = tuple(sorted({g for f, _, sex in rows if sex == "M" and (g := _given(f))}))
    surnames = tuple(sorted({s for _, s, _ in rows if s and _plausible(s)}))
    return female, male, surnames


def _plausible(name: str) -> bool:
    """One or two capitalised parts of two letters or more: drops entries like "A K"."""
    parts = name.split()
    return 1 <= len(parts) <= 2 and all(
        len(p) >= 2 and p[0].isupper() and all(c.isalpha() or c in "-'" for c in p) for p in parts
    )


def _given(name: str | None) -> str | None:
    first = (name or "").split()[:1]
    return first[0] if first and _plausible(first[0]) else None


def stream(seed: int, *parts: object) -> random.Random:
    key = ":".join(str(p) for p in (seed, *parts)).encode()
    return random.Random(int.from_bytes(hashlib.sha256(key).digest()[:8], "big"))


def weighted(rng: random.Random, options: dict[str, float]) -> str:
    keys = sorted(options)
    return rng.choices(keys, weights=[options[k] for k in keys])[0]


def _pick(u: float, options: dict[str, float]) -> str:
    """The option that a uniform draw `u` in [0, 1) lands on, as `weighted` chooses."""
    keys = sorted(options)
    target = u * sum(options[k] for k in keys)
    for k in keys:
        target -= options[k]
        if target < 0:
            return k
    return keys[-1]


@dataclass(frozen=True)
class CohortSpec:
    seed: int = 1
    patients: int = 100
    as_of: date = date(2026, 11, 1)
    history_years: float = 3.0
    chronic_share: float = 0.8
    """Share of the adults redrawn until they have at least one of the conditions: the
    patients a practice sees, not the population. Some of the rest have one by chance, so the
    share of adults with a condition is higher (about 92% at 0.8). Children have none yet."""

    identity_noise: float = 0.0
    """0 for clean identities: every message carries the practice's own record. 1 for the
    rates of [identity] in cohort.toml: each laboratory, imaging practice, clinic and
    hospital holds its own registration of a patient and sends under it, some people are
    registered twice, some facts are missing, a few people have only one name. Other values
    scale the rates."""
    practices: int | None = None
    """How many practices the patients come from. None takes the number a cohort of this size
    would come from ([practice] in cohort.toml: one practice for up to about 4,000 adults)."""
    child_share: float | None = None
    """Share of patients who are under 18. None takes the share of GP attenders ([population] in
    children.toml); 0 gives an adult cohort."""


def child_share(spec: CohortSpec) -> float:
    """The share of the cohort's patients who are children."""
    share = spec.child_share
    if share is None:
        share = float(childdata.parameters()["population"]["share"])
    if not 0 <= share <= 1:
        raise ValueError(f"child_share must be from 0 to 1, not {share}")
    return share


def is_child(spec: CohortSpec, index: int) -> bool:
    """Whether patient number `index` is a child: from a stream of its own, so it does not
    depend on the size of the cohort."""
    return stream(spec.seed, "child", index).random() < child_share(spec)


def _band(age: int) -> int:
    bounds = parameters()["age_bands"]
    for i in range(len(bounds) - 1):
        if bounds[i] <= age < bounds[i + 1]:
            return i
    return len(bounds) - 2
