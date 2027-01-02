# Synthetic general-practice cohort

To run it, and to feed it to ReportTriage, see the [runbook](user/manual/runbook.md).
For an explanation of how the data is generated and what it rests on (sources, judgements and
the maintainer's rulings, in date order), written for users and reviewers, see the
[generation guide](user/generation/README.md).

`synthetichealthdata.cohort` draws a cohort of synthetic patients, adults and children
(see Children). Each patient has one record. An adult's holds:
- chronic conditions with onset dates;
- medicines with start dates;
- every blood test the monitoring schedule calls for.

A child's holds their household and their immunisations since birth; for the doses the practice
gave during the history, the practice nurse's notes and the measurements taken at those visits;
the GP's visits for acute illnesses and long-term conditions, with their notes and medicines;
and the reports of the tests those visits send, with the reference intervals of the child's age
(see Children).

The record is the single source of truth. Reports are rendered from it, so they can never
disagree with each other or with the patient's conditions and medicines. This is the
"structured first, then render" design the research report recommends.

```bash
uv run python -m synthetichealthdata.cohort out/ --patients 300 --seed 1 --as-of 2026-11-01
```

## What it writes

| File | Contents |
|---|---|
| `feed.hl7` | One HL7 v2.4 ORU^R01 message per collection, imaging report, histology report or urine culture, oldest first, as laboratories and imaging practices would send them (see below). |
| `letters.hl7` | Only with `--letters-hl7`: one HL7 v2.4 REF^I12 message per specialist letter or discharge summary to the GP, oldest first (see Documents). The same messages are always in `cohort.sqlite`. |
| `context.jsonl` | One line per patient: conditions, medicines and the reason for each collection, and a child's immunisations (see below). |
| `documents.jsonl`, `documents/` | Each note, letter and imaging report, with its facts (see Documents), and in `documents.jsonl` the registration its message was sent under (`registration`: its `n` among the patient's registrations in `context.jsonl`, or null; see Identity noise). |
| `manifest.json` | Seed and parameters, counts (`children` among them: how many, and how many have a parent in the cohort), notices (LOINC, ICD-11, the WHO and CDC growth charts), the content digest, and a statement that no priority bands are generated. |
| `cohort.sqlite` | The whole cohort in one SQLite file, written from the same records (see below). |

### `feed.hl7`

Messages follow the HL7 Australia localisation (ADRM 2021.1), which this project implements
but does not reproduce:
- MSH-12 carries the AUS profile and MSH-21 the standard's id (`HL7AUSD-STD-OO-ADRM-2021.1`).
- The laboratory is the sending facility (MSH-4) and the practice the receiving facility
  (MSH-6), each as its name and HPI-O: `Name^1.2.36.1.2001.1003.0.<HPI-O>^ISO`.
- PV1 marks an outpatient and names the GP the message is for (PV1-9).
- PID-3 holds the MRN, IHI and an 11-digit Medicare number (with the IRN).
- The ordering GP appears in ORC-12 and OBR-16, with a provider number typed `UPIN`. It is
  the patient's usual GP, but for a test sent from a child's visit, where it is the GP the
  child saw that day (and so is PV1-9).
- Each filler number names the organisation that issued it.
- Each OBX carries a LOINC code, a unit coded `UCUM`, a reference range and a flag.
- Every date-time carries its UTC offset.
- Every message is ASCII. A name that is not is romanised in the message, as on a Medicare
  card ("Nguyễn Đức" is sent as "Nguyen Duc"); the record keeps it as written.

LOINC codes appear without LOINC's names or descriptions; the test names are the synthetic
laboratory's own. This project does not distribute LOINC content until the licence is clarified.

Every message is marked synthetic three ways:
- MSH-11 = `T` (training);
- the sending application is `SHD^SYNTHETIC`;
- every report carries the words SYNTHETIC DATA: in a report comment and as the first line
  of the display segment, or in the compatible profile in an NTE.

**Two profiles.** `--hl7-profile strict` is the default (the maintainer's decision of
2026-12-01): it follows the standard on the four points below. `--hl7-profile compatible`
keeps the older shape, which ReportTriage was first checked against and which was the
default until then. ReportTriage reads a strict cohort from its pull request 89
(2026-11-29), which takes the display segment as the report's text and not as a result; an
older reader counts each display segment as a result and needs the compatible profile.

| Point | Strict (the default) | Compatible | What a reader needs for strict |
|---|---|---|---|
| The synthetic marker in a result | a report comment OBX (LOINC 8251-1) | an NTE after each panel | nothing: ReportTriage reads it as a comment and as narrative |
| Display segment in a pathology result | a last OBX `TXT^Display format in text^AUSPDI` with the panel as a text table, lines of at most 80 characters | none | to take it as the report's text (ReportTriage's pull request 89); before it, each is counted as a result |
| Imaging report text | the display segment alone | FT segments, one per line, with an empty OBX-3 | the same: to read the narrative from the display segment |
| Document type of a letter (OBR-4) | SNOMED CT-AU 183561008 or 1135761000168101 | LOINC 11488-4 or 18842-5 | the SNOMED CT-AU licence |

**Sharing a cohort that carries SNOMED CT-AU codes.** The maintainer decided on 2026-12-01
that a data set carrying the two SNOMED CT-AU document type codes may be shared, provided
it is synthetic and holds no real patient data. Every cohort written here is; the decision
does not cover a data set that real patient data has been added to. No other SNOMED CT-AU
content is in a cohort: no descriptions beyond the two preferred terms, no relationships,
no reference sets.

The manifest records the profile (`hl7_profile`). A strict cohort's manifest carries the
SNOMED CT notice, which says a recipient needs the SNOMED CT-AU licence, and a caution that
states the condition above.

**What was decided against the ADRM, and on what evidence.** The standard's text was read in
full on 2026-11-28 (HL7 Australia's wiki, space `OOADRM20211`, all 24 pages, with the example
messages of appendix 6). Section and conformance point numbers are the standard's.

| Point | Decision | Evidence |
|---|---|---|
| Character set | ASCII always; names romanised (`cohort/translit.py`). | HL7au:00048.1: with MSH-18 empty "the message must contain only characters in the range ASCII 32 to ASCII 127". Appendix 8, A8.6: 8859/1 and UTF-8 "are unsupported by this profile". Sections 3.1.1.5 and 3.1.1.6 forbid the `\X`, `\C` and `\M` escapes, so there is no conformant way to send an accented name. |
| NTE | None in a letter. In a result, only in the compatible profile. | HL7au:000023: "The NTE segment must NOT be used in messages", for orders, results and referrals. Section 4.6.1 gives the replacement: a report comment in an OBX, LOINC 8251-1. |
| Display segment | In every letter; in every result group in the strict profile. | HL7au:000008: "The message must contain at least one OBX display segment per OBR/OBX group." HL7au:000008.1.5 puts it last. Section 4.5 allows a report that is its display segment alone. |
| Imaging OBX-3 | Empty (compatible), or the display segment alone (strict). | The standard has no imaging appendix, no complete imaging example and no code for narrative text. Appendix 3 says a made-up code must be marked `L`, never `LN`. |
| MSH-12 of a result | `HL7AU-OO-201701`, unchanged. | HL7au:000040.3 gives this value and the standard's two current ORU examples carry it. Table 01043 lists `HL7AU-OO-ORU-201701`, which no example uses. The standard disagrees with itself. |
| MSH-21 | `HL7AUSD-STD-OO-ADRM-2021.1`. | Section 2.1.9.21: "The sender should specify in this field the appropriate version of this specification". |
| Sending and receiving facility | Name and HPI-O as an ISO OID, for every organisation. No NATA number. | Section 3.14.3: "The usual Universal ID type in Australian Pathology is AUSNATA", then "Alternatively when SMD is used the HPI-O can be used". HL7au:000043.1 gives the OID form. A NATA accreditation number is a claim a synthetic laboratory cannot make, and four- and five-digit numbers would often be a real laboratory's. HPI-Os are derived from the organisation's name (`identifiers.hpio_for`) and are in the `organisation` table. |
| Filler numbers, RF1-6 | Identifier with the issuing organisation's name, OID and `ISO`. | HL7au:000004.1 requires all four components; section 7.3.2.6 requires RF1-6 to be scoped by the originating organisation. |
| Clinician (XCN) | `number^family^given^^^Dr^^^AUSHICPR^L^^^UPIN`. | HL7au:00044.7.3 and 00044.7.4: the name type and identifier type "must be valued". Chapter 6: "UPIN must be used for Australian Medicare Provider numbers." OBR-32 is a CM with no such positions, and is unchanged. |
| Local codes | Coding system `L`, unchanged. | Section 4.4.1.4 prefers `NATA<number>` for an accredited laboratory's own codes; table 0396 gives `L`. `L` is the only one a sender with no accreditation can use truthfully. |
| RF1 of a letter | `P^Pending`, `R^Routine`, and `GRF^General Referral` for a specialist's letter, `DRF^Discharge Referral` for a discharge summary. | Table 0281 has GRF, DRF and NOT, and the standard never says which is for which document. DRF is its only value for a discharge. All four of its example messages are from a specialist to a GP and carry `P^Pending` and GRF. `NOT` (notification) would also be defensible for a reply letter. |
| Author and recipient (PRD-7) | The Medicare provider number (`^AUSHICPR^UPIN`), then the HPI-I at the HPI-O (`<hpii>@<hpio>^AUSHIC^NPIO`). | Table 7.3.3.7.1 lists both forms. HL7au:00104.7.1.3 forbids a bare HPI-I. HL7au:00104.1.1 and 00104.2.1: exactly one AP and one IR. |
| Document type of a letter (OBR-4) | LOINC (compatible); SNOMED CT-AU (strict): 1135761000168101 Hospital discharge summary to GP, and 183561008 Referral to general practitioner for a specialist's letter. | Section 4.4.1.4.1: the code "should be either a child concept of ... 373942005 Discharge Summary ... or a child of 3457005 Patient referral". SNOMED CT-AU (20261130, read on CSIRO's Ontoserver) has no letter or consultation-report concept under either parent: 371530004 Clinical consultation report sits elsewhere. 183561008 is what the standard's own specialist-to-GP examples carry. |

ReportTriage was run against a cohort of this version on 2026-12-01, in both profiles,
with a one-line change of its own that has since merged (its pull request 108): see Checked
against ReportTriage.

### `context.jsonl`

Each line records what the health record knows about a patient, in addition to the results:
- conditions, with ReportTriage's concept keys and ICD-11 entity codes;
- medicines, with concept keys, drugref moieties and PBS items;
- the reason for each collection, and who requested it (`requested_by`, the GP's titled name);
- `risk_factors`: an adult's smoking status on record (`recorded`, `kind`, `status`, `encounter_id`), empty
  where the practice has none;
- `immunisation_status` (`recorded`, `none_recorded`, `declined`, or `not_applicable` for an adult) and
  `immunisations`, oldest first: `given`, `vaccine`, `label`, `dose`, `point`, `brand`, `setting`,
  `batch`, `site`, `given_by` (the nurse's titled name, or null) and `encounter_id`; empty for an adult.

**Coding.** Every condition has an ICD-11 Foundation entity and every single-substance
medicine a drugref moiety (`coding`, with `system` and `code`). A chosen share of rows is
left without its code, because "not yet coded" is a state a consumer must handle; such a row
has `"coding": null` and keeps its label, concept keys and PBS item, which say what it is.
On 300 patients (seed 1), 554 of 592 medicines and 368 of 452 conditions are coded.

| What | How it is coded | Left uncoded | Evidence |
|---|---|---|---|
| Medicine | The drugref moiety of the substance: a UUIDv5 of its FDA UNII, derived as drugref mints it (`identifiers.drugref_moiety`). `[unii]` in `cohort.toml` gives each drug's UNII. | 5% of medicines (`[coding] uncoded_medicines`), and every fixed-dose combination of two substances. | UNIIs read from FDA's GSRS on 2026-11-28 and 29, each the record that bears the drug's name: a salt or ester is coded as its base, a prodrug as itself. Most carry a WHO INN. Eleven do not (aspirin, levothyroxine, glyceryl trinitrate, tiotropium, morphine, codeine and others, marked in `[unii]`): drugref admits them since its gate was widened to a chemical with an INN, a USAN or an RxNorm concept (drugref's issue 26), and each has an RxNorm concept in GSRS. A test holds the derivation to the two ids ReportTriage's seed has (warfarin, digoxin). The 5% is a knob: Australian prescribing software picks from a drug database, and no figure for typed or imported medicines was found. |
| Fixed-dose combination | Not coded: sacubitril with valsartan, insulin degludec with insulin aspart, every combination inhaler, paracetamol with codeine, and oxycodone with naloxone. | Always. | Cairn's coding carries one moiety (its ADR-0059), and a combination has two or three. Premixed insulin aspart with its protamine form is one substance, and is coded. |
| Condition | The ICD-11 Foundation entity in `[conditions]` (a child's in `child_conditions.toml`'s, read from Wikidata: see Children). Hypertension is 761947693 (BA00 Essential hypertension), dyslipidaemia 1191191920 (the block 5C80–5C8Z). Chronic low back pain is 1815305992 (ME84.2 Low back pain), depression and anxiety the blocks 6A70–6A7Z and 6B00–6B0Z, ischaemic heart disease the block BA40–BA6Z. | Type 2 diabetes 3%, chronic kidney disease, kidney failure and dialysis 23%, asthma 37%, COPD 19%, the others 15% (`[coding.uncoded_conditions]`). | Entities read from WHO's ICD-11 API on 2026-11-28 and 29: WHO indexes "hypertension NOS" to BA00 and "dyslipidaemia NOS" to that block. In 84 Victorian general practices in 2021–22 the diagnosis was free text for 2.6% of patients with type 2 diabetes, 22.6% with CKD, 36.7% with asthma and 18.8% with COPD (Canaway et al., *BMC Med Inform Decis Mak* 2024;24:155, doi:10.1186/s12911-024-02560-w, Table 1). The study did not cover the other conditions; 15% is a judgement between its figures. |

Set a share to 0 for a fully coded cohort.

### Identity noise

By default every identity is clean: one record for each patient, complete, and the same
header on every message. `--identity-noise 1` turns on what real records have, at the
rates of `[identity]` in `cohort.toml`; other values scale them. The rates marked as knobs
below were confirmed by the maintainer on 2026-12-02. The patients, their conditions,
medicines and results are the same at any setting: only what is known and held about who
they are changes. It is off by default because it changes what a message's PID carries.
ReportTriage was run against it on 2026-11-29 and 2026-12-01 (see Checked against
ReportTriage): it reads every message. Two things follow the setting. With noise, a few
people have only one name (below). And where the date of birth is recorded imprecisely,
the laboratory calculates with the age that date gives (below), so an eGFR can differ by
1 from the same seed's without noise. The noise reaches adults only: a child has no
registration, no second chart and an exact date of birth, and the same parent, doses and
growth at any setting. One thing about a child follows a parent's: the family name, where
the parent has only one name (below), and the Medicare number, where the parent has none.

The practice's own record of a patient stays the truth, and `person_id` names the person.
Around it are **registrations**: the same person as another holder has them, each with a
list of what differs (`differences`), so a matcher or a resolver can be scored.

**Every message carries its sender's registration.** A holder sends under its own number,
name, address and identifiers for the patient, and the row of what it sent says which
registration that was (`collection.registration_n`, `document.registration_n`):

| Message | Sent under |
|---|---|
| A collection's results; a histology report; a urine culture | The laboratory's registration that was current on the day of collection |
| An imaging report | The imaging practice's registration (kind `imaging`). An echocardiogram is reported by the heart clinic, and is sent under the clinic's |
| A specialist's letter | The clinic's registration (kind `clinic`): one for each clinic the patient attended |
| A discharge summary | The hospital's registration (kind `hospital`). A patient who arrived unidentified has two at the hospital: the placeholder, which ends on the day they were identified, and this one, which begins on it |
| A progress note | None: it is written in the practice, and is not a message |

A letter and a discharge summary are printed from the sender's system, so their heading
("Re: …, DOB …", "Patient: …, DOB …") and the name the writer calls the patient by are the
sender's registration too, and agree with the PID. A date of birth the sender knows only
to the year is written as the year. The rest of a document's text, and its facts, are the
practice's truth; the one other thing the noise adds is a discharge summary's account of a
patient who arrived unidentified (below). An imaging, histology or culture report has no
heading: the patient is named in the PID only.

| What | At noise 1 | Evidence |
|---|---|---|
| A laboratory's registration | Every patient has one, with the laboratory's own number. It is what each pathology message carries in PID: the practice's number is not in the message. | The ADRM: "Only the sender's identifier(s) and the receiver's identifier(s) should be transmitted". |
| What the laboratory holds | IHI 30%, Medicare number 85% (30% of those without the reference number), middle name 40%; family name in capitals at 70% of laboratories | Knobs. The ADRM says the IHI "should be sent"; no figure for how often it is was found. |
| Where it differs from the practice | Given name 5.4% (a short form for some), family name 1.2% (for a woman usually a former name), date of birth 0.7%, sex 0.02%, a former address 12–45% by age | Agreement between records of one person in linked New South Wales and Western Australian hospital data (Randall et al., *BMC Med Inform Decis Mak* 2013; Brown et al. 2017); 15% of Australians move in a year (ABS). |
| A second registration at the laboratory | 5% of patients: from some day on, their results arrive under a new number, with fields changed | United States hospital indexes hold 8–12% duplicates; no Australian figure was found. A knob. |
| A second chart at the practice | 5% of patients: a registration of kind `duplicate`, with nothing in it | As above. |
| An imaging practice's, a clinic's and a hospital's registration | One for each that sent something about the patient, and a hospital's for every patient it admitted, each with the holder's own number. It holds and differs as a laboratory's does, at the same rates. An imaging practice's or a clinic's begins (`valid_from`) on the day of its first message | Knobs: the laboratory's rates, as no figures for the other holders were looked for. A clinic or a hospital that bills Medicare may hold more identifiers than this. |
| Family and given name in each other's place | 1% of registrations of every kind but `unidentified`: `differences` has "name order: family and given names in each other's place" | A knob. It is commonest where the family name is conventionally written first, which the cohort does not model. |
| A person with only one name | 0.3% of patients, and only with noise. The practice records the name as the family name and leaves `given` empty (`""`, never null). 30% of their registrations elsewhere hold it another way: in both fields ("given: the only name repeated"), or as the given name beside a placeholder family name `-` ("family: a placeholder", "given: the only name"). PID-5 of a person held under one name is that name alone | The convention is Medicare's: "Key the name in the Family Name field … make sure other name fields are blank" (Services Australia, Operational Blueprint 011-44110010). The AIHW METeOR guide for use of "Person—family name" is recalled as saying the same and was not checked. Every share is a knob. |
| Which fields differ in a duplicate | Middle name 58%, an identifier 53% (mistyped, an expired card, or none), family name 24%, given name 23%, date of birth 6%, sex 6% | Just et al., *Perspect Health Inf Manag* 2016, confirmed duplicates in a United States index. |
| Typing errors | Substitution 55%, deletion 17%, insertion 13%, transposition 5%, two errors 10% | The Febrl data generator's defaults. |
| No Medicare number; no IHI at the practice | 3%; 15% | 4.8% of residents hold temporary visas that generally carry no entitlement (ABS, June 2025); the IHI share is a knob. |
| Date of birth known to the year only, or a default day | 0.2%; 0.4% (1 January, 1 July or 30 June) | The defaults are the national convention (AIHW METeOR 287007). Frequencies are knobs. `birth_precision` says which. |
| A patient who arrives at hospital unidentified | One admission in ten: a registration of kind `unidentified`, held by the hospital under UNKNOWN, UNKNOWN MALE or UNKNOWN FEMALE and its own number, with a guessed year of birth (out by up to 7 years) and nothing else. It runs from the day of admission (`valid_from`) to the day the patient was identified (`valid_to`), that day or one of the next two | A knob, and far more than happens: no figure was looked for, and how a hospital writes the placeholder varies. |

The discharge summary of such an admission says how the hospital first held the patient
("registered as UNKNOWN, UNKNOWN MALE (hospital number …); identified on …, and the records
were merged"), and its facts have `admission.arrived_as`. No message is sent under the
placeholder: the hospital's own results are not in the feed. The summary itself is written
after the patient was identified, and is sent under the hospital's own registration.

A person with one name has no middle name, no twin or same-name relative in the cohort, and
a next of kin who does not share the name. Their one name is the given name the same seed
gives them without noise. They can be a parent, and their one name is then the child's
family name: Emma, the child of Eric, is Emma Eric (the maintainer's decision of
2026-12-02, who sees patients with a single name; issue 47. Before it such an adult was
never a parent, so a few children had another parent with noise than without). The
decision has a second part that the cohort does not need yet: where a parent has more
names and the practice knows only one, the child's family name stands in as "son of" or
"daughter of" that name. Every one-name person of a cohort truly has one name.

A person whose date of birth is recorded imprecisely is still as old as they are. What is
measured follows the day they were born: the creatinine, the urea that rises with it, and
every other value are those of the same seed without noise, as are their conditions,
medicines, allergies and visits (issue 45; before 2026-12-02 the creatinine followed the
recorded date, and moved by about 1 µmol/L on some days). What the laboratory calculates
follows the date it was given, the recorded one: the eGFR, from the creatinine and the age
by that date, and the reference intervals and flags of that age. So does what the GP does
with an eGFR: stage 5 kidney disease goes on record by the eGFR as reported. The day they
were born is kept in the generator only (`Person.true_birth_date`) and is in no file.

Each of these registrations is drawn from a random stream of its own, named by its holder.
Adding them changed nothing else of a cohort with noise: the patients, the laboratory's
registrations, the second charts and the placeholders are what they were, in the same
places (`n`), apart from the registrations that now hold the names swapped and the people
who now have one name. The new registrations follow the old ones.

Not done: a rate of swapped names that follows where a name comes from; a third way a
one-name person is held, with a word such as ONLYNAME in the given name field, which some
claiming software is said to ask for (not checked); different rates for what a hospital or a
clinic holds.

### `cohort.sqlite`

One file for one cohort, written once: it is written as `cohort.sqlite.partial` and renamed
when complete. Open it read-only (`sqlite3 -readonly`, or the URI `file:…?mode=ro`). To
change a cohort, generate it again. The text files are written from the same records, and a
test holds them equal to what the database gives.

**It says it is synthetic.** The identifiers in it are valid in form, so the marker is inside
the file, and a reader should refuse a file without it:
- `PRAGMA application_id` is `1397244995` (`0x53484443`, "SHDC");
- `PRAGMA user_version` is the database format, now `11`. Format 11 added the `risk_factor` table
  (an adult's smoking status on record; alcohol has its place in it but is not drawn yet).
  Format 10 added who requested each
  collection (`collection.requested_by_id`: the patient's usual GP, or for a test sent from a
  child's visit the GP the child saw that day), and came with a child's telephone contacts (an
  `encounter` with the mode `telehealth` and the reason `results review`, and its note).
  Children's reports (pull request 3) changed no column and so no format: they added a child's
  collections and narrative reports, a child's encounters with the reason `results review`, and
  the `reason_stopped` `resistant organism on culture`. Format 9 added a condition's `resolved` (a
  child's eczema, asthma or food allergy that remitted). Format 8 added a child's GP visits for
  acute illness (the encounter reasons `acute illness` and `review`), their notes, short courses
  of medicine (`reason_stopped` `course completed`) and the observation kind `temperature`. Format
  7 added children: the `immunisation` table and `immunisation_history` view, a patient's
  `immunisation_status` and the relation `child`, a clinician's `role` (a practice nurse has no
  provider number), the observation kinds `height` and `head_circumference`, the encounter reason
  `immunisation`, and the manifest's `children` and `immunisations`. Format 6 added a document's
  `registration_n`, the registration kinds `imaging`, `clinic` and `hospital` (and their counts in
  the manifest's `registrations`), and allowed an empty `given` for a person with one name. Format
  5 added a patient's `gender`, `preferred_name` and `next_of_kin`, a registration's `valid_to`
  and its kind `unidentified`, and the observation kinds of a hospital's results. Format 2 added
  the manifest's `imaging_findings` and the `imaging_finding` view; format 3 added the
  `letter_message` table; format 4 added a medicine's `form`, `strength` and `directions`, the
  `organisation` table, a patient's `indigenous_status`, `concession_card`, `death_date` and
  `allergy_status`, a medicine's `reason_stopped`, the `allergy`, `registration`, `encounter` and
  `observation` tables, a patient's `heart_failure_type`, a patient's `person_id`, `middle`,
  `birth_precision`, `relative_of` and `relation`, a collection's `registration_n`, and the
  manifest's `hl7_profile`, `practices`, `gps`, `deceased`, `registrations`, `relatives` and
  `encounters`. A table or column is added by raising it;
- the one-row `manifest` table has `CHECK (provenance = 'synthetic')`.

All tables are `STRICT`. Dates and date-times are ISO 8601 text; date-times carry their UTC
offset, as in the feed. JSON columns hold JSON text. Foreign keys are declared, but SQLite
enforces them only on a connection that has run `PRAGMA foreign_keys = ON`. LOINC appears as
codes only. There are no priority bands.

| Table | One row for | Columns |
|---|---|---|
| `manifest` | the cohort | `database_format`, then every key of `manifest.json` under the same name (nested values as JSON), including `content_digest` |
| `organisation` | a practice, laboratory, clinic or hospital | `name`, `hpio` (derived from the name, so always the same for it) |
| `clinician` | a GP, specialist, reporting doctor or practice nurse | `id`, `family`, `given`, `provider_number` (empty for a nurse), `hpii`, `practice` (an organisation's name), `role` (`doctor` or `practice_nurse`; the file refuses a nurse with a provider number and a doctor without one). Provider numbers are random and may repeat, so a clinician is identified by `id` |
| `patient` | a patient | `id` (the MRN), `person_id` (the person: the same as `id`, and as the `person_id` of each of their registrations), `family`, `given` (empty for a person with only one name, which is then `family`), `middle`, `sex`, `gender` (`male`, `female` or `non-binary`), `preferred_name`, `next_of_kin` (JSON: `family`, `given`, `relationship`, and `patient_id` where they are a patient of the cohort), `birth_date`, `birth_precision` (`day`, `year` or `default`), `relative_of`, `relation` (`twin`, `same_name` or `child`; a child whose parent is not in the cohort has none), `immunisation_status` (`recorded`, `none_recorded`, `declined` or `not_applicable`), `heart_failure_type` (`reduced`, `preserved` or null), `street`, `suburb`, `state`, `postcode`, `indigenous_status` (1, 2, 3, 4 or 9), `concession_card` (`PCC`, `CSHC`, `HCC` or null), `death_date`, `allergy_status`, `gp_id`, `laboratory`, `ckd_stage_at_start` |
| `registration` | the same person as another holder has them (see Identity noise) | `patient_id`, `n`, `person_id`, `kind` (`laboratory`, `duplicate`, `unidentified`, `imaging`, `clinic` or `hospital`), `holder`, `id` (the holder's number), `hl7` (its PID-3 authority and type), `family`, `given` (empty for a person held under one name), `middle`, `sex`, `birth`, `ihi`, `medicare`, `street`, `suburb`, `state`, `postcode`, `valid_from`, `valid_to`, `differences` (JSON list) |
| `patient_identifier` | an identifier of a patient | `patient_id`, `n`, `system`, `value`, `hl7` (the PID-3 assigning authority and type, MRN only) |
| `condition` | a condition | `patient_id`, `n`, `concept` (ReportTriage's key), `label`, `icd11_entity`, `onset`, `resolved` (the day it was recorded as resolved; empty while current) |
| `medication` | a medicine | `patient_id`, `n`, `drug`, `drug_class`, `drugref`, `pbs_item`, `form` (as the PBS item words it), `strength`, `directions`, `started`, `stopped`, `reason_stopped` |
| `allergy` | a line of the allergy and adverse reaction list | `patient_id`, `n`, `substance`, `category`, `substance_group`, `kind`, `reaction`, `severity`, `source`, `recorded`, `drugref` |
| `medication_concept` | a concept key of a medicine | `patient_id`, `medication_n`, `n`, `concept` |
| `collection` | a collection | `id`, `patient_id`, `registration_n` (the registration its message was sent under, or null for the practice's record), `collected`, `issued`, `reasons` (JSON list), `content_digest`, `requested_by_id` (the clinician who requested it: the usual GP, or for a test sent from a child's visit the GP seen that day) |
| `panel` | a panel of a collection | `collection_id`, `n`, `code`, `title`, `section`, `specimen` |
| `result` | a result | `collection_id`, `panel_n`, `n`, `analyte`, `code`, `code_system` (`LN` LOINC, `L` the laboratory's own), `value`, `unit`, `reference_low`, `reference_high`, `flag`, `comparator` |
| `document` | a note, letter, imaging report or narrative pathology report | `id`, `patient_id`, `registration_n` (the registration its message was sent under, or null for the practice's record: every progress note, and every document without identity noise), `kind` (`progress_note`, `specialist_letter`, `imaging_report`, `pathology_report`, `discharge_summary`), `specialty`, `written`, `author_id`, `recipient_id`, `title`, `text`, `facts` (JSON) |
| `encounter` | a visit to the GP, a telehealth consultation, or a child's visit to the practice nurse for immunisation | `id`, `patient_id`, `occurred`, `clinician_id`, `mode` (`in_person` or `telehealth`), `reason` (`pathology request`, `results review` (also a child's visit or telephone call that answers a result), `consultation`, `immunisation`, and a child's `acute illness` and `review`), `document_id` (the note written at it) |
| `observation` | something measured | `patient_id`, `n`, `taken`, `kind` (`blood_pressure`, `heart_rate`, `lvef`, a child's `weight`, `height`, `head_circumference` and `temperature` (unit `Cel`), and a discharge summary's hospital results: `hospital_creatinine`, `hospital_potassium`, `nt_probnp`, `weight`, `hospital_crp`, `hospital_white_cell_count`, `curb65`), `value`, `value2` (diastolic, for a blood pressure), `unit`, `encounter_id`, `document_id` |
| `risk_factor` | a status the practice has on record for an adult | `patient_id`, `n`, `recorded`, `kind` (`smoking`; `alcohol` is not drawn yet), `status` (`current`, `former` or `never`; for alcohol `does_not_drink`, `within_guideline` or `above_guideline`; the file refuses a status of the other kind), `encounter_id` (the visit it was recorded at). An adult with none has no row |
| `immunisation` | a dose given to a patient, oldest first (`n`) | `patient_id`, `n`, `given`, `vaccine` (the schedule's key), `label`, `dose`, `point` (the schedule point), `brand`, `setting` (`practice`, `other_provider`, `school` or `hospital`), `batch`, `site`, `given_by_id` (the nurse), `encounter_id` (the visit, for a dose given at the practice). The file refuses a dose listed twice (`vaccine`, `dose` and `point` are unique within a patient), a `dose` below 1, a `batch` without its nurse and visit or for a dose given elsewhere, and a `site` without a `batch` |
| `message` | an HL7 message | `seq` (place in the feed), `sent`, `collection_id` or `document_id`, `hl7` |
| `letter_message` | a specialist letter or discharge summary as REF^I12 | `seq` (place in `letters.hl7`), `sent`, `document_id`, `hl7` |

`message.hl7` holds each message's bytes as sent, ending in its carriage return.
Concatenating them in `seq` order gives `feed.hl7` byte for byte. A consumer reads results
from the message, because its HL7 reader is what will meet a real laboratory. The `result`
table is the generator's statement of what each message means. Use it to ask questions, and
to test that a reader got the meaning out of the message.

**Views:**
- `feed`: the messages in order.
- `collection_condition`, `collection_medication`: for each collection, the conditions and
  medicines the record held on the day it was collected.
- `incidental_finding`: the documents that carry an actionable finding, with it as JSON. A
  urine culture that grew an organism is one of them, though its finding is the answer to
  the request and not incidental.
- `imaging_finding`: one row per planted finding, actionable or decoy, in imaging and in
  narrative pathology reports: `document_id`,
  `patient_id`, `title`, `written`, `key`, `finding`, `actionable` (1 or 0), `placement`
  (`conclusion` or `findings_only`), and `details` (the whole fact as JSON).
- `immunisation_history`: every dose, newest first within each patient, as a reader shows them.
- `gp`: the GPs, with provider numbers and their number of patients (a nurse is no one's usual GP, so none is listed).

```sql
SELECT drug FROM collection_medication WHERE collection_id = 'SHD000002-001';
```

**Content digest.** Two SQLite files with the same rows need not be the same bytes, so
"same seed, same cohort" is tested on the rows. `manifest.content_digest` is SHA-256 over
every table except `manifest`, in the order `organisation`, `clinician`, `patient`,
`registration`, `patient_identifier`, `condition`, `medication`, `allergy`,
`medication_concept`, `collection`, `panel`, `result`, `document`, `encounter`,
`observation`, `immunisation`, `message`, `letter_message`. For each table it hashes the
table name and a newline, then each row ordered by primary key, as a JSON array (sorted
keys, no ASCII escaping, BLOBs as hex) followed by a newline.
`synthetichealthdata.cohort.database.content_digest` computes it.

A **collection's `content_digest`** covers what a clinician's label on it depends on:
- its message;
- the conditions and medicines held that day;
- the digest of the patient's previous collection, and so all of their earlier results.

A label kept elsewhere, keyed by collection id and this digest, is known to be stale when
the generator changes the case.

### Documents

Every document is rendered from the patient's record as it stood on the day it was written,
so it quotes that day's results and medicines and cannot contradict the record.

| Document | When | Content |
|---|---|---|
| GP progress note | A few days after the latest routine results | Chronic condition management review in S/O/Results/A-P form: problems, medicines with strength and dosing, smoking (the status on record and its date, or "not recorded"), BP and pulse, results (HbA1c as `7.6% (60 mmol/mol)`), and a plan per problem. It names GPCCMP item 967 from 1 July 2025, and GPMP item 732 before that. A patient with no chronic condition has a plain "Results review" instead, with no item. |
| Renal ultrasound | Early in the history, for CKD G3b and worse; 1 to 4 weeks after a diagnosis made during the history | Kidney lengths, echogenicity, obstruction. May carry a planted finding (see below). Normal for 0.8 of those after a new diagnosis. Large kidneys full of cysts where the record has polycystic kidney disease (no planted finding among them), small unequal scarred ones where it has reflux nephropathy. |
| GP's notes of a new chronic kidney disease | At the diagnosis, when it is found during the history, and 2 to 4 weeks later where an NSAID was stopped | The eGFRs the diagnosis rests on and the uACR, as printed; the stage, the tests requested, what is stopped and started, the action plan. The pain management review: what the NSAID was taken for, and the alternatives. |
| Urine microscopy and culture at a new chronic kidney disease | With the tests of the diagnosis | The request asks for casts: none seen, no growth, and no red cells but in some adults of a remote community who had post-streptococcal glomerulonephritis as children (until issue 120). |
| GP's notes, urine microscopy and ultrasound of an IgA nephropathy found during the history (`-NOTE-GN1` to `3`, `-GNU-1`) | The first visit, the visit about the results, the visit about the nephrologist's second letter; the two reports between the first and second | Visible blood or a dipstick and the tests asked for; the results, the referral, an NSAID stopped; the diagnosis with KDIGO's stage, an ACE inhibitor or ARB started or why not, the action plan. Dysmorphic red cells, casts in 3 of 10, no growth. No document names the disease before the second letter, but as "to be considered". |
| Nephrology letters of an IgA nephropathy | 4 to 10 weeks after the referral, 2 to 4 weeks after the biopsy, 3 to 5 months after the diagnosis | One nephrologist: a biopsy planned; its result (glomeruli, Oxford score) and the advice; prednisolone with what goes with it, or an SGLT2 inhibitor. They stand in place of the letter for an eGFR below 30. |
| GP's notes and urine microscopy of an ANCA-associated vasculitis found during the history (`-NOTE-AAV1` to `4`, `-AAVU-1`) | The first visit, the visit about the creatinine two working days later, the visit within a week of the discharge, the kidney review 90 days or more after the admission; the report 2 to 3 days after the collection | Weeks of tiredness and weight loss and the tests asked for; the results, "?ANCA vasculitis", to hospital the same day, what is not to be taken; the disease on the problem list with its antibody; chronic kidney disease with KDIGO's stage and the action plan, or kidneys that recovered. Dysmorphic red cells with casts, no growth. No document names the disease before the discharge summary. |
| Discharge summary and nephrology letters of an ANCA-associated vasculitis | The day of the discharge, 8 to 16 days after the admission; 6 to 8 weeks and about 6 months after it | The summary, laid out as the others: the disease by its antibody, the biopsy, methylprednisolone and rituximab, the creatinine at its highest and at the discharge, the medicines new, withheld and ceased, and three actions for the GP, some in the course only. One nephrologist's letters: what was restarted and what stays stopped; remission, and the stage where chronic kidney disease is on record. They stand in place of the letter for an eGFR below 30. |
| GP's notes of a new atrial fibrillation (`-NOTE-AF1` and on) | At the diagnosis, when the GP finds it during the history; 3 to 10 days after a hospital that found it (up to 13 where those days are not free), and on the day the GP sent the patient there; 4 to 8 days later with the results; 2 to 4 weeks after an NSAID was stopped for the anticoagulant; at the review, 3 to 14 days after the echocardiogram, and never within 14 days of the start of a medicine for the rate; the first free working day after the report of a kidney test below the limit of the anticoagulant taken | The symptom or the irregular pulse, the ECG done in the practice, a medicine for the rate, the tests requested; the results, with those outside their interval named and what is done about each, the CHA2DS2-VA and HAS-BLED scores with their items, an anticoagulant started or the reason why not, what stops; the pain management review, as after a new chronic kidney disease; the conclusion of the echocardiogram with what is done about it, the pulse and what goes on; the eGFR and the anticoagulant that takes over. Where the pulse is below 50, what is done about it, and within two weeks a visit for the pulse alone where no other is due. Around a hospital: the ECG and "to the emergency department today", with no treatment and no test; then what the hospital found, started and stopped, an NSAID it stopped that is still taken, and what is left to decide. A visit on the day of the yearly review is on that one note. |
| Emergency department discharge summary of an adult (`-ED-1`) | On leaving the department that finds a new atrial fibrillation and sends the patient home | Who sent the patient in, the symptom, the examination, the ECG, blood count, kidneys and troponin, the medicine given, what is started and stopped, the usual medicines, and what the GP is asked for: thyroid function, an echocardiogram and, where none was started, the talk about an anticoagulant. |
| Echocardiogram | With heart failure, but not in the 24 months after one for a new atrial fibrillation; 2 to 6 weeks after a new atrial fibrillation, however recent the last one | LVEF (reduced or preserved), diastolic function, left atrium (dilated in AF). May carry a planted finding (see below). One for a new atrial fibrillation looks for an atrial thrombus and keeps what an earlier one found. For atrial fibrillation without heart failure, a form of its own: a normal left ventricle, a left atrium mildly or moderately dilated, no significant valve disease. |
| Cardiology letter | 2–6 weeks after the echo | Diagnoses, medicines, investigations, an impression quoting the echo, and recommendations. |
| Nephrology letter | 1–2 months after eGFR first falls below 30 | The cause: the named one on the problem list, or else read off it (diabetes, hypertension, uncertain). Recommendations depend on the record: continue the ACEi/ARB, or consider one; suggest an SGLT2 inhibitor if not on one. |
| Nephrology letter for albuminuria | 4 to 10 weeks after the urine report and ultrasound of kidney disease found by its albumin/creatinine ratio, where the GP refers (`cohort/kidney_referral.py`) | KDIGO's stage, that the cause is uncertain and what to consider, what the urine and the scan showed; an ACE inhibitor or ARB, an SGLT2 inhibitor where the PBS pays for one, when to refer again. |
| Endocrinology letter | 1–3 months after HbA1c first exceeds 64 mmol/mol | Intensification, education, monitoring. |
| Discharge summary | On the day of discharge, after a hospital admission (see below) | Diagnoses, presenting complaint, clinical course, investigations, medicines on discharge with what changed, follow-up and GP actions. One for another illness may report a new atrial fibrillation, among the diagnoses or in the clinical course alone. |
| Chest X-ray | Six weeks after a pneumonia admission, for 80% of them; once in the history for half of patients with COPD | Lungs, pleura, heart size, bones. After pneumonia it reports resolution, or that the consolidation has not resolved. May carry a planted finding. |
| Knee X-ray | Once in the history for 40% of patients with osteoarthritis | Joint space, osteophytes, effusion, bones. May carry a planted finding. |
| CT lumbar spine | Once in the history for a quarter of patients with chronic back pain | Alignment, discs, canal, bones, retroperitoneum. May carry a planted finding. |
| Skin histology | A few days after an excision: 1% of patients a year at 18–44, rising to 8% at 75 and over | Specimen, clinical notes, macroscopic and microscopic description, diagnosis. The usual report is a basal or squamous cell carcinoma completely excised, a naevus or a seborrhoeic keratosis. May carry a planted finding. |
| Urine microscopy and culture | Two or three days after collection: 12–18% of women and 3–10% of men a year | Microscopy, culture, and for an organism what it is susceptible and resistant to. |
| A child's urine culture, chest X-ray, ankle or wrist X-ray | After a GP's visit for a urinary tract infection, a pneumonia or a limb injury that sends one (see Children, "Tests and their reports") | As the adult's culture, with the specimen (clean catch under 3 years); an X-ray's findings and conclusion. No finding is planted: the finding is the answer to the question asked. |
| Practice nurse's immunisation note | At each visit at which the practice gives a child doses (see Children) | The child's age, each dose with its brand, dose number, batch and site, any measurements with their centiles, the 15 minutes' observation, a catch-up line, any doses outstanding, and the next dose due. A `progress_note` written by the nurse. |

The last five were added for issue 27 (`cohort/reports.py`, `[reports]` in `cohort.toml`).
How often each is done is a knob for test data: the imaging rates lean on BEACH (imaging at
25 per 100 knee osteoarthritis problems, 13% of back-complaint contacts, chest X-ray the
commonest single test) and the culture rate on BEACH order rates; the excision rate was not
looked up. Histology and culture reports have the kind `pathology_report`, come from the
patient's laboratory, and are text, as an imaging report is: an organism and its
susceptibilities are in the text and the facts, not in coded OBX segments.

**Planted findings: the harder triage cases.** Imaging reports carry findings unrelated to
why the study was asked for, drawn from `synthetichealthdata/data/imaging_findings.toml`,
which is for clinical review like the other tables:

| Study | Actionable | Decoy |
|---|---|---|
| Renal ultrasound | solid renal lesion (CT recommended), abdominal aortic aneurysm 5.0–6.4 cm, moderate hydronephrosis | simple cyst (Bosniak I), small stable angiomyolipoma, "no sonographic evidence of malignancy" |
| Echocardiogram | apical LV thrombus (only with reduced LVEF), severe aortic stenosis | trivial pericardial effusion, "no intracardiac thrombus", aortic sclerosis without stenosis |
| Chest X-ray | pulmonary nodule, bulky hilum, consolidation not resolved six weeks after pneumonia (CT recommended for each) | calcified granuloma, old healed rib fractures, "no pulmonary mass or suspicious lesion" |
| Knee X-ray | aggressive-appearing lucent lesion of the distal femur, subchondral insufficiency fracture | chondrocalcinosis, enchondroma |
| CT lumbar spine | abdominal aortic aneurysm, indeterminate sclerotic vertebral lesion, partly imaged solid renal mass | vertebral haemangioma, Schmorl's nodes, "no destructive bone lesion ... to suggest malignancy" |
| Skin histology | invasive melanoma where a benign lesion or a carcinoma was expected (wide local excision recommended); carcinoma at the excision margin (re-excision recommended) | mildly dysplastic naevus with "no melanoma", "no evidence of dysplasia or malignancy" |
| Urine culture | *Escherichia coli* (one in four resistant to trimethoprim), *Klebsiella pneumoniae*, *Enterococcus faecalis*, and an ESBL-producing *E. coli* susceptible only to nitrofurantoin | mixed growth suggesting contamination |

- About 10% of renal ultrasounds and skin histology reports, 8% of echocardiograms, chest
  X-rays and CTs of the lumbar spine and 4% of knee X-rays carry an actionable finding. A
  third of urine cultures grow an organism (`[reports.urine_culture]` in `cohort.toml`:
  illustrative, Australian resistance rates were not looked up).
- A finding that replaces the line a conclusion rests on is never buried (`buried = false`):
  a melanoma is always in the diagnosis, and unresolved consolidation in the conclusion.
- About 40% of those are **buried**: stated in the findings only, under a routine
  conclusion. This is the report where the line that matters is easy to miss. A finding that
  replaces a base line also takes that line's conclusion out (buried hydronephrosis leaves no
  "No obstruction."), so a report never contradicts itself.
- About 30% carry a **decoy**: wording a keyword search would flag ("lesion", "thrombus",
  "malignancy", "effusion") that is benign or a negative statement. Half of the decoys that
  have a conclusion line repeat it there.

These shares are knobs for test data, not prevalence estimates. The facts sidecar has
`findings`, a list with one entry per planted finding: `key`, `finding`, `term` (a word the
text keeps), `actionable`, `decoy`, `placement` (`conclusion` or `findings_only`), and the
values drawn (`side`, `pole`, sizes and measurements). `incidental` is the actionable one,
or null. Neither says what band a report should have.

Imaging reports are also written to `feed.hl7` as ORU^R01, with the text in FT segments and
OBR-24 naming the diagnostic service section (HL7 table 0074): `RUS` and `CUS` for the two
ultrasounds, `RAD` for plain films and `CT`. ReportTriage read the first two as imaging
reports, with their narrative. Histology and urine cultures are sent the same way with
`SP` and `MB`, from the laboratory. ReportTriage reads each as a pathology report with its
text and no results (checked 2026-11-29); it has no rule that reads a narrative, so their
findings do not move a band there.
**Discharge summaries.** A patient has at most one hospital admission in the history drawn at
illustrative yearly rates from `[admissions]` in `cohort.toml` (the table); one for a new atrial
fibrillation, or the pneumonia at which it is found, can come beside it, and never begins within 60
days after it (`[onset.atrial_fibrillation.hospital]`, below):

| Admission | Who | What changes in the record |
|---|---|---|
| Acute decompensated heart failure (Cardiology) | heart failure | the first missing of a loop diuretic, an SGLT2 inhibitor (eGFR 20 or above) and an MRA (eGFR 30 or above) starts at discharge |
| Acute kidney injury from gastroenteritis (General Medicine) | CKD not on dialysis, or 65 and over on an ACE inhibitor or ARB or a diuretic | ACE inhibitor or ARB, diuretics, MRA, metformin, SGLT2 inhibitor and sulfonylurea are withheld from admission; the GP restarts them 3 to 8 weeks after discharge for 70% of patients, and never for the rest |
| Community-acquired pneumonia (General Medicine) | 65 and over | none; a short antibiotic course is listed on discharge |

The medicine changes are in the record, so later results, notes and letters follow them:
the GP's results after an AKI are those of a patient off their ACE inhibitor, and the
summary's "NEW" medicine is in every later medicine list. The GP collects electrolytes 5 to
10 days after discharge ("after hospital discharge"). The summary's own hospital results
(NT-proBNP, weights, admission and discharge creatinine, potassium, CRP, white cell count,
CURB-65) are in its text and facts, and are observations of the record that carry the
summary's id (`hospital_creatinine`, `nt_probnp`, `weight` and so on). They are not in the
feed.

**An acute kidney injury runs its course in the GP's results** (issue 27). The admission
holds how high the creatinine went and where it was at discharge (2 to 3 times and 1.2 to
1.5 times the patient's usual level: `[admissions.acute_kidney_injury]`), the summary states
those figures, and the GP's results start from the second: about half of the excess is left
at the check a week after discharge, and almost none after a month (a time constant of 10
days, illustrative). eGFR and urea move with it. Recovery is always complete: no injury
leaves lasting loss. While it resolves:
- the progress note says "kidney function recovering" and names what is still withheld,
  where it would otherwise stage chronic kidney disease on the latest eGFR;
- a low eGFR does not stage chronic kidney disease or prompt the nephrology letter, for 60
  days after discharge.

**A decompensation of heart failure does too, more gently** (issue 27). The admission
holds the creatinine on arrival and at discharge (1.05 to 1.3 times and 1.0 to 1.2 times the
patient's usual level: `[admissions.heart_failure]`, illustrative), as the summary always
stated them, and the GP's results now start from the second and settle with the same time
constant: about half of the excess is left at the check a week after discharge. eGFR and
urea move with it. A result of the 60 days after discharge does not stage chronic kidney
disease or prompt the nephrology letter, but the review does not call it a kidney injury.
Nothing else of the decompensation is carried on: no low sodium or potassium after
diuresis, no weight at the GP's visits, and no second admission.

A withheld medicine that is restarted is a new entry in the record with the same drug,
strength, directions and coding; the withheld entry stays, stopped on the day of admission.
Electrolytes are checked 7 to 14 days after an ACE inhibitor, ARB, MRA or diuretic restarts,
as after any start. The restart is on a drawn day: it does not wait for a result. An NSAID
is stopped for good (`reason_stopped` "stopped in hospital after acute kidney injury"), the
summary says NSAIDs should be avoided, and a patient of 65 or over on one is among those who
may be admitted. A medicine the record replaces after the admission (an ACE inhibitor
changed for an ARB) is not restarted beside its replacement.

The summary is written by a resident medical officer for the consultant, as in an Australian
public hospital. Its **GP actions** (repeat EUC within a week; recommence the withheld
medicines once creatinine is back to baseline; repeat chest X-ray in 6 weeks) are the
triage-relevant part, and about 30% of them are **buried**: stated in the clinical course
only, while the follow-up section asks for no more than a GP review. The facts give the
admission, the medicine changes, the hospital results and each GP action with its
`placement` (`follow_up` or `course_only`). No band is generated.

Specialist letters and discharge summaries are also sent as REF^I12, as a GP receives them through
secure messaging. They are in the `letter_message` table of `cohort.sqlite`, and in `letters.hl7`
with `--letters-hl7`. Each has RF1 with the letter's identifier, a PRD for the author (`AP`) and
one for the GP it is to (`IR`; for a child's fracture clinic letter, the GP who referred), each
with a Medicare provider number and an HPI-I at an HPI-O, PID, an OBR group (section `PHY`) with
the whole document as one FT display segment (`TXT^Display format in text^AUSPDI`), and PV1. The
display text begins with the words SYNTHETIC DATA and a blank line, then the document in ASCII.
They are never in `feed.hl7` or the `message` table, because ReportTriage's laboratory reader
takes ORU^R01 only and would count each letter as a rejected message. For the same reason
`letters.hl7` is not written by default: the survey and the worker read every file in the
directory they are given. Progress notes stay in `documents.jsonl` and `documents/`: they are
written in the practice, not received.

The letter follows the ADRM's simplified REF profile (appendix 8), level 2. What was decided
on each point, and why, is in the table under `feed.hl7` above.

**A GP acts on a specialist's advice** (issue 27). For 60% of an endocrinologist's letters
that advise a medicine, and 40% of a nephrologist's, the GP starts it two to six weeks
later (`[advice]` in `cohort.toml`; knobs):
- after the endocrinologist's letter, the first of a GLP-1 receptor agonist, an SGLT2
  inhibitor and insulin that the patient does not take and may take (no GLP-1 receptor
  agonist with a DPP-4 inhibitor, nothing below its eGFR limit);
- after the nephrologist's, an ACE inhibitor or ARB where the letter said to consider one
  "if albuminuric and potassium allows" and the results it quotes say both (a uACR in
  category A2 or above, and a potassium below 5.0 mmol/L: `acei_arb_potassium_below`, a
  judgement the maintainer confirmed on 2026-12-01 as the level below which one is
  started), and the latest potassium on the day it is started still does; otherwise an
  SGLT2 inhibitor, where the letter suggested one. It is an ACE inhibitor or an ARB, never
  sacubitril with valsartan, and it starts at the lowest strength the PBS lists for it
  (ruled 2026-12-18; one started in hospital does not yet: issue 123). One medicine for a
  letter: where both are advised the ACE
  inhibitor or ARB comes first, as Kidney Health Australia puts it (an order the maintainer
  confirmed on 2026-12-01).

The medicine is in the record from that day, with a strength and directions, so the results
after it follow it (HbA1c falls on a GLP-1 receptor agonist, potassium rises on an ACE
inhibitor), and so do later notes and medicine lists. Everything before its first day is
exactly as it would have been: the history is drawn again from the same streams and only
what comes after differs. A test holds that, for the letter itself and every earlier
result. An ACE inhibitor or ARB brings the check of electrolytes that follows any start,
7 to 14 days later ("after starting perindopril"): it is the one collection advice adds, on
a day and from a stream of its own, so every other collection keeps its day, time and
panels. Letters are weighed oldest first, each on the history as it stands with the
medicines already started, so a later letter is the one that record would have. The
medicines started this way are part of the 2025 treatment shares, which the probabilities
in `[treatment]` were refitted to reach with them, and the untreated HbA1c retuned. A class
the patient stopped before is not tried again on advice, and the dose is drawn like any
other: an ACE inhibitor started in advanced kidney disease is not started low. A medicine
started on advice is withheld in a later acute kidney injury like any other of its class,
and restarted with the rest (an independent review found the hospital continuing an ARB
started this way through a creatinine of 692).

This reaches many patients, because the letters do: a third of diabetic patients have an
endocrinologist's letter in a three-year history (every patient whose HbA1c passes 64
mmol/mol is referred, which is more than happens), so about a quarter of diabetic patients
have a medicine started on advice. Of 491 patients with chronic kidney disease (seed 5,
5,000 patients) 170 have a nephrologist's letter; 29 start an SGLT2 inhibitor on it, one in
seventeen (it was one in eleven before the ACE inhibitor or ARB came first), 89 letters say
to consider an ACE inhibitor or ARB, and 13 patients start one (measured before the named
causes of kidney disease: three of them now have no such suggestion, see How patients
are drawn). For review: lower `followed`, or refer fewer patients.

Each document carries a **facts sidecar**: the problems, medicines, results, plan and any
planted finding it states, as data. This is the ground truth for labelling and for
checking a rewrite. The clinical wording is conservative and illustrative; it is test
data, not guidance.

**Optional rewriting by a local model.** `--narrate MODEL` asks a local model (any
OpenAI-compatible server, `--narrate-url`) to reword each document in freer clinical
prose. The model is told the patient's pronouns, from their gender, and who signs the
document (a child's letters and summaries by their specialty, #78). A rewrite is rejected,
and the template kept, if it drops or adds any number, changes a person's name, adds a
character the template does not use (markdown, `µ`, `≥`, typographic spaces), or drops a
medicine, an allergy, a problem, a planted finding or a discharge summary's diagnosis (its
head, before a comma, semicolon or bracket, #83). In a nurse's note each dose given
must keep its brand, dose number, batch and site together in one line or sentence, and the
rewrite is also rejected if it changes a dose number anywhere, drops or adds a centile, names
a brand the note does not, drops a vaccine named as outstanding, or no longer says that a
dose is overdue or outstanding. The document records which happened. Codes never pass
through the model.

## How patients are drawn

This section describes the adults; children are drawn on a path of their own (see
Children). A figure measured on a cohort of a given size ("5,000 patients, seed 5") here
and in the sections above was measured on adults alone (`--child-share 0`), unless it is
dated 2026-12-01 or later: those are of a cohort with the default options. A figure
measured before 2026-12-01 is not reproduced exactly, because the same seed has drawn
other patients since the name lists were replaced (see Names below).

- **Who they are.** The cohort is the patients on a practice's books, each once. An
  adult's age and sex follow the people who saw a GP in 2025 (`[population]` in
  `cohort.toml`): 42% aged 18–44, 32% 45–64, 14% 65–74, 9% 75–84 and 3% 85 and over, and
  53–59% women depending on age. Most adults are then drawn until they have one of the
  sixteen conditions, which makes the adults somewhat older and a little more female:
  about 29%, 35%, 18%, 14% and 5%, and 55–56% women (seeds 3 and 5, 5,000 patients).
  Before the further conditions were added (issue 27) the conditions were six, all
  cardiometabolic or renal, and the same step made the cohort much older and less female
  (14% aged 18–44, 52% women). BEACH 2015–16 found 56.6% of encounters were with women,
  and 34.7%, 30.7%, 16.6% and 18.1% with people aged 15–44, 45–64, 65–74 and 75 and over.
- **Practices and GPs.** Practices are sized for the adults a cohort is expected to hold,
  its size less its children (`--patients` × (1 − the child share)), so their number
  follows from it: one full-time GP for 620 adults, 0.73 of full time per GP, 5.9 GPs per
  practice. The children are on the same practices' books. A cohort of 300 has one GP,
  2,000 has four GPs in one practice, and 10,000 has 18 GPs in three practices (with the
  default child share; 24 GPs in four practices with `--child-share 0`). `--practices N`
  spreads a cohort over more. Patients are shared among a practice's GPs by workload. Half
  of GPs are women. Each practice also has nurses (see Children).
- **Where.** A practice's state is drawn by population, and its suburb by the people the
  2021 Census counted in the suburb's postal area, so a city suburb is far likelier than a
  country town. 60% of its patients live in that suburb and the rest in the six nearest by
  postcode. The suburbs are those of the declared hospitals in `seed_data`, which cover half
  of the population.
- **A remote practice** (`--remote`, issue 120; step R1 of
  `docs/superpowers/specs/2026-12-19-remote-practice-design.md`). With the option the cohort
  is the one clinic of a remote Aboriginal and Torres Strait Islander community, never by
  default: one of 31 in `data/remote.toml` (seventeen towns the generator knew, such as
  Halls Creek, Thursday Island and Tennant Creek, and fourteen discrete communities with a
  clinic and no hospital, such as Looma, Aurukun and Maningrida), named, or drawn by the
  seed in proportion to its people. The clinic is named for the community ("Aurukun Health
  Centre"), every patient lives there, and more than one practice is refused. A patient with
  a stated status is Aboriginal or Torres Strait Islander with the community's share of the
  residents who stated one at the 2021 Census (60% in Tennant Creek to 99% in Looma), and of
  the origin its residents are (in Bamaga 13 Aboriginal, 506 Torres Strait Islander and 410
  both); a child, a twin and a same-name relative have the status of the patient they are
  drawn with. The patients have the ages of Aboriginal and Torres Strait Islander people in
  Remote and Very Remote Australia: 34.8% are children unless `--child-share` says
  otherwise, and 62% of the adults are 18 to 44 before the redrawing for a chronic condition
  (ABS, *Estimates of Aboriginal and Torres Strait Islander Australians*, 30 June 2021). Of
  600 patients in Aurukun (seed 1) 222 are children and 94% of those with a stated status
  are Aboriginal or Torres Strait Islander. Its Aboriginal and Torres Strait Islander adults
  have rates of their own for type 2 diabetes (15%, 53% and 55% at 18 to 44, 45 to 64 and 65
  and over, by decade and sex; up to 37 new cases a year per 1,000 without it), high blood
  pressure (5%, 36%, 45%), kidney disease (2%, 13%, 24%, with 49%, 23%, 14% and 14% at stages
  3a, 3b, 4 and 5 and half of stage 5 on dialysis) and back pain (0.55 times the national
  rate, 0.9 where not Very Remote; 8% of them on an opioid, a judgement): step R2, ruled on
  2026-12-22, sources in `[rates]` of the file. The maintainer ruled the approach, the
  communities and the ages on 2026-12-19; each figure was read at its source on 2026-12-20;
  six of the towns (Cherbourg, Woorabinda, Wilcannia, Brewarrina, Goodooga and Meekatharra)
  were added on 2026-12-22. The session's calls are in chapter 2 of the guide. **Nothing
  else is remote yet**: see "What it does not do yet".
- **Laboratories.** A practice has a main laboratory, used by 81% of its patients, and one
  other. There are four synthetic networks, in each state.
- **Names.** A given name and a surname are drawn separately, each evenly from a bundled
  list. Both lists are built from counts of names that governments publish, and neither is
  a list of people. Given names (`data/given_names.csv`: 737 for women, 522 for men) are those given
  to at least 100 babies of that sex in South Australia from 1944 to 2013. Surnames
  (`data/surnames.csv`: 5,000) are the commonest in the United States' 2010 census, which
  publishes a surname only where 100 people or more bear it. A surname is left out when half
  or more of its bearers reported Hispanic origin: such names are 15% of the 5,000
  commonest there and rare in Australia. That is a knob (`HISPANIC_BELOW` in
  `cohort/namelist.py`); the maintainer confirmed it and the two sources on 2026-12-02.
  `cohort/namelist.py` builds both files, refuses a source file whose SHA-256 is not the
  published file's, and writes that SHA-256 at the top of each list. The census writes a
  surname in capitals without its space or apostrophe: `Mc` names and 21 others (O'Brien,
  St John) are put back as people write them, and the rest are left as the census has them
  (Vandyke, Odell).

  These lists replaced `address_book.db` on 2026-12-01 (issue 42). That file held the given
  name, surname and sex of the first 10,000 rows of a file `name_dataset/data/GB.csv`. Its
  name and columns match a public data set that was extracted from the 2021 leak of 533
  million Facebook accounts, so its rows were probably the names of real people. A cohort
  drawn before that date carries names from it, drawn apart. The same seed still gives
  patients of the same age and sex, under other names, with the same conditions but for
  stage 5 kidney disease (see Conditions below). In about one patient in five, something
  drawn after the name from the same random stream differs too: the dates conditions
  began, the patient's usual results, or the medicines (seed 3, the first 400 patients).
- **Aboriginal and Torres Strait Islander status** is recorded with the national codes (1
  Aboriginal, 2 Torres Strait Islander, 3 both, 4 neither, 9 not stated), at the 2021
  shares of the patient's state and age. A fifth of patients have no status recorded (code
  9). A child's is their parent's (see Children).
- **Concession card.** A Pensioner Concession Card, Commonwealth Seniors Health Card or
  Health Care Card, at the June 2025 share of the patient's age: 73% at 65 and over.
- **Deaths.** An adult may die during the history, at the yearly probability of their age
  and sex. About 6% of adults do. The record ends that day: no tests, documents or new
  medicines follow. The rates are those of all residents and do not depend on the
  patient's conditions, so they are a floor. No child dies.

| Parameter | Value | Source |
|---|---|---|
| Age and sex of patients | see above | Department of Health, Disability and Ageing, *General Practice Workforce providing Primary Care services in Australia*, calendar years 2020 to 2025 (people with an MBS primary care service by a GP in 2025, by age); ABS *Patient Experiences 2024–25*, Table 2.1 (women among people who saw a GP, by age). BEACH 2015–16 counted encounters, not people: 56.6% with women. |
| Adults per GP, GPs per practice, women among GPs | 620 per FTE; 0.73 FTE per GP; 5.9; 51% | Same workbook (22.85 million patients, 30,476 GP FTE, 41,862 GPs, 21,296 women); about 7,132 accredited practices (RACGP, *Health of the Nation 2025*). |
| State shares | NSW 31.1%, Vic 25.6%, Qld 20.5%, WA 11.0%, SA 6.9%, Tas 2.1%, ACT 1.8%, NT 1.0% | ABS, *National, state and territory population*, March 2026, Table 4 (30 June 2025). |
| People by suburb | `data/localities.csv` | ABS Census 2021, table G01 by postal area, fetched with `shd-refdata fetch abs-census-2021-poa` (CC BY 4.0). |
| Given names | `data/given_names.csv` | Government of South Australia, Attorney-General's Department, *Popular Baby Names*, the file "Most popular Baby Names (1944-2013)" (CC BY 4.0), https://data.sa.gov.au/data/dataset/popular-baby-names, read 2026-12-01. |
| Surnames | `data/surnames.csv` | United States Census Bureau, *Frequently Occurring Surnames from the 2010 Census*, `Names_2010Census.csv` (a work of the US Government, in the public domain), https://www.census.gov/topics/population/genealogy/data/2010_surnames.html. The Bureau's server refused a scripted download on 2026-12-01, so `names.zip` was taken from the Internet Archive's copy of 2020-12-24 of https://www2.census.gov/topics/genealogy/2010surnames/names.zip. |
| Main laboratory share; networks | 81%; 31%, 30%, 20%, 19% | BEACH 2015–16 (GPs with a collection centre at the practice); market shares from one analyst note (Morningstar, April 2024). Weak: no source says how many laboratories a practice uses. |
| Indigenous status by state and age | 0.3% to 32% | ABS, *Estimates of Aboriginal and Torres Strait Islander Australians*, 30 June 2021. Not carried forward to 2025. |
| Status not recorded | 20% | A knob between 4.9% not stated in the 2021 Census and 44.5% missing in 95 general practices in 2011 (Ford et al., *Aust N Z J Public Health* 2019). For review. |
| Concession cards by age | 14% to 73% | Department of Social Services, *Benefit and Payment Recipient Demographics*, June 2025 quarter (CC BY 3.0 AU). |
| Yearly probability of death | 0.05% to 13.5% | ABS, *Life expectancy 2022–2024*, Table 9. |
| Own suburb share, nearby suburbs | 60%, 6 | Knobs. No figure for practice catchments was looked for. |

- **Conditions.** Sixteen: hypertension, type 2 diabetes, dyslipidaemia, chronic kidney
  disease, atrial fibrillation and heart failure, and (since issue 27) ischaemic heart
  disease, asthma, COPD, osteoarthritis, chronic low back pain, depression, anxiety,
  gastro-oesophageal reflux disease, hypothyroidism and osteoporosis: the chronic problems
  Australian GPs manage most often (BEACH 2015–16). Each has a prevalence by sex and age
  band, made more likely by related conditions:

  | Condition | More likely with | Evidence |
  |---|---|---|
  | CKD | diabetes ×2, hypertension ×1.5 | illustrative |
  | Heart failure | AF ×2, hypertension ×1.3, diabetes ×1.3 | illustrative |
  | Ischaemic heart disease | diabetes ×2, hypertension ×1.9, dyslipidaemia ×2, heart failure ×3 | Emerging Risk Factors Collaboration (*Lancet* 2010) and INTERHEART (*Lancet* 2004), both international; heart failure is a judgement |
  | COPD | asthma ×5, ischaemic heart disease ×2.3 | ABS NHS 2022, Table 16.3; a third of general-practice patients with COPD had asthma recorded (PBS review of COPD medicines, 2017) |
  | Depression | chronic back pain ×2.5, osteoarthritis ×2.3 | ABS NHS 2022, Table 16.3 (odds ratios 2.1 to 2.9 for any mental condition) |
  | Anxiety | depression ×8 | ABS National Study of Mental Health and Wellbeing 2020–22, Table 8.3 (odds ratio about 12 by interview); set lower for recorded diagnoses, a judgement |
  | Osteoporosis | osteoarthritis ×1.5 | ABS NHS 2022, Table 16.3 |

  Most of the cohort has at least one condition, like the patients a practice sees: 80% by
  default are drawn until they have one, and some of the rest have one by chance (about 92%
  in all, 1.8 conditions each). CKD has an eGFR category at entry, from G3a to G5. A patient
  at G5 is on dialysis more often the younger they are: 93% under 55, 85% at 55 to 64, 74%
  at 65 to 74 and 18% at 75 and over (`[conditions.haemodialysis]`; the maintainer's ruling
  of 2026-12-20, issue 129: "Dialysis should depend on age"; it was half at every age). Each
  share is the part of new kidney failure in Australia that was treated with dialysis or a
  transplant at that age in 2021 (AIHW, *Chronic kidney disease: Australian facts*,
  "Treatment of kidney failure", Figure 1). That new cases stand for those living with stage
  5, and the patient's age today for the age when the kidneys failed, are calls of the
  session that built it, for clinical review. The dialysis patients' median age is 69 where
  it was 77 (400,000 draws of the conditions), and 27% are 75 or older, as in the registry
  (ANZDATA: 27%); 30% are under 65 where the registry has 49%, because few of the cohort's
  patients at G5 are under 65.

  Stage 5 (`esrf`, coded GB61.5) is on record for every patient at G5 at entry, on dialysis
  or not, and the record follows the results: it is confirmed by an eGFR below 15 that
  comes 90 days or more after an earlier one, with every eGFR between them below 15 too
  (KDIGO 2024: G5 is an eGFR below 15, and chronic is present for a minimum of three
  months; `[conditions.esrf]` in `cohort.toml`; the maintainer's decision of 2026-12-01,
  issue 41). An eGFR collected during an acute kidney injury or a decompensation of heart
  failure, or in the 60 days after discharge, is left out, as it is when a note stages the
  disease. The GP records stage 5 on the working day after the confirming result is
  issued, so that result is still one of a patient without stage 5 on record. The
  maintainer confirmed those two rules on 2026-12-02. The new row is coded where the
  patient's CKD row is coded, and typed without a code where that one was. Documents list
  it from that day. Nobody starts dialysis during the history (a judgement the maintainer
  confirmed on 2026-12-02). Of 3,000 patients (seed 3, default options, 2026-12-02), 227
  have CKD and 9 of them are at G5 at entry, 3 on dialysis; 10 more have stage 5 recorded
  during the history. An eGFR was below 15 at least once in 22 patients, and 19 of them
  have stage 5 on record.

  A condition's onset is drawn evenly over up to 25 years before the cohort's date, as far back as
  the patient was an adult; that of atrial fibrillation follows yearly rates (below). Eleven
  conditions may then begin during the history (`may_begin_in_history` in `cohort.toml`):
  hypertension, dyslipidaemia, asthma, COPD, osteoarthritis, chronic low back pain, depression,
  anxiety, reflux, hypothyroidism and osteoporosis. About 15% of them do in a three-year history
  (more than three years in 25, because the young have fewer adult years to spread an onset over).
  That fits hypertension: AusDiab found 29 new cases per 1,000 people at risk a year, about 2.2% of
  adults against a quarter who have it, a mean duration of about 12 years. For the others no
  incidence was looked up. Such a condition is in the record from its onset: the problem list of a
  document, the plan of a review, a medicine for it, its X-ray or CT, and a collection's conditions
  in `collection_condition` all follow the date. Type 2 diabetes, chronic kidney disease and atrial
  fibrillation are found during the history in some, with the event in the record (below). Heart
  failure and ischaemic heart disease still predate the history: their tests, staging and letters
  run from its first day, and nothing yet describes the event a diagnosis begins with.

  **Type 2 diabetes can be found during the history** (2026-12-17; `cohort/adult_onset.py`,
  `[onset.type_2_diabetes]`): about 25 of the 2,400 adults of a default cohort, at the new
  diagnoses by age and sex of AIHW 2021. An HbA1c finds it, after symptoms or with a routine
  collection, and the first one of 6.5% (48 mmol/mol) or more makes the diagnosis, which is
  the maintainer's ruling and not the Australian Diabetes Society's advice (a second test). A
  full blood count and iron studies come with it. The note names a low ferritin or
  haemoglobin and what is done about it, and neither holds up the diagnosis: an anaemia
  lowers HbA1c and cannot explain a high one. A tenth of first raised results are overlooked
  until the next routine collection; where the history ends first, the feed holds a raised
  HbA1c, the review quotes it without a word, and no diabetes is on record. The GP's notes
  are `-NOTE-DM1` and on. After the diagnosis come the first tests, four HbA1c tests 3 months
  apart, and metformin for 38% within 3 months and 48% within 12, by the HbA1c. One new
  patient in 20 returns to normal without medicine: after four results in a row under 6.0%,
  each 3 months or more after the last, the condition gets its `resolved` date and the HbA1c
  becomes yearly. Such a patient's collections are measured each from a stream of its own,
  and every other patient is what they were. The design, with the rulings and what was
  measured, is `docs/superpowers/specs/2026-12-16-adult-onset-diabetes-design.md`.

  **Chronic kidney disease can be found during the history** (2026-12-18;
  `cohort/kidney_onset.py`, `cohort/kidney_notes.py`, `[onset.ckd]`). About 70 of the 2,400
  adults of a default cohort (365 of 12,000, seed 4), each drawn at stage 3a, have a usual
  eGFR that crosses 60 during it, at AusDiab's rate by age and sex. It is 60 on the drawn day
  as a laboratory would measure it on the medicines of that day, so the results hover around
  60. The record follows what the GP does with a first result below 60: by the handbook for
  0.15 (an EUC and uACR within 7 days, an EUC at 3 months), one repeat at 3 months for 0.40,
  nothing until the next routine collection for 0.45 (Li 2025: 55% are repeated within 6
  months). Two results below 60 that are 90 days or more apart, with none of 60 or more
  between them and none of an acute admission or the 60 days after it, make the diagnosis
  (the handbook's 5th edition), at a visit within a week; 0.1 are passed over until the next
  low routine result. A repeat of 60 or more starts the count again.

  More than half are diagnosed before the history ends (215 of the 365, 58 of them by the urine
  albumin, below). The others have low results, or none yet, and no kidney disease on record:
  results that a reader is to notice. So fewer adults had kidney disease on record than before
  (1,003 against 1,180; issue 121), until the urine albumin came to find it (1,226). At the
  diagnosis come the note (`-NOTE-CKD1`), which states the results it rests on; a midstream urine
  for microscopy and culture that asks for casts (no casts, red cells or growth until issue 120 is
  built); a full blood count, lipids and uACR where not recent; and a kidney ultrasound, normal for
  0.8. An NSAID is stopped, and a pain management review follows 2 to 4 weeks later (`-NOTE-CKD2`),
  where paracetamol starts if none is taken that day (one the record starts later takes over from
  it; ruled 2026-12-30). An ACE inhibitor or ARB may start where the uACR of the last year is A2 or
  above, the potassium is below 5.0, the patient has had neither and the blood pressure allows it
  (ruled 2026-12-25, amending 2026-12-18): with high blood pressure on record or a reading of 130/80
  or more at the visit, in either number (Kidney Health Australia's algorithm starts none below
  that); with A3 at a normal pressure too; and never with a systolic under 100 (KDIGO 2021's
  "excessively low"; `[onset.ckd]` `acei_arb_from_pressure`, `acei_arb_not_below_systolic`). Of
  those who may start, 0.4 do at that visit (`acei_arb_started`, ruled: 40.9% within six months in
  Pennsylvania and 27% to 45% within a year in Stockholm, no Australian figure found; 10 of the
  215), at the lowest strength the PBS lists for it (ruled 2026-12-18: irbesartan at 75 mg), with
  its check of electrolytes. Where the pressure allows none the note says so ("BP 128/73: no ACE
  inhibitor or ARB for now"); where it allows one and none starts, the note says nothing of it. The
  reading of that note is taken before the medicine starts. The research is
  `acei_arb_normal_blood_pressure.md` and `acei_arb_use_in_diabetes.md`
  (`research_notes/Open issues, November 2026/`). The note advises to stay well hydrated and to
  restrict salt; a patient with heart failure has the fluid restriction reinforced instead, with the
  signs of dehydration (darker urine, dry mucous membranes, reduced skin turgor), and the salt
  restriction emphasised (both ruled the same day). From the diagnosis the routine collections
  follow the action plan of that day; before it the patient is monitored and treated as one without
  kidney disease, and `ckd_stage_at_start` is empty. A patient whose type 2 diabetes is found in the
  same history has both managed (ruled 2026-12-18; 8 of the 12,000): each course is played until it
  has read what the other did, and the day the diabetes is found on is chosen beside the kidney
  course as it would be without it. The days in `[onset.ckd]` that are marked as judgements await
  the maintainer. Such a patient's collections are measured each from a stream of its own, so that
  no step moves an earlier result. The design, with the rulings and what was built, is
  `docs/superpowers/specs/2026-12-17-adult-onset-ckd-design.md`.

  **Atrial fibrillation can be found during the history, by the GP (2026-12-30) or by a hospital
  (2027-01-02)** (`cohort/fibrillation*.py`, `[onset.atrial_fibrillation]`): in about 24 patients of
  a default cohort of 3,000, 16 by the GP and 8 by a hospital (163 and 75 of 30,000, seed 4). Who
  has it on the last day is as before; when it began is new for everyone who has it.
  `cohort/onset_age.py` reads it from England's yearly rates of new diagnoses by age and sex
  (Mendonça 2020) times 1.35 (ruled), backwards from today: a year of life weighs as its rate, less
  those who had it already and those who have died since (0.07 a year, ruled). By these rates 36% of
  those who have it began within the three years.

  Who finds it goes by the practice's suburb (ruled 2027-01-01: judgements, as no source has the
  shares by area). "City" is the Major Cities of the Bureau of Statistics' remoteness areas. **Until
  that area is in the suburb list every practice counts as elsewhere** (the Bureau's site is offline
  until 4 January 2027).

  | First found by | City practices | Elsewhere |
  |---|---|---|
  | The GP, who keeps the patient | 0.45 | 0.60 |
  | An emergency department, which sends the patient home | 0.15 | 0.15 |
  | A hospital that admits the patient for it | 0.15 | 0.10 |
  | A hospital, during another admission | 0.25 | 0.15 |

  Some of each are not modelled, and theirs began before the history: the GP's patients under 65
  with symptoms, whom the GP would refer; a hospital's under 65; and 0.45 of those found during
  another admission, which are found at an operation, a heart attack or another stay that no cohort
  has. Of the 2,590 with atrial fibrillation among 100,000 resident adults (seeds 4 to 8, all
  "elsewhere") the GP finds 452 and a hospital 234.

  The GP finds an irregular pulse, at a visit for something else in 0.4, and otherwise for
  palpitations, breathlessness on exertion, tiredness or dizziness; an ECG in the practice confirms
  it that day. The rate is 110 or less, as a faster one goes to hospital. From 90 a medicine for it
  starts: metoprolol tartrate 25 mg twice daily; with heart failure one of its own beta blockers at
  the lowest strength; diltiazem CR 180 mg with asthma; digoxin 62.5 micrograms for a patient who has
  a beta blocker already, or both asthma and heart failure. The tests that are not recent (90 days)
  are collected 1 to 3 days later: a full blood count, EUC and thyroid function, and at a stroke
  score of 1 or more liver function and a coagulation profile. The note names each result outside
  its interval and what is done about it. **Only a clear abnormality is asked for again at six weeks**
  (ruled 2027-01-01; `cohort/repeats.py`, `[onset.atrial_fibrillation.repeat]`; 17% of patients, 40%
  before): a result further beyond its limit than 1.65 times the variation within one healthy person
  (EuBIVAS, https://doi.org/10.1515/cclm-2021-0370; for the blood count
  https://doi.org/10.1515/cclm-2019-0658), or, where no kidney disease is known, any eGFR below 60.
  Where it is known the creatinine, urea and eGFR are left to its routine tests. A short APTT and a
  low PT, INR, creatinine or urea are never repeated.

  At the visit for the results the GP counts CHA2DS2-VA and HAS-BLED and decides (ruled): no
  anticoagulant at a score of 0, 0.2 at 1, 0.85 at 2 or more and 0.63 from 85, with lower odds (0.53
  times) where the bleeding score is the higher. Of the GP's 448 it was decided for, 312 started one. The
  drug follows the shares of the PBS among those the kidneys allow, at the label's strength for the
  age and kidneys, and warfarin only where they allow no other. Only the kidneys of that day count;
  at the first later result below the drug's limit (an eGFR of 25 for apixaban, 30 for dabigatran,
  15 for rivaroxaban) the GP changes it for one still allowed, or for warfarin, with a note (ruled
  2026-12-30). It carries a PBS item only where the restriction is met. An antiplatelet and an NSAID
  stop the same day, and a pain management review follows a stopped NSAID 2 to 4 weeks later, as at
  a new kidney disease (paracetamol starts there where none is taken that day). Where none starts
  the note gives the reason, and where one starts against a higher bleeding score, that the risk was
  weighed against the benefit. An echocardiogram follows 2 to 6 weeks after the diagnosis, however
  recent the last one, and looks for an atrial thrombus (ruled 2027-01-01; none has one). What an
  earlier one found is in it too, and the routine one of heart failure is then not done for 24
  months. After it comes the review, which repeats the report's conclusion and acts on it: a
  referral for a severe aortic stenosis, a cardiology review for a reduced ejection fraction (ruled
  2026-12-30). A visit on the day of the yearly review is on that
  one note (`cohort/one_consultation.py`; the other courses' visits too). On a direct anticoagulant
  the kidneys are tested with the routine collections, about once a year (292 to 438 days apart) or
  more often where another condition asks for it, and about every six months (146 to 218 days) where
  the eGFR at the start was 30 to 50.

  **What a hospital does** (step F2; `cohort/fibrillation_stay.py`,
  `[onset.atrial_fibrillation.hospital]`). The department keeps the patient for 4 to 8 hours and an
  admission for 1 to 5 nights; during another admission it is found on day 1 to 3 of the one on
  record, or of a pneumonia that comes with it. The rate is drawn from a curve with a median of 111
  and quartiles of 98 and 125, which has 72% at 100 or more. Of those who come for it 0.3 in a city
  and 0.5 elsewhere were sent in by their GP that day, at a rate over 110; the curve of the others
  is moved down (to a median of 105 in a city and 97 elsewhere), so that 72% of all who come for it
  are at 100 or more (ruled 2027-01-02). From 90 a medicine for the rate starts by the GP's rules,
  and the patient leaves at 110 or less. The chance of an anticoagulant is the one above, whoever
  starts it: of those who get one and whose stroke score is above the bleeding score the hospital
  starts 0.6 (emergency department, other admission) or 0.8 (admitted for it), ruled as "the
  majority gets started"; the GP decides with the others. None starts during a stay for an acute
  kidney injury or heart failure, and the GP then decides on a test taken 28 days or more after the
  discharge. The hospital stops an NSAID and an antiplatelet with its start; 0.88 still take the
  NSAID when they see the GP 3 to 10 days later, who stops it.

  An admission for it has its thyroid, liver and clotting tests and its echocardiogram in hospital;
  the others leave them to the GP. A summary for another illness names it among the diagnoses in
  0.55; in the rest it is a sentence of the clinical course, and nothing is asked of the GP. The
  facts of every such summary have `new_condition`: the route, the day, the rate, whether it is
  named, whether the GP is asked, what started and stopped. The hospital's results are in its
  summary (`hospital_results`) and the GP's notes, never in the feed; of them only creatinine and
  potassium are also observations. During a pneumonia the white cells are its own summary's alone.
  After the GP's visit all is as after a diagnosis of the GP's own.

  **A slow pulse** (ruled and built 2027-01-02; `cohort/fibrillation_slow.py`,
  `[onset.atrial_fibrillation.slow]`). The pulse of a later note is the patient's usual rate with
  the variation between visits. A usual rate below 75 is brought halfway to 75 first, as one ECG has
  that variation in it already, and nobody leaves hospital below 50 who came with more. So 7.2% of
  later pulses are below 60 (7.4% in the ORBIT-AF registry,
  https://doi.org/10.1161/JAHA.115.002031), 1.0% below 50 and 0.2% below 40. At the first one below
  50 the GP reviews the medicine for the rate and takes the pulse again within two weeks. Where it
  is still below 50, a medicine at its starting dose stops and a higher dose is reduced by a step;
  with heart failure the GP first calls the cardiologist. Below 40 the medicine stops that day, the
  GP does an ECG, and asks for electrolytes, thyroid function (each unless it is recent) and a
  cardiology review ("?AV block"). After a pulse of 50 or more a slow one is a new one. Once a
  medicine is stopped for it, the record starts no other for the rate, unless a hospital does. Of
  1,048 patients with a new atrial fibrillation 48 have a slow pulse, and 10 of them take such a
  medicine. **Hardly any stays slow on one**: none in 100,000 adults (seeds 4 to 8) and two in
  150,000 others, so a medicine reduced or stopped for that reason is not to be expected in a
  cohort. The design and the calls to judge are in
  `docs/superpowers/specs/2027-01-02-slow-pulse-design.md`.

  If the record itself starts another beta blocker later (for heart failure, say), the one started
  here stops that day, "changed to" the other: nobody has two (ruled 2026-12-30). Before the
  diagnosis nothing in the record shows it: no irregular pulse, no anticoagulant for it, no line on
  the problem list. A patient whose diabetes or kidney disease is found in the same history has all
  of them managed. Such a patient's collections are measured each from a stream of its own. Every
  patient with atrial fibrillation has another day of onset than before 2026-12-30, and with it
  other days for its medicines. Of the others only a few changed: those whose new kidney disease
  stops an NSAID or meets the yearly review. The design, with the rulings, the calls to judge and
  what was measured, are
  `docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md` (the GP) and
  `docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md` (the hospital).

  **Kidney disease is also found by a urine albumin that stays raised** (2026-12-25, issue
  134, step K1; `cohort/albuminuria_level.py`, `cohort/kidney_albuminuria.py`,
  `[onset.albuminuria]`). KDIGO and Kidney Health Australia call a urine albumin/creatinine
  ratio (uACR) of 3.0 mg/mmol or more that lasts three months kidney disease, whatever the
  eGFR. Every adult without kidney disease who has a uACR each year is followed for it
  (ruled 2026-12-25): everyone with type 2 diabetes, and 0.15 of those who have high blood
  pressure and no diabetes when the history begins, who have the ratio with their routine
  collection (ruled; the others have none, as before). That is about 260 of the 2,400 adults
  of a default cohort (1,318 of 12,000, seed 4).

  With diabetes the ratio is as high as it was. With high blood pressure alone the median is
  multiplied by a factor by age and sex (1.0 to 2.5,
  `[onset.albuminuria.hypertension_factor]`), fitted so that 13% are raised on one test and
  spread over age and sex as the National Health Measures Survey 2022-24 has albuminuria. Of
  the usual ratios of 3.0 or more in those followed, 0.125 are 30 to 200 (in general
  practice 13.2% of first raised ratios are above 30, Li 2025; the 200 is a judgement).

  A first raised ratio is repeated at 90 to 100 days for 0.30 (ruled; Li 2025 counted 30.3%
  within 6 months) and left to the next yearly one for the rest. The review of those results
  says "uACR raised: repeat uACR in 3 months, CKD if it stays raised" where the GP repeats,
  and nothing of it otherwise. A ratio under 3.0 starts the count again. Two raised ones 90
  days or more apart, with none of an acute admission or the 60 days after it, make the
  diagnosis at a visit within a week; 0.1 are passed over until the next raised routine
  ratio (ruled), and the note then says which results were not acted on and that the delay
  was explained. The note gives KDIGO's stage and names no cause: "CKD G2 A2 by KDIGO, cause
  not established. To consider: type 2 diabetes and hypertension". The rest is as above: the
  ultrasound, the urine microscopy (no red cells or casts), the NSAID that stops, the ACE
  inhibitor or ARB that may start, the action plan. The GP refers where the ratio stays
  above 70 mg/mmol (KDIGO's Figure 48). Of the 12,000, 147 are found so (47 at G1 and 100 at
  G2; 16 with A3), 19 of them start an ACE inhibitor or ARB and 3 are referred. A patient
  whose eGFR also crosses 60 (108 of the 365) has one course that reads both tests, and the
  first rule met makes the diagnosis.

  **Some have it on record when the history begins**: 0.25 of those whose usual ratio is 3.0
  or more on the first day (ruled; 49 of the 12,000). The condition is dated 3 months to 5
  years before the history (a judgement), `ckd_stage_at_start` is KDIGO's G1 or G2 of the
  usual eGFR, and the routine collections follow the action plan from the first day. It is
  added after the medicines are drawn and moves none.

  The prevalence of kidney disease is calibrated to an eGFR below 60 and does not count
  these, nor do the treatment shares of kidney disease (`[treatment_targets.ckd]`). A
  diagnosis by the ratio starts an ACE inhibitor or ARB in some people with diabetes, so
  `[treatment.type_2_diabetes] acei_arb` was fitted again (0.29, from 0.32): 0.518 of people
  with diabetes take one on the last day, against a target of 0.52. For the same seed,
  every adult with diabetes and those newly tested have other results than before, and
  people with diabetes may have other medicines; a child and every other adult are what they
  were. A yearly ratio can come two years apart (issue 146). The design, with the rulings
  and the session's calls, is `docs/superpowers/specs/2026-12-24-albuminuria-design.md`.

  **IgA nephropathy may be found during the history** (2026-12-27, issue 120, step D1;
  `cohort/glomerular*.py`, `data/glomerular.toml`): 1.41 new cases a year per 100,000 adults, by age
  and sex, times `--glomerular-disease N`. The first signs, the tests, the referral, the biopsy as the
  nephrologist's letter gives it, both conditions on the problem list, an ACE inhibitor or ARB in 0.86
  of those who may, and prednisolone for nine months or an SGLT2 inhibitor. Not in a remote community,
  nor beside other kidney disease, an admission or diabetes found in the same history. Each draw has a
  stream of its own: a cohort at `0` is the one of before, and every patient without the disease is the
  same at any N. The guide's
  [chapter 3](user/generation/03-conditions.md#a-glomerular-disease-found-during-the-history) has the
  course, and `docs/superpowers/specs/2026-12-27-glomerular-adult-design.md` the rulings and the
  session's calls.

  **ANCA-associated vasculitis may be found during the history** (2026-12-27, issue 120, step D2;
  `cohort/vasculitis*.py`, `[anca]` in `data/glomerular.toml`): 1.18 new cases a year per 100,000
  adults (0.93 per 100,000 people, all taken as adults), by age and sex, times the same
  `--glomerular-disease N`. Weeks of feeling unwell, a creatinine of 2 to 5 times the patient's own,
  the admission the next working day with ANCA and anti-GBM added to the sample, a discharge summary
  8 to 16 days later, prednisolone, rituximab and what goes with them, tests every two weeks and
  then monthly to six months, two nephrologist's letters, and chronic kidney disease on the problem
  list where the eGFR is still under 60 three months on (68% of them). An NSAID and an SGLT2
  inhibitor stop for good; an ACE inhibitor or ARB, a diuretic and metformin are withheld and come
  back where the kidneys allow. The same people are left out as for IgA nephropathy, and a cohort at
  `0` or a patient without the disease is as before. The guide's
  [chapter 3](user/generation/03-conditions.md#anca-associated-vasculitis) has the course, and the
  design's "As built: D2" the session's calls.

  **Advanced kidney disease may have a named cause** (2026-12-19 and 20, issue 120;
  `cohort/kidney_cause.py`, `[kidney_cause]`). A cause is drawn for an adult whose kidney
  disease was on record before the history and who has kidney failure or an eGFR below 30,
  the patients the nephrologist writes about: about 78 of the 2,400 adults of a default
  cohort (391 of 12,000, seed 4). About one in seven of them has a named cause (52 of the
  391): a glomerular disease (IgA nephropathy 4, focal segmental glomerulosclerosis 7,
  ANCA-associated vasculitis 7, lupus nephritis 3, membranous nephropathy 3, and "Chronic
  glomerulonephritis" 14 for the rest), polycystic kidney disease (14) or reflux nephropathy
  (none here). The shares are those of people starting dialysis or transplanted (ANZDATA
  2025, with its column for Aboriginal and Torres Strait Islander patients) for a patient on
  dialysis, and of Queensland's public kidney clinics (CKD.QLD) for the others. A patient
  with diabetes has a diabetic cause in 0.71 and 0.54 of the two groups, and the named
  causes share what is left. **The cause follows the patient's age** (ruled 2026-12-20:
  "median age seems wrong (too old) - please research and adjust"): each share is multiplied
  by a factor of the age band, how much commoner the cause is at that age than at all ages
  (`[kidney_cause.by_age]`). On dialysis the factors are ANZDATA's of 1989 to 2021 (a
  glomerular disease 1.90 at 18-39 and 0.58 at 80 or more); off it one Queensland clinic's,
  measured from the pie charts of its paper (2.82 under 35, 0.36 at 75-84). And **which
  glomerular disease follows the age and sex of each** at the start of dialysis
  (`glomerular_age`, `glomerular_male`; a United States registry, the one source with every
  type): lupus nephritis a median of 39 years and 18% men, vasculitis 66 years. So all 5
  eligible patients under 45 have a named cause and 14 of the 240 aged 75 or more, and the
  median age of those with one is 66 where it was 78 (on the same adults 87 had one before).
  They are still older than a registry's patients: the registries give the age at the start
  of dialysis, the cohort's patients mostly live with an eGFR below 30, nine in ten of them
  65 or older, as in the community. The sex of every glomerular disease, the normal reading
  of the quartiles, the patient's age standing for the age at the start of dialysis, and the
  measurement of the chart are the session's calls, listed in the design. The named cause is
  one more line of the problem list, dated 5 to 25 years before the history (a judgement),
  in adult life and not after the kidney disease. The nephrologist's letter states it ("due
  to IgA nephropathy, biopsy-proven in 2007"); the ultrasound of polycystic disease shows
  large kidneys full of cysts, and that of reflux nephropathy small, unequal, scarred ones
  (the lengths are judgements). A diabetic, hypertensive or uncertain cause is not a line of
  its own (ruled 2026-12-19): the letter reads it off the problem list, as before. **Lupus
  nephritis has its medicines on the medicine list** (ruled 2026-12-20), from the day the
  cause was found: hydroxychloroquine 200 mg daily for every such patient not on dialysis
  and a quarter of those on it, prednisolone 5 mg daily for a half and two fifths
  (`[kidney_cause.medicines]`). The shares on dialysis are a United States registry's; those
  off it and the doses are judgements, since no figure exists (`kidney_causes_advanced.md`).
  No other named cause has a medicine: guidelines avoid immunosuppression below an eGFR of
  30, and these causes were found years ago. The letter suggests no SGLT2 inhibitor to a
  patient with polycystic kidney disease, lupus nephritis or ANCA-associated vasculitis,
  whom the PBS items for chronic kidney disease exclude (`no_sglt2_inhibitor`), nor
  continues one "for kidney protection". The cause is drawn from a stream of its own, so
  every other patient is what they were. The design, with the rulings, is
  `docs/superpowers/specs/2026-12-19-kidney-cause-design.md`.

  The concept keys of the further conditions and of their medicine classes are this project's
  own. ReportTriage's terminology was read on 2026-11-29: it knows none of them and passes
  over them, and it knows an SSRI or SNRI as `ssri_snri`, a cause it weighs for a low
  sodium, so those eight antidepressants carry that key beside `antidepressant`
  (`[drug_concepts]`). ReportTriage has keys the cohort never sends, among them
  `potassium_supplement`, `trimethoprim`, `carbamazepine`, `amiodarone`, `methotrexate`,
  `clozapine`, `cirrhosis` and its haematological conditions: no cohort exercises the rules
  that read them. Nor those that read `type_1_diabetes`, which the cohort sends for a child
  only: such a child's results are an HbA1c now and then and the blood tests of an acute
  illness (see Children).
- **Medicines.** Medicines are drawn by condition, following `cohort.toml`, in the shares of 2025
  (see Treatment in 2025). Type 2 diabetes is treated with metformin, sulfonylureas, DPP-4
  inhibitors, SGLT2 inhibitors, GLP-1 receptor agonists and insulin; the second-line classes are
  commoner the higher the untreated HbA1c, and the mildest diabetes (untreated HbA1c below 50
  mmol/mol) is managed by diet alone. A DPP-4 inhibitor and a GLP-1 receptor agonist are never taken
  together. Atrial fibrillation may be treated with digoxin, and heart failure with sacubitril with
  valsartan. Diltiazem is given only for a fast rate at a new atrial fibrillation with asthma. 15%
  were started in the last 90 days, the "recently started medicine" that ReportTriage weighs. No
  medicine is taken below its eGFR limit (`[prescribing.min_egfr]`: metformin 30, SGLT2 inhibitors
  20, spironolactone and eplerenone 30, apixaban 25, dabigatran 30, rivaroxaban 15), so atrial
  fibrillation with advanced kidney disease is anticoagulated with warfarin. The one exception is
  deliberate: a quarter of the patients for whom an SGLT2 inhibitor is drawn below its limit take it
  all the same (`[prescribing.below_limit]`), a handful in a cohort of 2,000 and never on dialysis.
  This is seen in practice (the maintainer's observation from the emergency department); how often
  is not known, so the share is a knob. In heart failure only the beta blockers indicated for it are
  drawn (bisoprolol, carvedilol, metoprolol succinate, nebivolol), and not finerenone.
- **Medicines of the further conditions.** Antidepressants (SSRIs, SNRIs and mirtazapine)
  for depression and anxiety; a proton pump inhibitor for reflux; a salbutamol reliever, and
  for maintenance one inhaler at most (a corticosteroid alone or with a long-acting beta
  agonist in asthma; a long-acting antimuscarinic alone, with a beta agonist, or all three in
  one inhaler in COPD); paracetamol, an NSAID, an opioid or pregabalin for osteoarthritis and
  chronic back pain; a statin, an antiplatelet, a beta blocker, an ACE inhibitor or ARB, a
  long-acting nitrate and glyceryl trinitrate for ischaemic heart disease; levothyroxine;
  and denosumab, a bisphosphonate or zoledronic acid for osteoporosis. Three rules:
  - An antiplatelet is not added to an anticoagulant (`[prescribing] not_together`), as in
    atrial fibrillation with stable coronary disease. The year after a stent is not modelled.
  - An NSAID is not drawn below an eGFR of 30. Above it nothing stops one, so NSAIDs with
    CKD, an ACE inhibitor or a diuretic occur, as they do; the progress note then says "NSAID
    use to be reviewed" where it would otherwise say "avoid NSAIDs".
  - Asthma is never treated with a long-acting bronchodilator and no corticosteroid, and
    asthma with COPD is treated as its own group (`[treatment_groups]`).

  Only prescribed medicines are in the record: paracetamol, ibuprofen, aspirin and salbutamol
  bought without a prescription are not, and nor are the proton pump inhibitors taken without
  recorded reflux (about a third of them: Miller et al., *Aust Fam Physician* 2015). A strength
  is drawn by its share of prescriptions, not by what it is for: the higher strength of a
  triple inhaler, which is for asthma, can be drawn in COPD.
  Antidepressants lower sodium a little and NSAIDs raise creatinine a little
  (`[effects]`, illustrative).
- **Dose.** Each medicine has a strength and directions in the record (`strength`,
  `directions`, and `form` as the PBS item words it), and a note's medicine line is those
  joined: "perindopril 5 mg daily". The strength is drawn from the drug's PBS prescription
  shares by form and strength in 2025–26, and `pbs_item` is the item for that strength: for
  example apixaban 5 mg 72% and 2.5 mg 28%; rosuvastatin 10 mg 38%, 20 mg 25%, 5 mg 24%,
  40 mg 14%; perindopril arginine 5 mg 31%, 10 mg 24%, 2.5 mg 15% and the erbumine salt the
  rest. Forms below 5% of a drug's prescriptions are left out. Directions are in `[dosing]`
  in `cohort.toml` (daily unless the drug says otherwise; an extended-release form is
  written "XR"). An injected medicine has no strength, because its PBS item gives the
  content of a pen. A combination's strengths are rounded as it is prescribed (sacubitril
  with valsartan 49 mg/51 mg for the PBS item's 48.6 mg and 51.4 mg), and are written in the
  order of its name ("paracetamol + codeine 500 mg/30 mg"). A patch has no strength either:
  its PBS item gives what it contains, not a rate. Where a drug's forms are taken
  differently the directions follow the form (`[dosing.forms]`: modified-release
  paracetamol three times a day, a glyceryl trinitrate patch daily). A dose is not adjusted
  to the patient, but for the anticoagulant started at a new atrial fibrillation: of the
  others the share on apixaban 2.5 mg is right for the cohort, but it is not given to those
  whose age, weight and creatinine call for it.
- **Relatives.** One patient in a hundred is the twin of the patient drawn just before, and
  one in two hundred a parent or child with the same given and family name. They live at one
  address, attend one practice and have one Aboriginal and Torres Strait Islander status
  (issue 131: until 2026-12-22 each had their own); twins share a date of birth and a
  Medicare card, with different reference numbers. They are different people who look alike:
  `relative_of` and `relation` say so. 2.7% of Australians are a twin (ABS, *Births* 2025)
  and 68% of pairs are of one sex (Wang et al., *BMC Pregnancy Childbirth* 2018); how often
  both attend one practice is not known, so both shares are knobs. Neither of the two is
  ever a child, so a cohort with children has fewer such pairs; a child's own relation is to
  a parent (see Children).
- **Gender.** `sex` is the sex the record holds and messages carry, and what a reference
  interval follows. `gender` is the person's gender: for most the same, and for 0.5% to
  1.8% by age not (trans men, trans women and non-binary people in the shares of ABS,
  *Estimates and characteristics of LGBTI+ populations in Australia* 2022, an experimental
  estimate). Most of them go by a name of their gender (`preferred_name`); the given name
  is the one the record was made with. Gender is in the record only: PID-8 of a message is
  `sex`. Variations of sex characteristics and pronouns are not drawn. A child's gender is
  their sex.
- **The name a person goes by.** `preferred_name` is set where it is not the given name:
  the usual short form for 60% of people whose given name has one in the list (William as
  Bill), and the middle name for 8% of people who have one. Knobs: a third of the inpatients
  of one Victorian hospital preferred a name other than their legal first name (Parsons et
  al., *BMJ Open* 2016), and no population figure exists. The list of short forms is short,
  so only a few per cent of a cohort have a preferred name. Letters and messages use the
  given name.
- **Next of kin.** Four adults' records in five have one (a knob), and every child's names
  a parent (see Children): the family and given name and what they are to the patient. A
  partner is named by nine in ten of people who live with one, by sex and age as the 2021
  Census found (three quarters of men aged 45 to 84; a fifth of women of 85 and over);
  otherwise a parent, a child, a sibling, another relative or a friend, by age. Whom
  people name is not measured anywhere: that part is a judgement. A twin or same-name
  relative drawn with the cohort is always the next of kin, with their patient number. No
  telephone number is drawn: the numbers the regulator reserves for fiction could not be
  confirmed (its site could not be reached), and any other number could be a real
  person's.
- **Middle names.** Half of patients have one: it was absent from 41–54% of New South Wales
  and Western Australian hospital records (Brown et al., *BMC Med Res Methodol* 2017).
- **Visits.** Each routine collection is requested at a visit to the GP up to a week
  before, each progress note is written at one, and further consultations bring the yearly
  number near the MBS figure for the patient's age (4.4 a year at 18–19, 9.6 at 65–74,
  17.4 at 85 and over: GP services per patient in 2025). 16% of those are by telehealth
  (Productivity Commission, *Report on Government Services 2026*). In a practice with
  several GPs a quarter of consultations are with another GP (a knob). Only the review has
  a note. A child's only visits are the practice nurse's (see Children).
- **Blood pressure and pulse** are observations in the record, taken at visits in person. A
  patient has a usual untreated pressure, each blood-pressure-lowering class taken before
  the day lowers it by 9.1/5.5 mmHg (Law, Morris and Wald, *BMJ* 2009; a medicine started at
  the visit has not lowered its reading, fixed 2026-12-25), and each reading varies. The
  progress note states the reading of its own visit. Tuned so that 54% of treated patients
  read below 140/90, as in May Measurement Month Australia 2017 to 2021 (53.2% to 54.7%;
  Carnagarin et al.) and MedicineInsight 2017 (54.9% of diagnosed hypertension; Roseleur et
  al., *J Hypertens* 2021): the cohort gives 54–56%, with a mean of 135/80 on treatment
  (135.1/85.9 in May Measurement Month 2019). A test holds it. Nearly every patient with
  hypertension has a reading in the last year, where MedicineInsight found 85.3%: the
  cohort's records are more complete than real ones there.
- **Heart failure** is of reduced or preserved ejection fraction (`heart_failure_type`),
  half each, with an ejection fraction of 25–40% or 52–62% that the echocardiogram reports
  and the record holds as an observation. Sacubitril with valsartan is drawn only with a
  reduced ejection fraction, as the PBS restricts it. A beta blocker and an MRA are commoner
  where it is reduced (65% and 38%) than where it is preserved (35% and 12%): judgements,
  set so that the two types average the shares for heart failure as a whole, because no
  Australian share by type was found. ACE inhibitors and ARBs, loop diuretics and SGLT2
  inhibitors do not depend on the type. The half-and-half split is a round figure, for
  review.
- **Past medicines.** A record also holds medicines that were stopped or replaced, each
  with `stopped` and, where the record says, `reason_stopped` (`[past_medicines]` in
  `cohort.toml`). On 5,000 patients (seed 5) there are about 570, a third with no reason
  recorded. None of these is a medicine of the further conditions alone (no antidepressant
  changed for another, no NSAID stopped for dyspepsia); a course stops an NSAID, or an
  antiplatelet, for a reason of its own, and the paracetamol of a pain management review ends
  where the record starts another:

  | What | Share | Evidence |
  |---|---|---|
  | An ACE inhibitor stopped for cough, replaced by an ARB | 7% of patients now on an ARB | About 10% of people on an ACE inhibitor stop it for cough (4–19% in trials, none Australian); 39% of the class's PBS prescriptions are for an ACE inhibitor. |
  | A statin changed for another | 28% of patients on a statin | Talic et al., *Cardiovasc Drugs Ther* 2022 (PBS 10% sample). Muscle aches as the reason for a quarter is a judgement. |
  | Metformin stopped for diarrhoea or nausea | 11% of diabetic patients not on it | About 5% of those who start it (a UK review). |
  | An SGLT2 inhibitor stopped | 18% of diabetic patients not on one | 28% stopped within 12 months (Ofori-Asenso et al., *Adv Ther* 2019, PBS data). Reasons are a judgement. |
  | A calcium channel blocker stopped for ankle swelling | 3% of hypertensive patients not on one | About 6% on amlodipine (trials). |
  | A statin stopped and not replaced | 40% of patients with dyslipidaemia and no statin | A judgement from 45% discontinuing within a year at 65 and over (Ofori-Asenso et al., *Br J Clin Pharmacol* 2019). |
  | Warfarin before a direct oral anticoagulant | every such medicine the record would start before its PBS listing | Listed for atrial fibrillation on 1 August 2013 (rivaroxaban) and 1 September 2013 (apixaban, dabigatran): PBS DUSC, June 2016. |

  A replaced medicine ends the day its replacement starts, so results follow it: the check of
  electrolytes after starting the ARB is in the feed. PBS data record no reason for stopping,
  so every reason is a judgement.
- **Allergies and adverse reactions.** Each patient has an `allergy_status`: `recorded`
  (there are entries), `none_known`, or `not_asked` (5%; the RACGP Standards ask for at
  least 90% recorded). On 5,000 patients (seed 5), 21% have an entry, 1.5 each, and 8.2% have
  one for a penicillin. An entry has the substance as written, its `category` (drug, food,
  other), its group (`penicillins`, `opioids`…), `kind` (allergy or adverse effect, as
  recorded: a record often calls an intolerance an allergy), the `reaction` (null where the
  entry does not say, as for 39% of antibiotic entries), a `severity` in a quarter of them,
  whether the patient stated it or a clinician documented it, and a drugref moiety where it
  names a single drug that has one.

  | What | Value | Evidence |
  |---|---|---|
  | Any entry, by age | 12%, 17%, 21%, 24%; ×1.3 for women, ×0.7 for men | A judgement between 22% of South Australian adults reporting a drug allergy (Yuson et al., *Intern Med J* 2022) and 15.6% of patients with a reaction in South Australia's hospital record (Foreman et al., *Pharmacol Res Perspect* 2020). No general-practice study exists. |
  | Penicillins | a third of entries, 9% of patients | 9.3% of adults (Yuson 2022). |
  | Opioids | 13% of entries | 22% of drug reactions in the hospital record, halved for general practice (a judgement). |
  | Other antibiotics | cephalosporins 6%, sulfonamides 7%, macrolides 4%, tetracyclines 4% | Shares of antibiotic labels in Australian hospital patients (Trubiano et al., *Med J Aust* 2016). |
  | Foods and other | 19% and 6% | 21.8% of recorded reactions were not drugs (Foreman 2020). Single foods, latex and contrast are judgements. |
  | Reaction recorded | antibiotics: not known 39%, rash 25%, … | Trubiano 2016, Box 3; opioids from Inglis et al. 2021. |
  | Recorded as an allergy | 85%; penicillins 95%, opioids 65% | Foreman 2020 and Inglis et al. |

  A medicine stopped for an adverse effect is always on the list, as an adverse effect
  documented the day it was stopped, and is not started again in hospital. The progress note
  and the discharge summary state the list, and a rewrite that drops an entry is rejected.
  The hospital's antibiotic for pneumonia respects it: doxycycline, not amoxicillin, for a
  patient with a penicillin entry.

  An adult whose food allergy (shellfish, peanut, tree nuts) is recorded as anaphylaxis has one
  300 microgram adrenaline device (PBS 8698T) on the medicine list from the day the first such
  entry was recorded, as ASCIA recommends and as a child has (the maintainer, 2026-12-16, issue
  105). Other reactions, and an anaphylaxis to a drug, bring none.

  An entry is not drawn against what the record says the patient takes: no opioid entry for
  a patient with an opioid, no NSAID or aspirin entry for a patient with an NSAID or aspirin
  (`not_with_classes`, `not_with_drugs`). Morphine, codeine and aspirin entries are coded
  since 2026-11-29: FDA's register gives them no WHO INN, but drugref now admits a chemical
  with an RxNorm concept (its issue 26).
- **Days.** Collections, consultations and imaging fall on working days: not on a Sunday or
  a fixed-date national public holiday.
- **Panels.** EUC (sodium, potassium, urea, creatinine, eGFR), FBC, LFT (bilirubin, ALP, GGT, ALT,
  AST, albumin), lipids (total cholesterol, triglycerides, HDL, calculated LDL), HbA1c (IFCC
  mmol/mol and NGSP %), urine albumin/creatinine ratio, and INR. At a new atrial fibrillation there
  is a coagulation profile (`COAG`: PT, INR, APTT and fibrinogen; `cohort/coagulation.py`). Six more
  are added to a routine collection now and then (see Added tests): thyroid function (TSH, with free
  T4 where there is thyroid disease or the TSH is outside its interval), iron studies (ferritin,
  iron, transferrin, transferrin saturation), vitamin D, vitamin B12, CRP and PSA.
- **Results.** Results follow each patient's own baseline:
  - eGFR declines each year, faster in CKD and diabetes. Creatinine is derived from it by
    inverting CKD-EPI 2009 without its race coefficient, the equation Australian
    laboratories report (LOINC 62238-1), and eGFR above 90 is reported as ">90". No eGFR is
    reported before 18, by the recorded date of birth: the creatinine is sent alone,
    as Australian laboratories do for children (Australasian Creatinine Consensus Working
    Group, Med J Aust 2012;197:224-5; issue 57). A patient without CKD starts above 70, so
    few measure below 60 during the history: CKD prevalence is calibrated to measured eGFR
    below 60, and the rest of the cohort must not add to it.
  - Potassium rises with ACE inhibitors and ARBs, MRAs and CKD stage, and falls with
    diuretics.
  - Sodium falls with thiazides.
  - Haemoglobin falls with CKD stage.
  - INR runs at about 2.5 on warfarin, and climbs there evenly from the patient's own over the first
    14 days (ruled 2027-01-01; the even climb is illustrative). The report prints no reference interval and flags only a
    critical result (8.0 or more). The interval of people not anticoagulated (0.9–1.3) does not
    apply, and laboratories often do not have the indication for warfarin, so they cannot give a
    therapeutic range and do not flag against one (the maintainer, 2026-11-28). In the coagulation
    profile of a patient without warfarin it is about 1 and has that interval.
  - PT is the INR as printed times 11 seconds, the middle of its interval (9–13 seconds). APTT
    (25–38 seconds) and fibrinogen (1.7–4.5 g/L) are drawn around the middle of theirs, with a
    quarter of its width as the standard deviation. No fibrinogen is below 1.0 g/L, as nobody has a
    cause for one (ruled 2026-12-30). The three intervals are Pathology Queensland's, as two
    Queensland Clinical Guidelines print them (MN24.1-V13-R29 and MN26.13-V10-R31; the fibrinogen's
    is printed there for pregnancy at any gestation). The spread is illustrative: no distribution
    was read. The LOINC codes are 5902-2, 14979-9 and 3255-7 (release 2.83).
  - Urea rises as eGFR falls and on loop diuretics; on dialysis it is pre-dialysis high.
    Its usual level and its reference interval rise with age and differ by sex, as the AACB
    recommends (men 3.5–8.0 under 50, 4.0–9.0 at 50–69, 4.5–10.0 from 70; women 3.0–7.0,
    3.5–8.0, 4.0–9.0).
  - Sodium and potassium are flagged critical (`LL`, `HH`) at the RCPA-AACB alert
    thresholds (a draft of August 2025, accepted by the maintainer on 2026-11-28): sodium
    below 120 or above 155, potassium below 2.8 or above 6.2 mmol/L.
    ReportTriage's own limits differ (potassium 2.5 and 6.5), so a laboratory's critical
    flag and its band need not agree. No result in a typical cohort is that extreme.
  - HbA1c in diabetes starts from an untreated level and falls with each glucose-lowering
    class taken (`[effects.hba1c]`: 6 mmol/mol for a DPP-4 or SGLT2 inhibitor, 8 for
    metformin or a sulfonylurea, 12 for a GLP-1 receptor agonist, 14 for insulin, which is
    titrated and lowers it no further than 50). The
    untreated level is tuned so that about half of diabetic patients are at
    or below 53 mmol/mol (7.0%), matching ABS NHMS 2022–24 (50.9% of adults with known
    diabetes). Well-controlled patients below 42 mmol/mol occur, as they do in Australian
    practice with intensive treatment, and so does poor control. Reports give both units, %
    first then mmol/mol, because most Australian reports still lead with %. NGSP % is derived
    by the IFCC-NGSP master equation.
  - Lipids: statins lower LDL by about 45% and triglycerides a little. LDL is calculated
    by Friedewald, so the four lipid results always agree. Above a triglyceride of 4.5
    mmol/L the equation is invalid and no LDL is reported. `[laboratory] ldl_equation =
    "sampson"` in `cohort.toml` reports by the Sampson-NIH equation instead, to a
    triglyceride of 9.0. Results are flagged at the AACB's
    harmonised decision limits (2018).
  - Diabetes moves lipids and albuminuria (`[diabetes]` in `cohort.toml`): higher
    triglycerides and uACR, lower HDL and untreated total cholesterol. Diabetic patients take
    a statin with or without recorded dyslipidaemia (56% do). Together these are tuned so
    that the share of diabetic patients meeting each RACGP goal on their latest result matches
    ABS NHMS 2022–24 for adults with known diabetes:

    | Goal | NHMS 2022–24 | Cohort (seed 3, 8,000 patients, 806 with diabetes) |
    |---|---|---|
    | HbA1c ≤ 7.0% (53 mmol/mol) | 50.9% | 52.6% |
    | Total cholesterol < 4.0 mmol/L | 48.3% | 43.5% |
    | Triglycerides < 2.0 mmol/L (fasting) | 69.2% | 64.9% |
    | HDL ≥ 1.0 mmol/L | 80.6% | 81.5% |
    | uACR < 2.5 (male), < 3.5 (female) mg/mmol | 63.2% | 64.6% |
    | LDL < 2.0 mmol/L (fasting) | 45.2% | 49.7% |

    A test holds every row to within 8 points. The LDL and triglyceride figures are the
    survey's shares of the people who fasted (data cube Table 14.3). Its Table 15.3, which
    gives the other rows, prints 29.3% and 46.2% for these two, because there the third of
    people who did not fast count as not meeting the goal. Those were the targets until
    2026-12-23, and to reach them the cohort had triglycerides that were too high and an
    untreated LDL that was too low (issue 133).

    Without a statin, the cohort's patients with diabetes now have a mean total cholesterol
    of 4.9 mmol/L and a mean LDL of 2.7; American adults with diabetes on no
    cholesterol-lowering medicine had 5.0 and 3.0 (NHANES 2003–2012, Mercado et al., *PLoS
    One* 2018, doi:10.1371/journal.pone.0193756). No Australian figure was found. An LDL
    below 1.2 with no statin is still a little common: 8% of them, and about one in six
    under 45.
  - uACR rises with CKD stage and diabetes, and falls with ACE inhibitors, ARBs and SGLT2
    inhibitors. Its specimen is urine (OBR-15).
  - Albumin falls a little in CKD G4–G5.
  - A medicine's effect builds over its first fortnight, and every test adds its own
    variation.
- **Added tests.** In each year of the history a patient may have each of six tests with
  that year's first routine collection (`[requests]` in `cohort.toml`). No collection is
  added for them, and they are drawn from streams of their own, so a collection's other
  results are what they would be without them. On 6,000 patients (seed 5):

  | Test | Tested in a year | Outside the interval | Evidence |
  |---|---|---|---|
  | Thyroid function | 34% of women, 20% of men; everyone on levothyroxine | TSH: 24% on levothyroxine (22% above, 3% below); 7% of the rest above | 7.8 million Medicare thyroid tests in 2016–17; a quarter of people on thyroxine had an abnormal TSH (Empson et al., *Intern Med J* 2007); subclinical hypothyroidism in 5% (Walsh et al., *Med J Aust* 2016) |
  | Iron studies | 20% of women, 12% of men | ferritin below 30 ug/L in 23% of women under 50 and 1–3% of others; above its limit in about 12% | 6.7 million requests in 2017–18. The low-ferritin share is illustrative: no Australian adult figure was read |
  | Vitamin D | 21% of women, 11% of men; half of patients with osteoporosis | 23% below 50 nmol/L | 159 tests per 1,000 people in 2019, women 214 and men 105 (Gordon et al., *Med J Aust* 2020); 23% of adults deficient (ABS, *Australian Health Survey: Biomedical Results for Nutrients* 2011–12) |
  | Vitamin B12 | 8%; 15% on metformin | 1% below 150 pmol/L; 5% on metformin | BEACH 2015–16 order rates; metformin lowered B12 by 19% (de Jager et al., *BMJ* 2010, a Dutch trial) |
  | CRP | 6–8% | 10% above 5 mg/L | BEACH 2015–16 order rates; illustrative |
  | PSA | 12% of men (18% at 45–74) | 7% above the limit for age | 48% of men aged 50–69 tested in five years (Kohar et al., *Cancer Epidemiol* 2023); limits and rise with age from Oesterling et al., *JAMA* 1993, a United States community |

  The shares tested are approximations from test counts, not measured shares of people: no
  Australian table gives those. None of these analytes has a harmonised reference interval:
  the ones used are common among Australian laboratories (TSH 0.40–4.00 mIU/L, free T4 10–20
  pmol/L, ferritin 30–200 ug/L in women and 30–300 in men, vitamin D 50 nmol/L or more, B12
  150–700 pmol/L, CRP below 5 mg/L, PSA below 2.5, 3.5, 4.5 and 6.5 ug/L from 40, 50, 60 and
  70). The usual values behind them are illustrative (`extras.draw_extras`).
  - TSH on levothyroxine takes six weeks to settle from the untreated level, and is checked
    at the first routine collection after that.
  - Iron and transferrin follow ferritin: with ferritin below 30 the iron is low and the
    transferrin high, and the saturation is calculated from the two, so the four results
    agree. Haemoglobin does not yet follow iron stores.
  - The progress note quotes the added tests of the year before it and acts on those
    outside their interval: a TSH out of range on levothyroxine, a low ferritin (with
    referral for gastroscopy and colonoscopy discussed for a man or a woman of 50 or more),
    a low vitamin D or B12, a PSA above the range for age. A specialist's letter does not
    quote them.
- **Monitoring.** LFTs are done annually with the routine check, lipids annually with
  dyslipidaemia, diabetes or a statin, HbA1c at every diabetes review, and uACR annually with
  diabetes or CKD, in 0.15 of those with high blood pressure alone, and in a remote adult who
  had post-streptococcal glomerulonephritis as a child. Otherwise monitoring follows the condition: annual for everyone, 6-monthly
  for diabetes, 3-monthly for heart failure. CKD follows Kidney Health Australia's colour-coded
  clinical action plans (*CKD Management in Primary Care*, 5th edition, 2024), by eGFR category
  and the albuminuria category of the patient's usual uACR at the start of the history (for
  kidney disease found during the history, from the diagnosis and by its eGFR and uACR):
  yellow (G3a with A1; G1 or G2 with A2) every 12 months, orange (G3b with A1; G3a or G3b with A2) every 3–6
  months (135 days), red (A3 at any eGFR, or G4) every 1–3 months (60 days), and G5 monthly.
  The day counts within KHA's ranges were confirmed by the maintainer (2026-11-28). A2 is a
  uACR from 3.0 mg/mmol and A3 one above 30, for men and women alike, as the 5th edition has
  them; until 2026-12-17 the cohort used the 4th edition's cut-offs by sex (2.5 and 3.5, 25 and
  35; issue 116, the maintainer's ruling). The laboratory's flag keeps the ranges by sex of its
  2012 position statement.
  Electrolytes are rechecked 7–14 days after an ACE inhibitor, ARB, MRA or diuretic starts, and INR
  is checked monthly on warfarin. Where warfarin begins during the history, for whatever reason, the
  INR is first checked daily for five days, twice weekly for two weeks and weekly for four weeks
  (`[monitoring] warfarin_start_days`; the CARPA *Standard Treatment Manual*, 8th edition, and "How to
  manage warfarin therapy", *Australian Prescriber* 2015; ruled 2027-01-01; that it is stable after
  two weeks twice weekly is a judgement). After a new atrial fibrillation the kidneys are tested with the
  routine collections on a direct anticoagulant, about once a year, and about every six months
  (182 days, give or take a fifth) where the eGFR was 30 to 50 when it started (the Australian
  guideline asks for "at least twice yearly").
- **Smoking** (`cohort/risk_factors.py`, `[risk_factors]`; ruled 2026-12-25). Drawn after the conditions and
  given them, on streams of its own, so it changes no condition, result or visit: by the shares of 1.4
  million general-practice patients of 2022 by age and sex (MedicineInsight; current 15.0% at 18–34, 16.7%
  at 35–49, 4.7% from 71), and its ratios for COPD (current smokers 10.5 times and former smokers 5.4 times
  as often as people who never smoked), ischaemic heart disease, type 2 diabetes and high blood pressure.
  An Aboriginal or Torres Strait Islander adult of a remote community has the shares of the 2018–19 survey's
  remote areas (current 65.2% at 18–24, 39.7% from 55). The practice has a status on record for 86% to 92%
  by age, taken at one visit in person. **What it does not know is in no file.**
  - *Advice.* A review of a patient on record as a current smoker records advice to stop at 49% of reviews,
    65% in a remote community, and nothing otherwise ("not every visit will record smoking cessation
    advice": the maintainer, 2026-12-25).
  - *Medicines to stop.* 8% of smokers a year start a course on prescription, 17% in a remote community:
    varenicline, nicotine patches or bupropion (35%, 56% and 9%; remote 30%, 67% and 3%), from the PBS supply
    of 2025 and the Talking About The Smokes survey. 60% of varenicline ends with the starter pack.
    Below an eGFR of 30 only patches are drawn, and bupropion not beside an antidepressant, an opioid,
    insulin or a sulfonylurea: patches instead, a judgement. The `drug_class` is `smoking_cessation`; its
    `reason_stopped` is `course completed` or `course not completed`.

### Calibration

Condition prevalence by sex and age band is calibrated from ABS data (CC BY 4.0):

| Condition | Source | Measure |
|---|---|---|
| Hypertension | National Health Survey 2022, Table 3 | self-reported |
| Type 2 diabetes | National Health Survey 2022, Table 3 | self-reported type 2 (1.18 million people; type 1 and unknown type, 0.17 million, are not modelled) |
| Dyslipidaemia | National Health Survey 2022, Table 3 | self-reported high cholesterol |
| Heart failure | National Health Survey 2022, Table 3 | self-reported |
| CKD (G3a and worse) | National Health Measures Survey 2022–24, Table 3 | measured eGFR < 60 |
| Atrial fibrillation | Ball et al., *Med J Aust* 2015;202:32–35, Box 1 (the ABS surveys do not cover AF) | modelled prevalence by sex at 55 and over; about 0.1% below 55 |
| Ischaemic heart disease, asthma, COPD, osteoarthritis, osteoporosis | National Health Survey 2022, Table 3 | self-reported (ischaemic heart disease is angina, heart attack and other; osteoporosis includes osteopenia) |
| Depression | National Health Survey 2022, Table 3, × 0.65 | "depression / feeling depressed" is 12.4% of people; diagnosed depression in general practice 8.0% (Harrison et al., *PLoS One* 2017, BEACH 2012–16) |
| Anxiety | National Health Survey 2022, Table 3, × 0.34 | "anxiety disorders / feeling anxious, nervous or tense" is 17.1%; diagnosed anxiety 5.8% (same source) |
| Chronic low back pain | National Health Survey 2022, Table 3, × 0.3 | "back problems (dorsopathies)" is 19.9% of adults; chronic back pain is recorded for 6.7% of adult general-practice patients (González-Chica et al., *BMC Musculoskelet Disord* 2018) and 4.1% of the population (Harrison 2017) |
| Hypothyroidism | National Health Survey 2022, Table 3, × 0.8 | "disorders of thyroid gland" holds every thyroid disorder. 0.8 gives 4.6% of adults; 2.23 million levothyroxine prescriptions in 2025 put 4.7–5.5% on it (derived, assuming a pack lasts 200 days), and BEACH's 3.6% at 45–64 would give 0.5. The weakest of these |
| Gastro-oesophageal reflux disease | Harrison 2017 (4.9% of the population) and BEACH 2015–16 (7.0% at 45–64), shaped by age and sex as people dispensed a proton pump inhibitor in 2015–16 (Daniels et al., *Ther Adv Gastroenterol* 2020) | derived: the survey does not ask about reflux, and no Australian table gives it by age and sex |

Diagnosed conditions use self-report, which is what a GP record holds. CKD uses measured
eGFR, because the cohort defines CKD by eGFR and self-report misses most of it. Where the
survey's row is wider than what a GP records, it is multiplied by a `scale`, which
`cohort_calibration.toml` states beside the figures.

AF has no national count (AIHW). Ball et al. applied international, chiefly Rotterdam Study,
age- and sex-specific rates to Australians aged 55 and over. Their five-year rates are folded
into the cohort's bands with approximate 2014 population weights: men 1.0%, 6.0% and 14.9%
at 45–64, 65–74 and 75 and over; women 0.5%, 4.0% and 12.2%; 0.1% for both at 18–44. The
45–54 rate (0.3% men, 0.2% women) is an assumption; the article gives only "about 0.1%"
below 55. The cohort's own prevalence is higher, as for every condition, because most of it
is drawn from patients with at least one chronic condition.

Anticoagulation in AF is 60%. In Australian general practice, 52.0% of all AF patients had
an oral anticoagulant recorded in 2018, up from 39.5% in 2009 (Bezabhe et al., *Front
Pharmacol* 2021;12:586370, MedicineInsight, CC BY 4.0); the maintainer decided to extrapolate
the trend to 60% for the cohort's present (2026-11-28).

```bash
uv sync --extra calibrate
```

```bash
uv run shd-refdata fetch abs-nhs-2022
```

```bash
uv run shd-refdata fetch abs-nhms-2022-24
```

```bash
uv run shd-refdata fetch abs-census-2021-poa
```

```bash
uv run shd-refdata fetch pbs-date-of-supply
```

```bash
uv run python -m synthetichealthdata.cohort.calibrate
```

The last command writes [`synthetichealthdata/data/cohort_calibration.toml`](../synthetichealthdata/data/cohort_calibration.toml).
Each figure there is rebuilt from the ABS estimates ('000s): it sums the ABS age groups that
make up each cohort band and divides by their population, rather than averaging
proportions. The file records the table, row and columns behind every number.

Conditions also make each other more likely: CKD with diabetes and hypertension, heart
failure with AF. To keep each condition's overall prevalence at the ABS figure, its base
rate is divided by the mean of its multiplier. A test checks that the simulated prevalence
matches the calibration in every sex and age band.

The cohort's `chronic_share` (80% by default) then draws mostly from people with at least one
of the sixteen conditions, as the patients a practice sees are, so a cohort is deliberately
richer in disease than the population: hypertension in 27% of it, osteoarthritis and asthma
in 19% each, depression in 15% (seeds 3 and 5, 5,000 patients).

**Which drug of a class** a patient takes follows PBS prescription shares for the latest
complete financial year, from the PBS Date of Supply data (`shd-refdata fetch
pbs-date-of-supply`, 2025–26 today). For each class, prescriptions are summed by drug over
the class's ATC codes in `cohort.toml`, and drugs below 2% of the class are dropped. Each
drug also carries its most-supplied PBS item, which appears in `context.jsonl` as
`pbs_item`. For example:
- ACE inhibitors and ARBs (plain only): perindopril 27%, telmisartan 18%, candesartan 18%,
  irbesartan 14%, ramipril 12%, olmesartan 7%, valsartan 3%;
- statins: rosuvastatin 58%, atorvastatin 38%, simvastatin 4%;
- anticoagulants: apixaban 57%, rivaroxaban 30%, warfarin 9%, dabigatran 4%;
- antidepressants: escitalopram 22%, sertraline 21%, mirtazapine 12%, venlafaxine 12%,
  fluoxetine 10%, desvenlafaxine 8%, duloxetine 7%, citalopram 5%, paroxetine 3%;
- proton pump inhibitors: pantoprazole 50%, esomeprazole 34%, rabeprazole 10%, omeprazole 6%.

Two classes are not drawn by prescriptions, because prescriptions mislead for them, and
`cohort.toml` lists their weights (`shares = "listed"`): antiplatelets, because aspirin is
mostly bought without a prescription (aspirin 77% and clopidogrel 23%, an estimate;
ticagrelor is not drawn, because it is taken with aspirin for a year and not alone), and bone medicines, because denosumab is two prescriptions a year and a weekly
tablet thirteen (by people in 2025: denosumab 82%, risedronate 9%, alendronate 5%,
zoledronic acid 4%). Opioid shares are of prescriptions, so short courses weigh as much as
regular use: immediate-release oxycodone (28%) and paracetamol with codeine (24%) are
commoner than they are among people who take an opioid regularly. For review.

PBS data is used under the project's assumed permission, so the cohort manifest carries a
caution until that permission is confirmed in writing.

### Treatment in 2025

*Whether* a patient with a condition takes a class is set to represent calendar year 2025.
`[treatment_targets]` in `cohort.toml` gives the share of patients with each condition who
take each class, whatever it was prescribed for, and a test holds the cohort to it. The
probabilities in `[treatment]` were fitted to reach those shares. They are lower than the
shares, because a class is often drawn for another condition the patient has.

No source gives these shares for 2025. Each was reached from the latest Australian patient
count or share, carried forward by the change in PBS supply:

```bash
uv run python -m synthetichealthdata.cohort.pbs_trend FOLDER
```

`FOLDER` holds the PBS Date of Supply files for July 2020 to June 2026 and the item map. The
tool sums months of supply by class and calendar year, counting a 60-day prescription as two
months and a fixed-dose combination towards each ingredient's class:

| Months of supply, millions | 2021 | 2023 | 2025 | Change 2021 to 2025 |
|---|---|---|---|---|
| Metformin | 9.19 | 9.96 | 10.87 | ×1.18 |
| Sulfonylureas | 2.08 | 2.03 | 2.01 | ×0.97 |
| DPP-4 inhibitors | 4.04 | 4.20 | 4.26 | ×1.05 |
| SGLT2 inhibitors | 3.42 | 5.04 | 7.78 | ×2.28 |
| GLP-1 receptor agonists | 1.30 | 2.41 | 3.43 | ×2.65 |
| ACE inhibitors and ARBs | 38.88 | 40.81 | 42.64 | ×1.10 |
| Sacubitril with valsartan | 0.51 | 0.75 | 1.01 | ×1.98 |
| Mineralocorticoid antagonists | 0.84 | 1.01 | 1.29 | ×1.54 |
| Statins | 32.98 | 36.55 | 40.58 | ×1.23 |
| Direct oral anticoagulants | 6.20 | 7.27 | 8.37 | ×1.35 |
| Digoxin (prescriptions) | 0.31 | 0.30 | 0.28 | ×0.92 |

Studies of general-practice records (MedicineInsight) count only what one practice
prescribed, and read lower than PBS counts of the same year. Where both exist the PBS count
was used. Every figure below is an estimate for clinical review, good to about 5 points.

| Condition | Class | 2025 | How it was reached |
|---|---|---|---|
| Type 2 diabetes | no glucose-lowering medicine | 14% | ABS NHS 2022: 13.7% of people with diabetes took no action for it. BEACH 2015: 15.2%. It was 16% until some untreated patients began to be treated on an endocrinologist's advice. |
| | metformin | 68% | 1.14 million people in the last quarter of 2023 (PBS DUSC, semaglutide analysis, June 2024), about 86% of those supplied a diabetes medicine; supply up 7% by 2025, as was the number treated. Of the 84% treated that is 72%; set lower because metformin is also supplied for other reasons. Kept by the maintainer (2026-11-28) until better statistics exist: metformin use in general practice is falling slightly as semaglutide prescribing rises, often outside the PBS indication. |
| | sulfonylurea | 14% | 0.24 million people (same source); supply flat. |
| | DPP-4 inhibitor | 23% | 0.37 million people; supply up 1%. |
| | SGLT2 inhibitor | 32% | 0.43 million people; supply up 37% by 2025. About a quarter of 2025 supply was on the heart failure and kidney disease listings (items first supplied when those began), and half of that was taken to be for people without diabetes. |
| | GLP-1 receptor agonist | 22% | 0.25 million people; PBS supply up 27% by 2025, giving 19%. Raised because nearly half of GLP-1 use is private (Falster 2026). |
| | insulin | 16% | ABS NHS 2022: 24.0% of people with diabetes took insulin daily, and 9.6% of them have type 1, leaving 16% of type 2. The insulin-treated share of NDSS type 2 registrants was falling slowly to 2023 (Hamblin 2024). |
| | statin | 62% | 57.6% prescribed one in WA general practice to January 2022 (Mnatzaganian 2024); 60% in ANDA 2022. |
| | ACE inhibitor or ARB | 52% | 48.3% in MedicineInsight 2019 (Wallace 2025). |
| Hypertension | no blood pressure medicine | 13% | A judgement between two bounds from ABS NHS 2022 linked to the PBS: 94.5% of people reporting hypertension were dispensed a cardiovascular medicine (which includes statins), and 65% of all adults with hypertension, most of it not reported, an antihypertensive (AIHW 2026, read from search results only). |
| | ACE inhibitor or ARB, CCB, thiazide | 72%, 33%, 17% | Of people dispensed an antihypertensive in July 2023, 83%, 38% and 19% (PBS antihypertensive utilisation report, November 2024; thiazides mostly in combinations); supply steady since. Half of treated patients take one class, 35% two, 15% more; the cohort gives 51%, 37% and 11%. |
| | beta blocker | 16% | 26% of those dispensed an antihypertensive, for any reason; set lower for hypertension alone. A judgement. |
| High cholesterol | statin | 70% | No Australian figure for people who report high cholesterol was found. A judgement. |
| CKD (eGFR below 60) | ACE inhibitor or ARB | 60% | 55.3% in 2016 (Bezabhe 2020); 65.2% over 2011 to 2020 (Wallace 2025). |
| | statin | 52% | 46.1% in 2016; 54.4% over 2011 to 2020 (same sources). |
| | SGLT2 inhibitor | 16% | 4% in 2020–21, before the PBS listing for kidney disease (Neuen 2024); 18.5% of hospital patients with eGFR below 45 in 2024–25 (Wynter 2026). Built up from use in diabetes, the kidney disease listing and heart failure. |
| Atrial fibrillation | anticoagulant | 60% | The maintainer's decision of 2026-11-28, from 52.0% in 2018, confirmed for 2025. Continuing the 2009 to 2018 trend in a line gives 62%. |
| | beta blocker | 50% | Any rate or rhythm control fell from 72% to 60% over 2009 to 2018 while beta blockers rose (Bezabhe 2021). |
| | digoxin | 10% | 29% in 2009 and 15% in 2018 (same source); prescriptions down a further 8% from 2021 to 2025. |
| Heart failure | ACE inhibitor, ARB or sacubitril with valsartan | 70% | 40% on an ACE inhibitor and 32% on an ARB in general practice over 2013 to 2018 (SHAPE). Sacubitril with valsartan is a third of these: 21.7% of people on PBS heart failure medicines in April 2023, and supply up 35% since. |
| | beta blocker | 50% | 34% on one indicated for heart failure (SHAPE) and 50% on any (BEACH 2015). By ejection fraction: 65% where reduced and 35% where preserved, a judgement. |
| | loop diuretic | 60% | 57% (SHAPE); 70% on any diuretic (BEACH 2015). |
| | mineralocorticoid antagonist | 25% | About 17% (SHAPE); supply of spironolactone and eplerenone up about 40% from 2021 to 2025. By ejection fraction: 38% where reduced and 12% where preserved, a judgement. |
| | SGLT2 inhibitor | 40% | In June 2023, 12% of people on PBS heart failure medicines took one on the heart failure listing and 8% on another (PBS heart failure medicines utilisation report, May 2024); supply on the heart failure listing about tripled by 2025. |
| Ischaemic heart disease | statin, beta blocker, ACE inhibitor or ARB | 78%, 50%, 65% | Assembled, with no single source: of 130,926 general-practice patients with coronary disease in 2014–18, 44% of women and 61% of men were prescribed three or more of the four classes (Lee et al., *Heart* 2019, abstract only); 12 months after a heart attack treated by stent, statins covered 79% of days, ACE inhibitors or ARBs 62% and beta blockers 53% (Livori et al., *Heart Lung Circ* 2024). The weakest of the further conditions. |
| | antiplatelet | 72% | Three quarters (aspirin 92% at discharge after an acute coronary syndrome: Chow et al., *Heart Asia* 2019), less the patients who take an anticoagulant instead. An estimate. |
| | long-acting nitrate; glyceryl trinitrate | 10%; 30% | Derived from 2025 PBS supply over about 636,000 adults reporting ischaemic heart disease: 65,000 patient-years of isosorbide mononitrate and 0.41 million prescriptions of glyceryl trinitrate. No Australian share was found. |
| Asthma | reliever; corticosteroid with LABA; corticosteroid alone | 83%, 47%, 12% | 83.1% used a reliever in a year, 50.0% a combination inhaler and 16.1% a corticosteroid alone, some both (Reddel et al., *Med J Aust* 2026: 5,427 adults in 2021, corticosteroid use unchanged since 2012). |
| COPD | no maintenance inhaler | 35% | 47.3% with COPD alone and 19.2% with asthma as well, in general practice in 2016 (PBS post-market review of COPD medicines, 2017). The cohort gives 43% and 20%. |
| | triple; corticosteroid with LABA; LABA with LAMA; LAMA alone | 25%, 20%, 10%, 10% | Derived from 2025 PBS supply over about 648,000 adults reporting COPD: single-inhaler triple therapy 155,000 patient-years (up 61% since 2023), LAMA alone 87,000, LABA with LAMA 50,000. No patient-level Australian study later than 2016 was found. |
| | reliever | 60% | A judgement: salbutamol was 27% of COPD prescriptions in the 2017 review. |
| Depression | antidepressant | 60% | Between two anchors: 69.5% of patients aged 40 and over with current recorded depression were prescribed one in 2018 (Jahan et al., *BMC Prim Care* 2022, MedicineInsight), and 29.4% of people with any mental disorder in a year, by interview, were dispensed one (ABS National Study of Mental Health and Wellbeing 2020–22, Table 17). Set so that depression and anxiety together account for the 2.6 million patient-years of these antidepressants supplied in 2025. |
| Anxiety | antidepressant | 51% | A third of patients with anxiety alone (derived as above), and more of the many who also have depression. |
| Reflux | proton pump inhibitor | 80% | 83.1 per 100 reflux problems managed in 2012–14 (Miller et al., *Aust Fam Physician* 2015, BEACH). |
| Osteoarthritis; chronic back pain | regular paracetamol | 25%; 16% | 24.1% of people with arthritis and 15.9% with back problems took paracetamol daily (ABS NHS 2022, Table 27.3). |
| | NSAID | 20%; 15% | 20.5 per 100 knee osteoarthritis problems in 2010–16 (Bennell et al., *Lancet Reg Health West Pac* 2021, BEACH); PBS supply flat since. Back pain is a judgement below it. |
| | opioid | 8%; 12% | 9.1% of general-practice patients with a musculoskeletal condition were prescribed opioids long term in 2018 (Black-Tiong et al., *BMJ Open* 2021); PBS supply up 2% from 2023 to 2025. The split is a judgement. |
| | pregabalin | 3%; 11% | Derived: 338,000 patient-years in 2025, 52% of users with a back problem recorded (Schaffer et al., *BJGP Open* 2021). Osteoarthritis is a guess. |
| Hypothyroidism | levothyroxine | 95% | By construction: the prevalence is that of treated hypothyroidism. |
| Osteoporosis | denosumab, a bisphosphonate or zoledronic acid | 55% | A judgement: about 743,000 people were treated in 2025 and about 900,000 report osteoporosis or osteopenia, but osteopenia is mostly untreated. |

Sources: PBS Drug Utilisation Sub-Committee, analysis of semaglutide, June 2024; PBS
utilisation analyses of heart failure medicines (May 2024) and antihypertensives (November
2024); ABS National Health Survey 2022; Falster et al. 2026, doi:10.1002/bcp.70715; Hamblin
et al. 2024, PMID 39381086; Mnatzaganian et al. 2024, doi:10.1186/s12916-024-03698-0; Wallace
et al. 2025, doi:10.1111/dom.16608 and doi:10.1016/j.lanwpc.2025.101541; Bezabhe et al. 2020,
doi:10.3390/jcm9030783, and 2021, doi:10.3389/fphar.2021.586370 (anticoagulants) and
doi:10.1111/imj.15514 (digoxin); Neuen et al. 2024, doi:10.1016/j.lanwpc.2023.100988; Wynter
et al. 2026, doi:10.34067/KID.0000001323; the SHAPE study, ESC Heart Fail 2021,
doi:10.1002/ehf2.13661; BEACH SAND abstracts 236 and 238 (2015). For the further conditions,
every figure and how it was read (full text, abstract or a search result only) is in
`research_notes/Open issues, November 2026/conditions_and_treatment.md`, with identifiers:
Lee 2019, PMID 31337667; Livori 2024, PMID 38964944; Chow 2019, PMID 30728864; Reddel 2026,
doi:10.5694/mja2.70221; Jahan 2022, PMID 36526976; Miller 2015, PMID 26484482; Bennell 2021,
PMID 34527976; Black-Tiong 2021, PMID 33827841; Schaffer 2021, PMID 33172853.

Which drug of a class is drawn follows the PBS financial year 2025–26, the latest complete
one, which overlaps 2025 by half; the maintainer accepted the overlap (2026-11-28).

The other parameters (effect sizes, monitoring intervals) are in
[`synthetichealthdata/data/cohort.toml`](../synthetichealthdata/data/cohort.toml). They are
still **illustrative**.

## Children

A child is a patient under 18 on `--as-of`. Children are drawn on a path of their own
(`cohort/children.py`), beside the adults', so that no adult is redrawn or altered by them:
with `--child-share 0` a cohort is its adults alone, and a test pins their digest
(`tests/test_children.py`). The work comes in four pull requests, the second in two parts
(`docs/superpowers/specs/2026-11-30-paediatric-records-design.md`): a child has a household,
growth, immunisations since birth, the practice nurse's visits, and the GP's visits for
acute illness with their notes and short courses (pull request 2a), and for asthma, eczema, food
allergy and allergic rhinitis with their medicines and allergy list (pull request 2b, its first
half), and for ADHD and a teenager's anxiety and depression (its second half, in part), and the
tests those visits send, with their reports in the feed and the reference intervals and alert
limits of the child's age (pull request 3,
`docs/superpowers/specs/2026-12-06-paediatric-reports-design.md`), and nothing else yet (see
What it does not do yet). The parameters are in `synthetichealthdata/data/children.toml`,
`immunisation.toml`, `acute.toml` and `child_conditions.toml`, each value with its source or
marked a judgement or a knob; the research, with how each figure was read, is in
`research_notes/Children, November 2026/`.
The maintainer confirmed the judgements of this section as they stand on 2026-12-02: nurses
per GP, the share of girls, how often a child is measured, `parent_tries`, the spread of
school doses and the summer holidays they avoid, the blend of the two growth charts, the
ceiling of the weight z-score, and the hexavalent dose that stays outstanding.

**Who is a child, and how many.** Each patient number is a child or an adult by a draw of
its own (`spec.is_child`), so a larger cohort keeps the children it had. The share is
that of people with an MBS primary care service by a GP in 2025 who were aged 0 to 17:
20.2% (`[population] share`; the Department of Health workbook the adults' ages come from,
with 15 to 17 taken as three fifths of the 15–19 group). `--child-share` sets another
share, and 0 gives an adult cohort. `--patients` counts everyone, so a cohort has fewer
adults than before for the same `--patients`: 229 adults and 71 children in 300 patients,
and 4,008 and 992 in 5,000 (seed 1).

| What | Value | Source |
|---|---|---|
| Ages | 0–4 29.9%, 5–9 26.6%, 10–14 26.7%, 15–17 16.8% of children; the day of birth evenly within the band | The same workbook, 2025 |
| Girls | 49% to 14 years, 55% at 15–17 | A judgement: the workbook splits patients by sex in total only. About 48.7% of births are girls; adults aged 18–44 are 54.5% women (ABS *Patient Experiences 2024–25*) |

**A child's household.** A child is drawn into the household of an adult patient with a
lower number where one fits (`[families]`), so a larger cohort keeps every family it had.
Up to 40 earlier patients are tried at random (`parent_tries`, a knob), and the first who
fits is the parent:

- their age at the child's birth is 18 to 45 for a mother and 18 to 55 for a father, which
  holds 99.3% and 99.4% of births (ABS, *Births, Australia, 2024*, by age of mother and of
  father);
- they did not die during the history: a child is never linked to a dead parent;
- they were not drawn as the twin or same-name relative of the patient before them (a
  person with only one name can be a parent: see Identity noise);
- they have fewer than four children in the cohort (`max_children`, a knob: a parent and
  four children fill one Medicare card of five names), and none born within 300 days of
  this one (`min_sibling_gap_days`, a judgement), so there are no twins among children.

A linked child takes the parent's family name, address, practice, Aboriginal and Torres
Strait Islander status and Medicare card number, with an individual reference number of
their own (the next free digit after the parent's, and after an adult twin's on the same
card, going on from 9 to 1), and a Pensioner Concession Card or Health Care Card where the
parent holds one, not a Seniors Health Card. The parent is their next of kin, with their
patient number; `relative_of` names the parent and `relation` is `child`. Their usual GP
and laboratory are drawn as any patient's of that practice. One parent is linked and the
other is not drawn. The family name is the parent's for every child, which is right for
about 90% of children linked to a father and 61% linked to a mother (Victorian births
2005–2010, as reported by ABC News, read as a search summary): a stated simplification, so
that a reader sees the family in the record.

The windows of 18 to 45 and 18 to 55 years are filled almost evenly, so parents are older
at a child's birth than Australia's: as measured (8,000 patients, seed 9), mothers' median
age 34 with 27% aged 40 or over, and fathers' median 41 with 55% aged 40 or over, against
medians of 32.1 and 33.9 in 2024 (ABS, *Births, Australia, 2024*, read as a search
summary; `research_notes/Children, November 2026/families.md`). 54% of linked children are
linked to a father.

A child for whom no parent fits has a household of their own: an address, a Medicare card,
and a parent as next of kin who is not a patient, their mother for 97% (`mother_named`, a
judgement: the mother was the primary carer in 97% of families in the Longitudinal Study
of Australian Children, Wave 1). Their Aboriginal and Torres Strait Islander status and
concession card are drawn as for an adult of 35, a stated simplification.

Nearly every child is linked, more than in a real practice, many of whose children have
parents who attend elsewhere (no figure for how many was looked for): as measured, 98.3%
to 100% of children in a 300-patient cohort (seeds 1 to 5; 71 of 71 at seed 1) and 99.9%
to 100% in a 5,000-patient one (seeds 1 to 3; 992 of 992 at seed 1). `parent_tries` is the
knob. The manifest's `children` gives `total` and `with_parent_in_cohort`.

Because a child's status follows a parent's, fewer children are Aboriginal or Torres
Strait Islander than the ABS counts: 2.9% of the 760 children with a status recorded in
5,000 patients (seed 1), against 6.5% to 7.0% of children by five-year age group (ABS,
*Estimates of Aboriginal and Torres Strait Islander Australians*, 30 June 2021). A child's
gender is their sex. Middle names are drawn as for adults, and so is a short form of the
given name as the name a child goes by.

**The practice nurse.** Each practice has nurses, 0.35 for each GP and at least one
(`[practice] nurses_per_gp`, a judgement between 13,360 nurses in general practice over
40,375 GPs, 0.33, and one nurse to 2.3 GPs, 0.43, in 2008; both read as search summaries).
97.3% are women (APNA workforce survey 2023: You et al., *Nursing & Health Sciences* 2025,
read as a search summary). A nurse has an HPI-I and no Medicare provider number (a
judgement: practice nurses do not bill Medicare in their own right), is the `clinician` of
`role` `practice_nurse`, is named "Given Family, RN" (enrolled nurses vaccinate too, so
the title is a simplification), and is no one's usual GP. A cohort of 300 has one nurse,
10,000 has six. The nurses are drawn after everything else of a practice, so its GPs and
laboratories are what they were.

**Growth.** A child's weight, height and head circumference follow the charts Australian
practice uses: the WHO Child Growth Standards from birth to 24 months, which all
Australian jurisdictions agreed to adopt in 2012, and the CDC 2000 charts from 24 months,
which the NHMRC's dietary guidelines suggest (Royal Children's Hospital Melbourne, "The 10
top things about growth charts", 2013). Under 24 months height is recumbent length, and
head circumference is measured. The charts' L, M and S by age are in `data/growth_who.csv`
(weight, length and head circumference for age, birth to 24 months, from WHO's tables) and
`data/growth_cdc.csv` (weight, stature and BMI for age, 24 to 240 months, from CDC's data
files), with their values unchanged. Beyond 3 SD weight and BMI are extended as WHO
computes them, by the distance between the 2 and 3 SD curves.

**The WHO tables are in the repository by the maintainer's decision (2026-12-01).** WHO's
terms of use allow extracts to be reproduced for research or private study, not for
commercial purposes, with WHO acknowledged, and "reproduction or translation of
substantial portions" needs its "explicit, prior authorization in writing". The maintainer
clarified this use with WHO for an earlier project (GNUmed): WHO's concern was with
reproductions in print. WHO also distributes the same standards under GPL-3 in its R
package anthro (`research_notes/Children, November 2026/growth.md`, and the header of
`data/growth_who.csv`). The CDC charts are in the public domain, with attribution. The
manifest's `notices` acknowledge both.

| What | Value | Source |
|---|---|---|
| A child's place on the charts | Weight z-score drawn with mean 0.35 and SD 0.8; height correlated with it at 0.7; head independent | Mean and SD are calibrated knobs: on 20,000 girls aged 5 to 17, 27.3% at or above the CDC 85th BMI centile and 8.1% at or above the 95th, against 27.7% overweight or obese and 8.3% obese among children of 5 to 17 (ABS, *Waist circumference and BMI*, 2022, by the IOTF cut-offs, not CDC centiles). Correlation 0.63 to 0.75 in US NHANES (Naga Rajeev et al., *Int J Epidemiol* 2022, read as a search summary). Head a judgement |
| Weight that falters in infancy | 4% of children; weight z falls by 2.0 over six months, beginning in the first 18 months, and does not recover | 4% of term infants had sustained faltering (Gateshead Millennium Study, Wright et al., *Arch Dis Child* 2006). The fall is three centile spaces, NICE NG75's threshold for concern; onset and permanence are judgements |
| Weight that rises across centiles | 14% of children, from an age between 4 and 12, by 0.15 z a year to 17, to a weight z-score of 2.5 at most (`weight_z_max`) | The late-onset overweight group of LSAC, 4–5 to 10–11 years (Jansen et al., *PLoS ONE* 2013). The rate, the onset and the ceiling are judgements: the ceiling is about 117 kg for a girl of 17.9 and 114 kg for a boy, where the CDC curve's upper tail would go on past 150 kg |
| One reading | SD 0.38 cm for length and height, 0.24 cm for head, 0.05 kg for weight | WHO Multicentre Growth Reference Study's technical error of measurement (read as a search summary); weight a judgement |

Where the charts meet at 24 months they disagree: WHO's median weight lies at the 35th
(boys) and 32nd (girls) CDC centile, and WHO's median length 1.4 cm above the CDC median
height. A child who kept their z-scores across the change would gain 0.5 kg and lose 1.4
cm on their second birthday. So a child's size is kept continuous: the difference between
the charts at 24 months is taken off, all of it at 24 months and none from 36
(`chart_blend_months`, 12, a knob). From 36 months a child is where their z-scores put
them on the CDC charts, and between 2 and 3 years their centile on the CDC chart drifts to
it, as on a real change of chart.

A child is weighed and measured at 85% of the nurse's visits under 24 months and 50% from
24 months (`[nurse_visits] measured`, judgements: 85.2% of child and family health nurses
regularly measured infants' length and weight, Laws et al. 2015 as cited in a scoping
review, read as a search summary; no figure for general practice was found). Each
measurement is an observation (`weight`, `height`, `head_circumference`) of the visit, and
the note states it with its centile, and from 24 months the BMI and its centile.

**Immunisations.** Every child has their whole history since birth, whatever the length of
the cohort's history (`cohort/immunisation.py`). Each dose follows the schedule in force
on the day it fell due: `immunisation.toml` holds the National Immunisation Program
schedule as dated eras, 134 rows from the schedule of 2008 to that current from 9 October
2026, with the extra doses for Aboriginal and Torres Strait Islander children
(pneumococcal, hepatitis A, meningococcal B) and the state meningococcal B programs (SA
from 2018, Queensland from 2024, the Northern Territory from 2025, Tasmania from 2026).
Each era cites the NCIRS history tables, the NIP schedules of the day (archived copies),
Victoria's vaccine history timeline, the Australian Immunisation Handbook or a state's
health department. A child born before 2008 is given the schedule of 2008. Brands follow
the eras; where a schedule names two, each is drawn at even odds (a judgement: no share
was found), and a course keeps the brand it began with wherever the schedule of a later
dose names it (a judgement: a practice keeps to the vaccine it stocks).

- **Influenza**, from 6 months to under 5 years, in the seasons from 2019, drawn in April
  to June at 27.6% a season (2024 coverage of children 6 months to under 5: NCIRS, *Annual
  Immunisation Coverage Report 2024*; the same at every age, as no figure by year of age
  was found). Two doses four weeks apart in a child's first season: under 9 years to 2025,
  under 2 from 2026. A dose drawn within 28 days of a day on which the child is given
  schedule doses in their own setting is given that day instead
  (`influenza_with_schedule_days`, a knob), so that the nurse gives what is due at one
  visit; it can then fall up to four weeks outside April to June. A second dose is moved
  only to a day at least 28 days after the first. A child medically at risk (severe asthma
  while it lasts, type 1 diabetes from its diagnosis: see "Type 1 diabetes, severe asthma
  and influenza for children at risk") on the day their season opens is offered the dose at
  any age from 6 months, to the season's end.
- **The birth dose** of hepatitis B is given in hospital to 91.9% (timely in NSW in 2023;
  Doherty Institute, read as a search summary; no national figure was found).
- **School doses** (dTpa and HPV in year 7, meningococcal ACWY in year 10, and the
  adolescent doses of the state meningococcal B programs) are given within 90 days of the
  age they are due, whatever the child's lateness (`school_spread_days`, a judgement: no
  source said when in the school year), never in the summer holidays (a dose that would
  fall from 10 December to 31 January is moved to the first working day of February and as
  many days on as it was into them, so up to 148 days after it was due, a judgement: the
  states' holidays fall within those dates), and reach the practice's record for half (`school_recorded`, a knob: no figure
  was found). A nurse's note names a school program by its school year ("Next
  immunisations due at school, year 7 (about 2033)."), not by a day.
- **Another provider** gives the practice-setting doses of some children: 1 minus the
  share of vaccinations of children under 7 given in general practice in their state in
  2021, from 6.3% in Tasmania to 80.1% in the Northern Territory (NCIRS, *Annual
  Immunisation Coverage Report 2021*; a judgement that the share of doses stands for the
  share of children).
- **A rotavirus dose** past the Handbook's upper age limit is not given, nor the rest of
  that course.

A child is one kind for life (`[immunisation] kinds`): on time 86.2%, late 5.0%, partial
5.5% (each dose missed with probability 0.2) and none 3.3%, the children affected by
registered or presumed vaccination objection in 2013 (Beard et al., *Med J Aust* 2016,
read as a search summary). Of those with none, 60% have a recorded refusal
(`immunisation_status` `declined`) and the rest nothing (`none_recorded`): a judgement,
since objection has not been registered since 2016. The other three shares and the
lateness (a log-normal delay per child, longer for doses due at older ages, each schedule
point at least 28 days after the one before) are calibrated knobs, fitted together to the
Australian Immunisation Register's coverage and timeliness. As measured, on 10,000
non-Indigenous NSW children for each figure, assessed as the register assesses them
(`immunisation.fully_immunised`):

| | Register, 2025 | Cohort (seeds 9, 1 and 2) |
|---|---|---|
| Fully vaccinated at 12 months | 90.5% | 92.1% to 92.6% |
| Fully vaccinated at 24 months | 88.4% | 89.5% to 89.8% |
| Fully vaccinated at 60 months | 92.5% | 91.9% |
| DTP dose 2 within 30 days of 4 months | 79.7% | 78.0% to 78.3% |
| MMR dose 1 within 30 days of 12 months | 64.8% | 67.9% to 68.6% |

The register's figures are NCIRS, *Annual Immunisation Coverage Report 2025 – Summary*.
Coverage at 12 months runs about two points above the register's on every seed.

A dose the practice gave during the history has a batch number (two letters and four
digits, never a real one), a site (the anterolateral thigh under 12 months and the deltoid
from 12 months; the injections of one visit alternate sides; none for an oral vaccine),
the nurse who gave it and the visit. A dose given before the history, elsewhere, at school
or in hospital has less, as a register import would: no batch, site or nurse.
`immunisation_history` in `cohort.sqlite` lists every dose newest first, as a reader shows
them.

**The nurse's visits and notes.** Each day of the history on which the practice gave a
child doses is one visit in person with a nurse of the child's practice (`encounter`,
reason `immunisation`), between 9 am and 4.45 pm, and one note (`document` of kind
`progress_note`, title "Immunisation", written by the nurse; `cohort/nurse_visits.py`):

- the child's age (in weeks under 3 months, in months to 24 months, then in years and
  months);
- each dose, with what it protects against, its brand, dose number, batch and site;
- any measurements, each with its centile;
- "Observed for 15 minutes. No immediate reaction." (the Handbook's 15 minutes; immediate
  reactions are not drawn);
- "Catch-up: …" where the visit's most overdue dose was given more than 30 days after it
  fell due;
- "Outstanding: …", naming the doses due and not given that the practice would still
  give, but not a dose every antigen of which has the same or a later dose given (the
  register assumes the earlier ones). The 18-month DTPa is not outstanding once the 4-year
  DTPa and polio dose is given. A missed hexavalent dose still is after a later DTPa or Hib
  dose, for its hepatitis B and polio: a judgement, the register's rule read antigen by
  antigen;
- the date the next dose is due, or a school program's school year, or that none is.

The facts sidecar states each of these but the observation line as data. `--narrate` may
reword a note, as a practice nurse; the rewrite must keep each dose's brand, dose number,
batch and site together, every centile and every vaccine named as outstanding (see "Optional
rewriting by a local model"). A child's other visits are the GP's, for acute illness (below).
In 300 patients (seed 1) 25 of the 71 children have notes, 97 in all; in 5,000, 346 of the
992 children, 1,129 notes. Nearly every child under 5 has some (228 of 284), fewer at 5 to 9
(109 of 250), and few aged 10 to 17 (9 of 458, each medically at risk and given influenza):
within a three-year history the remaining doses of the others are school doses, given at
school.

**Acute illness (pull request 2a).** A child brings acute illnesses to the GP at the rate of their
age: MBS GP services per resident child in 2025 (5.3 a year at 0 to 4, 2.9 at 5 to 9, 2.8 at 10 to
14, 3.5 at 15 to 17), of which a judged 0.60 are for an acute illness, a first visit or its
review; a girl of 15 to 17 comes 1.3 times as often as a boy (a judgement). The presentations are
sixteen, weighted by age band on BEACH's rates per 100 encounters with children (a judgement built
on Bayram 2015, Biezen 2015, Charles 2004, Harrison 2011 and Henschke 2014): upper respiratory
infection, acute otitis media, viral illness, bronchiolitis (under 2), acute bronchitis (from 2),
tonsillitis, gastroenteritis, conjunctivitis, croup (6 months to 6 years), viral exanthem,
impetigo and laceration, and since pull request 3 the four that send a test: urinary tract
infection and pneumonia (both from 3 months: a younger infant is sent to hospital), ankle sprain
and wrist injury (from 2 years, a judgement the maintainer accepted on 2026-12-06; the two share
Henschke's rate of limb injuries equally, and the mix is the same for boys and girls). Under 5
years a GP relies mostly on the carer's account, and at 3 a child can tell very little (the
maintainer, 2026-12-06): until 60 months (`tells_from_months`) the history of a urinary infection
is what the parent has seen. Only the urinary infection has such a second wording. Respiratory
presentations weigh 1.18 times as much in winter and 0.77 in summer (Biezen 2015). No illness or
review falls on a day the nurse immunises the child. The parameters are in
`synthetichealthdata/data/acute.toml`, with each presentation's wording; the research in
`research_notes/Children, November 2026/acute_episodes.md`. The draws are in `cohort/acute.py`,
the visits and notes in `cohort/acute_visits.py`.

Each illness is a visit in person (`encounter`, reason `acute illness`), with the child's own GP
three times in four (`[encounters].usual_gp` in cohort.toml), and a note (`document` of kind
`progress_note`, titled by the presentation): the child's age, the history, the examination with a
temperature (an observation `temperature`, none for a laceration or impetigo; no infant under 3
months is drawn febrile, nor with a history of fever, as a GP would send one to hospital) and,
under 5 or where a dose is calculated, a weight (an observation `weight`), the assessment, and the
plan. The plan may write a short course: the share treated and the dose are from BEACH, RCH
Melbourne's guidelines and Therapeutic Guidelines as quoted (otitis media 0.75 amoxicillin 30
mg/kg twice daily for 5 days; tonsillitis 0.85 phenoxymethylpenicillin; croup 0.8 prednisolone 1
mg/kg once; and so on). A liquid dose is rounded to half a millilitre, moving to the stronger
liquid above 10 mL and never above the maximum; from 12 years, or from 50 kg at any age, an oral
antibiotic is given as capsules or tablets (the weight is the maintainer's rule of 2026-12-06: "at
least from a body weight of 50 kg onwards, tablets preferred over liquid"; a liquid for an older
child who will not swallow tablets is "a rarer exception", and is not drawn). A tablet is not cut:
trimethoprim with sulfamethoxazole is its 160 mg with 800 mg tablet from 40 kg, where one tablet
is the dose, and the liquid below. The course is a `medication` row from the visit to the end of
its days, `reason_stopped` `course completed` (one still running at `--as-of` is left open, with
no end and no reason), with its PBS item (none for mupirocin, nor for chloramphenicol drops but
for an Aboriginal or Torres Strait Islander child: a private script). The plan gives a safety net
in 0.75 of notes, and asks for a review in a share set by presentation (otitis media 0.25 in 2 to
3 days, bronchiolitis 0.3 the next day, laceration 0.5 in 5 to 10 days; judgements). The child
comes back for 0.8 of reviews: the review is a second visit (reason `review`) with the same GP and
a note of its own, naming the first in its facts (`review_of`), finding the illness settling or
not (0.2 not, a judgement); one not settling and not yet treated is given the presentation's first
medicine, the note giving the weight its dose is calculated from. A review that finds the illness
not settling and starts nothing new goes by its timing (the maintainer, 2026-12-06: "Not settling
within 2 days - continue current approach and review in 1-2 days unless worsening (then stat
review or ED). If > 2 days and not improving, review diagnosis and consider changing management
(eg different antibiotic)"): up to 2 days after the first visit the medicine or supportive care
continues and the child is to be reviewed again in 1 to 2 days; later the note says the diagnosis
was reviewed, and what continues. At such a late review on amoxicillin, otitis media and pneumonia
change it (the maintainer, 2026-12-15, issue 54; `second` of the presentation): otitis media is
switched to amoxicillin with clavulanic acid 22.5 mg/kg (max 875 mg) twice daily for 5 days (RCH's
flowchart; the 7:1 liquid 8319W or the 875 mg tablet 8254K), the amoxicillin stopping that day
(`not improving on review`); pneumonia keeps its amoxicillin and adds azithromycin 10 mg/kg (max
500 mg) once daily for 3 days (Children's Health Queensland; the liquid 8201P or the 500 mg tablet
4115N). The course is drawn on a stream of its own. No Australian source names a second medicine
for the other presentations, whose late review keeps its words. An infant under 12 months whose
pneumonia is not settling on its antibiotic is referred to the emergency department
(`hospital_under_months`, the maintainer, 2026-12-06; RCH: consult the paediatric team when
"outpatient therapy fails"). The wording is in `[unsettled]`, and the review's facts say which line
it wrote (`not_settling`: `early`, `late`, `changed`, `added` or `hospital`). A review not attended, or due after `--as-of`, is left open: the first note's
`review_due` with no review note.

No medicine is written twice at once (`cohort/courses.py`, issue 101): where the child is already
taking what a first visit would write, the plan continues it ("Continue amoxicillin 250 mg/5 mL 8
mL (400 mg) twice daily for 5 days, already started on 8 April 2024.") and the facts hold the line
as `continued`. For the same presentation late in the course, with less than 2 days or 25% of it
left (the maintainer, 2026-12-11; the day of the visit counts as left), the plan adds "consider a
change of medicine if they persist" ("usually continue, if residual symptoms late in the course,
consider change"). The change itself is not drawn. In 20,000 patients (seed 3) 33 notes continue a
course, 6 of them with that line.

The facts sidecar states the presentation, the problem, the temperature, the weight, each
course as the note words it, the safety net and the review's date. `--narrate` may reword a
note; the rewrite must keep every number, the problem and each medicine. In 300 patients (seed
1) 70 of the 71 children have acute notes: 396 first visits (7 of them asthma flares), 46
reviews, 11 reviews left open, 160 courses (1 still running); in 5,000, 961 of 992 children,
5,432 first visits (80 flares), 720 reviews, 200 left open and 1,993 courses. A visit's rate per
child-year meets its target: 3.19 first visits and reviews against 3.18 at 0 to 4 (3,000
children, seed 21). No two of a child's GP visits fall on one day: an illness and its review
keep clear of every earlier one's (issue 55).

**Skin sores in a remote community (issue 120, step R3; built 2026-12-23).** With `--remote`, a child
who is Aboriginal or Torres Strait Islander, or whose status is not recorded, is brought with
infected skin sores at the rate of remote clinics (0.78 new visits a year at 0 to 4, 0.66 at 5 to 9,
0.54 from 10; Hendrickx 2018 for the first, the others scaled from it) in place of the impetigo
above. The parameters are in `data/skin_sores.toml`, the code in `cohort/skin_sores.py`, the ruling
and its sources in `docs/superpowers/specs/2026-12-23-apsgn-design.md`. An episode is a note
(`-SKIN-n`, reason `acute illness`, presentation `skin_sores`) with a weight and a treatment: under
12 one injection of benzathine benzylpenicillin in 0.9 and trimethoprim with sulfamethoxazole for 3
days in 0.1; from 12 flucloxacillin for 7 days in two thirds and the injection in the others. The
injection is a `medication` row of one day with its dose in the directions and no strength. In 0.10
the child is back after 7 to 10 days with sores that have not healed (`-SKIN-nR`), and a swab is
sent. It is reported two or three days later (`-SWAB-n`, a `pathology_report`, `SWABMCS`, `MB`):
*Staphylococcus aureus* resistant to flucloxacillin, which is the report's actionable finding, with
the lists `susceptible` and `resistant` in the facts. The GP recalls the child and changes the
antibiotic (`-SKIN-nC`, reason `results review`, `result_of` the report): trimethoprim with
sulfamethoxazole, or clindamycin, which is meant for a quarter and reaches a fifth, as a child under
15 kg cannot have the capsule and there is no liquid. A result is missed as often as any other
(`[results].missed`): then no note answers it. The review a week later (`-SKIN-nF`) finds the sores
healed. New visits are 28 days or more apart, none begins while the child is on an antibiotic, and
none is on a day the child is seen otherwise.

**Post-streptococcal glomerulonephritis in a remote community (issue 120, step R3; built
2026-12-23).** The same children may have it, once at most, from 1 to 14 years: 390 cases a year per
100,000 in the communities of Cape York and the Torres Strait and 155 elsewhere, by the ages and sexes
of the Territory's cases. `cohort/apsgn.py` draws the illness, `apsgn_record.py` its days and
measurements, `apsgn_reports.py` the laboratory's reports and `apsgn_notes.py` the documents; every
figure is in `data/apsgn.toml` with its source or marked as a judgement. In 0.69 it follows skin sores:
3 to 6 weeks after the clinic's own visit for them where there was one within half a year of the day
drawn, otherwise sores that "were not brought to the clinic". In time order the record has:

- the clinic's note (`-GN-1`, reason `acute illness`, presentation `apsgn`) with the weight, the
  blood pressure (above the 95th centile for age in 0.86) and the dipstick, an injection of penicillin,
  and what was sent: two collections, `-N001` (`EUC`, `FBC`, `ACR`) reported the next day and `-N002`
  some days later with the new panels `COMPLEMENT` (C3 LOINC 4485-9, C4 4498-2) and `STREP` (ASOT
  5370-2, anti-DNase B 5133-4), a urine culture (`-GNU-1`: dysmorphic red cells above 500) and in some
  a swab of the sores (`-GNS-1`: *Streptococcus pyogenes* in 0.76);
- for a child sent to hospital (0.76 in Queensland, 0.92 in the Territory and New South Wales, 0.98 in
  Western Australia) the discharge summary (`-GNW-1`), which quotes the clinic's results where they
  were back, and the GP's filing note (`-GNF-1`). Those who are not sent have the lowest blood
  pressures and healthy kidneys, and are seen on the next days (`-GNC-n`, `check` `daily`);
- the follow-up: a check every week and a review at 6 to 8 weeks with bloods (`-N003`, `-GNR-1`), or in
  the Northern Territory the review alone, at 12 weeks. 0.57 come to it. For the others the checks
  just stop, and nothing says so: a gap for a reader to find;
- a condition `apsgn` on the problem list, from the filing of the summary, resolved at a review that
  finds the C3, the blood pressure and the protein normal.

A child with type 1 diabetes has none (its clinic's days are not among the record's visits). A child
still in hospital at `--as-of` has the clinic's note alone.

**The household (built 2026-12-23; `cohort/apsgn_household.py`, `[household]` of `data/apsgn.toml`).**
Where the illness is notifiable (the Northern Territory, Western Australia, Queensland) the clinic's
note notifies the Public Health Unit and calls the household in; in New South Wales it does neither,
by the ruling of 2026-12-19 ("no contact is traced"). For 0.63 of cases (Cropp 2025: contacts
documented for 43 of 68) the child's brothers and sisters who are patients are seen 1 to 5 days later,
each on a free working day: a visit (`-K001` on, reason `household contact`) and a note (`-GNH-n`,
presentation `apsgn_contact`, `contact_of` the id of the other child's `-GN-1`) with the weight, a
normal blood pressure, a clear dipstick and the skin: sores in 0.445 (Bowen 2015). One injection of
benzathine benzylpenicillin is given to a contact with sores at any age, and without sores at 1 to 14
in the Territory and 1 to 17 in Queensland (ruled 2026-12-23), unless the child had one in the last 28
days. Not seen: adults, a child born later, one with type 1 diabetes, one with the illness on record.
`draw_cohort` draws these children again with the visit (`children.with_households`); `draw_child`
alone gives none.

**The adult who had it as a child (built 2026-12-24; `cohort/apsgn_adult.py`,
`cohort/kidney_albuminuria.py`, `[adult]` of `data/apsgn.toml`).** One in twenty of the community's
Aboriginal and Torres Strait Islander adults (ruled 2026-12-23) has a condition
`apsgn_in_childhood`, dated at an age of the cases above and never coded, as ICD-11's code is for
the illness itself. A document states it as "Post-streptococcal glomerulonephritis in childhood
(1998)". It is past history: alone it makes no chronic condition review. The usual urine
albumin/creatinine ratio (ACR) is raised by age and sex as Hoy 2012 counted it in 177 people: 34
mg/mmol or more in 0.05, 0.14 and 0.14 of men and 0.13, 0.17 and 0.33 of women at 10 to 19, 20 to 29
and 30 to 39, and 3.4 to 34 in 0.15, 0.23 and 0.46, and 0.19, 0.36 and 0.39. From 40 on the last
shares are kept (accepted 2026-12-24: nobody that age was studied). Diabetes or kidney disease may already
give a higher one, which then counts. Blood pressure and kidney function are as everyone's. These
adults have the ACR once a year with their routine collection, as Kidney Health Australia's handbook
and the Kimberley's guideline ask of every Aboriginal and Torres Strait Islander adult; the others
of the community without kidney disease have it in some years, with diabetes or without
("Albuminuria in the community", below).

**Kidney disease found by the ratio (2026-12-24).** "Document CKD according to KDIGO" (ruled that
day). In those adults a first ratio of 3.0 or more is repeated at 90 to 100 days for 0.55 and left to
the next yearly one for the rest, and no diagnosis is passed over (ruled 2026-12-25, where everyone
else has 0.30 and 0.1: `[adult.ratio]`). None has the kidney disease on record when the history
begins (not ruled). Two raised ones 90 days or more apart, with none under 3.0 between them, put
kidney disease on record at a visit within a week, whatever the eGFR. The note gives the stage, "CKD G2 A2 by KDIGO, cause not
established", and names those of diabetes, high blood pressure, heart failure and the illness of
childhood that the patient has as what to consider. The rest is as for any kidney disease found during
the history (above): the ultrasound, the urine microscopy (for red cells and casts), the NSAID that
stops, the ACE inhibitor or ARB that starts low, and the action plan. Every other adult with a
yearly ratio is followed in the same way (2026-12-25, above: "Kidney disease is also found by a
urine albumin that stays raised").

**Albuminuria in the community (2026-12-25, issue 134, step K2; `[rates.albuminuria]` of
`data/remote.toml`).** Ruled that day, "all three" figures, for the Aboriginal and Torres Strait
Islander adults of a remote practice. With diabetes and no kidney disease, half are raised on one
test (69 of 140 tested in two rural Aboriginal health services, Hayes 2025): the median ratio is
multiplied by 1.8, on top of the factor everyone with diabetes has. All adults of an age are raised
as often as the survey found nationally, times remote over all areas (NATSIHMS 2022-24: 8.5%, 19.3%
and 27.0% at 18 to 34, 35 to 54 and from 55, times 30.5 over 16.5; a judgement, as no figure by
remoteness and age was found): 16%, 36% and 50%. For that the ratio of those with neither diabetes
nor kidney disease is multiplied by 1.0, 1.4 and 2.2 from 18, 35 and 55, whether or not they have
high blood pressure (never by less than 1: at 18 to 34 about 18% are raised, as the cohort's young
adults have more diabetes than the survey's). Raised is the survey's 2.5 mg/mmol in men and 3.5 in
women; both factors are fitted (`python -m synthetichealthdata.cohort.albuminuria_level remote`).
Those without diabetes or kidney disease have the ratio with a routine collection at a chance of
0.25, and 0.31 from 55, the rate of health checks (AIHW HPF Table D3.04.25: 42.8% and 53.0% of Very
Remote services' regular clients in 24 months; that a health check has a ratio is assumed), not
every year as the guidelines ask: each routine collection with no ratio in the 11 months before is
one chance, drawn once for the patient. **With diabetes the chance is 0.54 a year** (changed
2026-12-26: a ratio was recorded in 12 months for 53.5% and 54.2% of the regular clients with type 2
diabetes of Remote and Very Remote services, AIHW nKPI PI18), not every year as in a city; the
reviews of diabetes come twice a year, so a review without a ratio puts off the next for a year. A
raised ratio is then followed as in a city (above): 0.30 repeated at three months, kidney disease by
KDIGO once it has stayed raised, and 0.1 passed over. **Known when the history begins: 0.6 of those
with diabetes whose ratio is usually raised and 0.2 of the others** (changed 2026-12-26, a judgement
from three figures: the Territory's records code 39% of the Aboriginal adults who have kidney
disease, NT Health 2022; 72% of those whose record shows it have a coded diagnosis, Chen 2022, a
sample chosen for kidney disease; 49% of those with it have diabetes, CKD Consortium 2025). Of 9,077
such adults (12,000 adults of Aurukun, seed 4) 740 are found by the ratio in the three years, 441 of
them with diabetes, and 958 are known at the start; 124 are referred for an uncertain cause and 81
for a ratio above 70. Kidney disease is on the problem list of 20% on the first day and 29% on the
last, where 35% have it by their usual eGFR or ratio. A cohort has more disease than the community
has, as four adults in five are drawn with a chronic condition: as its residents
(`--chronic-share 0`) 26% have it, where the Northern Territory estimates 26.7%, and 14% and 21%
have it on record, where the shared record of the Fitzroy Valley's communities had 17% and 19% at
these ages (2011, Davis 2015) and that of a Central Australian community with screening 29%
(Gador-Whyte 2014; issue 152). Every figure behind a parameter was read again at its source; how
each of the others was read is marked in `research_notes/Open issues, November 2026/albuminuria.md`,
sections 5 to 7. The other patients of the practice are followed as in a city. The session's calls
are in the design's "As built: K2".

That urine shows red cells in 13.0% of men and 18.8% of women (Hoy 2012, Table 3;
`[adult.red_cells]`), with a finding `red_cells` in the report's facts. **The GP refers by KDIGO's
Figure 48** (ruled 2026-12-24; `cohort/kidney_referral.py`, `[adult.referral]`): a ratio that stays
above 70 mg/mmol, one that stays at 30 or more with red cells in the urine, or an uncertain cause,
read as no diabetes, high blood pressure or heart failure on the problem list (a judgement). The
plan of the note says so, and the nephrologist's letter follows. In twelve cohorts of 1,500 adults
(seeds 1 to 12, three each of Aurukun, Maningrida, Fitzroy Crossing and Wilcannia), of the 560 with
the history whose Aboriginal or Torres Strait Islander status is recorded, 308 were found to have
kidney disease this way, 53 of them had red cells and 172 were referred; the letter suggested an
SGLT2 inhibitor to 37, of whom 16 started one. (With those whose status is not recorded: 386 of
701.)

**Tests and their reports (pull request 3).** A first visit may send a test
(`cohort/acute_tests.py`, on a stream of the child's own, so that a test moves no other draw;
`[tests]` and each presentation's `tests` in `acute.toml`; the research in
`research_notes/Children, November 2026/paediatric_reports.md`):

- **Urine for microscopy and culture** at 0.95 of urinary infections (a judgement on RCH's
  "collect before antibiotics"). A single organism in 0.50, no significant growth in 0.35, mixed
  growth in 0.15 (a judgement: only 19% of GP-suspected infections under 5 were confirmed, Butler
  2015); mixed growth is 0.25 under 3 years, where the specimen is a clean catch (contaminated in
  26%, Tosif 2012), and 0.08 from 5 (midstream, 5%, Boon 2021). Of the organisms 0.85 are
  *Escherichia coli*, 0.08 *Proteus mirabilis* and 0.07 *Klebsiella pneumoniae* (a judgement on 69
  to 90% in three Australian children's studies; *Enterococcus* is left out, its treatment not
  researched). *E. coli* is resistant to amoxicillin in 42%, trimethoprim 22%, amoxicillin with
  clavulanic acid 12% and cefalexin 8%, the national figures for urinary *E. coli* in 2021 (AURA
  2023), in five patterns nested so that one of the two antibiotics written is always left (a
  judgement). The report is the adult's (`reports.urine_culture`), two or three days after the
  visit, or on the next working day.

- **A chest X-ray** at 0.02 of pneumonias: the maintainer's figure of 2026-12-06 ("perhaps one
  in 50 of uncomplicated pneumonia cases or less": a film is for respiratory distress of unknown
  cause or an illness not responding to treatment), in line with RCH ("not recommended
  routinely"). Consolidation on 0.20, the changes of a viral infection on 0.25, normal 0.55 (a
  judgement on 15% and 22% of films in two emergency departments, Williams 2013 and Ramgopal
  2022). What a film would show is drawn for every pneumonia, taken or not, because the blood
  results follow it.

- **An ankle X-ray** at 0.40 of ankle sprains and **a wrist X-ray** at 0.57 of wrist injuries
  (imaging for 40 and 57 of 100 lower and upper limb problems under 18, BEACH 2006-11, Henschke
  2014). A fracture on 0.12 of ankle films (a judgement below emergency departments' 21%, Dowling
  2009); on a wrist film a fracture on 0.35 at every age (a judgement below emergency departments'
  45 to 69%, Slaar 2012 and 2016, Snelling 2021 and 2024). Which fracture follows the age: a
  buckle (torus) fracture of the distal radius on 0.27 of films under 8 years, 0.25 at 8 to 12,
  0.08 at 13 to 15 and 0.03 from 16, and another fracture on the rest (0.08, 0.10, 0.27 and 0.32).
  The maintainer asked for it on 2026-12-06 ("most children I treat with buckle fractures are
  pre-school or at the most primary school age"); the weights are a judgement, which the
  maintainer confirmed that day, on the mean ages of 1,951 distal radius fractures at 4 to 18
  years (torus 9.4, SD 3.1; physeal 11.6, SD 2.9: Shah 2023, read as an abstract), which by a
  normal curve put 32% of torus fractures under 8, 55% at 8 to 12, 11% at 13 to 15 and 1.4% from
  16. The cohort's fall at 22%, 58%, 18% and 2%, because it sends few wrist films under 8; over
  all ages a buckle fracture is on 0.165 of films and another on 0.185. A buckle fracture here is
  the torus fracture, a compression of the cortex with no break through it, not a greenstick
  fracture (section 8 of the research note). The film is of the left or the right side in equal
  shares; the notes state no side. An X-ray is reported one or two working days after the visit (a
  judgement), from the imaging practice of the child's state, with no planted finding
  (`cohort/child_reports.py`).

- **A full blood count and CRP** at 0.10 of pneumonias (pathology for 9.9 of 100 pneumonia
  problems under 5, Biezen 2015) and 0.03 of viral illnesses (a judgement). The blood is
  collected the next working morning and reported 4 to 30 hours later, as an adult's (a
  simplification: many are collected on the day). Neutrophils and CRP are drawn log-normally
  from a median and quartiles by what the illness is (a viral illness: neutrophils 4.5 (3 to
  7.5), CRP 7 (3 to 23); pneumonia without consolidation 7 (4.5 to 11) and 20 (8 to 45); with
  consolidation 8.5 (5 to 13) and 50 (20 to 115): judgements built on Verbakel 2016 and Ramgopal
  2023); the other counts are a healthy child's (below), and the white cell count is the
  neutrophils and lymphocytes over 0.9 (a judgement for the other cells).

The reports join the record as an adult's do: an X-ray is an `imaging_report` (procedure `CXR`,
`XRANKLE` or `XRWRIST`, section `RAD`), a culture a `pathology_report` (`URINEMCS`, `MB`), blood a
collection with the panels FBC and CRP and the reason `acute illness`; all are in `feed.hl7`,
`documents.jsonl` and `cohort.sqlite`, under the practice's own number for the child (identity
noise does not reach a child). The n-th illness's reports are numbered `-IMG-n`, `-PATH-n` and
`-B00n`. A fracture, a consolidation and a significant organism are the report's actionable
finding (`incidental` in the facts, as for an adult's culture); the facts also give the `outcome`,
the key of the finding in `acute.toml`. A report that would be issued on or after `--as-of` is not
in the record: the note that sent it stands alone.

**The requester is the GP who sent the test** (the maintainer, 2026-12-06; issue 73): the GP the
child saw that day, who is another GP of the practice at one visit in four. That GP is the
recipient of an X-ray's or a culture's report, the `requested_by` of a blood collection
(`collection.requested_by_id`, database format 10; `requested_by` in `context.jsonl`), and the
doctor of PV1-9, ORC-12 and OBR-16 in the message. Every other collection is requested by the
usual GP as before: an adult's. The reports of a child's diabetes course are requested by the
diabetes team and copied to the GP (pull request 4e, below). A practice has the GPs its adults
need, so in a small cohort, where each practice has one, every test is the child's own GP's.

**The notes follow the results** (`cohort/acute_visits.py`). The first note's plan names each test
sent (its facts: `tests`). A review states the result of a report issued before it, and says a
result is awaited otherwise (facts `results`, the reports' ids, and `awaited`). A result needs
action where the organism is resistant to the antibiotic given (it is ceased, `reason_stopped`
`resistant organism on culture`, and the first of the two antibiotics the organism is susceptible
to is written: `switch`); where a film shows consolidation in a child given no antibiotic
(amoxicillin is written, `treat`, even where the review finds the child better: common practice,
the maintainer, 2026-12-06); and for a fracture (a buckle fracture a removable wrist splint for 3
weeks with no further X-ray, `splint`; another fracture a backslab and the fracture clinic,
`refer`: RCH's guideline for distal radius fractures, read 2026-12-06). **A GP should answer every
result that needs action, and some are missed regardless** (the maintainer, 2026-12-06): 0.07 are
missed, a knob (`[results].missed`; the share of abnormal results a patient was not told of in 23
United States primary care practices, Casalino 2009, read as an abstract), and stay in the record
unanswered, for a reader to find; a review after a missed result says nothing of it. The others
are answered on the next working day the child has no other visit: at the review, if that falls
after the report and no later, or at a visit of its own (an `encounter` in person with the reason
`results review`, with the GP who sent the test, and a note `-ACU-nC` whose facts name the report,
`result_of`, the first visit, `first_visit`, and the `action`). A dose is written for a weight
measured that day. A result that would be answered on or after `--as-of` is not answered yet.

**The fracture clinic writes back** (`cohort/child_letters.py`, `data/child_letters.toml`; the
design is `docs/superpowers/specs/2026-12-07-fracture-clinic-letters-design.md`). A fracture the
GP refers (a note whose facts have the `action` `refer`) is seen at the fracture clinic of the
Synthetic Children's Hospital of the child's state, which writes to the GP who referred after each
visit (a `specialist_letter`, specialty Orthopaedics, id `-FRX-n-v`: n the film's illness, v the
visit) and discharges the child once the fracture has healed (the maintainer, 2026-12-07: "Clinic
writes after each visit (most do)"; "Discharges always after healing"). The schedule is RCH's
(read 2026-12-07): an undisplaced distal radius fracture is seen 2 to 7 days after the backslab
(an X-ray in plaster, a below-elbow cast for 6 weeks) and at 6 weeks (the cast off, healed,
discharged, a gradual return to sport 4 to 6 weeks later); an undisplaced distal fibula fracture
at 7 to 10 days (a below-knee cast, non-weight bearing) and at 4 weeks (the cast off, healed,
weight bearing as tolerated, discharged, a return to sport over the next 2 weeks: a judgement on
Lurie Children's Hospital's "4-6 weeks"; the discharge, the return to sport and the wording were
confirmed by the maintainer on the examples, 2026-12-07: "Very good - matches my own experience").
A visit falls Monday to Friday, and not on a fixed national holiday (a drawn day that does not is
moved to the next that does). Every referred child attends and every fracture keeps its position
(judgements). The first letter states the day the GP first saw the child; every letter states the
day of the referral and backslab, the clinic's X-ray, the management, the advice, and the next
visit's date or the discharge; its facts hold each. A visit on or after `--as-of` has no letter yet.
A missed fracture has no referral, so no letter. The letters are drawn from a stream of their own,
so nothing else in a record moves. The GP's notes do not mention them, and the clinic's films are
not in the feed (they are reported to the clinic).

**A result that asks for no change in management is seldom told at all** (the maintainer,
2026-12-06: such results "can be answered by phone", and "most normal results are never told,
unless they change management or patient anxious about them"): a culture with no growth, mixed
growth or an organism susceptible to the antibiotic given, a film with no fracture, and every
blood result, which is stated and never acted on, even at an alert limit (accepted by the
maintainer the same day). For about 1 in 20 illnesses with such a result (`[results].told_share`,
0.05, the maintainer's figure: the anxious carer; an abnormal result that changes nothing is
treated like a normal one) the GP who sent the test telephones on the working day after the
illness's last such report, or the next one on which the child has no other visit: an `encounter`
with the mode `telehealth` and the reason `results review`, and a note `-ACU-nT`, titled
"Telephone:" and the presentation, whose facts list the reports told (`results`) and the first
visit; it writes no medicine and records no temperature or weight, and its plan line is
`[results].told` (the wording is "realistic": the maintainer, 2026-12-06). A culture with no
growth does not stop the antibiotic (the maintainer, the same day: "If the patient was symptomatic
suggestive of UTI at the time of prescribing, we would not routinely stop the antibiotic based on
a negative culture"; every urinary infection of the cohort is symptomatic). A result a review has
stated by that day is not telephoned as well; a review that happens anyway states every such
result that is in. A call that would fall on or after `--as-of` is not made yet.

What follows a test is drawn on a stream of the illness's own (`"results"` and the illness's
number; issue 94, pull request 97): the time of the visit that answers a result, whether a call is
made and when, and the coding of a course a result starts. So sending a test, or an as-of date that
cuts off its answer, moves no other visit of the child: the first-visit notes are those the child
would have with no test sent, apart from the lines that send it (`tests/test_acute_visits.py`).
That change moved the same seed's cohort for a child with a test sent (420 of 3,000 children, seed
13, among them 33 calls where there were 22): the times of a result's visit and of a call, who is
called, and the draws of the child's later first visits and reviews. A child with no test sent, and
every adult, is unchanged.

A urinary infection is always treated: cefalexin 20 mg/kg three times daily for 0.9, and
trimethoprim with sulfamethoxazole 4 mg/kg of trimethoprim twice daily for 0.1, both for 5 days
(RCH; the shares a judgement that gives cefalexin the shares of trimethoprim alone, which has no
oral liquid on the PBS, and of amoxicillin with clavulanic acid, whose item was not read). The
combination has no single substance, so it is never given a drugref code
(`[coding].uncoded_combinations`). Pneumonia is given amoxicillin 30 mg/kg three times daily for
5 days in 0.7 (65.6 of 100 under 5, Biezen 2015), and reviewed in one or two days in 0.7 (RCH:
"medical review in 24-48 hrs"; the share a judgement).

In 5,000 patients (seed 1) the 992 children's visits send 230 tests: 100 urine cultures (of 106
urinary infections; 48 grow an organism, 42 of them *E. coli*), 65 wrist and 41 ankle X-rays (19 and
8 fractures), 3 chest X-rays (of 70 pneumonias) and 21 blood collections. 29 results need action and
all 29 are answered, each at a visit of its own: 19 fractures referred, 8 splinted, 2 antibiotics
changed (with 1,500 children whose every illness sends its test, 0.93 are answered:
`tests/test_acute_tests.py`). Of the results that need no action 9 are told by telephone and 45 are
stated at a review; the others are never told. 62 of the 230 tests were sent by another GP of the
practice than the child's own. In 300 patients (seed 1) 14 tests are sent, no result is told by
telephone, and the feed holds 14 messages about children among its 1,013.

**Reference intervals and alert limits by age (pull request 3).** A laboratory prints the interval
of the patient's age, so `cohort/analytes.py` holds each analyte's intervals and alert limits as
bands by age (`Analyte.by_age` and `critical_by_age`), read by the age at the collection as a
laboratory counts it (`child_results.years_old`): by the day until 8 months, and in whole calendar
months from then, so that a band which begins at 6 years begins on the sixth birthday. The
maintainer chose the sources on 2026-12-06: for the full blood count (haemoglobin, white cells,
neutrophils, lymphocytes, platelets) and urea, SA Pathology's adult and paediatric reference
intervals (PUB-0816 v5, 30 July 2026), with its haematology alert limits under 18; for sodium,
potassium (the serum set) and creatinine, the Australasian harmonised paediatric intervals (Tate
et al., *Clin Biochem Rev* 2014, Table 2; creatinine's bands run to 19); for the chemistry alert
limits, the RCPA-AACB draft of 28 August 2025 (potassium under 6 months: below 3.0, or above the
upper reference limit). Each value was read again from its source before it was written, and each
band is tested on its first day and the day before (`tests/test_paediatric_intervals.py`), and the
count of an age from two dates in `tests/test_child_results.py`. HbA1c has no interval under 18
(SA Pathology prints "no result limits"), and CRP is below 5 mg/L at every age. An infant's normal
lymphocyte count (to 17.0 in the first weeks) is above the adult's alert limit of 10, so there is
no lymphocyte alert under 18. Since pull request 4e, TSH, free T4, the lipids and the urine
albumin/creatinine ratio have SA Pathology's intervals by age under 18 (PUB-0816 v5, read for
4e); tTG-IgA (under 4 U/mL, a judgement: no Australian cut-off was found) and total IgA (0.8 to
4.0 g/L, an Auckland guide) have the adult's at every age, as no child's was found (the
maintainer, 2026-12-09: adult intervals until children's are found). The other analytes keep the
adult's interval at every age: none is measured in a child (issue 72 for the day one is).

A healthy child's value is drawn log-normally from the printed interval, its limits taken as the
2.5th and 97.5th centiles (`cohort/child_results.py`), so about one in twenty falls outside and
is flagged, as in life. An adult's values are unchanged: a test pins the digest of a cohort
without children, and it moved only by the intervals and flags of results collected under 19,
and the urea of a patient under 18 when their history begins, whose usual level is drawn within
the interval of the age (proved on 120 and 1,500 patients before the digest was pinned again).

**HbA1c in type 1 diabetes (pull request 3; the diabetes course's since 4e).** The diabetes team
measures a child's HbA1c at each visit, 3.4 times a year (Holmes-Walker 2023, ADDN 2019). The
level is the mean of the child's age (58 mmol/mol under 10, 62 at 10 to 14, 66 at 15 to 17:
judgements that move ADDN's 2019 means down by 3) plus the child's own distance from it (SD 12.5)
plus each measurement's (SD 6), never below 38 (judgements: together the research's SD of 14;
`[hba1c]` in `child_conditions.toml`). Since pull request 4e the course draws it (below): every
value is in the clinic's letter, and one a laboratory measured (every private visit's, 0.2 of the
hospital's: `to_gp`, a judgement) is also a report copied to the GP, the panel HBA1C with the
reason `diabetes review`, numbered `-H00n`, in both units, with no interval and so no flag.
`cohort/child_monitoring.py` keeps only `ngsp` and the reason. A child's HbA1c is rare and stays
so (the maintainer, 2026-12-06). The exception the maintainer sees, type 2 diabetes in very obese
children from 10 years, is not drawn (a candidate in `docs/ROADMAP.md`).

**Long-term conditions (pull request 2b, its first half).** A child may have asthma, atopic
eczema, a food allergy (egg, peanut, tree nuts, cow's milk) or allergic rhinitis. Each has a
course: the age it is diagnosed at, from a curve of the share diagnosed by each age, and for all
but rhinitis the age it remits at, from a curve of the share in remission by the years since
diagnosis. The onset curves are derived so that the share with the condition current meets the
cited figures (asthma: ABS National Health Survey 2022 and AIHW, boys 13.1% at 5 to 9; eczema and
food allergy: HealthNuts and SchoolNuts, Melbourne; rhinitis: ABS 2022 and HealthNuts); a test
holds them within 15%. The fit is `cohort/onset_fit.py` (non-negative least squares on the steps
between the ages of a curve's points, which are chosen by hand; run it as a module to see each
curve beside its fit), and a second test holds each curve to it, but for eczema's and ADHD's,
which have more points than cited figures. The remission curves are judgements from the research
(eczema half remitted by 6, egg allergy 89% resolved by 6, peanut 29%). A food allergy is drawn
mostly in a child whose eczema began before 2 (SchoolNuts' adjusted odds ratio 14.1, taken as a
risk ratio) and in boys (1.3 times girls), and a child born from 2016 has peanut allergy 0.84
times as often (2.6% against 3.1% at 12 months, Soriano et al., JAMA 2022; the maintainer's choice
of 2026-12-15). The parameters are in `synthetichealthdata/data/child_conditions.toml`, each with
its source or marked a judgement; the research in
`research_notes/Children, November 2026/childhood_conditions.md`; the draws in
`cohort/child_conditions.py`, the record and visits in `cohort/condition_visits.py`.

A condition is a `condition` row from its diagnosis; one that resolves keeps its row, with the day
in the new column `resolved` (context.jsonl's `resolved`, and `active` false). Eczema, allergic
rhinitis and food allergy (ICD-11 4A85.2, Food hypersensitivity, one row for each food) are coded
with entities read from Wikidata, which gives asthma the entity WHO's API gave: to be read from
WHO's API. A diagnosis or a resolution within the history is a GP's visit (reason `consultation`)
with a note on the day; while the condition is current the GP reviews it (asthma once a year,
eczema once a year under 5 and every two years later, a food allergy every two years: judgements
from BEACH and the research), and an asthma or food allergy visit other than a resolution weighs
and measures the child (observations `weight` and `height`).

The medicines follow the Australian Asthma Handbook by age: under 12, salbutamol by spacer for all,
and a preventer for half (under 6 fluticasone 50 micrograms, or montelukast 4 mg from 2; 6 to 11
budesonide 200 micrograms, or montelukast 5 mg); from 12, budesonide with formoterol as needed
(0.6), as maintenance and reliever (0.2), or budesonide with salbutamol (0.2). Those shares are of
all children with asthma: a fifth have it severe and take the regimen of severe asthma (below), and
the others' shares are rescaled to keep them. The regimen is redrawn at a review within 90 days
after the sixth and twelfth birthdays (before the history, on the day drawn, with no visit; not for
a child diagnosed from that birthday on, who was given the new age's regimen then: issue 69), the
old medicines stopped with `reason_stopped` `changed at asthma review`. An inhaled steroid or
montelukast started is reviewed in 4 to 6 weeks, or left open (`review_due`) where the child does
not come back. A note records a written asthma action plan at 0.7 of asthma visits. Eczema is given
a topical steroid at diagnosis (under 2 hydrocortisone 1% or methylprednisolone aceponate; later
mostly methylprednisolone aceponate, judgements). An allergy recorded as anaphylaxis always brings
an adrenaline device (ASCIA; the maintainer, 2026-12-15, issue 59); any other peanut or tree nut
allergy brings one for 0.8, egg or milk for 0.2: 150 micrograms (300 from 5 years), then
300 micrograms once the child is weighed at 20 kg or more at a food allergy review (one is drawn
within 90 days after the fifth birthday, for the first allergy given a device before it and still
current; before the history the change is made that day). A resolved condition stops its medicines
(`asthma in remission`, `eczema resolved`, `food allergy resolved`). Each medicine carries its PBS
item and, where coded, its drugref moiety. A current food allergy is on the allergy list (category
`food`, reaction anaphylaxis for 0.3 of peanut and tree nut entries and 0.1 of egg and milk,
severity `severe` then; `documented` where the child has a device), and goes from it when the
allergy resolves; a child with no entry has `allergy_status` `none_known`, or `not_asked` at
cohort.toml's 0.05 (never one whose food allergy is on record as resolved). While asthma is current
a child has flares at 0.5 a year among the acute illnesses (presentation `asthma_flare`:
prednisolone 1 mg/kg for 3 days for half, a review in about a week for half).

**ADHD, anxiety and depression (pull request 2b, its second half).** ADHD is diagnosed from 4 years.
Its onset is fitted so that the share on a medicine at 0 to 6, 7 to 12 and 13 to 18 is that of PBS
stimulant dispensing in 2021 (Wood et al., *Med J Aust* 2023: boys 7.3, 72.6 and 57.2 per 1000,
girls 2.15, 25.9 and 26.5), with the 0.75 starting a medicine and the stopping below held (the
maintainer's choice of 2026-12-05, issue 63). So about 14% of boys and 6% of girls are diagnosed by
13, held to 17, most boys at 5 to 9 and none after 12 (the fit meets boys' 13 to 18 by earlier
diagnoses, though Bruno et al. report adolescent starters), girls later; Young Minds Matter found
ADHD in 9.8% of boys and 2.7% of girls aged 12 to 17 (2013-14). Anxiety and depression are diagnosed
from 15 only (the maintainer's choice): the research's 15 to 17 figures (anxiety boys 6%, girls 8%;
depression boys 5%, girls 8%), from Young Minds Matter's 12 to 17 (anxiety 6.3% and 7.7%, major
depressive disorder 4.3% and 5.8%; for girls' depression the parent report rises with age), times
the 41.6% of adolescents with a disorder who saw a GP for it, so about 2.5% of boys and 3.3% of
girls have anxiety on record, and 2.1% and 3.3% depression. The two are drawn apart, and none remits
before 18 (a judgement). Their concept keys and ICD-11 entities are the adults' (`depression`,
`anxiety`); ADHD's (6A05, 821852937) was read from Wikidata.

At diagnosis 0.75 of children with ADHD start a medicine: methylphenidate, lisdexamfetamine,
dexamfetamine or atomoxetine in the shares of 2021's dispensing, by age at starting (7 to 12 from 6,
13 to 18); before 6 dexamfetamine alone, the only one the PBS subsidises (the others from a
diagnosis at 6) and the TGA registers (methylphenidate from 6) at that age. A paediatrician starts
it (below). The GP continues the scripts for 0.5 of children (0.8 in Queensland), from the
paediatrician's hand-over, and reviews the ADHD every 6 months while doing so. Medicines stop at
Bruno et al.'s persistence (64%, 69% and 19% still taking them 5 years after starting at 0 to 5, 6
to 12 and 13 to 17), and after 5 years at the same rate (41% and 48% still taking them at 10
years, none stopping later: a judgement), on the next working day on or after the day drawn, the
day the GP files the paediatrician's letter stopping it (`reason_stopped` `stopped on the
paediatrician's advice`). GP reviews end then too. In 6,000 children
(seed 3), per 1000 on a medicine at 0 to 6, 7 to 12 and 13 to 17: boys 7.1, 73.6 and 56.2, girls
3.3, 23.0 and 23.3 (4 to 22 girls in each band). Of teenagers with anxiety or depression, 0.4 start
fluoxetine, sertraline or escitalopram at diagnosis (0.5, 0.3, 0.2; Wood et al.), one for both
conditions, with the adults' concept `ssri_snri`. The GP prepares a mental health treatment plan and
refers to a psychologist, and reviews each condition 2.5 times a year. The SSRIs' forms, strengths
and directions are judgements; the ADHD medicines' doses follow the paediatrician (below).

**The paediatrician writes back about ADHD (pull request 4b)** (`cohort/adhd_course.py`,
`cohort/adhd_letters.py`, `[paediatrician]` of `data/child_letters.toml`, the `steps` of the ADHD
medicines in `data/child_conditions.toml`; the design is
`docs/superpowers/specs/2026-12-07-adhd-paediatrician-letters-design.md`). It follows the
maintainer's principle of 2026-12-07: a specialist's letter changes the treatment, and the GP's note
records it ("Change the current medication according to the specialist report and include a GP note
stating that the medication was changed according to the specialist report"); a medicine named
without a dose is started at the lowest recommended starting dose ("which is what I usually do").
One paediatrician (Synthetic Paediatrics of the child's state) sees a child with ADHD from the
assessment that diagnoses it. A medicine starts at the first step of its ladder, the product
information's lowest start (methylphenidate 18 to 54 mg; lisdexamfetamine 20 to 70 mg, its "patients
may begin treatment with 20 mg"; dexamfetamine 2.5 to 20 mg a day in half tablets, a cap below the
PI's 40 mg that is a judgement, each dose's mg stated after its tablets, "dexamfetamine 5 mg half a
tablet (2.5 mg) in the morning", the 5 mg being the tablet: #88, the maintainer's wording of
2026-12-09; atomoxetine by weight, 0.5 then 1.2 mg/kg to the nearest capsule, at most 1.4 mg/kg or
100 mg, 40 then 80 mg over 70 kg). A stimulant is raised no higher than `max_mg_per_kg` at the
visit's weight (methylphenidate 2, lisdexamfetamine 1, dexamfetamine 0.75 mg/kg a day: NSW Health's
criteria for continuation prescribers, November 2026, "In general, doses of more than ... are not
required for children and young people", read as a ceiling), the top step, the adult dose, above it
(the maintainer, 2026-12-08: "A per weight calculated paediatric dose usually has the full adult
dose as the ceiling"); a first step over it is kept, and no dose is lowered. Titration visits every
14 to 28 days (`titration_days`) raise a stimulant one step until the child's settled step or its
ceiling (drawn from `[paediatrician.settled]`: PBS dispensing by strength in 2025-26, all ages, for
methylphenidate and lisdexamfetamine; a judgement for dexamfetamine), and take atomoxetine to its
target dose by weight at the first; the next visit confirms the dose and, where the GP writes the
scripts, hands them over. Reviews follow every 6 months while the paediatrician writes the scripts
and every 12 once the GP does; a review raises a stimulant one step at `growth_step` (0.3 a year) up
to its ceiling, and re-doses atomoxetine by weight. An untreated child is reviewed yearly. The stop
visit ends the medicine; no visit is drawn from 18. Each visit before `--as-of` brings a letter to
the child's GP (`specialist_letter`, specialty Paediatrics, id `-PAED-n`): how the child is doing (a
few variants by kind of visit), weight and height from the growth curve, "Blood pressure and pulse
normal for age" while a medicine is in play (no model of either by age), and the plan (Start,
Increase to, Continue or Stop; who writes the scripts; the next review). The GP files a letter
`filed_days` (3 to 10) after the visit, moved to a working day, and the medicine list changes that
day: the old entry stops (`changed on the paediatrician's advice`, or
`stopped on the paediatrician's advice`), the new one starts, and a note (`-CON-n`, "Correspondence:
paediatrician", no encounter) says so. The assessment's start is filed by the GP's diagnosis note,
whose plan names the letter; for 0.05 of starts (`undosed`) the letter names no dose and the note
says the lowest recommended starting dose was started. The assessment and stop visits are placed
before the record's own diagnosis and stop days, so the calibration by age holds; a stop is filed on
the next working day on or after the drawn stop day (a day or two later for about one stop in six,
which a calibration in years does not see). A change before the history is silent; a letter is in
the record where it was filed in the history (a letter not yet filed at `--as-of` is there, its
change not yet made). The GP's ADHD reviews start after the hand-over. The course draws from a
stream of its own; the GP's reviews are drawn as before and those before the hand-over dropped. In
30,000 patients (seed 3; 325 children with ADHD, 239 given a medicine) the settled doses meet their
shares within sampling where the ceiling allows (0.65 of children on lisdexamfetamine settle on 20
mg, against 0.13 of all-ages dispensing), a child on a stimulant has 2.8 (methylphenidate) to 4.3
(dexamfetamine) titration visits (atomoxetine 2.0, in 3 courses), 0.059 of starts are undosed, and
filing comes 3 to 12 days after the visit. The maintainer judged the examples in
`out/review/adhd_letters_examples.md` on 2026-12-11 ("The example documents appeared realistic"):
the values and wording shown stand.

**The emergency department writes when it sends a child home (pull request 4c)**
(`cohort/ed_visits.py` draws the visits, `cohort/ed_summaries.py` writes the summaries and the GP's
notes, `data/ed.toml`; the design is
`docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md`, the research
`research_notes/Children, November 2026/emergency_department.md`). The GP receives a summary of
every visit that ends in going home, whatever the route (the maintainer, 2026-12-08). A child goes
at the rate of their age and sex (AIHW 2024-25, public departments: 0-4 by sex, split at the first
birthday by PREDICT's age shares; 5-9 and 10-14 a judgement between AIHW's 5-14 and PREDICT's tilt;
15-24 applied at 15-17), for 17 presentations, each its own Poisson process at the child's rate
(under 1 and 1-4 apart) x its weight per 100 presentations x its share sent home (Crilly 2024's
admitted share of its kind); one bounded by age or a condition is at the band's average rate
instead, divided by the share of the band it is open to (among them bronchiolitis under 2, croup and
febrile seizures from 6 months to 6 years, a fever of 29 to 90 days, asthma on record). Poisoning,
foreign bodies, burns, dislocations and mental health are not drawn. There are three routes:
**straight there** (`direct`); **sent by the GP** (`referred`; 0.12 of an illness's visits, 0.06 of
an injury's, 0.5 of a febrile infant's): a GP visit `-E{n:03d}` with a note `-EDR-n` in practice
hours on a working day, the child arriving 1 to 3 hours later; **on the GP's advice** (`advised`):
after a GP's first visit for bronchiolitis, croup, an asthma flare or pneumonia whose safety net
names the department and whose review was not planned or not attended, 0.25 go 1 to 3 days later,
before any review day and after any later note of the illness (a result contact or call), on top of
the rate. A visit straight there or sent is dropped, not moved, on a day with a GP visit or inside
an illness the GP is managing (its first visit to 7 days after, or to its last review, result
contact or call), and a referral on a non-working day is dropped. A stay that runs past midnight
(0.15 of departures) is held to the day it departs as to the day it arrives, on every route, and
takes both days (issue 82, pull request 97: a GP's note of the day it ends would not know of the
summary; about 0.2% of summaries were so). A child the GP sent who is still in the department on the
as-of date (a stay past midnight) has the GP's visit and note, and no summary yet (issue 96). A
child is seen at the state's children's hospital (0.25, Lim 2021, drawn once per child) or else the
local general hospital. The summary (`-ED-n`, kind `discharge_summary`, specialty Emergency
medicine, written at departure by a registrar, to the referring GP or else the usual GP) states the
arrival, departure and triage category, who saw the child before, the carer's account, the
examination with the temperature and weight, the tests in words, the treatment with doses by weight,
the diagnosis, the medicine started or continued and then the usual medicines ("Usual medicines:
none." where none), the allergies as the record has them ("allergy status not recorded" where never
asked), the advice, and the follow-up asked of the GP (NSW PD2014_025's content; each presentation's
wording from its RCH guideline). Its facts hold `emergency` and no `admission`, so the hospital
observations of `visits.py` and the repeat chest X-ray of `reports.py` pass it by; its REF^I12 and
database rows are an adult summary's, and the database format is unchanged. A course the department
starts (prednisolone for asthma from 6, and for half of the under-6s for 1 to 3 days, given in the
department too: the maintainer, 2026-12-09; amoxicillin, cefalexin) joins the medicine list from the
visit day, and the GP files it with a note `-EDF-n` ("Correspondence: emergency department") on the
next working day at 08:00 (the maintainer, 2026-12-08); a child already on that drug is told to
continue it, with no second course and no note. The department has a stream of its own: the adults
of a mixed cohort are unchanged, a child's other draws are unchanged, and in `cohort.sqlite` the
clinicians written after the new ones are renumbered (as in 4a). The visits on the GP's advice draw
on a stream drawn from it (#87, as the ward's do): they take draws for each eligible GP note, whose
number moves with the as-of date, and the summaries' wording, weights and doctors are drawn after
them. A note whose review was attended takes its draws too, and its visit is then dropped, so that a
review after the as-of date does not move the draws of the notes after it (issue 86). That change
moved the same seed's cohort (pull request 93): most children with a summary have other draws in it
(the wording, the weight and the doses by it, the temperature, the doctor, the course), since the
draw that seeds the stream is taken for every child, and a child with an eligible GP note has other
visits and ward stays on advice; a child with no department visit and no eligible note, and every
adult, is unchanged. In 20,000 patients (seed 3; 4,047 children, 11,149 child-years) 1,862
summaries: the visits straight there or sent are 0.93 of the rates' expectation (the rest dropped),
sent by the GP 0.076 of summaries and on advice 0.088 (164 visits, a high draw: 169 before pull
request 99 and 173 before pull request 97, where 40 other seeds of that stream gave 124 to 163, mean
141, about 0.077 of summaries), 0.415 arrive from 18:00 to 05:59, and 0.36 of children have one in
the 3 years. A visit that starts a course a GP's later visit starts again while it runs is dropped
after its draws (issue 101; one of the 1,863 at that seed). The maintainer judged the examples in
`out/review/ed_summaries_examples.md` on 2026-12-11 ("The example documents appeared realistic"):
the values and wording shown stand, but for what is listed in ROADMAP, "Decisions owed".

**The ward writes when it sends an admitted child home (pull request 4d)** (`cohort/ward_stays.py`
draws the stays, `cohort/ward_summaries.py` writes the summaries and the GP's notes,
`data/ward.toml`; the design is `docs/superpowers/specs/2026-12-08-children-admissions-design.md`,
approved by the maintainer on 2026-12-08, the research
`research_notes/Children, November 2026/admissions.md`). Nine of the department's presentations
(bronchiolitis, croup, asthma, pneumonia, gastroenteritis, urinary infection, cellulitis, febrile
seizure, a fever of 29 to 90 days) are admitted at the rate 4c's visits do not end in going home:
the same Poisson process x (1 - `home`) where 4c takes x `home`, so that home and admitted add up to
the presentation's weight. The febrile infant of 28 days or under is ward.toml's own and always
admitted (0 to 21 days a full septic work-up; 22 to 28 days observed without a lumbar puncture for
some). Four routes: straight there; sent by the GP the same day (a GP visit `-W{n:03d}` and note
`-WR-n`); on the GP's advice, from 4c's eligible notes at `after_advice` x (1 - `home`) / `home`, a
note a 4c visit already follows, or whose review was attended, dropped after its draws (issue 86);
and the infant under 12 months whose pneumonia is not settling at the GP's review (`not_settling`
"hospital"), always admitted. What the ward finds and does (the course) is drawn first and the
stay's hours from that course's rows, and the child goes home at that hour, day or night (the
maintainer, 2026-12-09). A stay is dropped, not moved, if a day of it has a practice encounter, a
department visit or another stay, if a clinic visit or a laboratory's collection falls during it
(issue 86), or (routes 1 and 2) lies inside an illness the GP is managing, or if it ends on or after
the as-of date; but a child the GP sent before that date who is still in hospital on it keeps the
GP's visit and note (`-W{n:03d}`, `-WR-n`), with no summary yet: until it comes the record starts no
course from the stay and stops none of the GP's (issue 96; that the GP's own course stays open is
the builder's reading: the practice learns what the ward did from the summary). The summary
(`-WARD-n`, kind `discharge_summary`, specialty Paediatrics, written at discharge by a paediatric
resident for a named consultant, to the referring GP on routes 2 and 4 and else the usual GP)
follows the Commission's 2025 order: presentation details, problems and diagnoses, recommendations
each "For action by" the GP or the hospital team, who saw the child before, the clinical summary
with intravenous doses by weight, allergies, medicines on discharge (new, unchanged, ceased),
information given, investigations. Its facts hold `ward` and no `admission`; `visits.py` and
`reports.py` pass by a summary with `emergency` or `ward`. A course the ward sends home
(prednisolone, amoxicillin, cefalexin) joins the medicine list from the discharge day with a GP's
filing note `-WF-n`; a GP course of the same drug running on the day of admission stops that day
("changed in hospital"), unless it already runs as long, when the summary says to continue it. A
course the ward has given in full sends none home ("New: none.", the advice its `information_done`;
the maintainer, 2026-12-09), and a GP course it replaced is filed as ceased. The ward has a stream
of its own (`"ward"`), routes 3 and 4 each on a stream drawn from it, so that the notes they read
(whose number moves with the as-of date) move nothing else: an adult cohort is byte-identical to
`main`, and a mixed cohort (seed 13) differs from it by its ward documents and what they bring to
the children who have them, and by 4c's summaries of the under-6s sent home with asthma (`young`)
and what follows in those children's draws. In 20,000 patients (seed 3) 363 stays: 240 straight
there, 27 sent by the GP, 96 on advice and none from a review; routes 1 and 2 keep 0.82 of the
rate's expectation (the rest dropped). The admission rate keeps ed.toml's `home` (B, the maintainer,
2026-12-09); the values and wording of `ward.toml` stand as shown in the examples in
`out/review/ward_summaries_examples.md` (the maintainer, 2026-12-11: "The example documents appeared
realistic"). A stay is also dropped if a GP's later visit starts its course again while it runs, or
continues a course the ward stopped (issue 101; none at that seed).

**The diabetes team writes after each visit (pull request 4e)** (`cohort/diabetes_course.py` draws
the course, `cohort/diabetes_reports.py` writes the laboratory reports and
`cohort/diabetes_letters.py` the letters and the GP's filing note; `data/diabetes.toml`; the design
is `docs/superpowers/specs/2026-12-09-diabetes-care-letters-design.md`, approved by the maintainer
on 2026-12-09, the research `diabetes_care_routes.md` and `diabetes_screening.md` in
`research_notes/Children, November 2026/`). A child with type 1 diabetes is under one route, drawn
once on a stream of its own (`"diabetes"`): a hospital clinic 0.79 or a private specialist 0.21, the
research's national 0.75 and 0.20 with the GP's 0.05 shared out (the maintainer, 2026-12-09:
national shares, the GP route later). The hospital is the one the department names (4c): the
children's hospital's diabetes service (a paediatric endocrinologist) or a general hospital's
paediatric clinic (a paediatrician); private rooms are an endocrinologist's or a paediatrician's,
half each (a judgement). The first visit is 14 to 42 days after the discharge from the admission at
diagnosis (5a, below), the next 107 days
apart on average (3.4 a year, ADDN; SD 14 days, a judgement), each with an HbA1c (above). A
community laboratory collects the blood 2 to 7 days before every private visit (a judgement) and
before 0.2 of the hospital's, the rest measured at the point of care with the screen's bloods taken
by the clinic. Its report (`-H00n`: the HbA1c and a panel for each blood test of the screen, `TFT`,
`COELIAC` with tTG-IgA (LOINC 46128-5) and total IgA (2458-8), `LIPIDS`, `ACR` on urine) is
requested by the team's doctor and copied to the GP: MSH-6 names the GP's practice, and OBR-28 and
PV1-9 the GP, wherever the requester's practice is another (both profiles; no new column, format 10
still). Blood collected before the as-of date for a visit on or after it is reported, though the
visit's letter is not yet written. `diabetes.toml` is checked when it is read
(`cohort/diabetes_checks.py`, issue 95): a value of `[abnormal.*]` or `[values.*]` that the screen
cannot be drawn from (a range that does not ascend, a geometric SD of 1 or less, a raised TSH whose
median is under the interval of some age) is refused with its table and key, where a redraw used to
absorb it or a draw failed without naming it. The ISPAD 2022 screen falls due at the first visit on
or after its day: thyroid function and coeliac serology at diagnosis for 0.9 (McGee 2020), stated in
the first letter as the hospital's; thyroid every 2 years, coeliac every 2 to 5 (a judgement within
ISPAD); lipids from 11, every 3 years; the urine albumin/creatinine ratio (ACR) from 11 after 2 to 5
years of diabetes, yearly, and the eyes every 2 years (a statement in the letter, never a report).
Abnormal results come at researched rates (the maintainer, 2026-12-09: they are part of the letter):
positive coeliac serology 1.4% at diagnosis and 7.7 per 1,000 a year after it (Pham-Short 2012), IgA
deficiency 0.5% (its tTG-IgA stays negative); hypothyroidism 0.3% at diagnosis and 0.5% a year
(judgements on ISPAD's 0.3 to 1.1 per 100); an ACR of 3 mg/mmol or more in 3% of early screens and
7% from 4 years (Downie 2011, ISPAD); an LDL over 2.6 mmol/L in 25% (Rodrigues 2026). Hypothyroidism
starts levothyroxine (25 microgram, half a 50 microgram tablet, under 5; 50 microgram from 5; PBS
2174K; a judgement), which the GP files 3 to 10 days later (moved to a working day): the medicine
list gains it that day, with a note `-DMF-n` ("as advised", 4b's way). Positive serology is referred
for gastroscopy (no condition added); a raised ACR or LDL is repeated at the next visit with advice
(no ACE inhibitor or statin). The letter (`-DM-n`, kind `specialist_letter`, "Diabetes clinic
letter", to the usual GP, dated the visit day) states the HbA1c in both units and where it was
measured, the weight and height from the growth record, the blood pressure in words, the screen as
printed, and the plan. Abnormal is judged on the value drawn, so the letter says "raised" or "above
the target", never "over" a limit its printed value may equal; the ACR is judged as printed, so 3.0
is raised. The letter goes by ISPAD's cut-offs and the copied report by the laboratory's interval of
the age and sex, so the two may disagree on an ACR or LDL, as they do in practice (the maintainer,
2026-12-16, issue 90). A letter is in the record by 4b's rule (the thyroxine
letter by its filing day). An adults-only cohort differs from `main` in two places only: a TSH, free
T4, lipid or ACR an adult had collected under 18 carries the child's interval (the maintainer,
2026-12-09), by the age at collection (the rule of 2026-12-06); and the manifest's static "Contains
LOINC codes" list gains 46128-5 and 2458-8, which moves its `content_digest`. No other child's
documents change. In 60,000 children (seed 3, all children) 114 have type 1 diabetes, 19 at a
children's hospital, 72 at a general hospital, 10 with an endocrinologist and 13 with a
paediatrician in rooms; their records hold 962 letters, 327 copied reports (325 when judged: two
blood tests reported before the as-of date for a visit after it were added by the final review) and
1 filing note. The maintainer judged the examples (`out/review/diabetes_care_examples.md`) on
2026-12-09: "examples look realistic".

**The admission at the diagnosis of type 1 diabetes (pull request 5a)**
(`cohort/diabetes_admission.py` draws the stay and `cohort/diabetes_admission_summary.py` writes its
documents; `[admission]` and `[pump]` of `data/diabetes.toml`; the design is
`docs/superpowers/specs/2026-12-15-diabetes-admission-design.md`, approved by four rulings of the
maintainer on 2026-12-16; the research is `diabetes_admission.md` in
`research_notes/Children, November 2026/`). Every child with type 1 diabetes is admitted on the day
of the diagnosis ("In most centres these children need to be admitted", RCH 2025; the share started
on insulin with no admission was not found, so none is: a judgement), to the hospital the department
names (4c). The stay is drawn on a stream of its own (`"diabetes", "admission"`) before every visit
but the nurse's, each draw taken whatever the route and the severity. 0.75 saw a GP first, and 0.53
of those were sent in the same day (Rodrigues 2021, Melbourne); the others were seen a median of 2
days before (1 to 31; 27% over 5) by a GP who did not make the diagnosis. Diabetic ketoacidosis at
diagnosis is drawn by age: 0.64 under 2, 0.35 at 2 to 4, 0.33 at 5 to 9 and 0.36 from 10 (Bell 2025,
New South Wales 2002 to 2019; 16 and 17 as 10 to 15, a judgement), mild, moderate or severe for
0.45, 0.25 and 0.30 of those (two Melbourne series pooled: a judgement). The results on arrival are
drawn inside their class's limits (ISPAD 2022 and RCH: a pH under 7.3, 7.2 and 7.1 or a bicarbonate
under 18, 10 and 5 mmol/L; blood ketones of 3 mmol/L or more), with a glucose of about 29 mmol/L in
ketoacidosis and 26 without, and an HbA1c of about 100 mmol/mol (11.3%); where a value lies inside
its class is a judgement. A severe ketoacidosis, and any under 2, has 1 or 2 days in intensive care
first (RCH's rule, which gives about a third of ketoacidosis against the 19% of New South Wales; the
maintainer, 2026-12-16: it "matches reality where available", and a remote hospital that manages the
child in its emergency department until stabilised "is the exception", which is not drawn). The
child is in hospital a median of 5 days with ketoacidosis (quartiles 2 and 7) and 4 without (2 and
6) (Bell 2025). `diabetes_checks.py` refuses severities that do not sum to one and classes whose
limits overlap.

The record gains three documents, each where its own day is in the history and before the as-of
date. The GP's note of the visit before (`-DMR-1`, encounter `-DA001`): a same-day referral's states
the weight, the fingerprick glucose where one was recorded (0.83 of them; "HI" over 33.3 mmol/L, a
meter's limit) and that the child was sent to the emergency department; an earlier visit's names
another cause, and states no weight and no test. The ward's discharge summary (`-DMA-1`, kind
`discharge_summary`, facts `ward`, laid out as 4d's, to the GP who sent the child that day or else
the usual GP): the results on arrival, the course by severity, the days in intensive care, the
regimen, and the medicines on discharge read from the record. The GP's note filing it on the next
working day (`-DMAF-1`). The condition is dated the day of arrival, and its medicines start that
day: insulin glargine with insulin aspart for every child diagnosed from 2 (a pump under 2, ruled
2026-12-15), each with a glucagon kit (1 mg, PBS 1449G, half of it under 25 kg: RCH; on the medicine
list by the ruling of 2026-12-16). The GP's "diagnosis" note is the first visit after the discharge,
2 to 7 days after it ("within a week of discharge": the ruling on issue 67), and continues each
medicine "(started in hospital)". A child still in hospital on the as-of date has the GP's note
alone: no condition, no medicine and no summary yet (as issue 96 rules for any stay). The days from
the arrival to the discharge, and the day of the GP's visit before, are kept free
(`PatientRecord.kept_free`, not written out): no other GP visit, department visit or ward stay is
drawn on them, and the stay itself begins on the first day from which it is clear of the nurse's
visits and of every dose given elsewhere (at school, say). A fracture clinic's or a paediatrician's
visit, or a blood collection, due on one of them moves to the next suitable day, and the one or two
working days to an X-ray's report are counted without them (issue 108). Two of the paediatrician's
visits move to an earlier day instead: the assessment, whose letter the GP files on the day of the
ADHD diagnosis, and the visit that stops a medicine, unless no day is left after the visit before
it. The visit after the assessment is never before the diagnosis. A urine culture is unchanged: its
specimen is taken at the GP's visit, and its report may be dated during the stay.

The diabetes team's first visit is 14 to 42 days after the discharge. Each HbA1c in the 183 days
after the diagnosis lies between the value at diagnosis and the child's own, on a straight line from
the one to the other (ruling 3). A child drawn for a pump (0.4 of those diagnosed from 2 to 5 and
0.5 from 5: the shares that were a pump from the day of diagnosis until 2026-12-16) changes to it at
the first clinic visit 183 to 365 days after the diagnosis, the days drawn evenly (ruling 1; RCH's
wait for a pump is "approximately 6-12 months"). That visit's letter says so in place of "no change
to the prescriptions", and the GP files it 3 to 10 days later with a note (`-DMF-n`) of the pens
stopped and the pump's insulin started; the glucagon stays. A visit that also starts thyroxine is
filed once, on the pump's day.

Same seed: an adults-only cohort is byte-identical, and so is a child without type 1 diabetes. A
child with it changes: the diagnosis day may move past a nurse's visit, the first GP visit is days
later, glucagon is on the list, a pump comes later or not at all, the first HbA1c values are higher,
and the clinic's visits count from the discharge. No column is new (format 10 still). In 60,000
children (seed 3, all children) 114 have type 1 diabetes and the admission of 42 is in the history.
Of the 114, 85 saw a GP first and 42 of those were sent in the same day (35 with a fingerprick
glucose); 53 were in ketoacidosis (24 mild, 12 moderate, 17 severe), more than the 41 the shares
give, by chance (over 6,000 draws at each age the shares are met, and the days in hospital have
their quartiles); 19 were in intensive care; the letters of 19 change them to a pump. Not one
document, encounter or collection of another source falls inside a stay there. The maintainer judged
the examples (`out/review/diabetes_admission_examples.md`) on 2026-12-16: they "appear realistic".

**Type 1 diabetes, severe asthma and influenza for children at risk (pull request 2b, its last
part).** A child may have type 1 diabetes at the prevalence of the National Diabetes Register in
2021 (AIHW: 27 per 100,000 at 0 to 4, 416 per 100,000 at 15 to 19; by the cohort's bands 0.03%,
0.12%, 0.28% and 0.40%, a judgement between the published bands), boys 1.05 times girls. The onset
curve is derived to meet it, from 6 months (a judgement of shape), and gives about 13, 21 and 43 new
diagnoses per 100,000 a year at 0 to 4, 5 to 9 and 10 to 14, beside the Register's 12, 20 and 38 in
2000-11 (and 9 at 15 to 17, which no source checks); it does not remit. This is the true prevalence,
so about one child in a cohort of 3,000 patients has it, and no knob raises it (the maintainer's
choice of 2026-12-05). Its entity (5A10, 1651053999) was read from Wikidata. The regimen at
diagnosis is by age: an insulin pump with insulin aspart for every child diagnosed before 2, as
glargine "has not been studied in children below 2 years" in its Australian product information (the
maintainer, 2026-12-15, issue 68), and pens of insulin glargine and insulin aspart for every other
child, of whom some change to a pump 6 to 12 months later (the maintainer, 2026-12-16, in place of
the pump from diagnosis chosen on 2026-12-05: 0.4 of those diagnosed from 2 to 5, the Australasian
Diabetes Data Network's 39.2% under 6; 0.5 from 5, a judgement below nine registries' 60.2%; pull
request 5a, above). The entries have the adults' class `insulin`, a PBS item (glargine 11815W,
aspart 12254Y; a pump's aspart 8435Y, cartridges, as no vial item was read) and directions that
leave the dose to the diabetes team: no strength and no dose is written, as for an adult's insulin.
The diagnosis is made at a hospital admission (pull request 5a, above) and the GP's first note after
it records it; the GP then reviews the diabetes 0.5 times a year (a judgement), each note continuing
the insulin and the glucagon. The diabetes team's visits, letters and reports are pull request 4e's
(above).

A fifth of children with asthma have it **severe** for as long as it lasts (`severe = 0.2`, the
research's judgement: asthma on an inhaled steroid with a long-acting beta agonist, a
medium-dose inhaled steroid or maintenance and reliever treatment), drawn with the course. They
take the regimen of severe asthma for their age (the maintainer's choice of 2026-12-05): at 1
to 5 salbutamol, fluticasone 50 micrograms and montelukast 4 mg (the steroid alone before 2, and
montelukast added at a review within 90 days after the second birthday); at 6 to 11 salbutamol and
fluticasone propionate with salmeterol 50/25 micrograms, 2 puffs twice daily via spacer (PBS
8517G); from 12 budesonide with formoterol as maintenance and reliever, which only they take
(the Handbook's level 3 under 12, its level 2 from 12). A preventer a severe child starts, the
combination inhaler included, is reviewed in 4 to 6 weeks like any other. Montelukast 4 mg
keeps its PBS item (8627C) though the item's restriction is to montelukast as the single
preventer: whether an add-on script carries it is the maintainer's to decide.

A child with severe asthma (while it lasts) or type 1 diabetes (from its diagnosis) is medically
at risk for influenza, and the NIP funds the vaccine every year from 6 months (Australian
Immunisation Handbook, September 2026). One at risk on the day their season opens is offered a
dose that season at any age: 0.4 take it with severe asthma and 0.6 with type 1 diabetes
(`influenza_uptake` in `child_conditions.toml`; judgements, no figure was found), or the routine
27.6% under 5 if higher; two doses in a first season under 9 years, which stays the rule for a
risk condition in 2026. A condition diagnosed after the season opened waits for the next, and a
dose is not brought forward to a schedule visit before the child was at risk. The seasons are
drawn from 2019 and with the routine doses' brands (those of the program for ages 5 to 17 were
not researched: a judgement). The nurse's visit and note follow as for any dose.

The facts sidecar states the condition, the visit (`diagnosis`, `review` or `resolved`), the
weight and height, each medicine started, stopped or continued as the plan words it, the
action plan and a preventer's review date. In 300 patients (seed 1) 42 of the 71 children
have a condition on record and 85 notes for them (14 diagnoses, 62 reviews, 9 resolutions);
current are eczema 15, allergic rhinitis 9, asthma 6, ADHD 3 and food allergy 3, with 29
resolved (eczema 16, egg 7, asthma 2, milk 2, peanut 1, tree nuts 1). In 5,000 (seed 1), 517
of 992 children have one, with 1,011 notes; current are eczema 175 (17.6%), allergic rhinitis
145 (14.6%), asthma 70 (7.1%), ADHD 49 (4.9%), egg 24, peanut 20, tree nuts 19, milk 8,
anxiety 5, depression 5 and type 1 diabetes 2 (both on glargine and aspart). 24 take an ADHD
medicine and 5 an antidepressant; 6 take fluticasone with salmeterol and 8 budesonide with
formoterol as maintenance and reliever; 68 children have a food allergy on their allergy list
(884 none known, 40 not asked). 16 children have 42 influenza doses given past the routine
ages (more than four weeks after the fifth birthday, the reach of a schedule visit), of 887
influenza doses in all.

## Checked against ReportTriage

A 300-patient cohort (seed 1, before calibration) read by ReportTriage's own survey
(`uv run python -m report_triage.survey OUT --timezone Australia/Brisbane`, run from the
ReportTriage repository):

- **Messages:** all 1,751 messages read, none rejected, giving 2,656 reports.
- **Patients:** 300, each told apart.
- **Coding:** every result carries a LOINC code, every unit is understood, and 85% of results
  are for an analyte ReportTriage has a rule for. eGFR is the one code without a rule.
- **Promotions:** 2.7% of reports are IMMEDIATE on the value alone and 1.4% once each
  patient's earlier results from the feed are considered (SOON: 4.4% and 3.5%). ReportTriage's
  survey of a real laboratory feed found about 3% promoted.
- **The record:** ReportTriage reads each patient's conditions and medicines from
  `cohort.sqlite` (`--cohort`) or `context.jsonl` (`--record`), as they stood on the day of
  each report. On a 60-patient cohort (seed 1) 95 results had conditions or medicines to
  weigh, and they moved 22 findings: 10 up, 12 down.
- **The messages against the `result` table:** ReportTriage's HL7 reader got out of every
  message of that cohort what the table says it means: code, value, unit, comparator, flag
  and reference range. One difference is by design: eGFR's lower bound of 60 is sent as
  `>59`, as a laboratory prints it, and a reader keeps 59.
- **After calibration (seed 1, 300 patients):** 1,627 messages read, none rejected, and every
  result LOINC-coded. 2.0% of reports are IMMEDIATE on the value alone and 1.0% with history
  (SOON: 4.9% and 3.0%).

**On 2026-11-29, against database format 6** (300 patients, all adults, seed 1, as of
2026-11-01), by the first session that could read both repositories. ReportTriage is its
pull request 89, which was needed: its `main` refused every cohort since format 4.

- **Messages:** all 1,313 read, none rejected, giving 4,269 reports for 300 patients, in
  the compatible profile (the default then) and the strict one. The earlier figures are of
  a cohort with six conditions; this one has sixteen and fewer collections for each patient.
- **The messages against the `result` table:** the same on every message, in both profiles,
  with identity noise, and on 2,000 patients (seed 7). In the strict profile the display
  segment is read as the report's text and the report comment as a comment.
- **Sections:** chemistry and haematology are read as results; imaging (`RAD`, `CT`, `RUS`,
  `CUS`) as imaging reports with their text; histology (`SP`) and urine cultures (`MB`) as
  pathology reports with their text and no results.
- **Coding:** every result has a LOINC code and a unit it understands. 52.5% are for an
  analyte it has a rule for (it was 85%): it has none for urea, the liver panel, lipids,
  uACR or the six added tests.
- **Bands:** 0.1% of reports IMMEDIATE and 2.0% SOON on the value alone; 0.1% and 1.4% with
  each patient's earlier results from the feed. Lower than before because eGFR and HbA1c
  now have rules that read the earlier results, and the patients are less sick.
- **The record:** with each patient's conditions and medicines from `cohort.sqlite`, 26 of
  794 findings moved: 25 down a band (eGFR 15, HbA1c 6, creatinine 4, with the condition on
  record) and one sodium up. Run through its pipeline in memory, not its worker, which
  needs a PostgreSQL 18 store the session did not have.
- **Concept keys:** see Conditions under How patients are drawn. Every drugref moiety in
  ReportTriage's seed terminology (15) is what this project derives from the same UNII.
- **With `--identity-noise 1`:** all messages read. 48 of 4,269 reports are of a patient
  it cannot identify by name and date of birth, and it sees 352 patients where there are
  300: a registration that differs is another person to a reader with no linking. Two
  things it does on purpose showed. A date of birth known to the year only is no date of
  birth to it, so that patient is held to a child's limits: 6 creatinine results above 100
  umol/L were IMMEDIATE for that alone (11 reports IMMEDIATE against 5; its issue 88). And
  a person with one name is not identified by name and date of birth, so their record is
  not read. Its `registration` table, which says which registrations are one person, is
  not read by ReportTriage yet.

**On 2026-12-01, against this version** (database format 7, with children; 300 patients,
seed 1, as of 2026-11-01). ReportTriage's `main` of the day (commit 31c99f5, its pull
request 99) refused format 7, as it must until its `DATABASE_FORMATS` lists it. It was run
with that one change: 7 added to `DATABASE_FORMATS` in `adapters/cohort_database.py`, with
the comment beside it and its own test, made in a clone of it. That change has since
merged as ReportTriage's pull request 108, so its `main` now reads format 7. Nothing else
its reader reads changed: it reads `message`,
`patient_identifier`, `condition`, `medication`, `medication_concept` and a patient's
name, sex, date of birth and Indigenous status, and none of the `relation`, `role`,
observation kinds or tables that format 7 added. Two commands were run from the clone on a
cohort in the compatible profile (the default then), one in the strict profile and one with
`--identity-noise 1`, and each exited 0 every time:

```bash
REPORT_TRIAGE_COHORT_SQLITE=COHORT/cohort.sqlite uv run pytest tests/test_cohort_database.py
```

```bash
uv run python -m report_triage.survey COHORT --timezone Australia/Brisbane
```

The first passed its 6 tests, the check against the `result` table among them.

- **Messages:** all 998 read, none rejected, giving 3,197 reports, in each run. Fewer than
  on 2026-11-29 (1,313 and 4,269) because the 300 patients are now 229 adults and 71
  children, and no message is about a child: the survey sees 229 patients, each told
  apart.
- **The messages against the `result` table:** the same on every message, in each run.
- **Coding:** every result has a LOINC code; 52.6% are for an analyte it has a rule for
  (52.5% before). In the strict profile the survey counts each report comment among the
  observations, 3,082 more, so its share reads 42.5%.
- **Bands:** 0.2% of reports IMMEDIATE and 2.0% SOON on the value alone; 0.1% and 1.4%
  with each patient's earlier results from the feed, in both profiles (0.1%, 2.0%, 0.1%
  and 1.4% before).
- **With `--identity-noise 1`:** all messages read. 38 of 3,197 reports are of a patient
  it cannot identify by name and date of birth (48 of 4,269 before), and it sees 273
  patients where there are 229 adults. The bands on the value alone are those without
  noise: the excess of 2026-11-29 (11 reports IMMEDIATE against 5), from a date of birth
  known to the year only, is gone, presumably because ReportTriage now weighs such a date
  against every day of its year (its pull request 99); the cause was not checked.
- **The children:** none of their record reaches a message, so no rule weighed them.
  ReportTriage reads each child's `patient` row into its record, with no condition or
  medicine. Its rules for a child's creatinine, haemoglobin and HbA1c (a child is under 16
  to it) wait for pull request 3, which sends a child's results.
- **Not repeated:** the run of the record through its pipeline in memory of 2026-11-29.

**On 2026-12-02, with the new name lists and stage 5 kidney disease on record** (database
format 7 still; 300 patients, seed 1), against ReportTriage's `main` (commit dd41f54), the
same two commands were run on a cohort in the strict profile (now the default), one in the
compatible profile and one with `--identity-noise 1`, and each exited 0 every time. The
first passed its 7 tests. All 999 messages were read, none rejected, giving 3,192 reports;
the survey sees 229 patients, and 277 with noise. Nothing else was compared with the run
of 2026-12-01.

**On 2026-12-03, with children's acute illnesses** (database format 8; 300 patients, seed
1), from a branch of ReportTriage's `main` (commit 7c85046) that adds 8 to its
`DATABASE_FORMATS` (its pull request 119, a merge-order dependency of this one):
`tests/test_cohort_database.py` passed its 7 tests on a cohort in the strict profile, one in
the compatible profile and one with `--identity-noise 1`, and the survey read all 999
messages of each, none rejected. A child's acute visits reach no message (no test is ordered
yet), so the feed holds as many messages as on 2026-12-02. ReportTriage's worker was not run:
owed.

**On 2026-12-03, with children's conditions** (database format 9; 300 patients, seed 1), from
ReportTriage's pull request 120, which adds 9 to its `DATABASE_FORMATS` and reads a condition's
`resolved` (a resolved condition is current only before that day; a merge-order dependency of this
one): `tests/test_cohort_database.py` passed its 8 tests on a cohort in each of the strict profile,
the compatible profile and `--identity-noise 1`, and the survey read all 999 messages of each, none
rejected: a child's conditions reach no message. Its worker, run against a scratch store on 3,000
patients (seed 3) in format 8 and in format 9, stored and triaged 34,445 reports, IMMEDIATE 129 and
SOON 372 in both, as in format 7 on that seed, and a second run stored nothing (its pull request
121). It found that patients of 15 have results: adults aged 18 to 20 on `--as-of`, whose history
began before 18, are monitored as adults and sent an eGFR, which Australian laboratories do not
report for children (issue 57; since fixed: no eGFR is sent before 18). After the fixes of pull
request 56's final review, ReportTriage's `main` (commit 54a4d2d, with pull requests 120 and 121)
passed its 9 tests and read all 999 messages, none rejected, in each of the three cohorts.

**On 2026-12-06, with a child's tests** (database format 9 still; 300 patients, seed 1), against
ReportTriage's `main` (commit 12ad080, its pull request 127): `tests/test_cohort_database.py`
passed its 9 tests on a cohort in each of the strict profile, the compatible profile and
`--identity-noise 1`, and the survey read all 1,013 messages of each, none rejected, giving 3,207
reports for 242 patients (290 with noise): the 999 messages and 229 adults of 2026-12-03, and 14
messages about 13 children (7 urine cultures, 6 X-rays, and one full blood count with CRP). Beside
a cohort drawn from `main` the same day, the survey differs by those 14 messages and by 210
results of 14 adults collected before the age of 19, which now carry the interval of that age (5
flags changed, no value): from those come one more ROUTINE finding each for haemoglobin and
lymphocytes. The one child's blood count (at 21 months) raised one finding, SOON, for a white cell
count of 25.1 against the 6.0 to 17.0 of the age; the haemoglobin of 122 g/L raised none.

Read alone, the 142 messages about children of a 3,000-patient cohort (seed 1) were all read, none
rejected: 154 reports for 124 children. Of 12 blood counts no haemoglobin, neutrophil or
lymphocyte count raised a finding; the white cell count raised 4 (2 SOON) and platelets 2 (1
SOON). The three HbA1c reports of the one child with type 1 diabetes were each IMMEDIATE on the
value alone, and one IMMEDIATE and two SOON once the earlier ones are read: the survey reads no
record, so it does not know the diabetes is on it. So ReportTriage's rules for a child's
haemoglobin and HbA1c are now reached; its rule for a child's creatinine is not, as no child's
creatinine is measured. Not run: its worker, and the record through its pipeline (owed).

**On 2026-12-06, in database format 10** (who requested a collection, and a child's results told
by telephone; 300 patients, seed 1), against ReportTriage's branch `cohort-format-10` (its pull
request 129, which adds 10 to the formats it knows, merged the same day):
`tests/test_cohort_database.py` passed its 9 tests on a cohort in each of the strict profile, the
compatible profile and `--identity-noise 1`, and the survey read all 1,013 messages of each, none
rejected, with the counts of the format 9 run above (3,207 reports for 242 patients, 290 with
noise). At this size each practice has one GP, so no message names another GP than the child's
own: that path is held by the generator's own tests (`tests/test_child_requester.py`, on 1,500
patients) and was not read by ReportTriage. Not run: its worker (owed, as above).

**On 2026-12-09, with the diabetes clinic (4e)** (format 10 still), against ReportTriage's `main`
(commit 27b730d). A 300-patient cohort holds no child with type 1 diabetes, so the cohort was
6,000 patients at `--child-share 0.9`, seed 5 (`out/check-4e`): 11 children with type 1 diabetes,
8 on the hospital route (3 at the children's hospital, 5 at a general hospital) and 3 with a
private endocrinologist, with 84 clinic letters and 40 copied reports (51 OBR segments with
OBR-28: 40 HbA1c, 4 thyroid, 2 coeliac, 2 lipid and 3 ACR panels). `tests/test_cohort_database.py`
passed its 9 tests on a cohort in each of the strict profile, the compatible profile and
`--identity-noise 1`, and the survey read all 3,997 messages of each, none rejected, giving 9,808
reports for 1,629 patients (1,672 with noise). The two codes it withholds as seen for too few
patients are tTG-IgA and total IgA (2 children each); it has no rule for them, nor for TSH and
free T4. Not run: its worker, and the letters (`letters.hl7`, which a laboratory reader rejects
by design; the letters are in `cohort.sqlite`): owed. After the final review's fixes (PV1-9 names
the GP a report is copied to; a report of blood collected before the as-of date for a visit on or
after it), re-run the same day against ReportTriage's `main` (commit eba8963): the same 9 tests
passed and the survey read all 3,997 messages of each cohort, none rejected; PV1-9 equals OBR-28
on all 40 copied reports. The 300-patient cohort of seed 1 passed too (1,013 messages, all read).

**On 2026-12-12, on `main` after pull request 102** (format 10 still), against ReportTriage's
`main` (commit 72c022b): `tests/test_cohort_database.py` passed its 9 tests on 300 patients
(seed 1) in each of the strict profile, the compatible profile and `--identity-noise 1`, on
3,000 patients (seed 3) and on the child-heavy cohort of 4e; the survey read every message,
none rejected (1,013, 11,430 and 3,997). Its worker stored and triaged 34,588 reports on the
3,000 (IMMEDIATE 160, SOON 525) and 9,808 on the child-heavy cohort (IMMEDIATE 19, SOON 128,
with its example site file), and a second run stored nothing. ReportTriage reads no letters
(`letters.hl7`), so there is no check of them to run.

**On 2026-12-23, with the skin sores of a remote community** (format 10 still), against
ReportTriage's `main`: `tests/test_cohort_database.py` passed its 9 tests on 1,200 patients of
Aurukun and 300 of an ordinary cohort (both seed 1), and on 300 of Halls Creek (seed 2); the survey
read every message, none rejected (4,588, 1,019 and 1,181).

**On 2026-12-25, with albuminuria in a remote community** (issue 134, step K2; format 10 still),
against ReportTriage at its commit 09d93f1: its 9 database tests passed on 600 patients of Aurukun
(seed 1), and the survey read all 2,580 messages, none rejected. An ordinary cohort is unchanged.
Again on 2026-12-26, with fewer ratios in diabetes and more kidney disease known at the start, at
the same commit: the 9 tests passed, and the survey read all 2,507 messages, none rejected.

**On 2026-12-25, format 11** (an adult's smoking status), against ReportTriage's pull request 166, which
adds 11 to `DATABASE_FORMATS`: an older ReportTriage (5300d93) refuses the file. The 9
database tests passed on 3,000 patients (seed 3), on 1,000 with identity noise, on 1,000 in the
compatible profile and on 300 of Maningrida, and the survey rejected no message. The worker stored and
triaged 34,621 reports of the 3,000 patients, and nothing on a second run. On 2026-12-26, with that
merged (its `main`, f7d0e74) and albuminuria's step K2 in the cohort: the 9 tests passed on 600 patients of
Aurukun and on 300 each of an ordinary cohort, of one in the compatible profile with identity noise, and of
Maningrida (seed 1), and the survey read every message, none rejected (2,507, 1,036, 1,036 and 1,235).

**On 2026-12-31, with atrial fibrillation found by the GP** (issue 20, step F1; format 11 still),
against ReportTriage's `main` (commit c212ae2): its 9 database tests passed and its survey read
every message, none rejected, on 300 patients (seed 1) in the strict profile, in the compatible
profile and with `--identity-noise 1` (1,038 messages each, one patient of the course), and on 3,000
patients (seed 4; 11,654 messages, seven patients of the course). It has no concept and no rule for
PT, APTT and fibrinogen. Its worker was not run.

**On 2027-01-02, with atrial fibrillation found by a hospital** (issue 20, step F2; format 11
still), against ReportTriage's `main` (commit d193b05): its 9 database tests passed and its survey
read every message, none rejected, on 300 patients (seed 1) in the strict profile, in the compatible
profile and with `--identity-noise 1` (1,038 messages each), and on 3,000 patients (seed 4; 11,695
messages, six patients found by a hospital). It does not read the facts of a document, so nothing in
it uses `new_condition` or an adult's `emergency` yet. Its worker was not run.

## What it does not do yet

- **Of an adult's risk factors only smoking is drawn.** Height, weight, BMI and alcohol wait for ABS tables (the design,
  `docs/superpowers/specs/2026-12-25-adult-risk-factors-design.md`). Nobody starts or stops smoking during the history; a
  smoker has at most one course of a medicine to stop in it, and an ex-smoker none; nicotine replacement bought without
  a prescription, which is most of it, is not on record; who gets which medicine does not depend on age or illness;
  there are no pack-years, cigarettes a day or vaping. Only the yearly review states smoking: not the notes of a new
  diagnosis, a specialist's letter or a discharge summary. An Aboriginal or Torres Strait Islander adult of an
  ordinary cohort has the national shares, although smoking is commoner.

- **No priority bands.** They are clinical judgements: the expected band for a report is
  written by a clinician, as in ReportTriage's own cohort.
- **The named cause of advanced kidney disease is a line of the problem list and nothing
  more yet, but for the medicines of lupus nephritis** (issue 120). A patient who already
  took an SGLT2 inhibitor keeps it whatever the cause (ruled 2026-12-22: "some will
  (rare)"). Its urine shows no red cells or casts, and it has no C3, ANCA or
  other test of its work-up. The cause follows age and sex, but few young patients
  have advanced kidney disease to carry one: the cohort's dialysis patients are still older
  than the registry's (a median of 69 against about 65, with too few under 65: issue 129)
  and nobody has a kidney transplant (issue 127). Reflux nephropathy keeps one share at
  every age. Nobody with an eGFR of 30 or more has a cause, but for the IgA nephropathy found
  during the history.
- **ANCA-associated vasculitis found during the history is milder and simpler than the disease**
  (issue 120, step D2; issue 159): nobody stays on dialysis, dies of it or relapses, and no kidney
  failure goes on record though a quarter begin with an eGFR under 15; the creatinine steps up in a
  day; the uACR stays the patient's own; everyone has rituximab, and the treatment moves no result.
  Only an ACE inhibitor or ARB, a diuretic and metformin are withheld at the admission, and only
  an NSAID and an SGLT2 inhibitor stopped: an anticoagulant stays. The cohort has about 0.7 of the
  cases the rate gives, the old fewest. With identity noise the hospital has no registration of the
  patient. A visit to the practice or a routine collection can fall in the stay, as in every adult
  admission.
- **IgA nephropathy and ANCA-associated vasculitis are the only glomerular diseases found during the
  history** (issue 120, steps D1 and D2). Of IgA nephropathy the cohort has about 0.85 of the cases
  the rate gives, few with an eGFR under 60 at the start (5%), and none in a remote community. Its
  high blood pressure is in the readings, without a note before the first visit or a line on the
  problem list. Prednisolone moves no result, and no glucose is tested. The letters ask for a uACR
  every 3 months, and the practice does one a year, as in all kidney disease (issue 146).
- **A remote practice (`--remote`) has its place, its people, their commonest long-term diseases,
  and its children's skin sores and post-streptococcal glomerulonephritis, and nothing else of a
  remote clinic yet** (issue 120). Its adults have no skin sores on record. Of the household of a
  case of glomerulonephritis only the brothers and sisters who are patients are seen, and nothing is
  found in them; there are no outbreaks, no cases found by a urine test alone and no second
  episodes. An adult who had it as a child has a raised urine albumin more often, and kidney disease
  by it, but no fall in kidney function, no serology and no biopsy. There is no rheumatic heart
  disease or scabies. Every condition but diabetes, high blood pressure, kidney disease and back
  pain occurs at national rates. New kidney disease by the eGFR is found at the national rate,
  kidneys fail no faster than elsewhere, and those who already have kidney disease have less albumin
  in the urine than remote clinics measure (the rest of issue 134). Every usual eGFR under 60 when
  the history begins is on record, as in a city, where general practice has a term for 16% at stage
  3a to 65% at stage 5 (Kitsos 2019); and no remote clinic's figure was found for how often a raised
  ratio alone is recorded, which the cohort has for 41% on the first day and 73% on the last (38%
  and 71% of the residents, `--chronic-share 0`). Both stay for a remote practice (ruled
  2026-12-26); the first, for every practice, is issue 152. The record is a city general practice's:
  a GP writes every note, medicines are PBS prescriptions, a discharge summary comes from the
  state's one synthetic hospital (the hospital each community sends its patients to is in the design
  and is not used), nobody is flown out, and names are the national lists. One patient in five has
  no status recorded, as everywhere. The ages are one set for all 31 communities.
- **Children (issue 20) have a household, growth, immunisations, acute illnesses and
  long-term conditions** (see Children). Still to come, one pull request each (the design in
  `docs/superpowers/specs/`):
  - the childhood conditions are drawn (pull request 2b): asthma, severe in some, eczema,
    food allergy, allergic rhinitis, ADHD, a teenager's anxiety and depression, type 1
    diabetes, and the influenza doses of children medically at risk. As built for type 1
    diabetes: no insulin dose, no pump consumables, no glucose monitoring device, and the
    insulin is on the GP's list whoever writes the script. As built for severe asthma:
    treatment levels 4 and 5 are not drawn, a severe child has no more flares than another,
    and severity never changes. As built for the children at risk: no unfunded pneumococcal
    dose, no influenza season before 2019, the routine doses' brands at every age, and a
    child diagnosed during a season waits for the next. As built for ADHD and mood: no
    guanfacine or second ADHD medicine, no switch from one ADHD medicine to another, no dose
    lowered and no side effect that forces a change, blood pressure and pulse in words only
    (no model by age), no weight at the GP's own ADHD review, no psychologist's letter, no
    referral letter to the paediatrician, no boy diagnosed with ADHD after 12, no anxiety or
    depression before 15, and no remission. As built
    for the others: no medicine for allergic rhinitis (not researched); no sesame or other
    food allergy; no penicillin allergy label; eczema's steroid is not changed with age, nor
    its strength with severity; there is no allergist's challenge, an ED visit for
    anaphylaxis or a specialist's letter; a child's food allergies are reviewed each on its
    own, and asthma flares add to a child's acute illnesses rather than replacing some;
  - a course running when a child is seen again is continued, and a change only considered in the
    note's words; only a late review of otitis media or pneumonia changes a medicine (issue 54);
  - **decision owed:** eczema meets HealthNuts' current eczema (20% at 1 year, 15% at 5 to 9,
    13% at 10 to 14) with the research's judged remission, which leaves about 13% of 15 to
    17-year-olds with it current against the ABS survey's 3% (a different measure). Which to
    follow is the maintainer's;
  - of a child's letters (pull request 4), the fracture clinic's (4a), the paediatrician's about
    ADHD (4b), the emergency department's for a child sent home (4c), the ward's for a child
    admitted (4d) and the diabetes clinic's (4e): no GP's note reads a fracture clinic letter, every
    referred child attends, and no fracture loses its position; the maintainer's principle of
    2026-12-07 (a specialist's letter changes the treatment) is applied to children's ADHD letters,
    the department's and the ward's courses and the diabetes clinic's thyroxine only, not yet to an
    adult's letters beyond `advice.py`;
  - as built for the emergency department (4c): the GP visit a summary asks for (a wound check, a
    review in 24 hours) is not drawn, and no GP's note reads the summary; the department's tests are
    in the summary's text, not the feed; a fracture it sends to the fracture clinic brings no clinic
    letters; poisoning, foreign bodies, burns, dislocations and mental health are not drawn; a visit
    that falls on a GP day or inside an illness the GP is managing is dropped, not moved (the rate
    falls 6 to 7% short); the visits on the GP's advice are on top of the rate, so bronchiolitis,
    croup, asthma and pneumonia come about half as often again as their weights say; a head injury
    has no age floor (the maintainer, 2026-12-11: it "can happen at any age, for example
    non-accidental injuries"), but none is drawn as non-accidental and no summary raises the
    question;
  - as built for the ward (4d): medical admissions only (no injury, fracture, head injury observed
    overnight or abdominal pain), no transfer, intensive care or death, and no readmission; the GP
    visit or test a summary asks for (a review in days, a renal ultrasound if another infection
    follows) is not drawn, and the ward's results are in the summary's text, not the feed; a stay is
    dropped, not moved (routes 1 and 2 keep about 0.82 of the rate); route 3 skips a GP note a 4c
    visit already follows, about a fifth of the eligible notes; route 4 (the infant whose pneumonia
    is not settling) is rare, none in 20,000 patients at seed 3; a child's stay is in its summary's
    facts, not in `record.admissions`;
  - as built for the diabetes clinic (4e): no GP route (a GP with a special interest managing the
    diabetes: rare, later, the maintainer, 2026-12-09), and a route never changes (no teenager who
    stops attending, no hand-over to adult services at 18); the shares are national, not by state
    or remoteness; no later admission for ketoacidosis or severe hypoglycaemia, no hypoglycaemia as
    an event; no change of regimen but the one to a pump (5a), no insulin dose and no glucose
    monitoring device; a positive coeliac
    serology adds no condition, no gastroenterologist's letter and no gluten-free diet; a raised
    ACR or LDL is only repeated (no ACE inhibitor or statin) and its repeat is drawn afresh; no
    thyroid recheck 6 to 8 weeks after thyroxine starts; no psychosocial screen; the GP's own
    reviews (0.5 a year) are as before and read no letter; the judgements of `diabetes.toml` and
    the thyroxine start were judged on the examples (2026-12-09); ReportTriage's worker ran on
    2026-12-12 (Checked against ReportTriage), and it reads no letters;
  - as built for the admission at the diagnosis of type 1 diabetes (5a): every child is admitted
    (none starts insulin as an outpatient) and none is transferred between hospitals; no cerebral
    injury and no death; the hospital's results are in the summary's text and facts, not in the
    feed, and the summary is not in `record.admissions`; a GP who did not refer orders no test and
    records no glucose (41 and 24 of 73 did: Rodrigues 2021); ketoacidosis is no likelier after a
    delayed referral, and the rise of 2020 and 2021 is not drawn; no autoantibodies or C-peptide;
    no remote hospital without intensive care, where the child is managed in the emergency
    department until stabilised (the exception: the maintainer, 2026-12-16; `--remote` does not
    model it yet); the triage categories, the spread of the results inside a class and the wording
    are judgements that stand as shown in the examples (judged 2026-12-16);
  - as built for a child's tests (pull request 3): no throat swab, stool culture or blood glucose,
    and no blood test for another reason (iron deficiency; thyroid and coeliac only on the diabetes
    screen of 4e), so no child's creatinine is measured; only the analytes of a full blood count,
    sodium, potassium, urea and creatinine, and since 4e TSH, free T4, the lipids and the ACR, have
    intervals by age, the others keep the adult's (issue 72); the mix of
    urinary infections and limb injuries is the same for boys and girls; blood is collected the
    next working morning, never on the day of the visit; a result that needs action is answered in
    person, never by telephone, and a call is not joined to such a visit of the same illness; a
    missed result is never found later; no *Enterococcus*, and no nitrofurantoin, trimethoprim
    alone or amoxicillin with clavulanic acid is written; no older child is given a liquid because
    they will not swallow tablets; consolidation in a child given no antibiotic starts one even
    where the review finds the illness settling (common practice: the maintainer, 2026-12-06); a
    blood result is stated and none is acted on, even at an alert limit (accepted the same day: a
    white cell count above 25 is flagged HH under 13 months, about 1 in 25 of an infant's counts
    in a viral illness and 1 in 7 in pneumonia); a CRP below 5 is printed as its number, not as
    "<5"; no report carries a comment line (the target on an HbA1c); no finding is planted in a
    child's film; only the urinary infection has a history in the carer's words; type 2
    diabetes in very obese children from 10 years is not drawn;
  - **confirmed** on a child's tests by the maintainer, who was shown them on 2026-12-06: the
    shares ("no change": how often each presentation is tested, what a urine culture and each
    X-ray find, the blood values by illness, the antibiotic shares of a urinary infection and of
    pneumonia, the 0.07 of results missed, the HbA1c's frequency, share and means, and the days to
    a report) and the wording ("the notes and reports resemble well what I often see in real
    life"). **Still owed**: a log-normal fitted to the quartiles gives a neutrophil count above 30
    to about 1 in 25 children with consolidation, which was not shown;
  - a child sees the GP only for an acute illness: no check-ups, contraception, mental
    health or administrative visits;
  - as built for acute illness: no otitis externa (its drops were not researched); no delayed
    script; no Aboriginal and Torres Strait Islander otitis media regimen (amoxicillin 50 mg/kg a
    day for 7 days, Leach 2021); no ondansetron under 8 kg; the season moves the mix of
    presentations, not their rate; a review is always with the GP of the first visit; the second
    review a note asks for is never drawn; only otitis media and pneumonia have a second medicine
    (no Australian source names one for the others: issue 54); and an infant sent to hospital has
    no letter from it; no prescription is checked against an allergy, as a child has no drug allergy yet.

  And as built, by decision:
  - no child dies, and no child is linked to a parent who died during the history:
    bereaved children are not drawn;
  - no twins among children, and no child is a twin or same-name relative;
  - one parent is linked, never two;
  - nearly every child is linked to a parent in the cohort (98.3% to 100% as measured, see
    Children), more than a real practice would see; `parent_tries` in `children.toml` is
    the knob;
  - a child's Aboriginal and Torres Strait Islander status follows their parent's, so the
    cohort's children are 2.9% Aboriginal or Torres Strait Islander (of those with a
    status recorded, 5,000 patients, seed 1) against the ABS's 6.5% to 7.0% of children;
  - a child's gender is their sex;
  - identity noise does not reach a child: no registration, no second chart, no imprecise
    date of birth, though a child of a parent with no Medicare number has none either;
  - a patient is a child or an adult for the whole history, by their age on `--as-of`: one
    of 18 is drawn as an adult even for the years before their 18th birthday, and one of
    17 as a child;
  - children aged about 10 to 17 have few or no nurse's notes: within a three-year history their
    remaining doses are school doses, but for the influenza doses of those medically at risk;
  - the schedule before 2008 is that of 2008, and influenza seasons before 2019 are not
    drawn (the brands of the earlier state programs were not found);
  - catch-up schedules are not modelled: a partly immunised child keeps the schedule's
    dose numbers, so a record may show dose 1 and dose 3 of a series, and an outstanding
    dose in a nurse's note is named by its original schedule row ("2 months (… dose 1)")
    whatever the child's age now, unless every antigen in it has a later dose given. The
    catch-up programs for birth cohorts are not drawn either: not the supplementary
    pneumococcal dose of October 2011 to September 2012, so Aboriginal and Torres Strait
    Islander children in the Northern Territory, Queensland, SA and WA born from April
    2010 to September 2011 show no pneumococcal booster; nor the school hepatitis B and
    varicella catch-ups, the meningococcal B catch-ups for children under 2, the
    girls-only HPV program of 2007 to 2013 or the state adolescent meningococcal ACWY
    programs of 2017 to 2019;
  - a child who is behind is not caught up when they come for influenza: the schedule's
    doses keep their own visits, and an influenza visit with no schedule visit within 28
    days gives influenza only and names the overdue doses as outstanding (25 of the 76
    notes with an "Outstanding:" line in 5,000 patients, seed 7). Nor is influenza given
    at a schedule visit before the child is 6 months old, so a child can come twice within
    four weeks around that age (1 pair of visits in 5,000 patients, seed 1);
  - infant RSV immunisation (nirsevimab) is not drawn: it is not an NIP dose but a state
    program, seasonal, and only for infants whose mother was not vaccinated; the NIP's RSV
    vaccine is the mother's, from February 2025;
  - where a vaccine's brand changed, a course begun with one brand is finished as today's
    Handbook says (rotavirus in WA in 2009 and in four states in 2017, HPV in 2018), not
    as the edition of the day said: the editions of 2009, 2017 and 2018 were not read;
  - at 24 months the WHO and CDC charts disagree: a child's size is kept continuous and
    the difference spread over the following year, so their centile on the CDC chart
    drifts between 2 and 3 years (`chart_blend_months`);
  - coverage at 12 months runs about two points above the register's (92.1% to 92.6% as
    measured, against 90.5%: see Children).
- **HbA1c in mmol/mol needs a ReportTriage that lists its code.** It is sent under LOINC
  59261-8, the term in the RCPA SPIA chemical pathology reference set (checked 2026-11-28,
  CSIRO Ontoserver, LOINC 2.83). ReportTriage lists that code, and judges a result sent in
  both units once, from its pull request 84; before it, only the per cent result is read.
  uACR in mg/mmol is 32294-1, the only albumin/creatinine term in the SPIA set.
- **Microbiology and histopathology are text only**, and of two kinds: a urine culture and
  the histology of a skin excision. Organisms, susceptibilities and diagnoses are not coded
  (SNOMED CT-AU codes would bring its licence), urine microscopy is not sent as numeric
  results, and a positive culture or a melanoma changes nothing else in the record: no
  antibiotic course, no new condition, no wider excision. ReportTriage has no rule for the
  added blood tests or for a report's text (read 2026-11-29): 52% of a cohort's results
  are for an analyte it has a rule for.
- **Reference intervals outside the harmonised set are one laboratory's.** Sodium,
  potassium, creatinine, ALP, ALT, AST, GGT and urea follow the Australasian harmonised or
  AACB-recommended intervals. Haematology has no national intervals: the cohort's
  (lymphocytes 1.0–4.0, platelets 150–400, neutrophils 2.0–7.5) are common ones, and NSW
  Health Pathology's differ (1.5–4.0, 150–450, 1.7–7.0). Albumin (35–50) has none either.
  Critical limits for haemoglobin, white cells, platelets and INR are the laboratory's own;
  no national ones were found. An eGFR above 90 is sent as `>90`; some laboratories write
  `≥90`.
- **Friedewald is the default LDL equation.** Australian laboratories are moving to
  Sampson-NIH one by one (Alfred Health from May 2024, Sonic's Hobart Pathology announced it
  in 2024); there is no national recommendation. Sampson lowers the share of diabetic
  patients with LDL under 2.0 from 49% to 45% (seed 3, 8,000 patients), which is NHMS's
  figure (45%); how the survey calculates its LDL was not found.
- **Names are not Australia's mix, and none is written with an accent or in another
  script.** A rare name is as likely as a common one. Surnames are the commonest of the
  United States without those mostly borne by people of Hispanic origin; given names are
  South Australia's. The two are not matched in origin (issue 27). The list used until
  2026-12-01 held names with accents and in Greek and Cyrillic script, which a message
  carried romanised and the record did not: no cohort shows a reader that difference now.
  The romanising itself is still tested, with a name of its own.
- **Stage 5 kidney disease goes on record the working day after the result that confirms
  it.** Few practices are that prompt, and no patient starts dialysis during the history
  or is referred for it. A patient whose eGFR is below 15 has stage 5 on record only after
  90 days of such results, so their first results below 15 are still those of a patient
  without it. Chronic kidney disease itself begins during the history only in the patients
  drawn for it (issue 20): over a history of decades (`--years`), another patient with no
  kidney disease on record can come to have stage 5 on record with no row for chronic kidney
  disease.
- **DVA cards are not modelled.** The number of holders was read from a search result
  only, and the file number's format was not verified.
- **Indigenous status and concession cards are in the record only**, not in a message's
  PID-10 or elsewhere, and a death is not followed by a late result.
- **A decompensation of heart failure leaves only its creatinine in the GP's later
  results** (see Documents): sodium, potassium and weight do not follow it. A discharge
  summary's hospital results are observations of
  the record, dated the day of admission or of discharge at the hour the summary was
  written, because the summary gives no times; they are not in the feed.
- **Only some of a specialist's advice is followed.** A GP starts a glucose-lowering
  medicine after the endocrinologist's letter, and an ACE inhibitor or ARB or an SGLT2
  inhibitor after the nephrologist's (see Documents). The cardiologist's advice to
  up-titrate is not acted on, because a dose never changes. No medicine is stopped on
  advice, no letter answers the GP's action, and a potassium that rises on the new ACE
  inhibitor prompts nothing.
- **The further conditions have little beyond the record and the progress note.** They have
  their medicines and a line in the review's plan, and some bring a chest X-ray, a knee
  X-ray, a CT or a TSH, but there is no spirometry or bone densitometry, no letter and no
  admission (no exacerbation
  of COPD, no heart attack). Their severity is not modelled, and nor is who among people
  with osteoarthritis has had a joint replaced. Depression and anxiety are present or not:
  no episode begins or resolves.
- **Still few document types.** There is one GP progress note per adult, but for the notes of the
  diagnoses found during the history, the nurse's notes of a child, and letters only for CKD, heart
  failure and poorly controlled diabetes. No MRI, mammography, bone densitometry or cytology, and no
  letter from a psychiatrist, respiratory physician, orthopaedic surgeon or cardiologist about the
  further conditions.
- **At most one admission per patient, from three causes.** Admission rates and lengths of
  stay are illustrative, not calibrated incidence.
- **The compatible profile differs from the ADRM** on the NTE and the display segment in
  results, and on the SNOMED CT-AU document type in letters. The default, strict, follows
  it (see `feed.hl7`); what both profiles decide against the standard is in the table there.
- **Two conditions never develop during the history** (heart failure and ischaemic heart disease),
  and but for type 2 diabetes, chronic kidney disease and atrial fibrillation a new diagnosis has no
  consultation or note of its own: it is a date in the record.
- **Of new atrial fibrillation a part is missing** (issue 20). Not built are paroxysmal atrial
  fibrillation with its Holter, the cardiologist, and a return to the normal rhythm with its
  transoesophageal echocardiogram (step F3): nobody is cardioverted, by a GP or a hospital. Those
  found at an operation or a heart attack, those under 65 with symptoms, and any under 65 whom a
  hospital would find, have had it since before the history. Every practice has the shares of those
  outside the major cities, until the suburb list has the remoteness area. Nobody comes to an
  emergency department by themselves before 7 or after 16 o'clock. Only its onset follows yearly
  rates; the other conditions' are drawn evenly. A remote community has the rates of every practice.
  Nobody has a stroke or TIA to score, or dementia; no antiplatelet goes on beside the anticoagulant
  after a stent.
- **The course of a new atrial fibrillation is one plan, not adjusted.** Nobody gets a second
  medicine for a rate that stays fast, another dose, or a second look at an anticoagulant not
  started. An anticoagulant is changed when the kidneys fall below its limit, but not its dose when
  they fall less far (#123), and on dialysis its benefit is weighed by the two scores alone. The
  dose of warfarin is not on record, every INR is stable after the same two weeks, and no note says
  what an INR or a repeated test showed. A treated pulse is at 110 or over on some days (ruled
  2027-01-02), beside the words "rate controlled". No slow pulse has a symptom, no AV block is found
  behind one, and the cardiologist's answer never comes; in an atrial fibrillation from before the
  history nobody acts on it. An emergency department never gives one dose and leaves the regular
  medicine to the GP: no share was found. Diltiazem lowers no blood pressure, as its class is not
  among those of `[blood_pressure]`.
- **Documents of a new atrial fibrillation can miss others.** The review asks for a cardiologist
  where the report calls for one, and no letter comes back; a finding that the report's own
  conclusion leaves out it does not mention, and no echocardiogram finds an atrial thrombus. The
  kidney course reads the blood pressure of its visit without the fall of a beta blocker started for
  the rate.
- **A new chronic kidney disease is not treated further** (issue 121): no statin follows the
  diagnosis, no ACE inhibitor or ARB once a uACR requested at the diagnosis comes back
  raised or at a later visit where none started at the diagnosis (the figures behind the 0.4 count
  six months to a year), and its urine never shows casts, but in IgA nephropathy. Only the remote
  adults above can have blood in it. Kidney disease found by the urine albumin is referred only for
  a ratio that stays above 70 mg/mmol. Of adults with high blood pressure and no diabetes, 0.15 have
  a yearly uACR and the others never one; high blood pressure that begins during the history brings
  none. A yearly test can come two years apart (issue 146). A medicine's dose never changes, but
  where the record's own beta blocker takes the place of one started at a new atrial fibrillation,
  or its own paracetamol that of a pain management review. A medicine's start date can be earlier
  than the medicine was available: only the direct oral anticoagulants are held to their PBS listing.
- **No allergy to a medicine the patient takes.** An entry never contradicts the medicine
  list (an opioid entry is not drawn for a patient with an opioid), and nothing tests a
  reader's allergy check with a contraindicated prescription.
- **LDL in diabetes is about twice as often below 2.0 as NHMS reports** (see Results).
- **Lipids outside diabetes are not checked against NHMS.** Lipids are tested only in
  patients with diabetes, dyslipidaemia or a statin, so the cohort's tested patients are not
  the survey's population. Among them, total cholesterol of 5.5 or more is found in about 25%
  at 65 and over (NHMS 2022-24, all Australians: 26% of men and 42% of women at 65-74, 13% and
  26% at 75 and over), and does not differ by sex as it does in the survey.
- **Treatment shares are estimates for 2025, not measurements** (see Treatment in 2025). The weakest are untreated hypertension, statins in high cholesterol, beta blockers in hypertension, SGLT2 inhibitors in CKD, every class in ischaemic heart disease, the inhaler mix in COPD, and antidepressants in anxiety. Effect sizes and monitoring intervals are not calibrated. AF prevalence comes from a modelled, not a measured, Australian estimate.
- **Type 1 diabetes is not modelled in adults** (a child's is: see Children), nor is their
  basal-bolus insulin. Weight and hypoglycaemia do not respond to the medicines taken.
