# Ivy: playbook (opinion layer)

What a top Ivy player teaches about playing her, paraphrased, with his reasons. This is opinion, not fact: the facts
live in `ontology/heroes/ivy.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number below is checked
against them. Read each entry as "a strong player thinks this, for this reason, under these conditions"; weigh it,
do not obey it. One source: AShires' guide to support and spirit Ivy [ivy-ashires] (2026-08-07, claims rank-1 Ivy,
about 1,400 Ivy games at 56.4%; published before the 2026-11-26 patch). He says he does not play gun Ivy, so gun
builds are not covered.

Ability names: 1 = Entangling Thorns (the thorn circle; old name Kudzu Bomb), 2 = Kudzu Connection (the tether),
3 = Stone Form, 4 = Air Drop (the ultimate). The captions say "Kudzu" for both 1 and 2; mapped by context.

## Concepts

- **AP / points / max**: ability upgrade points. "Two points in X" = two upgrades bought; "max" = all three tiers.
- **Breakpoint / spike**: an item or upgrade after which the hero's plan changes because she got much stronger.
- **Shove / shover**: pushing a trooper wave fast toward the enemy. A "good shover" laner clears waves quickly.
- **Wave state**: where the trooper waves are on each lane, and whose side they are pushing into.
- **Tempo**: being ahead in time, i.e. your wave is shoved so you are free to move first.
- **Rotate / roam**: leave your lane to join a fight or objective elsewhere.
- **Man advantage (numbers advantage)**: arriving at a fight with more players than the enemy, because one of theirs
  is stuck answering your pushed wave.
- **Split push**: pushing a side lane objective alone while the rest of the game happens elsewhere.
- **Camps / boxes**: neutral monster camps and breakable crates, both worth souls.
- **Rift**: the Unstable Rift objective (first around 12:00). **Mid boss / Rejuvenator ("reju")**: the central boss
  and the buff it drops.
- **Pick**: killing one enemy before a fight starts, so the fight is 6v5.
- **Combo**: the order of abilities and items used to land one burst.
- **Counter-buy**: buying an item to answer a specific enemy hero or item.
- **M1 carry**: a gun-damage carry (M1 = left mouse).
- **Imbue**: an item that boosts one chosen ability (Echo Shard here).

## Kit and skill order

### Entangling Thorns T2: bigger circle
- **Claim**: Two points in Entangling Thorns make the circle much bigger, which makes trapping people far easier.
- **Reason**: with a bigger circle, Thorns and Stone Form both still hit someone standing at the edge; it is also
  much better for taking camps.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**: T2 = +2 m radius and more DPS spirit scaling: matches (base radius 6 m, DPS 40 +0.55 x SP,
  T2 +0.5 scaling, `ontology/heroes/ivy.md`).
- **Source**: [ivy-ashires: abilities] AShires, 2026-08-07, rank-1 Ivy / Eternus 6, pre-patch.

### Entangling Thorns T3: the root lines up with Stone Form
- **Claim**: The T3 root keeps people stuck; it tends to trigger just as the Stone Form stun ends, adding to total
  crowd control time.
- **Reason**: someone held in the thorns by the stun reaches the 2 s threshold and is then rooted.
- **Applies when**: Thorns T3 + Stone Form combo. **Does not apply when**: target has Unstoppable.
- **Checkable facts**: T3 = immobilized 1.6 s after 2 s in thorns: matches. Stone Form stun 0.75 s (+0.75 s at T2):
  matches as listed.
- **Source**: [ivy-ashires: abilities] AShires, 2026-08-07, pre-patch.

### Kudzu Connection: the heal is the point
- **Claim**: The tether gives 50% of its value alone and full value to both of you when linked to an ally. Its key
  upgrade is the last one (always active, auto-links to the nearest ally); press it to pick the ally who gets the most
  healing. Early, use it only for the heal, not the fire rate: replicated healing goes both ways, so tether before
  picking up a healing minion orb and before Stone Form.
- **Reason**: healing either of you receives is copied to the other (healing minion orbs, Stone Form's heal, an
  ally's own heal such as Victor's), so the tether multiplies every heal near you; two heal orbs stacked give double.
- **Applies when**: an ally is in line of sight. **Does not apply when**: alone (half value).
- **Checkable facts**:
  - 50% bonuses with no connection: matches (tooltip text).
  - Replicated healing: matches (Replicated Healing 35%).
  - T3 "ability is always active": matches; "fifth ability point" matches the assumed tier costs 1/2/5 (assumption,
    not in the files).
  - Medic troopers drop a heal pickup: matches (`macro.md`: 13% missing HP + 150, over 4 s).
- **Source**: [ivy-ashires: abilities, laning] AShires, 2026-08-07, pre-patch.

### Stone Form basics and tricks
- **Claim**: Stone Form makes Ivy immune to effects and bullets, stuns where she lands, drags enemies down, and heals
  her. Tricks: land on a small ledge to come out faster (so a target can't warp stone away before your follow-up);
  it has a small hop that reaches ledges; charge a heavy melee and cancel it into Stone Form to bait a parry.
- **Reason**: the parry bait works because most players parry the heavy melee and then get landed on.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**:
  - Stun on landing and heal % of max HP: matches (stun 0.75 s, heal 6%, radius 5.75 m).
  - Drag/displacement: matches (Displacement: drag, section 4).
  - Immunity: partly matches ("impervious stone" in the tooltip); exact immunities not in our pages.
  - Ledge timing, hop, melee cancel: not in our pages.
- **Source**: [ivy-ashires: abilities] AShires, 2026-08-07, pre-patch.

### Hold Stone Form until it has its first point
- **Claim**: Early, avoid casting Stone Form until it has one upgrade; if you level it while falling, the bigger heal
  still counts.
- **Reason**: the first upgrade roughly doubles the heal (he says 6% -> 13% of max HP).
- **Applies when**: levels 1-3. **Does not apply when**: you need it to survive.
- **Checkable facts**: base heal 6%: matches. Healed amount after T1: differs (source 13%; our page 6% + 6% = 12%,
  `ontology/heroes/ivy.md`). Upgrade mid-fall counts: not in our pages.
- **Source**: [ivy-ashires: laning] AShires, 2026-08-07, pre-patch.

### Two points in Stone Form ends the hardest part
- **Claim**: The hardest stretch of an Ivy game is before two points in Stone Form. After that it is on about a
  15 s cooldown; use it nearly on cooldown, and you can start taking fights because she is hard to dive.
- **Reason**: low cooldown = frequent big heals plus a stun.
- **Applies when**: from the second Stone Form upgrade. **Does not apply when**: not stated.
- **Checkable facts**: 15 s cooldown: the number matches (40 s - 25 s), but our page puts the -25 s at T3, not T2
  (`ontology/heroes/ivy.md`). If "two points" means two upgrades, this differs on which tier.
- **Source**: [ivy-ashires: laning] AShires, 2026-08-07, pre-patch.

### Air Drop: barrier and silence upgrades; level it mid-flight
- **Claim**: The ultimate upgrades that matter are the barrier and the 3 s silence. If an ally you picked up would
  still die mid-flight, level the ultimate in the air and drop them for the barrier. Both of you get the barrier and
  the damage amp.
- **Reason**: the T2 barrier lands on both on fly end.
- **Applies when**: carrying an ally. **Does not apply when**: not stated.
- **Checkable facts**: T2 300 barrier (+0.7 x SP) to Ivy and ally: matches. T3 3 s silence: matches. 20% outgoing
  damage for 8 s after flight for both: matches.
- **Source**: [ivy-ashires: abilities] AShires, 2026-08-07, pre-patch.

### Air Drop dash cancel
- **Claim**: Dashing right after takeoff cancels the upward climb, so you can drop the bomb or your ally instantly.
- **Reason**: useful when an ally is already in a fight (e.g. a Warden ult) and you only want to give them the 20%
  amp without moving them.
- **Applies when**: ally already where they should be. **Does not apply when**: not stated.
- **Checkable facts**: none beyond the 20% amp (matches).
- **Source**: [ivy-ashires: abilities] AShires, 2026-08-07, pre-patch.

### Air Drop can't start after recent damage
- **Claim**: You can't cast the ultimate if you took damage in the last 4 s (damage over time like burn/toxic does
  not count), but leveling the ultimate lifts the block until the next hit.
- **Reason**: game rule, used to escape.
- **Applies when**: under fire. **Does not apply when**: not stated.
- **Checkable facts**: 4 s damage lockout: not in our pages (not on Ivy's ability card).
- **Source**: [ivy-ashires: abilities] AShires, 2026-08-07, pre-patch.

### Pick up allies: cheaper and saves them
- **Claim**: Picking up an ally lowers the ultimate's cooldown by 30%. Hover allies who are about to be caught (e.g.
  before a Bebop hook) and lift them out.
- **Reason**: cooldown discount plus a save.
- **Applies when**: support play. **Does not apply when**: not stated.
- **Checkable facts**: 30% cooldown reduction when used on allies: matches (tooltip; base cooldown 100 s).
- **Source**: [ivy-ashires: abilities, laning] AShires, 2026-08-07, pre-patch.

### Skill order depends on the build
- **Claim**: Max order varies by player: one support build goes 4-2-3-1, his goes 3-1-4-2. Full spirit Ivy maxes Stone
  Form and Entangling Thorns as fast as possible.
- **Reason**: spirit Ivy's damage comes from Thorns and Stone Form; support builds value the tether/ultimate.
- **Applies when**: per build. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: [ivy-ashires: builds] AShires, 2026-08-07, pre-patch.

## Items

### Tesla Bullets on Ivy
- **Claim**: Tesla Bullets is extremely good on Ivy, and early in it chains into her other debuff items.
- **Reason**: Tesla adds a flat shock on a proc chance; Ivy has a very high fire rate and very low bullet damage, so
  flat damage per proc is worth a lot to her early-mid. The shock is spirit damage, so one proc also triggers Mystic
  Slow, Mystic Vulnerability, Suppressor, Bullet Resist Shredder and Healbane at once.
- **Applies when**: support or spirit Ivy, early-mid. **Does not apply when**: not stated.
- **Checkable facts**:
  - Tesla: Shock Damage 33 (+0.19 x SP), 15% proc chance, jumps up to 4 times: matches (`out/items.md`).
  - Ivy "fastest fire rate, lowest bullet damage": differs in rank (fire rate 13.61/s is 2nd of 45; bullet damage
    4.63 is 40th of 45, `ontology/heroes/ivy.md`). The direction matches.
  - Shock counts as spirit damage: not in our pages (the item text does not say).
  - The listed items trigger on spirit damage: matches (Mystic Slow, Mystic Vulnerability, Suppressor, Bullet Resist
    Shredder, Healbane all say "when you deal Spirit Damage" or similar).
- **Source**: [ivy-ashires: builds] AShires, 2026-08-07, pre-patch.

### Healing Nova early, with the tether
- **Claim**: Most support Ivy builds get Healing Nova as early as possible and use it right after tethering.
- **Reason**: the tether replicates the Nova's healing; the item does not scale well but is very strong early.
- **Applies when**: support Ivy. **Does not apply when**: late game (weak scaling).
- **Checkable facts**: Healing Nova heals you and nearby allies: matches (325 (+1.25 x SP) over 2 s, 18 m, 60 s
  cooldown). Weak scaling: matches as numbers (fixed 325 base, modest SP scaling). Tether replication: matches (35%).
- **Source**: [ivy-ashires: builds] AShires, 2026-08-07, pre-patch.

### Spirit Ivy: stack constant damage, then amplify it
- **Claim**: Spirit Ivy stacks as many constant damage sources as possible (Thorns, Torment Pulse, Alchemical Fire)
  and keeps people inside them with Stone Form; then upgrades them with duration, range/radius and cooldown items.
- **Reason**: each duration/radius/cooldown item multiplies every effect she owns; her combo (Decay, Thorns,
  Alchemical Fire, bomb, Stone Form, Stone Form) does much more damage than the support combo for the same
  investment.
- **Applies when**: spirit build. **Does not apply when**: support build.
- **Checkable facts**:
  - Torment Pulse: pulses on the two closest enemies: matches (25 +0.23 x SP every 1.4 s, 9 m).
  - Alchemical Fire: rising-damage area that lowers bullet resist: matches (45 -> 95 DPS, 10 m, 5 s).
  - Superior Duration raises ability and item duration: matches (+28%). Greater Expansion raises range and radius of
    abilities and items: matches (+30% range).
  - Echo Shard (the second Stone Form): matches (imbued ability cooldown reset, 30 s cooldown).
- **Source**: [ivy-ashires: builds] AShires, 2026-08-07, pre-patch.

### Tesla into max tether + Healing Tempo when you have two gun carries
- **Claim**: With two M1 carries on the team, he rushes Tesla, the 4.8K gun, Healing Tempo and Healing Nova, maxes the
  tether, then buys utility (Suppressor, Mystic Slow, Bullet Resist Shredder).
- **Reason**: the build amps teammates (keep the team alive, boost carries) rather than killing.
- **Applies when**: two gun carries on your team. **Does not apply when**: otherwise.
- **Checkable facts**: Healing Tempo gives fire rate and move speed to whoever you heal: matches (35% fire rate,
  7 s). Kudzu Connection gives fire rate and bullet lifesteal: matches (10% + 8% at T2, 15% + 8% lifesteal).
- **Source**: [ivy-ashires: builds] AShires, 2026-08-07, pre-patch.

### Utility items: buy the answer to the threat
- **Claim**: Ivy uses utility items well because her kit is general: Alchemical Fire, Heroic Aura, Knockdown, Curse,
  Divine Barrier, Rescue Beam. Pick by situation: Divine Barrier to strip a Pocket or Drifter ultimate off an ally;
  Rescue Beam to pull someone out of a Dynamo ultimate once Dynamo has Unstoppable; Silence Wave on a low-HP Yamato
  about to ult; Curse when the target can escape with items (Warp Stone), since Ivy's silence does not stop items.
- **Reason**: each item answers one specific enemy tool.
- **Applies when**: after one of her main breakpoints (he says counter-buy freely after that).
- **Checkable facts**:
  - Divine Barrier removes all non-stun debuffs from the target: matches; whether those ultimates count as removable
    debuffs: not in our pages.
  - Rescue Beam can pull the target once while healing: matches.
  - Silence Wave silences 3 s but does not interrupt channels: matches (so it must land before the ult starts
    [inferred]).
  - Cursed Relic prevents item usage: matches. Silence not stopping items: not in our pages.
- **Source**: [ivy-ashires: builds] AShires, 2026-08-07, pre-patch.

## Laning

### Weak lane, but hard to lose
- **Claim**: Ivy rarely wins lane but almost never loses it. Aim to survive and stay high HP, avoiding their strong
  abilities with Stone Form, not to kill. At level 1 take Stone Form (or Thorns), whatever the build says, and hit the
  wave.
- **Reason**: their guns and abilities out-damage hers early; Stone Form keeps her alive unless she overextends and
  gets parried.
- **Applies when**: laning. **Does not apply when**: not stated.
- **Checkable facts**: weak early gun per bullet: matches (bullet 4.63, 40th; sustained DPS 31.4, 32nd of 45).
- **Source**: [ivy-ashires: laning] AShires, 2026-08-07, pre-patch.

### First item by lane partner
- **Claim**: If your lane partner shoves well (Wraith, Venator) buy Extended Magazine; if they shove poorly (Holliday,
  Silver) buy Monster Rounds.
- **Reason**: someone has to clear the wave; Thorns needs help from the gun. Monster Rounds adds damage to troopers
  when the partner can't.
- **Applies when**: first buys. **Does not apply when**: not stated.
- **Checkable facts**: Monster Rounds +25% weapon damage vs NPCs and 25% bullet resist vs NPCs: matches. Extended
  Magazine +30% ammo, +8% weapon damage: matches.
- **Source**: [ivy-ashires: laning] AShires, 2026-08-07, pre-patch.

### Contest the early wave, save Thorns for the camp
- **Claim**: Out-push the opponents on an early wave (caption "130 wave", probably 1:30) to reach their camp, and keep
  Thorns plus Stone Form ready for it.
- **Reason**: everyone wants that camp; having a room-wide stun and AoE ready wins it.
- **Applies when**: first minutes. **Does not apply when**: not stated.
- **Checkable facts**: weak camps first spawn 2:00: matches (`macro.md`). "130" = 1:30: [inferred].
- **Source**: [ivy-ashires: laning] AShires, 2026-08-07, pre-patch.

### Camps at 5-6 minutes: wave, camp, boxes loop
- **Claim**: When camps spawn around 5-6 minutes, Ivy is very good at taking them (church, side or mid camps by
  spawn side). Loop: clear wave, run to a camp, break boxes on the way, back to the wave; try not to miss a wave.
  With Tesla she can now trade in lane, especially right after her ultimate.
- **Reason**: strong AoE Thorns and self-heal from Stone Form; the 20% post-flight amp makes Tesla trades hit hard.
- **Applies when**: 5:00 to ~12:00. **Does not apply when**: not stated.
- **Checkable facts**: medium camps first spawn 5:00: matches (`macro.md`). Post-flight 20% amp: matches.
- **Source**: [ivy-ashires: laning, support] AShires, 2026-08-07, pre-patch.

## Support Ivy mid and late game

### The moving ambulance (until the Rift)
- **Claim**: By 12-13 minutes have Titanic Magazine, Tesla, Healing Nova, and Healbane or Healing Booster. From
  Healing Nova on, run to the lowest-HP teammate, tether and Nova them.
- **Reason**: the tether replicates the Nova on both of you.
- **Applies when**: support build, before the first Rift. **Does not apply when**: once the Rift spawns.
- **Checkable facts**: none new (items as above).
- **Source**: [ivy-ashires: support] AShires, 2026-08-07, pre-patch.

### Save cooldowns for the Rift
- **Claim**: Once the Rift is coming, stop throwing Thorns and arrive with everything up. Note who is strong on each
  side; drop your strongest ally into the fight with the ultimate's 20% amp and focus their strongest.
- **Reason**: the Rift is a fixed-location fight.
- **Applies when**: from ~11 minutes (spirit Ivy: same, with full Thorn charges).
- **Checkable facts**: Rift first spawns 12:00 ± 60 s: matches (`macro.md`).
- **Source**: [ivy-ashires: support, spirit] AShires, 2026-08-07, pre-patch.

### After the Rift: take the side wave nobody wants
- **Claim**: Clear unclaimed side waves and stay free to roam, farming camps or boxes on the way to heal someone.
  Support Ivy depends on macro, wave knowledge and a tempo lead.
- **Reason**: a shoved wave lets you rotate to any play.
- **Applies when**: mid game. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: [ivy-ashires: support] AShires, 2026-08-07, pre-patch.

### Mid boss is Ivy's objective
- **Claim**: Around 20 minutes, one pick lets Ivy secure mid boss very effectively. Before it, check what the enemy has
  against Stone Form: Silence Wave? Unstoppable? Yamato ultimate? If none, it looks good.
- **Reason**: enemies must stand in the middle of the pit, where her AoE circle and circular stun hit everyone.
- **Applies when**: after a pick, ~20 min on. **Does not apply when**: the enemy has Unstoppable / silence answers.
- **Checkable facts**: he calls it a "2.5 second" circular stun: differs (Stone Form stun 0.75 s, 1.5 s at T2;
  two casts via Echo Shard would be 3 s, `ontology/heroes/ivy.md`). Unstoppable blocks stuns: matches.
- **Source**: [ivy-ashires: support, spirit] AShires, 2026-08-07, pre-patch.

### Fights: delete the most problematic enemy
- **Claim**: In fights, enter with the silence and try to double-stun the enemy's most dangerous player in front of
  your carry; a double stun in front of the carry is a kill. Ask how they escape: if by item (Warp Stone), buy Curse.
- **Reason**: silence stops abilities but not items.
- **Applies when**: late fights. **Does not apply when**: not stated.
- **Checkable facts**: ult silence 3 s at T3: matches. Cursed Relic blocks items: matches.
- **Source**: [ivy-ashires: support] AShires, 2026-08-07, pre-patch.

### Be the one who enters the base
- **Claim**: To end, wait for your ultimate, then be the entry: fly around above them and cause chaos so your team can
  follow; drop the ult on the chosen target; back out and repeat if needed.
- **Reason**: someone has to go first; flying makes her hard to punish unless they have Knockdown or similar.
- **Applies when**: after mid boss, pushing high ground. **Does not apply when**: they have Knockdown.
- **Checkable facts**: Knockdown stun lasts longer on airborne targets: matches (`out/items.md`).
- **Source**: [ivy-ashires: support, spirit] AShires, 2026-08-07, pre-patch.

## Spirit Ivy

### Lane: be even, don't die
- **Claim**: He rushes Decay (calls it a meme); lane goal is to stay even and not die. Safer path: Monster Rounds,
  Extra Charge, Trophy Collector, Mystic Expansion, then Decay. Once your early spike lands, use cooldowns to pressure
  (Decay keeps them at half HP, or shove).
- **Reason**: few offensive options early; Decay gives pressure without needing kills.
- **Applies when**: spirit Ivy laning. **Does not apply when**: not stated.
- **Checkable facts**: Decay: damage over time based on current HP, non-lethal, -55% incoming healing, 12 s: matches.
  Extra Charge +1 charge (Thorns has charges): matches.
- **Source**: [ivy-ashires: spirit] AShires, 2026-08-07, pre-patch.

### Abandon an unwinnable lane for the map's boxes
- **Claim**: If the lane is lost early, leave it and collect the whole map's boxes, but only if the enemy laners are
  weak pushers (not McGinnis or Wraith).
- **Reason**: weak pushers can't punish the empty lane; the boxes equalize. The risk is dying before banking the bag
  (he carried 1,100 unsecured souls).
- **Applies when**: lost lane vs poor pushers. **Does not apply when**: enemy shoves hard.
- **Checkable facts**: crates first spawn 3:00 (338 on the map at 3:00): matches (`macro.md`). Dying drops
  unsecured souls as a bag: matches (`macro.md`, soul bag rule).
- **Source**: [ivy-ashires: spirit] AShires, 2026-08-07, pre-patch.

### Spirit Ivy is greedy: vacuum the map
- **Claim**: From 5 minutes, farm every wave, box and camp; missing one wave for four camps is worth it. Play your own
  game and only show up to necessary fights.
- **Reason**: more money = more one-shot; her AoE abilities and self-heal make camps easy.
- **Applies when**: spirit build, 5 to ~20 min. **Does not apply when**: support build.
- **Checkable facts**: camp values: medium camp 85 souls base, wave 4 troopers x 100 (+2/min): matches as data
  (`macro.md`); whether four camps beat one wave: [inferred] 4 x 85 = 340 vs 400 early, so only if camps are
  bigger/later. Camp sizes are [unknown] in our pages.
- **Source**: [ivy-ashires: spirit] AShires, 2026-08-07, pre-patch.

### Trophy Collector's NPC penalty doesn't hurt her
- **Claim**: At the first Rift he wants about 4K of spirit items, Trophy Collector and a 1,600 item (Healbane or
  Suppressor). Trophy Collector's NPC penalty doesn't matter.
- **Reason**: it only reduces weapon damage, and she farms with Thorns, Stone Form and Torment Pulse.
- **Applies when**: spirit Ivy. **Does not apply when**: not stated.
- **Checkable facts**: Trophy Collector: -15% weapon damage vs NPCs: matches (`out/items.md`).
- **Source**: [ivy-ashires: spirit] AShires, 2026-08-07, pre-patch.

### Online at max Stone Form + Echo Shard, then split push and hunt
- **Claim**: Spirit Ivy truly comes online with max Stone Form and Echo Shard (~20 min). Then stop farming and
  pressure: she split-pushes well, can take a Walker in front of an enemy, even a Shrine alone, as long as she
  doesn't die.
- **Reason**: two Stone Forms ignore Walker stomps and stun the Walker.
- **Applies when**: ~20 min, Echo Shard owned. **Does not apply when**: not stated.
- **Checkable facts**: Echo Shard resets the imbued ability: matches. Walker stomp 350 + 15% max HP with a 2 s stun:
  matches as data (`macro.md`); Stone Form ignoring it and stunning a Walker: not in our pages.
- **Source**: [ivy-ashires: spirit] AShires, 2026-08-07, pre-patch.

### Any pick after 20 minutes = mid boss
- **Claim**: After 20 minutes, turn any pick into a mid boss fight; her damage graph spikes there. Even if they grab
  the Rejuvenator through Stone Form, they lose it because they die.
- **Reason**: they must stand in the center of the pit, perfect for Thorns + double Stone Form.
- **Applies when**: spirit Ivy, after a pick. **Does not apply when**: not stated.
- **Checkable facts**: mid boss respawn 7/6/5 min: matches as context (`macro.md`).
- **Source**: [ivy-ashires: spirit] AShires, 2026-08-07, pre-patch.

### Hunt from the air; the 8 seconds after landing
- **Claim**: Most of her damage is in the 8 s after flight ends. Hunt like a sea bird: stay in flight, then dive and
  Stone Form when you see an opening. With the ult down, spend Thorns on things that can't move (base guardians,
  shrines, walkers, camps).
- **Reason**: the post-flight amp window; static targets take the full Thorns duration.
- **Applies when**: late game. **Does not apply when**: not stated.
- **Checkable facts**: 20% outgoing damage, 8 s buff duration: matches.
- **Source**: [ivy-ashires: spirit] AShires, 2026-08-07, pre-patch.

## General lessons (macro taught on a hero page)

### [general] Push a side wave to the Walker, then fly to the fight
- **Claim**: Always shove a side wave as hard as possible; once it reaches their Walker, fly to a fight elsewhere.
- **Reason**: an enemy must stay to answer the wave, so you arrive with at least one more player; better if you bring
  an ally with the ultimate's barrier, amp and silence.
- **Applies when**: mid/late game, a hero who can rotate fast. **Does not apply when**: not stated.
- **Checkable facts**: Walkers hit hard and tank (stomp 2 s stun; heavy resists): matches as data (`macro.md`).
- **Source**: [ivy-ashires: support, spirit] AShires, 2026-08-07, pre-patch.

### [general] Counter-buy after your breakpoint
- **Claim**: Reach one of your main breakpoints first, then counter-buy freely.
- **Reason**: core power comes first; flexible items after.
- **Applies when**: flexible heroes. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: [ivy-ashires: support] AShires, 2026-08-07, pre-patch.

## Where sources disagree

- Only one source on this page. Within it: max order differs by player (support build 4-2-3-1 vs AShires 3-1-4-2),
  and he takes Stone Form at level 1 "no matter what the build says" (so against many published builds).
- He says gun Ivy (another player's build) is "probably good" but does not play it; no source here argues for or
  against gun Ivy.

## Disagrees with the game files

- Stone Form heal after the first upgrade: source 13% of max HP; ours 6% + 6% = 12% (`ontology/heroes/ivy.md`).
- Stone Form 15 s cooldown "with two points": ours has the -25 s at T3, not T2 (`ontology/heroes/ivy.md`).
- Stone Form "2.5 s" circular stun: ours 0.75 s, 1.5 s at T2 (`ontology/heroes/ivy.md`).
- "Fastest fire rate, lowest bullet damage": ours 2nd of 45 and 40th of 45 (`ontology/heroes/ivy.md`).

## Bare recommendations

- Support 6.4K items: Superior Duration, Greater Expansion, and two of Echo Shard / Vortex Web / Lightning Scroll.
  [ivy-ashires: builds]
- Usual support start: Titanic Magazine, Tesla Bullets, Healing Nova. [ivy-ashires: builds]
- Late support combo: Vortex Web, Capacitor, Thorns, drop the bomb, Stone Form, Echo Shard, Stone Form, Thorns again.
  [ivy-ashires: builds]
- Builds by "piggy" (traditional support) and "Misushi" (Baboom build) as alternatives. [ivy-ashires: builds]
- "Debuff" support style: stack as many debuffs as possible on the gun. [ivy-ashires: support]
- Don't throw the game chasing Trophy Collector stacks. [ivy-ashires: spirit]
- Try to land Stone Form on enemies indoors or low to the ground. [ivy-ashires: spirit]
- Late, target whoever is most out of position; the open enemy base always has someone. [ivy-ashires: spirit]

## Gaps

- No gun Ivy coverage. No matchup list (which heroes are hard for Ivy) beyond the item answers above.
