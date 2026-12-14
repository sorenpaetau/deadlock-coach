# 2026-12-13 calc: every item line accounted for, conditional effects, abilities that respond to the build

Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` (`$py`), `-I` when reading data.
Scratch scripts: `C:\Users\Soren\AppData\Local\Temp\claude\s\650127258191\scratchpad\` (not in the repo).

## 1. Read
AGENTS.md, calc/README.md, calc/deadlock_calc.py (862 lines), ontology/mechanics/formulas.md,
damage_and_stacking.md (stacking table), logs/2026-12-13_timers.md (head; the timers agent is still writing,
`ontology/mechanics/timers.md` did not exist at the start).

## 2. Inventory of the item data
- `dump_items.py <out>`: for each of the 156 shop items, every Info block (type, cooldown, charge-up, desc key,
  tooltip text if the block has its own), every Main/Alt prop (key=value/type/usage flag/scale), the `Other`
  block, Enhanced (`Upgrades`) and Corrupted deltas. 1,486 lines. Read all of it.
- `peek_post.py <keys>`: label and postfix from english.json per prop key, to get units (e.g.
  `DotHealthPercent` postfix "% DPS", `BulletsBonusMagicDamage` "%" of base bullet damage,
  `CloseRangeBonusWeaponPower` "%", `BonusAttackRangePercent` = "Weapon Fall-off Range" %).
- `peek_ab.py stats`: ability-card scale types (spirit 235, duration 161, range 50, power_increase 21,
  radius 19, healing 18, cooldown 11, weapon_damage_increase 10, melee 10). A `Scale {Type: duration|range|
  radius|cooldown|charge_cooldown|max_charges, Value 1}` on a card prop marks that the prop responds to that
  kind of item. Card blocks besides Info*: Headers, Other, Move, Duration, Range, Damage, Debuff, Health,
  Cooldown, Cast, Buff.
- Findings while reading:
  - Several items carry stats only in the card's `Other` block (not shown on the tooltip): Improved Spirit
    `BonusHealth 75`, `BonusSprintSpeed 1m`; Refresher `TechResist 14`, `BulletResist 15`; Witchmail
    `CooldownReduction 7`. The old calculator ignored `Other`; whether the game grants them is unknown.
  - Intensifying Magazine has `BaseAttackDamagePercent` with an empty value.
  - Passive-block lines flagged `IntrinsicallyProvidedInAbility` are still conditional (Enchanter's Emblem
    SP above 65% HP, Spellslinger per stack), so that flag does not mean "always on".
  - Several permanent stats sit in Passive blocks (Superior Cooldown 20%, Superior Duration 28%, Greater
    Expansion 30%, Debuff Reducer 25%): the old code reported them as "not modelled".

## 3. Resumed after the PC restart (2026-12-13, evening)
- calc/ was untouched (deadlock_calc.py 861 lines, dated 2026-12-12); `--selfcheck` passes: 45/45 heroes
  0 mismatches, 156/156 items load (19 full / 120 partial / 17 none). Nothing half-written.
- `ontology/mechanics/timers.md` now exists. Rules taken from it: duration x (1 + D), cooldown x (1 - C),
  charge delay x (1 - r), range/radius x (1 + R), debuff resist x (1 - R), order (base + tiers + k x SP) x
  (1 + D) x (1 - R); upgrade Scale = delta added to k; only props with the matching `Scale` marker respond;
  items carry no markers. How several sources stack (all "diminishing" per patch notes) is [unknown] there
  too, so they stay named settings here.

## 4. Build (2026-12-13, after resume)
- Wrote calc/item_models.py: a Ctx per item and phase (1 Spirit Power, 2 stats, 3 damage/heals/barriers), a model
  for 137 items, generic handling for unconditional Innate lines (INNATE / INNATE_NV maps), `nv()` for lines with
  no number. Coverage check in --selfcheck: every card line (Info blocks and Other) is generic, read by a model,
  declared nv, hidden, or an engine key. First run: 2 gaps (Hunter's Aura lazily read a line, Recharging Rush
  never read its threshold); fixed; now 0.
- Rewrote deadlock_calc.py below the Data class: ASSUMPTIONS table (+ --assume, --assumptions), UNSETTLED dict,
  timer settings from timers.md, ability_numbers() (tiers, SP, markers, CDR/duration/range/radius combined as
  1 - prod(1 - x), charges, imbue, debuff resist on enemy timers), compute() with fight numbers, compare with
  low..high ranges and "no number for", --target HERO, --imbue, --item-notes.
- Coordinator message: wiki section 13 settled the combine rule, lifesteal (switched LIFESTEAL_STACKING to
  multiplicative), SP % on total, CDR not on items or charge delay, item durations extended. Applied; tagged [wiki].
- Tooltip checks: first run Bullet Resilience mismatch 0.379 vs 0.35: the check was wrong (the below-50% line was
  averaged in); set hp_below_50=0 in the check. All OK after. 145/145 ability damage lines agree with ability-data.json.
- Found eval/test_gameplay_regressions.py (red team). Fixed on the calc side: upgrade deltas with "Multiply"
  (Baba T3, Apollo T3, Lash T3), Doorman's two "Damage" lines colliding in --compare, Abrams' passive
  BonusMaxHealth, tech_damage lines that are durations / SP grants, selfcheck on missing cards, abilities() kept
  as a wrapper. CalculatorTests 9/9 pass.
- Sign bug found while doing that: item-cards shred and enemy-penalty values are negative; my models negated them
  (shred raised the target's resist). Fixed; Alchemical Fire vs 20%: 11.9% while applied, 17.97% fight average.
- Coordinator: live/state_read.py read R["not_modelled"]. Restored (item -> what has no number); added
  other_scaling to damage rows for data_tools/build_hero_sheets.py. Dry run
  `python live/coach_live.py --hero Celeste --dry-run --replay data/screens/tab_124302_024.png` passes;
  build_hero_sheets.profile_point runs for all 45 heroes (sheets not regenerated).
- Tesla proc rate first used burst fire rate (60 DPS on Haze); switched to sustained (with reloads).
- Charge-up items ignore item CDR [wiki].
- Wrote calc/MODEL_NOTES.md (header + --item-notes output) and rewrote calc/README.md (sandbox tests T1-T7).

## 5. Follow-up: zero-valued markers (after commit 19612ce)
- ability_props now ignores a Scale marker whose Value is 0 [file]. Checked with Superior Cooldown + Superior
  Duration + Greater Expansion at 0 boons: Card Trick cooldown 0.6 unchanged, Lil Helpers cast range unchanged,
  Naptime channel unchanged; Arctic Beam's AbilityDuration 5 -> 6.4 and Scrap Grenade's slow still extend (their
  markers are 1; structured agrees).
- New selfcheck: structured_crosscheck() compares every ability's card fields at T0 and T3 with Superior
  Cooldown, Superior Duration, Greater Expansion and Extra Charge against ontology/structured
  query.ability_numbers (cdr 20, duration 28, range/radius 30, +1 charge, spirit = the calc's SP for it).
  First run (10 boons): 40 differences, mostly my boon scaling (query has no boons) -> run at 0 boons.
  Then: 21 x AbilityCharges, calc 1 vs structured 2 on 1-charge abilities that carry the max_charges marker
  (Lightning Ball T0 has Charges 1 with the marker and a 6 s charge delay). Calc required 2+ charges; changed to
  "has the marker or 2+ charges". Silver's two forms share "Lycan Curse": query by entity id. Result: 360
  ability states, 1,686 fields, 0 differ.
- Tests: eval.test_gameplay_regressions OK (all), ontology.structured.test_interactions OK, coach dry run OK,
  --selfcheck 0 failures.
