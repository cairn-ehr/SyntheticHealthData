# ADRM 2021.1 (HL7AUSD-STD-OO-ADRM-2021.1): what the standard says on the open conformance points

Research only. No repository files were changed.

## How the source was read

- Every page of the wiki space `OOADRM20211` (24 pages) was fetched on 2026-11-28 through the Atlassian REST API
  (`https://hl7v2wgau.atlassian.net/wiki/rest/api/content/{id}?expand=body.view`), no login needed. All pages are dated 2021-07-07.
- The standard's example messages were downloaded from the page attachments
  (`https://hl7v2wgau.atlassian.net/wiki/download/attachments/{pageId}/{filename}`): `REF Examples 1.9 Level 1.zip`,
  `REF Examples 1.9 Level 2.zip` (appendix 6), `FBC.hl7` (appendix 2), `20180807 - Colorectal example.hl7`,
  `20180807 - ProstateExample3-PDF.ORU`.
- SNOMED CT-AU was queried on the CSIRO Ontoserver (`https://tx.ontoserver.csiro.au/fhir`), which answered with
  edition `http://snomed.info/sct/32506021000036107/version/20261130`.
- The static mirror under `hl7.org.au/archive/hl7v2wg/` answered with a redirect and was not read; all quotes are from the Atlassian wiki.
- Quotes are verbatim, including the standard's own typos. "Inference" marks anything that is my reading and not the standard's words.
- The standard has **no dedicated radiology/imaging appendix**. Imaging is covered only by the general ORU rules, section 4.16.2
  (a URL-pointer example) and scattered mentions. That is a finding, not a gap in the reading.

Page URLs (base `https://hl7v2wgau.atlassian.net/wiki/spaces/OOADRM20211/pages/`):

| Short name | Page title | URL suffix |
|---|---|---|
| Ch 1 | 1 Introduction | `720980/1+Introduction` |
| Ch 2 | 2 Patient Administration for Pathology (holds MSH, PID, PV1) | `721019/2+Patient+Administration+for+Pathology` |
| Ch 3 | 3 Datatypes | `720951/3+Datatypes` |
| Ch 4 | 4 Observation Reporting | `721188/4+Observation+Reporting` |
| Ch 5 | 5 Observation Ordering | `720900/5+Observation+Ordering` |
| Ch 6 | 6 Identifiers | `721216/6+Identifiers` |
| Ch 7 | 7 Patient Referral | `721222/7+Patient+Referral` |
| App 1 | Appendix 1 Parsing HL7v2 (Informative) | `721630/Appendix+1+Parsing+HL7v2+Informative` |
| App 2 | Appendix 2 Rendering of reports and display formats (Normative) | `721239/Appendix+2+Rendering+of+reports+and+display+formats+Normative` |
| App 3 | Appendix 3 Common Errors (Informative) | `720921/Appendix+3+Common+Errors+Informative` |
| App 5 | Appendix 5 Conformance Statements (Normative) | `721063/Appendix+5+Conformance+Statements+Normative` |
| App 6 | Appendix 6 Example Messages (Informative) | `720906/Appendix+6+Example+Messages+Informative` |
| App 7 | Appendix 7 Significant changes (Informative) | `721220/Appendix+7+Significant+changes+Informative` |
| App 8 | Appendix 8 Simplified REF profile (Normative) | `720902/Appendix+8+Simplified+REF+profile+Normative` |
| App 10 | Appendix 10 Addressing messages using Australian Profile for Provider Directory Services (Normative) | `720910/Appendix+10+Addressing+messages+using+Australian+Profile+for+Provider+Directory+Services+Normative` |
| Ex-CRC | Example: Structured reporting of colorectal cancer | `720955/Example+Structured+reporting+of+colorectal+cancer` |
| Ex-Pro | Example: Structured Prostate Cancer Histopathology Report | `720957/Example+Structured+Prostate+Cancer+Histopathology+Report` |

Key-word meaning (Ch 1, section 1.5): "“MUST” or the terms "REQUIRED" or "SHALL", mean that the definition is an absolute requirement of the specification."
"SHOULD" is a recommendation that may be departed from for a weighed reason.

---

## REF^I12, simplified REF profile

### 1. RF1-3 Referral type; RF1-1, RF1-2, RF1-6, RF1-7

**Allowed values.** The issue is right: three values. Ch 7, section 7.3.2.3 "RF1-3 Referral type (CE)":

> "This field contains the type of referral. It is loosely associated with a clinical specialty or type of resource. Refer to User-defined Table 0281 - Referral type for allowed values in the Australian context."

User-defined Table 0281 - Referral type: `GRF` General referral, `DRF` Discharge Referral, `NOT` Notification.

RF1-3 is optional (OPT "O") in the RF1 attribute table (section 7.3.2.0). Appendix 8 adds no RF1 rule of its own. No conformance point in appendix 5 mentions RF1.

**Which value for which document.** The standard does **not** define when each value applies. There is no sentence that maps a document kind to GRF, DRF or NOT. What it does say:

- `NOT` unlocks three extra RF1-1 statuses. Section 7.3.2.1: "Additional Values for use in Notifications only (i.e. RF1-3 Referral type is 'NOT')" followed by `I` Interim, `F` Final, `C` Corrected.
- Table 0282 (RF1-4 disposition) includes `FI` "Notification - No further action" and `UHR` "Update Health Record".
- Table 0286 (PRD-1) reads `RP` "Referring Provider / Discharging Provider" and `RT` "Referred to Provider / Discharged to provider", so discharge is an intended use of the same message.
- Ch 7, section 7.1.2: "Together this content provides for the transmission of a comprehensive patient summary for the purposes of referral, discharge summary and transfer of care etc."

Inference, (b) hospital discharge summary to the GP: `DRF^Discharge Referral^HL70281`. It is the only value named for discharge, and it pairs with the discharge wording of the PRD roles and the 373942005 OBR-4 rule (question 5).

Inference, (a) specialist's reply letter to the referring GP: the text supports two readings and picks neither.
- `NOT`: a reply letter is information sent back with no new request. Only `NOT` lets RF1-1 carry `F` Final or `C` Corrected, which is how a finished or corrected letter would naturally be flagged, and RF1-4 has `FI` for it.
- `GRF`: this is what every example message in the standard does, and the examples are in fact specialist-to-GP messages (below).

**What the examples do.** All four REF example messages (appendix 6 bundles, Level 1 examples 1 and 2, Level 2 examples 1 and 2) carry the same RF1:

```
RF1|P^Pending^HL70283|R^Routine^HL70280|GRF^General Referral^HL70281|WR^Send Written Report^HL70282|A^Ambulatory^HL70284|38923D2B-201F-4DB1-9250-BA8D3C4F84F0^Buderim GE Centre Demo^0AE5C60C-A510-43B3-A509-C57F29B2D368^GUID|20170608||20170608223629+1000|S^Second Opinion^HL70336
```

In all four the author (PRD `CP~AP`, a gastroenterology centre) writes to a recipient marked `RT~IR`; three of the four have OBR-4 `183561008^Referal to GP^SCT` and one has `103696004^Referal to specialist^SCT`. There is no example with `DRF` or `NOT`, and no example of a discharge summary as the main body (one Level 2 example forwards a discharge summary as a supporting OBR group, see question 5).

**RF1-1 Referral status.** Required ("R"). Table 0283: `A` Accepted, `P` Pending, `R` Rejected, `E` Expired; plus `I`, `F`, `C` for notifications only. Coding-system string in examples: `HL70283`.

**RF1-2 Referral priority.** Optional. Table 0280: `S` Stat, `A` ASAP, `R` Routine ("for suggested values"). Example: `R^Routine^HL70280`.

**RF1-6 Originating referral identifier (EI).** Required ("R"), length raised to 250. Section 7.3.2.6:

> "This field is similar to the Filler order number in ORU messages and will uniquely identify this referral message across all organisations and the identifier is scoped but the 2nd to 4th components which must reflect the HD of the originating organisation. This may differ from the MSH Sending Application values if the message is sent on by a third party."

So: `<unique id>^<namespace ID>^<universal ID>^<universal ID type>`, the last three being the originating organisation's HD. Corrections reuse it (section 7.6: "this should be stated in a correction to the original message with the same RF1-6 Originating Referral Identifier. Use Correction status in RF1-1 to indicate this.").

**RF1-7 Effective date (TS).** Required, an Australian variation ("R †", "† Australian variation to HL7 V2.4"). Definition: "This field contains the date on which the referral is effective." Appendix 7 lists "RF1-7 Effective Date required." Example value: `20170608` (date only). RF1-8 is empty in the examples and RF1-9 Process date carries `20170608223629+1000`.

Sources: Ch 7 sections 7.3.2.0 to 7.3.2.11, 7.1.2, 7.6; App 7; App 6 attachments.

### 2. NTE, where a "SYNTHETIC DATA" marker may go, and MSH-11

**NTE is disallowed in every message type the standard covers.**

- App 5, conformance point **HL7au:000023** (Senders; Orders, Results, Referrals): "The NTE segment must NOT be used in messages."
- Ch 7, section 7.4.2 "Disallowed segments": "The following segments which are must not be used by senders. Senders cannot assume that the receiver will process this information. Receivers may reject messages containing these segments using the HL7 acknowledgment protocol." The list: ACC, AUT, CTD, DRG, DSC, DSP, GT1, IN2, NTE, PR1.
- Ch 4, section 4.6.1: "NTE segments are not used in the Australian setting but comments about individual results (A single OBX) or a report (All OBX segments under a OBR Segment) are supported by the use of OBX segments with specific LOINC codes."
- Ch 4, section 4.3 (ORU) is softer in wording, "NTE Segments have been removed from under both OBR and OBX segments and SHOULD NOT be used in Australian messages", but HL7au:000023 is the normative "must NOT".

**The simplified REF structure** (App 8, section A8.5, verbatim):

> "For the purposes of compliance with this profile, the REF_I12 structure of chapter 7 is replaced with the following message structure."

```
MSH                                Message Header
RF1                                Referral Information
{PRD}                              Provider Data
PID                                Patient Identification
[{AL1}]                            Allergy Information
{
	OBR                            Observation Request
	{OBX}                          Observation/Result
}
PV1                                Patient Visit
[PV2]                              Patient Visit Additional Info
[{
    ORC                            Common Order
    RXO                            Pharmacy/Treatment Order
    {RXR}                          Pharmacy/Treatment Route
    [{RXC}]                        Pharmacy/Treatment Component Order
    [{OBX}]                        Observation/Result
}]
```

No NTE, no Z segments (HL7au:000023.1: "User defined segments (Z segments) must not be used in messages."). Note the OBR/OBX group is mandatory here and each OBR needs at least one OBX, whereas in the full chapter 7 structure it is optional.

**Where a free-text marker can legitimately go.** The standard has no field for "this is test or synthetic data" other than MSH-11. The places it does provide for free text:

1. **MSH-11 Processing ID** (Ch 2, section 2.1.9.11), required field: "The first component defines whether the message is part of a production, training, or debugging system (refer to HL7 Table 0103 - Processing ID for valid values)." Table 0103: `D` Debugging, `P` Production, `T` Training. "The value used in normal usage is highlighted in blue." and the highlighted row is `P`. The standard gives no further meaning for T or D and no receiver rule for them, but its error table (HL7 Table 0357) includes `202` "Unsupported processing id" / "The Processing ID is not supported.", so a receiver is allowed to reject a non-P message. Every example message in the standard carries `P`.
2. **A comment OBX**, the standard's replacement for NTE (Ch 4, section 4.6.1): "Result Comments are in an OBX segment immediately following the result OBX and report comments are contained in an OBX segment at the end of the report but before the display orientated OBX segments detailed in Section 4.5." Report comments use LOINC 8251-1 to 8270-1; result comments 15412-0 to 15431-0. The standard's example: `OBX|28|FT|8251-1^Generated comment^LN||\.br\May be suggestive of UTI in the presence of symptoms.\.br\||||||F`.
3. **In a REF, an extra OBX in the clinical-information group.** App 8, section A8.8.2: "Further observations which cannot be represented in the structures already provided may use additional OBX observation segments inside the referral clinical information group but must not share the OBX-4 sub ID root with the HL7v2 VMR (i.e. They must not be "1" or start with "1." as this is reserved for the HL7v2 VMR)". Ch 7, section 7.4.1 also says "A minimal referral should include some notes." with `OBX|5|FT|8251-1^Notes^LN|1.1.3|headache\.br\present for a week||||||F`.
4. **The display segment itself.** Whatever is put in an atomic OBX must also be in the display segment: App 8, section A8.8.2, "All atomic information must be redundant in the sense that it must also be represented within the display segments of the same OBR/OBX group."; and HL7au:000008.2 forbids conflicting content between display and atomic data. So a marker added as a comment OBX has to appear in the TXT/HTML/PDF rendering too.

Not suitable: OBR-13 is free text (ST) but is defined as "any additional clinical information about the patient or specimen". OBR-20 takes only the defined `code=value` pairs (AUSEHR, CP, DR, LN, RC). There is no "comment" field in OBR.

Inference: the conformant combination is MSH-11 `T` (or `D`) for machine handling, plus the words in a report-comment OBX (8251-1, FT) and in the display segment for human readers. Whether real receiving software accepts `T` is outside the standard.

Sources: App 5 (HL7au:000023, 000023.1, 000008.2); App 8 sections A8.5, A8.8.2; Ch 7 sections 7.4.1, 7.4.2; Ch 4 sections 4.3, 4.6.1, 4.4.1.13, 4.22; Ch 2 sections 2.1.9.11, 2.1.8.6.

### 3. Character set

**Simplified profile, App 8, section A8.6 "Character Set", the whole section:**

> "All receivers must support ASCII character. Refer to HL7au:00048.3.2.
>
> Character set 8859/1 and UNICODE UTF8 are unsupported by this profile."

Note: the point it cites, HL7au:00048.3.2 (r1), now reads "Deleted. Merged into HL7au:00048.3.1 (r3)".

**Main standard, MSH-18** (Ch 2, section 2.1.9.18; the field is optional and may not repeat):

> "In Australian usage only "ASCII" must be used (unvalued implies "ASCII").  "UNICODE UTF-8" and "8859/1" messages should only be used by specific agreement."

Conformance points (App 5):
- **HL7au:00048.1**: "When MSH-18 is unvalued or valued as "ASCII" the message must contain only characters in the range ASCII 32 to ASCII 127 and cursor return ASCII 13 which must only be used as segment separator."
- **HL7au:00048.3.1 (r3)**: "MSH-18 must only contain one of the following values "", "ASCII" or by site agreement "UNICODE UTF-8", "8859/1" may be used." Comment: "It is hoped to allow "UNICODE UTF-8" in a future version, but this depends on widespread receiver support." and an errata note that the value is `UNICODE UTF-8`, not `UTF-8`.
- **HL7au:00048.3.3**: "The encoding of characters in the message must match the value specified in MSH-18".
- **HL7au:000008.2.4.4.2.17** (Receivers; Results only): "Receivers must support 8859/1 character encoding when specified in MSH-18."

There is one inconsistent passage: Ch 3, section 3.13 (FT) says "It must be either 8859/1 (extended ascii) or UTF-8 ... Support for 8859/1 is mandatory. However, only ASCII characters shall be used in the MSH segment." That is the general ORU text; the simplified REF profile overrides it with "unsupported".

**Escape sequences: all three are forbidden.** Ch 3:
- Section 3.1.1.5: "Variance to HL7 International. The hexadecimal escape sequence (\Xdddd...\) must not be used."
- Section 3.1.1.6: "Variance to HL7 International. The single-byte character escape sequence \Cxxyy\ and multi-byte character escape sequence \Mxxyyzz\ must not be used."
- App 5 repeats this for FT display segments: HL7au:000008.2.4.4.1.08 ("Senders must not use "\Xdddd...\" hexadecimal data escape sequences"), .09 (`\Z`), .13 (`\M`), .14 (`\C`).

**What the standard offers instead.** App 1, section 8 "Unicode characters":

> "In the case where Unicode characters are required for display purposes, an XHTML display segment in ASCII encoding is suggested. In this encoding Unicode characters can be represented in ASCII XHTML using the HTML escape sequences for Unicode characters. The use of any characters greater than 127 is not allowed."

with the example: the cent sign is "&#162;" in the HTML and, HL7-escaped, `\T\#162;`. App 2, section A2.3 says the same: "Unicode characters should be escaped using the standard HTML escape characters".

**So, for "Nguyễn Đức" under the simplified profile:** the name fields (PID-5, PRD-2, XCN names) are ST components and ST is defined (Ch 3, section 3.23) as "Any displayable (printable) ACSII characters (hexadecimal values between 20 and 7E, inclusive...)". There is no conformant way to carry the diacritics in those fields: MSH-18 must be ASCII or empty, 8859/1 and UTF-8 are "unsupported by this profile", and `\X`, `\C`, `\M` are forbidden. (8859/1 could not encode ễ or Đ anyway.) The standard does not say what to do with such a name; it only says the message must be ASCII.
Inference: send an ASCII form in the fields ("Nguyen Duc") and, if the true spelling matters, show it in the HTML display segment as numeric character references (`&#7877;`, `&#272;`, `&#7913;`), which the standard explicitly suggests for display. A PDF display segment is base64 and can show any glyph.

Sources: App 8 section A8.6; Ch 2 section 2.1.9.18; Ch 3 sections 3.1.1.5, 3.1.1.6, 3.13, 3.23; App 5; App 1 sections 2 and 8; App 2 section A2.3; App 3 "Incorrect use of character set in MSH-18".

### 4. PRD-7 identifiers; MSH-4 and MSH-6 for a REF

**PRD rules.**
- Exactly one author and one recipient. **HL7au:00104.1.1**: "There must be exactly one PRD with a PRD-1 value of "AP" (Authoring Provider) in the REF message." **HL7au:00104.2.1**: "There must be exactly one PRD with a PRD-1 value of "IR" (Intended Recipient) in the REF message." PRD-1 repeats, so roles combine (examples: `CP~AP`, `RT~IR`).
- PRD-2 and PRD-7 are conditional ("C†"): "Provider details are required in the PRD segment that is addressing a message (i.e. when PRD-1 includes an "Intended Recipient" - IR)." **HL7au:00104.7.0 (r3)**: "PRD-7 must have at least 1 repeat (for providers receiving electronic communication specified by IR - Intended Recipient in PRD-1)."
- App 10, section A10.1.2.2 goes further when a provider directory is used: "this means that PRD-2 and PRD-7 must be populated for all PRD segments according to the same rules."

**PRD-7 format.** Ch 7, section 7.3.3.7. Components: `<ID number (ST)> ^ <type of ID number (IS)> ^ <other qualifying info (ST)>`.

> "Each identifier must be a qualified provider identifier (meaning that the identifier is specific to a location or indicates what organisation the provider is part of). The field must not be populated with non-location/organisation specific identifiers such as Medicare HPI-I (see HL7au:00104.7.1.3)."

All three components are required when the field is valued: ID "must be valued" (HL7au:00104.7.1.2); type of ID number "must be valued from User-defined Table 0363 - Assigning Authority" (HL7au:00104.7.2.1); other qualifying info "must be a valued from HL7 Table 0203 - Identifier Type" (HL7au:00104.7.3.1). "National identifiers must be used where available, and registered/agreed secure messaging vendor identifiers may also be used where national identifiers are unavailable."

Table 7.3.3.7.1 - Valid PRD-7 component matches (HL7au:00104.7.1.4 makes the pairing mandatory):

| ID number | type of ID number | other qualifying info | Meaning |
|---|---|---|---|
| `049960CT` | `AUSHICPR` | `UPIN` | Medicare provider number (location specific) |
| `8003619900015717@8003621566684455` | `AUSHIC` | `NPIO` | HPI-I at HPI-O |
| `8003621566684455` | `AUSHIC` | `NOI` | HPI-O alone, a referral to a healthcare service |
| `JD455600041` | `Medical-Objects` | `VDI` | vendor directory identifier |
| `X0012345` / `ACC3456700000000` | `Argus` | `VDI` | vendor identifiers |

So `8003...@8003...^AUSHIC^NPIO` and `<provider no>^AUSHICPR^UPIN` in the issue are both right. A bare HPI-I (`^AUSHIC^NPI`) is forbidden in PRD-7 for a receiving provider (HL7au:00104.7.1.3 (r2)), although Ch 6, table 6-1 still shows it as a generic example. Ch 6 footnote: "UPIN must be used for Australian Medicare Provider numbers."

**What the examples do** (they are named "Imperfect Referral Example" and do not follow the table fully):
- author: `0191324T^AUSHICPR` (third component `UPIN` missing)
- recipient: `JD455600041^Medical-Objects` (third component `VDI` missing), the same in all four files.
- PRD-2 uses name type `L`: `MCINTYRE^ANDREW^K^^Dr^MBBS^L`.

**MSH-4 and MSH-6.** HD: `<namespace ID (IS)> ^ <universal ID (ST)> ^ <universal ID type (ID)>`. Both are optional in the MSH table and "Entirely site-defined", then constrained by conformance points:
- **HL7au:000025**: "The sending facility must ensure their MSH-4 Sending facility identifier is unique."
- **HL7au:000043.1** (Orders, Results, Referrals): "MSH-4 – Sending Facility must be filled in with the sending facility HPI-O when sending a message via Secure Message Delivery (SMD) and secured by NASH Certificates. The format must be "registered organisation name in HI service^1.2.36.1.2001.1003.0.<hpio>^ISO" where <hpio> is a 16-digit number."
- **HL7au:00043.3 (r2) / 00043.4 (r2)**: with vendor certificates, MSH-4 and MSH-6 "must match with content of the sender [receiver] as valued in the provider directory".
- **HL7au:00110.2**: "Senders must populate the MSH-4 Sending facility (HD) field components as per the values specified in the provider directory of their secure messaging system being used."
- App 10, section A10.1.1.2: MSH-6 is to be valued "as per the values provided by the secure messaging system's directory that will be used to transmit the message."

So the HPI-O form is `Org Name^1.2.36.1.2001.1003.0.800362xxxxxxxxxx^ISO` (an OID, universal ID type `ISO`), and it is mandatory only for SMD with NASH certificates. Otherwise the HD is whatever the messaging directory publishes. The REF examples use GUIDs in both fields: MSH-4 `Buderim GE Centre Demo^0AE5C60C-A510-43B3-A509-C57F29B2D368^GUID`, MSH-6 `JD Medical^F144C1B5-56C7-43C1-80A4-83AD87D4FE5E^GUID` (MSH-5 empty, MSH-3 `MERIDIAN^MERIDIAN:3.1.4 [win32-i386]^L`). The same HD is reused in RF1-6 and OBR-3.

Sources: Ch 7 sections 7.3.3.0, 7.3.3.1, 7.3.3.7; Ch 6; App 5; App 10 sections A10.1.1, A10.1.2.2; Ch 2 sections 2.1.9.4, 2.1.9.6.

### 5. OBR-4 in the REF profile

**The requirement.** Ch 4, section 4.4.1.4.1 "OBR-4 codes in referral messages":

> "In referral messages the referral summary is indicated by the OBR-4 code, which should be either a child concept of the SNOMED CT-AU concept 373942005 Discharge Summary (record artifact), for hospital discharge or a child of 3457005 | Patient referral (procedure) for provider to provider referral. This OBR/OBX group should contain the VMR data if available. Senders may include older referrals in a REF message but the current referral must appear as the first OBR/OBX group."

It is a "should", not a "must". App 8, section A8.7 then makes the group itself mandatory: "The referral message must contain one OBR/OBX group which is indicated as clinical information as per section 4.4.1.4.1 OBR-4 codes in referral messages which is the main body of the referral." It also requires `PHY` in OBR-24 (A8.7.1: "Senders must place "PHY" into OBR-24"), and the current referral first (HL7au:00100.1 (r2)).

"Child" is used loosely: the standard's own example list (section 4.4.1.4.1.1, "non-exhaustive") includes 373942005 itself and concepts that are descendants but not direct children of 3457005. The list: Discharge summary 373942005; Patient referral to specialist 103696004; Referral to general practitioner 183561008; Referral to hospital 310449005; to physiotherapist 308447003; occupational therapist 308453003; dietitian 103699006; optometrist 308465004; podiatrist 308451001; speech and language therapist 308452008; osteopath 308450000; chiropractor 308449000; dental surgeon 306303000; acupuncturist 103703009; psychologist 308459004; social worker 308440001; pharmacist 306362008. It also lists "Proposed codes" then awaiting NCTS: Hospital discharge summary, Hospital to GP discharge summary, Referral to exercise physiologist, Discharge summary to pharmacist, Discharge summary to community health service, Discharge summary to GP, Enhanced primary care referral.

**Coding-system string.** `SCT`. Table 0396 lists "SCT | SNOMED Clinical Terms", and Ch 4 says "e.g. LN for LOINC and SCT for SNOMED CT". Examples: `103696004^Referal to specialist^SCT`, `183561008^Referal to GP^SCT`. (One older ORU example in Ch 4 uses `SNOMED-CT`; that is not in table 0396.)

**Guidance for a specialist letter or report back to the referrer.** None. The standard names only the two parents (discharge; provider-to-provider referral) and has no "letter", "report" or "correspondence" document type for the main body. What exists:
- The examples model specialist-to-GP messages as a referral: `OBR|1||EFC0152F-...^Buderim GE Centre Demo^0AE5C60C-...^GUID|183561008^Referal to GP^SCT||20170608+1000|201706082236+1000|||||||||0191324T^MCINTYRE^ANDREW^^^^^^AUSHICPR^L^^^UPIN||||LN=EFC0152F-...||20170608223629+1000||PHY|F||^^^20170608+1000|||||0191324T&MCINTYRE&ANDREW&&&&&&AUSHICPR`.
- For supporting groups (not the main body) the examples use LOINC: `18842-5^Discharge Summarization Note^LN` (a forwarded CDA discharge summary; the bundle file has `^L` in OBR-4 and `^LN` in the OBX), `52033-8^General correspondence^LN` and `52070-0^Workers compensation^LN` (Ch 4, section 4.26), and `11820^Capsule Endoscopy Report^AUSMBS`.

**Ontoserver expansion, SNOMED CT-AU 20261130.**

`<<373942005` (11 concepts; the default edition and the explicit AU edition gave the same result):

| Code | Preferred term |
|---|---|
| 373942005 | Discharge summary |
| 1135721000168106 | Hospital discharge summary (AU extension; child of 373942005) |
| 1135761000168101 | Hospital discharge summary to GP (AU; child of 1135721000168106) |
| 1135751000168103 | Hospital discharge summary to community health service (AU) |
| 1135741000168100 | Hospital discharge summary to pharmacist (AU) |
| 551000220107 | Gynaecology discharge summary |
| 601000220109 | Newborn discharge summary |
| 721919000 | Nurse discharge summary |
| 721921005 | Nurse discharge concise summary |
| 721923008 | Obstetrics and gynaecology discharge summary |
| 721917003 | Physician discharge concise summary |

Direct children of 373942005: 551000220107, 1135721000168106, 601000220109, 721919000, 721917003.
So the "proposed codes" of the standard now exist: a hospital discharge summary to the GP is **1135761000168101 | Hospital discharge summary to GP** (FSN "Hospital discharge summary to general practitioner (record artifact)").

`<<3457005` (989 concepts). The full list is saved as
`(session scratch file, not kept) snomed_au_20261130_descendants_3457005.tsv`.
All 16 example codes of the standard are in it (the AU preferred term of 103699006 is "Referral to dietitian"). Direct children (20): Patient referral for socioeconomic factors 41920009; Patient to initiate further contact 413293006; Private referral 183877003; Referral by establishment 307836003; Referral by person 307834000; Referral by service 307835004; Referral for combined healthy eating and physical education program 770749002; Referral for haematuria 417073006; Referral for harmful pattern of substance use 396150002; Referral for overseas medical treatment 704031007; Referral for personal emergency response system 1255511000; Referral for procedure 700274009; Referral of child 275821008; Referral to clinical trial 702475000; Referral to establishment 306101007; Referral to peer support 461481000124109; Referral to person 307837007; Referral to service 306206005; Referral to substance use disorder treatment programme 1254709001; Urgent referral 134403003.
Useful descendants: 103696004 Patient referral to specialist; 183561008 Referral to general practitioner; 310449005 Referral to hospital; 308471005 Referral to cardiologist; 306278007 Referral to endocrinologist; 1100681000168103 Referral to exercise physiologist (AU); 1105921000168104 Referral for Chronic Disease Management - GP services (AU). There is no "enhanced primary care referral" and no "Discharge summary to GP" separate from the hospital one.

**Letter / correspondence / consultation-report concepts.** None is a descendant of either parent (checked with `$subsumes`):

| Code | Preferred term (FSN tag) | Under 373942005? | Under 3457005? |
|---|---|---|---|
| 371530004 | Clinical consultation report (record artifact) | no | no |
| 371545006 | Confirmatory consultation report (record artifact) | no | no |
| 371531000 | Encounter report; FSN "Report of clinical encounter (record artifact)" | no | no |
| 371532007 | Progress report (record artifact) | no | no |
| 445042000 | Hospital outpatient progress report (record artifact) | no | no |
| 721927009 | Referral note (record artifact) | no | no |
| 866144008 | Encounter note (record artifact) | no | no |
| 270425006 | Letter from specialist (procedure; child of 308720009 Letter encounter) | no | no |
| 275693003 | Letter from consultant (procedure) | no | no |
| 445046002 | Correspondence section (record artifact) | not tested; it is a section, not a document type |

A filter of `letter` or `specialist` under `<<419891008 Record artifact` returns nothing; `correspondence` returns only 445046002; `consultation` returns 371530004 and 371545006. 373942005's parent is 422735006 Summary clinical document, which has only one other child, 371535009 Transfer summary report.

Consequence (inference): a specialist reply letter cannot be coded in OBR-4 so that it satisfies the letter of section 4.4.1.4.1 with a "letter" concept. The choices are (i) a referral-hierarchy code as the standard's own examples do, `183561008^Referral to general practitioner^SCT`, which satisfies the rule and reads oddly for a reply; or (ii) `371530004^Clinical consultation report^SCT`, which describes the document correctly and departs from a "should". The standard does not settle it.

Sources: Ch 4 sections 4.4.1.4, 4.4.1.4.1, 4.4.1.4.1.1, 4.26; App 8 section A8.7; App 5 (HL7au:00100.1, 00100.2); App 6 attachments; Ontoserver.

---

## ORU^R01

### 6. MSH-12 Version ID and MSH-21

**The two texts disagree, as the issue says.**

App 5, **HL7au:000040.3** (Senders; Orders, Results):
> "MSH-12 Version ID <internal version ID (CE)> component must be valued as "HL7AU-OO-201701&&L". (Note that the number scheme used in this identifier is HL7 date format: YYYYMM)"

Its comment column says "** errata" with no further text.

Ch 2, section 2.1.9.12, "HL7 Table 01043—Internal Version ID":

| Internal version ID value | Description of use | Profile URI |
|---|---|---|
| `HL7AU-OO-ORM-201701` | "ORM Order messages based on this specification" | `http://ns.hl7.org.au/hl7v2/profiles/HL7AU-OO-ORM-201701` |
| `HL7AU-OO-ORU-201701` | "ORU messages based on this specification" | `http://ns.hl7.org.au/hl7v2/profiles/HL7AU-OO-ORU-201701` |
| `HL7AU-OO-ACK-201701`, `HL7AU-OO-ORR-201701`, `HL7AU-OO-ACK-READ-202001`, `HL7AU-OO-REF-SIMPLIFIED-201706-L1`, `HL7AU-OO-REF-SIMPLIFIED-201706`, `HL7AU-OO-OSQ-202001`, `HL7AU-OO-OSR-202001` | | |

introduced by: "The <internal version ID (CE)> component must be valued as follows to indicate the profile that is being adhered by the sender." The plain `HL7AU-OO-201701` is **not** in table 01043. App 7 lists "MSH-12 Internal Version IDs defined." as a 202101 change, so the table is the newer text; the conformance point kept the older value. The other two components are undisputed: HL7au:000040.1 `2.4`, HL7au:000040.2 (r2) `AUS&Australia&ISO3166_1`.

**What the ORU examples carry.** None carries `HL7AU-OO-ORU-201701`.
- The two newest ORU examples (Ex-CRC and Ex-Pro pages, and the `20180807` attachments): `2.4^AUS&Australia&ISO3166_1^HL7AU-OO-201701&&L`.
- Every other ORU example (Ch 1, Ch 4, App 1, App 2, `FBC.hl7`): the pre-2017 form `2.4^AUS&&ISO3166_1^HL7AU.ONO.1&&HL7AU`.
- The ACK examples in Ch 8 do use the table-01043 style: `HL7AU-OO-ACK-201701&&L`.

So: conformance point and the two current examples say `HL7AU-OO-201701&&L`; table 01043 and the directory URI say `HL7AU-OO-ORU-201701`. The standard does not resolve it.

**MSH-21 Conformance statement ID.** Optional ("O", repeating, table 0449). Ch 2, section 2.1.9.21, HL7 Table 0449 lists `HL7AUSD-STD-OO-ADRM-2021.1` "Australian Diagnostics and Referral Messaging Localisation of HL7 Version 2.4 (2021.1)", plus the 2018.1 and 2017.1 ids.

> "The sender should specify in this field the appropriate version of this specification that the message is compliant with. This field may become a requirement in future versions."

Recommended, not required. No example message in the standard populates MSH-21. (The attribute table gives the field a length of 10, shorter than the 26-character value; the standard does not comment on that.)

Sources: Ch 2 sections 2.1.9.12, 2.1.9.21; App 5 (HL7au:000040.1 to 000040.5); App 7; example pages and attachments.

### 7. MSH-4 for a pathology laboratory

MSH-4 is an HD, optional in the MSH table, "Entirely site-defined" (Ch 2, section 2.1.9.4). The standard shows the NATA form as the usual one and does not make it mandatory.

- User-defined Table 0362 - Sending/receiving facility gives two examples: `Buderim GE Centre^7C3E3681-91F6-11D2-8F2C-444553540000^GUID` "Example sending facility identified with GUID" and `QML^2184^AUSNATA` "Lab example using AUSNATA as coding scheme".
- Ch 3, section 3.14.3 (HD): "The usual Universal ID type in Australian Pathology is AUSNATA" with `ACME Pathology^2184^AUSNATA`, then "Alternatively when SMD is used the HPI-O can be used as follows" with `ACME Pathology^1.2.36.1.2001.1003.0.8003621566684455^ISO`.
- Ch 6, footnote to table 0203: "Pathology Labs are identified using the AUSNATA code with their NATA Organisation Accreditation number."
- Ch 5, section 5.4.1.3: "To ensure uniqueness of the identifying code of the filler number, the pathology provider should use their NATA accreditation number. For example, |Good Health Pathology^123546^AUSNATA|".

Format: `<laboratory name>^<NATA accreditation number>^AUSNATA`.

**A sender without a NATA number.** The standard has no sentence for this case. What it requires regardless: the identifier must be unique (HL7au:000025), and for SMD with NASH it must be the HPI-O OID (HL7au:000043.1, quoted under question 4). The HD rules (section 3.14) say "The second and third components must either both be valued (both non-null), or both be not valued (both null)." The allowed universal ID types (HL7 Table 0301) are: `AUSHICPR`, `AUSHIC`, `AUSDVA`, `AUSNATA`, `AUSLSPN` ("Australian location specific practice number for Diagnostic Imaging"), `DNS`, `GUID` ("Same as UUID"), `HCD`, `HL7`, `ISO`, `L`, `M`, `N` ("Reserved for locally defined coding scheme"), `Random`, `URI`, `UUID`, `x400`, `x500`.

Inference: the standard-supported alternatives are `Name^<guid>^GUID` (its own table-0362 example and the two current ORU examples, `Unassigned^8D9FE669-4710-455D-8B97-811508B616E7^GUID`), `Name^1.2.36.1.2001.1003.0.<hpio>^ISO`, or a local `Name^<id>^L`. For imaging providers `AUSLSPN` is in the table, with no usage text or example. Note the HPI-O goes in as an ISO OID, not as `^AUSHIC`.

The same HD must also qualify OBR-3: Ch 4, section 4.4.1.3, "Messages other than order messages must have the filler order number present and must qualify the identifier using the site identifier (HD components: namespace, universal id, universal ID type of EI) of the authoring organisation". HL7au:000004.1 (r3) requires all four EI components.

Sources: Ch 2 section 2.1.9.4; Ch 3 section 3.14; Ch 5 section 5.4.1.3; Ch 6; Ch 4 section 4.4.1.3; App 5.

### 8. XCN for ORC-12, OBR-16, PV1-9; the CM in OBR-32

**XCN components** (Ch 3, section 3.29):

1. ID number (ST)
2. family name (FN)
3. given name (ST)
4. second and further given names or initials
5. suffix
6. prefix (e.g. DR)
7. degree
8. source table
9. assigning authority (HD) -> `AUSHICPR`
10. name type code (ID) -> `L`
11. identifier check digit
12. code identifying the check digit scheme
13. identifier type code (IS) -> `UPIN`
14. assigning facility (HD)
15. name representation code; 16. name context; 17. name validity range; 18. name assembly order

So the issue's `...^AUSHICPR^L^^^UPIN` is exact: AUSHICPR in component 9, L (legal name) in 10, 11 and 12 empty, UPIN in 13.

Component requirements (section 3.29) and conformance points:
- **HL7au:00044.7.1**: "XCN <ID (ST)> component must be specified and valid according to the identifier scheme of selected by the Identifier type code and Assigning Authority components."
- **HL7au:00044.7.2**: "XCN <assigning authority (HD)> component must be valued and valid."
- **HL7au:00044.7.3**: "XCN <name type code (ID)> component must be valued and valid from HL7 Table 200."
- **HL7au:00044.7.4**: "XCN <identifier type code (ID)> component must be valued with a valid value from HL7 Table 203."
- **HL7au:00044.7.5**: family name surname "must to be valued". **HL7au:00044.7.6**: given name "should be valued".
- The datatype section itself says "should" for name type code and identifier type code; the conformance points say "must".
- Ch 6: "UPIN must be used for Australian Medicare Provider numbers." Section 3.29: "The key identifier for doctors is the Medicare Provider Number as it is specific for a particular address and it must be included for all doctors if possible."

**Examples from the standard.**
- Ch 4, ORU: `PV1|1|O||||||0191322W^ANDERSON^THOMAS^^^DR^^^AUSHICPR^L^^^UPIN|0191322W^ANDERSON^THOMAS^^^DR^^^AUSHICPR^L^^^UPIN` and the same value in ORC-12, OBR-16 and OBR-28.
- Colorectal example: ORC-12 and OBR-16 `419786CW^CRUICE^ANTHONY^^^DR^^^AUSHICPR^L^^^UPIN`; OBR-28 `419786CW^CRUICE^...^UPIN~921198YF^SMITH^MICHAEL^^^DR^^^AUSHICPR^L^^^UPIN`.
- Ch 6, table 6-1: `|2345678P^JONES^SUSAN^W^^DR^^^AUSHICPR^^^^UPIN|` (name type omitted), prescriber `|049960CT^GREEN^Fred^P^^DR^^^AUSHIC^^^^PRES|`, HPI-I `|8003619900015717^SMITH^Helen^S^^Dr^^^AUSHIC^^^^NPI|`, HPI-I at HPI-O `|8003619900015717@8003621566684455^SMITH^Helen^S^^Dr^^^AUSHIC^^^^NPIO|`.
- Older examples (`FBC.hl7`, Ch 1) use `PRN` in PV1-8/9 and ORC-12 and `UPIN` in OBR-16; the 2021 footnote makes `UPIN` the correct one.

**Field notes.**
- PV1-9 (Ch 2, section 2.2.2.9): "In the Australian setting for ORU messaging, the first repeat of this field is used to identify the target provider for each message. A location specific ID of the target provider for this message must be placed in the first repeat and will be unique for each instance of messages to be routed." App 10: "For ORU messages PV1-9 (XCN datatype) is designated as the target provider for the message."
- OBR-16 (Ch 4, section 4.4.1.16), conditional: "When results are sent in an ORU message, an ORC is not required, so the identifying ordering provider must be present in the OBR segment." If both ORC-12 and OBR-16 are valued "both must contain the same value". App 3: "This field is not necessarily the sender or recipient."
- ORC is optional in the ORU structure (`[ORC]`).

**OBR-32 Principal result interpreter is a CM, not an XCN.** Ch 4, section 4.4.1.32. Components: `<name (CN)> ^ <start date/time> ^ <end date/time> ^ <point of care> ^ <room> ^ <bed> ^ <facility (HD)> ^ ...`. Subcomponents of name, separated by `&`: 1 ID number, 2 family name, 3 given name, 4 middle initial or name, 5 suffix, 6 prefix, 7 degree, 8 source table, 9 assigning authority. There is no name-type or identifier-type position, so `^L^^^UPIN` does not apply here.

> "This field identifies the physician or other clinician who interpreted the observation and is responsible for the report content. In the Australian context this field may be used for the billing doctor information."

"This field should be valued where the original authoring provider for the content is known." Optional. Examples: `0191324T&MCINTYRE&ANDREW&&&&&&AUSHICPR` (REF examples); `0341616X&WHITE&MELISSA&&&Dr&MBBS FRACP&AUSHICPR&AUSHICPR` (capsule endoscopy group; AUSHICPR in both 8 and 9); `123457Z&Davidson&David&&MBBS&Dr.` (`FBC.hl7`; no assigning authority, and MBBS sits in the suffix position, not degree); one Ch 4 example just has the text `Reporting Pathologist`.

Sources: Ch 3 section 3.29; Ch 6; Ch 2 sections 2.2.2.7 to 2.2.2.9; Ch 4 sections 4.4.1.16, 4.4.1.28, 4.4.1.32; Ch 5 section 5.4.1.12; App 5 (HL7au:00044.7.x); App 10 section A10.1.2.1.

### 9. Imaging reports as ORU: OBX-3 for narrative text; the display segment

**The display segment is mandatory for every ORU OBR group, not just recommended.**
- App 5, **HL7au:000008** (Senders; Results, Referrals): "The message must contain at least one OBX display segment per OBR/OBX group."
- App 2, section A2.1: "The display segment is mandatory (refer to conformance point HL7au:000008) to assure the contents of the pathology report be interpreted in the context that the pathology provider intended."
- Ch 4, section 4.4.2: "There must be at least one display segment per OBR segment and where there is more than one display type it must contain the same report detail."
- One softer sentence in Ch 4, section 4.5: "All sending systems should make at least one display format available to the user"; the three "must" statements govern.

Rules for it:
- Position, **HL7au:000008.1.5**: "The OBX display segment(s) must be the last in a set of OBX segments in each OBR/OBX group, with the exception of digital signature OBX(s) which may be after the display segments OBXs."
- Identification, **HL7au:000008.1.4**: OBX-3 name of coding system "must be valued "AUSPDI"". **HL7au:000008.1.2**: "The text component of the CE may be blank and only CE1 and CE-3 components need to match."
- Type, **HL7au:000008.1.3**: OBX-2 must match the format. Section 4.5 table: `RTF`, `HTML`, `PDF` -> `ED`; `TXT` -> `FT`; `PIT` -> `FT` (deprecated).
- Form, **HL7au:000008.1 (r2)**: `OBX||FT|TXT^Display format in text^AUSPDI||…` (and the HTML, PDF, RTF equivalents).
- Section 4.5: "For each display format there must be only one 'AUSPDI' OBX segment." and "Due to limitations in receiving systems it is recommended that a text based format be included as one of the available display segments."
- Section 4.5 also allows display-only reports: "in some cases only the display orientated data is transmitted. (In which case the display segment will be the only OBX segment present)".
- Content, **HL7au:000008.2**: no conflict with the atomic OBX data.
- FT display rules, HL7au:000008.2.4.4.1.01 to .14: escape `| ^ & ~ \` as `\F\ \S\ \T\ \R\ \E\`; newlines as `\.br\`; "Senders must limit intended display line lengths to 80 characters."; design for a monospaced font; no `\X`, `\Z`, `\.ce\`, `\M`, `\C`; "Senders must not break FT content into multiple components or repeats."
- PDF rules, HL7au:000008.2.4.1.1 onward: "Documents must be valid according to the PDF/A-1b profile.", embed fonts, no encryption.
- HL7au:00050.1.7 (APUTS rendering) applies to pathology senders only.

The standard has no example of a `TXT^...^AUSPDI` segment in a full message; the only text-format example is the deprecated PIT one. Example endings: `OBX|20|ED|HTML^Display format in HTML^AUSPDI||ECLIPSE&ECLIPSE:3.1.4 [win32-i386]&L^text^HTML^Base64^...` and `OBX|52|ED|PDF^Display format in PDF^AUSPDI||ECLIPSE&ECLIPSE:3.1.8 [win32-i386]&L^application^pdf^Base64^...||||||F`.

**OBX-3 for narrative report text: no code is recommended for imaging.**
- OBX-2: "FT should be used instead of TX" (section 4.4.2.2); **HL7au:000021**: "Data type TX must NOT be used as a value in the OBX-2 Value Type field." Ch 3, section 3.13: text longer than a short single line under 50 characters "should be transmitted using OBX-2 data type of FT".
- OBX-3 is required. Section 4.4.2.3: "The first triplet of the CE data type will contain a universal identifier i.e. LOINC or SNOMED." and "On occasions no code will be defined or available and only the text component of the CE will be valued. Where a coded term exists in a standard terminology then the identifier and coding system name component should be valued."
- The LOINC preference is scoped to pathology: **HL7au:000033**, "In Pathology ORU messages the field OBX-3 "Observation identifier" should, if possible, have values from the LOINC coding system except for display segments and digital signature OBX."
- The one imaging-specific warning, App 3 "CE (Coded Entry) datatype misuse": "Some implementers routinely auto populate the CE.3 component with “LN” for LOINC, even when the identifier used for the value is clearly not a LOINC code. e.g. “|REPORT^Imaging Report^LN|”. In such cases, a “L” should be used to denote a Local code system." So `REPORT^Imaging Report^L` is acceptable and `^LN` on a made-up code is an error.
- Display: Ch 4, section 4.4.3.2, "When an OBX segment contains Free Text (FT) data the value of OBX-3 Observation Identifier is not displayed to the user ... If fillers wish a heading to be displayed in association with FT OBX segments the heading text should be included within OBX-5 as part of the FT data."
- Structure: section 4.4.2.5, "The main sections of dictated reports, such as radiologic studies or history and physicals, are reported as separate OBX segments." OBX-3 + OBX-4 "should be unique in a result".
- Section headings: LOINC 70949-3 "Pathology report.section heading" and 73983-9 "Report.section heading Unspecified body region" (section 4.6.2). Report comments: 8251-1 to 8270-1.

**Radiology examples.** There is no complete radiology ORU example. What exists:
- Ch 4, section 4.16.2 "Radiology", an image link only: `OBX|2|RP|55113-5^Radiology Images^LN||?Parameter1\T\Parameter2=Value2^&https://images.rad.com.au/imageserver&URI^text^html`.
- Ch 3, section 3.13, an FT fragment "from a radiology impression section of a radiology report": `\.in+4\\.ti-4\ 1. The cardio-mediastinal silhouette is now within normal limits.\.br\\.ti-4\ 2. Lung fields show minimal ground glass appearance.\.br\...`
- OBR-24 values for imaging (HL7 table 0074; required by HL7au:000032): `RAD` Radiology, `RUS` Radiology Ultrasound, `CT` CAT Scan, `NMR`, `NMS`, `RX` Radiograph, `CUS`, `OUS`, `VUS`.
- The closest worked narrative report is the capsule endoscopy group in the Level 2 REF bundle: FT heading OBXs with comment LOINCs (`15431-0^^LN` with `\H\Reason for Referral\N\`, `8251-1^^LN` with `\H\Summary\N\`, `8262-8^^LN` with `\H\Test Findings\N\`), each followed by an FT body OBX with a local code and optional SNOMED alternate (`MO_REFERRAL_REASON^^L^410665000^Indication^SCT`, `MO_SUMMARY^^L`, `MO_FINDINGS^^L`), then one `HTML^Display format in HTML^AUSPDI` segment last.

Inference: for an imaging ORU the conformant shape is OBR-24 from the imaging values, narrative as FT OBX segments (one per main section, heading inside OBX-5) with either a real LOINC code or a local code marked `L`, and a final `TXT^Display format in text^AUSPDI` FT segment (or PDF/HTML) repeating the whole report.

Sources: App 5 (HL7au:000008 family, 000021, 000032, 000033); App 2 section A2.1; Ch 4 sections 4.4.2, 4.4.2.2 to 4.4.2.5, 4.4.3.2, 4.5, 4.6, 4.16.2; Ch 3 section 3.13; App 3; App 6 attachments.

### 10. Local codes: `L`, `NATA<number>`, `99zzz`

The standard is inconsistent; three texts apply.

**(a) Table 0396 (Ch 3, section 3.3.3), the general CE rule.** Rows:
- "99ZZZ or L | Local Coding system | Locally defined codes for purpose of sender or receiver. If multiple local codes exist, the format should be 99zzz, where z is an alphanumeric character ..."
- "L | Local Coding system | Locally defined codes for purpose of sender or receiver."
- `NATA<number>` is not a row. But: "This table is not exhaustive and other non-standard coding schemes may be used." and "NOTE 2: HL7 message validation tools should raise a warning when a code from a coding system above cannot be resolved ... Similarly, code systems encountered not found in this table should also raise a warning."

**(b) OBR-4 (Ch 4, section 4.4.1.4), a specific rule for local test codes:**

> "If local coding systems are used should be of a standard format i.e. code^description^NATA#-Version#"

with `|COAG^Coagulation studies^NATA4810-4|` and `|FBE^Full Blood Examination^NATA7816|  - version number not included.` and "The 'NATA3-Version#' indicates the test was done by a specific laboratory using the methods and formats linked to the version number." A "should". The standard also recommends a universal code first: "We recommend the “universal” procedure identifier if available (e.g. SNOMED-CT)."

**(c) OBX-3 (Ch 4, section 4.4.2.3).** No explicit rule on the local coding-system string; the examples use NATA: "Example: 11259-9^Hepatitis C Virus RNA Qualitative^LN^HCVRQL^Hepatitis C Virus RNA Qualitative^NATA2623", and Ch 3 has `14682-9^Creatinine^LN^Cr^Creatinine^NATA2184` and `22664-7^UREA^LN^Cr^UREA^NATA3456-008`. App 3 says to use `L` for a non-LOINC code (quoted under question 9).

Order of codes: **HL7au:000034.1** ("the public (e.g. LOINC) code must appear in the identifier") and **HL7au:000034.2** ("the local terminology must be transmitted in the second CE triplet i.e. the alternate identifier"); HL7au:00044.4.1 (an identifier needs a coding system) and 00044.4.8 (the alternate system must differ from the primary).

**What the examples do** (all three styles, plus one that matches none):
- `XM^CROSS MATCH^NATA2112` (OBR-4, Ch 4)
- `URC^URINE MICRO^L` (OBR-4, Ch 4)
- `URC^URINE MICRO^1001`, `CBC^MASTER FULL BLOOD COUNT^2184` (bare NATA number; matches neither rule)
- `26604007^Full Blood Count^SNOMED-CT^CBC^^AUSNATA.15454` (matches neither rule)
- `MO_SUMMARY^^L`, `MO_CAPSULE_IMAGE^...^L` (OBX-3, REF bundle)
- `99LAB` appears once, in a CWE example in Ch 3.

Reading: for a NATA-accredited laboratory's own codes the standard's stated format is `NATA<accreditation number>[-<version>]`, in OBR-4 by rule and in OBX-3 by example. `L` (or `99zzz` when several local systems must be told apart) is the table-0396 value and the only option for a sender with no NATA number, which is every imaging provider and clinician. Both pass the standard; `NATA####` on a sender that has no such accreditation would be a false statement (inference).

Sources: Ch 3 section 3.3 and table 0396; Ch 4 sections 4.4.1.4, 4.4.2.3; App 3; App 5 (HL7au:000034.x, 00044.4.x).

---

## Not found, or not read

- No sentence defining when RF1-3 is GRF, DRF or NOT.
- No guidance or example for a specialist reply letter, and no REF example whose main body is a discharge summary.
- No rule for MSH-4 when a pathology sender has no NATA number.
- No radiology/imaging appendix and no complete radiology ORU example.
- No recommended OBX-3 code for narrative imaging text.
- No example message populating MSH-21, and none using MSH-11 other than `P`.
- The PDF copy of the standard attached to the space home page was not read (the wiki pages are the same text). The earlier example bundles (REF Examples 1.5 to 1.8) and the `hl7.org.au/archive` mirror were not read.
- The "Expected Displays" PDFs in the REF bundles were not opened; one HTML expected display was read.

## Side notes for the maintainer

- SNOMED CT-AU can be queried from a cloud session through the Ontoserver (ECL `$expand`, `$lookup`, `$subsumes`), edition 20261130 at the time of reading. The stored note that SNOMED CT-AU needs a local session holds for the NCTS download files, not for lookups.
- ADRM attachments download without login from `https://hl7v2wgau.atlassian.net/wiki/download/attachments/<pageId>/<file name>`.
- The standard's REF examples are themselves imperfect against its own rules (PRD-7 without the third component; `Referal` misspelt; one OBR-4 with coding system `L` on a LOINC code), so "the examples do X" is weaker evidence than a conformance point.
