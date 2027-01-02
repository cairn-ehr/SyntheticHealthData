"""Which of a patient's registrations each holder sends its messages under.

A holder sends its messages under its own registration (`sent_under`): the laboratory its
results, histology and cultures, an imaging practice its reports, a clinic or a hospital its
letters and discharge summaries. `addressed` gives each document that registration once the
record is drawn, and drops the registration of an imaging practice or a clinic that sent
nothing. The registrations themselves are drawn in `identity.py`: here `_with_senders` asks it
for each holder's, and `_names_as_held` for the names as each holds them.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.identity import elsewhere, misname, senders
from synthetichealthdata.cohort.model import (
    Admission,
    Document,
    PatientRecord,
    Person,
    Registration,
)
from synthetichealthdata.cohort.spec import CohortSpec, name_pool, parameters, stream

SENDER_KINDS = ("laboratory", "imaging", "clinic", "hospital")
"""The kinds a holder sends its messages under: its ordinary registration of the patient.
Not a second chart at the practice, and not a hospital's placeholder for a patient it could
not identify."""
VISITED_KINDS = ("imaging", "clinic")
"""The kinds a patient has only if the holder sent something about them. A laboratory has
every patient, and a hospital every patient it admitted or saw in its emergency department."""


def known_to_hospital(
    admissions: tuple[Admission, ...],
    held: tuple[Registration, ...],
    emergency: date | None = None,
) -> date | None:
    """The day a hospital's own registration of the patient begins: the first day of their
    first admission, or the day they were identified if they arrived unidentified; the day of
    their visit to its emergency department (`emergency`) where that is earlier. None for a
    patient who had neither."""
    if not admissions:
        return emergency
    first = min(admissions, key=lambda a: a.admitted)
    if emergency is not None and emergency < first.admitted:
        return emergency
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


def _with_senders(
    spec: CohortSpec,
    index: int,
    record: PatientRecord,
    band: int,
    old_home: tuple[str, str, str, str],
    emergency: date | None = None,
) -> tuple[Registration, ...]:
    """The patient as each organisation that may send a document about them holds them
    (identity.senders): none without identity noise. Each is drawn from a stream of its own,
    named by the holder, so that none changes another or anything else of the patient.

    The imaging practice's and every clinic's are drawn here, before it is known which of
    them the patient will attend: `sending.addressed` drops those that sent nothing. The
    hospital's is drawn for a patient who was admitted, or seen in its emergency department on
    the day `emergency`, and begins when the hospital knew who they were.
    """
    if spec.identity_noise <= 0:
        return ()
    person = record.person
    since = known_to_hospital(record.admissions, record.registrations, emergency)
    found: list[Registration] = []
    for kind, holder in senders(person.state):
        if kind == "hospital" and since is None:
            continue
        rng = stream(spec.seed, "identity", index, "sender", holder)
        held = elsewhere(
            rng,
            person,
            kind,
            holder,
            ids.luhn_number(rng, 8),
            band,
            spec.identity_noise,
            parameters()["identity"],
            name_pool()[2],
            old_home,
        )
        found.append(replace(held, valid_from=since) if kind == "hospital" else held)
    return tuple(found)


def _names_as_held(
    spec: CohortSpec, index: int, person: Person, held: tuple[Registration, ...]
) -> tuple[Registration, ...]:
    """Each registration with the names in the fields its holder has them in
    (identity.misname): swapped in a few, and for a person with one name held in one of
    several ways. Each from a stream named by the holder and its number for the patient, so
    that a registration is the same whichever others the patient has."""
    return tuple(
        misname(
            stream(spec.seed, "identity", index, "names", x.holder, x.id),
            x,
            person,
            spec.identity_noise,
            parameters()["identity"],
        )
        for x in held
    )
