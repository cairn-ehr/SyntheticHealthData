"""The past of an adult's record, put on it after its conditions and current medicines.

`with_past` is the one step here: `simulate.draw_patient` calls it once, on the record it has
just built, before the history's courses are applied to the record.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date

from synthetichealthdata.cohort import childdata, fibrillation, fibrillation_stay
from synthetichealthdata.cohort.admissions import _admit, _not_before_diagnosis, _restart
from synthetichealthdata.cohort.condition_notes import _medicine
from synthetichealthdata.cohort.history import (
    allergy_list,
    past_medicines,
    with_adrenaline_device,
)
from synthetichealthdata.cohort.identity import unidentified
from synthetichealthdata.cohort.medicines import (
    _dose,
    _leave_uncoded,
    _past_entry,
    class_drugs,
    substance_moiety,
)
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.sending import _names_as_held, _with_senders
from synthetichealthdata.cohort.spec import CohortSpec, _band, parameters, stream


def with_past(
    spec: CohortSpec,
    index: int,
    record: PatientRecord,
    baseline: Baseline,
    age: int,
    old_home: tuple[str, str, str, str],
    history_start: date,
    end: date,
    begun: fibrillation.Onset | None = None,
) -> tuple[PatientRecord, fibrillation.Onset | None]:
    """The record with its past: medicines taken before, no medicine older than its
    diagnosis, hospital admissions, the registrations of those who may send a document and
    the names each holds, doses, uncoded medicines, medicines taken up again, allergies and
    the adrenaline device.

    The order of the steps matters: each reads the record the steps before it left, and a
    registration keeps its place only if new ones are added after it. `old_home` is the
    former address (street, suburb, state, postcode); `end` is the last day of the record.
    `begun` is an atrial fibrillation found in the history: where a hospital finds it, its stay
    goes on the record here, and the event comes back with its days (`fibrillation_stay.settled`).
    """
    person = record.person
    record = past_medicines(
        stream(spec.seed, "past medicines", person.id),
        record,
        parameters()["past_medicines"],
        class_drugs(),
        _past_entry,
        end,
    )
    record = _not_before_diagnosis(record)
    record = _admit(
        stream(spec.seed, "admissions", person.id), record, baseline, history_start, end
    )
    if begun is not None:
        record, begun = fibrillation_stay.settled(record, begun, end)
    # A patient who arrived at hospital unidentified has the hospital's placeholder among
    # their registrations: after the laboratory's and a second chart, so that those keep
    # their places.
    for n, a in enumerate(record.admissions):
        if a.reason == fibrillation.CONCEPT:
            continue  # they come with a symptom they describe (call 7 of the plan)
        placeholder = unidentified(
            stream(spec.seed, "identity", index, "unidentified", n),
            person,
            a.admitted,
            a.discharged,
            spec.identity_noise,
            parameters()["identity"],
        )
        if placeholder is not None:
            record = replace(record, registrations=(*record.registrations, placeholder))
    # Then the registrations of the others who may send a document about the patient, so
    # that every registration above keeps its place; and how each holder has the names.
    found_by = begun.hospital if begun is not None else None
    emergency = found_by.arrived if found_by and found_by.route == "emergency" else None
    sending = _with_senders(spec, index, record, _band(age), old_home, emergency)
    record = replace(
        record,
        registrations=_names_as_held(spec, index, person, (*record.registrations, *sending)),
    )
    record = _dose(stream(spec.seed, "dose", person.id), record)
    record = _leave_uncoded(stream(spec.seed, "coding", person.id), record)
    record = _restart(record)
    record = allergy_list(
        stream(spec.seed, "allergies", person.id),
        record,
        age,
        _band(age),
        parameters()["allergies"],
        parameters()["past_medicines"],
        substance_moiety,
        end,
    )
    # The device's code is left off as any medicine's may be, on a stream of its own.
    coded = (
        stream(spec.seed, "adrenaline device", person.id).random()
        >= parameters()["coding"]["uncoded_medicines"]
    )
    record = with_adrenaline_device(
        record, lambda day: _medicine("adrenaline_300", day, coded, childdata.conditions())
    )
    return record, begun
