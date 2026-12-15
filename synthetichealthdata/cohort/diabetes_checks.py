"""The checks made of data/diabetes.toml when it is read (#95).

diabetes_course.py draws a value again until the laboratory would flag it as wanted, so a
wrong edit of the file can be absorbed without an error (a 97.5th centile under the median
still gives values, from the wrong curve), or fail deep in a draw with an error that names no
parameter ("math domain error" for a geometric SD of 0). `problems` finds such an edit when
the file is read and names its table and key; `checked` refuses the file.

[abnormal.*] and [values.*] are checked, the numbers the values of the screen are drawn from,
and of [admission] the severities' shares and the classes of the results on arrival, which a
summary's diagnosis is read against. The checks hold the file together (a range ascends, a
spread is a spread, a value meant to be flagged can be, shares sum to one, classes do not
overlap); none of them judges a clinical value.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from synthetichealthdata.cohort.analytes import ANALYTES

SHARES = {
    "coeliac": ("at_diagnosis", "iga_deficient"),
    "thyroid": ("at_diagnosis", "overt"),
    "acr": ("raised_early", "raised_late"),
    "ldl": ("raised",),
}
"""The keys of each [abnormal.*] table that are a share of children: 0 to 1, and 0 is allowed
(nobody). Every other number of [abnormal.*] and [values.*] must be over 0."""

YOUNGEST = 0.5
"""The youngest age in years a child's diabetes is screened at: type 1 diabetes begins from 6
months (`[conditions.type_1_diabetes]` of child_conditions.toml)."""


def _numbers(table: dict[str, Any], prefix: str = "") -> Iterator[tuple[str, float]]:
    """Every number under `table` with its dotted key; the numbers of a list share its key."""
    for key, value in table.items():
        if isinstance(value, dict):
            yield from _numbers(value, f"{prefix}{key}.")
        else:
            for x in value if isinstance(value, list) else [value]:
                if isinstance(x, (int, float)) and not isinstance(x, bool):
                    yield f"{prefix}{key}", x


def _highest_upper_limit(key: str) -> float:
    """The highest upper reference limit of analyte `key` at any age a child is screened at."""
    ages = [YOUNGEST, *range(1, 18)]
    limits = [ANALYTES[key].interval(sex, age)[1] for sex in ("female", "male") for age in ages]
    return max(x for x in limits if x is not None)


def problems(cfg: dict[str, Any]) -> list[str]:
    """What is wrong with `cfg` (the whole of diabetes.toml), one line each beginning with the
    table and the key; empty for a file that can be drawn from."""
    found: list[str] = []

    def wrong(table: str, key: str, why: str) -> None:
        found.append(f"[{table}] {key}: {why}")

    for group in ("abnormal", "values"):
        for name, table in cfg[group].items():
            for key, value in _numbers(table):
                if group == "abnormal" and key in SHARES.get(name, ()):
                    if not 0 <= value <= 1:
                        wrong(f"{group}.{name}", key, f"{value:g} is not a share (0 to 1)")
                elif value <= 0:
                    wrong(f"{group}.{name}", key, f"{value:g} must be over 0")
                elif key.endswith("gsd") and value <= 1:
                    # A geometric SD of 1 is no spread, and under 1 is not one.
                    wrong(f"{group}.{name}", key, f"a geometric SD of {value:g} must be over 1")

    thyroid, values = cfg["abnormal"]["thyroid"], cfg["values"]
    # A range drawn evenly, or the limits of a log-normal: the low end under the high end.
    ranges = [
        ("abnormal.thyroid", "overt_tsh", [thyroid["overt_tsh"][k] for k in ("low", "high")]),
        ("abnormal.thyroid", "overt_ft4", [thyroid["overt_ft4"][k] for k in ("low", "high")]),
        ("values.ttg_iga", "negative", values["ttg_iga"]["negative"]),
        ("values.iga", "deficient", values["iga"]["deficient"]),
    ]
    for table, key, (low, high) in ranges:
        if not low < high:
            wrong(table, key, f"the low end {low:g} must be under the high end {high:g}")
    s = thyroid["subclinical_tsh"]
    if not s["low"] < s["median"] < s["high"]:
        wrong(
            "abnormal.thyroid",
            "subclinical_tsh",
            f"the median {s['median']:g} must lie between low {s['low']:g} and high {s['high']:g}",
        )
    # A raised TSH is drawn again until the laboratory flags it high, so most of its curve must
    # lie over the interval of every age: the median of a subclinical one, the least overt one.
    limit = _highest_upper_limit("tsh")
    for key, value in (("subclinical_tsh.median", s["median"]),
                       ("overt_tsh.low", thyroid["overt_tsh"]["low"])):  # fmt: skip
        if value <= limit:
            wrong(
                "abnormal.thyroid",
                key,
                f"{value:g} must be over {limit:g}, the highest upper limit of TSH under 18 "
                "(analytes.py)",
            )
    # A positive serology is drawn again until it is over the cut-off, a negative one never is.
    t = values["ttg_iga"]
    if t["positive"]["median_times_cutoff"] <= 1:
        wrong(
            "values.ttg_iga",
            "positive.median_times_cutoff",
            f"{t['positive']['median_times_cutoff']:g} must be over 1: the median of a positive "
            "result is over the cut-off",
        )
    if max(t["negative"]) >= t["cutoff"]:
        wrong(
            "values.ttg_iga",
            "negative",
            f"its high end {max(t['negative']):g} must be under the cut-off {t['cutoff']:g}",
        )
    found += _admission(cfg["admission"])
    return found


def _admission(a: dict[str, Any]) -> list[str]:
    """What is wrong with [admission]: the severities of a ketoacidosis are shares of one
    whole, and a result on arrival lies in one class only, each class under the one before
    (a summary says "moderate" of a pH no other class holds)."""
    found = []
    total = sum(a["severity"].values())
    if abs(total - 1) > 1e-9:
        found.append(f"[admission] severity: the shares sum to {total:g}, not 1")
    r = a["results"]
    order = {"ph": ("none", "mild", "moderate", "severe"),
             "bicarbonate": ("none", "mild", "moderate", "severe"),
             "ketones": ("dka", "none")}  # fmt: skip
    for key, classes in order.items():
        above = float("inf")
        for name in classes:
            low, high = r[key][name]
            if not low < high < above:
                found.append(
                    f"[admission.results] {key}.{name}: {low:g} to {high:g} must ascend and "
                    "lie under the class before it"
                )
            above = low
    return found


def checked(cfg: dict[str, Any]) -> dict[str, Any]:
    """`cfg`, the whole of diabetes.toml, if nothing is wrong with it; else a ValueError that
    lists every problem."""
    found = problems(cfg)
    if found:
        raise ValueError("diabetes.toml cannot be drawn from: " + "; ".join(found))
    return cfg
