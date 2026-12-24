"""The parameters of the cohort's children (children.toml), and the growth charts."""

from __future__ import annotations

import csv
import tomllib
from functools import cache
from importlib.resources import files
from typing import Any

from synthetichealthdata.cohort.diabetes_checks import checked


@cache
def parameters() -> dict[str, Any]:
    text = files("synthetichealthdata.data").joinpath("children.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def _immunisation_file() -> dict[str, Any]:
    text = files("synthetichealthdata.data").joinpath("immunisation.toml").read_text("utf-8")
    return tomllib.loads(text)


def schedule() -> tuple[dict[str, Any], ...]:
    """The [[dose]] rows of immunisation.toml: the schedule's dated eras."""
    return tuple(_immunisation_file()["dose"])


def influenza() -> dict[str, Any]:
    """The [influenza] table of immunisation.toml."""
    return dict(_immunisation_file()["influenza"])


@cache
def brands() -> frozenset[str]:
    """Every brand the schedule or the influenza program names."""
    tables = [r["brands"] for r in schedule()] + list(influenza()["brands"].values())
    return frozenset(brand for table in tables for brand in table)


Row = tuple[float, float, float, float]


@cache
def growth_table() -> dict[tuple[str, str], tuple[Row, ...]]:
    """(age in months, L, M, S) by (chart, sex), ascending in age: the WHO standards to 24
    months (data/growth_who.csv), then the CDC 2000 charts (data/growth_cdc.csv). Weight and
    height have two rows at 24 months, WHO's first."""
    table: dict[tuple[str, str], list[Row]] = {}
    for name in ("growth_who.csv", "growth_cdc.csv"):
        text = files("synthetichealthdata.data").joinpath(name).read_text("utf-8")
        for r in csv.DictReader(line for line in text.splitlines() if not line.startswith("#")):
            row = (float(r["months"]), float(r["L"]), float(r["M"]), float(r["S"]))
            table.setdefault((r["chart"], r["sex"]), []).append(row)
    # A stable sort by age alone keeps WHO's row at 24 months before CDC's.
    return {key: tuple(sorted(rows, key=lambda row: row[0])) for key, rows in table.items()}


@cache
def acute() -> dict[str, Any]:
    """acute.toml: a child's acute illnesses, and the medicines written for them."""
    text = files("synthetichealthdata.data").joinpath("acute.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def skin_sores() -> dict[str, Any]:
    """skin_sores.toml: the skin sores of the children of a remote community."""
    text = files("synthetichealthdata.data").joinpath("skin_sores.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def apsgn() -> dict[str, Any]:
    """apsgn.toml: post-streptococcal glomerulonephritis in the children of a remote community,
    and the adults who had it as children."""
    text = files("synthetichealthdata.data").joinpath("apsgn.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def conditions() -> dict[str, Any]:
    """child_conditions.toml: a child's long-term conditions, their medicines and visits."""
    text = files("synthetichealthdata.data").joinpath("child_conditions.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def letters() -> dict[str, Any]:
    """child_letters.toml: what a hospital or specialist writes back to a child's GP."""
    text = files("synthetichealthdata.data").joinpath("child_letters.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def ed() -> dict[str, Any]:
    """ed.toml: a child's emergency department visits, and the summaries sent to the GP."""
    text = files("synthetichealthdata.data").joinpath("ed.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def ward() -> dict[str, Any]:
    """ward.toml: a child's admissions to a ward, and the summaries the ward sends the GP."""
    text = files("synthetichealthdata.data").joinpath("ward.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def diabetes() -> dict[str, Any]:
    """diabetes.toml: who looks after a child's type 1 diabetes, the screen and what it finds.
    Raises ValueError for a file the screen's values cannot be drawn from (diabetes_checks.py)."""
    text = files("synthetichealthdata.data").joinpath("diabetes.toml").read_text("utf-8")
    return checked(tomllib.loads(text))  # a wrong edit is refused here, by table and key
