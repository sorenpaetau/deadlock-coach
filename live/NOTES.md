# Reading the Tab scoreboard from a screenshot (experiment, 2026-12-12)

**Measured on Street Brawl frames only.** All 24 full-size captures (`data/screens/tab_1*.png`, 3440x1440) are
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
