---
name: evaluate-mission
description: Review my work on a Pathway mission against its rubric and quiz me on it. Use when I say "evaluate <mission-id>", "review my mission", or "/evaluate-mission <id>".
argument-hint: <mission-id>
---

# Evaluate a mission (stub: you'll improve this in mission dev-cc-skills)

1. Read the mission `$ARGUMENTS` from `data/missions.json`: its `done`, `rubric` and `ask`.
2. Inspect the relevant code and `git log`, run `uv run pytest`, and judge each rubric item
   with evidence (file:line or command output). Be strict.
3. Ask me the mission's `ask` question, wait for my answer, and grade it (solid, shaky or gap).
4. Print ONLY this JSON so I can paste it into the Pathway site:

```json
{"mission":"<id>","verdict":"pass|revise","checks":[{"check":"…","met":"yes|partial|no","evidence":"…"}],"explain":{"verdict":"solid|shaky|gap","note":"…"},"next":"one concrete next step"}
```

"pass" only if every rubric item is "yes", or "partial" with a good reason.

TODO(dev-cc-skills): add `context: fork` and read-only `allowed-tools`, and move the JSON
schema into a separate file (progressive disclosure).
