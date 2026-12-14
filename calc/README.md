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

## What is still not a number

- Movement, stealth and vision, aim (bullet speed, zoom), regen out of combat, souls and economy, NPC-only
  stats, crowd control (stuns, slows, silences: their durations are printed, their value in a fight is not),
  help to teammates, removing or blocking enemy effects (Dispel, Unstoppable, Spell parry), damage that
  depends on what the enemy does (Return Fire, Witchmail, Rebuttal's return), Cheat Death. Each item's line
  says which of these it has.
- Weapon-scaled ability damage (Fixation, Chimera...): scales on bonus weapon damage only [wiki], the
  per-ability formula is not in the files. Per-second ability damage with no duration on the card (Lightning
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
- **T6 Hidden stats (COUNT_HIDDEN_STATS).** Buy Improved Spirit: does max health rise by 75? Buy Refresher: do
  the resists rise by 15 / 14? Witchmail: do cooldowns drop by 7%?
- **T7 Intensifying Magazine (INTENSIFY_RAMP).** Fire 1, 2, 3 s and read the bullet number: linear ramp?
