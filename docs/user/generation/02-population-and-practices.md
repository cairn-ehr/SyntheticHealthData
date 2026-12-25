# 2. Population, practices and people

[Back to the guide](README.md)

This chapter covers who the adult patients are and where they are seen. Children have a chapter
of their own ([chapter 7](07-children.md)); where something here applies to them too, it says so.
The parameters are in `[population]`, `[practice]`, `[identity]` and `[encounters]` of
`synthetichealthdata/data/cohort.toml`.

## Age and sex

The cohort is the patients on a practice's books, each counted once however often they attend.
An adult's age and sex therefore follow the **people** who saw a GP in 2025, not the encounters:

| Age | 18–44 | 45–64 | 65–74 | 75–84 | 85+ |
|---|---|---|---|---|---|
| Share of adults who saw a GP in 2025 | 42% | 32% | 14% | 9% | 3% |

Women are 53–59% depending on age.

- **Cited.** Department of Health, Disability and Ageing, *General Practice Workforce providing
  Primary Care services in Australia*, calendar years 2020 to 2025 (people with an MBS primary
  care service by a GP in 2025, by age); ABS, *Patient Experiences 2024–25*, Table 2.1 (women
  among people who saw a GP, by age). Ages 18 and 19 are taken as two fifths of the 15–19 band.

By default 80% of adults are then drawn until they have one of the sixteen chronic conditions
(`--chronic-share`). People with a chronic condition are older, so the adults of a cohort are
deliberately older and a little more female than the weights above: about 29%, 35%, 18%, 14% and
5% by the same bands, and 55–56% women (seeds 3 and 5, 5,000 patients). For comparison, BEACH
2015–16 found 56.6% of GP encounters were with women.

## Practices, GPs and nurses

| What | Value | Status |
|---|---|---|
| Adults per full-time GP | 620 | Cited: 22.85 million patients over 30,476 GP full-time equivalents (the same workbook) |
| Full-time equivalent per GP | 0.73 | Cited: 30,476 FTE over 41,862 GPs |
| GPs per practice | 5.9 | Cited: about 7,132 accredited practices (RACGP, *Health of the Nation 2025*) |
| Women among GPs | 51% | Cited: 21,296 of 41,862 |
| Consultations with a GP other than the usual one | 25% in a practice with several GPs | Knob |
| Nurses per GP | 0.35, at least one per practice | Judgement between 0.33 and 0.43 (two figures read as search summaries); confirmed by the maintainer on 2026-12-02 |
| Nurses who are women | 97.3% | Cited: APNA workforce survey 2023 (read as a search summary) |

The number of practices follows from the size of the cohort: practices are sized for the adults
a cohort is expected to hold. A cohort of 300 patients has one GP; 2,000 has four GPs in one
practice; 10,000 has 18 GPs in three practices. `--practices N` spreads a cohort over more.
Patients are shared among a practice's GPs by workload.

A practice nurse has an HPI-I and no Medicare provider number (a judgement: practice nurses do
not bill Medicare in their own right), and is no one's usual GP.

## Where people live

- **State.** A practice's state is drawn by population: NSW 31.1%, Victoria 25.6%, Queensland
  20.5%, WA 11.0%, SA 6.9%, Tasmania 2.1%, ACT 1.8%, NT 1.0% (cited: ABS, *National, state and
  territory population*, March 2026, Table 4, at 30 June 2025).
- **Suburb.** Within the state, a practice's suburb is drawn by the people the 2021 Census
  counted in the suburb's postal area, so a city suburb is far likelier than a country town
  (cited: ABS Census 2021, table G01 by postal area, CC BY 4.0; `data/localities.csv`). The
  suburbs are those of the declared hospitals in `seed_data/`, which cover about half of the
  population.
- **Catchment.** 60% of a practice's patients live in its suburb and the rest in the six nearest
  by postcode (knobs: no figure for practice catchments was looked for).
- **Street addresses** are made up: a number, a name from a short list of trees and shrubs
  (Banksia, Wattle, Jacaranda…) and a kind of street.

## A remote practice

`--remote` makes the cohort the one clinic of a remote Aboriginal and Torres Strait Islander
community (the maintainer's rulings of 2026-12-19, issue 120; `data/remote.toml`,
`cohort/remote.py`). It is never the default. Step R1, built on 2026-12-20, gives the practice its
place and its people; step R2, built on 2026-12-22, the rates of four diseases ([chapter
3](03-conditions.md#in-a-remote-community)); step R3, built on 2026-12-23 and 24, the children's
skin sores and glomerulonephritis ([chapter 7](07-children.md#skin-sores-in-a-remote-community)) and
the adults who had it as children ([chapter 3](03-conditions.md#in-a-remote-community)); step K2 of
issue 134, built on 2026-12-25, the urine albumin of its adults (the same section).

- **Which community.** One of 31: the seventeen towns the generator already knew where half or
  more of the residents are Aboriginal or Torres Strait Islander, and fourteen discrete
  communities with a clinic and no hospital. By the ABS's measure one of them, Cherbourg, is not
  remote but Inner Regional. `--remote "Halls Creek"` names one; `--remote` alone lets the seed
  draw one, in proportion to its people.
- **One clinic.** The practice is named for the community ("Aurukun Health Centre" or "Aurukun
  Community Clinic": wording, the session's call). Every patient lives in the community, and more
  than one practice (`--practices`) is refused.
- **Status.** A patient with a stated status is Aboriginal or Torres Strait Islander with the
  community's share at the 2021 Census, of the residents who stated one. One in five patients has
  no status recorded, as in every cohort (a knob). A child has the status of the parent, and a
  twin or a same-name relative that of the patient they are drawn with.
- **Origin** (Aboriginal, Torres Strait Islander, or both) is the community's own at the Census.
- **Ages and sex.** Those of Aboriginal and Torres Strait Islander people living in Remote and
  Very Remote Australia: 34.8% are children (20.2% in an ordinary cohort, which `--child-share`
  still overrides), and of the adults 62.0% are 18 to 44, 30.0% are 45 to 64, 6.0% are 65 to 74,
  1.8% are 75 to 84 and 0.3% are older (42%, 32%, 14%, 9% and 3% in an ordinary cohort). Women
  are 50.6%, 51.9%, 53.8% and 59.4% of the bands to 75 and over. As in every cohort, drawing most
  adults until they have a chronic condition makes the cohort older than these weights.

| Community | State | Postcode | People | Aboriginal and Torres Strait Islander | Non-Indigenous | Share of those stated | Aboriginal / Torres Strait Islander / both |
|---|---|---|---:|---:|---:|---:|---|
| Looma | WA | 6728 | 412 | 397 | 6 | 99% | 393 / 0 / 0 |
| Balgo | WA | 6770 | 472 | 430 | 37 | 92% | 430 / 0 / 0 |
| Kalumburu | WA | 6740 | 388 | 343 | 23 | 94% | 341 / 0 / 0 |
| Bidyadanga | WA | 6725 | 593 | 517 | 60 | 90% | 517 / 0 / 0 |
| Jigalong | WA | 6753 | 289 | 269 | 17 | 94% | 264 / 0 / 3 |
| Halls Creek | WA | 6770 | 1,605 | 1,133 | 281 | 80% | 1,122 / 0 / 3 |
| Fitzroy Crossing | WA | 6765 | 1,022 | 610 | 330 | 65% | 1,179 / 0 / 10 |
| Wyndham | WA | 6740 | 745 | 448 | 201 | 69% | 445 / 0 / 0 |
| Roebourne | WA | 6718 | 700 | 477 | 171 | 74% | 366 / 0 / 7 |
| Aurukun | QLD | 4892 | 1,101 | 977 | 66 | 94% | 904 / 10 / 66 |
| Kowanyama | QLD | 4892 | 1,079 | 937 | 59 | 94% | 912 / 3 / 18 |
| Pormpuraaw | QLD | 4892 | 606 | 476 | 65 | 88% | 454 / 10 / 19 |
| Lockhart River | QLD | 4892 | 606 | 488 | 66 | 88% | 407 / 10 / 87 |
| Hope Vale | QLD | 4895 | 895 | 804 | 47 | 94% | 851 / 4 / 14 |
| Doomadgee | QLD | 4830 | 1,387 | 1,238 | 96 | 93% | 1,236 / 0 / 3 |
| Mornington Island | QLD | 4871 | 1,022 | 822 | 119 | 87% | 814 / 3 / 5 |
| Normanton | QLD | 4890 | 1,326 | 766 | 427 | 64% | 706 / 9 / 51 |
| Bamaga | QLD | 4876 | 1,180 | 929 | 141 | 87% | 13 / 506 / 410 |
| Thursday Island | QLD | 4875 | 2,805 | 1,939 | 707 | 73% | 103 / 1,697 / 811 |
| Palm Island | QLD | 4816 | 2,098 | 1,918 | 93 | 95% | 1,521 / 19 / 379 |
| Maningrida | NT | 0822 | 2,518 | 2,297 | 185 | 93% | 2,296 / 0 / 0 |
| Wadeye | NT | 0822 | 1,924 | 1,650 | 210 | 89% | 1,630 / 0 / 19 |
| Galiwinku | NT | 0822 | 2,199 | 2,027 | 139 | 94% | 1,980 / 4 / 38 |
| Yuendumu | NT | 0872 | 740 | 617 | 88 | 88% | 613 / 0 / 0 |
| Tennant Creek | NT | 0860 | 2,949 | 1,632 | 1,087 | 60% | 1,696 / 7 / 11 |
| Cherbourg | QLD | 4605 | 1,194 | 1,151 | 14 | 99% | 1,116 / 4 / 33 |
| Woorabinda | QLD | 4702 | 1,019 | 933 | 50 | 95% | 857 / 0 / 74 |
| Wilcannia | NSW | 2836 | 539 | 333 | 84 | 80% | 364 / 0 / 0 |
| Brewarrina | NSW | 2839 | 743 | 403 | 228 | 64% | 435 / 0 / 7 |
| Goodooga | NSW | 2831 | 179 | 129 | 10 | 93% | 129 / 0 / 0 |
| Meekatharra | WA | 6642 | 675 | 372 | 200 | 65% | 412 / 0 / 5 |

All of it is cited: ABS 2021 Census QuickStats of each Urban Centre or Locality (people and
status) and of its Indigenous Location or Area (origin); ABS, *Estimates of Aboriginal and Torres
Strait Islander Australians*, 30 June 2021, Tables 3.1 and 6.1 (ages and sex); the ABS's geography
files for the postcode of a discrete community. The session read each figure at its source on
2026-12-20, and those of the last six towns on 2026-12-22. Its calls, for the maintainer to
correct:

- A resident who stated no status is taken to be as likely Aboriginal or Torres Strait Islander
  as one who did.
- One set of ages serves every community and every patient, non-Indigenous patients too. The first
  25 communities' own Census ages, pooled, are nearly the same (61%, 31%, 6%, 2% and 0.3% of
  adults).
- The source for ages stops at 75 and over; it is split by the communities' own Census counts
  (387 aged 75 to 84, 61 older).
- The sex shares are the residents', where an ordinary cohort has those of people who saw a GP.
- An origin's boundary is the Indigenous Location's or Area's, which is not always the town's.

## Laboratories


A practice has a main laboratory, used by 81% of its patients, and one other. There are four
synthetic laboratory networks in each state, with market shares of 31%, 30%, 20% and 19%. The
81% is from BEACH 2015–16 (GPs with a collection centre at the practice) and the market shares
from one analyst note (Morningstar, April 2024). **This is weak**: no source says how many
laboratories a practice uses.

Every organisation (practice, laboratory, imaging practice, clinic, hospital) is synthetic, and
its HPI-O is derived from its name, so the same organisation always has the same identifier.
No real laboratory's NATA accreditation number is used.

## Names

A given name and a family name are drawn separately, each evenly from a bundled list. Both lists
are built from counts of names that governments publish; neither is a list of people.

| List | Contents | Source |
|---|---|---|
| `data/given_names.csv` | 737 names for women and 522 for men: those given to at least 100 babies of that sex in South Australia from 1944 to 2013 | Government of South Australia, *Popular Baby Names*, "Most popular Baby Names (1944-2013)", CC BY 4.0 |
| `data/surnames.csv` | The 5,000 commonest surnames of the United States 2010 census, less those that half or more of their bearers reported as Hispanic in origin (15% of the list, rare in Australia) | US Census Bureau, *Frequently Occurring Surnames from the 2010 Census*, public domain |

`cohort/namelist.py` builds both lists, refuses a source file whose SHA-256 is not the published
file's, and writes that SHA-256 at the top of each list. The census writes surnames in capitals
without spaces or apostrophes; `Mc` names and 21 others (O'Brien, St John) are put back as people
write them.

**Why these lists.** Until 2026-12-01 names came from a file (`address_book.db`) whose source
was unrecorded. Its name and columns matched a public data set extracted from the 2021 leak of
533 million Facebook accounts, so it probably held the names of real people. It was removed
(issue 42), and the maintainer confirmed the two new sources, and the rule that leaves out
mostly-Hispanic surnames (`HISPANIC_BELOW`, a knob), on 2026-12-02. The file stays in the git
history by the maintainer's decision: `main` was not rewritten.

**Known limitation.** A rare name is as likely as a common one, given names and surnames are not
matched in origin, and no name is written with an accent or in another script, so the cohort
does not reflect Australia's mix of names ([chapter 11](11-limitations.md)).

## Other facts about a person

| What | How it is drawn | Status |
|---|---|---|
| **Middle name** | Half of patients have one | Cited: absent from 41–54% of NSW and WA hospital records (Brown et al., *BMC Med Res Methodol* 2017) |
| **Aboriginal and Torres Strait Islander status** | National codes (1 Aboriginal, 2 Torres Strait Islander, 3 both, 4 neither, 9 not stated), at the 2021 share for the patient's state and age (0.3% to 32%) | Cited: ABS, *Estimates of Aboriginal and Torres Strait Islander Australians*, 30 June 2021; not carried forward to 2025 |
| Status not recorded | 20% of patients (code 9) | Knob, between 4.9% not stated in the 2021 Census and 44.5% missing in 95 general practices in 2011 (Ford et al., *Aust N Z J Public Health* 2019) |
| **Concession card** | Pensioner Concession Card, Commonwealth Seniors Health Card or Health Care Card, at the June 2025 share of the patient's age, 14% to 73% (73% at 65 and over) | Cited: Department of Social Services, *Benefit and Payment Recipient Demographics*, June 2025 quarter, CC BY 3.0 AU |
| **Gender** | The same as sex for most; for 0.5% to 1.8% by age not (trans men, trans women, non-binary people) | Cited: ABS, *Estimates and characteristics of LGBTI+ populations in Australia* 2022, an experimental estimate. Most go by a name of their gender. Messages carry the recorded sex, which reference intervals follow |
| **The name a person goes by** | The usual short form for 60% of people whose given name has one in the list (William as Bill); the middle name for 8% of those who have one | Knobs. A third of inpatients at one Victorian hospital preferred a name other than their legal first name (Parsons et al., *BMJ Open* 2016); no population figure exists |
| **Next of kin** | Four adults in five have one. A partner for nine in ten of people living with one, by sex and age as the 2021 Census found; otherwise a parent, child, sibling, other relative or friend, by age | The share recorded is a knob; whom people name is not measured anywhere, so that part is a judgement |
| **Telephone number** | None | Deliberate: the numbers the regulator reserves for fiction could not be confirmed, and any other number could be a real person's |
| **Twins and same-name relatives** | One patient in 100 is the twin of the patient drawn just before; one in 200 a parent or child with the same given and family name. They share an address, a practice and an Aboriginal and Torres Strait Islander status; twins share a date of birth and a Medicare card | Knobs. 2.7% of Australians are a twin (ABS, *Births* 2025) and 68% of twin pairs are of one sex (Wang et al., *BMC Pregnancy Childbirth* 2018); how often both attend one practice is not known |

These pairs exist to test whether a reader can tell apart different people who look alike; the
record says who they are (`relative_of`, `relation`).

## Deaths

An adult may die during the history, at the yearly probability of death for their age and sex,
0.05% to 13.5% (cited: ABS, *Life expectancy 2022–2024*, Table 9). About 6% of adults do. The
record ends that day: no tests, documents or new medicines follow. The rates are those of all
residents and do not depend on the patient's conditions, so they are a floor. No child dies.

## Visits to the GP

Each routine collection is requested at a visit to the GP up to a week before, each progress
note is written at one, and further consultations bring the yearly number near the MBS figure
for the patient's age: 4.4 a year at 18–19, 9.6 at 65–74, 17.4 at 85 and over (cited: GP services
per patient in 2025). 16% of consultations are by telehealth (cited: Productivity Commission,
*Report on Government Services 2026*). Blood pressure and pulse are taken at visits in person
([chapter 5](05-pathology.md#blood-pressure)). Collections, consultations and imaging fall on
working days: not on a Sunday or a fixed-date national public holiday.
