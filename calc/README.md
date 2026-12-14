# calc: what a player computes at the shop

Stdlib Python over the game files (build 6913). It answers the arithmetic a strong player does before buying,
and says what each number stands on. It does not model how a fight goes unless asked to (`--scenario`).

| what a player computes | where | footing |
|---|---|---|
| price, slot, what selling returns; an upgrade pays the list price less every held component, at any depth | `shop.candidate`, `game/economy.price_for` | [file] Components, [record] `record_check.py --upgrades` |
| the stat panel: Spirit Power, weapon damage %, max health, resists | `shop.state` (`compute`, default mode) | [record] SP, weapon %, max health (match records); resists [file] |
| the gun: per bullet, fire rate, clip, reload, sustained DPS | `shop.render_state` | [file], at the panel; no headshots, range or stacks in it |
| effective health against one damage type: HP / (1 - resist) | `shop.ehp_rows` | [wiki] the resist formula; no fight length |
| a resist that holds only below a health fraction: each part of the bar through its own resist | `R["ehp_health_bar"]` | [file] the gate, [wiki] the formula; exact, no weight |
| souls to the next spending step, per category, and which candidates complete it | `shop.state["steps"]`, `shop.next_steps` | [file] the investment table, step function [record] |
| what +N Spirit Power or weapon damage does to a named ability's hit, with each step | `ontology/structured/numbers.py` through `query.ability_numbers` | each step tagged [file] / [wiki] / [inferred] |
| a threshold item (Spellbreaker 175) against an enemy's hits at each of its real states | `shop.enemy_state`, `shop.thresholds` | [file]; states from the enemy's conditional items (Enchanter's Emblem above 65% health) |
| whether an enemy ability can be removed, blocked or interrupted, and by what | `query.answers_for_*_rows`, `query.interaction`; `deny_words` here | as the ontology labels it (confirmed / wiki / by rule / inferred / not established) |
| timers: cooldown, duration, charges, and what changes them | `query.ability_numbers` | [file] cards, [wiki] combination rules |

A line that holds only sometimes (a health gate, stacks, range, an active, a proc) is never folded into a
default number. It is listed under "only while" with its value while it holds (`R["conditions"]`). `compute(...,
on={"hp_above_65"})` counts the lines of one state at full value, which is how an enemy's Spirit Power is read
"below 65% health" and "above 65% health".

## The coach's tools

`coach/tools.py` serves these to the model as five tools: `build` (my state, candidates each alone or `together`
as one purchase, an optional sale, an optional enemy, a damage mix), `ability`, `lookup`, `counters`, `opinion`. Each returns one short form and a
`detail` form, starts with its kind and the footing legend once, and refuses an unknown argument by naming the
valid ones. In the live loop they are bound to the moment (`tools.bind(snapshot)`): what the model leaves out
(its build, an enemy named by hero, owned items, budget, damage mix) comes from the Snapshot, and each result says
in one line what it took. The old names are gone (step 5).

## The scenario switch (off by default)

`calc/scenario.py` holds the fight model: hit rates, fight length, uptime, casts per fight, share of time in
range, hits per fight, uptime-weighted debuffs, the low..high ranges built on them, and the long report and
compare tables. Nothing on the default path imports it. It runs only when asked: `--scenario` (or `--assume
name=value`) on the command line, `compute(..., scenario={})` in code, `"scenario": true` or `{"fight_s": 20}` in
the `build` tool. Its assumptions (`ASSUMPTIONS` in `deadlock_calc.py`, each with a default, a low and a high end)
are printed at the top whenever it is on. None of these 27 assumptions has been checked against anything; a
number from the scenario is a what-if, not a fact. `--assumptions` lists them.

```powershell
$py = "python"     # or the full path to python.exe
& $py -X utf8 -I calc\deadlock_calc.py Venator --level 30 --items "Extra Health" "Spirit Resilience" --tiers 3,3,1,3 `
      --target Seven --target-souls 42400 --target-items "Enchanter's Emblem" --target-tiers 3,2,3,3 `
      --compare Colossus Silencer Spellbreaker --free-slots 1
& $py -X utf8 -I calc\deadlock_calc.py Venator --level 30 --items "Extra Health" --compare Colossus --scenario
& $py -X utf8 -I calc\deadlock_calc.py --selfcheck
& $py -X utf8 -I calc\deadlock_calc.py --item-notes      # source of MODEL_NOTES.md (scenario on)
```

## Unsettled rules

No file value and no wiki statement settles these; each is a named setting in `UNSETTLED` at the top of
`deadlock_calc.py`, a number that passes through one is marked with its name, and the default report lists the
ones it used: `UPGRADE_SCALE_DELTA`, `CLIP_ROUNDING`, `BARRIER_REDUCED_BY_RESIST`, `SPECIAL_CDR_POOL`,
`RADIUS_STACKING`, `DEBUFF_RESIST_STACKING`, `BUILDUP_RULE`, `SPIRIT_AMP_RULE`, `OUT_DAMAGE_STACKING`,
`AURA_INCLUDES_SELF`, `INTENSIFY_RAMP`, `COUNT_HIDDEN_STATS`, `FALLOFF_RANGE_ITEMS`, `CHARGE_RECHARGE`, `ITEM_CDR`,
`CULTIST_UPTIME`, `EXPRESS_SHOT`, `LUCKY_SHOT`, `REVERB_TARGETS`, `WEAPON_SCALED_ABILITY`, `MELEE_SCALED_ABILITY`,
`HEADSHOT_FLAT_CRIT`. Rules the wiki settled (several duration / CDR / range sources combine as 1 - prod(1 - x);
Boundless Spirit's % multiplies total Spirit Power; ability CDR does not touch items; debuff resist shortens
durations, not delays) are tagged [wiki] and not flagged. The fraction of the health bar a health-gated resist
covers is the gate itself (50% for "below 50% health"); whether the game measures the gate before or after the
hit is not known.

Enemy shred on you: the enemy's items' shred is applied to your resists at its value while applied (the
scenario averages it over its uptime instead), by the settled rule (resists multiply, shreds multiply
separately, then subtract [wiki: `ontology/mechanics/wiki_lookups.md` section 2]). Hero abilities' shred
(Slice and Dice) is given as a figure.

## One routine for ability numbers

`ontology/structured/numbers.py` is the kernel: reading a card's fields, adding Spirit Power / weapon / melee
scaling, applying the duration, cooldown, range and charge markers, and naming a damage type, each step returned
with its tag. `query.ability_numbers` (the `ability` tool), the calculator's per-ability numbers and the
structured build (`build.py`, damage rows) all call it. It lives on the ontology side because the ontology is
the published, versioned layer and the calculator is one of its users. Upgrade tiers are still applied twice
(the calculator's own loop and the query's), kept in step by `ontology/structured/test_interactions.py`.

## Checks (`--selfcheck`, 2026-12-13)

- 45 of 45 heroes: burst and sustained DPS, per-boon gains, health and SP per boon match `hero-data.json`,
  deadlock-api and the hero sheets: 0 mismatches (unchanged).
- 156 of 156 items load and compute. **Every stat line of every item card is accounted for**: used as a plain
  stat (19 items have only unconditional lines), read by an item model (137 items), or declared as having no
  number with a category. 0 unaccounted lines; the check fails if a patch adds a line nobody handles.
- Tooltip arithmetic: Extra Health, Extra Spirit, Rapid Rounds, Bullet Resilience, Extra Regen, Glass Cannon,
  Debuff Reducer change their stat by exactly the card value; Superior Cooldown, Superior Duration and Greater
  Expansion change a cooldown / duration / cast range by exactly the card %; Mystic Shot's proc equals 40 +
  0.9 x SP at the SP the build gives; all 145 spirit-scaled ability damage lines agree with `ability-data.json`
  (base and coefficient); timers.md's worked example (Static Charge T3 + Duration Extender vs 25% debuff resist
  = 2.44 s / 1.83 s) reproduces.
- Upgrade rule: Headshot Booster + Headhunter, and Extra Spirit + Boundless Spirit, equal the upgrade alone.
- `eval/test_gameplay_regressions.py` CalculatorTests (written by the red team): 9 of 9 pass.

## Checked against match records (`record_check.py`, 2026-12-13; counts updated 2026-12-14)

Now (2026-12-14, six local records, 672 player-samples, counted by `record_check.sample_count()`, never
written down): Spirit Power 531 exact, weapon damage % 433 (+1 within rounding), max health 520 (+37 within
rounding); unexplained 31 / 22 / 28. The test (`eval/test_coach_tools.py RecordCheckTests`) uses four records,
468 samples, limit 20 unexplained per stat: Spirit Power and max health have 22 each, all the new misses in
154141192 and mostly after 35:00. That test fails on purpose until the cause is found; see
`logs/2026-12-14_step4_calculator_tools.md`.

The first pass, for the record:

deadlock-api match records measure, at every stats sample, each hero's `tech_power`, `weapon_power` and
`max_health`. `python -X utf8 -I calc/record_check.py --all` rebuilds the calculator's inputs from the record
(level, items held, imbues, ability tiers, permanent pickups) and compares. It prints "nothing to check" when no
record is local (`data/` is not in git). On the three local records (36 players, 324 samples):

What the measured fields are (worked out from simple builds first, e.g. Restorative Shot alone = 15 = 9
investment + 6 item): the hero's stat panel at that instant, floored to an integer. `weapon_power` is the weapon
damage bonus in percent points (items + investment + pickups, added). Permanent pickups are included (of 160 samples
after a spirit-power pickup, 106 match with pickups counted, 3 only without them; health 131 vs 3 of 175). Imbue bonuses are not included (per ability:
Bebop with Surge of Power on Sticky Bomb matches the panel without the +28 at 25:00, 30:00 and 33:28). Item
bonuses that depend on the hero's own state are included when on at that moment (Battle Vest and Hollow Point
above 65% HP, Enchanter's Emblem, Cultist Sacrifice's buff, Berserker and Ballistic Enchantment stacks); bonuses
that depend on a target or a distance are not (Opening Rounds, Close Quarters, Point Blank, Long Range,
Sharpshooter). So the calculator now has `R["panel"]` (no conditional item effects, no imbues), printed as
"stat panel" in the report, and a `pickups` input (`--pickups health=40,spirit_power=5`).

| stat (324 samples) | exact before | exact now | own-state item on | investment lag | pickup timing | partial stacks | hero ability | dead at sample | unexplained |
|---|---|---|---|---|---|---|---|---|---|
| spirit power | 133 | 260 | 29 | 10 | 3 | 0 | 1 | 9 | 12 |
| weapon damage % | 86 | 199 (+1 within 1) | 64 | 11 | 6 | 7 | 23 | 1 | 12 |
| max health | 126 (+9) | 251 (+15 within 1) | 6 | 15 | 10 | 0 | 3 | 10 | 14 |

"Before" = the fight-average numbers with no pickups (what the calculator had to compare); `--legacy
--no-pickups` reproduces it. Causes: *investment lag* = the investment step of an item bought in the last 60 s is
not yet in the measured value while the item's own stats are (Haze's Extended Magazine bought at 3:01 shows its 8%
in the 3:00 sample, its 800-soul step does not); the record cannot say whether that is the game or the recording.
*Hero ability* = a self buff or per-kill stack in the hero's kit that the calculator does not put on the panel
(Paige's Plot Armor, Vindicta's Assassinate per kill, Drifter's Bloodscent per isolation kill, Pocket's Flying
Cloak, Rat King's Royal Pestments, Rem's Tag Along). The unexplained rows are printed by the script.

Rules the record settles (each by `--set NAME=VALUE`): investment is a step function (`INVESTMENT_INTERPOLATE`,
exact 260/199/251 vs 218/176/215 interpolated); vitality investment applies to base health including level
health (`VITALITY_BASE`, 251 vs 45); Spirit Power % multiplies the total (`SPIRIT_PERCENT_APPLIES_TO`, 8 vs 0 of
13 samples); hidden health lines are not counted (`COUNT_HIDDEN_STATS`, 251 vs 211; resist and CDR lines not
measured); `weapon_power` is the plain sum of item and investment weapon damage (144 vs 79 of 250 samples
holding both), which with the wiki's single "Bonus Weapon Damage" multiplier settles `WEAPON_DAMAGE_STACKING` as
additive. Not settled by the record: `UPGRADE_SCALE_DELTA` (no per-hit ability damage in these fields), and
every rule about damage taken (resists, barriers).

For an imbued ability, trust the calculator's per-ability Spirit Power (the `ability` tool prints it as stat
panel + imbue, and names the conditional lines left out), not the record's `tech_power`, which never contains the imbue.

## Open items

- **Late investment steps (record 154141192).** Four records give 22 unexplained Spirit Power and 22 max-health
  samples (limit 20; the first three alone: 12 and 14). The new misses are late: on every late max-health miss the
  measured value lacks exactly the investment step of the player's last purchase, still missing 83-121 s after the
  buy, and none of those heroes gained a level in between (four were at 36). "The step applies at the next
  level-up" fits those six but lowers agreement as a general rule. Ruled out: levels past the souls table, the step
  thresholds, unmapped pickups, Mid Boss, a frozen final sample, a longer plain lag. Open: what makes the game apply
  a purchase's investment step late, or not at all, late in a match? Test:
  `eval.test_coach_tools.RecordCheckTests.test_unexplained_within_limit_with_fourth_record` (expected failure).

## What is still not a number

- Movement, stealth and vision, aim (bullet speed, zoom), regen out of combat, souls and economy, NPC-only
  stats, crowd control (stuns, slows, silences: their durations are printed, their value in a fight is not),
  help to teammates, removing or blocking enemy effects (Dispel, Unstoppable, Spell parry), damage that
  depends on what the enemy does (Return Fire, Witchmail, Rebuttal's return), Cheat Death. Each item's line
  says which of these it has.
- Weapon-scaled ability damage (Venator's grenade, Gutshot and ultimate, Rat King, Deadman Danny, Haze's
  Fixation): counted as base + k x bonus weapon damage % (items + Weapon investment, the stat panel),
  the same form as Spirit Power; unsettled rule `WEAPON_SCALED_ABILITY` (the wiki says these scale on bonus
  weapon damage only; the files give k, not the formula). Melee-scaled lines (Bebop, Drifter, Calico, Viscous,
  Billy, Silver, Yamato): base + k x the hero's light or heavy melee, rule `MELEE_SCALED_ABILITY`. Not modelled,
  and said on the row: Kinetic Carbine's base-weapon scaling (`weapon_power`) and healing-scaled lines.
  Per-second ability damage with no duration on the card (Lightning
  Ball): printed, not in the fight total (time on target unknown).
- Shooting and casting compete for time; the scenario's fight total adds them anyway and says so.
- Enhanced and Corrupted item variants.
- Lines only in the cards' hidden `Other` block (Improved Spirit +75 HP, Refresher +15/+14 resist, Witchmail 7%
  CDR...): not on the tooltip, not counted (`COUNT_HIDDEN_STATS`), listed in the output.

## Sandbox tests (two minutes each, Hero Labs / sandbox)

Earlier tests S1-S15 are in `formulas.md`, the timer tests in `timers.md`. New ones from this pass:

- **T1 build-up (BUILDUP_RULE).** Toxic Bullets on a slow-firing hero and a fast one
  (Haze): count shots until the bleed icon appears on a dummy. If both need about 79 hits (100 / 1.28), build-up
  is per hit; if the count differs, it scales with damage or fire rate.
- **T2 Lucky Shot (LUCKY_SHOT).** Shoot a dummy with no other items; read a normal and a Lucky hit's number. Is
  the bonus +100% of the bullet (2x) or something else?
- **T3 Express Shot (EXPRESS_SHOT).** Same, after the 8 s cooldown: one shot or two with the +165%?
- **T4 Heroic Aura on self (AURA_INCLUDES_SELF).** Check your bullet resist stat with and without Heroic Aura.
- **T5 Falloff range items (FALLOFF_RANGE_ITEMS).** Long Range 8%: damage at the old falloff start + 1 m.
- **T6 Hidden stats (COUNT_HIDDEN_STATS).** Health part answered by match records (Improved Spirit's hidden +75
  HP is not counted). Still open: buy Refresher: do the resists rise by 15 / 14? Witchmail: do cooldowns drop by 7%?
- S1 (weapon damage items + investment) and S5 (investment interpolation) are answered by match records, see
  "Checked against match records" above.
- **T7 Intensifying Magazine (INTENSIFY_RAMP).** Fire 1, 2, 3 s and read the bullet number: linear ramp?
