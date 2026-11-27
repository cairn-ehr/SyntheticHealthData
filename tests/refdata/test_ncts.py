from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from pathlib import Path

import pytest

from synthetichealthdata.refdata.service import Refdata
from synthetichealthdata.refdata.sources.ncts import FEED_URL, TOKEN_URL, ncts_sources, parse_feed
from synthetichealthdata.refdata.spec import CredentialsMissing, FetchFailed
from tests.refdata.conftest import FakeTransport

BUNDLE = b'{"resourceType": "Bundle", "type": "batch"}'
BUNDLE_URL = (
    "https://api.healthterminologies.gov.au/syndication/v1/au/gov/ehealthterminology/"
    "sctau-refset-bundle/20261130/sctau-refset-bundle-20261130.json"
)
OLD_URL = BUNDLE_URL.replace("20261130", "20261031")
RIGHTS = "Copyright 2026 Australian Digital Health Agency. All Rights Reserved."


def entry(url: str, version: str, digest: str, item: str = "sctau-refset-bundle") -> str:
    return f"""
  <entry>
    <title>SNOMED CT-AU Reference Set FHIR Bundle {version}</title>
    <link rel="alternate" type="application/fhir+json" href="{url}" length="{len(BUNDLE)}"
          ncts:sha256Hash="{digest}" />
    <category term="FHIR_Bundle" label="FHIR Bundle" />
    <rights>{RIGHTS}</rights>
    <updated>2026-11-30T00:00:00Z</updated>
    <ncts:contentItemIdentifier>https://healthterminologies.gov.au/fhir/Bundle/{item}</ncts:contentItemIdentifier>
    <ncts:contentItemVersion>https://healthterminologies.gov.au/fhir/Bundle/{item}/version/{version}</ncts:contentItemVersion>
  </entry>"""


def feed(digest: str) -> bytes:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:ncts="http://ns.electronichealth.net.au/ncts/syndication/asf/extensions/1.0.0">
  <title>NCTS</title>
  <link rel="alternate" type="application/atom+xml" href="{FEED_URL}" />
  {entry(OLD_URL, "20261031", "0" * 64)}
  {entry(BUNDLE_URL, "20261130", digest)}
  {entry(BUNDLE_URL.replace("sctau-refset", "other"), "20261231", "0" * 64, "other-bundle")}
</feed>""".encode()


GOOD = hashlib.sha256(BUNDLE).hexdigest()


def token_route(
    seen: list[bytes | None],
) -> Callable[[Mapping[str, str], bytes | None], tuple[int, bytes]]:
    def answer(headers: Mapping[str, str], body: bytes | None) -> tuple[int, bytes]:
        seen.append(body)
        return 200, json.dumps({"access_token": "tok-123", "token_type": "Bearer"}).encode()

    return answer


def bundle_route(headers: Mapping[str, str], body: bytes | None) -> tuple[int, bytes]:
    if headers.get("Authorization") != "Bearer tok-123":
        return 401, b""
    return 200, BUNDLE


def test_parse_feed_reads_hash_size_rights_and_release() -> None:
    entries = parse_feed(feed(GOOD))
    assert len(entries) == 3
    e = entries[1]
    assert (e.category, e.sha256, e.size, e.rights) == ("FHIR_Bundle", GOOD, len(BUNDLE), RIGHTS)
    assert e.release == "20261130"


def test_fetch_needs_the_users_own_credentials_before_any_download(
    make_refdata: Callable[..., tuple[Refdata, list[str]]],
    transport: FakeTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("NCTS_CLIENT_ID", raising=False)
    monkeypatch.delenv("NCTS_CLIENT_SECRET", raising=False)
    transport.add(FEED_URL, feed(GOOD))
    rd, _ = make_refdata()
    with pytest.raises(CredentialsMissing, match="NCTS_CLIENT_ID"):
        rd.fetch("sctau-refset-bundle", accept_licence="sctau-refset-bundle")
    assert transport.urls() == [FEED_URL]


def test_fetch_takes_the_newest_release_with_a_bearer_token(
    make_refdata: Callable[..., tuple[Refdata, list[str]]],
    transport: FakeTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("NCTS_CLIENT_ID", "client")
    monkeypatch.setenv("NCTS_CLIENT_SECRET", "secret")
    seen: list[bytes | None] = []
    transport.add(FEED_URL, feed(GOOD))
    transport.add(TOKEN_URL, token_route(seen), method="POST")
    transport.add(BUNDLE_URL, bundle_route)
    rd, _ = make_refdata()
    out = rd.fetch("sctau-refset-bundle", accept_licence="sctau-refset-bundle")
    assert out.downloaded and out.release.version == "20261130"
    assert (out.release.path / "sctau-refset-bundle-20261130.json").read_bytes() == BUNDLE
    assert seen and b"grant_type=client_credentials" in (seen[0] or b"")
    manifest = json.loads((out.release.path / "manifest.json").read_text())
    assert manifest["files"][0]["sha256"] == GOOD
    assert manifest["restrictions"]["redistributable"] is False
    assert OLD_URL not in transport.urls()


def test_checksum_mismatch_keeps_nothing(
    make_refdata: Callable[..., tuple[Refdata, list[str]]],
    transport: FakeTransport,
    monkeypatch: pytest.MonkeyPatch,
    home: Path,
) -> None:
    monkeypatch.setenv("NCTS_CLIENT_ID", "client")
    monkeypatch.setenv("NCTS_CLIENT_SECRET", "secret")
    transport.add(FEED_URL, feed("f" * 64))
    transport.add(TOKEN_URL, token_route([]), method="POST")
    transport.add(BUNDLE_URL, bundle_route)
    rd, _ = make_refdata()
    with pytest.raises(FetchFailed, match="SHA-256"):
        rd.fetch("sctau-refset-bundle", accept_licence="sctau-refset-bundle")
    assert rd.store.latest("sctau-refset-bundle") is None
    leftovers = [p for p in (home / "sctau-refset-bundle").rglob("*") if p.is_file()]
    assert leftovers == []


def test_refused_credentials_are_reported_without_the_response(
    make_refdata: Callable[..., tuple[Refdata, list[str]]],
    transport: FakeTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("NCTS_CLIENT_ID", "client")
    monkeypatch.setenv("NCTS_CLIENT_SECRET", "secret")
    transport.add(FEED_URL, feed(GOOD))
    transport.add(
        TOKEN_URL, b'{"error":"invalid_client","echo":"secret"}', status=401, method="POST"
    )
    rd, _ = make_refdata()
    with pytest.raises(CredentialsMissing) as err:
        rd.fetch("sctau-refset-bundle", accept_licence="sctau-refset-bundle")
    assert "secret" not in str(err.value)


def test_spia_carries_rcpa_terms_and_a_staleness_note() -> None:
    spia = next(s for s in ncts_sources() if s.id == "spia-fhir-bundle-stu3")
    assert spia.licence.id == "rcpa-spia-terms"
    assert not spia.restrictions.verbatim_text_allowed
    assert "2019" in spia.notes


@pytest.mark.network
def test_live_feed_lists_snomed_and_amt() -> None:
    from synthetichealthdata.refdata.http import HttpClient

    http = HttpClient()
    for source in ncts_sources():
        [artefact] = source.discover(http)
        assert artefact.sha256 and len(artefact.sha256) == 64
        assert "Australian Digital Health Agency" in source.licence_text(http).text


def test_import_registers_a_users_own_download_after_matching_the_feed(
    make_refdata: Callable[..., tuple[Refdata, list[str]]],
    transport: FakeTransport,
    tmp_path: Path,
) -> None:
    transport.add(FEED_URL, feed(GOOD))
    mine = tmp_path / "downloads" / "sctau-refset-bundle-20261130.json"
    mine.parent.mkdir()
    mine.write_bytes(BUNDLE)
    rd, _ = make_refdata()
    out = rd.import_file("sctau-refset-bundle", mine, accept_licence="sctau-refset-bundle")
    assert out.release.version == "20261130"
    assert (out.release.path / mine.name).read_bytes() == BUNDLE
    assert transport.urls() == [FEED_URL]


def test_import_refuses_a_file_the_feed_does_not_list(
    make_refdata: Callable[..., tuple[Refdata, list[str]]],
    transport: FakeTransport,
    tmp_path: Path,
) -> None:
    transport.add(FEED_URL, feed(GOOD))
    other = tmp_path / "sctau-refset-bundle-20250101.json"
    other.write_bytes(b'{"resourceType": "Bundle", "changed": true}')
    rd, _ = make_refdata()
    with pytest.raises(FetchFailed, match="does not match"):
        rd.import_file("sctau-refset-bundle", other, accept_licence="sctau-refset-bundle")
    out = rd.import_file(
        "sctau-refset-bundle", other, version="20250101", accept_licence="sctau-refset-bundle"
    )
    assert out.release.version == "20250101"
