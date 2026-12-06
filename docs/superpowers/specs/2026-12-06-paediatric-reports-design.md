# Children, pull request 3: paediatric reports

Status: approved by the maintainer 2026-12-06, with the three rulings recorded under "Decided".

## Intent

Delivery step 3 of `2026-11-30-paediatric-records-design.md`: a child's visits order tests, and the
reports arrive in the feed. A GP reads a child's chart for "new incoming reports, and whether they
answer something a note asked for" (that design, "Intent"); today a child has no report at all, and
ReportTriage's limits for children are weighed against nothing (its HANDOVER: "the generator gives
children no results"). The research is in `research_notes/Children, November 2026/`:
`paediatric_reports.md` (cited below as "the research") and `acute_episodes.md`, sections 2, 3
and 5.

## Goals

- Urinary tract infection, pneumonia, ankle sprain and wrist injury among a child's acute illnesses.
- The tests their visits order, as reports in the feed: urine microscopy and culture, chest X-ray,
  ankle and wrist X-rays, and a full blood count with CRP.
- The HbA1c of a child with type 1 diabetes, where a laboratory reports it to the GP.
- Every numeric result under 18 carries the reference interval and alert limits of the child's age.
- A note says what was sent. A result that calls for action is usually answered by a note that
  states it and acts; a few are left open, for a reader to find.

## Non-goals

- Throat swabs and stool cultures (their findings were not researched). Glucose.
- Any new reason for a child's blood test: iron deficiency, coeliac or thyroid screening. So a
  child's kidney function is still measured only in an adolescent monitored as an adult, and
  ReportTriage's child creatinine limits stay nearly untested. A candidate for a later pull request.
- Paediatric intervals for the analytes no child's visit orders here (liver enzymes, lipids,
  thyroid, iron studies). An adolescent monitored as an adult keeps an adult's values and
  intervals for those, as today; alkaline phosphatase, higher in a growing child, is the clearest
  case (#72).
- Referral letters and what a hospital sends back (pull request 4). Identity noise for children.
- Incidental findings planted in a child's report. A comment line on a result ("target HbA1c").
- CRP reported as "<5".

## Anti-goals

- An adult's interval or alert limit on a child's result (the paediatric design's own anti-goal).
- A value in a note or review that the report does not carry, or the reverse.
- A patient aged 19 or over when their history begins whose files differ from today's for the
  same seed.

## Constraints

Those of the paediatric design. In particular: every parameter cites its source or is marked a
judgement; no new module over 500 lines and none of the modules over it grows (`hl7.py`, 604 lines,
needs two new report names: it is split first, in a pull request of its own, a verbatim move);
`reports.py` (466) and `condition_visits.py` (475) take no new code beyond a default argument.

## Approaches

How a child's numeric value is drawn:

- **(a) Chosen: from the printed interval.** A reference interval is the central 95% of healthy
  children of that age, so a healthy child's value is drawn log-normally with the interval's limits
  as its 2.5th and 97.5th centiles; an illness then replaces the analytes it moves (white cells,
  neutrophils, CRP) with a draw from the research's medians and quartiles. Needs no source beyond
  the interval chosen, and a value can never contradict the interval printed beside it. Cost: 5% of
  healthy results fall outside by construction (which is what an interval means), and a child has
  no level of their own from one collection to the next.
- (b) A child's own physiology, as an adult's `Baseline`: levels by age from population studies.
  The Australian study (HAPPI Kids) could not be read, and its full blood count is unpublished.
- (c) The adult `physiology.measure` made age-aware. Rejected by the paediatric design: it would
  move adults.

## Decided by the maintainer, 2026-12-06

**Whose intervals (option A).** The full blood count and urea take SA Pathology's intervals
(PUB-0816 v5, 30 July 2026; the research, 1.3), and the haematology alert limits are SA Pathology's
(the research, section 2). Sodium, potassium and creatinine take the Australasian harmonised
paediatric intervals (Tate et al. 2014; the research, 1.2). Chemistry alert limits stay with the
RCPA-AACB draft position statement the adults use.

**Chest X-ray in pneumonia.** "We generally avoid radiation exposure in children for pneumonia":
a film is for acute respiratory distress of unknown cause, an illness not responding to
treatment, and similar special cases; "perhaps one in 50 of uncomplicated pneumonia cases or
less (rough ballpark from own experience)". So 0.02 of a GP's pneumonia visits order one.

**Results needing action.** "A GP should answer all results needing action - no exception.
Reality however is that some get missed regardless. Percentage unknown to me." So every such
result is meant to be answered, and the share missed is a knob: 0.07, the failures to inform a
patient of an abnormal result among 1,889 such results in 23 United States primary care
practices (Casalino et al., Arch Intern Med 2009;169:1123-9, doi:10.1001/archinternmed.2009.130,
read as an abstract; adults aged 50 to 69, not children, not Australia).

**A child's HbA1c is rare**, and stays so. The exception the maintainer sees, type 2 diabetes
in morbidly obese children from about 10, more of them Aboriginal, is a special case and is not
drawn here (ROADMAP, as a candidate).

## Design

**Intervals by age** (`analytes.py`). An interval's age becomes a number of years that may be a
fraction, so a band can begin at 5 days or 8 months; `by_age` holds every band of the research's
tables 1.2 and 1.3 for haemoglobin, white cells, neutrophils, lymphocytes, platelets, sodium,
potassium, urea and creatinine. The child's bands end at 18 (creatinine at 19, as printed), where
the adult's interval of today begins. Alert limits get bands the same way: under 18, SA
Pathology's for haemoglobin (80 or less from 8 months, higher in the first months), neutrophils,
white cells and platelets, none for lymphocytes (an infant's normal count is above the adult's
alert limit); potassium under 6 months below 3.0 or above the upper reference limit (RCPA-AACB);
sodium unchanged. Designer's calls: the **serum** potassium set (a GP's sample is a serum gel tube,
for which Tate recommends it; SA Pathology itself prints the plasma set); CRP keeps today's
interval of below 5 mg/L at every age (SA prints 0-8, Monash 0-5, neither by age); HbA1c prints
no interval under 18 (SA Pathology prints none). Consequence, intended: an adolescent monitored
as an adult (history begun at 13 to 17) and an adult of 18 get these intervals and limits where
they had the adult's. Their values do not change, but for urea: a patient's usual urea is drawn
within the interval of their age, so one whose history begins under 18 has a child's.

**New presentations** (`acute.toml`). `uti`, `pneumonia`, `ankle_sprain`, `wrist_injury`, with the
weights of `acute_episodes.md`'s table (the sprain's row split between ankle and wrist: a
judgement), their notes, reviews and treatments as that file's sections 3 to 5 give them:
pneumonia amoxicillin 30 mg/kg three times daily; a urinary infection cefalexin or another of the
research's antibiotics; a sprain no medicine. No urinary infection or pneumonia under 3 months: a
GP sends that infant to hospital, as a febrile one.

**Tests** (new `cohort/acute_tests.py`; parameters in `acute.toml`, `[tests]`). Each presentation
names the tests it may order and the share of visits that order each; `draw_tests` decides, from
a stream of its own, what was sent for each illness and what it found. Shares: urine culture 0.95
of urinary infections (judgement on RCH's "collect before antibiotics"); wrist X-ray 0.57 and
ankle X-ray 0.40 (BEACH, Henschke et al. 2014); full blood count with CRP 0.10 of pneumonia (BEACH,
Biezen et al. 2015: pathology for 9.9 of 100) and 0.03 of viral illness (judgement); chest X-ray
0.02 of pneumonia (the maintainer's figure, under "Decided").
What they find, each a judgement built on the research and marked so:

- Urine culture (the research, section 4): a single organism 0.50, no significant growth 0.35,
  mixed growth 0.15 (0.25 under 3 years, 0.08 from 5: clean catch against midstream). Organisms:
  E. coli 0.80, Proteus 0.07, Klebsiella 0.05, Enterococcus 0.03, other 0.05. An E. coli is
  resistant to trimethoprim 0.22, cefalexin 0.08, amoxicillin with clavulanate 0.12, amoxicillin
  0.42 (AURA 2023, all ages). The specimen is midstream urine from 3 years and clean catch below.
- Chest X-ray (section 5): consolidation 0.20, changes of a viral infection 0.25, normal 0.55.
  Every pneumonia has one of the three whether or not a film is taken, and its blood results
  follow it.
- Limb X-ray (section 5): ankle, fracture 0.12; wrist, buckle fracture 0.21, other fracture 0.14.
- Blood (section 6): neutrophils and CRP from the research's table by illness; lymphocytes,
  haemoglobin and platelets from the interval; the white cell count is the neutrophils and
  lymphocytes over 0.9 (the other cells a tenth: a judgement), so the three agree.

**Reports.** The blood count and CRP are an `Episode` like an adult's (panels FBC and CRP), issued
within a day or so; the reference interval and flag are those of the child's age on the day of
collection. The urine culture reuses `reports.urine_culture` with the child's parameters; its
specimen and clinical notes become arguments, defaulting to today's words. Children's X-ray
reports are new renderers in `cohort/child_reports.py`, on the adults' `_imaging`. All are sent
under the practice's record and reach `feed.hl7`, the JSON Lines and `cohort.sqlite` as an
adult's do.

**Notes that follow the result** (`acute_visits.py`). The first note's plan names what was sent.
The paediatric design asks that "a few are left open", so a result that calls for action is
answered most of the time, whether or not a review was planned:

- A report **calls for action** when the organism resists the antibiotic given, or a urinary
  infection left untreated grows one; when a film shows a fracture; or when it shows consolidation
  in a child given no antibiotic.
- Such a report brings a **result contact** on the next working day the child has no other visit,
  for 0.93 of them (under "Decided"): a short note that states the finding and acts. The
  antibiotic is stopped and one the organism is susceptible to written; a buckle fracture is
  splinted; another fracture is referred to the fracture clinic (words only, until pull request
  4). The other 0.07 are left unanswered in the record: the open item a reader, or
  ReportTriage, must find. The contact and its share are drawn with the tests, so no illness or
  planned review moves; these few visits come on top of the calibrated visit rate.
- A report that calls for nothing brings no contact. A planned review on or after the day it was
  issued says what it showed (a clear film, a susceptible organism, no growth); one before it
  says the result is awaited.

Pneumonia's planned review (share and days) is not in the research: the builder reads it from
the Royal Children's Hospital guideline and marks it a judgement.

**HbA1c in type 1 diabetes** (new `cohort/child_monitoring.py`). From diagnosis, 3.4 HbA1c
measurements a year (ADDN 2019), of which 0.2 reach the GP as a laboratory report (judgement: the
clinic measures most at the point of care). The child's usual level is drawn around the mean of
their age (58, 62 and 66 mmol/mol under 10, at 10 to 14 and at 15 to 17; SD 14; judgements built
on ADDN 2019), and each measurement varies about it. Reported in both units, as an adult's.
With type 1 diabetes at its true prevalence (one child in about 3,000 patients, the maintainer's
choice of 2026-12-05) a default cohort carries almost no such report.

## Changed and not changed

`cohort.sqlite`'s columns do not change: format 9 stays, and ReportTriage needs no change before
this merges; its check is run on a fresh cohort (`finalcheck`). The same seed gives a child other
illnesses than before, since four presentations join the mix. An adult of 19 or over is
byte-identical; a patient under 19 on the adult path has other intervals and flags on the same
values (and another urea).

## Tests (first)

Each band of the interval tables at its edges, and that an adult's interval is today's; alert
limits by age; a drawn healthy value falls outside its interval about 5% of the time (tolerance
from the sample's size); the white cell count agrees with its differential; test shares and
finding shares within tolerance; a child's result never carries an adult's interval; the review
states exactly the report's finding and changes the antibiotic only when the organism resists it;
a review before the report does not state it; a report that calls for action brings a contact
within tolerance of 0.93 and a normal one none; HbA1c only for a child with type 1 diabetes, from
diagnosis, with no interval; no urinary infection or pneumonia under 3 months; a patient of 19 or
over at the start of their history is unchanged for a seed.

## Left to the builder

- The PBS items and forms of the urinary infection's medicines, read from the Schedule; one whose
  children's form cannot be confirmed is left out and its share goes to cefalexin, said so in
  `acute.toml`.
- The wording of notes, reviews and reports (judgements, marked).
- Every value is checked against its source again before it becomes a parameter: the research's
  tables were not proofed cell by cell.
- `docs/cohort.md`, the user guide (chapters 5, 7, 10 and 11), the runbook, ROADMAP and HANDOVER.

## As built (pull request 70)

Where the build differs from the design above:

- A result was always answered in person. Since the maintainer's rulings of 2026-12-06 a result that
  asks for no change in management is told by telephone (below).
- A test's finding is drawn with its issue time (`Sent.issued`, a date and time), and a review states
  a result only if it was issued before the review began.
- What a visit sends and finds is drawn by `acute_tests.tests_for`, not `draw_tests`.
- A finding's weights by age are `by_age`, not `weights_by_age`; a report's renderer takes the
  test's table as well as the finding.
- Blood is collected on the next working morning, not on the day of the visit: the visit's time of
  day is not known when the collection is drawn.
- The key of trimethoprim with sulfamethoxazole is `"trimethoprim + sulfamethoxazole"`, the
  spelling of an uncoded combination in `cohort.toml`.
- Limb injuries are drawn from 24 months, and a child tells their own symptoms from 36 months, 60
  since the rulings (`tells_from_months`; a younger child's history is `history_young`): both
  judgements, added after reading sample notes of a 10-month-old with a scooter injury and a
  4-month-old with pain on passing urine.
- `hba1c_episodes` takes the practice's time zone.

## After the maintainer's answers of 2026-12-06

The maintainer answered the seven questions pull request 70 asked (the guide's chapter 10 records
each). Built on them:

- A wrist film's fracture follows the age (`by_age` on both findings): a buckle (torus) fracture is
  the younger child's. Research note, section 8.
- A result that asks for no change in management is seldom told (about 1 in 20), and then by
  telephone: an encounter by `telehealth` with the GP who sent the test, and a note `-ACU-nT`
  (`[results].told`).
- The requester of a test is the GP the child saw: the recipient of a narrative report,
  `Episode.requested_by` for blood, and `collection.requested_by_id` in database format 10 (issue
  73). ReportTriage's `DATABASE_FORMATS` gains 10 in its pull request 129.
- The carer's account runs to 60 months (`tells_from_months`).
- A blood result at an alert limit stated and not acted on, and an antibiotic started for a
  consolidation even where the review finds the child better, stay as built.
