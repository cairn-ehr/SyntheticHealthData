# Children, pull request 2b, last part: type 1 diabetes, severe asthma, at-risk influenza

## Intent

Finish the childhood conditions of `2026-11-30-paediatric-records-design.md` (delivery step 2): a
child may have type 1 diabetes, which ReportTriage's child HbA1c rules need (the results themselves
come with pull request 3); asthma may be severe; and a child with either is given the yearly
influenza dose the NIP funds for medically at-risk children. The research is
`research_notes/Children, November 2026/childhood_conditions.md`, sections 1, 2, 4 and 5.

## Approaches

- **(a) Chosen.** Follow what is there: a condition is a course drawn from an onset curve
  (`child_conditions.py`), its medicine a `[treatment]`, its visits `condition_visits.py`'s.
  Severity is a property of the child's asthma, drawn with the course, so the immunisations
  (drawn before the visits, from their own stream) can read it.
- (b) Severity read from the regimen drawn at each age band: the regimen is drawn with the visits
  and again at 6 and 12, so a child would be at risk in some years and not in others.
- (c) A module of its own for type 1 diabetes, as the adults' conditions have: nothing in it would
  differ from a course with a treatment.

## Decided by the maintainer, 2026-12-05

- **Severe asthma's medicines** (Asthma Handbook, level 3 under 12, level 2 from 12): at 1-5
  salbutamol, fluticasone propionate 50 micrograms 2 puffs twice daily and montelukast 4 mg (the
  inhaled steroid alone under 2); at 6-11 salbutamol and fluticasone propionate with salmeterol
  50/25 micrograms (PBS 8517G), 2 puffs twice daily via spacer; at 12-17 budesonide with formoterol
  200/6 as maintenance and reliever, which only a child with severe asthma then takes.
- **Type 1 diabetes's insulin**, drawn at diagnosis by age and kept: an insulin pump with insulin
  aspart alone, or insulin glargine and insulin aspart pens. No dose is written, as for an adult's
  insulin. Diagnosed in hospital; the GP's note records it. (The pump's share, 0.4 under 5 and 0.5
  from 5, and the 0.5 GP reviews a year are the research's suggestions: judgements, still owed.)
- **True prevalence**: about one child in a cohort of 3,000 patients has type 1 diabetes. No knob.

## Design

**Type 1 diabetes** (`[conditions.type_1_diabetes]`, last in the file, so no earlier draw moves).
The research's prevalence by age band (0.0003, 0.0012, 0.0028, 0.0040; AIHW 2021, a judgement
between its published bands); no remission; the onset curve derived to meet it, from 6 months (a
judgement of shape); boys 1.05 times girls (NDR 2000-11). ICD-11 entity 1651053999 (5A10), read
from Wikidata on 2026-12-05 as eczema's was. `[treatment.type_1_diabetes]`: share 1.0, the regimen
by age at diagnosis; a medicine may name others always taken `with` it (glargine with aspart).
PBS items 11815W, 12254Y (pens) and 8435Y (cartridges, for the pump: no vial item was read),
their wording read on pbs.gov.au on 2026-12-05. Reviews 0.5 a year at every age (section 5); notes
for diagnosis and review. Not drawn: who writes the insulin script (the research's 0.7 from the
hospital), a change from pens to a pump, pump consumables, HbA1c, the clinic's letters.

**Severe asthma.** `[conditions.asthma] severe = 0.2` (the research's judgement, section 4); a
course carries `severe`, decided by the draw a food allergy uses for its adrenaline device, so no
stream shifts. A regimen is marked `severe = true` or not, and a child draws among those of their
severity. The shares of the others are rescaled so that the file's totals hold (half of children
under 12 on a preventer; at 12-17 as needed 0.6, maintenance and reliever 0.2, inhaled steroid
0.2): derived, no new judgement. A medicine not yet given at the child's age is left out of the
regimen (today the whole regimen is swapped for the band's first, which comes to the same for the
regimens there are); a severe child is stepped up to montelukast at a review after the second
birthday. Not drawn: treatment levels 4 and 5, more flares in severe asthma, a severity that
changes.

**Influenza for at-risk children** (`immunisation.py`). `draw_child` draws the courses first and
passes the periods at risk: severe asthma while current, type 1 diabetes from diagnosis, each with
its uptake (0.4 and 0.6 a season, the research's judgements, section 4). A child at risk on the
day their season opens is offered a dose at any age from 6 months, at the higher of the routine
uptake (under 5) and the condition's; two doses in the first season under 9 years, which stays the
rule for a risk condition in 2026 (Handbook, September 2026). Seasons from 2019 and the brands of
the routine doses (the brands for 5 to 17 were not researched: a judgement). The nurse's visit and
note follow as for any practice dose. Not drawn: the unfunded pneumococcal dose, seasons before
2019.

## Not changed

`cohort.sqlite`'s columns (format 9 stays), the HL7 feed, any adult. The same seed gives other
medicines to children with asthma and other influenza doses to those at risk.

## Tests (first)

The curve meets the cited prevalence; the severe share; the regimens by age and severity, and that
the overall shares are the file's; the step at 2; insulin by regimen and the notes' facts; at-risk
doses by age, season, uptake and number; a child not at risk keeps every dose they had.

## Left to the builder

The wording of the notes and directions (judgements, marked); where the uptake figures live.
