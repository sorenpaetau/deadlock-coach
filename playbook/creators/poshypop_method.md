# POSHYPOP's buy procedure, as questions for the coach (opinion layer: method)

> Source notes for `playbook/BUYING.md`, the book that synthesises all eleven creators. Read that first; this page is the evidence behind it.

Distilled from `playbook/creators/poshypop.md` (sources, checks and contradictions are there). This is one coach's way
of thinking, attributed to him; it is not a game fact. "Have it?" says whether a live shop request has that context
today. It was checked against `data/buy_tests/match3_round5/shop_000608_079.txt` and `audit/2026-12-14_approach.md`
§7.2 and §7.5. Codes: **REQ** = in the request today; **SCREEN** = readable from the screen but not extracted;
**STATS** = deadlock-api statistics (`stats/`); **ONT** = in the ontology or calculator (a tool call away, or in the
cached block); **NO** = not gettable live; **SNAP** = planned in the Snapshot (§7.2/§7.5).

| # | Question at the shop | Why it matters (mechanics) | Context it needs | Have it? |
|---|---|---|---|---|
| 1 | Why is each next item in my build there, and what else could fill the slot? | a build is a menu; an item's value depends on this match (e.g. an active that the enemy can strip) | build in order with marks; author notes; what strips or blocks what | REQ (build, notes); ONT (`interaction`) |
| 2 | What are the enemies' strengths and weaknesses? | base HP and regen, damage type and burst decide what kills them and what kills you | enemy kits, base HP/regen, damage type; hitbox size; wave clear | REQ (cards); hitbox NO; wave clear NO (no measure in the ontology) |
| 3 | What can my hero do, and not do? | an off-identity build loses the kit's scaling (Venator's spirit only scales the trap) | own kit, scalings, what the kit leans on | REQ (own sheet) |
| 4 | Can I exploit 2 with 3? Then build for it. | damage that lands on their weak axis | 2 + 3, plus whether the matchup favours me | REQ for 2-3; matchup win rates STATS (not in request) |
| 5 | What is the lane/game state: who is up in kills and souls? | the score can override the matchup; soul leads are worth their share of total souls | team gap, per-enemy souls, per-player K/D/A, per-lane score | REQ (gap, souls, own deaths); per-player K/D/A SCREEN (read, not passed); per-lane NO |
| 6 | Am I dying on repeat? What kills me? | one defensive item inside the build stops the bleeding; match it to the damage type | death panels (killer, sources, types), deaths over time | REQ, partial (panels for 2 of 5 and 2 of 7 deaths) |
| 7 | Is there a window, and how long? | enemy ult down = long window; low HP = about one wave; soul lead = until their next spike | enemy ult cooldowns, enemy HP now, enemy distance to next ability point/spike | ult state NO (screen does not show enemy ults; Overwolf only); HP NO at the shop; their next spike ONT from souls + spend (not computed) |
| 8 | Can I win now, or should I save for one big item? | flat damage early, big spikes flip fights; tempo vs luxury | affordable now vs short N; income rate; what the big item does | REQ (budget, short N, income); ONT (calculator) |
| 9 | Which investment spike is nearest, and does a buy complete it? | the 3,200→4,800 step is the largest in every category | own spend by category, distance to next step, which candidates finish it | REQ (state read Investment line); ONT (calculator "spending step"); SNAP (`next_step`) |
| 10 | Which of the four pillars (AoE, CC immunity, lifesteal, single target) is missing? | late fights need all four; the kit may fill some | own kit effects + own items, classed by pillar | ONT (structured effects), not summarised anywhere; NO as a ready line |
| 11 | Is there a team-wide trait to counter, or one problem hero? | catch-all counters hit several heroes; a problem hero is found by souls and fight damage | enemy damage-type lean and CC list; per-enemy souls; who does most fight damage | REQ (lean, CC list, FED marks); fight damage beyond my own deaths NO (post-match record only) |
| 12 | Does the counter suit my hero, and can I afford it before my core? | a counter you cannot apply is wasted; 6,400 answers come after damage | price, components held, slot count; whether my kit applies the item | REQ (prices, slots); ONT (`what_answers`, `interaction`) |
| 13 | Does a teammate already cover it? | one Healbane per fight may be enough; double-buying wastes a slot | teammates' items classed by role (anti-heal, shred, lockdown, cleanse) | REQ (raw item lists); SNAP (§7.5 team coverage) |
| 14 | What is the next big fight or objective, and how soon? | spend before a fight (tempo), save after Mid Boss (scale) | clock; Mid Boss alive/timer; Walkers and rifts; where the teams are | REQ (clock); Mid Boss/Walker state SCREEN (map and HUD, not extracted); positions NO |
| 15 | How high are the stakes for me? | longer respawns late, +6-22 s when richer than the enemy average | clock, my souls vs enemy average | REQ + ONT (`macro.md`); not computed for the coach |

**(a) Pure reasoning: belongs in the brief as a way of thinking, attributed to POSHYPOP.** Questions 1-15 as
questions. Also: build for a window that outlasts the trip to the shop; a lead is worth its share of total souls;
adapt inside the build and do not swap builds; finish a 4,800 step before over-investing a category; tempo before a
fight, scale after it; buy what your hero can use; counter a shared trait, or the one hero who is rich *and* hurting
you; cheap counter now, expensive counter after core; name the stakes.

**(b) Verdicts: opinion layer, opened only as a comparison.** Any hero or item pick: Wraith goes spirit into Mina; gun
Ivy saves for Tesla; Spellbreaker into bomb Lady Geist; max Abrams ult into Haze; Bullet Resilience over Metal Skin
into Curse; Opening Rounds as a pre-fight buy; Torment Pulse when behind; the post-patch meta list (flat items, Slowing
Hex, Silence Wave); "god-tier" and "poo-poo" laner rankings and hitbox reads.

**Where the line blurs.** "Behind: broke heroes farm, rich heroes fight" and "Mid Boss decides the game after ~20 min"
read as method but rest on the current comeback and objective values, so they hold only while those numbers hold
(they are in `macro.md`; the coach should cite the number, not him). "Counter after core" is a method with a hidden
verdict about which items count as core. "Four pillars" is a checklist for *carries*; on a support or tank it is a
verdict in disguise. The pillar checklist and the spike rule also pull toward what can be counted, which AGENTS.md
warns against: the brief should keep them as questions beside the situational reads, not as a score.

## Two worked moments

Using only the request and the tools (calculator, brief form). No answer files or match records were opened.

**Moment 1: Venator, 34:25** (`match3_round5/shop_000608_079.txt`). 7,866 in hand; 11 items, 1 free slot; level 30;
team 10% behind (-21k); 5 deaths.
- Q2/Q11: the enemy is spirit-leaning (48% of team spend) and CC-heavy (Rem Knockdown and Silence Wave, Billy stun,
  Drifter Slowing Hex). **Problem hero:** Seven, the richest (43k, marked fed). He dealt 3,232 of the 7,315 read
  damage, all spirit, and got a killing blow. Billy is second (melee).
- Q3: Venator's damage is gun and bullet abilities; only the trap scales with spirit, so spirit counters that need
  spirit damage to apply are out (his Suppressor-on-Venator warning).
- Q9: vitality is 800 from its next step (5,600 → 6,400); spirit is 1,600 from 4,800 but that spike is nearly
  useless here.
- Q10 pillars: AoE (grenade) yes; single target yes; lifesteal no (Restorative Shot only); CC immunity no.
- Q12, the calculator against Seven at his tiers:
  - Spellbreaker: +28% EHP, but no Seven hit clears its 175 threshold, so only its passive resist counts. This is
    the direct counter his method names ("6,400 answer after core"); the files cut its main effect here.
  - Silencer: silences Seven's casts and cuts his spirit damage 25%, but the build-up takes about 12 s of firing.
  - Colossus (pays 5,600): +56% EHP.
  - Vampiric Burst: fills the lifesteal pillar, but Seven's Spirit Burn (-70%) and Drifter's Toxic Bullets cut healing.
  - Unstoppable would fill the CC pillar against Rem's stuns; not modelled.
- Q14/15: 34 minutes, behind, high stakes: argues for survivability over damage.
- **Where it leads:** a survivability buy aimed at Seven's spirit burst, Colossus or Silencer. It does not settle it.
- **Stuck on:**
  - whether Mid Boss is up and when the next fight is (Q14);
  - whether Seven's Storm Cloud ult is on cooldown (Q7);
  - which items allies hold against CC (Q13 had only raw lists);
  - who killed me in the 3 deaths with no panel;
  - Seven's real share of fight damage beyond my own deaths (Q11).

**Moment 2: Bebop, 16:30** (`match3c_round2/shop_010150_219.txt`). 5,558 in hand; 4 items, 5 free slots; level
19; team 15% behind (-13k); 7 deaths, 15-28 kills; 0 enemy Walkers destroyed (3 flex slots locked).
- Q5/Q6: badly behind, dying on repeat. The method says insert *one* defensive item inside the build and keep heading
  for a spike; do not switch builds.
- What kills me: read panels are 54% bullet, 30% spirit, 16% melee. The killers are Drifter (gun, melee, bleed; bonus
  against an isolated target) and Holliday. Billy is the richest (18k, fed) but appears in no panel read.
- Q3: Bebop has the 2nd-highest base HP and hooks; the loaded build is a tank build.
- Q9 finds what the request does not say outright: weapon spend is 2,400 and vitality 1,600.
  - Headhunter pays 2,400 (it upgrades Headshot Booster) → weapon 4,800 (+18% → +46%).
  - Bullet Resilience costs 3,200 → vitality 4,800 (+20% → +38% base HP).
  - Both together: 5,600, 42 souls short (about 2 seconds of income).
  - Calculator: Bullet Resilience +63% EHP against this damage mix; Spirit Resilience +36%; Headhunter +26% fight
    damage.
- Q14: Mid Boss is near (~18-20 min), so a tempo buy now, spent before the fight, fits his rule.
- **Where it leads:** Bullet Resilience now (stop the bleeding against bullet and melee, completes vitality 4.8k),
  then Headhunter seconds later (completes gun 4.8k). That is a double spike, like his own Wraith example (db5x 2:36).
  Other sources call generic Bullet Resilience a weak anti-gun buy (`enemy_comp.md`), so this is contested. A
  Spirit-Resilience line also reaches vitality 4.8k if the unread deaths were spirit.
- **His "behind" rule:** a broke hero farms toward the spike rather than fights. The request cannot say whether that
  fits, because the lane, the map and Mid Boss state are not in it.
- **Stuck on:**
  - deaths 6-7 have no panel, so the threat read is from deaths 3 and 5, seven minutes old;
  - per-enemy K/D/A is read from the screen but not passed;
  - Yamato's and Vindicta's souls were not read;
  - no enemy ult or HP state (Q7);
  - no Mid Boss timer (Q14).

**What the two moments show.** His procedure works on our context where it touches spend, prices, kits and death
panels. In both moments it produced a reasoned shortlist, and in moment 2 it found something the request leaves
implicit: one purchase completes two spikes. It stalls on three things the request lacks:
1. **Timing state:** enemy ultimates, Mid Boss and objective state, the next fight.
2. **Fight-level threat:** who does the damage in fights, beyond my own death panels.
3. **A pillar and coverage summary** of my kit, my items and my teammates' items.

The first two are what his windows and his problem-hero rule run on.
