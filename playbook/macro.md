# Macro playbook: farming, lanes, objectives, fight or farm

This page is **opinion**: what good players say about macro (where to be, what to do between fights), paraphrased from
seven videos and two Reddit threads, with the reason each source gives and a check of every number against our fact
pages (`ontology/mechanics/macro.md`, `economy_and_slots.md`, `ontology/heroes/*.md`, `out/items.md`). Read each entry
as "a strong player argues X because Y; Y is (or is not) true in build 6913". The reasons matter more than the verdicts.
Sources: [dew-macro], [ashires-macro], [lane-guide-paz], [farm-danscara], [fight-or-farm-avg], [think-eternus-heresy],
[apollo-macro] (general parts; Apollo-only advice is on [heroes/apollo.md](heroes/apollo.md)),
[reddit-macro-not-counters], [reddit-high-souls]. Most videos predate the 2026-11-26 patch (marked "pre-patch").

## Concepts

- **Macro / micro**: macro is decision-making on the map (where to go, what to take, when to fight); micro is
  mechanics inside a fight (aim, parries, combos).
- **Wave**: the group of troopers (minions) each team sends down each lane every 30 s. **Clear** a wave = kill it.
- **Shove / push**: kill the enemy wave fast so your own wave walks toward the enemy objective. A **shoved** lane has
  its wave at or near the enemy Guardian/Walker. **Crash** = a wave reaching an objective.
- **Wave priority (prio)**: your lane's wave is winning or pushed, so you are free to leave; the enemy must answer it.
- **Freeze**: deliberately not shooting the wave so the enemy wave kills yours (used here to deny an absent enemy).
- **Proxy**: getting behind the enemy wave and killing it before it reaches your base.
- **Secure / deny**: shoot the soul orb that flies up from a dying trooper. Your shot secures it; an enemy shot first
  denies it (steals it).
- **Trade**: an exchange of damage in lane; positive if you dealt more than you took.
- **Space**: map area your team can use safely because the enemy is busy or pushed back.
- **Spike / power spike**: a moment your hero gets much stronger (ultimate unlock, a maxed ability, a key item, an
  investment threshold such as 4,800 souls in one category).
- **Gank**: leaving your lane to attack another lane, making a numbers advantage. **Roam / rotate**: move to another
  part of the map to have impact. **Match the rotation**: the enemy sends someone too.
- **Tower dive**: attacking enemies who stand under their own Guardian.
- **Invade / counter-jungle**: taking camps and boxes on the enemy side of the map.
- **Jungle / camps**: neutral camps ("haunts") between lanes. **Box running**: breaking crates/heavy crates/statues for souls.
- **Sinner's / sinners / "centers"**: Sinner's Sacrifice, the melee-timing soul machine that spawns at 8:00
  (auto-captions write "centers").
- **Anchor**: a hero who holds a side lane and farms it, absorbing an enemy's attention. **Active / tempo hero**: a
  hero who wants to fight and roam early. **Scaler / carry**: a hero who needs souls and gets stronger late.
- **Split push**: pushing a side lane while the enemy is elsewhere, forcing them to send someone.
- **Bag**: unsecured neutral souls you carry; you drop them as a soul bag on death.
- **Death ball**: the whole team moving together.
- **Debt** (AVG's term): the impact you owe your team once you have a lead or a spike.
- **Win condition**: the thing a team or lane needs to happen to win (e.g. "our carry gets farm", "we win the mid boss fight").
- **Lull**: a stretch with no timed objective up (no urn, rift or mid boss).
- **Backdoor**: hitting an objective while no enemy troopers are near; the game protects objectives against this.

## Reading the map and information

### No health bars on the minimap means you have no info: play safe
- **Claim**: When enemies are visible you see their health bars on the map; when none show, all of them are missing and
  you should assume something is coming and not walk up alone.
- **Reason**: You cannot see where the threat is. Repeated solo deaths to the same picking hero follow from walking
  into the unknown with no teammate near.
- **Applies when / does not apply when**: Applies whenever enemies are missing. Less strict if a teammate is close by.
- **Checkable facts**: "visible enemies show health bars on the map": not in our pages.
- **Source**: [dew-macro] dew, 2026-12-09, rank not stated (says he was the only Eternus in that lobby).

### Shoved waves tell you where the enemy can be
- **Claim**: If your waves are pushed into the enemy in two lanes and the third enemy wave is pushing into you, the
  enemy is most likely near the waves pushing your way, not behind their own shoved lanes. Do not walk alone onto a wave
  that is shoving toward you when you have no info.
- **Reason**: Enemies have to stand near waves to clear them or play off them; running past their wave to fight at
  your base card is unrealistic. When a wave comes back to you and nobody is visible, they may be waiting at it.
- **Applies when / does not apply when**: Applies when no enemies show on the map. A pushed lane makes it likely, not
  certain, that the area is safe.
- **Checkable facts**: none.
- **Source**: [dew-macro]; also [reddit-macro-not-counters] (OP: read missing heroes and leave a shoved lane before
  they start shooting; c:19tr2ndj7gu75: a carry who is the only one visible gets dived by 3+).

### Leave a lone side lane when a fight starts elsewhere
- **Claim**: When your team starts a play on the far side of the map and you are alone in a side lane, leave the lane.
- **Reason**: The enemy reads the same map: "their team is over there, the lone one here is free", and sends two or
  three to jump you.
- **Applies when / does not apply when**: Applies when you are isolated and visible.
- **Checkable facts**: none.
- **Source**: [apollo-macro] Cac2510_, 2026-11-22, Rank #1 Apollo, pre-patch.

## Laning phase

### Lane timers in order (a beginner can win most lanes just by being on time)
- **Claim**: Show up on time to: waves (every 30 s), tier-1 camps (2:00), heal snacks (2:30), boxes, heavy boxes and
  golden statues (3:00), bridge buffs (5:00), Sinner's Sacrifice (8:00). Being punctual wins most low-rank lanes even
  without trading.
- **Reason**: Each is free income or power. Tier-1 camps are about 120 souls and respawn in about 90 s, so 3:30 is
  another timer; boxes are frequent souls; statues give permanent stats; the buffs give the strength to end the lane in
  the next three minutes; 8:00 starts the next phase of the game.
- **Applies when / does not apply when**: Applies every game. Most valuable for players who cannot yet win lanes by
  fighting.
- **Checkable facts**:
  - wave every 30 s: matches (30 s until 20:00, `macro.md`).
  - tier-1 camp first spawn 2:00: matches. Respawn ~90 s: matches (85 s). ~120 souls per camp: not in our pages (a weak
    creep is 43 base; camp sizes unknown; a 3-creep camp would be ≈129 [inferred]).
  - four tier-1 camps on the map (one green, one yellow, two blue): not in our pages (camp count unknown).
  - heal snacks spawn 2:30: not in our pages (only "36 healing snacks" on the map).
  - boxes, heavy boxes, statues at 3:00: matches (breakables first spawn 180 s; 338 crates and 150 statues at 3:00).
  - bridge buffs at 5:00: matches (timed powerups first spawn 5:00, every 300 s).
  - Sinner's Sacrifice at 8:00: matches.
- **Source**: [lane-guide-paz] Paz, 2026-11-06, rank not stated, pre-patch.

### Waves: 4 troopers, secure every orb
- **Claim**: Keep at least one bullet ready to shoot the orb above each dying trooper; otherwise the enemy denies it.
  The medic trooper also drops a heal that tops up you, nearby allies and your own wave.
- **Reason**: Half the value is in the flying orb; a denied orb goes to the enemy instead. The medic heal keeps you in
  lane and helps your wave push.
- **Applies when / does not apply when**: Always in lane.
- **Checkable facts**:
  - four troopers per wave: matches (squad size 4).
  - three normal + one healer per wave: not in our pages (composition unknown; a 2024 note says one melee trooper per wave).
  - orb must be shot to get full value, enemy can deny it: matches (half the bounty is the flying orb; denier gets 100%).
  - 100 ms window to secure before the enemy can deny: not in our pages.
  - medic heal also heals troopers: matches (`trooper_medic.AOEHealthPickup`, heals troopers ×1.3 over 8 s).
  - clearing a wave with a partner ≈235 souls each, alone ≈410: matches roughly (at ~1:30 a wave is 4 × 103 = 412 solo;
    two players get 0.54 each ≈ 222 [inferred]).
- **Source**: [lane-guide-paz].

### One solo laner, one box runner (simple soul efficiency)
- **Claim**: From 3:00, a duo can have one player clear the waves alone while the other runs boxes. Giving the solo
  waves to the partner who scales and running boxes yourself raises the team's total souls.
- **Reason**: The waves still get collected, and the boxes are extra income nobody else would take. Heresy adds that
  boxes are far stronger than they used to be, so a weak laner can win the lane economically instead of in PvP.
- **Applies when / does not apply when**: Applies when the solo laner can hold the wave safely. Paz says it is not
  always optimal at higher levels.
- **Checkable facts**: two players sharing a wave get 108% of it as a team vs 100% solo: so the wave itself pays the
  team slightly more when shared [inferred from `TrooperKillGoldShareFrac`]; the gain from splitting comes from the
  box runner's extra income, not from the wave. Heresy's aside that splitting waves "decreases team soul generation"
  is only true once box income is counted: differs (source: sharing a wave lowers team income; our page: sharing a wave
  alone pays 108%, `macro.md`).
- **Source**: [lane-guide-paz]; [think-eternus-heresy] HERESY, 2026-10-03, Eternus, pre-patch.

### Box route trade-off: boxes vs heal snacks in the same building
- **Claim**: Clearing every box in a dense building denies them to the enemy, but then a later trip back for the heal
  snacks there gives no souls on the way.
- **Reason**: Heal snacks (10% max HP each, 3-minute respawn) let you stay on the map instead of walking to base; pairing
  them with boxes makes the trip pay twice.
- **Applies when / does not apply when**: Applies to buildings with both boxes and snacks.
- **Checkable facts**: heal snack 10% max HP: not in our pages. 3-minute respawn: not in our pages. Box respawn 165 s:
  in our pages (not claimed by the source).
- **Source**: [think-eternus-heresy].

### Win the first wave and plan which waves to fight on
- **Claim**: Clear the first wave first to get the first buy and hold the good space (e.g. the bridge). Decide with
  your partner which waves to be aggressive on: show up healthy at the 2:30 wave to contest the 3:00 lane boxes; let the
  4:00 wave crash into your Guardian so the 4:30 wave meets you on your side, making the 5:00 buff wave safe to clear.
- **Reason**: Space in lane decides who can contest the camps and boxes that spawn next; a wave that meets on your side
  is safer to fight over.
- **Applies when / does not apply when**: Advanced lane play; needs a coordinated partner.
- **Checkable facts**: boxes 3:00 and buffs 5:00: matches (see timers).
- **Source**: [lane-guide-paz].

### Know the second-ability and ultimate timers, and start the fight before you unlock
- **Claim**: The second ability unlocks on about the third trooper of the third wave. If you know you will hit an
  unlock first (second ability, or the ultimate), start the trade as it happens and unlock mid-fight.
- **Reason**: You maximise the time you have a tool the enemy lacks; even a ~100-soul lead in reaching the ultimate
  matters.
- **Applies when / does not apply when**: Strongest in ability-focused lanes (Paz names Mina and Apollo; for Bebop the
  second unlock is usually the hook).
- **Checkable facts**:
  - second ability at 500 souls earned: in our pages (`economy_and_slots.md`: unlocks at 0, 500, 1,400, 3,200). "Third
    trooper of the third wave" ≈ 9-10 shared troopers at ~55 souls each [inferred]: roughly matches.
  - ultimate unlock at 3,800 souls: differs (source 3,800; our pages 3,200 souls earned, `economy_and_slots.md`). The
    600 starting souls may explain the gap if the source counts them [inferred].
- **Source**: [lane-guide-paz].

### Freeze the wave when the enemy is off boxing
- **Claim**: If the enemy duo leaves the wave to run boxes, stop shooting it so their wave kills yours unattended.
- **Reason**: Your wave dies to their wave, so they get none of its souls: the duo is down about 450-500 souls, which
  can decide the lane and hand you the ultimate first.
- **Applies when / does not apply when**: Applies when the enemies are absent from the wave. Combine with arriving
  early to the next fight.
- **Checkable facts**: one wave is worth 4 × B, ≈440 souls at 5:00: matches. Trooper suicide into objectives pays 0
  (`macro.md`); troopers killed by enemy troopers paying nobody: not in our pages (implied).
- **Source**: [lane-guide-paz].

### Trading: use cover, and trade into cooldown windows
- **Claim**: Peek corners with the right side of your body (third-person camera). Hold different cover spots from your
  partner to cross-fire the enemy duo and force them off the wave ("grid theory"). Trade when you have wave priority or
  when the enemy's key ability is down.
- **Reason**: Split angles leave the defenders no safe side of a box; their best answer is to give up the wave. A
  wave with one more trooper always wins if nobody touches it. Once a lane-defining ability is spent, the enemy has
  little damage left.
- **Applies when / does not apply when**: In lane. Examples by hero are in "Hero-specific asides" below.
- **Checkable facts**: none (cover geometry is not in our pages).
- **Source**: [lane-guide-paz].

### Against a safe, strong-early lane, pick your wave
- **Claim**: If the enemy is stronger at first but you spike after your first level and ability, play the first two
  waves safely and show up to the third wave (1:30) with full health to contest the 2:00 camp.
- **Reason**: You force the fight at the moment you are relatively strongest, then turn position into souls.
- **Applies when / does not apply when**: Against high early gun damage with weaker abilities (Paz names McGinnis).
- **Checkable facts**: camp at 2:00: matches.
- **Source**: [lane-guide-paz].

### Use a lane lead to end the lane, not to box passively
- **Claim**: When you hit a spike first (ultimate, a big item such as Tesla Bullets for Ivy), use it to kill the lane
  or the Guardian. If the enemies ignore the wave to box, both laners buy Monster Rounds and take the tower. At 40-50%
  HP the enemy is effectively dead: burn them slowly and hit the tower instead of diving.
- **Reason**: An advantage you do not cash in decays as the enemy catches up. Monster Rounds speeds objective damage.
  A risky dive is unnecessary when the enemy cannot contest you anyway.
- **Applies when / does not apply when**: Dive only when confident you can kill quickly before the tower re-targets.
- **Checkable facts**: Monster Rounds is a T1 weapon item, +25% weapon damage vs NPCs: matches (`out/items.md`).
  Whether Guardians count as "NPCs" for it: not in our pages. Tesla Bullets is a T3 3,200 item: matches.
- **Source**: [lane-guide-paz]. Same idea for keeping lane pressure while ahead: [apollo-macro] (stay present and hit
  the tower so the enemy cannot leave to box and equalise).

### Don't spend every free second on chip tower damage
- **Claim**: When winning, players often poke the Guardian at every chance; it is often better to steal boxes, play
  for spikes, and build a soul lead first, then take the Guardian in one go.
- **Reason**: Indirect soul efficiency created the kills and the lead; with that lead the Guardian falls in one push.
- **Applies when / does not apply when**: Applies when the lane is won but not yet ended. Contrast with the entry above.
- **Checkable facts**: none.
- **Source**: [think-eternus-heresy].

### Ganking rules
- **Claim**: Gank when you know the extra player ends a lane (enemies low under their Guardian), or to relieve a
  teammate in a rough lane. Three rules: clear your own wave first; show up, take the value and leave; call "missing"
  when your opponent leaves, then either match the gank or hit their now-empty Guardian.
- **Reason**: A gank makes a 3v2. Staying splits waves three ways, leaves your partner alone 1v2 and costs your own
  lane's souls.
- **Applies when / does not apply when**: Gank windows often appear during 3:00 box runs if your partner can hold the
  wave for 30-45 s.
- **Checkable facts**: ganking "across the map with a teleporter" during the lane phase: differs if meant before 8:00
  (source implies lane-phase use; our page: teleporters open at 8:00, `macro.md`).
- **Source**: [lane-guide-paz]. AVG adds that a lane that looks unwinnable can be left early to gank mid ([fight-or-farm-avg]).

### Win conditions decide lane play and items
- **Claim**: At high level, ask whether your duo has better wave clear, poke, all-in or sustain, and play to that while
  denying theirs. Items solve lane problems, not a fixed left-to-right order: Rusted Barrel against stack builders,
  Monster Rounds for wave clear, Slowing Hex against movement abilities.
- **Reason**: Items are bought to solve problems or push advantages. A weak-sustain lane that only stalls can still
  succeed if the other two lanes win.
- **Applies when / does not apply when**: Rusted Barrel helps against Haze and Infernus stacks, not against a
  burst-ability hero such as Viscous.
- **Checkable facts**: Rusted Barrel reduces target fire rate 32% for 5 s: matches the reasoning (fewer bullets, fewer
  stacks). Slowing Hex silences movement items and abilities: matches (`out/items.md`).
- **Source**: [lane-guide-paz].

### Losing the lane: buy time, never die for a lost Guardian
- **Claim**: If you cannot win the lane, slow the loss, secure your own Sinner's before they steal them, or send numbers
  to the winning side to take a Guardian back. Losing all three Guardians without taking one is the outcome to avoid.
- **Reason**: As long as one enemy Guardian has fallen, the game is salvageable; a lost tower plus your death gives the
  enemy kill bounty and your farm.
- **Applies when / does not apply when**: Applies once the Guardian is beyond saving.
- **Checkable facts**: Guardian 1,375 souls total (40% near, 60% split to all 6): in our pages, not claimed by source.
- **Source**: [lane-guide-paz]; same advice from [dew-macro] (next entry).

### Losing lane: take your own camps before your tower falls; winning lane: invade
- **Claim**: If you will lose the lane, farm your own camps before the Guardian dies. If you win it, invade and take
  the enemy's farm.
- **Reason**: Taking your own camps denies them to the enemy, who then has nothing to steal. A team without its tower
  has no safe spot, so their camps are open; stealing their farm is a double swing (Dew: take 300, a 600 swing).
- **Applies when / does not apply when**: Invading needs info and a teammate near, especially when carrying a big bag.
- **Checkable facts**: "300 from the center" if it means a Sinner's Sacrifice: differs (source ~300; our page 155 base
  +1.5%/min, ≈179 at 10:00 [inferred]); if it means camps in general: not in our pages. The doubling (they lose what you
  gain) is arithmetic.
- **Source**: [dew-macro].

### After 8:00, leave the lane: a 2-2-2 setup
- **Claim**: From 8:00 you are no longer bound to your lane. A simple default is two players around each lane: the
  side-lane wave goes to the one hero who wants souls most (Paz names Venator, Wraith, Rat King, even Victor), while
  low-economy heroes (Rem, Paige, Holliday) box nearby.
- **Reason**: The soul-hungry heroes scale better with the same souls; the others work fine poorer.
- **Applies when / does not apply when**: Paz calls it a gross simplification for new players.
- **Checkable facts**: none.
- **Source**: [lane-guide-paz].

## Farming and the soul economy

### Three defaults: farm, push waves, or fight
- **Claim**: At any moment you should be doing one of three things: getting money (take their camps, shove waves,
  box), pushing waves out, or fighting. Not "doing both" half-way, and never nothing.
- **Reason**: Pushed waves give you priority: space on the map to move, farm, take vision or mid boss, while an enemy
  must go catch the wave.
- **Applies when / does not apply when**: Always; with info.
- **Checkable facts**: none.
- **Source**: [dew-macro].

### Take enemy camps before your own
- **Claim**: When the wave is handled and it is safe, take the enemy's camps first and come back to yours after.
- **Reason**: Your camps stay available to you later; theirs you are stealing. Kills or a missing enemy give you the
  window to do it.
- **Applies when / does not apply when**: Needs info that you will not be jumped. Ahead and spiked heroes can do it
  more.
- **Checkable facts**: none.
- **Source**: [ashires-macro] AShires, 2026-10-20, Eternus, pre-patch; [think-eternus-heresy] ("prioritise enemy jungle,
  then double back to yours"); [dew-macro]; [fight-or-farm-avg] (farm the enemy side when your team makes space).

### Shove the wave, then do something
- **Claim**: Always push your wave before going to a camp, box route or objective. The faster the wave goes out, the
  sooner you can leave.
- **Reason**: A shoved wave keeps your tower safe and makes the enemy spend time; leaving a live wave costs its souls.
- **Applies when / does not apply when**: Always.
- **Checkable facts**: none.
- **Source**: [lane-guide-paz]; [ashires-macro].

### Spend souls before you fight, and never take a bag into a fight
- **Claim**: Do not walk into a fight, rift or dive while holding a large unspent sum or an unsecured bag; buy first.
- **Reason**: Unspent souls are missing power (Danscara walked in with 6,300 of a 13k net worth unspent and lost a fight
  he would have carried with Infuser). An unsecured bag is dropped on death for the enemy to take.
- **Applies when / does not apply when**: Applies when a shop is reachable on the way.
- **Checkable facts**:
  - unsecured neutral souls drop as a bag on death: matches (if ≥ 50 + 5/min; needs a heavy melee; lasts 180 s).
  - Infuser costs 6,400 (T4): matches (`out/items.md`).
- **Source**: [farm-danscara] Danscara, 2026-11-25, rank not stated (low-MMR unranked games), pre-patch;
  [ashires-macro] (800 bag at a Walker, 1K bag at a rift); [apollo-macro] (1,000 bag dive).

### Reset when HP and gold line up
- **Claim**: Go back to base when you are low and close to an item; on the way, pick up boxes to reach the price. Do
  not reset if you will not have the item when you arrive.
- **Reason**: Base is the fastest way back onto the map at full strength. Health, souls and the next spike all point
  the same way, so the reset costs little.
- **Applies when / does not apply when**: AVG rejects running heal snacks instead of resetting in that spot because
  base is faster. Heresy uses snacks to stay on the map when not buying.
- **Checkable facts**: the 3,200 threshold he waits for is the T3 item price: matches.
- **Source**: [fight-or-farm-avg] AVG, 2026-10-08, Rank #1, pre-patch.

### Late game lulls: just farm safely
- **Claim**: When no urn, rift or mid boss is up, both teams should farm boxes and camps without dying and wait for the
  deciding fight. Do not overcomplicate the late game.
- **Reason**: The more souls you have when the game-deciding fight starts, the better prepared you are.
- **Applies when / does not apply when**: In lulls only.
- **Checkable facts**: mid boss respawn 7/6/5 min; urn every 5 min from 10:00; rift every 7 min from ~12:00: in our
  pages (supports that lulls exist; not claimed by source).
- **Source**: [think-eternus-heresy].

### Parry camp creeps
- **Claim**: Parry neutral camp creeps when you can.
- **Reason**: A parried creep takes increased damage while parried (does not work with Rebuttal).
- **Applies when / does not apply when**: Farming camps.
- **Checkable facts**: parried creeps take increased damage: not in our pages.
- **Source**: [ashires-macro].

### Group the haunts before AoE
- **Claim**: Use line of sight to drag camp creeps together, then AoE them. Paz: group tier-1 creeps and melee all three.
- **Reason**: More creeps per hit clears faster.
- **Applies when / does not apply when**: Many camps allow it.
- **Checkable facts**: none.
- **Source**: [think-eternus-heresy]; [lane-guide-paz].

## Fight or farm

### Heroes sit on a farm-fight spectrum; play the middle that fits yours
- **Claim**: Picture a scale from farming (boxes, jungle, Sinner's, split pushing) to fighting (creating space,
  invading, pushing deep, hurting enemies to slow their farm). Wraith sits toward farm, Drifter and Vindicta toward
  fight. Doing only one all game makes you useless; the skill is balancing both for your hero.
- **Reason**: Farming heroes win through items; fighting heroes win by turning strength into the enemy's lost farm.
  Each hero has its own ideal point.
- **Applies when / does not apply when**: General frame; AVG warns it should not be over-generalised.
- **Checkable facts**: none.
- **Source**: [fight-or-farm-avg].

### Scalers farm; fighters fight on spikes
- **Claim**: If your hero scales, farm most of the time; if your hero needs a spike, farm to it and fight once you have
  it. A fighting hero still needs roughly 1k souls per minute; if you fall far behind, stop fighting and farm.
- **Reason**: A scaler joining a 4-5 player fight gets little: a kill split four ways is worth ~140 souls. Fighters
  are strongest right after a spike; if poor they cannot fight anyway.
- **Applies when / does not apply when**: Not when a fight happens on your side of the map or a solo/duo kill is free.
- **Checkable facts**:
  - four-way kill split ≈140 each: matches at about 12:00 (base 200 + 50/min = 800; share 0.175 each = 140 [inferred]).
  - "1k souls per minute" target: not in our pages (for scale: one lane's waves alone pay 880-960/min at 5-10 min).
- **Source**: [dew-macro]. AVG quotes ~1k souls per minute as a beginner Wraith pace ([fight-or-farm-avg]).

### Active heroes must win lane; anchors control a side
- **Claim**: Active heroes (Yamato, Drifter, Shiv) need to win lane because they roam with that lead. Ult-reliant
  heroes (Venator, Graves) should anchor a side lane: they control space but are too slow to make plays and want
  enemies to come to them.
- **Reason**: A hero whose strength is always on (Yamato's kit without her ultimate) can press any time; a hero who is
  strongest only while the ultimate is up has impact only then, however rich.
- **Applies when / does not apply when**: Hero roles change with patches; AVG says identifying them is the hard part.
- **Checkable facts**: Venator's Ira Domini cooldown 160 s: in our pages (`venator.md`). "Max ultimate plus a 2-point
  shotgun at ~9K souls": roughly matches (11 ability points at 8,400 souls, assuming tier costs 1/2/5 [inferred]).
- **Source**: [fight-or-farm-avg].

### Strength is power spikes, not soul count
- **Claim**: Judge whether to fight by who is spiked (ultimate up, maxed key ability, key item), not by net worth.
  Rotate when your ultimate is up and theirs is down.
- **Reason**: A richer enemy without an ultimate can lose to a poorer one who has it.
- **Applies when / does not apply when**: General.
- **Checkable facts**: none.
- **Source**: [fight-or-farm-avg]; [dew-macro] (spikes in lane and after; do not sit AFK farming while spiked).

### Before a fight, top off the spike that is close
- **Claim**: If an item spike is very close (AVG: an 800-soul Close Quarters from a nearby Sinner's), take that farm
  before rotating into a fight, and accept responsibility for the time spent.
- **Reason**: You then fight at the strongest you can be for this stage. Farming while teammates create space puts you
  in their "debt": you must pay it back with the spike.
- **Applies when / does not apply when**: If you are already far stronger than the enemy, you can skip the buy.
- **Checkable facts**: Close Quarters T1, 800 souls: matches. Mystic Shot T2: matches.
- **Source**: [fight-or-farm-avg].

### The "debt" test
- **Claim**: A lead or a fresh spike puts you in debt to your team: use it for impact (a gank, a tower, space). Once
  you have paid (e.g. ended another lane), you can be selfish for a while and farm.
- **Reason**: Making impact only when owed avoids unnecessary plays and makes all necessary ones. Signs you are not in
  debt: your team's towers are up, you are ahead and well placed.
- **Applies when / does not apply when**: AVG: on a self-sufficient carry (Wraith) you can run up large debt (push a
  Walker while the team fights) if you will repay it by winning the big fight later.
- **Checkable facts**: none.
- **Source**: [fight-or-farm-avg].

### When no farm is up, fighting is free
- **Claim**: Rotate to help a pressed teammate when nothing valuable is spawning; if Sinner's are about to spawn, a
  farming hero should give the tower and take the Sinner's instead.
- **Reason**: Fighting costs nothing when there is no farm to lose; and when ahead you should not let the enemy take
  your tower and your Sinner's for free.
- **Applies when / does not apply when**: Depends on hero: AVG on Wraith would not take a 2v3; on Yamato he would.
- **Checkable facts**: Sinner's at 8:00: matches. A solo kill worth ~730 at ~8:00: matches (base 600 × 1.25 = 750
  [inferred]).
- **Source**: [fight-or-farm-avg].

### 8:00 is the pivotal early moment
- **Claim**: At 8:00, invade the enemy jungle if you are spiked.
- **Reason**: Everyone goes to Sinner's and camps at once, so players are spread and need resources; a spiked hero can
  cut them off. Paz: have health at 8:00 for the invade.
- **Applies when / does not apply when**: Needs a spike or a lead.
- **Checkable facts**: Sinner's and strong camps spawn at 8:00; teleporters open at 8:00: matches (`macro.md`).
- **Source**: [fight-or-farm-avg]; [lane-guide-paz].

### Use your ultimate often; count ultimates
- **Claim**: Look at the ult indicators: if your team has more ultimates up, go fight. Use your own ultimate often
  rather than saving it; but sometimes hold it for a known upcoming fight (Heresy held Chain Gang for the mid boss).
- **Reason**: More uses means more value; an ult advantage wins fights. Holding is right when a kill now would respawn
  in time for the objective anyway.
- **Applies when / does not apply when**: Exception: one huge enemy ultimate can outweigh a count (Dew names Dynamo).
- **Checkable facts**: none.
- **Source**: [dew-macro]; [think-eternus-heresy].

### Force out escape cooldowns, then punish
- **Claim**: Bait the enemy's escape ability, then use the window (and call teammates) to kill them or take their camps.
- **Reason**: While the escape is on cooldown they cannot leave; a smart enemy plays far back, which gives you their
  side of the map.
- **Applies when / does not apply when**: Needs a teammate near.
- **Checkable facts**: see Mina and Wraith asides below (32 s and 50 s: matches).
- **Source**: [dew-macro].

### Commit to a bad call rather than none
- **Claim**: When the team is split on going in, committing together to a weak plan beats half the team running in.
- **Reason**: Hesitation leads to dying one by one (Danscara lost a fight with three Rejuvenator credits that way).
- **Applies when / does not apply when**: Team fights.
- **Checkable facts**: Rejuvenator up to 3 credits: matches.
- **Source**: [think-eternus-heresy]; [farm-danscara].

## Objectives

### Soul Urn: play for it every time
- **Claim**: Play for the urn and the bridge buffs every time and call them out; often few players contest them.
- **Reason**: Urn control kept Heresy's team almost even in souls while down a rift and a Walker.
- **Applies when / does not apply when**: Not when an enemy ultimate makes it uncontestable (Rat King's).
- **Checkable facts**: urn reward 250 + 70/min (950 at 10:00, 1,650 at 20:00), +35% to the runner: in our pages
  (supports the claim; not quoted by the source).
- **Source**: [think-eternus-heresy].

### The side laner should not run the urn
- **Claim**: If the urn spawns near you on a side lane, call someone else to run it so you keep farming the wave.
- **Reason**: The side wave keeps paying and holding pressure; the runner's trip takes you off it.
- **Applies when / does not apply when**: When a teammate can run it.
- **Checkable facts**: urn decays from 45 s after pickup: in our pages (not claimed).
- **Source**: [apollo-macro].

### Before a rift, take blue wave priority
- **Claim**: When the rift spawns, first make sure you own the blue (Broadway) wave, even if that makes you a bit late.
- **Reason**: A shoved blue wave protects your blue Walker, threatens theirs, and lets you bail from the rift fight to
  backdoor their Walker. Heresy calls the blue Walker the most important one; trading a rift for it is often right.
- **Applies when / does not apply when**: Applies to urn fights too, to a lesser degree.
- **Checkable facts**: blue = Broadway: matches (`macro.md` lanes). "Blue Walker is most important": not in our pages.
- **Source**: [think-eternus-heresy].

### Rift fights: count ultimates and don't throw lives
- **Claim**: Before contesting a rift, take stock of which ultimates and defensive tools each team has. Don't let
  three players die for one rift.
- **Reason**: Deaths cost souls and also the pressure the survivors would have had (camps, boxes, taking a lane).
- **Applies when / does not apply when**: Disengage when an objective-winning enemy ultimate lands (Rat King).
- **Checkable facts**: rift reward 1,260 + 222/min: in our pages (not claimed). Comeback/trailing resist at the rift:
  see "Disagrees with the game files".
- **Source**: [ashires-macro]; [think-eternus-heresy].

### Catch rotators while they clear waves
- **Claim**: When a rift spawns on one side, wait in the other lanes for enemies who clear their wave before rotating
  and pick them off.
- **Reason**: Players clear their waves before running to an objective, so they arrive late and alone.
- **Applies when / does not apply when**: When your team can afford one fewer at the rift.
- **Checkable facts**: none.
- **Source**: [apollo-macro].

### Mid boss: start early to waste time; count bodies first
- **Claim**: Count living enemies and ultimates before a mid boss fight (AVG: two dead, one in base, zero ultimates =
  winnable). With teammates respawning soon, start hitting the boss early so they are back when the crystal drops.
- **Reason**: The boss takes a while to kill; early damage spends that time while respawns tick down.
- **Applies when / does not apply when**: With low respawn timers.
- **Checkable facts**: mid boss HP 12,500 + 250/min, damage-resist shield: matches the "takes a while" premise.
  Rejuvenator up to 3 credits: matches.
- **Source**: [fight-or-farm-avg]; [apollo-macro].

### Mid boss needs sustained damage, not burst
- **Claim**: Burst heroes (Lash) are poor mid boss takers; send them to hit the enemy base instead.
- **Reason**: You need consistent damage to break through the boss's shield.
- **Applies when / does not apply when**: When the rest of the team can take the boss.
- **Checkable facts**: mid boss shield absorbs 35 + 5/min damage per second: matches the reasoning (a per-second
  absorb cap wastes burst) [inferred].
- **Source**: [ashires-macro].

### Punch the crystal
- **Claim**: When the mid boss dies and nobody is in the pit, anyone (even the carry) should run in and punch the
  crystal.
- **Reason**: Each punch is a Rejuvenator credit for the team; leaving it lets the enemy have it.
- **Applies when / does not apply when**: Watch for an enemy parry.
- **Checkable facts**: crystal claimed by heavy melee, each hit a credit up to 3: matches. Punch pays 500 + 9/min split
  to the team: in our pages.
- **Source**: [fight-or-farm-avg].

### After taking the mid boss, farm the map before pushing
- **Claim**: With the mid boss, pressure everything (urn, rift, their Sinner's) before pushing the base.
- **Reason**: The team without the boss wants to avoid fights, so the team with it can farm the map freely first.
- **Applies when / does not apply when**: Rejuvenator buff lasts a limited time.
- **Checkable facts**: Rejuvenator buff 180 s: in our pages (Heresy: "three minutes, no rush": matches).
- **Source**: [apollo-macro]; [think-eternus-heresy].

### Threaten backdoor to stop the enemy mid boss
- **Claim**: When the enemy is set up to take the mid boss, shove a side wave to threaten their base.
- **Reason**: They become afraid to commit to the boss while their base is under threat.
- **Applies when / does not apply when**: When you cannot win the pit fight directly.
- **Checkable facts**: none.
- **Source**: [think-eternus-heresy]. Same lever as a Wraith pushing a Shrine to pull a defender ([fight-or-farm-avg]).

### Base sieges need a wave; proxy theirs to stall
- **Claim**: To stall an enemy siege, fly past them and kill their wave; push one more wave in one lane before fixing
  the other.
- **Reason**: They need a wave to take your base; killing it buys seconds for teammates to respawn.
- **Applies when / does not apply when**: When you would die anyway.
- **Checkable facts**: Base Guardian, Shrine and Patron take 65% less player damage when no enemy troopers are within
  40 m: matches (`macro.md` backdoor protection).
- **Source**: [ashires-macro].

### Defend your last Walker
- **Claim**: Fight to keep your last Walker alive.
- **Reason**: A living Walker gives a large chunk of resistances to your team.
- **Applies when / does not apply when**: Even when the enemy has Rejuvenator credits, if they are down a player.
- **Checkable facts**: Walker aura +15% bullet and +15% spirit resist to friendly heroes within 28 m: matches (every
  Walker has it, not just the last).
- **Source**: [ashires-macro].

### Do not push past where your Walker would be
- **Claim**: When the enemy Walker in your lane is already down, do not farm past that point unless you know the enemy
  is on the other side.
- **Reason**: Two or three can collapse on you there, and it is far from safety.
- **Applies when / does not apply when**: When enemies are unaccounted for.
- **Checkable facts**: none.
- **Source**: [apollo-macro].

## Late game

### Late game, the waves come first
- **Claim**: Past about 30 minutes your waves are priority number one: contest most waves for priority without dying.
  With good waves, even a team down a lot of souls can force mid.
- **Reason**: Each pushed wave forces an enemy to go catch it; three shoved lanes can leave the enemy three players
  short at the fight.
- **Applies when / does not apply when**: Only with info.
- **Checkable facts**: waves every 25 s from 20:00 and 20 s from 35:00; trooper HP ×1.5 after 35:00; Shrine kill turns
  that lane's troopers into super troopers: in our pages (supports waves mattering more late; not claimed).
- **Source**: [dew-macro].

### Wait for all six before a fight; staggered deaths throw leads
- **Claim**: After losing a player, back off, reset, clear waves and fight again only when all six are up.
- **Reason**: A 5v6 risks losing even with a big lead; the enemy can pick players one at a time while the dead one waits.
- **Applies when / does not apply when**: Even with a Rejuvenator credit left.
- **Checkable facts**: respawn ~70 s at 30:00, cap 90 s: in our pages (supports the cost).
- **Source**: [apollo-macro].

### Kill the backline, not the hero who already used their ultimate
- **Claim**: When a tanky hero has blown their ultimate, ignore them and kill the important enemies.
- **Reason**: A hero whose value is their ultimate is "one and done" after using it.
- **Applies when / does not apply when**: Heresy's example was Rat King's banner.
- **Checkable facts**: none.
- **Source**: [think-eternus-heresy].

## Being behind / ahead

### Behind against a fed enemy: avoid them, split push, let comeback work
- **Claim**: You will not beat a player two or three items ahead. Avoid fighting them, defend, and split push where they
  are not until you catch up; comeback mechanics pay the trailing team more if you stop getting picked.
- **Reason**: Item gaps decide fights; the game pays the behind team extra.
- **Applies when / does not apply when**: The real answer is not letting them get that far.
- **Checkable facts**: comeback mechanics exist: matches (tick gold to the two poorest from 8:00, faster soul securing
  when 20% behind, favoured urn/rift for the trailing team).
- **Source**: [reddit-high-souls c:19tkbll8cbgip, c:19tkfon5kjwps] Reddit user, 2026-12-03, rank not stated.

### Behind against a fed enemy: counter-buy as a team
- **Claim**: Counter-buy; several teammates each countering a part of the fed player's build forces them to avoid you
  or spend slots answering.
- **Reason**: Slots are limited, so counters cost them build space.
- **Applies when / does not apply when**: Disputed (see "Where sources disagree").
- **Checkable facts**: 9 base slots + 3 flex: in our pages (supports slot pressure).
- **Source**: [reddit-high-souls c:19tkbjdfr359g] Reddit user.

### Prevent the carry's farm early
- **Claim**: Read the enemy carry's win condition from the draft: a Haze needs farm and is squishy early, so put spirit
  burst in her lane and send gankers (Mo & Krill, Paradox) to hunt her; against a strong AoE team-fight comp,
  split push and give up rifts, steal their farm.
- **Reason**: Map pressure stops them grouping as six; a fed carry cannot be countered by items late.
- **Applies when / does not apply when**: A commenter notes the gank plan fails against a Magic Carpet + Unstoppable
  Haze, and OP adds after 10 minutes it is too late.
- **Checkable facts**: none.
- **Source**: [reddit-macro-not-counters] Reddit user (OP), 2026-12-06, rank not stated; c:19trtqtev4p9f.

### Proactive beats reactive: use your own timers
- **Claim**: Losing usually comes not from enemy plays but from not using your own short windows (10-30 s after a
  spike with waves pushed) to invade or fight.
- **Reason**: Deadlock has imperfect information; some deaths are simply the flow of the game. More damage and gank
  tools that act on your timers win more than survival counters.
- **Applies when / does not apply when**: Below about Oracle, per the commenter.
- **Checkable facts**: none.
- **Source**: [reddit-macro-not-counters c:19tqswwmsiuoz] Reddit user (rank not stated).

### Ahead and fed: farming alone does not win; group with the lead
- **Claim**: A hyper-farming player must eventually join the team for mid-game objectives, or the team falls behind.
- **Reason**: The rest of the map (rifts, mid boss) is lost while you farm; Danscara lost a rift while chasing on the
  other side.
- **Applies when / does not apply when**: In low MMR, pure farming wins more often.
- **Checkable facts**: none.
- **Source**: [farm-danscara].

## Team play and comms

### Call what you see
- **Claim**: Call missing enemies, enemy ultimates used, urn and buff spawns, the plan ("push in, force their ult,
  back off, re-engage"). Humour softens hard calls.
- **Reason**: At least one teammate will have forgotten; Heresy argues a game with a worse draft was won only through
  calls.
- **Applies when / does not apply when**: Always.
- **Checkable facts**: none.
- **Source**: [think-eternus-heresy]; [lane-guide-paz]; [reddit-macro-not-counters c:19trln1bncd0g] Reddit user, mid Oracle.

## Hero-specific asides (not Apollo)

Kept here because they came from macro sources; each is marked with the hero. Pages for those heroes are owned by
other writers.

- **Mina (Sanguine Retreat, "bats")**: bait her escape, then you have a 32 s window to kill her; she has only 2 stamina,
  so an overextended Mina who spent Rake can lose the lane in one trade. Checkable: Sanguine Retreat cooldown 32 s:
  matches; Mina stamina 2: matches; Rake cooldown 16 s (`mina.md`). [dew-macro], [lane-guide-paz].
- **Wraith (Project Mind, "TP")**: force the teleport, then you have a 50 s window to punish and take her camps.
  Checkable: Project Mind cooldown 50 s: matches (`wraith.md`). [dew-macro]. Wraith clears camps very fast
  ([farm-danscara], bare). AVG: Wraith can push alone while the team fights, then repay by winning the big fight
  ([fight-or-farm-avg]).
- **Venator**: strongest when Ira Domini is up; ult-reliant, immobile, an anchor that wants enemies to come to it; max
  ultimate is a big spike. [fight-or-farm-avg], [dew-macro], [think-eternus-heresy] (an isolated Venator is gankable).
- **Yamato / Drifter / Shiv**: active heroes; Yamato is "permanently spiked" out of lane and should roam. [fight-or-farm-avg].
- **Paradox / Holliday**: when the ultimate (Paradoxical Swap) is down, farm instead of looking for plays (Dew says
  "Holder"; Holliday is the likely match, uncertain). [dew-macro].
- **Lash**: always keep one Grapple for escape; crouch off a zipline before Death Slam to fly forward and catch more
  targets; wait out a Counterspell before slamming. Bad mid boss taker (burst). [ashires-macro]. Paz: bait Ground Strike
  ("slam") into a bad spot; after it he has nothing left ([lane-guide-paz]). Checkable: Ground Strike cd 18 s, Grapple
  charges (`lash.md`): in our pages, not claimed.
- **Celeste**: Light Eater amps her damage and heals her; if it hits, avoid trades; if it misses, punish. Checkable:
  Light Eater makes targets take spirit damage when she attacks and gives spirit lifesteal: matches (`celeste.md`).
  [lane-guide-paz].
- **Mirage**: while Fire Scarabs are on you, you deal 20% less damage and he heals; don't trade until they expire.
  Checkable: Damage Penalty −20%: matches; health steal 8/s for 5 s (`mirage.md`). [lane-guide-paz].
- **Paige**: strong poke lane (Plot Armor barrier, high gun damage); engage after the barrier is used. [lane-guide-paz].
- **Viscous**: save Splatter for the 2:00 camp rather than the wave. [lane-guide-paz].
- **Victor**: ultimate is strong for early tower dives; lane is his weakest phase, so farm out of it; late game with
  Refresher plus Rejuvenator feels unkillable. [farm-danscara] (low MMR).
- **Rat King**: his ultimate is an objective-fight win button; leave the zone when it drops, then re-engage.
  [think-eternus-heresy] (pre-patch, early impressions).
- **Rem**: remlings placed on camps or Sinner's can be scared off with a melee, and you can steal the souls.
  [ashires-macro] (meaning of "center" unclear: Sinner's Sacrifice or a camp).
- **Billy**: long, weak cooldowns early, so play safe in lane; hold a Bashdown for Chain Gang to hit both pulled targets.
  Checkable: Bashdown cd 35 s, Chain Gang cd 175 s (`billy.md`): in our pages, not claimed. [think-eternus-heresy].
- **Haze**: wake a sleeping (Sleep Dagger) target with a light melee only after closing the distance. [think-eternus-heresy].

## Where sources disagree

- **Counter-buying vs macro when an enemy is fed.** [reddit-high-souls] Reddit user says counter-buy as a team, or
  you lose; Reddit user [rd-1ybs84q] in the same thread says nothing you buy beats a player 2-3 items ahead, so avoid and split push.
  [reddit-macro-not-counters] OP says most problems are macro, not counters, and too much counter-buying delays your
  own spikes; Reddit user [rd-1yemlsy] replies with a case where one 1,600-soul Healbane turned the next fight.
- **Chip the Guardian or build an indirect lead.** [lane-guide-paz] and [apollo-macro]: once ahead, stay in lane and
  pressure the tower (Monster Rounds, burn them out). [think-eternus-heresy]: players over-value chip tower damage;
  boxes and spikes often build the lead that takes the tower in one go.
- **Reset to base vs heal snacks.** [fight-or-farm-avg]: when low and near an item, base is fastest; snacks are not the
  answer. [think-eternus-heresy] and [apollo-macro]: take snacks to stay on the map instead of a full reset (when not
  buying).
- **Farm to win vs group.** [farm-danscara]: comeback mechanics make AFK farming viable, but farming alone lost him
  games; [fight-or-farm-avg]: pure farm or pure fight are both useless.
- **Use the ultimate often vs hold it.** [dew-macro]: use it often for value; [think-eternus-heresy]: hold it for a
  known upcoming mid boss fight.
- **Knockdown.** [reddit-macro-not-counters c:19tqswwmsiuoz]: the most overbought counter, use as a last resort;
  Slowing Hex and Rusted Barrel/Disarming Hex are stronger now. OP slots it most games for ganks on mobile heroes.
  c:19trmk9b25zab: it is expensive, cannot be rushed and has weak stats, so it delays your spike.

## Disagrees with the game files

- **Ultimate unlock soul count.** [lane-guide-paz]: 3,800 souls. Our pages: 3,200 souls earned (`economy_and_slots.md`,
  `soul-unlock-data.json`). Possibly the source counts the 600 starting souls [inferred].
- **Comeback resist at the rift.** [think-eternus-heresy] (2026-10-03) cites the enemy's comeback resists making a
  rift unwinnable. Our page: rift trailing resist was removed on 2026-11-30 (`macro.md`); the trailing bonus now acts
  through faster capture and extra rift troopers. Pre-patch claim, likely stale.
- **Plated Armor "stops" damage.** [ashires-macro] says Plated Armor stops all of Venator's damage and most of Baba's
  and Vindicta's. Our page: 30% chance to deflect a bullet and 50% chance to block on-hit effects (`out/items.md`). It
  reduces, it does not stop.
- **Sharing a wave lowers team income.** [think-eternus-heresy] aside. Our page: two players sharing a wave get 108%
  of its souls as a team (`macro.md`); the gain from soloing comes from the freed player's boxes.
- **"300 souls" for an enemy Sinner's** (if that is what [dew-macro] meant): our page 155 + 1.5%/min.
- **Teleporting to gank in lane phase** ([lane-guide-paz]): our page says teleporters open at 8:00.

## Bare recommendations (no reason given)

- Spirit Shielding is a very good early survivability item. [ashires-macro]
- Buy Golden Goose Egg early when you plan to farm. [farm-danscara]
- Learn the heal-snack and box routes from other creators' route videos. [lane-guide-paz], [think-eternus-heresy]
- Use wall jumps to reposition without spending stamina. [think-eternus-heresy]
- Play a good scaling hero and out-farm the lobby to win low-rank games. [farm-danscara]
- Review your own VODs for macro mistakes. [farm-danscara]
- "Solo heal": when a teammate offers it, walk left, not right, so both stay in range for the souls. [ashires-macro]
  (unclear what "solo heal" refers to)
- Against a fed Haze, just buy Metal Skin and move on. [reddit-macro-not-counters c:19trfyrexecio]
- Practice lanes with a team (lane drills). [lane-guide-paz]

## Gaps

- No source gives camp sizes, the number of camps, or heal-snack numbers we can check; our pages lack them too.
- "Blue Walker is the most important" ([think-eternus-heresy]) has a reason (backdoor threat) but no map fact we hold
  that sets blue apart.
- Paz's later "macro guide from 8 minutes on" was not out at fetch time.

---

# v2b additions: Deadlock Bible written guides (2026-11-30)

Appended 2026-12-12. Five short written guides from deadlockbible.com: [bible-laning], [bible-souls],
[bible-objectives], [bible-teamfights], [bible-waves]. All are by an unnamed "editorial team", dated 2026-11-30 (after
the 2026-11-26 patch), rank not stated, and aimed at beginners to intermediates. They are short and general, so most
entries restate ideas already above; each entry says which existing entry it agrees or disagrees with. The entries
above this section are unchanged.

## Concepts (additions)

- **Guardian**: the first tower in each lane; **Walker** the second; then a pair of **Base Guardians**, then two
  **Shrines**, then the **Patron** (the base core).
- **Holding a wave**: only last-hitting, never damaging the wave otherwise, so the meeting point drifts toward your
  Guardian. Different from a **freeze** above (letting the enemy wave kill yours while the enemy is away).
- **Crash**: let your wave walk into the enemy Guardian (same meaning as above).
- **Haunted / unsecured souls**: souls from camps, crates and Sinner's Sacrifice that you lose on death until they
  secure; shown as a separate number on the HUD (per [bible-souls]).
- **Investment bonus**: extra stats for souls spent in one item category (see `economy_and_slots.md`).
- **Component**: a cheaper item that a higher-tier item upgrades from.
- **Rejuvenator**: the reward crystal from the Mid-Boss.

## Laning (Bible)

### Secure your orbs and deny theirs; a deny can beat a poke
- **Claim**: Shoot the orb above each trooper you last-hit; shoot the orb of your own trooper killed by the enemy hero
  to deny it. Track which orbs the enemy is aiming at and contest them.
- **Reason**: Every deny is souls the enemy does not get; a clean deny is often worth more than chip damage.
- **Applies when / does not apply when**: Always in lane. Agrees with "Waves: 4 troopers, secure every orb" above.
- **Checkable facts**:
  - half the bounty flies up as an orb that can be secured or denied: matches (`macro.md`, instant gold ratio 0.5).
  - the denier gets the full orb: matches (`citadel_deny_denier_percentage` 1, meaning [inferred]).
  - "your teammate gets a share either way": matches in part (nearby teammates share the bounty, 1.00 / 0.54 / ... by
    count; the ground half goes to the own team) [inferred].
- **Source**: [bible-laning] Deadlock Bible editorial team, 2026-11-30, rank not stated.

### Respect the Guardian; dive only when your wave is ahead
- **Claim**: Early on, trade inside your own Guardian's range and back off outside theirs; never chase a low enemy under
  their Guardian in the first minutes. A tower dive works only when your wave is ahead and walking with you.
- **Reason**: The Guardian out-damages any hero early; troopers next to you take its shots instead of you.
- **Applies when / does not apply when**: First minutes of lane. Agrees with "Use a lane lead to end the lane" above
  (dive only when you can kill fast).
- **Checkable facts**:
  - Guardian damage vs players: in our pages (`PlayerDPS` 116; Guardian resist +50% at 0:00 falling to −50% by 12:00,
    patch text), which supports "strongest early"; a direct comparison with every hero's DPS is not in our pages.
  - Guardians prefer troopers over heroes as targets: not in our pages.
- **Source**: [bible-laning].

### Trade when they step up, and after their escape is spent
- **Claim**: Use your cheapest ability when the enemy steps forward to last-hit, then back off before they answer.
  Commit only after their dash or escape is used. Heavy melee punishes anyone too close; a parry stuns a melee attacker.
  Early regen items (Extra Regen, Healing Rite) make every trade cheaper.
- **Reason**: A trade is good when you deal more than you take; a target busy last-hitting or without an escape cannot
  answer.
- **Applies when / does not apply when**: In lane. Agrees with "Trading: use cover, and trade into cooldown windows"
  and "Force out escape cooldowns, then punish" above.
- **Checkable facts**:
  - parry stuns the attacker: matches [inferred] (`effects.md`, `CitadelParriedStun`).
  - Extra Regen: Vitality T1, 800, Health Regen 2.5 (+1.5 out of combat): matches as an early regen item (`out/items.md`).
  - Healing Rite: Vitality T1, 800, 300 HP regen over 20 s, dispelled by enemy damage, 70 s cooldown: matches; note it
    breaks when you take hero damage, so it heals between trades, not during them.
- **Source**: [bible-laning].

### Farm camps and breakables after the shove, never instead of it
- **Claim**: Crates, statues and the camps between lanes are free souls when your wave is safe. Take them after you
  shove the wave.
- **Reason**: Leaving a live wave costs its souls (see the "Crash before you leave" entry below).
- **Applies when / does not apply when**: Agrees with "Shove the wave, then do something" above.
- **Checkable facts**: crates drop 18 + 2/min with a 60% chance, first spawn 3:00; tier-1 camps 43 souls from 2:00:
  in our pages (`macro.md`), not quoted by the source.
- **Source**: [bible-laning].

### When to leave lane
- **Claim**: Leave when your wave has crashed into their Guardian, when a teammate is about to die and you can arrive
  in time, or when an objective is about to spawn. Stay if you would arrive after the fight, or if leaving hands a full
  wave to your undefended Guardian.
- **Reason**: A rotation pays only if it changes the fight; a lost wave and Guardian HP are the price of leaving.
- **Applies when / does not apply when**: Lane phase. Agrees with "Leave a lone side lane when a fight starts elsewhere"
  and "Losing the lane: buy time, never die for a lost Guardian" above.
- **Checkable facts**: Urn warning 30 s; rift world effect 60 s and announcement 20 s before spawn: in our pages
  (`macro.md`), the timing cues for "about to spawn".
- **Source**: [bible-laning].

## Souls and the shop (Bible)

### Spending in one category pays an investment bonus
- **Claim**: Souls spent on Weapon items add weapon damage, on Vitality items health, on Spirit items spirit power.
- **Reason**: The game rewards committing to a category, on top of the items' own stats.
- **Applies when / does not apply when**: Always. Gives no numbers; the big step is at 4,800 (see the 4.8K entries in
  `itemization.md` and the hero pages).
- **Checkable facts**: investment bonus per category: matches (`economy_and_slots.md`: e.g. 4,800 spent gives
  Weapon 46 / Vitality 38 / Spirit 38; units [inferred]: % weapon damage, % base HP, flat spirit power).
- **Source**: [bible-souls] Deadlock Bible editorial team, 2026-11-30, rank not stated.

### Tier I wins lanes, Tier III is the mid-game spike, Tier IV comes late
- **Claim**: Tier I items are the best value per soul and decide most lanes; Tier III is the mid-game power spike;
  Tier IV usually comes after about 20 minutes.
- **Reason**: (value per soul) stated, not shown.
- **Applies when / does not apply when**: General. Agrees with "Reset when HP and gold line up" above (3,200 as the
  threshold worth resetting for).
- **Checkable facts**:
  - costs 800 / 1,600 / 3,200 / 6,400: matches (`economy_and_slots.md`).
  - "best value per soul": not in our pages (no per-soul value is computed).
  - "Tier IV after ~20 min": not in our pages.
- **Source**: [bible-souls].

### Buy the component first
- **Claim**: When an expensive item upgrades a cheaper one, buy the cheaper component first.
- **Reason**: You get part of the stats now instead of saving for one big purchase.
- **Applies when / does not apply when**: General.
- **Checkable facts**: upgrades consume the component and you pay the difference: matches [inferred]
  (`economy_and_slots.md`); upgrade paths listed there (e.g. Debuff Reducer → Unstoppable, Grit → Spirit Shielding).
- **Source**: [bible-souls].

### Read pick rate and win rate together (behaviour layer, weigh lightly)
- **Claim**: On a build page, high pick + high win marks a core item; high win + low pick marks a situational counter
  worth learning.
- **Reason**: A rarely bought item with a high win rate may be winning in the specific games where it is right.
- **Applies when / does not apply when**: The site's own stats, all ranks. Does not apply as a rule: a low-pick,
  high-win item can just be selection bias (the Haze page notes Spellslinger at 70% win on 1.3% pick,
  [heroes/haze.md](heroes/haze.md)). AGENTS.md treats such stats as evidence, not the brain.
- **Checkable facts**: none.
- **Source**: [bible-souls].

### Counter-build by damage type and by threat
- **Claim**: Against heavy healing buy anti-heal: Healbane if you deal spirit damage, Toxic Bullets if you deal gun
  damage. Against repeated crowd control: Debuff Reducer, later Unstoppable. Against burst casters: Spirit Shielding and
  Spirit Resilience. Against gunners: Weapon Shielding and Bullet Resilience.
- **Reason**: Each item answers one kind of threat, and the anti-heal items are triggered by your own damage type.
- **Applies when / does not apply when**: When one threat dominates. Agrees in spirit with `counter_buying.md`; the
  "Counter-buying vs macro" disagreement above still applies (do not let counters delay your own spikes).
- **Checkable facts**:
  - Healbane applies −35% healing through your spirit damage (Vitality T2, 1,600): matches (`out/items.md`).
  - Toxic Bullets applies a bleed and −40% incoming healing through bullets (Weapon T3, 3,200): matches.
  - Debuff Reducer shortens negative effects and upgrades into Unstoppable: matches (Vitality T2; Unstoppable Vitality
    T4, immune to stun, silence, sleep, root, disarm).
  - Spirit Shielding / Weapon Shielding: barrier after heavy spirit / weapon damage (Vitality T2, from Grit): matches.
  - Spirit Resilience 30% spirit resist (+15% below half HP), Bullet Resilience 35% bullet resist (+15% below half
    HP), both Vitality T3: matches.
- **Source**: [bible-souls].

### Haunted souls: secure them or spend them before a risky fight
- **Claim**: Souls from camps, crates and Sinner's are unsecured: they count toward your total and boons at once but are
  lost if you die before they secure. They secure on their own over time (the guide gives 0.5% of the remainder per
  second plus a flat amount starting at 1.6/s). Die holding at least 50 + 5 per minute and they drop as a Soul Bag that
  anyone can take with a heavy melee within three minutes; below that they vanish. The shop spends secured souls first,
  then unsecured; items cannot be lost, so shop after a big farm before a risky fight.
- **Reason**: Turning bag souls into items removes the risk of feeding the enemy.
- **Applies when / does not apply when**: After jungling. Agrees with "Spend souls before you fight, and never take a
  bag into a fight" above, and adds the mechanism.
- **Checkable facts**:
  - securing over time anywhere: matches (`macro.md`, `citadel_secure_souls_only_at_soul_dealer` False).
  - rate "0.5% + 1.6/s": differs in part (file: 0.401% of remaining + 1.28 flat, +0.08/min; patch 2025-12-16 text says
    0.5% + 1.6, then +7% on 2026-11-29; per-second unit [unknown]). The guide repeats the patch-note wording.
  - bag threshold 50 + 5/min (100 at 10:00, 150 at 20:00), heavy melee to claim, 180 s: matches.
  - "either team can claim the bag": not in our pages.
  - shop spends secured souls first: not in our pages.
  - counts toward boons at once: not in our pages.
- **Source**: [bible-souls].

### Take the enemy's bag, and catch junglers on the way back
- **Claim**: After a won fight, heavy-melee the enemy Soul Bag before they walk back for it; take it yourself if you
  need the souls more than your teammate. Catch junglers on their way back from a camp.
- **Reason**: That is when they carry the most unsecured souls.
- **Applies when / does not apply when**: The bag only exists above the threshold (see above).
- **Checkable facts**: bag claimed by heavy melee, lasts 180 s: matches.
- **Source**: [bible-souls].

## Objectives (Bible)

### Start one wave early: shove the neighbouring lanes, arrive together
- **Claim**: Shove the lanes next to an objective, arrive as a group, and start while your troopers are absorbing its
  damage. The team that sets up first usually takes it for free.
- **Reason**: Your wave tanks the structure and the shoved lanes keep enemies busy.
- **Applies when / does not apply when**: Every objective. Agrees with "Before a rift, take blue wave priority" and
  "Base sieges need a wave" above.
- **Checkable facts**: Base Guardians, Shrines and Patron take 65% less player damage and regenerate while no attacking
  troopers are within 40 m (backdoor protection): matches, a second reason to bring the wave (`macro.md`).
- **Source**: [bible-objectives] Deadlock Bible editorial team, 2026-11-30, rank not stated.

### Guardians are easy, Walkers fight back: wave first, then spread out
- **Claim**: A Guardian falls to a pushed wave plus one or two heroes. Walkers are much tougher and fight back: never
  hit one without your wave, kill the enemy wave first, and spread out so its attacks cannot hit everyone.
- **Reason**: The Walker's attacks hit areas; your wave soaks hits and blocks backdoor rules.
- **Applies when / does not apply when**: Mid game.
- **Checkable facts**:
  - Guardian 5,500 HP, 10% bullet resist; Walker 6,000 / 9,000 / 12,000 HP, 35% bullet resist, bullet resist up to
    100% vs attackers 30.5-50.8 m away: matches "much tougher" (`macro.md`).
  - Walker area attacks (stomp 350 + 15% max HP with a 2 s stun; rockets 6 × 200 in 5 m): matches the reason to spread.
  - Walker gains extra resist with more nearby enemies (+0/0/0/20/30/40/50%, i.e. +20% at about 3 up to +50% at 6
    [inferred indexing]): in our pages; this argues against crowding it with
    heroes, which fits the "spread out" advice [inferred].
- **Source**: [bible-objectives].

### Two Walkers down is the mid-game spike; group after the first
- **Claim**: Taking two Walkers is the classic mid-game spike; group up after the first.
- **Reason**: not given beyond "spike".
- **Applies when / does not apply when**: Mid game.
- **Checkable facts**: each Walker pays 3,675 souls (40% to nearby heroes, 60% shared) and unlocks a flex slot:
  matches (`macro.md`, `economy_and_slots.md`); supports the spike, not quoted by the source.
- **Source**: [bible-objectives].

### Take one Shrine, reset, come back for the second
- **Claim**: Both Shrines must fall before the Patron can be damaged. Teams often win by taking one Shrine, resetting,
  and returning at full health for the second rather than forcing both at once.
- **Reason**: A full-health return beats a drawn-out siege on low health.
- **Applies when / does not apply when**: Late game sieges.
- **Checkable facts**:
  - two Shrines, then the Patron; Shrines invulnerable until a pair of Base Guardians falls: matches (`macro.md`).
  - Shrine 5,000 HP first, 10,000 second; a Shrine kill turns that lane's troopers into super troopers: in our pages;
    supports resetting (the second is twice as hard, and the first already strengthens your waves).
- **Source**: [bible-objectives].

### Mid-Boss after a won fight or when enemies are seen far away
- **Claim**: Take the Mid-Boss after a won fight or when enemies show far away; starting it with the enemy alive and
  near invites a fight on their terms. The guide says the Rejuvenator gives faster respawns and stronger troopers.
- **Reason**: The boss takes time and the enemy can contest it.
- **Applies when / does not apply when**: Agrees with "Mid boss: start early to waste time; count bodies first" above
  (AVG also starts early when teammates respawn soon, which this guide does not cover).
- **Checkable facts**:
  - mid boss HP 12,500 + 250/min with a damage shield: in our pages (supports "takes time").
  - Rejuvenator "faster respawns and stronger troopers": differs (guide: respawn and trooper buff; our page: the crystal
    gives up to 3 Rejuvenation credits, each an instant revive in place, team buff 180 s; respawn and trooper
    multipliers are legacy fields superseded on 2025-07-29 [inferred], `macro.md`).
- **Source**: [bible-objectives].

### Escort the Urn runner
- **Claim**: The Soul Urn pays its runner plus any teammate who grabs the orbs at the drop-off, so the carrier is the
  target; escort them.
- **Reason**: Killing or stunning the runner drops the urn.
- **Applies when / does not apply when**: Every urn. Agrees with "Soul Urn: play for it every time" above.
- **Checkable facts**: reward 250 + 70/min released as orbs an ally can share; runner +35%; dropped by melee, stun or
  death: matches (`macro.md`).
- **Source**: [bible-objectives].

### The Unstable Rift matters more the longer the game goes
- **Claim**: The Rift is the newer comeback objective; its resistance bonus now scales with game time.
- **Reason**: (implied) a bigger bonus later makes it worth more late.
- **Applies when / does not apply when**: Not stated.
- **Checkable facts**: resistance bonus scaling with game time: not in our pages, and likely differs: our page says
  the rift's trailing resist was removed on 2026-11-30, the same date as this guide (`macro.md`). Rift troopers get
  +100/120/140/160% HP and damage per event: in our pages (that part does grow over the game).
- **Source**: [bible-objectives].

## Teamfights (Bible)

### Three questions before a fight
- **Claim**: Before fighting ask: are their key ultimates up (fight after they are used)? Do we have more souls in the
  fight? Is there an objective on the other side?
- **Reason**: The guide calls soul lead "the best predictor" of a win; a fight with nothing to take is wasted.
- **Applies when / does not apply when**: Every fight. Agrees with "Rift fights: count ultimates" and "Mid boss: count
  bodies first" on ultimates. **Disagrees** with "Strength is power spikes, not soul count" (AVG): AVG says a poorer
  team with ultimates up can beat a richer one; this guide puts souls first.
- **Checkable facts**: none (win-prediction claims are not in our pages).
- **Source**: [bible-teamfights] Deadlock Bible editorial team, 2026-11-30, rank not stated.

### Focus fire the closest high-damage hero
- **Claim**: Six players shooting one target wins; spreading damage loses. Focus the closest high-damage enemy you can
  reach, and switch to anyone your initiator stuns.
- **Reason**: Removing one damage source quickly shortens the fight in your favour.
- **Applies when / does not apply when**: Teamfights. Compare "Kill the backline, not the hero who already used their
  ultimate" above (Heresy): both say to hit threats, but Heresy points past the frontline to the backline, while this
  guide stresses the closest reachable target.
- **Checkable facts**: none.
- **Source**: [bible-teamfights].

### After a won fight: spend, then push an objective
- **Claim**: Spend souls immediately, then push; a won fight that does not end in a Walker, Shrine or Mid-Boss is
  wasted.
- **Reason**: The fight's value is the objective it opens while enemies are dead.
- **Applies when / does not apply when**: After a won fight. Agrees with "Spend souls before you fight" above. Partly
  disagrees with "After taking the mid boss, farm the map before pushing" (Apollo, Heresy), which delays the base push
  to farm the map first.
- **Checkable facts**: respawn ~38 s at 20:00, ~70 s at 30:00 (`macro.md`): in our pages, the window a won fight buys.
- **Source**: [bible-teamfights].

## Wave management (Bible)

### Where the waves meet decides who is safe; shove before you leave
- **Claim**: The closer the wave fight is to your Guardian, the safer you are and the further the enemy walks. Shove
  (kill their wave fast) before every shop trip, rotation or objective; ability wave-clear is fastest, so spend it only
  when you plan to leave.
- **Reason**: A shoved wave makes the enemy stay and defend, buying you time for a camp, crates or a rotation.
- **Applies when / does not apply when**: Always. Agrees with "Shove the wave, then do something" above.
- **Checkable facts**: waves every 30 s (25 s from 20:00, 20 s from 35:00): in our pages, not quoted.
- **Source**: [bible-waves] Deadlock Bible editorial team, 2026-11-30, rank not stated.

### Hold the wave when behind, low or waiting for a gank
- **Claim**: Last-hit only and do not damage the wave otherwise, so it drifts toward your Guardian. Hold when you are
  behind, low, or waiting for a gank, and keep last-hitting or the wave pushes in and you lose its souls.
- **Reason**: A wave near your Guardian protects you from dives and pulls the enemy into gank range.
- **Applies when / does not apply when**: Behind or waiting for help. A different tool from "Freeze the wave when the
  enemy is off boxing" above (that one denies an absent enemy).
- **Checkable facts**: Guardian `PlayerDPS` 116 (dive protection): in our pages. Whether a held wave drifts as described:
  not in our pages.
- **Source**: [bible-waves].

### Crash the wave before you leave
- **Claim**: Never leave a big wave pushing toward your Guardian; crash it into theirs first.
- **Reason**: Leaving late costs a few souls; an unanswered push costs more souls plus Guardian health.
- **Applies when / does not apply when**: Every rotation. Agrees with "Shove the wave, then do something" above.
- **Checkable facts**:
  - troopers that die to an objective pay 0 souls: matches (`macro.md`), so an unanswered wave is lost income.
  - trooper damage to a Guardian 14.4 → 54 DPS over 0-10 min: matches "costs Guardian health" (`macro.md`).
- **Source**: [bible-waves].

### Late game: catch the safe side waves
- **Claim**: After teams group, someone should still catch side waves: it keeps soul income up and forces enemies to
  answer. Catch waves near your side; skip ones that pull you deep with no sight of the enemy.
- **Reason**: Income plus pressure, without walking into a pick.
- **Applies when / does not apply when**: Late game. Agrees with "Late game, the waves come first" and "Do not push past
  where your Walker would be" above.
- **Checkable facts**: troopers pay 100 + 2/min each (160 at 30:00) and waves come every 20-25 s late: in our pages.
- **Source**: [bible-waves].

## Where sources disagree (v2b)

- **Souls or spikes decide fights.** [bible-teamfights]: soul lead is the best predictor. [fight-or-farm-avg]: judge by
  spikes (ultimates, items), not net worth.
- **After a won fight: push now or farm first.** [bible-teamfights]: push an objective immediately. [apollo-macro],
  [think-eternus-heresy]: after the mid boss, farm the map before pushing the base (the Rejuvenator buff lasts 180 s).
- **Focus target.** [bible-teamfights]: the closest high-damage hero. [think-eternus-heresy]: past the tank to the
  backline.

## Disagrees with the game files (v2b)

- **Rejuvenator effect.** [bible-objectives]: faster respawns and stronger troopers. Our page: up to 3 instant-revive
  credits and a 180 s team buff; respawn and trooper multipliers are legacy fields (`macro.md`).
- **Rift resistance scaling with time.** [bible-objectives] (2026-11-30). Our page: the rift's trailing resist was
  removed on 2026-11-30 (`macro.md`). Same date; the guide may describe the state just before that change.
- **Soul securing rate.** [bible-souls]: 0.5% + 1.6/s. Our file: 0.401% + 1.28 (+0.08/min); the guide matches the
  2025-12-16 patch wording, not the current file values.

## Bare recommendations (v2b)

- Budget at least one active item for most heroes. [bible-souls]
- Fight roles: initiators/brawlers start and soak, carries/marksmen deal damage from safety, mystics/assassins look for
  picks or a fight-winning ultimate, supports keep the frontline alive and peel divers. [bible-teamfights]

## Gaps (v2b)

- The Bible guides give almost no numbers; their value here is agreement with the video sources, not new facts.
- "Shop spends secured souls first", "either team can take a Soul Bag", and "Guardians prefer troopers" are claimed but
  not in our pages.
