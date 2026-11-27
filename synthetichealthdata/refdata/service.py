"""Accept, fetch, import: the operations behind the command line, usable from Python too."""

from __future__ import annotations

import hashlib
import os
import shutil
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from synthetichealthdata.refdata.gate import ensure_accepted
from synthetichealthdata.refdata.grants import Grant, load_grants
from synthetichealthdata.refdata.http import HttpClient, Throttle
from synthetichealthdata.refdata.ledger import Acceptance, Ledger
from synthetichealthdata.refdata.sources import all_sources, effective_restrictions
from synthetichealthdata.refdata.spec import (
    AuthKind,
    CredentialsMissing,
    FetchFailed,
    LicenceText,
    RefdataError,
    Source,
)
from synthetichealthdata.refdata.store import Release, Store


class UnknownSource(RefdataError):
    exit_code = 2


class WrongMethod(RefdataError):
    exit_code = 2


@dataclass(frozen=True)
class Outcome:
    release: Release
    downloaded: bool
    """False when the newest release was already cached under the same terms."""


class Refdata:
    def __init__(
        self,
        store: Store | None = None,
        http: HttpClient | None = None,
        sources: dict[str, Source] | None = None,
        prompt: Callable[[str], str] = input,
        say: Callable[[str], None] = print,
    ) -> None:
        self.store = store or Store()
        self.http = http or HttpClient(throttle=Throttle(self.store.throttle_file))
        self.sources = sources if sources is not None else all_sources()
        self.ledger = Ledger(self.store.ledger_file)
        self.grants: dict[str, Grant] = load_grants()
        self.prompt = prompt
        self.say = say

    def source(self, source_id: str) -> Source:
        try:
            return self.sources[source_id]
        except KeyError:
            raise UnknownSource(
                f"no source {source_id!r}; known: {', '.join(sorted(self.sources))}"
            ) from None

    def licence_text(self, source_id: str) -> tuple[Source, LicenceText]:
        source = self.source(source_id)
        return source, source.licence_text(self.http)

    def accept(
        self, source_id: str, *, accept_licence: str | None = None, interactive: bool = True
    ) -> Acceptance:
        source, text = self.licence_text(source_id)
        return self._gate(source, text, accept_licence, interactive)

    def withdraw(self, source_id: str) -> bool:
        self.source(source_id)
        return self.ledger.withdraw(source_id)

    def fetch(
        self,
        source_id: str,
        *,
        accept_licence: str | None = None,
        interactive: bool = False,
        force: bool = False,
    ) -> Outcome:
        source = self.source(source_id)
        if source.auth is AuthKind.MANUAL_FILE:
            raise WrongMethod(
                f"{source_id} cannot be downloaded by this tool: download the release from "
                f"{source.licence.licensor} yourself, then run "
                f"`shd-refdata import {source_id} FILE`"
            )
        text = source.licence_text(self.http)
        self._gate(source, text, accept_licence, interactive)
        missing = [v for v in source.credential_env if not os.environ.get(v)]
        if missing:
            raise CredentialsMissing(
                f"{source_id} downloads with your own credentials from the licensor; "
                f"set {' and '.join(missing)}"
            )
        artefacts = source.discover(self.http)
        versions = {a.version for a in artefacts}
        if len(versions) != 1:
            raise FetchFailed(f"{source_id}: files of more than one release were offered")
        version = versions.pop()
        cached = self._cached(source_id, version, text)
        if cached is not None and not force:
            return Outcome(cached, downloaded=False)

        staging = self._fresh_staging(source_id, version)
        try:
            files = []
            for artefact in artefacts:
                dest = staging / artefact.name
                self.say(f"downloading {artefact.name} ({_size(artefact.size)})")
                source.fetch(self.http, artefact, dest)
                files.append(self._checked(source, dest, url=artefact.url))
            release = self._commit(source, version, staging, files, text)
        except BaseException:
            shutil.rmtree(staging, ignore_errors=True)
            raise
        return Outcome(release, downloaded=True)

    def import_file(
        self,
        source_id: str,
        path: Path,
        *,
        version: str | None = None,
        accept_licence: str | None = None,
        interactive: bool = False,
    ) -> Outcome:
        """Register a release the user downloaded from the licensor themselves.

        The file is hard-linked into the cache where the file system allows, so a release of
        several gigabytes is not stored twice.
        """
        source = self.source(source_id)
        if not (source.auth is AuthKind.MANUAL_FILE or source.importable):
            raise WrongMethod(f"{source_id} is downloaded with `shd-refdata fetch {source_id}`")
        text = source.licence_text(self.http)
        self._gate(source, text, accept_licence, interactive)
        if not path.is_file():
            raise FetchFailed(f"no file at {path}")
        try:
            source.check(path)
            version = source.identify(self.http, path, _sha256(path), version)
        except ValueError as exc:
            raise FetchFailed(str(exc)) from exc
        staging = self._fresh_staging(source_id, version)
        try:
            dest = staging / path.name
            _link_or_copy(path, dest)
            files = [self._checked(source, dest, url=None)]
            release = self._commit(source, version, staging, files, text)
        except BaseException:
            shutil.rmtree(staging, ignore_errors=True)
            raise
        return Outcome(release, downloaded=True)

    def _gate(
        self, source: Source, text: LicenceText, accept_licence: str | None, interactive: bool
    ) -> Acceptance:
        return ensure_accepted(
            source,
            text,
            self.ledger,
            accept_licence=accept_licence,
            interactive=interactive,
            prompt=self.prompt,
            say=self.say,
            grant=self.grants.get(source.id),
        )

    def _commit(
        self,
        source: Source,
        version: str,
        staging: Path,
        files: list[dict[str, Any]],
        text: LicenceText,
    ) -> Release:
        grant = self.grants.get(source.id)
        return self.store.commit(
            source,
            version,
            staging,
            files,
            text.sha256,
            restrictions=effective_restrictions(source, self.grants),
            grant=asdict(grant) if grant else None,
        )

    def _cached(self, source_id: str, version: str, text: LicenceText) -> Release | None:
        for release in self.store.releases(source_id):
            if release.version == version and release.licence_sha256 == text.sha256:
                return release
        return None

    def _fresh_staging(self, source_id: str, version: str) -> Path:
        staging = self.store.staging_dir(source_id, version)
        if staging.exists():
            shutil.rmtree(staging)
        staging.mkdir(parents=True)
        return staging

    @staticmethod
    def _checked(source: Source, path: Path, url: str | None) -> dict[str, Any]:
        try:
            source.check(path)
        except ValueError as exc:
            raise FetchFailed(str(exc)) from exc
        return {
            "name": path.name,
            "sha256": _sha256(path),
            "size": path.stat().st_size,
            "url": url,
        }


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def _link_or_copy(src: Path, dest: Path) -> None:
    try:
        os.link(src, dest)
    except OSError:
        shutil.copyfile(src, dest)


def _size(n: int | None) -> str:
    if n is None:
        return "size unknown"
    size = float(n)
    for unit in ("B", "KB", "MB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"
