# 2026-12-12 postmortem log (eval v1: what did the player know that the coach didn't?)

1. Read `AGENTS.md` ("v1 approach: naive first", "External data sources").
2. Read `eval/labels.json` (12 cases: item, next two, match id, player slot, hero, minute, won, upgrade flag),
   `eval/answers.json` (coach's 3 picks per case), `eval/coach_notes.md`, `eval/cases/case_01.md`,
   `eval/make_cases.py`, `logs/2026-12-12_eval_cases.md`.
3. Inspected `data/sample_matches.json` (25 matches). Match keys: match_id, start_time, winning_team, duration_s,
   outcome/mode fields, average_badge*, not_scored, players, banned_hero_ids. **Absent: objectives, mid_boss.**
   Player keys include items[], stats[] (snapshots every 180 s, later 300 s), hero_build_id (240 of 300 players).
   **Absent for all 300 players: death_details, damage_matrix.** player_tracked_stats is empty.
4. Read `data_tools/fetch_matches.py`, `data_tools/fetch_builds.py`, `data_tools/analyze_builds.py`. No builds cache
   exists locally (only the summary `out/build_adherence.json`).
5. API call 1: `GET https://api.deadlock-api.com/v1/matches/metadata?match_ids=<the 12 ids>&include_info=true&
   include_player_info=true&include_player_items=true&include_player_stats=true&include_player_death_details=true&
   include_player_damage_matrix=true&include_objectives=true&include_mid_boss=true&limit=20`
   (User-Agent `deadlock-ontology-hobby/0.1`). **200, 7.35 MB, 12 matches** in one request.
   Saved `data/eval_matches/eval_12_matches.json`.
6. Inspected the re-fetch. Present: `death_details` per player (game_time_s, killer_player_slot, death_pos,
   killer_pos, death_duration_s, time_to_kill_s; count equals deaths in all 12 matches; **no ability or damage
   type**). `damage_matrix` per player (stat_type damage / mitigated_by_source / crowd_control / regen / healing /
   heal_prevented; source = Bullet/Ability/Melee/Misc or an ability/item key; dealer_slot, target_slot, value,
   mitigated, lethal; slot 0 = world/creeps). **Whole-match totals, no time field.** `objectives` (team = owner,
   team_objective Tier1LaneN / Tier2LaneN = Walkers / BarrackBossLaneN / TitanShieldGenerator / Titan / Core,
   destroyed_time_s, damage splits). `mid_boss` (killed/claimed team, time). `slot_hero_ids`, `mvp_rank`.
7. Read the player's hero_build_id for each case: 01 1022444, 02 41, 03 746795, 04 none, 05 414730, 06 748747,
   07 789921, 08 613001, 09 237551, 10 864093, 11 none, 12 72.
8. API calls 2-11 (sequential, 0.5 s apart, same User-Agent), `GET /v1/builds/{hero_id}/{build_id}`:
   15/1022444 200; 81/41 **404 Build not found**; 64/746795 200; 13/414730 200; 6/748747 200; 80/789921 200;
   72/613001 200; 18/237551 200; 65/864093 200; 17/72 **404**. Saved to `data/eval_matches/builds/<id>.json`
   (404 bodies saved as error stubs). Total API requests: 11.
9. Build structure: hero_build {name, version, last_updated_timestamp, details.mod_categories[{name, mods[{ability_id,
   annotation}]}]}. All 8 fetched builds were last updated before their match (2026-11-03 .. 2026-12-06).
10. Read `playbook/itemization.md` (4.8K table, slot rules, sell data), grep of
    `ontology/mechanics/economy_and_slots.md` (9 base + 3 flex; flex per enemy Walker killed).
11. Wrote scratch inspection scripts (structure, ids, keys), then the analysis script; final copy at
    `eval/postmortem_v1_facts.py`, run as `python -I eval/postmortem_v1_facts.py > eval/postmortem_v1_facts.txt`.
    Per case it prints: buys with sell times, build sections/annotations and where the label, next two and coach
    picks sit, snapshot deltas, unspent-souls estimate, deaths/kills in the 5-min window, whole-match incoming damage
    and CC by enemy, enemy T2+ buys in the window, net worth ranking, objectives/flex slots, inventory, sells,
    investment thresholds crossed.
12. Bug found and fixed in my script: two items are named "Silencer" (one disabled); name lookup now skips disabled
    items. Case 05's Silencer is in the build.
13. Found `data/deadlock-data/data/json/item-popularity.json` (per-hero item pick % and win % by early/mid/late,
    snapshot 2026-11-23, sparse top lists). Ran a scratch script to rank the label, next two and coach picks in it.
14. Checked match durations and Titan/Core times (case 08's purchase is 1:40 before the match ended).
15. Wrote `eval/postmortem_v1.md`.

Not done: no existing files modified, no git, no deadlock.wiki fetch.
