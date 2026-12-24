# 7. Children

[Back to the guide](README.md)

A child is a patient under 18 on the cohort's date (`--as-of`). Children are drawn on a path of
their own (`cohort/children.py`), so no adult is redrawn or altered by them. The parameters are
in `data/children.toml`, `data/immunisation.toml`, `data/acute.toml`,
`data/child_conditions.toml`, `data/child_letters.toml`, `data/ed.toml`, `data/ward.toml` and
`data/diabetes.toml`, each value with its source or marked a judgement or knob. The
research, with how each figure was read, is in
[`research_notes/Children, November 2026/`](../../../research_notes/Children%2C%20November%202026/),
and the design in
[`docs/superpowers/specs/2026-11-30-paediatric-records-design.md`](../../superpowers/specs/2026-11-30-paediatric-records-design.md)
(part 3's in
[`2026-12-06-paediatric-reports-design.md`](../../superpowers/specs/2026-12-06-paediatric-reports-design.md)).

The work came in five parts so far, all done: households, growth, immunisations and the nurse's
visits (part 1); acute illnesses (2a); long-term conditions, type 1 diabetes among them, and
influenza for children at risk (2b); tests, their reports and intervals by age (3); the letters of
the fracture clinic (4a), the ADHD paediatrician (4b), the emergency department (4c), the ward (4d)
and the diabetes team (4e); and the admission at the diagnosis of type 1 diabetes (5a). Later
admissions for ketoacidosis or severe hypoglycaemia are to come.

**Confirmed and owed.** The maintainer confirmed the judgements of `children.toml` and the
immunisation model (2026-12-02) and of a child's tests (part 3, 2026-12-06) but one, not shown: a
neutrophil count over 30 in about 1 in 25 children with consolidation. Still owed: that one, those
of `acute.toml` and `child_conditions.toml`, the influenza brands at 5 to 17 (`immunisation.toml`),
and one point of 4c's visits ([chapter 10](10-rulings.md#decisions-owed)). The examples of the
letters of 4b to 4d were judged realistic on 2026-12-11.

## Who is a child, and how many

Each patient number is a child or an adult by a draw of its own, so a larger cohort keeps the
children it had. The share is that of people with an MBS primary care service by a GP in 2025 who
were aged 0 to 17: **20.2%** (the Department of Health workbook the adults' ages come from, with
15–17 taken as three fifths of the 15–19 group). `--child-share` sets another share; 0 gives an
adult cohort. A remote practice has 34.8% ([chapter 2](02-population-and-practices.md)).

| What | Value | Status |
|---|---|---|
| Ages | 0–4 29.9%, 5–9 26.6%, 10–14 26.7%, 15–17 16.8%; the day of birth evenly within the band | Cited: the same workbook, 2025 |
| Girls | 49% to 14 years, 55% at 15–17 | Judgement: the workbook splits patients by sex in total only. About 48.7% of births are girls; women are 54.5% of adults aged 18–44 who saw a GP |

## A child's household

A child is drawn into the household of an adult patient with a lower number where one fits, so a
larger cohort keeps every family it had. Up to 40 earlier patients are tried at random
(`parent_tries`, a knob), and the first who fits is the parent:

- aged 18 to 45 at the child's birth for a mother, 18 to 55 for a father, which holds 99.3% and
  99.4% of births (ABS, *Births, Australia, 2024*);
- alive throughout the history: a child is never linked to a parent who died;
- not drawn as an adult's twin or same-name relative;
- with fewer than four children in the cohort (`max_children`, a knob: a parent and four children
  fill one Medicare card of five names), and none born within 300 days of this one (a judgement),
  so there are no twins among children.

A linked child takes the parent's family name, address, practice, Aboriginal and Torres Strait
Islander status and Medicare card, with a reference number of their own, and a concession card
where the parent holds one (not a Seniors Health Card). The parent is the next of kin. One parent
is linked, never two. A child with no parent who fits has a household of their own, with their
mother (97%) as next of kin who is not a patient (a judgement from the Longitudinal Study of
Australian Children, where the mother was the primary carer in 97% of families).

**Stated simplifications:**

- The family name is the parent's for every child. This is right for about 90% of children
  linked to a father and 61% linked to a mother (Victorian births 2005–2010, as reported by ABC
  News, read as a search summary).
- Nearly every child is linked (98.3% to 100% as measured), more than in a real practice, where
  many children's parents attend elsewhere.
- Parents are older at a child's birth than Australia's (mothers' median 34 against 32.1;
  fathers' 41 against 33.9), because the age windows are filled almost evenly.
- A child's Aboriginal and Torres Strait Islander status follows the parent's, so 2.9% of
  children with a status recorded are Aboriginal or Torres Strait Islander, against the ABS's
  6.5% to 7.0%.
- A child's gender is their sex. Identity noise does not reach a child.
- A person with only one name can be a parent, and the one name is then the child's family name:
  Emma, the child of Eric, is Emma Eric (the maintainer's ruling of 2026-12-02, issue 47; the
  maintainer sees patients with a single name).

## Growth

A child's weight, height and head circumference follow the charts Australian practice uses: the
**WHO Child Growth Standards from birth to 24 months**, which all Australian jurisdictions agreed
to adopt in 2012, and the **CDC 2000 charts from 24 months**, which the NHMRC's dietary guidelines
suggest (Royal Children's Hospital Melbourne, "The 10 top things about growth charts", 2013).
Under 24 months height is recumbent length. The charts' L, M and S values are in
`data/growth_who.csv` and `data/growth_cdc.csv`, unchanged.

| What | Value | Status |
|---|---|---|
| A child's place on the charts | Weight z-score with mean 0.35 and SD 0.8; height correlated with it at 0.7; head independent | Calibrated: on 20,000 girls aged 5 to 17, 27.3% at or above the CDC 85th BMI centile and 8.1% at the 95th, against 27.7% overweight or obese and 8.3% obese among children of 5 to 17 (ABS, *Waist circumference and BMI*, 2022). Correlation from US NHANES (search summary). Head a judgement |
| Weight that falters in infancy | 4% of children; weight z falls by 2.0 over six months, beginning in the first 18 months | Cited: 4% of term infants had sustained faltering (Gateshead Millennium Study, Wright et al., *Arch Dis Child* 2006); the fall is NICE NG75's threshold for concern; onset and permanence are judgements |
| Weight that rises across centiles | 14% of children, from an age between 4 and 12, by 0.15 z a year, to a z-score of 2.5 at most | Cited: the late-onset overweight group of LSAC (Jansen et al., *PLoS ONE* 2013); rate, onset and ceiling are judgements |
| Measurement error | SD 0.38 cm for length and height, 0.24 cm for head, 0.05 kg for weight | Cited: WHO Multicentre Growth Reference Study (search summary); weight a judgement |

The two charts disagree where they meet at 24 months (WHO's median length is 1.4 cm above the
CDC's median height). So a child's size is kept continuous and the difference is spread over the
following year (`chart_blend_months`, 12, a knob): their centile on the CDC chart drifts to its
place between 2 and 3 years, as on a real change of chart.

**The WHO tables are in the repository by the maintainer's ruling of 2026-12-01.** WHO's terms
allow extracts for research or private study with acknowledgement; the maintainer clarified this
use with WHO for an earlier project (GNUmed), and WHO's concern was with reproductions in print.
WHO also distributes the same standards under GPL-3 in its R package `anthro`. The CDC charts
are in the public domain. Each cohort's manifest acknowledges both.

## Immunisations

Every child has their whole immunisation history since birth (`cohort/immunisation.py`). Each dose
follows the **National Immunisation Program schedule in force on the day it fell due**:
`immunisation.toml` holds the schedule as dated eras, 134 rows from the schedule of 2008 to the one
current from 9 October 2026, with the extra doses for Aboriginal and Torres Strait Islander
children (pneumococcal, hepatitis A, meningococcal B) and the state meningococcal B programs (SA
from 2018, Queensland from 2024, NT from 2025, Tasmania from 2026). Each era cites the NCIRS
history tables, the NIP schedules of the day (archived copies), Victoria's vaccine history
timeline, the Australian Immunisation Handbook or a state's health department. A child born before
2008 is given the 2008 schedule.

**How timely each child is.** A child is one kind for life: on time 86.2%, late 5.0%, partial
5.5% (each dose missed with probability 0.2), or none 3.3%. The last is the share with registered
or presumed vaccination objection in 2013 (Beard et al., *Med J Aust* 2016). Of those with none,
60% have a recorded refusal (a judgement). The other shares and the lateness are calibrated
together to the Australian Immunisation Register:

| | Register, 2025 | Cohort (seeds 9, 1 and 2) |
|---|---|---|
| Fully vaccinated at 12 months | 90.5% | 92.1% to 92.6% |
| Fully vaccinated at 24 months | 88.4% | 89.5% to 89.8% |
| Fully vaccinated at 60 months | 92.5% | 91.9% |
| DTP dose 2 within 30 days of 4 months | 79.7% | 78.0% to 78.3% |
| MMR dose 1 within 30 days of 12 months | 64.8% | 67.9% to 68.6% |

(Register figures: NCIRS, *Annual Immunisation Coverage Report 2025 – Summary*.)

**Where each dose is given:**

- **The birth dose** of hepatitis B in hospital, for 91.9% (timely in NSW in 2023; no national
  figure was found).
- **School doses** (dTpa and HPV in year 7, meningococcal ACWY in year 10, the adolescent state
  meningococcal B doses) within 90 days of the age they are due (a judgement), never in the summer
  holidays, and reaching the practice's record for half (a knob).
- **Another provider** gives the practice-setting doses of some children: 1 minus the share of vaccinations of children under 7 given in general
  practice in their state in 2021, from 6.3% in Tasmania to 80.1% in the NT (NCIRS, 2021).
- **Influenza** from 6 months to under 5 years, in seasons from 2019, at 27.6% a season (2024
  coverage, NCIRS), given with schedule doses where one falls within 28 days. A child with severe
  asthma or type 1 diabetes, conditions for which the program funds the vaccine every year, is
  offered it at any age from 6 months, at 0.4 and 0.6 a season (judgements: no figure was found),
  with two doses in a first season under 9 years (Australian Immunisation Handbook, 2026), and
  never at a schedule visit before the child was at risk.
- **Brands** follow the eras; where a schedule names two, each is drawn at even odds, and a course
  keeps its first brand (judgements: no shares were found).

A dose the practice gave during the history has a batch number (two letters and four digits,
never a real one), a site (anterolateral thigh under 12 months, deltoid from 12 months, sides
alternating), the nurse and the visit. A dose given elsewhere has less, as a register import would.

## The practice nurse's visits and notes

Each day of the history on which the practice gave a child doses is one visit with a nurse of the
practice, and one note: the child's age; each dose with what it protects against, its brand,
dose number, batch and site; any measurements with their centiles; "Observed for 15 minutes. No
immediate reaction." (the Handbook's 15 minutes); a catch-up line where a dose was given more than
30 days late; the doses still outstanding; and when the next dose is due.

A child is weighed and measured at 85% of visits under 24 months and 50% after (judgements:
85.2% of child and family health nurses regularly measured infants, Laws et al. 2015, as cited in
a scoping review). Nearly every child under 5 has some notes; children aged 10 to 17 have none
within a three-year history, because their remaining doses are given at school, but for the few
medically at risk, who come for influenza.

## Acute illnesses

A child brings acute illnesses to the GP at the rate of their age: MBS GP services per resident
child in 2025 (5.3 a year at 0–4, 2.9 at 5–9, 2.8 at 10–14, 3.5 at 15–17), of which a judged 0.60
are for an acute illness or its review. A girl of 15–17 comes 1.3 times as often as a boy (a
judgement).

**Sixteen presentations**, weighted by age band on BEACH's rates per 100 encounters with children
(a judgement built on Bayram 2015, Biezen 2015, Charles 2004, Harrison 2011 and Henschke 2014):
upper respiratory infection, acute otitis media, viral illness, bronchiolitis (under 2), acute
bronchitis (from 2), tonsillitis, gastroenteritis, conjunctivitis, croup (6 months to 6 years),
viral exanthem, impetigo and laceration; and the four that send a test (below): urinary tract
infection and pneumonia (from 3 months: a younger infant is sent to hospital), ankle sprain and
wrist injury (from 2 years, a judgement the maintainer accepted on 2026-12-06). Respiratory
presentations weigh 1.18 times as much in winter and 0.77 in summer (Biezen 2015). Under 5 a GP
relies mostly on the carer's account (the maintainer, 2026-12-06), so until then the history of a
urinary infection is what the parent has seen.

Each illness is a GP visit (with the child's own GP three times in four) and a note: history,
examination with a temperature and, under 5 or where a dose is calculated, a weight; assessment;
and a plan. No infant under 3 months is drawn febrile, as a GP would send one to hospital.

- **Short courses.** The share treated and the dose come from BEACH, RCH Melbourne's clinical
  practice guidelines and Therapeutic Guidelines as quoted: for example otitis media 0.75
  amoxicillin 30 mg/kg twice daily for 5 days; tonsillitis 0.85 phenoxymethylpenicillin; croup 0.8
  prednisolone 1 mg/kg once. A liquid dose is rounded to half a millilitre and never exceeds the
  maximum; from 12 years, or from 50 kg at any age (the maintainer, 2026-12-06), an oral
  antibiotic is given as capsules or tablets. The course carries its PBS item.
- **Safety net and review.** A safety net in 0.75 of notes; a review asked for in a share set by
  presentation; the child comes back for 0.8 of reviews; 0.2 are not settling (judgements). A
  review not settling that starts nothing new goes by its timing (the maintainer, 2026-12-06):
  within 2 days the current approach continues, with a further review in 1 to 2 days; later the
  diagnosis is reviewed. Later still on amoxicillin (the maintainer, 2026-12-15, issue 54), otitis
  media is switched to amoxicillin with clavulanic acid 22.5 mg/kg (max 875 mg) twice daily for 5
  days (RCH), and pneumonia adds azithromycin 10 mg/kg (max 500 mg) once daily for 3 days
  (Children's Health Queensland); no Australian source names a second medicine for the other
  illnesses. An infant under 12 months whose pneumonia is not settling on its antibiotic is sent
  to the emergency department. A review not attended, or due after the cohort's
  date, is left open.
- **A medicine already being taken.** No medicine is written twice at once (the maintainer,
  2026-12-11; issue 101): the note continues the course that is running and says when it started,
  and for the same illness, with less than 2 days or 25% of the course left, it adds that a change
  of medicine is to be considered if the symptoms persist. A department visit or ward stay whose
  course a GP's later visit would start again is left out.
- **Separate days.** No two of a child's GP visits fall on one day, and none on a day the nurse
  immunises them (issue 55).

### Skin sores in a remote community

With `--remote`, an Aboriginal or Torres Strait Islander child (or one with no status recorded) has
infected skin sores at the rate of remote clinics, in place of the impetigo above (step R3 of issue
120, built on 2026-12-23; `cohort/skin_sores.py`, `data/skin_sores.toml`). How they are treated is
the maintainer's ruling of that day ([chapter 10](10-rulings.md)).

| What | Figure | Basis |
|---|---|---|
| New visits a year | 0.78 at 0–4, 0.66 at 5–9, 0.54 at 10–17 | Hendrickx 2018 under 6; older scaled by Davis 2015; 15–17 a judgement |
| First treatment under 12 | One injection of benzathine benzylpenicillin 0.9, trimethoprim with sulfamethoxazole 0.1 | The ruling; the shares are the session's, accepted. An audit counted the injection in 28 of 39 (Cuningham 2020) |
| First treatment from 12 | Flucloxacillin 2 in 3, the injection 1 in 3 | The same |
| Not healed after 7 to 10 days, swabbed | 0.10, *Staphylococcus aureus* resistant to flucloxacillin | Bowen 2014 |
| Then | Clindamycin 1 in 4, from 15 kg only (so 1 in 5 of all), otherwise trimethoprim with sulfamethoxazole | The ruling; there is no liquid clindamycin |

The doses are those of Queensland's *Primary Clinical Care Manual*. A few swab results are never
answered, as other results are missed, and stay in the record to be found.

### Post-streptococcal glomerulonephritis in a remote community

Some weeks after skin sores or a sore throat a child of the same community may have a puffy face, dark
urine and a high blood pressure (`cohort/apsgn.py` and its three companions, `data/apsgn.toml`; ruled
and built on 2026-12-23). A cohort of 600 has one or two such children.

| What | Figure | Basis |
|---|---|---|
| Cases a year per 100,000 under 15 | 390 in Cape York and the Torres Strait, 155 elsewhere | Ruled; Cropp 2025, Chaturvedi 2018 |
| Ages, boys | 34% under 5, 42% at 5–9, 25% at 10–14; 55% | Chaturvedi 2018 |
| Signs | Visible blood 0.95, high blood pressure 0.86, puffy face 0.50; skin sores before it 0.69, sore throat 0.33 | Cropp 2025 |
| Results (medians) | C3 0.22 g/L, ASOT 635 and anti-DNase B 979 U/mL | Cropp 2025 |
| Low C4 | 0.10 | A judgement: the series run from 0 to 48% |
| Creatinine, blood pressure, protein | An acute kidney injury in about 0.7 of those in hospital | Judgements, between Chong 2023 (44%) and Dowler 2020 (77%) |
| Sent to hospital | 0.76 Queensland, 0.92 Northern Territory, 0.98 Western Australia; a median of 6 days | Cropp 2025, Chaturvedi 2018, the Kimberley's guideline, the Territory's bulletin |
| Follow-up | Weekly, with a review at 6 to 8 weeks; in the Territory a review at 12 weeks; 0.57 come to it | Ruled; Chong 2023 |
| The household: who comes | The brothers and sisters who are patients, for 0.63 of cases, 1 to 5 days later; nobody in New South Wales, where the illness is not notifiable | Ruled 2026-12-19 (no contact traced where it is not notifiable); Cropp 2025 (contacts documented for 43 of 68 cases), a reading; the days a judgement on the Kimberley's guideline |
| The household: what is found | Skin sores in 0.445; a normal blood pressure and a clear dipstick in all | Bowen 2015; cases found by a urine test alone are not modelled |
| The household: penicillin | With sores at any age; without, at 1 to 14 in the Territory, 1 to 17 in Queensland, nobody in Western Australia; not within 28 days of another injection | Ruled 2026-12-23; the 28 days a judgement |
| Years later | One adult in twenty had it as a child; their usual urine albumin/creatinine ratio is 3.4 mg/mmol or more in 0.37 to 0.73, by age and sex, from 20 on, and kidney disease is recorded if it stays so | Ruled 2026-12-23 and 24; Hoy 2012 ([chapter 3](03-conditions.md#in-a-remote-community)) |

The laboratory's intervals for C3 and C4 are Monash Pathology's and the upper limits of the antibodies
RHDAustralia's, all by age. The child who stops coming is not marked: the record only ends.

## Tests and their reports

A first visit may send a test, and its report reaches the feed as an adult's does (part 3, and the
maintainer's rulings on it of 2026-12-06; `cohort/acute_tests.py`, `[tests]` in `data/acute.toml`;
the research in `paediatric_reports.md`).

| Test | Sent at | What it finds | Basis |
|---|---|---|---|
| Urine microscopy and culture | 0.95 of urinary tract infections | An organism 0.50 (*E. coli* 0.85 of them, *Proteus* 0.08, *Klebsiella* 0.07), no growth 0.35, mixed growth 0.15 (0.25 under 3 years, a clean catch; 0.08 from 5). *E. coli* resistant to amoxicillin 42%, trimethoprim 22%, amoxicillin with clavulanic acid 12%, cefalexin 8% | RCH; Butler 2015; Tosif 2012; Boon 2021; AURA 2023; the shares are judgements |
| Chest X-ray | 0.02 of pneumonias | Consolidation 0.20, viral changes 0.25, normal 0.55 | The maintainer's figure (2026-12-06) and RCH for the 0.02; Williams 2013, Ramgopal 2022 |
| Ankle X-ray | 0.40 of ankle sprains | A fracture 0.12 | Henschke 2014; Dowling 2009, a judgement below emergency departments' 21% |
| Wrist X-ray | 0.57 of wrist injuries | A fracture 0.35 at every age: a buckle (torus) fracture on 0.27 of films under 8 years, 0.25 at 8 to 12, 0.08 at 13 to 15, 0.03 from 16, another fracture on the rest | Henschke 2014; Slaar 2012 and 2016, Snelling 2021 and 2024, a judgement below emergency departments'; by age a judgement on Shah 2023's mean ages, asked for and confirmed by the maintainer (2026-12-06) |
| Full blood count and CRP | 0.10 of pneumonias, 0.03 of viral illnesses | Neutrophils and CRP by the illness: a viral illness 4.5 and 7 mg/L (medians), pneumonia without consolidation 7 and 20, with consolidation 8.5 and 50 | Biezen 2015; Verbakel 2016, Ramgopal 2023; the 0.03 and the draws are judgements |

- **Reports.** A culture is reported two or three days after the visit (on the next working day
  where that day is none), an X-ray one or two working days after it, blood 4 to 30 hours after it
  is collected (on the next working morning: a simplification). Each is in `feed.hl7`,
  `documents.jsonl` and `cohort.sqlite`, under the practice's own number for the child. Its
  requester is the GP the child saw that day, who is another GP of the practice at one visit in
  four (the maintainer, 2026-12-06; issue 73). No incidental finding is planted in a child's film.
  A report due on or after the cohort's date is not in the record.
- **The notes follow the results.** The first note names the test. A review states the result of a
  report that is in, and says one is awaited otherwise. A result needs action where the organism
  is resistant to the antibiotic given (the antibiotic is changed), where a film shows
  consolidation in a child given no antibiotic (amoxicillin is started, even where the review
  finds the child better: common practice, the maintainer, 2026-12-06), and for a fracture (a
  buckle fracture is splinted, another is referred to the fracture clinic: RCH). It is answered on
  the next working day the child has no other visit, at the review if that falls then or at a
  visit of its own (reason `results review`). A blood result is stated and never acted on, even at
  an alert limit (accepted by the maintainer, 2026-12-06).
- **Missed results.** A GP should answer every result that needs action, and some are missed
  regardless (the maintainer, 2026-12-06): 0.07 are missed, a knob (Casalino 2009, adults in
  United States primary care), and stay unanswered in the record for a reader to find.
- **Seldom told.** A result that asks for no change in management "can be answered by phone", and
  "most normal results are never told, unless they change management or patient anxious about
  them" (the maintainer, 2026-12-06): a culture with no growth or a susceptible organism, a film
  with no fracture, a blood result. For about 1 in 20 (the maintainer's figure) the GP who sent
  the test telephones on the working day after the report, or the next one the child has no other
  visit (an encounter by `telehealth`, reason `results review`, and a note titled "Telephone:"
  that writes no medicine), unless a review has stated the result by then. A review that happens
  anyway states the result. The note's wording is confirmed as realistic, and a culture with no
  growth does not stop the antibiotic of a child who had symptoms (the maintainer, 2026-12-06).
- **Treatment.** A urinary infection is always treated: cefalexin for 0.9, trimethoprim with
  sulfamethoxazole for 0.1, for 5 days (RCH; the shares a judgement). Pneumonia is given
  amoxicillin three times daily for 5 days in 0.7 and reviewed in one or two days in 0.7.
- **Intervals of the child's age.** Every result carries the reference interval and alert limits
  of the child's age ([chapter 5](05-pathology.md#reference-intervals-and-flags)). A healthy
  child's value is drawn log-normally from the printed interval, its limits taken as the 2.5th and
  97.5th centiles, so about one in twenty is flagged.

In 5,000 patients (seed 1) the 992 children's visits send 230 tests: 100 urine cultures, 65 wrist
and 41 ankle X-rays, 3 chest X-rays and 21 blood collections. 29 results need action, and each is
answered at a visit of its own; of those that need none 6 are told by telephone and 46 stated at a
review, and 62 of the 230 tests were sent by another GP than the child's own.

## Letters

A child's letters come from the hospital or specialist who sees them: the fracture clinic (pull
request 4a; the design is `docs/superpowers/specs/2026-12-07-fracture-clinic-letters-design.md`),
the paediatrician who sees a child with ADHD (4b), the emergency department that sends a child home
(4c), the ward that admits one (4d), each below, and the diabetes team (4e, under Type 1 diabetes).

- **Who.** A child whose fracture the GP referred (an undisplaced distal radius or distal fibula
  fracture; see above), at a result contact or at the review. A missed fracture has no referral, so
  no letter.
- **When.** On RCH's schedule (read 2026-12-07): the wrist 2 to 7 days after the backslab and at 6
  weeks; the ankle at 7 to 10 days and at 4 weeks. Visits fall Monday to Friday, and not on a fixed
  national holiday: a day that does not is moved to the next that does. Every referred child
  attends, and every fracture keeps its position (judgements).
- **What.** The clinic writes to the GP who referred after each visit (the maintainer, 2026-12-07:
  "Clinic writes after each visit (most do)"), and discharges the child once the fracture has healed
  ("Discharges always after healing"): the first letter gives the clinic's X-ray, the cast and its
  care, and the next visit's date; the second the cast off, the film healed, the return to sport and
  the discharge. The ankle's return to sport over 2 weeks is a judgement on Lurie Children's
  Hospital's "4-6 weeks". The wording is in `data/child_letters.toml`. The maintainer confirmed the
  letters on the examples: "Very good - matches my own experience" (2026-12-07).
- **Not yet.** No GP's note reads a fracture clinic letter.

### The paediatrician's ADHD letters (part 4b)

The design is `docs/superpowers/specs/2026-12-07-adhd-paediatrician-letters-design.md`; the code
`cohort/adhd_course.py` (the visits) and `cohort/adhd_letters.py` (the letters and the GP's notes).

- **The principle** (the maintainer, 2026-12-07): a specialist's letter changes the treatment,
  and the GP's note records it. "Change the current medication according to the specialist report
  and include a GP note stating that the medication was changed according to the specialist
  report - because this is what a real health record would reflect in most cases. If a report
  suggests a medication without dose (uncommon, but does happen), I'd suggest the lowest
  recommended starting dose to begin with (which is what I usually do)."
- **Visits.** One paediatrician sees the child from the assessment that diagnoses ADHD. A medicine
  starts at the lowest starting dose of its product information; titration visits every 14 to 28
  days raise a stimulant a step until the child's settled dose (PBS dispensing by strength for
  methylphenidate and lisdexamfetamine, all ages; a judgement for dexamfetamine), and take
  atomoxetine to its target dose by weight at the first; reviews follow every 6 months, or every 12
  once the GP writes the scripts, and may raise the dose as the child grows. A stimulant is raised
  no higher than a ceiling by weight (methylphenidate 2, lisdexamfetamine 1, dexamfetamine 0.75
  mg/kg a day, from NSW Health), with the adult dose above it, as the maintainer ruled on
  2026-12-08. Dexamfetamine comes in one strength, a 5 mg tablet, so its lines state each dose's mg
  after the tablets ("half a tablet (2.5 mg) in the morning": the maintainer's wording, 2026-12-09).
  An untreated child is reviewed yearly. The stop visit ends the medicine.
- **Letters.** Each visit brings a letter to the child's GP: progress, weight and height, "blood
  pressure and pulse normal for age" (in words: no model of either), and the plan. In 1 start in
  20 the letter names the medicine without a dose.
- **The record.** The GP files a letter usually 3 to 10 days after the visit, moved to a working
  day. A change stops the old medicine entry and starts the new one that day, and the GP's note
  "Correspondence: paediatrician" says it was changed as advised. The start is recorded in the GP's diagnosis note,
  which names the letter, and an undosed start at the lowest recommended starting dose. The GP's
  own ADHD reviews begin once the paediatrician hands the scripts over at the settled dose. Who is
  diagnosed, when, and the medicine are as before; the stop is filed on the next working day on or
  after the drawn stop day (the calibration is in years, so a day or two does not move it).
- **Owed.** Every value above is a judgement or a reading the maintainer is to confirm on drawn
  examples (chapter 10). Not yet: a switch of medicine, a dose lowered, blood pressure and pulse as
  numbers, the GP's referral letter.

### The emergency department's summaries (part 4c)

The design is `docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md`; the
code `cohort/ed_visits.py` (the visits) and `cohort/ed_summaries.py` (the summaries and the GP's
notes); the parameters and wording `data/ed.toml`; the research
`research_notes/Children, November 2026/emergency_department.md`.

- **Who and how often.** A child goes at the rate of their age and sex (AIHW 2024-25; 5 to 17 a
  judgement on it), for 17 presentations: minor head injury, laceration, fracture, sprain,
  gastroenteritis, viral illness, fever in an infant of 29 to 90 days, upper respiratory tract
  infection, otitis media, bronchiolitis, croup, asthma, pneumonia, abdominal pain, cellulitis,
  urinary tract infection and febrile seizure. Each presentation's share of the visits, and the
  share of its kind sent home, are judgements on AIHW, PREDICT and Crilly 2024. Only the visits
  that end in going home are drawn here; admission is part 4d, below.
- **Three routes.** Straight there; sent by the GP (about 0.12 of an illness's visits, 0.06 of an
  injury's, half of a febrile infant's), with the GP's note that refers the same day; or on the GP's
  advice, a few days after a GP visit for bronchiolitis, croup, an asthma flare or pneumonia whose
  safety net named the department and whose review was not planned or not attended (0.25 of them),
  after any later note of that illness. A visit straight there is never on a day the GP saw the
  child, nor inside an illness the GP is managing; a visit on the GP's advice falls inside its own
  illness, but never on a day the GP saw the child nor inside another illness. A child the GP sent
  who is still in the department on the cohort's date has the GP's visit and note, and no summary
  yet.
- **The summary.** Every visit that ends in going home brings the GP a summary (the maintainer,
  2026-12-08), from the state's children's hospital for a quarter of children and otherwise the
  local hospital: arrival, departure and triage category, who saw the child before, the carer's
  account, examination, tests in words, treatment with doses by weight, diagnosis, the medicine
  started and the usual medicines, allergies as the record has them, advice, and the follow-up asked
  of the GP (NSW PD2014_025's content; the RCH guideline of each presentation).
- **The record.** A course the department starts joins the medicine list, and the GP files it
  with a note "Correspondence: emergency department" the next working day (the maintainer,
  2026-12-08); a child already on that drug is told to continue it. After asthma, prednisolone
  from 6, and for half of the under-6s, given in the department and for 1 to 3 days at home (RCH's
  "Avoid steroids" cautions against needless use: the maintainer, 2026-12-09). The summary goes
  out as an adult's discharge summary does (REF^I12, `cohort.sqlite`, `documents/`), but has no admission.
- **Owed.** Every value is a judgement or a reading to confirm on the drawn examples
  (`out/review/ed_summaries_examples.md`; chapter 10). Not yet: the GP visit the summary asks
  for, the department's results in the feed, the fracture clinic's letters after a fracture seen
  there, and poisoning, foreign bodies, burns, dislocations and mental health.

### The ward's discharge summaries (part 4d)

The design is `docs/superpowers/specs/2026-12-08-children-admissions-design.md`, approved by the
maintainer on 2026-12-08; the code `cohort/ward_stays.py` (the stays) and
`cohort/ward_summaries.py` (the summaries and the GP's notes); the parameters and wording
`data/ward.toml`; the research `research_notes/Children, November 2026/admissions.md`.

- **Who and how often.** Medical admissions only (the maintainer, 2026-12-08): bronchiolitis,
  croup, asthma, pneumonia, gastroenteritis, urinary tract infection, cellulitis, febrile seizure
  and the fever of an infant of 29 to 90 days, each at the rate its department visits do not end
  in going home (4c's rate x (1 - `home`) / `home`, so that home and admitted add up to the
  presentation's weight); and the fever of an infant of 28 days or under, every one admitted (its
  weight derived from FIDO's share of febrile infants who are 28 days or under). `home` stays
  Crilly 2024's broad category, about half of croup and asthma admitted (the maintainer's B,
  2026-12-09, chapter 10).
- **Four routes.** Straight there; sent by the GP the same day, with the GP's referral note; on the
  GP's advice after a safety net, as in 4c (a GP note a 4c visit already follows is skipped); and
  the infant under 12 months whose pneumonia is not settling at the GP's review, whom the review
  sends in, always admitted (rare: none in 20,000 patients at seed 3). Apart from the GP visit or
  review that sends the child in, on the day of arrival (routes 2 and 4), a stay never falls on a
  day the GP saw the child, a department visit or another stay, nor spans a clinic visit or a
  laboratory's collection. A child the GP sent who is still in hospital on the cohort's date has the
  GP's visit and note and no summary yet: the medicine list changes when the summary comes.
- **The stay.** What the ward finds and does (oxygen or nasogastric feeds for bronchiolitis,
  intravenous benzylpenicillin for pneumonia that cannot take oral, the newborn's septic work-up
  and what it finds) is drawn first, and the stay's length from that course's own hours, the
  spec's table by presentation the target (bronchiolitis from Crawford 2025, the febrile infants
  from RCH's 36-hour cultures, the rest judgements). The child goes home at that hour, day or
  night: a discharge is the clinician's to judge (the maintainer, 2026-12-09).
- **The summary.** Written at discharge by a paediatric resident for a named consultant, in the
  order of the Commission's 2025 national guideline for electronic discharge summaries:
  presentation details, problems and diagnoses, recommendations near the top, each "For action
  by" the GP or the hospital team, who saw the child before, the clinical summary with
  intravenous doses by weight, allergies, medicines on discharge (new, unchanged, ceased),
  information given and investigations. To the GP who sent the child, or else the usual GP.
- **The record.** A course the ward sends home (prednisolone, amoxicillin, cefalexin) joins the
  medicine list from the discharge day, filed by the GP with a note the next working day. A GP
  course of the same drug running on the day of admission stops that day (the ward took it over);
  one that already runs as long is continued, with no new course. A course the ward has given in
  full sends none home, and the advice says so (no "1 day at home": the maintainer, 2026-12-09).
  Prednisolone has no age floor on the ward. The summary goes out as an
  adult's does (REF^I12, `cohort.sqlite`, `documents/`), with no admission.
- **Owed.** Every value of `ward.toml`, a judgement or reading
  to confirm on the drawn examples (`out/review/ward_summaries_examples.md`; chapter 10). Not
  yet: injuries and abdominal pain admitted, transfer, intensive care, readmission, the GP visit
  or test a summary asks for, and the ward's results in the feed.

## Long-term conditions

A child may have **asthma, atopic eczema, a food allergy** (egg, peanut, tree nuts, cow's milk)
**or allergic rhinitis**. Each has a course: an age at diagnosis, drawn from a curve of the share
diagnosed by each age, and (all but rhinitis) an age at remission. The onset curves are
**derived**: fitted by non-negative least squares so that the share with the condition current
meets the cited figures, and a test holds them within 15%. The fit can be made again:
`uv run python -m synthetichealthdata.cohort.onset_fit` prints each curve beside its fit. The
ages of a curve's points are chosen by hand and the shares at them are fitted, so a curve with
more points than cited figures (eczema, ADHD) has a shape the figures do not settle. The figures:

- asthma: ABS National Health Survey 2022 and AIHW (boys 13.1% at 5–9);
- eczema and food allergy: HealthNuts and SchoolNuts (Melbourne);
- allergic rhinitis: ABS 2022 and HealthNuts.

The remission curves are judgements from the research (eczema half remitted by 6, egg allergy
89% resolved by 6, peanut 29%). A food allergy is drawn mostly in a child whose eczema began
before 2 (SchoolNuts' adjusted odds ratio 14.1, taken as a risk ratio) and in boys (1.3 times
girls); a child born from 2016 has peanut allergy 0.84 times as often (2.6% against 3.1% at 12
months, Soriano et al., JAMA 2022; the maintainer, 2026-12-15).

- **The record.** A condition is a row from its diagnosis; one that resolves keeps its row, with
  the day it resolved (since database format 9). The GP's diagnosis, review and resolution visits
  have notes; review rates are judgements from BEACH and the research.
- **Asthma medicines follow the Australian Asthma Handbook by age**: under 12, salbutamol by
  spacer for all and a preventer for half; from 12, budesonide with formoterol as needed (0.6),
  as maintenance and reliever (0.2), or budesonide with salbutamol (0.2). A written asthma action
  plan is recorded at 0.7 of asthma visits. While asthma is current a child has flares at 0.5 a
  year among the acute illnesses.
- **Severe asthma.** A fifth of children with asthma have it severe for as long as it lasts (the
  share a judgement). Their medicines are the maintainer's choice of 2026-12-05, the Handbook's
  treatment level 3 under 12 and its level 2 from 12: at 1–5 the inhaled steroid with
  montelukast (the steroid alone before 2); at 6–11 fluticasone propionate with salmeterol; from
  12 budesonide with formoterol as maintenance and reliever, which only they take. The other
  children's shares are rescaled so that the figures above hold over all children with asthma.
- **Eczema** is given a topical steroid at diagnosis (judgements on which).
- **Food allergy** goes on the allergy list, with anaphylaxis recorded for 0.3 of peanut and tree
  nut entries and 0.1 of egg and milk. An allergy recorded as anaphylaxis always brings an
  adrenaline device, as ASCIA recommends (the maintainer, 2026-12-15, issue 59); any other brings
  one for 0.8 of peanut or tree nut allergies and 0.2 of egg or milk (150 micrograms, 300 from 5
  years or once weighed at 20 kg or more).

### ADHD, anxiety and depression

- **ADHD** is diagnosed from 4 years. Its onset is fitted so that the share on a medicine at 0–6,
  7–12 and 13–18 is that of PBS stimulant dispensing in 2021 (Wood et al., *Med J Aust* 2023:
  boys 7.3, 72.6 and 57.2 per 1000, girls 2.15, 25.9 and 26.5), with the 0.75 judged to start a
  medicine and the stopping below held: the maintainer's choice of 2026-12-05 (issue 63). So
  about 14% of boys and 6% of girls are diagnosed by 13, most boys at 5–9 and none after 12,
  girls later. At diagnosis 0.75 start methylphenidate, lisdexamfetamine, dexamfetamine or
  atomoxetine in the 2021 dispensing shares by age; before 6 dexamfetamine alone, the only one
  subsidised and registered at that age. A paediatrician starts it and sets the dose (part 4b,
  under Letters); the GP continues the scripts for 0.5 of children (0.8 in Queensland) once the
  paediatrician hands them over, and reviews 6-monthly. Medicines stop at Bruno et al.'s
  persistence (64%, 69% and 19% still taking them 5 years after starting at 0–5, 6–12 and 13–17),
  and after 5 years at the same rate (a judgement).
- **Anxiety and depression** are diagnosed from 15 only (the maintainer's choice of 2026-12-03):
  the research's 15–17 figures from Young Minds Matter, times the 41.6% of adolescents with a
  disorder who saw a GP for it (also the maintainer's choice of 2026-12-03). That gives about 2.5%
  of boys and 3.3% of girls with anxiety on record, and 2.1% and 3.3% with depression. 0.4 start
  fluoxetine, sertraline or escitalopram (0.5, 0.3, 0.2; Wood et al.); the GP prepares a mental
  health treatment plan, refers to a psychologist, and reviews 2.5 times a year. None remits before
  18 (a judgement).

### Type 1 diabetes

A child may have type 1 diabetes at the prevalence of the National Diabetes Register in 2021
(AIHW: 27 per 100,000 at 0–4 and 416 per 100,000 at 15–19; by the cohort's bands 0.03%, 0.12%,
0.28% and 0.40%, a judgement between the published bands). The onset curve is derived to meet
it, from 6 months; it does not remit. This is the **true prevalence**, about one child in 3,000
patients (the maintainer's choice of 2026-12-05): one in about 500 children.

- **Insulin**, by age at diagnosis: an insulin pump with insulin aspart for every child diagnosed
  before 2, as glargine is not studied under 2 in its Australian product information (the
  maintainer, 2026-12-15, issue 68); pens of insulin glargine and insulin aspart for every other
  child, of whom some change to a pump 6 to 12 months later (the maintainer, 2026-12-16; part 5a,
  below). No dose is written, as for an adult's insulin: it is the child's own, set by the diabetes
  team. Every child has a glucagon kit on the medicine list (1 mg, PBS 1449G; the maintainer,
  2026-12-16).
- **The GP** records the diagnosis, made at a hospital admission (part 5a), at the first visit after
  the discharge, and reviews the diabetes 0.5 times a year (a judgement). Not yet: type 2 diabetes
  in very obese children from 10 (a roadmap candidate).

**The diabetes team (part 4e).** Design
`docs/superpowers/specs/2026-12-09-diabetes-care-letters-design.md` (approved 2026-12-09; rulings
in chapter 10); code `cohort/diabetes_course.py`, `diabetes_reports.py`, `diabetes_letters.py`;
parameters `data/diabetes.toml`. After each visit a letter to the usual GP states the HbA1c and
where it was measured, weight, height, blood pressure in words, the screen as printed, the plan.

| What | Value | Basis |
|---|---|---|
| Route, drawn once | Hospital clinic 0.79 (the department's hospital: a children's hospital's diabetes service, or a general hospital's paediatric clinic); private rooms 0.21 (an endocrinologist's or a paediatrician's, half each) | The research's national 0.75 and 0.20 with the GP's 0.05 shared out in proportion (a judgement; the maintainer, 2026-12-09: national shares, the GP route later); the half a judgement |
| Visits, HbA1c and reports | First 2 to 6 weeks after the discharge from the admission at diagnosis (5a), then 3.4 a year, each with an HbA1c (58, 62 and 66 mmol/mol under 10, at 10–14 and at 15–17, with the child's own and the visit's spread). A laboratory collects the blood before every private visit and 0.2 of the hospital's (the rest at the point of care); the report is requested by the team and copied to the GP (OBR-28), in both units with no interval, so no flag | ADDN; the spacing, means and shares judgements. A child's HbA1c reported by a laboratory is rare and stays so: the maintainer, 2026-12-06 |
| The screen | Thyroid function and coeliac serology at diagnosis for 0.9, then every 2 and every 2 to 5 years; lipids from 11, 3-yearly; urine albumin/creatinine ratio (ACR) from 11 after 2 to 5 years, yearly; eyes 2-yearly (letter only) | ISPAD 2022 (Limbert); McGee 2020; intervals by age for TSH, free T4, lipids and ACR (SA Pathology), the adult's for tTG-IgA and total IgA (the maintainer, 2026-12-09) |
| Abnormal results | Coeliac serology positive 1.4% at diagnosis, 7.7 per 1,000 a year after: gastroscopy. Hypothyroid 0.3% and 0.5% a year: levothyroxine 25 microgram under 5, 50 from 5, filed by the GP with a note. ACR 3 mg/mmol or more 3% early, 7% from 4 years; LDL over 2.6 mmol/L 25%: repeated with advice. The letter goes by these cut-offs, the copied report by the laboratory's interval, and the two may disagree (the maintainer, 2026-12-16, issue 90) | Pham-Short 2012; ISPAD; Downie 2011; Rodrigues 2026; the thyroid rates and doses judgements. That abnormal results are part of the letter: the maintainer, 2026-12-09 |

**Judged:** the examples (`out/review/diabetes_care_examples.md`) "look realistic" (2026-12-09). Not
yet: the GP route, shares by state, a later admission for ketoacidosis or hypoglycaemia, a coeliac
condition.

**The admission at diagnosis (part 5a).** Design
`docs/superpowers/specs/2026-12-15-diabetes-admission-design.md` (approved by four rulings on
2026-12-16, chapter 10); research `research_notes/Children, November 2026/diabetes_admission.md`;
code `cohort/diabetes_admission.py` (the stay) and `diabetes_admission_summary.py` (its documents);
parameters `[admission]` and `[pump]` of `data/diabetes.toml`. Every child with type 1 diabetes is
admitted on the day of the diagnosis, to the hospital the department names. The record gains the
GP's note of the visit before (`-DMR-1`), the ward's discharge summary (`-DMA-1`, laid out as part
4d's) and the GP's note filing it (`-DMAF-1`), each from its own day; a child still in hospital on
the as-of date has the GP's note alone.

| What | Value | Basis |
|---|---|---|
| How the child came | 0.75 saw a GP first; 0.53 of those were sent in the same day, the others seen a median of 2 days before (1 to 31, 27% over 5) by a GP who did not make the diagnosis. A same-day note records a fingerprick glucose for 0.83 ("HI" over 33.3 mmol/L) | Rodrigues et al. 2021 (Melbourne); the meter's limit a knob |
| Ketoacidosis | 0.64 under 2, 0.35 at 2 to 4, 0.33 at 5 to 9, 0.36 from 10; mild 0.45, moderate 0.25, severe 0.30 | Bell et al. 2025 (New South Wales 2002 to 2019; 16 and 17 as 10 to 15, a judgement); two Melbourne series pooled (a judgement) |
| Results on arrival | Inside the class's limits: pH under 7.3, 7.2, 7.1 or bicarbonate under 18, 10, 5 mmol/L; ketones 3 mmol/L or more; glucose about 29 mmol/L in ketoacidosis and 26 without; HbA1c about 100 mmol/mol (11.3%) | ISPAD 2022 and RCH for the limits; the values inside them judgements |
| Intensive care | Every severe ketoacidosis and any under 2, for 1 or 2 days | RCH's rule (about a third of ketoacidosis; New South Wales records 19%); it "matches reality where available" (the maintainer, 2026-12-16) |
| Days in hospital | Median 5 with ketoacidosis (quartiles 2 and 7), 4 without (2 and 6) | Bell et al. 2025; the ends judgements |
| On discharge | Insulin glargine with insulin aspart (a pump under 2) and a glucagon kit, dated the day of arrival | RCH; the rulings of 2026-12-15 and 2026-12-16 |
| The GP's first visit | 2 to 7 days after the discharge; it continues each medicine "(started in hospital)" | The ruling on issue 67: "within a week of discharge" |
| HbA1c after it | Falls in a straight line from the value at diagnosis to the child's own over 183 days | The ruling of 2026-12-16; the shape a judgement |
| The pump | 0.4 of those diagnosed from 2 to 5 and 0.5 from 5 change at the first clinic visit 183 to 365 days after the diagnosis; the letter says so and the GP files it 3 to 10 days later (`-DMF-n`) | The ruling of 2026-12-16; RCH's wait "approximately 6-12 months"; the shares as before (ADDN; a judgement) |

The days of the stay, and of the GP's visit before, are kept free of every other GP visit,
department visit and ward stay, and of every fracture clinic's or paediatrician's visit, collection
and X-ray: one due then is moved to a day outside the stay. The stay itself is placed clear of the
days of the child's vaccinations, at the practice, at school or elsewhere. **Judged:** the examples
(`out/review/diabetes_admission_examples.md`) "appear realistic" (2026-12-16). Not drawn: a remote
hospital without intensive care, which manages the child in its emergency department until
stabilised (the exception).

## Coding of children's conditions

Asthma, depression and anxiety use the adults' ICD-11 entities. The entities of eczema, allergic
rhinitis, food hypersensitivity (4A85.2, one row per food), ADHD (6A05) and type 1 diabetes (5A10)
were read from Wikidata and are still to be confirmed against WHO's API.
