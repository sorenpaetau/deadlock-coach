# Step 5: tools bound to the moment, moments from match records, loose ends (2026-12-14)

Brief (from the lead): bind the five tools to the Snapshot and delete `tools.args` and the old-name wrappers;
`snapshot.from_record(record, hero, t)` with a reader check against the 14 saved shop moments and a case maker
(eval/make_buy_cases.py); coverage classes; the red record-check test; prompt.py / fetch_icons.py off
out/items.md; the `%` placeholders; new goldens; docs. Start: HEAD `85db741`, tree clean. Written as I go.

## Record check (bounded investigation, a read-only helper agent, ~6 min)
- Three records alone: unexplained SP 12, weapon % 12, max health 14 (324 samples); 154141192 alone: 10, 0, 8
  (144 samples).
- What the late misses look like: on every late max-health miss (Lash, Venator, Seven, Shiv, Silver, Drifter) the
  measured value is the calculator's minus exactly the investment step of the player's last purchase, a 6,400-soul
  item (Counterspell 3,200) bought 19-57 s before 45:00. At 45:00 those rows are "investment lag" (within 60 s);
  at the final sample (46:04) the step is still missing 83-121 s after the buy, so they fall to unexplained.
  Solomon 40:00 lacks Mystic Reverb's Spirit step 154 s after the buy.
- A pattern that fits but does not hold: in all six health cases the hero gained no level between buy and sample
  (four at 36). "Step as of the last level-up" over all records lowered exact SP from 531 to 514.
- Ruled out: levels past the souls table (36 rows, all PowerIncrease; record level always = level for net worth),
  step thresholds (11,200-24,000 Vitality and 16,000-41,600 Spirit match elsewhere), unmapped pickups (every type
  maps), Mid Boss (misses on both teams), item count, a frozen last sample, a plain longer lag (worse everywhere).
  Widening LAG_S to 130 s would pass the limit but hides the effect: not applied.
- Outcome: not found. `test_unexplained_within_limit` now asserts the three-record limit (green);
  `test_unexplained_within_limit_with_fourth_record` is an expected failure with the question in its docstring;
  the question is under "Open items" in calc/README.md.

## 1. Tools bound to the moment
- `coach/tools.py`: `bind(snap)` -> (definitions(bound=True), runner closed over the Snapshot). `fill(name, inp,
  snap)` adds what the model left out: build's `me` (hero, souls = net worth - 600, level, items, tiers; tiers
  not read become 0 and are named), `free_slots`, `damage_mix` (the death-panel tally), an `enemy` given as a
  hero name (its items, souls, tiers); counters' `owned`, `budget` (souls in hand; not with `by`) and the
  enemy's build when the target is an enemy hero; lookup's `owned`; ability's `holder` (the player, or the
  enemy whose ability it is). Explicit arguments win. A result says in one line what it took ("from this moment:
  ..."). Bound definitions: build's `required` empty, `enemy` / `holder` accept a string; one "Bound to this
  moment" line per tool. Unbound (the review) is unchanged.
- Deleted: the `tools.args` section, `ALIASES`, the wrappers `calculator` / `ability_numbers` / `what_answers` /
  `interaction` and their tables, `coach/snapshot_prompt.md` (read by nothing since step 3). Renamed in
  coach/review.py, coach/review_prompt.md, data_tools/match_facts.py (the "Build at mm:ss" JSON is now the
  tools' build object, `{"hero", "souls", "tiers", "items", "imbue", "pickups"}`), calc/README.md, live/README.md.
- live/coach_live.py: `CT.bind(snap)` per press (definitions are the same every press, so they stay cached).
- The brief says once that the tools know the moment and that `opinion` opens `playbook/BUYING.md` by chapter.
- Noise cut, read as the model would on match 3 shop_000608_079 (Venator, 34:25): footing legend once; the block
  footing ("here: untagged = [file] ...") once for build; per-line tags dropped where they repeated it; the
  spending-steps line dropped (the situation block says it); counters merges effects whose answers are the same.
  Lengths, chars: build {candidates Silencer, Spellbreaker; enemy Seven} 5,398 -> 4,687; counters Seven
  4,347 -> 3,852. Others after: ability Storm Cloud 1,534, Gutshot 1,471, lookup Spellbreaker 1,390,
  counters Storm Cloud by Spellbreaker 1,254, opinion buying ch. 1 3,645. Tool definitions: bound 11,071 chars
  (~2.8k tokens), unbound 10,353.
- Tests: the old-names test replaced by "old names are gone"; BoundToolTests (defaults, override wins, counters /
  lookup / ability from the moment, `by` adds nothing); match_facts test runs the page's build objects through
  build / counters / ability.

## 2. from_record, reader check, cases
- `coach/snapshot.py from_record(record, hero, t)`; helpers in game/record.py (stat_at, stat_bracket,
  stat_before, tiers_at, deaths_before, walkers_down, source_type, damage_to). match_facts.py keeps its own nested
  copies (not refactored: no behaviour change wanted there).
- Choices: items held just before t (strict); net worth on the straight line between samples (the only read
  past t, and an estimate of what the game showed at t); level = souls-table rows <= net worth - 600 (agrees
  with the record's own `level` on 10 of 10 samples checked); flex slots = enemy Walkers down (ids 5-8), at most
  3; deaths with killers, panels with rows None; damage before deaths = the lethal matrix (stat_type 4 has only
  specific sources, so each is typed by class: gun bullet, melee, ability spirit, item untyped [inferred]) at
  the last sample <= t; the build only from data/matches/builds/<id>.json when the record names it for this
  player and hero (2 of the 5 records do: 154153943 and 154159841 carry ids; only some files are on disk).
- First run showed the lethal series empty: stat_type 4 has no group sources (Bullet/Ability/...) at all.
  Fixed with source_type.
- Sections: the situation says when it is cut from a record (no "the screen rounds"), the deaths block prints
  killers only, the build block says "the build file's order", the board block says "as of now".
- `from_screen` boons now use net worth - 600 (the tools' and the record's convention); live/state_read.py's own
  calculator line still uses the board souls as is (left alone; display only).
- `python -X utf8 -I eval/compare_screen_record.py` (14 moments; each field at the time the screen read it:
  own tiers at the upgrade-panel read, enemy items at that column's read, enemy souls / tiers / gap at the
  board read; "between samples" = the screen value lies inside the record's values at the samples either side):

  | field | agree | timing | between samples | differ | not read |
  |---|---|---|---|---|---|
  | own souls in hand | 2 | 0 | 12 | 0 | 0 |
  | own items | 11 | 0 | 0 | 0 | 3 |
  | own slots usable | 14 | 0 | 0 | 0 | 0 |
  | own level | 5 | 0 | 5 | 0 | 4 |
  | own tiers | 5 | 1 | 0 | 8 | 0 |
  | enemy items | 80 | 1 | 0 | 3 | 0 |
  | enemy souls | 25 | 0 | 55 | 0 | 4 |
  | enemy tiers | 84 | 0 | 0 | 0 | 0 |
  | team soul gap | 8 | 0 | 6 | 0 | 0 |
  | deaths so far | 13 | 1 | 0 | 0 | 0 |

  The 8 own-tier differences are all the ultimate slot: Bebop's ult reads T3 on the screen at 7:13, 16:30, 19:31
  and 31:07 while the record has it unlocked at 6:42, T1 at 29:02, T2 at 32:53 (reader error); Seven's ult reads
  locked while the record has it unlocked at 5:50 (reader error). The 3 enemy-item differences are one Yamato
  Restorative Shot the screen sees from 7:09 and the record lists only at 32:49 (bought the second Melee
  Lifesteal leaves): the record is the odd one here, not from_record. Timing: Silver's Enduring Speed bought
  at 7:23, board read 7:24; Venator's slot 1 upgraded in the second of the read. Souls cannot be checked closer
  than the record's 3-5 minute samples; nothing falls outside them.
- `python -X utf8 -I eval/make_buy_cases.py <id> --hero <H>`: one case per shop visit (buys no more than 20 s
  apart), cut 1 s before the first buy; skipped when the souls estimate is below the first item's price.
  154141192 Venator 11 cases; 154153943 Seven 8; 154159841 Bebop 9 (1 skipped); 153174882 Celeste 11;
  154070738 Celeste 10. Into data/buy_cases/ (gitignored), answers.json apart.

## 3. Loose ends
- Coverage classes (coach/snapshot.py jobs_of), checked against every card's rows (scratch dump of which rows
  put each card in each class). Changes: lockdown leaves out movement silence, stamina lock and stamina regen
  lock (drops Slowing Hex, Capacitor, Bebop Grapple Arm, Billy Chain Gang, Silver Entangling Bola, Apollo Riposte,
  Kelvin Frost Grenade); cleanse = removes or blocks crowd control, not "reduces debuff duration" (drops Debuff
  Reducer, Spellbreaker, Weighted Shots, Blood Tribute, Frenzy, Scourge, Unstoppable's innate line, Dynamo QE,
  Warden Willpower, Abrams Infernal Resilience, Baba, Bebop Sticky Bomb, Victor Jumpstart) and not an ability's
  own unstoppable while it runs (Naptime, Chain Gang, Seismic Impact, Hotel Guest); sustain leaves out heals on a
  kill, death, parry, purge, transform, completion or out of combat (Healbane, Dispel Magic, Counterspell,
  Rebuttal, Fortitude, Mina Rake, Drifter Bloodscent, Graves Jar of Dead, Yamato Shadow Transformation, Silver's
  Lycan Curse, Calico Return to Shadows). Left as is: Warden's Last Stand "blocks fear" while channelling still
  counts as protection (a `blocks` row; the same argument as Naptime could drop it).
  Coverage lines: names only, kit marked, x2 for repeats, four then "+N more".
- Record check: see the top of this log.
- coach/prompt.py `--items full` and live/fetch_icons.py read the catalogue (`item_text.page`, `entries`,
  `heroes`). out/ is kept: out/items.md is the item page people read (the hub serves out/), out/heroes/ is read by
  `calc/deadlock_calc.py --selfcheck` and linked from every ontology/heroes sheet. build_corpus.py now renders
  items through `item_text.page` and writes LF; out/items.md regenerates identical except the placeholders.
- Placeholders: Catalog.item_text fills `{s:Name}` from the item's own value of that name: Frenzy "below 50%
  health", Indomitable "reduced by 20%", Restorative Locket "within 32m", "up to 3 stamina". None left.
- Goldens: `bash data/goldens/make.sh base` at the end (old base removed first).

## Verify
- Tests: 128 in five modules OK (1 expected failure). Selfcheck 0 failures. Structured rebuild identical.
- `live/coach_live.py --dry-run --replay` match 3 (tab_000446_078 + shop_000608_079, history readings_r4) and
  match 2 (tab_203709_046 + shop_203924_048): both build; ~37.3k / 37.4k chars (~9.3k tokens), tools 11,071.
- `coach/review.py <id> --hero <H> --dry-run` for 153174882 / 154070738 Celeste and 154141192 Venator: built.
- Hub on port 8813: /, /hub/app.js, /hub/style.css, /api/live (the match 3 dry run written to data/live),
  /api/status all 200; stopped by its process id.
- data/buy_tests/sections_v2/: the 14 requests with snapshots, 22,372-31,079 chars (mean 26,367; v1 27,287).
  Against v1 snapshots only coverage and the boons-derived max health / resists / EHP changed.
- Goldens: `bash data/goldens/make.sh base` (eval.test_sections added to its test line): 14 buy requests (the
  match 3 round 5 ones byte-identical to sections_v2), 3 review dry-runs (166-177k chars), 3 facts pages,
  tests 128 OK (1 expected failure), selfcheck 0, structured identical. This is the new baseline.
- Docs: AGENTS.md layout / what exists, README folder table, calc/README and live/README tool paragraphs, a
  status table at the top of each audit file.
- Python after step 5 (tracked, lines / files): calc 5,391/6, coach 4,205/9, data_tools 5,148/13, eval 1,854/8,
  game 808/7, hub 815/2, live 6,497/19, ontology 5,939/12; total 30,657 in 76 files.

# Trial fixes (2026-12-14, after data/buy_tests/trial_2026-12-14)

Brief (from the lead): six bugs the stand-in trial found; bug fixes only, no new modelling. Start: HEAD `2eea150`.
Written as I go.

## 1. `build` crashed with several candidates
- Reproduced at match3_round5/shop_000608_079 with the trial's list (Fortitude, Silencer, Fury Trance, Inhibitor,
  Colossus, Counterspell): `TypeError: sequence item 1: expected str instance, dict found`. Pairs one by one: only
  Fortitude + Colossus fails. Cause: `calc/shop.shared_components` returned `shared_component_words`' dict (per
  candidate, for the fight model's table) and `t_build` (and `deadlock_calc --compare`) joined / printed it as
  text. It fires only when two candidates upgrade the same owned component, so "one candidate per call worked".
- Fix: `shared_components` returns text, one line per shared component ("Fortitude and Colossus both upgrade your
  Extra Health: ...").
- Tests: `StatPanelTests.test_candidates_sharing_a_component` (fails on the old code); `SavedMomentToolTests`
  calls bound `build` with the first three rows of each saved moment's candidates section (plain, `together`,
  with `enemy`), 14 moments. Note: that sweep passes on the old code too: none of the 14 moments' first three
  candidates share a component.
- Found on the way: `BoundToolTests` had never run. Its `setUpClass` stored the bound runner as `cls.run`, which
  replaced `TestCase.run`, so unittest called the runner instead of the tests and counted nothing (44 tests ran,
  not 49). Renamed to `cls.runner` (a staticmethod). One of its tests then failed on its own argument (`counters`
  with target "stun" and `by`: `by` needs an ability or item); it now uses an enemy ability.

## 2. `together`
- `build {"candidates": [...], "together": true}`: `calc/shop.package` buys them in the order given against the
  current inventory (`_candidate` per item on the running item list, so a later upgrade of an earlier buy or a
  shared component is priced as the shop would), sums list prices and what is paid, counts slots (an item that
  consumes a component takes its slot), checks them against free slots (+1 with `sell`), and computes the stat
  panel after, the spending steps crossed, the damage-mix EHP and ability changes. Same arithmetic as
  `candidate`; nothing new modelled. Rendered as one block ("= together: A + B: list prices ..., you pay ...").
- Example (match3_round5/shop_234822_035, Venator): Fortitude + Hollow Point: list 6,400, pay 5,600, needs 1 of
  5 slots, max health 2,136 -> 2,812, weapon +66% -> +82%, crosses the weapon (+46 -> +62) and vitality
  (+15 -> +38) steps.
- Test: `StatPanelTests.test_together_one_purchase`.

## 3. Own ability tiers
- Scoring setup: data/screens/match3 holds three matches; score_abilities needs one match per readings folder.
  Split readings_r4's Tab readings by the match id read on screen (unread ids: the neighbour's; the frames between
  the Seven match's end and the Bebop match's first id, tab_0042xx-0046xx, go to Bebop) into a scratch folder.
  `python -X utf8 -I live/score_abilities.py data/matches/<id>.json data/screens/match3 <split>/<id> --hero <H>`;
  matches 1 and 2 as before (data/screens + data/screens/readings, data/screens/match2 + its readings).
- What the frames show (crops of the panel, bottom centre):
  - Bebop, tab_004734_181: an opaque green item tooltip lies over the ultimate's column. Its green is within
    the bought-pill tolerance, so the column read as three bought pills: T3, unlocked. The memory keeps the
    highest read per ability ("tiers only go up"), so that one frame made the ult T3 for the rest of the match
    (7:13, 16:30, 19:31, 31:07). Reader error.
  - Seven: not a misread. The ult column was read once at 5:51 as locked (a white "UNLOCK" block; the record
    unlocks it at 5:50), then never again until 17:15: at 7:53 a translucent tooltip covered it, on other frames
    no panel, and at 17:15 the next pill was drawn white (affordable, recommended), which the reader did not know.
    The memory stamped every column with the latest panel read's time, so a 5:51 "locked" was shown as fresh.
    Lightning Ball T1 likewise came from the 7:53 read (T2 at 7:54 in the record).
  - Bebop's "Grapple Arm T1" at 16:30: read 15:26, the record's T2 at 15:23: clock-model timing.
- Fix in live/read_abilities.py (no frame-specific numbers): a column is read only when the panel background
  shows in the gaps below T1, between the pills and above T3 (y 1263, 1234, 1205, 1175, same x band as the pill
  sample); a cover does not leave those gaps. A bright pill (mean > 150, green >= red: pale green, light green,
  white) is the affordable next tier. One white block over the whole column (pills and gaps) is a locked,
  unlockable column: tier 0, unlocked False.
- live/buy_memory.py: each own column keeps its own read time (`t_col`); a column not readable on a frame keeps
  its older value and older time.
- coach/snapshot.py: each ability carries `age_s` (its column's read). The second source, your column's
  scoreboard bars (max-kept in the memory), is compared: when both are read and differ (a locked ability counts
  as 0 on the board), the tier is None with an `unknown` line naming both reads. On the 14 moments this fired on
  none (after the reader fix the two agree).
- Readings: `data/screens/match3_out/readings_r5` = r4 with `ability_panel` and the board `ability_tiers`
  recomputed by the fixed reader (script in the session scratch: copy, then `RA.own_panel` / `RA.board` per Tab
  reading, as read_frame does); 144 Tab readings, 24 panel reads changed, every change from None to a value or
  the tooltip column from T3 to None.
- Scores, own upgrade panel tiers, right / wrong / unread (score_abilities, its clock model):

  | match | before | after |
  |---|---|---|
  | 153174882 Celeste (m1) | 83 / 0 / 11 | 89 / 0 / 5 |
  | 154070738 Celeste (m2) | 159 / 0 / 14 | 170 / 0 / 3 |
  | 154141192 Venator (3a) | 221 / 0 / 15 | 231 / 0 / 5 |
  | 154153943 Seven (3b) | 33 / 0 / 22 | 39 / 0 / 16 |
  | 154159841 Bebop (3c) | 167 / 24 / 46 | 186 / 25 / 26 |

  Unlocked: the same right / unread as the tiers in m1, m2, 3a, 3b (0 wrong); 3c 183 / 8 / 46 -> 203 / 8 / 26.
  Board bars unchanged (that code did not change): m1 1148/0/32, m2 2093/0/44, 3a 2766/1/139, 3b 705/10/31,
  3c 2457/187/238.
  3c's "wrong" (and its board's 187) are the scorer's clock, not the reader: the on-screen clock stood at 10:00
  for about a minute of captures (00:54:24-00:55:20), so one capture-to-clock offset for the match is up to a
  minute off before that. Scored with each frame's own clock read instead (frames with no clock read left out,
  including the tooltip frame): 3c 175/0/35 -> 190/0/20; 3b 27/0/21 -> 33/0/15; 3a 194/0/15 -> 204/0/5;
  m2 139/0/13 -> 149/0/3; m1 82/1/11 -> 88/1/5 (the same one cell wrong before and after). Nothing got worse.
- eval/compare_screen_record.py: own tiers now compared at each column's own read time, plus "own tier, each"
  (one ability at a time); default input sections_v3. On sections_v2 (before): own tiers 5 agree / 1 timing /
  8 differ; each 42 / 6 timing / 8 differ. On sections_v3 (after): own tiers 8 / 6 timing / 0 differ / 0 not
  read; each 46 / 10 timing / 0 differ. The timing rows are reads that were right when made and are labelled
  with their age in the request (Seven's ult "locked (as of 5:51, 7 min ago)").
- Tests: `OwnPanelReader` in eval/test_sections.py (a drawn panel: tiers, a column under a green tooltip is not
  read, the UNLOCK block, a white next pill); both fail on the old reader.

## 4. Ages on old reads
- coach/sections.py `as_of(now, age)`: " (as of 5:10, 7 min ago)" for a read older than 60 s; several ages give
  "as of 4:54-11:06, up to 8 min ago". Used once per line: Score, You (K/D/A, net worth), Rich, Your side brings
  (teammates' items), Enemies bring (their items), and per ability when the columns were read at different times.
- Death summary (screen panels): "(deaths 3, 5 of your 7, panels read 7:09, 9:10, the last 7 min ago; deaths 6,
  7 since have no panel, so who killed you then is not known; ...)" before the list of who did the damage.
- Bound tools: the "from this moment" line names the age of the enemy build it filled in, e.g. "Drifter's items,
  souls, tiers (items as of 5:51, 7 min ago; souls and tiers as of 11:06, 2 min ago)" (build, counters, ability
  holder).
- Tests: `AgesAndCounts` (eval/test_sections.py), `BoundToolTests.test_age_of_the_enemy_build_it_filled`.

## 5. K/D/A against the shop's death
- When the shop frame proves more deaths than the board's K/D/A: "K/D/A 5/0/0 and net worth 15,000 on the board
  read at 16:03; you have died since: 1 death now". Test in `AgesAndCounts`.
- Level 21 (request) vs 20 (record) at shop_234822_035: the HUD read 20 (the souls-table level is HUD + 1 = 21);
  the board read net worth 15k at 16:03 (14.5-15.5k: level 21-22). The record has samples at 15:00 (11,810,
  level 18) and 20:00 (18,279, level 24); from_record's 20 is the straight line between them. Record estimate,
  not a reader error.
- Consecrating Grenade T0 (request) vs T1 (record): the record's T1 point is at 16:03, the second of the last
  panel read. Timing, not a reader error.

## 6. The brief's block paragraph
- coach/request.py: "The blocks below, in order. They are ordered for caching (what stays the same comes first),
  not by importance: start from state.situation, plan.build and items.candidates and treat the rest as
  reference." Section order unchanged. Test `AgesAndCounts.test_brief_says_where_to_start`.

## Verify
- Tests: 143 in five modules OK (1 expected failure). Selfcheck 0 failures. Structured rebuild identical.
- Dry runs: match 3 (`--hero Venator --history data/screens/match3_out/readings_r5 --replay tab_000446_078
  shop_000608_079`) ~37.8k chars, tools 11,225; match 2 (`--hero Celeste --history data/screens/match2/readings
  --replay tab_203709_046 shop_203924_048`) ~37.9k chars. Both build.
- data/buy_tests/sections_v3/: the 14 requests with snapshots (buy_session over readings_r5), 22,578-31,343
  chars (mean 26,673; v2 26,368).
- Goldens: data/goldens/make.sh now reads readings_r5; `bash data/goldens/make.sh base` (55 s): buy requests
  identical to sections_v3, tests 143 OK, selfcheck 0, structured identical. New baseline.
