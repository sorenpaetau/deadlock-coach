# Extraction log: ontology/mechanics pages (2026-12-12)

Goal: write `ontology/mechanics/*.md` (QUESTIONS 3-12) from local game data only. deadlock.wiki not touched.
Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` (stdlib).
Scratch scripts: `C:\Users\Soren\AppData\Local\Temp\claude\s\650127258191\scratchpad\x*.py` (x1..x12).
Data root below = `data\deadlock-data\data\` (build 6913).

## 1. Orientation (~5 min)
- Read AGENTS.md (v1 naive-first section), ontology/QUESTIONS.md, head of out/items.md and out/heroes/seven.md,
  and ontology/build_corpus.py (to learn what the generated sheets already include: all `{ability}_desc*`
  localization variants, card stats, T1-T3 upgrade text).

## 2. Survey of raw JSON keys (x1.py)
- Loaded item-data, ability-data, generic-data, misc-data, item-investment-data, soul-unlock-data, hero-data;
  printed union of sub-keys with counts.
- Useful finds: ability-data has `DebuffModifier`, `BuffModifier`, `SlowModifier`, `TargetModifier`,
  `AuraModifier`, `SelfModifier`, `BehaviourBits`. item-data has stat keys like `HealAmpReceivePenaltyPercent`,
  `StatusResistancePercent`, `StunDuration`, `SlowPercent`, but NO modifier blocks (0 state masks, see 3).
- item-investment-data.json = souls-spent bonus tables per category (Weapon/Vitality/Spirit, 11 thresholds).
- soul-unlock-data.json = level/boon table (RequiredSouls -> AbilityPoints/AbilityUnlocks/PowerIncrease).

## 3. State masks: the key structured find (x2.py, x3.py, x4.py -> scratchpad\masks.txt)
- Recursive walk of every dict with `EnabledStateMask`; record (ability key, modifier field name, Class/Subclass,
  mask list). Gotcha: mask is sometimes a list, sometimes a `|`-joined string; first version iterated the
  string char by char (garbage counts "_ 944, T 858"); fixed by splitting on `[|,]`.
- Counts: ability-data 129 modifier blocks with masks, item-data 0, npc-data 188, misc-data 25.
- State flags seen: Stunned, Silenced, Disarmed, Immobilized, Slowed, Muted, Glitched (=Curse), HealingDisabled,
  ModNoCleanse, Unstoppable, StatusImmune, SlowImmune, KnockdownImmune, FearImmune, Invulnerable,
  TechUntargetable, IgnoreBullets, IgnoreMelee, SilenceMovementAbilites, DashDisabledDebuff, CommandRestricted, ...
- **ModNoCleanse appears exactly twice**: Apollo ult target (`ability_fencer_ultimate` TargetModifier
  FencerUltimateTarget/Cursed) and Dynamo ult (`citadel_ability_self_vacuum` VacuumauraTarget). This is the only
  "can't be purged" marker in the dump. No `CANNOT_BE_PURGED` attribute anywhere.
- Coverage caveat: masks only exist where the modifier block is inlined in ability-data; most abilities
  (e.g. Seven's stun, Haze sleep) have no mask -> prose needed.

## 4. deadlock-api assets (3 GETs, UA `deadlock-ontology-hobby/0.1`)
```
Invoke-WebRequest -UseBasicParsing -UserAgent "deadlock-ontology-hobby/0.1" -Uri https://api.deadlock-api.com/v1/assets/{modifiers,items,heroes} -OutFile data\api_assets\<name>.json
```
- Saved: data/api_assets/modifiers.json (33 KB, 113 entries), items.json (6.5 MB, 782), heroes.json (1.2 MB).
- modifiers.json (x5/x6/x7.py): only class names + a few numeric props. No purge/dispel/debuff/ultimate flags.
  Useful entries: `modifier_crowd_control_diminish_watcher` {MaxReduction 35, ModifierWindow 9,
  ReductionPerModifier 15} (CC diminishing returns), `modifier_citadel_stunned_no_cc_diminish`,
  `modifier_combat_status` {BulletHitSlowPct 20}, `modifier_barrier_tracker` {DecayPause 5, DecayRate 60},
  `modifier_citadel_knockdown`, `modifier_citadel_feared`, `modifier_citadel_charmed`.
- items.json: per-item `behaviours` empty for shop items; `tooltip_sections` give the same text as localization
  (used it to recover Mystic Reverb's text, which is missing from english.json under the item key).
  Ability `behaviours` include `CITADEL_ABILITY_BEHAVIOR_NOT_SILENCABLE` (82) - same info as ability-data
  BehaviourBits `BehaviorNotSilencable` (17 in ability-data).
- Dead end: hoped modifiers endpoint had debuff/buff classification; it does not.

## 5. Localization glossary (x8.py, x9.py -> scratchpad\loc_hits.txt, gloss.txt)
- Regex over english.json keys/values for flex|slot|purge|dispel|cleanse|ultimate|unstoppable|debuff|diminish.
- Finds: `Citadel_FlexSlotUnlockedSlot02..04` (extra slot for killing 1 / 2 / all enemy Walkers),
  `EShopFilterStatus_*` (Curse, Disarm, Grounding, Immobilize, Silence, Stun), `CitadelComponentGroup_*`,
  `InlineAttribute_*` (game's own effect vocabulary: stun, silence, sleep, slow, immobilize, knockback, knockup,
  pull, pure damage, ...), many `modifier_*_debuff` display names.
- convars.json grep: `citadel_player_crit_multiplier` 1.25, `citadel_trooper_crit_multiplier` 1.5,
  `citadel_item_sell_price_ratio` 0.5, `citadel_hitbox_body_to_headshot_threshold` 15.
- Dead end: no slot-count field in any json (grep flex|MaxItems|ItemSlot|SlotCount|NumSlots in json/*.json -> only
  boneflex convars). item-data `ShopFilters` is present but empty for all 156 shop items.

## 6. Patch notes as rule source (x10.py -> scratchpad\rules.txt, rules2.txt, cl.txt)
- `changelogs/wiki/*.txt` (387 files total under changelogs; `versions/` is json and stops 2026-01-30, `wiki/`
  txt goes to 2026-11-30). First run pointed at versions/*.txt -> 0 files (dead end), switched to wiki/.
- Filtered bullet lines for general rules (stack|interrupt|headshot|falloff|lifesteal|anti-heal|diminish|purge|
  dispel|unstoppable|silence|curse|sleep|parry|channel|flex|investment), dropping lines that start with
  "ItemName:" -> 206 lines, read by hand.
- Key rules found: base slots 8->9 and flex 4->3, one per Walker (2025-11-21); headshot multiplier 1.65x
  (2025-11-21); stacking rules (CDR, fire-rate slows, lifesteal, range, duration, move speed, damage amps,
  damage penalties, outgoing spirit damage reductions stack diminishingly; bullet velocity additive);
  global 40% healing reduction removed (2026-01-30); Unstoppable no longer blocks anti-heal (2025-01-12);
  rejuv crystal dispels non-ult debuffs (2026-11-26); Silence/Sleep don't cancel channels (2024-06-20).
- These are tagged `[text]` with the patch date in the pages (patch notes are Valve text, may be superseded).

## 7. Item text (x12.py -> scratchpad\itemtext.txt)
- out/items.md lacks descriptions for ~15 items (Frenzy, Cheat Death, Fury Trance, Crippling Headshot, Juggernaut,
  Indomitable, Vampiric Burst, Echo Shard, Mystic Reverb...) because build_corpus only reads `Description` or
  `{key}_desc*`. Their text lives under other suffixes: `_passive`, `_active`, `_unkillable_passive`,
  `_headshots_desc`, `_slow_desc`; Indomitable under the odd key `upgrade_upgrade_auto_cleanse_desc`;
  Mystic Reverb has no english.json text at all -> took it from api items.json tooltip_sections.
- Dumped every english.json key with prefix = item key and suffix matching desc|active|passive|hint|_t\d.

## 8. Reading (slowest part)
- Read out/items.md fully (945 lines, ~31k tokens, two reads).
- Concatenated out/heroes/*.md (minus stat header lines) to scratchpad\heroes_all.txt (1372 lines, 100k chars)
  and read it in chunks to classify every ability by effect from tooltip prose + stats + T1-T3 text.
  Classification is manual (keyword matching would miss prose-only effects).

## 9. Post-compaction fill-in scripts (scratchpad)
- x13.py -> scratchpad\classes.txt: walk every ability in ability-data.json, collect every modifier `Class/Subclass`
  matching stun|root|silenc|disarm|sleep|hex|fear|knock|slow|heal|bleed|dot|burn|amp|resist|shred..., map
  ability key -> hero via hero-data.json `BoundAbilities` (dict of slot -> {Name, Key}; first try failed because
  I assumed a string). 169 abilities with CC-ish modifier classes. This is the structured backbone for the
  [file] tags (CitadelRoot, CitadelSilenced, CitadelDisarmed, CitadelPetrify, CitadelAnimalcurse, DiminishingSlow
  vs SlowBase, Drag, LuggageDrag...).
- Inline script: searched all json for DisabledStateMask / DebuffType / StatusEffectPriority / Purgeable keys.
  Result: DisabledStateMask only on the 7 Unstoppable-type modifiers (and it lists Slowed -> Unstoppable
  nullifies slows); DebuffType only on 6 NPC/pickup entries; StatusEffectPriority on 39 (UI ordering?).
  No purge flag anywhere. Dead end confirmed.
- x14.py: per playable hero slot ability, BehaviourBits filtered to channel/interrupt bits + AbilityChannelTime.
  This produced the channels table. Also dumped item-investment-data.json (full Spirit column: 7/11/15/19/38/45/
  52/59/66/75/100) and soul-unlock-data.json (36 rows).
- Inline: BehaviorDontTriggerSpellBlock is on 5 abilities, all non-playable kits. Item keys: Dispel Magic =
  upgrade_reduce_debuff_duration, Indomitable = upgrade_auto_cleanse, Ethereal Shift = upgrade_self_bubble.
- Inline: per-item stat lines from out/items.md filtered by effect keywords -> scratchpad\itemfx.txt (370 lines)
  for slow/shred/anti-heal magnitudes; per-hero slow stat lines -> scratchpad\slows.txt. "0%" slow values in
  hero cards mean the slow only exists on an upgrade tier.
- Item counts per tier/slot: item-data Tier/Cost (800/1600/3200/6400, T5 9999 = Street Brawl).
- Localization grep confirmed exact flex slot strings (Slot02-04 "killing one/two/all of the Enemy Walkers").

## 10. Writing the pages (~45 min of the session)
- Wrote ontology/mechanics/: effects.md, removal_and_immunity.md, healing_and_antiheal.md,
  damage_and_stacking.md, economy_and_slots.md, channels_and_interrupts.md.
- Classification method: effect type decided per ability by (a) modifier class/state mask from classes.txt ->
  [file], else (b) my reading of the tooltip + T1-T3 text in heroes_all.txt -> [text]. Magnitudes copied from the
  stat cards in out/. Patch-note facts tagged [text] with date.
- Effect counts in effects.md were recomputed by a script counting table rows per section (first draft had
  guessed counts; fixed).
- Things I removed while self-reviewing: an unsourced "community assumes multiplicative resists" line, an
  unsourced "full refund window" line, a guessed Dispel Magic internal key.
- Known weak spots: hero DoT / amp / shred rows have blank magnitudes where the stat only exists on an upgrade;
  hero classification is manual (+-2 per effect type).

## Pipeline notes for later
- Structured layer = ability-data modifier Class/Subclass + EnabledStateMask/DisabledStateMask + BehaviourBits
  (all deterministic). Text layer = english.json `{key}_desc`, `_t1/_t2/_t3_desc`, plus odd item suffixes
  (`_passive`, `_active`, `_headshots_desc`, `upgrade_upgrade_*`). Patch layer = changelogs/wiki/*.txt grep.
- Items have NO modifier data in the cleaned dump; item effects need text (or raw VPK parsing).
