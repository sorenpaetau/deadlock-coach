# 2026-12-12 Ontology comparison: prose vs structured

Job: compare `ontology/structured/` (Codex) with the prose pages by checking against game files (build 6913).
Output: `ontology/COMPARISON.md`. Scratch: `data/scratch/ontology_compare/`. Helper scripts (not committed) were in
the session scratchpad: `dump.py` (game text + card values + `query.py` output + prose grep per entity),
`pairs.py` (game text + structured relations/rules + effects.md rows per source), `digest.py` (coach digests).
Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` (`$py`). No git, no network.

## 1. Rebuild and tests
- Read `build.py` first: it writes the three JSON files and REPORT.md into its own folder (`HERE`), so it was not
  run in place. Copied `ontology/` to `data/scratch/ontology_compare/ontology/`, deleted the four outputs there.
- `& $py -I ontology\structured\build.py <repo>\data\deadlock-data\data` failed: `-I` drops the script folder
  from `sys.path` (`ModuleNotFoundError: ability_effects`). Ran without `-I` in the scratch copy.
- Output: `473 entities (ability × 180, effect × 92, hero × 45, item × 156), 1847 relations and 26 general rules.`
  0.29 s. `Get-FileHash`: entities/relations/rules.json identical to committed; REPORT.md not (28 differing lines,
  all effects.md line numbers shifted by one, e.g. L405 → L406). Second run: same result.
- Tests in scratch: 6 run, 5 OK, `test_source_paths` skipped (looks for the dump at `HERE.parents[1]/data`).
  From the repo root with `PYTHONDONTWRITEBYTECODE=1`: `python -m unittest ontology.structured.test_interactions`
  → 6 OK (read-only test file, checked first).
- Effect detection: `ability_effects.py` has ~453 row calls, `item_effects.py` ~153; grep for literal
  `magnitude=`/`duration_s=` numbers found none; values are fetched by field name (`stat(key)` → KeyError if a field
  disappears).

## 2. Entity sample
- Chosen: the 14 names in the brief plus awkward extras (Static Charge: two-stage; Grapple Arm: file-only modifier;
  Infernal Resilience, Bloodscent: passives with tiers; Naptime: channel + tiers; Unstoppable, Toxic Bullets,
  Debuff Reducer: immunity, bleed, duration resist). Bloodscent and Naptime also feed step 6.
- `& $py -I dump.py "ability:Radiant Daggers" ...` → `sample_abilities1..3.txt`, `sample_items1..2.txt`.
  First item run crashed (item `Upgrades` are strings); fixed. Item DescKeys carry a `#` prefix; stripped.
- Extra lookups in `ability-data.json`: Smoke Bomb `PhaseOutModifier` mask Invulnerable but `PhaseOutDuration` 0;
  Grapple Arm `SlowPercent` 72, `RestrictionDuration` 0.5; Bloodscent `ability_drifter_hunger_passive_desc` says
  "isolated" (base desc says "low on health"); Spirit Shielding Info2 `TechResist` 15 is `ConditionallyApplied`.
- Scores: structured 14 right / 10 partly; prose 20 right / 4 partly. Details in COMPARISON.md §2.

## 3. Disagreement lists
- Unmatched prose sources: every other entry of the 49 in REPORT.md (indices 0, 2, …), with Life Drain and
  Pocket Barrage swapped in for Binding Word (already in §2) and one duplicate. `pairs.py` → `unmatched_a.txt`,
  `unmatched_b.txt`. Modifier presence checked with an AST-free walk of `ability-data.json` for Stake
  (`DisarmModifier`, no duration), Plot Armor (`CitadelDisarmProc` MeleeDisabled), Entangling Bola (`CitadelRoot`
  present, mask lacks Rooted), Stone Form (`ChargeDragEnemy`), Develop Queen (`ChessmasterQueenHoldinplace`).
  Result: 15 prose errors, 2 artifacts, 3 structured gaps.
- Relations without a row: 30 picked from the grouped list, deliberately enemy-applied (shred, amp, DoT, slow,
  stun, displacement, heal reduction, stamina). `pairs.py` → `norow_a.txt`, `norow_b.txt`. Healing reductions
  re-checked in `healing_and_antiheal.md` (lines 35–39 have them). Storm Cloud knockback first judged
  unsupported, then confirmed by `LightningStrikeKnockBackForce` 500 and `src="@text_lightning_strike_desc"`.
  Result: structured 28 right, 2 imprecise, 0 wrong; prose 17 gaps, 2 blank, 3 misfiled.

## 4. Rules
- Printed `rules.json` (26 rules). Read `query._covers`: crowd control is covered only when
  `q.scope == "negative effects"`. Confirmed with `query.py what_answers silence --source "Binding Word"`:
  Divine Barrier, Cheat Death absent. `tag` enum file/text/inferred enforced by `test_source_paths`.

## 5. Questions
- Ran into `questions_run.txt`: `hero Warden`, `what_applies stun --target enemy` (26 lines),
  `what_applies "healing reduction"` (12), `what_answers stun --source "Static Charge"`,
  `interaction "Dispel Magic" "Static Charge"` (charge = class candidate, stun = activation blocked),
  `what_answers sleep --source "Sleep Dagger"`, `effect interrupt`, `what_answers "spirit damage"` (33),
  `matchup Haze Warden` (65), `what_answers "healing reduction"` (25).
- Prose: listed headings of economy_and_slots (168 lines), damage_and_stacking (127), formulas (466), macro (463),
  channels_and_interrupts (134) to say which page answers which question.
- Structured: yes 2 / partly 9 / cannot 10. Prose: yes 11 / partly 6 / cannot 4.

## 6. Coach context
- `digest.py` copies `sheet_sections … hero_digest` out of `live/coach_live.py` by AST (no import of the live
  module) and calls `ontology.structured.query.hero` for Haze, Warden, Bebop, Drifter, Rem, Rat King.
- Prose 12,916 chars / 97 lines; structured 14,999 / 151; structured without `[file|text|inferred …]` brackets
  8,044. Files: `digest_prose.txt`, `digest_structured.txt`, `digest_structured_nocite.txt`.

## 7. Graphs
- Read `hub/server.py` (graph = `viz/build_data.py` run in memory) and the rule expansion in `build_data.py`
  (line ~441). Cheat Death's old contradiction found in `logs/2026-12-12_hub.md:62` (rule expansion "removes
  healing reduction" vs its own −60% heal). Checked each of the five against the structured JSON and queries.

## Slow parts
None over a second except reading outputs; the rebuild is 0.3 s, each query < 0.5 s.
