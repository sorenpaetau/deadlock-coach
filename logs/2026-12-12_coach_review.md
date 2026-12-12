# 2026-12-12 coach review of match 153174882 (Celeste, normal 6v6, loss)

Job: write `data/reviews/153174882_coach.md` from screen readings only, reasoning from ontology + calculator first,
playbook/stats as a labelled second opinion. No network. No git.

## Step 1. Read the screen timeline
- Opened `data/screens/readings/timeline.md` (962 lines, 68 frames: 8 lobby, 25 in-game Tab, 35 shop/play).
- Extracted the owner's purchase sequence from HUD and Tab item lists (order inferred from first frame an item appears):
  - ~1:34 Extra Regen; ~4:09 Opening Rounds; ~7:04 Mystic Expansion + Mystic Burst; ~8:51 Spirit Lifesteal;
    ~10:32 Spirit Shielding; ~17:18 Healbane + Tankbuster (Mystic Burst gone); ~21:24 Metal Skin;
    ~26:49 Rapid Recharge + Greater Expansion (Mystic Expansion gone); ~30:57 Mystic Reverb;
    by 32:01 Reactive Barrier, Extra Regen gone.
- Shop tiles flag High-Velocity Rounds as OWNED from ~7:06 on, but no HUD or Tab frame ever shows it. First guess was
  a reader error; corrected after reading `out/items.md`: Opening Rounds upgrades from High-Velocity Rounds, so the
  shop marks the consumed component as owned. HVR was bought and upgraded at ~4:09 (1,648 in hand -> both, 1,600).
- 6:14 check: Tab net worth 4.1k vs items 2,400 + 46 in hand. ~1.6k gap, most likely unsecured neutral souls
  (macro.md: neutral souls arrive unsecured). 2,510 in hand at ~7:01 fits that.
- Unspent souls at death: 3,941 at death 2 (~15:45, HUD still Celeste on the death frame); 3,466 at death 4
  (HUD 3,466 at 20:56, spectating at 20:59). Shop was open at ~20:04 with 2,562 and closed without a buy.
- Slots: 9 items by 26:49 (base slots full); 10 items by 31:34, so a flex slot opened at some point (time unknown).
- Unspent souls in hand (owner HUD only, spectated-teammate frames excluded): 1648 @~4:06, 2510 @~7:01,
  2317 @~8:49, 1685 @~10:28, 2226 @13:39, 3941 @15:45-15:54, 2018-2645 @19:11-20:10, 3466 @20:56-21:02,
  2315 @23:15, 3916 @24:37, 4334 @~27:45, 6303 @~29:00, 7339 @~29:25.
- Owner deaths by K/D/A: 1 by 13:39, 2 by 15:45, 3 by 19:18, 4 by 20:59, 5 by 23:15, 6 by 26:07, 7 by 32:01, 8 by 32:57.
- Incoming Damage panels found for deaths 1, 3, 4, 6, 7, 8 (6 of 8). Deaths 2 and 5 have no panel.
  Panel at 19:18 has two rows attributed to "Kelvin" and "Wraith"/"The Doorman" (heroes not in the match): OCR
  misreads of the attacker column; their sources ("...Sacrific", "...Ghoul") are not attributable. Left unassigned.
- Damage per enemy summed over the 6 panels (only rows shown; "Show More" rows not visible):
  Bebop 4421 (in 5 of 6 panels), Haze 3761 (3 of 6), Drifter 3331 (2), Warden 2699 (2), Rat King 2052 (2), Rem 988 (3).

## Step 2. Knowledge files opened
- `calc/README.md`; `ontology/heroes/celeste.md`, `haze.md`, `bebop.md`; abilities of `drifter.md`, `rat-king.md`,
  `warden.md`, `rem.md` (grep on ability headers, T1-T3 lines).
- `ontology/mechanics/removal_and_immunity.md`, `damage_and_stacking.md`, `economy_and_slots.md`,
  `healing_and_antiheal.md`; `macro.md` lines 390-419 (death cost table).
- `out/items.md` in full (lines 1-945).
- Second opinion: `playbook/heroes/celeste.md`, `stats/heroes/celeste.md`, `playbook/counter_buying.md` (grep Haze /
  Suppressor / Bebop, read lines 745-761), grep of `playbook/macro.md` for unspent souls (lines 293-298).

## Step 3. Calculator runs (python 3.13, calc/deadlock_calc.py)
Gotcha found: listing a component and its upgrade (High-Velocity Rounds + Opening Rounds, Mystic Burst + Tankbuster)
double-counts investment. First two runs had HVR listed (weapon 2,400 instead of 1,600; spirit numbers unaffected).
From run 3 on, only the upgraded item is listed. Both investment models in economy_and_slots.md (full price of
upgrade vs difference paid) give the same totals here.

1. `Celeste --souls 4600 --items "Extra Regen" "High-Velocity Rounds" "Opening Rounds" --compare "Mystic Burst"
   "Mystic Expansion" "Extra Spirit" "Extra Charge" "Spirit Lifesteal" "Spirit Shielding"`
   -> SP 16.9. Extra Spirit +17 SP; MB/ME/Extra Charge +7 SP each (800 spirit step); Spirit Lifesteal +8 SP, +148 HP,
   15% spirit lifesteal.
2. Same with MB + ME owned, compare Extra Spirit / Extra Charge -> spirit 1,600 -> 2,400 step: Extra Spirit SP 27.9 ->
   41.9 (+14); Extra Charge +4.
3. `Celeste --souls 7500` + Spirit Lifesteal owned, compare Spirit Shielding / Weapon Shielding / Extra Spirit / Healbane /
   Enchanter's Emblem -> HP 1,326. Shieldings +54 HP (barrier not modelled); Extra Spirit +14 SP; Healbane +7 SP;
   Enchanter's Emblem EHP vs spirit 1,326 -> 1,683.
4. `Celeste --souls 15000 --items "Extra Regen" "Opening Rounds" "Mystic Expansion" "Spirit Lifesteal" "Spirit Shielding"
   "Healbane" "Tankbuster" --compare "Metal Skin" "Bullet Resilience" "Weapon Shielding" "Battle Vest" "Extra Spirit"
   "Extra Charge"` -> spirit spent 4,000 (+19 SP), SP 64.1, HP 2,058. Extra Spirit crosses 4,800: +29 SP (64.1 -> 93.1);
   Extra Charge +19. EHP vs bullet: Metal Skin 2,058 -> 2,465 (passive only); Bullet Resilience -> 3,338;
   Battle Vest -> 2,578.
5. Same base, compare Suppressor / Rusted Barrel -> Suppressor +25 SP (step + own 6), EHP vs bullet 2,237;
   Rusted Barrel +19 SP. Fire-rate effects not modelled.
6. `Haze --souls 19000 --items "Titanic Magazine" "Swift Striker" "Active Reload" "Battle Vest" "Bullet Lifesteal"
   "Surge of Power" "Burst Fire"` -> bullet 16.17, 12.38 shots/s, burst 200 DPS, sustained 150.8 DPS, 1,932 HP,
   18% bullet resist. Fixation not modelled.
7. `Celeste --souls 26000` with the 29:00 items minus Extra Regen, compare Bullet Resilience / Plated Armor / Mystic
   Reverb / Leech / Spiritual Overflow / Witchmail / Spirit Resilience / Extra Spirit / Reactive Barrier -> HP 2,476,
   12% bullet, 10% spirit resist, SP 103.7. Bullet Resilience EHP vs bullet 2,814 -> 4,441 (+1,627); Plated Armor only
   +220 (deflect not modelled); Mystic Reverb +14 SP, spirit lifesteal 15 -> 23%; Witchmail EHP vs spirit +867;
   Spirit Resilience EHP vs spirit +1,281; Leech +154 HP, lifesteal 30/30.

## Step 4. Damage panel tally
Script in scratchpad (`dmg.py`) summing the six panels' visible rows. Shown 17,948 of 24,152 total.
By enemy: Bebop 4,421 (25%, deaths 1,3,6,7,8), Haze 3,761 (21%, deaths 4,7,8), Drifter 3,331 (19%), Warden 2,699
(15%), Rat King 2,052 (11%), Rem 988 (6%), unattributed 696 (4%).
By type (Scrap Grenade counted as bullet per its text): bullet 8,777 (49%), spirit 6,832 (38%), melee 1,586 (9%).

## Step 5. Moments chosen
- Early: ~7:01 `shop_123419_011` (2,510 in hand) and follow-ups `shop_123422_012`, `shop_123609_017`.
- ~10 min: ~10:28 `shop_123746_019` (1,685) and `shop_123750_020` (Spirit Shielding bought); death panel 13:39 `tab_124057_022`.
- Mid: ~20:04 `shop_124722_035` (2,562, no buy), `shop_124728_036`, `tab_124814_037` (3,466 alive), `tab_124817_038`
  (dead, Haze-only panel), `tab_124842_040` (Metal Skin owned).
- Late: ~29:00-29:25 `shop_125618_054`, `shop_125643_057` (6,303-7,339, 9 items), `shop_125815_059` (Mystic Reverb),
  `tab_125919_061` (Reactive Barrier, Extra Regen sold, death 7 panel), `tab_130015_062` (death 8 panel).
- Haze timeline from every Tab frame: 3.0k at 6:14 (lowest), 3 deaths by 13:39 and none after, 47k and 16/3/8 at 32:57.

## Step 6. Output
Wrote `data/reviews/153174882_coach.md`. Self-check pass afterwards: recounted panels with 3+ attackers (4 of 6, not
5; fixed), rechecked enemy item times against Tab frames, trimmed pings to 40 words, added short item glosses.
Total time for the job: reading the timeline and items was the slow part; calculator runs take ~1 s each.
