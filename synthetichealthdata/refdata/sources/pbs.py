"""The PBS Schedule, as the monthly "PBS API CSV files" bundle from pbs.gov.au.

The bundle holds every table of the PBS API (items, restrictions, prescribing texts, AMT
mappings, ...) as CSV, about 5 MB zipped. It is published for each monthly schedule, so one
download replaces hundreds of calls to the public API, which allows one request per 20 seconds
shared by all users. The XML and text extracts it replaces were discontinued in May 2026.
"""

from __future__ import annotations

import html
import re
import zipfile
from collections.abc import Callable
from datetime import date
from pathlib import Path

from synthetichealthdata.refdata.http import HttpClient
from synthetichealthdata.refdata.spec import (
    Artefact,
    AuthKind,
    FetchFailed,
    Licence,
    LicenceText,
    LicenceTextUnavailable,
    Restrictions,
    Source,
)

SITE = "https://www.pbs.gov.au"
COPYRIGHT_URL = f"{SITE}/general/copyright"
SCHEDULE_YEAR_URL = SITE + "/publication/schedule/{year}"
BUNDLE_LINK = re.compile(
    r"""href=["']((?:https://www\.pbs\.gov\.au)?/publication/schedule/\d{4}/\d{2}/"""
    r"""(\d{4}-\d{2}-\d{2})-PBS-API-CSV-files\.zip[^"']*)["']""",
    re.IGNORECASE,
)
COPYRIGHT_TERMS = re.compile(r"(Copyright\s*©.*?all rights are reserved\.)", re.I | re.S)
REQUIRED_TABLES = ("tables_as_csv/items.csv", "tables_as_csv/schedules.csv")


def strip_tags(page: str) -> str:
    page = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", page)
    return html.unescape(re.sub(r"<[^>]+>", " ", page))


class PbsScheduleCsv(Source):
    id = "pbs-schedule-csv"
    title = "PBS Schedule (monthly PBS API CSV files)"
    licence = Licence(
        id="pbs-website-copyright",
        name="PBS website copyright notice, © Commonwealth of Australia",
        url=COPYRIGHT_URL,
        licensor="Department of Health, Disability and Ageing",
        summary=(
            "Reproduction for personal use as general reference material only, with the "
            "copyright and disclaimer notices kept; all other rights reserved. No open licence "
            "for the schedule data was found, so neither the bundle nor tables derived from it "
            "may be published."
        ),
    )
    restrictions = Restrictions(
        redistributable=False,
        commercial_use=False,
        share_alike=False,
        verbatim_text_allowed=False,
        cloud_llm_allowed=False,
        attribution="PBS Schedule data © Commonwealth of Australia",
    )
    auth = AuthKind.NONE

    def __init__(self, today: Callable[[], date] = date.today) -> None:
        self.today = today

    def licence_text(self, http: HttpClient) -> LicenceText:
        http.limit("www.pbs.gov.au", 2.0)
        found = COPYRIGHT_TERMS.search(strip_tags(http.get_text(COPYRIGHT_URL)))
        if found is None:
            raise LicenceTextUnavailable(
                f"could not find the copyright terms on {COPYRIGHT_URL}; read them there "
                "before going on"
            )
        return LicenceText(found.group(1), origin=COPYRIGHT_URL)

    def discover(self, http: HttpClient) -> list[Artefact]:
        http.limit("www.pbs.gov.au", 2.0)
        year = self.today().year
        bundles: dict[str, str] = {}
        for y in (year, year - 1):
            try:
                page = http.get_text(SCHEDULE_YEAR_URL.format(year=y))
            except FetchFailed:
                continue
            for href, schedule_date in BUNDLE_LINK.findall(page):
                href = html.unescape(href)
                bundles.setdefault(schedule_date, href if href.startswith("http") else SITE + href)
            if bundles:
                break
        if not bundles:
            raise FetchFailed("no PBS API CSV bundle is listed on the PBS schedule pages")
        latest = max(bundles)
        return [
            Artefact(name=f"{latest}-PBS-API-CSV-files.zip", url=bundles[latest], version=latest)
        ]

    def check(self, path: Path) -> None:
        try:
            with zipfile.ZipFile(path) as z:
                names = set(z.namelist())
        except zipfile.BadZipFile as exc:
            raise ValueError(f"{path.name} is not a zip file") from exc
        missing = [t for t in REQUIRED_TABLES if t not in names]
        if missing:
            raise ValueError(f"{path.name} lacks {', '.join(missing)}")


DOS_PAGE = f"{SITE}/statistics/dos-and-dop/dos-and-dop"
DOS_YEAR = re.compile(r"files/dos-jul-(\d{4})-to-jun-(\d{4})-phrmcy-type\.csv", re.IGNORECASE)
DOS_MAP = "pbs-item-drug-map.csv"


class PbsDateOfSupply(PbsScheduleCsv):
    """PBS and RPBS Date of Supply data: prescriptions supplied, by item code and month.

    One full financial year (about 35 MB of CSV) and the item-to-drug map with ATC5 codes.
    Used to calibrate which drug of a class the synthetic cohort is prescribed.
    """

    id = "pbs-date-of-supply"
    title = "PBS Date of Supply data (prescriptions by item, latest full financial year)"

    def discover(self, http: HttpClient) -> list[Artefact]:
        http.limit("www.pbs.gov.au", 2.0)
        page = http.get_text(DOS_PAGE)
        years = sorted(
            {(int(a), int(b)) for a, b in DOS_YEAR.findall(page) if int(b) == int(a) + 1}
        )
        if not years:
            raise FetchFailed(
                "no full-year Date of Supply file is listed on the PBS statistics page"
            )
        start, end = years[-1]
        name = f"dos-jul-{start}-to-jun-{end}-phrmcy-type.csv"
        version = f"{start}-{end % 100:02d}"
        base = f"{SITE}/statistics/dos-and-dop/files"
        return [
            Artefact(name=name, url=f"{base}/{name}", version=version),
            Artefact(name=DOS_MAP, url=f"{base}/{DOS_MAP}", version=version),
        ]

    def check(self, path: Path) -> None:
        with path.open("r", encoding="utf-8-sig", errors="replace") as f:
            header = f.readline()
        wanted = ("ITEM_CODE", "PRESCRIPTIONS") if path.name != DOS_MAP else ("ITEM_CODE", "ATC5")
        if not all(w in header for w in wanted):
            raise ValueError(f"{path.name} does not look like PBS Date of Supply data")
