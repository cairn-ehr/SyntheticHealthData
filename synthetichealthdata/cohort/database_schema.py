"""The tables and views of `cohort.sqlite`, and the order its content digest reads them in.

Split from database.py, which writes the rows: raise `FORMAT` there when a column changes here.
"""

from __future__ import annotations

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
    resolved TEXT,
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
    content_digest TEXT NOT NULL,
    requested_by_id INTEGER NOT NULL REFERENCES clinician (id)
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
        'height', 'head_circumference', 'temperature')),
    value REAL NOT NULL,
    value2 REAL,
    unit TEXT NOT NULL,
    encounter_id TEXT REFERENCES encounter (id),
    document_id TEXT REFERENCES document (id),
    PRIMARY KEY (patient_id, n)
) STRICT;
CREATE TABLE risk_factor (
    patient_id TEXT NOT NULL REFERENCES patient (id),
    n INTEGER NOT NULL,
    recorded TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('smoking', 'alcohol')),
    status TEXT NOT NULL,
    encounter_id TEXT NOT NULL REFERENCES encounter (id),
    PRIMARY KEY (patient_id, n),
    CHECK (CASE kind WHEN 'smoking' THEN status IN ('current', 'former', 'never')
           ELSE status IN ('does_not_drink', 'within_guideline', 'above_guideline') END)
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
     AND (k.resolved IS NULL OR substr(c.collected, 1, 10) < k.resolved)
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
    "risk_factor": "patient_id, n",
    "immunisation": "patient_id, n",
    "message": "seq",
    "letter_message": "seq",
}
"""Every table but the manifest, in digest order, with the key its rows are digested in."""
