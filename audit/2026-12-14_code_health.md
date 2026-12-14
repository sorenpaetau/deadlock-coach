# Code health audit, 2026-12-14

**Status after the redesign's step 5 (2026-12-14).** The audit below is unchanged; this table says what became of
its five worst problems and its cleanup plan (section 5).

| Item | Status | Where it stands |
|---|---|---|
| 1. Text as the interface between modules | partly | the live request, cards and tools run on rows and the Snapshot; the review still trims text |
| 2. `match_facts.py` not a module | partly | importable `build(record, hero)`; its helpers are nested and not shared (`game/record.py` repeats a few) |
| 3. Copy-paste helpers | partly | catalogue and record helpers shared; `mmss` is still defined in 11 places |
| 4. Imports and error plumbing | partly | packages, `InputError`; `coach/` still imports `live/` (snapshot); `SystemExit` remains in 25 places |
| 5. Hidden setup | done | `data_tools/fetch_api_assets.py`, tests skip without data, `requirements.txt` |
| Step 0. Privacy | done | build titles and adherence file removed; hub refuses dotfiles (history rewrite: owner's call) |
| Step 1. Delete | done | |
| Step 2. Archive | done differently | deleted (git history keeps them), no `archive/` |
| Step 3. Fresh clone works | done | |
| Step 4. One shared module | partly | see 3 |
| Step 5. `match_facts.py` a module | partly | see 2 |
| Step 6. Stop parsing own text | done | tools call `calc/shop.py`; counters on rows; item index from the catalogue |
| Step 7. Split `coach_live.py` | done | `coach/api.py`, `coach/prompt.py`, sections and request |
| Step 8. Layout | not done | folders unchanged (optional in the audit) |
| Step 9. Documentation | partly | AGENTS.md layout and README current; no licence chosen |

Read-only audit of HEAD `f917acb`. Nothing in the repo was changed; this file is the only output. Everything below
was checked by reading the file, by grep, by an AST scan, or by running it. Where I ran something, the command and
the result are given. Match ids, player names and build titles are deliberately not repeated here.

## 0. The short version

| | |
|---|---|
| Tracked files | 760, 13.2 MB (375 PNG, 290 md, 62 py, 20 json) |
| Python | 62 files, 29,449 lines (plus 2,587 lines of JS / HTML / CSS / PowerShell) |
| Dead, superseded or one-off Python | 20 of 62 files, about 2,340 lines (8%); plus about 200 lines of unreachable code inside live files |
| Tracked bytes that should go | about 5.4 MB of 13.2 MB (41%): `out/` leftovers 4.8 MB, `viz/` 0.62 MB |
| Duplicate helper definitions | about 60 across 12 helper families (list in 2.3) |
| Functions of 80 lines or more | 42; the worst are `compute` 403, `state_read.build` 309, `query.ability_numbers` 256, `structured/build.build` 247, `buy_moment.render` 241 |
| Tests | 91 tests in 4 modules, about 10 s, all pass on this machine; calculator self-check 0.6 s, 0 failures |
| Fresh clone | the three README commands work; the tests do not (details in 3.3) |

Verdict: the code is better than "written fast by many agents in two days" suggests in the small (functions are
mostly short, constants are mostly named, the calculator's assumptions block is good, the hub is careful). It is bad
in the large. Modules talk to each other by printing text and re-parsing it, one 1,492-line file cannot be imported,
the same ten helpers are re-typed in every folder, and a quarter of the tree is first-day experiments that nothing
calls. All of that is fixable in a few sittings without changing behaviour.

The five worst problems, in order:

1. **Text is the interface between modules.** Code renders prose, then other code regex-edits that prose (2.1).
2. **`data_tools/match_facts.py` is one flat script**: 1,015 of its 1,492 lines run at module level, `argparse`
   runs at import, there is no `main`. It can only be used through a subprocess (2.2).
3. **Copy-paste instead of a shared module**: seconds-to-`m:ss` exists 9 times, "inventory at time t" 6 times,
   `items.json` is loaded at 12 separate sites (2.3).
4. **Import and error plumbing**: 17 files patch `sys.path`, `coach/` and `live/` import each other, library
   functions raise `SystemExit` (19 places) and callers catch it (11 places) (2.4).
5. **Hidden setup**: half the code needs `data/api_assets/*.json`, which no tracked script fetches; tests fail
   instead of skipping when data is missing (3.3).

Things that should not be public are in 1.4. The one that needs a decision today: **`out/build_adherence.json`
carries 171 build titles, 29 of them with a streamer link or handle**, and Reddit usernames are still in git history.

---

## 1. Inventory

Verdicts: **live** = used and needed; **merge / split** = live but in the wrong shape; **dead** = nothing calls it
(successor named); **one-off** = ran once, belongs in an archive folder. "Called by" comes from grepping imports and
command lines in code, tests and non-log docs.

### 1.1 Python and scripts, file by file

**calc/**

| File | Lines | What it does | Called by | Verdict |
|---|---:|---|---|---|
| `deadlock_calc.py` | 2,856 | Loads game files, computes a hero's numbers, prints reports and comparisons, self-check, CLI | `record_check`, `coach/tools`, `build_hero_sheets`, `live/state_read`, tests, README | live; split (report text and self-check out; add a function-level compare, see 2.1) |
| `item_models.py` | 1,608 | About 150 small per-item models in a decorator registry | `deadlock_calc` only | live, fine |
| `record_check.py` | 399 | Compares the calculator's stat panel with match-record samples | CLI (docs), `RecordCheckTests` | live developer tool; needs private data |

**coach/**

| File | Lines | What it does | Called by | Verdict |
|---|---:|---|---|---|
| `tools.py` | 1,256 | The six model tools, their definitions, `run_tool` | `coach_live`, `review`, tests, CLI | live; the calculator and what_answers wrappers need rewriting (2.1) |
| `loop.py` | 165 | Tool loop over the Messages API, the call injected | `coach_live`, `review`, tests | live, fine |
| `review.py` | 543 | Post-match review: fetch record, run match_facts, build request, call model | CLI; tests for request shape | live; takes 14 names from `live/coach_live.py` (2.4) |
| `render_state.py` | 47 | First-day Overwolf-shaped snapshot to text | nobody (only AGENTS.md setup) | dead; successor `live/state_read.py` + `live/buy_moment.py` |
| `scenario.json`, `rationale_prompt.md` | | Inputs of the first-day pipeline | `render_state.py`, nobody | dead with it |
| `snapshot_prompt.md`, `review_prompt.md` | | Prompt templates | `coach_live.TEMPLATE`, `review.py` | live |

**data_tools/** (a junk drawer: generators of tracked pages, fetchers, the post-match core, and one-offs)

| File | Lines | What it does | Called by | Verdict |
|---|---:|---|---|---|
| `match_facts.py` | 1,492 | Post-match facts page from one match record | `review.py` and its test, both by subprocess | live; rewrite into functions (2.2) |
| `build_hero_sheets.py` | 1,054 | Generates `ontology/heroes/*.md` | CLI | live |
| `build_effects_page.py` | 490 | Generates `ontology/mechanics/effects.md` | CLI | live |
| `build_stats.py` | 592 | Generates `stats/` from deadlock-api, cached | CLI | live; date window is two hard-coded constants (lines 23-24) |
| `build_source_index.py` | 602 | Generates `playbook/sources_index.*` from `data/sources/` | CLI | live; cannot run without private data |
| `recount_sources.py` | 359 | Rewrites the "who says it" lines in `playbook/situations/` | CLI, once on 2026-12-13 | live as a re-runnable job |
| `fetch_match_record.py` | 65 | Fetches one match record | CLI; in no doc | merge: duplicates `review.py:59-100` |
| `fetch_matches.py`, `fetch_builds.py`, `build_examples.py`, `analyze_builds.py` | 209 | First-day training-data experiment | nobody | one-off; archive |
| `fetch_pages.py`, `fetch_transcripts.py`, `save_firecrawl_reddit.py`, `save_firecrawl_yt.py` | 386 | How the playbook sources were gathered | nobody (`sources_fetched.md` cites them) | one-off; archive. `fetch_transcripts.py` needs a pip package |
| `fetch_wiki.py` | 168 | Bulk mirror of deadlock.wiki through its API | nobody; in no doc and no log | **delete**: it does what AGENTS.md:203-216 forbids (scripted requests, bulk copy) |

**eval/**

| File | Lines | What it does | Verdict |
|---|---:|---|---|
| `test_coach_tools.py`, `test_gameplay_regressions.py`, `test_match_facts.py` | 1,127 | Tests | live (section 3) |
| `make_cases.py` | 133 | "Throwaway" (its own word): built the 12 cases | one-off; needs gitignored `data/sample_matches.json` |
| `score.py` | 25 | Scored the v1 answers | one-off; Windows-only (`root + r"\eval\labels.json"`), guesses its own key names (lines 5-14) |
| `postmortem_v1_facts.py` | 279 | "Throwaway": dump behind `postmortem_v1.md` | one-off; `ROOT` is an absolute path with the user name (line 8) |

**hub/**: `server.py` 803, `app.js` 780, `index.html`, `style.css`, `status.json`. Live and in good shape. One real
defect in the path rule (2.7).

**live/**

| File | Lines | What it does | Called by | Verdict |
|---|---:|---|---|---|
| `capture_tab.ps1` | 78 | Saves a frame on Tab and 0.7 s after B | user | live, clean |
| `coach_live.py` | 1,426 | Live loop, plus prompt assembly, the API client, prices, the buy-request glue | CLI; `review.py`, `buy_session.py` | live; split (2.4, step 7) |
| `state_read.py` | 1,284 | Reading to state facts (`build`) and text (`render`) | `coach_live`, `buy_memory`, `buy_moment`, CLI | live |
| `buy_moment.py` | 660 | Shop frame to the buy block; build memory | `coach_live` | live; `render` is 241 lines |
| `buy_memory.py` | 538 | Match memory from Tab frames; finds the local player | `coach_live`, `buy_moment`, `buy_session` | live |
| `match_state.py` | 350 | Per-match memory: roster, id votes, last good values | the three above | live |
| `buy_session.py` | 135 | Batch: read saved frames, write buy requests | CLI; documented only in its docstring | live developer tool |
| `read_frame.py` | 594 | One screenshot to one reading JSON | `coach_live`, `buy_session`, CLI | live |
| `read_scoreboard.py`, `read_digits.py`, `read_kda.py`, `read_names.py`, `read_shop.py`, `read_abilities.py`, `ocr_win.py` | 1,941 | The readers | `read_frame` | live. `read_kda.py:204-212` imports the scoring script (wrong direction) |
| `fetch_icons.py` | 104 | Downloads icons to `data/icons/` | CLI | live setup script; flat, belongs with the fetchers |
| `score_reader.py`, `score_shop.py`, `score_abilities.py` | 717 | Score the reader against a match record | CLI; need private frames and records | live developer tools; move to `live/scoring/` |
| `build_timeline.py` | 255 | Stitches readings into `timeline.md` | nobody | **dead**: the owner ruled this approach out (AGENTS.md:44-51); successors `match_state.py` / `buy_memory.py` live and `match_facts.py` after the game |

**ontology/**

| File | Lines | What it does | Called by | Verdict |
|---|---:|---|---|---|
| `build_corpus.py` | 217 | Generates `out/items.md`, `out/heroes/*.md` | CLI | live (items.md is in every prompt) but a flat script sitting among dead ones; move with the generators |
| `build_graph.py`, `check_claims.py`, `check_playbook.py`, `wiki_seed.json`, `playbook_seed.json` | 249 | First-day graph and claim checker | each other only | superseded by `ontology/structured/`; archive (the owner asked to keep them, AGENTS.md:73-74) |
| `structured/build.py` | 968 | Builds the three JSON files and `REPORT.md` | CLI, tests | live |
| `structured/ability_effects.py`, `item_effects.py` | 1,358 | The reviewed effect tables, written as calls | `build.py` | live, fine. The "836-line function" is a fact table, not logic |
| `structured/query.py` | 2,352 | Load, query, text cards, ability numbers, graph view, CLI | everything | live; big but coherent |
| `structured/audit.py` | 305 | Writes `REPORT.md` | `build.py` | live, but `FAMILIES`, `source_rows` and `compare` (lines 8-121) are unreachable: the branch at 296-303 always skips them now that `effects.md` is generated |
| `structured/questions.py`, `upgrade_ops.py`, `test_interactions.py` | 748 | Question cases, upgrade arithmetic, tests | | live |

**viz/** (`build_data.py` 590, `index.html`, `template.html`): **dead**. Its own README says "old explorer ... no
longer current"; the successor is the hub's graph previews. Only reference: one link at `hub/app.js:561`.

**Unreferenced functions inside live files** (name appears once in all tracked Python and JS):
`deadlock_calc.py` `prop_value` (445), `ehp_vs_mix` (1829), `gain_text` (2012); `match_facts.py` `first_owned`
(133), `at_sample` (798); `buy_moment.py` `clock_from_tab` (589), `clock_from_history` (599); `coach_live.py`
`grouped_item_index` (224), `short_item_index` (233), `MS_secs` (926); `score_reader.py` `kda_value` (160);
`state_read.py` `cap_sec` (153). About 95 lines.

### 1.2 Folders that are not code

| Folder | Size | What it is | Verdict |
|---|---:|---|---|
| `out/` | 5.0 MB | Two live generated inputs (`items.md`, `heroes/`) mixed with first-day leftovers | Keep `items.md` and `heroes/`. Remove `sample_examples.jsonl` (4.3 MB, read only by `eval/make_cases.py`), `graph.json` (364 KB, read only by dead code), `build_adherence.json`, `rationales.json`, `state_bundle.txt`, `sizes.txt`, `patches_recent.md` |
| `ontology/heroes/`, `stats/`, `ontology/mechanics/effects.md`, `ontology/structured/*.json` | 3.5 MB | Generated, tracked | Fine: this is the public artifact. I regenerated `out/items.md`, `out/heroes/`, all 45 hero sheets and `effects.md` into a scratch folder and they are byte-identical to the tracked copies (line endings aside) |
| `viz/` | 0.62 MB | Dead explorer | Delete |
| `prompts/` | 11 KB | Two prompts given to another model for a red-team | Not code and not a coach prompt; move beside the audit reports |
| `eval/` | 0.31 MB | Tests, mixed with the records of the first experiment (cases, answers, post-mortem, theorycraft) | Split: tests to `tests/`, the rest is documentation of an experiment |
| `logs/` | 0.67 MB, 54 files | Job logs | Keep (section 4.5) |
| `hub/` | 0.12 MB | Local web page | Fine. `status.json` is a hand-edited status file that gets its own commits |
| `live/glyphs/` | 327 PNG, 34 KB | Single digits cut from the scoreboard, at most 11x14 px, one file per sample | Used by `read_digits.load_templates`. Fine |
| `live/glyphs_kda/` | 20 PNG | 13x13 digit prototypes | Used by `read_kda.py`. Fine |
| `live/glyphs_names/` | 25 PNG | Hero names as 8 px high text strips | Used by `read_names.py`. Only 25 of 45 heroes have one |
| `live/glyphs_shop/` | 3 PNG | Owned tick, owned stamp, padlock | Used by `read_shop.py`, `read_frame.py`. Fine |
| `live/glyph_labels/` | 5 JSON | By-eye labels for five frames | Read only by `build_timeline.py` (dead). Goes with it |

### 1.3 Tracked that should not be, and `.gitignore`

`.gitignore` is four lines (`data/`, `__pycache__/`, `*.pyc`, `.env`). It misses:

- `.claude/` : `.claude/launch.json` is tracked and holds an absolute path with the Windows user name.
- `.DS_Store` (the main machine is a MacBook), `.venv/`, `.vscode/`, `.idea/`.
- Nothing stops the next big generated file landing in `out/`. After pruning, ignore `out/*` except `items.md`
  and `heroes/`.

Largest tracked files: `out/sample_examples.jsonl` 4.3 MB, `ontology/structured/relations.json` 0.92 MB,
`entities.json` 0.77 MB, `viz/index.html` 0.55 MB, `out/graph.json` 0.36 MB. No screenshots, hero portraits or item
icons are tracked; `live/fetch_icons.py` writes those to gitignored `data/icons/`.

Eleven files start with a UTF-8 byte-order mark (written by PowerShell): `data_tools/fetch_pages.py`,
`eval/make_cases.py`, `eval/score.py`, `live/ocr_win.py`, the five `glyph_labels` JSONs, two logs. Python tolerates
it; `ast.parse` on the text and strict JSON readers do not.

### 1.4 Against the repo's own sharing rules

The rule (AGENTS.md:75-79): no raw transcripts, no player names, no game art; playbook entries paraphrase and cite.

| What | Where | Severity |
|---|---|---|
| **Build titles carrying creator handles** | `out/build_adherence.json`: 171 `"build"` values, 29 with a streamer link or handle, others are plain player handles. Also the `BUILD:` and "in build:" lines of `eval/postmortem_v1_facts.txt` (20 lines) and one in `eval/postmortem_v1.md` | **Fix now.** Nothing reads the JSON. `logs/2026-12-13_buy_moment.md:6-7` already shows the right habit ("the loaded build's title") |
| **Reddit usernames in git history** | Removed from HEAD on 2026-12-13 (131 occurrences, 7 playbook files), but `playbook/REDTEAM.md:383-385` says history was not rewritten. Confirmed: commit `b778eab` of `playbook/macro.md` still has 8 `u/` handles. The remote is public | Owner decision: rewrite history or accept it |
| The owner's own match ids | Hard-coded in `coach/review.py`, `live/state_read.py:70`, five reader docstrings, `data_tools/match_facts.py:247` (with a hero name), both test modules, `live/NOTES.md`, AGENTS.md:51, about 15 logs | A match id plus the hero is enough to find the account on deadlock-api. Not a rule breach as written; worth knowing before the subreddit post |
| Player handles inside cited video titles | `playbook/sources_fetched.md` title column | Citation of public videos. Acceptable; note it |
| Reddit comment ids | `playbook/counter_buying.md:530-554` and similar (`c:...`) | Lead back to a user in one click. Minor |
| Raw transcripts | None tracked, none in history (no path was ever deleted: 760 paths ever, 760 now) | Clean |
| Game art | None. The glyph folders are digits and UI marks a few pixels across, 50 KB in total. They are fragments of Valve's font and UI, so strictly not "nothing from the game", but they are functional templates, not art anyone would recognise | Low. Say so in the README rather than pretend |
| Account ids, Steam ids | None tracked (grep for `account_id`, `steam_id`, 17-digit ids: only field names) | Clean |
| Reddit usernames in HEAD | None found (`u/` pattern over all tracked files: 0 hits) | Clean |

---

## 2. Code quality

### 2.1 Text is the interface (the worst problem)

A value is computed, rendered to English, and then another module pulls it back out with `startswith` and regexes.
Every later fix is another filter on the prose, which is why the comments read "round 4", "round 6", "round 7".

- **The model tools call the calculator's command line in-process.** `coach/tools.py:254-355` turns the JSON input
  into an `argv` list (`["--souls", ...]`), calls `c.main(argv)` with stdout captured (`_captured`, 225-235), then
  filters the printed text by prefix: `ln.startswith(("target:", "note:"))`, `" | souls " in ln`,
  `ln.startswith("COMPARE for")` (344-352), `"Assumptions in use:"` (408). Error messages meant for a terminal are
  rewritten for the model: `.replace("Try --list-items", "give item names as in the shop")` (597, 717). So the path
  is dict, to argv, to argparse, to print, to captured string, to line filter.
- **`_answers_at_shop` regex-scans prose for 156 item names.** `coach/tools.py:708-760` takes the *text* of
  `answers_for_hero`, splits lines on `" → "` and `" — "`, and runs a regex per shop item per line to recover which
  item answers which effect. `ontology/structured/query.py:794` (`answers_for_hero_rows`) already returns that as
  rows.
- **The buy request is the state read with lines deleted.** `live/coach_live.py:844` drops lines matching
  `\s+(Slots|Souls in hand|Items \()`; `trim_state_for_buy` (902-918) skips from a line starting "Souls ranking"
  and drops lines matching `\s{4}W: `; `own_items_since` (878-899) edits one line found by
  `Calculator .*conditional effects not modelled: ` and inserts after a line starting `You (`. All of it breaks
  silently if `state_read.render` rewords a label. The data is available as the dict `R` one line earlier (837).
- **The item list is re-parsed from generated markdown.** `coach/tools.py:125-150` regexes `out/items.md`
  (`## (\w+) T(\d) \(([\d,]+) souls\)`, `### (.+?) — (.+)$`) to get name, slot, tier and cost that `Data.shop`
  already holds. `live/fetch_icons.py:54` does the same for names.
- **Hero sheets are parsed back.** `coach_live.py` `md_tables` (329), `sheet_section` (321), `damage_profile`
  (345), `ability_extras` (369), `parse_answers` (399); `coach/review.py` `md_heading_section` (157), `trim_sheets`
  (181), `trim_page` (239), `trim_enemy_cards` (359); `live/state_read.py:212` `parse_pages` reads the mechanics
  pages by heading.
- **The post-match facts come through a subprocess.** `coach/review.py:139-146`, because of 2.2.
- **The self-check reads a page.** `calc/deadlock_calc.py:2414` regexes `DPS ([\d.]+) \(sustained ([\d.]+)\)` out
  of `out/heroes/<slug>.md`.

Rough size of the habit: `coach/tools.py` has 29 `re.` calls and 12 `startswith`; `coach_live.py` 25 and 10.

Parsing a page a human edits is fine (the playbook, the mechanics prose). Parsing your own generator's output one
call later is not. Rule to adopt: functions return rows or dicts, and one `render` at the edge turns them into text.

### 2.2 `data_tools/match_facts.py` is not a module

- `argparse` runs at import (lines 18-26); the match file is loaded at line 32; 1,015 of 1,492 lines are module-level
  statements; there is no `main` and no `__main__` guard. Output is built by calling a global `w()`.
- `sys.path.insert` and the import of the structured query sit at line 1081-1082, in the middle of the file.
- 38 lines join statements with semicolons (`t = int(round(t)); s = "-" if t < 0 else ""; t = abs(t); return ...`,
  line 54).
- Consequences: `review.py` and `test_match_facts.py` both shell out to it; nobody can reuse `inventory`, `mmss`,
  `iname`, `is_shop`, so `live/score_reader.py`, `calc/record_check.py` and `eval/postmortem_v1_facts.py` each
  carry their own copy; a failure halfway leaves no partial result.
- Four other flat scripts with no guard are less harmful because they are small or dead: `ontology/build_corpus.py`
  (111 module-level lines), `ontology/build_graph.py`, `data_tools/build_examples.py`, `analyze_builds.py`,
  `viz/build_data.py` (295), `eval/postmortem_v1_facts.py` (157), `live/fetch_icons.py`.

### 2.3 Duplicated helpers, with every location

| Helper | Locations |
|---|---|
| Seconds to `m:ss` | `mmss`: `calc/record_check.py:328`, `data_tools/build_stats.py:108`, `data_tools/match_facts.py:53`, `live/buy_memory.py:35`, `live/buy_moment.py:43`, `live/match_state.py:52`, `live/score_reader.py:41`. Also `fmt_sec` `live/state_read.py:142`, `fmt_clock` `live/build_timeline.py:32`, `clock` `eval/make_cases.py:44`, `clk` `eval/postmortem_v1_facts.py:29` |
| `m:ss` to seconds | `clock_sec` `live/state_read.py:135` and `live/build_timeline.py:27`; `clock_s` `live/match_state.py:45`; inline `live/buy_moment.py:316-318` |
| `HHMMSS` to seconds | `secs`: `live/match_state.py:40`, `live/score_shop.py:40`, nested in `live/score_reader.py:103` and `data_tools/match_facts.py:1397`; `cap_sec` `live/state_read.py:153` (unused) |
| Levenshtein distance | `edits`: `live/coach_live.py:118`, `live/match_state.py:59`, `live/state_read.py:162`. Identical bodies |
| Load a JSON file | `calc/deadlock_calc.py:274`, `calc/record_check.py:62`, `data_tools/match_facts.py:28`, `live/score_reader.py:36`, `ontology/build_corpus.py:15`; plus 66 inline `json.load(open(...))` that never close the file, in 29 files |
| Slug of a name | `data_tools/build_hero_sheets.py:86`, `data_tools/build_stats.py:113`, `live/coach_live.py:114`, `live/fetch_icons.py:29`, `ontology/structured/build.py:184`, inline `calc/deadlock_calc.py:2411` |
| Inventory at time t from a match record | `data_tools/build_examples.py:19`, `eval/make_cases.py:25`, `eval/postmortem_v1_facts.py:91`, `data_tools/match_facts.py:97`, `live/score_reader.py:71`, `calc/record_check.py:87` (`held_at`) |
| "An upgrade consumes its components" | `calc/deadlock_calc.py:344`, `live/match_state.py:134`, `live/buy_moment.py:233`, `live/score_shop.py:70`, inline twice at `live/coach_live.py:862` and `:885` |
| Item id to name, is it a shop item | `iname`: `match_facts.py:45`, `postmortem_v1_facts.py:33`, `score_reader.py:68`. `is_shop`: `record_check.py:75`, `match_facts.py:43`, `read_frame.py:107` |
| Loading `data/api_assets/items.json` / `heroes.json` | 12 sites: `calc/record_check.py:69-70`, `coach/review.py:103` and `:225-227`, `data_tools/build_stats.py:128-129`, `data_tools/match_facts.py:34-36`, `live/buy_memory.py:240-241`, `live/buy_moment.py:210`, `live/match_state.py:310`, `live/read_scoreboard.py:127`, `live/read_shop.py:401`, `live/score_reader.py:51-52`, `live/score_abilities.py:28-29`, `live/fetch_icons.py:13-14`. Each builds its own lookup dicts |
| Reading values off a game card | `num`: `deadlock_calc.py:279`, `item_models.py:72`, `build_hero_sheets.py:56`. `scales`: `deadlock_calc.py:291`, `item_models.py:81`, `build_hero_sheets.py:113`, `upgrade_ops.py:26`. `card_props`: `item_models.py:85`, `build_hero_sheets.py:121`. `number`: `ability_effects.py:39`, `structured/build.py:267`, `upgrade_ops.py:17`. `value_at`: `ability_effects.py:44`, `upgrade_ops.py:63`. `clean` (strip tooltip markup): `build_hero_sheets.py:90`, `build_corpus.py:34`, `structured/build.py:212` |
| Clip a string | `coach/tools.py:153` and `live/coach_live.py:301` (identical), `live/state_read.py:265` |
| Markdown section or table parsing | `build_hero_sheets.py:345`, `viz/build_data.py:119`, `coach_live.py:164`, `:321`, `:329`, `review.py:157`, `tools.py:125`, `:812`, `state_read.py:212`, `hub/server.py:151` |
| Reader image helpers | `zn`: `read_kda.py:141`, `read_names.py:71` (identical), `read_scoreboard.py:120`. `_zn`: `read_frame.py:140`, `read_shop.py:90` (identical). `fuzzy`: `read_frame.py:40`, `read_shop.py:77`. `player_x`: `read_digits.py:35`, `read_kda.py:49` |
| Reader start-up (icons, features, templates, name lists) | `read_frame.py:581-588`, `coach_live.py:962-966`, `coach_live.py:1102-1106`, `buy_session.py:47-51` |
| Request assembly and small I/O | `request_body`: `review.py:389`, `coach_live.py:647`. `rel`: `review.py:55`, `coach_live.py:97`. `read_text`: `hub/server.py:125`, `coach_live.py:101` |
| HTTP GET with a User-Agent | 10 `urlopen` sites; two different agent strings (`deadlock-ontology-hobby/0.1` nine times, `deadlock-coach/0.1` twice) |
| Game build number | `version.txt` parsed at 6 sites; the literal `6913` typed into 7 Python files, including text the model reads (`coach/tools.py:46`, `:161`) |
| Constants | `BASE_SLOTS, FLEX_SLOTS, FLEX_CELLS`: `live/state_read.py:69-72` and `live/buy_memory.py:30-31`. Tier prices: literal at `live/buy_moment.py:329`, from data at `live/state_read.py:283` |
| Whole features | `ability_numbers` exists twice, `calc/deadlock_calc.py:634` (173 lines) and `ontology/structured/query.py:1775` (256 lines), kept honest by a cross-check at `deadlock_calc.py:2483`. The other auditors cover whether both should exist; from a code-health view it is two implementations of one thing. `live/state_read.py:97-106` `ANSWERS` is a hand-typed list of counter items that the structured files also hold |

### 2.4 Imports and error plumbing

- **`sys.path` is patched in 17 files** (list: grep `sys.path.insert`). The cause is that the docs tell everyone to
  run `python -I`, which removes the script's folder from the path (`calc/deadlock_calc.py:420` says so).
- **`coach/` and `live/` import each other.** `coach/review.py:43` imports `live/coach_live.py` as `LV` and uses 14
  of its names (`call_api`, `cost_usd`, `hero_sheets`, `rules_block`, `opinion_layer`, `template_prompt`,
  `RULES_PAGES`, ...). `live/coach_live.py:51-52` imports `coach.tools` and `coach.loop`. The API client and the
  price table live in the screen-reading folder.
- **22 imports inside functions in `coach_live.py`** (268, 315, 794, 802, 813-815, 922, 927, 936-939, 979, 999,
  1020, 1035, 1093-1097), the same sibling module up to six times. They exist so a dry run does not load numpy.
  That leads to wrapper functions named after module aliases: `MS_cap` (921), `MS_secs` (926),
  `BM_latest_tab_path` (1034); and `IM_INNATE_PCT` in `calc/record_check.py:134`.
- **The calculator is loaded under three names**: `deadlock_calc` (via `calc/` on the path), `calc.deadlock_calc`
  (`eval/test_gameplay_regressions.py:13`), and two `importlib` copies (`test_interactions.py:456`, `:492`). It keeps
  settings in module globals, and `selfcheck` flips one in place (`global CLIP_ROUNDING`, 2385-2396, restored by
  hand in the `except`).
- **A module global is monkeypatched as a hook**: `SR.CLOCK_AT = (lambda d: ...)` in a `try/finally`,
  `live/coach_live.py:835-840`.
- **`SystemExit` is the exception type.** 19 `raise SystemExit` in library functions (`find_hero`, `find_item` and
  the `parse_*` functions in `deadlock_calc.py`; `state_read.build`; `review.roster`; `coach_live.offline_buy_block`,
  `template_prompt`), and 11 `except SystemExit` to turn them back into errors (`coach/tools.py:232`, `:439`, `:596`,
  `:716`; `coach_live.py:784`, `:1183`, `:1299`; `state_read.py:601`, `:638`; `deadlock_calc.py:2042`;
  `buy_session.py:123`). One `ValueError` subclass would do.
- **Swallowed failures.** Not many, and most are deliberate and say why ("the memory must never stop the coach",
  `coach_live.py:1167`). The ones to fix: `live/buy_moment.py:333` `except Exception: pass` around a price lookup
  that then falls back to a hard-coded price table; `live/buy_memory.py:212` binds `e` and drops it;
  `calc/deadlock_calc.py:1898` returns `""` on any exception from the structured files; `data_tools/fetch_builds.py`
  and `analyze_builds.py` (archive anyway).
- **`Data` is rebuilt per tool call**: `c.Data(c.DEFAULT_DATA)` at `coach/tools.py:394`, `:432`, `:592`, `:641`,
  `:713`, each re-reading the game JSON.

### 2.5 The ten biggest files

| File | Long functions and what they mix | Other notes |
|---|---|---|
| `calc/deadlock_calc.py` 2,856 | `compute` 403 lines, 21 parameters: item totals, investment, gun, abilities, health, lifesteal, the conditional models, all in one scope with 6 closures. `main` 193: argument parsing, validation and dispatch. `print_report` 149, `print_compare_compact` 141, `print_compare` 130: three renderers sharing no row model. `ability_numbers` 173 | The assumptions block (lines 19-166) is the best-commented code in the repo: every setting named, with source tag and the test that would settle it. 31 comments narrate dates. No function returns a comparison; only printers do |
| `ontology/structured/query.py` 2,352 | `ability_numbers` 256 lines, 17 parameters; `graph_for` 115; `interaction` 102 | State lives in seven module globals filled by `load()` (line 37). One file holds loading, queries, three text renderers, the timer maths, the hub's graph view and a CLI. Coherent enough to leave |
| `calc/item_models.py` 1,608 | none | About 150 functions all named `_`, registered by decorator; a traceback says "in _". 21 lines over 160 characters |
| `data_tools/match_facts.py` 1,492 | the whole file | See 2.2 |
| `live/coach_live.py` 1,426 | `Coach.process` 153: read, memory, state read, request, model call, publish. `buy_request_parts` 67 | Five jobs in one file: prompt assembly (143-645), API client and prices (647-763), buy glue (780-1070), the loop (1073-1370). 17 history comments. A 40-line cost table for four model ids |
| `live/state_read.py` 1,284 | `build` 309: flags, clock, souls gap, who is fed, enemies, damage panel, local player, slots, in commented sections. `render` 155. `match_source` 85 | Thresholds are named and explained in the docstring (lines 12-30). Inline numbers have their measurement beside them (787-797). Regexes for OCR damage (114-118) are unreadable but commented with the strings they were built from |
| `coach/tools.py` 1,256 | `_calculator` 102: validation plus argv building. `t_ability_numbers` 93. `_answers_at_shop` 86 | 295 lines are constants (tool definitions, the `[kind: ...]` labels). Input validation is thorough. The problems are 2.1 |
| `data_tools/build_hero_sheets.py` 1,054 | `main` 206, `ability_block` 106, `lean_rules` 102 with 12 parameters | A generator; reproducible (checked). Leave |
| `ontology/structured/build.py` 968 | `build` 247 with 8 closures; `damage_rows` 82 | 128 lines of lookup tables at the top. Covered by a reproducibility test. Leave |
| `live/buy_moment.py` 660 | `render` 241 with 8 parameters: souls, slots, the build, sold items, memory, tool arguments, each a commented block | 25 chains of `(x.get('a') or {}).get('b')`. Hard-coded prices at 329 |

Also bad and not in the top ten: `eval/postmortem_v1_facts.py` (12 lines over 160 characters, longest 470; absolute
path), `eval/score.py`, `data_tools/build_stats.py` (`main` 221 lines, `baselines` 143, 36 history comments).

### 2.6 Undocumented dicts, naming, history comments

- **The reading JSON has no schema.** It is the contract between the reader and everything after it, and it is
  written down nowhere (`live/NOTES.md` and `read_frame.py` describe fields in passing). Consumers defend with
  `(rd.get('hud') or {}).get('level') or {}).get('value')`: 25 such chains in `buy_moment.py`, 21 in
  `buy_memory.py`, 16 in `coach_live.py`. The same object is called `d` (11 function signatures), `rd` (9), `q` (5),
  `rec` (2), `cur`, `reading` and `aug`.
- **The match memory is one dict three modules write into**: `match_state.new_state()` (line 89) at the top level,
  `buy_memory.new_buy()` under `st['buy']` (39), `buy_moment.new_shop()` under `st['shop']` (70). Workable; say so in
  one comment.
- **Single letters mean different things per file.** `R` is the calculator's result in `deadlock_calc.py` and the
  state read in `state_read.py` and `coach_live.py`. `A` is the assumptions dict in the calculator and the argparse
  namespace in `match_facts.py`. `T` is fight seconds in the calculator and the glyph templates in `live/`. `D`,
  `I`, `B(st)`, and module aliases `C`, `Q`, `SR`, `BM`, `BMM`, `MS`, `RF`, `SB`, `DG`, `CT`, `CL`, `LV`, `SQ`.
- **Three functions called `build`, three called `damage_section`, two called `render`, two called
  `ability_numbers`**, each meaning something else.
- **Test classes are named after test rounds**: `CalculatorRound6Tests`, `CalculatorRound7Tests`
  (`eval/test_coach_tools.py:466`, `:620`).
- **Comments that narrate history instead of explaining**: about 250 lines across the tree match a date, "round N",
  "was", "no longer" or "legacy" (36 in `build_stats.py`, 31 in `deadlock_calc.py`, 17 in `coach_live.py`). Examples:
  `coach_live.py:191-199` ("round 2 ... round 6 ... round 4 ..."), `:879` ("Round 7: ..."), `calc/README.md:41`
  ("Options (old ones unchanged) ... New: ..."). The measured reason is worth keeping ("the test coach used none of
  these sections"); the round number and date belong in the log.

### 2.7 Machine assumptions

- **Screen size**: the reader works at 3440x1440 only and says so honestly; `read_frame.py:447-475` refuses other
  sizes with a message. Fine for now, and already on the hub's list.
- **Windows only**: `capture_tab.ps1` and `ocr_win.py` (winrt). The owner's main machine is a MacBook, so the live
  path cannot run there. Key codes are fixed (Tab, B; `capture_tab.ps1:56`, `:67`), so a rebind breaks capture.
- **Absolute paths with the user name**: `eval/postmortem_v1_facts.py:8`, `.claude/launch.json`, `hub/README.md`
  (twice), `live/README.md`, `calc/README.md`, and 20 logs.
- **Working directory**: scripts find the root from `__file__`, so they run from anywhere. The tests need the repo
  root as the working directory (`python -m unittest eval.test_...`).
- **Python version**: README says 3.10+. I found no syntax newer than that (no nested same-quote f-strings, no
  backslash in f-string expressions, no `match`), but only 3.13 is installed here, so that is unverified.
- **"Standard library only"** is true for `calc/`, `coach/`, `hub/`, `ontology/` and most of `data_tools/`. It is
  false for the whole reader (numpy, pillow, seven winrt packages, listed only at `live/NOTES.md:168-171`) and for
  `data_tools/fetch_transcripts.py`. There is no requirements file.
- **Hub path rule is a deny-list** (`hub/server.py:72-91`): everything under the repo is served except `.git` and
  most of `data/`. In a scratch copy I put a dummy `.env` in the root and `GET /.env` returned it (200);
  `/.claude/launch.json` too. `.gitignore` lists `.env`, so someone expects one to exist, and `--lan` binds to
  every interface. Refuse dotfiles, or serve only the known folders and extensions.

Magic numbers are a smaller problem than I expected. The calculator's are named and sourced; the state read's are
named and described; the reader has about 60 inline pixel and colour thresholds, most with a comment saying what
they were measured on.

---

## 3. Tests

### 3.1 What they protect

| Module | Tests | Protects |
|---|---:|---|
| `eval/test_coach_tools.py` | 29 | The tool loop with a fake model (round caps, error results); each tool's happy path and the specific calls that went wrong in earlier coach tests; sheet and tool agreeing; calculator against three match records; review request shape |
| `eval/test_gameplay_regressions.py` | 24 | Structured queries and calculator answers on named game interactions (written by the red team); the self-check rejecting drift |
| `ontology/structured/test_interactions.py` | 25 | The structured build: question cases, units, card sizes, wiki rows, and that a rebuild reproduces the tracked JSON |
| `eval/test_match_facts.py` | 13 | The facts page for two specific matches, by running the script as a subprocess |

Self-checks: `calc/deadlock_calc.py --selfcheck` (every hero and item loads, DPS against file values, tooltip
arithmetic, 360 ability states cross-checked against the structured query) is the most valuable single check in
the repo and needs only the game dump.

Run on this machine, all data present: 29 + 24 + 13 + 25 = **91 tests, all pass, 10.2 s** of test time
(4.3, 1.8, 0.9, 3.2). Self-check: **0.6 s, 0 failures**.

### 3.2 Brittle, and missing

- **About 250 `assertIn` checks against exact output strings.** They pin wording, so any rewording of a tool result
  fails tests that are really about numbers. Extreme case, `eval/test_match_facts.py:171`:
  `"21:00-24:00 244 of 1,541 aimed (16%; known 13%: Metal Skin (bullet) 12, bullet pickups 1);"`.
- **Seven length caps** on tool output (`test_coach_tools.py:260`, `267`, `269`, `316`, `343`, `381`, `399`). One
  already carries its own history: `assertLess(len(out), 1800)  # 1,600 until round 7 added ...`. Fine as a budget,
  but name the budget in one place.
- **Tests keyed to private matches**: 12 of 13 match_facts tests and three classes in `test_coach_tools.py` assert
  facts of the owner's own games. Nobody else can ever run them.
- **No test at all for**: every file in `live/` (readers, `match_state`, `buy_memory`, `buy_moment`,
  `state_read.build`, `coach_live`), `hub/server.py` (including the path rule), all page generators in
  `data_tools/`, `coach/review.py` beyond one request-shape test. The reader's only checks are
  `live/score_*.py`, which need private screenshots and records and print a report instead of passing or failing.
  The cheapest gain: commit two or three reading JSONs (they hold hero names, items and numbers, no player names)
  and test `state_read.build`, `match_state.update` and `buy_moment.render` on them. That covers the whole chain
  after the pixels with no image and no private data.

### 3.3 The fresh clone, honestly

Method: `git archive HEAD` into a scratch folder, then follow README.md and nothing else.

1. `git clone ... data/deadlock-data` (simulated by copying the local dump). Fine.
2. `python hub/server.py`: **works**. Page, `/api/status`, `/api/live` answered.
3. `python calc/deadlock_calc.py --selfcheck`: **works**, 0 failures, also without `-X utf8`.

That is the end of the README. It does not mention the tests, the tools, the live coach, the review, or any further
data. Going on:

| Attempt | Result |
|---|---|
| Tests **before** step 1 | Failures, not skips: `test_coach_tools` 11 failures and 3 errors (`FileNotFoundError ... english.json`), `test_interactions` 1 error, self-check a traceback |
| Tests after step 1 | `test_gameplay_regressions` 24 pass; `test_interactions` 25 pass; `test_coach_tools` 1 error and 2 skipped (`RecordCheckTests.setUpClass`, line 558, has no skip guard for `data/api_assets`); `test_match_facts` **12 of 13 skipped** |
| `python coach/tools.py --list` | works |
| `live/read_frame.py` with no arguments | `IndexError`, no usage line |
| Anything in `live/` | needs numpy, pillow and winrt (not in the README), `data/icons/` (made by `fetch_icons.py`), and `data/api_assets/` |
| `coach/review.py`, `match_facts.py`, `record_check.py`, the score scripts | need `data/api_assets/heroes.json` and `items.json` |
| AGENTS.md setup block | 5 of 6 commands run; `build_examples.py` needs gitignored `data/sample_matches.json` |

**The gap that matters: nothing tracked fetches `data/api_assets/`.** Twelve load sites depend on it. The only
record of where it came from is one PowerShell line in `logs/2026-12-12_mechanics.md:38`.

There is also no single "after a patch, run these" list. The rebuild is six commands in three folders
(`build_corpus`, `structured/build`, `build_effects_page`, `build_hero_sheets`, `--item-notes`, `build_stats`), in
an order nothing documents, for a project whose first promise is "rebuilds every patch".

---

## 4. Documentation

### 4.1 README.md

- "Python 3.10+, no dependencies" is false for `live/`.
- The folder table omits `coach/`, `data_tools/`, `out/`, `viz/`, `prompts/`. The `live/` row describes the first
  day (one scoreboard screenshot); the last eight commits are all about shop frames and buy requests.
- Missing: how to run the tests, the tools, a review; that `data/api_assets` and `data/icons` exist and how to get
  them; that the reader is Windows and 3440x1440 only; a licence (it says none is chosen, which for a public repo
  means nobody may reuse it, the opposite of the stated goal).

### 4.2 AGENTS.md (312 lines)

The "v1 approach" section (lines 16-93) is current and is the real handoff. Most of the rest describes the first
afternoon.

| Lines | Says | Reality |
|---|---|---|
| 13 | The coach "checks the LLM's factual claims against the ontology before showing them" | Contradicted by lines 68-74 (no checker gating the answer) |
| 106-107 | "The LLM outputs structured claims, and a deterministic checker verifies them" | Shelved, per 73-74. Listed under "don't relitigate" |
| 117-138 "Repo layout" | Four folders, 14 files, plus `sources/` | Lists none of `calc/`, `live/`, `hub/`, `eval/`, `stats/`, `playbook/`, `logs/`, `ontology/structured/`, `ontology/mechanics/`, `ontology/heroes/`. Of the 14 files it lists, 12 are the dead first-day pipeline |
| 139 | "All scripts are Python standard library only ... They take paths as arguments" | False for the reader; most current scripts take defaults |
| 141-151 "Setup" | Clone to `..\deadlock-data` | README and line 264 say `data/deadlock-data`. One command needs a gitignored file |
| 155-193 "What exists and what we measured" | Corpus, graph (3,500 triples), claim checker, playbook check, training data, build adherence | All first-day. Nothing on the structured ontology (487 entities, 2,138 relations), the calculator, the tools, the hub, match_facts |
| 258 | "the model call itself untested as of this date" | Still true (`hub/status.json`: "No model is connected"), worth saying once, at the top |
| 269-279 "Known gaps" | Six tasks on `graph.json` | Line 73 says not to extend it. Items 1 and 2 are done in `ontology/structured/` |
| 290-295 Roadmap B | An Overwolf app | Line 233: default is not to apply |
| 203-216 | Wiki: no scripted requests | `data_tools/fetch_wiki.py` is tracked |

### 4.3 The other READMEs

- `calc/README.md`: accurate on content. Absolute Python path in the examples; "old ones unchanged ... New:".
- `live/README.md`: does not mention shop frames, B, `buy_moment`, `buy_memory` or `buy_session.py`. Cost section
  holds two generations of estimates and says so ("The older measurements below predate the tools"). Absolute path.
- `live/NOTES.md` (391 lines): a lab notebook in time order (Street Brawl first, then 6v6, then v2, then fixes).
  Its script table (157-165) lists `build_timeline.py` and omits `read_kda`, `read_names`, `read_shop`,
  `read_abilities`, `match_state`, and the buy files. It is a log; treat it as one.
- `hub/README.md`: accurate and detailed. Absolute path twice.
- `ontology/structured/README.md`: the best README here (how to ask, interface, rebuild and verify). Its last
  "rebuild" line still calls `audit.py` a comparison with the Markdown, which is now skipped.
- `ontology/heroes/README.md`, `stats/README.md`: generated, current.
- `viz/README.md`: says the folder is obsolete. Believe it.
- `playbook/`: no README. `situations.md` plays that part; `sources.md`, `sources_fetched.md` and
  `sources_index.md` are three overlapping source lists with no line saying which is authoritative.
- Audit reports are scattered among the code: `ontology/REDTEAM_codex.md`, `ontology/COMPARISON.md`,
  `data_tools/REDTEAM.md`, `playbook/REDTEAM.md`, `prompts/*.md`, and now `audit/`.
- Missing everywhere: the reading JSON's fields; one list of entry points (`buy_session.py`,
  `fetch_match_record.py`, `score_shop.py` and `score_abilities.py` are documented only in their own docstrings).

### 4.4 Do 54 job logs belong in the repo?

Yes, with two changes. They are the owner's stated spec for any later pipeline, they cost 0.67 MB, and they are the
only place some setup steps exist at all. But: (a) they are not documentation and should not sit at the top level
beside code; move them under `docs/logs/` with a five-line README saying what they are; (b) they need one scrub
pass before the subreddit post: absolute paths with the user name (20 files) and the owner's match ids (about 15
files). Anything a stranger needs (how to fetch `api_assets`) must be lifted out of a log into a script or the
README.

---

## 5. Cleanup plan

Each step stands alone. Verify after each with:

```
python -X utf8 -m unittest eval.test_coach_tools eval.test_gameplay_regressions eval.test_match_facts ontology.structured.test_interactions
python -X utf8 calc/deadlock_calc.py --selfcheck
```

and for steps that touch prompt assembly, diff `coach_live.py --buy-request <frame> --print-request` and
`review.py --dry-run --print-request` before and after on a saved frame and match. Those two diffs are the real
safety net. The approach audit calls this `evals/goldens.py` (its step 0); build that first.

### How this plan sits next to the other two audits

Two other reports are in this folder: `2026-12-14_approach.md` (target design, migration steps 0 to 10) and
`2026-12-14_calculator_and_tools.md` (what the calculator and tools should compute, order of work 1 to 8). They
are the authority on design and on the calculator. This plan is the housekeeping around them. Where we overlap I
point at their step and list only what they did not cover.

| Topic | Their step | What this audit adds |
|---|---|---|
| Deleting the day-one layer | approach, step 1 and section 2.7 | Their list omits `data_tools/fetch_wiki.py` (breaks the wiki rule), `live/glyph_labels/` (read only by the dead timeline script), the four source-gathering one-offs, `eval/postmortem_v1_facts.py`, the unreachable half of `structured/audit.py`, and the 12 unreferenced functions in 1.1. They delete where I archive; that is the owner's call and they say so too. Either way the privacy removals in step 0 below do not wait |
| One item catalogue and text helpers | approach, step 2 (`game/catalog.py`, `game/text.py`) | Use their names. Missing from their list: inventory-at-time-t from a match record (6 copies), the card-number helpers (`num`, `scales`, `card_props`, 3 to 4 copies), the reader's image helpers (5 copies), `load_json`, one HTTP GET with one agent string, one reader of `version.txt`, and replacing `SystemExit` as the library error |
| Packages, the `coach` and `live` cycle | approach, step 3 | Nothing; same finding (they count 32 `sys.path.insert` lines, I count the 17 files they sit in). Note that adding `__init__.py` changes how every documented command is run, so do the README in the same commit |
| Stop parsing generated text | approach, steps 4 to 6; calculator, 6.4 and step 7 | Nothing on design. My step 6 is the small version that can be done before their Snapshot exists |
| `match_facts.py` as functions | approach, step 10 | I would do it earlier: it blocks sharing the record helpers and it is the least importable file in the repo |
| Two ability-number routines, three compare printers | calculator, 5.3 and 6.4 | Nothing; not repeated here |
| AGENTS.md | approach, section 10 | Same table reached independently; mine adds the wiki-script contradiction and the setup path mismatch |
| **Not covered by either** | | What is public that should not be (step 0), `.gitignore`, the hub serving dotfiles, the missing `api_assets` fetcher, tests that fail instead of skipping, no requirements file, no rebuild script, the logs, the READMEs, the byte-order marks |

### Step 0. Privacy (do first)

| Action | Files | Risk |
|---|---|---|
| Remove `out/build_adherence.json`; replace build titles in `eval/postmortem_v1_facts.txt` and `postmortem_v1.md` with "build A", "build B" | 3 | None; nothing reads them |
| Decide: rewrite history to drop the Reddit usernames and build titles, or accept them. A rewrite is the one hard-to-reverse action here and changes every commit hash | repo | Owner's call |
| Hub: refuse dotfiles in `allowed()` | `hub/server.py` | Low |

### Step 1. Delete

| Delete | Evidence nothing needs it |
|---|---|
| `data_tools/fetch_wiki.py` | No import, no doc, no log names it; breaks the wiki rule |
| `viz/` (4 files, 0.62 MB) | Own README says obsolete; only reference is the link at `hub/app.js:561` (remove) and a line in `hub/README.md` |
| `live/build_timeline.py`, `live/glyph_labels/` | No import; the labels are read only by it. Remove the `timeline.md` case at `hub/server.py:87` and the "backwards-compatible flat list" at `live/read_shop.py:391` |
| `out/sample_examples.jsonl`, `graph.json`, `rationales.json`, `state_bundle.txt`, `sizes.txt`, `patches_recent.md` | Read only by archived scripts. Stop `build_corpus.py` writing the last two |
| `eval/score.py` | One-off, Windows-only, result kept in `eval/results_v1.txt` |
| Unreachable code: `audit.py:8-121` and the branch at 292-303; the 12 unreferenced functions in 1.1 | Name-count scan; tests cover `audit.report` through the build |

Touches about 20 files, removes about 5.4 MB and 1,250 lines of Python. Risk: low.

### Step 2. Archive (move, do not delete)

`archive/v0/`: `ontology/build_graph.py`, `check_claims.py`, `check_playbook.py`, `wiki_seed.json`,
`playbook_seed.json`, `coach/render_state.py`, `scenario.json`, `rationale_prompt.md`,
`data_tools/build_examples.py`, `analyze_builds.py`, `fetch_builds.py`, `fetch_matches.py`.
`archive/sources/`: `fetch_pages.py`, `fetch_transcripts.py`, `save_firecrawl_reddit.py`, `save_firecrawl_yt.py`.
`archive/eval_v1/`: `make_cases.py`, `postmortem_v1_facts.py`. One README line each: what it was, that it is not
maintained. Risk: none (nothing imports them). The owner asked for the claim checker to stay in the repo; it does.

### Step 3. Make a fresh clone work

| Action | Files | Risk |
|---|---|---|
| New `fetch_assets.py`: the three deadlock-api asset files into `data/api_assets/` (the command from the mechanics log) | 1 new | Low |
| Skip, not fail, when data is missing: guard `RecordCheckTests` and the classes that need the game dump | `eval/test_coach_tools.py`, `test_interactions.py` | Low |
| `requirements-live.txt` (numpy, pillow, the winrt packages) | 1 new | None |
| README: real folder table, the setup in order (dump, assets, icons), how to run tests, what is Windows-only | `README.md` | None |
| `.gitignore`: `.claude/`, `.DS_Store`, `.venv/`, `out/*` except `items.md` and `heroes/`; untrack `.claude/launch.json` | 2 | None |
| A `rebuild` script or README section: the six generators in order | 1 | Low |

### Step 4. One shared module

This is the approach audit's step 2; use its names (`game/catalog.py`, `game/text.py`). Four files, standard
library only. The first two are theirs, the last two are what their list leaves out:

- `game/catalog.py` (theirs): one loader over the game files and `items.json` / `heroes.json`: id and name
  lookups, cost, tier, slot, components, `is_shop`. Replaces the 12 load sites and `buy_moment.Items`,
  `record_check.Assets`.
- `game/text.py` (theirs, widened): `mmss`, `clock_to_s`, `hms_to_s`, `slug`, `edits`, plus `clip` and `load_json`.
- `game/paths.py` (added): `ROOT`, the default locations (`GAME_DATA`, `API_ASSETS`, `ICONS`, `STRUCTURED`) and
  `game_build()`, the one parser of `version.txt`, so `6913` stops being typed into tool descriptions.
- `game/record.py` (added): `shop_buys(player)`, `inventory_at(player, t, strict=False)` for a match record.

Also added: the card-number helpers (`num`, `scales`, `card_props`) get one home that `calc/`, the hero-sheet
generator and `ontology/structured/` share, and the reader's `zn`, `fuzzy`, `player_x` go into one `live/imgutil.py`.

Then replace the copies one family at a time, tests after each. Also: one `CalcError(ValueError)` in place of
`SystemExit` in library functions, caught once in `main`. Touches about 30 files, a few lines each. Risk: low to
medium (the `inventory` copies differ slightly on `<` against `<=`; keep the `strict` flag and check
`test_match_facts` and the score scripts).

### Step 5. Make `match_facts.py` a module

The approach audit has this last (its step 10, "only when the review is back in focus"). I put it here because it
is mechanical, the byte-for-byte diff makes it safe, and step 4's record helpers cannot replace its copies until
it has functions. Wrap it: `load_match(path, assets)` returns a context object; each `# ----` section becomes
`section_x(ctx) -> list[str]`; `facts(match_path, hero, ...) -> str`; `main()` parses arguments. No change to the
output. `review.py` and the tests then call `facts()` directly. Verify by diffing the generated page for the two
local matches byte for byte. Touches 3 files. Risk: medium only because of size; the diff makes it safe.

### Step 6. Stop parsing your own text

The full answer is the approach audit's steps 4 to 6 (cards as rows, the Snapshot, sections) and the calculator
audit's 6.4. If those are being done, skip this step. If they are not started within a week, these four changes
are the cheap version and do not conflict with theirs. In this order, each verified by the request diff:

1. Calculator: add `compare(D, hero, items, candidates, **options) -> dict` and have `main` and the three
   `print_compare*` functions use it. `coach/tools.py:_calculator` calls it and renders, instead of building argv.
   (Coordinate with the calculator auditor; this is the interface, not the modelling.)
2. `_answers_at_shop` takes `answers_for_hero_rows`, not text.
3. `state_read.render(R, D, sections=...)` so the buy request asks for the sections it wants; delete
   `trim_state_for_buy`, `own_items_since` and the regex at `coach_live.py:844`.
4. `tools.item_index` reads `Data.shop`, not `out/items.md`.

Touches `calc/deadlock_calc.py`, `coach/tools.py`, `ontology/structured/query.py`, `live/state_read.py`,
`live/coach_live.py`. Risk: medium; this is where behaviour could drift, hence the diff.

### Step 7. Split `coach_live.py`, break the cycle

Same as the approach audit's step 3; the line ranges are given here so it can be done as pure moves.

- `coach/api.py`: `call_api`, `cost_usd`, `PRICES`, `MODELS`, API constants (now `coach_live.py:54-67`, `689-763`).
- `coach/prompt.py`: `template_prompt`, `rules_block`, `opinion_layer`, `hero_sheets`, `enemy_card`,
  `teammate_line`, `enemy_items`, `request_body` (now `143-687`). `review.py` imports from here.
- `live/coach_live.py` keeps the `Coach` loop and the buy-request glue, about 600 lines, and imports its siblings at
  the top.

Then `coach/` no longer imports `live/`. Risk: low (moves only).

### Step 8. Layout

```
README.md  AGENTS.md  requirements-live.txt
ontology/   facts: mechanics/ (hand-written rules), structured/ (reviewed tables, builder, query, JSON), heroes/ (generated sheets)
out/        the two generated inputs every prompt uses: items.md, heroes/
stats/      generated behaviour pages from deadlock-api
playbook/   opinion pages and the source index
calc/       the calculator: compute, item models, report text, self-check, record check
coach/      everything that talks to a model: tools, loop, api, prompt, review, match_facts, prompt templates
live/       the screen side: readers and glyph templates, match memory, state read, the live loop, capture; scoring/
build/      generators of tracked pages (corpus, hero sheets, effects page, stats, source index, recount) and the fetchers (assets, icons, match record)
game/       shared loaders and helpers: catalog, text, paths, record (the approach audit's name)
hub/        the local web page
tests/      the four test modules
docs/       logs/, audits/ (red-team reports, comparison, this folder, the codex prompts), notes/ (live NOTES, the eval experiment)
archive/    the first-day pipeline and one-off scripts
```

Moves: `data_tools/` generators and fetchers to `build/`; `match_facts.py` to `coach/`; `ontology/build_corpus.py`
to `build/`; `live/score_*.py` to `live/scoring/`; `eval/test_*.py` and `structured/test_interactions.py` to
`tests/`; `logs/`, the REDTEAM files, `COMPARISON.md`, `prompts/`, `audit/` under `docs/`. Generated pages name
their generator (`data_tools/build_hero_sheets.py` appears in 46 sheets, `build_stats.py` in 45), so regenerate
after the move; the stats pages regenerate from the local API cache. Risk: low but wide. This step is optional;
steps 0 to 7 give most of the benefit without it.

### Step 9. Documentation

Cut AGENTS.md to what is true: keep the vision and the v1 section; replace "Repo layout", "Setup" and "What exists"
with the tree above and ten lines of current numbers; move the first-day measurements to `archive/v0/README.md`;
delete "Known gaps" and Roadmap B or rewrite them. Write the reading JSON's fields into `live/README.md`. Strip
round numbers and dates from comments as files are touched. Pick a licence.

### What I would leave alone

- `calc/item_models.py`: 150 small functions is the right shape for 150 items.
- `ontology/structured/ability_effects.py`, `item_effects.py`: reviewed tables that happen to be Python. Readable.
- `ontology/structured/query.py` and `build.py`: large, coherent, tested, reproducible. Splitting them buys nothing.
- `data_tools/build_hero_sheets.py`, `build_effects_page.py`: long `main` functions in generators whose output is
  verified identical. Not worth it.
- The readers in `live/read_*.py`: fixed geometry with named constants and measured comments is the honest naive
  version. Fold the five duplicate image helpers into one file and stop.
- `hub/`: one server file, one script file, no build step. Fine apart from the path rule.
- `coach/loop.py`: small and tested.
- `out/` as a folder name: 50 or more pages and prompts cite `out/items.md`; renaming it is churn.
- Line length, quote style, single-letter names inside the calculator's maths: a formatter's business, or nobody's.
