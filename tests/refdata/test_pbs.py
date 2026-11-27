from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from synthetichealthdata.refdata.http import HttpClient, Throttle
from synthetichealthdata.refdata.sources.pbs import COPYRIGHT_URL, SCHEDULE_YEAR_URL, PbsScheduleCsv
from synthetichealthdata.refdata.spec import FetchFailed, LicenceTextUnavailable
from tests.refdata.conftest import FakeTransport, make_zip

COPYRIGHT_PAGE = """<html><body><nav>Home Browse</nav><main><h1>Copyright</h1>
<p>Copyright &copy; The Commonwealth of Australia as presented by the Department of Health,
Disability and Ageing.</p><p>The material contained on this website is copyright material.
It may be reproduced in part for personal use as general reference material only.</p>
<p>Apart from these general uses and the uses permitted under the Copyright Act 1968 (Cth),
all rights are reserved.</p><p>Last updated 6 July 2022</p></main></body></html>"""

YEAR_PAGE = """<a href="https://www.pbs.gov.au/publication/schedule/2026/09/2026-09-01-PBS-API-CSV-files.zip?variant=3">Sep</a>
<a href="/publication/schedule/2026/10/2026-10-01-PBS-API-CSV-files.zip?variant=3&amp;x=1">Oct</a>
<a href="https://www.pbs.gov.au/publication/schedule/2026/10/2026-10-01-XML-V3.zip">xml</a>"""

BUNDLE = make_zip(
    {
        "README.txt": "PBS",
        "tables_as_csv/items.csv": "pbs_code\n13371R\n",
        "tables_as_csv/schedules.csv": "x",
    }
)


def client(t: FakeTransport) -> HttpClient:
    return HttpClient(t, Throttle(state_file=None), sleep=lambda _: None)


def test_licence_text_is_the_copyright_terms_only(transport: FakeTransport) -> None:
    transport.add(COPYRIGHT_URL, COPYRIGHT_PAGE.encode())
    text = PbsScheduleCsv().licence_text(client(transport))
    assert text.text.startswith("Copyright ©")
    assert text.text.endswith("all rights are reserved.")
    assert "Home Browse" not in text.text and "Last updated" not in text.text
    assert text.origin == COPYRIGHT_URL


def test_missing_terms_fail_closed(transport: FakeTransport) -> None:
    transport.add(COPYRIGHT_URL, b"<html>redesigned</html>")
    with pytest.raises(LicenceTextUnavailable):
        PbsScheduleCsv().licence_text(client(transport))


def test_discover_picks_the_newest_bundle(transport: FakeTransport) -> None:
    transport.add(SCHEDULE_YEAR_URL.format(year=2026), YEAR_PAGE.encode())
    [artefact] = PbsScheduleCsv(today=lambda: date(2026, 11, 27)).discover(client(transport))
    assert artefact.version == "2026-10-01"
    assert artefact.url == (
        "https://www.pbs.gov.au/publication/schedule/2026/10/"
        "2026-10-01-PBS-API-CSV-files.zip?variant=3&x=1"
    )


def test_discover_looks_back_a_year_in_january(transport: FakeTransport) -> None:
    transport.add(SCHEDULE_YEAR_URL.format(year=2025), YEAR_PAGE.encode())
    [artefact] = PbsScheduleCsv(today=lambda: date(2026, 1, 2)).discover(client(transport))
    assert artefact.version == "2026-10-01"
    assert transport.urls()[0].endswith("/2026")


def test_discover_without_bundles_fails(transport: FakeTransport) -> None:
    with pytest.raises(FetchFailed):
        PbsScheduleCsv(today=lambda: date(2026, 5, 1)).discover(client(transport))


def test_check_requires_the_api_tables(tmp_path: Path) -> None:
    good = tmp_path / "good.zip"
    good.write_bytes(BUNDLE)
    PbsScheduleCsv().check(good)
    bad = tmp_path / "bad.zip"
    bad.write_bytes(make_zip({"README.txt": "x"}))
    with pytest.raises(ValueError, match=r"items\.csv"):
        PbsScheduleCsv().check(bad)
    junk = tmp_path / "junk.zip"
    junk.write_bytes(b"<html>")
    with pytest.raises(ValueError, match="not a zip"):
        PbsScheduleCsv().check(junk)


@pytest.mark.network
def test_live_pbs_terms_and_bundle_listing() -> None:
    http = HttpClient()
    source = PbsScheduleCsv()
    assert "all rights are reserved" in source.licence_text(http).text
    [artefact] = source.discover(http)
    assert artefact.url.endswith(".zip") or ".zip?" in artefact.url


def test_date_of_supply_takes_the_latest_full_financial_year(transport: FakeTransport) -> None:
    from synthetichealthdata.refdata.sources.pbs import DOS_PAGE, PbsDateOfSupply

    page = """<a href="/statistics/dos-and-dop/files/dos-jul-2024-to-jun-2025-phrmcy-type.csv">a</a>
    <a href="/statistics/dos-and-dop/files/dos-jul-2025-to-jun-2026-phrmcy-type.csv">b</a>
    <a href="/statistics/dos-and-dop/files/dos-jul-2026-to-sep-2026_phrmcy_type.csv">part</a>"""
    transport.add(DOS_PAGE, page.encode())
    files = PbsDateOfSupply().discover(client(transport))
    assert [a.name for a in files] == [
        "dos-jul-2025-to-jun-2026-phrmcy-type.csv",
        "pbs-item-drug-map.csv",
    ]
    assert {a.version for a in files} == {"2025-26"}
