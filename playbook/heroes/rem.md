# Rem: playbook (opinion layer)

What written guides say about playing Rem, paraphrased, with the reasons they give. This is opinion, not fact: the
facts live in `ontology/heroes/rem.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number below is
checked against those pages. Read each entry as "a guide writer thinks this, for this reason, under these
conditions"; weigh it, do not obey it. Sources: a data-driven build page from dodge.gg [rem-dodge] (2026-03-22) and a
games.gg guide by Nuwel [rem-gamesgg] (updated 2026-11-16). Both predate the 2026-11-26 patch, and neither author
states a rank. Neither is a top-player source; [rem-dodge]'s items are "highest win rate" picks from its own match
data, which is behaviour, not reasoning.

Ability names used here: 1 = Pillow Toss, 2 = Tag Along (attach to an ally), 3 = Lil Helpers, 4 = Naptime (the
channelled sleep ultimate).

## Concepts

- **Host**: the ally Rem is attached to with Tag Along. Rem moves with them and is knocked off under some conditions.
- **Helper assignment**: each Lil Helper is sent to one job: follow a hero (buff), follow a trooper (stronger wave),
  collect boxes/statues, do a Sinner's Sacrifice.
- **Peel**: pushing or stopping an enemy who is diving your backline.
- **Channel**: an ability you keep casting for a time; Naptime is a 1.9 s channel that enemies can try to interrupt.
- **Active-item support**: a build of items you press (barriers, heals, stuns) rather than passive stats.
- **Cooldown refund**: Pillow Toss hits take time off Rem's other cooldowns.
- **Anti-heal**: effects that cut the target's incoming healing (Decay, Healbane...).

## Kit and skill order

### Land Pillow Toss: every hit speeds up the rest of the kit
- **Claim**: Aim Pillow Toss carefully; a hit shortens your other cooldowns, a miss gives nothing. Choose the
  knockback direction so you push a diver off an ally rather than knocking an enemy out of your team's damage.
- **Reason**: the cooldown refund only triggers on a hit, and the knockback is strong enough to move a fight.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**:
  - Base damage 75, cooldown 25 s, 5 m radius: matches (Damage 75 +1.6 x SP, cooldown 25 s, radius 5 m).
  - Hits slow 45% decaying over 3 s: differs (source 45%; our page Fading Move Speed 36%, Debuff Duration 3 s).
  - A hit cuts other cooldowns by 4 s: differs (source 4 s; our page "Cooldown On Pillow Hit 5s").
  - T1 raises the refund to 7 s: differs (our page T1 is "AbilityCooldown -7", i.e. Pillow Toss's own cooldown
    25 -> 18 s as used in the hero page's rotation; nothing about the refund).
  - T2 applies -35% fire rate: matches (T2 -35% fire rate, also +2 m radius which the source omits).
  - T3 +1 charge and +100 damage: matches.
- **Source**: [rem-gamesgg: Pillow Toss] Nuwel, 2026-11-16, rank not stated, pre-patch.

### Tag Along: burst heal on missing health, then a regen
- **Claim**: Tag Along heals both Rem and the host by a share of missing health, then a short regen. It is better
  after damage has landed, but waiting until the host is nearly dead risks losing the attachment at once.
- **Reason**: the burst scales with missing health; a host who dies or gets stunned drops Rem.
- **Applies when**: choosing when to attach. **Does not apply when**: not stated.
- **Checkable facts**:
  - Burst 15% of missing health: matches (Missing Health Burst 15%, +0.03 x SP).
  - Regen 28 HP/s for 3 s: differs (source 28/s for 3 s; our page Health Restored 42/s, Regen Duration 2 s).
  - "A stun on your host can knock you off": differs (our page: knocked off only "if stunned by an ultimate
    ability"; `channels_and_interrupts.md` agrees).
  - Hop between allies to re-apply the heal, once per ally: matches (tooltip text) [rem-dodge].
- **Source**: [rem-gamesgg: Tag Along], [rem-dodge: overview], pre-patch, rank not stated.

### Tag Along T2 makes Rem an active-item support
- **Claim**: You can use items while attached, and the second Tag Along upgrade boosts item range, duration and
  barriers by 35% while attached, so it is a milestone for an active-item build (Rescue Beam, Guardian Ward, Divine
  Barrier...). The third upgrade gives spirit power while attached and shortly after, so raw spirit items matter less.
- **Reason**: the upgrade multiplies what your support items do; T3 already supplies a chunk of spirit power.
- **Applies when**: a support/active-item build. **Does not apply when**: a damage build ([rem-dodge] goes Extra
  Spirit -> Boundless Spirit, see disagreements).
- **Checkable facts**:
  - T2: +35% item range, duration and barrier effectiveness while napping: matches.
  - T3: spirit power while attached and after: matches (+15% spirit power and +35 spirit power, lasting 10 s after
    napping).
  - Guardian Ward / Divine Barrier give barriers that T2 would amplify: matches (barrier 250 and 600, `out/items.md`)
    [inferred that T2 applies to them].
- **Source**: [rem-gamesgg: Tag Along, late game] Nuwel, 2026-11-16, pre-patch.

### Lil Helpers: pick the job before sending one
- **Claim**: A Helper on an ally gives spirit resist and move speed for a short time; on a trooper it gives damage,
  resist and healing for a long time; Helpers can also collect boxes and statues, do Sinner's Sacrifices, take bridge
  buffs and even buy from a shop (through walls, including enemy shops). Do not send them all to resources before a
  fight: the hero buff or trooper pressure may be worth more.
- **Reason**: each assignment solves a different problem (fight, lane pressure, remote farm).
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**:
  - Hero buff 15% spirit resist, +3 m/s, 8 s: partly differs (spirit resist: source 15%, our page 12%; +3 m/s move
    speed and 8 s: match).
  - Trooper buff 35% damage/resist and 14 HP/s for 50 s: differs on two numbers (source 35% and 14/s; our page 30%
    and 8/s); 50 s matches.
  - T1 adds a Helper: matches (our page T1 also adds +1.5 m/s).
  - T2 raises the hero buff to 23% spirit resist and +4 m/s: differs (our page T2 = +1 Helper and +15% trooper
    damage/resist; the +15% spirit resist is on T3).
  - T3 adds two Helpers (total four) and trooper bonus 50%: differs (our page T3 = +1 Helper and +15% spirit resist;
    trooper bonus at max 30 + 15 = 45%); base Helper count: not in our pages.
  - Boxes and Sinner's Sacrifices: matches (tooltip). Bridge buffs, shop purchases, interacting through walls: not
    in our pages.
- **Source**: [rem-gamesgg: Lil Helpers, advanced] Nuwel, 2026-11-16, pre-patch; [rem-dodge: overview] agrees on
  boxes, sacrifices and following allies/troopers.

### Naptime: sleep through walls, then coordinate the wake-up
- **Claim**: Naptime channels a gaze through walls and floors; enemies in it are slowed, have shorter dashes and
  can't use movement abilities, then fall asleep and take damage on waking. Damage wakes them early, so don't shoot
  sleeping enemies without a plan; damage-over-time items shorten the window.
- **Reason**: sleep breaks on damage; a coordinated wake-up turns the sleep into a kill.
- **Applies when**: teamfights and objective fights. **Does not apply when**: not stated.
- **Checkable facts**:
  - 1.9 s channel, 24 m range: matches.
  - Cooldown 175 s: differs (source 175 s; our page 200 s, T3 -55 s).
  - Sleep up to 4.25 s: differs (source 4.25 s; our page 4 s base, +0.75 s at T2 = 4.75 s).
  - Sleep ends when enough damage is taken: matches (Sleep Damage Threshold 100, Min Sleep Time 0.5 s).
  - Final upgrade gives Unstoppable while channelling: matches (T3, plus 50% damage resist while channelling and
    -55 s cooldown).
  - Wakes with "heavy spirit damage": matches (Wake Damage 120 +1.6 x SP).
- **Source**: [rem-gamesgg: Naptime], [rem-dodge: overview], pre-patch.

### Skill order: two guides, two orders
- **Claim** ([rem-dodge]): ultimate whenever possible, then max Pillow Toss, then Tag Along, then Lil Helpers.
  **Claim** ([rem-gamesgg]): start with Lil Helpers and rush its second upgrade for lane pressure, then Tag Along's
  second upgrade before buying many active items; push Naptime's final upgrade earlier if your channels keep getting
  interrupted.
- **Reason**: [rem-dodge]: Pillow Toss's damage scaling and cooldown refund make it the strongest basic ability.
  [rem-gamesgg]: Helpers T2 for lane pressure (but see the T2 mismatch above), Tag Along T2 for item value, Naptime
  T3 for Unstoppable.
- **Applies when**: [rem-dodge] a damage/poke Rem; [rem-gamesgg] an active-item support Rem.
- **Checkable facts**:
  - Pillow Toss upgrades add damage and a charge: matches (T3 +100 damage, +1 charge); its "higher ranks mean more
    frequent casts" matches T1 (-7 s own cooldown).
  - Naptime T3 is the Unstoppable tier: matches.
  - Lil Helpers T2 gives the hero buff [rem-gamesgg table]: differs (T2 is the trooper buff in our page).
- **Source**: [rem-dodge: ability priority] 2026-03-22; [rem-gamesgg: upgrade priority] 2026-11-16; both pre-patch,
  rank not stated.

## Play style

### Rem is fragile: positioning decides everything
- **Claim**: Rem has very low base health, so positioning is critical; Tag Along and her buffs need allies nearby, so
  she is weak when isolated.
- **Reason**: low health; most of the kit targets allies.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**: very low base health: matches (650 HP, 43rd of 45). Low personal damage: partly differs (base
  burst DPS 64.0 is 11th of 45 and the hero page labels Rem "gun"; low ability damage is true: rotation 32% of mid
  damage).
- **Source**: [rem-dodge: weaknesses] 2026-03-22, pre-patch.

### Laning: Rem is not a passenger
- **Claim**: Rem's lane is stronger than expected: poke with Pillow Toss, put a Helper on an allied trooper (the
  healing one is a good first job), use your gun, Tag Along your partner after trades instead of backing, and send
  Helpers into risky box spots instead of walking there. Don't chase beyond your partner's reach.
- **Reason**: trooper pressure plus knockback poke; Helpers take the risk instead of Rem's fragile body.
- **Applies when**: laning with a partner. **Does not apply when**: solo lane (Tag Along needs an ally).
- **Checkable facts**:
  - Boxes spawn at 3:00: matches (`macro.md`, breakables first spawn 180 s).
  - Rem's gun is a real contributor early: matches (burst DPS 64.0, 11th of 45; full damage to 20 m, 6th of 45).
- **Source**: [rem-gamesgg: laning], [rem-dodge: early game], pre-patch.

### Mid game: follow the objective, not a farm route
- **Claim**: Rotate between nearby fights and denying enemy resources; send a Helper to Sinner's Sacrifice at 8:00
  when you can stay near your team; the next destination should follow the current objective.
- **Reason**: Helpers let Rem take resources without committing her body.
- **Applies when**: mid game. **Does not apply when**: not stated.
- **Checkable facts**: Sinner's Sacrifice spawns at 8:00: matches (`macro.md`, 8:00, 300 s respawn).
- **Source**: [rem-gamesgg: mid game] Nuwel, 2026-11-16, pre-patch.

### Teamfight sequence: prepare, disrupt, control, sustain, reassess
- **Claim**: Before a fight, put a Helper on the ally going in and pick a safe host; peel with Pillow Toss; cast
  Naptime when your team can follow up or to stop an engage; attach to a hurt ally who will survive the next exchange.
  Sleeping a single dangerous target is fine; don't waste Naptime on someone retreating out of reach.
- **Reason**: the ultimate's value is the follow-up; a one-target sleep can still save an ally.
- **Applies when**: teamfights. **Does not apply when**: not stated.
- **Checkable facts**: Naptime radius 19 m at 24 m range: matches (so a single-target cast is a choice, not forced).
- **Source**: [rem-gamesgg: team fight], pre-patch. [rem-dodge: late game] adds: cast through a wall from cover.

### Tag Along chain escapes
- **Claim**: To escape, attach to the ally moving toward safety, not simply the nearest or healthiest one, and stop
  chaining once safe.
- **Reason**: you go where your host goes.
- **Applies when**: retreating. **Does not apply when**: not stated.
- **Checkable facts**: Tag Along cast range 23 m, cooldown 40 s (T1 -8 s): matches; whether a hop to a second ally
  is limited by the cooldown: not in our pages.
- **Source**: [rem-gamesgg: advanced] Nuwel, 2026-11-16, pre-patch.

## Items

### Buy the missing answer before more damage
- **Claim**: Buy what the fight needs: Rescue Beam to save someone, Decay against heavy healing, Knockdown for extra
  control, Guardian Ward or Divine Barrier when protection is urgent. Anti-heal can beat another damage item.
- **Reason**: Rem's value is healing, control and actives; Tag Along T2 amplifies actives.
- **Applies when**: mid game. **Does not apply when**: not stated.
- **Checkable facts**:
  - Rescue Beam heals ally and self by % max health and can pull: matches (20%, pull once, cooldown 60 s, Vitality T3).
  - Decay cuts healing: matches (-55% incoming healing, 12 s, Spirit T3).
  - Knockdown stuns after 2 s: matches (0.5 s stun, Spirit T3).
  - Guardian Ward / Divine Barrier barriers: matches (250 / 600; Divine Barrier also removes non-stun debuffs).
- **Source**: [rem-gamesgg: mid game core] Nuwel, 2026-11-16, pre-patch.

### Extra Regen is a side purchase, not a step to Healing Booster
- **Claim**: Extra Regen does not upgrade into Healing Booster; buy it only when lane damage forces you out.
- **Reason**: it does not build toward anything.
- **Applies when**: laning. **Does not apply when**: not stated.
- **Checkable facts**: matches (Extra Regen lists no upgrade path; Healing Booster lists none "from" either;
  Healing Booster upgrades into Healing Tempo).
- **Source**: [rem-gamesgg: early game] Nuwel, 2026-11-16, pre-patch.

### Mystic Burst for poke
- **Claim**: Mystic Burst adds spirit damage to Pillow Toss, giving more lane poke than enemies expect.
- **Reason**: Pillow Toss is a damaging ability.
- **Applies when**: early. **Does not apply when**: not stated.
- **Checkable facts**: Mystic Burst adds 40 damage to abilities dealing more than 80: matches only with some spirit
  power (Pillow Toss base 75 < 80; it crosses 80 at about 3.2 spirit power, i.e. after a few boons or one spirit
  item) [inferred].
- **Source**: [rem-dodge: early game] 2026-03-22, pre-patch.

### Reactive Barrier keeps the Naptime channel alive
- **Claim**: Reactive Barrier is burst protection that keeps you alive long enough to channel Naptime when focused.
- **Reason**: stated as "burst protection".
- **Applies when**: mid game. **Does not apply when**: not stated.
- **Checkable facts**: differs on the trigger (Reactive Barrier gives a 325 barrier when you are stunned, chained,
  immobilized, slept or silenced, not on burst damage; Spirit/Weapon Shielding are the burst-triggered barriers).
- **Source**: [rem-dodge: mid game] 2026-03-22, pre-patch.

### Heroic Aura and Escalating Exposure buff the team
- **Claim**: Heroic Aura gives nearby allies damage and lifesteal; Escalating Exposure stacks a spirit amp that boosts
  the whole team's follow-up after Naptime.
- **Reason**: Rem is a team buffer.
- **Applies when**: mid/late. **Does not apply when**: not stated.
- **Checkable facts**:
  - Heroic Aura: differs (our page: Weapon T3, 3,200 souls, passive bullet resist 17% to nearby allies, active fire
    rate 26% and move speed; no lifesteal; source lists it at 1,600 / tier II).
  - Escalating Exposure: differs (the amp increases "your" spirit damage to the target, 4.5% per stack, 12 stacks;
    not the team's).
- **Source**: [rem-dodge: mid game, late game] 2026-03-22, pre-patch.

### Colossus makes Rem durable late
- **Claim**: Colossus gives a lot of health and debuff resistance, turning Rem into a durable anchor.
- **Reason**: stated as health and debuff resist.
- **Applies when**: late. **Does not apply when**: not stated.
- **Checkable facts**: health: matches (+25% base health); debuff resistance: differs (our page lists active 35%
  bullet and spirit resist and a nearby slow, no debuff resist).
- **Source**: [rem-dodge: late game] 2026-03-22, pre-patch.

## Matchups

### Favourable: Vindicta, McGinnis, Haze
- **Claim**: Naptime pierces walls to catch a sniping Vindicta and stops her ultimate; McGinnis is stationary while
  setting turrets; Naptime shuts down Haze's channelled ultimate "mid-Fixation".
- **Reason**: the gaze passes terrain and the sleep stops actions.
- **Applies when**: per matchup. **Does not apply when**: not stated.
- **Checkable facts**:
  - Gaze pierces walls: matches (tooltip).
  - Haze's ultimate is channelled: differs (Bullet Dance is not in the channel table of `channels_and_interrupts.md`;
    Fixation is Haze's ability 3, a bullet-stack passive, not her ultimate).
  - Vindicta's Assassinate is a scoped charge shot, not a channel: not in our pages whether sleep "interrupts" it.
  - McGinnis "stationary while setting up turrets": not in our pages.
- **Source**: [rem-dodge: matchups] 2026-03-22, pre-patch.

### Even: Dynamo, Seven, Ivy
- **Claim**: Dynamo's Singularity can pull Rem out of the channel; Seven's Storm Cloud is channelled so Naptime can
  stop it, but he can burst Rem first; Ivy's Air Drop can carry allies away from the gaze.
- **Reason**: whichever support lands the ultimate first wins.
- **Checkable facts**:
  - Singularity stuns and pulls: matches (Dynamo page; stun interrupts channels is [inferred] in
    `channels_and_interrupts.md`); Naptime T3 Unstoppable removes this.
  - Storm Cloud is a 7 s channel: matches.
  - Air Drop grabs an ally and flies: matches.
- **Source**: [rem-dodge: matchups] 2026-03-22, pre-patch.

### Unfavourable: Shiv, Lash, Pocket
- **Claim**: Shiv and Lash dive and kill Rem before Naptime lands; Pocket bursts her from range, his Enchanter's
  Satchel cleanses allies from the sleep, and he teleports out of the gaze.
- **Reason**: low health and a channel that can be dodged or punished.
- **Checkable facts**:
  - Shiv's knives bleed: matches (Serrated Knives).
  - Enchanter's Satchel cleanses allies: differs (our page: Pocket hides in his own suitcase, then deals damage; no
    ally cleanse).
  - Pocket teleport: matches (Flying Cloak lets him teleport to the cloak).
- **Source**: [rem-dodge: matchups] 2026-03-22, pre-patch.

## Where sources disagree

- **Skill order.** [rem-dodge] maxes Pillow Toss first and treats Lil Helpers as last; [rem-gamesgg] rushes Lil
  Helpers' second upgrade first and Tag Along T2 second. They describe different builds (poke/spirit vs active-item
  support).
- **Build direction.** [rem-dodge] (win-rate data) goes Extra Spirit -> Boundless Spirit and other raw spirit;
  [rem-gamesgg] says to keep extra spirit secondary because Tag Along T3 already supplies spirit power, and to buy
  weapon items early (High-Velocity Rounds, Opening Rounds).
- **Personal damage.** [rem-dodge] calls Rem low-damage; [rem-gamesgg] says to use the gun in lane. Our page backs
  the gun (burst DPS 11th of 45).

## Disagrees with the game files

- Pillow Toss slow: 45% (source) vs 36% (our page). Cooldown refund: 4 s vs 5 s. T1: "refund to 7 s" vs own
  cooldown -7 s.
- Tag Along regen: 28/s for 3 s vs 42/s for 2 s. Knock-off: any stun vs stun from an ultimate.
- Lil Helpers: hero spirit resist 15% vs 12%; trooper 35% and 14/s vs 30% and 8/s; T2/T3 contents swapped or
  different (see entry); max trooper bonus 50% vs 45%.
- Naptime: cooldown 175 s vs 200 s; sleep 4.25 s vs 4 s.
- Reactive Barrier triggers on CC, not burst. Heroic Aura is Weapon T3 at 3,200 with no lifesteal (source: 1,600,
  tier II). Escalating Exposure amps only your own spirit damage. Colossus gives no debuff resist.
- Haze's ultimate is not flagged channelled; Pocket's Satchel does not cleanse allies.

## Bare recommendations

- [rem-dodge] build (by win rate): early Healing Rite, Extra Spirit, Mystic Burst, Sprint Boots; mid Cold Front,
  Heroic Aura, Reactive Barrier, Bullet Lifesteal; late Boundless Spirit, Ethereal Shift, Escalating Exposure,
  Colossus.
- [rem-gamesgg] build: early High-Velocity Rounds, Opening Rounds, Sprint Boots, Healing Booster, Extra Charge,
  (Extra Regen); mid Rapid Recharge plus actives; late Cursed Relic, Echo Shard, Silencer; defensive picks Spirit
  Shielding, Weapon Shielding, Bullet Resilience, Cheat Death, Dispel Magic by matchup.
- Queue an item with right-click and send a Helper to the shop only when the purchase is ready. [rem-gamesgg]
- With four Helpers: one on a hero, one on a side-lane trooper, one on resources, one spare. [rem-gamesgg]
- Healing Rite for lane sustain [rem-dodge] (note: our page says Healing Rite is dispelled when you take damage from
  enemy players or objectives, so it does not heal through trades).

## Gaps

- No source gives a reason tied to the enemy comp for any item beyond "anti-heal vs healing".
- Bridge buffs, Helper shop purchases and interacting through walls are claimed but not in our pages; base Helper
  count is not in our pages.
- Neither guide is from a top player; the [rem-dodge] build is a win-rate aggregate from before the patch.
