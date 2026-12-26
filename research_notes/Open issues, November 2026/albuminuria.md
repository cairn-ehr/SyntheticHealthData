# Albuminuria with a normal eGFR (issue 134)

Research of 2026-12-24 for chronic kidney disease stages 1 and 2: how common a raised urine albumin/creatinine ratio
(uACR) is, whether it lasts, who is tested, and what general practice does with a raised one. The design is
`docs/superpowers/specs/2026-12-24-albuminuria-design.md`. What the guidelines say is in
`adult_onsets_ckd_guidelines.md`, the remote surveys in `remote_practice.md` (2a), and the new cases of albuminuria a
year by age in `record_gaps.md`.

How each figure was read: [F] full text or data cube, [A] abstract only, [C] calculated here from the figures named. The
papers were found and read through PubMed.

## 1. How common a raised ratio is

**National Health Measures Survey 2022–24** (ABS, *National Health Measures Survey*, data cubes; CC BY 4.0) [F]. The
live site was down on the day: the page and the cubes were read from the Internet Archive's copy of 31 March 2025. One
spot urine; raised is 2.5 mg/mmol or more in men and 3.5 or more in women.

| Adults, % | Men | Women | All |
|---|---:|---:|---:|
| Albuminuria | 12.1 | 9.6 | 10.8 (±1.1) |
| of it micro / macro | 10.6 / 1.5 | 9.0 / 0.5 | 9.7 / 1.1 |
| Stage 1 (eGFR 90 or more, albuminuria) | 5.3 | 4.9 | 5.1 (±0.9) |
| Stage 2 (eGFR 60 to 89, albuminuria) | 4.3 | 3.4 | 3.9 (±0.7) |

| Albuminuria by age, % | 18–24 | 25–34 | 35–44 | 45–54 | 55–64 | 65–74 | 75+ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Men | 5.4 | 6.1 | 8.8 | 8.3 | 12.8 | 19.5 | 34.4 |
| Women | 5.3 | 5.8 | 10.3 | 8.2 | 9.2 | 11.9 | 21.6 |

The ABS marks 18–24 as unreliable. Other groups: known diabetes 36.8%; diabetes known or by fasting glucose 40.4%,
without it 8.4%; measured blood pressure of 140/90 or more 16.5%, below it 9.2%; obese 14.9%, normal weight 7.5%; eGFR
below 60 36.7%, 60 or more 9.4%. Of those with albuminuria 18.0% have an eGFR below 60.

**High blood pressure without diabetes: about 13%** [C]. The 16.5% above counts people with diabetes. With 11% of those
with high blood pressure having diabetes (the cohort's share), and 40.4% of these raised: (16.5 − 0.11 × 40.4) / 0.89 =
13.5. No published figure for the group was found. High blood pressure is measured here, not on a problem list.

**Remote Aboriginal and Torres Strait Islander adults** (NATSIHMS 2022–24, `remote_practice.md`) [F]: 30.5% remote
against 16.5% nationally; stage 1 17.2%, stage 2 9.5%. National by age: 8.5% at 18–34, 19.3% at 35–54, 27.0% at 55 and
over. Only 13.0% of those with a sign of kidney disease said they had it.

**With type 2 diabetes in Aboriginal health services**: 69 of 140 people tested had a raised ratio (the paper's "50%");
the median of all tested was 3.8 mg/mmol (1.1 to 20.0). Two rural services, 2020 to 2021 (Hayes 2025,
[doi:10.1016/j.hlc.2025.06.1019](https://doi.org/10.1016/j.hlc.2025.06.1019)) [A].

## 2. Whether it lasts

| Again raised, of those raised once | Share | Source |
|---|---|---|
| First-morning urine within 10 days of a raised spot urine | 43.5% (35.8–51.2) | Saydah 2013, NHANES 2009–10, [doi:10.1373/clinchem.2012.195644](https://doi.org/10.1373/clinchem.2012.195644) [F] |
| the same, with diabetes / without | 56.3% / 38.9% | the same |
| the same, with hypertension / without | 51.5% / 29.5% | the same |
| the same, eGFR 90 or more / 60 to 89 / 30 to 59 | 35.0% / 41.7% / 56.9% | the same |
| Two spot urines, NHANES III | about 63% | cited by Saydah 2013 |

A first-morning ratio is lower than a spot one, so the first figures are the lower bound for a GP's repeat on a spot
urine. Within one person a spot ratio varies by 29.7% (Waikar 2018,
[doi:10.1053/j.ajkd.2018.04.023](https://doi.org/10.1053/j.ajkd.2018.04.023)) [A]; the generator uses 0.35.

## 3. The first raised ratio in Australian general practice

Li 2025, MedicineInsight, 392 practices, 2012 to 2020, 114,889 adults with a first raised uACR
([doi:10.1136/bmjopen-2024-096730](https://doi.org/10.1136/bmjopen-2024-096730)) [F]:

- **Repeated within 6 months: 30.3%** (25.5% in 2012, 32.8% in 2020; diabetes 32%); within 18 months 58.5%. The median
  of those repeated within a year is 132 days (50 to 220).
- **How high**: median 6.2 mg/mmol (4 to 13.8); 86.8% moderately, 13.2% severely raised.
- **Who**: mean age 64.2, 43.8% women; type 2 diabetes 40.7%, type 1 3.8%, hypertension 57.5%.

The 30.3% was already in `adult_onsets_ckd.md`, section 2. The part built on 2026-12-24 for adults who had
post-streptococcal glomerulonephritis as a child said that no figure was found and used 0.55, the share for a low eGFR.

**On record.** Of patients whose results meet the rule for kidney disease, 23.2% have it recorded (Kitsos 2019,
[doi:10.1177/2150132719833298](https://doi.org/10.1177/2150132719833298)) [F], 29.4% with diabetes (Bezabhe 2020, in
`adult_onsets_ckd.md`). Kitsos counts every stage and Bezabhe stages 3 to 5: neither gives stages 1 and 2 alone, and
Kitsos found 16% recorded at stage 3a against 33% at 3b. Of 140,780 patients who met the rule, 13.9% of the 130,781 with
an eGFR at the start had one of 60 or more (Wallace 2025,
[doi:10.1016/j.lanwpc.2025.101541](https://doi.org/10.1016/j.lanwpc.2025.101541)) [F]; the mean age of these was 63.7,
of all 74.3.

## 4. Who is tested

| A uACR | Share | Source |
|---|---|---|
| Type 2 diabetes, within 12 months | 56% (65% after a program) | Jones 2023, 8 Victorian practices, 37,946 adults, [doi:10.1177/20552076231194948](https://doi.org/10.1177/20552076231194948) [F] |
| Type 2 diabetes, one year | 52.9% | cited by Li 2025 |
| Type 2 diabetes, two rural Aboriginal health services | 51% | Hayes 2025 [A] |
| At risk of kidney disease: eGFR, uACR and blood pressure all done in time | 19% (3,630 of 18,698) | Jones 2023 [F] |
| the same, without type 2 diabetes | about 13% [C] | (3,630 − 1,508) / (18,698 − 2,715) |
| Hypertension without diabetes, within 2 years, 20 health systems abroad | 4.1% (1.3 to 20.7) | Shin 2021, 2.1 million people, [doi:10.1161/HYPERTENSIONAHA.121.17323](https://doi.org/10.1161/HYPERTENSIONAHA.121.17323) [F] |

- "At risk" in Jones 2023 is no coded kidney disease and any of: hypertension coded or a blood pressure above 140/90,
  diabetes coded or by glucose or HbA1c, obesity, smoking, ischaemic vascular disease, or an Aboriginal or Torres Strait
  Islander person over 30. "In time" is one year with hypertension or diabetes, else two. The 13% takes every uACR done
  in type 2 diabetes to be part of a full check, so it is a little low. The 2,715 with type 2 diabetes also count
  people with coded kidney disease, whom the 18,698 leave out. It is not for hypertension alone.
- Shin 2021 also found testing unrelated to the patient's risk, and that those tested once are tested again far more
  often than others are tested at all. Of those tested with hypertension 21.8% had 3.4 mg/mmol or more: the median
  of the cohorts (5.6% to 43.4%).
- **Remote.** A health check in the last 24 months: 42.8% of regular clients from age 15 in Very Remote services, 53.0%
  from 55; a Medicare health check within a year: 25.5% (`remote_practice.md`) [F]. 42.8% in two years is 24% a year,
  and 53.0% is 31% [C], if each year is independent. That a check includes a uACR is an assumption: Kidney Health
  Australia and the Kimberley's guideline ask for it in every adult.

## 5. The remote figures, checked at their sources (2026-12-25)

Before step K2 was built a research agent read each of ruling 6's figures again where it is published. All agree with
what is above and in `remote_practice.md`.

| Figure | Where it is printed | Read |
|---|---|---|
| Albuminuria 30.5% remote (±4.7), 14.0% non-remote, 16.5% all | NATSIHMS 2022–24, Table 5.3 and 5.4, "Presence of albuminuria" | [F] |
| 8.5%, 19.3% and 27.0% at 18–34, 35–54 and 55 and over | the same, Table 3.3 (±4.1, 6.1 and 7.6) | [F] |
| Raised is 2.5 mg/mmol or more in men, 3.5 in women, on one spot urine | the survey's release page and its page on kidney disease biomarkers | [F] |
| 69 of 140 with a raised ratio; a ratio on file for 51%; median 3.8 (1.1–20.0) | Hayes 2025, PubMed abstract (PMID 40885604) | [A] |
| A health check in 24 months: 42.8% from 15 and 53.0% from 55, Very Remote (Remote 44.3% and 52.8%) | AIHW HPF, Table D3.04.25, June 2025 | [F] |
| Medicare health checks 2023–24: Remote 30.9%, Very remote 25.5%, both 27.6% | AIHW HPF, Table D3.04.4 | [F] |

- The ABS site was offline (until 4 January 2027): its data cubes and pages were read from the Internet Archive's copies
  of May 2025 and of September to November 2026. To read again when it is back. 92.5% of the survey's adults had a
  urine analysed (Table 5.3, note e).
- Hayes 2025 is confirmed from its abstract only. The publisher's page sits behind a check for robots; the paper is
  CC BY, so a person can open it. The abstract gives neither the cut-off for "clinically significant albuminuria" nor
  the state. The cohort is 274 Aboriginal adults with type 2 diabetes who regularly attended two rural Aboriginal
  Community Controlled Health Organisations, January 2020 to January 2021.
- **Found on the way: how often a ratio is recorded in diabetes** [F]. Of the regular clients aged 18 and over with
  type 2 diabetes of First Nations primary health care organisations, June 2025, an ACR was recorded in the 12 months
  before for 53.5% in Remote and 54.2% in Very Remote services (51.3% of all; with an eGFR too 51.2%, 50.9% and 47.8%; AIHW,
  national Key Performance Indicators, PI18, Table S3.92; 10,262 and 13,571 clients). By age (Table S3.94, both tests):
  43.6% at 18–34 to 51.0% from 65. In a remote community the cohort has used this since 2026-12-26 (section 6); in a
  city everyone with diabetes has a ratio every year (the design's non-goals).
  The indicator counts only clients with diabetes or cardiovascular disease: there is no figure for all clients, so
  that a health check has a ratio stays an assumption.

## 6. Kidney disease the clinic knows of in a remote community (2026-12-26)

Asked by the maintainer of step K2's calls: "Research the rate of kidney disease in remote adults a bit more and make
the figures match accordingly", and of the share known when a history begins, "please research actual figures, I'd
estimate them much higher". A research agent searched; the three figures that became parameters were then read again
at their sources by the session ([F]). The rest is as the agent read it ([F] or [A] by its account, [S] through a
summariser or a second source), not read again.

| Figure | Who | Source | Read |
|---|---|---|---|
| Kidney disease in 26.7% (20.1% at 18 to 49, 46.4% from 50): 5,000 coded ("observed"), 7,823 estimated unknown, 12,823 in all; by age 2,772 of 7,188 and 2,228 of 5,635 | Aboriginal adults of the Northern Territory, 2015 to 2019; coded in the government clinics' system (PCIS), hospital, aged care or death records; capture-recapture | NT Health, Health Statistics and Informatics, *Prevalence of chronic diseases in the Northern Territory, 2019*, fact sheet, December 2022, Table 5 (Internet Archive's copy of 15 June 2025) | [F] |
| 39% of those with it coded, the same under and over 50; coded in 10.4% of adults (7.8%, 18.3%) | the same | | [C] |
| Diabetes in 22.7%: 7,558 coded of 10,882 (69%) | the same | the same, Table 2 | [F] |
| A coded diagnosis (ICD or ICPC) in 72% (66 to 78) of those a clinician finds to have kidney disease on reading the record; by stage 29%, 30%, 70%, 15%, 30% and 21% from 1 to 5, which is how often the code names that stage, not how often there is a code (read again for section 7) | Territory Kidney Care (6 hospitals, over 60 primary care services), a stratified sample of 288 of 48,569, five of its six strata chosen for kidney disease or its companions (Table 3) | Chen et al., *BMC Nephrol* 2022;23:320, doi:10.1186/s12882-022-02947-9, Table 5 (PMC9502610) | [F] |
| 16,089 with kidney disease and 12,292 at risk; diabetes in 49.3% of those with it; screening of people with diabetes "consistently sitting around 50%" | Territory Kidney Care, 2016 to 2020 | *Comparative Analysis of Chronic Kidney Disease Management and Digital Health Across Australia*, CKD Consortium Final Report, Menzies School of Health Research, February 2025, section 3.1.1 | [F] |
| At least one uACR on file for 40% of 48,569 | Territory Kidney Care, February 2021 | Chen 2022 | [F] agent |
| An eGFR or uACR in 24 months for 510 of 595 (86%); 48% of those 595 mild or worse | Katherine West Health Board, resident Aboriginal clients from 31, 2017–18 (the Territory's indicator 1.14) | its Annual Report 2017–18 | [F] agent |
| "around 60%" of Aboriginal clients over 30 screened in two years | Northern Territory, 2021 | NT PHN Needs Assessment 2024–2027 | [S] |
| A dipstick in 24 months for 40% (2005–09) and 47% (2012–14; Territory 64.5%, Queensland 34.5%) of well adults; an ACR or a plan after 25% and 61% of those with protein | Aboriginal health centres, most of them remote | Bailie et al., *BMC Health Serv Res* 2011;11:139; Bailie et al., *Front Public Health* 2016;4:34 | [F] agent |
| An ACR in 12 months for 64% (Torres Strait), 83% (Cape York) and 61% (Territory) of those on diabetes registers, 2002–03; 45% rising to 81% in Derby, 1999 to 2009 | remote clinics | McDermott et al., *Med J Aust* 2004;180:512; Marley et al., *Med J Aust* 2012;197:404 | [S] |
| Renal disease recorded for 14% of those over 15 | Fitzroy Valley, the clinics' conditions field, 2011 | Davis et al., *Rural Remote Health* 2015;15:2804 | [F], section 7 |
| Told they have kidney disease: 3.7% remote, 1.7% non-remote | NATSIHS 2022–23 | AIHW HPF measure 1.10 | [S] |
| A recorded diagnosis for 23.2% and 28.1% of those whose pathology shows it | Australian general practice | Kitsos 2019 (above); Petzke et al., *BMC Nephrol* 2025;26:405 | [F] agent |

**What it supports.** A coded diagnosis sits on about one remote Aboriginal adult in ten, and two to three times as
many have the disease. How much is known depends on what is asked: 39% of everyone who has it, tested or not; 72% of
those whose record holds the evidence; 23% to 28% in general practice, the city's 0.25. People with diabetes are tested
most (a ratio in half of them a year), and their diabetes is coded far more often than kidney disease is.

**What was made of it** (the design's "As built: K2", calls 5, 9 and 10): a ratio in a year with diabetes at 0.54, and
0.6 of those with diabetes and 0.2 of the others known at the start, which give the 39% over the Territory's mix (0.49 ×
0.6 + 0.51 × 0.2) and are 0.72 of 0.83 and 0.28. What the cohort then has, and why it still records two to three times
the Territory's share of adults, is section 7.

**Not found:** pathology against coded diagnosis in one remote clinic's own population; the share of remote adults
without diabetes who ever had an ACR; a regional audit of the Kimberley; the nKPI's results by stage and remoteness
(PI19, in data tables not opened). Hoy 2010, Zhao 2008 and Brown 2025 could not be opened.

## 7. What a remote clinic's own record holds (2026-12-26)

Asked by the maintainer of what still did not match (issue 152): "more background research is needed to resolve the
still not matching issues. I cannot answer those from personal experience alone, we need more statistics". Two research
agents searched. Read again at the source by the session ([F]): Davis 2015 (text, Figures 3 and 4), Gador-Whyte 2014,
Chen 2022 (Tables 3, 5 and 6), the method of the NT Health fact sheet, AIHW's Table D1.10.22, Kitsos 2019 and Kim 2018
by stage, and Li 2025. The rest is as the agents read it: [F] agent at the full text or table, [A] from the abstract.

**The cohort, like for like.** A cohort redraws four adults in five until they have a chronic condition
(`--chronic-share`), and the Territory's figures count every resident. Aboriginal and Torres Strait Islander adults of
12,000 drawn for Aurukun, seed 4 (Fitzroy Crossing, seed 9, is within about a point for all adults, within four in any
age band, and gains two more per 1,000 a year), on the first and the last day:

| | A default cohort | The residents (`--chronic-share 0`) | Published |
|---|---:|---:|---|
| Have kidney disease (usual eGFR under 60 or usual ratio of 3 or more) | 35% | 26% | 26.7% (NT Health 2022); a sign of it in 32.4% of remote adults (NATSIHMS 2022-24) |
| The same at 18 to 49, and from 50 | 26%, 48% | 17%, 45% | 20.1%, 46.4% (NT Health 2022) |
| A usual eGFR under 60 | 10% | 7% | 7.0% of remote adults (NATSIHMS 2022-24, the source of the rate) |
| Diabetes on record | 40%, 46% | 27%, 31% (from 20: 29%, 32%) | 28.6% from 20 (Hare 2022, the source of the rate); 29.2% from 15 (White 2024); 17% from 15 (Davis 2015) |
| Kidney disease on record | 20%, 29% | 14%, 21% | 14% from 15; at the residents' ages 17% and 19% (Davis 2015); 29% (Gador-Whyte 2014); 10% (NT Health 2022) |
| The same at 18 to 24, 25 to 39, 40 to 54 and from 55 (ages on the last day), first day | 6%, 11%, 23%, 31% | 3%, 6%, 19%, 29% | 2%, 8%, 24.5%, 42.5% (Davis 2015, from 15) |
| The same on the last day | 10%, 18%, 32%, 43% | 6%, 11%, 27%, 41% | |
| Newly on record a year, per 1,000 adults | 30 | 24 | about 16 per 1,000 aged 15 and over (Davis 2015) |

| Figure | Who | Source | Read |
|---|---|---|---|
| Renal disease on record for 14% of those over 15 and diabetes for 17%; from 55, kidney disease 42%, diabetes 43%, high blood pressure 39%. By age, read off Figure 3 to about a point: kidney disease 2%, 8%, 24.5% and 42.5% at 15 to 24, 25 to 39, 40 to 54 and from 55; diabetes 1.5%, 10.5%, 31% and 43% | 3,495 Aboriginal residents of the 22 communities of the Fitzroy Valley on the list of current patients (33% under 15, 53% aged 15 to 49, 13% from 50), every provider of the valley on one system, to June 2011: the conditions field, which matched the paper file in all 50 records looked at | Davis, Reeve and Humphreys, *Rural Remote Health* 2015;15:2804 | [F] |
| Kidney disease first recorded for 29, 47 and 38 people in 2008, 2009 and 2010, and diabetes for 27, 26 and 41, read off Figure 4: "relatively steady numbers from 2008 onwards"; the peak of 2006 and 2007 is the uptake of the system | the same | the same | [F] |
| 86 of 297 adults (29%) had kidney disease at stages 1 to 5, 31 (10%) at stages 3 to 5; 74 (25%) had diabetes and 45 both: 61% of those with diabetes, 18% of the others | one remote community of Central Australia (542 people), 2010 to 2011: the clinic's record, "which represents not only patients presenting for diabetes and CKD management but also those identified in community screening" | Gador-Whyte et al., *Med J Aust* 2014;200(11) | [F] |
| Diabetes in 3,414 of 11,939 adults from 20 (28.6%): 39.5% in Central Australia, 24.2% in the Top End | Aboriginal residents on the lists of 51 of the Territory's 84 remote health services (NT Health's), 2018/19 | Hare et al., *BMJ Open* 2022;12:e059716 | [F] agent |
| Diabetes in 515 of 1,763 (29.2%; 25.2% to 34.8% by community) | regular attenders from 15 of five very remote Kimberley communities, 2021 | White et al., *J Aust Indigenous HealthInfoNet* 2024;5(1):4 | [F] agent |
| Of those with type 2 diabetes and a test in 12 months: a raised ratio in 2,800 of 4,396 (63.7%, Remote) and 4,472 of 6,666 (67.1%, Very Remote); an eGFR under 60 in 1,116 of 5,066 (22.0%) and 1,343 of 6,228 (21.6%). About half had the test | regular clients of services funded by the Commonwealth, December 2020 | AIHW, nKPI, tables of September 2021 (S3.129, S3.121) | [F] agent |
| The four collections linked are NT Health's own: its clinics' system (PCIS), hospital admissions, aged care and disability, and deaths. "Observed" is a code in any of them; the rest is estimated | Aboriginal adults of the whole Territory, towns included | NT Health fact sheet, December 2022 (section 6) | [F] |
| The rows by stage of Table 5 (29%, 30%, 70%, 15%, 30%, 21%) are how often the code names the stage the clinician found. Five of the six strata of the 288 were chosen for kidney disease, other coded conditions or their medicines, so its 72% is not a share of a clinic's patients | Territory Kidney Care | Chen 2022 (section 6), Tables 3 and 5 | [F] |
| A term for kidney disease in the record of 16% at stage 3a, 33% at 3b, 52% at 4 and 65% at 5; 23.2% of 61,102 over all | Australian general practice (MedicineInsight), two results 90 days apart | Kitsos 2019 (above) | [F] |
| A code for 60.8% at stage 3a, 82.5% at 3b, 89.7% at 4 and 90.3% at 5; 70% of 256,433. Of those not coded and still below 60 at a second round of the audit a median of 8 months on, 8.7% to 16.9% by stage were then coded | 1,039 practices of England and Wales, 2015 to 2016, where the code is paid for | Kim et al., *Nephrol Dial Transplant* 2018;33:1373, Tables 1 and 3 | [F]; the second round [F] agent |
| Say they have kidney disease: 1.1% of those measured at stage 1, 9.4% at stage 2, 20.4% at 3a, 68.7% at 3b and 70.3% at 4 to 5; 13.0% of all with a sign of it (every share by stage with a high margin of error) | First Nations adults of Australia, NATSIHMS 2022-24, one sample | AIHW, Health Performance Framework measure 1.10, Table D1.10.22 (March 2026) | [F] |
| Recognised (a code or a referral): 19% of those who meet the rule by the ratio alone, 44% by the eGFR, 67% by both | 92,900 veterans with diabetes or high blood pressure, United States | Bansal et al., *Kidney360* 2020;1:904 | [A] |
| Documented by the clinician: 11 of 1,038 at stage 1 and 79 of 1,602 at stage 2, on one visit's results | adults with type 2 diabetes, 466 practices, United States | Szczech et al., *PLoS One* 2014;9:e110535 | [F] agent |
| A repeat ratio within 6 months of a first raised one for 30.3% of 114,889, and for 58.5% by 18 months (step K1's `repeated`) | Australian general practice, 2012 to 2020 | Li 2025 (above) | [F] |
| A code for kidney disease at 1.06 per 100 a year where the eGFR shows 1.98; a median of 9.8 months from the second low eGFR to the code | 32,276 with type 2 diabetes, 60 English practices | Sisk et al., *BJGP Open* 2024;8(1) | [F] agent |
| 185 of 254 (73%) had or developed proteinuria or kidney disease (two ratios above 3.6, a creatinine or eGFR, or a care plan for it) | type 2 diabetes, Derby Aboriginal Health Service, 1999 to 2009 | Marley et al., *Med J Aust* 2012;197:404 | [F] agent |
| Clinic registers and hospital records each "generally around 20-60%" complete; renal disease above 50% from 50 | remote Aboriginal communities of the Territory, about 2005 | Zhao et al., *Aust N Z J Public Health* 2008;32:307 | [A] |

**What it supports.**

1. **Much of the gap is the cohort's design**: all of it in who has kidney disease (35%, and 26% as residents, against
   the Territory's 26.7%), and in what is on record, against the Territory's 10%, about three fifths on the first day
   (20%, and 14% as residents) and two fifths on the last (29%, and 21%). As residents diabetes is on record for 29% to
   32% from 20, as in Hare (28.6%), from whom the rate is taken.
2. **The Territory's 10% is not what a clinic's record holds.** It is a code in NT Health's own four collections, over
   every Aboriginal adult of the Territory. Two records of remote communities themselves are published. The Fitzroy
   Valley's, shared by its 22 communities, had kidney disease nearly as often as diabetes (14% and 17% from 15; as often
   from 55): at the residents' ages that is 17% of adults on the first day and 19% on the last (the session's arithmetic
   on Figure 3), where the residents of the cohort have 14% and 21%. That of a Central Australian community, with
   screening, had 29%.
3. **A cohort's share must rise through a history.** Its adults are all alive on the last day and nobody joins, so
   what is newly recorded only adds. Fitzroy Valley's record gained about 38 a year among some 2,340 aged 15 and over
   (67% of 3,495), 16 per 1,000; the residents of the cohort gain 24 per 1,000 adults, who are older (31% from 50,
   where the valley had 20% of those from 15). Its diabetes gained 13 per 1,000, the cohort's 11.
4. **What differs is which kidney disease is on record.** Every usual eGFR under 60 when the history begins is, where
   general practice has a term for 16% at stage 3a to 65% at stage 5, and a fifth to seven in ten First Nations adults
   say they have it. Over the remote community's stages Kitsos's shares come to a third. This is the cohort's design
   everywhere (`adult_onsets_ckd.md`, finding 4), not the remote practice's.
5. **For a raised ratio alone the sources disagree.** Practices and veterans in the United States and the national
   survey have it recorded or known rarely (1% to 19%; no figure of Australian general practice was found); the remote
   communities' records hold kidney disease nearly as often as diabetes, or more often. The cohort's residents have 38%
   of it on record on the first day and 71% on the last, a default cohort's adults 41% and 73%.

**Not found:** a remote clinic's coded diagnoses against its own pathology, by stage or for the ratio alone; how
often a remote clinic repeats a first raised ratio; a remote clinic's recorded kidney disease at two dates; the
Territory's indicators by year (its sites refused); anything for Cape York or the Torres Strait later than 2003.
Hoy 2010 and Zhao 2008 could not be opened in full.

**Ruled** (2026-12-26, of points 4 and 5): "leave both as they are for the remote practice". Point 4 for the whole
cohort is not ruled (issue 152).

## Not found

- An Australian share of people with hypertension who have a uACR.
- Stages 1 and 2 by age, albuminuria by self-reported hypertension, or by remoteness and age together.
- How often stages 1 and 2 alone are recorded in general practice.
- How often red cells are found in the urine of adults outside a remote community with a raised ratio.
