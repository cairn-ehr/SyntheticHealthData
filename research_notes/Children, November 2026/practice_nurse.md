# Evidence for the practice nurse: how many, how many women, identifiers, who vaccinates

Research date: 2026-11-30. Task 2 of the paediatric records work.

## How to read this file

- **How read** column: `search summary` = I read a web search's summary of the page, not the page (the
  page was blocked or returned binary); `derived` = my arithmetic on figures from the cited sources.
- **Not found** means no source could be reached, and the parameter is a marked judgement.

## 1. Nurses in general practice

| Figure | Place and year | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| 97.3% of 1,428 general practice nurses are women (2.7% men) | AU, APNA survey 2023 | You et al., "Sustaining the General Practice Nursing Workforce in Australia", Nursing & Health Sciences 2025;27:e70130, https://pmc.ncbi.nlm.nih.gov/articles/PMC12069001/ | search summary (PMC and Wiley refused the fetch) | `female_nurse_share` = 0.973 | Medium |
| 13,360 nurses in general practice, 29 hours a week on average | AU, December 2025 | ANMF, "Nursing and midwifery workforce overview", https://anmf.org.au/wp-content/uploads/2026/08/nursing-and-midwifery-workforce-overview-december-2025.pdf | search summary; the PDF text could not be extracted | Numerator of the ratio | Low to medium |
| 40,375 GPs (29,976 FTE) | AU, 2024 | RACGP, Health of the Nation 2025, https://www.racgp.org.au/health-of-the-nation-2025/chapter-4-current-workforce-and-the-future/gp-distribution | search summary | Denominator | Medium |
| Nurses per GP headcount: 13,360 / 40,375 = 0.33 | AU, 2024-25 | derived | derived | Lower bracket | Low: two sources of different years and definitions |
| One practice nurse to 2.3 GPs (0.43) | AU, 2008 | AGPN, cited by the search summary of the APNA literature | search summary | Upper bracket | Low: old |
| More than 90% of practices employ a practice nurse (92% of GPs report one, 2024) | AU, 2023-24 | RACGP Health of the Nation 2023 and 2024 | search summary | Supports "every practice has at least one" | Medium |
| Nurses per practice or per GP in a single survey | - | **Not found** | - | `nurses_per_gp` = 0.35 is a **judgement** between 0.33 and 0.43 | - |

## 2. Identifiers

| Figure | Source | How read | Use | Confidence |
|---|---|---|---|---|
| An Ahpra-registered provider, nurses included, is given an HPI-I with registration | Department of Health, https://www.health.gov.au/topics/health-technologies-and-digital-health/about/healthcare-identifiers ; Services Australia HI Service for individual providers | search summary | A nurse has an `hpii` | Medium |
| A Medicare provider number for a practice nurse | **Not found.** Nurses do not bill Medicare in their own right; the sources say only that an HPI-I and a Medicare provider number are separate. Nurse practitioners aside | - | `provider_number` = "" is a **judgement** | Low |

## 3. Who gives and records childhood vaccines

Registered nurses (and enrolled nurses under a doctor's order) give vaccines in general practice within state
scope of practice; nurse immunisers with approved training may give National Immunisation Program vaccines
without an order. Each vaccination is recorded in the practice record and notified to the Australian
Immunisation Register. Sources (search summaries only; the Handbook itself was not reached):
https://www.health.vic.gov.au/immunisation/nurse-immunisers-requirements-and-responsibilities ,
https://www.act.gov.au/health/vaccines-and-immunisations/nurse-and-midwife-immunisers ,
https://www.servicesaustralia.gov.au/provider-types-who-can-register-vaccination-provider . Confidence medium.
Because enrolled nurses also vaccinate, the model's "RN" title is a simplification.
