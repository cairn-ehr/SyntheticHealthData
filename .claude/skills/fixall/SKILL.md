---
name: fixall
description: instructions to clean up after code review
disable-model-invocation: false
allowed-tools: Bash(git *), Bash(gh pr *), Bash(gh issue *), Bash(uv *)
---
Address all issues identified in the code review one by one. If fixing them appears manageable within this session,
fix them now, test-first where it is a code bug. If not, lodge the issue on GitHub. Never resolve a finding by
changing a clinical parameter in `synthetichealthdata/data/cohort.toml`, loosening a calibration tolerance, or
writing a priority band; those are clinical decisions and mine (the `nextsession` skill, rule 11). Once all issues
have been addressed, review the code changes thoroughly and run the gates
(`uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`). If satisfied no issues are
left open, update docs/HANDOVER.md and docs/ROADMAP.md ONLY if necessary to reflect these changes (and
docs/cohort.md where a cohort's content changed). Then commit (staging files by name) and push into the PR.
