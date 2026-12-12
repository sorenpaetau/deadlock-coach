# 2026-12-12 normal-mode (6v6) match reading

Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe`. Scratch crops and throwaway scripts in
the session scratchpad (`...\scratchpad\nm\`), not in the repo. Frames were never moved or deleted.

1. Read AGENTS.md ("v1 approach", "Live match data"), `live/NOTES.md`, `logs/2026-12-12_scoreboard_reading.md`,
   `live/read_scoreboard.py`, `live/capture_tab.ps1` (not touched).
2. Listed `data/screens`: 68 full-size frames at start (31 tab, 35 shop... ending `tab_125503_053`); later the
   coordinator said capture had stopped, final set 33 tab + 35 shop ending `tab_130015_062`.
3. Contact sheets of all tab and shop frames (430x180 thumbnails). Findings: `tab_122654_034..039` and
   `tab_122714_001/002` are the lobby ("GAME STARTING"; the counter restarted at 001, so file order != time
   order); everything after is one normal 6v6 match. Shop frames: beige shop panel on ~2/3 of them.
4. Cropped `tab_123332_010` whole screen at 0.5x, then `tab_125333_047` board halves at 1.3x, the item area at
   0.8x, the header at 2x, the damage panel and HUD at 1x. Local player: Celeste (third-person model; later the
   shop shows a Celeste build). Board: 6 columns per team, 2-wide item grid up to 6 rows.
5. Measured edges with a brightness-gradient profile: first item cell x = 899 (left) and 1875 (right), pitch 117,
   cells 36, rows 46 apart starting y 456 on 047 (= Street Brawl's 445 + the known 11 px dead/spectating shift).
6. `pip install winrt-runtime winrt-Windows.Media.Ocr winrt-Windows.Graphics.Imaging winrt-Windows.Storage.Streams
   winrt-Windows.Foundation winrt-Windows.Foundation.Collections winrt-Windows.Globalization` (Windows OCR from
   Python; no system install). First test on the 047 damage panel: all names and amounts read, hit counts not.
7. Shop crop of `shop_124649_033` at 0.6x and OCR at 1.5x: build title, section headers and nearly every tile name
   come out as text; "OWNED" on some tiles. Match id visible bottom right ("MATCH: 153174882").
8. Whole-board OCR at 2x: names and hero names fine, most K/D/A and souls numbers missing. Per-field crops with
   plain / inverted / binarised variants at 2-4x: K/D/A still mostly empty. Decided: glyph templates for the
   numeric per-player fields.
9. Measured header colours on all frames: normal-mode header has solid blue (78,118,196) and orange (211,135,13)
   boxes; Street Brawl frames brown. Added `LAYOUTS`, `detect_layout`, `set_layout`, `--layout` to
   `live/read_scoreboard.py`. Street Brawl frame 018 still reads as before.
10. Ran the reader on 047 + verification sheet (crop | matched reference): 108/108 items agree with eye; 11/12
    portrait heroes (Paige read as Kelvin). Ran on all 33 tab frames; board dy is 0-1 alive, 11-12 dead.
11. Sheets for 010 (32/32) and 062: Paige's list cut after Guardian Ward (score 0.543 < 0.55 cut, then the
    contiguity rule ended the list). Lowered the cut to 0.50; re-checked Paige's column: 10/10. 062 total 128/128.
12. Wrote `live/ocr_win.py` (OCR wrapper) and `live/read_digits.py`. First segmentation (empty-column split) failed
    on touching digits, the heart icon and dark-on-orange souls boxes. Dumped masks for 047; fixed with: box-only
    polarity rule (orange/teal boxes = dark text), dropping blobs cut by the crop edge (souls only), 4-connected
    components + split of too-wide blobs, '.' by size, heart dropped by the gap rule, K/D/A grouped by x.
13. Labelled by eye (files in `live/glyph_labels/`): 047, 062 (harvest), 040 and 022 (held out), 010 (harvest,
    for decimals). Results: held-out 040 36/36, 022 35/36; training frames 010 35/36, 047 34/36, 062 32/35.
    222 glyph templates in `live/glyphs/`.
14. Damage-panel attacker portraits: compared the hero `__sm` icons with a panel crop by eye (same art), then NCC
    match at x ~3012 per row: 6/6 on 047.
15. Wrote `live/read_frame.py` (frame kind, scoreboard + text + HUD + damage panel + shop). Fixes along the way:
    PowerShell `Get-Content`/`Out-File` round-trip turned a '×' into mojibake in the regex (fixed, now edit files
    with Python/Edit only); header boxes don't need dy at this height; short-number OCR goes through several
    preprocessing variants (`ocr_try`); damage-row names OCR'd per row; "+60/0" -> "+6%".
16. HUD: souls figure read with the "$" included gave "41698" / "6600"; crop starts after the "$". The HUD block
    moves (grid top 1208 / 1233 / 1261, depending on extra lines and the open shop); edge-based search failed with
    empty slots, so the grid top is chosen by the best icon match of the first slot. Souls fallback ignores 1-2
    digit results (junk on snowy backgrounds).
17. Full run over 68 frames: ~40 s (0.6 s/frame mean). Summary dump checked by hand: shop/play split matches the
    contact sheet; 028 has a tooltip over the right team (2 items each); clock 23:45 on 053 is really 27:45
    (crop); team souls sometimes gain a digit from the icon.
18. Shop OWNED: OCR finds the word on few tiles. Measured mint-pixel share per tile: whole tile 0.06 vs 0, but
    green tier badges / an UPGRADE banner (crop of 026) gave false positives; restricted to the banner strip:
    owned 0.23-0.24, others <= 0.17 except green art (Counterspell 0.34). Band 0.20-0.30. 013: 5/5; 033: 8/9.
19. Wrote `live/build_timeline.py`: match start from clock readings (12:27:18), per-column hero by majority vote,
    plausibility flags, HUD owner by item overlap, by-eye values from the label files where the program failed.
    Output `data/screens/readings/timeline.md` (68 JSON + timeline).
20. Checked by eye: 053 header (27:45, 150k vs 159k), 061 damage panel (attackers 6/6, amounts 6/6, hit counts 2
    of 4 shown ones right).
21. Appended the normal-mode section to `live/NOTES.md`. No git, nothing fetched except the pip packages above.
