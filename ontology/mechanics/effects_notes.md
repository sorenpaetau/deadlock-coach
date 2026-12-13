# Effects: definitions, caveats and open questions (hand-written)

Game build 6913. Companion to [effects.md](effects.md), which is generated from `ontology/structured/` and
lists who applies each effect and what answers it. This page keeps what is not a per-entity fact: how the game
files name effects, general rules that live in no other mechanics page, and open questions. Moved here from the
hand-written effects.md on 2026-12-12 (log: `logs/2026-12-12_effects_from_structured.md`). Tags: `[file]` game
data, `[text]` tooltip text or dated patch notes (`changelogs/wiki/*.txt`), `[inferred]` a reading.

Related pages: [removal_and_immunity.md](removal_and_immunity.md) (cleanses, Unstoppable, the wiki's Dispel
Magic list, "Not in the game files" there), [damage_and_stacking.md](damage_and_stacking.md) (stacking of
shred, fire-rate slows, damage penalties, CC diminishing returns), [channels_and_interrupts.md](channels_and_interrupts.md)
(silence vs channels, sleep waking), [healing_and_antiheal.md](healing_and_antiheal.md).

## How the game files name effects

- Crowd-control states appear in `ability-data.json` as `EnabledStateMask` entries (`Stunned`, `Silenced`,
  `Disarmed`, `Immobilized`, `Glitched`, `MeleeDisabled`, ...) or as modifier classes (`CitadelRoot`,
  `CitadelSilenced`, `CitadelDisarmed`, `CitadelStunned`) `[file]`. Most hero stuns are named only in tooltip
  text.
- Movement silence is the mask state `SilenceMovementAbilites` (sic), usually with `DashDisabledDebuff`,
  `SprintDisabled` and `StaminaRegenPaused` `[file]`.
- Curse = silenced + disarmed + no item use. The state is `Glitched` (in Grey Talon's Spirit Snare mask) `[file]`.
- Item data has no modifier blocks: every item effect comes from tooltip text plus the item's stat card `[file]`.
- Shop filter names (`EShopFilterStatus_*`) group crowd control as Curse, Disarm, Grounding, Immobilize,
  Silence and Stun. The inline tooltip glossary (`InlineAttribute_*`) adds Sleep, Slow, Knockback, Knockup,
  Pull, Pure Damage, Damage Amp, Reduced Fire Rate and Slow Resistance `[file]`.
- "Bleed" in item text means damage per second as a % of **max** HP; Decay uses % of **current** HP `[text]`.
- Movement slow magnitudes are % of move speed. Two slow modifier classes exist, `SlowBase` and
  `DiminishingSlow` `[file]`.

## General rules not stated elsewhere

- Silence deselects your ability (patch 2024-09-26) `[text]`.
- Being hit by bullets slows you 20%: `modifier_combat_status` `m_flBulletHitSlowPct 20` in the deadlock-api
  modifiers dump (`data/api_assets/modifiers.json`) `[file]`. It applies to everyone, so it is not a row in
  effects.md.
- Parry stuns the attacker: `CitadelParriedStun` on `citadel_ability_melee_parry` `[inferred]`. A universal
  mechanic, not a hero ability or item, so it is not a row in effects.md.
- CC diminishing returns, raw values from `modifier_crowd_control_diminish_watcher` `[file]`:
  `m_flReductionPerModifier 15`, `m_flMaxReduction 35`, `m_flModifierWindow 9` (summary in
  damage_and_stacking.md). A separate `modifier_citadel_stunned_no_cc_diminish` exists `[file]`, so
  `[inferred]` some stuns skip the diminishing.

## Open questions (not in the game files)

1. Which effects count as CC for diminishing returns, and which stuns use `stunned_no_cc_diminish`.
2. What `DiminishingSlow` does differently from `SlowBase` (decays over its duration, or diminishes when
   stacked) `[inferred from the name only]`.
3. How several movement slows on one target combine (strongest only, multiplicative, or additive with a cap).
   damage_and_stacking.md has the curve for fire-rate slows only.
4. Whether Vortex Web keeps Slowing Hex's movement silence. Its tooltip text is not in localization; the
   structured row is tagged `inferred`.
