# Interaction audit · build 6913

487 entities (ability × 180, effect × 106, hero × 45, item × 156), 2138 relations and 28 general rules.

[Interaction questions](#interaction-questions) · [Review decisions](README.md#review-decisions) · [Six reference cards](#six-reference-cards)

| Relation | file | text | inferred | wiki | Total |
|---|---:|---:|---:|---:|---:|
| applies | 243 | 678 | 6 | 10 | 937 |
| blocks | 0 | 17 | 1 | 2 | 20 |
| does_not_block | 0 | 0 | 0 | 5 | 5 |
| has_ability | 180 | 0 | 0 | 0 | 180 |
| ignores | 0 | 0 | 0 | 3 | 3 |
| not_triggered_by | 0 | 0 | 0 | 1 | 1 |
| reduces | 39 | 6 | 0 | 0 | 45 |
| removes | 0 | 8 | 0 | 0 | 8 |
| scales_with | 873 | 0 | 0 | 0 | 873 |
| stacks_with | 0 | 0 | 0 | 1 | 1 |
| triggered_by | 0 | 0 | 0 | 2 | 2 |
| upgrades_into | 63 | 0 | 0 | 0 | 63 |
| Total | 1398 | 709 | 7 | 24 | 2138 |

Rules carry 133 wiki confirmations and 33 wiki exceptions (`wiki_facts.json`); they are not counted as relations.

## Interaction questions

Run these with `python ontology/structured/query.py` followed by the lookup below. Pass means the query returned the expected distinctions for build 6913, including explicit unknowns. It does not certify an interaction in a live match.

| Check | Question | Lookup | Answer fragments or discrepancy |
|---|---|---|---|
| Pass | Is Binding Word an ultimate, and when does it silence? | `ability "Binding Word"` | Warden 3 / Binding Word, after 2.8s for 1.75s, T3 applies silence |
| Pass | Who gets the Radiant Daggers amplification? | `ability "Radiant Daggers"` | spirit damage amp on self 6%, up to 6 stacks for 30s |
| Pass | What happens to Fixation when Sleep Dagger reaches T2? | `interaction "Sleep Dagger" Fixation` | T2 applies fixation stacks, 15 stacks |
| Pass | What can reset Grapple Arm? | `interaction "Exploding Uppercut" "Grapple Arm"` | T3 applies cooldown reset, on hero hit |
| Pass | How can Bounce Pad change Spirit Lasso? | `interaction "Bounce Pad" "Spirit Lasso"` | 2.25s (+1.25s), extended when using Bounce Pad |
| Pass | Which damage exception is named during petrification? | `interaction "Petrifying Bola" "Lethal Venom"` | blocks damage except Lethal Venom |
| Pass | Who receives Rem's self-casts during Tag Along? | `ability "Tag Along"` | self-casts target the attached ally, item range on self 35%, healing on ally and self |
| Pass | Which interruptions does Traveler's T3 prevent? | `ability Traveler` | damage, stun, root, sleep or movement silence, T3 blocks interrupt on self, damage only |
| Pass | Who loses healing when Cheat Death triggers? | `item "Cheat Death"` | healing reduction on self 60% for 4.5s |
| Pass | Which sources reduce an enemy's healing? | `what_applies "healing reduction" --target enemy` | Healbane, 35% for 8s, Toxic Bullets |
| Pass | What triggers Healbane's heal and who receives it? | `item Healbane` | healing on self 170 HP, enemy hero dies under its healing reduction |
| Pass | Which item effects can address Last Stand's healing? | `what_answers healing --source "Last Stand"` | inferred · Healbane, spirit damage |
| Pass | What can prevent sleep or remove it automatically? | `what_answers sleep` | Unstoppable active blocks sleep, Indomitable passive removes sleep |
| Pass | Can I use Dispel Magic before and after Static Charge detonates? | `interaction "Dispel Magic" "Static Charge"` | 3.5s, confirmed (wiki), 0.9s, activation blocked |
| Pass | Does Dispel Magic cover Pocket's Affliction? | `interaction "Dispel Magic" Affliction` | excluded ultimate |
| Pass | Does Divine Barrier remove Binding Word's silence? | `what_answers silence --source "Binding Word"` | by rule · Divine Barrier active removes all non-stun debuffs, Cheat Death |
| Pass | Does Dispel Magic remove Knockdown's stun? | `what_answers stun --source Knockdown` | not removed (wiki) · Dispel Magic, the stun itself is not removed |
| Pass | What still gets through Metal Skin from Fixation? | `interaction "Metal Skin" Fixation` | gets through (wiki), T1 spirit damage still lands |
| Pass | Which part of Static Charge scales with Duration Extender? | `interaction "Duration Extender" "Static Charge"` | imbued ability only, StunDuration (base 0.9) |
| Pass | Can Mystic Expansion affect both distance and radius? | `interaction "Mystic Expansion" "Static Charge"` | AbilityCastRange (base 15), ShockRadius (base 5) |
| Pass | Does Echo Shard's non-ultimate rule include Binding Word? | `interaction "Echo Shard" "Binding Word"` | conditional reset, Warden 3 / Binding Word |
| Pass | Can Echo Shard reset Last Stand? | `interaction "Echo Shard" "Last Stand"` | excluded ultimate, Warden ult / Last Stand |
| Pass | Does the no-cleanse flag matter for Indomitable? | `interaction Indomitable Singularity` | excluded by no-cleanse flag |
| Pass | Do the files establish a cleanse for Storm Cloud's damage ticks? | `what_answers "periodic damage" --source "Storm Cloud"` | periodic damage on enemy, inferred · Spirit Resilience passive applies spirit resist |
| Pass | Which part of Metal Skin answers Bullet Dance? | `interaction "Metal Skin" "Bullet Dance"` | innate reduces bullet damage on self 12%, active blocks bullet damage on self for 5s |
| Pass | Does the evidence establish Metal Skin versus Tankbuster? | `interaction "Metal Skin" Tankbuster` | Unknown interaction |
| Pass | Are Capacitor's two triggers and timers separate? | `item Capacitor` | built from Tesla Bullets, cooldown 40s, passive cooldown 0.2s, active applies slow, passive applies chain lightning |
| Pass | Do both heroes and items supply responses in a matchup? | `matchup Seven Haze` | Smoke Bomb T3 removes non-ultimate debuffs, Indomitable passive removes stun, Metal Skin active blocks bullet damage |

## Entities with no incoming or outgoing relation (1)

Class rules are counted separately. An item may still have stats or a rule.

`item:extra_regen`

## Ability tooltip mentions without a matching effect relation (0 abilities)

Review candidates only. Text can describe a restriction, immunity or trigger. Class rules are never expanded into effect relations. The scan looks for words, including negations and mentions of other targets. For example, Frozen Shelter's freeze and invulnerability wording concerns objectives. Sleep Dagger says it does not interrupt channels.

None.

## Tooltip mentions reviewed and judged not to be a missing effect (24 abilities)

From `REVIEWED` in audit.py. Remove an entry if a patch changes the tooltip.

- Apollo / Itani Lo Sahn — slow: slow motion, recorded as time stop
- Deadman Danny / Chimera Mk1 — slow: slows affect Danny while airborne; a weakness, not an effect he applies
- Drifter / Stalker's Mark — damage_over_time: recorded as bleed; healing: T3 healing reduction is recorded
- Haze / Sleep Dagger — interrupt: text says it does not interrupt channels; invisibility: text says it does not break invisibility
- Infernus / Napalm — healing: T3 healing reduction is recorded
- Kelvin / Arctic Beam — freeze: flavour for the slow, recorded as slow and fire rate slow
- Kelvin / Frost Grenade — freeze: flavour; T2 is recorded as stamina regen lock
- Kelvin / Frozen Shelter — freeze: the wording is about objectives; invulnerability: the wording is about objectives
- Lady Geist / Soul Exchange — swap: recorded as health swap
- Lash / Grapple — pull: pulls Lash himself
- McGinnis / Mini Turret — damage_over_time: turret DPS is recorded as spirit damage
- Mirage / Traveler — healing: the T3 interrupt conditions and the base heal area, recorded as blocks interrupt; root: the T3 interrupt conditions and the base heal area, recorded as blocks interrupt; silence: the T3 interrupt conditions and the base heal area, recorded as blocks interrupt; sleep: the T3 interrupt conditions and the base heal area, recorded as blocks interrupt; stun: the T3 interrupt conditions and the base heal area, recorded as blocks interrupt
- Nurse Harrow / Wretched Vapors — healing: T2 incoming healing bonus is recorded
- Pocket / Affliction — healing_reduction: T3 healing block is recorded as blocks healing
- Rem / Lil Helpers — healing: the healing goes to troopers
- Rem / Tag Along — barrier: recorded as barrier amp; stun: the attached Rem is knocked off by an ultimate stun; a condition
- Silver / Lycan Curse — curse: the ability's name
- Silver (Transformed) / Lycan Curse — curse: the ability's name
- Sinclair / Rabbit Hex — interrupt: text says it does not interrupt
- Venator / Consecrating Grenade — healing: healing reduction is recorded
- Vindicta / Crow Familiar — healing: T1 healing reduction is recorded
- Vyper / Lethal Venom — healing: T2 healing reduction is recorded; petrify: names the Petrifying Bola exception
- Warden / Binding Word — curse: wording only
- Yamato / Crimson Slash — slow: its fire rate slow, which is recorded

## Comparison with [effects.md](../mechanics/effects.md)

Skipped: effects.md is generated from these files by `data_tools/build_effects_page.py`, so the comparison would be circular.

## [Coach questions](../QUESTIONS.md)

| # | Question | What the queries can answer |
|---|---|---|
| 1 | What does this hero's kit do: damage type, what it scales with (spirit / weapon / melee), cooldowns, range? | Yes for lookup — `hero` / `hero_card` show the kit, scaling, cooldowns, ranges and each upgrade tier. Damage type per ability is not a separate field. Binding Word has 15 m range and a 34 s cooldown. |
| 2 | What does this item give, what does it cost, what does it build from and into, and what is its active or passive (with cooldown and duration)? | Yes for lookup — `item` / `item_card` show cost, components, upgrades, actives, passives and recorded effects. Some durations are unknown. Metal Skin costs 3,200 souls. |
| 3 | How many item slots do I have, and how do the extra ones unlock? | No — inventory limits and unlocks are outside this model. |
| 4 | What do the souls-spent bonuses give at each threshold, per category? | No — category investment thresholds are outside this model. |
| 5 | How is damage worked out: bullet vs spirit vs melee, headshots, falloff, lifesteal? | No — there is no damage calculation here. |
| 6 | How do resist, shred and amp stack (add or multiply, any caps)? | No — no general stacking formulas or caps. |
| 7 | Which abilities and items apply each effect: stun, silence, slow, disarm, healing reduction, damage over time, displacement, curse, and so on? | Partial — `what_applies` lists recorded sources. Missing sources remain unknown. Haze’s Sleep Dagger applies sleep. |
| 8 | What removes or blocks each effect, and what are the exceptions? | Mostly — `what_answers` / `answers_for_hero` mark each answer confirmed, confirmed (wiki), by rule or inferred, and show wiki exceptions. Exceptions the wiki does not list remain unknown. Dispel Magic excludes effects from ultimates. |
| 9 | What still gets through each defensive tool (Unstoppable, bullet or spirit immunity, invulnerability, shields)? | Partial — `item` lists stated protections and wiki 'gets through' notes (Metal Skin). Most defensive items have no recorded bypass list. Metal Skin blocks bullet damage. |
| 10 | What reduces healing, by how much, and do sources stack? | Partial — `what_applies` gives sources, targets and amounts; the wiki row on Healbane stacking is recorded. No general stacking formula. Healbane’s enemy healing reduction is 35%. |
| 11 | Which abilities are channelled, and what interrupts them? | Partial — `ability` shows channel times and some interrupt conditions. No complete list by channel. |
| 12 | Which effects count as ultimates or otherwise can't be removed? | Partial — `hero` identifies ultimate slots, the no-cleanse flag is recorded where the files keep it, and wiki exceptions (Knockdown's stun) are shown. No universal test for removability. Warden’s Binding Word occupies slot 3. |
| 13 | This enemy hero is the problem. Which items answer their kit, and why each one? | Partial — `answers_for_hero` and `matchup` list the items that answer each effect and on what evidence. Choosing among them is judgement. An active Unstoppable blocks the sleep from Haze’s Sleep Dagger. |
| 14 | Their team is mostly spirit / bullet / crowd control / healing. What are the standard answers, at what cost? | Partial — `what_answers` and `item` show options and prices. No team ranking. Unstoppable costs 6,400 souls. |
| 15 | What does the answer cost me (a slot, souls, a delayed core item)? | Partial — `item` shows price. Inventory and the intended build are unknown. Healbane costs 1,600 souls. |
| 16 | Where are the power spikes by souls spent, and what net worth do top players have by minute? | No — needs economy rules and match data. |
| 17 | When is a cheap item now better than saving for a big one? | No — needs game state and a judgement about timing. |
| 18 | What gets sold late, and what replaces it? | No — upgrades do not establish sale patterns. |
| 19 | For this hero, what are the common builds, and which items are options picked by matchup? | No — needs observed build choices. |
| 20 | What does the current meta rate as strong or weak, and why? | No — player opinion is separate from mechanics. |
| 21 | When do map objectives change what I should buy? | No — map objectives are out of scope. |

## Six reference cards

These show base values, the tier that introduces each effect, and one line per upgrade tier with the changed fields.

### Celeste

```text
Celeste · max health 655.0, stamina 4, move speed 6.2m/s [file hero-data.json#hero_unicorn]
Celeste 1 / Light Eater · cast delay 0.3s, range 10m, cooldown 20s, duration 8s [file ability-cards.json#hero_unicorn.1]
  AbilityDuration (base 8) scales with spirit x 0.05 [file ability-cards.json#hero_unicorn.1.Headers]
  AbilityLifestealPercentHero (base 18) scales with healing x 1 [file ability-cards.json#hero_unicorn.1.Info1]
  FlareDamage (base 40) scales with spirit x 0.47 [file ability-cards.json#hero_unicorn.1.Info1]
  Damage (base 15) scales with spirit x 0.34 [file ability-cards.json#hero_unicorn.1.Info2]
  applies spirit lifesteal on self 18% (+1x healing) for 8s (+0.05/SP) (extended by duration items) [T1 33%] — attacking blasted heroes [text english.json#ability_unicorn_radiantblast_desc +3]
  applies spirit damage on enemy 15 (+0.34/SP) damage for 8s (+0.05/SP) (extended by duration items) [T3 37 (+0.54/SP) damage] — each Celeste attack on a blasted enemy [text english.json#ability_unicorn_radiantblast_desc +4]
  applies spirit damage on enemy 40 (+0.47/SP) spirit damage (duration: instant) — Flare Damage [file ability-cards.json#hero_unicorn.1.Info1]
  applies spirit damage on enemy — triggers on every Celeste bullet hit, and on light or heavy melee, while the debuff lasts [wiki Celeste#Abilities]
  T1 upgrade: +15% Spirit Lifesteal [file ability-cards.json#hero_unicorn.1.Upgrades.0]
  T2 upgrade: -10s Cooldown and +3m Cast Range (AbilityCastRange +3, AbilityCooldown -10) [file ability-cards.json#hero_unicorn.1.Upgrades.1 +1]
  T3 upgrade: +22 Damage and Increased Spirit Scaling (Damage +22) [file ability-cards.json#hero_unicorn.1.Upgrades.2 +1]
  confirmed (wiki): Dispel Magic removes this [wiki Dispel_Magic#Hero abilities removed by Dispel Magic]
  blocks (wiki): Plated Armor — its on-hit prevention stops the bonus spirit damage [wiki Celeste#Abilities +1]
Celeste 2 / Dazzling Trick · cooldown 38s [file ability-cards.json#hero_unicorn.2]
  CombatBarrier (base 100) scales with spirit x 0.8 [file ability-cards.json#hero_unicorn.2.Info1]
  applies barrier on self 100 HP (+0.8/SP) for 4s (extended by duration items) [T2 170HP (+1.56/SP)] [text english.json#ability_unicorn_prismaticguard_desc +3]
  applies silence on enemy (size: none: on or off) for 1.75s (extended by duration items) [T3 2.5s] — barrier destroyed, nearby enemies [text english.json#ability_unicorn_prismaticguard_desc +2]
  T3 applies extra bounce on self (Shining Wonder) (size: an event, no size) (duration: instant) — allows a bounce [text english.json#ability_unicorn_prismaticguard_t3_desc]
  T1 applies move speed on self 3.5 m/s [file ability-cards.json#hero_unicorn.2.Upgrades.0 +1]
  T1 upgrade: +3.5m Move Speed [file ability-cards.json#hero_unicorn.2.Upgrades.0]
  T2 upgrade: +70 Barrier and Increased Barrier Spirit Scaling (CombatBarrier +70) [file ability-cards.json#hero_unicorn.2.Upgrades.1 +1]
  T3 upgrade: +0.75 Silence Duration and -20s Cooldown. Allows Shining Wonder Bounce. (DebuffDuration +0.75, AbilityCooldown -20) [file ability-cards.json#hero_unicorn.2.Upgrades.2 +1]
  confirmed (wiki): Dispel Magic removes this [wiki Dispel_Magic#Hero abilities removed by Dispel Magic]
Celeste 3 / Radiant Daggers · cast delay 0.2s, range 25m, charges 1, cooldown 33s, charge delay 2s [file ability-cards.json#hero_unicorn.3]
  ImpactDamage (base 55) scales with spirit x 0.63 [file ability-cards.json#hero_unicorn.3.Info1]
  applies spirit damage amp on self 6% up to 6 stacks for 30s (extended by duration items) [T3 11%] — Spirit damage per enemy hero hit [text english.json#ability_unicorn_luminousstrike_desc +4]
  T3 applies fire rate on self 9% for 30s (extended by duration items) — per stack on hero hit [file ability-cards.json#hero_unicorn.3.Upgrades.2 +2]
  applies spirit damage on enemy 55 (+0.63/SP) spirit damage (duration: instant) [T2 125 spirit damage] — Impact Damage [file ability-cards.json#hero_unicorn.3.Info1]
  applies spirit damage amp on self — the amp also covers flat spirit damage from items such as Stalker [wiki Celeste#Abilities]
  T1 upgrade: +2 Charges [file ability-cards.json#hero_unicorn.3.Upgrades.0]
  T2 upgrade: -22s Cooldown, +70 Impact Damage and +5m Cast Range (ImpactDamage +70, AbilityCooldown -22, AbilityCastRange +5) [file ability-cards.json#hero_unicorn.3.Upgrades.1 +1]
  T3 upgrade: +5% Spirit Amp per Stack, +9% Fire Rate per Stack [file ability-cards.json#hero_unicorn.3.Upgrades.2]
Celeste ult / Shining Wonder · cast delay 0.75s, cooldown 170s [file ability-cards.json#hero_unicorn.4]
  Damage (base 125) scales with spirit x 0.6 [file ability-cards.json#hero_unicorn.4.Info1]
  applies slow on enemy 28% for 1.5s (extended by duration items) [T1 42%] — orb impact [text english.json#ability_unicorn_dazzlingorb_desc +3]
  applies dash reduction on enemy 22% for 1.5s (extended by duration items) [T1 36%] — orb impact [text english.json#ability_unicorn_dazzlingorb_desc +3]
  applies spirit damage on enemy 125 (+0.6/SP) spirit damage (duration: instant) [T2 215 (+1.05/SP) spirit damage] [file ability-cards.json#hero_unicorn.4.Info1]
  T1 upgrade: -14% Move Speed and -14% Dash Distance (GroundDashReductionPercent -14, SlowPercent +14) [file ability-cards.json#hero_unicorn.4.Upgrades.0 +1]
  T2 upgrade: +90 Damage and Increased Spirit Scaling (Damage +90) [file ability-cards.json#hero_unicorn.4.Upgrades.1 +1]
  T3 upgrade: +6 Max Bounces and -30s Cooldown (MaxBounces +6, AbilityCooldown -30) [file ability-cards.json#hero_unicorn.4.Upgrades.2 +1]
```

### Haze

```text
Haze · max health 695.0, stamina 3, move speed 8.2m/s [file hero-data.json#hero_haze]
Haze 1 / Sleep Dagger · cast delay 0.2s, cooldown 30s [file ability-cards.json#hero_haze.1]
  Damage (base 65) scales with spirit x 2.2 [file ability-cards.json#hero_haze.1.Info1]
  SleepWakeUpDelay (base 0.1) scales with spirit x 0.002 [file ability-cards.json#hero_haze.1.Info1]
  applies sleep on enemy (size: none: on or off) for 2.75s (extended by duration items) [T2 3.75s] — damage wakes after a delay, does not interrupt channels or break Haze's invisibility [text english.json#ability_sleep_dagger_desc +2]
  T1 applies bullet resist shred on enemy 10% for 6s — wake-up [text english.json#ability_sleep_dagger_t1_desc +2]
  T2 applies fixation stacks on enemy (Fixation) 15 stacks (duration: the stacks keep Fixation's own duration) [text english.json#ability_sleep_dagger_t2_desc +1]
  T3 applies slow on enemy 40% for 3s — wake-up [text english.json#ability_sleep_dagger_t3_desc +2]
  T3 applies dash reduction on enemy (size: text says -40%, the card field says -45%) for 3s — wake-up, text and field differ on magnitude [text english.json#ability_sleep_dagger_t3_desc +1]
  applies spirit damage on enemy 65 (+2.2/SP) spirit damage (duration: instant) [file ability-cards.json#hero_haze.1.Info1]
  T1 upgrade: -10% Bullet Resist Reduction for 6s on wake-up (BulletResistReduction -10, BulletResistReductionDuration +6) [file ability-cards.json#hero_haze.1.Upgrades.0 +1]
  T2 upgrade: +1s Sleep Duration. Applies 15 Fixation Stacks (SleepDuration +1, FixationStacks +15) [file ability-cards.json#hero_haze.1.Upgrades.1 +1]
  T3 upgrade: -17s Cooldown . -40% Move and Dash Speed for 3s on wake-up (AbilityCooldown -17, SlowPercent +40, GroundDashReductionPercent -45, DebuffDuration +3) [file ability-cards.json#hero_haze.1.Upgrades.2 +1]
  confirmed (wiki): Dispel Magic removes this (from T1) [wiki Dispel_Magic#Hero abilities removed by Dispel Magic]
Haze 2 / Smoke Bomb · cooldown 33s, charge delay 7s, duration 8s [file ability-cards.json#hero_haze.2]
  distances: revealed by enemies within 18 m; fully invisible beyond 50 m [file ability-data.json#ability_smoke_bomb.SpottedRadius +1]
  AbilityDuration (base 8) scales with spirit x 0.1 [file ability-cards.json#hero_haze.2.Headers]
  applies invisibility on self for 8s (+0.1/SP) (extended by duration items) — attack breaks it, item use does not, visible up close [text english.json#ability_smoke_bomb_desc +1]
  T3 applies bullet lifesteal on self 50% for 5s [text english.json#ability_smoke_bomb_t3_desc +2]
  T3 removes non-ultimate debuffs on self except from ultimates · wiki: 0 named confirmations; does not remove ultimate debuffs [text english.json#ability_smoke_bomb_t3_desc]
  T1 upgrade: +7m Invis Sprint Speed [file ability-cards.json#hero_haze.2.Upgrades.0]
  T2 upgrade: Enable 2 Ability Charges (AbilityCharges +2) [file ability-cards.json#hero_haze.2.Upgrades.1 +1]
  T3 upgrade: Dispels non-ult debuffs. Grants +50% Bullet Lifesteal for 5s (BulletLifesteal +50, PostInvisBuffDuration +5, DispelOnUse +1) [file ability-cards.json#hero_haze.2.Upgrades.2 +1]
Haze 3 / Fixation · duration 6s [file ability-cards.json#hero_haze.3]
  applies outgoing damage amp on self 0.2 bullet damage up to 40 stacks for 6s (extended by duration items) [T2 11s; T3 0.31 bullet damage] — per stack against target, one per bullet or three per headshot [text english.json#ability_stacking_damage_desc +5]
  T1 applies slow on enemy 12% for 2s — every 20 stacks [text english.json#ability_stacking_damage_t1_desc +2]
  T1 applies spirit damage on enemy 40 (+0.8/SP) damage (duration: instant) — every 20 stacks [text english.json#ability_stacking_damage_t1_desc +2]
  T1 upgrade: 40 Spirit damage and 12% slow for 2s to target every 20 stacks (ProcDamage +40, ProcDamageStackCount +20, SlowPercent +12, SlowDuration +2) [file ability-cards.json#hero_haze.3.Upgrades.0 +1]
  T2 upgrade: +40 Max Stacks and +5s Duration (AbilityDuration +5, MaxStacks +40) [file ability-cards.json#hero_haze.3.Upgrades.1 +1]
  T3 upgrade: +0.11 / per Stack. Scales with Weapon Damage (DamageBonusFixedPerStack +0.11) [file ability-cards.json#hero_haze.3.Upgrades.2 +1]
  confirmed (wiki): Dispel Magic removes this [wiki Dispel_Magic#Hero abilities removed by Dispel Magic]
  blocks (wiki): Metal Skin — blocks the bullet damage, including Fixation's bonus [wiki Metal_Skin#Notes]
  does not block (wiki): Metal Skin — stacks still build and the T1 spirit damage still lands [wiki Metal_Skin#Notes]
Haze ult / Bullet Dance · cast delay 0.4s, cooldown 165s, duration 3.5s, radius 16m [file ability-cards.json#hero_haze.4]
  AbilityDuration (base 3.5) scales with spirit x 0.03 [file ability-cards.json#hero_haze.4.Headers]
  applies fire rate on self 25% for 3.5s (+0.03/SP) (extended by duration items) [T2 35%] [file ability-cards.json#hero_haze.4.Info1 +3]
  applies bullet evasion on self 30% for 3.5s (+0.03/SP) (extended by duration items) [T3 70%] [file ability-cards.json#hero_haze.4.Info1 +3]
  applies bullet damage on enemy 7 bonus damage for 3.5s (+0.03/SP) (extended by duration items) [T1 14 bonus damage] — added to weapon fire against nearby enemies [text english.json#ability_bullet_flurry_desc +3]
  T1 upgrade: +7 Bullet Damage [file ability-cards.json#hero_haze.4.Upgrades.0]
  T2 upgrade: +10% Fire Rate . +3m Movespeed (BonusFireRate +10, ChannelMoveSpeed +3) [file ability-cards.json#hero_haze.4.Upgrades.1 +1]
  T3 upgrade: +40% Evasion . -65s Cooldown (EvasionPercent +40, AbilityCooldown -65) [file ability-cards.json#hero_haze.4.Upgrades.2 +1]
```

### Warden

```text
Warden · max health 765.0, stamina 3, move speed 6.3m/s [file hero-data.json#hero_warden]
Warden 1 / Alchemical Flask · cast delay 0.1s, cooldown 12s, radius 5.5m [file ability-cards.json#hero_warden.1]
  Damage (base 60) scales with spirit x 0.63 [file ability-cards.json#hero_warden.1.Info1]
  applies slow on enemy 16% for 3s (extended by duration items) [text english.json#ability_warden_crowd_control_desc +2]
  applies weapon damage reduction on enemy 30% for 7s (extended by duration items) [T2 55%] [text english.json#ability_warden_crowd_control_desc +3]
  T1 applies stamina loss on enemy 1 stamina (duration: instant) [text english.json#ability_warden_crowd_control_t1_desc +1]
  T3 applies fire rate slow on enemy 30% (duration: not stated: slow (SlowDuration) or weapon debuff (DebuffDuration) timer) [text english.json#ability_warden_crowd_control_t3_desc +1]
  applies spirit damage on enemy 60 (+0.63/SP) spirit damage (duration: instant) [T2 95 spirit damage] [file ability-cards.json#hero_warden.1.Info1]
  T1 upgrade: Hit enemies lose 1 Stamina (StaminaReduction +1) [file ability-cards.json#hero_warden.1.Upgrades.0 +1]
  T2 upgrade: +35 Damage and -25% Weapon Damage (Damage +35, WeaponPowerDebuff -25) [file ability-cards.json#hero_warden.1.Upgrades.1 +1]
  T3 upgrade: -7s Cooldown and +2m Radius. Applies -30% Fire Rate (FireRateSlow +30, AbilityCooldown -7, Radius +2) [file ability-cards.json#hero_warden.1.Upgrades.2 +1]
  confirmed (wiki): Dispel Magic removes this [wiki Dispel_Magic#Hero abilities removed by Dispel Magic]
Warden 2 / Willpower · cooldown 40s, duration 5s [file ability-cards.json#hero_warden.2]
  CombatBarrier (base 125) scales with spirit x 0.8 [file ability-cards.json#hero_warden.2.Info1]
  applies barrier on self 125 HP (+0.8/SP) for 5s (extended by duration items) [T1 175HP; T2 7s; T3 175HP (+2.9/SP)] [text english.json#ability_warden_high_alert_desc +5]
  applies move speed on self 20% for 5s (extended by duration items) [T1 40%; T2 7s] [text english.json#ability_warden_high_alert_desc +4]
  T3 reduces debuff duration on self 30% for 7s (extended by duration items) · wiki: 0 named confirmations; not Knockdown (stun); not Static Charge (static charge) [text english.json#ability_warden_high_alert_t3_desc +3]
  T1 upgrade: +20% Move Speed and +50 Barrier (MoveSpeedBonusPct +20, CombatBarrier +50) [file ability-cards.json#hero_warden.2.Upgrades.0 +1]
  T2 upgrade: -24s Cooldown and +2s Duration (AbilityCooldown -24, AbilityDuration +2) [file ability-cards.json#hero_warden.2.Upgrades.1 +1]
  T3 upgrade: +30% Debuff Resistance and improved Barrier scaling (StatusResistancePercent +30, CombatBarrier +0) [file ability-cards.json#hero_warden.2.Upgrades.2 +1]
Warden 3 / Binding Word · cast delay 0.15s, range 15m, cooldown 34s [file ability-cards.json#hero_warden.3]
  distances: escape range: the effect ends if the target gets farther than 20 m [file ability-data.json#ability_warden_lock_down.EscapeRange]
  Damage (base 110) scales with spirit x 2.437344 [file ability-cards.json#hero_warden.3.Info1]
  applies root on enemy (size: none: on or off) after 2.8s for 1.75s (extended by duration items) [T2 2.5s] — target fails to escape (escape range: the effect ends if the target gets farther than 20 m) [text english.json#ability_warden_lock_down_desc +3]
  T1 applies outgoing damage amp on self 20% for 5s — Warden's bullets against trapped heroes only [text english.json#ability_warden_lock_down_t1_desc +2]
  T3 applies silence on enemy (size: none: on or off) (duration: until the target escapes or is rooted) — until escape or immobilization (escape range: the effect ends if the target gets farther than 20 m) [text english.json#ability_warden_lock_down_t3_desc]
  applies spirit damage on enemy 110 (+2.43734/SP) spirit damage (duration: instant) [file ability-cards.json#hero_warden.3.Info1]
  T1 upgrade: Warden deals +20% more Bullet Damage to trapped Heroes for 5s (BulletArmorReduction +20, BulletArmorReductionDuration +5) [file ability-cards.json#hero_warden.3.Upgrades.0 +1]
  T2 upgrade: +0.75s Duration (ImmobilizeDuration +0.75) [file ability-cards.json#hero_warden.3.Upgrades.1 +1]
  T3 upgrade: -14s Cooldown . Silences enemies until they escape or are immobilized (AbilityCooldown -14, SilenceDebuff +1) [file ability-cards.json#hero_warden.3.Upgrades.2 +1]
  confirmed (wiki): Dispel Magic removes this [wiki Dispel_Magic#Hero abilities removed by Dispel Magic]
Warden ult / Last Stand · cast delay 2s, cooldown 180s, duration 6s, radius 11m [file ability-cards.json#hero_warden.4]
  PulseDPS (base 65) scales with spirit x 1.3 [file ability-cards.json#hero_warden.4.Info1]
  HealthStealPctHero (base 70) scales with healing x 1 [file ability-cards.json#hero_warden.4.Info1]
  HealthStealPct (base 15) scales with healing x 1 [file ability-cards.json#hero_warden.4.Info1]
  applies healing on self 70% (+1x healing) for 6s (extended by duration items) [T2 90%; T3 10s] — of pulse damage to heroes [text english.json#ability_warden_riot_protocol_desc +4]
  applies bullet resist on self 50% [T3 80%] — channeling [text english.json#ability_warden_riot_protocol_desc +2]
  applies spirit resist on self 50% [T3 80%] — channeling [text english.json#ability_warden_riot_protocol_desc +2]
  blocks fear on self — active [text english.json#ability_warden_riot_protocol_desc]
  T3 applies unstoppable on self — channeling [text english.json#ability_warden_riot_protocol_t3_desc]
  applies spirit damage on enemy 65 (+1.3/SP) spirit DPS (duration: per second while it lasts) [T2 105 spirit DPS] [file ability-cards.json#hero_warden.4.Info1]
  T1 upgrade: +4m Radius [file ability-cards.json#hero_warden.4.Upgrades.0]
  T2 upgrade: +40 DPS. -40s Cooldown. +20% Hero Lifesteal (PulseDPS +40, AbilityCooldown -40, HealthStealPctHero +20) [file ability-cards.json#hero_warden.4.Upgrades.1 +1]
  T3 upgrade: +4s Duration. Unstoppable and +30% Resists while channeling (AbilityDuration +4, UnstoppableCastDelay +1, BulletResist +30, TechResist +30) [file ability-cards.json#hero_warden.4.Upgrades.2 +1]
```

### Dispel Magic

```text
Dispel Magic · vitality, T3, 3,200 souls, InstantCast, cooldown 52s, spirit resist 10% [file item-data.json#upgrade_reduce_debuff_duration +1]
  innate reduces spirit damage on self 10% [file item-cards.json#upgrade_reduce_debuff_duration.Info1]
  active applies healing on self 250 HP (duration: instant) — if anything was purged [text english.json#upgrade_reduce_debuff_duration_active_desc +1]
  active applies move speed on self 2 m/s for 3s — if anything was purged [text english.json#upgrade_reduce_debuff_duration_active_desc +2]
  active removes all non-ultimate negative effects on self except from ultimates — cannot activate while stunned or asleep · wiki: 127 named confirmations; does not remove ultimate debuffs; not Knockdown (stun) [text english.json#upgrade_reduce_debuff_duration_active_desc +1]
```

### Healbane

```text
Healbane · vitality, T2, 1,600 souls, Passive, spirit power 7 [file item-data.json#upgrade_healbane +1]
  passive applies healing reduction on enemy 35% for 8s — spirit damage [text english.json#upgrade_healbane_desc +2]
  passive applies healing on self 170 HP (+3x power increase) (duration: instant) — enemy hero dies under its healing reduction [text english.json#upgrade_healbane_desc +1]
  stacks with Healbane on self — several players' Healbane stacks with diminishing returns; other same-source anti-heal does not stack [wiki Healing#Incoming Healing]
  confirmed (wiki): Dispel Magic removes this [wiki Dispel_Magic#Items that are removed by Dispel Magic]
  stacks with (wiki): Healbane — several players' Healbane stacks with diminishing returns; other same-source anti-heal does not stack [wiki Healing#Incoming Healing]
```

### Metal Skin

```text
Metal Skin · vitality, T3, 3,200 souls, InstantCast, cooldown 24s, bullet resist 12% [file item-data.json#upgrade_metal_skin +1]
  innate reduces bullet damage on self 12% [file item-cards.json#upgrade_metal_skin.Info1]
  active blocks bullet damage on self for 5s [text english.json#upgrade_metal_skin_desc +1]
  active applies slow on self 1.5 m/s for 5s — holder's movement penalty [file item-data.json#upgrade_metal_skin.ActiveMoveSpeedPenalty +3]
  active applies dash reduction on self 20% for 5s [file item-data.json#upgrade_metal_skin.GroundDashReductionPercent +3]
  blocks Haze 3 / Fixation on self — blocks the bullet damage, including Fixation's bonus [wiki Metal_Skin#Notes]
  does not block Haze 3 / Fixation on self — stacks still build and the T1 spirit damage still lands [wiki Metal_Skin#Notes]
  does not block Mirage 3 / Djinn's Mark on self — on-hit marks still apply [wiki Metal_Skin#Notes]
  does not block Slowing Bullets on self — bullet build-ups and on-hit effects still apply [wiki Metal_Skin#Notes]
  does not block Paradox 3 / Kinetic Carbine on self — spirit damage, not bullets [wiki Metal_Skin#Notes]
  does not block melee damage on self — bullet-worded effects do not cover melee [wiki Weapon_Damage#(section not recorded)]
```
