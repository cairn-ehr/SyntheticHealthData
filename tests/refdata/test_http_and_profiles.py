from __future__ import annotations

from pathlib import Path

import pytest

from synthetichealthdata.refdata.grants import GrantStatus, load_grants, parse_grants
from synthetichealthdata.refdata.http import HttpClient, Throttle
from synthetichealthdata.refdata.profiles import (
    Profile,
    ProfileViolation,
    cautions,
    cloud_llm_refusals,
    require,
    violations,
)
from synthetichealthdata.refdata.sources import known_restrictions
from synthetichealthdata.refdata.sources.pbs import PbsScheduleCsv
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
    assert violations(["hl7au-fhir-test-data"], Profile.PUBLIC, known) == []
    problems = violations(["loinc", "amt-tsv", "mystery"], Profile.PUBLIC, known)
    assert any("loinc" in p and "redistribution" in p for p in problems)
    assert any("amt-tsv" in p and "redistribution" in p for p in problems)
    assert any("mystery" in p and "unknown" in p for p in problems)
    with pytest.raises(ProfileViolation):
        require(["snomed-ct-au-rf2-snapshot"], Profile.PUBLIC, known)


def test_pbs_is_public_only_through_the_assumed_grant() -> None:
    grants = load_grants()
    grant = grants["pbs-schedule-csv"]
    assert grant.status is GrantStatus.ASSUMED
    assert violations(["pbs-schedule-csv"], Profile.PUBLIC, known_restrictions()) == []
    own = {"pbs-schedule-csv": PbsScheduleCsv().restrictions}
    assert violations(["pbs-schedule-csv"], Profile.PUBLIC, own) != []
    assert grants["pbs-date-of-supply"].status is GrantStatus.ASSUMED
    [caution] = cautions(["pbs-schedule-csv", "loinc"], grants)
    assert "assumed" in caution and "pending written confirmation" in caution


def test_grants_are_validated() -> None:
    base = """[[grant]]
source = "x"
grantor = "g"
grantee = "p"
recorded = "2026-11-27"
basis = "b"
"""
    with pytest.raises(ValueError, match="unknown flags"):
        parse_grants(base + 'status = "assumed"\nallows = ["share_alike"]\n')
    with pytest.raises(ValueError, match="needs a reference"):
        parse_grants(base + 'status = "written"\nallows = ["redistributable"]\n')
    written = parse_grants(base + 'status = "written"\nallows = []\nreference = "letter"\n')
    assert written["x"].caution() is None


def test_local_profile_allows_any_known_source() -> None:
    known = known_restrictions()
    assert violations(list(known), Profile.LOCAL, known) == []
    assert violations(["mystery"], Profile.LOCAL, known) != []


def test_cloud_llm_refusals() -> None:
    known = known_restrictions()
    assert cloud_llm_refusals(
        ["loinc", "pbs-schedule-csv", "amt-tsv", "spia-fhir-bundle-stu3"], known
    ) == [
        "amt-tsv",
        "spia-fhir-bundle-stu3",
    ]
