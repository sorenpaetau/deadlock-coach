# Wiki lookups: settling what the game files could not

Date: 2026-12-12. Read page by page in the built-in browser (17 page views, one tab, no scripts).
Source: the Deadlock Wiki (deadlock.wiki), licence CC BY-NC-SA 4.0. Everything below is **paraphrased**; numbers
and formulas are recorded as given. Each wiki fact carries `[wiki]`. Wiki pages are themselves partly generated
from game files (deadbot) and partly hand-written; where the wiki disagrees with itself, that is noted.
This page does not edit the other mechanics pages; see "Proposed edits" at the end. Log:
`logs/2026-12-12_wiki_lookups.md`.

---

## 1. Dispel Magic: what it removes

**Answer.** Purges every non-ultimate negative effect on you; cannot be cast while Stunned or Slept `[wiki]`.
The wiki keeps a curated list of what it removes (below). It is a "removed" list only; it does not list
"not removed" entries, so absence from the list is not proof of immunity. Divine Barrier, Victor's Shocking
Reanimation and Yamato's Shadow Transformation *do* remove ultimate debuffs; Dispel Magic, Haze Smoke Bomb T3,
Kelvin Frozen Shelter T3, Viscous Cube T3 and Dynamo Quantum Entanglement T3 do not `[wiki]` (Status Effects,
"Purge" table).

- Page: *Dispel Magic*, https://deadlock.wiki/Dispel_Magic, sections "Hero abilities removed by Dispel Magic"
  and "Items that are removed by Dispel Magic". Update history on the page: cooldown 45 → 52 s (2026-11-26),
  40 → 45 s (2026-05-22), spirit resist 16 → 10% (2026-04-30) `[wiki]`.
- Also: *Status Effects*, https://deadlock.wiki/Status_Effects, section "Countering Debuffs → Purge".

**Hero abilities removed** `[wiki]` ("after Tn" = only once that upgrade is taken; qualifiers as on the page):

| hero | removed |
|---|---|
| Abrams | Siphon Life (1 damage tick), Shoulder Charge (after T1) |
| Apollo | Disengaging Sigil, Riposte |
| Baba | Threadsap, Baba's Brew |
| Bebop | Exploding Uppercut, Sticky Bomb (bomb falls to the ground), Grapple Arm (after T1; also briefly right after the drag, via its slow) |
| Billy | Bashdown, Blasted |
| Calico | Gloom Bombs (after T2) |
| Celeste | Light Eater, Dazzling Trick |
| Deadman Danny | Chimera Mk1, Jettison Fuel |
| Drifter | Rend (after T3), Stalker's Mark |
| Dynamo | Kinetic Pulse |
| Graves | Jar of Dead (after T2), Grasping Hands, Essence Theft |
| Grey Talon | Rain of Arrows (after T1), Spirit Snare |
| Haze | Sleep Dagger (after T1), Fixation |
| Holliday | Powder Keg, Crackshot |
| Infernus | Napalm, Flame Dash (incl. the 1 s lingering burn), Afterburn |
| Ivy | Entangling Thorns, Stone Form |
| Kelvin | Frost Grenade, Arctic Beam |
| Lady Geist | Life Drain, Malice |
| Lash | Ground Strike (after T2), Flog (after T1) |
| McGinnis | Spectral Wall |
| Mina | Love Bites |
| Mirage | Fire Scarabs, Dust Devil, Djinn's Mark |
| Mo & Krill | Scorn (if cast at the same time; and T3 debuffs), Burrow, Sand Blast |
| Paige | Bookwyrm, Captivating Read |
| Paradox | Pulse Grenade, Time Wall, Kinetic Carbine |
| Pocket | Barrage, Enchanter's Satchel (after T3) |
| Rat King | Scrap Grenade, Rat Swarm |
| Rem | Pillow Toss |
| Seven | Lightning Ball (after T2), Static Charge, Power Surge (after T3) |
| Shiv | Serrated Knives, Slice and Dice |
| Silver | Boot Kick, Entangling Bola |
| Silver (Transformed) | Mauling Leap, Tail Whack |
| Sinclair | Vexing Bolt (after T1) |
| Solomon | Setup Bishop, Rook Battery |
| The Doorman | Call Bell, Luggage Cart |
| Venator | Consecrating Grenade, Hex-Lined Snap Trap |
| Victor | Pain Battery (after T1), Aura of Suffering (1 damage tick and T1 debuffs) |
| Vindicta | Stake, Crow Familiar |
| Violet | Flow State, Still Life |
| Viscous | Splatter, Puddle Punch |
| Vyper | Screwjab Dagger, Lethal Venom |
| Warden | Alchemical Flask, Binding Word |
| Wraith | Card Trick |
| Yamato | Power Slash (after T1), Flying Slash, Crimson Slash |

No hero ultimate appears in the list, matching the "non-ultimate" rule.

**Item debuffs removed** `[wiki]`:
- Weapon: Stalker, Slowing Bullets, Spirit Shredder Bullets, Weakening Headshot, Hollow Point, Point Blank,
  Spirit Rend, Toxic Bullets, Capacitor, Crippling Headshot, Crushing Fists, Silencer.
- Vitality: Healbane, Lifestrike, Inhibitor, Siphon Bullets (the attacker keeps its gained health stacks),
  Phantom Strike.
- Spirit: Rusted Barrel, Spirit Strike, Bullet Resist Shredder, Cold Front, Mystic Slow, Mystic Vulnerability,
  Slowing Hex, Spirit Sap, Suppressor, Decay, Disarming Hex, Knockdown (only the pre-stun debuff; not the stun),
  Silence Wave, Spirit Snatch, Arctic Blast, Escalating Exposure, Focus Lens, Lightning Scroll, Mystic Reverb,
  Spirit Burn, Vortex Web.
- Item debuffs **not on the list** (so unconfirmed, not proven immune): Cursed Relic, Alchemical Fire (a ground
  zone), Hunter's Aura and Juggernaut auras, Mystical Piano (Street Brawl).

**Compared with ours.**
- `removal_and_immunity.md` "Not in the game files" #1, #2, #3: now largely answered. Item debuffs incl. all
  anti-heal items (Toxic Bullets, Crippling Headshot, Healbane, Inhibitor, Decay, Spirit Burn) **are removed**;
  Seven's Static Charge and Knockdown's pre-stun delay **are removed**; Lightning Scroll is removed.
- `healing_and_antiheal.md` "Not in the game files" #5 ("Dispel Magic is unknown") → answered: yes for all six
  anti-heal items and for Napalm, Stalker's Mark, Consecrating Grenade, Crow Familiar, Lethal Venom.
- `removal_and_immunity.md` line 45 says Divine Barrier removes "non-stun debuffs"; the wiki adds that Divine
  Barrier also removes **ultimate** debuffs `[wiki]` (Status Effects purge table).

## 2. Resistances: how sources and shred combine

**Answer.** Resists of one type **multiply**: total = 1 − (1−R1)(1−R2)… Shred (resist reduction) sources are
combined the same multiplicative way **separately**, and the total shred is then **subtracted** from the total
resist. The result can go negative, which acts as a damage amp (−30% resist = 130% damage taken) `[wiki]`.
Worked example on the page: 40% and 20% resist → 52%; 25% and 20% shred → 40%; final 52 − 40 = 12% `[wiki]`.
Consequence: shred is worth more against high-resist targets `[wiki]`.

Other facts on the page `[wiki]`:
- Bullet resist reduces all weapon damage **including melee**; Melee Resist is a second, separate layer vs melee.
- Pure Damage Resist exists; its only source is Rat King's Rule, Ratannia!
- Crit Reduction (innate, not modifiable): Seven 55%, Mo & Krill 20%, Silver (Transformed) 20%, Rem 10%,
  Viscous 10%.
- Allied Walkers give 15% bullet, 15% spirit and 15% melee resist nearby.
- Boon and spirit-scaled innate resists stack additively with each other.

- Page: *Damage Resistance* (redirected from Bullet_Resist), https://deadlock.wiki/Damage_Resistance, section
  "Calculation". No date given for the formula.
- **Compared with ours.** `damage_and_stacking.md` line 67-69 ("Resist stacking itself … has no formula") and
  "Not in the game files" #2 → settled: multiplicative, shred multiplicative then subtracted.
- `macro.md` Mid Boss row "50% resist-reduction resistance" is consistent: the *Midboss* page says shred is
  only 50% as effective there `[wiki]`.

## 3. Weapon damage: items plus investment bonus

**Answer (partly).** The formula on the page is
`Final = [(Base bullet damage × DMG multiplier) + flat bonus] × falloff × resistances × crit multiplier` `[wiki]`.
The page treats the item % and the Weapon investment % as the same kind of stat ("Bonus Weapon Damage", from
items **and** Weapon shop investment), which implies one summed multiplier, but it does not state "additive"
in so many words. Flat weapon damage (Headshot Booster +45, Headhunter, Lucky Shot) is added after the %
multiplier and is still affected by falloff, resist and crit `[wiki]`.

Further facts `[wiki]`:
- Falloff: damage drops **linearly** from 100% to 10% across the falloff range.
- Melee damage scales with weapon damage at 50%. "Bullet"-worded effects (Metal Skin, Toxic Bullets) don't
  apply to melee; some others (Slowing Bullets, Weighted Shots) do.
- Spread-shot weapons apply all rules per pellet, except Drifter, Grey Talon's Rain of Arrows and Split Shot.

- Page: *Weapon Damage*, https://deadlock.wiki/Weapon_Damage, sections "Weapon Damage Formula", "Flat Weapon
  Damage", "Damage Falloff".
- The *Damage Amplification* page (https://deadlock.wiki/Damage_Amplification, under construction, formula
  marked outdated after the 2026-11-26 rework) says amps in the same category mostly add, amps in different
  categories multiply, and non-instance outgoing amps/reductions stack diminishingly with each other `[wiki]`.
- **Compared with ours.** `damage_and_stacking.md` line 44 `[inferred]` says damage drops "on a curve
  (bias 0.5)"; the wiki says linear. Our calculator's additive treatment is consistent with the wiki formula.

## 4. Headshot multiplier

**Answer.** Heroes, troopers, neutrals and guardians take **1.65×** on a headshot. Per hero:
`crit multiplier = 1 + 0.65 × (1 + Crit Bonus Scale) × (1 − Crit Reduction)` `[wiki]`.
Crit Bonus Scale (attacker side) is negative for several heroes: Baba −20, Billy −20, Celeste −25,
The Doorman −30, Drifter −45, Kelvin −25, Nurse Harrow −40, Rem −20, Solomon −20, Violet −20, Vyper −30 `[wiki]`.
Crit Reduction (target side) as in §2. Deadman Danny, Graves and Paige cannot crit (Paige still procs
headshot items); Viscous and Yamato alt-fires cannot crit `[wiki]`.

- Page: *Weapon Damage*, section "Crit Multiplier".
- **Compared with ours.** `damage_and_stacking.md` lines 26 and 35-36 and "Not in the game files" #1: the
  1.25 convar is not the hero multiplier; 1.65 is. `celeste.md` line 11 "headshot x1.487 (hero crit bonus
  −25%)" matches the wiki formula exactly (1 + 0.65 × 0.75 = 1.4875). `celeste.md` line 151 ("Unsettled") can
  be closed. Note: the 1.5 trooper convar in `macro.md` line 114 conflicts with the wiki's 1.65 for troopers;
  not settled here.

## 5. Healing reduction: stacking

**Answer.** Different anti-heal sources **multiply**: total = 1 − (1−R1)(1−R2)… (two 40% sources = 64%, not
80%). The **same** source applied twice (e.g. two enemies with Toxic Bullets) does not stack: only the first
applies. Exception: Healbane from several players stacks diminishingly. Incoming-heal amps combine the same
way, and then net incoming healing = total amp − total reduction. Final heal = heal × (1 + incoming) ×
(1 + outgoing). Outgoing healing amps (Healing Booster, Healing Tempo) add together with no cap `[wiki]`.

Further `[wiki]`:
- Almost all healing is affected, **except** base regen at home, Siphon Bullets and Lady Geist's Soul Exchange.
- Pocket's Affliction T3 is 100% and ignores incoming-heal amps.
- Cheat Death applies −60% healing to its user for 4.5 s; enhanced Cheat Death gives +30% incoming healing;
  Nurse Harrow's Wretched Vapors T2 gives +20%.
- Medic pack: 13% of missing HP + 150 + 2/min, divided by the number of nearby heroes. Healing snack: 14% max HP
  over 4 s. Base: 6% max HP/s + 60/s.

- Page: *Healing*, https://deadlock.wiki/Healing, sections "Incoming Healing", "Calculation".
- **Compared with ours.** `healing_and_antiheal.md` line 42-43 and "Not in the game files" #1 → settled.
  #3 partly: the wiki says almost all healing sources are affected, with the three exceptions above.
  `macro.md` line 138 (medic pack 13% + 150 + 2/min) matches; the wiki adds that it is split by nearby heroes.

## 6. Investment bonuses

**Answer.** The table matches ours exactly `[wiki]`:

| souls in category | Weapon dmg % (cum.) | Spirit Power (cum.) | Health % (cum.) |
|---|---|---|---|
| 800 | 9 | 7 | 9 |
| 1,600 | 12 | 11 | 12 |
| 2,400 | 15 | 15 | 15 |
| 3,200 | 18 | 19 | 20 |
| 4,800 | 46 | 38 | 38 |
| 6,400 | 54 | 45 | 42 |
| 8,000 | 62 | 52 | 46 |
| 11,200 | 74 | 59 | 50 |
| 16,000 | 86 | 66 | 54 |
| 22,400 | 100 | 75 | 60 |
| 28,800 | 115 | 100 | 66 |

Units: weapon damage %, flat Spirit Power, health % `[wiki]`. Selling an item loses its investment `[wiki]`.
The vitality % multiplies **base health (starting + boon health) only**; flat bonus HP from items is added
after and is not scaled: `Max HP = (base + boons × HP/boon) × (1 + vitality %) + bonus HP` `[wiki]`.
(The Health page's prose says vitality bonuses start "at 8%" and its worked example uses 10% per item; both are
older than its own table, which says 9%.)

Related facts from the *Items* page `[wiki]`: 9 item slots of any type, plus 3 Extra Slots unlocked by
destroying enemy Walkers (12 total); at most 4 active items; selling refunds half, full refund if sold before
leaving the shop area; 156 normal-mode items + 17 Street Brawl legendaries.

- Pages: *Items*, https://deadlock.wiki/Items, section "Investment bonuses"; *Health*,
  https://deadlock.wiki/Health, "Maximum Health" and "Sources"; *Weapon Damage*, "Sources".
- **Compared with ours.** `economy_and_slots.md` lines 31-50 confirmed; the two `[inferred]` units (weapon %,
  flat spirit power) are confirmed. Slots: "9 base + 3 flex = 12" (line 67) confirmed; the 9-vs-12 conflict
  in AGENTS.md is settled. Full-refund window (macro.md "Not in the game files" #10): exists, while still in
  the shop area.

## 7. Infernus Afterburn T2

**Answer.** Afterburn T2 makes the **burning enemy deal −35% spirit damage** (an outgoing spirit-damage
reduction on the target) `[wiki]`. It is **not** lifesteal. Infernus's lifesteal comes from Napalm T2 (+20%
lifesteal, only against napalmed targets) and Concussive Combustion T2 (explosion lifesteal) `[wiki]`.
Unstoppable suppresses the Afterburn T2 and Silencer spirit-damage reductions while active `[wiki]`.

Afterburn details `[wiki]`: 14 DPS (+0.66×SP) burn; base and max burn 3 s; build-up 8.1% per bullet, 15.4%
per headshot; each bullet extends 0.5 s, headshot 1 s; T1 +16 DPS, T3 +3 s max duration. Ticks every 0.5 s.
Build-up is reduced by distance falloff; light melee 20% build-up (+1.5 s), heavy 35% (+3 s). Debuff resist
shortens duration but not build-up. Dispellable.

- Page: *Infernus* (redirected from Afterburn), https://deadlock.wiki/Infernus, section "Abilities →
  Afterburn"; update history: Napalm T2 lifesteal 15 → 20% (2026-10-30).
- **Compared with ours.** `infernus.md` line 65 (T2: −35% spirit) is correct. `healing_and_antiheal.md`
  line 87 ("Afterburn T2 / Napalm T2 | lifesteal") is **wrong** for Afterburn; it should be Napalm T2 and
  Concussive Combustion T2. `effects.md` line 464 (the hand-written version before 2026-12-12; the page is
  now generated) matches the wiki.

## 8. Celeste

**Answer.**
- **Radiant Daggers amp:** +6% spirit damage per stack, max 6 stacks = **36%** at base; T3 adds +5% per stack
  (11% × 6 = **66%**) and +9% fire rate per stack `[wiki]`. Stacks come from hitting enemy heroes; buff 30 s.
  Since 2026-11-26 the amp also applies to flat spirit damage from items such as Stalker `[wiki]`. Per-stack
  value was cut 7 → 6% on 2026-11-04 `[wiki]`. Neither 48% figure appears.
- **Shining Wonder bounces:** 8 base, T3 +6 = **14** `[wiki]`.
- **Light Eater:** enemies hit by the flare take extra spirit damage (15 + 0.34×SP, T3 +22 and more scaling)
  **each time Celeste's bullet hits them** while the debuff lasts (8 s); she gets 18% spirit lifesteal
  (T1 +15%) `[wiki]`. Both light and heavy melee also detonate the full bonus `[wiki]`. Whether Torment Pulse or
  other item damage triggers it: **not on the wiki pages read**. Blocked by Plated Armor's on-hit prevention;
  dispellable `[wiki]`.
- Other: Celeste's crit bonus scale −25% `[wiki]`.
- Wiki self-conflict: the Shining Wonder card shows T2 "+90 damage", but the page's own update history says T2
  was cut 90 → 80 on 2026-11-04. Our `celeste.md` line 75 also says +90 (from game files). Leave as is; flag.

- Page: *Celeste*, https://deadlock.wiki/Celeste, sections "Abilities", "Update history".
- **Compared with ours.** `celeste.md` lines 63, 66 (6% per stack, 6 stacks, T3 +5%) and 73, 76 (8 bounces,
  T3 +6) are confirmed. Line 96 "Bounces 8: only one hit counted" and line 146 "Damage 21.0 (On Bullet Hit):
  per hit … not in the files" → it is **per bullet hit (and per melee) while the debuff lasts**.

## 9. When the ultimate unlocks

**Answer.** Both numbers are right; they count differently. The wiki counts **total souls including the 600
starting souls**: ability unlocks at 600 (start), 1,100, 2,000, and the ultimate at **3,800** `[wiki]`.
Our file thresholds (0, 500, 1,400, 3,200) are exactly 600 lower at every row, so they count souls **earned
after the start** `[inferred]`. Max boon 35; 32 ability points; tier costs 1, 2 and 5 points `[wiki]`.
The first three unlocks can only go to non-ultimate abilities `[wiki]`. If a player loses haunted souls they
keep their level but lose progress toward the next `[wiki]`.

- Page: *Boon*, https://deadlock.wiki/Boon, sections "Leveling Up", "Reward breakdown", "Ability Points".
- **Compared with ours.** `economy_and_slots.md` line 56 ("0, 500, 1,400 and 3,200") is correct in
  souls-earned terms but will be read against the HUD total; add the +600 note. Tier costs 1/2/5 (assumed in
  `celeste.md` line 152 and hero sheets) are confirmed.

## 10. Mid Boss, Rejuvenator, Soul Urn

**Answer.**
- **Mid Boss bounty: 1,500 + 25/min** to the killing team, split equally; it was cut from 3,000 (+50/min) on
  2026-10-30 `[wiki]`. Plus 2 permanent buffs per player `[wiki]`. HP 12,500 + 250/min (2026-11-26) `[wiki]`.
  Shield 35 + 5/min; 35% debuff resist; fire-rate slows and shred only 50% effective; damage +30%
  (2026-11-26) `[wiki]`. Respawn 7 / 6 / 5 min `[wiki]`.
- **Rejuvenator:** 3 crystals drop; each heavy-melee claim gives the team one credit (max 3 per Mid Boss), fully
  heals the claimer, and pays a team-split bounty. Either team can claim. A credit revives the player in place
  at 100% HP after 3 s; one credit per player per Mid Boss; buff lasts 3 min `[wiki]`. Crystal bounty:
  the *Souls* page says **500 + 9/min**; the *Midboss* page says 1,500 + 9/min (looks like a typo) `[wiki]`.
  Drop timer 6 – 9 s by net-worth lead (7.5 s even) `[wiki]` (2026-11-29).
- **Soul Urn:** 250 + 70/min, value fixed at the minute it spawns; orbs on delivery can be denied; an ally who
  secures an orb splits it 50/50 with the courier; courier also gets 4 permanent buffs `[wiki]`. Spawns 10:00,
  every 5 min, alternating Yellow/Green, first always Yellow `[wiki]`. Starts to decay 45 s after pickup, gone
  45 s later `[wiki]`. Urn carrier: +2 m/s move speed, +1 stamina, +25% stamina regen, 100% slow resist; no
  ziplines/teleporters/parry `[wiki]`. Rem's Tag Along, Mirage's Traveler, Sinclair's assistant teleport and
  Viscous' Goo Ball make the carrier drop it `[wiki]`.

- Pages: *Midboss*, https://deadlock.wiki/Midboss ("Death", "Rejuvenator Credit", update history); *Soul Urn*,
  https://deadlock.wiki/Soul_Urn ("Reward", "Anti-stalling", "Carrying the Urn"); *Souls*,
  https://deadlock.wiki/Souls ("Soul Values" table).
- **Compared with ours.** `macro.md` line 258 conflict → settled for the convar (1,500 + 25/min); the 3,000
  figure is pre-2026-10-30. Line 270 (rejuvenator 500 + 9/min) matches *Souls*. Line 225 (urn 250 + 70/min)
  confirmed; line 226 "+35% runner bonus" is not on the wiki; the wiki's split rule is 50/50 for orbs an ally
  secures. Line 269 "One credit per ally" confirmed.

## 11. Unsecured ("haunted") souls

**Answer.** Conversion is **per second**: each second 0.401% of the current haunted souls are secured, plus a
flat base that starts at 1.28/s and grows with the global bounty growth (8%/min per the page). If your team
trails, the percentage rises up to 0.70175%/s (max at a 20% net-worth gap). Worked examples: 1,000 haunted
souls secure at about 6.34/s at 10:00 and 9.34/s at 20:00 `[wiki]`. Secure rate +7% on 2026-11-29 `[wiki]`.
On death: a Soul Bag drops if you carry at least 50 + 5/min haunted souls; anyone (either team) takes it with a
heavy melee; it lasts 3 min; below the threshold the souls are simply lost `[wiki]`. Haunted souls can be
spent but are spent after secured souls `[wiki]`.

**Soul orbs.** Trooper bounty is split 50% ground orb (own team only, cannot be denied) and 50% floating orb
(either team can claim) `[wiki]`. Ground orbs vanish after 18 s, "scaling to" 40 s after 10:00 (the page
gives no per-minute rate) `[wiki]`. Floating orbs pop after about a second and go to the owning team if
unclaimed and someone is in range `[wiki]`. Sharing range: 45 m from the orb or 30 m from the killer `[wiki]`.

Also on the *Souls* page `[wiki]`: hero kill share table (1 player 125% … 6 players 49.8%); first blood +175;
losing team gets up to +28.5% souls from troopers/haunts/sinners/objectives, ignoring the first 3k of
difference; kills on richer-than-average heroes pay up to +92%; Unstable Rift 1,482 + 222/min, starts scaling
at minute 13, split equally; Sinner's Sacrifice 310 + 4.65/min; haunts 43 / 85 / 189 base.

- Page: *Souls*, https://deadlock.wiki/Souls, sections "Haunted Souls", "Soul Orbs", "Soul Values",
  "Comeback Mechanics".
- **Compared with ours.** `macro.md` line 172 and "Not in the game files" #7: unit is per second; the file
  values (0.00401, 1.28) are the current ones; the trailing bonus (up to +75%) matches 0.401 → 0.70175.
  Line 174 confirmed. Line 124 / #14 (ground orb +4 s/min vs +2 s/min): wiki gives only "18 s → 40 s after
  10:00", not settled. Line 150 Sinner's 155 vs wiki 310: not settled (the wiki figure may be per full
  jackpot). Line 241 Rift 1,260 + 222/min vs wiki 1,482 + 222/min from minute 13: same slope, different
  base; not settled. Line 321 comeback values 0.92 and 1.285 match the wiki's +92% and +28.5%.

## 12. Smaller questions

- **Siphon Bullets slot:** **Vitality**, tier 4 (6,400) `[wiki]` (*Dispel Magic*, *Items*, *Weapon Damage*,
  *Healing* pages). Its health steal ignores healing reduction `[wiki]` (*Healing*). Ours:
  `healing_and_antiheal.md` line 102 says "Weapon T4": wrong.
- **Cheat Death:** −60% healing on the user for 4.5 s (same as its invulnerability window); also −60% damage
  dealt `[wiki]` (*Healing*, *Damage Amplification*). Confirms `healing_and_antiheal.md` line 32 and
  `removal_and_immunity.md` line 46.
- **Rem, Tag Along:** Rem jumps to an ally (23 m) and rides on them; both get a burst heal of 15% of missing
  health (+0.03×SP) then 42/s (+0.4×SP) regen for 2 s; hopping to another ally re-applies once per ally and
  resets the duration (5.5 s); cooldown 40 s (T1 −8 s). While napping Rem is untargetable and immune to damage,
  his items and self-casts target the ally; he is knocked off by an ultimate stun. T2: +35% item range,
  duration and barrier effectiveness while napping; T3: +15% and +35 spirit power while napping and 10 s after.
  Using it drops the Soul Urn `[wiki]` (*Rem*, https://deadlock.wiki/Rem). Tooltip-level match with `rem.md`
  lines 50-58; new: untargetable and damage-immune while napping, burst applies on arrival, regen stops if
  knocked off. `rem.md` line 92 lists "cd 32 s" (base 40 s minus T1) - fine if T1 is assumed.
- **Metal Skin vs Haze Fixation:** Metal Skin blocks all weapon damage (incl. Fixation's weapon damage and NPC
  weapon damage) but **on-hit effects and build-ups still land** (Fixation stacks and its T1 spirit damage,
  Djinn's Mark, Slowing Bullets). It does not block Paradox's Kinetic Carbine (spirit). It gives no bullet
  evasion `[wiki]` (*Metal Skin*, https://deadlock.wiki/Metal_Skin, "Notes"). Melee is not blocked (*Weapon
  Damage* page: "bullet" effects like Metal Skin don't apply to melee) `[wiki]`. Confirms
  `removal_and_immunity.md` line 112 "melee [inferred]" and adjusts "all status effects get through" to
  "bullet on-hit effects still apply".
- **Fire-rate slows:** bonuses **add**; slows **multiply** (1 − Π(1−s)); total = bonuses − (1 − Π(1−s));
  floor −50%. A negative total lengthens the time between shots, so −50% leaves 66.7% of shots per second
  `[wiki]` (*Fire Rate*, https://deadlock.wiki/Fire_Rate, "Calculation"). Ours: `damage_and_stacking.md`
  line 53 says "diminishing"; the multiplicative form is the curve.

## Other contradictions noticed

- `damage_and_stacking.md` line 44: falloff "on a curve (bias 0.5)" `[inferred]` vs wiki: linear 100% → 10%.
- `macro.md` line 114 crit vs troopers 1.5 (convar) vs wiki: troopers, neutrals and guardians take 1.65×.
- `macro.md` line 254 "35% status resist" = the wiki's 35% debuff resist; line 255 shield "35 + 5/min per
  second" vs the wiki's "starts at 35 HP, +5 HP/min" (unit unclear on both).
- Spirit Rend headshot shred: −7% per stack, 4 stacks, total −33% with the component `[wiki]` (*Damage
  Resistance*). Not checked against ours.
- Haunt growth: the *Souls* page text says +1.08% of base per minute while its own table implies ~1.5%/min
  (43 +0.65). Ours says +1.5%/min (`macro.md` line 147). Wiki inconsistent; ours matches its table.

## Proposed edits to our pages

| file | current text or value | proposed | source page |
|---|---|---|---|
| `ontology/mechanics/damage_and_stacking.md` l.67-69, "Not in the game files" #2 | resist stacking formula unknown | Resists multiply: 1−Π(1−R). Shred multiplies separately, then is subtracted from total resist; can go negative (amp) `[wiki]` | Damage Resistance |
| `ontology/mechanics/damage_and_stacking.md` l.26, 35-36, #1 | 1.25 vs 1.65 unresolved | Hero headshot = 1 + 0.65×(1+Crit Bonus Scale)×(1−Crit Reduction); 1.25 convar is not it `[wiki]` | Weapon Damage |
| `ontology/mechanics/damage_and_stacking.md` l.44 | falloff "on a curve (bias 0.5)" `[inferred]` | linear from 100% at start to 10% at end `[wiki]` | Weapon Damage |
| `ontology/mechanics/damage_and_stacking.md` l.53 | fire-rate slows "diminishing" | slows multiply, bonuses add, total floored at −50%, negative applied to cycle time `[wiki]` | Fire Rate |
| `ontology/mechanics/damage_and_stacking.md` table | (none) | add Crit Reduction list (Seven 55, Mo&Krill 20, Silver T. 20, Rem 10, Viscous 10) and Crit Bonus Scale list `[wiki]` | Damage Resistance, Weapon Damage |
| `ontology/mechanics/healing_and_antiheal.md` l.42-43, #1 | anti-heal stacking unknown | different sources multiply; same source doesn't stack (Healbane diminishing); net = amp − reduction `[wiki]` | Healing |
| `ontology/mechanics/healing_and_antiheal.md` #5 | Dispel vs anti-heal unknown | Dispel removes Toxic Bullets, Crippling Headshot, Healbane, Inhibitor, Decay, Spirit Burn `[wiki]` | Dispel Magic |
| `ontology/mechanics/healing_and_antiheal.md` l.87 | "Afterburn T2 / Napalm T2 \| lifesteal" | "Napalm T2 (+20%, vs napalmed targets) / Concussive Combustion T2 \| lifesteal"; Afterburn T2 is −35% enemy spirit damage `[wiki]` | Infernus |
| `ontology/mechanics/healing_and_antiheal.md` l.102 | Siphon Bullets "item (Weapon T4)" | "item (Vitality T4)"; ignores healing reduction `[wiki]` | Items, Healing |
| `ontology/mechanics/removal_and_immunity.md` "Not in the game files" #1-3 | exception list unknown | link to §1 of this page (curated removed list; Static Charge, Knockdown pre-stun and all item anti-heal are removable) | Dispel Magic |
| `ontology/mechanics/removal_and_immunity.md` l.45, 109 | Divine Barrier removes non-stun debuffs | also removes ultimate debuffs `[wiki]` | Status Effects |
| `ontology/mechanics/removal_and_immunity.md` l.112 | Metal Skin: "spirit, melee [inferred], all status effects" get through | spirit, melee, and bullet on-hit effects / build-ups (Fixation stacks, Slowing Bullets) get through `[wiki]` | Metal Skin |
| `ontology/mechanics/economy_and_slots.md` l.56 | unlocks at 0, 500, 1,400, 3,200 souls | add: = 600 / 1,100 / 2,000 / 3,800 on the HUD total (file counts souls after the 600 start) `[wiki]` | Boon |
| `ontology/mechanics/economy_and_slots.md` l.47-50 | weapon % and spirit flat `[inferred]` | confirmed `[wiki]`; vitality % scales base+boon HP only, flat bonus HP added after | Items, Health |
| `ontology/mechanics/macro.md` l.258, #3 | Mid Boss bounty conflict | 1,500 + 25/min (3,000 was before 2026-10-30) `[wiki]` | Midboss |
| `ontology/mechanics/macro.md` l.172, #7 | conversion unit unknown | per second: 0.401% of haunted + 1.28 base (grows), up to 0.70175% when trailing `[wiki]` | Souls |
| `ontology/mechanics/macro.md` l.226 | Urn "Runner bonus +35%" | not on the wiki; wiki: ally-secured orbs split 50/50 with the courier | Soul Urn |
| `ontology/mechanics/macro.md` #10 | full-refund window unknown | full refund if sold before leaving the shop area `[wiki]` | Items |
| `ontology/heroes/celeste.md` l.146, 151 | Light Eater per-hit count unknown; headshot unsettled | per bullet hit (and melee) during the 8 s debuff; headshot ×1.4875 confirmed `[wiki]` | Celeste, Weapon Damage |
| `AGENTS.md` known gap #5 | 9 vs 12 slots conflict | 9 base + 3 from enemy Walkers = 12 `[wiki]` (agrees with `economy_and_slots.md`) | Items |

---

## 13. How timer and damage modifiers combine (read 2026-12-13)

Second round, for the [inferred] / [unknown] rules in `timers.md` §2, §3, §5 and the `formulas.md` sandbox
list. 18 page views, one new tab in the built-in browser, no scripts, no bot check. Paraphrased. Log:
`logs/2026-12-13_wiki_timer_rules.md`. "Confidence" says what the page itself offers: a stated formula, a
worked example, an editor's note, a list entry, or nothing.

### 13.1 Several sources of duration, cooldown reduction and range

**Answer.** All three combine the same way: total bonus = 1 − (1 − x₁)(1 − x₂)… `[wiki]`. Examples on the
pages: duration 15% + 15% → 27.75%; CDR 20% + 5% → 24%; range 30% + 10% → 37%. The range page adds that the
bonus can never reach +100% (range at most doubles) `[wiki]`. This is the "diminishing" of the patch notes.
- Applied as: duration × (1 + total), cooldown × (1 − total), range × (1 + total). The CDR page says CDR is a
  percentage of the base cooldown `[wiki]`; the duration and range pages give only the combining rule, so
  the "× (1 + total)" step stays `[inferred]` (it is the obvious reading of a "% bonus").
- Imbued sources (Duration Extender 22%, Compress Cooldown 18%, Mystic Expansion 20%) are in the same lists
  as the global ones; no page says they combine differently `[wiki, by omission]`. Note: Duration Extender is
  the component of Superior Duration, Compress Cooldown of Superior Cooldown, so in practice an imbue and
  its own upgrade are never owned together `[wiki]` (item pages, "Upgrades to").
- Ultimate-only (Diviner's Kevlar 10%) and charged-only (Rapid Recharge 14%) CDR are listed as separate stats
  ("Ultimate Cooldown Reduction", "Charge Cooldown Reduction"); how they combine with general CDR is not
  stated `[wiki silent]`.
- CDR gained or lost applies at once to abilities already on cooldown, proportionally `[wiki]` (*Ability
  Cooldown*, *Compress Cooldown* notes).
- Ability CDR does not reduce item cooldowns since 2025-07-04; items have a separate "Item Cooldown Reduction"
  stat, today only from Transcendent Cooldown (25%); charge-up items (Tankbuster, Mercurial Magnum) ignore it
  `[wiki]`.
- Time between charges is not affected by CDR, only by "Faster Time Between Charges" (Rapid Recharge)
  `[wiki]`. Bonus charges (Extra Charge, Rapid Recharge) cannot be added to an ability that has no charges
  `[wiki]`. Echo Shard restores one charge, Refresher all; both reset the between-charges delay `[wiki]`.
- Radius: no page states a separate radius stat or rule `[wiki silent]`.
- Pages: *Ability Cooldown* (reached via Cooldown_Reduction), https://deadlock.wiki/Ability_Cooldown,
  "Calculating Cooldown Reduction", "Item Cooldown"; *Ability Duration*, https://deadlock.wiki/Ability_Duration,
  "Calculation"; *Ability Range*, https://deadlock.wiki/Ability_Range, "Calculation"; *Charges*,
  https://deadlock.wiki/Charges; *Compress Cooldown*, *Duration Extender*, *Superior Duration* item pages.
- Confidence: stated formula plus a worked example on each of the three stat pages. The Ability Duration
  formula block renders garbled, but its example is unambiguous. The Ability Range intro uses an old
  Mystic Expansion value (35% vs 20% in its own list).

### 13.2 Debuff resist on the target

**Answer (partly).** Debuff resist shortens a negative effect by its percentage: 30% turns a 10 s debuff into
7 s `[wiki]` (*Debuff Resist*, a stated example). The page keeps a curated list of abilities whose CC it
shortens, with qualifiers `[wiki]`:
- Seven's Static Charge: **stun duration only**, so the 3.5 s delay is not shortened.
- Warden's Binding Word: immobilize only; the escape timer is not affected.
- Parry stun cannot be reduced. Knockdown's stun is **not** reduced by debuff resist (editor's note: possibly
  unintended; repeated on the *Knockdown* page).
- Abrams' Shoulder Charge stun ignores the part of debuff resist that comes from CC diminishing returns
  (*Abrams* page), which suggests the game treats CC diminishing returns as extra debuff resist.
- CC diminishing returns: stun, sleep, immobilize, chain and silence landing within 9 s of another such CC
  are shortened, 15% rising to 35% with the number of recent CCs; one action applying several CCs counts
  once `[wiki]` (*Crowd Control*).
- Slow resist is a different stat: it shrinks the slow's size, speed × (1 − slow × (1 − slow resist)), with
  a worked example `[wiki]` (*Crowd Control*).
- **Not on any page read:** how several debuff-resist sources combine, how debuff resist and CC diminishing
  returns combine, and whether debuff resist acquired mid-debuff shortens it.
- Pages: *Debuff Resist*, https://deadlock.wiki/Debuff_Resist; *Debuff Reducer*; *Crowd Control*,
  https://deadlock.wiki/Crowd_Control, "Diminishing Returns", "Slow Resistance"; *Knockdown* notes; *Abrams*
  (Shoulder Charge notes). Confidence: stated example for the basic rule; list entries and editor notes for
  the exceptions; nothing for stacking.

### 13.3 Do duration items lengthen item effects?

**Answer.** Yes. Ability Duration lengthens ability, item, buff and debuff durations, except healing items that
heal a fixed total (Healing Rite, Healing Nova, Rescue Beam) `[wiki]` (*Superior Duration* notes; the *Ability
Duration* page opens with "abilities and items"). Named case: Ability Duration lengthens Knockdown's base 0.5 s
stun, but not its bonus stun against airborne targets `[wiki]` (*Knockdown* notes). Ability Range likewise
covers abilities and items (*Ability Range*). Ability CDR, in contrast, does not touch items (13.1).
Confidence: item-page notes written by editors; one named example.

### 13.4 Weapon damage from items and from the investment bonus

**Still not stated.** Re-read *Weapon Damage* (https://deadlock.wiki/Weapon_Damage): it describes one "Bonus
Weapon Damage" stat "granted by items and Weapon shop investments", which weapon-scaled abilities read, and
the bullet formula has one DMG multiplier. That points to one summed bonus, but the page never says "add".
New facts `[wiki]`: weapon-scaled abilities (Chimera Mk1, Fixation from T3, Scrap Grenade, Gutshot, Ira
Domini...) scale on the bonus only, not on base weapon damage; Paradox's Kinetic Carbine is the exception
(scales on base weapon damage, deals spirit damage). Ability crits replace the +65%: Kinetic Carbine 14%, Ira
Domini 30%, Assassinate 20%. "Increased bullet damage" debuffs on the target multiply at the very end, so
they also boost flat weapon damage. Confidence: formula without a stacking statement.

### 13.5 Bullet / spirit resist stacking and shred

Already settled on 2026-12-12 (§2: resists multiply, shreds multiply separately, then are subtracted, can go
below 0). Not re-read. *Spirit Power* and *Weapon Damage* both repeat "these stats stack multiplicatively"
`[wiki]`.

### 13.6 Headshot multiplier

Already settled on 2026-12-12 (§4: 1.65 for heroes, troopers, neutrals, guardians). Re-read today: unchanged.
New: ability crit values (13.4).

### 13.7 Spirit power scaling

**Answer.** Scaled value = base + Spirit Power × coefficient, linear; same for items (Tesla Bullets 33 +
76 × 0.19) `[wiki]` (*Spirit Power*, stated formula with two worked examples). Coefficients shown in game are
rounded to one decimal, so exact checks should use the file values `[wiki]`. All scaling types (boon, Spirit
Power, weapon damage, melee) work the same way: coefficient × the stat, added to the base `[wiki]` (*Scaling*,
stated with an example); weapon-damage scaling reads the bonus weapon damage stat (13.4); boon scaling grows
with boon level (*Boon*, no formula beyond that).
- Bonus Spirit Power %: % sources (Boundless Spirit) multiply with each other and apply to the player's
  **current total** Spirit Power at all times; flat Spirit Power from all sources goes into one pool `[wiki]`
  (*Spirit Power*, "Bonus Spirit Power"; stated, no example). This answers our S6 as "total".
- **Not stated:** whether an upgrade that "improves Spirit scaling" adds its coefficient to the base one or
  replaces it. Hero pages show only "improved Spirit scaling" with no number (checked *Abrams*, Siphon Life
  T3). Also not stated: whether upgrade deltas are added before scaling (the formula has one "base damage").

### 13.8 Other items from the sandbox lists

- **Lifesteal stacking (S11):** sources multiply, 1 − Π(1 − Lᵢ); bullet and spirit computed separately; vs
  non-heroes 60% (bullet) / 40% (spirit); Rat King 75% effectiveness `[wiki]` (*Lifesteal*,
  https://deadlock.wiki/Lifesteal, stated formula with worked example; the example's Fury Trance value is
  older than the list).
- **Extra Charge on an uncharged ability:** no, bonus charges need an ability that already has charges
  `[wiki]` (*Charges*).
- **Unmarked durations (Static Charge delay):** the Debuff Resist page limits debuff resist to the stun; the
  wiki says nothing on whether duration items lengthen the delay (our file marker says no).
- **Flat cooldown cuts (Living Ink, Witchmail) vs CDR:** not stated.
- **Retroactive debuff resist:** not stated.
- **Clip rounding (S10), barrier vs resist (S12), Drifter pellets (S13), Light Eater and items (S14),
  trooper headshots (S15), investment step vs interpolation (S5c):** not looked up this round.

### 13.9 Compared with ours

| our page | ours | wiki | result |
|---|---|---|---|
| timers.md §2 duration | × (1 + D), stacking curve unknown | 1 − Π(1 − Dᵢ) | settled |
| timers.md §2 CDR | × (1 − C), curve unknown, pools unknown | 1 − Π(1 − Cᵢ); ultimate-only and charge-only pools not stated | settled for general CDR |
| timers.md §2 range | × (1 + R), curve unknown | 1 − Π(1 − Rᵢ), cap +100% | settled; radius still open |
| timers.md §2 charges | Extra Charge on uncharged ability unknown | not possible | settled |
| timers.md §1 items carry no markers | which item timers Superior Duration reaches unknown | all item durations except fixed heals; ability CDR does not reach items | settled |
| timers.md §3 resist stacking | unknown | not stated | open |
| timers.md §4 A Static Charge delay | query applies resist to the delay [inferred] | stun only | **contradicts** our calculator's step |
| timers.md §4 C Knockdown | 0.64 s with Superior Duration unknown | base stun lengthened (0.5 → 0.64 s); not reduced by debuff resist | settled |
| timers.md §5 tests 1-2 | Extender + Superior; Compress + Superior | each pair is component + upgrade, cannot be owned together | test design was wrong |
| formulas.md S6 | SP % applies to total or items only | total | settled |
| formulas.md S11 | lifesteal curve unknown | multiplicative | settled |
| formulas.md S1 | items + investment add? | implied, not stated | open |
| formulas.md S8 | upgrade scale delta add vs replace | not stated | open |
