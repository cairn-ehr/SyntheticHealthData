"""A remote practice: the clinic of a remote Aboriginal and Torres Strait Islander community.

An ordinary cohort is one or more practices placed by population, at national rates. With
`CohortSpec.remote` (the command line's `--remote`) the cohort is the one clinic of a community
of `data/remote.toml`, and its people are that community's:

- the practice is in the community, and every patient lives there (`locality`);
- a patient is Aboriginal or Torres Strait Islander with the community's share, and of the
  origin its residents are (`indigenous_share`, and `origin` in the data);
- the patients have the ages of remote residents: a third are children ([ages], read by
  `spec.child_share` and `people._draw_self`). As in any cohort, the adults come out older
  than the weights, since most are redrawn until they have a chronic condition;
- an adult who is Aboriginal or Torres Strait Islander has the rates of remote communities for
  type 2 diabetes, high blood pressure, kidney disease and back pain (`rates`).

Everything else is still what an ordinary cohort has: the other conditions, the notes, the
hospital. The design says what follows
(docs/superpowers/specs/2026-12-19-remote-practice-design.md).
"""

from __future__ import annotations

from functools import cache
from typing import Any

from synthetichealthdata.cohort.practice import Locality
from synthetichealthdata.cohort.spec import CohortSpec, remote_parameters, stream


def places() -> tuple[str, ...]:
    """The names of the communities a remote practice can be in."""
    return tuple(remote_parameters()["community"])


def drawn(seed: int) -> str:
    """The community a seed draws when none is named: in proportion to its people."""
    communities = remote_parameters()["community"]
    names = sorted(communities)
    weights = [communities[n]["people"] for n in names]
    return str(stream(seed, "remote").choices(names, weights=weights)[0])


def community(spec: CohortSpec) -> dict[str, Any] | None:
    """The community of a remote cohort ([community] in remote.toml), None for an ordinary one.

    Raises ValueError for a name the data does not hold, and lists those it does.
    """
    if spec.remote is None:
        return None
    communities: dict[str, dict[str, Any]] = remote_parameters()["community"]
    if spec.remote not in communities:
        known = ", ".join(sorted(communities))
        raise ValueError(f"no remote community {spec.remote!r}; one of: {known}")
    return communities[spec.remote]


def locality(spec: CohortSpec) -> Locality | None:
    """Where a remote cohort's practice is and its patients live, None for an ordinary one."""
    c = community(spec)
    if c is None or spec.remote is None:
        return None
    return Locality(spec.remote, c["state"], c["postcode"], int(c["people"]), c["remoteness"])


def indigenous_share(c: dict[str, Any]) -> float:
    """The share of a community's residents who are Aboriginal or Torres Strait Islander, of
    those who stated a status at the Census. The cohort draws "not stated" apart."""
    return float(c["indigenous"] / (c["indigenous"] + c["non_indigenous"]))


def status_draw(spec: CohortSpec, index: int) -> float:
    """The number between 0 and 1 that makes a patient of a remote practice Aboriginal or
    Torres Strait Islander when it is below `indigenous_share`. From a stream of its own,
    because the conditions are drawn before the rest of the person and depend on it."""
    return stream(spec.seed, "remote status", index).random()


@cache
def community_rates(place: str) -> dict[str, Any]:
    """[rates] of remote.toml for one community, with each factor of `times_national` already
    the one of its remoteness."""
    kind = remote_parameters()["community"][place]["remoteness"]
    table: dict[str, Any] = remote_parameters()["rates"]
    times = {concept: row[kind] for concept, row in table["times_national"].items()}
    return table | {"times_national": times}


def rates(spec: CohortSpec, index: int) -> dict[str, Any] | None:
    """The rates of disease of an adult of a remote practice who is Aboriginal or Torres Strait
    Islander, whether or not the status was stated. None for everyone else: the national rates.
    `index` is the patient's, or for a relative that of the patient they are drawn with, whose
    status they have."""
    c = community(spec)
    if c is None or spec.remote is None or status_draw(spec, index) >= indigenous_share(c):
        return None
    return community_rates(spec.remote)
