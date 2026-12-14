# Audit: the calculator and the coach's tools (2026-12-14)

**Status after the redesign's step 5 (2026-12-14).** The audit below is unchanged; this table says what became of
its order of work (section 6.6).

| # | Change | Status | Where it stands |
|---|---|---|---|
| 1 | Exact two-halves EHP for health-gated resist | done | `ehp_health_bar`; the Bebop 3,706 case is a test |
| 2 | Thresholds as break-evens, enemy at its real states | done | `calc/shop.py` `thresholds` (Storm Cloud 168.9 / 177.5) |
| 3 | Default output is the panel; conditionals "when on" | done | `calc/shop.py`; footing legend once per result, tags only where a line differs (step 5) |
| 4 | Fight model only behind a switch | done | `calc/scenario.py`, the `scenario` argument |
| 5 | Re-run the buy tests with the scenario off | not done | needs a real model call |
| 6 | One ability-number kernel | done | `ontology/structured/numbers.py` |
| 7 | One build shape, one legend, `interaction` into `counters`, no aliases | done | five tools; bound to the moment at step 5; old names gone |
| 8 | Item models to a table of conditions | not done | `calc/item_models.py` unchanged |

Read-only audit. No code or page was changed and nothing was committed (`git status --short` empty before and
after). Scope: `calc/`, `coach/tools.py`, the number routine in `ontology/structured/query.py`, the tests that
pin them. Game data: build 6913, `data/deadlock-data/data/json/`.

## Verdict in ten lines

1. **The lookups and the arithmetic are right.** 15 of 15 hand checks from the raw JSON reproduce the printed
   number. I found no wrong game number.
2. **The problem is footing, not correctness.** About half of the calculator's code (roughly 2,100 of 4,460
   lines) models how a fight goes. Its outputs are averaged into lines that read as plain facts: the gun line,
   "effective HP", the enemy's max health, the enemy's Spirit Power, and through that a threshold verdict
   labelled "confirmed".
3. **One verdict is wrong at the edge because of it.** The tools say Seven's Storm Cloud strike (173) stays under
   Spellbreaker's 175. That 173 exists only at an averaged Spirit Power that never occurs in the game. With his
   Enchanter's Emblem on (above 65% health) it is 177.5 and clears; off, 168.9. The `interaction` tool states the
   honest form of the same fact ("clears 175 at 200+ Spirit Power").
4. **A fight assumption is used where exact arithmetic exists.** "Below 50% health" resist is counted at 30% of
   its value. No assumption is needed: half the health bar is taken at one resist, half at the other.
5. **The headline of a compare row swings with one guess.** Colossus on this build: spirit EHP +71% (5 s fight),
   +50% (10 s, the default), +31% (20 s), +25% (60 s). The row prints "+51%" first.
6. **What a player computes at the shop is seven things**, and the tools serve five of them well. The parts that
   serve them (price, slots, shared components, spending step and its split, panel stats, per-hit ability numbers
   with derivations, removal and block facts) are the minority of the code.
7. **The interface grew by accretion.** Six tools, 65 arguments, 31 aliases, three legends for provenance, four
   output forms of one tool, the same build named four different ways, and "hero" meaning *me* in one tool and
   *the enemy* in another.
8. **Three tools print one ability three ways** (Storm Cloud for the same build: `173`, `278/s`, and
   `95 (+0.6/SP) [T3 160]` left for the reader to multiply).
9. **Two (really three) number routines** are kept in step by a test that compares only timers and
   Spirit-Power lines at level 1. One kernel should own the arithmetic.
10. **Recommendation:** keep the fact layer as is, take every fight average out of the default output and put the
    fight model behind an explicit `scenario` switch, merge the tools to five with one build shape, one legend.
    Default path about 6,100 lines to about 3,300. Do the deletion only after the buy tests have been re-run with
    the scenario off, which is the owner's own "run it with and without the layer" method.

The lead's suspicion is correct in substance, with one correction: the right cut is not "less calculator". The
panel calculator, the spending-step split, the shop facts and the derivations are exactly the owner's "tooling and
the ability to calculate the scale". The cut is the fight simulation and everything that was built to explain it.

---

## 1. What it computes, and on what footing

Categories: (a) straight from the game files, (b) a combination rule confirmed by match records or the wiki,
(c) an inferred rule marked unsettled, (d) an assumption about how a fight goes.

### 1.1 Every output, sorted

| output | where | footing |
|---|---|---|
| level and boons from souls | `deadlock_calc.py` `Data` 307-416 | (a) |
| item price, tier, slot, components, "you pay" on an upgrade | `coach/tools.py` `_upgrade_path` 588-634; `deadlock_calc.py` `slot_words` 1945-1976 | (a); "an upgrade pays the difference" is (b) [record] |
| sale value (half back) | `SELL_RATIO` 1942 | (b) [wiki], sandbox test still open per the request text |
| spending steps (souls spent per slot to bonus) | `compute` phase 1 | (a) table; units and "% of base health" (b) [wiki + record] |
| stat panel: Spirit Power, weapon damage %, max health | `compute` 1005-1272 | (a) + (b): 324 record samples, see 1.4 |
| gun: bullet, fire rate, clip, reload, burst and sustained DPS **at the panel** | `compute` ~1146-1200 | (a) + (b) (weapon % additive) |
| resists, shred, effective health per type **at the panel** | 508-534, 1254-1297 | (a) values; multiplicative stacking and "shred subtracts" are (b) [wiki], not checkable from the files |
| ability value at a tier with Spirit Power, cooldown, duration, range, charges | `ability_numbers` 634-776; `query.py` 1775-2030 | (a) + (b) [wiki] |
| weapon-scaled and melee-scaled ability damage | same, rule `WEAPON_SCALED_ABILITY` 187-192 | (c): additive form inferred |
| special cooldown pools, charge recharge, item CDR, imbue spirit, falloff items | `UNSETTLED` 167-196 (22 rules) | (c) |
| who applies / removes / blocks / reduces what | `ontology/structured` | (a) text, (b) wiki rows, (c) "by rule" and "inferred" rows, each labelled |
| threshold facts (Spellbreaker's 175 vs a hit) | `enemy_spirit_hits` 912, `query.py` ~1161 | (a) threshold; the hit is (a)+(b) **only if** the Spirit Power is a real state |
| "weapon damage +168%", bullet 42.42, DPS 344, fire rate 11.3 in the report | `compute` 1146, item models | **(d)** mixed into (a) |
| "effective HP vs bullet / spirit" (the non-fight line) | 1293-1297 with `_hp_gated` `item_models.py` 271-276 | **(d)** mixed into (a) |
| target line: enemy max HP, resists | `make_env` 849 | **(d)** mixed in (conditionals averaged) |
| casts in a fight, "in a fight: N damage" | `ability_numbers` 778-805 | (d) |
| fight total vs target | `compute` 1343-1344 | (d) |
| EHP "in a fight" (heals, barriers, deflect, slow and debuff factors) | `compute` 1374-1398 | (d) |
| every conditional item line as a fight average | `item_models.py`, 137 models | (d) |
| low..high range, "worst end" | `analyze_candidate` 1733-1804 | (d) about (d) |
| enemy debuff as your EHP, "at the model's uptime" | `cut_words` 1843-1889 | (d) |
| "DENIES ..." line | `deny_words` 1892-1939 | (a) text + (d) numbers |

### 1.2 How much code serves each

`calc/deadlock_calc.py` (2,856) + `calc/item_models.py` (1,608) = 4,464 lines. Counted by function span
(`ast`), rounded:

| share | lines | what |
|---|---|---|
| (a) file lookup and stated formulas | ~900 (20%) | `Data` 110, item lines and investment ~80, gun ~70, health / resist / panel ~60, ability props and tiers ~200, price / slot / shared component ~110, header text ~270 |
| (b)/(c) combination rules | ~375 (8%) | settings 1-196, `stack_resists`, `resist_vs_shred`, `combine`, falloff, headshot |
| (d) fight modelling | ~2,100 (47%) | item models and their context ~1,470; `compute` phase 3 ~150; casts and fight damage ~30; enemy hits / kit / shred parsing ~180; low-high, cut, deny, gain ~270 |
| printing | ~800 (18%) | `print_report` 149, three compare printers 317, metric rows 60, `main` 193; roughly half of it formats (d) |
| self-checks | ~275 (6%) | `selfcheck`, `structured_crosscheck`, `tooltip_checks` |

So the part the owner described ("am I about to hit the 4.8k step; what does +10 spirit do; how much effective
health is this resist") is under a third of the code. The fight model is the largest single thing in the
repository's number layer, and 27 named assumptions (`ASSUMPTIONS` 203-231) feed it.

### 1.3 Which outputs mix (d) into a headline, and is the reader told

Real output, the request's own arguments (Venator, level 30, 11 items; target Seven):

```
  stat panel   spirit power 50.9   weapon damage +112%   max health 3,080   (the game's own numbers ...)
  (conditional item effects are averaged over a fight and included below; each one is listed under ITEM EFFECTS with its assumptions)
GUN
  bullet damage   42.42   (weapon damage +168%, x2.680)
  fire rate       11.329 shots/s   clip 66   reload 2.31s
  DPS burst       480.6  (all headshots 621.2)   sustained 344.2
```

and further down:

```
  Berserker: +% weapon damage per 120 damage taken: 7 per stack x 5.0 stacks (stack_share) -> weapon_pct +35.00  [stack_share=0.5]
  Close Quarters: +20% weapon damage within 15 m, x 0.50 (close_share) -> weapon_pct +10.00  [close_share=0.5]
  Battle Vest: weapon damage % 22 above 65% health, counted x 0.50 (hp_above_65) -> weapon_pct +11.00  [hp_above_65=0.5]
```

- **Gun block.** The bullet the game shows is 15.83 x 2.12 = 33.56. The report prints 42.42, of which the extra
  56 points are five assumed Berserker stacks (+35), an assumed half of the time within 15 m (+10) and an assumed
  half of the time above 65% health (+11). The reader is told once, in a parenthesis three lines above, and the
  lines themselves carry no tag. A reader quoting "42.42 per bullet" is quoting an average of states, none of
  which is the game's number. **Told: weakly.**
- **Weapon-scaled abilities.** `Damage (bullet): 35.0 + 168 (...) (panel 112 + conditional items averaged
  [assumption]) [*WEAPON_SCALED_ABILITY] = 203.0`. At the panel it is 147. **Told: yes, on the line.** This is the
  one place the mixing is labelled properly.
- **"effective HP vs spirit 4,357"** (the line *not* called "in a fight") contains 4.5 points of Spirit
  Resilience's below-50% bonus (`hp_below_50=0.3`). **Told: two lines below, as "conditional: ... counted as 4.5
  points".** See 2.3: this one should not be an assumption at all.
- **Target line.** `target: Seven ... max HP 3,275 ... (its conditional items averaged with default
  assumptions)`. His panel health is 3,167; the other 108 is Cultist Sacrifice's buff at 160/270 uptime
  (`item_models.py` 1353-1364, rule `CULTIST_UPTIME`). **Told: in a parenthesis; the panel value is not shown.**
- **Enemy Spirit Power and the threshold verdict.** `under 175: Power Surge 91, Storm Cloud 173`. **Not told.**
  See 2.2.
- **Compare rows.** `mix EHP +2,457 (+51%), bullet EHP +56%, fight damage +6% [IF fight_s=10; worst end
  (fight_s=20) +1,561]`. **Told, after three numbers.** The tag is honest but the range understates: I ran the
  same pair at four fight lengths (`compute` with `A={"fight_s": ...}`):

  ```
  fight_s=5   spirit EHP fight 4449 -> 7599 (+71%)
  fight_s=10  spirit EHP fight 4512 -> 6776 (+50%)
  fight_s=20  spirit EHP fight 4625 -> 6077 (+31%)
  fight_s=60  spirit EHP fight 5099 -> 6351 (+25%)
  ```

  The assumption-free content of that row is: +560 health always (3,080 to 3,640: the item's 25% of base
  health, the Vitality step 38 to 50%, less the Extra Health it replaces), and +35% bullet and spirit resist
  for 7 s on a 37 s cooldown. Everything between +25% and +71% is the fight length.
- **Rows with no tag at all** (Fortitude, Spellbreaker, Silencer's first figure) still rest on a base "mix EHP"
  that includes the averaged conditionals. Small here, but the absence of a tag reads as "this one is a fact".

### 1.4 The record check

`calc/record_check.py --all` today, with a fourth record on disk:

```
468 player-samples from 4 record(s), 48 players; compared: stat panel (R[panel])
                  spirit power (tech_power)  weapon damage % (weapon_power)     max health (max_health)
exact                                   369                         310                         354
within rounding                           0                           1                          24
own-state item                           47                          82                          12
...
unexplained                              22                          12                          22
```

This is the strongest thing in `calc/`: the panel is checked against what the game measured. Two notes. The
report prints "checked against 324 record samples" from a hard-coded string (`deadlock_calc.py:1501`), and the
test pins three records and 324 rows (`eval/test_coach_tools.py:563`); with the fourth record "unexplained" is
22 for Spirit Power and for max health, above the test's own limit of 20, and the new record includes
unexplained health misses of up to -247 on a level-36 player. And the check covers **only** the panel: no ability
number, no resist, no EHP and nothing from the fight model has ever been compared with a measurement.

---

## 2. Correctness spot checks

Method: an independent script read `hero-data.json`, `ability-cards.json`, `item-cards.json`,
`item-data.json`, `item-investment-data.json` and `soul-unlock-data.json` directly (no project code), and I did
the arithmetic by hand against the tool output.

### 2.1 Fifteen numbers

| # | number | printed | by hand from the files | result |
|---|---|---|---|---|
| 1 | level at 29,400 souls | level 30, 29 boons | 29,400 is the 30th row of `soul-unlock-data.json` | matches |
| 2 | spending steps (Venator: Weapon 16,000, Vitality 5,600, Spirit 3,200) | +86%, +38%, +19 | table rows 16,000:86; 4,800:38 (6,400 not reached); 3,200:19. The 4.8k step is Weapon 18 to 46, Vitality 20 to 38, Spirit 19 to 38 | matches |
| 3 | Venator max health (panel) | 3,080 | 775 + 29 x 45 = 2,080; x 1.38 = 2,870.4; + Extra Health 210 = 3,080.4 | matches |
| 4 | Venator Spirit Power | 50.9 | 29 x 1.1 + 19 = 50.9 | matches |
| 5 | Venator bullet resist | 33.5% | hero 50.9 x 0.12178 = 6.199%; 1 - 0.93801 x 0.94 x 0.82 x 0.92 = 33.48% | matches |
| 6 | Venator spirit resist after an 8% shred | 37.3% to 29.3% | 1 - 0.93801 x 0.70 x 0.955 = 37.29%; minus 8 points | arithmetic matches; "shred subtracts" is a wiki rule, **cannot be verified** from files; includes 4.5 assumed points (2.3) |
| 7 | effective health | 4,631 bullet / 4,357 spirit | 3,080.4 / 0.6652 = 4,631; 3,080.4 / 0.7071 = 4,357 | matches |
| 8 | upgrade prices | Fortitude pay 2,400; Colossus pay 5,600 | 3,200 - 800 and 6,400 - 800, both with component `upgrade_health`; Fortitude row +165 flat + 8% x 2,080 = +331 to 3,412 | matches |
| 9 | Seven Spirit Power at 42,400 souls, 12 items | panel 187.8; used 196.4 | (36.3 + 30 + 7 + 8 + 7 + 75) x 1.15 = 187.8; + Emblem 15 x 0.5 x 1.15 = 196.4 | matches (the 196.4 is an average, 2.2) |
| 10 | Seven abilities at tier with Spirit Power | Storm Cloud T3 277.85/s, strike 173.21; Static Charge T2 190.6 | 95 + 65 + 0.6 x 196.42; 75 + 0.5 x 196.42; 35 + 0.792137 x 196.42 | matches |
| 11 | Seven as a target | max HP 3,275; spirit resist 31.9%; bullet 24.6%; headshots x1.2925 | 2,114 x 1.42 + 90 + 75 + 182 x 0.593; 1 - 0.83 x 0.82; 1 - 0.82 x 0.92; 1 + 0.65 x 0.45 | matches (health includes an assumed uptime) |
| 12 | Venator ability at tier with cooldown reduction | Grenade cd 19.0 s; Snap Trap T1 cd 13.9 s, 4 charges, 222.8 damage | 25 - 5 = 20, x 0.95; 28 - 11 = 17, x 0.95 x 0.86 = 13.89; 2 + 2; 80 + 2.2 x 64.9 | matches; the special-pool CDR rule is unsettled |
| 13 | Venator gun | bullet 42.42, 11.329 shots/s, reload 2.31 s | 8 + 29 x 0.27 = 15.83; x 2.68; 7.9365 x 1.4275; 2.8 x 0.825 | arithmetic matches; the multipliers carry (d), panel bullet is 33.56 |
| 14 | Celeste, level 12, three items, target spirit resist 20 | SP 41.1; Radiant Daggers 155.3, 136.7 vs target; HP 1,040 | 12.1 + 10 + 19; 125 + 0.63 x 48.1; x 0.88; 655 + 11 x 35 = 1,040 | matches |
| 15 | Bebop, 12,800 souls, Bullet Resilience + Extra Health, 10% bullet shred | HP 2,460; bullet resist 41.5% to 31.5%; EHP 3,589; Sticky Bomb T2 201.3; Hyper Beam T1 212.5/s | 830 + 19 x 55 = 1,875, x 1.20 + 210; 1 - 0.943 x 0.65 x 0.955; 2,460 / 0.685; 170 + 1.5 x 20.9; 160 + 2.511 x 20.9 | matches |

Not verifiable from the files in any of the above: that shred subtracts after stacking (wiki), that weapon
scaling is additive in percentage points (inferred; Venator's whole kit rides on it: Grenade 203 vs 35 base),
that the two scale types `weapon_damage_increase` and `weapon_damage` mean the same thing (they are treated as
one, `deadlock_calc.py:583`, `query.py:1763`; Ira Domini's bonus damage and the Grenade's burn use the second).

### 2.2 The wrong verdict: Spellbreaker against Storm Cloud

Three tools state it. Calculator, brief form:

```
- Spellbreaker 6,400: ... blocks 65% of Seven's Static Charge 191 (over 175) x 1.6 (big_spirit_hits); under 175: Power Surge 91, Storm Cloud 173 [tiers 3,2,3,3 as given]
```

`what_answers`, shop form, under a header that says GAME FACTS:

```
      confirmed · Spellbreaker (T4) 65% off next high spirit hit (threshold 175) — over 175 (largest listed hit, this build): Static Charge 191 at T2 clears it; Power Surge 91 at T3 does not; Storm Cloud 173 at T3 does not
```

Run directly (`compute` with the health assumption set to its two real states):

```
emblem averaged (default) SP 196.4  [('Damage Per Second', 277.9), ('Strike Damage', 173.2)]
above 65% HP all fight    SP 205.0  [('Damage Per Second', 283.0), ('Strike Damage', 177.5)]
never above 65%           SP 187.8  [('Damage Per Second', 272.7), ('Strike Damage', 168.9)]
```

Enchanter's Emblem gives its Spirit Power above 65% health. Seven is either above or below. At 196.4 he is
neither. The strike is 75 + 0.5 x SP, so it reaches 175 at exactly 200 Spirit Power, and his two real states sit
on either side. The honest statement is the one `interaction` already prints:

```
    confirmed · Spellbreaker passive reduces spirit damage on self 65% — next high spirit hit (threshold 175) [this hit clears 175 at 200+ Spirit Power (T0 card value, the listed hit alone; per-meter or stacking extras add to it)]
```

This matters because it is the live question of that very moment: the death panel in the request shows Storm
Cloud as 64% of the damage that killed the player. Two further holes in the same verdict, neither of which I can
settle from the files: whether the 175 is measured before or after the victim's resist, and whether Storm
Cloud's per-second damage (0.3 s interval, about 83 a tick) counts as hits at all. The tools assume
"before resist" and "the strike only" without saying so.

A test pins the wording of this line (`eval/test_coach_tools.py:512` `test_spellbreaker_reads_enemy_hits`), so
the suite is protecting the phrasing, not the truth of it.

### 2.3 An assumption where exact arithmetic exists: resist below 50% health

`item_models.py:271-276`:

```python
def _hp_gated(c, share_name, lines, cond_text):
    s = c.a(share_name)
    for k, ch, u in lines:
        v = c.v(k)
        c.add(ch, v * s, f"{u} {v:g} {cond_text}, counted x {s:.2f} ({share_name})")
```

Spirit Resilience and Bullet Resilience (lines 428-437) give +15% resist below 50% health. The model counts 15
x 0.30 = 4.5 points all the time. But effective health is the damage needed to take the bar from full to empty,
and the bar passes through both halves exactly once: EHP = 0.5 x HP / (1 - r_above) + 0.5 x HP / (1 - r_below).
No share of time is involved.

Bebop case (check 15): calculator 3,589; exact 3,706; with no bonus at all 3,450. The calculator credits about
half of what the conditional line is worth. Venator case: 4,357 printed; exact 4,503 (1,540 / 0.737 + 1,540 /
0.638). Same error in every comparison involving either Resilience, including the "already owned" baseline of
this request. (Heals and barriers shift the split slightly; that is a second-order effect and the exact form is
still the better default.)

Separately, the two tools disagree on how the bonus combines: `what_answers` prints "Spirit Resilience 45%"
(30 + 15 added), the calculator multiplies ((1 - 0.30)(1 - 0.15) = 40.5%). Neither is sourced.

### 2.4 Smaller inconsistencies found on the way

- **Fight total is not comparable across heroes.** Bebop's Hyper Beam (212/s, an 11 s channel on the card) is
  left out of "fight total vs target" because the card has no `AbilityDuration`, while one assumed heavy melee is
  in. Venator's Grenade burn (224/s pure) is left out for the same reason. The total line admits it "ignores that
  shooting and casting compete for time" (`deadlock_calc.py:1344`).
- **"uptime" used for things that are not uptime.** Bebop's Sticky Bomb prints `duration 3.50s | uptime 35%`;
  3.5 s is the fuse. Ira Domini prints `uptime 11%` for an ultimate "if recast on cooldown".
- **Cultist Sacrifice's buff** uses the raw 160 s duration (`item_models.py:1356`) although the holder owns
  Superior Duration and the calculator's own rule says duration items lengthen item durations.
- **Charged-ability Spirit Power is in one path only.** The calculator and `ability_numbers` add Rapid
  Recharge's bonus for charged abilities (Lightning Ball at Spirit Power 210.4, printed as 239/s).
  `what_answers` computes its "this build" hits from one Spirit Power for the whole kit (`query.py:1161`,
  196.4 here). No conflicting pair was printed in this moment, because Lightning Ball is not a threshold hit, but
  a charged ability that is one will get two different answers.

---

## 3. What a strong player computes at the shop

### 3.1 The list

| # | the question | what the tools give today | served? |
|---|---|---|---|
| 1 | What do I pay right now, do I have a slot, what do I get back if I sell? | `lookup` item: price, "you pay" with owned components; calculator: `needs a slot (1 free)`, `SHARES your Extra Health with Colossus: buy one and the other costs its full list price`, sale rows | **Yes, and well.** Plain facts, short. |
| 2 | Where am I on the spending steps, and does this buy cross one? | `souls spent  Weapon 16,000 (+86% weapon dmg) ...`; per candidate `Vitality spending 5,600 -> 8,000 souls crosses a step: bonus 38 -> 46% base health`; `[+249 of it is the spending step, not the item]` | **Mostly.** The split is the best line in the tool. Missing: "you are 800 short of the next Vitality step and it is worth +N" without having to name a candidate. |
| 3 | What does +N Spirit Power / +N% weapon damage / this tier do to the thing I actually hit with? | `ability_numbers` derivation: `base = 95 [file] → T3 upgrade +65 = 160 [file] → + 0.6 x 196.42 Spirit Power = 277.852 [wiki]` | **Yes.** The coefficient is on the page, so "+10 spirit = +6/s" is one glance. |
| 4 | How much tougher does this make me against what is killing me? | EHP per type, EHP against the measured damage mix | **Yes at the panel**, blurred by the fight average and wrong for health-gated resist (2.3). |
| 5 | Their key ability: what does it do at their build, and can I remove, block, interrupt or out-range it? | `what_answers`, `interaction`, hero card | **Yes**, the facts are there with how each is known. Too many lines around them (3.3). |
| 6 | Thresholds: does their hit clear my item's trigger, does my hit reach the execute, how long until my build-up item comes on? | Spellbreaker line; Silencer `97 hits, 12.2s of firing with every bullet hitting` | **Half.** The break-even form exists in one tool and the false-precision form in two (2.2). The Silencer build-up time is exactly right and is buried in a 700-character row. |
| 7 | Timers: my cooldown after this item, their ult's cooldown, an active's duration against it. | `Cooldown: 199.875s (base = 205 [file] → x (1 - 2.5% cooldown reduction) ...)` | **Yes.** |

That is the whole list. A good player does not compute a ten-second damage total, a number of casts per fight,
or an uptime-weighted effective health. They hold two states in their head ("with the active up I have X, with
it down Y") and judge the fight themselves.

### 3.2 The reverse: outputs with no counterpart in how a person thinks

| output (real text) | verdict |
|---|---|
| `fight total vs target: 4,010 = gun 2,786 + abilities 1,036 + items 0 + melee 187 (1 heavy melee x 248, melee_hits) [fight_s=10; ignores that shooting and casting compete for time]` | Not earning its keep. Four digits on a sum whose own caveat removes its meaning; not comparable between heroes (2.4). |
| `1.6 casts in a 10s fight [fight_s; averaged over fights of 5-15s]` and `in a fight: 314 damage (237 vs target) = largest hit (+ DoT over its duration) x 1.6 casts x 1 landing on this one target` | Not earning its keep. The cooldown (9.5 s) is the fact; "1.6 casts" is that fact made worse. |
| `in a fight vs bullet 4,796 vs spirit 4,512 (+ barriers 0, passive heals 110, deflect, enemy debuffs) [fight_s=10]` | False precision. A second EHP next to the first, 3% apart, from an assumed 2.2 Restorative Shot procs. Nine EHP rows per candidate in the long form. |
| `mix EHP +2,457 (+51%) ... [IF fight_s=10; worst end (fight_s=20) +1,561]` | Pulls the model. The first number is the one that gets quoted; the real content is "+560 health, and 7 s of +35% resists every 37 s". |
| `your EHP vs his spirit damage +2,221 (+49%) while it is on him (item stats included); +537 at the model's uptime x0.00 (= the item's own stats alone)` | Two numbers for one item that differ fourfold, the second explained by "uptime x0.00". A reader cannot use this. The facts underneath are good: 25% cut for 6 s, 97 hits to fill. |
| `DENIES silence 2.5 s ... his abilities Lightning Ball 239/s, Static Charge 191, Power Surge 91, Storm Cloud 278/s (a channel: stops a new cast; whether it ends one already channelling: not established); gets through: gun 183/s, melee` | The one clause that matters ("whether it ends a channel already running: not established") is in the middle of a list of DPS figures that decide nothing. |
| `change at low..high assumptions` column; `per 1k` on fight rows | Sensitivity analysis of a guess. `per 1k` is fine on panel rows (people do think "health per soul"). |
| `headshot 54.83 per bullet (x1.292)`, `DPS burst 480.6 (all headshots 621.2)`, `in a fight 278.6 DPS vs target = sustained with 0.25 headshots` | Five DPS figures. One (sustained, at the panel, against the target's resist) is what a person would use. |

This project has already recorded the failure mode in `AGENTS.md` ("the first coach review built two of its four
recommendations on spending-step arithmetic"). A compare row that opens with `+2,457 (+51%)` is the same trap,
built in.

### 3.3 What a reader does with each tool's output (the real moment)

All six tools were run with the "Tool arguments for this moment" of
`data/buy_tests/match3_round5/shop_000608_079.txt`, in every form. Sizes are characters of result.

- **calculator, brief (about 3,100 for five candidates).** Usable for Fortitude and Counterspell (one line
  each). The Silencer row alone is about 700 characters with eight numbers. A reader takes the first figure of
  each row and ranks by it, which the header forbids ("not ranked", "not comparable with a flat stat") and the
  layout invites.
- **calculator, default "compact" (8,200) and `detail` (6,600 for two candidates) and `full_report` (10,100).**
  Four forms of one tool. The full report is a good debugging view for a person at a terminal; as a model's
  default it is ten thousand characters to deliver perhaps fifteen facts.
- **ability_numbers (about 2,650).** The best output in the set: every value with its steps and a tag per step.
  Costs: a 386-character header, a 500-character "holder build" line, and rows like `knockback → enemy
  magnitude: blank (distance not recorded)`.
- **lookup item (2,050).** Good. **lookup hero (8,600).** Seven's Static Charge prints 13 lines of this shape,
  one per holder of debuff resist:

  ```
    not removed (wiki): Abrams 3 / Infernal Resilience — only the stun is shortened, not the 3.5 s delay before it [wiki Debuff_Resist#(section not recorded)]
    not removed (wiki): Baba 2 / Granny Long Legs — only the stun is shortened, not the 3.5 s delay before it [wiki Debuff_Resist#(section not recorded)]
    not removed (wiki): Bebop 2 / Sticky Bomb — only the stun is shortened, not the 3.5 s delay before it [wiki Debuff_Resist#(section not recorded)]
  ```

  That is one rule ("debuff resist shortens the stun, not the delay") rendered once per entity that has the
  stat. It should be one line.
- **what_answers, shop form (4,100).** The "answers in budget or owned, ranked" lines are what a player wants:
  `Colossus +35% 7s (T4, active) [pay 5,600, upgrades your Extra Health]`. The top block repeats the kit's base
  formulas even when a build was given (`Lightning Ball 75 (+0.5/SP) spirit DPS ... [T3 133.5 spirit DPS]`), so
  the reader has to do the multiplication the tool had the inputs for. Default form 5,450, detail 9,200.
- **interaction (1,100 to 1,400).** Short and honest, including "NOT ESTABLISHED: whether a silence interrupts
  an ability already channelling". It is a filtered `what_answers`.
- **opinion.** A table of contents (5,600) then a section (4,500). Does what the project's rules ask: opinion
  kept apart, labelled, on request. No change proposed.

---

## 4. The tool interface

### 4.1 What is there

```
ability_numbers : name, spirit_power, tier, weapon_damage_pct, light_melee, heavy_melee, locked, duration_pct, cdr_pct, range_pct, radius_pct, bonus_charges, charge_delay_pct, target_debuff_resist_pct, target_spirit_resist_pct, target_bullet_resist_pct, item_cdr_pct, holder_items, holder_souls, holder_level, holder_hero, holder_imbue, holder_pickups
calculator : hero, souls, level, items, pickups, candidates, ability_tiers, locked_abilities, imbue, damage_mix, target_hero, target_souls, free_slots, sell, target_tiers, target_items, attacker_items, enemy_shred, assume, brief, detail, full_report
interaction : answer, source, detail
lookup : name, kind, owned_items
opinion : page, section, find
what_answers : hero, effect, source, hero_items, hero_souls, hero_level, ability_tiers, spirit_power, budget, owned_items, detail
```

65 arguments. The definitions are 16,056 characters of JSON in every request. `ALIASES`
(`coach/tools.py:1166-1177`) holds 31 more names "a model reaches for".

### 4.2 Would I give a model this? No, for five concrete reasons

1. **One thing, four names.** A build is `items / souls / ability_tiers` (calculator, mine),
   `target_items / target_souls / target_tiers` (calculator, the enemy), `holder_items / holder_souls`
   (ability_numbers, either) and `hero_items / hero_souls / ability_tiers` (what_answers, the enemy). `hero` is
   **me** in the calculator and **the enemy** in what_answers. The alias table is the evidence that models trip
   on this: `"enemy": "target_hero"` in one tool, `"enemy": "hero"` in the next. Aliases treat the symptom.
2. **Three legends.** The calculator marks footing with `[name=value]`, `IF [...]`, `*NAME`, `worst end`,
   `not valued`; ability_numbers with `[file] [wiki] [inferred] [unknown]` per step; what_answers and
   interaction with `confirmed / (wiki) / by rule / inferred / see line`. "Inferred" means "our stacking rule"
   in one and "linked through a stat" in another. Each result opens with a 240 to 770 character header
   explaining its own legend (`KIND`, `tools.py:45-85`).
3. **Output-form flags as arguments.** `brief`, `detail`, `full_report` on the calculator, `detail` on two
   others, and `DETAIL_MAX = 2`. The model is asked to choose a verbosity before it knows what it will get.
4. **Expert overrides in the main signature.** `duration_pct, cdr_pct, range_pct, radius_pct, bonus_charges,
   charge_delay_pct, item_cdr_pct, light_melee, heavy_melee` exist so a caller can hand-feed what the holder
   build already yields. `assume` invites the model to tune the fight model.
5. **A tool that parses another tool's prose.** `_answers_at_shop` (`tools.py:708-793`) re-ranks by price by
   regex-reading the text `query.py` printed. The data was structured one call earlier.

### 4.3 Overlaps

- `interaction(answer, source)` is `what_answers(source)` filtered to one answer. `lookup(hero)` prints the same
  relations a third time under each ability.
- `ability_numbers` and the calculator's report print the same ability numbers (the calculator adds the fight
  lines); `what_answers` prints them a third way. For the same Seven build: Storm Cloud appears as
  `173` (strike, brief calculator), `278/s` (same row, deny list), and `95 (+0.6/SP) spirit DPS 7s [T2 14s; T3
  160 spirit DPS]` (what_answers).
- `t_ability_numbers` runs both number routines in one call: `calc.compute` for the holder's state, then
  `query.ability_numbers_text` for the print (`tools.py:462-554`).

### 4.4 A smaller, sharper set

Five tools. One build shape everywhere: `{hero, souls, items, tiers}`, named `me` or `enemy` or `holder`. One
legend everywhere: `[file]` the game files say it; `[rule]` a combination rule from the wiki or records;
`[unsettled]` our rule, not confirmed; and conditions written as conditions (`when ...`), never as averages.
No verbosity flags: each tool has one form, sized to be read.

The example outputs below are a **format illustration**. The numbers are the ones verified in section 2; the
layout is the proposal, not the output of existing code.

**1. `build(me, candidates?, sell?, enemy?, damage_mix?)`** — my stat panel; with candidates, what each changes.
Replaces `calculator`.

```
Venator, 29,400 souls, level 30 [file]. Panel = the game's own stat screen, nothing conditional counted.
spent: Weapon 16,000 (+86%; next 22,400 -> +100%) | Vitality 5,600 (+38% base health; next 6,400 -> +42%, 800 short) | Spirit 3,200 (+19; next 4,800 -> +38, 1,600 short)
panel: health 3,080 | spirit power 50.9 | weapon +112% | bullet 33.6 x 9.5/s | bullet resist 33.5% | spirit resist 34.3% (44.2% below half health)
effective health [rule: resists multiply; shred subtracts]: bullet 4,631 | spirit 4,503 after Seven's 8% shred | vs your deaths' mix (7/73/21): 4,730
conditional, not counted above: Berserker +7% weapon per stack, 10 max (when taking damage) | Close Quarters +20% weapon (within 15 m) | Battle Vest +22% weapon, +7% fire rate (above 65% health)
candidates (each alone; not ranked):
- Fortitude: pay 2,400 (upgrades Extra Health, no slot). health +331 = +165 item, +166 from crossing the Vitality step (38 -> 46%). spirit EHP 4,503 -> 4,988. Shares Extra Health with Colossus.
- Colossus: pay 5,600 (upgrades Extra Health, no slot). health +560 = +520 item (25% of base health), +250 from the Vitality step (38 -> 50%), -210 for the Extra Health it replaces. spirit EHP 4,503 -> 5,323. Active, 37 s cooldown: +35% bullet and spirit resist for 7 s; spirit EHP 7,701 if it is up for the whole bar.
- Spellbreaker: pay 6,400, needs your 1 free slot. health +340 = +90 item, +250 step. spirit resist 34.3 -> 46.2%. Passive, 9 s cooldown: 65% off a spirit hit over 175. Seven's hits at his build: Static Charge 184-197 clears it; Storm Cloud strike 169 (he is under 65% health) / 178 (above) is on the line.
```

**2. `ability(name, tier?, holder?, target_resist?)`** — one ability or item active, every value with its
steps. Replaces `ability_numbers`; the nine override arguments go.

```
Seven / Storm Cloud, tier 3, his build (spirit power 187.8 panel; 205.0 above 65% health with Enchanter's Emblem)
damage per second: 95 [file] +65 at T3 [file] + 0.6 x spirit power [rule] = 272.7 (283.0)
strike: 75 [file] + 0.5 x spirit power [rule] = 168.9 (177.5)
channel 14 s (7 [file] +7 at T2) | cooldown 199.9 s (205 x 0.975 [rule]) | radius 40 m
```

**3. `lookup(name)`** — the card of a hero or item as the files state it, with price path. As today, minus
the per-holder repeat lines.

```
Spellbreaker — Vitality T4, 6,400 (you pay 6,400; builds from Debuff Reducer, not owned). Passive, cooldown 9 s. spirit resist 18%, debuff resist 25%, bonus health 90 [file]. The next spirit hit over 175 is cut by 65% [text].
```

**4. `counters(target, by?, budget?, owned?)`** — what removes, blocks, interrupts or reduces a hero's kit, an
ability or an effect. `by` narrows to one item. Replaces `what_answers` and `interaction`.

```
Seven / Storm Cloud (channel, 14 s, needs line of sight [file])
interrupts: Cursed Relic [file text] | stun items (Knockdown, Crushing Fists, Lightning Scroll) [unsettled: what ends a channel is not in the files] | silence: stops a new cast; ending a running channel NOT ESTABLISHED
reduces: Spirit Resilience 30% (owned) | Colossus 35% for 7 s (pay 5,600) | Spellbreaker 65% off a hit over 175: the strike reaches 175 at 200 spirit power
```

**5. `opinion(page?, section?, find?)`** — unchanged.

**Optional sixth, off by default: `scenario(me, enemy, candidates?, assume)`** — the current fight model, for
when the coach is explicitly asked "assume a 10 second fight in which ...". Its output states every assumption
first and never appears in the same block as a fact.

That is about 20 arguments in place of 65, no aliases needed because the names do not vary, and no legend header
longer than one line.

---

## 5. The two number routines

### 5.1 What each owns

**`calc/deadlock_calc.py` `ability_props` / `ability_numbers` (597-806).** Reads the raw
`ability-cards.json` on every call. Owns: turning a build into modifiers (Spirit Power including charged-only
and imbue bonuses, weapon %, melee, boons, cooldown / duration / range / radius / charge pools and how they
stack), applying tier upgrades (add or multiply), scaling each value, and then casts-in-a-fight and fight damage
(778-805). Output: a row list consumed by `print_report`, the compare printers and
`data_tools/build_hero_sheets.py`.

**`ontology/structured/query.py` `ability_numbers` (1775-2030) and `ability_numbers_text` (2070-2109).** Reads
the built `entities.json` / `relations.json`. Takes the modifiers as plain numbers (it cannot read a build).
Owns: the per-step derivation with a provenance tag on each step, the effect rows (durations and magnitudes of
what the ability applies), and the debuff-resist exceptions from the relations. This is the text the model sees.

**A third copy.** `ontology/structured/build.py:352` selects ability damage lines with, in its own words, "the
same selection as calc/deadlock_calc.py".

### 5.2 Where they overlap

Everything arithmetic: tier upgrades, Spirit Power scaling, boon scaling, weapon and melee scaling, cooldown
reduction, duration, range, radius, charges. The tool call runs both: the calculator to get the holder's state,
then the query routine to recompute the same values and print them (`tools.py:462-554`).

They are held together by `structured_crosscheck` (`deadlock_calc.py:2483-2526`: 360 ability states, 1,686
fields, 0 differ today) and by `test_numbers_agree_with_calculator` and
`test_weapon_and_melee_scaling_agree_with_calculator` (`ontology/structured/test_interactions.py:453, 489`).
The crosscheck runs at level 1 with four fixed items at tier 0 and tier 3, so it compares timers and
Spirit-Power lines; boon-scaled lines and anything depending on a real build are covered only by the two named
tests on a handful of abilities.

### 5.3 The cleanest single home

One kernel that takes `(card values, tier, state)` and returns `(value, steps)` where each step is
`(operation, operand, tag)`. It belongs on the ontology side (`ontology/structured/`, next to the entities it
reads), for three reasons: the tagged derivation is the product the model reads and it already lives there; the
ontology is meant to stand alone as the public piece, so it cannot depend on the coach's calculator; and the
built entities already carry the card values with their sources, so the raw-card re-read in the calculator and
the selection copy in `build.py` both disappear.

The calculator keeps what only it can do: build to state (which items give what, how the pools stack, the
`UNSETTLED` rules for that). Then `calc.ability_numbers` becomes "state from the build, call the kernel", its
own arithmetic (about 140 lines, 634-776) goes, `structured_crosscheck` (44 lines) goes, and the agreement
tests become a single test that the calculator's rows equal the kernel's by construction.

I am moderately, not fully, sure of the direction. The alternative (kernel in `calc/`, ontology imports it) is
less code to move today, because the stacking settings already sit at the top of `deadlock_calc.py`. It loses
the stand-alone ontology. Either is better than two.

---

## 6. Proposal

### 6.1 Keep as is

- `Data` loading, levels, prices, slots, components, sale rows, shared-component lines.
- The stat panel (`compute` phases 1 and 2) and `calc/record_check.py`. This is the only part validated against
  measurement; protect it.
- Spending steps, and the "of which the step, not the item" split.
- Stacking rules and the `UNSETTLED` list, with their tags.
- Ability numbers with tagged derivations.
- `ontology/structured` relations and the answer modes (confirmed / wiki / by rule / inferred).
- `--selfcheck` (line accounting, tooltip checks, 145 damage lines).
- `opinion`.

### 6.2 Change in the default path

- Every default number is the panel. Conditional lines are printed as conditions with their full "when on"
  value, not multiplied by a share.
- Health-gated resist uses the exact two-halves formula (2.3).
- Thresholds are printed as break-evens ("reaches 175 at 200 Spirit Power; he is at 187.8, or 205.0 above 65%
  health"), never as a verdict from an averaged state.
- An enemy build is evaluated at its panel, with its conditional items listed.
- Add "souls to the next step and what it gives" per category.

### 6.3 Move behind an explicit `scenario` switch

`item_models.py` as a whole (the fight averages), `ASSUMPTIONS`, `compute` phase 3, casts and fight damage,
the fight total, "EHP in a fight", `analyze_candidate`'s low / high re-runs, `cut_words`' uptime row, the
numeric half of `deny_words`. They stay runnable (`calculator --scenario`, tool `scenario`) and stay out of
every default result.

### 6.4 Delete

- Two of the three compare printers and the `brief` / `detail` / `full_report` switches in the tool (keep the
  full report on the command line for people).
- The alias tables, the nine override arguments of `ability_numbers`, `assume`.
- `interaction` as a separate tool; the per-holder repeat lines on hero cards.
- `_answers_at_shop`'s text parsing (use `answers_for_hero_rows`, which already returns rows).
- One of the two ability-number routines and the crosscheck between them.
- After the buy tests have been re-run with the scenario off and nobody misses it: the scenario module itself.

### 6.5 Line count, before and after

| part | before | default path after | kept behind the switch |
|---|---|---|---|
| `calc/deadlock_calc.py` | 2,856 | ~1,750 (data 110, settings 230, maths 180, panel compute 260, ability state 70, compare facts 250, one printer and report 300, self-checks 230, main 120) | ~450 moved to `calc/scenario.py` |
| `calc/item_models.py` | 1,608 | ~450 as a table of conditional lines (item, line, channel, condition text) | 1,608 unchanged until deleted |
| `coach/tools.py` | 1,256 | ~750 (five tools, one build shape, no aliases) | scenario wrapper ~40 |
| number routine in `query.py` (1720-2110) | ~390 | ~300 as the single kernel plus its text | 0 |
| **total** | **~6,110** | **~3,250** | ~2,100, then 0 |

`calc/record_check.py` (399) and the rest of `query.py` (about 1,960) are untouched.

### 6.6 Order of work, each step verifiable alone

| # | change | size | what protects it |
|---|---|---|---|
| 1 | Exact two-halves EHP for health-gated resist | ~15 lines | `--selfcheck`; `CalculatorTests.test_resist_and_shred_stack_separately`; add one test with the Bebop case (3,706). Panel untouched, so `RecordCheckTests` must not move. |
| 2 | Threshold lines as break-evens; evaluate the enemy at panel and at "conditions on" | ~40 lines in `enemy_spirit_hits` and `query.py` ~1161 | rewrite `test_spellbreaker_reads_enemy_hits`; `test_silence_vs_channel_interaction` unchanged |
| 3 | Default report and compare rows use the panel; conditionals listed as "when on" | print-side only, ~150 lines | `RecordCheckTests.test_agreement_does_not_regress` (panel must be identical); `SheetToolAgreementTests.test_every_upgrade_total_agrees`; `test_selfcheck_*` |
| 4 | Fight model output only under `--scenario` / tool `scenario` | flag plus moving print blocks | `CalculatorRound6Tests` and `CalculatorRound7Tests` move to the scenario (they pin fight-model wording: `test_low_end_never_above_headline`, `test_cut_and_deny_items`, `test_silencer_debuff_and_denial_against_seven`, `test_melee_counted_and_family`) |
| 5 | Re-run the round-5 buy tests with the scenario off; compare the answers | no code | the buy tests themselves; this is the decision point for deleting the scenario |
| 6 | One ability-number kernel | ~-180 lines net | `test_numbers_agree_with_calculator`, `test_weapon_and_melee_scaling_agree_with_calculator`, `AbilityNumbersTests` (5 tests), `SheetToolAgreementTests`; then drop `structured_crosscheck` |
| 7 | One build shape and one legend across tools; merge `interaction` into `counters`; drop aliases and form flags | `tools.py` ~-500 | `ToolTests.test_every_tool_labels_its_kind`, `test_bad_inputs_are_readable_errors`, `test_definitions_are_deterministic`, `ToolLoopTests`; the `test_gap_report_calls*` tests assert output strings and must be rewritten, not kept green |
| 8 | Item models to a table of conditions; delete the scenario if step 5 said so | ~-1,600 | `--selfcheck`'s "0 unaccounted lines" is the guard that every item line is still classified |

A warning about the tests. All four suites pass today (29 + 25 + 24 tests, `--selfcheck` 0 failures). But a
large share of `eval/test_coach_tools.py` is `assertIn("some phrase", output)` written after each round of gap
fixes. Those tests protect the wording that grew, not the numbers. Steps 3, 4 and 7 will turn them red by
design. The tests that protect truth are the record check, the selfcheck, the sheet agreement, and the two
calculator-agreement tests; keep those green at every step and rewrite the rest.

### 6.7 Is the current scope defensible? The case for it, and why I do not accept it

The case: items with actives and stacks are a real part of a buy, a panel shows nothing for them, and seven
rounds of test coaches asked for numbers on exactly those. The fight model always states its assumptions, and
the low / high range was added so nobody mistakes it for a fact. All true.

Why it still fails the owner's test:

- The request it answers is "give me a number for this", and a coach will always ask for that. Each round
  bought the next round's gap list: the log's baseline bugs were the fight model's own (Metal Skin +58,489 EHP,
  an uptime of 273%, one extra cast = +111%).
- The label does not stop the pull. The row leads with the number; the tag follows.
- It leaked into fact lines (1.3) and produced one false verdict (2.2) and one understated item (2.3).
- Nothing in it has been measured. The panel has 324 samples behind it; the fight model has none, and the
  records to check it (damage dealt per fight) are not something the project collects.
- The alternative costs nothing in honesty and little in usefulness: "+35% resists for 7 s every 37 s; with it
  up your spirit EHP is X, down Y" is what a player says, and the model is trusted "like a smart person" to
  weigh it.

---

## 7. What I am unsure about

- **Wiki rules** (shred subtracts after stacking; resists multiply; cooldown reduction multiplies): taken as
  given. Not checkable from the files and the wiki was not fetched.
- **`WEAPON_SCALED_ABILITY`**: inferred, and the two scale types are treated as one. If the additive form is
  wrong, every Venator ability number is wrong by a factor. A sandbox test of one Grenade at two weapon-damage
  values would settle it.
- **Spellbreaker's 175**: before or after the victim's resist, and whether per-second damage counts. Section 2.2
  holds either way (the averaged state is not a real state), but the right break-even depends on it.
- **How the below-50% resist combines** with the item's base resist (added: 45%; multiplied: 40.5%). The tools
  disagree with each other.
- **Line estimates** are from function spans, good to roughly 15%.
- **Whether the model answers worse without the fight numbers.** I believe not, but that is step 5's job to
  measure, and it is why I order the switch before any deletion.
- I read the round-1 baseline and the headings of rounds 2-7 of `logs/2026-12-13_tools_gaps.md`, not every entry;
  and about a fifth of the 137 item models line by line, the rest by pattern.
