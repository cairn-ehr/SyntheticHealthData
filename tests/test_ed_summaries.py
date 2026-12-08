"""Emergency department discharge summaries for children: the adult readers skip them."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.reports import further_reports
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters, stream

SPEC = CohortSpec(seed=2, patients=200, child_share=0.0)
ZONE = ZoneInfo("Australia/Sydney")
HISTORY_START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))


def _with_emergency_summary() -> tuple[PatientRecord, PatientRecord, Document]:
    """An adult record with a pneumonia admission, and the same record with an emergency
    department summary (facts have "emergency", no "admission") added to its documents."""
    for i in range(1, SPEC.patients + 1):
        record = draw_patient(SPEC, i)[0]
        if any(a.reason == "pneumonia" for a in record.admissions):
            break
    else:
        raise AssertionError("no adult with a pneumonia admission in the sample")
    summary = next(d for d in record.documents if d.kind == "discharge_summary")
    emergency = replace(
        summary,
        id=summary.id + "-ed",
        facts={"emergency": {"presentation": "pneumonia"}},
    )
    return record, replace(record, documents=(*record.documents, emergency)), emergency


def test_hospital_observations_skip_an_emergency_summary() -> None:
    from synthetichealthdata.cohort.visits import visits

    plain, with_ed, emergency = _with_emergency_summary()

    def run(record: PatientRecord) -> PatientRecord:
        return visits(
            stream(SPEC.seed, "visits", record.person.id),
            record,
            (),
            50,
            ZONE,
            HISTORY_START,
            SPEC.as_of,
            parameters()["encounters"],
            parameters()["blood_pressure"],
        )

    assert not [o for o in run(with_ed).observations if o.document_id == emergency.id]
    assert run(with_ed).observations == run(plain).observations


def test_no_chest_xray_follows_an_emergency_summary() -> None:
    plain, with_ed, _ = _with_emergency_summary()

    def run(record: PatientRecord) -> tuple[Document, ...]:
        return further_reports(
            record,
            stream(SPEC.seed, "reports", record.person.id),
            ZONE,
            HISTORY_START,
            SPEC.as_of,
            3,
            parameters()["reports"],
        )

    # The emergency summary draws nothing, so the films are exactly what they were.
    assert run(with_ed) == run(plain)
