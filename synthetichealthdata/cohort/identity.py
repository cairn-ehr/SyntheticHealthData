"""Other registrations of a patient: the same person as a laboratory holds them, and as a
second chart at the practice, with the differences real records have.

The practice's own record is clean and is the truth. Each registration here says what
differs from it (`differences`), so a matcher or a resolver can be scored. Every rate is in
[identity] of cohort.toml and is multiplied by the cohort's identity noise.
"""

from __future__ import annotations

import random
import string
from dataclasses import replace
from datetime import date, timedelta
from typing import Any

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.model import Person, Registration

VOWELS = "aeiou"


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
    if field == "given":
        short = cfg["nicknames"].get(person.given)
        if short and rng.random() < cfg["laboratory"]["nickname_share"] * 4:
            return replace(reg, given=short, differences=(*add, "given: short form"))
        return replace(
            reg, given=mistype(rng, person.given, typing), differences=(*add, "given: misspelt")
        )
    if field == "family":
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
        return replace(reg, middle=reg.given[:1], differences=(*add, "middle: an initial added"))
    if field == "birth_date":
        wrong = misdate(rng, person.birth_date)
        return replace(reg, birth=wrong.isoformat(), differences=(*add, "birth date: mistyped"))
    if field == "sex":
        other = "male" if person.sex == "female" else "female"
        return replace(reg, sex=other, differences=(*add, "sex: wrong"))
    raise ValueError(field)


HOSPITAL = "Synthetic General Hospital {state}"
"""The hospital of a state, as a discharge summary names it."""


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
    """The patient's other registrations: none if `noise` is 0. Otherwise the laboratory's,
    then for some a second one at the laboratory that its later messages carry, and for some
    a second chart at the practice.

    `old_home` is (street, suburb, state, postcode) of where the patient lived before, used
    where the laboratory still has it.
    """
    if noise <= 0:
        return ()
    lab = cfg["laboratory"]

    def chance(rate: float) -> bool:
        return rng.random() < min(1.0, rate * noise)

    reg = _base(person, "laboratory", laboratory, lab_number)
    differences: list[str] = []
    # How this laboratory writes a name is a property of the laboratory, not the patient.
    house = random.Random(f"house style:{laboratory}")
    if house.random() < lab["uppercase_family"]:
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
            if field == "family" and uppercase:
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
    found = [replace(reg, valid_from=history_start)]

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
