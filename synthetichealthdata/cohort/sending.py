"""Which of a patient's registrations each holder sends its messages under.

A holder sends its messages under its own registration (`sent_under`): the laboratory its
results, histology and cultures, an imaging practice its reports, a clinic or a hospital its
letters and discharge summaries. `addressed` gives each document that registration once the
record is drawn, and drops the registration of an imaging practice or a clinic that sent
nothing. The registrations themselves are drawn in `identity.py`.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date

from synthetichealthdata.cohort.model import Admission, Document, PatientRecord, Registration

SENDER_KINDS = ("laboratory", "imaging", "clinic", "hospital")
"""The kinds a holder sends its messages under: its ordinary registration of the patient.
Not a second chart at the practice, and not a hospital's placeholder for a patient it could
not identify."""
VISITED_KINDS = ("imaging", "clinic")
"""The kinds a patient has only if the holder sent something about them. A laboratory has
every patient, and a hospital every patient it admitted."""


def known_to_hospital(
    admissions: tuple[Admission, ...], held: tuple[Registration, ...]
) -> date | None:
    """The day a hospital's own registration of the patient begins: the first day of their
    first admission, or the day they were identified if they arrived unidentified. None for
    a patient who was never admitted."""
    if not admissions:
        return None
    first = min(admissions, key=lambda a: a.admitted)
    for x in held:
        if x.kind == "unidentified" and x.valid_from == first.admitted and x.valid_to:
            return x.valid_to
    return first.admitted


def sent_under(record: PatientRecord, holder: str, day: date) -> int | None:
    """Which of the patient's registrations `holder` sends a message under on `day` (its
    place in `record.registrations`): its own registration of them, and the latest it has
    begun by then, as a holder's second registration comes after its first. None where it
    holds none, as in a cohort without identity noise: the practice's record is then sent."""
    held = [
        k
        for k, x in enumerate(record.registrations)
        if x.kind in SENDER_KINDS
        and x.holder == holder
        and (x.valid_from is None or x.valid_from <= day)
    ]
    return max(held, default=None)


def sending_day(doc: Document) -> date:
    """The day whose registration a document is sent under. A histology or culture report is
    sent under the registration its specimen was received under, as a collection is; any
    other document under the registration of the day it was written."""
    if doc.kind == "pathology_report":
        return date.fromisoformat(doc.facts["collected"])
    return doc.written.date()


def addressed(record: PatientRecord) -> PatientRecord:
    """The record with each document given the registration its sender sent it under, and
    without the registrations of an imaging practice or a clinic that sent nothing: a patient
    is registered only where they have been.

    Those registrations are drawn before the documents are, because a letter names the
    patient as its sender holds them. Each one kept begins on the day of its first message.
    The registrations before them keep their places; every place that changed is followed in
    the documents and the collections.
    """
    if not record.registrations:
        return record
    sent = [sent_under(record, d.author.practice, sending_day(d)) for d in record.documents]
    first: dict[int, date] = {}
    for d, k in zip(record.documents, sent, strict=True):
        if k is not None:
            first[k] = min(first.get(k, d.written.date()), d.written.date())
    kept = [
        k for k, x in enumerate(record.registrations) if x.kind not in VISITED_KINDS or k in first
    ]
    place = {old: new for new, old in enumerate(kept)}

    def moved(k: int | None) -> int | None:
        return None if k is None else place[k]

    return replace(
        record,
        registrations=tuple(
            replace(x, valid_from=first[k]) if x.kind in VISITED_KINDS else x
            for k, x in ((k, record.registrations[k]) for k in kept)
        ),
        documents=tuple(
            replace(d, registration=moved(k)) for d, k in zip(record.documents, sent, strict=True)
        ),
        episodes=tuple(replace(e, registration=moved(e.registration)) for e in record.episodes),
    )
