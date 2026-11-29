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
- diagnosed conditions (hypertension, type 2 diabetes, high cholesterol, heart failure) use
  the National Health Survey 2022, self-reported, which is what a GP record holds. Diabetes
  is the survey's "Type 2" row: type 1 and diabetes of unknown type are not modelled;
- CKD uses the National Health Measures Survey 2022-24, measured eGFR < 60, because CKD in
  the cohort is defined by eGFR and self-report misses most of it.
Atrial fibrillation is in neither table on its own and stays illustrative.

The further conditions of issue 27 use the National Health Survey too. Where its row is wider
than what a GP's record holds, the estimate is multiplied by a `scale`, and the file says so:
- "Depression / feeling depressed" and "Anxiety disorders / feeling anxious, nervous or
  tense" count feelings as well as diagnoses: 12.4% and 17.1% of people of all ages, against
  8.0% and 5.8% with the diagnosis in general practice (Harrison et al., PLoS One 2017,
  doi:10.1371/journal.pone.0172935, BEACH 2012-16). Scales 0.65 and 0.34;
- "Back problems (dorsopathies)" holds sciatica, disc disorders and curvature: 19.9% of
  adults, against chronic back pain in 6.7% of adult general-practice patients
  (Gonzalez-Chica et al., BMC Musculoskelet Disord 2018, doi:10.1186/s12891-018-1941-x) and
  4.1% of the population (Harrison 2017). Scale 0.3;
- "Disorders of thyroid gland" holds every thyroid disorder. Treated hypothyroidism is taken
  as 0.8 of it, about 4.6% of adults: 2.23 million levothyroxine prescriptions in 2025 put
  4.7% to 5.5% of adults on it (derived, with a pack assumed to last 200 days). BEACH's
  3.6% at 45-64 would give 0.5. For clinical review;
- "Osteoporosis" includes osteopenia.
Gastro-oesophageal reflux disease is not in the survey: cohort.toml gives it by sex.

Which drug of a class is prescribed is calibrated from PBS Date of Supply data (`shd-refdata
fetch pbs-date-of-supply`): prescriptions supplied in one financial year, summed by drug for
the class's ATC codes (cohort.toml). Each drug also gets its most-supplied PBS item. PBS data
is used under the project's assumed permission (refdata/permissions.toml).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import tomllib
from collections import Counter, defaultdict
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
    scale: float = 1.0
    """What the row's share is multiplied by, where the row is wider than the condition."""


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
        "self-reported type 2 diabetes mellitus",
        "Type 2",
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
    *(
        Measure(
            concept,
            "abs-nhs-2022",
            "NHSDC03.xlsx",
            description,
            row,
            None,
            ALL_AGES,
            NHS_COLUMNS,
            scale,
        )
        for concept, description, row, scale in (
            (
                "ischaemic_heart_disease",
                "self-reported ischaemic heart disease (angina, heart attack and other)",
                "Total ischaemic heart diseases",
                1.0,
            ),
            ("asthma", "self-reported asthma", "Asthma", 1.0),
            (
                "copd",
                "self-reported chronic obstructive pulmonary disease",
                "Chronic obstructive pulmonary disease (COPD)",
                1.0,
            ),
            ("osteoarthritis", "self-reported osteoarthritis", "Osteoarthritis", 1.0),
            (
                "chronic_back_pain",
                "self-reported back problems, scaled to chronic back pain as a GP records it",
                "Back problems (dorsopathies)",
                0.3,
            ),
            (
                "depression",
                "self-reported depression or feeling depressed, scaled to diagnosed depression",
                "Depression / feeling depressed",
                0.65,
            ),
            (
                "anxiety",
                "self-reported anxiety or feeling anxious, scaled to diagnosed anxiety",
                "Anxiety disorders / feeling anxious, nervous or tense",
                0.34,
            ),
            (
                "hypothyroidism",
                "self-reported disorders of the thyroid gland, scaled to treated hypothyroidism",
                "Disorders of thyroid gland",
                0.8,
            ),
            ("osteoporosis", "self-reported osteoporosis or osteopenia", "Osteoporosis", 1.0),
        )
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
        out.append(round(m.scale * top / bottom, 4) if bottom else 0.0)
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
            "scale": m.scale,
            "columns": {b: list(m.columns[b]) for b in BANDS},
            **{sex: prevalence(reader(book, sex), m) for sex in SEXES},
        }
    return result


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


LOCALITIES = Path(str(files("synthetichealthdata.data").joinpath("localities.csv")))
ABS_STATES = {"1": "NSW", "2": "VIC", "3": "QLD", "4": "SA", "5": "WA", "6": "TAS", "7": "NT",
              "8": "ACT"}  # fmt: skip
"""The Census's state codes. 9, Other Territories, is left out."""


def localities(store: Store | None = None) -> list[tuple[str, str, str, int]]:
    """(suburb, state, postcode, people) for every suburb the cohort can place someone in.

    The suburbs are those of the declared hospitals in seed_data, the only list of suburb
    names with postcodes the project has. Each takes the people the 2021 Census counted in
    its postal area, shared equally where several suburbs have one postcode. A suburb whose
    postcode the Census has no postal area for (a post office box postcode) is left out.
    """
    from synthetichealthdata.medical import facilities

    store = store or Store()
    release = store.latest("abs-census-2021-poa")
    if release is None:
        raise SystemExit("run `shd-refdata fetch abs-census-2021-poa` first")
    people: dict[str, tuple[str, int]] = {}
    with (release.path / release.files[0]["name"]).open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["STATE"] in ABS_STATES:
                people[row["REGION"]] = (ABS_STATES[row["STATE"]], round(float(row["OBS_VALUE"])))
    suburbs: dict[str, set[str]] = defaultdict(set)
    for place in facilities():
        postcode, suburb = place["postcode"] or "", (place["suburb"] or "").strip()
        found = people.get(postcode)
        if suburb and found and found[0] == (place["state"] or "").upper():
            suburbs[postcode].add(suburb.title())
    return sorted(
        (suburb, people[postcode][0], postcode, round(people[postcode][1] / len(names)))
        for postcode, names in suburbs.items()
        for suburb in names
        if people[postcode][1] >= len(names)
    )


def render_localities(rows: list[tuple[str, str, str, int]], generated: date) -> str:
    lines = [
        "# Where synthetic patients and practices are placed: suburb, state, postcode, and the",
        "# people counted in the postcode's postal area. GENERATED by",
        f"# python -m synthetichealthdata.cohort.calibrate on {generated.isoformat()}:",
        "# do not edit by hand.",
        "# Source: Australian Bureau of Statistics, Census of Population and Housing 2021,",
        "# General Community Profile table G01 by postal area, licensed under CC BY 4.0.",
        "# Suburb names are those of the declared hospitals in seed_data.",
        "suburb,state,postcode,people",
    ]
    lines += [f"{suburb},{state},{postcode},{people}" for suburb, state, postcode, people in rows]
    return "\n".join(lines) + "\n"


def render(
    result: dict[str, dict[str, Any]],
    generated: date,
    medicines: tuple[str, dict[str, dict[str, Any]]] | None = None,
) -> str:
    lines = [
        "# Calibration of the synthetic cohort. Condition prevalence by sex and age band (18-44,",
        "# 45-64, 65-74, 75+), as proportions, and drug choice by class. GENERATED by",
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
            *([f"scale = {r['scale']}"] if r.get("scale", 1.0) != 1.0 else []),
            "columns = { "
            + ", ".join(
                f'"{b}" = [{", ".join(chr(34) + c + chr(34) for c in cols)}]'
                for b, cols in r["columns"].items()
            )
            + " }",
            *(f"{sex} = [{', '.join(f'{v:.4f}' for v in r[sex])}]" for sex in SEXES),
        ]
    if medicines is not None:
        version, shares = medicines
        lines += [
            "",
            "# Which drug of each class is prescribed: shares of PBS and RPBS prescriptions",
            f"# supplied in {version} (PBS Date of Supply data, (c) Commonwealth of Australia),",
            "# for drugs with at least 2% of their class, and each drug's most-supplied PBS item.",
            "# A class marked `listed = true` is drawn at the weights cohort.toml lists for it,",
            "# which are repeated here; only its items and strengths are from the supply data.",
            '# "strengths" gives each drug\'s forms and strengths with their shares of its',
            "# prescriptions (those with at least 5%), from which a patient's strength is drawn.",
            "# Used under the project's assumed permission for PBS data, pending written",
            "# confirmation (synthetichealthdata/refdata/permissions.toml).",
        ]
        for cls, m in shares.items():
            drugs = ", ".join(f"{json.dumps(d)} = {v:.4f}" for d, v in m["drugs"].items())
            items = ", ".join(
                f"{json.dumps(d)} = {{ code = {json.dumps(i['code'])}, "
                f"form = {json.dumps(i['form'])} }}"
                for d, i in m["items"].items()
            )
            strengths = ", ".join(
                f"{json.dumps(d)} = ["
                + ", ".join(
                    f"{{ code = {json.dumps(s['code'])}, form = {json.dumps(s['form'])}, "
                    f"share = {s['share']:.4f} }}"
                    for s in found
                )
                + "]"
                for d, found in m["strengths"].items()
            )
            lines += [
                "",
                f"[medicines.{cls}]",
                'source = "pbs-date-of-supply"',
                f'release = "{version}"',
                f"atc = [{', '.join(json.dumps(a) for a in m['atc'])}]",
                f"prescriptions = {m['prescriptions']}",
                *(["listed = true"] if m.get("listed") else []),
                f"drugs = {{ {drugs} }}",
                f"items = {{ {items} }}",
                f"strengths = {{ {strengths} }}",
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
    medicines = calibrate_medicines()
    args.out.write_text(render(result, date.today(), medicines), encoding="utf-8")
    places = localities()
    LOCALITIES.write_text(render_localities(places, date.today()), encoding="utf-8")
    print(f"{len(places)} localities -> {LOCALITIES}")
    for concept, sex, values in bands_of(result):
        print(
            f"{concept:16} {sex:6} "
            + "  ".join(f"{b} {v:6.1%}" for b, v in zip(BANDS, values, strict=True))
        )
    for cls, m in medicines[1].items():
        print(f"{cls:18} " + ", ".join(f"{d} {v:.0%}" for d, v in m["drugs"].items()))
    print(f"-> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
