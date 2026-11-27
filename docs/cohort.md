# Synthetic general-practice cohort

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
| `context.jsonl` | One line per patient: conditions, medicines and the reason for each collection (see below). |
| `manifest.json` | Seed and parameters, counts, notices (LOINC, ICD-11), and a statement that no priority bands are generated. |

### `feed.hl7`

Messages follow the HL7 Australia localisation (ADRM), which this project implements but does not reproduce:
- MSH-12 carries the AUS profile.
- PID-3 holds the MRN, IHI and an 11-digit Medicare number (with the IRN).
- The ordering GP appears in ORC-12 and OBR-16, with a provider number.
- Each OBX carries a LOINC code, a UCUM unit, a reference range and a flag.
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

## How patients are drawn

- **Conditions.** Each condition has a prevalence by age band, made more likely by related
  conditions (CKD by diabetes and hypertension, heart failure by AF). Most of the cohort (80%
  by default) has at least one chronic condition, like a practice's monitored patients. CKD
  has an eGFR category at entry, from G3a to G5. Half of G5 patients are on dialysis.
- **Medicines.** Medicines are drawn by condition, following `cohort.toml` (ACE inhibitor or
  ARB, CCB and thiazide for hypertension; anticoagulant for AF; and so on). 15% were started
  in the last 90 days, the "recently started medicine" that ReportTriage weighs. Metformin is
  not prescribed below an eGFR of 30.
- **Results.** Results follow each patient's own baseline:
  - eGFR declines each year, faster in CKD and diabetes. Creatinine is derived from it by
    inverting CKD-EPI 2021, and eGFR above 90 is reported as ">90".
  - Potassium rises with ACE inhibitors and ARBs, MRAs and CKD stage, and falls with
    diuretics.
  - Sodium falls with thiazides.
  - Haemoglobin falls with CKD stage.
  - INR runs at about 2.5 on warfarin.
  - A medicine's effect builds over its first fortnight, and every test adds its own
    variation.
- **Monitoring.** Monitoring follows the condition and the eGFR category: annual for
  everyone, 6-monthly for diabetes, 3-monthly for heart failure, and up to monthly for CKD G5.
  Electrolytes are rechecked 7–14 days after an ACE inhibitor, ARB, MRA or diuretic starts,
  and INR is checked monthly on warfarin.

Every parameter is in [`synthetichealthdata/data/cohort.toml`](../synthetichealthdata/data/cohort.toml).
They are **illustrative**: plausible, not calibrated. They will be replaced from the ABS NHS
2022 and NHMS 2022–24 data cubes, BEACH and PBS statistics.

## Checked against ReportTriage

A 300-patient cohort (seed 1) read by ReportTriage's own survey
(`uv run python -m report_triage.survey OUT --timezone Australia/Brisbane`, run from the
ReportTriage repository):

- **Messages:** all 1,751 messages read, none rejected, giving 2,656 reports.
- **Patients:** 300, each told apart.
- **Coding:** every result carries a LOINC code, every unit is understood, and 85% of results
  are for an analyte ReportTriage has a rule for. eGFR is the one code without a rule.
- **Promotions:** 2.7% of reports are IMMEDIATE on the value alone and 1.4% once each
  patient's earlier results from the feed are considered (SOON: 4.4% and 3.5%). ReportTriage's
  survey of a real laboratory feed found about 3% promoted.

## What it does not do yet

- **No priority bands.** They are clinical judgements: the expected band for a report is
  written by a clinician, as in ReportTriage's own cohort.
- **Only EC, FBC and INR panels.** HbA1c, lipids, urea, LFTs and uACR are missing. Their
  LOINC codes need checking first; eGFR (98979-8) is checked.
- **No imaging reports, specialist letters or progress notes yet.** These will be rendered
  from the same record.
- **Medicines are never stopped, and conditions never develop during the history.**
- **The parameters are not yet calibrated.**
