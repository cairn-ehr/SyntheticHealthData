# 11. Limitations

[Back to the guide](README.md)

What the generator does not do yet, and where its data is known to differ from reality. Before
drawing conclusions from a cohort, check whether your question touches one of these. The complete,
current list for developers is "What it does not do yet" in [docs/cohort.md](../../cohort.md#what-it-does-not-do-yet);
the work planned to close the gaps is in [docs/ROADMAP.md](../../ROADMAP.md).

## By design

These are deliberate, and are not expected to change:

- **No priority bands.** How urgent a report is, is a clinician's judgement, written independently
  of the generator.
- **Not for clinical use.** The clinical wording is conservative and illustrative.
- **Synthetic identifiers are valid in form**, so one can by chance be a real person's. Keep the
  synthetic markers with the data and never mix it with real patient data.
- **The cohort is richer in disease than the population**: by default 80% of adults are drawn
  until they have a chronic condition, as a practice's patients mostly do (`--chronic-share`).

## Calibration gaps

Where the cohort's numbers are known to be weak or to differ from Australian figures:

- **Treatment shares are estimates for 2025, not measurements.** The weakest are untreated
  hypertension, statins in high cholesterol, beta blockers in hypertension, SGLT2 inhibitors in
  CKD, every class in ischaemic heart disease, the COPD inhaler mix, and antidepressants in anxiety.
- **An LDL below 1.2 mmol/L without a statin is a little too common in diabetes** (8% of those on
  none, about one in six under 45), and total cholesterol below 4.0 a little too rare (43% against
  the survey's 48%) ([chapter 5](05-pathology.md#diabetes)).
- **Lipids outside diabetes are not checked against NHMS**: lipids are tested only in patients
  with diabetes, dyslipidaemia or a statin, and total cholesterol does not differ by sex as it
  does in the survey.
- **AF prevalence is modelled**, not measured, and some comorbidity multipliers are illustrative
  (CKD, AF, heart failure).
- **Most effect sizes, monitoring intervals, admission rates and lengths of stay are illustrative**,
  not calibrated.
- **Laboratories** per practice and their market shares rest on weak sources.
- **Aboriginal and Torres Strait Islander status** uses 2021 shares, not carried forward to 2025;
  among children it follows the parent's, so too few children are Aboriginal or Torres Strait
  Islander (2.9% against 6.5–7.0%).
- **Names** are not Australia's mix: a rare name is as likely as a common one, surnames are from
  the United States census, given names from South Australia, and the two are not matched in
  origin. No name has an accent or is in another script.
- **Records are more complete than real ones**: nearly every hypertensive patient has a blood
  pressure in the last year (85% in MedicineInsight), and nearly every child is linked to a parent
  in the cohort.
- **Children's immunisation coverage at 12 months** runs about two points above the register's.
- **A dose is not adjusted to the patient**: strength shares are right for the cohort, but a patient
  whose age, weight and creatinine call for apixaban 2.5 mg is not given it for that reason. Only an
  anticoagulant started for an AF found during the history has the label's dose.

## Not modelled yet

### Adults

- **Height, weight, BMI and alcohol** are not drawn for adults (a heart-failure discharge summary has a
  weight). Of **smoking**: nobody starts or stops during the history; nicotine replacement bought
  without a prescription, which is most of it, is not on record; an ex-smoker has no course of a
  medicine; only the yearly review states it; and an Aboriginal or Torres Strait Islander adult of an
  ordinary cohort has the national shares, although smoking is commoner.
- **Type 1 diabetes in adults**, basal-bolus insulin, and weight and hypoglycaemia that respond to
  medicines.
- **Conditions that begin during the history** for heart failure and ischaemic heart disease; a
  consultation or note for a new diagnosis of any condition but type 2 diabetes, chronic kidney
  disease and AF; no other adult condition resolves. The age at which a condition began follows
  yearly rates only for AF.
- **Around a new AF** (issue 20): only what a GP finds is there, about 9% of all with AF. One that a
  hospital finds, one with a rate over 110, and AF that comes and goes, with a Holter and a
  cardiologist, are to come; those patients, and those under 65 with symptoms, have had it since
  before the history. Nobody gets a second medicine for the rate, a change of dose, or a second look
  at an anticoagulant not started. The pain management review after a stopped NSAID starts no
  paracetamol where the record starts one later. The anticoagulant is chosen among those the kidneys
  allow at the end of the history as well as at its start. An INR collected the day warfarin starts
  already reads about 2.5. Where an EUC is asked for in a patient whose kidney disease is known, a
  result that is usual for them is still outside its interval and is asked for again at six weeks
  (12 of the 40 who have it). A patient who already takes a beta blocker and has a rate under 90
  reads "no medicine for the rate" at the diagnosis and "rate controlled" at the review. After a
  fast rate, "rate controlled" can stand beside a pulse of 100 to 109 (none of 355). Diltiazem
  lowers no blood pressure. The review does not quote a finding such as severe aortic stenosis of an
  echocardiogram already on file, and in heart failure a second one can follow within days. Two
  notes can fall on one day, with two pressures. The new patients are too few under 65 and from 85
  against Australian general practice (issue 162). Nobody has a stroke, a TIA or dementia to weigh,
  or an antiplatelet that goes on after a stent; a remote community has the city's rates.
- **Around a new chronic kidney disease** (issue 121): no statin follows it, no ACE inhibitor or ARB
  once a uACR requested at the diagnosis comes back raised or at a later visit where none started at
  the diagnosis. Its urine never shows casts, and shows blood only in the adults of a remote community
  who had post-streptococcal glomerulonephritis as a child. Kidney disease found by the urine albumin
  is referred only for a ratio that stays above 70 mg/mmol. Of adults with high blood pressure and
  no diabetes 0.15 have a yearly uACR and the others never one, and a yearly test can come two years
  apart (issue 146). Over half of the patients whose eGFR crosses 60 are diagnosed before the
  history ends, so fewer adults have kidney disease with an eGFR below 60 on record than its
  measured prevalence (accepted on 2026-12-18). An ACE inhibitor or ARB started in hospital is not
  started low, and no adult dose is titrated (issue 123).
- **The named cause of advanced kidney disease** (issue 120) is a line of the problem list, in the
  nephrologist's letter and on the ultrasound, with the medicines of lupus nephritis, and nothing
  more yet: no red cells or casts in the urine, no C3 or ANCA. A patient who already took an SGLT2
  inhibitor keeps it whatever the cause. It follows age and sex, but the patients are still older
  than a registry's (median 66): few young patients have advanced kidney disease to carry a cause,
  the cohort's dialysis patients are still older than a registry's, though dialysis follows age
  (issue 129) and nobody has a kidney transplant (issue 127). The ages by cause off dialysis are
  measured from one clinic's chart, the ages of each glomerular disease are a United States
  registry's, and reflux nephropathy has no age. Nobody with an eGFR of 30 or more has a cause,
  but for the IgA nephropathy found during the history. The clinic's shares are one state's, and the
  registry's are of people starting dialysis.
- **ANCA-associated vasculitis found during the history** (issue 120, step D2; issue 159) has about
  0.7 of the cases that the rate gives, as it is never drawn beside other kidney disease, an admission
  or diabetes found in the history, which the old have most. Nobody stays on dialysis, dies of it or
  relapses, and no kidney failure goes on record, though a quarter begin with an eGFR under 15. The
  creatinine steps up in a day: a routine collection of the weeks before shows the patient's own. The
  uACR stays the patient's own. A medicine taken already is withheld or stopped only if it is of a
  class [chapter 4](04-medicines.md#medicines-of-anca-associated-vasculitis) names: an anticoagulant
  stays. Everyone has rituximab, nobody cyclophosphamide or plasma exchange, and the treatment moves
  no result. With identity noise the hospital has no registration of the patient, so the summary
  names them as the practice does. A visit to the practice or a routine collection can fall in the
  stay, as in every adult admission. What else is left is issue 159.
- **IgA nephropathy and ANCA-associated vasculitis** (issue 120, steps D1 and D2) are the only
  glomerular diseases found during the history: lupus nephritis, membranous nephropathy and the others
  are not planned. Of IgA nephropathy about 0.85 of the cases that the rate gives are there, as it is
  never drawn beside other kidney disease or an admission. Few of its patients begin with an eGFR under
  60 (5%; about a third by a European cohort's mean of 73 and SD of 30), since nobody has a low result
  that was passed over. Its high blood pressure is not on the problem list, and has no note before the
  first visit. Its treatment does not act on the disease: prednisolone lowers no uACR and raises no
  glucose, which an adult's tests do not have, and trimethoprim moves neither creatinine nor potassium.
  The letters ask for a uACR every 3 months; the practice does one a year, as in all kidney disease
  (issue 146). The lesions of the Oxford score are drawn one by one, whatever the eGFR. The yearly
  review has no plan line for the disease or for prednisolone. Nobody has a flare, a second bleed or a
  biopsy that goes wrong.
- **Around a new type 2 diabetes**: an HbA1c is measured only in people with diabetes or about to be
  diagnosed, so its presence gives the diagnosis away (issue 114); no statin or blood pressure
  medicine is started at the diagnosis (issue 113); no diagnosis by glucose or in hospital, and no
  relapse after remission.
- **Dose changes**: a medicine's dose never changes (but where the record's own beta blocker
  replaces one started for a new AF), so a cardiologist's advice to up-titrate is not acted on; no
  medicine is stopped on advice; no letter answers the GP.
- **An allergy that conflicts with a prescription**, to test a reader's allergy check.
- **At most one admission per patient, from three causes**; no COPD exacerbation or heart attack.
  A heart failure decompensation leaves only its creatinine in later results.
- **The further conditions have little beyond the record and the review note**: no spirometry or
  bone densitometry, no letters, no admissions, no severity, no joint replacements; depression and
  anxiety have no episodes.
- **Few document types**: no MRI, mammography, cytology or bone densitometry; letters only for CKD,
  heart failure and poorly controlled diabetes.
- **Microbiology and histopathology are text only**, and a positive culture or a melanoma changes
  nothing else in the record (no antibiotic course, new condition or wider excision).
- **Stage 5 kidney disease goes on record promptly** (the working day after the confirming result),
  more promptly than most practices; nobody starts dialysis or is referred for it.
- **DVA cards**, Indigenous status in message headers (PID-10), and a late result after a death.
- **Over-the-counter medicines** are not in the record.

### Children

- **Of type 1 diabetes**: insulin doses, pump consumables, a glucose monitoring device. **As built
  for the admission at diagnosis** (5a): every child is admitted and none transferred; no cerebral
  injury or death; the hospital's results are in the summary, not in the feed; a GP who did not
  refer orders no test; ketoacidosis is no likelier after a delayed referral; no remote hospital
  without intensive care, where the child is managed in the emergency department until stabilised.
  **As built for the diabetes clinic** (4e): no GP-managed route and no change of route, national
  shares only, no later admission for ketoacidosis or hypoglycaemia, no coeliac disease as a
  condition (a positive serology is only referred), no thyroid recheck after thyroxine starts, and a
  raised ACR or LDL only repeated, its repeat drawn afresh. **Of severe asthma**: treatment levels 4
  and 5, more flares than other asthma, a severity that changes. **Of immunisation for children at
  risk**: the unfunded pneumococcal dose, influenza seasons before 2019, and the program's own
  brands for ages 5 to 17.
- **As built for a child's tests** (part 3): no throat swab, stool culture or blood glucose, and
  no blood test for another reason (iron deficiency; thyroid and coeliac only on the diabetes
  screen); intervals by age only for the full blood count, sodium, potassium, urea, creatinine and
  the diabetes screen's TSH, free T4, lipids and ACR (issue 72); the same mix of urinary
  infections and limb injuries for boys and girls; blood collected the next working morning; a
  result that needs action answered in person, never by telephone, and a missed result never found
  later; a blood result at an alert limit stated but not acted on (accepted by the maintainer,
  2026-12-06); no *Enterococcus*; no planted finding in a child's film; no comment line on a
  report; a history in the carer's words only for a urinary infection; no type 2 diabetes in
  children.
- **Letters.** The fracture clinic writes (4a), but no GP's note reads its letters, every
  referred child attends, and no fracture loses its position. The paediatrician writes about ADHD
  (4b), and the GP's list follows; no adult's letter yet changes the treatment beyond `advice.py`.
- **As built for the emergency department** (4c): no injury is drawn as non-accidental and no
  summary raises the question, though a head injury is drawn at any age; the GP visit a summary asks
  for is not drawn, and no GP's note reads the summary; the department's results are not in the
  feed; a fracture seen there brings no fracture clinic letters; no poisoning, foreign body, burn,
  dislocation or mental health presentation; a visit that falls in the GP's care is dropped, not
  moved, so the rate falls 6 to 7% short; the visits on the GP's advice come on top of the rate, so
  bronchiolitis, croup, asthma and pneumonia come about half as often again as their weights say.
- **As built for the ward** (4d): medical admissions only, with no injury, fracture, head injury
  or abdominal pain admitted; no transfer, intensive care, death or readmission; the GP visit or
  test a summary asks for is not drawn, and the ward's results are not in the feed; a stay that
  would cross the GP's care, a department visit, another stay or the as-of date is dropped, not
  moved, so routes 1 and 2 keep about 0.82 of the rate; the GP's advice leads to fewer admissions
  than its share says, as a note a 4c visit already follows is skipped; the infant whose
  pneumonia is not settling at the GP's review is rare, none in 20,000 patients at seed 3.
- **Other reasons to see the GP**: check-ups, contraception, administrative visits.
- **As built for ADHD and mood**: no second ADHD medicine, no switch of medicine, no dose
  lowered, blood pressure and pulse in words only, no psychologist's letter, no anxiety or
  depression before 15, no remission.
- **As built for the other conditions**: no medicine for allergic rhinitis, no sesame or other food
  allergy, no penicillin allergy label, no allergist's challenge or ED visit for anaphylaxis.
- **As built for acute illness**: no otitis externa, no delayed script, no Aboriginal and Torres
  Strait Islander otitis media regimen, no ondansetron under 8 kg; the season changes the mix of
  presentations, not their rate; the second review a note asks for is never drawn; only a late
  review of otitis media or pneumonia changes a medicine that is not working (issue 54), the other
  notes only saying to consider it; and an infant sent to hospital has no letter from it.
- **Immunisation**: no catch-up schedules (a partly immunised child keeps the schedule's dose
  numbers), no birth-cohort catch-up programs, no infant RSV immunisation (nirsevimab, a state
  program), the 2008 schedule for anyone born earlier, no influenza seasons before 2019.
- **By decision**: no child dies or is linked to a parent who died; no twins among children; one
  parent linked, never two; a child's gender is their sex; identity noise does not reach a child;
  a patient is a child or an adult for the whole history, by their age on the cohort's date.
- **A remote practice (`--remote`) is not yet a remote clinic.** Its patients live in the community
  and have its residents' status, origin and ages, and the Aboriginal and Torres Strait Islander
  adults among them the community's rates of diabetes, high blood pressure, kidney disease and back
  pain; the children have skin sores and post-streptococcal glomerulonephritis, for which only
  brothers and sisters who are patients are examined. An adult who had it as a child has a raised
  urine albumin more often, and kidney disease on record once it lasts; past 39 how often is not
  known from a study, and the nephrologist they are referred to orders no serology or biopsy.
  Its other adults have as much albumin in the urine as remote surveys find, and those without
  diabetes or kidney disease the urine test in about one year in four; those with diabetes have it
  in about one year in two, as remote services record it. Every eGFR usually under 60 when the
  history begins is on record as kidney disease, as in a city, where general practice has a term for
  16% to 65% by stage; and how often a remote clinic records a raised ratio alone is not known. Both
  stay for a remote practice (ruled 2026-12-26); the first, for every practice, is issue 152.
  Everything else occurs at national rates, new kidney disease by the eGFR included, and the other
  diseases of remote communities (rheumatic heart disease, scabies) are absent. Kidneys fail no
  faster than elsewhere, and those who already have kidney disease have less albumin in the urine
  than remote clinics measure. The record reads as a city general practice's: no remote area nurse
  or Aboriginal health practitioner, no supply without a prescription, no retrieval, the state's one
  synthetic hospital. Later parts change this (issue 120).

## Questions the cohort cannot answer well

Given the above, be cautious about using a cohort to estimate:

- the incidence of any condition, or the rate of hospital admission;
- medicine persistence or switching, beyond the stated shares;
- the distribution of names or of Aboriginal and Torres Strait Islander status;
- anything about lipid control outside diabetes;
- how often children are tested or what their tests find (the shares are judgements built on
  hospital studies), or anything about children's letters or hospital care.

The cohort is built to test software that reads general-practice records and incoming reports:
that the software reads every message, links it to the right person, weighs the record, and
notices what a clinician would notice. It is not a substitute for real-world epidemiological data.
