# Project hub

A small read-only local web app that shows where the project stands, lets you read every markdown page, and draws
a few small graphs of the ontology. Python standard library only; the page makes no external requests (no CDN, no
web fonts). It reads the repo's files on every request, so there is no build step: reload the page to see changes.

## Start it

```powershell
python hub\server.py            # http://127.0.0.1:8765/
python hub\server.py --port 8799
```

Or start the `hub` configuration in `.claude/launch.json` as a preview server. Stop it with Ctrl+C.

`--lan` binds to all interfaces instead of 127.0.0.1, so a laptop or phone on the same network can open the Live
tab at `http://<this PC's address>:8765/#/live`. Off by default; when on, the server prints that the read-only hub
is visible to the local network (Windows may ask to allow Python through the firewall). Path rules are unchanged.

## The four views

**Tracker** (`#/tracker`, the landing page)
- The contents of `hub/status.json`: running now, next, needs you, open questions, and the "updated" time.
- One card per layer (rules, hero sheets, statistics, playbook, sources, coach tests and reviews, live reading,
  calculator): file count, total lines of text files, last change, links into the reader. Counted when you load it.
- The structured ontology card adds entity, relation and rule counts, wiki-confirmed rows and build time, read from
  `ontology/structured/*.json`.
- Hero coverage: one row per hero (Effects column = the kit's `applies` rows in `ontology/structured`, all · on
  enemies) (the 45 fact sheets; Silver (Transformed) has its own sheet as in the game
  files), with dots linking to the fact sheet, statistics page and playbook page, and how many rows of
  `playbook/sources_fetched.md` name that hero. Clicking a hero name opens its graph preview.
- Recent activity: the last 15 commits (`git log`, read-only) and the job logs in `logs/`, newest first.

**Reader** (`#/reader/<path>`)
- Every markdown file the server allows, grouped by folder, with a filter box. Path and last-modified time above
  the document. Wide tables scroll sideways inside the page. Relative links between markdown files open in the
  reader; links to other repo files open the raw file; external links open in a new tab (external images are
  shown as links, never loaded).

**Graph previews** (`#/graphs/...`)
- Drawn from `ontology/structured/` through `query.graph_for` (the module is imported once and reloaded with
  `query.load()` when entities/relations/rules.json change). `viz/build_data.py` is no longer used by the hub.
- Hero: hero → abilities → effects and rules → items that answer (the hero graph plus the item answers that
  `graph_for("matchup", H, H)` gives). Item: built from / upgrades into → item → effects, rules, wiki-named
  abilities. Matchup: two bands, each side's kit and what the other side answers with (its own abilities that
  hold a removal or block rule, then items).
- A general rule ("removes all non-ultimate negative effects") is one dashed violet node attached to its item or
  ability, with its count of wiki-confirmed entries; clicking it lists them and the exceptions. Effects are grouped
  into on enemies (square amber), on self / allies (rounded green) and defended against.
- Line colour = predicate; line style = how the fact is known: solid [file], dashed [text], dash-dot [wiki], thick
  short dashes = by rule (holder → rule), dotted [inferred]. T1/T2/T3 on a line = the upgrade tier. The legend
  shows only what is drawn. Click a node or line for every fact behind it, its tag and its source key.
- Under each graph: graph_for's node and relation counts, the drawn counts, and any relation that could not be
  drawn (none, for every hero, every item with relations, and a sample of matchups, on 2026-12-12).
- API: `/api/graph/index` (picker lists, counts), `/api/graph?kind=hero&name=X`, `?kind=item&name=X`,
  `?kind=matchup&a=X&b=Y`. The old explorer `/viz/index.html` (prose table, 2026-12-12) is linked but outdated.

**Live** (`#/live`)
- The latest message from `live/coach_live.py` (see `live/README.md`), polled from `/api/live` every 2 seconds:
  the four parts (Read / Buy / Play / Can't see) in large type, the game clock and how long ago it arrived, a
  "dry run" badge when there was no model call, an error line when a frame or the API call failed, and model,
  latency, tokens and estimated cost in small type. The state read sits collapsed underneath (it stays open
  across refreshes once opened). "Waiting for a Tab press" until the first message.

## What the server will and won't serve

An allow-list (`allowed()` in `server.py`): only the project folders named in `SERVE_DIRS` and README.md,
AGENTS.md and CLAUDE.md at the root, and only text and image file types. Dotfiles and dot-folders at any depth
(`.git`, `.env`, `.claude`) and anything outside the repo answer 403. From the gitignored `data/` folder only
`data/reviews/*.md` and images under `data/icons/` (the rest of `data/` contains other players' names).
`/api/live` reads exactly one file, `data/live/latest.json` (hero names only), and is not a way into the rest of
`data/live/`. GET/HEAD only, bound to 127.0.0.1 unless `--lan` is given.

API: `/api/status`, `/api/overview`, `/api/tree`, `/api/file?path=<repo path>.md`, `/api/graph/index`,
`/api/graph?kind=...`, `/api/live`.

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
