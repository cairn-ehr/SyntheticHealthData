"""Calibrate the cohort's condition prevalences from ABS survey tables.

    uv sync --extra calibrate
    uv run shd-refdata fetch abs-nhs-2022
    uv run shd-refdata fetch abs-nhms-2022-24
    uv run python -m synthetichealthdata.cohort.calibrate

Prevalence by sex and the cohort's age bands is rebuilt from the ABS estimates ('000s), so a
band that spans several ABS age groups is weighted by their populations, not averaged. The
result is written to synthetichealthdata/data/cohort_calibration.toml, with the table, row
and columns behind every number. ABS material is CC BY 4.0, so the file may be committed.

Which survey measures each condition is a choice made here and stated in the file:
- diagnosed conditions (hypertension, diabetes, high cholesterol, heart failure) use the
  National Health Survey 2022, self-reported, which is what a GP record holds;
- CKD uses the National Health Measures Survey 2022-24, measured eGFR < 60, because CKD in
  the cohort is defined by eGFR and self-report misses most of it.
Atrial fibrillation is in neither table on its own and stays illustrative.
"""

from __future__ import annotations

import argparse
import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import date
from importlib.resources import files
from pathlib import Path
from typing import Any

from synthetichealthdata.refdata.store import Store

BANDS = ("18-44", "45-64", "65-74", "75+")
ALL_AGES = "Total, all ages"
"""Stands for the NHS population row, which each sheet names differently:
"Total males, all ages"."""
OUTPUT = Path(str(files("synthetichealthdata.data").joinpath("cohort_calibration.toml")))


@dataclass(frozen=True)
class Measure:
    concept: str
    source: str
    cube: str
    description: str
    row: str
    """The ABS row label, without trailing spaces."""
    section: str | None
    """For NHMS: the heading the row sits under (several sections share row labels)."""
    denominator: str
    columns: dict[str, tuple[str, ...]]
    """For each cohort band, the ABS age columns whose estimates are summed."""


NHS_COLUMNS: dict[str, tuple[str, ...]] = {
    # NHS 2022 Table 3 has no 18-44 column; 15-44 is used, so the youngest band includes
    # 15-17 year olds, among whom these conditions are rare.
    "18-44": ("15–44",),
    "45-64": ("45–64",),
    "65-74": ("65–74",),
    "75+": ("75 years and over",),
}
NHMS_COLUMNS: dict[str, tuple[str, ...]] = {
    "18-44": ("18–24", "25–34", "35–44"),
    "45-64": ("45–64",),
    "65-74": ("65–74",),
    "75+": ("75 years and over",),
}
NHS_TITLE = "ABS National Health Survey 2022, Table 3 Long-term health conditions, by age and sex"
NHMS_TITLE = (
    "ABS National Health Measures Survey 2022-24, "
    "Table 3 Chronic disease biomarkers, by age and sex"
)

MEASURES = (
    Measure(
        "hypertension",
        "abs-nhs-2022",
        "NHSDC03.xlsx",
        "self-reported hypertension",
        "Hypertension(n)",
        None,
        ALL_AGES,
        NHS_COLUMNS,
    ),
    Measure(
        "type_2_diabetes",
        "abs-nhs-2022",
        "NHSDC03.xlsx",
        "self-reported diabetes mellitus (type 1, type 2 and type unknown together)",
        "Total diabetes mellitus(c)",
        None,
        ALL_AGES,
        NHS_COLUMNS,
    ),
    Measure(
        "dyslipidaemia",
        "abs-nhs-2022",
        "NHSDC03.xlsx",
        "self-reported high cholesterol",
        "High cholesterol",
        None,
        ALL_AGES,
        NHS_COLUMNS,
    ),
    Measure(
        "heart_failure",
        "abs-nhs-2022",
        "NHSDC03.xlsx",
        "self-reported heart failure",
        "Heart failure",
        None,
        ALL_AGES,
        NHS_COLUMNS,
    ),
    Measure(
        "ckd",
        "abs-nhms-2022-24",
        "NHMSDC03.xlsx",
        "measured eGFR below 60 mL/min/1.73 m2",
        "Abnormal (<60 mL/min/1.73 m²)",
        "eGFR",
        "Total blood test results(c)",
        NHMS_COLUMNS,
    ),
)
SEXES = ("female", "male")


Row = tuple[Any, ...]


def _label(value: object) -> str:
    return " ".join(str(value or "").split())


def _key(value: object) -> str:
    """A row label without its footnote markers, which differ between sheets: "Hypertension(o)"."""
    return re.sub(r"(\([a-z]{1,2}\))+$", "", _label(value)).strip()


def _number(value: object) -> float:
    if isinstance(value, int | float):
        return float(value)
    text = str(value or "").strip().lstrip("#*")
    if text in ("", "—", "-", "np", "na", ". ."):
        return 0.0
    return float(text)


def _header_index(rows: Sequence[Row]) -> int:
    for i, row in enumerate(rows[:12]):
        # The age-group row, not a title such as "2022\u201324".
        if sum("\u2013" in _label(c) for c in row) >= 3:
            return i
    raise ValueError("no age-group header row found")


def _header(rows: Sequence[Row]) -> dict[str, int]:
    cells = [_label(c) for c in rows[_header_index(rows)]]
    return {c: i for i, c in enumerate(cells) if c}


def nhs_rows(workbook: Any, sex: str) -> list[Row]:
    """NHS 2022 Table 3 keeps each sex on its own estimates sheet."""
    word = "Females" if sex == "female" else "Males"
    [name] = [s for s in workbook.sheetnames if "Estimates" in s and s.endswith(word)]
    return list(workbook[name].iter_rows(values_only=True))


def nhms_rows(workbook: Any, sex: str) -> list[Row]:
    """NHMS Table 3.1 stacks Persons, Males and Females blocks on one sheet."""
    [name] = [s for s in workbook.sheetnames if s.startswith("Table 3.1")]
    rows = list(workbook[name].iter_rows(values_only=True))
    start = next(
        i for i, r in enumerate(rows) if _label(r[0]) == ("Females" if sex == "female" else "Males")
    )
    others = [i for i, r in enumerate(rows) if i > start and _label(r[0]) in ("Males", "Females")]
    end = others[0] if others else len(rows)
    return rows[: _header_index(rows) + 1] + rows[start:end]


def _find(rows: Sequence[Row], label: str, section: str | None, after: int = 0) -> int:
    in_section = section is None
    for i, row in enumerate(rows):
        if i < after:
            continue
        name = _key(row[0])
        if section is not None and name == _key(section):
            in_section = True
            continue
        if in_section and (
            name == _key(label)
            or (label == ALL_AGES and name.startswith("Total") and name.endswith("all ages"))
        ):
            return i
    raise ValueError(f"row {label!r} not found" + (f" under {section!r}" if section else ""))


def prevalence(rows: Sequence[Row], m: Measure) -> list[float]:
    header = _header(rows)
    numerator = _find(rows, m.row, m.section)
    if m.section is not None:
        denominator = _find(rows, m.denominator, None, after=numerator)
    else:
        denominator = _find(rows, m.denominator, None)
    out = []
    for band in BANDS:
        cols = [header[c] for c in m.columns[band]]
        top = sum(_number(rows[numerator][c]) for c in cols)
        bottom = sum(_number(rows[denominator][c]) for c in cols)
        out.append(round(top / bottom, 4) if bottom else 0.0)
    return out


def calibrate(store: Store | None = None) -> dict[str, dict[str, Any]]:
    import openpyxl  # type: ignore[import-untyped]  # optional: uv sync --extra calibrate

    store = store or Store()
    books: dict[tuple[str, str], Any] = {}
    versions: dict[str, str] = {}
    for m in MEASURES:
        if (m.source, m.cube) not in books:
            release = store.latest(m.source)
            if release is None:
                raise SystemExit(f"run `shd-refdata fetch {m.source}` first")
            versions[m.source] = release.version
            books[m.source, m.cube] = openpyxl.load_workbook(
                release.path / m.cube, read_only=True, data_only=True
            )
    result: dict[str, dict[str, Any]] = {}
    for m in MEASURES:
        book = books[m.source, m.cube]
        reader = nhs_rows if m.source == "abs-nhs-2022" else nhms_rows
        result[m.concept] = {
            "source": m.source,
            "release": versions[m.source],
            "table": NHS_TITLE if m.source == "abs-nhs-2022" else NHMS_TITLE,
            "measure": m.description,
            "row": m.row,
            "columns": {b: list(m.columns[b]) for b in BANDS},
            **{sex: prevalence(reader(book, sex), m) for sex in SEXES},
        }
    return result


def render(result: dict[str, dict[str, Any]], generated: date) -> str:
    lines = [
        "# Condition prevalence for the synthetic cohort, by sex and age band (18-44, 45-64,",
        "# 65-74, 75+), as proportions. GENERATED by",
        "# python -m synthetichealthdata.cohort.calibrate",
        f"# on {generated.isoformat()} from cached ABS data cubes: do not edit by hand.",
        "#",
        "# Source: Australian Bureau of Statistics, National Health Survey 2022 and National",
        "# Health Measures Survey 2022-24, licensed under CC BY 4.0",
        "# (https://creativecommons.org/licenses/by/4.0/). Figures are derived: estimates summed",
        "# over the ABS age groups listed under each condition and divided by the population",
        "# (or people tested) in the same groups.",
        "",
        f"bands = [{', '.join(chr(34) + b + chr(34) for b in BANDS)}]",
    ]
    for concept, r in result.items():
        lines += [
            "",
            f"[conditions.{concept}]",
            f'source = "{r["source"]}"',
            f'release = "{r["release"]}"',
            f'table = "{r["table"]}"',
            f'measure = "{r["measure"]}"',
            f'row = "{r["row"]}"',
            "columns = { "
            + ", ".join(
                f'"{b}" = [{", ".join(chr(34) + c + chr(34) for c in cols)}]'
                for b, cols in r["columns"].items()
            )
            + " }",
            *(f"{sex} = [{', '.join(f'{v:.4f}' for v in r[sex])}]" for sex in SEXES),
        ]
    return "\n".join(lines) + "\n"


def bands_of(result: dict[str, dict[str, Any]]) -> Iterator[tuple[str, str, list[float]]]:
    for concept, r in result.items():
        for sex in SEXES:
            yield concept, sex, r[sex]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m synthetichealthdata.cohort.calibrate")
    p.add_argument("--out", type=Path, default=OUTPUT)
    args = p.parse_args(argv)
    result = calibrate()
    args.out.write_text(render(result, date.today()), encoding="utf-8")
    for concept, sex, values in bands_of(result):
        print(
            f"{concept:16} {sex:6} "
            + "  ".join(f"{b} {v:6.1%}" for b, v in zip(BANDS, values, strict=True))
        )
    print(f"-> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
