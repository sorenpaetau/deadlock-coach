# Rem: builds from first principles

Written 2026-12-12, game build 6913. Step 1 was closed book: only `ontology/mechanics/*.md`,
`ontology/heroes/*.md`, `out/items.md` and `calc/deadlock_calc.py` were used. Calculator commands and full
outputs are in `logs/2026-12-12_theorycraft.md`. "Calc" below means `calc/deadlock_calc.py`; anything it
cannot model is marked "not in calc" and argued by hand. Souls are souls spent (the calculator sets boons
from the same number).

## 1. What the kit is, in numbers

| thing | number | what it means |
|---|---|---|
| Gun | 16.64 per bullet (+0.357/boon), 3.85 shots/s, clip 13, reload 2 s | burst 64 / sustained 40 at level 1, both 11th of 45. A real gun. |
| Clip vs reload | 13 shots = 3.4 s of fire, then 2 s reload | 37% of the cycle is reloading, so **ammo is unusually valuable**: Extended Magazine alone is +28% sustained DPS (calc). |
| Headshots | crit bonus -20% (x1.52 instead of x1.65, if the 1.65 patch note is right) | headshot items are worth less on Rem than on most heroes. |
| Health | 650 (+30/boon), 43rd of 45; regen 2/s (7th) | the second-lowest health pool in the game. Every "% of base HP" source (Vitality investment, Colossus) returns less on Rem than on anyone else. |
| Mobility | move 7.2 m/s (7th), sprint +4 (1st), 3 stamina | Rem escapes by moving, and by Tag Along (23 m jump to an ally). |
| Pillow Toss | 75 + **1.6 x SP**, cd 25 (18 at T1), 40 m range, 5 m radius (7 at T2), knockback; T2 -35% fire rate on hit; T3 +100 damage and +1 charge | the best spirit coefficient in the kit. Each landed hit takes 5 s off Rem's other cooldowns. |
| Tag Along | burst heal 15% of missing HP (+0.03 x SP) plus 42/s (+0.4 x SP) regen, to Rem *and* the ally, cd 40 (32 at T1) | heal grows with missing health, so it grows with max health. T2: +35% item range, item duration and **barrier effectiveness** while napping. T3: +15% SP and +35 SP while napping and for 10 s after. |
| Lil Helpers | spirit resist +12% burst (+15% at T3) and move speed to a followed hero; troopers heal 8/s | team utility; no damage number. |
| Naptime (ult) | 1.9 s channel, 24 m cast, 19 m radius (+3 at T2); sleep 4 s (+0.75 T2); wake damage 120 + **1.6 x SP**; 30% damage resist while channeling (50% + Unstoppable at T3, cd 200 -> 145) | an area team-fight win button. Interrupted channels refund half the cooldown. |

Damage shares: at the mid point (10,100 souls, no items) the gun is 68% of Rem's damage (hero sheet). +10% weapon
damage adds 54 per 10 s; +10 SP adds 32 per *rotation* (one Pillow plus one Naptime), i.e. about 1.8 per second.
Per soul, the gun wins early by a factor of 3-5 (calc: Extended Magazine 16.3 sustained DPS per 1k souls vs
Extra Spirit +34 Pillow damage per 1k souls, which is ~1.9 DPS at an 18 s cooldown).

Survivability comes from items, Tag Along (self heal, but only by leaving to an ally) and movement. Nothing in
the kit makes Rem tougher by itself except Naptime's channel resist.

## 2. Build A: what the numbers favour (gun Rem with resist-on-hit)

Idea: Rem's gun is 2/3 of his damage and his 2 s reload makes ammo worth more than raw damage. Cross the Weapon
4,800 step early (biggest jump in the investment table: +18% -> +46%), and fix the 650 HP with items that
*also* add weapon damage or that build resist while shooting.

| # | buy | cost (paid) | running total | why, in mechanics | calc before -> after |
|---|---|---|---|---|---|
| 1 | Extended Magazine | 800 | 800 | clip 13 -> 17 cuts the reload share of the cycle | sustained 46.2 -> 59.3 (+28.2%), best T1 per soul |
| 2 | Extra Health | 800 | 1,600 | 650 base HP is 43rd; +210 flat is a bigger % on Rem than on anyone | HP 860 -> 1,147 (+33%) |
| 3 | High-Velocity Rounds | 800 | 2,400 | component of Opening Rounds; +8% weapon | sustained +9.4% |
| 4 | Rapid Rounds | 800 | 3,200 | component of Swift Striker; +9% fire rate | burst +11.8% |
| 5 | Opening Rounds | +800 | 4,000 | +25% weapon vs targets above 50% HP (not in calc) on top of 8% | at 7k: +27.3% sustained with the threshold step, 16.0 per 1k, best of 12 candidates |
| 6 | Swift Striker | +800 | 4,800 | +20% fire rate | +18.8% sustained |
| 7 | Escalating Resilience | +2,400 (replaces Extended Magazine) | 7,200 | +18% weapon, +35% ammo, +75 HP, and up to **30% bullet resist** from hitting heroes (not in calc). Weapon spent 6,400 (+54%) | +47.1% sustained (13.9 per 1k) |
| 8 | Battle Vest | 1,600 | 8,800 | 18% bullet resist always, +22% weapon/+7% fire rate above 65% HP (not in calc) | bullet EHP +27.6% |
| 9 | Fortitude | +2,400 (replaces Extra Health) | 11,200 | +375 HP; Vitality spent 4,800 (+38% base HP step) | HP +~300 |
| 10 | Bullet Resilience | 3,200 | 14,400 | 35% bullet resist (+15% below 50% HP) | bullet EHP +61% (515 EHP per 1k souls, the best defensive buy on the list) |
| 11 | Ricochet | 6,400 | 20,800 | +18% fire rate, bullets bounce to 2 nearby enemies at 65% (bounces not in calc) | +21.6% sustained single target; more in fights |
| 12 | Leech | 6,400 (bought outright) | 27,200 | 30% bullet + 30% spirit lifesteal, +180 HP, +12% weapon, softens enemy anti-heal | +6.7% DPS, +15% HP, plus ~59 HP/s lifesteal at 196 sustained DPS (summed, overstated) |
| 13 | Intensifying Magazine | 1,600 | 28,800 | up to +45% weapon after 2.5 s of continuous fire (not in calc); +20% ammo | +8.1% from the investment step alone |

Slots: 9 at 28,800 (Escalating Resilience, Opening Rounds, Swift Striker, Battle Vest, Fortitude, Bullet
Resilience, Ricochet, Leech, Intensifying Magazine). No flex slot needed.

Calculator at the checkpoints (single target, no enemy resist):

| checkpoint | items | gun burst / sustained DPS | Pillow / Wake damage | max HP | EHP vs bullet / spirit |
|---|---|---|---|---|---|
| 4,800 (9 boons, tiers 1,1,1,1) | Ext Mag, Extra Health, Opening Rounds, Swift Striker | 122.8 / 79.6 | 102 / 147 | 1,213 | 1,213 / 1,213 |
| 14,400 (20 boons, tiers 2,2,2,2) | + Esc Resilience, Battle Vest, Fortitude, Bullet Resilience | 197.6 / 130.6 | 121 / 166 | 2,275 | 4,268 / 2,275 |
| 28,800 (28 boons, Pillow T3) | + Ricochet, Leech, Intensifying Magazine | 299.7 / 195.8 | 255 / 200 | 2,865 | 5,375 / 2,865 |

Not in those numbers: Opening Rounds +25%, Battle Vest +22%, Intensifying Magazine +45% (all conditional),
Ricochet bounces, Escalating Resilience's 30% bullet resist. With Escalating Resilience stacked, bullet resist
goes from 46.7% to 62.7% and **bullet EHP from 5,375 to 7,679** (2,865 / (0.82 x 0.65 x 0.70)).

Weak spot: spirit EHP 2,865 at 28,800. Swapping Intensifying Magazine for Spirit Resilience gives 188.5
sustained / EHP 5,487 vs bullet / 4,178 vs spirit (calc). Against any spirit-heavy lineup, do that swap.

## 3. Build B: Rem tank (the owner's example)

Idea: Naptime is a 24 m, 19 m-radius channel. A Rem who can stand in front of the enemy team for 1.9 s and then
Tag Along out is a front-line initiator. Buy health and resists; keep one ammo item so the lane is playable.

| # | buy | cost (paid) | running total | why | calc |
|---|---|---|---|---|---|
| 1 | Extra Health | 800 | 800 | flat HP | HP +33% |
| 2 | Extended Magazine | 800 | 1,600 | lane gun; +28% sustained | |
| 3 | Extra Regen | 800 | 2,400 | +2.5/s | regen 2 -> 4.5 |
| 4 | Battle Vest | 1,600 | 4,000 | 18% bullet resist | |
| 5 | Spirit Shielding | 1,600 | 5,600 | barrier 300 (+5/boon) on spirit burst; Vitality spent 4,800 (+38%) | |
| 6 | Fortitude | +2,400 | 8,000 | +375 HP, regen when out of damage | |
| 7 | Bullet Resilience | 3,200 | 11,200 | 35% bullet resist | |
| 8 | Spirit Resilience | 3,200 | 14,400 | 30% spirit resist | |
| 9 | Debuff Reducer -> Unstoppable | 1,600 + 4,800 | 20,800 | 5.5 s immune to stun/silence/sleep/root/disarm, so Rem reaches casting range; Naptime T3 then keeps it during the channel | |
| 10 | Healing Booster | 1,600 | 22,400 | +20% healing; Tag Along heals Rem *and* the ally | not in calc |
| 11 | sell Extra Regen (+400), Colossus | 6,400 | 28,400 net (28,800 gross) | +25% base HP, active 35% / 35% resist for 7 s, 24% slow aura 14 m | |

| checkpoint | gun burst / sustained | Pillow / Wake | max HP | EHP vs bullet / spirit |
|---|---|---|---|---|
| 5,600 | 90.9 / 62.6 | 93 / 138 | 1,521 | 1,855 / 1,521 |
| 14,400 | 107.0 / 73.7 | 110 / 155 | 2,250 | 4,221 / 3,214 |
| 28,800 | 135.2 / 93.1 | 224 / 169 | 3,256 | 6,110 / 4,652 (Colossus active: 9,400 / 7,156 by hand) |

Same nine items on Abrams at 28,800: HP 4,548, EHP 8,532 / 6,497 (calc). Rem gets **72%** of a natural tank's
effective health from the same souls, because 650 base HP shrinks every % source (at 28 boons Rem's base is 1,490 and
Abrams' 2,188, so the 60% Vitality investment is +894 HP on Rem and +1,313 on Abrams; Colossus +25% the same way).

### The arithmetic that decides it

| at 28,800 souls | Build A (gun) | Build B (tank) | B vs A |
|---|---|---|---|
| sustained gun DPS | 195.8 | 93.1 | **-52%** |
| EHP vs bullet (passive) | 5,375 (7,679 with Escalating Resilience stacked) | 6,110 (9,400 with Colossus on) | +14% (or -20% vs a stacked A) |
| EHP vs spirit | 2,865 (4,178 with the Spirit Resilience swap) | 4,652 (7,156 with Colossus on) | +62% (+11% vs the swap) |

At 14,400 the two builds have the **same bullet EHP** (4,268 vs 4,221) and B has 44% less gun DPS. The tank build
buys spirit resist and a 7 s Colossus window with half of Rem's damage.

**Verdict: not viable as a pure tank.** The kit has no tank multiplier: no damage reduction outside the ult
channel, no self-heal that keeps Rem at the front (Tag Along makes him leave), and the lowest-tier base HP. The
same souls make Abrams 40% tougher. What *is* viable is the tanky gun Rem of Build A: Escalating Resilience +
Battle Vest + Bullet Resilience gives more bullet EHP than the tank build's passive stats while keeping full
damage. The tank build earns its place only in one kind of game: the enemy has two or more spirit-burst heroes
and a stun/silence that keeps interrupting Naptime before T3 (see section 6); even there, Build A with Spirit
Resilience and Unstoppable swapped in for Ricochet gets most of the benefit.

## 4. Third idea (speculative): the Pillow battery

Pillow Toss is the only ability in Rem's kit with a 1.6 x SP coefficient *and* charges at T3, and every hit takes
5 s off Tag Along and Naptime. Rapid Recharge adds 2 charges (4 total), 30% faster charge interval, 14% CDR and
+14 SP for charged abilities.

Calc at 16,000 souls (Rapid Recharge, Improved Spirit, Extended Magazine, Extra Health, Mystic Vulnerability,
Spirit Strike, Battle Vest; Pillow T3): SP 86, **Pillow 313 per hit (358 with Mystic Vulnerability on)**, ~335 with
the charged-ability SP. Boundless Spirit next would take it to 381 (+68.5).

By hand: 4 charges, 8 s x 0.7 = 5.6 s between throws, so 4 throws land about 1,340 damage over ~17 s to every
enemy in a 7 m radius, with four knockbacks and four -35% fire-rate debuffs (T2), and take up to 20 s off
Naptime (145 s at T3). Single target that is less than Build A's gun (130 sustained x 17 s = 2,200 at 14,400),
so it only wins when pillows hit two or more heroes, or when the ult cooldown is what decides fights.

Unknowns that could kill it: whether "Cooldown On Pillow Hit 5s" applies per hero hit or per throw; what "8 s
between charges" means; whether Rapid Recharge's +14 SP applies to Pillow. Sandbox test listed in step 2.

A second speculative pairing: **Naptime + Lightning Scroll**. Wake damage is ultimate damage, so every sleeper
should take a 0.75 s stun 3 s after waking (and 150 + 0.35 x SP). With the 15%-per-CC diminishing rule (9 s
window) the stun lands at about 0.64 s. That is an area sleep followed by an area stun from one cast; cost
6,400, and the item's 24% slow on spirit damage also rides on Pillow. Not in calc.

## 5. What each build loses to

From `effects.md` and `removal_and_immunity.md`.

Build A (gun):
- **Bullet denial**: Metal Skin (immune to bullets 5 s), Plated Armor (30% deflect, 50% on-hit prevention),
  Bullet Resilience on the target. Armor Piercer is the answer for the last one, not for the first two.
- **Disarm**: Disarming Hex, Cursed Relic, Phantom Strike, Mo & Krill Sand Blast, Vindicta Stake, Silver Boot
  Kick / Tail Whack, Grey Talon Spirit Snare, Wraith Telekinesis. Two thirds of Rem's damage is the gun.
- **Fire-rate slows**: Rusted Barrel 32%, Suppressor 28%, Juggernaut 40% (on anyone shooting its owner),
  Hunter's Aura 15-30%, Kelvin Arctic Beam, Billy, Bebop Uppercut. They diminish when stacked.
- **Spirit burst** against 0% spirit resist (2,865 spirit EHP at 28,800).
- **Outgoing damage penalties**: Inhibitor -30%, Warden Flask -30% weapon, Silver / Violet -35%.

Build B (tank):
- **% max-HP damage** makes bought health worth less: Toxic Bullets bleed 1.9% max HP/s, Scourge 2.3% max
  HP/s, Siphon Bullets 2.5% per hit, Tankbuster 7.5% of current HP and ignores spirit resist, Decay 1.95%
  current HP/s.
- **Resist bypass**: Armor Piercer (ignores bullet resist), Tankbuster (ignores spirit resist), Crippling
  Headshot (-16% / -16%).
- **Anti-heal** on Tag Along: Healbane -35%, Toxic Bullets -40%, Decay -55%, Spirit Burn -70%. Unstoppable does
  not stop it.
- **Being ignored.** A tank with 93 DPS is not a threat; the enemy can shoot past it.

Both builds, Naptime itself:
- Unstoppable and Indomitable block the sleep. Dispel Magic cannot (ultimate debuff, and it can't be cast while
  slept). Divine Barrier (cast by an awake ally) and Cheat Death "remove all non-stun debuffs" with no
  "non-ultimate" exception in their text, so they may free a sleeper; the pages don't settle it.
- Any damage over 100 wakes a sleeper (Sleep Damage Threshold 100), so allies' DoTs (Toxic Bullets, Alchemical
  Fire, Afterburn) can wake targets early.
- Before Naptime T3 the channel is interruptible by stuns.

## 6. When to deviate

| you see | change | why |
|---|---|---|
| two or more spirit-damage heroes, or a fed spirit carry | Spirit Resilience instead of Intensifying Magazine (A); move it before Ricochet | spirit EHP 2,865 -> 4,178 |
| enemy buys Metal Skin / Plated Armor, or has 2+ disarms | shift to the Pillow battery items (Rapid Recharge, Improved Spirit) and Spirit Snatch; skip Ricochet | spirit damage goes through both |
| enemy stacks bullet resist (Bullet Resilience, Battle Vest) | Armor Piercer instead of Ricochet | ignores bullet resist on 60% of bullets |
| enemy heals (Abrams, Lash, Mo & Krill, Infernus lifesteal, any healer) | Toxic Bullets (3,200) before Ricochet | -40% healing; +27% sustained at 7k anyway |
| Naptime keeps getting interrupted before T3 (stuns: Infernus, Seven, Billy, Paige...) | Unstoppable before the late T4s, rush Naptime T3 | the channel only becomes uninterruptible at T3 |
| a diver keeps reaching you (Shiv, Haze, Lash, Mo & Krill) | Bullet Resilience earlier, Unstoppable or Spellbreaker vs a spirit diver | 650 base HP |
| your carry is fed and gets focused | the "backpack" variant: Divine Barrier / Guardian Ward (+35% barrier while napping at Tag Along T2), Healing Booster | barrier 600 -> 810 on the carry (not in calc) |
| enemy has a lot of anti-heal | Leech earlier (it reduces healing reduction) | |

## Compared with what top players buy

Added in step 2, after sections 1-6 were written. Source: `stats/heroes/rem.md` (366 Eternus matches,
2026-12-01 to 12-11, build 6913). Behaviour, not truth.

**What Eternus Rem players buy.** A support Rem. Hero-specific core (lift vs all heroes): Guardian Ward 93%,
Healing Booster 80%, Divine Barrier 63%, Echo Shard 28%, Healing Nova 23%, Restorative Locket 25%, Cursed Relic
31%. Early: Extra Charge 88%, Grit 86%, High-Velocity Rounds 84%, Opening Rounds 69%. Mid: Improved Spirit 52%,
Rapid Recharge 36%, Mystic Expansion 31%, Tankbuster 23%. Half max Tag Along first, 41% Pillow Toss. Average K/D
3.3/5.1, win rate 49.7%.

**Overlap with my builds.** High-Velocity Rounds and Opening Rounds (Build A, items 3 and 5). Healing Booster
(Build B, and the "backpack" deviation in section 6). Extra Charge-style charges, Rapid Recharge, Improved and
Boundless Spirit, Superior Cooldown (the speculative Pillow battery, section 4). Almost nothing else: none of
Extended Magazine, Swift Striker, Escalating Resilience, Battle Vest, Fortitude, Bullet Resilience, Ricochet,
Leech or Intensifying Magazine shows up in their top lists.

**Common items I left out, and my best explanation for each:**

| their item | my explanation | which side I think is right |
|---|---|---|
| Guardian Ward (93%) / Divine Barrier (63%), Healing Booster (80%), Healing Nova | Their value lands on *teammates*. Tag Along T2 adds 35% barrier effectiveness and item duration/range while napping, so a 600 barrier becomes 810 on whoever Rem rides. The calculator is single-hero, so it scores these as near zero. I flagged this as a deviation, not the core. | **Players know something my tools can't see.** The fact that half of them max Tag Along first also suggests Rem *can* use items while napping (my open question 5 in notes.md). The calc needs an "ally value" view before it can rank support items at all. |
| Extra Charge (88%, bought at 5:22) | Pillow Toss already has 1 charge at base, so Extra Charge doubles Pillow from the first minutes, and every Pillow hit cuts 5 s off Tag Along and Naptime. The calc scored it as +7 SP. My Pillow battery idea reached the same item family but only for late game. | **Players know it; my calc undervalued it.** Charges are not modelled. |
| Echo Shard (28%, 58% win, lift x23) | Resetting one imbued cooldown: on Naptime that is two area sleeps per fight, on Tag Along two heals. I only looked at it as +14 SP. | Players know; the calc doesn't model cooldowns at all. A second 4 s area sleep is plausibly worth more than any gun T4. |
| Grit (86%) | The component of Guardian Ward, and a 200 barrier in lane. | Follows from the support plan. |
| Cursed Relic (31%, 48% win) | Interrupts channels and removes buffs; a support utility pick. | Neutral; its win rate doesn't argue for it. |
| Trophy Collector (30%, 44% win), Restorative Locket | Economy / sustain picks for a low-farm role. | Trophy Collector's 44% win rate is the weakest number on the page; no reason to copy it. |

**Items I bought that they don't, and why the difference may exist:**

- **The gun (Extended Magazine, Swift Striker, Escalating Resilience, Ricochet).** My numbers say the gun is
  68% of Rem's damage and Extended Magazine is +28% sustained DPS for 800 souls. Two readings: (a) players
  undervalue Rem's gun because "support hero" is the consensus; (b) a support Rem spends much of a fight napping
  on an ally, and if he can't shoot while napping, real gun uptime is far below the dummy DPS. I think (b)
  explains most of it, but not all: High-Velocity Rounds and Opening Rounds at 84% / 69% show that players *do*
  buy cheap weapon damage early, and stop there. The cheap ammo items (Extended Magazine, Titanic Magazine) are
  the place where they are most likely undervaluing the numbers.
- **The tank items (Bullet Resilience, Fortitude, Battle Vest).** Players don't buy self-defence; they buy
  barriers for others. Consistent with my Build B verdict (Rem is a poor tank), and with Divine Barrier's
  ability to cast on yourself when needed.

**Claims worth testing in the sandbox:**

1. **Can Rem shoot and use items while napping?** Ride an ally bot in Tag Along, try to fire, and cast Divine
   Barrier on the carrier and on a third hero. Read the barrier number: 600 -> 810 confirms T2's +35% "barrier
   effectiveness" applies to item barriers. This one answer decides between gun Rem and backpack Rem.
2. **Extra Charge on Pillow at T0, and "Cooldown On Pillow Hit".** Buy Extra Charge, throw two Pillows into
   two dummies standing together, and time Naptime's cooldown before and after. -5 s per throw vs -10 s per
   throw (per hero hit) changes how strong the Pillow battery is.
3. **Gun Rem's dummy DPS at 4,800 souls** (Extended Magazine, Extra Health, Opening Rounds, Swift Striker):
   the calc says 79.6 sustained, 122.8 burst, +25% more vs a target above 50% HP. If the dummy agrees, a lane
   Rem that delays Guardian Ward by one item is giving up ~70% more gun damage for it.
