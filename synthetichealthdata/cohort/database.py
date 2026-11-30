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
from synthetichealthdata.cohort.hl7 import LOCAL_CODES, LOINC, feed_messages, letter_messages
from synthetichealthdata.cohort.model import Clinician, Episode, PatientRecord

APPLICATION_ID = 0x53484443
"""'SHDC': marks a SyntheticHealthData cohort in the SQLite header."""
FORMAT = 7
"""The database's own format number, also PRAGMA user_version. Raised when a column is added."""

SCHEMA = """
CREATE TABLE manifest (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    database_format INTEGER NOT NULL,
    format INTEGER NOT NULL,
    generator TEXT NOT NULL,
    provenance TEXT NOT NULL CHECK (provenance = 'synthetic'),
    spec TEXT NOT NULL,
    hl7_profile TEXT NOT NULL CHECK (hl7_profile IN ('compatible', 'strict')),
    patients INTEGER NOT NULL,
    practices INTEGER NOT NULL,
    gps INTEGER NOT NULL,
    deceased INTEGER NOT NULL,
    registrations TEXT NOT NULL,
    relatives INTEGER NOT NULL,
    children TEXT NOT NULL,
    immunisations INTEGER NOT NULL,
    encounters INTEGER NOT NULL,
    collections INTEGER NOT NULL,
    reports INTEGER NOT NULL,
    documents TEXT NOT NULL,
    incidental_findings INTEGER NOT NULL,
    imaging_findings TEXT NOT NULL,
    files TEXT NOT NULL,
    labels TEXT NOT NULL,
    parameters TEXT NOT NULL,
    medicines TEXT NOT NULL,
    cautions TEXT NOT NULL,
    notices TEXT NOT NULL,
    content_digest TEXT NOT NULL
) STRICT;
CREATE TABLE organisation (
    name TEXT PRIMARY KEY,
    hpio TEXT NOT NULL UNIQUE
) STRICT;
CREATE TABLE clinician (
    id INTEGER PRIMARY KEY,
    family TEXT NOT NULL,
    given TEXT NOT NULL,
    provider_number TEXT NOT NULL,
    hpii TEXT NOT NULL,
    practice TEXT NOT NULL REFERENCES organisation (name),
    role TEXT NOT NULL CHECK (role IN ('doctor', 'practice_nurse')),
    CHECK ((role = 'practice_nurse') = (provider_number = ''))
) STRICT;
CREATE TABLE patient (
    id TEXT PRIMARY KEY,
    person_id TEXT NOT NULL,
    family TEXT NOT NULL,
    given TEXT NOT NULL,
    middle TEXT,
    sex TEXT NOT NULL,
    gender TEXT NOT NULL CHECK (gender IN ('male', 'female', 'non-binary')),
    preferred_name TEXT,
    next_of_kin TEXT,
    birth_date TEXT NOT NULL,
    birth_precision TEXT NOT NULL CHECK (birth_precision IN ('day', 'year', 'default')),
    street TEXT NOT NULL,
    suburb TEXT NOT NULL,
    state TEXT NOT NULL,
    postcode TEXT NOT NULL,
    indigenous_status TEXT NOT NULL CHECK (indigenous_status IN ('1', '2', '3', '4', '9')),
    concession_card TEXT CHECK (concession_card IN ('PCC', 'CSHC', 'HCC')),
    death_date TEXT,
    allergy_status TEXT NOT NULL
        CHECK (allergy_status IN ('recorded', 'none_known', 'not_asked')),
    gp_id INTEGER NOT NULL REFERENCES clinician (id),
    laboratory TEXT NOT NULL REFERENCES organisation (name),
    relative_of TEXT REFERENCES patient (id) DEFERRABLE INITIALLY DEFERRED,
    relation TEXT CHECK (relation IN ('twin', 'same_name', 'child')),
    heart_failure_type TEXT CHECK (heart_failure_type IN ('reduced', 'preserved')),
    ckd_stage_at_start TEXT,
    immunisation_status TEXT NOT NULL CHECK (immunisation_status IN (
        'recorded', 'none_recorded', 'declined', 'not_applicable'))
) STRICT;
CREATE TABLE registration (
    patient_id TEXT NOT NULL REFERENCES patient (id),
    n INTEGER NOT NULL,
    person_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN (
        'laboratory', 'duplicate', 'unidentified', 'imaging', 'clinic', 'hospital')),
    holder TEXT NOT NULL REFERENCES organisation (name),
    id TEXT NOT NULL,
    hl7 TEXT NOT NULL,
    family TEXT NOT NULL,
    given TEXT NOT NULL,
    middle TEXT,
    sex TEXT NOT NULL,
    birth TEXT NOT NULL,
    ihi TEXT,
    medicare TEXT,
    street TEXT NOT NULL,
    suburb TEXT NOT NULL,
    state TEXT NOT NULL,
    postcode TEXT NOT NULL,
    valid_from TEXT,
    valid_to TEXT,
    differences TEXT NOT NULL,
    PRIMARY KEY (patient_id, n)
) STRICT;
CREATE TABLE patient_identifier (
    patient_id TEXT NOT NULL REFERENCES patient (id),
    n INTEGER NOT NULL,
    system TEXT NOT NULL,
    value TEXT NOT NULL,
    hl7 TEXT,
    PRIMARY KEY (patient_id, n)
) STRICT;
CREATE TABLE condition (
    patient_id TEXT NOT NULL REFERENCES patient (id),
    n INTEGER NOT NULL,
    concept TEXT NOT NULL,
    label TEXT NOT NULL,
    icd11_entity TEXT,
    onset TEXT NOT NULL,
    PRIMARY KEY (patient_id, n)
) STRICT;
CREATE TABLE medication (
    patient_id TEXT NOT NULL REFERENCES patient (id),
    n INTEGER NOT NULL,
    drug TEXT NOT NULL,
    drug_class TEXT NOT NULL,
    drugref TEXT,
    pbs_item TEXT,
    form TEXT,
    strength TEXT,
    directions TEXT,
    started TEXT NOT NULL,
    stopped TEXT,
    reason_stopped TEXT,
    PRIMARY KEY (patient_id, n)
) STRICT;
CREATE TABLE allergy (
    patient_id TEXT NOT NULL REFERENCES patient (id),
    n INTEGER NOT NULL,
    substance TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('drug', 'food', 'other')),
    substance_group TEXT,
    kind TEXT NOT NULL CHECK (kind IN ('allergy', 'adverse_effect')),
    reaction TEXT,
    severity TEXT CHECK (severity IN ('mild', 'moderate', 'severe')),
    source TEXT NOT NULL CHECK (source IN ('patient_stated', 'documented')),
    recorded TEXT NOT NULL,
    drugref TEXT,
    PRIMARY KEY (patient_id, n)
) STRICT;
CREATE TABLE medication_concept (
    patient_id TEXT NOT NULL,
    medication_n INTEGER NOT NULL,
    n INTEGER NOT NULL,
    concept TEXT NOT NULL,
    PRIMARY KEY (patient_id, medication_n, n),
    FOREIGN KEY (patient_id, medication_n) REFERENCES medication (patient_id, n)
) STRICT;
CREATE TABLE collection (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL REFERENCES patient (id),
    registration_n INTEGER,
    collected TEXT NOT NULL,
    issued TEXT NOT NULL,
    reasons TEXT NOT NULL,
    content_digest TEXT NOT NULL
) STRICT;
CREATE TABLE panel (
    collection_id TEXT NOT NULL REFERENCES collection (id),
    n INTEGER NOT NULL,
    code TEXT NOT NULL,
    title TEXT NOT NULL,
    section TEXT NOT NULL,
    specimen TEXT NOT NULL,
    PRIMARY KEY (collection_id, n)
) STRICT;
CREATE TABLE result (
    collection_id TEXT NOT NULL,
    panel_n INTEGER NOT NULL,
    n INTEGER NOT NULL,
    analyte TEXT NOT NULL,
    code TEXT NOT NULL,
    code_system TEXT NOT NULL CHECK (code_system IN ('LN', 'L')),
    value REAL NOT NULL,
    unit TEXT NOT NULL,
    reference_low REAL,
    reference_high REAL,
    flag TEXT NOT NULL,
    comparator TEXT,
    PRIMARY KEY (collection_id, panel_n, n),
    FOREIGN KEY (collection_id, panel_n) REFERENCES panel (collection_id, n)
) STRICT;
CREATE TABLE document (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL REFERENCES patient (id),
    registration_n INTEGER,
    kind TEXT NOT NULL,
    specialty TEXT,
    written TEXT NOT NULL,
    author_id INTEGER NOT NULL REFERENCES clinician (id),
    recipient_id INTEGER REFERENCES clinician (id),
    title TEXT NOT NULL,
    text TEXT NOT NULL,
    facts TEXT NOT NULL
) STRICT;
CREATE TABLE encounter (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL REFERENCES patient (id),
    occurred TEXT NOT NULL,
    clinician_id INTEGER NOT NULL REFERENCES clinician (id),
    mode TEXT NOT NULL CHECK (mode IN ('in_person', 'telehealth')),
    reason TEXT NOT NULL,
    document_id TEXT REFERENCES document (id)
) STRICT;
CREATE TABLE observation (
    patient_id TEXT NOT NULL REFERENCES patient (id),
    n INTEGER NOT NULL,
    taken TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN (
        'blood_pressure', 'heart_rate', 'lvef', 'hospital_creatinine', 'hospital_potassium',
        'nt_probnp', 'weight', 'hospital_crp', 'hospital_white_cell_count', 'curb65',
        'height', 'head_circumference')),
    value REAL NOT NULL,
    value2 REAL,
    unit TEXT NOT NULL,
    encounter_id TEXT REFERENCES encounter (id),
    document_id TEXT REFERENCES document (id),
    PRIMARY KEY (patient_id, n)
) STRICT;
CREATE TABLE immunisation (
    patient_id TEXT NOT NULL REFERENCES patient (id),
    n INTEGER NOT NULL,
    given TEXT NOT NULL,
    vaccine TEXT NOT NULL,
    label TEXT NOT NULL,
    dose INTEGER NOT NULL CHECK (dose >= 1),
    point TEXT NOT NULL,
    brand TEXT NOT NULL,
    setting TEXT NOT NULL CHECK (setting IN ('practice', 'other_provider', 'school', 'hospital')),
    batch TEXT,
    site TEXT,
    given_by_id INTEGER REFERENCES clinician (id),
    encounter_id TEXT REFERENCES encounter (id),
    PRIMARY KEY (patient_id, n),
    UNIQUE (patient_id, vaccine, dose, point),
    CHECK ((given_by_id IS NULL) = (encounter_id IS NULL)),
    CHECK ((given_by_id IS NULL) = (batch IS NULL)),
    CHECK (batch IS NULL OR setting = 'practice'),
    CHECK (site IS NULL OR batch IS NOT NULL)
) STRICT;
CREATE TABLE message (
    seq INTEGER PRIMARY KEY,
    sent TEXT NOT NULL,
    collection_id TEXT REFERENCES collection (id),
    document_id TEXT REFERENCES document (id),
    hl7 BLOB NOT NULL,
    CHECK ((collection_id IS NULL) != (document_id IS NULL))
) STRICT;
CREATE TABLE letter_message (
    seq INTEGER PRIMARY KEY,
    sent TEXT NOT NULL,
    document_id TEXT NOT NULL UNIQUE REFERENCES document (id),
    hl7 BLOB NOT NULL
) STRICT;

CREATE VIEW feed AS
    SELECT seq, sent, collection_id, document_id, hl7 FROM message ORDER BY seq;
CREATE VIEW collection_condition AS
    SELECT c.id AS collection_id, c.patient_id, c.collected, k.concept, k.label, k.icd11_entity,
           k.onset
    FROM collection c JOIN condition k
      ON k.patient_id = c.patient_id AND k.onset <= substr(c.collected, 1, 10)
    ORDER BY c.id, k.n;
CREATE VIEW collection_medication AS
    SELECT c.id AS collection_id, c.patient_id, c.collected, m.n AS medication_n, m.drug,
           m.drug_class, m.drugref, m.pbs_item, m.form, m.strength, m.directions, m.started,
           m.stopped, m.reason_stopped
    FROM collection c JOIN medication m
      ON m.patient_id = c.patient_id AND m.started <= substr(c.collected, 1, 10)
     AND (m.stopped IS NULL OR substr(c.collected, 1, 10) < m.stopped)
    ORDER BY c.id, m.n;
CREATE VIEW incidental_finding AS
    SELECT id AS document_id, patient_id, kind, written, title,
           json_extract(facts, '$.incidental') AS incidental
    FROM document WHERE json_extract(facts, '$.incidental') IS NOT NULL
    ORDER BY written, id;
CREATE VIEW imaging_finding AS
    SELECT d.id AS document_id, d.patient_id, d.title, d.written,
           json_extract(f.value, '$.key') AS key,
           json_extract(f.value, '$.finding') AS finding,
           json_extract(f.value, '$.actionable') AS actionable,
           json_extract(f.value, '$.placement') AS placement,
           f.value AS details
    FROM document d, json_each(d.facts, '$.findings') f
    ORDER BY d.written, d.id, f.key;
CREATE VIEW immunisation_history AS
    SELECT * FROM immunisation ORDER BY patient_id, given DESC, vaccine;
CREATE VIEW gp AS
    SELECT cl.id AS clinician_id, cl.provider_number, cl.given, cl.family, cl.practice, cl.hpii,
           count(*) AS patients
    FROM clinician cl JOIN patient p ON p.gp_id = cl.id
    GROUP BY cl.id ORDER BY cl.provider_number;
"""

KEYS = {
    "organisation": "name",
    "clinician": "id",
    "patient": "id",
    "registration": "patient_id, n",
    "patient_identifier": "patient_id, n",
    "condition": "patient_id, n",
    "medication": "patient_id, n",
    "allergy": "patient_id, n",
    "medication_concept": "patient_id, medication_n, n",
    "collection": "id",
    "panel": "collection_id, n",
    "result": "collection_id, panel_n, n",
    "document": "id",
    "encounter": "id",
    "observation": "patient_id, n",
    "immunisation": "patient_id, n",
    "message": "seq",
    "letter_message": "seq",
}
"""Every table but the manifest, in digest order, with the key its rows are digested in."""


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
        "conditions": [c.concept for c in record.conditions if c.onset <= day],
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
                "INSERT INTO condition VALUES (?, ?, ?, ?, ?, ?)",
                (p.id, n, c.concept, c.label, c.icd11_entity, c.onset.isoformat()),
            )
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
                "INSERT INTO collection VALUES (?, ?, ?, ?, ?, ?, ?)",
                (e.id, p.id, None if e.registration is None else e.registration + 1,
                 e.collected.isoformat(), e.issued.isoformat(), _json(list(e.reasons)),
                 before),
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
