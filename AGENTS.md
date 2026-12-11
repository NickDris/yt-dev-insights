This repo is the `yt-dev-insights` skill. `SKILL.md` is for using it; this file is for changing it.

- `main` only takes PRs, so branch before committing.
- The repo is public. The root `memory/` folder is personal data and stays untracked.
- `evals/*/files/memory/` holds test fixtures, which are tracked.
- Make changes in a git worktree, not in the installed checkout. Put it outside `~/.claude/skills/`, or it loads as a second copy of the skill.
