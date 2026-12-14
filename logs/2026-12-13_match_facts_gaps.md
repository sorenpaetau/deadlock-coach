# Match facts: closing the record-side gaps from the 154070738 coach test (2026-12-13)

Job: make `data_tools/match_facts.py` carry the numbers the coach test had to dig out of the raw record
(`data/reviews/154070738_context_gaps.md`), and put the fact page behind the opinion block's numbers into the
review request (`coach/review.py`). Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe -I -X utf8`.
Scratch outputs: `data/scratch_facts/` (gitignored). Scratch scripts: session scratchpad (not kept).

## Actions and outcomes

1. Baseline: `match_facts.py data/matches/154070738.json --hero Celeste` = 28,860 chars; 153174882 Celeste 28,103;
   152801168 Shiv 24,075. Review request for 154070738 (`data/reviews/154070738_celeste_request.json`): system
   94,758 chars, hero sheets 38,172, facts 29,009, tools 8,984; whole body 173,229.
2. Read the API's own field notes in `data/matches/openapi.json` ("Reading the data"). Found there:
   `stat_type` 7 is `mitigated_by_source` (dealer = defender, target = attacker), 2 is `heal_prevented`,
   5 regen, 1 healing; `match_paths` are per-second positions with a `health` series; death times line up with a
   health drop about one sample later.
3. Objective lanes: in 3 local matches, mean lane-phase x (120-420 s, `match_paths`) of players by `assigned_lane`
   is about -7,200 (lane 1), 0 (lane 4), +7,000 (lane 6) world units, the same for both teams. At each Walker's
   destruction the attacking heroes stood at the same x side for every Walker read (team_objective_id 5 = west,
   7 = middle, 8 = east; 10 of 11 clear, 1 ambiguous), and Guardians 1/3/4 likewise. So objective lane 1/3/4 =
   assigned lane 1/4/6, both teams. Script: scratchpad `lanes2.py`.
4. Net worth vs held items: net worth minus the full shop cost of items held (components consumed by owned
   upgrades) was >= 0 at all 324 player-samples of 3 matches (min 77, median 1,741). Used as the unspent-souls
   estimate at sample times.
5. Level vs souls: the record's `stats[].level` equals the soul-unlock thresholds applied to net worth - 600 at
   311 of 324 samples (net worth alone: 146; net worth + souls lost on death - 600: 264). The calculator counts
   boons from `souls` with no 600 offset (`calc/deadlock_calc.py boons_from_souls`), so the build snapshots pass
   souls = net worth - 600.
6. Damage matrix: per dealer, specific sources sum to the group sources (11 of 12 dealers exact in 154070738,
   one 1.3% off), so the bullet / melee / ability / item split is taken from specific sources by class-name prefix.
7. First split of damage by source class name gave 15% bullet for Celeste 30:00-33:00; the raw `Bullet` group gives
   38-40%. The groups follow damage type (Haze's Fixation stacks and Bullet Dance sit under `Bullet`), the specific
   names follow the source. Facts now show both: type from groups, source from class names. The coach test's 54%
   bullet for 21:00-24:00 is reproduced.
8. `stat_type` 2: per-dealer sums of heal_prevented on the focus equal `stats[-1].heal_lost`, and the focus's own
   sums equal `heal_prevented`, for 5 of 5 players run (Celeste x2, Shiv, Lash, Drifter).
9. `match_paths` alignment: Celeste's own path at second t (shift 0) is 1.3 m from `death_pos` of her 13:12 death,
   health drops to 0 one sample later, as the API notes say. Shiv 152801168 death at 14:45: enemies within 30 m
   recomputed independently (Holliday 16, Paradox 17, Abrams 18 m) = facts.
10. match_facts.py rewritten in place (flags unchanged). New sections: team net worth + rank + lead changes;
    unspent souls (method, per sample, stretches of 3+ min without a buy); deaths in context (time dead, other deaths
    within 20 s, position and nearest allies/enemies, objectives that fell while dead, souls lost per interval,
    unspent est., lethal damage); build at mm:ss as calculator JSON (deaths + every 10 min + end, killer as target);
    damage by type and source per enemy and per phase, with what defences prevented (`stat_type` 7); heal prevented;
    defensive items vs damage of their type; enemies' measured damage split and held value by slot; objective lanes
    mapped. Cut: the counter-item table now lists only effects from enemy-bought items (ability effects are on the
    enemy cards) with the generic answer set printed once; dropped "killer's buys in the prior 3 min" and "focus
    last buy before" from deaths (the build lines carry both builds).
11. All 26 calculator JSON blobs in the 154070738 Celeste facts run through `coach/tools.py run_tool('calculator')`
    with no error.
12. coach/review.py: macro.md sections (objective rewards, unsecured souls, Rift, Mid Boss, respawn / bounty /
    comeback; 10,158 chars) appended inside <rules_and_numbers>; hero cards' "damage profile" relabelled
    "base-kit damage profile (no items; ...)" (6 replacements, +438 chars). review_prompt.md: match_record sentence
    and the system-block row updated.
13. Tests: new `eval/test_match_facts.py` (6 tests, skip without the record); `python -m unittest
    eval.test_match_facts eval.test_coach_tools` = 15 OK.

## Sizes
| | before | after |
|---|---|---|
| facts 154070738 Celeste | 28,860 | 43,816 |
| facts 153174882 Celeste | 28,103 | 41,209 |
| facts 152801168 Shiv | 24,075 | 32,775 |
| request system block (154070738) | 94,758 | 105,039 |
| request hero sheets | 38,172 | 40,190 (+438 from the relabel; the rest from concurrent ontology edits) |
| request whole body | 173,229 | 198,318 |

`review.py --dry-run` regenerates `data/reviews/<id>_celeste_facts.md` and `_request.json`; the facts the coach test
used are kept as `data/scratch_facts/before_154070738_celeste.md`.
