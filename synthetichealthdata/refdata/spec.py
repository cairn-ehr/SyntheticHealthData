"""What a reference-data source is: its licence, its restrictions and how it is fetched."""

from __future__ import annotations

import hashlib
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from synthetichealthdata.refdata.http import HttpClient


class AuthKind(StrEnum):
    NONE = "none"
    """Anyone may download, once the licence is accepted."""
    ENV_CREDENTIALS = "env-credentials"
    """The user's own credentials, from the licensor's account system, read from the environment."""
    MANUAL_FILE = "manual-file"
    """The user downloads the file themselves from the licensor and imports it."""


@dataclass(frozen=True)
class Restrictions:
    """What may be done with data from a source, and with anything generated from it.

    Every flag answers "may a corpus that drew on this source ...". When in doubt a flag is
    False: the output profiles fail closed.
    """

    redistributable: bool
    """... be published to people who have not accepted the licence themselves?"""
    commercial_use: bool
    """... be used commercially by whoever receives it?"""
    share_alike: bool
    """True if anything derived must carry the same licence (CC BY-SA, CC BY-NC-SA)."""
    verbatim_text_allowed: bool
    """... reproduce the source's own wording (preferred terms, protocol text) in bulk?"""
    cloud_llm_allowed: bool
    """... send the source's content to a cloud language model?"""
    attribution: str
    """Notice to carry in a corpus manifest, or "" if none is required."""


@dataclass(frozen=True)
class Licence:
    id: str
    name: str
    url: str
    licensor: str
    summary: str
    """Our own summary. It is shown beside the licensor's text, never instead of it."""


@dataclass(frozen=True)
class LicenceText:
    """The licensor's own terms as they stood when the user was asked to accept them."""

    text: str
    origin: str
    """Where the text came from: a URL it was read from, or "declared" for a fixed notice."""

    @property
    def sha256(self) -> str:
        return hashlib.sha256(normalise(self.text).encode("utf-8")).hexdigest()


def normalise(text: str) -> str:
    """Collapse whitespace so that a change of layout alone does not ask for acceptance again."""
    return re.sub(r"\s+", " ", text).strip()


@dataclass(frozen=True)
class Artefact:
    """One file of one release of a source."""

    name: str
    url: str
    version: str
    sha256: str | None = None
    """The licensor's published checksum, verified after download, if it publishes one."""
    size: int | None = None


class Source(ABC):
    """A reference-data source. Subclasses say how to find, fetch and check its releases."""

    id: str
    title: str
    licence: Licence
    restrictions: Restrictions
    auth: AuthKind = AuthKind.NONE
    credential_env: tuple[str, ...] = ()
    """Environment variables holding the user's credentials, for ENV_CREDENTIALS sources."""
    notes: str = ""
    """Anything a user should know before fetching, such as an out-of-date upstream release."""
    importable: bool = False
    """True if a file the user downloaded themselves may be imported instead of fetched."""

    @abstractmethod
    def licence_text(self, http: HttpClient) -> LicenceText:
        """The licensor's current terms. Raise LicenceTextUnavailable if they cannot be read."""

    def discover(self, http: HttpClient) -> list[Artefact]:
        """The files of the newest release. MANUAL_FILE sources have nothing to discover."""
        raise NotImplementedError(f"{self.id} is imported from a file, not downloaded")

    def fetch(self, http: HttpClient, artefact: Artefact, dest: Path) -> None:
        """Download one artefact to dest, verifying its checksum where one is published."""
        http.download(artefact.url, dest, expected_sha256=artefact.sha256)

    def check(self, path: Path) -> None:  # noqa: B027 - most sources add a check, not all
        """Raise ValueError if a downloaded or imported file is not what the source should be."""

    def import_version(self, path: Path) -> str:
        """The release a user-supplied file holds. Only MANUAL_FILE sources import files."""
        raise NotImplementedError(f"{self.id} is downloaded, not imported")

    def identify(self, http: HttpClient, path: Path, sha256: str, version: str | None) -> str:
        """The release an imported file holds. Raise ValueError if it cannot be trusted."""
        return version or self.import_version(path)


class RefdataError(Exception):
    """Base class for errors the command line reports without a traceback."""

    exit_code = 1


class LicenceNotAccepted(RefdataError):
    exit_code = 3


class LicenceTextUnavailable(RefdataError):
    exit_code = 3


class CredentialsMissing(RefdataError):
    exit_code = 4


class FetchFailed(RefdataError):
    exit_code = 5
