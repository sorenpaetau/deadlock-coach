# 2026-12-12 scoreboard reading experiment

Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe`. Scratch crops in the session temp dir
(`...\scratchpad\` and `...\scratchpad\sb\`), not in the repo.

1. Read AGENTS.md ("v1 approach: naive first", "Live match data") and `logs/2026-12-12_icons.md`.
2. Listed `data\screens`: 11 full-size `tab_1*.png` at start (3440x1440 RGBA), more appeared while working (24 by
   the end, last `tab_122257_024.png`). Plus thumbnails `tab_01/02.png` (534x300, normal 6v6 mode).
3. `python -m pip install pillow numpy` (pillow 13.0.0, numpy 2.5.5).
4. Made half-size previews of every capture and a contact sheet of the top-centre region (x 1100-2340, y 0-620).
   Finding: all captures are one **Street Brawl** match, 4v4, round 2 then round 3. Same players throughout:
   left Wraith (local), Sinclair, Graves, Rat King; right Venator, Vindicta, Abrams, Paige. Owner later confirmed
   Street Brawl via coordinator.
5. Cropped `tab_121633_011` scoreboard halves at 2x (x 1110-1590 and 1850-2330, y 0-600) and the header.
   Read hero names, K/D/A, max health, resists. No per-player souls on this board.
6. Built labelled reference sheets of all 156 `__shop` icons by slot (Weapon 53, Vitality 54, Spirit 49).
   Saw the scoreboard uses the full-colour shop art with a tier badge, not the glyph.
7. Measured the grid from brightness profiles: cells 36x36 at x = 1135/1181 (+117 per player), right team from
   1875; rows y 445/491/537.
8. Made 4x crops of all 48 cells of 011; reading A by eye (table in live/NOTES.md). Marked enhanced (blue arrow,
   teal tint) and ACTIVE cells.
9. Cropped incoming-damage panel of `tab_121533_001` (x 2970-3420, y 330-820) at 1x and 2x: fully legible.
   Rows and total recorded in NOTES. Six rows sum 1,640 vs total 2,228 ("Show More" hides the rest).
10. Cropped local HUD (x 0-700, y 820-1440) and the ability bar: own items in larger icons; no souls figure; "◆ N"
    is ability points.
11. Cropped enemy cells of 002 and 001: unseen enemy items are "?" tiles (black, or blue+arrow if enhanced).
    Compared 001/002/011 grids: order is tier-sorted, row-major; items shift when a lower-tier item is bought.
12. Hero portrait calibration (scratch `sb\calib_hero.py`): card image at width 95, offset (-8, 0) fits Wraith,
    Paige, Graves (NCC 0.50-0.59). Venator best only 0.22 at the search edge: its portrait differs from the card.
    (First run failed: a stray `inspect.py` in the shared scratchpad shadowed the stdlib; moved my scripts to `sb\`.)
13. Wrote `live/read_scoreboard.py` v1 (3 rows, masked RGB+gradient NCC, badge-hue slot, enhanced/hidden/empty
    classification). On 011: 47/48 agree with A; the disagreement (Wraith r2c1) turned out to be an error in A
    (Weakening Headshot, not Spirit Shredder), confirmed with a side-by-side crop. Enhanced flags missed two cells:
    arrow colour is cyan (51,161,170) not pure blue; fixed threshold. Venator read as Baba.
14. Ran on all frames: found round-3 frames with 5 item rows, tooltips covering the right team (003-005, 012,
    020-024), the board shifted ~11 px down in 001 and 013-016, and the "?" detector failing. Changed GRID_ROWS to 5;
    replaced the "?" test with an embedded glyph mask; made dy search use top+bottom+left edges (old metric picked
    dy=18 on 001; new picks 12).
15. Tried a "panel present" test (flat strip above each row): wrong, because the panel is translucent; it cut off
    real rows in 018. Replaced it by the contiguous-fill rule (stop after a row that is not all items/hidden).
16. Found dy off by one on 011 (dy=1 vs 0) dropped every score from ~0.94 to ~0.70. Added a 1 px shift search per
    cell (9 offsets, vectorised over all refs). Scores back to 0.62-0.98.
17. Raised the no-reference threshold from 0.45 to 0.55 after a background cell scored 0.454 (Vindicta r5c2, 018).
18. Built a side-by-side verification sheet for 018 (crop | matched reference | name | score): 72/72 correct, 8
    trailing background cells correctly below threshold.
19. Full run over 24 frames: 10.8 s wall including Python start; 0.44 s mean per frame. Per-frame state counts in
    NOTES. No tier-5 legendary seen, so no extra downloads were made.
20. Wrote `live/NOTES.md`. No existing files modified, no git, nothing fetched except pip packages.
