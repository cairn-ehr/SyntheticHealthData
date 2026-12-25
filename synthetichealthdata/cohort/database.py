"""Write a cohort as one SQLite file, from the same records as the text files.

The format is described in docs/cohort.md. A consumer opens the file read-only and refuses it
unless `PRAGMA application_id` is APPLICATION_ID and the manifest row says synthetic.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from dataclasses import asdict
from pathlib import Path
from typing import Any

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.database_schema import KEYS, SCHEMA
from synthetichealthdata.cohort.hl7 import feed_messages
from synthetichealthdata.cohort.hl7_codes import LOCAL_CODES, LOINC
from synthetichealthdata.cohort.hl7_letters import letter_messages
from synthetichealthdata.cohort.model import Clinician, Episode, PatientRecord

APPLICATION_ID = 0x53484443
"""'SHDC': marks a SyntheticHealthData cohort in the SQLite header."""
FORMAT = 11
"""The database's own format number, also PRAGMA user_version. Raised when a column is added."""


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def content_digest(db: sqlite3.Connection) -> str:
    """SHA-256 over every row but the manifest's: per table in KEYS order, the table name and
    then each row, ordered by its key, as a JSON array (BLOBs as hex), one per line."""
    h = hashlib.sha256()
    for table, key in KEYS.items():
        h.update(table.encode() + b"\n")
        for row in db.execute(f"SELECT * FROM {table} ORDER BY {key}"):
            h.update(_json([v.hex() if isinstance(v, bytes) else v for v in row]).encode() + b"\n")
    return "sha256:" + h.hexdigest()


def _collection_digest(record: PatientRecord, e: Episode, message: str, before: str) -> str:
    """What a label on this collection depends on: its message, the record on the day, and
    (through the patient's previous collection's digest) every earlier collection."""
    day = e.collected.date()
    case = {
        "message": message,
        "conditions": [c.concept for c in record.conditions if c.active_on(day)],
        "medications": [[m.drug, m.started.isoformat()] for m in record.taking(day)],
        "before": before,
    }
    return "sha256:" + hashlib.sha256(_json(case).encode()).hexdigest()


def write_database(
    records: list[PatientRecord], manifest: dict[str, Any], path: Path, strict: bool = False
) -> str:
    """Write the cohort to `path`, atomically; returns its content digest."""
    tmp = path.with_name(path.name + ".partial")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    try:
        db.execute(f"PRAGMA application_id = {APPLICATION_ID}")
        db.execute(f"PRAGMA user_version = {FORMAT}")
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(SCHEMA)
        with db:
            _insert(db, records, strict)
            digest = content_digest(db)
            db.execute(
                "INSERT INTO manifest VALUES (1, :database_format, :format, :generator, "
                ":provenance, :spec, :hl7_profile, :patients, :practices, :gps, :deceased, "
                ":registrations, :relatives, :children, :immunisations, :encounters, "
                ":collections, :reports, :documents, :incidental_findings, :imaging_findings, "
                ":files, :labels, :parameters, :medicines, :cautions, :notices, :content_digest)",
                {
                    **{
                        k: _json(v) if isinstance(v, dict | list) else v
                        for k, v in manifest.items()
                    },
                    "database_format": FORMAT,
                    "content_digest": digest,
                },
            )
        problems = db.execute("PRAGMA foreign_key_check").fetchall()
        if problems:
            raise ValueError(f"cohort database has dangling references: {problems[:5]}")
    except BaseException:
        db.close()
        tmp.unlink(missing_ok=True)
        raise
    db.close()
    os.replace(tmp, path)
    return digest


def _insert(db: sqlite3.Connection, records: list[PatientRecord], strict: bool = False) -> None:
    clinicians: dict[Clinician, int] = {}
    organisations: set[str] = set()

    def organisation(name: str) -> str:
        if name not in organisations:
            organisations.add(name)
            db.execute("INSERT INTO organisation VALUES (?, ?)", (name, ids.hpio_for(name)))
        return name

    def clinician(c: Clinician) -> int:
        # Provider numbers are random and may repeat, so a clinician is told apart by every field.
        if c not in clinicians:
            clinicians[c] = len(clinicians) + 1
            db.execute(
                "INSERT INTO clinician VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    clinicians[c],
                    c.family,
                    c.given,
                    c.provider_number,
                    c.hpii,
                    organisation(c.practice),
                    c.role,
                ),
            )
        return clinicians[c]

    from synthetichealthdata.cohort.export import context_of, heart_failure_type

    messages = feed_messages(records, strict)
    message_of = {ident: text for _, ident, text in messages}
    for r in records:
        p = r.person
        db.execute(
            f"INSERT INTO patient VALUES ({', '.join('?' * 26)})",
            (p.id, p.id, p.family, p.given, p.middle, p.sex, p.gender or p.sex,
             p.preferred_name,
             _json(asdict(p.next_of_kin)) if p.next_of_kin else None,
             p.birth_date.isoformat(),
             p.birth_precision, p.street, p.suburb,
             p.state, p.postcode, p.indigenous_status, p.concession_card,
             p.death_date.isoformat() if p.death_date else None, r.allergy_status,
             clinician(r.gp),
             organisation(r.laboratory), p.relative_of, p.relation, heart_failure_type(r),
             r.ckd_stage, r.immunisation_status),
        )  # fmt: skip
        for n, i in enumerate(context_of(r)["patient"]["identifiers"], 1):
            db.execute(
                "INSERT INTO patient_identifier VALUES (?, ?, ?, ?, ?)",
                (p.id, n, i["system"], i["value"], i.get("hl7")),
            )
        for x in context_of(r)["registrations"]:
            db.execute(
                f"INSERT INTO registration VALUES ({', '.join('?' * 21)})",
                (p.id, x["n"], x["person_id"], x["kind"], organisation(x["holder"]), x["id"],
                 x["hl7"], x["family"], x["given"], x["middle"], x["sex"], x["birth"], x["ihi"],
                 x["medicare"], x["street"], x["suburb"], x["state"], x["postcode"],
                 x["valid_from"], x["valid_to"], _json(x["differences"])),
            )  # fmt: skip
        for n, c in enumerate(r.conditions, 1):
            db.execute(
                "INSERT INTO condition VALUES (?, ?, ?, ?, ?, ?, ?)",
                (p.id, n, c.concept, c.label, c.icd11_entity, c.onset.isoformat(),
                 c.resolved.isoformat() if c.resolved else None),
            )  # fmt: skip
        for n, m in enumerate(r.medications, 1):
            db.execute(
                "INSERT INTO medication VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (p.id, n, m.drug, m.drug_class, m.drugref, m.pbs_code, m.form, m.strength,
                 m.directions, m.started.isoformat(),
                 m.stopped.isoformat() if m.stopped else None, m.reason_stopped),
            )  # fmt: skip
            for k, concept in enumerate(m.concepts, 1):
                db.execute(
                    "INSERT INTO medication_concept VALUES (?, ?, ?, ?)", (p.id, n, k, concept)
                )
        for n, a in enumerate(r.allergies, 1):
            db.execute(
                "INSERT INTO allergy VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (p.id, n, a.substance, a.category, a.group, a.kind, a.reaction, a.severity,
                 a.source, a.recorded.isoformat(), a.drugref),
            )  # fmt: skip
        before = ""
        for e in r.episodes:
            before = _collection_digest(r, e, message_of[e.id], before)
            db.execute(
                "INSERT INTO collection VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (e.id, p.id, None if e.registration is None else e.registration + 1,
                 e.collected.isoformat(), e.issued.isoformat(), _json(list(e.reasons)),
                 before, clinician(e.requested_by or r.gp)),
            )  # fmt: skip
            for n, panel in enumerate(e.panels, 1):
                db.execute(
                    "INSERT INTO panel VALUES (?, ?, ?, ?, ?, ?)",
                    (e.id, n, panel.code, panel.title, panel.section, panel.specimen),
                )
                for k, x in enumerate(panel.results, 1):
                    loinc = x.analyte in LOINC
                    db.execute(
                        "INSERT INTO result VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (e.id, n, k, x.analyte,
                         LOINC[x.analyte] if loinc else LOCAL_CODES[x.analyte],
                         "LN" if loinc else "L", x.value, x.unit, x.reference_low,
                         x.reference_high, x.flag, x.comparator),
                    )  # fmt: skip
        for d in r.documents:
            db.execute(
                "INSERT INTO document VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (d.id, p.id, None if d.registration is None else d.registration + 1, d.kind,
                 d.specialty, d.written.isoformat(), clinician(d.author),
                 clinician(d.recipient) if d.recipient else None, d.title, d.text,
                 _json(d.facts)),
            )  # fmt: skip
    for r in records:
        for v in r.encounters:
            db.execute(
                "INSERT INTO encounter VALUES (?, ?, ?, ?, ?, ?, ?)",
                (v.id, r.person.id, v.when.isoformat(), clinician(v.clinician), v.mode,
                 v.reason, v.document_id),
            )  # fmt: skip
        for n, o in enumerate(r.observations, 1):
            db.execute(
                "INSERT INTO observation VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (r.person.id, n, o.taken.isoformat(), o.kind, o.value, o.value2, o.unit,
                 o.encounter_id, o.document_id),
            )  # fmt: skip
        for n, x in enumerate(r.risk_factors, 1):
            db.execute(
                "INSERT INTO risk_factor VALUES (?, ?, ?, ?, ?, ?)",
                (r.person.id, n, x.recorded.isoformat(), x.kind, x.status, x.encounter_id),
            )
        for n, i in enumerate(r.immunisations, 1):
            db.execute(
                f"INSERT INTO immunisation VALUES ({', '.join('?' * 13)})",
                (r.person.id, n, i.given.isoformat(), i.vaccine, i.label, i.dose, i.point,
                 i.brand, i.setting, i.batch, i.site,
                 clinician(i.given_by) if i.given_by else None, i.encounter_id),
            )  # fmt: skip
    collections = {e.id for r in records for e in r.episodes}
    for seq, (sent, ident, text) in enumerate(messages, 1):
        db.execute(
            "INSERT INTO message VALUES (?, ?, ?, ?, ?)",
            (seq, sent.isoformat(), ident if ident in collections else None,
             None if ident in collections else ident, (text + "\r").encode("ascii")),
        )  # fmt: skip
    for seq, (sent, ident, text) in enumerate(letter_messages(records, strict), 1):
        db.execute(
            "INSERT INTO letter_message VALUES (?, ?, ?, ?)",
            (seq, sent.isoformat(), ident, (text + "\r").encode("ascii")),
        )
