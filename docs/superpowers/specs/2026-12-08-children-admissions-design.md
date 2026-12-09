# Children, pull request 4d: admission from the emergency department, and the ward's discharge summary

Status: approved by the maintainer 2026-12-08 ("approved"); built on branch `ward-admissions` (pull request
#85), the examples for the maintainer in `out/review/ward_summaries_examples.md` (drawn by
`out/review/ward_summaries_examples.py`). Ruled on the examples on 2026-12-09: the rate is B (ed.toml's `home`
kept); no "1 day at home" floor (a course given in full on the ward sends none home); a discharge at any hour,
not "in the day hours" (below, "The stay", superseded); prednisolone at every age on the ward, and for about
half of 4c's under-6s. Owed besides: "Owed to the maintainer"
below, issue #84, and ReportTriage's check (`finalcheck`) on a cohort whose letters include ward summaries.

## Intent

4c (`2026-12-08-emergency-department-summaries-design.md`) gives the GP a summary for every child
the emergency department sends home. Each presentation's rate there is thinned by its `home`
share, and the rest, the children admitted, are not drawn: about half of bronchiolitis, croup,
asthma and pneumonia, a quarter of gastroenteritis, and half the fevers of an infant of 29 to 89
days. The maintainer put admission next on 2026-12-08: the ward's discharge summary, the infant
whose pneumonia is not settling (whom the GP's review already refers, and whose reply 4c left to
4d, its decision 1), and the febrile infant of 28 days or under, whom every guideline admits.

It matters because an admitted child's discharge summary is the hospital letter that most often
asks the GP to do something (finish a course, wean a reliever, see the child in days, follow a
culture), and some answer the GP's own referral.

The research is `research_notes/Children, November 2026/admissions.md` (2026-12-08), cited below as
"admission notes, section n"; 4c's is "ED notes, section n".

## Goals

- A child is admitted from the department at the rate the presentation's visits do not end in
  going home: the rate 4c draws for going home, times (1 - `home`) / `home`. For each admission
  the GP receives the ward's discharge summary when the child goes home, unless that is on or
  after the as-of date.
- Medical admissions only (the maintainer's "continue" of 2026-12-08, on the builder's
  recommendation A): bronchiolitis, croup, asthma, pneumonia, gastroenteritis, urinary tract
  infection, cellulitis, febrile seizure, the fever of an infant of 29 to 89 days, and, new, the
  fever of an infant of 28 days or under (every one admitted).
- Four routes, each visible in the record: straight there (1), sent by the GP the same day (2), on
  the GP's advice after a safety net (3), as 4c's; and (4) the infant under 12 months whose
  pneumonia is not settling on its antibiotic at the GP's review, already referred by
  `acute.not_settling`'s "hospital" line, admitted every time (4c's decision 1).
- Each summary states, from the record: the hospital and unit, the dates of admission and
  discharge, the presenting problem, the course on the ward (what was done, with doses by
  weight), the investigations and their results in words, the diagnosis, the medicines on
  discharge (started; the usual ones), allergies, advice to the family and the follow-up asked of
  the GP.
- A medicine started on the ward to continue at home joins the medicine list, with a GP's filing
  note, as 4c's decision 2.
- The summaries are in `cohort.sqlite`, `letters.hl7` and `documents/` as 4c's are.
- Examples for the maintainer in `out/review/`, drawn again by a script there, before the values
  are confirmed.

## Non-goals

- Injuries, fractures (a reduction in theatre), head injury observed overnight, abdominal pain and
  appendicitis: their admission is a different diagnosis from what goes home, and is a later pull
  request.
- Transfer to another hospital, intensive care, and death.
- The ward's results in the feed: a hospital laboratory reports to the ward, and the summary
  states them in words (as 4c).
- A GP visit or test the summary asks for (a review in days, a renal ultrasound after an infant's
  urinary infection): the summary asks, and nothing more is drawn yet (as 4a and 4c).
- A child admitted more than once for one illness, or readmitted.
- `record.admissions`: it holds an adult's admissions, read by the adult pipeline's kidney and
  monitoring code; a child's stay is in its summary's facts, as 4c's visits are.

## Anti-goals

- A summary whose facts are not in the record (name, age, weight, conditions, allergies and
  medicines from the record; the GP, day and illness of a referral from the GP's note).
- A summary at odds with the record: no stay that overlaps a practice encounter, a 4c department
  visit or another stay; no route 1 or 2 admission inside an illness the GP is managing; no asthma
  admission for a child without asthma current.
- Any change to an adult's cohort, to a child's other draws, or to 4c's summaries: the ward has a
  stream of its own (`"ward"`), and 4c's ed.toml presentations are not added to (4c draws over
  every key there). The same seed gives the same files but for the new documents, GP referral
  visits and notes, filing notes, and the stop date of a GP's course the ward took over ("The
  stay") (and, in `cohort.sqlite`, the numbering of clinicians written after the new ones). A test
  holds that 4c's summaries and the adults are unchanged.
- A database format change.

## Constraints

- Clinical parameters cite a source or are marked a judgement or knob; the maintainer confirms
  judgements on examples, not parameter lists.
- `acute_visits.py` (455), `ed_visits.py` (381), `ed_summaries.py` (354) do not grow beyond small
  reuse changes: new code in new modules.
- Tests first; the gates of HANDOVER.

## Approaches

- **A. A step after 4c, on its own stream (recommended).** New modules run after `ed_record`.
  They take the rate's inputs (`weights`, `months`, `condition`, `referred`, `triage`, the GP
  note's wording) from ed.toml, and the ward's from a new `data/ward.toml`. 4c's files stay
  byte-identical; the admissions avoid 4c's visits rather than share their draw.
- **B. One draw for both ends in `draw_ed_visits`.** Each visit draws home or admitted, so the
  two can never collide. Most coherent, but every 4c summary moves for the same seed (the
  maintainer is still to judge 4c's examples), and `ed_visits.py` grows past 450 lines.
- **C. Only the two named cases** (the not-settling pneumonia and the newborn's fever). Smallest,
  but a child with asthma or bronchiolitis would still never be admitted, the commonest
  admissions of all.

## Design

### Modules

- `cohort/ward_stays.py`: pure functions that draw a child's admissions (`WardStay`:
  presentation, route, arrived, admitted to the ward, discharged, triage, hospital, unit, the GP
  and GP visit it follows) from the record, ed.toml and ward.toml.
- `cohort/ward_summaries.py`: draws each stay's measured values and course, renders the summary
  `Document`, the GP's referral note of route 2 (reusing `ed_summaries.referral_note`'s shape),
  and the filing note.
- `data/ward.toml`: the stays, the ward's care, the discharge medicines, the wording; and the
  newborn fever presentation (its weight and rate) which ed.toml cannot hold without moving 4c.
- `children.py` calls it after `ed_record`, with `stream(spec.seed, "child", index, "ward")`.

### The rate

For each presentation in scope, a Poisson count over each year of age at
`presentation_rate(key, ...) x (1 - home) / home`: 4c's rate of going home turned into the rate
of admission, with the same weights, age spans, conditions and open shares, so that home and
admitted add up to the presentation's weight. The newborn's fever (days 0 to 28) has its own rate
in ward.toml (admission notes, section n; else a judgement scaled from `infant_fever`'s weight
per day of age). Route 3 admissions are drawn as 4c's route 3 is, from the GP's notes, with
probability `after_advice x (1 - home) / home`, so that the children who go on the GP's advice
split between home and admitted as the presentation does; a note a 4c visit already follows is
skipped (a small shortfall, shown in the examples). Route 4 is read from the GP's review notes
(`not_settling == "hospital"`); it is rare (no case in 20,000 patients at seed 3: pneumonia under
12 months, not settling at an attended review, on its antibiotic), so its tests build one.

**Open: the complement of `home` disagrees with the single diagnoses** (admission notes, sections
5 and 7). ed.toml's `home` is Crilly's broad category: 0.528 for all four respiratory
presentations, so the complement admits 0.47 of croup and asthma. The single-diagnosis figures
are far lower: asthma 0.26 to a ward, intensive care or transfer across 18 ANZ departments (Craig
2022, a further 0.37 in a short-stay unit), croup 0.18 of moderate or severe croup (Chin 2002).
The note's suggested admitted shares: bronchiolitis 0.40, asthma 0.25, croup 0.08, pneumonia
0.35, gastroenteritis 0.15, urinary infection 0.15, cellulitis 0.15, febrile seizure 0.30, fever at
29-89 days 0.5. The maintainer to choose (see "Owed").

### Routes and days

Each stay's day, route, triage, hours in the department, length of stay and discharge hour are
drawn before any drop, as 4c's. A stay is dropped, not moved, if any day from arrival to
discharge has a practice encounter or a 4c department visit, falls inside another stay, or (routes
1 and 2) inside an illness the GP manages (`busy_days`). Route 2's GP visit is on a working day,
the child arriving 1 to 3 hours later (4c's `after_gp_hours`). Route 4's arrival follows its
review by the same hours; a later note of the same illness (a result contact, a telephone call)
inside the stay is the builder's to resolve (end the stay before it, or move the call), shown by a
test.

### The stay

The stay is hours from arrival to discharge, drawn by presentation (admission notes, section 1;
bronchiolitis from Crawford 2025, median 46 hours, interquartile range 22 to 82; the febrile
infants from RCH's 36-hour cultures and FeBRILe3; the rest judgements on the guidelines):

| Presentation | Median | Under 24 h | Upper tail |
|---|---|---|---|
| Bronchiolitis | 46 h | 0.25 | 0.25 over 82 h |
| Asthma | 30 h | 0.35 | 0.2 over 48 h |
| Croup | 16 h | 0.75 | 0.05 over 48 h |
| Pneumonia | 2.5 days | 0.15 | 0.1 over 5 days |
| Pneumonia not settling (route 4) | 3 days | 0.05 | 0.15 over 5 days |
| Gastroenteritis | 20 h | 0.6 | 0.05 over 72 h |
| Urinary infection, 3 months and over | 2 days | 0.2 | 0.1 over 4 days |
| Cellulitis | 2 days | 0.15 | 0.1 over 4 days |
| Febrile seizure | 16 h | 0.85 | 0.02 over 48 h |
| Fever, 29-89 days | 40 h | 0.1 | 0.3 over 48 h |
| Fever, 28 days or under | 44 h | 0 | 0.25 over 48 h |

**The stay follows the course** (the designer's call after the builder check): what the ward
finds and does (the newborn's infection, intravenous or oral, nasogastric or intravenous fluids)
is drawn in `ward_stays.py` with the day and route, before any drop, and the length is drawn from
that course's own range, so that no summary says "3 days intravenous" over a 30-hour stay. The
table above is then the target the examples are checked against, not what is drawn: ward.toml
holds a stay by course. The builder's call: rows of [from, to, share] hours per course (as
ed.toml's arrival curve); a discharge in the day hours (judgement; superseded 2026-12-09: at any hour).

The ward's course, by RCH's ward guidance (admission notes, section 2), in a few lines of
alternatives per presentation, as ed.toml's wording: bronchiolitis low-flow oxygen while SpO2 is
under 90% and nasogastric feeds at two-thirds maintenance for some, discharged off oxygen and
feeding; asthma salbutamol by spacer reduced to 3-hourly, prednisolone 1 mg/kg (at most 50 mg) for
3 days in all, an action plan and a preventer checked; croup observed until stridor-free at rest,
adrenaline nebulised for some; pneumonia oral amoxicillin 30 mg/kg (at most 1 g) three times daily
for most, intravenous benzylpenicillin 60 mg/kg 6-hourly if vomiting, to 5 days in all (RCH's
table), no follow-up X-ray; gastroenteritis nasogastric rehydration over 4 or 24 hours, intravenous
with electrolytes if that fails; urinary infection intravenous gentamicin by age then cefalexin
(25 mg/kg four times daily under 12 months, 45 mg/kg three times daily from 12 months) to 7-10 days;
cellulitis intravenous cefazolin then cefalexin 20 mg/kg (at most 750 mg) three times daily to 5-10
days; febrile seizure observed overnight, the fever's cause sought, seizure first aid and the
recurrence risk by age given. Route 4 (the infant not settling): chest X-ray, blood count, CRP and a
blood culture, intravenous benzylpenicillin 24-48 hours, then amoxicillin to 7 days in all counting
the home doses (a judgement: RCH's 3-5 days assumes a response).

The febrile infant, 28 days or under (RCH "Febrile child"): 0-21 days a full septic work-up (blood
count, CRP, blood culture, urine by suprapubic aspirate, lumbar puncture) and intravenous
benzylpenicillin with cefotaxime by week of life; 22-28 days bloods and urine, the lumbar
puncture and antibiotics only for raised markers or an unwell infant. What is found (a judgement on
FeBRILe3 and FIDO): none 0.75, urinary infection 0.17, bacteraemia 0.06, meningitis 0.02. None: home
when the cultures are negative at 36 hours. A urinary infection: 3 days intravenous then oral
cefalexin to 7 days. Bacteraemia and meningitis: 7 to 21 days intravenous; the builder may leave
these two out of the first cut (0.08 of a rare event) if the wording would be long, said in the
examples. The 29-89 day infant: observed until the cultures are negative at 24-36 hours, a urinary
infection found in some (judgement).

Doses by the child's weight on the day, as 4c's. A medicine to continue at home (prednisolone,
amoxicillin, cefalexin) is a `MedicationEntry` from the discharge day to the course's end, filed by
the GP with a note, as 4c's decision 2.

**A course the child is already on when admitted** (the designer's call after the builder check,
by the maintainer's principle of 2026-12-07 that a hospital's letter changes the treatment and the
GP's note records it): route 4 always (the GP's amoxicillin), route 3 often (amoxicillin for
pneumonia, the GP's prednisolone for an asthma flare). The GP's entry stops on the day of
admission (the ward took over the treatment), and the ward's course is a new entry from the
discharge day, so that no two entries of one drug overlap. The filing note then says "Changed:
<the GP's line> stopped on admission; <the ward's line> on discharge, as advised." Where the ward
sends the child home on the GP's own course unchanged (its end already later than the ward's), the
summary says "continue", and there is no new entry and no filing note, as 4c. So for such a child
the medicine list differs from `main` (one stop date earlier); 4c's documents and every adult stay
byte-identical, and the test holds exactly that.

### The summary

A `Document` of kind `discharge_summary`, title "Discharge summary", id `<patient>-WARD-n`, from
the paediatric unit (a children's hospital for 0.25, as 4c; else the general hospital's
paediatric ward), written at discharge by a paediatric resident under a named consultant (as
`discharge.py` writes an adult's), to the referring GP on routes 2 and 4 and the usual GP
otherwise. Sections in the order of the Commission's 2025 national guideline for electronic
discharge summaries (admission notes, section 6.1): presentation details (admitted, discharged,
length of stay, ward, episode type, senior clinician), problems and diagnoses (reason for
presentation, principal diagnosis), **recommendations** near the top, each with its timeframe and
"For action by: GP" (or the hospital team, for a culture still pending), "Referred by" (routes 2,
4) or "Seen by GP" (route 3), the clinical summary in short points, allergies, medicines on
discharge (new, unchanged; "no medicines ceased" where none were), information given to the
family, and selected investigation results last. The recommendations by presentation (admission
notes, section 6.2): asthma, GP review within 3 days and an asthma review in 2-4 weeks; pneumonia,
GP review in 2-3 days and no X-ray; urinary infection, no ultrasound after a first typical
infection; cellulitis, GP review at 48 hours; the febrile infants, GP review in 24-48 hours and
cultures to follow; gastroenteritis, a review in 48 hours for infants only; croup, bronchiolitis and
febrile seizure, mostly "return if worse".

`facts` carries `{"ward": {...}}` (route, presentation, hospital, unit, arrived, admitted,
discharged, triage, diagnosis, course, discharge medicines, follow-up, the GP note it answers or
follows) and no `admission` or `emergency`; the two adult readers that read `admission` already skip
a summary without it only when it has `emergency`, so they are changed to read a summary only when
it has `admission` (they run on adults only today; this keeps them safe). As built, by the
controller's ruling in the build: they skip a summary whose facts carry `emergency` or `ward`, not
every summary without `admission`, which keeps 4c's test that an unknown summary without `admission`
fails loudly; a later kind of child summary must be added to the readers' list. `REF_SNOMED` and
LOINC 18842-5 apply unchanged.

Also settled after the builder check, as the designer's calls: an admission uses the child's
hospital of 4c (one drawn per child); route 4 is dropped like the others if its stay would cross
another practice encounter (rare; the examples count it); the newborn's presentation spans days 0
to 28; a stay not yet discharged at the as-of date is dropped with its route 2 referral, as 4c drops
a visit departing after it.

## Left to the builder

The toml layout, names, the wording's alternatives (as ed.toml: one index for every list), how
the referral note is shared with 4c, the hours, and the tests (each route; the rate's complement;
the newborn always admitted; no stay over a busy day; 4c's summaries and the adults unchanged; a
course joining the medicine list with its filing note).

## Owed to the maintainer, on the examples

The admission rates (the open question in "The rate"), the stays, the ward's care and doses, the
newborn's rate and what is found, route 3's split, the 0.25 children's hospital, the wording and
the recommendations.

Found by the research and not 4d's to change (they are 4c's parameters, the maintainer's): asthma's
`follow_up` "within a week" against the Asthma Handbook's "within 3 days"; a febrile urinary
infection sent home on cystitis's cefalexin dose and 5 days, where RCH gives pyelonephritis 45
mg/kg three times daily (25 mg/kg four times under 12 months) for 7-10 days (admission notes,
section 7). Lodged as #84.
