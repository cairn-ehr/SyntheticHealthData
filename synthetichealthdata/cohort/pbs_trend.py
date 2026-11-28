"""Months of supply by medicine class and calendar year, from PBS Date of Supply files.

    python -m synthetichealthdata.cohort.pbs_trend DIR

DIR holds the yearly files (dos-jul-YYYY-to-jun-YYYY-phrmcy-type.csv) and
pbs-item-drug-map.csv, as downloaded from the PBS statistics page. This is how the
treatment shares in cohort.toml were carried forward to 2025: a published share of patients
for an earlier year, or none at all, and the change in supply since.

Prescription counts alone mislead after September 2023, when 60-day prescriptions began: one
prescription then supplies two months. A 60-day prescription has an item code of its own.
The files do not say which codes those are, so a code is taken to be one if it was first
supplied in a month a 60-day tranche began and an older code has the same drug and form; it
then counts double. Dividing months of supply by twelve gives patient-years, which is close
to the number of people taking a medicine that is taken daily, one item at a time.

A fixed-dose combination counts towards each class its ingredients belong to. PBS data is
used under the project's assumed permission (refdata/permissions.toml).
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

DOS_ENCODING = "cp1252"
TRANCHES = frozenset({"202309", "202403", "202409"})
"""The months in which the three tranches of 60-day prescriptions began."""

CLASSES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    # class: (ATC prefixes, ingredient name fragments that pick it out of a combination)
    "metformin": (("A10BA02",), ("METFORMIN",)),
    "sulfonylurea": (("A10BB",), ("GLICLAZIDE", "GLIMEPIRIDE", "GLIPIZIDE", "GLIBENCLAMIDE")),
    "dpp4_inhibitor": (("A10BH",), ("GLIPTIN",)),
    "sglt2_inhibitor": (("A10BK",), ("GLIFLOZIN",)),
    "glp1_ra": (("A10BJ",), ("GLUTIDE", "EXENATIDE")),
    "insulin": (("A10A",), ()),
    "acei_arb": (("C09A", "C09B", "C09C", "C09DA", "C09DB"), ()),
    "arni": (("C09DX04",), ()),
    "ccb": (("C08CA",), ()),
    "thiazide_diuretic": (("C03A", "C03BA"), ()),
    "loop_diuretic": (("C03CA",), ()),
    "mra": (("C03DA",), ()),
    "beta_blocker": (("C07",), ()),
    "statin": (("C10AA", "C10B"), ()),
    "doac": (("B01AF", "B01AE07"), ()),
    "warfarin": (("B01AA03",), ()),
    "digoxin": (("C01AA05",), ()),
}
COMBINATIONS = ("A10BD",)
"""ATC groups whose items are combinations, assigned to classes by ingredient name."""


def read_supply(folder: Path) -> Counter[tuple[str, str]]:
    """(month YYYYMM, item code) -> prescriptions, over every yearly file in the folder."""
    counts: Counter[tuple[str, str]] = Counter()
    for path in sorted(folder.glob("dos-jul-*.csv")):
        with path.open(encoding=DOS_ENCODING, newline="") as f:
            for row in csv.DictReader(f):
                counts[row["MONTH_OF_SUPPLY"], row["ITEM_CODE"]] += int(row["PRESCRIPTIONS"] or 0)
    return counts


def read_items(map_csv: Path) -> dict[str, tuple[str, str, str]]:
    """Item code -> (drug name, form and strength, ATC5 code)."""
    with map_csv.open(encoding=DOS_ENCODING, newline="") as f:
        return {
            r["ITEM_CODE"]: (
                r["DRUG_NAME"].strip().upper(),
                r["FORM/STRENGTH"].strip(),
                r["ATC5_Code"].strip(),
            )
            for r in csv.DictReader(f)
        }


def months_per_prescription(
    counts: Counter[tuple[str, str]], items: dict[str, tuple[str, str, str]]
) -> dict[str, int]:
    """2 for the item codes taken to be 60-day prescriptions, 1 for the rest."""
    first: dict[str, str] = {}
    for (month, code), n in counts.items():
        if n and (code not in first or month < first[code]):
            first[code] = month
    same: dict[tuple[str, str], list[str]] = defaultdict(list)
    for code in first:
        if code in items:
            same[items[code][0], items[code][1]].append(code)
    out: dict[str, int] = {}
    for codes in same.values():
        older = any(first[c] < min(TRANCHES) for c in codes)
        for c in codes:
            out[c] = 2 if older and first[c] in TRANCHES else 1
    return out


def classes_of(item: tuple[str, str, str]) -> list[str]:
    name, _, atc = item
    if atc.startswith(COMBINATIONS):
        return [c for c, (_, parts) in CLASSES.items() if any(p in name for p in parts)]
    return [c for c, (prefixes, _) in CLASSES.items() if atc.startswith(prefixes)]


def supply_months(
    counts: Counter[tuple[str, str]], items: dict[str, tuple[str, str, str]]
) -> dict[str, Counter[str]]:
    """class -> calendar year -> months of supply."""
    weight = months_per_prescription(counts, items)
    out: dict[str, Counter[str]] = {c: Counter() for c in CLASSES}
    for (month, code), n in counts.items():
        if code in items:
            for c in classes_of(items[code]):
                out[c][month[:4]] += n * weight.get(code, 1)
    return out


def complete_years(counts: Counter[tuple[str, str]]) -> list[str]:
    months = {month for month, _ in counts}
    return sorted(
        y for y in {m[:4] for m in months} if all(f"{y}{k:02d}" in months for k in range(1, 13))
    )


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m synthetichealthdata.cohort.pbs_trend")
    p.add_argument("folder", type=Path)
    args = p.parse_args(argv)
    counts = read_supply(args.folder)
    table = supply_months(counts, read_items(args.folder / "pbs-item-drug-map.csv"))
    years = complete_years(counts)
    print("months of supply, millions".ljust(28) + "".join(y.rjust(8) for y in years) + "   change")
    for name, by_year in table.items():
        cells = "".join(f"{by_year[y] / 1e6:8.2f}" for y in years)
        change = by_year[years[-1]] / by_year[years[0]] if by_year[years[0]] else float("nan")
        print(name.ljust(28) + cells + f"   x{change:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
