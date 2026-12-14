# Step 4: calculator and tools on solid footing (2026-12-14)

Spec: `audit/2026-12-14_calculator_and_tools.md`. Written as I go.

## Baseline
- `data/goldens/make.sh pre4` (40.6 s), `compare.sh base pre4`: identical. 91 tests OK, selfcheck 0 failures,
  structured rebuild identical.
- Old tool outputs for the audit's moment (`data/buy_tests/match3_round5/shop_000608_079.txt`, Venator L30 vs Seven
  42,400 souls tiers 3,2,3,3), lengths in characters: calculator brief 2,527; calculator compact 6,949;
  ability_numbers Storm Cloud 2,628; lookup Spellbreaker 2,053; what_answers Seven (shop form) 4,130;
  interaction Spellbreaker/Storm Cloud 1,140.
- Line counts before: calc/deadlock_calc.py 2,805, calc/item_models.py 1,608, calc/record_check.py 395,
  calc/__init__.py 1, coach/tools.py 1,259.

## Upgrade price: one rule
- `game/economy.py`: `held_components(item, held, components_of)` walks the component tree at any depth (a held
  component's own components are not looked at); `price_for(item, held, components_of, cost)` = (souls paid,
  consumed). `calc/deadlock_calc.py` `_candidate` and `calc/record_check.py --upgrades` both call it.
- record_check `--all --upgrades` before and after: identical ("difference: 0 of 672 samples would have spent more
  souls than earned (smallest margin 85)"; list price 114 of 672). No record has a two-deep upgrade bought over a
  held grand-component, so the numbers do not move.

## Record check with the fourth record
- Four records (152801168, 153174882, 154070738, 154141192): 468 samples (counted, no longer a constant).
  Unexplained: Spirit Power 22, weapon % 12, max health 22; the limit is 20, so SP and health fail.
- The 18 new misses (10 SP, 8 health) are all in 154141192. What they share: time. 14 of the 18 are at 35:00 or
  later (that record: 2 of 95 early samples miss, 8 of 48 late ones for SP). No item explains them: the most common
  item among all 22 SP misses is Tankbuster in 9 of 75 samples that hold it; Superior Duration 6 of 28. Sizes are
  mixed in sign (Seven +45.5, Shiv +40.3, Bebop +19.8; Lash -11.1, Solomon -9). No cause found; left failing as a
  known open item (test `test_unexplained_within_limit`).
- Panel numbers are byte-identical to before the default-path change (`record_check --all` table unchanged), so
  the panel-default compute did not move them.

## Panel default, scenario behind a switch
- `compute(..., scenario=None)` (default): every model still runs (it classifies the item's lines), but a line
  whose model reads a fight assumption, or is flagged conditional (Intensifying Magazine's ramp, Cultist
  Sacrifice's buff), or is a phase-3 proc, is listed in `R["conditions"]` with its value while it holds and counted
  in nothing. `A=` or `scenario={...}` turns the fight model on (calc/scenario.py).
- `on={"hp_above_65"}`: the state where a condition holds; lines counted at their full value. Used for an enemy's
  Spirit Power above 65% health.
- Seven at 42,400, tiers 3,2,3,3: SP 187.8 (panel) / 205.0 (Emblem on). Storm Cloud strike 168.9 / 177.5. Max HP
  3,167 (old target line: 3,275 with Cultist's averaged +HP).

## One kernel for ability numbers
- `ontology/structured/numbers.py` (169 lines): card fields, damage type, Spirit Power / weapon / melee scaling
  and the duration / cooldown / range / charge markers, each step returned with its tag. `query.ability_numbers`,
  `calc/deadlock_calc.py` (`val`, `ability_props`, the damage filter) and `build.py` (damage rows, card fields)
  call it. Home on the ontology side: the ontology is the published layer, the calculator one of its users, and
  query already owned the tagged-step form. The calculator's own upgrade-tier loop stays (it carries
  `UPGRADE_SCALE_DELTA`); `test_interactions`' agreement tests are now the smoke test for tiers;
  `structured_crosscheck` left the calculator's selfcheck.
- After: structured rebuild identical (entities, relations, rules, REPORT); selfcheck 0 failures (145/145
  ability damage lines agree).

## Item text from the catalogue
- `game/catalog.py` `Catalog.item_text(key)`: the Description, else `{key}_desc*` / `_active_desc`, else the card's
  `Info` DescKeys. `game/item_text.py`: the per-item entries (formatting moved from `build_corpus.py`).
  `build_corpus.py` writes `out/items.md` from it; `coach/tools.py` (`item_index`, `items_md_entry`, lookup) reads
  it, not the page.
- Compared with the old page parse: 13 items gain a description the page lacked (the DescKey fallback): Blood
  Tribute, Spirit Rend, Crippling Headshot, Frenzy, Fury Trance, Stamina Mastery, Cheat Death, Indomitable,
  Juggernaut, Vampiric Burst, Echo Shard, Mystic Reverb, Vortex Web. Indomitable now reads "The next Stun, Chain,
  Immobilize, Sleep, Silence or Fear is automatically cleansed...". Two of these texts keep the game's unfilled
  `%` placeholder ("below % health"), as the files have them. Intensifying Magazine's stat lost a trailing space.
- Still reading `out/items.md` and not mine to edit: `coach/prompt.py` (`--items full`) and
  `live/fetch_icons.py` (item names). Both still work; the page is regenerated.

## Tools (coach/tools.py)
- Five tools, 26 top-level arguments (was six tools, 65 arguments, 31 aliases): `build` (me, candidates, sell,
  free_slots, enemy, damage_mix, scenario, detail), `ability` (name, tier, holder, target_resist, add, detail),
  `lookup` (name, owned, detail), `counters` (target, enemy, by, budget, owned, detail), `opinion` (page,
  section, find; `buying` = playbook/BUYING.md by chapter number or title). A build is one shape everywhere:
  hero, level or souls, items, tiers, imbue, pickups. No alias table; an unknown argument is an error that
  names the valid ones. One legend per result. Old names (calculator, ability_numbers, what_answers,
  interaction, and lookup's owned_items/kind) map onto the new ones with one deprecation line.
- No argv building or line filtering: `build` renders `calc/shop.py` dicts; `counters` renders
  `query.answers_for_*_rows`, `damage_answer_rows`, `_kit_damage` and `shop.thresholds`; the old
  `_answers_at_shop` regex scan of item names is gone.
- The review dry-run requests: tools 6 -> 5, 16,056 -> 10,353 characters of definitions; the item index changes
  in the 13 lines above and its header ("from the game files"). Facts pages byte-identical (post4 vs pre4).
  Buy goldens changed too, mostly from the other agent's live request rebuild (committed meanwhile).

## The audit's spot checks, re-run (scratchpad spot4.py)
```
1. level at 29,400 souls: level 30, 29 boons (audit: 30, 29)
2. spending steps: {'Weapon': (16000, 86.0), 'Vitality': (5600, 38.0), 'Spirit': (3200, 19.0)} (audit: 16,000:86, 5,600:38, 3,200:19)
3. max health 3080.4 (audit 3,080.4)
4. Spirit Power 50.9 (audit 50.9)
5. bullet resist 33.48% (audit 33.48%)
6. spirit resist panel 34.34%, after 8% shred 26.34% (audit printed 37.3 -> 29.3 with 4.5 assumed points; panel by hand 1 - 0.93801 x 0.70 = 34.34 -> 26.34)
7. EHP bullet 4,631, spirit 4,182 (audit 4,631 / printed 4,357; by hand on the panel 3,080.4 / 0.7366 = 4,182); over the health bar 4,505 (audit exact 4,503)
8. Fortitude: pay 2,400, max health 3,411.8
8. Colossus: pay 5,600, max health 3,640.0
9. Seven Spirit Power by state: [('below 65% health', 187.8), ('above 65% health', 205.0)] (audit: panel 187.8; 196.4 was the average)
10. Seven/Storm Cloud T3 at 187.8: [('Strike Damage', 168.9)]
10. Seven/Static Charge T2 at 187.8: [('spirit damage', 183.76)]
11. Seven as target: max HP 3,167, spirit resist 31.9%, bullet 24.6% (audit printed 3,275 with an assumed uptime; panel by hand 2,114 x 1.42 + 90 + 75 = 3,167)
12. Consecrating Grenade: cooldown 19.0, max hit 147.0, charges 1.0, SP used 50.9
13. gun: per bullet 33.56, 9.524 shots/s, reload 2.80s (audit: printed 42.42 / 11.329 / 2.31 with stacks and health shares; panel 15.83 x 2.12 = 33.56)
14. Celeste level 12 (Extra Spirit, Extra Charge, Duration Extender): SP 41.1, HP 1,040; Radiant Daggers at that SP [(80.9, 64.7)] (125 + 0.63 x SP; x 0.80 vs 20% resist)
15. Bebop: HP 2,460, bullet resist 28.7%, EHP bullet 3,450 (no bonus) / 3,706 over the bar (audit exact 3,706; old printed 3,589)
A. Spellbreaker vs Storm Cloud strike: [('below 65% health', 168.9), ('above 65% health', 177.5)] clears [False, True] at 200+ SP
```
1-5, 8, 10 (at the panel), 12, 15 (HP and resist) reproduce. The three the audit found wrong are now right:
Spellbreaker vs Storm Cloud (A: 168.9 below 65% health, 177.5 above, clears only above, 200+ SP; no "confirmed"),
the health-gated resist (7 and 15: 4,505 and 3,706 over the bar, exact form), the gun headline (13: 33.56 the panel,
not 42.42). 6, 9 and 11 no longer carry assumed points (34.34 -> 26.34, 187.8 / 205.0 by state, 3,167).
14: Spirit Power 41.1 and HP 1,040 reproduce; the audit's dagger number used a build it did not record.

## The audit's calls, after (lengths in characters; before in Baseline)
build (Colossus, Silencer, Spellbreaker vs Seven) 6,647 (was calculator brief 2,527 / compact 6,949); ability
Storm Cloud 1,659 (was 2,628); lookup Spellbreaker 1,404 (was 2,053); counters Seven at the shop 4,347 (was
what_answers 4,130); counters Storm Cloud by Spellbreaker 1,258 (was interaction 1,140).

```
===== build {"me": {"hero": "Venator", "level": 30, "items": ["Restorative Shot", "Extra Health", "Titanic Magazine", "Fle... -> 6647 chars, error=False
[kind: GAME FACTS + ARITHMETIC: the stat panel the game shows and what each candidate changes. No fight is assumed: a line that holds only sometimes (low health, stacks, an active) is listed with its value while it holds and counted in no number. Cannot see positioning, teammates or tempo.]
footing: [file] game files (stats, tooltip text) and arithmetic on them · [record] checked against match records · [wiki] deadlock.wiki · [inferred] our reading or rule, not confirmed · [unknown] not established
note: ability tiers not given: 0,0,0,0 assumed (ability numbers read as T0)
enemy: Seven at 42,400 souls (tiers as given): Spirit Power 187.8 below 65% health, 205.0 above 65% health, max health 3,167, bullet resist 24.6%, spirit resist 31.9% [stat panel: its conditional item lines not counted]. Its items' resist shred applied to yours (it is taken to be who hits you): Escalating Exposure spirit 8% [file]
Venator: souls 29,400, level 30, 29 boons, ability tiers 0,0,0,0; items Restorative Shot, Extra Health, Titanic Magazine, Fleetfoot, Berserker, Spellslinger, Close Quarters, Swift Striker, Battle Vest, Spirit Resilience, Rapid Recharge
stat panel [record: SP, weapon %, max health; rest file]: Spirit Power 50.9, weapon damage +112%, max health 3,080, bullet resist 33.5%, spirit resist 26.3%, debuff resist 0%
gun [file]: 33.56 per bullet, 9.52 shots/s, clip 66, reload 2.80 s -> 227.6 DPS sustained (319.6 without reloads); no headshots, falloff or target resist in it
effective health [wiki: HP / (1 - resist)]: vs bullet 4,631 (resist 33.5%); vs spirit 4,182 (resist 26.3%), 4,505 counting Spirit Resilience below 50% health (resist 26.3% above, 36.2% below: each half of the bar through its own resist); vs melee 5,789 (resist 46.8%); vs your damage mix (bullet 7%, spirit 72%, melee 21%) 4,470
spending steps [file]: Weapon 16,000 spent, +86% weapon damage, next +100 at 22,400 (6,400 to go); Vitality 5,600 spent, +38% base health, next +42 at 6,400 (800 to go); Spirit 3,200 spent, +19 Spirit Power, next +38 at 4,800 (1,600 to go)
only while a condition holds, counted in no number above [file]: Berserker +70.0 weapon damage % at full stacks; Spellslinger +33.0 fire rate % at full stacks; Spellslinger -30.0 reload time % at full stacks; Close Quarters +20.0 weapon damage % within close range; Battle Vest +22.0 weapon damage % above 65% health; Battle Vest +7.0 fire rate % above 65% health; Spirit Resilience +15.0 spirit resist % below 50% health
unsettled rules these numbers use: SPECIAL_CDR_POOL, WEAPON_SCALED_ABILITY (calc/README.md)
souls to the next spending step [file]: Weapon: 6,400 souls to +100% weapon damage (now +86); completed by Silencer; Vitality: 800 souls to +42% base health (now +38); completed by Colossus, Spellbreaker; Spirit: 1,600 souls to +38 Spirit Power (now +19)
Each candidate below is added alone to the build above: alternatives, not a sum.
+ Colossus: Vitality T4, 6,400 souls, you pay 5,600 (consumes Extra Health) [record]; takes its component's slot; sells back for 3,200 [file: half price; full if sold before leaving the shop: wiki]
  changes [file; SP, weapon %, max health record]: weapon damage % 112 -> 127, max health 3,080 -> 3,640 (+250 of it from the step), per bullet 33.56 -> 35.93, gun DPS 227.6 -> 243.7, EHP vs bullet 4,631 -> 5,472 (+375 of it from the step), EHP vs spirit 4,182 -> 4,942 (+339 of it from the step), EHP vs melee 5,789 -> 6,840 (+469 of it from the step)
  crosses a Vitality step: spent 5,600 -> 11,200, bonus +38 -> +50% base health [file]
  EHP vs spirit over the health bar (resist below 50% applies to the lower half) 4,505 -> 5,323
  EHP vs your damage mix 4,470 -> 5,282
  Consecrating Grenade biggest hit 147.00 -> 162.00 [file]
  Gutshot biggest hit 138.40 -> 148.90 [file]
  Ira Domini biggest hit 311.40 -> 326.40 [file]
  only while: +35.0 bullet resist % while its effect is up; +35.0 spirit resist % while its effect is up; +30.0 melee damage % while its effect is up (counted in no number above)
  no number for: crowd control (slow on nearby enemies)
+ Silencer: Weapon T4, 6,400 souls, you pay 6,400 [record]; needs a slot (1 free); sells back for 3,200 [file: half price; full if sold before leaving the shop: wiki]
  changes [file; SP, weapon %, max health record]: weapon damage % 112 -> 126 (+14 of it from the step), spirit resist % 26.3 -> 34.2, per bullet 33.56 -> 35.78 (+2.22 of it from the step), gun DPS 227.6 -> 242.7 (+15.0 of it from the step), EHP vs spirit 4,182 -> 4,683
  crosses a Weapon step: spent 16,000 -> 22,400, bonus +86 -> +100% weapon damage [file]
  EHP vs spirit over the health bar (resist below 50% applies to the lower half) 4,505 -> 5,038
  EHP vs your damage mix 4,470 -> 4,873
  Consecrating Grenade biggest hit 147.00 -> 161.00 [file]
  Gutshot biggest hit 138.40 -> 148.20 [file]
  Ira Domini biggest hit 311.40 -> 325.40 [file]
  DENIES silence 2.5 s, bullet buildup, immune to more buildup for 10s after silence on Seven: his abilities Lightning Ball 234/s, Static Charge 184, Power Surge 87, Storm Cloud 273/s (a channel: stops a new cast; whether it ends one already channelling: not established); gets through: gun 119/s, melee [text; damage: his build, tiers as given]
  no number for: crowd control (build-up silence 2.5 s)
+ Spellbreaker: Vitality T4, 6,400 souls, you pay 6,400 [record]; needs a slot (1 free); sells back for 3,200 [file: half price; full if sold before leaving the shop: wiki]
  changes [file; SP, weapon %, max health record]: max health 3,080 -> 3,420 (+250 of it from the step), spirit resist % 26.3 -> 38.2, debuff resist % 0 -> 25, EHP vs bullet 4,631 -> 5,141 (+375 of it from the step), EHP vs spirit 4,182 -> 5,530 (+404 of it from the step), EHP vs melee 5,789 -> 6,427 (+469 of it from the step)
  crosses a Vitality step: spent 5,600 -> 12,000, bonus +38 -> +50% base health [file]
  EHP vs spirit over the health bar (resist below 50% applies to the lower half) 4,505 -> 5,946
  EHP vs your damage mix 4,470 -> 5,665
  Spellbreaker threshold 175 vs Seven's Static Charge Damage: 183.8 below 65% health (SP 187.8), 197.4 above 65% health (SP 205.0): clears it in every state; clears at 177+ Spirit Power [file; tiers as given]
  Spellbreaker threshold 175 vs Seven's Power Surge Shock Damage: 87.5 below 65% health (SP 187.8), 93.9 above 65% health (SP 205.0): clears it in no state; clears at 424+ Spirit Power [file; tiers as given]
  Spellbreaker threshold 175 vs Seven's Storm Cloud Strike Damage: 168.9 below 65% health (SP 187.8), 177.5 above 65% health (SP 205.0): clears it only above 65% health; clears at 200+ Spirit Power [file; tiers as given]

===== ability {"name": "Storm Cloud", "tier": 3, "holder": {"hero": "Seven", "souls": 42400, "items": ["Battle Vest", "Bound... -> 1659 chars, error=False
[kind: GAME FACTS with their derivation: each step of each number carries its footing.]
footing: [file] game files (stats, tooltip text) and arithmetic on them · [record] checked against match records · [wiki] deadlock.wiki · [inferred] our reading or rule, not confirmed · [unknown] not established
holder: Seven, level 34, items Battle Vest, Boundless Spirit, Cultist Sacrifice, Enchanter's Emblem, Escalating Exposure, Healbane, Mystic Expansion, Opening Rounds, Rapid Recharge, Spirit Burn, Spirit Lifesteal, Superior Duration -> Spirit Power 187.8 (stat panel 187.8 [record]); bonus weapon damage 54% [record]. NOT in it, holds only while: Enchanter's Emblem +15 above 65% health (use 'add' for that state). Imbue with no target, not counted here: Mystic Expansion
Seven ult / Storm Cloud · state: spirit 187.79, tier 3, weapon_pct 54, light_melee 102.1, heavy_melee 237, boons 33
  Channel Duration: 14s (base = 7 [file] → T2 upgrade +7 = 14 [file])
  Cooldown: 205s (base = 205 [file])
  Radius: 40m (base = 30 [file] → T2 upgrade +10 = 40 [file])
  Initial Radius: 15m (base = 10 [file] → T2 upgrade +5 = 15 [file])
  Strike Radius: 7m (base = 7 [file])
  periodic damage → enemy magnitude: 272.674 spirit DPS (base = 95 [file] → T3 upgrade +65 = 160 [file] → + 0.6 x 187.79 Spirit Power = 272.674 [wiki])
  periodic damage → enemy duration: 14s (base = 7 [file] → T2 upgrade +7 = 14 [file])
  knockback → enemy magnitude: blank (distance not recorded)
  bullet resist → self magnitude: 55% (from T1 = 55 [file])
  spirit damage → enemy (Strike Damage) magnitude: 168.895 spirit damage (base = 75 [file] → + 0.5 x 187.79 Spirit Power = 168.895 [wiki])

===== lookup {"name": "Spellbreaker", "owned": ["Restorative Shot", "Extra Health", "Titanic Magazine", "Fleetfoot", "Berse... -> 1404 chars, error=False
[kind: GAME FACTS: the structured fact card and the shop text. `Tn` = needs that upgrade tier.]
footing: [file] game files (stats, tooltip text) and arithmetic on them · [record] checked against match records · [wiki] deadlock.wiki · [inferred] our reading or rule, not confirmed · [unknown] not established
Spellbreaker · vitality T4 6,400, passive, cd 9s
  reduces spirit damage → self 18%
  reduces spirit damage → self 65% — next high spirit hit (threshold 175)
  reduces debuff duration → self 25% — innate debuff resistance

Shop text [file] ('Enhanced' / 'Corrupted' lines are changes on top of the base):
Vitality T4 (6400 souls)
### Spellbreaker — Passive
Upgrades from: Debuff Reducer
The next instance of high Spirit Damage you take is significantly reduced.
Innate: Spirit Resist 18%, Debuff Resist 25%, Bonus Health 90
Passive: Spirit Damage Reduction 65%, Damage Threshold 175, Cooldown 9s
Enhanced: Spirit Resist 15%; Debuff Resist 15%; Cooldown -3s
Corrupted: Bonus Health 160; Debuff Resist 10%; Spirit Resist 12%; Spirit Damage Reduction 15%; Cooldown -4s

Price: 6,400 list; Vitality slot; selling returns 3,200 (50%) [file]
  builds from: Debuff Reducer (1,600)
  builds into: nothing
  same family: Unstoppable also builds from Debuff Reducer: buying one consumes it, so the other costs its full price
  given my items: I pay 6,400 (list price: I own none of its components) [record]

===== counters {"target": "Seven", "enemy": {"hero": "Seven", "souls": 42400, "tiers": [3, 2, 3, 3], "items": ["Battle Vest",... -> 4347 chars, error=False
[kind: GAME FACTS about answers. How each is known: confirmed = the game text names it; confirmed (wiki) = a wiki row names the pair; by rule = only a general rule covers it (likely, unproven); inferred = through a stat. Conditions are part of the answer.]
footing: [file] game files (stats, tooltip text) and arithmetic on them · [record] checked against match records · [wiki] deadlock.wiki · [inferred] our reading or rule, not confirmed · [unknown] not established
enemy build: Seven at 42,400 souls (tiers as given): Spirit Power 187.8 below 65% health, 205.0 above 65% health, max health 3,167, bullet resist 24.6%, spirit resist 31.9% [stat panel: its conditional item lines not counted]
Seven: what its kit does to me, and the shop answers to each [answers' footing in brackets]; priced for my items, budget 7,866
Static Charge · static charge → enemy 3.5s (not extended by duration items) — on initial target before detonation:
  removes: Dispel Magic (confirmed (wiki), active) [pay 3,200] — cannot activate while stunned or asleep
  removes: Divine Barrier (by rule, active) [pay 6,400]
  removes: Cheat Death (by rule, passive) [pay 6,400] — on otherwise lethal damage
  blocks: Counterspell (by rule, passive) [pay 3,200] — enemy ability or item caught by next parry (includes its damage)
  blocks: Unstoppable (by rule, active) [pay 6,400] — cannot activate while stunned or asleep
  debuff resist shortens it (8 items)
Static Charge · stun → enemy 0.9s [T3 2s] — within radius at detonation:
  blocks: Unstoppable (confirmed, active) [pay 6,400] — cannot activate while stunned or asleep
  removes: Indomitable (confirmed, passive) [pay 6,400] — next qualifying effect, automatically
  blocks: Counterspell (by rule, passive) [pay 3,200] — enemy ability or item caught by next parry (includes its damage)
  debuff resist shortens it (8 items)
Power Surge · T3 spirit resist shred → enemy 15% (not stated in files):
  removes: Dispel Magic (confirmed (wiki), active) [pay 3,200] — cannot activate while stunned or asleep
  removes: Divine Barrier (by rule, active) [pay 6,400]
  removes: Cheat Death (by rule, passive) [pay 6,400] — on otherwise lethal damage
  blocks: Counterspell (by rule, passive) [pay 3,200] — enemy ability or item caught by next parry (includes its damage)
  blocks: Unstoppable (by rule, active) [pay 6,400] — cannot activate while stunned or asleep
  debuff resist shortens it (8 items)
Storm Cloud · periodic damage → enemy 95 (+0.6/SP) spirit DPS 7s [T2 14s; T3 160 spirit DPS] — in radius and line of sight:
  no shop answer
Storm Cloud · knockback → enemy — lightning strike during channel:
  blocks: Counterspell (by rule, passive) [pay 3,200] — enemy ability or item caught by next parry (includes its damage)
  blocks: Unstoppable (by rule, active) [pay 6,400] — cannot activate while stunned or asleep
Lightning Ball · slow → Unstoppable, Magic Carpet, Enduring Speed, Juggernaut, Fleetfoot, Dispel Magic, Divine Barrier, Cheat Death, Counterspell, Debuff Reducer, Spellbreaker, Weighted Shots, Blood Tribute, Frenzy, Scourge
Damage its abilities deal [file; base kit]:
  spirit: Lightning Ball 75 (+0.5/SP) spirit DPS (per second while it lasts) [T3 133.5 spirit DPS]; Static Charge 35 (+0.792137/SP) spirit damage [T3 195 spirit damage]; Power Surge 10 (+0.14/SP) spirit damage [T2 18 (+0.37/SP) spirit damage] — Shock Damage; Storm Cloud 95 (+0.6/SP) spirit DPS 7s [T2 14s; T3 160 spirit DPS] — in radius and line of sight; Storm Cloud 75 (+0.5/SP) spirit damage — Strike Damage
    top answers: immune: Ethereal Shift; resist: Spirit Resilience 45% [owned], Fury Trance 40% [pay 3,200], Scourge 40% [pay 6,400] (all of them: counters target 'spirit damage')
  Spellbreaker threshold 175 vs Seven's Static Charge Damage: 183.8 below 65% health (SP 187.8), 197.4 above 65% health (SP 205.0): clears it in every state; clears at 177+ Spirit Power [file; tiers as given]
  Spellbreaker threshold 175 vs Seven's Power Surge Shock Damage: 87.5 below 65% health (SP 187.8), 93.9 above 65% health (SP 205.0): clears it in no state; clears at 424+ Spirit Power [file; tiers as given]
  Spellbreaker threshold 175 vs Seven's Storm Cloud Strike Damage: 168.9 below 65% health (SP 187.8), 177.5 above 65% health (SP 205.0): clears it only above 65% health; clears at 200+ Spirit Power [file; tiers as given]

===== counters {"target": "Storm Cloud", "by": "Spellbreaker"}... -> 1258 chars, error=False
[kind: GAME FACTS about answers. How each is known: confirmed = the game text names it; confirmed (wiki) = a wiki row names the pair; by rule = only a general rule covers it (likely, unproven); inferred = through a stat. Conditions are part of the answer.]
footing: [file] game files (stats, tooltip text) and arithmetic on them · [record] checked against match records · [wiki] deadlock.wiki · [inferred] our reading or rule, not confirmed · [unknown] not established
Spellbreaker vs Seven ult / Storm Cloud (short form: effects with the same answers together, no citations; 'detail' for every line with its source)
- spirit damage on enemy 75 (+0.5/SP) spirit damage — Strike Damage
    confirmed · Spellbreaker innate reduces spirit damage on self 18%
    confirmed · Spellbreaker passive reduces spirit damage on self 65% — next high spirit hit (threshold 175) [this hit clears 175 at 200+ Spirit Power (T0 card value, the listed hit alone; per-meter or stacking extras add to it)]
- periodic damage → enemy 95 (+0.6/SP) spirit DPS 7s [T2 14s; T3 160 spirit DPS] — in radius and line of sight
    Spellbreaker has no resist, immunity or damage cut against this spirit damage in the files; the answers to spirit damage: what_answers effect 'spirit damage'
```

## Line counts, before and after
| file | before | after |
|---|---|---|
| calc/deadlock_calc.py | 2,805 | 2,029 |
| calc/item_models.py | 1,608 | 1,620 |
| calc/record_check.py | 395 | 403 |
| calc/shop.py (new, default path: state, candidate, steps, enemy states, thresholds) | 0 | 391 |
| calc/ default path in all (with `__init__`) | 4,809 | 4,444 |
| calc/scenario.py (new, the fight model; 768 lines moved out of deadlock_calc plus the fight phase) | 0 | 938 |
| coach/tools.py | 1,259 | 1,271 (of which about 90 are the deprecated wrappers) |
| ontology/structured/numbers.py (new kernel) | 0 | 169 |
| game/item_text.py (new) | 0 | 126 |

## Verify
- `data/goldens/make.sh post4` (58.6 s); vs pre4: facts pages identical (3 of 3), structured identical (4 of 4),
  selfcheck 0 failures, review requests differ only in the tool definitions, the item index lines above and the
  totals; tests: 105 run, 1 failure (`test_unexplained_within_limit`, the known open item).
- `eval.test_coach_tools` 43 tests (1 known failure), `eval.test_match_facts` 13, `eval.test_gameplay_regressions` 24,
  `ontology.structured.test_interactions` 25: OK.
