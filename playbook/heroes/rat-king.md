# Rat King: playbook (opinion layer)

What written guides say about playing Rat King, paraphrased, with the reasons they give. This is opinion, not fact:
the facts live in `ontology/heroes/rat-king.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number
below is checked against those pages. Read each entry as "a guide writer thinks this, for this reason, under these
conditions"; weigh it, do not obey it. Sources: a games.gg guide by Abdalla [ratking-gamesgg] (dated 2026-11-26,
the patch day, and says its numbers match that update) and a Power Up Gaming guide by Emily-Maisy Milburn
[ratking-powerup] (2026-10-08, pre-patch). Neither author states a rank, and neither cites match data; both read as
editorial guides, not top-player advice. Rat King is a new hero (the games.gg guide says he arrived 2026-10-02 and
was changed in four updates since), so older advice ages fast.

Ability names: 1 = Scrap Grenade, 2 = Rat Swarm, 3 = Royal Pestments (the barrier), 4 = Rule, Ratannia! (the
banner ultimate).

## Concepts

- **Frontline / brawler**: a hero who stands at the front of the team, takes hits and fights at close-to-mid range.
- **Bullet Resist shred**: lowering an enemy's resistance to weapon damage so every bullet does more.
- **Kiting**: an enemy keeps moving away while shooting, so a short-range hero cannot reach them.
- **Proactive vs reactive defence**: using a barrier before the burst lands, versus after you are already low.
- **AP (ability points)**: points spent on upgrade tiers; the guides use 1 / 2 / 5 AP for T1 / T2 / T3.
- **Engage**: the move that starts a teamfight.
- **Lifesteal effectiveness**: a per-hero multiplier on lifesteal; Rat King's is below 1.

## Kit and skill order

### Rat Swarm shreds Bullet Resist, so shoot while the rats bite
- **Claim**: Rat Swarm is the centre of his damage: the rats lower the target's Bullet Resist with each bite, so
  the gun should be firing while they are attached. The T3 upgrade is the payoff of the whole gun plan.
- **Reason**: lower Bullet Resist makes every weapon shot hit harder; T3 adds damage and a second point of shred
  per bite, and more rats bite faster.
- **Applies when**: always; strongest when the target has used its dashes. **Does not apply when**: the target
  still has dashes and can shake the rats (see next entry).
- **Checkable facts**:
  - Cast range 50 m, 8 spirit damage per bite, 1 s bite interval per rat, up to 5 rats, 4 s debuff, 24 s
    cooldown, 1 charge: matches (`ontology/heroes/rat-king.md`).
  - 1% Bullet Resist reduction per bite at base: not in our pages (the tooltip says each bite reduces Bullet
    Resist; the base size is not on the card).
  - T1 +1 charge; T2 bigger swarm and +4 s debuff; T3 +8 damage and -1% more Bullet Resist per bite: matches.
- **Source**: [ratking-gamesgg: Rat Swarm], Abdalla, 2026-11-26, rank not stated; [ratking-powerup: why weapon],
  Emily-Maisy Milburn, 2026-10-08, rank not stated, pre-patch.

### Rats come off when the target dashes: swarm after their dashes are spent
- **Claim**: Do not throw Rat Swarm at a target who can escape at once; force or wait for their movement first,
  and count enemy dashes before using it in a 1v1.
- **Reason**: a ground or air dash (games.gg) or "certain movement abilities" (Power Up) shake attached rats.
- **Applies when**: duels and picks. **Does not apply when**: not stated.
- **Checkable facts**: dashing removes rats: not in our pages.
- **Source**: [ratking-gamesgg: Rat Swarm, teamfights], 2026-11-26; [ratking-powerup: abilities], 2026-10-08,
  pre-patch.

### Scrap Grenade is area control, not just damage
- **Claim**: Throw the grenade where the enemy will move (escape routes, chokepoints, objectives), not only at
  them; follow with melee or gun while the slow holds. It can be meleed to knock it away, by either team.
- **Reason**: it detonates several times with a slow, so it denies space and keeps landing on anyone who stays.
- **Applies when**: lane trades, chases, objective fights. **Does not apply when**: not stated.
- **Checkable facts**:
  - 3 detonations of 60 bullet damage, 8 m radius, 20% slow for 4 s, 26 s cooldown: matches.
  - Can be meleed to knock it away: matches (tooltip text). At least 0.25 s fuse after a melee: not in our pages.
  - T1 -8 s cooldown; T2 +60 detonation damage; T3 an extra bigger final detonation: matches (T3: 275 damage,
    14 m radius, 40% slow on the big blast).
- **Source**: [ratking-gamesgg: Scrap Grenade], 2026-11-26; [ratking-powerup: Scrap Grenade], 2026-10-08,
  pre-patch.

### Pop Royal Pestments before the burst, not after
- **Claim**: Use the barrier proactively, when the enemy is about to commit its damage; T2 is a big step and T3
  (a per-hit damage cap) can decide fights against burst lineups.
- **Reason**: the barrier is temporary and does not benefit from resists, so its value is all in timing; it scales
  from max health, which is also why he buys health.
- **Applies when**: before walking into a burst window. **Does not apply when**: not stated.
- **Checkable facts**:
  - Barrier = 15% of max health, 6 s, 15% bullet return chance, 22 s cooldown, does not benefit from resists:
    matches.
  - T1 +4 s duration: matches (our text also lists "+7 Rat Count", which the guide omits).
  - T2 -8 s cooldown and return chance to 35%: matches (15% + 20%).
  - T3 caps each hit at 250, plus 10% max health as barrier: matches.
  - "About 27% uptime at base" (6 s / 22 s): matches as arithmetic [inferred].
  - Since 2026-11-26 the cap also works against shotguns dealing over 250 in one shot: not in our pages.
- **Source**: [ratking-gamesgg: Royal Pestments, mistakes], 2026-11-26; [ratking-powerup: Royal Pestments],
  2026-10-08, pre-patch.

### Rule, Ratannia!: walk in with the aura, then slam
- **Claim**: Summon the banner from a distance and walk the team into the fight inside the aura; slam it only
  once the enemy is grouped or committed. If he is stunned or slept before placing it, the ultimate is lost.
- **Reason**: the move-speed and slow-immunity aura is active before the slam, so slow teammates keep up; the slam
  is the damage, knock-up and slow.
- **Applies when**: teamfights, objectives, chokepoints. **Does not apply when**: enemy stun or sleep is ready for
  him (the guide implies; it says dying before the slam wastes the ultimate).
- **Checkable facts**:
  - 180 s cooldown, allies within 20 m get +5 m/s, slow immunity and 15% damage reduction for 10 s: matches.
  - Slam 200 damage, 40% slow, flag lasts 12 s: matches. Knock-up and rats from the slam: not in our pages.
  - T1 -25 s and +2 m/s; T2 +5 s flag and +8 m radius; T3 +150 damage and +10% damage reduction: matches.
  - Interrupted by stun or sleep before placement: partly matches (the ultimate is flagged Channelled,
    `channels_and_interrupts.md`); what exactly interrupts it: not in our pages.
- **Source**: [ratking-gamesgg: ultimate, teamfights], 2026-11-26.

### The ultimate is area control first, damage second
- **Claim**: Do not treat the banner as a damage button; plant it where your team wants to fight (Mid-Boss,
  objectives, corridors, towers).
- **Reason**: its main value is the ally buffs and holding a space.
- **Applies when**: objective fights. **Does not apply when**: not stated.
- **Checkable facts**: ally buffs are the bulk of the card (move speed, slow immunity, damage reduction): matches.
- **Source**: [ratking-powerup: ultimate, objectives], 2026-10-08, pre-patch.

### Upgrade order
- **Claim** (games.gg): take every 1 AP early, then put 2 AP into Scrap Grenade and Rat Swarm, and do not leave
  Royal Pestments at 1 AP once enemy burst matters; ult upgrades when teamfights start. (Power Up): Rat Swarm
  first, then Grenade and Pestments, then keep investing in Swarm and Pestments; Pestments first if you are dying.
- **Reason**: Grenade and Swarm make the weapon items pay off; Pestments T2 is a big defensive step; ult T1 cuts
  25 s off the cooldown.
- **Applies when**: default. **Does not apply when**: struggling to survive (Pestments earlier).
- **Checkable facts**: tier costs 1/2/5: not in our pages as a file fact (assumed, `ontology/heroes/rat-king.md`
  section 6).
- **Source**: [ratking-gamesgg: upgrade priority], 2026-11-26; [ratking-powerup: upgrade order], 2026-10-08,
  pre-patch.

## Itemization

### Build Weapon and Vitality, not Spirit
- **Claim**: Even though Rat Swarm deals spirit damage, build mainly Weapon plus Vitality; full Spirit wastes his
  frontline kit.
- **Reason**: the swarm's Bullet Resist shred points at the gun; Royal Pestments scales with max health; his
  grenade and ultimate scale with weapon damage.
- **Applies when**: default build. **Does not apply when**: not stated.
- **Checkable facts**:
  - Damage profile is 100% gun at mid by our calculator ("Label: gun"), but ability damage that scales with weapon
    damage is not counted: matches as a lean, with that caveat.
  - Scrap Grenade and ultimate damage are weapon-scaled: matches.
  - Rat Swarm per-bite damage scales 0.08 x SP: matches (small).
- **Source**: [ratking-gamesgg: build, mistakes], 2026-11-26; [ratking-powerup: why weapon], 2026-10-08,
  pre-patch.

### Do not lean on lifesteal
- **Claim**: Do not plan around lifesteal items covering mistakes; build real health and defence.
- **Reason**: his bullet and spirit lifesteal work at 75% effectiveness.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**: HeroBulletLifestealEffectiveness 0.75 and HeroSpiritLifestealEffectiveness 0.75: matches.
- **Source**: [ratking-gamesgg: what kind of hero], 2026-11-26.

### High-Velocity Rounds first for his slow bullets
- **Claim**: Start with High-Velocity Rounds and upgrade it into Opening Rounds in lane.
- **Reason**: his bullets are slow, and shots must land while the enemy is slowed or carrying rats.
- **Applies when**: lane. **Does not apply when**: not stated.
- **Checkable facts**:
  - High-Velocity Rounds: +45% bullet velocity, +8% weapon damage, Weapon T1, 800; upgrades into Opening Rounds:
    matches (`out/items.md`).
  - Rat King has low base bullet velocity: not in our pages.
- **Source**: [ratking-gamesgg: early items], 2026-11-26; [ratking-powerup: items] lists it first, 2026-10-08,
  pre-patch.

### Extra Health into Fortitude because the barrier scales with health
- **Claim**: Buy Extra Health early and turn it into Fortitude before mid game.
- **Reason**: more max health raises both his survival and Royal Pestments' barrier.
- **Applies when**: default. **Does not apply when**: not stated.
- **Checkable facts**:
  - Extra Health +210 HP, upgrades into Fortitude (+375 HP, regen after 10 s without damage): matches.
  - Barrier is a % of max health: matches (15%, T3 +10%).
  - Base health 760, 13th of 45: matches "big" [inferred] (not given by the guide).
- **Source**: [ratking-gamesgg: early items, tip], 2026-11-26; [ratking-powerup: Fortitude], 2026-10-08,
  pre-patch.

### Fleetfoot and Slowing Bullets because he gets kited
- **Claim**: Fleetfoot and Slowing Bullets (into Weighted Shots) are mid-game core; movement does more than raw
  damage when you cannot reach the target.
- **Reason**: he is big and needs to stay close; kiting is his main problem.
- **Applies when**: mobile or ranged enemies. **Does not apply when**: not stated.
- **Checkable facts**:
  - Fleetfoot: +3 m/s and 40% slow resist for 5 s, 16 s cooldown: matches; it is Weapon T2, 1,600.
  - Slowing Bullets: build-up 24% slow, -20% dash distance, upgrades into Weighted Shots: matches.
  - Gun full damage only to 20 m with 2 pellets ("close range" lean): matches.
- **Source**: [ratking-gamesgg: mid core], 2026-11-26; [ratking-powerup: items, weaknesses], 2026-10-08,
  pre-patch.

### Dispel Magic in most games
- **Claim**: Dispel Magic (the guide also calls it Debuff Remover) is needed in "90% of games".
- **Reason**: removable debuffs decide fights, and he cannot afford to be locked down while his barrier is down.
- **Applies when**: removable debuffs on the enemy team. **Does not apply when**: the threat is a stun or an
  ultimate debuff (Dispel cannot be cast while stunned or slept and does not purge ultimates).
- **Checkable facts**:
  - Dispel Magic purges non-ultimate negative effects, 52 s cooldown, Vitality T3: matches.
  - "Debuff Remover": item not in current game files (renamed to Dispel Magic 2026-01-30,
    `removal_and_immunity.md`).
- **Source**: [ratking-gamesgg: mid core], 2026-11-26.

### Late picks by threat
- **Claim**: Colossus is the safe default; Siphon Bullets vs frontline-heavy teams; Plated Armor vs several gun
  heroes; Reactive Barrier into Indomitable vs single-target lockdown; Debuff Reducer into Unstoppable for
  sustained CC; Silencer and Inhibitor if no teammate has them.
- **Reason**: each answers one threat (gun damage, lockdown, sustain) as named.
- **Applies when**: late game, chosen by enemy comp. **Does not apply when**: not stated.
- **Checkable facts**:
  - Colossus (bullet and spirit resist 35%, nearby slow), Siphon Bullets (steals max HP), Plated Armor (30%
    deflect), Reactive Barrier into Indomitable (barrier on stun/sleep/silence), Debuff Reducer into
    Unstoppable, Silencer (silence build-up), Inhibitor (damage and healing reduction): all match as described
    (`out/items.md`).
- **Source**: [ratking-gamesgg: late game], 2026-11-26; [ratking-powerup: build], 2026-10-08, pre-patch.

### Range and duration on the banner, late
- **Claim**: Mystic Reach widens the banner for big objective fights; Duration Extender / Superior Duration
  stretch it very late; Greater Expansion or Ballistic Enchantment add range to Scrap Grenade.
- **Reason**: a bigger, longer aura covers more of a fight.
- **Applies when**: super-late, gun build already done. **Does not apply when**: not stated.
- **Checkable facts**:
  - Mystic Reach: item not in current game files (Mystic Expansion is the range imbue, Spirit T1).
  - Duration Extender (imbue, +22% duration) and Superior Duration (+28%): match. Whether they extend the
    banner's aura or flag: not in our pages.
  - Greater Expansion (+30% range) and Ballistic Enchantment (imbue, +22% range): match. Scrap Grenade has no
    range on its card, so what "range" adds to a thrown grenade: not in our pages.
- **Source**: [ratking-gamesgg: situational], 2026-11-26.

## Play style

### Never alone: he is a teamfight hero
- **Claim**: Do not push a lane alone; fight near the team, in tight spaces, around objectives; do not dive the
  backline, pressure whoever is in range.
- **Reason**: his weaknesses are kiting, long-range poke, open areas, heavy CC and isolation.
- **Applies when**: mid and late game. **Does not apply when**: not stated.
- **Checkable facts**: none.
- **Source**: [ratking-powerup: teamfight, playstyle, weaknesses], 2026-10-08, pre-patch.

### Lane: make them choose between damage and space
- **Claim**: Grenade to make movement awkward, swarm and shoot, hold position rather than chasing; if the enemy
  must choose between taking damage and giving up lane, you are winning.
- **Reason**: slow + shred + gun is the combo; chasing gives up position.
- **Applies when**: lane. **Does not apply when**: not stated.
- **Checkable facts**: none beyond the ability facts above.
- **Source**: [ratking-powerup: lane tips], 2026-10-08, pre-patch.

## Where sources disagree

- **Upgrade order.** games.gg puts 2 AP into Grenade and Swarm first; Power Up starts with Rat Swarm and then
  favours Swarm and Pestments over Grenade.
- **Dispel Magic.** games.gg calls it near-mandatory mid-game core; Power Up lists "Debuff Remover" only among
  late situational options.
- **Teamfight opener.** games.gg opens with the ultimate (walk in under the aura); Power Up's basic engage opens
  with Scrap Grenade and saves the ultimate for when the team commits. Its teamfight combo does start with the
  ultimate, so the two are close.

## Disagrees with the game files

- "Debuff Remover" (both guides): item not in current game files; it is now Dispel Magic (renamed 2026-01-30).
- "Mystic Reach" [ratking-gamesgg]: item not in current game files.
- "5.8 bullet damage per bullet" [ratking-gamesgg]: our page has 5.80 x 2 pellets per shot, so per shot it is
  double; the guide's number is per pellet.

## Bare recommendations

- Build list (games.gg): High-Velocity Rounds -> Opening Rounds, Monster Rounds -> Cultist Sacrifice, Extra Health
  -> Fortitude, Grit / Extra Regen if chipped; core Fleetfoot, Slowing Bullets -> Weighted Shots, Berserker, Dispel
  Magic, Fortitude; flex Counterspell, Heroic Aura. [ratking-gamesgg]
- Build list (Power Up): High-Velocity Rounds, Extra Regen, Monster Rounds, Opening Rounds, Fleetfoot, Slowing
  Bullets, Fortitude, Berserker, Siphon Bullets; also Sprint Boots, Enduring Speed, Titanic Magazine.
  [ratking-powerup]
- Combos: Grenade -> Swarm -> gun; Swarm -> gun -> Pestments when they turn on you; ult -> Grenade -> Swarm -> gun
  -> Pestments. [ratking-powerup]
- "Relatively approachable" for beginners; mastery is positioning. [ratking-powerup]
- The author adds he was "quite overpowered" at release and was nerfed. [ratking-powerup]

## Gaps

- Neither source gives a rank or match data; neither covers playing against Rat King.
- Whether dashes remove rats, and what interrupts the banner before placement, are not in our pages.
