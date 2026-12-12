# deadlock_calc: naive item maths

One stdlib Python script. It loads the game files (build 6913) and prints a hero's numbers for a given soul
count and item list: bullet damage, fire rate, burst / sustained DPS, Spirit Power, damage per cast of each
ability, max health, resists and effective health. `--compare` adds each candidate item in turn and prints the
change, also per 1,000 souls actually paid (an upgrade pays only the difference and replaces its component).
Buying an upgrade consumes its component: if `--items` lists an item together with anything it upgrades into
(directly or through a chain, e.g. Extra Spirit with Boundless Spirit), the component's stats and cost are dropped
and a note says so. `--compare` uses the same chain rule, so Boundless Spirit over an owned Extra Spirit costs
5,600 [inferred: that the shop discounts a component two steps down].
Formulas and their sources: `ontology/mechanics/formulas.md`. Every guessed rule is a named setting at the top
of `deadlock_calc.py`; the Sandbox test sheet at the end of `formulas.md` says how to settle each one.

```powershell
$py = "C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe"
& $py calc\deadlock_calc.py Haze --souls 9000 --items "Rapid Rounds" "Extended Magazine" --compare "Headhunter" "Swift Striker"
& $py calc\deadlock_calc.py Seven --level 15 --tiers 1,1,1,0 --target-spirit-resist 20
& $py calc\deadlock_calc.py --selfcheck        # every hero and item loads; DPS vs the files' own values
```

Options: `--souls N` (souls earned, sets boons) or `--level L`; default souls = cost of the items. `--tiers
a,b,c,d` ability upgrade levels. `--range M` gun falloff at M metres. `--target-bullet-resist` /
`--target-spirit-resist` (enemy %, for "vs target" numbers, with your own shred assumed on). `--barrier N`.
`--data` / `--api` / `--sheets` point at the data folders (defaults: `data/deadlock-data/data`,
`data/api_assets`, `out/heroes`).

## Worked examples (real output, trimmed with "...")

**Gun carry: Haze, 9,000 souls, Rapid Rounds + Extended Magazine + Headshot Booster + Extra Health**

```
  bullet damage   8.93   (weapon damage +23%, x1.230)
  DPS burst       92.7  (all headshots 153.0)   sustained 55.9
+ Headhunter - Weapon T3, 3,200 souls, you pay 2,400 (replaces Headshot Booster)  [item's own stats modelled: partial]
  Weapon investment 2,400 -> 4,800 souls: bonus +15% weapon dmg -> +46% weapon dmg   <- threshold crossed
  sustained DPS                                            55.9       72.2      +16.4          6.81  +29.3%
+ Toxic Bullets - Weapon T3, 3,200 souls, you pay 3,200  [item's own stats modelled: none]
  sustained DPS                                            55.9       70.0      +14.1          4.40  +25.2%
+ Swift Striker - Weapon T2, 1,600 souls, you pay 800 (replaces Rapid Rounds)  [item's own stats modelled: full]
  sustained DPS                                            55.9       60.6       +4.7          5.89  +8.4%
```
Most of Headhunter's gain is the 4,800 Weapon investment step, not the item. Its headshot bonus is listed as
not modelled.

**Spirit caster: Seven, 12,000 souls, tiers 1,1,1,0, target 20% spirit resist**

```
SPIRIT  power 52.8
      Damage: 35.0 + 0.792137 x SP = 76.8   vs target 61.5
+ Improved Spirit ... you pay 800 (replaces Extra Spirit)
  spirit power                                             52.8       64.8      +12.0         15.00  +22.7%
  [2] Static Charge: Damage vs target                      61.5       69.1       +7.6          9.51  +12.4%
+ Mystic Vulnerability ... you pay 1,600
  [2] Static Charge: Damage vs target                      61.5       69.1       +7.7          4.78  +12.5%
  note: its shred is assumed always on the target (ASSUME_OWN_SHRED_ON_TARGET)
+ Boundless Spirit ... you pay 6,400
  spirit power                                             52.8      137.8      +85.0         13.28  +160.9%
```
(Output from before the 2026-12-12 upgrade fix. If the build holds Extra Spirit, Boundless Spirit now replaces it
and costs 5,600, so its gain is smaller.)

**Tank: Abrams, 15,000 souls, six cheap items (4,800 Vitality spent)**

```
  max health 2,917   regen 1.5/s   bullet resist 0.0%   spirit resist 0.0%
+ Bullet Resilience - Vitality T3, 3,200 souls, you pay 3,200
  EHP vs bullet                                           2,917      4,713     +1,796        561.23  +61.6%
+ Spirit Resilience - Vitality T3, 3,200 souls, you pay 3,200
  EHP vs spirit                                           2,917      4,376     +1,459        456.03  +50.0%
+ Fortitude - Vitality T3, 3,200 souls, you pay 2,400 (replaces Extra Health)
  EHP vs bullet                                           2,917      3,155       +238         99.27  +8.2%
```

## Checks (`--selfcheck`, 2026-12-12)

45 of 45 heroes and 156 of 156 shop items load. For all 45 heroes, base burst and sustained DPS match
`hero-data.json` `Weapon.DPS` / `SustainedDPS`, the per-boon gain matches `LevelScaling.DPS` /
`SustainedDPS`, health and per-boon health / SP match deadlock-api `heroes.json`, and DPS matches
`out/heroes/*.md`: 0 mismatches. Items: 19 fully modelled, 120 partly, 17 not at all. Upgrade rule: Headshot
Booster + Headhunter, and Extra Spirit + Boundless Spirit, give the same numbers as the upgrade alone.
Re-run after the wiki settings (2026-12-12): output identical, 0 mismatches. What moved: "vs target" numbers
with shred against a resisted target (Haze with Bullet Resist Shredder vs 30% bullet resist: 23.0% →
20.0% resist after shred, sustained DPS at 30 m 26.6 → 27.7).

## Not modelled

- Conditional, triggered, active and proc item effects (each is printed per item as "not modelled: ...").
- Enhanced and Corrupted item variants. Melee, move speed, stamina, range (listed as "other stats").
- Cooldown reduction, ability duration / range, DoT totals, crowd control, weapon-scaled ability damage.
- Healing in a fight, anti-heal, barriers from items (`--barrier` adds a flat one).
- The diminishing curves for lifesteal (summed here, which overstates), CDR, move speed, damage amps.
- Resist cap, Armor Piercer / Tankbuster ignoring resist, spin-up time, burst timing within a clip.
- Rules taken from the Deadlock Wiki (read 2026-12-12, `ontology/mechanics/wiki_lookups.md`; tagged `[wiki]`
  in the settings, not yet tested in game): headshot = 1 + 0.65 × (1 + attacker crit bonus) × (1 − target
  crit reduction); resists multiply; shreds multiply with each other and the total is subtracted from the
  resist total, which can go below 0 (`SHRED_MODEL = "subtract_stacked"`); a hero's per-boon and per-SP
  resists add to each other and count as one source; item fire-rate bonuses add; Vitality investment is % of
  starting + boon health, flat item HP added after; falloff is linear.
- Still guessed (settings at the top of the script): weapon damage items + investment add (the wiki formula
  implies it but does not say it); Boundless Spirit % multiplies all SP; investment is a step function;
  ability scale upgrades add; clip rounds.
- `--target-crit-reduction PCT` applies the target's headshot reduction (hero-data `CritDamageReceivedPercent`:
  Seven 55, Mo & Krill 20, Silver (Transformed) 20, Rem 10, Viscous 10).
