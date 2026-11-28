"""Australian Bureau of Statistics data cubes, used to calibrate the synthetic cohort.

ABS website material is CC BY 4.0, so these tables, and numbers derived from them, may be
published with attribution.
"""

from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from synthetichealthdata.refdata.http import HttpClient
from synthetichealthdata.refdata.sources.pbs import strip_tags
from synthetichealthdata.refdata.spec import (
    Artefact,
    AuthKind,
    Licence,
    LicenceText,
    LicenceTextUnavailable,
    Restrictions,
    Source,
)

SITE = "https://www.abs.gov.au"
COPYRIGHT_URL = f"{SITE}/website-privacy-copyright-and-disclaimer"
TERMS = re.compile(r"(All material presented on this website is provided under a .*?licence)")

ABS_LICENCE = Licence(
    id="cc-by-4.0-abs",
    name="Creative Commons Attribution 4.0 International (ABS website material)",
    url=COPYRIGHT_URL,
    licensor="Australian Bureau of Statistics",
    summary=(
        "Free to use, share and adapt, including commercially, with attribution to the ABS. "
        "Logos, trade marks, microdata and third-party content are excluded."
    ),
)
ABS_RESTRICTIONS = Restrictions(
    redistributable=True,
    commercial_use=True,
    share_alike=False,
    verbatim_text_allowed=True,
    cloud_llm_allowed=True,
    attribution="Source: Australian Bureau of Statistics, licensed under CC BY 4.0",
)


@dataclass
class AbsDataCube(Source):
    """Named data cubes (xlsx) of one ABS release."""

    id: str
    title: str
    release_url: str
    """The release page: the cubes sit beside it."""
    version: str
    cubes: tuple[str, ...]
    licence: Licence = ABS_LICENCE
    restrictions: Restrictions = ABS_RESTRICTIONS
    auth: AuthKind = AuthKind.NONE
    notes: str = field(default="")

    def licence_text(self, http: HttpClient) -> LicenceText:
        http.limit("www.abs.gov.au", 1.0)
        found = TERMS.search(" ".join(strip_tags(http.get_text(COPYRIGHT_URL)).split()))
        if found is None:
            raise LicenceTextUnavailable(
                f"could not find the licence terms on {COPYRIGHT_URL}; read them there first"
            )
        return LicenceText(found.group(1), origin=COPYRIGHT_URL)

    def discover(self, http: HttpClient) -> list[Artefact]:
        return [
            Artefact(name=cube, url=f"{self.release_url}/{cube}", version=self.version)
            for cube in self.cubes
        ]

    def check(self, path: Path) -> None:
        if not zipfile.is_zipfile(path):  # an xlsx file is a zip
            raise ValueError(f"{path.name} is not an Excel workbook")


DATA_API = "https://data.api.abs.gov.au/rest/data"


@dataclass
class AbsDataApiTable(AbsDataCube):
    """One table of the ABS Data API, as CSV. `cubes` holds one name, the file's; `query`
    is the dataflow and key after /rest/data/."""

    query: str = ""

    def discover(self, http: HttpClient) -> list[Artefact]:
        url = f"{DATA_API}/{self.query}?detail=dataonly&format=csv"
        return [Artefact(name=self.cubes[0], url=url, version=self.version)]

    def check(self, path: Path) -> None:
        with path.open(encoding="utf-8") as f:
            header = f.readline().strip().split(",")
        if not {"REGION", "STATE", "OBS_VALUE"} <= set(header):
            raise ValueError(f"{path.name} is not the ABS table expected: columns {header}")


def abs_sources() -> list[AbsDataCube]:
    base = f"{SITE}/statistics/health/health-conditions-and-risks"
    return [
        AbsDataCube(
            id="abs-nhs-2022",
            title="ABS National Health Survey 2022 (long-term conditions by age and sex)",
            release_url=f"{base}/national-health-survey/2022",
            version="2022",
            cubes=("NHSDC03.xlsx",),
        ),
        AbsDataCube(
            id="abs-nhms-2022-24",
            title="ABS National Health Measures Survey 2022-24 (biomarkers by age and sex)",
            release_url=f"{base}/national-health-measures-survey/2022-24",
            version="2022-24",
            cubes=("NHMSDC03.xlsx",),
        ),
        AbsDataApiTable(
            id="abs-census-2021-poa",
            title="ABS Census 2021, people by postal area (table G01, persons)",
            release_url=f"{DATA_API}/C21_G01_POA",
            version="2021",
            cubes=("C21_G01_POA_persons.csv",),
            query="C21_G01_POA/3.P_1..POA.",
        ),
    ]
