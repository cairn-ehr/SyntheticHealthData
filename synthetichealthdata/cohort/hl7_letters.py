"""Specialist letters and discharge summaries as HL7 v2.4 REF^I12 messages (ADRM 2021.1,
simplified REF profile): a stream of their own, apart from the laboratory feed of hl7.py.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.hl7 import (
    _clinician,
    _display,
    _msh,
    _pid,
    _pv1,
    entity,
    escape,
    ts,
)
from synthetichealthdata.cohort.hl7_codes import (
    PRD_ROLES,
    REF_CODES,
    REF_SNOMED,
    REF_VERSION,
    REFERRAL_TYPES,
)
from synthetichealthdata.cohort.model import Clinician, Document, PatientRecord


def encode_letter(record: PatientRecord, doc: Document, strict: bool = False) -> str:
    """A specialist's letter or a discharge summary to the GP as REF^I12, in the ADRM's
    simplified REF profile (appendix 8), level 2. The GP is the letter's recipient: the
    patient's GP, or for a child's fracture clinic letter the GP who referred, who may be
    another GP of the practice. A recipient of another practice raises ValueError.

    MSH, RF1, one PRD for the author (AP) and one for the intended recipient (IR), PID, one
    OBR group whose only OBX is the display segment, and PV1. There is no NTE: the words
    SYNTHETIC DATA are the first line of the display text. PID is the clinic's or the
    hospital's registration of the patient, where it holds one (identity noise).

    RF1-6 and OBR-3 are the document's identifier, qualified by the author's organisation.
    Each PRD-7 gives the Medicare provider number (UPIN) and, to route on, the HPI-I at the
    HPI-O (NPIO). OBR-4 is a LOINC code in the compatible profile and the SNOMED CT-AU
    document type in the strict one.
    """
    author = doc.author
    gp = doc.recipient or record.gp  # a child's GP who referred may be another of the practice
    if gp.practice != record.gp.practice:
        raise ValueError(f"{doc.id}: a letter is sent to a GP of the patient's practice")
    filler = entity(doc.id, author.practice)
    code, name = (REF_SNOMED if strict else REF_CODES)[doc.kind]
    document_type = f"{code}^{name}^{'SCT' if strict else 'LN'}"

    def prd(role: str, c: Clinician) -> str:
        name = f"{escape(c.family)}^{escape(c.given)}^^^Dr^^L"
        identifiers = "~".join(
            [
                f"{c.provider_number}^AUSHICPR^UPIN",
                f"{c.hpii}@{ids.hpio_for(c.practice)}^AUSHIC^NPIO",
            ]
        )
        return "|".join(["PRD", PRD_ROLES[role], name, "", "", "", "", identifiers])

    segments = [
        _msh(author.practice, gp.practice, doc.written, "REF^I12^REF_I12", doc.id, REF_VERSION),
        "|".join(
            [
                "RF1",
                "P^Pending^HL70283",
                "R^Routine^HL70280",
                REFERRAL_TYPES[doc.kind],
                "",
                "",
                filler,
                ts(doc.written),
            ]
        ),
        prd("AP", author),
        prd("IR", gp),
        _pid(record, doc.registration),
        "|".join(
            [
                "OBR",
                "1",
                "",
                filler,
                document_type,
                "",
                "",
                ts(doc.written),
                *[""] * 8,
                _clinician(gp),
                *[""] * 5,
                ts(doc.written),
                "",
                "PHY",
                "F",
            ]
        ),
        _display(1, doc.text.split("\n")),
        _pv1(gp),
    ]
    return "\r".join(segments)


def letter_messages(
    records: Iterable[PatientRecord], strict: bool = False
) -> list[tuple[datetime, str, str]]:
    """(sent, document id, message) for every letter and discharge summary, in order sent."""
    return sorted(
        (
            (d.written, d.id, encode_letter(r, d, strict))
            for r in records
            for d in r.documents
            if d.kind in REF_CODES
        ),
        key=lambda m: (m[0], m[1]),
    )


def encode_letters(records: Iterable[PatientRecord], strict: bool = False) -> str:
    """Every letter and discharge summary as REF^I12, oldest first, each ending in a CR."""
    return "".join(m + "\r" for _, _, m in letter_messages(records, strict))
