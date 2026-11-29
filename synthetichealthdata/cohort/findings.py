"""Findings planted in imaging reports: actionable ones, some buried, and decoys.

The catalogue is synthetichealthdata/data/imaging_findings.toml, for clinical review. A
renderer builds its report from named base lines (slots) and hands them here; `plant` draws
at most one actionable finding and one decoy, places them, and returns the finished
findings and conclusion with a record of each planted finding for the facts sidecar.

Nothing here assigns a priority band. The facts say what was planted, whether it needs
follow-up, and where in the report it was placed; the band stays a clinical judgement.
"""

from __future__ import annotations

import random
import string
import tomllib
from dataclasses import dataclass
from functools import cache
from importlib.resources import files
from typing import Any

PLACEHOLDERS = frozenset({"side", "pole"})
FIELDS = frozenset(
    {
        "key",
        "finding",
        "term",
        "weight",
        "text",
        "conclusion",
        "params",
        "replaces",
        "after",
        "requires",
        "conflicts",
        "buried",
    }
)


@dataclass(frozen=True)
class Entry:
    key: str
    finding: str
    term: str
    weight: float
    text: str
    conclusion: str | None
    params: dict[str, tuple[float, float, int]]
    replaces: str | None
    after: str | None
    requires: frozenset[str]
    conflicts: frozenset[str]
    actionable: bool
    can_bury: bool = True
    """False for an actionable finding that is always in the conclusion, because the report
    would have none without it (`buried = false` in the catalogue)."""

    def placeholders(self) -> set[str]:
        names = set()
        for template in (self.text, self.conclusion or ""):
            names |= {f for _, f, _, _ in string.Formatter().parse(template) if f}
        return names


@dataclass(frozen=True)
class Study:
    actionable_share: float
    decoy_share: float
    actionable: tuple[Entry, ...]
    decoys: tuple[Entry, ...]


@dataclass(frozen=True)
class Catalogue:
    buried_share: float
    decoy_in_conclusion_share: float
    studies: dict[str, Study]


def _entry(raw: dict[str, Any], actionable: bool, where: str) -> Entry:
    unknown = set(raw) - FIELDS
    if unknown:
        raise ValueError(f"{where}: unknown fields {sorted(unknown)}")
    params = {k: (float(v[0]), float(v[1]), int(v[2])) for k, v in raw.get("params", {}).items()}
    entry = Entry(
        key=raw["key"],
        finding=raw["finding"],
        term=raw["term"],
        weight=float(raw["weight"]),
        text=raw["text"],
        conclusion=raw.get("conclusion"),
        params=params,
        replaces=raw.get("replaces"),
        after=raw.get("after"),
        requires=frozenset(raw.get("requires", ())),
        conflicts=frozenset(raw.get("conflicts", ())),
        actionable=actionable,
        can_bury=bool(raw.get("buried", True)),
    )
    if unknown := entry.placeholders() - PLACEHOLDERS - set(params):
        raise ValueError(f"{where}: unknown placeholders {sorted(unknown)}")
    if entry.term.lower() not in entry.text.lower():
        raise ValueError(f"{where}: term {entry.term!r} is not in its text")
    if actionable and not entry.conclusion:
        raise ValueError(f"{where}: an actionable finding needs a conclusion line")
    return entry


def parse(raw: dict[str, Any]) -> Catalogue:
    studies = {}
    for name, study in raw.items():
        if name == "shares":
            continue
        studies[name] = Study(
            actionable_share=float(study["actionable"]),
            decoy_share=float(study["decoy"]),
            actionable=tuple(
                _entry(e, True, f"{name}.actionable_findings[{i}]")
                for i, e in enumerate(study.get("actionable_findings", ()))
            ),
            decoys=tuple(
                _entry(e, False, f"{name}.decoys[{i}]")
                for i, e in enumerate(study.get("decoys", ()))
            ),
        )
    keys = [e.key for s in studies.values() for e in (*s.actionable, *s.decoys)]
    if len(keys) != len(set(keys)):
        raise ValueError("imaging findings: keys must be unique")
    return Catalogue(
        buried_share=float(raw["shares"]["buried"]),
        decoy_in_conclusion_share=float(raw["shares"]["decoy_in_conclusion"]),
        studies=studies,
    )


@cache
def catalogue() -> Catalogue:
    path = files("synthetichealthdata.data").joinpath("imaging_findings.toml")
    return parse(tomllib.loads(path.read_text("utf-8")))


Lines = list[tuple[str, str]]
"""A report section as (slot, line) pairs; a renderer names each base line's slot."""


def _choose(
    rng: random.Random, entries: tuple[Entry, ...], state: set[str], taken: list[Entry]
) -> Entry | None:
    def clashes(e: Entry) -> bool:
        return any(
            e.key in t.conflicts
            or t.key in e.conflicts
            or e.term == t.term
            or (e.replaces is not None and e.replaces == t.replaces)
            for t in taken
        )

    eligible = [e for e in entries if e.requires <= state and not clashes(e)]
    if not eligible:
        return None
    return rng.choices(eligible, weights=[e.weight for e in eligible])[0]


def _values(rng: random.Random, entry: Entry) -> dict[str, Any]:
    values: dict[str, Any] = {
        "side": rng.choice(("left", "right")),
        "pole": rng.choice(("upper", "lower")),
    }
    for name, (low, high, decimals) in entry.params.items():
        v = round(rng.uniform(low, high), decimals)
        values[name] = int(v) if decimals == 0 else v
    used = entry.placeholders()
    return {k: v for k, v in values.items() if k in used}


def plant(
    study: str, rng: random.Random, findings: Lines, conclusion: Lines, state: set[str]
) -> tuple[list[str], list[str], list[dict[str, Any]]]:
    """Draw the study's planted findings and place them among its base lines.

    Returns the findings lines, the conclusion lines and, for each planted finding,
    {key, finding, term, actionable, placement, ...values}; placement is "conclusion" (also
    stated there) or "findings_only".
    """
    cat = catalogue()
    s = cat.studies[study]
    drawn: list[Entry] = []
    if rng.random() < s.actionable_share and (e := _choose(rng, s.actionable, state, drawn)):
        drawn.append(e)
    if rng.random() < s.decoy_share and (e := _choose(rng, s.decoys, state, drawn)):
        drawn.append(e)
    body, end = list(findings), list(conclusion)
    planted: list[dict[str, Any]] = []
    for entry in drawn:
        values = _values(rng, entry)
        line = entry.text.format(**values)
        if entry.actionable:
            stated = rng.random() >= cat.buried_share or not entry.can_bury
        else:
            stated = entry.conclusion is not None and rng.random() < cat.decoy_in_conclusion_share
        if entry.replaces:
            slots = [slot for slot, _ in body]
            if entry.replaces not in slots:
                raise ValueError(f"{study}: no base line {entry.replaces!r} to replace")
            body[slots.index(entry.replaces)] = (entry.replaces, line)
            end = [(slot, text) for slot, text in end if slot != entry.replaces]
        else:
            slots = [slot for slot, _ in body]
            after = entry.after or slots[-1]
            if after not in slots:
                raise ValueError(f"{study}: no base line {after!r} to follow")
            body.insert(slots.index(after) + 1, (entry.key, line))
        if stated and entry.conclusion:
            end.append((entry.key, entry.conclusion.format(**values)))
        planted.append(
            {
                "key": entry.key,
                "finding": entry.finding,
                "term": entry.term,
                "actionable": entry.actionable,
                "decoy": not entry.actionable,
                "placement": "conclusion" if stated else "findings_only",
                **values,
            }
        )
    return [text for _, text in body], [text for _, text in end], planted
