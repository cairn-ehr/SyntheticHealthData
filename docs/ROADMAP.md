# ROADMAP — SyntheticHealthData

All planned work, in the order it is expected to be done. [HANDOVER.md](HANDOVER.md) says what comes next.
Keep this file short: one line per item, detail in the issue or in [cohort.md](cohort.md)'s "What it does not
do yet". Items marked **(decision)** wait on the maintainer.

## Done (summary)

- [x] Cohort generator: structured record first, every document rendered from it; HL7 v2.4 ORU^R01 and REF^I12,
      JSON Lines, `cohort.sqlite` (format 11); content digest; same seed, same cohort.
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
- [x] Children, pull request 1 of 4 (#20): who is a child and how many, households with a parent, the practice
      nurse, growth on the WHO and CDC charts, immunisations since birth under the schedule of the day, the
      nurse's visits and notes; database format 7.
- [x] Decided on 2026-12-01: `--hl7-profile strict` is the default (#25); a synthetic cohort carrying SNOMED
      CT-AU document type codes may be shared (#25); the legacy top-level scripts are retired and removed
      (#28); potassium below 5.0 mmol/L for starting an ACE inhibitor or ARB, and that medicine before an
      SGLT2 inhibitor, are confirmed.
- [x] `cohort/simulate.py` (1,779 lines) split by topic into `spec`, `prevalence`, `people`, `medicines`,
      `admissions`, `monitoring` and `advice`; a verbatim move, the same seed gives byte-identical files.
- [x] Built on the maintainer's decisions of 2026-12-01: the name lists replaced by lists built from
      published counts of names, and `address_book.db` removed (#42), so an installed wheel can draw a
      cohort; stage 5 kidney disease on record for every patient at G5 and once the results confirm it
      (#41); #25 closed, the compatible profile stays; `pbs.py` and the `random_*` functions of `medical.py`
      kept for a later use.
- [x] Decided on 2026-12-02: `address_book.db` stays in the git history (#42); the sources of the name
      lists and the knob `HISPANIC_BELOW` are confirmed (#42); stage 5 goes on record the working day after
      the confirming result, and the results of an acute admission and the 60 days after it do not count
      (#41); the judgements for children in `data/children.toml` and `cohort/immunisation.py`, the
      identity-noise knobs, and that nobody starts dialysis during the history are confirmed as they stand.
- [x] With identity noise, a patient keeps their real age whatever date of birth is recorded: what is
      measured follows it, the laboratory's eGFR and intervals follow the recorded date (#45).
- [x] `cohort/documents.py` (922 lines) split into `note_plans`, `rendering`, `notes`, `letters` and
      `scans`, keeping `documents_for`; a verbatim move, the same seed gives byte-identical files.
- [x] `cohort/physiology.py` (725 lines) split into `analytes`, `equations` and `extras`, keeping the
      usual values and `measure` (371 lines); a verbatim move, the same seed gives byte-identical files.
- [x] Children, pull request 2a (#20): acute illnesses at the rate of a child's age, twelve presentations
      with BEACH's mix, the GP's notes with plans, short courses dosed by weight, safety nets, reviews
      attended or left open, temperatures; database format 8 (ReportTriage's pull request 119 first).
- [x] `cohort/database.py` (563 lines) split: the tables and views, and the digest's order of them, in
      `database_schema`; `database.py` (242 lines) writes the rows and keeps `FORMAT`. Byte-identical files.
- [x] `cohort/hl7.py` (604 lines) split: the codes and fixed values in `hl7_codes`, the letters' REF^I12
      messages in `hl7_letters`; `hl7.py` (398 lines) writes the result messages. Byte-identical files.
- [x] A child's GP visits keep to separate days (#55).
- [x] No eGFR is reported before 18, by the recorded date of birth: the creatinine is sent alone (#57).
- [x] Children, pull request 2b, first half (#20): asthma, eczema, food allergy (egg, peanut, tree nuts,
      cow's milk) and allergic rhinitis, with their courses and remission, medicines by age, adrenaline
      devices by weight, the food allergy list, the GP's diagnosis, review and resolution visits with
      notes, asthma flares among the acute illnesses; database format 9 (a condition's `resolved`).
- [x] Every reader of the condition list a child's record reaches follows a condition's `resolved` (#58).
- [x] Children, pull request 2b, second half, first part (#20): ADHD from 4, anxiety and depression from 15
      (Young Minds Matter × 0.416 seen by a GP), stimulants and SSRIs with their GP visits and notes;
      stimulants stop at Bruno's persistence.
- [x] ADHD calibrated to stimulant dispensing by age (#63): the onset of each sex fitted to Wood et al.'s 2021
      shares on a medicine at 0-6, 7-12 and 13-18, stopping continued after 5 years, dexamfetamine alone
      before 6 (PBS and TGA age limits).
- [x] Children, pull request 2b, last part (#20): type 1 diabetes at its true prevalence, on a pump or on
      glargine with aspart, with GP reviews; severe asthma (a fifth, with the medicines of their
      age); influenza offered every season, at any age, to a child with either. Format 9 still.
- [x] Children, pull request 3 (#20): a child's tests through the feed (urine culture, ankle, wrist and
      chest X-rays, full blood count with CRP), with the reference intervals and alert limits of the age;
      urinary infection, pneumonia and limb injuries among sixteen presentations; the notes follow the
      results, and a result needing action is answered at the review or a visit of its own, but for the
      0.07 missed; the HbA1c of type 1 diabetes where a laboratory reports it. Format 9 still.
- [x] Children, pull request 4a (#20): the fracture clinic writes to the GP who referred after each visit, on
      RCH's schedule, until the fracture has healed (`child_letters.py`, `data/child_letters.toml`); a
      letter's REF^I12 names its recipient. Format 10 still.
- [x] Children, pull request 4b (#20): the paediatrician's ADHD letters change the medicine (the maintainer's
      principle of 2026-12-07): dose ladders from the product information, titration to a settled dose, reviews,
      the hand-over of the scripts, the GP's filing notes and diagnosis note, undosed starts at the lowest
      starting dose (`adhd_course.py`, `adhd_letters.py`). Format 10 still; adults byte-identical.
- [x] Children, pull request 4c (#20): the emergency department's summary of every child it sends home,
      straight there, sent by the GP or on the GP's advice, 17 presentations at AIHW's rates; a course it starts
      joins the medicine list with a GP's filing note (`ed_visits.py`, `ed_summaries.py`, `data/ed.toml`).
      Format 10 still; adults unchanged.
- [x] Children, pull request 4d (#20): the ward's discharge summary of a child admitted from the department, nine
      of 4c's presentations at the share not sent home and the febrile infant of 28 days or under; four routes,
      the fourth the infant whose pneumonia is not settling at the GP's review; a course sent home joins the
      medicine list with a filing note, a GP course the ward took over stops on admission (`ward_stays.py`,
      `ward_summaries.py`, `data/ward.toml`). Format 10 still; adults byte-identical.
- [x] Children, pull request 4e (#20): the diabetes clinic. Each child with type 1 diabetes is under a hospital
      clinic (0.79) or a private specialist (0.21); a course of visits (3.4 a year), an HbA1c at each and the ISPAD
      2022 screen with abnormal results at researched rates; a letter after each visit; laboratory reports
      requested by the team and copied to the GP (OBR-28); thyroxine for hypothyroidism joins the medicine list
      with a filing note; intervals by age for TSH, free T4, lipids and ACR, the adult's for the coeliac screen
      (`diabetes_course.py`, `diabetes_reports.py`, `diabetes_letters.py`, `data/diabetes.toml`). Format 10 still;
      an adults-only cohort differs from `main` only where an adult's TSH, free T4, lipid or ACR was collected under
      18 (the child's interval, ruled) and in the manifest, whose LOINC list gains 46128-5 and 2458-8, moving its
      `content_digest`.
- [x] Debt sweep after 4e: the department's route 3 on a stream of its own (#87), the diabetes screen's abnormal
      rates tested and its redraws capped (#91), a child's tests' stream and an adults-only cohort's files guarded
      (#75), dexamfetamine's doses stated in mg (#88, the maintainer's wording of 2026-12-09).
- [x] Second debt sweep (pull request 97): what follows a child's test on a stream of the illness's own (#94),
      `diabetes.toml` checked when it is read (#95), a department stay past midnight held to the day it departs
      (#82), a review of another presentation that sends a child in refused (#86, part).
- [x] A child the GP sent to the department or the ward who is still there on the as-of date keeps the GP's
      visit and referral note, with no summary yet (#96).
- [x] Housekeeping (pull request 99): the six modules over 500 lines split by verbatim moves
      (`sending.py`, `pbs_calibration.py`, four test files), byte-identical files; route 3 takes its draws
      for a reviewed or already-followed note before dropping it, so they no longer move with the as-of date,
      and a referral's GP is tested (#86, part).
- [x] Third debt sweep (pull request 102): no asthma or device review for a birthday the diagnosis came after (#69);
      the larger adrenaline device for the allergy still current at 5; a ward stay spans no clinic visit or
      collection, and its rate is tested (#86); the department's route 3 drops at the as-of date last (#100); a
      medicine the child is already taking is continued, not written twice (#101, ruled 2026-12-11).

- [x] Medicine questions (pull request 106, ruled 2026-12-15 on researched sources): a late review not improving
      switches otitis media to amoxicillin with clavulanic acid and adds azithromycin to pneumonia (#54); the GP's
      ondansetron at half RCH's dose within its pack, the department's capped at 4 mg; cefalexin unchanged; a pump
      under 2 (#68); food anaphylaxis always brings a device, peanut after 2016 0.84 (#59, part).

- [x] The fit of the derived onset curves kept as `cohort/onset_fit.py`, with a test holding the file's curves to
      it (#59, pull request 107); no curve changed. The narration's diagnosis check measured (#104): none of 108
      summaries rejected for a reworded diagnosis.
- [x] Children, pull request 5a (#20, #67): the admission at the diagnosis of type 1 diabetes. Every child with it is
      admitted on the day of diagnosis: straight there, sent by a GP that day or seen days before; ketoacidosis by age
      (Bell 2025) and severity; results on arrival, intensive care, the days in hospital; the GP's note before, the
      ward's discharge summary and the GP's note filing it (`diabetes_admission.py`,
      `diabetes_admission_summary.py`, `[admission]` and `[pump]` of `data/diabetes.toml`). Injections and glucagon
      on going home, the GP's first visit within a week, the HbA1c falling over 6 months, a pump 6 to 12 months later
      (the rulings of 2026-12-16). Format 10 still; adults byte-identical; a child with type 1 diabetes changes.

- [x] User guide to generation, first edition (`docs/user/generation/`): principles and pipeline, population,
      conditions, medicines, pathology, documents, children, identity and messages, sources, rulings,
      limitations.
- [x] Documentation refresh (2026-12-18): README, runbook and the guide's index in step with `main`; a developer
      guide with a code map (`docs/developer/README.md`).

## Decisions owed

- [ ] **(decision)** Atrial fibrillation found by the GP during an adult's history (step F1): the 25 questions of the
      drawn examples (`out/review/adult_af_onset_examples.md`) are ruled and built (2026-12-30, 2027-01-01). Judge the
      calls of the design's "As built: F1"
      (`docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md`), above all the new ones, 23 to 26.
- [ ] **(decision)** Atrial fibrillation found by a hospital (step F2): the calls of the design's "As built: F2", and
      the 14 of `docs/superpowers/specs/2027-01-02-slow-pulse-design.md` with their drawn examples
      (`out/review/adult_slow_pulse_examples.md`). The rate on arrival, the hospital's examples and the slow pulse's
      four steps are ruled.
- [ ] **(decision)** Adult risk factors (`docs/superpowers/specs/2026-12-25-adult-risk-factors-design.md`; its nine
      recommendations accepted 2026-12-25, the smoking one amended). Step S1, smoking, is built, city and remote, with
      advice at some reviews and medicines to stop: judge the examples (`out/review/adult_smoking_examples.md`) and the
      nine open calls in the design's "As built: S1" (the 8% and 17% a year on a medicine are ruled). Next S2 (height,
      weight, BMI, the heart-failure discharge weight) and S3 (alcohol), on ABS tables (its site is offline until 4
      January 2027).
- [ ] **(decision)** What to take from Synthea (`research_notes/Synthea comparison, December 2026/README.md`, 2026-12-25):
      which of its other 12 proposals to plan, and in what order. By the note: a cohort that moves forward in time,
      care due and not given, AU Core FHIR. And whether an Aboriginal or Torres Strait Islander organisation reviews
      `--remote` before it grows.
- [ ] **(decision)** The cause of known kidney disease (#120, part A): judge the redrawn examples
      (`out/review/kidney_cause_examples.md`): whether the ages now read right (median 66; 78 before the cause
      followed age), and the session's calls in making it follow age and sex
      (`docs/superpowers/specs/2026-12-19-kidney-cause-design.md`, "As built: the cause by age and sex").
- [ ] **(decision)** Dialysis by age (#129; built 2026-12-20 on the ruling "Dialysis should depend on age"): judge the
      session's calls (AIHW's treated share of new kidney failure stands for those living with stage 5; the age is the
      patient's today; `2026-12-19-kidney-cause-design.md`, "As built: dialysis by age").
- [ ] **(decision)** Albuminuria with a normal eGFR (#134; `docs/superpowers/specs/2026-12-24-albuminuria-design.md`;
      ruled 2026-12-25, step K1, the city, built that day): judge the drawn examples
      (`out/review/albuminuria_examples.md`) and the session's calls ("As built: K1"), above all call 12 (the ACE
      inhibitor or ARB at the diagnosis, ruled again on 2026-12-25: only at a pressure that allows it, and then in
      0.4; its wording and its calls) and a yearly test that can come two years apart (#146). Step K2, the remote
      community, built 2026-12-25 on ruling 6 and changed 2026-12-26 after its calls were read (a ratio with diabetes
      at 0.54 a year; 0.6 and 0.2 known at the start): judge its examples
      (`out/review/remote_albuminuria_examples.md`) and calls ("As built: K2": 5, the shares known at the start, or
      0.72 for everyone with diabetes, from a sample chosen for kidney disease).
- [ ] **(decision)** Every usual eGFR under 60 when the history begins is on record as kidney disease, in every practice
      (#152; `albuminuria.md`, section 7), where general practice has a term for 16% at stage 3a to 65% at stage 5
      (Kitsos 2019). For a remote practice it stays, as does a raised ratio alone, on record for 38% of the residents
      who have it on the first day and 71% on the last (ruled 2026-12-26); whether the whole cohort should leave some
      unrecorded is not ruled.
- [ ] **(decision)** Chronic conditions come together too rarely (#148; research in
      `research_notes/Open issues, November 2026/comorbidity.md`): with diabetes, high blood pressure is less
      likely than without (26% of people with diabetes have it on record, 61% to 67% in practice), because of the
      redraw for `--chronic-share` and missing links. A design first: how patients are selected, which links and
      factors, and what to check against. Includes #124.
- [ ] **(decision)** IgA nephropathy found in an adult (#120, step D1; built 2026-12-27): judge the remaining calls
      in the design's "As built: D1" (three questions on the drawn examples were ruled that day).
- [ ] **(decision)** ANCA-associated vasculitis found in an adult (#120, step D2; built 2026-12-27): judge the calls
      in the design's "As built: D2" and the examples in `out/review/glomerular_anca_examples.md`. Left out: #159.
- [ ] **(decision)** A remote practice, step R1 (#120; built 2026-12-20): judge the session's calls (origin by
      community, the share of those who stated a status, one set of ages, the residents' sex shares, the clinic's
      name; the design's "As built: R1") and a drawn cohort (`--remote Aurukun`).
- [ ] **(decision)** A remote practice, step R2 (#120; built 2026-12-22 on the rulings of that day): judge the
      session's calls (the design's "As built: R2"). The drawn patients were approved on 2026-12-23.
      Not in it: a remote rate of new kidney disease, kidneys that fail faster, and the albumin of those who
      already have kidney disease (#134; the albumin of the others is step K2, built 2026-12-25). An evidence-based
      share for opioids in back pain, when one is published.
- [ ] **(decision)** A remote practice, step R3, acute post-streptococcal glomerulonephritis (#120; ruled
      2026-12-23, built 2026-12-23 and 24: skin sores, a case, the household, the adult who had it;
      `docs/superpowers/specs/2026-12-23-apsgn-design.md`): judge the session's calls (the four "As built"
      sections) and the drawn examples (`out/review/remote_household_examples.md`,
      `out/review/remote_apsgn_adult_examples.md`, with kidney disease and referral by KDIGO: is an "uncertain
      cause" none of diabetes, high blood pressure and heart failure?); the injection for a child's
      sores: 9 in 10 as accepted, or the 7 in 10 of an audit; whether the share sent to hospital in New South
      Wales, the Territory's 0.92, should be all, as the illness is not notifiable there. ReportTriage has no
      concept for C3, C4, ASOT or anti-DNase B yet.
- [ ] **(decision)** The judgements of `data/child_conditions.toml` (2b, first half), each marked there:
      onset shapes, remission, adrenaline device shares, steroid shares, reactions, review rates, flares
      a year, the asthma regimen shares for 6-11, and the note wording. And eczema at 15-17: HealthNuts'
      figures with the judged remission leave about 13% current against the ABS survey's 3%.
- [ ] **(decision)** The ICD-11 entities of eczema, allergic rhinitis, food hypersensitivity, ADHD and type 1
      diabetes were read from Wikidata, not WHO's API: to be confirmed against WHO's.
- [ ] **(decision)** Type 1 diabetes, severe asthma and influenza for children at risk, judgements in
      `child_conditions.toml` and `immunisation.toml`: the prevalence by age band and the onset from 6 months, the pump
      share from 5, the GP's 0.5 reviews a year, a pump filled from cartridges (no vial item was read), the 0.2 of
      asthma that is severe, the influenza uptake of 0.4 and 0.6 a season and the brands at 5 to 17, the directions and
      the note wording; whether montelukast added to an inhaled steroid carries its PBS item (8627C), which is
      restricted to a single preventer. Ruled on 2026-12-16 and built with 5a: the GP's first note for type 1 diabetes
      is 2 to 7 days after discharge and says "(started in hospital)" (#67), and a child drawn for a pump starts it 6 to
      12 months after diagnosis. 5a's examples were judged on 2026-12-16 ("appear realistic"; intensive care by RCH's
      rule "matches reality where available").
- [ ] **(decision)** ADHD and mood, judgements in `child_conditions.toml`: the 0.75 and 0.4 treated, the
      stopping after 5 years (at the rate of the first 5), the GP's share of ADHD scripts, forms, review rates,
      note wording; no boy diagnosed after 12 (the fit's output).
- [x] **(decision)** The letters of 4b, 4c and 4d: the maintainer judged their examples on 2026-12-11, "The example
      documents appeared realistic"; the values and wording shown stand.
- [x] **(decision)** A per-kg ceiling on the ADHD stimulants (4b): ruled 2026-12-08, the adult dose as the
      ceiling of a dose by weight, and one by weight under it. Built from NSW Health (November 2026):
      methylphenidate 2, lisdexamfetamine 1, dexamfetamine 0.75 mg/kg a day, read as a ceiling ("for the
      purpose of our synthetic health data generation, probably yes"); dexamfetamine stays capped at 20 mg
      ("not at this stage").
- [x] **(decision)** Ruled on 2026-12-11: a head injury has no age floor, the febrile infant's `days` take in day 90,
      a febrile urinary infection keeps its cefalexin (#84), and an early ADHD stop stays as drawn (#80).
- [x] **(decision)** Asthma's follow-up (#84), ruled 2026-12-12 and built: within 3 days after the department for a
      child sent home on prednisolone, else within a week; the ward's severe attack the next day. ReportTriage's check
      ran on `main` after pull request 102 on 2026-12-12: every message read, none rejected (HANDOVER,
      "ReportTriage").
- [x] **(decision)** The diabetes clinic (4e): the maintainer judged its examples on 2026-12-09, "examples
      look realistic"; the values and wording shown stand. ReportTriage's worker ran on the child-heavy cohort
      (2026-12-12); it reads no letters, so there is no check of them to run.
- [x] **(decided 2026-12-16)** An adult's food anaphylaxis brings a 300 microgram adrenaline device (#105); the
      diabetes letter keeps ISPAD's cut-offs for the ACR and LDL, whatever the laboratory's flag (#90). Built.
- [x] **(decided 2026-12-17)** Albuminuria is staged by the handbook's 5th edition: A2 from 3.0 mg/mmol, A3 above
      30, for both sexes (#116). Built.
- [ ] **(decision)** HDL is drawn with no floor in the diabetes screen (#92): the floor is a clinical value.
- [ ] **(decision)** A subclinical TSH is drawn between `low` 5.5 and `high` 15 mIU/L (`[abnormal.thyroid]` of
      `diabetes.toml`), but the interval's upper limit is 5.8 to 7.3 before 14 years, so the low end is drawn again
      until the laboratory flags it (about 7% of draws at 5 to 9, a third under 1 year): the curve drawn for a
      young child is not the one the file states. A `low` by age, a higher one, or as it is. Found by #95's checks.
- [ ] **(decision)** Chronic kidney disease found during the history: ruled on 2026-12-17 and 18 and built, its
      examples judged on 2026-12-18. Owed: the days marked as judgements in `[onset.ckd]` (the guide's chapter 10,
      "Decisions owed").

- [ ] **(decision)** The judgements of `data/acute.toml` (children's acute illnesses, #20), each marked there:
      the acute share of visits, presentation weights, treatment, review and attendance shares, safety net, the
      age for capsules, the infant fever rule (#54's dose questions were ruled on 2026-12-15).
- [x] **(decided 2026-12-07)** The fracture clinic's letters (4a): a letter after each visit, discharge after
      healing; the streams of letters may come in any order. On the examples, the same day: "Very good -
      matches my own experience" (the ankle discharged at 4 weeks, its return to sport over 2 weeks, the
      wording).
- [x] **(decided 2026-12-06)** A child's tests, the maintainer's seven answers, built: a blood result at an
      alert limit is stated and not acted on, and a consolidation starts an antibiotic even at a review that
      finds the child better (both as built); a buckle fracture follows the age; a result that changes no
      management is told by telephone; limb injuries from 2 years, and the carer's account until 5; the
      requester of a test is the GP who sent it (#73, database format 10). On the examples, the same day: the
      telephone note's wording is realistic; a negative culture does not stop the antibiotic; tablets are
      preferred to a liquid from 50 kg (built, with the combination's tablet); a review not settling goes by its
      timing, and an infant under 12 months whose pneumonia is not settling on its antibiotic is sent to
      hospital (built); the wrist weights by age are confirmed; most results that change nothing are never told,
      about 1 in 20 by telephone (built). And the shares of a child's tests and the wording of its notes and
      reports are confirmed as they stand ("no change"; "resemble well what I often see in real life"): shown as
      tables and as examples drawn into `out/review/` (not committed). Not shown, so still owed: a neutrophil
      count above 30 in about 1 in 25 children with consolidation.
- [x] **(decided 2026-12-02)** A person with only one name can be a parent, and the one name is then the
      child's family name; built, so a child has the same parent with and without identity noise (#47).
      Where only one of a parent's names is known, the stand-in is "son of" or "daughter of" that name:
      not needed yet, every one-name person of a cohort truly has one name.
- [x] **(decided 2026-12-01)** The WHO growth standard tables (`data/growth_who.csv`) may be distributed
      with this repository: the maintainer clarified this use with WHO for an earlier project (GNUmed), and
      WHO's concern was with reproductions in print (#20).

## Housekeeping

- [ ] Keep `docs/user/generation/`, the runbook and the developer guide's code map in step with each pull
      request that changes a cohort, a module or a ruling (the developer guide's table, "Which documents a change
      updates").

- [ ] Split a module before it passes 500 lines, by a verbatim move, test count unchanged: none is over;
      `cohort/calibrate.py` (498), `cohort/reports.py` (490), `cohort/analytes.py` (485), `cohort/export.py` (480) and
      seven test files (486 to 500) are closest.

## The record (#20)

- [ ] Gender and preferred name, next of kin.
- [x] Type 2 diabetes found during the history, with its notes, tests and remission (2026-12-17).
- [x] Chronic kidney disease found during the history: the repeats of a first low eGFR, the diagnosis by the
      handbook's 5th edition, its tests, notes and medicine changes (2026-12-18).
- [x] Atrial fibrillation found by the GP during the history (step F1): the age at onset from yearly rates, the visit
      with its ECG, tests with a coagulation profile, both risk scores, the anticoagulant, a medicine for the rate,
      the pain management review after an NSAID it stops, the echocardiogram and the review (2026-12-30); warfarin's
      first weeks, and only clear abnormalities repeated (2027-01-01).
- [ ] Atrial fibrillation found by a hospital (step F2;
      `docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md`) and what the GP does about a slow
      pulse: built on 2027-01-02 but for the remoteness area of each suburb (Task 8 of its plan; the ABS's site is
      offline until 4 January 2027). Not merged before that.
- [ ] After F2: F3, reversal with its transoesophageal echocardiogram, paroxysmal atrial fibrillation and the
      cardiologist; a second medicine for a rate that stays fast ("not unusual", ruled 2026-12-29). What F1 leaves out,
      and older faults it showed: #165.
- [ ] A kidney function extrapolated below 0 bars every medicine: about 1 adult in 1,000 takes none (#166).
- [ ] A review after an acute kidney injury can name an eGFR of 70 as possible kidney disease: 1 in 20,000 adults
      (#167).
- [ ] GP visits, notes and routine collections can fall inside an adult's hospital stay (#173).
- [ ] The age at onset from yearly rates for the other fifteen conditions, in a step of its own (ruled 2026-12-29).
- [ ] The other conditions that never begin during the history (heart failure, then IHD: the maintainer, 2026-12-16),
      with a consultation and note of their own. For heart failure (ruled 2026-12-29): an echocardiogram is repeated
      within 24 months where it is needed, as at a decompensation without an obvious reason.
- [ ] Anticoagulation in atrial fibrillation ignores stroke risk, but for the patients the GP finds, and no patient
      has a stroke or TIA to score (#160). A beta blocker the PBS keeps for heart failure is given without it, with a
      PBS item (#161). Atrial fibrillation has one prevalence from 45 to 64, and a remote community the national one
      (#162).
- [ ] After a new chronic kidney disease: a statin, an SGLT2 inhibitor and the ACE inhibitor or ARB that waits for a
      uACR (#121). An ACE inhibitor or ARB started in hospital does not start low, and no adult dose is titrated
      (#123). One planned for later stops one being started at the diagnosis (#143). An SGLT2 inhibitor started for
      kidney disease has the general PBS items (#144).
- [ ] A yearly test can come two years apart: a routine collection a little early skips it, and a repeat at three
      months counts as the yearly one (#146; a judgement on how a yearly test is scheduled).
- [ ] After type 2 diabetes: a statin or blood pressure medicine after the diagnosis, one medicine at a time (#113);
      HbA1c screening of people at risk, with a fasting glucose or a glucose tolerance test where HbA1c is unsuitable,
      and a relapse after remission (#114).
- [ ] The diseases that lead to kidney failure (the maintainer, 2026-12-18): the types of glomerulonephritis, and
      above all acute post-streptococcal glomerulonephritis in Aboriginal and Torres Strait Islander communities; a
      cause on the kidney disease row, an active urine, the referral and biopsy (#120). Ruled on 2026-12-19
      (`docs/superpowers/specs/2026-12-18-kidney-causes-design.md`): five parts and a remote practice as an option,
      each with a design of its own. Built: the named cause of advanced kidney disease (part A1, 2026-12-19), the
      medicines of lupus nephritis (A2), the cause by age and sex, dialysis by age (#129) and the remote practice's
      place and people (`--remote`, step R1), all 2026-12-20, and its commonest long-term diseases (R2, 2026-12-22).
      APSGN in the remote practice (R3), 2026-12-24. Albuminuria with a normal eGFR in the city and in the remote
      community (#134, steps K1 and K2), 2026-12-25. One found in an adult (D), with the results of a glomerular
      disease (B), designed and ruled 2026-12-27: D1, IgA nephropathy, and D2, ANCA-associated vasculitis, built that
      day.
      Later: a remote clinic as a whole, which the maintainer wants for modelling scenarios.
- [ ] No patient has a kidney transplant: half of the non-Indigenous people living with kidney failure have one
      (#127).
- [ ] The cohort's dialysis patients are still older than ANZDATA's: a median of 69 years against about 65 (77 before
      dialysis followed age), and 30% under 65 against 49%. Few of the cohort's patients at stage 5 are under 65: the
      eGFR category does not depend on age (#129).
- [ ] Kidney disease is tied to hypertension too loosely: 52% of patients with it have hypertension, 80% in general
      practice (#124).
- [ ] Dose changes (needed for the cardiologist's up-titration advice).
- [ ] An allergy that conflicts with a prescription, to test a reader's allergy check.

## Children (#20)

The design is `docs/superpowers/specs/2026-11-30-paediatric-records-design.md`; pull requests 1, 2a, 2b, 3,
4a, 4b, 4c, 4d and 4e are done (their own designs: `2026-12-06-paediatric-reports-design.md`,
`2026-12-07-fracture-clinic-letters-design.md`, `2026-12-07-adhd-paediatrician-letters-design.md`,
`2026-12-08-emergency-department-summaries-design.md`, `2026-12-08-children-admissions-design.md`,
`2026-12-09-diabetes-care-letters-design.md`).

- [x] Pull request 4, the diabetes clinic's letters with their HbA1c (4e).
- [x] Pull request 5a, the admission at diagnosis of type 1 diabetes: researched
      (`research_notes/Children, November 2026/diabetes_admission.md`), designed
      (`docs/superpowers/specs/2026-12-15-diabetes-admission-design.md`), approved on 2026-12-16 by four rulings and
      built: the stay (route, ketoacidosis by age and severity, results, intensive care, days), the GP's note before,
      the discharge summary and its filing note; injections on going home and a pump 6 to 12 months later; the GP's
      first visit within a week of discharge (#67); the clinic's HbA1c falling from the value at diagnosis; glucagon on
      the medicine list.
- [x] 5a's examples judged by the maintainer on 2026-12-16 (`out/review/diabetes_admission_examples.md`): they "appear
      realistic".
- [x] A fracture clinic's or a paediatrician's visit, a collection or an X-ray keeps off the days of the admission at
      diagnosis (#108).
- [ ] A remote hospital without intensive care (the child managed in its emergency department until stabilised) waits
      on remoteness, of which the cohort has only the place and people of `--remote`.
- [ ] After 4e, the diabetes clinic: the GP route (a GP with a special interest managing the diabetes; rare,
      left for later by the maintainer, 2026-12-09); the shares by state and remoteness (the cohort has no
      remoteness); after 5a, later admissions for ketoacidosis or severe hypoglycaemia, a transfer between
      hospitals, and the laboratory tests a GP orders before a delayed referral; a route that changes (a
      teenager who stops attending, the hand-over to adult services at 18); coeliac disease as a condition, with
      the gastroenterologist's letter and a gluten-free diet; a thyroid recheck after thyroxine starts; an ACE
      inhibitor or statin after a persistent raised ACR or LDL; the GP's own diabetes review reading the letters.
- [ ] After 4c, the emergency department: the GP visit a summary asks for, a GP's note that reads the summary,
      the department's results in the feed, the fracture clinic's letters after a fracture seen there,
      poisoning, foreign bodies, burns, dislocations and mental health, and a dropped visit moved rather than
      lost. After 4a: a GP's note that reads a fracture clinic letter, a child who does not attend, a fracture
      that loses position.
- [ ] After 4d, the ward: injuries, fractures, head injury observed overnight and abdominal pain admitted;
      transfer, intensive care and readmission; the GP visit or test a summary asks for; the ward's results in the
      feed.
- [ ] After 4b, the paediatrician's letters: a switch from one ADHD medicine to another or a second one added
      (guanfacine, clonidine), a dose lowered or a side effect that forces a change, blood pressure and pulse
      as numbers (needs a model by age), and the GP's referral letter.
- [ ] A child's other tests: throat swab, stool culture, blood glucose, and blood tests for another reason (iron
      deficiency; thyroid and coeliac outside the diabetes screen), with intervals by age for their analytes
      (#72); a missed result found later; the second review a not-settling review asks for; a history in the
      carer's words for more than the urinary infection.
- [ ] Type 2 diabetes in very obese children from 10, more among Aboriginal and Torres Strait Islander
      children, with its HbA1c (the maintainer, 2026-12-06: rare, and increasing; not researched).

## Representativeness and course of illness (#27)

- [ ] Follow more specialist advice: up-titration, stopping on advice, a reply letter, a potassium rise on a
      new ACE inhibitor that prompts a recheck. Apply the maintainer's principle of 2026-12-07 (a letter
      changes the treatment, a GP's note records it, an undosed medicine starts at the lowest starting dose)
      to an adult's letters, as built for children's ADHD (4b).
- [ ] Heart failure decompensation carries sodium, potassium and weight into later results, not only creatinine.
- [ ] A positive culture or a melanoma changes the record (antibiotic course, new condition, wider excision).
- [ ] Further conditions beyond record and note: spirometry, bone densitometry, letters, admissions (COPD
      exacerbation, myocardial infarction), severity.
- [ ] More document types: MRI, mammography, cytology; letters from psychiatry, respiratory, orthopaedics.
- [ ] More than one admission per patient; calibrated admission rates and lengths of stay.
- [ ] Names drawn by how common they are and matched in origin (the census table has shares by origin;
      an Australian surname list was not found); DVA cards (file number format unverified).
- [ ] Indigenous status in PID-10; a late result after a death.
- [ ] Type 1 diabetes in adults and their basal-bolus insulin; weight and hypoglycaemia that respond to
      medicines.

## Calibration gaps (need data, not code)

- [x] LDL below 2.0 in diabetes was twice NHMS's share: the target counted people who had not fasted (#133, 2026-12-23).
- [ ] Lipids outside diabetes not checked against NHMS.
- [ ] eGFR falls by a mean of 2.5 a year in chronic kidney disease, a value in `physiology.py` with no source;
      published figures for stage 3 are near 1 (#117).
- [ ] Treatment shares are 2025 estimates; weakest listed in cohort.md, "Treatment in 2025".
