"""Where downloaded reference data lives: a per-user directory outside any repository."""

from __future__ import annotations

import json
import os
import shutil
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from synthetichealthdata.refdata.spec import RefdataError, Restrictions, Source

HOME_ENV = "SHD_REFDATA_HOME"
ALLOW_IN_REPO_ENV = "SHD_REFDATA_ALLOW_IN_REPO"


class CacheInsideRepository(RefdataError):
    exit_code = 2


def default_home() -> Path:
    """The platform's per-user data directory, or SHD_REFDATA_HOME if set."""
    if override := os.environ.get(HOME_ENV):
        return Path(override).expanduser()
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    return base / "synthetichealthdata" / "refdata"


def enclosing_repository(path: Path) -> Path | None:
    """The git work tree that contains path, if any."""
    for parent in (path, *path.parents):
        if (parent / ".git").exists():
            return parent
    return None


@dataclass(frozen=True)
class Release:
    source_id: str
    version: str
    fetched_at: str
    files: tuple[dict[str, Any], ...]
    licence_id: str
    licence_sha256: str
    restrictions: dict[str, Any]
    path: Path


class Store:
    """The cache of downloaded releases: HOME/<source id>/<version>/ with a manifest each."""

    def __init__(self, home: Path | None = None) -> None:
        self.home = (home or default_home()).resolve()
        repo = enclosing_repository(self.home)
        if repo is not None and os.environ.get(ALLOW_IN_REPO_ENV) != "1":
            raise CacheInsideRepository(
                f"the reference-data directory {self.home} is inside the git repository {repo}; "
                f"licensed downloads must never be committed. Set {HOME_ENV} to a directory "
                f"outside it (or {ALLOW_IN_REPO_ENV}=1 if it is git-ignored on purpose)."
            )

    @property
    def ledger_file(self) -> Path:
        return self.home / "acceptances.json"

    @property
    def throttle_file(self) -> Path:
        return self.home / "throttle.json"

    def release_dir(self, source_id: str, version: str) -> Path:
        return self.home / _safe(source_id) / _safe(version)

    def staging_dir(self, source_id: str, version: str) -> Path:
        return self.home / _safe(source_id) / f".{_safe(version)}.staging"

    def commit(
        self,
        source: Source,
        version: str,
        staging: Path,
        files: list[dict[str, Any]],
        licence_sha256: str,
        restrictions: Restrictions | None = None,
        grant: dict[str, Any] | None = None,
    ) -> Release:
        """Make a fully downloaded and checked staging directory the cached release."""
        manifest = {
            "source_id": source.id,
            "version": version,
            "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "files": files,
            "licence_id": source.licence.id,
            "licence_url": source.licence.url,
            "licence_sha256": licence_sha256,
            "restrictions": asdict(restrictions or source.restrictions),
            "grant": grant,
        }
        (staging / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        final = self.release_dir(source.id, version)
        if final.exists():
            shutil.rmtree(final)
        os.replace(staging, final)
        return self._read(final)

    def releases(self, source_id: str) -> list[Release]:
        base = self.home / _safe(source_id)
        if not base.is_dir():
            return []
        found = [self._read(p) for p in base.iterdir() if (p / "manifest.json").is_file()]
        return sorted(found, key=lambda r: r.fetched_at)

    def latest(self, source_id: str) -> Release | None:
        found = self.releases(source_id)
        return found[-1] if found else None

    @staticmethod
    def _read(path: Path) -> Release:
        m = json.loads((path / "manifest.json").read_text())
        return Release(
            source_id=m["source_id"],
            version=m["version"],
            fetched_at=m["fetched_at"],
            files=tuple(m["files"]),
            licence_id=m["licence_id"],
            licence_sha256=m["licence_sha256"],
            restrictions=m["restrictions"],
            path=path,
        )


def restrictions_of(release: Release) -> Restrictions:
    return Restrictions(**release.restrictions)


def _safe(part: str) -> str:
    cleaned = "".join(c if c.isalnum() or c in "-_." else "_" for c in part).strip(".")
    if not cleaned:
        raise ValueError(f"unusable path component {part!r}")
    return cleaned
