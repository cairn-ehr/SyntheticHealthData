from __future__ import annotations

import json
from collections.abc import Callable
from datetime import date
from pathlib import Path

import pytest

from synthetichealthdata.refdata.cli import main
from synthetichealthdata.refdata.ledger import Ledger
from synthetichealthdata.refdata.service import Refdata, WrongMethod
from synthetichealthdata.refdata.sources.loinc import Loinc
from synthetichealthdata.refdata.sources.pbs import COPYRIGHT_URL, SCHEDULE_YEAR_URL, PbsScheduleCsv
from synthetichealthdata.refdata.spec import LicenceNotAccepted, LicenceText
from synthetichealthdata.refdata.store import CacheInsideRepository, Store
from tests.refdata.conftest import FakeTransport, make_zip
from tests.refdata.test_pbs import BUNDLE, COPYRIGHT_PAGE, YEAR_PAGE

BUNDLE_URL = (
    "https://www.pbs.gov.au/publication/schedule/2026/10/"
    "2026-10-01-PBS-API-CSV-files.zip?variant=3&x=1"
)
Make = Callable[..., tuple[Refdata, list[str]]]


@pytest.fixture
def pbs_site(transport: FakeTransport) -> FakeTransport:
    transport.add(COPYRIGHT_URL, COPYRIGHT_PAGE.encode())
    transport.add(SCHEDULE_YEAR_URL.format(year=2026), YEAR_PAGE.encode())
    transport.add(BUNDLE_URL, BUNDLE)
    return transport


def pbs_only() -> dict[str, PbsScheduleCsv]:
    return {"pbs-schedule-csv": PbsScheduleCsv(today=lambda: date(2026, 11, 27))}


def test_nothing_is_downloaded_before_acceptance(
    make_refdata: Make, pbs_site: FakeTransport
) -> None:
    rd, _ = make_refdata(sources=pbs_only())
    with pytest.raises(LicenceNotAccepted, match="have not been accepted"):
        rd.fetch("pbs-schedule-csv")
    assert pbs_site.urls() == [COPYRIGHT_URL]


def test_flag_must_name_the_source(make_refdata: Make, pbs_site: FakeTransport) -> None:
    rd, _ = make_refdata(sources=pbs_only())
    with pytest.raises(LicenceNotAccepted, match="does not name"):
        rd.fetch("pbs-schedule-csv", accept_licence="yes")


def test_interactive_acceptance_requires_typing_the_source_id(
    make_refdata: Make, pbs_site: FakeTransport
) -> None:
    rd, said = make_refdata(answers=["y"], sources=pbs_only())
    with pytest.raises(LicenceNotAccepted, match="were not accepted"):
        rd.accept("pbs-schedule-csv")
    shown = "\n".join(said)
    assert "personal use as general reference material only" in shown
    assert "may be published to others:            NO" in shown
    rd, _ = make_refdata(answers=["pbs-schedule-csv"], sources=pbs_only())
    acc = rd.accept("pbs-schedule-csv")
    assert acc.via == "interactive"


def test_fetch_commits_a_release_with_manifest_then_reuses_it(
    make_refdata: Make, pbs_site: FakeTransport, home: Path
) -> None:
    rd, _ = make_refdata(sources=pbs_only())
    first = rd.fetch("pbs-schedule-csv", accept_licence="pbs-schedule-csv")
    assert first.downloaded and first.release.version == "2026-10-01"
    assert first.release.path.parent.parent == home.resolve()
    manifest = json.loads((first.release.path / "manifest.json").read_text())
    assert manifest["licence_id"] == "pbs-website-copyright"
    assert manifest["files"][0]["url"] == BUNDLE_URL
    second = rd.fetch("pbs-schedule-csv")
    assert not second.downloaded
    assert pbs_site.urls().count(BUNDLE_URL) == 1


def test_changed_terms_need_accepting_again(make_refdata: Make, pbs_site: FakeTransport) -> None:
    rd, _ = make_refdata(sources=pbs_only())
    rd.fetch("pbs-schedule-csv", accept_licence="pbs-schedule-csv")
    pbs_site.add(
        COPYRIGHT_URL,
        COPYRIGHT_PAGE.replace("personal use", "personal and research use").encode(),
    )
    rd, _ = make_refdata(sources=pbs_only())
    with pytest.raises(LicenceNotAccepted, match="have changed"):
        rd.fetch("pbs-schedule-csv")


def test_whitespace_alone_does_not_change_the_terms() -> None:
    assert LicenceText("a  b\n c", "x").sha256 == LicenceText("a b c", "y").sha256


def test_withdrawal_blocks_further_fetches(make_refdata: Make, pbs_site: FakeTransport) -> None:
    rd, _ = make_refdata(sources=pbs_only())
    rd.accept("pbs-schedule-csv", accept_licence="pbs-schedule-csv", interactive=False)
    assert rd.withdraw("pbs-schedule-csv")
    with pytest.raises(LicenceNotAccepted):
        rd.fetch("pbs-schedule-csv")


def test_loinc_is_imported_not_fetched(make_refdata: Make, tmp_path: Path) -> None:
    rd, _ = make_refdata(sources={"loinc": Loinc()})
    with pytest.raises(WrongMethod):
        rd.fetch("loinc", accept_licence="loinc")
    release_zip = tmp_path / "Loinc_2.81.zip"
    release_zip.write_bytes(make_zip({"LoincTable/Loinc.csv": "LOINC_NUM\n2823-3\n"}))
    with pytest.raises(LicenceNotAccepted):
        rd.import_file("loinc", release_zip)
    out = rd.import_file("loinc", release_zip, accept_licence="loinc")
    assert out.release.version == "2.81"
    assert (out.release.path / "Loinc_2.81.zip").exists()
    assert out.release.restrictions["redistributable"] is False


def test_cache_refuses_to_live_inside_a_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "repo" / ".git").mkdir(parents=True)
    monkeypatch.delenv("SHD_REFDATA_ALLOW_IN_REPO", raising=False)
    with pytest.raises(CacheInsideRepository):
        Store(tmp_path / "repo" / "cache")
    monkeypatch.setenv("SHD_REFDATA_ALLOW_IN_REPO", "1")
    Store(tmp_path / "repo" / "cache")


def test_ledger_survives_reload(home: Path) -> None:
    source = PbsScheduleCsv()
    text = LicenceText("terms", "declared")
    Ledger(home / "acceptances.json").record(source, text, via="flag")
    assert Ledger(home / "acceptances.json").is_current(source, text)
    assert not Ledger(home / "acceptances.json").is_current(source, LicenceText("new terms", "x"))


def test_cli_list_and_where(home: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["list"]) == 0
    listed = capsys.readouterr().out
    for sid in ("pbs-schedule-csv", "snomed-ct-au-rf2-snapshot", "amt-tsv", "loinc"):
        assert sid in listed
    assert main(["where"]) == 0
    assert capsys.readouterr().out.strip() == str(home.resolve())


def test_cli_reports_errors_with_exit_codes(home: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["fetch", "no-such-source"]) == 2
    assert "no source 'no-such-source'" in capsys.readouterr().err
