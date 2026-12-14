# deadlock_calc: item and ability maths

Stdlib Python (`deadlock_calc.py` plus `item_models.py`). It loads the game files (build 6913) and prints, for a
hero, a soul count and an item list:

- **Gun:** bullet damage, headshot, fire rate, clip, reload, burst / sustained DPS, falloff, DPS vs a target
  after its resist and your shred, and **gun DPS in a fight** (headshot rate, resist-ignoring bullets, bullet
  procs such as Tesla Bullets, Mystic Shot, Headhunter, Lucky Shot, Express Shot, Mercurial Magnum).
- **Abilities, responding to the build:** per ability, cooldown (after cooldown reduction, including imbued and
  ultimate-only sources), charges and time between charges, cast range, duration, every timer on the card
  (stun, slow, lifetime...) with "not extended by duration items" where the card has no duration marker, the
  timer **on the target after its debuff resist**, uptime (duration / cooldown), casts in a fight, each damage
  line as base + coefficient x Spirit Power, and damage in a fight vs the target.
- **Item damage in a fight:** Toxic Bullets, Mystic Burst, Tankbuster, Decay, Scourge, Alchemical Fire, Torment
  Pulse, the active nukes (Cold Front, Arctic Blast, Silence Wave, Phantom Strike...), Spirit Burn, Lightning
  Scroll, Focus Lens; plus damage to other enemies (Ricochet, Tesla jumps, Mystic Reverb), kept separate.
- **Defence:** max health, regen, resists, debuff resist, lifesteal, effective HP; and **EHP in a fight**,
  adding barriers (Grit, Ward, shields, Kevlar...), heals (Headhunter, Healing Nova, Medic Bullets...), bullet
  immunity (Metal Skin), deflection (Plated Armor), and what you do to the enemy's damage (Inhibitor,
  Juggernaut, Rusted Barrel, Silencer).
- `--compare`: each candidate in turn, the change to every number above (ability cooldowns, durations,
  uptime, damage per ability included), per 1,000 souls paid, the investment step it crosses, the item's
  effects with their assumptions, the change at the low and high end of those assumptions, one "no number
  for:" line (movement, stealth, crowd control, help to teammates...) and the unsettled rules it touches.

Per-item notes (what each line becomes, with which assumption, and what has no number): `MODEL_NOTES.md`.
Formulas and sources: `ontology/mechanics/formulas.md`, `timers.md`, `wiki_lookups.md` section 13.

```powershell
$py = "C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe"
& $py -I calc\deadlock_calc.py Seven --souls 18000 --items "Extra Spirit" "Mystic Burst" "Extra Charge" --tiers 1,2,1,0 `
      --imbue "Duration Extender:2" --target Haze --target-items "Debuff Reducer" `
      --compare "Superior Cooldown" "Duration Extender" "Improved Spirit"
& $py -I calc\deadlock_calc.py Haze --souls 20000 --items "Swift Striker" "Extended Magazine" "Headshot Booster" `
      --target Abrams --target-items "Bullet Resilience" --compare "Toxic Bullets" "Tesla Bullets" "Headhunter"
& $py -I calc\deadlock_calc.py --assumptions     # the assumption table
& $py -I calc\deadlock_calc.py --item-notes      # per-item notes (source of MODEL_NOTES.md)
& $py -I calc\deadlock_calc.py --selfcheck
```

Options (old ones unchanged): `--souls N` or `--level L`; `--items`; `--compare`; `--tiers a,b,c,d`;
`--range M`; `--target-bullet-resist`, `--target-spirit-resist`, `--target-crit-reduction`; `--barrier N`;
`--data` / `--api` / `--sheets`. New: `--target HERO [--target-souls N] [--target-items ...]` (the target's max
HP, resists, debuff resist and headshot reduction come from the calculator; explicit `--target-*` flags win),
`--target-debuff-resist PCT`, `--target-hp N`, `--imbue "Item:slot"`, `--assume name=value` (repeatable),
`--assumptions`, `--item-notes`.

## Facts, assumptions and unsettled rules are printed apart

- **Facts** come from the cards: every number an item or ability line contributes is read by its key, with its
  Spirit Power and per-boon scaling.
- **Assumptions** are about how a fight goes (fight length 10 s, 25% headshots, half the fight above 65% HP...).
  They live in one table, `ASSUMPTIONS` at the top of `deadlock_calc.py`, each with a default, a low and a high
  end. Every number that depends on one is printed with `[name=value]`; `--compare` adds the change at the low
  and high end. Change any with `--assume fight_s=20 hs_rate=0.4`.
- **Unsettled rules** (no file value, no wiki statement) stay named settings at the top of the script, listed
  in `UNSETTLED`. A number that passes through one is marked `*NAME`, and the report ends with the list.
  Rules the wiki settled on 2026-12-13 are tagged `[wiki]` there and are not flagged: several duration / CDR /
  range sources combine as 1 - prod(1 - x); lifesteal the same way; Boundless Spirit's % multiplies total SP;
  ability CDR does not touch items (Transcendent Cooldown's item CDR does) or time between charges; bonus
  charges need a charged ability; debuff resist shortens durations, not delays; Ability Duration also lengthens
  item effects (except fixed-total heals).

Two views of the target's resist: "after shred" assumes every shred you own is on the target (the old meaning,
used for "sustained DPS vs target"); "fight average" multiplies each conditional shred by its uptime
assumption and is used for every "in a fight" number.

Enemy shred on you (2026-12-13): `--attacker-items ...` (the items of the enemies hitting you) and/or
`--enemy-shred bullet=10,spirit=8+10` lower your own resists before effective HP, by the settled rule (resists
multiply, shreds multiply separately, then subtract [wiki: `ontology/mechanics/wiki_lookups.md` section 2]).
With `--target` and `--target-items` but no attacker flag, the target's items are used as the attacker's and the
note says so; with neither, the report says "enemy shred on you: NONE ASSUMED". Item shred uses the item models'
fight averages (`shred_of()`); hero abilities' shred (Slice and Dice) is not modelled: give it as a figure.
In `--compare`, a candidate that gives immunity (Metal Skin, Ethereal Shift) is flagged on its row with the
seconds in words and is not ranked against resist on EHP, which cannot price seconds.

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

## Checked against match records (`record_check.py`, 2026-12-13)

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

For an imbued ability, trust the calculator's per-ability Spirit Power (`ability_numbers` prints it as stat
panel + conditional average + imbue), not the record's `tech_power`, which never contains the imbue.

## What is still not a number

- Movement, stealth and vision, aim (bullet speed, zoom), regen out of combat, souls and economy, NPC-only
  stats, crowd control (stuns, slows, silences: their durations are printed, their value in a fight is not),
  help to teammates, removing or blocking enemy effects (Dispel, Unstoppable, Spell parry), damage that
  depends on what the enemy does (Return Fire, Witchmail, Rebuttal's return), Cheat Death. Each item's line
  says which of these it has.
- Weapon-scaled ability damage (Venator's grenade, Gutshot and ultimate, Rat King, Deadman Danny, Haze's
  Fixation): counted as base + k x bonus weapon damage % (items + Weapon investment, conditional items averaged),
  the same form as Spirit Power; unsettled rule `WEAPON_SCALED_ABILITY` (the wiki says these scale on bonus
  weapon damage only; the files give k, not the formula). Melee-scaled lines (Bebop, Drifter, Calico, Viscous,
  Billy, Silver, Yamato): base + k x the hero's light or heavy melee, rule `MELEE_SCALED_ABILITY`. Not modelled,
  and said on the row: Kinetic Carbine's base-weapon scaling (`weapon_power`) and healing-scaled lines.
  Per-second ability damage with no duration on the card (Lightning
  Ball): printed, not in the fight total (time on target unknown).
- Shooting and casting compete for time; the fight total adds them anyway and says so.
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
