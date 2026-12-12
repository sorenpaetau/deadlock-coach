# Bebop: playbook (opinion layer)

What written guides say about playing Bebop, paraphrased, with the reasons they give. This is opinion, not fact: the
facts live in `ontology/heroes/bebop.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number below is
checked against those pages. Read each entry as "a guide writer thinks this, for this reason, under these
conditions"; weigh it, do not obey it. Sources: a data-driven build page from dodge.gg [bebop-dodge] (2026-03-21) and
a games.gg item/synergy page by Abdalla [bebop-gamesgg] (2026-10-12, built on win-rate tables "as of the October 5,
2026 patch"). Both predate the 2026-11-26 patch, and neither author states a rank. Most of [bebop-gamesgg] is
win-rate and usage statistics: that is behaviour, not reasoning, and is kept in "Bare recommendations".

Ability names used here: 1 = Exploding Uppercut, 2 = Sticky Bomb, 3 = Grapple Arm (the guides call it "hook"),
4 = Hyper Beam (channelled ultimate).

## Concepts

- **Hook**: Grapple Arm, a skill shot that pulls the first character hit to Bebop.
- **Combo**: hook -> uppercut -> sticky bomb (-> gun), landed in a row on one target.
- **Pick**: killing one enemy out of position before a fight starts.
- **Zone / threat presence**: making enemies stay away from an area because an ability might hit them.
- **Channel**: an ability you keep casting; Hyper Beam is an 11 s channel that a stun can interrupt.
- **Cooldown reduction (CDR)**: items that shorten ability cooldowns (Compress / Superior / Transcendent Cooldown).
- **Synergy / counter by win rate**: how often Bebop wins with or against a hero in a site's match data.

## Kit and skill order

### Max Sticky Bomb first, Grapple Arm second, one point in Uppercut early
- **Claim**: Max Sticky Bomb first as the main damage; max the hook second; put one early point in Uppercut for the
  combo, then max it third; level Hyper Beam whenever possible.
- **Reason**: Sticky Bomb ranks raise damage and cut cooldown; hook ranks add range and cut cooldown; Uppercut's
  value at rank 1 is the displacement, its scaling is less urgent.
- **Applies when**: standard spirit Bebop. **Does not apply when**: not stated.
- **Checkable facts**:
  - Sticky Bomb ranks add damage and cut cooldown: matches in part (T1 -8 s cooldown, T2 +85 damage; T3 is move speed
    and 25% debuff resist on cast, not damage or cooldown). Base 85 damage, 18 s cooldown.
  - Hook ranks add range and cut cooldown: matches (T2 +30 m cast range, base 30 m; T3 -11.5 s cooldown, base 23 s).
    T1 is a 20% weapon damage amp on the hooked target for 6 s, which the source does not mention.
  - Uppercut "displacement and stun": displacement matches (knock back); stun: not in our pages (the card lists knock
    back, landing area damage 75 and a -14% fire rate slow, no stun).
- **Source**: [bebop-dodge: ability priority] Dodge.gg Team, 2026-03-21, rank not stated, pre-patch.

### The hook combo: hook, uppercut, bombs
- **Claim**: Landing the hook means a dead enemy; immediately uppercut and unload bombs. Missing it leaves Bebop
  exposed until it is back.
- **Reason**: the combo stacks his burst on one target; his cooldowns are long.
- **Applies when**: any fight. **Does not apply when**: against mobile heroes who dash out (see matchups).
- **Checkable facts**:
  - Grapple Arm pulls the first character hit: matches (also usable on allies).
  - Uppercut T3 resets the hook cooldown on hero hit and heals 18% missing health: matches (not mentioned by the
    source, but it changes how punishing a miss is late).
  - Sticky Bomb fuse is 3.5 s and cast range 6 m: matches; so the bomb lands after the pull, not instantly
    [inferred].
  - "Long cooldowns": not in our pages as a ranking (base cooldowns 22 / 18 / 23 s and ultimate 120 s; the hero page
    does not flag cooldown reduction as a lean for Bebop).
- **Source**: [bebop-dodge: overview, laning] 2026-03-21, pre-patch.

### Hyper Beam needs Unstoppable
- **Claim**: Unstoppable is essential late because it stops CC from interrupting Hyper Beam; with it, the beam is
  nearly impossible to shut down.
- **Reason**: Hyper Beam is a long channel and stuns break channels.
- **Applies when**: late game, enemies with stuns or Cursed Relic. **Does not apply when**: not stated (no source
  mentions enemies without interrupts).
- **Checkable facts**:
  - Hyper Beam is an 11 s channel: matches (`channels_and_interrupts.md` lists it as an ultimate worth buying an
    interrupt for).
  - Unstoppable gives immunity to stun, silence, sleep, root and disarm for 5.5 s, Vitality T4, 6,400: matches. Note
    the beam (11 s) outlasts Unstoppable (5.5 s) [inferred].
  - Stun interrupts channels: [inferred] in `channels_and_interrupts.md`, not an explicit game-file statement. Cursed
    Relic explicitly interrupts; whether Unstoppable blocks Cursed Relic: not in our pages.
- **Source**: [bebop-dodge: late game, ability priority] 2026-03-21, pre-patch.

### Bebop is tanky
- **Claim**: Tanky base stats let him frontline and soak pressure.
- **Reason**: base health.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**: matches (max health 830, 2nd of 45; +55 health per boon).
- **Source**: [bebop-dodge: strengths] 2026-03-21, pre-patch.

## Play style

### Lane by threat, not by raw trades
- **Claim**: In lane Bebop wins through the threat of the hook: enemies play scared around creeps even when it is on
  cooldown. Poke and last-hit with Sticky Bomb from range. Against melee divers, hook to peel; against ranged heroes,
  hook from unexpected angles around terrain.
- **Reason**: predictable hooks get dodged; respect for the hook gives free space.
- **Applies when**: laning. **Does not apply when**: not stated.
- **Checkable facts**: Sticky Bomb "from range": differs (cast range 6 m, the hero page flags it as a short-range
  damaging ability); hook range 30 m: matches.
- **Source**: [bebop-dodge: laning] 2026-03-21, pre-patch.

### Mid game: roam for hook angles; zone if no hook
- **Claim**: With Cold Front and Torment Pulse, the combo kills most squishy heroes; roam for overextended enemies,
  look for a hook on the enemy carry from behind your frontline, and if no hook appears, zone objectives with bombs
  and beam grouped enemies.
- **Reason**: one pick wins the fight.
- **Applies when**: mid game. **Does not apply when**: not stated.
- **Checkable facts**:
  - Cold Front: spirit damage plus slow: matches (95 +0.465 x SP, 48% slow, 4 s, Spirit T2, 1,600).
  - Torment Pulse: area spirit damage to the closest two enemies: matches (25 +0.23 x SP every 1.4 s, 9 m; Spirit T3,
    3,200), but it hits two enemies, so "punishes grouping" is limited [inferred].
- **Source**: [bebop-dodge: mid game] 2026-03-21, pre-patch.

### Don't hold the hook for the perfect target
- **Claim**: Use the hook; it creates pressure even when it does not land on a carry.
- **Reason**: unused cooldowns are wasted pressure.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: [bebop-gamesgg: common mistakes] Abdalla, 2026-10-12, rank not stated, pre-patch.

## Items

### Buy cooldown reduction
- **Claim**: Don't skip cooldown items: Compress Cooldown, Superior Cooldown, Transcendent Cooldown.
- **Reason**: Bebop's kit depends on ability uptime; the site's win rates for these items are above his average.
- **Applies when**: spirit Bebop. **Does not apply when**: not stated.
- **Checkable facts**:
  - Compress Cooldown 1,600, 18% on one imbued ability: matches (Spirit T2; it is an imbue, which the source omits).
  - Superior Cooldown 3,200, 20% ability CDR: matches (Spirit T3).
  - Transcendent Cooldown 6,400, 25% ability and item CDR: matches (Spirit T4).
  - Hyper Beam T1 is -20 s cooldown and Uppercut T1 -11 s: matches; how CDR items stack with these: not in our pages.
- **Source**: [bebop-gamesgg: items, common mistakes] Abdalla, 2026-10-12, pre-patch.

### Enduring Speed keeps you in hook range
- **Claim**: Enduring Speed helps Bebop stay in range to land hooks and chase.
- **Reason**: move speed; [bebop-gamesgg] adds rising usage.
- **Applies when**: mid game. **Does not apply when**: not stated.
- **Checkable facts**: matches (+2 m/s move speed, 25% slow resist; Vitality T2, 1,600; upgrades from Sprint Boots).
  Bebop's base move speed 6.45 m/s, 36th of 45: matches the need.
- **Source**: [bebop-dodge: mid game], [bebop-gamesgg: pro tips], pre-patch.

### Spirit Strike for spirit power and sustain on ability hits
- **Claim**: Spirit Strike gives extra spirit power and sustain when you land ability hits.
- **Reason**: stated only.
- **Applies when**: early. **Does not apply when**: not stated.
- **Checkable facts**: differs (Spirit Strike triggers on light/heavy melee against a hero: +40 spirit damage and
  -6% spirit resist for 6 s; no spirit power, no sustain, not on ability hits). Whether Uppercut counts as a melee
  attack for it: not in our pages.
- **Source**: [bebop-dodge: early game] 2026-03-21, pre-patch.

### Reactive Barrier for frontlining through burst
- **Claim**: Reactive Barrier activates when you take burst, letting you frontline.
- **Reason**: stated only.
- **Applies when**: mid. **Does not apply when**: not stated.
- **Checkable facts**: differs on the trigger (barrier 325 when you are stunned, chained, immobilized, slept or
  silenced; not on burst damage).
- **Source**: [bebop-dodge: mid game] 2026-03-21, pre-patch.

### Escalating Exposure makes sustained damage lethal
- **Claim**: Escalating Exposure's stacking spirit amp turns sustained damage lethal.
- **Reason**: Hyper Beam and bombs hit repeatedly.
- **Applies when**: late. **Does not apply when**: not stated.
- **Checkable facts**: matches (dealing spirit damage stacks 4.5% spirit amp per stack, up to 12 stacks, 12 s,
  0.7 s between stacks; a long beam keeps stacking it [inferred]).
- **Source**: [bebop-dodge: late game] 2026-03-21, pre-patch.

### Healbane when healing is common
- **Claim**: Consider Healbane in metas with a lot of healing.
- **Reason**: its usage and win rate are rising on the site.
- **Applies when**: enemy healing. **Does not apply when**: not stated.
- **Checkable facts**: matches (your spirit damage applies -35% incoming healing for 8 s, Vitality T2, 1,600).
- **Source**: [bebop-gamesgg: pro tips] Abdalla, 2026-10-12, pre-patch.

## Matchups and team

### Allies with follow-up CC
- **Claim**: Best teammates are heroes who follow a hook with their own CC (Dynamo, Kelvin) or area pressure on
  grouped enemies (Seven); Haze benefits because Bebop locks targets for her. Avoid Solomon, Sinclair, Mirage as
  partners (lowest combined win rates).
- **Reason**: a hook plus follow-up CC is a near-guaranteed kill. The "avoid" list has no reason beyond win rate.
- **Applies when**: drafting/coordination. **Does not apply when**: not stated.
- **Checkable facts**:
  - Dynamo has hard CC: matches (Singularity pulls and stuns, 2.75 s channel).
  - Kelvin has hard CC: partly (Frozen Shelter freezes enemies inside; his other CC is slows, no stun in our page).
- **Source**: [bebop-gamesgg: synergy] Abdalla, 2026-10-12, pre-patch.

### Favourable: Pocket, Ivy, Seven
- **Claim**: Pocket moves predictably, Ivy can't dodge hooks, and Seven's channel makes him a still target that
  Uppercut interrupts.
- **Reason**: easy hook targets.
- **Checkable facts**: Seven Storm Cloud is a 7 s channel: matches. Uppercut interrupting it: not in our pages
  (whether displacement interrupts channels is an open question in `channels_and_interrupts.md`).
- **Source**: [bebop-dodge: matchups] 2026-03-21, pre-patch.

### Unfavourable: Haze, Wraith, McGinnis
- **Claim**: Haze's mobility dodges hooks and she bursts Bebop in his cooldown gaps; Wraith outranges him; McGinnis's
  turrets zone him out of hook range.
- **Reason**: mobility and range beat a 30 m skill shot.
- **Checkable facts**: Haze Smoke Bomb gives invisibility and sprint speed: matches as mobility; Wraith out-ranging
  and turret zoning: not in our pages.
- **Source**: [bebop-dodge: matchups] 2026-03-21, pre-patch.

### Even: Abrams, Infernus, Viscous
- **Claim**: Abrams survives the combo; Infernus wins long fights with damage over time but loses short trades;
  Viscous's Goo Ball blocks the hook.
- **Checkable facts**: Goo Ball gives large bullet and spirit resist and stuns on impact: matches; blocking the hook:
  not in our pages.
- **Source**: [bebop-dodge: matchups] 2026-03-21, pre-patch.

## Where sources disagree

- **Counter list.** [bebop-dodge] lists Seven and Ivy as favourable; [bebop-gamesgg]'s win-rate table lists both
  among Bebop's five worst matchups (Seven 42.0%, Ivy 42.4%), and Ivy among his best partners at Phantom+.
- **Mirage.** [bebop-gamesgg] says Bebop beats Mirage (52.0%) but is bad alongside him (40.9%); not a contradiction,
  but no reason is given for either.
- **Core early items.** [bebop-dodge] early: Mystic Burst, Extra Health, Spirit Strike, Healing Rite;
  [bebop-gamesgg] most-bought: Mystic Burst, Spirit Strike, Sprint Boots, then Trophy Collector and Spirit Snatch.
- **Late items.** [bebop-dodge]: Unstoppable, Boundless Spirit, Escalating Exposure, Ethereal Shift;
  [bebop-gamesgg] by win rate: Mystic Reverb, Spirit Burn, Witchmail, Transcendent Cooldown.

## Disagrees with the game files

- Uppercut "stun": the card lists knock back and a fire-rate slow, no stun.
- Sticky Bomb "from range": cast range 6 m.
- Sticky Bomb ranks: T3 is move speed and debuff resist, not damage/cooldown.
- Spirit Strike: melee-triggered spirit damage and spirit resist shred; no spirit power, no sustain.
- Reactive Barrier: triggers on CC, not burst.

## Bare recommendations

- [bebop-dodge] build (by win rate): early Mystic Burst, Extra Health, Spirit Strike, Healing Rite; mid Cold Front,
  Torment Pulse, Reactive Barrier, Enduring Speed; late Unstoppable, Boundless Spirit, Escalating Exposure, Ethereal
  Shift.
- [bebop-gamesgg] by usage/win rate: Mystic Burst, Spirit Strike, Sprint Boots (T1, ~70% usage); Trophy Collector;
  Spirit Snatch; Superior Cooldown; Mystic Reverb (highest win rate, 55.95%), Spirit Burn, Witchmail; skip Mystic
  Expansion (lowest T1 spirit win rate). All prices and tiers quoted match `out/items.md`.
- [bebop-gamesgg] counters by win rate: worst vs Rat King (39.2%), Paige, Graves, Seven, Ivy; best vs Solomon (54.0%),
  The Doorman, Mirage, Paradox, Silver. Partners at Phantom+: Dynamo, Ivy, Kelvin, Haze, Vyper. Bebop overall 47.5%,
  "C tier", 19,040 matches.
- Ethereal Shift to survive after committing [bebop-dodge] (matches: 4 s invulnerable, cooldown 37 s).

## Gaps

- No source reasons about which enemy CC actually threatens Hyper Beam, or what to buy when Unstoppable is not
  enough (Unstoppable 5.5 s vs an 11 s beam).
- No gun-Bebop line, though his gun fires 11.9 shots/s (3rd of 45) and Uppercut T2 gives +30% weapon damage and
  double range for 9 s.
- No source is a top player; the win-rate tables predate the patch.
