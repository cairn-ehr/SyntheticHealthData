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

## Not found

- An Australian share of people with hypertension who have a uACR.
- Stages 1 and 2 by age, albuminuria by self-reported hypertension, or by remoteness and age together.
- How often stages 1 and 2 alone are recorded in general practice.
- How often red cells are found in the urine of adults outside a remote community with a raised ratio.
