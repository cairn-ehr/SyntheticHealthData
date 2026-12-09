"""HL7 v2.4 messages shaped to the HL7 Australia localisation (ADRM 2021.1).

The structure follows the ADRM: the AUS profile in MSH-12 and the standard's own id in
MSH-21, national identifiers in PID-3 by assigning authority, clinicians with Medicare
provider numbers typed UPIN, organisations by HPI-O, LOINC with UCUM units in OBX, and ASCII
throughout. The text of the ADRM is not reproduced; docs/cohort.md lists each decision with
the section or conformance point it rests on. Specialist letters and discharge summaries are
sent as REF^I12 (hl7_letters.py), in a separate stream from the laboratory feed. The codes
and fixed values are in hl7_codes.py.

Two profiles. "strict", the default that `write_cohort` and the command line take, follows the
standard: no NTE (HL7au:000023), a display segment in every result group (HL7au:000008), and
the SNOMED CT-AU document type the standard asks for in a referral's OBR-4. "compatible"
keeps the result messages in the shape ReportTriage was first checked against: the synthetic
marker in an NTE, an imaging report as FT segments with no observation code, and a LOINC
document type. The encoders below take the profile as `strict`, and write the compatible
shape when it is not passed.

Every message is marked synthetic: processing ID T (training) in MSH-11, a sending
application of SHD^SYNTHETIC, and the words SYNTHETIC DATA in every report.

LOINC codes are used under the LOINC licence: the notice is in hl7_codes.py.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.hl7_codes import (
    COMMENT_LOINC,
    DISPLAY_TEXT,
    HPIO_OID,
    IMAGING_SERVICES,
    LOCAL_CODES,
    LOINC,
    MSH_TAIL,
    MSH_VERSION,
    NARRATIVE_KINDS,
    PATIENT_AUTHORITY,
    SENDING_APPLICATION,
    SPECIMENS,
    SYNTHETIC_NOTE,
)
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    Episode,
    Panel,
    PatientRecord,
    Registration,
    Result,
)
from synthetichealthdata.cohort.translit import to_ascii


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


def _pv1(gp: Clinician) -> str:
    """PV1, mandatory in the ADRM: an outpatient, and in PV1-9 the doctor the message is for:
    for a result, the GP who requested the test, or the GP a specialist's report is copied to."""
    return "|".join(["PV1", "1", "O", *[""] * 6, _clinician(gp)])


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
    lab, gp = record.laboratory, episode.requested_by or record.gp
    # A report requested outside the GP's practice (a specialist's) is copied to the GP: OBR-28,
    # and PV1-9, the doctor the message is for, is that GP (ADRM).
    copied = gp.practice != record.gp.practice
    copy_to = ["", "", _clinician(record.gp)] if copied else []
    segments = [
        _msh(lab, record.gp.practice, episode.issued, "ORU^R01^ORU_R01", episode.id, MSH_VERSION),
        _pid(record, episode.registration),
        _pv1(record.gp if copied else gp),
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
            *copy_to,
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
    gp = doc.recipient or record.gp  # the GP who requested it: a child's may be another's
    segments = [
        _msh(sender, gp.practice, doc.written, "ORU^R01^ORU_R01", doc.id, MSH_VERSION),
        _pid(record, doc.registration),
        _pv1(gp),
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
