# Children, pull request 4e: who looks after a child's type 1 diabetes, and what the GP receives

Status: approved by the maintainer on 2026-12-09. The maintainer's rulings of 2026-12-09: the letter states the HbA1c
and the complications screen, abnormal results included; the specialist routes (hospital and private) now, at
national shares; the GP route later; adult intervals where a child's are not found.

## Intent

Delivery step 4 of `2026-11-30-paediatric-records-design.md` is what hospitals and specialists write back to a
child's GP. The fracture clinic (4a), the paediatrician's ADHD letters (4b), the emergency department (4c) and the
ward (4d) are done. This is the last stream: the diabetes team.

A child with type 1 diabetes today has a GP diagnosis note ("type 1 diabetes diagnosed there and insulin
started"), insulin on a pump or on glargine with aspart, GP reviews 0.5 a year, influenza 0.6 a season, and 0.2 of
3.4 HbA1c a year as laboratory reports (`cohort/child_monitoring.py`). The other 0.8, every letter, and every
complications screen are missing. A reader sees a child on insulin whose diabetes is almost unmeasured.

The maintainer, 2026-12-09: in Australia a child's diabetes is looked after by a hospital clinic (often
paediatricians and endocrinologists together), by a private endocrinologist or paediatrician, or by a GP with a
special interest ("I managed most of the paediatric diabetic patients in my own practice"). Each route sends the GP
different documents. GP-managed care "is rare. Perhaps rare enough to leave it to specialists (hospital or
private practice) for now" (the maintainer, 2026-12-09).

## Goals

- Each child with type 1 diabetes is under one **route**, drawn once: `hospital` 0.79, `private` 0.21. These are
  the research's national judgements (0.75, 0.20, GP 0.05;
  `research_notes/Children, November 2026/diabetes_care_routes.md`, section 8) with the GP's share given to the
  other two in proportion (my call). National, not by state (the maintainer, 2026-12-09).
- One **diabetes course** per child: the visits from diagnosis to the end of the history, an HbA1c at each, and
  the complications screen when it falls due. The route decides only which documents the course produces.
- **Hospital clinic:** a letter to the GP after each visit, stating the HbA1c (point of care) and any screen
  results; a share of HbA1c (and the screen's bloods when collected locally) as laboratory reports requested by
  the clinic's doctor and copied to the GP.
- **Private specialist:** HbA1c and the screen's bloods at a community laboratory before each visit, requested by
  the specialist and copied to the GP; a letter after each visit stating them.
- **Abnormal screen results** (the maintainer, 2026-12-09: "abnormal results of screening should be part"), at
  researched rates, stated with the team's action; the record changes where a medicine starts.
- Everything in `cohort.sqlite`, `feed.hl7`, `letters.hl7`, the JSON Lines and `documents/`, as 4a to 4d.

## Non-goals

- The admission at diagnosis (often diabetic ketoacidosis) and its discharge summary; later admissions for
  ketoacidosis or severe hypoglycaemia; hypoglycaemia as events. Each needs structured events of its own.
- A change of regimen (injections to a pump; the maintainer, 2026-12-05: drawn at diagnosis and kept), insulin
  doses (the record writes none), continuous glucose monitoring as a device.
- The shares by state or remoteness (the cohort has no remoteness; the maintainer, 2026-12-09: national for now).
- **The GP route** (a GP with a special interest managing the diabetes): rare, left for later (the maintainer,
  2026-12-09). The research's section 8 and the design's note on it stay for that step.
- A route that changes over time (a teenager who stops attending clinic and is seen by the GP alone).
- Type 1 diabetes in adults, and the hand-over to adult services at 18.
- Psychosocial screening, which the clinic does at least yearly (ISPAD), as a document.

## Anti-goals

- A fact in a letter, report or note that is not in the record. The HbA1c, the screen's results, the weight and
  height, the regimen and the next visit come from the course or the growth record. Nothing comes from a model.
- Two HbA1c series that contradict each other. A laboratory report and a letter stating the same measurement give
  the same value and date.
- A change to an adult's cohort (byte-identical, a test holds it), or to any child without type 1 diabetes.
- A change to who has type 1 diabetes, when, or the regimen: `[conditions.type_1_diabetes]` and
  `[treatment.type_1_diabetes]` are unchanged.

## Constraints

- Every clinical parameter cites a source or is marked a judgement or knob (cohort.md); the maintainer confirms
  judgements on drawn examples in `out/review/`, not parameter lists.
- `condition_visits.py` (401), `reports.py` (474), `acute_visits.py` (452), `ward_stays.py` (432), `ed_visits.py`
  (410) and `hl7.py` (398) must not grow past 500; new code in new modules.
- No two GP visits on one day (#55).
- Rare: about one child in 3,000 patients. Examples need a 20,000-patient draw or more (as 4d's).
- Tests first; the gates of HANDOVER.

## Approaches

1. **One course first, rendered by route** (chosen). A pure function draws the route, the visits, the HbA1c
   values and the screen from a stream of its own. Three small renderers turn it into letters, laboratory reports
   and GP notes. The existing `hba1c_episodes` is replaced by the course's laboratory share.
2. **Letters beside the existing HbA1c draw** (rejected): two unrelated series of HbA1c for one child.
3. **Each route written separately** (rejected): three copies of the schedule that can disagree.

## Design

### The course (`cohort/diabetes_course.py`, new)

`diabetes_course(rng, person, diagnosed, start, as_of, cfg) -> DiabetesCourse`, pure, from
`stream(seed, "child", index, "diabetes")`. `children.py` calls it where it now calls `hba1c_episodes`; the
`"hba1c"` stream is retired. It returns:

- `route`: `hospital` or `private` (`[diabetes_care.routes]`), the first draw of the stream.
- `team`: the doctor who requests and writes (a `Clinician`, drawn once). Hospital: a paediatric endocrinologist
  or paediatrician of the state's children's hospital (`ed_visits.childrens_hospital`'s naming: the builder
  reuses the department's hospital where the child has one). Private: a consultant in private rooms ("Synthetic
  Paediatric Endocrinology, {state}" or a paediatrician's rooms; the split a judgement).
- `visits`: one row per visit from the diagnosis to `as_of`, each with the day, the HbA1c (IFCC, with NGSP
  derived), whether it was measured at the point of care or by a laboratory, the screen tests done that visit and
  their results, the weight and height (from the growth record), and the next visit's day.

The schedule (`[diabetes_care]`, new, in `data/child_conditions.toml` beside `[hba1c]`, or a new
`data/diabetes.toml`: the builder's call):

- **Visits**: `per_year` 3.4 (ADDN, as now), spaced about evenly (an interval drawn around 365.25 / 3.4 days, its
  spread a judgement), the first `first_visit_days` after diagnosis (a judgement, a few weeks).
- **HbA1c**: the existing model unchanged (`mean_by_age`, `between_sd`, `within_sd`, `floor` of `[hba1c]`, shown
  to the maintainer on 2026-12-06: "no change"). A child's own level is drawn once.
- **Where it is measured**: hospital, a laboratory for `to_gp` 0.2 (as now: the 0.2 is now "measured by a
  laboratory and copied to the GP", the rest at the point of care); private, a community laboratory always (a
  judgement: the research found private rooms rarely have point-of-care machines; to confirm); GP, the GP's
  request always.
- **The complications screen** on ISPAD 2022 (Limbert et al., read in full, research notes section 7):
  - at or near diagnosis: thyroid (TSH, free T4) and coeliac serology (tTG-IgA with total IgA), for 0.9 of
    children (McGee 2020: 88.4% and 90.8%), stated in the first letter as the hospital's results;
  - thyroid every 2 years;
  - coeliac serology every 2 to 5 years (an interval a judgement);
  - lipids from 11, repeated every 3 years if normal;
  - urine albumin/creatinine ratio from puberty or 11, whichever is earlier, after 2 to 5 years' duration
    (judgement within it), then yearly;
  - eyes (retinal photography or an optometrist) on the same start, every 2 years: a statement in the letter
    only, never a report;
  - blood pressure at every visit (stated in words, as 4b: "normal for age", until a model by age exists).
  The tests fall due at the first visit on or after the due day (the screen at diagnosis: see "Settled after the
  builder check"). Hospital: the screen's bloods are taken at the clinic (results in the letter), except with the HbA1c's laboratory share. Private: a laboratory report.
- **Abnormal results** (below).

### Abnormal screen results (the maintainer, 2026-12-09)

Drawn at rates researched first (cited, or marked a judgement): coeliac autoimmunity and hypothyroidism in
children with type 1 diabetes (at diagnosis and on later screens), a raised albumin/creatinine ratio, a raised
LDL. A child's thyroid or coeliac state, once abnormal, stays so (later results agree with it). What follows,
the maintainer's approval of the proposal:

- **Hypothyroidism**: the letter starts thyroxine (a dose by weight from a cited source, or the lowest starting
  dose by 4b's rule), and the GP files it as 4b's letters are: the medicine list gains the entry on the filing day,
  and a filing note records it ("as advised"). Later TSH results are on treatment.
- **Positive coeliac serology**: the letter says the child is referred for gastroscopy; no condition is added yet
  (a gastroenterologist's letter and a gluten-free diet are a later step).
- **Raised albumin/creatinine ratio or LDL**: a repeat test at the next visit and advice in the letter; no ACE
  inhibitor or statin.

A result outside its interval is flagged in a laboratory report as any other.

### The laboratory reports (`cohort/diabetes_reports.py`, new, or with the course if it stays small)

An `Episode` per laboratory collection: HbA1c (`HBA1C`), with `TFT`, `LIPIDS`, `ACR` and a new `COELIAC` panel
(tTG-IgA, total IgA) when due. `requested_by` is the team's doctor (hospital or private). The feed
already names the requester in ORC-12 and OBR-16; a specialist requester and the GP as the copy's recipient need:

- MSH-6 the GP's practice (where the copy is delivered), not the requester's;
- OBR-28 (result copies to) naming the GP, where the requester is not the GP.

`hl7.py` is 398 lines: the builder adds this in the smallest way that keeps it under 500, or moves the ORU writer
out verbatim first. `cohort.sqlite` already stores any clinician as `requested_by_id`; whether "copied to" needs a
column, and so a `FORMAT` rise and a ReportTriage `DATABASE_FORMATS` change, is the builder's to check with
`database_schema.py` (avoid it if the requester's practice tells a copy apart).

**Reference intervals by age** for TSH, free T4, lipids, the albumin/creatinine ratio, tTG-IgA and total IgA:
`analytes.py` has adult intervals only for the first four (the gap of #72). Where no child's interval is found,
the adult interval is used, marked so (the maintainer, 2026-12-09: "adult reference intervals until we find
paediatric ones"). Research first, from the sources the maintainer chose on 2026-12-06 for a child's other analytes (AHRIP harmonised intervals, NSW Health Pathology,
RCPA), and from a laboratory's printed tTG-IgA cut-off. A child's HbA1c keeps no interval (SA Pathology prints
none; 2026-12-06).

### The letters (`cohort/diabetes_letters.py`, new)

Hospital and private routes, one letter after each visit before `as_of`. Kind `specialist_letter`, specialty
"Paediatric Endocrinology" (or "Paediatrics" for a paediatrician), title "Diabetes clinic letter", id
`<patient>-DM-<n>`, recipient the child's usual GP, written `letter_days` after the visit (a judgement). A sketch:

```
Diabetes Service, Synthetic Children's Hospital, Qld
14/05/2025

Dr Anna Lee
Synthetic Family Practice

Dear Dr Lee,

Re: Jack Brown, DOB 02/03/2013

Jack was reviewed in the diabetes clinic today with his mother. He uses an insulin pump.

HbA1c 61 mmol/mol (7.7%), measured in clinic today; 58 mmol/mol (7.5%) in February.
Weight 41.2 kg, height 152 cm. Blood pressure normal for age.

Annual screening: TSH 2.1 mIU/L, free T4 14 pmol/L; coeliac serology negative; urine albumin/creatinine ratio
1.2 mg/mmol. Retinal photography due at his next visit.

Plan:
 - Insulin doses adjusted with the family; no change to his prescriptions.
 - Next review in 3 months.

Kind regards,

Dr Sam Wong
Paediatric Endocrinologist
```

The wording variants are in the toml, chosen without a draw where 4b's way allows (by the visit's day), and
marked a judgement. Facts: `visit`, `route`, `hba1c_ifcc`, `hba1c_ngsp`, `measured` (point of care or
laboratory, with the episode's id), `screen` (test, value, flag), `eyes`, `weight_kg`, `height_cm`,
`next_visit`. A letter that changes nothing in the record brings no GP filing note (4b's rule).

### The record (unchanged in shape)

No medicine changes in the normal case: the regimen is kept and the record writes no doses. The diagnosis note
keeps "under the hospital's diabetes team" for the hospital route and gains the private specialist's wording for
the other (`[notes.type_1_diabetes]`). Thyroxine started for hypothyroidism is the one place the record changes.
The GP's diabetes reviews (0.5 a year: influenza, scripts, other problems; Zurynski 2026) stay as on `main`, so
`condition_visits.py` is untouched.

## Changed and not changed

- New: `cohort/diabetes_course.py`, `cohort/diabetes_letters.py` (and `diabetes_reports.py` if needed),
  `[diabetes_care]` and the letter wording in the toml, the `COELIAC` panel and children's intervals in
  `analytes.py`, the research (intervals and abnormal rates) in `research_notes/Children, November 2026/`, an
  examples script `out/review/diabetes_care_examples.py`.
- Removed: `cohort/child_monitoring.py`'s `hba1c_episodes` (its model moves into the course).
- Changed: `children.py` (one call), `hl7.py` (copy-to), `[notes.type_1_diabetes]`, `[medicines]` (thyroxine).
- Same seed: an adults-only cohort is byte-identical; a child without type 1 diabetes keeps every file but the
  clinician numbering in `cohort.sqlite`; a child with it has new HbA1c values, reports, letters and notes.
- Docs: `cohort.md` ("Children", "What it does not do yet"), the user guide's children chapter, sources (ch. 9) and
  chapter 10's register (the rulings of 2026-12-09), ROADMAP, HANDOVER.

## Tests (first)

- The course: the route shares over many draws (tolerance from the sample size); visits from diagnosis at about
  3.4 a year; every visit has one HbA1c, from the child's own level; the screen falls due on ISPAD's schedule by
  age and duration; the same rng gives the same course.
- One series: every HbA1c laboratory report equals a course visit's value and day; every letter's HbA1c is its
  visit's; a letter that cites an earlier HbA1c cites the earlier visit's.
- Routes: hospital letters and a 0.2 share of laboratory HbA1c; private, a laboratory report for every visit and a
  letter.
- Abnormal results: an abnormal thyroid or coeliac state persists; hypothyroidism brings one thyroxine entry
  started on the letter's filing day with a filing note; a positive coeliac serology adds no condition; no ACE
  inhibitor or statin is started.
- Every letter's facts agree with its text; a copied report's OBR-28 names the GP and its requester is not the GP.
- Intervals: a child's TSH, lipids, ACR and coeliac serology carry the interval of the age at collection.
- An adults-only cohort is byte-identical; a child without type 1 diabetes has the same documents.
- `letters.hl7`, `feed.hl7` and `cohort.sqlite` carry it all; ReportTriage's check runs on a cohort with children
  with type 1 diabetes on each route (the `finalcheck` skill).

## Left to the builder

- The module split, the toml file, the visit spacing's spread, `letter_days`, the wording variants.
- How the copy-to reaches `hl7.py` and whether the database needs a column (if it does, `FORMAT` rises and
  ReportTriage must be told).

## Settled after the builder check (my calls, for the maintainer to check)

- **Which hospital.** The hospital route's clinic is at the hospital `ed_visits.childrens_hospital` names for the
  child (the department's and the ward's), so all of a child's hospital documents agree. A children's hospital
  writes as its diabetes service (a paediatric endocrinologist, "Paediatric Endocrinology"); a general hospital
  as its paediatric clinic (a general paediatrician, "Paediatrics"), which the research counts in route 1 (APS,
  Zurynski 2026). The resulting split is shown on the examples.
- **The screen at diagnosis** is the hospital's (the child was diagnosed in hospital on either route): its results
  are stated in the first letter after the diagnosis, as "at diagnosis in hospital" (the first visit follows the
  diagnosis within weeks). Where that letter is before the history's start, nothing states them. No report of it reaches the feed.

## Open for the maintainer (on examples, after the build)

The route shares and the hospital split by kind, the private route's laboratory-only HbA1c, the visit spacing, the
screen's intervals where ISPAD gives a range, the abnormal rates where judged, `letter_days`, and the wording.

## As built

Built on branch `diabetes-letters`, in six tasks. The calls made while building, each ruled by the controller
and recorded in the plan's ledger:

- **The toml.** `data/diabetes.toml`, new, holds `[routes]`, `[private]` (half of private children with an
  endocrinologist: a judgement, as `[routes]` must sum to one), `[visits]` (SD 14 days, first visit 14 to 42
  days, collection 2 to 7 days before: judgements), `[screen]`, `[abnormal.*]`, `[values.*]`, `[thyroxine]` and
  `[letters]` with the wording. `[hba1c]` stays in `child_conditions.toml`, unchanged.
- **The screen's values** (TSH, free T4, lipids, ACR, tTG-IgA, total IgA) are drawn from `[values.*]` and
  `[abnormal.*]`, not by `child_results.healthy` (which wants two-sided intervals); a well or treated child's
  TSH, free T4 and total IgA are drawn again until inside the age's interval, and a subclinical TSH until over
  it. Abnormal is judged on the value drawn, so the letters say "raised" or "above the target", never "over" a
  printed limit.
- **Hypothyroid at diagnosis** (`at_diagnosis` 0.003) is found on the screen at diagnosis and treated from the
  first visit, which confirms it. No figure was found for either reading.
- **Coeliac onset** follows Pham-Short's shares found by 2, 5 and 10 years, every case found by 18 years of
  diabetes (`all_found_by_years`, a judgement). An IgA-deficient child's tTG-IgA stays negative; the letter says
  so and nothing more is done.
- **Thyroxine.** `[medicines.levothyroxine]` has two `steps` (both PBS 2174K, a 50 microgram tablet): 25
  microgram, half a tablet, under 5, and 50 microgram from 5, by the age at the starting visit. A step's
  `strength` is the daily dose, so its line states the dose ("levothyroxine 25 microgram half a 50 microgram
  tablet in the morning"). It is coded as the child's insulin is. Dexamfetamine's half-tablet step (4b) still
  prints the tablet's strength: #88.
- **Intervals by age** apply to every person's result by the age at collection (the rule of 2026-12-06 and
  #72), so an adult's TSH, free T4, lipid or ACR collected under 18 carries the child's interval: the pinned
  adult digest moved by one TSH at 17, and was pinned again.
- **The copy to the GP.** MSH-6 always names the GP's practice; where the requester's practice is another,
  OBR-28 names the GP (OBR-26 and OBR-27 empty), in both profiles. `cohort.sqlite` needs no column: the
  requester's practice tells a copy apart, so `FORMAT` stays 10. A report is issued 4 to 30 hours after the
  collection, a fixed function of its id.
- **The letters** are dated the visit day (not `letter_days` after it) and in the record by 4b's rule: the
  thyroxine letter where its filing day is on or after the history's start, every other where its visit day
  is; a letter may cite a report collected before the start, which the record does not hold. The first letter
  states the screen at diagnosis only if it is in the record. The filing note's GP is drawn as 4b's.
- **Streams.** The course draws on `"diabetes"`, its filing on `"diabetes", "filing"`; the `"hba1c"` stream and
  `child_monitoring.hba1c_episodes` are gone (`ngsp` and the reason stay). The course and its record are drawn
  before the department's and the ward's summaries, which list the child's usual medicines on the day, so that one
  written after a thyroxine start lists it (the final review's fix). A cohort's children without type 1 diabetes
  are unchanged; an adults-only cohort is not byte-identical to `main` (below).
- **The manifest.** Its static "Contains LOINC codes" list gains tTG-IgA (46128-5) and total IgA (2458-8), so an
  adults-only cohort's manifest, and its `content_digest`, differ from `main`'s. With the intervals above, an
  adults-only cohort is not byte-identical to `main`, though the design said it would be.
- **The GP's notes.** `[notes.type_1_diabetes]` is route-neutral for every route ("the diabetes team"), the
  hospital route included: the notes are written before the route is drawn, and `condition_visits.py` stays as it
  is. The design had the hospital route keep "under the hospital's diabetes team".
- **Found and not changed** (the examples' section 3, for the maintainer): no thyroid recheck after the start;
  a subclinical TSH of 5.5 sits inside the interval under 10; no alert limits for TSH or free T4 though SA
  Pathology prints them; a raised ACR's repeat is drawn afresh, so it stays raised only at the base rate.
