# A glomerular disease found in an adult (part D)

Status: **ruled on 2026-12-27** ("Ruled", below). **Both steps are built** that day: "As built: D1" and "As
built: D2", below. Issue 120: part D of
`2026-12-18-kidney-causes-design.md`, with the tests of part B it needs.

## Intent

An adult's urine turns the colour of cola two days into a sore throat; another's routine test shows blood and protein;
a third, at 70, has been tired for weeks and the creatinine has trebled. The first two have IgA nephropathy, the third
ANCA-associated vasculitis. A reader of results never meets any of them in a cohort: no adult's urine has dysmorphic
red cells or casts, no ANCA is ever positive, and no nephrologist's letter reports a biopsy. The maintainer asked for
the diseases that lead to kidney failure (2026-12-18), so that ReportTriage has them to read.

## Ruled already

- **Published rates, and a multiplier on the command line** (2026-12-27: "Published rates, plus a multiplier on the
  command line is a good idea, we go for that").
- A glomerular disease with an eGFR of 60 or more comes in with this part, for these patients only (2026-12-19).
- An immunosuppressive medicine that is prescribed is on the medicine list, rituximab too, though a hospital gives it;
  prophylaxis and bone protection go with it (2026-12-19).
- An ACE inhibitor or ARB a GP starts in a history starts at its lowest strength (2026-12-18).
- Kidney disease is documented by KDIGO (2026-12-24).

## What the sources give

The research is `research_notes/Open issues, November 2026/kidney_causes_glomerular.md`, with a section added for this
design; the medicines are in `kidney_causes_immunosuppression.md`.

| | IgA nephropathy | ANCA-associated vasculitis with kidney disease |
|---|---|---|
| New a year, per 100,000 | 1.41, Queensland adults 2002 to 2011; 4.3, Victoria 1995 and 1997; 2.2 at 45 and over, New South Wales | 0.93, rural and regional Victoria 2013 to 2021; 0.47, Queensland adults; 1.5, Victoria 1995 and 1997; 2.0 at 45 and over, New South Wales |
| Age at diagnosis | 41 (31 to 52), United Kingdom | 68 (59 to 77), Victoria |
| Men | 71%, the same | 56%, an international trial |
| First sign | blood and protein on a test 68%, visible blood 25%, nephrotic 7%; one series of 68, mean age 25 | weeks to months of feeling unwell, then failing kidneys |
| Kidneys | eGFR 73 (SD 30); protein 1.3 g a day (0.6 to 2.6); 1,147 Europeans | creatinine about 330 umol/L (208 to 493), in a trial that chose the severe |
| Treatment | an ACE inhibitor or ARB for all (KDIGO 2025); 43% had corticosteroids, before today's guideline | corticosteroids with rituximab or cyclophosphamide for all (KDIGO 2024) |

**What that means for a cohort** (counted on the 2,400 adults of seed 1, with the national population of 2024 by age
and sex). Over three years, 0.08 people with new IgA nephropathy and 0.12 with new vasculitis, or 0.09 after those
left out below: **about one default cohort in six has one patient with either**. With a multiplier of 20, about three
or four. All glomerular disease together would be 0.4 to 0.9; the other types are not drawn (non-goals).

## Goals

- **A default cohort has these diseases at their published rates**, and a user who needs them for a test can ask for
  more.
- **The patient's results show the disease**: blood, dysmorphic red cells and casts in the urine, albumin, the
  antibodies, the creatinine; and every document agrees with them.
- **The record tells the story to its end**: first visit, tests, referral or hospital, biopsy, letter, medicines,
  checks.
- **Things a reader can miss are there to be missed**: a positive ANCA that comes back to the practice days after the
  patient went to hospital; full blood counts due during immunosuppression.

## Non-goals

- The other glomerular diseases (membranous, FSGS, minimal change, lupus, anti-GBM), and nephrotic syndrome as a first
  sign. Each has other tests and treatment.
- **Patients who have one already when the history begins** with an eGFR of 30 or more. There would be about one
  person in 3,600 over 45 with IgA nephropathy. Part A gives a cause to advanced disease only. A step of its own if
  wanted.
- Isolated haematuria: blood without albumin, whose work-up is mostly a urologist's.
- IgA nephropathy that begins as acute kidney injury (two in five at 65 and over; few of this disease's patients).
- ANA and anti-dsDNA: they look for lupus, which is not drawn. A note must not say they were asked for.
- Relapse, plasma exchange, a transplant, and a death from the disease.
- A creatinine that keeps falling or rising with treatment beyond what is written below.

## Anti-goals

- A multiplied cohort that passes for a representative one: the manifest and the runbook say what the option does.
- A result that a note, letter or summary quotes and the feed or the record does not hold; a test asked for whose
  result never comes, unless the history ends first.
- The disease named on the problem list, or a kidney disease stage, before the day the practice was told.
- A change to any patient who does not have one of the two.

## Approaches

**A. A course of its own that ends in the shared diagnosis (recommended).** New modules draw who has the disease, on
what day it shows, its visits and tests, and what goes on the record on which day. They use the parts of the shared
machinery that fit (the condition row, the NSAID stopped, a medicine started low, the action plan and its collections)
and not `kidney_diagnosis.diagnosed` as a whole: that starts an ACE inhibitor or ARB in 0.4, orders the first tests
again and writes a urine without casts. The patient has no other course of kidney disease.

**B. Raise the albumin of a few patients and let the course of #134 find them.** Almost no new code. But that course
reads only people with a yearly ratio (diabetes, and 0.15 of those with high blood pressure alone), who are few of
those with IgA nephropathy; it waits for two ratios three months apart, where blood with albumin is referred at once;
and it cannot do the vasculitis.

**C. Documents drawn separately, as a child's glomerulonephritis is.** The simplest to read. But an adult's record
goes on after it: the medicines, the yearly tests and the action plan would each have to be told, which is what A
shares.

## Ruled

The maintainer accepted all eight recommendations on 2026-12-27: "accepted - at least until either of us can gather
contradictory evidence". So each stands until evidence speaks against it, and new evidence is brought back to the
maintainer, not built in silently. The questions as they were put:

1. **These rates and ages?** *Recommended: 1.41 per 100,000 adults and 0.93 per 100,000 people, with the ages and
   sexes above.* Queensland's is the latest rate of IgA nephropathy for all adults; Victoria's of the 1990s is three
   times it. The 0.93 is the latest for vasculitis with kidney disease, and lies between Queensland's 0.47 and
   Victoria's 1.5. With Victoria's older two a default cohort would have a patient about one time in three, not one in
   six. The ages of IgA nephropathy are British, since no Australian ones were found, and the share of men with
   vasculitis is a trial's.

2. **How does IgA nephropathy first come to you?** *Recommended: visible blood with a sore throat in 1 of 4, and in 3
   of 4 blood and protein on a dipstick at a visit for something else* (a blood pressure check, a licence medical).
   The only figures are of 68 young patients in 1986.

3. **Which tests do you ask for when a urine shows glomerular blood and albumin?** *Recommended: urine microscopy with
   red cell morphology, uACR, EUC, FBC, a kidney ultrasound, and C3, C4, ANCA (anti-MPO and anti-PR3) and anti-GBM*,
   all normal in IgA nephropathy. The handbook has the blood tests as "sometimes indicated". ANCA and anti-GBM are new
   in the feed. ReportTriage has no rule for C3 and C4 yet either.

4. **Does the biopsy report itself come to you?** No source says. *Recommended: no. The nephrologist's letter quotes
   it*, and the feed has no histology report. If you do get a copy, it is one more report, from anatomical pathology.

5. **Does anyone with IgA nephropathy get corticosteroids?** *Recommended: 0.4 of those whose uACR is still above 70
   three months after the ACE inhibitor or ARB began, none with diabetes or an eGFR under 30.* That is about one
   patient in five; in the Hunter region 20.2% of 104 had immunosuppression. The 0.4 is the session's, chosen to give
   that. Prednisolone 40 mg a day for two months, then 5 mg less each month, nine months in all (KDIGO's reduced dose,
   at 80 kg and over), with trimethoprim with sulfamethoxazole, calcium and vitamin D.

6. **In IgA nephropathy, do 0.86 start the ACE inhibitor or ARB?** You ruled 0.4 for a new diagnosis of kidney disease
   (2026-12-25). *Recommended: 0.86 here*, as in the European cohort, because the nephrologist asks for it after a
   biopsy and it is the treatment of the disease. Your other conditions stand: a potassium under 5.0 and a systolic of
   100 or more. Every one of these patients has A3, for which you ruled that it may start at a normal pressure.

7. **The vasculitis: to hospital on the day the creatinine is known, and the ANCA comes back to you days later?**
   *Recommended: yes.* You add the ANCA and anti-GBM to the sample; the result reaches the practice 3 to 7 days after,
   while the patient is in hospital. The other way is that the hospital does the ANCA and only the summary has it.

8. **Do the draft notes below read right**, above all the medicines after the hospital stay?

**Taken unless you say otherwise:** the residents of a `--remote` community have neither disease. No rate for them was
found, IgA nephropathy is said to be uncommon in Aboriginal people, and their kidney disease has a design of its own.
Aboriginal and Torres Strait Islander patients of an ordinary practice have the rates of everyone.

## Design

### Both

- **The option**: `--glomerular-disease N`, default 1: the published rates times N. 0 draws none. It refuses a number
  under 0 or above 1,000. It is a field of `CohortSpec`, so the manifest has it, as it has `identity_noise`.
- **Who**: for each disease two draws per adult, from a stream of their own: whether, against the chance for their age
  and sex over the days of their history (the published rate times the share of the disease's patients in the age
  band, over the share of the population in it), and on which day. The day does not depend on N, so a higher N keeps
  every patient a lower N had, on the same day. Someone drawn for both has the one that a lower N would have given
  first.
- **Not** an adult with kidney disease on record before the history or drawn to cross an eGFR of 60, one whose
  diabetes is found in the history, one admitted in it, or a resident of a remote community. Of the 2,400 adults of
  seed 1 that is 312 (13%), and more of the old: 20% at 59 to 77. **So IgA nephropathy comes out about a tenth under
  its rate and vasculitis about a fifth.** That is stated in the limitations, not corrected.
- **One course**: a patient whose yearly uACR would be followed (#134) is not followed; this course takes its place.
- Days, shares and doses go in `data/glomerular.toml`, each with its source or marked as a judgement.

### D1: IgA nephropathy

| When | What | Days |
|---|---|---|
| First visit | visible blood, or blood and protein on a dipstick; BP; the tests of question 3; ultrasound asked for | the drawn day |
| Results | urine: red cells 50 to 500 x10^6/L, dysmorphic, no growth, red cell casts in 3 of 10; uACR; eGFR; antibodies normal | 1 to 7 after; antibodies 3 to 7 |
| Visit for the results | "Blood and albumin in the urine, likely glomerular"; refer to nephrology; an NSAID stops | 3 to 10 after the tests |
| Collection | EUC and uACR again; the first letter quotes them if it is later | 4 weeks after that visit |
| First letter | history, results, biopsy planned | 4 to 10 weeks after the referral |
| Biopsy | a day stay; no document of its own | 2 to 6 weeks after the letter |
| Second letter | the biopsy (IgA, the Oxford score), KDIGO stage, advice | 2 to 4 weeks after the biopsy |
| Visit for the letter | IgA nephropathy and chronic kidney disease go on the problem list; the action plan | 3 to 14 after the letter |
| The same visit | the ACE inhibitor or ARB, if none is taken (question 6); EUC one to two weeks after | that day |
| Then | the collections of the action plan; a third letter (an SGLT2 inhibitor, or prednisolone by question 5) | the letter 3 to 5 months after that visit |

- **Kidney function**: the eGFR on the first day is drawn (normal, mean 73, SD 30), never above the patient's own
  usual one nor under 30, and falls by 2.4 a year (the British median). It does not drop on that day: the disease was
  there before, so earlier results lie on the same line. For a patient with an earlier result it is drawn from 70 up,
  the cohort's floor for people without kidney disease, so that no low eGFR was passed over. So fewer begin under 60
  than in Europe.
- **Albumin**: the uACR on the first day is log-normal with quartiles 37, 95 and 190 mg/mmol, from VALIGA's protein (1
  g a day is near 70 mg/mmol by KDIGO), and never under 30. An earlier ratio is the patient's own usual one: the
  albumin came after that test.
- **Blood pressure**: high in 65% at the diagnosis. Someone without high blood pressure on record is given a usual
  pressure of someone with it at the chance that makes 65%, and the notes state the reading. It does not become a row
  of the problem list: the ACE inhibitor or ARB treats it.
- **One start of the ACE inhibitor or ARB**, at the visit for the second letter. That letter says "Please start", and
  not "Consider" as the draft below has it: `advice.py` reads that word, and could start a second one.
- **The SGLT2 inhibitor** is suggested by the third letter and followed as any other of a nephrologist's advice (0.4).
  Not for someone on prednisolone, or after it in the history: the PBS excludes recent immunosuppression.
- **Prednisolone** starts at the third letter, prescribed by the nephrologist and on the practice's list as one row
  with its reducing plan. EUC and FBC monthly while it lasts; no glucose, which an adult's tests do not have.
- **On the record**: both conditions are dated at the visit for the second letter, the day the practice was told,
  because every document lists a condition from its date. The note and the letter give the day of the biopsy.

### D2: ANCA-associated vasculitis

| When | What | Days |
|---|---|---|
| First visit | 3 to 12 weeks (a judgement) of tiredness, weight loss, aching joints; in some a blocked, bleeding nose (28%), cough (42%), a rash on the legs (11%). Tests: EUC, FBC, LFT, CRP, urine microscopy | the drawn day |
| Result the next day | creatinine 2 to 5 times the patient's own (a judgement), CRP 14 to 107, haemoglobin 84 to 105; urine with red cells and casts | 1 after; urine 2 to 3 |
| Second visit | BP, dipstick; phone the renal registrar; ANCA and anti-GBM added to the sample; to hospital that day | the day of the result |
| ANCA result | anti-MPO (59%) or anti-PR3 (41%) positive, 10 to 100 IU/mL; anti-GBM negative | 3 to 7 after the sample |
| Discharge summary | biopsy, methylprednisolone, first rituximab; creatinine on admission and at discharge | 8 to 16 after the admission |
| Visit after it | ANCA-associated vasculitis on the problem list; medicines reconciled | within 7 |
| Then | EUC, FBC, CRP every 2 weeks for 3 months, then monthly to 6 months; a letter at 6 to 8 weeks and at 6 months | |

- **Who asks for what**: the second visit is on the day the first result is seen, so the ANCA is an addition to a
  sample already collected. It is a report of its own with the first collection's date.
- **Kidney function after**: the creatinine at discharge is 0.5 to 0.8 of the highest one (a judgement). The usual
  eGFR settles over three months at a level drawn between that and the patient's own. An acute kidney injury recovers
  completely in the cohort today, so this lasting loss is new. Nobody stays on dialysis (one in five does; it would
  need the dialysis pathway): a limitation, to be stated.
- **Chronic kidney disease** goes on record at the first visit 90 days or more after the admission if the eGFR is
  still under 60. The note says it follows the vasculitis: no search for a cause, no second work-up, and nobody
  overlooks it.
- **The rules that read a low eGFR leave this patient alone**: no nephrology referral for the first eGFR under 30 (its
  letter says there is no rapidly progressive process), and no three-month count from the first result.
- **Medicines at discharge** (KDIGO 2024, its reduced dose for 50 to 75 kg, weeks counted from the
  methylprednisolone):
  - prednisolone, one row with the renal unit's plan in its directions: 30 mg in week 2, 25 mg in weeks 3 and 4, 20 mg
    in weeks 5 and 6, then 15, 12.5, 10 and 7.5 mg for two weeks each, and 5 mg from week 15 to week 52;
  - trimethoprim with sulfamethoxazole 160/800 mg three times a week (the dose ruled on 2026-12-19) until six months
    after the last rituximab, none with an allergy to sulfonamides or a discharge eGFR under 15;
  - calcium with vitamin D until the prednisolone stops;
  - rituximab, "six-monthly, renal unit", no PBS item of the practice's.
- **Stopped at admission**: an NSAID and an SGLT2 inhibitor for good (the PBS excludes vasculitis). An ACE inhibitor
  or ARB, a diuretic and metformin are withheld. Each comes back with the letter at 6 to 8 weeks if the eGFR of that
  day allows it by the cohort's own limits, and for the ACE inhibitor or ARB a potassium under 5.0. What may not come
  back is stopped.
- Cyclophosphamide is not drawn: rituximab for everyone (preferred by KDIGO for the frail and for PR3).

### New tests in the feed

| Test | LOINC | Unit | Interval (Monash Pathology, 2024) |
|---|---|---|---|
| Anti-MPO | 6969-0 | IU/mL | under 3.5 |
| Anti-PR3 | 6968-2 | IU/mL | under 2.0 |
| Anti-GBM | 49774-3 | U/mL | under 7 |

All three terms are ACTIVE in LOINC 2.83. C3 and C4 exist. No column of `cohort.sqlite` changes, so format 11 stands.
ReportTriage's check runs after each step, and its missing rules are lodged there.

## Steps

One pull request each, each with drawn examples for the maintainer to judge:

- **D1**: the option, the draw of both diseases (the vasculitis drawn but not yet used), and IgA nephropathy;
  `out/review/glomerular_iga_examples.md`.
- **D2**: the vasculitis; `out/review/glomerular_anca_examples.md`.

## Tests first

- With N = 0 every patient's record and documents are those of `main` (the manifest gains the option). With N = 1 only
  patients drawn to have a disease differ. With N = 20 every patient drawn at N = 1 still has the disease, on the same
  day.
- Over many adults the count per age band is within the sampling error of the rate times N; an excluded adult has
  none.
- No document names the disease, "CKD" or a stage before the practice was told.
- Every result a note, letter or summary quotes is in the feed or in the record's observations; every test asked for
  has a result unless the history ended first.
- IgA nephropathy: antibodies and complement inside their intervals, the urine dysmorphic and without growth.
- The vasculitis: exactly one antibody above its interval; its result later than the admission and earlier than the
  discharge in most.
- No trimethoprim with sulfamethoxazole with an allergy to sulfonamides; no SGLT2 inhibitor beside prednisolone.
- The first eGFR of IgA nephropathy is no more than a year's fall and the usual scatter below the one before it.
- After the vasculitis there is one diagnosis of kidney disease at most, no letter that denies a rapid process, no
  metformin below its eGFR limit, and no SGLT2 inhibitor.
- An ACE inhibitor or ARB starts once at most.

## Files

| File | Change |
|---|---|
| `cohort/glomerular.py` (new) | who, when, which disease; the course of D1 |
| `cohort/glomerular_notes.py` (new) | the notes, the urine report and the letters of D1 |
| `cohort/vasculitis.py`, `vasculitis_notes.py` (new, D2) | the course, the summary, the notes and letters of D2 |
| `data/glomerular.toml` (new) | rates, ages, shares, days, doses |
| `cohort/spec.py`, `__main__.py` | the field and the option |
| `cohort/simulate.py` (487) | one call in the course and one for the documents; at 487 lines, something moves out first |
| `cohort/analytes.py` (474), `panels.py`, `hl7_codes.py` | three tests, one panel |
| `cohort/reports.py` (490) | not touched: it prints a count of red cells but not their shape. The urine report is in `glomerular_notes.py`, as `apsgn_reports.culture` is for a child |
| `cohort/documents.py`, `advice.py`, `monitoring.py` | leave this course's patients out of the rules named above; its collections |
| `cohort/admissions.py`, `discharge.py`, `physiology.py` (D2) | a new reason for admission, its summary, the lasting loss of kidney function |
| `data/cohort.toml` | the new medicines' rows, where none exists |
| `docs/` | cohort.md, chapters 2, 3, 5, 6, 9, 10 and 11, the runbook (the option), the developer guide's code map |

## Draft notes, to judge

Written by hand for this design. The patients are invented.

### D1: a man of 34, visible blood

```text
Dark urine
S: Sore throat and fever for 3 days. Since yesterday urine the colour of cola, no pain, no clots. Had the same with a
cold last year and did not come. No rash or joint pains. No regular medicines.
O: T 37.9, BP 146/92, HR 84 regular. Throat red, no exudate. No oedema. Urine dipstick: blood +++, protein ++.
A/P:
 - Visible blood in the urine with a throat infection: likely glomerular. IgA nephropathy to be considered.
 - Urine M/C/S with red cell morphology, uACR, EUC, FBC, C3, C4, ANCA and anti-GBM requested. Kidney ultrasound too.
 - Avoid NSAIDs: paracetamol for the throat.
 - Review with the results. Sooner if passing little urine, swelling or headache.
```

```text
URINE MICROSCOPY AND CULTURE
Specimen: Midstream urine. Collected 12/03/2025.
Clinical notes: Visible haematuria with sore throat. ?glomerular
Microscopy: Leucocytes <10 x10^6/L. Erythrocytes 420 x10^6/L, dysmorphic. Red cell casts seen.
Culture: No growth.
Comment: Dysmorphic red cells and casts suggest bleeding from the glomeruli.
```

```text
Review of results
S: Throat better, urine clear since the weekend. Well.
Results: urine red cells 420 x10^6/L, dysmorphic, with casts; no growth. uACR 88 mg/mmol. eGFR 83, creatinine
101 umol/L. C3, C4, ANCA and anti-GBM normal. Ultrasound: normal kidneys.
O: BP 144/90, HR 72 regular.
A/P:
 - Blood and albumin in the urine from the glomeruli, cause not established. Explained.
 - Refer to nephrology: glomerular haematuria with uACR 88.
 - Avoid NSAIDs. Repeat EUC and uACR in 4 weeks.
```

The nephrologist's second letter, its impression and advice:

```text
Impression: Kidney biopsy 02/06/2025: 18 glomeruli, mesangial IgA deposits, Oxford score M1 E0 S1 T0 C0. IgA
nephropathy, CKD G2 A3 by KDIGO.
Recommendations:
 - Consider an ACE inhibitor or ARB if albuminuric and potassium allows, increased to the highest dose tolerated.
 - BP target 120/70. Salt restriction.
 - EUC and uACR every 3 months with the practice.
 - Review in renal clinic in 4 months: corticosteroids to be discussed if the uACR stays above 70.
```

### D2: a woman of 71, unwell for weeks

```text
Tired for 6 weeks
S: Tired and off her food for 6 weeks, lost about 4 kg. Aching shoulders and knees. Blood-stained crusts from the nose.
No chest pain. Passing urine normally.
O: T 37.4, BP 158/88, HR 92 regular. Pale. Chest clear. No rash.
A/P:
 - Unwell with weight loss, cause not clear.
 - EUC, LFT, FBC, CRP and urine M/C/S requested today.
 - Review tomorrow with the results.
```

```text
Urgent result: creatinine
S: Called back about this morning's result. No worse.
Results: creatinine 248 umol/L, eGFR 16 (creatinine 74 on 12/08/2024). K 5.2 mmol/L. CRP 64 mg/L. Hb 98 g/L.
O: BP 162/90, HR 90 regular. Urine dipstick: blood +++, protein ++.
A/P:
 - Rapidly failing kidneys with blood in the urine: ?ANCA vasculitis.
 - Discussed with the renal registrar: to the emergency department now, letter given.
 - ANCA and anti-GBM added to yesterday's sample.
 - Perindopril and ibuprofen not to be taken.
```

The discharge summary, its principal diagnosis, course and medicines:

```text
Principal diagnosis: ANCA-associated vasculitis (microscopic polyangiitis, anti-MPO positive) with kidney involvement.
Course: Kidney biopsy: pauci-immune crescentic glomerulonephritis, crescents in 9 of 21 glomeruli. Methylprednisolone
500 mg IV daily for 3 days, then prednisolone. First dose of rituximab 1 g on 24/09/2025. Creatinine 271 umol/L at
its highest, 168 at discharge. No dialysis needed.
Medicines on discharge
New: prednisolone 25 mg daily, reducing as on the plan attached; trimethoprim with sulfamethoxazole 160/800 mg three
times a week; calcium with vitamin D 1 daily. Rituximab: second dose 08/10/2025, day unit, then every six months.
Withheld: perindopril. Ceased: ibuprofen.
For the GP: EUC, FBC and CRP every 2 weeks, results to the renal clinic. No live vaccines.
```

```text
Review after hospital
S: Home for 3 days. Stronger, eating. Sleeping badly on the prednisolone.
O: BP 138/80, HR 78 regular. No oedema.
A/P:
 - ANCA-associated vasculitis, on prednisolone (reducing) and rituximab with the renal unit. Medicine list updated.
 - Anti-MPO 62 IU/mL on the result that came while in hospital: known to the renal team.
 - EUC, FBC and CRP every 2 weeks; forms given.
 - Fever or breathlessness: to be seen the same day. No NSAIDs.
```

## As built: D1

Built on 2026-12-27 by `docs/superpowers/plans/2026-12-27-iga-nephropathy.md`. 20,000 adults of a city at 1,000 times
the rate (seed 20; `out/review/glomerular_iga_examples.py`):

| | Drawn | Published or ruled |
|---|---|---|
| Patients | 592 | 698 at the rate, for the cohort's ages and sexes |
| Men | 65% | 71%, in a population with as many men as women |
| Age at the first visit, quartiles | 35, 45, 54 | 31, 41, 52; the cohort is older than the population |
| Visible blood first; casts | 24%; 30% | 25%; 3 in 10 |
| First eGFR, quartiles | 74, 82, 90; 27 of 592 under 60 | mean 73, SD 30 |
| First uACR, quartiles | 47, 109, 265 mg/mmol | 37, 95, 190 |
| Systolic 140 or more at the diagnosis | 52% | 65% with high blood pressure, by any measure |
| On an ACE inhibitor or ARB after the diagnosis | 459 of 537 (85%) | 0.86 of those who may start |
| Prednisolone, of those with the third letter | 75 of 464 (16%) | "about one in five" |
| SGLT2 inhibitor suggested at the third letter; taken | 226 of 464; 81 of 226 (36%) | 0.4 taken |

The rate is not met by 15%, because nobody has it beside other kidney disease, an admission or diabetes found in the
history. The uACR is drawn from a symmetrical log-normal curve through the median and with the published spread, whose
quartiles are 42 and 217 (60,000 draws) and not 37 and 190; one usual ratio in forty is above 1,000 mg/mmol. The
maintainer ruled that acceptable on 2026-12-27, so there is no cap.

The session's calls, to judge, but for the two marked as ruled:

1. **The usual eGFR stays at 30 or more to the end of the history**, not only on the first day, so that no medicine
   taken comes under its kidney limit. The first eGFR is then 30 to 37 at the least.
2. **The usual uACR is 30 at least**: those drawn lower have 30.
3. **Not drawn** beside kidney disease on record or found by the eGFR, an admission, or diabetes found in the history,
   nor in a remote community. A first visit that would fall on or after the last day is not there.
4. **An ACE inhibitor or ARB that the record would have started after the diagnosis starts at the diagnosis**, once.
5. **The notes' own lines**: "kidneys of normal size and echogenicity"; "urine clear again"; at the first visit an NSAID
   "to be reviewed with the results", stopped at the next; "ACE inhibitor or ARB discussed, not started today." for the
   0.14; the potassium or the pressure where either is the reason.
6. **The letters' own lines**: the first letter's advice; "Corticosteroids discussed: not for now." where the uACR is
   above 70 and none start; "No ACE inhibitor or ARB for now: to be discussed again at the next review.". The second
   letter speaks of corticosteroids only where the uACR is above 70. Tests are every 3 months with a red action plan and
   every 12 otherwise, as in the other nephrologist's letter. **Ruled 2026-12-27**: the wording where no ACE inhibitor
   or ARB, or no corticosteroid, is started reads right, "as far as I could see".
7. **Prednisolone has no strength on the list**, so that the row reads "prednisolone 40 mg once daily for 2 months, then
   5 mg less each month". Its form is "Tablet 5 mg".
8. **Trimethoprim with sulfamethoxazole is left out only for an allergy to sulfonamides**, not for a patient on
   warfarin, whose INR it raises, nor on spironolactone, with which it raises the potassium. **Ruled 2026-12-27**: no
   rule leaves it out for either, as "for each case pros and cons have to be weighed". Of the 73 patients who start it
   in the cohort above, none takes warfarin, spironolactone or eplerenone, and no letter speaks of the weighing.
9. **The lesions of the Oxford score are drawn one by one**, whatever the eGFR: no joint figures were found.
10. **The letters ask for a uACR every 3 months and the practice does one a year**, as in all kidney disease of the
    cohort (issue 146).
11. **The first tests are collected on the working day after the first visit**, never on its day: the sample could be
    hours before the visit that asks for it.
12. **The first ultrasound has no solid lesion and no hydronephrosis planted**, as a biopsy follows. An aortic aneurysm
    or a cyst can be there.
13. **A urine culture sent for something else** has 50 to 500 red cells too after the results are known, and none is sent
    from 14 days before the first visit until then.
14. **No prednisolone beside an SGLT2 inhibitor** taken already, by "Tests first".

## As built: D2

Built on 2026-12-27 by `docs/superpowers/plans/2026-12-27-anca-vasculitis.md`, in four modules where "Files" has
two (`vasculitis.py`, `vasculitis_course.py`, `vasculitis_notes.py`, `vasculitis_summary.py`); `admissions.py` and
`discharge.py` are not touched. 20,000 adults of a city at 1,000 times the rate (seed 20;
`out/review/glomerular_anca_examples.py`):

| | Drawn | Published or ruled |
|---|---|---|
| Patients | 696 | 991 at the rate, for the cohort's ages and sexes |
| Men | 53% | 56% |
| Age at the first visit, quartiles | 58, 65, 74 | 59, 68, 77 |
| Bleeding nose; cough; rash | 30%; 40%; 11% | 28%; 42%; 11% |
| Anti-MPO | 61% | 59% |
| First creatinine, quartiles | 200, 251, 321 umol/L; 2.8, 3.5 and 4.3 times the one before | 2 to 5 times the patient's own; 208, 330, 493 in a trial of the severe |
| First eGFR under 15 | 179 of 695 (26%) | |
| First CRP; haemoglobin, quartiles | 38, 59, 88 mg/L; 89, 94, 100 g/L | 14 to 107; 84 to 105, drawn evenly |
| Days in hospital, quartiles | 10, 12, 14 | 8 to 16 |
| Trimethoprim with sulfamethoxazole at the discharge | 668 of 686; 15 allergic to sulfonamides | all but those and an eGFR under 15 |
| Withheld, and back at the first letter | ACE inhibitor or ARB 91 of 100; thiazide 24 of 24; loop diuretic 3 of 3; metformin 21 of 34 | by the latest eGFR and potassium on file that day |
| Chronic kidney disease at the kidney review | 424 of 623 (68%): G3a 171, G3b 164, G4 89 | an eGFR under 60 |
| Kidney failure on record | 0 | nobody stays on dialysis |

The rate is not met by 30%: nobody has it beside kidney disease on record or found by the eGFR, an admission, or
diabetes found in the history, and the old, who have the vasculitis, have those most (72 women of 70 to 79 against
127 at the rate). A patient without the disease is the patient of before, one with IgA nephropathy among them.

The session's calls, to judge:

1. **The creatinine steps up on the day of the first tests.** A routine collection in the weeks of symptoms shows
   the patient's own kidneys: one example has 82 umol/L three days before 245.
2. **The usual eGFR settles at 15 or more, and no kidney failure goes on record** for a patient with the disease,
   though a quarter begin under 15. The level it settles at is drawn evenly between the discharge and the patient's
   own, and capped there.
3. **The uACR stays the patient's own.** The second visit's dipstick says "blood +++, protein ++" for everyone; the
   one uACR, added to the tests before the kidney review for KDIGO's category, is normal in most.
4. **The first tests are collected the working day after the first visit** (as D1's call 11) and reported that
   day, so the admission is two working days after the first visit.
5. **Values the design does not give**: 2 to 6 kg lost; a temperature of 37.2 to 37.8; crescents in 20% to 70% of 12
   to 30 glomeruli; the first rituximab 3 to 6 days after the admission, the second 14 days later, on the next
   working day (the summary sends the patient to a day unit); the kidney review 3 to 10 days after the first tests
   that are 90 days or more after the admission, then on the next day with no blood collected and no report still to
   come, as it stages by the latest results on file.
6. **A mineralocorticoid antagonist is read as a diuretic**, and withheld.
7. **A medicine the record would have started from the admission on** is left out if it is an NSAID or an SGLT2
   inhibitor, if it is of a withheld class and would start before the nephrologist's first letter or after a
   medicine of its class that did not come back, or if the lowest usual eGFR from its first day is under its limit.
   **A medicine taken already that has a kidney limit and is not of a withheld class stays**, an anticoagulant for
   one (issue 159).
8. **What comes back is the same medicine at the strength it had**, until the day it was to stop anyway (changed for
   another of its class, which then follows it). An ACE inhibitor or ARB or a diuretic that comes back has an EUC of its
   own one to two weeks later, as such a medicine started on advice has (metformin has none): two medicines, two
   collections on following days. **A medicine that was to stop before the first letter does not come back**, and
   nothing of its class follows it: an adverse effect that the record dates in those weeks stays on the allergy list
   (issue 159).
9. **The EUC "after hospital discharge" that every admission brings is kept**, beside the fortnightly tests.
10. **The medicines of the discharge are on the list from the day of the discharge; the disease is on the problem
    list from the visit after it.** A history that ends between the two has the one without the other.
11. **The summary's creatinines**: the highest is the GP's first result, the one at the discharge the usual one of
    that day (`Course.leaves_with`), which the GP's next tests start from.
12. **The summary names microscopic polyangiitis with anti-MPO and granulomatosis with polyangiitis with
    anti-PR3**, for everyone: the two are not drawn apart from the antibody.
13. **The summary's three actions for the GP** (EUC, FBC and CRP every 2 weeks; no live vaccines; no NSAIDs), each
    in the follow-up or in the course only at the adults' share (`[admissions]` `buried_share`).
14. **The notes' and letters' own lines**: "Sleeping badly on the prednisolone."; "known to the renal team"; "Fever
    or breathlessness: to be seen the same day."; "Kidney function recovered: eGFR 74. No chronic kidney disease.";
    "Restarted today: ..."; "Not restarted: ..., stopped."; "in remission on rituximab"; "EUC and FBC every 3 months
    with the practice."
15. **The second letter gives the stage of its own day** where chronic kidney disease is on record, which can be
    another than the note of the kidney review gave.
16. **No other urine culture** from 14 days before the first visit to the admission; a later one shows no red cells.
17. **The treatment moves no result**: no glucose, no white cells. The CRP is the patient's own from the discharge,
    the haemoglobin returns over three months.
18. **With identity noise the summary is sent under the practice's record of the patient**: a hospital has a
    registration only of a patient who was admitted before this draw (issue 159).
19. **A letter is not written on a day of the course's tests nor the day after one**, but on the next working day:
    it quotes the results on file, and a laboratory can take until the next day to report. A routine collection of
    another kind can still fall on its day or the day before (issue 159).
20. **A course that runs past the end of the history is open in the record**, its end planned (`planned_end`), as
    an antibiotic's is: the prednisolone and calcium here, and the nine months of prednisolone of IgA nephropathy,
    which had a stop after the end on record (4 of the 80 patients with IgA nephropathy of 2,400 adults, seed 1).
21. **The stay lasts until the day after the antibodies are reported** where it would end sooner (the shortest stay
    with the slowest report over Christmas; 41 of 251,292 courses of a sweep): the summary states them. The stay is
    still 8 to 16 days.
22. **Trimethoprim with sulfamethoxazole has no stop**: the design ends it six months after the last rituximab, and
    rituximab runs to the end of the history.

Found on the way, and not this step's: a visit to the practice or a routine collection can fall on a day of a
hospital stay, for every adult admission (17 visits and 3 collections for 80 of these patients; 6 and 2 for 56
admissions of a default cohort); and a yearly review compares the eGFR with the first of the record ("was 14 on
..."), which can be the illness's (issue 159).

## Risks

- **Several figures rest on little**: 68 patients of 1986 for the first sign, 28 for the ages of the vasculitis, a
  British registry for those of IgA nephropathy.
- **PEXIVAS chose severe patients.** The creatinine of 2 to 5 times the patient's own is a judgement that starts below
  it.
- **`simulate.py`, `reports.py` and `analytes.py` are near 500 lines**: the first has to give something up before D1.
- **A reader may take a multiplied cohort for a real practice.** The option is named for what it does, and the
  manifest records it.
