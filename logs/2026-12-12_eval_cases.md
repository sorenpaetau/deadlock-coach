# 2026-12-12 eval cases log

1. Read AGENTS.md (v1 approach, repo layout, what exists). `AGENTS.md` repo layout lists `out/`, `data/`; there is no `eval/` folder yet.
2. Inspected `out/sample_examples.jsonl` (4,568 lines). Fields: match_id, patch_badge, won, hero, t (seconds), souls_at_buy, own (names), enemies {hero: [items]}, label. No player slot.
3. Read `data_tools/build_examples.py`. Found: `souls_at_buy` is the raw `net_worth_at_buy`; inventory logic = bought, not sold, not consumed by an upgrade (components from item-data `Components`).
4. Inspected `data/sample_matches.json` (25 matches x 12 players). Player fields: hero_id, player_slot, team, kills/deaths (final), items[], stats[] time series. Item fields: game_time_s, item_id, upgrade_id, sold_time_s, flags, net_worth_at_buy.
5. Problem: `net_worth_at_buy` is not per-purchase; it repeats the latest 3-minute stats snapshot (e.g. 1797 for all buys between 0:25 and 5:58). Also `stats[]` is a snapshot every 180 s (7-11 entries per player). So net worth and K/D/A in the cases come from the last snapshot at or before the clock, labelled with its time (up to 3 min stale). Unspent souls are not in the data at all.
6. Item data: `data/deadlock-data/data/json/item-data.json` (195 priced items; tiers 1-5; tier 5 = Street Brawl, excluded). Hero names from `hero-data.json`.
7. Wrote `eval/make_cases.py` (stdlib, seed 20261212). Pool: examples with 8:00-30:00 clock, label a tier 2-4 non-disabled shop item, hero unique in match, purchase uniquely matched in raw log (2,611 candidates).
8. First run: ran fine, but case_01 showed a player with a single item despite 7k net worth. Cause: when a player upgrades an item, the component is marked sold at the same second as the upgrade. Treating `sold_time <= t` as gone hid the component, so upgrades looked like new purchases and the held inventory was missing the component. Fix: the component stays held until strictly after the decision second (`sold_time < t`). Re-ran: 8 of 12 are non-upgrades, 4 upgrades, 6 wins and 6 losses, 12 different heroes, 12 different matches (one case per match).
9. Fixed a SyntaxWarning (backslash in the docstring).
10. Outputs: `eval/cases/case_01.md` .. `case_12.md`, `eval/labels.json` (item, tier, cost, next two shop items, match id, player_slot, hero, minute, team_won, upgrade flag). Checked: no match id in case files, no later purchases. case_08's player buys nothing more after the labelled item (next_two_items empty); case_04 has only one later item.
11. Not done: no git, no web, no existing files modified.

Known limitations: inventory for other players lists purchases strictly before the clock second; ability unlocks are not listed; the case text says "top-tier ranked" without the exact badge.
