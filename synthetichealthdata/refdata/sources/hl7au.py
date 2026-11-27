"""HL7 Australia's synthetic FHIR test data (AU Core, AU Base, AU Patient Summary, eRequesting)."""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

from synthetichealthdata.refdata.http import HttpClient
from synthetichealthdata.refdata.spec import (
    Artefact,
    AuthKind,
    FetchFailed,
    Licence,
    LicenceText,
    Restrictions,
    Source,
)

REPO = "hl7au/au-fhir-test-data"
HEAD_URL = f"https://api.github.com/repos/{REPO}/commits/HEAD"
ARCHIVE_URL = "https://codeload.github.com/" + REPO + "/zip/{sha}"


class Hl7AuFhirTestData(Source):
    id = "hl7au-fhir-test-data"
    title = "HL7 AU FHIR test data (au-fhir-test-data)"
    licence = Licence(
        id="cc0-1.0",
        name="Creative Commons Zero v1.0 Universal",
        url="https://creativecommons.org/publicdomain/zero/1.0/",
        licensor="HL7 Australia",
        summary="Public domain dedication: no conditions on use or redistribution.",
    )
    restrictions = Restrictions(
        redistributable=True,
        commercial_use=True,
        share_alike=False,
        verbatim_text_allowed=True,
        cloud_llm_allowed=True,
        attribution="",
    )
    auth = AuthKind.NONE
    notes = (
        "Conformance fixtures. Some resources may carry SNOMED CT-AU or AMT codes; those codes "
        "remain under their own licences."
    )

    def licence_text(self, http: HttpClient) -> LicenceText:
        return LicenceText(
            f"{REPO} is dedicated to the public domain under CC0 1.0 Universal "
            "(https://creativecommons.org/publicdomain/zero/1.0/legalcode).",
            origin="declared",
        )

    def discover(self, http: HttpClient) -> list[Artefact]:
        http.limit("api.github.com", 1.0)
        sha = http.get_text(HEAD_URL, {"Accept": "application/vnd.github.sha"}).strip()
        if not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise FetchFailed(f"GitHub did not return a commit for {REPO}")
        return [
            Artefact(
                name=f"au-fhir-test-data-{sha[:12]}.zip",
                url=ARCHIVE_URL.format(sha=sha),
                version=sha[:12],
            )
        ]

    def check(self, path: Path) -> None:
        try:
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
        except zipfile.BadZipFile as exc:
            raise ValueError(f"{path.name} is not a zip file") from exc
        if not any(n.endswith(".json") for n in names):
            raise ValueError(f"{path.name} holds no FHIR JSON")
