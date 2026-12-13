# Structured ontology fixes (2026-12-12)

Job: fix `ontology/structured/` per `ontology/COMPARISON.md` (scoping bug, wiki tag, Unstoppable, missing effects,
self/ally buffs, upgrade tiers, interface for the next agents, tests). Game build 6913. Python:
`C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` (aliased `$py` below). Scratch:
`data\scratch\structured_fixes\`.

## 0. Baseline

- Backed up the generated JSON, REPORT.md and all `*.py` to `data\scratch\structured_fixes\` (and `orig_py\`).
- `$py -m unittest ontology.structured.test_interactions` -> 6 tests OK.
- Wrote `data\scratch\structured_fixes\stats.py <dir>` (counts) and `show.py item|ability "<Name>"` (dumps the
  english.json text keys, upgrades, card sections and data fields for one entity), `masks.py <State>` (finds
  modifiers with a state in EnabledStateMask / DisabledStateMask in ability-data and item-data).
- Baseline counts (`stats.py data\scratch\structured_fixes`): 473 entities (ability 180, effect 92, hero 45,
  item 156); 1847 relations (applies 662, blocks 16, has_ability 180, reduces 45, removes 8, scales_with 873,
  upgrades_into 63); tags file 1213 / text 628 / inferred 6; 26 rules; 0 wiki rows. Effect relations by target:
  self 303, enemy 371, ally 57 -> 360 self/ally (308 not innate item stats).

## 1. Cleanse scopes (fix 1)

- Cause: `query._covers` compared the rule's `o_class.kind` ("debuff") to the effect's kind, so
  crowd_control (root, silence, stun, sleep ...) never matched a debuff rule.
- Change: `build.COVERS` = debuff -> [debuff, crowd_control]; `rule(..., covers=)` writes `o_class.covers`;
  `_covers` reads it. The game's own wording counts CC as debuffs ("Remove all non-stun debuffs").
  `build.INSTANT` = knockback, knockup, pull, swap: never answered by a removal rule.
- Each rule's `q.scope` and `except` now quote its own text: Divine Barrier and Cheat Death "all non-stun debuffs",
  except stun; Dispel "all non-ultimate negative effects", except ultimates; Smoke Bomb / Frozen Shelter / Wretched
  Vapors "non-ultimate debuffs"; The Cube "all non-ultimate debuffs"; Quantum Entanglement T3 "non-ultimate debuffs"
  (50% reduce); Kingside Knight T3 "all debuffs" (no ultimate exception, per its text); Shadow Transformation
  "negative status effects"; debuff-resist rules "debuff duration"; Debuff Reducer "duration of all negative effects".
- Result: `what_answers silence --source "Binding Word"` now lists Divine Barrier and Cheat Death (by rule).
  Tests: `test_cleanse_scopes`, `test_cleanse_vs_ultimates`.

## 2. Wiki facts (fix 2)

- New `ontology/structured/wiki_facts.json`, generated once by `data\scratch\structured_fixes\make_wiki_facts.py`
  from `ontology/mechanics/wiki_lookups.md` (read only), ids checked against a build; now hand-maintained.
- `build.merge_wiki` merges it with tag `wiki`. Rule rows -> rule `confirmed` / `exceptions` lists; other rows ->
  relations (predicates applies, blocks, does_not_block, ignores, triggered_by, not_triggered_by, stacks_with).
- Contents: 161 rows + 1 wiki-only rule. Dispel Magic: 89 hero-ability rows (44 heroes, "after Tn" -> `at_tier`)
  + 38 items (Knockdown confirmed for the pre-stun debuff only) and Knockdown's stun as an exception; ultimate-debuff scope rows
  (Dispel, Smoke Bomb, Frozen Shelter, Cube, QE = not removed; Divine Barrier, Shadow Transformation, Shocking
  Reanimation = removed); Unstoppable vs Afterburn T2 and Silencer; Debuff Reducer vs Afterburn; Metal Skin vs
  Fixation (blocks the damage, stacks and T1 spirit damage get through), Djinn's Mark, Slowing Bullets, Kinetic
  Carbine, melee; melee triggers (Toxic Bullets no, Slowing Bullets and Weighted Shots yes); Siphon Bullets and
  Soul Exchange ignore healing reduction; Affliction T3 ignores incoming heal amps; Healbane stacking; Cheat Death
  healing and damage penalty; Wretched Vapors T2 heal bonus; Light Eater trigger; Plated Armor vs Light Eater;
  Radiant Daggers amp on item spirit damage; Rem Tag Along untargetable/invulnerable; Rule, Ratannia! damage resist.
- Shocking Reanimation purge is a wiki-only rule (its tooltip has no purge).
- Not taken from the page: hero crit stats, spread-shot pellet rule, Soul Urn, macro/economy notes (not per-entity
  interactions).
- Modes (query.MODES): confirmed, confirmed (wiki), by rule, inferred, gets through (wiki), not removed (wiki).
  "class candidate" was renamed "by rule". A scope-wide exception (ultimates) that only repeats the rule's text is
  not printed; a named exception (Knockdown) is printed even when the rule already excludes it.
- Tests: `test_wiki_facts`, plus new question cases (Divine Barrier vs Binding Word, Knockdown stun, Metal Skin vs
  Fixation).

## 3. Unstoppable (fix 3)

- Rule `unstoppable_suppresses_debuffs` (blocks, debuff+CC, scope "negative status effects (suppressed while
  active)", AbilityDuration, cannot activate while stunned/asleep). Slow block as an `inferred` relation: the item's
  own modifier is not in the dump; the shared Unstoppable modifier class has `EnabledStateMask` with `SlowImmune`
  (`json/ability-data.json#citadel_ability_bull_leap.ImmunityModifier.EnabledStateMask`, found with `masks.py`).
  Test: `test_unstoppable`.

## 4. Missing effects (fix 4)

Added (values from the named field): Light Eater spirit damage `Damage` 15; Naptime `DamageResistPctWhileChanneling`
30 and T1 `ConsumeStaminaOnWake`; Siphon Bullets holder `HealthStealPctHero` 2.5%; Spirit Shielding `TechResist` 15
(and Weapon Shielding `BulletResist`); Rule, Ratannia! `AllyDamageReduction` 15 (ally); Fixation `MaxStacks` 40 and
T1 `ProcDamage` 40; Bloodscent T1 `BonusMoveSpeed`, `WeaponDmgPerIsolationKill`; Itani Lo Sahn
`IncomingDamageReductionPercent` 70 on enemies; Arctic Beam `MaxGroundDashReductionPercent`; Soul Exchange T3
`BonusSpirit`; Wretched Vapors rush/crash time scale and T2 heal effectiveness; Lycan Curse (both kits) fire rate,
health, move speed, transform heal; Crimson Slash T1 melee bonus and T2 heal; Shocking Reanimation T1 bullet on-hit;
Royal Pestments return-fire chance and T3 damage cap; Rat Swarm per-bite damage. Magnitudes filled for Heavy
Barrage, Aura of Suffering (dash) and Enchanter's Satchel (fire rate slow).

The 24-ability gap list in REPORT.md: none needed a new relation beyond the above; all 24 are recorded in
`audit.REVIEWED` with the reason, and REPORT.md now shows "0 abilities" open and "24 reviewed":
Itani "slow" = slow motion (time stop); Chimera "slow" = a weakness of Danny; Stalker's Mark bleed and T3 heal
reduction recorded; Sleep Dagger and Rabbit Hex mentions negated; Napalm, Crow Familiar, Consecrating Grenade, Lethal
Venom heal reduction recorded (via `HealAmpReceivePenaltyPercent`); Arctic Beam / Frost Grenade "freeze" flavour;
Frozen Shelter wording about objectives; Soul Exchange = health swap; Grapple pulls Lash; Mini Turret DPS recorded as
spirit damage; Traveler = T3 interrupt conditions; Affliction T3 = blocks healing; Lil Helpers heals troopers; Tag
Along barrier amp recorded, stun is the knock-off condition; Lycan Curse / Binding Word "curse" are names/wording;
Wretched Vapors T2 heal bonus now recorded; Crimson Slash "slow" = its fire rate slow.
Test: `test_missing_effects`.

## 5. Self and ally buffs (fix 5)

- Scan: `data\scratch\structured_fixes\field_scan.py <dir>` lists card fields (Info sections, upgrades, item
  non-innate sections) that look like buffs or effects and that no relation or rule `src` cites (possible because
  srcs now name exact fields). First run: 125 ability fields, 32 item fields.
- Added from it: Shoulder Charge T3 weapon damage; Infernal Resilience T1 max health; Granny Long Legs melee resist;
  Rising Ram T1 weapon damage burst, T3 max health; Chain Gang T1 bullet/spirit resist; Ava T2 regen; Rejuvenating
  Aurora T3 heal; Rain of Arrows weapon damage and T3 evasion; Kudzu Connection T1 move speed; Ice Path T3 spirit;
  Medicinal Specter T3 regen; Leech Therapy regen, fire rate, T2 spirit per leech; Lurking Terrors T3 damage resist;
  Time Wall ally weapon damage; Still Life T1 regen, T3 move speed; Shadow Transformation T1 weapon damage, T2 move
  speed; Tag Along T3 spirit; items Counterspell spirit and move speed, Ethereal Shift spirit and move speed,
  Enchanter's Emblem spirit and cooldown reduction, Spiritual Overflow, Infuser, Diviner's Kevlar, Shadow Weave
  spirit, Opening Rounds, Rebuttal, Arcane Surge.
- Left (last scan: ~90 ability and 22 item fields): damage numbers (bonus damage, % current/missing health damage,
  headshot bonus), non-hero values, gold, summon health, stamina restores, clip size. They are damage or economy,
  not lasting buffs; the cards show them in stats or upgrade lines.
- Count of self/ally effect relations: 360 -> 436 (non-innate 308 -> 384). Every effect relation has
  target self / ally / enemy (test `test_self_and_ally_buffs`).

## 6. Upgrade tiers (fix 6)

- `build.upgrade_rows` stores `upgrades` on each ability entity (changed fields with delta, scale, unit; tooltip
  text; src `ability-cards.json#hero.slot.Upgrades.i`). Cards print `Tn upgrade: ...` lines. Effect srcs for upgrades
  now cite `Upgrades.<i>.<Field>` (list index, checked by `test_source_paths`). Test `test_upgrade_lines`.

## 7. Interface (fix 7)

- `build.py --out <dir>` (default this folder). `query.load(folder)`.
- `hero_card(name, compact=False)`, `item_card(name, compact=False)`, `team_cards(names, compact=True)`,
  `answers_for_effect(effect, source=None)`, `answers_for_hero(name)`, `effects_table()`,
  `graph_for(kind, name, opponent=None)`; all on the CLI. Documented in README.md "Interface for generators".
- Compact sizes: Haze 623, Warden 568, Bebop 531, Drifter 429, Rem 735, Rat King 537, Celeste 444, Seven 372; max
  over all heroes 778 (Nurse Harrow). graph_for: hero Seven 13 nodes / 12 edges; item Dispel Magic 5 / 4 (one
  rule node, one has_rule edge); matchup Seven vs Haze 47 / 52. effects_table: 736 rows.
- `answers_for_hero` keeps the strongest mode per item part (no "confirmed" + "by rule" duplicate for Unstoppable).
  Test `test_interface`.

## 8. Tests, determinism, report

- `$py ontology\structured\build.py` then `$py -m unittest -v ontology.structured.test_interactions`:
  15 tests OK (was 6). Questions: 28 cases, all Pass (25 before, 3 added).
- `build.py --out data\scratch\structured_fixes\det_a` and `det_b`: entities / relations / rules.json SHA-256
  identical across both runs and the in-place build (34606E3C..., 3B4B2E8D..., C5D872C6...). Build takes ~0.3 s.
- REPORT.md regenerated (wiki column, wiki confirmation counts, reviewed-mentions section, revised QUESTIONS
  answers). Isolated entities: 1 (`item:extra_regen`, innate stats only, as before).
- Counts after: 481 entities (ability 180, effect 100, hero 45, item 156); 1937 relations (applies 736, blocks 20,
  does_not_block 5, has_ability 180, ignores 3, not_triggered_by 1, reduces 45, removes 8, scales_with 873,
  stacks_with 1, triggered_by 2, upgrades_into 63); tags file 1225 / text 683 / inferred 7 / wiki 22; 28 rules;
  wiki: 22 relations + 133 rule confirmations + 6 rule exceptions (161 rows).
- QUESTIONS.md (21): fully 2 (1, 2), partly 9 (7-15; 8 now marks confirmed vs by-rule and shows exceptions),
  not 10 (3-6, 16-21).

## 9. Re-score

Same 24 entities as COMPARISON.md, against the game text (`txt.py`, `show.py` and the cards):
right 23 · partly 1 · wrong 0 · missing 0 (was right 14 · partly 10).
- Now right: Radiant Daggers (T3 +5%/stack and +9% fire rate on the T3 line), Light Eater (15 spirit damage, T1
  +15% lifesteal on the T1 line), Fixation (40 max stacks, T1 40 spirit proc), Bloodscent (T1 3 m/s, T3 +12% on the
  T3 line), Naptime (30% resist, T1 stamina), Cheat Death and Divine Barrier (CC covered; ultimate purge via wiki),
  Siphon Bullets (holder gain), Spirit Shielding (15%), Afterburn (T1 +16 DPS line).
- Still partly: Unstoppable. The suppress rule and slow block are there, but the slow block is `inferred` from a
  shared modifier mask, not from the item's own modifier.
- Caveat for all: an effect's magnitude is stored at the tier that introduces it; later deltas are printed as
  upgrade lines, not folded into the effect (e.g. Bloodscent amp 15% at base, +12% at T3 only in the T3 line).

15 new entities, `random.Random(20261212).sample` over the 312 abilities and items not in the 24:
Aura of Suffering, Petrifying Bola, Stake, Flame Dash, Burrow, Mystic Regeneration, Slowing Bullets, Riposte,
Spirit Snare, Grapple, Crippling Headshot, Lifestrike, Go For The Throat, Mystic Slow, Disarming Hex.
First pass: right 12 · partly 3 (Aura of Suffering self damage without its 70%; Riposte blocked only melee, text
says ability and melee damage; Grapple T2 weapon damage filed as outgoing damage amp). Fixed all three
(`SelfDamagePercentage`, a spirit-damage block during the parry window, `weapon_damage`). After: right 15.
Honest note: Riposte's "ability damage" is recorded as spirit damage, which is the usual but not the only kind.

