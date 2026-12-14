# 2026-12-13 tools side of the 154070738 coach-test gap report

Actions and outcomes only. Python 3.13, stdlib, `-X utf8`. Scratch scripts in the session scratchpad:
`gap_calls.py <outdir> [names]` re-runs the report's tool calls through `coach.tools.run_tool`, and
`scan_artefacts.py` runs the artefact scan. Their outputs were compared before and after the changes.

## Baseline (before any change)
- 57 tests OK; `deadlock_calc.py --selfcheck` failures 0.
- Reproduced:
  - Ground Strike: `ability_numbers` gave no damage.
  - `interaction` Spellbreaker vs Ground Strike only gave the debuff-resist line.
  - Lash and Shiv `what_answers` had no spirit resist.
  - Metal Skin: +58,489 EHP at the low end (fight_s 5).
  - Radiant Daggers uptime 273%.
  - Light Eater: casts 1 -> 2 (+111%) for Enchanter's Emblem at T3, with cooldown 10.0 -> 9.75.
  - `target_resist_pct` was silently ignored.
  - "Try --list-heroes" reached the model.
  - `--imbue "Mystic Expansion"` without a slot raised an internal ValueError.
  - Opinion section and the five-candidate calculator call were cut at 12,000 characters.
- 98 of the 124 abilities with calculator damage rows had no damage relation.

## Structured ontology (build.py, ability_effects.py, item_effects.py, query.py)
- Damage lines:
  - build.py adds one `applies effect:spirit_damage` row per ability damage field (`damage_line: true`, tag file).
  - The field selection is the calculator's: tech_damage, not %, not Duration/SpiritPower.
  - Tiers use upgrade_ops, and a Multiply op is recorded on its tier.
  - Other scale types (weapon_damage) are kept as scaling; boon scaling is kept as `per_boon`.
  - Fields already carried by a reviewed row (Siphon Life DPS, bleeds) are skipped.
- Health-share damage: % of current or missing health, typed from the card's display type.
  - Rows: Victor Jumpstart, Shiv Serrated Knives (full rage), Mina Nox Nostra, Silver Slam Fire x2, Silver (transformed) Go For The Throat, Mina Rake (reviewed).
- Executes (new effect `execute`, kind event):
  - Shiv Killing Blow, 18% (T3 26%). The failed-cast cooldown penalty is in the condition.
  - Venator Ira Domini, 8%, final blessed stake.
  - Solomon Develop Queen, 100 HP +5/boon (T2 250).
- Low-health conditions on damage lines:
  - Vindicta Assassinate bonus <50%.
  - Apollo Itani Lo Sahn +60% <50%.
  - Danny Close The Deal +55% <50%.
  - Vyper Lethal Venom min/max by health.
- Spellbreaker's proc relation carries `threshold` 175.
- query.py:
  - `_hero_facts` excludes damage lines by default, so `answers_for_hero_rows` (used by match_facts and coach_live) is unchanged.
  - `answers_for_hero` repeats a debuff-answer block once ("same answers as"), then adds `damage_section`: the kit's damage by type, plus ranked answers per type:
    - immunity
    - resist (top 6 by size, the rest named on one "left out" line)
    - damage-cut procs, with the Spirit Power at which each listed hit clears Spellbreaker's 175
    - Cheat Death
    - enemy-side damage cuts
    - barriers once, for any type
    - "not an answer: Metal Skin/Plated Armor bullets only [wiki]"
  - New public helpers: `damage_answer_rows`, `damage_answer_lines`, `damage_section`.
  - `_counters` now also yields barrier, invulnerability and enemy-side damage cuts. Outgoing penalties (Cursed Relic, Golden Goose Egg) are excluded by their Outgoing* field.
  - `interaction`:
    - Damage lines show resist and proc answers, with the threshold note.
    - Several damage lines with the same answers are merged.
    - A type mismatch prints "Unknown interaction ... Inferred from damage types: no effect". This covers Metal Skin vs Ground Strike, Bullet Resilience vs Killing Blow, and Metal Skin vs Tankbuster (the competency question still passes).
    - An execute says resist does not answer it.
  - `ability_numbers`:
    - New kwargs `target_spirit_resist_pct` / `target_bullet_resist_pct`, which give a "vs this target" step on damage lines (list sources multiply [wiki]).
    - Uptime is capped at 100%; a duration longer than the cooldown is stated in words (`raw_ratio` kept).
    - Tier steps show their delta ("T1 upgrade +2 = 3", "x2.2").
    - Instant "duration" lines on hits are hidden.
    - Damage lines are named by their card label.
  - Signatures are unchanged apart from the new keyword arguments, which have defaults.
- test_interactions:
  - `test_numbers_agree_with_calculator` now also asserts that every calculator damage field is a relation (0 uncovered).
  - `test_rows_api` counts heads before the damage section.
- Rebuild: 2,115 relations now; deterministic (test_build_out_is_deterministic passes).

## Calculator (calc/deadlock_calc.py, calc/item_models.py)
- Casts and procs:
  - `IM.fight_count` averages the count over fight lengths spread from 0.5x to 1.5x fight_s.
  - Light Eater's Enchanter's Emblem gain went from +111% to +7.4% ("casts 2.0 -> 2.0, +1.7%").
  - The Mystic Shot tooltip check uses the same average (1.7 procs in 10 s): OK.
- Immunity:
  - Taken out of the EHP multiplier and reported as seconds: metric rows "seconds immune to bullets / to all damage in a fight".
  - The report and compare print words: "immune to bullets 5.0 of 10 s" or "for the whole 5 s fight".
  - 58,489 is gone.
- New assumption `ability_hit_rate` (1, 0.5..1):
  - It multiplies ability fight damage.
  - It is printed next to each ability fight number ("x 1 landing on this one target ... other targets not counted").
  - It is added to the compare low..high whenever an item changes ability fight damage.
- `--damage-mix bullet=..,spirit=..,melee=..,other=..` (compute kwarg `damage_mix`):
  - Gives EHP vs the mix and the same in a fight: 1/sum(share/EHP). Melee uses bullet resist [wiki].
  - The "other" share is left out and said so.
- `--tiers` not given: "note: ABILITY TIERS NOT GIVEN: assumed 0,0,0,0".
- Imbue:
  - `Item:slot` or `Item:Ability name` (`parse_imbue`).
  - An owned imbue item without a target gets "note: IMBUE TARGET NOT GIVEN ... ASSUMED ability 1 (Light Eater)".
  - A bad target lists the abilities.
- The report head prints the level: "souls 18,500 -> level 24, 23 boons".
- Compare output:
  - Per-ability rows are grouped onto one line per ability.
  - The table is narrower.
  - Casts are shown with one decimal.
  - Five candidates: 12,065 (cut) -> 10,210 chars.
- Error texts list what is accepted (assumption names, tier format, damage-mix keys).
- Selfcheck: failures 0; structured cross-check 360 states, 1,686 fields, 0 differ; 145/145 damage lines agree.

## coach/tools.py
- Unknown argument keys are refused with the accepted list.
- Aliases are mapped and said so:
  - `target_resist_pct` -> `target_debuff_resist_pct`
  - `spirit` -> `spirit_power`
  - `tiers` -> `ability_tiers`
- A cut result names how much was cut and how to get the rest, per tool.
- calculator:
  - `level`.
  - `damage_mix` (object, bullet/spirit/melee/other).
  - Documented `souls` (net worth minus the 600 start, as the record side emits it).
  - Imbue as "Mystic Expansion:3" or by ability name.
  - Calculator CLI errors are rewritten: "Try --list-heroes" becomes the hero list.
  - The long footers are dropped from the compare view.
- ability_numbers: `target_spirit_resist_pct`, `target_bullet_resist_pct`.
- lookup:
  - Resolves a hero's gun by its display name (hero-data Weapon.NameKey -> english.json): "Busted Flush is Shiv's gun", with base gun numbers.
  - One clean error message.
- opinion:
  - Internal source ids are stripped ([yt-..], [rd-.. c:..], multi-hyphen guide ids).
  - The page header's note on tag formats is dropped.
  - A section over 9,000 characters comes back in short form: each principle plus its "Who says it" counts; names and reasons via `find`. The 'Ahead in souls' section went from 12,065 (cut) to 8,193.
- KIND texts were updated for damage answers, damage lines and source counts.
- eval/test_coach_tools.py has a new `test_gap_report_calls`.

## Hero sheets and effects page
- build_hero_sheets.py label line: "**Label: gun** (base kit with no items, not what this hero deals in a match: ...)". It sits inside the parentheses that live/coach_live.py copies.
- Regenerated ontology/heroes/*.md and ontology/mechanics/effects.md. The pages also list the new damage lines.

## Artefact scan (every hero x every item at 17 boons, tiers 1,1,1,1; every ability and item in query at T0/T3)
- Duration longer than cooldown (was printed as uptime >100%, now 100% with words):
  - Radiant Daggers 30/11
  - Mo & Krill Scorn
  - Mirage Djinn's Mark
  - Wraith Card Trick (0.6 s charge time)
  - Lady Geist Malice
  - Shiv Slice and Dice shred
  - Baba Threadsap, Apollo Riposte, Billy Rising Ram, Warden Flask
  - Items whose "cooldown" is a proc gate: Escalating Exposure 0.7 s, Siphon Bullets 1.2 s, Healing Tempo 1 s, Spirit Rend 2 s, Spirit Snatch, Crushing Fists, Radiant Regeneration
- EHP in a fight > 4x max health or infinite: 0 after the change.
- Metric more than doubling from one item of 3,200 or less:
  - Mostly Spirit Power / regen from a near-empty build (real).
  - Rapid Recharge: casts 1 -> 3 on 1-charge abilities with the charge marker, e.g. Holliday Bounce Pad (file-consistent: +2 charges; rides on ability_hit_rate).
  - Spirit Snatch +44 SP (steal 20 counted for the whole fight: up = min(1, n x 10 s / T)).
  - Tesla Bullets on Abrams gun DPS +120% (proc counted per pellet hit, capped at 1 per 0.2 s).
  - Headhunter on Baba +110%.
  - Victor Aura of Suffering doubles with any SP item (small base, real coefficient).
  - Not changed: modelling choices to review, listed in the report.

## Round 2 (after data/reviews/154070738_context_gaps_test2.md and 153174882_context_gaps_test2.md)

Before/after: the failing calls re-run through `coach.tools.run_tool` against the committed tree (ac83caa, a
`git archive` copy with `data/` linked in) and the working tree, by a scratch script (gap_calls2.py, 13 calls).

1. **Distance conditions.** Scanned ability-data and item-data for range / radius / distance fields of hero abilities
   and shop items (regex over field names; 50 hits, read by hand). Kept the ones that gate an effect, dropped
   geometry (ground-aura spacing, sub-metre hit shapes, 999 "no limit", cast range). `build.py`:
   `CONDITION_RANGES` (field -> label, words of a row condition it belongs to), `range_conditions()` (base value,
   tiers through `upgrade_ops`: Medicinal Specter T3 9 m, Spectral Assistant T2 25 m). Stored on the entity
   (`ranges`, with source) and appended to each of its rows whose condition names it, unless the condition already
   says the distance ("within 15m"). Reveal radii only on things that grant invisibility (Bloodscent's
   SpottedRadius 15 has no stated meaning: left out). Found on 33 entities; rows changed: Bloodscent x4 (20 m),
   Chain Gang x3 (45 m / 0.5 s out of sight), Eternal Night x2 (40 m), Rend, Quantum Entanglement (13 m), Flame Dash
   (4.5 m), Djinn's Mark (40 m), Rallying Charge (250 m to max), Binding Word x2 (20 m escape), Shadow Weave x3,
   Stalker x3 (25 m debuff). Cards (`_compact_card`, `_card`) print a `distances` line with citation.
   The hero sheet already listed "Isolation Range 20 m" under Numbers; the compact card and lookup did not.
2. **Conditional resist.** `compute()` collects resist lines counted as a share (text "x 0.80", or resting on an
   assumption): `R["conditional_resist"]`, printed as "conditional: Spirit Shielding spirit resist 15% counted as
   12.0 points = ... [fight_s, triggers]" in the report, in both compare forms ("now, ..."), and per candidate.
   Found: Spirit Shielding, Weapon Shielding (x0.80), Bullet / Spirit Resilience (x0.30 below 50%), Colossus
   (x0.70), Ethereal Shift (x0.50), Fury Trance (x0.65), Warp Stone (x0.60), Escalating Resilience (stacks), Scourge,
   Spirit Snatch (assumption-based). Percent rows in compare now change in points, not "+73.3%".
3. **Heals from actives.** A "heal" contribution from an item whose Activation is not Passive goes to
   `R["fight_heal_active"]` (new row "heal from actives in a fight, if pressed"), not into EHP in a fight. Items:
   Dispel Magic 250, Healing Nova, Rescue Beam, Restorative Locket. Passive heals (Lifestrike, Headhunter...) stay in.
4. **Melee.** `MeleeResistPercent` moved from "no number" to a channel `melee_resist` (Point Blank 30, Juggernaut
   25, Torment Pulse 22, Close Quarters 20, Rebuttal 18). Melee EHP = health / ((1 - bullet)(1 - melee))
   [damage_and_stacking.md, wiki]; several melee sources stack like resists [inferred]. The damage mix uses it.
   Rebuttal against a 39% melee mix: before +85 EHP-mix, after +311 (melee EHP +736).
5. **Builds.** `ability_numbers` takes `holder_items`, `holder_souls` / `holder_level`, `holder_hero`, `holder_imbue`:
   Spirit Power (per ability, with imbues), duration, cooldown reduction and range from `deadlock_calc.compute`;
   prints the build and the values used; an imbue item without target is named "NOT COUNTED on this ability".
   `what_answers` (hero) takes `ability_tiers`, `hero_items`, `hero_souls` / `hero_level`, `spirit_power`: hits and
   the Spellbreaker threshold come from `ability_numbers` at that build (one routine), with a line saying how SP
   and tiers were found.
6. **Length.** Compact defaults with `detail` for the long form: calculator compare (`--compact`, one row per
   candidate, "also" = top three other changes, assumptions once), `what_answers` hero (one line per effect,
   answers grouped by verb with how known, top 4 resist per damage type), `interaction` (effects with the same
   answers merged, no citations, a by-rule line dropped where a stronger line of the same item and verb exists,
   wiki pre-lines dropped when a block repeats them). `hero_items` adds each item's effects on you with item answers.
7. **Opinion ids.** The leaks were thread and comment ids outside the bracket pattern ("rd-1yfzvob)", "rd-1yemlsy
   commenter", "[reddit-vs-celeste c:pcdck77]", "Reddit user [c:...] (all rd-...)") plus the header note of the
   mid/late pages (different wording). Fixed in `_strip_ids`; all 70 sections of the 10 pages scanned: no
   `rd-`, `yt-`, `c:<id>`, `reddit-` left. Every handle-like name printed is in playbook/sources*.md as a video
   or guide creator; no Reddit username found in the playbook pages.
Sizes, before -> after (chars): calculator 6 candidates 8,970 -> 3,946; 5 candidates 8,099 -> 4,133 and 8,868 ->
4,351; what_answers Bebop 8,766 -> 6,390; Shiv 6,212 -> 5,370; interaction Unstoppable/Death Slam 3,565 -> 1,505;
Metal Skin/Fixation 1,548 -> 1,144.
Checks: unittest (4 modules, 65 tests): all pass except eval.test_match_facts.test_deaths_in_context, which tests
the record side's wording mid-edit (not touched). Selfcheck failures 0, structured cross-check 0 differ, 145/145
damage lines. Rebuild deterministic. Both dry runs exit 0. Effects page and hero sheets regenerated (7 sheets
changed: distance conditions).

## Round 3: calculator vs match records (measured tech_power, weapon_power, max_health)

Actions and outcomes.
- Read data_tools/match_facts.py (read only) for the record's inventory, tier, imbue and pickup rules; reused
  them in a new script, `calc/record_check.py` (inputs per player-sample from the record, calculator run, cause
  for every mismatch; `--all`, `--hero`, `--rows`, `--causes`, `--legacy`, `--no-pickups`, `--set NAME=VALUE`;
  prints "nothing to check" and exits 0 without local records).
- Field meanings from simple builds: Restorative Shot alone reads weapon_power 15 = 9 investment + 6 item;
  Close Quarters alone 9 (its +20% within 15 m not counted); Battle Vest +22 present whenever the hero is above
  65% HP. So: stat panel at the instant, floored; pickups included; imbues excluded; own-state conditionals in
  when on, target/distance conditionals out. Haze's Extended Magazine bought 3:01 shows its 8% in the 3:00
  sample but not its 800-soul investment step: investment steps can lag a purchase (up to ~50 s seen).
- First comparison (fight averages, no pickups): exact 133 / 86 / 126 of 324 (SP / weapon / HP).
- Added to the calculator: `pickups` input (compute kwarg, `--pickups`, tools `pickups` / `holder_pickups`),
  `R["panel"]` (stat-panel view), report line "stat panel ...". Settled rules filtered out of R["rules"].
- Tested settings with `--set`: INVESTMENT_INTERPOLATE step 260/199/251 vs 218/176/215; VITALITY_BASE with_boons
  251 vs 45 (HP); SPIRIT_PERCENT_APPLIES_TO total 8 vs 0 of 13; COUNT_HIDDEN_STATS False 251 vs 211 (HP);
  weapon_power = sum 144 vs product 79 of 250. Settings comments and calc/README.md updated; WEAPON_DAMAGE_STACKING
  and INVESTMENT_INTERPOLATE removed from UNSETTLED; COUNT_HIDDEN_STATS narrowed to resist/CDR lines.
- Classifier fixes found on the way: own-state SP bonuses scale with Spirit Power % (Graves +16.8 = 15 x 1.12);
  shares printed to 2 decimals need 1% slack (Cultist Sacrifice 160/270).
- Hero kits with stat keys found in ability-data.json (Paige Plot Armor, Vindicta Assassinate per kill, Drifter
  Bloodscent per isolation kill, Pocket Flying Cloak, Rat King Royal Pestments, Rem Tag Along): a cause bucket.
- Bebop 153174882 20:00: 79 = level 22 + pickups 2 + Healbane 7 + Improved Spirit 18 + Enchanter's Emblem 15 +
  Spirit investment 15 (2,400-soul step; the 8,800 step's +37 not yet applied after three buys at 19:35-19:41
  while dead). Surge of Power's +28 is absent from tech_power at every sample. ability_numbers now prints SP as
  stat panel + conditional average + imbue.
- After: exact 260 / 199 / 251; unexplained 12 / 12 / 14 (plus 9 / 1 / 10 at samples where the hero was dead).
- Tests: eval/test_coach_tools.py RecordCheckTests (skip without records) and a pickups/imbue tool test.
- Checks: unittest 4 modules 72 tests OK; selfcheck failures 0, structured cross-check 0 differ; both dry runs
  exit 0. ontology/structured untouched (no rebuild or page regeneration needed).

## Round 4 (test-3 gap reports: data/reviews/154070738_context_gaps_test3.md, 153174882_context_gaps_test3.md)

Re-ran the 12 complained-about calls through `coach/tools.py` run_tool (script and before/after outputs in the
session scratchpad, not kept). Sizes before -> after: calculator vs Shiv 4,657 -> 5,570 (shred and immunity lines
added); what_answers Shiv 5,696 -> 3,088, Lash 6,713 -> 4,105, Haze (build) 6,870 -> 4,431; opinion 'spirit'
10,397 -> 4,516, 'unspent souls' 6,925 -> 5,844, 'dying to one hero' 5,325 -> 4,098; interaction Unstoppable vs
Death Slam 1,505 -> 1,739 (damage line added); `target` / `target_spirit_resist` argument errors -> read as
`source` / `target_spirit_resist_pct` and said.

1. Enemy shred on the holder: `compute(..., enemy_shred={"bullet": [..], "spirit": [..]})` applies it to the
   holder's resists with `resist_vs_shred` (subtract_stacked, the settled wiki rule); `R["bullet_resist_own"]`,
   `R["spirit_resist_own"]`, `R["enemy_shred"]` kept. `shred_of()` reads an enemy build's item shred (fight
   averages). CLI `--attacker-items`, `--enemy-shred`; target items used as the attacker's when neither is given
   (said loudly); none given -> "NONE ASSUMED" line. Tool args `attacker_items`, `enemy_shred`. Shiv case:
   Celeste spirit resist 12.0% -> 4.0% (Mystic Vulnerability 8%); Spirit Resilience spirit EHP +57% -> +50%.
2. Immunity candidates: compact compare row tagged "[IMMUNITY: not ranked on EHP]" with the seconds in words and
   a ranking line at the end; owned immunity printed on the "now" line.
3. what_answers by hero: compact damage part now `damage_section_short` (hits, threshold procs at the build,
   top 3 answers by name, pointer to the ranked list); no generic bullet list, no barrier list, no "left out".
   New `damage_type_text(kind)` behind what_answers effect 'spirit damage' / 'bullet damage' / 'melee damage':
   shop answers only, ranked, shred-carrying items marked ("also shreds enemies' spirit resist").
4. Escalating Exposure: the files carry both: `TechArmorDamageReduction -8` (label "Spirit Resist On Spirit
   Damage", the shred inherited from Mystic Vulnerability) and `MagicIncreasePerStack 4.5` x 12 stacks (spirit
   amp on the holder's damage) plus the holder's own `TechResist 17`. structured/ already has both rows
   (spirit resist shred 8, damage amp 4.5/stack) and the calculator both channels. The tester was half right:
   the record side's item-debuff section shows it under shred only. Scan of every shred/amp row against its stat
   key and tooltip: no confusion found; Warden's Binding Word key is `BulletArmorReduction` but the T1 text says
   "+20% more Bullet Damage" from Warden: filed as an outgoing amp per the text (correct).
5. opinion: section matching scored (exact > whole word / prefix > substring), one section returned, other
   matches listed by heading; short form above 4,500 characters; every principle's 'Who says it' keeps its
   counts and the named creators by name (Reddit as a count); the page's long header replaced by a one-line
   legend (full header only on the contents call); KIND line shortened. Source-tag regex now drops any bracket
   holding only ids, 2-part slugs included ([farm-danscara], [counter-video], [ashires-macro, yt-...]); test
   scans all 10 pages after stripping.
6. interaction: a source's damage line with no answer from the tool is listed with "X has no resist, immunity
   or damage cut against this spirit damage in the files". Compact compare: equal EHP columns printed once with
   why; melee column note says bullet resist also reduces melee. Aliases per tool (interaction target/ability ->
   source, item/counter -> answer; calculator target -> target_hero; what_answers items/tiers/souls; opinion
   heading/query) and a generic missing/extra `_pct` mapping; the result says how each argument was read.
7. Hero sheets: "Light Eater: Damage 21.0" now shows "(= 15 + 0.34 x SP, at the mid-game point's Spirit
   Power)" (build_hero_sheets.py; 15 sheets regenerated). ability_numbers holder text: a record sample can read
   lower than the stat panel after a purchase in the last ~60 s (investment lag) or when later items are counted.
- Tests: eval/test_coach_tools.py test_gap_report_calls_round4; two older assertions updated (legend, 'left out').
- Checks: unittest 4 modules 75 tests OK; selfcheck failures 0, structured cross-check 0 differ; record_check
  unchanged (exact 260/199/251, unexplained 12/12/14); both dry runs exit 0. ontology/structured JSON untouched
  (query.py only), so no rebuild or effects-page regeneration.

## Round 5 (2026-12-14): the live buy moment (data/buy_tests/m1_gaps.md, m2_gaps.md)

Before/after of the complained-about calls: scratchpad script `r5/calls.py` run on a `git archive HEAD` copy
(before) and the working tree (after).

- **Sheet vs tool, Radiant Daggers T1 charges.** Game file: base AbilityCharges 1, T1 entry `AbilityCharges: 2`.
  Upgrade entries add (Dynamo Kinetic Pulse text "+1 Charge" on entry 1; Shiv Serrated Knives "+2 Charges" on
  entry 2), so T1 = 3: ability_numbers was right, the sheet (which printed the entry as the value) was wrong.
  `build_hero_sheets.py` upgrade lines now print the signed delta and the running total ("AbilityCharges +2 -> 3");
  45 sheets regenerated. New test `SheetToolAgreementTests`: every sheet base cooldown/charges and every tier
  total against `ability_numbers` (absolute values: the sheet keeps a shred's sign; game value -1 = the tool's
  "no limit"). 500+ numbers checked, 0 disagree.
- **Tiers and unlocks.** Calculator: tier -1 / `L` in `--tiers` or `--locked 4` = not unlocked (no damage, no
  casts, no item proc on it; header prints "locked"; "NOT UNLOCKED: <name>" note). Not given: one line saying
  0,0,0,0 with all four unlocked. Tool: `ability_tiers` takes -1 or null, `locked_abilities` [slots].
  ability_numbers: `locked`, and "Tier not given: 0 assumed" whenever tier is missing. Enemy thresholds in
  what_answers: when tiers are not given, the T3 result follows each T0 threshold line.
- **Which ability clears an item's hit threshold.** Mystic Burst / Tankbuster lines now say "cleared by: X n; not:
  Y m" from the build's unlocked abilities; shown in compact and brief rows.
- **Brief mode.** `brief: true` with candidates: one line per candidate (pay, the top gain and a second, IF
  assumptions with the low-end gain, spending-step share, not valued, unsettled rules, build-from note, threshold).
  Five candidates: 1,296 chars (m2 call), 1,755 with the rounded-souls note. Compact stays the default.
- **Misleading columns** (compact, brief and long): rows-are-alternatives line; spending step split via a new
  `compute(..., invest_spent=)` (investment bonus held at the baseline's spending) -> "of which +N from the
  spending step"; CONDITIONAL GAIN line with the assumption values and the gain at their low ends (Suppressor
  debuff_uptime, Spirit Shielding triggers, Reactive Barrier cc_taken); unsettled rule on the row; lifesteal,
  regen and debuff resist changes listed as not valued.
- **what_answers budget / owned_items.** Items named as answers grouped by price you pay (owned components
  subtracted), affordable first, the rest one line; plus the affordable resist/barrier answers for the damage
  kinds the kit deals. Drifter at 2,317 souls: Healbane plus five spirit and five bullet resist items at 1,600.
- **lookup item + owned_items.** Builds from (direct, then chain), builds into, what you pay now and for each
  upgrade after it. Rapid Recharge with Extra Charge owned: pay 2,400.
- **Upgrades pay the difference, [inferred] -> [record].** `calc/record_check.py --all --upgrades`: per stats
  sample, souls paid so far under each rule vs net worth. Difference: 0 of 324 samples overspend (smallest margin
  85). List price: 59 of 324 overspend (by up to 3,486). Sales: half back, full back within 15 s. First pass had
  2 overspends under "difference", both buy-and-sell-within-seconds (Dispel Magic 18:45 -> 18:47), fixed by the
  15 s full refund. Retagged in ontology/mechanics/economy_and_slots.md and formulas.md (prose pages: the rule is
  not in the structured files) and the calculator comment.
- **Other.** Shred figure without attacker items is the whole shred (target items no longer added: before
  "spirit 8% + 10%", after "10%"). Decay damage line: "damage type not stated ... which resist reduces it is
  unknown". Rounded souls (a multiple of 1,000) get a note with the boon range that fits.
- Checks: 4 unittest modules 78 OK; selfcheck failures 0, structured cross-check 0 differ; record_check unchanged
  (unexplained 12 / 12 / 14); both review dry runs and the live dry run exit 0; build.py rebuild leaves the
  structured JSON unchanged; hero sheets regenerate identically.

## Round 6 (2026-12-14): match 3 (Venator, data/buy_tests/match3/gaps.md)

- Scan of every scale entry in ability-cards.json (45 heroes). Non-spirit, non-timer types: weapon_damage_increase
  and weapon_damage (Venator grenade / Gutshot / Ira Domini, Deadman Danny Chimera and Jettison Fuel, Rat King
  Scrap Grenade and Rule Ratannia, Haze Fixation T3), weapon_power (Paradox Kinetic Carbine), melee / heavy_melee
  (Bebop, Drifter, Calico, Viscous, Billy, Silver, Silver transformed, Yamato), healing (19 lifesteal / heal-%
  lines), power_increase (per boon). ability-data only: damage, parry_cd.
- calc/deadlock_calc.py: weapon-scaled lines = base + k x bonus weapon damage % (items + Weapon investment,
  conditional items averaged), rule WEAPON_SCALED_ABILITY; melee-scaled = base + k x light/heavy melee, rule
  MELEE_SCALED_ABILITY. Damage rows carry dtype (spirit / bullet / melee / pure); bullet and melee rows use the
  target's bullet resist; gun buffs typed as bullet damage (Lash Grapple, Haze Bullet Dance, Grey Talon Rain
  of Arrows) are not hits. weapon_power and healing: "NOT MODELLED ... this number is without it" on the row.
- ontology/structured/build.py: damage rows for every damage card type, with other_scaling per tier; ability
  entities carry `behaviour` (channel bits and ability-data channel time). Rebuild: 487 entities, 2138
  relations; second rebuild identical.
- query.ability_numbers: new kwargs weapon_pct, light_melee, heavy_melee, boons (backwards compatible); tools fill
  them from a holder build. Test: calculator and query agree on every weapon/melee-scaled line, every tier.
- Undervaluation at a mid build (10,100 souls, tiers 2,2,2,2, 4 generic items), ability damage per fight
  before -> after: Silver transformed 122 -> 629 (fight total +37%), Rat King 18 -> 391 (+34%), Venator 483 ->
  734 (+15%), Viscous 382 -> 568 (+13%), Holliday 367 -> 502 (+10%), Deadman Danny 609 -> 726 (+8%), Calico
  +6%, Yamato +5%, Bebop +4%. Hero sheet labels: Calico, Venator, Viscous gun -> hybrid.
- Spellbreaker: valued on the target's own spirit hits (calculator at its souls, items, tiers) when target_hero
  is given; target_tiers added (not given: T0 assumed and the T3 hits shown). No target: "enemy_spirit_hit
  DEFAULT". Silencer: debuff counted from when the bullet build-up fills, once per fight (10 s immunity).
- Low end: the gain at both ends of the assumption ranges, the worse one, never above the headline (Colossus'
  low end used fight_s=5, where its active covers more). Test over every shop item.
- Slots: free_slots and sell (calculator CLI --free-slots / --sell, tool args). Upgrades: "takes its
  component's slot"; new items with 0 free: "NO FREE SLOT", and with sell: the headline net of the sale.
- what_answers: one CHANNEL line per channelled ability (>= 2 s or unknown length): channel time at the tier,
  line of sight from the tooltip, Cursed Relic [text], stun items [inferred], Silence Wave does not [text].
  Shop form header shortened (Seven, 4.7k -> 4.2k chars with the new line).
- Hero sheets: SpiritScaling line split (gun stats vs resists); health line says level 1 base, per boon and at
  30 boons with ranks (Venator: 10th base, 19th per boon, 17th at 30 boons).
- calc/MODEL_NOTES.md regenerated (--item-notes); calc/README.md weapon-scaling paragraph updated.
- Checks: 4 unittest modules 85 OK; selfcheck failures 0, cross-check 0 differ; record_check identical to HEAD
  (unexplained 22 / 12 / 22 over the 4 records now present); both review dry runs and the live dry run exit 0.

## Round 7 (2026-12-14): data/buy_tests/match3_round3/gaps.md, tool sections
Re-ran the coach's calls at HEAD 4d1bc14 (scratch archive), then after each fix.
1. Items valued for what they deny. compute() takes optional `debuff_full` (the debuff held on the target);
   Ctx.held(). New in deadlock_calc.py: enemy_kit (parse_enemy_hits returns "kit"), cut_words, deny_words,
   CC_DENY, ENEMY_CUT. Brief and compact rows now carry "DEBUFF ON <target>: ... your EHP vs <the damage it
   cuts> +X while it is on him (item stats included); +Y at the model's uptime xU" and "DENIES <cc> N s on
   <target>: his abilities <name dmg> ...; gets through: ...". Spirit Power cuts (TechPowerReduction) print the
   target's hits before -> after. "crowd control" is dropped from "not valued" when a DENIES line exists.
   The calculator's own split of the target's damage by type is not printed (it read gun-heavy for a spirit
   Seven: the ult is averaged over its cooldown). Items affected (scan, Seven as target): Crushing Fists,
   Cursed Relic, Disarming Hex, Focus Lens, Hunter's Aura, Inhibitor, Juggernaut, Knockdown, Lightning Scroll,
   Phantom Strike, Rusted Barrel, Silence Wave, Silencer, Spirit Sap, Spirit Snatch, Suppressor.
   Damage-amp debuffs (shred, Escalating Exposure) were already in fight damage with debuff_uptime: no change.
2. query.interaction: `_cc_vs_source_lines` for an item with silence / stun / disarm / interrupt on an
   ability. Silencer and Cursed Relic silence vs Storm Cloud: "NOT ESTABLISHED: whether a silence interrupts an
   ability already channelling"; Silence Wave: "does not interrupt" [text]; Cursed Relic: interrupts [text];
   stuns: likely, [inferred]. Added the general question to open question 2 of
   ontology/mechanics/channels_and_interrupts.md.
3. Melee: R["melee_fight_damage"] = melee_hits heavy melees x heavy melee x the target's bullet factor, in
   fight_damage and the report; melee_hits joins the IF tag when it moves a row. Melee Charge (Venator, 5,800
   souls): before "bullet EHP +107 (+6%)", after "fight damage +112 (+7%) [IF ability_hit_rate=1, melee_hits=1;
   worst end +45]".
4. Wording "+k damage per 1% bonus weapon damage, at W%" (calc report, query ability_numbers steps, NOT INCLUDED
   step, hero sheets). Melee: "k per point of heavy melee damage, at M". 3 hero sheets changed.
5. what_answers at the shop: THREAT block (ability damage, Spellbreaker line), CHANNEL lines, damage answers,
   then answers to effects, then "Minor (<slow>): ..." one line. Movement slows only.
6. Sale rows: the second number is now labelled "WITHOUT THE SALE (as if a slot were free)". Long form with
   three or more candidates: 5 rows + 2 ability lines per candidate, then a count; the tool splits detail calls
   over 2 candidates (long form for the first 2, brief rows for the rest, said at the top). 9.6k -> 6.9k.
7. lookup: "same family: X also builds from <component>: buying one consumes it" [file]. Compare rows (brief
   and compact): "SHARES your <component> with <other>: buy one and the other costs its full list price".
8. Point Blank: the IF tag was dropped because the first shown number (melee EHP) was flat. gain_brief now
   shows fight damage when it moves >= 4% and tags the first shown number that rests on the assumptions. The
   worst-end tag names only the assumptions that move that number (Colossus no longer prints melee_hits=3).
- Tests: CalculatorRound7Tests (6). Brief-size bound 1,600 -> 1,800 (debuff line and fight damage added).
- Checks: 4 unittest modules 91 OK; selfcheck failures 0, cross-check 0 differ; record_check identical
  (exact 369 / 310 / 354, unexplained 22 / 12 / 22); build.py output unchanged; MODEL_NOTES unchanged; effects
  page regenerated; both review dry runs and the live dry run exit 0.
