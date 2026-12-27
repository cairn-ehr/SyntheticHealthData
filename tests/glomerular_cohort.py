"""The adults with IgA nephropathy or ANCA-associated vasculitis whom the tests of issue 120, steps
D1 and D2, look at: 2,400 adults at 1,000 times the published rates, drawn once for all of those
test files."""

from __future__ import annotations

from datetime import date, timedelta
from functools import cache

from synthetichealthdata.cohort import vasculitis
from synthetichealthdata.cohort.glomerular import Course
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord, Result
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec

SPEC = CohortSpec(seed=1, patients=2400, child_share=0.0, glomerular_disease=1000)
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
Drawn = dict[int, tuple[PatientRecord, Baseline]]
Found = dict[int, tuple[PatientRecord, Baseline, Course]]
Anca = dict[int, tuple[PatientRecord, Baseline, vasculitis.Course]]


@cache
def everyone() -> Drawn:
    return {i: draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1)}


@cache
def found() -> Found:
    """Those with IgA nephropathy, with its course."""
    drawn = everyone().items()
    return {i: (r, b, b.glomerular) for i, (r, b) in drawn if isinstance(b.glomerular, Course)}


@cache
def anca() -> Anca:
    """Those with ANCA-associated vasculitis, with its course."""
    return {
        i: (r, b, b.glomerular)
        for i, (r, b) in everyone().items()
        if isinstance(b.glomerular, vasculitis.Course)
    }


def end_of(record: PatientRecord) -> date:
    return record.person.death_date or SPEC.as_of


def results(record: PatientRecord, analyte: str) -> list[tuple[Episode, Result]]:
    return [
        (e, r) for e in record.episodes for p in e.panels for r in p.results if r.analyte == analyte
    ]


def near(count: int, of: int, share: float) -> bool:
    """Whether `count` of `of` is within four standard errors of `share`."""
    return abs(count / of - share) < 4 * (share * (1 - share) / of) ** 0.5


def document(record: PatientRecord, ending: str) -> Document | None:
    """The document whose id ends so, such as "-NOTE-GN1"."""
    return next((d for d in record.documents if d.id.endswith(ending)), None)
