"""The letters a hospital writes back to a child's GP: so far, the fracture clinic's.

A GP refers a child's fracture to the fracture clinic when the film shows one the GP does not
manage alone (acute.toml, `action = "refer"`). The referral is in the record as the GP's note
that made it: its facts say `action = "refer"` and name the film's report, whose facts give the
fracture. This module finds each referral there (`referrals`), draws the clinic's visits on the
schedule of child_letters.toml, and writes one letter after each visit (`fracture_letters`),
until the clinic discharges the child. A visit on or after the as-of date has not happened, so
its letter is not written; the letter before it still names its date.

Pure functions over a child's record, child_letters.toml (`cfg`, the whole file) and a stream
of their own, so that the letters move no other draw of the child. The design is
docs/superpowers/specs/2026-12-07-fracture-clinic-letters-design.md. The wording is
illustrative, for test data, and for clinical review like everything else in the cohort.
"""

from __future__ import annotations

import random
from collections.abc import Collection
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.model import Clinician, Document, PatientRecord
from synthetichealthdata.cohort.rendering import _day, _moment, _person, patient_named
from synthetichealthdata.cohort.workdays import working_day


@dataclass(frozen=True)
class Referral:
    """A child's fracture, as the GP's notes record its referral to the fracture clinic."""

    n: str
    """The illness's number, as the film's report has it (`-IMG-n`)."""
    outcome: str
    """What the film found: a key of [fracture_clinic] in child_letters.toml."""
    note: str
    """The id of the GP's note that referred: a result contact (`-ACU-nC`) or the review that
    answered the result (`-ACU-nR`)."""
    first_seen: date
    """The day the GP first saw the child with the injury."""
    referred: date
    """The day of the referral, when the GP also applied the backslab."""
    referrer: Clinician
    """The GP who referred, to whom the clinic writes back."""


def referrals(record: PatientRecord, fractures: Collection[str]) -> list[Referral]:
    """Every referral of a fracture in `fractures` (keys of [fracture_clinic]), oldest first."""
    docs = {d.id: d for d in record.documents}
    found = []
    for note in record.documents:
        if note.kind != "progress_note" or note.facts.get("action") != "refer":
            continue
        if "result_of" in note.facts:  # a visit of its own for the result
            report_id, first_id = note.facts["result_of"], note.facts["first_visit"]
        else:  # the review, which states the result among others
            report_id = next(i for i in note.facts["results"] if "-IMG-" in i)
            first_id = note.facts["review_of"]
        outcome = docs[report_id].facts["outcome"]
        if outcome in fractures:
            found.append(
                Referral(
                    n=report_id.rsplit("-", 1)[1],
                    outcome=outcome,
                    note=note.id,
                    first_seen=docs[first_id].written.date(),
                    referred=note.written.date(),
                    referrer=note.author,
                )
            )
    return sorted(found, key=lambda x: x.referred)


def clinic_day(day: date, away: Collection[date] = ()) -> date:
    """`day`, or the next day a hospital clinic runs, a working day that is not a Saturday, and
    the child can come: not one of `away`."""
    day = working_day(day, away)
    while day.weekday() == 5:
        day = working_day(day + timedelta(days=1), away)
    return day


def fracture_letters(
    rng: random.Random, record: PatientRecord, zone: ZoneInfo, as_of: date, cfg: dict[str, Any]
) -> tuple[Document, ...]:
    """The fracture clinic's letters about the child of `record`, one after each visit before
    `as_of`, oldest first. `cfg` is the whole of child_letters.toml. A visit due on a day the
    record keeps free (`kept_free`: the child is in hospital) is on the next clinic day after."""
    clinic_cfg = cfg["fracture_clinic"]
    # The clinic of the children's hospital of the child's state. It is not one of
    # identity.senders(), whose order fixes an adult's registrations: a child has no
    # registration of a hospital's own yet, so the letter names the practice's record.
    clinic = clinic_cfg["clinic"].format(state=record.person.state)
    fractures = {k for k, v in clinic_cfg.items() if isinstance(v, dict)}
    letters = []
    for x in referrals(record, fractures):
        fracture = clinic_cfg[x.outcome]
        visits = fracture["visits"]
        # Everything is drawn whether or not a visit falls before `as_of`, so that moving the
        # as-of date changes which letters are written and nothing else.
        doctor = _person(rng, clinic)
        days = [
            clinic_day(x.referred + timedelta(rng.randint(*v["days"])), record.kept_free)
            for v in visits
        ]
        moments = [_moment(rng, day, zone) for day in days]
        for i, (visit, day, written) in enumerate(zip(visits, days, moments, strict=True)):
            if day >= as_of:
                break
            following = days[i + 1] if i + 1 < len(visits) else None
            letters.append(
                _letter(
                    record,
                    x,
                    fracture,
                    clinic_cfg,
                    clinic,
                    doctor,
                    i + 1,
                    visit,
                    written,
                    following,
                )
            )
    return tuple(sorted(letters, key=lambda d: d.written))


def _letter(
    record: PatientRecord,
    x: Referral,
    fracture: dict[str, Any],
    clinic_cfg: dict[str, Any],
    clinic: str,
    doctor: Clinician,
    visit: int,
    row: dict[str, Any],
    written: datetime,
    following: date | None,
) -> Document:
    """The letter after the `visit`-th visit (from 1), whose row of [[...visits]] is `row`;
    `following` is the day of the next visit, or None when this one discharges the child."""
    gp = x.referrer
    heading, called = patient_named(record, clinic, written.date())
    fields = {
        "called": called,
        "label": fracture["label"],
        "cast": fracture["cast"],
        "first_seen": _day(x.first_seen),
        "referred": _day(x.referred),
    }
    opening = clinic_cfg["first" if visit == 1 else "later"].format(**fields)
    management = row["management"].format(**fields)
    plan = (
        [f"Review in fracture clinic on {_day(following)}, for {row['next']}."]
        if following
        else ["Discharged from fracture clinic."]
    )
    advice = row.get("advice", "")
    text = "\n".join(
        [
            clinic,
            _day(written),
            "",
            f"Dr {gp.given} {gp.family}",
            gp.practice,
            "",
            f"Dear Dr {gp.family},",
            "",
            f"Re: {heading}",
            "",
            opening,
            "",
            row["xray"],
            "",
            f"Management: {management}",
            *(["", f"Advice: {advice}"] if advice else []),
            "",
            "Plan:",
            *(f" - {line}" for line in plan),
            "",
            "Kind regards,",
            "",
            f"Dr {doctor.given} {doctor.family}",
            clinic_cfg["signed"],
        ]
    )
    return Document(
        id=f"{record.person.id}-FRX-{x.n}-{visit}",
        kind="specialist_letter",
        written=written,
        author=doctor,
        title="Fracture clinic letter",
        text=text,
        facts={
            "fracture": x.outcome,
            "first_seen": x.first_seen.isoformat(),
            "referred": x.referred.isoformat(),
            "visit": visit,
            "xray": row["xray"],
            "management": management,
            "advice": advice,
            "plan": plan,
            "next_visit": following.isoformat() if following else None,
            "discharged": following is None,
        },
        recipient=gp,
        specialty="Orthopaedics",
    )
