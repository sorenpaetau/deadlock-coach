# Buy moment: shop reader checked against two records, build order, buy-moment block (2026-12-13)

Job: get the shop screen (loaded build, its order, owned marks, souls in hand, slots) to the coach at a buy
moment. Matches 153174882 (frames `data/screens/shop_*.png`) and 154070738 (`data/screens/match2/shop_*.png`);
local hero Celeste in both. Python: `...\Python313\python.exe -X utf8` (`-I` for scripts reading downloaded data).
Actions and outcomes only. The loaded build's title contains a creator handle, so it is written here as "the
loaded build's title".

## Gap check
- `live/coach_live.py` `process()`: returns early unless `rec["kind"] == "tab"` and a clock was read, and the
  watcher globs only `tab_*.png`. So a shop frame is never read in the live loop, and nothing from
  `read_shop` (title, tiles, owned marks) or the shop-frame HUD reaches the request. Confirmed: the gap is real.
- `read_frame.read_shop` (as of 296f626): OCR of tile names + an OWNED colour test; no order, no category
  headers (only a hard-coded list of match-1 header prefixes in `sections_seen`), no clock.
- Match 1's record carries `hero_build_ids` (account -> build id); Celeste's build is already on disk in
  `data/matches/builds/` (fetched 2026-12-12, current version at that time): categories with name, description,
  width/height, optional flag, and per-item author annotations. Match 2's record has an empty `hero_build_ids`.
- `/v1/builds` (openapi.json) takes `hero_id`, `search_name`, `build_id`, `version`, `only_latest`.

## Shop frames: which ones show the shop
- Contact sheets of all `shop_*.png` (m1 35, m2 34) by eye. The shop panel is always at the same place
  (x 1345-2830); the frames that are not shop are B pressed to close it (ordinary play, death cam).
- Old test (`read_frame.is_shop`, flat beige patch at x 2567-2817, y 1000-1250) missed m2 `shop_205221_071`
  (a Shining Wonder tooltip covers the patch). New `read_shop.shop_state`: the teal title bar (median
  (92,168,184), sd 16, identical on every open frame of both matches; 5 strips, 2 must match), else the beige patch,
  else a uniformly darkened bar = 'dimmed' (m1 `shop_125648_058`: the imbue dialog "choose an ability" over the shop).
- Result: m2 22 shop / 12 play (matches the eye count), m1 23 shop (22 before + the dimmed one) / 12 play.

## What the shop screen gives (by eye, then measured)
- Title bar: the loaded build's title, Quick Buy, Build Browser (R). No game clock anywhere (the panel covers
  the scoreboard header). The HUD bottom left (souls in hand, level, 12 own slots, padlocks) stays visible.
- The build: category boxes flowed left to right, top to bottom; box header = category name (bold), an
  OPTIONAL tag, the author's description (right-hand column or under the name). Tiles flowed left to right, top
  to bottom inside a box: pitch 109 px across, 160 px down; box-to-box gap leaves a remainder of 30-40 px
  against the 109 pitch, which is how boxes are told apart.
- Tile states: normal (can buy), red tint (cannot buy now), greyed with an OWNED stamp; a tick in the top-left
  corner on owned passive items (owned active items show only the stamp); UPGRADE stamp (diagonal, mint) when a
  component is owned. Owned components of a held upgrade are also stamped OWNED (every lane item late in both
  matches, including High-Velocity Rounds and Mystic Burst consumed long before). No prices on tiles.
- Covers: item tooltips (big, the tile under the cursor enlarges), "Sell <item> $n" bubble, "No Nearby Shop"
  (over the first lane tile), the RIFT LOST / objective banner, imbue dialog.

## Shop reader v2 (`live/read_shop.py`, called from `read_frame.read_shop`)
- One Windows OCR pass over the panel (as before). Tile names = lines fuzzy-matching an item name (>= 0.8, one or
  two lines, word height <= 24 px so tooltip titles drop out).
- First try: validate a tile by its tier badge colour vs the item's slot. Failed: badge hue on owned (greyed)
  and red-tinted tiles is all over the place (survey over 1,278 tiles: vitality badges 9-343 deg). Dropped.
- Second try: tile edges at cx-50 / cx+48. Not separating (genuine tiles down to 0). Dropped.
- What works: the lattice. A name is a tile when another name sits in the same row (centre heights within 7 px;
  measured spread <= 3) at a whole number of 109 px pitches (+-10), or one 160 px row above/below, aligned. All
  off-lattice names in both matches were tooltip text ("builds into" Leech / Infuser, Grit), tooltip titles, the
  Sell bubble or a hovered (enlarged) tile. A 1-tile box (the build's "break in case of good lane" category) has
  no mate in one frame: kept as `unconfirmed` for the match memory to settle (same place in two frames).
- Boxes and order: rows by centre height, split at gaps that are not whole pitches, rows stacked 130-190 px apart
  and aligned joined into one box, boxes ordered band by band, left to right. Header = OCR text 128-245 px above
  the first row; description split off by its own left edge; tier numerals ("Ill", "IV") were landing in the
  header strip at -113 px: window moved to -128 and lines with < 3 letters dropped.
- Owned marks. Tried in order:
  1. mint-pixel share in the stamp strip (old method): 83 / 74 false marks on m1 / m2 (green art such as Battle
     Vest and Counterspell, and the diagonal UPGRADE stamp is mint too).
  2. tick by pixel statistics (share of bright pixels, flatness of the square): overlaps with tile art.
  3. NCC templates: the tick (luminance, 26x26) and the OWNED stamp (green minus red, 36x90), harvested from
     tiles the record says are owned. Cross-check: tick template from m1 read m2: owned min..median, not owned
     max 0.449, 0 false at any cut 0.5-0.8, 12 misses (actives have no tick, covered tiles); m2 -> m1: not owned
     max 0.421, 0 false, 14 misses. Stamp m1 -> m2: not owned max 0.465, cut 0.6: 6 misses 0 false; m2 -> m1: max
     0.458, 4 misses 0 false. Shipped: both templates from both matches (`live/glyphs_shop/`, UI glyphs only),
     owned = tick >= 0.65 or stamp >= 0.60.
- HUD souls in hand: two confident wrong reads found on shop frames (',607' for 3,607: a lost leading digit;
  '25718' for about 2,571). The OCR token must now be a properly grouped number (`\d{1,3}([,.;]\d{3})*`), else
  unread. Over all readings 15 raws fail the grouping; the fallback re-read recovers the ones with a clean
  "2,018"-style string.

## Scores against the record (final reader; `live/score_shop.py RECORD <hist>/shop <hist> --hero Celeste --build ...`)
- Game time of a shop frame: capture time minus the median (capture - clock) of the match's Tab frames (m1 44838 s,
  spread -1..0; m2 73081 s, spread 0..+1).
- m1, 23 shop frames: owned marks 643 scored, right 153 owned + 489 not owned, 0 marked-but-not-owned, 1 owned
  but not marked (Extra Regen under a cursor), 4 in flux. HUD items 131 right / 0 wrong / 8 missing (cells left
  "not read"). Souls in hand: 22 read, 21 in the bracket [net worth before - held, net worth after - held], 1
  outside by 172 (15:54; bracket from samples 5 min apart), 1 unread (the ',607' read, now refused). Near a sample:
  -58, 0, +337.
- m2, 21 shop frames (the last frame, 205221_071, was not in the cached set): owned marks 528 scored, right 94 +
  429, 0 false marks, 5 owned but not marked (203017_025 under the "RIFT LOST" banner; 204709_063 under a
  tooltip). HUD items 106 / 0 / 5. Souls 19 read, all 19 in the bracket, 2 unread (one is the old '25718'
  misread, now refused). Near a sample: -132, 0, +1620 (purchases between frame and sample).
- Tolerance honestly: the record's net worth is sampled every 3-5 min; the bracket is wide (often 2,000+), so
  souls are checked tightly only next to a sample (3 frames per match, within 20 s).
- Owned-not-marked is the one wrong kind left: a covered tile reads as not owned. In the block the HUD read
  overrides it (Extra Regen in the HUD -> OWNED; a component of a held item -> "in X").

## Build order against the build file
- m1's record carries the build id (988604). deadlock-api `/v1/builds?build_id=988604&hero_id=81&only_latest=false`
  (1 request, UA deadlock-ontology-hobby/0.1) gave versions 1, 2, 3, 5, 7; version 7 was published before both
  matches started; 5 and 7 have the same categories and items. Saved to data/matches/build_versions/988604.json.
- m2's record has no build id. One search request (`hero_id=81&search_name=<the loaded build's title as read>`)
  returned exactly one build: the same id, version 7. Saved as data/matches/build_versions/search_m2.json.
- Settled screen order vs the file (scratch `order_check.py`, folding frames one by one): on both matches the
  settled list was never out of the file's order; all 7 category names exact from the 2nd-3rd frame on;
  optional flags right (4 optional by box colour or tag); full 37/37 equality from m1 frame 17 (21:02) and m2
  frame 7 (9:36). Before that some tiles were never read clearly (covered).
- Category name vs description: OCR mixes them when a long name wraps. Split by word colour (name (255,239,215),
  description (210-214,197-200,177-180)); "It's just so funny" needed line grouping by word centre.
- Optional: narrow boxes have no OPTIONAL tag; optional boxes are blue-grey: padding blue-minus-red -13..24 vs
  -29..-44 on the others, both matches.

## Memory and block (`live/buy_moment.py`)
- st['shop'] inside readings/match_state.json: build (title votes, tile places with item / header / description
  / optional votes and the last mark with its clock), previous builds, shop moments (own items, enemy item
  snapshot from the Tab read, souls).
- A place counts when read twice, or once if it sits on a settled row at whole pitches. A first version with
  "read once" took in tooltip names (Infuser, Leech) and a hovered tile; "read twice" alone lost tiles early on.
- Build switch: >= 6 lattice tiles and fewer than half at the settled places. Not exercised (both matches keep
  one build); the title alone is not used because tooltips cover it (10 different title strings read in m2).
- Rows: one- and two-line names put the name centre up to 13 px apart; the row tolerance in group_boxes went
  12 -> 20 (rows are 160 apart). Healbane had been split into its own box.
- Clock: first version used the last Tab clock + capture gap; at m1 shop_125643_057 that Tab clock was a
  misread (23:45 for 27:45) and gave 25:25 instead of 29:25. Now the median offset of the last 10 Tab reads.
- Enemy "new since previous moment": a hero with no items read at the previous moment is reported as such, not
  as a dozen new buys.

## Wiring
- `coach_live.py`: shop frames go to `process_shop` (buy request); Tab frames unchanged; the watcher picks up
  both. `--buy-request FRAME --history DIR` prints the full request for one saved shop frame (plain text, or
  JSON with --print-request); it reads and caches every earlier shop frame of that folder in DIR/shop.
- Fresh Tab readings for both matches with the current reader: data/screens/buy_readings/,
  data/screens/match2/buy_readings/ (the older readings folders were made by the pre-fix reader).
- `coach/snapshot_prompt.md`: one paragraph on the buy_moment block and the author notes, one table row.
- Test requests: data/buy_tests/ (gitignored); answers kept apart in data/buy_tests/answers.md.

## Checks
- unittest (match_facts, coach_tools, gameplay_regressions, interactions): 76 tests OK.
- score_reader on fresh Tab readings: m1 items 0 confident wrong, 24 missing all flagged, low-conf 3/4, K/D/A 0
  wrong / 9 unread, souls 279/0/9, match id 2 wrong / 5 unread; m2 items 0 confident wrong, 140 flagged, 12/3,
  K/D/A 0 / 9, souls 505/0/11, match id 1 / 17. Same as the reader-fixes numbers.
- Live dry run (`--replay` tab + shop frames, `--dry-run`, `--print-request`): works; a shop frame takes about
  0.5 s to read and 0.1 s to build the block.

# Round 2 (2026-12-14): the gaps two test coaches found, fixed at the source

## 1. Ability tiers (`live/read_abilities.py`, new; scored by `live/score_abilities.py`, new)
- Screen facts, checked on frames: every scoreboard column has 4 ability icons at x = cell_x + 1 + 26.2 i, with
  3 bars above each (6 px pitch); a green bar (~(85,173,121)) = a tier bought. The board cannot tell a locked
  ability from an unlocked one with no tier. The own upgrade panel (bottom centre of every Tab frame, the
  player's own even while spectating) shows bought / open / affordable pills and a "LOCKED" column. Shop frames
  show no tiers at all. Unspent ability points ("N" by a diamond, ~(1720,1418)): Windows OCR returned nothing on
  4 crops, not read.
- Board bars, iterations: expected icon top at ROW0+dy-28 was wrong (-40); green bars were taken for the icon
  (icon must be grey, ptp < 30): m1 1154 right / 8 wrong / 18 unread, m2 2104 / 32 / 1, all wrong reads too low.
  Added a 3-way bar test (green / clearly darker than the gap row / unsure): 0 wrong but 200 / 259 unread,
  because tinted panels (orange-brown, bar (68,53,39) vs gap (95,75,56), ptp 29) failed an absolute ptp < 25.
  Final rule: empty = bar mean < 0.9 x gap mean and not green. Final: m1 1148 right / 0 wrong / 32 unread / 20
  in flux; m2 2093 / 0 / 44 / 23. Own panel: m1 tiers 83 / 0 / 11, unlocked 83 / 0 / 11; m2 159 / 0 / 14, 159 / 0 / 14.
- Wired into read_frame (Tab frames: per player `ability_tiers`, `rec['ability_panel']`), kept in the memory as
  the highest read per ability (`live/buy_memory.py`), printed with its read time and as a tool argument
  `ability_tiers: [3, 0, 2, 1]` (-1 = not unlocked, null = not read).
- Own tiers in the 8 test requests vs the record at their read time: right where read; at m1 moment 1 no Tab read
  had the panel yet (line says not read). They are as of the last Tab read, which is labelled (e.g. m2 moment 2:
  as of 8:01, LE went to T3 at 10:46 after that).

## 2. Slots
- The shop HUD said 0 locked because the old padlock test (bright blob on a flat cell) missed faint padlocks on
  map backgrounds. Replaced by NCC of the cell's gradient against a padlock template cut from both matches'
  HUDs (`live/glyphs_shop/padlock_gradient.png`, UI glyph). Own-HUD frames: padlocks 0.41-1.0, others <= 0.3,
  PADLOCK_MIN 0.4. No false padlock on either match; Tab-frame HUDs still miss one now and then (a tooltip or an
  orange map streak over the cell).
- Record: enemy Walkers are team_objective_id 5/7/8 of the enemy team (m1: one at 28:09; m2: 13:35 and 30:29).
- Memory: a shop-frame count sets the value directly (43 of 43 shop counts right); a Tab-frame count is the max
  of the last 3 own-HUD reads and never goes up; a read with any flex cell unread is skipped (the first m2 shop
  frames had no grid drawn and read 0). Settled count at every shop moment vs the record: m1 23 / 0, m2 20 / 0.
  A first version (window rule for shop frames too) was late after each Walker: 2 + 1 wrong.
- One line in the block: "Slots: N usable (9 base + k flex open), F filled, X free now; L flex locked".

## 3. Nothing stale passed off as current
- Death panels: one per death in the memory, tied to the death count read with it; the block lists every panel
  (total, killer, top 4 sources with amount and type), says "as of" for the death count, and "You have died
  again since the last panel read (N deaths now); no panel was read for death no. N" when the count rose. With
  no panel: "No death panel read yet: damage sources unknown; enemy builds are the only evidence."
  Panel identity by total failed (7,753 vs 7,737 OCR of the same panel); keyed by death number instead.
- Enemy and teammate item lists: per hero, the last read of a column with no covered cell and no incomplete
  flag, "as of mm:ss, N s before this moment"; never-readable columns say "not readable". "New since the
  previous shop moment" compares two such confident reads only ("no newer readable list" otherwise).
- Own items: a delta only between two fully read HUDs (otherwise "not compared"); Spirit Shielding (owned since
  10:31) came from an unread cell at the earlier moment.

## 4. Shadow Weave on Warden (m1 shop_124312_026)
- Cause: the 15:47 Tab read matched Warden's last cell to Shadow Weave with low confidence; state_read only
  flagged it in "Reading quality" and kept it in the item list, so it reached spend, the item effects and
  `enemy_items_in_play` (match_state already kept low-confidence items out of its memory).
- Fix (general): state_read moves every low-confidence match out of the item list into `unsure` before spend,
  lean, effects and deltas; the block shows it as "unsure (low-confidence icon match, left out)".
- Re-score of the enemy items shown in the 8 new requests (scratch `score_enemy_lists.py`, record inventory at
  each list's read time +-5 s): 254 right, 0 wrong, 0 missing; 1 list not readable (Warden at 4:06, covered);
  unsure: Shadow Weave (wrong, left out), Torment Pulse on Graves (right, left out).

## 5. Gap and clock
- Gap: printed with its range (header totals +-500 each; player sums +-500 per player), the 5% and +-25% calls
  labelled as this reader's conventions, and "the call changes within the range" when it does (m1 moment 3:
  -4.9k, range -10.9k to +1.1k).
- Clock: `state_read.CLOCK_AT` (new, optional) replaces each reading's clock by the memory's median model while
  a buy request is built, so the misread 23:45 is gone everywhere (m1 moment 4 now shows 27:45 for that read).

## 6. What is hurting the player / teammates / imbue
- Running death-panel summary (above); teammate item lines (same confident-read rule). Imbue target: not shown
  on the shop or Tab screen as read; listed under "cannot show".

## 7. Trim
- Buy requests get: the template, the rule sections verbatim (economy: tiers, investment, slots; stacking:
  damage types, stacking rules; healing: global rules, anti-heal; removal: Unstoppable, what gets through), a
  short item index (one line per item, 17k), the opinion section; hero sheets without the own section 4 and
  without the enemy "answers:" tails; fresh part: full items.md entries for the build's unowned items, owned
  items and their upgrades, enemy-held items; author notes only for categories / items not owned.
- Sizes (characters, whole request as printed): round 1 173.9k / 175.7k / 177.7k / 181.0k (m1),
  174.1k / 175.4k / 178.3k / 181.0k (m2); round 2 104.8k / 110.0k / 118.1k / 127.7k (m1), 111.5k / 110.9k /
  123.0k / 130.6k (m2). The Tab state request is a separate path and unchanged.

## 8. One command for a new match
- `python -X utf8 -I live/buy_session.py FRAMES_DIR --hero H [--write all | NAMES...] [--out DIR]`: reads new
  frames into FRAMES_DIR/buy_readings (Tab) and .../shop, folds everything in capture order, lists the shop
  moments (game time, souls in hand, deaths so far), writes one request per chosen frame. Not run on match3.
- Round-2 requests: data/buy_tests/round2/ (same 8 moments, so answers.md unchanged).

## Tools side (coordinator note)
- Block prints `ability_tiers` in the tool shape, the HUD level when read, and the tool arguments `budget` and
  `owned_items` (HUD items plus shop-marked ones); snapshot_prompt names `brief: true` for the calculator at the
  shop. "pays the difference" now cited [record].

## Checks
- unittest: 78 tests OK. score_reader: m1 and m2 identical to round 1. score_shop: m1 identical; m2 now 22 frames
  (the 22nd is now cached), 0 false marks, 5 owned-not-marked, HUD 115/0/7, souls 20/20 in bracket.
- Dry run: `coach_live.py --dry-run --replay` (2 Tab + 1 shop frame of m2) and `--buy-request ... --print-request`
  (JSON parses) work.

# Round 3 (2026-12-14): the unseen match (data/screens/match3, read-only; outputs in data/screens/match3_out/)

## Capture across midnight
- Folder at start: 136 frames (64 shop, 72 tab), names tab/shop_HHMMSS_NNN. NNN (capture sequence) and the file
  write time follow capture order: 001 at 23:32:08 ... 055 at 23:59:49, 056 at 00:00:11 ... Sorting by name puts
  the 00xxxx frames first.
- Fix at the source: read_frame stores `seq` (NNN) and `captured_epoch` (file write time, only when it agrees with
  the name's time of day within 120 s, wrapped). match_state.cap_abs(rd) = epoch if present, else name time;
  used by match_state (new-match gap, capture deltas), state_read (cap_of: earlier readings, deltas), buy_memory
  (clock offsets, game_time takes the reading), buy_moment (latest Tab, clock history), coach_live
  (offline_memory sort; it falls back to name time for the whole folder when any reading lacks the epoch, so old
  and new readings never mix), score_reader / score_shop / score_abilities (sort + clock offsets).
- Removed coach_live's "skip shop frames whose name sorts after the target" filter (name order is wrong across
  midnight); the stop is by capture time.
- Live capture safety: frames written less than 3 s ago are skipped (picked up on the next run); buy_session has
  `--readonly` (refuses readings/out inside FRAMES_DIR).

## Who is the local player
- buy_memory.detect_local: per Tab frame, Jaccard of the own HUD items vs each column's confident items (>= 0.6,
  next column >= 0.3 lower); the own upgrade panel must not contradict that column's board tiers (if it does,
  the player is spectating that teammate, counted as 'against'). Settled after 2 agreeing frames with no vote for
  another hero; panel tiers alone settle only after 3 frames with no HUD vote. `--hero` is an override; the block
  says when the two disagree. Tab readings before settling are folded once the player is known.
- Match 3a: Venator (votes Venator 25, Dynamo 4, Solomon 1; against Shiv 14, Dynamo 6, Bebop 3, Solomon 3: the
  HUD while dead shows the spectated teammate, which is what the coordinator's peek saw: Shiv's/Bebop's items).
  Settled at 4:52 game time. Match 3b: Seven (4 of 4 votes, settled 4:53).
- The coordinator's peek of the own HUD (Boundless Spirit, Echo Shard, Enchanter's Emblem, ...) was Bebop's item
  set: the player was dead and spectating. The tier check rejects it.

## How many matches in the folder
- Two. 3a: seq 001-117, 23:32-00:15 (game 0:25-44:16), match id 154141192, Venator. 3b: seq 118 onward (pregame
  frames from 00:19, Tab from 00:21), match id 154153943, Seven, still being captured while this ran. Split by
  the existing rule (clock back to under 3:00 after over 5:00, roster change); buy_session prints each.
- Match id read: 3a 51 of 62 board frames, all the same value, none conflicting; 3b 10 of 14. The two frames the
  coordinator peeked at (52, 64) are among the 11 unread ones.

## Hero names
- Read by exact OCR text on 709 of 724 cells of 3a, word templates 7, portrait guesses 8 (all in four frames
  half covered by a banner: 071, 072, 107, 112; the guesses there are wrong (Baba, Vindicta, Silver) and labelled
  as guesses; the memory's roster, settled by exact reads, is what the blocks use). 3b: 108 of 108 exact.
- New word images (live/glyphs_names, ink of the name strip cut from exact-text frames, UI font only): Abrams,
  Billy, Mina, Pocket, Seven, Silver, Venator (4-42 strips each). `read_names.py build` into a scratch folder, then
  only the 7 missing heroes copied in; the 18 existing images untouched.

## Broke on this match, fixed at the source
1. Midnight ordering (above).
2. Local player (above). coach_live and buy_session no longer require --hero.
3. Souls in hand, confident wrong reads: '11,663' for 1,663 (the '$' read as a 1, red figure) and '24' for 324
   (lost leading digit). Looking back, m1 had the same fault: '991' for 1,991 on two frames, which score_shop
   counted as inside the (wide) net-worth bracket. read_frame.souls_doubt: (1) ink of the figure starting 12+ px
   left of the OCR word = a digit lost; (2) a second OCR pass on the inverted brightest channel giving a
   different cleanly grouped figure. Either -> value None with 'disputed' and the reason. Over all three matches
   it disputes 10 reads (shop and Tab HUD): m1 46 (for 1,698), 991 x2; m2 269 (lost digit), 1 (for 7,058), 1196
   (second pass 11,196); m3 3498/3408, 999, 11663, 24. No read that agreed with the record was lost on m2
   (souls 20/20 in bracket, unchanged); m1 souls now 20 read / 19 in bracket / 3 unread (was 22/21/1: the two
   removed were the 991s).
4. A Tab frame half covered by a banner lost the names (Venator not on the board) and the buy request for the
   next shop frame failed. buy_moment.latest_tab(hist, t, hero) skips Tab readings without the local hero; the
   live Coach only takes a Tab frame as last_tab when the hero is on it.
5. Build: same layout family as before but a different build: 7 categories (4 optional), 41 tiles, the view is
   scrolled so one header row is cut off on most frames. Settled from 35 open-shop reads.

## Build check against deadlock-api (2 requests, UA deadlock-ontology-hobby/0.1)
- First request was wasted: a bug in my one-off script sent the search without the title. Second: builds search
  by hero_id=65 and the loaded build's title (read on 24 of 35 open-shop frames) -> 80 results, 30 build ids; the
  newest version (220, published 2026-12-12, before the match) of the matching id has 7 categories and 41 items in
  exactly the order the screen settled, 7/7 categories, 41/41 positions. Saved as
  data/matches/build_versions/search_m3a.json; the block's author notes now come from it ("same categories and item
  order as the screen read"). Category 2 has an empty name in the build itself (the block says "name not read";
  true but could say "no name"). OCR reads one header's "/" as "I"; not fixed.

## Record
- `data_tools/fetch_match_record.py MATCH_ID [--out] [--tries 3]` (new, stdlib, polite: Retry-After capped at
  60 s, 404 = not there yet, gives up). 154141192: 404 "Failed to fetch match salts" at about 00:31 and 00:40
  (match ended about 00:16). Scoring commands ready for when it is there:
  python -X utf8 -I data_tools/fetch_match_record.py 154141192
  python -X utf8 -I live/score_reader.py data/matches/154141192.json data/screens/match3_out/readings --hero Venator
  python -X utf8 -I live/score_shop.py data/matches/154141192.json data/screens/match3_out/readings/shop data/screens/match3_out/readings --hero Venator --build data/matches/build_versions/search_m3a.json
  python -X utf8 -I live/score_abilities.py data/matches/154141192.json data/screens/match3 data/screens/match3_out/readings --hero Venator
  (score_shop's --build expects one hero_build object: pick version 220 out of search_m3a.json first.)

## Plausibility on 3a (no record)
- Memory flags: none (no K/D/A going down, no slot contradictions, no roster change mid-match).
- HUD items on open-shop frames: no item flickers out and back; one frame (5:20) read 0 items while owning one.
- Build tiles per open-shop read: 6 to 40 (partial frames while the shop opens or scrolls); settled 41, all
  confirmed by the build file.
- Items gone: Close Quarters into Point Blank (upgrade), Restorative Shot sold (12 of 12 slots filled).
- Souls: the 4 disputed reads above; nothing else out of line between neighbouring frames.

## Test moments (data/buy_tests/match3/, answers.md there, from later screen reads)
- shop_233943_013 8:00 early; shop_234822_035 16:38 7,165 souls; shop_235220_043 20:37 after the first death,
  Tab 2 min old; shop_000200_061 30:16 after death no. 5, Tab 4 s old; shop_000608_079 34:25 7,866 souls;
  shop_001559_117 44:16 Tab 4 min old, slots full. Requests 108-139k characters.

## Checks after round 3
- unittest 78 OK. score_reader m1 and m2 identical to round 2 (items 0 confident wrong; K/D/A 0 wrong; souls
  279/0/9 and 505/0/11). score_abilities identical (m1 1148/0/32, 83/0/11; m2 2093/0/44, 159/0/14) once the file
  time is kept in whole seconds (a first version kept a fraction, which shifted 3 cells into "in flux").
  score_shop m1 owned marks unchanged (0 false), HUD 131/0/8, souls as above; m2 unchanged (HUD 115/0/7, souls
  20/20). Dry runs: m2 replay and --buy-request --print-request work; m3 replay without --hero settles Venator
  from one Tab frame and builds the buy request.

# Round 4 (2026-12-14): match 3a scored against its record, then the buy-test gaps

## Scoring pass (no tuning while scoring)
- Record data/matches/154141192.json (Venator, slot 9). Build file: the version-220 entry pulled out of the search
  file into data/matches/build_versions/478715_v220.json so `score_shop --build` works.
- Baseline = round-3 reader on frames seq <= 117 (data/screens/match3_out/score_3a). New scorer for the rest:
  data/scratch/buy/score_m3a.py (slots vs Walker kills, local-player votes per frame, shop time placement vs record
  purchase bounds, enemy lists and deltas parsed from the six requests, death panels vs record deaths).
- score_reader: items 5,795 right, 15 confident wrong (all in tab_000249_071 and tab_001130_107), K/D/A 0 wrong of
  724, hero text 0 wrong (6 wrong portrait guesses on covered cells), match id 0 wrong, souls 669/0/31.
  Cause of the 15: a tooltip over the team-souls header made the layout test say Street Brawl; columns shifted.
- score_shop: 0 false owned marks, 2 owned-not-marked (shop_235323_044, chat bubble on a fading-in shop),
  HUD items 275/0/1, souls 32 of 35 read, all in bracket.
- score_abilities: board bars 2,694/1 wrong/115 unread (tab_001202_112: green ambient tint read as a T3 bar;
  not fixed), own panel 213/0/15.
- Slots 33 right/0 wrong/1 in flux; shop time placement 33 of 33 inside record purchase bounds; lists in the six
  requests 501 right/0 wrong, deltas 43/0; death panels: killer 3 of 3, attacker rows 12 of 12.
- Local-player votes: 5 wrong (Dynamo x4, Solomon x1), all while dead and spectating; the settle was right.

## Fixes at the source (then m1/m2 re-read: unchanged)
- read_frame: layout recheck (Street Brawl call + exact 6v6 hero name at left 0/1 -> re-read as 6v6). Confident
  wrong items on 3a: 15 -> 0.
- read_frame: `spectating` (OCR of the top-right SPECTATING text); 0 false positives on 3 matches; buy_memory
  ignores the HUD and votes while spectating; detect_local compares tiers only on read positions. Wrong votes 5 -> 0.

## Gap 1: dead at the shop
- The shop screen shows "Respawn in: N" top left (20,20,440,100); Tab frames bottom centre (1500,1050,1940,1140).
  read_frame.read_respawn -> rec['respawn'] {dead, seconds}. Existing readings patched with the same function
  (data/scratch/buy/patch_respawn.py, 19 s for 448 readings).
- Score (data/scratch/buy/score_dead.py, against record death time + duration, +-1 s edges skipped):
  shop frames with the shop open: m1 8/8 dead found, 15/15 alive; m2 8/8, 14/14; m3a 15/15, 20/20. 0 false.
  Including shop frames caught opening/closing: 8 dead frames missed, 0 false. Tab frames: 79 of 80 dead, 0
  false. Seconds read on 18 of 31 dead shop frames, within -1..+2 s of the record (one Tab read off by 7).
- Block: first line "You are dead now (respawn in N s) ... This death has not been read ... at least K+1" when
  the last Tab read was not during the same death (same respawn time +-5 s); otherwise names the death number.

## Gap 2: death-panel rows
- data/scratch/buy/panel_rows.py lists every distinct panel row of the three matches (107) with its match.
  Before: 17 unmatched (4 with an enemy attacker). After: 6 unmatched (2 with an enemy attacker: both rows where
  the stamp covers the whole name, "Killing Blow"). Newly resolved: Storm Cloud (Seven), Ground Strike (Lash),
  Temple Guardian / Guardian / Trooper / Sinner's Sacrifice as non-hero damage (5 rows), Rend and Stalker's Mark
  matched over all enemies (portrait read as Vindicta; the abilities are Drifter's). Previously matched rows: none
  changed. How: cut at "blow" and strip the "killing" remains; a first-word-length prefix only when the stamp cut
  the name and nothing matched; a non-hero list; then all enemies' abilities and items with a 0.1 margin.

## Gap 3-6
- Income: souls in hand change + item cost change between this and an earlier shop read 2.5-8 min back, no sale
  in between. data/scratch/buy/score_income.py vs record net worth: median abs error 10% (m1), 13% (m2), 12% (m3a);
  up to 62% low when the player died in between. 60 s spans were much worse (up to 156%): minimum raised to 150 s.
- Sold: items seen in the own HUD at an earlier fully read shop moment, gone without an upgrade holding them ->
  "sold between a and b"; not offered as the first not-yet-owned item. Moment 6: Restorative Shot sold between
  40:39 and 44:16 (record 40:45).
- Level: HUD + 1 = record level on 20 of 20 frames within 15 s of a record sample (3 matches): a definition
  difference, not a read error (the souls table's row 1 = 0 souls is level 1). Block and tool line give HUD + 1.
- Trim: rule sections 4 pages -> economy + damage types; item index = names grouped by slot/tier/cost; full enemy
  cards only for attackers of the last two panels + the two richest enemies, one line for the rest; the state
  read's own-item list dropped inside a buy request; items_for_this_moment = unowned build items + upgrades of
  owned items. Sizes (moment 2): 119.7k -> 76.3k chars. Six requests: 108-139k -> 67-90k.
- Match 3b record (154153943): HTTP 429, hourly quota of 3 used up; not retried.
- Checks: unittest 79 OK; dry runs m2 (--hero) and m3 (no --hero) replay OK; --buy-request --print-request on an
  m1 dead shop frame parses and starts with the dead line.

# Round 6 (2026-12-14): the soul gaps the match-3 tester flagged, damage tally, shared components, trims

## The two "wrong" soul gaps (16:03 +10k, 18:44 -4k)
- Looked at the frames: tab_235027_042 (18:44) shows 92k vs 96k on screen; every reading of 14:07-18:44 has its
  headers equal to the sum of its six players. The reads are right.
- The tester's truth was a straight line between the record's 15:00 and 20:00 samples. Objectives fell in between:
  our side killed an enemy Walker at 15:59 (3,675 souls, macro.md [file]; the +5k in 18 s to 16:03), the enemy
  killed one of ours at 18:18, we killed two more enemy objectives at 19:52 and 20:18. Lumps, not a line.
- Off-sample check of the board: the local player's board souls vs exact net worth at a shop frame (souls in hand +
  item costs) within 20 s: 25 of 27 pairs within 500, the other 2 within 1k / 2.6k (20 s apart)
  (data/scratch/buy/board_vs_shop.py). Venator 16:03 board 15k vs 14,365 at 16:39 after a death that cost 154
  (record death loss): consistent.
- Gap score (data/scratch/buy/score_gap.py), printed range vs record team net worth: reads within 20 s of a record
  sample 16 of 17 inside (miss 1.85k, 13 s off the sample); interpolated across an objective 23 of 66 inside;
  interpolated with no objective between 8 of 25 inside (kill bounties are lumps too). The interpolated truth is
  not a truth; only the near-sample number measures the reader.
- Added anyway: header and complete player sum must agree within the rounding (500 per figure) or the gap is
  "not reliable on this read" with the last agreed value and its age; a header off by a digit (0.5x-2x of the sum)
  counts as not read; a team total may rise at most 6 x 3,000/min + 8,000 (one objective-sized lump) and fall at
  most 3,000 between reads. On the three scored matches no printed gap is disputed by these bounds. The buy block
  notes a gap change of 3k+ within 90 s as fitting an objective payout (Walker 3,675 [file]).

## Unread deaths in match 3a (16:28, 20:26, 41:23)
- 16:28: shop_234822_035 (16:39) and shop_234853_036 (17:10): respawn timer only; no kill feed line, no recap.
- 20:26: shop_235220_043 (20:37): one kill-feed line top left, but it is a different kill (an enemy Silver on our
  Solomon, 1,316 souls). The player's own death line had expired. No Tab frame during the death.
- 41:23: no frame at all between 40:19 and 44:16.
- The kill feed exists (top left, under the respawn box) and names players by their account name with a
  portrait; reading it would need portrait matching; not built. No frame shows the killer of these three deaths.

## Other changes
- Damage tally over all panels (by type, by enemy, hidden, killing blows, deaths with no panel) in the buy block;
  damage_mix from it in the tool-arguments line.
- "shares component X with Y" on build tiles (Fortitude / Colossus on Extra Health).
- First line "Last scoreboard read N min ago: ..." when the Tab read is over 60 s old.
- Buy request cuts: rules down to Tiers and costs + Investment bonuses; no item name index; state read without
  the souls ranking and the per-enemy item lists; own sheet without section 3; opinion block out by default
  (`--buy-opinion` puts it back; the `opinion` tool and a one-line pointer stay).
- buy_session skips moments it cannot build (local player not known yet) instead of stopping.
- Sizes: match-3a requests 66.9-89.4k -> 48.7-71.7k; m1/m2 round3 71.4-89.7k -> 53.6-71.9k.
- Records 154153943 / 154159841: HTTP 429 (hourly quota) on 4 single tries spread over the round; stopped.
- Checks: dry runs OK; unittest 84 of 85, the failure is test_buy_moment_calls_round5 (coach/tools.py output
  length 1,727 > 1,600), coach/tools.py is being changed by the tools side right now.

# Round 7 (2026-12-14): requests regenerated on the landed tools round
- Code: coach_live.own_items_since: the state read's "You" section (from the older Tab read) drops items gone at
  the shop read without an upgrade from its conditional-effects list and says "Not held any more at this shop
  read" (44:16: Restorative Shot).
- Regenerated: data/buy_tests/match3_round5 (6), match3b_round2 (4), match3c_round2 (4); 47-71k chars. Tool list
  and current hero sheets checked; a calculator call with the 34:25 block's arguments shows the DEBUFF ON SEVEN and
  DENIES lines.
- Records 154153943 / 154159841: one try each, HTTP 429 (hourly quota); stopped.
- unittest: all pass.
