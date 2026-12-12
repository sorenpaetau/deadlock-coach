# Calico playbook (opinion layer)

What two Eternus-level Calico players say about playing and itemizing Calico, with their reasons. This is
**opinion**, not fact: the facts live in `ontology/heroes/calico.md`, `out/items.md` and `ontology/mechanics/*.md`,
and every number below was checked against them ("Checkable facts" in each entry). Read each entry as "a strong
player thinks X because Y, under conditions Z". Sources: `[calico-deathy]` (Deathy narrating his own Eternus game)
and `[roaming-natan]` (Natan coaching a lower-ranked Calico). Both are from before the 2026-11-26 patch. Natan's video
is also a general lesson on roaming heroes; the parts that are not Calico-specific sit in "Roaming (general, from a
Calico coaching)" near the end.

## Concepts

- **Trade**: exchanging damage with a laning opponent. A "positive trade" costs you less health than it costs them.
- **Wave priority**: your wave is pushed toward the enemy, so the enemy must deal with it and you are free to move
  (contest a camp, take a buff).
- **Deny**: shooting an enemy trooper's soul orb so the enemy laner does not get it.
- **Dive**: chasing an enemy under their own tower/guardian to kill them.
- **Limit test**: a deliberately risky play to learn how far you can push.
- **Snowball / win-more**: turning a lead into a bigger lead. A "win-more" item only pays off if you are already
  winning.
- **Spike (power spike)**: a purchase that makes you suddenly stronger. The **2 AP spike** is the second point put into
  an ability; the **purple spike** here is the 4,800-soul Spirit investment step plus the spirit items bought with it.
- **Gank / roam**: leaving your lane to kill an enemy in another lane or in their jungle. A **roaming hero** spends most
  of the mid game doing this.
- **Flank**: approaching from behind or the side, out of the target's view.
- **Solo / duo kill**: a kill shared by only one or two players. Fewer participants means more souls each.
- **Bag (soul bag)**: unsecured souls a player drops on death; picked up with a heavy melee.
- **Pressure**: forcing the enemy to respond to you (a pushed wave, a threat on their carry), which frees your team.
- **Split (4-2, 5-1)**: dividing the team across lanes to push several objectives at once.
- **Rejuv (Rejuvenator)**: the Mid Boss drop: up to three instant-revive credits for the team for 180 s.
- **Shrines / base guardians / backdoor protection**: the base objectives behind the walkers; backdoor protection
  (the source's term) is reduced damage to base objectives when no friendly troopers are near.
- **Centers / sinners**: the Sinner's Sacrifice vaults (melee-only neutral camps that grant permanent buffs).
- **Golden statues**: breakables that can drop a small permanent stat pickup.
- **Tunnels / boxes**: the underground route and its breakable crates (soul pickups).
- **Bridge buff**: the timed powerup on the bridges.

## Laning

### Calico is a strong, aggressive laner: Leaping Slash twice per wave
- **Claim**: Play the lane aggressively and use Leaping Slash every time it comes off cooldown, about twice per wave.
- **Reason**: Leaping Slash both damages and heals, and Calico's gun has very high burst DPS for a laner, so each slash
  is a small positive trade (he counts roughly 60 damage dealt and 40 healed per slash). With a 13 s cooldown and waves
  every 30 s, two slashes per wave is the maximum; not using it is the most common mistake he sees.
- **Applies when**: laning. **Does not apply when**: the enemy can zone the slash (he notes a well-timed Ivy stone
  form ruined one trade), or you are behind on items after being denied.
- **Checkable facts**: Leaping Slash cooldown 13 s: matches (`ontology/heroes/calico.md`). Waves every 30 s: matches
  (`macro.md`, until 20:00). Heal 40 on hero hit: matches (card Heal Amount 40). Slash damage ~60: differs (source ~60;
  card Impact Damage 10, `calico.md`; the slash "deals Melee Damage", so it may also add Calico's light melee of 63,
  which is not stated in our pages). Calico burst DPS: matches (81.9, 2nd of 45, `calico.md`).
- **Source**: `[calico-deathy: laning]` Deathy, date unknown (probably about 2026-10-09; unconfirmed), says he is
  Eternus 2-3; pre-patch.

### Melee Lifesteal early, and spend it on Leaping Slash
- **Claim**: Buy Melee Lifesteal early in lane, and whenever it is ready, land it with a Leaping Slash on a hero rather
  than on troopers or boxes.
- **Reason**: Melee Lifesteal's cooldown is 1.5x longer for light melee hits, and Leaping Slash counts as a light melee,
  so the two cooldowns line up: every slash can carry the lifesteal heal. With it, Calico can take very aggressive
  trades, tank a lot, and heal it back, which gets wave priority to contest the small camp.
- **Applies when**: laning, melee lane trades. **Does not apply when**: not stated.
- **Checkable facts**: Melee Lifesteal heals 100 on melee hit, cooldown 8 s, 1.5x for light melee: matches
  (`out/items.md`); 8 s x 1.5 = 12 s vs Leaping Slash 13 s, so "match" is approximate [inferred]. Leaping Slash counts as
  a light melee: not in our pages. Small camp spawns at 2:00: matches (`macro.md`, Weak camp first spawn 2:00).
- **Source**: `[calico-deathy: laning]` Deathy, date unknown (probably about 2026-10-09), Eternus 2-3 (self-reported),
  pre-patch.

### Do not stand in your own bombs' area
- **Claim**: Stand a little behind the fight while bombs are down, and Leaping Slash in when needed.
- **Reason**: The bombs already zone that area; being back keeps you safe and the slash covers the gap.
- **Applies when**: laning. **Does not apply when**: not stated.
- **Checkable facts**: Leaping Slash cast range 9 m: in our pages (`calico.md`); the source gives no number.
- **Source**: `[calico-deathy: laning]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Stand in front of a parried teammate
- **Claim**: When your lane partner gets parried, step in front of them.
- **Reason**: A parried player is stunned and open to a heavy melee; your body blocks the follow-up.
- **Applies when**: a teammate is parried. **Does not apply when**: not stated.
- **Checkable facts**: none (parry stun is not on our pages in this form).
- **Source**: `[calico-deathy: laning]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Calico can stay in lane on healing snacks
- **Claim**: Use the healing snacks on the map instead of going back to base.
- **Reason**: Calico already sustains well; snacks top her up and keep her earning in lane.
- **Applies when**: after the map update that added snacks ("City Never Sleeps" in the captions).
  **Does not apply when**: not stated.
- **Checkable facts**: Healing snacks exist on the map (36 on midtown): matches (`macro.md`, breakables table).
- **Source**: `[calico-deathy: laning]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Saving for Stalker: stop taking risks until you have it
- **Claim**: With about 1,100 souls he sometimes skips a small item to save for Stalker; while saving, he plays for
  souls only and makes no aggressive moves. Buying Close Quarters ("close borders" in the captions) instead would also
  be fine.
- **Reason**: You are weaker while saving, and Stalker is the item that makes the next aggression work (bonus damage
  over time, bullet resist shred, move speed at close range).
- **Applies when**: you will not be fighting for a while anyway. **Does not apply when**: a fight is likely; then buy
  the small item.
- **Checkable facts**: Stalker is Weapon T2, 1,600 souls, close range 8 m, 17 spirit DPS, -6% bullet resist for 5 s:
  in our pages (`out/items.md`). Stalker adds "another 80" to a Leaping Slash combo: matches roughly (17 DPS x 5 s =
  85) [inferred].
- **Source**: `[calico-deathy: laning]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

## Ability order

### Max Leaping Slash first, then Gloom Bombs early
- **Claim**: His current build maxes Leaping Slash, then maxes Gloom Bombs early.
- **Reason**: Leaping Slash's second point makes kills pay extra souls even when split four ways; its third point gives
  +100 damage and refunds most of the cooldown on a hero hit, so you can slash extremely often and it buys time in bad
  fights. Max bombs is what blows up squishy targets late ("the strength of the max bombs build").
- **Applies when**: his build at that patch. **Does not apply when**: not stated.
- **Checkable facts**: Leaping Slash T2: kills within 3 s grant +200 souls: matches (`calico.md`). A kill split four
  ways still paid him about 300-400 souls: matches [inferred] (base bounty at ~8:00 = 600; 4-way share 0.175 = 105, plus
  200 = 305; `macro.md` kill bounty table). Leaping Slash T3: +100 damage and 60% cooldown refund on hero hit: matches.
  Gloom Bombs T3 adds 3 bombs: in our pages.
- **Source**: `[calico-deathy: build]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

## Items and spikes

### Trophy Collector is a win-more item: buy it only off a strong start
- **Claim**: Trophy Collector does not make you stronger in a fight, so buying it lowers your kill chances right now.
  Buy it when you already have a good start, to turn kills and assists into extra income; then play very aggressively
  to collect stacks.
- **Reason**: Its value is souls over time from stacks (and they persist through death), not combat stats. Even with a
  few early deaths the stacks can pay off; but if you do not get stacks, it was wasted.
- **Applies when**: ahead early, an aggressive hero. **Does not apply when**: behind; here it did not work (few stacks).
- **Checkable facts**: Trophy Collector gives sprint, ability range and souls per minute per stack (16 souls/min, max 16
  stacks), persists through death, and has -15% weapon damage vs NPCs: matches "no fighting stats" (`out/items.md`).
- **Source**: `[calico-deathy: items]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Buy as soon as you can afford it, unless nothing is happening
- **Claim**: He always buys an item the moment he has the money, and saves only when no fight is coming. Right after a
  spike (here Hunter's Aura) he looks for a fight.
- **Reason**: An item in the bank does nothing; a fresh spike is the best moment to fight.
- **Applies when**: always, with the "nothing happening" exception. **Does not apply when**: saving for a specific T3/T4
  during a quiet period.
- **Checkable facts**: Hunter's Aura: -10% bullet resist and -15% fire rate to nearby enemies, doubled when only one
  enemy hero is near: in our pages (`out/items.md`); supports his "really good at 1v1s with this build".
- **Source**: `[calico-deathy: items]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Lifestrike before the Rift
- **Claim**: He bought Lifestrike to prepare for the Rift fight.
- **Reason**: It lets him sustain through a long fight (melee heal plus slow).
- **Applies when**: a big fight is coming. **Does not apply when**: not stated.
- **Checkable facts**: Lifestrike: melee hits heal 120 + 35% of melee damage and slow 48% for 2.5 s, cooldown 4 s
  (1.5x for light melee): in our pages (`out/items.md`).
- **Source**: `[calico-deathy: items]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Farm efficiently to the purple spike (Spirit Snatch + Cold Front at 4,800 Spirit spent)
- **Claim**: When the next spike is close, farm only for soul efficiency until you have it. He needed 4,000 more souls
  to buy Spirit Snatch and Cold Front, which also put him at 4,800 spent on Spirit items, then wanted a fight right away.
- **Reason**: The 4,800 investment step is a big jump; being next to a fight at the moment you complete it is ideal.
- **Applies when**: a spike is a few hundred souls away. **Does not apply when**: a fight is happening that you can
  swing now.
- **Checkable facts**: Spirit Snatch 3,200 (upgrades from Spirit Strike 800) + Cold Front 1,600: 4,800 total in Spirit,
  4,000 more if Spirit Strike is owned: matches (`out/items.md`). 4,800 is the big Spirit investment step (+38 SP at
  4,800): matches (`economy_and_slots.md`, `formulas.md`).
- **Source**: `[calico-deathy: items]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Phantom Strike against a target you otherwise cannot reach
- **Claim**: Against Vindicta and Lash (often in the air) plus poor dive targets (Shiv, Ivy with Stone Form, Yamato), he
  bought Phantom Strike, which he does not usually buy. Go into each fight with that plan: wait for Vindicta, Phantom
  Strike her immediately.
- **Reason**: Calico struggles with flyers. Phantom Strike teleports to the target, pulls them to the ground, slows and
  disarms, adds burst and puts them in place for all four Gloom Bombs. Nobody else on his team could deal with Vindicta.
- **Applies when**: airborne or otherwise unreachable priority targets. **Does not apply when**: good targets are
  reachable without it.
- **Checkable facts**: Phantom Strike cooldown 35 s: matches; +8 spirit power: matches; slows and disarms: matches
  (40% slow, 3 s; Disarm) (`out/items.md`). Impact damage 168: differs (source 168; our pages 75 + 0.93 x Spirit Power,
  so 168 needs about 100 SP) [inferred].
- **Source**: `[calico-deathy: fights]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Arctic Blast when the team has a lead (rejuv)
- **Claim**: With Rejuvenator credits up he saved for Arctic Blast, since the team could afford to be greedy. Arctic
  Blast plus Slowing Hex makes Calico "very good at catching".
- **Reason**: The rejuv window lets the team take risks; Arctic Blast freezes and slows a whole area.
- **Applies when**: ahead, rejuv up. **Does not apply when**: not stated.
- **Checkable facts**: Arctic Blast: 1 s freeze, then slow, 16 m end radius, stamina regen frozen: in our pages. Three
  rejuv credits ("all three regens"): matches (`macro.md`, up to 3 credits).
- **Source**: `[calico-deathy: items]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Arctic Blast the wave to stay hidden
- **Claim**: He used Arctic Blast to clear a wave so that he could stay in Ava (cat form) and off the minimap.
- **Reason**: Clearing with the item instead of the gun keeps him hidden, so the enemy does not know where he is.
- **Applies when**: you want to stay hidden. **Does not apply when**: not stated.
- **Checkable facts**: Ava hides Calico on the minimap: matches (`calico.md`). Using an item does not break Ava: not in
  our pages.
- **Source**: `[calico-deathy: fights]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Scourge for the defence
- **Claim**: He used Scourge on himself while defending his base, mostly for its spirit resist.
- **Reason**: 40% spirit resist is very significant in a base fight.
- **Applies when**: big defensive fight. **Does not apply when**: he says ideally he would have waited until they went
  for the shrine.
- **Checkable facts**: Scourge gives 40% spirit resist for 10 s: matches (`out/items.md`).
- **Source**: `[calico-deathy: late game]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

## Fighting and mid game

### Calico wants solo and duo kills; move around the map a lot
- **Claim**: In the mid game Calico roams constantly, shows up where people do not expect her, and looks for 1v1s and
  kills with one teammate.
- **Reason**: Solo and duo kills pay far more souls per player than kills shared by four. With Hunter's Aura and max
  Leaping Slash she wins most 1v1s.
- **Applies when**: mid game, you have your spike. **Does not apply when**: the target is too tanky (a 21k-soul Seven
  survived him).
- **Checkable facts**: Kill share per participant 1.25 / 0.575 / 0.283 / 0.175 of base for 1-4 players: matches "solo
  kills give a ton" (`macro.md`).
- **Source**: `[calico-deathy: mid game]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Do not over-chase; turn on the fight you are winning
- **Claim**: When two enemies are already out of the fight, turn around and fight the rest with your team instead of
  chasing them.
- **Reason**: The chased kills are not guaranteed, while a 5v4 / 6v4 fight is almost certainly won. He chased and fed.
- **Applies when**: the fight is already tilted your way. **Does not apply when**: the kill is certain.
- **Checkable facts**: none.
- **Source**: `[calico-deathy: fights]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Light melee after an enemy's parry, not always heavy
- **Claim**: After the enemy has used their parry, he often follows with light melees instead of a heavy.
- **Reason**: A heavy melee's windup lets a target with stamina dash or jump away; lights keep you on them. Heavy deals
  more DPS, but not double.
- **Applies when**: the target has stamina to escape. **Does not apply when**: not stated.
- **Checkable facts**: Calico melee light 63, heavy 116 per hit: matches "not double" per hit (`calico.md`); melee
  DPS (swing times): not in our pages.
- **Source**: `[calico-deathy: fights]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Gloom Bombs make an early Mid Boss possible
- **Claim**: With waves pushed and a small lead, Calico lets the team force Mid Boss early.
- **Reason**: Each bomb on the boss shreds 6% melee resist for 6 s, so four bombs are -24%, and the team can punch the
  boss down fast. The boss also had less base health after the latest patch (he says about 3,000 less).
- **Applies when**: your waves are pushed, small lead. **Does not apply when**: not stated.
- **Checkable facts**: Gloom Bombs T2: -6% melee resist per bomb for 6 s; 4 bombs: matches (`calico.md`). Effect on the
  boss: differs in effect [inferred] (`macro.md`: Mid Boss has 50% resist-reduction resistance, so the -24% is about
  -12% on the boss). Base health cut by ~3,000: not in our pages (macro.md has 12,500 + 250/min, no delta).
- **Source**: `[calico-deathy: mid boss]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

## Roaming as Calico (from the coaching)

### Approach from behind; open with a heavy melee from Ava
- **Claim**: Flank and come from behind. A favourite: walk up in Ava, heavy melee the target from behind, then use
  Leaping Slash to chase when they dash away. Do not throw abilities from far away at a neutral angle.
- **Reason**: Players rarely react to a heavy from behind; out of sight you hit all your abilities; Leaping Slash is
  itself a dash, so it closes the gap after their escape dash. Coming from behind also forces the target to turn away
  from your teammates.
- **Applies when**: roaming Calico / Drifter-type heroes. **Does not apply when**: the target is not "viable"
  (see the general section).
- **Checkable facts**: Leaping Slash starts with a dash forward: matches (`calico.md`). Ava hides you on the minimap:
  matches.
- **Source**: `[roaming-natan: flank]` Natan, 2026-10-21, Eternus Calico (title), pre-patch.

### Spend idle time on the enemy side, in Ava
- **Claim**: If you are lost, be lost on the enemy side of the map, hidden in Ava. Do not run boxes on your own side.
- **Reason**: Calico is invisible on the minimap in Ava, so she can sit in enemy territory safely and stumble into a
  low or isolated enemy; if caught, Leaping Slash and the ultimate are escapes. Boxes on your own side do nothing for
  the game and take farm from a teammate who is being pushed.
- **Applies when**: mid game, no plan. **Does not apply when**: you are low; then reset first.
- **Checkable facts**: Ava: hidden on minimap, move speed 30-65%: matches (`calico.md`). Return to Shadows makes Calico
  untargetable: matches (an escape).
- **Source**: `[roaming-natan: map]` Natan, 2026-10-21, Eternus (title), pre-patch.

### Hunt the Sinner's vaults; leave yours to your team
- **Claim**: When the Sinner's vaults are about to spawn, go and wait near the enemy's: one-trick Calicos kill people
  taking them. Do not take the vaults on your own side; leave those to teammates.
- **Reason**: Players taking vaults are occupied and often low. Even if you find nobody, you are positioned to hear an
  urn runner and give your team information.
- **Applies when**: vault timers. **Does not apply when**: the vault-taker is not viable (Mo & Krill with ultimate up,
  a full-HP tank).
- **Checkable facts**: Sinner's Sacrifice respawn 300 s, first spawn 8:00: in our pages (`macro.md`).
- **Source**: `[roaming-natan: centers]` Natan, 2026-10-21, Eternus (title), pre-patch.

### At 5:00 with an unproductive lane: take the buff, run the tunnels, look for plays
- **Claim**: At 5 minutes, if your lane is not productive, tell your partner you are leaving, take the bridge buff, run
  the tunnel boxes and watch the other lanes for an opening.
- **Reason**: The tunnel boxes and bridge buffs appear at 5:00. Ultimates come online around 5:30-6:30; with this
  income Calico and a teammate usually get theirs before the enemy does. Telling your partner lets them play more
  carefully.
- **Applies when**: lane is stalled. **Does not apply when**: your lane is still producing kills / souls.
- **Checkable facts**: Bridge powerups first spawn 5:00: matches (`macro.md`). Tunnel breakables 5:00: matches
  (`macro.md`, [text] 2026-09-16). Ultimate unlock times (5:30-6:30): not in our pages (unlocks are by souls / boons,
  not time).
- **Source**: `[roaming-natan: 5 minutes]` Natan, 2026-10-21, Eternus (title), pre-patch.

### Calico does not like crowded lanes
- **Claim**: Avoid grouping with many teammates in one lane as Calico; do not dive into an over-grouped fight unless a
  free kill is there.
- **Reason**: Even if you get a kill there, it is split many ways; running boxes is worth more. Going in also baits
  low-health teammates into following you.
- **Applies when**: 3+ allies in a lane. **Does not apply when**: a genuinely free kill.
- **Checkable facts**: Kill share drops with participants (0.283 each for 3, 0.175 for 4): matches (`macro.md`).
- **Source**: `[roaming-natan: grouping]` Natan, 2026-10-21, Eternus (title), pre-patch.

## Roaming (general, from a Calico coaching)

These lessons come from `[roaming-natan]` but are about any roaming / assassin hero (he names Calico, Drifter,
Yamato, Silver).

### Pick a viable target before you commit
- **Claim**: Go for a kill only when the target is low, overextended (deep in their lane, away from their tower), and
  you have setup from teammates (stuns, crowd control). A low target hugging their tower that can just run is not
  viable.
- **Reason**: Without those three, you waste time, often die, and drag teammates in after you.
- **Applies when**: always for roamers. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: `[roaming-natan: viable target]` Natan, 2026-10-21, Eternus (title), pre-patch.

### Make your own plays, do not only answer the enemy's
- **Claim**: Do not just respond to enemy pushes by cleaning up one-HP enemies; actively hunt solo and duo kills in the
  enemy jungle.
- **Reason**: That is how a roamer creates pressure. A solo kill on a farming carry pays a lot (he cites about 2,000
  souls with the bag), denies their farm, forces them to reset, and pulls several enemies to respond, which frees your
  team to take a guardian. Even if you die after, you got a solo kill and they split yours.
- **Applies when**: mid game. **Does not apply when**: not stated.
- **Checkable facts**: Solo kill pays 1.25 x base bounty (base 200 + 50/min: about 1,190 at 15:00, 1,500 at 20:00) plus
  any dropped soul bag: matches roughly "about 2,000" [inferred] (`macro.md`). Kills shared by more players pay each
  less: matches.
- **Source**: `[roaming-natan: active plays]` Natan, 2026-10-21, Eternus (title), pre-patch.

### Pair up with crowd control for duo kills
- **Claim**: Look for kills with one teammate who has crowd control, especially while your other teammates make noise
  elsewhere.
- **Reason**: Duo kills pay more each than team kills; enemy attention on the noisy side means a collapse is unlikely.
- **Applies when**: a CC teammate nearby. **Does not apply when**: not stated.
- **Checkable facts**: Duo share 0.575 each vs 0.283 for three: matches (`macro.md`).
- **Source**: `[roaming-natan: duo kills]` Natan, 2026-10-21, Eternus (title), pre-patch.

### Do not defend what is already lost
- **Claim**: If a guardian is going to fall and you cannot stop the next wave, do not stay nearby (healing, boxes);
  go where you can achieve something: sit on the bridge for the buff timer, or look at another lane.
- **Reason**: Time spent near a lost objective gains nothing; the bridge gives you the buff and a forward position
  close to mid.
- **Applies when**: a guardian is lost anyway. **Does not apply when**: you can actually defend it.
- **Checkable facts**: Bridge buff is claimed with a heavy melee and lasts 160 s: in our pages (`macro.md`).
- **Source**: `[roaming-natan: lost guardian]` Natan, 2026-10-21, Eternus (title), pre-patch.

### Before the Rift, ask "can we win this fight?"
- **Claim**: As soon as a Rift is announced, count team souls, which ultimates are up on both sides (which enemy
  ultimates are scary), each teammate's state, wave states and how many enemies are unseen. If the fight is
  unwinnable, decide early and do something else (take a guardian, help a teammate's walker).
- **Reason**: Being down does not make the Rift fair: a big enemy ultimate (Rat King's here) can cancel out the comeback
  resists. Unknown enemy positions mean you may be 3v6.
- **Applies when**: every Rift. **Does not apply when**: not stated.
- **Checkable facts**: Trailing team gets resists at the Rift: differs (source assumes they exist; `macro.md`:
  "Trailing resist removed" [text] 2026-11-30). Players inside the Rift zone are revealed on the minimap: in our pages.
- **Source**: `[roaming-natan: rift]` Natan, 2026-10-21, Eternus (title), pre-patch.

### Push the waves nobody is on
- **Claim**: If two waves next to you are heading to your walkers and no teammate is on them, push them, even as a
  roamer, especially when several enemies are dead or resetting.
- **Reason**: Waves are a lot of souls and create map pressure; with enemies dead the risk is near zero.
- **Applies when**: enemies off the map. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: `[roaming-natan: waves]` Natan, 2026-10-21, Eternus (title), pre-patch.

### Low after a fight: reset fast, then go to the hotspot
- **Claim**: After using your ultimate and dropping low, reset at once (zipline boost if you have it), do not steal a
  teammate's camp on the way. Then go where the map's action is: urn, centers, a teammate with ultimate, a low guardian.
- **Reason**: Time off the map at low health is wasted; the hotspot is where kills and objectives are.
- **Applies when**: low health. **Does not apply when**: you are at 50-60% with regen (then stay).
- **Checkable facts**: Zipline boost +80% for 32 s, cooldown 360 s: in our pages (`macro.md`).
- **Source**: `[roaming-natan: reset]` Natan, 2026-10-21, Eternus (title), pre-patch.

### Buy at the secret shop and cross through the tunnels
- **Claim**: Do not walk all the way back to base to spend souls when you hold map control; buy at the secret shop and
  cross through the tunnels so you arrive behind enemies instead of on the zipline in front of them.
- **Reason**: Saves time and gives a flank. Taking an exposed guardian on the way also opens the zipline back toward
  the enemy pushing your lane.
- **Applies when**: map control, full health. **Does not apply when**: you must defend a walker right now.
- **Checkable facts**: Killing a guardian unlocks a zipline: not in our pages (macro.md only covers Base Guardians'
  +140% zipline).
- **Source**: `[roaming-natan: shop]` Natan, 2026-10-21, Eternus (title), pre-patch.

### Running the urn is worth a solo kill at low risk
- **Claim**: Take the urn when your team does not; it is worth about as much as a solo kill, with little risk.
- **Reason**: The reward and runner bonus are large; at that rank many players do not run it.
- **Applies when**: no teammate runs it. **Does not apply when**: not stated.
- **Checkable facts**: Urn reward 250 + 70/min (1,300 at 15:00) + 35% runner bonus vs solo kill 1.25 x (200 + 50/min)
  (about 1,190 at 15:00): matches roughly [inferred] (`macro.md`).
- **Source**: `[roaming-natan: urn]` Natan, 2026-10-21, Eternus (title), pre-patch.

## General lessons (macro, from the Deathy video)

### Aggression is rewarded; early deaths are not the end
- **Claim**: To learn faster, be aggressive. Aggression is rewarded this patch, and three or four early deaths can be
  recovered.
- **Reason**: Not given in mechanics (respawns are short early: see checkable facts).
- **Applies when**: learning; early game. **Does not apply when**: not stated.
- **Checkable facts**: Respawn is 8 s until 5:00, ramping to 38 s at 20:00: in our pages (`macro.md`), consistent with
  "early deaths are cheap".
- **Source**: `[calico-deathy: general]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Ganks are non-committal
- **Claim**: Ganking mid is low-risk: if it is not on, you can walk back to your tower in time.
- **Reason**: Distances between lanes are short.
- **Applies when**: early-mid game. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: `[calico-deathy: general]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Take the tower when the enemy commits a third player to your lane
- **Claim**: When an extra enemy rotates in (Ivy flying in), keep hitting the tower rather than fighting the
  newcomer; if one of you dies after it falls, that is fine.
- **Reason**: The structure is the lasting gain; a third enemy in your lane means your team should get something
  elsewhere.
- **Applies when**: the tower is close to dying. **Does not apply when**: not stated.
- **Checkable facts**: Guardian bounty 1,375, 40% to nearby heroes: in our pages (`macro.md`).
- **Source**: `[calico-deathy: general]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Do not walk out of your way for golden statues
- **Claim**: Take golden statues on your path, never detour for them.
- **Reason**: One or two statue buffs rarely decide the game, while arriving 5 s sooner somewhere can.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**: Golden statues have a 50% chance to drop a small permanent pickup (e.g. +15 max health, +3%
  weapon damage at level 1): in our pages (`macro.md`), consistent with "small".
- **Source**: `[calico-deathy: general]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Know what the next fight is for
- **Claim**: At any moment you are playing for a specific objective (here: whoever wins the next fight gets Mid Boss);
  only that fight matters, so push slightly then group.
- **Reason**: Focuses decisions; farming elsewhere loses the objective.
- **Applies when**: before a major objective. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: `[calico-deathy: general]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### With Rejuvenator: take resources, then split-push walkers 4-2 or 5-1
- **Claim**: If the rejuv will run out before the next Rift, use it to steal enemy resources and catch people, then push
  walkers late in the buff. Split 4-2 or 5-1 across lanes instead of six on one walker. If a rejuv credit is about to
  expire unused, someone should spend it.
- **Reason**: Walkers gain resist from the number of nearby enemies, so six on one walker can be slower; splitting
  also pressures more lanes.
- **Applies when**: rejuv active. **Does not apply when**: not stated.
- **Checkable facts**: Walker resist +20/30/40/50% with 4/5/6/7+ nearby enemies (0 for 1-3): matches (`macro.md`,
  `NearbyEnemyResist`). Rejuv team buff lasts 180 s: in our pages.
- **Source**: `[calico-deathy: general]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Shrines are mandatory once the enemy is mostly dead
- **Claim**: With three or four enemies dead, go in and take the shrines; you do not need to commit to the full push.
- **Reason**: Shrines are a huge lasting advantage (super troopers in that lane).
- **Applies when**: enemies dead. **Does not apply when**: not stated.
- **Checkable facts**: Shrine kill gives that lane super troopers (HP x1.4, damage +60%): in our pages (`macro.md`).
- **Source**: `[calico-deathy: late game]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### Base defence: wait for their commitment, consider cutting the wave
- **Claim**: When the enemy pushes your base, wait and watch which target they commit to before using big cooldowns. A
  risky alternative: sneak around and kill their mid wave, since without troopers they cannot take a backdoor-protected
  base.
- **Reason**: They need their wave for the base; your cooldowns are worth most once they are committed.
- **Applies when**: base defence. **Does not apply when**: dying on the way would hand them the base (why he did not).
- **Checkable facts**: Backdoor protection: not in our pages.
- **Source**: `[calico-deathy: late game]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

### On respawn, zip down and look for an overextended enemy
- **Claim**: Right after the enemy kills a walker, they are far forward; respawn, zip down and look for a catch.
- **Reason**: They are out of position after their push.
- **Applies when**: after losing a structure. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: `[calico-deathy: late game]` Deathy, date unknown, Eternus 2-3 (self-reported), pre-patch.

## Where sources disagree

- **Tunnels vs your own-side boxes.** `[roaming-natan]` says running boxes on your own side as Calico does nothing and
  wins no games. `[calico-deathy]` farms his own centers and tier 3 camps during a quiet spell and says it was fine,
  though he adds that the tunnels or leaving the farm to teammates might have been better. Both agree the tunnels at
  5:00 are a good default.
- **Taking your own side's Sinner's vaults.** `[roaming-natan]`: leave them to teammates. `[calico-deathy]` did his own
  centers and judged it a little greedy. Mild disagreement.
- **First Blood.** `[calico-deathy]` says the new First Blood bonus (+50 souls) matters for Calico; nothing in the
  other source.

## Disagrees with the game files

- Leaping Slash damage: source about 60 per slash; card Impact Damage 10 (`calico.md`). The slash deals "Melee Damage",
  so the rest may come from Calico's light melee (63), which our pages do not state.
- Rift comeback resists: `[roaming-natan]` assumes the trailing team gets resists at the Rift; `macro.md` says they were
  removed (patch text 2026-11-30).
- Phantom Strike impact damage: source 168; `out/items.md` 75 + 0.93 x Spirit Power (168 needs about 100 SP).
- Gloom Bombs shred on Mid Boss: source -24% (4 bombs); `macro.md` gives the boss 50% resist-reduction resistance, so
  about -12% [inferred].
- First Blood +50 souls: not in our pages; `macro.md` has a different rule (+175 for each player's first kill).

## Bare recommendations (no reason given)

- Tier 3 camps (about 233 souls each at his game time) are fine farm in a quiet spell, though the tunnels may give more.
  `[calico-deathy: mid game]` (Checked: Strong camp 189 base +1.5%/min = about 232 at 15:00, 246 at 20:00, `macro.md`:
  matches roughly.)
- Always push out your waves. `[calico-deathy: mid game]`
- Slowing Hex in the late build. `[calico-deathy: items]`
- Before a fight, have a game plan of who you will go on. `[calico-deathy: fights]` (reason given only for the
  Vindicta case, see Phantom Strike above)

## Gaps

- Whether Leaping Slash counts as a light melee for Melee Lifesteal / Lifestrike cooldown purposes is a claim we cannot
  check.
- Whether using items (Arctic Blast) breaks Ava's hidden state is not in our pages.
