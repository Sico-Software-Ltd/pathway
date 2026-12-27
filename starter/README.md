# Course Coach

The project you build in the Pathway's Build tab. Each mission in `data/missions.json`
adds one capability, starting from this small FastAPI app.

## Set up, once

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), git and
[Claude Code](https://code.claude.com/docs/en/quickstart). From this folder:

```bash
git init -b main && git add -A && git commit -m "Course Coach starter"
uv sync
uv run pytest
```

One test is skipped: you make it pass in mission 1.

`/sprint` and `/reset-mission` push each mission's branch, so give the project a private
GitHub repository of your own. With the [GitHub CLI](https://cli.github.com):

```bash
gh repo create course-coach --private --source . --push
```

## API key

The missions call Claude with **your own key, at your own cost**. Make one in its own Console
workspace with a spend limit, then:

```bash
cp .env.example .env   # and put the key in it
```

- **Keep it in `.env`, don't `export` it.** Claude Code in the same terminal would see an
  exported key and could bill it instead of your subscription.
- **Make real calls from your own computer.** Claude Code cloud sessions with limited network
  access refuse Console API keys (HTTP 403). Writing code and running the tests there works.

## Each sprint

1. In the Pathway's Build tab, copy the `/sprint <mission-id> <step>` command.
2. Run it in Claude Code, in this folder. It works with you on that one step, then saves it.
3. When a mission's steps are done, run `/evaluate-mission <mission-id>` and paste the JSON
   it prints into the Pathway.

`CLAUDE.md` tells Claude Code how to pair with you. It assumes you know the concepts and are
new to Python: change it to suit you.

## Run it

```bash
uv run uvicorn course_coach.app:app --reload
```

| Path | What |
|------|------|
| `src/course_coach/llm.py` | The only place that calls Claude. Mission 1's TODOs live here. |
| `src/course_coach/db.py` | SQLite, including the `llm_usage` table. |
| `data/missions.json` | Missions, rubrics, questions and reading links. |
| `.claude/` | The `/sprint`, `/evaluate-mission` and `/reset-mission` skills, and a rule for tests. |
| `docs/python-notes.md` | Your cheat sheet. Sprints add the syntax you've used. |

## Licence

The code is [MIT](LICENSE). `data/missions.json` is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/):
credit "Pathway by Sico Software Ltd", <https://github.com/Sico-Software-Ltd/pathway>. Pathway is
unofficial: Anthropic didn't make, review or endorse it.
