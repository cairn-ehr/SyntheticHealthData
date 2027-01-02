# 3. Adult conditions

[Back to the guide](README.md)

Children's conditions are drawn differently and are in [chapter 7](07-children.md). The
parameters here are in `[conditions]` of `cohort.toml` and in `cohort_calibration.toml`; the
code is `cohort/prevalence.py`.

## Which conditions

Sixteen chronic problems that Australian GPs manage most often (BEACH 2015–16): hypertension,
type 2 diabetes, dyslipidaemia, chronic kidney disease (CKD), atrial fibrillation (AF), heart
failure, ischaemic heart disease, asthma, COPD, osteoarthritis, chronic low back pain,
depression, anxiety, gastro-oesophageal reflux disease, hypothyroidism and osteoporosis. Stage 5
kidney disease and haemodialysis are recorded as conditions of their own.

The first six (cardiometabolic and renal) were the original cohort; the other ten were added for
issue 27 so that the cohort looks like the patients a practice sees rather than a renal clinic.
Before they were added, the step that draws patients until they have a condition made the cohort
much older and less female than real attenders (14% aged 18–44, 52% women).

## How often: prevalence by sex and age

Each condition has a prevalence for each sex in four age bands (18–44, 45–64, 65–74, 75+).

| Condition | Source of the prevalence | Measure |
|---|---|---|
| Hypertension, type 2 diabetes, dyslipidaemia, heart failure | ABS *National Health Survey 2022*, Table 3 | Self-reported (diabetes: type 2 only; type 1 and unknown type are not modelled) |
| Ischaemic heart disease, asthma, COPD, osteoarthritis, osteoporosis | The same table | Self-reported. Ischaemic heart disease includes angina and heart attack; osteoporosis includes osteopenia |
| CKD (G3a and worse) | ABS *National Health Measures Survey 2022–24*, Table 3 | **Measured** eGFR below 60, because the cohort defines CKD by eGFR and self-report misses most of it |
| Depression | NHS 2022 × 0.65 | "Depression / feeling depressed" is 12.4% of people; diagnosed depression in general practice is 8.0% (Harrison et al., *PLoS One* 2017, BEACH 2012–16) |
| Anxiety | NHS 2022 × 0.34 | "Anxiety disorders / feeling anxious, nervous or tense" is 17.1%; diagnosed anxiety 5.8% (same source) |
| Chronic low back pain | NHS 2022 × 0.3 | "Back problems" is 19.9% of adults; chronic back pain is recorded for 6.7% of adult GP patients (González-Chica et al., *BMC Musculoskelet Disord* 2018) and 4.1% of the population (Harrison 2017) |
| Hypothyroidism | NHS 2022 × 0.8 | "Disorders of thyroid gland" covers every thyroid disorder. 0.8 gives 4.6% of adults; 2.23 million levothyroxine prescriptions in 2025 put 4.7–5.5% on it (derived). **The weakest of these** |
| Reflux | Derived: Harrison 2017 (4.9% of the population) and BEACH 2015–16 (7.0% at 45–64), shaped by age and sex as people dispensed a proton pump inhibitor in 2015–16 (Daniels et al., *Ther Adv Gastroenterol* 2020) | The ABS survey does not ask about reflux |
| Atrial fibrillation | Ball et al., *Med J Aust* 2015;202:32–35, Box 1 | **Modelled**, not measured: international (chiefly Rotterdam Study) rates applied to Australians aged 55 and over. The ABS surveys do not cover AF, and there is no national count |

**Why self-report.** A GP's record holds diagnosed conditions, which is what people report
having been told. Where the survey's category is wider than what a GP records ("feeling
depressed" against diagnosed depression), it is multiplied by a stated `scale`.

**How the ABS figures are rebuilt.** The calibration tool (`cohort/calibrate.py`) reads the ABS
data cubes and, for each cohort band, sums the ABS estimates (in thousands) of the age groups
that make it up and divides by their population, rather than averaging proportions. The NHS 2022
band 15–44 stands for the cohort's 18–44. `cohort_calibration.toml` records the table, row and
columns behind every number. The [runbook, section 6](../manual/runbook.md#6-optional-recalibrate-from-newer-data)
shows how to rebuild it from newer releases.

**Atrial fibrillation's bands.** Ball et al.'s five-year rates are folded into the cohort's bands
with approximate 2014 population weights: men 1.0%, 6.0% and 14.9% at 45–64, 65–74 and 75+;
women 0.5%, 4.0% and 12.2%; 0.1% for both at 18–44. The 45–54 rate is an assumption, as the
article gives only "about 0.1%" below 55.

The calibrated prevalences, as `cohort_calibration.toml` holds them on 2026-12-04 (per cent):

| Condition | Women 18–44 | 45–64 | 65–74 | 75+ | Men 18–44 | 45–64 | 65–74 | 75+ |
|---|---|---|---|---|---|---|---|---|
| Hypertension | 2.1 | 15.9 | 33.7 | 46.6 | 2.3 | 19.2 | 35.0 | 44.3 |
| Type 2 diabetes | 0.9 | 6.8 | 10.1 | 14.6 | 1.4 | 7.7 | 15.7 | 19.4 |
| Dyslipidaemia | 1.5 | 12.2 | 24.7 | 30.6 | 2.0 | 15.0 | 23.2 | 27.4 |
| CKD (eGFR < 60) | 0.0 | 2.9 | 12.3 | 31.9 | 0.5 | 2.1 | 12.3 | 28.6 |
| Heart failure | 0.1 | 0.3 | 0.6 | 3.3 | 0.2 | 0.7 | 1.6 | 5.2 |
| Ischaemic heart disease | 0.3 | 1.7 | 3.8 | 8.8 | 0.4 | 4.0 | 9.2 | 18.8 |
| Asthma | 12.9 | 14.9 | 13.7 | 12.7 | 9.0 | 9.0 | 9.3 | 10.8 |
| COPD | 1.5 | 3.3 | 7.8 | 5.2 | 0.9 | 3.2 | 6.0 | 8.3 |
| Osteoarthritis | 1.0 | 16.5 | 33.6 | 34.6 | 1.2 | 10.1 | 17.4 | 23.9 |
| Chronic low back pain | 4.0 | 6.1 | 7.5 | 8.2 | 3.9 | 8.0 | 8.9 | 8.5 |
| Depression | 11.3 | 10.6 | 12.4 | 9.0 | 7.7 | 9.8 | 6.5 | 6.8 |
| Anxiety | 9.6 | 6.7 | 5.8 | 4.9 | 5.5 | 5.4 | 3.6 | 3.4 |
| Hypothyroidism | 3.9 | 9.7 | 12.2 | 10.3 | 0.9 | 1.7 | 1.9 | 2.7 |
| Osteoporosis | 0.3 | 6.1 | 19.8 | 26.1 | 0.2 | 1.2 | 4.1 | 7.1 |

These are population figures. A cohort is deliberately richer in disease (next section).

### In a remote community

With `--remote`, an adult who is Aboriginal or Torres Strait Islander has these rates instead
(`[rates]` of `data/remote.toml`; ruled on 2026-12-22). Everyone else in the community, and every
other condition, keeps the table above: in the maintainer's experience "rates except for backpain
are about the same as per national figures".

| | 18–44 | 45–64 | 65+ | Rests on |
|---|---|---|---|---|
| Type 2 diabetes | 15 | 53 | 55 | Hare 2022: the records of 51 remote clinics of the Northern Territory, by decade and sex (men 3 to 62, women 7 to 68) |
| High blood pressure | 5 | 36 | 45 | ABS survey 2022–23, told by a doctor; the figure by age for remote areas is arithmetic |
| Kidney disease (eGFR < 60) | 2 | 13 | 24 | ABS survey 2022–24, measured; the same arithmetic |
| Chronic low back pain | 0.55 times the national rate; 0.9 in the six communities that are not Very Remote | | | ABS surveys 2022 and 2022–23 |

- **Kidney disease is more severe**: 49% at stage 3a, 23% at 3b, 14% at 4 and 14% at 5 (55%, 30%, 12%
  and 3% elsewhere). Chen 2025's remote clinics, with the people on dialysis added. Half of stage
  5 is on dialysis, more of the young than of the old.
- **New diabetes**: 3 a year per 1,000 people without it at 18 and 19, 8 in the twenties, 19 in the
  thirties, 26 in the forties, 37 from 50 to 69 and 12 from 70 (Hare 2022).
- **An opioid for back pain**: 8% (12% elsewhere). No source gives it: a judgement, "for starters
  until we have more solid evidence based figures".
- **Post-streptococcal glomerulonephritis in childhood**: one adult in twenty, as a line of the
  problem list with its year (ruled 2026-12-23; `[adult]` of `data/apsgn.toml`). These adults have
  a urine albumin/creatinine ratio every year, raised by age and sex as Hoy 2012 counted it: 3.4
  mg/mmol or more in 37% of men and 53% of women in their twenties, and in 59% and 73% in their
  thirties. No study has older people who had it, and they keep the shares of the thirties. One
  that stays raised for three months is recorded as kidney disease (below). Kidney function and
  blood pressure do not differ.
- **Albumin in the urine** (ruled 2026-12-25, "all three" figures; `[rates.albuminuria]`; issue 134,
  step K2). Half of those with diabetes and no kidney disease are raised on one test (Hayes 2025: 69
  of 140 in two rural Aboriginal health services). All adults of an age are raised as often as the
  survey found nationally, times remote over all areas: 16% at 18 to 34, 36% at 35 to 54 and 50%
  from 55 (a judgement on NATSIHMS 2022–24: no figure by remoteness and age was found). Two fitted
  factors on the usual ratio give that: 1.8 with diabetes, and 1.0, 1.4 and 2.2 by age with neither
  diabetes nor kidney disease (never below 1, so that about 18% of the youngest are raised). Those
  with neither have the ratio with a routine collection at a chance of 0.25, and 0.31 from 55, the
  rate of health checks (AIHW: 42.8% and 53.0% of the regular clients of Very Remote services in 24
  months), where the guidelines ask for every year. Those with diabetes have it at a chance of 0.54
  a year, as remote services record it (AIHW, nKPI PI18: 54% of such clients in 12 months), where
  everyone with diabetes has one every year in a city. A raised one is followed as below, but more
  are known when the history begins: 0.6 of those with diabetes whose ratio is usually raised and
  0.2 of the others (a judgement: the Northern Territory's records code 39% of the Aboriginal adults
  who have kidney disease, and 72% of those whose record shows it, in a sample chosen for kidney
  disease). Of 9,077 such adults (12,000 adults of Aurukun, seed 4), 740 are found by the ratio in
  three years, 441 of them with diabetes, and 958 are known when the history begins. Kidney disease
  is on the problem list of 20% on the first day and 29% on the last, where 35% have it. A cohort
  has more disease than the community has (four adults in five are drawn with a chronic condition):
  of its residents 26% have it, as the Northern Territory estimates, and 14% and 21% have it on
  record, where the shared record of the Fitzroy Valley's communities had 17% and 19% at these ages
  (Davis 2015) and that of a Central Australian community with screening 29% (Gador-Whyte 2014;
  issue 152).

## Conditions that go together

Some conditions make others more likely. A multiplier raises the chance of a condition in a
patient who already has the other one:

| Condition | More likely with | Status |
|---|---|---|
| CKD | diabetes ×2, hypertension ×1.5 | Illustrative |
| Atrial fibrillation | hypertension ×1.5 | Illustrative (in `cohort.toml`, without a cited source) |
| Heart failure | AF ×2, hypertension ×1.3, diabetes ×1.3 | Illustrative |
| Ischaemic heart disease | diabetes ×2, hypertension ×1.9, dyslipidaemia ×2, heart failure ×3 | Cited: Emerging Risk Factors Collaboration (*Lancet* 2010) and INTERHEART (*Lancet* 2004), both international; heart failure a judgement |
| COPD | asthma ×5, ischaemic heart disease ×2.3 | Cited: ABS NHS 2022, Table 16.3; a third of GP patients with COPD had asthma recorded (PBS review of COPD medicines, 2017) |
| Depression | chronic back pain ×2.5, osteoarthritis ×2.3 | Cited: ABS NHS 2022, Table 16.3 (odds ratios 2.1 to 2.9 for any mental condition) |
| Anxiety | depression ×8 | Cited, then lowered: ABS National Study of Mental Health and Wellbeing 2020–22, Table 8.3, gives an odds ratio of about 12 by interview; set lower for recorded diagnoses, a judgement |
| Osteoporosis | osteoarthritis ×1.5 | Cited: ABS NHS 2022, Table 16.3 |

**Keeping each condition at its prevalence.** A multiplier alone would push a condition above
its ABS figure. So each condition's base rate is divided by the mean of its multiplier across the
population, which keeps its overall prevalence at the calibrated figure (treating the conditions
it depends on as independent of each other, an approximation). Conditions are drawn in a fixed
order so that each can depend on those before it. A test draws 20,000 patients of each sex at
70 and at 82 and checks that every condition's share is within 1.5 points of the calibrated
figure (`tests/test_calibration.py`).

## The patients a practice sees

The cohort is not the population: by default 80% of adults (`--chronic-share`) are redrawn until
they have at least one of the sixteen conditions, as the patients a practice sees mostly do. Some
of the rest have one by chance, so about 92% of adults have at least one, 1.8 each on average.
In seeds 3 and 5 of 5,000 patients, hypertension is in 27% of the cohort, osteoarthritis and
asthma in 19% each, and depression in 15%.

Because most of the cohort is drawn from people with a condition, each condition is more common
in the cohort than in the ABS figure. That is intended. The prevalence test above checks the
draw of conditions itself, before this selection.

## Smoking, given the conditions

An adult is a current smoker, an ex-smoker or never smoked, by their age, sex and conditions: nearly
nine in ten people with COPD have smoked, against two in five of all adults. A practice has the status
on record for about nine in ten, and the yearly review states it or says "not recorded". In a remote
community more than half of the Aboriginal and Torres Strait Islander adults smoke. Sources are in
[chapter 9](09-sources.md#smoking), medicines to stop in [chapter 4](04-medicines.md#medicines-to-stop-smoking).

## Chronic kidney disease and stage 5

A patient with CKD has an eGFR category at entry: G3a 55%, G3b 30%, G4 12%, G5 3% (illustrative).
**Dialysis follows age (the maintainer's ruling of 2026-12-20, issue 129: "Dialysis should depend
on age").** A patient at G5 is on dialysis with the share of new kidney failure in Australia that
was treated with dialysis or a transplant at that age in 2021 (AIHW, *Chronic kidney disease:
Australian facts*, "Treatment of kidney failure", Figure 1: linked registry and death records;
`[conditions.haemodialysis]`). It was half at every age.

| Age today | New kidney failure per 100,000: treated | not treated | Share on dialysis |
|---|---:|---:|---:|
| Under 55 | 5.6 | 0.4 | 0.93 |
| 55 to 64 | 22.6 | 4.0 | 0.85 |
| 65 to 74 | 36.7 | 13.1 | 0.74 |
| 75 and over | 32.7 | 145.3 | 0.18 |
| All ages | 12.5 | 12.6 | 0.50 (not used) |

Two calls of the session that built it, for clinical review: a share of new cases stands for the
share of those living with stage 5, and the age is the patient's today, not the age when the
kidneys failed. On 400,000 draws of the conditions the dialysis patients' median age is 69 where
it was 77, and 42% of patients at G5 are on dialysis. By age, with ANZDATA's people on dialysis at
the end of 2025 (*49th Annual Report*, Table 2.7) beside them: under 65, 30% (49%); 65 to 74, 43%
(25%); 75 and over, 27% (27%). What is left is that few of the cohort's patients at G5 are under
65 (14%): the eGFR category does not depend on age, and nobody has a transplant (issue 127).

**Stage 5 on record (the maintainer's rulings of 2026-12-01 and 2026-12-02, issue 41).** Stage
5 (`esrf`, ICD-11 GB61.5) is on record for every patient at G5 at entry, on dialysis or not. It
also goes on record during the history once the results confirm it, following KDIGO 2024 (G5 is
an eGFR below 15; chronic means present for at least three months):

- an eGFR below 15 that comes 90 days or more after an earlier one, with every eGFR between them
  below 15 too;
- not counting results collected during an acute kidney injury or a decompensation of heart
  failure, or in the 60 days after discharge;
- recorded by the GP on the **working day after** the confirming result is issued, so the
  confirming result is still one of a patient without stage 5 on record.

Nobody starts dialysis during the history, a judgement the maintainer confirmed on 2026-12-02.
On 3,000 patients (seed 3, 2026-12-02), 227 had CKD, 9 of them at G5 at entry (3 on dialysis),
and 10 more had stage 5 recorded during the history.

## When a condition began

A condition's onset is drawn evenly over up to 25 years before the cohort's date, as far back as the
patient was an adult. Atrial fibrillation's follows the yearly rates of new diagnoses (below), and
the other conditions are to follow in a step of their own (ruled 2026-12-29).

- **Eleven conditions may begin during the history** (`may_begin_in_history`): hypertension,
  dyslipidaemia, asthma, COPD, osteoarthritis, chronic low back pain, depression, anxiety, reflux,
  hypothyroidism and osteoporosis. About 15% of them begin during a three-year history. For
  hypertension this fits: AusDiab found 29 new cases per 1,000 people at risk a year, about 2.2%
  of adults against a quarter who have it. For the others no incidence was looked up. Such a
  condition is in the record from its onset: problem lists, plans, medicines, imaging and the
  conditions linked to each collection all follow the date.
- **Type 2 diabetes, chronic kidney disease and atrial fibrillation are found during the history in
  a few**, with the event in the record (the next three sections).
- **Two never begin during the history**: heart failure and ischaemic heart disease. Their tests,
  staging and letters run from the first day of the history, and nothing yet describes the event a
  diagnosis begins with (a heart attack). Their onset is pushed back before the history.
- **No other adult condition resolves.** (A child's may: see [chapter 7](07-children.md).)

## Type 2 diabetes found during the history

About 25 of the 2,400 adults of a default cohort are diagnosed in the three years (315 of 30,000,
seed 4). The parameters are in `[onset.type_2_diabetes]`, the code in `cohort/adult_onset.py`, and
the rulings of 2026-12-17 in [chapter 10](10-rulings.md).

1. **Who.** A person with type 2 diabetes was diagnosed in the history with the chance *years × new
   diagnoses a year among people at risk × (1 − prevalence) / prevalence*, at the AIHW's 2021
   rates by age and sex (a peak of 6.1 per 1,000 men and 4.3 per 1,000 women at 65–69).
2. **The HbA1c that finds it** is drawn from the bands of an emergency department's screening at
   Blacktown (6.5–6.9% in 62% of 157 people), the weakest figure here. 39% have symptoms and are
   tested for them; for the rest it comes with a routine collection.
3. **The first raised HbA1c makes the diagnosis.** The Australian Diabetes Society advises a second
   test; the maintainer ruled otherwise, and Medicare accepts one.
4. **The red cell check.** A full blood count and iron studies come with that HbA1c. A low ferritin
   or haemoglobin (9% of new patients) is named in the note and followed up, and does not hold up
   the diagnosis: an anaemia lowers HbA1c, so it cannot explain a high one, and iron deficiency
   raises it by only about 0.1 percentage points (Ford et al. 2011).
5. **Overlooked.** A tenth of first raised results wait for the next routine collection. If the
   history ends first, the raised HbA1c is in the feed and diabetes is not on record.
6. **After the diagnosis**: tests of the kidneys, urine and lipids not done in the last 90 days, an
   HbA1c every 3 months for a year and then every 6, and metformin by the HbA1c (38% within 3 months
   and 48% within 12, against 38.8% and 48.9% in Australian general practice).
7. **Remission.** For 1 in 20, HbA1c returns to normal without medicine. After four results in a row
   under 6.0%, each 3 months or more after the last, the GP takes it off the current problem list.

## Chronic kidney disease found during the history

About 70 of the 2,400 adults of a default cohort have an eGFR that crosses 60 in the three years
(365 of 12,000, seed 4), and about half of them are diagnosed in it (188). The parameters are in
`[onset.ckd]`, the code in `cohort/kidney_onset.py` and `cohort/kidney_notes.py`, and the rulings
of 2026-12-17 and 2026-12-18 in [chapter 10](10-rulings.md).

1. **Who.** A person with kidney disease at stage 3a crossed 60 in the history with the chance
   *years × new cases a year among people at risk × (1 − prevalence) / prevalence / share at stage
   3a*, at AusDiab's rates by age and sex (17 per 1,000 a year at 65–74, 39 for men and 36 for
   women from 75). A patient at stage 3b or worse cannot have been above 60 three years earlier.
2. **The eGFR.** The usual eGFR is 60 on the drawn day, as a laboratory would measure it on the
   medicines of that day, and falls at the patient's own rate (at least 1 a year). With 5%
   variation in creatinine the results hover: some read below 60 before the day, and many
   repeats come back at 60 or more.
3. **A first result below 60** is followed by the handbook for 0.15 (an EUC and uACR within 7 days,
   an EUC at 3 months), repeated once at 3 months for 0.40, and left to the next routine collection
   for 0.45. In Australian general practice 55% are repeated within 6 months (Li et al. 2025).
4. **The diagnosis** is the handbook's 5th edition's: two eGFRs below 60 that are 3 months or more
   apart, with none of 60 or more between them. A result of an acute admission or the 60 days after
   it does not count. The GP records it at a visit within a week; 0.1 are passed over until the
   next low routine result. If the history ends first, the low results are in the feed and kidney
   disease is not on record.
5. **At the diagnosis**: a midstream urine for microscopy and culture that asks for casts (always
   unremarkable, until the diseases that lead to kidney failure are modelled); a full blood count,
   lipids and uACR where not recent; a kidney ultrasound, normal for 0.8. An NSAID is stopped. An
   ACE inhibitor or ARB may start where the uACR is A2 or above, the potassium is below 5.0 and the
   patient has had neither: with high blood pressure on record or 130/80 and over at the visit, with
   A3 at a normal pressure too, and never with a systolic under 100 (ruled 2026-12-25; Kidney Health
   Australia's algorithm starts none below 130/80). Of those who may start, 0.4 do at that visit
   (ruled; 40.9% within six months in Pennsylvania, 27% to 45% within a year in Stockholm), at the
   lowest strength the PBS lists for it (irbesartan at 75 mg), with electrolytes checked 1 to 2
   weeks later. Where the pressure allows none the note says so: "BP 128/73: no ACE inhibitor or ARB
   for now". The note advises to stay well hydrated and to restrict salt. A patient with heart
   failure has the fluid restriction reinforced instead, with the signs of dehydration to recognise,
   and the salt restriction emphasised.
6. **The pain management review** follows a stopped NSAID 2 to 4 weeks later: what it was taken
   for, and the alternatives. Paracetamol starts there where the patient takes none.
7. **After the diagnosis** the routine collections follow the action plan of that day's stage and
   albuminuria ([chapter 5](05-pathology.md#which-tests-are-done-when-monitoring)). Before it the
   patient is monitored and treated as one without kidney disease.

A patient whose type 2 diabetes is found in the same history has both managed (8 of the 12,000).
Each course is played until it has read what the other did. The day the diabetes is found on is
chosen beside the kidney course as it would be without the diabetes, so that nothing which follows
from finding it can move the routine collection it is found at.

**By the urine albumin** (`cohort/kidney_albuminuria.py`, `cohort/albuminuria_level.py`; ruled
2026-12-24: "Document CKD according to KDIGO", and 2026-12-25). A urine albumin/creatinine ratio
(uACR) of 3.0 mg/mmol or more that lasts three months is kidney disease whatever the eGFR. Every
adult without kidney disease who has the ratio each year is followed for it: everyone with type 2
diabetes, 0.15 of those with high blood pressure and no diabetes when the history begins, and in a
remote community an adult who had post-streptococcal glomerulonephritis as a child, and in some
years its other Aboriginal and Torres Strait Islander adults ([above](#in-a-remote-community)). That
is 1,318 of 12,000 adults in a city (seed 4).

With high blood pressure alone the ratio is raised on one test in 13%, more often with age, as the
National Health Measures Survey 2022–24 has it; a factor by age and sex is fitted to that
(`[onset.albuminuria.hypertension_factor]`). An eighth of the usual ratios of 3.0 or more are 30 to
200 (Li et al. 2025: 13.2% of first raised ratios are above 30).

A first raised ratio is repeated at about three months for 0.30 (Li et al. 2025: 30.3% within 6
months) and left to the next yearly one for the rest; the review of those results says "uACR raised:
repeat uACR in 3 months, CKD if it stays raised" where the GP repeats. Two raised ones three months
apart, with none under 3.0 between them, make the diagnosis: "CKD G2 A2 by KDIGO, cause not
established". 0.1 are passed over until the next raised routine ratio, and the note then names the
results that were not acted on. The note names the patient's diabetes, high blood pressure, heart
failure and illness of childhood as what to consider, asks for an ultrasound and a urine microscopy,
and treats as above. Of the 12,000, 147 are found so, and 19 of them start an ACE inhibitor or ARB.
A patient whose eGFR also crosses 60 has one course that reads both tests, and the first rule met
makes the diagnosis (58 of the 365 by the ratio).

Of those whose usual ratio is 3.0 or more when the history begins, 0.25 have the kidney disease on
record already, at stage G1 or G2 (49 of the 12,000). It is dated up to 5 years before, and their
medicines are as they were drawn.

The adults who had glomerulonephritis as a child keep what was built for them: 0.55 are repeated,
none is passed over, and none is known at the start. Their urine shows red cells in 13% of men and
19% of women, as Hoy 2012 counted; nobody else's does.

The GP refers to a nephrologist by KDIGO's criteria (`cohort/kidney_referral.py`; ruled 2026-12-24):
a ratio that stays above 70 mg/mmol, one that stays at 30 or more with red cells in the urine, or an
uncertain cause. As no note calls a cause established, "uncertain" is read as none of diabetes, high
blood pressure and heart failure on the problem list. Of 308 adults who had glomerulonephritis as a
child and a recorded Aboriginal or Torres Strait Islander status, in twelve cohorts of four
communities, 172 were referred ([chapter 6](06-documents.md) has the letter). In a city only a ratio
that stays above 70 leads to a referral: 4 of the 12,000.

## Atrial fibrillation found during the history

It is found in about 24 patients of a default cohort of 3,000, in 16 by the GP and in 8 by a
hospital (163 and 75 of 30,000, seed 4). The parameters are in `[onset.atrial_fibrillation]`, the
code in `cohort/onset_age.py`, `cohort/fibrillation*.py` and `cohort/coagulation.py`, and the
rulings of 2026-12-29 to 2027-01-02 in [chapter 10](10-rulings.md). The figures below are of 100,000
adults with the prevalence of the population (seeds 4 to 8), of whom 2,590 have atrial fibrillation:
the GP finds 452 in the history and a hospital 234.

1. **When it began.** Who has it on the last day is drawn by prevalence as before. The year it began
   is drawn from the new diagnoses a year at each age and sex, read backwards from today: England's
   general-practice rates (Mendonça et al. 2020) times 1.35 for Australia, less those who had it
   before and those who have died since (0.07 a year). By these rates 36% of all who have it were
   diagnosed within the three years.
2. **Who finds it** (ruled 2027-01-01, by the practice's suburb; judgements: no source has the
   shares by area). In the major cities the GP 0.45, an emergency department that sends the patient
   home 0.15, a hospital that admits them for it 0.15, and a hospital during another admission 0.25;
   elsewhere 0.60, 0.15, 0.10 and 0.15. Until the Bureau of Statistics' remoteness area is in the
   suburb list, every practice counts as elsewhere. A GP's patient under 65 with symptoms, a
   hospital's under 65, and 0.45 of those found during another admission (at an operation or a heart
   attack, which no cohort has) are given a day before the history. The GP's patients have a mean
   age of 74.6, the hospital's of 75.8.
3. **The GP's visit.** 0.4 have no symptoms and an irregular pulse at a visit for something else; the
   others have palpitations, breathlessness on exertion, tiredness or dizziness. The ECG is done in
   the practice that day and is in the note. The rate is 110 or less, because a faster one goes to
   hospital. From 90 a medicine for it starts ([chapter
   4](04-medicines.md#medicines-of-a-new-atrial-fibrillation)).
4. **The tests** not done in the last 90 days: a full blood count, kidney and thyroid function, and
   where the stroke score is 1 or more liver function and a coagulation profile. Blood is collected
   1 to 3 days later. The note names each result outside its interval and says what is done about
   it. Only a clear abnormality is asked for again at six weeks (17% of patients): one further beyond
   its limit than 1.65 times the variation within a healthy person, or an eGFR below 60 where no
   kidney disease is known (ruled 2027-01-01; `cohort/repeats.py`). Nothing waits for it.
5. **The decision**, 4 to 8 days after the diagnosis. The note counts the stroke risk (CHA2DS2-VA)
   and the bleeding risk (HAS-BLED) with their items. An anticoagulant starts for none at a stroke
   score of 0, for 0.2 at 1, for 0.85 at 2 or more and for 0.63 from 85; where the bleeding score is
   the higher the odds are 0.53 of that. Of the GP's 448 patients 312 start one (70%); against a higher
   bleeding score the note says that the risk was weighed against the benefit. Where none starts the
   note says why: the score, the bleeding risk, or from 85 the risk of bleeding with a fall, or that
   the patient prefers not to. A regular NSAID stops with the start, and **the pain management
   review** follows 2 to 4 weeks later, as at a [new kidney
   disease](#chronic-kidney-disease-found-during-the-history).
6. **The echocardiogram** is reported 2 to 6 weeks after the diagnosis, however recent the last one
   (ruled 2027-01-01), and looks for an atrial thrombus. What an earlier one found is still there.
   The routine one of heart failure is then not done for 24 months. **The review** follows within
   two weeks of the report. It repeats the report's conclusion and acts on it: a referral for a severe aortic
   stenosis, a cardiology review for a reduced ejection fraction (ruled 2026-12-30).
7. **A hospital's find** (`[onset.atrial_fibrillation.hospital]`, `cohort/fibrillation_stay.py`)
   stands in place of steps 3 to 5 or a part of them. The rate has a median of 111 (quartiles 98 and
   125). Of those who come for it the GP has sent in 0.3 in a city and 0.5 elsewhere, that day, at a
   rate over 110. The others' rates are lower (a median of 105 in a city, 97 elsewhere), so that of
   all who come for it 72% are at 100 or more, as published (ruled 2027-01-02). The department keeps
   them 4 to 8 hours; an admission lasts 1 to 5 nights and includes the echocardiogram; at another
   admission it is found on day 1 to 3. Who gets an anticoagulant is as in step 5. Of those whose
   stroke score is above the bleeding score the hospital starts it in 0.6, or 0.8 if admitted for
   it, and leaves the others to the GP; during a stay for an acute kidney injury or heart failure it
   starts none, and the GP waits until 28 days after the discharge to test the kidneys. The GP sees
   the patient 3 to 10 days later. 0.88 then still take an NSAID that the hospital stopped. In 0.55
   a summary for another illness names it among the diagnoses; in the rest it is in the clinical
   course alone.
8. **A slow pulse** (`[onset.atrial_fibrillation.slow]`, `cohort/fibrillation_slow.py`; ruled
   2027-01-02) has a consequence. At a first pulse of 40 to 49 the GP reviews the medicine for the
   rate and takes the pulse again within two weeks. Where it is still below 50, a medicine at its
   starting dose stops and a higher dose is reduced; with heart failure the GP first calls the
   cardiologist. Below 40 the medicine stops that day, the GP does an ECG, and asks for
   electrolytes, thyroid function (each unless it is recent) and a cardiology review ("?AV block").
   After a pulse of 50 or more a slow one is a new one. 7.2% of later pulses are below 60, as
   published, 1.0% below 50 and 0.2% below 40. Of 1,048 patients 48 have a slow one, and 10 of them
   take a medicine for the rate; of those none was still slow at the next visit, and two in another
   150,000 adults were.
9. **Where the history ends first**, what was to come after the last day is not there: a patient
   found in the last week has the first note and no decision.

Nothing shows it early: before the diagnosis there is no irregular pulse in a note, no anticoagulant
for it and no line on the problem list. A patient whose diabetes or kidney disease is found in the
same history has all of them managed. What is left out is in [chapter 11](11-limitations.md#adults).

## A glomerular disease found during the history

IgA nephropathy can show in an adult during the history (`cohort/glomerular*.py`,
`data/glomerular.toml`; ruled 2026-12-27, built the same day; issue 120, part D, step D1). It comes
at its published rate, 1.41 new cases a year per 100,000 adults (every biopsy of a Queensland adult,
2002 to 2011), spread by age and sex as in the United Kingdom's registry (median 41, 71% men). At
that rate about one default cohort in fourteen has a patient with it. `--glomerular-disease N`
multiplies the rate, up to 1,000, for a user who needs such patients. ANCA-associated vasculitis,
the second disease of the design, is [below](#anca-associated-vasculitis).

A resident of a remote community does not have it (no rate was found), nor does a patient with
kidney disease on record or found by the eGFR in the history, with an admission, or with diabetes
found in the history. So the cohort has about 0.85 of the cases that the rate gives.

The course, each step some days or weeks after the last ([chapter
6](06-documents.md#which-documents-and-when) has the documents):

1. **The first visit**: visible blood with a sore throat (1 in 4), or blood and protein on a dipstick
   at a visit for blood pressure. The GP asks for the urine's microscopy, uACR, EUC, FBC, C3, C4,
   ANCA, anti-GBM and an ultrasound.
2. **The results**: dysmorphic red cells, casts in 3 of 10, normal antibodies. The GP refers and stops
   an NSAID. EUC and uACR again four weeks later.
3. **The nephrologist** plans a biopsy, and writes again with its result and the Oxford score. No
   document names the disease before that letter; until then it is "to be considered".
4. **The visit about that letter**: IgA nephropathy and chronic kidney disease go on the problem list,
   with KDIGO's stage. An ACE inhibitor or ARB starts at its lowest strength in 0.86 of those who
   take none, have a potassium under 5.0 and a systolic pressure of 100 or more.
5. **A third letter** three to five months later: prednisolone for nine months in 0.4 of those whose
   uACR is still above 70 mg/mmol after 90 days of the ACE inhibitor or ARB, with an eGFR of 30 or
   more, no diabetes and no SGLT2 inhibitor ([chapter 4](04-medicines.md#medicines-of-iga-nephropathy)); otherwise an SGLT2
   inhibitor where the PBS pays for one, which 0.4 then start.

The first tests are collected on the working day after the first visit. The first ultrasound never
has a solid lesion or an obstruction, which would stop the biopsy. A urine culture sent for something
else shows red cells too from then on, and none is sent in the two weeks before the first visit or
until its results are known.

The usual eGFR lies on one line through the whole history, falling by 2.4 a year, and stays at 30 or
more. A patient with an earlier result had one of 70 or more on the first day, so no low result was
passed over. The uACR is raised from the first visit on. High blood pressure in 65% shows in the
readings, and is a line of the problem list only where it was one before.

Of 20,000 adults at 1,000 times the rate (seed 20), 592 have it: 65% men (the cohort has more women
than men in its older ages), a median age of 45, visible blood first in 24%, a first eGFR with
quartiles of 74, 82 and 90 (27 patients under 60) and a first uACR of 47, 109 and 265 mg/mmol. Of
the 464 whose third letter was written, 75 were given prednisolone (16%). The drawn patients are in
`out/review/glomerular_iga_examples.md`.

### ANCA-associated vasculitis

The second disease of the design (`cohort/vasculitis*.py`, `[anca]` in `data/glomerular.toml`; ruled
and built 2026-12-27; step D2). It comes at 1.18 new cases a year per 100,000 adults (0.93 per
100,000 people in rural and regional Victoria, 2013 to 2021, all taken as adults), by age and sex
(median 68, 56% men), times the same `--glomerular-disease N`: about one default cohort in twelve
has a patient with it, and one in six a patient with either disease. The same people are left out as
for IgA nephropathy, who are more among the old: the cohort has about 0.7 of the cases that the rate
gives.

1. **The first visit**: 3 to 12 weeks of tiredness and weight loss with aching joints; a bleeding
   nose in 28%, a cough in 42%, a rash on the shins in 11%. The GP asks for EUC, LFT, FBC, CRP and the
   urine's microscopy, collected the next working day.
2. **The result is reported that day**: a creatinine 2 to 5 times the patient's own, a CRP of 14 to
   107 mg/L, a haemoglobin of 84 to 105 g/L. The urine's microscopy, with red cells and casts, is
   reported 2 to 3 days after the collection, when the patient is in hospital; the second visit has
   a dipstick.
3. **The second visit**, the working day after: the GP speaks to the renal registrar, adds ANCA and
   anti-GBM to the sample and sends the patient to hospital. The note says "?ANCA vasculitis". An
   NSAID and an SGLT2 inhibitor stop for good; an ACE inhibitor or ARB, a diuretic and metformin are
   withheld.
4. **The antibodies** come to the practice 3 to 7 days after the sample, while the patient is in
   hospital: anti-MPO (59%) or anti-PR3 raised, 10 to 100 IU/mL, the other and anti-GBM normal.
5. **The discharge summary**, 8 to 16 days after the admission, is the first document that names the
   disease: the biopsy, methylprednisolone, the first rituximab, the creatinine at its highest and
   at the discharge, and the medicines ([chapter 4](04-medicines.md#medicines-of-anca-associated-vasculitis)).
6. **The visit after it**, within a week: the disease goes on the problem list.
7. **EUC, FBC and CRP** every 2 weeks for 3 months, then monthly to 6 months. The nephrologist
   writes at 6 to 8 weeks, when what was withheld comes back if the latest eGFR on file allows it
   by the medicine's own limit (and a potassium under 5.0 for an ACE inhibitor or ARB), and at 6
   months. Neither letter is written on a day of these tests or the day after one: it quotes the
   results on file, and a laboratory can take until the next day to report.
8. **The kidney review**, the first visit 90 days or more after the admission, on a day with no
   result still to come: with an eGFR still under 60, chronic kidney disease goes on the problem
   list with KDIGO's stage, as following the vasculitis. No search for a cause, and no ultrasound.

The creatinine is 0.5 to 0.8 of its highest at the discharge, and settles over three months at a
level drawn between that and the patient's own. Nobody stays on dialysis: the usual eGFR settles at
15 or more, and no kidney failure goes on record. No other nephrologist writes about the low
results, and no yearly review of a routine collection before the kidney review is written (a later
one can still take the illness's low results for news, issue 159).

Of 20,000 adults at 1,000 times the rate (seed 20), 696 have it: 53% men, a median age of 65, a
first creatinine with quartiles of 200, 251 and 321 umol/L (an eGFR under 15 in 26%), and chronic
kidney disease at the kidney review in 424 of 623 (68%), none at stage 5. Of the medicines
withheld, 91 of 100 ACE inhibitors or ARBs and 21 of 34 metformins came back. The drawn patients are
in `out/review/glomerular_anca_examples.md`.

## The cause of advanced kidney disease

About 78 of the 2,400 adults of a default cohort have kidney disease on record before the history
and either kidney failure or an eGFR below 30 (391 of 12,000, seed 4). These are the patients the
cohort's nephrologist writes about, and the ones a source gives causes for. About one in seven of
them has a **named cause** (52 of the 391), and the younger the patient the likelier: all 5 of
those under 45, 14 of the 33 aged 45 to 64, 19 of the 113 aged 65 to 74, 14 of the 240 aged 75 or
more. The parameters are in `[kidney_cause]`, the code in `cohort/kidney_cause.py`, and the
rulings of 2026-12-19 and 20 in [chapter 10](10-rulings.md).

| Cause, at all ages | On dialysis | The same, Aboriginal and Torres Strait Islander | Not on dialysis |
|---|---:|---:|---:|
| Diabetic (not named) | 36% | 69% | 24.6% |
| A glomerular disease | 19% | 11% | 12.2% |
| Polycystic kidney disease | 5% | 0.5% | 5.4% |
| Reflux nephropathy | 2% | 1% | no figure: not drawn |
| Source | ANZDATA, new patients of 2025 (2020 for the last two rows) | ANZDATA, 2020–24 (2016–20) | CKD.QLD, nine Queensland kidney clinics |

**By age** (ruled 2026-12-20). Each share is multiplied by a factor of the patient's age when the
history starts: how much commoner the cause is at that age than at all ages, in a source that
gives ages (`[kidney_cause.by_age]`).

| On dialysis, age | 18–39 | 40–59 | 60–79 | 80+ |
|---|---:|---:|---:|---:|
| A glomerular disease | 1.90 | 1.09 | 0.76 | 0.58 |
| Polycystic kidney disease | 0.54 | 1.61 | 0.76 | 0.34 |
| Diabetic | 0.63 | 1.15 | 1.04 | 0.61 |

| Not on dialysis, age | 18–34 | 35–44 | 45–54 | 55–64 | 65–74 | 75–84 | 85+ |
|---|---:|---:|---:|---:|---:|---:|---:|
| A glomerular disease | 2.82 | 2.59 | 2.06 | 1.35 | 0.51 | 0.36 | 0.19 |
| Polycystic kidney disease | 4.68 | 2.35 | 1.69 | 0.84 | 0.34 | 0.47 | 0.30 |
| Diabetic | 0.38 | 0.68 | 1.19 | 1.67 | 1.14 | 0.82 | 0.45 |

The first table is from the adults who started dialysis or were transplanted in Australia and New
Zealand from 1989 to 2021 (ANZDATA; Wang et al. 2024), by their age then. The second is from one
of the Queensland clinics (Mahmood et al. 2017), whose paper shows cause by age only as pie
charts: the slices were measured by counting pixels, which gives the four percentages the text
prints to within one point. Reflux nephropathy has no age in any Australian source and keeps one
share. A patient at stage 5 who is not on dialysis takes the clinics' shares.

1. **With diabetes** the cause is diabetic in 0.71 of those with kidney failure and 0.54 of the
   others: the share of diabetic causes over the share of patients with diabetes in each source.
2. **Otherwise**, and for everyone without diabetes, each named cause has its share of the causes
   that are not diabetic (a glomerular disease 19 in 64 at kidney failure). What is left is
   hypertensive, other or uncertain.
3. **Which glomerular disease**, by the registry's new patients of 2025, weighted by how common
   the patient's age is for the disease and by the share of its patients who are of the
   patient's sex (ruled 2026-12-20). The ages are read as a normal distribution from the median
   and quartiles at the start of dialysis:

   | Disease | Share | Age: median (quartiles) | Men |
   |---|---:|---|---:|
   | IgA nephropathy | 0.326 | 44 (33–57) | 68% |
   | Focal segmental glomerulosclerosis | 0.216 | 51 (38–65) | 62% |
   | ANCA-associated vasculitis | 0.085 | 66 (54–75) | 52% |
   | Lupus nephritis | 0.053 | 39 (29–50) | 18% |
   | Membranous nephropathy | 0.042 | 59 (47–71) | 66% |
   | "Chronic glomerulonephritis", the rest | 0.278 | 55 (41–67) | 64% |

   The ages and sexes are a United States registry's, the one source with every type
   (O'Shaughnessy et al. 2015), and ANZDATA's for the last row (Wilson et al. 2019). So of the
   glomerular diseases of a woman of 35 lupus nephritis is about one in five, of a man of 35 one
   in forty, and of a woman of 80 one in a hundred; vasculitis is one in fifty at 35 and one in
   four or five at 80.
4. **On the record.** The named cause is a condition of its own, dated 5 to 25 years before the
   history, never after the kidney disease was recorded, nor before the 18th birthday unless the
   kidney disease was (a few patients of 18 to 20 have it from 15 to 17), and coded where the
   kidney disease is. A diabetic, hypertensive or uncertain cause is not a line: the
   nephrologist's letter reads it off the problem list, as it did before (ruled 2026-12-19).
5. **In the documents.** The letter states the named cause ([chapter 6](06-documents.md)), and the
   ultrasound of polycystic disease and of reflux nephropathy shows it. The letter suggests no
   SGLT2 inhibitor to a patient with polycystic kidney disease, lupus nephritis or ANCA-associated
   vasculitis, nor continues one for the kidneys: the PBS items for chronic kidney disease exclude
   them.
6. **Its medicines** (ruled 2026-12-20). Only lupus nephritis has any, on the medicine list from
   the day the cause was found:

   | Medicine | Not on dialysis | On dialysis |
   |---|---:|---:|
   | Hydroxychloroquine 200 mg daily (PBS 1512N) | all | a quarter |
   | Prednisolone 5 mg daily (PBS 1917X) | a half | two fifths |

   No Australian figure exists, and none anywhere for a patient not on dialysis. The shares on
   dialysis are a United States registry's (27.5% and 25% on hydroxychloroquine at the start and
   later, 51% and 39% on a corticosteroid); those off dialysis and the doses are judgements,
   hydroxychloroquine for everyone with lupus being the guideline (KDIGO 2024). Nobody has
   mycophenolate, azathioprine or a calcineurin inhibitor (15% on dialysis in that registry), so
   nobody has prophylaxis beside one. The other glomerular diseases have none: guidelines avoid
   immunosuppression below an eGFR of 30, and these causes were found 5 to 25 years ago. The
   research is `kidney_causes_advanced.md`.

**The patients with a named cause are still old**: a median of 66 years (it was 78 before the cause
followed age), where a registry's IgA nephropathy starts dialysis at 44. The registries give the age
at the start of dialysis; the cohort's patients mostly live with an eGFR below 30 in general
practice, and nine in ten of those are 65 or older, as in the community (a median of 81 in
Tasmania). At each age the share with a named cause follows the sources; there are few young
patients to have one. The cohort's dialysis patients are themselves still older than the registry's
(a median of 69 against about 65: issue 129) and nobody has a transplant (issue 127), which is where
the young patients with these diseases are. The redrawn examples are in
`out/review/kidney_cause_examples.md`.

## How conditions are coded

Every condition has an ICD-11 **Foundation entity** (not a crosswalk from another terminology).
The entities were read from WHO's ICD-11 API on 2026-11-28 and 29, and each title is in the
comment beside its code. Hypertension is 761947693 (BA00 Essential hypertension), as WHO indexes
"hypertension NOS"; dyslipidaemia is the block 5C80–5C8Z, as WHO indexes "dyslipidaemia NOS".
The concept keys are ReportTriage's, so its terminology maps them unchanged; the keys of the ten
further conditions are this project's own.

**Some conditions are left uncoded on purpose,** because "not yet coded" is a state a consumer
must handle. Such a row keeps its label and concept key, and its `coding` is null:

| Condition | Left uncoded | Source |
|---|---|---|
| Type 2 diabetes | 3% | Cited: in 84 Victorian general practices in 2021–22, the diagnosis was free text for 2.6% of patients with type 2 diabetes, 22.6% with CKD, 36.7% with asthma and 18.8% with COPD (Canaway et al., *BMC Med Inform Decis Mak* 2024;24:155, Table 1) |
| CKD, stage 5, dialysis | 23% | The same |
| Asthma | 37% | The same |
| COPD | 19% | The same |
| Every other condition | 15% | Judgement between the study's figures |

On 300 patients (seed 1), 368 of 452 conditions are coded. Set the shares to 0 in `[coding]` for
a fully coded cohort.
