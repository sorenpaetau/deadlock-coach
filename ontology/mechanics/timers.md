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
**[wiki]** stated on the Deadlock Wiki (paraphrased, read 2026-12-13, details and pages in
`wiki_lookups.md` §13; not tested in game); **[inferred]** our reading, not stated anywhere; **[unknown]**
not settled, see the sandbox list at the end.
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
     it as "(+k × Spirit Power)" [file + text]. The sum is linear, base + SP × k, for abilities and items
     alike [wiki: Spirit Power, stated with worked examples]; the in-game coefficient is rounded to one
     decimal, so use the file value [wiki]. That it is taken *after* the upgrade deltas [inferred; the wiki
     has one "base damage" and does not say]. Some upgrades change the coefficient: the upgrade entry carries its own `Scale`
     [file], and the tooltip says only "increased / improved Spirit scaling" [text]. We read that `Scale` as
     a delta added to the base coefficient [inferred]: in 36 of the 81 such upgrades the upgrade's
     coefficient is smaller than the base one, so reading it as a replacement would make "increased" scaling
     go down (Siphon Life: base 0.6, T3 entry 0.12, read as 0.72). The hero sheets' calculator reads it the
     same way. Stored on `scales_with` rows as `tiers: [{tier, base, coefficient}]` and on effect rows.
     Delta vs replacement is still [inferred]: wiki hero pages show only "improved Spirit scaling" with no
     number (checked Siphon Life T3), so the wiki does not settle it (sandbox test 8).
   - The other scaling types have no formula in the files. The wiki states one rule for all scaling types
     (boon, Spirit Power, weapon damage, melee): coefficient × the stat, added to the base [wiki: Scaling].
     So `power_increase` ("(+k/boon)" [text]) = base + k × boons [wiki: Scaling, Boon]. Weapon-damage
     scaling reads the **bonus** weapon damage stat (items + Weapon investment), not base weapon damage;
     Paradox's Kinetic Carbine is the exception (scales on base weapon damage, deals spirit damage) [wiki:
     Weapon Damage]. `healing` scaling: [unknown].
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
     and items" [text]. The wiki: Ability Duration lengthens all item, buff and debuff durations except
     healing items that heal a fixed total (Healing Rite, Healing Nova, Rescue Beam); Knockdown's base 0.5 s
     stun is named as lengthened, its airborne bonus stun is not [wiki]. Ability Range also reaches items
     [wiki]. Ability cooldown reduction does **not** reach items (since 2025-07-04); item cooldowns use a
     separate Item Cooldown Reduction stat, today only Transcendent Cooldown 25%, and charge-up items
     (Tankbuster, Mercurial Magnum) ignore it [wiki].

## 2. Modifiers on the caster

All values are stored as relations (`query.py timer_modifiers`). Rules:

- **Ability duration**: duration × (1 + D) [inferred: the stat is a "%" bonus]. Several sources combine as
  D = 1 − Π(1 − Dᵢ) [wiki: Ability Duration, worked example 15% + 15% → 27.75%]; this is the "diminishing
  stacking" of patch 2024-12-06 [text]. Imbued sources (Duration Extender 22%) sit in the same list as
  global ones and no page says they combine differently [wiki, by omission]; Duration Extender is the
  component of Superior Duration, so those two are never owned together [wiki]. Realistic pairs: Superior
  Duration with Diviner's Kevlar, Magic Carpet, Arcane Surge or Spiritual Overflow.
- **Cooldown reduction**: cooldown × (1 − C), C a % of the base cooldown [wiki: Ability Cooldown]. Several
  sources: C = 1 − Π(1 − Cᵢ) [wiki: Ability Cooldown, worked example 20% + 5% → 24%]; the "diminishing"
  of patch 2024-07-18 [text]. CDR gained or lost changes abilities already on cooldown at once,
  proportionally [wiki]. Compress Cooldown (imbued 18%) is the component of Superior Cooldown, so not owned
  together [wiki]. Ultimate-only (Diviner's Kevlar 10%) and charged-abilities-only (Rapid Recharge 14%) are
  separate stats on the wiki; whether they multiply into the same product [unknown; multiplying is the
  natural reading]. Upgrade deltas (e.g. Static Charge T1 −20 s) apply before the percentage [inferred;
  the wiki's "% of base" fits but does not say].
- **Flat cooldown cuts** (Living Ink 1.5 s per empowered hero hit, Witchmail 4 s on one random ability per
  big spirit hit) subtract from the time left [text]; whether CDR scales them [unknown; wiki silent].
- **Charges**: + N max charges, only on properties with the `max_charges` marker [file marker, additive
  [inferred] from "+1"]. Bonus charges cannot be added to an ability that has no charges [wiki: Charges].
- **Time between charges**: not affected by cooldown reduction [wiki: Charges]; only "Faster Time Between
  Charges" (Rapid Recharge 30%) changes it: delay × (1 − 0.30) [inferred]. The ability's cooldown is the
  time to restore one charge, charges come back one at a time [wiki].
- **Range**: × (1 + R), R = 1 − Π(1 − Rᵢ) [wiki: Ability Range, worked example 30% + 10% → 37%; bonus can
  never reach +100%]. Mystic Expansion and Ballistic Enchantment reach only the imbued ability [wiki].
  **Radius**: no wiki rule; same form [inferred].
- **Resets**: Refresher (all, restores charges), Echo Shard (imbued non-ultimate; its own cooldown grows by
  the reset ability's cooldown), Indomitable (−20% to all cooldowns once, when it cleanses) [text]. Echo
  Shard restores one charge of a charged ability, Refresher all; both also reset the between-charges delay
  [wiki: Charges].
- **Uptime** = duration ÷ cooldown, for one cast cycle [inferred definition; ignores cast time and charges].

## 3. Modifiers on the target: debuff resist

- Debuff resist "Reduces the duration of all negative effects applied to you" (Debuff Reducer) [text].
  Sources: Debuff Reducer 25%, Unstoppable 25%, Spellbreaker 25%, Weighted Shots 22%, Blood Tribute 8% / 35%
  active, Frenzy 40% low-HP, Scourge 20% (ally), hero upgrades (Abrams T3 20%, Baba 25%, Bebop T3 25%,
  Victor T3 50%, Warden T3 30%) [file values, `rules.json`]; one hero has an innate −8% (`hero-data`
  `DebuffResist`, Mina) [file].
- Remaining duration = duration × (1 − R) [wiki: Debuff Resist, stated example: 30% turns 10 s into 7 s].
  Several sources: add, multiply or diminish [unknown; the wiki gives no rule]. Note Debuff Reducer is the
  component of Unstoppable and Spellbreaker, so those pairs are never owned together [wiki].
- It shortens stuns and other CC; the wiki keeps a per-ability list [wiki: Debuff Resist]. Exceptions it
  names: parry stun (also patch 2025-07-29 [text]); **Knockdown's stun is not reduced** (editor: maybe
  unintended); Seven's Static Charge: **stun duration only**, the delay is not shortened; Warden's Binding
  Word: the immobilize only, not the escape timer [wiki].
- Slow resist is a separate stat and shrinks the slow's size, not its duration: speed × (1 − slow × (1 −
  slow resist)) [wiki: Crowd Control, worked example].
- It applies when a debuff lands, not to debuffs already on you, unless the item says so: Warden's Willpower
  T3 "now retroactively applies to existing debuffs" (2026-05-22) was a change worth a patch note; Scourge
  and Frenzy say "existing debuffs ... are reduced" [inferred from text].
- Order with the caster's duration bonus: (base + tiers + Spirit) × (1 + D) × (1 − R) [inferred].
- Not a duration: build-up effects. The wiki says debuff resist shortens Afterburn's duration but not its
  build-up [wiki, see wiki_lookups.md].
- Crowd-control diminishing returns (−15% per CC within 9 s, max −35%) [file, API modifier; see
  damage_and_stacking.md]. The wiki agrees: stun, sleep, immobilize, chain and silence; 15% rising to 35%;
  one action applying several CCs counts once [wiki: Crowd Control]. How it combines with debuff resist
  [unknown]. Hint: the Abrams page says Shoulder Charge's stun "ignores the debuff resist gained from"
  diminishing returns, so the game seems to implement DR as extra debuff resist [wiki: Abrams]; then it
  combines however debuff resist sources combine, which is itself unknown.

## 4. Worked examples (build 6913)

**A. Seven's Static Charge stun on an enemy.**
1. Base `StunDuration` 0.9 s [file]; with T3 +1.1 → 2.0 s [file + text].
2. Seven holds Duration Extender imbued on Static Charge (+22%): 2.0 × 1.22 = 2.44 s [× (1 + D) inferred;
   marker [file]].
3. Target has Debuff Reducer (25%): 2.44 × 0.75 = 1.83 s [wiki: the × (1 − R) rule; order with step 2
   inferred].
4. The 3.5 s delay before the stun is unchanged by step 2 (no marker) [file]. Debuff resist does **not**
   shorten the delay: the wiki lists Static Charge as "stun duration only" [wiki: Debuff Resist].
   **Contradiction with our tool:** `query.ability_numbers` applies the resist to every enemy debuff or
   crowd-control duration, so its 2.625 s for the delay is wrong by the wiki; the delay stays 3.5 s. (Not
   fixed here: `ontology/structured/` is outside this job.)

Reproduce: `python ontology/structured/query.py ability_numbers "Static Charge" --tier 3 --duration-pct 22
--cdr-pct 20 --target-resist-pct 25`.

**B. Static Charge cooldown with cooldown items.**
1. Base 42 s, T1 −20 → 22 s [file + text].
2. Superior Cooldown 20%: 22 × 0.8 = 17.6 s [wiki: % of base cooldown].
3. Add Spellslinger 5% (Compress Cooldown cannot be added: it is Superior Cooldown's component [wiki]):
   total CDR = 1 − 0.8 × 0.95 = 24%, 22 × 0.76 = 16.72 s [wiki: Ability Cooldown; the page uses this exact
   pair as its example]. Additive (25%) would have given 16.5 s.
4. Uptime of the 2.0 s stun at 17.6 s cooldown: 11% [inferred].

**C. Knockdown's stun with Superior Duration.**
1. Knockdown stun 0.5 s after a 2 s delay [file]. Item-data has no duration marker [file].
2. Superior Duration says "abilities and items" [text]; the base stun becomes 0.5 × 1.28 = 0.64 s; the
   bonus stun against airborne targets (up to +1.5 s, plus the fall) is not lengthened [wiki: Knockdown,
   Superior Duration notes].
3. Target's debuff resist does not shorten this stun [wiki: Debuff Resist, Knockdown; editor's note says
   this may be unintended, so it may change].

## 5. To test in the sandbox (Hero Testing, about two minutes each)

Updated 2026-12-13 after the wiki lookup (`wiki_lookups.md` §13). Removed as settled by the wiki: duration
stacking, cooldown stacking (both 1 − Π(1 − xᵢ)), item durations (yes, except fixed heals), Extra Charge on an
uncharged ability (not possible). The old tests 1 and 2 could not have been run anyway: Duration Extender and
Compress Cooldown are the components of Superior Duration and Superior Cooldown, so each pair is never owned
together. Still open, most useful first:

1. **Debuff resist stacking.** Buy Debuff Reducer (25%) and Weighted Shots (22%), two items that are not
   component and upgrade. Read Debuff Resist in the stat panel: 47% → additive; 41.5% → multiplicative (like
   every other stacking stat on the wiki); other → note it. If the panel does not show it, set the dummy
   convar `citadel_hero_testing_dummy_debuff_resist` [file] to 25 then 50 and read a debuff timer above the
   dummy to at least confirm d × (1 − R).
2. **Spirit scaling of upgrades (delta or replacement).** With known Spirit Power, take a T3 that "improves
   Spirit scaling" (Siphon Life: base k 0.6, T3 entry 0.12) and read the tooltip's added value: 0.72 × SP →
   delta (our reading); 0.12 × SP → replacement. Same test as `formulas.md` S8.
3. **Unmarked durations.** With Duration Extender imbued on Static Charge, time the delay before the stun
   (3.5 s expected unchanged; the wiki only says debuff resist leaves it alone) and the stun itself.
4. **Retroactive resist.** Get slowed, then buy/activate Unstoppable's passive resist mid-slow: does the
   remaining slow shorten?
5. **Ultimate-only / charge-only CDR with general CDR.** Superior Cooldown (20%) + Diviner's Kevlar (10%
   ultimate CDR): ultimate cooldown × 0.72 → one multiplicative pool; × 0.70 → added. Optional.
6. **CC diminishing returns with debuff resist.** Two stuns on a target with 25% debuff resist within 9 s;
   time the second stun. Needs a second player or bot. Optional.
7. **Flat cooldown cuts under CDR.** Does Witchmail's 4 s cut become shorter with CDR? Low value; optional.
8. **Confirm only (wiki-settled, cheap to check):** Superior Duration (28%) + Diviner's Kevlar (15%) on one
   marked duration: d × 1.388 (wiki) vs d × 1.43 (additive). Knockdown's stun on a dummy with debuff resist
   set (the wiki says it is not shortened and may be a bug, so it may change with a patch).
