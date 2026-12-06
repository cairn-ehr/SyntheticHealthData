# Evidence for children's acute illness episodes: visit rates, presentations, management, doses, follow-up

Research date: 2026-12-03. Cohort year represented: 2025. Acute episodes for children aged 0 to 17 seen by a GP.

## How to read this file

- **How read** column: `data file` = I downloaded the workbook and read the cells; `full text` = I read the
  article, PDF or web page itself (for web pages, through a fetch tool that returns the page text);
  `abstract` = I read only the PubMed abstract; `read as a search summary` = I read a web search's summary of
  the page, not the page; `derived` = my arithmetic on figures read from the cited sources.
- **Not found** means no source could be reached. The value beside it is marked **Suggested, judgement:** and
  gives its reasoning.
- BEACH (Bettering the Evaluation and Care of Health, University of Sydney) ended in 2016. It is the only
  national source of what GPs manage at encounters with children, so most presentation and management figures
  are from 2007 to 2015. GP antibiotic use has been falling, so treat BEACH antibiotic rates as upper bounds.
- BEACH rates are "per 100 encounters" (how often a problem is managed at a visit) or "per 100 problems" (how
  often a problem gets a treatment). A child's visit manages about 1.16 to 1.19 problems (section 1).

## 1. Visit rates

Workbook: Department of Health, Disability and Ageing, "General Practice Workforce providing Primary Care
services in Australia", calendar years 2020 to 2025, sheet "National - Patients", 2025 column,
https://hwd.health.gov.au/resources/data/dataset-gp-calendar-years-2020-to-2025.xlsx (downloaded 2026-12-03,
the same workbook `population.md` cites). "Services" are all MBS services by primary care GPs; non-referred
attendances are 146.2 of 171.5 million services (85%) across all ages. The sheet splits by age only, not age by sex.

Population: ABS, "National, state and territory population, Jun 2025", data cube 31010do002_202506.xlsx,
Table 8 (estimated resident population by single year of age and sex, 30 June 2025), released 18 December 2025,
https://www.abs.gov.au/statistics/people/population/national-state-and-territory-population/jun-2025.

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| GP services: 0-4 8,041,925; 5-9 4,715,442; 10-14 4,677,360; 15-19 5,955,339 | AU, 2025 | HWD workbook above | data file | Numerators | High |
| Services per patient who attended: 0-4 5.50; 5-9 3.62; 10-14 3.58; 15-19 4.36 | AU, 2025 | HWD workbook above | data file | Visits per **attending** child per year | High |
| Resident population: 0-4 1,517,435; 5-9 1,603,779; 10-14 1,682,566; 15-17 1,014,952; 15-19 1,704,322 (boys 51.3 to 51.5% in every band) | AU, 30 June 2025 | ABS data cube above | data file | Denominators | High |
| Services per resident child: 0-4 5.30; 5-9 2.94; 10-14 2.78; 15-19 3.49; under 15 together 3.63. Share of children who attended at least once: 0-4 0.96; 5-9 0.81; 10-14 0.78; 15-19 0.80 | AU, 2025 | Both of the above | derived | Visits per child per year: 0-4 5.3; 5-9 2.9; 10-14 2.8; 15-17 3.5 (the 15-19 figure; 18 and 19 year olds probably attend more, so 15-17 may be a little lower) | High for 0-14; medium for 15-17 |
| 82.9% of children under 15 attended a GP at least once a year; 3.8 visits per head of population per year (Medicare claims and ABS population) | AU, 2012-15 | Bayram C, Harrison C, Charles J, Britt H. "'The kids are alright' - Changes in GP consultations with children 2000-15". Aust Fam Physician 2015;44(12):877-9. PMID 27054203. https://www.racgp.org.au/getattachment/861170eb-7dcc-4528-b7e8-c8bfcbd1f59a/The-kids-are-alright-Changes-in-GP-consultations-w.aspx | full text | Cross-check: 3.63 in 2025 agrees | High |
| Share of all GP encounters, female and male: under 1, 0.8% and 0.9%; 1-4, 2.1% and 2.2%; 5-14, 2.6% and 2.8%; 15-24, 4.9% and 3.0% | AU, BEACH 2015-16 | Britt H, Miller GC, Henderson J, et al. "General practice activity in Australia 2015-16". General practice series no. 40. Sydney University Press, 2016. Figure 6.1. https://ses.library.usyd.edu.au/handle/2123/15514 | full text | Boys' share of visits: 0.51 to 0.52 under 15, which is their share of the population, so the same rate for both sexes. At 15-24, girls make 62% of visits | Medium |
| Girls 15-17 per head versus boys | - | **Not found** for 15-17 itself. At 15-24, 4.9/3.0 visits share against a female/male population ratio of about 0.94 gives girls about 1.7 times the boys' rate (derived). Booth et al. (row below) report a much higher rate for girls than boys aged 15-19 | - | **Suggested, judgement:** girls 15-17 have 1.3 times the boys' visit rate, below the 15-24 figure because contraception and pregnancy care rise after 17 | Low |
| Females 7.1 and males 5.2 Medicare GP attendances per person (all ages) | AU, 2024-25 | AIHW, "General practice, allied health and other primary care services", updated 26 March 2026, https://www.aihw.gov.au/reports/primary-health-care/general-practice-allied-health-primary-care | full text | Adults only; not used for children | High |
| Adolescents have the lowest encounter rate of any age group; respiratory, skin, musculoskeletal and unspecified problems (fever, injury) make up most of their visits | AU, BEACH 1998-2004 | Booth ML, Knox S, Kang M. "Encounters between adolescents and general practice in Australia". J Paediatr Child Health 2008;44(12):699-705. doi:10.1111/j.1440-1754.2008.01409.x | abstract | Teenagers' visits are mostly acute physical problems | Medium |
| Encounters with patients under 18: 65,279, of which 0-4 30,131; 5-9 13,383; 10-14 11,598; 15-17 9,638. 77,830 problems were managed, or 1.19 per encounter | AU, BEACH 2006-11 | Henschke N, Harrison C, McKay D, et al. "Musculoskeletal conditions in children and adolescents managed in Australian primary care". BMC Musculoskelet Disord 2014;15:164. doi:10.1186/1471-2474-15-164 | full text | Share of children's visits by age band: 0-4 0.46; 5-9 0.21; 10-14 0.18; 15-17 0.15 (derived). The 2025 MBS split is 0.38; 0.22; 0.22; 0.17, which is the one to use | High |
| Problems managed per 100 encounters, male and female: 1-4, 115.5 and 116.3; 5-14, 118.9 and 117.8; 15-24, 126.3 and 138.3 | AU, BEACH 2015-16 | Britt et al. 2016, Figure 7.1 | full text | About 1 in 6 child visits also manages a second problem | High |

### Acute share of a child's visits

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| Per 100 encounters with children under 15: immunisation 11.0; general check-up 4.7; asthma 4.5; psychological problems 5.0; infections 52.1; the "general and unspecified" chapter (includes check-ups and immunisation) 25.6. Respiratory problems are one third of all problems managed | AU, BEACH 2012-15 (33,111 encounters) | Bayram et al. 2015 | full text | - | High |
| Problems managed by ICPC-2 chapter, under 18: respiratory 30.4%; general and unspecified 19.2%; skin 15.3%; ear 7.6%; digestive 7.1%; musculoskeletal 4.9%; psychological 3.2%; eye 2.8%; endocrine 1.7%; neurological 1.5%; other 6.2% | AU, BEACH 2006-11 | Henschke et al. 2014, Table 1 | full text | Mix check | High |
| Share of child visits that are for an acute problem, as opposed to immunisation, check-up, chronic or administrative visits | - | **Not found** as a direct BEACH figure | - | **Suggested, judgement:** 0.60 of a child's visits are acute episode visits (first visit or review). Infections alone are 52 per 100 encounters, and injuries, rashes and acute asthma add to that. Immunisation and check-ups (about 16 per 100) and chronic or mental health care take the rest. If the generator already draws immunisation and nurse visits separately, the acute share of the **remaining** GP visits is about 0.70 | Medium |

## 2. Presentation mix

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| Per 100 encounters with children under 15: upper respiratory tract infection (URTI) 16.2; acute otitis media/myringitis 6.1; viral disease, other/NOS 3.7; acute bronchitis/bronchiolitis 3.4; contact/allergic dermatitis 3.2; tonsillitis 3.0; gastroenteritis 2.5; conjunctivitis 1.6 (2000-03: AOM 7.4, tonsillitis 4.0, gastroenteritis 3.2, conjunctivitis 2.0) | AU, BEACH 2012-15 | Bayram et al. 2015, Table 1 | full text | Base rates for under-15s | High |
| Children under 5, per 100 encounters: URTI 18.6; acute bronchitis/bronchiolitis 4.2; acute tonsillitis 2.7; pneumonia 0.6 (winter 21.9, 5.3, 2.8, 0.9; summer 14.4, 2.5, 2.7, 0.4). Children under 1 made 25.2% of the RTI encounters and 31.1% of all under-5 encounters | AU, BEACH April 2007 to March 2012, 31,295 encounters | Biezen R, Pollack AJ, Harrison C, et al. "Respiratory tract infections among children younger than 5 years: current management in Australian general practice". Med J Aust 2015;202(5):262-6. doi:10.5694/mja14.00090 | full text | Under-5 rates, and a winter rise of about 1.5 times for respiratory illness | High |
| Share of problems managed in children: URTI 14.8%; AOM 6.6%; tonsillitis 3.7%; bronchitis/bronchiolitis 3.3%; gastroenteritis 1.4%; laceration 0.9%; otitis externa 1.1% | AU, BEACH 2000-01 | Charles J, Pan Y, Britt H. "Trends in childhood illness and treatment in Australian general practice, 1971-2001". Med J Aust 2004;180:216-9. doi:10.5694/j.1326-5377.2004.tb05888.x | full text | Laceration and otitis externa rates | Medium: old |
| AOM managed about 24.5 times per 100 children in the population per year (2011-15), at 6.4% of encounters with under-15s | AU, BEACH 2003-15 | Henderson J, Valenti L, Miller G (authors from a search summary). "General practice antibiotic prescribing for management of otitis media in children". Aust Fam Physician 2016;45(6):363-5. PMID 27622222. https://www.racgp.org.au/afp/2016/june/general-practice-antibiotic-prescribing-for-management-of-otitis-media-in-children/ | full text | About one AOM visit per four children per year | High |
| Musculoskeletal problems per 100 encounters, boys and girls: 0-4, 1.6 and 1.9; 5-9, 4.9 and 5.0; 10-14, 14.3 and 12.2; 15-17, 16.5 and 7.9. Upper plus lower limb alone: 10-14, 9.7 and 7.7; 15-17, 9.1 and 3.6 | AU, BEACH 2006-11 | Henschke et al. 2014, Table 2 | full text | Sprains and limb injuries rise steeply from age 10, more in boys | High |
| Girls 14-17: URTI 10.1 and contraception 8.8 per 100 encounters, the two most common problems | AU, BEACH 2006-10 | Harrison C, Charles J, Britt H. "Contraception". Aust Fam Physician 2011;40(3):93. PMID 21597506 | abstract | URTI is lower per visit in teenage girls because contraception visits dilute it (contraception is not an acute episode) | Medium |
| Croup, urinary tract infection, impetigo, viral exanthem/rash, sprain as separate rates in children | - | **Not found** (BEACH codes croup under laryngitis/tracheitis; no paediatric table found) | - | Judgement in the table below | - |

**Suggested, judgement:** presentation weights per 100 child encounters by age band. The bases are the rows
above; the numbers are not a source. Normalise within each band.

| Presentation | 0-4 | 5-9 | 10-14 | 15-17 | Basis |
|---|---|---|---|---|---|
| URTI (common cold, coryza, cough) | 18 | 16 | 14 | 11 | Bayram 16.2; Biezen 18.6 under 5; Harrison 10.1 for girls 14-17 |
| Acute otitis media | 9 | 6 | 3 | 1 | Bayram 6.1 under 15; mostly young children (judgement) |
| Viral illness / fever without a source | 5 | 3.5 | 2.5 | 2 | Bayram 3.7 |
| Bronchiolitis (under 2 only) or acute bronchitis | 4.5 | 2 | 1.5 | 1.5 | Biezen 4.2 under 5; Bayram 3.4 |
| Tonsillitis / pharyngitis | 2.7 | 4 | 3.5 | 3 | Biezen 2.7 under 5; Bayram 3.0 |
| Gastroenteritis | 3.5 | 2.5 | 1.5 | 1.5 | Bayram 2.5 |
| Conjunctivitis | 2.5 | 1.5 | 1 | 0.8 | Bayram 1.6 |
| Croup (6 months to 6 years) | 1.5 | 0.5 | 0 | 0 | RCH age range; rate is judgement |
| Viral exanthem / non-specific rash | 2 | 1 | 0.7 | 0.5 | Judgement (dermatitis 3.2 includes eczema, so is not used) |
| Impetigo | 1 | 1 | 0.5 | 0.3 | Judgement |
| Asthma or preschool wheeze flare | 1 | 2.5 | 2 | 1.5 | Bayram asthma 4.5 counts chronic reviews too; about half taken as flares |
| Urinary tract infection | 0.8 | 0.8 | 0.6 | 1.0 (mostly girls) | Judgement |
| Laceration / minor injury | 0.8 | 1.2 | 1.5 | 1.5 | Charles 2004: lacerations 0.9% of problems |
| Sprain / strain | 0.3 | 1 | 3 | 3 (boys twice girls) | Henschke limb rates; about a third taken as acute sprains |
| Pneumonia | 0.6 | 0.4 | 0.3 | 0.3 | Biezen 0.6 under 5 |
| Otitis externa | 0.3 | 1 | 1.2 | 1 | Charles 2004: 1.1% of problems |

## 3. Management per presentation

### Antibiotics

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| AOM: antibiotic prescribed per 100 AOM problems, under 15: 83.7 (2003-07), 81.8 (2007-11), 79.7 (2011-15). In 2011-15 by age: under 1, 75.3; 1-4, 79.4; 5-14, 81.9. Antibiotic types not reported, and delayed scripts could not be identified | AU, BEACH 2003-15 | Henderson et al. 2016 | full text | `aom.antibiotic` = 0.75 for 2025 (judgement: the 2011-15 rate, lowered for the 2022 RACGP watchful waiting advice), with a share given as a delayed script (section 5) | Medium |
| Under 5, per 100 problems. Antibiotic: URTI 20.2; bronchitis/bronchiolitis 55.2; tonsillitis 88.6; pneumonia 65.6. Over-the-counter medicine advised: URTI 29.5; bronchitis/bronchiolitis 9.2; tonsillitis 13.0; pneumonia 5.2. Counselling or advice: URTI 35.6; bronchitis/bronchiolitis 24.1; tonsillitis 13.7; pneumonia 21.4. Non-antibiotic prescription highest for bronchitis/bronchiolitis (21.6). Referral (14.1) and pathology (9.9) highest for pneumonia; the other cells are in an image I could not read | AU, BEACH 2007-12 | Biezen et al. 2015, Box 3 | full text | URTI 0.20; tonsillitis 0.85; pneumonia 0.70 (judgement: guidelines say all pneumonia gets an antibiotic). Bronchiolitis 0.10 and acute bronchitis 0.50 (judgement: the 55.2 combines the two; RCH says no antibiotics for bronchiolitis) | Medium |
| All ages, % of new cases given an antibiotic (guideline-recommended rate in brackets): AOM 89% (20-31%); acute bronchitis/bronchiolitis 85% (0%); sore throat/tonsillitis/pharyngitis 94% (19-40%); sinusitis 41% (0.5-8%); influenza 11% (0%); pneumonia 72% (100%); all acute respiratory infections 57% (6-13%) | AU, BEACH April 2010 to March 2015, all ages | McCullough AR, Pollack AJ, Plejdrup Hansen M, et al. "Antibiotics for acute respiratory infections in general practice: comparison of prescribing rates with guideline recommendations". Med J Aust 2017;207(2):65-9. doi:10.5694/mja16.01042 | full text | Adolescent upper bound; the child-specific rows above are preferred | Medium |
| Antibiotics per 100 encounters with children: 25.2, of which amoxycillin 9.0; cefaclor 4.5; erythromycin 2.2; roxithromycin 0.9; cotrimoxazole 0.7; flucloxacillin 0.5; systemic corticosteroids 1.2; salbutamol 4.0 | AU, BEACH 2000-01 | Charles et al. 2004, Table 3 | full text | Historical mix only; cefaclor and macrolides have since fallen out of favour (judgement) | Low: old |
| Prescriptions per 100 problems managed, male and female: under 1, 25.9 and 26.2; 1-4, 45.9 and 41.0; 5-14, 45.5 and 43.3; 15-24, 44.3 and 45.3 | AU, BEACH 2015-16 | Britt et al. 2016, Figure 9.3 | full text | About 0.44 prescriptions per acute problem from age 1, 0.26 under 1 | High |
| AOM in children under 12: 151 of 156 antibiotic scripts were amoxicillin and 5 were cefuroxime. 38% of amoxicillin doses were at least 25% below the Therapeutic Guidelines dose for the child's recorded weight; 57% were within 25% | AU, 11 Victorian practices, EMR data to 30 June 2018 | Monaghan T, Biezen R, Buising K, Hallinan C, Cheah R, Manski-Nankervis J-A. "Clinical insights into appropriate choice of antimicrobials for acute respiratory tract infections". AJGP 2022;51(1-2):33-7. PMID 35098270. https://www1.racgp.org.au/ajgp/2022/january-february/antimicrobials-for-respiratory-infections-1 | full text | AOM: amoxicillin 0.97, cefuroxime 0.03 | Medium: one region |
| Adult tonsillitis/pharyngitis scripts (795): phenoxymethylpenicillin 50.2%; amoxicillin 22.9%; amoxicillin/clavulanate 6.2%; cefalexin 4.8%; clarithromycin 3.6%; benzathine penicillin under 1%; other 12.3% | AU, the same practices, adults | Monaghan et al. 2022, Table 3 | full text | Children's tonsillitis, **Suggested, judgement:** phenoxymethylpenicillin 0.60; amoxicillin 0.30; cefalexin 0.05; other 0.05 | Low: adults |
| Choice of antibiotic for a child's UTI, impetigo or conjunctivitis in general practice | - | **Not found** | - | **Suggested, judgement:** UTI cefalexin 0.65, trimethoprim 0.15, trimethoprim + sulfamethoxazole 0.10, amoxicillin/clavulanate 0.10, all for every UTI (RCH lists no "no antibiotic" option). Impetigo: topical mupirocin 0.6, oral cefalexin 0.3, none 0.1. Conjunctivitis: chloramphenicol drops 0.6, none 0.4 | Low |

### Tests and referrals

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| Musculoskeletal problems under 18, per 100 problems: imaging 57 (upper limb), 40 (lower limb), 25 (spine/trunk). Referral to the emergency department 1.7, 0.5, 0.4; to a specialist 6 to 10; to allied health 4 to 12; to hospital 0.5 to 1.4 | AU, BEACH 2006-11 | Henschke et al. 2014, Tables 3 and 4 | full text | Sprain or limb injury: X-ray 0.45; ED referral 0.01; physiotherapy referral 0.08 | High |
| All ages: at least one referral for 10.3% of problems; to the ED 0.2% of problems; imaging 7.1 per 100 problems (chest X-ray 0.9 per 100 encounters) | AU, BEACH 2015-16 | Britt et al. 2016, referral and imaging chapters | full text | Upper bounds for children | High |
| Chest X-rays are ordered most often for acute bronchitis/bronchiolitis, cough and pneumonia | AU, BEACH 2012-14 | Gordon J, Miller G, Pan Y. "Ordering chest X-rays in Australian general practice". Aust Fam Physician 2015;44(8):537-9. PMID 26510138 | abstract | Chest X-ray only for suspected pneumonia | Medium |
| Urine: collect before antibiotics; dipstick (leucocytes, nitrites); check culture (MC&S) at 24-48 hours; bag urine not recommended for culture; most first UTIs need no ultrasound | Royal Children's Hospital Melbourne guideline, updated October 2025 | RCH Clinical Practice Guidelines, "Urinary tract infection", https://www.rch.org.au/clinicalguide/guideline_index/Urinary_Tract_Infection_Guideline/ | full text | UTI: urine dipstick 1.0 and urine MC&S 0.95 | High for practice; rate is judgement |
| Share of children with tonsillitis given a throat swab, or with fever given FBC/CRP, in Australian general practice | - | **Not found** | - | **Suggested, judgement:** throat swab 0.15 of tonsillitis; FBC/CRP 0.03 of viral illness and 0.3 of pneumonia; stool MC&S 0.05 of gastroenteritis (only if bloody or prolonged); no tests for URTI, AOM, croup or bronchiolitis | Low |
| Share sent to the emergency department from a GP visit for an acute problem | - | **Not found** for children beyond the musculoskeletal rows | - | **Suggested, judgement:** 0.01 overall; bronchiolitis 0.05; croup 0.03; gastroenteritis 0.02; pneumonia 0.05 (Biezen: 14.1 referrals of any kind per 100 pneumonia problems) | Low |

## 4. Short-course doses and PBS liquids

The current Therapeutic Guidelines text is behind a paywall and was not opened; it is quoted only where a
cited article quotes it. The Royal Children's Hospital Melbourne (RCH) Clinical Practice Guidelines are open
and give the same doses for the common cases. PBS pages show item code, pack, maximum quantity and repeats;
they do not show prescriber types in the text the fetch returned.

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| AOM: amoxicillin 30 mg/kg (max 1 g) orally twice daily for 5 days; consider no antibiotics for 48 hours if over 6 months. Tonsillitis: phenoxymethylpenicillin 15 mg/kg (max 500 mg) twice daily for 10 days, or benzathine benzylpenicillin IM once. UTI over 3 months, not unwell: cefalexin 20 mg/kg (max 750 mg) three times daily for 5 days, or trimethoprim 4 mg/kg (max 150 mg) twice daily, or trimethoprim + sulfamethoxazole 0.5 mL/kg of the 8 + 40 mg/mL liquid (max 20 mL) twice daily. Impetigo, localised: mupirocin 2% ointment three times daily for 5 days; otherwise cefalexin 20 mg/kg (max 750 mg) three times daily for 5 days. Mild pneumonia: amoxicillin 30 mg/kg (max 1 g) three times daily for 3-5 days | RCH, updated October 2026 | RCH, "Antimicrobial guidelines", https://www.rch.org.au/clinicalguide/guideline_index/Antibiotics/ | full text | Dose rows of the medicine table | High |
| Therapeutic Guidelines (as quoted in 2022): AOM amoxicillin 15 mg/kg up to 500 mg 8-hourly for 5 days, or 30 mg/kg up to 1000 mg 12-hourly for 5 days; delayed non-severe penicillin allergy: cefuroxime 15 mg/kg up to 500 mg 12-hourly for 5 days (3 months and over) | AU, TG Antibiotic as cited | Monaghan et al. 2022, Table 1 | full text | Either regimen; draw 12-hourly 0.6, 8-hourly 0.4 (judgement) | Medium |
| TG: phenoxymethylpenicillin 15 mg/kg (max 500 mg) 12-hourly for tonsillitis. Amoxicillin licensed for AOM at 30 mg/kg/dose twice daily (max 1 g). TG amoxicillin/clavulanate (7:1) 22.5 mg/kg amoxicillin 12-hourly. Liquids: amoxicillin 125 mg/5 mL and 250 mg/5 mL; amoxicillin/clavulanate 400/57 mg per 5 mL and 125/31.25 mg per 5 mL. A young child may need more liquid than one standard pack holds | AU, 2020 | Mostaghim M, McMullan BJ, Rowles G. "Penicillin - getting prescribing right for children". Aust Prescr 2020;43:81-4. doi:10.18773/austprescr.2020.023 | full text | Confirms the dose rows | High |
| UTI: cefalexin 20 mg/kg (max 750 mg) three times daily for cystitis, 3-5 days. Pyelonephritis: under 12 months 25 mg/kg (max 1 g) four times daily; 12 months and over 45 mg/kg (max 1.5 g) three times daily; 7-10 days | RCH, updated October 2025 | RCH "Urinary tract infection" (section 3) | full text | Cystitis 5 days | High |
| Croup: no steroid for barking cough without stridor; mild with stridor or moderate: dexamethasone 0.15 mg/kg orally or prednisolone 1 mg/kg orally; severe: dexamethasone 0.6 mg/kg (max 12 mg). Under 6 months: consult the paediatric team | RCH, updated September 2024 | RCH, "Croup (laryngotracheobronchitis)", https://www.rch.org.au/clinicalguide/guideline_index/croup_laryngotracheobronchitis/ | full text | Steroid for 0.8 of croup; prednisolone liquid 1 mg/kg once, repeated the next evening for 0.5 of them (judgement: the second dose is from an older RCH version seen only in a search summary) | Medium |
| Asthma flare: prednisolone 1 mg/kg (max 50 mg) each morning for 3 days, or dexamethasone 0.6 mg/kg once. The older edition gave 2 mg/kg on day 1 then 1 mg/kg on days 2 and 3 (max 50 mg); Queensland still does | AU, Australian Asthma Handbook (current, children 6-11) | National Asthma Council, https://www.asthmahandbook.org.au/acute-asthma/children-6-11-years/managing-acute-asthma-in-children-6-11-years-in-ed | read as a search summary | Prednisolone 1 mg/kg (max 50 mg) daily for 3 days, for 0.5 of flares (judgement) | Medium |
| Gastroenteritis, over 6 months with persistent vomiting: ondansetron orally, 8-15 kg 2 mg, 15-30 kg 4 mg, over 30 kg 8 mg; ongoing 0.15 mg/kg (max 8 mg) 8-hourly. Oral rehydration solution 10 mL/kg/hour | RCH, updated August 2025 | RCH, "Gastroenteritis", https://www.rch.org.au/clinicalguide/guideline_index/Gastroenteritis/ | full text | Ondansetron for 0.3 of gastroenteritis visits over 6 months (judgement), one dose in the rooms or a 4-wafer script | High for dose; rate is judgement |
| Bronchiolitis: supportive care; no salbutamol, steroids, antibiotics or hypertonic saline | RCH, updated November 2023 | RCH, "Bronchiolitis", https://www.rch.org.au/clinicalguide/guideline_index/Bronchiolitis/ | full text | No medicine for bronchiolitis | High |
| Chloramphenicol 0.5% eye drops: 1 drop every 2 hours on the first day, then down to 6-hourly for 5-7 days (Optometry Australia, 2022); pharmacist guide: 1-2 drops 2-hourly, then 6-hourly for up to 5 days, see a GP if not better in 48 hours; Chlorsig product information: 2 years and over, 1-2 drops every 2-6 hours, continue 48 hours after the eye looks normal | AU | Optometry Australia paediatric prescribing webinar 2022; Pharmaceutical Society of Australia; Chlorsig PI (URLs in the search summary) | read as a search summary | 1 drop 2-hourly for 2 days, then 6-hourly to 5 days | Medium |
| AOM in Aboriginal and Torres Strait Islander children (where an antibiotic is indicated): amoxicillin 50 mg/kg/day for 7 days; paracetamol 15 mg/kg every 4-6 hours for pain | AU, 2020 guideline | Leach AJ, et al. "Otitis media guidelines for Australian Aboriginal and Torres Strait Islander children: summary of recommendations". Med J Aust 2021;214(5):228-33. https://pmc.ncbi.nlm.nih.gov/articles/PMC7985866/ | read as a search summary | Use for Aboriginal and Torres Strait Islander children if the cohort draws Indigenous status | Medium |

PBS items for the common paediatric liquids (General Schedule unless stated):

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| Amoxicillin powder for oral liquid, 100 mL: 125 mg/5 mL **1886G**, 250 mg/5 mL **1887H**, 500 mg/5 mL **8705E**; each 1 pack, 1 repeat, unrestricted | PBS, read 2026-12-03 | https://www.pbs.gov.au/medicine/item/1886G, /1887H, /8705E | full text | Item codes | High |
| Phenoxymethylpenicillin 250 mg/5 mL powder for oral liquid, 100 mL: **8977L**, 2 packs, 1 repeat, unrestricted | PBS | https://www.pbs.gov.au/medicine/item/8977L | full text | Item code | High |
| Cefalexin 250 mg/5 mL powder for oral liquid, 100 mL: **3095X**, 1 pack, 1 repeat, unrestricted. A 125 mg/5 mL item was found only as a dental item (3319Q) | PBS | https://www.pbs.gov.au/medicine/item/3095X | full text (3319Q read as a search summary) | Item code | High |
| Trimethoprim 40 mg + sulfamethoxazole 200 mg per 5 mL oral liquid, 100 mL: **3103H**, 1 pack, 1 repeat, unrestricted. A trimethoprim-only oral liquid on the PBS: **Not found** | PBS | https://www.pbs.gov.au/medicine/item/3103H | full text | Item code; trimethoprim alone is drawn as a tablet (judgement: older children) | High |
| Trimethoprim 160 mg + sulfamethoxazole 800 mg tablet, 10: **2951H**, 1 pack, 1 repeat, General Schedule, no restrictions (read 2026-12-06) | PBS | https://www.pbs.gov.au/medicine/item/2951H | full text | Item code of the tablet, written where the dose is a whole tablet (from 40 kg) for a child given tablets | High |
| Prednisolone (as sodium phosphate) 5 mg/mL oral liquid, 30 mL: **8285C**, 1 pack, 5 repeats, unrestricted (brands PredMix, Redipred) | PBS | https://www.pbs.gov.au/medicine/item/8285C | full text | Item code for croup and asthma | High |
| Chloramphenicol 0.5% eye drops, 10 mL: **11112W**, restricted benefit "For treatment of a patient identifying as Aboriginal or Torres Strait Islander", 1 pack, 2 repeats | PBS | https://www.pbs.gov.au/medicine/item/11112W | full text | Other children: a private script, or bought from a pharmacist (judgement; not checked against the poisons schedule) | High for the PBS listing |
| Ondansetron 4 mg orally disintegrating tablet: **5470X**, restricted benefit "Nausea and vomiting", 4 tablets, 0 repeats | PBS | https://www.pbs.gov.au/medicine/item/5470X | full text | Item code | High |
| Mupirocin 2% ointment: 15 g **4350Y** is a Repatriation (RPBS) item; 3 g **9440W** is nasal, authority required (streamlined 6647) for Staphylococcus aureus infection | PBS | https://www.pbs.gov.au/medicine/item/9440W (full text); 4350Y read as a search summary | full text / read as a search summary | Impetigo mupirocin is a private script (judgement) | Medium |
| Dexamethasone oral liquid on the PBS | - | **Not found** | - | Draw prednisolone liquid for GP croup treatment | Low |

## 5. Follow-up conventions

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| AOM: no routine antibiotics from 6 months without high-risk features. Antibiotics for the systemically unwell, under 6 months, under 2 with bilateral AOM, and high-risk Aboriginal and Torres Strait Islander children. Otherwise "watchful waiting (or delayed prescribing) approach, with follow-up within 48-72 hours"; a delayed script is filled only if not better or worse after 3 days. Review persistent effusion after 2-3 months | AU, RACGP, revised 1 November 2022, published March 2025 | RACGP "First do no harm", "Antibiotic use for acute otitis media in children", https://www.racgp.org.au/clinical-resources/clinical-guidelines/key-racgp-guidelines/view-all-racgp-guidelines/first-do-no-harm/gp-resources/antibiotic-use-for-acute-otitis-media-in-children | full text | AOM without antibiotic: review in 2-3 days. Delayed script 0.15 of AOM (judgement). Open item: "ear check in 6-8 weeks if hearing concerns" for 0.1 (judgement) | High for convention |
| AOM: effusion may persist up to 12 weeks; persistent effusion over 3 months triggers hearing assessment and ENT referral | RCH, updated June 2021 | RCH, "Acute otitis media", https://www.rch.org.au/clinicalguide/guideline_index/Acute_otitis_media/ | full text | As above | High |
| UTI: check the culture result at 24-48 hours; specialist follow-up only for recurrence or known renal anomaly | RCH, October 2025 | RCH "Urinary tract infection" | full text | Every UTI leaves an open item "MC&S result" closed 2-3 days later; antibiotic changed if resistant in about 0.1 (judgement) | High for convention |
| Bronchiolitis: worst around day 2-3 of laboured breathing, resolves over 7-10 days, cough may last weeks; parents should be told the expected course and when and where to seek help. Infants under 8 weeks are at higher readmission risk | RCH, November 2023 | RCH "Bronchiolitis" | full text | Safety-net advice in every bronchiolitis note; review next day for 0.3 (judgement), more under 3 months | High for convention |
| Croup: return if stridor at rest recurs, even after steroids | RCH, September 2024 | RCH "Croup" | full text | Safety-net advice in every croup note | High |
| Acute asthma: give an updated asthma action plan and document it; follow up with the regular GP | RCH, July 2023 | RCH, "Asthma acute", https://www.rch.org.au/clinicalguide/guideline_index/Asthma_acute/ | full text | Review in 1 week for 0.5 of flares (judgement) | Medium |
| Children 3 months to under 16 with acute cough and RTI: immediate antibiotic 28%, delayed 9%; within 30 days 0.8% admitted to hospital and 4% reconsulted for deterioration; delayed scripts reduced reconsultation for deterioration (RR 0.55) | England, TARGET cohort, 8,320 children | Redmond NM, Turnbull S, Stuart B, et al. "Impact of antibiotics for children presenting to general practice with cough on adverse outcomes". Br J Gen Pract 2018;68(675):e682-93. doi:10.3399/bjgp18X698873 | abstract | Reconsult for **worsening** within 30 days: 0.04 | Medium: overseas |
| Re-consultation for any reason in 48% of children with RTI in primary care | Netherlands, diary data from two trials, 149 children | Schot MJC, Dekker ARJ, van Werkhoven CH, et al. "Burden of disease in children with respiratory tract infections in primary care: diary-based cohort study". Fam Pract 2019;36(6):723-9. doi:10.1093/fampra/cmz024 | abstract | Upper bound for any second visit | Low: small, trial setting |
| Delayed versus no antibiotics: reconsultation odds ratio 0.72 | International IPD meta-analysis, 55,682 patients | Stuart B, et al. "Delayed antibiotic prescribing for respiratory tract infections: individual patient data meta-analysis". BMJ 2021;373:n808. doi:10.1136/bmj.n808 | abstract | Delayed script lowers the chance of a second visit | Medium |
| Pre-school cough: 50% recovered by 10 days and 90% by 25 days; clinicians overestimate recovery speed | England, children 0-4 | Hay AD, et al. Fam Pract 2003;20(6):696-705 | read as a search summary | URTI note: "cough may last 2-3 weeks" | Medium |
| Safety-netting advice in 64.5% of consultations and for 46.3% of problems; more likely for acute problems (OR 2.18); **documented** for only 45.0% of problems where given | UK, 318 recorded GP consultations with adults | Edwards PJ, Ridd MJ, Sanderson E, Barnes RK. "Safety netting in routine primary care consultations: an observational study using video-recorded UK consultations". Br J Gen Pract 2019;69(689):e878-86. doi:10.3399/bjgp19X706601 | abstract | - | Medium: adults, UK |
| Share of Australian child acute visits whose note records a safety-net plan, or that lead to a second GP visit within a few weeks | - | **Not found** | - | **Suggested, judgement:** safety-net text in 0.75 of acute child notes (Edwards: given for acute problems more often than 46%, children's carers are usually told what to watch for, but notes record less than is said). Second GP visit for the same episode within 3 weeks: 0.15 overall (TARGET's 4% counts only worsening; the Dutch 48% is any contact in a trial). By presentation: AOM 0.25 (planned 2-3 day review in watchful waiting); UTI 0.3 (result review); bronchiolitis 0.3; asthma flare 0.4; croup 0.1; URTI 0.1; gastroenteritis 0.1; laceration 0.5 (wound check or suture removal at 5-10 days, judgement); sprain 0.2 | Low |

## 6. Not found, in one place

- Visit rates by age **and** sex in 2025: the workbook splits by age only. BEACH 2015-16 encounter shares
  (section 1) were used instead.
- A BEACH table of problems managed by the four age bands 0-4, 5-9, 10-14, 15-17. Only under 5 (Biezen),
  under 15 (Bayram), musculoskeletal by band (Henschke) and girls 14-17 (Harrison) were found.
- Rates for croup, UTI, impetigo, viral exanthem and sprain in children at GP encounters.
- Antibiotic choice for children's tonsillitis, UTI and impetigo in Australian general practice.
- Rates of throat swabs, urine cultures, blood tests and ED referral for acute problems in children.
- Australian rates of a second visit per episode, of planned review, and of documented safety-netting.
- The current Therapeutic Guidelines text itself (paywalled); RCH guidelines and articles that quote TG were used.
- A trimethoprim-only oral liquid and a dexamethasone oral liquid on the PBS.

## 7. Capsules for adolescents, and the substances' UNIIs (added while building, 2026-12-03)

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| Amoxicillin 500 mg capsule, 20: **1889K**, 1 pack, 0 repeats, unrestricted (MP, MW, NP) | PBS, 2026-12-03 | https://www.pbs.gov.au/medicine/item/1889K | read as a search summary | Item code from `capsules_from_years` | High |
| Cefalexin 500 mg capsule, 20: **3119E**, 1 pack, 0 repeats, unrestricted | PBS, 2026-12-03 | https://www.pbs.gov.au/medicine/item/3119E | read as a search summary | Item code | High |
| Phenoxymethylpenicillin 500 mg capsule, 50: **2965C**, 1 pack, 0 repeats, unrestricted | PBS, 2026-12-03 | https://www.pbs.gov.au/medicine/item/2965C | read as a search summary | Item code | High |
| UNIIs: prednisolone 9PHQ9Y1OLM; penicillin V (phenoxymethylpenicillin) Z61I075U2W; ondansetron 4AF302ESOS; chloramphenicol 66974FR9Q1; mupirocin D0GX863OA5 | GSRS, 2026-12-03 | GSRS API, exact root name search, https://gsrs.ncats.nih.gov/ginas/app/api/v1/substances/search | data file | `[unii]` in cohort.toml | High |
