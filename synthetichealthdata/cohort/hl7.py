"""HL7 v2.4 messages shaped to the HL7 Australia localisation (ADRM 2021.1).

The structure follows the ADRM: the AUS profile in MSH-12 and the standard's own id in
MSH-21, national identifiers in PID-3 by assigning authority, clinicians with Medicare
provider numbers typed UPIN, organisations by HPI-O, LOINC with UCUM units in OBX, and ASCII
throughout. The text of the ADRM is not reproduced; docs/cohort.md lists each decision with
the section or conformance point it rests on. Specialist letters and discharge summaries are
sent as REF^I12 (see encode_letter), in a separate stream from the laboratory feed.

Two profiles. "strict", the default that `write_cohort` and the command line take, follows the
standard: no NTE (HL7au:000023), a display segment in every result group (HL7au:000008), and
the SNOMED CT-AU document type the standard asks for in a referral's OBR-4. "compatible"
keeps the result messages in the shape ReportTriage was first checked against: the synthetic
marker in an NTE, an imaging report as FT segments with no observation code, and a LOINC
document type. The encoders below take the profile as `strict`, and write the compatible
shape when it is not passed.

Every message is marked synthetic: processing ID T (training) in MSH-11, a sending
application of SHD^SYNTHETIC, and the words SYNTHETIC DATA in every report.

LOINC codes: this material contains content from LOINC (http://loinc.org). LOINC is copyright
Regenstrief Institute, Inc. and the LOINC Committee and is available at no cost under the
license at http://loinc.org/license. Only codes are used, beside the synthetic laboratory's own
test names; no LOINC name or description is reproduced
(project policy: see synthetichealthdata/refdata/sources/loinc.py).
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    Episode,
    Panel,
    PatientRecord,
    Registration,
    Result,
)
from synthetichealthdata.cohort.physiology import ANALYTES
from synthetichealthdata.cohort.translit import to_ascii

PROFILES = ("compatible", "strict")
"""The message profiles write_cohort accepts (see the module docstring)."""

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
    # (see physiology.egfr_ckd_epi). 98979-8 is the 2021 refit, not used in Australia. Both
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


def organisation(name: str) -> str:
    """An organisation as an HD: its name and its HPI-O as an ISO OID.

    The ADRM's usual sender id for a laboratory is its NATA accreditation number
    (section 3.14.3), and it gives the HPI-O form as the alternative. A synthetic laboratory
    has no accreditation and must not claim one, so every organisation is sent the second way.
    """
    return f"{escape(name)}^{HPIO_OID}{ids.hpio_for(name)}^ISO"


def entity(identifier: str, issuer: str) -> str:
    """An EI: an identifier qualified by the organisation that issued it, in all four
    components (HL7au:000004.1 for a filler number, section 7.3.2.6 for RF1-6)."""
    return f"{identifier}^{organisation(issuer)}"


def escape(text: str) -> str:
    """`text` in ASCII, with HL7 escapes for the delimiters so it never breaks a field."""
    out = to_ascii(text).replace("\\", "\\E\\")
    for char, code in (("|", "\\F\\"), ("^", "\\S\\"), ("&", "\\T\\"), ("~", "\\R\\")):
        out = out.replace(char, code)
    return out.replace("\r", " ").replace("\n", "\\.br\\")


def ts(moment: datetime) -> str:
    """YYYYMMDDHHMM with the UTC offset, as the ADRM asks for: never a bare local time."""
    offset = moment.strftime("%z")
    return moment.strftime("%Y%m%d%H%M") + offset


def _day(d: date) -> str:
    return d.strftime("%Y%m%d")


def _clinician(c: Clinician) -> str:
    """An XCN: the Medicare provider number, the legal name (L), and the identifier's type,
    UPIN, in component 13 (HL7au:00044.7.3 and 00044.7.4)."""
    return "^".join(
        [
            c.provider_number,
            escape(c.family),
            escape(c.given),
            *("", "", "Dr", "", "", "AUSHICPR", "L", "", "", "UPIN"),
        ]
    )


def authority(holder: str) -> str:
    """The assigning authority a holder's own patient numbers are sent under: its initials."""
    return "".join(word if word.isupper() else word[0] for word in holder.split()).upper()


def _pid(record: PatientRecord, sent_under: int | None = None) -> str:
    """PID from the practice's record of the patient, or from another holder's registration
    of them (`sent_under`, its place among the patient's registrations): a laboratory, an
    imaging practice, a clinic or a hospital sends its own number, name and address for the
    patient, and only the national identifiers it holds. A person held under one name has
    that name alone in PID-5."""
    p = record.person
    registration: Registration | None = (
        None if sent_under is None else record.registrations[sent_under]
    )
    if registration is None:
        number = f"{p.id}^^^{PATIENT_AUTHORITY}^MR"
        family, given, middle, sex, birth = p.family, p.given, p.middle, p.sex, p.birth_text
        ihi, medicare = p.ihi, p.medicare
        where = (p.street, p.suburb, p.state, p.postcode)
    else:
        r = registration
        number = f"{r.id}^^^{authority(r.holder)}^MR"
        family, given, middle, sex, birth = r.family, r.given, r.middle, r.sex, r.birth
        ihi, medicare = r.ihi, r.medicare
        where = (r.street, r.suburb, r.state, r.postcode)
    identifiers = [number]
    if ihi:
        identifiers.append(f"{ihi}^^^AUSHIC^NI")
    if medicare:
        identifiers.append(f"{medicare}^^^AUSHIC^MC")
    name = "^".join(escape(x) for x in (family, given, middle or "")).rstrip("^")
    street, suburb, state, postcode = where
    address = "^".join([escape(street), "", escape(suburb), state, postcode, "AUS"])
    return "|".join(
        [
            "PID",
            "1",
            "",
            "~".join(identifiers),
            "",
            name,
            "",
            birth.replace("-", ""),
            "F" if sex == "female" else "M",
            "",
            "",
            address,
        ]
    )


def _pv1(record: PatientRecord) -> str:
    """PV1, mandatory in the ADRM: an outpatient, and in PV1-9 the doctor the message is for."""
    return "|".join(["PV1", "1", "O", *[""] * 6, _clinician(record.gp)])


def _obx(n: int, r: Result, collected: datetime) -> str:
    a = ANALYTES[r.analyte]
    if r.analyte in LOINC:
        code = f"{LOINC[r.analyte]}^{escape(a.display)}^LN"
    else:
        code = f"{LOCAL_CODES[r.analyte]}^{escape(a.display)}^L"
    if r.comparator:
        kind, value = "SN", f"{r.comparator}^{r.value:g}"
    else:
        kind, value = "NM", f"{r.value:.{a.decimals}f}"
    ref = _reference(r)
    # The ADRM asks for UCUM by name (HL7au:00050.1.5); every unit here is UCUM syntax.
    unit = f"{escape(r.unit)}^{escape(r.unit)}^UCUM" if r.unit else ""
    flag = "" if r.flag == "N" else r.flag
    return "|".join(
        ["OBX", str(n), kind, code, "", value, unit, ref, flag, "", "", "F", "", "", ts(collected)]
    )


def _msh(sender: str, receiver: str, sent: datetime, kind: str, control: str, version: str) -> str:
    """MSH: the sending and receiving organisations in MSH-4 and MSH-6, each by HPI-O."""
    return "|".join(
        [
            "MSH",
            "^~\\&",
            SENDING_APPLICATION,
            organisation(sender),
            "",
            organisation(receiver),
            ts(sent),
            "",
            kind,
            control,
            "T",
            version,
            *MSH_TAIL,
        ]
    )


def _display(n: int, lines: Iterable[str]) -> str:
    """The display segment of a report: its whole text as one FT value, with the words
    SYNTHETIC DATA as its first line. It is the last OBX of its group (HL7au:000008.1.5)."""
    text = "\n".join([SYNTHETIC_NOTE, "", *lines])
    return "|".join(["OBX", str(n), "FT", DISPLAY_TEXT, "", escape(text), "", "", "", "", "", "F"])


def _comment(n: int) -> str:
    """The synthetic marker as a report comment, where the standard allows no NTE."""
    code = f"{COMMENT_LOINC}^Comment^LN"
    return "|".join(["OBX", str(n), "FT", code, "", escape(SYNTHETIC_NOTE), *[""] * 5, "F"])


def panel_text(panel: Panel, collected: datetime) -> list[str]:
    """A panel as a laboratory prints it in text, for its display segment: one line per
    result, in columns, no line longer than 80 characters (HL7au:000008.2.4.4.1)."""
    lines = [
        panel.title.upper(),
        f"Specimen: {panel.specimen}   Collected: {collected.strftime('%d/%m/%Y %H:%M')}",
        "",
        f"{'Test':<24}{'Result':>9}  {'Units':<12}{'Reference':<12}Flag",
    ]
    for r in panel.results:
        a = ANALYTES[r.analyte]
        value = f"{r.comparator or ''}{r.value:.{a.decimals}f}"
        flag = "" if r.flag == "N" else r.flag
        line = f"{a.display:<24}{value:>9}  {r.unit:<12}{_reference(r):<12}{flag}"
        lines.append(line.rstrip())
    return lines


def _reference(r: Result) -> str:
    if r.reference_low is not None and r.reference_high is not None:
        return f"{r.reference_low:g}-{r.reference_high:g}"
    if r.reference_low is not None:
        return f">{r.reference_low - 1:g}" if r.analyte == "egfr" else f">{r.reference_low:g}"
    if r.reference_high is not None:
        return f"<{r.reference_high:g}"
    return ""


def encode_episode(record: PatientRecord, episode: Episode, strict: bool = False) -> str:
    """One collection as one ORU^R01 message: one OBR per panel requested.

    The compatible profile ends each panel with the synthetic marker in an NTE. The strict
    one ends it with a report comment and a display segment, as the standard requires.
    """
    lab, gp = record.laboratory, record.gp
    segments = [
        _msh(lab, gp.practice, episode.issued, "ORU^R01^ORU_R01", episode.id, MSH_VERSION),
        _pid(record, episode.registration),
        _pv1(record),
    ]
    for i, panel in enumerate(episode.panels, start=1):
        filler = entity(f"{episode.id}-{panel.code}", lab)
        segments.append(
            "|".join(
                [
                    "ORC",
                    "RE",
                    "",
                    filler,
                    "",
                    "CM",
                    "",
                    "",
                    "",
                    ts(episode.collected),
                    "",
                    "",
                    _clinician(gp),
                ]
            )
        )
        obr = [
            "OBR",
            str(i),
            "",
            filler,
            f"{panel.code}^{escape(panel.title)}^L",
            "",
            "",
            ts(episode.collected),
            *[""] * 7,
            SPECIMENS.get(panel.specimen, ""),
            _clinician(gp),
            *[""] * 5,
            ts(episode.issued),
            "",
            panel.section,
            "F",
        ]
        segments.append("|".join(obr))
        segments.extend(_obx(n, r, episode.collected) for n, r in enumerate(panel.results, 1))
        if strict:
            n = len(panel.results)
            segments.append(_comment(n + 1))
            segments.append(_display(n + 2, panel_text(panel, episode.collected)))
        else:
            segments.append(f"NTE|1|L|{escape(SYNTHETIC_NOTE)}")
    return "\r".join(segments)


IMAGING_SERVICES = {
    "USKIDNEY": "Ultrasound kidneys and bladder",
    "ECHO": "Transthoracic echocardiogram",
    "CXR": "Chest X-ray",
    "XRKNEE": "X-ray knee",
    "CTLSPINE": "CT lumbar spine",
    "HISTO": "Histopathology",
    "URINEMCS": "Urine microscopy and culture",
}
"""The sender's own names for what was requested, sent with coding system L. The last two
are narrative pathology: a histology or culture report is text, as an imaging report is."""
NARRATIVE_KINDS = ("imaging_report", "pathology_report")
"""The documents sent in the feed as ORU^R01 with their text: imaging reports, and narrative
pathology (histology and microbiology), whose OBR-24 is SP or MB."""


def encode_imaging(record: PatientRecord, doc: Document, strict: bool = False) -> str:
    """An imaging or narrative pathology report as ORU^R01: OBR-24 names the diagnostic
    service section (HL7 table 0074: RUS, CUS, RAD and CT for imaging, SP for histology, MB
    for microbiology) and OBR-32 the reporting doctor. PID is the sender's registration of
    the patient, where it holds one (identity noise): the laboratory's for histology and
    cultures, the imaging practice's or the clinic's for imaging.

    In the compatible profile the text is formatted text in OBX, one paragraph per segment,
    with no observation code, then the synthetic marker in an NTE: the shape ReportTriage
    reads. In the strict profile the report is its display segment alone, which the standard
    allows where only display data is sent (section 4.5).
    """
    facts = doc.facts
    sender = doc.author.practice
    filler = entity(doc.id, sender)
    procedure = f"{facts['procedure']}^{escape(IMAGING_SERVICES[facts['procedure']])}^L"
    # OBR-32, principal result interpreter: a CM whose name is one component, its parts
    # subcomponents. It has no place for a name type or an identifier type.
    reporter = "&".join(
        [
            doc.author.provider_number,
            escape(doc.author.family),
            escape(doc.author.given),
            "",
            "",
            "Dr",
            "",
            "",
            "AUSHICPR",
        ]
    )
    gp = record.gp
    segments = [
        _msh(sender, gp.practice, doc.written, "ORU^R01^ORU_R01", doc.id, MSH_VERSION),
        _pid(record, doc.registration),
        _pv1(record),
        "|".join(
            ["ORC", "RE", "", filler, "", "CM", "", "", "", ts(doc.written), "", "", _clinician(gp)]
        ),
        "|".join(
            [
                "OBR",
                "1",
                "",
                filler,
                procedure,
                "",
                "",
                ts(doc.written),
                *[""] * 8,
                _clinician(gp),
                *[""] * 5,
                ts(doc.written),
                "",
                facts["section"],
                "F",
                *[""] * 6,
                reporter,
            ]
        ),
    ]
    if strict:
        segments.append(_display(1, doc.text.split("\n")))
        return "\r".join(segments)
    for n, line in enumerate(doc.text.split("\n"), start=1):
        segments.append(
            "|".join(["OBX", str(n), "FT", "", "", escape(line), "", "", "", "", "", "F"])
        )
    segments.append(f"NTE|1|L|{escape(SYNTHETIC_NOTE)}")
    return "\r".join(segments)


def encode_letter(record: PatientRecord, doc: Document, strict: bool = False) -> str:
    """A specialist's letter or a discharge summary to the GP as REF^I12, in the ADRM's
    simplified REF profile (appendix 8), level 2.

    MSH, RF1, one PRD for the author (AP) and one for the intended recipient (IR), PID, one
    OBR group whose only OBX is the display segment, and PV1. There is no NTE: the words
    SYNTHETIC DATA are the first line of the display text. PID is the clinic's or the
    hospital's registration of the patient, where it holds one (identity noise).

    RF1-6 and OBR-3 are the document's identifier, qualified by the author's organisation.
    Each PRD-7 gives the Medicare provider number (UPIN) and, to route on, the HPI-I at the
    HPI-O (NPIO). OBR-4 is a LOINC code in the compatible profile and the SNOMED CT-AU
    document type in the strict one.
    """
    author, gp = doc.author, record.gp
    if doc.recipient is not None and doc.recipient != gp:
        raise ValueError(f"{doc.id}: a letter is sent to the patient's GP")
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
        _pv1(record),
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


def encode_feed(records: Iterable[PatientRecord], strict: bool = False) -> str:
    """Every collection of every patient, in the order the laboratory would have sent them."""
    return "".join(m + "\r" for _, _, m in feed_messages(records, strict))


def feed_messages(
    records: Iterable[PatientRecord], strict: bool = False
) -> list[tuple[datetime, str, str]]:
    """(sent, the collection or document id, message) for every message, in feed order."""
    records = list(records)
    messages: list[tuple[datetime, str, str]] = [
        (e.issued, e.id, encode_episode(r, e, strict)) for r in records for e in r.episodes
    ]
    messages += [
        (d.written, d.id, encode_imaging(r, d, strict))
        for r in records
        for d in r.documents
        if d.kind in NARRATIVE_KINDS
    ]
    return sorted(messages, key=lambda m: (m[0], m[1]))
