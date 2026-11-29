# ROADMAP — SyntheticHealthData

All planned work, in the order it is expected to be done. [HANDOVER.md](HANDOVER.md) says what comes next.
Keep this file short: one line per item, detail in the issue or in [cohort.md](cohort.md)'s "What it does not
do yet". Items marked **(decision)** wait on the maintainer.

## Done (summary)

- [x] Cohort generator: structured record first, every document rendered from it; HL7 v2.4 ORU^R01 and
      REF^I12, JSON Lines, `cohort.sqlite` (format 6); content digest; same seed, same cohort.
- [x] Calibrated to ABS NHS 2022, NHMS 2022–24 and PBS Date of Supply; treatment set to 2025 (#24).
- [x] Laboratory conventions settled: LOINC, UCUM, harmonised intervals, critical limits (#26).
- [x] Medicines and conditions coded: UNII, drugref moiety, PBS item, ICD-11, with a realistic uncoded share
      (#18).
- [x] Identity noise: per-sender registrations, duplicates, missing identifiers, imprecise dates, swapped and
      single names (#19).
- [x] Record: doses, stopped and replaced medicines, allergies, visits (#20, part).
- [x] Representativeness: age and sex of 2025 GP attenders, practices by population, Indigenous and concession
      status, deaths, blood pressure, HFrEF/HFpEF, ten further conditions (#27, part).
- [x] HL7 against the ADRM 2021.1; `--hl7-profile strict` (#25, part). Checked against ReportTriage (its PR 89).
- [x] Local-model rewording that may not change a fact (`--narrate`); `shd-refdata` licence-gated downloads.
- [x] README, CI (ruff, mypy strict, pytest on 3.11 and 3.13), ruleset for `main`; session skills.

## Decisions owed

- [ ] **(decision)** `--hl7-profile strict` as the default (#25).
- [ ] **(decision)** Whether SNOMED CT-AU document types may be in a shared data set (#25).
- [ ] **(decision)** Package or retire the legacy top-level scripts; with it, make an installed wheel able to
      draw a cohort (`address_book.db`, `seed_data/` are read from the repository root) (#28).
- [ ] **(decision)** Children: conditions, tests and paediatric reference intervals (#20).

## Housekeeping

- [ ] Split modules over 500 lines, verbatim moves, test count unchanged: `cohort/simulate.py` (1,751),
      `cohort/documents.py` (924), `cohort/physiology.py` (725), `tests/test_registrations.py` (647),
      `cohort/calibrate.py` (634), `cohort/hl7.py` (602), `cohort/identity.py` (539), `cohort/database.py`
      (524).

## The record (#20)

- [ ] Gender and preferred name, next of kin.
- [ ] Conditions that begin during the history (diabetes, CKD, AF, heart failure, IHD never do), with a
      consultation and note of their own; conditions that resolve.
- [ ] Dose changes (needed for the cardiologist's up-titration advice).
- [ ] An allergy that conflicts with a prescription, to test a reader's allergy check.
- [ ] Children **(decision, above)**.

## Representativeness and course of illness (#27)

- [ ] Follow more specialist advice: up-titration, stopping on advice, a reply letter, a potassium rise on a
      new ACE inhibitor that prompts a recheck.
- [ ] Heart failure decompensation carries sodium, potassium and weight into later results, not only creatinine.
- [ ] A positive culture or a melanoma changes the record (antibiotic course, new condition, wider excision).
- [ ] Further conditions beyond record and note: spirometry, bone densitometry, letters, admissions (COPD
      exacerbation, myocardial infarction), severity.
- [ ] More document types: MRI, mammography, cytology; letters from psychiatry, respiratory, orthopaedics.
- [ ] More than one admission per patient; calibrated admission rates and lengths of stay.
- [ ] Names that match in origin (needs a name list with origins); DVA cards (file number format unverified).
- [ ] Indigenous status in PID-10; a late result after a death.
- [ ] Type 1 diabetes and basal-bolus insulin; weight and hypoglycaemia that respond to medicines.

## Calibration gaps (need data, not code)

- [ ] LDL below 2.0 in diabetes is about twice NHMS's share; cause unknown.
- [ ] Lipids outside diabetes not checked against NHMS.
- [ ] Treatment shares are 2025 estimates; weakest listed in cohort.md, "Treatment in 2025".

## HL7 (#25)

- [ ] What remains of the ADRM differences after the strict-profile decision.
