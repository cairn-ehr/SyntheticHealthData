"""Builds the name lists a cohort draws from: `data/given_names.csv` and `data/surnames.csv`.

Both lists are built from counts of names, published by governments. Neither holds a person:
a given name is listed only if at least `GIVEN_MINIMUM` babies were given it, and the census
publishes a surname only if at least 100 people bear it. A cohort draws the two separately
(`draw_name`).

Sources, both downloaded by hand and passed to this module, which refuses a file that is not
the published one (`SOURCES`):

- Given names: Government of South Australia, Attorney-General's Department, "Popular Baby
  Names", the file "Most popular Baby Names (1944-2013)" (CC BY 4.0),
  https://data.sa.gov.au/data/dataset/popular-baby-names
- Surnames: United States Census Bureau, "Frequently Occurring Surnames from the 2010 Census"
  (a work of the US Government, in the public domain),
  https://www.census.gov/topics/population/genealogy/data/2010_surnames.html

To rebuild both files:

    python -m synthetichealthdata.cohort.namelist baby-names-1944-2013.zip names.zip
"""

from __future__ import annotations

import csv
import hashlib
import io
import re
import sys
import zipfile
from collections import Counter
from collections.abc import Iterable
from datetime import date
from importlib.resources import files
from pathlib import Path

SOURCES = {
    "baby-names-1944-2013.zip": "6280ee50f923d76024bdc64f3a03a202086e45289e2c2d7f8ceacd3b93af1eb0",
    "names.zip": "117c41cb4668727b7627b2845b6df3f83eb2a22a1813f42c0ff4bdcab86de135",
}
"""The SHA-256 of each published archive, by the name it is published under. A file with
another is refused, so that a partial or a wrong download cannot write a shorter list. When a
source publishes a new edition, change its hash here and read the diff of the list."""
GIVEN_MINIMUM = 100
"""A given name is kept if this many babies were given it, for one sex, over 1944 to 2013."""
SURNAMES = 5000
"""How many surnames are kept: the commonest that pass the filter below."""
HISPANIC_BELOW = 50.0
"""A knob, not a source: a surname is left out when this percentage or more of its bearers
reported Hispanic origin. The table is of the United States, where 15% of the 5,000 commonest
surnames are such names; in Australia they are rare. Confirmed by the maintainer, 2026-12-02."""

RESPELL = {
    "OBRIEN": "O'Brien",
    "OBRYAN": "O'Bryan",
    "OCONNOR": "O'Connor",
    "OCONNELL": "O'Connell",
    "ODONNELL": "O'Donnell",
    "OGRADY": "O'Grady",
    "OHARA": "O'Hara",
    "OKEEFE": "O'Keefe",
    "OLEARY": "O'Leary",
    "OMALLEY": "O'Malley",
    "ONEAL": "O'Neal",
    "ONEIL": "O'Neil",
    "ONEILL": "O'Neill",
    "OREILLY": "O'Reilly",
    "OROURKE": "O'Rourke",
    "OSHEA": "O'Shea",
    "OSULLIVAN": "O'Sullivan",
    "OTOOLE": "O'Toole",
    "STCLAIR": "St Clair",
    "STJOHN": "St John",
    "STPIERRE": "St Pierre",
}
"""The census table writes a surname without its space or apostrophe. These are put back."""


def display(name: str) -> str:
    """A name in capitals as a person writes it: "ANNE-MARIE" is "Anne-Marie", "MCDONALD" is
    "McDonald". Other joined forms (Vandyke, Delacruz) are left as the census spells them."""
    if name in RESPELL:
        return RESPELL[name]
    out, start = "", True
    for ch in name:
        out += ch.upper() if start else ch.lower()
        start = not ch.isalpha()  # the letter after a hyphen or apostrophe is a capital
    return re.sub(r"\bMc[a-z]", lambda mc: "Mc" + mc[0][2].upper(), out)


def plausible(name: str) -> bool:
    """One or two capitalised parts of two letters or more: drops entries like "A K"."""
    parts = name.split()
    return 1 <= len(parts) <= 2 and all(
        len(p) >= 2 and p[0].isupper() and all(c.isalpha() or c in "-'" for c in p) for p in parts
    )


def given_names(rows: Iterable[tuple[str, str, int]], minimum: int) -> list[tuple[str, str]]:
    """(name, sex) for each name given to at least `minimum` babies of that sex.

    `rows` are (sex, name in capitals, babies) and a name has a row for each year.
    """
    babies: Counter[tuple[str, str]] = Counter()
    for sex, name, count in rows:
        babies[display(name.strip()), sex] += count
    return sorted(key for key, total in babies.items() if total >= minimum and plausible(key[0]))


def surnames(table: Iterable[dict[str, str]], top: int, hispanic_below: float) -> list[str]:
    """The `top` commonest surnames of the census table that pass the filter, in order of name.

    A percentage the census withheld ("(S)", too few people to publish) counts as none.
    """
    kept: list[str] = []
    for row in sorted(table, key=lambda r: int(r["rank"])):
        share = row["pcthispanic"]
        name = display(row["name"])
        if int(row["rank"]) < 1 or not plausible(name):  # rank 0 is "ALL OTHER NAMES"
            continue
        if share != "(S)" and float(share) >= hispanic_below:
            continue
        kept.append(name)
    return sorted(kept[:top])


def _baby_rows(archive: Path) -> Iterable[tuple[str, str, int]]:
    """Every (sex, name, babies) of South Australia's yearly files, `female_cy1944_top.csv` on."""
    with zipfile.ZipFile(archive) as zipped:
        for member in sorted(zipped.namelist()):
            file = member.rsplit("/", 1)[-1]
            if not file.endswith(".csv"):
                continue
            sex = file.split("_", 1)[0]
            if sex not in ("female", "male"):
                raise ValueError(f"{member}: the name says neither female nor male")
            text = zipped.read(member).decode("latin-1")
            for row in csv.DictReader(io.StringIO(text)):
                yield sex, row["Given Name"], int(row["Amount"])


def _census_rows(archive: Path) -> list[dict[str, str]]:
    with zipfile.ZipFile(archive) as zipped:
        text = zipped.read("Names_2010Census.csv").decode("utf-8")
    return list(csv.DictReader(io.StringIO(text)))


def _write(name: str, header: list[str], columns: str, lines: list[str]) -> None:
    path = Path(str(files("synthetichealthdata.data").joinpath(name)))
    comment = [f"# {line}" for line in header]
    path.write_text("\n".join([*comment, columns, *lines]) + "\n", encoding="utf-8")


def checked(archive: Path, published: str) -> str:
    """The SHA-256 of `archive`, which must be that of the file published as `published`."""
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != SOURCES[published]:
        raise ValueError(
            f"{archive} is not {published}: its SHA-256 is {digest}, not {SOURCES[published]}"
        )
    return digest


def main(baby_names: Path, census: Path) -> None:
    # Both are checked before either list is written.
    hashes = [checked(baby_names, "baby-names-1944-2013.zip"), checked(census, "names.zip")]
    made = (
        f"GENERATED by python -m synthetichealthdata.cohort.namelist on {date.today()}: "
        "do not edit by hand."
    )
    given = given_names(_baby_rows(baby_names), GIVEN_MINIMUM)
    _write(
        "given_names.csv",
        [
            "The given names a cohort draws from, with the sex of the babies given each.",
            made,
            "Source: Government of South Australia, Attorney-General's Department, Popular",
            "Baby Names, 1944 to 2013, licensed under CC BY 4.0.",
            "https://data.sa.gov.au/data/dataset/popular-baby-names",
            f"Kept: a name given to at least {GIVEN_MINIMUM} babies of that sex over those years.",
            f"SHA-256 of baby-names-1944-2013.zip: {hashes[0]}",
        ],
        "name,sex",
        [f"{name},{sex}" for name, sex in given],
    )
    _write(
        "surnames.csv",
        [
            "The surnames a cohort draws from.",
            made,
            "Source: United States Census Bureau, Frequently Occurring Surnames from the 2010",
            "Census (a work of the US Government, in the public domain).",
            "https://www.census.gov/topics/population/genealogy/data/2010_surnames.html",
            f"Kept: the {SURNAMES} commonest, leaving out a surname when {HISPANIC_BELOW:g}% or",
            "more of its bearers reported Hispanic origin (a knob; see docs/cohort.md, Names).",
            f"SHA-256 of names.zip: {hashes[1]}",
        ],
        "name",
        surnames(_census_rows(census), SURNAMES, HISPANIC_BELOW),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
