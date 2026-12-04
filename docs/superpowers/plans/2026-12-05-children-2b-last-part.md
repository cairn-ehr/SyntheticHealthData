# Children 2b, last part: type 1 diabetes, severe asthma, at-risk influenza — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development
> (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use
> checkbox (`- [ ]`) syntax for tracking.

**Goal:** A child may have type 1 diabetes with insulin and GP reviews; asthma may be severe, with
the Handbook's level 3 medicines; a child with either is given yearly influenza doses.

**Architecture:** Each is an addition to what is there: a `[conditions]` entry with a
`[treatment]`, a flag on `Course`, regimens marked `severe`, and a `risks` argument to
`draw_immunisations`. No new module: every file touched stays under 500 lines.

**Tech Stack:** Python 3.11+, uv, pytest, ruff, mypy strict. TOML parameter files.

**Spec:** `docs/superpowers/specs/2026-12-05-children-2b-last-part-design.md`

## Global Constraints

- Gates before every commit: `uv run ruff check && uv run ruff format --check && uv run mypy &&
  uv run pytest -q`. Baseline: 443 passed, 2 deselected.
- Every value in `data/child_conditions.toml`, `data/children.toml` and `data/immunisation.toml`
  cites its source (the research note's section) or is marked a judgement. None is tuned to a test.
- `cohort.sqlite`'s columns do not change: `FORMAT` stays 9.
- No draw of an existing stream moves for a child without asthma, type 1 diabetes or a risk.
- `condition_visits.py` is 463 lines and `immunisation.py` 344: both stay under 500.
- Pure functions; docstrings a junior contributor can follow; lines to 100 columns.

## Review Focus

- A child at risk and under 5 is offered one season's dose once, at the higher uptake, not twice.
  (Task 3 test.)
- Asthma in remission before a season opens brings no at-risk dose that season. (Task 3 test.)
- A condition diagnosed after the season opened waits for the next season. (Task 3 test.)
- A severe child's step at 2 before the history is made with no visit, and none is made after the
  asthma resolved. (Task 2 test.)
- A cohort without children, and an adult of any cohort, is byte-identical
  (`test_without_children_the_cohort_is_what_it_was`, existing; run in Task 4).

---

### Task 1: Type 1 diabetes

**Files:**
- Modify: `synthetichealthdata/data/child_conditions.toml`, `synthetichealthdata/cohort/condition_visits.py`
  (`_medicine`, the `plan.medicine` branch), `synthetichealthdata/data/cohort.toml` (the comment at
  `[medicines.insulin]`: type 1 is not modelled *in adults*)
- Test: `tests/test_child_conditions.py`, `tests/test_condition_visits.py`

**Interfaces:**
- Produces: `[conditions.type_1_diabetes]` (last in the file), `treatment = "type_1_diabetes"`;
  `[medicines.insulin_pump]`, `[medicines.insulin_glargine]` with `with = ["insulin_aspart"]`,
  `[medicines.insulin_aspart]`, all `drug_class = "insulin"`, no `strength`.

Values: prevalence `[[0, 5, 0.0003], [5, 10, 0.0012], [10, 15, 0.0028], [15, 18, 0.0040]]`; onset
`[[0.5, 0.0], [5, 0.000667], [10, 0.001733], [15, 0.003867], [18, 0.004133]]`; `boys = 1.05`;
`icd11_entity = "1651053999"`; treatment `share = 1.0`, `medicines = { "0" = { insulin_pump = 0.4,
insulin_glargine = 0.6 }, "5" = { insulin_pump = 0.5, insulin_glargine = 0.5 } }`; reviews 0.5 in
all four bands; PBS glargine 11815W, aspart pens 12254Y, pump (aspart cartridges) 8435Y; forms
"Injection 100 units per mL, 5 x 3 mL pen devices" / "... cartridges".

- [ ] **Step 1: failing tests.** `test_the_curves_meet_the_cited_prevalence` already runs over every
  condition. Extend `test_the_condition_parameters_are_whole`: `with` names medicines. New in
  `test_condition_visits.py`:
  `test_type_1_diabetes_brings_insulin_by_regimen_and_reviews(children)`: over seeds 0-39, a
  10-year-old's `Course("type_1_diabetes", onset, None)` four years before `as_of` gives either
  `{"insulin aspart"}` (directions naming the pump) or `{"insulin glargine", "insulin aspart"}`, both
  regimens seen, every entry started at onset with `strength is None` and a PBS code; a diagnosis
  note whose `facts["plan_medicines"]` start each; review notes at about 0.5 a year (between 40 and
  120 over the 40 records × 4 years) each continuing the insulin.
- [ ] **Step 2:** run them: fail with `KeyError: 'type_1_diabetes'`.
- [ ] **Step 3:** the TOML entries and notes (`[notes.type_1_diabetes.diagnosis]`, `.review`), then
  in `condition_visits.py` `m.get("strength")` and begin a medicine's `with` beside it.
- [ ] **Step 4:** the two test files pass.
- [ ] **Step 5:** commit "Children: type 1 diabetes with insulin and GP reviews".

### Task 2: Severe asthma

**Files:**
- Modify: `synthetichealthdata/cohort/child_conditions.py` (`Course`, `draw_course`, `draw_courses`,
  `asthma_medicines`), `synthetichealthdata/cohort/condition_visits.py` (`regimen`, the forced
  reviews), `synthetichealthdata/data/child_conditions.toml`
- Test: `tests/test_child_conditions.py`, `tests/test_condition_visits.py`

**Interfaces:**
- Produces: `Course.severe: bool = False` (last field);
  `asthma_medicines(rng, years, cfg, severe=False) -> list[str]`; `[conditions.asthma] severe = 0.2`;
  each regimen may carry `severe = true`.

Regimens (shares among the children of one severity): 1-5 and 6-11 `reliever_only` 0.625, inhaled
steroid 0.3, montelukast 0.075; 12-17 `as_needed` 0.75, `inhaled_steroid` 0.25. Severe, share 1.0
each: 1-5 `["salbutamol", "fluticasone_50", "montelukast_4"]`; 6-11 `["salbutamol",
"fluticasone_salmeterol"]`; 12-17 `["budesonide_formoterol_maintenance"]`.
`[medicines.fluticasone_salmeterol]`: drug "fluticasone propionate + salmeterol", class `ics_laba`,
form "Pressurised inhalation 50 micrograms-25 micrograms per dose, 120 doses", strength "50/25
micrograms/dose", PBS 8517G, "2 puffs via spacer twice daily".

- [ ] **Step 1: failing tests.**
  `test_a_fifth_of_children_with_asthma_have_it_severe`: 40,000 `draw_courses`; the severe share of
  asthma courses is 0.2 within three standard errors; no other condition is severe.
  `test_severe_asthma_takes_the_level_3_regimen_of_its_age`: exact lists at 1 (no montelukast), 3,
  8 and 14.
  `test_the_regimen_shares_overall_are_the_handbooks`: weighting severe 0.2, reliever only is 0.5
  under 12, and at 12-17 the shares are 0.6, 0.2, 0.2.
  Change the regimen-share assertion of `test_the_condition_parameters_are_whole` to sum to 1.0
  within each severity.
  `test_a_severe_child_is_stepped_up_to_montelukast_after_two(children)`: severe asthma from 1.2
  years; with the history starting at 1 a review between 2 and 2.3 years starts montelukast 4 mg;
  with the history starting at 4 montelukast started between 2 and 2.3 with no note before 4; with
  the asthma resolved at 1.8 there is no montelukast.
- [ ] **Step 2:** run: fail (`Course` has no `severe`).
- [ ] **Step 3:** implement. `severe` is `w < c.get("severe", 0.0)`: the draw that decides a food
  allergy's device. `asthma_medicines` draws among the regimens of the severity and leaves out a
  medicine with `from_years` above the child's age. `condition_visits` passes the asthma course's
  `severe` and forces a review of reason "step" after the second birthday of a severe child.
- [ ] **Step 4:** both test files pass, and `tests/test_acute.py tests/test_acute_visits.py`.
- [ ] **Step 5:** commit "Children: severe asthma and its level 3 medicines".

### Task 3: Influenza for children at risk

**Files:**
- Modify: `synthetichealthdata/cohort/child_conditions.py` (new `influenza_risks`),
  `synthetichealthdata/cohort/immunisation.py` (`draw_immunisations`, `_draw_influenza`),
  `synthetichealthdata/cohort/children.py` (`draw_child`: courses before immunisations),
  `synthetichealthdata/data/child_conditions.toml` (`influenza_uptake`),
  `synthetichealthdata/data/immunisation.toml` (`two_doses_under_days_at_risk = { "2015" = 3287 }`)
- Test: `tests/test_immunisation.py`, `tests/test_child_conditions.py`, `tests/test_children.py`

**Interfaces:**
- Consumes: `Course.severe` (Task 2), `[conditions.type_1_diabetes]` (Task 1).
- Produces: `Risk = tuple[date, date | None, float]` (from, until, uptake a season);
  `influenza_risks(courses: Sequence[Course], cfg: dict[str, Any]) -> list[Risk]`;
  `draw_immunisations(..., rows, risks: Sequence[Risk] = ())`.
  `[conditions.asthma] influenza_uptake = 0.4` (read only where the course is severe),
  `[conditions.type_1_diabetes] influenza_uptake = 0.6`.

- [ ] **Step 1: failing tests.**
  `test_influenza_risks_are_severe_asthma_and_type_1_diabetes`: mild asthma and eczema give none;
  severe asthma `(onset, resolved, 0.4)`; diabetes `(onset, None, 0.6)`.
  `test_a_child_at_risk_is_offered_influenza_at_any_age`: 3,000 children born 2012-2016, at risk
  from 2020-01-01 at 0.6, end 2026-11-01: doses at 5 years and over in 0.6 of the seasons 2020 to
  2026 (within three standard errors, among children who take vaccines); at most `[1, 2]` a
  season; two doses only in the first season and under 9 years; none before 2020 past 5 years.
  `test_a_risk_changes_nothing_else`: the same seed with and without a risk gives the same doses
  other than influenza, and without a risk the same as today (`risks=()`).
  `test_a_risk_must_be_open_when_the_season_opens`: a risk from 2024-05-01 gives a 7-year-old no
  2024 dose; a risk ended 2023-12-31 none in 2024; uptake 1.0 makes both seasons either side
  certain for a child who takes vaccines.
  `test_under_five_the_higher_uptake_is_offered_once`: at risk at 1.0 from birth, every season
  from 6 months has exactly one first dose.
  In `test_children.py`: `test_only_children_at_risk_have_influenza_past_five(mixed)`: every
  influenza dose given at 5 years 28 days or older belongs to a child with type 1 diabetes or
  asthma on record.
- [ ] **Step 2:** run: fail (`influenza_risks` not defined; unexpected argument `risks`).
- [ ] **Step 3:** implement. In `_draw_influenza` a season is drawn where the routine window is
  open or a risk covers the day the child's season opens (`from <= opens`, `until` absent or
  later); the window then runs to the season's end, the uptake is the higher of the two, and the
  two-dose age is `two_doses_under_days_at_risk`'s. The draws of a season are those of today, in
  today's order.
- [ ] **Step 4:** `uv run pytest -q tests/test_immunisation.py tests/test_children.py
  tests/test_child_conditions.py tests/test_nurse_visits.py` pass.
- [ ] **Step 5:** commit "Children: influenza for the medically at risk".

### Task 4: Documents, gates, pull request

**Files:**
- Modify: `docs/cohort.md` ("Children", "What it does not do yet"), `docs/user/generation/07-children.md`,
  `09-sources.md` (if a source is new), `10-rulings.md` (the three rulings of 2026-12-05 and the
  judgements owed), `11-limitations.md`, `docs/HANDOVER.md`, `docs/ROADMAP.md`, the header comment
  of `child_conditions.toml`, the module docstrings of the three modules.

- [ ] **Step 1:** grep the docs for "type 1", "severe asthma", "treatment levels 3", "at-risk",
  "Bruno's persistence", "443" and bring each in step; HANDOVER and ROADMAP under 500 lines.
- [ ] **Step 2:** all four gates; record the new test count in HANDOVER.
- [ ] **Step 3:** draw a cohort twice with one seed (`uv run python -m synthetichealthdata.cohort`
  as the runbook says) and compare the content digests; look at one child with type 1 diabetes and
  one with severe asthma in `cohort.sqlite`.
- [ ] **Step 4:** commit, push, open the pull request to `main` (refs #20; does not close it).
