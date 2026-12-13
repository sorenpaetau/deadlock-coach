# Prose vs structured ontology: a comparison by checking (build 6913, 2026-12-12)

**Prose** = `ontology/mechanics/*.md`, `ontology/heroes/*.md`, `out/items.md` (the hub graph comes from it via
`viz/build_data.py`). **Structured** = `ontology/structured/` (Codex). Every verdict below was checked against
`data/deadlock-data/data` (ability/item JSON, card files, `localizations/english.json`). The commands, samples and
raw dumps are in `logs/2026-12-12_ontology_comparison.md` and `data/scratch/ontology_compare/`.

## Results at a glance

| Check | Structured | Prose |
|---|---|---|
| 1. Runs, deterministic | Yes. Rebuild takes 0.3 s; `entities/relations/rules.json` byte-identical to the committed files, twice. `REPORT.md` differs only in effects.md line numbers (effects.md changed since). Tests: 6 run, 5 pass, 1 skipped in scratch; **6/6 pass** from the repo root. | Hero sheets and items.md are generated; mechanics tables are hand-written and not rebuilt. |
| 1b. Effect detection | ~450 hand-written ability rows + ~150 item rows that name the **field**; numbers come from the dump. No hard-coded magnitudes. Regex scan only flags gaps. | Hand-typed rows; magnitudes typed in or left blank; graph made by keyword-matching prose. |
| 2. 24 sampled entities | right 14 · partly 10 · wrong 0 · missing 0 | right 20 · partly 4 · wrong 0 · missing 0 |
| 3a. 20 of 49 "unmatched prose sources" | 0 errors; 3 plausible gaps | 15 errors (6 dead rows, 4 misfiled, 5 false/unsupported) |
| 3b. 30 of 509 "relations without a row" | 28 right, 2 imprecise, 0 wrong | 17 real gaps, 2 blank rows, 3 misfiled |
| 4. General rules | 26 rules, one record each, free-text exceptions. **Scoping bug**: 8 removal rules don't cover crowd control. No `wiki` tag. | Rules as prose with `[wiki]` tags, 44-row Dispel list, stacking formulas. |
| 5. QUESTIONS.md (21) | yes 2 · partly 9 · cannot 10 | yes 11 · partly 6 · cannot 4 |
| 6. Enemy-team context (6 heroes) | 15.0k chars with citations, 8.0k without | 12.9k chars |
| 7. Hub graph problems (5) | 4 fixed, 1 mostly fixed | (the source of them) |

## 2. Entity sample (12 abilities, 12 items)

Abilities were chosen to be awkward: passives, multi-stage effects, upgrade tiers that add effects, text/field
conflicts. Items cover cleanses, immunities, anti-heal, procs and conditional stats.
Right = all effects present with correct values; partly = an effect or a tier value missing, or one misstatement.

| Entity | Structured | Prose | What settles it (game files) |
|---|---|---|---|
| Radiant Daggers | partly: amp 6%×6, 30 s right; T3 +5%/stack not shown | right (celeste.md, wiki note); no effects.md row | `MagicIncreasePerStack` 6, T3 +5, `FireRatePerStack` T3 9 |
| Light Eater | partly: only 18% spirit lifesteal; misses the on-hit bonus spirit damage debuff (15 +0.34 SP) and T1 +15% lifesteal | right (sheet + wiki_lookups) | desc "Blasted enemies take [spirit damage] when attacked by Celeste"; Info2 `Damage` 15 |
| Smoke Bomb | right (sprint speed absent) | partly: removal_and_immunity.md:158 lists it as **invulnerable** | `PhaseOutDuration` 0; text says invisible only |
| Fixation | partly: 0.2/stack, 6 s, T1 12% slow right; no max stacks (40), T1 spirit proc not a relation | right (haze.md full) | Info1 `MaxStacks` 40; T1 `ProcDamage` 40 |
| Binding Word | right (T1 read as Warden-only amp, per text; README flags it) | partly: T1 filed as resist shred, magnitude blank | T1 text "Warden deals +20% more Bullet Damage" vs field `BulletArmorReduction` 20: unresolved in files |
| Last Stand | right (70%/15% heal, 50% resists, fear immune, T3 unstoppable) | right (removal L151 tags FearImmune as T3; it is base) | desc + Info1 |
| Afterburn | right (14 DPS, 3 s, T2 −35% spirit) ; T1 +16 DPS not shown | right | Info1, T2 `OutgoingTechDamagePercent` −35 |
| Static Charge | right: 3.5 s charge and 0.9 s stun as separate effects | right | `ShockDelay` 3.5, `StunDuration` 0.9 |
| Grapple Arm | right (pull, 0.5 s movement lock, 72% slow, T1 20% amp) | partly: T1 amp filed under resist shred; slow blank | `SlowPercent` 72, `RestrictionDuration` 0.5, T1 `BulletAmp` 20 |
| Infernal Resilience | right (13%/20 s, T2 18% melee lifesteal, T3 20% debuff resist) | right | Info1 + upgrades |
| Bloodscent | partly: 15% amp right; misses T1 +3 m/s, T3 +12% | partly: effects.md files it as damage-taken amp **on target** (team-wide); it is Drifter-only | desc "you deal amplified damage against them" |
| Naptime | partly: misses base 30% damage resist while channeling, T1 −1 stamina | right (sheet) | Info1 `DamageResistPctWhileChanneling` 30 |
| Dispel Magic | right (one rule, except ultimates, blocked while stunned/asleep, 250 heal, 2 m/s 3 s) | right, plus wiki removed list | `_active_desc`, Info2 |
| Healbane | right | right (+ stacking, Dispel) | Info2 −35%, 8 s, 170 |
| Metal Skin | right (incl. self −1.5 m/s, −20% dash) | right (+ wiki: on-hit still lands) | Info1/Info2 |
| Cheat Death | partly: values right; its cleanse rule does not cover crowd control (see §4) | right | "remove all non-stun debuffs" |
| Siphon Bullets | partly: enemy side only; the holder's stolen HP gain is missing | right (2.5%, 17 s, ignores anti-heal [wiki]) | "steal Max HP" |
| Spirit Shielding | partly: drops the 15% spirit resist (ConditionallyApplied filter) | right in items.md; no row in mechanics pages | Info2 `TechResist` 15 |
| Suppressor | right | right | 28%, 4.5 s |
| Bullet Resist Shredder | right | right | −10%, 8 s |
| Divine Barrier | partly: same crowd-control scoping bug; no place for "also purges ultimate debuffs" [wiki] | right | desc + wiki |
| Unstoppable | partly: 5 blocks + 25% resist; misses "suppress negative status effects" and slow immunity | right (mask StatusImmune/SlowImmune [file]) | desc; modifier mask |
| Toxic Bullets | right | right | 1.9%/s, −40%, 4 s |
| Debuff Reducer | right | right | 25% |

Note: prose scores well here because hero sheets and items.md are faithful generated dumps. Its errors sit in
the hand-made mechanics tables, which is what step 3 measures. Structured's misses are omissions, never
contradictions, except the scoping bug.

## 3. The two disagreement lists

**20 of 49 unmatched prose sources** (every other entry, in REPORT order):
- Prose wrong, dead rows from zero-valued modifiers: Bashdown slow (`SlowPercent` 0) and fire-rate slow
  (`FireRateSlow` 0), Chain Gang fire-rate slow (0), Concussive Combustion slow (no field), Kingside Knight slow
  (`SlowPercent` 0), Gutshot slow (`DebuffDuration` 0), Living Ink slow (no slow anywhere).
- Prose misfiled: Arctic Blast under Stun (it freezes); Call Bell's −40% accuracy under Fire-rate slow; Goo Ball
  `ViscousRollingResist` under Resist shred (it is Viscous's own +35% resists); Pocket Barrage under damage-taken
  amp (text: "grant Pocket increased damage").
- Prose false or unsupported: Stake "tether + disarm" (text: tether only; bare `DisarmModifier`, no duration);
  Entangling Bola "root" (mask has no Rooted; text: movement abilities blocked); Time Wall "time stop on touch"
  (text: stops *projectiles*; enemies are slowed 64%); Soul Exchange T3 "ground DoT" (T3 is +60 SP, +40% fire rate,
  +50% spirit resist); Life Drain silence (no silence field or text in any tier).
- Audit artifacts, neither wrong: Shadow Transformation (prose says the caster ignores it), Torment Pulse (periodic
  hit vs "DoT" naming).
- Structured gap, prose plausible (modifier present, no text/duration): Plot Armor melee-disable proc
  (`CitadelDisarmProc` mask MeleeDisabled), Stone Form drag (`ChargeDragEnemy`), Develop Queen hold-in-place lift.

**Estimate for all 49:** ~37 prose errors, ~7 structured gaps, ~5 artifacts.

**30 of 509 relations without a row** (enemy-applied effects picked on purpose, since those are what prose
tables claim to cover): structured right 28; imprecise 2 (Rat Swarm DoT has no magnitude; Vortex Web's 0.5 s
`TetherDuration` called "root"); wrong 0. Storm Cloud's knockback looked unsupported but is backed by
`LightningStrikeKnockBackForce` 500 and its own text key. Prose: 17 real gaps (Rat Swarm has no row at all;
Crow Familiar 6%/6% shred; Spirit Strike 6% shred; Stalker's Mark T1 −8%; Kinetic Pulse T2 −15%; Snap Trap T3 +30%;
Alchemical Flask T1 stamina and T3 −30% fire rate; Frozen Shelter T2 −20% fire rate; Point Blank 20% slow;
Chimera knock-up and self-stun; Death Slam base stun; Shining Wonder −22% dash; Leech Therapy DoT), 2 blank rows,
3 misfiled (Armor Piercer, Blasted, Essence Theft), 4 present on the healing page, 4 with no table expected.

**Estimate:** structured ~0–2% wrong and ~7% imprecise across ~760 effect statements (≈ 0–15 wrong, ~50 vague).
Prose effects.md: ~37 bad rows out of ~290 sources (≈13%) plus roughly 70–90 enemy-applied effects missing.

## 4. Rules, wiki facts, exceptions

- **Structured** stores each class statement once (`rules.json`: `o_class.kind`, `except` list, `q.scope`). Good
  shape, but: `query._covers` only lets a rule cover crowd control when `scope == "negative effects"`. Only Dispel
  Magic, Debuff Reducer and Shadow Transformation have that scope. So Divine Barrier, Cheat Death, Smoke Bomb T3,
  Frozen Shelter T3, The Cube T3, Wretched Vapors T3, Kingside Knight T3 and all debuff-resist rules are **not**
  offered against root, silence, sleep, disarm or fear. Checked: `what_answers silence --source "Binding Word"`
  omits Divine Barrier although its text says "Remove all non-stun debuffs".
- No `wiki` tag: the tag enum is file/text/inferred and the test enforces it. The 44-row Dispel list,
  "Divine Barrier also purges ultimate debuffs", Metal Skin's on-hit pass-through, stacking formulas, all absent.
  Result: Dispel vs Static Charge is a "class candidate" in structured but a confirmed `[wiki]` removal in prose.
- Exceptions are free text (`["from ultimates"]`, `["stun"]`); per-effect `uncleanseable` flags exist (Itani Lo
  Sahn, Singularity). Debuff resist is a `reduces debuff` rule with magnitude. Unstoppable has no
  "suppress negative status effects" rule at all.
- **Prose** holds all of this as readable rules with tags, plus open questions and wiki answers, but nothing checks it.

## 5. QUESTIONS.md

Structured, from running `query.py` (log has the outputs): **yes** Q7 (what_applies stun: 26 sources with
durations), Q13 (matchup Haze vs Warden lists answers per effect); **partly** Q1, Q2 (no Enhanced/Corrupted,
conditional stats dropped), Q8, Q9 (no "gets through"), Q10 (no stacking), Q11, Q12, Q14, Q15; **cannot** Q3–Q6,
Q16–Q21.
Prose, for a model reading pages: Q1 hero sheet (~170 lines), Q2 items.md (5–7 lines per item), Q3–Q4
economy_and_slots.md (168), Q5–Q6 formulas.md / damage_and_stacking.md, Q7 effects.md section (30–60 lines, with the
errors above), Q8–Q9 removal_and_immunity.md (~220), Q10 healing_and_antiheal.md, Q11 channels_and_interrupts.md
(134): **yes** 11. **Partly** Q12–Q16, Q21 (macro.md). **Cannot** Q17–Q20 (playbook/stats layers by design).

## 6. As coach context (enemy team Haze, Warden, Bebop, Drifter, Rem, Rat King)

Prose digest (`live/coach_live.py` `hero_digest`): 12,916 chars, 97 lines. Structured `query.hero` cards:
14,999 chars, 151 lines; 8,044 chars with the source brackets stripped.
- Prose has: damage profile label, plain-language ability text, upgrade text, and **an answer list per effect**.
  It lacks Rat Swarm's shred and every effect effects.md missed; magnitudes are often blank.
- Structured has: every effect with target, tier, magnitude, duration, condition, scaling coefficients, ally
  buffs (Rat King banner: slow immunity, move speed, knock-up). It lacks answers (needs `matchup`), damage profile,
  readable descriptions, Royal Pestments' bullet deflection and the banner's ally damage reduction.
- For a buy decision I would hand the model the **structured card without citations plus the prose answer
  lists**: denser, more correct facts per character, and the answer list is what makes it actionable.

Excerpt, Rat King, prose:
```
- Ability 2: Rat Swarm: Call forth a swarm of rats that leap onto enemies, dealing Spirit DPS and reducing their
  Bullet Resist with every bite. ...; damage: Damage per Bite 8 (+0.08 x SP); cd 24 s
  upgrades: T2 Increased Swarm Size +4s Debuff Duration; T3 +8 Damage and -1% Bullet Resist per Bite
- effects it applies: - Movement slow: Scrap Grenade: 20% / 40% (big), 4s | answers: Dispel Magic, ...
```
Structured (citations stripped):
```
Rat King 2 / Rat Swarm · range 50m, charges 1, cooldown 24s, charge delay 8s, duration 6s, radius 10m
  applies bullet resist shred on enemy 1% for 4s — per bite
  applies damage over time on enemy — attached rats, dash shakes one off
Rat King ult / Rule, Ratannia! · cooldown 180s, duration 10s, radius 20m
  blocks slow on ally — near banner
  applies knockup on enemy for 1.2s — banner slam
```

## 7. Hub graphs from the structured JSON

Feasible: entities are nodes, relations are typed edges with `q`, rules become one edge to an effect-class node,
and `query.matchup` already computes the matchup view. The five known problems:
1. One rule → 16 edges: **fixed** (one Dispel rule; `test_rules_stay_general` asserts it).
2. Radiant Daggers no effect: **fixed** (spirit damage amp on self 6%, 6 stacks, 30 s).
3. Cheat Death contradiction: **mostly fixed**. Exceptions are explicit and the −60% heal is a separate self
   relation, but `what_answers "healing reduction"` still lists Cheat Death as a class candidate without the
   self-penalty, and the scoping bug applies.
4. Upgrade tiers lost: **fixed** (`at_tier` on every ability relation).
5. 20 unmappable rows: **gone by construction**; most were prose errors, ~3 real modifier-only facts have no home.
Lost if the hub switches: wiki lists and "gets through" notes, unless added to structured.

## Recommendation: (c), split by kind of fact

Structured becomes the source of truth for **per-entity effect facts** (who applies what, to whom, at which tier,
magnitude, duration, condition). effects.md's tables, hero sheet section 4 and the hub graph are generated from it;
the hand tables go. Prose stays the source for **general rules and arithmetic** (stacking, damage, economy, macro,
channels), **wiki-tagged facts** and open questions. effects.md is where prose is weakest (~13% bad rows, ~80
gaps); structured is weakest exactly where prose is strong (formulas, wiki lists).

**Next patch under (c):** pull deadlock-data, run `build.py` (0.3 s): all values refresh; a renamed or removed field
raises a KeyError (loud, good). Then diff `english.json` desc keys and Upgrades between builds and hand-review
only changed or new abilities/items (a typical patch: 10–40 rows, an hour of agent time); new heroes need a full
kit entry (~10 rows). Prose rule pages change only when patch notes change a rule. Under the current prose-first
setup the same patch means hand-editing table magnitudes, and stale numbers fail silently.

## Fixes

Structured (`ontology/structured/`):
1. `query.py _covers` / `item_effects.py`, `ability_effects.py`: give Divine Barrier, Cheat Death, Smoke Bomb T3,
   Frozen Shelter T3, The Cube T3, Wretched Vapors T3, Kingside Knight T3 and debuff-resist rules
   `scope="negative effects"` (or let kind `debuff` cover crowd control). Add a test: Divine Barrier answers root.
2. Add a `wiki` tag and a per-rule `confirmed` list (the 44-row Dispel list; Divine Barrier purges ultimates).
3. Unstoppable: add the "suppress negative status effects" rule and slow immunity (`SlowImmune` in mask).
4. `query.ability/hero`: print upgrade deltas from the card (Radiant Daggers T3 +5%/stack, Binding Word T2
   +0.75 s, Afterburn T1 +16 DPS, Bloodscent T1/T3).
5. Missing effects: Light Eater on-hit spirit damage debuff; Naptime 30% damage resist while channeling; Siphon
   Bullets holder gain; Spirit Shielding 15% spirit resist; Rule, Ratannia! ally damage reduction; Royal
   Pestments deflect; Rat Swarm DoT magnitude; Fixation max stacks; Cheat Death self-penalty on its answer line.

Prose (`ontology/mechanics/`):
1. effects.md: delete dead rows (Bashdown, Chain Gang fire-rate, Concussive Combustion, Kingside Knight, Gutshot,
   Living Ink slows).
2. effects.md: move misfiled rows (Arctic Blast out of Stun; Call Bell to accuracy; Goo Ball, Armor Piercer,
   Tankbuster, Blasted, Grapple Arm T1 out of Resist shred; Bloodscent, Barrage out of damage-taken amp; Essence
   Theft out of DoT).
3. Remove false claims: Stake disarm, Entangling Bola root, Time Wall time stop on enemies, Soul Exchange T3 DoT,
   Life Drain silence, Frozen Shelter freeze; removal_and_immunity.md:158 Smoke Bomb invulnerable.
4. Or, better, regenerate effects.md from `relations.json` and keep only its notes and open questions by hand.
