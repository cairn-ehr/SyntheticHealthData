"""Draw a synthetic general-practice cohort: people, conditions, medicines and their tests.

Deterministic: the same seed always gives the same cohort, and each patient is drawn from a
stream of its own, so changing the size of a cohort never changes the patients already in it.
"""

from __future__ import annotations

import hashlib
import math
import random
import re
import sqlite3
import tomllib
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta
from functools import cache
from importlib.resources import files
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.documents import Context, documents_for
from synthetichealthdata.cohort.history import adverse_effects, allergy_list, past_medicines
from synthetichealthdata.cohort.identity import (
    addressed,
    elsewhere,
    known_to_hospital,
    misname,
    registrations,
    senders,
    sent_under,
    unidentified,
)
from synthetichealthdata.cohort.model import (
    CEASED,
    WITHHELD,
    Admission,
    Clinician,
    ConditionEntry,
    Document,
    Episode,
    MedicationEntry,
    NextOfKin,
    Panel,
    PatientRecord,
    Person,
    Registration,
)
from synthetichealthdata.cohort.physiology import (
    PANELS,
    REQUESTED,
    Baseline,
    draw_baseline,
    draw_chemistry,
    draw_extras,
    measure,
    measure_extras,
)
from synthetichealthdata.cohort.practice import (
    Locality,
    Practice,
    draw_practice,
    number_of_practices,
)
from synthetichealthdata.cohort.reports import further_reports
from synthetichealthdata.cohort.visits import untreated_pressure, visits
from synthetichealthdata.cohort.workdays import working_day

CHECKED_AFTER_START = frozenset({"acei_arb", "mra", "loop_diuretic", "thiazide_diuretic"})
"""The classes whose start is followed by a check of electrolytes ([monitoring]
`after_start_days`)."""

SEED_DIR = Path(__file__).resolve().parents[2] / "seed_data"
NAMES_DB = SEED_DIR.parent / "address_book.db"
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
WARFARIN_FBC = 180


@cache
def parameters() -> dict[str, Any]:
    text = files("synthetichealthdata.data").joinpath("cohort.toml").read_text("utf-8")
    return tomllib.loads(text)


@cache
def name_pool() -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    """(female given names, male given names, surnames) from the bundled name list.

    Given names and surnames are drawn independently, so no output pairs a row's names.
    """
    with sqlite3.connect(f"file:{NAMES_DB}?mode=ro", uri=True) as db:
        rows = db.execute("SELECT firstname, surname, gender FROM addresses").fetchall()
    female = tuple(sorted({g for f, _, sex in rows if sex == "F" and (g := _given(f))}))
    male = tuple(sorted({g for f, _, sex in rows if sex == "M" and (g := _given(f))}))
    surnames = tuple(sorted({s for _, s, _ in rows if s and _plausible(s)}))
    return female, male, surnames


def _plausible(name: str) -> bool:
    """One or two capitalised parts of two letters or more: drops entries like "A K"."""
    parts = name.split()
    return 1 <= len(parts) <= 2 and all(
        len(p) >= 2 and p[0].isupper() and all(c.isalpha() or c in "-'" for c in p) for p in parts
    )


def _given(name: str | None) -> str | None:
    first = (name or "").split()[:1]
    return first[0] if first and _plausible(first[0]) else None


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
    share of adults with a condition is higher (about 92% at 0.8). Children have none yet."""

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
    children.toml); 0 gives an adult cohort."""


def child_share(spec: CohortSpec) -> float:
    """The share of the cohort's patients who are children."""
    share = spec.child_share
    if share is None:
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


CHRONIC = (
    "hypertension",
    "type_2_diabetes",
    "dyslipidaemia",
    "ckd",
    "atrial_fibrillation",
    "heart_failure",
    "ischaemic_heart_disease",
    "asthma",
    "copd",
    "osteoarthritis",
    "chronic_back_pain",
    "depression",
    "anxiety",
    "gord",
    "hypothyroidism",
    "osteoporosis",
)
"""Drawn in this order, so a condition can depend on those before it."""


@cache
def calibration() -> dict[str, Any]:
    """ABS-calibrated prevalences (cohort_calibration.toml), or {} if none were generated."""
    path = files("synthetichealthdata.data").joinpath("cohort_calibration.toml")
    return tomllib.loads(path.read_text("utf-8")).get("conditions", {}) if path.is_file() else {}


@cache
def calibration_medicines() -> dict[str, Any]:
    """PBS-calibrated drug shares and items by class, or {} if none were generated."""
    path = files("synthetichealthdata.data").joinpath("cohort_calibration.toml")
    return tomllib.loads(path.read_text("utf-8")).get("medicines", {}) if path.is_file() else {}


def marginal(concept: str, sex: str, band: int) -> float:
    """A condition's prevalence in the population: ABS-calibrated where possible, then a
    published figure by sex, else illustrative."""
    found = calibration().get(concept)
    if found is not None:
        return float(found[sex][band])
    cfg = parameters()["conditions"][concept]
    if "prevalence_by_sex" in cfg:
        return float(cfg["prevalence_by_sex"][sex][band])
    return float(cfg["prevalence"][band])


def _expected_factor(concept: str, sex: str, band: int) -> float:
    """The mean of a condition's comorbidity multiplier across the population.

    Dividing the base rate by it keeps the overall prevalence at the marginal: without it,
    "CKD is twice as likely with diabetes" would inflate CKD above the ABS figure. The
    conditions it depends on are treated as independent of each other, an approximation.
    """
    factor = 1.0
    for other, f in parameters()["conditions"][concept].get("more_likely_with", {}).items():
        factor *= 1 + marginal(other, sex, band) * (f - 1)
    return factor


def draw_conditions(
    rng: random.Random, age: int, sex: str = "female"
) -> tuple[dict[str, bool], str | None]:
    cfg = parameters()["conditions"]
    has: dict[str, bool] = {}
    band = _band(age)
    for concept in CHRONIC:
        p = marginal(concept, sex, band) / _expected_factor(concept, sex, band)
        for other, factor in cfg[concept].get("more_likely_with", {}).items():
            if has.get(other):
                p *= factor
        has[concept] = rng.random() < min(p, 0.95)
    stage = None
    if has["ckd"]:
        stage = weighted(rng, cfg["ckd"]["stages"])
        if stage == "G5" and rng.random() < cfg["haemodialysis"]["share_of_g5"]:
            has["haemodialysis"] = has["esrf"] = True
    return has, stage


def _script(name: str) -> str:
    """The script a name is written in: latin, greek or cyrillic."""
    for ch in name:
        if ch.isalpha() and not ch.isascii():
            described = unicodedata.name(ch, "")
            if described.startswith("GREEK"):
                return "greek"
            if described.startswith("CYRILLIC"):
                return "cyrillic"
    return "latin"


@cache
def _surnames_by_script() -> dict[str, tuple[str, ...]]:
    found: dict[str, list[str]] = {}
    for surname in name_pool()[2]:
        found.setdefault(_script(surname), []).append(surname)
    return {script: tuple(names) for script, names in found.items()}


def draw_name(rng: random.Random, sex: str) -> tuple[str, str]:
    """(family, given), each from the bundled list and never both from one row of it. A given
    name in Greek or Cyrillic script takes a surname in the same script."""
    female, male, surnames = name_pool()
    given = rng.choice(female if sex == "female" else male)
    pool = _surnames_by_script().get(_script(given), surnames)
    return rng.choice(pool), given


def _in_band(ages: list[int], age: int) -> int:
    """The index of the last of `ages` (ascending lower bounds) that `age` has reached."""
    return max(0, sum(age >= low for low in ages) - 1)


def _status(rng: random.Random, sex: str, age: int, state: str) -> tuple[str, str | None]:
    """(Indigenous status code, concession card) for a patient ([population] in cohort.toml).
    Three draws are always taken."""
    cfg = parameters()["population"]
    known, indigenous, card = rng.random(), rng.random(), rng.random()
    status = cfg["indigenous_status"]
    if known < status["not_stated"]:
        code = "9"
    elif indigenous < status[state][_band(age)]:
        code = _pick(indigenous / status[state][_band(age)], status["origin"])
    else:
        code = "4"
    concession = cfg["concession"]
    i = _in_band(concession["ages"], age)
    held = None
    for kind in ("PCC", "CSHC", "HCC"):
        card -= concession[kind][i]
        if card < 0:
            held = kind
            break
    return code, held


def _death(rng: random.Random, sex: str, age: int, history_start: date, as_of: date) -> date | None:
    """The day the patient died, if they died during the history: the yearly probability of
    their sex and age ([population.mortality]) over its length. Two draws are always taken."""
    m = parameters()["population"]["mortality"]
    dies, when = rng.random(), rng.random()
    span = (as_of - history_start).days
    q = m[sex][_in_band(m["ages"], age)]
    if span < 120 or dies >= 1 - (1 - q) ** (span / 365.25):
        return None
    return history_start + timedelta(days=60 + int(when * (span - 60)))


@cache
def cohort_practices(spec: CohortSpec) -> tuple[Practice, ...]:
    """The practices of a cohort, the same for every patient of it."""
    cfg = parameters()["practice"]
    adults = spec.patients * (1 - child_share(spec))
    count = spec.practices or number_of_practices(round(adults), cfg)
    taken: set[str] = set()
    return tuple(
        draw_practice(
            stream(spec.seed, "practice", k),
            cfg,
            parameters()["population"]["states"],
            adults / count,
            name_pool(),
            STREETS,
            taken,
            childdata.parameters()["practice"],
        )
        for k in range(count)
    )


def _enrol(
    spec: CohortSpec, index: int, household: int | None = None
) -> tuple[Practice, Clinician, str, Locality]:
    """The patient's practice, usual GP, laboratory and suburb, from a stream of their own.

    Patients are shared among a practice's GPs by workload. Most use the practice's main
    laboratory and live in its own suburb; the rest use the other laboratory, or live in one
    of the nearest suburbs.
    """
    cfg = parameters()["practice"]
    rng = stream(spec.seed, "enrolment", index)
    practices = cohort_practices(spec)
    practice = practices[rng.randrange(len(practices))]
    if household is not None:
        # A relative attends the same practice and lives at the same address.
        practice = _enrol(spec, household)[0]
    gp = rng.choices(practice.gps, weights=practice.workloads)[0]
    main = rng.random() < cfg["main_laboratory_share"]
    laboratory = practice.laboratories[0 if main else 1]
    near = practice.catchment[1:]
    if rng.random() < cfg["own_suburb"] or not near:
        home = practice.catchment[0]
    else:
        home = rng.choices(near, weights=[x.people for x in near])[0]
    if household is not None:
        home = _enrol(spec, household)[3]
    return practice, gp, laboratory, home


def _relation(spec: CohortSpec, index: int) -> str | None:
    """twin or same_name if this patient is a relative of the one drawn just before, else
    None. Only an even-numbered patient can be one, so nobody is a relative of a relative, and
    each share in [identity.relatives] is doubled to make it a share of all patients. A child is
    nobody's twin or namesake, nor is the patient after one: a cohort with children has fewer."""
    cfg = parameters()["identity"]["relatives"]
    if index < 2 or index % 2 or is_child(spec, index) or is_child(spec, index - 1):
        return None
    u = stream(spec.seed, "relative", index).random()
    if u < 2 * cfg["twin"]:
        return "twin"
    return "same_name" if u < 2 * (cfg["twin"] + cfg["same_name"]) else None


def _draw_self(
    spec: CohortSpec, index: int, forced: tuple[int, str] | None = None
) -> tuple[random.Random, int, str, dict[str, bool], str | None]:
    """A patient's age, sex and conditions, and the stream they were drawn from, for the
    draws that follow. `forced` gives the age and sex of a patient drawn as a relative."""
    rng = stream(spec.seed, "patient", index)
    chronic = rng.random() < spec.chronic_share
    population = parameters()["population"]
    for _ in range(200):
        band = weighted(rng, population["age_weights"])
        low, high = (int(x) for x in band.split("-"))
        age = rng.randint(low, high)
        sex = "female" if rng.random() < population["female_share"][band] else "male"
        if forced is not None:
            age, sex = forced
        has, stage = draw_conditions(rng, age, sex)
        if not chronic or any(has.values()):
            break
    return rng, age, sex, has, stage


@cache
def _first_of_household(spec: CohortSpec, index: int) -> tuple[Person, int]:
    """The person and age of a patient who is not a relative: whom a relative is drawn from."""
    history_start = spec.as_of - timedelta(days=round(spec.history_years * 365.25))
    rng, age, sex, _, _ = _draw_self(spec, index)
    home = _enrol(spec, index)[3]
    return _person(spec, index, rng, sex, age, home, history_start), age


def _relative(spec: CohortSpec, index: int) -> tuple[str, Person, int, str] | None:
    """(relation, the other person, this patient's age, this patient's sex), or None."""
    relation = _relation(spec, index)
    if relation is None:
        return None
    cfg = parameters()["identity"]["relatives"]
    other, other_age = _first_of_household(spec, index - 1)
    rng = stream(spec.seed, "relative", index, "details")
    same_sex, gap = rng.random(), rng.randint(*cfg["generation"])
    if relation == "twin":
        opposite = "male" if other.sex == "female" else "female"
        sex = other.sex if same_sex < cfg["twin_same_sex"] else opposite
        return relation, other, other_age, sex
    age = other_age - gap if other_age - gap >= 18 else other_age + gap
    return (relation, other, age, other.sex) if age <= 98 else None


def _person(
    spec: CohortSpec,
    index: int,
    rng: random.Random,
    sex: str,
    age: int,
    home: Locality,
    history_start: date,
    relative: tuple[str, Person] | None = None,
) -> Person:
    as_of = spec.as_of
    birth = as_of - timedelta(days=int(age * 365.25 + rng.uniform(0, 364)))
    family, given = draw_name(rng, sex)
    status, card = _status(rng, sex, age, home.state)
    person = Person(
        id=f"SHD{index:06d}",
        family=family,
        given=given,
        sex=sex,
        birth_date=birth,
        ihi=ids.ihi(rng),
        medicare=ids.medicare_card(rng) + str(rng.randint(1, 5)),
        street=f"{rng.randint(1, 240)} {rng.choice(STREETS)} {rng.choice(STREET_KINDS)}",
        suburb=home.suburb,
        state=home.state,
        postcode=home.postcode,
        indigenous_status=status,
        concession_card=card,
        death_date=_death(rng, sex, age, history_start, as_of),
    )
    # What is and is not known about them, from a stream of its own ([identity]).
    cfg = parameters()["identity"]
    known = stream(spec.seed, "identity", index, "known")
    draws = [known.random() for _ in range(6)]
    middle = draw_name(known, sex)[1]
    noise = spec.identity_noise
    person = replace(person, middle=middle if draws[0] < cfg["middle_name"] else None)
    if draws[1] < cfg["no_medicare"] * noise:
        person = replace(person, medicare=None)
    if draws[2] < cfg["no_ihi_at_practice"] * noise:
        person = replace(person, ihi=None)
    if draws[3] < cfg["birth_year_only"] * noise:
        person = replace(person, birth_date=date(birth.year, 1, 1), birth_precision="year")
    elif draws[3] < (cfg["birth_year_only"] + cfg["birth_default_day"]) * noise:
        days = cfg["default_days"]
        month, day = (int(x) for x in days[int(draws[4] * len(days))].split("-"))
        person = replace(person, birth_date=date(birth.year, month, day), birth_precision="default")
    if relative is None:
        # A person with only one name ([identity.single_name]): the name they were given is
        # recorded as the family name, and the given name is left blank. Never one of two
        # relatives, who share a family name or a whole name.
        single = draws[5] < cfg["single_name"]["share"] * noise
        if single and _relation(spec, index + 1) is None:
            person = replace(person, family=person.given, given="", middle=None)
        return _social(spec, index, person, age, None)
    relation, other = relative
    shared = replace(
        person,
        family=other.family,
        street=other.street,
        suburb=other.suburb,
        state=other.state,
        postcode=other.postcode,
        relative_of=other.id,
        relation=relation,
    )
    if relation == "same_name":
        return _social(spec, index, replace(shared, given=other.given), age, other)
    # Twins: one date of birth, and one Medicare card with the next reference number.
    card_number = other.medicare
    if card_number is not None and person.medicare is not None:
        irn = int(card_number[10]) % 9 + 1
        shared = replace(shared, medicare=card_number[:10] + str(irn))
    twin = replace(shared, birth_date=other.birth_date, birth_precision=other.birth_precision)
    return _social(spec, index, twin, age, other)


def _social(
    spec: CohortSpec, index: int, person: Person, age: int, relative: Person | None
) -> Person:
    """Give a person their gender, the name they go by and their next of kin ([identity.gender],
    [identity.preferred_name] and [next_of_kin] in cohort.toml), from a stream of their own:
    fourteen draws whoever they are."""
    p = parameters()
    rng = stream(spec.seed, "identity", index, "social")
    u = [rng.random() for _ in range(10)]
    names = {sex: draw_name(rng, sex) for sex in ("female", "male")}
    sex = person.sex
    other_sex = "male" if sex == "female" else "female"

    cfg = p["identity"]["gender"]
    gender = sex
    if u[0] < cfg["differs"][_in_band(cfg["ages"], age)]:
        kinds = cfg["kinds"]
        binary = kinds["man"] if sex == "female" else kinds["woman"]
        gender = _pick(u[1], {other_sex: binary, "non-binary": kinds["non_binary"] / 2})

    cfg = p["identity"]["preferred_name"]
    short = p["identity"]["nicknames"].get(person.given)
    preferred = None
    if gender != sex and u[2] < cfg["with_gender"]:
        # A name of their gender; for a non-binary person, of either list.
        preferred = names[gender if gender in names else ("female", "male")[u[3] < 0.5]][1]
    elif short and u[2] < cfg["short_form"]:
        preferred = short
    elif person.middle and u[3] < cfg["middle_name"]:
        preferred = person.middle

    cfg = p["next_of_kin"]
    kin = None
    if relative is not None:
        # The relative the cohort drew them with: a twin, or a parent or child.
        if person.relation == "twin":
            relationship = "sibling"
        else:
            relationship = "parent" if relative.birth_date < person.birth_date else "child"
        kin = NextOfKin(relative.family, relative.given, relationship, relative.id)
    elif u[4] < cfg["recorded"]:
        partnered = u[5] < cfg["partnered"][sex][_in_band(cfg["ages"], age)]
        if partnered:
            group = "partnered_under_45" if age < 45 else "partnered"
        else:
            group = (
                "alone_under_40"
                if age < 40
                else "alone_40_to_64"
                if age < 65
                else "alone_65_and_over"
            )
        relationship = _pick(u[6], cfg["named"][group])
        if relationship == "spouse":
            kin_sex = sex if u[7] < cfg["same_sex_partner"] else other_sex
        else:
            kin_sex = "female" if u[7] < 0.5 else "male"
        family, given = names[kin_sex]
        # The one name of a person with only one is not a family's name: nobody shares it.
        if u[8] < cfg["same_family_name"][relationship] and person.given:
            family = person.family
        kin = NextOfKin(family, given, relationship)
    return replace(person, gender=gender, preferred_name=preferred, next_of_kin=kin)


def _medicines(
    rng: random.Random,
    has: dict[str, bool],
    onsets: dict[str, date],
    as_of: date,
    history_start: date,
    egfr_now: float,
    untreated_hba1c: float | None = None,
    also: frozenset[str] = frozenset(),
) -> tuple[MedicationEntry, ...]:
    """The medicines each condition is treated with.

    Each class is drawn on its own, so some patients take nothing for a condition. A
    condition may have classes that are commoner the worse it is ([treatment_intensity]:
    second-line glucose-lowering medicines by `untreated_hba1c`, and none at all for the
    mildest diabetes). Two classes that are not used together ([prescribing.not_together])
    are never both drawn.

    `egfr_now` is the kidney function at the end of the history, its lowest: a medicine is
    drawn only if it may still be taken then ([prescribing.min_egfr]), so nobody is left on
    metformin or a direct oral anticoagulant below its limit. The exception is a class in
    [prescribing.below_limit]: a share of patients take an SGLT2 inhibitor below its limit.

    A regimen ([treatment_regimen]) is drawn after the classes of the conditions: at most one
    of its classes, for the patients of its group ([treatment_groups]).
    """
    p = parameters()
    chosen: dict[str, MedicationEntry] = {}

    def start(drug_class: str, found: tuple[str, str | None], earliest: date) -> None:
        drug, pbs_code = found
        if rng.random() < p["prescribing"]["recent_start"]:
            started = as_of - timedelta(days=rng.randint(7, p["prescribing"]["recent_days"]))
            # Not before the condition it is for was diagnosed.
            started = max(started, min(earliest, as_of - timedelta(days=7)))
        else:
            span = max(1, (as_of - earliest).days - 30)
            started = earliest + timedelta(days=rng.randint(0, span))
        chosen[drug_class] = _entry(drug, drug_class, started, pbs_code)

    # `also` holds what narrows a drug choice without being a condition of its own, such as
    # heart_failure_reduced.
    conditions = {c for c, present in has.items() if present} | also
    apart = [set(pair) for pair in p["prescribing"].get("not_together", [])]
    # A kind of a condition (heart_failure_reduced) is treated from the condition's onset.
    onsets = onsets | {kind: onsets[kind.rsplit("_", 1)[0]] for kind in also}
    for condition, classes in p["treatment"].items():
        if condition not in conditions:
            continue
        graded = p.get("treatment_intensity", {}).get(condition, {})
        factor = intensity(untreated_hba1c) if graded and untreated_hba1c is not None else 1.0
        for drug_class, probability in classes.items():
            if drug_class in chosen:
                continue
            if any(drug_class in pair and pair & set(chosen) for pair in apart):
                continue
            if untreated_hba1c is not None and drug_class in graded.get("classes", ()):
                probability = min(0.95, probability * factor)
            if (
                untreated_hba1c is not None
                and untreated_hba1c < graded.get("diet_alone_below", 0)
                and drug_class in (*graded.get("classes", ()), *graded.get("first_line", ()))
            ):
                continue  # mild enough to be managed without a glucose-lowering medicine
            if rng.random() >= probability:
                continue
            found = _choose_drug(rng, drug_class, conditions, egfr_now)
            if found is None:
                # Below its eGFR limit. A share take it all the same ([prescribing.below_limit]),
                # as happens in practice, but nobody on dialysis.
                despite = p["prescribing"].get("below_limit", {}).get(drug_class, 0.0)
                if has.get("haemodialysis") or rng.random() >= despite:
                    continue
                found = _choose_drug(rng, drug_class, conditions)
                if found is None:
                    continue
            start(drug_class, found, onsets[condition])
    for group, regimen in p.get("treatment_regimen", {}).items():
        rule = p["treatment_groups"][group]
        if not all(has.get(c) for c in rule["with"]) or any(
            has.get(c) for c in rule.get("without", ())
        ):
            continue
        # One draw decides which class of the regimen, if any; a second which drug of it.
        u = rng.random()
        picked = None
        for drug_class, share in regimen.items():
            u -= share
            if u < 0:
                picked = drug_class
                break
        found = _choose_drug(rng, picked, conditions, egfr_now) if picked else None
        if picked is None or found is None or picked in chosen:
            continue
        start(picked, found, onsets[rule["with"][0]])
    # A drug that already holds another class is not taken beside it ([prescribing] holds).
    for drug, held in p["prescribing"].get("holds", {}).items():
        if any(m.drug == drug for m in chosen.values()):
            for drug_class in held:
                chosen.pop(drug_class, None)
    return tuple(sorted(chosen.values(), key=lambda m: (m.started, m.drug)))


def min_egfr(drug: str, drug_class: str) -> float:
    """The eGFR below which a medicine is not taken ([prescribing.min_egfr]), by drug, else
    by class, else none."""
    limits = parameters()["prescribing"]["min_egfr"]
    return float(limits.get(drug, limits.get(drug_class, 0.0)))


@cache
def _excess_scale() -> tuple[float, float, float]:
    """(floor, cap, mean) of how far an untreated diabetic HbA1c lies above the floor of its
    range, capped: the mean is taken over the distribution the cohort draws it from
    (cohort.toml's [hba1c]), by numerical integration."""
    cfg = parameters()["hba1c"]
    mean, sd = float(cfg["untreated_mean"]), float(cfg["untreated_sd"])
    low, high = (float(x) for x in cfg["untreated_range"])
    step, steps = 0.001, 12000

    def expected(cap: float) -> float:
        total = weight = 0.0
        for i in range(steps + 1):
            z = -6.0 + i * step
            density = math.exp(-0.5 * z * z)
            h = min(high, max(low, mean + sd * z))
            total += min(cap, h - low) * density
            weight += density
        return total / weight

    ratio = float(parameters()["treatment_intensity"]["type_2_diabetes"].get("cap", 2.5))
    cap = ratio * expected(math.inf)
    return low, cap, expected(cap)


def intensity(untreated_hba1c: float) -> float:
    """How much commoner than average a second-line glucose-lowering medicine is at this
    untreated HbA1c: proportional to its distance above the bottom of the range, with a mean
    of 1 across diabetic patients, so each class keeps its overall share."""
    low, cap, mean = _excess_scale()
    return min(cap, max(0.0, untreated_hba1c - low)) / mean


def _choose_drug(
    rng: random.Random,
    drug_class: str,
    conditions: set[str] | frozenset[str] = frozenset(),
    egfr: float | None = None,
) -> tuple[str, str | None] | None:
    """A drug of the class, by PBS dispensing shares where calibrated, and its PBS item.

    A condition can narrow the class to the drugs indicated for it ([prescribing.indicated]:
    only some beta blockers are for heart failure), or add a drug used only with it
    ([prescribing.added]: sacubitril with valsartan in heart failure, at the share given),
    and `egfr` rules out the drugs whose limit it is below. None if no drug of the class is
    left. One draw is always taken from `rng`, so a rule never shifts the draws that follow.
    """
    calibrated = calibration_medicines().get(drug_class)
    options = dict(
        calibrated["drugs"] if calibrated else parameters()["medicines"][drug_class]["drugs"]
    )
    for condition, classes in parameters()["prescribing"].get("indicated", {}).items():
        if condition in conditions and drug_class in classes:
            narrowed = {d: w for d, w in options.items() if d in classes[drug_class]}
            options = narrowed or options
    for condition, classes in parameters()["prescribing"].get("added", {}).items():
        if condition in conditions and drug_class in classes:
            extra = {d: float(w) for d, w in classes[drug_class].items()}
            scale = (1 - sum(extra.values())) / sum(options.values())
            options = {d: w * scale for d, w in options.items()} | extra
    u = rng.random()
    if egfr is not None:
        options = {d: w for d, w in options.items() if egfr >= min_egfr(d, drug_class)}
        if not options:
            return None
    drug = _pick(u, options)
    item = calibrated["items"].get(drug) if calibrated else None
    return drug, item["code"] if item else None


def _entry(drug: str, drug_class: str, started: date, pbs_code: str | None) -> MedicationEntry:
    p = parameters()
    return MedicationEntry(
        drug=drug,
        drug_class=drug_class,
        concepts=tuple(p.get("drug_concepts", {}).get(drug, [drug_class])),
        started=started,
        drugref=moiety_of(drug),
        pbs_code=pbs_code,
    )


def moiety_of(drug: str) -> str | None:
    """The drugref moiety a drug is coded with, from its UNII in cohort.toml's [unii]. None
    for a fixed-dose combination of two substances, which has no single moiety."""
    p = parameters()
    if drug in p["coding"]["uncoded_combinations"]:
        return None
    return ids.drugref_moiety(p["unii"][drug])


def substance_moiety(substance: str) -> str | None:
    """The drugref moiety of something an allergy entry names, or None where it is a group, a
    combination or a substance with no UNII in [unii]."""
    unii = parameters()["unii"].get(substance)
    return ids.drugref_moiety(unii) if unii else None


def class_drugs() -> dict[str, dict[str, float]]:
    """Each class's drugs with their shares: PBS-calibrated where possible."""
    calibrated = calibration_medicines()
    return {
        cls: dict(calibrated[cls]["drugs"] if cls in calibrated else m["drugs"])
        for cls, m in parameters()["medicines"].items()
    }


def _past_entry(drug: str, drug_class: str, started: date) -> MedicationEntry:
    item = calibration_medicines().get(drug_class, {}).get("items", {}).get(drug)
    return _entry(drug, drug_class, started, item["code"] if item else None)


STRENGTH = re.compile(r"(\d+(?:\.\d+)?)\s*(mg|micrograms?|g)\b")


@cache
def _strengths() -> dict[str, list[dict[str, Any]]]:
    """Each drug's forms and strengths with their PBS prescription shares, where calibrated."""
    return {
        drug: found
        for cls in calibration_medicines().values()
        for drug, found in cls.get("strengths", {}).items()
    }


def strength_of(form: str, drug: str = "") -> str | None:
    """The strength a PBS form states: "Tablet 40 mg" gives "40 mg".

    A combination's strengths are joined in the order of its name, whatever the order of the
    form: "codeine phosphate hemihydrate 30 mg with paracetamol 500 mg" gives "500 mg/30 mg"
    for paracetamol + codeine. Those of a drug in [dosing] `rounded` are rounded to whole
    numbers, as it is prescribed and labelled: "sacubitril 48.6 mg with valsartan 51.4 mg"
    gives "49 mg/51 mg".
    """
    found = STRENGTH.findall(form)
    if not found:
        return None
    parts = drug.split(" + ")
    if len(parts) == 1:
        return f"{found[0][0]} {found[0][1]}"
    pieces = re.split(r" with | and ", form)
    ordered = []
    for ingredient in parts:
        stated = [STRENGTH.search(x) for x in pieces if ingredient.split()[-1] in x.lower()]
        if len(stated) == 1 and stated[0] is not None:
            ordered.append(stated[0].groups())
    if len(ordered) == len(parts):
        found = ordered
    if drug in parameters()["dosing"].get("rounded", ()):
        return "/".join(f"{round(float(n))} {unit}" for n, unit in found)
    return "/".join(f"{n} {unit}" for n, unit in found)


def _dose(rng: random.Random, record: PatientRecord) -> PatientRecord:
    """Give every medicine its strength and directions ([dosing] in cohort.toml).

    The strength is drawn from the drug's PBS prescription shares by form and strength, and
    the PBS item becomes that strength's. One draw is taken per medicine.
    """
    return replace(record, medications=tuple(_dosed(m, rng.random()) for m in record.medications))


def _dosed(m: MedicationEntry, u: float) -> MedicationEntry:
    """The medicine with a strength and directions: `u`, a uniform draw, picks the strength."""
    cfg = parameters()["dosing"]
    options = [
        o
        for o in _strengths().get(m.drug, [])
        if not any(words in o["form"] for words in cfg.get("not_drawn_forms", ()))
    ]
    u *= sum(o["share"] for o in options)
    directions = cfg["directions"].get(m.drug, cfg["directions"].get(m.drug_class))
    if not options:
        return replace(m, directions=directions or cfg["default"])
    chosen = options[-1]
    for option in options:
        u -= option["share"]
        if u < 0:
            chosen = option
            break
    form = chosen["form"]
    strength = None if m.drug_class in cfg["no_strength"] else strength_of(form, m.drug)
    if any(words in form for words in cfg.get("no_strength_forms", ())):
        strength = None
    for words, how in cfg.get("forms", {}).get(m.drug, {}).items():
        if words in form:
            directions = how
    if "extended release" in form and m.drug in cfg["extended_release"]:
        strength = f"XR {strength}" if strength else "XR"
        directions = cfg["extended_release"][m.drug]
    return replace(
        m,
        pbs_code=chosen["code"],
        form=chosen["form"],
        strength=strength,
        directions=directions or cfg["default"],
    )


def _leave_uncoded(rng: random.Random, record: PatientRecord) -> PatientRecord:
    """Take the code off a chosen share of conditions and medicines ([coding] in cohort.toml).

    The label, the concept keys and the PBS item stay, so the record still says what the row
    is: only the ICD-11 entity or the drugref moiety goes, as on a row a clinician typed
    without picking a term. One draw is taken per row, coded or not.
    """
    cfg = parameters()["coding"]
    shares = cfg["uncoded_conditions"]
    conditions = tuple(
        replace(c, icd11_entity=None)
        if rng.random() < shares.get(c.concept, shares["default"])
        else c
        for c in record.conditions
    )
    medications = tuple(
        replace(m, drugref=None) if rng.random() < cfg["uncoded_medicines"] else m
        for m in record.medications
    )
    return replace(record, conditions=conditions, medications=medications)


def _admit(
    rng: random.Random,
    record: PatientRecord,
    baseline: Baseline,
    history_start: date,
    as_of: date,
) -> PatientRecord:
    """At most one hospital admission, and what it changes in the record's medicines.

    The first eligible event in the history wins; each reason's time is exponential at its
    yearly rate. Heart failure starts the first missing class of its list at discharge, as
    kidney function allows; acute kidney injury withholds the listed classes from admission
    onwards (the record never restarts them, as a GP may not have).
    """
    cfg = parameters()["admissions"]
    age = record.person.age_on(history_start)
    dialysis = record.has("haemodialysis")
    classes = {m.drug_class for m in record.medications if m.stopped is None}
    eligible = {
        "heart_failure": record.has("heart_failure"),
        "acute_kidney_injury": not dialysis
        and (
            record.has("ckd")
            or (
                age >= cfg["acute_kidney_injury"]["min_age_without_ckd"]
                and bool(classes & {"acei_arb", "loop_diuretic", "thiazide_diuretic", "nsaid"})
            )
        ),
        "pneumonia": age >= cfg["pneumonia"]["min_age"],
    }
    span = (as_of - history_start).days
    times = {
        reason: round(rng.expovariate(cfg[reason]["rate"]) * 365.25)
        for reason, ok in eligible.items()
        if ok
    }
    times = {r: t for r, t in times.items() if 30 <= t <= span - 45}
    if not times:
        return record
    reason = min(times, key=lambda r: (times[r], r))
    admitted = history_start + timedelta(days=times[reason])
    low, high = cfg[reason]["stay"]
    discharged = admitted + timedelta(days=rng.randint(low, high))
    medications = list(record.medications)
    started: list[str] = []
    withheld: list[str] = []
    if reason == "heart_failure" and not dialysis:
        # The lowest eGFR of the history, as in _medicines: the medicine is never outgrown.
        egfr = baseline.egfr - baseline.egfr_decline * span / 365.25
        conditions = {c.concept for c in record.conditions}
        if record.heart_failure_reduced:
            conditions.add("heart_failure_reduced")
        taking = {m.drug_class for m in medications if m.active_on(discharged)}
        # A class the patient stopped for an adverse effect is not started again.
        effects = adverse_effects(parameters()["past_medicines"])
        taking |= {m.drug_class for m in medications if m.reason_stopped in effects}
        for drug_class in cfg[reason]["start_first_missing"]:
            if drug_class in taking:
                continue
            found = _choose_drug(rng, drug_class, conditions, egfr)
            later = next(
                (
                    i
                    for i, m in enumerate(medications)
                    if m.drug_class == drug_class and m.stopped is None
                ),
                None,
            )
            if later is not None:
                # The record starts this class later in the history: the admission brings
                # that start forward, so the class is never in the record twice.
                medications[later] = replace(medications[later], started=discharged)
                started.append(drug_class)
                break
            if found is not None:
                medications.append(_entry(found[0], drug_class, discharged, found[1]))
                started.append(drug_class)
                break
    if reason == "acute_kidney_injury":
        for i, m in enumerate(medications):
            if m.drug_class in cfg[reason]["withhold"] and m.active_on(admitted):
                why = CEASED if m.drug_class in cfg[reason]["cease"] else WITHHELD
                medications[i] = replace(m, stopped=admitted, reason_stopped=why)
                withheld.append(m.drug_class)
    admission = Admission(reason, admitted, discharged, tuple(started), tuple(withheld))
    if reason == "acute_kidney_injury":
        # How high the creatinine went and where it was at discharge, and whether and when
        # the GP restarts what was withheld. Four draws, taken last.
        aki = cfg[reason]
        peak, out = rng.uniform(*aki["peak_creatinine"]), rng.uniform(*aki["discharge_creatinine"])
        restart, after = rng.random(), rng.randint(*aki["restart_days"])
        day = working_day(discharged + timedelta(days=after))
        to_restart = [c for c in withheld if c not in aki["cease"]]
        would = restart < aki["restart_share"] and day < as_of - timedelta(days=7)
        admission = replace(
            admission,
            creatinine_factors=(peak, out),
            restarted=day if to_restart and would else None,
            restart_planned=day if would else None,
        )
    if reason == "heart_failure" and not dialysis:
        # The creatinine on admission and at discharge, which the GP's results then settle
        # from. Two draws, taken last. Not on dialysis, where creatinine means nothing.
        arrived = rng.uniform(*cfg[reason]["admission_creatinine"])
        left = rng.uniform(*cfg[reason]["discharge_creatinine"])
        admission = replace(admission, creatinine_factors=(arrived, left))
    return replace(
        record,
        medications=tuple(sorted(medications, key=lambda m: (m.started, m.drug))),
        admissions=(admission,),
    )


@cache
def _treated_for() -> dict[str, frozenset[str]]:
    """For each class, the conditions it is drawn for ([treatment] and [treatment_regimen])."""
    p = parameters()
    found: dict[str, set[str]] = {}
    for condition, classes in p["treatment"].items():
        for drug_class in classes:
            found.setdefault(drug_class, set()).add(condition)
    for group, regimen in p.get("treatment_regimen", {}).items():
        for drug_class in regimen:
            found.setdefault(drug_class, set()).update(p["treatment_groups"][group]["with"])
    # A kind of a condition (heart_failure_reduced) stands for the condition.
    known = p["conditions"]
    return {
        drug_class: frozenset(c if c in known else c.rsplit("_", 1)[0] for c in conditions)
        for drug_class, conditions in found.items()
    }


def _not_before_diagnosis(record: PatientRecord) -> PatientRecord:
    """No medicine begins before the first of the conditions it treats was diagnosed.

    An earlier medicine of a class (one that was stopped or changed for another) is dated
    back from the current one, and could fall before a condition that began during the
    history: it is moved to the day of the diagnosis, or dropped if it had ended by then.
    Nothing is drawn.
    """
    onset = {c.concept: c.onset for c in record.conditions}
    kept = []
    for m in record.medications:
        days = [onset[c] for c in _treated_for().get(m.drug_class, ()) if c in onset]
        first = min(days) if days else m.started
        if m.started >= first:
            kept.append(m)
        elif m.stopped is None or m.stopped > first + timedelta(days=30):
            kept.append(replace(m, started=first))
    return replace(record, medications=tuple(sorted(kept, key=lambda m: (m.started, m.drug))))


def _nephrologist_advises(record: PatientRecord, letter: Document) -> list[str]:
    """The classes a nephrologist's letter advises that a GP may start, in the order of
    [advice] `nephrology`.

    "Consider an ACE inhibitor or ARB if albuminuric and potassium allows" is advice with two
    conditions, and the GP reads them off the results the letter quotes: a uACR in category
    A2 or above ([monitoring] `albuminuria_a2`) and a potassium below
    [advice] `acei_arb_potassium_below`. An SGLT2 inhibitor is suggested outright.
    """
    cfg = parameters()["advice"]
    advice = " ".join(letter.facts["recommendations"])
    day = letter.written.date()
    # The latest result of each on that day: what the letter quotes.
    latest = Context(record, day).results()
    limit = parameters()["monitoring"]["albuminuria_a2"][record.person.sex]
    albuminuric = "uacr" in latest and latest["uacr"][0].value >= limit
    allowed = (
        "potassium" in latest and latest["potassium"][0].value < cfg["acei_arb_potassium_below"]
    )
    advised = {
        "acei_arb": "Consider an ACE inhibitor or ARB" in advice and albuminuric and allowed,
        "sglt2_inhibitor": "Suggest an SGLT2 inhibitor" in advice,
    }
    return [c for c in cfg["nephrology"] if advised.get(c)]


ADVISING = ("Endocrinology", "Nephrology")
"""The specialties whose letters may advise a medicine a GP then starts ([advice])."""


def _advised(
    rng: random.Random,
    record: PatientRecord,
    letter: Document,
    conditions: frozenset[str],
    egfr_now: float,
    end: date,
) -> MedicationEntry | None:
    """The medicine a GP starts on the advice of one specialist's letter ([advice] in
    cohort.toml), or None: at most one for a letter.

    A medicine is started only if the patient does not take its class and never stopped one
    of it, it may be taken with what they take ([prescribing.not_together]) and the eGFR at
    the end of the history allows it. Five draws are taken for a letter that advises a
    medicine, whatever comes of them, and none for one that does not.

    A class whose start is followed by a check of electrolytes (an ACE inhibitor or ARB)
    brings the day of that check with it (`check_after`), drawn here: the tests' stream
    takes no draw for it, so every result before the medicine's first day stays what it was.
    """
    cfg = parameters()["advice"]
    wanted = (
        cfg["endocrinology"]
        if letter.specialty == "Endocrinology"
        else _nephrologist_advises(record, letter)
    )
    if not wanted:
        return None
    followed, after = rng.random(), rng.randint(*cfg["days"])
    choice, strength, coded = random.Random(rng.random()), rng.random(), rng.random()
    day = working_day(letter.written.date() + timedelta(days=after))
    if followed >= cfg["followed"][letter.specialty] or day >= end - timedelta(days=7):
        return None
    taking = {m.drug_class for m in record.medications if m.stopped is None}
    # A class the patient stopped is not tried again on advice.
    stopped = {m.drug_class for m in record.medications if m.stopped is not None}
    apart = [set(pair) for pair in parameters()["prescribing"].get("not_together", [])]
    for drug_class in wanted:
        if drug_class in taking | stopped:
            continue
        if any(drug_class in pair and pair & taking for pair in apart):
            continue
        if drug_class == "acei_arb":
            # The potassium must still allow it on the day: the GP looks at the latest
            # result, which may be later than the one the letter quotes.
            latest = Context(record, day - timedelta(days=1)).results().get("potassium")
            if latest is None or latest[0].value >= cfg["acei_arb_potassium_below"]:
                continue
        # A nephrologist's "ACE inhibitor or ARB" is one of those, never sacubitril with
        # valsartan, which the kind of heart failure would otherwise add to the choice.
        known = parameters()["conditions"]
        plain = frozenset(c for c in conditions if c in known)
        found = _choose_drug(
            choice, drug_class, plain if drug_class == "acei_arb" else conditions, egfr_now
        )
        if found is None:
            continue
        entry = _dosed(_entry(found[0], drug_class, day, found[1]), strength)
        if drug_class in CHECKED_AFTER_START:
            checked = parameters()["monitoring"]["after_start_days"]
            entry = replace(entry, check_after=choice.randint(*checked))
        if coded < parameters()["coding"]["uncoded_medicines"]:
            entry = replace(entry, drugref=None)
        return entry
    return None


def _started_on_advice(record: PatientRecord, entry: MedicationEntry) -> PatientRecord:
    """The record with a medicine started on a specialist's advice, and with what a later
    acute kidney injury does to it.

    The admission was drawn before the advice was followed, and withheld what the patient
    took then. A medicine started since is withheld on the same day if its class is one a
    hospital withholds ([admissions.acute_kidney_injury] `withhold`), and restarted by the
    GP on the day the admission planned, like the rest. Nothing is drawn, and nothing before
    the medicine's first day changes.
    """
    cfg = parameters()["admissions"]["acute_kidney_injury"]
    entries = [entry]
    admissions = list(record.admissions)
    for i, a in enumerate(admissions):
        struck = a.reason == "acute_kidney_injury" and entry.drug_class in cfg["withhold"]
        if not struck or not entry.active_on(a.admitted):
            continue
        ceased = entry.drug_class in cfg["cease"]
        entries = [
            replace(entry, stopped=a.admitted, reason_stopped=CEASED if ceased else WITHHELD)
        ]
        day = a.restarted or a.restart_planned
        if day is not None and not ceased:
            # The same medicine again, with its own check of electrolytes after it.
            entries.append(replace(entry, started=day))
            admissions[i] = replace(a, restarted=day)
        admissions[i] = replace(admissions[i], withheld=(*a.withheld, entry.drug_class))
    both = sorted((*record.medications, *entries), key=lambda m: (m.started, m.drug))
    return replace(record, medications=tuple(both), admissions=tuple(admissions))


def _restart(record: PatientRecord) -> PatientRecord:
    """Restart the medicines a hospital withheld, on the day the admission gives.

    Each is the same medicine as before, with its strength, directions and coding: the
    withheld entry stays in the record, stopped on the day of admission, and a new one
    begins. Nothing is drawn.
    """
    medications = list(record.medications)
    for a in record.admissions:
        if a.restarted is None:
            continue
        for m in record.medications:
            # Not a medicine the record replaces after the admission: an ACE inhibitor that
            # was to be changed for an ARB is not restarted beside it.
            replaced = any(
                x.drug_class == m.drug_class and x.started > a.admitted for x in record.medications
            )
            if m.reason_stopped == WITHHELD and m.stopped == a.admitted and not replaced:
                medications.append(
                    replace(m, started=a.restarted, stopped=None, reason_stopped=None)
                )
    return replace(
        record, medications=tuple(sorted(medications, key=lambda m: (m.started, m.drug)))
    )


def albuminuria(record: PatientRecord, baseline: Baseline, day: date) -> str:
    """A1, A2 or A3 from the patient's usual uACR on `day`, with the medicines then taken."""
    m = parameters()["monitoring"]
    c = baseline.chemistry
    if c is None:
        return "A1"
    classes = {x.drug_class for x in record.taking(day)}
    uacr = c.uacr * (0.65 if "acei_arb" in classes else 1.0)
    uacr *= 0.7 if "sglt2_inhibitor" in classes else 1.0
    sex = record.person.sex
    if uacr > m["albuminuria_a3"][sex]:
        return "A3"
    return "A2" if uacr >= m["albuminuria_a2"][sex] else "A1"


def ckd_plan(stage: str, category: str) -> str:
    """Kidney Health Australia's action plan colour for a CKD stage (G3a to G5) and A1-A3."""
    if category == "A3" or stage in ("G4", "G5"):
        return "red"
    if stage == "G3b" or category == "A2":
        return "orange"
    return "yellow"


def _interval(record: PatientRecord, stage: str | None, category: str = "A1") -> int:
    m = parameters()["monitoring"]
    candidates = [m["default"]]
    for concept in ("hypertension", "type_2_diabetes", "heart_failure"):
        if record.has(concept):
            candidates.append(m[concept])
    if stage == "G5":
        candidates.append(m["G5"])
    elif stage:
        candidates.append(m["ckd_plan"][ckd_plan(stage, category)])
    return int(min(candidates))


def _collection_times(
    rng: random.Random,
    record: PatientRecord,
    history_start: date,
    as_of: date,
    category: str = "A1",
    requests: random.Random | None = None,
) -> Iterator[tuple[date, tuple[str, ...], tuple[str, ...], bool]]:
    """(day, panels, reasons, own) of every collection, oldest first. `requests` is the
    stream the added tests are drawn from ([requests]); without it none is added. `own` marks
    the check after a medicine started on advice, which is measured from its own stream."""
    m = parameters()["monitoring"]
    planned: dict[date, tuple[set[str], set[str]]] = {}

    def plan(day: date, panel: str, reason: str) -> None:
        day = working_day(day)
        if history_start <= day < as_of:
            panels, reasons = planned.setdefault(day, (set(), set()))
            panels.add(panel)
            reasons.add(reason)

    interval = _interval(record, record.ckd_stage, category)
    day = history_start + timedelta(days=rng.randint(0, interval))
    diabetic = record.has("type_2_diabetes")
    on_statin = any(x.drug_class == "statin" for x in record.medications)
    lipids_due = record.has("dyslipidaemia") or diabetic or on_statin
    acr_due = diabetic or record.ckd_stage is not None
    fbc_every = m["fbc_every"] if not record.ckd_stage or record.ckd_stage in ("G3a", "G3b") else 90
    yearly = m["fbc_every"]
    last: dict[str, date] = {}

    def due(panel: str, every: int) -> bool:
        return panel not in last or (day - last[panel]).days >= every - 30

    while day < as_of:
        plan(day, "EUC", "routine monitoring")
        for panel, every, wanted in (
            ("FBC", fbc_every, True),
            ("LFT", yearly, True),
            ("LIPIDS", yearly, lipids_due),
            ("ACR", yearly, acr_due),
        ):
            if wanted and due(panel, every):
                plan(day, panel, "routine monitoring")
                last[panel] = day
        if diabetic:
            plan(day, "HBA1C", "diabetes review")
        day += timedelta(days=max(14, round(interval * rng.uniform(0.8, 1.2))))
    low, high = parameters()["admissions"]["discharge_euc_days"]
    for a in record.admissions:
        plan(
            a.discharged + timedelta(days=rng.randint(low, high)), "EUC", "after hospital discharge"
        )
    for med in record.medications:
        if med.drug_class in CHECKED_AFTER_START and med.check_after is None:
            after = rng.randint(*m["after_start_days"])
            plan(med.started + timedelta(days=after), "EUC", f"after starting {med.drug}")
        if med.drug == "warfarin":
            day = max(med.started, history_start) + timedelta(days=rng.randint(0, 27))
            while day < (med.stopped or as_of):
                plan(day, "INR", "warfarin monitoring")
                day += timedelta(days=max(7, round(m["warfarin_inr"] * rng.uniform(0.7, 1.3))))
    if requests is not None:
        _request(requests, record, history_start, as_of, planned)
    # The check after a medicine started on advice, planned last and always a collection of
    # its own (the next working day that has none): it takes no draw here, and _episodes
    # measures it from a stream of its own, so no other collection is changed by it.
    own: set[date] = set()
    for med in record.medications:
        if med.drug_class in CHECKED_AFTER_START and med.check_after is not None:
            day = working_day(med.started + timedelta(days=med.check_after))
            while day in planned:
                day = working_day(day + timedelta(days=1))
            if history_start <= day < as_of:
                plan(day, "EUC", f"after starting {med.drug}")
                own.add(day)
    for day in sorted(planned):
        panels, reasons = planned[day]
        yield day, tuple(sorted(panels)), tuple(sorted(reasons)), day in own


def _request(
    rng: random.Random,
    record: PatientRecord,
    history_start: date,
    as_of: date,
    planned: dict[date, tuple[set[str], set[str]]],
) -> None:
    """Add the tests a GP requests now and then to routine collections ([requests]).

    In each year of the history each test is added, at its probability for the patient, to
    the year's first routine collection. Thyroid function is also added to the first routine
    collection six weeks or more after levothyroxine starts. No collection is created, and
    one draw is taken per test and year from a stream of its own, so the other tests of a
    collection are what they were.
    """
    cfg = parameters()["requests"]
    routine = sorted(d for d, (_, reasons) in planned.items() if "routine monitoring" in reasons)
    age = record.person.age_on(history_start)
    band, sex = _band(age), record.person.sex
    year = 0
    while history_start + timedelta(days=365 * year) < as_of:
        start = history_start + timedelta(days=365 * year)
        window = [d for d in routine if start <= d < start + timedelta(days=365)]
        taking = {m.drug_class for m in record.taking(window[0])} if window else set()
        held = {c.concept for c in record.conditions if window and c.onset <= window[0]}
        for panel in REQUESTED:
            rule = cfg[panel]
            p = float(rule[sex][band])
            for drug_class, share in rule.get("with_class", {}).items():
                p = max(p, share) if drug_class in taking else p
            for concept, share in rule.get("with_condition", {}).items():
                p = max(p, share) if concept in held else p
            if rng.random() < p and window:
                planned[window[0]][0].add(panel)
                planned[window[0]][1].add(rule["reason"])
        year += 1
    for med in record.medications:
        if med.drug_class == "levothyroxine" and med.started >= history_start:
            settled = med.started + timedelta(days=42)
            later = [
                d for d in routine if d >= settled and (med.stopped is None or d < med.stopped)
            ]
            if later:
                planned[later[0]][0].add("TFT")
                planned[later[0]][1].add(f"after starting {med.drug}")


def _episodes(
    seed: int, record: PatientRecord, baseline: Baseline, history_start: date, as_of: date
) -> tuple[Episode, ...]:
    rng = stream(seed, "tests", record.person.id)
    # The added tests have streams of their own, so that they change no other result.
    added = stream(seed, "added tests", record.person.id)
    zone = ZoneInfo(ZONES.get(record.person.state, "Australia/Sydney"))
    effects = parameters()["effects"]
    laboratory = parameters().get("laboratory")
    out = []
    for n, (day, panel_codes, reasons, own) in enumerate(
        _collection_times(
            rng,
            record,
            history_start,
            as_of,
            albuminuria(record, baseline, history_start),
            stream(seed, "requests", record.person.id),
        ),
        1,
    ):
        # The tests' stream, or for a check after a medicine started on advice a stream of
        # its own: that collection is not there when the advice is not followed, and must
        # not move the draws of the collections after it.
        source = stream(seed, "advised check", record.person.id, day.isoformat()) if own else rng
        collected = datetime.combine(
            day, time(source.randint(7, 11), source.choice((0, 15, 30, 45))), zone
        )
        issued = collected + timedelta(hours=source.uniform(4, 30))
        panels = []
        for code in panel_codes:
            title, section, analytes = PANELS[code]
            if code in REQUESTED:
                assert baseline.extras is not None
                results = measure_extras(
                    record, baseline.extras, history_start, day, analytes, effects, added
                )
                if not results:
                    continue  # PSA requested for a woman: never, but nothing to report
            else:
                results = measure(
                    record, baseline, history_start, day, analytes, effects, source, laboratory
                )
            specimen = "Urine" if code == "ACR" else "Blood"
            panels.append(
                Panel(code=code, title=title, section=section, results=results, specimen=specimen)
            )
        out.append(
            Episode(
                id=f"{record.person.id}-{n:03d}",
                collected=collected,
                issued=issued.replace(minute=issued.minute, second=0, microsecond=0),
                panels=tuple(panels),
                reasons=reasons,
            )
        )
    return tuple(out)


def _with_senders(
    spec: CohortSpec,
    index: int,
    record: PatientRecord,
    band: int,
    old_home: tuple[str, str, str, str],
) -> tuple[Registration, ...]:
    """The patient as each organisation that may send a document about them holds them
    (identity.senders): none without identity noise. Each is drawn from a stream of its own,
    named by the holder, so that none changes another or anything else of the patient.

    The imaging practice's and every clinic's are drawn here, before it is known which of
    them the patient will attend: `identity.addressed` drops those that sent nothing. The
    hospital's is drawn for a patient who was admitted, and begins when the hospital knew
    who they were.
    """
    if spec.identity_noise <= 0:
        return ()
    person = record.person
    since = known_to_hospital(record.admissions, record.registrations)
    found: list[Registration] = []
    for kind, holder in senders(person.state):
        if kind == "hospital" and since is None:
            continue
        rng = stream(spec.seed, "identity", index, "sender", holder)
        held = elsewhere(
            rng,
            person,
            kind,
            holder,
            ids.luhn_number(rng, 8),
            band,
            spec.identity_noise,
            parameters()["identity"],
            name_pool()[2],
            old_home,
        )
        found.append(replace(held, valid_from=since) if kind == "hospital" else held)
    return tuple(found)


def _names_as_held(
    spec: CohortSpec, index: int, person: Person, held: tuple[Registration, ...]
) -> tuple[Registration, ...]:
    """Each registration with the names in the fields its holder has them in
    (identity.misname): swapped in a few, and for a person with one name held in one of
    several ways. Each from a stream named by the holder and its number for the patient, so
    that a registration is the same whichever others the patient has."""
    return tuple(
        misname(
            stream(spec.seed, "identity", index, "names", x.holder, x.id),
            x,
            person,
            spec.identity_noise,
            parameters()["identity"],
        )
        for x in held
    )


def draw_patient(spec: CohortSpec, index: int) -> tuple[PatientRecord, Baseline]:
    history_start = spec.as_of - timedelta(days=round(spec.history_years * 365.25))
    related = _relative(spec, index)
    rng, age, sex, has, stage = _draw_self(spec, index, related[2:] if related else None)
    practice, gp, laboratory, home = _enrol(spec, index, index - 1 if related else None)
    person = _person(
        spec, index, rng, sex, age, home, history_start, related[:2] if related else None
    )
    # Everything after a death is left out: the record ends on that day.
    end = person.death_date or spec.as_of
    cfg = parameters()["conditions"]
    onsets: dict[str, date] = {}
    for concept, present in has.items():
        if not present:
            continue
        # Most conditions predate the history. Their tests, physiology and documents run
        # from the history's first day, so an onset inside the history would leave
        # collections ("diabetes review") and letters dated before the diagnosis they are
        # about. Those in `may_begin_in_history` have no such tests: the same draw is spread
        # over the whole of the patient's adult years, up to 25, so some begin during the
        # history. One that would begin after the patient died begins before the history.
        longest = min(25.0, max(1.0, age - 18))
        room = max(1.0, longest - spec.history_years)
        drawn = rng.uniform(0.1, room)
        years_before = spec.history_years + drawn
        if concept in parameters()["may_begin_in_history"]:
            anywhere = 0.1 + (drawn - 0.1) / (room - 0.1) * (longest - 0.1)
            if spec.as_of - timedelta(days=round(anywhere * 365.25)) < end - timedelta(days=60):
                years_before = anywhere
        onsets[concept] = spec.as_of - timedelta(days=round(years_before * 365.25))
    if "haemodialysis" in onsets:
        # Kidney disease, then kidney failure, then dialysis: never the other way round.
        onsets["esrf"] = max(onsets["ckd"], onsets["esrf"])
        onsets["haemodialysis"] = max(onsets["esrf"], onsets["haemodialysis"])
    conditions = [
        ConditionEntry(concept, cfg[concept]["label"], cfg[concept].get("icd11_entity"), onset)
        for concept, onset in onsets.items()
    ]
    baseline = draw_baseline(rng, sex, age, stage, has.get("type_2_diabetes", False))
    chemistry = draw_chemistry(
        stream(spec.seed, "chemistry", index),
        sex,
        age,
        stage,
        has.get("type_2_diabetes", False),
        has.get("dyslipidaemia", False),
        diabetic_hba1c=(
            parameters()["hba1c"]["untreated_mean"],
            parameters()["hba1c"]["untreated_sd"],
        ),
        diabetic_range=(
            parameters()["hba1c"]["untreated_range"][0],
            parameters()["hba1c"]["untreated_range"][1],
        ),
        diabetic_triglyceride_factor=parameters()["diabetes"]["triglyceride_factor"],
        diabetic_hdl_shift=parameters()["diabetes"]["hdl_shift"],
        diabetic_uacr_factor=parameters()["diabetes"]["uacr_factor"],
        diabetic_cholesterol_shift=parameters()["diabetes"]["cholesterol_shift"],
    )
    extras = draw_extras(stream(spec.seed, "extras", index), sex, age)
    baseline = replace(baseline, chemistry=chemistry, extras=extras)
    # The kind of heart failure and the usual blood pressure, each from a stream of its own.
    heart = stream(spec.seed, "heart", index)
    failing = cfg["heart_failure"]
    reduced = bool(has.get("heart_failure")) and heart.random() < failing["reduced_share"]
    lvef = heart.randint(*failing["lvef_reduced" if reduced else "lvef_preserved"])
    egfr_now = baseline.egfr - baseline.egfr_decline * spec.history_years
    # The kind of a condition that narrows its treatment.
    kinds: frozenset[str] = frozenset(
        {"heart_failure_reduced" if reduced else "heart_failure_preserved"}
        if has.get("heart_failure")
        else ()
    )
    medications = _medicines(
        rng,
        has,
        onsets,
        end,
        history_start,
        egfr_now,
        chemistry.hba1c if has.get("type_2_diabetes") else None,
        kinds,
    )
    known = stream(spec.seed, "identity", index, "registrations")
    former = practice.catchment[known.randrange(len(practice.catchment))]
    former_street = f"{known.randint(1, 240)} {known.choice(STREETS)} {known.choice(STREET_KINDS)}"
    old_home = (former_street, former.suburb, former.state, former.postcode)
    record = PatientRecord(
        person=person,
        gp=gp,
        laboratory=laboratory,
        untreated_bp=untreated_pressure(
            stream(spec.seed, "pressure", index),
            bool(has.get("hypertension")),
            parameters()["blood_pressure"],
        ),
        heart_failure_reduced=reduced if has.get("heart_failure") else None,
        lvef=lvef if has.get("heart_failure") else None,
        registrations=registrations(
            known,
            person,
            _band(age),
            practice.name,
            laboratory,
            ids.luhn_number(known, 8),
            f"{person.id}D",
            spec.identity_noise,
            parameters()["identity"],
            name_pool()[2],
            old_home,
            history_start,
            end,
        ),
        conditions=tuple(sorted(conditions, key=lambda c: (c.onset, c.concept))),
        medications=medications,
        ckd_stage=stage,
    )
    record = past_medicines(
        stream(spec.seed, "past medicines", person.id),
        record,
        parameters()["past_medicines"],
        class_drugs(),
        _past_entry,
        end,
    )
    record = _not_before_diagnosis(record)
    record = _admit(
        stream(spec.seed, "admissions", person.id), record, baseline, history_start, end
    )
    # A patient who arrived at hospital unidentified has the hospital's placeholder among
    # their registrations: after the laboratory's and a second chart, so that those keep
    # their places.
    for n, a in enumerate(record.admissions):
        placeholder = unidentified(
            stream(spec.seed, "identity", index, "unidentified", n),
            person,
            a.admitted,
            a.discharged,
            spec.identity_noise,
            parameters()["identity"],
        )
        if placeholder is not None:
            record = replace(record, registrations=(*record.registrations, placeholder))
    # Then the registrations of the others who may send a document about the patient, so
    # that every registration above keeps its place; and how each holder has the names.
    record = replace(
        record,
        registrations=_names_as_held(
            spec,
            index,
            person,
            (*record.registrations, *_with_senders(spec, index, record, _band(age), old_home)),
        ),
    )
    record = _dose(stream(spec.seed, "dose", person.id), record)
    record = _leave_uncoded(stream(spec.seed, "coding", person.id), record)
    record = _restart(record)
    record = allergy_list(
        stream(spec.seed, "allergies", person.id),
        record,
        age,
        _band(age),
        parameters()["allergies"],
        parameters()["past_medicines"],
        substance_moiety,
        end,
    )
    zone = ZoneInfo(ZONES.get(person.state, "Australia/Sydney"))

    def course(record: PatientRecord) -> PatientRecord:
        """The record's tests, documents and visits, from its conditions and medicines."""
        episodes = _episodes(spec.seed, record, baseline, history_start, end)
        # Each collection is sent under the laboratory's registration of the day, if any.
        record = replace(
            record,
            episodes=tuple(
                replace(e, registration=sent_under(record, record.laboratory, e.collected.date()))
                for e in episodes
            ),
        )
        record = replace(
            record,
            documents=documents_for(record, stream(spec.seed, "documents", person.id), zone, end),
        )
        # Plain films, CT, histology and urine cultures, from a stream of their own, so that
        # the documents above are what they were without them.
        further = further_reports(
            record,
            stream(spec.seed, "reports", person.id),
            zone,
            history_start,
            end,
            _band(age),
            parameters()["reports"],
        )
        record = replace(
            record,
            documents=tuple(sorted((*record.documents, *further), key=lambda d: d.written)),
        )
        # Each document is sent under its sender's registration, and the registrations of
        # those who sent nothing are dropped.
        return addressed(record)

    first = course(record)
    # What a specialist advised and the GP then started. Letters are weighed oldest first,
    # and after each medicine the history is run again, so that a later letter is the one
    # the record has with that medicine in it (an SGLT2 inhibitor lowers the HbA1c that an
    # endocrinologist's letter would have followed). A medicine changes nothing before its
    # first day: its class adds no draw to the tests' stream (see _collection_times), so
    # the letter that advised it, and the results it rests on, are what they were.
    advice = stream(spec.seed, "advice", person.id)
    held = frozenset({c for c, present in has.items() if present} | kinds)
    weighed = 0
    while True:
        letters = [
            d for d in first.documents if d.kind == "specialist_letter" and d.specialty in ADVISING
        ]
        if weighed >= len(letters):
            break
        entry = _advised(advice, first, letters[weighed], held, egfr_now, end)
        weighed += 1
        if entry:
            record = _started_on_advice(record, entry)
            first = course(record)
    record = visits(
        stream(spec.seed, "visits", person.id),
        first,
        practice.gps,
        age,
        zone,
        history_start,
        end,
        parameters()["encounters"],
        parameters()["blood_pressure"],
    )
    return record, baseline


def draw_cohort(spec: CohortSpec) -> list[PatientRecord]:
    from synthetichealthdata.cohort.children import draw_child  # it imports this module

    return [
        draw_child(spec, i) if is_child(spec, i) else draw_patient(spec, i)[0]
        for i in range(1, spec.patients + 1)
    ]
