"""Which results outside their interval a GP repeats at a new atrial fibrillation (issue 20).

Ruled 2027-01-01: only a clear abnormality. A result counts as one where it lies further beyond its
limit than the variation from day to day within one healthy person explains: then the person's usual
value is outside the interval too, with about 95% confidence. Known kidney disease explains a
creatinine, urea and eGFR, which its own routine tests follow. The values and their sources are in
cohort.toml, `[onset.atrial_fibrillation.repeat]`.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date

from synthetichealthdata.cohort.model import PatientRecord, Result
from synthetichealthdata.cohort.spec import parameters

KIDNEY = frozenset({"creatinine", "urea", "egfr"})
"""The results that known kidney disease explains."""


def variation() -> dict[str, float]:
    """The variation within one person of each test, in percent of its value."""
    return dict(parameters()["onset"]["atrial_fibrillation"]["repeat"]["variation"])


def kidney_disease(record: PatientRecord, day: date) -> bool:
    """Whether chronic kidney disease is known on `day`."""
    return any(c.active_on(day) for c in record.conditions if c.concept == "ckd")


def _clear(r: Result) -> bool:
    """Whether a flagged result is a clear abnormality. Every eGFR below 60 is one: the kidney
    handbook's threshold, and the only one the laboratory flags it at."""
    if r.analyte == "egfr":
        return True
    cfg = parameters()["onset"]["atrial_fibrillation"]["repeat"]
    margin: float = cfg["beyond"] * variation()[r.analyte] / 100
    if r.flag.startswith("H"):
        assert r.reference_high is not None
        return r.value > r.reference_high * (1 + margin)
    assert r.reference_low is not None
    below = r.value < r.reference_low * (1 - margin)
    return below and r.analyte not in set(cfg["never_low"])


def sorted_out(
    results: Iterable[Result], explained: bool
) -> tuple[list[Result], list[Result], list[Result]]:
    """The results outside their interval: those to repeat, the minor ones, and those explained by
    known kidney disease, where `explained`. Each list in the order given."""
    repeat: list[Result] = []
    minor: list[Result] = []
    known: list[Result] = []
    for r in results:
        if r.flag == "N":
            continue
        ours = explained and r.analyte in KIDNEY
        (known if ours else repeat if _clear(r) else minor).append(r)
    return repeat, minor, known
