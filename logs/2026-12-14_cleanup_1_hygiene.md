# Cleanup step 1: hygiene (2026-12-14)

Brief: privacy fixes, delete dead code, make a fresh clone honest, fix the docs. No behaviour change in anything
kept. Sources: `audit/2026-12-14_code_health.md` (main), `audit/2026-12-14_approach.md` (2.7, 8 step 1, 10),
`audit/2026-12-14_calculator_and_tools.md` (skimmed). Start: HEAD `5c91d14`, tree clean, 763 tracked files.

Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` (3.13.17), run from Git Bash.

## 0. Baseline

Script: `data/goldens/make.sh <name>` (gitignored). It writes `data/goldens/<name>/`:
- `buy/<dir>/*.txt`: the 14 buy requests, via `live/buy_session.py data/screens/match3 --readonly --readings
  data/screens/match3_out/readings_r4 --out ... --write <names>` (the readings folder is the one
  `data/screens/match3_out/session_r7.log` shows the round-7 regeneration used; found from
  `logs/2026-12-13_buy_moment.md` "Round 7" and the session log).
- `review/<id>.txt`: `coach/review.py <id> --hero H --dry-run --print-request` (stdout, includes the request JSON)
  for 153174882 Celeste, 154070738 Celeste, 154141192 Venator. Side effect: rewrites
  `data/reviews/<id>_<hero>_facts.md` and `_request.json` (gitignored, regenerated outputs).
- `facts/<id>.md`: `data_tools/match_facts.py data/matches/<id>.json --hero H --out ...`.
- `tests.txt` (the four unittest modules, timing masked), `selfcheck.txt`, `structured/` (rebuild via
  `python -m ontology.structured.build --out ...`; `-I` on the file path fails because the sibling imports need the
  script folder) and `structured_vs_tracked.txt`.

Result at HEAD (`base`, 82 s):
- All 14 regenerated buy requests are byte-identical to `data/buy_tests/match3_round5` (6), `match3b_round2` (4),
  `match3c_round2` (4). So the frozen copies and the HEAD output agree; `base` is the baseline.
- 91 tests OK. Self-check: failures 0. Structured rebuild: entities, relations, rules, REPORT.md identical to the
  tracked files.

Compare a later run with `diff -r data/goldens/base data/goldens/<name>` (the facts `.log` names its own output
path, so that one line differs by design).

## 1. Not public (commit "safety")

- `out/build_adherence.json` (171 build titles, some with a creator handle or link): `git grep build_adherence`
  outside logs/audit finds only AGENTS.md's layout list and a guess in `playbook/sources.md:39`; no code reads it.
  Deleted.
- `eval/postmortem_v1_facts.txt` (about 20 BUILD / in-build title lines) and its generator
  `eval/postmortem_v1_facts.py` (absolute user path at line 8): referenced only by `eval/postmortem_v1.md` and a log.
  Deleted, with the rest of the day-one eval experiment that only those files and the logs reference
  (`git grep` for `eval/cases`, `eval/answers`, `answers.json`, `labels.json`, `make_cases`, `eval/score`,
  `results_v1`: hits only in `eval/` itself and in `logs/2026-12-12_*`): `eval/cases/`, `eval/answers/`,
  `answers.json`, `labels.json`, `make_cases.py`, `score.py`, `results_v1.txt`.
- The two result write-ups of that experiment stay readable, moved into `logs/` with a header line:
  `eval/postmortem_v1.md` -> `logs/2026-12-12_postmortem_v1_result.md` (its 8 build titles replaced by "Build A
  (title not kept)" ... "Build H"), `eval/coach_notes.md` -> `logs/2026-12-12_coach_test_notes.md`.
- `eval/theorycraft/` kept: AGENTS.md cites it as the first rules-only run.
- `data_tools/fetch_wiki.py`: `git grep fetch_wiki` finds only the file itself (and the audit). Deleted.
- Sweep of all tracked files after that: `u/<name>` 0 hits; `ttv` / `twitch` 0; `Build "..."` 0; account ids and
  17-digit Steam ids 0. Left on purpose: creator channel names in `playbook/sources_index.json` /
  `sources_fetched.md` (citations of public videos, as the owner's source-count rule wants) and the owner's own match
  ids (not a rule breach; listed in the report).
- `hub/server.py`: `allowed()` is now an allow-list: folders in `SERVE_DIRS` (audit calc coach data_tools eval hub
  live logs ontology out playbook stats), README/AGENTS/CLAUDE.md at the root, text and image extensions only; any
  path part starting with "." or in SKIP_DIRS refused; from data/ only `data/reviews/*.md` and `data/icons/` images
  (the hub's eval layer and icons request them; I kept those two rather than break the hub's icons and review list,
  and dropped the `data/screens/readings/timeline.md` exception, whose writer is deleted below). Default bind
  unchanged (127.0.0.1).
  Test: dummy `.env` in the root, `python hub/server.py --port 8791` in the background, curl:
  200 for `/`, `/hub/app.js`, `/hub/style.css`, `/api/status`, `/api/overview`, `/api/tree`,
  `/api/file?path=AGENTS.md`, `/README.md`, `/out/items.md`, `/calc/deadlock_calc.py`, a glyph PNG, an icon PNG,
  a review md, `/api/graph?kind=hero&name=Seven` (icons still resolve), `/api/live`, `/CLAUDE.md`;
  403 for `/.env`, `/.claude/launch.json`, `/.git/config`, `/.gitignore`, `/data/matches/<id>.json`,
  `/data/api_assets/items.json`, the old timeline path, `/api/file?path=.env`, `/..%2f..%2fWindows/win.ini`,
  `/%2e%2e/...`, `/ontology/../.env`, `/live/__pycache__/x.pyc`. Server stopped (my task only), `.env` removed.
- `.claude/launch.json`: `runtimeExecutable` is now `python` (on PATH here it resolves to the same 3.13 install).
  The absolute user path is also gone from `calc/README.md`, `hub/README.md`, `live/README.md` (now `python`).
  Logs left as they are.
- Baseline after this group (`after1`): identical to `base` (`bash data/goldens/compare.sh base after1`).
