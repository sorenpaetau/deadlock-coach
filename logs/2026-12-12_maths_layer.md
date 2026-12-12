# 2026-12-12: maths layer (formulas.md + calc/deadlock_calc.py)

Task: a naive calculator that turns game numbers into per-hero DPS / spirit damage / effective health, with
every guessed rule named and a sandbox test sheet to settle the guesses. No existing files were modified, no
git, no wiki fetch, no deadlock-api requests (every field needed was local).

## Chronological log

1. Read `AGENTS.md` ("v1 approach: naive first", "Don't let consensus drown the reasoning"),
   `ontology/mechanics/damage_and_stacking.md`, `economy_and_slots.md`, `healing_and_antiheal.md`.
2. Listed `data/deadlock-data/data/json/` and `csv/`; `data/api_assets/` (heroes.json, items.json,
   modifiers.json). `data/wiki/` is empty (text/ and wikitext/ have no files).
3. `hero-data.json`: 68 entries; key census. Weapon fields: `BulletDamage`, `BulletsPerShot`,
   `RoundsPerSecond`, `RoundsPerSecondAtMaxSpin`, `ClipSize`, `ReloadTime`, `ReloadDelay`, `ReloadSingle`,
   `AmmoConsumedPerShot`, `HitOnceAcrossAllBullets`, `CanCrit`, falloff fields, and the derived `DPS`,
   `SustainedDPS`. Hero fields: `MaxHealth`, `BaseHealthRegen`, `CritDamageBonusPercent`,
   `CritDamageReceivedPercent`, lifesteal effectiveness, `LevelScaling.*`, `SpiritScaling.*`, base
   `BulletResist` (1 hero) / `TechResist` (6 heroes).
4. Re-used the hero filter from `ontology/build_corpus.py` (IsSelectable, not IsDisabled, not TargetDummy /
   Generic Person) → 45 heroes; item filter (Cost, Name, not IsDisabled, not StreetBrawl) → 156 items.
5. api `heroes.json`: compared `starting_stats.max_health` and `standard_level_up_upgrades` with hero-data
   for every hero: identical. Found per-boon resist (`MODIFIER_VALUE_BULLET_ARMOR_DAMAGE_RESIST` Dynamo 0.625,
   Bebop 0.3; `MODIFIER_VALUE_TECH_RESIST` Kelvin 0.625, McGinnis 0.35), same as hero-data `LevelScaling`.
   `cost_bonuses` = investment table. `purchase_bonuses`, `scaling_stats` empty.
6. DPS reverse-engineering (scratch script `dps.py`): `DPS = BulletDamage × BulletsPerShot × RoundsPerSecond`
   matched 41 heroes. Failures and fixes:
   - Baba, Drifter (3 pellets, `HitOnceAcrossAllBullets` true): file counts one pellet → pellets = 1 when the
     flag is set.
   - McGinnis, Victor: file uses `RoundsPerSecondAtMaxSpin`.
   - Abrams, Silver (`ReloadSingle`): sustained matched with reload = `ReloadDelay + clip × ReloadTime`
     (Abrams 0.705 + 9 × 0.3525 = 3.8775 s → 32.07).
   - Silver (Transformed) clip 0 → division by zero; sustained = burst.
   - Burst guns (Paradox, Seven): `RoundsPerSecond` is already the per-bullet rate.
7. `hero-meaningful-stats.json`, `stat-infobox-order.json`, `attribute-data.json`: stat names only.
   `generic-data.json`: no combat formulas. `convars.json`: `citadel_player_crit_multiplier` 1.25,
   `citadel_trooper_crit_multiplier` 1.5, `citadel_hitbox_body_to_headshot_threshold` 15 (description: distance
   a bullet may penetrate body to headshot), `lifesteal_bullet_non_hero_multiplier` 0.6,
   `lifesteal_ability_non_hero_multiplier` 0.4, `citadel_hero_testing_dummy_bullet_resist` /
   `_spirit_resist` 0, `citadel_hero_falloff_guides`.
8. `item-data.json` / `item-cards.json`: cards split stats into `Info*` blocks with `Type` Innate / Passive /
   Active and per-prop `UsageFlags` (`ConditionallyApplied`, `IntrinsicallyProvidedInAbility`,
   `ConditionallyEnemyApplied`). Census of Innate keys across the 156 items (scratch `peek`): `BonusHealth`
   44, `OutOfCombatHealthRegen` 27, `BaseAttackDamagePercent` 22, ... Decision: model Innate,
   unconditional props with known keys; everything else is "not modelled".
9. `localizations/english.json`: labels/units for item keys (`BaseAttackDamagePercent` = "Weapon Damage %",
   `BonusBaseHealth` = "Base Health %", `TechPowerPercent` = "Spirit Power %", `MaxHealthLossPercent` =
   "Max Health %"); `Citadel_ModBonus_*InvestmentDesc` = "Weapon Damage / Health / Spirit Power Increases".
10. `changelogs/wiki/*.txt` grep (headshot, investment, multiplicative, diminish): units of investment
    (2025-10-02, 2025-11-21, 2026-03-21, 2026-04-30, 2026-05-22), headshot 1.65x (2025-11-21), "Total Damage
    Reduction debuffs now stack diminishingly" (2026-05-22). Nothing on resist or anti-heal stacking.
11. `ability-cards.json`: damage props have `Type: tech_damage` and `Scale {Type: spirit, Value: k}`;
    `Upgrades` = T1..T3 deltas (number, or `{Value, Scale}`).
12. `soul-unlock-data.json`: 36 rows, `PowerIncrease` on rows 2..36 → boons; `item-investment-data.json`
    slot names are Weapon / Vitality / Spirit (first run failed with KeyError 'Armor'; fixed by mapping).
13. Wrote `calc/deadlock_calc.py` and ran `--selfcheck`.

## Fields used per formula

| formula | fields |
|---|---|
| bullet damage | hero-data `Weapon.BulletDamage`, `LevelScaling.BulletDamage`, `SpiritScaling.BulletDamage`; item `BaseAttackDamagePercent`; investment `Weapon[].Bonus` |
| pellets | `Weapon.BulletsPerShot`, `Weapon.HitOnceAcrossAllBullets` |
| fire rate | `Weapon.RoundsPerSecond`, `Weapon.RoundsPerSecondAtMaxSpin`, item `BonusFireRate`, `SpiritScaling.FireRate` |
| clip / reload | `Weapon.ClipSize`, `AmmoConsumedPerShot`, `ReloadTime`, `ReloadDelay`, `ReloadSingle`, item `BonusClipSizePercent`, `SpiritScaling.ClipSize` |
| headshot | convar `citadel_player_crit_multiplier`, patch 2025-11-21, hero `CritDamageBonusPercent`, `Weapon.CanCrit` |
| falloff | `Weapon.FalloffStartRange`, `FalloffEndRange`, `FalloffStartScale`, `FalloffEndScale`, `FalloffBias` |
| Spirit Power | `LevelScaling.TechPower`, item `TechPower` / `SpiritPower` / `SpiritPowerInnate` / `TechPowerPercent`, investment `Spirit[].Bonus` |
| ability damage | ability-cards `Info*.Props` (`Type tech_damage`, `Value`, `Scale`), `Upgrades[]`, `Headers.AbilityCooldown` |
| health | `MaxHealth`, `LevelScaling.MaxHealth`, item `BonusHealth`, `BonusBaseHealth`, `MaxHealthLossPercent`, investment `Vitality[].Bonus` |
| resists | hero `BulletResist` / `TechResist`, `LevelScaling.BulletResist` / `TechResist`, `SpiritScaling.BulletResist` / `TechResist`, item `BulletResist` / `TechResist` |
| shred | item `BulletArmorReduction`, `TechArmorDamageReduction` |
| lifesteal / regen | item `BulletLifestealPercent`, `AbilityLifestealPercentHero`, `BonusHealthRegen`; hero `Hero*LifestealEffectiveness`, `BaseHealthRegen`; convars `lifesteal_*_non_hero_multiplier` |
| boons | soul-unlock-data `RequiredSouls`, `PowerIncrease` |

## Commands run (Python 3.13 at `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe`)

- Scratch exploration scripts in the session scratchpad (`dps.py`, `peek.py`, `ab.py`, `loc.py`, `cards.py`,
  `clipnone.py`); not part of the project.
- `python calc\deadlock_calc.py --selfcheck` (several times, see results).
- `python calc\deadlock_calc.py Haze --souls 9000 --items "Rapid Rounds" "Extended Magazine" "Headshot Booster" "Extra Health" --compare "Headhunter" "Toxic Bullets" "Swift Striker"` (also with `--target-bullet-resist 30 --range 30` and "Glass Cannon", "Bullet Resist Shredder").
- `python calc\deadlock_calc.py Seven --souls 12000 --items "Extra Spirit" "Extra Charge" "Mystic Expansion" "Extra Health" "Spirit Lifesteal" --tiers 1,1,1,0 --compare "Improved Spirit" "Mystic Vulnerability" "Boundless Spirit" --target-spirit-resist 20`
- `python calc\deadlock_calc.py Abrams --souls 15000 --items "Extra Health" "Bullet Lifesteal" "Spirit Lifesteal" "Close Quarters" "Extended Magazine" "Sprint Boots" --tiers 1,1,0,1 --compare "Bullet Resilience" "Spirit Resilience" "Fortitude" "Colossus"`
- `python calc\deadlock_calc.py infernus --level 15 --tiers 1,0,0,3 --items "Extra Spirit" --range 35`;
  `drifter --items "rapid"` (ambiguity error, as intended); `"mo" --items "Glass Cannon"`.

## Checks and results

- **Load loop:** 45/45 heroes (each at 0, 1 and 35 boons, all abilities T3, falloff at 30 m) and 156/156 items
  (each on one hero at 20 boons with target resists) compute without error. 0 failures.
- **Derived-number check, all 45 heroes (9 checks each; 6 for Silver Transformed):** base burst DPS vs
  `Weapon.DPS`, base sustained vs `Weapon.SustainedDPS`, per-boon DPS and sustained vs `LevelScaling`, max
  health / HP per boon / SP per boon vs deadlock-api `heroes.json`, DPS and sustained vs the rounded values in
  `out/heroes/*.md`. Final result: 0 mismatches.
  - First run: 4 per-boon mismatches (Grey Talon, Solomon, Vindicta, Warden). Cause: a boon also adds Spirit
    Power, and these guns grow with SP; the file lists that part separately in `SpiritScaling.DPS`. Expected
    value = `LevelScaling.DPS + LevelScaling.TechPower × SpiritScaling.DPS` → matched (this also confirms
    Warden's `SpiritScaling.FireRate` is % fire rate per SP).
  - Second run: 2 sustained-per-boon mismatches (Haze 0.719 vs 0.842, Yamato 1.299 vs 1.496). Cause: their
    clip grows by 0.5 / 0.15 per SP and the calculator rounds the clip; the file's numbers use a fractional
    clip. With rounding off: 0.846 vs 0.842 and 1.502 vs 1.496 → match. The check now runs with rounding off;
    normal output keeps rounding (the in-game ammo counter is whole) and clip rounding is sandbox test S10.
- **Items:** 19 fully modelled (all stats are unconditional Innate stats), 120 partly (Innate stats modelled
  plus at least one conditional / passive / active effect listed as not modelled), 17 not modelled (no
  unconditional stat at all: Tesla Bullets, Toxic Bullets, Mystic Burst, Quicksilver Reload, Refresher,
  Compress Cooldown, Duration Extender, Mystic Expansion, ...). "Full" still uses guessed stacking rules (e.g.
  Leech lifesteal is summed).

## Things that did not work / caveats

- PowerShell mangles double quotes in `python -c` here-strings; switched to scratch .py files.
- An in-place width edit through PowerShell `[IO.File]` failed (relative path resolved against the wrong
  folder); redone with the Edit tool.
- No local source settles: resist stacking, shred vs resist, headshot 1.65 vs 1.25 convar, items vs
  investment weapon damage, anti-heal stacking, lifesteal curve. All are settings + sandbox tests.
- `HitOnceAcrossAllBullets` reading (one pellet per target) is only matched against the file's own DPS, which
  may itself be a tooltip simplification (test S13).
- Some item cards keep numeric-looking strings (`'1.75m'`); parsed by leading number.
- Ability "Damage Per Second" values are per second; total per cast needs durations and is not computed.
