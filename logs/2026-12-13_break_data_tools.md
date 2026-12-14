# 2026-12-13 red team: break the data tools

Job: try to break `data_tools/match_facts.py` (post-match facts from a deadlock-api record) and `live/read_frame.py`
-> `live/state_read.py` (one screenshot -> facts). Findings in `data_tools/REDTEAM.md`. Actions and outcomes only.
Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe -I`. Scratch: `data/scratch_redteam/`.

## 1. Inputs found

- `data/matches/153174882.json`, `data/matches/152801168.json`: `/v1/matches/{id}/metadata` shape (`match_info`,
  `hero_build_ids`). These are the only records in the shape match_facts.py reads.
- `data/sample_matches.json` (25) and `data/eval_matches/eval_12_matches.json` (12): bulk `/v1/matches/metadata`
  shape: a list of matches, no `match_info` wrapper, build id per player (`hero_build_id`), and in eval_12 a flat
  per-player `damage_matrix` list (`stat_type`, `source`, `dealer_slot`, `target_slot`, `value`) instead of the
  per-sample matrix. match_facts.py cannot read either directly.
- eval_12 cases worth covering: 152888569 (one player abandoned at 28:03, game 28:28), 152830383 and 152867399
  (no build id for any player), 152916599 (shortest, 22:51, two players with 0 deaths), 152906089 (35:23).

## 2. match_facts.py on every hero of the two local metadata records

- `run_all.ps1 <match> <tag>` (scratch) runs `match_facts.py <match> --hero <h> --out data/scratch_redteam/facts/<tag>_<h>.md` for all 12 heroes.
- 153174882 x 12 and 152801168 x 12: all 24 ran without an exception.

## 3. Fresh records (network: deadlock-api only)

- 4 x `GET https://api.deadlock-api.com/v1/matches/{id}/metadata`, 2 s apart, User-Agent `deadlock-ontology-hobby/0.1`, for 152888569, 152830383, 152916599, 152906089: all 200 (0.85-1.27 MB each). Saved under `data/scratch_redteam/records/`. No other requests.


## 4. match_facts.py on the 4 fresh records (48 runs)

- All 48 ran without an exception. Scan (`scan_facts.py`): no unknown item/hero ids, no nan; group damage totals
  differ from `player_damage_taken` by 0.5-3.2% for 6 of 72 focus players (already printed as "not explained").
- 152888569 and 152906089: `/metadata` has `hero_build_ids` = {} while eval_12 (bulk endpoint) has a build id for
  every player; the facts said "The record has no starting build id for this player".
- Infernus in 152888569 left at 28:03 (`abandon_match_time_s` 1683); nothing in the facts said so.

## 5. Hand checks (`verify.py`, written without match_facts code)

- 152830383 Abrams, 152888569 Infernus, 152916599 Drifter (with `--builds data/eval_matches/builds`): purchase
  times, every death (time, killer, time to kill, interpolated NW focus and killer), damage taken by enemy and
  group, NW at every stats sample vs each enemy, build membership (`buildcheck.py`): all equal to the facts.
- Found: the "sold at" column is mostly upgrades. `flagscheck.py` over 6 matches: 362 sell entries, 308 have an
  upgrade containing the item bought within 2 s (all 308 have `flags & 1`), 53 are real sells; 1 disagreement.
- `owned_check.py`: 74 owned-answer entries in 72 files; 2 were sold, not upgraded (152801168 Shiv Dispel Magic
  bought 18:45 sold 18:47; 152906089 Shiv Counterspell 25:13 -> 25:29); 16 bought in the last 5 minutes.
- `denied.py`: `gold_denied` vs own denies r = 0.79, vs lane opponents' denies r = -0.18 (72 players).
- Answer claims checked against `localizations/english.json`: Cheat Death "remove all non-stun debuffs" only when
  it triggers on lethal damage; Divine Barrier non-stun; Debuff Reducer duration of all negative effects;
  Counterspell parry vs abilities and items; Indomitable has no description text (class `upgrade_auto_cleanse`).

## 6. Fixes to data_tools/match_facts.py, re-run 72 + 1 runs, no exceptions

1. sold vs upgraded (`gone()`), in purchases, enemy timelines and the owned-answer column.
2. owned-answer column shows "sold m:ss" / "upgraded into X"; header names the match end and that conditions are
   not shown.
3. build message: empty `hero_build_ids`, build file not fetched, file is 404/other hero: three distinct texts.
4. abandon line in Result.
5. `gold_denied` column relabelled (was "lost to denies").
6. deaths before the first stats sample: NW values marked `~` with a note.
7. damage-per-interval headers "to 3:00" (were "-3:00").
- Regression: `153174882.json --hero Celeste --screens data\screens\readings` still runs.

## 7. Live reader: adversarial frames (`make_frames.py`, frames under data/scratch_redteam/frames)

Frames made from data/screens/tab_125503_053.png (23:45 misread clock, real ~27:45) unless noted:
900 copy, 901 shop frame renamed tab_, 902 plain HUD frame renamed tab_, 903 dark box over lower-left item cells,
904 shop tiles pasted over the right columns, 905 2560x1072, 906 5120x2143, 907 centre crop 2560x1440,
908 squash to 2560x1440, 909 noise, 910 gradient, 911 blur, 912 shifted 20 px down, 913 brightness x0.7.
Plus Street Brawl tab_121602_002, tab_122427_029, tab_122652_033.

Before fixes (`read_frame.py data\icons data\scratch_redteam\readings <frames>`, then `run_state.ps1`):
- 901/909/910 pregame (fine). 905/906 thumbnail, state_read exits (fine).
- 902: kind tab, 12 portrait-only guesses, state_read ran for "Celeste?" and wrote a full block. 911 similar.
- 903: Celeste's list cut to 7, no flag. 904: all 6 enemies 0 items at 22-32k souls, "enemy item effects: none".
- 907: board read correctly but clock/kills/HUD missing; coach_live would skip every 16:9 frame.
- 908: "Gap: +236k (+944.0% of enemy souls) -> AHEAD" (header 261k accepted: partial player read, header >= sum).
- 912: names garbage; state_read exit 1 (Celeste not found).
- 913: layout misdetected as streetbrawl; Celeste's row got Paige's items; "BEHIND -40.3%" from a 4-player sum.
- Street Brawl: names/KDA read at 6v6 columns; left team names do not line up with item columns.
- `layout_margin.py`: all 33 real normal frames read as normal at brightness x0.9, none at x0.85.
- `ocr_names.py`: real in-game Tab readings have 7-12 of 12 names by OCR; broken frames 0-1.
- `state_all.py`: visible item value / souls (souls >= 6k) lowest on uncovered boards 0.55; covered board
  tab_124439_028 0.11-0.25. Bebop 13:39 (0.38) was a true cut: record shows 5 items, reading 3.

## 8. Fixes to live/read_frame.py and live/state_read.py

read_frame.py:
1. height != 1440 -> kind thumbnail with a warning; width != 3440 at 1440 high -> kind `unsupported_size`.
2. capture time parsed by regex; a file not named tab_/shop_HHMMSS_n raises a clear ValueError (was an IndexError
   or a garbage time).
3. `warnings` list: streetbrawl detected while both 6v6 team-souls headers read -> "probably a 6v6 board";
   streetbrawl -> names/souls/KDA are at 6v6 positions.
4. kind `unreadable` when fewer than 4 hero names are OCR'd on a tab frame.
state_read.py:
5. partial player read: header must be within 0.4-2.5 x (lobby median souls x team size), else not used.
6. layout other than normal -> SystemExit with the reader's warning.
7. visible items < 40% of souls (souls >= 6k) -> flag + "[ITEM LIST INCOMPLETE]" on the player, enemy-team split
   says which lists are incomplete.
8. HUD items missing from your own board column -> flag + incomplete marker on "You".
9. duplicate hero on one team -> flag.
10. lean tie (e.g. 800 W + 800 V) -> "mixed" (was "weapon-heavy").
11. --history: the carried match id is dropped across a clock reset > 5 min or > 1 h between captures (a new match
    whose first frame had no id used the previous match: "gap change +55k" over "658:45", `history_test.py`).

Re-runs after fixes (readings in data/scratch_redteam/readings2, state output state_out2):
- 902/911/912 unreadable, 907/908 unsupported_size, 913 and both Street Brawl frames refused with the warning;
  904 marks all 6 enemies incomplete; 903 flags "HUD shows Greater Expansion, Metal Skin" missing.
- `regress.py`: 6 real frames (4 tab, 1 pregame, 1 shop) re-read: readings identical apart from `warnings`.
- `state_flags.py` / `render_all.py` on all 25 real tab readings: all run; new flags only on 13:39 Bebop (true cut)
  and the five covered columns of 17:22; "Since" lines unchanged (23 of 25).
- build_timeline.py on readings2 runs (the new kinds get a heading with no board table).
- One GET for a Street Brawl record: HTTP 503, not retried.
