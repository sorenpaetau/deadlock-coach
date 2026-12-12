# Celeste: builds from first principles

Written 2026-12-12, game build 6913. Step 1 was closed book: only `ontology/mechanics/*.md`,
`ontology/heroes/*.md`, `out/items.md` and `calc/deadlock_calc.py` were used. Commands and outputs are in
`logs/2026-12-12_theorycraft.md`. The calculator does not model Light Eater's per-bullet damage (the hero sheet
says "per hit, count not in the files"), and that turns out to be the centre of the kit, so the fight totals
below come from a small hand model (`celeste_fight.py` in the log) fed with calculator numbers.

## 1. What the kit is, in numbers

| thing | number | what it means |
|---|---|---|
| Gun | 18.72 per bullet, **+0.861 per boon** (44.6 at 30 boons), 1.72 shots/s, clip 8, reload 2 s | burst 32 (43rd of 45) at level 1, but bullet damage nearly doubles from boons. Heavy, slow shots. |
| Health / speed | 655 HP (+35/boon), 42nd; move 6.2 m/s, **45th of 45**; 4 stamina (1st) | fragile and slow on the ground, very good at dashing. |
| Light Eater | cone 10 m, flare 40 + 0.47 x SP; for 8 s (+0.05 s per SP) blasted enemies take **15 + 0.34 x SP spirit damage each time Celeste hits them**, and she gets 18% spirit lifesteal (+15% at T1). T2: cd 20 -> 10 s. T3: on-hit **37 + 0.54 x SP** | the core of the kit: it turns every bullet into a bullet plus a spirit hit. At 40 SP the 10 s duration matches the 10 s cooldown: 100% uptime. |
| Dazzling Trick | barrier 100 + 0.8 x SP (T2: 170 + 1.56 x SP) for 4 s; if destroyed, silences enemies in 14 m for 1.75 s and deals 50% of the barrier; T3 cd 38 -> 18 s | a defensive button that punishes burst. |
| Radiant Daggers | 55 + 0.63 x SP impact (T2: 125 + 0.63 x SP, cd 33 -> 11 s), 8 m radius, 25 m range, 1.4 s delay; T1 +2 charges; stacking 6% spirit amp (T3: +5% amp and **+9% fire rate per stack**), 6 stacks, 30 s | area burst; at T3 a fire-rate engine (how stacks are gained is not in the files). |
| Shining Wonder (ult) | 125 + 0.6 x SP (T2: 215 + 1.05 x SP), 8 bounces (+6 at T3), 28% slow (+14% T1), cd 170 (140 at T3) | area damage that grows with the number of enemies near each other. |

Two numbers decide everything:

1. **Light Eater on-hit vs the bullet.** At 28,800 souls in Build A the bullet does 80.5 and the on-hit does
   116.4 (135.7 against Mystic Vulnerability / Spirit Rend). The "gun" is already more than half spirit damage.
2. **Shots per second matter twice.** Fire rate and ammo multiply both the bullet and the on-hit. Weapon
   damage % multiplies only the bullet. Spirit Power multiplies the on-hit (0.34-0.54 per shot), the flare,
   Daggers and the ult.

The hero sheet labels Celeste "hybrid" (52% of the mid rotation is abilities). With Light Eater counted, she is
better described as **a spirit gunner**.

## 2. Build A: what the numbers favour (Light Eater gunner: shots x Spirit Power)

| # | buy | cost (paid) | running total | why, in mechanics | calc before -> after |
|---|---|---|---|---|---|
| 1 | Extended Magazine | 800 | 800 | clip 8 -> 10; more shots per cycle feed the on-hit too | sustained 29.8 -> 37.1 (+24.5%), best T1 for the gun |
| 2 | Extra Spirit | 800 | 1,600 | +17 SP (with the 7 SP investment): on-hit 17.6 -> 23.4 | on-hit +32.8% |
| 3 | Rapid Rounds | 800 | 2,400 | +9% fire rate on both halves of each shot | sustained +15.7% |
| 4 | Extra Health | 800 | 3,200 | 655 base HP | HP +32% |
| 5 | Spirit Shredder | 1,600 | 4,800 | bullets apply -8% spirit resist (8 s) and 10% spirit lifesteal against the target: the gun amplifies its own on-hit | on-hit 24.1 -> 26.1 vs target |
| 6 | Swift Striker | +800 | 5,600 | +20% fire rate | |
| 7 | Spirit Lifesteal | 1,600 | 7,200 | component of Spiritual Overflow; 15% spirit lifesteal stacks on Light Eater's 33% | |
| 8 | Improved Spirit | +800 | 8,000 | +18 SP | |
| 9 | Spiritual Overflow | +4,800 | 12,800 | a **Weapon** T4 (counts for Weapon investment, 10,400 -> +62%) that gives +8 SP, 13% ability duration, 15% spirit lifesteal, and on build-up from shooting heroes +25% fire rate, +30 SP, +10% lifesteal for 15 s (conditional, not in calc). Every one of those feeds Light Eater | sustained 89.4 at CP2; 10 s fight 2,377 -> 2,982 with the build-up on |
| 10 | Mystic Vulnerability | 1,600 | 14,400 | -8% spirit resist on any spirit damage; the on-hit keeps it up permanently | |
| 11 | Spirit Rend | +1,600 | 16,000 | stacking spirit shred from bullets (-8% and -7% x4) | |
| 12 | Boundless Spirit | +4,800 | 20,800 | +30 SP +15%, Spirit spent 8,000 | |
| 13 | Escalating Exposure | +4,800 | 25,600 | +4.5% spirit amp per stack, 12 stacks, one stack per 0.7 s of spirit hits; the on-hit lands 1.6 times a second, so it caps in ~8 s | not in calc |
| 14 | Fortitude | +2,400 | 28,000 | +375 HP | |
| 15 | Titanic Magazine | +800 | 28,800 | clip 10 -> 16 | |

Slots at 28,800: 7 (Titanic Magazine, Boundless Spirit, Swift Striker, Fortitude, Spirit Rend, Spiritual
Overflow, Escalating Exposure). The next two buys are defensive (section 6).

Checkpoints. Gun numbers are calc; "on-hit" and "10 s fight" are the hand model: gun sustained DPS x 10 s +
on-hit x sustained shots x uptime + flare + Daggers (charges, cd) + one ult hit, single target, 0% resist.

| checkpoint | gun burst / sustained | SP | on-hit / bullet | Daggers / ult hit | 10 s fight (20 s) | max HP | EHP bullet / spirit |
|---|---|---|---|---|---|---|---|
| 4,800 (tiers 1,1,1,1) | 62.7 / 45.6 | 27 | 24.1 | 72 / 141 | 1,018 (1,680) | 1,267 | 1,267 / 1,267 |
| 14,400 (2,2,2,2) | 126.4 / 89.4 | 67 | 37.8 | 167 / 285 | 2,377 (4,062); Overflow on 2,982 | 1,777 | 1,777 / 1,931 |
| 28,800 (3,2,3,2) | 166.6 / 132.4 | 147 | 116.4 (135.7 vs shred) | 218 / 369 | 4,477 (8,041); with an additive Escalating Exposure ramp ~5,800 | 2,577 | 2,577 / 3,105 |

At 28,800 the gun plus on-hit is 72% of the 10 s total and 81% of the 20 s total; two thirds of all damage is
spirit damage. Light Eater lifesteal (33%) on 191 on-hit DPS is about 63 HP/s in a fight, before item
lifesteal (stacking curve unknown).

## 3. Build B (unconventional): no weapon items at all, pure Spirit Power

Idea: if Light Eater turns Spirit Power into gun damage, then a Celeste with zero weapon items still has a gun,
and every soul can go into Spirit Power, charges and cooldowns, which also feed Daggers and the ult (area
damage that Build A's single-target gun doesn't have).

| # | buy | cost (paid) | running total | why |
|---|---|---|---|---|
| 1 | Extra Spirit | 800 | 800 | +17 SP |
| 2 | Extra Charge | 800 | 1,600 | Daggers +1 charge, +7 SP for charged abilities |
| 3 | Extra Health | 800 | 2,400 | HP |
| 4 | Mystic Burst | 800 | 3,200 | +40 on ability hits over 80 damage (Daggers qualify) |
| 5 | Mystic Vulnerability | 1,600 | 4,800 | -8% spirit resist; Spirit spent 4,000 |
| 6 | Improved Spirit | +800 | 5,600 | Spirit spent 4,800: **+38 SP** step |
| 7 | Rapid Recharge | +2,400 | 8,000 | Daggers +2 charges total, 30% faster charges, 14% CDR and +14 SP for charged abilities |
| 8 | Superior Cooldown | 3,200 | 11,200 | 20% ability CDR: Light Eater 10 -> 8 s, Daggers ~7.6 s |
| 9 | Tankbuster | +2,400 | 13,600 | Daggers > 165 damage: +40 + 7.5% current HP, ignores spirit resist |
| 10 | Boundless Spirit | +4,800 | 18,400 | +30 SP, +15% |
| 11 | Escalating Exposure | +4,800 | 23,200 | stacking amp |
| 12 | Lightning Scroll | 6,400 | 29,600 | every enemy the ult bounces through is stunned 0.75 s after 3 s and takes 150 + 0.35 x SP |

| checkpoint | gun burst / sustained | SP | on-hit | Daggers hit x casts in 10 s | ult hit | 10 s fight (20 s) | max HP | EHP bullet / spirit |
|---|---|---|---|---|---|---|---|---|
| 4,800 (1,1,1,1) | 45.6 / 31.9 | 36 | 28.2 | 82 x 4 | 148 | 1,015 (1,553) | 1,267 | 1,267 / 1,378 |
| 13,600 (2,1,2,2) | 60.5 / 42.3 | 98 | 48.3 | 195 x 6 | 318 | 2,895 (4,181) | 1,699 | 1,699 / 1,847 |
| 29,600 (3,1,3,3) | 75.3 / 52.6 | 186 | 137.4 | 251 x 6 | 410 (+215 Lightning Scroll) | 4,796 (7,356); with Escalating Exposure ~6,600 | 2,205 | 2,205 / 2,657 |

### The arithmetic that decides it

- Single target, 10 s: B matches or beats A at every checkpoint (1,015 vs 1,018; 2,895 vs 2,377; 4,796 vs
  4,477). 20 s: B is ahead at mid (4,181 vs 4,062) and 9% behind late (7,356 vs 8,041), because A's sustained
  shot rate (1.64/s vs 1.20/s) wins once Daggers' charges are spent.
- B's on-hit is *higher* per hit than A's (137 vs 116) because it has 39 more SP; it lands 27% fewer times.
- B's Daggers (8 m radius) and ult bounces hit everyone in the area; A's extra damage is single target. In a
  three-enemy fight B's Daggers and ult roughly triple; A's do not.
- B is 14% less healthy (2,205 vs 2,577 HP). It suffers less from Disarm than A (its Daggers and ult don't
  need the gun) and more from Silence.

**Verdict: viable.** The numbers say a Celeste with no weapon items is not a gunless caster: Light Eater makes
Spirit Power the best gun stat she has. B trades ~10% long-fight single-target damage for more burst, area
damage and Lightning Scroll's area stun. It is the better build in team fights where enemies group (Daggers and
ult multiply), the worse one in long 1v1 duels and against stacked spirit resist. The case against it is that
everything is spirit damage, so one Spirit Resilience or Spellbreaker on the enemy hurts B more than A (A's
bullet half ignores spirit resist).

## 4. Third idea (speculative): Radiant Daggers T3 as a fire-rate engine

Daggers T3 adds +9% fire rate and +5% spirit amp per stack (6 stacks, 30 s). If a stack is gained per hero hit
(the files don't say), two Daggers on a three-hero group gives 6 stacks: **+54% fire rate and +66% spirit amp**
for 30 s. Fire rate multiplies both the bullet and the Light Eater on-hit, so for Build A at 28,800 that is
roughly 1.64 -> 2.3 sustained shots/s, i.e. on-hit DPS 191 -> ~270 before the amp. Rapid Recharge (5 charges)
would make the stacks trivial to keep. Spirit amps diminish when stacked (patch 2026-11-26), curve unknown.
This would make Daggers T3 the best upgrade in the kit; test it in the sandbox before planning around it.

Also speculative: **don't feed Dazzling Trick's barrier.** Its silence fires only if the barrier is destroyed
within 4 s. A 100-170 barrier breaks in under a second of focus fire, so the silence is near certain; a 400
barrier (SP 150 at T2) may simply expire. Spirit Power makes the barrier tankier and the silence less likely.
That is a reason not to buy duration or barrier items for it, and to take T3 (cd 18 s, +0.75 s silence) over T2.

## 5. What each build loses to

Both builds (two thirds or more of the damage is spirit):
- **Spirit resist**: Spirit Resilience 30%, Spellbreaker (65% off the next hit over 175: Daggers and the ult
  qualify, the 116-137 on-hits don't), Spirit Shielding, Indomitable, Escalating Exposure on the enemy side
  (17%), Fury Trance (40% active).
- **Spirit Power theft and damage penalties**: Spirit Sap and Focus Lens (-30 SP on Celeste), Silencer (-25%
  spirit damage), Afterburn T2 (-35% spirit), Inhibitor (-30%), Mirage Fire Scarabs (-20%).
- **Disarm**: no bullets means no on-hit, so a disarm removes 70-80% of Build A's damage and about half of B's
  (Disarming Hex, Cursed Relic, Phantom Strike, Sand Blast, Stake, Spirit Snare, Telekinesis, Silver).
- **Bullet denial**: Metal Skin (5 s), Plated Armor (30% deflect, 50% on-hit prevention, which probably
  includes Light Eater's on-hit; unknown).
- **Anti-heal** against Light Eater lifesteal: Healbane, Toxic Bullets, Decay, Spirit Burn, Crippling Headshot.
- **Divers**: 655 HP and the slowest move speed in the game. Gap closers (Phantom Strike, Shiv, Lash, Mo &
  Krill, Haze) reach her.

Build B in particular:
- **Silence**: Silence Wave (3 s), Focus Lens (4.5 s), Cursed Relic, Baba, Lady Geist, Paradox Time Wall.
  B's damage is abilities plus an on-hit that needs Light Eater cast first.
- **Counterspell** (one parried ability per 23 s: a Daggers volley or the ult).
- Shining Wonder is a held channel: stuns before the release waste it.

## 6. When to deviate

| you see | change | why |
|---|---|---|
| a diver or bullet carry on you (Haze, Shiv, Lash, any fed gun hero) | Bullet Resilience or Weapon Shielding at ~16k, before Boundless; Warp Stone if you need distance | 655 HP, 45th move speed |
| enemy spirit burst | Spirit Resilience or Spellbreaker as the 8th slot | spirit EHP 3,105 (A) / 2,657 (B) at ~29k |
| enemy stacks spirit resist or buys Spellbreaker | lean A (bullet half ignores spirit resist); Tankbuster ignores spirit resist on Daggers | |
| enemy has 2+ disarms | lean B (Daggers and ult don't need the gun); Unstoppable or Dispel Magic | |
| enemy groups up (front-line comps, Walker fights) | lean B, take ult T3 (+6 bounces) and Lightning Scroll | area damage multiplies |
| a 1v1 duel lane, enemy spread out | lean A | sustained shot rate wins long fights |
| enemy heals or lifesteals a lot | Healbane is free value (any spirit damage applies it; the on-hit keeps it up) | |
| enemy buys anti-heal | Leech (reduces healing reduction); stop counting on Light Eater lifesteal | |

## Compared with what top players buy

Added in step 2, after sections 1-6 were written. Source: `stats/heroes/celeste.md` (476 Eternus matches,
2026-12-01 to 12-11, build 6913, win rate 52.7%). Behaviour, not truth.

**What Eternus Celeste players buy.** A close-range spirit brawler with a cheap gun core. Near-universal: High-
Velocity Rounds 97%, Extra Regen 94% (first, at 1:11), Greater Expansion 91%, Torment Pulse 85%, Spirit
Shielding 81%, Opening Rounds 75%, Mystic Expansion 65%, Mystic Burst 63%, Grit 63%, Healbane 62%, Weapon
Shielding 60%. Later: Spirit Lifesteal 43%, Spellslinger 30%, Tankbuster 25%, Witchmail 23%, Superior Cooldown
23%, Escalating Exposure 14%. Two thirds max Light Eater first.

**Overlap with my builds.** Light Eater first (my whole analysis rests on it). Mystic Burst, Tankbuster,
Superior Cooldown and Escalating Exposure (Build B), Spirit Lifesteal and Escalating Exposure (Build A), Healbane
(my section 6). Missing from their lists: Extended Magazine, Rapid Rounds / Swift Striker, Spirit Shredder /
Rend, Spiritual Overflow, Mystic Vulnerability, Rapid Recharge, Lightning Scroll, Fortitude.

**Common items I left out, and my best explanation for each:**

| their item | my explanation | which side I think is right |
|---|---|---|
| Greater Expansion (91%) and Mystic Expansion (65%) | Light Eater's cone is 10 m (13 at T2). Every on-hit needs the target to have been flared first, so the *chance to flare* is a multiplier on the biggest damage source. My hand model assumed 100% flare hits; the calc doesn't model range. +30% range is a 13 -> 17 m cone and a bigger Daggers / Torment Pulse radius. | **Players know something my model assumed away.** Range is probably the cheapest way to raise real on-hit uptime. |
| Torment Pulse (85%, lift x10.6) | 25 + 0.23 x SP to the two closest enemies within 9 m every 1.4 s, +100 HP, 22% melee resist. If a pulse counts as "attacked by Celeste" on a flared enemy, every pulse also procs Light Eater's on-hit: at 116 per proc that is +83 DPS per target on top of the pulse's own ~42 DPS. That would be the best item in the game for her. | **Probably something players know that my pages can't see** (the on-hit proc rules are not in the files). If it does not proc, Torment Pulse is a decent close-range item, not a 85% item. Test 1 below. |
| Extra Regen first (94%), Grit, Spirit Shielding (81%), Weapon Shielding (60%) | Defence bought early and cheaply. My builds bought one Extra Health and then damage, leaving 1,267-1,777 HP and 0-8% resist through 14k. A close-range Celeste (Torment Pulse, 10 m cone) gets hit a lot. | Players are right about the need; my calc-ranked "damage per soul" ordering ignores that a dead Celeste deals 0. The Shielding barriers are triggered and not in the calc. |
| Spellslinger (30%, 59% win) | A Weapon T4: +11% fire rate and -10% reload per stack, 6 stacks, gained per ability or item cast, plus 5% CDR. Celeste casts Light Eater every 10 s and Daggers on charges, so it sits near +66% fire rate: the same conclusion as my Build A (fire rate multiplies bullet *and* on-hit), reached with one item instead of Rapid Rounds -> Swift Striker. | **The numbers agree with the players here; I missed the item** because the calc can't model stacks. Spellslinger likely beats Swift Striker for Build A from ~20k. |
| Opening Rounds (75%) | +8% weapon, +25% vs targets above 50%, **and +7 Spirit Power**: cheap hybrid stats. | Fine on both readings; I should have taken it instead of Spirit Shredder at 4,800. |
| Witchmail (23%), Cold Front (34%), Alchemical Fire (15%, 68% win, thin) | Spirit resist plus cooldown refunds; an early area slow; an area DoT that also shreds bullet resist. | Not checked in step 1. Alchemical Fire's 68% is on n=71. |

**Items I bought that they don't:**

- **Spiritual Overflow, Spirit Shredder / Rend.** Possibly undervalued: my arithmetic says Overflow alone
  lifts the 10 s fight from 2,377 to 2,982 at 14k. But its build-up rate at 1.7 shots/s is unknown (notes.md
  item 12); if it rarely fills, players are right to skip it.
- **Rapid Rounds -> Swift Striker, Extended / Titanic Magazine.** Players get fire rate from Spellslinger instead
  and skip ammo. Clip 8 at 1.72 shots/s empties in 4.6 s, so ammo is worth less to her than to Rem (the calc
  agrees: +24.5% for Extended Magazine vs +28% on Rem); I'd keep it in a gun build but it is a fair skip.
- **Build B's no-weapon plan.** Players are already close to it: their only weapon items are High-Velocity
  Rounds, Opening Rounds and Spellslinger, all of which give hybrid stats. The real difference is Rapid
  Recharge / Lightning Scroll (mine) vs Torment Pulse / Greater Expansion (theirs).

**Claims worth testing in the sandbox:**

1. **Does Torment Pulse proc Light Eater?** Flare a dummy, stand in 9 m with Torment Pulse, don't shoot, and
   watch for a second damage number on each pulse. Yes means Torment Pulse is the core item and my Build A is
   missing its biggest multiplier.
2. **Light Eater uptime vs Spirit Power.** At T2 with 40+ SP, duration (8 + 0.05 x SP) should be at least the
   10 s cooldown: recast before it expires and check whether the debuff ever drops. Also check whether Plated
   Armor's on-hit prevention blocks the on-hit.
3. **Radiant Daggers T3 stacks.** Hit one dummy, then three dummies together, and read Celeste's fire rate in
   the stat panel. If three hits give 3 stacks (+27% fire rate), Daggers T3 plus Rapid Recharge is a fire-rate
   engine (section 4) that no one in the sample builds toward (3% max Daggers first).
