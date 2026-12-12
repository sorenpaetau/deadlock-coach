# 2026-12-12 match facts (post-match review, code half)

Job: fetch match 153174882 from deadlock-api, write `data_tools/match_facts.py`, produce
`data/reviews/153174882_facts.md`, compare with screen readings in `data/screens/readings/`.

## Requests (User-Agent `deadlock-ontology-hobby/0.1`, >=1 s apart, every body saved)

Fetch helper: a 15-line urllib script in the session scratchpad (prints status, size, Date,
Retry-After, first 300 bytes; writes body to the output path; sleeps 1.1 s).

1. `GET https://api.deadlock-api.com/openapi.json` -> 200, saved `data/matches/openapi.json`.
   Per-match path is `/v1/matches/{match_id}/metadata` (all includes, plus `hero_build_ids`,
   per-sample damage matrix). Bulk path `/v1/matches/metadata?match_ids=...&include_*=true`.
   Rate limits on the per-match path: from cache 100/s, from S3 100/10 s, **from Steam 3/h per IP**.
2. `GET /v1/matches/153174882/metadata` (21:23 UTC) -> **503** `"Steam is busy. Retry after the delay in
   the Retry-After header."` (no Retry-After value captured on this first call). Saved `data/matches/153174882.json`
   (the error body; overwritten if a later attempt succeeds).
3. Same URL a few seconds later -> **404** `"Failed to fetch match salts for match 153174882"`.
   Saved `data/matches/153174882_attempt2.json`.
4. `GET /v1/matches/metadata?match_ids=153174882&include_info=...&include_player_damage_matrix=true...`
   -> **404** `"No matches found"` (not in the API's database yet). Saved `data/matches/153174882_bulk.json`.
5. `GET /v1/matches/recently-fetched` -> 200, 2.2 MB, 4,923 matches, ids 304157..153200256. 153174882 is
   **not** in it; neighbours like 153174847 / 153174918 are (start times 20:26 UTC = 12:26 local Pacific,
   matching the owner's 12:27 local start). Saved `data/matches/recently_fetched.json`.

Reading: the match exists in the right id range but the API has not ingested it, and the Steam fallback
could not fetch its salts. Each Steam attempt spends the 3/h IP budget, so retries are spaced out.

6. `GET /v1/matches/153174882/metadata?disable_steam=true` (21:24 UTC) -> 404 `"Match salts not found in
   Clickhouse and Steam fallback is disabled"`. Saved `data/matches/153174882_attempt3.json`.
7. `GET /v1/matches/152801168/metadata?disable_steam=true` (an already-ingested match from
   `data/eval_matches/`, used as the test match) -> 200, 1.0 MB, from cache. Saved `data/matches/152801168.json`.
8. `GET /v1/builds/58/885978` (that match's Vyper starting build, to exercise the build code path) -> 200.
   Saved `data/matches/builds/885978.json`.
9. `GET /v1/matches/153174882/metadata` (21:27 UTC) -> 503 "Steam is busy", **Retry-After: 801** (s).
   Saved `data/matches/153174882_attempt4.json`.

## Shapes learned (per-match endpoint vs bulk endpoint)

- Per-match response: `match_info` + `hero_build_ids` (account_id -> build id) + `pregame_hero_ids`. Teams and
  objectives are ints. `players[].items` has **no** `net_worth_at_buy` (the bulk endpoint has it).
- `players[].stats` samples are at 3:00, 6:00, 9:00, 12:00, 15:00, then every 5:00, then the end (test match:
  180..900, 1200, 1500, 1664). So "3-minute snapshots" only exist up to 15:00.
- `damage_matrix.sample_time_s` is a separate grid (test match: every 180 s + end). Arrays are right-aligned.
  `source_details.stat_type`: 0 damage (doubled: group names + specific class names), 4 lethal, 6 CC (ms).
- `death_details[]`: game_time_s, time_to_kill_s, **one** killer_player_slot, positions, death_duration_s.
  No assisters.
- `team_objective_id` -> name, taken by zipping the same match's objectives from the bulk file
  (`data/eval_matches/eval_12_matches.json`): 0 Core, 1/3/4 Tier1Lane1/3/4, 5/7/8 Tier2Lane1/3/4, 9 Titan,
  10/11 TitanShieldGenerator1/2, 12/14/15 BarrackBossLane1/3/4. Lane 2 ids (2, 6, 13) inferred.
- `items.json` (api_assets) has `component_items` (class names) for upgrades, so inventory reconstruction uses
  it instead of deadlock-data.

## Script

`data_tools/match_facts.py` written. Test run:
`python -I data_tools\match_facts.py data\matches\152801168.json --hero Vyper --out data\reviews\152801168_test_facts.md`
-> 20 kB markdown, all sections filled. Observations from the test:
- Vyper's damage-matrix group totals (21,187) do not equal `player_damage_taken` (20,915); for Bebop in the
  same match they are equal. Reported in the output, not explained.
- The screen-comparison section was crash-tested on a scratch copy of the test match with its match id
  patched (heroes don't match, numbers meaningless, not kept in the repo). OCR'd match ids on the
  scoreboard are garbled in 9 of 24 in-game frames, so the script does not filter frames by match id.
  One frame (`tab_125503_053`) reads clock 23:45 where the capture time implies 27:45; the script replaces
  clocks that disagree with the capture-time estimate by > 30 s.
- PowerShell 5.1 mangles `python -c` code containing triple quotes; use the Edit tool or a script file.

## Retries after the Retry-After window

10. (a 600 s sleep in one command hit the 10-minute tool timeout; nothing was sent.)
11. `GET /v1/matches/153174882/metadata` (21:42 UTC, 15 min after the 801 s Retry-After) -> **429**
    `{"type":"IP","quota":{"limit":3,"period":3600},"requests":3,"remaining":0,"next_request_in":2423}`.
    The 3/h Steam quota is used up (attempts 2, 3? and 9 count; the `disable_steam=true` call may not).
    Saved `data/matches/153174882_attempt5.json`.
12. `GET /v1/matches/metadata?match_ids=153174882&include_info=true` (21:42 UTC) -> 404 "No matches found".
    Saved `data/matches/153174882_bulk2.json`.

## Outcome

Match 153174882 was **not available** at 21:43 UTC, about 40 minutes after the match ended (~13:00 local =
~21:00 UTC, from the neighbouring matches' start times). Neighbouring ids are ingested. Not guessed. Next try: after 22:23 UTC, either the per-match URL
(spends one Steam request) or the bulk URL (database only). When it comes back 200:
```
python -I data_tools\match_facts.py data\matches\153174882.json --hero Celeste --screens data\screens\readings --out data\reviews\153174882_facts.md
```
and fetch the builds named in `hero_build_ids` into `data\matches\builds\` first. Steps 2 and 3 for this match
are therefore not done; `data/reviews/152801168_test_facts.md` is the test output on an eval match.
