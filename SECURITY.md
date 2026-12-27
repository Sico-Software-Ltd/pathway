# Security

## Reporting a problem

Please use **Report a vulnerability** on this repository's Security tab, not a public issue.

## What protects a visitor

The site is static files on GitHub Pages: no server of ours, no accounts, no cookies, no analytics.
GitHub [logs visitors' IP addresses](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection) for its own security.

- **Progress stays in the browser** (`localStorage`). A saved copy is a file you make yourself, and
  every field of one is checked before it's loaded (`site/src/lib/progress.ts`).
- **The page can only talk to its own site.** Its content security policy blocks every other
  connection and any inline script. Python and the fonts are served from here too.
- **Code you run is boxed in.** It runs in a browser worker that keeps the page's policy, and
  loses `fetch` and the rest once Python has started. It can't see the page or your progress. `site/tests/browser.mjs` tries to get out.
- **Text is always shown as text.** Nothing in the site renders HTML from data.

## What doesn't

- GitHub Pages can't send security headers, so the policy sits in the page itself. That leaves out
  `frame-ancestors`: another site could show this one in a frame. There's nothing here to sign in
  to or pay for.
- Every GitHub Pages site under one account shares an address as far as browsers are concerned. So
  another page published by the same account could read your progress.

## The starter project

It runs on your own computer and calls Claude with your own key.

- The key lives in `.env`, which git ignores and Claude Code is told not to read. That rule stops
  its file reader, not every shell command. A mission adds a hook for the rest.
- Set a spend limit on the key.
- `/sprint` commits and pushes to **your** repository. Keep it private.
