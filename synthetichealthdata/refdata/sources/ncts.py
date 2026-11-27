"""SNOMED CT-AU, AMT and other national terminology content from the NCTS syndication feed.

The National Syndication Server publishes an Atom feed of every release, with each file's size,
SHA-256 and rights statement. The feed itself is public; downloading a file needs an access
token obtained with the client credentials a user creates in their own NCTS account, after
accepting the SNOMED CT Affiliate Licence and the Australian National Terminology Licence.
This tool never ships or shares such credentials.
"""

from __future__ import annotations

import json
import os
import re
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from synthetichealthdata.refdata.http import HttpClient
from synthetichealthdata.refdata.spec import (
    Artefact,
    AuthKind,
    CredentialsMissing,
    FetchFailed,
    Licence,
    LicenceText,
    LicenceTextUnavailable,
    Restrictions,
    Source,
)

FEED_URL = "https://api.healthterminologies.gov.au/syndication/v1/syndication.xml"
TOKEN_URL = "https://api.healthterminologies.gov.au/oauth2/token"
CLIENT_ID_ENV = "NCTS_CLIENT_ID"
CLIENT_SECRET_ENV = "NCTS_CLIENT_SECRET"
TOKEN_URL_ENV = "NCTS_TOKEN_URL"
ATOM = "{http://www.w3.org/2005/Atom}"
NCTS = "{http://ns.electronichealth.net.au/ncts/syndication/asf/extensions/1.0.0}"

NCTS_LICENSING = (
    "Access to national clinical terminology content requires an NCTS account and acceptance "
    "of the SNOMED CT Affiliate Licence and the Australian National Terminology Licence "
    "Agreement, which are made between you and the Australian Digital Health Agency: "
    "https://www.healthterminologies.gov.au/access-clinical-terminology/access-snomed-ct-au/"
)
SPIA_URL = (
    "https://www.healthterminologies.gov.au/access-clinical-terminology/"
    "rcpa-pathology-terminology-and-information-models"
)
SPIA_LICENSING = (
    "The SPIA resources are developed and owned by the Royal College of Pathologists of "
    "Australasia. RCPA terms allow download, display, print and reproduction for personal, "
    "non-commercial use or use within your organisation, with the copyright notice kept and "
    "the wording unchanged: " + SPIA_URL
)

SNOMED_LICENCE = Licence(
    id="snomed-ct-au-national-terminology",
    name="SNOMED CT Affiliate Licence and Australian National Terminology Licence Agreement",
    url="https://www.healthterminologies.gov.au/access-clinical-terminology/access-snomed-ct-au/",
    licensor="Australian Digital Health Agency (for SNOMED International)",
    summary=(
        "Free in Australia to registered licensees. Use and share within the licence; do not "
        "redistribute the release files or give them to anyone who is not a licensee. Whether "
        "synthetic data containing scattered SNOMED identifiers may be published is not yet "
        "confirmed with the Agency, so such corpora are treated as local only."
    ),
)
SNOMED_RESTRICTIONS = Restrictions(
    redistributable=False,
    commercial_use=False,
    share_alike=False,
    verbatim_text_allowed=False,
    cloud_llm_allowed=False,
    attribution=(
        "SNOMED CT-AU © Australian Digital Health Agency, incorporating SNOMED CT © SNOMED "
        "International"
    ),
)
SPIA_LICENCE = Licence(
    id="rcpa-spia-terms",
    name="RCPA SPIA terms of use, with the Australian National Terminology Licence",
    url=SPIA_URL,
    licensor="Royal College of Pathologists of Australasia (via the Digital Health Agency)",
    summary=(
        "Personal, non-commercial or within-organisation use only, wording unchanged. Never "
        "reproduce SPIA terms in a published corpus."
    ),
)
SPIA_RESTRICTIONS = Restrictions(
    redistributable=False,
    commercial_use=False,
    share_alike=False,
    verbatim_text_allowed=False,
    cloud_llm_allowed=False,
    attribution="SPIA © Royal College of Pathologists of Australasia",
)


@dataclass(frozen=True)
class FeedEntry:
    title: str
    category: str
    content_item: str
    content_version: str
    url: str
    sha256: str | None
    size: int | None
    rights: str
    updated: str

    @property
    def release(self) -> str:
        """The release date, yyyymmdd, from the content version or the file's URL."""
        for text in (self.content_version, self.url):
            if found := re.findall(r"(?<!\d)(\d{8})(?!\d)", text):
                return str(found[-1])
        return self.updated[:10].replace("-", "")


def parse_feed(xml: bytes) -> list[FeedEntry]:
    root = ET.fromstring(xml)
    entries = []
    for e in root.iter(f"{ATOM}entry"):
        link = e.find(f"{ATOM}link[@rel='alternate']")
        cat = e.find(f"{ATOM}category")
        if link is None or cat is None or not link.get("href"):
            continue
        length = link.get("length")
        entries.append(
            FeedEntry(
                title=(e.findtext(f"{ATOM}title") or "").strip(),
                category=cat.get("term", ""),
                content_item=(e.findtext(f"{NCTS}contentItemIdentifier") or "").strip(),
                content_version=(e.findtext(f"{NCTS}contentItemVersion") or "").strip(),
                url=link.get("href", ""),
                sha256=link.get(f"{NCTS}sha256Hash"),
                size=int(length) if length and length.isdigit() else None,
                rights=(e.findtext(f"{ATOM}rights") or "").strip(),
                updated=(e.findtext(f"{ATOM}updated") or "").strip(),
            )
        )
    return entries


@dataclass
class _Token:
    value: str | None = None


@dataclass
class NctsSource(Source):
    """One kind of NCTS release, picked out of the feed by category and content identifier."""

    id: str
    title: str
    category: str
    content_item: str
    licence: Licence = SNOMED_LICENCE
    restrictions: Restrictions = SNOMED_RESTRICTIONS
    licensing_note: str = NCTS_LICENSING
    notes: str = ""
    auth: AuthKind = AuthKind.ENV_CREDENTIALS
    credential_env: tuple[str, ...] = (CLIENT_ID_ENV, CLIENT_SECRET_ENV)
    importable: bool = True
    _feed: list[FeedEntry] | None = field(default=None, repr=False)
    _token: _Token = field(default_factory=_Token, repr=False)

    def entries(self, http: HttpClient) -> list[FeedEntry]:
        """Every release of this kind that the feed lists."""
        if self._feed is None:
            http.limit(urlsplit(FEED_URL).netloc, 1.0)
            self._feed = parse_feed(http.get_bytes(FEED_URL))
        return [
            e
            for e in self._feed
            if e.category == self.category and e.content_item == self.content_item
        ]

    def latest_entry(self, http: HttpClient) -> FeedEntry:
        matching = self.entries(http)
        if not matching:
            raise FetchFailed(
                f"the NCTS feed lists no {self.category} release of {self.content_item}"
            )
        return max(matching, key=lambda e: (e.release, e.updated))

    def licence_text(self, http: HttpClient) -> LicenceText:
        entry = self.latest_entry(http)
        if not entry.rights:
            raise LicenceTextUnavailable(
                f"the NCTS feed gives no rights statement for {entry.title}"
            )
        return LicenceText(f"{entry.rights}\n\n{self.licensing_note}", origin=FEED_URL)

    def discover(self, http: HttpClient) -> list[Artefact]:
        entry = self.latest_entry(http)
        name = Path(urlsplit(entry.url).path).name
        return [
            Artefact(
                name=name,
                url=entry.url,
                version=entry.release,
                sha256=entry.sha256,
                size=entry.size,
            )
        ]

    def fetch(self, http: HttpClient, artefact: Artefact, dest: Path) -> None:
        if artefact.sha256 is None:
            raise FetchFailed(f"the NCTS feed publishes no SHA-256 for {artefact.name}")
        token = self._access_token(http)
        http.download(
            artefact.url,
            dest,
            expected_sha256=artefact.sha256,
            headers={"Authorization": f"Bearer {token}"},
        )

    def identify(self, http: HttpClient, path: Path, sha256: str, version: str | None) -> str:
        """Match a file the user downloaded with their own NCTS account to a feed release."""
        for entry in self.entries(http):
            if entry.sha256 and entry.sha256.lower() == sha256.lower():
                if version and version != entry.release:
                    raise ValueError(f"{path.name} is the {entry.release} release, not {version}")
                return entry.release
        if version:
            return version
        raise ValueError(
            f"{path.name} does not match the SHA-256 of any {self.category} release the NCTS "
            "feed lists (it keeps about six months). Give --version to import it unverified."
        )

    def check(self, path: Path) -> None:
        if path.suffix == ".zip" and not zipfile.is_zipfile(path):
            raise ValueError(f"{path.name} is not a zip file")
        if path.suffix == ".json":
            with path.open("rb") as f:
                head = f.read(4096).lstrip()
            if not head.startswith(b"{"):
                raise ValueError(f"{path.name} is not a JSON document")

    def _access_token(self, http: HttpClient) -> str:
        if self._token.value:
            return self._token.value
        client_id = os.environ.get(CLIENT_ID_ENV)
        secret = os.environ.get(CLIENT_SECRET_ENV)
        if not client_id or not secret:
            raise CredentialsMissing(
                f"{self.id} downloads with your own NCTS client credentials. Create them in your "
                f"NCTS account (Clients) and set {CLIENT_ID_ENV} and {CLIENT_SECRET_ENV}."
            )
        body = urlencode(
            {"grant_type": "client_credentials", "client_id": client_id, "client_secret": secret}
        ).encode()
        resp = http.request(
            "POST",
            os.environ.get(TOKEN_URL_ENV, TOKEN_URL),
            {"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"},
            body,
        )
        payload = resp.read()
        if resp.status != 200:
            # The response may echo the request; report the status only.
            raise CredentialsMissing(
                f"the NCTS token service refused the credentials (HTTP {resp.status})"
            )
        try:
            token = json.loads(payload)["access_token"]
        except (ValueError, KeyError, TypeError) as exc:
            raise FetchFailed("the NCTS token service returned no access token") from exc
        self._token.value = str(token)
        return self._token.value


SCTAU_MODULE = "http://snomed.info/sct/32506021000036107"


def ncts_sources() -> list[NctsSource]:
    return [
        NctsSource(
            id="snomed-ct-au-rf2-snapshot",
            title="SNOMED CT-AU (RF2 snapshot, including AMT)",
            category="SCT_RF2_SNAPSHOT",
            content_item=SCTAU_MODULE,
        ),
        NctsSource(
            id="amt-tsv",
            title="Australian Medicines Terminology (TSV release)",
            category="AMT_TSV",
            content_item="http://amt.info/tsv",
        ),
        NctsSource(
            id="sctau-refset-bundle",
            title="SNOMED CT-AU reference sets (FHIR bundle)",
            category="FHIR_Bundle",
            content_item="https://healthterminologies.gov.au/fhir/Bundle/sctau-refset-bundle",
        ),
        NctsSource(
            id="ncts-fhir-bundle-r4",
            title="NCTS FHIR resource bundle (R4: value sets, code systems, concept maps)",
            category="FHIR_Bundle",
            content_item="https://healthterminologies.gov.au/fhir/Bundle/fhir-resource-bundle-r4",
        ),
        NctsSource(
            id="spia-fhir-bundle-stu3",
            title="RCPA SPIA (FHIR STU3 bundle)",
            category="FHIR_Bundle",
            content_item="https://healthterminologies.gov.au/fhir/Bundle/spia-fhir-bundle-stu3",
            licence=SPIA_LICENCE,
            restrictions=SPIA_RESTRICTIONS,
            licensing_note=f"{SPIA_LICENSING}\n\n{NCTS_LICENSING}",
            notes=(
                "The feed's only SPIA release is the STU3 bundle of 30 November 2019. Current "
                "SPIA releases (such as v20260531) are downloaded from the NCTS website by hand."
            ),
        ),
    ]
