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
