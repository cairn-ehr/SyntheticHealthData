"""ANCA-associated vasculitis found in an adult's history: its course, and the patient's kidneys on
any day of it (issue 120, step D2).

The patient has been unwell for weeks when the first tests show kidneys that are failing fast. The
GP sees the result the next working day and sends them to hospital then; a biopsy, corticosteroids
and rituximab follow, and the kidneys recover in part over three months. This module holds the
`Course` and the pure functions that turn it into the usual values of a day (`usual`), which every
collection is measured from. `vasculitis_course` draws and plays the course, `vasculitis_notes` and
`vasculitis_summary` write its documents.

The design, with the maintainer's rulings, is
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md; the values are in
data/glomerular.toml, `[anca]`.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
from typing import TYPE_CHECKING

from synthetichealthdata.cohort.equations import creatinine_for, egfr_ckd_epi

if TYPE_CHECKING:  # physiology.py holds a Course, so it is only needed for the type
    from synthetichealthdata.cohort.physiology import Baseline


@dataclass(frozen=True)
class Course:
    """ANCA-associated vasculitis found in the history: its days, and what the documents state.

    Everything down to `crescents` is drawn at the start (`vasculitis_course.begun`), whether or
    not the history lasts that long. The last three fields depend on the record and on results, and
    are filled when the course is played (`vasculitis_course.played`).
    """

    start: date
    """The first day of the history: the patient's own eGFR is counted down from it."""
    sex: str
    age: int
    """On `first`: with `sex`, what turns an eGFR into a creatinine and back."""
    first: date
    """The first visit: unwell for weeks, cause not clear."""
    weeks: int
    """How long the patient has felt unwell by then."""
    weight_loss: int
    """kg."""
    nose: bool
    """Blood-stained crusts from the nose."""
    cough: bool
    rash: bool
    """A purpuric rash on the legs."""
    collected: date
    """The first tests. The creatinine is raised from this day on."""
    urine: date
    """The day the microscopy and culture of the urine are reported."""
    admitted: date
    """The visit about the creatinine, and the admission the same day."""
    serology: date
    """The day the antibodies are reported: the patient is in hospital by then."""
    antibody: str
    """The antibody that is raised: `anti_mpo` or `anti_pr3`, the analyte's key."""
    titre: float
    """IU/mL."""
    discharged: date
    rituximab: date
    """The first dose, in hospital."""
    review: date
    """The GP's visit after the discharge: the disease goes on the problem list."""
    tests: tuple[date, ...]
    """EUC, FBC and CRP after the discharge: every two weeks, then every month."""
    letters: tuple[date, date]
    """The nephrologist's: six to eight weeks after the discharge, and at six months."""
    kidney_review: date
    """The GP's visit 90 days or more after the admission: kidney disease that has lasted goes on
    record. Moved past a day with a result still to come when the course is played."""
    times: float
    """The creatinine from the first tests to the discharge, as a multiple of the patient's own."""
    out: float
    """That multiple at the discharge."""
    leaves_with: float
    """The usual creatinine on the day of the discharge, umol/L: what the summary states."""
    settled: float
    """The multiple once the kidneys have settled, `settles_days` after the discharge: between 1
    and `out`."""
    settles_days: int
    haemoglobin: float
    """The usual haemoglobin during the illness, before what kidney function takes from it."""
    crp: float
    """The usual CRP during the illness, mg/L."""
    red_cells: int
    """x10^6/L, in the first urine."""
    glomeruli: int
    """How many the kidney biopsy has."""
    crescents: int
    """How many of them have crescents."""
    stopped: tuple[str, ...] = ()
    """The medicines withheld or ceased at the admission."""
    back: tuple[str, ...] = ()
    """Those of them restarted at the nephrologist's first letter."""
    stage: tuple[str, str] | None = None
    """KDIGO's stage and albuminuria category ("G3b", "A1") where the kidney review recorded
    chronic kidney disease; None before it, and where the kidneys recovered."""


def multiple(course: Course, day: date) -> float:
    """The creatinine of `day` as a multiple of what the patient's own kidneys would give.

    1 before the first tests: the kidneys fail within days, so an earlier result does not show it
    (a simplification, stated in the design's "As built: D2"). `times` until the discharge. From
    the discharge a straight line from `out` to `settled`, reached after `settles_days`: the loss
    that lasts.
    """
    if day < course.collected:
        return 1.0
    if day < course.discharged:
        return course.times
    done = min(1.0, (day - course.discharged).days / course.settles_days)
    return course.out + (course.settled - course.out) * done


def egfr(course: Course, own: float, day: date) -> float:
    """The usual eGFR on `day` of a patient whose own kidneys would give `own`."""
    creatinine = multiple(course, day) * creatinine_for(own, course.age, course.sex)
    return egfr_ckd_epi(creatinine, course.age, course.sex)


def usual(baseline: Baseline, day: date) -> Baseline:
    """The patient's usual values on `day`, with what the illness does to them from the first tests
    on: the eGFR, the haemoglobin and the CRP. `baseline` itself before that, and for a patient
    without the disease.

    The eGFR returned is that of the day, with no further fall a year: `physiology.measure`
    subtracts the fall since the start of the history, which is counted here already.
    """
    course = baseline.glomerular
    if not isinstance(course, Course) or day < course.collected:
        return baseline
    years = (day - course.start).days / 365.25
    own = baseline.egfr - baseline.egfr_decline * years
    # The haemoglobin stays low in hospital and comes back as the kidneys settle. The CRP falls
    # with treatment: from the discharge it is the patient's own again.
    back = min(1.0, max(0.0, (day - course.discharged).days / course.settles_days))
    haemoglobin = course.haemoglobin + (baseline.haemoglobin - course.haemoglobin) * back
    extras = baseline.extras
    if extras is not None and day < course.discharged:
        extras = replace(extras, crp=course.crp)
    return replace(
        baseline,
        egfr=egfr(course, own, day),
        egfr_decline=0.0,
        haemoglobin=haemoglobin,
        extras=extras,
    )
