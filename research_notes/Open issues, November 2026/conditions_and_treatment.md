# Research: conditions to add to the synthetic Australian general-practice cohort

Researched 2026-11-28. Target year for every suggested parameter: calendar 2025. Nothing in the repository was edited.

## How to read this file

- "How read" says what was actually opened in this session: **full text** (PDF, HTML, PMC XML or ABS workbook read directly), **abstract** (PubMed abstract only), **snippet only** (a figure seen only in a web-search result; the page itself could not be opened), or **derived** (computed here from figures that were read; the arithmetic is shown).
- Hosts that could not be opened from this session: aihw.gov.au, nps.org.au, safetyandquality.gov.au, health.gov.au, heart.bmj.com, heartlungcirc.org, europepmc.org, and the Medicare item statistics site (returned "Service Unavailable"). PMC article pages are behind a challenge page, but PMC XML through NCBI E-utilities works.
- PMIDs and DOIs listed in section 10 were each checked against PubMed in this session (title, first author, journal, year), unless marked otherwise.
- Two caveats apply to every "PBS 2025" row: (1) the numbers are **months of supply ÷ 12 = patient-years**, not persons, computed from the PBS Date of Supply files with the repository's own `pbs_trend` functions (60-day items counted double); (2) PBS data miss private and over-the-counter supply (aspirin, paracetamol, ibuprofen, pharmacy salbutamol, pharmacy PPIs, vortioxetine, agomelatine).
- Population scaling 2022 to 2025: ABS National Health Survey 2022 person counts were multiplied by 1.06. That growth figure is recalled, not checked in this session; replace it with the ABS estimated resident population ratio the project already uses.

---

## 1. BEACH 2015–16: rank and rate of each problem (question a)

Source for every row: Britt H, Miller GC, Henderson J, et al. *General practice activity in Australia 2015–16*. General practice series no. 40. Sydney University Press, 2016. Tables 7.3, 7.4, 7.6, 14.1. 97,398 encounters, 150,279 problems, April 2015 to March 2016. PDF: https://www.sydney.edu.au/content/dam/corporate/documents/faculty-of-medicine-and-health/research/research-collaborations-networks-and-groups/40general-practice-activity-in-australia-2015-16.pdf (handle hdl.handle.net/2123/15514). **Full text read.**

Rank in "all problems" (Table 7.4) counts non-disease entries too (check-up, immunisation, prescription, test results). Rank in "chronic problems" is Table 7.6.

| Condition (BEACH label) | Rate per 100 encounters (95% CI) | Rank, all problems (Table 7.4, top 35) | Rank, chronic problems (Table 7.6, top 30) | New as % of contacts | Suggested use | Confidence |
|---|---|---|---|---|---|---|
| Hypertension (already modelled; reference) | 7.5 (7.0–7.9) | 1 | 1 | 5.3 | reference point | high |
| Depression | 4.2 (4.0–4.4) | 5 | 2 (depressive disorder 4.2) | 13.0 | add | high: tabled |
| Diabetes, all (already modelled) | 4.0 (3.8–4.3) | 6 | 3 | 5.5 | reference | high |
| Arthritis, all | 3.5 (3.3–3.7) | 7 | 4 (chronic arthritis 3.5) | 18.0 | – | high |
| Osteoarthritis (subset of arthritis, Table 7.3) | 2.6 (2.4–2.8) | not listed separately; would sit equal 11th with GORD | part of chronic arthritis | not tabled | add | high |
| Back complaint | 3.1 (2.9–3.3) | 8 | split in three: back syndrome with radiating pain 0.9 (rank 12); chronic back pain 0.5 (rank 21); back syndrome without radiating pain 0.3 (rank 29) | 23.9 | add as chronic low back pain; use 1.7 per 100 (sum of the three chronic groups) as the chronic share of the 3.1 | high for the rates; medium for which groups to sum |
| Lipid disorder (already modelled) | 3.0 (2.8–3.3) | 9 | 5 | 10.8 | reference | high |
| Gastro-oesophageal reflux disease | 2.6 (2.4–2.7) | 11 | 6 (oesophageal disease 2.6) | 13.2 | add | high |
| Anxiety | 2.2 (2.0–2.3) | 13 | 25 (anxiety disorder 0.5; most anxiety contacts are not coded chronic) | 16.9 | add | high |
| Asthma | 2.0 (1.8–2.1) | 14 | 7 | 22.7 | add | high |
| Atrial fibrillation (already modelled) | 1.3 (1.1–1.4) | 24 | 8 | 7.4 | reference | high |
| Osteoporosis | 1.0 (0.9–1.1) | 35 | 10 | 16.9 | **add: ranks above IHD, COPD, heart failure and CKD** | high |
| Hypothyroidism/myxoedema | 0.9 (0.8–1.0) | outside top 35 | 11 | 10.5 | **add: same rate as IHD and COPD** | high |
| Ischaemic heart disease | 0.9 (0.8–1.0) | outside top 35 | 13 | 9.6 | add | high |
| COPD | 0.9 (0.8–1.0) | outside top 35 | 14 | 15.1 | add | high |
| Heart failure (already modelled) | 0.5 (0.5–0.6) | outside top 35 | 20 | 13.8 | reference | high |
| Chronic kidney disease (already modelled) | 0.4 (0.3–0.4) | outside top 35 | 27 | 8.3 | reference | high |

Answer on hypothyroidism and osteoporosis: both rank high enough. Each is managed about as often as IHD or COPD and about twice as often as heart failure or CKD, which the project already models.

Table 14.1 of the same report (people aged 45–64 only; from the report's chronic-condition sub-study, methods in its Appendix 5; the data years were not checked) is useful for visit frequency and for conditions the ABS survey does not cover:

| Condition, age 45–64 | Prevalence among patients at encounters | Estimated population prevalence | GP visits in previous year | Times this problem managed per year |
|---|---|---|---|---|
| Depression | 22.0% | 12.2% | 7.9 | 2.0 |
| Osteoarthritis | 20.5% | 12.1% | 8.7 | 1.7 |
| Anxiety | 14.3% | 7.8% | 7.9 | 1.3 |
| Chronic back pain | 11.9% | 6.4% | 9.1 | 1.6 |
| GORD | 11.6% | 7.0% | 8.6 | 2.3 |
| Asthma | 8.8% | 5.7% | 6.4 | 1.5 |
| Hypothyroidism | 5.4% | 3.6% | 7.3 | 2.1 |
| Ischaemic heart disease | 4.9% | 2.6% | 9.9 | 1.8 |
| COPD | 3.7% | 1.8% | 10.3 | 2.1 |
| Osteoporosis | 2.7% | 1.6% | 9.7 | 2.3 |
| Hyperthyroidism | 0.7% | 0.6% | 7.0 | 2.3 |

---

## 2. Prevalence by age and sex (question b)

### 2.1 What ABS National Health Survey 2022, Table 3 covers

Source: Australian Bureau of Statistics, *National Health Survey 2022*, data cube NHSDC03, Table 3 "Long-term health conditions, by age and sex" (sheets 3.3 persons, 3.7 males, 3.11 females; proportions). https://www.abs.gov.au/statistics/health/health-conditions-and-risks/national-health-survey/2022 . **Full workbook read.** Self-reported, current and lasting 6 months or more. Age columns: 0–14, 15–24, 25–34, 35–44, 45–54, 55–64, 65+, plus 65–74, 75+, 18+.

| Condition | Covered? | Exact row label in Table 3 | Persons 18+ (%) | Males 18+ | Females 18+ | Persons by age 25–34 / 35–44 / 45–54 / 55–64 / 65–74 / 75+ (%) | Note for calibration | Confidence |
|---|---|---|---|---|---|---|---|---|
| Depression | yes | "Depression / feeling depressed" (under "Mood (affective) disorders"; total row "Total mood (affective) disorders") | 14.8 | 12.7 | 16.8 | 14.5 / 13.3 / 16.5 / 14.9 / 14.6 / 12.2 | Includes "feeling depressed"; all-ages figure 12.4%, about 1.5 times the GP-diagnosed estimate (8.0% of the population, Harrison 2017) | high for the label; medium as a measure of diagnosed depression |
| Anxiety | yes | "Anxiety disorders / feeling anxious, nervous or tense" (total row "Total anxiety related disorders", which adds panic, phobic, OCD, PTSD) | 18.8 (total 20.9) | 14.7 | 22.8 | 23.0 / 18.5 / 19.2 / 16.2 / 13.9 / 12.4 | All-ages figure 17.1%, about 3 times GP-diagnosed anxiety (5.8% of population, Harrison 2017) | high for label; medium as diagnosed anxiety |
| Osteoarthritis | yes | "Osteoarthritis" (under "Arthritis") | 10.6 | 7.9 | 13.2 | 0.7 / 2.6 / 10.2 / 16.7 / 25.5 / 30.0 | Agrees with GP-based 9.5% of population | high |
| Chronic low back pain | yes, broader | "Back problems (dorsopathies)" (includes sciatica, disc disorders, back pain not elsewhere classified, curvature of spine) | 19.9 | 21.1 | 18.8 | 12.8 / 18.9 / 20.3 / 26.9 / 27.3 / 27.8 | Broader than chronic low back pain: GP-diagnosed chronic back pain is 4.1% of population (Harrison 2017) and 6.7% of adult patients (González-Chica 2018). Suggest scaling the ABS row by about 0.3 if the model means GP-recorded chronic back pain | medium |
| Asthma | yes | "Asthma" | 11.5 | 9.2 | 13.8 | 9.9 / 12.9 / 12.0 / 11.9 / 11.7 / 11.9 | – | high |
| COPD | yes | "Chronic obstructive pulmonary disease (COPD)" (includes chronic bronchitis, emphysema, chronic airflow limitation) | 3.1 | 2.9 | 3.2 | 1.0 / 1.7 / 1.7 / 4.9 / 6.9 / 7.0 | – | high |
| Ischaemic heart disease | yes | "Total ischaemic heart diseases", with rows "Angina", "Heart attack", "Other ischaemic heart diseases". Includes people who say it is not current | 3.0 (angina 1.3; heart attack 2.2) | 4.2 | 1.9 | 0.2 / 0.6 / 2.2 / 3.5 / 6.5 / 13.7 | Males 65–74: 9.2%, 75+: 18.7%; females 3.8%, 8.8% | high |
| Osteoporosis | yes | "Osteoporosis" (includes osteopenia) | 4.3 | 1.4 | 7.0 | 0 / 0.7 / 1.7 / 5.6 / 12.0 / 17.3 | Females 65–74: 19.8%, 75+: 26.1% | high |
| Hypothyroidism | **no** (only all thyroid disorders together) | "Disorders of thyroid gland" | 5.8 | 1.9 | 9.5 | 2.6 / 4.8 / 6.1 / 8.8 / 9.4 / 8.6 | Females: 3.8 / 7.7 / 9.8 / 15.2 / 15.3 / 12.9; males: 0.8 / 2.0 / 2.4 / 2.6 / 2.3 / 3.4. Use as the age–sex shape; see 2.2 for level | high for the row; medium as hypothyroidism |
| GORD | **no** (hidden in "Other diseases of the digestive system", 4.0% of adults, which also holds IBS, liver disease and others) | – | – | – | – | – | Do not use Table 3 for GORD; see 2.2 | high |

### 2.2 Conditions Table 3 does not cover

| Figure | Population and year | Source | How read | Suggested 2025 parameter | Confidence and why |
|---|---|---|---|---|---|
| Diagnosed GORD: 11.3% of patients at GP encounters (95% CI 10.7–11.8); 4.9% of the Australian population (4.6–5.2) after adjusting for attendance | 43,501 patients of 1,449 GPs, Nov 2012 to Mar 2016, all ages | Harrison C, Henderson J, Miller G, Britt H. The prevalence of diagnosed chronic conditions and multimorbidity in Australia. PLoS One 2017. PMID 28278241 | full text (PMC) | All-ages diagnosed GORD 4.9%; adults about 6% | medium: GP-diagnosed only, assumes non-attenders have none, data end 2016 |
| GORD at ages 45–64: 11.6% of patients at encounters; 7.0% of the population (6.4–7.6) | BEACH sub-study reported in 2016, ages 45–64 | Britt et al. 2016, Table 14.1 | full text | 7.0% at 45–64 | medium |
| Earlier BEACH estimate: 11.6% of GP patients, 7.5% of population | 2008–09 | Miller GC, Wong C, Pollack A. GORD in Australian general practice patients. Aust Fam Physician 2015;44(10). PMID 26484482 | full text (RACGP site) | superseded by the row above | medium |
| Age and sex pattern for GORD: no Australian diagnosed-GORD table by age and sex found. Proxy: people dispensed a PPI in 2015–16, per 100: 18–34 4.5; 35–49 9.8; 50–64 19.8; 65–74 33.4; 75–84 42.2; 85+ 42.8. Females 13.8, males 11.2 overall (female:male about 1.2 at every age) | Everyone in Australia dispensed a PBS PPI, July 2015 to June 2016 | Daniels B, Pearson S-A, Buckley NA, Bruno C, Zoega H. Long-term use of proton-pump inhibitors: whole-of-population patterns in Australia 2013–2016. Ther Adv Gastroenterol 2020. PMID 32218806 | full text (PMC) | Diagnosed GORD by age and sex = 0.37 × PPI prevalence in that cell. Gives 18–34 1.7%, 35–49 3.6%, 50–64 7.3%, 65–74 12%, 75+ 16%; all ages 4.6–4.9% | low to medium: **derived**. The 0.37 comes from 4.9 ÷ 12.5 (all ages) and 7.0 ÷ 19.8 (ages 50–64 against BEACH 45–64); it assumes GORD has the same age shape as PPI use |
| Hypothyroidism at ages 45–64: 5.4% of patients at encounters; 3.6% of the population (3.2–3.9); hyperthyroidism 0.6% | BEACH sub-study reported in 2016 | Britt et al. 2016, Table 14.1 | full text | lower bound at 45–64 | medium |
| Box 1 "Prevalence of thyroid disease in Australia": subclinical hypothyroidism 5%, overt hypothyroidism 0.5%, overt hyperthyroidism 0.3%, thyroid autoimmunity 12% | Review; figures are biochemical prevalence, drawn mainly from the Busselton study | Walsh JP, et al. Managing thyroid disease in general practice. Med J Aust 2016. PMID 27510349 | full text (MJA site) | context only: biochemical, not diagnosed | medium |
| Recognised thyroid disease (self-report or on thyroxine) 10% (8.9–11.1); abnormal TSH in 7.1% of women and 3.7% of men; 25% of those on thyroxine had an abnormal TSH | 3,509 community residents aged 49+, Blue Mountains NSW, 1997–2000 | Empson M, et al. Prevalence of thyroid disease in an older Australian population. Intern Med J 2007. PMID 17547723 | abstract | context: old and regional | low for 2025 |
| Levothyroxine: 2.231 million PBS prescriptions in calendar 2025 (2.121 M in 2023, 2.172 M in 2024) | All PBS supply, 2025 | PBS Date of Supply files, pbs.gov.au/statistics/dos-and-dop | full data, computed here | About 1.0–1.2 million people on levothyroxine in 2025, i.e. about 4.7–5.5% of adults. Suggested: treated hypothyroidism = 0.8 × the Table 3 "Disorders of thyroid gland" cell for that age and sex (about 4.6% of adults; women 7.6%, men 1.5%) | low to medium: **derived**. Assumes 200 tablets per prescription (PBS maximum quantity as I recall it; not confirmed this session: check against the PBS schedule file) and 1.0–1.2 tablets a day. BEACH suggests a lower ratio (3.6% against 7.3% at ages 45–64, i.e. 0.5) |

---

## 3. Treatment shares (question c)

### 3.0 PBS supply in calendar 2025, used throughout this section

Source: PBS Date of Supply files for July 2022 to June 2026 and the item–drug map, https://www.pbs.gov.au/info/statistics/dos-and-dop/dos-and-dop , downloaded to the scratchpad and summed with `read_supply`, `read_items` and `months_per_prescription` from `synthetichealthdata/cohort/pbs_trend.py`. **Full data, computed here.** "Patient-years, thousands" = months of supply ÷ 12. For medicines not taken one pack a month (levothyroxine, denosumab, inhaled relievers, glyceryl trinitrate spray, short opioid courses) prescriptions are given instead and the conversion is stated.

| Class | Medicine: patient-years 2025, thousands (share of class) | Class total 2025 | Change 2023 to 2025 |
|---|---|---|---|
| Antidepressants (N06A, lithium line excluded) | escitalopram 583 (19.3%); sertraline 563 (18.6%); mirtazapine 318 (10.5%); venlafaxine 314 (10.4%); fluoxetine 261 (8.6%); amitriptyline 248 (8.2%); desvenlafaxine 220 (7.3%); duloxetine 187 (6.2%); citalopram 146 (4.8%); paroxetine 80 (2.7%); fluvoxamine 45 (1.5%); nortriptyline 18; dosulepin 17; others 21 | 3,022. By class: SSRI 55.5%, SNRI 23.9%, mirtazapine 10.5%, tricyclic 9.6%, other 0.4% | +8% |
| Proton pump inhibitors (A02BC) | pantoprazole 971 (47.8%); esomeprazole 676 (33.3%); rabeprazole 212 (10.5%); omeprazole 131 (6.5%); lansoprazole 41 (2.0%) | 2,031 | +3%; pantoprazole +10%, esomeprazole −3% |
| H2 antagonists (A02BA) | nizatidine 67; famotidine 7 | 76 | +28% |
| Short-acting beta agonist | salbutamol 3.52 million prescriptions (3.21 million of them the standard inhaler); terbutaline 0.06 million | 3.58 million prescriptions | −3% |
| ICS/LABA (R03AK) | budesonide + formoterol 189 (46.5%); fluticasone propionate + salmeterol 133 (32.7%); fluticasone furoate + vilanterol 68 (16.8%); beclometasone + formoterol 8; fluticasone propionate + formoterol 8 | 407 (asthma and COPD together) | −2% |
| ICS alone (R03BA) | fluticasone propionate 53 (62%); budesonide 17 (20%); ciclesonide 10 (12%); beclometasone 3; fluticasone furoate 1 | 84 | −1% |
| LAMA alone (R03BB, ipratropium excluded) | tiotropium 74 (86%); umeclidinium 7; aclidinium 3; glycopyrronium 3 | 87 | −23% |
| LABA/LAMA (R03AL03–06) | tiotropium + olodaterol 28 (55%); umeclidinium + vilanterol 13 (26%); indacaterol + glycopyrronium 6; aclidinium + formoterol 3 | 50 | −6% |
| Single-inhaler triple (R03AL08, 09, 11, 12) | fluticasone furoate + umeclidinium + vilanterol 87 (56%); beclometasone + formoterol + glycopyrronium 49 (32%); budesonide + glycopyrronium + formoterol 18 (12%); indacaterol + glycopyrronium + mometasone 1 | 155 | +61% |
| Oral NSAIDs (M01A) | meloxicam 205 (39%); celecoxib 187 (36%); naproxen 43 (8%); diclofenac 42 (8%); indometacin 18; ibuprofen 15 (PBS only) | 520 | −1%; celecoxib +13% |
| Opioids (N02A), prescriptions in millions | oxycodone 3.27 (25.8%); paracetamol + codeine 2.87 (22.6%); tapentadol 1.59 (12.5%); oxycodone + naloxone 1.51 (11.8%); buprenorphine 1.40 (11.0%); tramadol 1.32 (10.4%); morphine 0.39; fentanyl 0.16; hydromorphone 0.07 | 12.7 million prescriptions | +2%; tapentadol +15%, tramadol −10% |
| Pregabalin | 4.06 million prescriptions, about 338 patient-years | – | +3% |
| Paracetamol on PBS | 2.32 million prescriptions (most paracetamol is bought without one) | – | +9% |
| Antiplatelets on PBS | clopidogrel 205; clopidogrel + aspirin 22; ticagrelor 20; aspirin alone 20 (aspirin is mostly bought over the counter) | – | clopidogrel +2%, ticagrelor −5% |
| Nitrates and antianginals | isosorbide mononitrate 65; nicorandil 21; glyceryl trinitrate 0.41 million prescriptions (0.33 million spray, 0.08 million patch) | – | flat |
| Ezetimibe (alone or in combination items coded C10AX09) | 272 | – | +72% |
| Levothyroxine | 2.23 million prescriptions | – | +5% |
| Osteoporosis medicines | denosumab 60 mg 1.217 million prescriptions (two a year per person: about 608,000 people, 82% of treated); risedronate 66; alendronate with or without colecalciferol 37; zoledronic acid 27,000 infusions; raloxifene 3; romosozumab 2 | about 743,000 people treated | denosumab +11% |

### 3.1 Depression and anxiety

| Figure | Population and year | Source | How read | Suggested 2025 parameter | Confidence and why |
|---|---|---|---|---|---|
| Antidepressant prescribed in 2018 to 69.5% (68.6–70.4) of patients with current GP-recorded depression and no CHD; 71.6% with earlier CHD; 76.4% with new CHD. Higher outside major cities (72–74% against 67%) | 880,900 regular patients aged 40+, MedicineInsight, 2018 | Jahan Y, et al. General practice management of depression among patients with coronary heart disease in Australia. BMC Prim Care 2022. PMID 36526976 | full text (PMC) | Upper anchor for GP-recorded depression: 0.70 | medium: regular attenders aged 40+, recorded prescriptions not dispensing |
| Antidepressant dispensed in the previous 12 months to 29.4% of people with a 12-month mental disorder by diagnostic interview (men 24.4%, women 33.3%; ages 16–34 21.3%, 35–64 34.8%, 65–85 45.3%). 58.8% had no mental-health medicine dispensed. Whole population 16–85: 14.2% dispensed an antidepressant (men 10.4%, women 17.9%); 7.7% of people with no lifetime disorder | Persons 16–85, 2020–2022, survey linked to PBS | ABS, National Study of Mental Health and Wellbeing 2020–2022, Table 17. https://www.abs.gov.au/statistics/health/mental-health/national-study-mental-health-and-wellbeing/2020-2022 | full workbook | Lower anchor (includes undiagnosed disorders): 0.29. Background rate for people with neither condition: about 0.06 (tricyclics for pain and sleep, duloxetine for pain) | high for the figure; it is not split by depression against anxiety |
| Long-term antidepressant use (365+ days) rose from 66.1 to 84.6 per 1,000 population | PBS 10% sample, ages 10+, 2014 to 2023 | Ranwala R, et al. Increasing prevalence of long-term antidepressant use in Australia. Pharmacoepidemiol Drug Saf 2025. PMID 41239876 | abstract | 8.5% of the population on long-term antidepressants in 2023; supports continuing growth to 2025 | high |
| PBS 2025: 3.02 million patient-years of antidepressants; class and drug shares in 3.0 | Australia, 2025 | PBS Date of Supply | computed here | **Share on an antidepressant: depression (as the ABS survey defines it) 0.60; anxiety without depression 0.33; on no psychotropic medicine: depression 0.38, anxiety alone 0.62.** Choice of drug within antidepressant users: escitalopram 0.20, sertraline 0.20, mirtazapine 0.11, venlafaxine 0.11, fluoxetine 0.09, desvenlafaxine 0.08, duloxetine 0.06, citalopram 0.05, amitriptyline or other tricyclic 0.05, paroxetine 0.03, fluvoxamine 0.02 | medium for drug mix (direct 2025 data; tricyclic share cut from 9.6% to 5% because most amitriptyline is for pain or sleep, which is my adjustment). **Low to medium for 0.60 and 0.33: derived**, chosen between the two anchors so that (3.2 M with depression × 0.60) + (2.1 M with anxiety only × 0.33) ≈ 2.6 M, matching PBS supply after removing tricyclics and lithium. The split of people between "depression" and "anxiety only" is my assumption |
| Medication at 61.6 per 100 mental-health problems managed; counselling 49.6; referral 18.8 | BEACH 2015–16 | AIHW, Mental health services in Australia: services provided by general practitioners | snippet only | consistent with 0.60 | low |
| Leading medicines not on the PBS (vortioxetine, agomelatine) | – | – | not found | omit, or about 2% of users | – |

### 3.2 Asthma

| Figure | Population and year | Source | How read | Suggested 2025 parameter | Confidence and why |
|---|---|---|---|---|---|
| In the previous 12 months: any ICS-containing medicine 60.9% (60.8% in 2012); ICS-only inhaler 16.1%; ICS/LABA combination inhaler 50.0%; ICS + LABA + LAMA 6.8%; long-acting bronchodilator with no ICS 5.6%; any SABA 83.1% (92.2% in 2012); ICS used 5 or more days a week 28.6% (33.9% in 2012); 3 or more SABA inhalers a year 41.4% of all adults with asthma; ICS–formoterol as reliever 13.3% of those using a reliever in the past 4 weeks; oral corticosteroid course 28.7% | 5,427 adults with asthma, web panel stratified by age, gender and state, Feb–Mar 2021 | Reddel HK, Ampon MR, Poulos LM, et al. Worsening asthma outcomes in Australian adults: a comparison of stratified sample surveys in 2012 and 2021. Med J Aust 2026. PMID 42338170 | full text (MJA PDF) | **Preventer (ICS-containing) on the medicine list 0.60: ICS/LABA 0.47, ICS alone 0.13 (triple 0.05 within these). SABA 0.83. SABA with no preventer 0.30. No asthma medicine at all 0.10. Taking the preventer most days 0.29.** | medium to high for preventer and SABA shares: latest national survey, self-reported, panel sample; no change in ICS use between 2012 and 2021, so carried flat to 2025. Low to medium for "SABA with no preventer 0.30" and "no medicine 0.10": the survey reports 39.1% with no ICS, and how that splits between reliever only, other medicines and nothing is my allocation |
| 54.9% of people with asthma were dispensed a PBS respiratory medicine (ATC group R) within 6 months either side of interview | All ages, 2022, survey linked to PBS | ABS National Health Survey 2022, Table 21.3 | full workbook | cross-check: fits 0.60 on a preventer list with imperfect dispensing | high for the figure; group R also holds nasal sprays and antihistamines |
| 33% of people dispensed any preventer were dispensed 3 or more in 2021–22 (34% in 2017–18) | PBS | AIHW national asthma indicators | snippet only | supports low adherence | low |
| Drug mix, PBS 2025 | – | section 3.0 | computed here | ICS/LABA: budesonide + formoterol 0.47, fluticasone propionate + salmeterol 0.33, fluticasone furoate + vilanterol 0.17, other 0.03. ICS alone: fluticasone propionate 0.62, budesonide 0.20, ciclesonide 0.12, beclometasone 0.06. Reliever: salbutamol 0.98 | medium: asthma and COPD supply cannot be separated |
| Share on anti-inflammatory reliever only (as-needed budesonide + formoterol, no SABA) under the 2025 Australian guidelines | – | – | **not found** for 2025; 6.3% of reliever users in 2021 (Reddel 2026) | 0.08, a guess at modest uptake | low |

### 3.3 COPD

| Figure | Population and year | Source | How read | Suggested 2025 parameter | Confidence and why |
|---|---|---|---|---|---|
| 41.6% of patients with COPD (with or without asthma) had no inhaler prescription in 2016. 52.7% of COPD-only patients and 80.8% of COPD-plus-asthma patients were on at least one maintenance medicine. Share of prescriptions, COPD only: ICS/LABA 31.8%, SABA 27.1%, LAMA 26.2%. 4.6% of patients aged 35+ ever diagnosed (3.0% COPD only, 1.6% with asthma) | 59,196 regular patients aged 35+ with COPD, 423 practices, MedicineInsight, 2016 | Department of Health. Post-market review of COPD medicines, ToR 5 final report, August 2017. https://www.pbs.gov.au/reviews/copd-report/ToR-5-COPD.PDF | full text | No maintenance inhaler: 0.35 in 2025 (down from about 0.45 because triple and dual inhalers have grown) | medium: 2016, before single-inhaler triple therapy |
| Initial therapy, COPD only, July 2015 to Dec 2016: ICS + LABA 38.5%, LAMA alone 35.9%, LAMA + LABA 7.4%, triple 5.1% | 3,043 patients starting therapy | same report | full text | context | medium |
| Ever prescribed: triple therapy 25%, LABA + LAMA 21%, ICS + LABA 32%. Only 30% of those on triple had dual LABA + LAMA first | MedicineInsight, year not seen | Australian Commission on Safety and Quality in Health Care, MedicineInsight GP snapshot: COPD pharmacological management (published 2025) | **snippet only** | supports triple 0.25 | low: period and denominator not seen |
| Triple-therapy prescriptions up 130% from 2015–16 to 2022–23; single LAMA or LABA prescriptions down 55% | PBS, people aged 35+ | ACSQHC, Atlas focus report: COPD | snippet only | direction of trend | low |
| PBS 2025: single-inhaler triple 155,000 patient-years; LAMA alone 87,000; LABA/LAMA 50,000; set against about 648,000 adults reporting COPD (611,000 in 2022 × 1.06) | 2025 | section 3.0; ABS Table 3.1 | computed here | **Current regimen among people with COPD: triple (one inhaler, or ICS/LABA plus LAMA) 0.25; LABA/LAMA 0.10; LAMA alone 0.10; ICS/LABA without LAMA 0.20 (higher where asthma is also recorded); reliever only 0.15; no inhaler 0.20.** Any SABA 0.60. Drugs: triple = fluticasone furoate + umeclidinium + vilanterol 0.56, beclometasone + formoterol + glycopyrronium 0.32, budesonide + glycopyrronium + formoterol 0.12; LAMA = tiotropium 0.86; LABA/LAMA = tiotropium + olodaterol 0.55, umeclidinium + vilanterol 0.26 | low to medium: **derived**. Supply per self-reported case is 24% for triple, 13% LAMA, 8% LABA/LAMA at full adherence; some triple supply is for severe asthma, and some users do not report COPD. No patient-level Australian regimen study later than 2016 was found |
| 57.0% of people with COPD were dispensed a PBS respiratory medicine within 6 months either side of interview | 2022 | ABS National Health Survey 2022, Table 21.3 | full workbook | cross-check for "no inhaler" being 0.2 to 0.4 | high for the figure |

### 3.4 Gastro-oesophageal reflux disease

| Figure | Population and year | Source | How read | Suggested 2025 parameter | Confidence and why |
|---|---|---|---|---|---|
| PPI provided at 83.1 (81.9–84.3) per 100 GORD problems managed in 2012–14 (78.0 in 2006–08); H2 antagonist 3.5 per 100 (6.0); about 95 medicines per 100 GORD problems; PPIs are 91% of medicines for GORD; only 65% of PPIs ordered by GPs were for GORD; pathology ordered at 15.5 per 100 GORD problems; referral about 4 per 100 | BEACH, 4,767 GORD encounters, 2012–14 | Miller GC, Wong C, Pollack A. Aust Fam Physician 2015. PMID 26484482 | full text | **PPI 0.80 of people with diagnosed GORD; H2 antagonist 0.03; no acid suppressant 0.17.** Also give a PPI to people without GORD: about 35% of PPI users have another reason (NSAID or antiplatelet cover, dyspepsia) | medium: encounter-based (people attending about GORD are more likely to be treated), 2014 |
| 12.5% of the population dispensed a PPI in 2015–16; by age in 2.2; 16% of new users continue 12 months or more; 33% of new users had an NSAID dispensed while on the PPI, 48% of long-term intermittent users | All PBS PPI users, 2013–2016 | Daniels et al. 2020. PMID 32218806 | full text | population PPI prevalence by age as a check on the cohort total | high for 2016 |
| 17.9% of general-practice patients were taking a PPI or had in the past year (14.2% current); 67.9% of them for reflux | 2,642 patients, BEACH sub-study 2015–16 | reported in an NPS MedicineWise article | snippet only | consistent | low |
| PBS 2025: PPI supply 2.03 million patient-years, up 3% on 2023 | 2025 | section 3.0 | computed here | **Drug choice: pantoprazole 0.48, esomeprazole 0.33, rabeprazole 0.10, omeprazole 0.07, lansoprazole 0.02.** Pantoprazole overtook esomeprazole; do not copy older esomeprazole-first rankings | high for the mix |

### 3.5 Osteoarthritis and chronic low back pain

| Figure | Population and year | Source | How read | Suggested 2025 parameter | Confidence and why |
|---|---|---|---|---|---|
| Per 100 knee OA problems managed, 2010–16: any medicine 74.3; NSAID 20.5 (28.2 in 2005–10); paracetamol 26.4; opioid 14.9 (10.3); glucosamine 1.8. Hip OA: NSAID 17.5; paracetamol 23.9; opioid 25.6 (19.7). Imaging 25.0 per 100 knee OA problems, 31.1 hip; orthopaedic referral 13.2 and 15.7 | BEACH, 5,648 knee or hip OA encounters, April 2010 to March 2016 | Bennell KL, Bayram C, Harrison C, et al. Trends in management of hip and knee osteoarthritis in general practice in Australia over an 11-year window. Lancet Reg Health West Pac 2021. PMID 34527976 | full text (PMC) | see the last row of this table | medium: per encounter, ends 2016 |
| People with arthritis (any type): paracetamol daily 24.1%, any use in the last 2 weeks 61.9%; ibuprofen daily 4.4%, any use 22.8%. People with back problems: paracetamol daily 15.9%, any 59.8%; ibuprofen daily 3.6%, any 31.1%. All persons: paracetamol daily 6.4%, ibuprofen daily 1.6% | All ages, 2022 | ABS National Health Survey 2022, Table 27.3 | full workbook | **Regular paracetamol: OA 0.25, chronic back pain 0.16** | high for the figure; "arthritis" is all types |
| Dispensed a PBS musculoskeletal medicine (ATC group M: NSAIDs, gout and bone medicines) within 6 months either side of interview: arthritis 35.7%, back problems 26.8%, all persons 13.3%. Nervous-system medicine (group N: analgesics, opioids, antidepressants, pregabalin): arthritis 51.1%, back problems 44.7%, all persons 26.0% | 2022 | ABS National Health Survey 2022, Table 21.3 | full workbook | upper bounds for prescribed NSAID and for opioid or pregabalin | high for the figure; groups are broad |
| Long-term opioid prescribing (3 or more prescriptions in 90 days) among patients with a musculoskeletal condition: 5.5% in 2012, 9.1% (8.8–9.7) in 2018; average duration fell from about 290 days to 140 days in 2018 | 811,174 regular adult patients with a musculoskeletal condition, 402 practices, MedicineInsight, 2012–2018 | Black-Tiong S, et al. Trends in long-term opioid prescriptions for musculoskeletal conditions in Australian general practice. BMJ Open 2021. PMID 33827841 | full text (PMC) | **Regular opioid: OA 0.08, chronic back pain 0.12** | medium: 2018, not split by OA and back pain in the text read (figure is in a supplement not opened). Carried flat because PBS opioid supply moved +2% from 2023 to 2025 and the 2020 PBS opioid restrictions came between |
| One third of patients with chronic pain were taking an opioid; 86.1% used medicine for pain; OA was the cause in 48.1% and back problems in 29.4% | 1,113 patients with chronic pain, BEACH sub-study, about 2008–09 | Henderson JV, et al. Prevalence, causes, severity, impact, and management of chronic pain in Australian general practice patients. Pain Med 2013. PMID 23855874 | abstract | any opioid (including occasional paracetamol + codeine) up to 0.30 among those consulting for chronic pain | low for 2025 |
| Spinal pain consultations 2004–2014: single-ingredient opioid recommendations rose 6% a year, neuropathic-pain medicines 19% a year, NSAIDs fell 4% a year | 39,303 patients, 9,100 GPs, BEACH | Mathieson S, et al. Worsening trends in analgesics recommended for spinal pain in primary care. Eur Spine J 2018. PMID 28639074 | abstract (absolute percentages are in the full text, not opened) | direction only | medium |
| 6.0% of all patients were prescribed pregabalin in 2012–2018; 52.0% of them had a back problem recorded, 49.7% a neuropathic pain diagnosis (including sciatica); same-day opioid in 38.1% | 1,891,623 patients, 445 practices, MedicineInsight | Schaffer AL, et al. Pregabalin prescribing patterns in Australian general practice, 2012–2018. BJGP Open 2021. PMID 33172853 | full text (PMC) | **Pregabalin: chronic back pain 0.11; OA 0.03** | low to medium: **derived**: 338,000 patient-years in 2025 × 0.52 ÷ about 1.5 million adults with GP-recorded chronic back pain. The OA figure is a guess; no Australian figure found |
| Duloxetine for OA or back pain | – | – | **not found** (no Australian share; PBS subsidises it for depression only) | 0.03 for each, or leave to the depression pathway | low |
| NSAID choice, PBS 2025 | – | section 3.0 | computed here | **Prescribed oral NSAID: OA 0.20, chronic back pain 0.15; choice meloxicam 0.39, celecoxib 0.36, naproxen 0.08, diclofenac 0.08, other 0.09. Opioid choice among regular users (my reading of the prescription counts, weighting slow-release and patch products up): oxycodone + naloxone 0.22, tapentadol 0.22, buprenorphine patch 0.20, paracetamol + codeine 0.15, tramadol 0.12, oxycodone 0.07, other 0.02.** No analgesic recorded: OA 0.35, chronic back pain 0.45 | NSAID mix high. NSAID share medium (BEACH 20.5 per 100 knee OA problems; PBS NSAID supply flat). Opioid mix low: prescription counts favour short courses of immediate-release oxycodone and paracetamol + codeine, so the regular-user mix above is an adjustment of mine, not a published figure |

### 3.6 Ischaemic heart disease

| Figure | Population and year | Source | How read | Suggested 2025 parameter | Confidence and why |
|---|---|---|---|---|---|
| Prescribed 3 or more of the 4 recommended classes (antiplatelet, statin, beta blocker, ACE inhibitor or ARB): women 44%, men 61%. Under age 45: women 2%, men 8%. Lipids tested in 70–76% of women, 77–81% of men | 130,926 adults with a history of CHD, 438 sites, MedicineInsight, 2014–2018 | Lee CMY, Mnatzaganian G, Woodward M, et al. Sex disparities in the management of coronary heart disease in general practices in Australia. Heart 2019. PMID 31337667 | abstract. **Per-class percentages are in the paywalled full text and were not found.** | anchors the joint distribution | medium |
| All four classes: 22% of women, 34% of men; none of the four: 21% of women, 10% of men | same study | press release summary | snippet only | no cardiac medicine: 0.12 | low |
| Among 10,631 patients with established CVD, 56.8% were prescribed blood-pressure-lowering plus lipid-lowering plus antiplatelet or anticoagulant; LDL target reached by 53.1% | 95 practices in four states and territories, baseline data of two trials | Hespe CM, et al. Implementing cardiovascular disease preventive care guidelines in general practice: an opportunity missed. Med J Aust 2020;213:327–8. PMID 32880959 | full text (MJA site) | all three together: 0.55 | medium: CVD wider than IHD; years of data not stated in the text read |
| At hospital discharge after acute coronary syndrome: aspirin 92%, lipid-lowering 93%, beta blocker 78%, ACE inhibitor or ARB 74%, second antiplatelet 73%. On at least 75% of indicated medicines: 89% at discharge, 78% at 6 months, 66% at 2 years | 6,859 patients, 41 hospitals, CONCORDANCE registry, to May 2016 | Chow CK, Brieger D, et al. Secondary prevention therapies in acute coronary syndrome and relation to outcomes. Heart Asia 2019. PMID 30728864 | full text (PMC) | first year after an event: use the discharge figures | high for 2016 |
| 12 months after NSTEMI treated with PCI, proportion of days covered: statin 0.79, P2Y12 inhibitor 0.82, ACE inhibitor or ARB 0.62, beta blocker 0.53. After bypass surgery: statin 0.78, P2Y12 0.12, ACE inhibitor or ARB 0.43, beta blocker 0.63 | 15,399 admissions, Victoria, July 2012 to June 2017, linked PBS | Livori AC, et al. Patterns of 12-month post-myocardial infarction medication use according to revascularisation strategy. Heart Lung Circ 2024. PMID 38964944 | abstract | dispensing-based per-class anchors | medium to high |
| 63.4% used both blood-pressure-lowering and lipid-lowering medicines; 9.1% neither | 7,598 people hospitalised for MI, angina or stroke in the previous 6 years, 45 and Up Study, 2006–2009, linked PBS | Welsh J, et al. Psychological distress and medication use for secondary prevention of cardiovascular events. J Psychosom Res 2019. PMID 31443818 | abstract | consistent | medium, old |
| QUEL trial cohort: 7,864 adults with CHD in 51 practices, mean age 71.9, 68% men, 24% prior MI; PBS-dispensed antiplatelet, statin and ACE inhibitor or ARB proportions are reported | 2019–2021 | Redfern J, et al. Circ Cardiovasc Qual Outcomes (PubMed lists it as "Circ Popul Health Outcomes") 2026. PMID 41983290 | full text read, **but the percentages are in tables published as images and could not be read** | best recent source; worth opening by hand | – |
| Self-reported heart, stroke and vascular disease: 88.6% dispensed a cardiovascular medicine (ATC group C), 43.8% a blood medicine (group B: antithrombotics, PBS only) within 6 months either side of interview | 2022 | ABS National Health Survey 2022, Table 21.3 | full workbook | any cardiovascular medicine 0.89 | high for the figure; wider than IHD |
| Nitrates: no Australian share of IHD patients found | – | – | **not found**; PBS 2025: isosorbide mononitrate 65,000 patient-years, nicorandil 21,000, glyceryl trinitrate 0.41 million prescriptions | long-acting nitrate 0.10; glyceryl trinitrate spray or tablets held 0.30 | low: **derived** from supply ÷ about 636,000 adults with IHD |
| – | – | – | – | **Prevalent IHD in general practice, 2025: statin 0.78; any antiplatelet 0.75 (aspirin 0.60, clopidogrel 0.18, ticagrelor 0.03, with dual therapy only in the 12 months after an event or stent); beta blocker 0.50; ACE inhibitor or ARB 0.65; ezetimibe added to a statin 0.20; none of these 0.12. Within 12 months of an acute event: aspirin 0.92, P2Y12 inhibitor 0.75 (ticagrelor about one third, clopidogrel two thirds, by PBS supply), statin 0.90, beta blocker 0.70, ACE inhibitor or ARB 0.70.** Men about 10 points higher than women on each class | low to medium: **assembled by me** from the composite and post-event figures above; no single Australian source read gives each class for prevalent IHD after 2018. Ezetimibe share is a guess from PBS growth (+72% in two years) |

### 3.7 Hypothyroidism and osteoporosis

| Figure | Population and year | Source | How read | Suggested 2025 parameter | Confidence and why |
|---|---|---|---|---|---|
| Thyroxine is the standard treatment; dose titrated on TSH 6–8 weeks after a change; 25% of treated people had an abnormal TSH (Blue Mountains) | review; older cohort | Walsh 2016 (PMID 27510349); Empson 2007 (PMID 17547723) | full text; abstract | **Levothyroxine 0.95 of diagnosed hypothyroidism** (if hypothyroidism is defined as in 2.2, nearly everyone is treated by construction); liothyronine under 0.01. TSH out of range at any time 0.25 | medium: share is by construction, not measured |
| Levothyroxine prescriptions 1.60 million to 2.10 million over a decade | PBS | Guardian Australia article | snippet only | agrees with 2.23 million counted for 2025 | low |
| Osteoporosis treatment mix, PBS 2025 | 2025 | section 3.0 | computed here | Of people on a bone medicine: denosumab 0.82, oral bisphosphonate 0.14 (risedronate two thirds), zoledronic acid 0.04. Share of people with self-reported osteoporosis or osteopenia on any bone medicine: about 0.55 (osteopenia is included in the ABS row and is mostly untreated) | mix high; treated share low: **derived** (743,000 treated ÷ about 900,000 self-reporting gives 0.8, but treated people who do not self-report and osteopenia pull in opposite directions; 0.55 is a judgement) |

---

## 4. Routine pathology each condition adds (question d)

| Condition | Routine pathology in Australian practice | Source | How read | Confidence |
|---|---|---|---|---|
| Depression | Work-up at diagnosis, once: TSH, FBC, EUC, LFT, often B12, folate, vitamin D and glucose. No routine monitoring on SSRIs; sodium (EUC) in older people within weeks of starting an SSRI or SNRI; lipids, glucose and weight if on mirtazapine long term | RANZCP mood disorders guideline 2020; Therapeutic Guidelines (Psychotropic) | **not read** (paywalled or not opened); stated from general knowledge of the guidance | low to medium |
| Anxiety | TSH once to exclude thyrotoxicosis; FBC and EUC at clinician discretion; nothing routine | Therapeutic Guidelines | not read | low to medium |
| Asthma | Nothing routine. Spirometry is the test; blood eosinophils or IgE only when severe asthma is being assessed for a biologic | Australian Asthma Handbook | not read | medium |
| COPD | Spirometry. FBC (polycythaemia; eosinophil count helps the decision on ICS); alpha-1 antitrypsin once in early-onset disease; nothing routine each year. Only 38.1% had any spirometry recorded | COPD-X guidelines (not read); PBS post-market review 2017 (full text) for the 38.1% | mixed | medium |
| GORD | Nothing routine. Pathology was ordered at 15.5 per 100 GORD problems in 2012–14 (up from 10.9). Helicobacter pylori testing belongs to dyspepsia, not typical reflux. Long-term PPI: magnesium, B12 and iron only if symptoms suggest | Miller 2015 (full text) for the rate; Therapeutic Guidelines for the rest (not read) | mixed | medium |
| Osteoarthritis | Nothing; diagnosis is clinical and imaging is not needed (yet imaging was ordered at 25 per 100 knee OA problems and 31 per 100 hip). EUC and eGFR before and during long-term NSAIDs | RACGP guideline for knee and hip OA, 2nd edition 2018, as described in Bennell 2021 (full text); the guideline itself not read | mixed | medium |
| Chronic low back pain | Nothing routine; ESR or CRP and FBC only with red flags (infection, cancer, inflammatory disease). Imaging at 13.2% of back-complaint contacts in BEACH 2015–16 | ACSQHC Low Back Pain Clinical Care Standard 2022 (not read); BEACH 2015–16 Table 12.5 (full text) | mixed | medium |
| Ischaemic heart disease | Lipids yearly (tested in 70–81% of patients); HbA1c or fasting glucose to screen for diabetes; EUC on ACE inhibitor, ARB or diuretic; LFT or CK only if statin symptoms; FBC if on dual antiplatelets | Lee 2019 abstract for the lipid testing rate; Heart Foundation and CSANZ guidance not read | mixed | medium |
| Hypothyroidism | TSH 6–8 weeks after starting or changing the dose, then yearly once stable; free T4 and T3 add nothing when TSH is in range. Untreated subclinical hypothyroidism: TSH yearly | Walsh 2016 (full text) | full text | high |
| Osteoporosis | At diagnosis: calcium, vitamin D, EUC (eGFR before a bisphosphonate or denosumab), TSH, and others to find secondary causes; vitamin D and calcium before each course of denosumab or zoledronic acid; bone densitometry every 2 or more years | RACGP and Healthy Bones Australia guideline 2024 | not read | low to medium |

---

## 5. Comorbidity links (question e)

All ABS rows are **derived here**: crude odds ratios computed from the conditional proportions in ABS National Health Survey 2022, Table 16.3 "Comorbidity of selected chronic conditions, by age and sex" (data cube NHSDC16, **full workbook read**), by age band so that age is roughly held fixed. The table gives the full matrix for ten condition groups, for persons, males and females, at 15–44, 45–64 and 65+; the project can calibrate from it directly, as it does from Table 3. The mental-health group is "Mental and behavioural conditions" as a whole, not depression alone.

| Link | Figure | Population and year | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|---|
| Mental and behavioural condition with back problems | 49.3% against 28.4% at 15–44 (OR 2.5); 44.8% against 22.1% at 45–64 (OR 2.9); 34.1% against 19.9% at 65+ (OR 2.1) | Australia 2022 | ABS Table 16.3 | derived | OR 2.5 for depression or anxiety with chronic back pain | medium to high |
| Mental and behavioural condition with arthritis | 45–64: 45.2% against 22.0% (OR 2.9); 65+: 30.9% against 18.1% (OR 2.0) | Australia 2022 | ABS Table 16.3 | derived | OR 2.3 for depression with osteoarthritis | medium |
| Mental disorders with chronic back or neck pain, international check | pooled ORs about 2 to 3 for mood and anxiety disorders (figures not in the abstract) | 85,088 adults, 17 countries | Demyttenaere K, et al. Pain 2007. PMID 17350169 | abstract | supports 2.5 | medium, **international** |
| Anxiety with depression | 12-month affective disorder 7.6% of people 16–85, anxiety disorder 17.2%, both 5.0%: 66% of people with an affective disorder also have an anxiety disorder; 29% the other way; OR 12.6 | Australia 2020–2022, diagnostic interview | ABS National Study of Mental Health and Wellbeing, Table 8.3 | derived (sums of the tabled cells) | OR 10–13; or simply P(anxiety given depression) = 0.65 | medium to high: interview-defined 12-month disorders, not GP diagnoses |
| COPD with heart, stroke and vascular disease | 45–64: 23.8% against 5.7% (OR 5.1); 65+: 34.0% against 18.8% (OR 2.2) | Australia 2022 | ABS Table 16.3 | derived | OR 2.5 for IHD given COPD after age adjustment | medium: crude within wide age bands; group wider than IHD |
| COPD with cardiovascular disease, international check | cardiovascular disease OR 2.46 (2.02–3.00); "two to five times" for IHD; hypertension OR 1.33; diabetes OR 1.36 | meta-analysis, 29 datasets | Chen W, et al. Lancet Respir Med 2015. PMID 26208998 | abstract | OR 2.3–2.5 | high, **international** |
| COPD with asthma | 45–64: 52.9% against 10.6% (OR 9.5); 65+: 37.7% against 9.9% (OR 5.5). MedicineInsight: just over a third of people with COPD also had asthma recorded | Australia 2022; 2016 | ABS Table 16.3; PBS post-market review 2017 | derived; full text | P(asthma given COPD) = 0.38 | high |
| IHD with diabetes | 45–64: heart, stroke and vascular disease 21.4% against 4.9% (OR 5.3); 65+: 31.4% against 17.7% (OR 2.1) | Australia 2022 | ABS Table 16.3 | derived | OR 2.0–2.5 | medium |
| IHD with diabetes, international check | hazard ratio for coronary heart disease 2.00 (1.83–2.19) | 698,782 people, 102 cohorts | Emerging Risk Factors Collaboration. Lancet 2010. PMID 20609967 | abstract | 2.0 | high, **international** |
| IHD with hypertension and dyslipidaemia | myocardial infarction: hypertension OR 1.91; diabetes 2.37; ApoB/ApoA1 top against bottom fifth 3.25; current smoking 2.87 | 52 countries including Australia | Yusuf S, et al. (INTERHEART). Lancet 2004. PMID 15364185 | abstract | hypertension 1.9; dyslipidaemia 2.0–3.0 | high, **international**. No Australian odds ratio was found; ABS Table 16 does not carry hypertension or cholesterol as comorbidity columns |
| Depression with IHD | current depression 11.4% (new CHD), 10.5% (earlier CHD), 9.6% (no CHD) | 880,900 patients aged 40+, MedicineInsight 2018 | Jahan 2022. PMID 36526976 | full text | OR 1.1–1.2 for GP-recorded depression (weak); ABS gives OR 1.6 at 65+ and 2.7 at 45–64 for any mental condition with heart, stroke and vascular disease | medium |
| GORD with NSAID use | reflux symptoms in NSAID or aspirin users OR 1.44 (1.10–1.88); obesity 1.73; smoking 1.26; age 50+ 1.32 | meta-analysis, 102 studies | Eusebi LH, et al. Gut 2018. PMID 28232473 | abstract | OR 1.4 | high, **international**; no Australian figure found |
| PPI with NSAID, Australian | 33% of new PPI users had an NSAID dispensed during PPI treatment; 48% of long-term intermittent users | PBS 2013–2016 | Daniels 2020. PMID 32218806 | full text | P(PPI given regular prescribed NSAID) about 0.35–0.45 | medium: read in the PPI-to-NSAID direction |
| Asthma with mental and behavioural condition | 45–64: 39.1% against 25.8% (OR 1.8) | Australia 2022 | ABS Table 16.3 | derived | 1.8 | medium |
| Osteoporosis with arthritis | 45–64 OR 1.9; 65+ OR 1.2 | Australia 2022 | ABS Table 16.3 | derived | 1.5 | medium |

---

## 6. Pathology commonly requested beyond the tests already modelled

### 6.1 Orders per 100 encounters (BEACH 2015–16, Table 12.2; full text read)

At least one pathology test was ordered at 18.4% of encounters; 47.6 tests or batteries per 100 encounters. In 2015–16 there were 143.0 million Medicare GP consultations and 6.0 GP visits per head (6.9 per person who attended), from the same report. "Per 100 people" below = rate × 6.0 and is **derived**; it counts GP orders, not people, and not specialist or hospital orders.

| Test (BEACH group) | Orders per 100 encounters (95% CI) | Share of all pathology orders | GP orders per 100 people per year, 2015–16 (derived) |
|---|---|---|---|
| Full blood count | 6.7 (6.3–7.0) | 14.0% | 40 |
| Lipids | 3.7 (3.4–4.0) | 7.8% | 22 |
| Electrolytes, urea and creatinine | 3.2 (2.9–3.5) | 6.7% | 19 |
| **Thyroid function** | 3.1 (2.9–3.4) | 6.6% | 19 |
| Multi-biochemical analysis | 3.1 (2.8–3.4) | 6.5% | 19 |
| Liver function | 2.5 (2.3–2.8) | 5.3% | 15 |
| Glucose or glucose tolerance | 2.5 (2.2–2.7) | 5.2% | 15 |
| **Urine microscopy, culture and sensitivity** | 2.0 (1.8–2.1) | 4.1% | 12 |
| **Ferritin** | 1.9 (1.7–2.0) | 3.9% | 11 |
| HbA1c | 1.5 (1.3–1.6) | 3.1% | 9 |
| **C-reactive protein** | 1.1 (1.0–1.2) | 2.3% | 7 |
| ESR | 0.8 (0.7–0.9) | 1.7% | 5 |
| **Prostate specific antigen** | 0.7 (0.6–0.8) | 1.5% | 4 (all people; not computed for men alone) |
| **Vitamin B12** | 0.6 (0.5–0.7) | 1.3% | 4 |
| Urine albumin–creatinine ratio | 0.6 (0.5–0.6) | 1.2% | 4 |
| **Vitamin D** | 0.4 (0.4–0.5) | 0.9% | 2.5 |
| Coagulation | 0.5 (0.5–0.6) | 1.1% | 3 |

Problems most often generating pathology (Table 12.3): diabetes (30.4% of contacts), hypertension (12.7%), general check-up (25.1%), weakness or tiredness (69.7%, about 4 tests each), lipid disorder (24.6%).

### 6.2 Other sources and suggested share of adults tested each year

| Figure | Population and year | Source | How read | Suggested 2025 parameter: share of adult patients with at least one test in the year | Confidence and why |
|---|---|---|---|---|---|
| 5.5 million TSH tests and 2.3 million thyroid function tests (TSH with T3 or T4) in 2016–17; people with a Medicare claim for thyroid testing rose 5.7% a year from 2012 to 2017 against 1.6% population growth | Medicare, all requesters | ACSQHC, Third Australian Atlas of Healthcare Variation, thyroid chapter | snippet only | **TSH: 0.25** (higher in women and with age; 1.0 for treated hypothyroidism) | low to medium: 7.8 million tests ÷ 24.4 million people = 32 per 100; assumed 1.3 tests per person tested |
| About 6.7 million requests for Medicare iron studies in 2017–18 | Medicare | NPS MedicineWise project summary | snippet only | **Ferritin or iron studies: 0.20** (women 15–49 about 0.30) | low to medium: same reasoning, 27 per 100 people |
| Vitamin D: 159 tests per 1,000 population in 2019 (119 in 2015); women 214, men 105; ages 85+ women 447, men 364 | Medicare, all ages | Gordon L, Waterhouse M, Reid IR, Neale RE. The vitamin D testing rate is again rising, despite new MBS testing criteria. Med J Aust 2020. PMID 32432346 | full text (MJA site) | **Vitamin D: 0.15 (women 0.19, men 0.10)** | medium to high for 2019; carried flat. A press report of 4.46 million tests in 2020 (17 per 100) was seen as a snippet only |
| Share of general-practice patients tested: vitamin D 8% in 2014 rising to 11% in late 2018; vitamin B12 24% overall (women 29%, men 19%; period not seen) | Victorian general-practice records | Macquarie University, Quality Use of Pathology Program final report (Department of Health, 2020) | snippet only | **Vitamin B12: 0.08** | low: the 24% looks like a multi-year figure; BEACH gives 4 orders per 100 people a year |
| C-reactive protein | – | BEACH only (7 orders per 100 people in 2015–16); Medicare bundles it with other chemistry so item counts do not show it | derived | **CRP: 0.08** | low |
| PSA: 48% of men aged 50–69 had at least one test in 2014–2018 (68% in 2005–2009); rate fell 5.0% a year from 2007 to 2018 | 2.79 million men, Medicare item 66655 | Kohar A, et al. Changes in prostate specific antigen "screening" patterns by geographic region and socio-economic status in Australia. Cancer Epidemiol 2023. PMID 36841020 | abstract | **PSA: 0.20 of men aged 50–69 a year; 0.10 at 40–49; 0.15 at 70+** | low to medium: five-year figure turned into a yearly one assuming testers test about every two years |
| Urine microscopy and culture | – | BEACH only (12 orders per 100 people; 55.2% of urinary tract infection contacts tested) | derived | **Urine culture: 0.10 (women 0.14, men 0.05)** | low |
| Any Medicare pathology: 59% of people had at least one service in 2022–23; services per 100 people 382 in 2014–15 and 455 in 2024–25 | Medicare | AIHW, Pathology, imaging and other diagnostic services | snippet only | scale any BEACH-era rate by 1.19 to reach 2025 | low: snippet |

Not found: a current patient-level Australian table of the share of adults tested per year for each analyte. Medicare item statistics (items 66716 and 66719 thyroid, 66593 and 66596 ferritin and iron studies, 66833 vitamin D, 66838 B12, 66655 PSA, 69333 urine culture) would settle it, but the Medicare statistics site returned "Service Unavailable" and health.gov.au and aihw.gov.au could not be opened.

---

## 7. Imaging ordered by GPs (BEACH 2015–16, Table 12.4; full text read)

At least one imaging test was ordered at 9.4% of encounters; 11.0 imaging orders per 100 encounters (10,733 orders).

| Group | Share of all imaging orders | Per 100 encounters | Leading tests (share of all imaging) |
|---|---|---|---|
| Ultrasound | 44.4% | 4.9 | pelvis 6.1%; shoulder 5.3%; abdomen 3.6%; female breast 3.5%; obstetric 2.5%; hip 1.8%; Doppler 1.5%; echocardiography 1.5%; foot 1.4%; knee 1.2%; kidney 1.2%; leg 1.2%; thyroid 1.2% |
| Plain radiology (with densitometry and mammography) | 39.1% | 4.3 | chest X-ray 8.0% (the commonest single test, 0.9 per 100 encounters); knee 4.3%; bone densitometry 3.1%; mammography 3.0%; foot 2.4%; shoulder 2.4%; hip 2.2%; ankle 1.8%; hand 1.5%; wrist 1.2%; lumbar spine 0.7% and lumbosacral 0.6% |
| CT | 11.6% | 1.3 | lumbar spine 1.7%; abdomen 1.5%; brain 1.4%; chest 1.3%; sinus 0.8%; lumbosacral spine 0.7%; head 0.7%; cervical spine 0.5% |
| MRI | 4.3% | 0.5 | knee 1.6%; brain 0.7% |
| Nuclear medicine | 0.5% | 0.1 | – |

Problems most often imaged (Table 12.5): bursitis, tendonitis or synovitis (35.1% of contacts), back complaint (13.2%), osteoarthritis (15.8%), shoulder syndrome (45.5%), sprain or strain (25.4%), abdominal pain (36.4%), fracture (32.4%). Knee and hip OA specifically: imaging at 25.0 and 31.1 per 100 problems, 88% of it X-ray (Bennell 2021).

Suggested 2025 use: keep the shares; raise MRI (Bennell 2021 notes that GPs later lost the ability to request Medicare-subsidised knee MRI for people aged 50 and over; the effect on the mix was not measured here) and treat the 2015–16 mix as medium confidence for 2025. No later GP-level imaging table was found.

---

## 8. Gaps, stated plainly

1. **Per-class medicine shares for prevalent IHD in general practice after 2018: not found.** Lee 2019 has them but only the abstract could be read; the QUEL trial (2019–2021, PBS-linked) prints them in tables that are images.
2. **COPD regimen mix after 2016: not found at patient level.** The 2025 MedicineInsight snapshot exists but was seen only as a search snippet.
3. **Depression and anxiety separately:** no Australian source read gives antidepressant share for anxiety without depression. The 0.33 is derived.
4. **Chronic low back pain medicine shares:** absolute BEACH percentages are in Mathieson 2018's full text, not opened. Paracetamol and ibuprofen come from the ABS survey; opioid and pregabalin shares are derived.
5. **Duloxetine for OA or back pain; nitrates in IHD; anti-inflammatory reliever uptake in 2025; ezetimibe in IHD:** not found.
6. **Hypothyroidism prevalence by age and sex:** no Australian diagnosed-hypothyroidism table by age and sex. The ABS thyroid row gives the shape; the level rests on a levothyroxine pack-size assumption that needs checking.
7. **GORD by age and sex:** derived from PPI dispensing by age and sex (2015–16).
8. **Share of adults tested per year for each analyte:** not found directly; all values in 6.2 are approximations from order or test counts.
9. No US or UK figure was substituted anywhere. International figures appear only in section 5 and are labelled.

---

## 9. Files left in the scratchpad

- `(session scratch file, not kept) pbsdos/` holds the PBS Date of Supply files (July 2022 to June 2026) and the item–drug map.
- `(session scratch file, not kept) pbs_drugs.py` prints months of supply by medicine for any ATC prefix, using the repository's `pbs_trend` functions. Run: `python3 -I pbs_drugs.py pbsdos pbs_cache.pkl N06A`.
- `(session scratch file, not kept) dl/` holds the BEACH 2015–16 PDF and text, the ABS workbooks (NHSDC03, NHSDC16, Tables 20–21 and 26–27, mental-health Tables 5, 8, 17), the PBS COPD review, and the MJA papers.

---

## 10. Sources (identifiers checked against PubMed in this session unless noted)

| Short name | Citation | Identifier |
|---|---|---|
| BEACH 2015–16 | Britt H, Miller GC, Henderson J, Bayram C, Harrison C, Valenti L, Pan Y, Charles J, Pollack AJ, Wong C, Gordon J. General practice activity in Australia 2015–16. General practice series no. 40. Sydney University Press, 2016 | hdl.handle.net/2123/15514 (not in PubMed) |
| ABS NHS 2022 | Australian Bureau of Statistics. National Health Survey 2022. Tables 3, 16 (released 15 Dec 2023), 20–21 and 26–27 (released 10 May 2024) | abs.gov.au/statistics/health/health-conditions-and-risks/national-health-survey/2022 |
| ABS NSMHW 2020–22 | Australian Bureau of Statistics. National Study of Mental Health and Wellbeing 2020–2022. Tables 8, 17 | abs.gov.au/statistics/health/mental-health/national-study-mental-health-and-wellbeing/2020-2022 |
| PBS Date of Supply | Department of Health, Disability and Ageing. PBS Date of Supply reports and item–drug map | pbs.gov.au/info/statistics/dos-and-dop/dos-and-dop |
| PBS COPD review | Post-market review of COPD medicines, ToR 5 final report, August 2017 | pbs.gov.au/reviews/copd-report/ToR-5-COPD.PDF |
| Harrison 2017 | PLoS One 2017; e0172935 | PMID 28278241; doi 10.1371/journal.pone.0172935 |
| Knox 2008 | Knox SA, et al. Estimating prevalence of common chronic morbidities in Australia. Med J Aust 2008 | PMID 18637769; doi 10.5694/j.1326-5377.2008.tb01918.x (abstract only) |
| Miller 2015 | Aust Fam Physician 2015;44(10) | PMID 26484482; no DOI |
| Daniels 2020 | Ther Adv Gastroenterol 2020;13 | PMID 32218806; doi 10.1177/1756284820913743 |
| Reddel 2026 | Med J Aust 2026 | PMID 42338170; doi 10.5694/mja2.70221 |
| Jenkins 2023 | Jenkins C, et al. Sleepwalking towards more harm from asthma. Med J Aust 2023 (perspective; downloaded, used for context only) | PMID 37308167; doi 10.5694/mja2.52000 |
| Bennell 2021 | Lancet Reg Health West Pac 2021; 100187 | PMID 34527976; doi 10.1016/j.lanwpc.2021.100187 |
| González-Chica 2018 | Epidemiology of arthritis, chronic back pain, gout, osteoporosis ... among 1.5 million patients in Australian general practice. BMC Musculoskelet Disord 2018 | PMID 29347932; doi 10.1186/s12891-018-1941-x (abstract only) |
| Black-Tiong 2021 | BMJ Open 2021;11:e045418 | PMID 33827841; doi 10.1136/bmjopen-2020-045418 |
| Schaffer 2021 | BJGP Open 2021 | PMID 33172853; doi 10.3399/bjgpopen20X101120 |
| Mathieson 2018 | Eur Spine J 2018;27:1136–45 | PMID 28639074; doi 10.1007/s00586-017-5178-4 |
| Henderson 2013 | Pain Med 2013 | PMID 23855874; doi 10.1111/pme.12195 |
| Jahan 2022 | BMC Prim Care 2022 | PMID 36526976; doi 10.1186/s12875-022-01938-x |
| Ranwala 2025 | Pharmacoepidemiol Drug Saf 2025 | PMID 41239876; doi 10.1002/pds.70267 |
| Lee 2019 | Heart 2019;105:1898–904 | PMID 31337667; doi 10.1136/heartjnl-2019-315134 |
| Hespe 2020 | Med J Aust 2020;213:327–8 | PMID 32880959; doi 10.5694/mja2.50756 (PMID 34291475 is the authors' 2021 reply under the same title) |
| Chow 2019 | Heart Asia 2019 | PMID 30728864; doi 10.1136/heartasia-2018-011122 |
| Livori 2024 | Heart Lung Circ 2024 | PMID 38964944; doi 10.1016/j.hlc.2024.04.307 |
| Welsh 2019 | J Psychosom Res 2019 | PMID 31443818; doi 10.1016/j.jpsychores.2019.109748 |
| Redfern 2026 | QUEL trial, 24-month follow-up | PMID 41983290; doi 10.1161/CIRCOUTCOMES.125.012904 |
| Walsh 2016 | Med J Aust 2016 | PMID 27510349; doi 10.5694/mja16.00545 |
| Empson 2007 | Intern Med J 2007 | PMID 17547723; doi 10.1111/j.1445-5994.2007.01367.x |
| Gordon 2020 | Med J Aust 2020 | PMID 32432346; doi 10.5694/mja2.50619 (author list beyond the first author taken from the search result, not checked) |
| Kohar 2023 | Cancer Epidemiol 2023 | PMID 36841020; doi 10.1016/j.canep.2023.102338 |
| Chen 2015 | Lancet Respir Med 2015 | PMID 26208998; doi 10.1016/S2213-2600(15)00241-6 |
| Eusebi 2018 | Gut 2018 | PMID 28232473; doi 10.1136/gutjnl-2016-313589 |
| INTERHEART | Yusuf S, et al. Lancet 2004 | PMID 15364185; doi 10.1016/S0140-6736(04)17018-9 |
| ERFC 2010 | Emerging Risk Factors Collaboration. Lancet 2010 | PMID 20609967; doi 10.1016/S0140-6736(10)60484-9 |
| Demyttenaere 2007 | Pain 2007 | PMID 17350169; doi 10.1016/j.pain.2007.01.022 |
| Snippet-only sources (not opened) | ACSQHC MedicineInsight GP snapshot on COPD (2025); ACSQHC Atlas focus report on COPD; ACSQHC Third Atlas thyroid chapter; AIHW asthma indicators; AIHW mental health services by GPs; AIHW pathology and imaging; NPS MedicineWise iron-deficiency project summary and GORD articles; Macquarie Quality Use of Pathology final report; press release on Lee 2019 | URLs appeared in search results only |
