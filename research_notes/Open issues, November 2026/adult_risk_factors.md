# Adult risk factors: smoking, height, weight, BMI and alcohol

Research of 2026-12-25 for proposal 1 of `research_notes/Synthea comparison, December 2026/README.md`. The design is
`docs/superpowers/specs/2026-12-25-adult-risk-factors-design.md`. Remote figures of the same survey are also in
`remote_practice.md`, 2d.

How each figure was read: [F] full text, page or workbook, [A] abstract only, [S] a search engine's summary only (**to be
read at its source before it becomes a parameter**), [C] calculated here from the figures named. According to PubMed for
every paper cited by DOI: they were found and read there.

## 1. Smoking

**General practice, 2022** [F]: MedicineInsight, 1,366,586 adults who attend regularly
([doi:10.1186/s12875-026-03369-4](https://doi.org/10.1186/s12875-026-03369-4)). Current 11.5%, former 22.8%, never
56.1%, not recorded 9.7%. The paper gives each status's spread over the ages. Turned round [C]:

| Age | Has a status on record | Of those: current | former | never |
|---|---:|---:|---:|---:|
| 18–34 | 86.2 | 15.0 | 8.8 | 76.3 |
| 35–49 | 91.1 | 16.7 | 20.2 | 63.1 |
| 50–59 | 92.3 | 16.4 | 27.3 | 56.3 |
| 60–70 | 91.5 | 11.8 | 33.0 | 55.3 |
| 71+ | 90.9 | 4.7 | 36.2 | 59.1 |
| Men, all ages | | 15.3 | 30.7 | 53.9 |
| Women, all ages | | 10.8 | 21.2 | 68.0 |

The paper's text reads its own column shares as if they were the share missing at each age; the table above does not.

**With a condition**, same paper, ages 50 to 70 (492,849 people), % who have it:

| | Current | Former | Never | Ratio to never [C] |
|---|---:|---:|---:|---|
| COPD | 17.46 | 8.97 | 1.66 | 10.5 and 5.4 |
| Cardiovascular disease | 13.56 | 14.13 | 8.04 | 1.69 and 1.76 |
| Diabetes | 16.53 | 18.37 | 14.04 | 1.18 and 1.31 |
| Hypertension | 43.39 | 49.74 | 41.65 | 1.04 and 1.19 |

Within ages 50 to 70 nothing is adjusted for age or sex. COPD in never-smokers is probably under-recorded: spirometry
found 10.5% of never-smokers of 40 and over with it
([doi:10.2147/COPD.S439307](https://doi.org/10.2147/COPD.S439307)) [A]. Cigarettes a day were recorded for 759 people
only, too few to use.

**Survey, for comparison**: daily smokers 10.6% of adults in 2022 (men 12.6, women 8.7; 7.3 at 18–24, 14.9 at 55–64;
never 79.2 at 18–24) [S], ABS *Smoking and vaping*, 2022.

**First Nations adults, remote**, NATSIHS 2018–19 (Health Performance Framework, table D2.15.4) [F], %:

| Age | Current | Ex | Never |
|---|---:|---:|---:|
| 18–24 | 65.2 | 3.9 | 30.9 |
| 25–34 | 63.5 | 14.1 | 21.2 |
| 35–44 | 64.6 | 12.2 | 23.2 |
| 45–54 | 60.8 | 19.9 | 18.7 |
| 55+ | 39.7 | 28.5 | 30.7 |

Very remote: men 65, women 52 (its text). On the records of Aboriginal health services in very remote areas, December
2018 (D2.15.12) [F]: current 55.1, ex 13.4, never 31.6. The 2022–23 survey has fewer: current 53.4 in remote areas
together, 55.4 very remote (15 and over; `remote_practice.md`, 2d).

## 2. Weight, height and BMI

**National, 2022** [S] (ABS *Waist circumference and BMI* and AIHW *Overweight and obesity*; both sites refused or were
offline). Overweight or obese 71.2% of men and 60.5% of women; obese 33 and 31; 13% of adults at a BMI of 35 or more.

| | 18–24 | 65–74 | |
|---|---:|---:|---|
| Obese, men / women | 15 / 16 | 41 / 37 | AIHW |
| Overweight or obese, all | 42.1 | 75.1 | ABS |

The search summaries disagree on the ages between: one gives women of 65–74 as 85.9% overweight or obese, another puts
their peak at 70.2% at 55–64. **The table by sex and age is not in hand.** Height, measured 2011–12 [S]: men 175.6 cm (177.8 at 18–24, 169.7 at
75 and over), women 161.8 (163.8, 155.7). No spread was found.

**First Nations adults**, measured, NATSIHS 2022–23 (table D2.22.5) [F], % underweight / normal / overweight / obese:

| Age | Men | Women |
|---|---|---|
| 18–24 | 10 / 42.9 / 23 / 28.4 | 5.1 / 44.8 / 15.3 / 33.8 |
| 25–34 | 1.1 / 36.5 / 22.7 / 40.1 | 5 / 21.4 / 24.2 / 49.7 |
| 35–44 | 1.4 / 21.6 / 27.6 / 48.4 | 3.1 / 16.8 / 30.1 / 51.7 |
| 45–54 | 4.5 / 12.6 / 33.9 / 49.7 | 0.6 / 15.4 / 35.4 / 50.3 |
| 55+ | 2.4 / 15.1 / 37.5 / 45.4 | 2 / 17.1 / 28.4 / 52.7 |

That is all areas, mostly cities. **Remote people are leaner.** Clinics of Aboriginal health services, June 2025, last
BMI within 24 months (D2.22.4) [F]: very remote 9.2 / 29.3 / 25.1 / 36.3, and 41.0% without one; remote 8 / 28 / 25.5 /
38.5, 33.1% without. The survey agrees: obese 31.5% very remote, 37.7% remote, 42.8% elsewhere; underweight 10.9, 8.1
and 2.9 (`remote_practice.md`, 2d).

**With a condition.** Incidence against a normal BMI, a meta-analysis of cohort studies in Western countries, not
adjusted ([doi:10.1186/1471-2458-9-88](https://doi.org/10.1186/1471-2458-9-88), Table 2) [F]:

| Relative risk | Overweight, men / women | Obese, men / women | The study's outcome |
|---|---|---|---|
| Type 2 diabetes | 2.40 / 3.92 | 6.74 / 12.41 | |
| Hypertension | 1.28 / 1.65 | 1.84 / 2.42 | |
| Osteoarthritis | 2.76 / 1.80 | 4.20 / 1.96 | joint replacement |
| Back pain | 1.59 / 1.59 | 2.81 / 2.81 | early retirement for it, one study |
| Coronary disease | 1.29 / 1.80 | 1.72 / 3.10 | infarction or angina |
| Heart failure | 1.31 / 1.27 | 1.79 / 1.78 | |
| Asthma | 1.20 / 1.25 | 1.43 / 1.78 | |

First Nations adults, 2022–23 (D2.22.2) [F]: obese 59.8% with diabetes and 42.1% without; measured high blood pressure
58.6 and 39.9; heart or circulatory disease 58.5 and 40.9. So diabetes is about 1.9 times as common in obese adults as in
the others [C], far less than the meta-analysis has.

To check against: mean BMI 33.4 in 13,589 people with type 2 diabetes in the Australian National Diabetes Audit, 2015 to
2022, mostly specialist centres ([doi:10.1016/j.diabres.2025.112333](https://doi.org/10.1016/j.diabres.2025.112333)) [A].

## 3. Alcohol

- 26.8% of adults exceeded the 2020 guideline in 2022: men 35.8, women 18.1; 36.1 at 18–24 [S]. **The shares by age and
  sex, and of those who do not drink, are not in hand.**
- More than four drinks on one occasion, non-Indigenous adults 2017–18 (D2.16.2) [F]: 60.4% at 18–24, 51.4, 47.7, 44.6,
  and 26 at 55 and over.
- First Nations people, remote, 2018–19 (D2.16.18, 15 and over) [F]: no alcohol in 12 months 41.0% (men 34.1, women
  47.6; 55.9 at 55 and over), against 27.2% elsewhere; above the lifetime guideline 15.9% (men 22.4, women 10.0),
  against 18.9%. The 2022–23 survey, by the 2020 guideline: above it 28.6% very remote, 44.1% remote, 33.6% elsewhere;
  never drank 27.1, 13.9 and 11.0 (`remote_practice.md`, 2d).
- Many remote communities restrict alcohol by law. Not researched.

## 4. What a practice has on record

| Measure | Share | Source |
|---|---|---|
| Smoking status | 90.3% of adults who attend regularly; 68.6% of regular clients of 15 and over, July 2025 | MedicineInsight above; Practice Incentives Program Quality Improvement, as [North Queensland PHN][nq] gives it [F] |
| Height and weight in the last 12 months | 26.7% | the same page [F] |
| Alcohol | 65.2% | the same page [F] |
| BMI, people with coronary disease | women 59%, men 62% | [doi:10.1136/heartjnl-2019-315134](https://doi.org/10.1136/heartjnl-2019-315134) [A] |
| BMI or waist in a year, First Nations adults with diabetes in mainstream practice | about 60% | [doi:10.1136/bmjopen-2024-093031](https://doi.org/10.1136/bmjopen-2024-093031) [F] |
| BMI in 24 months, very remote / remote clinics | 59.0% / 66.9% | D2.22.4 [F] |

[nq]: https://nqphn.com.au/health-provider-hub/qi-hub/pip-qi-measures/

## 5. Not found, or not readable today

- **The ABS site is offline until 4 January 2027.** The National Health Survey 2022 tables of BMI, smoking and alcohol by
  sex and age are there. AIHW's pages refuse automated reading; a person can download them in a browser.
- BMI by age in Australian general practice; the spread of adult height; smoking and BMI together; weight change with
  age or after a medicine, which was not looked for further.
- The Health Performance Framework tables cited as D2.… are the data workbooks of measures 2.15 (tobacco), 2.16
  (alcohol) and 2.22 (overweight and obesity), <https://www.indigenoushpf.gov.au>.

## 6. Advice and medicines to stop smoking

Added later on 2026-12-25, for the maintainer's amendment ("while recommended, not every visit will record smoking
cessation advice, and medications (such as Varenicline or Nicotine replacement) are often used").

**Advice** [F]:

- 565 Australian smokers of 35 and over who had seen a GP in the last year, December 2019 to January 2020: advised to
  quit at their practice "always" 25.8%, "usually" 23.0%, "sometimes" 31.5%, "never" 19.6%
  ([doi:10.1017/S1463423625100273](https://doi.org/10.1017/S1463423625100273), table 2). "Always" or "usually", **48.8%**,
  is taken as the share of reviews that record it. It is what patients recall, recruited by social media, and not what
  notes hold: no Australian count of notes was found.
- Aboriginal and Torres Strait Islander daily smokers seen by a health professional in the past year, 2012–13: advised
  75%, against 56.2% of other Australians
  ([doi:10.5694/mja15.00293](https://doi.org/10.5694/mja15.00293)). So 48.8 × 75 / 56.2 = **65%** [C].

**Medicines on the PBS in 2025** (calendar year, Date of Supply files, read 2026-12-25) [F]:

| Medicine | Items | Prescriptions |
|---|---|---:|
| Varenicline, starter pack (four weeks) | 9128K | 60,308 |
| Varenicline, later packs | 5469W, 9129L | 81,412 |
| Nicotine patches, all strengths | 5465P, 3414Q, 5572G, 10076H, 5571F, 5573H, 4573Q | 196,741 |
| Bupropion, first pack / later pack | 8465M / 8710K | 15,916 / 20,329 |

- **People** [C]: a starter pack is taken as one person. For patches, two supplies a person is a **judgement**: about
  98,400. Together about 175,000. Smokers who see a GP in a year: about 21.5 million adults × 84% × 12.7% current =
  2.3 million (the adult population is rounded, from memory). So **7.6% a year, built as 8%**, and 35% varenicline, 56%
  patches, 9% bupropion. At one supply of patches a person it would be 12%, at three 6%.
- It fits what was found of prescribing before the varenicline shortage of June 2021, which has not fully recovered
  ([doi:10.1111/add.70682](https://doi.org/10.1111/add.70682)) [A]: among 94,532 first-time users in 2011–2019,
  varenicline 66%, nicotine replacement 32%, bupropion 2%
  ([doi:10.1111/add.15949](https://doi.org/10.1111/add.15949)) [F].
- **How long** [F], the same paper: 60.4% of those who start varenicline are not supplied a second pack. Not modelled from
  it: people given patches were older and had more illness (varenicline's odds 0.49 at 61 and over, 0.87 with COPD).
- **Bought without a prescription**: PBS supply was only 7% of all nicotine replacement in 2019 (the same paper). In the
  2022–23 household survey 22% of people who tried to quit had used nicotine replacement, 6% a medicine, and 12% had
  asked their doctor ([Tobacco in Australia, 7.6][tia]). None of the bought part is in the cohort: a GP's medicine list
  seldom has it. **So the cohort shows fewer smokers with a medicine than would say they had used one.**
- Aboriginal and Torres Strait Islander daily smokers, 2012–13 [F]: 23% had used one in the past year; 74% of people had
  got their last nicotine replacement at no cost; ever used: patches 24%, varenicline 11%, bupropion 1%
  ([doi:10.5694/mja15.00205](https://doi.org/10.5694/mja15.00205)). So **17% a year** [C]. National, not remote, and 12
  years old. Of those who had stopped using nicotine replacement only 9% had used it for more than two months, so its
  courses may be shorter than the 0.50 of the ordinary cohort, which is used here too.
- UNIIs, FDA's Global Substance Registration System, read 2026-12-25: varenicline W6HS99O8ZO (INN 8366), bupropion
  01ZG3TPX31 (INN 3562), nicotine 6M3C89ZY6R (no INN).

[tia]: https://www.tobaccoinaustralia.org.au/chapter-7-cessation/7-6-how-people-go-about-quitting
