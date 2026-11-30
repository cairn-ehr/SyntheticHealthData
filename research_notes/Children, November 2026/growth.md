# Evidence for a child's growth: the charts, their tables, and how children move along them

Research date: 2026-11-30. Task 4 of the paediatric records work.

## How to read this file

- **How read** column: `data file` = I downloaded the data and read the numbers; `page` = I read the page or
  document itself; `search summary` = I read a web search's summary of the page, not the page; `derived` = my
  arithmetic on figures read from the cited source.
- **Not found** means no source could be reached, and the parameter is a marked judgement.

## 1. Which charts Australian practice uses

Source for this section: The Royal Children's Hospital Melbourne, "The 10 top things about growth charts",
2013, https://www.rch.org.au/uploadedFiles/Main/Content/childgrowth/10_top_things_about_growth_charts.pdf,
read 2026-11-30 (the PDF itself).

| Figure | Place and year | How read | Use | Confidence |
|---|---|---|---|---|
| "In 2012, all Australian jurisdictions agreed to adopt the World Health Organization (WHO) growth charts for Australian children aged 0 – 2 years" | AU, 2012 | page | WHO standards below 24 months | High |
| The NHMRC Australian Dietary Guidelines (2013) "suggest the use of the US Centers for Disease Control (CDC) weight, height and BMI charts for monitoring growth in children and adolescents aged 2 – 18 years" | AU, 2013 | page | CDC 2000 charts from 24 months | High |
| "When a child reaches 24 months, start plotting on the CDC growth charts"; the WHO 0 – 2 charts use recumbent length, "around 1-2 cm more than height (stature)" | AU, 2013 | page | `height` under 24 months is length | High |
| Head circumference is measured "in infants" | AU, 2013 | page | `head` under 24 months only | High |
| Healthy growth "track[s] along percentile lines"; poor growth is "weight or length dropping on percentiles"; over 2 years, BMI over the 85th percentile is overweight, over the 95th obesity | AU, 2013 | page | The kinds of growth; the 85th centile of the test | High |
| The Northern Territory uses WHO charts to 18 years; WA uses WHO charts to 5 years | AU, 2013 and WA guideline | search summary | Not modelled: the cohort uses the national charts | Medium |

## 2. The tables

| Figure | Place and year | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| WHO L, M, S by completed month, 0 to 60 months, weight-for-age, boys and girls | WHO, 2006 | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-for-age/wfa_boys_0-to-5-years_zscores.xlsx and `wfa_girls_0-to-5-years_zscores.xlsx` | data file | `growth_who.csv`, chart `weight`, months 0 to 24 | High |
| WHO L, M, S by month, 0 to 24 months, length-for-age | WHO, 2006 | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/length-height-for-age/lhfa_boys_0-to-2-years_zscores.xlsx and `lhfa_girls_0-to-2-years_zscores.xlsx` | data file | chart `height`, months 0 to 24 | High |
| WHO L, M, S by month, 0 to 60 months, head circumference-for-age | WHO, 2007 | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/head-circumference-for-age/hcfa-boys-0-5-zscores.xlsx and `hcfa-girls-0-5-zscores.xlsx` | data file | chart `head`, months 0 to 24 | High |
| Weight-for-age median at 12 months: 9.6479 kg (boys), 8.9481 kg (girls) | WHO, 2006 | the weight-for-age files above | data file | Agrees with the 9.6 and 8.9 kg of the test | High |
| CDC L, M, S, 24 to 240 months, weight-for-age, stature-for-age, BMI-for-age (to 240.5), sex 1 = male, 2 = female | US, 2000 | https://www.cdc.gov/growthcharts/data/zscore/wtage.csv, `statage.csv`, `bmiagerev.csv`, linked from https://www.cdc.gov/growthcharts/cdc-data-files.htm | data file | `growth_cdc.csv` | High |
| "Age is listed at the half month point for the entire month"; "These data remain unchanged from the initial release on May 30, 2000" | US, 2000 | https://www.cdc.gov/growthcharts/cdc-data-files.htm | page (fetched summary) | Rows are taken at their listed ages and interpolated | High |
| Stature-for-age, boys, Agemos 120.5: P50 138.8234114 cm; BMI-for-age, girls, Agemos 120.5: P85 19.98399779 kg/m2 | US, 2000 | `statage.csv`, `bmiagerev.csv` (percentile columns) | data file | The two CDC anchors of the test | High |
| Beyond ±3 SD the weight-based indicators are extended by the distance between the 2 and 3 SD curves, not by the LMS curve | WHO, 2006 and 2007 | WHO, "Computation of centiles and z-scores", https://cdn.who.int/media/docs/default-source/child-growth/growth-reference-5-19-years/computation.pdf | search summary | `value_at` and `z_of` for `weight` and `bmi` | Medium |

How the files were made: each download went into its own empty directory outside the repository, and a
standard-library script (run with `python -I`) kept the columns age, L, M and S, writing the WHO numbers
through `float` (the same values, without the spreadsheet's binary noise such as `0.34870000000000001`).

### Terms of use

| Source | Terms | How read |
|---|---|---|
| WHO website and tables | Extracts may be reproduced "for research or private study" but "not for sale or for use in conjunction with commercial purposes", with WHO acknowledged and the URL cited; "Reproduction or translation of substantial portions" needs "explicit, prior authorization in writing" (https://www.who.int/about/policies/terms-of-use) | page (fetched summary) |
| WHO publications | CC BY-NC-SA 3.0 IGO (https://www.who.int/about/policies/publishing/copyright); the tables are not stated to be a publication under it | page (fetched summary) |
| WHO's own software | The R package anthro, "Computation of the WHO Child Growth Standards", copyright holder World Health Organization, licence GPL-3 (https://cran.r-project.org/package=anthro) | page (fetched summary) |
| CDC | "Most of the information on the CDC and ATSDR websites is not subject to copyright, is in the public domain, and may be freely used or reproduced without obtaining copyright permission"; "Attribution to the agency that developed the material must be provided" (https://www.cdc.gov/other/agencymaterials.html) | page (fetched summary) |

Whether shipping the whole WHO 0 to 24 month tables in an AGPL repository is "substantial reproduction" under
the website terms was left to the maintainer, who decided on 2026-12-01 that the tables may be shipped: the
use was clarified with WHO for an earlier project (GNUmed), where WHO's concern was with reproductions in
print. WHO's own GPL-3 release of the standards in anthro points the same way.

### Where the charts meet at 24 months

Read from the two files: the WHO median weight at 24 months (12.15 kg boys, 11.48 kg girls) lies at z = -0.39
and -0.47 on the CDC chart (the 35th and 32nd centiles), and the WHO median length (87.82 cm boys, 86.41 cm
girls) at z = +0.39 and +0.42 on the CDC stature chart, 1.4 cm above the CDC median, within the RCH's "1-2 cm"
of length over height. A child who kept their z-score across the change would gain about 0.5 kg and lose
about 1.4 cm at their second birthday.

So `measure` keeps a child's size continuous instead. From 24 months a child's weight and height are the CDC
values at their z-scores, less a share of the step between the charts at 24 months at those z-scores: all of
it at 24 months, falling linearly to none at 24 + `chart_blend_months` (12, a knob). From 36 months a child is
where their z-scores put them on the CDC charts, so the overweight calibration is unchanged. A median boy then
measures 12.15 kg and 87.8 cm at 23.99 months, 12.2 kg and 87.8 cm at 24, 13.2 kg and 91.7 cm at 30, and
14.3 kg and 95.0 cm at 36. Length over standing height (about 0.7 cm by WHO, a figure not read for this
note) is inside the step, not modelled apart; the child's centile on the CDC chart drifts to its z-score over
the year after the change.

## 3. How many children are overweight

Source: ABS, *Waist circumference and BMI, 2022* (National Health Survey 2022), released 2023-12-15,
https://www.abs.gov.au/statistics/health/health-conditions-and-risks/waist-circumference-and-bmi/latest-release,
read 2026-11-30.

| Figure | Place and year | How read | Use | Confidence |
|---|---|---|---|---|
| Children aged 5 to 17: 27.7% overweight or obese; 19.5% overweight, 8.3% obese; boys 29.2%, girls 26.1% | AU, 2022 | page (fetched summary) | `overweight_share` = 0.277; 8.3% the second fitting target | High |
| The survey classes children by the age- and sex-specific IOTF cut-offs of Cole et al., BMJ 2000, not by CDC centiles; methodology https://www.abs.gov.au/methodologies/national-health-survey-methodology/2022 | AU, 2022 | search summary (AIHW and Cancer Australia pages) | The cohort's 85th CDC centile stands in for the IOTF overweight cut-off | Medium |
| `weight_z_mean` 0.35, `weight_z_sd` 0.8: 27.3% of 20,000 drawn girls aged 5 to 17 at or above the CDC 85th BMI centile, 8.1% at or above the 95th | Synthetic | derived | Calibrated knobs (grid of mean 0.2 to 0.6, SD 0.7 to 1.2) | Knob |

## 4. Faltering and gaining

| Figure | Place and year | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| Weight faltering = conditional weight gain below the 5th centile, where conditional weight gain is the change in weight SD score adjusted for birth weight (the Thrive Index); 774 term infants | UK (Gateshead), 1999-2000 births | Wright CM, Parkinson KN, Drewett RF, Arch Dis Child 2006;91(4):312-7, doi:10.1136/adc.2005.077750 | abstract (PubMed) | The definition | High |
| 92 children (10%) faltered at some time; 36 (4%) had sustained faltering in two or more of four age bands in the first year | UK, 1999-2000 births | the same | search summary | `faltering` = 0.04 | Medium |
| NICE thresholds for concern: a fall across 1, 2 or 3 or more weight centile spaces for birth weight below the 9th, between the 9th and 91st, above the 91st centile | UK, 2017 | NICE NG75, recommendation 1.2.1, https://www.nice.org.uk/guidance/ng75 | search summary (the page refused the fetch) | `faltering_drop` = 2.0, three centile spaces | Medium |
| A centile space is two thirds of a z-score: lines at z = -2, -4/3, -2/3 and 0 fall at centiles 2.3, 9.1, 25.2 and 50, the 2nd, 9th, 25th and 50th lines of the charts | - | `growth.centile` | derived | The 0.67 of the test | High |
| Onset age of faltering | Not found | - | - | A judgement: uniform in the first 18 months | - |
| Catch-up after faltering | Not found | - | - | A judgement: the drop is permanent, with no catch-up | - |
| LSAC children 4-5 followed to 10-11: stable normal weight 68%, persistent overweight 15%, late-onset overweight 14%, resolving 3% (IOTF cut-offs) | AU, 2004-2010 | Jansen PW, Mensah FK, Nicholson JM, Wake M, PLoS ONE 2013;8(7):e69676, doi:10.1371/journal.pone.0069676 | page (fetched summary) | `gaining` = 0.14 | Medium |
| How fast a late-onset child crosses centiles | Not found: the paper shows it only in a figure | - | - | `gain_per_year` = 0.15, a judgement: about one z-score over the six years 4-5 to 10-11 | - |
| Onset of gaining | Not found | - | - | A judgement: uniform between 4 and 12 years | - |

## 5. The rest of the growth parameters

| Figure | Place and year | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| Correlation of height-for-age and weight-for-age z-scores: 0.63 to 0.75 in US NHANES, 0.72 in Poland and Greenland | Several, to 2022 | Naga Rajeev L et al., Int J Epidemiol 2022;51(3):1012-1021, doi:10.1093/ije/dyab238 | search summary | `correlation` = 0.7 | Medium |
| Technical error of measurement in the WHO MGRS: length 0.38 cm, head circumference 0.24 cm | WHO, 2006 | WHO Multicentre Growth Reference Study Group, Acta Paediatr Suppl 2006;450:38-46, doi:10.1111/j.1651-2227.2006.tb02374.x | search summary | `measurement_sd` height and head | Medium |
| Largest allowed difference between two readings: weight 100 g, length 7 mm, head 5 mm | WHO, 2006 | the same | search summary | `measurement_sd` weight 0.05 kg, a judgement | Medium |
| Head circumference z-score: independent of weight and length | Not found | - | - | A judgement | - |
