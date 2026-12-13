# 2026-12-12 Hub graph previews from ontology/structured

## What changed
- `hub/server.py`: removed the in-memory run of `viz/build_data.py`. Imports `ontology.structured.query` (with
  `sys.dont_write_bytecode`), reloads it via `query.load()` when entities/relations/rules.json mtimes change.
  New endpoints `/api/graph/index` and `/api/graph?kind=hero|item|matchup&name=|a=&b=` (unknown name → 404 with
  query's message). The server lays graph_for output into bands (columns + merged edges carrying every fact),
  adds node details for the side panel, and reports relations it could not draw.
  - hero = `graph_for("hero")` + item answers from `graph_for("matchup", H, H)` (deduplicated; the self-matchup
    repeats the kit edges).
  - matchup = `graph_for("matchup", A, B)`; band A→B = A's self-matchup + B's abilities holding a removes/blocks
    rule or direct defense; wiki confirmed_on / exception_for edges taken from the full matchup graph.
  - effect nodes split by side: on enemies / on self+allies / defended against (virtual ids `effect:x#group`).
  - has_rule lines get the rule's `q.at_tier` (graph_for's has_rule edge carries none).
- Tracker: new layer card "Structured ontology" (counts, wiki rows, build time, links to README, REPORT,
  COMPARISON); hero table "Effects" column from `query.effects_table()`.
- `hub/app.js`: graph section rewritten (rule nodes, style by tag, groups, tiers, side panel with facts and
  source keys, dynamic legend). `hub/style.css`: wiki/rule tags, rule and own-effect node styles, group captions.
- `viz/`: option (b): notice banner in `index.html` and `template.html`, new `viz/README.md`.
- Old copies of server.py/app.js/style.css/index.html kept in the session scratchpad only.

## Commands
- `python -` probes of `query.graph_for` for Celeste, Dispel Magic, Celeste vs Haze, Celeste vs Celeste; rules
  and entity shapes.
- Old-graph counts: scratchpad script porting the old app.js heroGraph/itemGraph/matchBand over build_data's data.
- `Start-Process python hub\server.py --port 8770` (PID 9724), scratchpad `http_test.py` with http.client, then
  `Stop-Process -Id 9724`. Port 8765 hub untouched.
- Browser pane on 127.0.0.1:8770: Celeste, Celeste vs Haze, Dispel Magic, tracker; no console errors.

## Endpoint results (8770)
| request | result |
|---|---|
| `/`, app.js, style.css, `/api/status`, `/api/live`, `/viz/index.html` | 200 |
| `/api/overview` | 9 layers; structured: 481 entities, 1,937 relations, 28 rules, 161 wiki rows (22+133+6), built 18:56; all 45 heroes have an effects count |
| `/api/tree` + `/api/file` | structured/README.md, REPORT.md, ontology/COMPARISON.md all listed and 200 |
| `/api/graph/index` | 45 heroes, 132 items (items with any relation besides upgrades) |
| all 45 heroes, all 132 items, 87 sampled matchups | 0 errors, 0 undrawn relations |
| hero Celeste | graph_for 31 nodes / 30 relations (hero alone 15/16); drawn 31 boxes, 28 lines |
| item Dispel Magic | 5 / 4; one rule node, 127 wiki-confirmed, 2 exceptions |
| matchup Celeste vs Haze | 46 / 56; drawn 2 bands, 68 boxes, 64 lines (items answering both sides appear in both) |
| hero Nobody | 404 "Unknown hero" |
| `/data/sources/x.md`, `/../../Windows/win.ini`, `/.git/config`, `/data/live/latest.json` | 403; POST 405 |

Old view (prose table, same presets): Celeste 15 nodes / 16 edges; Dispel Magic 31 / 30 (17 relations, 13
rule-expanded); Celeste vs Haze 25 / 27.

## Five problems
- Rule fan-out: gone. Dispel Magic draws one rule node; Smoke Bomb one rule node at T3.
- Radiant Daggers: applies spirit damage amp 6% self 30 s [text, +wiki] and T3 fire rate.
- Cheat Death: one rule "removes all non-stun debuffs"; healing reduction -60% shown as an own (self) effect; no
  "removes healing reduction" line.
- Tiers: Binding Word root base, silence T3, damage amp T1; Smoke Bomb lifesteal T3, rule T3.
- Undrawn relations: 0.

## Not tested
- Reload on JSON change (could not touch ontology/structured); logic is an mtime compare on each request.
