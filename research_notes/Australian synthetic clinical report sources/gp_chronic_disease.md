# Australian GP chronic disease sources for synthetic progress notes, problem lists and medication lists

Scope: Australian statistics, guidelines and documentation conventions for building realistic, internally consistent synthetic general practice records (co-occurring chronic conditions, medicines, monitoring tests, progress notes and care plans) for ReportTriage. Research done 27 Nov 2026. Several primary pages (aihw.gov.au, servicesaustralia MBS) returned HTTP 403/503 to the fetch tool, so some AIHW figures come through search-result extracts of AIHW pages, not full-page reads. These are flagged where relevant. Items marked "background knowledge, unverified" in Gaps were NOT confirmed this session and must not be cited as fact without checking.

## 1. Prevalence and multimorbidity (ABS NHS, AIHW, burden of disease, co-occurrence patterns)

### Takeaway
The latest population figures come from the ABS National Health Survey 2022 (self-reported). AIHW estimates that 61% of Australians had at least one chronic condition and 38% (9.7 million) had two or more in 2022, rising to 79% of people aged 85 and over. The best published Australian *pair-level* co-occurrence numbers come from BEACH (SAND substudies). Hypertension + hyperlipidaemia is the most common pair in people aged 45–64, and 57% of people aged 65+ have three or more chronic conditions. No ABS NHS 2025–26 results were found.

### Cited Findings
- AIHW: an estimated 16.8 million Australians (61%) were living with at least one chronic condition in 2022, and around 38% with 2 or more (Chronic conditions dashboard, first edition released December 2025) — [AIHW Chronic conditions dashboard](https://www.aihw.gov.au/reports/chronic-disease/chronic-conditions-dashboard/conditions-dashboard); [AIHW annual report 2025–26 case study](https://www.aihw.gov.au/reports/corporate-publications/annual-report-2025-26/contents/case-studies/bringing-chronic-conditions-data-together)
- A separate AIHW page gives 15.4 million (61%) with at least one of the *selected* long-term conditions. The count differs from 16.8 million because the condition list is narrower — [AIHW Chronic conditions](https://www.aihw.gov.au/reports/australias-health/chronic-conditions)
- Multimorbidity in Australia (AIHW): 38% (9.7 million) had 2+ selected long-term conditions in 2022, ranging from 11% of people aged 0–14 to 79% of people aged 85+. The rate is slightly higher in females (39%) than males (37%). Source data: ABS NHS 2022 — [AIHW Multimorbidity in Australia](https://www.aihw.gov.au/reports/chronic-disease/multimorbidity-in-australia) (figures via search extract; the summary page returned 403 to direct fetch)
- Among people aged 18–64, 77% of those with multimorbidity were working or seeking work, against 87% of those with no chronic conditions. More than 40% of people with multimorbidity reported moderate to very severe bodily pain in the previous 4 weeks, against 8.2% of the population — [AIHW Multimorbidity](https://www.aihw.gov.au/reports/chronic-disease/multimorbidity-in-australia); [newsGP "Ten million Australians living with multimorbidity"](https://www1.racgp.org.au/newsgp/clinical/ten-million-australians-living-with-multimorbidity)
- Chronic conditions accounted for 85% of total disease burden in 2023, with 4.4 million years of healthy life lost (Australian Burden of Disease Study 2023) — [AIHW Chronic conditions](https://www.aihw.gov.au/reports/chronic-conditions)
- ABS NHS 2022, self-reported prevalence (whole population):
  - Diabetes: 5.3% (1.3 million), up from 3.3% in 2001.
  - Heart, stroke and vascular disease: 5.2% (1.3 million).
  - Kidney disease: 1.0% (246,200), roughly flat since 2011–12.
  - COPD: 2.5% overall and 7.0% of people aged 65+.
  - Asthma: 10.8% (just under 2.8 million).
  - Source: [ABS Health conditions prevalence, 2022](https://www.abs.gov.au/statistics/health/health-conditions-and-risks/health-conditions-prevalence/latest-release); [ABS National Health Survey 2022](https://www.abs.gov.au/statistics/health/health-conditions-and-risks/national-health-survey/latest-release)
- AIHW (from ABS microdata): 4.8% (496,000) of people aged 45+ were estimated to have COPD in 2022 — [ABS/AIHW via search extract](https://www.abs.gov.au/statistics/health/health-conditions-and-risks/health-conditions-prevalence/latest-release)
- ABS National Health Measures Survey 2022–24 (biomedical, fasting plasma glucose): diabetes 6.6% (5.8% known and 1.0% newly diagnosed). This is higher than the self-reported NHS figure and not directly comparable with it — [ABS National Health Measures Survey 2022–24](https://www.abs.gov.au/statistics/health/health-conditions-and-risks/national-health-measures-survey/latest-release)
- ABS also publishes "Medications, 2022" from the NHS (medicine use by condition) — [ABS Medications, 2022](https://www.abs.gov.au/statistics/health/health-conditions-and-risks/medications/2022)
- BEACH SAND substudy (patients aged 45–64, BEACH report 2015–16, ch. 14):
  - The most common chronic condition pair was hypertension + hyperlipidaemia. It was found in 10.3% (95% CI 9.6–11.0) of patients at GP encounters and 6.4% (5.9–7.0) of the population.
  - Of patients with both, 51.6% had 3 or more *other* chronic conditions (5+ in total).
  - The second most common pair was hypertension + osteoarthritis: 8.2% of patients at encounter and 4.1% of the population.
  - Source: [BEACH General practice activity in Australia 2015–16 (GP series no. 40)](https://www.sydney.edu.au/content/dam/corporate/documents/faculty-of-medicine-and-health/research/research-collaborations-networks-and-groups/40general-practice-activity-in-australia-2015-16.pdf)
- BEACH, patients aged 65+:
  - In the Australian population, 90% have at least one chronic condition, 57% have three or more and almost 10% have seven or more.
  - Hypertension and osteoarthritis are each already diagnosed in more than 50% of older patients seen by a GP.
  - Older patients take an average of 5.6 medications for these conditions.
  - Patients aged 65+ have 1.9 times as many GP encounters and 2.4 times as many medications as the average Australian.
  - Source: [BEACH 2015–16](https://www.sydney.edu.au/content/dam/corporate/documents/faculty-of-medicine-and-health/research/research-collaborations-networks-and-groups/40general-practice-activity-in-australia-2015-16.pdf)
- BEACH SAND abstract 246 (43,531 patients), multimorbidity prevalence by definition:

  | Definition | Patients at encounters | "Active" patients | Population |
  |---|---|---|---|
  | 2+ diagnosed chronic conditions | 51.6% | 31.5% | 25.7% |
  | 3+ diagnosed chronic conditions | 37.4% | 19.7% | 15.8% |
  | Complex multimorbidity (3+ ICPC-2 chapters) | 30.4% | 15.2% | 12.1% |

  - Circulatory conditions are the most common chronic group, affecting 15.0% of the population. Musculoskeletal conditions affect 32.0% of patients at encounters, 18.0% of active patients and 14.4% of the population.
  - Source: [BEACH 2015–16](https://www.sydney.edu.au/content/dam/corporate/documents/faculty-of-medicine-and-health/research/research-collaborations-networks-and-groups/40general-practice-activity-in-australia-2015-16.pdf)
- A Patron-based study used Victorian general practice EHR data (130 practices, about 1.56 million patients, about 1996 to Nov 2020) to estimate chronic disease prevalence and the effect of record linkage on that estimate — [BMC Med Inform Decis Mak 2025, "Using general practice data for chronic disease prevalence"](https://link.springer.com/article/10.1186/s12911-025-03244-9)

### Inferences
- For synthetic age–sex prevalence, use ABS NHS 2022 condition rates as population marginals. Overlay the BEACH encounter-based rates for "patients who attend GP", because GP-attending patients are sicker than the population: 2+ chronic conditions in 51.6% of encounter patients against 25.7% of the population, with an older age and female skew (57% of encounters are with females).
- Different multimorbidity definitions give very different rates: 25.7% (BEACH population) against 38% (AIHW, wider condition list that includes self-reported back pain, mental health and similar). The generator should state which definition it targets.
- Diabetes + CKD + hypertension + dyslipidaemia, COPD + CHF, and depression + anxiety are clinically plausible clusters. Australian pair-level percentages for these were NOT found this session. Only hypertension + lipids and hypertension + OA have published Australian pair figures (BEACH).

### Gaps
- No ABS NHS 2025–26 (or 2024–25) release or results were found. NHS 2022 appears to be the latest as of Nov 2026, but the ABS release calendar was not checked directly.
- AIHW Multimorbidity summary and the "Chronic conditions and multimorbidity" (Australia's health) pages returned HTTP 403. The most common combinations listed there (AIHW reportedly lists the top condition pairs and triads, e.g. back problems + mental health conditions) could not be extracted. Retrieve these manually.
- No figures were obtained this session on:
  - Indigenous health (AIHW Health Performance Framework) prevalence.
  - Remoteness or socioeconomic gradients.
  - Age–sex tables per condition.
  These are available in ABS NHS 2022 data cubes and AIHW HPF measures 1.02–1.10, but were not retrieved.
- Licences: ABS and AIHW content is generally released under CC BY 4.0 (background knowledge, unverified this session). Confirm on each site's copyright page.

## 2. General practice activity data (BEACH, MedicineInsight, POLAR, Patron, Lumos)

### Takeaway
BEACH 2015–16 (the final annual report) is the richest public source of per-100-encounter distributions:
- 154 problems managed per 100 encounters
- 82 prescriptions
- 48 pathology orders
- 11 imaging orders
- 16 referrals

It also gives ranked lists of problems, medicines and tests. Its © Sydney University Press licence is restrictive (all rights reserved). Use its aggregates as parameters with attribution, not by copying its tables wholesale. MedicineInsight is now held by ACSQHC (access by application). No public aggregates from POLAR or Lumos were found.

### Cited Findings
All findings in this list, unless another source is given, are from the [BEACH General practice activity in Australia 2015–16 (Britt et al., GP series no. 40, Sydney University Press 2016; ISBN 9781743325148)](https://www.sydney.edu.au/content/dam/corporate/documents/faculty-of-medicine-and-health/research/research-collaborations-networks-and-groups/40general-practice-activity-in-australia-2015-16.pdf). This was the last annual report. The companion decade report is GP series no. 41, 2006–07 to 2015–16 ([BEACH program page](https://sydney.edu.au/medicine/fmrc/beach/)).

- **Licence:** "© Sydney University Press 2016… Except as permitted under the Act, no part of this edition may be reproduced… without prior written permission."
- **Sample and patients:**
  - 97,398 encounters.
  - Female patients accounted for 57% of encounters.
  - By age: under 25 years 19%, 25–44 23%, 45–64 27%, 65+ 31%.
  - 46% of encounters were with Commonwealth concession card holders and 2% with Repatriation (DVA) card holders.
  - 2% of encounters were with Aboriginal and/or Torres Strait Islander patients.
  - 10% were with patients from a non-English-speaking background.
  - 7% were with patients new to the practice.
- **Problems managed:**
  - 150,279 problems in total, 154 per 100 encounters (148.5 in 2006–07 to 154.3 in 2015–16).
  - Number of problems per encounter: one at 61% of encounters, two at 26%, three at 9%, four at 3%.
  - 65% of problems were diagnoses, 19% undiagnosed symptoms and 10% procedures such as check-ups.
- **Most frequently managed problems (Table 7.4), rate per 100 encounters:**

  | Problem | Rate |
  |---|---|
  | Hypertension | 7.5 |
  | Check-up | 6.3 |
  | URTI | 5.5 |
  | Immunisation | 5.3 |
  | Depression | 4.2 |
  | Diabetes | 4.0 |
  | Arthritis | 3.5 |
  | Back complaint | 3.1 |
  | Lipid disorder | 3.0 |
  | Prescription (request) | 2.9 |
  | GORD | 2.6 |
  | Test results | 2.3 |
  | Anxiety | 2.2 |
  | Asthma | 2.0 |

  - Only 5.3% of hypertension contacts were new diagnoses, against 77.3% of URTI contacts.
- **Chronic problems:**
  - At least one chronic problem was managed at 40% of encounters, at 53.3 chronic problems per 100 encounters.
  - Top chronic problems as % of chronic problems managed (Table 7.6):

    | Chronic problem | % |
    |---|---|
    | Hypertension (non-gestational) | 14.0 |
    | Depressive disorder | 7.8 |
    | Diabetes (non-gestational) | 7.5 |
    | Chronic arthritis | 6.6 |
    | Lipid disorder | 5.7 |
    | Oesophageal disease | 4.9 |
    | Asthma | 3.7 |
    | Atrial fibrillation/flutter | 2.4 |
    | Malignant skin neoplasm | 2.0 |
    | Osteoporosis | 1.9 |
    | Hypothyroidism | 1.7 |
    | Back syndrome with radiating pain | 1.7 |
    | Ischaemic heart disease | 1.7 |
    | COPD | 1.7 |
    | Obesity | 1.4 |
    | Gout | 1.2 |
    | Chronic skin ulcer | 1.1 |
    | Migraine | 1.1 |
    | Heart failure | 1.0 |
    | Chronic back pain | 1.0 |
    | Schizophrenia | 1.0 |
    | Dementia | 1.0 |
    | Anxiety disorder | 0.9 |

- **Medications:**
  - 82 prescriptions per 100 encounters (53 per 100 problems).
  - At least one medication was prescribed at 52% of encounters.
  - 9 per 100 encounters were supplied by the GP (mostly vaccines) and 9% of encounters had OTC advice.
  - Total medications were 102.1 per 100 encounters.
  - 76% of prescriptions were recorded by brand name and 24% by generic name.
  - Repeats: none for 37% of prescriptions, five for 36% and one for 14%.
- **Most frequently prescribed medicines (Table 9.2), % of prescriptions:**

  | Medicine | % |
  |---|---|
  | Amoxycillin | 3.4 |
  | Cephalexin | 2.9 |
  | Amoxycillin/clavulanate | 2.5 |
  | Esomeprazole | 2.2 |
  | Paracetamol | 2.1 |
  | Paracetamol/codeine | 1.9 |
  | Oxycodone | 1.8 |
  | Atorvastatin | 1.7 |
  | Rosuvastatin | 1.6 |
  | Metformin | 1.6 |
  | Salbutamol | 1.5 |
  | Diazepam | 1.4 |
  | Perindopril | 1.3 |
  | Tramadol | 1.2 |
  | Meloxicam | 1.1 |
  | Thyroxine | 1.1 |
  | Temazepam | 1.1 |
  | Pantoprazole | 1.0 |
  | Warfarin | 1.0 |
  | Betamethasone topical | 1.0 |
  | Prednisolone | 1.0 |
  | Oxycodone/naloxone | 1.0 |

- **Other treatments:**
  - Clinical treatments: 39 per 100 encounters.
  - Preventive lifestyle counselling: 8 per 100 encounters.
  - Procedures: 18 per 100 encounters (excision 17% of procedures, local injection 14%, dressing 14%).
- **Referrals:**
  - 16 per 100 encounters in total: medical specialists 10, allied health 6, hospital/ED 0.6.
  - Specialist referrals: orthopaedics 9%, dermatology 8%, surgery 8%, cardiology 8%.
  - Allied health referrals: physiotherapy 29%, psychology 22%, podiatry 12%, dietetics 9%.
- **Pathology:**
  - 48 orders (or batteries) per 100 encounters (30.8 per 100 problems), with at least one test at 18% of encounters.
  - Chemistry 58.7% of orders, haematology 17.2%, microbiology 13.7%.
  - Table 12.2, orders per 100 encounters:

    | Test | Rate |
    |---|---|
    | FBC (14.0% of all pathology) | 6.7 |
    | Lipids | 3.7 |
    | EUC | 3.2 |
    | TFT | 3.1 |
    | Multi-biochemical analysis | 3.1 |
    | LFT | 2.5 |
    | Glucose/GTT | 2.5 |
    | Urine MCS | 2.0 |
    | Ferritin | 1.9 |
    | HbA1c | 1.5 |
    | CRP | 1.1 |
    | Hormone assay | 0.8 |
    | PSA | 0.7 |
    | B12 | 0.6 |
    | Urine ACR | 0.6 |
    | Vitamin D | 0.4 |
    | Ca/PO4/Mg | 0.3 |
    | Urate | 0.2 |

- **Problems generating pathology (Table 12.3):**

  | Problem | % of contacts with ≥1 test | % of all problem–pathology combinations |
  |---|---|---|
  | Diabetes | 30.4 | 7.1 |
  | Hypertension | 12.7 | 5.7 |
  | General check-up | 25.1 | — |
  | Weakness/tiredness | 69.7 | — |
  | Lipid disorder | 24.6 | — |
  | Abnormal test results | 51.1 | — |
  | UTI | 55.2 | — |

  - Across all problems, 13.7% of problem contacts generated at least one pathology order.
- **Imaging:**
  - 11.0 orders per 100 encounters, with at least one at 9% of encounters.
  - Ultrasound 44.4% of orders (pelvis 0.7 per 100 encounters, shoulder 0.6) and diagnostic radiology 39.1%.
- **Risk factors (adults at encounters):**
  - Overweight 35% and obese 29%.
  - Daily smokers 13% (16% of males, 12% of females).
  - At-risk alcohol use 23%.
  - Adjusted estimates for the attending population: daily smoking 16%, previous smokers 25%, never smoked 56%.
- **Reasons for encounter:** 153 per 100 encounters. The most common were requests for prescriptions, test results and check-ups.
- **MedicineInsight:**
  - Established by NPS MedicineWise in 2011, with de-identified EHRs from over 600 practices.
  - Custodianship moved to the Australian Commission on Safety and Quality in Health Care (ACSQHC) from January 2023. ACSQHC handles data access requests.
  - Linked MedicineInsight data have been used, e.g. 61 NSW practices linked to hospital, ED and death data.
  - Sources: [BMC Med Inform Decis Mak 2025](https://link.springer.com/article/10.1186/s12911-025-03244-9); [IJPDS linkage study](https://ijpds.org/article/view/2118); [IJE Data Resource Profile: MedicineInsight](https://academic.oup.com/ije/article-pdf/48/6/1741/31611108/dyz147.pdf)
- NPS MedicineWise published a "General Practice Insights Report 2016–17" from MedicineInsight data, with public summary statistics — [NPS GPIR 2016–17](https://www.nps.org.au/assets/63df68106933b7b1-100a108a779c-GPIR-2016_17_FinalVersion13-Dec.pdf)
- Patron (University of Melbourne, "Data for Decisions"): 130 Victorian practices, about 1.56 million patients, data from about 1996 to Nov 2020 in the cited study — [BMC Med Inform Decis Mak 2025](https://link.springer.com/article/10.1186/s12911-025-03244-9)

### Inferences
- BEACH per-100-encounter rates can drive the generator's encounter model directly:
  - Number of problems per visit: distribution 61/26/9/3%.
  - Probability that a prescription is written (52% of encounters).
  - Repeats distribution (0 repeats 37%, 5 repeats 36%, 1 repeat 14%).
  - Pathology at 18% of encounters, with diabetes the top driver.
  - Referral mix.
- BEACH predates key changes, so its medicine mix needs updating for 2026: DOACs, SGLT2i and GLP-1 RA have largely displaced warfarin and older agents (see PBS 2024–25, section 3).
- BEACH recorded 76% of prescriptions by brand name. Since active-ingredient prescribing became mandatory for PBS prescriptions from 1 Feb 2021 (background knowledge, unverified), synthetic 2026 prescriptions should mostly show active ingredient first.

### Gaps
- POLAR (Outcome Health) and Lumos (NSW Health linked GP–hospital data): no public summary statistics or licence terms were found this session.
- MedicineInsight under ACSQHC: current public reports and access/licence terms were not confirmed.
- The BEACH decade report (series no. 41) and the "Prevalence and patterns of multimorbidity in Australia" papers (Britt et al., MJA 2008; Harrison et al., BMJ Open 2014/2016) were not fetched. They may give more pair and triad data.

## 3. Prescribing (PBS statistics, Authority/streamlined codes, 60-day dispensing, PBS API)

### Takeaway
In 2024–25, rosuvastatin and atorvastatin were the two most-dispensed PBS medicines. They were followed by PPIs, apixaban, perindopril, metformin and amlodipine, with semaglutide at number 10 and SGLT2 inhibitors in the top 25. This is the best current "base rate" for synthetic chronic medication lists. The PBS public API is free and needs no login, but it is rate limited (one request per 20 seconds, shared) and carries Commonwealth copyright. No Creative Commons licence was found.

### Cited Findings
- **PBS Expenditure and Prescriptions Report 2024–25 headline totals:**
  - Government expenditure was $19.1 billion, 91.7% of total medicine costs.
  - Section 85 subsidised prescriptions numbered 221.46 million, including Prescriber Bag. Of these, 194.35 million were concessional and 26.71 million general.
  - The average price per subsidised prescription was $66.81.
  - Sources: [PBS Expenditure and Prescriptions Report 2024–25](https://www.pbs.gov.au/info/statistics/expenditure-prescriptions/expenditure-prescriptions-report-1-july-2024-30-june-2025); [report tables PDF](https://www.pbs.gov.au/statistics/expenditure-prescriptions/2024-2025/Expenditure-prescriptions-report-tables-2024-25.PDF)
- **Top 50 PBS drugs by subsidised prescriptions, 2024–25 (Table 5(b); S85 + S100 including Prescriber Bag, excluding under-co-payment):**

  | Rank | Medicine | Subsidised prescriptions |
  |---|---|---|
  | 1 | Rosuvastatin | 9,479,981 |
  | 2 | Atorvastatin | 7,483,831 |
  | 3 | Pantoprazole | 7,389,809 |
  | 4 | Esomeprazole | 5,335,618 |
  | 5 | Apixaban | 4,235,206 |
  | 6 | Perindopril | 3,708,781 |
  | 7 | Metformin | 3,682,542 |
  | 8 | Amlodipine | 3,061,600 |
  | 9 | Pregabalin | 3,012,693 |
  | 10 | Semaglutide | 2,819,530 |
  | 11 | Salbutamol | 2,733,615 |
  | 12 | Sertraline | 2,612,578 |
  | 13 | Escitalopram | 2,571,161 |
  | 14 | Mirtazapine | 2,505,111 |
  | 15 | Rivaroxaban | 2,453,795 |
  | 16 | Cefalexin | 2,397,681 |
  | 17 | Candesartan | 2,371,450 |
  | 18 | Telmisartan | 2,339,779 |
  | 19 | Irbesartan | 2,240,050 |
  | 20 | Lisdexamfetamine | 2,196,214 |
  | 21 | Budesonide + formoterol | 2,124,078 |
  | 22 | Oxycodone | 2,035,208 |
  | 23 | Empagliflozin | 2,034,950 |
  | 24 | Dapagliflozin | 1,915,738 |
  | 25 | Paracetamol | 1,902,047 |
  | 26 | Venlafaxine | 1,847,046 |
  | 27 | Dutasteride + tamsulosin | 1,838,671 |
  | 28 | Bisoprolol | 1,832,301 |
  | 29 | Amoxicillin | 1,804,333 |
  | 30 | Amitriptyline | 1,795,971 |
  | 31 | Metoprolol tartrate | 1,783,494 |
  | 32 | Ramipril | 1,766,683 |
  | 33 | Paracetamol + codeine | 1,729,605 |
  | 34 | Methylphenidate | 1,688,440 |
  | 35 | Ezetimibe | 1,662,752 |
  | 36 | Clopidogrel | 1,617,394 |
  | 37 | Atenolol | 1,601,153 |
  | 38 | Rabeprazole | 1,591,895 |
  | 39 | Fluticasone propionate + salmeterol | 1,571,205 |
  | 40 | Buprenorphine | 1,554,221 |
  | 41 | Perindopril + amlodipine | 1,515,973 |
  | 42 | Lercanidipine | 1,512,187 |
  | 43 | Amoxicillin + clavulanic acid | 1,455,625 |
  | 44 | Furosemide | 1,408,637 |
  | 45 | Duloxetine | 1,380,513 |
  | 46 | Oxycodone + naloxone | 1,364,638 |
  | 47 | Prednisolone | 1,296,487 |
  | 48 | Diazepam | 1,294,595 |
  | 49 | Tapentadol | 1,293,517 |
  | 50 | Doxycycline | 1,279,915 |

  - Semaglutide's average price was $134.56 per prescription, against about $17–18 for generics such as statins.
  - Source: [PBS 2024–25 report tables, Table 5(b)](https://www.pbs.gov.au/statistics/expenditure-prescriptions/2024-2025/Expenditure-prescriptions-report-tables-2024-25.PDF)
- The 2024–25 report tables also cover:
  - Prescriptions by gender and age group (Fig 5).
  - Continued dispensing by ATC level 1 (Tables 16a/b).
  - Discounted prescriptions (the $1 co-payment discount; Tables 15a/b).
  - NDSS supplement.
  - Source: [PBS 2024–25 report tables](https://www.pbs.gov.au/statistics/expenditure-prescriptions/2024-2025/Expenditure-prescriptions-report-tables-2024-25.PDF)
- RACGP newsGP published top-10 lists of PBS drugs by cost and by volume. Pembrolizumab is the top drug by cost ($684.8 million, 80,712 prescriptions), and semaglutide is high on both lists — [newsGP "What were this year's most prescribed drugs"](https://www1.racgp.org.au/newsgp/clinical/what-were-this-year-s-most-prescribed-drugs)
- **60-day prescriptions:**
  - The PBS maintains a "60-day prescriptions – PBS medicines and item codes" browse list. Columns are prescriber type, item code, name/strength, maximum packs, maximum units and repeats — [PBS 60-day prescriptions](https://www.pbs.gov.au/browse/60-day-dispensing)
  - Classes in the program include:
    - DOACs for non-valvular AF
    - Ezetimibe
    - Febuxostat for chronic gout
    - Ticagrelor after ACS
  - Source: [Primary Health Tasmania, 60-day prescribing of Streamlined Authority medicines](https://primaryhealthtas.com.au/2024/01/60-day-prescribing-and-dispensing/)
  - Some 60-day items need specific streamlined authority codes. For example, code 15559 (from 1 Sep 2024) covers 60-day unit-dose tear supplements, and the Hylo-Forte/Hylo-Fresh code was amended to 6172 in April 2025 — [Optometry Australia](https://www.optometry.org.au/therapeutics/new-60-day-dispensing-streamline-authority-code-15559/)
- **Streamlined authority:** the PBS publishes a "Streamlined Authority" browse list of codes by item, e.g. apixaban. Each code is tied to a specific item and restriction — [PBS Streamlined Authority](https://www.pbs.gov.au/browse/streamlined-authority)
- **PBS API:**
  - The public API always shows current PBS Schedule data. It "is freely available to everyone, no login is required" and is updated on the first day of each month.
  - The past 12 months of schedules are accessible.
  - Rate limit: one request per twenty seconds, shared across all concurrent users of the public API.
  - The API is listed in the Health Data API Catalogue (data-api-portal.health.gov.au).
  - An embargo API (advance schedule data) requires an individual to accept terms and conditions.
  - Sources: [PBS API – Accessing the public API](https://data.pbs.gov.au/api/api-public.html); [PBS API FAQ](https://data.pbs.gov.au/api/api-faq.html); [PBS API](https://data.pbs.gov.au/api/pbs-api.html)
  - The PBS API V3 data dictionary (v3.7.8) carries a Commonwealth of Australia copyright notice. No Creative Commons grant was found — [PBS API V3 Data Dictionary v3.7.8](https://data.pbs.gov.au/download/api/files/PBS-API-V3-Data-Dictionary-v3.7.8.pdf)
  - The PBS moved to new schedule data via the API and API CSV files from December 2024 — [PBS news, Dec 2024](https://www.pbs.gov.au/news/2024/12/new-pbs-schedule-data-api-and-api-csv-files)

### Inferences
- A realistic 2026 chronic medication list for a T2DM + HTN + dyslipidaemia patient would typically combine:
  - Metformin
  - An SGLT2i (empagliflozin or dapagliflozin) and/or a GLP-1 RA (semaglutide)
  - A statin (rosuvastatin or atorvastatin) with or without ezetimibe
  - An ACEi (perindopril or ramipril) or ARB (candesartan, telmisartan or irbesartan) with or without amlodipine or lercanidipine
  - Often a PPI
  This mirrors the PBS top-25.
- For AF, the generator should favour apixaban or rivaroxaban over warfarin (apixaban was 4.2 million prescriptions in 2024–25).
- For heart failure, use bisoprolol or metoprolol, furosemide, an SGLT2i and an ACEi or ARB.
- For COPD and asthma, use budesonide/formoterol, fluticasone/salmeterol and salbutamol. Triple inhalers did not appear in the top 50.
- Continued-dispensing and 60-day tables suggest synthetic medication lists should record quantity and repeats consistent with 30-day or 60-day supply.
- ReportTriage cares about "recently started medicines". PBS item codes (via the public API) could be stored alongside drugref identifiers in synthetic records. The API's Commonwealth copyright and the "use at own risk" note should be checked before redistributing extracted PBS data under AGPL. Storing item codes (facts) is likely lower risk than copying restriction text (inference, not legal advice).

### Gaps
- The exact real format of a streamlined authority code on a prescription is not described in this session's sources. Background knowledge, unverified: a 4–5 digit numeric code written on the prescription.
- A definitive list of which chronic disease medicines need Authority Required (STREAMLINED) or phone/online authority was not retrieved. Background knowledge, unverified: most DOACs, SGLT2i, GLP-1 RA, DPP-4i, ezetimibe combinations and tiotropium-class inhalers are Authority Required (STREAMLINED). The PBS restriction text should be pulled from the API to confirm.
- 60-day dispensing history (staged rollout from 1 Sept 2023, about 300 medicines in total) is background knowledge, unverified this session.
- PBS co-payment amounts for 2026 were not verified. Background knowledge, unverified: a general co-payment reduction to $25 from 1 Jan 2026.
- AIHW medicines data and the "Australian Statistics on Medicines" annual publication were not fetched. Their licence was also not confirmed. The PBS report licence notice was not visible in the extracted text.
- The PBS API Terms of Use page (data.pbs.gov.au) did not show an explicit licence grant. The question remains open; the contact is HPP.Support@health.gov.au.

## 4. Clinical guidelines for monitoring schedules and targets

### Takeaway
Only partial verification was possible this session:
- **Red Book:** RACGP Red Book 10th edition (June 2024, GRADE-based) is confirmed.
- **CKD:** the KHA CKD primary care handbook is hosted on kidney.org.au, recommending annual Kidney Health Checks for people with diabetes or hypertension and a BP target below 130/80 in CKD.
- **Hypertension:** the new Heart Foundation/Stroke Foundation/Hypertension Australia guideline is a living modular update of the 2016 guideline (a search result described it as 2017), with first modules expected mid-2026; release was not confirmed.
- **Not verified:** diabetes handbook targets, COPD-X, Asthma Handbook, AF and HF guideline status, and Therapeutic Guidelines/AMH licence terms. See Gaps.

### Cited Findings
- **RACGP Red Book:**
  - The 10th edition of "Guidelines for preventive activities in general practice" was launched in June 2024. It is 370 pages, uses the GRADE framework and adds topics such as anxiety, gambling, sleep disorders, eating disorders and elder abuse.
  - It is the first update in eight years; the 9th edition dates from 2016.
  - It is available on the RACGP website.
  - Sources: [RACGP media release June 2024](https://www.racgp.org.au/gp-news/media-releases/2024-media-releases/june-2024/new-racgp-red-book-gives-gps-actionable-advice); [newsGP](https://www1.racgp.org.au/newsgp/racgp/flagship-preventive-health-guidelines-get-first-up); [Tasmanian Health copy, last updated 24 Sep 2024](https://www.health.tas.gov.au/sites/default/files/2025-07/RACGP%20-%20Guidelines%20for%20preventative%20activities%20in%20general%20practice.pdf)
- **Kidney Health Australia "Chronic Kidney Disease (CKD) Management in Primary Care" handbook:**
  - The file is labelled "handbook_2020.1", uploaded to kidney.org.au in December 2025.
  - If urine ACR and eGFR are normal, repeat the Kidney Health Check in 1–2 years, or annually if diabetes or hypertension is present.
  - Abnormal results: repeat eGFR within 7 days, and repeat urine ACR twice.
  - BP target in CKD below 130/80 mmHg.
  - Source: [KHA CKD Management in Primary Care](https://kidney.org.au/wp-content/uploads/2025/12/CKD-Management-in-Primary-Care_handbook_2020.1.pdf) (search-snippet level; the full stage-based monitoring table was not extracted)
- **KDIGO 2022 (international context, cited by Australian practice):**
  - Individualised HbA1c target from below 6.5% to below 8.0% in diabetes + CKD not on dialysis.
  - eGFR and ACR every 3–12 months.
  - HbA1c twice yearly, up to 4 times yearly if not at target or after a therapy change.
  - A KDIGO 2026 diabetes–CKD update public review draft was posted in March 2026.
  - Sources: [KDIGO 2022 Diabetes in CKD guideline](https://kdigo.org/wp-content/uploads/2022/10/KDIGO-2022-Clinical-Practice-Guideline-for-Diabetes-Management-in-CKD.pdf); [KDIGO 2026 public review draft](https://kdigo.org/wp-content/uploads/2026/03/KDIGO-2026-Diabetes-and-CKD-Guideline-Update-Public-Review-Draft-March-2026.pdf)
- **Hypertension:**
  - The Heart Foundation, Stroke Foundation and Hypertension Australia are developing a new guideline using a "dynamic modular", living approach.
  - It updates the 2016 Heart Foundation guideline (described as 2017 in one source).
  - A Heart Lung Circ 2025 piece says the first modules are expected for release in mid-2026, after earlier plans for early 2025.
  - The Heart Foundation page (updated 13 Nov 2024) said the update would "commence in 2025".
  - Sources: [Heart Foundation – dynamic modular approach](https://www.heartfoundation.org.au/for-professionals/clinical-guidelines-pioneering-dynamic-modular-approach); [Heart Lung Circ 2025 "Hypertension and lipid clinical guidelines"](https://www.heartlungcirc.org/article/S1443-9506(24)01942-5/fulltext)
  - A PMC paper compares antihypertensive eligibility "under the 2025 versus 2017 hypertension guidelines". It most likely refers to the US/ACC 2025 guideline, not the Australian one; not verified — [PMC12859489](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12859489/)

### Inferences
These are monitoring cadences a generator could use. They are consistent with the cited KHA and KDIGO material and with conventional Australian practice. Where they go beyond the cited text, treat them as provisional until the Australian handbooks are checked.
- **T2DM:**
  - HbA1c 3–6-monthly, more often after therapy changes.
  - Annual lipids, eGFR/EUC and urine ACR.
  - Annual eye and foot checks (cycle of care).
- **CKD:** eGFR and ACR 3–12-monthly by stage, with BP below 130/80.
- **HTN:** annual EUC and lipids, and a CVD risk estimate.
- **AF on DOAC:** at least annual eGFR, FBC and LFT, more often if CrCl is reduced. This is needed for DOAC dose checks and is ReportTriage-relevant.
- **HF:** EUC after ACEi, ARB or MRA titration, plus BNP or echo as needed.
- **COPD:** spirometry at diagnosis and periodically.
- **Asthma:** an asthma action plan review.

### Gaps
- RACGP "Management of type 2 diabetes: A handbook for general practice":
  - Edition (background knowledge, unverified: 2020, updated online), the general HbA1c target (background knowledge, unverified: at or below 53 mmol/mol (7%), individualised) and the cycle-of-care schedule were not verified.
  - Licence not confirmed (RACGP content is usually © RACGP, with personal and non-commercial use permitted).
- KHA CKD handbook: the stage-based monitoring frequency table (the "CKD-go" app and handbook) and the licence were not extracted.
- Heart failure: the NHFA/CSANZ 2018 guideline status in 2026 (whether superseded) was not checked.
- AF: the NHFA/CSANZ 2018 AF guideline, and any 2025–26 Australian update (CHA2DS2-VA adoption), were not checked.
- COPD-X:
  - Current version and licence not checked. Background knowledge, unverified: a Lung Foundation Australia/TSANZ living guideline, updated several times a year.
  - Also unverified: the COPD-X Concise Guide.
- Australian Asthma Handbook (National Asthma Council): current version and licence not checked.
- Australian CVD risk guideline 2023 (Aus CVD Risk Calculator): not checked this session. Background knowledge, unverified: risk assessment aged 45–79, and 30–79 for First Nations people.
- Therapeutic Guidelines and the Australian Medicines Handbook:
  - Not checked this session. Both are understood to be subscription, copyright-restricted products (background knowledge, unverified).
  - Their text should not be reproduced in synthetic data; use them only to inform parameter choices.

## 5. MBS chronic disease management items and related care-cycle items (as of late 2026)

### Takeaway
From 1 July 2025, GP Chronic Condition Management Plans (GPCCMPs) replaced GPMPs (721) and TCAs (723).

| Item | Service |
|---|---|
| 965 | Prepare a plan, face to face (video 92029) |
| 967 | Review a plan, face to face (video 92030) |
| 392 / 393 | Prepare / review by a prescribed medical practitioner (video 92060 / 92061) |

- Fee: $156.55 for GPs, for both preparing and reviewing.
- Preparation: once per 12 months. Review: every 3 months, if clinically relevant.
- MyMedicare-registered patients must use their registered practice.
- Allied health access requires a plan prepared or reviewed in the last 18 months.
- Pre-July-2025 GPMPs/TCAs remain valid until 30 June 2027.

These rules set the cadence and wording of synthetic care-plan notes.

### Cited Findings
- **Ceased and replacement items:**
  - From 1 July 2025 these items ceased: GPMP 229, 721, 92024, 92055; TCA 230, 723, 92025, 92056; reviews 233, 732, 92028, 92059.
  - They were replaced by: prepare 965 (GP) / 392 (PMP), video 92029 / 92060; review 967 / 393, video 92030 / 92061.
  - Source: [MBS Online factsheet "Upcoming Changes to Chronic Disease Management Framework – GPCCMPs" (last updated 22 May 2025)](https://www.mbsonline.gov.au/internet/mbsonline/publishing.nsf/650f3eec0dfb990fca25692100069854/35bc9280594efa33ca258c9200126149/$FILE/PDF%20Version%20-%20Upcoming%20Changes%20to%20Chronic%20Disease%20Management%20Framework%20-%20GPCCMPs.pdf); [RACGP 1 July 2025 MBS updates](https://www.racgp.org.au/running-a-practice/practice-resources/medicare/medicare-benefits-schedule/1-july-2025-mbs-updates)
  - Multidisciplinary care plan items for residential aged care (231, 232, 729, 731, 92026, 92027, 92057, 92058) are unaffected — [RACGP](https://www.racgp.org.au/running-a-practice/practice-resources/medicare/medicare-benefits-schedule/1-july-2025-mbs-updates)
- **Legal basis:** the Health Insurance Legislation Amendment (2025 Measures No. 1) Regulations 2025 (F2025L00616) inserted 965, 967, 392 and 393. Its explanatory statement gives the transition period as 1 July 2025 to 30 June 2027 — [Federal Register of Legislation F2025L00616](https://www.legislation.gov.au/F2025L00616/asmade/2025-05-29/text/original/pdf); [Explanatory statement](https://www.legislation.gov.au/F2025L00616/asmade/2025-05-29/es/original/pdf)
- **Eligibility:**
  - One or more chronic medical conditions present (or likely to be present) for at least 6 months, or terminal.
  - "There is no list of eligible conditions"; eligibility is the GP's clinical judgement.
  - Not available to residents of residential aged care facilities, who use multidisciplinary care plans instead.
  - Source: [MBS GPCCMP factsheet](https://www.mbsonline.gov.au/internet/mbsonline/publishing.nsf/650f3eec0dfb990fca25692100069854/35bc9280594efa33ca258c9200126149/$FILE/PDF%20Version%20-%20Upcoming%20Changes%20to%20Chronic%20Disease%20Management%20Framework%20-%20GPCCMPs.pdf)
- **Fees and frequency:**
  - Fee: $156.55 (GP) and $125.30 (PMP).
  - Preparation: once every 12 months if clinically relevant; a new plan each year is not required.
  - Review: every 3 months if clinically relevant.
  - Both can be done earlier in exceptional circumstances.
  - Neither can be co-claimed on the same day as general attendance items.
  - Plans do not expire, but allied health and other services require a plan prepared or reviewed in the previous 18 months.
  - Both can be claimed with bulk billing incentives, and are in the Bulk Billing Practice Incentive Program from 1 Nov 2025.
  - Source: [MBS GPCCMP factsheet](https://www.mbsonline.gov.au/internet/mbsonline/publishing.nsf/650f3eec0dfb990fca25692100069854/35bc9280594efa33ca258c9200126149/$FILE/PDF%20Version%20-%20Upcoming%20Changes%20to%20Chronic%20Disease%20Management%20Framework%20-%20GPCCMPs.pdf)
- **Required plan content** (the template for synthetic care plans): a written plan describing
  - the patient's chronic condition(s) and associated health care needs
  - health and lifestyle goals developed using shared decision-making
  - actions to be taken by the patient
  - treatment and services likely to be needed
  - multidisciplinary services and their purposes, if needed
  - review arrangements, including the proposed timeframe.

  The process must also include:
  - recording patient consent and agreement
  - offering a copy to the patient (and carer, if appropriate)
  - adding a copy to the medical record.

  Uploading to My Health Record is encouraged, with consent. A practice nurse, Aboriginal and Torres Strait Islander Health Practitioner or Aboriginal Health Worker may assist.
  — [MBS GPCCMP factsheet](https://www.mbsonline.gov.au/internet/mbsonline/publishing.nsf/650f3eec0dfb990fca25692100069854/35bc9280594efa33ca258c9200126149/$FILE/PDF%20Version%20-%20Upcoming%20Changes%20to%20Chronic%20Disease%20Management%20Framework%20-%20GPCCMPs.pdf)
- **Review content:**
  - The GP must discuss and document progress against the plan's goals and whether updates are needed.
  - This takes into account input from multidisciplinary team members.
  - Review arrangements must be updated.
  - Consent must be recorded and a copy offered and filed.
  - A pre-July-2025 GPMP/TCA is transitioned by preparing a new GPCCMP, not by using the review item.
  - Source: [MBS GPCCMP factsheet](https://www.mbsonline.gov.au/internet/mbsonline/publishing.nsf/650f3eec0dfb990fca25692100069854/35bc9280594efa33ca258c9200126149/$FILE/PDF%20Version%20-%20Upcoming%20Changes%20to%20Chronic%20Disease%20Management%20Framework%20-%20GPCCMPs.pdf)
- **Services available under a GPCCMP:**
  - Up to 5 individual allied health services per calendar year (10 for Aboriginal or Torres Strait Islander patients).
  - Up to 5 services by a practice nurse or Aboriginal and Torres Strait Islander Health Practitioner on behalf of the GP.
  - For type 2 diabetes, assessment for group dietetics, diabetes education or exercise physiology, then up to 8 group services per year.
  - Collaboration with two providers and allied health "acceptance" are no longer required. Referral is by ordinary referral letter, but allied health must still report back after the first service.
  - Sources: [MBS GPCCMP factsheet](https://www.mbsonline.gov.au/internet/mbsonline/publishing.nsf/650f3eec0dfb990fca25692100069854/35bc9280594efa33ca258c9200126149/$FILE/PDF%20Version%20-%20Upcoming%20Changes%20to%20Chronic%20Disease%20Management%20Framework%20-%20GPCCMPs.pdf); [RACGP](https://www.racgp.org.au/running-a-practice/practice-resources/medicare/medicare-benefits-schedule/1-july-2025-mbs-updates)
- **MyMedicare:** patients registered with MyMedicare must access GPCCMP items through their enrolled practice. Others use their usual GP — [MBS GPCCMP factsheet](https://www.mbsonline.gov.au/internet/mbsonline/publishing.nsf/650f3eec0dfb990fca25692100069854/35bc9280594efa33ca258c9200126149/$FILE/PDF%20Version%20-%20Upcoming%20Changes%20to%20Chronic%20Disease%20Management%20Framework%20-%20GPCCMPs.pdf)
- **Transition:**
  - Patients with a GPMP or TCA before 1 July 2025 can continue those services for two years.
  - From 1 July 2027, a GPCCMP is required for ongoing allied health access and for domiciliary medication management reviews (HMR).
  - Sources: [RACGP](https://www.racgp.org.au/running-a-practice/practice-resources/medicare/medicare-benefits-schedule/1-july-2025-mbs-updates); [MBS Online overview factsheet](https://mbsonline.gov.au/internet/mbsonline/publishing.nsf/650f3eec0dfb990fca25692100069854/35bc9280594efa33ca258c9200126149/$FILE/PDF%20Version%20-%20Upcoming%20Changes%20to%20Chronic%20Disease%20Management%20Framework%20-%20Overview.PDF)
  - The MBS explanatory notes are on MBS Online (mbsm12, "GP Chronic Condition Management Plans"). This page returned 503 to the fetch tool — [Services Australia MBS note](https://hpe.servicesaustralia.gov.au/html/mbs/mbsm12.htm)
- **Other 1 July 2025 changes:**
  - 2.4% indexation.
  - COVID-19 vaccine items ceased.
  - Temporary heart health assessment items 699 and 177 extended for 3 years.
  - Urine MCS item 69333 restricted to clinical indication, with exceptions including kidney disease monitoring and recurrent UTI.
  - An 11-month frequency limit on B12 item 66839.
  - Source: [RACGP 1 July 2025 MBS updates](https://www.racgp.org.au/running-a-practice/practice-resources/medicare/medicare-benefits-schedule/1-july-2025-mbs-updates)
- **Health assessments:**
  - Time-tiered items 701 (brief, under 30 min), 703 (30–45 min), 705 (45–60 min) and 707 (over 60 min). These are used for the 75+ annual assessment, the 45–49 assessment and similar.
  - Item 715 is the Aboriginal and Torres Strait Islander health assessment, untimed.
  - The 715 frequency is reported as every 9 months by one secondary source; this is unverified against the MBS. The ASKMBS GP advisory (updated July 2025) covers their interaction.
  - Sources: [ASKMBS Advisory #1 General practice services, July 2025](https://www.health.gov.au/sites/default/files/2025-06/askmbs-advisory-1-general-practice-services_0.pdf); [Cubiko KB, health assessment items](https://kb.cubiko.com.au/en/health-assessment-items-and-workflow); [Murray PHN MBS desktop guide (Feb 2026)](https://murrayphn.org.au/wp-content/uploads/2026/02/MBS-items-desktop-guide.pdf)

### Inferences
- A realistic chronic patient timeline from mid-2025 onwards:
  - One GPCCMP preparation (965) per year at most, often only once, with reviews (967) every 3–6 months alongside pathology recalls.
  - Allied health referrals by letter, capped at 5 per calendar year.
  - Patients with pre-July-2025 GPMPs/TCAs (721/723/732) appearing in history until 30 June 2027.
- Synthetic records dated before 1 July 2025 should use 721/723/732 and "GPMP/TCA" language. Records dated on or after that date should use "GPCCMP", 965/967 and MyMedicare registration. Mixed histories are realistic.
- The required plan elements (conditions and needs, patient goals, patient actions, treatments and services, referrals and their purposes, review date, consent recorded, copy offered) can become the fixed section headings of a synthetic care plan.

### Gaps
- Mental health:
  - GP Mental Health Treatment Plan items (2700/2701/2715/2717, review 2712) and any 2025–26 changes were not verified.
  - Background knowledge, unverified: a "Mental Health Treatment Plan" was proposed to be renamed or restructured, with MyMedicare links, from 1 Nov 2025.
  - Check MBS Online.
- Home Medicines Review (item 900, annual) and RMMR (903) rules were not verified this session.
- Diabetes cycle of care: whether Practice Incentive Program/SIP items still exist in 2026 was not verified. Background knowledge, unverified: PIP Diabetes was replaced by the Workforce Incentive Program/WIP and the PIP Quality Improvement incentive in 2019–20.
- MyMedicare details (registration rules, the GP Chronic Conditions Management/aged-care incentive payments, Bulk Billing Practice Incentive Program from 1 Nov 2025): only partially confirmed.
- The 715 frequency and the 75+ annual rule need confirmation from the MBS explanatory notes (AN.0.36 etc.; [MBS note AN.0.36](https://www9.health.gov.au/mbs/fullDisplay.cfm?type=note&q=AN.0.36&qt=noteID) was not fetched).
- Licence: MBS Online content is Commonwealth copyright. Its exact reuse terms were not verified.

## 6. What Australian GP progress notes and care plans look like (record-keeping standards, conventions, examples)

### Takeaway
The required content of each consultation record is in RACGP Standards 5th edition, Criterion C7.1 (not GP6.1, which covers vaccine potency):
- date
- who conducted the consultation
- mode of communication
- reason for consultation
- relevant clinical findings (history, examination, investigations)
- allergies
- diagnosis where appropriate
- management plan, including the expected review process.

Medical defence organisations stress legibility so another practitioner could take over care, and warn against personal shorthand and obscure abbreviations. No authoritative Australian list of GP abbreviations was found.

### Cited Findings
- **RACGP Standards for general practices (5th edition), Criterion C7.1 "Content of patient health records":**
  - Patient health records must contain the reason for the consultation; relevant clinical findings, including history, examinations and investigations; allergies; diagnosis (if appropriate); and the recommended management plan with the expected review process.
  - Each record must also show the date, who conducted the consultation and the communication method (e.g. face to face, phone, video).
  - Records, including scans of external reports, must be legible enough that another practitioner could take over care.
  - Sources: [RACGP Criterion C7.1](https://www.racgp.org.au/running-a-practice/practice-standards/standards-5th-edition/standards-for-general-practices-5th-ed/core-standards/core-standard-7/criterion-c7-1-content-of-patient-health-records); [RACGP Standards 5th edition PDF](https://www.racgp.org.au/getattachment/ece472a7-9a15-4441-b8e5-be892d4ffd77/Standards-for-general-practices-5th-edition.aspx)
- **Avant:**
  - Records should not be written in personal shorthand or obscure abbreviations.
  - Acronyms and abbreviations should be checked for clarity.
  - Each entry should be comprehensible enough that another practitioner can continue the patient's care.
  - These guides date from 2010 and 2013.
  - Sources: [Avant "Medical records: what you absolutely must know" (2013)](https://trainitmedical.com.au/wp-content/uploads/2012/12/Avant-Medical-Records-what-you-absolutely-must-know.pdf); [Avant "Medical records and you" (2010)](https://member.avant.org.au/uploadedFiles/content/resources/member/risk-201008-medical-records-and-you.pdf)
- **BEACH content patterns that shape note structure:**
  - About 1.5 reasons for encounter and 1.54 problems per visit.
  - Requests for prescriptions, test results and check-ups are the most common reasons for encounter.
  - 19% of problems remain symptom-level (undiagnosed).
  - Preventive counselling occurs at 8 per 100 encounters.
  - Source: [BEACH 2015–16](https://www.sydney.edu.au/content/dam/corporate/documents/faculty-of-medicine-and-health/research/research-collaborations-networks-and-groups/40general-practice-activity-in-australia-2015-16.pdf)
- **SynGP500** (see section 7) is an example corpus of synthetic Australian GP notes and could serve as a style reference — [arXiv 2512.15259](https://arxiv.org/pdf/2512.15259)
- **Care plan template elements:** see the GPCCMP required content in section 5 — [MBS GPCCMP factsheet](https://www.mbsonline.gov.au/internet/mbsonline/publishing.nsf/650f3eec0dfb990fca25692100069854/35bc9280594efa33ca258c9200126149/$FILE/PDF%20Version%20-%20Upcoming%20Changes%20to%20Chronic%20Disease%20Management%20Framework%20-%20GPCCMPs.pdf). A PHN-published GPCCMP template exists (AHCSA, May 2026), but its content was not reviewed — [AHCSA GPCCMP template](https://ahcsa.org.au/wp-content/uploads/2026/05/General-Practitioner-Chronic-Condition-Management-Plan-GPCCMP.pdf); [HNECC PHN CCM MBS User Guide July 2025](https://hnc.org.au/wp-content/uploads/2025/07/CCM-MBS-User-Guide-July-2025.pdf); [Primary Health Tasmania Chronic Conditions Management QI workbook June 2025](https://www.primaryhealthtas.com.au/wp-content/uploads/2025/11/Chronic-Conditions-Management-Quality-Improvement-workbook-June-2025.pdf)

### Inferences
- A synthetic progress note that satisfies C7.1 should carry:
  - a header with date, time, clinician and mode (F2F, phone or video)
  - "Reason for visit"
  - "Hx" (history)
  - "O/E" (examination: BP, HR, weight, BMI, and system findings)
  - "Ix" (results reviewed, e.g. "HbA1c 58 mmol/mol (prev 54)")
  - "Imp" or "Dx" (impression or diagnosis)
  - "Plan", with a recall interval
  - an allergy status visible in the record.
  Australian GP notes commonly use this Hx/O/E/Imp/Plan style rather than formal SOAP headings. This is a practitioner convention, not documented in the sources found.
- Abbreviations should be common and unambiguous (BP, HR, T2DM, CKD, eGFR, ACR, AF, HTN, NAD, Rx, Ix, F/U, r/v, PRN). The generator should avoid idiosyncratic shorthand, matching Avant's advice.

### Gaps
- RACGP Standards 6th edition: whether it was released or in force by late 2026 was not checked. The 5th edition criteria were cited from the RACGP site.
- No published sample Australian GP progress notes were found: no RACGP training resources, AJGP case-note examples, MIPS or MDA National guidance, and no current (2024–26) Avant guidance.
- No authoritative Australian GP abbreviation list was found. ACSQHC's "Recommendations for terminology, abbreviations and symbols used in medicines documentation" is a likely source (background knowledge, unverified).

## 7. Existing Australian synthetic GP record datasets

### Takeaway
SynGP500 (arXiv, December 2025) is described by its authors as the first publicly available synthetic Australian general practice clinical text corpus: 500 notes, usable without ethics approval. It is free text only, not structured problem, medication and result lists. No synthetic structured Australian GP EHR dataset was found.

### Cited Findings
- **SynGP500:** "A Clinically-Grounded Synthetic Dataset of Australian General Practice Medical Notes". 500 synthetic GP notes, described as the first publicly available Australian general practice clinical text corpus that is synthetic, privacy-preserving and accessible without ethics approval — [arXiv 2512.15259](https://arxiv.org/pdf/2512.15259)
- **Real-data custodians (not synthetic; access by application):**
  - MedicineInsight (ACSQHC).
  - Patron (University of Melbourne).
  - Sources: [BMC Med Inform Decis Mak 2025](https://link.springer.com/article/10.1186/s12911-025-03244-9); [IJE MedicineInsight profile](https://academic.oup.com/ije/article-pdf/48/6/1741/31611108/dyz147.pdf)

### Inferences
- SynGP500 could serve as a style reference or validation set for note text. Its licence must be checked before use with AGPL-3.0 code.
- ReportTriage's need for longitudinal results, trends and medicine start dates is not met by any Australian synthetic dataset found. This supports building one from the parameters above.

### Gaps
- SynGP500 licence, repository location (e.g. GitHub or Hugging Face) and generation method were not confirmed. The arXiv PDF was not fetched.
- Whether Synthea has an Australian module or configuration (AU demographics and PBS medicines) was not searched.
- Not searched: CSIRO/AEHRC synthetic data work and Australian Data Research Commons synthetic health datasets.
