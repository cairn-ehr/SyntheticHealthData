# Evidence for a child's family: the parent's age, the family name, the Medicare card, the next of kin

Research date: 2026-11-30. Task 3 of the paediatric records work.

## How to read this file

- **How read** column: `data file` = I downloaded the data and read the numbers; `search summary` = I read a
  web search's summary of the page, not the page; `derived` = my arithmetic on figures read from the cited
  source.
- **Not found** means no source could be reached, and the parameter is a marked judgement.

## 1. The parents' ages at a birth

Source for every figure in this section: ABS, *Births, Australia, 2024*, Data Explorer datasets
`BIRTHS_AGE_MOTHER` ("Registered births, nuptiality by age of mother, 1975 onwards", version 1.2.0) and
`BIRTHS_AGE_FATHER` ("Registered births, nuptiality by age of father, 1975 onwards", version 1.1.0),
Australia, total of all nuptiality, 2024, read through the ABS data API
(https://data.api.abs.gov.au/rest/data/ABS,BIRTHS_AGE_MOTHER/all?startPeriod=2024&endPeriod=2024 and the
same for `BIRTHS_AGE_FATHER`), downloaded 2026-11-30. Release page:
https://www.abs.gov.au/statistics/people/population/births-australia/2024.

| Figure | Place and year | How read | Use | Confidence |
|---|---|---|---|---|
| 292,318 births by age of mother; 1,286 to mothers under 18, 221 to mothers 49 or over | AU, 2024 | data file | Denominator, and the tails | High |
| Mothers aged 18 to 45: 290,289 of 292,318 = 99.3% (under 18: 0.4%; over 45: 0.3%) | AU, 2024 | derived | `parent_age_at_birth.female` = [18, 45] | High |
| 280,373 births with the father's age stated; 508 to fathers under 18, 542 to fathers 59 or over | AU, 2024 | data file | Denominator, and the tails | High |
| Fathers aged 18 to 55: 278,825 of 280,373 = 99.4% (under 18: 0.2%; over 55: 0.4%) | AU, 2024 | derived | `parent_age_at_birth.male` = [18, 55] | High |
| Median age 32.1 (mothers), 33.9 (fathers) | AU, 2024 | release page, search summary | Context | High |

The children of the cohort were born from 2008 to 2026, when parents were a little younger (the median age of
mothers rose 1.2 years from 2014 to 2024, ABS media release "Median age of parents increases in 2024"). The
range is wide enough that this does not matter: it bounds whom the cohort may link, it does not shape the
distribution.

## 2. Whose family name a child has

| Figure | Place and year | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| Child's surname matches both parents 54.8%; father's but not mother's 35.3%; mother's but not father's 4.5%; mother's with no father listed 1.4%; hyphenated or double-barrelled 2.5%; newly created 2.9% | Victoria, births 2005-2010 | Dempsey and Lindsay (Swinburne, Monash), Victorian Registry of Births, Deaths and Marriages, as reported by ABC News 2017-12-18, https://www.abc.net.au/news/2017-12-18/choosing-a-surname-for-your-child/9200800 | search summary | A child shares the mother's name in about 61% and the father's in about 90% of births | Medium |
| Almost 9 in 10 children are given the father's surname | NSW, recent | McCrindle, https://mccrindle.com.au/article/blog/last-name-mash-ups-give-fascinating-insights-into-changing-social-trends/ | search summary | Agrees with the above | Medium |

Use: a linked child takes the linked parent's family name. That is right for about 90% of children linked to a
father and about 61% linked to a mother; the rest would carry the other parent's or a combined name. A stated
simplification: the cohort does not draw the other parent, and a shared name is what lets a reader see the
family in the record.

## 3. How a child appears on a Medicare card

| Figure | Source | How read | Use | Confidence |
|---|---|---|---|---|
| A baby born in Australia is enrolled in Medicare and listed on a parent's card; everyone on a card shares its card number and each has their own individual reference number (IRN), the digit beside their name | healthdirect, "What is Medicare?", https://www.healthdirect.gov.au/what-is-medicare ; Victorian Child Protection Manual, "Applying for a Medicare number for a child in care", https://www.cpmanual.vic.gov.au/policies-and-procedures/out-home-care/applying-medicare-number-child-care | search summary | A linked child has the parent's card number (first ten digits) and an IRN of their own | Medium to high |
| A person aged 15 or over may ask for a card of their own; they stay listed on the family card | third-party summary of Services Australia's "Get your own Medicare card and number" | search summary | Not modelled: every linked child is on the parent's card | Low |
| A card holds at most five names; a larger family has further cards with the same card number | econnex, https://www.econnex.com.au/health-insurance/blogs/types-of-medicare-cards | search summary | `max_children` = 4 keeps a parent and their children on one card | Low |

## 4. Whom the record of a child names

| Figure | Place and year | Source | How read | Use | Confidence |
|---|---|---|---|---|---|
| The primary carer ("Parent 1") was the child's biological mother in 97% of families at Wave 1 | AU, LSAC 2004 | Gray et al., "Growing Up in Australia: The Longitudinal Study of Australian Children", Australian Economic Review 2009, https://onlinelibrary.wiley.com/doi/full/10.1111/j.1467-8462.2009.00555.x | search summary | `mother_named` | Medium |
| Primary carers were mothers in 95% of single-parent and 97% of couple families, all waves | AU, LSAC to 2015 | LSAC Annual Statistical Report 2015, https://healthinfonet.ecu.edu.au/uploads/resources/32151_32151.pdf | search summary | Agrees | Medium |
| Share of child GP records naming the mother as next of kin or contact | - | **Not found** | - | `mother_named` = 0.97 is a **judgement**: the primary carer stands in for the parent a record names | - |

## 5. Knobs and judgements with no source

| Parameter | Value | Why |
|---|---|---|
| `parent_tries` | 40 | A knob: how many earlier patients are tried as a parent before a child is drawn without one |
| `max_children` | 4 | A knob: a parent and four children fill one five-name Medicare card (section 3) |
| `min_sibling_gap_days` | 300 | A judgement: no two births of one parent closer than about ten months (a pregnancy and a little); twins are not drawn among children |
