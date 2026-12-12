# Effects: who applies what (hub)

Game build 6913 (2026-12-11). Sources: `data/deadlock-data/data/` (MIT), mainly `json/ability-data.json`
(modifier classes and `EnabledStateMask`), `localizations/english.json` (tooltip text), and the stat sheets
already rendered in `out/items.md` and `out/heroes/*.md`. Patch-note lines come from
`changelogs/wiki/*.txt` and are dated.

## How to read this

- **Tags** (in the `tag` column, or on a section heading):
  - `[file]`: the effect is a structured field. Usually a state in `EnabledStateMask` (for example `Stunned`,
    `Silenced`, `Disarmed`, `Immobilized`) or a modifier `Class` such as `CitadelRoot`, `CitadelSilenced` or
    `CitadelDisarmed` in `ability-data.json`.
  - `[text]`: the effect is named only in the in-game tooltip text, usually an upgrade line (T1/T2/T3).
  - `[inferred]`: my own reading.
- **Magnitudes and durations** come from the ability or item stat cards, which are `[file]` numbers. They are
  base values (before Spirit Power scaling, Ability Duration, or the target's Debuff Resist), unless a T-level
  is named.
- **Item data has no modifier blocks at all.** Every item effect below is `[text]` plus the item's stat card.
- Heroes are the 45 playable ones. "Silver (Transformed)" is Silver's wolf-form kit.
- Shop filter names in localization (`EShopFilterStatus_*`) group crowd control as Curse, Disarm, Grounding,
  Immobilize, Silence, and Stun `[file]`. The inline tooltip glossary (`InlineAttribute_*`) adds Sleep, Slow,
  Knockback, Knockup, Pull, Pure Damage, Damage Amp, Reduced Fire Rate, and Slow Resistance `[file]`.

### Effect types found (source counts = hero abilities + items in the tables below)

| effect | hero abilities | items | notes |
|---|---|---|---|
| Stun | 22 | 4 | includes conditional stuns (wall slam, max stacks) |
| Silence (full) | 13 | 4 | Silencer, Silence Wave, Focus Lens, Cursed Relic |
| Movement silence (movement items/abilities disabled) | 5 | 3 | state `SilenceMovementAbilites` |
| Disarm | 9 | 3 | |
| Immobilize / root | 10 | 0 | no shop item roots |
| Sleep | 2 | 0 | |
| Fear | 1 | 0 | |
| Hex / transform / petrify / freeze / time stop / removal | 8 | 1 | Rabbit Hex, pigeon, Petrify, Kelvin freeze, Paradox, Apollo, Hotel; Arctic Blast |
| Curse (silence + disarm + no items) | 2 | 1 | `Glitched` / Cursed state, Cursed Relic |
| Displacement (knock up / back, pull, lift, swap) | 27 | 3 | |
| Movement slow | 68 | 11 | the most common effect by far |
| Fire-rate slow | 9 | 5 | |
| Damage over time / bleed | 15 | 7 | |
| Healing reduction | 8 | 7 | see healing_and_antiheal.md |
| Resist shred (bullet + spirit, incl. "ignores resist") | 13 | 18 | |
| Damage taken amp on target | 10 | 1 | |
| Outgoing damage reduction on target | 7 | 3 | |
| Buff removal on enemy | 1 | 1 | |

Counts are table rows. An ability with both a base effect and a T3 effect counts once per effect type.
The hero classification is my manual reading of tooltip text, so treat each count as about ±2.

---

## Stun

The state is `Stunned`. As a mask or class it appears on Wraith Telekinesis, Violet Still Life
(`ArtistStun`), and non-playable kits such as Wrecker's Consume (`CitadelStunned`) `[file]`. Most hero stuns
are described only in the text.
CC diminishing returns exist (see "Crowd-control diminishing returns" at the end).

| source | type | owner | effect | magnitude | duration | tag | note |
|---|---|---|---|---|---|---|---|
| Shoulder Charge | hero ability | Abrams | stun on wall slam | | 0.3s (T2 +0.8s) | [text] | only if the target hits a wall |
| Seismic Impact | hero ability (ult) | Abrams | stun on landing | | 1.6s | [text] | caster is Unstoppable at T3 [file] |
| Singularity | hero ability (ult) | Dynamo | pull + stun-like hold (channel) | | 2.75s channel | [file] | `VacuumauraTarget`, carries `ModNoCleanse` |
| Guided Owl | hero ability (ult) | Grey Talon | stun on impact | | 0.75s | [text] | |
| Spirit Lasso | hero ability (ult) | Holliday | lift + stun | | 2.25s | [text] | |
| Bounce Pad T3 | hero ability | Holliday | stun on landing | | 0.7s | [text] | |
| Concussive Combustion | hero ability (ult) | Infernus | AoE stun | | 1.25s | [text] | the cast "cannot be interrupted" [text] |
| Stone Form | hero ability | Ivy | stun on landing | | 0.75s | [text] | |
| Death Slam T3 | hero ability (ult) | Lash | stun after slam | | 1.2s | [text] | |
| Combo | hero ability (ult) | Mo & Krill | hold / stun (channel) | | 2.4s channel | [text] | `UltComboTarget` modifier |
| Rallying Charge | hero ability (ult) | Paige | stun on hit | | 1.0s | [text] | |
| Static Charge | hero ability | Seven | delayed stun | | 0.9s, after 3.5s | [text] | the classic Dispel Magic case: dispel before it fires |
| Develop Queen | hero ability (ult) | Solomon | lift + stun | | 1.25s | [text] | modifier `ChessmasterQueenHoldinplace/Lift` [file] |
| Luggage Cart T3 | hero ability | The Doorman | stun on wall slam | | 1.25s | [text] | since 2026-04-10 the base cart only immobilizes (patch) [text] |
| Hotel Guest T2 | hero ability (ult) | The Doorman | stun on exit | | 1.5s | [text] | |
| Gutshot | hero ability | Venator | stun if knocked into a wall | | 0.6s | [text] | |
| Shocking Reanimation | hero ability (ult) | Victor | AoE stun on revive | | 1.5s | [text] | |
| Still Life | hero ability | Violet | tether → stun | | 0.9s | [file] | `ArtistStun/Stunned` |
| Goo Ball | hero ability (ult) | Viscous | stun on hit | | 0.5s | [text] | |
| Djinn's Mark T3 | hero ability | Mirage | stun at max stacks | | 0.5s | [text] | |
| Close The Deal | hero ability (ult) | Deadman Danny | stun | | 0.5s | [text] | |
| Telekinesis | hero ability (ult) | Wraith | lift: stunned + silenced + disarmed + slowed | | 1.25s | [file] | `CitadelPsychiclift` mask |
| Crushing Fists | item (Weapon T4) | | stun at 6 melee-debuff stacks | | 0.75s | [text] | heavy melee = 2 stacks |
| Knockdown | item (Spirit T3) | | delayed stun | | 0.5s after 2s | [text] | longer vs airborne targets, raises gravity |
| Lightning Scroll | item (Spirit T4) | | stun when your ult deals damage | | 0.75s, 3s delay | [text] | |
| Arctic Blast | item (Spirit T4) | | freeze, then slow | | 1s freeze | [text] | listed under Freeze too |

`[inferred]` Parry stuns the attacker (`CitadelParriedStun` on `citadel_ability_melee_parry`). That is a
universal mechanic, not a hero ability, so it is not counted above.

## Silence (abilities and items disabled)

The state is `Silenced` (class `CitadelSilenced`) `[file]`. Two notes from the patches:
- Silence deselects your ability (2024-09-26) `[text]`.
- Silence Wave and Sleep Dagger do not cancel channels (2024-06-20) `[text]`. Silence Wave's tooltip agrees.

| source | type | owner | effect | magnitude | duration | tag | note |
|---|---|---|---|---|---|---|---|
| Baba's Brew | hero ability | Baba | silence + burn | | 2.75s | [file] | `BabaBrewSilence` |
| Dazzling Trick | hero ability | Celeste | silence | | 1.75s | [file] | |
| Rend T3 | hero ability | Drifter | silence | | 2s | [file] | `drifter_blood_blast` `CitadelSilenced` |
| Air Drop T3 | hero ability (ult) | Ivy | silence | | 3s | [file] | |
| Soul Exchange T2 | hero ability (ult) | Lady Geist | silence | | 3s | [file] | |
| Life Drain | hero ability | Lady Geist | silence (upgrade) | | | [file] | `LifeDrainSilence`; the tier and duration aren't in my notes |
| Nox Nostra | hero ability (ult) | Mina | silence | | 1.25s | [file] | |
| Time Wall T2 | hero ability | Paradox | silence | | 2.3s | [file] | |
| Abstract Landscape | hero ability (ult) | Violet | silence aura | | 2s | [file] | `ArtistSilenceAura` |
| Binding Word T3 | hero ability | Warden | root + silence | | | [file] | |
| Spirit Snare | hero ability | Grey Talon | Glitch (silence + disarm + mute) | | 2.25s | [file] | `GlitchDebuff` mask |
| Telekinesis | hero ability (ult) | Wraith | lift (silenced) | | 1.25s | [file] | |
| Itani Lo Sahn | hero ability (ult) | Apollo | Cursed (silence + disarm + no heal + no dash) | | | [file] | `ModNoCleanse` |
| Silencer | item (Weapon T4) | | bullet build-up silence | | 2.5s | [text] | target immune to build-up for 10s after |
| Silence Wave | item (Spirit T3) | | AoE silence | | 3s | [text] | "does not interrupt channeling abilities" |
| Focus Lens | item (Spirit T4) | | targeted silence + delayed damage | 35% of damage dealt during it | 4.5s | [text] | |
| Cursed Relic | item (Spirit T4) | | curse: interrupt, silence, disarm, no items, removes buffs | | 3.25s | [text] | the caster loses 25% damage |

Also: **Fury Trance** (Vitality T3) silences *yourself* `[text]`.

## Movement silence (movement abilities, dashes and movement items disabled)

The state mask uses `SilenceMovementAbilites` (sic) and often `DashDisabledDebuff`, `SprintDisabled`, and
`StaminaRegenPaused` `[file]`.

| source | type | owner | effect | duration | tag | note |
|---|---|---|---|---|---|---|
| Entangling Bola | hero ability | Silver | root + movement silence + pulled to ground | | [file] | mask also has Slowed, StaminaRegenPaused, PulldownToGround |
| Grapple Arm | hero ability | Bebop | movement restriction on hooked target | | [file] | |
| Lurking Terrors (gaze) | hero ability (ult) | Nurse Harrow | dash disabled + movement silence | | [file] | `NurseFearGaze` |
| Itani Lo Sahn | hero ability (ult) | Apollo | in Cursed mask | | [file] | |
| Shadow Transformation | hero ability (ult) | Yamato | caster *ignores* it (DisabledStateMask) | | [file] | |
| Slowing Hex | item (Spirit T2) | | slow + movement silence + gravity | 3.5s | [text] | "does not affect stamina usage" |
| Capacitor | item (Weapon T4) | | strong decaying slow, no stamina, movement silence | 3s | [text] | |
| Vortex Web | item (Spirit T4) | | AoE capture + slow + dash reduction | 4s | [text] | upgrade of Slowing Hex; whether it keeps the movement silence isn't stated in the text I have |

## Disarm (no weapon fire)

The state is `Disarmed` (class `CitadelDisarmed`) `[file]`.

| source | type | owner | effect | duration | tag | note |
|---|---|---|---|---|---|---|
| Sand Blast | hero ability | Mo & Krill | disarm cone | 2.5s | [text] | |
| Tail Whack | hero ability | Silver (Transformed) | disarm + slow | 2s | [file] | |
| Boot Kick | hero ability | Silver | disarm + root (on success) | | [file] | |
| Stake | hero ability | Vindicta | tether + disarm | 1.75s | [file] | `CitadelDisarmed` |
| Spirit Snare | hero ability | Grey Talon | Glitch | 2.25s | [file] | |
| Telekinesis | hero ability (ult) | Wraith | lift (disarmed) | 1.25s | [file] | |
| Disengaging Sigil (upgrade) | hero ability | Apollo | disarm | | [file] | `UpgradeGreaterWitheringWhipDebuff` |
| Plot Armor | hero ability | Paige | enemies hitting the knight barrier get melee disabled | | [file] | `CitadelDisarmProc` mask `MeleeDisabled` (melee only) |
| Itani Lo Sahn | hero ability (ult) | Apollo | Cursed | | [file] | |
| Disarming Hex | item (Spirit T3) | | targeted disarm, bullet resist -13% | 4.25s | [text] | |
| Phantom Strike | item (Vitality T4) | | teleport, pull to ground, disarm, 40% slow | 3s slow | [text] | |
| Cursed Relic | item (Spirit T4) | | curse | 3.25s | [text] | |

Self-disarm: McGinnis Heavy Barrage `[file]`, and Ivy Air Drop (the carried ally can't attack) `[text]`.

## Immobilize / root

Two forms: the state `Immobilized`, and the class `CitadelRoot` `[file]`. Shop filter "Immobilize".
Dispel Magic can remove an immobilize where it could not remove a stun: see the 2026-04-10 Luggage Cart note
and removal_and_immunity.md.

| source | type | owner | duration | tag | note |
|---|---|---|---|---|---|
| Grasping Hands | hero ability | Graves | 1.0s | [file] | `CitadelRoot/Immobilize` + tether |
| Entangling Thorns T3 | hero ability | Ivy | 1.6s | [file] | |
| Captivating Read | hero ability | Paige | 1.0s | [file] | `BookwormImmobilize/Root` |
| Rook Battery | hero ability | Solomon | 1s | [file] | `CitadelRoot/Hex` |
| Hex-Lined Snap Trap | hero ability | Venator | 1.25s | [file] | `PriestImmobilize` + tether |
| Binding Word | hero ability | Warden | 1.75s | [file] | + silence at T3 |
| Boot Kick | hero ability | Silver | | [file] | `CitadelRoot/Enemysuccess` |
| Entangling Bola | hero ability | Silver | | [file] | `CitadelRoot/Root` |
| Luggage Cart | hero ability | The Doorman | while carried | [text] | immobilize, not stun (patch 2026-04-10) |
| Stake | hero ability | Vindicta | 1.75s | [text] | tether: can't leave the radius; tooltip says "tether", not root |

## Sleep

Sleep breaks on damage, except for damage from abilities with `BehaviorDamageDoesntWakeFromSleep` `[file]`.
That bit is on Haze Sleep Dagger, Haze Smoke Bomb, Rem Lil Helpers, and Shiv Bloodletting.

| source | type | owner | duration | tag | note |
|---|---|---|---|---|---|
| Sleep Dagger | hero ability | Haze | 2.75s | [file] | `CitadelSleepDaggerAsleep`; bullet shred + slow after waking |
| Naptime | hero ability (ult) | Rem | 4.0s | [file] | caster Unstoppable while channeling (T3) [file] |

## Fear

| source | type | owner | duration | tag | note |
|---|---|---|---|---|---|
| Lurking Terrors | hero ability (ult) | Nurse Harrow | 2.2s | [file] | build-up via gaze (`NurseFearBuildup`); slows too |

Warden Last Stand grants `FearImmune` `[file]`. Indomitable auto-cleanses a Fear `[text]`.

## Hex / transform, petrify, freeze, time stop

| source | type | owner | effect | duration | tag | note |
|---|---|---|---|---|---|---|
| Rabbit Hex | hero ability (ult) | Sinclair | turned into a rabbit, +15% damage taken | 2s | [file] | `CitadelAnimalcurse`; "does not interrupt abilities"; can't be applied to Unstoppable (2025-01-19) |
| Feed The Birds | hero ability (ult) | Baba | pigeon hex | up to 2.75s | [file] | `BabaHex`; blocked by Invulnerable or Unstoppable (2026-11-26) [text] |
| Petrifying Bola | hero ability (ult) | Vyper | petrify (also blocks all damage to target) | 2.2s | [file] | `CitadelPetrify` |
| Frozen Shelter | hero ability (ult) | Kelvin | enemies inside slowed; freeze (CommandRestricted) | | [file] | |
| Kinetic Carbine | hero ability | Paradox | time stop on charged shot | 0.4s | [text] | |
| Time Wall | hero ability | Paradox | time stop on touch | 0.5s | [text] | |
| Itani Lo Sahn | hero ability (ult) | Apollo | stasis / curse on target | 1.8s | [text] | "Time Slow Damage Reduction 70%" stat |
| Hotel Guest | hero ability (ult) | The Doorman | target removed from the fight | 6.5s | [text] | `DoormanHotelTransitionFreeze` [file] |
| Arctic Blast | item (Spirit T4) | | freeze, then slow and frozen stamina regen | 1s | [text] | |

## Curse

Curse means silenced + disarmed + no item use. The state `Glitched` is in the Spirit Snare mask `[file]`.
The shop filter is "Curse".

| source | type | owner | duration | tag |
|---|---|---|---|---|
| Spirit Snare | hero ability | Grey Talon | 2.25s | [file] |
| Itani Lo Sahn | hero ability (ult) | Apollo | | [file] |
| Cursed Relic | item (Spirit T4) | | 3.25s | [text] |

## Displacement (knock up / knock back / pull / lift / swap)

Unstoppable's mask includes `KnockdownImmune` `[file]`. Whether that blocks every displacement isn't stated
(see "Not in the game files").

| source | type | owner | kind | tag |
|---|---|---|---|---|
| Shoulder Charge | hero ability | Abrams | drag / pull | [file] `Drag/ChargeDragEnemy` |
| Seismic Impact | hero ability (ult) | Abrams | drag | [file] |
| Uppercut | hero ability | Bebop | knock back | [file] `CitadelUppercutted` |
| Grapple Arm | hero ability | Bebop | pull | [text] |
| Bashdown | hero ability | Billy | knock up, drag | [file] |
| Chain Gang | hero ability (ult) | Billy | tether → pull | [file] |
| Rising Ram | hero ability | Billy | lift | [text] |
| Kinetic Pulse | hero ability | Dynamo | knock up | [text] |
| Singularity | hero ability (ult) | Dynamo | pull + lift | [file] |
| Powder Keg | hero ability | Holliday | knock up | [text] |
| Spirit Lasso | hero ability (ult) | Holliday | pull / drag | [text] |
| Stone Form | hero ability | Ivy | drag | [file] |
| Ground Strike T2 | hero ability | Lash | knock up / drag | [file] |
| Dust Devil | hero ability | Mirage | lift 0.3s | [text] |
| Burrow | hero ability | Mo & Krill | knock up | [text] |
| Combo | hero ability (ult) | Mo & Krill | attach / drag | [file] `DragCustom` |
| Swap (Paradoxical Swap) | hero ability (ult) | Paradox | position swap | [text] |
| Pillow Toss | hero ability | Rem | knock back | [text] |
| Granny Long Legs (light kick) | hero ability | Baba | shove | [file] |
| Threadsap T3 | hero ability | Baba | pull | [file] `BabaThreadPull` |
| Gutshot | hero ability | Venator | knock back (to wall → stun) | [file] |
| Riposte | hero ability | Apollo | knock back | [text] |
| Puddle Punch | hero ability | Viscous | knock up | [text] |
| Luggage Cart | hero ability | The Doorman | drag | [file] `LuggageDrag` |
| Develop Queen | hero ability (ult) | Solomon | lift | [file] |
| Telekinesis | hero ability (ult) | Wraith | lift | [file] |
| Gloom Bombs | hero ability | Calico | drag | [file] `PerchedPredatorDrag` |
| Vortex Web | item (Spirit T4) | | capture / pull | [text] |
| Phantom Strike | item (Vitality T4) | | pull to ground | [text] |
| Rescue Beam | item (Vitality T3) | | pull an ally | [text] |

## Movement slow

There are two slow classes in the file: `SlowBase` and `DiminishingSlow` `[file]`. The name suggests that
`DiminishingSlow` slows decay over their duration or diminish on stacking `[inferred]`. Magnitudes are % of
move speed (from the stat card) `[file]`.

| source | type | owner | magnitude | duration | tag | note |
|---|---|---|---|---|---|---|
| Shoulder Charge | hero ability | Abrams | | 3s | [file] | wall slam slow |
| Disengaging Sigil | hero ability | Apollo | 24% | 4s | [file] | |
| Riposte | hero ability | Apollo | 50% | 2s | [file] | pommel debuff |
| Granny Long Legs | hero ability | Baba | 50% (heavy melee) | 2s | [file] | |
| Feed The Birds | hero ability (ult) | Baba | stacking, max 32% | | [text] | |
| Hyper Beam | hero ability (ult) | Bebop | | | [file] | |
| Grapple Arm | hero ability | Bebop | | | [file] | |
| Bashdown | hero ability | Billy | | | [file] | DiminishingSlow |
| Chain Gang | hero ability (ult) | Billy | 35% velocity | | [text] | |
| Shining Wonder | hero ability (ult) | Celeste | 28% | 1.5s | [file] | |
| Strix Salvo | hero ability | Deadman Danny | 40% fading | 1.5s | [file] | |
| Jettison Fuel | hero ability | Deadman Danny | | | [file] | |
| Kinetic Pulse (upgrade) | hero ability | Dynamo | | | [file] | |
| Jar of Dead | hero ability | Graves | | 1s | [file] | upgrade |
| Borrowed Decree | hero ability (ult) | Graves | 64% | 1.25s | [text] | |
| Rain of Arrows (upgrade) | hero ability | Grey Talon | | | [file] | |
| Sleep Dagger (after waking) | hero ability | Haze | | | [file] | `Postsleep` |
| Fixation (upgrade) | hero ability | Haze | | | [file] | |
| Crackshot | hero ability | Holliday | | | [file] | |
| Napalm | hero ability | Infernus | 28% | 4s | [file] | |
| Concussive Combustion | hero ability (ult) | Infernus | | | [file] | |
| Air Drop | hero ability (ult) | Ivy | | 3s | [file] | |
| Frost Grenade | hero ability | Kelvin | 32% | 4s | [file] | |
| Arctic Beam | hero ability | Kelvin | 16% move, 20% fire rate, stacking | | [file] | `IcebeamStackingSlow` |
| Malice | hero ability | Lady Geist | 12% | 4s | [text] | |
| Ground Strike | hero ability | Lash | upgrade | | [file] | |
| Death Slam | hero ability (ult) | Lash | 40% | 4s | [file] | |
| Spectral Wall | hero ability | McGinnis | 16% | 2.5s | [file] | |
| Heavy Barrage | hero ability (ult) | McGinnis | | | [file] | |
| Mini Turret | hero ability | McGinnis | | | [file] | |
| Love Bites | hero ability | Mina | | 3s | [file] | |
| Dust Devil | hero ability | Mirage | 24% | 3s | [text] | |
| Djinn's Mark | hero ability | Mirage | | 0.8s | [file] | |
| Burrow | hero ability | Mo & Krill | | | [file] | |
| Sand Blast | hero ability | Mo & Krill | 28% | | [text] | |
| Lurking Terrors | hero ability (ult) | Nurse Harrow | | | [file] | |
| Captivating Read | hero ability | Paige | 36% | 0.5s | [file] | |
| Pulse Grenade | hero ability | Paradox | 20% time slow | | [file] | slows ability/attack speed too [inferred from "time slow"] |
| Time Wall | hero ability | Paradox | 64% | | [text] | |
| Barrage | hero ability | Pocket | | 1.5s | [file] | |
| Scrap Grenade | hero ability | Rat King | 20% / 40% (big) | 4s | [file] | |
| Rule, Ratannia! | hero ability (ult) | Rat King | enemy aura slow | | [file] | |
| Pillow Toss | hero ability | Rem | | | [file] | |
| Naptime | hero ability (ult) | Rem | 20% dash slow | | [text] | |
| Lightning Ball | hero ability | Seven | | | [file] | |
| Serrated Knives | hero ability | Shiv | 28% | | [file] | |
| Tail Whack | hero ability | Silver (Transformed) | | | [file] | |
| Setup Bishop | hero ability | Solomon | 30% | 3s | [file] | |
| Kingside Knight | hero ability | Solomon | upgrade | | [file] | |
| Rook Battery | hero ability | Solomon | upgrade | | [file] | |
| Develop Queen | hero ability (ult) | Solomon | 15% | 1.5s | [file] | |
| Call Bell | hero ability | The Doorman | aura slow, accuracy -40% | | [file] | |
| Gutshot | hero ability | Venator | | | [file] | |
| Ira Domini | hero ability (ult) | Venator | | | [file] | |
| Pain Battery | hero ability | Victor | | 2s | [file] | |
| Shocking Reanimation | hero ability (ult) | Victor | 120% (decays) | 3s | [file] | |
| Living Ink | hero ability | Violet | | | [file] | |
| Flow State | hero ability | Violet | 60% | 2s | [file] | |
| Still Life | hero ability | Violet | | | [file] | |
| Splatter | hero ability | Viscous | | | [file] | |
| Puddle Punch | hero ability | Viscous | 24% | 3s | [file] | |
| Screwjab Dagger | hero ability | Vyper | | | [file] | |
| Petrifying Bola | hero ability (ult) | Vyper | 40% | 1.5s | [file] | |
| Alchemical Flask | hero ability | Warden | 16% | 3s | [file] | also -30% weapon damage |
| Card Trick | hero ability | Wraith | | | [file] | |
| Telekinesis | hero ability (ult) | Wraith | | | [file] | |
| Power Slash | hero ability | Yamato | | 3s | [text] | |
| Flying Slash | hero ability | Yamato | 40% | 2.5s | [file] | |
| Slowing Bullets | item (Weapon T2) | | 24% build-up, dash -20% | 3.5s | [text] | |
| Mystic Slow | item (Spirit T2) | | 24% on spirit damage, dash -12% | 2s | [text] | |
| Cold Front | item (Spirit T2) | | 48% | 4s | [text] | |
| Slowing Hex | item (Spirit T2) | | 16%, dash -26% | 3.5s | [text] | |
| Lifestrike | item (Vitality T3) | | 48% on melee | 2.5s | [text] | |
| Colossus | item (Vitality T4) | | 24% aura | 7s | [text] | |
| Phantom Strike | item (Vitality T4) | | 40% | 3s | [text] | |
| Capacitor | item (Weapon T4) | | 60% decaying | 3s | [text] | |
| Arctic Blast | item (Spirit T4) | | after freeze | | [text] | |
| Vortex Web | item (Spirit T4) | | 28%, dash -36% | 4s | [text] | |
| Lightning Scroll (innate) | item (Spirit T4) | | 24% (inherits Mystic Slow) | | [text] | |

Universal: being hit by bullets slows you 20% (`modifier_combat_status` `m_flBulletHitSlowPct 20`, from the
deadlock-api modifiers dump) `[file]`.

## Fire-rate slow

Fire-rate slows diminish when stacked (patch 2024-09-26) `[text]`.

| source | type | owner | magnitude | duration | tag |
|---|---|---|---|---|---|
| Uppercut | hero ability | Bebop | | | [text] |
| Chain Gang / Bashdown | hero ability | Billy | | | [file] `TetherFirerateSlow`, `SlamFirerateSlow` |
| Arctic Beam | hero ability | Kelvin | 20% | | [file] |
| Flog T2 | hero ability | Lash | | | [text] |
| Pillow Toss T2 | hero ability | Rem | | | [text] |
| Vexing Bolt T1 | hero ability | Sinclair | | | [text] |
| Rook Battery T1 | hero ability | Solomon | | | [text] |
| Crimson Slash | hero ability | Yamato | 30% | | [text] |
| Call Bell | hero ability | The Doorman | accuracy -40% | | [text] |
| Rusted Barrel | item (Spirit T1) | | 32% | 5s | [text] |
| Suppressor | item (Spirit T2) | | 28% on spirit damage | 4.5s | [text] |
| Hunter's Aura | item (Weapon T3) | | 15% aura (×2 vs lone enemy) | | [text] |
| Juggernaut | item (Vitality T4) | | 40% on enemies who shoot you | 4s | [text] |
| Disarming Hex | item (Spirit T3) | | (full disarm) | 4.25s | [text] |

## Damage over time / bleed

`[text]` unless noted. "Bleed" in the item text means % of max HP; Decay uses % of *current* HP.

| source | type | owner | magnitude | duration | tag | note |
|---|---|---|---|---|---|---|
| Afterburn | hero ability | Infernus | burn stacks | | [file] | `AfterburnDot` |
| Flame Dash | hero ability | Infernus | burn trail | | [file] | |
| Baba's Brew | hero ability | Baba | scalding burn | | [file] | `BabaBrewBurn` |
| Powder Keg | hero ability | Holliday | burn | | [file] | `BaseDot/BarrelBurn` |
| Consecrating Grenade | hero ability | Venator | burn aura | | [file] | |
| Bookwyrm | hero ability (ult) | Paige | ground burn | | [file] | |
| Serrated Knives | hero ability | Shiv | bleed, 4% current HP | | [text] | |
| Stalker's Mark | hero ability | Drifter | 2% current HP/s | | [text] | |
| Crow Familiar | hero ability | Vindicta | 2.2% current HP/s | | [text] | |
| Affliction | hero ability (ult) | Pocket | DoT, "non-lethal and does not apply item procs" | | [text] | |
| Fire Scarabs | hero ability | Mirage | health loss | | [file] | `MirageFireScarabsHealthLoss` |
| Soul Exchange T3 / toxic mess | hero ability | Lady Geist | ground DoT | | [text] | |
| Mauling Leap | hero ability | Silver (Transformed) | DoT / shred | | [text] | |
| Life Drain | hero ability | Lady Geist | channel drain | | [file] | |
| Essence Theft | hero ability | Graves | ramp-up debuff | | [file] | |
| Scourge (aura) | item (Spirit T4) | | 2.3% max HP/s to enemies near the target | 10s | [text] | |
| Toxic Bullets | item (Weapon T3) | | bleed 1.9% max HP/s | 4s | [text] | also -40% healing |
| Decay | item (Spirit T3) | | 1.95% current HP/s, non-lethal | 12s | [text] | -55% healing |
| Spirit Burn | item (Spirit T4) | | 24 DPS burn after 500 spirit damage | 7s | [text] | -70% healing |
| Alchemical Fire | item (Weapon T3) | | 45→95 DPS ground | 5s | [text] | -7% bullet resist |
| Stalker | item (Weapon T2) | | 17 spirit DPS wound | 5s | [text] | reveals through walls |
| Torment Pulse | item (Spirit T3) | | pulse damage aura | | [text] | |

## Resist shred (bullet and spirit)

Applied to the *target*. Total damage reduction debuffs diminish (2026-05-22) `[text]`. How shreds combine is
not in the game files; the wiki says shreds multiply with each other and the total is subtracted from the
target's stacked resist, which can go below 0 `[wiki: Damage Resistance]` (see damage_and_stacking.md).

| source | type | owner | resist | magnitude | duration | tag |
|---|---|---|---|---|---|---|
| Blasted | hero ability | Billy | bullet | | | [file] `Blastedshred` |
| Jettison Fuel | hero ability | Deadman Danny | bullet | -15% | | [file] |
| Sleep Dagger (after) | hero ability | Haze | bullet | | | [file] `BulletShredPostsleep` |
| Crackshot | hero ability | Holliday | bullet | | | [file] |
| Binding Word | hero ability | Warden | bullet | | | [file] `LockdownBulletResist` |
| Air Drop | hero ability | Ivy | bullet | | | [file] |
| Slice and Dice | hero ability | Shiv | bullet/spirit (stacking) | -6%/stack | | [text] |
| Card Trick | hero ability | Wraith | stacking resist shred | | | [file] |
| Setup Bishop | hero ability | Solomon | spirit, stacking | | | [file] |
| Power Surge T3 | hero ability | Seven | spirit | -15% | | [text] |
| Mauling Leap | hero ability | Silver (Transformed) | shred | | | [file] |
| Goo Ball | hero ability | Viscous | | | | [file] `ViscousRollingResist` |
| Wrecked / Grapple Arm | hero ability | Billy / Bebop | bullet amp | | | [file] `BebopHookBulletAmp` |
| Weakening Headshot | item (Weapon T2) | | bullet | -12% | 12s | [text] |
| Stalker | item (Weapon T2) | | bullet | -6% | 5s | [text] |
| Alchemical Fire | item (Weapon T3) | | bullet | -7% | 5s | [text] |
| Hunter's Aura | item (Weapon T3) | | bullet | -10% | aura | [text] |
| Crippling Headshot | item (Weapon T4) | | bullet + spirit | -16% each | 12s | [text] |
| Crushing Fists | item (Weapon T4) | | bullet, stacking | -5%/stack ×6 | 8s | [text] |
| Rusted Barrel | item (Spirit T1) | | bullet | -8% | 5s | [text] |
| Bullet Resist Shredder | item (Spirit T2) | | bullet, on spirit damage | -10% | 8s | [text] |
| Disarming Hex | item (Spirit T3) | | bullet | -13% | 4.25s | [text] |
| Spirit Shredder | item (Weapon T2) | | spirit | -8% | 8s | [text] |
| Spirit Rend | item (Weapon T3) | | spirit, stacking | -8% + -7%/stack ×4 | 8s | [text] |
| Mystic Vulnerability | item (Spirit T2) | | spirit | -8% | 7s | [text] |
| Escalating Exposure | item (Spirit T4) | | spirit amp, stacking | +4.5%/stack ×12 | 12s | [text] |
| Spirit Sap | item (Spirit T2) | | spirit (and -30 spirit power) | -9% | 12s | [text] |
| Focus Lens | item (Spirit T4) | | spirit | -9% | 12s | [text] |
| Spirit Snatch | item (Spirit T3) | | steals spirit resist | 12% | 10s | [text] |
| Armor Piercer | item (Weapon T4) | | *ignores* bullet resist | | | [text] |
| Tankbuster | item (Spirit T3) | | *ignores* spirit resist | | | [text] |

## Damage-taken amp on target

| source | type | owner | magnitude | tag |
|---|---|---|---|---|
| Malice | hero ability | Lady Geist | 7%/stack | [text] |
| Pulse Grenade | hero ability | Paradox | 4%/stack | [text] |
| Napalm | hero ability | Infernus | 16% damage taken | [text] |
| Rabbit Hex | hero ability (ult) | Sinclair | 15% | [text] |
| Scorn T3 | hero ability | Mo & Krill | | [text] |
| Aura of Suffering T3 | hero ability | Victor | +16% | [text] |
| Spectral Wall T1 | hero ability | McGinnis | +20% | [text] |
| Bloodscent | hero ability | Drifter | 15% | [text] |
| Barrage | hero ability | Pocket | amp | [file] `SynthBarrageAmp` |
| Flow State | hero ability | Violet | stacking damage amp | [file] |
| Escalating Exposure | item (Spirit T4) | | +4.5%/stack spirit | [text] |

## Outgoing damage reduction on target

Since 2026-11-26, attacker-side damage penalties apply to all Weapon, Melee and Spirit damage, and they
diminish when stacked `[text]`.

| source | type | owner | magnitude | tag |
|---|---|---|---|---|
| Fire Scarabs | hero ability | Mirage | -20% | [text] |
| Alchemical Flask | hero ability | Warden | -30% weapon damage | [text] |
| Boot Kick T3 | hero ability | Silver | -35% | [text] |
| Still Life T2 | hero ability | Violet | -35% | [text] |
| Afterburn T2 | hero ability | Infernus | -35% spirit | [text] |
| Itani Lo Sahn | hero ability (ult) | Apollo | 70% "time slow damage reduction" | [text] |
| Essence Theft | hero ability | Graves | stolen stats | [file] |
| Silencer | item (Weapon T4) | | -25% spirit damage | [text] |
| Inhibitor | item (Vitality T4) | | -30% damage | [text] |
| Spirit Sap / Focus Lens | item (Spirit T2/T4) | | -30 spirit power | [text] |

## Buff removal on enemies

| source | type | owner | effect | tag |
|---|---|---|---|---|
| Leech Therapy | hero ability | Nurse Harrow | drains enemy buff duration | [text] |
| Cursed Relic | item (Spirit T4) | | "Removes all non-ultimate buffs" | [text] |

Healing Rite "gets dispelled if you take damage from enemy players or objectives" `[text]`. That is a
self-cancel, not an enemy dispel.

## Crowd-control diminishing returns

From the deadlock-api `/v1/assets/modifiers` (MIT), saved at `data/api_assets/modifiers.json` `[file]`:
- `modifier_crowd_control_diminish_watcher`:
  - `m_flReductionPerModifier 15`
  - `m_flMaxReduction 35`
  - `m_flModifierWindow 9`
- `modifier_citadel_stunned_no_cc_diminish` exists.

`[inferred]` Each CC landed within 9s cuts the duration of the next one by 15%, up to 35%. Some stuns are
flagged to skip this. Which effects count as CC for this, and which stuns use the no-diminish variant, is not
in the data.

## Not in the game files

1. Whether a given effect is a **"debuff"** for Dispel Magic's purposes. No modifier carries a debuff/buff flag,
   except 6 NPC/pickup entries with `DebuffType`.
2. Which effects count as CC for diminishing returns, and which stuns use `stunned_no_cc_diminish`.
3. Displacement vs Unstoppable: does `KnockdownImmune` block pulls (Grapple Arm, Lasso, Vortex Web) and knock
   ups, or only knockdown?
4. Exact semantics of `DiminishingSlow` vs `SlowBase` (decaying over time, or diminishing on stack).
5. How multiple movement slows combine (strongest, multiplicative, or additive with a cap).
6. Slow magnitudes for ~20 hero abilities whose card has the slow only on an upgrade tier (shown blank above).
7. Whether Vortex Web keeps Slowing Hex's movement silence. Its tooltip text isn't in localization.
8. The "Silver (Transformed)" mapping to normal Silver. Which kit is active when needs in-game knowledge.
9. Accuracy of my hand classification. Spot-check ±2 rows per effect against in-game tooltips.
