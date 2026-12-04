# ADHD calibration to dispensing: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The share of children on an ADHD medicine by age matches Wood et al.'s 2021 dispensing,
so that diagnosis and starts are no longer front-loaded at 4 and 5 (issue 63).

**Architecture:** A pure function `treated_at` beside `prevalence_at` gives the share on a
medicine at an age from the curves; a test holds it to Wood's bands. The curves in
`child_conditions.toml` are refitted offline (non-negative least squares on onset increments) and
the stopping is extended past 5 years at a constant rate. No generator code changes: the draws
already follow the curves.

**Tech Stack:** Python 3.11+, pytest, TOML data; scipy and numpy only in the offline fit, run with
`uv run --with scipy --with numpy`, never added to the project.

**Spec:** `docs/superpowers/specs/2026-12-05-adhd-calibration-design.md`

## Global Constraints

- Targets, per 1000 on a stimulant (Wood et al., Med J Aust 2023, Box 1 and 2): boys 0-6 7.3,
  7-12 72.6, 13-18 57.2; girls 0-6 2.15, 7-12 25.9, 13-18 26.5. Bands are ages [0,7), [7,13),
  [13,19).
- Held fixed: `[treatment.adhd]` `share = 0.75`; Bruno's 5-year stopped shares 0.36 (start 0-5),
  0.31 (6-12), 0.81 (13-17); the medicine shares at 7-12 and 13-18.
- Stopping after 5 years: persistence at 10 = persistence at 5 squared, so stopped at 10 years is
  0.5904 (band "0") and 0.5239 (band "6"); band "13" unchanged.
- Onset: none before 3; a curve for each sex.
- Never tune a value to pass a test; every value cites its source or is marked a judgement.
- The adult digest in `tests/test_children.py` must not move.
- Line width 100 (code, cohort.md, TOML); HANDOVER and ROADMAP run to about 110.

## Review Focus

- A child diagnosed at 13-17 is still under Bruno's 5-year curve alone: `treated_at` and the draws
  must agree for starts after 13 (covered by the unit test's band lookup and the Wood test's
  13-18 band).
- The cohort-level ADHD test (`test_adhd_is_diagnosed_and_treated_at_the_curves_rates`, seed 12)
  must still pass on seeds 1-30 with the new curves: Task 2, step 6.
- Wood's 0-6 band includes 6-year-olds: under-6 medicine limits must not empty the youngest band
  (Task 3 stops if they would).
- `test_the_curves_meet_the_cited_prevalence` reads ADHD's `prevalence`: it must be the new curve's
  output, not the old figures.
- The existing `test_adhd_treatment_follows_its_table` asserts 0.31 stopped within 5 years at 8:
  the extension starts after 5 years, so it must still pass unchanged (its comment "none later"
  changes).

---

### Task 1: `treated_at`, the share on a medicine at an age

**Files:**
- Modify: `synthetichealthdata/cohort/child_conditions.py` (after `prevalence_at`)
- Test: `tests/test_child_mental_health.py`

**Interfaces:**
- Produces: `treated_at(c: dict[str, Any], t: dict[str, Any], sex: str, years: float) -> float`:
  `c` a `[conditions]` entry, `t` its `[treatment]` entry. The share of children of `years` on the
  medicine: for each onset increment at age `s` (steps of 0.01, as `prevalence_at`), times
  `t["share"]`, times `1 - at(by_age(t["stops"], s), years - s)`. Factor 1 (ADHD has no `boys`).

- [ ] **Step 1: Write the failing test**

```python
def test_treated_at_follows_onset_share_and_stopping() -> None:
    c = {"onset": [[4, 0.0], [5, 0.1]]}
    t = {"share": 0.5, "stops": {"0": [[0, 0.0], [5, 0.5]]}}
    assert treated_at(c, t, "male", 3.9) == 0
    assert treated_at(c, t, "male", 5.0) == pytest.approx(0.1 * 0.5 * (1 - 0.05), rel=0.02)
    assert treated_at(c, t, "male", 10.0) == pytest.approx(0.1 * 0.5 * 0.5, rel=0.01)
```

- [ ] **Step 2: Run it to see it fail**

Run: `uv run pytest -q tests/test_child_mental_health.py -k treated_at`
Expected: ImportError, `treated_at` not defined.

- [ ] **Step 3: Implement `treated_at` in `child_conditions.py`**, with a docstring saying it is
  what `draw_treatment` gives over many children diagnosed on the onset curve.

- [ ] **Step 4: Run it to see it pass**, then `uv run ruff check && uv run mypy`.

- [ ] **Step 5: Commit** `child_conditions.py` and the test: "treated_at: the share on a
  medicine at an age".

### Task 2: Refit the onset and extend the stopping

**Files:**
- Modify: `synthetichealthdata/data/child_conditions.toml` (`[conditions.adhd]` `prevalence`,
  `onset` and their comments; `[treatment.adhd]` `stops` and its comment)
- Test: `tests/test_child_mental_health.py`

**Interfaces:**
- Consumes: `treated_at` (Task 1).

- [ ] **Step 1: Write the failing test**

```python
WOOD = {  # per child on a stimulant, 2021 (Wood et al., Med J Aust 2023, Box 1 and 2)
    "male": [(0, 7, 0.0073), (7, 13, 0.0726), (13, 19, 0.0572)],
    "female": [(0, 7, 0.00215), (7, 13, 0.0259), (13, 19, 0.0265)],
}

@pytest.mark.parametrize("sex", ["male", "female"])
def test_adhd_medicine_meets_dispensing_by_age(sex: str) -> None:
    c, t = CFG["conditions"]["adhd"], CFG["treatment"]["adhd"]
    for low, high, rate in WOOD[sex]:
        ages = [low + (high - low) * (i + 0.5) / 60 for i in range(60)]
        mean = sum(treated_at(c, t, sex, a) for a in ages) / len(ages)
        assert mean == pytest.approx(rate, rel=0.15), (low, high)
```

- [ ] **Step 2: Run it to see it fail**

Run: `uv run pytest -q tests/test_child_mental_health.py -k dispensing`
Expected: FAIL for boys at 0-7 (about 0.012 against 0.0073).

- [ ] **Step 3: Set `stops`** to `{ "0" = [[0, 0.0], [5, 0.36], [10, 0.5904]], "6" = [[0, 0.0], [5,
  0.31], [10, 0.5239]], "13" = [[0, 0.0], [5, 0.81]] }`, the comment saying: Bruno's 5-year
  figures; after 5 years the same rate, persistence at 10 the square of that at 5, a judgement of
  shape (spec, Goals); starts at 13-17 are adults 5 years on.

- [ ] **Step 4: Fit the onset offline** with a scratch script (not committed), for each sex:
  increments `d_k >= 0` for years [k, k+1), k = 3..18, uniform within the year; band means of the
  on-medicine share as in `treated_at` with the new `stops`; minimise
  `sum((A d / b - 1)^2) + (3 * second differences of d)^2` with `scipy.optimize.lsq_linear`,
  bounds (0, inf). Write `onset` as the cumulative curve at the integer knots from 3, rounded to
  4 decimals, dropping trailing knots that repeat the last share. Expected (throwaway of
  2026-12-05): boys about 3.1% diagnosed by 6, 13.3% by 10, 14.2% by 13; girls 0.9%, 4.5%, 5.9%,
  6.1% by 17; every band within 1%.

- [ ] **Step 5: Set `prevalence`** to `_mean` of the new curve over the existing bands ([5,10],
  [10,15], [15,18]), 3 significant figures, and rewrite the ADHD comment: the curve is fitted to
  Wood's on-medicine bands with the 0.75 and the stopping; the diagnosed share is the fit's
  output (derived); the "three figures" note and the 5.0%/2.0% figures go. Keep the ICD-11 lines.

- [ ] **Step 6: Run the tests**: `uv run pytest -q tests/test_child_mental_health.py
  tests/test_child_conditions.py tests/test_children.py` pass (the adult digest unchanged). Then
  rerun the seeds 1-30 check of the two cohort-level tests in `test_child_mental_health.py`
  (`SPEC` replaced by seed): no failures. Update the comment of
  `test_adhd_treatment_follows_its_table` ("none later" becomes "the rest after 5 years").

- [ ] **Step 7: Commit** the TOML and tests: "ADHD: onset and stopping calibrated to 2021
  dispensing (issue 63)".

### Task 3: The medicines a child may start before 6

**Files:**
- Modify: `research_notes/Children, November 2026/childhood_conditions.md` (a row in section 2)
- Modify: `synthetichealthdata/data/child_conditions.toml` (`[treatment.adhd]` `medicines`)
- Test: `tests/test_child_mental_health.py`

- [ ] **Step 1: Read the age limits** of methylphenidate, lisdexamfetamine, dexamfetamine and
  atomoxetine: the PBS restriction text (pbs.gov.au, the items in the research note's PBS row) and,
  where the PBS is silent, the TGA product information. Record each limit, its source and date as a
  row in section 2 of the research note. If no medicine may be started before 6, stop and ask the
  maintainer: the model starts a medicine at diagnosis, so it would need a delay.

- [ ] **Step 2: Write the failing test** `test_no_adhd_medicine_is_started_below_its_age`: 20,000
  `draw_treatment` draws at 4 years (`_draws("adhd", 4, "NSW")`); every medicine started is in the
  set the research row allows under 6; at 8 the shares stay those of 7-12.

- [ ] **Step 3: Run it to see it fail** (lisdexamfetamine or atomoxetine drawn at 4, if the
  research excludes them).

- [ ] **Step 4: Split `medicines`** into `"0"` (the allowed ones, their 7-12 shares renormalised, a
  judgement), `"6"` (7-12's shares) and `"13"`; the comment cites the research row.

- [ ] **Step 5: Run** `uv run pytest -q tests/test_child_mental_health.py tests/test_children.py`:
  pass.

- [ ] **Step 6: Commit** the research note, TOML and test: "ADHD: no medicine started below its
  listed age".

### Task 4: Docs, gates and the pull request

**Files:**
- Modify: `docs/cohort.md` (the ADHD paragraph in Children; the decision owed in What it does not
  do yet), `docs/HANDOVER.md`, `docs/ROADMAP.md`

- [ ] **Step 1: Regenerate the figures** cohort.md quotes for ADHD (5,000 patients, seed 1: the
  children diagnosed and on a medicine) and write them in; drop the "three figures cannot all
  hold" decision from cohort.md, HANDOVER item 3 and ROADMAP's Decisions owed; add a ROADMAP done
  line naming #63. Reflow each touched paragraph.

- [ ] **Step 2: Gates**: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run
  pytest -q`, each judged by its exit code; update HANDOVER's test count to the new total.

- [ ] **Step 3: ReportTriage**: the cohort's documents change, so run the finalcheck skill's
  ReportTriage check (300 patients, seed 1): every message read, none rejected.

- [ ] **Step 4: Commit and push**; open the pull request with base `child-mental-health`, its body
  starting "Closes #63." and naming pull request 61 as a merge-order dependency.
