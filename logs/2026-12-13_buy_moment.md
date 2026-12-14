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
