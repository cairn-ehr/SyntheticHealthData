# Evidence for a child's immunisations: the dated schedule, coverage and timeliness

Research date: 2026-11-30. Task 5 of the paediatric records work. The schedule table is
`synthetichealthdata/data/immunisation.toml`; the coverage knobs are `[immunisation]` in `children.toml`.

## How to read this file

- **How read** column: `PDF` = I downloaded the document and read its text (pdftotext); `page` = I read the
  web page itself; `archive` = the Wayback Machine copy (web.archive.org) of a page or PDF, read in full;
  `search summary` = I read a web search's summary of the page, not the page; `derived` = my arithmetic on
  figures read from the cited sources.
- **Not found** means no source could be reached, and the value is a marked judgement in the data file.
- A row of the schedule applies to doses **due** in `[from, until)`. Where a change applied by birth cohort (a
  child already on the old course finished it), or a new program began with its first dose (no child is given
  a later dose without the course's first), the boundary is **derived**: the date on which the dose of a child
  whose first dose of the course fell due on the day of the change falls due. Each such date says so in the
  data file.
- Medically at-risk doses are **not** drawn: no child has a condition until pull request 2. Catch-up programs
  for birth cohorts (the 13vPCV supplementary dose of October 2011 to September 2012, the school hepatitis B
  and varicella catch-ups, the meningococcal B catch-ups for children under 2) are not drawn either: they are
  not schedule points. So Aboriginal and Torres Strait Islander children in NT, Qld, SA and WA born from April
  2010 to September 2011 show no pneumococcal booster (the 23vPPV booster had ceased, the 13vPCV booster began
  with October 2012's 12-month doses, and these children's booster was the supplementary 13vPCV dose), and NT
  children born from April 2010 to March 2011 show no Synflorix 18-month dose (it ended in October 2011; they
  too had the supplementary dose). This is deliberate.
- Catch-up schedules are not modelled: a child of the partial kind keeps the schedule's dose numbers, so a
  record may show doses 1 and 3 of a series with the 2nd missed.

## Sources

| Key | Source | How read |
|---|---|---|
| NCIRS-PCV | NCIRS, "Significant events in pneumococcal vaccination practice in Australia", last updated July 2026, https://ncirs.org.au/media/1138 (linked from https://ncirs.org.au/health-professionals/history-immunisation-australia) | PDF |
| NCIRS-MEN | NCIRS, meningococcal history table, August 2026, https://ncirs.org.au/media/1149 | PDF |
| NCIRS-HIB | NCIRS, Hib history table, February 2024, https://ncirs.org.au/media/1100 | PDF |
| NCIRS-DTP | NCIRS, diphtheria, tetanus, pertussis history table, August 2026, https://ncirs.org.au/media/1145 | PDF |
| NCIRS-HEPB | NCIRS, hepatitis B history table, August 2026, https://ncirs.org.au/media/1146 | PDF |
| NCIRS-HEPA | NCIRS, hepatitis A history table, November 2025, https://ncirs.org.au/media/529 (one row's year is cut off at a page break) | PDF |
| NCIRS-MMR | NCIRS, measles, mumps, rubella history table, September 2025, https://ncirs.org.au/media/1148 | PDF |
| NCIRS-VZV | NCIRS, varicella history table, March 2024, https://ncirs.org.au/media/1133 | PDF |
| NCIRS-ROTA | NCIRS, rotavirus history table, March 2024, https://ncirs.org.au/media/1132 | PDF |
| NCIRS-HPV | NCIRS, HPV history table, March 2025, https://ncirs.org.au/media/1130 | PDF |
| NCIRS-FLU | NCIRS, influenza history table, May 2026, https://ncirs.org.au/media/1147 | PDF |
| NCIRS-RSV | NCIRS, RSV history table, May 2026, https://ncirs.org.au/media/1202 | PDF |
| NCIRS-POL | NCIRS, "Immunisation policy and practice" history table, August 2026, https://ncirs.org.au/media/1177 | PDF |
| NIP-2007 | Department of Health and Ageing, NIP Schedule card "valid from 1 July 2007", immunise.health.gov.au (`nip-schedule-card-july07.pdf`), Wayback copy of 2008-07-20 | archive (PDF) |
| NIP-2009 | NIP Schedule web page `Content/nips2`, last modified 5 May 2009, Wayback copy of 2009-05-21 | archive (page) |
| NIP-2012 | NIP Schedule card "as at May 2012" (`nip-schedule-card-May2012.pdf`), Wayback copy of 2012-06-19 | archive (PDF) |
| NIP-2013 | NIP Schedule card "from 1 July 2013" (`nips-oct2013.pdf`), Wayback copy of 2014-01-26 | archive (PDF) |
| NIP-2016 | NIP Schedule card "from February 2016" (`NIP-schedule2016.pdf`), Wayback copy of 2016-02-28 | archive (PDF) |
| NIP-2020 | NIP Schedule "1 July 2020" for all people, and the one for Aboriginal and Torres Strait Islander people, health.gov.au, Wayback copies of 2020-11-26 and 2020-11-29 | archive (PDF) |
| NIP-2023-03, -07, -11 | NIP Schedule PDFs `2023-03`, `2023-07`, `2023-11`, health.gov.au, Wayback copies | archive (PDF) |
| NIP-2024-07, -12 | NIP Schedule PDFs `2024-07`, `2024-12`, Wayback copies | archive (PDF) |
| NIP-2025-02, -09 | NIP Schedule PDFs `2025-02` and `2025-09` ("current from September 2025"), Wayback copies | archive (PDF) |
| NIP-2026 | NIP Schedule "current from 9 October 2026", https://www.health.gov.au/sites/default/files/2026-10/national-immunisation-program-schedule_0.pdf | PDF |
| VIC-TL | Department of Health Victoria, "Vaccine history timeline", https://www.health.vic.gov.au/immunisation/vaccine-history-timeline | page |
| HB-ROTA | Australian Immunisation Handbook, "Rotavirus", https://immunisationhandbook.health.gov.au/contents/vaccine-preventable-diseases/rotavirus ("Table. Upper age limits for dosing of oral rotavirus vaccines"; "Interchangeability of rotavirus vaccines"). The current page; the editions of 2009 and 2017 were not read | page |
| HB-HPV | Australian Immunisation Handbook, "Human papillomavirus (HPV)", https://immunisationhandbook.health.gov.au/contents/vaccine-preventable-diseases/human-papillomavirus-hpv ("Interchangeability of HPV vaccines"). The current page | page |
| HB-PCV | Australian Immunisation Handbook, "Pneumococcal disease", https://immunisationhandbook.health.gov.au/contents/vaccine-preventable-diseases/pneumococcal-disease | page |
| SA-MENB | SA Health, "Health Professionals – Frequently Asked Questions, Meningococcal B Immunisation Program (State funded)", 2025, sahealth.sa.gov.au | PDF |
| QLD-MENB | Queensland Government media statement "Free MenB vaccine for Queensland infants and teens", 1 March 2024, https://statements.qld.gov.au/statements/99821 | page |
| NT-MENB | NT Health, "Free meningococcal B vaccine now available for infants and adolescents", 24 January 2025, https://health.nt.gov.au/news/2025/free-meningococcal-b-vaccine-now-available-for-infants-and-adolescents | search summary |
| TAS-MENB | Tasmanian Department of Health, "Infant meningococcal B (MenB) vaccine program in Tasmania", health.tas.gov.au, and ABC News 2026-07-01 | search summary |
| CDI-HEPA | Communicable Diseases Intelligence report on the hepatitis A program (health.gov.au, cda-cdi4001f) | search summary |
| MVEC-HEPA | Melbourne Vaccine Education Centre, "Hepatitis A", https://mvec.mcri.edu.au/references/hepatitis-a/ | search summary |
| CDI-HIB | CDI vol 32 supplement (June 2008) and vol 34 no 3 (2010), on PRP-OMP (Comvax) use | search summary |
| ATAGI-2018 | ATAGI, clinical advice on the NIP changes from 1 July 2018 (transition for children born July to December 2017), as quoted by health.gov.au and Medicine Today 2019 | search summary |
| ATAGI-FLU | ATAGI advice on seasonal influenza vaccines in 2019, 2020, 2022 and 2023 (health.gov.au PDFs) and the ATAGI statement for 2026 (`2026-03/atagi-statement-on-the-administration-of-seasonal-influenza-vaccines-in-2026.pdf`) | PDF |
| FLU-2025 | Department of Health, "National Immunisation Program – 2025 Influenza Vaccination" advice, and the Immunisation Coalition 2025 influenza guide | search summary |
| COV-2025 | NCIRS, "Annual Immunisation Coverage Report 2025 – Summary", March 2026, https://ncirs.org.au/sites/default/files/2026-03/Annual%20Coverage%20Report%202025%20%E2%80%93%20Summary.pdf | PDF |
| COV-2024 | NCIRS, "Annual Immunisation Coverage Report 2024", October 2025, https://ncirs.org.au/sites/default/files/2025-10/Annual%20Immunisation%20Coverage%20Report%202024.pdf | PDF |
| COV-2021 | NCIRS, "Annual Immunisation Coverage Report 2021", November 2022, https://ncirs.org.au/sites/default/files/2022-12/NCIRS%20Annual%20Immunisation%20Coverage%20Report%202021_FINAL.pdf | PDF |
| DOH-HEPB | Doherty Institute, National Surveillance for Hepatitis B Indicators Report 2024 (January 2026) | search summary |
| BEARD-2016 | Beard FH, Hull BP, Leask J, Dey A, McIntyre PB. Trends and patterns in vaccination objection, Australia, 2002–2013. Med J Aust 2016;204:275. doi:10.5694/mja15.01226 | search summary |

Could not be opened: health.qld.gov.au and mvec.mcri.edu.au (Cloudflare challenge), sahealth.sa.gov.au web
pages (HTTP 403; the provider FAQ PDF opened), the Department's historical coverage page (moved, HTTP 404).
The Wayback Machine went offline during the work; every archive copy listed above was read before it did.

## 1. The schedule, antigen by antigen

### Hepatitis B at birth, and the infant combination vaccine

| Figure | Place and dates | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| Hepatitis B at birth "should be given to all infants as soon as practicable after birth ... must be given within 7 days" | AU, 2007 to 2026 | NIP-2007, NIP-2020, NIP-2026 | archive, PDF | Birth dose, setting hospital | High |
| Birth dose brand H-B-Vax II Paediatric (Vic, schedule of October 2012); Engerix-B Paediatric added as an alternative July 2017 | Vic | VIC-TL; Victorian schedule of October 2012 (search summary) | page | H-B-Vax II to 2017-07; both to 2026-10-09 | Medium: Vic's brand stands for all states before 2017 |
| "H-B-Vax II Paediatric or Engerix B Paediatric" | AU, July 2020 to September 2025 | NIP-2020 to NIP-2025-09 | archive | Both, 0.5 each (a judgement) | High |
| Engerix B Paediatric alone | AU, from 9 October 2026 | NIP-2026 | PDF | Engerix-B alone from 2026-10-09; the exact date of the change: Not found (NSW's July 2026 schedule still names both) | Medium |
| DTPa-hepB-IPV-Hib (Infanrix hexa) used in ACT, NSW, Tas and WA (non-Indigenous) from November 2005; Qld, SA, Vic from March 2008; WA Aboriginal infants from February 2009; NT from October 2009 | AU | NCIRS-HIB, NCIRS-HEPB, NCIRS-DTP | PDF | Hexavalent at 2, 4, 6 months in all states but NT from the first era; NT from 2009-10-01 | High |
| Before then in the NT: PRP-OMP Hib-hepB (Comvax) at 2, 4 and 12 months, with DTPa-IPV at 2, 4, 6 | NT, to October 2009 | NCIRS-HIB, NCIRS-HEPB ("DTPa-IPV vaccine used in other jurisdictions"), CDI-HIB (Comvax) | PDF, search summary | NT rows `dtpa_ipv` and `hib_hepb` to 2009-10-01 (12-month dose to 2010-08-01, derived) | Medium: DTPa-IPV infant brand (Infanrix IPV) Not found, taken from the 4-year dose |
| WA Aboriginal infants on PRP-OMP vaccines to February 2009 | WA | NCIRS-HIB | PDF | Not drawn: shortcut, it touches only doses due before February 2009 | - |
| Vaxelis funded as an alternative to Infanrix hexa, July 2023 | AU | NCIRS-HIB, NCIRS-DTP, VIC-TL, NIP-2023-07 | PDF, page | Both from 2023-07-01, 0.5 each (a judgement) | High |
| Hib booster (PRP-T) at 12 months for children on PRP-T vaccines; Hiberix given from September 2008 (Vic) | AU, 2007 to 2013 | NIP-2007 footnote c; VIC-TL | archive, page | `hib` dose 4 at 12 months to 2013-07-01, Hiberix | Medium: Vic's brand stands for all |
| Hib-MenC (Menitorix) at 12 months from July 2013, replacing Hiberix and NeisVac-C | AU | NCIRS-HIB, NCIRS-MEN, NIP-2013, VIC-TL | PDF, page | `hib_menc` 2013-07-01 to 2018-07-01 | High |
| Monovalent Hib (ActHIB) at 18 months from July 2018; "commenced" as the 18-month dose January 2019 | AU | NCIRS-HIB, VIC-TL, NIP-2020 | PDF, page | `hib` dose 4 at 18 months from 2018-12-31 (derived: the 18-month dose of a child whose 12-month dose fell due from 1 July 2018) | High |

### Pneumococcal

| Figure | Place and dates | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| 7vPCV (Prevenar) for all infants from January 2005, at 2, 4 and 6 months | AU | NCIRS-PCV, NIP-2007 | PDF | `pneumococcal_7`, first era | High |
| 10vPCV (Synflorix) for all NT children at 2, 4, 6 and 18 months from October 2009; replaced by 13vPCV October 2011 | NT | NCIRS-PCV | PDF | `pneumococcal_10`, NT, 2009-10-01 to 2011-10-01 | High |
| 13vPCV (Prevenar 13) replaced 7vPCV at 2, 4, 6 months, July 2011 | AU | NCIRS-PCV, VIC-TL | PDF, page | `pneumococcal_13` from 2011-07-01 (NT 2011-10-01) | High |
| 23vPPV booster at 18–24 months for Aboriginal and Torres Strait Islander children in NT, SA, Qld, WA; ceased October 2011 (NT: replaced by 10vPCV October 2009) | AU | NCIRS-PCV, NIP-2007 ("18-24 months") | PDF | `pneumococcal_23` at 18 months, Indigenous, to 2011-10-01 (NT to 2009-10-01) | High |
| 13vPCV booster at 12–18 months for Aboriginal and Torres Strait Islander children in NT, Qld, SA, WA, from October 2012 ("from 1 October 2012") | AU | NCIRS-PCV, NIP-2012, NIP-2013 | PDF, archive | Dose 4 at 12 months from 2012-10-01 (12 months, the start of the range, a judgement) | High |
| Routine schedule 2+1 (2, 4, 12 months) from July 2018; 3+1 (2, 4, 6, 12) kept for Aboriginal and Torres Strait Islander children in NT, SA, Qld, WA | AU | NCIRS-PCV, VIC-TL | PDF, page | From 2018-07-01 | High |
| Children born July to December 2017 given the 12-month booster even after a 6-month dose | AU | ATAGI-2018 | search summary | A dose 4 at 12 months for doses due 2018-07-01 to 2018-12-30; dose 3 at 12 months from 2018-12-30 (derived) | Medium |
| 23vPPV at 4 years and 5–10 years later for those Aboriginal children, from July 2020 | AU | NCIRS-PCV, NIP-2020 | PDF, archive | 2020-07-01 to 2025-09-01; second dose at 9 years (a judgement within 5–10 years) | High |
| 20vPCV (Prevenar 20) replaced 13vPCV, September 2025; the 4-dose schedule extended to Aboriginal children in all states; 23vPPV in children ceased | AU | NCIRS-PCV, VIC-TL ("1 September 2025"), NIP-2025-09 | PDF, page | `pneumococcal_20` from 2025-09-01 | High |
| Aboriginal children in NT, Qld, WA, SA who completed with 13vPCV: one 20vPCV at 4 years, or 5 years after a 23vPPV dose; Aboriginal children in ACT, NSW, Vic, Tas: 4-dose schedule for those born on or after 1 March 2025 | AU | HB-PCV | page | Dose 5 at 4 years (to 2028-09-01) and at 9 years (to 2030-09-01), derived; ACT/NSW/Vic/Tas 6-month dose from 2025-09-01 | High |

### Rotavirus

| Figure | Place and dates | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| Funded from July 2007: monovalent (2 doses, 2 and 4 months) in ACT, NSW, NT, Tas, WA; pentavalent (3 doses, 2, 4, 6 months) in Qld, SA, Vic | AU | NCIRS-ROTA | PDF | Rotarix and RotaTeq rows by state | High |
| WA changed to pentavalent, May 2009; Qld, SA, Vic and WA to monovalent, July 2017 | AU | NCIRS-ROTA, VIC-TL ("Rotarix ... replacing RotaTeq") | PDF, page | 2009-05-01, 2017-07-01 | High |
| Brands: monovalent Rotarix (2 doses), pentavalent RotaTeq (3 doses) | AU | VIC-TL, NIP-2020 | page | - | High |
| Upper age limits: Rotarix dose 1 "6–14 weeks (before turning 15 weeks of age)", dose 2 "10–24 weeks (before turning 25 weeks of age)"; RotaTeq dose 1 "6–12 weeks (before turning 13 weeks of age)", dose 2 "10–32 weeks", dose 3 "14–32 weeks (before turning 33 weeks of age)" | AU | HB-ROTA | page | `max_days` 104, 174; 90, 230, 230. A course is not continued once a dose is missed | High |
| "Try to use the same brand of vaccine for the entire vaccination course ... However, if an infant received dose 1 or 2 as RotaTeq, give a 3rd dose of either rotavirus vaccine" | AU | HB-ROTA | page | At the 2009 (WA) and 2017 switches a course is finished with the brand it began with: the old brand's doses 2 and 3 run on to 2017-08-31 and 2017-10-31 (WA 2009: Rotarix dose 2 to 2009-07-01), the new brand starts with dose 1 (derived). Same brand throughout is the Handbook's first preference; that 2009 and 2017 guidance said the same is not confirmed (older editions not read) | Medium |

### Measles, mumps, rubella, varicella

| Figure | Place and dates | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| MMR at 12 months and 4 years; varicella at 18 months | AU, 2007 to 2013 | NIP-2007, NIP-2012, NCIRS-VZV | archive, PDF | First era | High |
| MMRV at 18 months from July 2013, replacing varicella; MMR at 4 years "only if MMRV was not given at 18 months" | AU | NCIRS-MMR, NCIRS-VZV, NIP-2013 | PDF, archive | `mmrv` from 2013-07-01; 4-year MMR to 2015-12-31 (derived) | High |
| "MMR vaccine at four years of age ceased", December 2015 | Vic | VIC-TL | page | Agrees with the derived 2015-12-31 | High |
| Brands: Priorix (MMR), Varilrix (varicella) to July 2013; M-M-R II added as an alternative July 2013; Priorix-Tetra for MMRV; ProQuad added July 2015; ProQuad ceased on the NIP July 2023 | Vic | VIC-TL | page | Brand eras | Medium: Vic's brands stand for all before 2014. NIP PDFs to September 2025 still print "or ProQuad"; VIC-TL's dated cessation is taken |
| "M-M-R II or Priorix" to September 2025; Priorix alone from 9 October 2026 | AU | NIP-2020 to NIP-2025-09, NIP-2026 | archive, PDF | Priorix alone from 2026-10-09; the exact date: Not found | Medium |

### Diphtheria, tetanus, pertussis and polio after infancy

| Figure | Place and dates | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| DTPa-IPV at 4 years from November 2005; brand Infanrix IPV; Quadracel added July 2017 | AU, Vic | NCIRS-DTP, VIC-TL, NIP-2020 | PDF, page | `dtpa_ipv` at 4 years | High |
| DTPa booster at 18 months recommended March 2015, funded March 2016; Infanrix or Tripacel | AU | NCIRS-DTP, NIP-2016, VIC-TL | PDF, page | `dtpa` dose 4 from 2016-03-01; the 4-year dose is dose 5 from 2018-08-31 (derived) | High |
| Adolescent dTpa at 11 years (instead of 15–17) from June 2009; year 7 (12–13 years) on the schedules from 2020; Boostrix; "Boostrix or Adacel" from the July 2023 schedule | AU | NCIRS-DTP, NIP-2020, NIP-2023-03 vs NIP-2023-07 | PDF, archive | `dtpa_adolescent` at year 7, school; Adacel from 2023-07-01 | High |

### Meningococcal

| Figure | Place and dates | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| MenC conjugate at 12 months from January 2003; NeisVac-C (Vic) | AU | NCIRS-MEN, VIC-TL | PDF, page | `meningococcal_c` to 2013-07-01 | Medium: Vic's brand stands for all |
| MenACWY (TT conjugate, Nimenrix) at 12 months from July 2018, replacing Hib-MenC | AU | NCIRS-MEN, VIC-TL, NIP-2020 | PDF, page | `meningococcal_acwy` from 2018-07-01 | High |
| MenACWY at 14–16 years through schools from April 2019 (Nimenrix); MenQuadfi from 1 July 2024 | AU | NCIRS-MEN, VIC-TL, NIP-2024-07 | PDF, page | Year 10, school | High |
| MenB (Bexsero) for all Aboriginal and Torres Strait Islander infants from July 2020 at 2, 4 and 12 months (a 6-month dose for those at risk) | AU | NCIRS-MEN, VIC-TL, NIP-2020 | PDF, page | `meningococcal_b`, Indigenous, from 2020-07-01 | High |
| SA program from 1 October 2018: 3 doses Bexsero at 6 weeks, 4 months and 12 months; year 10 from February 2019, 2 doses at least 8 weeks apart | SA | SA-MENB | PDF | SA rows | High |
| Qld: infants and adolescents 15–19 years, full program in place by 1 March 2024, year 10 through the school program | Qld | QLD-MENB; NCIRS-MEN (March 2024, expanded February 2025) | page | Qld rows from 2024-03-01; infant doses at 2, 4, 12 months (a judgement: the NIP schedule points, as SA's program) | Medium |
| NT: infants 6 weeks–12 months and year 9 students from January 2025 | NT | NT-MENB, NCIRS-MEN | search summary, PDF | NT rows from 2025-01-01, year 9 two doses 8 weeks apart | Medium |
| Tas: infants at 6 weeks, 4 months and 12 months from 1 July 2026 | Tas | TAS-MENB, NCIRS-MEN | search summary, PDF | Tas rows from 2026-07-01 | Medium |
| Each infant program starts with dose 1: a child already past the first dose's age when it began is not given a lone later dose (its catch-up is not drawn) | - | derived | derived | Doses 2 and 3 from 61 and 304 days after the start; the NIP's Aboriginal rows run on to the same days where a state program took over | - |
| State MenACWY programs for adolescents 2017–2019 (NSW, Vic, Qld, WA, Tas, ACT) and the NT 12-month MenACWY from December 2017 | AU | NCIRS-MEN | PDF | Not drawn: the brief names only the MenB programs | - |

### Hepatitis A (Aboriginal and Torres Strait Islander children in NT, Qld, SA, WA)

| Figure | Place and dates | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| Two doses from November 2005: NT and WA at 12 and 18 months; Qld and SA at 18 and 24 months | AU | NCIRS-HEPA | PDF | First era | High |
| Qld and SA lowered to 12 and 18 months, July (year cut off in the PDF); "changed in July 2013 so that dose 1 is at 12 months and dose 2 at 18 months in all 4 jurisdictions" | AU | NCIRS-HEPA, CDI-HEPA | PDF, search summary | 2013-07-01, with derived boundaries for children mid-course | Medium |
| Changed to 18 months and 4 years from July 2020 | AU | NCIRS-HEPA, NIP-2020 | PDF, archive | 2020-07-01, derived boundaries 2020-12-31 and 2023-07-02 | High |
| Vaqta Paediatric (2020 to 2026); Havrix Junior is registered only from 2 years, so a 12-month dose must have been Vaqta | AU | NIP-2020, NIP-2026, MVEC-HEPA | archive, search summary | Vaqta Paediatric in every era | Medium for 2005–2020 |

### HPV

| Figure | Place and dates | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| 4vHPV (Gardasil), 3 doses, girls 12–13 from April 2007; boys from February 2013 | AU | NCIRS-HPV | PDF | `hpv` from 2013-02-01 at year 7, 3 doses (0, 2, 6 months) | High |
| 9vHPV (Gardasil 9), 2 doses, from February 2018 | AU | NCIRS-HPV, VIC-TL | PDF, page | 2018-02-01; second dose 6 months later | High |
| A single dose from February 2023 | AU | NCIRS-HPV, VIC-TL | PDF, page | 2023-02-01 | High |
| "HPV vaccine can be used to complete an HPV vaccination schedule that was started with either the 4vHPV or the 2vHPV vaccine, as long as the appropriate minimum intervals and dose numbers are used" | AU | HB-HPV | page | A course begun with Gardasil before February 2018 finishes on its 3-dose schedule with Gardasil 9 (doses due to 2018-04-03 and 2018-08-03, derived); the 2-dose course's 2nd dose from 2018-08-03 (derived) | Medium: the current page; the 2018 edition not read |
| Girls only, 2007 to 2013 | AU | NCIRS-HPV | PDF | Not drawn (the schedule rows carry no sex); touches no child of a cohort dated after 2020 | - |

### Influenza, 6 months to under 5 years

| Figure | Place and dates | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| WA funded all children 6 months to <5 years from April 2008; suspended April 2010 (Fluvax), resumed August 2010 | WA | NCIRS-FLU | PDF | Not drawn before 2019 (below) | High |
| Aboriginal children 6 months to <5 years funded from March 2015; ACT, NSW, Qld, SA, Tas, Vic funded all children from April 2018, NT from 2019; NIP for all children from March 2020 | AU | NCIRS-FLU | PDF | Seasons drawn from 2019 | High |
| 2019 vaccines for children: Fluarix Tetra (from 6 months) and FluQuadri Junior (6–35 months), NIP-funded | AU | ATAGI-FLU 2019, VIC-TL | PDF, page | 2019: Fluarix Tetra (the one for all ages 6 months to 5 years) | Medium |
| 2020: FluQuadri and Vaxigrip Tetra from 6 months | AU | VIC-TL, ATAGI-FLU 2020 | page, PDF | 2020 to 2025: Vaxigrip Tetra and FluQuadri | Medium; 2021–2024 Not found, a judgement |
| 2025: Vaxigrip Tetra, with FluQuadri while Vaxigrip Tetra was delayed | AU | FLU-2025 | search summary | as above | Medium |
| 2026: all trivalent; Vaxigrip the NIP vaccine for 6 months to <5 years | AU | ATAGI-FLU 2026 (Table 1, "#" = NIP) | PDF | 2026: Vaxigrip | High |
| Two doses 4 weeks apart in the first year for children under 9 (from 2015); under 2 from 2026 | AU | NCIRS-FLU, NIP-2026 | PDF | `two_doses_under_days` | High |
| Brands for WA 2008–2018, Aboriginal children 2015–2018 and the states' 2018 programs | - | Not found | - | Seasons before 2019 not drawn | - |
| FluMist (LAIV) funded for eligible children in NSW, Qld, SA, WA in 2026 | AU | NCIRS-FLU, ATAGI-FLU 2026 | PDF | Not drawn: state programs whose eligibility was not read | - |

### RSV

| Figure | Place and dates | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| Maternal RSV vaccine (Abrysvo) on the NIP from February 2025; infant nirsevimab (Beyfortus) only through state programs (Qld and WA from April 2024; all states 2025), for infants whose mother was not vaccinated, seasonal (Vic: births April–September) | AU | NCIRS-RSV, VIC-TL | PDF, page | Not drawn: not an NIP dose, conditional on the mother and the season | High |

## 2. Coverage, timeliness and where doses are given

| Figure | Place and year | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| Fully vaccinated: 90.5% at 12 months, 88.4% at 24 months, 92.5% at 60 months | AU, 2025 | COV-2025 | PDF | `[immunisation.coverage]`, the fitting targets | High |
| The register's definition, quoted: status "is assessed at 12 months of age (for vaccines due at 4 and 6 months), 24 months of age (for vaccines due at 6, 12 and 18 months) and 60 months of age (for vaccines due at 48 months). Only vaccines given on or before a child's first, second or fifth birthday, respectively, are included in coverage calculations. If a child's records indicate receipt of the last dose of a vaccine that required more than one dose to complete the series, it is assumed that earlier vaccines in the sequence were given." Table A2: at 12 months dose 3 DTPa, polio, hepB, Hib, "Dose 2 or 3 13vPCV (due at 4 or 6 months)"; at 24 months dose 4 DTPa, dose 3 polio and hepB, dose 4 Hib, dose 1 meningococcal C-containing vaccine, dose 1 varicella, dose 2 MMR, "Dose 3 or 4 13vPCV (due at 6 or 12 months)"; at 60 months "Dose 4 or 5 DTPa (due at 48 months)" and "Dose 4 polio (due at 48 months)"; Comvax needs dose 2 at 12 months and dose 3 at 24 | AU, 2024 | COV-2024 (Methods, Table A2) | PDF | `register` lists the milestones a row counts at; `fully_immunised` follows the definition | High |
| Rotavirus, hepatitis A, the 4th PCV of Aboriginal children and MenB are "not part of fully vaccinated calculations"; Table A2 counts hepatitis B dose 3, not the birth dose | AU, 2024 | COV-2024 | PDF | Those rows carry no `register` | High |
| On time (within 30 days): DTP dose 2 79.7%, MMR dose 1 64.8% (last quarter of 2025); on time is "before they were more than 5 months of age" and "13 months", over all Medicare-registered children of the cohort | AU, 2025 | COV-2025; definition COV-2024 | PDF | `[immunisation.timeliness]`, fitting targets with the coverage | High |
| "vaccines due at older ages more likely to be received late compared to vaccines due at younger ages" | AU, 2025 | COV-2025 | PDF | `delay_growth`: lateness grows with the age a dose is due | High |
| Influenza, children 6 months to <5 years: 27.6% (2024), 30.3% (2023) | AU | COV-2024 | PDF | `influenza_uptake` 0.276; uptake by single year of age: Not found | High |
| HPV ≥1 dose by 15 years: girls 78.7%, boys 75.6%; adolescent MenACWY by 17 years: girls 73.0%, boys 69.2% | AU, 2025 | COV-2025 | PDF | Context for `school_recorded` | High |
| Vaccinations of children under 7 given in general practice: ACT 68.1%, NSW 89.1%, NT 19.9%, Qld 86.1%, SA 85.0%, Tas 93.7%, Vic 75.9%, WA 76.4%, Australia 82.2%; councils 9.5% (Vic 22.3%), community health 6.1%, Indigenous health services 0.8%, hospitals 1.2% | AU, 2021 | COV-2021 (Figure 17) | PDF | `elsewhere` by state = 1 − the GP share | High (2021 the latest by state found) |
| Timely hepatitis B birth dose 91.9% | NSW, 2023 | DOH-HEPB | search summary | `birth_dose` 0.919; a national figure: Not found | Medium |
| Children affected by registered vaccination objection 2.0%, registered or presumed 3.3% | AU, 2013 | BEARD-2016 | search summary | `none` 0.033, `declined_of_none` 0.6 | Medium: before No Jab, No Pay |
| From 2016 "objection on non-medical grounds is no longer a valid exemption"; No Jab, No Pay | AU | NCIRS-POL; COV-2024 | PDF | Objection is not on the register now; a GP record shows either nothing or a note that the parents declined | High |
| Share of school-program doses that reach a child's GP record | Not found | - | - | `school_recorded`, a knob | - |
| When in the school year a school-program dose is given | Not found | - | - | `school_spread_days` 90, a judgement: a school dose is given within 90 days of the age it is due, not delayed by the child's lateness | - |

## 3. What the brief expected, against the sources

| Expectation | Sources say | Corrected? |
|---|---|---|
| 7-valent pneumococcal to mid-2011, 13-valent from then | July 2011 (NT: 10-valent Synflorix October 2009 to October 2011) | Confirmed; NT added |
| 20-valent from 1 September 2025 | Confirmed (VIC-TL "1 September 2025") | - |
| MMRV at 18 months from July 2013 | Confirmed | - |
| MenACWY at 12 months from July 2018, with the third pneumococcal dose moved to 12 months | Confirmed | - |
| MenB for Aboriginal and Torres Strait Islander infants from July 2020 | Confirmed | - |
| One HPV dose from February 2023 | Confirmed | - |
| Infant RSV immunisation from 2025 | Not an NIP dose: maternal vaccine on the NIP from February 2025; infant nirsevimab state-funded (from 2024 in Qld and WA), seasonal and only for infants whose mother was not vaccinated | Corrected: not drawn |
| Rotavirus brand before 2017 differs by state | Confirmed, and WA changed in May 2009 | Detail added |
| Hepatitis A and the extra pneumococcal dose for Aboriginal children in Qld, NT, SA, WA | Confirmed; since September 2025 the extra pneumococcal dose is for Aboriginal children in all states | Detail added |
