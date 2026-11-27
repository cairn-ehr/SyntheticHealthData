from __future__ import annotations

from pathlib import Path

import pytest

from synthetichealthdata.refdata.http import HttpClient, Throttle
from synthetichealthdata.refdata.profiles import (
    Profile,
    ProfileViolation,
    cloud_llm_refusals,
    require,
    violations,
)
from synthetichealthdata.refdata.sources import known_restrictions
from synthetichealthdata.refdata.spec import FetchFailed
from tests.refdata.conftest import FakeTransport


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0
        self.slept: list[float] = []

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        self.now += seconds


def test_throttle_spaces_requests_across_runs(tmp_path: Path) -> None:
    clock = Clock()
    state = tmp_path / "throttle.json"
    for _ in range(2):
        # A fresh Throttle each time, as a second run of the tool would have.
        throttle = Throttle(state, {"data-api.example": 20.0}, clock=clock.time, sleep=clock.sleep)
        throttle.wait("https://data-api.example/items")
        clock.now += 5
    assert clock.slept == [15.0]


def test_retries_transient_errors_then_succeeds(transport: FakeTransport) -> None:
    calls = iter([(503, b""), (503, b""), (200, b"ok")])
    transport.add("https://x.example/a", lambda h, b: next(calls))
    slept: list[float] = []
    http = HttpClient(transport, Throttle(None), retries=3, backoff=1.0, sleep=slept.append)
    assert http.get_bytes("https://x.example/a") == b"ok"
    assert slept == [1.0, 2.0]


def test_user_agent_names_the_tool_not_the_user(transport: FakeTransport) -> None:
    transport.add("https://x.example/a", b"ok")
    HttpClient(transport, Throttle(None)).get_bytes("https://x.example/a")
    agent = transport.sent[0][2]["User-Agent"]
    assert agent.startswith("SyntheticHealthData-refdata/")


def test_failed_download_leaves_no_file(transport: FakeTransport, tmp_path: Path) -> None:
    transport.add("https://x.example/f", b"payload")
    http = HttpClient(transport, Throttle(None))
    with pytest.raises(FetchFailed, match="SHA-256"):
        http.download("https://x.example/f", tmp_path / "f", expected_sha256="0" * 64)
    assert list(tmp_path.iterdir()) == []


def test_public_profile_fails_closed() -> None:
    known = known_restrictions()
    assert violations(["loinc", "hl7au-fhir-test-data"], Profile.PUBLIC, known) == []
    problems = violations(["loinc", "pbs-schedule-csv", "mystery"], Profile.PUBLIC, known)
    assert any("pbs-schedule-csv" in p and "redistribution" in p for p in problems)
    assert any("mystery" in p and "unknown" in p for p in problems)
    with pytest.raises(ProfileViolation):
        require(["snomed-ct-au-rf2-snapshot"], Profile.PUBLIC, known)


def test_local_profile_allows_any_known_source() -> None:
    known = known_restrictions()
    assert violations(list(known), Profile.LOCAL, known) == []
    assert violations(["mystery"], Profile.LOCAL, known) != []


def test_cloud_llm_refusals() -> None:
    known = known_restrictions()
    assert cloud_llm_refusals(["loinc", "amt-tsv", "spia-fhir-bundle-stu3"], known) == [
        "amt-tsv",
        "spia-fhir-bundle-stu3",
    ]
