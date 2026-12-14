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

# Round 2 (gap reports 154070738_context_gaps_test2.md and 153174882_context_gaps_test2.md)

Round-1 outputs regenerated from the committed script into data/scratch_facts/r1_*.md for comparison; round-2
outputs in data/scratch_facts/r2_*.md.

1. Path alignment (correctness bug). Measured on 3 matches: 12 of 36 tracks are longer than the match (+2 to +120
   samples) and the extra samples build up during the match (153174882 Rem: +3 s at 3:10, +17 at 10:22, +36 at the
   end). The round-1 single shift per player (fitted to own deaths, range +-10) was wrong for those. Replaced by a
   piecewise-linear offset through anchors: own deaths (health-0 runs whose length = death_duration_s +-3 s, one
   sample after the death second; short Rejuvenator runs skipped), the match end (not for leavers), and kill
   positions (sample nearest the victim's `killer_pos`, searched between neighbouring anchors' offsets, kept if
   <= 4 m). Leave-one-out on 73 anchors with a span >= 3 s: prediction error median 1.5 s, p90 3-5 s, worst 8 s.
   Rule: span <= 3 s aligned, 4-10 s approximate (marked ~), > 10 s not aligned (no distance printed).
   Check section added ("Position tracks"): per player samples, end offset, anchors used, worst victim error
   (death_pos vs track), kill positions off by > 4 m, approx./unaligned seconds. 153174882: worst victim error
   5-12 m everywhere (one-second sampling); Haze has two kill positions off (15:30 60 m, 18:58 10 m) and Celeste one
   (16:30 23 m) on otherwise exact tracks: `killer_pos` itself looks off there.
2. Statements in round-1 output that were wrong (round-1 vs round-2 at the death second):
   - 153174882 Celeste death 3 (18:52): enemies within 30 m listed Bebop only; Rem 7 m and Drifter (killer) 14 m.
   - death 5 (22:04): "enemies none"; Drifter 2 m, Rem (killer) 7 m.
   - death 6 (25:57): "enemies none"; Drifter (killer) 1 m.
   - death 8 (32:41): Drifter 6 m missing.
   - 152801168 Shiv death 3 (18:31): listed Holliday only; Abrams 2 m and Lady Geist 7 m missing.
   - 154070738 Celeste: death 4 Victor listed at <30 m (Victor's track drifts; now "not aligned" there); death 5
     Paige listed (now > 30 m); death 10 Shiv listed (now beyond); nearest-ally distances moved 3-40 m at deaths 1,
     4, 5, 6, 7, 9, 10 (Dynamo +47, Solomon +19, Victor +15 tracks). Ally distances in 153174882 were right (all six
     own-team tracks are 2,009 long), as the test said.
3. Deaths in context rewritten: killer distance from `killer_pos`; who was dead at that second with return time
   (both teams); every hero death in the 90 s before / 20 s after with killer; objectives in the 90 s before and
   while dead; lead-up table at -60/-30/-15/-5/0 s (where, health %, two nearest living allies, three nearest
   living enemies, no range cut-off); metres moved in 60 s; health each second for the last 10 s; ttk -1 explained.
4. Unspent before a buy: round 1 dropped a component consumed at the buy second (sold_time_s = t). Now the inventory
   just before t, plus earlier buys in the same second. 154070738: 6:35 4,320 -> 3,520; 21:24 6,054 -> 5,254;
   9:33 Rapid Recharge 4,167 -> 3,367. Check re-run: 324 samples, never negative. New error measure: at 74 of 572
   buys (3 matches) the estimate before the buy is below the price paid (median -179, worst -1,629): interpolation
   error, stated on the page. 'Unspent Gold Minutes' custom stat vs the estimate's integral: ratio 0.91-1.67, median
   1.10 over 36 players; printed next to the unsecured-souls sentence.
5. Added: kill matrix (killer x victim, by 10-min phase), aimed = taken + prevented per enemy and per phase,
   resist prevented vs known sources (item-file resist + permanent pickups; flagged when the implied resist is
   more than 5 points above them: 153174882 bullet resist 18-21 = 27% vs 1% known), focus damage dealt by source
   and target, enemy builds as what_answers / ability_numbers holder JSON with ability tiers, imbues and measured
   tech_power / weapon_power / max_health, own team's items at 10/20/30/end, permanent pickups (power_up_buffs),
   measured stats on every build line, Rift/urn statement ('Comeback Gold Koth' custom stat as the only trace),
   player_damage vs matrix sum labelled. Debuff table cut to one line per effect.
6. review.py: system block cut to the match (PAGE_DROP sections, table rows of other heroes, items: player's in
   full, enemies' and rest by name, Rift section only with a Rift trace, index line); focus sheet sections 3 and 5
   dropped; --whole-rules keeps the old block. review_prompt.md: positions are in the record now; creators may be
   named, match players not.
7. Opinion tool output over all 13 situation pages: no Reddit handles or source ids (the only "rd-" hits are the
   words hard-commit / hard-lost). BasimZB and Midknight carry [yt-] ids in playbook/: YouTube creators.
8. All 40 tool blobs in the 153174882 Celeste facts run (12 what_answers, 12 ability_numbers, 16 calculator).
   Tests: eval.test_match_facts (10), eval.test_coach_tools, eval.test_gameplay_regressions,
   ontology.structured.test_interactions: 69 OK.

## Sizes, round 2
| | round 1 | round 2 |
|---|---|---|
| facts 154070738 Celeste | 43,816 | 73,581 |
| facts 153174882 Celeste | 41,209 | 68,278 |
| facts 152801168 Shiv | 32,775 | 55,067 |
| request system (154070738) | 105,039 | 62,182 |
| request hero sheets (154070738) | 40,190 | 38,662 |
| request whole text (154070738) | 198,318 | 174,714 (with --whole-rules: 230,103) |
| request whole text (153174882) | ~197,000 | 170,948 |

## Round 3 (2026-12-13): pickups into tool arguments, measured stats explained, record-settled rules in formulas.md

- `data_tools/match_facts.py`: `PU_KEY` / `pu_args(p, t)` map the record's permanent pickups (taken up to t) to the
  calculator's keys (health, spirit_power, weapon_pct, fire_rate_pct, cdr, range_pct, bullet_resist,
  spirit_resist; move_speed and clip_pct passed, the tool ignores them). Focus "Build at" JSON gets `pickups`;
  enemy `ability_numbers` holder JSON gets `holder_pickups`. Removed the sentence saying the calculator cannot
  take pickups.
- New `MEASURED` paragraph (used in both build sections): tech_power / weapon_power / max_health = stat panel at
  that instant, floored; includes pickups and own-state item bonuses that are on; excludes imbues and
  target/distance conditionals; can lag an investment step by about a minute; for an imbued ability use
  `ability_numbers`' per-ability Spirit Power.
- Enemy `what_answers` JSON: `spirit_power` = measured tech_power only when the hero has no imbue; each line says
  which was done ("spirit_power = measured N" or "spirit_power left to the tool (imbued; measured tech_power N
  excludes the imbue)").
- `eval/test_match_facts.py`: asserts pickups / holder_pickups present, spirit_power absent exactly when imbued,
  and the old sentence gone. All 32 tool blobs in the 153174882 facts run without error.
- `ontology/mechanics/formulas.md`: `[record]` tag added to the legend; 1.2 (items + investment add), 2.1 (SP %
  on total), 3.1 (vitality base with boons; new row: hidden health lines not counted), 5 (step function, lag
  note) tagged with record_check counts; sandbox S1, S5, S6 statuses updated. Open items untouched (S8 upgrade
  spirit coefficient, debuff-resist stacking in timers.md §5, everything about damage taken). timers.md §5 lists
  none of the settled rules: not edited.
- `hub/status.json` `needs_you`: sandbox line now names the tests still open.
- Checks: 4 unittest modules 72 OK; calc selfcheck 0 failures; dry runs 154070738 / 153174882 Celeste OK;
  152801168 Paradox facts OK.
- Sizes: facts 154070738 Celeste 73,581 -> 78,229 chars; 153174882 Celeste 68,278 -> 71,880 (pickup objects on
  every build line, the how-note on enemy lines, the longer measured-stats paragraph).

## Round 4 (2026-12-13): fights, non-hero damage, prevented-kind sources, compact enemy builds, request cuts

Read `data/reviews/154070738_context_gaps_test3.md` and `153174882_context_gaps_test3.md`; checked each point on the
raw records before changing anything.

`data_tools/match_facts.py`:
- New "How these numbers are made" block at the top (samples, unspent method and error, unsecured souls,
  positions with the alignment check summary, damage matrix kinds, measured stat panel, tool-argument conventions);
  the per-section copies of these caveats were cut. Title line is now "# Match <id>, hero <Hero>: match facts".
- "Fights": all deaths clustered (<= 20 s after the previous death in the group and death_pos within 60 m of one
  in it); per fight: span, where, deaths per team with killer, heroes within 60 m of the centre 1 s before the
  first death (aligned tracks, nearest 4), objectives from the first death to 60 s after the last, `[same spot]`
  flag (2+ deaths of one team within 1 s and 5 m). Then a per-5-minute tally (deaths, fights, objectives lost per
  team, Mid Boss). Each of the player's deaths points to its fight. The per-death "hero deaths in the 90 s
  before/after" line was dropped (the fights section carries it).
- Per death: damage taken in the matrix interval by enemy and from non-hero units, and lethal damage (stat_type 4)
  incl. non-hero, labelled as interval totals and naming the deaths that share an interval.
- Damage taken: whole-match line with hero vs non-hero (dealer slot 0) damage and type shares; non-hero column in
  the by-phase table and a non-hero row in the per-interval table; which owned item / ability / ally source each
  prevented kind can come from (immunity from item text "immune to bullets"/invulnerable, barrier from item text
  or CombatBarrier and the structured effects of own and allies' abilities, resist from item properties and
  pickups); resist lines stack sources multiplicatively, count bullet resist for melee (damage_and_stacking.md),
  and name the attackers an above-known excess was booked against; a closing line says how many excess rows
  predate any immunity item. Cut: crowd control received, the defensive-items-vs-damage table.
- Enemy builds: one compact line per enemy per snapshot for all six enemies (souls, tiers, items, imbue,
  pickups, measured SP/weapon/HP) with how to fill what_answers / ability_numbers / calculator; replaced the
  top-three JSON blocks. Pickup objects drop move speed and ammo (the tools ignore them).
- Purchase times for teammates and enemies (components consumed by upgrades left out); replaced the teammates'
  10-minute snapshots and the bucketed enemy timelines.
- Cut: debuffs-from-enemy-items section, other players' pickups, `gold_denied`, the position-track table unless
  a track fails (unaligned seconds or a death gap > 25 m).
- Pings: one line (counts per hero, the focus player's times). Source names: Rem's bubblegun classes read as gun,
  `_crit` classes as "<name> crit".
- Position note corrected: a hero can move about 20 m in a second (22 m seen on a zipline); no threshold depended
  on the old "10 m" (anchors use 4 m on kill positions, alignment uses time offsets).

`coach/review.py`: prints "match <id>, hero <Hero>" first; drops economy_and_slots.md, the Dispel Magic table, the
item-cleanse table and the hero-cleanse table, and the "every other shop item" list (index line updated); focus
sheet section 4 dropped; enemy cards cut to kit and numbers (answers, answer legends and the base-kit profile
clause removed, new legend line); opinion block reframed by 11 phrase swaps (`REVIEW_OPINION_SWAPS`), each reported
by the dry run if it stops matching. `coach/review_prompt.md`: the "what goes in" table and one sentence of the
prompt updated.

Checks: unittest (4 modules) 76 OK; calc selfcheck 0 failures; dry runs 154070738 / 153174882 Celeste OK;
facts also run for 152801168 Paradox and Abrams, 153174882 Haze, 154070738 Lash.

Sizes (chars): 154070738 facts 78,229 -> 77,946, request 192,280 -> 162,144; 153174882 facts 71,880 -> 74,491,
request ~187,600 -> 159,497 (tools grew 12,929 -> 13,834 on the tools side meanwhile).
