# 2026-12-12 behaviour stats (deadlock-api -> stats/)

Job: build `stats/heroes/*.md`, `stats/baselines.md`, `stats/README.md` from deadlock-api analytics.
Script: `data_tools/build_stats.py`. All responses cached in `data/api_cache/` (file name = sha1 of URL; `index.json` maps
URL -> file). User-Agent `deadlock-ontology-hobby/0.1`, >= 1.1 s between live requests. No account ids in any request.

## 1. OpenAPI spec
- `GET https://api.deadlock-api.com/openapi.json` -> 200, cached as `data/api_cache/openapi.json`.
- Dumped with a throwaway script (paths, params, response fields). Note: Windows console is cp1252; printing the spec
  crashed on a non-ASCII char until run with `-X utf8` / `PYTHONIOENCODING=utf-8`.

### Analytics endpoints (GET /v1/analytics/...)
Common filters on nearly all: `game_mode` (default normal), `match_mode` (ranked, unranked, ...), `min/max_unix_timestamp`
(default = last 30 days), `min/max_average_badge` (both teams), `min/max_duration_s`, `min/max_networth`,
`min/max_match_id`, `account_id(s)`, `hero_build_id`, `include/exclude_item_ids`, `ability_order_prefix`.
Exceptions: `item-wpa-stats` has no game_mode/match_mode; `build-item-stats` has only hero + build-updated time;
`badge-distribution` has no badge filter.

| endpoint | extra params | response fields |
|---|---|---|
| hero-stats | bucket (avg_badge, time, net_worth_by_N), min_hero_matches | hero_id, matches, wins, losses, total_kills/deaths/assists, total_net_worth, total_last_hits, total_denies, total_player_damage(_taken), total_boss_damage, total_creep_damage, total_neutral_damage, total_max_health, total_shots_hit/missed, permanent buff totals |
| item-stats | bucket (hero, enemy_hero, game_time_min, net_worth_by_N, ...), hero_id(s), enemy_hero_ids, min/max_bought_at_s, item_order, corrupted_items, min_matches | item_id, bucket, matches, players, wins, losses, avg_buy_time_s, avg_buy_time_relative, avg_sell_time_s, sold |
| item-flow-stats | hero_ids, locked_item_ids/columns, min_matches | nodes (item_id, column = phase 0-9m/9-20m/20-30m/30m+, matches, players, wins, losses, adjusted_win_rate, avg_net_worth_at_buy, K/D/A), edges (from->to item, wins), summary, reached_per_column |
| item-permutation-stats | item_ids, comb_size, hero_id(s) | item_ids, matches, wins, losses |
| item-wpa-stats (experimental) | bucket (hero, game_time_min, win_probability...), half_life_days, hero_ids, min_purchases | item_id, purchases, wpa, wpa_low/high, standard_error, grade |
| ability-order-stats | hero_id, min_matches | abilities[], avg_upgrade_times_s[], matches, players, wins, losses, K/D/A |
| ability-order-tree | hero_id, min_matches | one node per order prefix: abilities[], matches, wins, avg_upgrade_time_s |
| ability-max-first-stats | hero_id | ability_id (or null), matches, players, wins, losses |
| hero-counter-stats | same_lane_filter (default true), min_matches, min/max_enemy_networth | hero_id, enemy_hero_id, matches_played, wins, kills/deaths/assists, networth, last_hits, denies, obj_damage, and enemy_* mirrors |
| hero-synergy-stats | same_lane_filter (default true), min_matches | hero_id1, hero_id2, matches_played, wins, per-hero K/D/A, networth, obj_damage |
| hero-comb-stats | comb_size, include/exclude (enemy) hero ids | hero_ids[], matches, wins, losses |
| lane-matchup-stats (unstable) | sample_time_s (default 900), assigned_lanes, hero_ids, enemy_hero_ids, group_by, stats | assigned_lane, hero_ids[], enemy_hero_ids[], matches_played, wins, net_worth_diff, sample_matches |
| lane-soul-curve (unstable) | min/max_time_s, hero_ids, enemy_hero_ids, group_by | net_worth_diff[] and std over sample_times_s (every 180 s to 15 min, then coarser) |
| player-performance-curve | bucket (avg_badge), resolution (0 = absolute seconds, else % of match), hero_ids | per time point: net_worth_avg/std, kills/deaths/assists avg/std, gold_* per source avg/std (lane_creep, neutral_creep, player, boss, treasure, ...), damage, healing |
| player-stats/metrics | bucket (hero), hero_ids, max_matches | distribution (avg, std, percentiles) per metric (schema is free-form) |
| game-stats | bucket (avg_badge, time, hero) | avg_duration_s, avg_kills/deaths, avg_net_worth, avg_gold_* per source, avg_first_mid_boss_time_s, avg_first_objective_destroyed_time_s, mid_boss_kill_rate, team wins, total_matches |
| hero-build-stats | hero_ids, bucket, include_performance | per selected hero build: matches, wins, totals |
| hero-ban-stats, hero-swap-stats | bucket | bans / swaps per hero |
| badge-distribution | - | badge_level, total_matches, unique_players |
| buff-stats | hero_ids | power-up pickup counts/times |
| kill-death-stats | team, game time, raster filters | kills/deaths per 128x128 map cell |
| build-item-stats | hero_id, build updated time | item_id, builds (count of builds listing it) |
| scoreboards/heroes, scoreboards/players | sort_by | leaderboards (players one carries account ids: not used) |

### SQL
- `GET /v1/sql?query=...` (DuckDB on hourly parquet snapshots; marked **deprecated**, to be replaced by the data lake at
  data.deadlock-api.com / MCP at `/v1/mcp`). Max 100k rows, 45 s timeout, rate limit 2 req/min and 20 req/h per IP.
- `GET /v1/sql/tables` lists tables; `GET /v1/sql/tables/{table}/schema` gives columns.

## 2. Time window
- `data/deadlock-data/data/version.txt`: build 6913, Dec 11 2026.
- `changelogs/raw/` newest files: 2026-11-26 (big patch, 28 KB), 2026-11-27 (Baba/Apollo), 2026-11-29 (gun damage +4%,
  health, souls, Kelvin/Warden...), 2026-11-30 (Mid-Boss crystal timer, Unstable Rift). `hotfixes.json` is empty.
- Last balance patch = 2026-11-30. Window start = 2026-12-01 00:00 UTC (first full day after it, so no same-day
  pre-patch matches); end = 2026-12-12 00:00 UTC (fixed so cached URLs stay stable).

## 3. Calls
### Probes (throwaway scripts in the session scratchpad, using build_stats.api so everything is cached)
- `hero-stats` ranked normal, badge >= 111 and >= 101, first with a wrong window (I computed 2026-11-30..12-11 by
  mistake; those two responses stay in the cache, unused): 44 heroes each. 111 -> ~1,959 matches; 101 -> ~10,565.
- `hero-stats` with corrected window 2026-12-01..12-12, >= 111 -> 200, 44 rows, 24,360 player-rows = 2,030 matches.
  Smallest heroes at Eternus: Deadman Danny 130, Rat King 175, Kelvin 184 player-matches.
- `/v1/sql/tables` -> 9 tables: hero_leaderboard, leaderboard, match_player, match_player_latest, match_salts,
  player_cluster_matches, server_clusters, steam_profile_observed_names, steam_profiles.
- `/v1/sql/tables/match_player/schema` -> 164 columns: match info (duration_s, average_badge, objectives.* arrays,
  mid_boss.*), per-player K/D/A, net_worth, hero_id, assigned_lane, items.* arrays (item_id, game_time_s, sold_time_s,
  flags, imbued_ability_id), stats.* time series (net_worth, gold_* per source, kills, deaths, damage, ...),
  death_details.*, power_up_buffs.*, account_id and rank fields (not used).
- `item-flow-stats hero_ids=7 min_matches=5` -> 120 nodes, 732 edges; phases are fixed 0-9m/9-20m/20-30m/30m+.
  Not used in the end: `item-stats bucket=game_time_min` gives per-minute rows with mean buy time, so 0-10/10-20/
  20-30/30+ can be built exactly.
- `item-stats hero_id=7` -> 91 items; unbucketed all heroes -> 156 items. `matches` there = player-matches with a purchase.
- `ability-order-stats hero_id=7 min_matches=5` -> 16 full orders, top one only 28 matches (full orders are too
  fragmented); `ability-max-first-stats` -> 2 rows. Decided: tree walk + max-first instead of full orders.
- SQL probe 1: match_mode/game_mode values are 'Ranked'/'Normal'; 2,030 matches, 24,517 player rows at >= 111;
  `stats.time_stamp_s` = 180, 360, 540, 720, 900, 1200, 1500, ... + final tick (3 min to 15:00, then 5 min).
- SQL probe 2: objective names: Tier1Lane{1,3,4} (Guardians, median kill ~8:30), Tier2Lane* (Walkers, ~18-20 min),
  BarrackBossLane*, TitanShieldGenerator1/2, Titan, Core. destroyed_time_s = 0 means not destroyed. 7.3 s.
- SQL rate limit is 2 req/min per IP, so the script waits 31 s between SQL calls.

### Full run (appended by the script with --log)

### Run 2026-12-12T13:34:42: 201 calls, 198 live, 3 failed
- `/v1/analytics/hero-stats?game_mode=normal&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_unix_timestamp=1796083200` -> 200, 44 rows
- `/v1/analytics/item-stats?game_mode=normal&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 156 rows
- `/v1/analytics/item-stats?bucket=hero&game_mode=normal&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 4752 rows
- `/v1/analytics/item-stats?bucket=hero&game_mode=normal&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 5933 rows
- `/v1/analytics/hero-counter-stats?game_mode=normal&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200&same_lane_filter=false` -> 200, 1892 rows
- `/v1/analytics/hero-counter-stats?game_mode=normal&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200&same_lane_filter=false` -> 200, 1892 rows
- `/v1/analytics/hero-counter-stats?game_mode=normal&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200&same_lane_filter=true` -> 200, 1892 rows
- `/v1/analytics/hero-synergy-stats?game_mode=normal&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200&same_lane_filter=false` -> 200, 946 rows
- `/v1/analytics/hero-synergy-stats?game_mode=normal&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200&same_lane_filter=false` -> 200, 946 rows
- `/v1/assets/generic-data` -> 200, 1 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=6&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1362 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=6&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 89 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=6&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=6&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=77&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1041 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=77&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 108 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=77&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 2 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=77&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=88&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1889 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=88&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=10&min_unix_timestamp=1796083200` -> 200, 157 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=88&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=88&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=88&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=15&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1858 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=15&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 125 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=15&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=15&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=72&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1264 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=72&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 75 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=72&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=72&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=16&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1457 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=16&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 113 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=16&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=16&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=81&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1208 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=81&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 102 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=81&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=81&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=78&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1778 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=78&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=10&min_unix_timestamp=1796083200` -> 200, 219 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=78&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=78&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=78&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=64&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1774 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=64&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 129 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=64&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=64&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=11&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1435 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=11&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 106 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=11&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=11&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=76&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 2272 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=76&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=10&min_unix_timestamp=1796083200` -> 200, 255 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=76&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=76&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=76&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=17&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1140 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=17&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 119 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=17&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=17&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=13&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1633 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=13&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 156 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=13&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=13&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=14&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1388 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=14&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 69 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=14&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 2 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=14&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=1&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1473 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=1&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 130 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=1&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=1&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=20&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1579 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=20&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 97 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=20&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=20&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=12&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1883 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=12&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=10&min_unix_timestamp=1796083200` -> 200, 209 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=12&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=12&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=12&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=4&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 947 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=4&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 67 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=4&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 2 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=4&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=31&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1417 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=31&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 180 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=31&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=31&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=8&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1432 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=8&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 90 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=8&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=8&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=63&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 918 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=63&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 58 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=63&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 1 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=63&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=52&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1838 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=52&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=10&min_unix_timestamp=1796083200` -> 200, 128 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=52&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=52&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=52&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=18&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1099 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=18&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 77 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=18&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=18&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=87&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1134 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=87&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 60 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=87&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=87&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=67&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1402 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=67&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 117 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=67&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=67&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=10&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1397 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=10&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 118 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=10&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=10&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=50&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1074 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=50&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 102 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=50&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=50&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=84&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1851 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=84&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=10&min_unix_timestamp=1796083200` -> 200, 167 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=84&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=84&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=84&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=79&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1043 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=79&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 87 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=79&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=79&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=2&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1399 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=2&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 119 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=2&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=2&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=19&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1579 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=19&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 126 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=19&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=19&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=80&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1402 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=80&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 126 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=80&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=80&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=60&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1978 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=60&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=10&min_unix_timestamp=1796083200` -> 200, 176 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=60&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=60&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=60&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=85&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1070 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=85&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 72 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=85&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=85&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=69&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1263 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=69&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 53 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=69&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=69&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=65&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1370 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=65&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 84 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=65&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 2 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=65&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=66&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 2125 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=66&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=10&min_unix_timestamp=1796083200` -> 200, 221 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=66&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=66&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=66&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=101&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=3&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1719 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=3&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 148 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=3&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 5 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=3&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=86&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1411 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=86&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 102 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=86&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=86&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=35&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1242 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=35&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 54 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=35&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=35&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=58&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1117 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=58&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 126 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=58&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=58&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=25&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1438 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=25&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 87 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=25&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=25&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=7&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 990 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=7&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 64 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=7&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/analytics/item-stats?bucket=game_time_min&game_mode=normal&hero_id=27&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 1443 rows
- `/v1/analytics/ability-order-tree?game_mode=normal&hero_id=27&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=10&min_unix_timestamp=1796083200` -> 200, 88 rows
- `/v1/analytics/ability-max-first-stats?game_mode=normal&hero_id=27&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200` -> 200, 4 rows
- `/v1/analytics/lane-matchup-stats?game_mode=normal&group_by=assigned_lane&hero_ids=27&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_matches=1&min_unix_timestamp=1796083200` -> 200, 3 rows
- `/v1/sql?query=SELECT hero_id, t, count(*) n, quantile_cont(nw, 0.25) p25, quantile_cont(nw, 0.5) p50, quantile_cont(nw, 0.75) p75 FROM (SELECT hero_id, un...` -> 200, 543 rows
- `/v1/analytics/player-performance-curve?game_mode=normal&match_mode=ranked&max_unix_timestamp=1797033600&min_average_badge=111&min_unix_timestamp=1796083200&resolution=0` -> 200, 13 rows
- `/v1/sql?query=WITH m AS (SELECT match_id, any_value(duration_s) d, any_value("objectives.team_objective") o, any_value("objectives.destroyed_time_s") t, a...` -> HTTP 400: {"status":400,"error":"Binder Error: Deprecated lambda arrow (->) detected. Please transition to the new lambda syntax, i.e.., lambda x, i: x + i, before DuckDB's next release.\nUse SET lambda_syntax='ENABLE_SINGLE_ARROW' to revert to the deprecated behavior.\nFor more information, see https://duckd, 0 rows
- `/v1/sql?query=SELECT count(*) n, quantile_cont(k10, [0.25, 0.5, 0.75]) k, quantile_cont(d10, [0.25, 0.5, 0.75]) d, avg(k10) kavg, avg(d10) davg, sum(kills...` -> HTTP 429: {"status":429,"error":{"type":"IP","quota":{"limit":2,"period":60},"requests":2,"remaining":0,"next_request_in":17}}, 0 rows
- `/v1/sql?query=WITH x AS (SELECT match_id, player_slot, duration_s d, unnest("items.item_id") id, unnest("items.game_time_s") b FROM match_player WHERE sta...` -> HTTP 429: {"status":429,"error":{"type":"IP","quota":{"limit":2,"period":60},"requests":3,"remaining":0,"next_request_in":16}}, 0 rows

### Run 2026-12-12T13:38:32: 201 calls, 3 live, 1 failed
- `/v1/sql?query=WITH m AS (SELECT match_id, any_value(duration_s) d, any_value("objectives.team_objective") o, any_value("objectives.destroyed_time_s") t, a...` -> 200, 1 rows
- `/v1/sql?query=SELECT count(*) n, quantile_cont(k10, [0.25, 0.5, 0.75]) k, quantile_cont(d10, [0.25, 0.5, 0.75]) d, avg(k10) kavg, avg(d10) davg, sum(kills...` -> 200, 1 rows
- `/v1/sql?query=WITH x AS (SELECT match_id, player_slot, duration_s d, unnest("items.item_id") id, unnest("items.game_time_s") b FROM match_player WHERE sta...` -> HTTP 504: {"type":"https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-5xx-errors/error-504/","title":"Error 504: Gateway time-out","status":504,"detail":"The origin web server did not respond to Cloudflare within the allowed time. This typically means the origin is overload, 0 rows

### Run 2026-12-12T13:39:04: 201 calls, 1 live, 0 failed
- `/v1/sql?query=WITH x AS (SELECT match_id, player_slot, duration_s d, unnest("items.item_id") id, unnest("items.game_time_s") b FROM match_player WHERE sta...` -> 200, 1 rows

(Later runs: 201 calls, all cached, 0 failed; only rendering changed.)

## 4. Failures and fixes
- Run 1 (198 live calls, about 9 min; each call 0.3-2 s, hero loop = 44 heroes x 4-5 calls): every analytics call 200.
  SQL: (a) HTTP 400 "Deprecated lambda arrow (->)": the server's DuckDB wants `lambda x: ...`; rewrote the
  per-match objective query with unnest + `min(...) FILTER` instead of lambdas. (b) two HTTP 429 (quota 2 per 60 s):
  the failed 400 also counted, and the script only spaced successful SQL calls 31 s apart. Now every SQL call resets
  the timer and the gap is 35 s.
- Run 2: objective query 200 (12.3 s), K/D query 200 (2.4 s); item-count query HTTP 504 (Cloudflare gateway timeout).
  It cross-joined every unnested item row with 8 times. Rewrote as one pass: filter to shop ids, then
  `count(*) FILTER (WHERE b <= t)` per player for each t. Run 3: 200 in 17.1 s.
- Rendering fixes after reading the output: lane ids are the list index of `generic-data.lane_info` (1 York,
  4 Broadway, 6 Greenwich); the perf-curve sample count field is `samples`; same-lane best/worst lists overlapped when a
  hero had fewer than 6 opponents with n >= 100 (now one list).
- Sanity checks: lane-matchup net worth diff averaged over all 132 hero x lane rows = -31 (about zero, as it should be);
  SQL median net worth at 15:00 (13,640) vs perf-curve mean (14,003) agree.
- SQL calls used: 2 probes + 7 in runs (3 failed) = 9, under the 20/h cap.

## 5. Result
- 44 hero pages + `silver-transformed.md` (pointer to silver.md; same hero id 80), `baselines.md`, `README.md`.
- Eternus window: 2,030 matches (24,360 player-matches). >= 101: 10,559 matches.
- Heroes widened to >= 101 for items/abilities (< 300 Eternus player-matches): Baba, Deadman Danny, Graves, Kelvin,
  Mirage, Rat King, Sinclair, Victor. Matchups are always ranked at >= 101 with the Eternus figure alongside.
