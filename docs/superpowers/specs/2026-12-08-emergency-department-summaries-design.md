# Children, pull request 4c: the emergency department's discharge summaries

Status: approved by the maintainer 2026-12-08, with the answers under "Decided".

## Intent

Delivery step 4 of `2026-11-30-paediatric-records-design.md` is a child's letters. The fracture
clinic's (4a) and the paediatrician's for ADHD (4b) are done. This is the emergency department's: a
summary to the GP for every child the department sends home, whether or not the GP sent the child
(the maintainer, 2026-12-08: the GP receives the summaries of all a child's visits; the referrals are
the subset the GP made). Children admitted from the department are the next pull request (the
maintainer, 2026-12-08), and their letter is the ward's discharge summary.

It matters because an emergency department summary is the commonest hospital letter about a child
in a GP's inbox, and the hardest to triage: most are about illnesses and injuries the GP never saw,
some answer the GP's own referral, and some arrive part-way through an illness the GP is managing.
Today a child's record has none, though four of the GP's safety nets already say "go to the
emergency department if ...".

The research is `research_notes/Children, November 2026/emergency_department.md` (2026-12-08),
cited below as "ED notes, section n".

## Goals

- A child goes to the emergency department at the rate of their age and sex, and for each visit
  that ends in going home the GP receives a summary, unless it is written on or after the as-of
  date.
- Three routes, each visible in the record:
  1. **Straight there.** No GP visit; the summary is about something the GP has not seen.
  2. **Sent by the GP.** A GP visit and note on the day, whose plan refers the child; the summary
     replies to it and names the referring GP.
  3. **On the GP's advice.** A child the GP saw for an illness whose safety net names the
     emergency department goes there a few days later; the summary says the GP saw the child.
- Each summary states, from the record: arrival and departure times, triage category, presenting
  problem (the carer's account), the department's findings and observations, what was done
  (tests in the department, treatment with doses by weight), the diagnosis, medicines started or
  to continue, the advice given, and the follow-up asked of the GP (NSW PD2014_025's content, ED
  notes, section 7).
- The summaries are in `cohort.sqlite` and `letters.hl7` as an adult's discharge summary is, and in a
  cohort's `documents/`.
- Examples for the maintainer in `out/review/`, drawn again by a script there, before the values
  are confirmed.

## Non-goals

- Admission from the department, and the ward's discharge summary (pull request 4d). The existing
  "Not settling on {care}: referred to the emergency department" of an infant's pneumonia is a
  referral the department is expected to admit, so its reply comes with 4d (decided below).
- An infant of 28 days or under with fever: always admitted (RCH "Febrile child"), so 4d.
- A GP visit the summary asks for (a wound check, a review in 24 hours): the summary asks, and no
  GP visit is drawn yet. The GP's later notes do not read the summary, as with 4a.
- The department's tests in the feed: a hospital laboratory reports to the department, not the GP.
  The summary states them in its text.
- A fracture seen in the department going on to the fracture clinic's letters of 4a: the summary
  says the fracture clinic will see the child; the clinic's letters are a later step.
- Poisoning, foreign bodies, burns, dislocations, mental health and the other presentations below
  the list in "Presentations": not drawn (their share is left out of the rate, see "The rate").
- Identity noise for a child (no registration of a hospital's own, as 4a).

## Anti-goals

- A summary whose facts are not in the record: the child's name, age, weight, conditions, allergies
  and medicines come from the record; a summary that answers a GP's note or follows a GP's illness
  takes the day, the referring GP and the illness from that note.
- A summary at odds with the record: no asthma presentation for a child without asthma current on
  the day; no route 3 visit for an illness whose GP review was attended (the review note would not
  know of it); no visit on a day the child is in a GP visit unless the GP sent them.
- Any change to an adult's cohort, or to a child's other draws: the department has a stream of its
  own, so the same seed gives the same files but for the new documents and GP referral visits (and,
  in `cohort.sqlite`, the numbering of clinicians written after the new ones, as with 4a). The
  adults of a cohort with children are unchanged record for record, and a test holds that.
- A database format change.

## Constraints

- Clinical parameters cite a source or are marked a judgement or knob (cohort.md). The maintainer
  confirms judgements after seeing examples, not parameter lists.
- `acute_visits.py` (455 lines) and `condition_visits.py` (401) do not grow: new code in new modules.
- Tests first; the gates of HANDOVER.

## Approaches

The maintainer chose A on 2026-12-08.

- **A. A step after the record is drawn (chosen).** New modules with a stream of their own, run
  after the GP's acute visits as 4a's letters are. They draw the visits straight to the department
  and the GP's referral visits themselves, and read the GP's notes for the illnesses whose safety net
  sends the child there. Nothing the GP's notes already say changes.
- **B. Department visits as part of the illness (acute.py).** The GP's review could then say "seen
  in the emergency department on ...". Most connected, but it grows `acute_visits.py` and moves
  every child's draws for the same seed.
- **C. Only visits straight there.** Smallest, but no referrals, which the maintainer asked for.

## Design

### Modules

- `cohort/ed_visits.py`: pure functions that draw a child's department visits (`EdVisit`: arrival,
  departure, route, presentation, triage, hospital, the GP and GP visit it follows) from the child's
  record and `data/ed.toml`.
- `cohort/ed_summaries.py`: draws each visit's measured values and treatment, and renders the
  summary `Document` of a visit and the GP's referral note of route 2 (as built).
- `data/ed.toml`: the parameters and the wording, each value cited or marked, as acute.toml.
- `children.py` calls both after `fracture_letters`, with `stream(spec.seed, "child", index, "ed")`.

Both modules stay under 500 lines; if the wording of 17 presentations makes the renderer long,
the presentation-specific lines live in the toml, not the code.

### The rate

Visits are a Poisson count over each year of the history at the rate of the child's age and sex
(AIHW 2024-25, ED notes, section 1; per child per year):

| Age | Boys | Girls | Basis |
|---|---|---|---|
| under 1 | 0.92 x 1.09 | 0.92 x 0.91 | AIHW 0-4 by sex, split by PREDICT's age shares (derived) |
| 1-4 | 0.51 x 1.09 | 0.51 x 0.91 | as above |
| 5-9 | 0.30 | 0.25 | judgement between AIHW 5-14 by sex and PREDICT's tilt |
| 10-14 | 0.26 | 0.22 | as above |
| 15-17 | 0.27 | 0.36 | AIHW 15-24; judgement that it applies at 15-17 |

That rate is every presentation, whatever its end. Each presentation below is its own Poisson
process (the builder's call, settled after the builder check): its rate for a child is the band's
rate x the presentation's weight / 100 x its `home` share / the share of the band's children it is
open to. The weights are per 100 of **all** presentations in the band (the AIHW chapter shares they
rest on are of all presentations), so the share sent home is applied once, per presentation: `home`
by kind, from Crilly 2024's admission by category (respiratory 0.47 admitted, gastrointestinal 0.27,
infectious 0.16, trauma 0.12; ED notes, section 3.2); as built, no further cut is made for the mixed
departments where most children are seen (ed.toml). The divisor keeps the table's mix in the cohort:
a presentation open to some of the band only (bronchiolitis under 2, croup from 6 months, asthma for
a child with asthma) is drawn more often for those it is open to, not diluted over the band. The
share open to is the age span's share of the band, and for asthma the band's asthma prevalence in
`child_conditions.toml`. Kinds not in the list (poisoning, foreign bodies, burns, mental health) are
not drawn. A department that sends the child home writes to the GP every time (judgement: the
research found no share; the electronic summary is routine in public departments).

### Presentations

The mix, per 100 presentations in each band (a judgement on AIHW's chapters and injury
tables and PREDICT's ranks, ED notes, section 3.3), with what the department does (RCH guidelines,
ED notes, section 6):

| Presentation | 0-4 | 5-9 | 10-14 | 15-17 | Department | Follow-up asked |
|---|---|---|---|---|---|---|
| Minor head injury | 7 | 5 | 4 | 4 | observed up to 4 hours, no CT | GP in 1-2 weeks |
| Laceration (face, scalp, hand, limb) | 5 | 5 | 4 | 4 | glue, strips or sutures by site | wound check; sutures out on the site's day |
| Fracture (forearm, wrist, clavicle) | 2 | 9 | 10 | 8 | X-ray, backslab or sling | fracture clinic |
| Sprain | 0.5 | 4 | 7 | 7 | X-ray in some, no fracture | none unless not better |
| Gastroenteritis | 8 | 5 | 3 | 2 | oral fluid trial; ondansetron by weight band | none unless not better |
| Viral illness or fever without a source (over 3 months) | 9 | 5 | 2.5 | 2 | urine in some | GP in 24 hours |
| Fever under 3 months (29-90 days) | in the 0-4 weight | | | | urine, blood count, CRP, often a blood culture | GP in 24-48 hours |
| URTI, pharyngitis, otitis media | 8 | 6 | 4 | 4 | antibiotic for some | none unless not better |
| Bronchiolitis (under 12 months; to 24 at most) | 9 | 0 | 0 | 0 | observation, a feed | GP in 24-48 hours for half |
| Croup (6 months to 6 years) | 4 | 1 | 0 | 0 | dexamethasone 0.15 mg/kg | only if stridor returns |
| Asthma (asthma on record) | 4 | 4 | 2 | 2 | salbutamol; prednisolone 1 mg/kg, 2 more days | GP within a week |
| Pneumonia | 1.5 | 1 | 0.5 | 0.5 | chest X-ray, amoxicillin | GP in 24-48 hours |
| Abdominal pain, non-specific | 1 | 4 | 6 | 6 | urinalysis | GP in 24-48 hours |
| Skin infection (cellulitis) | 3 | 3 | 3 | 3 | cefalexin | GP in 48 hours |
| Urinary tract infection | 1.5 | 1 | 1 | 1.5 | urine culture sent; cefalexin | GP for the culture result |
| Febrile seizure (6 months to 5 years) | 1.5 | 0.3 | 0 | 0 | observed, a focus sought | GP in 24-48 hours |

A presentation outside the child's age (`months`) or condition is not drawn for them (see "The
rate" for how the others keep the mix). The fever under 3 months takes a share of the 0-4 viral
weight for infants of 29-90 days (judgement owed). Doses by weight use the child's weight from their
growth on the day, as acute.py does; a medicine continued at home is a `MedicationEntry` like the
GP's courses (it joins the medicine list, with a filing note: "Decided" below).

### Routes

Each visit's day and route are both drawn before any drop, so that each route's share is the one
drawn (the builder's call, settled after the builder check: no visit changes route, and none is
moved). The drops then thin the routes a little differently: a referral on a non-working day is
dropped too, so the share sent by the GP comes out below `referred` (0.083 of the visits straight
there or sent, against 0.099 expected, in the examples of 20,000 patients).

- **Sent by the GP (route 2).** A share of each presentation's visits is a referral (`referred`,
  judgements to confirm on the examples: about 0.12 for an illness, around Crilly's 0.10 of
  arrivals with GP-referred children admitted more often; about 0.06 for an injury, as injured
  children go straight to the department more often, Gafforini 2016; 0.5 for fever under 3 months,
  as a GP sends every one they see but healthdirect tells parents to go straight there). Its day is
  a working day with no GP visit; the module draws a GP visit in practice hours that day (a GP of
  the practice, `usual_gp` share), with a note: the history, the findings that make the GP send the
  child, a temperature or weight where the presentation's GP note takes one, and the plan "Referred
  to the emergency department." with the reason. The child arrives 1 to 3 hours later.
- **Straight there (route 1).** Every other drawn visit. The arrival hour follows the judged curve
  of ED notes, section 4 (0.44 from 18:00 to 05:59, Crilly 0.44). Its day is not a day with a GP
  visit, nor within an acute illness the GP is managing (from its first visit to 7 days after it, or
  to its last later note, a review, result contact or call, if later), so that no GP note fails to
  know of it. A day drawn there is dropped, not moved; the shortfall is small and the examples show
  it.
- **On the GP's advice (route 3).** Read from the GP's existing notes: an acute illness of a
  presentation whose `advice` names the emergency department (bronchiolitis, croup, asthma flare,
  pneumonia), whose review was not planned or not attended, goes to the department with probability
  `after_advice` (judgement; the ED notes' share of 0.13 of children sent home is the check), 1 to 3
  days after the first visit, before any review day and after any later note of the illness (a
  result contact or a call, which would not know of the visit; the final review, 2026-12-08). The
  summary's presentation is the GP's, and it says the child was seen by the GP on that day and has
  worsened; its history states no onset, as the GP saw the illness before. These visits are not
  counted against the rate (a small excess, judged acceptable).

### The summary

A `Document` of kind `discharge_summary`, title "Emergency department discharge summary", id
`<patient>-ED-n`, from the emergency department of the hospital the child attended: the children's
hospital of the state for 0.25 (Lim 2021: 23.8% of children's presentations), else the local
hospital adults' summaries come from (a builder's choice how it is named). Its author is an ED
registrar (as built), its recipient the referring GP on route 2 and the child's usual GP otherwise.
It is written at the departure time (arrival plus a stay drawn by presentation: 2-4 hours,
up to 4 hours for a head injury, 3 hours after adrenaline is not drawn).

Sections, each from the visit and record: header (hospital, arrival, departure, triage category),
"Referred by" (route 2) or "Seen by GP" (route 3), presenting problem, examination with
observations, investigations with results stated in words, treatment in the department, diagnosis,
medicines (started, to continue; then the usual medicines the child takes, the final review of
2026-12-08), allergies (the record's), advice to the family, follow-up asked of the GP.

`facts` carries `{"emergency": {...}}` with the route, presentation, hospital, arrival, departure,
triage, diagnosis, treatment, follow-up, and the GP note it answers or follows; it has no
`admission`. The two readers that assume every discharge summary has one (`visits.py`'s hospital
observations, `reports.py`'s chest X-ray after pneumonia) skip a summary without it. `REF_SNOMED`'s
"Hospital discharge summary to GP" and LOINC 18842-5 apply unchanged, so `letters.hl7` and the
database need no change.

## Decided by the maintainer, 2026-12-08

"Design approved." And:

1. The pneumonia referral the cohort already draws (an infant under 12 months not settling on
   amoxicillin) is admitted: its reply is the ward's discharge summary of 4d.
2. A medicine the department starts that continues at home joins the child's medicine list, and a
   GP's filing note records it, by the principle of 2026-12-07 as built for ADHD (4b): "Correspondence:
   emergency department summary of <day>. Started <medicine line>, as advised. Medication list
   updated." on the summary's filing day (the next working day, at the time 4b's notes use). A
   summary that starts nothing gets no filing note. The entry is a `MedicationEntry` whose start is
   the visit day and whose stop is the course's end.

Still to confirm on the examples (`out/review/`): the rates for 5-17, `home` by kind, the mix,
`referred` per presentation, `after_advice`, the arrival curve, the stays, the triage categories,
the follow-up asked, the 0.25 seen at a children's hospital, every summary reaching the GP, and the
wording.

## Left to the builder

The toml layout, the names of functions and fields, how the GP referral note reuses acute.py's
wording, the triage category's draw (by presentation, from the research or marked a judgement), the
summary's exact layout within the sections above, and the tests (each route, each presentation's age
bounds, no visit on a busy day, a mixed cohort's adults unchanged, the readers that skip a summary
without an admission).
