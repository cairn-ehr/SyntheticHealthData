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

import csv
import hashlib
import random
import tomllib
from dataclasses import dataclass
from datetime import date
from functools import cache
from importlib.resources import files
from typing import Any

from synthetichealthdata.cohort import childdata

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
def remote_parameters() -> dict[str, Any]:
    """`data/remote.toml`: the communities a remote practice can be in, and their people
    (`CohortSpec.remote`). Nothing reads it for an ordinary cohort."""
    text = files("synthetichealthdata.data").joinpath("remote.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def name_pool() -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    """(female given names, male given names, surnames) from the bundled name lists.

    `cohort/namelist.py` builds `data/given_names.csv` and `data/surnames.csv` from counts
    of names that governments publish. Given names and surnames are drawn independently.
    """
    given = _name_rows("given_names.csv")
    female = tuple(r["name"] for r in given if r["sex"] == "female")
    male = tuple(r["name"] for r in given if r["sex"] == "male")
    return female, male, tuple(r["name"] for r in _name_rows("surnames.csv"))


def _name_rows(file: str) -> list[dict[str, str]]:
    """The rows of a bundled name list, without its `#` comment lines."""
    text = files("synthetichealthdata.data").joinpath(file).read_text("utf-8")
    return list(csv.DictReader(line for line in text.splitlines() if not line.startswith("#")))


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
    share of adults with a condition is higher (about 92% at 0.8). Children's conditions are
    drawn apart, at their own prevalences (child_conditions.toml)."""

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
    children.toml), or of a remote community's residents ([ages] in remote.toml); 0 gives an
    adult cohort."""
    remote: str | None = None
    """None for an ordinary cohort. The name of a community of `data/remote.toml` makes the
    cohort the one clinic of that remote Aboriginal and Torres Strait Islander community: its
    patients live there and have its residents' status, origin and ages (`cohort/remote.py`)."""
    glomerular_disease: float = 1.0
    """1 for the published rates of new IgA nephropathy and ANCA-associated vasculitis in adults,
    0 for none; other values, up to 1000, multiply the rates, for a test that needs such patients.
    A patient drawn at one value has the disease on the same day at every higher one
    (`cohort/glomerular.py`). None in a remote community."""

    def __post_init__(self) -> None:
        if not 0 <= self.glomerular_disease <= 1000:  # nor "nan", which is in no range
            raise ValueError(
                f"glomerular_disease must be from 0 to 1000, not {self.glomerular_disease}"
            )


def child_share(spec: CohortSpec) -> float:
    """The share of the cohort's patients who are children."""
    share = spec.child_share
    if share is None and spec.remote is not None:
        share = float(remote_parameters()["ages"]["child_share"])
    elif share is None:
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
