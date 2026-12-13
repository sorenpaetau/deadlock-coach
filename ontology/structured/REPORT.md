# Interaction audit · build 6913

473 entities (ability × 180, effect × 92, hero × 45, item × 156), 1847 relations and 26 general rules.

[Interaction questions](#interaction-questions) · [Review decisions](README.md#review-decisions) · [Six reference cards](#six-reference-cards)

| Relation | file | text | inferred | Total |
|---|---:|---:|---:|---:|
| applies | 58 | 598 | 6 | 662 |
| blocks | 0 | 16 | 0 | 16 |
| has_ability | 180 | 0 | 0 | 180 |
| reduces | 39 | 6 | 0 | 45 |
| removes | 0 | 8 | 0 | 8 |
| scales_with | 873 | 0 | 0 | 873 |
| upgrades_into | 63 | 0 | 0 | 63 |
| Total | 1213 | 628 | 6 | 1847 |

## Interaction questions

Run these with `python ontology/structured/query.py` followed by the lookup below. Pass means the query returned the expected distinctions for build 6913, including explicit unknowns. It does not certify an interaction in a live match.

| Check | Question | Lookup | Answer fragments or discrepancy |
|---|---|---|---|
| Pass | Is Binding Word an ultimate, and when does it silence? | `ability "Binding Word"` | Warden 3 / Binding Word, after 2.8s for 1.75s, T3 applies silence |
| Pass | Who gets the Radiant Daggers amplification? | `ability "Radiant Daggers"` | spirit damage amp on self 6%, up to 6 stacks for 30s |
| Pass | What happens to Fixation when Sleep Dagger reaches T2? | `interaction "Sleep Dagger" Fixation` | T2 applies fixation stacks, 15 stacks |
| Pass | What can reset Grapple Arm? | `interaction "Exploding Uppercut" "Grapple Arm"` | T3 applies cooldown reset, on hero hit |
| Pass | How can Bounce Pad change Spirit Lasso? | `interaction "Bounce Pad" "Spirit Lasso"` | 2.25s (+1.25s), extended when using Bounce Pad |
| Pass | Which damage exception is named during petrification? | `interaction "Petrifying Bola" "Lethal Venom"` | blocks damage except Lethal Venom |
| Pass | Who receives Rem's self-casts during Tag Along? | `ability "Tag Along"` | self-casts target the attached ally, item range on self 35%, healing on ally and self |
| Pass | Which interruptions does Traveler's T3 prevent? | `ability Traveler` | damage, stun, root, sleep or movement silence, T3 blocks interrupt on self, damage only |
| Pass | Who loses healing when Cheat Death triggers? | `item "Cheat Death"` | healing reduction on self 60% for 4.5s |
| Pass | Which sources reduce an enemy's healing? | `what_applies "healing reduction" --target enemy` | Healbane, 35% for 8s, Toxic Bullets |
| Pass | What triggers Healbane's heal and who receives it? | `item Healbane` | healing on self 170 HP, enemy hero dies under its healing reduction |
| Pass | Which item effects can address Last Stand's healing? | `what_answers healing --source "Last Stand"` | inferred · Healbane, spirit damage |
| Pass | What can prevent sleep or remove it automatically? | `what_answers sleep` | Unstoppable active blocks sleep, Indomitable passive removes sleep |
| Pass | Can I use Dispel Magic before and after Static Charge detonates? | `interaction "Dispel Magic" "Static Charge"` | 3.5s, class candidate, 0.9s, activation blocked |
| Pass | Does Dispel Magic cover Pocket's Affliction? | `interaction "Dispel Magic" Affliction` | excluded ultimate |
| Pass | Which part of Static Charge scales with Duration Extender? | `interaction "Duration Extender" "Static Charge"` | imbued ability only, StunDuration (base 0.9) |
| Pass | Can Mystic Expansion affect both distance and radius? | `interaction "Mystic Expansion" "Static Charge"` | AbilityCastRange (base 15), ShockRadius (base 5) |
| Pass | Does Echo Shard's non-ultimate rule include Binding Word? | `interaction "Echo Shard" "Binding Word"` | conditional reset, Warden 3 / Binding Word |
| Pass | Can Echo Shard reset Last Stand? | `interaction "Echo Shard" "Last Stand"` | excluded ultimate, Warden ult / Last Stand |
| Pass | Does the no-cleanse flag matter for Indomitable? | `interaction Indomitable Singularity` | excluded by no-cleanse flag |
| Pass | Do the files establish a cleanse for Storm Cloud's damage ticks? | `what_answers "periodic damage" --source "Storm Cloud"` | periodic damage on enemy, Interaction unknown |
| Pass | Which part of Metal Skin answers Bullet Dance? | `interaction "Metal Skin" "Bullet Dance"` | innate reduces bullet damage on self 12%, active blocks bullet damage on self for 5s |
| Pass | Does the evidence establish Metal Skin versus Tankbuster? | `interaction "Metal Skin" Tankbuster` | Unknown interaction |
| Pass | Are Capacitor's two triggers and timers separate? | `item Capacitor` | built from Tesla Bullets, cooldown 40s, passive cooldown 0.2s, active applies slow, passive applies chain lightning |
| Pass | Do both heroes and items supply responses in a matchup? | `matchup Seven Haze` | Smoke Bomb T3 removes debuffs, Indomitable passive removes stun, Metal Skin active blocks bullet damage |

## Entities with no incoming or outgoing relation (1)

Class rules are counted separately. An item may still have stats or a rule.

`item:extra_regen`

## Ability tooltip mentions without a matching effect relation (24 abilities)

Review candidates only. Text can describe a restriction, immunity or trigger. Class rules are never expanded into effect relations. The scan looks for words, including negations and mentions of other targets. For example, Frozen Shelter's freeze and invulnerability wording concerns objectives. Sleep Dagger says it does not interrupt channels.

- Apollo / Itani Lo Sahn — slow
- Deadman Danny / Chimera Mk1 — slow
- Drifter / Stalker's Mark — damage_over_time, healing
- Haze / Sleep Dagger — interrupt, invisibility
- Infernus / Napalm — healing
- Kelvin / Arctic Beam — freeze
- Kelvin / Frost Grenade — freeze
- Kelvin / Frozen Shelter — freeze, invulnerability
- Lady Geist / Soul Exchange — swap
- Lash / Grapple — pull
- McGinnis / Mini Turret — damage_over_time
- Mirage / Traveler — healing, root, silence, sleep, stun
- Nurse Harrow / Wretched Vapors — healing
- Pocket / Affliction — healing_reduction
- Rem / Lil Helpers — healing
- Rem / Tag Along — barrier, stun
- Silver / Lycan Curse — curse
- Silver (Transformed) / Lycan Curse — curse
- Sinclair / Rabbit Hex — interrupt
- Venator / Consecrating Grenade — healing
- Vindicta / Crow Familiar — healing
- Vyper / Lethal Venom — healing, petrify
- Warden / Binding Word — curse
- Yamato / Crimson Slash — slow

## Comparison with [effects.md](../mechanics/effects.md)

Matched 241 of 290 sources in 287 rows after splitting grouped names. A match needs the same owner, source, effect family, action, target and any explicit tier in the source name. Pulls and lifts both count under displacement. Values, timing and other conditions still need review. The prose can also be wrong.

Compared 757 effect relations and class rules. 248 have a row. Ownership, scaling and upgrades fall outside these tables. The summary counts are skipped, so healing reduction has no source table here.

### Unmatched prose sources (49)

- [L87](../mechanics/effects.md#L87) Arctic Blast — Stun
- [L105](../mechanics/effects.md#L105) Lady Geist / Life Drain — Silence
- [L131](../mechanics/effects.md#L131) Yamato / Shadow Transformation — Movement silence
- [L144](../mechanics/effects.md#L144) Silver / Boot Kick — Disarm
- [L145](../mechanics/effects.md#L145) Vindicta / Stake — Disarm
- [L148](../mechanics/effects.md#L148) Apollo / Disengaging Sigil — Disarm
- [L149](../mechanics/effects.md#L149) Paige / Plot Armor — Disarm
- [L171](../mechanics/effects.md#L171) Silver / Boot Kick — Immobilize / root
- [L172](../mechanics/effects.md#L172) Silver / Entangling Bola — Immobilize / root
- [L173](../mechanics/effects.md#L173) The Doorman / Luggage Cart — Immobilize / root
- [L174](../mechanics/effects.md#L174) Vindicta / Stake — Immobilize / root
- [L201](../mechanics/effects.md#L201) Kelvin / Frozen Shelter — Hex / transform, petrify, freeze, time stop
- [L203](../mechanics/effects.md#L203) Paradox / Time Wall — Hex / transform, petrify, freeze, time stop
- [L227](../mechanics/effects.md#L227) Abrams / Seismic Impact — Displacement
- [L237](../mechanics/effects.md#L237) Ivy / Stone Form — Displacement
- [L241](../mechanics/effects.md#L241) Mo & Krill / Combo — Displacement
- [L250](../mechanics/effects.md#L250) Solomon / Develop Queen — Displacement
- [L252](../mechanics/effects.md#L252) Calico / Gloom Bombs — Displacement
- [L272](../mechanics/effects.md#L272) Billy / Bashdown — Movement slow
- [L276](../mechanics/effects.md#L276) Deadman Danny / Jettison Fuel — Movement slow
- [L285](../mechanics/effects.md#L285) Infernus / Concussive Combustion — Movement slow
- [L294](../mechanics/effects.md#L294) McGinnis / Mini Turret — Movement slow
- [L313](../mechanics/effects.md#L313) Solomon / Kingside Knight — Movement slow
- [L314](../mechanics/effects.md#L314) Solomon / Rook Battery — Movement slow
- [L317](../mechanics/effects.md#L317) Venator / Gutshot — Movement slow
- [L318](../mechanics/effects.md#L318) Venator / Ira Domini — Movement slow
- [L321](../mechanics/effects.md#L321) Violet / Living Ink — Movement slow
- [L323](../mechanics/effects.md#L323) Violet / Still Life — Movement slow
- [L355](../mechanics/effects.md#L355) Billy / Chain Gang — Fire-rate slow
- [L355](../mechanics/effects.md#L355) Billy / Bashdown — Fire-rate slow
- [L362](../mechanics/effects.md#L362) The Doorman / Call Bell — Fire-rate slow
- [L367](../mechanics/effects.md#L367) Disarming Hex — Fire-rate slow
- [L386](../mechanics/effects.md#L386) Lady Geist / Soul Exchange T3 — Damage over time / bleed
- [L389](../mechanics/effects.md#L389) Graves / Essence Theft — Damage over time / bleed
- [L396](../mechanics/effects.md#L396) Torment Pulse — Damage over time / bleed
- [L405](../mechanics/effects.md#L405) Billy / Blasted — Resist shred
- [L409](../mechanics/effects.md#L409) Warden / Binding Word — Resist shred
- [L410](../mechanics/effects.md#L410) Ivy / Air Drop — Resist shred
- [L416](../mechanics/effects.md#L416) Viscous / Goo Ball — Resist shred
- [L417](../mechanics/effects.md#L417) Billy / Wrecked — Resist shred
- [L417](../mechanics/effects.md#L417) Bebop / Grapple Arm — Resist shred
- [L434](../mechanics/effects.md#L434) Armor Piercer — Resist shred
- [L435](../mechanics/effects.md#L435) Tankbuster — Resist shred
- [L448](../mechanics/effects.md#L448) Drifter / Bloodscent — Damage-taken amp on target
- [L449](../mechanics/effects.md#L449) Pocket / Barrage — Damage-taken amp on target
- [L450](../mechanics/effects.md#L450) Violet / Flow State — Damage-taken amp on target
- [L465](../mechanics/effects.md#L465) Apollo / Itani Lo Sahn — Outgoing damage reduction on target
- [L469](../mechanics/effects.md#L469) Spirit Sap — Outgoing damage reduction on target
- [L469](../mechanics/effects.md#L469) Focus Lens — Outgoing damage reduction on target

### Relations and rules without a row (509)

Grouped by action, effect or class, and target. Many benefits and defenses have no table.

- **applies ability_duration (self)** — Duration Extender passive
- **applies ability_radius (self)** — Mystic Expansion passive
- **applies ability_range (self)** — Ballistic Enchantment passive, Mystic Expansion passive
- **applies ability_trigger (enemy)** — Rat King / Rule, Ratannia!
- **applies accuracy_reduction (enemy)** — The Doorman / Call Bell
- **applies barrier (ally)** — Baba / Baba's Brew, Divine Barrier active, Guardian Ward active, Ivy / Air Drop T2, Paige / Plot Armor, Solomon / Kingside Knight
- **applies barrier (self)** — Celeste / Dazzling Trick, Diviner's Kevlar passive, Grit active, Indomitable passive, Majestic Leap active, Mirage / Traveler, Paradox / Paradoxical Swap T1, Rat King / Royal Pestments, Reactive Barrier passive, Solomon / Kingside Knight, Spirit Shielding passive, The Doorman / Doorway T2, Vyper / Slither T3, Warden / Willpower, Weapon Shielding passive, Wraith / Project Mind T2
- **applies barrier_amp (self)** — Rem / Tag Along T2
- **applies bullet_damage (enemy)** — Armor Piercer passive, Haze / Bullet Dance, Ricochet passive
- **applies bullet_evasion (self)** — Haze / Bullet Dance, Mirage / Dust Devil
- **applies bullet_lifesteal (ally)** — Ivy / Kudzu Connection
- **applies bullet_lifesteal (self)** — Active Reload passive, Bullet Lifesteal innate, Frenzy innate, Fury Trance innate, Grey Talon / Rain of Arrows T3, Haze / Smoke Bomb T3, Leech innate, Vampiric Burst active, Vampiric Burst innate
- **applies bullet_on_hit (self)** — Vindicta / Flight
- **applies bullet_resist (ally)** — Heroic Aura passive
- **applies bullet_resist (self)** — Apollo / Flawless Advance T2, Bullet Resilience passive, Colossus active, Escalating Resilience passive, Kelvin / Ice Path T1, Mo & Krill / Burrow, Mo & Krill / Combo T2, Seven / Storm Cloud T1, Silver (Transformed) / Lycan Curse T1, Silver / Lycan Curse T1, Viscous / Goo Ball, Warden / Last Stand, Warp Stone active, Yamato / Power Slash, Yamato / Shadow Transformation
- **applies bullet_resist_shred (enemy)** — Drifter / Stalker's Mark T1, Dynamo / Kinetic Pulse T2, Grey Talon / Spirit Snare T2, Hollow Point passive, Rat King / Rat Swarm, Vindicta / Crow Familiar, Vyper / Screwjab Dagger T2 ×2
- **applies chain_lightning (enemy)** — Capacitor passive, Tesla Bullets passive
- **applies charge_restore (self)** — Billy / Blasted T2, Recharging Rush passive
- **applies cooldown_reduction (self)** — Compress Cooldown passive
- **applies cooldown_reset (self)** — Bebop / Exploding Uppercut T3, Echo Shard active, Refresher active
- **applies damage_amp (enemy)** — Billy / Blasted, Venator / Hex-Lined Snap Trap T3
- **applies damage_deferral (ally)** — Nurse Harrow / Wretched Vapors
- **applies damage_deferral (self)** — Shiv / Bloodletting
- **applies damage_over_time (enemy)** — Nurse Harrow / Leech Therapy, Rat King / Rat Swarm
- **applies damage_reduction (ally)** — Ivy / Air Drop
- **applies damage_reduction (self)** — Cheat Death passive, Cursed Relic active, Golden Goose Egg innate
- **applies dash_reduction (enemy)** — Celeste / Shining Wonder, Colossus active, Haze / Sleep Dagger T3, McGinnis / Heavy Barrage T1, Mo & Krill / Sand Blast T2, Mystic Slow passive, Rem / Naptime, Slowing Bullets passive, Slowing Hex active, Victor / Aura of Suffering T1, Vortex Web active, Weighted Shots passive
- **applies dash_reduction (self)** — Metal Skin active
- **applies death_immunity (self)** — Cheat Death passive
- **applies early_detonation (self)** — Grey Talon / Charged Shot
- **applies extra_bounce (self)** — Celeste / Dazzling Trick T3
- **applies extra_projectiles (self)** — Mina / Nox Nostra
- **applies fire_rate (ally)** — Healing Tempo passive, Heroic Aura active, Ivy / Kudzu Connection, Paige / Plot Armor T1, Rat King / Rule, Ratannia!
- **applies fire_rate (self)** — Active Reload passive, Apollo / Disengaging Sigil T1, Battle Vest passive, Blood Tribute active, Burst Fire passive, Celeste / Radiant Daggers T3, Deadman Danny / Jettison Fuel T2, Frenzy passive, Fury Trance active, Glass Cannon passive, Haze / Bullet Dance, Healing Tempo passive, Heroic Aura active, Kinetic Dash passive, Lady Geist / Soul Exchange T3, Mercurial Magnum passive, Mina / Love Bites T3, Mina / Sanguine Retreat T1, Mirage / Traveler T1, Quicksilver Reload passive, Silver (Transformed) / Lycan Curse, Silver / Lycan Curse, Silver / Slam Fire, Spellslinger passive, Spiritual Overflow passive, Vampiric Burst active, Victor / Shocking Reanimation T1, Violet / Living Ink T2, Wraith / Full Auto
- **applies fire_rate_slow (enemy)** — Kelvin / Frozen Shelter T2, Nurse Harrow / Lurking Terrors, Pocket / Enchanter's Satchel T3, Warden / Alchemical Flask T3
- **applies fixation_stacks (enemy)** — Haze / Sleep Dagger T2
- **applies healing (ally)** — Dynamo / Rejuvenating Aurora, Healing Nova active, Healing Rite active, Ivy / Kudzu Connection, Kelvin / Frost Grenade, Kelvin / Frozen Shelter, Lady Geist / Life Drain, McGinnis / Medicinal Specter, Nurse Harrow / Healing Needles, Paige / Rallying Charge, Rem / Tag Along ×2, Rescue Beam active, Viscous / The Cube
- **applies healing (self)** — Abrams / Infernal Resilience, Abrams / Siphon Life, Apollo / Flawless Advance T1, Bebop / Exploding Uppercut T3, Bebop / Hyper Beam T3, Calico / Leaping Slash, Calico / Return to Shadows T3, Counterspell passive, Deadman Danny / Chimera Mk1 T2, Dispel Magic active, Drifter / Bloodscent T2, Fortitude passive, Graves / Jar of Dead T1, Headhunter passive, Healbane passive, Healing Nova active, Ivy / Stone Form, Lady Geist / Life Drain, Lash / Flog, Lifestrike passive, Melee Lifesteal passive, Mina / Rake, Mo & Krill / Scorn, Mystic Regeneration passive, Nurse Harrow / Leech Therapy, Radiant Regeneration passive ×2, Rebuttal passive, Restorative Locket active, Restorative Shot passive, Silver (Transformed) / Go For The Throat, Veil Walker passive, Victor / Jumpstart, Victor / Pain Battery T3, Warden / Last Stand, Wraith / Card Trick, Yamato / Crimson Slash, Yamato / Shadow Transformation
- **applies healing_amp (self)** — Healing Booster passive, Healing Tempo innate
- **applies healing_reduction (enemy)** — Crippling Headshot passive, Decay active, Drifter / Stalker's Mark T3, Healbane passive, Infernus / Napalm T3, Inhibitor passive, Spirit Burn passive, Toxic Bullets passive, Venator / Consecrating Grenade, Vindicta / Crow Familiar T1, Vyper / Lethal Venom T2
- **applies healing_reduction (self)** — Cheat Death passive
- **applies health_swap (enemy)** — Lady Geist / Soul Exchange
- **applies interrupt (enemy)** — Cursed Relic active, Grey Talon / Spirit Snare
- **applies invisibility (self)** — Haze / Smoke Bomb, Shadow Weave active, Veil Walker passive
- **applies invulnerability (ally)** — Solomon / Kingside Knight, Viscous / The Cube
- **applies invulnerability (self)** — Apollo / Itani Lo Sahn, Apollo / Riposte, Ethereal Shift active, Ivy / Stone Form, Victor / Shocking Reanimation, Yamato / Shadow Transformation
- **applies item_duration (self)** — Rem / Tag Along T2
- **applies item_lock (enemy)** — Cursed Relic active
- **applies item_range (self)** — Rem / Tag Along T2
- **applies knockback (ally)** — Bebop / Exploding Uppercut
- **applies knockback (enemy)** — Seven / Storm Cloud
- **applies knockup (ally)** — Holliday / Bounce Pad, Viscous / Puddle Punch
- **applies knockup (enemy)** — Deadman Danny / Chimera Mk1, Holliday / Bounce Pad, Rat King / Rule, Ratannia!
- **applies lifesteal (self)** — Apollo / Riposte T3, Infernus / Concussive Combustion T2, Infernus / Napalm T2, Mo & Krill / Combo T1, Mystic Reverb passive, Viscous / Puddle Punch T2
- **applies lift (enemy)** — Deadman Danny / Close The Deal, Lash / Death Slam
- **applies max_health_steal (enemy)** — Siphon Bullets passive
- **applies melee_damage_bonus (self)** — Colossus active
- **applies melee_lifesteal (self)** — Abrams / Infernal Resilience T2, Baba / Granny Long Legs T3
- **applies melee_resist_shred (enemy)** — Calico / Gloom Bombs T2
- **applies move_speed (ally)** — Divine Barrier active, Dynamo / Rejuvenating Aurora T1, Guardian Ward active, Healing Tempo passive, Heroic Aura active, Holliday / Bounce Pad T2, Kelvin / Ice Path, Rat King / Rule, Ratannia!, Rem / Lil Helpers, Viscous / The Cube T1
- **applies move_speed (enemy)** — Sinclair / Rabbit Hex
- **applies move_speed (self)** — Baba / Granny Long Legs, Bebop / Sticky Bomb T3, Calico / Ava, Calico / Return to Shadows, Celeste / Dazzling Trick T1, Dispel Magic active, Fleetfoot active, Fortitude passive, Healing Tempo passive, Heroic Aura active, Mirage / Traveler T1, Mo & Krill / Burrow, Paradox / Kinetic Carbine, Seven / Power Surge T2, Surge of Power passive, Venator / Ira Domini T1, Victor / Jumpstart, Warden / Willpower
- **applies movement_silence (enemy)** — Billy / Chain Gang, Rem / Naptime, Wraith / Telekinesis
- **applies outgoing_damage_amp (ally)** — Ivy / Air Drop, Paige / Plot Armor
- **applies outgoing_damage_amp (self)** — Bebop / Grapple Arm T1, Calico / Ava T3, Drifter / Bloodscent, Haze / Fixation, Lash / Grapple T2, Pocket / Barrage, Pocket / Flying Cloak T2, Shiv / Killing Blow, Violet / Flow State T3, Warden / Binding Word T1
- **applies periodic_damage (enemy)** — Abrams / Siphon Life, Deadman Danny / Close The Deal, Deadman Danny / Jettison Fuel, Dynamo / Singularity, Ivy / Entangling Thorns, Lady Geist / Essence Bomb T3, Mo & Krill / Combo, Nurse Harrow / Lurking Terrors, Seven / Storm Cloud, Victor / Aura of Suffering, Violet / Still Life
- **applies periodic_damage (self)** — Victor / Aura of Suffering
- **applies pull (ally)** — Bebop / Grapple Arm, The Doorman / Luggage Cart
- **applies reveal (enemy)** — Drifter / Eternal Night, Mirage / Djinn's Mark, Stalker passive, Venator / Hex-Lined Snap Trap, Violet / Abstract Landscape
- **applies root (enemy)** — Vortex Web active
- **applies self_cast_redirect (self)** — Rem / Tag Along
- **applies silence (self)** — Fury Trance active
- **applies slow (enemy)** — Grey Talon / Spirit Snare, Ivy / Entangling Thorns, Kelvin / Frozen Shelter, Lash / Flog T1, Mystic Reverb passive, Pocket / Enchanter's Satchel T3, Point Blank passive, Silver / Entangling Bola, Victor / Aura of Suffering T1, Vindicta / Stake, Violet / Abstract Landscape, Weighted Shots passive
- **applies slow (self)** — McGinnis / Heavy Barrage, Metal Skin active
- **applies spirit_damage (enemy)** — Grey Talon / Charged Shot, McGinnis / Mini Turret, Mercurial Magnum passive ×2, Mystic Burst passive, Mystic Shot passive, Quicksilver Reload passive, Tankbuster passive, Torment Pulse passive
- **applies spirit_damage_amp (self)** — Celeste / Radiant Daggers
- **applies spirit_lifesteal (ally)** — Spirit Rend passive, Spirit Shredder passive, Violet / Abstract Landscape T2
- **applies spirit_lifesteal (self)** — Celeste / Light Eater, Grey Talon / Rain of Arrows T3, Infuser active, Infuser innate, Leech innate, Mystic Reverb innate, Spirit Lifesteal innate, Spirit Rend passive, Spirit Shredder passive, Spiritual Overflow innate, Spiritual Overflow passive
- **applies spirit_power (ally)** — Violet / Abstract Landscape
- **applies spirit_power (self)** — Arcane Surge passive, Spirit Snatch passive, Surge of Power passive, Yamato / Flying Slash T2
- **applies spirit_power_reduction (enemy)** — Baba / Threadsap, Focus Lens active, Spirit Sap active, Spirit Snatch passive
- **applies spirit_resist (ally)** — McGinnis / Medicinal Specter T3, Rem / Lil Helpers, Scourge active
- **applies spirit_resist (self)** — Colossus active, Ethereal Shift active, Fury Trance active, Lady Geist / Soul Exchange T3, Mo & Krill / Burrow, Silver (Transformed) / Lycan Curse T1, Silver / Lycan Curse T1, Spirit Resilience passive, Spirit Snatch passive, Viscous / Goo Ball, Warden / Last Stand, Yamato / Shadow Transformation
- **applies spirit_resist_shred (enemy)** — Baba / Baba's Brew, Graves / Essence Theft, Paige / Captivating Read T3, Spirit Strike passive, Vindicta / Crow Familiar
- **applies stamina_lock (enemy)** — Apollo / Riposte, Capacitor active, Nurse Harrow / Lurking Terrors, Silver / Entangling Bola, Wraith / Telekinesis
- **applies stamina_lock (self)** — Fury Trance active
- **applies stamina_loss (enemy)** — Warden / Alchemical Flask T1
- **applies stamina_regen_lock (enemy)** — Arctic Blast active, Kelvin / Frost Grenade T2, Rem / Naptime T1, Silver / Entangling Bola
- **applies stamina_regen_lock (self)** — Fury Trance active
- **applies static_charge (enemy)** — Seven / Static Charge
- **applies stun (enemy)** — Lash / Death Slam
- **applies stun (self)** — Deadman Danny / Chimera Mk1
- **applies swap (self)** — Sinclair / Spectral Assistant
- **applies teleport (self)** — Mirage / Traveler
- **applies tether (enemy)** — Vindicta / Stake
- **applies ultimate_copy (self)** — Sinclair / Audience Participation
- **applies unstoppable (self)** — Abrams / Seismic Impact T3, Billy / Chain Gang T3, Rem / Naptime T3, The Doorman / Hotel Guest T3, Warden / Last Stand T3
- **applies untargetable (self)** — Calico / Return to Shadows, Dynamo / Quantum Entanglement, Mina / Sanguine Retreat
- **applies vision_reduction (enemy)** — Drifter / Eternal Night
- **applies weapon_damage (self)** — Ballistic Enchantment passive, Battle Vest passive, Berserker passive, Hollow Point passive, Intensifying Magazine passive, Lucky Shot passive, Shadow Weave active, Split Shot active, Vindicta / Assassinate
- **blocks bullet_damage (self)** — Metal Skin active, Plated Armor passive
- **blocks bullet_on_hit (self)** — Plated Armor passive
- **blocks debuff (self)** — Counterspell passive, Yamato / Shadow Transformation
- **blocks disarm (self)** — Unstoppable active
- **blocks fear (self)** — Warden / Last Stand
- **blocks healing (enemy)** — Apollo / Itani Lo Sahn, Pocket / Affliction T3
- **blocks interrupt (self)** — Infernus / Concussive Combustion, Mirage / Traveler T3
- **blocks melee_damage (self)** — Apollo / Riposte
- **blocks root (self)** — Unstoppable active
- **blocks silence (self)** — Unstoppable active
- **blocks sleep (self)** — Unstoppable active
- **blocks slow (ally)** — Rat King / Rule, Ratannia!
- **blocks slow (self)** — Magic Carpet active
- **blocks stun (self)** — Unstoppable active
- **reduces bullet_damage (self)** — Battle Vest innate, Berserker innate, Bullet Resilience innate, Bullet Resist Shredder innate, Cheat Death innate, Crushing Fists innate, Echo Shard innate, Fleetfoot innate, Indomitable innate, Melee Charge innate, Metal Skin innate, Return Fire innate, Siphon Bullets innate, Superior Duration innate, Suppressor innate, Vampiric Burst innate
- **reduces debuff (ally)** — Scourge active
- **reduces debuff (self)** — Abrams / Infernal Resilience T3, Baba / Granny Long Legs, Bebop / Sticky Bomb T3, Blood Tribute active, Blood Tribute innate, Debuff Reducer passive, Dynamo / Quantum Entanglement T3, Frenzy passive, Spellbreaker innate, Unstoppable innate, Victor / Jumpstart T3, Warden / Willpower T3, Weighted Shots innate
- **reduces healing_reduction (self)** — Leech innate
- **reduces melee_damage (self)** — Close Quarters innate, Juggernaut innate, Point Blank innate, Rebuttal innate, Torment Pulse innate
- **reduces slow (self)** — Enduring Speed passive, Fleetfoot active, Infernus / Flame Dash, Juggernaut innate, Kelvin / Ice Path
- **reduces spirit_damage (self)** — Arctic Blast innate, Blood Tribute innate, Cold Front innate, Dispel Magic innate, Echo Shard innate, Enchanter's Emblem innate, Escalating Exposure innate, Greater Expansion innate, Healing Tempo innate, Indomitable innate, Infuser innate, Mystic Vulnerability innate, Restorative Locket innate, Silencer innate, Spellbreaker innate, Spellbreaker passive, Spirit Resilience innate, Witchmail innate
- **removes chain (self)** — Indomitable passive
- **removes debuff (ally)** — Divine Barrier active, Kelvin / Frozen Shelter T3, Nurse Harrow / Wretched Vapors T3, Viscous / The Cube T3
- **removes debuff (self)** — Cheat Death passive, Dispel Magic active, Haze / Smoke Bomb T3, Solomon / Kingside Knight T3
- **removes fear (self)** — Indomitable passive
- **removes root (self)** — Indomitable passive
- **removes shooting_penalty (self)** — Fleetfoot passive, Fury Trance active
- **removes silence (self)** — Indomitable passive
- **removes sleep (self)** — Indomitable passive
- **removes stun (self)** — Indomitable passive

## [Coach questions](../QUESTIONS.md)

| # | Question | What the queries can answer |
|---|---|---|
| 1 | What does this hero's kit do: damage type, what it scales with (spirit / weapon / melee), cooldowns, range? | Partial — `hero` shows the kit and available scaling. Damage types are incomplete. Binding Word has 15 m range and a 34 s cooldown. |
| 2 | What does this item give, what does it cost, what does it build from and into, and what is its active or passive (with cooldown and duration)? | Partial — `item` shows costs, upgrades and recorded effects. Some durations are unknown. Metal Skin costs 3,200 souls. |
| 3 | How many item slots do I have, and how do the extra ones unlock? | No — inventory limits and unlocks are outside this model. |
| 4 | What do the souls-spent bonuses give at each threshold, per category? | No — category investment thresholds are outside this model. |
| 5 | How is damage worked out: bullet vs spirit vs melee, headshots, falloff, lifesteal? | No — there is no damage calculation here. |
| 6 | How do resist, shred and amp stack (add or multiply, any caps)? | No — no general stacking formulas or caps. |
| 7 | Which abilities and items apply each effect: stun, silence, slow, disarm, healing reduction, damage over time, displacement, curse, and so on? | Partial — `what_applies` lists recorded sources. Missing sources remain unknown. Haze’s Sleep Dagger applies sleep. |
| 8 | What removes or blocks each effect, and what are the exceptions? | Partial — `what_answers` surfaces stated defenses. Specific exceptions may be unknown. Dispel Magic excludes effects from ultimates. |
| 9 | What still gets through each defensive tool (Unstoppable, bullet or spirit immunity, invulnerability, shields)? | Partial — `item` lists stated protections. A missing block does not establish a bypass. Metal Skin blocks bullet damage. |
| 10 | What reduces healing, by how much, and do sources stack? | Partial — `what_applies` distinguishes targets. No stacking formula. Healbane’s enemy healing reduction is 35%. |
| 11 | Which abilities are channelled, and what interrupts them? | Partial — `ability` shows channel times and some interrupt conditions. No complete list by channel. |
| 12 | Which effects count as ultimates or otherwise can't be removed? | Partial — `hero` identifies ultimate slots. No universal test for removability. Warden’s Binding Word occupies slot 3. |
| 13 | This enemy hero is the problem. Which items answer their kit, and why each one? | Partial — `matchup` connects effects to possible responses. Timing still matters. An active Unstoppable blocks the sleep from Haze’s Sleep Dagger. |
| 14 | Their team is mostly spirit / bullet / crowd control / healing. What are the standard answers, at what cost? | Partial — `what_answers` and `item` show options and prices. No team ranking. Unstoppable costs 6,400 souls. |
| 15 | What does the answer cost me (a slot, souls, a delayed core item)? | Partial — `item` shows price. Inventory and the intended build are unknown. Healbane costs 1,600 souls. |
| 16 | Where are the power spikes by souls spent, and what net worth do top players have by minute? | No — needs economy rules and match data. |
| 17 | When is a cheap item now better than saving for a big one? | No — needs game state and a judgement about timing. |
| 18 | What gets sold late, and what replaces it? | No — upgrades do not establish sale patterns. |
| 19 | For this hero, what are the common builds, and which items are options picked by matchup? | No — needs observed build choices. |
| 20 | What does the current meta rate as strong or weak, and why? | No — player opinion is separate from mechanics. |
| 21 | When do map objectives change what I should buy? | No — map objectives are out of scope. |

## Six reference cards

These show base values and the tier that introduces each effect. Later numerical upgrades are partial.

### Celeste

```text
Celeste · max health 655.0, stamina 4, move speed 6.2m/s [file hero-data.json#hero_unicorn]
Celeste 1 / Light Eater · range 10m, cooldown 20s, duration 8s [file ability-cards.json#hero_unicorn.1]
  AbilityDuration (base 8) scales with spirit x 0.05 [file ability-cards.json#hero_unicorn.1.Headers]
  AbilityLifestealPercentHero (base 18) scales with healing x 1 [file ability-cards.json#hero_unicorn.1.Info1]
  FlareDamage (base 40) scales with spirit x 0.47 [file ability-cards.json#hero_unicorn.1.Info1]
  Damage (base 15) scales with spirit x 0.34 [file ability-cards.json#hero_unicorn.1.Info2]
  applies spirit lifesteal on self 18% for 8s — attacking blasted heroes [text english.json#ability_unicorn_radiantblast_desc +2]
Celeste 2 / Dazzling Trick · cooldown 38s [file ability-cards.json#hero_unicorn.2]
  CombatBarrier (base 100) scales with spirit x 0.8 [file ability-cards.json#hero_unicorn.2.Info1]
  applies barrier on self 100 HP for 4s [text english.json#ability_unicorn_prismaticguard_desc +2]
  applies silence on enemy for 1.75s — barrier destroyed, nearby enemies [text english.json#ability_unicorn_prismaticguard_desc +1]
  T3 applies extra bounce on self (Shining Wonder) — allows a bounce [text english.json#ability_unicorn_prismaticguard_t3_desc]
  T1 applies move speed on self 3.5 m/s [file ability-cards.json#hero_unicorn.2.Upgrades]
Celeste 3 / Radiant Daggers · range 25m, charges 1, cooldown 33s, charge delay 2s [file ability-cards.json#hero_unicorn.3]
  ImpactDamage (base 55) scales with spirit x 0.63 [file ability-cards.json#hero_unicorn.3.Info1]
  applies spirit damage amp on self 6% up to 6 stacks for 30s — Spirit damage per enemy hero hit [text english.json#ability_unicorn_luminousstrike_desc +3]
  T3 applies fire rate on self 9% for 30s — per stack on hero hit [file ability-cards.json#hero_unicorn.3.Upgrades +1]
Celeste ult / Shining Wonder · cooldown 170s [file ability-cards.json#hero_unicorn.4]
  Damage (base 125) scales with spirit x 0.6 [file ability-cards.json#hero_unicorn.4.Info1]
  applies slow on enemy 28% for 1.5s — orb impact [text english.json#ability_unicorn_dazzlingorb_desc +2]
  applies dash reduction on enemy 22% for 1.5s — orb impact [text english.json#ability_unicorn_dazzlingorb_desc +2]
```

### Haze

```text
Haze · max health 695.0, stamina 3, move speed 8.2m/s [file hero-data.json#hero_haze]
Haze 1 / Sleep Dagger · cooldown 30s [file ability-cards.json#hero_haze.1]
  Damage (base 65) scales with spirit x 2.2 [file ability-cards.json#hero_haze.1.Info1]
  SleepWakeUpDelay (base 0.1) scales with spirit x 0.002 [file ability-cards.json#hero_haze.1.Info1]
  applies sleep on enemy for 2.75s — damage wakes after a delay, does not interrupt channels or break Haze's invisibility [text english.json#ability_sleep_dagger_desc +1]
  T1 applies bullet resist shred on enemy 10% for 6s — wake-up [text english.json#ability_sleep_dagger_t1_desc +1]
  T2 applies fixation stacks on enemy (Fixation) 15 stacks [text english.json#ability_sleep_dagger_t2_desc +1]
  T3 applies slow on enemy 40% for 3s — wake-up [text english.json#ability_sleep_dagger_t3_desc +1]
  T3 applies dash reduction on enemy for 3s — wake-up, text and field differ on magnitude [text english.json#ability_sleep_dagger_t3_desc +1]
Haze 2 / Smoke Bomb · cooldown 33s, charge delay 7s, duration 8s [file ability-cards.json#hero_haze.2]
  AbilityDuration (base 8) scales with spirit x 0.1 [file ability-cards.json#hero_haze.2.Headers]
  applies invisibility on self for 8s — attack breaks it, item use does not, visible up close [text english.json#ability_smoke_bomb_desc +1]
  T3 applies bullet lifesteal on self 50% for 5s [text english.json#ability_smoke_bomb_t3_desc +1]
  T3 removes debuffs on self except from ultimates [text english.json#ability_smoke_bomb_t3_desc]
Haze 3 / Fixation · duration 6s [file ability-cards.json#hero_haze.3]
  applies outgoing damage amp on self 0.2 bullet damage for 6s — per stack against target, one per bullet or three per headshot [text english.json#ability_stacking_damage_desc +2]
  T1 applies slow on enemy 12% for 2s — every 20 stacks [text english.json#ability_stacking_damage_t1_desc +1]
Haze ult / Bullet Dance · cooldown 165s, duration 3.5s, radius 16m [file ability-cards.json#hero_haze.4]
  AbilityDuration (base 3.5) scales with spirit x 0.03 [file ability-cards.json#hero_haze.4.Headers]
  applies fire rate on self 25% for 3.5s [file ability-cards.json#hero_haze.4.Info1 +2]
  applies bullet evasion on self 30% for 3.5s [file ability-cards.json#hero_haze.4.Info1 +2]
  applies bullet damage on enemy 7 bonus damage for 3.5s — added to weapon fire against nearby enemies [text english.json#ability_bullet_flurry_desc +2]
```

### Warden

```text
Warden · max health 765.0, stamina 3, move speed 6.3m/s [file hero-data.json#hero_warden]
Warden 1 / Alchemical Flask · cooldown 12s, radius 5.5m [file ability-cards.json#hero_warden.1]
  Damage (base 60) scales with spirit x 0.63 [file ability-cards.json#hero_warden.1.Info1]
  applies slow on enemy 16% for 3s [text english.json#ability_warden_crowd_control_desc +2]
  applies weapon damage reduction on enemy 30% for 7s [text english.json#ability_warden_crowd_control_desc +2]
  T1 applies stamina loss on enemy 1 stamina [text english.json#ability_warden_crowd_control_t1_desc +1]
  T3 applies fire rate slow on enemy 30% [text english.json#ability_warden_crowd_control_t3_desc +1]
Warden 2 / Willpower · cooldown 40s, duration 5s [file ability-cards.json#hero_warden.2]
  CombatBarrier (base 125) scales with spirit x 0.8 [file ability-cards.json#hero_warden.2.Info1]
  applies barrier on self 125 HP for 5s [text english.json#ability_warden_high_alert_desc +2]
  applies move speed on self 20% for 5s [text english.json#ability_warden_high_alert_desc +2]
  T3 reduces debuffs on self 30% for 5s [text english.json#ability_warden_high_alert_t3_desc +2]
Warden 3 / Binding Word · range 15m, cooldown 34s [file ability-cards.json#hero_warden.3]
  Damage (base 110) scales with spirit x 2.437344 [file ability-cards.json#hero_warden.3.Info1]
  applies root on enemy after 2.8s for 1.75s — target fails to escape [text english.json#ability_warden_lock_down_desc +2]
  T1 applies outgoing damage amp on self 20% for 5s — Warden's bullets against trapped heroes only [text english.json#ability_warden_lock_down_t1_desc +1]
  T3 applies silence on enemy — until escape or immobilization [text english.json#ability_warden_lock_down_t3_desc]
Warden ult / Last Stand · cooldown 180s, duration 6s, radius 11m [file ability-cards.json#hero_warden.4]
  PulseDPS (base 65) scales with spirit x 1.3 [file ability-cards.json#hero_warden.4.Info1]
  HealthStealPctHero (base 70) scales with healing x 1 [file ability-cards.json#hero_warden.4.Info1]
  HealthStealPct (base 15) scales with healing x 1 [file ability-cards.json#hero_warden.4.Info1]
  applies healing on self 70% for 6s — of pulse damage to heroes [text english.json#ability_warden_riot_protocol_desc +2]
  applies bullet resist on self 50% — channeling [text english.json#ability_warden_riot_protocol_desc +1]
  applies spirit resist on self 50% — channeling [text english.json#ability_warden_riot_protocol_desc +1]
  blocks fear on self — active [text english.json#ability_warden_riot_protocol_desc]
  T3 applies unstoppable on self — channeling [text english.json#ability_warden_riot_protocol_t3_desc]
```

### Dispel Magic

```text
Dispel Magic · vitality, T3, 3,200 souls, InstantCast, cooldown 52s, spirit resist 10% [file item-data.json#upgrade_reduce_debuff_duration +1]
  innate reduces spirit damage on self 10% [file item-cards.json#upgrade_reduce_debuff_duration.Info1]
  active applies healing on self 250 HP — if anything was purged [text english.json#upgrade_reduce_debuff_duration_active_desc +1]
  active applies move speed on self 2 m/s for 3s — if anything was purged [text english.json#upgrade_reduce_debuff_duration_active_desc +1]
  active removes negative effects on self except from ultimates — cannot activate while stunned or asleep [text english.json#upgrade_reduce_debuff_duration_active_desc +1]
```

### Healbane

```text
Healbane · vitality, T2, 1,600 souls, Passive, spirit power 7 [file item-data.json#upgrade_healbane +1]
  passive applies healing reduction on enemy 35% for 8s — spirit damage [text english.json#upgrade_healbane_desc +1]
  passive applies healing on self 170 HP — enemy hero dies under its healing reduction [text english.json#upgrade_healbane_desc +1]
```

### Metal Skin

```text
Metal Skin · vitality, T3, 3,200 souls, InstantCast, cooldown 24s, bullet resist 12% [file item-data.json#upgrade_metal_skin +1]
  innate reduces bullet damage on self 12% [file item-cards.json#upgrade_metal_skin.Info1]
  active blocks bullet damage on self for 5s [text english.json#upgrade_metal_skin_desc +1]
  active applies slow on self 1.5 m/s for 5s — holder's movement penalty [file item-data.json#upgrade_metal_skin +2]
  active applies dash reduction on self 20% for 5s [file item-data.json#upgrade_metal_skin +2]
```
