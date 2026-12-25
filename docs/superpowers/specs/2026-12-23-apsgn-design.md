# Acute post-streptococcal glomerulonephritis in a remote practice (step R3)

Status: **ruled on 2026-12-23**: question 2 in the maintainer's own words, the other five as proposed ("yes to all").
Issue 120: step R3 of `2026-12-19-remote-practice-design.md`, which is parts C and E of
`2026-12-18-kidney-causes-design.md` with the tests of part B they need.

## Intent

A child of a remote community has skin sores, and some weeks later a puffy face, dark urine and a high blood
pressure. The clinic tests, treats, notifies and sends the child to hospital; the child comes back to weeks of blood
pressures and urine tests. Years later the adult has albumin in the urine. A cohort drawn with `--remote` has none of
this today, and it is what the maintainer asked for first: "especially APSGN which is very common in all indigenous
communities in Australia".

An ordinary cohort does not change.

## What is ruled already

- The rates are published ones, and come with the remote practice (2026-12-19).
- The protocol is that of the practice's state (2026-12-19).
- Albuminuria with a normal eGFR is a part of its own, after this one (2026-12-19).

## What the sources give

Read at the source by the session on 2026-12-23: Chaturvedi 2018 (all), the abstracts of Cropp 2025 and Chong 2023,
and the APSGN section of Queensland's *Primary Clinical Care Manual*, 12th edition, pages 494 to 497, which the
research of 2026-12-18 had not found. Hendrickx 2018 was read through an automated extract of its page. The rest is as
`kidney_causes_apsgn.md` read it.

| What | Figure | Source |
|---|---|---|
| Notified cases (confirmed and probable), First Nations children under 15, per 100,000 a year | 390 (294 to 486) in the Torres Strait and Cape York, 2022 to 2024 | Cropp 2025, doi:10.33321/cdi.2025.49.031 |
| The same, Northern Territory, 2009 to 2016 | 155 | Chaturvedi 2018, doi:10.4269/ajtmh.18-0093, Table 4 |
| Kimberley and Pilbara | no rate for children: 59 cases in the Kimberley in six years, 57 of them under 15 | Kimberley guideline, 2024 |
| Ages of those under 15 | 34% under 5, 42% at 5 to 9, 25% at 10 to 14 | Chaturvedi 2018, Table 2 |
| Boys | 55% | the same |
| Before it | skin sores 69%, sore throat 33%, scabies 12% (some had more than one) | Cropp 2025, confirmed cases |
| How it shows | visible blood in the urine 95%, high blood pressure 86%, puffy face 50%, other swelling 17% | the same |
| Results, median (middle half) | C3 0.22 g/L (0.17 to 0.31); ASOT 635 U/mL (395 to 1,125); anti-DNase B 979 U/mL (534 to 1,515) | the same |
| Acute kidney injury in those admitted | 44% | Chong 2023, doi:10.1111/jpc.16386 |
| Admitted | 76% (Torres and Cape), 92% (Territory), nearly all (Kimberley); median stay 6 days | Cropp 2025; Chaturvedi 2018; NT Bulletin 2025 |
| Followed up within a year of the admission | 57% | Chong 2023 |
| Skin sores, children under 6, Pilbara clinics | 12% of 10.4 presentations a year each | Hendrickx 2018, doi:10.1371/journal.pone.0203684 |
| Adults of one Top End community who had had it as children | one in five of those aged 10 to 39 | Hoy 2012, doi:10.1038/ki.2011.478 (read in full 2026-12-24) |
| Heavy albuminuria (ACR above 34 mg/mmol) years later | 13%, against 4% of those who had not | White 2001, doi:10.5694/j.1326-5377.2001.tb143394.x (read in full 2026-12-24) |

**What that means for a cohort** (the session's arithmetic): 600 patients of Aurukun hold about 165 Aboriginal and
Torres Strait Islander children under 15. Over the three years of the history that is **about two cases** at the Cape
York rate, and about one at the Territory's. A cohort of 3,000 has about ten.

## Proposed: three pull requests

1. **Skin sores at the community's rate, and a case of APSGN**: the clinic's note, the tests, the admission with its
   discharge summary, the follow-up. New results in the feed: C3, C4, ASOT, anti-DNase B, and a urine with dysmorphic
   red cells. ReportTriage must read them first.
2. **The household**: brothers and sisters who are patients of the clinic are examined, and treated by their state's
   rule.
3. **The adult who had it as a child**: a line of the problem list, and more often albumin in the urine.

Left out, each to be named in the limitations: outbreaks and screening of a community, cases found only by a urine
test (4 to 19 times as many, one source says), adults with a new APSGN, a second episode, the flight itself, and
rheumatic fever.

## Questions, as ruled

The proposals of questions 1, 3, 4 and 5 are accepted, and the draft notes read right (question 6).

**1. How often?** Ruled: 390 per 100,000 a year for the communities of Cape York and the Torres Strait, and 155 for
all the others. No rate was found for Western Australia, New South Wales or the rest of Queensland, so the Territory's
serves there.

**2. How are skin sores treated in the clinics you know?** *Ruled on 2026-12-23*: "skin sores in juveniles are
usually treated with intramuscular penicillin, in adolescents and adults more often with Flucloxacillin. A small
number of resistant strains are usually treated with either cotrimoxazole or clindamycin". See "Skin sores, as ruled".

**3. Who in the household gets penicillin?** The protocols differ, and each state would follow its own. Northern
Territory: every contact aged 1 to 14, and anyone with sores or a sore throat. Kimberley: only those with sores.
Queensland's manual leaves it to the Public Health Unit; ruled there, everyone aged 1 to 17, as the general
practice review of 2025 has it, whose authors include Torres and Cape clinicians.

**4. The follow-up in Queensland.** The Kimberley checks blood pressure and urine every week until a review at 6 to 8
weeks; the Territory repeats C3 and C4 at 12 weeks. Queensland's manual gives no days, only a care plan with a
paediatrician. Ruled: as the Kimberley's. And in every state 57% complete it, so that a missing review is there to
be found.

**5. How many adults had it as a child?** The sources disagree. Ruled: **one in twenty** of those born in the
community. Notified cases at today's rates add up to 2% to 6% by the age of 15 (155 to 390 per 100,000 over 15 years),
where the one community that was studied, after two epidemics, had one in five.

**6. Do the notes below read right?** Ruled: yes.

## Skin sores, as ruled

The ruling names the medicines; the shares below are the session's reading of it, accepted with the notes ("yes to
all").

| | Under 12 | From 12 |
|---|---|---|
| First treatment | one injection of benzathine benzylpenicillin 9 in 10; trimethoprim with sulfamethoxazole by mouth 1 in 10 (injection refused, or allergy to penicillin) | flucloxacillin 2 in 3; the injection 1 in 3; with an allergy to penicillin, trimethoprim with sulfamethoxazole |
| Not healed at the review, and the swab grows a resistant *Staphylococcus aureus* | 1 in 10 | 1 in 10 |
| Then | trimethoprim with sulfamethoxazole 3 in 4, clindamycin 1 in 4 | the same |

- **What clinics gave in 2017 and 2018**, found after the ruling: an audit of 15 remote clinics of the Kimberley, the
  Top End and far north Queensland (Cuningham 2020, doi:10.7717/peerj.9409; the session's count of its published data).
  For impetigo under 12, the injection in 28 of 39 treatments (72%) and trimethoprim with sulfamethoxazole in 9 (23%):
  "usually", as ruled, though less than 9 in 10. At 12 to 17 there were five treatments, three of them the injection and
  none flucloxacillin: too few to say. For boils and cellulitis in adults, flucloxacillin or dicloxacillin in 8 of 43,
  trimethoprim with sulfamethoxazole in 12. The accepted shares stand until the maintainer says otherwise.
- **The age of 12** is where the generator already changes from a liquid to capsules (`capsules_from_years`), and
  flucloxacillin is a capsule.
- **One in ten resistant**: in 508 children of twelve remote communities of the Territory, 2009 to 2012, *S. aureus*
  was in 67% of the sores and 15% of its strains were resistant to methicillin, which makes about 10% of sores (Bowen
  2014, doi:10.1186/s12879-014-0727-5). In the trial those children were in, 15% were not healed after a week, with
  the injection and with the tablets alike (doi:10.1016/S0140-6736(14)60841-2). One clinic of the Barkly found far
  more in 2017, 46% of the strains from all its skin swabs (Davey 2019, doi:10.1016/j.pathol.2018.11.010, abstract).
  The manuals ask for a swab mainly of sores that do not heal, so that share is probably above that of all sores.
- **Clindamycin the rarer of the two**: 14% of the strains of the trial were resistant to it and under 1% to
  trimethoprim with sulfamethoxazole (24%, and 10% to trimethoprim, in the Barkly), and it has no liquid for a child.
- **Doses**, Queensland's *Primary Clinical Care Manual*, 12th edition, pages 292 to 301: benzathine benzylpenicillin
  450,000 units under 10 kg, 600,000 under 20 kg, 1.2 million from 20 kg, once; flucloxacillin 500 mg four times a day
  for 7 days (a child 12.5 mg/kg); trimethoprim with sulfamethoxazole 160/800 mg twice a day for 3 days (a child 4
  mg/kg of trimethoprim); clindamycin 450 mg three times a day for 5 days (a child 10 mg/kg), its dose for cellulitis,
  as the manual has none for sores.
- **Where the ruling and the manuals differ.** For a remote community the manuals of Queensland, the Territory and the
  Kimberley give the injection or trimethoprim with sulfamethoxazole for sores at every age. Queensland's keeps
  flucloxacillin for communities that are not remote and have no resistant strains. The ruling is followed, as the
  maintainer's account of what the clinics do. No note says that the choice departs from the manual.
- **No mupirocin ointment** in a remote cohort, where an ordinary one has it for 6 in 10: the manuals of Queensland
  and the Territory both advise against it there.
- **At the diagnosis of APSGN, and for a contact, the injection is given at any age**, by the state's protocol,
  whatever the sores were treated with.
- **Adults wait.** The generator has no visit of an adult for an acute illness, so the adults' half of the ruling is
  used when it has one.

### As built: skin sores

Built on 2026-12-23: `cohort/skin_sores.py`, `data/skin_sores.toml`. The session's calls, to judge:

- **How often.** The sources give a rate under 6 only (Hendrickx 2018): 0.78 new visits a year. Older children have it
  scaled by the shares of one Kimberley community (0.66 at 5 to 9, 0.54 from 10), and 15 to 17 that of 10 to 14. One
  set for every community. This was not put as a question.
- **Who.** A child with no status recorded has them too, as nearly all are Aboriginal or Torres Strait Islander.
- **New visits are 28 days or more apart**, and none begins while the child is on an antibiotic.
- **Only sores that did not heal bring the child back**; the others have no review.
- **Clindamycin only from 15 kg**, the weight one 150 mg capsule is a dose for. So it is the second medicine of 1 in
  5, not 1 in 4.
- **Allergy to penicillin is not drawn in children**, so nobody is given another medicine for it.
- **Flucloxacillin** is prescribed as the PBS item 1527J, which is restricted to serious staphylococcal infection; a
  remote clinic gives it from its own stock.
- **A crash found while measuring**: an antibiotic still running at the as-of date has no end in the record, so the
  search for a free day had none either. It stops at the as-of date.

### As built: the case

Built on 2026-12-23: `cohort/apsgn.py`, `apsgn_record.py`, `apsgn_reports.py`, `apsgn_notes.py`, `data/apsgn.toml`.
The session's calls, to judge:

- **Which sores it follows.** The case moves to 3 to 6 weeks after the clinic's nearest visit for skin sores within
  half a year; without one, the sores "were not brought to the clinic". About one case in five follows a visit on record.
- **Who is kept in the community**: the mildest by blood pressure, with a healthy child's creatinine and potassium and
  less protein. They are seen on three of the next days, and the last visit reads them the C3.
- **How high the blood pressure is**: a median of 15 mmHg above the 95th centile, at most 45. No source gives readings.
- **Creatinine, protein, C4**: judged, as marked in the file. The creatinine gives an acute kidney injury in about 7
  of 10 children in hospital, between the 44% and 77% of two Australian series.
- **No liver function tests**, which the draft note asked for: the laboratory has no intervals of a child's age for them.
- **No blood pressure medicine at home**: the child leaves hospital with a normal pressure, as the Kimberley asks.
- **The review is the GP's**, with the bloods; a visiting paediatrician's letter is not drawn.
- **Recovered** means a normal C3, blood pressure and protein. Blood under the microscope does not count against it.
- **The diagnosis code** is ICD-11's GB40 Nephritic syndrome: it has none for the disease. Not yet read from WHO's API.
- **None in the first year of life**, and none in a child with type 1 diabetes.
- **ReportTriage** reads the four new tests and lists them, but has no concept for them: a very low C3 is judged by its
  flag alone until it has one.

### As built: the household

Built on 2026-12-23: `cohort/apsgn_household.py`, `[household]` of `data/apsgn.toml`,
`children.with_households`. The session's calls, to judge:

- **Only where the illness is notifiable**: the Northern Territory, Western Australia and Queensland. The ruling of
  2026-12-19 has it: "in a state where it is not notifiable the child is sent to hospital and no contact is traced".
  So in New South Wales no household is seen. The case as first built had the clinic's note notify the Public Health
  Unit and call the household in there too: corrected, the note has neither line in New South Wales. The share sent
  to hospital there is unchanged, the Territory's 0.92: whether the ruling means every child is to judge.
- **Who.** The child's brothers and sisters who are patients: the children of the same parent in the cohort. No
  adult (they wait, as for skin sores) and nobody else of the house. Not a child born later, not one with type 1
  diabetes, and not one with the illness on record.
- **Whether they come.** For 43 cases of 68 (0.63): the Public Health Unit of the Torres Strait and Cape York traced
  the contacts of all 68 confirmed and probable cases, and household contacts were documented for 43 (Cropp 2025,
  read in the paper itself). The paper does not say how many contacts were examined, so this is a reading. A
  household comes whole or not at all.
- **When.** 1 to 5 days after the diagnosis, each child on a free working day: the Kimberley asks for "ideally" 5
  days, the Territory for 14.
- **What is found.** Skin sores in 44.5%, the median of ten surveys of children in remote communities of northern
  Australia (Bowen 2015, doi:10.1371/journal.pone.0136789): all children, not contacts. Never blood on the dipstick
  or a high pressure, as cases found only by a urine test are left out (8 of Cropp's 75 were found by tracing).
- **Penicillin** as ruled: with sores at any age; without, 1 to 14 in the Territory, 1 to 17 in Queensland, nobody
  in Western Australia. **Not given again within 28 days of another injection**, the days skin sores already keep
  between two visits: the session's call.
- **A sore throat is not drawn**, though the Territory treats a contact for one.
- **The blood pressure** is drawn as the normal readings of the case are, 6 to 20 mmHg below the 95th centile, with
  the diastolic 0.65 of the systolic: so every contact's reading is in the upper half of normal (a boy of 15 with
  123/83). No figure is new; whether a healthy child's readings should lie lower is to judge.
- **The GP writes the note** (`-GNH-n`, visit `-K001` on, reason `household contact`), as every note of the clinic.
- **How it is drawn.** Everybody is drawn as before; then each brother or sister is drawn again with the visit, so
  that the department's and the ward's draws keep clear of it. So `draw_child` alone gives no such visit, and a
  larger cohort, which can hold one more brother or sister, can add a visit to a child a smaller one has too.

### As built: the adult

Built on 2026-12-24: `cohort/apsgn_adult.py`, `cohort/kidney_albuminuria.py`, `[adult]` of `data/apsgn.toml`. Read in
full: White 2001, Hoy 2021 (doi:10.1016/j.ekir.2021.08.010) and Hoy 2012, whose PDF the maintainer supplied the same day.

**Ruled on 2026-12-24.** On what a GP writes when the ACR has been raised for years and the eGFR is normal: "Diabetes,
hypertension, heart failure and glomerular diseases are the major chronic causes. The clinical pattern guides further
testing rather than establishing the diagnosis by itself. Document CKD according to KDIGO". On White's shares, of people
with a median age of 18, for older adults: "No, needs some research".

The session's calls, to judge:

- **Who.** One in twenty of all the Aboriginal and Torres Strait Islander adults of the practice, as the record has no
  place of birth. The same share for men and women and in every community, though the children's rate differs.
- **When.** At an age drawn from the children's cases, so always before the history begins.
- **The line** reads "(1998)" and not "(since 1998)", is never coded, and is not a chronic condition: an adult with
  nothing else has a review of results, not a care plan.
- **How often albumin**: by sex and age, the counts of Hoy 2012 (the research notes, last section, have the table). At 34
  mg/mmol or more, and from 3.4: men 14% and 23% at 20 to 29, 14% and 46% at 30 to 39; women 17% and 36%, 33% and 39%.
  **From 40 on the shares of 30 to 39 are kept** (accepted 2026-12-24): no study of older people who had it was found. A
  second way to the figure agrees (69 to 74% raised at 55 and over, against 59% of men and 73% of women here). The
  spread within each range is a judgement, and the most (200 in men, 500 in women) is read off a figure.
- **Blood pressure, creatinine and eGFR do not change**: neither study found a difference in men or in women under 30.
  Of the women of 30 to 39 who had had it, 4 of 33 had an eGFR under 60, against none of 109; not drawn.
- **Red cells in the urine** ("yes", 2026-12-24): the microscopy asked for at the diagnosis finds them in 13.0% of men
  and 18.8% of women, the shares with blood on the dipstick in Hoy 2012 (Table 3; 7% and 12% without the history), as 30
  to 200 x10^6/L. The study gives no share by ACR, so it is the same at every ACR, though those found here all have a
  raised one: a judgement, and so is the range. No casts, and nothing on the shape of the cells.
- **The ACR every year** for these adults only. Kidney Health Australia (5th edition, p15) and the Kimberley (April 2025)
  ask for it in every Aboriginal and Torres Strait Islander adult; the rest wait for the part on albuminuria with a
  normal eGFR (ruled 2026-12-19).
- **A first raised one** (3.0 or more) is repeated at 90 to 100 days for 0.55 and left to the next yearly one for the
  rest: the shares ruled for a first low eGFR (`[onset.ckd]`). This said no figure for the ACR was found; there is
  one, 30.3% within 6 months (Li 2025), and the change waits for a ruling (`2026-12-24-albuminuria-design.md`, 3).
- **Kidney disease** is recorded once two raised ones are 90 days or more apart with none under 3.0 between them, at a
  visit within a week (KDIGO 2024, practice points 1.1.3.1 and 1.1.3.2; the handbook, p16). No one is passed over.
- **The note** gives the stage as KDIGO does, "CKD G2 A2 by KDIGO, cause not established", then the conditions of the
  ruling that the patient has, "to consider". Kidney ultrasound and urine microscopy for red cells and casts follow,
  with the tests not done lately. C3, C4 and the other serology do not.
- **Treatment** is that of any kidney disease found during a history (ruled 2026-12-17 and 18): an NSAID stops, and an
  ACE inhibitor or ARB starts at its lowest strength for A2 or A3 if the potassium allows and none was had. A woman
  under 50 who starts one has contraception discussed (KDIGO, practice point 4.1.4; the age is a judgement).
- **Afterwards** the problem list reads "Chronic kidney disease stage G2 A2", by the latest results, and the collections
  follow the handbook's plan: yellow, every year, for A2 and red for A3.
- **The GP refers to a nephrologist** ("yes", 2026-12-24) by KDIGO's Figure 48: where every ACR of the diagnosis is
  above 70 mg/mmol; where every one is 30 or more and the urine then shows red cells; or where the cause is uncertain.
  The note calls no cause established, so taken literally the last would refer everybody. **It is read as: no diabetes,
  high blood pressure or heart failure on the problem list**, only the illness of childhood to consider. Of 308 adults
  with a recorded status found to have kidney disease in twelve cohorts 172 are referred: 40 by the ACR, 101 by the
  cause, 23 by both and 8 by the red cells. Kidney Health Australia (5th edition, p74) would refer every ACR that stays
  at 30 or more.
- **The nephrologist's letter** comes 28 to 70 days after the urine report and the ultrasound, whichever is later, and
  says what they showed. It continues or considers an ACE inhibitor or ARB, and suggests an SGLT2 inhibitor where the
  PBS pays for one (item 13106T: here an eGFR up to 90, so not one reported as ">90", an ACR of 22.6 or more, four weeks
  on an ACE inhibitor or ARB). Tests stay with the practice, every 3 or 12 months by the handbook's plan, and KDIGO's
  figures say when to refer again. The GP acts on it as on any nephrologist's (0.4). **It says nothing of a kidney
  biopsy or of serology**, nor of something else the scan reports: to rule before either is written. Where the scan
  reports hydronephrosis the letter only leaves out its "no obstruction".

## Draft notes, judged right

Written by hand for this design, not drawn by the generator. Every person in them is invented. The results are the
medians of the table above.

### Skin sores: a child of 7

```text
Age 7 years. Seen with grandmother.
History: Sores on both legs for a week, scratching at night. No fever.
Examination: Weight 22.6 kg. Seven crusted sores on the shins and ankles, two with pus. No oedema. Webs of the
fingers clear.
Assessment: Infected skin sores.
Plan:
 - Benzathine benzylpenicillin 1.2 million units IM given.
 - Wash with soap and water, keep the sores covered.
 - Return if new sores, fever, a puffy face or dark urine.
```

### Skin sores: a boy of 15

```text
Age 15 years.
History: Sores on the left forearm and knee after football, 5 days.
Examination: Weight 58.0 kg. Four crusted sores, a little redness around the largest. Afebrile.
Assessment: Infected skin sores.
Plan:
 - Flucloxacillin 500 mg capsules, one four times a day for 7 days, on an empty stomach.
 - Return if spreading, or if fever.
```

### Skin sores that did not heal: a girl of 9

```text
Age 9 years. Review of skin sores, with mother.
History: Penicillin injection 8 days ago. Three sores have healed, two on the right calf are larger.
Examination: Weight 28.0 kg. Two crusted sores with pus. Afebrile. No oedema.
Plan:
 - Swab of both sores for culture.
```

Three days later the swab is back: *Staphylococcus aureus*, resistant to flucloxacillin and cefalexin, susceptible to
trimethoprim with sulfamethoxazole and to clindamycin.

```text
Wound swab: Staphylococcus aureus, resistant to flucloxacillin (MRSA).
Plan:
 - Trimethoprim with sulfamethoxazole liquid 40 mg-200 mg per 5 mL, 14 mL twice a day for 3 days.
 - Review in a week.
```

### The clinic's note, the day the child is brought in

```text
Age 6 years. Seen with mother.
History: Puffy face on waking for 2 days, worse this morning. Urine the colour of cola since yesterday. Passing
less than usual. Skin sores on both legs about 4 weeks ago, seen here and treated. No headache, no
breathlessness, no fits. No one else at home unwell.
Examination: Weight 21.4 kg (20.1 kg on 02/06/2026). Temperature 36.8 C. BP 128/84 right arm, repeated 126/82 after
30 minutes: above the 95th centile for age and height. Periorbital oedema. No leg swelling. Chest clear.
Healing sores on both shins, one still crusted. Throat normal.
Urine dipstick: blood 3+, protein 2+, no nitrites.
Assessment: Probable acute post-streptococcal glomerulonephritis, with hypertension.
Plan:
 - Discussed with the paediatrician on call: transfer to hospital today.
 - Bloods: UEC, FBC and film, LFT, C3, C4, ASOT, anti-DNase B. Urine MCS and ACR. Swabs of two sores.
 - Benzathine benzylpenicillin 1.2 million units IM given.
 - Public Health Unit notified by phone.
 - Household to come in for skin check, blood pressure and urine dipstick.
```

### The results

| Test | Result | |
|---|---|---|
| Creatinine | 78 umol/L | high for the age |
| C3 | 0.22 g/L | low |
| C4 | normal | its behaviour needs a source before it is drawn |
| ASOT | 635 U/mL | high |
| Anti-DNase B | 979 U/mL | high |
| Urine microscopy | erythrocytes above 500 x10^6/L, dysmorphic; no bacterial growth | |
| Skin swab | *Streptococcus pyogenes* | |

### The discharge summary, in part

```text
Principal diagnosis: Acute post-streptococcal glomerulonephritis (confirmed)
Course on the ward: Fluid and salt restriction. Frusemide for 3 days, nifedipine for 4. Creatinine rose to 92
umol/L on day 2 and was 61 on discharge. Blood pressure normal without medicine for 24 hours. Weight on
discharge 19.9 kg.
Length of stay: 6 days.

Recommendations
 - Blood pressure and urine dipstick every week until reviewed. For action by: health centre.
 - Paediatric review at 6 to 8 weeks with UEC, C3, C4 and urine ACR. For action by: health centre.
 - Blood may be seen under the microscope for up to 2 years; refer again if visible blood lasts more than a month
   or protein more than 6 months. For action by: health centre.
```

### A brother, two days later

```text
Age 9 years. Household contact of a child with post-streptococcal glomerulonephritis.
Examination: Weight 27.8 kg. BP 104/62. No oedema. Two crusted sores on the left forearm.
Urine dipstick: no blood, no protein.
Plan:
 - Benzathine benzylpenicillin 1.2 million units IM given.
 - Return if puffy face, dark urine or headache.
```

### An adult's problem list, years later

```text
 - Post-streptococcal glomerulonephritis in childhood (1998)
 - Type 2 diabetes (2019)
```

## Before it is built

- To source: how C4 behaves; Australian intervals for ASOT and anti-DNase B by age (C3 and C4 are in
  `kidney_causes_glomerular.md`); the creatinine of a child with it; the hospital doses.
- To read in full: Cropp 2025, before its figures become parameters (Hoy 2012 and White 2001 were, on 2026-12-24). The
  table's signs and results from Cropp 2025 are as the research of 2026-12-18 read them.
- Each new test needs a LOINC code and ReportTriage's check; the wound swab and its susceptibilities are one of them.
- The PBS items of benzathine benzylpenicillin, flucloxacillin and clindamycin, read on pbs.gov.au.
- The clinic's note is a GP's here. A remote clinic's note is a nurse's or a health practitioner's, which is the later
  part "the remote clinic as a whole".
