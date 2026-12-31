"""The codes and fixed values of the HL7 v2.4 messages: LOINC codes by analyte, document
types, profile ids, and the synthetic sender's own names for what was requested.

What each rests on is said beside it; hl7.py and hl7_letters.py write the messages.

LOINC codes: this material contains content from LOINC (http://loinc.org). LOINC is copyright
Regenstrief Institute, Inc. and the LOINC Committee and is available at no cost under the
license at http://loinc.org/license. Only codes are used, beside the synthetic laboratory's own
test names; no LOINC name or description is reproduced
(project policy: see synthetichealthdata/refdata/sources/loinc.py).
"""

from __future__ import annotations

PROFILES = ("compatible", "strict")
"""The message profiles write_cohort accepts (see the docstring of hl7.py)."""

LOINC = {
    # The codes ReportTriage's report-triage-loinc package lists first for each analyte.
    "potassium": "2823-3",
    "sodium": "2951-2",
    "creatinine": "14682-9",
    "haemoglobin": "718-7",
    "inr": "6301-6",
    "neutrophils": "751-8",
    "platelets": "777-3",
    "white_cell_count": "6690-2",
    "lymphocytes": "731-0",
    # eGFR by the CKD-EPI (2009) creatinine equation, which Australian laboratories report
    # (see equations.egfr_ckd_epi). 98979-8 is the 2021 refit, not used in Australia. Both
    # are in the RCPA SPIA chemical pathology reference set.
    "egfr": "62238-1",
    # Checked against LOINC's long common names through the NLM Clinical Tables service.
    "urea": "22664-7",
    "bilirubin": "14631-6",
    "alp": "6768-6",
    "ggt": "2324-2",
    "alt": "1742-6",
    "ast": "1920-8",
    "albumin": "1751-7",
    "cholesterol": "14647-2",
    "triglycerides": "14927-8",
    "hdl": "14646-4",
    "ldl": "39469-2",
    "hba1c_ngsp": "4548-4",
    # HbA1c in mmol/mol. LOINC now names 59261-8 for CDT standardisation, but it is the
    # active term in mmol/mol and the one in the RCPA SPIA chemical pathology reference set
    # (checked 2026-11-28 on CSIRO's Ontoserver, LOINC 2.83). 106634-9 is deprecated.
    "hba1c_ifcc": "59261-8",
    # The albumin/creatinine ratio term whose unit is mg/mmol, and the only one of LOINC's
    # five in the RCPA SPIA chemical pathology reference set (checked 2026-11-28 on CSIRO's
    # Ontoserver, LOINC 2.83).
    "uacr": "32294-1",
    # The tests a GP adds to a routine collection (issue 27). Each is the term for the
    # analyte in the RCPA SPIA chemical pathology reference set, and active (checked
    # 2026-11-29 on CSIRO's Ontoserver, LOINC 2.83). The set has no term for total
    # 25-hydroxyvitamin D: it has D3 and D2 apart, and D3 is what is sent.
    "tsh": "3016-3",
    "ft4": "14920-3",
    "ferritin": "2276-4",
    "iron": "14798-3",
    "transferrin": "3034-6",
    "transferrin_saturation": "14801-5",
    "vitamin_d": "14635-7",
    "b12": "14685-2",
    "crp": "1988-5",
    "psa": "2857-1",
    # The coeliac screen of a child with type 1 diabetes: tissue transglutaminase IgA, the
    # quantitative term (it is not in the RCPA SPIA set read for the others) and total IgA in
    # serum or plasma. Both ACTIVE in LOINC 2.83, read from its table on 2026-12-09.
    "ttg_iga": "46128-5",
    "iga": "2458-8",
    # Post-streptococcal glomerulonephritis. All ACTIVE in LOINC 2.83, read from its table on
    # 2026-12-23; whether the RCPA SPIA set prefers them was not checked.
    "c3": "4485-9",
    "c4": "4498-2",
    "asot": "5370-2",
    "anti_dnase_b": "5133-4",
    # The antibodies of vasculitis and of anti-GBM disease, in units per volume of serum. All
    # ACTIVE in LOINC 2.83, read from its table on 2026-12-27; the RCPA SPIA set was not checked.
    "anti_mpo": "6969-0",
    "anti_pr3": "6968-2",
    "anti_gbm": "49774-3",
    # The rest of the coagulation profile, in platelet poor plasma by a coagulation assay. All
    # ACTIVE in LOINC 2.83, read from its table on 2026-12-29: the most commonly ordered term
    # (its test rank) of each; ReportTriage lists none. Fibrinogen's example unit is mg/dL (the
    # code fixes a mass concentration, not the unit). The RCPA SPIA set was not checked.
    "pt": "5902-2",
    "aptt": "14979-9",
    "fibrinogen": "3255-7",
}
LOCAL_CODES: dict[str, str] = {}
"""Analytes sent under the synthetic laboratory's own code, as a laboratory does where no
LOINC term fits. None today: HbA1c in mmol/mol was one until 59261-8 was confirmed."""
REF_CODES = {
    "specialist_letter": ("11488-4", "Specialist letter"),
    "discharge_summary": ("18842-5", "Discharge summary"),
}
"""OBR-4 of each document sent as REF^I12 in the compatible profile: a LOINC code (checked
through NLM Clinical Tables) beside the sender's own name for it."""
REF_SNOMED = {
    "specialist_letter": ("183561008", "Referral to general practitioner"),
    "discharge_summary": ("1135761000168101", "Hospital discharge summary to GP"),
}
"""OBR-4 in the strict profile: the SNOMED CT-AU document type the ADRM asks for (section
4.4.1.4.1), a descendant of 3457005 Patient referral or of 373942005 Discharge summary. Codes
and preferred terms were read from SNOMED CT-AU 20261130 on CSIRO's Ontoserver (2026-11-28).
SNOMED CT-AU has no letter or consultation-report concept under either parent, so a
specialist's letter to the GP takes the code the standard's own specialist-to-GP examples
carry."""
REFERRAL_TYPES = {
    "specialist_letter": "GRF^General Referral^HL70281",
    "discharge_summary": "DRF^Discharge Referral^HL70281",
}
"""RF1-3, from the ADRM's table 0281 (GRF, DRF, NOT). The standard does not say which is for
which document: DRF is its only value for a discharge, and GRF is what each of its example
messages, all from a specialist to a GP, carries."""
LETTER_LOINC = REF_CODES["specialist_letter"][0]
COMMENT_LOINC = "8251-1"
"""OBX-3 of a report comment, the ADRM's replacement for NTE (section 4.6.1)."""
PRD_ROLES = {
    "AP": "AP^Authoring Provider^HL70286",
    "IR": "IR^Intended Recipient^HL70286",
}
"""PRD-1, coded from table 0286 as the ADRM's own REF examples code it."""
MSH_VERSION = "2.4^AUS&Australia&ISO3166_1^HL7AU-OO-201701&&L"
"""MSH-12 of an ORU^R01, as ADRM conformance point HL7au:000040.3 words it and as the
standard's two current ORU examples carry it. Its table 01043 lists HL7AU-OO-ORU-201701
instead, which no example uses: the standard disagrees with itself."""
REF_VERSION = "2.4^AUS&Australia&ISO3166_1^HL7AU-OO-REF-SIMPLIFIED-201706&&L"
"""MSH-12 of a REF^I12 in the ADRM's simplified REF profile, level 2 (a text display)."""
CONFORMANCE = "HL7AUSD-STD-OO-ADRM-2021.1"
"""MSH-21, the version of the standard a message follows (table 0449): "the sender should
specify" it (section 2.1.9.21)."""
MSH_TAIL = ("", "", "AL", "AL", "AUS", "", "en^English^ISO639", "", CONFORMANCE)
"""MSH-13 to MSH-21: both acknowledgement types AL, country and language, and the standard's
id. MSH-18 is empty, which means ASCII (HL7au:00048.1)."""
DISPLAY_TEXT = "TXT^Display format in text^AUSPDI"
"""OBX-3 of the display segment that carries a document's text (ADRM, table AUSPDI)."""
SENDING_APPLICATION = "SHD^SYNTHETIC"
SYNTHETIC_NOTE = "SYNTHETIC DATA generated by SyntheticHealthData. It describes no real person."
PATIENT_AUTHORITY = "SHDSYN"
SPECIMENS = {"Blood": "BLD&Blood&HL70070", "Urine": "UR&Urine&HL70070"}
"""OBR-15 specimen source (HL7 v2.4 SPS), component 1 a CE from table 0070."""
HPIO_OID = "1.2.36.1.2001.1003.0."
"""The OID an HPI-O is written under when it identifies an organisation (HL7au:000043.1)."""

IMAGING_SERVICES = {
    "USKIDNEY": "Ultrasound kidneys and bladder",
    "ECHO": "Transthoracic echocardiogram",
    "CXR": "Chest X-ray",
    "XRKNEE": "X-ray knee",
    "XRANKLE": "X-ray ankle",
    "XRWRIST": "X-ray wrist",
    "CTLSPINE": "CT lumbar spine",
    "HISTO": "Histopathology",
    "URINEMCS": "Urine microscopy and culture",
    "SWABMCS": "Wound swab microscopy and culture",
}
"""The sender's own names for what was requested, sent with coding system L. The last
three are narrative pathology: a histology or culture report is text, as an imaging report is."""
NARRATIVE_KINDS = ("imaging_report", "pathology_report")
"""The documents sent in the feed as ORU^R01 with their text: imaging reports, and narrative
pathology (histology and microbiology), whose OBR-24 is SP or MB."""
