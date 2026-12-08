# Children, pull request 4b: the paediatrician's ADHD letters

Status: draft for the maintainer's approval. Approach A chosen by the maintainer on 2026-12-07.

## Intent

Delivery step 4 of `2026-11-30-paediatric-records-design.md` is what hospitals and specialists write
back to a child's GP. The fracture clinic's letters are done (4a, pull request 77). This is the
second stream: a paediatrician writing to the GP about a child with ADHD.

A child with ADHD already has a diagnosis whose GP note says "ADHD diagnosed by the paediatrician;
their plan recorded", a stimulant started that day for 0.75 of them, a stop day, and GP reviews
every 6 months where the GP writes the scripts. No letter from the paediatrician ever arrives, and
the dose never changes. A record like that has a gap that a reader notices.

The maintainer, 2026-12-07: a specialist's letter changes the treatment, and the record shows it.
"Change the current medication according to the specialist report and include a GP note stating
that the medication was changed according to the specialist report - because this is what a real
health record would reflect in most cases. If a report suggests a medication without dose
(uncommon, but does happen), I'd suggest the lowest recommended starting dose to begin with (which
is what I usually do)."

Triaging incoming mail is tested on such letters. Most say "no change", some raise a dose, start a
medicine or stop one, and a few name a medicine without its dose.

## Goals

- A child with ADHD is seen by one paediatrician: at diagnosis, at titration reviews until the dose
  is settled, then at regular reviews until the medicine stops (or, untreated, through childhood).
  Each visit before the as-of date brings a letter to the GP.
- A letter that changes the treatment (start, raise, stop) changes the GP's medicine list. The old
  entry stops and a new one starts. The GP writes a note, on the day the letter is filed, saying
  that the medicine was changed as the letter advised.
- A letter that names a medicine without its dose is filed with the lowest recommended starting
  dose, and the GP's note says so.
- The GP's script reviews name the dose current on their day, so that every document agrees.
- The letters and notes are in `cohort.sqlite`, `letters.hl7`, the JSON Lines and `documents/`, as
  4a's are.

## Non-goals

- A switch from one ADHD medicine to another, a second medicine added (guanfacine, clonidine), a
  side effect that forces a change, or a dose lowered. Each is a later step.
- Blood pressure and pulse as numbers. A stimulant review checks them, but the cohort has no model
  of a child's blood pressure or pulse by age. The letter says "blood pressure and pulse normal
  for age" (wording, a judgement) until one is researched.
- The GP's referral letter to the paediatrician (an adult's referrals are not drawn either).
- A paediatrician's letters about anything but ADHD. The teenager's anxiety and depression are
  managed by the GP with a psychologist and bring no paediatrician.
- The emergency department and diabetes clinic streams, each its own pull request.
- Following specialist advice in an adult's record beyond what `advice.py` does (ROADMAP #27,
  "Follow more specialist advice"). The maintainer's principle applies there too, and is recorded
  for that work.

## Anti-goals

- A fact in a letter or note that is not in the record. The diagnosis day, the medicine, the dose,
  the stop day, who writes the scripts, and the weight and height come from the record or from the
  structured course this design adds. Nothing comes from a model.
- A change to an adult's cohort. An adults-only cohort stays byte-identical (a test holds this).
- A change to who is diagnosed, when, who is treated, which medicine is started and when it stops.
  `onset`, `share`, `medicines` and `stops` of `[treatment.adhd]` are calibrated to dispensing by
  age (#63), and their test must pass unchanged. Only the doses and the visits are new.
- A database format change.

## Constraints

- Clinical parameters cite a source or are marked a judgement or knob (cohort.md). The maintainer
  confirms judgements after seeing drawn examples in `out/review/` (letters, notes and a medicine
  history), not parameter lists.
- `condition_visits.py` (475 lines) must not grow. `children.py` grows by one call. New code goes
  in a new module.
- Tests first; the gates of HANDOVER.

## Approaches

1. **The paediatrician's course first, and the medicine list follows it** (chosen by the
   maintainer). A pure function draws the child's visits to the paediatrician and the treatment
   after each. `condition_visits` applies the changes to the medicine list in order of day, as it
   already applies asthma's regimen changes, so the GP's later notes name the current dose. The
   letters and the GP's filing notes are written from the same course.
2. **Letters drawn after the record, then the medicine list patched** (rejected). 4a's shape is
   cheap, but the GP's review notes are already written by then and would name the old dose.
   Redrawing the history after each letter is how `advice.py` works, and it is the costliest part of
   the adult pipeline.

## Design

### The course (`cohort/adhd_course.py`, new)

`adhd_course(rng, course, plan, person, growth, start, as_of, cfg) -> AdhdCourse`. It is pure and
draws from a stream of its own, `stream(seed, "child", index, "paediatrician")`, so that no other
draw of the child moves. `condition_visits` calls it right after it draws the `Treatment`
(`draw_treatment`), with the onset already moved to a free day (`days.take`). `draw_child` passes
the stream in. So each child keeps the same diagnosis day, treatment, medicine and stop day for
the same seed, not only the same rates. It returns:

- `paediatrician`: a `Clinician`, drawn once.
- `visits`: one row for each visit from the diagnosis to the end of the history, before or after
  the history's start. Each row holds the day, the kind (`assessment`, `titration`, `review`,
  `stop`), the treatment after it (medicine key and step, or none), whether the letter states the
  dose, who writes the scripts after it, and the next visit's day (or none).

The schedule (`[paediatrician]` in `data/child_letters.toml`, every value cited or a judgement):

- **One rule for days:** the GP's medicine list changes on the day the GP files the letter,
  `filed_days` (a judgement) after the paediatrician's visit, moved to a working day. For the
  assessment and the stop the filing day is fixed, and the visit is placed `filed_days` before it.
  So the record's diagnosis day (the moved onset) and stop day (`Treatment.stops`) do not change,
  and the calibration holds.
- **Assessment**, filed on the diagnosis day. If `Treatment.medicine` is set, the medicine starts
  at step 1, the lowest recommended starting dose of its product information. That is the same
  rule as the maintainer's for a letter without a dose.
- **Titration**: reviews every `titration_days` (judgement within the product information's
  "weekly" to the guidelines' "2-4 weeks"), each raising the dose one step until the child's
  settled step is reached. The settled step is drawn once per child from `settled_shares` by
  medicine. The source is to be found: the PBS's dispensing by item (strength) is the candidate.
- **Review**: then every `review_months`. That is 6 months while the paediatrician writes the
  scripts, and 12 months once the GP does (the research notes: "ADHD: paediatrician 2 a year";
  "paediatrician review once a year" where the GP continues; Young Minds Matter, paediatrician 2-4
  times 55.6%). At a review the dose rises one step with `growth_step` a year (a judgement: the
  dose follows the child's growth), never past the medicine's maximum. Otherwise it is unchanged.
- **Stop**: a visit whose letter is filed on `Treatment.stops`, which ends the medicine.
- **Untreated** (0.25): an assessment, then yearly reviews with no medicine (a judgement).
- **Who writes the scripts**: the paediatrician during titration. Where `Treatment.reviewed` is
  true (the GP writes them), the letter that settles the dose hands the scripts to the GP. Today
  the GP's script reviews run from the diagnosis; they will run from that hand-over (see "The
  record" below).
- **A letter without a dose**: of the letters that start a medicine, `undosed` (a judgement, small)
  name it without a dose. The GP files it at step 1, which is also what the paediatrician meant.

### The doses (`data/child_conditions.toml`, `[medicines.*]`)

Each ADHD medicine gains `steps`: a ladder of strengths, each with its form, PBS item and
directions, from step 1 (the product information's starting dose for the child's age) up to its
maximum. The research is to be done from the TGA product information and the PBS schedule:

- methylphenidate modified release (18, 27, 36, 54 mg);
- lisdexamfetamine (20 or 30 mg start, rising by 10-20 mg, to 70 mg);
- dexamfetamine (2.5 mg under 6 and 5 mg from 6, rising by 2.5 or 5 mg; this answers the open
  question in `child_conditions.toml` about its 10 mg a day at any age);
- atomoxetine, dosed by weight (0.5 mg/kg a day, then 1.2 mg/kg a day at the first titration
  review, to the capsule strength nearest), with the weight taken from the child's growth curve on
  the day. At each later review the dose is recalculated, and it changes (a letter and a filing
  note) only when the nearest capsule changes. `settled_shares` and `growth_step` do not apply to
  it. (Builder's call: the product information doses by weight, and it is 0.03 to 0.04 of those
  treated.)

The current single `form`, `strength`, `pbs` and `directions` become step 1, or are kept for
anything that reads them. The builder decides which. Every step's PBS item is read from the PBS
web schedule and cited with its date.

### The record (`condition_visits.py`, unchanged in size)

`condition_visits` draws the course (above). Where it now begins `plan.medicine` at the onset and
stops it at `plan.stops`, it applies the course instead:

- A change before the history's start is made silently (the entry in place at the start carries
  the dose of that day).
- A change in the history is made on the day the GP files the letter. The old entry stops with
  `reason_stopped = "changed on the paediatrician's advice"`, the new one starts, and the GP writes
  a filing note.
- The assessment is filed by the GP's diagnosis visit, which exists today on the onset. Its plan
  keeps "ADHD diagnosed by the paediatrician; their plan recorded", and its "Start ..." line says
  "as advised in Dr X's letter of <date>". There is no separate filing note, so the start is
  recorded once. The stop's filing note says the medicine was stopped as the letter advised.
- The GP's script reviews (where `Treatment.reviewed`) run from the hand-over instead of from the
  diagnosis, and say "Continue" with the current entry, as now.

To keep `condition_visits.py` from growing, the ADHD branch's medicine handling moves into the new
module or into a helper the module provides. If lines must be freed, `_write` moves out verbatim
(a split by exact line ranges, test count unchanged).

### The filing note

A GP's progress note with no consultation, written by the GP who files it (the child's usual GP,
or another of the practice at `usual_gp`, as for other notes), on the filing day:

```
Correspondence: letter from Dr Priya Chen, paediatrician, of 3 March 2025.
Methylphenidate increased to 27 mg modified release, 1 tablet in the morning, as advised.
Medication list updated.
```

For a letter without a dose: "Methylphenidate advised, no dose stated: started at the lowest
recommended starting dose, 18 mg modified release, 1 tablet in the morning." A letter that changes
nothing brings no note. Its facts are `letter` (the letter's id), `change` (start, increase or
stop), `medicine`, and `dose_stated`. Whether it carries an `Encounter` row follows what the
database expects of a document with no consultation (the builder checks `database_schema.py`).

### The letter (`cohort/adhd_letters.py`, new, or with the course if it stays small)

From one paediatrician in private practice ("Synthetic Paediatrics, {state}"), signed "Consultant
Paediatrician". Kind `specialist_letter`, specialty "Paediatrics", title "Paediatrician's letter",
id `<patient>-PAED-<n>`, recipient the child's usual GP (the GP who referred is not in the record
before the history; the builder may use the diagnosis note's author where the diagnosis is in the
history). A sketch of a titration letter:

```
Synthetic Paediatrics, NSW
3 March 2025

Dr Anna Lee
Synthetic Family Practice

Dear Dr Lee,

Re: Mia Nguyen, DOB 2 May 2015

I reviewed Mia today, four weeks after starting methylphenidate for attention deficit
hyperactivity disorder. Her teachers report some improvement in class; appetite is a little
reduced at lunch.

Weight 31.2 kg, height 136 cm. Blood pressure and pulse normal for age.

Plan:
 - Increase methylphenidate modified release to 27 mg, 1 tablet in the morning.
 - I will continue the scripts while the dose is adjusted.
 - Review in 4 weeks, on 31 March 2025.

Kind regards,

Dr Priya Chen
Consultant Paediatrician
```

The wording of each kind of visit (assessment, titration, review, stop, untreated) is in
`[paediatrician]` of `data/child_letters.toml`, chosen per letter from a few variants, as the GP's
notes are. It is marked a judgement. Weight and height are measured from the child's growth curve
(`measure`, from the paediatrician's stream) and go into the letter's facts. Facts: `visit`
(kind), `medicine`, `step`, `dose` (the line, or none when not stated), `change`, `scripts_by`,
`weight_kg`, `height_cm`, `next_visit`.

### Changed and not changed

- New: `cohort/adhd_course.py` (and `adhd_letters.py` if needed), the module `_write` moves to, `[paediatrician]` in
  `child_letters.toml`, `steps` in the ADHD medicines of `child_conditions.toml`, tests, the
  research in `research_notes/Children, November 2026/` (the dose ladders and their sources).
- Changed: `children.py` (the paediatrician's stream and the letters added to the record), `condition_visits.py` (the ADHD medicine handling, no larger),
  `child_conditions.toml`'s dexamfetamine note.
- Not changed: the adult pipeline, the database's tables and `FORMAT`, `hl7_letters.py` (4a made it
  name the recipient), the calibration of `[conditions.adhd]` and `[treatment.adhd]`.
- Same seed: an adults-only cohort is byte-identical. A child without ADHD keeps every file but the
  clinician numbering in `cohort.sqlite` (as in 4a). A child with ADHD has new letters and notes,
  and new doses in their medicine list.
- Docs: `cohort.md` ("Children", "What it does not do yet"), the user guide's children chapter and
  chapter 10's register (the maintainer's principle above, with its date), ROADMAP, HANDOVER.

## Tests (first)

- The course: the medicine and its start and stop days are `Treatment`'s. For the same seed, each
  child's conditions and treatment are as on `main`, and the stop is filed on the next working
  day on or after the drawn stop day (As built). Titration rises one step a visit to the settled
  step and no further. Reviews follow the schedule of who writes the scripts. An untreated child
  has no medicine. The same rng gives the same course.
- The record: each change in the history is one entry stopped and one started on the filing day,
  with a filing note that names the letter. A letter that changes nothing brings no note. The GP's
  "Continue" lines name the entry current on their day.
- A letter without a dose is filed at step 1, and its note says so.
- Every step's strength lies within its medicine's product information range (a test reads the
  toml), and atomoxetine's dose matches the weight on the day.
- The calibration test of ADHD treatment by age passes unchanged.
- An adults-only cohort is byte-identical; a child without ADHD has the same documents.
- Over a cohort large enough to hold ADHD (a tolerance from the sample's size), every treated child
  has an assessment letter in the history or a diagnosis before it, and every letter's facts agree
  with its text.
- `letters.hl7` and `cohort.sqlite` carry the letters.

## Settled after the builder check (the builder's calls)

- The course is drawn inside `condition_visits`, so each child keeps its treatment for the same
  seed; `_write` moves out verbatim to keep the file at its size.
- One rule for days (the list changes on filing; the assessment and stop visits come
  `filed_days` before the record's existing days); the diagnosis note records the start.
- Atomoxetine is re-dosed by weight, as above.

## Left to the builder

- The module split between the course and the letters, and how `condition_visits` takes the
  course without growing.
- The exact wording variants, the filing delay, and whether a titration visit is by telephone.
- How a step's fields replace or sit beside the medicine's current single strength.

## Open for the maintainer (on examples)

The settled-dose shares, `titration_days`, `growth_step`, `undosed`, `filed_days`, yearly reviews
for an untreated child, the hand-over at the settled dose, and the wording. All are judgements, to
be shown as drawn examples in `out/review/`.

## As built

Built on branch `adhd-letters` (pull request 79), in five tasks. The calls made while building, each
ruled by the controller and recorded in the plan's ledger:

- **The ladders** (`steps` in `child_conditions.toml`, indexed from 0, so "step 1" above is step 0).
  Dexamfetamine: 2.5 mg steps from 2.5 mg at every age (the product information's ADHD dosing; it
  gives no 5 mg start from 6), capped at 20 mg a day, a judgement below its 40 mg maximum. This
  answers the old "10 mg a day at any age" question. Lisdexamfetamine starts at 20 mg ("patients
  may begin treatment with 20 mg", the lowest start the product information allows, so the
  maintainer's "lowest recommended starting dose"), then 10 mg steps to 70 mg (AADPA factsheet,
  "10-20 mg weekly"). Atomoxetine: 0.5 then 1.2 mg/kg to the nearest capsule, at most 1.4 mg/kg or
  100 mg; over 70 kg, 40 then 80 mg (product information).
- **The settled shares** (`[paediatrician.settled]`): PBS Date of Supply by strength, July 2025 to
  June 2026, all ages, for methylphenidate (0.118, 0.227, 0.368, 0.287) and lisdexamfetamine
  (0.129, 0.216, 0.235, 0.201, 0.109, 0.110). There is no split by age, and methylphenidate's is
  skewed by the 2025-26 shortage (both cited in the toml). Dexamfetamine's is a judgement (0.05,
  0.20, 0.20, 0.25, 0.10, 0.10, 0.05, 0.05). Atomoxetine has none: it is dosed by weight.
- **The schedule's judgements** (`[paediatrician]`): `filed_days` 3 to 10; `titration_days` 14 to 28
  (AADPA "weekly, biweekly or monthly"); `review_months` 6 while the paediatrician writes the
  scripts (RCH) and 12 once the GP does (AADPA "at least once a year"); `untreated_review_months`
  12; `growth_step` 0.3 a year; `undosed` 0.05.
- **Who files.** `PaedVisit.filer` indexes (the child's GP, *the practice's other GPs), as
  `condition_visits` builds its authors.
- **The GP's ADHD reviews** are drawn exactly as on `main` (the same draws, the same `days.take`),
  then kept only when the course has a hand-over and the review comes after it. So each child keeps
  its `Treatment`. The cost: a dropped review writes no note, so within an ADHD child's own
  condition-visit stream the draws its note would have taken go to later visits. Other conditions'
  note wording and later medicine draws for that child may differ from `main`. Conditions,
  `Treatment` and the diagnosis day hold; the stop is filed on the next working day on or after
  the drawn stop day (below).
- **A stop keeps the letters in order.** The stop's letter is filed on the next working day on or
  after `Treatment.stops` (the final review: a stop drawn on a Sunday or a fixed holiday was filed
  on it). So the record's stop day is no longer the drawn day for about one stop in six (16 of 81
  in 30,000 patients, seed 3, each 1 or 2 days later); the calibration is in years, so it holds,
  and the design's "stop day as on `main`" above reads "on the next working day on or after it".
  Every visit but the assessment whose day is on or after the stop visit's day, or whose filing
  day is on or after `Treatment.stops`, is dropped. A stop visit that would not come after the
  visit before it is moved to the next clinic day after it, and filed on the next working day on
  or after the later of `Treatment.stops` and that day. Visit days and filing days both strictly
  increase, and every filing is on or after its visit.
- **An undosed start** is filed at the lowest recommended starting dose: step 0, or for atomoxetine
  the 0.5 mg/kg capsule, as a dosed start would be. The letter's facts have `dose` None and keep
  `step`, the step the GP files. The diagnosis note's start line says no dose was stated. There is
  no separate filing note for a start.
- **When a letter is in the record.** A letter is in the record when it is filed on or after the
  history's start and its visit is before `--as-of`. So a letter received in the history is there
  even if it was written just before it. A letter written before `--as-of` and filed after it is
  there with its change not yet made, like mail awaiting action.
- **No import inside a function.** The medicine entry's writer `_medicine` moved to
  `condition_notes.py`, which both `condition_visits.py` and `adhd_letters.py` import.
- **Dead code removed.** The general stop event and `NO_LONGER_TAKEN` (no treatment but ADHD drew a
  stop day) were removed. An ADHD medicine stops with `stopped on the paediatrician's advice`.
- **The text.** Dates are in the house style (dd/mm/yyyy), not the sketch's "3 March 2025". The
  dose line is the record entry's line ("methylphenidate 27 mg 1 tablet in the morning"). The
  wording variant is chosen by the visit's day, which takes no draw. The filing note reads
  "Increased from <old line> to <new line>, as advised." or "Stopped <line>, as advised.".
- **Wording fixes (task 5).** "and the school reports some settling in class". The stop and
  untreated variants name the child once, and a test holds every variant to that.
- **The feed and the database.** The letters reach `letters.hl7` and `cohort.sqlite` (kind
  `specialist_letter`, specialty Paediatrics), and the filing notes reach `cohort.sqlite` and
  `documents/`, through the paths that 4a uses. Nothing that reads document kinds or titles
  (`narrate.py`, the export, the database's views) needed a change.
- **Same seed** (checked by hand, task 5). An adults-only cohort (300 patients, seed 3,
  `--child-share 0`) is byte-identical to `main`, file by file. With children (300, seed 3), the
  JSON Lines records of the 60 children without ADHD equal `main`'s. In `cohort.sqlite` every table
  matches once their rows are left out and clinician ids are read as provider numbers; the
  paediatricians add clinicians and an organisation, and the clinician numbering moves.

- **The filing note's time** (the final review). The note is written at 08:00 on its filing day
  (`FILED_EARLY` in `adhd_letters.py`), the start of the GP's day, so it comes before any GP visit
  of that day, as the change it records does; a stop's letter filed on the day it is written is
  filed at 17:00 (`FILED_SAME_DAY`), after the paediatrician's letters. Neither is drawn, so the
  course's stream is unchanged. Before, the note took the letter's hour and minute.
- **Only ADHD stops a medicine** (the final review). `condition_visits.py` still ends a
  condition's GP reviews at `Treatment.stops`, but only the paediatrician's stop letter ends a
  medicine entry, so a test holds `stops` to `[treatment.adhd]` alone.
- **No ceiling by weight or age** (the final review). The settled dose takes no account of the
  child's weight: in 30,000 patients, 98 of 1,184 methylphenidate states and 26 of 392
  lisdexamfetamine states are over 2 mg/kg, most at 6 to 8 years. No cap is added: a per-kg or age
  ceiling is a clinical value that needs a source and the maintainer's ruling (ROADMAP, "Decisions
  owed"; the examples' mg/kg table). Ruled 2026-12-08: a dose by weight has the adult dose as its
  ceiling, and the stimulants have one by weight under it. Built as `max_mg_per_kg` (NSW Health,
  November 2026) and `ceiling_step`, which bound the settled step and a review's rise.

Deferred, not built: `condition_visits.py` recomputes the diagnosis lines for the start line, and
an `or ""` there hides a case that cannot happen.
The non-goals above stay non-goals. Every judgement waits on the maintainer, on the examples in
`out/review/adhd_letters_examples.md`.
