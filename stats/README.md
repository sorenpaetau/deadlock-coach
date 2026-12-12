Behaviour, not instruction: what players in Eternus-level lobbies did. Game build 6913 / 2026-12-01 to 2026-12-11 (UTC, start of match), i.e. since the 2026-11-30 patch / sample: 2,030 Eternus matches, 10,559 Ascendant+ matches.


# stats/: the behaviour layer

What players in high-rank lobbies **did**: pick rates, win rates, timings. It is evidence to weigh, not a rule. It is kept apart from `ontology/` (game facts from game files) and `playbook/` (opinion from guides), so the coach can run with or without it. A common buy is not a correct buy, and a win rate mixes the item with the player, the hero and the game state (winning players have more souls, so expensive late items show high win rates).

## Window and filters

- Game build 6913. Last balance patch in `data/deadlock-data/data/changelogs/raw/`: 2026-11-30.
- Window: 2026-12-01 to 2026-12-11 (UTC, start of match), i.e. since the 2026-11-30 patch (`min_unix_timestamp=1796083200`, `max_unix_timestamp=1797033600`).
- `game_mode=normal`, `match_mode=ranked`, `min_average_badge=111` (Eternus; badge = tier*10 + subtier, averaged over both teams). Sections marked >= 101 use Ascendant and above where Eternus is too small.
- Sample: 2,030 Eternus matches (24,360 player-matches); 10,559 matches at >= 101.
- A hero with fewer than 300 Eternus matches gets its item and ability sections from >= 101 (said on the line). Matchup rankings always use >= 101 (pairs are too thin at Eternus), with the Eternus figure alongside.
- `n=` is the sample behind a number; `thin` marks anything under 100 (in tables, `*`).

## What each number means

Hero pages (`heroes/<slug>.md`):
- **Matches, win rate**: `/v1/analytics/hero-stats`. Matches = player-matches on the hero.
- **Items by phase**: `/v1/analytics/item-stats?hero_id=..&bucket=game_time_min`, summed into 0-10, 10-20, 20-30, 30+ minutes by purchase minute. Pick rate = purchases in phase / hero matches. Win rate = share of buyers' matches won. Avg time = mean purchase time (the API gives means, not medians). Normal-mode shop items only (tiers 1-4, `shopable`), so Street Brawl legendaries and ability unlocks are out.
- **Hero-specific core**: lift = (pick rate on the hero, whole match) / (pick rate over all player-matches), from `/v1/analytics/item-stats?bucket=hero` and the unbucketed call. Items with >= 10% pick rate and >= 20 purchases on the hero; top 10 by lift.
- **Ability upgrades**: `/v1/analytics/ability-max-first-stats` (which ability got 3 upgrades first) and `/v1/analytics/ability-order-tree` (greedy walk: at each point the most common next upgrade among players still on that path; min 10 matches per node). The count shrinks with every step; the 'after point 4' count is the useful one.
- **Matchups**: `/v1/analytics/hero-counter-stats?same_lane_filter=false` (enemy team, any lane) and `/v1/analytics/hero-synergy-stats?same_lane_filter=false` (same team). Delta = pair win rate - hero's overall win rate.
- **Lane**: `/v1/analytics/lane-matchup-stats?hero_ids=..&group_by=assigned_lane` (duo net worth diff vs the enemy lane duo at 15:00; marked unstable by the API) and `hero-counter-stats?same_lane_filter=true`.

Baselines (`baselines.md`): net worth quartiles, item counts by minute, match length, objective times and kills/deaths per 10 min come from `GET /v1/sql` (DuckDB over the `match_player` table; the endpoint is marked deprecated in favour of the data lake at data.deadlock-api.com). Souls by source come from `/v1/analytics/player-performance-curve?resolution=0`. The exact SQL is in `data_tools/build_stats.py`.

## What to distrust

- Win rates are confounded: buyers of late items are often already winning; heroes picked into favourable drafts look stronger. Use differences, not absolutes, and only with the n next to them.
- Phase pick rates count purchases, so an item bought then sold and rebought counts twice; components count even when quickly upgraded.
- One patch window of about 11 days. Rare heroes and pairs are thin; the API's own Eternus filter uses the match's average badge, so one Eternus player in a lower lobby is not counted, and vice versa.
- Lane-matchup endpoints are flagged 'subject to change' by the API.

## Not available or not done

- Purchase times are means (item-stats has no median). Net worth quartiles are exact (SQL).
- Ability orders: full 16-point orders are too fragmented to count (the most common full order on a hero is a few dozen matches), so the page gives max-first shares and a greedy common path instead.
- Souls by source are averages for all heroes, not per hero, and not quartiles.
- Item count is purchases, not items held (the match data does not mark components consumed by upgrades).
- The local samples (`data/sample_matches.json`, `data/eval_matches/`) were not needed: the API covered every baseline.

Rebuild: `python data_tools/build_stats.py` (reuses `data/api_cache/`). Log: `logs/2026-12-12_behaviour_stats.md`.
