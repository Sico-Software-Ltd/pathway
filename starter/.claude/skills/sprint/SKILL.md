---
name: sprint
description: Start or resume a 25-minute learning sprint on one step of a Pathway mission. Use when I say "/sprint <mission-id> <step>", "start a sprint", or "carry on with <mission>".
argument-hint: <mission-id> [step-number]
---

# Sprint: one step, one session

The repo is the memory between sessions. Don't rely on earlier conversations.

## Start
1. Parse `$ARGUMENTS` as `<mission-id> [step]`. Read that mission from `data/missions.json`
   (`steps`, `reads`, `done`, `start`). If no step is given, use the first step not yet in
   `notes/<mission-id>.md` as done.
2. Branch: `git fetch origin main`, then switch to `mission/<mission-id>` (create it from
   `origin/main` if it doesn't exist; if it exists on origin, pull it).
3. Read `notes/<mission-id>.md` if it exists. It holds the breadcrumb from the last sprint.
4. Show me, briefly: the step, its "read first" link (`reads[step-1]`, if any), and the
   breadcrumb. If this is step 1 with no notes, give me the mission's `start` 2-minute action.
5. Pair mode, for a junior Python developer who knows the concepts:
   - Explain the concept in at most 5 bullets.
   - Show a "Python you'll need" box: 3–5 tiny snippets of the syntax this step uses, each with
     a plain-English comment. Start from the mission's `practice` entries for this step in
     `data/missions.json` (exercises I may have done on the Pathway site, with their `need` snippets), then
     `docs/python-notes.md`. Point me to what's already there.
   - Scaffold the boring parts, leave the core logic for me as `TODO(<mission-id>)`.
   - When I hit an error, walk me through reading it before fixing anything.
   Keep to this one step.

## Finish (when I say stop, done, or time's up)
1. Run `uv run pytest -q` and `uv run ruff check .`. Report results; don't fix things I didn't ask for.
2. Add any Python syntax I used for the first time to `docs/python-notes.md`, under the right
   heading, as a 1–3 line example with a short comment.
3. Ask me for the exact next action. Append it to `notes/<mission-id>.md` with today's date and
   which steps are done.
4. Check `git status` for anything that shouldn't be shared (keys, `.env`, databases) and leave it out.
   Commit the rest as `wip(<mission-id>): step <n>: <short summary>` and push the branch.
5. Print one line I can paste into the site's breadcrumb box.

If the whole mission's `done` condition is met, suggest `/evaluate-mission <mission-id>` instead.
