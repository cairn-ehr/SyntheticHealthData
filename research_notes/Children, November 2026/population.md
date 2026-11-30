# Evidence for the children in the cohort: how many, how old, how many girls

Research date: 2026-11-30. Cohort year represented: 2025. Task 1 of the paediatric records work.

## How to read this file

- **How read** column: `data file` = I opened the workbook and read the cells; `derived` = my arithmetic on
  figures read from the cited source.
- **Not found** means no source could be reached, and the parameter is a marked judgement.

## 1. Children among the patients of a GP

Source for every figure in this section: Department of Health, Disability and Ageing, "General Practice
Workforce providing Primary Care services in Australia", calendar years 2020 to 2025, sheet "National -
Patients", block "BY PATIENT AGE GROUP" of "NUMBER OF PATIENTS SERVICED BY PRIMARY CARE GPs", column 2025.
https://hwd.health.gov.au/resources/data/dataset-gp-calendar-years-2020-to-2025.xlsx (downloaded 2026-11-30;
the same workbook `age_weights` in `cohort.toml` cites).

| Figure | Place and year | How read | Use | Confidence |
|---|---|---|---|---|
| Patients aged 0-4: 1,462,716; 5-9: 1,303,669; 10-14: 1,307,891; 15-19: 1,364,754 | AU, 2025 | data file | Age bands of children | High |
| 15-17 = 3/5 of 15-19 = 818,852 (18 and 19 are taken as 2/5, as `age_weights` does) | AU, 2025 | derived | Fourth band | Medium: a uniform split of five single years |
| Children 0-17: 4,893,128. All patients, summed over the age rows: 24,223,130 (the rows sum to more than the 22,850,833 "Total" because a person is counted in each age group they were in when served) | AU, 2025 | derived | Denominator is the sum of the age rows, as for the adult weights | High |
| Share aged 0-17 among all patients: 0.2020 | AU, 2025 | derived | `population.share` = 0.202 | High |
| Shares within children: 0-4 0.2989; 5-9 0.2664; 10-14 0.2673; 15-17 0.1674 | AU, 2025 | derived | `population.age_weights` (rounded to 0.299, 0.266, 0.267, 0.168) | High |
| Girls' share of patients by age group | - | **Not found.** The workbook splits patients by sex only in total (female 12,075,004 of 22,850,833 = 52.8%), not by age | - | - |

Suggested for girls' share: **judgement**, 0.49 for 0-4, 5-9 and 10-14 (about 48.7% of births are girls and
boys and girls attend a GP about equally in childhood), 0.55 for 15-17 (the excess of females among
attenders begins in adolescence; adults 18-44 are 0.545 in `cohort.toml`, from ABS Patient Experiences 2024-25
Table 2.1). Confidence low; ABS Patient Experiences by age and sex under 15 was not consulted this session.

## 2. Not used

The ABS Patient Experiences fallback was not needed: the Department's workbook was reachable.
