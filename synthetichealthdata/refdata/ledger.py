"""The local record of which licences the user has accepted, and in what wording."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

from synthetichealthdata.refdata.spec import LicenceText, Source


@dataclass(frozen=True)
class Acceptance:
    source_id: str
    licence_id: str
    licence_url: str
    text_sha256: str
    text_origin: str
    accepted_at: str
    via: str
    """"interactive" when typed at the prompt, "flag" when given as --accept-licence."""


class Ledger:
    """acceptances.json in the reference-data directory. Never shared, never committed.

    An acceptance holds for the exact wording the user saw: the SHA-256 of the licensor's
    text. When that text changes, the acceptance no longer counts and the user is asked again.
    """

    def __init__(self, path: Path) -> None:
        self.path = path

    def find(self, source_id: str) -> Acceptance | None:
        return self._load().get(source_id)

    def is_current(self, source: Source, text: LicenceText) -> bool:
        found = self.find(source.id)
        return (
            found is not None
            and found.licence_id == source.licence.id
            and found.text_sha256 == text.sha256
        )

    def record(self, source: Source, text: LicenceText, via: str) -> Acceptance:
        acceptance = Acceptance(
            source_id=source.id,
            licence_id=source.licence.id,
            licence_url=source.licence.url,
            text_sha256=text.sha256,
            text_origin=text.origin,
            accepted_at=datetime.now(UTC).isoformat(timespec="seconds"),
            via=via,
        )
        entries = self._load()
        entries[source.id] = acceptance
        self._save(entries)
        return acceptance

    def withdraw(self, source_id: str) -> bool:
        entries = self._load()
        if entries.pop(source_id, None) is None:
            return False
        self._save(entries)
        return True

    def all(self) -> list[Acceptance]:
        return sorted(self._load().values(), key=lambda a: a.source_id)

    def _load(self) -> dict[str, Acceptance]:
        if not self.path.exists():
            return {}
        data = json.loads(self.path.read_text())
        return {k: Acceptance(**v) for k, v in data.items()}

    def _save(self, entries: dict[str, Acceptance]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({k: asdict(v) for k, v in entries.items()}, indent=2) + "\n")
        os.replace(tmp, self.path)
