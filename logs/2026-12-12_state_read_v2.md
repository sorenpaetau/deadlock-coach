# State read v2 (2026-12-12)

Job: add to `live/state_read.py` what the first snapshot-coach test found missing (death panel, whole
inventory, slots, souls in hand vs tier prices, hero damage profile), rerun on the 25 in-game Tab readings of
match 153174882, hand-check three. Code only, no model. Python:
`C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe`, standard library only.

## What was read first
- `AGENTS.md` (v1 approach), `live/NOTES.md`, `coach/snapshot_prompt.md`, the "What the knowledge layer was
  missing" section of `data/reviews/153174882_snapshots.md`.
- One reading JSON in full (`tab_125333_047.json`) for the `incoming_damage` and `hud.items.slots` shapes.
- A dump of every Tab reading's clock, match id, Celeste item count, HUD slot states and panel rows (one-off
  `python -c` script). Findings: 15 Tab frames carry a panel, 6 distinct deaths (13:39, 19:18, 20:59, 26:07,
  32:01, 32:57); match id misread as 133174332 / 53174882 / 15317488 or missing on 6 frames; the 19:18 panel has
  two attacker portraits that are not in the match (Kelvin score 0.244, Wraith 0.12; at 19:59 the second reads
  as The Doorman).
- `ontology/heroes/README.md` and `haze.md`: the damage-profile label is the line `**Label: <x>**` in each sheet.
- `ontology/mechanics/economy_and_slots.md`: 9 base + 3 flex (one per enemy Walker, the 3rd when all are down);
  tier prices 800 / 1,600 / 3,200 / 6,400. `damage_and_stacking.md` line 12: bullet resist also reduces melee.
- `calc/deadlock_calc.py` `Data` / `info_blocks`: ability and item cards carry prop `Type` = `tech_damage`,
  `bullet_damage`, `melee_damage`. Probe over the panel's abilities showed noise (TechPower typed as
  tech_damage, WeaponPowerDebuff as bullet_damage), so only keys that are damage amounts count (key matches
  `Damage|DPS$|^Dot` and not `Percent|Pct|Power|Threshold|Amp|Gain|Resist|Reduction`). Result: Sticky Bomb,
  Hyper Beam, Pillow Toss, Last Stand, Alchemical Flask, Mystic Burst, Spirit Snatch = spirit; Scrap Grenade =
  bullet; Grapple Arm = melee; Rend, Fixation, Exploding Uppercut = two types -> "type unknown".

## Changes to `live/state_read.py`
- `--prev` repeatable; `--history DIR` (same match id within 2 edits; missing id carried from the reading
  captured before). Latest earlier reading drives "since" and the plausibility checks.
- Incoming damage section: by enemy, per row (source, type, amount, share of rows read, resist modifier,
  killing-blow stamp), bullet / melee / spirit / type-unknown totals, part behind "Show More". If no panel:
  the most recent earlier one, labelled "from an earlier snapshot" with clock and capture-time distance. A
  repeated panel says where it was first seen. Attackers not on the enemy team and unmatched sources are
  flagged.
- Items line: every local item by slot with tier; unseen / unmatched / low-confidence counted; calculator gets
  all of them (it already did; the line now says so).
- Slots line: HUD flex cells (0,5), (1,4), (1,5): padlock = locked, item = unlocked, else undecided -> range.
  First version counted padlocks anywhere on the grid; it gave "11-12 available" at 6:14 and "0 padlocks" at
  19:59, so it was narrowed to the flex cells.
- Souls in hand vs tier prices (prices taken from the shop data), plus an implausibility flag when souls in hand
  exceed souls minus visible spend + 1k.
- `[profile; lean]` for all 12 players in the ranking, `[profile hero]` on each enemy build line and on "You".
- Small fix: a rounded souls/min of 0 printed "~-0"; now "~0 souls/min to the nearest 100".

## Run
Driver (scratchpad, not in the repo) runs every `kind == "tab"` reading in capture order:
`state_read.py <file> --hero Celeste --history data/screens/readings`, writes
`data/screens/readings/state_reads.md`. 25 reads in about 3 s total. Line counts: 33 (0:13), 36 (6:14), 37-44
for the rest; max 44.

## Hand-checks against the JSON
1. **13:39, `tab_124057_022` (panel in this snapshot).** Rows 721 + 191 + 97 + 74 + 57 + 13 = 1,153 = panel
   total, so 0 behind "Show More": matches. All attackers Bebop: matches. Spirit 721 + 191 + 74 = 986 = 86%,
   melee 57 (Grapple Arm), unknown 97 (Exploding Uppercut), gun 13: matches. Celeste's 6 items match the JSON;
   spend 7,200 = W 1,600 / V 4,000 / S 1,600 matches. HUD flex cells all `locked` -> 9 available: matches.
   Souls in hand 2,226: 974 short of 3,200 and 4,174 short of 6,400: matches.
2. **14:41, `tab_124158_023` (borrows a panel).** JSON has no `incoming_damage`; the read shows the 13:39 panel,
   "captured 1:01 before" (12:41:58 - 12:40:57 = 61 s): matches. Souls in hand raw is " || " -> "not read":
   matches. Flex cells locked, locked, locked -> 9 (the `unknown` at (1,2) is a base cell): matches.
3. **6:14, `tab_123332_010` (no panel anywhere earlier).** Neither this nor the 0:13 reading has a panel; the read
   says so. Items Extra Regen + Opening Rounds match. Souls in hand 46 comes from the OCR raw
   "9Slisou1.s | 46": garbled; it passes the plausibility rule (46 < 4,100 - 2,400 + 1,000). Flex cells read
   empty, empty, empty -> "9-12": a range, uninformative here.
Also checked 26:15 (`tab_125333_047`): Drifter 1,586 + 455 + 205 = 2,246; rows 4,543 of 5,842, 1,299 (22%)
hidden; bullet 455 + 297 + 1,432 = 2,184: all match. Damage-profile labels of the 12 heroes match the
`ontology/heroes/README.md` index.

## What is shaky
- Death panel: 6 rows only (0-44% hidden across the 6 deaths); attacker portraits wrong on 2 of 32 distinct
  rows; modifiers missing on 9 of 32 distinct rows; the reading does not record whose death it is (assumed the
  local player's, as NOTES says for 047 / 061).
- Slots: of 11 frames where the HUD is Celeste's, the padlock detector found all three flex padlocks in 5
  (13:39-15:45, 20:56, 23:15), two in 1 (17:22) and none in 5 (6:14, 19:59, 24:37, 26:55, 27:45), so 6 of 11
  slots lines are ranges.
- Souls in hand: one garbled OCR string passed.
- Damage types: three abilities stay "type unknown"; the key filter is a heuristic over card prop types.

## Files changed
`live/state_read.py`, `live/NOTES.md` (new section "State read v2"), `coach/snapshot_prompt.md` (contents of the
read, calculator input, known limits), `data/screens/readings/state_reads.md` (regenerated).
