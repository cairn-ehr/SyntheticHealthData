# A remote practice: the clinic of a remote Aboriginal and Torres Strait Islander community

Status: **proposal, for the maintainer's rulings** (2026-12-19). Nothing is built. Issue 120, ruling 1.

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
- *R3, APSGN*: parts C and E of the kidney design, with skin sores at the community's rate.

**3. A remote clinic as a whole.** As 2, and the record itself changes: who writes the note, what is tested at the
bedside, who is flown out. The truest, and several times the work; most of its sources were read in a search result
only. Set aside for now: each piece is a later part (Non-goals).

## To rule

1. **How far?** Approach 1, 2 or 3. Proposed: 2, in the steps R1, R2, R3.
2. **Which communities?** The flag would be `--remote`, alone (the seed draws a community) or with a name
   (`--remote "Halls Creek"`).
   - (a) *The communities the generator already knows* with half or more Aboriginal and Torres Strait Islander
     residents: Halls Creek, Fitzroy Crossing, Wyndham, Roebourne; Doomadgee, Mornington Island, Normanton, Bamaga,
     Thursday Island, Palm Island; Tennant Creek. All have a hospital. Nothing in the Territory but Tennant Creek.
   - (b) *Those, and discrete communities with a clinic and no hospital*: for example Looma, Balgo, Kalumburu,
     Bidyadanga, Jigalong; Aurukun, Kowanyama, Pormpuraaw, Lockhart River, Hope Vale; Maningrida, Wadeye, Galiwinku,
     Yuendumu. Each with its Census count and share, and the hospital its patients are sent to (Broome, Derby,
     Port Hedland, Cairns, Darwin, Alice Springs), which the maintainer would name: no source lists them.

   Proposed: (b). The communities of (a) are towns; the ones the maintainer described are in (b).
3. **Does a remote problem list hold less asthma, arthritis, back pain, depression and anxiety?** People in remote
   areas report them a third to half as often. The survey's authors and the measured figures (kidney disease, blood
   pressure) suggest that is diagnosis, not disease. A record holds diagnoses, so either reading can be defended.
   Proposed: leave these at national rates until the maintainer rules, and say so.
4. **Whose ages?** A city practice's patients are those who came. A remote clinic is the only one, and three
   quarters of residents saw a doctor in the year. Proposed: the ages of the community's residents, children 35%.
   The share with a chronic condition (`--chronic-share`, 80% of adults by default) stays the user's knob and is not
   changed by the flag; `docs/cohort.md` would say that 80% is high for so young a community.
5. **Albuminuria with a normal eGFR.** A quarter of remote adults have it, and it is where kidney failure there
   starts. Bringing kidney disease stage 1 and 2 in for everyone is a part of its own (the cohort's kidney disease
   is an eGFR below 60 throughout). Proposed: after R3, not within it.
6. **Patients on dialysis.** Many leave a community for the town with the chairs. Proposed: no change in R2 (the
   cohort's share of those with an eGFR below 15), and the question of who stays is asked with step R2's examples.

The session's own calls, to correct if wrong:

- Only Aboriginal and Torres Strait Islander patients of a remote practice get the remote figures; the teacher and
  the nurse keep national rates.
- Where a source stops at 55 and over, its figure is used for 65 to 74 and 75 and over as well, and marked.
- A patient of a remote practice lives in the community: no nearby suburbs.
- One practice: `--practices` with `--remote` is refused.
- Status "not stated" stays the knob it is (20%), though a community clinic probably records it better.

## What a builder would need (R1, in outline)

- `data/remote.toml`: each community with its state, region, postcode, people, share and the source table; the
  origin shares by region; the ages. `localities.csv` is generated and is not edited by hand.
- `practice.draw_practice` takes the community in place of the draw; `people._status` takes a share from the
  practice where it has one. Every draw a default cohort makes stays where it is, so the pinned cohorts do not move.
- `CohortSpec` carries the option; the manifest states it; `docs/cohort.md` and the runbook describe it.
- The database's columns do not change (format 10 stays).

## Risks

- **A remote practice with a general practice's record.** Until the non-goals are built, the notes read as a city
  GP's. The documentation must say so, plainly.
- **Thin figures by age.** The measured diabetes of people 55 and over in Very Remote areas is 45.8% with an
  interval of 27.6% to 64.0%. Parameters taken from such figures are sourced, and soft.
- **The research was transcribed after the agent's context was reset**, by its own account. Every figure is checked
  against its table before it becomes a parameter.
- **A cohort of a few thousand patients is the whole of a community.** That is how it is there; the flag does not
  stop a larger `--patients`.
