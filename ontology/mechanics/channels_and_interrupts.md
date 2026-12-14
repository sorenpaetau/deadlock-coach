# Channels and interrupts

Game build 6913. Tags: `[file]` = `BehaviourBits` / `AbilityChannelTime` in `json/ability-data.json`;
`[text]` = tooltip or dated patch note; `[inferred]` = my reading.

Behaviour bits used here `[file]`:
- `Channelled`: the ability is a channel.
- `CannotCancelDuringChannel`: the *caster* can't cancel it voluntarily.
- `CooldownOnChannelEnd`: the cooldown starts when the channel ends.
- `RefundFull/HalfCooldownOnChannelInterrupt`: if the enemy interrupts the channel, part of the cooldown is
  refunded.
- `NotSilencable`: silence does not stop it.
- `CastableWhileBusy`: can be cast during other actions.
- `CastableWhileCmdRestricted`: can be cast while command-restricted (e.g. frozen).
- `HoldsAtMaxChannel`: the channel holds at its maximum.

Across all abilities in the dump (including non-playable kits), the counts are:
- Channelled 66
- CannotCancelDuringChannel 34
- CooldownOnChannelEnd 12
- RefundHalfCooldownOnChannelInterrupt 4
- RefundFullCooldownOnChannelInterrupt 2
- NotSilencable 17

## Playable hero channels (slot abilities)

Channel time is base seconds. "∞" means 9999, i.e. held until released or ended.

| hero | ability | slot | channel time | bits | tag |
|---|---|---|---|---|---|
| Apollo | Riposte | 2 | 0.8 | Channelled, CastableWhileBusy | [file] |
| Apollo | Itani Lo Sahn | ult | ∞ | Channelled, CannotCancel, CooldownOnChannelEnd | [file] |
| Baba | Baba's Brew | 3 | 1.0 | Channelled, CannotCancel, CooldownOnChannelEnd, HoldsAtMaxChannel | [file] |
| Baba | Feed The Birds | ult | 6.5 | Channelled, CooldownOnChannelEnd | [file] |
| Bebop | Hyper Beam | ult | 11 | Channelled | [file] |
| Billy | Bashdown | 1 | 0.3 | Channelled, CannotCancel, CooldownOnChannelEnd, HoldsAtMaxChannel | [file] |
| Calico | Ava | 3 | — | Channelled, CannotCancel | [file] |
| Calico | Return to Shadows | ult | 3 | Channelled, CannotCancel | [file] |
| Celeste | Shining Wonder | ult | ∞ | Channelled, CannotCancel, CooldownOnChannelEnd | [file] |
| Deadman Danny | Strix Salvo | 1 | — | RefundHalfCooldownOnChannelInterrupt | [file] |
| Deadman Danny | Chimera Mk1 | 2 | 5.0 | Channelled, CannotCancel | [file] |
| Dynamo | Rejuvenating Aurora | 3 | 5 | Channelled, CanHealPlayers | [file] |
| Dynamo | Singularity | ult | 2.75 | Channelled, CastableWhileBusy | [file] |
| Graves | Borrowed Decree | ult | 0.66 | Channelled, CannotCancel, CooldownOnChannelEnd, **RefundFull** | [file] |
| Grey Talon | Charged Shot | 1 | ∞ | Channelled | [file] |
| Grey Talon | Guided Owl | ult | 20 | Channelled | [file] |
| Lady Geist | Life Drain | 2 | — | CannotCancel | [file] |
| Lash | Death Slam | ult | 2.3 | Channelled | [file] |
| Mina | Sanguine Retreat | 2 | — | Channelled, CannotCancel | [file] |
| Mina | Nox Nostra | ult | — | Channelled | [file] |
| Mo & Krill | Burrow | 2 | 5 | Channelled | [file] |
| Mo & Krill | Combo | ult | 2.4 | Channelled | [file] |
| Nurse Harrow | Lurking Terrors | ult | 7.0 | Channelled | [file] |
| Paige | Plot Armor | 2 | — | CannotCancel | [file] |
| Paige | Rallying Charge | ult | 0.7 | Channelled, CannotCancel, **RefundHalf** | [file] |
| Pocket | Barrage | 1 | 2 | Channelled | [file] |
| Pocket | Enchanter's Satchel | 3 | 1.5 | Channelled | [file] |
| Rat King | Rule, Ratannia! | ult | — | Channelled | [file] |
| Rem | Tag Along | 2 | — | CannotCancel, CooldownOnChannelEnd | [file] |
| Rem | Naptime | ult | 1.9 | Channelled, CannotCancel, CooldownOnChannelEnd, **RefundHalf** | [file] |
| Seven | Storm Cloud | ult | 7 | Channelled | [file] |
| Shiv | Serrated Knives | 1 | 0.2 | Channelled | [file] |
| Silver | Boot Kick | 2 | 0.35 | Channelled, CannotCancel | [file] |
| Silver (Transformed) | Mauling Leap | 2 | 0.55 | Channelled, CannotCancel | [file] |
| Sinclair | Vexing Bolt | 1 | — | Channelled, CooldownOnChannelEnd | [file] |
| The Doorman | Hotel Guest | ult | 1 | Channelled, CannotCancel | [file] |
| Venator | Ira Domini | ult | — | CannotCancel, **RefundHalf** | [file] |
| Victor | Jumpstart | 2 | 0.35 | Channelled, CannotCancel | [file] |
| Victor | Shocking Reanimation | ult | 3 | Channelled, CastableWhileBusy, **NotSilencable**, CastableWhileCmdRestricted | [file] |
| Vindicta | Flight | 2 | 0.2 | Channelled | [file] |
| Violet | Still Life | 3 | 2.6 | Channelled | [file] |
| Violet | Abstract Landscape | ult | 0.6 | Channelled, CannotCancel, **RefundFull** | [file] |
| Viscous | Goo Ball | ult | — | CannotCancel | [file] |
| Wraith | Telekinesis | ult | 1.25 | Channelled | [file] |
| Yamato | Shadow Transformation | ult | 1.5 | Channelled, CannotCancel (+ Unstoppable / Invulnerable while channeling) | [file] |

The only playable slot ability flagged `NotSilencable` is Victor's Shocking Reanimation (the revive) `[file]`.
The other 16 NotSilencable abilities are innate or non-slot abilities (jump, dash, melee and similar)
`[inferred]`.

## What interrupts a channel `[text]`

- Silence Wave: "Silence does not interrupt channeling abilities". Per patch 2024-06-20, Sleep Dagger and
  Silence Glyph don't cancel channels either. `[inferred]` Silence Glyph is an older item, probably today's
  Silence Wave or Focus Lens.
- Cursed Relic: "interrupting, Silencing, Disarming, and preventing item usage". Explicitly interrupts.
- Grey Talon Spirit Snare: interrupts (tooltip).
- Rabbit Hex: "does not interrupt abilities".
- Mirage Traveler (teleport): "interrupted by damage, Stun, Immobilize, Sleep or Movement Silence".
- Infernus Concussive Combustion: "cannot be interrupted".
- Calico Ava: ends when you take damage. Ivy Air Drop: damage disables the carry.
- Majestic Leap (item): interrupted / can't be used for 5s if attacked. Healing Rite: dispelled by enemy
  player or objective damage.
- Rem Tag Along: knocked off if stunned by an ultimate.
- Sleep wakes on damage, except damage from abilities with `BehaviorDamageDoesntWakeFromSleep` `[file]`.
- `[inferred]` Stun interrupts channels. The data has no explicit statement; it is implied by the
  "interrupt" refunds and by Mirage's list.

## Unstoppable while channeling `[file]`

Several channels make the caster Unstoppable (mask: StatusImmune, SlowImmune, KnockdownImmune):
- Doorman Hotel Guest (`UnstoppableWhileChannelingModifier`)
- Rem Naptime (T3)
- Yamato Power Slash (while casting) and Shadow Transformation
- Abrams Seismic Impact (T3)
- Billy Chain Gang (T3)
- Warden Last Stand (T3)

Against these, an interrupt only works before the Unstoppable tier is bought, or not at all.

## Coaching takeaways `[inferred]`

- Channel ults worth buying an interrupt for:
  - Seven Storm Cloud (7s)
  - Bebop Hyper Beam (11s)
  - Nurse Lurking Terrors (7s)
  - Baba Feed The Birds (6.5s)
  - Dynamo Singularity (2.75s)
  - Mo & Krill Combo (2.4s)
  - Lash Death Slam (2.3s)
- The interrupt has to be a stun or Cursed Relic, not Silence Wave or Silencer.
- Paige, Rem, Venator, Graves and Violet ults refund cooldown when interrupted, which lowers the value of
  interrupting them.

## Not in the game files

1. **Exactly which CC types interrupt a channel** (stun yes? immobilize? displacement? disarm on gun
   channels like Hyper Beam?). Only individual tooltips mention it.
2. Whether **Silencer's** build-up silence interrupts (Silence Wave explicitly doesn't). More generally, not
   established: **whether a silence interrupts an ability already channelling** (only Silence Wave's tooltip
   says, and it says no; Cursed Relic interrupts by its own text). Asked by a coach test on 2026-12-14 (Silencer
   against Seven's Storm Cloud); the `interaction` tool prints this as NOT ESTABLISHED. Look up or test.
3. The list of **"Silence" vs "Silence Glyph"** behaviour since the rename: does Focus Lens interrupt?
4. Whether Unstoppable-while-channeling also blocks Cursed Relic (the 2025-12-16 fix says Curse no longer
   dispels Unstoppable targets, but not whether it interrupts them).
5. Channel times for abilities whose `AbilityChannelTime` is missing (Mina Nox Nostra, Rat King flag, Calico
   Ava, Venator Ira Domini).
