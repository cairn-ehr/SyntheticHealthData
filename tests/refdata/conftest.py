from __future__ import annotations

import io
import zipfile
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from synthetichealthdata.refdata.http import HttpClient, Response, Throttle
from synthetichealthdata.refdata.service import Refdata
from synthetichealthdata.refdata.store import Store

Body = bytes | Callable[[Mapping[str, str], bytes | None], tuple[int, bytes]]


@dataclass
class FakeTransport:
    """Answers from a table of (method, url) routes and records every request it was sent."""

    routes: dict[tuple[str, str], tuple[int, Body]] = field(default_factory=dict)
    sent: list[tuple[str, str, dict[str, str], bytes | None]] = field(default_factory=list)

    def add(self, url: str, body: Body, status: int = 200, method: str = "GET") -> None:
        self.routes[(method, url)] = (status, body)

    def request(
        self, method: str, url: str, headers: Mapping[str, str], body: bytes | None
    ) -> Response:
        self.sent.append((method, url, dict(headers), body))
        if (method, url) not in self.routes:
            return Response(404, {}, iter([b""]))
        status, payload = self.routes[(method, url)]
        if callable(payload):
            status, payload = payload(headers, body)

        def chunks() -> Iterator[bytes]:
            yield payload

        return Response(status, {}, chunks())

    def urls(self, method: str = "GET") -> list[str]:
        return [u for m, u, _, _ in self.sent if m == method]


def make_zip(files: dict[str, str]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, content in files.items():
            z.writestr(name, content)
    return buf.getvalue()


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "refdata-home"
    monkeypatch.setenv("SHD_REFDATA_HOME", str(path))
    return path


@pytest.fixture
def transport() -> FakeTransport:
    return FakeTransport()


@pytest.fixture
def make_refdata(home: Path, transport: FakeTransport) -> Callable[..., tuple[Refdata, list[str]]]:
    def build(answers: list[str] | None = None, **kwargs: object) -> tuple[Refdata, list[str]]:
        said: list[str] = []
        replies = iter(answers or [])
        http = HttpClient(transport, Throttle(state_file=None), sleep=lambda _: None)
        rd = Refdata(
            store=Store(home),
            http=http,
            prompt=lambda _: next(replies),
            say=said.append,
            **kwargs,  # type: ignore[arg-type]
        )
        return rd, said

    return build
