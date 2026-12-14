# 2026-12-13 coach tools: tool loop for the live coach, one-command post-match review

Job: give the coach tools (calculator, ontology lookups, opinion pages) and a tool loop; add `coach/review.py`.
No API key available: everything below is offline. Actions and outcomes only.

## Read first
- AGENTS.md, coach/snapshot_prompt.md, live/coach_live.py, live/README.md, calc/README.md,
  ontology/structured/README.md, data_tools/match_facts.py (+ data/reviews/153174882_facts.md),
  playbook/situations.md "For a live prompt", the claude-api skill (shared/tool-use-concepts.md,
  shared/prompt-caching.md, Sonnet 5.5 `between_tools` notes).
- Skill points used: manual loop appends the full assistant `content` unchanged (thinking blocks included);
  all tool results of one turn go back in one user message, failures as `is_error: true`; forced `tool_choice`
  (`any`/`tool`) is a 400 on Sonnet 5.5 / Opus 5.5, `none` is fine; max 4 cache breakpoints, a 1h entry must
  come before any 5m entry; tools render before system, so the system breakpoint caches tools + system.

## Probes
- `calc/deadlock_calc.py Celeste --souls 20000 --items "Extra Spirit" "Mystic Burst" --target Haze --compare
  "Improved Spirit" "Spirit Resilience"`: 6,971 chars; the COMPARE section is about 60% of it.
  `main(argv)` is callable in-process; unknown names raise SystemExit with a readable message.
- `query.py` under `python -I`: PYTHONIOENCODING is ignored by -I; use `-X utf8` (cards contain arrows).
- `query.item_card("Nonexistent")` raises ValueError "Unknown item ... Missing facts are unknown." (readable).

## Built (in order)
- `coach/tools.py`: six tools (ability_numbers, calculator, interaction, lookup, opinion, what_answers), each a
  wrapper over calc/deadlock_calc.py `main(argv)` (stdout captured; SystemExit -> readable error) or
  ontology/structured/query.py (ValueError -> readable error). Every result starts `[kind: ...]`. Results cut at
  12,000 chars with a note. `item_index()`: one line per item from out/items.md. CLI: `--list`, `--item-index`,
  `--definitions`, `<tool> '<json>'`.
- `coach/loop.py`: manual tool loop (`tool_loop(body, call, run_tool, max_tool_rounds, tail_ttl)`) and
  `describe_request(body)` for dry runs.
- `live/coach_live.py`: tools in the request (before system, so breakpoint 1 caches tools + system), the loop
  around call_api, new flags `--tool-rounds` (default 2, 0 = old single call), `--items full|index` (default
  full), `--out-dir` (default data/live), `--print-request`. latest.json keeps its fields and adds tool_calls,
  requests, tool_rounds, usage_per_request, timings.model_rounds_s.
- With tools on, the press's own state block gets a 5-minute breakpoint (3) and the loop moves one more (4) onto
  the newest tool results: a tool round then re-reads the state from cache. First estimate without it: a tool
  round cost ~$0.0143 (Sonnet), more than a warm press; with it ~$0.0101.
- `coach/snapshot_prompt.md`: one paragraph on the tools inside the prompt block (dropped when no tools).

## Dry runs, frame data/screens/tab_125503_053.png (23:45), Celeste, Sonnet 5.5, 1h TTL
Command (scratch out-dir so the hub's data/live/latest.json is untouched while a match may be running):
`python -X utf8 live/coach_live.py --hero Celeste --dry-run --history data/screens/readings --readings
data/scratch/coach_tools/readings_<v> --out-dir data/scratch/coach_tools/out_<v> <flags> --replay data/screens/tab_125503_053.png`

| variant | tools | system | hero sheets | state (uncached) | est. first / warm press | per tool round |
|---|---|---|---|---|---|---|
| before (`--tool-rounds 0 --items full`, = the old prompt) | 0 | 117,599 ch (~29.4k tok) | 40,104 ch (~10.0k) | 10,709 ch (~2.7k) | $0.166 / $0.0118 | n/a |
| tools, full items (default) | 8,984 ch (~2.2k) | 118,251 ch (~29.6k) | same | same | $0.177 / $0.0134 | ~$0.0101 |
| tools, `--items index` | ~2.2k | 95,212 ch (~23.8k) | same | same | $0.153 / $0.0128 | ~$0.0095 |
| tools, full, `--cache-ttl 5m` | ~2.2k | ~29.6k | same | same | $0.114 / $0.0134 | ~$0.0101 |
| tools, full, Haiku 5.5 | ~2.2k | ~29.6k | same | same | $0.0088 / $0.0009 | ~$0.0007 |

Tokens are chars/4 (no key: count_tokens not run). Item list: out/items.md 61,512 chars vs index 38,752.
Decision: live keeps the full item list (the index saves ~5.8k cached tokens = ~$0.0006 per warm request but
would push a tool round, seconds on a key press, whenever an Enhanced line or a full description matters).
Prefix stability: two separate processes on frames 124716_034 and 125503_053: tools, system and hero sheets
byte-identical; only the state block differs.

## Offline test
`python -X utf8 -m unittest -v eval.test_coach_tools`: 8 of 8 pass (0.17 s). Fake model; real tools.
(9 of 9 after adding ReviewRequestTests: builds the review request for 153174882 and loops it with a fake
model through what_answers + opinion; 3 breakpoints in round 2.) `eval.test_gameplay_regressions` still 24 of 24.

## Review command
- `coach/review.py <match id> --hero <Hero>`: local data/matches/<id>.json or GET
  `/v1/matches/<id>/metadata?disable_steam=true` (UA deadlock-ontology-hobby/0.1; `--steam` drops the flag);
  focus player's build fetched if not local; `data_tools/match_facts.py` run as a subprocess (`-I -X utf8`) ->
  data/reviews/<id>_<hero>_facts.md; request = tools + system (coach/review_prompt.md prompt block, mechanics
  pages, item index, opinion block) + user (hero block from coach_live.hero_sheets on the record's roster, the
  facts as `<match_record kind="measured...">`, the ask). Default model claude-opus-5-5, adaptive thinking,
  effort high, max_tokens 16000, tool rounds 8, cache 5m. Output data/reviews/<id>_<hero>_review.md + transcript.
- Dry run on 153174882 / Celeste: build 988604 local; facts 28,103 chars; request: tools 8,984 ch (~2.2k tok),
  system 94,758 ch (~23.7k), hero block 40,104 ch (~10.0k), record 28,252 ch (~7.1k); total ~43.1k tokens; 2
  breakpoints. Estimate (4 requests, assumed outputs) ~$0.46 on Opus 5.5. Request body written to
  data/reviews/153174882_celeste_request.json.
- Not-yet case, one real request: match 999999999 -> HTTP 404 "Match salts not found in Clickhouse and Steam
  fallback is disabled" -> clear message, exit 2 (error body saved as <id>_fetch_error.json, then deleted by
  hand since it was a test id). Wrong hero -> lists the 12 heroes, exit 1. Non-numeric id -> message.

## Tools by hand (realistic input, outputs in data/scratch/coach_tools/hand/)
- calculator Celeste 15k souls, her 17:19 inventory, candidates Tankbuster / Metal Skin / Spirit Resilience vs
  Drifter (Spirit Strike, Headshot Booster): 7,564 chars. Tankbuster shows item damage 40 -> 0: with ability
  tiers left at 0 no Celeste hit passes Tankbuster's 165 threshold ("no ability hits that hard"), so the tool's
  answer depends on passing `ability_tiers`; not a bug, a trap for the model (the tier input is in the schema).
- ability_numbers Stalker's Mark SP 40 T2: bleed 2.6%/s 8 s, 50% uptime. what_answers Drifter: 4,989 chars.
  interaction Metal Skin x Fixation: the wiki split (bullet bonus blocked, stacks and T1 spirit damage get
  through). lookup Tankbuster 1,224 chars. opinion enemy_comp "Heavy healing": 10,177 chars.
- Timing per call after the first: calculator 0.04 s, the others under 0.01 s.
