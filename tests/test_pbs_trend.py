from __future__ import annotations

from collections import Counter
from pathlib import Path

from synthetichealthdata.cohort.pbs_trend import (
    classes_of,
    complete_years,
    months_per_prescription,
    read_items,
    read_supply,
    supply_months,
)

ITEMS = {
    "01": ("EMPAGLIFLOZIN", "Tablet 10 mg", "A10BK03"),
    "02": ("EMPAGLIFLOZIN", "Tablet 10 mg", "A10BK03"),  # its 60-day twin, from March 2024
    "03": ("EMPAGLIFLOZIN", "Tablet 10 mg", "A10BK03"),  # a new indication, from November 2023
    "04": ("EMPAGLIFLOZIN + METFORMIN", "Tablet 5 mg-1 g", "A10BD20"),
    "05": ("SEMAGLUTIDE", "Solution for injection", "A10BJ06"),  # new in a tranche month, no twin
    "06": ("SACUBITRIL + VALSARTAN", "Tablet 49 mg-51 mg", "C09DX04"),
}


def _counts() -> Counter[tuple[str, str]]:
    counts: Counter[tuple[str, str]] = Counter()
    for year in ("2023", "2024"):
        for k in range(1, 13):
            month = f"{year}{k:02d}"
            counts[month, "01"] = 100
            counts[month, "04"] = 10
            counts[month, "06"] = 5
            if month >= "202311":
                counts[month, "03"] = 20
            if month >= "202403":
                counts[month, "02"] = 30
                counts[month, "05"] = 7
    return counts


def test_only_a_twin_of_an_older_item_counts_as_sixty_days() -> None:
    weight = months_per_prescription(_counts(), ITEMS)
    assert weight == {"01": 1, "02": 2, "03": 1, "04": 1, "05": 1, "06": 1}


def test_a_combination_counts_towards_each_ingredients_class() -> None:
    assert classes_of(ITEMS["04"]) == ["metformin", "sglt2_inhibitor"]
    assert classes_of(ITEMS["06"]) == ["arni"]  # not also an ACE inhibitor or ARB
    table = supply_months(_counts(), ITEMS)
    assert table["metformin"] == {"2023": 120, "2024": 120}
    # 2024: 1,200 one-month, 240 for the new indication, 300 two-month, 120 in combination.
    assert table["sglt2_inhibitor"]["2024"] == 1200 + 240 + 2 * 300 + 120
    assert table["sglt2_inhibitor"]["2023"] == 1200 + 40 + 120
    assert complete_years(_counts()) == ["2023", "2024"]


def test_the_files_are_read_as_the_pbs_writes_them(tmp_path: Path) -> None:
    (tmp_path / "dos-jul-2023-to-jun-2024-phrmcy-type.csv").write_text(
        "MONTH_OF_SUPPLY,ITEM_CODE,DRUG_TYPE,PRESCRIPTIONS\n"
        '"202307","00001A","GE",12\n"202307","00001A","GE",3\n"202308","00001A","GE",\n',
        encoding="cp1252",
    )
    (tmp_path / "pbs-item-drug-map.csv").write_text(
        "ITEM_CODE,DRUG_NAME,FORM/STRENGTH,ATC5_Code\n"
        '"00001A","Digoxin ","Tablet 62.5 micrograms","C01AA05"\n',
        encoding="cp1252",
    )
    assert read_supply(tmp_path) == {("202307", "00001A"): 15, ("202308", "00001A"): 0}
    assert read_items(tmp_path / "pbs-item-drug-map.csv") == {
        "00001A": ("DIGOXIN", "Tablet 62.5 micrograms", "C01AA05")
    }
