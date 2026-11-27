"""Output profiles: what a generated corpus may contain, given the sources it drew on.

A generator lists the sources each record used. Before writing a corpus it asks
check_profile; the public profile fails closed on anything it cannot vouch for, in the
same spirit as ReportTriage's GuardedLLM.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from enum import StrEnum

from synthetichealthdata.refdata.grants import Grant
from synthetichealthdata.refdata.spec import RefdataError, Restrictions


class Profile(StrEnum):
    PUBLIC = "public"
    """For release to anyone: only sources whose terms allow onward redistribution."""
    LOCAL = "local"
    """For the user's own machine: anything the user has accepted."""


class ProfileViolation(RefdataError):
    exit_code = 6


def violations(
    used: Iterable[str],
    profile: Profile,
    known: Mapping[str, Restrictions],
) -> list[str]:
    """Why a corpus that used these sources may not be written under profile ([] if it may)."""
    problems: list[str] = []
    for source_id in sorted(set(used)):
        r = known.get(source_id)
        if r is None:
            problems.append(f"{source_id}: unknown source, so its terms cannot be checked")
            continue
        if profile is Profile.LOCAL:
            continue
        if not r.redistributable:
            problems.append(f"{source_id}: its terms do not allow redistribution")
        if not r.commercial_use:
            problems.append(f"{source_id}: non-commercial terms conflict with an open release")
        if r.share_alike:
            problems.append(f"{source_id}: share-alike terms would bind the whole corpus")
    return problems


def require(used: Iterable[str], profile: Profile, known: Mapping[str, Restrictions]) -> None:
    if problems := violations(used, profile, known):
        raise ProfileViolation(
            f"cannot write a {profile.value} corpus:\n  " + "\n  ".join(problems)
        )


def cloud_llm_refusals(used: Iterable[str], known: Mapping[str, Restrictions]) -> list[str]:
    """Sources whose content must not be sent to a cloud language model."""
    return sorted(s for s in set(used) if (r := known.get(s)) is None or not r.cloud_llm_allowed)


def cautions(used: Iterable[str], grants: Mapping[str, Grant]) -> list[str]:
    """Lines a corpus manifest must carry: permissions it relies on that are not yet written."""
    return [c for s in sorted(set(used)) if (g := grants.get(s)) and (c := g.caution())]
