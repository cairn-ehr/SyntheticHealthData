"""LOINC, imported from the release zip a user downloads from loinc.org with their own account.

loinc.org puts its downloads behind a free account and its terms of use, and does not offer
an automated route, so this source imports a file rather than fetching one.

Project policy (the maintainer's decision, 27 November 2026): LOINC content is not distributed
by this project until LOINC's licence is clarified. LOINC codes may be used in synthetic
records: a code without LOINC's names and descriptions is fair use. So an imported release
stays on the user's machine, and a corpus that reproduces its content is local only.
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

from synthetichealthdata.refdata.http import HttpClient
from synthetichealthdata.refdata.spec import AuthKind, Licence, LicenceText, Restrictions, Source

LICENCE_URL = "https://loinc.org/license/"
NOTICE = (
    "This material contains content from LOINC (http://loinc.org). LOINC is copyright © "
    "Regenstrief Institute, Inc. and the Logical Observation Identifiers Names and Codes (LOINC) "
    "Committee and is available at no cost under the license at http://loinc.org/license. "
    "LOINC® is a registered United States trademark of Regenstrief Institute, Inc."
)


class Loinc(Source):
    id = "loinc"
    title = "LOINC (full release, imported from loinc.org)"
    licence = Licence(
        id="loinc-license",
        name="LOINC and RELMA Terms of Use",
        url=LICENCE_URL,
        licensor="Regenstrief Institute, Inc.",
        summary=(
            "Free to use, provided the copyright notice and the terms are kept; some parts carry "
            "third-party copyrights with their own notices. Until the licence is clarified this "
            "project does not redistribute LOINC content (names, descriptions, tables); LOINC "
            "codes in synthetic records are used without it. Read the full terms at loinc.org, "
            "which this tool cannot fetch for you."
        ),
    )
    restrictions = Restrictions(
        redistributable=False,
        commercial_use=True,
        share_alike=False,
        verbatim_text_allowed=False,
        cloud_llm_allowed=True,
        attribution=NOTICE,
    )
    auth = AuthKind.MANUAL_FILE

    def licence_text(self, http: HttpClient) -> LicenceText:
        # loinc.org refuses automated requests, so the fixed notice stands in for the page.
        return LicenceText(
            f"{NOTICE}\n\nThe full terms of use are at {LICENCE_URL} and must be read there.",
            origin="declared",
        )

    def check(self, path: Path) -> None:
        try:
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
        except zipfile.BadZipFile as exc:
            raise ValueError(f"{path.name} is not a zip file") from exc
        if not any(n.endswith("LoincTable/Loinc.csv") for n in names):
            raise ValueError(f"{path.name} has no LoincTable/Loinc.csv; is it the LOINC release?")

    def import_version(self, path: Path) -> str:
        found = re.search(r"(\d+\.\d+)", path.name)
        if found is None:
            raise ValueError(
                f"cannot tell the LOINC version from {path.name!r}; give it with --version"
            )
        return found.group(1)
