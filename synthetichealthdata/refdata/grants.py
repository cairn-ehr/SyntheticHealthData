"""Permissions the project holds beyond a source's published licence (permissions.toml)."""

from __future__ import annotations

import dataclasses
import tomllib
from dataclasses import dataclass
from enum import StrEnum
from importlib.resources import files

from synthetichealthdata.refdata.spec import Restrictions

RELAXABLE = frozenset(
    {"redistributable", "commercial_use", "verbatim_text_allowed", "cloud_llm_allowed"}
)
"""The flags a grant may turn on. share_alike and attribution come from the licence alone."""


class GrantStatus(StrEnum):
    ASSUMED = "assumed"
    """Requested in writing, not yet received: usable, and every use says so."""
    WRITTEN = "written"
    """Received in writing."""


@dataclass(frozen=True)
class Grant:
    source: str
    grantor: str
    grantee: str
    status: GrantStatus
    allows: tuple[str, ...]
    recorded: str
    basis: str
    reference: str = ""

    def apply(self, restrictions: Restrictions) -> Restrictions:
        relaxed = dataclasses.asdict(restrictions)
        relaxed.update(dict.fromkeys(self.allows, True))
        return Restrictions(**relaxed)

    def caution(self) -> str | None:
        """A line for a corpus manifest when the grant is not yet in writing."""
        if self.status is GrantStatus.WRITTEN:
            return None
        return (
            f"{self.source}: relies on permission from {self.grantor} that is assumed "
            f"(recorded {self.recorded}) pending written confirmation"
        )


def parse_grants(text: str) -> dict[str, Grant]:
    grants: dict[str, Grant] = {}
    for raw in tomllib.loads(text).get("grant", []):
        allows = tuple(raw["allows"])
        if unknown := set(allows) - RELAXABLE:
            raise ValueError(f"grant for {raw['source']} allows unknown flags {sorted(unknown)}")
        status = GrantStatus(raw["status"])
        if status is GrantStatus.WRITTEN and not raw.get("reference"):
            raise ValueError(f"written grant for {raw['source']} needs a reference")
        if raw["source"] in grants:
            raise ValueError(f"more than one grant for {raw['source']}")
        grants[raw["source"]] = Grant(
            source=raw["source"],
            grantor=raw["grantor"],
            grantee=raw["grantee"],
            status=status,
            allows=allows,
            recorded=raw["recorded"],
            basis=" ".join(raw["basis"].split()),
            reference=raw.get("reference", ""),
        )
    return grants


def load_grants() -> dict[str, Grant]:
    text = files("synthetichealthdata.refdata").joinpath("permissions.toml").read_text("utf-8")
    return parse_grants(text)
