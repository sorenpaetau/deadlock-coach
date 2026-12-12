# Damage types, resists, amps and stacking

Game build 6913. Tags: `[file]` = convar, hero-data or stat field; `[text]` = tooltip or dated patch note
(`changelogs/wiki/<date>.txt`); `[inferred]` = my reading; `[wiki: Page]` = stated on that Deadlock Wiki page
(CC BY-NC-SA 4.0, paraphrased; read 2026-12-12, see [wiki_lookups.md](wiki_lookups.md)).

## Damage types

| type | what deals it | reduced by | tag |
|---|---|---|---|
| Weapon (bullet) | gun, bullet procs | Bullet Resist | [text] |
| Melee | light / heavy melee | Melee Resist (Rebuttal, Juggernaut, Torment Pulse items have it); Bullet Resist also reduces melee, so Melee Resist is a second layer | [file]; [wiki: Damage Resistance] |
| Spirit | abilities, spirit items, most DoTs | Spirit Resist | [text] |
| Pure | localization glossary has `InlineAttribute_PureDamage` | (presumably no resist) [inferred] | [file] |

- 2026-11-26: "damage amps and penalties on the attacker now apply to all Weapon, Melee and Spirit damage"
  `[text]`.
- 2025-07-29: the Parry bonus is now 30% to all damage types `[text]`.
- Armor Piercer ignores Bullet Resist; Tankbuster ignores Spirit Resist `[text]`.
- `modifier_nearby_ally_resist` (range 1181.1 units) exists in the API modifiers `[file]`. Its effect isn't
  described.

## Headshots / crits

| fact | value | tag |
|---|---|---|
| Headshot multiplier vs heroes, troopers, neutrals and guardians | 1.65 | [wiki: Weapon Damage] |
| Per-hero formula | 1 + 0.65 × (1 + attacker Crit Bonus Scale) × (1 − target Crit Reduction) (Celeste: 1 + 0.65 × 0.75 = 1.4875) | [wiki: Weapon Damage] |
| `citadel_player_crit_multiplier` ("How much to scale damage when landing crits against Players") | 1.25; not the hero multiplier per the wiki | [file] convars.json |
| `citadel_trooper_crit_multiplier` | 1.5; the wiki says troopers take 1.65. Conflict kept, not settled | [file] vs [wiki: Weapon Damage] |
| `citadel_hitbox_body_to_headshot_threshold` | 15 | [file] (meaning unclear) |
| Hero-data weapon fields | `CanCrit`, `CritDamageBonusPercent`, `CritDamageReceivedPercent` per hero | [file] |
| Patch 2025-06-17: headshot multiplier 1.9 → 1.8 | | [text] |
| Patch 2025-11-21: headshot multiplier → 1.65x | | [text] |
| Lucky Shot: "Bonus damage cannot Crit" | | [text] |
| Crippling Headshot debuff stacks diminishingly 24/12/6% (2024-12-06; values since changed) | | [text] |

**Settled from the wiki:** the hero headshot multiplier is 1.65 (as the 2025-11-21 patch note says), and the
1.25 convar is not it `[wiki: Weapon Damage]`. The two hero-data fields are the formula's two terms, and their
values match the wiki's lists exactly `[file]` + `[wiki: Weapon Damage, Damage Resistance]`:

| field | meaning | heroes |
|---|---|---|
| `CritDamageBonusPercent` (attacker, "Crit Bonus Scale") | scales the +0.65 part of your own headshots | Drifter −45, Nurse Harrow −40, The Doorman −30, Vyper −30, Celeste −25, Kelvin −25, Baba −20, Billy −20, Rem −20, Solomon −20, Violet −20 |
| `CritDamageReceivedPercent` (target, "Crit Reduction", innate, not modifiable) | scales the +0.65 part of headshots you take | Seven 55, Mo & Krill 20, Silver (Transformed) 20, Rem 10, Viscous 10 |

Cannot crit: Deadman Danny, Graves, Paige (Paige still procs headshot items); Viscous and Yamato alt-fires
`[wiki: Weapon Damage]`. The files agree for Deadman Danny and Paige (`Weapon.CanCrit` false) but give Graves
`CanCrit` true `[file]`: conflict, not settled. Flat weapon damage (Headshot Booster, Headhunter, Lucky Shot) is added after the
Weapon Damage % multiplier and is still reduced by falloff and resist and multiplied by crit
`[wiki: Weapon Damage]`.

## Falloff

Per hero, in `hero-data.json` weapon info `[file]`:
- `FalloffStartRange` / `FalloffEndRange` (e.g. Abrams 17m → 40m)
- `FalloffStartScale 1.0`, `FalloffEndScale 0.1`, `FalloffBias 0.5`

Damage is 100% up to the start range, then drops linearly to 10% at the end range `[wiki: Weapon Damage]`
(bias 0.5 in Source's `Bias()` is a straight line, so the file fields agree `[inferred]`).
Long Range / Sharpshooter / Close Quarters / Point Blank items change effective range or close-range damage
`[text]`. Patch 2025-11-23 fixed a falloff bug `[text]`.

## Stacking rules found in patch notes `[text]`

| stat | rule | patch date |
|---|---|---|
| Cooldown reduction | diminishing | 2024-07-18 |
| Fire-rate slows (on target) | diminishing (2024-09-26). The curve `[wiki: Fire Rate]`: slows multiply, total slow = 1 − Π(1 − s); fire-rate bonuses add; net = bonuses − total slow, floored at −50%; a negative net lengthens the time between shots (−50% leaves 66.7% of shots per second) | 2024-09-26 |
| Bullet lifesteal, Spirit lifesteal | diminishing | 2024-10-10, 2025-04-04 |
| Ability Range, Ability Duration | diminishing | 2024-12-06 |
| Crippling Headshot debuff | 24/12/6% per stack (historic) | 2024-12-06 |
| Move speed bonuses | diminishing; diminish point at 12 m/s | 2025-12-16, 2026-05-22 |
| Bullet Velocity | additive | 2026-05-22 |
| Total damage-reduction debuffs | diminishing | 2026-05-22 |
| Damage amps (all types) | diminishing. The wiki's *Damage Amplification* page (under construction, formula marked outdated after this patch) says amps in one category mostly add, amps in different categories multiply, and non-instance outgoing amps/reductions diminish with each other `[wiki: Damage Amplification]` | 2026-11-26 |
| Damage penalties on the attacker | diminishing | 2026-11-26 |
| Outgoing Spirit Damage reductions | diminishing; now apply to all spirit damage (e.g. Silencer + Afterburn T2) | 2026-11-26 |
| Melee resist debuff (one item) | additive | 2026-06-11 |
| Bullet-proc debuffs | applied *before* bonus damage of the same shot | 2025-10-02 |
| Crowd control | diminishing returns: -15% per CC within 9s, max -35% | [file] API modifier `crowd_control_diminish_watcher` |

**Resist stacking** has no formula in the game files. The wiki gives it `[wiki: Damage Resistance]`:
- Resists of one type **multiply**: total = 1 − Π(1 − Rᵢ). 40% and 20% → 52%.
- Shred (resist reduction) sources combine the same multiplicative way, **separately**: 25% and 20% → 40%.
- Then total shred is **subtracted** from total resist: 52% − 40% = 12%. The result can go below 0, which
  amplifies damage (−30% resist = 130% damage taken). So shred is worth more against high-resist targets.
- A hero's boon-scaled and spirit-scaled innate resists add to each other (that the sum then multiplies with
  the other sources is `[inferred]`).
- Pure Damage Resist exists; its only source is Rat King's Rule, Ratannia!
- Allied Walkers give 15% bullet, spirit and melee resist nearby (npc-data has the bullet and spirit part,
  see macro.md).

## Barriers

- `modifier_barrier_tracker` (API): `DecayPause 5`, `DecayRate 60`, `TickRate 0.5` `[file]`.
  `[inferred]` Barrier starts decaying 5s after you gain it, at 60/s.
- Barrier sources: Grit, Guardian Ward, Divine Barrier (600), Reactive Barrier, Indomitable
  (325 + 2×SP), Diviner's Kevlar (1000), Scourge (enhanced 300), Paige Plot Armor, and many hero abilities
  `[text]`.

## Spirit and weapon scaling notes

- Item stats show Spirit Power scaling as `(+k×Spirit Power)` and boon scaling as `(+k/boon)` `[file]`.
- Corrupted items: ±15% variance (convar) `[file]`.

## Not in the game files

1. **The diminishing-returns curves** for the "diminishing" rules above. The patch notes name the rule, not
   the curve. (Fire-rate slows now have one from the wiki; lifesteal, CDR, range/duration, move speed and
   damage amps still don't.)
2. Whether Pure damage ignores all resists and amps. The wiki adds only that a Pure Damage Resist exists (Rat
   King's Rule, Ratannia!).
3. What `citadel_hitbox_body_to_headshot_threshold 15` and `modifier_nearby_ally_resist` do.
4. Whether item procs (Tesla Bullets, Toxic Bullets) can crit or proc each other. Only Lucky Shot and Decay /
   Affliction state their own exceptions.
5. Whether Weapon Damage % from items and from the Weapon investment bonus add or multiply. The wiki formula
   treats both as one "Bonus Weapon Damage" multiplier, which implies they add, but does not say so
   `[wiki: Weapon Damage]`. Still open (sandbox test S1).
6. Crit vs troopers: convar 1.5 vs the wiki's 1.65.

### Settled from the wiki 2026-12-12

- Headshot multiplier vs heroes and how the two per-hero crit fields combine (section "Headshots / crits").
- Resist stacking and how shred meets resist (section "Stacking rules").
- Falloff curve shape: linear (section "Falloff").
- Fire-rate slow stacking curve (stacking table).
