# Children, pull request 4a: the fracture clinic's letters

Status: approved by the maintainer 2026-12-07, with the answers under "Decided".

## Intent

Delivery step 4 of `2026-11-30-paediatric-records-design.md` is a child's letters: what a hospital or
specialist writes back to the GP. It is several streams of mail (the fracture clinic, the emergency
department, paediatricians, the diabetes clinic), each with its own research and judgements, so it comes
as several pull requests. The maintainer, 2026-12-07: every stream matters to some use of the data, so
the order does not; "pick one and get started". This is the first, chosen because everything that
calls for it is already in a child's record: since pull request 3, a film showing a fracture that a GP
does not manage alone ends in a referral to the fracture clinic, and nothing comes back. A record with
a referral and no reply is a gap a reader notices; a reply that states what was done, and what the GP
or family must still do, is what triage of incoming mail is tested on.

It also builds what the later streams reuse: a module for a child's letters, a parameter file for
their wording, and a children's hospital as a sender.

## Goals

- A child referred to the fracture clinic has a letter from it after each clinic visit, until the
  clinic discharges them, unless the visit falls on or after the as-of date.
- Each letter states the fracture, what the clinic found (its own X-ray), what it did (the cast),
  what the family is told (weight bearing, return to sport), and the next visit or the discharge.
- The letters are in `cohort.sqlite` and `letters.hl7` like an adult's, and in a cohort's
  `documents/`.

## Non-goals

- The GP's referral letter itself (an adult's referrals are not drawn either: a referral is the
  words of the GP's note).
- A child who does not attend; a fracture that loses position, is reduced or operated on; a
  fracture clinic's X-ray report in the feed (the hospital's films are reported to the clinic, not
  the GP).
- The GP's later notes reading the letter, and any later GP visit for the fracture.
- The other streams of step 4: the emergency department's discharge summaries (and the febrile
  infant, bronchiolitis and croup referrals that bring them), paediatricians' letters (ADHD) and the
  diabetes clinic's letters with their HbA1c. Each is its own pull request.
- Identity noise for a child (the children's hospital holds no registration of its own).

## Anti-goals

- A letter whose facts are not in the record: the fracture, the day the GP first saw the child, the
  referral day and the referring GP come from the GP's notes and the film's report (the day of the
  injury is not in the record, so no letter states it); the clinic's management is the cited guideline's
  for that fracture, the same for every child with it.
- Any change to an adult's cohort, or to a child without a referred fracture: the letters have a
  stream of their own, so the same seed gives byte-identical files but for the new letters. (In
  `cohort.sqlite` clinicians are numbered in order of first appearance, so in a cohort with
  children the new registrars move the numbers of clinicians written after them; an adults-only
  cohort is byte-identical, and the test holds that.)
- A database format change.

## Constraints

- Clinical parameters cite a source or are marked a judgement or knob (cohort.md); the maintainer
  confirms judgements, after seeing examples (letters in `out/review/`), not parameter lists.
- `acute_visits.py` (455 lines) and `condition_visits.py` (475) do not grow: new code in a new module.
- Tests first; the gates of HANDOVER.

## Approaches

1. **The adult letter template** (`letters._letter`). Cheapest, but it lists every condition,
   current medicine and laboratory result: a fracture clinic letter about a child's wrist would list
   their asthma and blood counts. Not the shape of the letter.
2. **A child letter module with a fracture clinic template** (chosen). It finds each referral in the
   GP's notes, draws the clinic visits from a stream of its own, and renders one letter per visit
   from wording kept per fracture in a new `data/child_letters.toml`. No database change.
3. **Referrals and clinic visits as new structured rows** in `cohort.sqlite`. Most explicit, but a
   format change makes ReportTriage refuse the file until it learns the number, and nothing reads
   the rows yet. Left for when a reader needs them.

## Decided by the maintainer, 2026-12-07

"Design looks realistic." And:

- "Clinic writes after each visit (most do)": one letter per visit.
- "Discharges always after healing (at least QLD health and WACHS have it as policy, varies in
  NSW)". "Ankle usually discharged after healing in children, in adults once it looks stable with
  acceptable alignment and progress of union on imaging in adults." Read as: the ankle's second
  visit, at 4 weeks, finds it healed on the film out of cast and discharges the child (RCH removes
  the cast then and starts weight bearing); no growth X-ray at 6-9 months. Confirmed on the
  examples (below).
- Return to sport after the ankle (not answered; RCH gives none): "gradual return to sport over the
  next 2 weeks", a judgement built on "Healing usually takes about 4-6 weeks, at which time it will
  be safe for your child to return to sports and activities" (Lurie Children's Hospital, Chicago,
  Salter-Harris I fracture of the distal fibula, read 2026-12-07). Confirmed on the examples (below).
- On the example letters (`out/review/fracture_clinic_letters_examples.md`), the same day: "Very good
  - matches my own experience". The ankle's discharge at 4 weeks, its return to sport and the
  letters' wording are confirmed as built.

## Design

### Which children

A referral is a GP's progress note whose facts have `action = "refer"`: the result contact
(`-ACU-nC`, which names the report in `result_of`) or the review that answers the result
(`-ACU-nR`, whose `results` lists the report's id). The report is the limb X-ray (`-IMG-n`), whose
facts give the finding's key (`outcome`). Today two findings are referred (`acute.toml`,
`[tests.*.findings]` with `action = "refer"`):

- `distal_fibula_fracture` (ankle film): "Below-knee backslab applied, crutches, no weight bearing.
  Referred to the fracture clinic."
- `distal_radius_fracture` (wrist film): "Below-elbow backslab applied. Referred to the fracture
  clinic, to be seen within 7 days."

A result missed by the GP (0.07) brings no note, so no referral and no letter. The day of the
referral is the note's day; the GP applied the backslab that day, so the clinic's "post-immobilisation"
days count from it. The letter goes to the GP who wrote the referring note: a quarter of a child's
visits are with another GP of the practice than their own (`usual_gp = 0.75`), and a hospital
answers the doctor who referred. (Builder's call; see "The letter" for what it changes.)

### The clinic's visits (`data/child_letters.toml`, `[fracture_clinic.<finding key>]`)

From the Royal Children's Hospital Melbourne's clinical practice guidelines (read 2026-12-07):

- **Undisplaced distal radius (complete) fracture.** Emergency department guideline: "Below-elbow
  cast for 6 weeks"; "All complete fractures should be reviewed in fracture clinic within 7 days
  with an x-ray in cast at first appointment." Fracture clinic guideline, Table 1, undisplaced or
  minimally displaced: first appointment "Within 7 days post-immobilisation with x-ray"; then "At 6
  weeks post-immobilisation. Removal of cast and x-ray out of cast"; "If x-ray findings satisfactory
  and clinical exam normal, discharge"; "Gradual return to sports 4-6 weeks post-removal of cast".
  So two visits: day 3 to 7 (X-ray in cast, position maintained, backslab completed to a
  below-elbow cast), and day 42 (cast off, X-ray healing, discharged, return to sport).
- **Undisplaced distal fibula fracture.** Emergency department guideline (distal tibia and/or fibula
  physeal fractures), isolated undisplaced distal fibula physeal fracture (Salter-Harris I and II):
  "Below-knee cast, non-weight bearing"; "Fracture clinic within 7-10 days with x-ray"; "Salter-Harris
  type I distal fibula fractures are the most common ankle fractures". Fracture clinic guideline:
  first appointment 7-10 days; then "4 weeks for clinical and x-ray review", "Remove cast and
  commence weight bearing as tolerated". So two visits: day 7 to 10 (X-ray, position maintained,
  below-knee cast, non-weight bearing), and day 28 (cast off, X-ray, weight bearing as tolerated,
  discharged).

The day of each first visit is drawn evenly in its range and moved to a working day; the later
visit is that many days after the referral, moved to a working day. Every referred child attends
(a judgement: non-attendance is not drawn). Each visit's X-ray shows the position maintained, and
the later one healing (a judgement: these are undisplaced fractures; RCH's one in ten that lose
position is of complete fractures generally, and loss of position is a non-goal).

The maintainer's answers to the three questions this section asked (letters after each visit,
the ankle's discharge, its return to sport) are under "Decided".

### The letter

A new module `cohort/child_letters.py`: `fracture_letters(rng, record, zone, as_of, cfg)` returns
the letters as `Document`s; `draw_child` calls it last, with `stream(seed, "child", index,
"letters")`, and adds them to the record's documents. A sketch:

```
Fracture Clinic, Synthetic Children's Hospital NSW
14 March 2025

Dr Anna Lee
Synthetic Family Practice

Dear Dr Lee,

Re: Mia Nguyen, DOB 2 May 2015

Thank you for referring Mia, whom we saw today with an undisplaced fracture of the distal radius,
seen by you on 3 March 2025 and placed in a below-elbow backslab on 6 March 2025.

X-ray in plaster: position maintained.

Management: backslab completed to a below-elbow cast, to stay on for 6 weeks from 6 March 2025.

Plan:
 - Review in fracture clinic on 17 April 2025, for removal of the cast and an X-ray.

Kind regards,

Dr Sam Patel
Orthopaedic registrar, Fracture Clinic
```

- **Sender:** `CHILDRENS_HOSPITAL = "Synthetic Children's Hospital {state}"`, in `child_letters.py`
  (not `identity.py`, which is 539 lines and is not to grow before it is split; it is not a sender of
  `senders()` either, whose order fixes an adult's registrations); the clinic is "Fracture Clinic, "
  and that. One doctor is drawn per fracture and signs each of its letters.
- **Document:** kind `specialist_letter` (so its document codes and `narrate` need no change), specialty "Orthopaedics", title "Fracture clinic letter", id `<patient>-FRX-<n>-<visit>`
  (n the illness's number, as the X-ray's `-IMG-n`), recipient the referring GP, `registration`
  None.
- **HL7:** `hl7_letters.encode_letter` refuses a letter to anyone but the patient's GP
  (`hl7_letters.py:46`) and names `record.gp` in PRD (IR), OBR-16 and PV1. It is changed to name
  `doc.recipient or record.gp`, as `hl7.py` already does for a report; every adult letter's recipient
  is the patient's GP, so an adult's messages are unchanged.
- **Facts:** `fracture` (the finding's key), `first_seen` (the GP's first visit), `referred`, `visit` (1 or 2), `xray` (what
  the film showed), `management`, `plan`, `next_visit` (a date, or None at discharge),
  `discharged`.
- **Wording:** each visit's lines (`xray`, `management`, `plan`) in the toml, with `{date}` fields
  filled from the record; marked as judgements built on the RCH lines above.

### Changed and not changed

- New: `cohort/child_letters.py`, `data/child_letters.toml`, `CHILDRENS_HOSPITAL`, tests.
- Changed: `children.py` (one call, a few lines), `spec.py` if parameter files are listed there,
  `hl7_letters.py` (the recipient, three fields and the check).
- Not changed: `acute_visits.py`, `identity.py`, the database's tables and `FORMAT`, `narrate.py`.
- Docs: `cohort.md` ("Children" and "What it does not do yet"), the user guide's children chapter
  and its register of rulings, ROADMAP, HANDOVER. The runbook only if a command changes (none
  expected).

## Tests (first)

- A letter to a GP of the practice other than the child's own is encoded with that GP in PRD,
  OBR-16 and PV1; an adult's letters encode as before.
- A referred ankle and a referred wrist fracture each bring their letters (the visits per fracture
  come from the toml, so a test reads their number there), on the guideline's days,
  to the referring GP, stating the fracture and the dates of the record.
- A missed fracture, a buckle fracture and a film with no fracture bring none.
- A visit on or after the as-of date is not in the record; the first letter's plan still names it.
- Every letter's facts agree with its text (as other documents' tests do).
- The same seed: an adult's files and a child without a referral are unchanged (as issue 75 asks
  of a child's tests).
- Over a cohort large enough to hold referrals (a tolerance from the sample's size), every
  referral has its letters.
- `letters.hl7` and `cohort.sqlite` carry the letters.

## Left to the builder

- The exact wording within the guideline's lines; how many working days a first visit's range
  allows after moving to a working day.
- How the module finds a referral's report (a pure helper over the record's documents).
- Whether the parameter file is read through `spec.parameters()` like the others.

## As built (pull request 77)

As designed, with these calls:

- A clinic visit falls Monday to Friday (`clinic_day`): `working_day` allows a Saturday, which suits a
  GP's visit but not a hospital clinic.
- The hospital's name lives only in `child_letters.toml` (`clinic`), not in a constant.
- The cohort refers only at a result contact (`-ACU-nC`): an injury's review is 5 to 10 days on and its
  film is answered the next working day. The review path (`-ACU-nR`) is kept and tested on a rewritten
  note.
- A letter's facts also hold the `advice` it states. The first visit of the wrist is 2 to 7 days after
  the referral (a judgement within RCH's "within 7 days"); the cast advice is RCH's for a leg cast,
  and a judgement for the wrist.
