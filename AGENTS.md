# Agent Instructions

This is an academic personal website for Dr Jared Jeyaretnam, built on the [Academic Pages](https://github.com/academicpages/academicpages.github.io) template (a fork of [Minimal Mistakes](https://mmistakes.github.io/minimal-mistakes/)).

## Development Environment

The site runs in a **dev container** (Docker), defined by [`Dockerfile`](Dockerfile) and [`docker-compose.yaml`](docker-compose.yaml). Jekyll serves at `http://localhost:4000`; saving a file rebuilds the site and refreshes the browser automatically.

Start it in one of two ways:

- **VS Code**: run "Dev Containers: Reopen in Container" from the command palette (F1). After changing the `Dockerfile` or `Gemfile`, run "Dev Containers: Rebuild Container". The container's VS Code settings are in [`.devcontainer/devcontainer.json`](.devcontainer/devcontainer.json).
- **Terminal**: use these commands from the repository root:

```bash
docker compose up -d                  # Start (add --build after changing the Dockerfile or Gemfile)
docker compose logs -f                # Follow Jekyll's output
docker compose restart                # Restart Jekyll
docker compose down                   # Stop
```

- **Content changes** (posts, publications, talks, pages): live-reload handles rebuilds automatically.
- **Template/layout/include changes**: require restarting the Jekyll server: `docker compose restart` on the host, or `jekyll serve -l -H localhost` in a VS Code container terminal (see below).
- **`_config.yml` changes**: always require a full server restart — Jekyll does not reload this file automatically.

### Local URL

[`_config.docker.yml`](_config.docker.yml) sets the site URL to `http://localhost:4000` for local use only. It only takes effect because the startup command in `docker-compose.yaml` sets `JEKYLL_ENV` to something other than `development`: in that mode, Jekyll uses the bind address (`http://0.0.0.0:4000`) as the site URL, and browsers then block the fonts.

### Running Jekyll by hand in the VS Code container

`jekyll serve -l -H localhost` gives the correct `http://localhost:4000` URLs without the extra config file, because `JEKYLL_ENV` is set only for the startup command, not for the whole container. Two caveats:

- It fails with "port is in use" while another Jekyll server, including the one started automatically by `docker-compose.yaml`, is running in the container. Stopping the automatic server also stops the container.
- It is only reachable from the host through VS Code's port forwarding, not through the ports published by `docker-compose.yaml`.

### Without Docker Desktop (Colima)

If Docker isn't available on a Mac (e.g. because Docker Desktop needs a paid licence for professional use at larger companies), use [Colima](https://github.com/abiosoft/colima), which is open source. Install it once:

```bash
brew install colima docker docker-compose docker-buildx
```

Then add this to `~/.docker/config.json` (create the file if needed) so that `docker compose` is found:

```json
{
  "cliPluginsExtraDirs": ["/opt/homebrew/lib/docker/cli-plugins"]
}
```

Start Colima before opening the VS Code container or using the `docker compose` commands above:

```bash
colima start --mount-inotify          # First time; later, `colima start` is enough
colima stop                           # When finished
```

- `--mount-inotify` passes file changes on to the container. Without it, saving a file does not trigger a rebuild. `touch` alone doesn't trigger one either; the file must actually be written.
- Colima doesn't start at login, so run `colima start` again after a reboot.

### Ruby version

The `Dockerfile` only affects local development. GitHub Pages builds the live site from `master` with its own Ruby and gem versions, listed at <https://pages.github.com/versions/>. Keep the `Dockerfile` on the same Ruby minor version (currently 3.3) where possible.

## Content Collections

| Directory | Collection | Notes |
|---|---|---|
| `_publications/` | publications | Academic papers; use `category` frontmatter |
| `_talks/` | talks | Conference/seminar talks |
| `_teaching/` | teaching | Course listings |
| `_pages/` | standalone pages | about, CV, publications listing, etc. |
| `_posts/` | blog posts | Currently unused (`.bak` files only) |

### Markdown syntax

Most pages are written using markdown (`.md` files).

A full guide to Markdown syntax used on this site can be found at https://github.com/academicpages/academicpages.github.io/blob/master/_pages/markdown.md.

In particular, this site uses **MathJax 3** for LaTeX rendering in publications/pages. Use `\\(...\\)` for inline maths, and `$$...$$` for display.

### Publication Frontmatter

Publications must include a `category` field matching one of the keys defined in `_config.yml` under `publication_category`. Current categories:

| Key | Display Title |
|---|---|
| `preprint` | Preprints |
| `manuscript` | Journal Articles |
| `conference` | Conference Papers |
| `thesis` | Phd Thesis |
| `book` | Books |

Example frontmatter:
```yaml
---
title: "Paper title"
collection: publications
category: "preprint"
permalink: /publication/YYYY-MM-DD-short-slug
date: YYYY-MM-DD
venue: 'arXiv'
paperurl: 'https://arxiv.org/abs/...'
citation: 'Author One, Author Two, "Title." Venue (Year)'
---
```

To add a new category, add an entry to `publication_category` in `_config.yml` and restart the server.

For adding inline maths in the frontmatter (e.g. in the `citation` or `title` fields), it may be necessary to use unescaped `\(...\)`.

### Writing Publication Abstracts / Body Content

Publication body text (e.g. abstracts copied from arXiv) is rendered as **Markdown**, not LaTeX. Source abstracts often contain raw LaTeX commands — convert these before saving:

- `\texttt{...}` → Markdown backticks: `` `...` ``
- `\href{URL}{text}` → Markdown link: `[text](URL)`
- `\textit{...}` / `\textbf{...}` → Markdown `*...*` / `**...**`
- Math (`\(...\)`, `$...$`, symbols, subscripts, etc.) → MathJax delimiters: `\\(...\\)` for inline, `$$...$$` for display. Do not leave bare `$...$` or unescaped `\(...\)`.

## Key Customisations vs. Upstream Template

### Google Analytics + Consent Banner

The site uses **Google Tag Manager** (`GTM-W66BSBHD`) with a **Silktide consent manager** for GDPR-compliant cookie consent. The standard Academic Pages analytics provider mechanism is **disabled**.

Relevant files:
- [`_includes/analytics.html`](_includes/analytics.html) — loads GTM script and Silktide CSS (included in `_layouts/default.html`)
- [`_includes/gtm.html`](_includes/gtm.html) — sets `gtag` consent defaults from `localStorage` before GTM fires; includes GTM noscript fallback
- [`_includes/head/cookie-banner.html`](_includes/head/cookie-banner.html) — Silktide banner config (consent update callbacks for `gtag`)
- [`assets/js/silktide-consent-manager.js`](assets/js/silktide-consent-manager.js) — vendored Silktide library
- [`assets/css/silktide-consent-manager.css`](assets/css/silktide-consent-manager.css) — Silktide styles

> **Note**: `_includes/head/cookie-banner.html` is currently commented out in `_layouts/default.html`. The Silktide script is loaded via `_includes/analytics.html` instead.

### Head Extras

[`_includes/head/custom.html`](_includes/head/custom.html) adds:
- Custom favicon set (SVG + PNG variants)

## CV Data

The CV page is driven by [`_data/cv.json`](_data/cv.json), a JSON Resume-compatible file containing work history, education, publications, presentations, and teaching. Edits to this file are reflected on the website CV at `/cv-json/`. The PDF version of the CV is supplied separately and is not generated from this file.

## Site Configuration

All site-wide settings (author info, social links, analytics, publication categories) are in [`_config.yml`](_config.yml). The site owner is `jaredjeya` — do not change the `url`, `repository`, or GTM ID without explicit instruction.

## Files to Avoid Modifying

- `assets/js/silktide-consent-manager.js` — vendored third-party library; update by replacing from source, not by editing
- `_site/` — generated output, never edit directly
- `*.bak` files — disabled content kept for reference
