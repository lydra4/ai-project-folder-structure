---
name: check-work
description: Check changes the user just made, add or update unit tests when the change needs them, and report whether everything is correct. Use when the user says "please check", "is it correct", "I made the change", or "check my work".
---

# Check work

1. Run `git status --short -uall` and `git diff` to find every changed and untracked file.
2. Validate each changed file with checks that pre-commit does not run:
   - `.claude/skills/`: each skill is at `.claude/skills/<name>/SKILL.md`, its frontmatter has
     `name` and `description`, and `name` matches the folder.
   - `.claude/settings.json`: only `allow`, `ask`, `deny` under `permissions`.
   - `config/*.yaml`: the Hydra config loads (`uv run python -c` with `hydra.compose`, or run the entry point).
   - `data/01-raw/`: any change here is an error (raw data must never be modified).
   - `.env`: must not appear in the changes at all (only `.env.example`).
3. Compare the changes against what was agreed earlier in the conversation and flag anything
   missing, extra, or different. If nothing was agreed, check them against CLAUDE.md instead
   (layout, `tests/test_<module>.py` naming, reusable code in `src/` not `notebooks/`,
   EAFP/LBYL and specific-exception rules).
4. Check test coverage of the change. For every new or changed function in `src/`, find tests in
   `tests/unit/<package>/test_<module>.py` that exercise the new behaviour.
   - If tests are missing, or existing tests fail only because the code was intentionally changed
     (renamed, moved, new parameter), add or update them, following the existing tests' style.
   - If a test fails because the source code is wrong, do not touch the test: report it as a bug.
5. Run `make test` and `make check`.
   - Fix failures only in tests you wrote or changed in step 4.
   - Report any other failure, saying whether it is in a file the user changed or was already there.
6. Report feedback bottom to top (last line of the file first), and list every test added or changed and why.
7. File rules: invoking this skill is explicit permission to edit files under `tests/` only.
   Never edit `src/`, `config/`, or any other file; report problems there instead.
   Never delete a test, loosen an assertion, or add `# type: ignore` just to make a test pass.
8. If correct: say so, give the next step and its purpose(s), and suggest commit message(s) using the `commit-message` skill.
