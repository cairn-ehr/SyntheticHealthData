"""Who an adult patient is: name, status, practice, household and next of kin.

`_draw_self` draws the age, sex and conditions; `_enrol` the practice, GP, laboratory and suburb;
`_person` the person, with what is and is not known about them ([identity] in cohort.toml); and
`_relative` decides whether the patient is the twin or namesake of the one before. Each takes its
draws from a stream named for it (`spec.stream`), so none changes another.

Children are drawn in `cohort/children.py`, which uses `_enrol`, `_status` and
`_first_of_household` from here to put a child in a parent's household.
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from typing import Any

from synthetichealthdata.cohort import childdata, remote
from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.model import Clinician, NextOfKin, Person
from synthetichealthdata.cohort.practice import (
    PRACTICE_KINDS,
    Locality,
    Practice,
    draw_practice,
    number_of_practices,
)
from synthetichealthdata.cohort.prevalence import draw_conditions
from synthetichealthdata.cohort.spec import (
    STREET_KINDS,
    STREETS,
    CohortSpec,
    _band,
    _pick,
    child_share,
    is_child,
    name_pool,
    parameters,
    remote_parameters,
    stream,
    weighted,
)


def draw_name(rng: random.Random, sex: str) -> tuple[str, str]:
    """(family, given), each drawn on its own from the bundled lists (see `name_pool`)."""
    female, male, surnames = name_pool()
    given = rng.choice(female if sex == "female" else male)
    return rng.choice(surnames), given


def _in_band(ages: list[int], age: int) -> int:
    """The index of the last of `ages` (ascending lower bounds) that `age` has reached."""
    return max(0, sum(age >= low for low in ages) - 1)


def _status(
    rng: random.Random,
    sex: str,
    age: int,
    state: str,
    community: dict[str, Any] | None,
    drawn: float | None = None,
) -> tuple[str, str | None]:
    """(Indigenous status code, concession card) for a patient ([population] in cohort.toml).
    Three draws are always taken. A patient of a remote practice has the share and the origin
    of its `community` (`cohort/remote.py`) in place of the state's share and the national
    origin; `community` is None for an ordinary cohort. `drawn` takes the place of the second
    draw for an adult of a remote practice (`remote.status_draw`)."""
    cfg = parameters()["population"]
    known, indigenous, card = rng.random(), rng.random(), rng.random()
    indigenous = indigenous if drawn is None else drawn
    status = cfg["indigenous_status"]
    share, origin = status[state][_band(age)], status["origin"]
    if community is not None:
        share, origin = remote.indigenous_share(community), community["origin"]
    if known < status["not_stated"]:
        code = "9"
    elif indigenous < share:
        code = _pick(indigenous / share, origin)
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
    home, kinds = remote.locality(spec), PRACTICE_KINDS
    if home is not None:
        # A remote community has one clinic.
        if spec.practices not in (None, 1):
            raise ValueError("a remote practice is one practice: leave `practices` unset")
        count, kinds = 1, tuple(remote_parameters()["practice"]["kinds"])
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
            home,
            kinds,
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
    # A remote practice's patients have the ages and sexes of remote residents.
    remote_ages = remote_parameters()["ages"] if spec.remote is not None else None
    population = remote_ages or parameters()["population"]
    own = remote.rates(spec, index - 1 if forced else index)
    for _ in range(200):
        band = weighted(rng, population["age_weights"])
        low, high = (int(x) for x in band.split("-"))
        age = rng.randint(low, high)
        sex = "female" if rng.random() < population["female_share"][band] else "male"
        if forced is not None:
            age, sex = forced
        has, stage = draw_conditions(rng, age, sex, own)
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
    drawn = remote.status_draw(spec, index) if spec.remote is not None else None
    status, card = _status(rng, sex, age, home.state, remote.community(spec), drawn)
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
        person = replace(person, true_birth_date=birth)
    elif draws[3] < (cfg["birth_year_only"] + cfg["birth_default_day"]) * noise:
        days = cfg["default_days"]
        month, day = (int(x) for x in days[int(draws[4] * len(days))].split("-"))
        person = replace(person, birth_date=date(birth.year, month, day), birth_precision="default")
        person = replace(person, true_birth_date=birth)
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
        indigenous_status=other.indigenous_status,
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
    twin = replace(
        shared,
        birth_date=other.birth_date,
        birth_precision=other.birth_precision,
        true_birth_date=other.true_birth_date,
    )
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
        # The one name of a person with only one is not shared by a next of kin drawn here.
        # Their child in the cohort does take it as a family name (children.py).
        if u[8] < cfg["same_family_name"][relationship] and person.given:
            family = person.family
        kin = NextOfKin(family, given, relationship)
    return replace(person, gender=gender, preferred_name=preferred, next_of_kin=kin)
