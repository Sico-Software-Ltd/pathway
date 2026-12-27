# Pathway

A free, unofficial, hands-on course in building with Claude, for people who get the ideas but
forget the Python.

**[Open the course](https://sico-software-ltd.github.io/pathway/)**

- **Practise:** 49 short exercises, with real Python running in the page. Any line can explain
  itself, and you can watch your code run a step at a time. Claude's replies are scripted, so it
  costs nothing.
- **Build:** 46 missions that build one app on your own computer, from the first API call to agents,
  MCP, evals and security. This half needs Claude Code and your own API key, and both cost money.

There's no account, and the site doesn't track you. Your progress stays in your browser.

> Not made, reviewed or endorsed by Anthropic. Claude is Anthropic's trademark.

## Run it yourself

You need Node 22.12 or later, [pnpm](https://pnpm.io/installation) and Python 3.12.

```bash
cd site
pnpm install
pnpm dev
```

## What's where

| Folder | What |
|--------|------|
| `content/course.json` | Missions, quick proofs, and the free lessons they cover |
| `content/practice/` | Exercises, flashcards, the ideas behind them, and the Python the page runs |
| `content/build.py` | Checks all of it and writes the files the site needs |
| `starter/` | The project the missions start from. The site offers it as a zip |
| `site/` | The website: SvelteKit, built to static files |

## Test it

```bash
uv run --python 3.12 --with-requirements content/tests/requirements.txt pytest content
```

```bash
cd site && pnpm run check && pnpm test
```

`pnpm test:browser` needs [Playwright](https://playwright.dev) and a built site.

## Contributing

Corrections are welcome, above all where Claude or its API has moved on. Every link has to go to a
page that's free to open. A few of Anthropic's lessons ask for a free sign-up.

## Licence

Code is [MIT](LICENSE). Writing is [CC BY 4.0](LICENSE-CONTENT). [Who owns what](NOTICE.md).
[Security](SECURITY.md).
