# 2026-12-12 situations job (playbook/situations.md)

Goal: a state-organised opinion page ("in state S good players do X because Y") from the 89 Run 4 sources plus the
existing entries in playbook/macro.md, itemization.md, counter_buying.md.

## Pipeline (actions and outcomes)
1. Wrote `data/extracts/authors.md` (canonical author per source and old tag, identity merges, dates, post-patch
   flag, rank claims) and `data/extracts/EXTRACTION_SPEC.md` (row format, state codes ST-*/MAP-*, ST-NEW for new
   states, paraphrase and skip rules).
   Identity merges: Midknight = `itemize-video` speaker; HERESY, AShires, Paz, AVG, Cac2510_, AndrewChicken have both
   old and new sources; Chuckjoe (cfkVK0JAH_0) and Joechuck (GdJj4eTx-4I) counted as ONE author (judgement call);
   the coach in 6QUckxgfuzw was confirmed as Deathy (named in the video), so he counts under the old `calico-deathy` author.
2. Extraction: 12 parallel subagents (Opus), each writing `data/extracts/situations_batch_<n>.md`.
   The first launch had unfilled template placeholders. That agent did nothing and the batch was relaunched.
   Batches were sized by bytes (about 190-220 KB each; total Run 4 text 2.18 MB):
   | batch | sources | rows |
   |---|---|---|
   | 1 | yt f4s_56MZ2H8, Dd9EG1Zn1U8, -KOAn9KF2ls, 3vrr5wzCAbQ, zT3dcwlxufE | 57 |
   | 2 | yt X5KmzW3tbYI, 2nnVJR_gCqM, gwEul-FAWUk, YUPVyxAro2Q | 59 |
   | 3 | yt wQCYfKbIkW4, l5wKOegakd4, kpXw-CsLp2o, nkpDMW4bi9Y, zERLgyPkGMg, eAVaSUS2hiA (0 rows, banter) | 46 |
   | 4 | yt 7zxDcfTBLOI (Russian), 7LJTu0xNcIw, WX-j7kwZtEk (coach Arcus), u_Sieyq31sQ, sbHLsjvtn-A, zxJyhMbDtmE | 58 |
   | 5 | yt tqdUnJ0W9s4, 1pnA523Or_w, ZuDZghmBX54, fYAnjrHmCJk, zHpRmHf_3Jo, -15uvr9T5f0, 3dmdfiTiuKI | 59 |
   | 6 | yt 6QUckxgfuzw, cfkVK0JAH_0, mOyPbucB8NI, SntfDJYhb5Y, -k9wju_Q_pA, QIy7P1Y4jOI, RBHxNcSuyew | 60 |
   | 7 | yt cvj2B44dt10, _vn3iy98W3Q, J_4lqe2WleQ, GIRquG8svd8, lkK2pqSEEhk, uomBmXDOpNM, MQhxKCADVjE, kr7A_AvsYgQ | 60 |
   | 8 | yt zjnLopdtpdg, yEIh0cOCwYI, YpjZEX3cLDU, Mb5HddaRRxU, rFwmwQkhpl8, Wc1Se8e2gzU | 64 |
   | 9 | yt TS8dnbUZlV8, QpUUlNRkZMM, bTmz73FkXN0, -lEyasEsFZg (Portuguese), ptd5MmdqIZE, UDgvtNz5TdU, potvERMntjI, GdJj4eTx-4I | 61 |
   | 10 | yt DLZ3Lg5a--s, sY0iicBlgcs, vN2POqkv0fk, Cw9C_NjaWPE, Zb-iXFxVPMg, oD-pjHIWrKI; reddit 1y674tb, 1y61u5z, 1yar2nr, 1yazqwb, 1ybro39 | 82 |
   | 11 | reddit 1y9vh6e, 1yao0cg, 1yik0a9, 1yhc3om, 1yfw18w, 1yiudmg, 1yc1mxr, 1y76i38, 1y6tja5, 1ybmkrq, 1yg3nb7, 1ycdcpc, 1ygt0en, 1yh8lkf, 1ydnfbg, 1yevb15, 1ybl839, 1yhv7mh, 1yfyaja, 1y6fpdl (0 rows, movement tech), 1ybvb01 | 82 |
   | 12 | existing playbook pages macro.md (105), itemization.md (42), counter_buying.md (69); raw sources not re-read | 216 |
   Total 904 rows; 79 contain NO REASON GIVEN.
   Problems the agents reported: very long single-line transcripts needed chunked reads (PowerShell Substring), and
   PowerShell 5.1 garbled the Cyrillic file, so it was read with the Read tool instead. Caption-name guesses are
   marked (?). Some Reddit rows merge several commenters into one row; the merge step counted every listed username.
3. Split by primary state code with a scratch script (`states.py`, `split.py` in the session scratchpad) into 7
   groups, written to `data/extracts/group_<g>.md`. Rows whose secondary codes touched a group were copied in as
   "secondary" rows (author evidence only; clock codes excluded so the mid/late group did not balloon).
   Primary/secondary rows: any_state 131/0, early_game 115/0, economy 143/101, enemy_comp 171/72,
   map_ahead_behind 98/51, map_objectives 144/92, mid_late_and_role 102/0.
4. Merge: 7 parallel subagents (Opus) following `data/extracts/MERGE_SPEC.md`: cluster rows into principles, count
   independent authors, grade them, fact-check each claim against ontology/mechanics, ontology/heroes and
   out/items.md, and write `playbook/situations/<g>.md`.
   Outcome: the harness blocked 6 of the 7 agents from writing `data/extracts/summary_<g>.md` (it refuses report
   files from subagents). They returned the summaries as text instead, and the index was built from those. Only
   `summary_enemy_comp.md` exists on disk. The splits, bare recommendations and game-file disagreements from all
   seven are carried into `playbook/situations.md`. The per-principle tables survive only as the group pages.
5. Index `playbook/situations.md`, written by the lead:
   - A cross-page top-25 table. Ideas that appeared on several pages were merged by hand, using the union of the
     author lists from the summaries. Post-patch counts for merged rows are an upper bound: authors with any
     post-patch source in our set.
   - Top-level sections: splits, concepts, compiled bare recommendations, and game-file disagreements
     (de-duplicated).
6. Ran `tags.py` (scratchpad) to append section 1d (89 Run 4 tags) to `playbook/sources.md`. The first run picked
   up 159 rows, because another session had added a "Run 5" table to sources_fetched.md during this job. The
   section was regenerated from the Run 4 table only (89 rows). Run 5 sources were not read.

## Counts
- Group pages, in lines: any_state 421, early_game 306, economy 556, enemy_comp 439, map_ahead_behind 521,
  map_objectives 380, mid_late_and_role 526. Several pages run over the ~450 target.
- Principles: 386 in total. 161 are widely repeated, 115 have some support and 110 are single source. Some ideas
  appear on more than one page, from different angles.
- Facts checked (per page, summed): 493 match, 89 differ, 181 are not in our pages.
- Rows dropped across the merge: economy 2 (hero-specific); early_game 2 (pure laning mechanics); map_ahead_behind 2
  (belonged to other groups). No other primary rows were dropped; rows without a reason went to Bare
  recommendations. Secondary rows unused because they were off-topic: economy 29, enemy_comp 15,
  map_objectives 25, map_ahead_behind 4.

## Things to distrust or fix
- The rift-resistance claims (8+ sources) are stale. `macro.md` says the resistances were removed 2026-11-30, so the
  "skip the comeback rift" reasoning is outdated.
- `macro.md` rift formula: HERESY's "first rift 1,482" equals 1,260 + 222. The 222 is probably per rift, not per
  minute. Check the convar.
- Counting is only as good as the extract rows. Reddit-heavy principles (index row 1: 11 commenters from one thread)
  inflate counts compared with videos.
- Midknight's old-tag rows are undated, so the post-patch counts handle him inconsistently.
- Not done: the Run 5 sources added to sources_fetched.md during this job.
