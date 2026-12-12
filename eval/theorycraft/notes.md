# Theorycraft notes: what was missing, what the calculator couldn't do, what looks wrong

From the Rem and Celeste closed-book exercise (2026-12-12, build 6913). Ordered roughly by how much each gap
changed a decision.

## Things I wanted to know and could not find in the allowed pages

1. **Light Eater's on-hit rules (Celeste).** Does every bullet proc it, or is there an internal cooldown? Does
   it proc on Ricochet bounces, Tesla jumps or Mystic Shot? Is it blocked by Metal Skin / Plated Armor's on-hit
   prevention? Does Light Eater's own lifesteal stack with item lifesteal or diminish? This is the largest damage
   source in both Celeste builds and the calculator ignores it.
2. **How Radiant Daggers stacks are gained** (per hero hit, per cast, per target?) and whether the T3
   "+9% fire rate per stack" is real fire rate. Decides whether Daggers T3 is the best upgrade in the kit.
3. **Charge semantics.** Rem Pillow "charges 1, 8 s between charges" and T3 "AbilityCharges 1"; Celeste
   Daggers T1 "AbilityCharges 2". Are upgrade numbers deltas (I assumed yes: Pillow 2 charges, Daggers 3) and is
   "between charges" a minimum gap between throws? Does Rapid Recharge's "+14 SP for charged abilities" count?
4. **"Cooldown On Pillow Hit 5s"**: per hero hit or per throw; which abilities (all others, ultimate included?).
5. **Can Rem shoot or cast items while napping (Tag Along)?** T2/T3 buffs items and SP "while napping", so the
   answer decides the whole "backpack Rem" idea. The channel is CannotCancel with no channel time in the files.
6. **Whether upgrade items can be bought without the component** at full price (I assumed yes for Fortitude,
   Leech, Colossus, Lightning Scroll). The economy page only says an upgrade consumes its component.
7. **Rem's quirk "headshot damage taken 10%"** in `ontology/heroes/rem.md`. Is that +10% or only 10%? It changes
   Rem's effective HP against headshot heroes by a lot either way, and the formulas page says every hero's
   `CritDamageReceivedPercent` is 0, which seems to contradict it.
8. **Shining Wonder bounces on a single target**: can it bounce back to the same hero? With one enemy I counted
   one hit.
9. **Lightning Scroll on multi-hit ults**: one stun per target per cast, or per hit? With 14 bounces this
   matters.
10. **Dazzling Trick barrier**: does the 50% damage use the barrier's max or what is left; do enemy resists
    apply to it.
11. **Whether Divine Barrier / Cheat Death remove an ultimate sleep** (their text has no "non-ultimate" clause).
12. **Spiritual Overflow build-up rate**: how many shots (1.08 per shot) to fill it; for a 1.7 shots/s gun this
    is the difference between always-on and rarely-on.
13. Tag Along heal: is "Missing Health Burst +0.03 x SP" percentage points of missing HP? Does Healing Booster
    or Healing Tempo amplify it?

## Where the calculator could not model something that mattered

- **Per-hit ability damage (Light Eater)**: the biggest one. I wrote a hand model (`celeste_fight.py`, logged).
  A `--on-hit` option (damage per bullet, uptime) would cover Light Eater and similar kits.
- **Conditional weapon damage**: Opening Rounds +25%, Battle Vest +22%, Intensifying Magazine +45%, Spiritual
  Overflow +25% fire rate +30 SP. Build A for both heroes leans on these and the calc shows them as 0.
- **Conditional resists**: Escalating Resilience (up to 30% bullet resist) is the item that makes gun Rem
  tanky; the calc shows +0 resist. Colossus active (35/35) also 0. A "conditions on" switch would help.
- **Charges and cooldown reduction**: Rapid Recharge, Superior Cooldown, Pillow T3 charges, Daggers charges.
  The calc prints cooldowns "no CDR applied", so ability DPS over a fight can't be compared with gun DPS.
- **Fight-length totals**: the calc compares a 10 s gun window with one cast per ability. A "damage over T
  seconds" mode (casts = charges + T / cd) would make gun-vs-spirit choices honest.
- **Multi-target**: Ricochet, Daggers radius, Shining Wonder bounces, Pillow radius, Naptime radius.
- **Spirit amps** (Escalating Exposure, Daggers stacks): not applied; diminishing curve unknown anyway.
- **Healing** (Tag Along, Light Eater lifesteal, Leech): no sustain numbers, so tank comparisons are EHP only.
- **% max HP damage taken** (Toxic Bullets, Scourge): needed to value bought HP for a tank honestly.

## Places I suspect a page is wrong or unclear

- `ontology/heroes/rem.md` section 3 and `celeste.md` use tiers 3,3,3,2 at 32,100 souls (27 points). The
  economy page gives 26 points at that level (30 rows, 4 of them unlocks). Small, but the "late" tier
  assumption is one point over budget if tier costs are 1/2/5.
- `ontology/heroes/celeste.md` describes Light Eater on-hit as "not counted: per hit, the count is not in the
  files" and labels Celeste "hybrid" from a rotation that leaves it out. With the on-hit counted she is a gun
  whose damage is mostly spirit; the label and the "+10 SP adds 21.5 to the mid rotation" line undersell SP
  by roughly 3x for her.
- `removal_and_immunity.md` says Indomitable gives "20% cooldown reduction on all abilities"; `out/items.md`'s
  Indomitable card has no such stat. One of them is missing or wrong.
- `effects.md` silence table: Dazzling Trick silence 1.75 s; celeste.md T3 "+0.75 Silence Duration" agrees.
  Fine. But effects.md's movement-slow row for Shining Wonder says "Channelled (∞ s)" for an orb that is
  launched; the channel is presumably the aim/hold, worth checking.
- The Weapon investment counted toward Spiritual Overflow (a Weapon T4 with mostly spirit stats) is a real
  quirk worth confirming in the sandbox: it makes Overflow cross Weapon thresholds for spirit builds.

## Places I caught myself reaching for memory

- I had a vague prior that Rem is "a support" and Celeste is "a gun hero". I did not use either: Rem's Build A
  came from the calc ranking ammo and the 4,800 step, Celeste's from the on-hit arithmetic.
- I assumed upgrades can be bought outright without owning the component (item 6 above); that is a memory of
  how shops usually work, not a page fact.
