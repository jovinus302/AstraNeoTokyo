# Project overrides for this repository

This repository is a timed, unattended capability test. For this project, these rules override the global AGENTS.md:

- Work directly in this checkout on `main`. Do not create worktrees or branches, because the Unreal project path must stay fixed.
- This repo has no remote. Commit locally and tag each milestone as described in PROMPT.md. Do not try to push.
- Hypothesis and implementation reviews are your own internal checks. Do not pause and wait for a reviewer or for the user.
- The user is away during the run. Make every decision yourself and keep going. Record each one in `docs/LOG.md`.
- The task spec is in `PROMPT.md`. Reference images and their rules are in `references/README.md`.
