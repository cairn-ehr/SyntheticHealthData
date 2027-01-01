# 5. Pathology and physiology

[Back to the guide](README.md)

This chapter covers how results are produced: each patient's usual values, how medicines and
disease move them, which tests are done when, and how the synthetic laboratory reports and flags
them. Children's tests are in [chapter 7](07-children.md). The parameters are in
`[laboratory]`, `[effects]`, `[hba1c]`, `[diabetes]`, `[monitoring]`, `[requests]` and
`[blood_pressure]` of `cohort.toml`; the code is `cohort/physiology.py`, `cohort/analytes.py`,
`cohort/equations.py`, `cohort/extras.py` and `cohort/monitoring.py`.

## The idea: one physiology, many measurements

Each adult has their own usual values (a *baseline*), drawn once: an eGFR and how fast it falls,
sodium, potassium, haemoglobin, liver enzymes, lipids, HbA1c, urine albumin/creatinine ratio,
and the usual values behind the six occasional tests. On each day blood is collected, a result
is the patient's usual value on that day, moved by their conditions and the medicines they take
that day, plus the variation every test has. So:

- results agree with each other (the creatinine and eGFR come from one kidney function; the four
  lipid results always add up);
- results follow the record (potassium rises after an ACE inhibitor is started, HbA1c falls
  after a GLP-1 receptor agonist);
- a medicine's effect builds over its first fortnight.

**Most effect sizes are illustrative.** The places where the cohort has been calibrated against
Australian measurements are named below; elsewhere the values are plausible starting points.

## What is measured

| Panel | Analytes |
|---|---|
| EUC | sodium, potassium, urea, creatinine, eGFR |
| FBC | haemoglobin, white cell count, neutrophils, lymphocytes, platelets |
| LFT | bilirubin, ALP, GGT, ALT, AST, albumin |
| Lipids | total cholesterol, triglycerides, HDL, calculated LDL |
| HbA1c | NGSP % first, then IFCC mmol/mol, because most Australian reports still lead with % |
| uACR | urine albumin/creatinine ratio (specimen: urine) |
| INR | INR |
| Coagulation profile | PT, INR, APTT, fibrinogen |
| Added now and then | thyroid function (TSH, with free T4 where there is thyroid disease or the TSH is out of range, as Medicare funds it), iron studies, vitamin D, vitamin B12, CRP, PSA |

Each result carries a LOINC code (without LOINC's names: the test names are the synthetic
laboratory's own), a UCUM unit, a reference interval and a flag. HbA1c in mmol/mol is sent
under LOINC 59261-8 and uACR under 32294-1, the terms in the RCPA SPIA chemical pathology
reference set (checked on CSIRO's Ontoserver, 2026-11-28).

## How results behave

- **Kidney function.** eGFR declines each year, faster in CKD and diabetes. Creatinine is derived
  from it by inverting the **CKD-EPI 2009 equation without its race coefficient**, which
  Australian laboratories report (LOINC 62238-1). An eGFR above 90 is reported as ">90". A
  patient without CKD starts above 70, so few measure below 60: CKD prevalence is calibrated to
  measured eGFR below 60, and the rest of the cohort must not add to it.
- **No eGFR before 18.** The creatinine is sent alone, as Australian laboratories do for children
  (Australasian Creatinine Consensus Working Group, *Med J Aust* 2012;197:224–5). The age is
  read from the recorded date of birth; the maintainer confirmed the age on 2026-12-03 (issue 57).
- **Potassium** rises with ACE inhibitors and ARBs (+0.15 mmol/L), mineralocorticoid antagonists
  (+0.35) and CKD stage (+0.1 at G3a to +0.8 at G5), and falls with loop (−0.25) and thiazide
  (−0.30) diuretics (illustrative).
- **Sodium** falls with thiazides (−3.0), loop diuretics (−1.0) and antidepressants (−1.0)
  (illustrative).
- **Haemoglobin** falls with CKD stage. **Albumin** falls a little in G4–G5.
- **Urea** rises as eGFR falls and on loop diuretics; on dialysis it is pre-dialysis high. Its
  usual level and its interval rise with age and differ by sex, as the AACB recommends.
- **INR** runs at about 2.5 on warfarin, and climbs there evenly from the patient's own over the
  first 14 days (ruled 2027-01-01; the even climb is illustrative). The report prints no reference interval and flags only
  a critical result (8.0 or more). The interval of people not anticoagulated (0.9–1.3) does not
  apply, and laboratories often do not know the indication for warfarin, so they cannot give a
  therapeutic range (the maintainer's ruling of 2026-11-28).
- **The coagulation profile** (`cohort/coagulation.py`) is asked for at a new AF where an
  anticoagulant is considered (ruled 2026-12-29). Its INR is about 1 without warfarin. PT is that
  INR times 11 seconds; APTT and fibrinogen vary around the middle of their intervals, about one in
  twenty outside (illustrative: no distribution was read). The LOINC codes are 5902-2, 14979-9 and
  3255-7, checked against release 2.83.
- **HbA1c** in diabetes starts from an untreated level and falls with each glucose-lowering class
  (below). NGSP % is derived from IFCC mmol/mol by the IFCC–NGSP master equation.
- **Lipids.** Statins lower LDL by about 45% and triglycerides a little. LDL is calculated by
  Friedewald by default, so the four results always agree; above a triglyceride of 4.5 mmol/L
  no LDL is reported. `[laboratory] ldl_equation = "sampson"` uses the Sampson-NIH equation
  instead, valid to 9.0. Most Australian laboratories still used Friedewald in 2025; some have
  moved to Sampson (Alfred Health from May 2024, Sonic's Hobart Pathology in 2024), and there is
  no national recommendation.
- **uACR** rises with CKD stage and diabetes, and falls with ACE inhibitors, ARBs and SGLT2
  inhibitors.

### How medicines move results

The fall in HbA1c on each class, as add-on therapy (`[effects.hba1c]`, illustrative):

| Class | Fall in HbA1c (mmol/mol) |
|---|---|
| DPP-4 inhibitor, SGLT2 inhibitor | 6 (about 0.5–0.7%) |
| Metformin, sulfonylurea | 8 (about 0.7%) |
| GLP-1 receptor agonist | 12 (about 1.1%) |
| Insulin | 14 (about 1.3%), titrated to no lower than 50 |

## Calibration against Australian measurements

### Diabetes

The untreated HbA1c, and the way diabetes moves lipids and albuminuria (`[diabetes]`: higher
triglycerides and uACR, lower HDL and untreated total cholesterol), are tuned so that the share
of diabetic patients meeting each RACGP goal on their latest result matches the ABS *National
Health Measures Survey 2022–24* for adults with known diabetes. Diabetic patients take a statin
with or without recorded dyslipidaemia (56% do).

| Goal | NHMS 2022–24 | Cohort (seed 3, 8,000 patients, 806 with diabetes) |
|---|---|---|
| HbA1c ≤ 7.0% (53 mmol/mol) | 50.9% | 52.6% |
| Total cholesterol < 4.0 mmol/L | 48.3% | 43.5% |
| Triglycerides < 2.0 mmol/L (fasting) | 69.2% | 64.9% |
| HDL ≥ 1.0 mmol/L | 80.6% | 81.5% |
| uACR < 2.5 (male), < 3.5 (female) mg/mmol | 63.2% | 64.6% |
| LDL < 2.0 mmol/L (fasting) | 45.2% | 49.7% |

A test holds every row to within 8 points. The LDL and triglyceride figures are the survey's
shares of the people who fasted (data cube Table 14.3). Its Table 15.3, which gives the other
rows, prints 29.3% and 46.2% for these two, because there the third of people who did not fast
count as not meeting the goal. Those were the targets until 2026-12-23, and to reach them the
cohort had triglycerides that were too high and an untreated LDL that was too low (issue 133).

Without a statin, the cohort's patients with diabetes now have a mean total cholesterol of 4.9
mmol/L and a mean LDL of 2.7; American adults with diabetes on no cholesterol-lowering medicine
had 5.0 and 3.0 (NHANES 2003–2012, Mercado et al., *PLoS One* 2018,
doi:10.1371/journal.pone.0193756). No Australian figure was found. An LDL below 1.2 with no statin
is still a little common: 8% of them, and about one in six under 45.

With the patients diagnosed during the history counted (since 2026-12-17), 52.5% of people with
diabetes are at or below 53 mmol/mol (20,000 adults, seed 4): 50.1% of the others and 76% of these.

**Australian norms, not American ones.** Well-controlled patients below 42 mmol/mol occur, as
they do in Australian practice with intensive treatment; an earlier floor at 42 was removed on the
maintainer's correction of 2026-11-27. Poor control occurs too.

### Blood pressure

A patient has a usual untreated pressure, each blood-pressure-lowering class taken before the day
lowers it by 9.1/5.5 mmHg (Law, Morris and Wald, *BMJ* 2009; a medicine started at the visit has not
lowered its reading), and each reading varies. The pressure is tuned so that 54% of treated patients
read below 140/90, as in May Measurement Month Australia 2017–2021 (53.2% to 54.7%; Carnagarin et
al.) and MedicineInsight 2017 (54.9% of diagnosed hypertension; Roseleur et al., *J Hypertens*
2021). The cohort gives 54–56%, with a mean of 135/80 on treatment, and a test holds it.

Nearly every patient with hypertension has a reading in the last year, where MedicineInsight
found 85.3%: the cohort's records are more complete than real ones there.

## Reference intervals and flags

The synthetic laboratory reports as an Australian one does:

| Analytes | Interval | Source |
|---|---|---|
| Sodium, potassium, creatinine, ALP, ALT, AST, GGT | Australasian harmonised intervals | AACB; Koerbin et al., *Clin Chem Lab Med* 2019 |
| Urea | By age and sex: men 3.5–8.0 under 50, 4.0–9.0 at 50–69, 4.5–10.0 from 70; women 3.0–7.0, 3.5–8.0, 4.0–9.0 | AACB recommendation (same paper), adopted by NSW Health Pathology among others |
| Lipids | Flagged at the AACB's harmonised decision limits (2018) | AACB guideline for harmonised lipid reporting: these are neither reference intervals nor treatment targets |
| uACR | Albuminuria from 2.5 mg/mmol in men, 3.5 in women | The laboratories' position statement (Johnson et al., *Med J Aust* 2012;197:224). The GP stages by Kidney Health Australia's 5th edition: A2 from 3.0, A3 above 30, for both sexes |
| Haematology, albumin, bilirubin | Common Australian values (lymphocytes 1.0–4.0, platelets 150–400, neutrophils 2.0–7.5, albumin 35–50) | No national intervals exist; NSW Health Pathology's haematology intervals differ (1.5–4.0, 150–450, 1.7–7.0) |
| PT, INR, APTT, fibrinogen | PT 9–13 seconds; INR 0.9–1.3 (none on warfarin); APTT 25–38 seconds; fibrinogen 1.7–4.5 g/L | PT, APTT and fibrinogen: Pathology Queensland's for adults, as two Queensland Clinical Guidelines print them (MN24.1-V13-R29, Table 31; MN26.13-V10-R31, there for pregnancy at any gestation). SA Pathology's differ (12–16, 24–38, 1.5–4.0) |
| TSH, free T4, ferritin, iron, vitamin D, B12, CRP, PSA | TSH 0.40–4.00 mIU/L; free T4 10–20 pmol/L; ferritin 30–200 ug/L (women), 30–300 (men); vitamin D 50 nmol/L or more; B12 150–700 pmol/L; CRP below 5 mg/L; PSA below 2.5, 3.5, 4.5 and 6.5 ug/L from 40, 50, 60 and 70 | Common among Australian laboratories. Ferritin below 30 is the threshold for iron deficiency in an adult (Garcia-Casal et al., Cochrane 2021); vitamin D from Nowson et al., *Med J Aust* 2012; PSA limits from Oesterling et al., *JAMA* 1993, a US community |

**Critical limits.** Sodium below 120 or above 155, and potassium below 2.8 or above 6.2 mmol/L,
are flagged critical (`LL`, `HH`) at the RCPA-AACB alert thresholds (a draft position statement
of August 2025, accepted by the maintainer on 2026-11-28). Critical limits for haemoglobin,
white cells, platelets and INR are the laboratory's own: no national ones were found.
ReportTriage's own limits differ (potassium 2.5 and 6.5), so a laboratory's critical flag and a
reader's band need not agree; that is a case a reader has to handle.

**By age.** A laboratory prints the interval of the patient's age, and so does this one, for the
analytes a child's tests measure (the maintainer's choice of sources, 2026-12-06): the full blood
count and urea by SA Pathology's adult and paediatric reference intervals (PUB-0816 v5, 30 July
2026), with its haematology alert limits under 18; sodium, potassium (the serum set) and
creatinine by the Australasian harmonised paediatric intervals (Tate et al., *Clin Biochem Rev*
2014), creatinine's to 19; potassium's alert limits under 6 months by the RCPA-AACB draft. HbA1c
has no interval under 18, and CRP is below 5 mg/L at every age. The other analytes keep the
adult's interval at every age, as none is measured in a child (issue 72). For an adult monitored
before 19 this changed the interval and the flag printed, not the value, but for urea under 18,
whose usual level is drawn within the interval of the age. A child's own values are in
[chapter 7](07-children.md#tests-and-their-reports).

**LOINC licence.** By the maintainer's ruling of 2026-11-27, the project uses LOINC **codes** but
distributes no LOINC content (names, descriptions, tables) until LOINC's licence is clarified.
Where a LOINC release is present locally, a test checks every code the cohort sends against it;
release 2.83 passed on 2026-11-30 ([docs/refdata.md](../../refdata.md#loinc)).

## Which tests are done when: monitoring

| Who | What | How often |
|---|---|---|
| Everyone | Routine collection with EUC | Annually, or as often as a condition below asks |
| Everyone | FBC and LFT with a routine collection | Annually (FBC more often in CKD G4–G5 and on warfarin) |
| Diabetes | Review with HbA1c | 6-monthly; 3-monthly in the first year after a diagnosis made during the history, yearly after remission |
| Heart failure | Review | 3-monthly |
| Diabetes, dyslipidaemia, or on a statin | Lipids | Annually |
| Diabetes or CKD; 0.15 of those with high blood pressure alone; in a remote community, post-streptococcal glomerulonephritis in childhood | uACR | Annually (it can wait for the next review: issue 146) |
| In a remote community, an Aboriginal or Torres Strait Islander adult with neither diabetes nor CKD | uACR | With a routine collection at a chance of 0.25, and 0.31 from 55, if none came in the 11 months before |
| IgA nephropathy found during the history | EUC, FBC and uACR, with C3, C4, ANCA (anti-MPO, anti-PR3) and anti-GBM, all normal; EUC and uACR again; EUC and uACR | The working day after the first visit; four weeks after the results; the week before the nephrologist's third letter |
| On prednisolone for it | EUC and FBC | Every 30 days for nine months |
| ANCA-associated vasculitis found during the history | EUC, FBC, LFT and CRP; ANCA (anti-MPO, anti-PR3) and anti-GBM added to that sample, a report of its own; EUC, FBC and CRP, once with a uACR | The working day after the first visit, reported that day; reported 3 to 7 days later; every 2 weeks for 3 months after the discharge, then monthly to 6 months |
| AF found by the GP during the history | FBC, EUC and thyroid function; LFT and a coagulation profile where the stroke score is 1 or more; each left out if done in the last 90 days | 1 to 3 days after the diagnosis; a panel with a clear abnormality again at six weeks ([chapter 3](03-conditions.md#atrial-fibrillation-found-during-the-history)) |
| On a direct anticoagulant started for it | EUC | With the routine collections, about once a year (292 to 438 days apart) or more often where another condition asks for it; about every six months (146 to 218 days) where the eGFR was 30 to 50 at the start |
| On warfarin | INR | Monthly; where it begins during the history, first daily for five days, twice weekly for two weeks and weekly for four (the CARPA manual; ruled 2027-01-01) |
| Starting an ACE inhibitor, ARB, MRA or diuretic | Electrolytes | 7–14 days after it starts |
| After hospital discharge | Electrolytes | 5–10 days after discharge |

**CKD follows Kidney Health Australia's colour-coded action plans** (*CKD Management in Primary
Care*, 5th edition, 2024), by eGFR category and the albuminuria category of the patient's usual
uACR at the start of the history (for kidney disease found during the history, from the diagnosis
and by its eGFR and uACR: [chapter 3](03-conditions.md#chronic-kidney-disease-found-during-the-history)):

| Plan | Who | Interval used |
|---|---|---|
| Yellow | G3a with A1; G1 or G2 with A2 | 12 months |
| Orange | G3b with A1; G3a or G3b with A2 | 135 days (within KHA's 3–6 months) |
| Red | A3 at any eGFR, or G4 | 60 days (within KHA's 1–3 months) |
| — | G5 | Monthly |

The day counts within KHA's ranges were confirmed by the maintainer on 2026-11-28.

## The added tests

In each year of the history a patient may have each of six tests with that year's first routine
collection (`[requests]`). They are drawn from streams of their own, so a collection's other
results are what they would be without them. On 6,000 patients (seed 5):

| Test | Tested in a year | Outside the interval | Evidence |
|---|---|---|---|
| Thyroid function | 34% of women, 20% of men; everyone on levothyroxine | TSH: 24% on levothyroxine; 7% of the rest above | 7.8 million Medicare thyroid tests in 2016–17; a quarter of people on thyroxine had an abnormal TSH (Empson et al., *Intern Med J* 2007); subclinical hypothyroidism in 5% (Walsh et al., *Med J Aust* 2016) |
| Iron studies | 20% of women, 12% of men | Ferritin below 30 in 23% of women under 50 and 1–3% of others | 6.7 million requests in 2017–18. The low-ferritin share is illustrative |
| Vitamin D | 21% of women, 11% of men; half with osteoporosis | 23% below 50 nmol/L | Gordon et al., *Med J Aust* 2020; ABS *Australian Health Survey: Biomedical Results for Nutrients* 2011–12 |
| Vitamin B12 | 8%; 15% on metformin | 1% below 150; 5% on metformin | BEACH 2015–16 order rates; metformin lowered B12 by 19% (de Jager et al., *BMJ* 2010) |
| CRP | 6–8% | 10% above 5 mg/L | BEACH 2015–16 order rates; illustrative |
| PSA | 12% of men (18% at 45–74) | 7% above the limit for age | 48% of men aged 50–69 tested in five years (Kohar et al., *Cancer Epidemiol* 2023) |

The shares tested are approximations from counts of tests, not measured shares of people: no
Australian table gives those. TSH on levothyroxine takes six weeks to settle; iron and transferrin
follow ferritin, and the saturation is calculated from the two so the four results agree.
Haemoglobin does not yet follow iron stores. The GP's progress note quotes the added tests of the
year before it and acts on those outside their interval ([chapter 6](06-documents.md)).
