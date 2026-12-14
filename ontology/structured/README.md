# Deadlock hero interactions

Use this folder to answer questions about a hero, a player effect, or an item in normal play.
Start with the [tested questions](REPORT.md#interaction-questions) or the [six sample cards](REPORT.md#six-reference-cards).
The generated JSON and `query.py` work offline with Python 3.10+ and no third-party packages.

## Ask a question

From the repository root, try the specific pair first. Put the proposed answer or modifier first and the ability or item it acts on second.

```powershell
python ontology/structured/query.py interaction "Dispel Magic" "Static Charge"
python ontology/structured/query.py interaction "Duration Extender" "Static Charge"
python ontology/structured/query.py interaction "Sleep Dagger" Fixation
python ontology/structured/query.py matchup Haze Warden
python ontology/structured/query.py hero Celeste
python ontology/structured/query.py ability "Binding Word"
python ontology/structured/query.py item "Metal Skin"
python ontology/structured/query.py effect sleep
python ontology/structured/query.py what_applies "healing reduction" --target enemy
python ontology/structured/query.py what_answers stun --source Singularity
```

Python callers can import `from ontology.structured import query`. All functions return the CLI text. Use
`query.what_answers("sleep", source="Sleep Dagger")` or `query.what_applies("healing", target="ally")`.
Use a full ID for ambiguous names, e.g. `ability:silver_transformed_lycan_curse`. The two forms both have kits.

### How an agent should read the result

1. Identify the part of the ability that matters. On Seven's Static Charge, the initial charge lasts 3.5 s and the subsequent area stun lasts 0.9 s at base. They have different answers.
2. Check who receives the effect, its tier, the trigger, and whether the response must already be active. A self penalty cannot be recommended as a way to weaken an opponent.
3. Read the answer mode. **confirmed**: the game text or files name this effect. **confirmed (wiki)**: a general rule
   ("removes all non-ultimate debuffs") plus a wiki row naming this ability or item (Dispel Magic vs Static Charge).
   **by rule**: only the general rule covers it; nothing names the pair, so it is a conditional inference.
   **not removed (wiki)** / **gets through (wiki)**: a wiki row names an exception (Knockdown's stun vs Dispel Magic;
   Fixation's stacks through Metal Skin). Dispel Magic also forbids activation while stunned or asleep; report timing.
4. Use **inferred** for a link through a stat, such as enemy healing reduction against a healing ability. **Excluded ultimate** and **activation blocked** refer to the stated rule or stage only. **Unknown** means the files or this index do not establish a match.
5. Cite the source key and preserve the label. A line ending in `+2` has two more references in the JSON. Keep build popularity, advice and player statistics outside the answer until the mechanic is established.

`matchup` groups possible responses from shop items and the opposing kit. It omits generic resistance lists.
Use `what_answers` to see those, and supply `--source` for ultimate exclusions, resistance bypass and explicit no-cleanse flags.
Use `ability` for individual scaling fields. `hero` hides routine range, radius, duration, charge and cooldown multipliers.
These calls do not simulate a fight or rank purchases.

## Interface for generators (stable)

Other scripts (effects table, hero-sheet effects sections, hub graphs, live coach cards) read this folder only
through these functions. Call `query.load(folder)` first to read a build written with `--out`; the default is this
folder. Names accept display names or full ids. All are on the command line too
(`python ontology/structured/query.py <function> ...`, see `--help`).

| Function | Returns |
|---|---|
| `hero_card(name, compact=False)` | Text. Full: kit, effects with citations, one `Tn upgrade:` line per tier, wiki confirmations. Compact: each ability line ends with ` — ` and its plain-language summary, then one line per effect (`[Tn] effect → target magnitude duration`), no ids or citations, about 1,000–1,500 characters per hero. |
| `item_card(name, compact=False)` | Text, same two forms for an item (items with an active carry the summary on the head line). |
| `team_cards(names, compact=True)` | Text: the hero cards for a list (or comma string) of heroes, blank line between. |
| `answers_for_effect_rows(effect, source=None)` | List of dicts, one per answer (items and abilities), keys `query.ROW_KEYS`: `effect`, `answer` / `answer_label` / `answer_id` / `answer_kind` (item or ability), `predicate` (blocks, removes, reduces, does_not_block), `how` (the mode), `note` (scope note), `tier`, `part`, `rule` and `scope` for a general rule, `magnitude`, `unit`, `holder_cost` (list), `tag`, `src`, `wiki_src`, `text` (the line `what_answers` prints). |
| `answers_for_hero_rows(name)` | List of dicts: per effect of the kit that works against enemies (applied to an enemy, or a damage bonus on the caster's side against them, e.g. Fixation, Bloodscent), the shop items that answer it. The `ROW_KEYS` plus `hero`, `ability`, `ability_id`, `ability_label`, `fact` (the compact card line), `fact_effect`, `fact_effect_id`, `fact_target`, `fact_tier`, `fact_src`, `fact_n` and `group` (`debuff_resist` for duration-only resist rules). A fact with no item answer has one row with `how` = `no shop answer`. |
| `answers_for_effect(effect, source=None)` | Text over `answers_for_effect_rows`: same as `what_answers`; each line starts with its mode. |
| `answers_for_hero(name)` | Text over `answers_for_hero_rows`: a head line per effect, then each item answer marked confirmed / confirmed (wiki) / by rule / inferred / not removed (wiki), with its scope note and holder costs. Debuff-resist rules share one line; `no shop answer` when there is none. |
| `effects_table()` | List of dicts, keys `effect, source, ability, target, magnitude, unit, duration, tier, condition, tag, src`, plus (2026-12-13) `scaling, tiers, duration_scales, duration_note, magnitude_note`, sorted on effect, source, ability, tier, target. Every `applies` row (enemy, self and ally). `source` is the hero or item name; `ability` is empty for items. |
| `timer_modifiers()` | List of dicts (`holder, holder_id, kind, effect, magnitude, unit, scope, condition, part, tier, target, tag, src`): every item and ability that changes ability or item duration, cooldown, charges, time between charges, range or radius, plus every debuff-resist source (rules and the hero-data stat). CLI: `timer_modifiers` prints a table. |
| `ability_numbers(name, spirit=0, tier=0, duration_pct=0, cdr_pct=0, range_pct=0, radius_pct=None, bonus_charges=0, charge_delay_pct=0, target_resist_pct=0)` | Dict `{ability, state, properties, effects, uptime}`: every timing property and every effect's magnitude and duration for that state, each with `steps` (`step, value, tag`: file / inferred / unknown) and `notes`; `uptime` = duration / cooldown where both exist. Pass totals; combination rules are in `ontology/mechanics/timers.md`. `ability_numbers_text` and the CLI `ability_numbers "Static Charge" --tier 3 --duration-pct 22` print it. |
| `graph_for(kind, name, opponent=None)` | Dict `{"nodes": [...], "edges": [...]}` for kind `hero`, `item` or `matchup` (`graph_for("matchup", "Seven", "Haze")` or `"Seven vs Haze"`). Nodes: `id, type, label, kind` (hero, ability, item, effect, rule), `slot` on items, `target_side` (sorted subset of enemy / own / defended, from the graph's edges) and `effect_kind` on effects. Edges: `s, p, o, tag, src` plus qualifiers (`effect` on a scoped wiki row). A general rule is one node (`rule:...`) with one `has_rule` edge from its holder, carrying `at_tier` when the rule sits on an ability (0 = base); wiki confirmations add `confirmed_on` / `exception_for` edges from the rule node only to nodes already in the graph. A hero graph (and each side of a matchup) includes the shop items that answer the kit: the rows of `answers_for_hero_rows` without inferred links and debuff-resist rules. |

`build.py --out <dir>` writes the three JSON files and REPORT.md into `<dir>` (default: this folder), so a rebuild
can be diffed before replacing the committed files. The build is deterministic: two runs give byte-identical JSON.

## Wiki facts

[wiki_facts.json](wiki_facts.json) is hand-maintained from `ontology/mechanics/wiki_lookups.md` (deadlock.wiki,
CC BY-NC-SA 4.0: short paraphrases only, never training data). `build.py` merges it with tag `wiki`:
- a row with `rule` becomes an entry in that rule's `confirmed` list, or `exceptions` with `"exception": true`
  (`o` = the ability or item named, optional `effect`, `at_tier` = the wiki's "after Tn", or `scope` for a whole
  class such as "ultimate debuffs");
- any other row becomes a relation (`applies`, `blocks`, `does_not_block`, `ignores`, `triggered_by`,
  `not_triggered_by`, `stacks_with`) with `q.note`;
- `effect` scopes a row that names an ability or item to the one effect the wiki fact is about (`q.effect` on a
  relation, `effect` on a rule entry). "Metal Skin blocks Fixation" is about the bullet bonus
  (`effect:outgoing_damage_amp`), so it is not offered against Fixation's slow; the build checks that the named
  ability or item applies that effect. A defense row and a `does_not_block` row on the same pair print as one
  answer that says both halves;
- `rules` adds a rule that only the wiki states (Shocking Reanimation's purge).
Each row's `src` names the wiki page and section as wiki_lookups.md records it. Edit the JSON by hand; ids are
checked at build time.

Removal rules carry `o_class.covers`: a debuff rule covers `debuff` and `crowd_control`, because the game's own
wording counts crowd control as debuffs ("non-stun debuffs"). `except` then removes what the text excludes
(stun for Divine Barrier and Cheat Death; ultimates for Dispel Magic, Smoke Bomb, Frozen Shelter, The Cube,
Wretched Vapors and Quantum Entanglement; nothing for Kingside Knight). Knockback, knockup, pull and swap are
instantaneous and never answered by a removal rule.

## Data in ten lines

1. [entities.json](entities.json) has one record per hero kit, ability slot, normal shop item or effect. IDs use the type and a name slug.
2. Hero and item `props` store selected base values with units in their keys. Unknown cooldowns are null or absent.
3. [relations.json](relations.json) holds one `s`, `p`, `o` statement and a qualifier object `q` per row.
4. `has_ability` identifies the slot and ultimate flag. `upgrades_into` points from component to finished item.
5. `applies`, `removes`, `blocks` and `reduces` link an item or ability to an effect. `related_ability` records explicit links within a kit.
6. `target` is relative to the caster. `also_self` means both benefit. `can_self_cast` allows either target.
7. `at_tier` is the first applicable upgrade level, with 0 for base. Magnitudes use the named effect's direction. `part` distinguishes innate, passive and active.
8. `scales_with` points to a `stat:` literal. `field`, `base` and `coefficient` refer to one card field. The game uses several different scaling formulas.
9. [rules.json](rules.json) records each class statement once, with `q.scope` in the tooltip's terms, `except`, `o_class.covers`, and the wiki `confirmed` / `exceptions` lists. Effects use buff, debuff, crowd_control or event. Events such as completed hits and heal ticks stay outside purge rules.
10. `tag` describes the evidence for each fact. `file` denotes structured data, `text` a tooltip, `inferred` an interpretation, `wiki` a row from wiki_facts.json. `src` lists relative file paths and keys separated by ` + ` (list positions are numbers, e.g. `Upgrades.2`); wiki sources start with `deadlock.wiki/`.

Timing (2026-12-13, rules in [timers.md](../mechanics/timers.md)):
- Ability entities carry `timing`: every time, charge, range or radius property the card shows (`field, label,
  value, type, scales, src`, optional `tiers` = cumulative value per upgrade tier that changes it, optional
  `scaling` = non-modifier coefficients). `scales` lists the ability-data `Scale.Type` markers among duration,
  cooldown, charge_cooldown, max_charges, range, radius: the item stats the game applies to that property.
  Headers add `cast_delay_s` to `props`.
- `applies` rows carry `tiers` (later tiers' cumulative `magnitude` / `duration_s`, plus `scaling` when a tier
  changes the coefficient), `duration_scales` (true / false from the duration marker of the duration field;
  absent for items and fields the base card lacks), `scaling` (`of`, `stat`, `coefficient`), and
  `duration_note` / `magnitude_note` saying why a blank is blank. Reviewed rows state their own reason;
  `build.blank_notes` fills the class-wide ones ("instant" for events and displacements, "none: on or off"
  for crowd control and reveal, "distance not recorded" for displacements).
- `scales_with` rows carry `tiers: [{tier, base, coefficient}]` when an upgrade changes the field or its
  coefficient. Upgrades follow the files' own operation ([upgrade_ops.py](upgrade_ops.py)): a plain number
  adds; `"Multiply": true` on the value or on its `Scale` multiplies that part only (Baba's Brew T3 x1.3333
  on both, Lash Ground Strike T3 x2.2 on the value and +coefficient, the x0 coefficient on Viscous Puddle
  Punch, Drifter Rend and Billy Bashdown T3). `upgrades[].changes[]` carry `op: "multiply"` and
  `scale.op` when the file says so. `test_numbers_agree_with_calculator` checks every ability against
  calc/deadlock_calc.py at tiers 0-3 and 0 / 22 / 80 Spirit Power.

After the Codex audit (2026-12-13, log `logs/2026-12-13_structured_after_codex.md`):
- Timing rows: a marker whose `Scale.Value` is 0 is not in `scales` but in `scales_off` (Card Trick cooldown,
  Lil Helpers cast range, Naptime channel): items do not change it. `unit` is the game's printed postfix
  (`english.json <Field>_postfix`). A header timer only an upgrade adds has base 0 and `src` ending `.Upgrades`.
- `applies` rows carry `field` / `duration_field` (the card or item-data key), and may carry `removal_note`
  (an aura, zone or permanent stack that a purge is not shown to clear: removal rules do not answer it by rule).
  The build stops if a field the game prints with "%" is stored with a unit without "%" (`check_units`).
- Wiki rows may carry `effect` (scope a confirmation to one effect of the source: Knockdown's countdown, Sticky
  Bomb's attached bomb) or `branch` (take chance and condition from the holder's own file row: Plated Armor
  50% "stops the bullet's on-hit effects").
- Answers: a remove the holder cannot press at that moment is dropped (its own "cannot activate while", or a
  source that item-locks in the same cast); a block gets the note "activate before it lands". Melee damage is
  answered by bullet resist, damage over time by spirit or bullet resist from the source's unit (inferred).
  `interaction()` also prints `applies`, `no effect`, `unknown` and `activation blocked` lines; the six labels
  callers read are unchanged.
- On Windows, pipe printed cards with `python -X utf8` (or PYTHONIOENCODING=utf-8): the lines use arrows.
- Hero entities carry `debuff_resist_pct` when hero-data has one.

Ability entities also carry `upgrades`: one entry per tier with the changed card fields (`field`, `label`, `delta`, optional `scale` and `unit`), the tooltip text, and `src`.
Abilities and items with an active carry `summary`: `{text, tag: "text", src}`, the first sentence or two of the
in-game description the card shows (`english.json`, markup stripped, `{s:Field}` filled from the entry's values),
at most 160 characters.

## Rebuild and verify

```powershell
python ontology/structured/build.py data/deadlock-data/data
python ontology/structured/build.py --out data/scratch/rebuild   # compare before replacing
python -m unittest -v ontology.structured.test_interactions
```

The path is optional for the repo's usual layout. [build.py](build.py) writes the three JSON arrays and [REPORT.md](REPORT.md).
The game facts come solely from the local [deadlock-data](https://github.com/deadlock-wiki/deadlock-data) dump.
[ability_effects.py](ability_effects.py) and [item_effects.py](item_effects.py) map reviewed game entries to effects and fetch values from the dump.
Rebuilding updates field values. Review changed text and new abilities or items by hand.
The keyword scan only flags possible gaps. [audit.py](audit.py) uses the existing Markdown as a comparison.
The legacy graph, claim checker and coach context remain independent.

To extend the index, add a real question and expected evidence to [questions.py](questions.py).
Include a plausible wrong answer to reject. Check the exact card, modifier and tooltip for the player and tier.
Record the narrowest supported relationship, rebuild, and inspect both the answer and the discrepancy list.
This follows the question-driven scope in [Ontology Development 101](https://protege.stanford.edu/publications/ontology_development/ontology101-noy-mcguinness.html)
and adapts the [W3C pattern for relation attributes](https://www.w3.org/TR/swbp-n-aryRelations/) to simple JSON.

## Review decisions

| Discrepancy in build 6913 | Decision and primary evidence |
|---|---|
| Binding Word appears under resist shred. | T1 gives Warden extra bullet damage against trapped heroes. The tooltip only names Warden. See `english.json#ability_warden_lock_down_t1_desc`. |
| Frozen Shelter's text mentions invulnerability and freezing. | The final sentence refers to objectives. Record the hero slow and ally regeneration. See `english.json#ability_ice_dome_desc`. |
| Sleep Dagger mentions interrupt and invisibility. | Both are negated. Dash reduction at T3 is present but its value conflicts between `english.json#ability_sleep_dagger_t3_desc` and `ability-cards.json#hero_haze.1.Upgrades`. The number stays unknown. |
| Life Drain has a silence modifier in the older table. | The current upgrade fields and `english.json#ability_life_drain_t3_desc` do not give a silence trigger. Leave it unconfirmed. |
| Armor Piercer and Tankbuster appear under shred. | The qualifying hit ignores resistance. No lasting reduction is established. See `english.json#upgrade_aprounds_desc` and `english.json#upgrade_magic_shock_desc`. |
| Extra Regen has no links. | Its card lists two innate regen values. Keep them as properties. See `item-cards.json#upgrade_endurance.Info1`. |

### Three weak areas

- **Exact purge and immunity exceptions.** Most tools name effect classes. The wiki confirms Dispel Magic's list and a few others; every other pair is "by rule". Keep observations separate from file evidence.
- **Conditional and multi-stage effects.** An effect's magnitude and duration are stored at the tier that introduces it, with the deltas of the tiers up to it folded in, and later tiers in `q.tiers` (fixed 2026-12-13; before that, Stalker's Mark's T3 anti-heal read 5 s instead of 8 s). Interactions with other abilities and unresolved modifier triggers are incomplete. Review the [unmatched sources](REPORT.md#comparison-with-effectsmd) before promoting any.
- **Stacking and final values.** Coefficients and base effects do not establish stacking order, caps, or enhanced and corrupted variants. No final damage or net healing result is implied.

