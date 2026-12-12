# Victor playbook (opinion layer)

What one high-rank Victor one-trick says about playing and itemizing Victor, with his reasons. This is **opinion**,
not fact: the facts (ability numbers, item stats, map timers) live in `ontology/heroes/victor.md`, `out/items.md` and
`ontology/mechanics/*.md`, and every number below was checked against those pages (see "Checkable facts" in each
entry). Read each entry as "a strong player thinks X because Y, under conditions Z". One source fed this page:
`[victor-fivek]`, a gameplay commentary from before the 2026-11-26 patch, so timers and comeback rules may have moved.

## Concepts

- **Poke / trade**: dealing damage to a laning opponent at low risk (poke), or exchanging damage with them (trade).
  A good trade costs you less health than it costs them.
- **Secure / deny**: shooting the soul orb a dying trooper releases. Securing it gives you the orb; denying an enemy
  trooper's orb takes it away from the enemy laner.
- **Freeze (the wave)**: keep the trooper wave near your side by not pushing it, so you can deny and stay safe.
- **Crash (a wave)**: a wave arriving at a tower or guardian. "Wait for the wave to crash" = let your troopers hit the
  enemy guardian while you do something else.
- **Rotate / gank**: leave your lane to help elsewhere (rotate); arrive in a lane to kill a laner with numbers (gank).
- **Collapse**: several enemies converging on one exposed player.
- **Pressure**: a pushed wave or a threat that forces the enemy to answer it, which frees you to act elsewhere.
- **Centers / doubles**: the Sinner's Sacrifice vaults (melee-only neutral camps that also grant permanent stat
  buffs). "Doubles" is a spot where two vaults sit together (inferred from "eight stats", 2 x 4 buffs).
- **Buffs**: the timed bridge powerups (heavy melee to claim, temporary stats).
- **Timers / objectives**: Soul Urn, Unstable Rift, Mid Boss (drops the Rejuvenator). They pull both teams into
  fights at known times.
- **Comeback**: bonuses the trailing team gets. The source means resists at the Rift (see "Disagrees with the game
  files").
- **Power spike**: the moment a purchase makes you much stronger, a good time to fight.
- **Resilience items**: defensive Vitality items (Bullet Resilience, Spirit Resilience, etc.).
- **Bubble**: the source's word for staying in one lane, farming it and its jungle, instead of joining every fight.

## Laning

### Use Pain Battery every time it is charged
- **Claim**: Pain Battery is Victor's main lane poke. Fire it as soon as it is full; do not hold it.
- **Reason**: Battery charges from damage Victor takes. If it is already full, further damage charges nothing, so a
  held battery wastes charge. Firing it right away restarts the charging and gets the most casts per wave.
- **Applies when**: laning, battery full. **Does not apply when**: not stated.
- **Checkable facts**: Battery charges from damage taken: matches (`ontology/heroes/victor.md`, Pain Battery text,
  "Taking any damage passively charges up your Pain Battery"). Cooldown 2 s once fired: matches (card cooldown 2 s).
- **Source**: `[victor-fivek: laning]` FiveKWatts, 2026-09-22, says he was Eternus 2 before the rank reset ("a tournest
  2" in the captions) and Phantom 3 at recording, 70% win rate on Victor; pre-patch.

### Spend health to charge the battery
- **Claim**: Treat your health as a resource. Take some damage on purpose (trade, stand forward) so battery charges,
  and if you are near full health between waves, cast Jumpstart just to charge it.
- **Reason**: Battery charges only on damage taken; Jumpstart deals damage to Victor, so it charges the battery, and
  its regen buff gives the health back. Sitting at full health behind cover with ~1,000 HP wastes that health.
- **Applies when**: near max health and battery not full; your lane partner is willing to fight forward.
  **Does not apply when**: health is low or the enemy has burst that can kill you (he backs off when Pocket could
  join an Infernus engage); too much self-damage "just ends up feeding".
- **Checkable facts**: Jumpstart damages Victor (15% current health) then gives regen and move speed: matches
  (`victor.md`, Jumpstart: Current Health 15%, Total HP Regen 100, Move Speed 3 m, duration 4.5 s). About 1,000 HP in
  lane: matches (victor.md: 1,012 max health at 3,200 souls). Jumpstart cooldown 30 s: in our pages (the source gives
  no number).
- **Source**: `[victor-fivek: laning]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Focus battery on one opponent, the low-sustain one
- **Claim**: Put every battery on the same enemy laner, preferably the one with the least sustain or the weakest
  spirit defence, rather than splitting it.
- **Reason**: Concentrated damage gets a laner low enough to kill or force back; split damage gets healed off. Pocket
  was the preferred target because Pocket has negative spirit resist and battery is spirit damage.
- **Applies when**: laning against two heroes. **Does not apply when**: the low one is out of reach (he switches to
  Infernus when Infernus stays on top of him).
- **Checkable facts**: Battery deals spirit damage, once per target: matches (victor.md text). Pocket has negative
  spirit resist: matches (`ontology/heroes/pocket.md`, base spirit resist -15%).
- **Source**: `[victor-fivek: laning]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### First item: Extra Regen over a spirit item
- **Claim**: He bought regen before spirit power in lane.
- **Reason**: Regen lets him keep trading from his health pool (the health-as-resource plan above) without leaving
  lane.
- **Applies when**: the health-trading lane plan. **Does not apply when**: not stated.
- **Checkable facts**: Extra Regen is Vitality T1 800, Health Regen 2.5, Out of Combat Regen 1.5: in our pages
  (`out/items.md`); the source gives no number.
- **Source**: `[victor-fivek: laning]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Back off so a gank can land
- **Claim**: When a teammate says they are coming to gank, ease off the lane pressure so the enemy laners walk out
  from under their guardian, then all jump the weakest one.
- **Reason**: If you keep pushing them, they sit under the guardian and the gank is riskier; giving ground lets the
  ganker catch them in the open.
- **Applies when**: a gank is announced. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: `[victor-fivek: laning]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Do not waste the ultimate on a reset
- **Claim**: When low, walk back to reset instead of fighting until Shocking Reanimation triggers; after 6:00 use the
  zipline boost to get back quickly.
- **Reason**: Reanimate is what lets you guarantee objectives such as guardians and the coming fights, so spending it
  just because it is there costs more than the walk.
- **Applies when**: the death is avoidable. **Does not apply when**: an objective is on the line.
- **Checkable facts**: Zipline boost usable from 6:00: matches (`macro.md`, boost cooldown 360 s, starts on
  cooldown). Reanimate cooldown 240 s: in our pages (victor.md; 2nd longest ultimate of 45), which supports the
  claim, though the source does not quote it.
- **Source**: `[victor-fivek: laning]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

## Mid game: farming and resources

### Steal the enemy jungle, especially the Sinner's vaults
- **Claim**: When you have lane pressure, farm the enemy's camps rather than your own, and take Sinner's Sacrifice
  ("centers", "doubles") whenever you can. Victor in particular loves them.
- **Reason**: Taking enemy camps both gives you souls and removes them from the enemy, a double swing. The vaults
  also give permanent stat buffs, and Victor scales well with the stats they give (health, cooldown, spirit). Taking a
  vault early also makes it respawn sooner. If two vaults were taken at the same time, they respawn together, so you
  can plan a loop.
- **Applies when**: your wave is pushed into the enemy side (an enemy who contests leaves their own walker exposed).
  **Does not apply when**: an enemy shows up on another lane and threatens a guardian; he left the doubles to defend
  green when Ivy appeared.
- **Checkable facts**: Sinner's Sacrifice gives 4 permanent buffs: matches (`macro.md`, "grants 4 permanent buffs on
  success", so two vaults = 8, the source's "eight stats"). "Doubles are 800 souls at this time" (mid game): differs
  (source ~800; our pages: 155 base each, +1.5%/min, so about 380 for two at 15:00, `macro.md` neutral table). Vault
  respawn 300 s: in our pages.
- **Source**: `[victor-fivek: mid game]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Mid game Victor: farm every wave and live by the timers
- **Claim**: After laning, Victor's job is to catch every wave, farm camps between waves, and show up for the timed
  objectives (buffs, urn, rift, mid boss). Between them, stay in your lane's "bubble".
- **Reason**: Victor is a teamfight hero (big area aura and area stun on revive), and objectives are where teamfights
  happen. Away from them, farming is the most efficient use of time.
- **Applies when**: after laning. **Does not apply when**: a fight is about to start; then do not over-push.
- **Checkable facts**: Aura radius 8 m and reanimate stun radius 18 m, 1.5 s: in our pages (victor.md), consistent
  with "area" teamfight power; the source gives no numbers.
- **Source**: `[victor-fivek: mid game]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Watch for flankers when one enemy pressures you
- **Claim**: If an enemy hero is pushing up on you confidently and an invisible or assassin hero has gone missing from
  the map, expect a gank. Without reanimate up, do not take the 1v2.
- **Reason**: The visible enemy is aggressive because they know help is coming. Victor without his ultimate cannot win
  two against one.
- **Applies when**: the enemy has gankers / invisible heroes (here Drifter). **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: `[victor-fivek: mid game]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Check the enemy's sustain before chasing
- **Claim**: His mistake: he chased a low Infernus away from the vaults; Infernus healed back up and kited him into a
  Drifter. He should have finished the vaults and left.
- **Reason**: Infernus heals from his abilities, so "almost dead" is not dead. A guaranteed resource beats an
  unlikely kill.
- **Applies when**: the target has self-healing. **Does not apply when**: not stated.
- **Checkable facts**: Infernus Napalm T2 gives lifesteal: matches (`ontology/heroes/infernus.md`, "+20% Lifesteal").
  Combustion healing: not in our pages.
- **Source**: `[victor-fivek: mid game]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

## Objectives and fights

### The first Rift is optional, the second is not
- **Claim**: Do not die for the first Rift; if it spawns far away or you would contest alone or 2v3, give it up (even
  the guardian) and keep farming. Plan your farm so you are there for the second Rift, with reanimate ready.
- **Reason**: Dying at the first Rift can cost a walker and throw a lead, and its value does not justify that. Fights
  at the second Rift are decisive, and without reanimate Victor's teamfight impact is small.
- **Applies when**: at that patch's Rift balance (he says so). **Does not apply when**: your team is all there.
- **Checkable facts**: Rift spawns 12:00 ± 60 s, then every 420 s, random lane: in our pages (`macro.md`).
  Reward 1,260 + 222/min (about 3,924 at 12:00, 5,478 at 19:00): in our pages; the source gives no number.
- **Source**: `[victor-fivek: rift]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Against a team with comeback, let them capture the Rift and fight after
- **Claim**: When the enemy is behind and has comeback, give up the Rift capture unless you can stomp them, and fight
  them as they leave instead.
- **Reason**: The trailing team gets bullet and spirit resist at the Rift, so fighting inside it is harder than
  fighting them afterwards. The enemy correctly captured and left.
- **Applies when**: you are ahead. **Does not apply when**: you can clearly win the fight anyway.
- **Checkable facts**: Trailing team gets resists at the Rift: differs (source: yes; our pages: "Trailing resist
  removed" [text] 2026-11-30, `macro.md` Rift table). Capture is faster for the favoured (trailing) team (6 s vs 12 s vs
  18 s): in our pages.
- **Source**: `[victor-fivek: rift]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Save reanimate for fights; spend it on a solo walker only when no fight is coming
- **Claim**: Hold reanimate for Rift, urn contests and Mid Boss. But if you have a power spike (Escalating Exposure,
  Infuser) and only one enemy defends, you can use reanimate to take a walker, as long as a Rift is not about to
  spawn.
- **Reason**: Reanimate creates huge space the enemy cannot ignore. A solo walker is worth a lot of souls, but not
  the next big fight.
- **Applies when**: a power spike and a lone defender. **Does not apply when**: a Rift / Mid Boss fight is near.
- **Checkable facts**: Walker solo kill pays about 1,837 to the solo player: in our pages (`macro.md`), supports
  "worth a lot". Reanimate stun 1.5 s, radius 18 m: in our pages.
- **Source**: `[victor-fivek: mid game]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Mid Boss contest: aura + Infuser, stay on top of them
- **Claim**: When the enemy starts Mid Boss, arrive timed with a teammate, turn on Aura and Infuser together, and stay
  on top of the enemies. Victor and Yamato are strong Mid Boss contesters.
- **Reason**: Infuser's spirit lifesteal on top of aura and battery damage lets Victor out-heal the fight if he stays
  close; reanimate gives a big area stun. They lost the boss but killed four, which was worth more, since the boss is
  then gone for a while.
- **Applies when**: you have Infuser and reanimate. **Does not apply when**: not stated.
- **Checkable facts**: Infuser active: 75% spirit lifesteal + 30 spirit power for 7 s, cooldown 30 s: matches the
  lifesteal claim (`out/items.md`, Infuser). Battery T3 heals 15% missing health on hero hit: in our pages.
- **Source**: `[victor-fivek: mid boss]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Play greedily while Mid Boss is down
- **Claim**: Right after Mid Boss is taken (by anyone), play aggressively around the map: take enemy vaults and camps,
  chase.
- **Reason**: With no urn, Rift or boss up, a death costs only time, not an objective.
- **Applies when**: no major objective due. **Does not apply when**: one is about to spawn.
- **Checkable facts**: "Mid Boss off the map for 3-4 minutes": differs (source 3-4 min; our pages: respawn 420 s, then
  -60 s per kill, min 300 s, i.e. 7 / 6 / 5 min, `macro.md`).
- **Source**: `[victor-fivek: mid boss]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Look for a pick right before Mid Boss
- **Claim**: When Mid Boss is about to spawn, hunt for a pick first, then take the boss.
- **Reason**: A team down one player cannot contest.
- **Applies when**: Mid Boss soon. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: `[victor-fivek: late game]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### The last walker is not worth forcing for Victor
- **Claim**: Do not force a fight for the last enemy walker; farm instead.
- **Reason**: Its main extra value is a slot, which matters little if players do not need it.
- **Applies when**: nobody needs the slot. **Does not apply when**: a solo kill is easy (other heroes like it).
- **Checkable facts**: The third flex slot unlocks when all enemy walkers die: matches (`economy_and_slots.md`).
- **Source**: `[victor-fivek: late game]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

## Items

### Victor likes tier 4 items; Infuser before Escalating Exposure
- **Claim**: Spirit Victor builds are greedy: they save for several T4s (Infuser, Escalating Exposure, Refresher,
  Ethereal Shift). Gun Victor goes Spiritual Overflow and Mercurial Magnum. He prefers Infuser over Escalating Exposure
  first.
- **Reason**: Victor gets more out of T4s than most heroes. Infuser first because it adds survivability (lifesteal,
  health, spirit resist), not only damage; Escalating Exposure is a "huge damage spike".
- **Applies when**: the game state allows saving (lead, no urgent need). **Does not apply when**: saving gets you
  punished; buy what you need to stay in the game.
- **Checkable facts**: Infuser, Escalating Exposure, Refresher, Ethereal Shift, Spiritual Overflow, Mercurial Magnum
  are T4 (6,400): matches (`out/items.md`). Infuser innate +100 health, 10% spirit resist, 15% spirit lifesteal:
  matches the survivability reason. Escalating Exposure: 4.5% spirit amp per stack, 12 stacks: in our pages. "Mark
  mag" = Mercurial Magnum is a guess from the captions.
- **Source**: `[victor-fivek: build]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Be flexible after about 15 minutes
- **Claim**: Keep core items, but from about 15 minutes buy what the next fight needs: resilience items, Warp Stone
  (engage or escape), cooldown for the ultimate, Refresher, Unstoppable for a Mid Boss contest, Dispel Magic if anti-heal
  (Decay, Infernus afterburn) is being put on you.
- **Reason**: The Rift and Mid Boss fights decide the game; an item that keeps you alive or lets you stick to a target
  there beats the next greedy T4. With Warp Stone earlier, he says he would have caught Infernus / Pocket or escaped.
- **Applies when**: 15+ minutes, a specific threat. **Does not apply when**: Infernus never pressured him after lane
  (so no Dispel needed).
- **Checkable facts**: Warp Stone: teleport 11 m, +30% bullet resist for 6 s, cooldown 16 s: in our pages (matches
  "engage or escape"). Dispel Magic purges non-ultimate negative effects: matches (`removal_and_immunity.md`). Whether
  Dispel removes anti-heal: not settled in our pages (`healing_and_antiheal.md` open question 5).
- **Source**: `[victor-fivek: build]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Late game: Refresher or Ethereal Shift instead of Warp Stone
- **Claim**: When the game is secured, he would replace Warp Stone with Refresher or Ethereal Shift.
- **Reason**: Implied: Refresher gives a second round of abilities (a second reanimate is the implied value); not
  spelled out.
- **Applies when**: late, ahead. **Does not apply when**: not stated.
- **Checkable facts**: Refresher resets all ability cooldowns, cooldown 300 s: in our pages.
- **Source**: `[victor-fivek: late game]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

### Slowing Hex against slippery heroes
- **Claim**: Without Slowing Hex on his team, Pocket was too slippery to catch.
- **Reason**: Pocket weaves in and out; a slow that also silences movement items holds him.
- **Applies when**: mobile enemies. **Does not apply when**: not stated.
- **Checkable facts**: Slowing Hex slows, cuts dash distance and silences movement items and abilities: matches
  (`out/items.md`).
- **Source**: `[victor-fivek: late game]` FiveKWatts, 2026-09-22, Eternus 2 / Phantom 3 (self-reported), pre-patch.

## General lessons (macro, not Victor-specific)

These come from the same Victor video but apply to any hero.

### Weave camps into laning
- **Claim**: Even in the laning phase, take a nearby camp while your wave crashes and your partner is away.
- **Reason**: Idle time is lost souls.
- **Applies when**: not applying pressure. **Does not apply when**: not stated.
- **Checkable facts**: none. **Source**: `[victor-fivek: laning]` (as above), pre-patch.

### Leave the wave to the partner who needs it
- **Claim**: When the partner is away (buying, taking boxes), deny rather than push, so they do not lose their
  share; at the buff timer (around 4:30-5:00) one laner takes the buff while the other covers the lane.
- **Reason**: Keeps both laners' souls up.
- **Checkable facts**: Bridge powerups first spawn 5:00, then every 300 s: matches roughly ("third 4:30 wave").
  `macro.md`.
- **Applies when**: two-player lane. **Does not apply when**: not stated.
- **Source**: `[victor-fivek: laning]` (as above), pre-patch.

### Do not walk over to a fight that is already won
- **Claim**: Ask whether you are needed; if a teammate is winning a fight, take more enemy farm instead of joining.
- **Reason**: Your time is worth more on resources than on a won fight.
- **Applies when**: the fight is decided. **Does not apply when**: not stated.
- **Checkable facts**: none. **Source**: `[victor-fivek: late game]` (as above), pre-patch.

## Where sources disagree

Only one source on this page. Cross-hero: Deathy (`[calico-deathy]`, Calico page) skips golden statues as not worth a
detour, while this source values the Sinner's vaults' permanent buffs highly. These are different objects (vaults vs
statues), so not a true conflict.

## Disagrees with the game files

- Rift comeback resists: source says the trailing team gets bullet and spirit resist at the Rift; `macro.md` says
  "Trailing resist removed" (patch text 2026-11-30). The source is pre-patch.
- Mid Boss downtime: source 3-4 minutes; `macro.md` respawn 7 / 6 / 5 min (420 s, -60 s per kill, min 300 s).
- Value of a pair of Sinner's vaults: source "800 souls" in the mid game; `macro.md` 155 base each +1.5%/min (about
  380 for two at 15:00). The permanent-buff count (4 each, 8 total) matches.

## Bare recommendations (no reason given)

- Gun Victor is very strong. `[victor-fivek: build]`
- Buy Warp Stone in most games. `[victor-fivek: build]`
- After laning, use the zipline speed boost to rotate only when needed; he held it conservatively. `[victor-fivek: rift]`
