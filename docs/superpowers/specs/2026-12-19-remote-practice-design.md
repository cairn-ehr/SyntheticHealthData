# A remote practice: the clinic of a remote Aboriginal and Torres Strait Islander community

Status: **ruled on 2026-12-19** (see Rulings): approach 2, in three steps. **Step R1 is built** (2026-12-20: "As built:
R1"), and **so is R2** (2026-12-22: "As built: R2"); R3 is not. Issue 120, ruling 1.

## Intent

The maintainer, 2026-12-19, ruling on where the cases of acute post-streptococcal glomerulonephritis come from:

> Having the option (as CLI flag for example) to choose a remote area / predominant aboriginal population would be
> most helpful. It will require research regarding frequency.

A cohort today is one practice at national rates, wherever it is. The diseases the maintainer asked for (#120) belong
to a kind of practice the generator cannot make. This part adds that practice as an option, never the default, and
says how often each thing occurs there, from sources: the maintainer's own decade in Cape York, the Kimberley and the
Pilbara is the check on the figures, not their origin.

The research is `research_notes/Open issues, November 2026/remote_practice.md` ("remote", with its section). Each
figure there says how it was read.

## What the cohort holds today

- **The place** is a state drawn by population, then one of 917 suburbs drawn by its Census count
  (`practice.draw_practice`, `data/localities.csv`). The suburbs are those of the declared hospitals, so the list
  already holds Halls Creek, Fitzroy Crossing, Wyndham, Derby, Kununurra, Roebourne, Doomadgee, Mornington Island,
  Normanton, Bamaga, Thursday Island, Palm Island and Tennant Creek. It holds no community without a hospital:
  no Aurukun, Kowanyama, Looma, Balgo, Jigalong, Maningrida or Wadeye.
- **Status** is drawn by the state's share at the patient's age (`people._status`): 1% to 7% of adults outside the
  Northern Territory. A child takes the status of the parent on the books.
- **Ages** are those of people who saw a GP in 2025, nationally: 20% children, and of adults 42% aged 18 to 44.
- **Disease** depends on age and sex only. Status changes two things: which PBS listing a medicine is written under
  and which vaccines are due.
- **Patients live** in the practice's suburb or the nearest few by postcode, which for Halls Creek are hundreds of
  kilometres away.

## What the research found

| What | The cohort today | A remote community | Source ("remote") |
|---|---|---|---|
| Aboriginal and Torres Strait Islander share | 1% to 7% of adults by state; Northern Territory 13% to 32% | Discrete communities 80% to 97%; service towns 55% to 71% (Halls Creek 70.6, Fitzroy Crossing 59.7, Thursday Island 69.1); mining and regional towns 9% to 23% | 1a |
| Origin | 91% Aboriginal, 4% Torres Strait Islander, 5% both | Torres Strait 75% Torres Strait Islander, 22% both; Northern Peninsula Area 62% both; Cape York 60% Aboriginal, 28% both | 1c |
| Ages | Children 20%; adults 42%, 32%, 14%, 12% (18-44, 45-64, 65-74, 75 and over) | Children 34.8%; adults 62%, 30%, 6%, 2%. Life expectancy 67.3 (men), 71.3 (women) | 1b |
| Type 2 diabetes | 1%, 7%, 10% to 16%, 15% to 19% by band | Measured, Very Remote: 8.7% (18-34), 26.4% (35-54), 45.8% (55 and over), four fifths of it known. Clinic records: 28.6% of adults (Northern Territory), 43% at 55 and over (Fitzroy Valley). Median age at diagnosis 38 | 2a, 2b, 2e |
| eGFR below 60 | The cohort's kidney disease | 7.0% of adults, against 3.3% of other Aboriginal and Torres Strait Islander adults | 2a |
| Albuminuria | Only with an eGFR below 60 | 30.5% of adults; any marker of kidney disease 32.4% (stage 1 17.2%, stage 2 9.5%). 13% of those with a marker say they have kidney disease | 2a |
| New kidney failure | Nobody starts dialysis in the history | 117.7 per 100,000 a year, against 15.5 in cities; 73% diabetic; 84% on dialysis, 16% transplanted | 2f |
| High blood pressure, told or measured | 2%, 16% to 19%, 34% to 35%, 44% to 47% by band (told only) | 37% at 35-44, 52% at 45-54, 56% at 55 and over; 70% of those measured high had not been told | 2b |
| Rheumatic heart disease | Not in the cohort | On the register: Northern Territory 3.4%, Western Australia 0.7%, Queensland 0.7%. Rheumatic fever at 5-14: 811, 154 and 90 per 100,000 a year | 2g |
| APSGN | Not in the cohort | Aboriginal children under 15, Northern Territory 124 per 100,000 a year; Torres Strait and Cape York 390 | "APSGN" note |
| Skin sores in children | Impetigo at national rates | Median 44.5% of children at any time; scabies or sores in 84% of infants by their first birthday | 3a, 3b |
| An infant's visits | By the national pattern | Median 21 presentations in the first year, 14 for infection | 3b |
| Asthma, arthritis, back pain, depression, anxiety, COPD (said in a survey) | National rates | 0.3 to 0.6 of the rate outside remote areas | 2c |
| Smoking daily, 15 and over | | 46.3%, against 25.5% | 2d |
| Medicines | PBS prescriptions | Half of the medicine spending is supply by the clinic with no prescription (section 100) | 4 |

Not found: any figure split at 65-74 and 75 and over (surveys stop at 55 and over); heart failure, atrial
fibrillation, ischaemic heart disease, hypothyroidism, reflux or osteoarthritis in remote areas; anything for adults
of the Pilbara; current dialysis prevalence for the Kimberley, the Pilbara or Far North Queensland.

## Goals

- **One flag makes the cohort a remote practice**, in a named community or one drawn by the seed. Without it every
  cohort is what it was.
- **Its people are that community's**: the share of Aboriginal and Torres Strait Islander patients, their origin,
  their ages.
- **Disease occurs as often as a source says it does there**, for the patients it describes, and at the national
  rate where no source speaks. `docs/cohort.md` lists which is which.
- **The diseases of #120 have their patients**: APSGN in a child and years ago in an adult (parts C and E of the
  kidney design) are built on this.

## Non-goals

Each is real, and each is a later part with a design of its own.

- **How a remote clinic works**: notes by remote area nurses and Aboriginal health practitioners, point-of-care
  tests, retrievals by air, supply without a prescription, the wording of the CARPA manual, the Primary Clinical
  Care Manual or the Kimberley protocols, visiting specialists. The record stays a general practice's.
- **Rheumatic fever and rheumatic heart disease.** The same streptococcus; a condition, a register and four-weekly
  penicillin of its own.
- **Ears, anaemia, growth, trachoma, scabies** in children. Skin sores come with APSGN (part C), which needs them.
- **Albuminuria with a normal eGFR for everyone.** A quarter of remote adults; the kidney design brings stage 1 and
  2 in for glomerular patients only (its ruling 4). Listed under To rule, question 5.
- **Names.** Family and given names stay the national lists.

## Anti-goals

- A remote practice that a reader could get without asking for it.
- A figure of one region passed off as another's. The Pilbara has none of its own for adults; where the Kimberley's
  or the Territory's is used, the parameter says so.
- A remote rate applied to a patient the source does not describe.
- A condition quietly left at the national rate. What is not changed is listed.

## Approaches

**1. The place only.** The flag puts the practice in a remote community with its share of Aboriginal and Torres
Strait Islander patients, and APSGN occurs at its published rate. Everything else stays national. Smallest; but a
practice with 8% diabetes at 45 to 64 where a third have it is not that community, and kidney disease is what this
work is about.

**2. The place, its people, and what a source gives** (proposed). As 1, and with the community's ages and, for its
Aboriginal and Torres Strait Islander patients, the frequency of each condition a source measures there. In three
steps, each small enough to judge:

- *R1, the place and its people*: the flag, the list of communities, the share and origin, the ages, patients who
  live in the community and nowhere else.
- *R2, diabetes, kidney disease and blood pressure*: prevalence by age; type 2 diabetes found during the history at
  the Territory's incidence (12.6 per 1,000 adults a year), with the machinery of issue 20.
- *R3, APSGN*: parts C and E of the kidney design, with skin sores at the community's rate. Its design is
  `2026-12-23-apsgn-design.md`.

**3. A remote clinic as a whole.** As 2, and the record itself changes: who writes the note, what is tested at the
bedside, who is flown out. The truest, and several times the work; most of its sources were read in a search result
only. Not now: each piece is a later part (Non-goals), and the maintainer wants them in time (ruling 1).

## Rulings

The maintainer ruled on 2026-12-19. Each question is kept as asked, in short, with its ruling.

1. **How far?** *Ruled:* approach 2, in the steps R1, R2, R3. "Eventually we'll need (3) too for modelling
   scenarios": the remote clinic as a whole is a later part, not set aside for good.
2. **Which communities?** The flag is `--remote`, alone (the seed draws a community) or with a name
   (`--remote "Halls Creek"`). *Ruled:* (b), the towns the generator knows with half or more Aboriginal and Torres
   Strait Islander residents (Halls Creek, Fitzroy Crossing, Wyndham, Roebourne; Doomadgee, Mornington Island,
   Normanton, Bamaga, Thursday Island, Palm Island; Tennant Creek) and discrete communities with a clinic and no
   hospital (for example Looma, Balgo, Kalumburu, Bidyadanga, Jigalong; Aurukun, Kowanyama, Pormpuraaw, Lockhart
   River, Hope Vale; Maningrida, Wadeye, Galiwinku, Yuendumu). The hospital each sends its patients to was put to
   the maintainer as a list and confirmed on 2026-12-20 (below).
3. **Does a remote problem list hold less asthma, arthritis, back pain, depression and anxiety?** *Ruled:* "rates
   except for backpain are about the same as per national figures in my experience", the survey's lower figures being
   "likely due to underdiagnosis". So these stay at national rates, but for back pain. Asked which way it differs,
   the maintainer on 2026-12-20: in a suburban or urban practice back pain "is often the main reason for
   presentation and seemingly a very common cause for opiate dependence", while in remote communities "people seem
   to accept backpain as a consequence of heavy physical work and age - they mention it, but rarely present for it,
   at least not as the main reason for presentation unless it is severe sciatica, related to trauma, or similar",
   with the caution "personal impression from working in those areas, I do not know whether it is representative".
   Read for step R2 as: fewer patients with back pain on the problem list (the survey's 0.55 of the rate outside
   remote areas is the only figure, and agrees in direction) and fewer of them on an opioid for it; the shares are
   proposed with R2, from a source where one exists.
4. **Whose ages?** *Ruled as proposed:* the community's residents, children 35%. `--chronic-share` stays the user's.
5. **Albuminuria with a normal eGFR.** *Ruled as proposed:* a part of its own after R3.
6. **Patients on dialysis.** *Ruled as proposed:* no change in R2, and: "some (eg on Mornington Island) opt for
   peritoneal dialysis with all associated complications". Peritoneal dialysis in the community, with its
   peritonitis, belongs to the part that models dialysis there.

The session's own calls, to correct if wrong:

- Only Aboriginal and Torres Strait Islander patients of a remote practice get the remote figures; the teacher and
  the nurse keep national rates.
- Where a source stops at 55 and over, its figure is used for 65 to 74 and 75 and over as well, and marked.
- A patient of a remote practice lives in the community: no nearby suburbs.
- One practice: `--practices` with `--remote` is refused.
- Status "not stated" stays the knob it is (20%), though a community clinic probably records it better.

## R1: the hospital of each discrete community (confirmed 2026-12-20)

Ruling 2 left the hospital each discrete community sends its patients to for the maintainer to name. This list was
the session's own recall, checked against no source; the maintainer confirmed it on 2026-12-20: "Balgo to Halls
Creek is correct, so are the others (from personal experience, I have worked in most of these locations)". Each
hospital's town is already in `data/localities.csv`. A patient needing a city hospital goes on from there as the
cohort's others do.

| Community | Hospital (first) | Then |
|---|---|---|
| Looma (WA) | Derby | Broome, Perth |
| Bidyadanga (WA) | Broome | Perth |
| Kalumburu (WA) | Kununurra | Darwin or Perth |
| Balgo (WA) | Halls Creek | Perth |
| Jigalong (WA) | Newman | Hedland (South Hedland), Perth |
| Aurukun (QLD) | Weipa | Cairns |
| Kowanyama, Pormpuraaw, Lockhart River (QLD) | Cairns (by air) | |
| Hope Vale (QLD) | Cooktown | Cairns |
| Maningrida, Wadeye (NT) | Royal Darwin (Tiwi) | |
| Galiwinku (NT) | Gove (Nhulunbuy) | Royal Darwin |
| Yuendumu (NT) | Alice Springs | |

For the towns the generator knows, the first hospital is the town's own; the session takes the next to be Broome
for Halls Creek, Fitzroy Crossing and Derby; Kununurra for Wyndham; Karratha for Roebourne; Mount Isa for Doomadgee,
Mornington Island and Normanton; Thursday Island then Cairns for Bamaga; Townsville for Palm Island; Alice Springs
for Tennant Creek.

## What a builder would need (R1, in outline)

- `data/remote.toml`: each community with its state, region, postcode, people, share and the source table; the
  origin shares by region; the ages. `localities.csv` is generated and is not edited by hand.
- `practice.draw_practice` takes the community in place of the draw; `people._status` takes a share from the
  practice where it has one. Every draw a default cohort makes stays where it is, so the pinned cohorts do not move.
- `CohortSpec` carries the option; the manifest states it; `docs/cohort.md` and the runbook describe it.
- The database's columns do not change (format 10 stays).

## As built: R1, the place and its people (2026-12-20)

`--remote [COMMUNITY]` (`CohortSpec.remote`) makes the cohort the one clinic of a community of `data/remote.toml`;
`cohort/remote.py` reads it. `practice.draw_practice` takes the community in place of its draw and gives the
practice no nearby suburbs; `people._status` takes the community's share and origin; `people._draw_self` and
`spec.child_share` take the ages. The option alone lets the seed draw a community, and the command line puts its
name in the specification, so `manifest.json` always names it. No draw of an ordinary cohort moved (the pinned
digests of `tests/test_children.py` stand), and the database's columns did not change (format 10).

**Every figure was read at its source by the session** before it became a parameter (the Risks' last but one):
the 25 communities' Census pages (people, status; all agree with section 1a of the research note), the
population estimates' Tables 6.1 and 3.1 (ages; they agree with section 1b), each community's page of the
Census's Aboriginal and Torres Strait Islander people QuickStats (origin), and the ABS's geography files (the
postcode of a discrete community).

**Where it departs from the outline above**, each a call of the session for the maintainer to correct:

- **Origin is each community's own**, not a region's: the Census counts Aboriginal, Torres Strait Islander and both
  for each community's Indigenous Location or Area (Bamaga 13, 506 and 410; Aurukun 904, 10 and 66; Balgo 430, 0 and
  0). Section 1c's region for Aurukun, Cape York, is a quarter people of the Northern Peninsula Area.
- **The share is of residents who stated a status** (Halls Creek 80%, where 70.6% of all residents), because
  the cohort draws "not stated" apart, at its own 20%.
- **The hospitals are not in the data.** A discharge summary names the state's one synthetic hospital
  ("Synthetic General Hospital QLD"), as in every cohort, so nothing would read them. The confirmed list above
  waits for the part that models retrievals.
- **Ages**: one set for every community and every patient, non-Indigenous patients too; 75 and over split by the
  communities' own Census counts; a child's age within childhood as in an ordinary cohort.
- **Sex**: the residents' shares, where an ordinary cohort has those of people who saw a GP.
- **The clinic's name**: the community's name with "Health Centre" or "Community Clinic".
- **A twin and a same-name relative** have the status of the patient they are drawn with, as a child has (added in
  the review of pull request 130), in an ordinary cohort too (issue 131, ruled 2026-12-22).
- **Six towns were added on 2026-12-22**, making 31 communities. The review found that ruling 2 named eleven of the
  towns the generator knows with half or more Aboriginal and Torres Strait Islander residents, and the maintainer
  ruled: "Add the four towns, they qualify", and the same day the last two. They are Cherbourg (96.4%) and Woorabinda
  (91.6%) in Queensland, Wilcannia (61.8%), Brewarrina (54.2%) and Goodooga (72.1% of 179 people) in New South Wales,
  and Meekatharra (55.1%) in Western Australia (2021 Census). Every town of `data/localities.csv` was compared, by
  name, with the Census DataPack for Urban Centres and Localities, and no other has half or more. The ABS counts
  Cherbourg as Inner Regional Australia, Woorabinda as Remote, and the other four as Very Remote, so the ages of
  remote residents, and the remote rates of R2, are a nearer fit for the other five than for Cherbourg.
- **The postcode of Mornington Island** stays the 4871 the generator had; the ABS's postal area is 4892. So do
  Woorabinda's 4702 (the ABS's is 4713) and Goodooga's 2831 (2838).

**Drawn** (600 patients, Aurukun, seed 1): all live in Aurukun QLD 4892; 222 are children; of those with a stated
status 94% are Aboriginal or Torres Strait Islander (the Census: 94%), 382 Aboriginal, 3 Torres Strait Islander
and 36 both; one GP. Type 2 diabetes is on the problem list of 24 of the 378 adults: the national rate, which
step R2 replaces.

## R2: what the sources give, and the rulings (proposed 2026-12-20, ruled 2026-12-22)

Step R2 is ruled in outline: diabetes, kidney disease and blood pressure occur as often as a source says, for the
Aboriginal and Torres Strait Islander patients of a remote practice; type 2 diabetes is found during the history at
the Territory's incidence; back pain is rarer on the problem list and less often treated with an opioid. The sources
do not agree with one another, because they count different things: what people say they have, what a survey
measures, and what a clinic's records hold. **Which of them a problem list follows is the maintainer's judgement**,
so each was put to the maintainer with a proposal, researched where it was open (the evidence is in
`remote_practice.md`, "Step R2: the open questions, researched"). **All five were ruled on 2026-12-22**, and R2 is
built ("As built: R2" below).

Read at the source by the session (2026-12-20): the three tables by age and remoteness (AIHW, Health Performance
Framework, Tables D1.09.14, D1.07.4 and D1.10.23, from the 2022-23 health survey) and the abstract of Hare 2022.
Still as the research agent read them, to be checked before any becomes a parameter: the measured figures
(NATSIHMS 2022-24), the survey's all-ages table and the Fitzroy Valley study. The tables' age groups are put into
the cohort's bands by the remote population at each age (the estimates of 30 June 2021).

| Aboriginal and Torres Strait Islander adults, remote | 18 to 44 | 45 to 64 | 65 and over | All adults |
|---|---:|---:|---:|---:|
| **Diabetes**, the cohort today (type 2; all Australians, men and women) | 1% | 7% to 8% | 10% to 19% | |
| diabetes or high sugar levels, said in the survey (D1.09.14: 2.8, 5.1, 17.5, 34.9 and 41.9 by its age groups) | 8% | 38% | 42% | 20.5% |
| clinic records, Northern Territory, from the age of 20 (Hare 2022: Central Australia 39.5%, Top End 24.2%) | | | | 28.6% |
| the same clinic records by age (Hare 2022, Figure 3; put into bands by the session) | 15% | 53% | 55% | 30% |
| clinic records, five Kimberley communities, regular attenders (White 2024) | 19% | 56% | 67% | 34% |
| clinic record, Fitzroy Valley (Davis 2015) | | | 43% at 55 and over | 17% at 15 and over |
| **High blood pressure**, the cohort today (all Australians, told) | 2% | 16% to 19% | 34% to 47% | |
| told or measured high in the survey (D1.07.4: 7.9, 22.5, 37.0, 51.8, 56.3) | 23% | 54% | 56% | 35.2% |
| told only: the figure by age for Aboriginal and Torres Strait Islander people everywhere, times 1.31 (10.6 remote over 8.1 everywhere; the session's arithmetic) | about 5% | about 36% | about 45% | |
| clinic record, Fitzroy Valley | | | 39% at 55 and over | |
| **Kidney disease**, the cohort today (all Australians: an eGFR below 60) | 0% to 1% | 2% to 3% | 12% to 32% | |
| an eGFR below 60, measured (no ages for remote areas; the same arithmetic, times 1.84: 7.0 over 3.8) | about 2% | about 13% | about 24% | 7.0% |
| said in the survey (D1.10.23: 1.7, 1.7, 3.7, 4.8, 8.4) | 2% | 6% | 8% | 3.7% |
| clinic record, Fitzroy Valley (the stages counted are not in the research note) | | | 42% at 55 and over | 14% at 15 and over |

1. **Diabetes on the problem list.** Proposed (2026-12-22): the Northern Territory's clinic records by age, for every
   community: **15%, 53% and 55%** (three adults in ten). They are records, as a problem list is; they count everyone
   who lives there; and the Kimberley's clinics hold as many (19%, 56%, 67% of regular attenders). The first proposal,
   what people said in the survey (8%, 38%, 42%), matches a problem list of 2011. A list may hold somewhat fewer than
   15%, 53% and 55%, since some of those counted had the results and no code. *Ruled on 2026-12-22:* "yes, about
   matches (indigenous communities with very high morbid obesity rates)".
2. **High blood pressure.** The table by age counts everyone told or measured high, and seven in ten of those
   measured high had never been told. Proposed: the told figure (about 5%, 36% and 45%), since a problem list holds a
   diagnosis; it doubles the rate at 45 to 64, raises it by a third at 65 to 74 (34% to 35% today) and leaves those
   of 75 and over as they are (44% to 47%). It is the session's arithmetic on two tables, not a published figure. The
   other choices were the survey's told-or-measured figures (a clinic that measures everyone's blood pressure may
   well have found them), or no change. *Ruled on 2026-12-22:* the told figures, as corrected ("apply the new (and
   seemingly more correct) figures").
3. **Kidney disease.** The cohort's kidney disease is an eGFR below 60, with its results on the record. Proposed: the
   measured figure, which makes it about five times as common at 45 to 64 (about 13%) and twice as common at 65 to 74
   (about 24%, 12% today), and less common than now from 75 (29% to 32% today), as one figure serves 65 and over.
   Only 13% of adults with a marker of kidney disease said they had it, so the survey's answer is too low for a
   record that holds the results. Stages 1 and 2 (albuminuria with a normal eGFR, a quarter of adults) stay out until
   their own part (ruling 5). *Ruled on 2026-12-22:* the measured figures, as corrected (the same words). *The
   stages:* "the kidney disease stages tend to be more severe in all remote communities I have worked in, compared to
   non-remote ones" (the maintainer, 2026-12-22). The sources agree: 22% of those with an eGFR below 60 are at stage
   4 or 5 in the Territory's remote clinics, before anyone on dialysis is counted, and 13% in general practice.
   Proposed: **49% at 3a, 23% at 3b, 14% at 4 and 14% at 5, half of stage 5 on dialysis** (the cohort: 55%, 30%, 12%,
   3%, and from 93% of stage 5 on dialysis under 55 to 18% from 75). It is Chen 2025's split with the people on
   dialysis in very remote areas added, the session's arithmetic. A new diagnosis still starts at 3a: remote people
   do not start later, they get worse faster. Of 1,000 adults in a community, 71 would have an eGFR below 60: 35 at
   3a, 16 at 3b, 10 at 4, 5 at stage 5 without dialysis and 5 on dialysis. *Ruled on 2026-12-22:* "I see possibly a
   bit more, but biased view (I see only patients presenting to the clinics, not the whole population)"; built as
   proposed, since the figures are of a whole population.
4. **Diabetes found during the history.** Proposed (2026-12-22): the Territory's new cases by age, per 1,000 people
   *without* diabetes a year: **3 at 18 and 19, 8 at 20 to 29, 19 at 30 to 39, 26 at 40 to 49, 37 at 50 to 69 and 12
   from 70** (Hare 2022, Figure 4: 3.0, 7.5, 15.1, 15.6, 16.4, 13.0 and 6.7 of everyone, divided by the share without
   diabetes; the paper does not state its denominator, its counts do). The cohort's national rate is at most 6. With
   everything a new diagnosis brings since issue 20. *Ruled on 2026-12-22:* "yes".
5. **Back pain** (the maintainer's account of 2026-12-20: mentioned, but rarely presented for unless severe).
   Proposed: on the problem list of **0.55** as many as nationally in a community the ABS counts as Very Remote (25
   of the 31) and **0.9** in Roebourne, Hope Vale, Palm Island, Wadeye and Woorabinda (Remote) and Cherbourg (Inner
   Regional; no figure of its own). And of those, **8%** on an opioid where the cohort has 12%: two thirds, as people
   in very remote areas are dispensed opioids two thirds as often, for any reason. No source gives that figure for
   back pain in a remote community, and 6% (the first proposal) to 12% all fit. *Ruled on 2026-12-22:* "we can use
   those figures for starters until we have more solid evidence based figures".

The arithmetic of questions 2 and 3 was corrected in the review of pull request 130. It had multiplied the figures
for Aboriginal and Torres Strait Islander people everywhere by the ratio of remote to non-remote areas (1.4 and 2.1),
which gave 5%, 38% and 49%, and 2%, 14% and 28%. The ratio to the figure everywhere is the one that fits: with it the
bands of kidney disease add up to 6.6% of adults, where 7.0% were measured.

As ruled before: only the Aboriginal and Torres Strait Islander patients of a remote practice take these rates,
and where a source stops at 55 and over its figure serves the older bands.

## As built: R2, the diseases (2026-12-22)

`[rates]` of `data/remote.toml` holds the figures, each table with its source. `remote.rates` gives them to an adult who
is Aboriginal or Torres Strait Islander, and None to everyone else, whose rates stay national.
`prevalence.prevalence` reads a patient's own rate where there is one; `draw_conditions` keeps each condition's overall
share as before, so kidney disease is still likelier with diabetes. The stages, the share on dialysis, the new diabetes
of the history and the share on an opioid come from the same table. No draw of an ordinary cohort moved (500 patients of
seed 1 are identical, and the pinned digests stand).

The session's calls, to correct if wrong:

- **Diabetes is by decade of age and by sex, as Hare prints it**, not one share for 18 to 44: 3% of men and 7% of women
  in their twenties, 33% and 45% in their forties. Over the remote ages that is the ruled 15%, 53% and 55%.
- **A patient whose status is not stated has the rates of the status they would have stated.** For this the status of a
  remote adult is drawn before the conditions, from a stream of its own, so a remote cohort of the same seed differs
  from one of step R1.
- **Dialysis still falls with age** (the ruling of 2026-12-20): the national shares times 0.61, which makes a half of
  stage 5 over all remote adults: 57% under 55, 52% at 55 to 64, 45% at 65 to 74 and 11% from 75.
- **Cherbourg**, Inner Regional, takes the back pain factor of Remote areas (0.9): it has no figure of its own.
- **Kidney disease found during the history** keeps the national rate of new cases among those at risk: no question
  was asked and no source read for a remote rate. It is probably too low.

**Drawn** (1,600 adults in Aurukun, seed 1, every resident counted; 1,167 Aboriginal and Torres Strait Islander):

| | 18 to 44 | 45 to 64 | 65 and over | Before (R1) |
|---|---:|---:|---:|---|
| Type 2 diabetes | 16% | 56% | 54% | 1%, 7%, 12% |
| High blood pressure | 6% | 35% | 43% | 2%, 19%, 33% |
| Kidney disease | 2% | 15% | 21% | 0%, 1%, 11% |

Not in R2, and seen on the way: the albumin in the urine of remote patients is the cohort's, and too low: 22% of
those with kidney disease are at 30 mg/mmol or more, where 51% of the clients of Cape York's kidney outreach are
(Miller 2023; referred, and most of them at stages 1 and 2). Chen's medians at stages 3a, 3b, 4 and 5 are 24, 86, 218
and 270 against the cohort's 5, 9, 31 and 99 mg/mmol, but that paper does not state its unit. And their kidneys fail
no faster than anyone's, where the Western Australian linkage has them fail nearly twice as fast.

## Risks

- **A remote practice with a general practice's record.** Until the non-goals are built, the notes read as a city
  GP's. The documentation must say so, plainly.
- **Thin figures by age.** The measured diabetes of people 55 and over in Very Remote areas is 45.8% with an
  interval of 27.6% to 64.0%. Parameters taken from such figures are sourced, and soft.
- **The research was transcribed after the agent's context was reset**, by its own account. Every figure is checked
  against its table before it becomes a parameter.
- **A cohort of a few thousand patients is the whole of a community.** That is how it is there; the flag does not
  stop a larger `--patients`.
