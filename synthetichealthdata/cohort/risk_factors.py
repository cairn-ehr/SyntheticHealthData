"""An adult's smoking: who smokes, what the practice has on record, and what the review says.

The design is docs/superpowers/specs/2026-12-25-adult-risk-factors-design.md; this is step S1.
Smoking is drawn after the conditions and given them (`smoking`), so it moves no other draw: by
Bayes' rule, a status is as likely as its share at the patient's age and sex, times how likely
that status makes the conditions the patient has and has not. The figures are [risk_factors] in
`data/cohort.toml`, and of `data/remote.toml` for an Aboriginal or Torres Strait Islander adult
of a remote community.

Some smokers take a medicine to stop (`with_course`): a course is added before the documents
are written, so that the lists of the time have it, and nothing else in the generator reads its
class. Advice is on record at only some reviews (`advised`).

`recorded` runs last, on the finished record: the practice has asked most patients, at one
visit in person, and the yearly review states what was on record that day. What it does not
know is in no file.
"""

from __future__ import annotations

import random
from bisect import bisect_right
from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta
from typing import Any

from synthetichealthdata.cohort.condition_notes import _medicine
from synthetichealthdata.cohort.model import Document, MedicationEntry, PatientRecord, RiskFactor
from synthetichealthdata.cohort.prevalence import prevalence
from synthetichealthdata.cohort.rendering import _day
from synthetichealthdata.cohort.spec import _pick, parameters, remote_parameters
from synthetichealthdata.cohort.workdays import working_day

STATUSES = ("current", "former", "never")
WORDS = {"current": "current smoker", "former": "ex-smoker", "never": "never smoked"}
"""How a note states each status."""

NOT_RECORDED = "not recorded"
ADVICE = "Smoking: advised to stop, Quitline offered."
"""The plan of a review that records advice, of a patient on record as a current smoker: some
reviews, not every one (ruled 2026-12-25)."""

QUITTING = "smoking_cessation"
"""The class of a medicine to stop smoking."""
COMPLETED, NOT_COMPLETED = "course completed", "course not completed"

REPEATED_FOR = timedelta(days=730)
"""How long before the last visit in person a status may have been recorded: a review repeats
only one of the last two years."""


def _shares(age: int, sex: str, remote: bool) -> list[float]:
    """The share of each of STATUSES at this age and sex, in no particular total. The national
    table has age and sex apart: a sex's share over everyone's is applied at every age."""
    cfg = (remote_parameters() if remote else parameters())["risk_factors"]["smoking"]
    band = max(0, bisect_right(cfg["ages"], age) - 1)
    shares = [float(cfg[s][band]) for s in STATUSES]
    if by_sex := cfg.get("by_sex"):
        shares = [
            x * by_sex[sex][s] / by_sex["all"][s] for x, s in zip(shares, STATUSES, strict=True)
        ]
    total = sum(shares)
    return [x / total for x in shares]


def smoking(
    rng: random.Random, age: int, sex: str, has: dict[str, bool], own: dict[str, Any] | None
) -> str:
    """Whether the patient smokes, has smoked or never did: one draw. `has` and `own` are their
    conditions and their community's rates (`people._draw_self`, `remote.rates`).

    Each condition's prevalence is split over the statuses by its published ratios, so that it
    comes out the same over all of them. The conditions are taken as independent of each other
    among people of one status, an approximation."""
    shares = _shares(age, sex, own is not None)
    weights = list(shares)
    for concept, ratio in parameters()["risk_factors"]["smoking"]["times_never"].items():
        times = [float(ratio.get(s, 1.0)) for s in STATUSES]
        mean = sum(x * t for x, t in zip(shares, times, strict=True))
        among_never = prevalence(concept, sex, age, own) / mean
        for i, t in enumerate(times):
            likely = min(among_never * t, 0.95)
            weights[i] *= likely if has.get(concept) else 1 - likely
    at = rng.random() * sum(weights)
    for status, weight in zip(STATUSES, weights, strict=True):
        at -= weight
        if at < 0:
            return status
    return STATUSES[-1]


def _quitting(own: dict[str, Any] | None) -> dict[str, Any]:
    """[risk_factors.quitting], with a remote community's own figures in it."""
    cfg: dict[str, Any] = parameters()["risk_factors"]["quitting"]
    return cfg if own is None else cfg | remote_parameters()["risk_factors"]["quitting"]


def with_course(
    rng: random.Random,
    record: PatientRecord,
    status: str,
    own: dict[str, Any] | None,
    egfr: float,
    history_start: date,
    end: date,
) -> PatientRecord:
    """The record with a course of a medicine to stop smoking, for some current smokers: at most
    one in the history. `egfr` is the kidney function at the end of it, its lowest. Five draws,
    whoever the patient is."""
    cfg = _quitting(own)
    takes, when, which, early, coded = (rng.random() for _ in range(5))
    first = max(history_start, record.person.born + timedelta(days=round(18 * 365.25) + 1))
    days = (end - first).days
    if status != "current" or days < 1:
        return record
    if takes >= 1 - (1 - cfg["a_year"]) ** (days / 365.25):
        return record
    key = _pick(which, cfg["shares"])
    classes = {m.drug_class for m in record.medications}
    if egfr < cfg["tablets_min_egfr"] or (
        key == "bupropion" and classes & set(cfg["bupropion_not_with"])
    ):
        key = "nicotine"
    started = working_day(first + timedelta(days=int(when * days)))
    if started >= end:
        return record
    row = cfg["medicines"][key]
    short = early < row["early"]
    course = replace(
        _medicine(key, started, coded >= parameters()["coding"]["uncoded_medicines"], cfg),
        stopped=started + timedelta(days=row["days"] if short else row["full"]),
        reason_stopped=NOT_COMPLETED if short else COMPLETED,
    ).recorded_on(end)
    held = sorted((*record.medications, course), key=lambda m: (m.started, m.drug))
    return replace(record, medications=tuple(held))


def beside_advised(
    record: PatientRecord,
    entry: MedicationEntry,
    redrawn: Callable[[PatientRecord], PatientRecord],
) -> PatientRecord:
    """The record once `entry` was started on a specialist's advice, which `with_course` could
    not know of: where bupropion is not taken beside it, a course due to start later is drawn
    again (`redrawn`, with the draws it had, so patches), and one running that day is stopped.
    Nothing before the day changes."""
    course = next((m for m in record.medications if m.drug_class == QUITTING), None)
    apart = parameters()["risk_factors"]["quitting"]["bupropion_not_with"]
    if course is None or course.drug != "bupropion" or entry.drug_class not in apart:
        return record
    others = tuple(m for m in record.medications if m is not course)
    if course.started >= entry.started:
        return redrawn(replace(record, medications=others))
    if not course.active_on(entry.started):
        return record
    ended = replace(course, stopped=entry.started, reason_stopped=NOT_COMPLETED, planned_end=None)
    held = sorted((*others, ended), key=lambda m: (m.started, m.drug))
    return replace(record, medications=tuple(held))


def advised(rng: random.Random, own: dict[str, Any] | None) -> bool:
    """Whether a review of a patient on record as a smoker records advice to stop: one draw."""
    return rng.random() < float(_quitting(own)["advised"])


def recorded(
    rng: random.Random, record: PatientRecord, status: str, age: int, own: dict[str, Any] | None
) -> PatientRecord:
    """The finished record with the smoking status the practice recorded, if it did, and the
    yearly review saying so. `status` is the true one; `age` the patient's on the cohort's day.
    Whoever was prescribed a medicine to stop is on record as a smoker by the review."""
    cfg = parameters()["risk_factors"]["smoking"]
    asked = rng.random() < cfg["recorded"][max(0, bisect_right(cfg["ages"], age) - 1)]
    which = rng.random()
    visits = [
        v
        for v in record.encounters
        if v.mode == "in_person" and record.person.age_on(v.when.date()) >= 18
    ]
    if any(m.drug_class == QUITTING for m in record.medications):
        asked = True
        review = next((d for d in record.documents if _is_review(record, d)), None)
        visits = [v for v in visits if review is None or v.when <= review.written]
    entries: tuple[RiskFactor, ...] = ()
    if asked and visits:
        # One of the last two years' visits, so that a review never repeats an older status.
        visits = [v for v in visits if v.when >= visits[-1].when - REPEATED_FOR]
        visit = visits[int(which * len(visits))]
        entries = (RiskFactor(visit.when, "smoking", status, visit.id),)
    record = replace(record, risk_factors=entries)
    told = advised(rng, own)
    return replace(record, documents=tuple(_stated(record, d, told) for d in record.documents))


def _is_review(record: PatientRecord, d: Document) -> bool:
    return d.id == f"{record.person.id}-NOTE-1"


def _on(m: MedicationEntry) -> str:
    """The plan of a review during a course of `m`."""
    what = "nicotine patches" if m.drug == "nicotine" else m.drug
    return f"Smoking: on {what} to stop; continue."


def _stated(record: PatientRecord, d: Document, told: bool) -> Document:
    """The yearly review with the smoking status on record that day; another document as it is.

    The review is written before the visits are drawn, so its two lines are put in here: the
    status above the examination, and first in the plan of a smoker the medicine they take to
    stop or, where the review records it (`told`), the advice."""
    if not _is_review(record, d):
        return d
    entry = next((x for x in record.risk_factors if x.recorded <= d.written), None)
    said = f"{WORDS[entry.status]} (recorded {_day(entry.recorded)})" if entry else NOT_RECORDED
    before, examined, after = d.text.partition("\nO: BP ")
    if not examined or "\nA/P:\n" not in after:
        raise ValueError(f"{d.id} is not laid out as a review")
    text = f"{before}\nSmoking: {said}.{examined}{after}"
    plan = list(d.facts["plan"])
    if entry and entry.status == "current":
        course = next(
            (m for m in record.taking(d.written.date()) if m.drug_class == QUITTING), None
        )
        line = _on(course) if course else ADVICE if told else None
        if line:
            plan.insert(0, line)
            text = text.replace("\nA/P:\n", f"\nA/P:\n - {line}\n", 1)
    return replace(d, text=text, facts={**d.facts, "smoking": said, "plan": plan})
