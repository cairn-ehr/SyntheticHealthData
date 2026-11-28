# Synthetic general-practice cohort

To run it, and to feed it to ReportTriage, see the [runbook](user/manual/runbook.md).

`synthetichealthdata.cohort` draws a cohort of synthetic adult patients. Each patient has
one record:
- chronic conditions with onset dates;
- medicines with start dates;
- every blood test the monitoring schedule calls for.

The record is the single source of truth. Reports are rendered from it, so they can never
disagree with each other or with the patient's conditions and medicines. This is the
"structured first, then render" design the research report recommends.

```bash
uv run python -m synthetichealthdata.cohort out/ --patients 300 --seed 1 --as-of 2026-11-01
```

## What it writes

| File | Contents |
|---|---|
| `feed.hl7` | One HL7 v2.4 ORU^R01 message per collection, oldest first, as a laboratory would send them (see below). |
| `letters.hl7` | Only with `--letters-hl7`: one HL7 v2.4 REF^I12 message per specialist letter or discharge summary to the GP, oldest first (see Documents). The same messages are always in `cohort.sqlite`. |
| `context.jsonl` | One line per patient: conditions, medicines and the reason for each collection (see below). |
| `documents.jsonl`, `documents/` | Each note, letter and imaging report, with its facts (see Documents). |
| `manifest.json` | Seed and parameters, counts, notices (LOINC, ICD-11), the content digest, and a statement that no priority bands are generated. |
| `cohort.sqlite` | The whole cohort in one SQLite file, written from the same records (see below). |

### `feed.hl7`

Messages follow the HL7 Australia localisation (ADRM), which this project implements but does not reproduce:
- MSH-12 carries the AUS profile; the receiving practice is the receiving facility (MSH-6).
- PV1 marks an outpatient and names the GP the message is for (PV1-9).
- PID-3 holds the MRN, IHI and an 11-digit Medicare number (with the IRN).
- The ordering GP appears in ORC-12 and OBR-16, with a provider number.
- Each OBX carries a LOINC code, a unit coded `UCUM`, a reference range and a flag.
- Every date-time carries its UTC offset.

LOINC codes appear without LOINC's names or descriptions; the test names are the synthetic
laboratory's own. This project does not distribute LOINC content until the licence is clarified.

Every message is marked synthetic three ways:
- MSH-11 = `T` (training);
- the sending application is `SHD^SYNTHETIC`;
- every report carries an NTE.

### `context.jsonl`

Each line records what the health record knows about a patient, in addition to the results:
- conditions, with ReportTriage's concept keys and ICD-11 entity codes;
- medicines, with concept keys and drugref moieties where ReportTriage's seed has them;
- the reason for each collection.

### `cohort.sqlite`

One file for one cohort, written once: it is written as `cohort.sqlite.partial` and renamed
when complete. Open it read-only (`sqlite3 -readonly`, or the URI `file:…?mode=ro`). To
change a cohort, generate it again. The text files are written from the same records, and a
test holds them equal to what the database gives.

**It says it is synthetic.** The identifiers in it are valid in form, so the marker is inside
the file, and a reader should refuse a file without it:
- `PRAGMA application_id` is `1397244995` (`0x53484443`, "SHDC");
- `PRAGMA user_version` is the database format, now `3`. Format 2 added the manifest's
  `imaging_findings` and the `imaging_finding` view; format 3 added the `letter_message`
  table. A table or column is added by raising it;
- the one-row `manifest` table has `CHECK (provenance = 'synthetic')`.

All tables are `STRICT`. Dates and date-times are ISO 8601 text; date-times carry their UTC
offset, as in the feed. JSON columns hold JSON text. Foreign keys are declared, but SQLite
enforces them only on a connection that has run `PRAGMA foreign_keys = ON`. LOINC appears as
codes only. There are no priority bands.

| Table | One row for | Columns |
|---|---|---|
| `manifest` | the cohort | `database_format`, then every key of `manifest.json` under the same name (nested values as JSON), including `content_digest` |
| `clinician` | a GP, specialist or reporting doctor | `id`, `family`, `given`, `provider_number`, `hpii`, `practice`. Provider numbers are random and may repeat, so a clinician is identified by `id` |
| `patient` | a patient | `id` (the MRN), `family`, `given`, `sex`, `birth_date`, `street`, `suburb`, `state`, `postcode`, `gp_id`, `laboratory`, `ckd_stage_at_start` |
| `patient_identifier` | an identifier of a patient | `patient_id`, `n`, `system`, `value`, `hl7` (the PID-3 assigning authority and type, MRN only) |
| `condition` | a condition | `patient_id`, `n`, `concept` (ReportTriage's key), `label`, `icd11_entity`, `onset` |
| `medication` | a medicine | `patient_id`, `n`, `drug`, `drug_class`, `drugref`, `pbs_item`, `started`, `stopped` |
| `medication_concept` | a concept key of a medicine | `patient_id`, `medication_n`, `n`, `concept` |
| `collection` | a collection | `id`, `patient_id`, `collected`, `issued`, `reasons` (JSON list), `content_digest` |
| `panel` | a panel of a collection | `collection_id`, `n`, `code`, `title`, `section`, `specimen` |
| `result` | a result | `collection_id`, `panel_n`, `n`, `analyte`, `code`, `code_system` (`LN` LOINC, `L` the laboratory's own), `value`, `unit`, `reference_low`, `reference_high`, `flag`, `comparator` |
| `document` | a note, letter or imaging report | `id`, `patient_id`, `kind`, `specialty`, `written`, `author_id`, `recipient_id`, `title`, `text`, `facts` (JSON) |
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
- `incidental_finding`: the documents that carry an actionable finding, with it as JSON.
- `imaging_finding`: one row per planted finding, actionable or decoy: `document_id`,
  `patient_id`, `title`, `written`, `key`, `finding`, `actionable` (1 or 0), `placement`
  (`conclusion` or `findings_only`), and `details` (the whole fact as JSON).
- `gp`: the GPs, with provider numbers and their number of patients.

```sql
SELECT drug FROM collection_medication WHERE collection_id = 'SHD000002-001';
```

**Content digest.** Two SQLite files with the same rows need not be the same bytes, so
"same seed, same cohort" is tested on the rows. `manifest.content_digest` is SHA-256 over
every table except `manifest`, in the order `clinician`, `patient`, `patient_identifier`,
`condition`, `medication`, `medication_concept`, `collection`, `panel`, `result`,
`document`, `message`, `letter_message`. For each table it hashes the table name and a newline, then each row
ordered by primary key, as a JSON array (sorted keys, no ASCII escaping, BLOBs as hex)
followed by a newline. `synthetichealthdata.cohort.database.content_digest` computes it.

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
| GP progress note | A few days after the latest routine results | Chronic condition management review in S/O/Results/A-P form: problems, medicines with strength and dosing, BP and pulse, results (HbA1c as `7.6% (60 mmol/mol)`), and a plan per problem. It names GPCCMP item 967 from 1 July 2025, and GPMP item 732 before that. A patient with no chronic condition has a plain "Results review" instead, with no item. |
| Renal ultrasound | Early in the history, for CKD G3b and worse | Kidney lengths, echogenicity, obstruction. May carry a planted finding (see below). |
| Echocardiogram | With heart failure | LVEF (reduced or preserved), diastolic function, left atrium (dilated in AF). May carry a planted finding (see below). |
| Cardiology letter | 2–6 weeks after the echo | Diagnoses, medicines, investigations, an impression quoting the echo, and recommendations. |
| Nephrology letter | 1–2 months after eGFR first falls below 30 | Recommendations depend on the record: continue the ACEi/ARB, or consider one; suggest an SGLT2 inhibitor if not on one. |
| Endocrinology letter | 1–3 months after HbA1c first exceeds 64 mmol/mol | Intensification, education, monitoring. |
| Discharge summary | On the day of discharge, after a hospital admission (see below) | Diagnoses, presenting complaint, clinical course, investigations, medicines on discharge with what changed, follow-up and GP actions. |

**Planted findings: the harder triage cases.** Imaging reports carry findings unrelated to
why the study was asked for, drawn from `synthetichealthdata/data/imaging_findings.toml`,
which is for clinical review like the other tables:

| Kind | Renal ultrasound | Echocardiogram |
|---|---|---|
| Actionable | solid renal lesion (CT recommended), abdominal aortic aneurysm 5.0–6.4 cm, moderate hydronephrosis | apical LV thrombus (only with reduced LVEF), severe aortic stenosis |
| Decoy | simple cyst (Bosniak I), small stable angiomyolipoma, "no sonographic evidence of malignancy" | trivial pericardial effusion, "no intracardiac thrombus", aortic sclerosis without stenosis |

- About 10% of renal ultrasounds and 8% of echocardiograms carry an actionable finding.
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

Imaging reports are also written to `feed.hl7` as ORU^R01, with OBR-24 `RUS` or `CUS` and the
text in FT segments. ReportTriage reads them as imaging reports, with their narrative.
**Discharge summaries.** A patient has at most one hospital admission in the history, drawn
at illustrative yearly rates from `[admissions]` in `cohort.toml`:

| Admission | Who | What changes in the record |
|---|---|---|
| Acute decompensated heart failure (Cardiology) | heart failure | the first missing of a loop diuretic, an SGLT2 inhibitor (eGFR 20 or above) and an MRA (eGFR 30 or above) starts at discharge |
| Acute kidney injury from gastroenteritis (General Medicine) | CKD not on dialysis, or 65 and over on an ACE inhibitor or ARB or a diuretic | ACE inhibitor or ARB, diuretics, MRA, metformin and SGLT2 inhibitor are withheld from admission, and never restarted in the record |
| Community-acquired pneumonia (General Medicine) | 65 and over | none; a short antibiotic course is listed on discharge |

The medicine changes are in the record, so later results, notes and letters follow them:
the GP's results after an AKI are those of a patient off their ACE inhibitor, and the
summary's "NEW" medicine is in every later medicine list. The GP collects electrolytes 5 to
10 days after discharge ("after hospital discharge"). The summary's own hospital results
(NT-proBNP, admission and discharge creatinine, CRP) are in its text and facts only, not in
the feed.

The summary is written by a resident medical officer for the consultant, as in an Australian
public hospital. Its **GP actions** (repeat EUC within a week; recommence the withheld
medicines once creatinine is back to baseline; repeat chest X-ray in 6 weeks) are the
triage-relevant part, and about 30% of them are **buried**: stated in the clinical course
only, while the follow-up section asks for no more than a GP review. The facts give the
admission, the medicine changes, the hospital results and each GP action with its
`placement` (`follow_up` or `course_only`). No band is generated.

Specialist letters and discharge summaries are also sent as REF^I12, as a GP receives them
through secure messaging. They are in the `letter_message` table of `cohort.sqlite`, and in `letters.hl7`
with `--letters-hl7`. Each has RF1 with the letter's identifier, a PRD for the author (`AP`) and
one for the GP (`IR`), each with a Medicare provider number, PID, an OBR group (OBR-4 LOINC
11488-4 for a letter or 18842-5 for a discharge summary, section `PHY`) with the whole
document as one FT display segment (`TXT^Display format in text^AUSPDI`), and PV1. They are never in `feed.hl7` or the `message`
table, because ReportTriage's laboratory reader takes ORU^R01 only and would count each
letter as a rejected message. For the same reason `letters.hl7` is not written by default:
the survey and the worker read every file in the directory they are given. Progress notes
stay in `documents.jsonl` and `documents/`: they are written in the practice, not received.

The letter message was checked against the text of the ADRM 2021.1 simplified REF profile
(appendix 8) on 2026-11-28. MSH-12 names the profile (`HL7AU-OO-REF-SIMPLIFIED-201706`),
PRD-1 is coded from table 0286, PRD-7 types the provider number `UPIN`, and PV1 follows the
observations. Three differences remain, each an open issue: the profile wants a SNOMED CT-AU
document type in OBR-4, allows no NTE (which carries the synthetic marker here), and allows
ASCII only.

Each document carries a **facts sidecar**: the problems, medicines, results, plan and any
planted finding it states, as data. This is the ground truth for labelling and for
checking a rewrite. The clinical wording is conservative and illustrative; it is test
data, not guidance.

**Optional rewriting by a local model.** `--narrate MODEL` asks a local ollama model to
reword each document in freer clinical prose. A rewrite is rejected, and the template kept,
if it drops or adds any number, or drops a medicine, a problem or a planted finding. The
document records which happened. Codes never pass through the model.

## How patients are drawn

- **Conditions.** Each condition has a prevalence by age band, made more likely by related
  conditions (CKD by diabetes and hypertension, heart failure by AF). Most of the cohort
  has at least one chronic condition, like a practice's monitored patients: 80% by default
  are drawn until they have one, and some of the rest have one by chance (about 88% in all).
  Every condition's onset is before the history begins. CKD
  has an eGFR category at entry, from G3a to G5. Half of G5 patients are on dialysis.
- **Medicines.** Medicines are drawn by condition, following `cohort.toml` (ACE inhibitor or
  ARB, CCB and thiazide for hypertension; anticoagulant for AF; and so on). 15% were started
  in the last 90 days, the "recently started medicine" that ReportTriage weighs. No medicine
  is taken below its eGFR limit (`[prescribing.min_egfr]`: metformin 30, SGLT2 inhibitors 20,
  spironolactone and eplerenone 30, apixaban 25, dabigatran 30, rivaroxaban 15), so atrial
  fibrillation with advanced kidney disease is anticoagulated with warfarin. In heart failure
  only the beta blockers indicated for it are drawn (bisoprolol, carvedilol, metoprolol
  succinate, nebivolol), and not finerenone.
- **Days.** Collections, consultations and imaging fall on working days: not on a Sunday or
  a fixed-date national public holiday.
- **Panels.** EUC (sodium, potassium, urea, creatinine, eGFR), FBC, LFT (bilirubin, ALP, GGT,
  ALT, AST, albumin), lipids (total cholesterol, triglycerides, HDL, calculated LDL), HbA1c
  (IFCC mmol/mol and NGSP %), urine albumin/creatinine ratio, and INR.
- **Results.** Results follow each patient's own baseline:
  - eGFR declines each year, faster in CKD and diabetes. Creatinine is derived from it by
    inverting CKD-EPI 2009 without its race coefficient, the equation Australian
    laboratories report (LOINC 62238-1), and eGFR above 90 is reported as ">90". A patient
    without CKD starts above 70, so few measure below 60 during the history: CKD prevalence
    is calibrated to measured eGFR below 60, and the rest of the cohort must not add to it.
  - Potassium rises with ACE inhibitors and ARBs, MRAs and CKD stage, and falls with
    diuretics.
  - Sodium falls with thiazides.
  - Haemoglobin falls with CKD stage.
  - INR runs at about 2.5 on warfarin.
  - Urea rises as eGFR falls and on loop diuretics; on dialysis it is pre-dialysis high.
  - HbA1c in diabetes starts from an untreated level and falls with metformin and SGLT2
    inhibitors. The untreated level is tuned so that about half of diabetic patients are at
    or below 53 mmol/mol (7.0%), matching ABS NHMS 2022–24 (50.9% of adults with known
    diabetes). Well-controlled patients below 42 mmol/mol occur, as they do in Australian
    practice with intensive treatment, and so does poor control. Reports give both units, %
    first then mmol/mol, because most Australian reports still lead with %. NGSP % is derived
    by the IFCC-NGSP master equation.
  - Lipids: statins lower LDL by about 45% and triglycerides a little. LDL is calculated
    by Friedewald, so the four lipid results always agree. Above a triglyceride of 4.5
    mmol/L the equation is invalid and no LDL is reported. Results are flagged at the AACB's
    harmonised decision limits (2018).
  - Diabetes moves lipids and albuminuria (`[diabetes]` in `cohort.toml`): higher
    triglycerides and uACR, lower HDL and untreated total cholesterol. Diabetic patients take
    a statin with or without recorded dyslipidaemia (about 72% do). Together these are tuned so
    that the share of diabetic patients meeting each RACGP goal on their latest result matches
    ABS NHMS 2022–24 for adults with known diabetes:

    | Goal | NHMS 2022–24 | Cohort (seed 3, 1,500 patients) |
    |---|---|---|
    | HbA1c ≤ 7.0% (53 mmol/mol) | 50.9% | 56.1% |
    | Total cholesterol < 4.0 mmol/L | 48.3% | 51.1% |
    | Triglycerides < 2.0 mmol/L (fasting) | 46.2% | 50.0% |
    | HDL ≥ 1.0 mmol/L | 80.6% | 79.3% |
    | uACR < 2.5 (male), < 3.5 (female) mg/mmol | 63.2% | 67.9% |
    | LDL < 2.0 mmol/L (fasting) | 29.3% | 62.2% |

    LDL cannot match as well: with the HDL and triglycerides above, a total cholesterol under
    4.0 needs a Friedewald LDL under about 1.8, so the two NHMS figures cannot both hold in
    one population under Friedewald. NHMS's LDL counts only people who fasted, and may be
    calculated another way (Martin-Hopkins or Sampson read higher than Friedewald when LDL is
    low and triglycerides high). Total cholesterol, measured in everyone, was matched; which
    LDL equation the synthetic laboratory should use is open. A test holds every row but LDL
    to within 8 points, and LDL between 29% and 75%.
  - uACR rises with CKD stage and diabetes, and falls with ACE inhibitors, ARBs and SGLT2
    inhibitors. Its specimen is urine (OBR-15).
  - Albumin falls a little in CKD G4–G5.
  - A medicine's effect builds over its first fortnight, and every test adds its own
    variation.
- **Monitoring.** LFTs are done annually with the routine check, lipids annually with
  dyslipidaemia, diabetes or a statin, HbA1c at every diabetes review, and uACR annually with
  diabetes or CKD. Otherwise monitoring follows the condition: annual for everyone, 6-monthly
  for diabetes, 3-monthly for heart failure. CKD follows Kidney Health Australia's colour-coded
  clinical action plans (*CKD Management in Primary Care*, 5th edition, 2024), by eGFR category
  and the albuminuria category of the patient's usual uACR at the start of the history:
  yellow (G3a with A1) every 12 months, orange (G3b with A1; G3a or G3b with A2) every 3–6
  months (135 days), red (A3 at any eGFR, or G4) every 1–3 months (60 days), and G5 monthly.
  The day counts within KHA's ranges were confirmed by the maintainer (2026-11-28).
  Electrolytes are rechecked 7–14 days after an ACE inhibitor, ARB, MRA or diuretic starts,
  and INR is checked monthly on warfarin.

### Calibration

Condition prevalence by sex and age band is calibrated from ABS data (CC BY 4.0):

| Condition | Source | Measure |
|---|---|---|
| Hypertension | National Health Survey 2022, Table 3 | self-reported |
| Diabetes | National Health Survey 2022, Table 3 | self-reported, type 1 and 2 together |
| Dyslipidaemia | National Health Survey 2022, Table 3 | self-reported high cholesterol |
| Heart failure | National Health Survey 2022, Table 3 | self-reported |
| CKD (G3a and worse) | National Health Measures Survey 2022–24, Table 3 | measured eGFR < 60 |
| Atrial fibrillation | Ball et al., *Med J Aust* 2015;202:32–35, Box 1 (the ABS surveys do not cover AF) | modelled prevalence by sex at 55 and over; about 0.1% below 55 |

Diagnosed conditions use self-report, which is what a GP record holds. CKD uses measured
eGFR, because the cohort defines CKD by eGFR and self-report misses most of it.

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
condition, as a practice's monitored patients are, so a cohort is deliberately richer in
disease than the population.

**Which drug of a class** a patient takes follows PBS prescription shares for the latest
complete financial year, from the PBS Date of Supply data (`shd-refdata fetch
pbs-date-of-supply`, 2025–26 today). For each class, prescriptions are summed by drug over
the class's ATC codes in `cohort.toml`, and drugs below 2% of the class are dropped. Each
drug also carries its most-supplied PBS item, which appears in `context.jsonl` as
`pbs_item`. For example:
- ACE inhibitors and ARBs (plain only): perindopril 27%, telmisartan 18%, candesartan 18%,
  irbesartan 14%, ramipril 12%, olmesartan 7%, valsartan 3%;
- statins: rosuvastatin 58%, atorvastatin 38%, simvastatin 4%;
- anticoagulants: apixaban 57%, rivaroxaban 30%, warfarin 9%, dabigatran 4%.

PBS data is used under the project's assumed permission, so the cohort manifest carries a
caution until that permission is confirmed in writing.

*Whether* a patient with a condition takes a class at all is still an illustrative
probability. Prescription counts do not convert reliably to numbers of patients, because
supply intervals vary (60-day dispensing).

The other parameters (treatment probabilities other than anticoagulation in AF, effect sizes, monitoring intervals) are in
[`synthetichealthdata/data/cohort.toml`](../synthetichealthdata/data/cohort.toml). They are
still **illustrative**. BEACH and PBS statistics are the next sources for them.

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

## What it does not do yet

- **No priority bands.** They are clinical judgements: the expected band for a report is
  written by a clinician, as in ReportTriage's own cohort.
- **HbA1c in mmol/mol is still sent under the laboratory's own code (`HBA1CIFCC`).** The
  check against RCPA SPIA is done (2026-11-28, CSIRO Ontoserver, LOINC 2.83): LOINC 59261-8 is
  active, in mmol/mol and in the SPIA chemical pathology reference set, and is the code to
  move to once ReportTriage's terminology maps it. uACR in mg/mmol is 32294-1, the only
  albumin/creatinine term in the SPIA set.
- **Reference intervals are partly illustrative.** ALP, ALT, AST, GGT, sodium, potassium and
  creatinine follow the Australasian harmonised intervals. Urea is not age- and sex-specific
  as the AACB recommends, and the critical limits (potassium 2.5 and 6.5, sodium 120 and 160)
  are ReportTriage's, not the RCPA-AACB draft alert thresholds (2.8 and 6.2; 120 and 155).
- **Which LDL equation.** Australian laboratories are moving from Friedewald to Sampson-NIH
  one by one (Alfred Health, Sonic's Hobart Pathology); there is no national recommendation.
- **Few document types so far.** There is one progress note per patient, and imaging and
  letters only for CKD, heart failure and poorly controlled diabetes. Planted findings are
  in renal ultrasounds and echocardiograms only.
- **At most one admission per patient, from three causes.** Admission rates and lengths of
  stay are illustrative, not calibrated incidence. A withheld medicine is never restarted.
- **Letters as REF^I12 differ from the ADRM's simplified REF profile in three ways** (see
  Documents).
- **Medicines change only at an admission, and conditions never develop during the
  history.**
- **LDL in diabetes is about twice as often below 2.0 as NHMS reports** (see Results).
- **Lipids outside diabetes are not checked against NHMS.** Lipids are tested only in
  patients with diabetes, dyslipidaemia or a statin, so the cohort's tested patients are not
  the survey's population. Among them, total cholesterol of 5.5 or more is found in about 25%
  at 65 and over (NHMS 2022-24, all Australians: 26% of men and 42% of women at 65-74, 13% and
  26% at 75 and over), and does not differ by sex as it does in the survey.
- **Treatment probabilities (other than anticoagulation in AF), effect sizes and monitoring intervals are not yet calibrated.** Published Australian general-practice figures are lower than several of them (metformin, SGLT2 inhibitors, heart failure therapy); see the open issue. Drug choice within a class is calibrated, and AF prevalence comes from a modelled, not a measured, Australian estimate.
