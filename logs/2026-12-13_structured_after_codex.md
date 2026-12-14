# 2026-12-13 Structured ontology after the Codex red team

Job: fix `ontology/structured/` where `ontology/REDTEAM_codex.md` showed it wrong, at the source (build
scripts, query.py). Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe -B -X utf8`.
Baseline JSON copied to `data/scratch/` (gitignored) before the first rebuild.

Start: `test_interactions` 23 OK; `eval.test_gameplay_regressions` 24 tests, 16 FAIL.

## Actions and outcomes

1. **Upgrade operations.** Checked every ability-cards.json upgrade entry for `Multiply` or a 0 scale
   (one-off script over `Upgrades`): 12 entries. Baba's Brew T3 (4 fields: value and spirit x1.3333, silence
   and shred value x1.3333), Apollo Flawless Advance T3 (3 fields: value +, spirit x1.15), Lash Ground Strike T3
   (2 fields: value x2.2, spirit +), melee x0 on Drifter Rend T3, Billy Bashdown T3, Viscous Puddle Punch T3.
   New `ontology/structured/upgrade_ops.py` (`apply`, `describe`, `value_at`), same operations as
   `calc/deadlock_calc.py` lines 610-624. Used in `build.upgrade_rows` (changes now carry `op` and the scale's
   own `op`, x0 kept), `build.timing_rows`, `build.upgrade_scaling` and `ability_effects.effect`
   (`value_at`, `coefficients`). Rebuild: Brew and zero-scale regression tests pass (11 failures left).
2. **Modifier markers with Scale.Value 0.** Scanned all hero cards for timer markers with value 0: Card Trick
   cooldown, Lil Helpers cast range, Naptime channel, Arctic Beam BeamSplit, Scrap Grenade BigExplosionRadius.
   `timing_rows` and `ability_effects.scale_types` now ignore a 0 marker; the timing row keeps it as
   `scales_off`. Same bug exists in `calc/deadlock_calc.py:ability_props` (adds the marker type whatever the
   value): reported, not edited.
3. **Units on timing rows.** `timing_rows` stores `unit` from `english.json <Field>_postfix`. Display type
   `cast` covers counts, percentages and seconds (Afterburn `BuildUpBulletPercentPerHit` postfix "%").
4. **Percent units.** `ability_effects.effect` and `item_effects.mark` now store the source `field` (and
   `duration_field`) on each row. New `build.check_units`: a field whose `english.json _postfix` is "%" must
   keep a % unit, else the build stops. First run listed exactly the audit's four (Bloodscent
   WeaponDmgPerIsolationKill, Essence Theft MaxStolenAttackDamage, Assassinate WeaponDamageBonusPerKill,
   Mercurial Magnum BulletsBonusMagicDamage "Base Bullet Damage %"). Fixed the units. Reverse scan (unit "%" but
   another postfix): Crimson Slash HealMaxHealth ("% of Max Health", set unit "% max HP"); Indomitable
   CooldownReductionOnProc postfix "s" but tooltip `upgrade_upgrade_auto_cleanse_desc` says "%": kept % (tooltip),
   source conflict noted. `query.ability_numbers` property units now come from the postfix
   (`_timing_unit`), not the display type: Afterburn buildup reads %.
5. **graph_for**: `confirmed_on` / `exception_for` edges carry the wiki entry's `at_tier` (Power Surge T3).
6. **Knockdown two phases.** item-data `upgrade_target_stun.StunDelay` 2, `StunDuration` 0.5. New effect
   `delayed_stun` (debuff) with the 2 s countdown; the wiki confirmed entry for Knockdown is scoped to it
   (`effect: effect:delayed_stun`); the stun keeps the wiki exception. `interaction("Dispel Magic","Knockdown")`
   now shows confirmed (wiki) on the countdown and not removed (wiki) + activation blocked on the stun.
7. **Sticky Bomb attachment.** `citadel_ability_sticky_bomb_desc` "Attach a bomb that explodes after a delay";
   ability-data `FuseTime` 3.5. New effect `attached_bomb` on the enemy; wiki entry scoped to it, note "the bomb
   drops to the ground; whether it still explodes there is not stated" (§1 says only that it falls).
8. **Plated Armor branch.** item-data `DeflectionPercent` 30, `BulletProcDeflectionPercent` 50; tooltip "either
   deflect ... or prevent all on-hit effects". The two file rows now carry their own condition. wiki_facts rows
   may name `branch`: build copies `chance_pct` and `condition` from the holder's own file row (no number typed
   in the wiki file). Light Eater answer: Plated Armor blocks, 50% chance, "stops the bullet's on-hit effects".
9. **_modifiers rewritten** (`interaction` for timer/reach/charge/reset tools): a reset only for
   cooldown_reset / charge_restore; stat bonuses list the card fields carrying the marker (timing rows),
   "no effect" lines for markers set to 0 and for abilities with no such field (Extra Charge on an uncharged
   ability, wiki §13.1); item-only halves skipped on abilities; item targets get the wiki §13.3 rules (Ability
   Duration lengthens item durations except fixed heals; ability CDR does not reach items). Extra Charge and
   Rapid Recharge bonus charges got `ability_scope: all`. Countdowns (Static Charge delay, Knockdown countdown,
   Sticky Bomb fuse): whether duration items lengthen them is reported as not stated.
   After 1-9: regressions 24/24 OK, test_interactions 23/23 OK.
10. **Damage units name the damage type.** Every ability damage row whose card field has display type
    `tech_damage` now says "spirit DPS" (Storm Cloud, Powder Keg, Entangling Thorns, Mini Turret, Combo,
    Bookwyrm, Serrated Knives were plain "DPS"). test_interactions' Seven card assertion updated to
    "95 (+0.6/SP) spirit DPS".
11. **Missing connections.** `_counters`: melee damage -> bullet resist (inferred, note wiki §2: bullet resist
    reduces melee, a bullet immunity does not); periodic damage / damage over time / bleed -> spirit resist or
    bullet resist by the source's unit. Periodic damage on enemies now counts as a threat. Only stat grants that
    are effects (Spirit Resilience's spirit resist, Last Stand) are listed, not every item's small innate resist
    (tried first: 17 innate lines on Affliction, and Dispel Magic showed up as an answer to an ultimate).
    `_hero_facts` includes the hero's own healing, so anti-heal shows on Abrams' Siphon Life / Infernal
    Resilience. Rule rows may now be confirmed (wiki) on an effect the rule class does not cover, only when the
    wiki entry names that exact effect (Dispel vs Flame Dash / Siphon Life periodic damage: "one damage tick").
    questions.py Storm Cloud case updated: it expected "Interaction unknown"; it now gets spirit resist rows,
    still no cleanse (Dispel / by rule / removes still must not appear).
12. **Answers that cannot be used when needed.** `_locked_out`: the answer's own "cannot activate while" list
    (Dispel, Unstoppable vs stun/sleep), or a source that item-locks in the same cast (Cursed Relic,
    `upgrade_glitch_desc` "preventing item usage") against a self-target active item. Removes are dropped;
    blocks get "activate before it lands". interaction() shows "activation blocked" for Dispel vs every
    Cursed Relic effect.
13. **Removal not established.** New `removal_note` on facts that keep being reapplied or are permanent
    stacks: Hunter's Aura (aura while in range), Alchemical Fire shred (zone), Glass Cannon, Trophy Collector,
    Leech Therapy permanent regen / fire rate, Assassinate bonus, Love Bites permanent. Removal rules no longer
    answer them "by rule" (a wiki row naming the pair would still count); interaction() says "unknown" with
    the reason.
14. **Short answer lines keep their gate.** hero_answer_lines adds the chance (Plated Armor 50%) and the first
    clause of the answer's condition; the debuff-resist line shows "Blood Tribute 8%, Blood Tribute 35% while
    toggled, Frenzy 40% below 50% HP".
15. **Compact card lines keep their condition** (wall for Shoulder Charge's stun, Infernus-only Napalm amp,
    Arctic Beam "maximum after sustained beam"), skipped when the duration note already says it. Sizes went
    over the old cap: Nurse Harrow 2220, Rem 1964, Apollo 1866 (cap 1852); truncating conditions to 40-60
    chars saved under 70, so the cap in test_interface was raised by 400 with the reason written there.
16. **Kit additions from text.** Ice Path T1 "+2m Move Speed and +35% Bullet Resist for Kelvin" (ability_icepath
    _t1_desc): the ally row stays 2 m/s (`later_tiers=False`), a self row T1 4 m/s. Quantum Entanglement alt
    cast brings nearby allies (`citadel_ability_void_sphere_desc`): ally teleport row. Aura of Suffering:
    "ramps up to this maximum while channeling", duration "while in the aura during the channel"
    (ability_frank_painaura_desc). Periodic damage without a duration reads "per second while exposed", not
    "instant".
17. **Upgrade-only header timers.** Vyper Slither T3 adds `AbilityCooldown 8` (no base cooldown): timing row
    with base 0, compact "cd none, T3 8s". Found by the agreement test.
18. **Agreement test** `test_numbers_agree_with_calculator`: every ability, tiers 0-3, SP 0/22/80, no items;
    damage rows by card field, item-marked durations, cooldowns. 4,434 comparisons, 0 differences.
    ability_numbers effect rows now carry `field`.
    After 10-18: test_interactions 24/24 OK, regressions 24/24 OK.
19. **Pages and checks.** build_hero_sheets.py effect lines put the coefficient on the number
    ("12 (+0.13/SP) spirit DPS", was "12 spirit DPS +0.13 x SP"); legend mentions `/SP`. Regenerated
    ontology/mechanics/effects.md (102 effects, 364 answers) and 45 hero pages (1005+/714-; Baba's Brew T3 burn
    15.9996 was 13.3333, silence 3.6666 was 4.0833). `calc/deadlock_calc.py --selfcheck`: failures 0.
    `live/coach_live.py --hero Celeste --dry-run --replay data/screens/tab_124302_024.png`: ran, ~29.4k system
    tokens; the prompt carries "Unstoppable blocks (activate before it lands)" and "Blood Tribute 35% while
    toggled". README (structured) updated with the new fields. Final: both modules 48/48 OK; rebuild
    deterministic (test_build_out_is_deterministic).
Not done: Mercurial Magnum's charged hit (60 + 0.16 SP) and 14 s charge-up as their own rows; Silver forms;
Rem's self-cast redirect consequences; HP-threshold items beyond Frenzy; stacking and CC diminishing rules.
Calculator bug reported, not edited: calc ability_props adds a timer marker whatever its Scale.Value, so Card
Trick's cooldown etc. would respond to CDR there (the agreement test runs without items, so it does not see it).
