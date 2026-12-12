# 2026-12-12 hero sheets (data_tools/build_hero_sheets.py -> ontology/heroes/)

Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` (aliased `$py` below).

## Read
- AGENTS.md (v1 naive-first rules), calc/README.md, calc/deadlock_calc.py (compute(), abilities(), Data,
  CORE_KEYS; selfcheck), out/heroes/haze.md, ontology/build_corpus.py (how ability text is cleaned).
- ontology/mechanics/effects.md (tables: `| source | type | owner | ... | tag | note |`, one `##` per effect),
  removal_and_immunity.md (item table + "What gets through each defensive tool" table),
  channels_and_interrupts.md (playable-hero channel table).
- `json/hero-data.json` hero_haze: Weapon block has DPS / SustainedDPS, LevelScaling, SpiritScaling,
  BoundAbilities 1-4. `json/ability-cards.json` hero_haze slot 1 and 4: Headers (AbilityCooldown,
  AbilityDuration, Radius, AbilityCastRange...), Info1 Main.Props/Alt with Scale {Type: spirit}, Upgrades list.

## Plan
- Import deadlock_calc as a module. Gun/HP numbers from compute(D, hero, [], boons). Ability damage from
  compute()["abilities"]. For "+10 SP" and "+10% weapon damage" inject two zero-cost fake shop items
  (TechPower 10 / BaseAttackDamagePercent 10) into D.shop/D.icards, so the calculator's own rules apply
  and the investment bonus does not move (cost 0).
- Three match points: start = level 1 (0 boons), mid and late by soul count via D.boons_from_souls.

## Steps and results
1. Exploration scripts (scratchpad, not kept): dumped every hero's calc damage rows at 16 boons, T0, with
   card headers. Findings:
   - 45 heroes in calc's filter, including "Silver (Transformed)" as its own entry (no separate base list).
   - Damage rows mix per-cast hits, per-second (key ends in DPS / contains PerSecond), and count-dependent
     values (PerBullet, PerStack, PerMeter, PerChain, PerRocket, PerBite, PerProjectile; or a prop Title like
     "On Bullet Hit", e.g. Celeste Light Eater Info2 "Damage 15 + 0.34 SP" per bullet hit).
   - Several abilities only have weapon-scaled damage (calc lists them as not modelled): Rat King Scrap
     Grenade / ult, Venator Consecrating Grenade / Gutshot / Ira Domini, Haze Fixation, Deadman Danny parts.
   - Passive abilities (no AbilityCooldown header): Infernus Afterburn, Haze Fixation, Mirage Djinn's Mark,
     Mina Love Bites, Graves Essence Theft, etc.
   - Localization `<ability>_quip` exists for only 106 of 180 abilities, so the plain-words line uses the
     cleaned `<ability>_desc` instead.
   - Ability points: soul-unlock-data.json rows with AbilityPoints; 4 ability unlocks at 0/500/1400/3200.
     Points by 3,200 souls = 4, by 10,100 = 13, by 32,100 = 27 (tier costs 1/2/5 assumed [inferred]).
     So match points: start 3,200 souls tiers 1,1,1,1; mid 10,100 tiers 2,2,2,2; late 32,100 tiers 3,3,3,2.
   - Grep for upgrade tier costs in json/: only `AbilityPointsCost` on NPCs and the AbilityPoints sound entry
     in generic-data.json. The 1/2/5 cost is not in the files: tagged [inferred].
2. Wrote data_tools/build_hero_sheets.py. Run: `& $py data_tools\build_hero_sheets.py` (well under 1 s).
   First run: 45 pages + README. Labels hybrid 17, spirit 7, gun 19, utility 2 (Haze, Solomon).
3. Hand-check Haze (first pass) found:
   - Haze labelled "utility": wrong. Her ult (Bullet Dance: +25% fire rate, +7 bullet damage) and Fixation
     boost her own gun, which the calculator ignores. Fix: detect "boosts own gun" props (Type bullet_damage /
     fire_rate, value > 0, minus slows/debuffs/summons) and block the utility label when any exist.
   - "Silence vs channels" row of the removal table was keyword-matched as a defensive tool ("letting Sleep
     through"). Fix: skip that row.
   - Charges line said "0 charge(s)" when the card has no AbilityCharges header. Fix: default 1.
4. Solomon at 0% rotation: his damage props (Setup Bishop ImpactDamage 70 + 2.0 SP, Rook Battery 50 + 0.9,
   Develop Queen 120 + 1.6) have no `Type: tech_damage`, so calc's abilities() skips them. Scan of all heroes:
   the same gap hits Holliday Crackshot (typed bullet_damage, 55 + 0.9 SP). Fix in this script (calc left
   untouched): add props named Damage / ImpactDamage / ExplosionDamage / StompDamage with a spirit scale and
   Type None or bullet_damage, same arithmetic, marked on the page. Labels after: no utility left (rule
   documented as firing for 0 heroes).
5. Hand-check Celeste found:
   - Dazzling Trick "Barrier Damage 50%" vanished (tech_damage type with % unit: calc skips it, and my
     "other stats" filter dropped every tech_damage prop). Fix: other stats drop only props shown as damage
     rows; percent-damage props are listed as not modelled.
   - Shining Wonder bounces 8 times; only one hit was counted silently. Fix: note `(Max)Bounces` props.
     First version of that regex also caught Holliday "Extended Duration from Bounce Pad": tightened.
   - Shining Wonder channel is 9999 (held). The "staying uninterrupted" rule fired on it as "∞ s". Fix: rule
     only counts finite channel times >= 2 s.
   - Zero-valued placeholder props ("Fire Rate 0", "Buff Duration 0s") cluttered other stats: dropped.
   - Checked [file] numbers vs hero-data.json / ability-cards.json: HP 655, regen 1, move 6.2, stamina 4,
     bullet 18.72, 1.7241 shots/s, clip 8, reload 2.0, crit bonus -25% (calc headshot x1.4875); Light Eater
     T2 cd 20-10 = 10; Radiant Daggers T2 125 + 0.63 x 17.6 = 136.1; Shining Wonder T2 215 + 1.05 x SP: all
     match. Tooltip lines match localization `_desc` / `_tN_desc`.
6. Hand-check Infernus: HP 785 (+41/boon), 5.72 x 9.5238/s, clip 27, reload 2.25, SP 1.1/boon; Napalm 40 +
   0.6 SP, cd 25; Flame Dash 30 DPS + 0.7 SP, T1 cd -12, T2 +20 DPS; Afterburn 14 DPS (+16 at T1), passive;
   Concussive Combustion 125 + 0.975 SP, +100 at T1, T2 cd -65. +10 SP on the rotation = 6 + 21 + 9.75 =
   36.75, page says 36.7. All match. Known weakness left in: Flame Dash DPS uses the 3 s dash Duration
   header, while the trail lasts 4 s (5 s at T2); which one a target really sits in is unknown.
   Haze: 695 HP, 5.26 x 9.5238, clip 25, reload 2.35, Sleep Dagger 65 + 2.2 SP cd 30, Smoke Bomb cd 33 /
   8 s, Bullet Dance cd 165 / 3.5 s; ranks checked against a sorted dump (move 8.2 ties 1st with Yamato
   and Holliday; HP 785 ties 6th). All match.
7. Mid-shares dump showed DoT durations dominating: Seven Lightning Ball had no total (its duration is a
   `MaxLifetime` prop); after adding *Lifetime, McGinnis Mini Turret got 41 DPS x 35 s = 1,449 and Bebop
   Hyper Beam 312 DPS x 11 s. Fix: cap every DoT duration at the 10 s gun window. Final labels: gun 19,
   hybrid 19, spirit 7, utility 0. Added a "rotation without ultimate" column (ults decide most spirit labels:
   Bebop, Seven, Baba, Nurse Harrow, Warden).
8. Final run: 45 hero pages + README.md in ontology/heroes/.

## Still weak (not fixed, by choice: naive v1)
- Rotation ignores weapon-scaled ability damage (Rat King 0%, Venator, Deadman Danny), per-hit/per-stack
  damage, bounces and multi-target hits. README index has a "not counted" column naming them.
- Section 4 answers are a keyword match on removal_and_immunity.md; e.g. "Debuff Reducer" matches "Stun" in
  its gets-through text (printed verbatim so the reader can see it).
- Effect rows only exist where effects.md has them; that page's own hand classification is about +-2 per type.
