"""Diagnoses, specialties and facilities for synthetic records, from the files in seed_data/.

This replaces the old SQLite-backed MedicalData module. Everything is read straight from the
seed files: no database to build and no language model calls. Draws are reproducible when
given a random.Random.

- ICPC-2 rubrics come from seed_data/icpc-2e-v7.0-shorttitle.csv. Process codes are never
  drawn. Which specialties see which chapter, and which rubrics are limited by sex or age,
  is set in synthetichealthdata/data/icpc2_chapters.toml for clinical review.
- Specialties come from seed_data/medical_specialities_AU.txt.
- Facilities come from seed_data/list_of_declared_hospitals.tsv. These are real hospitals.
"""

from __future__ import annotations

import csv
import random
import tomllib
from dataclasses import asdict, dataclass
from functools import cache
from importlib.resources import files
from pathlib import Path
from typing import Any

SEED_DIR = Path(__file__).resolve().parents[1] / "seed_data"
ICPC_FILE = "icpc-2e-v7.0-shorttitle.csv"
SPECIALTIES_FILE = "medical_specialities_AU.txt"
HOSPITALS_FILE = "list_of_declared_hospitals.tsv"
GENERALIST = "General Practice"
PAEDIATRIC_AGE = 16
"""Below this age a patient may have paediatric-only rubrics, and not adult-only ones."""


@dataclass(frozen=True)
class Rubric:
    code: str
    issue: str
    chapter: str
    kind: str
    """"symptom" (01-29) or "diagnosis" (70-99), as ICPC-2 components 1 and 7."""
    sex: str | None
    """"female" or "male" if only that sex can have it."""
    ages: tuple[int, int] | None

    def fits(self, sex: str | None, age: int | None) -> bool:
        if self.sex and sex and self.sex != sex:
            return False
        return not (self.ages and age is not None and not self.ages[0] <= age <= self.ages[1])


@dataclass(frozen=True)
class Chapter:
    letter: str
    title: str
    specialties: tuple[str, ...]


@cache
def _map() -> dict[str, Any]:
    text = files("synthetichealthdata.data").joinpath("icpc2_chapters.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def chapters() -> dict[str, Chapter]:
    return {
        letter: Chapter(letter, c["title"], tuple(c["specialties"]))
        for letter, c in _map()["chapters"].items()
    }


@cache
def rubrics(seed_dir: Path = SEED_DIR) -> tuple[Rubric, ...]:
    """Every ICPC-2 rubric that can be a patient's problem."""
    config = _map()
    found = []
    with (seed_dir / ICPC_FILE).open(newline="", encoding="utf-8") as f:
        for row in csv.reader(f, delimiter=";"):
            if len(row) != 2:
                continue
            code, issue = row[0].strip(), row[1].strip()
            chapter = config["chapters"].get(code[:1])
            number = code[1:]
            if chapter is None or not number.isdigit():
                continue  # process codes are "-30" to "-69"
            n = int(number)
            if not (1 <= n <= 29 or 70 <= n <= 99):
                continue
            own = config.get("rubrics", {}).get(code, {})
            if own.get("exclude"):
                continue
            ages = own.get("ages", chapter.get("ages"))
            found.append(
                Rubric(
                    code=code,
                    issue=issue,
                    chapter=code[0],
                    kind="symptom" if n <= 29 else "diagnosis",
                    sex=own.get("sex", chapter.get("sex")),
                    ages=(int(ages[0]), int(ages[1])) if ages else None,
                )
            )
    return tuple(found)


@cache
def specialties(seed_dir: Path = SEED_DIR) -> tuple[tuple[str, str | None], ...]:
    """(specialty, subspecialty or None) for every line of the Medical Board's list."""
    out: list[tuple[str, str | None]] = []
    for line in (seed_dir / SPECIALTIES_FILE).read_text("utf-8").splitlines():
        names = [n.strip() for n in line.split(",") if n.strip()]
        if not names:
            continue
        out.append((names[0], None))
        out.extend((names[0], sub) for sub in names[1:])
    return tuple(out)


def chapters_for(specialty: str | None) -> tuple[set[str], bool]:
    """The chapters a specialty draws from, and whether it sees children only.

    A paediatric subspecialty draws from its adult counterpart's chapters ("Paediatric
    Cardiology" from Cardiology's). A specialty the map does not name draws from every chapter.
    """
    if not specialty:
        return set(chapters()), False
    paediatric = specialty.startswith("Paediatric ") or specialty in {
        "Paediatrics and Child Health",
        "General Paediatrics",
        "Community Child Health",
        "Neonatal and Perinatal Medicine",
    }
    name = specialty.removeprefix("Paediatric ")
    found = {c.letter for c in chapters().values() if name in c.specialties}
    return (found or set(chapters())), paediatric


def writes_letters(specialty: str) -> bool:
    """False for specialties that do not usually write consultation letters to a GP."""
    return specialty not in set(_map().get("letters", {}).get("exclude", []))


def specialty_fits(specialty: str, age: int | None) -> bool:
    """False for a specialty that would not see a patient of this age."""
    if age is None:
        return True
    _, paediatric = chapters_for(specialty)
    if paediatric:
        return age < PAEDIATRIC_AGE
    if specialty == "Geriatric Medicine":
        return age >= 65
    return True


def random_diagnosis(
    domain: str | None = None,
    include_female_only: bool = False,
    include_paediatric: bool = False,
    *,
    sex: str | None = None,
    age: int | None = None,
    kinds: tuple[str, ...] = ("symptom", "diagnosis"),
    rng: random.Random | None = None,
    db_name: object = None,
) -> dict[str, Any]:
    """A rubric a patient of this sex and age could have, seen by this specialty.

    Give sex ("female" or "male") and age where known. The older include_female_only and
    include_paediatric flags are honoured when they are not: without sex, rubrics limited to
    one sex are drawn only if include_female_only is set (male-only rubrics are never drawn
    then); without age, paediatric rubrics only if include_paediatric is set. db_name is
    accepted for compatibility and ignored.

    Returns code, issue, domain (the specialty, or General Practice), chapter, kind, sex and
    ages. Returns {} only if nothing at all fits.
    """
    rng = rng or random.Random()
    wanted, paediatric_only = chapters_for(domain)
    if paediatric_only and age is None:
        include_paediatric = True

    def ok(r: Rubric) -> bool:
        if r.chapter not in wanted or r.kind not in kinds:
            return False
        if sex is not None or age is not None:
            return r.fits(sex, age)
        if r.sex and not (include_female_only and r.sex == "female"):
            return False
        return not (r.ages and r.ages[0] < PAEDIATRIC_AGE and not include_paediatric)

    pool = [r for r in rubrics() if ok(r)]
    if not pool:
        return {}
    chosen = rng.choice(pool)
    found = asdict(chosen)
    found["domain"] = domain or GENERALIST
    return found


def random_speciality(
    generalist_ratio: float = 0.7, rng: random.Random | None = None, db_name: object = None
) -> str:
    """General Practice with probability generalist_ratio, otherwise any (sub)specialty."""
    rng = rng or random.Random()
    if rng.random() < generalist_ratio:
        return GENERALIST
    specialty, sub = rng.choice(specialties())
    return sub or specialty


@cache
def facilities(seed_dir: Path = SEED_DIR) -> tuple[dict[str, str | None], ...]:
    out = []
    with (seed_dir / HOSPITALS_FILE).open(newline="", encoding="utf-8") as f:
        rows = csv.reader(f, delimiter="\t")
        header = [h.strip().upper() for h in next(rows)]
        if header[:7] != [
            "PUBLIC",
            "STATE",
            "NAME",
            "PROVIDER_NO",
            "STREET_ADDRESS",
            "SUBURB",
            "POSTCODE",
        ]:
            raise ValueError(f"unexpected header in {HOSPITALS_FILE}: {header[:7]}")
        for row in rows:
            if len(row) < 7 or not row[2].strip():
                continue
            out.append(
                {
                    "sector": row[0].strip().lower(),
                    "name": row[2].strip(),
                    "street_address": " ".join(row[4].split()),
                    "suburb": row[5].strip(),
                    "state": row[1].strip(),
                    "postcode": row[6].strip(),
                    "provider_number": row[3].strip(),
                    "phone": None,
                    "fax": None,
                    "website": None,
                    "email": None,
                }
            )
    return tuple(out)


def random_facility(
    type: int | None = 1,
    postcode: str | None = None,
    state: str | None = None,
    *,
    sector: str | None = None,
    rng: random.Random | None = None,
    db_name: object = None,
) -> dict[str, str | None]:
    """A declared hospital, optionally in one state or postcode, public or private.

    type is accepted for compatibility: every facility in the seed list is a hospital.
    """
    rng = rng or random.Random()
    pool = [
        f
        for f in facilities()
        if (postcode is None or f["postcode"] == postcode)
        and (state is None or (f["state"] or "").upper() == state.upper())
        and (sector is None or f["sector"] == sector.lower())
    ]
    return dict(rng.choice(pool)) if pool else {}
