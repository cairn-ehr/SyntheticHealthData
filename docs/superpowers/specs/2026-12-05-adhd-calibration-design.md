# ADHD: onset and medicine curves calibrated to dispensing (issue 63)

## Intent

A child's ADHD is diagnosed, and its medicine started, at the ages Australian records show. Today
the onset curve, derived to meet the research's "boys 5-9 6%", diagnoses most boys by 6, so most
medicine starts are at 4 and 5 (#63). The share of children on a medicine by age should match the
only age-banded national figures: stimulant dispensing in 2021, per 1000 (Wood et al., *Med J
Aust* 2023, Box 1 and 2):

| | 0-6 | 7-12 | 13-18 |
|---|---|---|---|
| Boys | 7.3 | 72.6 | 57.2 |
| Girls | 2.15 | 25.9 | 26.5 |

## Approaches

- **(a) Chosen by the maintainer, 2026-12-05.** Hold the 0.75 started on a medicine and Bruno et
  al.'s persistence at 5 years (64%, 69%, 19% by age at starting). Fit the onset curve of each sex
  and the stopping after 5 years to Wood. The share diagnosed becomes an output of the fit (about
  14% of boys and 6% of girls by 13, against 10% and 3.7% now).
- (b) Hold the diagnosed share at dispensing / 0.75 and fit the 0.75 and the stopping instead: the
  treated share would have to rise above 0.9.
- (c) Fit to dispensing scaled to 2026: needs a growth rate not sourced.

A fit of the onset alone (a throwaway, 2026-12-05) meets girls' three bands but not boys' (65.9
and 61.2 against 72.6 and 57.2): with no stopping after 5 years, boys started at 7 to 10 stay on
through adolescence. So stopping after 5 years is extended too (Goals).

## Goals

- `[conditions.adhd]` `onset`: a curve for each sex, fitted to Wood's three bands, none before 3.
- `[treatment.adhd]` `stops`: Bruno's 5-year figures kept, and stopping continued at the same rate
  after 5 years: persistence at 10 years is persistence at 5 squared (64% to 41% for starts at
  0-5, 69% to 48% at 6-12), a judgement of shape with no free parameter, linear between the
  knots. With it the onset fit meets all six bands within 1% (throwaway, 2026-12-05); a fitted
  10-year knot met them too but asked 91% stopped by 10 years. Starts at 13-17 keep Bruno's
  5-year curve alone: 5 years later they are adults.
- `prevalence` for ADHD becomes the fit's output, marked derived; the "three figures cannot all
  hold" decision owed goes, answered by (a).
- The medicines a child may start before 6: read from the PBS listings or the TGA product
  information, and the youngest band of `[treatment.adhd]` `medicines` restricted to them, with
  the source cited.
- A test holds the share on a medicine in each of Wood's bands, computed from the curves (as
  `prevalence_at` does for diagnosis), to Wood's figures; the cohort test of ADHD counts keeps
  following the curve.

## Non-goals

Scaling to 2026; a medicine restarted after stopping; a second ADHD medicine or guanfacine; dose
titration; any other condition.

## Anti-goals

- A curve tuned to pass a test rather than fitted to the cited figures.
- Any adult changed: the adult digest in `tests/test_children.py` must not move.

## Left to the builder

- **Fit:** non-negative least squares on the onset increments, as for the other derived curves,
  run offline, with a smoothness penalty so the curve has no steps the data do not ask for.
- **Test tolerance:** the band used for other derived curves.
- **Docs:** `cohort.md`, `HANDOVER.md` and `ROADMAP.md` updated; #63 closed by the pull request.
- **Delivery:** branch `adhd-calibration`, off `child-mental-health`, its own pull request, merged
  after pull request 61.
