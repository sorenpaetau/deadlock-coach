# 2026-12-12 structured ontology: gaps fixed, consumers moved to the rows API

Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` (`$PY`). Scratch (gitignored):
`data\scratch\structured_gaps\` (scripts named below live there). No git, no network.

## Baselines (before any edit)
- `snapshot.py snapshot_before.txt`: `answers_for_hero` + compact card for 45 heroes, compact card for 156 items.
- `before\`: copies of entities/relations/rules.json, REPORT.md, `ontology\mechanics\effects.md`, `ontology\heroes\`.
- `match_facts.py ... --out facts_before.md` (29,766 chars; differs from `data\reviews\153174882_facts.md`, which
  predates the effects job; the diff below is against this run).
- Coach dry run through `coach_dry.py` (wraps `live\coach_live.py`, writes to `coach_before\` instead of
  `data\live\`): `--hero Celeste --dry-run --history data\screens\readings --replay data\screens\tab_125503_053.png`.
  static 112,147 chars (~28,037 tok), per-match 30,854 (~7,714), uncached 9,452 (~2,363).

## 1. Wiki rows scoped to one effect
Cause: `query._answers` offered every wiki row whose object is the source ability against every effect of that
ability. `scan` of the 161 wiki rows (`python` loop printing each row with an ability/item object, its note and the
effects that object applies): 18 rows name an ability or item with a note narrower than "all of it".
- `wiki_facts.json`: optional `effect` on a row; set on 10 rows (`scope_wiki.py`): Metal Skin blocks Fixation
  (`outgoing_damage_amp`, Fixation's per-stack bullet bonus), Metal Skin does not block Fixation (`spirit_damage`),
  Plated Armor blocks Light Eater (`spirit_damage`), Healbane stacks with Healbane (`healing_reduction`),
  Unstoppable blocks Afterburn (`spirit_damage_reduction`) and Silencer (`damage_reduction`), Debuff Reducer
  reduces Afterburn (`damage_over_time`), Dispel Magic removes Siphon Life and Flame Dash (`periodic_damage`) and
  Siphon Bullets (`max_health_steal`). Left unscoped, because the note covers several effects or the whole
  ability: Grapple Arm, Scorn, Aura of Suffering, Sticky Bomb, Knockdown (has its stun exception), Metal Skin vs
  Djinn's Mark / Slowing Bullets / Kinetic Carbine (everything gets through).
- `build.py merge_wiki`: copies `effect` into `q.effect`; rejects a scope that is not an `effect:` id or that the
  named ability/item does not apply.
- `query._answers_ex`: skips an out-of-scope row; a wiki defense row carries its paired `does_not_block` notes
  ("gets through (wiki): ...") so it prints as one line; `answers_for_hero` drops the separate "gets through" line
  when its pair is listed for the same ability. Haze now: `Fixation · outgoing damage amp → self ... | confirmed
  (wiki) · Metal Skin blocks — blocks the bullet damage, including Fixation's bonus; gets through (wiki): stacks
  still build and the T1 spirit damage still lands`; Fixation's slow and spirit damage no longer list Metal Skin
  as blocking.

## 2. Missing answers
- Juggernaut vs slow: `answers_for_hero` dropped every `reduces` relation with `part: innate` (meant for the
  generic bullet/spirit resist on dozens of items). Juggernaut's slow resist and Leech's healing-reduction resist
  are innate. Fix: drop innate reducers only against damage hits (`*_damage`), as `matchup` already did.
  `count_before.py`: before, Juggernaut missing on 68 slow facts (41 heroes), Leech on 5 healing-reduction facts;
  after 0 and 0.
- Indomitable vs slow: not a gap. `upgrade_upgrade_auto_cleanse_desc` lists Stun, Chain, Immobilize, Sleep,
  Silence, Fear; the old prose listing on slows was wrong. Indomitable appears on every stun/root/sleep/silence/fear
  fact except Itani Lo Sahn's silence and Singularity's stun (both flagged uncleanseable in the files).
- Bloodscent: cause = target. The files model it as Drifter's own `outgoing_damage_amp` against isolated heroes,
  and `answers_for_hero` only read `target == enemy`. Fix: `AGAINST_ENEMY` = outgoing / spirit damage amps on
  the caster's side are listed too (12 facts: Fixation, Bloodscent, Grapple Arm T1, Ava T3, Radiant Daggers,
  Air Drop, Plot Armor, Barrage, Flying Cloak T2, Killing Blow, Flow State T3, Binding Word T1). Their answers are
  buff-strip rules (Cursed Relic, by rule) and scoped wiki rows; ultimates (Killing Blow, Air Drop) get
  "no shop answer".
- "no recorded item answer" is now "no shop answer" (3 facts: Spirit Snare's interrupt, Killing Blow, Air Drop).
- Audit (`audit_answers.py`): 61 item block/remove/reduce relations, 0 missing from
  `answers_for_effect_rows(effect)`; 443 hero-fact checks over 19 (item, effect) pairs, 2 misses, both the
  uncleanseable cases above (intended).

## 3. Magnitudes and durations
`scan_missing.py` (enemy `applies` rows lacking magnitude or duration): 213 before. Most are legitimate (crowd
control has no magnitude, displacement and hits have no duration, zone effects last while inside).
`scan_dur.py` narrows to expected fields: debuff/CC without a duration outside zone/displacement wording, and
debuffs without a magnitude: 47 + 10 before. Each was checked against `ability-data.json` / the card / the
introducing upgrade. Filled where a named field exists (`fix_fields.py`, 15 relations, 16 fields):
- Borrowed Decree slow: `SlowPercent` 64, `SlowDuration` 1.25 (both in ability-data and card Info2).
- Essence Theft weapon damage reduction: `MaxStolenAttackDamage` 25 (card label "Max Weapon Damage Stolen").
- Eternal Night vision reduction: `SmallVisionDistance` 15 m (card label "Reduced Vision").
- Scrap Grenade final detonation slow: `SlowDuration` (the ability's one slow duration field).
- Afterburn T2 spirit damage reduction: `BurnDurationBase` (the text says "Burn Effect: -35%").
- Frost Grenade T2 stamina regen lock: `SlowDuration` (text: "debuff now freezes Stamina Regen").
- Tier rows that add to the ability's one debuff take that debuff's field, as the base row does: Stalker's Mark T1
  shred and T3 healing reduction (`AbilityDuration`), Sand Blast T2 slow and dash reduction (`AbilityDuration`),
  Rat Swarm damage per bite (`DebuffDuration`, same as its shred row), Pillow Toss T2 fire-rate slow
  (`EffectDuration`), Screwjab Dagger T2 shreds (`StackDuration`), Spirit Rend shred (`DebuffDuration`, as Spirit
  Shredder).
After: 200 rows lacking either; expected-field gaps 34 + 7. Not filled (no field names the effect, or two
candidates): Alchemical Flask T3 fire rate (SlowDuration 3 vs DebuffDuration 7), Call Bell, Capacitor / Phantom
Strike side effects, Lethal Venom T2, Power Surge T3, Time Wall slow, Puddle Punch slow, Petrify T3 (base + delta),
Sleep Dagger T3 dash (text and field disagree), reveal / static charge (no magnitude by nature).

## 4. Summaries
`build.summary()`: the card's section DescKeys (the tooltip shown), else `{key}_desc`; `<br>` ends a sentence,
markup stripped, inline attributes named from `InlineAttribute_*`, `{s:Field}` filled from ability-data /
item-data; first sentence, plus the second when the first is under 90 chars and both fit in 160. Stored as
`summary: {text, tag: "text", src: "localizations/english.json#<key>"}`. 180 of 180 abilities, 44 of 44 items with
an active. Bloodscent uses `ability_drifter_hunger_passive_desc` (the card's key; the plain `_desc` is an older
"low on health" text). Compact cards print it after ` — ` on the ability line / item head line.

## 5. Rows API
`query.answers_for_effect_rows(effect, source=None)` and `answers_for_hero_rows(name)` return lists of dicts
(`query.ROW_KEYS`, plus fact context and `group` for the hero version). `what_answers` / `answers_for_effect` /
`answers_for_hero` are renderers over them (`hero_answer_lines(group)` is the per-fact renderer, also used by the
hero sheets). `_answers` is kept as a 3-tuple wrapper of `_answers_ex`. CLI: `query.py answers_for_hero_rows Haze`
prints JSON. README interface table updated.

## 6. graph_for
Hero graphs include the answering items (shared helper with matchup; inferred links and debuff-resist rules left
out). Nodes: `kind`, `slot` (items), `target_side` (from the graph's edges), `effect_kind` (effects). `has_rule`
edges carry `at_tier` for ability-held rules. Scoped wiki confirmations carry `effect`. Haze hero graph: 35 -> 38
nodes as drawn by the hub (+Juggernaut, +Cursed Relic via Fixation); Drifter 26 -> 29 (+Leech, +Cursed Relic).

## 7. Tests and rebuilds
6 tests added (`test_wiki_effect_scope`, `test_answers_complete`, `test_effect_fields`, `test_summaries`,
`test_rows_api`, `test_graph_fields`); compact-card limit raised from 1200 to 1200 + 4 x 163 (summaries).
`python -m unittest ontology.structured.test_interactions`: 21 tests OK.
`build.py --out scratch\run_a` and `--out scratch\run_b`: entities/relations/rules.json and REPORT.md identical
(Get-FileHash); in-place build identical to run_a. 481 entities, 1,937 relations, 28 rules (unchanged counts).
REPORT.md (the audit, written by build.py via audit.py) is unchanged against the copy in `before\`.

## 8. Effects page
`build_effects_page.py` reads `answers_for_effect_rows`; index moved to the top with an `answers` column. Two runs
to scratch identical; written in place (181,779 chars, was 181,439). Diffs against `before\effects.md`, other than
the index and filled durations/magnitudes: Unstoppable/Silencer row left the silence section (scoped to damage
reduction); Debuff Reducer/Afterburn left spirit damage reduction (scoped to damage over time); Metal Skin/Fixation
left slow; the Fixation "gets through" left slow and stays under spirit damage; the merged Metal Skin line now
appears under "Outgoing damage amp (self and allies)", because own-side sources are now passed for wiki rows (also
adds Metal Skin gets-through Kinetic Carbine there).

## 9. match_facts
Rows instead of regex (`answer(row)`, ult from `query.slots`); the Metal Skin "through" filter removed (scoping
does it). `match_facts.py data\matches\153174882.json --hero Celeste --screens data\screens\readings --out
facts_after.md` vs `facts_before.md`: 3 lines differ. Header text names the rows functions. Healing reduction:
Leech loses "not all sources" (now listed on Stalker's Mark T3 too). Slow: Juggernaut loses "not all sources"
(now listed on every hero slow). Both are the innate-reducer fix.

## 10. Hero sheets
Answers from rows; caster-side damage amps (Fixation, Bloodscent) now show answers under "On self and allies".
45 sheets + README regenerated, two runs identical, headings unchanged in all 46 files; +160/-78 lines
(Juggernaut 68, Leech 5, no shop answer 3, Metal Skin 5 added / 8 removed, filled magnitudes/durations).

## 11. Coach
`parse_answers` takes `answers_for_hero_rows`; "wiki rows disagree" logic removed; ability/item regexes cut the
" — summary" before parsing. `coach_dry.py ... --hero Celeste --dry-run --history data\screens\readings --replay
data\screens\tab_125503_053.png`: static 112,147 -> 112,147 chars (~28,037 tok); per-match 30,854 -> 34,468
(~7,714 -> ~8,617 tok); uncached 9,452 -> 9,846 (~2,363 -> ~2,462 tok). `live/README.md` numbers updated
(first press ~$0.154 1h / ~$0.099 5m, measured by the dry run).

## 12. Hub
`_self_graph` (graph_for matchup H vs H) replaced by `graph_for("hero")`; `rule_tier` read from the edge's
`at_tier`; node_info copies `kind`/`slot`/`target_side`/`effect_kind` from the graph node; app.js uses `n.slot`,
`n.effect_kind`, and shows `target_side` in the effect panel. Own copy on 127.0.0.1:8770 (pid stopped after):
Haze hero 38 nodes, 0 undrawn, all nodes with kind, all items with slot; Celeste vs Haze 49 nodes, 0 undrawn;
Dispel Magic item OK; page rendered in the browser pane with no console errors. The user's hub on 8765 untouched
(only GETs to compare: Haze 35 nodes, Drifter 26).

## 13. viz/build_data.py
Exits with code 1 and a message at once when effects.md starts with the generated marker.

## 14. Final checks
unittest 21 OK; `calc\deadlock_calc.py --selfcheck` OK (load failures 0); `live\state_read.py
data\screens\readings\tab_124716_034.json --hero Celeste` exit 0; coach dry run as in 11.
