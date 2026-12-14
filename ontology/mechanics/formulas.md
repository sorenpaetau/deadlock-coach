# Formulas: gun damage, spirit damage, effective health, investment, levels

Game build 6913 (deadlock-data commit 531e70c). Written 2026-12-12 alongside `calc/deadlock_calc.py`, which
implements every formula here. Tags:

- `[file]` a field in the parsed game files (`data/deadlock-data/data/json/*.json`, or the same values in
  `data/api_assets/*.json`). File and field are named.
- `[text]` tooltip / localization text or a dated patch note (`changelogs/wiki/<date>.txt`).
- `[inferred]` my reading of how the fields combine. Not stated anywhere.
- `[unknown]` no source; the calculator uses a named guess (top of `deadlock_calc.py`).
- `[file-matched]` an inferred formula that reproduces a number the game files compute themselves (for example
  the hero `DPS` field), so it is as good as `[file]` for the cases checked.
- `[wiki: Page]` stated on that Deadlock Wiki page (CC BY-NC-SA 4.0, paraphrased; read 2026-12-12, see
  [wiki_lookups.md](wiki_lookups.md); a second round on 2026-12-13, §13 there). Not tested in game; a
  sandbox test can still confirm it.
- `[record]` measured stat panel in deadlock-api match records, 3 matches, 324 player-samples (`tech_power`,
  `weapon_power`, `max_health` at each stats sample, rebuilt from level, items, imbues and pickups by
  `calc/record_check.py`; added 2026-12-13). The record measures the stat panel, not per-hit damage, so it
  settles how stats are built, never how damage is taken. Counts below are exact matches of 324 unless stated.

Notation: `boons` = number of level-ups (see section 6); `SP` = Spirit Power; percentages are written as
fractions inside formulas (30% = 0.30).

## 1. Gun damage

### 1.1 Damage per bullet

```
bullet = (BulletDamage + boons × LevelScaling.BulletDamage + SP × SpiritScaling.BulletDamage) × weapon_mult
```

| part | source | tag |
|---|---|---|
| `BulletDamage` | hero-data.json `Weapon.BulletDamage` (Haze 5.26, Abrams 3.78 per pellet) | [file] |
| per-boon growth | hero-data.json `LevelScaling.BulletDamage` (Haze 0.143); same as api `MODIFIER_VALUE_BASE_BULLET_DAMAGE_FROM_LEVEL` | [file] |
| growth is linear, added to the base | hero sheets show "+0.143/boon"; the file's per-boon DPS equals this × pellets × fire rate | [file-matched] |
| per-SP growth | hero-data.json `SpiritScaling.BulletDamage` (Solomon 0.14, Grey Talon 0.08, Vindicta 0.022) | [file] |
| `weapon_mult` | see 1.2 | |

### 1.2 Weapon Damage %

```
weapon_mult = 1 + (Σ item Weapon Damage % + Weapon investment %) / 100        (assumed: additive)
```

| part | source | tag |
|---|---|---|
| item Weapon Damage % | item-cards.json, Innate block, key `BaseAttackDamagePercent` (label "Weapon Damage", postfix "%") | [file] |
| Weapon investment % | item-investment-data.json `Weapon[].Bonus`; unit "%" from patch notes 2025-10-02, 2026-04-30 ("Weapon Investments bonus rescaled ... to 9/12/15/18/46/55/70/85/100/115%") | [file] value, [text] unit |
| items and investment **add** | settled. The record's `weapon_power` is the plain sum of item and investment weapon damage % (exact at 144 of 250 samples holding both, vs 79 if multiplied); the wiki's formula `Final = [(base bullet × DMG multiplier) + flat bonus] × falloff × resists × crit` feeds that one "Bonus Weapon Damage" stat into a single multiplier `[wiki: Weapon Damage]`. Setting `WEAPON_DAMAGE_STACKING` = additive. Sandbox test S1 would only confirm it | [record]; [wiki: Weapon Damage] |
| flat weapon damage (Headshot Booster, Headhunter, Lucky Shot) | added after the % multiplier; still reduced by falloff and resist, multiplied by crit. Not modelled | [wiki: Weapon Damage] |
| hero `BaseWeaponDamageIncrease` and `WeaponPowerScale` | 0 and 1 for every hero; not used | [file] |

### 1.3 Pellets

```
pellets_that_count = 1 if Weapon.HitOnceAcrossAllBullets else Weapon.BulletsPerShot
damage_per_shot    = bullet × pellets_that_count
```

`BulletsPerShot` [file] (Abrams 9, Pocket 7, Shiv 6). For Baba and Drifter (3 pellets, `HitOnceAcrossAllBullets`
true) the file's own `DPS` field counts one pellet, so I read the flag as "one target can be hit by only one
pellet per shot" `[file-matched]` (test S13).

### 1.4 Fire rate

```
shots_per_second = rps_base × (1 + (Σ item Fire Rate % + SP × SpiritScaling.FireRate) / 100)     (additive)
rps_base         = Weapon.RoundsPerSecondAtMaxSpin if present, else Weapon.RoundsPerSecond
```

- `RoundsPerSecond` [file]. It is already shots per second for burst guns (Paradox 7.56 with
  `BulletsPerBurst` 5): the file's DPS uses it directly `[file-matched]`.
- Spin-up guns (McGinnis, Victor) have `RoundsPerSecondAtMaxSpin` [file]; the file's DPS uses the max-spin rate
  `[file-matched]`. Spin-up time (`SpinAcceleration`) is not modelled.
- Item Fire Rate %: Innate key `BonusFireRate` [file]. Two items **add** `[wiki: Fire Rate]`, setting
  `FIRE_RATE_STACKING`, test S7.
- Warden's `SpiritScaling.FireRate` 0.21 (% per SP) [file] multiplies the base rate; this reproduces the file's
  `SpiritScaling.DPS` 0.13872 per SP `[file-matched]`.
- The patch notes say fire-rate *slows* on a target stack diminishingly (2024-09-26) [text]. The rule
  `[wiki: Fire Rate]`: `net = Σ bonuses − (1 − Π(1 − slowᵢ))`, floored at −50%; a negative net lengthens
  the time between shots, so −50% leaves 66.7% of shots per second (read as `rps / (1 − net)` `[inferred]`).
  Not modelled.

### 1.5 Clip and reload

```
clip   = round((Weapon.ClipSize + SP × SpiritScaling.ClipSize) × (1 + Σ Max Ammo % / 100))
reload = Weapon.ReloadTime                                          (normal guns)
reload = Weapon.ReloadDelay + clip × Weapon.ReloadTime              (Weapon.ReloadSingle = true: Abrams, Silver)
```

- `ClipSize`, `ReloadTime`, `ReloadDelay`, `ReloadSingle`, `AmmoConsumedPerShot` [file].
- Shell-by-shell reload as delay + clip × per-shell time reproduces the file's `SustainedDPS` for Abrams
  (0.705 + 9 × 0.3525 = 3.88 s) and Silver `[file-matched]`.
- Max Ammo %: Innate key `BonusClipSizePercent` [file] (Extended Magazine 30).
- Rounding of a fractional clip: `[unknown]`, setting `CLIP_ROUNDING` (default round). The file's own
  per-SP numbers for Haze (0.5 clip per SP) treat clip as fractional. Test S10.
- Reload-speed items (Quicksilver Reload, Active Reload) are not modelled.

### 1.6 DPS

```
burst DPS      = damage_per_shot × shots_per_second
sustained DPS  = damage_per_shot × shots_per_clip / (shots_per_clip / shots_per_second + reload)
shots_per_clip = clip / AmmoConsumedPerShot          (if clip is 0, as for Silver Transformed: sustained = burst)
headshot DPS   = burst DPS × headshot_mult
```

`[file-matched]`: for all 45 playable heroes, base burst and sustained DPS equal hero-data.json `Weapon.DPS` and
`Weapon.SustainedDPS`, and the gain from one boon equals `LevelScaling.DPS` / `LevelScaling.SustainedDPS` (plus
`LevelScaling.TechPower × SpiritScaling.DPS` for the 6 heroes whose gun grows with Spirit Power: Solomon,
Vindicta, Grey Talon, Warden, Haze, Yamato; the last two only match with clip rounding off). See `--selfcheck`.

### 1.7 Headshots

```
headshot bullet = bullet × headshot_mult
headshot_mult   = 1 + (M − 1) × (1 + CritDamageBonusPercent/100) × (1 − target CritDamageReceivedPercent/100)
                  (M = 1.65)
headshot_mult   = 1 if Weapon.CanCrit is false
```

| part | source | tag |
|---|---|---|
| M = 1.65 | patch 2025-11-21 "Headshot multiplier reduced from 1.8x to 1.65x"; the wiki gives 1.65 for heroes, troopers, neutrals and guardians | [text]; [wiki: Weapon Damage] |
| M = 1.25 | convars.json `citadel_player_crit_multiplier` = 1.25 "How much to scale damage when landing crits against Players"; not the hero multiplier per the wiki | [file] |
| which one the game uses | 1.65. Setting `HEADSHOT_MULTIPLIER`. Test S4 can confirm | [wiki: Weapon Damage] |
| vs troopers | convars.json `citadel_trooper_crit_multiplier` 1.5 vs the wiki's 1.65; not settled, not used by the calculator | [file] vs [wiki] |
| per-hero bonus | hero-data.json `CritDamageBonusPercent` (Drifter −45, Nurse Harrow −40, Doorman −30, Vyper −30, Celeste/Kelvin −25, Rem/Billy/Solomon/Baba/Violet −20); the wiki's "Crit Bonus Scale" list is identical | [file]; [wiki: Weapon Damage] |
| how the per-hero bonus applies | scales the bonus part (−20% turns 1.65 into 1.52). Alternatives "add" (1.45) or "multiply" (1.32) kept as options. Setting `HERO_CRIT_BONUS_RULE` = "scale_bonus" | [wiki: Weapon Damage] |
| target's headshot reduction | hero-data.json `CritDamageReceivedPercent`: Seven 55, Mo & Krill 20, Silver (Transformed) 20, Rem 10, Viscous 10 (an earlier version of this page wrongly said all 0); the wiki's "Crit Reduction" list is identical. Scales the bonus part. Calculator option `--target-crit-reduction` (Seven: 1 + 0.65 × 0.45 = 1.29) | [file]; [wiki: Weapon Damage, Damage Resistance] |
| cannot crit | wiki: Deadman Danny, Graves, Paige (Paige still procs headshot items); Viscous and Yamato alt-fires. Files: `Weapon.CanCrit` false for Deadman Danny and Paige only; Graves has `CanCrit` true. Conflict kept; the calculator follows the file | [wiki: Weapon Damage] vs [file] |
| item headshot bonus damage (Headshot Booster 45, Headhunter 75 +4/boon) | flat bonus on one headshot every 8-9 s | [text], not modelled |

### 1.8 Falloff

```
t       = (distance − FalloffStartRange) / (FalloffEndRange − FalloffStartRange), clamped to 0..1
t'      = t ^ (ln FalloffBias / ln 0.5)
scale   = FalloffStartScale + (FalloffEndScale − FalloffStartScale) × t'
```

- Ranges, scales and bias are per hero in hero-data.json `Weapon` [file] (Haze 20 → 46 m, Holliday 20 → 58 m;
  scale 1.0 → 0.1 and bias 0.5 for every hero). Example: Haze at 30 m, t = 0.385, scale = 0.65.
- Linear from 100% to 10% across the falloff range `[wiki: Weapon Damage]`. `t'` is Source-engine `Bias()`;
  with bias 0.5 it is the same straight line `[inferred]`. Setting `FALLOFF_CURVE` = "linear". Test S9.
- Long Range / Sharpshooter (`BonusAttackRangePercent`) are listed, not applied to the falloff ranges.

## 2. Spirit damage

### 2.1 Spirit Power

```
SP = (boons × LevelScaling.TechPower + Σ item Spirit Power + Spirit investment) × (1 + Σ Spirit Power % / 100)
```

| part | source | tag |
|---|---|---|
| per boon | hero-data.json `LevelScaling.TechPower` (1.1 for most; Haze 0.5, Mo & Krill 0.6, Ivy 1.2, Kelvin/Sinclair/Viscous 1.3, Grey Talon 1.6); api `MODIFIER_VALUE_TECH_POWER` agrees | [file] |
| base Spirit Power | no hero field; taken as 0 | [inferred] |
| item Spirit Power | Innate keys `TechPower`, `SpiritPower`, `SpiritPowerInnate` (Extra Spirit 10, Improved Spirit 18, Boundless Spirit 30) | [file] |
| Spirit investment | item-investment-data.json `Spirit[].Bonus` (7, 11, 15, 19, **38** at 4,800, ... 100); flat SP per patch 2025-11-21 "+20 Spirit Power at 4800 souls spent" and localization "Spirit Power Increases" | [file] value, [text] unit |
| Spirit Power % | Innate key `TechPowerPercent` (Boundless Spirit 15) [file]. Multiplies the **total** current Spirit Power (boons + items + investment), at all times; several % sources multiply with each other; flat SP from all sources goes into one pool. Setting `SPIRIT_PERCENT_APPLIES_TO` = "total" (record: exact at 8 of the 13 samples holding a Spirit Power % item, 0 with "items_only"). S6 would only confirm it | [wiki: Spirit Power] (read 2026-12-13); [record] |

### 2.2 Damage per cast

```
damage = (Value + Σ upgrade Value deltas) + (k + Σ upgrade Scale deltas) × SP
```

- ability-cards.json: each ability's `Info*` props with `Type: "tech_damage"` carry `Value` and
  `Scale: {Type: "spirit", Value: k}` [file]. The tooltip form "(+k×Spirit Power)" [text] says the scaling is
  `k × SP` added to the base; the wiki states the same linear formula with worked examples, for items too
  (Tesla Bullets 33 + 0.19 × SP), and warns the in-game coefficient is rounded to one decimal `[wiki: Spirit
  Power]`. Every scaling type (boon, Spirit Power, weapon damage, melee) is coefficient × stat added to the
  base `[wiki: Scaling]`.
- Upgrades: ability-cards.json `Upgrades[0..2]` = T1..T3 [file]. A number is added to the base
  (Infernus Concussive Combustion 125, T1 `Damage: 100` → 225) `[inferred]`. A
  `{Value, Scale}` delta adds to the base and **adds** to `k` (Concussive Combustion T3 "+0.4" → k 1.375)
  `[inferred]`, setting `UPGRADE_SCALE_DELTA`, test S8. The wiki does not settle this: hero pages say only
  "improved Spirit scaling" with no number (checked 2026-12-13).
- Props named "Damage Per Second" / `DPS` are per second (Seven Lightning Ball 75 + 0.5×SP per second); total
  damage depends on duration and how long the target stays in the effect: not modelled.
- `Scale Type: "power_increase"` adds `k × boons` [file] (used by some item and ability numbers).
- Abilities whose damage scales with weapon damage (`Scale Type` `weapon_damage_increase`, e.g. Haze Fixation)
  are listed as "not modelled". The wiki: they scale on the **bonus** weapon damage stat (items + Weapon
  investment), not on base weapon damage; Paradox's Kinetic Carbine is the exception (scales on base weapon
  damage, deals spirit damage). Ability crits use their own bonus instead of +65%: Kinetic Carbine 14%, Ira
  Domini 30%, Assassinate 20% `[wiki: Weapon Damage]`.
- Spirit amps (Mystic Vulnerability-type debuffs on the target excepted, see 3.3), Spirit damage % on the
  attacker, Mystic Burst, Spirit Burn, Echo Shard etc.: not modelled.
- Cooldown: `Headers.AbilityCooldown` [file] plus upgrade `AbilityCooldown` deltas `[inferred]`. Cooldown
  reduction stacks diminishingly (patch 2024-07-18) [text]; the curve is `1 − Π(1 − Cᵢ)` `[wiki: Ability
  Cooldown]` (same form for ability duration and range; rules in `timers.md` §2). Not applied by the
  calculator.

## 3. Effective health

### 3.1 Max health

```
base_hp   = MaxHealth + boons × LevelScaling.MaxHealth
max_hp    = (base_hp + Σ Bonus Health + hp_base × (Vitality investment % + Σ Base Health %)/100)
            × (1 + Σ Max Health % / 100)
hp_base   = base_hp (starting + boon health [wiki: Health]; alternative: MaxHealth only)
```

The wiki states it as `Max HP = (base + boons × HP/boon) × (1 + vitality %) + bonus HP` `[wiki: Health]`,
which is the same thing.

| part | source | tag |
|---|---|---|
| `MaxHealth`, `LevelScaling.MaxHealth` | hero-data.json (Abrams 760, +51/boon); identical to api `starting_stats.max_health` and `MODIFIER_VALUE_BASE_HEALTH_FROM_LEVEL` for all 45 heroes | [file] |
| Bonus Health | Innate key `BonusHealth` (Extra Health 210, Fortitude 375) | [file] |
| Vitality investment | item-investment-data.json `Vitality[].Bonus` (9, 12, 15, 20, **38** at 4,800 ... 66); "% of base HP" per patch 2026-03-21 ("reverted back to % base hp increase") and 2026-04-30 ("9/12/15/20/38/42/46/50/56/62%") | [file] value, [text] unit |
| what "base HP" means (with or without boons) | with boons; flat item HP added after, unscaled. Setting `VITALITY_BASE` = "with_boons" (record: `max_health` exact at 251 samples, 45 with level-1 base) | [wiki: Health]; [record] |
| hidden health lines on items (e.g. Improved Spirit's +75 not shown in its tooltip) | not counted in max health (record: 251 exact without them, 211 with). Hidden resist and cooldown lines are not measured by the record. Setting `COUNT_HIDDEN_STATS` | [record] |
| Base Health % | Colossus `BonusBaseHealth` 25, label "Base Health %" | [file], same base as above [inferred] |
| Max Health % | Glass Cannon `MaxHealthLossPercent` −13, applied to the final total | [file], [inferred] |

### 3.2 Resists

```
resist_total = 1 − Π (1 − r_i)        over every source i              (multiplicative [wiki])
sources: hero base (hero-data `BulletResist` / `TechResist`: Baba −4/+8, Pocket −15 spirit),
         innate growth = boons × LevelScaling.BulletResist / TechResist (Dynamo 0.625, Bebop 0.3 bullet;
         Kelvin 0.625, McGinnis 0.35 spirit) + SP × SpiritScaling.BulletResist / TechResist (Venator 0.122
         each), the two added into one source,
         item Innate `BulletResist` / `TechResist` (Bullet Resilience 35, Spirit Resilience 30)
```

All source values are `[file]`. Resists multiply `[wiki: Damage Resistance]` (40% and 20% → 52%; setting
`RESIST_STACKING`, test S2 can confirm). Boon and spirit-scaled innate resists add to each other
`[wiki: Damage Resistance]`; that the hero base value is a separate factor is `[inferred]`. The patch note
2026-05-22 "Total Damage Reduction debuffs now stack diminishingly rather than additively" [text] is about
damage-reduction debuffs (Inhibitor), not resists. No resist cap is in the data or on the wiki (`RESIST_CAP`
None).

### 3.3 Shred (resist reduction on the target)

```
R             = 1 − Π (1 − r_i)          target resists, stacked
S             = 1 − Π (1 − s_j)          shreds (as positive sizes), stacked separately the same way
target_resist = R − S                    can go below 0: −30% resist = 130% damage taken   [wiki]
damage_taken  = damage × (1 − target_resist)
```

Worked example from the wiki: 40% and 20% resist → 52%; 25% and 20% shred → 40%; 52% − 40% = 12%
`[wiki: Damage Resistance]`. Setting `SHRED_MODEL` = "subtract_stacked". The older options stay:
"negative_source" (`1 − (1 − R)(1 + s)`) and "subtract" (shreds summed, then subtracted). The Mid Boss takes
shred at 50% effect `[wiki: Midboss]`; not modelled.

- Shred values: Bullet Resist Shredder `BulletArmorReduction` −10, Mystic Vulnerability and Escalating
  Exposure `TechArmorDamageReduction` −8 [file]. They are flagged `ConditionallyApplied` [file]: they need a
  spirit-damage hit first [text].
- How shred meets resist, and that resist can go below 0 (shred as a damage amp on an unarmoured target):
  `[wiki: Damage Resistance]`, as above. Test S3 can confirm.
- The calculator assumes your own shred is on the target for its "vs target" numbers
  (`ASSUME_OWN_SHRED_ON_TARGET`), and takes the target's resist from `--target-bullet-resist` /
  `--target-spirit-resist`.
- Armor Piercer ignores Bullet Resist, Tankbuster ignores Spirit Resist [text]; not modelled.

### 3.4 Effective health

```
EHP_bullet = max_hp / (1 − bullet_resist)  +  barrier / (1 − bullet_resist)
EHP_spirit = max_hp / (1 − spirit_resist)  +  barrier / (1 − spirit_resist)
```

- `HP / (1 − resist)` is the definition of effective health `[inferred]`: the raw damage needed to kill you.
- Barriers: whether resists reduce damage to a barrier is `[unknown]` (setting `BARRIER_REDUCED_BY_RESIST`,
  test S12). Barrier decay: api modifier `modifier_barrier_tracker` `DecayPause 5`, `DecayRate 60`,
  `TickRate 0.5` [file]. Item barriers (Grit, Weapon Shielding, Divine Barrier...) are triggered and are
  not modelled; `--barrier N` adds a flat barrier.
- Melee resist (`MeleeResistPercent`) is listed, not used.
- Healing during the fight (regen, lifesteal) is not part of EHP.

## 4. Healing and lifesteal (as far as the data states)

```
heal_from_bullets = bullet damage dealt × Σ Bullet Lifesteal % × HeroBulletLifestealEffectiveness
heal_from_spirit  = spirit damage dealt × Σ Spirit Lifesteal % × HeroSpiritLifestealEffectiveness
vs non-heroes:      × lifesteal_bullet_non_hero_multiplier 0.6 / lifesteal_ability_non_hero_multiplier 0.4
```

- Lifesteal %: Innate keys `BulletLifestealPercent`, `AbilityLifestealPercentHero` [file] (Leech 30/30).
- `HeroBulletLifestealEffectiveness` / `HeroSpiritLifestealEffectiveness` per hero [file] (Rat King 0.75).
- Non-hero multipliers: convars.json [file].
- Multiple sources stack "diminishingly" (patches 2024-10-10, 2025-04-04) [text]; the curve is
  `total = 1 − Π(1 − Lᵢ)`, bullet and spirit lifesteal computed separately `[wiki: Lifesteal]` (worked
  example: 22% + 30% → 45.4%). The calculator sums them (`LIFESTEAL_STACKING`), which overstates two or more
  sources; the setting should become multiplicative. The wiki's non-hero rates (60% bullet, 40% spirit) and
  Rat King's 75% agree with the file values above.
- Regen: hero `BaseHealthRegen` + item `BonusHealthRegen` [file]; out-of-combat regen listed separately.
- Anti-heal: magnitudes are in `healing_and_antiheal.md` [text/file]. Different sources multiply
  (`1 − Π(1 − Rᵢ)`), the same source does not stack, Healbane from several players diminishes; net incoming =
  amps − reductions; heal × (1 + net incoming) × (1 + outgoing amps, summed) `[wiki: Healing]`. Not modelled
  in the calculator.

## 5. Investment bonuses (souls spent per category)

```
spent[slot] = Σ cost of owned items in that slot           (an upgrade counts its own full cost)
bonus[slot] = Bonus of the highest GoldThreshold ≤ spent   (step function)
```

| souls spent | Weapon (% weapon dmg) | Vitality (% base HP) | Spirit (flat SP) |
|---|---|---|---|
| 800 | 9 | 9 | 7 |
| 1,600 | 12 | 12 | 11 |
| 2,400 | 15 | 15 | 15 |
| 3,200 | 18 | 20 | 19 |
| **4,800** | **46** | **38** | **38** |
| 6,400 | 54 | 42 | 45 |
| 8,000 | 62 | 46 | 52 |
| 11,200 | 74 | 50 | 59 |
| 16,000 | 86 | 54 | 66 |
| 22,400 | 100 | 60 | 75 |
| 28,800 | 115 | 66 | 100 |

- Values: item-investment-data.json `ItemInvestments` [file]; same in api `cost_bonuses` [file]; the wiki's
  table is identical. Units [text] (section 1.2, 2.1, 3.1), confirmed `[wiki: Items]`. Slots: `Weapon`,
  `Armor` = Vitality, `Tech` = Spirit [file].
- Step function, no interpolation `[record]`: exact 260 / 199 / 251 of 324 (spirit power / weapon % / max HP)
  as a step, 218 / 176 / 215 interpolated (setting `INVESTMENT_INTERPOLATE` = step). The measured step can lag a
  purchase by up to about a minute (an item's own stats show at once, its investment step later).
- Weapon investment and item weapon damage add `[record]` (section 1.2).
- An upgrade counts its full cost: you pay the difference `[record]` (net-worth test over the three local match
  records, `calc/record_check.py --upgrades`; see economy_and_slots.md), so the total paid equals the upgrade's
  cost. Sold items stop counting `[wiki: Items]`.
- `PercentOnGraph` is a UI value `[inferred]`.
- Practical consequence `[inferred from the table]`: the step from 3,200 to 4,800 is the biggest single gain in
  every category (Weapon +28 points). An item that crosses 4,800 in its category gets that gain on top of its
  own stats, which is why "boring" items sometimes beat flashy ones in the calculator.

## 6. Levels and boons

```
boons = number of rows in soul-unlock-data.json with PowerIncrease = true and RequiredSouls ≤ souls earned
level = boons + 1 (level 1 at 0 souls, level 36 at 48,600)
stat(boons) = base stat + boons × LevelScaling.<stat>
```

- soul-unlock-data.json: 36 rows, `RequiredSouls` 0, 200, 500, 900 ... 48,600; every row after the first has
  `PowerIncrease: true` [file]. api `level_info` has the same thresholds [file].
- `LevelScaling` per hero [file]: `MaxHealth`, `BulletDamage`, `TechPower`, `LightMeleeDamage`,
  `HeavyMeleeDamage`, and for a few heroes `BulletResist`, `TechResist`, `BulletDamageAltFire`,
  `BonusAttackRange`. `DPS` / `SustainedDPS` in `LevelScaling` are derived values, used as checks.
- Linear growth per boon `[file-matched]` (DPS per boon matches for all 45 heroes).
- Souls *earned* (not spent) drive boons [text: soul-unlock thresholds are "RequiredSouls"]. The calculator
  defaults souls earned to the cost of the listed items when `--souls` is not given `[inferred]`.
- `SpiritScaling` per hero [file]: stats that grow with Spirit Power (Venator resists, Haze clip, Warden fire
  rate, Grey Talon move speed and bullet damage). Applied as `stat += SP × SpiritScaling.<stat>` `[file-matched]`
  for DPS.

## 7. What the calculator does not model

Conditional, triggered, active and proc effects of items (shown per item as "not modelled: ..."); Enhanced and
Corrupted item variants; ability durations, DoT totals, CC; cooldown reduction, ability range/duration;
weapon-scaled ability damage; melee; move speed; team auras; healing over a fight; anti-heal; the
diminishing curves for move speed and damage amps (lifesteal and CDR now have a wiki formula, not yet in the
calculator); resist cap; spin-up time; burst-fire timing
within a clip; Armor Piercer / Tankbuster ignoring resists.

---

## Sandbox test sheet

Each test takes a few minutes in the in-game Sandbox / Hero Testing mode (free souls, target dummies). Read
the hero **stat panel** (shop screen, the stats list: Bullet Damage, Fire Rate, Bullet Resist, Spirit Power,
Max Health, Bullet Lifesteal...) or the **damage number** that pops on a dummy. Dummies have 0 resist by
default: convars `citadel_hero_testing_dummy_bullet_resist` / `_spirit_resist` = 0 [file]; some tests need
those raised (Hero Testing menu, or the console if it allows). Shoot dummies from closer than 15 m (the falloff
start is about 20 m for most heroes) unless the test says otherwise. Write the result into the matching setting at the top of
`calc/deadlock_calc.py` and into this page (change the tag to `[tested <date>]`).

Ordered by how much the answer changes buy decisions. Each test has a **Status** line (2026-12-12): "settled
by the wiki" means the wiki states the answer and the calculator uses it (the test would only confirm it);
"still worth doing" means nothing settles it yet.

**S1. Weapon Damage % from items vs investment: add or multiply?** (`WEAPON_DAMAGE_STACKING`)
Status: settled by match records (2026-12-13, `[record]`: measured `weapon_power` is the plain sum, 144 vs 79 of
250 samples); the wiki's single Bonus Weapon Damage multiplier makes that "additive". The test would only
confirm it on a dummy's damage number.
Hero: Holliday (single bullet, 19.7 base, no spirit scaling). With no items, shoot a dummy's body and note the
damage number D0. Buy only Glass Cannon (Weapon T4, 6,400: +85% Weapon Damage, and 6,400 spent → +54%
investment). Shoot again: D1. Do not level between the two shots.
- D1/D0 ≈ 2.39 → additive (1 + 0.85 + 0.54). Keep "additive".
- D1/D0 ≈ 2.85 → multiplicative (1.85 × 1.54). Set "multiplicative".
- Anything else: the investment is not % weapon damage, or Glass Cannon's % is applied differently; note it.

**S2. Two resist items: add or multiply?** (`RESIST_STACKING`)
Status: settled by the wiki (multiply; *Damage Resistance*).
Hero: any with 0 base resist and no resist growth (not Dynamo, Bebop, Kelvin, McGinnis, Venator, Pocket).
Buy Bullet Resilience (35%). Read Bullet Resist in the stat panel (expect 35%). Add Bullet Resist Shredder
(+9%). Read again.
- 44% → additive. 41% (40.85) → multiplicative.
- Repeat for spirit: Spirit Resilience (30%) + Mystic Vulnerability (+8%): 38% additive, 35.6% multiplicative.
- If the panel number disagrees with damage taken, trust damage taken (needs a second player; optional).

**S3. Shred against resist, and below zero** (`SHRED_MODEL`)
Status: settled by the wiki (shreds stacked separately, then subtracted; can go below 0; *Damage
Resistance*). With one shred source, "subtract_stacked" gives the same ratio as "subtract" (≈1.14 in (b)).
Hero: Holliday. Buy Mystic Shot (its proc deals spirit damage every 8 s) and Bullet Resist Shredder (−10%
bullet resist on spirit damage, 8 s). (a) Dummy at 0 bullet resist: shoot once right before the Mystic Shot
proc lands and once right after; ratio after/before (bullet hits only) ≈ 1.10 → resist goes negative and
amplifies; ≈ 1.00 → floored at 0. (b) Set the dummy to 30% bullet resist and repeat:
- ratio ≈ 1.10 (0.77/0.70) → shred stacks like a negative resist source ("negative_source", multiplicative).
- ratio ≈ 1.14 (0.80/0.70) → subtracted after stacking ("subtract").
- ratio ≈ 1.04 (0.73/0.70) → shred multiplies the resist (30% × 0.9); add a new option.

**S4. Headshot multiplier and the per-hero crit bonus** (`HEADSHOT_MULTIPLIER`, `HERO_CRIT_BONUS_RULE`)
Status: settled by the wiki (1.65, "scale_bonus", target crit reduction scales the same part; *Weapon
Damage*).
Hero A: Holliday (`CritDamageBonusPercent` 0). Shoot a dummy's body, then its head, at close range. Ratio
head/body: 1.65 → patch note is right; 1.25 → the convar is right; other → note it.
Hero B: Billy or Rem (`CritDamageBonusPercent` −20). Same test. With M = 1.65:
1.52 → "scale_bonus"; 1.45 → "add"; 1.32 → "multiply".

**S5. Investment: units, base, step** (`VITALITY_BASE`, `INVESTMENT_INTERPOLATE`)
Status: settled. (a) and (b) by the wiki (% of base HP with boons; flat SP; *Health*, *Items*) and (a) by match
records too; (c) step, not interpolated, by match records (2026-12-13, `[record]`, section 5). The test would
only confirm it.
(a) Hero: Holliday at a known level (note boons = level − 1). Note Max Health H0. Buy Extra Health (+210,
800 Vitality → +9% base HP). New H1. With 10 boons (base 740 + 45/boon):
H1 − H0 ≈ 317 → 9% of base with boons; ≈ 277 → 9% of level-1 base; ≈ 219 → flat +9.
(b) Note Spirit Power. Buy Extra Spirit (+10, 800 Spirit → +7). +17 → flat SP investment.
(c) Step: own exactly 4,000 souls of Weapon items (Extended Magazine 800 + any 3,200 Weapon item). The
investment bar / stats show +18% (step) or about +32% (interpolated).

**S6. Spirit Power % (Boundless Spirit)** (`SPIRIT_PERCENT_APPLIES_TO`)
Status: settled by the wiki (2026-12-13: "total"; % sources multiply each other and apply to current total
SP; *Spirit Power*) and by match records (`[record]`, 8 vs 0 of 13 samples). The test would only confirm it.
Hero: any. Note SP0 (boons only). Buy Boundless Spirit (+30 SP, +15%, and 6,400 Spirit → +45 SP). Read SP1.
SP1 = (SP0 + 75) × 1.15 → "total"; SP1 = SP0 + 75 × 1.15 → "items_only".

**S6b. Anti-heal stacking** (not in the calculator yet; needs a second player or a bot that heals)
Status: settled by the wiki (different sources multiply, so 39% below; same source does not stack; *Healing*).
Apply Healbane (−35%) and Toxic Bullets (−40%) to a target healing a known amount (Healing Rite, Extra Regen).
Healing left: 39% (0.65 × 0.60) → multiplicative; 25% → additive; 60% → strongest only. This decides
whether a second anti-heal item is worth buying.

**S7. Two Fire Rate items** (`FIRE_RATE_STACKING`)
Status: settled by the wiki (bonuses add; *Fire Rate*).
Hero: Vyper (14.29 shots/s). Buy Rapid Rounds (+9%) and Frenzy (+15%). Read shots per second in the stat
panel: 17.71 → additive; 17.91 → multiplicative.

**S8. Ability upgrade that adds spirit scaling** (`UPGRADE_SCALE_DELTA`)
Status: still worth doing; the wiki shows only "improved Spirit scaling" without numbers (checked
2026-12-13). Same as `timers.md` §5 test 2.
Hero: Infernus with Concussive Combustion T1 and T2. Buy Extra Spirit + Improved Spirit for some SP (read it).
Hit a dummy with the ultimate: expect 225 + 0.975 × SP. Take T3 ("+0.4" scaling) and repeat:
225 + 1.375 × SP → "add"; 225 + 0.4 × SP → "replace".

**S9. Falloff curve** (`FALLOFF_CURVE`)
Status: settled by the wiki (linear 100% to 10%; *Weapon Damage*).
Turn on `citadel_hero_falloff_guides` (Hero Testing menu) [file]. Hero: Holliday. Shoot a dummy at the
start range and exactly half-way between start and end. Ratio ≈ 0.55 → straight line (bias 0.5);
other → note the ratio and distance.

**S10. Clip rounding** (`CLIP_ROUNDING`)
Status: still worth doing.
Hero: Apollo (clip 15). Buy Extended Magazine (+30% → 19.5). Ammo counter 20 → "round"; 19 → "floor".

**S11. Two lifesteal sources** (`LIFESTEAL_STACKING`)
Status: settled by the wiki (2026-12-13: multiplicative, 1 − Π(1 − Lᵢ); *Lifesteal*). The test would only
confirm it; the calculator's additive default should change.
Buy Bullet Lifesteal (15%) and Frenzy (10%). Read Bullet Lifesteal in the stat panel. 25% → additive;
23.5% → multiplicative (the wiki's rule; the panel may round to 23 or 24).

**S12. Barriers and resist** (`BARRIER_REDUCED_BY_RESIST`, needs a second player)
Status: still worth doing.
With Bullet Resilience (35%) and Weapon Shielding's barrier up, have a friend shoot you a known number of
times. If the barrier loses 35% less than the raw damage, resists apply to barriers.

**S13. Pellets with HitOnceAcrossAllBullets** (quick check of a [file-matched] reading)
Status: still worth doing (the wiki says spread weapons apply rules per pellet except Drifter, Rain of
Arrows and Split Shot, which fits but does not answer it for Baba).
Hero: Drifter (3 pellets × 20.9, flag true). Shoot a dummy point-blank: one number of about 21 per shot →
one pellet counts (matches the file's DPS); about 63 → all pellets count, and Drifter / Baba DPS in the files
is understated.

**S14. Does item damage trigger Celeste's Light Eater?** (not in the calculator; added 2026-12-12)
Status: still worth doing. The wiki says the bonus fires on each of Celeste's bullet hits and on light and
heavy melee during the 8 s debuff; it says nothing about item damage.
Hero: Celeste with Torment Pulse (and, separately, Mystic Shot or Tesla Bullets). Flare a dummy with Light
Eater, then stand next to it without shooting while Torment Pulse ticks. A second damage number of about
15 (+0.34 × SP) on each pulse → item damage triggers it; only the pulse number → it does not. Repeat with
the item proc riding on a bullet (Mystic Shot) to see whether the proc adds a second trigger.

**S15. Headshot multiplier against troopers** (not in the calculator)
Status: still worth doing. Convar `citadel_trooper_crit_multiplier` 1.5 [file] vs the wiki's 1.65.
Hero: Holliday. Shoot a trooper's body, then its head, at close range in Sandbox. Ratio 1.5 or 1.65.
