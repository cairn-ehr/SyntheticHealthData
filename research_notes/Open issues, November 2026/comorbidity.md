# Comorbidity among the cohort's sixteen chronic conditions: what published sources say

Research note, 25 December 2026, on how often the cohort's sixteen adult chronic conditions occur together. By a
research agent of a Claude Code session; every source was opened that day and nothing is from memory. Anything marked
"my calculation" is the agent's arithmetic on the source's figures, shown in full. The note sets out what the figures
are. It does not choose the cohort's parameters: that is the maintainer's call. It extends section 5 of
`conditions_and_treatment.md` and checks that section's figures against the same ABS table. Section 1.4 was added
later the same day by the session itself, from a workbook the maintainer downloaded; it changes points 7 and 10 of
"Read this first".

## How to read the tables

"How read" uses three values.

- **full text**: I downloaded the document itself (PDF converted with `pdftotext`, the Excel data cube read cell by
  cell, the raw HTML of the page, or the article's full text from PubMed Central) and read the words directly. Quotes
  in double quotes are exact. Where only the abstract of a paper was open to me the cell says **full text (abstract
  only)**: the abstract was read directly and quoted exactly, the tables of the paper were not seen.
- **web page via tool**: read through a summarising fetch tool. Wording is not quoted.
- **snippet only**: search-result text, not opened. Not verified.

Three things to keep in mind for every figure.

1. **Ratio at the same age.** The cohort's factor f is a prevalence ratio at the same age and sex: P(X given Y)
   divided by P(X given not Y). "PR" below means that. An odds ratio (OR) is larger than the PR when X is common:
   for X at 25% to 45% prevalence an OR of 2.5 is a PR of about 1.7 to 2.0. Section 5 of the earlier note reported
   odds ratios.
2. **Crude figures overstate.** A ratio across all adults mixes the effect of age with the link itself. The ABS
   table shows it: heart, stroke and vascular disease given diabetes is 5.6 across all ages, 4.3 at 45 to 64 and
   1.8 at 65 and over. Figures are marked crude, within an age band, age-standardised or matched.
3. **Who says so.** "Self-report" is a survey answer. "GP record" is a diagnosis or condition flag in general
   practice records, or a GP filling in a form from the record. "Measured" is a blood, urine or blood pressure
   result. Recorded and self-reported prevalence differ a lot for some conditions: only 7.4% of adults with measured
   CKD said they had kidney disease (AIHW, section 4).

The ABS website was offline on the day ("expected to be back online from 9am 4 January 2027"). The two ABS data cubes
were read from the Internet Archive copies of the ABS files (captured 2026). ABS tables not already archived, and
the ABS mental health survey tables used by the earlier note, could not be re-opened.

The downloaded files and the scripts that read them were not kept. Every quote can be checked at its URL.

## Read this first

All rows are detailed in the sections that follow. "The cohort" figures are those given in the brief.

1. **Hypertension with type 2 diabetes is the largest missing link.** The cohort gives 26% of people with diabetes
   hypertension. Australian sources give 61.4% (GP record, 69,718 people with type 2 diabetes, mean age 66), 60%
   against 28% without diabetes (measured or treated, AusDiab 1999 to 2000, age-standardised: ratio 2.1), 64.8%
   against 41.9% (self-report, age 50 and over: PR 1.55, adjusted OR 2.4), and 67% to 84% on blood pressure treatment
   (NEFRON, general practice, 2005). England, matched on age, sex and practice: 52.0% against 28.4% (PR 1.83). One
   recent Australian figure points the other way in strength: measured blood pressure of 140/90 or more in 2022 to
   2024 was 35.4% with diabetes against 21.9% without (age-standardised), a difference AIHW calls not statistically
   significant. That measure counts a treated, controlled person as not hypertensive.
2. **Dyslipidaemia with type 2 diabetes is also absent.** Measured dyslipidaemia 81.2% against 56.7% (Australia
   2022 to 2024, age-standardised: 1.4). Recorded hyperlipidaemia 23.9% against 12.9% (England, matched: 1.85).
   Lipid-lowering medicine in 63.9% of people with type 2 diabetes in Australian general practice (2005).
3. **CKD with hypertension: the current factor 1.5 is below every source.** MedicineInsight (GP records plus
   laboratory results): CKD in 6.24% of people with hypertension against 2.18% without, age-sex standardised (2.9).
   78.5% of people with laboratory-confirmed CKD had hypertension recorded (my calculation from the paper's counts),
   which is the "80%" on the issue list. Scotland: adjusted OR 3.99.
4. **CKD with diabetes: the current factor 2.0 is at the low end.** 2.25 (MedicineInsight, age-sex standardised),
   2.9 (Australia 2022 to 2024, measured CKD, age-standardised, read as diabetes given CKD), 2.5 at 45 to 64 and 4.0
   at 65 and over (ABS self-report), adjusted OR 3.40 (Scotland).
5. **CKD has no link to heart disease or atrial fibrillation in the cohort.** Sources: cardiovascular disease 2.4
   and atrial fibrillation 2.0 (MedicineInsight, age-sex standardised), heart, stroke and vascular disease 1.9
   (Australia 2022 to 2024, age-standardised), heart failure adjusted OR 3.45 (Scotland).
6. **Heart failure.** BEACH (GP report, patients aged 45 and over with heart failure): hypertension 66.7%,
   osteoarthritis 65.1%, ischaemic heart disease 51.3%, hyperlipidaemia 38.9%, atrial fibrillation 37.7%, GORD
   28.5%, type 2 diabetes 28.2%, depression 25.6%, COPD 22.8%, chronic back pain 21.9%, chronic renal failure 21.7%,
   osteoporosis 20.1%. The paper gives no figure for patients of the same age without heart failure, so no ratio
   can be worked out from it. Links with COPD and CKD are absent from the cohort.
7. **The earlier note's figures were odds ratios; the cohort's factor is a prevalence ratio.** Recomputed as PR from
   the same ABS table: mental and behavioural condition given back problems 1.7 to 2.0 (factor in use 2.5); given
   arthritis 1.7 to 2.05 (2.3); COPD given asthma 8.5 at 45 to 64 and 4.5 at 65 and over (5.0), and read the other
   way, asthma given COPD, 5.0 and 3.8; COPD given heart, stroke and vascular disease 4.7 and 2.1 (2.3 for
   ischaemic heart disease); osteoporosis given arthritis 1.8 and 1.2 (1.5). Anxiety given depression: the earlier
   note's figures (7.6%, 17.2%, both 5.0%) give a PR of 5.0 (my calculation), against a factor of 8.0 and an OR of
   12.6. **The AIHW data tables (section 1.4) put two of these differently.** They name depression and anxiety, not
   the wide group, at the same age and sex: depression given back problems is 2.2 to 2.6 at 25 to 64, which is the
   factor in use (2.5) and not below it; anxiety given depression is 4.8 and 5.4 in women and 7.9 and 7.8 in men (a
   factor of 8.0). Depression given osteoarthritis is not in those tables.
8. **Mental health conditions go with every physical condition, not only pain.** ABS 2022, same age band: PR of a
   mental and behavioural condition is 1.3 to 2.1 given diabetes, heart disease, COPD, asthma, kidney disease or
   osteoporosis.
9. **Nearly every pair in the ABS table is positive, and ratios fall with age.** Of the 72 off-diagonal PRs at 65
   and over among the nine non-cancer groups, all but four are above 1. Ratios at 45 to 64 are usually larger than
   at 65 and over. A single factor for all ages will not reproduce both.
10. **Counts.** ABS 2022 (ten condition groups): share with 0, 1, 2, 3 or more is 54.6/31.5/10.4/3.4 at 15 to 44,
    40.3/29.4/17.6/12.7 at 45 to 64 and 21.0/28.7/23.5/26.7 at 65 and over. If the ten groups were independent
    within each band the shares would be 48.9/39.8/10.2/1.2, 29.3/40.4/22.5/7.8 and 13.1/31.6/31.3/23.9 (my
    calculation): the real distribution has more people with none and more with three or more. AIHW's count of 72
    conditions from the same survey (section 2) has 0, 1, 2 or more at 41.3/25.6/33.1 at 25 to 44, 26.4/26.0/47.6
    at 45 to 64 and 12.2/19.4/68.4 at 65 and over. On both lists the share with exactly one condition is 19% to
    32% in each of the three adult age bands.
11. **Not found**: an Australian same-age ratio for dyslipidaemia with hypertension, for atrial fibrillation with
    anything except CKD, for GORD or hypothyroidism with anything, and the count of conditions by age from
    MedicineInsight. See "Not found".

---

## Summary table of pairs

Read each row as: X is this many times as common in people with Y as in people without Y. "P/P" is P(X given Y) /
P(X given not Y) in per cent. ABS rows are my calculation from Table 16.3 (method in section 1.1). ABS condition
groups are wider than the cohort's conditions: "arthritis" is all arthritis, "heart disease" is heart, stroke and
vascular disease, "mental" is any mental or behavioural condition, "kidney" is self-reported kidney disease,
"diabetes" is all types, "back" is back problems.

| Condition X | given Y | Ratio at the same age (P/P) | Age band | Measure | Australian? | Source |
|---|---|---|---|---|---|---|
| Hypertension | type 2 diabetes | 61.4% of people with type 2 diabetes; no comparison group | adults, mean 66 | GP record | yes | [Chiang 2020][chiang] |
| High blood pressure (140/90 or more, or treated) | diabetes | 2.1 (60 / 28) | 25 and over, age-standardised | measured | yes, 1999 to 2000 | [AIHW 2008][daf08] |
| High blood pressure (140/90 or more only) | diabetes | 1.6 (35.4 / 21.9), not significant | 18 and over, age-standardised | measured | yes, 2022 to 2024 | [AIHW diabetes risk factors][aihwdmrisk] |
| High blood pressure | diabetes | PR 1.55 (64.8 / 41.9); adjusted OR 2.4 | 50 and over, crude within band | self-report | yes | [Islam 2014][islam] |
| Hypertension | type 2 diabetes | 1.83 (52.0 / 28.4) | 16 and over, matched on age and sex | GP record | no, England | [Zghebi 2020][zghebi] |
| Dyslipidaemia | diabetes | 1.4 (81.2 / 56.7) | 18 and over, age-standardised | measured | yes | [AIHW diabetes risk factors][aihwdmrisk] |
| Hyperlipidaemia | type 2 diabetes | 1.85 (23.9 / 12.9) | matched on age and sex | GP record | no, England | [Zghebi 2020][zghebi] |
| Dyslipidaemia | hypertension | not found | | | | |
| CKD | hypertension | 2.9 (6.24 / 2.18) | adults, age-sex standardised | laboratory CKD, GP-record hypertension | yes | [Radford 2019][radford] |
| CKD | diabetes | 2.25 (7.65 / 3.40) | adults, age-sex standardised | laboratory CKD, GP-record diabetes | yes | [Radford 2019][radford] |
| Diabetes | CKD | 2.9 (13.5 / 4.6) | 18 and over, age-standardised | measured | yes | [AIHW CKD risk factors][aihwckdrisk] |
| Kidney disease | diabetes | 2.5 (1.8 / 0.7) at 45 to 64; 4.0 (8.7 / 2.2) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| CKD | cardiovascular disease | 2.4 (7.95 / 3.33) | adults, age-sex standardised | laboratory CKD, GP record | yes | [Radford 2019][radford] |
| Heart, stroke and vascular disease | CKD | 1.9 (9.0 / 4.7) | 18 and over, age-standardised | measured CKD, self-reported heart disease | yes | [AIHW CKD risk factors][aihwckdrisk] |
| Kidney disease | heart disease | 5.4 (3.4 / 0.6) at 45 to 64; 3.0 (6.9 / 2.3) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| CKD | heart failure | adjusted OR 3.45 (read as heart failure given CKD) | 25 and over, adjusted for age, sex, deprivation | GP record | no, Scotland | [MacRae 2021][macrae] |
| CKD | atrial fibrillation | 2.0 (7.59 / 3.81) | adults, age-sex standardised | laboratory CKD, GP record | yes | [Radford 2019][radford] |
| Atrial fibrillation | hypertension, heart failure, ischaemic heart disease | no Australian ratio found; UK Biobank, read the other way round: hypertension 1.7 (44.8 / 26.5), coronary heart disease 2.6 (11.8 / 4.5), heart failure 19 (2.7 / 0.14) given atrial fibrillation | 40 to 70, crude | self-report | no, UK | [Jani 2018][jani] |
| Atrial fibrillation | type 2 diabetes | 1.5 (5.5 / 3.6) | matched on age and sex | GP record | no, England | [Zghebi 2020][zghebi] |
| Heart failure | type 2 diabetes | 2.2 (3.5 / 1.6) | matched on age and sex | GP record | no, England | [Zghebi 2020][zghebi] |
| Heart failure | ischaemic heart disease, atrial fibrillation, hypertension, COPD, CKD | shares only: 51.3%, 37.7%, 66.7%, 22.8%, 21.7% of patients with heart failure | 45 and over | GP report | yes | [Taylor 2017][taylor] |
| Heart disease | diabetes | 4.3 (21.4 / 4.9) at 45 to 64; 1.8 (31.4 / 17.7) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Diabetes | heart, stroke and vascular disease | 3.2 (16.2 / 5.0) | 18 and over, age-standardised | measured diabetes, self-reported heart disease | yes | [AIHW HSVD risk factors][aihwhsvdrisk] |
| Myocardial infarction | type 2 diabetes | 2.1 (3.7 / 1.8) | matched on age and sex | GP record | no, England | [Zghebi 2020][zghebi] |
| Heart disease | COPD | 4.2 (23.8 / 5.7) at 45 to 64; 1.8 (34.0 / 18.8) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| COPD | heart disease | 4.7 (11.8 / 2.5) at 45 to 64; 2.1 (12.0 / 5.8) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| COPD | asthma | 8.5 (13.9 / 1.6) at 45 to 64; 4.5 (22.4 / 4.9) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Asthma | COPD | 5.0 (52.9 / 10.6) at 45 to 64; 3.8 (37.7 / 9.9) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Back problems | arthritis | 1.9 (36.9 / 19.3) at 45 to 64; 1.9 (37.2 / 19.5) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Mental condition | back problems | 1.7 (49.3 / 28.4) at 15 to 44; 2.0 (44.8 / 22.1) at 45 to 64; 1.7 (34.1 / 19.9) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Back problems | osteoarthritis | 1.9 (33.3 / 17.7) women 45 to 64; 1.8 (45.2 / 25.1) men 65+; 1.7 (36.1 / 20.7) women 65+ | same sex, within band | self-report | yes | [AIHW data tables][aihwmmdata], section 1.4 |
| Depression | back problems | 2.4 (24.0 / 9.9) men 25 to 44; 2.2 (29.0 / 13.2) women 25 to 44; 2.6 (27.6 / 10.7) men 45 to 64 | same sex, within band | self-report | yes | [AIHW data tables][aihwmmdata], section 1.4 |
| Mental condition | arthritis | 2.05 (45.2 / 22.0) at 45 to 64; 1.7 (30.9 / 18.1) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Mental condition | diabetes | 1.6 (41.4 / 26.1) at 45 to 64; 1.3 (28.9 / 22.8) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Depression | type 2 diabetes | 1.6 (12.4 / 7.7) | matched on age and sex | GP record | no, England | [Zghebi 2020][zghebi] |
| Mental condition | heart disease | 1.85 (48.2 / 26.0) at 45 to 64; 1.4 (31.3 / 21.9) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Mental condition | COPD | 1.8 (49.1 / 26.7) at 45 to 64; 1.9 (41.7 / 22.5) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Mental condition | asthma | 1.7 (49.5 / 28.9) at 15 to 44; 1.5 (39.1 / 25.8) at 45 to 64; 1.5 (34.2 / 22.4) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Anxiety | depression | PR 5.0 (65.8 / 13.2); OR 12.6 | 16 to 85, crude | diagnostic interview, 12-month disorders | yes | earlier note, section 5 (ABS mental health survey, not re-opened) |
| Anxiety | depression | 7.9 (71.4 / 9.1) men 25 to 44; 4.8 (84.4 / 17.6) women 25 to 44; 7.8 (71.7 / 9.1) men 45 to 64; 5.4 (70.8 / 13.1) women 45 to 64 | same sex, within band | self-report (anxiety includes "feeling anxious nervous or tense") | yes | [AIHW data tables][aihwmmdata], section 1.4 |
| Anxiety | back problems | 1.9 (28.1 / 14.5) men 25 to 44; 1.8 (44.1 / 25.0) women 25 to 44; 2.6 (33.9 / 13.1) men 45 to 64; 2.3 (40.6 / 18.0) women 45 to 64 | same sex, within band | self-report | yes | [AIHW data tables][aihwmmdata], section 1.4 |
| Anxiety | osteoarthritis | 2.1 (40.5 / 19.0) women 45 to 64 | same sex, within band | self-report | yes | [AIHW data tables][aihwmmdata], section 1.4 |
| Anxiety | asthma | 2.0 (49.4 / 24.8) women 25 to 44 | same sex, within band | self-report | yes | [AIHW data tables][aihwmmdata], section 1.4 |
| Osteoporosis | arthritis | 1.8 (5.5 / 3.0) at 45 to 64; 1.2 (15.7 / 13.2) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Osteoporosis | COPD | 1.4 (19.7 / 13.9) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| Osteoporosis | diabetes | 0.85 (12.4 / 14.7) at 65+ | within band | self-report | yes | [ABS Table 16.3][abs16] |
| GORD symptoms | asthma | pooled OR 5.5; prevalence 59.2% against 38.1% | mixed | symptoms | no | [Havemann 2007][havemann] |
| GORD (new diagnosis) | COPD | relative risk 1.46 | matched on age and sex | GP record | no, UK | [García Rodríguez 2008][garcia] |
| GORD | osteoarthritis | not found as a ratio; 17.6% of heart failure patients had both | | | | [Taylor 2017][taylor] |
| Hypothyroidism | type 2 diabetes | 1.4 (6.7 / 4.7) | matched on age and sex | GP record | no, England | [Zghebi 2020][zghebi] |
| Depression | hypothyroidism | OR 1.30 | mixed | laboratory or coded | no | [Bode 2021][bode] |

---

## 1. Pairwise figures

### 1.1 ABS National Health Survey 2022, Table 16.3 (self-report, by age band)

Table 16.3 gives, for each of ten condition groups (rows), the percentage who also have each other group (columns),
and a "Total persons" row with the prevalence of each group, for persons, males and females at 15 to 44, 45 to 64
and 65 and over. From those cells the prevalence in people without Y follows. My calculation, for every pair:

    P(X | not Y) = (P(X) - P(X | Y) x P(Y)) / (1 - P(Y));     PR = P(X | Y) / P(X | not Y)

Example, heart disease given diabetes at 45 to 64: P(X | Y) = 21.4 (row "Diabetes mellitus", column "Heart, stroke
and vascular disease", row 89), P(X) = 6.3 and P(Y) = 8.3 (row 94). P(X | not Y) = (6.3 - 21.4 x 0.083) / 0.917 =
4.9. PR = 21.4 / 4.9 = 4.3.

| What the source says | Source | How read | Confidence and why |
|---|---|---|---|
| The ten groups are "arthritis, asthma, back problems (dorsopathies), cancer (malignant neoplasms), chronic obstructive pulmonary disease (COPD), diabetes mellitus, heart, stroke and vascular disease, kidney disease, mental and behavioural conditions and osteoporosis". Hypertension, high cholesterol, GORD and thyroid conditions are not columns. | [ABS NHS 2022, Table 16.3][abs16], footnote (a), row 159 | full text | High. This is why the table cannot give hypertension or dyslipidaemia with diabetes. |
| Arthritis "Includes rheumatoid arthritis, osteoarthritis, other and type unknown." Heart, stroke and vascular disease "Includes angina, heart attack, other ischaemic heart diseases, stroke and other cerebrovascular diseases, oedema or heart failure, and diseases of the arteries, arterioles and capillaries." Diabetes "Includes Type 1 and Type 2 diabetes mellitus, and type unknown." Osteoporosis "Includes osteopenia." Mental conditions are "self-reported mental and behavioural conditions only". | [ABS Table 16.3][abs16], footnotes (c), (f), (g), (h), (i), (j) | full text | High for the wording. The groups are wider than the cohort's conditions. |
| "Cells in this table containing data have been randomly adjusted to avoid the release of confidential data." | [ABS Table 16.3][abs16], row 158 | full text | High. Small cells are noisy. |
| Margins of error (95%) for the comorbidity cells at 45 to 64 are about 1 to 9 percentage points in the rows for the common groups (arthritis, asthma, back, diabetes, heart disease, mental), 5 to 13 in the COPD and osteoporosis rows and 7 to 20 in the kidney disease row; several cells are "np". At 65 and over they are about 1 to 7 points, COPD row 4 to 9, kidney row 5 to 12. | [ABS Table 16.4][abs16], rows 84 to 94 and 121 to 131 | full text | High. Ratios built on the kidney, COPD, cancer and osteoporosis rows at 45 to 64 are unreliable. |

Prevalence ratio of the column condition given the row condition, persons, **45 to 64** (my calculation; prevalence
of each group in the band: arthritis 23.2, asthma 11.9, back 23.4, COPD 3.1, diabetes 8.3, heart 6.3, kidney 0.8,
mental 27.4, osteoporosis 3.6):

| given Y / X | Arthritis | Asthma | Back | COPD | Diabetes | Heart | Kidney | Mental | Osteoporosis |
|---|---|---|---|---|---|---|---|---|---|
| Arthritis | | 1.79 | 1.91 | 3.64 | 1.63 | 2.05 | 2.87 | 2.05 | 1.82 |
| Asthma | 1.63 | | 1.67 | 8.47 | 1.74 | 2.12 | 0.59 | 1.51 | 2.03 |
| Back | 1.92 | 1.86 | | 3.67 | 1.27 | 2.30 | 0.84 | 2.03 | 2.73 |
| COPD | 2.32 | 5.00 | 2.33 | | 1.16 | 4.15 | 1.93 | 1.84 | 1.35 |
| Diabetes | 1.47 | 1.69 | 1.20 | 1.18 | | 4.34 | 2.54 | 1.58 | 0.88 |
| Heart | 1.73 | 1.98 | 1.85 | 4.69 | 4.05 | | 5.44 | 1.85 | 2.53 |
| Kidney | 1.97 | 0.63 | 0.90 | 1.92 | 2.23 | 4.32 | | 1.35 | 9.27 |
| Mental | 2.19 | 1.70 | 2.14 | 2.60 | 1.89 | 2.47 | 1.60 | | 2.03 |
| Osteoporosis | 1.58 | 1.88 | 2.02 | 1.41 | 0.90 | 2.44 | 12.57 | 1.64 | |

Persons, **65 and over** (prevalence: arthritis 44.6, asthma 11.8, back 27.4, COPD 7.0, diabetes 15.8, heart 19.9,
kidney 3.2, mental 23.8, osteoporosis 14.3):

| given Y / X | Arthritis | Asthma | Back | COPD | Diabetes | Heart | Kidney | Mental | Osteoporosis |
|---|---|---|---|---|---|---|---|---|---|
| Arthritis | | 1.60 | 1.91 | 1.81 | 1.59 | 1.50 | 1.56 | 1.71 | 1.19 |
| Asthma | 1.31 | | 1.34 | 4.53 | 1.21 | 1.51 | 1.95 | 1.53 | 1.45 |
| Back | 1.58 | 1.43 | | 1.79 | 1.15 | 1.57 | 1.38 | 1.71 | 1.27 |
| COPD | 1.36 | 3.83 | 1.52 | | 1.28 | 1.80 | 2.40 | 1.86 | 1.42 |
| Diabetes | 1.33 | 1.23 | 1.13 | 1.32 | | 1.77 | 4.01 | 1.27 | 0.85 |
| Heart | 1.30 | 1.59 | 1.48 | 2.08 | 1.84 | | 3.03 | 1.43 | 1.11 |
| Kidney | 1.25 | 1.76 | 1.25 | 2.24 | 2.82 | 2.22 | | 1.58 | 0.68 |
| Mental | 1.43 | 1.66 | 1.65 | 2.27 | 1.29 | 1.45 | 1.90 | | 1.36 |
| Osteoporosis | 1.12 | 1.46 | 1.21 | 1.46 | 0.84 | 1.10 | 0.65 | 1.31 | |

At **15 to 44** most cells for the conditions of later life are zero or suppressed. The usable ones (my
calculation): mental condition given back problems 1.73 (49.3 / 28.4), given asthma 1.71 (49.5 / 28.9), given
arthritis 1.46 (44.9 / 30.7), given diabetes 1.19 (36.9 / 31.1); back problems given arthritis 2.22 (28.3 / 12.7);
asthma given back problems 1.65 (16.7 / 10.1); COPD given asthma 7.4 (5.2 / 0.7).

The same pairs across **all ages** (crude) are much larger, for example arthritis given diabetes 3.2, heart disease
given diabetes 5.6, heart disease given arthritis 5.3, against 1.3 to 1.5, 1.8 to 4.3 and 1.5 to 2.05 within the
two older bands. The table also has male and female rows for each band; they were read but are not set out here.

Confidence in the ABS-derived ratios: medium for the common groups (arthritis, back, mental, asthma, diabetes, heart
disease at 65 and over), low for kidney disease, and for COPD and osteoporosis at 45 to 64. The age bands are 20
years wide or open-ended, so some age effect remains inside each band and each ratio is somewhat above the true
same-age ratio.

### 1.2 Australian general-practice records and measured surveys

| What the source says | Source | How read | Confidence and why |
|---|---|---|---|
| Laboratory-confirmed CKD ("two eGFR results <60 mL/min per 1.73 m2 at least 90 days apart, and/or presence of albuminuria for >90 days") in 59,309 of 1,309,511 current adult patients (4.53%). Age-sex adjusted prevalence of CKD: in patients with diabetes "7.65% (7.19–8.11)" against "3.40% (3.04–3.76)" with no diabetes; hypertension "6.24% (5.52–6.96)" against "2.18% (1.78–2.58)"; atrial fibrillation "7.59% (6.84–8.34)" against "3.81% (3.44–4.19)"; cardiovascular disease "7.95% (6.93–8.94)" against "3.33% (2.95–3.72)"; anxiety "4.67% (4.22–5.12)" against "3.98% (3.61–4.33)". Ratios 2.25, 2.86, 1.99, 2.39, 1.17 (my calculation). | [Radford et al, Nephrology 2019;24:1017, Table 3][radford] (MedicineInsight, 329 practices, 2016). DOI 10.1111/nep.13537 | full text | High for the figures. Hypertension, diabetes, atrial fibrillation and cardiovascular disease are MedicineInsight condition flags (GP record); CKD is from pathology results. Standardised to the Australian population, so close to a same-age ratio. People never tested cannot be found to have CKD, and people with diabetes are tested more (67.7% had an eGFR that year against 42.1%), which inflates the diabetes ratio somewhat. |
| Adults with measured CKD against adults without, age-standardised: diabetes 13.5% (CI 9.3 to 17.8) against 4.6% (3.8 to 5.5); self-reported heart, stroke and vascular disease 9% (5.9 to 12.2) against 4.7% (3.9 to 5.5); uncontrolled high blood pressure 31.9% (26 to 37.9) against 20.9% (19 to 22.8); dyslipidaemia 68.8% (59.6 to 78) against 56.5% (54.1 to 58.9). Text: "2.9 times as high for diabetes", "1.9 times as high for heart, stroke or vascular disease", "1.5 times as high for uncontrolled high blood pressure", "1.2 times as high for dyslipidaemia". Crude: diabetes 18%, heart, stroke or vascular disease 17%, uncontrolled high blood pressure 38%, dyslipidaemia 76%. | [AIHW, Chronic kidney disease: Australian facts, Risk factors][aihwckdrisk] (National Health Measures Survey 2022 to 2024) | full text | High for the figures; wide intervals. Read in the direction "Y given CKD". "Uncontrolled high blood pressure" is a measured reading, not a diagnosis of hypertension: a treated, controlled person is not counted. |
| Adults with diabetes against adults without, age-standardised: high blood pressure 35.4% (CI 19.1 to 51.6) against 21.9% (20.1 to 23.7); dyslipidaemia 81.2% (69.0 to 93.3) against 56.7% (54.4 to 58.9). "High blood pressure is defined as measured systolic blood pressure of 140 mmHg or more, or diastolic blood pressure of 90 mmHg or more." "Although a higher proportion of people with diabetes had high blood pressure than those without diabetes, the difference was not statistically significant." | [AIHW, Diabetes: Australian facts, Diabetes risk factors][aihwdmrisk] (NHMS 2022 to 2024) | full text | High for the figures. Not a measure of diagnosed hypertension (see above), and the interval for people with diabetes is 19 to 52. |
| Adults with self-reported heart, stroke and vascular disease against adults without, age-standardised: diabetes 16.2% (CI 9.6 to 22.7) against 5% (4.2 to 5.8); dyslipidaemia 72.6% (52.5 to 92.7) against 57.2% (55.0 to 59.3); uncontrolled high blood pressure 22.4% (16.5 to 28.4) against 22.2% (21.4 to 23.0). "rates of diabetes were 3.2 times as high". | [AIHW, Heart, stroke and vascular disease: Australian facts, Risk factors][aihwhsvdrisk] (NHMS 2022 to 2024) | full text | High for the figures. Heart disease is self-reported; blood pressure is the measured reading. |
| Share of adults (18 and over) with each combination, measured CKD and diabetes, self-reported heart, stroke and vascular disease (HSVD): diabetes only 3.3%, diabetes and CKD 1.8%, diabetes and HSVD 0.8%, CKD and HSVD 1.7%, all three 0.7%; any of the three 21%; exactly one 16%. CKD in all: 14.2%. From these (my calculation): CKD only 14.2 - 1.8 - 1.7 - 0.7 = 10.0; HSVD only 2.7; diabetes 6.6; HSVD 5.9. P(CKD given diabetes) = 2.5 / 6.6 = 38% against (10.0 + 1.7) / 93.4 = 12.5% (crude ratio 3.0). P(HSVD given diabetes) = 1.5 / 6.6 = 23% against 4.4 / 93.4 = 4.7% (crude 4.8). P(CKD given HSVD) = 2.4 / 5.9 = 41% against 11.8 / 94.1 = 12.5% (crude 3.2). | [AIHW, Comorbidity of diabetes][aihwdmco]; [Comorbidity of chronic kidney disease][aihwckdco]; [Comorbidity of heart, stroke and vascular disease][aihwhsvdco]; [How many people are living with CKD][aihwckdprev] (NHMS 2022 to 2024) | full text | High for the published shares; medium for my derived shares (rounded inputs). Crude across all adults, so the ratios overstate; the age-standardised ones are in the rows above. |
| "People with diabetes (60%) had much higher rates of high blood pressure compared with people without diabetes (28%)." Males 62% and 31%, females 60% and 26%. High blood pressure is 140/90 or more or "receiving medication for high blood pressure". Notes to Figure 3.8: "Based on measured data." "Directly age-standardised to the 2001 Australian population." High total cholesterol "56% of males and 63% of females with diabetes" against "53% of males and 51% of females without diabetes"; low HDL cholesterol "47% in males and 15% in females with diabetes compared with 17% and 4%"; high triglycerides "59% of males and 50% of females with diabetes compared with 23% of males and 15% of females without diabetes". | [AIHW, Diabetes: Australian facts 2008, chapter 3, pp 30 to 32][daf08] (AIHW analysis of AusDiab 1999 to 2000, age 25 and over) | full text | High for the figures; old (1999 to 2000). The only Australian age-standardised comparison found that counts treated people as hypertensive. Ratio 2.1 (my calculation). |
| 4,574 members of National Seniors Australia aged 50 and over, mean age 69.3, doctor-told conditions. High blood pressure 2,047, diabetes 563, both 365: observed 7.98 per 100, expected 5.51, observed/expected 1.45, crude OR 2.5 (2.1–3.1), adjusted OR 2.4 (2.0–2.9). Other pairs (observed/expected; adjusted OR): high blood pressure and arthritis 1.16; 1.4. High blood pressure and heart disease 1.18; 1.1. Arthritis and depression including anxiety 1.41; 1.9. Arthritis and osteoporosis 1.39; 1.3. Asthma or hay fever and arthritis 1.36; 1.6. High blood pressure and depression 1.09; 1.2. | [Islam et al, PLoS One 2014;9:e83783, Tables 1 and 2][islam]. DOI 10.1371/journal.pone.0083783 | full text | Medium. Self-report, 45.7% response, better educated than average. PRs by my calculation from the counts: high blood pressure given diabetes 365/563 = 64.8% against (2047 - 365)/(4574 - 563) = 41.9%, PR 1.55; arthritis given depression 49.1% against 32.7%, 1.50; osteoporosis given arthritis 16.1% against 9.2%, 1.75; heart disease given high blood pressure 18.6% against 13.6%, 1.37. Crude within the 50 and over band; the ORs are adjusted for age and sex. |
| Patients aged 45 and over with diagnosed heart failure at 25,790 GP encounters (1,119 patients; 2012 to 2016). Comorbidity, patients at GP encounters: "Hypertension 66.7 (63.7–69.7)", "Osteoarthritis 65.1 (62.0–68.1)", "Ischaemic heart disease 51.3 (47.9–54.7)", "Hyperlipidaemia 38.9 (35.6–42.1)", "Atrial fibrillation 37.7 (34.7–40.7)", "Gastro-oesophageal reflux disease 28.5 (25.5–31.6)", "Type 2 diabetes 28.2 (25.4–30.9)", "Depression 25.6 (22.6–28.5)", "Chronic obstructive pulmonary disease 22.8 (20.3–25.3)", "Chronic back pain 21.9 (19.2–24.6)", "Chronic renal failure 21.7 (18.8–24.6)", "Osteoporosis 20.1 (17.5–22.7)". Pairs among heart failure patients: hypertension and hyperlipidaemia 29.8%, hypertension and type 2 diabetes 19.8%, hypertension and atrial fibrillation 23.8%. 99.1% had at least one other chronic condition and 53.4% six or more. | [Taylor et al, J Comorb 2017;7:44, Tables 2 and 3][taylor] (BEACH sub-study). DOI 10.15256/joc.2017.7.106 | full text | High for the shares. GP-reported from knowledge of the patient and the record. No comparison group aged 45 and over without heart failure is given, so these are P(X given heart failure) only. |
| All patients at GP encounters, all ages (43,501 patients, 2012 to 2016), GP-reported diagnosed conditions: hypertension 26.5%, osteoarthritis 22.7%, hyperlipidaemia 16.6%, depression 16.3%, anxiety 11.9%, GORD 11.3%, type 2 diabetes 9.6%, chronic back pain 9.7%, asthma 8.3%, ischaemic heart disease 7.8%, osteoporosis 5.8%, COPD 4.5%, congestive heart failure 2.6%. | [Harrison et al, PLoS One 2017;12:e0172935, Table 3][harrison17] (BEACH). DOI 10.1371/journal.pone.0172935 | full text | High. Same method as the heart failure study but all ages, so it is context for the row above, not a same-age comparison. |
| 20,219 active patients with "definite" or "probable" heart failure in 43 general practices, 2013 to 2018 (SHAPE): recorded comorbidities were hypertension 33%, COPD 20%, depression or anxiety 19%, diabetes 9%; almost 37% had no comorbidity recorded. | [Liew et al, ESC Heart Fail 2020;7:3871][shape]. DOI 10.1002/ehf2.12979 | full text | Low as a measure of comorbidity: far below BEACH for the same conditions, so recording in the extracted records was incomplete. |
| People with a self-reported mental illness against people without, 2021 Census, all ages: arthritis 19% against 8.2%, asthma 19% against 7.8%, diabetes 8.6% against 4.8%, heart disease 7.0% against 4.0%, kidney disease 2.0% against 0.9%, lung condition 4.7% against 1.6%. General practice records, severe mental illness against none (Belcher et al 2021, as reported by AIHW): GORD 29% against 15%, back pain 35% against 19%, hypertension 27% against 22%, dyslipidaemia 25% against 18%, arthritis 27% against 19%. | [AIHW, Physical health of people with mental illness][aihwpmh] | full text | Medium. Crude, all ages: the Census ratios (1.8 to 2.9, my calculation) are not same-age ratios, and mental illness is commoner in younger adults while the physical conditions are commoner in older ones. The Belcher figures were not read in the original paper. |
| 2022 NHS, 72 conditions, all ages, crude: "32% of people living with asthma were also living with anxiety" against 19% of all people; "43% of people with COPD were also living with asthma"; type 2 diabetes in 25% of people with coronary heart disease, 24% with heart failure, 24% with chronic kidney disease, 13% with osteoarthritis; 43% of people with heart failure "were living with the effects of CHD". Anxiety and depression together 9.3% of people; osteoarthritis with back problems 3.3%. | [AIHW, Multimorbidity in Australia 2025, Patterns of multimorbidity][aihwmmpat] and report PDF | full text | High for the figures; crude and all ages, so they give shares, not same-age ratios. The report's data tables are read in section 1.4: they do not hold every pair. |
| Older Australian studies gathered in a systematic review. People with diabetes aged 65 and over at GP encounters (O'Halloran 2003): hypertension 52.7%, dyslipidaemia 22.2%, ischaemic heart disease 23.6%, osteoarthritis 20.1%, depression 9.0%. AusDiab 1999 to 2000 (Kemp 2005): hypertension 53.8%, dyslipidaemia 47.1%. Blue Mountains (Mitchell 1998, age 49 and over): hypertension 57.6%. Fremantle Diabetes Study (Bruce 2005): hypertension 51.1%, depression 31.5%. "Hypertension was the most prevalent comorbidity (51–58%) whether determined from clinical examination, self-report or hypertension medications". | [Caughey et al, BMC Public Health 2008;8:221, Table 4][caughey]. DOI 10.1186/1471-2458-8-221 | full text | Medium. A review; the original papers were not opened. Data from the 1990s to 2005, before today's treatment thresholds. No comparison groups. |

### 1.3 International (fallback, all labelled)

| What the source says | Source | How read | Confidence and why |
|---|---|---|---|
| England, 108,588 people with type 2 diabetes "matched to up to five comparators without diabetes on age, gender and general practice". Prevalence in 2014, type 2 diabetes against comparators: hypertension 0.520 against 0.284; hyperlipidaemia 0.239 against 0.129; CKD 0.082 against 0.054; atrial fibrillation 0.055 against 0.036; congestive heart failure 0.035 against 0.016; myocardial infarction 0.037 against 0.018; depression 0.124 against 0.077; anxiety 0.056 against 0.042; asthma 0.085 against 0.059; COPD 0.059 against 0.041; hypothyroidism 0.067 against 0.047; osteoarthritis 0.184 against 0.160. Ratios 1.83, 1.85, 1.52, 1.53, 2.19, 2.06, 1.61, 1.33, 1.44, 1.44, 1.43, 1.15 (my calculation). | [Zghebi et al, BMJ Open 2020;10:e033866, Table 1][zghebi] (CPRD). DOI 10.1136/bmjopen-2019-033866 | full text | High for the figures: the cleanest same-age, same-sex comparison found. **International** (England), GP record plus hospital data. Coding of hyperlipidaemia and CKD in English records differs from Australian practice. |
| Scotland, 33,567 adults with coded CKD against 1,240,807 without (age 25 and over). Crude: hypertension "71.2% (versus 17.0% in controls)", CHD "34.5% (versus 5.6%)", diabetes "26.3% (versus 5.2%)", depression "17.7% versus 10.7%". Adjusted for age, sex and deprivation: "hypertension (aOR 3.99, 95% CI = 3.89 to 4.09), heart failure (aOR 3.45, 95% CI = 3.32 to 3.59), and diabetes (aOR 3.40, 95% CI = 3.31 to 3.49)"; depression "aOR 1.48, 95% CI = 1.43 to 1.52"; painful conditions aOR 1.75. | [MacRae et al, Br J Gen Pract 2021;71:e243][macrae]. DOI 10.3399/bjgp20X714125 | full text | High for the figures. **International**. Shows the size of the crude overstatement: crude ratios 4.2, 6.2 and 5.1 (my calculation) against adjusted ORs of 4.0, not given, and 3.4. With hypertension at 71% an OR of 4 is a PR well under 4. CKD here is a GP code (2.6% prevalence), so milder untested CKD is missed. |
| UK Biobank, age 40 to 70, self-report. People with atrial fibrillation (3,651) against all others: hypertension "1630/3641 (44.8%)" against "131 694/497 151 (26.5%)"; diabetes 9.1% against 5%; coronary heart disease 11.8% against 4.5%; heart failure 2.7% against 0.14%; COPD 2.7% against 1.6%; thyroid disorders 8.2% against 5.7%; CKD 0.6% against 0.25%. | [Jani et al, Europace 2018;20:f329, Table 1][jani]. DOI 10.1093/europace/eux322 | full text | Low to medium. **International**, crude within a 30-year band (people with atrial fibrillation are older), a healthy volunteer cohort, and self-reported atrial fibrillation in only 0.7%. |
| England, 403,985 adults, crude: hypertension in 60.1% of people with diabetes, 56.5% with coronary heart disease, 44.0% with chronic pain, 37.0% with thyroid disorders, 30.3% with asthma; hypertension in all adults 18.2%. | [Cassell et al, Br J Gen Pract 2018;68:e245, Table 2][cassell] (CPRD). DOI 10.3399/bjgp18X695465 | full text | Medium for the shares. **International**, crude, all adults: not same-age ratios. |
| COPD against people without COPD, 29 datasets: cardiovascular disease "odds ratio [OR] 2·46; 95% CI 2·02-3·00", "a two to five times higher risk of ischaemic heart disease, cardiac dysrhythmia, heart failure", hypertension "OR 1·33, 95% CI 1·13-1·56", diabetes "1·36, 1·21-1·53". | [Chen et al, Lancet Respir Med 2015;3:631][chen]. DOI 10.1016/S2213-2600(15)00241-6 | full text (abstract only) | High for the pooled figures. **International**. The only figure found for heart failure with COPD, and it is a range. |
| GORD and asthma, 28 studies: "The sample size weighted average prevalence of GORD symptoms in asthma patients was 59.2%, whereas in controls it was 38.1%." "The average prevalence of asthma in individuals with GORD was 4.6%, whereas in controls it was 3.9%." Pooled ORs "5.5 (95% CI 1.9-15.8)" for GORD symptoms in asthma and "2.3 (95% CI 1.8-2.8)" for asthma in GORD. | [Havemann et al, Gut 2007;56:1654][havemann]. DOI 10.1136/gut.2007.122465 | full text (abstract only) | Medium. **International**; symptoms, not GP diagnoses; the prevalences quoted (59.2 / 38.1 = 1.55; 4.6 / 3.9 = 1.2, my calculation) give far smaller ratios than the pooled ORs. |
| UK general practice, cohorts matched on age and sex, five years: "the RR of an incident GERD diagnosis among patients with a diagnosis of COPD was 1.46 (95% CI, 1.19 to 1.78)"; the reverse "1.17 (95% CI, 0.91 to 1.49)". | [García Rodríguez et al, Chest 2008;134:1223][garcia]. DOI 10.1378/chest.08-0902 | full text (abstract only) | Medium. **International**; incidence, not prevalence. |
| Hypothyroidism and depression, 25 studies: "Hypothyroidism and clinical depression were associated (OR, 1.30 [95% CI, 1.08-1.57])"; overt 1.77, subclinical 1.13; women 1.48, men 0.71 (not significant). | [Bode et al, JAMA Psychiatry 2021;78:1375][bode]. DOI 10.1001/jamapsychiatry.2021.2506 | full text (abstract only) | High for the pooled figure. **International**. |
| From the earlier note, not re-read: coronary heart disease with diabetes hazard ratio 2.00 (Emerging Risk Factors Collaboration 2010); myocardial infarction with hypertension OR 1.91 (INTERHEART 2004); reflux symptoms with NSAID use OR 1.44 (Eusebi 2018). | `conditions_and_treatment.md`, section 5 | not re-read | As stated there. |

### 1.4 AIHW Multimorbidity in Australia 2025, supplementary data tables (self-report, by age and sex)

Read on 25 December 2026 from the workbook the maintainer downloaded from the report's [Data page][aihwmmdata]
(`AIHW-PHE-358_Data-tables_Multimorbidity-in-Australia_1.xlsx`, "Last updated: 15 July, 2025"; AIHW analysis of the
ABS National Health Survey 2022 microdata); tables MM01 to MM08 were read cell by cell. The workbook is not in the
repository. It holds less than this note expected:

- **Its 72 conditions (Table MM01) do not include hypertension, high cholesterol or thyroid conditions**, and
  osteoporosis is not named. High blood pressure appears only as a risk factor (Table MM08: a measured reading of
  140/90 or more, "It excludes self-reported hypertension"). The workbook says nothing on hypertension or
  dyslipidaemia with diabetes.
- **Table MM06 is not every pair.** It gives the five commonest pairs for each sex in four age groups (0 to 24, 25
  to 44, 45 to 64, 65 and over), as the share of all people of that sex and age who have both. "Not all condition
  combinations can be shown due to small numbers."
- **Table MM03** gives the five commonest single conditions for each sex in six age groups. **Table MM02** gives the
  share with 0, 1 and 2 or more of the 72 conditions by age and sex (section 2); it has no "3 or more".
- **Table MM07** gives, for 31 index conditions, the share of people with that condition who also have each of its
  commonest comorbidities: persons, all ages, crude.

**Same age and sex (my calculation).** Where both conditions of a pair in MM06 are also in MM03 for that sex and
age, the prevalence ratio follows from the three shares:

    P(X | Y) = P(X and Y) / P(Y);   P(X | not Y) = (P(X) - P(X and Y)) / (1 - P(Y));   PR = P(X | Y) / P(X | not Y)

For 65 and over, P(X) is the sum of MM03's numbers of people at 65 to 74 and at 75 and over, divided by the people of
that sex aged 65 and over in MM02; that works only where the condition is among the five commonest in both age
groups. The range in brackets is the ratio at the lower and the upper 95% limit of the pair's share, with the two
single shares held fixed, so it understates the uncertainty. "Cohort as drawn" is the ratio found in a drawn cohort
(60,000 adults, seed 4, both sexes, bands 18 to 44, 45 to 64 and 65 and over; figures from issue 148's run), which
is not the factor in `cohort.toml`.

| X given Y | Sex and age | PR (P(X given Y) / P(X given not Y) in per cent; range) | Cohort as drawn | Factor in use |
|---|---|---|---|---|
| Depression given back problems | men 25 to 44 | 2.4 (24.0 / 9.9; 1.6 to 3.5) | 1.06 | 2.5 |
| | women 25 to 44 | 2.2 (29.0 / 13.2; 1.5 to 3.1) | 1.06 | |
| | men 45 to 64 | 2.6 (27.6 / 10.7; 1.7 to 4.0) | 1.76 | |
| Anxiety given depression | men 25 to 44 | 7.9 (71.4 / 9.1; 5.5 to 11.2) | 3.19 | 8.0 |
| | women 25 to 44 | 4.8 (84.4 / 17.6; 3.5 to 6.5) | 3.19 | |
| | men 45 to 64 | 7.8 (71.7 / 9.1; 5.3 to 12.0) | 5.59 | |
| | women 45 to 64 | 5.4 (70.8 / 13.1; 3.9 to 7.5) | 5.59 | |
| Back problems given osteoarthritis | women 45 to 64 | 1.9 (33.3 / 17.7; 1.3 to 2.6) | 0.66 | none |
| | men 65 and over | 1.8 (45.2 / 25.1; 1.3 to 2.4) | 0.77 | |
| | women 65 and over | 1.7 (36.1 / 20.7; 1.3 to 2.4) | 0.77 | |
| Anxiety given back problems | men 25 to 44 | 1.9 (28.1 / 14.5; 1.3 to 2.7) | 0.66 | none |
| | women 25 to 44 | 1.8 (44.1 / 25.0; 1.3 to 2.3) | 0.66 | |
| | men 45 to 64 | 2.6 (33.9 / 13.1; 1.7 to 4.0) | 1.20 | |
| | women 45 to 64 | 2.3 (40.6 / 18.0; 1.6 to 3.0) | 1.20 | |
| Anxiety given osteoarthritis | women 45 to 64 | 2.1 (40.5 / 19.0; 1.6 to 2.8) | 1.05 | none |
| Anxiety given asthma | women 25 to 44 | 2.0 (49.4 / 24.8; 1.4 to 2.7) | 0.42 | none |
| Deafness or hearing loss given osteoarthritis (not a condition of the cohort; for comparison) | men 65 and over | 1.1 (42.5 / 39.5; 0.8 to 1.4) | | |
| Deafness or hearing loss given back problems | men 45 to 64; men 65 and over | 1.6 (20.8 / 13.1; 1.0 to 2.4); 1.4 (50.0 / 36.0; 1.1 to 1.7) | | |

What the table shows, without choosing anything:

- Depression given back problems is 2.2 to 2.6 at the same age and sex. That is the factor in use (2.5), and above
  the 1.7 to 2.0 of section 1.1, which is for any mental or behavioural condition and both sexes together. The
  cohort as drawn gives 1.06 and 1.76 at these ages with that factor in place (2.16 at 65 and over).
- Anxiety given depression is 4.8 and 5.4 in women and 7.9 and 7.8 in men, against a factor of 8.0 and the 5.0 of
  the diagnostic-interview survey. The survey's "anxiety" includes "feeling anxious nervous or tense", and anxiety
  is commoner in women (28.0% and 22.5% against 16.6% and 18.7% in men); the commoner a condition is, the less
  room there is for a high ratio (my reading).
- Back problems given osteoarthritis is 1.7 to 1.9, as in the ABS table (1.9 given any arthritis). The cohort has
  no link and draws 0.66 to 0.77.
- Anxiety goes with back problems, osteoarthritis and asthma at about 1.8 to 2.6; the cohort has none of these links.
- Not every pair is raised: deafness given osteoarthritis in men aged 65 and over is 1.1.

**All ages, crude (Table MM07).** Share of people with the index condition who also have each condition, persons of
all ages. In brackets after the index condition is its share of all people, which is my calculation (the number
with both divided by the share, over the 25,428 thousand people of MM02; for the four commonest it matches MM03's
18.9%, 15.7%, 12.4% and 10.8%). `*` marks AIHW's flag for a relative standard error of 25% to 50%, `#` its flag
for a margin of error above 10 points. These are shares inside a disease group, not same-age ratios: across all
ages they mix the effect of age with the link (point 2 of "How to read the tables").

| Index condition (share of all people) | Also have, per cent of people with the index condition |
|---|---|
| Type 2 diabetes (4.6%) | back problems 28.8; osteoarthritis 23.7; anxiety 23.5; depression 23.4; asthma 16.6; ischaemic heart diseases 12.5; gout 12.4; COPD 6.6; kidney disease 5.2; stroke 3.5; heart failure 3.0 |
| Kidney disease (1.0%) | back problems 29.1; osteoarthritis 24.6; type 2 diabetes 24.3; anxiety 24.0; depression 22.6; asthma 20.9; gout 14.4; ischaemic heart diseases 10.9; COPD 10.8*; stroke 8.1*; heart failure 5.6* |
| Ischaemic heart diseases (2.4%) | back problems 33.9; type 2 diabetes 24.6; osteoarthritis 24.2; anxiety 24.0; depression 23.8; asthma 16.1; gout 13.1; COPD 11.4; heart failure 10.6; stroke 5.7; kidney disease 4.6 |
| Heart failure (0.6%) | ischaemic heart diseases 43.0#; back problems 30.3#; type 2 diabetes 24.3; depression 21.7#; anxiety 21.7#; osteoarthritis 20.3; gout 15.3*; asthma 15.1*; COPD 12.0*; kidney disease 9.7* |
| COPD (2.5%) | asthma 43.1; back problems 41.4; anxiety 32.9; depression 32.4; osteoarthritis 25.0; type 2 diabetes 12.3; ischaemic heart diseases 10.7; kidney disease 4.3 |
| Asthma (10.8%) | anxiety 32.2; back problems 24.7; depression 21.5; osteoarthritis 13.5; COPD 10.0; type 2 diabetes 7.1; ischaemic heart diseases 3.5 |
| Osteoarthritis (8.2%) | back problems 39.7; anxiety 30.3; depression 23.3; asthma 17.7; type 2 diabetes 13.3; COPD 7.6; ischaemic heart diseases 6.9 |
| Back problems (15.7%) | anxiety 33.5; depression 25.7; osteoarthritis 20.9; asthma 17.1; type 2 diabetes 8.5; COPD 6.6; ischaemic heart diseases 5.1 |
| Depression (12.4%) | anxiety 74.8; back problems 32.4; asthma 18.8; osteoarthritis 15.5; type 2 diabetes 8.7; COPD 6.5; ischaemic heart diseases 4.5 |
| Anxiety (18.9%) | depression 49.1; back problems 27.8; asthma 18.5; osteoarthritis 13.2; type 2 diabetes 5.8; COPD 4.4 |
| GORD (1.2%; MM01 lists it as "Diseases of the oesophagus") | anxiety 29.5; depression 26.5; back problems 24.7; osteoarthritis 17.9; asthma 15.7; type 2 diabetes 9.7* |

Confidence: high for the published shares (read from the workbook directly); medium for the ratios, which rest on
three survey estimates each. Self-reported kidney disease (1.0% of people) and GORD (1.2%) are far below what a
GP's record or a blood test finds, so their rows describe people who know they have the condition.

---

## 2. How many conditions

| What the source says | Source | How read | Confidence and why |
|---|---|---|---|
| Number of the ten selected chronic conditions, persons, per cent with 0 / 1 / 2 / 3 or more. All ages: 50.1 / 28.0 / 13.0 / 8.9. Aged 15 to 44: 54.6 / 31.5 / 10.4 / 3.4 (males 58.5 / 29.5 / 9.8 / 2.4; females 50.7 / 33.5 / 11.3 / 4.6). Aged 45 to 64: 40.3 / 29.4 / 17.6 / 12.7 (males 42.9 / 28.6 / 16.7 / 11.6; females 37.8 / 30.0 / 18.7 / 13.4). Aged 65 and over: 21.0 / 28.7 / 23.5 / 26.7. | [ABS NHS 2022, Table 15.3][abs15], rows 10 to 12, 28 to 30, 46 to 48, 73 | full text | High. Self-report. Only ten groups, and "a person with anxiety and depression (and no other chronic condition) is treated as having one selected chronic condition" (footnote a). Hypertension, high cholesterol, GORD and thyroid disease are not counted, so the cohort's sixteen conditions will give higher counts. |
| Same table by disadvantage, aged 45 to 64, per cent with 3 or more: most disadvantaged fifth 25.1, least disadvantaged fifth 7.4. Aged 65 and over, 2 or more: major cities 48.7, outer regional and remote 59.0. | [ABS Table 15.3][abs15], rows 50, 54, 75, 77 | full text | High. Relevant to remote practices. |
| Among people with each condition, number of the ten groups they have (1 = that condition only / 2 / 3 or more), all ages: diabetes 21.6 / 31.3 / 46.8; heart, stroke and vascular disease 15.5 / 27.4 / 57.1; kidney disease 21.5 / 25.9 / 55.6; COPD 14.0 / 16.3 / 70.1; arthritis 25.7 / 30.9 / 43.5; mental and behavioural 48.1 / 28.0 / 23.7. | [ABS Table 16.3][abs16], rows 10 to 19 | full text | High. Crude, all ages. |
| Observed against expected if the ten groups were independent within the age band (my calculation: the distribution of a sum of ten independent yes/no draws at the band's prevalences from Table 16.3). 15 to 44: expected 48.9 / 39.8 / 10.2 / 1.2, observed 54.6 / 31.5 / 10.4 / 3.4. 45 to 64: expected 29.3 / 40.4 / 22.5 / 7.8, observed 40.3 / 29.4 / 17.6 / 12.7. 65 and over: expected 13.1 / 31.6 / 31.3 / 23.9, observed 21.0 / 28.7 / 23.5 / 26.7. | [ABS Tables 15.3 and 16.3][abs15] | full text, my calculation | Medium. More people with none and more with three or more than chance gives, in every band. Part of the gap is the width of the bands (a 64-year-old and a 45-year-old share a band), part is real clustering; the two cannot be separated from published tables. |
| 72 conditions, 2022, self-report: 38% of people of all ages had 2 or more; "11% of people aged 0–14 years to 79% of people aged 85 and over"; no condition in "72% of people aged 0–14" and "5.8% of those aged 85 and over". Two or more, females and males: 15 to 24 35% and 25%; 25 to 44 36% and 30%; 45 to 64 49% and 46%; 65 to 74 60% and 65%; 75 and over 73% and 80%. The ABS ten-group count gives 22% against this report's 38% from the same survey. | [AIHW, Multimorbidity in Australia 2025, How common is multimorbidity][aihwmmhow] | full text | High. The count depends on the list: depression and anxiety count separately here. The 0 / 1 / 2 or more split by age is in the next row. |
| The same 72 conditions, persons, per cent with 0 / 1 / 2 or more. 15 to 24: 47.8 / 22.3 / 29.9. 25 to 44: 41.3 / 25.6 / 33.1. 45 to 64: 26.4 / 26.0 / 47.6. 65 to 74: 15.1 / 22.5 / 62.4. 75 and over: 8.4 / 15.2 / 76.4. 85 and over: 5.8 / 15.4 / 78.9. All ages: 39.4 / 22.5 / 38.0. 65 and over (my calculation, the male and female rows added): 12.2 / 19.4 / 68.4. For comparison, the cohort as drawn (its own list of conditions, issue 148): 18 to 44 19.6 / 59.8 / 20.6; 45 to 64 5.9 / 50.6 / 43.4; 65 and over 1.7 / 25.5 / 72.8. | [AIHW data tables][aihwmmdata], Table MM02 | full text | High for the survey figures. The lists differ: the 72 include hearing, vision, migraine and skin conditions and leave out hypertension, high cholesterol and thyroid conditions, so the two counts are not like for like. What does not depend on the list: in the survey the share with exactly one condition is 22% to 26% from 15 to 74 and 15% at 75 and over (29% to 32% on the ABS ten groups), against 60%, 51% and 26% in the cohort's three bands. |
| Adults aged 18 and over with a measured blood pressure of 140/90 or more against those without: 2 or more of the 72 conditions in 53.9% against 42.2% (crude), 47.1% against 42.6% age-standardised, "age-standardised rate ratio" 1.11. "In 2022, 39.0% of respondents aged 18 years and over did not have their blood pressure measured. For these respondents, imputation was used". | [AIHW data tables][aihwmmdata], Table MM08 | full text | High for the figures. A reading, not a diagnosis: a treated, controlled person counts as without. The only place hypertension appears in the workbook. |
| On chance: "How common conditions are will influence multimorbidity with common conditions more likely to co-occur, purely by chance, than rare conditions." The report gives no observed against expected figures. | [AIHW, Multimorbidity in Australia 2025][aihwmmpdf], report PDF, "Common conditions" | full text | High that AIHW does not test clustering against chance. |
| Patients at GP encounters, 2005 (9,156 patients, 305 GPs), morbidity in 1 or more / 2 or more / 3 or more / 4 or more of the Cumulative Illness Rating Scale domains. Under 25: 20.2% / 2.6% / 0.6% / 0.2%. 25 to 44: 43.9% / 14.7% / 3.9% / 1.1%. 45 to 64: 76.9% / 46.5% / 22.7% / 9.1%. 65 to 74: 92.3% / 74.6% / 46.0% / 22.6%. 75 and over: 96.2% / 83.2% / 58.2% / 33.4%. Overall "39.6% had no illness in any of the morbidity domains, and 23.3% had illness in only one domain"; 37.1% had two or more; 29.0% of people who saw a GP that year and 25.5% of the population. Commonest pairs of domains: arthritis or chronic back pain with vascular disease 15.0% of the sample; psychological problem with vascular disease 10.6%; arthritis or back pain with psychological problem 10.6%. | [Britt et al, Med J Aust 2008;189:72, Box 4 and text][britt] (BEACH). DOI 10.5694/j.1326-5377.2008.tb01919.x | full text | High. GP-reported. Counts domains, not conditions (hypertension, heart disease and stroke are one "vascular" domain), and patients at encounters are sicker than the practice list. No observed against expected figures. |
| Patients at GP encounters, 2012 to 2016: "About half (51.6%) the patients at GP encounters had two or more diagnosed chronic conditions and over one third (37.4%) had three or more." Population estimates after weighting for attendance: 25.7% two or more, 15.8% three or more. | [Harrison et al, PLoS One 2017][harrison17] | full text | High. All ages together; the split by age is in a figure that was not readable as text. |
| BEACH 2008 to 2009 (8,707 patients): two or more chronic conditions in 47.4% of patients at encounters and 32.6% of the population; "hypertension+hyperlipidaemia+ osteoarthritis (5.5% of patient at encounters and 3.3% of the population)" was the commonest triple. | [Harrison et al, Aust N Z J Public Health 2016;40:239][harrison16]. DOI 10.1111/1753-6405.12509 | full text (abstract only) | Medium: abstract only. |
| North West Adelaide Health Study (seven conditions, partly measured): two or more in 4.4% at 20 to 39, 15.0% at 40 to 59 and 39.2% at 60 and over. | [Taylor AW et al, BMC Public Health 2010;10:718][nwahs]. DOI 10.1186/1471-2458-10-718 | full text | Medium. Seven conditions only; 2004 to 2006. |
| People with type 2 diabetes in general practice: other long-term conditions (of 40 listed) none 9.2%, one 12.2%, two 15.2%, three 15.1%, four or more 48.3%. | [Chiang 2020, Table 1][chiang] | full text | High. See section 3. |
| England 2014, 18 conditions, people with type 2 diabetes against matched comparators: none 24% against 44%; one 27% against 24%; two 20% against 15%; three 14% against 8%; four 7% against 4%; five or more 4% against 2%. | [Zghebi 2020][zghebi] | full text | High. **International**. A same-age comparison of the count. |
| Scotland 2007, 40 conditions, 1,751,841 people: "42·2% (95% CI 42·1-42·3) of all patients had one or more morbidities, and 23·2% (23·08-23·21) were multimorbid." | [Barnett et al, Lancet 2012;380:37][barnett]. DOI 10.1016/S0140-6736(12)60240-2 | full text (abstract only) | High for these two figures. **International**. The age-band table was not seen. |
| Older Australians, observed against expected for pairs: high blood pressure and diabetes 1.45, arthritis and depression 1.41, arthritis and osteoporosis 1.39, asthma or hay fever and arthritis 1.36; high blood pressure with cancer 1.03 and with asthma or hay fever 1.01 (no excess). "Six of the eleven pairs with a prevalence of over 5% show a statistically significant relationship". | [Islam 2014, Table 2][islam] | full text | Medium. The one Australian paper found that reports observed against expected co-occurrence. Self-report, age 50 and over. |

---

## 3. Type 2 diabetes in particular

| What the source says | Source | How read | Confidence and why |
|---|---|---|---|
| 69,718 people with type 2 diabetes attending MedicineInsight practices, mean age 66.42 (SD 12.70), 46.1% female. Recorded: "Hypertension 42 812 (61.4)", "Coronary heart disease 11 953 (17.1)", "Chronic kidney disease 5919 (8.5)", "Atrial fibrillation 5318 (7.3)", "Heart failure 4410 (6.3)", "Depression 15 926 (22.8)", "Anxiety 14 262 (20.5)", "Asthma 10 276 (14.7)", "Thyroid disorders 7613 (10.9)", "COPD 5521 (7.9)", "Osteoporosis 4567 (6.6)", "Painful conditions 38 645 (55.4)", "Dyspepsia 22 022 (31.6)". Pairs within the group: hypertension and depression 14.9%, hypertension and coronary heart disease 12.7%, depression and anxiety 11.2%. | [Chiang et al, BMJ Open 2020;10:e039625, Table 2][chiang]. DOI 10.1136/bmjopen-2020-039625 | full text | High for the shares. GP record. No comparison group without diabetes and no split by age. Dyslipidaemia was not one of the listed conditions. The atrial fibrillation count is 7.6% of 69,718 (my calculation); the paper prints 7.3. "Painful conditions" and "dyspepsia" are wider than chronic back pain, osteoarthritis and GORD. CKD here is a recorded diagnosis: 8.5% against 47% by laboratory criteria (NEFRON, below). |
| 3,893 people with type 2 diabetes seen by 348 GPs, 2005, median age 66: eGFR below 60 in "23.1%; 95% CI, 21.8%–24.5%"; "almost one in two patients with type 2 diabetes consulting their GPs (47.1%; 95% CI, 45.8%–48.4%) had CKD". Treatment for hypertension 67% of those with eGFR of 60 or more and 84% of those below 60; macrovascular disease 27% and 47%. | [Thomas et al, Med J Aust 2006;185:140, abstract and Box 1][nefronckd] (NEFRON) | full text | High. Measured CKD in general practice patients. Overall on treatment for hypertension about 71% (my calculation: 0.769 x 67 + 0.231 x 84). |
| Same study: "Lipid-lowering medication was prescribed for 63.9% of patients with type 2 diabetes in the NEFRON study (2487/3893)"; statin 61.3%. | [Thomas and Nestel, Med J Aust 2007;186:128][nefronlipid] | full text | High. A treatment share, the nearest Australian general-practice figure to "dyslipidaemia on record" in type 2 diabetes. |
| Diabetes centres, 2022 (5,244 patients, 4,641 of them adults excluding gestational diabetes; type 2 mean age 63.8): on anti-hypertensive therapy 1,820 of 2,535 people with type 2 diabetes with blood pressure recorded (71.8%, my calculation); all patients "On lipid modifying therapy 2582 60.0"; depression in the last 12 months 20.0%; congestive cardiac failure 4.2% in the last 12 months and 4.5% before; myocardial infarction 2.7% and 9.9%. Type 2 diabetes, CKD stage 3 35.6%, stage 4 7.2%, stage 5 2.9%. | [Australian National Diabetes Audit, Annual Report 2022, Tables 13, 19, 20, 24, 31][anda] | full text | Medium for this purpose: specialist centres, sicker than general practice. |
| Measured, 2022 to 2024, all diabetes, age 18 and over: 38% also had CKD (my calculation, section 1.2); with CKD and heart, stroke and vascular disease together 8.3% at 18 to 64 and 15% at 65 and over. | [AIHW, Comorbidity of diabetes][aihwdmco] | full text | High for the published shares. |
| Same age without diabetes: hypertension 28% (AusDiab, measured or treated, against 60%); 28.4% (England, matched, against 52.0%); 41.9% (self-report, 50 and over, against 64.8%). Dyslipidaemia 56.7% measured (against 81.2%); recorded hyperlipidaemia 12.9% (England, against 23.9%). CKD 5.4% recorded (England, against 8.2%). Heart failure 1.6% (against 3.5%). Depression 7.7% (against 12.4%). Heart disease 4.9% at 45 to 64 and 17.7% at 65 and over (ABS, against 21.4% and 31.4%). Mental condition 26.1% and 22.8% (ABS, against 41.4% and 28.9%). | sources as in the summary table | as there | As there. No Australian general-practice source gives both sides at the same age. |
| Pooled diabetes centre audits 2015 to 2022: hypertension 56.4%, dyslipidaemia 91.1% of 13,589 adults with type 2 diabetes. Fremantle Diabetes Study phase II: antihypertensive use 73.7%, lipid-lowering use 68.5%. AusDiab key findings: hypertension 69.3% with diabetes against 21.1% with normal glucose tolerance. | search results (Diabetes Res Clin Pract 2025; J Clin Med 2020; Baker Institute) | snippet only | Low: not opened. |

---

## 4. CKD in particular

| What the source says | Source | How read | Confidence and why |
|---|---|---|---|
| Of 59,309 current adult patients with laboratory-confirmed CKD (2016): hypertension flagged in 46,566 (78.5%), cardiovascular disease 23,370 (39.4%), diabetes 18,667 (31.5%), atrial fibrillation 9,137 (15.4%), anxiety 7,818 (13.2%). Percentages are my calculation from the counts in Table 3, column "n b". Among all 1,309,511 current patients: hypertension 24.1%, diabetes 8.3%, cardiovascular disease 7.1%, atrial fibrillation 2.3%, anxiety 13.5% (my calculation). | [Radford 2019, Table 3][radford] | full text | High for the counts. This is the "80% in general practice". Caution on the abstract: it says the CKD cohort "had comorbidities of atrial fibrillation (30.5%), cardiovascular disease (25.0%), diabetes mellitus (17.1%) and hypertension (14.8%)", but Table 3 heads that column "Prevalence of CKD in Patients with …": 30.5% of patients with atrial fibrillation had CKD, not the reverse. The table has no separate figures for heart failure or ischaemic heart disease. |
| 28,729 patients with CKD who were prescribed one of 49 study medicines: "Over 80% (n = 23,998) of the patients had hypertension, while over 40% had diabetes and/cardiovascular disease (n = 13,292 and 13,611, respectively)" (83.2%, 46.3%, 47.4%). Over 90% were 65 or older. | [Castelino et al, BMC Nephrol 2020;21:216, Table 1][castelino] (MedicineInsight). DOI 10.1186/s12882-020-01862-1 | full text | Medium. Selected by prescription (the list includes diabetes and heart medicines), so diabetes and cardiovascular disease are over-represented. |
| Measured CKD, adults, 2022 to 2024, crude: diabetes 18%, heart, stroke or vascular disease 17%, uncontrolled high blood pressure 38%, dyslipidaemia 76%. "Among adults with biomedical signs of CKD in 2022–24, 29% also had diabetes and/or heart, stroke and vascular disease. This increased with age, from 20% among 18–64-year-olds with CKD to 39% of adults aged 65 and over." "Only 7.4% of adults with biomedical markers of CKD self-reported having the condition in 2022–24". | [AIHW CKD risk factors][aihwckdrisk]; [Comorbidity of CKD][aihwckdco]; [How many people are living with CKD][aihwckdprev] | full text | High. Survey CKD (one test, mostly stage 1 to 3a, mostly undiagnosed) is a different population from CKD on a GP's record, which is why diabetes is 18% here and 31.5% in general practice. |
| Self-reported kidney disease, 65 and over: diabetes 42.1%, heart, stroke and vascular disease 42.5%, arthritis 55.3%, mental condition 36.9%, COPD 15.1%. Aged 45 to 64: diabetes 18.3%, heart disease 26.5% (margins of error 7 and 18 points). | [ABS Table 16.3][abs16], rows 128 and 91 | full text | Medium at 65 and over, low at 45 to 64. People who know they have kidney disease are the more severe end. |
| Heart failure patients aged 45 and over: chronic renal failure in 21.7%. Type 2 diabetes patients: CKD recorded in 8.5%, measured in 47.1%. | [Taylor 2017][taylor]; [Chiang 2020][chiang]; [NEFRON][nefronckd] | full text | High. The reverse direction (heart failure among CKD patients) was not found for Australia. |
| Scotland, coded CKD: hypertension 71.2%, coronary heart disease 34.5%, diabetes 26.3%, painful conditions 25.4%, depression 17.7%, thyroid disorders 16.8%, dyspepsia 13.7%; 98.2% had at least one other condition against 51.8% of controls. | [MacRae 2021][macrae] | full text | High. **International**. |
| People starting kidney replacement therapy in 2024 (3,500): diabetes 50%, coronary heart disease 33%, peripheral artery disease 19%, chronic lung disease 14%, cerebrovascular disease 9.4%. | [AIHW, Comorbidity of CKD][aihwckdco] (ANZDATA) | full text | High; the far end of CKD, not general practice. |

---

## 5. Caveats that matter for a model

| Figure or source | Measure | Crude or adjusted | Age range | What follows |
|---|---|---|---|---|
| ABS Table 16.3 ratios | self-report, ten wide groups | crude within three wide age bands; persons (sex rows exist) | 15 to 44, 45 to 64, 65+ | Somewhat above a true same-age ratio. Kidney disease is 0.8% to 3.2% (self-report) against 14.2% measured in adults. Cells randomly adjusted; margins of error 2 to 20 points. |
| ABS Table 15.3 counts | self-report | within band | as above | Ten groups, mental conditions counted once, hypertension and lipids not counted. |
| AIHW data tables MM03 with MM06 (section 1.4) | self-report, named conditions (depression, anxiety, back problems, osteoarthritis) | within an age group, by sex | 25 to 44, 45 to 64, 65 and over | Only the five commonest pairs of each sex and age, so only mental and musculoskeletal pairs. Ratios rest on three estimates each; the ranges given understate the uncertainty. Anxiety includes feeling anxious. |
| AIHW data table MM07 (section 1.4) | self-report | crude | all ages | Shares inside a disease group, not ratios. Self-reported kidney disease 1.0% of people. |
| AIHW risk-factor pages (NHMS 2022 to 2024) | measured CKD, diabetes, lipids, blood pressure; self-reported heart disease | age-standardised, both sexes | 18 and over | Reads "Y given X" (for example diabetes given CKD). Blood pressure is a reading of 140/90 or more, not diagnosed or treated hypertension. Wide intervals. |
| AIHW Venn shares (NHMS) | as above | crude | 18 and over | Overstates. |
| AIHW 2008 (AusDiab) | measured, treated counted | age-standardised | 25 and over | 1999 to 2000. |
| Radford 2019 | CKD by pathology; other conditions GP flags | age-sex standardised | adults, active patients | Testing bias: untested people cannot have CKD. |
| Chiang 2020, Castelino 2020 | GP record | none (shares within a disease group) | adults; mean 66; over 90% aged 65+ | No comparison group. |
| Taylor 2017, Harrison 2017, Britt 2008 (BEACH) | GP report from memory and record | shares; Britt by age band | Taylor 45 and over; others all ages | Patients at encounters over-represent frequent attenders; the papers also give attendance-weighted figures. |
| Islam 2014 | self-report, doctor-told | ORs adjusted for age, sex, education; PRs crude | 50 and over | Volunteers of a seniors' organisation. |
| Zghebi 2020 | GP record and hospital codes | matched on age, sex, practice | 16 and over | England. |
| MacRae 2021 | GP record | ORs adjusted for age, sex, deprivation | 25 and over | Scotland. OR, not PR. |
| Jani 2018 | self-report | crude | 40 to 70 | UK volunteers. |
| Meta-analyses (Chen, Havemann, Bode) | mixed | ORs, mixed adjustment | mixed | OR, not PR. |

Two general points from the sources.

- **Direction.** P(X given Y) / P(X given not Y) is not the same number as P(Y given X) / P(Y given not X) unless
  both conditions are rare; the odds ratio is the same both ways. The ABS matrix shows the size of the difference:
  at 45 to 64, COPD given asthma is 8.5 and asthma given COPD is 5.0. A factor attached to one member of a pair has
  to be read in the direction the cohort applies it.
- **Recorded against real.** Several sources show the same disease at very different levels by measure: CKD 8.5%
  recorded against 47% measured in type 2 diabetes; kidney disease self-reported by 7.4% of those with measured
  CKD; heart failure comorbidity 33% hypertension in extracted records (SHAPE) against 66.7% when the GP is asked
  (BEACH). What is on a GP's record is a third quantity between self-report and measurement.

---

## Sources

In a rendered view each document name in the tables is a link to its URL. The link definitions below show only in
plain text view. Match the name in square brackets to this list. The two ABS files were read from the Internet
Archive copy of the address given (for example
`http://web.archive.org/web/20260930090513/https://www.abs.gov.au/statistics/health/health-conditions-and-risks/national-health-survey/2022/NHSDC16.xlsx`).

[abs16]: https://www.abs.gov.au/statistics/health/health-conditions-and-risks/national-health-survey/2022/NHSDC16.xlsx
[abs15]: https://www.abs.gov.au/statistics/health/health-conditions-and-risks/national-health-survey/2022/NHSDC15.xlsx
[aihwdmco]: https://www.aihw.gov.au/reports/diabetes/diabetes/contents/comorbidity-of-diabetes
[aihwdmrisk]: https://www.aihw.gov.au/reports/diabetes/diabetes/contents/diabetes-risk-factors
[aihwckdco]: https://www.aihw.gov.au/reports/chronic-kidney-disease/chronic-kidney-disease/contents/comorbidity-of-chronic-kidney-disease
[aihwckdrisk]: https://www.aihw.gov.au/reports/chronic-kidney-disease/chronic-kidney-disease/contents/risk-factors
[aihwckdprev]: https://www.aihw.gov.au/reports/chronic-kidney-disease/chronic-kidney-disease/contents/how-many-people-are-living-with-ckd
[aihwhsvdrisk]: https://www.aihw.gov.au/reports/heart-stroke-vascular-diseases/hsvd-facts/contents/risk-factors
[aihwhsvdco]: https://www.aihw.gov.au/reports/heart-stroke-vascular-diseases/hsvd-facts/contents/comorbidity-of-heart-stroke-and-vascular-disease
[aihwmmhow]: https://www.aihw.gov.au/reports/chronic-disease/multimorbidity-in-australia/contents/how-common-is-multimorbidity
[aihwmmpat]: https://www.aihw.gov.au/reports/chronic-disease/multimorbidity-in-australia/contents/patterns-of-multimorbidity
[aihwmmpdf]: https://www.aihw.gov.au/getContentAsset/d3a229b5-2dc3-4ff2-b45e-c4f46429323b/dfc3d011-8f63-43f6-9ed8-4b444333a1d0/Multimorbidity-in-Australia.pdf?language=en-AU&inline=true
[aihwmmdata]: https://www.aihw.gov.au/reports/chronic-disease/multimorbidity-in-australia/data
[aihwpmh]: https://www.aihw.gov.au/mental-health/topic-areas/health-wellbeing/physical-health
[daf08]: https://www.aihw.gov.au/getmedia/7d5de303-72d6-405f-806b-fc79196b7914/daf08-c03.pdf.aspx
[anda]: https://nadc.net.au/wp-content/uploads/2023/03/ANDA-2022-Final-Annual-Report.pdf
[radford]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6790712/
[castelino]: https://pmc.ncbi.nlm.nih.gov/articles/PMC7275522/
[chiang]: https://pmc.ncbi.nlm.nih.gov/articles/PMC7692835/
[taylor]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5556437/
[harrison17]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5344344/
[harrison16]: https://doi.org/10.1111/1753-6405.12509
[britt]: https://www.mja.com.au/journal/2008/189/2/prevalence-and-patterns-multimorbidity-australia
[shape]: https://pmc.ncbi.nlm.nih.gov/articles/PMC7754764/
[islam]: https://pmc.ncbi.nlm.nih.gov/articles/PMC3885451/
[caughey]: https://pmc.ncbi.nlm.nih.gov/articles/PMC2474682/
[nwahs]: https://pmc.ncbi.nlm.nih.gov/articles/PMC3001730/
[nefronckd]: https://www.mja.com.au/journal/2006/185/3/burden-chronic-kidney-disease-australian-patients-type-2-diabetes-nefron-study
[nefronlipid]: https://www.mja.com.au/journal/2007/186/3/management-dyslipidaemia-patients-type-2-diabetes-australian-primary-care
[zghebi]: https://pmc.ncbi.nlm.nih.gov/articles/PMC7358107/
[macrae]: https://pmc.ncbi.nlm.nih.gov/articles/PMC7888754/
[jani]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6277149/
[cassell]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5863678/
[barnett]: https://doi.org/10.1016/S0140-6736(12)60240-2
[chen]: https://doi.org/10.1016/S2213-2600(15)00241-6
[havemann]: https://doi.org/10.1136/gut.2007.122465
[garcia]: https://doi.org/10.1378/chest.08-0902
[bode]: https://doi.org/10.1001/jamapsychiatry.2021.2506

Abstracts and identifiers for Barnett, Britt, Harrison 2016, Havemann, García Rodríguez and Chen were read from
PubMed (PMIDs 22579043, 18637770, 27027989, 17682001, 18689591, 26208998).

## Not found

- **ABS website.** Offline until 4 January 2027. Tables 15 and 16 of the National Health Survey 2022 were read from
  archived copies. Not re-opened: Table 3 (prevalence by age and sex, already in the repository), and the National
  Study of Mental Health and Wellbeing tables behind the earlier note's anxiety and depression figures. The ABS
  survey has no published table crossing hypertension or high cholesterol with other conditions; that would need
  TableBuilder or microdata.
- **AIHW Multimorbidity in Australia data tables**: since obtained and read (section 1.4). An earlier version of
  this note expected them to hold every pair of 72 conditions by age, including hypertension, high cholesterol and
  thyroid conditions. They do not: those three are not among the 72 conditions, pairs by age are the five commonest
  for each sex only, and the full table of comorbidities is crude across all ages. So the workbook does not fill
  the gaps below for hypertension, dyslipidaemia, atrial fibrillation or hypothyroidism. AIHW worked from the
  survey's "detailed microdata"; every pair by age would need the same (see the ABS entry above).
- **MedicineInsight General Practice Insights Reports** (2017-18 to 2019-20): the nps.org.au addresses now return a
  web page, not the PDFs, and the Internet Archive index was offline when tried. No MedicineInsight count of
  conditions by age was found.
- **Dyslipidaemia with hypertension**: no ratio from any source read. Only joint shares inside disease groups
  (29.8% of heart failure patients had both; the commonest triple in BEACH was hypertension, hyperlipidaemia and
  osteoarthritis).
- **Atrial fibrillation**: no Australian comorbidity table with a comparison group. The MedicineInsight atrial
  fibrillation papers opened (Bezabhe 2020, 2021) give no comorbidity shares in their text. Australian figures are
  one-directional: atrial fibrillation in 37.7% of heart failure patients, 15.4% of CKD patients, 7.6% of people
  with type 2 diabetes.
- **Heart failure with a comparison group at the same age**: not found for Australia. Heart failure with COPD has
  only the meta-analysis range ("two to five times").
- **GORD** with asthma, COPD or osteoarthritis in Australian data: no same-age ratio found. ABS does not publish
  GORD; AIHW's Table MM07 gives crude shares for self-reported diseases of the oesophagus (section 1.4).
- **Hypothyroidism and osteoporosis in general practice records**: no Australian pairwise source. Osteoporosis is
  in the ABS matrix (self-report, includes osteopenia); hypothyroidism has only the English matched figure with
  type 2 diabetes and the depression meta-analysis.
- **45 and Up Study, Fremantle Diabetes Study, AusDiab original papers, CALIBER (Kuan 2019, 2023)**: not opened
  beyond search results or the secondary sources cited. Kuan et al 2023 (Lancet Digit Health, DOI
  10.1016/S2589-7500(22)00187-X) reports age-standardised comorbidity for 308 conditions in English records and
  would give most of the missing pairs, but its results are in an online tool, not in text I could read.
- **Sex-specific ratios**: the ABS table has them; they are not set out here. No other source gave ratios by sex.
- **Barnett 2012** age-band table and **Harrison 2016** full text: abstracts only.
