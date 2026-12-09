---
name: commit-message
description: Suggest a Conventional Commit type and description for the current changes. Use when the user asks for a commit message, git message, or commit type.
---

# Commit message

1. Run `git status` and `git diff` (including untracked files) to see what changed.
2. Group the changed files by type below; each group becomes one commit. Pick one type per group:
   - `feat`: new capability in src/ or the template
   - `fix`: bug fix
   - `docs`: README, CLAUDE.md, comments only
   - `build`: dependencies (`pyproject.toml`, `uv.lock`), Dockerfile, `scripts/setup_env.sh`
   - `ci`: .github/workflows
   - `test`: tests only, with no change in src/. When src/ and its tests change together, use the src/ change's type (`feat`, `fix`, `refactor`)
   - `refactor`: code change with no behavior change
   - `chore`: tooling/config (e.g. .claude/, .pre-commit-config.yaml, .vscode/)
3. Write the description: lowercase, imperative ("add", not "added"), under 60 characters, no trailing period.
4. Make one commit per group. Keep a src/ module and its own tests in the same commit. Put dependency files (`build`) and config files such as `config/` (`chore`) in their own commits, even when the code needs them.
5. For each commit, list the files to stage (`git add ...`) and give its one-line message in a code block, plus an optional body. Order them so dependencies (`build`) come first.
