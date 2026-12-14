# POSHYPOP: how one coach decides what to buy (opinion layer)

> Source notes for `playbook/BUYING.md`, the book that synthesises all eleven creators. Read that first; this page is the evidence behind it.

**What this page is.** One coach's *method*, written up in his order of thinking: what he looks at, the questions he
asks, how he gets from a game state to a purchase, and how he connects buying to macro. It is **opinion**
(layer 3 in AGENTS.md). Every game number he uses was checked against our fact pages; where a number appears on this
page, it is the file's number, and his is given only to say whether it matched (section 4).

**Who he is.** POSHYPOP (channels "POSHYPOP" and "MORE POSHYPOP"). His own description changes with the video date:
pro M1 carry player (Feb 2026), trial coach of a pro team (Jul 2026), coach of Cloud9's Deadlock team (Nov 2026). He
says he has been rank 1 on the NA leaderboard several times; not verified. Much of his material is coaching sessions
with ordinary-rank students, so it is aimed at players below the top, not only at pros.

**Which videos** (raw transcripts in `data/sources/`, gitignored; rows in `playbook/sources_fetched.md`). Patch line:
2026-11-26. Only three are after it, so treat the rest as **method, not current numbers**.

| id | title (short) | date | vs patch |
|---|---|---|---|
| nkpDMW4bi9Y | How to Stop Building Left to Right | 2026-11-27 | after |
| kpXw-CsLp2o | Explaining the current Deadlock meta | 2026-12-12 | after |
| kthi1t_pR28 | How I'd Learn Deadlock If I Started Over | 2026-12-03 | after |
| c1im8DSQOts | The Seven Game That Got Me to Eternus (stream; little content) | 2026-12-10 | after |
| alPBaXuNfnk | How to play Wraith like a pro | 2026-11-09 | before |
| iHtDyn6VstM | Deadlock isn't Overwatch (deathball) | 2026-10-29 | before |
| gei-xJstqRY | Stop letting the map dictate your gameplay | 2026-10-25 | before |
| db5xHNrSTQc | The 4 Pillars of Itemization | 2026-07-24 | before |
| LB-AlgYZfao | You don't know how to carry | 2026-06-18 | before |
| 5_ZzqKVxrks | Coaching an Infernus player: the Window Method | 2026-05-01 | before |
| CfIG4V4Q0GU | Coaching a Graves player: the Getting Ahead Method | 2026-04-20 | before |
| -zv3oUwYn70 | Why I do what I do in a pro game | 2026-02-23 | before |
| Y-8mS664ZnE | How to build like a pro | 2026-02-08 | before |
| kccopDsv6uQ | Carry harder (even from behind) | 2026-01-03 | before |
| vq2qR926h9o | Losing lane is not losing the game | 2025-12-20 | before |

Timestamps: the 12 new transcripts carry timestamps. The three older ones (nkp, kpX, kth) were saved without them;
their times below are estimated from word position and marked `~`.

---

## 1. How he decides a purchase

His thesis (nkp ~0:00): every game is different, so a build is a plan you adapt, not a list you click through left to
right. He calls this **adaptive building**. The steps below are his, in his order; the wording is ours.

**Step 0. Know why each item in your build is there** (Y-8m 1:00-5:00). Never buy without a thought, "even half a
second". Ask why the build's author put each item where it is, and what else could fill that slot. His example: Metal
Skin is strong, but if the enemy runs four or five Curse (Cursed Relic) users, the active gets stripped, so a passive
bullet-resist item may serve better (Y-8m 4:05).
- *Mechanics:* Cursed Relic removes the target's non-ultimate buffs, and Metal Skin is a timed active. **Check: holds**
  (`out/items.md`; `ontology/mechanics/removal_and_immunity.md`).

**Step 1. Read the enemy: strengths and weaknesses** (nkp ~1:00). For your lane opponent first, then the team. What he
looks at: hitbox size, base health, base regen, wave clear, burst versus poke, mobility, when their key cooldowns and
ultimate are down.
- *Mechanics:* base HP and regen differ a lot between heroes and matter most early, when items are few.
  **Check: holds with exceptions** (section 4: Vindicta and Calico are not where he puts them).

**Step 2. Read your own hero: what it can and cannot do** (nkp ~1:30). Damage type (gun, spirit burst, hybrid), how
squishy, what the ultimate does, what you are weak without (e.g. Wraith without her teleport), whether you scale late.

**Step 3. Given step 2, can you exploit step 1? If yes, build for it** (nkp ~2:00). His example: Wraith into Mina.
Mina's hitbox is thin and her base HP is low; Wraith's cards lock on and do spirit damage, so build spirit and level
Card Trick to tier 2 rather than rushing the gun spike. Into a big, tanky hero, gun is easier to land and spirit burst
gets soaked, so build gun.
- *The guard rail* (nkp ~3:30): do not force a build your hero is bad at just because it would beat the matchup ("gun
  Rem" into a tank lane). Play to your hero's own strengths (for Rem: sustain, wave clear, running boxes) or let your
  lane partner be the win condition. Same warning on counters (nkp ~22:00): buy "what works for your hero" (his
  example of a mismatch: Suppressor on Venator, which has almost no spirit damage to apply it).

**Step 4. Read the lane state, then pick the safe or the aggressive version** (nkp ~9:00-13:30). Two inputs: the hero
matchup (who is the stronger laner) and the *score* (kills and souls). Strong lane or 4-0 up: take the damage build and
snowball. Weak lane or 0-3 down: take the sustain build to get through it. The score can override the matchup: two kills
and a soul lead beat a lane that is "worse on paper".

**Step 5. Adapt from where you are; never swap builds wholesale** (nkp ~13:30). Dying on repeat inside the aggressive
build: insert one defensive item (Spirit Shielding before the next damage item), then skip greens and play for a
damage spike. Winning inside the safe build: drop the remaining greens for damage. His words: please "do not just switch
builds".

**Step 6. Buy for a window.** Some states last long enough to build for; most cooldowns do not (nkp ~14:00-18:30):
- *Ultimate down*: a long window. Buy an aggressive item and fight while they have no ult.
- *Low health*: a short window, about one wave, because the next wave's healing pickup tops them up.
- *Souls*: a lead matters in proportion to total souls (500 is a lot at 2k, nothing at 50k), and it is a window
  *between your spike and theirs*: you hit the next ability point or item first; fight before they catch up.
- *Mechanics:* waves every 30 s before 20:00 (25 s from 20:00, 20 s from 35:00); ultimates have long cooldowns
  (e.g. 120-175 s on the sheets read here). **Check: holds.**
- The coaching version is the **Window Method** (5_Zz 2:00-3:00): a signature ability on cooldown is an "open door"
  for the enemy; spending it carelessly has an opportunity cost.

**Step 7. If you cannot win now, save for one big item that flips it** (nkp ~19:30). Example: gun Ivy saves past
cheap items for Tesla Bullets, because flat damage is worth most when everyone's HP is lowest; play passive until it
lands. He separates **tempo buys** (800s and some 1,600s that get you through the next minutes; sold later) from
**luxury/core buys** (1,600s and 3,200s you keep).
- *Mechanics:* flat damage is a larger share of a smaller health bar. Tesla Bullets: 3,200, 33 shock damage.
  **Check: holds.**

**Step 8. Pursue the investment spikes, in an order set by your hero and goal** (db5x 1:02-3:40; 5_Zz 15:06). Aim
for 4,800 souls spent in each category you rely on; usually gun and spirit first, vitality after. Rebalance: once a
category is past 4,800, the next 800 there is worth far less than the 800 that completes another category's 4,800.
Skip a category's spike only if your kit does not use it (Venator's spirit: only the trap scales with spirit). But do
not tunnel on spikes when the lane can kill you (Y-8m).
- *Mechanics:* the 3,200 to 4,800 step is the largest jump in all three categories (weapon +18% to +46%, vitality
  +20% to +38% base HP, spirit +19 to +38 SP). **Check: holds** (`economy_and_slots.md`). Venator: only Hex-Lined
  Snap Trap has spirit scaling; **holds** (`ontology/heroes/venator.md`).

**Step 9. Fill the four pillars a carry needs** (db5x 4:01-14:30): **AoE damage**, **CC immunity / anti-vulnerability**,
**lifesteal**, **single-target damage**. Often your kit fills one already (innate lifesteal, AoE abilities); buy only
the missing ones. This is the late-game checklist after the spikes.

**Step 10. Counter-itemize, usually after core** (nkp ~21:00-23:40; Y-8m 20:00-26:00). Two kinds:
- *Against a trait most of their team shares:* all gun (Metal Skin, Escalating Resilience), all spirit (Spirit
  Resilience), lots of stuns (Indomitable, Unstoppable), all fire-rate heroes (Suppressor). Count the heroes: five gun
  heroes make the answer obvious; two do not.
- *Against one problem hero:* find them by **souls and damage in fights**; then read their ability points, items and
  kit and ask *why* they are a problem. Price decides timing: a 6,400 answer (Spellbreaker against a bomb-heavy Lady
  Geist) comes after your damage core; a 1,600 or 3,200 answer can come earlier.
- Never over-counter: a little goes a long way (Y-8m). Into a dive lane, buy HP (Reactive Barrier, Spirit Shielding,
  Extra Health); into a poke lane, buy sustain (Extra Regen, Healing Rite, lifesteal) (Y-8m ~22:00).

**Step 11. Itemize for Mid Boss** (nkp ~24:00): ability points (max Abrams' ult if the enemy has Haze, Billy, Bebop or
Graves to wreck the pit), Unstoppable or Counterspell against the ult that ruins the pit, and AoE damage (Ricochet,
Tesla) for the fight after the regen drops.

**Step 12. Tempo buy or scale buy, by the clock** (-zv3 22:12; alPB). Shortly before a big fight (Mid Boss around
18-20 min, a Walker push), spend everything on something that helps *now* (he buys Opening Rounds before an expected
fight). Right after Mid Boss or Urn, when nothing is contested for a while, save toward the big scaling item. Tell
your team when your spike lands.

---

## 2. How he thinks about macro, and how it feeds buying

- **Your resources decide your play, not the map** (gei 0:00-17:00): health, ultimate, items, souls, and how these
  compare with the enemies near you. A wave arriving is not a reason to go; your state is.
- **Radius of play and stakes** (gei 16:36-17:06): how far you can safely travel shrinks as stakes rise. Stakes rise with
  respawn time (late game), reset while Mid Boss is respawning, and are higher when you are the rich one.
  *Mechanics:* respawn ramps 8 s to 38 s over 5-20 min, 70 s at 30 min, cap 90 s; and **richer than the enemy average
  adds 6-22 s** from 10:00. **Check: holds** (`macro.md`). His "great responsibility when rich" (LB 12:52) rests on
  this.
- **Deathball versus split** (iHtD): six grouped heroes share kill souls badly, so grouping is for using an advantage
  or taking an objective, not the default. Answer a deathball with a split push that has the wave with it. Read the
  enemy's intent from the clock and whether Mid Boss is up.
  *Mechanics:* kill souls split 125/115/85/70/55/50% of the bounty as the team size grows. **Check: holds**; his
  in-video percentages are close but not exact (section 4).
- **Where the souls are** (LB 2:02; iHtD 7:44): solo and duo kills and a solo Walker pay best; the jungle's share falls
  as the game goes on, so objectives and kills matter more later.
- **Behind** (vq2q; kccop): the comeback mechanics favour the poorer team and especially its poorest players, so the
  broke heroes farm safely (an isolated lane, the jungle) and buy toward their next spike, while the rich heroes take
  the fights; avoid "helper syndrome" (running to help instead of catching up). A vitality spike rushed while behind is
  worth less than you think; prefer damage items that also carry HP (Torment Pulse).
  *Mechanics:* kills on a richer team pay more; 80% of the bonus goes to the two poorest when 20% above the team
  average. **Check: holds** (`macro.md`). His older trickle numbers are outdated (section 4).
- **Mid Boss is the game after about 18-20 min** (kth; kpX; -zv3 22:43): farm early, be ready at 20, spend before
  it. Play the fight when the enemy's best contester is dead or has no ult.
- **Getting ahead in a matchup** (CfIG): compare the two heroes' ability-point order, their investment spikes and how
  their ultimates interact, then fight in your windows; in a losing 1v1, hold the wave under your own Walker.
- **Current meta (post-patch, kpX 2026-12-12):** win lane; buy flat-value items; manage and freeze waves; healing
  pickups matter; play for kills mid game with slows and silences (Slowing Hex, Silence Wave); when ahead play every
  rift; when behind play Walkers and comeback souls.

How macro connects to the shop, in his own examples: the clock and the next objective decide *tempo versus scale*
(step 12); being rich raises the stakes and argues for survivability; being behind argues for farming toward a spike
rather than buying small defensive items to fight.

---

## 3. His worked examples (state → reasoning → buy)

| # | State | Reasoning | Buy | Source |
|---|---|---|---|---|
| 1 | Wraith lane vs Mina (thin hitbox, low base HP) | gun is hard to land on her; cards lock on and burst her low HP | spirit items, Card Trick to tier 2, not the gun spike | nkp ~1:00 |
| 2 | Rem vs a tanky lane | gun would beat tanks, but Rem is not a gun hero | play to sustain/wave clear/boxes, or let the partner carry | nkp ~3:30 |
| 3 | Lane vs bad wave clear | out-push them | wave-clear hero or Monster Rounds | nkp ~4:40 |
| 4 | Lane vs low base regen (Graves, Lady Geist) | out-sustain | Extra Regen, Restorative Shot | nkp ~5:30 |
| 5 | Lane vs squishy heroes | flat damage is worth most early | Mystic Burst, Extra Spirit, Headshot Booster | nkp ~6:30 |
| 6 | Celeste: god-tier lane partner vs weak laners | can kill them | aggressive build (damage, Radiant Daggers to 2) | nkp ~9:00 |
| 7 | Celeste with a weak partner vs two strong laners | cannot kill them; avoid being exploited | safe build (greens, Light Eater points) | nkp ~10:00 |
| 8 | Lane worse on paper, but 2 kills and a soul lead | score beats matchup | stay aggressive | nkp ~11:00 |
| 9 | Aggressive build, 0-5 | stop the bleeding inside the build | one defensive item (Spirit Shielding) then a damage spike; skip later greens | nkp ~13:30 |
| 10 | Enemy laner has no ult | long window | an aggressive item (Stalker, QSR, Headshot Booster), fight now | nkp ~15:00 |
| 11 | Abrams: enemy lane can or cannot kill you | does the lane threaten kill range? | 1 point in Infernal Resilience (+200 HP) or rush Shoulder Charge | nkp ~17:00 |
| 12 | Ivy in a lane she cannot win (Vindicta) | flat damage spike flips the lane | save past cheap items for Tesla Bullets, play passive until then | nkp ~19:30 |
| 13 | One enemy (bomb Lady Geist) doing most team-fight damage | problem hero by damage; answer costs 6,400 | Spellbreaker after the damage core | nkp ~22:30 |
| 14 | Mid Boss soon; enemy has Haze/Billy/Graves/Bebop | the pit fight decides it | max Abrams ult, Unstoppable/Counterspell, AoE (Ricochet, Tesla) | nkp ~24:00 |
| 15 | Wraith, lane with squishy heroes | spirit pays off now | QSR at 5 min before the gun spike; gun 4.8k at 9, spirit 4.8k at 11, then a double buy to vitality 4.8k | db5x 2:36 |
| 16 | Wraith far behind at 19 min | needs AoE to matter in grouped fights | very early Ricochet | db5x 13:25 |
| 17 | Infernus (coaching) over-invested 800 past the gun 4.8k | next 800 is worth more in vitality | buy to vitality 4.8k (Enduring Speed, Spirit Lifesteal, Healbane) | 5_Zz 15:06 |
| 18 | Pro game, fight expected after a teleport | spend before the fight | Opening Rounds as a tempo buy | -zv3 22:12 |
| 19 | Many enemy Curse users | Metal Skin gets removed | Bullet Resilience over Metal Skin | Y-8m 4:05 |

The pattern: **what is the threat or the opportunity, what can my hero do about it, how long does the window last, what
does it cost, and does it finish a spike.**

---

## 4. Our check of his game facts

| His claim | Files / our pages | Verdict |
|---|---|---|
| 3,200 → 4,800 is the big investment step | weapon 18→46%, vitality 20→38%, spirit 19→38 SP (`economy_and_slots.md`) | holds |
| Investment table (Feb video): 800 = 7% weapon / 75 HP / 7 SP, max 135% | 800 = 9% weapon / 9% base HP / 7 SP; weapon max 115% at 28,800 | **contradicted (old patch)** |
| "2.8k souls = 3 ability points = level 2 ability" | unlocks at 0/500/1,400/3,200 earned, points on other rows; the third point comes at 2,000 earned (2,600 on the HUD) | **contradicted** |
| Waves every 30 s (heal window) | 30 s, 25 s from 20:00, 20 s from 35:00 | holds before 20:00 |
| Mina, Celeste, Paige low base HP | 630 (45th), 655 (42nd), 650 (43rd) of 45 | holds |
| Vindicta low base HP | 715, 26th of 45 | **contradicted** |
| Graves, Lady Geist, Calico low base regen | 1/s, 1/s (32nd); Calico 2/s (7th) | holds for two; **Calico contradicted** |
| Wraith Card Trick T2: +40 damage, more spirit scaling | +40, +0.4/SP | holds |
| Wraith's ult is an ultimate debuff, hard to cleanse | Dispel Magic removes only non-ultimate effects | holds |
| Abrams Infernal Resilience T1 +200 HP | BonusMaxHealth +200 | holds |
| Tesla Bullets 33 flat | 33, 3,200 | holds |
| Spellbreaker 6,400 | T4 6,400 | holds |
| Curse removes Metal Skin | Cursed Relic removes non-ultimate buffs | holds |
| Venator: only the trap scales with spirit | only Hex-Lined Snap Trap has x SP | holds |
| Torment Pulse "about 125 HP" | 100 bonus HP (+22% melee resist) | holds roughly |
| QSR 46, Extra Spirit ~17 SP | QSR 44; Extra Spirit 10 SP (his figure seems to include an investment bonus) | close / different basis |
| Kill splits (Oct video) | 125/115/85/70/55/50% of bounty | holds; his "duo 11% worse" is 8%, "duo→trio ~30%" is 26% |
| Kill bounty at 17:00 ≈ 1,050 | 200 + 50/min = 1,050 | holds |
| Solo kill 1,059 at 12:15 (older video) | 812.5 × 1.25 ≈ 1,016 | **contradicted (old)** |
| Respawn 38 s around 18-20 min, "spike" | ramps 8→38 s over 5-20 min | holds; it is a ramp, not a spike |
| Rich players respawn slower | +6 to +22 s when richer than the enemy average, from 10:00 | holds |
| Catch-up trickle 2% / 1% (Dec 2025) | 2.5% / 1.5% | **contradicted (old)** |
| Comeback redirect to the poorest | 80% to the two poorest at 20% above average | holds |
| Walker aura +15% resists | +15% bullet and spirit within 28 m | holds |
| Rift comeback "completely eliminated" (meta video) | only the trailing-team resist was removed; the trailing team still captures faster (6 s vs 18 s) and gets up to 14 rift troopers | **partly contradicted** |
| Solo Walker 1,838 (meta video) | 1,837.5 | holds |
| "1,378 → 1,838 is a 15% increase" | that is +33% | **arithmetic wrong** |
| Mid Boss HP 12,500 + 250/min | same | holds |
| Healing pickup 14% max HP over 4 s | same [wiki] | holds |
| Weak camp respawn 90 s | 85 s | close |
| Pocket Flying Cloak 26 s, Satchel 12 s | 26 s; Satchel 17 s base, 12 s at T1 | holds (T1) |
| Apollo: Sigil 85, Flawless Advance perfect 65, ult 200, +60% under 50% HP | same | holds |
| Paradox 695 HP; Project Mind 50 s → 18 s | same (T3) | holds |
| Urn comeback +130 souls; first-kill change "+50" | not in our pages; first-kill bonus is +175 in the files | cannot be checked |
| Hitbox sizes (Mina thin, Billy/Abrams big) | not in our files | cannot be checked |

---

## 5. Conditions, limits, contradictions

- **Patch.** 11 of 15 videos predate 2026-11-26. The method survives patches; the numbers and item names often do not
  (the old "Curse" item, the investment table, comeback values). Use only the post-patch meta video for "what is
  strong now", and even that is one creator.
- **Self-contradictions across videos.**
  - Healing Rite: "always consider" in one video, "situational" in another.
  - Mid Boss focus: 18 min in some videos, 20 in others (rank-dependent, he says in kpX).
  - Behind: "just farm, do nothing" (Dec 2025) versus "play for Walkers and comeback souls" and "save for a spike and
    use it" (later). The later framing is more specific: broke heroes farm, rich heroes fight.
  - Rifts: early rifts "never worth five or six people" (Oct) versus "play every rift when ahead" (Dec meta).
- **Where he says a principle does not apply.**
  - Do not force a matchup-beating build your hero is bad at.
  - Do not build for windows that close before you get back from the shop (short cooldowns).
  - Do not counter heavily; do not counter early with an expensive item.
  - Do not tunnel on investment spikes if the lane can kill you.
- **Top-rank and team-play limits.**
  - Several of his reads assume a team that groups, calls spikes and plays Mid Boss on time ("tell your team",
    "rich heroes fight"). In a solo-queue lobby you may be the only one doing it.
  - His Mid Boss timing and deathball counter-play come from organised play; he says the timing varies by rank.
  - His hitbox and "god-tier laner" reads come from experience the coach cannot verify; they are opinion even when
    stated as fact.
- **Hero verdicts are examples, not rules.** "Wraith into Mina: go spirit" illustrates step 3; it is not a rule that
  survives a balance patch.

---

## 6. Where other sources we hold agree or disagree

Named creators only, one line each; from `playbook/situations/*.md`, `itemization.md`, `counter_buying.md`.

- **4,800 spikes:** agree: Midknight, Hitscan, Deadlock Bible, Nightlyy, Humble Pendant (`any_state.md`). None disagree.
- **Counter after core; cheap counters early, 6,400 later:** agree: IAmBerryBad, Ecoest, Midknight, MikeSwift
  (`enemy_comp.md`). Disagree: Paz (many heroes are countered by draft and play, not items).
- **Counter a shared trait across their team:** agree: GuyWitaMustache, AShires, DuckFilms, Midknight.
  Disagree: Eskay and Deathy (in a long side-lane duel, buy the item that wins the duel).
- **Bullet Resilience over Metal Skin into Curse:** the `enemy_comp.md` entry "generic Bullet Resilience is weak"
  (two named creators) cuts the other way in general. fineokay and the counter-video author side with Bullet
  Resilience in some cases. No one else raises the Curse interaction.
- **Ahead in lane: take the damage build and keep killing:** listed as a disagreement against seven creators who
  favour defensive or sustain items when ahead (`economy_ahead_items.md`). His condition is "ahead in *kills* and
  the lane is winnable"; theirs is usually "ahead in souls, protect the bag".
- **Can't win the lane: save for one big item:** listed against seven creators (AShires, Tinjus, zt0L, BasimZB,
  Deadlock Bible, Midknight) who say buy the component first. Midknight's "buy the component while saving"
  is compatible with him when the component helps the lane.
- **From ~20 min, Mid Boss decides the game:** agree: seven named creators incl. Nik Krajnc, IAmBerryBad, Paz,
  fatc_dl (`map_objectives.md`).
- **Behind: broke heroes farm toward a spike:** agree in part: AVG (only split push alone if your hero truly scales).
  Paz: when far behind, split push the opposite Walker (`economy_behind_even.md`).
- **Adapt within a build rather than switching builds:** only POSHYPOP states it (`situations.md`). A Reddit
  commenter in `itemization.md` says even high-Eternus players mostly follow left-to-right builds and adapt only
  counter-buys. That describes behaviour and does not contradict his advice; our own build-adherence numbers
  ("builds are menus") fit both.
- **Cheap counter now beats a perfect counter later:** GuyWitaMustache (`counter_buying.md`), the
  same idea as his tempo versus scale step.
