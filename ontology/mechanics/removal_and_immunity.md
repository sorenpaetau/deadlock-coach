# Removal, immunity and what gets through

Game build 6913. Tags: `[file]` = a structured field (ability state masks, stat cards); `[text]` = in-game
tooltip text (english.json) or dated Valve patch notes in `changelogs/wiki/`; `[inferred]` = my reading;
`[wiki: Page]` = stated on that Deadlock Wiki page (CC BY-NC-SA 4.0, paraphrased; read 2026-12-12, see
[wiki_lookups.md](wiki_lookups.md)).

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
  tracker and the combat-status bullet-hit slow (see effects_notes.md and damage_and_stacking.md). Its
  `/v1/assets/items` `behaviours` field is empty for shop items.

**Bottom line:** the data alone can't tell you whether Dispel Magic removes a given effect. The general rule
is its text ("all non-ultimate negative effects") plus the two ModNoCleanse ultimates `[text]`/`[file]`. The
wiki keeps a curated list of what it removes; it is used below in place of guesses. Dated patch notes that
agree with it `[text]`: Doorman's Luggage Cart only immobilizes since 2026-04-10, "so Dispel Magic gets you
off"; Bebop Sticky Bomb drops on the ground when dispelled (2026-01-30). Also: the rejuvenator crystal
dispels non-ult debuffs (2026-11-26) `[text]`; debuffs purged by invulnerability play a sound (2024-10-24),
so `[inferred]` becoming Invulnerable (Ethereal Shift etc.) purges debuffs.

### Dispel Magic: what it removes `[wiki: Dispel Magic]`

The wiki list names what **is** removed. It has no "not removed" list, so an effect missing from it is
unconfirmed, not proven immune. No hero ultimate is on it, matching the "non-ultimate" rule. "Tn+" = only
once that upgrade is taken.

| hero | removed by Dispel Magic |
|---|---|
| Abrams | Siphon Life (one damage tick), Shoulder Charge (T1+) |
| Apollo | Disengaging Sigil, Riposte |
| Baba | Threadsap, Baba's Brew |
| Bebop | Exploding Uppercut, Sticky Bomb (the bomb falls off), Grapple Arm (T1+; also the brief slow after the drag) |
| Billy | Bashdown, Blasted |
| Calico | Gloom Bombs (T2+) |
| Celeste | Light Eater, Dazzling Trick |
| Deadman Danny | Chimera Mk1, Jettison Fuel |
| Drifter | Rend (T3+), Stalker's Mark |
| Dynamo | Kinetic Pulse |
| Graves | Jar of Dead (T2+), Grasping Hands, Essence Theft |
| Grey Talon | Rain of Arrows (T1+), Spirit Snare |
| Haze | Sleep Dagger (T1+), Fixation |
| Holliday | Powder Keg, Crackshot |
| Infernus | Napalm, Flame Dash (incl. the 1 s lingering burn), Afterburn |
| Ivy | Entangling Thorns, Stone Form |
| Kelvin | Frost Grenade, Arctic Beam |
| Lady Geist | Life Drain, Malice |
| Lash | Ground Strike (T2+), Flog (T1+) |
| McGinnis | Spectral Wall |
| Mina | Love Bites |
| Mirage | Fire Scarabs, Dust Devil, Djinn's Mark |
| Mo & Krill | Scorn (if cast at the same time; and its T3 debuffs), Burrow, Sand Blast |
| Paige | Bookwyrm, Captivating Read |
| Paradox | Pulse Grenade, Time Wall, Kinetic Carbine |
| Pocket | Barrage, Enchanter's Satchel (T3+) |
| Rat King | Scrap Grenade, Rat Swarm |
| Rem | Pillow Toss |
| Seven | Lightning Ball (T2+), Static Charge, Power Surge (T3+) |
| Shiv | Serrated Knives, Slice and Dice |
| Silver | Boot Kick, Entangling Bola |
| Silver (Transformed) | Mauling Leap, Tail Whack |
| Sinclair | Vexing Bolt (T1+) |
| Solomon | Setup Bishop, Rook Battery |
| The Doorman | Call Bell, Luggage Cart |
| Venator | Consecrating Grenade, Hex-Lined Snap Trap |
| Victor | Pain Battery (T1+), Aura of Suffering (one damage tick and the T1 debuffs) |
| Vindicta | Stake, Crow Familiar |
| Violet | Flow State, Still Life |
| Viscous | Splatter, Puddle Punch |
| Vyper | Screwjab Dagger, Lethal Venom |
| Warden | Alchemical Flask, Binding Word |
| Wraith | Card Trick |
| Yamato | Power Slash (T1+), Flying Slash, Crimson Slash |

Item debuffs removed `[wiki: Dispel Magic]`:
- Weapon: Stalker, Slowing Bullets, Spirit Shredder Bullets, Weakening Headshot, Hollow Point, Point Blank,
  Spirit Rend, Toxic Bullets, Capacitor, Crippling Headshot, Crushing Fists, Silencer.
- Vitality: Healbane, Lifestrike, Inhibitor, Siphon Bullets (the attacker keeps the health it gained),
  Phantom Strike.
- Spirit: Rusted Barrel, Spirit Strike, Bullet Resist Shredder, Cold Front, Mystic Slow, Mystic
  Vulnerability, Slowing Hex, Spirit Sap, Suppressor, Decay, Disarming Hex, Knockdown (only the debuff before
  the stun, not the stun), Silence Wave, Spirit Snatch, Arctic Blast, Escalating Exposure, Focus Lens,
  Lightning Scroll, Mystic Reverb, Spirit Burn, Vortex Web.
- Not on the list (unconfirmed either way): Cursed Relic, Alchemical Fire (a ground zone), Hunter's Aura and
  Juggernaut auras.

Who purges **ultimate** debuffs too `[wiki: Status Effects]`: Divine Barrier, Victor's Shocking Reanimation,
Yamato's Shadow Transformation. Not: Dispel Magic, Haze Smoke Bomb T3, Kelvin Frozen Shelter T3, Viscous The
Cube T3, Dynamo Quantum Entanglement T3.

## Item cleanses and immunities (what each item's text says)

| item | tier/slot | what it does | does NOT do / restriction | numbers | tag |
|---|---|---|---|---|---|
| Dispel Magic (`upgrade_reduce_debuff_duration`; renamed from Debuff Remover 2026-01-30) | Vitality T3 | "Purge all non-ultimate negative effects currently applied to you". If anything was removed: heal + move speed | "Cannot be used while Stunned or Slept"; does not purge ultimates | heal 250, +2m move speed 3s, cooldown 52s (2026-11-26), Spirit Resist 10% | [text] |
| Unstoppable | Vitality T4 | "Temporarily suppress negative status effects and become immune to Stun, Silence, Sleep, Root, and Disarm" | "Cannot be used while Stunned or Slept"; since 2025-01-12 does not block anti-heal | 5.5s, cooldown 60s, Debuff Resist 25%, +125 HP | [text] |
| Divine Barrier | Vitality T4 | barrier on target + "Remove all non-stun debuffs from the target"; this includes ultimate debuffs [wiki: Status Effects] | doesn't remove stuns | barrier 600 | [text]; [wiki: Status Effects] |
| Cheat Death | Vitality T4 | death immunity + "remove all non-stun debuffs" | doesn't remove stuns; you deal -60% damage and get -60% healing during it | 4.5s, cooldown 105s | [text] |
| Indomitable (`upgrade_auto_cleanse`; text under `upgrade_upgrade_auto_cleanse_desc`) | Vitality T4 | "The next Stun, Chain, Immobilize, Sleep, Silence or Fear is automatically cleansed", + barrier + 20% cooldown reduction on all abilities | one effect per cooldown; Disarm, Slow and Curse are not in the list | barrier 325 + 2×SP, cooldown 55s | [text] |
| Reactive Barrier | Vitality T2 | barrier when Stunned, Chained, Immobilized, Slept or Silenced | no cleanse | | [text] |
| Debuff Reducer | Vitality T2 | "Reduces the duration of all negative effects" | no removal | Debuff Resist 25% | [text] |
| Frenzy | Weapon T4 | below 50% HP: stats, and "existing debuffs on you are reduced" | | Debuff Resist 40% | [text] |
| Scourge | Spirit T4 | ally/self: spirit resist, debuff resist, "existing debuffs on the target are reduced" | | Debuff Resist 20%, 10s | [text] |
| Weighted Shots | Weapon T3 | debuff resist | | 22% | [text] |
| Blood Tribute | Weapon T3 | debuff resist | | | [text] |
| Ethereal Shift | Spirit T4 | become Invulnerable | can't act normally while shifted [inferred] | 4s, cooldown 37s | [text] |
| Metal Skin | Vitality T3 | immune to weapon damage from bullets (incl. Fixation's and NPC bullets) | spirit and melee get through; bullet on-hit effects and build-ups still land (Fixation stacks, Djinn's Mark, Slowing Bullets); no bullet evasion [wiki: Metal Skin, Weapon Damage] | 5s, cooldown 24s | [text]; [wiki: Metal Skin] |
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
| Shadow Transformation | Yamato | Unstoppable + Invulnerable (channel); buff has DisabledStateMask for Disarmed, Muted, Silenced, SilenceMovementAbilites, Slowed, Glitched, MeleeDisabledDebuff, DashDisabledDebuff; purges debuffs including ultimate ones [wiki: Status Effects] | [file] |
| Shocking Reanimation | Victor | purges debuffs including ultimate ones [wiki: Status Effects] | [wiki: Status Effects] |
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
| Divine Barrier / Cheat Death | remove non-stun debuffs once; Divine Barrier also removes ultimate debuffs [wiki: Status Effects] | stuns | [text] |
| Indomitable | the next Stun/Chain/Immobilize/Sleep/Silence/Fear | Disarm, slows, curse, anti-heal, the second CC in a chain | [text] |
| Ethereal Shift | everything while Invulnerable; purges debuffs on entry [inferred from 2024-10-24 note] | effects re-applied after it ends | [text]/[inferred] |
| Metal Skin | bullets | spirit (incl. Paradox Kinetic Carbine), melee, bullet on-hit effects and build-ups (e.g. Haze Fixation stacks) [wiki: Metal Skin, Weapon Damage] | [text] |
| Debuff Reducer / debuff resist | shortens negative effects | nothing fully blocked; how it interacts with stun durations isn't stated | [text] |
| Counterspell | one incoming ability parried | bullets; which abilities count as "spells" (AoE, ground zones, auras) isn't stated | [text] |
| Slow resist (Juggernaut, Enduring Speed, Fleetfoot) | reduces movement slow | fire-rate slows [inferred: separate stat] | [text] |
| Silence vs channels | — | Silence Wave and Sleep Dagger don't cancel channels (2024-06-20) | [text] |

## Not in the game files

1. Dispel Magic vs anything **not** on the wiki's removed list (Cursed Relic, Alchemical Fire's zone, the
   Hunter's Aura and Juggernaut auras, and any hero ability missing from the table). The list has no "not
   removed" side.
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

(Numbers 2 and 3 were settled and moved below; the other numbers are kept so older references still point
at the right item.)

### Settled from the wiki 2026-12-12

- Old #1, the Dispel Magic exception list: the wiki's curated removed list is the table above; no hero
  ultimate is on it. Ultimate debuffs are purged only by Divine Barrier, Victor's Shocking Reanimation and
  Yamato's Shadow Transformation `[wiki: Status Effects]`.
- Old #2, items' own debuffs: all item debuffs on the wiki list are removed, including every anti-heal item
  (Toxic Bullets, Crippling Headshot, Healbane, Inhibitor, Decay, Spirit Burn) and Silencer. Cursed Relic is
  not on the list (still open, #1).
- Old #3, delayed effects: Seven's Static Charge, Knockdown's pre-stun debuff and Lightning Scroll are
  removed `[wiki: Dispel Magic]`.
- Metal Skin: melee gets through (was `[inferred]`), and bullet on-hit effects still apply `[wiki: Metal Skin]`.
