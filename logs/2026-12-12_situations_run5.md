# 2026-12-12 situations run 5 (merge 70 Run 5 sources into playbook/situations)

Inputs: Run 5 table in `playbook/sources_fetched.md` (45 videos, 25 Reddit threads, 1.23 MB of text in `data/sources/`).
Same method as `logs/2026-12-12_situations.md`: extraction spec `data/extracts/EXTRACTION_SPEC.md`, merge rules
`data/extracts/MERGE_SPEC.md`.

## 1. Authors
Wrote `data/extracts/authors_run5.md`. Identity merges with existing authors: Midlock (= `holliday-midlock`),
MikeSwift, Tangerine, Parzelion, Coach Fel, pot_dl, fineokay, Rgpenguin, FiveKWatts (= `victor-fivek`), AndrewChicken,
GlutenSnake, Sensu; judgement calls: "MORE POSHYPOP" = POSHYPOP, "Extra Eskay" = Eskay. Coaching videos counted
under the coach: 6d-6FmQcKvI -> Deathy, ljHGcswETEM -> Nickich.

## 2. Extraction batches (sized ~135-150 KB each)
| batch | sources |
|---|---|
| r5-1 | yt 6d-6FmQcKvI, iWpbaSo3Ilw, o6LRaHE_ZUI, ymOBiB-SpvY |
| r5-2 | yt QyTYqL7dbdI, ljHGcswETEM, jaUUre3I1DU, if_CTS0gfOA |
| r5-3 | yt d1csS3QTzFU, SaWE1oSOQwE, 9SdKexOqOo8, p_vAPYoeyuA, 7Q5GSaFP0Wo |
| r5-4 | yt zY3FIfvOQ2g, _s2FMTkSHfA, m2AAaMPxBAA, MRKAc138ry8, L1ExvVbMWKU, nMzPyGWUtIc, 7O_6-WAqi88 |
| r5-5 | yt 30lXEC9NgJ8, UcfJFweSrWo, kthi1t_pR28, NNbrCxDiS4o, wXBAL_3rMNw, ob6P3Dszvjw |
| r5-6 | yt AV-XutD2kfE, lgHen5ZtxOk, qlRK8rrn55M, CgQgnmJy9F0, _IM6qho1sYk, 10KR0H9Ef8g, umgzF_oKRWk, v3Kk16Cq1LE, iNCoERLWPzg |
| r5-7 | yt FacOeXFs3qU, VEw--wlarxM, 6mWQhT7YkTY, OjS5-QKQJAY, ww1W4N6_tsU, Ne2dXJbxWD8, 5jVFL1h4-KQ, eGhHmBzDqZA, RwLNL_n9u6g, 1b4gSpJqEzI |
| r5-8 | reddit 1y2732i, 1ygjfcv, 1y9j0iq, 1ydlxmt, 1y5hfg0, 1y7u934, 1y6ckdc, 1y4yo29, 1yfzvob, 1y5eiou, 1yifj8s, 1y383vo |
| r5-9 | reddit 1yb09pb, 1yarj6g, 1yh3qiz, 1yc8mwg, 1y63zts, 1yjaus6, 1y3mm5p, 1xz1s7e, 1y3h3v7, 1ybdsqi, 1xvh603, 1y4rrtn, 1ydtqyo |
Launched as 9 parallel subagents (Opus), each writing `data/extracts/situations_run5_batch_<n>.md`. About 3-5 min
each.

| batch | rows | notes from the agent |
|---|---|---|
| r5-1 | 68 | Deathy 33 (coach confirmed: the student names him), Daniway 20, MikeSwift 8 (his Eternus claim is the reviewed player), Coach Fel 7 |
| r5-2 | 44 | Tangerine 23, Midlock 15, Sensu 6 (voice comms, thin); **ljHGcswETEM 0: it is a League of Legends coaching video** |
| r5-3 | 73 | AndrewChicken 23, FiveKWatts 15 + 13 (says "Phantom 3" on camera), Coach Fel 11, B3C 11 |
| r5-4 | 65 | fineokay 30, Nightlyy 12, October 5, Remmy- 5, Humble Pendant 5 (satire), lukas 4, Parzelion 4 (garbled) |
| r5-5 | 55 | Rgpenguin 13, Nightlyy 12, Shotty 11, GlutenSnake 8 (ability-draft cast), POSHYPOP 7, Sensu 4 |
| r5-6 | 46 | pot_dl 11, Awiimot 10, Vezdav 7 (transcript is English, not Spanish), Weaverstein 5, Teetwo 4, others 1-3 |
| r5-7 | 26 | purplebunz 7, JBWestside 7, Teetwo 4, Incon 2, five banter-heavy videos 1 each |
| r5-8 | 72 | 12 threads; 1y7u934 0 rows; 10 rows tagged rift-resist claim, several describing play after the removal |
| r5-9 | 49 | 13 threads; 1y3h3v7 (meme, not about urns) and 1y4rrtn (parody) 0 rows |
Total 498 rows; 63 contain NO REASON GIVEN.

## 3. Split by group
Scratch script `split_r5.py` (session scratchpad; reuses `group_of` from the first pass's `split.py`) wrote
`data/extracts/group_r5_<g>.md`. Primary/secondary: any_state 56/0, early_game 89/0, economy 73/51, enemy_comp 60/36,
map_ahead_behind 76/31, map_objectives 73/78, mid_late_and_role 71/0.

## 4. Merge
Wrote `data/extracts/MERGE_SPEC_R5.md` (add authors / disagreements / new principles marked "(new in Run 5)"; stale
rift-resistance marking for old and new entries; "N authors (M from one thread)"; split past ~700 lines; no Reddit
usernames). 7 parallel Opus subagents, one per page, 6-14 min each. Started after the extraction finished, about
20 min into the job (the other job reading the pages had its ~15 min).

| page | rows read | into existing | into new | bare | dropped | principles before -> after (wide/some/single) |
|---|---|---|---|---|---|---|
| any_state | 56 | 29 | 23 | 4 | 0 | 67 (11/20/36) -> 84 (19/20/45) |
| early_game | 89 | ~66 | ~21 | 2 | 0 | 46 (25/11/10) -> 62 (32/15/15) |
| economy | 73 | 60 | 11 | 1 | 1 | 46 (26/15/5) -> 56 (30/13/13) |
| enemy_comp | 60 | 48 | 10 | 1 | 1 | 68 (37/18/13) -> 78 (42/17/19) |
| map_ahead_behind | 76 | 62 | 13 | 1 | 0 | 45 (20/16/9) -> 53 (25/15/13) |
| map_objectives | 73 | 62 | 9 | 2 | 0 | 57 (33/17/7) -> 64 (41/15/8) |
| mid_late_and_role | 71 | 43 | 24 | 4 | 0 | 56 (8/18/30) -> 72 (17/17/38) |
| total | 498 | ~370 | ~111 | 15 | 2 | 386 (161/115/110) -> 469 (206/112/151) |
Secondary rows used to add authors: economy 32/51, enemy_comp 15/36, map_ahead_behind 28/31, map_objectives ~55/78.
A scratch parse of all pages (`top_r5.py`) gives the same 469 and 206/112/151.

Splits (pages past ~700 lines; old file left as a link stub, nothing deleted):
- economy.md -> economy_behind_even.md (19 principles) + economy_ahead_items.md (37)
- map_ahead_behind.md -> map_ahead.md (28) + map_even_behind.md (25)
- mid_late_and_role.md -> mid_late_clock.md (31) + mid_late_role.md (41)

Stale since 2026-11-30 (rift resistances), not counted toward current N:
- economy "Behind: contest your comeback Rift": 5 current (+4 stale: Metro Deadlock, Piggy, Tangerine, Midlock).
- economy "Ahead: don't take the enemy's comeback Rift": 1 (+2 stale: Rgpenguin, Tangerine); some -> single.
- economy "Save team-fight tools": 1 (+1 stale: Piggy); some -> single. Ecoest's resist reason in "Behind: buy damage"
  marked, still counted for his other reason.
- map_ahead "Ahead: skip the comeback rift": 4 -> 2 current (+5 stale: Deadlock Aura, Dreamer, Daniway, Tangerine,
  1 Reddit); wide -> some. "Behind: fight the comeback rift": 6 current (Tangerine stale, Midlock added as stale,
  Deathy added). Single stale asides marked in the first-rift, even-rift, behind-rift facts and comeback table.
- map_objectives "Later rifts: everyone goes": Deadlock Bible stale (6 +1 stale); Metro's resist part marked.
  "Fight the rift only when favoured": HERESY's resist claim marked, still counted; Piggy's disagreement stale.
- mid_late "Piggy's first-Rift principle" renamed "Save a team-wide ult for objective fights", 1 (+1 stale); Metro's
  rift reason in the Mid Boss principle marked.
- any_state, early_game, enemy_comp: nothing depended on rift resistances.

## 5. Rift reward check
- `macro.md` line 245: 1,260 + 222/min; line 423 worked values 3,924 at 12:00 etc.
- `wiki_lookups.md` line 314: wiki says 1,482 + 222/min, scaling starts at minute 13, split equally (not settled).
- Game files: `data/deadlock-data/data/json/convars.json` has only `citadel_koth_reward_base` 1260 and
  `citadel_koth_reward_time_multiplier` 222 (Grep for `koth_reward`); `generic-data.json` KothParams has no reward
  field. No unit for the multiplier.
- Source numbers: HERESY first rift 1,482; FiveKWatts about 1,000 / about 240 each; Daniway under 250 each and about
  4,000 at 25 min; Reddit user about 200 split six ways.
- Fit: 1,260 + 222 x (minutes after 12:00) gives 1,482 at 13:00 and 4,146 at 25:00; matches all. Per rift taken
  (1,926 for the third) and per game minute (6,810 at 25:00) both miss Daniway's 25-min figure.
- Proposed `macro.md` edit (not applied): line 245 Reward -> "1,260 + 222 per minute after 12:00 (1,482 at 13:00),
  split equally across the team (wiki); time origin inferred from the wiki and creator figures, the file gives no
  unit". Line 423 Rift -> "1,260 + 222 x (t - 12): ≈ 1,260-1,482 at 12-13:00, 2,814 at 19:00, 4,368 at 26:00".
  Remove open item 15's rift part once accepted.

## 6. Index and sources
- `playbook/situations.md` rewritten: "For a live prompt" (14 lines of ideas, about 38 lines), page table with the
  split files, top-25 table (page counts plus approximate cross-page unions from scratch `union_r5.py`, which parses
  "Who says it" lines and undercounts grouped Reddit entries), 13 splits, distrust notes, Run 5 bare
  recommendations and game-file conflicts, and the rift-reward finding.
- `playbook/sources.md`: section 1e, 70 rows from the Run 5 table (scratch `tags_r5.py`; two rows whose channel name
  contains a pipe fixed by hand); Reddit rows say "Reddit user (thread)".
- Checked: no `u/` handle and none of the 88 extract-file usernames appear in `playbook/situations*`.
