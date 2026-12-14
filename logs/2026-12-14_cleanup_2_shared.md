# Cleanup step 2: one catalogue, shared rules, packages (2026-12-14)

Brief: behaviour does not change. `game/catalog.py` owns the game files and the api assets; small `game/` modules
hold the rules written in several places; every folder becomes an importable package with no `sys.path` patching in
library modules; `coach_live.py`'s API client and prompt pieces move to `coach/`; `match_facts.py` becomes
functions. Read first: AGENTS.md, `audit/2026-12-14_approach.md` 2.4, 2.5, 7.1, 8 (steps 2-3),
`audit/2026-12-14_code_health.md` 2.2-2.4 and plan steps 4, 5, 7, `logs/2026-12-14_cleanup_1_hygiene.md`.
Start: HEAD `1f96ec4`. Other agents' uncommitted files (playbook/creators/, playbook/sources_fetched.md, two logs)
are left alone; only my own paths are staged.

Python 3.13 from Git Bash. Baseline: `bash data/goldens/make.sh <name>` then `bash data/goldens/compare.sh base
<name>` (step 1's scripts: 14 buy requests, 3 review dry-run requests, 3 facts pages, the four unittest modules,
calculator self-check, structured rebuild vs tracked).

## 0. Fresh baseline at HEAD

`make.sh head0`: 79 s. `compare.sh base head0`: IDENTICAL. 91 tests OK, self-check failures 0, structured rebuild
identical to the tracked files.

A second check beside the goldens, for entry points make.sh does not run: `extras.sh <repo> <out>` (scratchpad, not
in the repo) runs `build_hero_sheets.py` and `build_effects_page.py` into a temp folder and diffs them against the
tracked pages, `record_check.py --all` and `--upgrades`, `score_reader.py`, `score_shop.py`, `score_abilities.py`
(match 154141192 with `data/screens/match3_out/readings`), `match_state.py` on those readings, `read_frame.py` on one
Tab and one shop frame (timing fields masked), `read_shop.py` on a shop frame, three calculator command lines (one
with an unknown hero), four `coach/tools.py` command lines (one unknown name), `coach_live.py --dry-run
--print-request --replay` of one Tab frame (timing lines dropped), `review.py` and `match_facts.py` with a hero not
in the match, and `match_facts.py --screens`. The reference run is a detached worktree of `1f96ec4` in the
scratchpad with a junction to the real `data/` (`git worktree add --detach`, `New-Item -ItemType Junction`).
`score_shop.py --build data/matches/build_versions/search_m3a.json` fails at HEAD too (the file is a list, the
script wants `hero_build`): dropped `--build` from the check rather than touch it. Compare: `diff -r -I 'tmp\.'`.

## 1. One catalogue: `game/catalog.py` (commit "catalog")

`game/catalog.py`: `read_json` (one file cache keyed by absolute path; `cache=False` for a generator that may change
what it loads), `read_game_json`, `Catalog` (lazy views: `L`, `heroes_raw`, `items_raw`, `icards`, `acards`,
`ability_data`, `invest`, `souls_rows`, `version_text`, `version`; the playable `heroes`, the normal-mode `shop`,
`item_by_name`, `builds_into`; from the api assets `api_items`, `api_heroes`, `items_by_id`, `heroes_by_id`,
`hero_names_by_id`, `api_heroes_by_class`, `items_by_class`, `components_by_id`, `component_names`, `is_shop`,
`item_name`, `signature_classes`) and `get(data_dir, api_dir)`, one `Catalog` per folder pair. A missing file raises
`MissingData(FileNotFoundError)` naming the folder and what to run, so every `except OSError` fallback that callers
had (buy_moment, buy_memory) still works, and the tests' own path checks are untouched.

Checked first: in `items.json` all 782 ids and class names are unique and every id is already an int, so
`{int(i["id"]): i}` built from the list or from a dict's values gives the same dict in the same order.

Replaced (each kept its own filtering and its own fallback):

| site | was | now |
|---|---|---|
| `calc/deadlock_calc.py` `Data` | 7 game files + heroes.json read per `Data(...)`; filters and `builds_into` built per instance | views of the catalogue; `icards`, `heroes`, `shop`, `item_by_name`, `builds_into` are shallow copies because `build_hero_sheets.add_probes` adds entries to `D.shop` / `D.icards`. `load_json` and `SKIP_HEROES` gone (unused) |
| `deadlock_calc.selfcheck` | ability-data.json | `catalog.get(D.data_dir).ability_data` |
| `calc/record_check.py` `Assets`, `hero_ability_keys` | items/heroes by id, by class, components; ability-data.json | catalogue views; missing ability-data still gives `{}` |
| `coach/review.py` `load_assets`, `match_scope` | two opens of heroes.json, one of items.json | `hero_names_by_id`, `api_heroes`, `api_items` |
| `data_tools/build_stats.py` `load_assets` | json.load of both files | `api_heroes`, `api_items` (same four dicts: checked equal, in order, against the HEAD module) |
| `data_tools/match_facts.py` | HEROES, HERO, ITEMS, BY_CLASS, COMP | catalogue views for `--assets` |
| `live/buy_memory.ability_names`, `live/buy_moment.id_names`, `live/match_state.components_from_assets`, `live/read_scoreboard.load_active_flags` (assets beside the icons folder, as before), `live/read_shop.item_slots`, `live/score_reader.Record`, `live/score_abilities.ability_ids`, `live/fetch_icons.py` | own json.load each | catalogue (`api_items` / `api_heroes` / `component_names` / ...) |
| `data_tools/build_hero_sheets.py`, `build_effects_page.py` | open version.txt | `version_text` (effects page: missing file still gives no build line) |
| `ontology/structured/build.py` | its own `load` and version.txt | `read_game_json(..., cache=False)` and `Catalog(data).version`; run by path it puts the repo root on the path (the determinism test runs it that way) |

Left: `ontology/build_corpus.py` (the brief: a later step replaces it); the tests' own reads of the dump for source
checks; `build_stats.BUILD = "6913"` (the build the stats were fetched at, not the current dump's).
Interim: the live modules and match_facts got a `ROOT` path insert so `from game import catalog` resolves under
`python -I`; group 3 removes them.

Result `g1`: IDENTICAL to base (40 s instead of 79 s: the calculator's `Data` no longer re-reads the dump per tool
call). Extras: IDENTICAL to the HEAD worktree.

## 2. Shared rules, one home each (commit "shared rules")

New modules: `game/text.py` (`mmss`, `clock_to_s`, `parse_clock`, `hms_to_s`, `capture_s`, `slug`, `edits`),
`game/economy.py` (`SLOT_NAME`, `BASE_SLOTS`/`FLEX_SLOTS`, `upgrade_price`, `spent_by_slot`, `step_reached`,
`investment_bonus`, `tier_prices`), `game/record.py` (`record_path`, `local_records`, `load`, `http_get`,
`record_url`, `fetch_record`, `shop_buys`, `held_buys`).

| rule | old copies | now |
|---|---|---|
| seconds -> m:ss | match_facts, build_stats, record_check, match_state, buy_memory, buy_moment, score_reader, state_read.fmt_sec, state_read clock line | `text.mmss` with `signed`/`trunc`/`none` keeping each caller's form (checked against all five old bodies on 5,006 values incl. -0.5, 59.5: 0 mismatches) |
| m:ss -> seconds | state_read.clock_sec, match_state.clock_s, inline splits in match_facts, buy_moment, score_reader (2), score_shop | `text.clock_to_s` (raises on junk, as the split did) / `text.parse_clock` (regex, None on junk, as match_state did) |
| hh:mm:ss -> s, capture order | match_state.secs/cap_abs, match_facts.secs, score_reader.secs/capd, score_shop.secs/cap, coach_live (MS.secs) | `text.hms_to_s`, `text.capture_s` |
| slug | coach_live, fetch_icons, build_hero_sheets, build_stats, state_read, deadlock_calc (2 inline), structured/build (`_`) | `text.slug(name, sep)`; coach_live keeps its rstrip('?')/None wrapper |
| edit distance | coach_live, match_state, state_read | `text.edits` |
| upgrade price | deadlock_calc `_candidate` and report, record_check `--upgrades`, buy_moment | `economy.upgrade_price(list, held components, cost)`; which components count stays with the caller |
| souls per slot, step reached | record_check.spent_by_slot, state_read.spend, state_read.step_now, Data.investment_bonus | `economy.spent_by_slot`, `step_reached`, `investment_bonus` |
| slot names/counts, tier prices | deadlock_calc, state_read (SLOT_OF, 9+3, tier_prices), buy_memory 9+3, buy_moment (via state_read) | `economy` |
| inventory at t | match_facts.inventory (strict), record_check.held_at, score_reader.Record.inventory | `record.held_buys(p, t, is_shop, components, strict)` |
| record path/load/fetch | review (path, get, fetch with disable_steam), fetch_match_record (own urllib loop), record_check (glob, load), score_reader load | `record.*`; review and fetch_match_record both call `fetch_record` |

`fetch_match_record.py` now sends `disable_steam=true` by default (the brief: one fetch, the polite one) and gained
`--steam`; its tries, waits and messages are otherwise as before (a network error now reads `network error:
<reason>` rather than the exception's repr). Not exercised against the network in this step.

Left as is (different rules, not copies): match_facts `unspent_before` (inventory by buy index, not by time),
match_facts `held_by_slot` (already uses `inventory`), score_shop's closure of components.

Result `g2`: IDENTICAL to base; 91 tests OK; self-check 0 failures; structured identical; extras IDENTICAL.

## 3. Importable packages, no path patching (commit "packages")

Done with two edit scripts (scratchpad `g3_packages.py`, `g3_split.py`; each edit asserts its old text occurs once).

- `__init__.py` (one docstring line) in calc, coach, live, data_tools, ontology, ontology/structured, eval, hub.
- Every repo import is by package path: `from calc import deadlock_calc as C`, `from live import state_read as SR`,
  `from ontology.structured import query`, ... (19 lazy sibling imports in coach_live alone). The `if __package__:
  from . import x / else: import x` pairs in ontology/structured are gone.
- No `sys.path.insert` in library code. The one bootstrap left is the same two lines at the top of each script that
  is run by path, guarded so it does nothing on import or under `-m`:
  `if __name__ == "__main__" and not __package__: sys.path.insert(0, <repo root>)`. In: calc/deadlock_calc.py,
  calc/record_check.py, coach/review.py, coach/tools.py, data_tools/{build_effects_page, build_hero_sheets,
  build_stats, fetch_match_record, match_facts}.py, hub/server.py, live/{buy_moment, buy_session, coach_live,
  fetch_icons, match_state, read_frame, read_kda, read_scoreboard, read_shop, score_abilities, score_reader,
  score_shop, state_read}.py, ontology/structured/build.py, eval/test_coach_tools.py. (`python -I path` does not put
  the script's folder or the cwd on the path, so a script run that way needs it; `python -m pkg.mod` from the root
  does not.) Checked: 20 entry points start with `python -m ...` (`--help`, rc 0; read_frame has no argparse and
  fails on `--help` at HEAD too).
- The cycle: the model API client (`API_URL` .. `SERVER_FALLBACK`, `request_body`, `call_api`, `cost_usd`,
  `press_costs`) moved verbatim to `coach/api.py`; the prompt pieces both modes use (`rel`, `read_text`, `slug`,
  the page constants, `template_prompt`, `md_section`, `opinion_layer`, `rules_block`, `structured`, the hero block
  `hero_sheets` and its helpers) to `coach/prompt.py`. coach_live imports them under the same names, so its own code
  and its users (buy_session sets `CL.BUY_OPINION`, reads `CL.DEFAULT_MODEL`) are unchanged. coach/review.py imports
  `coach.api` and `coach.prompt`; importing it now loads no `live.*` module (checked in `sys.modules`). The two tests
  that reached through `RV.LV` now use `RV.P`.
- Exceptions: `game/errors.py` holds `InputError(ValueError)` and `exits_on_input_error`, a decorator for `main()`
  that turns it into `sys.exit(message)` (same stderr text and status 1 as the old `raise SystemExit(message)`).
  Raised instead of SystemExit in library code: deadlock_calc (`CalcError(InputError)`: unknown/ambiguous hero or
  item, imbue target, pickups, target tiers, enemy shred), state_read.build (wrong kind, layout, hero not on board),
  score_reader.column_truth, coach_live.offline_buy_block and its "local player not settled", coach/prompt
  template_prompt, review.roster / run_facts. Catch sites updated: calc `_upgrade_competition`, tools `_captured`
  (both kinds) and the three find wrappers, coach_live hero_api_id / state read / buy moment, state_read (2),
  buy_session. main() functions keep their own SystemExits for argument checks.

Error-path change (no golden covers it): an InputError is an Exception, so the broad "never crash" handlers now catch
an unknown-name error where a SystemExit used to pass through them and end the process: coach/tools.py run_tool
(reports "error from X (internal, CalcError)"), coach_live's frame / memory / fold handlers, buy_memory 217,
buy_moment 335, the calculator's self-check and structured cross-check, hub/server 254 and 735.

Result `g3`: IDENTICAL to base; 91 tests OK; self-check 0; structured identical; extras IDENTICAL.

## 4. data_tools/match_facts.py as functions (commit "match_facts build()")

Script `g4_match_facts.py` (scratchpad): the argparse lines move into `main(argv=None)`; everything that ran at module
level after them (about 1,430 lines) becomes the body of `build(record, hero, source="", builds, assets, structured,
screens=None) -> (text, values)`, indented by four spaces, except the 13 lines that continue a multi-line string
(found with `tokenize`, left as they were so no string changes). Checked before: no module-level name shadows a
builtin (an assignment would make it local to the whole function); no `global`, `exec` or `locals()`. The hero check
raises InputError; `main()` (decorated) exits with the same message. `values` = match id, hero, team, result,
duration, team kills and net worth, taken where the page computes them (the name `tk` is reused further down).
In-process checks: two builds in a row give the same page; the catalogue's dicts are unchanged after three builds.

coach/review.py `run_facts` and eval/test_match_facts.py `facts()` call `build` directly (no subprocess). The review
still writes data/reviews/<id>_<hero>_facts.md the same way; on a hero missing from the match the message keeps its
`match_facts.py failed (1): ...` form (the review's own roster check catches that case first anyway).

The `build_examples.py` sentence is printed only with `--screens` (not in any golden): fixed in step 5.

Result `g4`: IDENTICAL to base; 91 tests OK; self-check 0; structured identical; extras IDENTICAL.

## 5. Docs (commit "docs")

README.md: a `game/` row in "Where things live", api.py / prompt.py in the coach row, and a line that every folder is
a package (`python -m calc.deadlock_calc ...` works from the root). AGENTS.md layout: a `game/` entry, api.py and
prompt.py under coach/, and three lines under the block on package imports, the bootstrap and `match_facts.build`.
match_facts.py's `--screens` sentence now names game/record.py held_buys instead of the deleted build_examples.py.
That sentence is in no golden; the extras show exactly that one line changed in facts_screens.md.

Result `g5`: IDENTICAL to base; 91 tests OK; self-check 0; structured identical; extras identical but for that line.

## Line counts (tracked .py files)

Before (1f96ec4): 27,361. After: 27,792 (+431). New: game/ 484 lines (catalog 242, record 92, text 67, economy 59,
errors 22, __init__ 2), coach/api.py 144 and coach/prompt.py 392 (moved out of coach_live, 1,399 -> 883), eight
one-line `__init__.py`. Shrunk: coach_live -516 (moved), state_read -29, match_state -26, deadlock_calc -21,
review -14, fetch_match_record -10, score_reader -9. match_facts +22 (build/main wrapper).

## Questions for the owner (duplicate copies that disagreed; each caller kept its own behaviour)

1. Clock format: rounded and signed (match_facts), rounded without sign handling (build_stats, score_reader,
   match_state with None -> 'n/a', buy_memory / buy_moment with None -> '?'), truncated without sign
   (record_check, state_read's clock line), truncated and signed (state_read's other durations). One form?
2. Parsing m:ss: state_read / score_* / match_facts raise on junk; match_state returns None. One rule?
3. Upgrade price: which held components count. The calculator and buy_moment count every held item under the
   upgrade at any depth; record_check counts direct components only. Which matches the shop? (The shared rule
   is only the subtraction.)
4. Spending step: the calculator stops at the first threshold not reached (and can interpolate); state_read takes
   the last reached row of all rows. Same while the table is sorted; is it always?
5. Record fetch: review takes one try and writes `_fetch_error.json`; fetch_match_record tries 3 times and writes
   nothing on failure. Now both send disable_steam=true (the brief); fetch_match_record gained --steam.
6. Inventory: match_facts and score_reader read `sold_time_s` with `[]`, record_check with `.get`; now all `.get`
   (only differs on a record without the key, where the old code raised). match_facts' `unspent_before` counts by
   buy index, not time: a separate rule, left alone.
7. Slug: coach_live strips a trailing '?' and accepts None; structured/build uses '_'. Kept as parameters.
