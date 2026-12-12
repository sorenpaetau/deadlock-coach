# Macro: how a match works as a system

Game build 6913 (2026-12-11). Tags: `[file]` = json field in `data/deadlock-data/data/json`; `[text]` =
`localizations/english.json` string or a dated patch note in `changelogs/raw/`; `[inferred]` = my reading or
arithmetic; `[unknown]` = not found; `[wiki: Page]` = stated on that Deadlock Wiki page (CC BY-NC-SA 4.0,
paraphrased; read 2026-12-12, see [wiki_lookups.md](wiki_lookups.md)). Facts only, no advice. Log:
`logs/2026-12-12_macro.md`.

Conventions:
- "Gold" in the files = souls. Internal names: `npc_boss_tier1` = Guardian, `npc_boss_tier2` = Walker,
  `npc_barrack_boss` = Base Guardian, `destroyable_building` = Shrine, `npc_boss_tier3` = Patron,
  `npc_super_neutral` = Mid Boss, neutrals = "Haunts", `idol` / `crate` convars = Soul Urn, `koth` = Unstable Rift.
  `[file]` + `[text]` for the name mapping (LocUnitName, kill-feed and patch-note strings).
- `npc-data.json` lengths are metres (deadbot converts). `misc-data.json` and `convars.json` radii are engine
  units; ×0.0254 gives metres `[inferred]` (checked: 1653.54 u = 42 m, matches the 2026-11-26 note).
- Times in `[file]` are seconds unless the field says minutes.
- Related pages: item costs, sell ratio, boon thresholds and flex slots are in
  [economy_and_slots.md](economy_and_slots.md). They are linked, not repeated.

## Lanes and objectives, overview

| fact | value | tag |
|---|---|---|
| Lanes | 3 named: York (yellow), Broadway (blue), Greenwich (green); a 4th "Purple" appears in chat strings | [file] `LaneInfo`, [text] chatwheel |
| Order per lane (outside in) | Guardian → Walker → Base Guardians (a pair) → Shrine; two Shrines per base, then the Patron | [text] kill-feed / chatwheel strings, patch notes |
| Shrine gate | Shrines are invulnerable until one pair of Base Guardians is destroyed | [text] 2026-05-22 |
| Win condition | Destroy the enemy Patron (two phases) | [text] `guide_the_map_core_alt_desc`, `Objective_*_T3_*` |
| Patrons | Amber = "Hidden King", Sapphire = "Archmother" | [text] `npc_male_patron`, `npc_female_patron`, `Objective_Team1/2_T3` |

### Objective stats `[file]` (npc-data.json)

| objective | HP | resists | damage | other |
|---|---|---|---|---|
| Guardian | 5,500 | 10% bullet | gun 16 dmg × 5/s; `PlayerDPS` 116, `TrooperDPS` 35 | `PlayerDamageResistPct` −25, `TrooperDamageResistPct` 42.5 (meaning of sign [unknown]) |
| Walker | 6,000 / 9,000 / 12,000 for the 1st / 2nd / 3rd Walker your team loses | 35% bullet; ranged armour: bullet resist ramps to 100% for attackers 30.5–50.8 m away; +0/0/0/20/30/40/50% resist by number of nearby enemies (`NearbyEnemyResist`) | melee 300 + 10% max HP; stomp 350 + 15% max HP, 2 s stun; rocket barrage 6 × 200 (5 m), fire 25 DPS 5 s, −10% bullet/spirit resist debuff | aura to friendly heroes within 28 m: +15% bullet and +15% spirit resist |
| Base Guardian | 4,000 | 20% bullet; backdoor bullet resist 40%, −20% per nearby enemy hero | gun 8 × 5/s; `PlayerDPS` 116 | |
| Shrine | 5,000 first, 10,000 second (`MaxHealthGenerator`, `...Second`) | 20% bullet; backdoor bullet resist 60%, −20% per nearby hero; invulnerable inside 11.4 m vs players (`RangedArmorModifier.InvulnRange`) | | `MaxHealthFinal` 8,775: meaning [unknown] |
| Patron phase 1 | 12,000, +250/min from minute 20 | | laser 4.5 s, CD 10 s; laser ground 4% max HP DPS | `Phase1Modifier` = UNKILLABLE (it transforms instead of dying) |
| Patron phase 2 | 12,000, +450/min (`GrowthStartTimeInMinutes` 1: start reference [unknown]) | | laser 3 s, CD 12 s; damage pulse 75 to 3 targets within 19 m | out-of-combat regen 120 HP/s after 20 s; `DefenderInPitInvulnerable` modifier |

Notes:
- Walker HP order matches "escalating health after each one dies" `[text]` 2025-11-27; rescaled to
  6000/9000/12000 on 2026-03-06 `[text]`.
- Shrine 5000/10000 matches 2026-03-06 `[text]` ("easier to kill for the first one and harder for the second").
- Patron defenders in the pit: 50% damage reduction with one defender, 100% with two or more, after 2 s in pit
  `[text]` 2025-12-17. Convar `citadel_boss_tier_3_damage_reduction_no_troopers` 0.2 `[file]`.
- Patron first death (transform) is a constant 12 s `[text]` 2025-09-04.
- `ShrineAttackHealthLossPerAttack` 0.15 and `ShrineAttackMinTimeBetweenAttacks` 10 on the Patron `[file]`:
  meaning [unknown].

### Resist decay over time `[text only]`

| objective | resist vs damage | source |
|---|---|---|
| Guardian | +50% at 0:00 → −50% at 12:00 | patch 2026-05-22 |
| Walker | +65% at 0:00 → −65% at 18:00 | patch 2026-03-06 |

No decay curve is in the json `[file: absent]`. What the files do have is the trooper side `[file]` (`trooper_*`):

| trooper vs | DPS | resist |
|---|---|---|
| Guardian | 14.4 → 54 over 0–600 s | |
| Walker | 24 → 84 over 0–1200 s | 80% |
| Shrine | 50 | |
| Patron | 50 | 50% |
| Players | 30.8 | −25% |
| Troopers | 35 (medic 45) | 42.5% |

Plus `ObjectiveParams.TrooperObjectiveDamageBonus`: +0% at 600 s → +25% at 1800 s `[file]`. Patch 2026-11-29
says this does not apply to the Patron `[text]`.

### Backdoor protection `[file]`

| field | Guardian | Walker | Base Guardian | Shrine | Patron |
|---|---|---|---|---|---|
| `BackDoorProtectionRange` (m) | 30 | 55 | 50.8 | | |
| Damage from players mitigated | 65% | 65% | 65% | | 65% |
| Regen while protected (HP/s) | 65 | 65 | 65 | | 75 |
| Activation time | 10 s | | | | |
| Bullet resist (backdoor modifier) | | | 40% −20%/hero | 60% −20%/hero | |
| `EnemyTrooperProtectionRange` (m) | | | 40 | 40 | 40 |

- `[inferred]` Protection is on when no enemy troopers are within range (the 2024-10-24 note talks about
  troopers approaching; the field `EnemyTrooperProtectionRange` is 40 m).
- Protection lingers 14 s after troopers leave `[text]` 2026-05-22 (was 20 s). Not in the files.

### What destroying each objective gives

| objective | total souls | split | other effect | tag |
|---|---|---|---|---|
| Guardian | 1,375 | 40% to nearby heroes (including anyone who damaged it in the last 20 s), 60% evenly to all 6 | | [file] `Tier1GoldKill`, `NearPlayerSplitPct`, convar `citadel_recent_boss_damage_for_assist_time` 20; split rule [text] 2025-06-17 / 2026-11-29 |
| Walker | 3,675 | same | +1 flex slot per Walker (3 total) | [file] `Tier2GoldKill`; flex [text], see economy_and_slots.md |
| Base Guardians (pair) | 1,000 | same [inferred] | Shrines become vulnerable; a zipline-boosted trooper wave spawns; zipline +140% in that lane | [file] `BaseGuardiansGoldKill`; effects [text] 2026-05-22, 2026-03-06, 2025-07-04 |
| Shrine | 2,000 | same [inferred] | that lane's troopers become super troopers (HP ×1.4, damage +60%, bounty ×0.85); mid lane upgrades when either Shrine dies | [file] `ShrinesGoldKill`, `ShrinesDownBuffModifier`, convar `citadel_super_trooper_gold_mult`; [text] 2026-02-12, 2026-03-06 |
| Patron phase 1 | 0 | | enemy heroes' current respawn timers −20 s, not below 10 s | [file] `PatronPhase1GoldKill`, convars `citadel_tier3_phase1_kill_respawn_reduction` 20 / `_limit` 10 |
| Patron phase 2 | game ends | | | [text] |

`[inferred]` arithmetic for the 40/60 split (6 players a side):
- Walker, solo kill: 1,470 + 3,675×0.6/6 = 1,470 + 367.5 = **1,837.5** to the solo player, 367.5 to each teammate.
- Guardian, solo kill: 550 + 137.5 = **687.5**; teammates 137.5.
- Orbs: `citadel_no_orbs_on_objective_kill` True `[file]`. Objective souls are paid directly.

## Trooper waves

| fact | value | tag |
|---|---|---|
| First wave | 0:16 | [file] `citadel_trooper_spawn_initial` 16 |
| Wave interval | 30 s until 20:00; 25 s from 20:00; 20 s from 35:00 | [file] `citadel_trooper_spawn_interval_*` |
| Troopers per squad | 4 | [file] `citadel_trooper_squad_size` |
| Troopers per lane per wave | 4 | [inferred] squad size, plus the 2024-09-17 note "4 times per wave number" |
| Types | normal 300 HP; medic 350 HP; melee 400 HP (60 DPS, charge 25 m) | [file] `trooper_*` |
| Composition per wave | [unknown] (2024-05-23 note: one melee trooper per wave; not in files) | |
| HP after 35:00 | ×1.5 | [file] `citadel_trooper_health_mult` 1.5 at `_gametime` 35 |
| Out-of-combat regen | 7 HP/s | [file] `OOCRegen` |
| Trooper damage to players | ×0.5 scale | [file] `citadel_player_damage_from_trooper_scale` |
| Crit multiplier vs troopers | 1.5 (convar) vs 1.65 for troopers, neutrals and guardians on the wiki; conflict not settled | [file] vs [wiki: Weapon Damage] |
| Souls per trooper | 100 + 2 per minute | [file] `citadel_trooper_gold_reward` 100, `_bonus_per_minute` 2; [text] 2026-06-30 |
| Super trooper souls | ×0.85 | [file] |

### How trooper souls are paid

| rule | value | tag |
|---|---|---|
| Half the bounty | flies up as an orb that can be secured (shot) or denied | [file] `citadel_trooper_instant_gold_ratio_laning` / `_postlaning` 0.5; [text] 2026-06-30 |
| Other half | drops as a ground orb, own team only, vacuumed when a player comes within ~16.7 m (659.4 u) | [file] `dropped_soul_orb` |
| Ground orb lifetime | 18 s, +4 s per minute after 10:00, max 40 s | [file]. Patch 2025-11-21 says +2 s/min [text] |
| Who counts as "near" | within 42 m (1,653.54 u) of the dying trooper | [file] `citadel_bounty_aoe_radius_autoscore`; [text] 2026-11-26 |
| Split between near teammates | each gets 1.00 / 0.54 / 0.36 / 0.25 / 0.20 / 0.16 of the bounty for 1–6 players | [file] `TrooperKillGoldShareFrac` |
| Deny | the denier gets 100% of the orb, the original team 0% | [file] `citadel_deny_denier_percentage` 1, `_denied_percentage` 0 [inferred meaning] |
| Melee kill | autoclaims the orb | [file] `citadel_bounty_allow_melee_autoclaim` |
| Trooper suicide (e.g. into an objective) | 0 souls | [file] `citadel_trooper_suicide_*` 0 |
| Soul-share cap | each player counts for at most 4 trooper deaths per wave | [text] 2024-12-06 |

`[inferred]` Team totals from the split table: 1 player 100%, 2 players 108%, 3 players 108%, 4 players 100%,
5 players 100%, 6 players 96%.

### Medic trooper `[file]` (`trooper_medic.AOEHealthPickup`)

- Drops a health pickup on death. Own team only.
- Heals 13% of missing HP plus 150 (+2/min), over 4 s (8 s and ×1.3 for troopers). Radius 35 m. The heal is
  divided by the number of nearby heroes `[wiki: Healing]`.
- The pickup lasts 18 s, +2 s/min after 10:00, max 40 s.
- DPS grows 3%/min. DPS vs troopers 45.
- Multiple pickups add duration instead of stacking `[text]` 2026-05-22.

## Neutral camps ("Haunts")

| tier | HP | souls (base) | growth | resist (bullet/spirit) | first spawn | respawn | tag |
|---|---|---|---|---|---|---|---|
| Weak (I) | 142 | 43 | +1.5%/min | 55 / 55 | 2:00 | 85 s | [file] |
| Normal / Medium (II) | 354 | 85 | +1.5%/min | 55 / 55 | 5:00 | 280 s | [file] |
| Strong / Hard (III) | 1,246 | 189 | +1.5%/min | 65 / 65 | 8:00 | 320 s | [file] |
| Sinner's Sacrifice (vault) | 500 | 155 | +1.5%/min | immune to spirit, can't be shot | 8:00 | 300 s | [file] |
| Bug / rat camp | 1 | 1 | | | 2:00 | 120 s | [file] `neutral_camp_bug` |

- Sources: `npc-data.json` `neutral_*` (14 families with identical per-tier numbers) and `misc-data.json`
  `neutral_camp_*`.
- HP grows 2.1%/min `[file]` (`citadel_neutral_health_growth_pct_per_min`). Damage grows 0.5%/min `[file]`.
- Sharing: teammates within 800 u (~20 m) share neutral souls. You count as a scorer for 5 s after damaging
  it `[file]` (`citadel_bounty_aoe_radius_neutrals`, `citadel_neutral_scorer_time_window`). The split
  fractions for neutrals are [unknown]; the trooper table may apply.
- Paid instantly in full (`citadel_neutral_gold_ratio` 1) `[file]`. But neutral souls are **unsecured**
  ("Haunted Souls") until they convert, see below `[text]`.
- Camp sizes and the number of camps on the map are [unknown]. Patch 2026-03-06 added two camps of
  "2 Normal, 3 Weak" at the Walkers `[text]`.
- Sinner's Sacrifice is a melee-only timing minigame (3 s, 0.5 s hit window).
  - It hits back for 80 + 1% max HP per hit `[file]` `RetaliateDamage` 80, `RetaliateDamageMaxHealthPercent` 1.
  - It grants 4 permanent buffs on success `[text]` 2025-07-29.

### Unsecured souls `[file]` + `[text]`

| rule | value | tag |
|---|---|---|
| Conversion | secure over time anywhere (no need to visit a dealer) | [file] `citadel_secure_souls_only_at_soul_dealer` False |
| Rate | `citadel_secure_gold_percent` 0.00401 of remaining + `_fixed` 1.28 (+0.08/min growth), `_rate` 1. **Per second**: each second 0.401% of the current unsecured souls plus the flat part (1.28/s, growing) are secured; 1,000 unsecured souls secure at about 6.34/s at 10:00 and 9.34/s at 20:00 | [file]; unit and current values [wiki: Souls]; patch 2025-12-16 describes "0.5% of remaining + 1.6", then +7% on 2026-11-29 [text] |
| Trailing bonus | up to +75% rate at a 20% net-worth deficit vs the enemy average (0.401% becomes up to 0.70175%) | [file] `citadel_secure_gold_behind_max_bonus` 0.75, `_max_delta` 0.2; [wiki: Souls] agrees |
| Spending | unsecured souls can be spent; they are spent after secured souls | [wiki: Souls] |
| On death | unsecured souls drop as a soul bag if ≥ 50 + 5/min; it needs a heavy melee to pick up; it lasts 180 s | [file] `citadel_player_neutral_gold_drop_min`, `citadel_pickup_soulbag` |

## Breakables, crates, golden statues, powerups

| thing | value | tag |
|---|---|---|
| Small soul pickup (crates, jars, vases, lion statues) | 18 + 2/min; drop chance 60% | [file] `small_gold_pickup`, `PowerupDropChance` |
| Heavy (tough) crate | 36 + 4/min; heavy melee only; 100% drop | [file] `big_gold_pickup`, `citadel_breakable_prop_tough_crate` |
| Breakable timings | first spawn 180 s, respawn 165 s (also rows 300/300, 600/165, 300/165) | [file] `BreakableSpawnTimeDesc`; underground tunnels 5:00 / 5 min [text] 2026-09-16 |
| Counts on the map (midtown) | 431 crates (338 at 3:00, 91 at 5:00, 2 at 10:00); 78 heavy crates; 168 golden statues (150 at 3:00); 36 healing snacks | [file] `midtown-metadata.json` |
| Golden statue / powerup breakables | 50% chance to drop a permanent pickup from a 3-card deck | [file] `BreakablePowerupLootParams`, `RollType ECitadelRandomRoll_BreakablePowerupPickup` (statue mapping [inferred]) |

### Permanent pickups `[file]` (lv1 from 0:00, lv2 from 10:00, lv3 from 30:00; weights in brackets)

| pickup | lv1 | lv2 | lv3 |
|---|---|---|---|
| Max health [2] | +15 | +20 | +30 |
| Weapon damage [1] | +3% | +4% | +6% |
| Spirit power [1] | +2 | +3 | +4 |
| Fire rate [1] | +1.5% | +2% | +2.5% |
| Ammo [1] | +3% | +5% | +7% |
| Cooldown reduction [1] | +0.5% | +0.75% | +1% |
| Bullet resist [1] | +0.5% | +1% | +1.5% |
| Spirit resist [1] | +0.5% | +1% | +1.5% |
| Spirit range/radius [0.5] | +0.5% | +0.75% | +1% |
| Move speed [0.5] | +0.1 m/s | +0.2 m/s | +0.4 m/s |

`[inferred]` "+N permanent buffs" in patch notes (Urn +4, Mid Boss +2 each, Sinner's +4) means N draws from
this table.

### Timed powerups (bridges) `[file]` (`citadel_item_powerup_spawner`, `*_powerup_pickup`)

- First spawn 5:00, then every 300 s. Heavy melee to claim. Buff lasts 160 s.
- Values scale from the min to the max between `TimeMin` 5 and `TimeMax` 40 (minutes [inferred]).

| powerup | effect (min → max) |
|---|---|
| Gun | fire rate +12 → +35%; clip +35 → +70% |
| Casting | spirit power +15 → +65; cooldown reduction +12 → +20% |
| Survival | max HP +200 → +750; regen +4 → +40/s |
| Movement | stamina +2 → +4; sprint +1.5 → +4 m/s; zipline speed +40 → +80%; stamina regen +20 → +50% |

- Spawn location on the bridges: `[text]` 2024-07-18.
- `souls_powerup_pickup` ("bounty runes") spawner has `InitialSpawnTime` −1, i.e. disabled `[inferred]`.

## Soul Urn `[file]` (convars `citadel_crate_*` and `citadel_idol_*`) + `[text]`

| fact | value | tag |
|---|---|---|
| Spawns | 10:00, then every 5:00 (10/15/20/25…) | [file] `citadel_crate_spawn_initial_delay` 600, `_respawn_interval` 300; [text] 2026-06-30 |
| Warning | 30 s | [file] `citadel_crate_client_notification_time` |
| Reward | 250 + 70/min to the runner, released as orbs on deposit (an ally who secures them shares) | [file] `citadel_crate_reward_base`, `_time_multiplier`; [text] 2026-06-30 |
| Runner bonus | +35% extra souls. Not on the wiki, which instead says an ally who secures an orb splits it 50/50 with the runner | [text] `golden_idol_bonus_01`; [wiki: Soul Urn] |
| Permanent buffs to runner | 4 | [file] `citadel_idol_cashin_buff_count`; [text] 2026-06-30 |
| Decay | bounty starts draining 45 s after pickup and is gone 45 s later | [file] `citadel_idol_duration_until_decay` 45, `_decay_duration` 45 |
| Favoured / unfavoured side | the trailing team is favoured when the net-worth ratio is past 0.85 (first urn) / 0.9 (later) | [file] `citadel_golden_idol_balance_threshold*`; [text] "+15% first urn, +10% later" |
| Trailing runner bonuses | resists and sprint scale with the deficit | [text] 2026-06-30 / 07-09 |
| Delivery | picked up at one end of the map, delivered to the opposite end. Dropped by melee, stun or death; it stays where dropped. Teleporters and doorways drop it. Runner can't parry | [text] 2026-06-30 |
| `citadel_crate_delivery_overtime_bonus` 50 | meaning [unknown] | [file] |

## Unstable Rift (new objective) `[file]` (convars `citadel_koth_*`, `citadel_koth_cashin`, `KothParams`)

| fact | value | tag |
|---|---|---|
| Spawns | 12:00 ± 60 s, then every 420 s, in a random lane | [file] `_spawn_initial_delay` 720, `_respawn_interval` 420, `_spawn_window` 60 |
| Warnings | in-world effect 60 s before; global announcement 20 s before | [file] `_early_warning_time` 60, `_warning_time` 20; [text] 2026-07-09 |
| Capture | stand in a 20 m circle; 12 s (6 s favoured, 18 s unfavoured); both teams progress, completes when only one team is inside; gives up after 60 s and throws 13 orbs | [file] `KothRadius`, `TotalTimeToCapture*`, `TimeToGiveUp`, `GiveUpOrbs`; [text] 2026-06-04 |
| Reward | 1,260 + 222 per minute after 12:00 souls: 1,482 at 13:00, about 4,150 at 25:00 (recipients [unknown]). The base and the multiplier are [file]; that the multiplier counts minutes after 12:00 is [inferred], because it is the only reading that fits a source's 1,482 figure (see `playbook/situations.md`, "Disagrees with the game files") | [file] `citadel_koth_reward_base`, `_time_multiplier` |
| Rift troopers | 5 (up to 14 when trailing) sent from the rift. HP and damage 100/120/140/160% extra per event; spirit resist 30–45%; melee resist 25%; drop no souls | [file] `citadel_koth_cashin.TrooperModifier`; [text] 2026-06-30, 07-09 |
| Trailing scale | full bonus at a 20% net-worth deficit | [file] `TrailingBonusFullDeficitPercent` 20 |
| Trailing resist | removed | [text] 2026-11-30 |
| Players in the zone | revealed on the minimap | [text] |

## Mid Boss and Rejuvenator

| fact | value | tag |
|---|---|---|
| Spawn | alive at 0:00 (`InitialSpawnDelayInSeconds` 0) | [file]; [text] 2026-05-22 |
| Respawn | 420 s, then −60 s per kill, min 300 s (7 / 6 / 5 min) | [file] `neutral_camp_midboss` |
| HP | 12,500 + 250/min, fixed at spawn time | [file] `StartingHealth`, `HealthGainPerMinute`; [text] 2025-07-29, 2026-11-26 |
| Defence | regen 15/s; 15% bullet resist; 35% status resist; 50% resist-reduction resistance; 50% fire-rate-slow resistance | [file] |
| Damage-resist shield | absorbs 35 + 5/min per second | [file] `ShieldLogic` |
| Gun | 130 DPS | [file] |
| Charge | 156 damage, 0.5 s stun, every 10 s | [file] |
| Bounty | 1,500 + 25/min, split evenly among the killing team: the convar `citadel_super_neutral_gold_reward` is current. The wiki dates a cut from 3,000 (+50/min) to 1,500 (+25/min) to 2026-10-30, so the patch note "base bounty 2000 → 3000" (2026-03-06) is older. Split rule (2025-07-04) | [file]; [wiki: Midboss]; [text] |
| Permanent buffs | +2 to each player of the killing team | [text] 2025-11-21 |
| Roar threshold | 30% HP; shifts with net-worth lead (10% when behind 15%, 60% when ahead 15%) | [text] 2026-11-26, 11-29 |

### Rejuvenator `[file]` (`RejuvParams`) + `[text]`

- A crystal drops 6.5 s after the kill. Heavy melee to claim.
- Each hit gives the team a Rejuvenation Credit: up to 3 `[file]` `RejuvinatorDropCount` 3; `[text]` 2025-08-08,
  2025-10-02.
- Team buff duration 180 s `[file]` `RejuvinatorBuffDuration`.
- A credit is an instant revive in place on death ("Instant Revive", `modifier_citadel_respawn_credit`)
  `[text]`. One credit per ally. The revive is at 100% HP after 3 s; either team can claim crystals
  `[wiki: Midboss]`.
- Punching the crystal pays 500 + 9/min, split evenly across the team `[file]` `RejuvinatorBreakGold*`;
  `[text]` 2026-11-26; the wiki's *Souls* page agrees (its *Midboss* page says 1,500 + 9/min, likely a typo)
  `[wiki: Souls, Midboss]`.
- The punch heals only the puncher and dispels their non-ult debuffs `[text]` 2025-09-04, 2026-11-26.
- Legacy fields still in the file, superseded per patch 2025-07-29 `[inferred]`:
  `TrooperHealthMult` [1.7, 2.0, 2.3] and `PlayerRespawnMult` [0.5, 0.4, 0.3].

## Death, kill bounty and comeback

### Respawn time

| game time | respawn | tag |
|---|---|---|
| 0:00–5:00 | 8 s | [text] 2024-09-29, 2026-06-30 |
| 5:00 → 20:00 | ramps 8 s → 38 s | [text] 2026-06-30 ramp, 2026-09-16 "at 20 minutes 35 → 38" |
| 30:00 | 70 s | [text] 2026-01-20 |
| 40:00 | 85 s (2025-07-29; may be stale) | [text] |
| cap | 90 s | [file] `citadel_player_spawn_time_max_respawn_time` |

Modifiers:
- Death with no hero involved: +10 s `[file]` `citadel_player_death_no_heroes_respawn_penalty`.
- Richer than the enemy average: +6 → +22 s. It ramps from 0 → 20% richer, only from 10:00, fully by 25:00
  `[text]` 2026-01-20, 2026-11-29.
- Enemy Patron phase 1 killed: −20 s, floor 10 s `[file]`.
- Rejuvenation credit: revive in place `[text]`.
- Death camera: 4 s, then you are moved to spawn `[file]` `citadel_death_return_to_spawn_delay`.

### Hero kill bounty

| rule | value | tag |
|---|---|---|
| Base bounty | 200 at 0:00 → 2,200 at 40:00 | [file] `citadel_player_gold_reward_min` / `_max` / `_time` 2400; linear [inferred] |
| First kill of each player | +175 | [file] `citadel_player_gold_reward_first_kill_bonus` |
| Per-participant share for 1–6 participants | 1.25 / 0.575 / 0.283 / 0.175 / 0.11 / 0.083 of base | [file] `HeroKillGoldShareFrac` |
| Team total for 1–6 participants | 125 / 115 / 85 / 70 / 55 / 50% | [inferred] = share × N; matches patches 2025-11-23 and 2025-12-16 |
| Killer vs assister | 2.2 : 1 | [file] `citadel_player_gold_killer_to_assist_ratio` [inferred meaning] |
| Assist window | damage in the last 10 s | [file] `citadel_bounty_player_assist_window` |
| Payment | paid directly, no orbs | [file] `citadel_no_orbs_on_hero_kill` True |
| Kill streak | starts at 3 kills; effect on bounty [unknown] | [file] `citadel_kill_streak_min` |

`[inferred]` base kill bounty = 200 + 50 × minute: **450** at 5:00, **700** at 10:00, **1,200** at 20:00,
**1,700** at 30:00 (before comeback modifiers).

### Comeback `[file]`; meanings from convar descriptions and patch notes

| convar | value | meaning |
|---|---|---|
| `citadel_tick_gold_start_time` | 480 | tick gold starts at 8:00 |
| `citadel_tick_gold_payout_for_lowest` / `_second_lowest` | 0.025 / 0.015 | the two lowest-net-worth players on a team get 2.5% / 1.5% of the team's soul gain as a trickle [text] 2024-12-06, 2024-12-21 |
| `citadel_tick_gold_period_duration_s` × `_periods` | 2 s × 10 | paid out over 20 s [inferred] |
| `citadel_tick_gold_deficit_max_multiplier` / `_ratio` | 1.3 / 1.2 | tick gold ×1.3 for a team at 1.2× enemy net-worth deficit (description) |
| `citadel_comeback_redirect_fraction` / `_max_ratio` | 0.8 / 1.2 | up to 80% of comeback souls of a player 20% above their team average go to the two poorest teammates (description; [text] 2026-11-26) |
| `citadel_player_gold_comeback_*` | multiplier 0.92, killer_fraction 0.3, assister_ratio 1.5, npc max delta 1.2, npc max value 1.285 | formula [unknown] |

## Levels (boons)

- Soul thresholds, ability unlocks and ability points: see [economy_and_slots.md](economy_and_slots.md)
  `[file]` `soul-unlock-data.json`. "Abilities unlock at Boons 0, 2, 4 and 7" `[text]`.
- Thresholds count souls **earned**, not spent `[inferred]` from the economy page.
- What a boon gives is per hero `[file]` `hero-data.json` `LevelScaling`, across 44 selectable heroes:

| stat per boon | min | max | most common |
|---|---|---|---|
| Max health | 29 | 68 | 47 |
| Bullet damage | 0.045 | 1.313 | varies |
| Spirit power | 0.5 | 1.6 | 1.1 (37 heroes) |
| Light melee | 1.2 | 1.738 | 1.58 |
| Heavy melee | 2.909 | 4.25 | 3.666 |

A few heroes also gain bullet resist, spirit resist, alt-fire damage or range per boon.

## Shop

| fact | value | tag |
|---|---|---|
| Starting souls | 600 | [file] `citadel_player_starting_gold` |
| Sell-back | 50% | [file]; see economy_and_slots.md |
| Sell-back restores components | yes, only during sell-back | [file] `citadel_restore_components_only_during_sellback` True [inferred meaning] |
| `citadel_ability_upgrade_sell_time` 10, `citadel_shop_reset_time` 10 | meaning [unknown] | [file] |
| Shops | base shop plus a "Neutral Shop" (also called Curiosity Shop) on the map | [text] patch 2025-10-02, 2025-05-21 |
| Neutral Shop | no longer disabled by nearby enemies | [text] 2025-10-02 |
| Broker | offers to corrupt a high-tier owned item, for a limited time | [text] `Citadel_Shop_*Corrupt*`; see economy_and_slots.md |
| Respawn-area Soul Generator | 10 souls per orb from 3:00 | [text] 2024-09-26 only; not found in files |

## Movement infrastructure

| fact | value | tag |
|---|---|---|
| Zipline speed | 693 / 810 units/s (`ZipSpeedInner` / `Outer`) ≈ 17.6 / 20.6 m/s | [file] ability-data `citadel_ability_zip_line`; metres [inferred] |
| Non-base-lane zipline | ×1.1 | [file] `citadel_zipline_nonbaselane_speed_mult` |
| Boost | +80% (1 s ramp), lasts 32 s, cooldown 360 s, starts on cooldown | [file] `citadel_ability_zipline_boost` |
| After taking damage | can't mount for 3 s | [file] `DamageCooldown` 3; [text] "Unavailable after taking damage" |
| Knocked off | 2.5 s stun; then a slow (8 s) | [file] `StunDuration`, `SlowDuration` |
| Lane taken (Base Guardians down) | zipline +140%, 3 s ramp | [text] 2025-07-04 |
| Hyperline capture | the zipline is captured progressively toward the enemy base | [text] `modifier_citadel_capture_zipline_timer`, 2026-03-10 |
| Teleporters | pairs between lanes; open at 8:00; +3 m/s for 5 s on arrival; outer-lane and behind-Walker teleporters removed (2025-04-04, 2025-07-29) | [text] 2024-10-10 ff. Current count [unknown]; `citadel_teleporter_enabled_time` 1 [file] meaning [unknown] |

## Soul income arithmetic `[inferred]`

Assumptions:
- Every trooper of one enemy lane is killed and every orb is secured, with no denies.
- One player is alone in lane, so the share fraction is 1.0.
- Per-trooper bounty B = 100 + 2t (t in minutes). 4 troopers per wave.
- Waves come every 30 s before 20:00 and every 25 s from 20:00.

**One lane's enemy waves:**

| time | B | troopers/min | souls/min | one missed wave (4 × B) |
|---|---|---|---|---|
| 5:00 | 110 | 8 | **880** | 440 |
| 10:00 | 120 | 8 | **960** | 480 |
| 20:00 (after the switch) | 140 | 9.6 | **1,344** | 560 |
| 30:00 | 160 | 9.6 | **1,536** | 640 |

- Half of each bounty is in the deniable flying orb. A fully denied wave pays the laner 2 × B and the enemy
  gets the other 2 × B.
- Two players sharing a lane get 0.54 each: 1.08 × the table in total, 0.54 × per player.

**Neutral camps.** Per creep, farmed every time it respawns: souls/min = base × 60 / respawn × (1 + 0.015t).

| time | Weak (43 / 85 s) | Medium (85 / 280 s) | Strong (189 / 320 s) | Sinner's (155 / 300 s) |
|---|---|---|---|---|
| 5:00 | 32.6 | 19.6 | not up (8:00) | not up (8:00) |
| 10:00 | 34.9 | 20.9 | 40.8 | 35.7 |
| 20:00 | 39.5 | 23.7 | 46.1 | 40.3 |
| 30:00 | 44.0 | 26.4 | 51.4 | 45.0 |

- Example camp "2 Medium + 3 Weak" (the 2026-03-06 Walker camps): 2 × 20.9 + 3 × 34.9 = **147/min** at 10:00;
  2 × 26.4 + 3 × 44.0 = **185/min** at 30:00.
- A whole-map total needs the camp count, which is [unknown].
- Neutral souls arrive unsecured. They are lost (dropped as a bag) on death until they convert.

**What a death costs** (lane income lost during the respawn timer only; walking back not counted):

| time | respawn | lane souls lost | base kill bounty the enemy gains |
|---|---|---|---|
| 5:00 | 8 s | 8/60 × 880 ≈ **117** | 450 |
| 10:00 | ≈18 s (linear 8 → 38 over 5 → 20 min, assumed) | 18/60 × 960 ≈ **288** | 700 |
| 20:00 | 38 s | 38/60 × 1,344 ≈ **851** | 1,200 |
| 30:00 | 70 s | 70/60 × 1,536 ≈ **1,792** | 1,700 |

Add any unsecured souls dropped. Subtract nothing for comeback (that depends on net worth).

**Timed objectives for scale:**

| objective | value |
|---|---|
| Urn | 250 + 70t: 950 (10:00), 1,300 (15:00), 1,650 (20:00), 2,350 (30:00), plus a 35% runner bonus (localization only; not on the wiki) |
| Rift | 1,260 + 222 per minute after 12:00 [inferred]: ≈ 1,260 at 12:00, 2,814 at 19:00, 4,368 at 26:00 |
| Walker | 3,675 total; one teammate's even share is 367.5 |

## Not in the game files

1. **Respawn-time curve.** Searched convars, generic-data, hero-data and soul-unlock-data for `respawn` /
   `spawn_time`. Only the 90 s cap, the +10 s no-hero penalty and the Patron −20 s rule exist. The curve
   comes from patch notes and may have drifted.
2. **Guardian / Walker resist decay** (+50 → −50% by 12:00; +65 → −65% by 18:00). A deep walk of the npc-data
   objective entries for `resist|decay|growth|scal` found nothing; patch text only.
3. (settled, see below)
4. **Number, size and location of neutral camps.** Searched npc-data, misc-data, midtown-metadata and the
   patch notes ("2 Normal, 3 Weak" is the only composition).
5. **Trooper wave composition by type** (how many medics / melee per wave). Searched the convar
   `citadel_trooper_*` and the patch notes; only "one melee trooper per wave" from 2024-05-23.
6. **Neutral soul split fractions** among nearby players. Only a radius and a 5 s scorer window exist.
7. (settled, see below)
8. **Rift reward recipients** (team split vs capturers). `DropOffPlayerBonusPercent` 35 exists; meaning
   [unknown].
9. **Kill-streak bounty effect**, the comeback bounty formula, and `citadel_player_gold_per_level_postmax`
   2000.
10. **Shop locations.** No shop-position convar was found. (The full-refund window is settled, see below;
    `citadel_shop_reset_time` 10 may be related.)
11. **Teleporter count and locations** in this build. Only `TeleporterParams` (effects) and
    `citadel_teleporter_enabled_time` 1 exist.
12. **Patron phase-2 growth start** (`GrowthStartTimeInMinutes` 1 vs the 2024-12-06 note "starting 20 min"),
    the Patron `ShrineAttack*` fields, and the Shrine `MaxHealthFinal` 8,775.
13. **`capture_point_escort` / `shield_escort`** (5,000 HP escort, enable at 840/960 s): present in files,
    no patch note, no localization beyond "Capturing". Status in normal matches [unknown].
14. **Ground soul orb lifetime growth**: the file says +4 s/min, patch 2025-11-21 says +2 s/min. The wiki
    gives only "18 s, scaling to 40 s after 10:00", so it does not settle this.
15. Wiki numbers that differ from ours and are not settled `[wiki: Souls]`: Sinner's Sacrifice 310 + 4.65/min
    (ours 155 base; the wiki figure may be the full jackpot); Unstable Rift 1,482 + 222/min from minute 13
    (ours 1,260 + 222/min); Mid Boss shield "35 + 5/min" unit unclear on both sides.

### Settled from the wiki 2026-12-12

- Old #3, Mid Boss bounty: 1,500 + 25/min (the 3,000 figure is from before 2026-10-30) `[wiki: Midboss]`.
- Old #7, unsecured-soul conversion: per second, at the file's current values (0.401% + 1.28/s, up to
  0.70175% when trailing) `[wiki: Souls]`.
- Part of old #10, the full-refund window: full refund if sold before leaving the shop area `[wiki: Items]`.
