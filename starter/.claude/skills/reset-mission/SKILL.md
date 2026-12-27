---
name: reset-mission
description: Throw away my work on one Pathway mission and start it again from main. Use when I say "/reset-mission <mission-id>", "reset this mission", or "start <mission> over".
argument-hint: <mission-id>
---

# Reset a mission

Each mission's work lives on the branch `mission/<mission-id>`, with notes in `notes/<mission-id>.md`.
Resetting deletes that branch. This can't be undone once the remote branch is gone, so confirm first.

1. `git fetch origin`. Show me what would be lost:
   - `git log --oneline origin/main..origin/mission/$ARGUMENTS` (and the local branch, if it exists)
   - `git diff --stat origin/main...origin/mission/$ARGUMENTS`
   - any uncommitted changes, if the branch is checked out
   If there's nothing on the branch, say so and stop.
2. Ask: "Delete mission/$ARGUMENTS (local and remote) and its notes?" Wait for a clear yes.
3. On yes: switch to `main` and pull it, then `git branch -D mission/$ARGUMENTS` and
   `git push origin --delete mission/$ARGUMENTS`. If an open pull request uses that branch,
   tell me and stop instead of deleting.
4. Tell me to press "Reset this mission" on the Pathway site (under Mission details) so the
   ticks and notes there match, and that `/sprint $ARGUMENTS 1` starts it fresh.

Never reset `main`, and never touch other missions' branches.
