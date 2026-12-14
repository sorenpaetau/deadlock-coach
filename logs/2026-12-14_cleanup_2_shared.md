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
