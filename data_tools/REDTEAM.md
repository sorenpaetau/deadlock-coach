# Red team: the tools that turn game data into coach facts (2026-12-13)

Targets: `data_tools/match_facts.py` (post-match, from the deadlock-api record) and `live/read_frame.py` ->
`live/state_read.py` (live, from one screenshot). Log of every run: `logs/2026-12-13_break_data_tools.md`.
Scratch inputs and outputs: `data/scratch_redteam/` (gitignored). Players are named by hero, matches by id.

## Summary

**match_facts.py is sound on the numbers.** It ran on all 12 heroes of 6 matches (2 local, 4 fetched) without
a crash. Three outputs were checked line by line against the raw record by a separate script: purchase times,
every death (killer, time to kill, net worth), damage by enemy and by source group, and net worth at every
sample. All of them matched. What was wrong was the **meaning attached to numbers**:
- "sold" was mostly "upgraded";
- the build section said "no build" when the API simply omitted it;
- a column was labelled "lost to denies" without evidence;
- answers bought at the very end of the game were listed like answers that were owned all game.

These are fixed. Two things a coach should still not lean on:
- the "owned an answer to" table, which ignores conditions such as Cheat Death only working on lethal damage;
- objective lane numbers, whose mapping to player lanes is unverified.

**The live reader is trustworthy only on the one setup it was measured on: a 3440x1440 normal 6v6 board, clear
of tooltips.** Before the fixes, three kinds of bad input produced confident wrong facts with no warning:
- a 16:9 squash of a frame gave "Gap: +236k (+944%) -> AHEAD";
- a frame 30% darker was read as Street Brawl, and gave the local player another player's items;
- a frame with no scoreboard at all produced a full state block from portrait guesses.

Each of these now stops with a stated reason. Covered item cells are now flagged when the visible items are worth
much less than the player's souls, or when the HUD shows items the board does not. The thresholds come from 25
real frames of one match.

**Not tested, because the data does not exist on this PC:**
- real frames at any other resolution or UI scale (every frame here is 3440x1440; the 16:9 cases are crops and
  squashes I made, which is not what the game renders at 2560x1440);
- another player's HUD or settings (colourblind mode, HUD scale);
- whether Street Brawl state reading is correct (it is now refused instead);
- a second normal match (all live thresholds are fitted to one match);
- the model call in `coach_live.py`;
- the objective lane mapping.

One request for a Street Brawl match record returned HTTP 503 and was not retried.

## A. match_facts.py

Command used throughout:
`python -I data_tools\match_facts.py <record.json> --hero <Hero> [--builds <dir>]`.
Records used: `data/matches/153174882.json`, `152801168`, plus `data/scratch_redteam/records/{152888569,
152830383,152916599,152906089}.json`.

| # | Finding | Repro | Came out | Should be | Severity | Fixed |
|---|---|---|---|---|---|---|
| A1 | "Sold at" was mostly upgrades. The API sets `sold_time_s` when an upgrade consumes the component. In 6 matches, 308 of 362 "sold" entries were upgrades. | 152830383 `--hero Abrams` | Purchases: "Enduring Speed ... sold 24:55" | "upgraded into Juggernaut 24:55" | misleading (a coach reads it as "sold his mobility item") | yes: `gone()` checks for an upgrade containing the item bought within 2 s, which agrees with `flags & 1` on 361 of 362 |
| A2 | "Owned an answer" ignored when the answer was bought or sold. In 72 outputs: 2 answers were sold within seconds, and 16 were bought in the last 5 minutes of the game. | 152801168 `--hero` any enemy of Shiv | Shiv listed as owning Dispel Magic | It was bought 18:45 and sold 18:47 | misleading | yes: each entry now carries its times and fate, e.g. "Dispel Magic (18:45, sold 18:47)"; the header names the match end and warns that late answers were not answers for most of the game |
| A3 | Answer conditions are dropped. Cheat Death removes non-stun debuffs only when it triggers on lethal damage (`upgrade_cheat_death_unkillable_passive` in english.json). Debuff Reducer "shortens" knockback and pull, which have no duration. Counterspell "blocks (by rule)" bullet-delivered item procs such as Toxic Bullets, which is doubtful. Indomitable has no description text in the game files. | any output with an "owned answer" table | Cheat Death counted as a general cleanse | conditional | misleading | header warns; rows not changed (they come from `ontology/structured`, which I was told not to edit) |
| A4 | "No starting build id" when the `/v1/matches/{id}/metadata` record has an empty `hero_build_ids`, even though the bulk endpoint shows a build id for every player in the same match. | 152888569 or 152906089, any hero | "no starting build id" | "the record carries no build ids; this does not mean no build was used" | silently wrong | yes; also tells apart "file not fetched" and "404 / other hero's build (likely a Valve default)" |
| A5 | An abandon was not mentioned. Infernus left at 28:03 in a 28:28 game. | 152888569 `--hero Infernus` (or any player) | nothing | "Infernus (own/enemy team) left the match at 28:03" | misleading (a coach would explain a 5v6 loss with itemization) | yes |
| A6 | The `gold_denied` column was labelled "lost to denies". Across 72 players it correlates with the player's own denies (r 0.79), not with lane opponents' denies (r -0.18). | any output, soul sources table | "denied (lost to denies)" | label that says the meaning is unclear | silently wrong | yes: relabelled, with the correlation in a code comment |
| A7 | Deaths before the first stats sample took net worth interpolated from 0, so it was too low. | 152916599 `--hero Yamato` (deaths 1:46, 2:57) | NW like 300 | marked as an estimate | misleading | yes: `~` prefix and a note |
| A8 | Damage-per-interval headers "-3:00" read like negative times. | any | "-3:00" | "to 3:00" | cosmetic | yes |
| A9 | Group damage totals differ from `player_damage_taken` by 0.5-3.2% for 6 of 72 focus players. | e.g. 152830383 | flagged in the file as "not explained" | same | fine as is (already said) | no |
| A10 | Objective lanes in the record are numbered 1-4 (only 1, 3 and 4 seen). Player `assigned_lane` uses 1, 4, 6. The mapping was unverified at audit time; verified 2026-12-13 from where attackers stood at each Guardian and Walker kill in 3 matches: objective lanes 1/3/4 = `assigned_lane` 1/4/6 (logs/2026-12-13_match_facts_gaps.md). | any output, objectives section | lane numbers printed side by side | do not join them | misleading if a coach links "your lane's tower" | no: needs a known match to confirm |
| A11 | match_facts cannot read the bulk `/v1/matches/metadata` format (`data/sample_matches.json`, `data/eval_matches/*.json`): list shape, no `match_info`. | `match_facts.py data\sample_matches.json ...` | error | read it or say it needs the single-match record | crash, loud | no (input format; report only) |
| A12 | Damage from dealer slot 0 (non-hero sources: troopers, guardians, neutrals) is excluded from the by-enemy table. | any | absent | correct for "by enemy", but nothing says it is missing | cosmetic | no |

Hand checks (`data/scratch_redteam/verify.py`, written without reading match_facts' code): 152830383 Abrams,
152888569 Infernus, 152916599 Drifter. All purchase times, deaths, damage by enemy and group (e.g. Warden 19,947
on Abrams) and net-worth comparisons matched. Build membership matched the build file: for example, Restorative
Shot is not in the build and the other items are. Edge cases that did not break: a player who never died, a
player with no build, 4 short-array damage encodings, and a 35-minute game.

`data/reviews/153174882_facts.md` was generated before these fixes. Regenerate it to pick up A1, A2 and A4 to A8.

## B. Live reader (read_frame.py -> state_read.py)

How frames were made: `data/scratch_redteam/make_frames.py`, starting from `data/screens/tab_125503_053.png`.
Commands:
- `python -I live\read_frame.py data\icons <out> <frames>`
- `python -I live\state_read.py <reading> --hero Celeste`

| # | Input | Came out before | Should be | Severity | Fixed |
|---|---|---|---|---|---|
| B1 | 908: frame squashed to 2560x1440 | team souls headers 261k / 25k; state_read printed "Gap: +236k (+944.0% of enemy souls) -> AHEAD", and K/D/A like 21/0/94. The header was accepted because only some players were read and header >= their sum. | refuse | silently wrong | yes, twice: read_frame now returns kind `unsupported_size` for any width other than 3440; state_read now also rejects a header outside 0.4-2.5 x (lobby median souls x team size) when not all players are read |
| B2 | 913: brightness x0.7 | layout detected as Street Brawl (the header-colour thresholds pass at x0.9 and fail at x0.85 on all 33 real frames). Item columns were paired with the wrong heroes: "You: items Opening Rounds, Extra Charge, Mystic Burst" are Paige's items, and "BEHIND -40.3%" came from a 4-player sum. | refuse | silently wrong | yes: read_frame warns when Street Brawl is detected but both 6v6 team-souls headers were read; state_read refuses any layout but normal. Not fixed: the colour thresholds themselves. A dim monitor, HDR or a colour filter could still trip them; the refusal is the safety net |
| B3 | 902: HUD-only frame named `tab_` (no scoreboard) | kind `tab`; 12 portrait guesses; state_read found "Celeste?" and wrote a full state block | "no scoreboard" | silently wrong (every line was flagged, but a block was still produced) | yes: kind `unreadable` when fewer than 4 hero names are OCR'd (real in-game Tab frames had 7-12 of 12). 911 (blur) and 912 (20 px shift) now also come out `unreadable` |
| B4 | 904: shop tiles over the enemy item columns | all 6 enemies had 0 items at 22-32k souls; "enemy item effects: none listed"; no flag | say the lists are incomplete | silently wrong | yes: a player at >= 6k souls whose visible items are worth under 40% of souls is marked `[ITEM LIST INCOMPLETE]`, and the enemy-team split names them. On the 25 real readings this fires only on the covered 17:22 frame (5 columns) and on Bebop at 13:39, where the record shows 5 items owned and the board showed 3, so it is a true catch |
| B5 | 903: dark box over the lower-left cells | Celeste's list was cut from 9 to 7 (Metal Skin and Greater Expansion lost); investment steps and the calculator moved by a tier; no flag without `--prev` | flag | silently wrong | yes: items shown in the HUD but missing from your board column are flagged, and "You" is marked incomplete. Only works when the HUD is yours; a cut enemy list with souls/items above 40% is still not caught |
| B6 | 907: centre crop 2560x1440 | items, names, souls and K/D/A read correctly; clock, kills, HUD and damage panel missing; coach_live skipped the frame silently because there was no clock | say why | misleading (a 16:9 user just gets nothing) | partly: kind `unsupported_size` with a warning. A real 16:9 game does not look like this crop (UI layout and scale differ), so 16:9 support needs real frames |
| B7 | 905/906: other sizes with the same aspect ratio | kind `thumbnail`, state_read exits | fine | cosmetic (label) | warning text added |
| B8 | Street Brawl (tab_121602_002) | names, souls and K/D/A cropped at 6v6 columns. Left-team names do not line up with item columns: two columns both read "Wraith"/"Sinclair". The damage panel read fine. state_read ran with exit 0. | refuse until measured | silently wrong | yes: refused with the reason. tab_122427_029 (2 names read) is now `unreadable` |
| B9 | `--history` when a new match's first frame has no readable match id | it carried over the previous match's id: "Since tab_130015_062 (658:45 earlier): gap change +55k" | no history | silently wrong | yes: the carried id is dropped when the clock goes back by more than 5 minutes or captures are more than 1 hour apart (`history_test.py`) |
| B10 | Build lean on a tie (800 weapon + 800 vitality) | "weapon-heavy" | "mixed" | misleading (small amounts early game) | yes |
| B11 | Duplicate hero on one team | no flag | flag | misleading | yes: flag added (not seen on real frames; would have caught B8) |
| B12 | A file not named `tab_HHMMSS_n.png` | IndexError or a garbage capture time | clear error | crash | yes: ValueError naming the expected pattern. coach_live already catches reader exceptions |
| B13 | "?" (unseen) cells | counted as 800 souls each in the spend, shown as "N unseen cells", and listed as not seen in the answers | fine | - | - |
| B14 | The known 23:45 clock misread (real ~27:45) on tab_125503_053 | used as the clock | flagged only against history | misleading | no: only `--history` catches it (capture time vs clock) |
| B15 | Low-confidence item matches (Healing Rite, Golden Goose Egg, Guardian Ward ...) | listed with `?` and in Reading quality, but still counted in spend and lean | fine for now | - | no |

Regressions checked after the fixes:
- 6 real frames re-read (4 tab, 1 pregame, 1 shop): the readings are identical except for the new `warnings` key.
- state_read ran on all 25 real tab readings: every gap call is unchanged, every "Since" line is unchanged, and
  the new flags fire only where the board really was covered.
- `build_timeline.py` still runs.

## Fixes made (files)
- `data_tools/match_facts.py`: A1, A2, A4, A5, A6, A7, A8.
- `live/read_frame.py`: B1/B6/B7 (size kinds), B2/B8 (layout warnings), B3 (`unreadable`), B12 (file name).
- `live/state_read.py`: B1 (header cross-check), B2/B8 (refuse non-normal layout), B4/B5 (incomplete item lists),
  B9 (history across matches), B10 (lean tie), B11 (duplicate heroes).

Callers that check `kind == 'tab'` treat the new kinds `unreadable` and `unsupported_size` as "not a Tab frame",
which is what they should do. `coach_live.py` prints "skipped (unreadable, ...)".
