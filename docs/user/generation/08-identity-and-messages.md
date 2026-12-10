# 8. Identity, messages and coding

[Back to the guide](README.md)

This chapter covers who a patient is to the systems that hold them, how the cohort's messages are
shaped, how its contents are coded, and how every file says it is synthetic. The parameters are in
`[identity]` and `[coding]` of `cohort.toml`; the code is `cohort/identity.py` (with the
registration each holder sends under in `sending.py`), `cohort/identifiers.py`, `cohort/hl7.py`
(with its codes in `hl7_codes.py` and the letters in `hl7_letters.py`) and `cohort/database.py`.

## Synthetic identifiers

IHIs, HPI-Is, HPI-Os, Medicare numbers and Medicare provider numbers are **valid in form**: they
pass the check-digit algorithms of the HL7 AU Base profiles (CC0), checked against the profiles'
published examples. No range of these numbers is reserved for synthetic data, so a number can by
chance belong to a real person. That is why every file carries synthetic markers (below), and why
synthetic data must never be mixed with real patient data.

HPI-Os are derived from the organisation's name, so the same synthetic laboratory always has the
same identifier. Batch numbers of vaccines are two letters and four digits, never a real batch.
No telephone numbers are drawn ([chapter 2](02-population-and-practices.md)).

## Identity noise

By default every identity is clean: one record per patient, complete, and the same header on
every message. `--identity-noise 1` adds what real records have, at the rates of `[identity]`;
other values scale them (a multiplier: 40 is used in a test to make rare kinds common). The
patients, their conditions, medicines and results are the same at any setting: only what is known
and held about who they are changes. The noise reaches adults only.

The practice's own record of a patient stays the truth. Around it are **registrations**: the same
person as another holder has them, each with a list of what differs, so a matching or linking
algorithm can be scored. **Every message carries its sender's registration**: the laboratory's
for results, the imaging practice's for imaging, the clinic's for a specialist letter, the
hospital's for a discharge summary.

| What | At noise 1 | Evidence |
|---|---|---|
| A laboratory's registration | Every patient, with the laboratory's own number; the practice's number is not in the message | The ADRM: "Only the sender's identifier(s) and the receiver's identifier(s) should be transmitted" |
| What the laboratory holds | IHI 30%, Medicare number 85%, middle name 40%; family name in capitals at 70% of laboratories | Knobs |
| Where it differs from the practice | Given name 5.4%, family name 1.2% (for a woman usually a former name), date of birth 0.7%, sex 0.02%, a former address 12–45% by age | Agreement between records of one person in linked NSW and WA hospital data (Randall et al., *BMC Med Inform Decis Mak* 2013; Brown et al. 2017); 15% of Australians move in a year (ABS) |
| A second registration at the laboratory | 5% of patients | Knob: US hospital indexes hold 8–12% duplicates; no Australian figure was found |
| A second chart at the practice | 5% of patients | As above |
| Which fields differ in a duplicate | Middle name 58%, an identifier 53%, family name 24%, given name 23%, date of birth 6%, sex 6% | Just et al., *Perspect Health Inf Manag* 2016 (US) |
| Typing errors | Substitution 55%, deletion 17%, insertion 13%, transposition 5%, two errors 10% | The Febrl data generator's defaults |
| No Medicare number; no IHI at the practice | 3%; 15% | 4.8% of residents hold temporary visas that generally carry no entitlement (ABS, June 2025); the IHI share is a knob |
| Date of birth known to the year only, or a default day | 0.2%; 0.4% (1 January, 1 July or 30 June) | The defaults are the national convention (AIHW METeOR 287007); frequencies are knobs |
| Family and given name swapped | 1% of registrations | Knob |
| A person with only one name | 0.3% of patients, only with noise; recorded as the family name with an empty given name | Medicare's convention (Services Australia, Operational Blueprint 011-44110010); the share is a knob |
| Arrives at hospital unidentified | One admission in ten, held as UNKNOWN, UNKNOWN MALE or UNKNOWN FEMALE until identified | Knob, and far more than happens |

The maintainer confirmed the identity-noise knobs on 2026-12-02.

**An imprecise date of birth does not change the person.** What is measured follows the day the
patient was really born; what the laboratory calculates (the eGFR, the reference intervals and
flags of an age) follows the date it was given (issue 45, fixed 2026-12-02). The real date is kept
in the generator only, in no file.

## HL7 messages

Results, imaging, histology and cultures are HL7 v2.4 ORU^R01 messages in `feed.hl7`. Specialist
letters and discharge summaries are REF^I12 messages, in `cohort.sqlite` and, with
`--letters-hl7`, in `letters.hl7`. Both follow the **HL7 Australia localisation, the ADRM
2021.1** (the Australian Diagnostics and Referral Messaging standard). The project implements the
standard but does not reproduce its text. Among other things:

- the AUS profile in MSH-12 and the standard's identifier in MSH-21;
- the laboratory as sending facility and the practice as receiving facility, each as name and
  HPI-O as an ISO OID;
- PID-3 with the MRN, IHI and Medicare number; the GP's Medicare provider number typed `UPIN`;
- a LOINC code, UCUM unit, reference range and flag on each result; UTC offsets on every time;
- ASCII only: a name with an accent is romanised in the message, as on a Medicare card
  ("Nguyễn Đức" is sent as "Nguyen Duc"), and kept as written in the record.

**Two profiles.** `--hl7-profile strict`, the default by the maintainer's ruling of 2026-12-01,
follows the standard fully: no NTE segments (the standard forbids them; the synthetic marker goes
in a report comment, LOINC 8251-1), a display segment in every result group, an imaging report as
its display segment, and a SNOMED CT-AU document type on letters. `--hl7-profile compatible` keeps
the older shape for older readers; it stays available (also ruled on 2026-12-01).

### How the standard was read

The standard's text was read in full on 2026-11-28 (HL7 Australia's wiki, all 24 pages, with the
example messages of appendix 6). Where it is silent, ambiguous or contradicts itself, the project
chose as follows (full table with conformance point numbers in
[docs/cohort.md](../../cohort.md#feedhl7)):

| Point | Choice | Why |
|---|---|---|
| Character set | ASCII always; names romanised | HL7au:00048.1, and appendix 8 says 8859/1 and UTF-8 are unsupported; the escapes that could carry an accent are forbidden |
| Sending facility identifier | HPI-O, never a NATA number | A NATA accreditation number is a claim a synthetic laboratory cannot make, and short numbers would often be a real laboratory's |
| Local codes | Coding system `L` | `L` is the only one a sender with no accreditation can use truthfully |
| MSH-12 of a result | `HL7AU-OO-201701` | What the standard's own current examples carry, though one of its tables lists another value |
| Imaging OBX-3 | Empty (compatible) or the display segment alone (strict) | The standard has no imaging appendix, no complete imaging example and no code for narrative text |
| Letter document type | SNOMED CT-AU 183561008 (referral to GP) for a specialist's letter; 1135761000168101 for a discharge summary | The standard asks for a child of 3457005 or 373942005; SNOMED CT-AU has no letter concept under either, and 183561008 is what the standard's own specialist-to-GP examples carry |
| RF1 of a letter | `GRF` for a specialist's letter, `DRF` for a discharge summary | The standard never says which is for which; DRF is its only discharge value |

**Sharing SNOMED CT-AU codes.** The two SNOMED CT-AU document type codes are the only SNOMED
CT-AU content in a cohort. The maintainer ruled on 2026-12-01 that a data set carrying them may be
shared, provided it is synthetic and holds no real patient data. A strict cohort's manifest
carries the SNOMED CT notice and that caution.

## How the contents are coded

| What | Code system | Notes |
|---|---|---|
| Results | LOINC codes (no LOINC text), UCUM units | Terms of the RCPA SPIA reference sets where they exist; checked against LOINC 2.83 locally |
| Conditions | ICD-11 Foundation entities, read from WHO's API | Some left uncoded on purpose ([chapter 3](03-conditions.md#how-conditions-are-coded)) |
| Medicines | drugref moieties derived from FDA UNIIs; PBS item codes | Some left uncoded on purpose; combinations never coded ([chapter 4](04-medicines.md#strength-directions-and-codes)) |
| Letters' document type | SNOMED CT-AU (strict) or LOINC (compatible) | As above |
| Concept keys | ReportTriage's terminology where it has the concept, else the project's own | So ReportTriage maps them unchanged |
| Organisms, histology diagnoses | Not coded | Coding them would need SNOMED CT-AU's licence |

The project deliberately codes natively in ICD-11, LOINC/UCUM and drugref, and publishes no
crosswalk between terminologies: WHO's ICD-11 licence reserves mappings to a separate written
agreement.

## How every file says it is synthetic

- **HL7 messages** are marked three ways: MSH-11 is `T` (training); the sending application is
  `SHD^SYNTHETIC`; and every report carries the words SYNTHETIC DATA, in a report comment and as
  the first line of the display segment (strict) or in an NTE (compatible).
- **`cohort.sqlite`** has `PRAGMA application_id` 1397244995 ("SHDC"), `PRAGMA user_version` equal
  to the database format, and a one-row `manifest` table constrained to
  `provenance = 'synthetic'`. A reader should refuse a file without them.
- **`manifest.json`** states the seed and parameters, every source's notice, any caution, and that
  no priority bands are generated.
- **Repeatability.** `manifest.content_digest` is a SHA-256 over every table's rows in a fixed
  order, so two cohorts can be compared by their contents rather than their bytes. Each
  collection also has a digest of what a clinician's label on it depends on, so a label kept
  elsewhere is known to be stale when the generator changes the case.

A change to the columns of `cohort.sqlite` raises the database format (now 10: who requested each
collection), and ReportTriage refuses the file until it is told the new format. The
[technical reference](../../cohort.md#cohortsqlite) lists every table and column.
