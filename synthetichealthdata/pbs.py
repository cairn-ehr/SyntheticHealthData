"""Real PBS codes for generated notes, from the PBS API CSV bundle cached by shd-refdata.

Language models invent PBS codes ("Lisinopril (PBS code: 73219)"). The generator should name
medicines and leave codes to this module. It does two things:

- fix_pbs_codes() finds code claims in generated text and replaces each with a real item code
  for the medicine it follows, or removes the claim when no medicine is named;
- authority_code_for() picks a real streamlined authority code for a medicine the text names,
  preferring the restriction whose wording matches the patient's condition.

PBS item codes are 2 to 5 digits and a check letter (perindopril 4 mg is 13371R). Streamlined
authority codes are the 4 or 5 digit treatment_of_code of a STREAMLINED restriction.
"""

from __future__ import annotations

import csv
import html
import io
import random
import re
import zipfile
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from synthetichealthdata.refdata.store import Store

SOURCE_ID = "pbs-schedule-csv"
TABLES = "tables_as_csv/"


@dataclass(frozen=True)
class StreamlinedCode:
    code: str
    indication: str
    """The restriction's clinical wording, as plain text."""


@dataclass(frozen=True)
class PbsItem:
    pbs_code: str
    drug_name: str
    form: str
    program_code: str
    benefit_type: str
    """U unrestricted, R restricted benefit, A authority required, S streamlined authority."""
    streamlined: tuple[StreamlinedCode, ...] = ()


@dataclass(frozen=True)
class Mention:
    start: int
    end: int
    drug: str
    """The drug name as the catalogue spells it, lower case."""


@dataclass(frozen=True)
class Change:
    claimed: str
    replacement: str
    drug: str | None


@dataclass
class PbsCatalogue:
    schedule: str
    """The schedule the codes come from, e.g. 2026-10-01."""
    items: dict[str, PbsItem]
    by_drug: dict[str, list[PbsItem]] = field(default_factory=dict)
    _pattern: re.Pattern[str] | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        if not self.by_drug:
            grouped: dict[str, list[PbsItem]] = defaultdict(list)
            for item in self.items.values():
                grouped[item.drug_name.lower()].append(item)
            self.by_drug = dict(grouped)

    @classmethod
    def from_zip(cls, path: Path, schedule: str = "") -> PbsCatalogue:
        with zipfile.ZipFile(path) as z:
            restrictions = {r["res_code"]: r for r in _rows(z, "restrictions.csv")}
            streamlined: dict[str, list[StreamlinedCode]] = defaultdict(list)
            for rel in _rows(z, "item-restriction-relationships.csv"):
                r = restrictions.get(rel["res_code"])
                if r is None or r.get("authority_method") != "STREAMLINED":
                    continue
                code = (r.get("treatment_of_code") or "").strip()
                if code.isdigit():
                    found = StreamlinedCode(code, _plain(r.get("li_html_text", "")))
                    if found not in streamlined[rel["pbs_code"]]:
                        streamlined[rel["pbs_code"]].append(found)
            items: dict[str, PbsItem] = {}
            for row in _rows(z, "items.csv"):
                code = row["pbs_code"]
                if code in items:
                    continue  # one row per brand; the code is what matters here
                items[code] = PbsItem(
                    pbs_code=code,
                    drug_name=row["drug_name"].strip(),
                    form=row["li_form"].strip(),
                    program_code=row["program_code"],
                    benefit_type=row["benefit_type_code"],
                    streamlined=tuple(streamlined.get(code, ())),
                )
        return cls(schedule=schedule, items=items)

    @classmethod
    def from_store(cls, store: Store | None = None) -> PbsCatalogue | None:
        """The newest cached schedule, or None if `shd-refdata fetch pbs-schedule-csv` never ran."""
        release = (store or Store()).latest(SOURCE_ID)
        if release is None:
            return None
        [bundle] = [release.path / f["name"] for f in release.files]
        return cls.from_zip(bundle, schedule=release.version)

    def items_for(self, drug: str) -> list[PbsItem]:
        """Items for a medicine, General Schedule first, then by code."""
        found = self.by_drug.get(drug.lower(), [])
        return sorted(found, key=lambda i: (i.program_code != "GE", i.pbs_code))

    def mentions(self, text: str) -> list[Mention]:
        """Every medicine the catalogue knows that the text names, in order."""
        if self._pattern is None:
            names = sorted(self.by_drug, key=len, reverse=True)
            alternation = "|".join(re.escape(n) for n in names if len(n) > 3)
            self._pattern = re.compile(rf"(?<![\w-])({alternation})(?![\w-])", re.IGNORECASE)
        return [
            Mention(m.start(), m.end(), m.group(1).lower()) for m in self._pattern.finditer(text)
        ]

    def streamlined_for(self, drug: str, condition: str | None = None) -> StreamlinedCode | None:
        codes = [c for item in self.items_for(drug) for c in item.streamlined]
        if not codes:
            return None
        if condition:
            wanted = _words(condition)
            best = max(codes, key=lambda c: len(wanted & _words(c.indication)))
            if wanted & _words(best.indication):
                return best
        return codes[0]

    def random_streamlined(self, rng: random.Random) -> StreamlinedCode:
        codes = sorted(
            {c for item in self.items.values() for c in item.streamlined}, key=lambda c: c.code
        )
        return rng.choice(codes)


_OPEN = r"(?:(?P<paren>\(\s*)|(?P<bracket>\[\s*))?"
_CLOSE = r"(?(paren)\s*\))(?(bracket)\s*\])"
_TOKEN = r"(?P<code>\{\w+\}|(?=[0-9A-Z]*\d)[0-9A-Z]{2,7}\b)"
"""A code: digits and letters with at least one digit, or a placeholder a model made up.

The generator's own {pbs_authority} placeholder is never touched: the generator fills it,
and its annotation marks the value for de-identification training."""

CODE_CLAIM = re.compile(
    _OPEN + r"PBS\s+(?:item\s+)?(?:code|number|no\.?|item)\s*[:#]?\s*" + _TOKEN + _CLOSE,
    re.IGNORECASE,
)
AUTHORITY_CLAIM = re.compile(
    _OPEN
    + r"(?:PBS\s+)?(?:streamlined\s+)?authority\s+(?:approval\s+)?(?:code|number|no\.?)"
    + r"\s*[:#]?\s*(?P<code>\{(?!pbs_authority\})\w+\}|\d{3,7}\b)"
    + _CLOSE,
    re.IGNORECASE,
)
NEAR = 80
"""How far before a code claim, in characters, the medicine it belongs to may be named."""


def fix_pbs_codes(
    text: str, catalogue: PbsCatalogue, condition: str | None = None
) -> tuple[str, list[Change]]:
    """Replace invented PBS item and authority codes with real ones.

    An item code becomes the real code of the medicine named just before it, at the strength
    mentioned if there is one. An authority code becomes that medicine's streamlined code for
    the condition. A claim with no listed medicine before it, or for a medicine with no
    streamlined authority, is removed.
    """
    mentions = catalogue.mentions(text)
    claims = sorted(
        [(m, False) for m in CODE_CLAIM.finditer(text)]
        + [(m, True) for m in AUTHORITY_CLAIM.finditer(text)],
        key=lambda c: c[0].start(),
    )
    out: list[str] = []
    changes: list[Change] = []
    last = 0
    for claim, is_authority in claims:
        if claim.start() < last:
            continue  # overlaps a claim already handled
        drug = _drug_before(mentions, claim.start())
        real: str | None = None
        if drug and is_authority:
            found = catalogue.streamlined_for(drug, condition)
            real = found.code if found else None
        elif drug and (items := catalogue.items_for(drug)):
            nearby = text[max(0, claim.start() - NEAR) : claim.start()]
            real = _best_strength(items, nearby).pbs_code
        replacement = claim.group(0).replace(claim.group("code"), real) if real else ""
        start = claim.start()
        if not replacement:
            # Take the space before a removed claim with it.
            while start > last and text[start - 1] == " ":
                start -= 1
        out.append(text[last:start])
        out.append(replacement)
        changes.append(Change(claim.group(0), replacement, drug))
        last = claim.end()
    out.append(text[last:])
    return "".join(out), changes


def authority_code_for(
    text: str,
    catalogue: PbsCatalogue,
    condition: str | None = None,
    rng: random.Random | None = None,
) -> str:
    """A real streamlined authority code for a medicine the text names.

    If no named medicine has one, a real code of some other medicine is returned, so that the
    value still has the right form for de-identification training.
    """
    for mention in catalogue.mentions(text):
        found = catalogue.streamlined_for(mention.drug, condition)
        if found is not None:
            return found.code
    return catalogue.random_streamlined(rng or random.Random()).code


def _drug_before(mentions: list[Mention], position: int) -> str | None:
    before = [m for m in mentions if m.end <= position and position - m.end <= NEAR]
    return before[-1].drug if before else None


def _best_strength(items: list[PbsItem], nearby: str) -> PbsItem:
    strengths = set(
        re.findall(r"(\d+(?:\.\d+)?)\s*(?:mg|microgram|mcg|g|mL|units?)\b", nearby, re.I)
    )
    for item in items:
        if strengths & set(
            re.findall(r"(\d+(?:\.\d+)?)\s*(?:mg|microgram|mcg|g|mL|units?)\b", item.form, re.I)
        ):
            return item
    return items[0]


def _rows(z: zipfile.ZipFile, table: str) -> list[dict[str, str]]:
    with z.open(TABLES + table) as raw:
        return list(csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig")))


def _plain(fragment: str) -> str:
    fragment = re.sub(r"(?is)<h1>.*?</h1>", " ", fragment)
    text = html.unescape(re.sub(r"<[^>]+>", " ", fragment))
    return re.sub(r"\s+", " ", text).strip()


STOP = frozenset(
    {"the", "and", "with", "for", "who", "has", "have", "must", "patient", "this", "that"}
)


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in STOP}
