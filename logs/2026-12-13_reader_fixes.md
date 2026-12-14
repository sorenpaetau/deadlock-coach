# Reader fixes against two match records (2026-12-13)

Job: make the screen reader as close to exactly right as possible, measured against the records of matches
153174882 (frames `data/screens/tab_*.png`) and 154070738 (`data/screens/match2/tab_*.png`). Local hero Celeste
in both. Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe -X utf8 -I`.
Actions and outcomes only.

## Baseline
- Re-read every tab frame of both matches with the reader as committed (878e03a) into
  `data/scratch/reader/before_m1`, `before_m2`.
- Wrote `live/score_reader.py`: per-field scorer against the record (items, K/D/A, hero, souls, match id).
  K and D are exact from `death_details` (kill counts from killer slots equal the record totals for all 24
  players); assists only bracketed by the 3-minute samples; souls bracketed by rounded net worth at the samples.
- Board column order is lane order 6, 4, 1 on both teams (both matches), not player-slot order; within a lane
  pair the order is not in the record, so the column truth is the per-column majority of the name text,
  checked against team and lane.
- Owner direction mid-job: persistence across frames of one match is first class (same match from capture order,
  clock continuity and roster; match id only one vote; state on disk; bounds from previous confident values).

## Baseline numbers (reader at 878e03a, `live/score_reader.py`)
- m1 (25 tab frames): items 2,322 record items stable over +-6 s; 0 confident wrong; low-confidence 36 right / 2
  wrong; 24 missing silently (22 in tab_124439_028 under a tooltip). K/D/A 8 wrong, 44 unread of 300. Hero 3 wrong
  (all portrait fallbacks). Match id 4 wrong, 5 unread of 25. Souls 0 wrong, 9 unread.
- m2 (45 tab frames): items 4,099; 0 confident wrong; low-confidence 114 right / 4 wrong; 140 missing silently
  (44 in 204059_053, 32 in 205045_066, 30 in 203929_050, 21 in 205149_069, 12 in 202848_020). K/D/A 15 wrong,
  87 unread of 540. Hero 12 wrong (11 portrait fallbacks, 1 text "Billy" for Haze). Match id 5 wrong, 14 unread.

## Board vertical offset
- Text crops of the two first m2 frames sat 5-7 px off: the item-edge search chose dy 5 and 7 (few items).
- Measured the header's blue team-souls box (x 1605-1635): top edge at y 60 or 71 on all 76 in-game frames of
  both matches, never anything else. `read_scoreboard.header_shift` now gives 0 / 11 and the dy search is limited
  to that state -1..+2. Free search kept as fallback when the box is not found.

## K/D/A (problem 3)
- Looked at 6x crops plus masks (scratch `kdacrops.py`). Findings: kills are drawn BOLD and bright; deaths and
  assists THIN and about half the contrast. The v1 reader used one binarisation and one mixed-weight template set.
  Thin strokes broke into 4-connected pieces: '6' -> '6' + '.', thin '0' -> '0/122.1/0'. Bold 9 matched a '5'
  template (Shiv 9/4/10 -> 5/4/10, Haze 9/3/3 -> 5/3/3); thin 5 read as 3 (2/5/7 -> 2/3/7). The thin '1' had no
  matching template ('4/1/0' scored 0.0). '61' for 6 = '6' plus a stray piece. "k" / "." strings = the same
  fragments classified as other glyphs. A "STREAK" kill banner and a pale wedge cover the K/D/A row in some frames.
- New `live/read_kda.py`: ink = min channel minus column median; band found by row profile; per-group column runs,
  runs not reaching digit height merged with a neighbour <= 2 columns away (thin 4's diagonal fades), runs wider
  than a digit split; NCC against bold (K) / thin (D, A) prototypes; unread if any digit scores < 0.80 or margin
  < 0.04 (set before testing, not fitted).
- Prototypes = averages of digit patches from cells whose numbers the record pins down (K, D unchanged within
  +-8 s; A only when the 3-min bracket is flat). Cross-check: prototypes from m1 only, read m2: 1,248 right,
  0 wrong, 13 unread of 1,261 numbers. From m2 only, read m1: 621 right, 0 wrong, 11 unread of 632. Every unread
  is a covered row (STREAK banner) or a missing segment. Shipped prototypes use both matches (`live/glyphs_kda/`,
  20 PNG, game font only).

## Low-confidence active items (problem 6)
- Side-by-side crops vs shop art: every chronically low icon is an ACTIVE item. The board draws actives round
  (dark corners) with an "ACTIVE" pill from about row 26 of 36; the mask cut only from row 28 and kept the corners.
- Active references (is_active_item in data/api_assets/items.json) are now compared inside a disc r=16 and above
  row 26. On the same crops: Guardian Ward 0.61 -> 0.92, Cold Front 0.62 -> 0.91, Grit 0.74 -> 0.97, Healing Rite
  0.76 -> 0.94; top match unchanged. Sweep of radius 11-17 x pill cut showed the pill row is the cause (radius barely
  matters). Passive items keep the old mask.

## Match id (problem 5)
- Crops of the "MATCH: n" line (8x): small light text with a drop shadow over the world. Misreads are stable per
  frame: tab_124305_025 gives 133174332 from four different preprocessings (raw x3, grey x3, inverted grey x3,
  raw x4). So agreement across preprocessings does not prove a read.
- Tested raw/grey/ink/inverted/x4 variants over all 147 3440x1440 frames: inverted grey 124 right, 6 wrong; any
  two of four agreeing on a 9+ digit string: 123 right, 4 wrong, 20 none.
- `read_frame.read_match_id` now reads four preprocessings, value = a string two agree on (else unread), and keeps
  every read in `reads`. One frame never settles the id: `match_state.py` settles it when two frames agree.

## Hero names (problem 4)
- Free OCR plus fuzzy match produced the one wrong text read (banner "KILL" -> Billy). Exact-only matching over all
  840 board cells: 811 exact and right, 0 wrong.
- Added an ink pass (min channel minus column median, dark on white) beside the raw strip; still exact-only.
- Cells with no OCR text (HAZE/LASH/SHIV/REM on light backgrounds): word templates cut from exact-read cells
  (`live/read_names.py`, `live/glyphs_names/`, game font only), NCC, take >= 0.85 with margin >= 0.10 (set before
  testing). Cross-check: templates from m1 read m2: 269 right, 0 wrong, 1 unread ("KILL" banner over the name), and
  all 270 cells of heroes without a template stayed unread. Templates from m2 read m1: 150 right, 0 wrong, 150 unknown
  heroes unread. Shipped templates use both matches: 18 of 45 heroes have one; the other 27 rely on exact OCR.
- Portrait guess kept only as a guess (method program:icon(portrait)).

## Covered cells (problem 1)
- Looked at the four bad frames: ability tooltips (Shining Wonder, Light Eater, Dazzling Trick), an item tooltip
  (Rapid Recharge) and the death panel. Flat-colour detection of the tooltip body failed (body has text and a
  texture; dark world matches). Panel-end break per column works for clean columns but a tooltip over the panel
  bottom hides it.
- What works: straight horizontal edges >= 280 px long below the first item row. Board panels are 108 px wide with
  world gaps and blurred insides, so the board itself never makes one; the bottom-centre HUD bar is excluded by
  position. Per column: an edge over its x range -> `incomplete`, `overlay_y`. Over both matches: 26 of 27 columns
  with hidden items flagged, 29 of 813 complete columns flagged (cost: a needless "may be missing" note).
- Panel end (`list_end`: seen / covered / not_seen) kept as extra information; a 'seen' end next to an overlay edge is
  downgraded (two tooltip-top edges fell exactly on a row boundary in tab_124439_028).

## Dead (dimmed) columns (problem 2)
- `read_scoreboard.dimmed`: portrait median saturation <= 0.08 and >= 80 strong red pixels. Against the record's
  death intervals: m1 46 of 56 dead flagged, 0 of 232 alive flagged; m2 92 of 95 dead, 0 of 430 alive.
- With exact-only names, dimming no longer causes wrong heroes; the portrait guess is never settled into the roster.

## Per-match memory
- `live/match_state.py`: state file beside the readings, rewritten after each frame. Same match unless captures
  are > 1 h apart, the clock goes back from > 5:00 to < 3:00, three settled slots are contradicted by exact reads,
  or a different match id comes with the clock going back. Roster slot settled by the first exact name read in an
  undimmed column (name template: two frames agreeing). Match id settled when two frames agree. K/D/A never goes
  down (a lower read is set aside unless the next frame reads it again); souls not below half within 2 min; items
  kept until seen gone on a fully seen list, upgraded into a read item, or the list is not shorter. Carried values
  live in `carried` / `carried_clock` / `carried_from`, never in `value` (except the settled hero, with
  `frame_value` kept).
- Wired into `coach_live.py` (state at readings/match_state.json) and `state_read.py` (`apply_memory`: carried
  values are used and each one flagged "carried from mm:ss").

## Problem 7 (wrong / missing on clean frames)
- The "item the player never bought" in tab_204701_060 (match_facts) is a '?hidden' cell: a white HUD bar across the
  bottom of Holliday's row-5 cell passed the '?' glyph test. It was the only '?' in both normal matches. The '?' test
  now requires the bright pixels to sit on the glyph; the cell becomes an unmatched item cell (not shown).
- tab_204153_056 Victor: Superior Cooldown hidden under a translucent purple panel at the right edge; the overlay
  search stopped at x 2700, now 3000, which flags it.
- m1 tab_124057_022 Bebop: 2 items under a tooltip; flagged by the overlay edges.

## Match id settling
- 133174332 appeared in two m1 frames (stable misread). Settling now needs >= 2 frames and at least twice the votes
  of any other string; re-settles only on more than twice the votes.

## Final scores (readings data/scratch/reader/a2_m*, memory replays a2_m*_mem)
- m1 single frame: items confident wrong 0; missing 24, all on columns flagged incomplete (before: 24 silent);
  low-conf 3 right / 4 wrong (before 36 / 2). K/D/A wrong 0, unread 9 (before 8 / 44). Hero from text/template
  wrong 0, portrait guesses 4 (1 wrong; before 3 wrong, 18 portrait-only). Match id wrong 2, unread 5 (before 4 / 5).
  Souls 279 right, 0 wrong, 9 unread (unchanged).
- m2 single frame: items confident wrong 0; missing 140, all flagged (before 140 silent); low-conf 12 / 3 (before
  114 / 4). K/D/A wrong 0, unread 9 (before 15 / 87). Hero text/template wrong 0, portrait guesses 2 (before 12
  wrong). Match id wrong 1, unread 17 (before 5 / 14). Souls 505 / 0 / 11 (unchanged).
- With memory: hero 0 wrong / 0 unread both; match id m1 0 wrong 1 unread (first frame), m2 0 / 0; items carried
  m1 16 right 3 out of date, still missing 9; m2 126 right 7 out of date, still missing 14; K/D/A every unread cell
  carried (m1 4 still right, 5 out of date; m2 3 / 6), labelled with the clock read.
- Roster: all 12 slots settled by exact name reads in the first board frame of each match (m1 right5 Haze one frame
  later); no slot needed the vote fallback.
- Regressions: coach_live dry-run replay works; state_read renders carried values with "carried from mm:ss".
  eval.test_coach_tools: 1 failure in the lookup tool's error wording (ontology/structured/query.py, changed by
  another job in this working tree; not touched here).
