# Removal, immunity and what gets through

Game build 6913. Tags: `[file]` = a structured field (ability state masks, stat cards); `[text]` = in-game
tooltip text (english.json) or dated Valve patch notes in `changelogs/wiki/`; `[inferred]` = my reading.

## What the game files say about "can't be purged" and "ultimate"

- **`ModNoCleanse` appears exactly twice in the whole dump, both on hero ultimates** `[file]`:

  | ability | hero | modifier | full EnabledStateMask |
  |---|---|---|---|
  | Itani Lo Sahn (`ability_fencer_ultimate`) | Apollo | `FencerUltimateTarget/Cursed` | ModNoCleanse, HealingDisabled, Disarmed, Silenced, Muted, DashDisabledDebuff, SilenceMovementAbilites |
  | Singularity (`citadel_ability_self_vacuum`) | Dynamo | `VacuumauraTarget` | ModNoCleanse (+ pull) |

  The non-hero version of Apollo's curse (`CursedNonHero`) does *not* carry ModNoCleanse.
- **`MODIFIER_ATTRIBUTE_CANNOT_BE_PURGED` does not exist** anywhere in the dump (searched every json, csv and
  txt). The cleaned dump drops most modifier attributes.
- **No "is ultimate" flag on modifiers.** An ability is an ultimate only by its slot: slot 4 in
  `hero-data.json` `BoundAbilities` `[file]`. Item text says "non-ultimate", so `[inferred]` "ultimate debuff"
  means "a modifier created by a slot-4 ability".
- **No debuff/buff classification on hero or item modifiers.** `DebuffType: MODIFIER_DEBUFF_YES/NO` appears
  only on 6 NPC, pickup and zipline modifiers `[file]`.
- **`StatusEffectPriority`** (0-150) exists on 39 ability modifiers. It looks like UI ordering, not purge
  logic `[inferred]`.
- **deadlock-api `/v1/assets/modifiers`** (113 entries, saved to `data/api_assets/modifiers.json`) has no
  purge, dispel, debuff or ultimate fields either. It does have the CC-diminish watcher, the barrier decay
  tracker and the combat-status bullet-hit slow (see effects.md and damage_and_stacking.md). Its
  `/v1/assets/items` `behaviours` field is empty for shop items.

**Bottom line:** the data alone can't tell you whether Dispel Magic removes a given effect. You can only
apply its text rule ("all non-ultimate negative effects") plus the two ModNoCleanse ultimates, plus these
dated patch-note exceptions `[text]`:
- 2026-04-10: Doorman's Luggage Cart no longer stuns, only immobilizes, "so Dispel Magic gets you off".
- 2026-01-30: Bebop Sticky Bomb drops on the ground when dispelled.
- 2026-11-26: the rejuvenator crystal dispels non-ult debuffs.
- 2024-10-24: debuffs purged by invulnerability play a sound. `[inferred]` This means becoming Invulnerable
  (Ethereal Shift etc.) purges debuffs.

## Item cleanses and immunities (what each item's text says)

| item | tier/slot | what it does | does NOT do / restriction | numbers | tag |
|---|---|---|---|---|---|
| Dispel Magic (`upgrade_reduce_debuff_duration`; renamed from Debuff Remover 2026-01-30) | Vitality T3 | "Purge all non-ultimate negative effects currently applied to you". If anything was removed: heal + move speed | "Cannot be used while Stunned or Slept"; does not purge ultimates | heal 250, +2m move speed 3s, cooldown 52s (2026-11-26), Spirit Resist 10% | [text] |
| Unstoppable | Vitality T4 | "Temporarily suppress negative status effects and become immune to Stun, Silence, Sleep, Root, and Disarm" | "Cannot be used while Stunned or Slept"; since 2025-01-12 does not block anti-heal | 5.5s, cooldown 60s, Debuff Resist 25%, +125 HP | [text] |
| Divine Barrier | Vitality T4 | barrier on target + "Remove all non-stun debuffs from the target" | doesn't remove stuns | barrier 600 | [text] |
| Cheat Death | Vitality T4 | death immunity + "remove all non-stun debuffs" | doesn't remove stuns; you deal -60% damage and get -60% healing during it | 4.5s, cooldown 105s | [text] |
| Indomitable (`upgrade_auto_cleanse`; text under `upgrade_upgrade_auto_cleanse_desc`) | Vitality T4 | "The next Stun, Chain, Immobilize, Sleep, Silence or Fear is automatically cleansed", + barrier + 20% cooldown reduction on all abilities | one effect per cooldown; Disarm, Slow and Curse are not in the list | barrier 325 + 2×SP, cooldown 55s | [text] |
| Reactive Barrier | Vitality T2 | barrier when Stunned, Chained, Immobilized, Slept or Silenced | no cleanse | | [text] |
| Debuff Reducer | Vitality T2 | "Reduces the duration of all negative effects" | no removal | Debuff Resist 25% | [text] |
| Frenzy | Weapon T4 | below 50% HP: stats, and "existing debuffs on you are reduced" | | Debuff Resist 40% | [text] |
| Scourge | Spirit T4 | ally/self: spirit resist, debuff resist, "existing debuffs on the target are reduced" | | Debuff Resist 20%, 10s | [text] |
| Weighted Shots | Weapon T3 | debuff resist | | 22% | [text] |
| Blood Tribute | Weapon T3 | debuff resist | | | [text] |
| Ethereal Shift | Spirit T4 | become Invulnerable | can't act normally while shifted [inferred] | 4s, cooldown 37s | [text] |
| Metal Skin | Vitality T3 | immune to bullets | spirit and melee get through [inferred from wording] | 5s, cooldown 24s | [text] |
| Plated Armor | Vitality T4 | deflect bullets, chance to prevent on-hit effects | | 30% deflect, 50% on-hit prevention | [text] |
| Spellbreaker | Vitality T4 | reduces the next big spirit hit | | 65% reduction | [text] |
| Counterspell | Vitality T3 | spell parry (blocks an incoming ability) | `BehaviorDontTriggerSpellBlock` is on only 5 abilities, all non-playable kits (Dust Storm, Wrecking Ball, Occilioblade, Rutger Rocket Launcher, thumper_ability_1) [file], so no playable hero ability is flagged as unblockable | | [text] |
| Magic Carpet | Spirit T4 | "immune to slows" while flying | any action dismisses it | 12s | [text] |
| Juggernaut | Vitality T4 | Slow Resist | | 50% | [text] |
| Enduring Speed | Vitality T2 | Slow Resist | | 25% | [text] |
| Fleetfoot | Weapon T2 | Slow Resist (active) | | 40% for 5s | [text] |
| Leech | Vitality T4 | "Reduces the effect of enemy applied healing reduction" | no number given | | [text] |
| Celestial Blessing | T5 (Street Brawl only) | "extremely powerful cleanse" | not in normal mode | | [text] |
| Cursed Relic (enemy side) | Spirit T4 | "Removes all non-ultimate buffs" from the *target*, and since 2025-11-21 it dispels buffs | fixed 2025-12-16: no longer dispels Unstoppable targets | | [text] |

## Hero abilities that cleanse, resist or grant immunity

| ability | hero | effect | tag |
|---|---|---|---|
| Smoke Bomb T3 | Haze | "Dispels non-ult debuffs" (plus invisibility; PhaseOut Invulnerable mask) | [text] / [file] |
| Frozen Shelter T3 | Kelvin | "Purges non-ult debuffs for you and your allies" | [text] |
| Wretched Vapors T3 | Nurse Harrow | "Dispels non-ult debuffs" | [text] |
| The Cube T3 | Viscous | "Removes all non-ult Debuffs" (on an ally) | [text] |
| Kingside Knight T3 | Solomon | "On Self: Remove all debuffs after a move" (the text doesn't say "non-ult") | [text] |
| Quantum Entanglement T3 | Dynamo | "Reduces non-ult debuffs by 50%" | [text] |
| Shadow Transformation | Yamato | Unstoppable + Invulnerable (channel); buff has DisabledStateMask for Disarmed, Muted, Silenced, SilenceMovementAbilites, Slowed, Glitched, MeleeDisabledDebuff, DashDisabledDebuff | [file] |
| Seismic Impact T3 | Abrams | Unstoppable while leaping | [file] |
| Chain Gang T3 | Billy | Unstoppable | [file] |
| Last Stand T3 | Warden | Unstoppable; FearImmune | [file] |
| Power Slash | Yamato | Unstoppable while casting | [file] |
| Hotel Guest T3 | The Doorman | Unstoppable while channeling | [file] |
| Naptime T3 | Rem | Unstoppable while channeling | [file] |
| Rule, Ratannia! | Rat King | allies near the flag get SlowImmune | [file] |
| Rook Battery / Abstract Landscape | Solomon / Violet | modifier `Base/Immune` (immunity of some kind, see note) | [file] |
| Debuff resist | Abrams T3 +20%, Baba Granny Long Legs 25%, Bebop Sticky Bomb T3 +25%, Victor Jumpstart T3 +50%, Warden Willpower T3 +30% | | [text] |
| Invulnerable / untargetable | Apollo Riposte 0.3s and ult, Haze Smoke Bomb, Victor revive, Mina Sanguine Retreat, Calico Return to Shadows, Dynamo Quantum Entanglement, Solomon knight move, Pocket Enchanter's Satchel | | [text]/[file] |

## What the "Unstoppable" state actually is `[file]`

Every Unstoppable modifier (the item, and the hero versions above) has:
- `EnabledStateMask`: StatusImmune, SlowImmune, KnockdownImmune, Unstoppable
- `DisabledStateMask` (states it switches off while active): Disarmed, Muted, Silenced,
  SilenceMovementAbilites, Slowed, Glitched, MeleeDisabledDebuff, DashDisabledDebuff

Notes:
- **Slowed** is in the list, so Unstoppable also nullifies slows `[file]`. The item tooltip doesn't mention this.
- `Stunned`, `Immobilized` and `Sleep` are not in the DisabledStateMask. `[inferred]` They are blocked through
  `StatusImmune` instead, since the tooltip names Stun/Sleep/Root.
- Healing reduction is not in any mask. The 2025-01-12 patch confirms anti-heal gets through `[text]`.
- Damage, DoT, resist shred and damage amps are not status states, so they get through `[inferred]`.

### What gets through each defensive tool

| defensive tool | blocks | gets through | tag |
|---|---|---|---|
| Dispel Magic | removes non-ultimate negatives already on you | ultimate debuffs (incl. Apollo curse and Dynamo Singularity [file]); can't be cast while Stunned or Slept, so you can't dispel an active stun; anything applied after the cast | [text] |
| Unstoppable | Stun, Silence, Sleep, Root, Disarm; Slows, Curse/Glitch, Disarm via mask | anti-heal (2025-01-12); damage; resist shred [inferred]; Rabbit Hex and Baba pigeon are *blocked* (2025-01-19, 2026-11-26) | [file]/[text] |
| Divine Barrier / Cheat Death | remove non-stun debuffs once | stuns | [text] |
| Indomitable | the next Stun/Chain/Immobilize/Sleep/Silence/Fear | Disarm, slows, curse, anti-heal, the second CC in a chain | [text] |
| Ethereal Shift | everything while Invulnerable; purges debuffs on entry [inferred from 2024-10-24 note] | effects re-applied after it ends | [text]/[inferred] |
| Metal Skin | bullets | spirit, melee [inferred], all status effects | [text] |
| Debuff Reducer / debuff resist | shortens negative effects | nothing fully blocked; how it interacts with stun durations isn't stated | [text] |
| Counterspell | one incoming ability parried | bullets; which abilities count as "spells" (AoE, ground zones, auras) isn't stated | [text] |
| Slow resist (Juggernaut, Enduring Speed, Fleetfoot) | reduces movement slow | fire-rate slows [inferred: separate stat] | [text] |
| Silence vs channels | — | Silence Wave and Sleep Dagger don't cancel channels (2024-06-20) | [text] |

## Not in the game files

1. **The exact Dispel Magic exception list.** Which hero ultimates' debuffs survive it (only 2 are flagged
   ModNoCleanse in data), and whether a "non-ultimate" debuff applied by an ultimate's *upgrade* counts.
2. Whether **items' own debuffs** (Silencer, Cursed Relic, Toxic Bullets bleed, Decay, Inhibitor, Crippling
   Headshot) are all purgeable. No item has modifier data in the dump.
3. Whether **delayed effects** (Seven Static Charge, Knockdown's 2s delay, Lightning Scroll's 3s delay) are
   removed by Dispel before they fire. This is very likely for Static Charge, but it's wiki knowledge, not
   file knowledge.
4. Whether Unstoppable blocks **pulls and knock-ups** (Grapple Arm, Lasso, Vortex Web, Puddle Punch) or only
   "knockdown".
5. How **Debuff Resist** stacks across items (additive or diminishing) and whether it applies to stuns,
   displacement and DoTs.
6. What **Leech** reduces enemy healing reduction by (no number in the text).
7. What `Base/Immune` on Solomon Rook Battery and Violet Abstract Landscape grants.
8. Whether Invulnerability purges debuffs (only inferred from a 2024 sound-effect patch note).
9. Which hero abilities Counterspell actually blocks. Only non-playable kits carry
   `BehaviorDontTriggerSpellBlock`, so the playable exceptions (AoE zones, auras, ultimates?) are untested.
10. Whether Kingside Knight T3's "Remove all debuffs" includes ultimates (the text omits "non-ult").
