---
name: nextsession
description: instructions what to do when resuming or starting a session
allowed-tools: Bash(git *), Bash(gh pr *), Bash(gh issue *), Bash(gh run *), Bash(uv *)
---
Read docs/HANDOVER.md and follow the instructions. Ask me if you have any questions. Remember our general coding
rules:
1. Preference for pure functions in reusable modules over complex code.
2. Test-driven development.
3. Understandable inline documentation, even for junior contributors, is mandatory.
4. Keep code files under 500 lines wherever feasible; refactor when a file grows too large. Several are over
   (docs/ROADMAP.md lists them): do not grow them further, put new code in a new module.
5. Avoid technical debt: if you find an error, fix it when possible, else lodge it as an issue on GitHub.
6. All gates must pass before committing, unless I give explicit permission:
   `uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`. uv only, never pip or
   a hand-made venv. Tests never touch the network; `uv run pytest -m network` runs the upstream checks.
7. Before you start working, make sure docs/HANDOVER.md and docs/ROADMAP.md represent the current state. If
   not, update them before you start.
8. When you are done, update docs/HANDOVER.md and docs/ROADMAP.md to reflect the current state. Keep both
   concise and under 500 lines: focus on what still needs doing, summarise what is done very briefly. A change
   to what a cohort contains also updates docs/cohort.md (and its "What it does not do yet") and, where a user
   runs it differently, docs/user/manual/runbook.md. A module added, split or renamed also updates the code map
   in docs/developer/README.md. If unsure, ask me.
9. When the task is completed, commit, push, and open a PR to `main`. Link the relevant GitHub issue if any, and
   give a clear description and context for reviewers. Write `Closes #N` only when the PR really completes the
   issue. Stage files by name, never `git add -A` / `git add .`: `out/`, `synthetic_demographics.sqlite3*`,
   `refdata-cache/` and `seed_data/NCTS/` must never be committed.
10. EVERY session ends in at least a DRAFT PR. If the work is unfinished, blocked or mid-review, push the branch
    and open a **draft** PR whose body says what is done, what is not, and what blocks it. A branch that exists
    only on this machine is invisible: the PR list is the first thing I check before the next session. If you
    truly cannot open one, say so in your final message AND in HANDOVER, naming the branch.
11. Heed the project's hard constraints (README, docs/cohort.md, docs/refdata.md):
    - Everything generated is synthetic. Never bring real patient data into the repository or a cohort.
    - Licensed reference data (PBS Schedule, SNOMED CT-AU/AMT, RCPA SPIA, full LOINC) is never committed or
      redistributed; `shd-refdata` keeps it outside the repository, and a generator refuses what the terms
      do not allow.
    - Structured first, then rendered: every fact a document states comes from the patient's record. No model
      writes facts, and codes never pass through a model.
    - No priority bands: the expected band is a clinician's judgement, never written by the generator.
    - Every clinical parameter in `synthetichealthdata/data/cohort.toml` cites its source or is marked as a
      judgement or a knob in docs/cohort.md. Never change one to make a test pass, and never invent one
      unasked: clinical judgements are mine.
    - The same seed gives the same cohort. A change to `cohort.sqlite`'s columns raises `FORMAT` in
      `cohort/database.py`, and ReportTriage's `DATABASE_FORMATS` must be told (see the `finalcheck` skill).
12. BEFORE starting the work HANDOVER's "Next" section names, check it has not already been done somewhere that
    is not `main`: `gh pr list --state all --limit 20`, then `git branch -a` and
    `git log --all --oneline --since=<last session date>`. HANDOVER can only ever be true of `main`. Also
    `git fetch` first: a local `main` can be far behind `origin/main`.
