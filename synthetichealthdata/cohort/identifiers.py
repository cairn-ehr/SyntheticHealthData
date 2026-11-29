"""Syntactically valid Australian identifiers for synthetic people and clinicians.

The algorithms are those of the HL7 AU Base profiles (CC0), checked against their published
examples. No range is reserved for synthetic data, so a valid number can belong to a real
person: these numbers must only ever appear beside a SYNTHETIC marker.
"""

from __future__ import annotations

import hashlib
import random
import uuid

IHI_PREFIX = "800360"
HPII_PREFIX = "800361"
HPIO_PREFIX = "800362"
MEDICARE_WEIGHTS = (1, 3, 7, 9, 1, 3, 7, 9)
PROVIDER_WEIGHTS = (3, 5, 8, 4, 2, 1)
PROVIDER_LOCATIONS = "0123456789ABCDEFGHJKLMNPQRTUVWXY"
PROVIDER_CHECK = "YXWTLKJHFBA"


def luhn_valid(number: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(number)):
        d = int(ch)
        if i % 2:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


def _luhn_complete(stem: str) -> str:
    for check in "0123456789":
        if luhn_valid(stem + check):
            return stem + check
    raise AssertionError("unreachable")


def luhn_number(rng: random.Random, digits: int) -> str:
    """A number of this many digits whose last is a Luhn check digit: a holder's own number
    for a patient."""
    return _luhn_complete("".join(rng.choice("0123456789") for _ in range(digits - 1)))


def ihi(rng: random.Random) -> str:
    """A 16-digit Individual Healthcare Identifier."""
    return _luhn_complete(IHI_PREFIX + "".join(rng.choice("0123456789") for _ in range(9)))


def hpii(rng: random.Random) -> str:
    """A 16-digit HPI-I for a clinician."""
    return _luhn_complete(HPII_PREFIX + "".join(rng.choice("0123456789") for _ in range(9)))


def hpio_for(name: str) -> str:
    """The 16-digit HPI-O of an organisation, always the same for the same name.

    An organisation (a practice, a laboratory, a hospital) is known in the cohort by its
    name alone, so its identifier is derived from the name: every message and table that
    names it carries the same number, with nothing to keep in step.
    """
    number = int.from_bytes(hashlib.sha256(name.encode("utf-8")).digest()[:8], "big") % 10**9
    return _luhn_complete(f"{HPIO_PREFIX}{number:09d}")


def medicare_check(first_eight: str) -> str:
    return str(sum(int(d) * w for d, w in zip(first_eight, MEDICARE_WEIGHTS, strict=True)) % 10)


def medicare_valid(number: str) -> bool:
    """An 10 or 11 digit Medicare number: card, check digit, issue number [, IRN]."""
    digits = number.replace(" ", "")
    return (
        len(digits) in (10, 11)
        and digits.isdigit()
        and digits[0] in "23456"
        and digits[8] == medicare_check(digits[:8])
    )


def medicare_card(rng: random.Random) -> str:
    """Ten digits: eight-digit card number, check digit, issue number."""
    stem = rng.choice("23456") + "".join(rng.choice("0123456789") for _ in range(7))
    return stem + medicare_check(stem) + str(rng.randint(1, 5))


def provider_check(stem: str, location: str) -> str:
    total = sum(int(d) * w for d, w in zip(stem, PROVIDER_WEIGHTS, strict=True))
    total += PROVIDER_LOCATIONS.index(location) * 6
    return PROVIDER_CHECK[total % 11]


def provider_valid(number: str) -> bool:
    if len(number) != 8 or not number[:6].isdigit() or number[6] not in PROVIDER_LOCATIONS:
        return False
    return number[7] == provider_check(number[:6], number[6])


def provider_number(rng: random.Random) -> str:
    """A Medicare provider number: six-digit stem, practice location, check letter."""
    stem = "".join(rng.choice("0123456789") for _ in range(6))
    location = rng.choice(PROVIDER_LOCATIONS[:10])
    return stem + location + provider_check(stem, location)


_DRUGREF_MOIETIES = uuid.uuid5(uuid.uuid5(uuid.NAMESPACE_DNS, "drugref.org"), "moiety")


def drugref_moiety(unii: str) -> str:
    """The drugref moiety id of a substance, from its FDA UNII.

    drugref mints a moiety's id as a UUIDv5 of "UNII:<unii>" in a namespace derived from its
    own domain name (drugref's src/drugref/ids.py, mint_moiety_uuid), so that every drugref
    instance gives the same substance the same id. This repeats that derivation; nothing is
    looked up.
    """
    return str(uuid.uuid5(_DRUGREF_MOIETIES, f"UNII:{unii.strip().upper()}"))
