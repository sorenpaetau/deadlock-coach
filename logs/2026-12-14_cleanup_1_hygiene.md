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

### Owner change mid-step (2026-12-14, relayed by the lead agent)
Build titles, creators' handles and Reddit usernames are public by their authors' choice and are not a privacy
concern; no scrubbing. So: the 8 build titles in `logs/2026-12-12_postmortem_v1_result.md` are restored (the file is
again the original `eval/postmortem_v1.md` plus the "moved" header). The deletions in the safety commit stand, but
on the ground that the files are dead (nothing reads them), not for privacy. Still out of the repo: raw
transcripts, game art, names or account ids of ordinary players from match records. Match ids are fine.

## 2. Dead code (commit "deletions")

Evidence command, per name: `git grep -l "<name>" -- ':!logs' ':!audit'` (imports, command lines in docs, tests,
hub routes and pages). Results:

| Deleted | Only references outside logs/audit |
|---|---|
| `ontology/build_graph.py`, `check_claims.py`, `check_playbook.py`, `wiki_seed.json`, `playbook_seed.json` | each other, AGENTS.md layout/setup, `coach/rationale_prompt.md`, a title note in `playbook/sources.md:10` (now says deleted) |
| `coach/render_state.py`, `scenario.json`, `rationale_prompt.md` | each other, AGENTS.md |
| `viz/` (4 files) | `hub/app.js:561` link (removed), `hub/README.md` (two lines, removed), `ontology/COMPARISON.md` (historical report, left) |
| `live/build_timeline.py`, `live/glyph_labels/` (5 JSON) | each other, AGENTS.md, `live/NOTES.md` (lab notebook, left), `data_tools/REDTEAM.md` (historical, left), the comment on `live/read_shop.py:391` |
| `prompts/` (2 Codex briefs) | none in code; GitHub issue 2 links `blob/main/prompts/codex_break_ontology.md` and issue 1 refers to the other brief: those links now 404; the files stay readable at commit 5c91d14 |
| `data_tools/fetch_matches.py`, `fetch_builds.py`, `build_examples.py`, `analyze_builds.py` | AGENTS.md; `match_facts.py` names `build_examples.py` in a docstring and in one output sentence ("same rules as build_examples.py", only under `--screens`); the docstring is left too (no behaviour change), noted as stale. `build_stats.py` and the tests do not use them (they mention `data/sample_matches.json`, a data file, in a sentence) |
| `out/graph.json`, `rationales.json`, `sample_examples.jsonl` (4.3 MB), `sizes.txt`, `state_bundle.txt`, `patches_recent.md` | dead scripts above, AGENTS.md, `build_corpus.py` (writes `sizes.txt` and `patches_recent.md`; left writing them, now gitignored instead of changing the generator) |

Kept although an audit named it:
- `data_tools/fetch_pages.py`, `fetch_transcripts.py`, `save_firecrawl_reddit.py`, `save_firecrawl_yt.py`:
  `playbook/sources_fetched.md` cites them as how the sources were gathered (a document's method stays readable).
- `data_tools/fetch_match_record.py` (approach audit: duplicate of the fetch in `review.py`): merging is a code
  change, not hygiene.
- `ontology/build_corpus.py`, `out/items.md`, `out/heroes/`: read by `coach/tools.py`, `coach_live.py`,
  `review.py`, `fetch_icons.py`, the calculator self-check.
- `eval/theorycraft/`: cited by AGENTS.md.

Day-one results kept readable: the AGENTS.md section "What exists and what we measured" moved verbatim to
`logs/2026-12-12_day_one_measurements.md` (the playbook cites its build-adherence result); `playbook/sources.md:39`
points there.

Unreachable code removed:
- `live/read_shop.py`: the `out['items']` flat list "for build_timeline.py". No reader of `shop.items` anywhere
  (grep of live/, coach/, hub/). Check: two shop frames read before and after with `read_frame.py`; the JSON is equal
  apart from the missing key.
- `ontology/structured/audit.py`: `FAMILIES`, `source_rows`, `compare` (about 115 lines) and the loop that could
  only reach them when `effects.md` is hand-written (it is generated). The "Skipped" note is still written, so
  REPORT.md is byte-identical (rebuilt into scratch and cmp'd). README line about audit.py corrected.
- The 12 functions the code-health audit lists. `git grep -nw <name>` outside logs/audit: each appears only at its
  `def` (no `getattr` / `globals()` lookups in those files): `deadlock_calc.py` prop_value, ehp_vs_mix, gain_text;
  `match_facts.py` first_owned, at_sample; `buy_moment.py` clock_from_tab, clock_from_history; `coach_live.py`
  grouped_item_index, short_item_index, MS_secs; `score_reader.py` kda_value; `state_read.py` cap_sec. Removed with
  an AST span script (def to end line plus trailing blanks); 114 lines. Import scan after: no import left unused by
  the removal (`bisect` in `match_facts.py` was already unused at HEAD; removed too).

History comments: every comment or docstring that narrates a test round ("round 2", "Round 7: ...") in Python now
says what the code does (17 places: `coach_live.py` 7, `buy_moment.py`, `state_read.py`, `buy_memory.py` module
docstring, `test_coach_tools.py` 4, `test_match_facts.py` 2). Comments carrying a date with a measured reason
("2026-12-14: Colossus's bullet EHP printed ...") and source dates ("[wiki] read 2026-12-12") were left: they are
the reason, and the audit's ~250 count includes those and "was / no longer" lines that are not all narration. Not
done: renaming `CalculatorRound6Tests` / `CalculatorRound7Tests` (a code change, not a comment).

Baseline after this group (`after2`): identical to `base`.

## 3. Fresh clone (commit "fresh-clone fixes")

Method: `git archive HEAD | tar -x` into the scratchpad, then the changed files copied over; data added in stages
(none; the game dump as a junction to the local clone; the api assets).

Before: no data -> `test_coach_tools` 11 failures + 3 errors (FileNotFoundError english.json; `RecordCheckTests`
setUpClass), `test_interactions` 1 error (`test_build_out_is_deterministic` runs build.py).
Changes:
- `eval/test_coach_tools.py`: `needs_game` / `needs_assets` skip decorators (messages say what to clone or run) on
  ToolTests, CalculatorRound6/7Tests, SheetToolAgreementTests, ReviewRequestTests, the two loop tests that run real
  tools; `RecordCheckTests` also skips without the three records. `eval/test_match_facts.py`: classes also skip
  without the api assets. `test_interactions.py`: the determinism test skips without the dump.
- The "324 record samples" string: one constant `RECORD_CHECK_SAMPLES` in `calc/deadlock_calc.py`, used by the
  report line (output unchanged) and asserted by `RecordCheckTests` with a message saying what to update. The
  unexplained-limit assertion now prints the count and the sample total. The limit itself (20) is unchanged. On
  the three pinned records: unexplained 12 / 12 / 14 (SP / weapon / HP) of 324. With the fourth local record
  (154141192) added: 22 / 12 / 22 of 468, over the limit for SP and HP; the test does not include that record.
- `data_tools/fetch_api_assets.py` (new): GETs `https://api.deadlock-api.com/v1/assets/{items,heroes,modifiers}`
  (the command in `logs/2026-12-12_mechanics.md` section 4), UA `deadlock-ontology-hobby/0.1`, one second apart,
  skips existing files, refuses a non-list body, writes via a `.part` file. Run once into the scratch clone: 782 /
  65 / 113 entries, all three byte-identical to the local copies fetched 2026-12-12; a second run skips.
- `requirements.txt`: numpy, pillow, the seven winrt packages (Windows-only markers), from an AST import scan of
  every tracked .py (only `live/` readers and `fetch_transcripts.py` import non-stdlib). Not pinned; installed
  versions in comments. `pip install --dry-run --no-index -r requirements.txt`: all satisfied.
- `.gitignore`: `.env.*`, `.DS_Store`, `Thumbs.db`, `.venv/`, `venv/`, `.vscode/`, `.idea/`, `.claude/*` except
  `launch.json`, `out/*` except `items.md` and `heroes/`. `git check-ignore` confirms the kept files are not ignored.

After: no data -> all four modules OK (26 + 1 + 4 + 12 skipped, every skip with its reason). With the dump ->
all OK, self-check 0 failures; `test_coach_tools` 4 skipped (records). With dump + assets -> same (the match tests
need the owner's records). README commands run in the scratch clone: calculator example, query interaction,
`coach/tools.py --list`, `coach/review.py 154141192 --hero Venator --dry-run` (record fetched by review.py's own
fetch, as before).

Rebuild check for the docs: `build_corpus.py` output equals `out/` apart from CRLF (it writes in text mode on
Windows; `.gitattributes` normalises to LF); `build_hero_sheets.py` equals `ontology/heroes/`;
`build_effects_page.py` equals `effects.md`; `deadlock_calc.py --item-notes` equals `calc/MODEL_NOTES.md` below its
hand-written 25-line header.

Baseline after this group (`after3`): identical to `base`.

## 4. Docs (commit "docs")

- README.md rewritten: what the project is, the fresh-clone commands (each run in the scratch clone), what needs
  Windows / 3440x1440 / requirements.txt, one line per folder as the tree now is, a line on the glyph templates.
- AGENTS.md: owner sections kept as they were, with these edits the lead agent relayed: the "Where this is going"
  bullet gains the sentence on handles / usernames / build titles; the graph / claim checker bullet now says they
  were removed on 2026-12-14 and are in git history; the four 2026-12-14 bullets (gathering context, the lead agent
  owns the codebase, the calculator stays small, no gap-list loop) and "Method over verdicts" added verbatim at the
  end of the v1 section; the structured-claims design bullet says shelved, then removed. Rewritten to match the
  repo: "Repo layout", "Setup" (plus the after-a-patch rebuild order, checked in section 3), "What exists and what
  we measured" (old text moved to `logs/2026-12-12_day_one_measurements.md`), "Known gaps" and "Roadmap" merged
  into "Open work" pointing at audit/. Left untouched although stale, because they are the owner's words: the
  Vision line "checks the LLM's factual claims against the ontology before showing them" and the v1 bullet
  "it stays in the repo as a tool for auditing our own pages".

## Final baseline
`final`: identical to `base` (14 buy requests also equal the frozen `data/buy_tests/` copies; 3 review dry-run
requests; 3 facts pages; 91 tests OK; self-check 0 failures; structured rebuild identical to the tracked files).
