"""The ward's discharge summary to the GP (children's admissions, 4d): the readers that
skip a summary without an admission, and the hospital the emergency department names."""

from __future__ import annotations

from dataclasses import replace

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.ed_visits import childrens_hospital
from synthetichealthdata.cohort.spec import stream
from tests.test_ed_routes import SPEC, drawn  # noqa: F401
from tests.test_ed_summaries import (
    _with_emergency_summary,
)
from tests.test_ed_summaries import (
    test_hospital_observations_skip_an_emergency_summary as _obs_reader,
)
from tests.test_ed_summaries import (
    test_no_chest_xray_follows_an_emergency_summary as _xray_reader,
)

ED = childdata.ed()


def _ward_facts(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """Make the helper's summary carry `ward` facts instead of `emergency` ones."""
    real = _with_emergency_summary

    def ward():  # type: ignore[no-untyped-def]
        record, with_ed, summary = real()
        summary = replace(summary, facts={"ward": {"presentation": "pneumonia"}})
        docs = tuple(summary if d.id == summary.id else d for d in with_ed.documents)
        return record, replace(with_ed, documents=docs), summary

    monkeypatch.setattr("tests.test_ed_summaries._with_emergency_summary", ward)


def test_hospital_observations_skip_a_ward_summary(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    _ward_facts(monkeypatch)
    _obs_reader()


def test_no_chest_xray_follows_a_ward_summary(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    _ward_facts(monkeypatch)
    _xray_reader()


def test_childrens_hospital_is_the_first_draw_of_the_ed_stream(drawn) -> None:  # type: ignore[no-untyped-def]  # noqa: F811
    for s in range(50):
        first = stream(s, "child", 0, "ed").random() < ED["visit"]["childrens_hospital"]
        assert childrens_hospital(stream(s, "child", 0, "ed"), ED) is first
    seen = set()
    for r, visits in drawn:
        if not visits:
            continue
        said = childrens_hospital(stream(SPEC.seed, "test", r.person.id, "ed"), ED)
        assert all(("Children's" in v.hospital) == said for v in visits)
        seen.add(said)
    assert seen
