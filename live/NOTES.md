# Reading the Tab scoreboard from a screenshot (experiment, 2026-12-12)

Two sections: Street Brawl (first experiment, frames now in `data/screens/streetbrawl_1215/`) and, at the end,
**Normal mode (6v6)** measured on a full match captured 12:26-13:00 (match id 153174882).

**Street Brawl section: measured on Street Brawl frames only.** All 24 full-size captures (`data/screens/tab_1*.png`, 3440x1440) are
from one Street Brawl match (4v4, rounds, item draft). Geometry, grid size and accuracy below are for that mode.
A normal 6v6 frame (the 534x300 thumbnails `tab_01/02.png` show one) has 12 columns, a different column pitch, a
per-player souls number under the portrait, team souls in the header, and an incoming-damage panel with a
dropdown instead of "(LAST DEATH)". Everything in the geometry table must be re-measured on a normal-mode frame.

## Layout at 3440x1440 (Street Brawl, round 2-3)

x is screen pixels; the board is centred (screen centre x = 1720).

| region | box (x0, y0, x1, y1) | notes |
|---|---|---|
| scoreboard, left team (4 columns) | 1120, 0, 1585, ~600 | amber panels; local player's team here (Wraith = local) |
| header: clock, round, round pips, team kills | 1595, 0, 1850, 170 | "0:07 / ROUND 2 / ●●◆●● / 4 KILLS 9" |
| scoreboard, right team (4 columns) | 1860, 0, 2330, ~600 | blue panels |
| player column p (0..3) of a team | x = X0 + 117p - 15 .. +94 | X0 = 1135 (left), 1875 (right) |
| hero portrait (card art in an oval) | column top, y 0..128 | card image scaled to ~95 px wide, top-left at (cell_x-8, 0) |
| player name / HERO NAME text | y ~170..205 | plain text, very OCR-able |
| K/D/A | y ~222..255 | |
| investment bars (weapon/spirit/vitality) | y ~270..300 | three vertical bars, orange/purple/green |
| max health, bullet resist %, spirit resist % | y ~325..370 | e.g. "♥ 1583  0% 0%" |
| ability upgrade pips + 4 ability icons | y ~385..425 | |
| item cell (row r, col c) | x = X0 + 117p + 46c, y = 445 + 46r (+dy), 36x36 | 2 per row; 3 rows in round 2, 5 rows (9 items) in round 3 |
| incoming damage panel | 2975, 335, 3415, 815 | only when open; here "(LAST DEATH)" while dead |
| local HUD: own items | ~30, 1255, 280, 1420 | larger icons (~56 px), same images |
| local HUD: stats, level ring | 0, 820, 380, 1260 | |
| minimap | ~2890, 860, 3440, 1440 | |

`dy`: the whole board sometimes sits 11-12 px lower (death / round-complete / spectating frames). The reader
searches dy in -6..+20 using the top+bottom+left edges of the first two item rows.

Other resolutions (unverified, no frames available): assuming the UI scales with height and stays centred,
x' = W/2 + (x - 1720) * H/1440, y' = y * H/1440. At 2560x1440 that is just x - 440 (same pixel sizes). At
1920x1080 everything is 0.75x: item cells become 27 px, which roughly halves the detail per icon; expect lower
margins. If the game instead anchors the board differently on 16:9, the constants move. Check with one frame each.

## What the scoreboard shows (and doesn't)

- **Item icon variant: the full-colour shop image** (`__shop.png`), cropped square, with a slot-coloured tier
  badge (roman numeral I-IV) in the top-right triangle. Not the monochrome glyph.
- Overlays on cells: tier badge (top right, every cell); a cyan/blue zig-zag arrow at bottom right plus a
  teal colour cast on the whole icon = **enhanced** item; an "ACTIVE" pill at the bottom for actives.
- Unseen enemy items are drawn as **"?"** tiles (black, or blue with the arrow when the hidden item is enhanced).
  The game hides what you haven't seen; the reader reports these as `hidden`.
- **Grid order is sorted by tier, row-major**, not by purchase time: buying a tier-2 item pushes tier-3 items one
  cell later (Venator: Hunter's Aura moved from r2c1 to r2c2 when Fleetfoot was added). So a cell position is not
  a stable slot id; diff item *sets* between frames, not cells.
- **No per-player souls in Street Brawl.** The number under each portrait is max health. The local HUD also shows
  no soul count in this mode (the "◆ N" at bottom centre is ability points: ability upgrades cost ◆5). Souls need a
  normal-mode frame (thumbnails show "6.3k"-style per-player numbers and team totals 30k vs 37k).
- Useful things we hadn't planned for: K/D/A, max health and bullet/spirit resist per player (enemy durability!),
  the three investment bars (rough weapon/spirit/vitality spend per player), ability upgrade pips, respawn
  timers on dead players' portraits (orange ring with seconds), round number and round pips, team kills, the clock.
  The local HUD shows the vitality stats panel when hovered. The minimap shows objectives and allied positions.

## Method that worked (live/read_scoreboard.py)

1. Fixed geometry (table above), dy search for the board shift.
2. Per cell, classify: `empty` (flat dark, std < 6), `hidden` (the "?" glyph pixels are > 70 brighter than their
   surroundings; glyph mask embedded in the script), else `item`. Enhanced = > 4% cyan pixels in the bottom-right
   quadrant.
3. Item match: all 156 shop images resized to 36x36. Mask out the badge triangle, the bottom-right arrow corner and
   the bottom "ACTIVE" band. Score = 0.5 * NCC(RGB, standardised) + 0.5 * NCC(gradient magnitude), best over the 9
   one-pixel shifts (a 1 px misalignment drops the score from ~0.94 to ~0.70). Badge hue gives the slot
   (orange=weapon, green=vitality, purple=spirit) and candidates of that slot are ranked first.
4. Score < 0.55: `no_reference_or_occluded` (best guess kept). Real items scored 0.62-0.98; background, tooltips
   and empty trailing slots scored <= 0.45.
5. The list is contiguous, so after the first row containing a non-item, later rows are `after_end`.
6. Hero: NCC of the portrait region (x-5..x+85, y 40..120) against every `__card.png` scaled to 90/95/100 px,
   small offset search.

Speed: ~0.44 s per 3440x1440 frame on this PC (most of it the hero search), plus 0.1 s to load references once.

## Results

Reference A = reading by eye from 4x crops, against the labelled reference sheets.

### tab_121633_011 (round 2, clean frame), cell by cell

| player (team) | hero A / B | r1 | r2 | r3 |
|---|---|---|---|---|
| left0 | Wraith / Wraith | Improved Spirit, Titanic Magazine | Weakening Headshot (enh)¹, Alchemical Fire | Rapid Recharge (enh), Tesla Bullets |
| left1 | Sinclair / Sinclair | Monster Rounds, Improved Spirit | Opening Rounds, Superior Cooldown | Rapid Recharge, Superior Duration |
| left2 | Graves / Graves | High-Velocity Rounds, Improved Spirit | Mystic Shot, Toxic Bullets | Stamina Mastery, Superior Cooldown |
| left3 | Rat King / Rat King | Extra Regen (enh), Intensifying Magazine | Battle Vest, Ballistic Enchantment | Escalating Resilience, Armor Piercer |
| right0 | Venator / **Baba** (flagged, margin 0.03) | Sprint Boots (enh), Opening Rounds | Fleetfoot, Hunter's Aura | Spirit Resilience, Bullet Resilience |
| right1 | Vindicta / Vindicta | Extra Health, Opening Rounds | Improved Spirit, Blood Tribute (enh) | Rapid Recharge, Counterspell (enh) |
| right2 | Abrams / Abrams | Melee Lifesteal, Improved Spirit | Melee Charge (enh), Spirit Resilience | Superior Duration, Echo Shard |
| right3 | Paige / Paige | Extended Magazine, Enchanter's Emblem | Suppressor, Fortitude (enh) | Surge of Power, Boundless Spirit |

Items: A and B agree on 48/48 after one correction. ¹ A first read Wraith r2c1 as Spirit Shredder Bullets; B said
Weakening Headshot; a side-by-side at 4x shows B is right (horned head with the red mark, teal-tinted because
enhanced). Enhanced flags: A and B agree on all 8. Heroes 7/8.

### tab_122029_018 (round 3, 9 items each)
72/72 items match the eye check (side-by-side crop vs reference sheet). The 8 trailing cells (r5c2) are
see-through background and come out `no_reference_or_occluded` with scores 0.24-0.45, i.e. correctly not items.
Heroes 7/8 (Venator again).

### All 24 frames
- Clean frames (009-011, 013-019): item reads consistent across frames and with A.
- Frames where an ability tooltip covers the right team (003-005, 012, 020-024): the right team's cells read as
  `empty` / `no_reference_or_occluded`. **Occlusion is not detected as occlusion**: it looks like "no items".
- Faded frames (002, 006, 007; board mid-fade or boon banner): scores drop, some cells go to no_reference.
- Hero portraits: wrong in every frame for Venator; also wrong for dead players with a timer ring over the
  portrait (001, 012) and under tooltips. Low margin flags most of these.
- Street Brawl legendaries (tier 5, not in the 156 references): none were seen in these frames; every visible
  item matched a normal-mode reference at >= 0.62. So "no reference" cells here are all background/occlusion.

**Accuracy estimate for B (taking A as reference):** items on unoccluded cells ~100% (120/120 checked cell by cell,
consistent across ~10 more frames); enhanced flag 8/8; hidden "?" tiles detected in 002/008/017; heroes 7/8
per clean frame (88%). On an arbitrary frame the real failure rate is driven by occlusion, which B does not detect.
Confidence in A: high for distinct icons; A made 1 error in 48 on a teal-tinted enhanced cell, caught by B.

## Text (souls, damage panel) — not built

- Incoming damage panel is very legible at 1x (~20 px text). Read by eye from tab_121533_001 ("INCOMING DAMAGE
  (LAST DEATH)"): Vindicta Gun Damage x16 492; Venator Gun Damage x21 294; Paige Gun Damage x6 279; Venator Melee
  255 (Killing Blow, +19%); Paige Melee 181; Paige Bookwyrm x5 139; Total Damage 2,228. The six rows sum to 1,640,
  so the rest is behind "Show More". Attacker identity is a small portrait (match like heroes); source names and
  numbers need OCR.
- Deterministic option without ML: the game font is fixed, so digits could be read by template-matching glyphs cut
  from these frames (0-9, x, %, comma). Names ("Gun Damage", ability names) are a small closed vocabulary that could
  be matched as whole-word templates. Otherwise an OCR engine (Tesseract via pytesseract, or Windows.Media.Ocr) on
  2x-upscaled crops; the text is clean, high-contrast UI text, should be easy.
- Hero name text under each portrait ("VENATOR") would fix the hero misreads more reliably than portrait matching.

## Open problems

1. **Occlusion**: tooltips, banners ("BOON RECEIVED", "MATCH POINT"), and fades cover cells; B reports them as
   empty. Fix: detect the tooltip panel (big dark rectangle) or require two consecutive frames to agree; keep the
   last good read per player.
2. **Hero portraits**: Venator's scoreboard portrait doesn't match its card image; death-timer rings break others.
   Use the hero-name text (template or OCR) or harvest portrait templates from real frames.
3. **Normal mode untested**: 6 per team, different pitch, more item rows, souls numbers. Need one 6v6 frame.
4. **Street Brawl tier-5 items** have no references; get them from `data/api_assets/items.json` before a frame
   with a legendary appears.
5. Grid is tier-sorted, so diffing must be by item set.
6. The board shifts by ~11 px in some states; the dy search handles it but a wrong dy (off by 1) costs ~0.25 score;
   the 1 px shift search absorbs that.

---

# Normal mode (6v6), measured 2026-12-12 on one full match (12:26-13:00, match id 153174882)

Frames: 33 `tab_*` + 35 `shop_*` at 3440x1440 in `data/screens/`. Owner played **Celeste** (left/blue team).
Classification (program, checked on a contact sheet): 8 lobby frames (`tab_122654..122717`, "GAME STARTING",
no items, column order differs), 25 in-game Tab frames, 22 shop frames (shop really open), 13 `shop_*` frames that
are ordinary play (B closed the shop). No post-match screen was captured: the last frame (`tab_130015_062`,
clock 32:57) is still in game, with the owner's whole team dead (respawn timers 13-71 s).

## Scripts

| script | what |
|---|---|
| `live/read_scoreboard.py` | items + portrait hero; now picks the layout per frame (`--layout` to force) |
| `live/read_digits.py` | souls / K/D/A / max HP per player by glyph templates (`live/glyphs/`, labels in `live/glyph_labels/`) |
| `live/ocr_win.py` | Windows' built-in OCR (`Windows.Media.Ocr`) from Python via the `winrt-*` pip packages |
| `live/read_frame.py` | everything for one frame -> `data/screens/readings/<frame>.json` (~0.6 s/frame avg, ~1.1 s for a Tab frame with damage panel) |
| `live/build_timeline.py` | readings -> `data/screens/readings/timeline.md` with per-field marks [P] [P?] [E] [-] |

Run: `python live/read_frame.py data/icons data/screens/readings data/screens/*_1*.png` then
`python live/build_timeline.py data/screens/readings`. pip extras: `winrt-runtime winrt-Windows.Media.Ocr
winrt-Windows.Graphics.Imaging winrt-Windows.Storage.Streams winrt-Windows.Foundation
winrt-Windows.Foundation.Collections winrt-Windows.Globalization` (small; no system install; uses the en-US OCR
language that ships with Windows).

## Layout at 3440x1440 (normal)

Same cell size (36), item pitch (46), row pitch (46) and player pitch (117) as Street Brawl. Six columns per team:
first item cell x = 899 (left team), 1875 (right team). Item rows start at y = 445 + dy, and dy is 0-1 while
alive and 11-12 while the local player is dead/spectating (same shift as in Street Brawl; the whole board and
header move). Layout detection: the header has a solid blue box (x 1600-1640, y 85-105) and an orange box
(x 1800-1840): both present = normal. Street Brawl's header there is brown. Worked on all 33 + 24 frames.

Text fields, relative to a player's first item cell x, at dy = 0 (add dy):

| field | box (x0, y0, x1, y1) | method that works |
|---|---|---|
| souls box ("20k", "3.8k") | +17, 128, +62, 152 | glyph templates. Box colour: blue (yours), orange (enemy), teal (1-2 players per frame; meaning unclear, not simply the top earner), dimmed when dead |
| player name | -24, 164, +102, 189 | Windows OCR, 274/300 read; one long name never read |
| hero name (caps) | -24, 189, +102, 212 | Windows OCR + fuzzy match to the 44 hero names |
| K / D / A | -14, 232, +94, 259 | glyph templates, grouped by fixed x (K < +23, D < +52) |
| max HP | +12, 322, +92, 349 | glyph templates (heart icon dropped by the gap rule) |
| bullet / spirit resist % | ~ -5, 351, +95, 375 | not read (small coloured digits; by eye fine) |
| header: clock | 1640, 10+dy, 1800, 75+dy | Windows OCR |
| header: team souls | 1580-1715 / 1725-1862, y 60-125 | Windows OCR, several preprocessing variants |
| header: kills | 1590, 180+dy, 1850, 240+dy | Windows OCR; often covered by an objective progress bar |
| incoming damage panel | 2940, 300, 3440, 900 | Windows OCR (text), hero `__sm` icons for attacker portraits at x ~3012 |
| HUD souls in hand / level / items | bottom left, grid top at y 1208/1233/1261 | Windows OCR / icon matcher on 72 px slots |
| match id ("MATCH: 153174882") | 3200, 1395, 3440, 1420 | Windows OCR, 57/68 frames |

## Item grid in normal mode

- **Agreement with eye: 268/268 cells** on three clean frames (tab_123332_010: 32, tab_125333_047: 108,
  tab_130015_062: 128), checked with side-by-side sheets (crop | matched reference). Scores 0.54-0.98.
  One change was needed: Guardian Ward (pale art + ACTIVE pill) scores 0.54-0.56, under the old 0.55 cut, and
  the "contiguous list" rule then threw away the rest of Paige's column. Cut lowered to 0.50 (background cells
  scored <= 0.45 in both modes).
- The grid is 2 wide; up to **6 rows = 12 items** seen (Drifter, Rem, Rat King, Haze at 32 min). The panel grows
  with the item count. **No flex-slot marker on the scoreboard**: it is just a longer list. Flex slots are visible
  only in the local HUD: 12 slots (2x6), locked ones show a padlock (3 padlocked slots in both frames checked, 4:06 and 27:45).
- No "?" tiles: in this match every enemy item was visible on the scoreboard from the start (Street Brawl hid
  unseen enemy items). Not sure whether that is a mode difference or because they had been seen.
- Order is tier-sorted, as before (items move when a cheaper item is bought). Sold/upgraded items disappear
  (Mystic Expansion -> Greater Expansion for Celeste).
- Failure seen: a hover tooltip over the right team (tab_124439_028) cut every enemy list to 2 items. The
  timeline builder flags "list shrank by 2+" as [P?] and keeps the previous list.
- Hero portraits alone: right on 238/300 player-frames; OCR of the hero-name text fixes this (297/300 agree with
  the per-column majority; the 3 misses are frames where the name text is covered).

## Numbers by glyph templates (read_digits.py)

Windows OCR is good on words and big numbers but returns nothing for most small isolated numbers on the board
(K/D/A: 2 of 12 read in a test). So the numeric fields use templates cut from frames read by eye: 222 glyph
images from 3 labelled frames (047, 062, 010). Segmentation: threshold the min RGB channel (white text) or
inverted luminance (dark text on the orange/teal souls boxes), 4-connected components, merge overlaps, split
too-wide blobs at the thinnest column, small blob on the baseline = '.'. Reads with a worst-glyph score < 0.5
are rejected (reported as unreadable).

Accuracy against eye, per field (souls, K/D/A, max HP; 36 per frame):
- held-out frames (never harvested): tab_124842_040 **36/36**, tab_124057_022 **35/36** (the miss was rejected,
  not wrong).
- training frames: 010 35/36, 047 34/36, 062 32/35 (misses on K/D/A over a bright green effect; one 28k read as
  29k on a dimmed dead player's box).
- whole match: souls read on 291/300 player-frames, K/D/A 256/300, max HP 300/300. The timeline flags K/D/A that
  decrease or exceed 40 (one "6/61/12").

## Other text by Windows OCR, against eye

- Clock: 25/25 read, 24 right; 1 misread (27:45 -> 23:45), caught by comparing with capture time (match 0:00 was
  12:27:18 local).
- Team souls: 44/50 read; 3 of those are wrong (an icon read as an extra digit: 159k -> "1.0k", 151k -> "1511k",
  232k -> "2321k"), caught by comparing with the sum of the players' souls.
- Kills: 18/25; unreadable when the objective bar covers them.
- HUD souls in hand: 56/60 frames. Fails on bright backgrounds (snow). **When the local player is dead the HUD
  shows the spectated teammate** (souls, level, items, stats): the timeline identifies whose by matching the HUD
  items to a scoreboard column (Holliday in 044-047, Victor in 062).
- Incoming damage panel: present on 15 Tab frames. Attacker portraits 12/12 right on the two panels checked
  (047, 061). Amounts and total 100%. Source names mostly right ("Sti ky Bomb", "Scrap Grena e"; the red
  "Killing Blow" stamp garbles its row's name). Modifier % 5/6 on 061. Hit counts poor: 35/78 rows got one, and
  on 061 two of four were wrong (x12 -> x1, x4 -> x14). The 6 rows never add up to the total: "Show More" hides
  the rest. Title is "(LAST DEATH)" with the dead player's portrait (Celeste on 047/061).

## Shop frames

Shop detected by a flat beige patch (88,77,63) in the empty part of the panel: 22 of 35 `shop_*` frames.
What the shop shows (all frames were on the owner's loaded build page): build title ("Paystar Daggers Protest Build
DAGGERS AMP REVERB!!"), section headers with the author's notes ("The lane", "Break in case of good lane",
"Lane counterbuys OPTIONAL", "Midgame counterbuys OPTIONAL", "Surprise!!...", "For when it's working...",
"It's just so funny"), ~36 item tiles with names under them, an **OWNED** banner on bought tiles, an
**UPGRADE** banner on a tile whose component you own, red-tinted tiles = can't afford now (by eye: tier I tiles stay
normal at 944 souls, the rest are red), tier badges. **No prices on build tiles** (only in hover tooltips, e.g.
"Tankbuster"). Souls in hand stay visible in the HUD. Left edge: category tabs (builds star, thumbs, grid,
weapon, spirit, vitality); "Quick Buy 0 ITEMS" top left; "Build Browser (R)".

Reading the build: **OCR of the names under the tiles works** (25-37 items per frame, fuzzy-matched to the 156
item names, cut 0.8). The icon matcher was not needed. OWNED: OCR finds the word on only some tiles, so a colour
test (share of mint pixels in the banner strip, 0.20-0.30) was added; on shop_123424_013 it gives exactly the 5
owned tiles (eye), on shop_124649_033 8 of 9 (Extra Regen hidden by a "Spotted" popup). Popups and hover
tooltips hide tiles. Affordability (red tint) is noted by eye only.

## Other things on screen worth using

- **Match id** bottom right on every frame: lets a post-match pull from deadlock-api start without guessing.
- Per player: level (number in the circle under the portrait), respawn timer (big red number over a greyed
  portrait), max HP, bullet/spirit resist, investment bars, ability upgrade pips, kill-streak banners.
- Header: an objective progress bar ("0% ... 36%") that covers the kills, and a small timer under an icon
  ("3:50" on 062; probably the next objective spawn, unverified).
- HUD: "N TO NEXT" (souls to next level) and "N HAUNTED SOULS" lines under the souls figure; stat panel
  (weapon %, spirit, HP); flex-slot padlocks.
- Minimap bottom right with objectives (not read).

## Biggest problems (normal mode)

1. Occlusion is not detected directly: tooltips, popups, kill-streak banners, the objective bar. Handled only by
   plausibility rules in the timeline (shrinking item lists, decreasing K/D/A, team souls vs sum, clock vs time).
2. Short numbers by OCR are flaky (team souls, kills, damage hit counts); the glyph-template approach works but
   needs templates per font/size (only done for the three per-player fields).
3. The HUD is not "you" while you are dead (spectating), and nothing on the board says which column is you; the
   local hero is given by hand (`--local-hero Celeste`).
4. Geometry is fixed for 3440x1440 (other resolutions untested); the HUD item grid takes one of three y positions.

## State read from one reading (`live/state_read.py`, 2026-12-12)

`python live/state_read.py READING.json --hero Celeste [--prev EARLIER.json] [--json]` turns ONE Tab reading
into a ~35-line text block for a model prompt: facts and arithmetic, no advice. Sections: clock, kills, team
souls and the gap (ahead/behind at >= 5% of enemy souls); all 12 players by souls with K/D/A (fed/poor = 25%
above/below the lobby median); per enemy the visible item spend by slot, a lean label (a slot >= 50% of spend),
the investment step reached per slot and the items by slot; enemy team spend by slot; enemy item effects
looked up by name in the `ontology/mechanics/` tables (anti-heal, heal/lifesteal, resist shred, CC, slow,
immunity/cleanse); the local player's spend, souls to the next investment step per slot, max HP / resists / EHP
from `calc/deadlock_calc.py`, and which items the mechanics pages list as answers to those effects that the
player owns; then every reader flag. Thresholds are in `--help` and in the output lines that use them.

Rules it follows: a missing value prints "not read". A team-souls header more than 20% from its players' sum
is dropped; if one side's header is dropped, both sides use player sums (only when all 6 were read). Hero names
come from the name text; if that was not read, from the same column in `--prev`, else the portrait guess with
"?". With `--prev`: change in the gap, clock vs capture time (> 45 s apart = a clock is misread, use capture
time), K/D/A or souls going down, item lists 2+ shorter (covered cells). No souls/min rate under 60 s, because
team totals are shown to the nearest 1k.

Run over the 25 in-game Tab readings of the 6v6 match (chained `--prev`): `data/screens/readings/state_reads.md`.
Hand-checked three (19:18, 24:37, 32:57) against the JSON and against item costs from
`data/api_assets/items.json` (a different source from the game-file dump the script uses): every enemy's spend
by slot, the team totals, Celeste's spend, the median and the gap matched. The read says the left team was within 5%
from 6:14 to 17:22 (one 15:47 frame at -6.9%, from player sums because a header was misread), then behind:
-10k at 19:18, -18k at 24:37, -11k around 26:50, -55k at 32:57.

What to trust: item spend and lean (item reads were 268/268 on checked frames; every item name had a cost),
investment steps (pure arithmetic), the gap when it comes from the header or full player sums. Shakier: K/D/A
(1-7 players per frame unread, some decrease between frames); single-player souls (a 0.46-score "15k" style
read is rejected about once per frame, which then blocks the player-sum fallback); the clock (one 27:45 read
as 23:45, caught); team-souls headers (4 wild values, caught); hero names when the text is covered. The
calculator's max HP matched the scoreboard exactly at 19:18 and 24:37 but was off by +20 to +70 in other
frames (boons are estimated from souls rounded to 1k, and at 0:13 the 600 starting souls had given no boon
yet). Not measured: enemy items the game hides ("?" cells, none in this match), sold items (spend counts only
what is visible), and whether an effect on the pages actually applies in a given fight.

## State read v2 (2026-12-12)

Added after the first snapshot-coach test (`logs/2026-12-12_state_read_v2.md`). Run:
`python live/state_read.py READING.json --hero Celeste --history data/screens/readings` (`--prev` may also be
repeated). `--history` takes every in-game Tab reading of the same match captured earlier; match ids within 2
character edits count as the same match (the OCR gave 133174332, 53174882 and 15317488 for 153174882), and a
reading with no id takes the id of the one captured before it. 33-44 lines per read on this match.

- **Incoming damage.** From the reading's death panel, else the most recent earlier one (labelled "from an
  earlier snapshot" with its clock and how long before it was captured); a panel seen in several frames says
  where it was first seen. Per enemy and per row (source, type, amount, share, resist modifier), and totals
  bullet (gun + bullet-typed abilities) / melee / spirit / type unknown, as shares of the rows read. Source text
  is fuzzy-matched (>= 0.6) to "Gun Damage", "Melee", the attacker's 4 abilities and items; the "Killing Blow"
  stamp is cut off first and reported. Type comes from the damage rows on the ability / item card. Weak spots:
  only 6 rows show (0-44% of the total behind "Show More" here); two attacker portraits on the 19:18 panel
  were not enemies in the match (Kelvin, Wraith / The Doorman, sources "neres Sacrific", "Eter Ghoul II"):
  kept as "attacker unknown" and flagged; cards with two damage types (Rend, Fixation, Exploding Uppercut) give
  "type unknown"; modifiers are missing on about a quarter of rows.
- **Inventory.** Every item of the local player by slot with its tier; the calculator gets all of them.
- **Slots.** Only when the HUD is yours. The flex slots are the HUD cells (0,5), (1,4), (1,5) (seen padlocked
  in four frames; at 32:01 (1,4) held an item). Padlocked = locked, item = unlocked, empty or unreadable =
  undecided, so the line is often a range (9-12): of 11 own-HUD frames the detector found all three padlocks
  in 5, two in 1 (17:22) and none in 5 (6:14, 19:59, 24:37, 26:55, 27:45).
- **Souls in hand vs tier prices** (800 / 1,600 / 3,200 / 6,400 from the shop data), with a flag when it is
  more than souls minus visible spend + 1k. The 6:14 value (46) came from a garbled OCR string but passes.
- **Damage profile** (gun / hybrid / spirit, the "Label" of `ontology/heroes/<hero>.md`) and build lean for all
  12 players.

## Accuracy against the match record, match 1

Checked 2026-12-12 against the deadlock-api record of the same 6v6 match (25 in-game Tab readings, 0:13-32:57;
details in `data/reviews/153174882_screen_vs_record.md`, gitignored).

- **Items:** 2,257 confident reads, **0 wrong (precision 100%)**; recall 97.3% of the 2,320 items the record says
  were owned (98.8% counting low-confidence reads, which were right 36 of 38 times). Misses: pale icons always
  scored low-confidence (Guardian Ward, Healing Rite, Golden Goose Egg), one hover tooltip that hid 22 enemy items
  in one frame, and 3 items bought 0-4 s before the frame. No sold or consumed item was ever shown; no "?" tiles.
- **Souls:** the board number is net worth rounded to the nearest 1k (0.1k under 10k). One second from a record
  sample, 11 of 11 read values equal the record rounded. Elsewhere only interpolation is possible (median ratio
  0.996). HUD souls in hand agreed within about 100-200 with the record's net worth minus net item spend.
- **K/D/A:** read on 86% of cells; kills right 252/254, deaths 248/254 (all errors are glyph swaps such as 3/5,
  5/9, plus one "61"). Assists are only bracketed by the record's samples; none were outside the bracket.
- **Max HP:** usually record + 1; 9 of 12 within 1 HP at a frame 1 s from a sample.
- **Death panels:** killer agrees on 6 of 6 panels (the "Killing Blow" row names the record's killer every time it
  was read); attacker portraits 30/32 rows; amounts equal the record's damage-after-resist where a source can be
  isolated (e.g. 690 vs 690, 819 vs 819, 1,586 vs 1,583). "Show More" hid 26% of the damage (0-44% per panel). The
  period a panel covers is not fixed (one panel reached back more than 2 minutes).
- **Heroes:** name text 297/300 (the 3 misses were covered names), portraits alone 241/300.
- **Clock:** 24/25 right; the wrong one is caught by capture time.

## Reader fixes and per-match memory (2026-12-13)
Details and every measurement: `logs/2026-12-13_reader_fixes.md`. Scorer: `live/score_reader.py RECORD READINGS
--hero H [--memory]` (items, K/D/A, hero, match id, souls per frame against the record).
- **K/D/A** `read_kda.py`: kills are bold, deaths/assists thin and dimmer; separate prototypes per weight
  (`glyphs_kda/`), segmentation that keeps thin strokes together. Unread only when a banner or a dark world object
  covers the row.
- **Hero names** `read_names.py`: exact match only (raw and ink OCR passes), then word templates
  (`glyphs_names/`, 18 heroes so far) for names OCR returns nothing for. The portrait is a guess, never settled.
- **Match id**: four preprocessings, two must agree; misreads are stable per frame, so the memory settles the id
  only when two frames agree.
- **Active items** are drawn round with an ACTIVE pill: compared inside a disc above the pill.
- **Covered cells**: long straight horizontal edges (tooltip, death panel) over a column set `items.incomplete`
  and `overlay_y`; `list_end` says whether the panel's bottom was seen right after the last read row.
- **Dead columns**: `dimmed` (grey portrait + red respawn number), no false positives on both matches.
- **Memory** `match_state.py`: state file beside the readings (coach: `<readings>/match_state.json`). Settles the
  roster and match id, carries items/K/D/A/souls from the last good read when this frame cannot see them, marked
  with the clock they were read at. `state_read.py` uses carried values and flags each one.
