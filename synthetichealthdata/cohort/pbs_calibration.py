"""Calibrate which drug of a class is prescribed from PBS Date of Supply data (`shd-refdata
fetch pbs-date-of-supply`): prescriptions supplied in one financial year, summed by drug for
the class's ATC codes (cohort.toml). Each drug also gets its most-supplied PBS item. PBS data
is used under the project's assumed permission (refdata/permissions.toml).

Run by `calibrate.py` (`python -m synthetichealthdata.cohort.calibrate`), which writes the
result into synthetichealthdata/data/cohort_calibration.toml.
"""

from __future__ import annotations

import csv
import tomllib
from collections import Counter, defaultdict
from importlib.resources import files
from pathlib import Path
from typing import Any

from synthetichealthdata.refdata.store import Store

MIN_SHARE = 0.02
"""Drugs below this share of their class's prescriptions are left out; the rest renormalised."""
DOS_ENCODING = "cp1252"
"""The Date of Supply files are not UTF-8 (drug names such as "Boostrix®")."""


def _medicines() -> dict[str, Any]:
    text = files("synthetichealthdata.data").joinpath("cohort.toml").read_text("utf-8")
    found: dict[str, Any] = tomllib.loads(text)["medicines"]
    return found


def medicine_classes() -> dict[str, list[str]]:
    return {cls: list(m["atc"]) for cls, m in _medicines().items() if m.get("atc")}


def listed_shares() -> dict[str, dict[str, float]]:
    """The classes whose drugs are drawn at the weights cohort.toml lists (`shares =
    "listed"`), not at their shares of prescriptions, with those weights summing to 1."""
    out = {}
    for cls, m in _medicines().items():
        if m.get("shares") == "listed":
            total = sum(m["drugs"].values())
            out[cls] = {d: w / total for d, w in m["drugs"].items()}
    return out


def prescriptions_by_item(supply_csv: Path) -> Counter[str]:
    """Prescriptions per item code, as the file writes them: padded to six characters."""
    counts: Counter[str] = Counter()
    with supply_csv.open(encoding=DOS_ENCODING, newline="") as f:
        for row in csv.DictReader(f):
            counts[row["ITEM_CODE"]] += int(row["PRESCRIPTIONS"] or 0)
    return counts


def item_map(map_csv: Path) -> dict[str, tuple[str, str, str]]:
    """Item code -> (drug name, form and strength, ATC5 code)."""
    with map_csv.open(encoding=DOS_ENCODING, newline="") as f:
        return {
            r["ITEM_CODE"]: (
                r["DRUG_NAME"].strip(),
                r["FORM/STRENGTH"].strip(),
                r["ATC5_Code"].strip(),
            )
            for r in csv.DictReader(f)
        }


MIN_STRENGTH_SHARE = 0.05
"""Forms and strengths below this share of a drug's prescriptions are left out."""


def _strengths(by_form: Counter[tuple[str, str]]) -> list[dict[str, Any]]:
    """A drug's forms and strengths with their shares of its prescriptions, commonest first.

    Items that differ only in pack or restriction share one form and strength: their
    prescriptions are summed, and the most-supplied item's code stands for them.
    """
    totals: Counter[str] = Counter()
    best: dict[str, tuple[int, str]] = {}
    for (code, form), n in by_form.items():
        totals[form] += n
        if form not in best or (n, code) > best[form]:
            best[form] = (n, code)
    whole = sum(totals.values())
    kept = {f: n for f, n in totals.items() if n / whole >= MIN_STRENGTH_SHARE}
    kept_total = sum(kept.values())
    return [
        {"code": best[f][1].lstrip("0"), "form": f, "share": round(n / kept_total, 4)}
        for f, n in sorted(kept.items(), key=lambda x: (-x[1], x[0]))
    ]


def medicine_shares(
    counts: Counter[str],
    items: dict[str, tuple[str, str, str]],
    classes: dict[str, list[str]],
    listed: dict[str, dict[str, float]] | None = None,
) -> dict[str, dict[str, Any]]:
    """Each class's drugs with their shares of its prescriptions, PBS items and strengths.

    A class in `listed` keeps exactly the drugs listed for it, at the weights given: only
    their items and strengths come from the supply data.
    """
    out: dict[str, dict[str, Any]] = {}
    for cls, prefixes in classes.items():
        by_drug: Counter[str] = Counter()
        by_item: dict[str, Counter[tuple[str, str]]] = defaultdict(Counter)
        for code, n in counts.items():
            found = items.get(code)
            if found is None or not any(found[2].startswith(p) for p in prefixes):
                continue
            drug = found[0].lower()
            by_drug[drug] += n
            by_item[drug][code, found[1]] += n
        total = sum(by_drug.values())
        if not total:
            continue
        kept = {d: n for d, n in by_drug.items() if n / total >= MIN_SHARE}
        kept_total = sum(kept.values())
        shares = {d: n / kept_total for d, n in sorted(kept.items(), key=lambda x: -x[1])}
        weights = (listed or {}).get(cls)
        if weights is not None:
            missing = sorted(set(weights) - set(by_drug))
            if missing:
                raise ValueError(f"{cls}: no PBS supply of {', '.join(missing)}")
            kept = {d: by_drug[d] for d in weights}
            shares = dict(sorted(weights.items(), key=lambda x: -x[1]))
        out[cls] = {
            "atc": prefixes,
            "prescriptions": total,
            "listed": weights is not None,
            "drugs": {d: round(share, 4) for d, share in shares.items()},
            "items": {
                d: {"code": code.lstrip("0"), "form": form}
                for d in kept
                for (code, form), _ in [by_item[d].most_common(1)[0]]
            },
            "strengths": {d: _strengths(by_item[d]) for d in kept},
        }
    return out


def calibrate_medicines(store: Store | None = None) -> tuple[str, dict[str, dict[str, Any]]]:
    store = store or Store()
    release = store.latest("pbs-date-of-supply")
    if release is None:
        raise SystemExit("run `shd-refdata fetch pbs-date-of-supply` first")
    supply = next(release.path / f["name"] for f in release.files if f["name"].startswith("dos-"))
    mapping = release.path / "pbs-item-drug-map.csv"
    shares = medicine_shares(
        prescriptions_by_item(supply), item_map(mapping), medicine_classes(), listed_shares()
    )
    return release.version, shares
