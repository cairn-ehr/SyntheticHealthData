# Evidence for children's ADHD medicine doses: product information, PBS items, dispensing, review guidance

Research date: 2026-12-07 (PBS December 2026 schedule). Cohort year represented: 2025. The doses a paediatrician
starts and titrates a child's ADHD medicine at, and the PBS item of each strength.

## How to read this file

- **How read** column: `full text` = I read the document or data file itself; `search summary` = I read a search or
  fetch summary of the page, not the page; `derived` = my arithmetic on figures read from the sources.
- **Not found** means no source could be reached or none exists in what I searched.
- PBS items come from the PBS public data API, December 2026 schedule (schedule_code 4754, effective 2026-12-01),
  https://data-api.health.gov.au/pbs/api/v3/items?schedule_code=4754&drug_name=..., and each held code was checked on
  https://www.pbs.gov.au/medicine/item/<code>, both read 2026-12-07. The PBS legal-instrument form is e.g.
  "Tablet containing methylphenidate hydrochloride 18 mg (extended release)"; the cohort keeps its own wording
  ("Tablet (modified release) 18 mg").
- Where a value is a judgement, it says so.

## 1. Starting doses and steps, from the product information

| Finding | Source | How read | What the cohort takes | Confidence |
|---|---|---|---|---|
| Methylphenidate modified release (Concerta): "The recommended starting dose ... for patients who are not currently taking methylphenidate ... is 18 mg once daily." Children over 6 and adolescents: dosage "may be adjusted in 9 mg increments between 18 mg and 36mg and consecutively in an 18mg increment to a maximum of 54 mg/day ... at approximately weekly intervals". 72 mg/day is for adults only and there is no 72 mg tablet in Australia. "Patients should be reviewed at least annually." | Concerta Australian PI, revised 24 March 2026, https://assets.jnjlabels.com/innovativemedicine/apac/australia/concerta-pi.pdf, read 2026-12-07 | full text | Ladder 18, 27, 36, 54 mg a day, one tablet each morning; the first step is 18 mg | High |
| Lisdexamfetamine (Vyvanse): "30 mg once daily in the morning is the recommended starting dose"; increments "of 20 mg in intervals no more frequently than weekly"; "patients may begin treatment with 20 mg"; "The maximum recommended dose is 70 mg/day"; "not been studied in children under 6" | Vyvanse PI, revised 1 April 2026, https://www.medsinfo.com.au/api/documents/Vyvanse_PI?format=pdf, read 2026-12-07 | full text | Ladder 20, 30, 40, 50, 60, 70 mg; the first step is 20 mg, the lowest start the PI allows (the maintainer's rule: the lowest recommended starting dose). The 10 mg steps follow the AADPA/TGA factsheet "titrate by 10-20 mg weekly" (section 4) | High for the doses; the 20 mg start is the maintainer's choice among two the PI allows |
| Dexamfetamine: "Not recommended for children under 3 years of age. In children over 3 years of age start with 2.5 mg daily. Then the daily dosage may be raised in 2.5 mg increments, at weekly intervals ... up to a maximum of 40 mg daily in two divided doses." The 5 mg (age 6 to 12) and 10 mg (12 and over) starts are for narcolepsy only | Aspen Dexamfetamine PI, page text at https://www.safetyandquality.gov.au/medicine-finder/aspen-dexamfetamine, read 2026-12-07 (revision date not captured) | full text | Ladder 2.5 to 20 mg a day in 2.5 mg steps at every age, taken as 5 mg tablets (half tablets) in two doses. **The 20 mg ceiling is a judgement**, below the PI's 40 mg, as a child's usual dose; kept by the maintainer on 2026-12-08 ("not at this stage") | High for the start and steps; the ceiling is a judgement |
| Atomoxetine (Strattera): up to 70 kg, "initiated at a total daily dose of approximately 0.5 mg/kg and increased after a minimum of 3 days to a target total daily dose of approximately 1.2 mg/kg"; after 2 to 4 more weeks up to "a maximum of 1.4 mg/kg"; "maximum ... 1.4 mg/kg or 100 mg, whichever is less". Over 70 kg: start 40 mg, target about 80 mg after at least 3 days, maximum 100 mg. Once daily, or split morning and late afternoon | Strattera PI, revised 10 January 2024, https://medsinfo.com.au/api/documents/Strattera_PI?format=pdf, read 2026-12-07. The PBS brands now (APO-Atomoxetine, Atomoxetine Sandoz) have the same dosing, read as a search summary | full text | `mg_per_kg` [0.5, 1.2], `max_mg_per_kg` 1.4, `max_mg` 100, `adult_kg` 70, `adult_mg` [40, 80]; the steps are the capsules, the first the smallest (10 mg) | High |

## 2. PBS items

All General Schedule, Authority Required (atomoxetine Authority Required, Streamlined; restriction codes 7876 initial,
7890 continuing). Maximum quantity and repeats from the December 2026 schedule.

| Medicine | Strength (mg) and PBS item | Max quantity | Repeats |
|---|---|---|---|
| Methylphenidate modified release | 18 2387P; 27 2172H; 36 2388Q; 54 2432B | 30 | 5 |
| Lisdexamfetamine | 20 11884L; 30 10486X; 40 11898F; 50 10474G; 60 11897E; 70 10492F | 30 | 5 |
| Dexamfetamine | 5 1165H, the only item (ADHD or narcolepsy) | 100 | 5 |
| Atomoxetine | 10 9092M; 18 9093N; 25 9094P; 40 9095Q; 60 9096R | 56 | 5 |
| Atomoxetine | 80 9289X; 100 9290Y | 28 | 5 |

Methylphenidate "Attention deficit hyperactivity disorder". Temporary imported Swiss Concerta items during the
shortage (14857Y 18 mg, 14862F 36 mg, 14871Q 54 mg) are not used. All four items the cohort held before are correct.

## 3. Dispensing by strength (all ages)

PBS Date of Supply, July 2025 to June 2026, section 85 including under co-payment,
https://www.pbs.gov.au/statistics/dos-and-dop/files/dos-jul-2025-to-jun-2026-phrmcy-type.csv, read 2026-12-07, full
text. There is no age split. Methylphenidate is skewed by the 2025-26 shortage (imported-stock items included).
The methylphenidate and lisdexamfetamine shares are the weights of the step a child's dose settles on
(`[paediatrician.settled]` in child_letters.toml, rounded to sum to 1): a child starts at the first step and is
titrated up to it. Atomoxetine's shares are not used, as it is dosed by weight.

| Medicine (total supplies) | Share of supplies by strength |
|---|---|
| Methylphenidate MR (620,767) | 18 mg 11.8%; 27 mg 22.7%; 36 mg 36.8%; 54 mg 28.6% |
| Lisdexamfetamine (3,152,100) | 20 mg 12.9%; 30 mg 21.6%; 40 mg 23.5%; 50 mg 20.1%; 60 mg 10.9%; 70 mg 11.0% |
| Dexamfetamine 5 mg (1,361,844) | one strength |
| Atomoxetine (123,289) | 10 mg 12.3%; 18 mg 9.2%; 25 mg 18.3%; 40 mg 25.0%; 60 mg 11.1%; 80 mg 16.3%; 100 mg 7.6% |

## 4. Titration and review guidance

| Finding | Source | How read | What the cohort takes | Confidence |
|---|---|---|---|---|
| Rec 5.1.5: "The treating clinician should review progress regularly during the dose-titration period"; "small increments may be made at weekly, biweekly or monthly intervals ... When dosage response has been optimised, monitoring every few months". Rec 5.7.6: "measure height every 6 months; ... weight 3 and 6 months after starting treatment and 6 months thereafter". Rec 5.7.7: heart rate and blood pressure "before and after each dose change and every 6 months". Rec 5.9.1: medication "reviewed ... at least once a year" | AADPA, Australian Evidence-Based Clinical Practice Guideline for ADHD (2022, January 2026 update), https://aadpa.com.au/wp-content/uploads/2026/01/Australian-Clinical-Practice-Guideline-For-ADHD-Updated-January-2026.pdf, read 2026-12-07 | full text | Reviews are frequent while titrating, then every few months, at least yearly | High |
| Lisdexamfetamine "titrate by 10-20 mg weekly"; dexamfetamine "Titrate in 2.5 mg steps every 5-7 days"; atomoxetine to 1.2 mg/kg/day "after 7 days"; "Initial frequent reviews are recommended" | AADPA/TGA medication shortage factsheets, February 2026, https://aadpa.com.au/wp-content/uploads/2026/03/TGA_FSs_Medication_ALL_23022026_final.pdf, read 2026-12-07 | full text | Titration visits 14 to 28 days apart (`titration_days`), a judgement within AADPA's "weekly, biweekly or monthly"; the factsheet's weekly steps are not followed | High |
| Monitoring "more regular in the early stages of treatment, then at least every six months" | RCH Kids Health Info, ADHD fact sheet, reviewed April 2026, https://www.rch.org.au/kidsinfo/fact_sheets/Attention_deficit_hyperactivity_disorder_ADHD/, read 2026-12-07 | search summary | Same direction as the AADPA guideline | Medium |

## 5. A ceiling by weight for the stimulants (read 2026-12-08)

The maintainer, 2026-12-08: "A per weight calculated paediatric dose usually has the full adult dose as the
ceiling"; the stimulants are to have a per-kg ceiling under it.

| Finding | Source | How read | What the cohort takes | Confidence |
|---|---|---|---|---|
| "Considerations for children and young people": "In general, doses of more than 2 mg/kg/day of any methylphenidate preparation are not required for children and young people"; "In general, doses of more than 1 mg/kg/day of lisdexamfetamine are not required ..."; "In general, doses of more than 0.75 mg/kg/day of dexamfetamine are not required ...". Each "is dosed based on effect and tolerability, however higher doses may impact growth". Daily maxima for continuation prescribers: methylphenidate 108 mg, lisdexamfetamine 70 mg, dexamfetamine 50 mg | NSW Health, Criteria for the management of medicines for Attention Deficit Hyperactivity Disorder (ADHD) by continuation prescribers, SHPN (OCHO) 260998, November 2026, https://www.health.nsw.gov.au/adhd/Factsheets/criteria-adhd-management-prescribers.pdf, read 2026-12-08 | full text | `max_mg_per_kg` 2, 1 and 0.75, read as a ceiling though the source says "in general ... not required" (the maintainer, 2026-12-08: "for the purpose of our synthetic health data generation, probably yes"); the top step is the adult cap above it | High for the figures; reading them as a ceiling is the maintainer's ruling |
| Older and other figures, not taken: Queensland's Stimulant Prescribing Code (explanatory notes, 2014) "not to exceed 1 mg/kg/day for dexamphetamine ... or 2 mg/kg/day for methylphenidate", and "a mg/kg dosing regime is not recommended for lisdexamphetamine"; a Western Sydney chart review's "high dose" (methylphenidate > 2 mg/kg/day, dexamphetamine > 1 mg/kg/day); AMH and Therapeutic Guidelines (immediate-release methylphenidate 1 mg/kg/day) | https://www.gphq.com.au/wp-content/uploads/2017/05/stimulant-prescribing-code-explanatory-notes-march-2014.pdf; https://pubmed.ncbi.nlm.nih.gov/32300972/; AMH and TG as summarised at https://psychscenehub.com/psychinsights/summary-of-the-australian-evidence-based-clinical-practice-guideline-for-adhd-2 | search summaries | Not used: NSW's is current and covers all three | Medium |

## Not found

- An RCH clinical practice guideline on ADHD (the page returned 404).
- State guidance fixing a paediatrician's review interval once a child is stable.
- A set number of weeks between titration visits.
- Not checked: state stimulant permit rules; PBS conditions on the age at diagnosis.
