# Kidney cause by age and sex: research notes

Research note, 20 December 2026, for issue 120, part A (the cause of known kidney disease), after the maintainer
judged the drawn examples: "median age seems wrong (too old) - please research and adjust. Lupus nephritis should
follow published age distribution too". By a research agent of a Claude Code session: web research only. Every
figure below was written as it was read from the source named beside it. "How read" says whether it was full text,
an abstract only, or a chart read by eye. Interpretation is kept in sections marked "My reading" and is not a
transcribed figure. What the session made of it, and built, is in
`docs/superpowers/specs/2026-12-19-kidney-cause-design.md` ("As built: the cause by age and sex").

**Added by the session, the same day.** The four tables that became parameters were read again at their source by
the session itself: Wang 2024 Tables S2 and S3 (the supplementary DOCX files), O'Shaughnessy 2015 Table 1 and
Wilson 2019 Table 1 (the articles' pages at PubMed Central). All agree with the transcriptions below. Mahmood
2017's Figure 1, which the agent did not read, was then measured: see "Mahmood 2017, Figure 1, measured" at the
end of this note.

## Sources already on disk from earlier sessions (not re-derived, read again for age)

### ANZDATA 49th Annual Report (2026, data to 2025), Chapter 1, Table 1.5 and text

Source: ANZDATA Registry, 49th Report, Chapter 1 "Incidence of kidney failure with replacement therapy", 2026.
Read from the chapter PDF text saved earlier (`txt/ch1_49.txt`). How read: full text (PDF text layer).

- **Chapter 1 has no table of primary kidney disease by age.** The table workbook for chapter 1 (`c01_49.xlsx`, and
  the 47th report's workbook) holds sheets 1.1 to 1.13 only: incidence by modality, by state, in older patients, age
  and sex of new patients, late referral, BMI, comorbidities, primary disease (1.11), GN subtype (1.12),
  miscellaneous (1.13). None crosses cause with age.
- Table 1.5, "Age and Sex/Gender of New Patients, 2025" (all causes together), verbatim:

| Country | Sex | 0-4 | 5-14 | 15-24 | 25-34 | 35-44 | 45-54 | 55-64 | 65-74 | 75-84 | 85+ | Total | Mean | Median |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Australia | F | 6 | 7 | 32 | 83 | 136 | 211 | 290 | 309 | 211 | 16 | 1301 | 58.4 | 61 |
| Australia | M | 5 | 14 | 41 | 86 | 181 | 338 | 407 | 528 | 426 | 47 | 2073 | 60.9 | 64 |
| New Zealand | F | 0 | 3 | 12 | 32 | 46 | 59 | 77 | 58 | 42 | 0 | 329 | 54.3 | 56 |
| New Zealand | M | 5 | 3 | 8 | 14 | 50 | 79 | 91 | 126 | 53 | 2 | 431 | 58.2 | 61 |

- Text: "almost two-thirds of people commencing KRT for kidney failure in Australia are male (Table 1.5)". "The
  highest age-specific rate of KRT initiation in Australia is among those 75-84 years of age (Figure 1.3.1)."

## Question 2: age and sex at start of kidney replacement, by cause

### Membranous nephropathy, ANZDATA 1998-2010 (Yang 2019)

Source: Yang WL, Bose B, Zhang L, McStea M, Cho Y, Fahim M, Hawley CM, Pascoe EM, Johnson DW. Long-term outcomes of
patients with end-stage kidney disease due to membranous nephropathy: a cohort study using the Australia and New
Zealand Dialysis and Transplant Registry. PLoS One 2019;14(8):e0221531. <https://doi.org/10.1371/journal.pone.0221531>
(PMC6707602). How read: full text (PMC XML).

Population: adults starting renal replacement therapy in Australia and New Zealand, 1 Jan 1998 to 31 Dec 2010,
n = 32,865 (77 excluded). 417 (1.3%) had membranous nephropathy; 388 started on dialysis.

Table 1, "Characteristics of ESKD patients whose first RRT was dialysis in Australia and New Zealand", age and sex
rows verbatim. **The right-hand column is every other cause together, so it is an age-band distribution for all
adults starting dialysis in 1998-2010.**

| | Membranous nephropathy (n = 388) | Other cause of ESKD (n = 31,379) | P |
|---|---|---|---|
| Age (years), median [IQR] | 61 [51-70] | 62 [50-72] | 0.33 |
| 18-29 | 12 (3%) | 1,328 (4%) | 0.04 |
| 30-39 | 27 (7%) | 2,194 (7%) | |
| 40-49 | 45 (12%) | 4,120 (13%) | |
| 50-59 | 98 (25%) | 6,316 (20%) | |
| 60-69 | 105 (27%) | 7,587 (24%) | |
| 70 and over | 101 (26%) | 9,834 (32%) | |
| Male | 288 (74%) | 18,755 (60%) | <0.001 |

Text: "When compared to patients with other forms of GN (n = 7,409), MN patients were more likely to be older
(median age: 61 vs 55 years old), male (74% vs 63%)". So **all other glomerulonephritis together, starting on
dialysis: median age 55, 63% male, n = 7,409** (the band table for that comparison is supplementary Table S1, not
in the PMC text).

### Membranoproliferative GN and "all other GN", ANZDATA 1996-2016

Source: Wilson GJ, Cho Y, Teixiera-Pinto A, Isbel N, Campbell S, Hawley C, Johnson DW. Long-term outcomes of
patients with end-stage kidney disease due to membranoproliferative glomerulonephritis: an ANZDATA registry study.
BMC Nephrol 2019;20:417 (PMC6868684).
<https://doi.org/10.1186/s12882-019-1605-6>. How read: full text (PMC XML).

Population: "Between 1996 and 2016, a total of 56,481 patients received dialysis in Australia and New Zealand";
456 (0.8%) had MPGN; 12,660 (22.4%) "any other form of glomerulonephritis". "The most common GN in patients with
any other GN was IgA nephropathy (3196, 27%; Additional file: Table S1)".

Table 1 (those who commenced dialysis; unmatched cohort), verbatim:

| | MPGN (n = 441) | All other GN (n = 12,029) |
|---|---|---|
| Age (years), median (IQR) | 51 (38-64) | 55 (41-67) |
| Male | 271 (61%) | 7655 (64%) |

**So all glomerulonephritis except MPGN, starting dialysis in Australia and New Zealand 1996-2016: median age 55
(IQR 41-67), 64% male.** This agrees with the 55 years and 63% male in Yang 2019.

### Polycystic kidney disease, ANZDATA 1963-2014 (Fernando 2017)

Source: Fernando MR, Dent H, McDonald SP, Rangan GK. Incidence and survival of end-stage kidney disease due to
polycystic kidney disease in Australia and New Zealand (1963-2014). Popul Health Metr 2017;15:7.
<https://doi.org/10.1186/s12963-017-0123-7> (PMC5316166). How read: full text (PMC XML); **the age figures are in
Figure 1, which I did not read; only the text below.**

- n = 4678 with ESKD due to PKD of 70,544 (6.6%). 23 were Aboriginal/Torres Strait Islander (of 4534 Indigenous
  patients in the registry), 98 Maori/Islander (of 6661).
- "The median age of onset of ESKD due to PKD increased over time but has been relatively stable since 1990".
  "Prior to 1990, the median age of onset of ESKD in PKD patients was higher than in patients without PKD ...
  whereas in the most recent time-period (1990-2014) this has been reversed".
- Survival curves are "adjusted for median age (58 years old)". The paper states this as the median age of the PKD
  cohort used for adjustment.
- "Patients aged between 45 and 64 years of age were the most common category in all time periods, representing
  between approximately half to three-quarters of the PKD population on RRT. Since 1980, there has been an
  increase in the proportion of patients older than 65 years of age". Under 25 years: "a relatively small
  proportion ... stable over time".
- Sex split: **not reported** in the text (searched for sex, gender, women, female: no hit).
- Text also gives the all-cause figure: "the median age at starting dialysis patients in Australia and New
  Zealand was 59.5 years in 1998 whereas it had increased to 62.9 years for Australia and to 60.3 years for New
  Zealand in 2009" (cited to an ANZDATA report).

## Question 1: cause by age among people on kidney replacement therapy in Australia and New Zealand

### BEST FOUND: Wang 2024, ANZDATA 1989-2021, cause group by 20-year age band (supplementary Tables S2, S3)

Source: Wang LS, Vangaveti V, Ng MSY, Mallett AJ. Characteristics and clinical
outcomes of patients with kidney failure of unknown aetiology from ANZDATA registry. PLoS One 2024;19(3):e0300259.
<https://doi.org/10.1371/journal.pone.0300259> (PMC10927112). Supplementary tables downloaded from
`https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0300259.s002` (S2) and
`.s003` (S3). How read: full text (PMC XML) and the supplementary DOCX files, parsed to text.

Population: "people over 18 years old who initiated kidney replacement therapy in Australia and New Zealand between
1 January 1989-31 December 2021" (the S2 table's own "dialysis vintage" rows run 1972-2021). **"The dialysis cohort
included all adults who received dialysis as sole kidney replacement therapy modality"** (never transplanted),
n = 60,448. **"The transplant cohort included all adults who received a kidney transplant"**, n = 20,859. "Age and
comorbidities were recorded at time of dialysis commencement for dialysis cohort and time of kidney transplant in
transplant cohort." Australia and New Zealand are pooled. Cause groups: uESKD = unknown aetiology; DN = diabetic
nephropathy; GN = "glomerular disease"; ADPKD; Other = everything else (hypertension/renal vascular, reflux,
analgesic, interstitial, myeloma etc; "Hypertension was classified with other kidney diseases").

Table S2, "Characteristics and medical conditions of the dialysis cohort", age and sex rows verbatim, n (%):

| Age (years) | uESKD N=3640 | DN N=24,513 | GN N=10,450 | ADPKD N=2188 | Other N=19,657 |
|---|---|---|---|---|---|
| <20 | 17 (0.5) | 4 (0.0) | 116 (1.1) | 7 (0.3) | 139 (0.7) |
| 20-39 | 190 (5.2) | 1734 (7.1) | 1190 (11.4) | 80 (3.7) | 863 (4.4) |
| 40-59 | 731 (20.1) | 9195 (37.5) | 2924 (28.0) | 732 (33.5) | 3575 (18.2) |
| 60-79 | 2171 (59.6) | 12546 (51.2) | 5542 (53.0) | 1262 (57.7) | 12441 (63.3) |
| 80+ | 531 (14.6) | 1034 (4.2) | 678 (6.5) | 107 (4.9) | 2639 (13.4) |
| Female | 1430 (39.3) | 10057 (41.0) | 3844 (36.8) | 997 (45.6) | 8110 (41.3) |
| Male | 2210 (60.7) | 14456 (59.0) | 6606 (63.2) | 1191 (54.4) | 11547 (58.7) |

Other rows of S2 that bear on the cohort: ethnicity ATSI 343 (9.4) / 3874 (15.8) / 740 (7.1) / 22 (1.0) /
759 (3.9); biopsy proven "Yes" 260 (7.1) / 2925 (11.9) / 7010 (67.1) / 110 (5.0) / 4102 (20.9).

Table S3, "Characteristics and medical conditions of the transplant cohort" (age at transplant), verbatim:

| Age (years) | uESKD N=880 | DN N=2458 | GN N=8957 | ADPKD N=2831 | Other N=5733 |
|---|---|---|---|---|---|
| <20 | 45 (5.1) | 0 (0) | 583 (6.5) | 14 (0.5) | 1002 (17.5) |
| 20-39 | 256 (29.1) | 349 (14.2) | 3153 (35.2) | 250 (8.8) | 1657 (28.9) |
| 40-59 | 397 (45.1) | 1523 (62.0) | 4093 (45.7) | 2034 (71.8) | 2165 (37.8) |
| 60-79 | 182 (20.7) | 586 (23.8) | 1128 (12.6) | 533 (18.8) | 908 (15.8) |
| 80+ | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 1 (0.0) |
| Female | 317 (36.0) | 716 (29.1) | 3093 (34.5) | 1244 (43.9) | 2410 (42.0) |
| Male | 563 (64.0) | 1742 (70.9) | 5864 (65.5) | 1587 (56.1) | 3323 (58.0) |

Table S1 lists what is inside "Other" (dialysis group / transplant group), for example: Renal Vascular
Disease-Hypertension (Nephrosclerosis) 5247 / 807; Renal Vascular Disease-Type Unspecified 2269 / 141; Analgesic
Nephropathy 1840 / 217; Paraproteinaemia (Including Multiple Myeloma) 1034 / 9; Interstitial nephritis 670 / 280;
Amyloid disease 581 / 38. (Reflux rows: see the grep result recorded just below.)

**My reading (not a transcribed figure).** The two tables are the reverse of what was asked (age within cause, not
cause within age), but because they give counts for every cause group in every band, cause within age follows by
dividing down each row. Caveats: the dialysis cohort is the never-transplanted group, so it is older than all
incident patients; the transplant cohort's age is age at transplant, not at start of dialysis; the two countries
are pooled over 1989-2021; "GN" is all glomerular disease and is not split by type; reflux sits inside "Other".

Reflux in Table S1 of Wang 2024 (grep of the parsed DOCX): "Reflux Nephropathy | 878 | 1701" (dialysis-only
group / transplant group). So of 2,579 adults with reflux nephropathy on kidney replacement 1989-2021, 1,701 (66%,
my arithmetic) were in the transplanted group. No age is given for reflux alone.

### ONE CONSISTENT SOURCE FOR ALL TYPES: O'Shaughnessy 2015, United States (USRDS) 1996-2011

Source: O'Shaughnessy MM, Montez-Rath ME, Lafayette RA, Winkelmayer WC. Patient characteristics and outcomes by GN
subtype in ESRD. Clin J Am Soc Nephrol 2015;10(7):1170-1178. <https://doi.org/10.2215/CJN.11261114> (PMC4491300,
<https://pmc.ncbi.nlm.nih.gov/articles/PMC4491300/>). How read: full text (PMC HTML page downloaded and converted
to text).

Population: "All adult patients aged >=18 years who initiated ESRD therapy with hemodialysis, peritoneal dialysis,
or kidney transplantation between January 1, 1996, and December 31, 2011" in the US Renal Data System, with ESRD
attributed to one of six GN subtypes (n = 84,301), plus diabetic nephropathy (DN) and ADPKD as comparators.

Table 1, "Baseline characteristics according to GN subtype", first rows verbatim:

| | FSGS | IgAN | MN | MPGN | LN | Vasculitis | DN | ADPKD |
|---|---|---|---|---|---|---|---|---|
| n (% among GN types) | 34,330 (40.7) | 13,012 (15.4) | 7177 (8.5) | 5193 (6.2) | 16,463 (19.5) | 8126 (9.6) | 720,001 (n/a) | 36,272 (n/a) |
| Age, median (IQR), y | 51 (38-65) | 44 (33-57) | 59 (47-71) | 53 (41-65) | 39 (29-50) | 66 (54-75) | 63 (54-72) | 54 (47-64) |
| Sex, male (%) | 61.6 | 67.6 | 66.0 | 60.4 | 18.2 | 52.4 | 52.2 | 54.0 |
| Race, white (%) | 59.0 | 75.1 | 69.5 | 74.5 | 43.4 | 88.8 | 64.9 | 82.0 |
| Race, black (%) | 36.2 | 6.6 | 26.0 | 18.1 | 48.6 | 7.5 | 27.8 | 13.1 |

Text: "The median age ranged from 39 (LN) to 66 years (vasculitis). There were approximately twice as many men as
women within all primary GN subtypes, ranging from 60% men in MPGN to 68% men in IgAN. Sex was balanced in
vasculitis (52% men), and women predominated in LN (18% were men)."

Caveat (mine): United States case mix; nearly half of the lupus nephritis and over a third of the FSGS patients
were Black. No reflux nephropathy and no "other GN" column.

### ANCA-associated vasculitis, ANZDATA 1996-2010 (Tang 2013): mean age and 10-year age bands

Source: Tang W, Bose B, McDonald SP, Hawley CM, Badve SV, Boudville N, Brown FG, Clayton PA, Campbell SB, Peh CA,
Johnson DW. The outcomes of patients with ESRD and ANCA-associated vasculitis in Australia and New Zealand. Clin J
Am Soc Nephrol 2013;8(5):773-780. <https://doi.org/10.2215/CJN.08770812> (PMC3641619,
<https://pmc.ncbi.nlm.nih.gov/articles/PMC3641619/>). The author list was checked against
the PMC page; journal, year, volume and pages are from PubMed. How read:
full text (PMC HTML page downloaded and converted to text).

Population: "All patients with ESRD enrolled in the ANZDATA Registry who commenced RRT between January 1, 1996 and
December 31, 2010", 36,884 people; "221 patients (0.6%) had ESRD secondary to GPA and 228 (0.6%) had ESRD secondary
to MPA". All ages (children included).

Table 1, "Characteristics of all patients with ESRD secondary to granulomatosis with polyangiitis and microscopic
polyangiitis or other causes in Australia and New Zealand during 1996-2010", age and sex rows verbatim. **The
right-hand column is again an all-cause age distribution (10-year bands, all ages) for 1996-2010.**

| | Granulomatosis with polyangiitis (n = 221) | Microscopic polyangiitis (n = 228) | Other ESRD (n = 36,435) | P |
|---|---|---|---|---|
| Age (yr), mean ± SD | 60.7 ± 16.4 | 61.8 ± 15.4 | 58.0 ± 16.7 | <0.001 |
| 0-9 | 0 (0) | 1 (0) | 312 (1) | 0.05 |
| 10-19 | 5 (2) | 4 (2) | 584 (2) | |
| 20-29 | 9 (4) | 7 (3) | 1570 (4) | |
| 30-39 | 12 (5) | 9 (4) | 2800 (8) | |
| 40-49 | 24 (11) | 22 (10) | 4921 (14) | |
| 50-59 | 39 (18) | 38 (17) | 7239 (20) | |
| 60-69 | 54 (24) | 64 (28) | 8565 (24) | |
| 70-79 | 63 (29) | 69 (30) | 8212 (23) | |
| 80 and over | 15 (7) | 14 (6) | 2232 (6.1) | |
| Male | 153 (61.1) | 153 (67.1) | 21,677 (59.5) | 0.06 |
| Racial origin: ATSI | 0 (0) | 2 (1) | 2736 (8) | <0.001 |

Note (mine): the GPA "Male" cell is printed "153 (61.1)"; 153 of 221 is 69%, and 61.1% of 221 is 135, so one of
the two is a misprint in the source. The MPA cell is consistent (153/228 = 67.1%).

### FSGS, ANZDATA 1963-2018 (Bose 2023): two different ages printed for the same patients

Source: Bose B, et al. The outcomes of patients with kidney failure due to focal segmental glomerulosclerosis
(FSGS) in Australia and New Zealand: a cohort study using the Australia and New Zealand Dialysis and Transplant
Registry (ANZDATA). PLoS One 2023;18(11):e0293721. <https://doi.org/10.1371/journal.pone.0293721> (PMC10621846).
How read: full text (PMC XML) plus supplementary DOCX S1 and S2 downloaded from the journal and parsed.

Population: "Between 15th May 1963 and 31st December 2018, 85,052 adult patients started KRT for kidney failure in
Australia and New Zealand. Of these, 2,991 (3.5%) had kidney failure due to FSGS, including 2,882 (96.4%) who
underwent dialysis and 109 (3.6%) who underwent kidney transplantation as their first KRT."

Table 1 (first KRT was dialysis), verbatim. **The table does not say whether age is a mean or a median** (the
methods allow either; the response to reviewers says the tables were "streamlined ... by deleting age categories,
BMI categories and number of female patients"):

| | Total N = 82,634 | FSGS N = 2,882 | Non-FSGS N = 79,752 | P |
|---|---|---|---|---|
| Age (years) | 62.39 | 59.96 | 62.46 | <0.001 |
| Male | 59% (49,083) | 67% (1,920) | 59% (47,163) | <0.001 |

Table 2 (first kidney transplant): Age (years) 43.9 total (N = 27238) / 42.3 FSGS (N = 1469) / 44 non-FSGS
(N = 25769); Male 60.9% (16577) / 66.4% (975) / 60.6% (15602).

Supplementary Table S2, "Characteristics of patients with kidney failure due to FSGS or other glomerular disease
(GD) whose first kidney replacement therapy was dialysis", verbatim:

| | Total N=21,386 | FSGS N=2,882 | Other GD N=18,504 | P |
|---|---|---|---|---|
| Age (years) | 50 | 50.4 | 49.9 | 0.215 |
| Male | 65% (13,901) | 67% (1,920) | 64% (11,981) | 0.05 |
| Aboriginal/Torres Strait Islander | 4% (1,009) | 4% (107) | 4% (902) | |

**Inconsistency in the source (flagged, not resolved):** the same 2,882 FSGS dialysis patients have age 59.96 in
Table 1 and 50.4 in Table S2. One may be a median and the other a mean, or one is an error; the paper does not say.
The 50.4 figure matches the US median of 51 (O'Shaughnessy 2015) and the "all other GN" figures above better.

Supplementary Table S1, "Causes of kidney failure in patients whose first kidney replacement therapy was dialysis
in Australia and New Zealand" (1963-2018, adults; counts and percent), glomerular and target rows verbatim:
IgA nephropathy 4,424 (5.4%); Membranous Nephropathy 1,051 (1.3%); Primary Focal Segmental Glomerulosclerosis
2,882 (3.5%); Lupus Nephritis 870 (1.1%); ANCA Vasculitis 833 (1%); Henoch-Schonlein Purpura 136 (0.2%);
Membranoproliferative Glomerulonephritis 1,487 (1.8%); Anti-Glomerular Basement Disease 579 (0.7%); Presumed
/Unclassified Glomerulonephritis 8,390 (10.2%); Alports 518 (0.6%); Autosomal Dominant Polycystic Kidney Disease
5,223 (6.4%); Reflux Nephropathy 3,407 (4.2%); Diabetic nephropathy 24,258 (29.5%); Hypertensive Nephrosclerosis
5,852 (8.2%); Renovascular Disease 3,180 (3.9%); Analgesic Nephropathy 3,827 (4.7%); Uncertain diagnosis 4,938 (6%).

## Question 3: lupus nephritis, age and sex

### Lupus nephritis ESKD, ANZDATA (Zhang 2016): FULL TEXT NOT OBTAINED

Source: Zhang L, et al. Long-term outcomes of end-stage kidney disease for patients with lupus nephritis. Kidney
Int 2016;89(6):1337-1345. <https://doi.org/10.1016/j.kint.2016.02.014>. Not in PMC. The publisher page
(kidney-international.org) refused the fetch tool (HTTP 403). How read: **abstract only** (PubMed).

- Abstract: "All patients diagnosed with ESKD who commenced renal replacement therapy in Australia and New Zealand
  (1963-2012) were included." "Of 64,160 included patients, 744 had lupus nephritis as the primary renal disease."
  Contemporary cohort (1998-2012): 425 patients with lupus nephritis on dialysis; 176 received a first allograft.
- **The abstract gives no age and no sex figure.** A search-result extract of the publisher page (NOT opened by me,
  so treat as unverified) read: women 80% of the 176-patient lupus nephritis transplant cohort versus 37% of 8,541
  comparators, and median age 39 versus 47 years. This baseline table is the single most useful missing item: it
  is the Australian and New Zealand age and sex of lupus nephritis at start of kidney replacement.

### Kidney failure in people with lupus, New Zealand, ANZDATA linkage (Lao 2023): AGE BANDS AT KIDNEY FAILURE

Source: Lao C, Van Dantzig P, White D, Rabindranath K, Foxall D, Lawrenson R. Prevalence and outcomes of end-stage
kidney disease in patients with systemic lupus erythematous: a population-based study. Rheumatol Int
2024;44(3):469-475 (online 2023). <https://doi.org/10.1007/s00296-023-05409-z> (PMC10867043). How read: full text
(PMC XML). Volume 44, issue 3, pages 469-475 are from the article XML.

Population: New Zealand national hospital and mortality data linked to ANZDATA. "2837 patients with SLE were
identified and 210 (7.4%, cumulative incidence) of them developed ESKD up till the end of 2021, including 168 (80%)
women and 42 (20%) men". "Most of the ESKD cases were caused by SLE (182, 86.7%) and 13 (6.2%) were caused by
diabetes. The mean age at ESKD was 40 years, and 54.3% of patients had ESKD under the age of 40 years old. Maori
and Pacific patients with ESKD were more likely to be younger, with 64.8% and 60.3% of them being less than 40
years compared to 40.7% for Asian and 46.5% for European/others".

Table 1, "Characteristics of patients with ESKD", age and sex rows verbatim (n and column %):

| Age at ESKD diagnosis (years) | Asian | European/others | Maori | Pacific | Total |
|---|---|---|---|---|---|
| 0-19 | 0 | 2 (2.8%) | 10 (18.5%) | 6 (10.3%) | 18 (8.6%) |
| 20-29 | 4 (14.8%) | 13 (18.3%) | 12 (22.2%) | 13 (22.4%) | 42 (20.0%) |
| 30-39 | 7 (25.9%) | 18 (25.4%) | 13 (24.1%) | 16 (27.6%) | 54 (25.7%) |
| 40-49 | 6 (22.2%) | 9 (12.7%) | 9 (16.7%) | 8 (13.8%) | 32 (15.2%) |
| 50-59 | 9 (33.3%) | 15 (21.1%) | 5 (9.3%) | 9 (15.5%) | 38 (18.1%) |
| 60-69 | 1 (3.7%) | 11 (15.5%) | 4 (7.4%) | 3 (5.2%) | 19 (9.0%) |
| 70-79 | 0 | 3 (4.2%) | 1 (1.9%) | 3 (5.2%) | 7 (3.3%) |
| Women | 21 (77.8%) | 56 (78.9%) | 40 (74.1%) | 51 (87.9%) | 168 (80.0%) |
| Men | 6 (22.2%) | 15 (21.1%) | 14 (25.9%) | 7 (12.1%) | 42 (20.0%) |
| Column n (from the "Total" of primary disease rows) | 27 | 71 | 54 | 58 | 210 |

Other figures: among people with SLE, the prevalence of ESKD by age was "2.0% for those aged less than 20 years
old", "6.8% for patients aged 20-39 years", "6.5% for those aged 40-59 years, 4.3% for patients aged 60-79 years
and 1.6% for those aged 80 years or older". "Men had twice the prevalence rate of ESKD than women (10.0% vs 5.2%)".
Mean age at death of the 92 who died: 51.8 years (SD 15.6).

Caveat (mine): the table is all kidney failure in people with lupus (87% attributed to lupus), New Zealand, with a
large Maori and Pacific share; it is the only source found with 10-year age bands at kidney failure.

### Lupus nephritis at diagnosis, New Zealand case series (Bowman 2026)

Source: Bowman J, White D, Lao C, et al. Lupus nephritis outcomes in Aotearoa New Zealand, a retrospective case
series. Lupus 2026;35 (online 23 Jan 2026). <https://doi.org/10.1177/09612033261419670> (PMC13013640). How read:
full text (PMC XML).

- "100 adults with biopsy confirmed LN" over an 18-year period, Wellington (39) and Waikato (61). "Most were women
  (85/100, 85%)"; Maori 25%, Pacific 13%, NZ European 38%. "The median age at LN diagnosis was 38 years (range
  18-74) and the median time between SLE diagnosis and renal biopsy was 2 years. Lupus nephritis was present at
  SLE diagnosis in 40/100 (40%)". Class III/IV subgroup (n = 74): female 62 (83.8%), age at LN diagnosis 36.5
  [18-74].

### Lupus nephritis ESRD, United States (USRDS): Costenbader 2011 and Jorge 2019

Source A: Costenbader KH, Desai A, Alarcon GS, Hiraki LT, Shaykevich T, Brookhart MA, Massarotti E, Lu B, Solomon
DH, Winkelmayer WC. Trends in the incidence, demographics, and outcomes of end-stage renal disease due to lupus
nephritis in the US from 1995 to 2006. Arthritis Rheum 2011;63(6):1681-1688. <https://doi.org/10.1002/art.30293>
(PMC3106117). How read: full text (PMC XML, author manuscript).

Population: "all individuals ages 5 to 100 years with SLE ... identified as the cause of ESRD at enrollment in the
USRDS from January 1, 1995 to December 31, 2006"; "12,344 incident cases of LN ESRD". Abstract: "Mean age at ESRD
onset was 41 years; 81.6% were female and 49.5% African American."

Table 1, by period of onset (1995-1997 / 1998-2000 / 2001-2003 / 2004-2006), verbatim:

| | 1995-1997 | 1998-2000 | 2001-2003 | 2004-2006 | p trend |
|---|---|---|---|---|---|
| Total N new cases (% of 12,344) | 2600 (21.1) | 3115 (25.23) | 3232 (26.2) | 3397 (27.5) | |
| Age, mean in years (SD) | 40.5 (15.2) | 40.6 (15.4) | 40.6 (15.6) | 40.1 (15.3) | 0.25 |
| Female, n (%) | 2131 (82.0) | 2552 (81.9) | 2637 (81.6) | 2750 (81.0) | 0.29 |

Table 2, "Standardized Incidence Rates (SIRs) for ESRD due to Lupus Nephritis in the US, 1995-2006" (rates per
million per year); the "Total N" column gives the **count of incident cases by age band** (total N 12,198):

| Age at ESRD onset | Total N | SIR 1995-1997 | 1998-2000 | 2001-2003 | 2004-2006 |
|---|---|---|---|---|---|
| 5-19 years | 810 | 0.84 (0.66, 1.06) | 1.05 (0.85, 1.28) | 1.26 (1.04, 1.51) | 1.35 (1.13, 1.62) |
| 20-39 years | 5648 | 5.06 (4.67, 5.48) | 5.68 (5.19, 6.44) | 5.86 (6.18, 7.21) | 6.31 (5.87, 6.78) |
| 40-59 years | 4309 | 4.55 (4.13, 5.00) | 5.08 (4.66, 5.53) | 5.00 (4.61, 5.43) | 4.88 (4.50, 5.30) |
| 60 years and over | 1431 | 2.35 (2.00, 2.76) | 2.66 (2.29, 3.09) | 2.75 (2.38, 3.17) | 2.53 (2.19, 2.93) |
| Female | 9951 | 5.54 (5.19, 5.92) | 6.40 (6.03, 6.80) | 6.42 (6.05, 6.81) | 6.52 (6.15, 6.91) |
| Male | 2247 | 1.28 (1.11, 1.48) | 1.48 (1.30, 1.68) | 1.51 (1.33, 1.71) | 1.59 (1.41, 1.79) |

(The 2001-2003 cell for 20-39 years is printed "5.86 (6.18, 7.21)" in the manuscript; transcribed as printed.)
My arithmetic on the Total N column: 5-19 6.6%, 20-39 46.3%, 40-59 35.3%, 60+ 11.7%; female 81.6%.

Source B: Jorge A, Wallace ZS, Zhang Y, Lu N, Costenbader KH, Choi HK. All-cause and cause-specific mortality
trends of end-stage renal disease due to lupus nephritis from 1995 to 2014. Arthritis Rheumatol
2019;71(3):403-410. <https://doi.org/10.1002/art.40729> (PMC6393198). How read: full text (PMC XML).

- "Between 1995 and 2014, 20,974 individuals developed LN-ESRD in the U.S. The mean age at ESRD onset was 40
  years, and 82% of subjects were female. African Americans comprised 48% of all subjects."
- Table 1 by 5-year cohort (1995-1999 / 2000-2004 / 2005-2009 / 2010-2014): Age (mean, SD) 40.1 (15.3) /
  39.9 (15.5) / 39.4 (15.4) / 40.5 (15.7); Sex (female %) 81.9 / 81.6 / 81.8 / 81.7.

### Lupus nephritis in Aboriginal and Torres Strait Islander people (Australia)

All four are small single-centre series. No age distribution at kidney failure was found for Indigenous
Australians.

- **Ghazanfari 2018** (Ghazanfari F, et al. Renal histology in Indigenous Australians with lupus nephritis. Int J
  Rheum Dis 2018;21(1):194-199. <https://doi.org/10.1111/1756-185X.13147>). **Abstract only.** Royal Darwin
  Hospital, all biopsy-proven lupus nephritis over 10 years: "42 patients (mean age 30 years, 86% female and 74%
  IA)". "The estimated annual incidence of biopsy-proven LN was 7/100 000 for IA versus 0.7/100 000 for NI".
  Indigenous 5- and 10-year patient survival 69% and 50%; renal survival 87% and 53%.
- **Xu 2022** (Xu C, et al. Induction therapy and outcome of proliferative lupus nephritis in the top end of
  Northern Australia. BMC Nephrol 2022;23:235. <https://doi.org/10.1186/s12882-022-02849-w>, PMC9254616). Full
  text (already on disk). Newly diagnosed class III/IV or nephrotic class V: Table 1, Non-Indigenous (N = 5) vs
  Indigenous (N = 15): "Age (mean ± SD) 36.4 ± 6.50 | 36.2 ± 12.37"; "Women, n (%) 3 (60%) | 13 (87%)".
- **Xu 2023** (Xu C, et al. Intern Med J 2023;53(4):531-539. <https://doi.org/10.1111/imj.15596>). **Abstract
  only.** 33 consecutive biopsy-proven lupus nephritis patients, 26 Aboriginal and Torres Strait Islander;
  incidence "5.08 and 0.47 per 100 000 patient-years". No age or sex in the abstract.
- **Nigam 2020** (Nigam A, et al. Lupus nephritis in Indigenous Australians: a single-centre study. Intern Med J
  2020;50(7):830-837. <https://doi.org/10.1111/imj.14710>). **Abstract only.** Cairns, 1990-2013: Aboriginal and
  Torres Strait Islander people were 16/40 (40%) of all lupus nephritis; end-stage kidney disease 4/14 (28.5%);
  death 5/16 (31.25%). No age or sex in the abstract.
- **Anstey 1993** (Aust N Z J Med 1993;23(6):646-651). **Abstract only.** Top End NT Aboriginal people with SLE
  1984-1991: prevalence 1:1900; "62% with proteinuria > 0.5 g/day"; "Five year survival rate was 60%". No age.

### CAUSE WITHIN AGE BAND, exactly as asked, but for the United Kingdom: UK Renal Registry 28th Annual Report

Source: UK Renal Registry (UK Kidney Association). UK Renal Registry 28th Annual Report, data to 31/12/2024.
Chapter 2 "Adults starting KRT in the UK in 2024", Table 2.4.
<https://www.ukkidney.org/wp-content/uploads/2026/10/28th-Annual-Report_Full-Report_Final-amended.pdf>
How read: full text (PDF downloaded, text layer extracted with pdftotext -layout; table read from the text).

Population: adults (18+) starting kidney replacement therapy in the UK in 2024, n = 8,571.

Table 2.4, "Demographics, primary renal diseases (PRDs), referral time and start modality of adult patients
incident to KRT in 2024 by age group", verbatim (columns are age groups in years; PRD rows are **column
percentages, that is the cause mix within each age band**; last column is the median age of the row's patients):

| Characteristic | 18-34 | 35-44 | 45-54 | 55-64 | 65-74 | 75-84 | 85+ | Total | Median age (yrs) |
|---|---|---|---|---|---|---|---|---|---|
| N | 608 | 759 | 1,272 | 1,924 | 2,046 | 1,732 | 230 | 8,571 | 63.7 |
| % | 7.1 | 8.9 | 14.8 | 22.4 | 23.9 | 20.2 | 2.7 | | |
| Male (%) | 56.6 | 63.4 | 62.6 | 65.7 | 64.3 | 67.8 | 75.7 | 64.8 | 64.2 |
| Female (%) | 43.4 | 36.6 | 37.4 | 34.3 | 35.7 | 32.2 | 24.3 | 35.2 | 62.9 |
| PRD: Diabetes | 19.2 | 27.4 | 29.5 | 35.8 | 30.9 | 26.6 | 14.8 | 29.3 | 62.9 |
| PRD: Glomerulonephritis | 25.2 | 19.9 | 13.3 | 12.8 | 9.0 | 7.8 | 4.9 | 12.4 | 56.7 |
| PRD: Hypertension | 5.8 | 8.5 | 9.7 | 5.9 | 8.0 | 7.4 | 9.8 | 7.6 | 63.6 |
| PRD: Polycystic kidney disease | 3.4 | 10.2 | 14.2 | 8.3 | 5.7 | 1.9 | 1.6 | 7.0 | 56.0 |
| PRD: Pyelonephritis | 4.5 | 3.6 | 2.5 | 4.9 | 6.2 | 6.4 | 4.9 | 5.0 | 67.7 |
| PRD: Renal vascular disease | 0.5 | 0.4 | 1.2 | 2.4 | 4.9 | 7.1 | 9.3 | 3.6 | 73.9 |
| PRD: Other | 25.4 | 17.6 | 15.2 | 16.2 | 17.0 | 19.3 | 18.0 | 17.7 | 63.6 |
| PRD: Uncertain aetiology | 15.8 | 12.4 | 14.3 | 13.7 | 18.3 | 23.5 | 36.6 | 17.4 | 68.0 |
| PRD: Missing | 9.4 | 8.6 | 11.6 | 12.6 | 13.3 | 13.7 | 20.4 | 12.5 | 65.9 |

Notes (mine): the PRD percentages are of patients with a recorded PRD (the "Missing" row is a separate
percentage of all patients, as in other UKRR tables); "Pyelonephritis" is the UK group that contains reflux
nephropathy; glomerulonephritis is not split by type. UK cause mix differs from Australia's (diabetes 29% vs 36%,
GN 12% vs 19%), so the SHAPE across age is the transferable part, not the levels.

Same report, Chapter 3 "Adults on KRT in the UK at the end of 2024", Table 3.3, "Demographics, primary renal
diseases (PRDs) and prevalent treatment modality of adult patients prevalent to KRT on 31/12/2024 by age group",
verbatim. **Here the PRD and modality rows are ROW percentages (the age distribution within each cause)**, the
"Total" column is the cause's share of all patients, and the last column the median age:

| Characteristic | 18-34 | 35-44 | 45-54 | 55-64 | 65-74 | 75-84 | 85+ | Total | Median age (yrs) |
|---|---|---|---|---|---|---|---|---|---|
| N on KRT | 5,624 | 8,540 | 13,096 | 19,002 | 15,991 | 10,104 | 1,800 | 74,157 | 60.3 |
| % on KRT | 7.6 | 11.5 | 17.7 | 25.6 | 21.6 | 13.6 | 2.4 | | |
| Male | 7.4 | 11.4 | 17.4 | 25.7 | 21.5 | 13.9 | 2.6 | 61.6 | 60.5 |
| Female | 7.9 | 11.6 | 18.1 | 25.5 | 21.7 | 13.1 | 2.1 | 38.4 | 59.9 |
| PRD: Diabetes | 2.8 | 9.0 | 17.1 | 28.3 | 26.5 | 14.1 | 2.2 | 19.0 | 62.6 |
| PRD: Glomerulonephritis | 9.0 | 14.6 | 20.1 | 26.8 | 18.6 | 9.7 | 1.3 | 19.8 | 57.4 |
| PRD: Hypertension | 3.6 | 8.9 | 18.9 | 26.4 | 21.6 | 16.8 | 3.7 | 6.7 | 61.7 |
| PRD: Polycystic kidney disease | 2.0 | 5.7 | 18.4 | 34.1 | 26.5 | 12.3 | 1.0 | 10.6 | 62.2 |
| PRD: Pyelonephritis | 6.9 | 13.4 | 18.0 | 26.6 | 19.4 | 13.1 | 2.6 | 7.4 | 59.3 |
| PRD: Renal vascular disease | 2.2 | 3.9 | 6.7 | 15.4 | 27.6 | 34.6 | 9.5 | 2.3 | 73.4 |
| PRD: Other | 16.4 | 15.4 | 17.3 | 20.8 | 17.5 | 10.9 | 1.8 | 19.9 | 55.5 |
| PRD: Uncertain aetiology | 6.9 | 11.4 | 16.8 | 22.4 | 21.1 | 17.4 | 4.1 | 14.3 | 61.8 |
| PRD: Missing | 8.4 | 10.1 | 14.8 | 23.1 | 22.2 | 17.7 | 3.7 | 4.0 | 62.3 |
| Modality: ICHD (in-centre haemodialysis) | 5.0 | 7.8 | 13.6 | 22.4 | 23.7 | 22.2 | 5.4 | 36.8 | 65.5 |
| Modality: HHD (home haemodialysis) | 7.9 | 16.5 | 21.8 | 29.5 | 17.0 | 6.4 | 1.0 | 2.0 | 56.3 |
| Modality: PD | 7.6 | 10.8 | 14.0 | 21.0 | 21.6 | 21.4 | 3.6 | 5.2 | 63.5 |
| Modality: Tx (transplant) | 9.3 | 13.8 | 20.6 | 28.0 | 20.3 | 7.5 | 0.4 | 56.0 | 57.3 |

Same report, Chapter 5, Table 5.4, "Primary renal diseases (PRDs) of adult patients prevalent to ICHD on
31/12/2024" (prevalent in-centre haemodialysis patients; cause mix under and over 65, and male/female ratio),
verbatim:

| PRD | N on ICHD | % ICHD population | N age <65 | % age <65 | N age >=65 | % age >=65 | M/F ratio |
|---|---|---|---|---|---|---|---|
| Diabetes | 7,513 | 29.4 | 3,639 | 29.1 | 3,874 | 29.6 | 1.7 |
| Glomerulonephritis | 3,432 | 13.4 | 2,029 | 16.2 | 1,403 | 10.7 | 2.1 |
| Hypertension | 2,146 | 8.4 | 1,079 | 8.6 | 1,067 | 8.2 | 2.5 |
| Polycystic kidney disease | 1,506 | 5.9 | 826 | 6.6 | 680 | 5.2 | 1.0 |
| Pyelonephritis | 1,575 | 6.2 | 698 | 5.6 | 877 | 6.7 | 1.7 |
| Renal vascular disease | 990 | 3.9 | 180 | 1.4 | 810 | 6.2 | 1.7 |
| Other | 4,495 | 17.6 | 2,407 | 19.2 | 2,088 | 16.0 | 1.3 |
| Uncertain aetiology | 3,929 | 15.4 | 1,646 | 13.2 | 2,283 | 17.5 | 1.7 |
| Total (with data) | 25,586 | 100.0 | 12,504 | 100.0 | 13,082 | 100.0 | |
| Missing | 1,680 | 6.2 | 791 | 5.9 | 889 | 6.4 | 1.9 |

Key findings text of the same report: "The median age of KRT patients was 60.3 years (ICHD 65.5 years, HHD 56.3
years, PD 63.5 years and Tx 57.3 years)"; "The median age of ICHD patients was 65.5 years, and 62.7% were male";
"The median age of PD patients was 63.5 years and 60.9% were male"; "The median age of incident KRT patients was
63.7 years".

## Question 4 (b): age of people with eGFR below 30 not on dialysis

### UK Renal Registry 28th Annual Report, Chapter 1: CKD stages G4-G5 not on KRT, under kidney-centre care

Same source as above, Chapter 1 "Adults with CKD in the UK at the end of 2024". How read: full text (PDF text).

- Definition: "individuals are categorised as having CKD stage G5 (eGFR <15 mL/min/1.73m2) or CKD stage G4 (eGFR
  15-29 mL/min/1.73m2). The eGFR was calculated using the CKD-EPI 2009 equation, without racial adjustment, using
  their last recorded creatinine from the last two years." Reported by 30 adult kidney centres (so these are
  people known to a kidney centre, not all people in the community with eGFR below 30).
- Key finding: "The 2024 prevalent CKD population comprised 34,933 patients, with a median age of 77.1 years,
  compared to a median age of 60.3 years for those on KRT."
- Table 1.3 total row: N with CKD 34,933; median age 77.1; 56.7% male. Centre medians range from 70.3 (Sheffield)
  to 80.0 (Truro).
- The report warns that centre variation "suggests differences between centres in the definitions used". Table 1.3
  gives PRD completeness only (31.2% overall), **not the cause mix**, and no cause-by-age table for CKD G4-G5.

## Question 4 (a): age of prevalent dialysis patients in Australia

### ANZDATA 49th Annual Report (2026, data to 2025), Chapter 2 "Prevalence", Tables 2.3 and 2.7

Source: ANZDATA Registry, 49th Report, Chapter 2 "Prevalence of kidney failure with replacement therapy", 2026.
<https://assets.anzorrg.org.au/assets/common/02_Prevalence_ANZDATA_2026AnnualReport_v1.0_101226.pdf> (report page
<https://anzorrg.org.au/reports/anzdata-49th-annual-report-2026-data-survey-2025>). How read: full text (PDF
downloaded, text layer extracted). Chapter 2's tables (2.1 to 2.9) do **not** cross age with primary disease.

Text: prevalent KRT in Australia in 2025 "was 1,101 pmp (30,398 people)"; "The highest prevalence was in the 65-74
years age group in both countries"; "Just under half of prevalent KRT was in the form of a kidney transplant (47%
in Australia, 42% in New Zealand)".

Verbatim; each cell is "number of patients (per million population)":

| Age (years) | Table 2.3 all KRT, Australia | Table 2.3 all KRT, New Zealand | Table 2.7 dialysis, Australia | Table 2.7 dialysis, New Zealand |
|---|---|---|---|---|
| 0-4 | 35 (23) | 10 (34) | 20 (13) | 6 (20) |
| 5-14 | 179 (54) | 34 (51) | 26 (8) | 2 (3) |
| 15-24 | 517 (147) | 127 (186) | 154 (44) | 55 (81) |
| 25-34 | 1484 (363) | 326 (438) | 574 (140) | 185 (248) |
| 35-44 | 2922 (743) | 733 (967) | 1230 (313) | 393 (519) |
| 45-54 | 5120 (1534) | 1035 (1610) | 2268 (679) | 596 (927) |
| 55-64 | 7239 (2342) | 1589 (2549) | 3504 (1134) | 868 (1393) |
| 65-74 | 7380 (2860) | 1364 (2737) | 3973 (1539) | 838 (1681) |
| 75-84 | 4720 (2851) | 603 (1990) | 3539 (2137) | 437 (1442) |
| 85+ | 802 (1330) | 54 (541) | 723 (1199) | 41 (411) |

**My arithmetic (not printed in the report):** Australian prevalent dialysis patients sum to 16,011. 7,776 (48.6%)
are under 65, 3,973 (24.8%) are 65-74, 3,539 (22.1%) are 75-84 and 723 (4.5%) are 85+. The median therefore falls
just inside the 65-74 band (about 65-66 by linear interpolation). Only 26.6% of Australian dialysis patients are
75 or older. A median of 77 is far too old for people ON DIALYSIS.

### Tasmania, all adults with incident stage 4 CKD in the community, 2004-2017 (Jose 2022)

Source: Jose MD, Raj R, Jose K, et al. Competing risks of death and kidney failure in a cohort of Australian adults
with severe chronic kidney disease. Med J Aust 2022;216(3):140-146. <https://doi.org/10.5694/mja2.51361>.
<https://www.mja.com.au/journal/2022/216/3/competing-risks-death-and-kidney-failure-cohort-australian-adults-severe-chronic>
How read: abstract (PubMed, read directly) for the headline figures; **Box 1 was read through the summarising
fetch tool from the MJA page, so the table cells below are the tool's transcription, not seen raw by me.**

Population: "All adults in Tasmania with incident stage 4 chronic kidney disease (estimated glomerular filtration
rate [eGFR], 15-29 mL/min/1.73 m2)", linked pathology data (CKD.TASlink), 1 January 2004 to 31 December 2017.
Abstract (direct): "6825 adults with incident stage 4 chronic kidney disease (mean age, 79.3 years; SD, 11.1
years), including 3816 women (55.9%)".

Box 1 (via fetch tool):

| | Under 65 | 65-74 | 75-84 | 85 or more | All ages |
|---|---|---|---|---|---|
| Number of people | 622 | 1083 | 2720 | 2400 | 6825 |
| Age, mean (SD) | 54.1 (9.5) | 70.3 (2.8) | 80.0 (2.8) | 89.2 (3.4) | 79.3 (11.1) |
| Age, median (IQR) | 57.0 (49.3-61.0) | 71.0 (68.0-73.0) | 80.0 (78.0-82.0) | 89.0 (86.0-91.0) | 81.0 (75.0-87.0) |
| Women | 276 (44.4%) | 546 (50.4%) | 1477 (54.3%) | 1517 (63.2%) | 3816 (55.9%) |
| Men | 346 (55.6%) | 537 (49.6%) | 1243 (45.7%) | 883 (36.8%) | 3009 (44.1%) |
| Macroalbuminuria (>300 mg/g) | 173 (27.8%) | 134 (12.4%) | 180 (6.6%) | 68 (2.8%) | 555 (8.1%) |
| Albuminuria unmeasured | 328 (52.7%) | 644 (59.5%) | 1914 (70.4%) | 1997 (83.2%) | 4883 (71.5%) |
| Diabetes: yes | 312 (50.2%) | 538 (49.7%) | 972 (35.7%) | 595 (24.8%) | 2417 (35.4%) |

Abstract (direct), 5-year risk of kidney failure by age: "under 65 years: 0.39 (95% CI, 0.35-0.43); 65-74 years:
0.12 (95% CI, 0.10-0.14); 75-84 years: 0.05 (95% CI, 0.04-0.06); 85 years or older: 0.01 (95% CI, 0.01-0.02)";
risk of death 0.18 / 0.39 / 0.56 / 0.78. Via fetch tool: Box 7 counts of kidney failure treated with kidney
replacement by age group: under 65, 131; 65-74, 59; 75-84, 24; 85 or more, 0.

**My reading.** This is the best Australian answer to "how old is someone with an eGFR of 15-29 who is not on
dialysis": median 81, mean 79, only 9% under 65 (622/6825), 56% women. It is an INCIDENT stage 4 cohort from
whole-population pathology, no cause recorded. So a cohort median of about 77 for "eGFR below 30 or kidney
failure" is plausible, and is driven by the non-dialysis group; the dialysis group's median is about 65 (ANZDATA
Table 2.7 above).

## Question 5: cause by age for CKD not on dialysis (kidney clinics)

### Royal Brisbane and Women's Hospital kidney service, CKD.QLD registry (Mahmood 2017)

Source: Mahmood U, et al. Spectrum (characteristics) of patients with chronic kidney disease (CKD) with increasing
age in a major metropolitan renal service. BMC Nephrol 2017;18:372. <https://doi.org/10.1186/s12882-017-0781-5>
(PMC5745771). How read: full text (PMC XML). **The cause-by-age breakdown is Figure 1 (a chart); I did not read the
chart. Only the numbers stated in the text are below.**

Population: 1265 adults referred to one public kidney service in Brisbane, not on RRT, enrolled May 2011 to
September 2015; all CKD stages. 98.3% Caucasian of those with ethnicity recorded.

Table 1, "Age, gender distribution ... stratified for age groups", verbatim (number, females, males):
<35: 89 (53 F, 36 M); 35-44: 76 (38, 38); 45-54: 122 (56, 66); 55-64: 180 (82, 98); 65-74: 359 (163, 196);
75-84: 341 (172, 169); 85+: 98 (50, 48); Total 1265 (614 F, 651 M), mean age 66.2 (SD 16.5). Abstract: medians
70.1 (males) and 69.9 (females); "7% were <35 years of age, with the majority (63%) >65 years old".

Cause, text only:
- "renovascular disease (including hypertension) was the most common primary renal diagnosis (38.4%)"; "'Others'
  category (19.3%) which mostly included analgesic nephropathy, nephrolithiasis, reflux nephropathy and lithium
  related CKD"; "Diabetic nephropathy ... 17.4%".
- "In the younger age groups (<65 years) glomerulonephritis (GN) and genetic renal disease (GRD) were the most
  common primary renal diagnoses". "Diabetic nephropathy had a modal distribution, and progressively increased in
  prevalence from 6.7% in the <35 to 28.3% in the 55-64 year age group before declining to 8.1% in the 85+ age
  group." Renovascular disease "progressively increased in prevalence with participant age, reaching a peak of
  69.3% in oldest age group (85+)".
- No percentage for GN or genetic renal disease by age band is given in the text.

Table 2 gives the number of patients by CKD stage at consent, split at age 75, verbatim counts: aged <75: CKD 2
110, CKD 3 406, CKD 4 176, CKD 5 45; aged >=75: CKD 2 18, CKD 3 218, CKD 4 177, CKD 5 25. **So among stage 4-5
patients in this kidney clinic, 221 were under 75 and 202 were 75 or older (48% aged 75+, my arithmetic).** The
table also gives annual progression to RRT: CKD 4 under 75: 9.8%, 75+: 0.8%; CKD 5 under 75: 64.7%, 75+: 10.6%.

### CKD.QLD registry, Indigenous and non-Indigenous patients (Hoy 2026)

Source: Hoy WE, et al. Profiles and outcomes of indigenous patients with chronic kidney disease in renal
speciality clinics in the public health system in Queensland, Australia. BMC Nephrol 2026;27(1).
<https://doi.org/10.1186/s12882-026-04878-1> (PMC13123229). How read: full text (PMC XML). **Median age by primary
renal disease is Figure 1A (a chart), not read; no numbers for it in the text.**

Population: CKD.QLD registry, adults in public kidney clinics in Queensland, not on KRT at enrolment; 641
Indigenous and 6,964 non-Indigenous.

Table 1, "Characteristics of CKD patients at consent by Indigenous status", rows verbatim, Indigenous N (%) |
non-Indigenous N (%):

| | Indigenous (n = 641) | Non-Indigenous (n = 6,964) | P |
|---|---|---|---|
| Males | 308 (48.1) | 3,785 (54.4) | 0.0022 |
| Females | 333 (52.0) | 3,169 (45.6) | 0.0019 |
| Age on enrolment, years, "median (95%CI)" as headed | 61.1 (51.5-69.7) | 69.3 (57.9-77.4) | <0.001 |
| <45 yr | 95 (14.8) | 759 (10.9) | 0.0028 |
| 45 to <55 yr | 108 (16.9) | 697 (10.0) | <0.0001 |
| 55 to <65 yr | 197 (30.7) | 1,199 (17.2) | <0.0001 |
| 65 to <75 yr | 153 (23.9) | 2,069 (29.8) | 0.0017 |
| 75 yr and over | 88 (13.7) | 2,230 (32.1) | <0.0001 |
| PRD: Diabetic nephropathy | 262 (40.9) | 1,611 (23.2) | <0.0001 |
| PRD: Glomerulonephritis | 72 (11.2) | 831 (12.0) | 0.55 |
| PRD: Genetic renal disease | 18 (2.8) | 384 (5.5) | 0.0034 |
| PRD: Other | 81 (12.6) | 1,176 (16.9) | 0.0051 |
| PRD: Renal vascular disease | 136 (21.2) | 2,136 (30.7) | <0.0001 |
| PRD: Uncertain | 72 (11.2) | 816 (11.7) | 0.7059 |
| Stage 4, eGFR 15-<30 | 158 (24.7) | 1,744 (25.1) | 0.8231 |
| Stage 5, eGFR <15 | 64 (10.0) | 489 (7.0) | 0.0051 |

(The age row is headed "median (95%CI)" but the bracketed range looks like an interquartile range; transcribed as
printed.)

Table 4, age (median, 95% CI as headed) by endpoint: Indigenous patients who started KRT (N = 119): age at consent
52.9 (50.1-52.8), **age at endpoint 55.0 (52.4-57.6)**; renal death without KRT (N = 73): age at endpoint 69.7;
non-renal death (N = 42): 66.6. Non-Indigenous patients who started KRT (n = 725): age at consent 56.2 (55.1-57.3),
**age at endpoint 58.9 (57.8-60.1)**; renal death without KRT (n = 1,041): 77.9; non-renal death (N = 887): 77.9.

Text: those with stages 1, 2 and 3A "were younger than those with more advanced disease 58.5 (SD16.3) vs. 69.8
(SD13) years". Median ages by primary renal disease "were lowest for those with GRD and GN and highest for those
with renal vascular disease ... in every category, Indigenous patients were younger than non-Indigenous patients".

### Polycystic kidney disease, Europe (ERA-EDTA Registry): Spithoven 2014 (two papers)

- Spithoven EM, et al. Analysis of data from the ERA-EDTA Registry indicates that conventional treatments for
  chronic kidney disease do not reduce the need for renal replacement therapy in autosomal dominant polycystic
  kidney disease. Kidney Int 2014;86(6):1244-1252. <https://doi.org/10.1038/ki.2014.120>. **Abstract only.**
  "315,444 patients starting RRT in 12 European countries between 1991 and 2010 ... Of them, 20,596 were due to
  ADPKD. Between the first and last period the mean age at onset of RRT increased from 56.6 to 58.0 years." "No
  change over time was found in the incidence of RRT for ADPKD up to age 50, whereas in recent time periods the
  incidence in patients above the age of 70 clearly increased."
- Spithoven EM, et al. Renal replacement therapy for autosomal dominant polycystic kidney disease (ADPKD) in
  Europe: prevalence and survival: an analysis of data from the ERA-EDTA Registry. Nephrol Dial Transplant
  2014;29 Suppl 4:iv15-25. <https://doi.org/10.1093/ndt/gfu017> (PMC7611099). Full text (PMC XML). Prevalent
  patients 1991-2010, 12 countries: "35,164 patients with ADPKD and 402,332 non-ADPKD patients. Of these patients,
  265,866 were male (61%) (18,588 ADPKD patients and 247,278 non-ADPKD patients)". **So 18,588 of 35,164 ADPKD
  patients on RRT were male (52.9%, my arithmetic), against 61.5% of non-ADPKD patients.**

### Reflux nephropathy

- **United States (USRDS) 1996-2014**: Cornwell LB, et al. New-onset ESRD secondary to reflux nephropathy has
  decreased in incidence in the United States. J Pediatr Urol 2020;16(5):566.e1-566.e7.
  <https://doi.org/10.1016/j.jpurol.2020.06.023>. **Abstract only.** "Of the over 2.5 million patients enrolled
  since 1996, 7314 were enrolled with a diagnosis code for RN as the primary cause of ESRD." "58.8% of the patients
  were female, 87.4% white. The mean age at the time of ESRD onset was 47 years (IQR 30-65) and this did not
  significantly vary over the period". "44.5% of patients received renal transplantation at a mean age of 36
  years". Paediatric-onset cases: "mean age 12".
- **Australia (ANZDATA), sex by age**: Stewart JH, et al. Age-related differences in susceptibility of males and
  females to end-stage reflux nephropathy. Clin Nephrol 1995;43(3):165-168. **Abstract only** (no numbers in it):
  "reflux nephropathy is equally common as a cause of end-stage renal failure in males and females from 5 to 24
  years, and over 75 years of age, but between 35 and 64 years renal failure due to this disease is significantly
  more common in women than men."
- **New Zealand, one centre**: Bailey RR, et al. End-stage reflux nephropathy. Ren Fail 1994;16(1):27-35.
  **Abstract only.** "Forty-two of 371 patients (11.3%) entering a dialysis-transplant program had end-stage
  reflux nephropathy"; "18 male and ... 24 female patients"; "6 of [13 under 16 years] having reflux nephropathy".
- **ANZDATA counts** (from Wang 2024 Table S1 above): 878 adults with reflux nephropathy in the never-transplanted
  dialysis group and 1,701 in the transplanted group, 1989-2021. From Bose 2023 Table S1: 3,407 (4.2%) of adults
  whose first KRT was dialysis, 1963-2018.
- **Not found**: a median age or age bands at start of kidney replacement for reflux nephropathy in Australia. The
  UK registry's "Pyelonephritis" group (which contains reflux) is NOT young: incident median 67.7, prevalent 59.3
  (UKRR tables above), presumably because it also holds obstructive and infective disease of older people.

### Glomerulonephritis types at TRANSPLANT, ANZDATA 1985-2013 (Jiang 2018): age and sex by type

Source: Jiang SH, Kennard AL, Walters GD. Recurrent glomerulonephritis following renal transplantation and impact
on graft survival. BMC Nephrol 2018;19:344. <https://doi.org/10.1186/s12882-018-1135-7> (PMC6278033). How read:
full text (PMC XML).

Population: "all renal allografts transplanted for patients with a biopsy proven GN between 1985 and 2013 within
Australia and New Zealand" (first and later transplants), with non-GN transplants as comparator. **Age is at
transplant, and transplanted patients are a younger, selected subset; this is not age at start of dialysis.**

Table 1, age and sex rows verbatim:

| | IgA | MCGN | MN | FSGS | Other GN | Total GN | Non-GN |
|---|---|---|---|---|---|---|---|
| Age (years), median (IQR) | 45 (36-54) | 40 (29-51) | 49 (38-58) | 43 (32-55) | 44 (32-55) | 44 (33-54) | 47 (33-56) |
| Male gender | 1815 (75.8%) | 200 (57.5%) | 235 (76.1%) | 651 (66.8%) | 1891 (58.9%) | 4792 (66.2%) | 4967 (56.5%) |

Column n (from the paper's second table): FSGS 975; IgAN 2393; MCGN 348; MN 309; Other GN 3211. "Other GN" here
includes lupus nephritis, vasculitis and unclassified GN.

**This is the only Australian and New Zealand figure found for the sex split of IgA nephropathy on kidney
replacement: 75.8% male (transplant recipients).**

### Australian general practice (MedicineInsight): age bands by eGFR category, dialysis and transplant excluded

Source: Jun M, Jardine MJ, Perkovic V, Pilard Q, et al. Hyperkalemia and renin-angiotensin aldosterone system
inhibitor therapy in chronic kidney disease: a general practice-based, observational study. PLoS One
2019;14(3):e0213192. <https://doi.org/10.1371/journal.pone.0213192> (PMC6405190). How read: full text (PMC XML
already on disk from an earlier session, re-read now for the age rows).

Population: NPS MedicineInsight general practice data, "all adults (>=18 years) who received a prescription for a
RAASi ... during the study period (1 January 2013 to 1 June 2017) and had CKD, defined as an estimated glomerular
filtration rate (eGFR) <60"; "We excluded participants with end-stage kidney disease (ESKD), defined as having
received chronic dialysis or kidney transplantation at baseline." n = 20,184. **Selection caveat: everyone was
prescribed an ACE inhibitor, ARB or aldosterone antagonist, so this is not all general-practice patients with a
low eGFR.**

Table 1, "Baseline characteristics of the study cohort, overall and by eGFR category", sex and age rows verbatim:

| | Overall n = 20,184 | eGFR 45-59 n = 9,444 (46.8) | 30-44 n = 7,739 (38.3) | 15-29 n = 2,632 (13.0) | <15 n = 369 (1.8) |
|---|---|---|---|---|---|
| Female | 11,009 (54.5) | 5,052 (53.5) | 4,314 (55.7) | 1,468 (55.8) | 175 (47.4) |
| Male | 9,175 (45.4) | 4,392 (46.5) | 3,425 (44.2) | 1,164 (44.2) | 194 (52.6) |
| Age, yr, mean (SD) | 76.9 (9.6) | 75.8 (9.4) | 78.3 (9.0) | 78.1 (10.1) | 69.7 (14.9) |
| 18-29 | 26 (0.1) | 9 (0.1) | 5 (0.1) | 5 (0.2) | 7 (1.9) |
| 30-39 | 88 (0.4) | 25 (0.3) | 32 (0.4) | 18 (0.7) | 13 (3.5) |
| 40-49 | 258 (1.3) | 113 (1.2) | 76 (0.9) | 48 (1.8) | 21 (5.7) |
| 50-59 | 733 (3.6) | 410 (4.3) | 200 (2.6) | 85 (3.2) | 38 (10.3) |
| 60-69 | 2,687 (13.3) | 1,568 (16.6) | 801 (10.3) | 255 (9.7) | 63 (17.1) |
| 70-79 | 6,761 (33.5) | 3,499 (37.0) | 2,412 (31.2) | 731 (27.8) | 119 (32.2) |
| 80 and over | 9,631 (47.7) | 3,820 (40.4) | 4,213 (54.4) | 1,490 (56.6) | 108 (29.3) |
| Indigenous status | 276/16,078 (1.7) | 126/7,653 (1.6) | 92/6,077 (1.5) | 49/2,048 (2.4) | 9/300 (3.0) |

**My arithmetic:** eGFR 15-29 and <15 pooled (n = 3,001): under 60: 235 (7.8%); 60-69: 318 (10.6%); 70-79: 850
(28.3%); 80+: 1,598 (53.2%). The median of the pooled group therefore lies at about 80.

Second Australian general practice source (same data set, 2016): Bezabhe WM, Kitsos A, Saunder T, et al.
Medication prescribing quality in Australian primary care patients with chronic kidney disease. J Clin Med
2020;9(3):783. <https://doi.org/10.3390/jcm9030783> (PMC7141290, on disk). Full text. Indicator 13 denominators,
"patients 18 years or older with eGFR < 30": overall 5146; **age <65 years 724; >=65 years 4422** (so 85.9% were
65 or older, my arithmetic); female 2648, male 2498 (51.5% female). The paper's CKD cohort is confirmed CKD by two
results; whether dialysis patients are excluded is not stated in the passages I re-read.

**My reading for question 4.** Three independent Australian sources agree that people with eGFR below 30 who are
not on dialysis are very old: Tasmania incident stage 4 median 81 (mean 79.3); MedicineInsight eGFR 15-29 mean
78.1 with 57% aged 80+; MedicineInsight eGFR<30 86% aged 65+. The UK kidney-centre CKD G4-G5 median is 77.1. So a
cohort median of 77 for "eGFR below 30 or on dialysis" is plausible AS A WHOLE, provided non-dialysis patients
far outnumber dialysis patients. What is not plausible is the same age for the dialysis subgroup (median about 65)
or for any named glomerular or cystic cause (medians 39 to 66, see the tables above).

### AIHW, "Chronic kidney disease: Australian facts" (web report): no cause-by-age table

Source: Australian Institute of Health and Welfare. Chronic kidney disease: Australian facts. Pages "Treatment of
kidney failure"
(<https://www.aihw.gov.au/reports/chronic-kidney-disease/chronic-kidney-disease/contents/treatment-and-management-of-chronic-kidney-disease/treatment-of-kidney-failure>)
and "How many people are living with CKD"
(<https://www.aihw.gov.au/reports/chronic-kidney-disease/chronic-kidney-disease/contents/how-many-people-are-living-with-ckd>).
How read: **through the summarising fetch tool only; wording and numbers are the tool's report, not seen raw.**
The supplementary data workbook (<https://www.aihw.gov.au/reports/chronic-kidney-disease/chronic-kidney-disease/data>)
was NOT opened.

- Treatment page: causes of new kidney failure are given overall only (diabetes 36%, glomerular disease 19%,
  hypertension 11% in 2024); **no breakdown of cause by age, and no age by cause.** "Of the 3,500 people with
  kidney failure who started KRT in 2024, 53% were aged under 65 and 64% were males." Share of people on KRT who
  are on dialysis (rather than transplanted) by age, Figure 5, 2024: 27% at 0-24; 55.1% at 65-74; 76.1% at 75-84;
  90.6% at 85+. Of all people on KRT at end 2024, "70% (21,200) were aged under 70".
- Prevalence page (ABS National Health Measures Survey 2022-24, adults): stages 4-5 are not reported separately;
  "1.5% (288,260 people) had biomedical signs indicating stage 3b and stages 4 to 5 CKD". Any CKD by age (persons):
  18-44 7.2%; 45-54 9.3%; 55-64 14.8%; 65-74 24.3%; 75+ 44.6%. "80% of adults with stages 3-5 were aged 65 and
  over."

### Lupus nephritis at diagnosis, international inception cohort (Hanly 2016, SLICC)

Source: Hanly JG, O'Keeffe AG, Su L, Urowitz MB, et al. The frequency and outcome of lupus nephritis: results from
an international inception cohort study. Rheumatology (Oxford) 2016;55(2):252-262.
<https://doi.org/10.1093/rheumatology/kev311> (PMC4939728). How read: abstract directly (PMC XML gave the abstract
only); **Table 1 through the summarising fetch tool from the PMC page.**

Population: Systemic Lupus International Collaborating Clinics inception cohort, enrolled within 15 months of SLE
diagnosis, 1827 patients (abstract, direct): "89% females, mean (s.d.) age 35.1 (13.3) years"; "LN occurred in 700
(38.3%) patients: 566/700 (80.9%) at enrolment and 134/700 (19.1%) during follow-up. Patients with nephritis were
younger, more frequently men and of African, Asian and Hispanic race/ethnicity. The estimated overall 10-year
incidence of ESRD was 4.3% ... and with nephritis was 10.1% (95% CI: 6.6%, 13.6%)."

Table 1 at enrolment (via fetch tool):

| | LN patients (n = 566) | Non-LN patients (n = 1261) | All (n = 1827) |
|---|---|---|---|
| Age, mean (s.d.), years | 31.3 (11.9) | 36.9 (13.6) | 35.1 (13.3) |
| Female, n (%) | 477 (84.3) | 1149 (91.1) | 1626 (89.0) |
| Male, n (%) | 89 (15.7) | 112 (8.9) | 201 (11.0) |
| Caucasian, n (%) | 182 (32.2) | 716 (56.9) | 898 (49.2) |

### Lupus kidney failure, Europe (ERA Registry): Derner 2022, ABSTRACT ONLY, no age or sex in it

Derner O, et al. Incidence of kidney replacement therapy and subsequent outcomes among patients with systemic
lupus erythematosus: findings from the ERA Registry. Am J Kidney Dis 2022;79(5):635-645.
<https://doi.org/10.1053/j.ajkd.2021.09.016>. 14 registries, 1992-2016: "1,826 patients commenced KRT for kidney
failure due to SLE, representing an incidence of 0.80 per million population (pmp) per year". The publisher page
refused the fetch tool (HTTP 403); the abstract gives no age or sex.

### ANCA vasculitis, Europe (ERA-EDTA Registry): Hruskova 2015, ABSTRACT ONLY, no age or sex in it

Hruskova Z, et al. Characteristics and outcomes of granulomatosis with polyangiitis (Wegener) and microscopic
polyangiitis requiring renal replacement therapy: results from the ERA-EDTA Registry. Am J Kidney Dis
2015;66(4):613-620. <https://doi.org/10.1053/j.ajkd.2015.03.025>. 12 registries 1993-2012: "2,511 patients with
AAV (1,755, granulomatosis with polyangiitis; 756, microscopic polyangiitis)". No age or sex in the abstract.


## What I looked for and did not find

1. **An Australian table of primary kidney disease by age band for NEW patients (all incident KRT).** ANZDATA
   Chapter 1 of the 44th, 47th and 49th reports and the chapter 1 table workbooks (47th, 49th) hold no such table;
   Chapter 2 (49th) has none either; the First Nations chapter (48th) shows age only in charts. AIHW's CKD web
   report gives cause overall only. The nearest Australian and New Zealand source is Wang 2024 Tables S2 and S3
   (cause group by 20-year band, dialysis-only and transplanted cohorts separately, 1989-2021, two countries
   pooled). The AIHW supplementary data workbook was not opened.
2. **The baseline table of the ANZDATA lupus nephritis paper (Zhang 2016, Kidney Int).** Not in PMC; the
   publisher page and ScienceDirect refused the fetch tool (HTTP 403); a local full-text tool had no copy. Only the
   abstract was read, and it has no age or sex. Someone with journal access should transcribe its Table 1.
3. **The ANZDATA IgA nephropathy paper (Zhang 2016, Nephrology).** Same: Wiley refused (HTTP 403); abstract only
   (3,721 kidney-limited IgAN among 63,297 patients 1971-2012; no age or sex in the abstract). Age at start of
   dialysis for IgA nephropathy in Australia was therefore NOT found; the US median is 44 (IQR 33-57), and ANZDATA
   transplant recipients with IgA have median age 45 at transplant and are 75.8% male.
4. **Age at kidney replacement for reflux nephropathy in Australia.** Only counts (ANZDATA) and a qualitative
   sex-by-age statement (Stewart 1995 abstract) were found. Mean age 47 (IQR 30-65), 58.8% female comes from the
   United States, abstract only.
5. **Age and sex of "other/chronic (unclassified) glomerulonephritis" on its own.** Only the pooled "all other
   GN" figures (median 55, IQR 41-67, 63-64% male) and the transplant-cohort "Other GN" (median 44 at transplant,
   58.9% male).
6. **Sex split of ADPKD on kidney replacement in Australia as a stated figure in an ADPKD paper.** Fernando 2017
   does not report it. Wang 2024 Table S2/S3 gives it: dialysis-only ADPKD 45.6% female, transplanted 43.9% female.
7. **ERA Registry annual report tables of primary renal disease by age group (Table D.2.3).** The report PDF on
   era-online.org refused both curl and the fetch tool (HTTP 403). Not read. The UK Renal Registry table fills
   this role.
8. **USRDS Annual Data Report reference table of incident counts by detailed primary diagnosis with median age
   and percent male.** A search did not surface it and I did not locate the file. O'Shaughnessy 2015 (USRDS
   1996-2011) covers six GN types plus diabetes and ADPKD.
9. **Cause by age for CKD stage 4-5 not on dialysis, as numbers.** CKD.QLD papers (Hoy 2022, already held;
   Mahmood 2017; Hoy 2026) show cause by age only as charts; the text gives diabetic nephropathy and renovascular
   percentages by age band only. The UK registry's CKD G4-G5 chapter gives no cause mix. Not found: any table of
   cause by age restricted to eGFR below 30.
10. **Lupus nephritis age at kidney failure in Aboriginal and Torres Strait Islander people.** Not found. Only
    age at biopsy/diagnosis in small Top End and Far North Queensland series (mean about 30 to 36, 86-87% female).
11. **AusDiab and the ABS National Health Measures Survey 2011-12 age distribution of stage 4-5.** Not opened.
    AIHW (2022-24 survey) reports stage 3b-5 together (1.5%), not stage 4-5 by age.

## Summary by question (my reading; every figure is transcribed above with its source)

**Q1, cause by age.** Best Australian and New Zealand: Wang 2024 (ANZDATA 1989-2021) Tables S2/S3. In the
dialysis-only cohort, people aged 80+ are 4.2% of diabetic nephropathy, 6.5% of glomerular disease, 4.9% of ADPKD,
13.4% of "other" and 14.6% of unknown cause; people under 40 are 12.5% of glomerular disease (1.1% + 11.4%) but
7.1% of diabetic and 4.0% of ADPKD. In the transplanted cohort 41.7% of glomerular disease is under 40. Best table
in the exact form asked (cause mix within each age band, incident): UK Renal Registry 2024, Table 2.4:
glomerulonephritis is 25.2% of causes at 18-34 and falls steadily to 7.8% at 75-84 and 4.9% at 85+; polycystic
disease peaks at 14.2% at 45-54 and is 1.9% at 75-84; diabetes peaks at 35.8% at 55-64; renal vascular disease and
uncertain aetiology rise with age (7.1% and 23.5% at 75-84).

**Q2, age and sex by type at start of kidney replacement** (median age unless stated; % male):

| Cause | Australia and New Zealand (ANZDATA) | United States (USRDS 1996-2011, O'Shaughnessy 2015) |
|---|---|---|
| IgA nephropathy | not found for dialysis start; at transplant 45 (36-54), 75.8% male (Jiang 2018) | 44 (33-57), 67.6% male |
| FSGS | "Age (years)" 59.96 (Table 1) or 50.4 (Table S2), statistic not stated; 67% male (Bose 2023) | 51 (38-65), 61.6% male |
| Membranous | 61 (51-70), 74% male; bands 18-29 3%, 30-39 7%, 40-49 12%, 50-59 25%, 60-69 27%, 70+ 26% (Yang 2019) | 59 (47-71), 66.0% male |
| MPGN | 51 (38-64), 61% male (Wilson 2019) | 53 (41-65), 60.4% male |
| Lupus nephritis | not obtained (Zhang 2016 paywalled); NZ linked data: mean 40, 80% women, 54.3% under 40 (Lao 2023) | 39 (29-50), 18.2% male; mean 40-41, 81.6% female; bands 5-19 6.6%, 20-39 46.3%, 40-59 35.3%, 60+ 11.7% (Costenbader 2011, my % from counts) |
| ANCA vasculitis | mean 60.7 (GPA) and 61.8 (MPA), SD 16.4 and 15.4; 53% and 58% aged 60-79; 61-67% male as printed (Tang 2013) | 66 (54-75), 52.4% male |
| All other GN pooled | 55 (41-67), 63-64% male (Yang 2019; Wilson 2019) | not given |
| ADPKD | median 58 (Fernando 2017); 45.6% female in dialysis-only, 43.9% in transplanted (Wang 2024) | 54 (47-64), 54.0% male; Europe mean 58.0, 52.9% male |
| Reflux nephropathy | not found; 66% of adults with reflux on KRT were in the transplanted group (Wang 2024) | mean 47 (IQR 30-65), 58.8% female (Cornwell 2020, abstract) |
| Diabetic nephropathy | 80+ only 4.2% of dialysis-only cohort (Wang 2024) | 63 (54-72), 52.2% male |

**Q3, lupus nephritis.** At diagnosis: SLICC inception cohort mean 31.3 (SD 11.9), 84.3% female; New Zealand
biopsy series median 38 (range 18-74), 85% female; Royal Darwin mean 30, 86% female, 74% Indigenous; Top End
proliferative series mean 36 in both groups, 87% women among Indigenous patients. At kidney failure: US mean 40-41
(SD 15), 81-82% female, with age-band counts; NZ national linkage mean 40, 80% women, 10-year bands. Indigenous
Australians: incidence of biopsy-proven lupus nephritis about ten times higher (7 vs 0.7, or 5.08 vs 0.47, per
100,000), no age-at-kidney-failure data.

**Q4, age of the whole group.** Dialysis: ANZDATA 2025 prevalent dialysis in Australia, 48.6% under 65 and 26.6%
aged 75+, so a median of about 65-66 (my interpolation); new patients 2025 median 61 (women) and 64 (men). eGFR
below 30 not on dialysis: Tasmania incident stage 4 median 81 (IQR 75-87), mean 79.3, 55.9% women; MedicineInsight
eGFR 15-29 mean 78.1, 56.6% aged 80+; eGFR <15 not on dialysis mean 69.7; UK kidney-centre CKD G4-G5 median 77.1.
A median of about 77 for the combined group is plausible only because the non-dialysis group dominates it.

**Q5.** Kidney-clinic registries give cause by age only as charts; see item 9 above. Usable numbers: CKD.QLD
non-Indigenous patients 32.1% aged 75+, Indigenous 13.7%; those who went on to KRT started at median 58.9
(non-Indigenous) and 55.0 (Indigenous) while those who died without KRT were 77.9; in the Brisbane clinic stage 4
patients under 75 progressed to RRT at 9.8% a year against 0.8% at 75 and over.

## Checks made on these notes

- Sections are in the order the sources were read, not grouped by question; each heading names its question.
- A script matched the numbers of 90-odd transcribed table rows, in order,
  against one line of the downloaded source text (Wang 2024 S2/S3, UKRR Tables 2.4, 3.3 and 5.4, Yang 2019, Lao
  2023, Costenbader 2011, Jun 2019, Hoy 2026, Jiang 2018). All matched. The O'Shaughnessy 2015 and Tang 2013
  tables are one cell per line in the saved page text, so they were checked separately as joined strings; all
  matched.
- NOT machine-checked: the ANZDATA Table 1.5, 2.3 and 2.7 rows (typed from the PDF text shown on screen), the
  Mahmood 2017 and Bose 2023 rows, and everything marked "via fetch tool" or "abstract only" (Jose 2022 Box 1,
  Hanly 2016 Table 1, the AIHW pages).
- The downloaded sources (PMC XML and text, the UK Renal Registry PDF, the ANZDATA chapter 2 PDF and workbook, the
  PLoS supplementary DOCX files) were kept on the session's machine and are not in the repository.

## Mahmood 2017, Figure 1, measured (added by the session, 2026-12-20)

Source: Mahmood U et al., BMC Nephrol 2017;18:372 (above, Question 5), Figure 1: "PRD by Age", seven pie charts,
one for each age band, with no numbers. The image was downloaded from the publisher
(<https://media.springernature.com/full/springer-static/image/art%3A10.1186%2Fs12882-017-0781-5/MediaObjects/12882_2017_781_Fig1_HTML.gif>,
358 by 867 pixels). **How read: by counting the pixels of each slice's colour** within each pie (hue bands for red,
orange, green, cyan, blue, light blue and purple; white, grey and black left out). This is a measurement of a
drawing, not a transcription.

Share of each primary renal diagnosis in each age band, per cent (n is printed on the figure):

| Age | n | Diabetic nephropathy | Renovascular | Glomerulonephritis | Genetic renal disease | Other | Single kidney | Uncertain |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Under 35 | 89 | 6.6 | 5.5 | 27.7 | 32.9 | 21.7 | 2.6 | 3.1 |
| 35-44 | 76 | 11.6 | 10.3 | 25.4 | 16.5 | 28.0 | 3.4 | 4.8 |
| 45-54 | 122 | 20.4 | 14.6 | 20.2 | 11.9 | 25.3 | 4.4 | 3.1 |
| 55-64 | 180 | 28.7 | 17.9 | 13.2 | 5.9 | 24.9 | 5.2 | 4.3 |
| 65-74 | 359 | 19.6 | 44.9 | 5.0 | 2.4 | 20.8 | 3.9 | 3.4 |
| 75-84 | 341 | 14.1 | 52.9 | 3.5 | 3.3 | 18.7 | 3.1 | 4.3 |
| 85 or more | 98 | 7.8 | 68.4 | 1.9 | 2.1 | 10.8 | 3.8 | 5.2 |

**Check against what the text prints** (the only numbers the paper gives): diabetic nephropathy 6.7% under 35
(measured 6.6), 28.3% at 55-64 (28.7) and 8.1% at 85 or more (7.8); renovascular 69.3% at 85 or more (68.4). Over
all ages, weighting each band by its n: renovascular 37.3% (printed 38.4%), diabetic nephropathy 17.2% (printed
17.4%). So the measurement is within about one percentage point. Over all ages glomerulonephritis is 9.8% and
genetic renal disease 7.0% by the same weighting (the text does not print them).

**The session's reading.** In a kidney clinic's patients not on dialysis, a glomerular or genetic cause falls
steeply with age: 61% under 35, 19% at 55-64, 7% at 75-84. The clinic's patients have every stage of kidney
disease and are one metropolitan service's, 98% Caucasian. The slices of the oldest bands are small (2 to 3%), so
their relative error is large.

## AIHW 2021: new kidney failure with and without dialysis or a transplant, by age (added by the session, 2026-12-20)

For issue 129, after the maintainer's ruling on the redrawn examples: "Dialysis should depend on age".

Source: AIHW, *Chronic kidney disease: Australian facts* (web report, "Last updated: 27 May 2026"), page "Treatment
of kidney failure", Figure 1: "Incidence of kidney failure with and without replacement therapy, by age, 2021"
(<https://www.aihw.gov.au/reports/chronic-kidney-disease/chronic-kidney-disease/contents/treatment-and-management-of-chronic-kidney-disease/treatment-of-kidney-failure>).
Its source line: "Kidney and Diabetes Data Integration (KADDI) project - linked data from the Australia and New
Zealand Dialysis and Transplant Registry and AIHW National Mortality Database and National Death Index". **How
read: the figure's data in the page's own markup, downloaded by the session on 2026-12-20.** The section of this
note headed "AIHW, Chronic kidney disease: Australian facts (web report): no cause-by-age table" looked on the same
report for a cause by age and did not transcribe this figure.

| Age group (as printed) | With replacement therapy, per 100,000 | Without, per 100,000 |
|---|---:|---:|
| <55 | 5.6 | 0.4 |
| 55-65 | 22.6 | 4 |
| 65-74 | 36.7 | 13.1 |
| 75+ | 32.7 | 145.3 |
| All ages | 12.5 | 12.6 |

The page's text: "For each person who started KRT in 2021, there was one person with kidney failure who did not
receive KRT. The probability of not receiving KRT increases sharply from age 75. In 2021, the incidence of people
not receiving KRT increased from 13 per 100,000 population in those aged 65–74, to 145 per 100,000 in those aged 75
and over (Figure 1)."

**The session's reading.** The treated share of new kidney failure is the first rate over the sum of the two: 0.93
under 55, 0.85 at 55 to 64 (printed "55-65"), 0.74 at 65 to 74, 0.18 at 75 and over, and 0.50 over all ages. A case
without replacement therapy is one found in the death records and not in the registry, so the shares are of people
whose kidneys failed, counted once, and not of people living with stage 5.

**What was built from it** (`[conditions.haemodialysis]`, `prevalence.dialysis_share`): the share of patients at
stage 5 when the history starts who are on dialysis, by the patient's age today; it was 0.5 at every age.

**Measured, before and after** (400,000 draws of the conditions, seed 4; ANZDATA's people on dialysis at the end of
2025, Table 2.7 above, in the last column):

| | Before | After | ANZDATA |
|---|---:|---:|---:|
| Median age on dialysis | 77 | 69 | about 65 |
| Under 65 | 12.5% | 29.7% | 48.6% |
| 65 to 74 | 24.8% | 42.9% | 24.8% |
| 75 and over | 62.7% | 27.4% | 26.6% |
| Share of patients at stage 5 on dialysis | 50% | 42% | |
| On dialysis per million adults | 1,452 | 1,222 | 989 (its rates by age, on the cohort's ages) |

What is left: 14% of the cohort's patients at stage 5 are under 65 (164 of 1,158), so no share can bring the dialysis
patients under 65 to the registry's half. The eGFR category of a patient with kidney disease does not depend on
age, and nobody has a transplant (issue 127).
