# Evidence for children's emergency department visits: rates, outcomes, diagnoses, timing, referral, ED care and the discharge letter

Research date: 2026-12-08. Cohort year represented: 2025. Children aged 0 to 17 who go to a public hospital emergency
department (ED) and are sent home, and the letter the ED sends their GP.

## How to read this file

- **How read** column: `data file` = I downloaded the workbook and read the cells; `dashboard` = I opened the AIHW
  Tableau dashboard in a browser, set its filters and read the on-screen labels and hover tooltips (the dashboard
  has no download); `full text` = I read the article, PDF or web page itself (PDFs were downloaded and their text
  extracted; web pages were read through a fetch tool that returns the page text, and flowchart images were viewed
  directly); `abstract` = I read only the PubMed abstract; `read as a search summary` = I read a web search's
  summary of the page, not the page; `derived` = my arithmetic on figures read from the cited sources.
- **Not found** means no source could be reached. A value beside it is marked **Suggested, judgement:** and gives
  its reasoning.
- AIHW publishes children's ED figures only in the bands 0-4, 5-14 and 15-24. Finer bands (under 1, 1-4, 5-9,
  10-14, 15-17) come from PREDICT network studies of tertiary children's EDs, which see younger and sicker children
  than the mixed adult and children's EDs where about three quarters of children are seen (section 1).
- Population denominators are the ABS June 2025 figures already recorded in `acute_episodes.md` section 1 (ABS,
  "National, state and territory population, Jun 2025", data cube 31010do002_202506.xlsx, Table 8). I did not
  reopen the cube for this file.
- A list of everything **Not found** is at the end of the file.

## 1. ED presentations per child per year

Dashboard: AIHW, "Emergency department presentations", Hospitals topic page, chart "Presentations per 1,000
population by sex, 2024–25", https://www.aihw.gov.au/hospitals/topics/emergency-departments/presentations (Tableau
view https://viz.aihw.gov.au/t/Public/views/Hosp_4EDAccessBrickAHSDemographics_10122025/Sex), data source "AIHW
National Non-admitted Patient Emergency Department Care Database", read 2026-12-08. Public hospital EDs only.

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| Crude rate per 1,000 population, males and females: 0-4, "645.3" and "534.6"; 5-14, "276.6" and "236.8"; 15-24, "271.4" and "357.3". Tooltip wording: "For Males aged 5–14, there were 276.6 presentations per 1,000 population in Australia (crude rate)" | AU public EDs, 2024-25 | AIHW dashboard above | dashboard | ED presentations per child per year: boys 0-4 0.65, girls 0-4 0.53; boys 5-14 0.28, girls 5-14 0.24; 15-17 see below | High |
| Page text: "Nationally, the rate was 328 presentations per 1,000 population"; "males accounted for the majority of ED presentations among patients aged under 15 (56%)"; children aged 4 and under had "The second highest ED presentation rates for both males and females" | AU, 2024-25 | AIHW presentations page above | full text | Boys make 56% of under-15 presentations | High |
| Persons rate: 0-4, 0.514 x 645.3 + 0.486 x 534.6 = 591 per 1,000; 5-14, 0.514 x 276.6 + 0.486 x 236.8 = 257 per 1,000 (boys' population share 0.514, from the ABS cube as recorded in `acute_episodes.md`, which gives 51.3 to 51.5% in every band) | AU, 2024-25 | Derived from the two rows above | derived | 0-4 0.59; 5-14 0.26 per child per year | High |
| Cross-check from counts: injury presentations 0-4 171,733 are 21.1% of 0-4 presentations (section 3), so all 0-4 presentations about 171,733 / 0.211 = 813,900, or 813,900 / 1,517,435 = 0.54 per child; 5-14 317,906 / 0.392 = 811,000, or 811,000 / 3,286,345 = 0.25 per child | AU, 2024-25 | AIHW injury tables (section 3) and diagnosis dashboard (section 3) | derived | The 0-4 count-based figure is 9% below the AIHW rate; AIHW's own denominator (probably a 2024 population) and rounding of the 21.1% share may explain it. Use the AIHW rates | Medium |
| "Of the 1 695 854 paediatric ED presentations, 23.8% were seen in nine major metropolitan tertiary paediatric hospitals" (ages 0-14) | AU, 2017-18, national dataset | Lim JCJ, Borland ML, Middleton PM, et al. (ACEM EDEN and PREDICT). "Where are children seen in Australian emergency departments? Implications for research efforts". Emerg Med Australas 2021;33(4):631-9. doi:10.1111/1742-6723.13698. PMID 33393221 | abstract | About three quarters of children are seen in mixed EDs, not children's hospitals | High |
| "children ≤ 14 years of age comprised 19.5% of the 8.8 million presentations made to public hospital EDs in 2021–22"; child presentations rose "from 1.4 M in 2011–12 to 1.7 M in 2021–22" | AU, 2021-22 | Crilly J, Sweeny A, Muntlin Å, et al. "Factors predictive of hospital admission for children via emergency departments in Australia and Sweden: an observational cross-sectional study". BMC Health Serv Res 2024. doi:10.1186/s12913-023-09403-w. PMC10885502 | full text (Europe PMC XML) | Cross-check: 1.7 M a year for under-15s | High |
| Age shares of presentations to 11 PREDICT children's EDs: under 1, 65,112 (18.5%); 1-4, 144,916 (41.2%); 5-9, 72,845 (20.7%); 10-14, 54,272 (15.4%); 15-18, 14,121 (4.0%); boys 55.1% | AU and NZ tertiary children's EDs, 2004, 351,440 presentations | Buntsma D, Lithgow A, O'Neill E, et al. "Patterns of paediatric emergency presentations to a tertiary referral centre in the Northern Territory". Emerg Med Australas 2017. doi:10.1111/1742-6723.12853, Table 1 (reprints the PREDICT 2004 data of Acworth J, Babl F, Borland M, et al. Emerg Med Australas 2009;21(1):59-66, doi:10.1111/j.1742-6723.2009.01154.x). PDF: https://www.predict.org.au/wp-content/uploads/2017/10/Buntsma-Babl-NT-EMJ-2017-emm_12853_Rev2_EV.pdf | full text | Splits within AIHW bands: under 1 is 0.31 of 0-4 presentations; 5-9 is 0.57 of 5-14 presentations (derived) | Medium: tertiary sites, 2004 |
| Rate under 1 and 1-4: with under 1 one fifth of the 0-4 population, under 1 = 591 x 0.31 / 0.20 = 916 per 1,000; 1-4 = 591 x 0.69 / 0.80 = 510 per 1,000. Rate 5-9 and 10-14: 5-9 = 257 x 0.573 / 0.488 = 302; 10-14 = 257 x 0.427 / 0.512 = 214 per 1,000 (population shares 1,603,779 and 1,682,566 of 3,286,345) | - | Derived from the PREDICT shares and AIHW rates | derived | Under 1 0.92; 1-4 0.51. For 5-9 and 10-14 see the judgement row: tertiary children's EDs under-sample older children | Medium for under 1 and 1-4; low for 5-9 and 10-14 |
| Rates for 15-17 itself, and for 5-9 and 10-14 from a national source | - | **Not found**. AIHW bands are 0-4, 5-14, 15-24 | - | **Suggested, judgement:** 5-9 0.28 and 10-14 0.24 per child per year (between the flat 5-14 rate and the PREDICT tilt, because older children go to mixed EDs more); 15-17 boys 0.27 and girls 0.36 (the AIHW 15-24 rates; girls' excess comes from the 18-24 years as well, so it may be smaller at 15-17) | Low |
| Infants: "For every ten infants, there are four emergency presentations for acute respiratory infection each year. A quarter of these infant presentations were for bronchiolitis" | NSW | Mirage News report of a NSW study, https://www.miragenews.com/respiratory-illness-sends-135000-nsw-kids-to-ed-1786558/ | read as a search summary | Cross-check: respiratory ED visits alone are 0.4 per infant per year | Low: press report |

## 2. How the visit ends: home, admitted, transferred, left

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| Departure status, children under 18, four Australian EDs: home 98,066 of 135,541 (72.4%); admitted 29,914 (22.1%); did not wait 6,270 (4.6%; the paper: "6,270 children (4.6%) did not wait to see a doctor"). Admission by site: "children's EDs in Australia had higher admission rates (South Australia: 26%, Queensland: 23%) than the mixed (adult and children's) EDs (South Australia: 13%, Queensland: 17%...)" | SA and QLD, two children's and two mixed EDs, July 2011 to October 2012 | Crilly et al. 2024, Table 2 | full text (shares derived from the table's counts, Swedish site removed) | Mixed EDs admit 13-17%, children's EDs 23-26% | High |
| Admitted by age, all five sites (did not wait excluded): under 12 months 25.2%; 1 year 20.6%; 2-5 19.9%; 6-11 19.4%; 12-17 23.0% | AU and Sweden, 2011-12 | Crilly et al. 2024, Table 3 | full text | Admission is highest in infants and adolescents | High |
| Disposition at PREDICT children's EDs: discharged 251,829 (71.7%); admitted/transferred 84,463 (24.0%); did not wait 10,129 (2.9%); left against medical advice 4,629 (1.3%); died 65 (0.02%) | AU and NZ, 2004 | Buntsma et al. 2017, Table 1 (PREDICT 2004) | full text | Children's-hospital upper bound | Medium |
| "patients were also less likely to leave without being seen (5.5% in tertiary paediatric EDs vs 6.9% in other EDs" | AU, 0-14, 2017-18 | Lim et al. 2021 | abstract | Left without being seen 0.06 | High |
| Injury presentations: "Seventeen percent of children who presented to ED were admitted to hospital with the leading type of hospitalised injury being fractures" | Six children's hospitals in four states, 0-14, 2011-17, 486,762 injury presentations | Möller H, Niven C, Catchpoole J, Ivers R, Harrison J, Vallmuur K. "Bandaids are not the fix: Examining the patterns of injury-related emergency department presentations in Australian children". Emerg Med Australas 2023;35(1):112-9. doi:10.1111/1742-6723.14087. PMID 36126966 | abstract | Injured child admitted 0.17 | High |
| Injury presentations, all ages: admitted 333,341 of 1,829,829 (18.2%); "Departed without being admitted or referred" 1,418,627 (77.5%); referred to another hospital 26,128 (1.4%); did not wait, left at own risk or left without being attended 51,466 (2.8%) | AU, all ages, 2024-25 | AIHW, "Injury in Australia 2024–25" supplementary data tables, Table E13, https://www.aihw.gov.au/getmedia/2d75b90a-71c3-42b9-bc0e-1168da90702f/aihw_injcat213_suppdatatablesnostate_1.xlsx | data file | Not by age | High |
| A national share of children sent home, by age, for 2024-25 | - | **Not found**. The AIHW dashboard has no end status by age; the ED data tables were not downloadable | - | **Suggested, judgement:** of all child ED presentations, home 0.75, admitted or transferred 0.19, left before or during care 0.06. Most children are seen in mixed EDs, which admit 13-17% (Crilly), and children's EDs 23-26% | Medium |

## 3. Diagnoses of children's ED presentations

### 3.1 Chapter shares, national (AIHW 2024-25)

Dashboard: AIHW, "Care provided in emergency departments", chart "Emergency department presentations by age group,
sex and principal diagnosis in ICD-10-AM chapters, 2024–25",
https://www.aihw.gov.au/hospitals/topics/emergency-departments/presentations-ee8c42a2d8474375cc9d3b7fda8e4635 (view
https://viz.aihw.gov.au/t/Public/views/Hosp_5EDActivityBrickAHSDiagnosis_10122025/Ageandsex), read 2026-12-08 with
the age filter set to each band, both sexes.

| Chapter | 0-4 | 5-14 | All ages |
|---|---|---|---|
| Symptoms, signs and abnormal findings | 23.9% | 20.5% | 27.1% |
| Injury and poisoning | 21.1% | 39.2% | 21.8% |
| Respiratory system | 19.6% | 9.1% | 7.2% |
| Certain infectious and parasitic diseases | 14.5% | 5.9% | 4.4% |
| Skin and subcutaneous tissue | 3.4% | 3.4% | 3.5% |
| Not reported | 3.3% | 2.9% | 3.7% |
| Digestive system | 2.8% | 3.2% | 5.4% |
| Ear and mastoid | 1.9% | 2.2% | 1.3% |
| Genitourinary | 1.8% | 2.2% | 4.2% |
| Other factors influencing health status | 1.7% | 1.8% | 2.3% |
| Perinatal conditions | 1.3% | 0.0% | 0.1% |
| Musculoskeletal | 1.2% | 4.5% | 5.3% |
| Endocrine, nutritional, metabolic | 1.0% | 0.6% | 1.1% |
| Eye and adnexa | 0.8% | 0.9% | 1.3% |
| COVID-19 emergency codes | 0.5% | 0.1% | 0.4% |
| Nervous system | 0.4% | 0.8% | 1.5% |
| Mental and behavioural | 0.1% | 1.3% | 3.5% |

How read: dashboard. Confidence: high. The dashboard gives chapters only, not single diagnoses, and no counts.

### 3.2 Single diagnoses by age band (PREDICT children's EDs, 2004)

Source: Buntsma et al. 2017, Tables 2 and 3 (PREDICT 2004 column), full text. Share of presentations in each band.

| Rank | Under 1 | 1-4 | 5-9 | 10-14 | 15-18 |
|---|---|---|---|---|---|
| 1 | Bronchiolitis 6,214 (12%) | Bronchiolitis 9,393 (7.9%) | Gastroenteritis 2,785 (4.7%) | Abdominal pain, non-specific 2,360 (5.5%) | Abdominal pain, non-specific 541 (5.1%) |
| 2 | Gastroenteritis "461" (8.9%) [count as printed; 8.9% of 65,112 would be about 5,800] | Viral illness 8,405 (7.0%) | Viral illness 2,580 (4.3%) | Fractured forearm 1,857 (4.4%) | Toxic effect of substance (including alcohol) 308 (2.9%) |
| 3 | URTI 4,484 (8.7%) | URTI 8,077 (6.8%) | Abdominal pain, non-specific 2,489 (4.2%) | Gastroenteritis 1,090 (2.6%) | Psychiatric or behavioural disturbance 233 (2.2%) |
| 4 | Viral illness 3,966 (7.7%) | Asthma 6,148 (5.1%) | Asthma 2,304 (3.9%) | Asthma 934 ("3.9%" as printed; 934 of 54,272 is 1.7%) | Gastroenteritis 216 (2.0%) |
| 5 | Fever without identifiable source 1,639 (3.2%) | Croup 5,524 (4.6%) | Fractured forearm 2,158 (3.6%) | Viral illness 832 (2.0%) | Asthma 212 (2.0%) |

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| Top 10, all ages 0-18: gastroenteritis 19,704 (6.3%); viral illness 15,947 (5.1%); URTI 13,956 (4.4%); asthma 11,043 (3.5%); croup 7,369 (2.3%); bronchiolitis 7,183 (2.3%); abdominal pain, non-specific 6,822 (2.2%); laceration, face or scalp 6,360 (2.0%); fractured forearm 5,186 (1.7%); otitis media 4,996 (1.6%) | PREDICT, 2004 | Buntsma et al. 2017, Table 2 | full text | Base weights for a mix | Medium: 2004, before rotavirus vaccine (2007) |
| Royal Darwin Hospital 2013, all ages 0-18: gastroenteritis 5.3%; viral illness 4.9%; abdominal pain 4.6%; laceration face or scalp 3.7%; head injury 3.2%; URTI 3.2%; fractured forearm 2.8%; cellulitis 2.3%; bronchiolitis 2.1%; fever without identifiable source 1.9%. Gastroenteritis fell "from 6.9% to 5.3%", "likely correlating with the introduction of the rotavirus vaccine in 2007" | NT mixed ED, 2013, 15,378 presentations | Buntsma et al. 2017, Table 2 and text | full text | A mixed ED mix; more injury and adolescent presentations | Medium: NT population differs |
| Major diagnostic category, five EDs: trauma 25.5%; infectious 13.8%; ear, nose, throat 8.7%; gastrointestinal 8.3%; respiratory 7.7%; miscellaneous 5.6%; symptoms 3.6%; dermatology 2.4%; neurological 2.3%; psychiatric 1.7%. Admitted: trauma 12.3%; infectious 15.6%; ENT 7.7%; gastrointestinal 27.0%; respiratory 47.2% | SA, QLD and Sweden, 2011-12 | Crilly et al. 2024, Tables 2 and 3 | full text | Admission share by category (only source found for admission by diagnosis) | Medium: categories are broad; includes the Swedish site |
| Respiratory ED presentations, NSW children: "non-specific acute respiratory infection (35%), asthma/wheeze (18%), croup (14%), bronchiolitis (11%) and pharyngitis/tonsillitis (10%)" | NSW | Mirage News report (section 1) | read as a search summary | Split of the respiratory chapter | Low |
| Admission share for single diagnoses (bronchiolitis, croup, asthma, gastroenteritis, fractures) among Australian children | - | **Not found** (Acworth 2009 full text not open access) | - | Use the Crilly category rates | - |

### 3.3 Injury types and body parts by age (AIHW 2024-25)

Workbook: AIHW, "Injury in Australia 2024–25" supplementary data tables, Tables E2 and E3 (persons, 2024-25),
https://www.aihw.gov.au/getmedia/2d75b90a-71c3-42b9-bc0e-1168da90702f/aihw_injcat213_suppdatatablesnostate_1.xlsx,
downloaded 2026-12-08. How read: data file; shares derived. Confidence: high.

| Type of injury | 0-4 (171,733) | 5-14 (317,906) |
|---|---|---|
| Other unspecified and not reported | 53,154 (31.0%) | 71,537 (22.5%) |
| Open wound | 35,701 (20.8%) | 44,123 (13.9%) |
| Superficial injury | 19,540 (11.4%) | 25,821 (8.1%) |
| Fracture | 17,943 (10.4%) | 95,088 (29.9%) |
| Foreign object (through orifice) | 13,574 (7.9%) | 9,842 (3.1%) |
| Dislocation | 6,810 (4.0%) | 3,488 (1.1%) |
| Burn | 5,821 (3.4%) | 3,640 (1.1%) |
| Soft-tissue injury (sprains) | 5,579 (3.2%) | 42,659 (13.4%) |
| Poisoning or toxic effect | 5,541 (3.2%) | 6,368 (2.0%) |
| Intracranial injury | 3,174 (1.8%) | 7,062 (2.2%) |

- Body part, 0-4: head and neck 53.0%; shoulder and upper limb 12.8%; wrist and hand 7.6%; ankle and foot 4.5%.
  5-14: head and neck 22.9%; wrist and hand 21.4%; shoulder and upper limb 20.6%; ankle and foot 12.8%; hip and
  lower limb 8.8%.
- Rate per 100,000, all injuries: 0-4 boys 12,561.2, girls 10,061.6; 5-14 boys 11,222.1, girls 8,036.5; 15-24 boys
  10,091.6, girls 6,518.8 (Table E3). Boys outnumber girls about 1.4 to 1 at 5-14.
- AIHW factsheet "Injuries in children and adolescents" (2024), 0-18, 2021-22: "boys made up around 3 in 5 injury
  ED presentations (353,000, 58%)"; "Fractures are the most common type of injury across ED presentations",
  https://www.aihw.gov.au/getmedia/1a6e3ddf-5f5f-4240-9a4b-bacbe5aaf01f/aihw-injcat-238-factsheet.pdf (full text).

**Suggested, judgement:** a presentation mix for children sent home, per 100 presentations in each band. Bases are
the rows above; numbers are not a source. Normalise within each band. Injuries total the AIHW chapter share; the
illness rows split the remaining chapters using the PREDICT ranks.

| Presentation | 0-4 | 5-9 | 10-14 | 15-17 | Basis |
|---|---|---|---|---|---|
| Head injury, minor (with or without scalp wound) | 7 | 5 | 4 | 4 | AIHW: head and neck 53% of 0-4 injuries, 23% at 5-14 |
| Laceration (face, scalp, hand) | 5 | 5 | 4 | 4 | Open wound 21% of 0-4, 14% of 5-14 injuries |
| Fracture (forearm, wrist, clavicle) | 2 | 9 | 10 | 8 | Fracture 10% of 0-4, 30% of 5-14 injuries; PREDICT forearm fracture rank 5 at 5-9, rank 2 at 10-14 |
| Sprain or soft-tissue injury | 0.5 | 4 | 7 | 7 | Soft tissue 3% of 0-4, 13% of 5-14 injuries |
| Pulled elbow, foreign body, minor burn | 4 | 2 | 1 | 1 | Dislocation 4%, foreign object 8%, burn 3% of 0-4 injuries |
| Gastroenteritis | 8 | 5 | 3 | 2 | PREDICT ranks; lower after rotavirus vaccine |
| Viral illness / fever without a source | 9 | 5 | 2.5 | 2 | PREDICT viral illness 7-8% under 5; fever without source 3% under 1 |
| URTI, pharyngitis, otitis media | 8 | 6 | 4 | 4 | PREDICT URTI 7-9% under 5 |
| Bronchiolitis (under 12 months only; to 2 years at most) | 9 (all in under 1 and the second year) | 0 | 0 | 0 | PREDICT 12% under 1, 7.9% at 1-4 |
| Croup (6 months to 6 years) | 4 | 1 | 0 | 0 | PREDICT 4.6% at 1-4 |
| Asthma or preschool wheeze | 4 | 4 | 2 | 2 | PREDICT 5.1% at 1-4, 3.9% at 5-9 |
| Pneumonia | 1.5 | 1 | 0.5 | 0.5 | Respiratory chapter remainder; judgement |
| Abdominal pain, non-specific (incl. constipation) | 1 | 4 | 6 | 6 | PREDICT rank 1 at 10-14 and 15-18 |
| Rash, cellulitis, skin infection | 3 | 3 | 3 | 3 | AIHW skin chapter 3.4% in both bands |
| UTI | 1.5 | 1 | 1 | 1.5 | AIHW genitourinary 1.8-2.2% |
| Febrile seizure (6 months to 5 years) | 1.5 | 0.3 | 0 | 0 | Judgement |

## 4. When children arrive

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| "The proportion of children presenting on the weekend (29.7%) or after-hours (43.8%) was relatively consistent across sites" (after hours defined as "18:00-05:59"). Australian sites: weekend 28.9 to 31.1%, after hours 39.5 to 47.8% | SA, QLD, Sweden, under 18, 2011-12 | Crilly et al. 2024, Table 2 | full text | Weekend share 0.30 (two days of seven would be 0.29, so weekends are not busier per day overall); arrivals 18:00-05:59 0.44 | High |
| Lower odds of admission at weekends (aOR 0.9) and after hours (aOR 0.8) | As above | Crilly et al. 2024, Table 3 | full text | Children seen after hours are slightly more often sent home | High |
| Injury: "1 in 3 ED presentations were on a weekend with Sunday being the busiest day (16%)"; "The busiest time for injury presentations to EDs was between 4:00pm – 5:59pm (17%)" | AU, 0-18, 2021-22 | AIHW factsheet "Injuries in children and adolescents" (section 3.3) | full text | Injury arrivals peak late afternoon and on Sundays | High |
| Injury presentations "were higher during weekends and daytime" | Six children's hospitals, 2011-17 | Möller et al. 2023 | abstract | As above | High |
| PREDICT and Darwin: "a large proportion of presentations occurred between midday and midnight"; PREDICT visits "peaked in late winter and early spring" | AU and NZ, 2004 | Buntsma et al. 2017 text; Acworth et al. 2009 abstract | full text; abstract | Illness arrivals spread from midday to midnight; winter-spring peak | Medium |
| Injury presentations at a Sydney level 1 children's trauma centre higher "at weekends, and during afternoon and evenings"; under 0.3 an hour from 01:00 to 06:59 | Sydney, 2010-19, 134,484 injury presentations | Lystad RP, Fyffe A, Orr R, Browne G. "Incidence, Trends, and Seasonality of Paediatric Injury-Related Emergency Department Presentations at a Large Level 1 Paediatric Trauma Centre in Australia" (2022) | read as a search summary | Night arrivals are rare | Low |
| An hour-by-hour arrival curve for all children's ED presentations | - | **Not found** | - | **Suggested, judgement:** arrivals by hour: 00-06 0.06; 06-09 0.06; 09-12 0.14; 12-15 0.16; 15-18 0.20; 18-21 0.22; 21-24 0.16. This gives 18:00-05:59 about 0.42 (Crilly 0.44) and a late-afternoon to evening peak (AIHW injury peak 16:00-17:59) | Low |

## 5. Referral by a GP, and GP contact before the ED

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| Referral source, Australian sites: self 83.7 to 88.0%; "Primary health" 9.4 to 9.7% at each site (all sites 9.5%); transfer-in 0.2 to 4.1% | SA and QLD, under 18, 2011-12 | Crilly et al. 2024, Table 2 | full text | Share of child ED visits that arrive with a GP referral: 0.10 | High |
| Referral from primary health raised admission: admitted 27.3% versus 20.7% for self-referred; "referral from primary health aOR:1.5 (95%CI: 1.4–1.6)" | As above | Crilly et al. 2024, abstract and Table 3 | full text | GP-referred children are admitted more often, so fewer of them are sent home (about 0.73 versus 0.79 among those who waited) | High |
| Lower urgency children (triage 4-5, 9 years and under): "Fewer than half of parents (43%) attempted to make an appointment with a general practitioner (GP) for their child prior to presenting to the ED. Two-thirds of those who did contact a GP were instructed by their GP to go to the ED" | Four Melbourne EDs, 1,150 parents, 2014 | Freed GL, Allen AR, Turbitt E, Nicolas C, Oakley E. "Parent perspectives and reasons for lower urgency paediatric presentations to emergency departments". Emerg Med Australas 2016;28(2):211-5. doi:10.1111/1742-6723.12544 | abstract | - | High |
| Same survey: "28% (320) visited their GP before attending ED. Of these 66% (212), were referred by their GP"; injured children who saw a GP first were referred more often than ill ones, "84% vs 59%"; "paediatric referrals from general practitioners (GPs) to the emergency department (ED) have increased by 60% in Australia" over a decade | As above | Turbitt E, Freed GL. "Paediatric emergency department referrals from primary care". Aust Health Rev 2016;40(6):691-5. doi:10.1071/AH15211 | abstract | Of lower urgency children: GP visit before the ED 0.28; of those, GP sent them 0.66 (injury 0.84, illness 0.59), so 0.18 arrive referred and 0.10 saw a GP and came anyway (for example on "go if worse" advice) | High |
| "Fewer parents of injured children, compared with illness, attempted to make a GP appointment prior to attending ED (35% vs 46%" | As above | Gafforini S, Turbitt E, Freed GL. "Lower urgency paediatric injuries: Parent preferences for emergency department or general practitioner care". Emerg Med Australas 2016;28(5):564-8. doi:10.1111/1742-6723.12651 | abstract | Injuries go straight to the ED more often | High |
| All children at two Victorian EDs: "65% (477/730) had received a total of 620 recommendations prior to ED attendance"; most common sources "general practice consultations (49%), friends/family (13.5%), and NURSE-ON-CALL (11%)"; "Fifty-four per cent (335/620) of the recommendations were to attend ED immediately and 12% (77/620) were to attend if their child was getting worse" | Monash Health, 1 week, June 2016, 730 responses | McNeil S, Goyal N, Parr M, Cheek J, Freed G, Meyer A. "Sources and content of advice sought by parents/guardians prior to emergency department attendance". Emerg Med Australas 2025;37(1):e14514. doi:10.1111/1742-6723.14514 | abstract | Advice from general practice before the ED: about 0.65 x 0.49 = 0.32 of children by people, but 0.49 is a share of sources, so 0.25 to 0.32 had a GP consultation first (derived range) | Medium |
| Same ED and week: "Being referred by a GP improved the ED clinicians' opinion of the appropriateness of the presentation (49.2 vs. 73.9%" | Monash, 1,069 presentations, 2016 | Cheek JA, Braitberg G, Craig S, West A. "Why do children present to emergency departments? Exploring motivators and measures of presentation appropriateness for children presenting to a paediatric emergency department". J Paediatr Child Health 2017;53(5):451-7. doi:10.1111/jpc.13482 | abstract | - | Medium |
| National share of children's ED visits preceded by a GP visit for the same illness, and the interval in days | - | **Not found** | - | **Suggested, judgement:** of children sent home from the ED: referred by their GP (letter) 0.12; saw a GP in the previous 3 days and came on "go if worse" advice 0.13; no GP visit 0.75. The GP-referred share is a little above Crilly's 0.10 of arrivals for illness, lower for injury; the "go if worse" share sits between Turbitt (0.10 of lower urgency children saw a GP but were not referred) and McNeil (12% of recommendations were "attend if getting worse") | Low |

## 6. What the ED does, and when it sends a child home (guidelines)

All RCH guidelines: The Royal Children's Hospital Melbourne, Clinical Practice Guidelines,
https://www.rch.org.au/clinicalguide/guideline_index/<name>/, read 2026-12-08 (full text through a fetch tool;
flowchart images viewed directly).

### 6.1 Fever in an infant under 3 months

| Finding | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|
| Parents are told to go straight to the ED: "If you have a baby under 3 months old with a fever above 38°C, take them to the nearest hospital emergency department immediately"; last reviewed "December 2024" | healthdirect, "Fever and high temperature in children", https://www.healthdirect.gov.au/fever-and-high-temperature-in-children | full text | A febrile infant under 3 months seen by a GP is always sent to the ED; many go straight there | High |
| RCH "Febrile child", last updated October 2026. 21 days and under: full septic work-up and IV antibiotics. 22-28 days: "Admit for observation+ FBE+ blood culture + CRP or PCT"; LP and antibiotics if "CRP >20 mmol/L" [unit as printed], "Neutrophils >5.2 x10⁹/L", "PCT >0.5mg/mL" or "Tem >38.5°C". Well and over 28 days: "Urine MCS + FBE CRP or PCT ± blood Mcs"; "Consider admission, further investigations and empiric antimicrobials". Flowchart footer: "When discharged, arrange for follow up within 24 hours" | RCH "Febrile child", flowchart 1 | full text | An infant 29-90 days old sent home has had urine, FBE, CRP or PCT, often a blood culture; follow-up within 24 hours | High |
| Text: consider discharge (29 days to 3 months) if well-appearing, investigations normal, senior review, and "follow-up has been arranged within 24-48 hours with local GP, paediatric acute review, or virtual care clinic"; infants 28 days and under: "All infants are admitted" | RCH "Febrile child" | full text | ED letter asks the GP to review in 24 to 48 hours; never sent home at 28 days or under | High |

### 6.2 Fever without a source in an older child (over 3 months)

| Finding | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|
| Well child, no focus: "If fever <24h, consider no investigations"; "If previous UTI or age <12 months and fever for >24h, consider urine MCS"; "If fever >48h, consider urine MCS in all ages"; then "Discharge with follow-up within 24h". High risk groups: unvaccinated, immunocompromised, central lines, "Aboriginal and Torres Strait Islander children" | RCH "Febrile child", flowchart 2 | full text | Urine test in about half of these children; review within 24 hours | High |
| "Always advise parents to return for review if the child is deteriorating or they are worried"; fever 4 days or more: consider Kawasaki disease | RCH "Febrile child" | full text | Safety-net text | High |

### 6.3 Bronchiolitis

| Finding | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|
| RCH "Bronchiolitis", last updated November 2023: "Infants can be discharged when SpO2 ≥90% and feeding is adequate"; "Peak severity is usually at around day 2-3"; resolution over 7-10 days; "A cough may persist for weeks". Do not give beta-2 agonists, corticosteroids or antibiotics; "Chest X-ray (CXR) is not indicated". Consider admission for risk factors including gestation under 37 weeks or age under 10 weeks | RCH "Bronchiolitis" | full text | ED treatment for a child sent home: observation and a feeding trial only | High |
| Australasian Bronchiolitis Guideline 2025, Figure 2 "Criteria for safe discharge ... from the emergency department and inpatient ward": if given oxygen or SpO2 94% or less, observe in air "for 3-4 hours, including a period of sleep", to SpO2 ≥90% (≥92% under 6 weeks or with an underlying condition); "maintaining adequate oral intake of fluids and feeds of ≥1/2 of usual volume with adequate output (>1/2 of usual wet nappies)"; parents "provided with written information on possible deterioration and when to return"; "Arrange local follow-up where appropriate" | PREDICT, "Australasian Bronchiolitis Guideline: 2025 Update. Bedside Guideline", https://www.predict.org.au/wp-content/uploads/2025/02/ABG2025-Bedside-Guideline-final.pdf | full text | Feeding over half usual; GP review if the ED is worried (judgement: 0.5 of letters ask for review in 24-48 hours) | High |
| Criteria for a GP to refer an infant with bronchiolitis to hospital | **Not found** as primary-care criteria. The guidelines' moderate severity (RR 50-69, SpO2 90-94% or less, feeding under half) is the nearest | - | **Suggested, judgement:** a GP refers when feeding is under half of usual, there is moderate work of breathing, the infant is under 10 weeks old, or there are risk factors | Medium |

### 6.4 Croup

| Finding | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|
| RCH "Croup (Laryngotracheobronchitis)", last updated September 2024: ages "6 months and 6 years". Mild and moderate: "Dexamethasone 0.15 mg/kg oral or prednisolone 1 mg/kg oral". Severe: "Dexamethasone 0.6 mg/kg (max 12 mg) PO/IM/IV" and nebulised adrenaline. "A period of observation of 3 hours is required after nebulised adrenaline". "Children can be discharged home once stridor free at rest". Advice: seek attention "if recurrence of stridor at rest despite having received oral steroids" | RCH "Croup" | full text | ED gives a single dose of oral dexamethasone 0.15 mg/kg; home when stridor-free at rest, or 3 hours after adrenaline | High |
| A second steroid dose the next day; GP follow-up interval | **Not found** on the RCH page | - | **Suggested, judgement:** no routine GP review; letter asks the GP to review only if stridor returns | - |

### 6.5 Pneumonia, including failure of oral antibiotics

| Finding | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|
| RCH "Community acquired pneumonia", last updated October 2023: high-dose oral amoxicillin for non-severe pneumonia "even for inpatient use" (dose not on the page; it refers to local guidelines); admission if oxygen, NG or IV fluids, or moderate to severe work of breathing; consider repeat CXR if the child "fails to clinically improve after 48-72 hours of appropriate antibiotic therapy"; consult the paediatric team if "Outpatient therapy fails"; outpatients need "medical review in 24–48 hours" | RCH "Community acquired pneumonia" | full text | Child sent back by the GP after 48-72 hours on amoxicillin: ED does a CXR, sends home if SpO2 and intake adequate, continues or changes the antibiotic, and asks for review in 24-48 hours | High |
| The antibiotic used when oral amoxicillin fails in a child sent home | **Not found** | - | Judgement only | - |

### 6.6 Acute asthma

| Finding | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|
| RCH "Acute asthma", last updated July 2023, flowcharts 1 and 2: mild 1-5 years "2-6 puffs salbutamol MDI via spacer and mask as a single dose", 6 years and over "12 puffs"; moderate: "6 puffs" (1-5) or "12 puffs" (6+) "every 20 minutes for 3 doses"; moderate 1-5 years "Avoid steroids" at first, 6 years and over "Give oral steroids"; dosing box: "Prednisolone 1 mg/kg (max 50 mg) or Dexamethasone 0.3 mg/kg (max 16 mg)"; discharge if salbutamol needed "≥3 hourly"; discharge with "Asthma Action Plan", asthma education, "Follow-up with long term care provider"; after a moderate attack "Consider prednisolone 1 mg/kg daily for next 2 days" | RCH "Acute asthma" | full text (flowchart images) | Child 6+ sent home after a moderate attack: prednisolone 1 mg/kg (max 50 mg) in the ED, then daily for 2 more days (3 days in all); salbutamol 3-hourly or less at discharge | High |
| Text: "All other children should be able to tolerate three hours without requiring salbutamol MDI"; discharge at one hour possible with senior review | RCH "Acute asthma" | full text | - | High |
| GP follow-up interval after an ED asthma visit | **Not found** on the RCH page (it says only "long term care provider") | - | **Suggested, judgement:** the letter asks for GP review within 1 week (matches `acute_episodes.md`) | Medium |

### 6.7 Gastroenteritis

| Finding | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|
| RCH "Gastroenteritis", last updated August 2025: oral rehydration at "10 mL/kg per hour" of oral rehydration solution; NG rehydration if oral fails; ondansetron for vomiting limiting hydration, over 6 months: "8–15 kg: 2 mg; 15–30 kg: 4 mg; over 30 kg: 8 mg"; discharge when "Vomiting reduced and tolerating adequate oral fluids"; consult if under 6 months, bilious vomiting, haematemesis or diarrhoea over 10 days | RCH "Gastroenteritis" | full text | Sent home after a fluid trial, often with one ED dose of ondansetron (weight-banded) | High |
| Duration of the oral fluid trial; GP review interval | **Not found** on the page | - | **Suggested, judgement:** 2-4 hour trial; GP review only if not improving | - |

### 6.8 Minor head injury

| Finding | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|
| RCH "Head injury", last updated August 2026: low risk with risk factors, observe "up to 4 hours post injury", neuro observations half-hourly for 2 hours then hourly; discharge when normal conscious state for at least one hour, acting normally, tolerating fluids; very low risk (6 months and over, normal GCS, behaving normally) can be discharged at once; a concussion action plan at discharge; "includes parent assessment and GP review"; mild to moderate head injury should see a primary care clinician within 1 to 2 weeks; "most children return to school within 10 days" | RCH "Head injury" | full text | Sent home after up to 4 hours' observation; letter asks for GP review in 1-2 weeks for concussion symptoms | High |
| CT definite indications include GCS 13 or less, focal deficit, skull fracture signs; relative indications include LOC, seizure, persistent vomiting over 4 hours, non-frontal scalp haematoma under 2 years | RCH "Head injury" | full text | Most children sent home have no CT | High |

### 6.9 Lacerations

| Finding | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|
| RCH "Lacerations", last updated May 2022: adhesive strips for simple wounds not under tension, "Keep adhesive strips dry for 72 hours"; tissue adhesive "Best for wounds <3 cm in length with edges easily held together", comes off in 1-2 weeks; "Use absorbable sutures where practicable"; topical anaesthetic gel 20-30 minutes before; "Consider sedation (eg nitrous or ketamine)". Removal: scalp 7 days; forehead 5-7; lips (skin) 5; limbs 7-10; trunk 10-14. "Refer all patients for early wound review with their primary care physician" | RCH "Lacerations" | full text | Closure: glue for short facial and scalp wounds, sutures (mostly absorbable) otherwise; letter asks the GP to review the wound and remove non-absorbable sutures on the site's day | High |
| Removal days for hands, feet and over joints | **Not found** on the RCH page | - | **Suggested, judgement:** hands and feet 10 days, over joints 10-14 days | Low |

### 6.10 Abdominal pain sent home

| Finding | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|
| RCH "Abdominal pain - acute", last updated April 2024: "Most children need no investigations"; urinalysis (culture or pregnancy test if indicated); ultrasound "very low yield if used indiscriminately"; discharge when no concerning features, presentation fits non-specific abdominal pain, "A clear follow-up plan has been arranged, eg with local GP", parents told when to seek attention | RCH "Abdominal pain - acute" | full text | Sent home with "non-specific abdominal pain", a urinalysis, and a GP review (judgement: within 24-48 hours) | High |

## 7. The ED discharge letter to the GP

| Finding | Population and period | Source | How read | Suggested parameter | Confidence |
|---|---|---|---|---|---|
| "Not every patient requires a formally written discharge letter"; "If further care by another health professional is required, then a discharge letter is appropriate. The letter should include information about the ED treatment, details of test results carried out in the ED or results which require follow up, any changes to medications and any other relevant information required to ensure continuity of the patient's care" | NSW public EDs, issued July 2014 (review date 30 June 2026) | NSW Health Policy Directive PD2014_025, "Departure of Emergency Department Patients", https://www1.health.nsw.gov.au/pds/ActivePDSDocuments/PD2014_025.pdf | full text | Letter sections: presenting problem, ED assessment, tests and results, treatment given, diagnosis, medications (new or changed), follow-up requested, results pending | High |
| ED records must include triage date, time and score; presenting problem; time seen; assessment; tests ordered; "Details of treatment"; "Follow up treatment where applicable"; "Transfer of care date and time, destination (for example, home ...)" | NSW, 2 September 2025 | NSW Health Policy Directive PD2025_035, "Health Care Records - Documentation and Management", section 2.5.4, https://www1.health.nsw.gov.au/pds/ActivePDSDocuments/PD2025_035.pdf | full text | Header fields: arrival time, triage category, time seen, departure time | High |
| The NSW admitted-patient discharge guideline excludes "Patients discharged home from an emergency department", referring them to PD2014_025; admitted summaries are due "within 48 hours of discharge" | NSW, April 2022 | NSW Health Guideline GL2022_005, "Patient Discharge Documentation", https://www1.health.nsw.gov.au/pds/ActivePDSDocuments/GL2022_005.pdf | full text | - | High |
| "It is anticipated that eventually all discharge summaries or letters from ED and the broader hospital will be uploaded, even if they aren't now" | AU, November 2019 | Australian Commission on Safety and Quality in Health Care, "Emergency Department Clinicians' Guide to My Health Record", ACSQHC-0026-1.0, https://www.safetyandquality.gov.au/sites/default/files/resources/attachments/myhealthrecord_in_ed_guide.pdf | full text | ED letters may also appear in My Health Record | High |
| Northern Sydney LHD: the discharge summary is automatically provided to the nominated GP and uploaded to My Health Record | NSW LHD web page | https://www.nslhd.health.nsw.gov.au/AboutUs/Pages/How-do-I-access-my-health-care-records.aspx | read as a search summary | - | Low |
| GP survey: 29% said ED letters (then handed to the patient) "were often not received"; 44% "felt that important information was omitted from the discharge letter"; 40% "cited difficulties accessing investigation results" | Sydney tertiary ED, 147 GPs, 2007 | Lane N, Bragg MJ. "From emergency department to general practitioner: evaluating emergency department communication and service to general practitioners". Emerg Med Australas 2007;19(4):346-52. doi:10.1111/j.1742-6723.2007.00983.x | abstract | Some letters never arrive (old; now electronic) | Low: 2007 |
| UK standard for comparison: written discharge letter to the GP "within one working day of discharge"; audit standard "95%"; "Do not tell patients to routinely see their GP after discharge. If a GP visit is needed, the reason should be documented" | UK, RCEM, October 2022 | Royal College of Emergency Medicine, "Discharge to General Practice" best practice guideline, https://rcem.ac.uk/wp-content/uploads/2022/10/Discharge_to_General_Practice_Updated_Oct22.pdf | read as a search summary | - | Low for Australia |
| A national content standard for an Australian ED discharge summary (ACSQHC or Australian Digital Health Agency), and the share of child ED discharges that send a letter to the GP | - | **Not found** | - | **Suggested, judgement:** a letter reaches the nominated GP for 0.85 of children sent home (electronic letters are routine in public EDs; some families name no GP or a different one); it asks for a GP review in a stated interval for about 0.6 of them (fever under 3 months, pneumonia, asthma, wounds, head injury, abdominal pain), and "return if worse" only for the rest | Low |

## Not found

- A national children's ED rate for 5-9, 10-14 and 15-17 separately, and for under 1 and 1-4 (AIHW publishes 0-4,
  5-14, 15-24 only; finer splits here are derived from 2004 PREDICT shares).
- The AIHW 2024-25 ED data tables (xlsx) themselves: not found on the AIHW site; the MyHospitals API extract is by
  hospital, not age. Figures were read from the dashboard instead.
- End status (home, admitted, transferred, left) by age nationally.
- Single-diagnosis rankings for 2024-25 (AIHW shows chapters only); admission rates by single diagnosis in children.
- An hour-of-day arrival curve for all children's ED presentations.
- A national share of children's ED presentations that saw a GP in the days before; the interval in days.
- Primary-care referral criteria for bronchiolitis; croup second steroid dose and follow-up; duration of the
  gastroenteritis oral fluid trial; suture removal days for hands, feet and joints; the RCH amoxicillin dose for
  pneumonia (refers to local guidelines); the antibiotic used after oral failure.
- A national content standard for ED discharge letters to GPs, and the share of child ED discharges that generate
  one.
