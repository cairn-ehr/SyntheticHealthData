"""Other registrations of a patient: the same person as a laboratory, an imaging practice, a
specialist clinic or a hospital holds them, and as a second chart at the practice, with the
differences real records have.

The practice's own record is clean and is the truth. Each registration here says what
differs from it (`differences`), so a matcher or a resolver can be scored. Every rate is in
[identity] of cohort.toml and is multiplied by the cohort's identity noise.

Which registration a holder sends its messages under is in `sending.py`.
"""

from __future__ import annotations

import random
import string
from dataclasses import replace
from datetime import date, timedelta
from typing import Any

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.model import (
    Person,
    Registration,
)

VOWELS = "aeiou"

KINDS = ("laboratory", "duplicate", "unidentified", "imaging", "clinic", "hospital")
"""Every kind of registration, in the order they were added to the format."""

IMAGING = "Synthetic Imaging {state}"
HEART_CLINIC = "Synthetic Heart Clinic {state}"
RENAL_CLINIC = "Synthetic Renal Clinic {state}"
DIABETES_CENTRE = "Synthetic Diabetes Centre {state}"
"""The imaging practice and the specialist clinics of a state, as their reports and letters
name them. The heart clinic reports echocardiograms as well as writing letters, and has one
registration of a patient for both."""
HOSPITAL = "Synthetic General Hospital {state}"
"""The hospital of a state, as a discharge summary names it."""

SWAPPED = "name order: family and given names in each other's place"
"""The difference of a registration that holds the two names the wrong way round."""


def senders(state: str) -> tuple[tuple[str, str], ...]:
    """(kind, holder) of every organisation that may send a document about a patient who
    lives in `state`, apart from their laboratory: in the order their registrations are kept."""
    return (
        ("imaging", IMAGING.format(state=state)),
        ("clinic", HEART_CLINIC.format(state=state)),
        ("clinic", RENAL_CLINIC.format(state=state)),
        ("clinic", DIABETES_CENTRE.format(state=state)),
        ("hospital", HOSPITAL.format(state=state)),
    )


def _pick(u: float, options: dict[str, float]) -> str:
    keys = sorted(options)
    target = u * sum(options[k] for k in keys)
    for k in keys:
        target -= options[k]
        if target < 0:
            return k
    return keys[-1]


def mistype(rng: random.Random, word: str, kinds: dict[str, float]) -> str:
    """`word` with a typing error: a letter substituted, deleted, inserted or swapped with
    its neighbour, or two of those. A word of one letter is returned as it is."""
    kind = _pick(rng.random(), kinds)
    if kind == "double":
        single = {k: w for k, w in kinds.items() if k != "double"}
        twice = mistype(rng, mistype(rng, word, single), single)
        # Two errors can undo each other in a short word: then one is made.
        return twice if twice != word else mistype(rng, word, single)
    if len(word) < 2:
        return word
    i = rng.randrange(1, len(word))  # the first letter is rarely the one mistyped
    letter = rng.choice(VOWELS if word[i].lower() in VOWELS else string.ascii_lowercase)
    if kind == "delete" and len(word) > 2:
        out = word[:i] + word[i + 1 :]
    elif kind == "insert":
        out = word[:i] + letter + word[i:]
    elif kind == "transpose" and i + 1 < len(word):
        out = word[:i] + word[i + 1] + word[i] + word[i + 2 :]
    else:
        out = word[:i] + letter + word[i + 1 :]
    return out if out != word else word[:i] + ("e" if word[i] != "e" else "a") + word[i + 1 :]


def misdate(rng: random.Random, born: date) -> date:
    """A date of birth entered wrongly: day and month swapped where that is a date, else one
    of day, month and year out by one."""
    if born.day <= 12 and born.day != born.month and rng.random() < 0.4:
        return born.replace(month=born.day, day=born.month)
    part = rng.choice(("day", "month", "year"))
    step = rng.choice((-1, 1))
    if part == "day":
        return born.replace(
            day=min(28, max(1, born.day + step)) if born.day + step != born.day else 1
        )
    if part == "month":
        return born.replace(month=(born.month - 1 + step) % 12 + 1, day=min(born.day, 28))
    return born.replace(year=born.year + step, day=min(born.day, 28))


def misnumber(rng: random.Random, number: str) -> str:
    """A number with two neighbouring digits swapped, or one digit changed."""
    i = rng.randrange(len(number) - 1)
    if number[i] != number[i + 1] and rng.random() < 0.5:
        return number[:i] + number[i + 1] + number[i] + number[i + 2 :]
    return number[:i] + str((int(number[i]) + rng.randint(1, 9)) % 10) + number[i + 1 :]


def _base(person: Person, kind: str, holder: str, number: str) -> Registration:
    return Registration(
        kind=kind,
        holder=holder,
        id=number,
        family=person.family,
        given=person.given,
        middle=person.middle,
        sex=person.sex,
        birth=person.birth_text,
        ihi=person.ihi,
        medicare=person.medicare,
        street=person.street,
        suburb=person.suburb,
        state=person.state,
        postcode=person.postcode,
    )


def _differ(
    rng: random.Random,
    reg: Registration,
    person: Person,
    field: str,
    cfg: dict[str, Any],
    surnames: tuple[str, ...],
) -> Registration:
    """`reg` with one field differing from the person's record, and the difference named."""
    typing = cfg["typing_errors"]
    add = (*reg.differences,)
    if field == "identifier":
        if reg.medicare and rng.random() < 0.5:
            mistyped = misnumber(rng, reg.medicare)
            return replace(reg, medicare=mistyped, differences=(*add, "Medicare number: mistyped"))
        if reg.medicare and rng.random() < 0.5:
            # An earlier card: the issue number is one lower (it runs from 1 to 9 and wraps).
            issue = (int(reg.medicare[9]) - 2) % 9 + 1
            old = reg.medicare[:9] + str(issue) + reg.medicare[10:]
            return replace(reg, medicare=old, differences=(*add, "Medicare number: expired card"))
        if reg.medicare or reg.ihi:
            return replace(
                reg, medicare=None, ihi=None, differences=(*add, "identifiers: none recorded")
            )
        field = "middle"  # no identifier to get wrong: the middle name differs instead
    if not person.given and field in ("given", "middle"):
        # A person with one name has no given or middle name to get wrong: the one name,
        # which is held as the family name, differs instead.
        field = "family"
    if field == "given":
        short = cfg["nicknames"].get(person.given)
        if short and rng.random() < cfg["laboratory"]["nickname_share"] * 4:
            return replace(reg, given=short, differences=(*add, "given: short form"))
        return replace(
            reg, given=mistype(rng, person.given, typing), differences=(*add, "given: misspelt")
        )
    if field == "family":
        if any(d in ("family: misspelt", "family: former name") for d in reg.differences):
            return reg  # it differs already: only a person with one name comes here twice
        former = cfg["former_name"].get(person.sex, 0.0)
        # A holder that writes family names in capitals writes this one so too.
        style = str.upper if "family: in capitals" in reg.differences else str
        if rng.random() < former:
            other = style(rng.choice(surnames))
            return replace(reg, family=other, differences=(*add, "family: former name"))
        misspelt = style(mistype(rng, person.family, typing))
        return replace(reg, family=misspelt, differences=(*add, "family: misspelt"))
    if field == "middle":
        if reg.middle:
            return replace(reg, middle=None, differences=(*add, "middle: missing"))
        # A middle name the holder had left out is no longer missing: something stands there.
        said = tuple(d for d in add if d != "middle: missing")
        return replace(reg, middle=reg.given[:1], differences=(*said, "middle: an initial added"))
    if field == "birth_date":
        wrong = misdate(rng, person.birth_date)
        return replace(reg, birth=wrong.isoformat(), differences=(*add, "birth date: mistyped"))
    if field == "sex":
        other = "male" if person.sex == "female" else "female"
        return replace(reg, sex=other, differences=(*add, "sex: wrong"))
    raise ValueError(field)


def unidentified(
    rng: random.Random,
    person: Person,
    admitted: date,
    discharged: date,
    noise: float,
    cfg: dict[str, Any],
) -> Registration | None:
    """How the hospital registered a patient who arrived unidentified, or None for the
    admissions that begin with a known patient, and always with `noise` 0. Four draws are
    taken.

    The placeholder holds nothing true but the apparent sex and a guessed year of birth, and
    says so in `differences`. It is replaced on the day the patient is identified.
    """
    rule = cfg["unidentified"]
    happens, number = rng.random(), ids.luhn_number(rng, 8)
    out_by, after = rng.randint(-rule["year_out_by"], rule["year_out_by"]), rng.random()
    if noise <= 0 or happens >= min(1.0, rule["share_of_admissions"] * noise):
        return None
    days = min(int(after * (rule["identified_within_days"] + 1)), (discharged - admitted).days)
    year = str(person.birth_date.year + out_by)
    # Each entry is true of this patient: nothing is said to be missing that they never had.
    differences = [
        "family: not known",
        "given: not known",
        *(["middle: missing"] if person.middle else []),
        *(
            ["birth date: year estimated" + ("" if out_by == 0 else f", out by {abs(out_by)}")]
            if year != person.birth_text
            else []
        ),
        *(["IHI: not held"] if person.ihi else []),
        *(["Medicare number: not held"] if person.medicare else []),
        "address: not known",
    ]
    return Registration(
        kind="unidentified",
        holder=HOSPITAL.format(state=person.state),
        id=number,
        family=rule["family"],
        given=rule["given"][person.sex],
        middle=None,
        sex=person.sex,
        birth=year,
        ihi=None,
        medicare=None,
        street="",
        suburb="",
        state="",
        postcode="",
        valid_from=admitted,
        valid_to=admitted + timedelta(days=days),
        differences=tuple(differences),
    )


def capitals(holder: str, cfg: dict[str, Any]) -> bool:
    """Whether `holder` writes family names in capitals. How a holder writes a name is a
    property of the holder, not the patient, so it is drawn from the holder's name alone."""
    house = random.Random(f"house style:{holder}")
    return house.random() < float(cfg["laboratory"]["uppercase_family"])


def _written(family: str, holder: str, cfg: dict[str, Any]) -> str:
    """A family name as `holder` writes it."""
    return family.upper() if capitals(holder, cfg) else family


def elsewhere(
    rng: random.Random,
    person: Person,
    kind: str,
    holder: str,
    number: str,
    age_band: int,
    noise: float,
    cfg: dict[str, Any],
    surnames: tuple[str, ...],
    old_home: tuple[str, str, str, str],
) -> Registration:
    """How another holder registered the person, under its own `number`: what it holds of
    their identifiers and middle name, and where its record differs from the practice's.

    Written for a laboratory and used for every holder of SENDER_KINDS: the rates are those
    of [identity.laboratory], as no figures for an imaging practice, a clinic or a hospital
    were looked for. `old_home` is (street, suburb, state, postcode) of where the patient
    lived before, used where the holder still has it.
    """
    lab = cfg["laboratory"]

    def chance(rate: float) -> bool:
        return rng.random() < min(1.0, rate * noise)

    reg = _base(person, kind, holder, number)
    differences: list[str] = []
    if capitals(holder, cfg):
        reg = replace(reg, family=reg.family.upper())
        differences.append("family: in capitals")
    if reg.middle and rng.random() >= lab["middle_name"]:
        reg = replace(reg, middle=None)
        differences.append("middle: missing")
    if reg.ihi and rng.random() >= lab["ihi"]:
        reg = replace(reg, ihi=None)
        differences.append("IHI: not held")
    if reg.medicare and rng.random() >= lab["medicare"]:
        reg = replace(reg, medicare=None)
        differences.append("Medicare number: not held")
    elif reg.medicare and rng.random() < lab["medicare_without_irn"]:
        reg = replace(reg, medicare=reg.medicare[:10])
        differences.append("Medicare number: without the reference number")
    reg = replace(reg, differences=tuple(differences))
    uppercase = reg.family.isupper()
    for field, rate in (
        ("given", lab["given_differs"]),
        ("family", lab["family_differs"]),
        ("birth_date", lab["birth_date_differs"]),
        ("sex", lab["sex_differs"]),
    ):
        if chance(rate):
            reg = _differ(rng, reg, person, field, cfg, surnames)
            if uppercase:
                # Whatever the family name now is, this holder writes it in capitals.
                reg = replace(reg, family=reg.family.upper())
    if chance(lab["old_address"][age_band]):
        street, suburb, state, postcode = old_home
        reg = replace(
            reg,
            street=street,
            suburb=suburb,
            state=state,
            postcode=postcode,
            differences=(*reg.differences, "address: a former one"),
        )
    return reg


def _plain_family(reg: Registration, person: Person) -> str:
    """The family name a registration holds, as it is written outside the family name field:
    a holder that writes family names in capitals does so in that field only. Where the name
    it holds is not the person's own, it is known in capitals only, and is given the
    capitals a name usually has."""
    if "family: in capitals" not in reg.differences:
        return reg.family
    return person.family if reg.family == person.family.upper() else reg.family.title()


def misname(
    rng: random.Random, reg: Registration, person: Person, noise: float, cfg: dict[str, Any]
) -> Registration:
    """`reg` with the person's names in the wrong fields, as some registrations hold them.
    Two draws are taken whatever is done.

    Family and given name are held in each other's place at the rate of `names_swapped`. A
    person with only one name has no order to get wrong: their name is held as the convention
    says (as the family name, the given name blank) or, at the rate of [identity.single_name],
    in both fields, or as the given name beside a placeholder. A hospital's placeholder for an
    unidentified patient holds no name and is left as it is.
    """
    happens, way = rng.random(), rng.random()
    if reg.kind == "unidentified":
        return reg
    plain = _plain_family(reg, person)
    if not person.given:
        rule = cfg["single_name"]
        if happens >= min(1.0, rule["held_differently"] * noise):
            return reg
        if _pick(way, rule["ways"]) == "repeated":
            said = (*reg.differences, "given: the only name repeated")
            return replace(reg, given=plain, differences=said)
        # The name has left the family name field, and what differed about it goes with
        # it: a misspelling is now in the given name, and nothing is in capitals.
        moved = tuple(
            "given: " + d.removeprefix("family: ") if d.startswith("family: ") else d
            for d in reg.differences
            if d != "family: in capitals"
        )
        said = (*moved, "family: a placeholder", "given: the only name")
        return replace(reg, family=rule["family_placeholder"], given=plain, differences=said)
    # Two names that are the same word would look no different swapped.
    same = person.family.casefold() == person.given.casefold()
    if same or happens >= min(1.0, cfg["names_swapped"] * noise):
        return reg
    style = str.upper if "family: in capitals" in reg.differences else str
    return replace(
        reg, family=style(reg.given), given=plain, differences=(*reg.differences, SWAPPED)
    )


def registrations(
    rng: random.Random,
    person: Person,
    age_band: int,
    practice: str,
    laboratory: str,
    lab_number: str,
    duplicate_number: str,
    noise: float,
    cfg: dict[str, Any],
    surnames: tuple[str, ...],
    old_home: tuple[str, str, str, str],
    history_start: date,
    end: date,
) -> tuple[Registration, ...]:
    """The patient's registrations with their laboratory and their practice: none if `noise`
    is 0. Otherwise the laboratory's, then for some a second one at the laboratory that its
    later messages carry, and for some a second chart at the practice. Those of the other
    holders that send documents are drawn apart, by `elsewhere`, each from a stream of its own.

    `old_home` is (street, suburb, state, postcode) of where the patient lived before, used
    where the laboratory still has it.
    """
    if noise <= 0:
        return ()

    def chance(rate: float) -> bool:
        return rng.random() < min(1.0, rate * noise)

    first = elsewhere(
        rng, person, "laboratory", laboratory, lab_number, age_band, noise, cfg, surnames, old_home
    )
    uppercase = _written(person.family, laboratory, cfg).isupper()
    found = [replace(first, valid_from=history_start)]

    fields = cfg["duplicates"]["fields"]

    def duplicate(of: Registration, kind: str, holder: str, number: str) -> Registration:
        house_style = tuple(d for d in of.differences if d == "family: in capitals")
        second = replace(of, kind=kind, holder=holder, id=number, differences=house_style)
        changed = [f for f in sorted(fields) if rng.random() < fields[f]]
        for field in changed or [_pick(rng.random(), fields)]:
            second = _differ(rng, second, person, field, cfg, surnames)
        return second

    if chance(cfg["duplicates"]["laboratory"]):
        span = max(60, (end - history_start).days - 60)
        begins = history_start + timedelta(days=rng.randint(30, span))
        second = duplicate(
            replace(
                _base(person, "laboratory", laboratory, lab_number),
                family=person.family.upper() if uppercase else person.family,
                differences=("family: in capitals",) if uppercase else (),
            ),
            "laboratory",
            laboratory,
            ids.luhn_number(rng, 8),
        )
        found.append(replace(second, valid_from=begins))
    if chance(cfg["duplicates"]["practice"]):
        found.append(
            duplicate(
                _base(person, "duplicate", practice, ""), "duplicate", practice, duplicate_number
            )
        )
    return tuple(found)
