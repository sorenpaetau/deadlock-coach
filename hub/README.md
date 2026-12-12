# Project hub

A small read-only local web app that shows where the project stands, lets you read every markdown page, and draws
a few small graphs of the ontology. Python standard library only; the page makes no external requests (no CDN, no
web fonts). It reads the repo's files on every request, so there is no build step: reload the page to see changes.

## Start it

```powershell
C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe hub\server.py            # http://127.0.0.1:8765/
C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe hub\server.py --port 8799
```

Or start the `hub` configuration in `.claude/launch.json` as a preview server. Stop it with Ctrl+C.

## The three views

**Tracker** (`#/tracker`, the landing page)
- The contents of `hub/status.json`: running now, next, needs you, open questions, and the "updated" time.
- One card per layer (rules, hero sheets, statistics, playbook, sources, coach tests and reviews, live reading,
  calculator): file count, total lines of text files, last change, links into the reader. Counted when you load it.
- Hero coverage: one row per hero (the 45 fact sheets; Silver (Transformed) has its own sheet as in the game
  files), with dots linking to the fact sheet, statistics page and playbook page, and how many rows of
  `playbook/sources_fetched.md` name that hero. Clicking a hero name opens its graph preview.
- Recent activity: the last 15 commits (`git log`, read-only) and the job logs in `logs/`, newest first.

**Reader** (`#/reader/<path>`)
- Every markdown file the server allows, grouped by folder, with a filter box. Path and last-modified time above
  the document. Wide tables scroll sideways inside the page. Relative links between markdown files open in the
  reader; links to other repo files open the raw file; external links open in a new tab (external images are
  shown as links, never loaded).

**Graph previews** (`#/graphs/...`)
- Presets: Celeste (abilities → effects → items that answer them); Dispel Magic, Healbane, Unstoppable (what each
  applies, removes, blocks or resists → one example hero ability per effect); Celeste vs Haze (each side's effects
  and what the other side answers them with, its own abilities first, then items).
- Pickers for any hero, item, or pair of heroes; a checkbox to hide relations that were expanded from a general
  rule ("removes debuffs", "debuff resist"). Line style shows the source tag: solid [file], dashed [text], dotted
  [inferred]. Click a node or a line for its facts, the source file and the original table row.
- The data comes from `viz/build_data.py`: the server runs the part of that script that builds the data (everything
  above its report section) in memory, so nothing on disk changes, and caches it until an input file changes. The
  full explorer is at `/viz/index.html` (rebuild it with `python viz/build_data.py`).

## What the server will and won't serve

Only files inside the repo; never `.git`. From the gitignored `data/` folder only `data/reviews/*.md`,
`data/screens/readings/timeline.md` and images under `data/icons/` (the rest of `data/` contains other players'
names). Everything else under `data/` answers 403. GET/HEAD only, bound to 127.0.0.1.

API: `/api/status`, `/api/overview`, `/api/tree`, `/api/file?path=<repo path>.md`, `/api/graph`.

## Updating status.json (lead agent)

`hub/status.json` is shown as-is. Keep its shape:

```json
{
  "updated": "YYYY-MM-DD HH:MM",
  "note": "optional one line",
  "running":        [{"title": "...", "detail": "..."}],
  "next":           [{"title": "...", "detail": "..."}],
  "needs_you":      [{"title": "...", "detail": "..."}],
  "open_questions": [{"title": "...", "detail": "..."}]
}
```

Edit it whenever a job starts, finishes or gets blocked, and bump `updated`. Repo paths to markdown files written in a
`detail` (for example `ontology/mechanics/formulas.md`) become reader links automatically. Keep it valid JSON: if it
doesn't parse, the tracker shows an error instead of the page.
