# Demographic parameters for a synthetic Australian adult general-practice cohort (target year: 2025)

Research only, done 2026-11-28 from a cloud session. No repository file was changed.

## How to read this file

- Columns: figure | population and year | source | how read | suggested parameter | confidence and why.
- "How read" values: **data cube** (I downloaded the spreadsheet/CSV and read the cell), **full text** (I read the PDF or HTML page), **API** (ABS Data API response), **fetch summary** (a fetch tool read the page and returned quotes; I did not see the raw page), **snippet only** (seen only in a search-engine result; not verified against the document).
- "Derived" means I calculated the number from sourced inputs; the inputs are named.
- Nothing here is invented. Where I could not find a figure it says **not found**.

### Sites that could not be reached from this session

`health.gov.au`, `dva.gov.au` (incl. `clik.dva.gov.au`), `servicesaustralia.gov.au`, `dss.gov.au`, `aihw.gov.au`, `meteor.aihw.gov.au`, `accc.gov.au`, `nps.org.au`, `medicarestatistics.humanservices.gov.au` (503), `web.archive.org`.

### Sites that worked and turned out to be the key sources

| Site | What it gave |
|---|---|
| `hwd.health.gov.au` (Dept of Health, Disability and Ageing, Health Workforce Data) | Primary-care GP statistics for **calendar year 2025**: patients and services by patient age and by gender, GP headcount/FTE by gender and age. This replaces the unreachable "Medicare annual statistics". |
| `abs.gov.au` data cubes and `data.api.abs.gov.au` | Life tables 2022–2024, ERP June 2025 and March 2026, Patient Experiences 2024–25, remoteness, country of birth June 2025, Census 2021 by postal area and suburb, Indigenous estimates. |
| `pc.gov.au` / `assets.pc.gov.au` | Report on Government Services 2026, Part E section 10 data tables. |
| `data.gov.au` | DSS payment and concession-card recipients June 2025; state baby-name datasets. |
| `sydney.edu.au` | BEACH 2015–16 report PDF. |
| `racgp.org.au` | Health of the Nation 2024, 2025, 2026 PDFs. |
| `hl7.org.au`, `tx.ontoserver.csiro.au` | AU Base FHIR profiles, ADRM v2 text, Indigenous status value set. |

Licence note: the HWD workbook is **not** CC BY. The site's copyright page allows download and reproduction "in unaltered form" for personal or internal use and forbids commercial use. Cite the numbers; do not redistribute the workbook. ABS material is CC BY 4.0. data.gov.au items carry the licence listed per dataset.

---

## 1. Who attends general practice

### 1a. BEACH 2015–16 (verification of the figures quoted in the issue)

Source for all rows: Britt H, Miller GC, Henderson J, et al. *General practice activity in Australia 2015–16.* General practice series no. 40. Sydney University Press, 2016. PDF: https://www.sydney.edu.au/content/dam/corporate/documents/faculty-of-medicine-and-health/research/research-collaborations-networks-and-groups/40general-practice-activity-in-australia-2015-16.pdf — Table 6.1 (p. 41), Figure 6.1 (p. 40), Table 3.4 (p. 26), Table 4.1 (pp. 30–32). Read: **full text** (PDF converted to text).

| Figure | Population and year | How read | Suggested parameter | Confidence and why |
|---|---|---|---|---|
| Female patients at **56.6%** of encounters (95% CI 55.8–57.5); male 43.4% | 96,570 encounters with sex recorded, April 2015–March 2016, all ages | full text, Table 6.1 | Issue quote **verified**. | High. Exact cell. |
| Encounter shares, all ages: <1 **1.7%**, 1–4 **4.3%**, 5–14 **5.3%**, 15–24 **7.9%**, 25–44 **22.8%**, 45–64 **27.2%**, 65–74 **14.7%**, 75+ **16.0%** | 96,551 encounters with age recorded, 2015–16 | full text, Table 6.1 | Under-15 share = **11.3%** (11,033 of 96,551). | High. |
| Shares re-based to age 15+: 15–44 **34.7%**, 45–64 **30.7%**, 65–74 **16.6%**, 75+ **18.0%** | derived from Table 6.1 counts (29,652; 26,228; 14,203; 15,435 of 85,518) | derived | Issue quotes **verified** (75+ is 18.05%, the issue rounds to 18.1%). | High. Arithmetic on exact counts. |
| Female share of encounters at age 15+ = **57.6%** | derived from Figure 6.1 (female 15+ 51.0 points, male 15+ 37.5 points) | derived | Use if an adult-only BEACH figure is wanted. | Medium. Figure values are rounded to 0.1. |
| Age–sex distribution of all MBS GP consultation items (Table 3.4, "Australia" column, n = 118,502,966): male/female % of all services — 15–24 3.1/5.2; 25–44 8.5/14.1; 45–64 11.2/14.8; 65–74 6.3/7.4; 75+ 7.0/9.4 | all MBS-claimed GP consultation items, 2015–16 | full text, Table 3.4 | Female share of services within age band: 15–24 **63%**, 25–44 **62%**, 45–64 **57%**, 65–74 **54%**, 75+ **57%**. Use these to split the 2025 age marginals by sex (see 1b). | Medium. Complete national claims, but ten years old; the shape is stable (the 2025 all-age female share of services is 58.1%, against 56.6–57% then). |
| Aboriginal and/or Torres Strait Islander patients at **1.5%** of encounters (95% CI 1.2–1.8) | 87,143 encounters with status recorded, 2015–16 | full text, Table 6.1 | The issue's "~1.7%" is **not** the 2015–16 figure; it is 1.5%. | High for the cell. |
| Commonwealth concession card held at **46.2%** of encounters; Repatriation Health Card at **1.8%** | 2015–16 encounters with the field recorded | full text, Table 6.1 | Historical comparators for section 5. | High for the cell; old. |

### 1b. Latest national figures: calendar year 2025

Source A (rows marked A): Department of Health, Disability and Ageing. *General Practice Workforce providing Primary Care services in Australia — General Practice Workforce (2020 to 2025 Calendar Years)*, workbook `dataset-gp-calendar-years-2020-to-2025.xlsx`, sheet "National - Patients", last updated 23 Mar 2026. https://hwd.health.gov.au/resources/data/gp-primarycare.html (file: https://hwd.health.gov.au/resources/data/dataset-gp-calendar-years-2020-to-2025.xlsx, 491 KB, 19 sheets). Read: **data cube**. Scope: MBS primary-care services by GPs; patient age is age at date of service, so a person who has a birthday across a band boundary is counted in both bands (band patient counts sum to 24.2 million against 22.85 million distinct patients).

Source B: ABS. *National, state and territory population, March 2026*, Table 59 (ERP by single year of age, Australia), `3101059.xlsx`, 30 June 2025 values. https://www.abs.gov.au/statistics/people/population/national-state-and-territory-population/latest-release. Read: **data cube**.

**Table 1b-1. Patients and services by age, calendar 2025 (A), with rates per resident (A ÷ B, derived)**

| Age | Patients (≥1 service in 2025) | Services | Services per **patient** (A, published) | ERP 30 Jun 2025 (B) | Services per **resident** (derived) | Patients ÷ residents (derived) |
|---|---|---|---|---|---|---|
| 0–4 | 1,462,716 | 8,041,925 | 5.50 | 1,508,494 | 5.33 | 0.97 |
| 5–9 | 1,303,669 | 4,715,442 | 3.62 | 1,603,878 | 2.94 | 0.81 |
| 10–14 | 1,307,891 | 4,677,360 | 3.58 | 1,682,682 | 2.78 | 0.78 |
| 15–19 | 1,364,754 | 5,955,339 | 4.36 | 1,704,282 | 3.49 | 0.80 |
| 20–24 | 1,288,738 | 6,577,777 | 5.10 | 1,813,835 | 3.63 | 0.71 |
| 25–34 | 2,956,301 | 17,509,871 | 5.92 | 4,090,236 | 4.28 | 0.72 |
| 35–44 | 3,365,653 | 20,692,640 | 6.15 | 3,931,160 | 5.26 | 0.86 |
| 45–54 | 3,088,344 | 20,560,236 | 6.66 | 3,337,919 | 6.16 | 0.93 |
| 55–64 | 3,011,295 | 22,594,623 | 7.50 | 3,090,269 | 7.31 | 0.97 |
| 65–74 | 2,663,743 | 25,619,972 | 9.62 | 2,580,375 | 9.93 | 1.03 |
| 75–84 | 1,756,416 | 23,179,199 | 13.20 | 1,655,028 | 14.01 | 1.06 |
| 85+ | 653,610 | 11,361,554 | 17.38 | 603,581 | 18.82 | 1.08 |
| All ages | 22,850,833 | 171,485,938 | 7.50 | 27,601,739 | 6.21 (A publishes 6.31) | 0.828 (A publishes 0.840) |

Ratios above 1 at 65+ come from the double count across age bands, deaths during the year and non-resident Medicare users; cap the "share who attend" at about 0.97 for those ages. A's own per-population figures use a slightly different population base than Table 59.

| Figure | Population and year | Source | How read | Suggested parameter | Confidence and why |
|---|---|---|---|---|---|
| Services by gender: female **99,611,386** (58.1%), male **71,874,552** (41.9%) | all ages, CY2025 | A | data cube | Encounter-weighted female share, all ages: **58%**. | High. Complete MBS claims. |
| Patients by gender: female **12,075,004** (52.8%), male **10,775,829** (47.2%) | all ages, CY2025 | A | data cube | Patient-weighted female share, all ages: **53%**. | High. |
| Services per patient: female **8.25**, male **6.67**; per resident (derived with B): female **7.17**, male **5.25** | CY2025 | A, B | data cube; derived | Mean annual GP services per person by sex. | High. Cross-check: AIHW reports 7.1 and 5.2 for 2024–25 (snippet only). |
| **Encounter-weighted** age shares at 15+: 15–19 3.9%, 20–24 4.3%, 25–34 11.4%, 35–44 13.4%, 45–54 13.3%, 55–64 14.7%, 65–74 16.6%, 75–84 15.0%, 85+ 7.4% | services at age 15+, CY2025 (154.05 million) | A | derived from Table 1b-1 | Grouped: 15–44 **32.9%**, 45–64 **28.0%**, 65–74 **16.6%**, 75+ **22.4%**. Against BEACH 2015–16 (34.7 / 30.7 / 16.6 / 18.0) the 75+ share has risen by about 4 points. | High for the marginals. |
| **Patient-weighted** ("on the books") age shares at 15+: 15–19 6.8%, 20–24 6.4%, 25–34 14.7%, 35–44 16.7%, 45–54 15.3%, 55–64 14.9%, 65–74 13.2%, 75–84 8.7%, 85+ 3.2% | patients at age 15+, CY2025 | A | derived | Grouped: 15–44 **44.5%**, 45–64 **30.3%**, 65–74 **13.2%**, 75+ **12.0%**. | High, with the double-count caveat (about 6% inflation, spread across bands). |
| Approximate 18+ shares (18–19 taken as 2/5 of the 15–19 band) — services: 18–44 **31.3%**, 45–64 **28.7%**, 65–74 **17.0%**, 75–84 **15.4%**, 85+ **7.6%**; patients: 18–44 **42.2%**, 45–64 **31.6%**, 65–74 **13.8%**, 75–84 **9.1%**, 85+ **3.4%** | CY2025 | A | derived, with my 2/5 assumption | These are the bands the generator uses. | Medium. The 18–19 split is my assumption; it moves the youngest band by under one point. |
| Age × sex is **not** published in A (only the two marginals). | — | A | data cube | Combine the 2025 age marginals with the within-age female shares from BEACH Table 3.4 (encounter basis) or from the ABS survey below (patient basis), then rescale to the 2025 sex totals (iterative proportional fitting). | — |
| Share who saw a GP in the last 12 months, by age × sex. Persons: 15–24 71.3%, 25–34 77.1%, 35–44 81.7%, 45–54 83.9%, 55–64 88.3%, 65–74 93.9%, 75–84 97.0%, 85+ 97.3%, total **83.4%**. Males: 64.8, 68.5, 76.5, 79.6, 86.5, 93.5, 96.6, 98.1, total **78.6%**. Females: 79.0, 85.6, 86.6, 88.6, 90.1, 94.3, 97.4, 98.5, total **87.9%** | persons aged 15+, 2024–25 | ABS. *Patient Experiences, 2024–25*, Table 2.3 (`DC1_PEX_2425_T1_to_3.xlsx`), released 18 Nov 2025. https://www.abs.gov.au/statistics/health/health-services/patient-experiences/latest-release | data cube | Patient basis: probability that a resident is on a practice's active list in a year. | High. ABS household survey; margins of error are in Table 2.4. I did not read the methodology page, so check its scope exclusions (as far as I know the survey does not cover people in residential aged care or very remote areas). |
| Female share **among people who saw a GP** (derived from Table 2.1 estimates): 15–24 53.6%, 25–34 55.8%, 35–44 53.9%, 45–54 53.7%, 55–64 52.4%, 65–74 52.5%, 75–84 52.3%, 85+ 58.9%, all 15+ **53.7%** | 2024–25 | same, Table 2.1 | derived | Patient-basis sex split within age. | High. |
| Number of GP visits in 12 months among those who saw a GP, persons 15+: one 14.7%, two to three 38.2%, four to 11 36.9%, 12 or more 10.2%. 12-or-more by age: 15–24 5.1%, 25–34 6.4%, 35–44 6.3%, 45–54 8.7%, 55–64 12.2%, 65–74 14.8%, 75–84 21.2%, 85+ 25.9% | 2024–25 | ABS Patient Experiences 2024–25, Tables 4 and 5.3 (`DC2_PEX_2425_GPS_T4_to_6.xlsx`) | data cube | Shape of the per-patient visit-count distribution (right-skewed; use a negative binomial or similar fitted to these four bins and the Table 1b-1 means). | High for the bins; self-reported. |
| GP-type services per person: **6.4** in 2024–25 (in person 5.4, telehealth 1.0); 6.3 in 2023–24; 7.6 in 2021–22; 6.4 in 2015–16 | all ages, per head of population, DVA included | Productivity Commission. *Report on Government Services 2026*, Part E, section 10, Table 10A.9. https://www.pc.gov.au/ongoing/report-on-government-services/2026/data-downloads/ | data cube | Overall level check: the 2015–16 and 2024–25 levels are the same, so BEACH-era visit rates per person need no rescaling, only the age mix does. Telehealth share about **16%** of GP services. | High. |
| 167.7 million GP non-referred attendances in 2024–25 (35.3% of Medicare services); AIHW: 615 GP attendances per 100 people in 2024–25, highest at 80+ (18 per person); females 88% vs males 80% saw a GP | 2024–25 | Dept of Health Medicare statistics dashboard; AIHW "Medicare-subsidised GP, allied health and specialist health care" | **snippet only** | Not needed; consistent with A. | Low as read; agrees with A. |

---

## 2. Practice structure

| Figure | Population and year | Source | How read | Suggested parameter | Confidence and why |
|---|---|---|---|---|---|
| Primary-care GPs: **41,862** headcount, **30,475.5** FTE (CY2025); 40,375 and 29,976 in 2024. FTE per 100,000 population 112.1 (2025) | Australia, CY2025 | Source A, sheet "National - Providers"; 2024 values also in RoGS 2026 Table 10A.8 | data cube | Headcount-to-FTE ratio **0.73**. One GP FTE = 40 h/week × 46 weeks (A's definition). | High. Note the headcount includes anyone with one eligible service. |
| GP type (headcount, 2025): VR 33,374; non-VR 1,708; GP trainee 6,780 | CY2025 | A | data cube | About **16%** of GPs are registrars. | High. |
| Female GPs: **21,296 of 41,862 = 50.9%** of headcount; **13,333.7 of 30,475.5 = 43.8%** of FTE (2025). 2024: 50.2% and 43.0% | CY2025 | A; RoGS 2026 Table 10A.20 for 2024 | data cube | Pick GP sex with P(female) = **0.51** if each GP is one person; weight encounters by FTE (0.44) if a patient's GP is drawn in proportion to workload. Female GPs provided 41.3% of services (70.80 of 171.49 million). | High. |
| GP age (headcount, 2025): under 40 10,688; 40–54 16,623; 55–64 8,153; 65+ 6,398. FTE shares 2024: <30 1.5%, 30–39 17.0%, 40–49 28.9%, 50–59 26.1%, 60+ 26.4% | 2025 / 2024 | A; RoGS 2026 Table 10A.62 | data cube | GP age distribution if needed. | High. |
| Overseas-trained GPs: 18,905 of 41,862 (**45%** headcount), 56% of FTE | CY2025 | A | data cube | Useful for GP names (see section 8). | High. |
| Patients per GP: **546** per GP headcount, **750** per GP FTE (22,850,833 patients ÷ GPs). A publishes 133.4 GP FTE per 100,000 patients, which is the same thing. Services per GP FTE **5,627**; per headcount 4,096 | all ages, CY2025 | A | derived (and published) | **About 750 annual patients of all ages per full-time GP; about 620 aged 15+** (83% of the age-band patient counts are 15+). Patients see more than one GP, so this is a workload ratio, not a list size. | High for the ratio; it is not a registered list. |
| Number of general practices: "approximately **7,132** accredited general practices" in 2024; 7,135 quoted in the 2024 report; "upwards of 7,000 general practices" and **6,846** practices with an accreditation assessment in 2023–2026 | Australia, 2024–2026 | RACGP. *General Practice: Health of the Nation 2025*, p. with "General practice ownership" (https://www.racgp.org.au/FSDEDEV/media/documents/Health-of-the-Nation-2025.pdf); *Health of the Nation 2026* (https://www.racgp.org.au/getmedia/03d796d6-2005-42dc-a28c-79d2383d4939/HOTN-2026-Report.pdf.aspx); *Health of the Nation 2024* | full text | **About 7,000 practices.** The 2026 report cites Swerissen, Duckett and Moran (Grattan Institute, *Mapping primary care in Australia*) for "upwards of 7,000". Non-accredited practices are not counted in the accredited figure. | Medium. No official register is published; the three RACGP figures agree within 5%. |
| Derived practice averages: **5.9 GPs (headcount) per practice, 4.3 GP FTE per practice, about 3,200 annual patients per practice** | 2025 GPs and patients ÷ 7,132 practices | A and RACGP 2025 | derived | Mean practice size. GPs working at two sites are counted once, so headcount per site is somewhat higher (21% of GPs worked in more than one setting in the past month, RACGP 2026). | Medium. Numerator and denominator come from different sources and years. |
| Practice size as reported by GPs — share of **GPs** by size of their practice: solo **8.3%**, 2–4 GPs **24.3%**, 5–9 **38.6%**, 10–14 **17.9%**, 15+ **10.9%**. By FTE: <2 FTE 10.4%, 2–<5 39.9%, 5–<10 35.8%, 10+ 14.0% | 932 GPs, 2015–16 | BEACH 2015–16, Table 4.1 | full text | Converted to a share of **practices** (my conversion, using band mid-sizes 1, 3, 7, 12, 18): solo **35%**, 2–4 **34%**, 5–9 **23%**, 10–14 **6%**, 15+ **3%**; implied mean 4.2 GPs per practice in 2015–16. Scaled to the 2025 mean of about 5.9, a reasonable 2025 setting for the bands asked for is solo **25%**, 2–5 **35%**, 6–10 **27%**, 11+ **13%** — this last step is **my judgement, not a published figure**. | Low to medium. The only size distribution I could read in full is ten years old and GP-weighted. |
| "2% of Australian general practitioners work in solo private practices … 20% of full-time GPs and 33% of part-time GPs are employed in large practices with six or more GPs" (citing RACGP Health of the Nation 2020) | 2020 | Moel-Mandel C, Sundararajan V. The impact of practice size and ownership on general practice care in Australia. *Med J Aust* 2021;214(9):408–410.e1. doi:10.5694/mja2.51038 | fetch summary | Shows solo practice is now rare on a GP-weighted basis. The "six or more" figures look low against BEACH and may have a different denominator; do not use them as the size distribution. | Low. Second-hand quote; I did not read the 2020 RACGP report. |
| Practice setting of GPs, 2026: GP-owned group practice **60%**, corporate group practice **25%** (17% in 2021); 2025: 63% and 23%. **21%** of GPs were practice owners in 2026 (24% in 2025) | RACGP member survey, n = 2,766 practising GPs (2026) | RACGP *Health of the Nation 2026* and *2025* | full text | Ownership flag if wanted: corporate 25%. Solo-practice share is shown only on a chart whose value I could not read reliably from the text layer — **not found**. | Medium. Opt-in member survey. |
| MyMedicare: 81% of practice-owner GPs say their practice is registered; 23% say more than half their patients are enrolled | n = 607 practice owners, 2026 | RACGP *Health of the Nation 2026* | full text | No usable list-size figure. National MyMedicare registration counts: **not found** (health.gov.au unreachable; search returned only "thousands of practices"). | Low. |
| 84.7% of GPs worked in a practice with a practice nurse; 76.7% worked at one location in a regular week | 2015–16 | BEACH 2015–16, Table 4.1 | full text | Background only. | Medium; old. |

**Worked sizing rule (derived from the rows above).** For a cohort of N adult patients drawn as "patients on the books for a year": GP FTE ≈ N ÷ 620; GP headcount ≈ FTE ÷ 0.73; practices ≈ headcount ÷ 5.9. Examples: N = 1,000 → 1.6 FTE, 2 GPs, 1 practice; N = 10,000 → 16 FTE, 22 GPs, 4 practices; N = 100,000 → 161 FTE, 221 GPs, 37 practices. Assign patients to GPs in proportion to each GP's FTE so that a full-time GP carries about 620 adults and a half-time GP about 310.

---

## 3. Pathology providers per practice

| Figure | Population and year | Source | How read | Suggested parameter | Confidence and why |
|---|---|---|---|---|---|
| **80.9%** of GPs worked in a practice with a co-located pathology laboratory or collection centre | 946 GPs, 2015–16 | BEACH 2015–16, Table 4.1 | full text | Give about **80%** of practices one "house" laboratory (the co-located collection centre) that receives most requests. | Medium. Old, but co-location has not obviously declined. |
| GPs recorded 48 pathology test orders per 100 encounters; at least one test at 18% of encounters | 2015–16 | BEACH 2015–16, summary | full text | Background for request volume. | Medium. |
| "Sonic, Healius, and Australian Clinical held 31%, 30%, and 20%, respectively" as of April 2024; "combined market share of over 80% in both Australian Approved Collection Centres and revenue" | Australia, April 2024 | Ponraj S. "Market is underestimating ASX pathology shares". Morningstar Australia, 20 May 2024. https://www.morningstar.com.au/stocks/market-is-underestimating-asx-pathology-shares | fetch summary | National private-provider weights **Sonic 31, Healius 30, ACL 20, all others 19** (others = 4Cyte and smaller private labs plus public pathology services). The article does not say whether 31/30/20 is by collection centres or revenue. | Low to medium. Analyst article, one source, metric not stated. |
| A merged ACL and Healius "would operate more than 50% of approved pathology collection centres in Australia. In some regions, they are the only two pathology providers available to patients"; ACCC also weighed competition from "Sonic, 4Cyte, and public sector providers" | Australia, December 2023 | Woodley M. "ACCC blocks proposed pathology merger". *newsGP* (RACGP), 18 Dec 2023, quoting ACCC Commissioner Ridgeway. https://www.racgp.org.au/newsgp/professional/accc-blocks-proposed-pathology-merger | full text | Consistent with Healius 30 + ACL 20. In regional areas restrict the choice to two providers. | Medium. Direct quote of the regulator in a professional news outlet. |
| Sonic 40%, Healius 26%, ACL 17% of pathology laboratories located in private hospitals (together over 80%); collection-centre share "does not directly correlate to market share based on revenue" | ACCC public competition assessment dated 16 Dec 2025 (decision of Dec 2023) | ACCC, *Australian Clinical Labs Limited / Healius Limited — Public competition assessment* | **snippet only** | Not a community-pathology share; do not use for GP requests. | Low. |
| Number of approved collection centres nationally; share of GP pathology going to public laboratories; number of laboratories a typical practice sends to | — | — | **not found** | — | — |

**Suggested model (my synthesis, not a published figure).** Each practice has 1 primary laboratory drawn with the national weights above; 80% of practices send about 85% of requests to it. Each practice also has 1 secondary private laboratory (different company) taking about 10–15% (patient choice, specialist-initiated repeats), and metropolitan practices may have a third taking under 5%. Results from a public hospital laboratory appear for patients recently discharged. So 1–3 laboratories per practice, most often 2. Laboratory trading names differ by state (each of the three companies operates under state brands); I know these from background knowledge but did not source them here, so they need a separate check before being hard-coded.

---

## 4. Aboriginal and Torres Strait Islander status

### 4a. Population shares

Source C: ABS. *Estimates of Aboriginal and Torres Strait Islander Australians, 30 June 2021*, data cube `3238055001D001_2021.xlsx`, Tables 1.1 and 1.3, released 31 Aug 2023. https://www.abs.gov.au/statistics/people/aboriginal-and-torres-strait-islander-peoples/estimates-aboriginal-and-torres-strait-islander-australians/latest-release. Read: **data cube**; percentages derived (Table 1.1 ÷ Table 1.3).

| State/territory | All ages | Age 15+ | 15–44 | 45–64 | 65–74 | 75+ | Estimated Indigenous residents | Share of national Indigenous population |
|---|---|---|---|---|---|---|---|---|
| NSW | 4.20% | 3.40% | 4.50% | 2.97% | 1.83% | 0.97% | 339,710 | 34.5% |
| Vic | 1.20% | 0.98% | 1.29% | 0.84% | 0.51% | 0.26% | 78,696 | 8.0% |
| Qld | 5.24% | 4.26% | 5.77% | 3.59% | 2.05% | 1.11% | 273,119 | 27.8% |
| SA | 2.89% | 2.32% | 3.36% | 1.97% | 0.98% | 0.45% | 52,069 | 5.3% |
| WA | 4.36% | 3.66% | 4.93% | 3.08% | 1.68% | 0.82% | 120,006 | 12.2% |
| Tas | 5.97% | 4.86% | 6.77% | 4.30% | 2.60% | 1.50% | 33,857 | 3.4% |
| NT | 30.82% | 28.17% | 32.03% | 24.95% | 17.10% | 12.94% | 76,487 | 7.8% |
| ACT | 2.10% | 1.81% | 2.29% | 1.51% | 0.81% | 0.47% | 9,525 | 1.0% |
| **Australia** | **3.83%** | **3.14%** | **4.20%** | **2.71%** | **1.57%** | **0.81%** | **983,709** | 100% |

National share by five-year age group (same source, derived): 0–4 7.0%, 5–9 6.7%, 10–14 6.8%, 15–19 6.5%, 20–24 5.3%, 25–29 4.3%, 30–34 3.5%, 35–39 3.1%, 40–44 3.0%, 45–49 3.0%, 50–54 3.0%, 55–59 2.6%, 60–64 2.2%, 65–69 1.8%, 70–74 1.3%, 75–79 1.0%, 80–84 0.8%, 85+ 0.5%.

| Figure | Population and year | Source | How read | Suggested parameter | Confidence and why |
|---|---|---|---|---|---|
| Table above | ERP 30 June 2021 | C | data cube, derived | Set P(Indigenous) by state × age band from the table. Adult (15+) national share **3.1%**. | High for 2021. |
| 2025 level: ABS projects 983,700 (2021) rising to 1,171,700–1,193,600 by 2031 | projection | ABS. *Estimates and projections, Australian Aboriginal and Torres Strait Islander population, 2011 to 2031* (key statistics). https://www.abs.gov.au/statistics/people/aboriginal-and-torres-strait-islander-peoples/estimates-and-projections-australian-aboriginal-and-torres-strait-islander-population/latest-release | full text (key statistics only; I did not open the projection cubes) | Geometric interpolation (mine) gives about 1.06 million in 2025, which is 3.8% of the 27.6 million ERP — the same share as 2021. **Keep the 2021 shares for 2025.** | Medium. My interpolation; the year-by-year projection table was not read. |
| Census 2021 counts: Aboriginal and/or Torres Strait Islander **812,728 (3.2%)**, non-Indigenous 23,375,949, **not stated 1,234,112 (4.85%)**, total 25,422,788. Not stated by state: NSW 4.8%, Vic 4.5%, Qld 5.5%, SA 3.9%, WA 5.3%, Tas 4.6%, NT 8.1%, ACT 3.5% | usual residents, Census 10 Aug 2021 | ABS Data API, dataflow `C21_G07_SA2` (Census 2021 G07 Indigenous status by age by sex). `https://data.api.abs.gov.au/rest/data/C21_G07_SA2/_T..3.AUS+1+2+3+4+5+6+7+8.AUS+STE.` | API | The census, a self-completed form, has **4.9% not stated**; a floor for any administrative record. | High. |
| Split of origin among Indigenous persons: Aboriginal **91.4%**, Torres Strait Islander **4.1%**, both **4.4%** (742,793 / 33,461 / 35,925 of 812,497) | Census 2021, sum over postal areas | ABS Census 2021 General Community Profile DataPack, table G01, POA (columns `Indigenous_psns_Aboriginal_P`, `Indig_psns_Torres_Strait_Is_P`, `Indig_Bth_Abor_Torres_St_Is_P`) | data cube, derived | Given Indigenous: code 1 **91%**, code 2 **4%**, code 3 **5%**. Torres Strait Islander origin is concentrated in Queensland, so raise codes 2 and 3 there. | High nationally; the Queensland skew is known but I did not compute it. |

### 4b. Recording in general practice

| Figure | Population and year | Source | How read | Suggested parameter | Confidence and why |
|---|---|---|---|---|---|
| Indigenous status complete in **55.5%** of records (61,086 of 109,970); median per clinic 60% (IQR 7–81%). Indigenous 2.1% of all records, 3.7% of records with status recorded, 5.2% in a patient survey, 1.6% in the 2011 Census for the same areas | 95 general practices in NSW, Qld, Vic, SA (ACCEPt trial; ACCHSs excluded), patients aged 16–29 attending in 2011 | Ford BK, Kong M, Ward JS, et al. Incomplete recording of Indigenous identification status under-estimates the prevalence of Indigenous population attending Australian general practices: a cross sectional study. *BMC Health Serv Res* 2019;19:567. doi:10.1186/s12913-019-4393-6 (PMC6693211) | fetch summary of the PMC full text | In 2011, **44%** of young adults' GP records had no Indigenous status, with very wide variation between clinics. | Medium for 2011; young adults only; recording has improved since (accreditation and the Practice Incentives Program Indigenous Health Incentive), by how much is **not found**. |
| RACGP accreditation benchmark: status recorded for 75% of active patients | — | cited in Ford et al. 2019 | fetch summary | Lower bound for an accredited practice. | Medium. |
| Indigenous status missing on **10.5%** of BEACH encounter forms (10,254 of 97,398) | 2015–16 | BEACH 2015–16, Table 6.1 | full text | A paper research form, not the practice record; shown as a comparator. | High for the cell. |
| MedicineInsight "Aboriginal and Torres Strait Islander status not recorded" (General Practice Insights Report 2020–21, section 8.8) | — | NPS MedicineWise | **not found** (nps.org.au unreachable; only the table of contents appeared in search) | — | — |
| PIP Indigenous Health Incentive registration counts | — | — | **not found** | — | — |

**Suggested parameter (my synthesis).** Code 9 "not stated/inadequately described" for **15–25%** of adult patients, varying by practice (draw a practice-level rate, for example Beta with mean 0.2, so some practices are near-complete and a few are poor). The evidence brackets it between 4.9% (Census) and 44% (young adults, 2011). Low confidence: no current national figure was reachable.

### 4c. Standard values and message coding

| Item | Source | How read | Value |
|---|---|---|---|
| Value set | `https://healthterminologies.gov.au/fhir/ValueSet/australian-indigenous-status-1` v1.0.2, expanded on CSIRO Ontoserver (`tx.ontoserver.csiro.au`) | API | Code system `https://healthterminologies.gov.au/fhir/CodeSystem/australian-indigenous-status-1`: **1** Aboriginal but not Torres Strait Islander origin; **2** Torres Strait Islander but not Aboriginal origin; **3** Both Aboriginal and Torres Strait Islander origin; **4** Neither Aboriginal nor Torres Strait Islander origin; **9** Not stated/inadequately described. These are the METeOR "Indigenous status" values (METeOR 602543, as cited by HL7 Australia; meteor.aihw.gov.au itself was unreachable). |
| HL7 v2 | HL7 Australia, *Australian Diagnostics and Referral Messaging* (archived copy), section 2.2.1.10 and the PID table footnotes. https://hl7.org.au/archive/hl7v2wg/2-Patient-Administration-for-Pathology_1278262.html | full text | **PID-10 Race (CE)**: "This element is used for Indigenous status - refer to METeOR 602543 'Indigenous status'." The second CE triplet is reserved for governmentally assigned codes; component repeatability is removed in Australia. **PID-22 Ethnic group**: "Not to be used for indigenous status or country of birth in Australia." The page does not print the coding-system name to put in PID-10.3 — **not found**; follow whatever the repository already uses, or check the ADRM table section. |
| FHIR | HL7 AU Base 6.0.0, extension `http://hl7.org.au/fhir/StructureDefinition/indigenous-status`, valueCoding bound (required) to the value set above. https://hl7.org.au/fhir/StructureDefinition-indigenous-status.html | full text | For Patient, RelatedPerson, Person. |

---

## 5. DVA cards and concession cards

### 5a. DVA

| Figure | Population and year | Source | How read | Suggested parameter | Confidence and why |
|---|---|---|---|---|---|
| Gold Card holders **104,907**; White Card holders **192,134** (Australia row). The same search result also showed a national White Card total of 193,367, so the two rows differ (probably overseas or unknown-state holders) | DVA treatment population, data extract 27 June 2025 | DVA. *Treatment Population Statistics Quarterly Report — June 2025*. https://www.dva.gov.au/sites/default/files/2025-09/tpop-june-2025.pdf (dataset entry, CC BY 4.0: https://data.gov.au/data/dataset/treatment-population-statistics) | **snippet only** — dva.gov.au refused every connection | Derived with ERP 18+ (21.79 million): Gold **0.48%** of adults, White **0.88%**, either **1.36%**. | Low as read. Must be re-read from the PDF or XLSX on a machine that can reach dva.gov.au. |
| Card holders by age band | June 2025 | same report, table "treatment population by state, card and age group" | **not found** (table exists; contents not visible) | Until read: give a DVA file number to about **1.4%** of adults, and make Gold Card holders predominantly older (my assumption, unsourced). | Low. |
| About 103,000 Gold and 188,000 White Card holders at June 2024 | June 2024 | Epoch Times article citing DVA | **snippet only**, secondary | Trend check only: Gold roughly flat, White rising about 2.5% a year. | Low. |
| Repatriation Health Card held at **1.8%** of GP encounters | 2015–16 | BEACH 2015–16, Table 6.1 | full text | Encounter-basis comparator (card holders are older and attend more). | High for the cell; old. |

**DVA file number format**

| Item | Source | How read | Value |
|---|---|---|---|
| Identifier profile | HL7 AU Base 6.0.0, "AU DVA Number". https://hl7.org.au/fhir/StructureDefinition-au-dvanumber.html | full text | `system` fixed to `http://ns.electronichealth.net.au/id/dva`; `value` is a string, **max length 9**, example **`NBUR9080`**; described as "an individual's state-based DVA file number as displayed on a Veteran Card, i.e. a Gold, White, or Orange Card". |
| Identifier type | HL7 AU Base value set "DVA Entitlement", code system `http://terminology.hl7.org.au/CodeSystem/v2-0203`. https://hl7.org.au/fhir/ValueSet-dva-entitlement.html | full text | **DVAU** DVA Number (entitlement not specified), **DVG** Gold Card, **DVL** Lilac Card; the value set has 5 concepts — the remaining two (Orange and White, by the profile's description) were cut off in what I read, so confirm the codes on the page. |
| HL7 v2 | HL7 Australia ADRM, PID table footnote and section 2.2.1.27 | full text | "DVA file number is sent in PID-3.1. The DVA card colour is no longer sent in [PID-27] (refer to PID-3.5)." So the card type goes in the PID-3.5 identifier type code. |
| Structure | METeOR "Person—government funding identifier, Department of Veterans' Affairs file number AAXXNNNN[A]" (items 270091 / 339127); DVA CLIK policy manual 1.7.1 | **snippet only** | Format `AAXXNNNN[A]`, maximum 9 characters. Character 1 = state: **N, V, Q, W, S, T** (ACT uses N; NT uses S). Then the war code, 1 to 3 characters (blank for some World War 1 files), then digits: 6 digits after a 1-character war code, 5 after 2, 4 after 3. Optional final character = segment link for a dependant of the veteran. DVA's example: `NSM123456` (N = NSW, SM = war code, 123456 = sequence). | 
| List of valid war codes | — | **not found** | The examples seen are `SM` and `BUR`. A generator should take war codes from a sourced list before inventing any. |

### 5b. Concession cards (Centrelink-issued)

Source D: Department of Social Services. *DSS Benefit and Payment Recipient Demographics — June 2025 quarter*, sheets "State", "Age", "Gender". https://data.gov.au/data/dataset/dss-payment-demographic-data (file: `dss-benefit-and-payment-recipient-demographics-june-2025-final.xlsx`, 2.4 MB, CC BY 3.0 AU). Read: **data cube**. Shares are derived with the 30 June 2025 ERP (Source B). Counts are of card holders; dependants covered by a card are not counted.

| Age | Pensioner Concession Card | Commonwealth Seniors Health Card | Health Care Card | Low Income Health Care Card | Sum of the four |
|---|---|---|---|---|---|
| 16–20 | 45,535 (2.7%) | 0 | 173,715 (10.1%) | 14,915 (0.9%) | 13.7% |
| 21–24 | 82,945 (5.7%) | 0 | 178,330 (12.2%) | 16,835 (1.2%) | 19.0% |
| 25–34 | 315,450 (7.7%) | 0 | 291,315 (7.1%) | 23,490 (0.6%) | 15.4% |
| 35–44 | 352,735 (9.0%) | 0 | 314,085 (8.0%) | 16,300 (0.4%) | 17.4% |
| 45–54 | 362,600 (10.9%) | 0 | 216,355 (6.5%) | 15,940 (0.5%) | 17.8% |
| 55–64 | 509,195 (16.5%) | 0 | 109,475 (3.5%) | 37,620 (1.2%) | 21.2% |
| 65+ | 2,870,620 (59.3%) | 544,780 (11.3%) | 77,895 (1.6%) | 57,495 (1.2%) | 73.4% |
| **Total (all ages)** | **4,539,150** | **544,780** | **1,364,565** | **182,950** | 29.5% of residents aged 16+ |

| Figure | Population and year | Source | How read | Suggested parameter | Confidence and why |
|---|---|---|---|---|---|
| Table above | card holders, June 2025 | D, B | data cube, derived | P(concession card) by age from the last column; card type from the row. Adults 16–64: **17.5%** (PCC 9.5%, HCC and low-income HCC 8.0%). Aged 65+: **73%**. All 16+: **29.5%** (PCC 20.2%, CSHC 2.4%, HCC 6.1%, LIC 0.8%). | High for counts. The four card types are close to mutually exclusive but I did not verify that; DVA-issued cards are extra. |
| Female share of holders: PCC 57.7%, CSHC 52.1%, HCC 61.5% | June 2025 | D, sheet "Gender" | data cube | Sex skew of card holding. | High. |
| Encounter basis: concession card at **46.2%** of GP encounters | 2015–16 | BEACH 2015–16 | full text | Card holders attend more often, so the encounter-weighted share is well above the population share of about 30%. | High for the cell; old. |
| PBS concessional share of prescriptions | — | — | not searched (pbs.gov.au is reachable; the repository already has a PBS trend tool) | — | — |

---

## 6. Deaths

Source E: ABS. *Life expectancy, 2022–2024*, data cube "Life tables, age and sex by state and territory of usual residence" (`3302055001DO001_20222024.xlsx`), **Table 9: Life tables, age and sex by Australia — 2022–2024**, released 11 Nov 2025. https://www.abs.gov.au/statistics/people/population/life-expectancy/latest-release. Read: **data cube**. This is the latest release and supersedes the 2021–2023 tables named in the request. Life expectancy at birth in the table: males 81.06, females 85.10.

Band values are the single-year qx averaged with the 30 June 2025 population in each year of age as weights (Source B) — **derived**.

| Age band | Annual probability of death, males | Annual probability of death, females | Persons | Three-year cumulative, males | Three-year cumulative, females |
|---|---|---|---|---|---|
| 18–44 | **0.00089** | **0.00045** | 0.00067 | 0.27% | 0.13% |
| 45–64 | **0.00453** | **0.00271** | 0.00360 | 1.35% | 0.81% |
| 65–74 | **0.01480** | **0.00897** | 0.01175 | 4.37% | 2.67% |
| 75–84 | **0.04028** | **0.02770** | 0.03362 | 11.6% | 8.1% |
| 85+ | **0.13528** | **0.11789** | 0.12494 | 35.3% | 31.4% |
| All 18+ | 0.00949 | 0.00812 | 0.00879 | 2.8% | 2.4% |

Selected single-year qx read directly from Table 9 (male / female): age 18 0.00044 / 0.00019; 30 0.00073 / 0.00034; 45 0.00196 / 0.00112; 60 0.00650 / 0.00381; 65 0.00989 / 0.00586; 70 0.01518 / 0.00916; 75 0.02471 / 0.01568; 80 0.04404 / 0.03000; 85 0.08089 / 0.05931; 90 0.14994 / 0.11878; 95 0.24532 / 0.21649; 100 0.33077 / 0.30803.

| Figure | Suggested parameter | Confidence and why |
|---|---|---|
| Table above | Apply the band probability per person-year; better, use the single-year qx from Table 9 directly, because inside the 85+ band the risk runs from 8% to 33%. For a three-year history of a resident-population-shaped adult cohort expect about **2.6%** deceased. An encounter-weighted cohort is older and will have more. | High for qx. Two caveats: (1) the tables cover all residents including people in residential aged care, who see GPs through a different channel; (2) a cohort selected as "attended in 2025" has by construction survived to 2025, so deaths should be generated forward from the selection date or the history simulated from an earlier start. |

---

## 7. Where people live

### 7a. Population by postcode or suburb (for weighting synthetic addresses)

| Candidate | URL | Size | Licence | Columns | Notes |
|---|---|---|---|---|---|
| **ABS Data API, Census 2021 G01 by Postal Area** (recommended) | `https://data.api.abs.gov.au/rest/data/C21_G01_POA/3.P_1..POA.?detail=dataonly` with header `Accept: application/vnd.sdmx.data+csv;labels=both` | **290 KB** CSV, 2,643 postal areas, total 25,422,756 persons | CC BY 4.0 (ABS website copyright statement: "All material presented on this website is provided under a Creative Commons Attribution 4.0 International licence") | `DATAFLOW, SEXP: Sex, PCHAR: Selected person characteristic, REGION: Region` (the 4-digit POA code), `REGION_TYPE, STATE: State` (1 NSW … 8 ACT, 9 Other Territories), `TIME_PERIOD, OBS_VALUE` | Tested in this session. Each POA appears under exactly one state. No key needed. Change `P_1` and `3` for other characteristics and sex. State 9 (57,406 persons) includes the special-purpose codes; drop it. |
| ABS Census 2021 General Community Profile DataPack, Postal Areas, Australia | `https://www.abs.gov.au/census/find-census-data/datapacks/download/2021_GCP_POA_for_AUS_short-header.zip` | **38.0 MB** zip (121 MB unzipped, 129 files); the one file needed, `2021Census_G01_AUST_POA.csv`, is 1.06 MB | CC BY 4.0 (`Readme/CreativeCommons_Licensing_readme.txt` in the zip); requested acknowledgment: "ABS data used with permission from the Australian Bureau of Statistics" | G01 has 109 columns: `POA_CODE_2021` (e.g. `POA2000`), `Tot_P_M, Tot_P_F, Tot_P_P`, age bands `Age_0_4_yr_*` … `Age_85ov_*` (0–4, 5–14, 15–19, 20–24, 25–34, 35–44, 45–54, 55–64, 65–74, 75–84, 85+), `Indigenous_psns_Aboriginal_*`, `Indig_psns_Torres_Strait_Is_*`, `Indig_Bth_Abor_Torres_St_Is_*`, `Indigenous_P_Tot_*`, `Birthplace_Australia_*`, `Birthplace_Elsewhere_*`, and more; G04A/B give single years of age | Gives age and sex by postcode in one file, so addresses can be weighted by **adult** population. No state column: derive state from the postcode range or from the API extract above. |
| ABS Data API, Census 2021 G01 by Suburbs and Localities | `https://data.api.abs.gov.au/rest/data/C21_G01_SAL/3.P_1..SAL.?detail=dataonly` | **1.9 MB** CSV, 15,352 suburbs/localities | CC BY 4.0 | as for POA; `REGION` is `code: name`, e.g. `31037: Fig Tree Pocket`, with `STATE` | Gives real suburb names with state and population. It has **no postcode**. |
| Same as DataPack | `https://www.abs.gov.au/census/find-census-data/datapacks/download/2021_GCP_SAL_for_AUS_short-header.zip` | 102.6 MB zip | CC BY 4.0 | as above with `SAL_CODE_2021` | — |
| ABS ASGS Edition 3 correspondences (to join suburb to postcode) | `https://data.gov.au/data/dataset/2c79581f-600e-4560-80a8-98adb1922dfc/resource/33d822ba-138e-47ae-a15f-460279c3acc3/download/asgs2021correspondences.zip` | 35.4 MB zip | CC BY 4.0 | not opened | I did not check whether a POA-to-SAL file is inside; if it is not, a suburb-to-postcode table needs another source — **not confirmed**. |
| ABS *Regional population, 2024–25*, ERP by SA2 at 30 June 2025 | `https://www.abs.gov.au/statistics/people/population/regional-population/2024-25/32180DS0003_2001-25.xlsx` (688 KB); by age and sex: *Regional population by age and sex, 2025*, `32350DS0001_2025.xlsx` | under 1 MB each | CC BY 4.0 | SA2 code and name, state, ERP by year | The only 2025-dated small-area population. SA2s are not postcodes; use it to rescale the 2021 postcode counts by region if 2025 weights are wanted. |

Caveats to state in the repository: postal areas are ABS approximations of postcodes built from Mesh Blocks; PO-box and large-volume-receiver postcodes are excluded (`Readme/2021POA_readme.txt`); counts are for Census night 2021, usual residence.

**Suggested parameter.** Weight postcodes by Census 2021 persons aged 15+ from G01 (sum of the `Age_15_19_yr_P` … `Age_85ov_P` columns), then rescale so state totals match the 2025 shares in 7b. High confidence in the data; the 2021-to-2025 rescale is a simplification.

### 7b. State and territory shares

Source: ABS. *National, state and territory population, March 2026*, Table 4 (`310104.xlsx`). Read: **data cube**.

| State/territory | ERP 30 June 2025 | Share | ERP 31 March 2026 (latest quarter) | Share |
|---|---|---|---|---|
| NSW | 8,587,369 | 31.11% | 8,670,105 | 31.05% |
| Vic | 7,064,041 | 25.59% | 7,154,221 | 25.62% |
| Qld | 5,670,203 | 20.54% | 5,739,461 | 20.56% |
| WA | 3,044,966 | 11.03% | 3,096,222 | 11.09% |
| SA | 1,901,652 | 6.89% | 1,916,836 | 6.87% |
| Tas | 577,827 | 2.09% | 580,691 | 2.08% |
| ACT | 484,681 | 1.76% | 489,668 | 1.75% |
| NT | 265,978 | 0.96% | 268,899 | 0.96% |
| Australia | 27,601,739 | 100% | 27,921,150 | 100% |

Suggested parameter: use the **30 June 2025** column (mid-point of the target year). High confidence.

Age structure of adults at 30 June 2025 (Table 59, derived): of 21,791,709 residents aged 18+, 18–44 **48.3%**, 45–64 **29.5%**, 65–74 **11.8%**, 75–84 **7.6%**, 85+ **2.8%**; females **50.8%** of adults.

### 7c. Remoteness

Source: ABS. *Regional population, 2024–25*, data cube `32180DS0004_2001-25.xlsx`, Table 3 "Estimated resident population, Remoteness Areas, Australia", released 31 March 2026; 2025 values are preliminary. https://www.abs.gov.au/statistics/people/population/regional-population/latest-release. Read: **data cube**; shares derived.

| Remoteness Area (ASGS Edition 3) | ERP 30 June 2025 | Share |
|---|---|---|
| Major Cities of Australia | 20,143,067 | **72.95%** |
| Inner Regional Australia | 4,802,176 | **17.39%** |
| Outer Regional Australia | 2,156,945 | **7.81%** |
| Remote Australia | 310,127 | **1.12%** |
| Very Remote Australia | 201,339 | **0.73%** |
| Total | 27,613,654 | 100% |

The same table has the split by state. Where GPs work, for comparison (Source A, GP FTE 2025 by Modified Monash category): MM1 metropolitan 72.2%, MM2 9.8%, MM3 7.5%, MM4 4.4%, MM5 5.1%, MM6 0.7%, MM7 0.5%. High confidence.

---

## 8. Names

### 8a. Given names by year of birth

| Candidate | URL | Size | Licence | Columns and coverage | Verdict |
|---|---|---|---|---|---|
| **South Australia — Popular Baby Names** (Attorney-General's Department) | Dataset: https://data.sa.gov.au/data/dataset/popular-baby-names. Main file: `https://data.sa.gov.au/data/dataset/9849aa7f-e316-426e-8ab5-74658a62c7e6/resource/534d13f2-237c-4448-a6a3-93c07b1bb614/download/baby-names-1944-2013.zip` | 970 KB zip; 140 CSV files, 210,939 rows | "Creative Commons Attribution" on data.sa.gov.au (listed as CC BY 3.0 Australia on data.gov.au) | One file per sex per year, 1944–2013: `Given Name, Amount, Position`. **Every registered name down to a count of 1** (1960 girls: 1,472 names). 2014–2017 are separate full-list files; 2018–2025 are top-100 only. | **Best source.** Full frequency distribution per birth year, so rare and non-Anglo given names are present in proportion. Downloaded and opened. |
| NSW — BDM Data, Popular Baby Names 1952 to 2025 (NSW Registry of Births Deaths and Marriages) | `https://data.nsw.gov.au/data/dataset/a677cbe2-91e1-4e45-b771-08830d3d9e41/resource/2adcb228-9101-4c95-a786-b3216539b4a2/download/popular_baby_names_1952_to_2025.csv` | 379 KB, 14,801 rows | "Creative Commons Attribution" (CC BY 3.0 Australia on data.gov.au) | `Rank, Name, Number, Gender, Year`; **top 100 per sex per year**, 1952–2025 | Good check on the SA shape using the largest state; top 100 only. Downloaded and opened. |
| Victoria — Popular Baby Names (Registry of BDM Victoria) | https://discover.data.vic.gov.au/dataset/popular-baby-names (files on bdm.vic.gov.au) | small XLSX per year | CC BY 4.0 | top 100, from 2008 (19 resources) | Too recent for adults. Not opened. |
| Queensland — Top 100 Baby Names (Dept of Justice) | https://www.data.qld.gov.au/dataset/top-100-baby-names | small CSV per year | CC BY 3.0 | top 100; a "1960 to 2005 Top 100 Baby Names" resource is listed on data.gov.au | Not opened. |
| Tasmania — Top Baby Names (Dept of Justice) | data.gov.au, datasets for 2015 and 2016 | small | CC BY 4.0 | top names for single years | Not useful for adults. |

Gaps to state plainly: (1) nothing covers births before 1944, so patients aged about 82 and over in 2025 need the 1944–1950 lists as a stand-in; (2) these are names of babies **born in that state** — the 32% of residents born overseas (8c) are not represented, and their share is higher among working-age adults.

### 8b. Surnames

| Candidate | Licence | How read | Verdict |
|---|---|---|---|
| ABS | — | searched | **Not found.** The ABS publishes no surname frequencies; nothing in the Data API catalogue (1,228 dataflows) or on data.gov.au under "surname". This matches the requester's understanding. |
| Government open-data surname frequency list | — | CKAN searches on data.gov.au, data.nsw, data.sa, data.vic, data.qld | **Not found.** |
| Wikipedia, "List of most common surnames in Oceania" (Australia section; Smith about 115,000) | text CC BY-SA 4.0; underlying 2007 source described only as Australian government records / White Pages | **snippet only** | A short ranked list of Anglo-Celtic names, not a distribution; licence is share-alike. Weak. |
| ASIC — Financial Advisers Dataset | CC BY 3.0 Australia; `https://data.gov.au/data/dataset/f2b7c2c1-f4ef-4ae9-aba5-45c19e4d3038/resource/91d80440-5787-46fc-99de-0c1d93e6cc9f/download/financial_advisers_202611.csv` (55 MB, tab-separated; column `ADV_NAME` plus state and postcode) | header row read | It would give a real, current, multicultural Australian surname frequency, **but** it is a register of named living people from one occupation. Deriving counts is a privacy and bias decision for the maintainer, not a clean source. I do not recommend it without that decision. |
| Queensland State Archives and Museums of History NSW name indexes (migrant ships 1947–1976, rolls) | CC BY 4.0 / CC BY 3.0 | catalogue entries only | Historical and skewed; not a population frequency. |

**Recommendation.** There is no freely licensed Australian surname frequency source. Options, in order: keep a curated list per naming tradition and weight the traditions with 8c; or ask the maintainer whether deriving aggregate counts from an open professional register is acceptable.

### 8c. How common non-Anglo names should be

| Figure | Population and year | Source | How read | Suggested parameter | Confidence and why |
|---|---|---|---|---|---|
| Born overseas: **32.0%** (8.8 million of 27.6 million); born in Australia 18,779,340 (**68.0%**) | ERP 30 June 2025 (preliminary) | ABS. *Australia's population by country of birth, June 2025*, `34090DO001_2025.xlsx`, Table 1.1, released 29 April 2026. https://www.abs.gov.au/statistics/people/population/australias-population-country-birth/latest-release | data cube and full text | — | High. |
| Country of birth, share of total population, 30 June 2025: India **3.52%** (971,020), England **3.52%** (970,950), China **2.65%** (731,540), New Zealand **2.31%** (637,680), Philippines **1.49%** (412,530), Vietnam **1.18%** (326,630), South Africa 0.83%, Nepal 0.77%, Sri Lanka 0.67%, Malaysia 0.67%, Italy 0.55%, Pakistan 0.52%, Indonesia 0.46%, Hong Kong 0.46%, Scotland 0.46%, USA 0.44%, South Korea 0.44%, Thailand 0.42%, Iraq 0.41%, Ireland 0.38%, Germany 0.37%, Lebanon 0.36%, Afghanistan 0.35%, Iran 0.35%, Fiji 0.34% | ERP 30 June 2025 | same; shares derived on 27,601,739 | data cube, derived | Weights for first-generation naming traditions. | High. All ages; adults have a higher overseas-born share than children. |
| Ancestry (multi-response, up to two per person), share of persons: English **33.0%**, Australian **29.9%**, Irish **9.5%**, Scottish **8.6%**, Chinese **5.5%**, Italian **4.4%**, German **4.0%**, Indian **3.1%**, Australian Aboriginal **2.9%**, Greek **1.7%**, Filipino **1.6%**, Dutch **1.5%**, Vietnamese **1.3%**, Lebanese **1.0%**, Polish 0.8%, Nepalese 0.5%; not stated 6.2% | Census 2021, 25,422,788 persons | ABS. *Cultural diversity: Census, 2021* — "Cultural diversity data summary" (`Cultural diversity data summary.xlsx`, Table 4), released 28 June 2022. https://www.abs.gov.au/statistics/people/people-and-communities/cultural-diversity-census/latest-release | data cube; shares derived (top five match the ABS text) | Weights for surname traditions, which persist across generations (for example Italian and Greek ancestry at 4.4% and 1.7% against 0.55% Italy-born). Because people can give two ancestries the shares sum to more than 100%: normalise before use. | High. |
| Languages used at home other than English: Mandarin 2.7%, Arabic 1.4%, Vietnamese 1.3%, Cantonese 1.2%, Punjabi 0.9%; 27.6% born overseas at the 2021 Census | Census 2021 | same release, key statistics | full text | Cross-check. | High. |

**Suggested model (my synthesis).** Draw a naming tradition per patient from normalised ancestry shares, adjusted by age (older cohorts: more English, Irish, Scottish, Italian, Greek, German, Dutch; younger adults: more Chinese, Indian, Filipino, Vietnamese, Nepalese). Then draw surname and given name from the same tradition. For the Anglo-Celtic and "Australian" traditions, draw the given name from the SA list for the patient's birth year. An Anglo-Celtic or "Australian" surname tradition should cover roughly **65–70%** of adults; this figure is a judgement from the ancestry table, not a published statistic.

---

## Weakest figures (need a re-read or a decision)

1. **DVA card counts and their age distribution** — snippet only; dva.gov.au unreachable. Re-read `tpop-june-2025.pdf` or the XLSX from a machine that can reach it.
2. **GPs per practice distribution for 2025** — rests on BEACH 2015–16 (GP-weighted) plus my rescaling. No current published distribution was found.
3. **Pathology market shares** — one analyst article (metric unstated) plus regulator quotes; no figure for how many laboratories a practice uses.
4. **"Not stated" Indigenous status in GP records** — bracketed by Census 2021 (4.9%) and a 2011 study of 16–29-year-olds (44%); nothing current.
5. **Number of practices** — RACGP figures of about 7,000 to 7,132 with no official register behind them.
6. **Surname frequencies** — no freely licensed source exists.
7. **DVA war-code list and the White/Orange identifier type codes** — not read in full.
8. **Indigenous shares for 2025** — 2021 estimates carried forward on my interpolation of the ABS projection range.

## Things learned about reachability (for the session notes)

- `hwd.health.gov.au` is reachable although `health.gov.au` is not, and it carries calendar-year MBS primary-care GP statistics by patient age and gender, GP headcount and FTE. Files sit at `https://hwd.health.gov.au/resources/data/<filename>`; the file names are listed in `https://hwd.health.gov.au/assets/js/hwd/pagecontent-flat.json`.
- `data.api.abs.gov.au` works without a key; Census 2021 tables are dataflows named `C21_Gnn_<geography>`.
- `pc.gov.au` RoGS data tables download from `assets.pc.gov.au`.
- `data.gov.au` hosts the DSS quarterly demographics, which include concession-card holders by age, sex and state.
- `dva.gov.au`, `servicesaustralia.gov.au`, `dss.gov.au`, `accc.gov.au` and `meteor.aihw.gov.au` could not be reached by curl or by the fetch tool.
