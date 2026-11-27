"""A small, polite HTTP client: one place for throttling, retries and checksum checks.

The transport is injectable so that tests never touch the network.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol
from urllib.parse import urlsplit

from synthetichealthdata.refdata.spec import FetchFailed

USER_AGENT = "SyntheticHealthData-refdata/0.1 (+https://github.com/cairn-ehr/SyntheticHealthData)"
"""Identifies the tool, never the person running it."""

CHUNK = 1 << 20
RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})


@dataclass
class Response:
    status: int
    headers: Mapping[str, str]
    chunks: Iterator[bytes]

    def read(self) -> bytes:
        return b"".join(self.chunks)


class Transport(Protocol):
    def request(
        self, method: str, url: str, headers: Mapping[str, str], body: bytes | None
    ) -> Response: ...


class UrllibTransport:
    """The real network. Honours HTTPS_PROXY and SSL_CERT_FILE as urllib does."""

    def __init__(self, timeout: float = 60.0) -> None:
        self.timeout = timeout

    def request(
        self, method: str, url: str, headers: Mapping[str, str], body: bytes | None
    ) -> Response:
        req = urllib.request.Request(url, data=body, headers=dict(headers), method=method)
        try:
            resp = urllib.request.urlopen(req, timeout=self.timeout)
        except urllib.error.HTTPError as exc:
            return Response(exc.code, dict(exc.headers or {}), iter([exc.read() or b""]))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            raise FetchFailed(f"{method} {_host(url)}: {type(exc).__name__}") from exc

        def chunks() -> Iterator[bytes]:
            with resp:
                while block := resp.read(CHUNK):
                    yield block

        return Response(resp.status, dict(resp.headers), chunks())


@dataclass
class Throttle:
    """Keeps at least min_interval seconds between requests to one host, across runs.

    The PBS public API, for example, allows one request per 20 seconds shared by everyone, so
    a limit that only held within one process would not be polite enough.
    """

    state_file: Path | None
    min_interval: dict[str, float] = field(default_factory=dict)
    clock: Callable[[], float] = time.time
    sleep: Callable[[float], None] = time.sleep

    def wait(self, url: str) -> None:
        host = _host(url)
        interval = self.min_interval.get(host, 0.0)
        if interval <= 0:
            return
        last = self._load().get(host, 0.0)
        delay = last + interval - self.clock()
        if delay > 0:
            self.sleep(delay)
        state = self._load()
        state[host] = self.clock()
        self._save(state)

    def _load(self) -> dict[str, float]:
        if self.state_file is None or not self.state_file.exists():
            return {}
        try:
            data = json.loads(self.state_file.read_text())
        except (OSError, ValueError):
            return {}
        return {str(k): float(v) for k, v in data.items()}

    def _save(self, state: dict[str, float]) -> None:
        if self.state_file is None:
            return
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.state_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(state))
        os.replace(tmp, self.state_file)


class HttpClient:
    def __init__(
        self,
        transport: Transport | None = None,
        throttle: Throttle | None = None,
        retries: int = 3,
        backoff: float = 2.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.transport = transport or UrllibTransport()
        self.throttle = throttle or Throttle(state_file=None)
        self.retries = retries
        self.backoff = backoff
        self.sleep = sleep

    def limit(self, host: str, min_interval: float) -> None:
        """Keep at least min_interval seconds between requests to host."""
        current = self.throttle.min_interval.get(host, 0.0)
        self.throttle.min_interval[host] = max(current, min_interval)

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str] | None = None,
        body: bytes | None = None,
    ) -> Response:
        sent = {"User-Agent": USER_AGENT, **(headers or {})}
        for attempt in range(self.retries + 1):
            self.throttle.wait(url)
            resp = self.transport.request(method, url, sent, body)
            if resp.status not in RETRY_STATUSES or attempt == self.retries:
                return resp
            resp.read()
            self.sleep(self.backoff * (2**attempt))
        raise AssertionError("unreachable")

    def get_bytes(self, url: str, headers: Mapping[str, str] | None = None) -> bytes:
        resp = self.request("GET", url, headers)
        if resp.status != 200:
            raise FetchFailed(f"GET {_host(url)}{urlsplit(url).path}: HTTP {resp.status}")
        return resp.read()

    def get_text(self, url: str, headers: Mapping[str, str] | None = None) -> str:
        return self.get_bytes(url, headers).decode("utf-8", errors="replace")

    def download(
        self,
        url: str,
        dest: Path,
        expected_sha256: str | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> str:
        """Stream url to dest and return its SHA-256. Nothing is left at dest on failure."""
        resp = self.request("GET", url, headers)
        if resp.status != 200:
            resp.read()
            raise FetchFailed(f"GET {_host(url)}{urlsplit(url).path}: HTTP {resp.status}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_name(dest.name + ".part")
        digest = hashlib.sha256()
        try:
            with part.open("wb") as out:
                for block in resp.chunks:
                    digest.update(block)
                    out.write(block)
            actual = digest.hexdigest()
            if expected_sha256 and actual.lower() != expected_sha256.lower():
                raise FetchFailed(
                    f"{dest.name}: SHA-256 {actual} does not match the published {expected_sha256}"
                )
            os.replace(part, dest)
        finally:
            part.unlink(missing_ok=True)
        return actual


def _host(url: str) -> str:
    return urlsplit(url).netloc
