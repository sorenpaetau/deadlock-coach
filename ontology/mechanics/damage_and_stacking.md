# Damage types, resists, amps and stacking

Game build 6913. Tags: `[file]` = convar, hero-data or stat field; `[text]` = tooltip or dated patch note
(`changelogs/wiki/<date>.txt`); `[inferred]` = my reading.

## Damage types

| type | what deals it | reduced by | tag |
|---|---|---|---|
| Weapon (bullet) | gun, bullet procs | Bullet Resist | [text] |
| Melee | light / heavy melee | Melee Resist (Rebuttal, Juggernaut, Torment Pulse items have it) | [file] |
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
| `citadel_player_crit_multiplier` ("How much to scale damage when landing crits against Players") | 1.25 | [file] convars.json |
| `citadel_trooper_crit_multiplier` | 1.5 | [file] |
| `citadel_hitbox_body_to_headshot_threshold` | 15 | [file] (meaning unclear) |
| Hero-data weapon fields | `CanCrit`, `CritDamageBonusPercent`, `CritDamageReceivedPercent` per hero | [file] |
| Patch 2025-06-17: headshot multiplier 1.9 → 1.8 | | [text] |
| Patch 2025-11-21: headshot multiplier → 1.65x | | [text] |
| Lucky Shot: "Bonus damage cannot Crit" | | [text] |
| Crippling Headshot debuff stacks diminishingly 24/12/6% (2024-12-06; values since changed) | | [text] |

**Conflict:** the convar says 1.25 and the latest patch note says 1.65x. `[inferred]` Either the convar is
a base that per-hero `CritDamageBonusPercent` adds to, or the convar is stale. Flag for an in-game test.

## Falloff

Per hero, in `hero-data.json` weapon info `[file]`:
- `FalloffStartRange` / `FalloffEndRange` (e.g. Abrams 17m → 40m)
- `FalloffStartScale 1.0`, `FalloffEndScale 0.1`, `FalloffBias 0.5`

`[inferred]` Damage is 100% up to the start range, then drops on a curve (bias 0.5) to 10% at the end range.
Long Range / Sharpshooter / Close Quarters / Point Blank items change effective range or close-range damage
`[text]`. Patch 2025-11-23 fixed a falloff bug `[text]`.

## Stacking rules found in patch notes `[text]`

| stat | rule | patch date |
|---|---|---|
| Cooldown reduction | diminishing | 2024-07-18 |
| Fire-rate slows (on target) | diminishing | 2024-09-26 |
| Bullet lifesteal, Spirit lifesteal | diminishing | 2024-10-10, 2025-04-04 |
| Ability Range, Ability Duration | diminishing | 2024-12-06 |
| Crippling Headshot debuff | 24/12/6% per stack (historic) | 2024-12-06 |
| Move speed bonuses | diminishing; diminish point at 12 m/s | 2025-12-16, 2026-05-22 |
| Bullet Velocity | additive | 2026-05-22 |
| Total damage-reduction debuffs | diminishing | 2026-05-22 |
| Damage amps (all types) | diminishing | 2026-11-26 |
| Damage penalties on the attacker | diminishing | 2026-11-26 |
| Outgoing Spirit Damage reductions | diminishing; now apply to all spirit damage (e.g. Silencer + Afterburn T2) | 2026-11-26 |
| Melee resist debuff (one item) | additive | 2026-06-11 |
| Bullet-proc debuffs | applied *before* bonus damage of the same shot | 2025-10-02 |
| Crowd control | diminishing returns: -15% per CC within 9s, max -35% | [file] API modifier `crowd_control_diminish_watcher` |

**Resist stacking itself** (two Bullet Resist items, or a resist item + a shred) has no formula in the data.
`[inferred]` The 2026-05-22 note that "total damage reduction debuffs diminish" hints at a non-additive model,
but the files say nothing about how resists themselves stack.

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

1. **The real headshot multiplier vs heroes** (1.25 convar vs 1.65 patch note) and how
   `CritDamageBonusPercent` / `CritDamageReceivedPercent` combine with it.
2. **The resist stacking formula** (multiplicative vs additive) and how shred combines with resist (subtract
   first, or multiply).
3. **The diminishing-returns curves** for every "diminishing" rule above. The patch notes name the rule, not
   the curve.
4. Whether Pure damage ignores all resists and amps.
5. The exact falloff curve shape for `FalloffBias 0.5`.
6. What `citadel_hitbox_body_to_headshot_threshold 15` and `modifier_nearby_ally_resist` do.
7. Whether item procs (Tesla Bullets, Toxic Bullets) can crit or proc each other. Only Lucky Shot and Decay /
   Affliction state their own exceptions.
