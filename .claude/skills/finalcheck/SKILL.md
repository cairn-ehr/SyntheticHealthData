---
name: finalcheck
description: final pre-merge pass on the current PR — review, fix everything, then drive GitHub CI to green
disable-model-invocation: false
allowed-tools: Bash(git *), Bash(gh pr *), Bash(gh run *), Bash(gh issue *), Bash(uv *), Bash(docker *)
---
Run these steps in order on the PR for the current branch. Work can live in the main checkout or in a worktree
under `.claude/worktrees/`, so first run `pwd && git branch --show-current && git worktree list`, and `cd` into
the checkout holding the PR's branch. Then find the PR with `gh pr view --json number,url,headRefOid,isDraft`. If
there is none, stop and tell me. Use `gh pr` / `gh run` / `gh issue`, not `gh api`.

1. **Review.** Invoke the `pr-review-toolkit:review-pr` skill via the Skill tool and let it finish.
2. **Fix.** Invoke the `fixall` skill via the Skill tool on that review's findings: fix what is fixable now,
   file a GitHub issue for the rest, and bring `docs/HANDOVER.md` and `docs/ROADMAP.md` up to date only where
   the fixes change them. Merge `origin/main` first if the branch is behind. A commit message or PR body must
   not contain a GitHub closing keyword (`closes`/`fixes`/`resolves #N`) unless the PR really completes that
   issue. Commit and push into the PR with
   `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push`. Then confirm the push
   landed: `git fetch origin && git status -sb` must show no `ahead`, and the PR's `headRefOid` must equal
   `git rev-parse HEAD`.
3. **Drive CI to green.** Loop:
   - Watch the checks for the pushed head commit. `gh pr checks --watch` can die on `connection reset by peer`:
     use the Monitor tool with a poll loop over `gh pr checks <n> --json name,bucket` (30 s+ apart) that emits
     each finished check and exits when none is pending. Checks can take a minute to register.
   - **All green** → done. "All green" means every check posted on the head commit passed. Today that is the
     three jobs of `.github/workflows/ci.yml`, which are also the required checks in
     `.github/rulesets/protect-main.json`: `Lint and type-check`, `Tests (Python 3.11)`, `Tests (Python 3.13)`.
     Report the PR URL and the final check list.
   - **A check failed** → read the cause: `gh run list --branch "$(git branch --show-current)" --limit 5`, then
     `gh run view <run-id> --log-failed`. Reproduce locally with the command the failing step runs
     (`.github/workflows/ci.yml` is the source of truth; today):
     - `uv sync --locked` → a stale `uv.lock`: `uv lock`, and commit the lock.
     - `Lint and type-check` → `uv run ruff check`, `uv run ruff format --check`, `uv run mypy` (strict, over
       `synthetichealthdata`), on Python 3.13.
     - `Tests (Python 3.11)` → `UV_PYTHON=3.11 uv run --isolated pytest -q`. A failure on 3.11 only is usually
       syntax or a standard-library call newer than 3.11 (`requires-python = ">=3.11"`).
     - `Tests (Python 3.13)` → `uv run pytest -q`.

     When a job is added to `ci.yml`, add it here and to the ruleset in the same PR, and say in the report that
     the ruleset must be re-imported on GitHub (README, "Branch rules").

     Judge each command by its **exit code**, never by filtered output: `cmd | tail` reports `tail`'s status
     (in zsh read `${pipestatus[1]}`). A gate is evidence only for the tree it ran against: re-run after the final
     edit. Fix the root cause, test-first where it is a code bug. Confirm the fix passes locally, commit with a
     message naming the CI failure, push, and loop again.
   - **Linux-only failures** (CI is `ubuntu-latest` and macOS passes locally): reproduce in Docker
     (`ubuntu:24.04` with uv installed, then the same `uv sync --locked` and gates; start the daemon with
     `open -a Docker`). Don't guess. Floating-point or ordering differences in a calibration test are a code
     bug (the same seed must give the same cohort everywhere), not a tolerance to widen.
   - **A job CANCELLED with no log** means the runner was killed, not that a test was slow. Find what killed it;
     do not rerun it as a flake.
   - If the failure is not caused by the code (runner/infra outage, network flake, missing secret), rerun once
     with `gh run rerun <run-id> --failed`. If it fails the same way again, stop and report rather than changing
     code to work around it. The Actions API returns empty or stale data during an outage, so re-query before
     concluding a run never happened.
   - Never "fix" CI by skipping, `xfail`-ing or deleting tests, by weakening ruff/mypy/CI config, by loosening a
     calibration tolerance, or by changing a clinical parameter in `synthetichealthdata/data/cohort.toml`,
     without my explicit permission. If the same failure survives three fix attempts, stop and report what you
     tried.
4. **Not covered by CI.** Include each result in the report; a check that could not be run stays owed, say so,
   never mark it done.
   - **ReportTriage.** If the PR changes the HL7 messages, `cohort.sqlite`, `context.jsonl` or `documents.jsonl`,
     generate a fresh cohort (`uv run python -m synthetichealthdata.cohort out/check --patients 300 --seed 1`)
     and, from a checkout of ReportTriage (`~/src/ReportTriage`, on its `main`), run
     `REPORT_TRIAGE_COHORT_SQLITE=<abs path>/out/check/cohort.sqlite uv run pytest tests/test_cohort_database.py`
     and `uv run python -m report_triage.survey <abs path>/out/check --timezone Australia/Brisbane`. Every
     message must be read, none rejected. If `FORMAT` in `cohort/database.py` was raised, ReportTriage's
     `DATABASE_FORMATS` will refuse the file until its own PR adds the number: name that PR as a merge-order
     dependency in this PR's body. Repeat with `--hl7-profile compatible` (strict is the default) and
     `--identity-noise 1` if the PR touches either.
   - **Upstream sources.** If the PR touches `synthetichealthdata/refdata/`, run `uv run pytest -m network`.
   - **Legacy scripts.** The top-level generator scripts (`SyntheticHealthData.py` and friends) are outside
     ruff, mypy and the tests (issue 28). If the PR touches them, say that nothing checked them.
