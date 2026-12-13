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
3. Treat **class candidate** as a conditional inference. Dispel Magic's text covers non-ultimate negative effects. It never names Static Charge. It also forbids activation while stunned or asleep. Report the timing constraint and the uncertainty about this particular purge.
4. Use **inferred** for a link through a stat, such as enemy healing reduction against a healing ability. **Excluded ultimate** and **activation blocked** refer to the stated rule or stage only. **Unknown** means the files or this index do not establish a match.
5. Cite the source key and preserve the label. A line ending in `+2` has two more references in the JSON. Keep build popularity, advice and player statistics outside the answer until the mechanic is established.

`matchup` groups possible responses from shop items and the opposing kit. It omits generic resistance lists.
Use `what_answers` to see those, and supply `--source` for ultimate exclusions, resistance bypass and explicit no-cleanse flags.
Use `ability` for individual scaling fields. `hero` hides routine range, radius, duration, charge and cooldown multipliers.
These calls do not simulate a fight or rank purchases.

## Data in ten lines

1. [entities.json](entities.json) has one record per hero kit, ability slot, normal shop item or effect. IDs use the type and a name slug.
2. Hero and item `props` store selected base values with units in their keys. Unknown cooldowns are null or absent.
3. [relations.json](relations.json) holds one `s`, `p`, `o` statement and a qualifier object `q` per row.
4. `has_ability` identifies the slot and ultimate flag. `upgrades_into` points from component to finished item.
5. `applies`, `removes`, `blocks` and `reduces` link an item or ability to an effect. `related_ability` records explicit links within a kit.
6. `target` is relative to the caster. `also_self` means both benefit. `can_self_cast` allows either target.
7. `at_tier` is the first applicable upgrade level, with 0 for base. Magnitudes use the named effect's direction. `part` distinguishes innate, passive and active.
8. `scales_with` points to a `stat:` literal. `field`, `base` and `coefficient` refer to one card field. The game uses several different scaling formulas.
9. [rules.json](rules.json) records each class statement once, with scope and exceptions. Effects use buff, debuff, crowd_control or event. Events such as completed hits and heal ticks stay outside purge rules.
10. `tag` describes the evidence for each fact. `file` denotes structured data, `text` a tooltip, `inferred` an interpretation. `src` lists relative file paths and keys separated by ` + `.

## Rebuild and verify

```powershell
python ontology/structured/build.py data/deadlock-data/data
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

- **Exact purge and immunity exceptions.** Most tools name effect classes. Test important pairs in the game, starting with the charge before Seven's stun. Keep observations separate from file evidence.
- **Conditional and multi-stage effects.** Numeric changes after an effect's first tier, interactions with other abilities and unresolved modifier triggers are incomplete. Review the [unmatched sources](REPORT.md#comparison-with-effectsmd) before promoting any.
- **Stacking and final values.** Coefficients and base effects do not establish stacking order, caps, or enhanced and corrupted variants. No final damage or net healing result is implied.

