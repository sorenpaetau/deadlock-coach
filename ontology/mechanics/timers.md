# Timers and scaling: how ability numbers change

How cooldowns, durations, charges, range and Spirit scaling combine. Rules only; the per-ability and per-item
values are in `ontology/structured/` (rebuilt from the game files by `build.py`):

- `entities.json`, each ability's `timing` list: every time / charge / range / radius property the card shows,
  its base value, the value at each upgrade tier that changes it, and `scales` (which modifier types the game
  marks it with).
- `relations.json`: `scales_with` rows (property, base, coefficient, stat) and, on each `applies` row,
  `tiers` (later-tier values), `duration_scales` (true/false where the files say), `scaling` (the Spirit or
  other coefficient on the effect's number), and `duration_note` / `magnitude_note` (why a blank is blank).
- `query.py`: `timer_modifiers()` lists every item and ability that changes timers; `ability_numbers(...)`
  computes an ability's numbers for a given state, step by step, with each step's tag.

Tags: **[file]** a game-file field or marker; **[text]** in-game tooltip or patch-note wording;
**[inferred]** our reading, not stated anywhere; **[unknown]** not settled, see the sandbox list at the end.
Build 6913 (2026-12-11).

## 1. Where an ability number comes from

1. **Base value** from the ability card / ability-data [file].
2. **Upgrade tiers add to the base.** The card's upgrade entries are deltas: Static Charge `StunDuration` 0.9,
   T3 entry `StunDuration 1.1`, tooltip "+1.1s Stun Duration", so T3 = 2.0 s [file + text]. Deltas of the
   tiers you own all add (Stalker's Mark T2 "+3s Duration" also lengthens the T3 anti-heal: 5 → 8 s) [file +
   text; the structured index stored 5 s here before 2026-12-13, now fixed].
3. **Scaling stat.** A property can carry `Scale: {Type, Value}` (or a list of two) [file]. Types on hero
   kits: `spirit` (Spirit Power), `power_increase`, `weapon_damage_increase`, `weapon_damage`, `melee`,
   `heavy_melee`, `healing`, plus the modifier markers below.
   - Spirit: number = base + coefficient × Spirit Power. The coefficient is a file field; the tooltip shows
     it as "(+k × Spirit Power)" [file + text]. That the sum is linear and is taken *after* the upgrade
     deltas [inferred]. Some upgrades change the coefficient: the upgrade entry carries its own `Scale`
     [file], and the tooltip says only "increased / improved Spirit scaling" [text]. We read that `Scale` as
     a delta added to the base coefficient [inferred]: in 36 of the 81 such upgrades the upgrade's
     coefficient is smaller than the base one, so reading it as a replacement would make "increased" scaling
     go down (Siphon Life: base 0.6, T3 entry 0.12, read as 0.72). The hero sheets' calculator reads it the
     same way. Stored on `scales_with` rows as `tiers: [{tier, base, coefficient}]` and on effect rows.
   - The other scaling types (`power_increase`, `weapon_damage_increase`, `healing`, `melee`) have no
     formula in the files [unknown]. `power_increase` is listed on items as "(+k/boon)" [text] — a per-boon
     (level) bonus, not Spirit Power [inferred].
4. **Modifier markers.** The same `Scale` slot marks which item stats reach the property [file]:

| marker (`Scale.Type`) | changed by | count on hero kits |
|---|---|---|
| `duration` | ability-duration stat (Duration Extender, Superior Duration, Diviner's Kevlar ...) | 263 properties |
| `cooldown` | cooldown reduction (Compress / Superior / Transcendent Cooldown, Spellslinger ...) | 234 (every `AbilityCooldown`) |
| `charge_cooldown` | time between charges (Rapid Recharge) | 39 |
| `max_charges` | bonus charges (Extra Charge, Rapid Recharge) | 35 (every `AbilityCharges` > 1) |
| `range` | ability range (Mystic Expansion, Greater Expansion, the +5–10% innate range on some actives) | 191 |
| `radius` | ability radius (Mystic Expansion, Greater Expansion) | 50 |

   - A property **without** the `duration` marker is not lengthened by duration items [file, checked against
     3 patch notes: Time Wall's bullet freeze (no marker) "no longer increases with ... Duration Extender"
     2024-05-13; Flame Dash (marker) "fixed ... not being affected by duration extender" 2024-06-20; Pulse
     Grenade (marker) "works with Duration Extender" 2024-10-24 — 3 of 3 agree]. Example: Seven's Static
     Charge delay `ShockDelay` 3.5 s has no marker; its stun `StunDuration` 0.9 s has one.
   - 31 enemy-facing effect durations in the index have no marker (all of Itani Lo Sahn's 1.8 s, Afterburn,
     Hotel Guest, most knock-up / knock-back toss times, Static Charge's delay). Cards print them as
     "(not extended by duration items)".
   - Which item stat feeds `range` vs `radius`: items have `TechRangeMultiplier` and `TechRadiusMultiplier`;
     that range feeds `range` and radius feeds `radius` is [inferred] from the names. Greater Expansion's card
     shows only "Ability Range 30%"; its tooltip says "range and effect radius", and item-data has
     `TechRadiusMultiplier 30` [file + text].
   - **Items carry no markers.** Item-data has no duration / cooldown scale types at all [file]. Superior
     Duration says "Increases the duration of your abilities and items" and Transcendent Cooldown "abilities
     and items" [text]; *which* item timers that reaches is [unknown].

## 2. Modifiers on the caster

All values are stored as relations (`query.py timer_modifiers`). Rules:

- **Ability duration**: duration × (1 + D) [inferred: the stat is a "%" bonus]. Several sources "now
  [have] diminishing stacking" (patch 2024-12-06) [text]; the curve is not in the files [unknown]. Imbued
  (Duration Extender 22%, imbued ability only) and global (Superior Duration 28%) sources: how they combine
  [unknown].
- **Cooldown reduction**: cooldown × (1 − C) [inferred]. "Cooldown reduction now stacks diminishingly"
  (patch 2024-07-18) [text]; curve [unknown]. Ultimate-only (Diviner's Kevlar 10%), charged-abilities-only
  (Rapid Recharge 14%) and imbued-only (Compress Cooldown 18%) sources: same pool or separate [unknown].
  Upgrade deltas (e.g. Static Charge T1 −20 s) apply before the percentage [inferred].
- **Flat cooldown cuts** (Living Ink 1.5 s per empowered hero hit, Witchmail 4 s on one random ability per
  big spirit hit) subtract from the time left [text]; whether CDR scales them [unknown].
- **Charges**: + N max charges, only on properties with the `max_charges` marker [file marker, additive
  [inferred] from "+1"]. Whether Extra Charge gives a charge to an ability that has none [unknown].
- **Time between charges**: Rapid Recharge "Faster Time Between Charges 30%": delay × (1 − 0.30)
  [inferred].
- **Range / radius**: × (1 + R) [inferred]; diminishing since 2024-12-06 [text], curve [unknown].
- **Resets**: Refresher (all, restores charges), Echo Shard (imbued non-ultimate; its own cooldown grows by
  the reset ability's cooldown), Indomitable (−20% to all cooldowns once, when it cleanses) [text].
- **Uptime** = duration ÷ cooldown, for one cast cycle [inferred definition; ignores cast time and charges].

## 3. Modifiers on the target: debuff resist

- Debuff resist "Reduces the duration of all negative effects applied to you" (Debuff Reducer) [text].
  Sources: Debuff Reducer 25%, Unstoppable 25%, Spellbreaker 25%, Weighted Shots 22%, Blood Tribute 8% / 35%
  active, Frenzy 40% low-HP, Scourge 20% (ally), hero upgrades (Abrams T3 20%, Baba 25%, Bebop T3 25%,
  Victor T3 50%, Warden T3 30%) [file values, `rules.json`]; one hero has an innate −8% (`hero-data`
  `DebuffResist`, Mina) [file].
- Remaining duration = duration × (1 − R) [inferred]. Several sources: add, multiply or diminish [unknown].
- It shortens stuns: "Parried stun duration is no longer reduced by debuff resistance" (2025-07-29) names an
  exception, so other stuns are reduced [inferred from text].
- It applies when a debuff lands, not to debuffs already on you, unless the item says so: Warden's Willpower
  T3 "now retroactively applies to existing debuffs" (2026-05-22) was a change worth a patch note; Scourge
  and Frenzy say "existing debuffs ... are reduced" [inferred from text].
- Order with the caster's duration bonus: (base + tiers + Spirit) × (1 + D) × (1 − R) [inferred].
- Not a duration: build-up effects. The wiki says debuff resist shortens Afterburn's duration but not its
  build-up [wiki, see wiki_lookups.md].
- Crowd-control diminishing returns (−15% per CC within 9 s, max −35%) [file, API modifier; see
  damage_and_stacking.md]. How it combines with debuff resist [unknown].

## 4. Worked examples (build 6913)

**A. Seven's Static Charge stun on an enemy.**
1. Base `StunDuration` 0.9 s [file]; with T3 +1.1 → 2.0 s [file + text].
2. Seven holds Duration Extender imbued on Static Charge (+22%): 2.0 × 1.22 = 2.44 s [inferred formula;
   marker [file]].
3. Target has Debuff Reducer (25%): 2.44 × 0.75 = 1.83 s [inferred].
4. The 3.5 s delay before the stun is unchanged by step 2 (no marker) [file]. Whether debuff resist shortens
   the delay (it is a debuff on the target, `static_charge`) [unknown]; `query.ability_numbers` applies the
   resist to every enemy debuff or crowd-control duration, tagged [inferred], so treat its 2.625 s for the
   delay as unconfirmed.

Reproduce: `python ontology/structured/query.py ability_numbers "Static Charge" --tier 3 --duration-pct 22
--cdr-pct 20 --target-resist-pct 25`.

**B. Static Charge cooldown with cooldown items.**
1. Base 42 s, T1 −20 → 22 s [file + text].
2. Superior Cooldown 20%: 22 × 0.8 = 17.6 s [inferred].
3. Add Compress Cooldown imbued 18%: additive would give 22 × 0.62 = 13.64 s, multiplicative
   22 × 0.8 × 0.82 = 14.43 s; the patch note says diminishing, which should land at or above the
   multiplicative 14.43 s [unknown which].
4. Uptime of the 2.0 s stun at 17.6 s cooldown: 11% [inferred].

**C. Knockdown's stun with Superior Duration.**
1. Knockdown stun 0.5 s after a 2 s delay [file]. Item-data has no duration marker [file].
2. Superior Duration says "abilities and items" [text]; whether this stun becomes 0.64 s [unknown].

## 5. To test in the sandbox (Hero Testing, about two minutes each)

1. **Duration stacking.** Buy Duration Extender, imbue an ability with a long marked duration (e.g. a 6 s+
   self buff); note the tooltip duration (or time it on screen). Add Superior Duration. Compare with
   d × 1.22 × 1.28 (multiplicative), d × 1.50 (additive), or less (diminishing).
2. **Cooldown stacking.** Same with Compress Cooldown (imbued) + Superior Cooldown on one ability: read the
   tooltip cooldown; compare 0.62 vs 0.656 × base.
3. **Debuff resist on a dummy.** The convar `citadel_hero_testing_dummy_debuff_resist` exists [file]. Set it
   to 25 then 50, apply a known debuff (Slowing Hex, Knockdown) and read the debuff timer above the dummy:
   checks d × (1 − R). Then apply two resist items to yourself and have a bot/teammate debuff you to test
   stacking.
4. **Item durations.** With Superior Duration, cast Knockdown or Slowing Hex on a dummy: is the 0.5 s stun /
   hex timer longer?
5. **Unmarked durations.** With Duration Extender imbued on Static Charge, time the delay before the stun
   (3.5 s expected unchanged) and the stun itself.
6. **Retroactive resist.** Get slowed, then buy/activate Unstoppable's passive resist mid-slow: does the
   remaining slow shorten?
7. **Extra Charge on an uncharged ability.** Buy Extra Charge and check whether a one-charge ability shows
   a charge counter.
8. **Spirit scaling order.** With Spirit Power and a T3 upgrade that changes the base, compare tooltip with
   base + deltas + k × SP.
