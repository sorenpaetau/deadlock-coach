# Infernus: playbook (opinion layer)

What written guides say about playing Infernus, paraphrased, with the reasons they give. This is opinion, not fact:
the facts live in `ontology/heroes/infernus.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number below
is checked against those pages. Read each entry as "a guide writer thinks this, for this reason, under these
conditions"; weigh it, do not obey it. Sources: a games.gg ability-and-items guide by Mostafa Salem
[infernus-gamesgg] (2026-12-01, after the 2026-11-26 patch; it names that patch's Napalm change) and a dodge.gg "best
build" page [infernus-dodge] (2026-03-21, pre-patch). Neither author states a rank.

[infernus-gamesgg] is the only post-patch hero guide in this batch and every ability number it gives matches the game
files. [infernus-dodge] gets the kit broadly right but several item descriptions wrong (see "Disagrees with the game
files").

Ability names used here: 1 = Napalm (cone, slow, damage-taken debuff), 2 = Flame Dash (dash with burning trail),
3 = Afterburn (passive burn from bullet hits), 4 = Concussive Combustion (delayed self-centred stun bomb).
[infernus-dodge] calls the top upgrade "tier 5" (5 points); that is our T3.

## Concepts

- **DoT (damage over time)**: damage that ticks after the hit; Infernus's burn.
- **Afterburn build-up**: bullet hits fill a meter on the target; when full, the target burns. Headshots fill it faster.
- **Amp / damage taken**: a debuff that makes the target take more damage from everyone (Napalm).
- **Trade**: an exchange of damage in lane; a long trade favours whoever has sustained damage.
- **Snowball**: turning an early lead into a bigger one.
- **Gank**: leaving your lane to attack another.
- **Imbue**: an item that boosts one chosen ability (Duration Extender).
- **Outgoing spirit damage reduction**: a debuff that makes the target's spirit damage weaker (Afterburn T2, Silencer).

## Kit and skill order

### Open with Napalm, then let the gun and burn work
- **Claim**: Start a fight or trade with Napalm, then shoot.
- **Reason**: Napalm's damage-taken bonus lasts 8 s and its slow holds the target, so everything after it (bullets,
  Afterburn ticks) hits harder.
- **Applies when**: any trade or gank. **Does not apply when**: not stated.
- **Checkable facts**:
  - 40 spirit damage, 28% slow for 4 s, +16% damage taken for 8 s, 20 m, 25 s cooldown: matches
    (`ontology/heroes/infernus.md`).
  - The 2026-11-26 change widening Napalm's starting radius: not in our pages.
- **Source**: [infernus-gamesgg: tips] Mostafa Salem, 2026-12-01, rank not stated; [infernus-dodge: laning]
  Dodge.gg Team, 2026-03-21, rank not stated, pre-patch.

### Stay on one target to keep Afterburn alive; aim for heads
- **Claim**: Keep steady fire on one target rather than spraying a group; land headshots to build the burn faster.
- **Reason**: the burn is short and each hit extends it, so constant fire on one enemy keeps it ticking; headshots
  fill the build-up faster.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**:
  - Burn 14 DPS for 3 s at base: matches.
  - +0.5 s per bullet, +1 s per headshot: matches (Extend Per Bullet 0.5, Per Headshot 1 s).
  - Headshots build it faster: matches (build-up 15.4% per headshot vs 8.1% per bullet).
  - Abilities refresh the burn to base duration (in the tooltip, not mentioned by either source): matches.
- **Source**: [infernus-gamesgg: abilities, tips] Mostafa Salem, 2026-12-01; [infernus-dodge: laning] Dodge.gg Team,
  2026-03-21, pre-patch.

### Max Afterburn, then Napalm; one early point in Flame Dash
- **Claim**: Max Afterburn first, Napalm second; one early point in Flame Dash for mobility, max it third; level the
  ultimate whenever possible.
- **Reason**: the burn from weapon hits is the base of his damage, and each Afterburn rank adds burn DPS and
  duration; Napalm upgrades add amp duration and lifesteal; Flame Dash's per-rank damage matters less than his DoT.
- **Applies when**: standard build. **Does not apply when**: not stated.
- **Checkable facts**:
  - Afterburn T1 +16 DPS and T3 +3 s max burn: matches. "Each rank" adds DPS or duration: differs (T2 adds neither;
    it is -35% outgoing spirit damage on burning enemies).
  - Napalm adds lifesteal: matches (T2 +20%).
  - Napalm raises amp duration: differs (source: longer amp; our page: T1 +1 charge, T3 +17% damage taken (16 -> 33%)
    and -33% healing; duration stays 8 s).
  - "One point in Flame Dash" = T1 -12 s cooldown: matches as the T1 value; dodge describes the first point as the
    dash itself, which every hero has unlocked from level 1 [inferred] (ability unlock order not in our pages).
- **Source**: [infernus-dodge: ability priority] Dodge.gg Team, 2026-03-21, pre-patch.

### Dash through enemies, not away
- **Claim**: Flame Dash through the target (gank order: Dash through, Napalm, then gun); hold forward for the long dash.
- **Reason**: the trail burns whoever stands in it, and the dash's slow resistance lets you get out of a slow after
  committing.
- **Applies when**: engaging or chasing. **Does not apply when**: you need to escape (then the trail is a deterrent at
  most) [inferred].
- **Checkable facts**:
  - Trail 30 DPS, 4 s, 4.5 m wide; 50% slow resistance; 3 s; 38 s cooldown: matches.
  - Hold forward to dash farther: matches (tooltip text).
  - T3 = 2 charges with 14 s recharge: matches.
- **Source**: [infernus-gamesgg: tips] Mostafa Salem, 2026-12-01; [infernus-dodge: mid game] Dodge.gg Team,
  2026-03-21, pre-patch.

### Farm the lane with Napalm and Flame Dash
- **Claim**: Use Napalm and Flame Dash on trooper waves.
- **Reason**: both hit groups.
- **Applies when**: laning, wave clear. **Does not apply when**: not stated.
- **Checkable facts**: Napalm is a 20 m spew and Flame Dash a 4.5 m-wide trail: matches (area shape of Napalm: not
  in our pages).
- **Source**: [infernus-gamesgg: tips] Mostafa Salem, 2026-12-01.

### Cast Concussive Combustion where enemies will still be
- **Claim**: Use the ultimate when enemies are locked into a fight or slowed by Napalm, not when they can walk out;
  in teamfights, Flame Dash into the backline, then cast it.
- **Reason**: it explodes 3.25 s after cast and cannot be stopped, so enemies who see it coming walk out of the blast.
- **Applies when**: grouped, committed or slowed enemies. **Does not apply when**: enemies are free to move.
- **Checkable facts**:
  - 3.25 s delay, 125 damage, 1.25 s stun, 12 m radius, 190 s cooldown: matches.
  - Cannot be interrupted once cast: matches (`channels_and_interrupts.md`).
  - T2 = -65 s cooldown and +100% lifesteal on the explosion: matches.
  - T3 stun "2 s" in a 22 m radius [infernus-dodge]: radius matches (12 + 10); stun differs (source 2 s; our page
    1.25 + 0.9 = 2.15 s). [infernus-gamesgg] gives +0.9 s, +10 m: matches.
- **Source**: [infernus-gamesgg: warning] Mostafa Salem, 2026-12-01; [infernus-dodge: mid game, late game] Dodge.gg
  Team, 2026-03-21, pre-patch.

### Afterburn T2 also weakens enemy items
- **Claim**: The T2 debuff is an outgoing spirit damage reduction, so it also cuts spirit damage from the burning
  enemy's items; with Silencer it stacks at a reduced rate.
- **Reason**: stated as a mechanic.
- **Applies when**: enemies with spirit burst; considering Silencer. **Does not apply when**: gun-only enemies.
- **Checkable facts**:
  - T2 = -35% spirit damage on burning enemies: matches.
  - Outgoing spirit damage reductions now apply to all spirit damage and stack with diminishing returns (Silencer +
    Afterburn T2 named): matches (`damage_and_stacking.md`, 2026-11-26).
  - Silencer -25% spirit damage: matches (Weapon T4).
- **Source**: [infernus-gamesgg: upgrade tiers] Mostafa Salem, 2026-12-01.

## Items

### Headshot Booster first
- **Claim**: First buy is Headshot Booster.
- **Reason**: headshots build Afterburn faster, so it speeds the burn and chunks enemies in lane.
- **Applies when**: laning. **Does not apply when**: not stated.
- **Checkable facts**:
  - Headshot Booster: +45 bonus damage on the next headshot, 9 s cooldown, Weapon T1 800: matches.
  - Headshots build Afterburn faster: matches (15.4% vs 8.1%), but that comes from headshots, not the item; whether
    the item's bonus adds build-up: not in our pages.
- **Source**: [infernus-dodge: early game, laning] Dodge.gg Team, 2026-03-21, pre-patch.

### Ammo and duration items feed the burn
- **Claim**: Popular buys mix spirit, ammo and duration: Extended Magazine and Titanic Magazine, Duration Extender
  into Superior Duration.
- **Reason**: bigger magazines mean longer uninterrupted fire (keeping Afterburn up); longer debuffs mean longer burns
  and Napalm.
- **Applies when**: the source's "most bought this month" list. **Does not apply when**: not stated.
- **Checkable facts**:
  - Extended Magazine +30% ammo (Weapon T1); Titanic Magazine +100% ammo (Weapon T2): matches.
  - Duration Extender +22% duration on one imbued ability; Superior Duration +28% on abilities and items: matches.
  - Clip 27 (11th of 45): matches as base context.
  - Whether ability duration items lengthen the Afterburn burn or Napalm's 8 s debuff: not in our pages.
- **Source**: [infernus-gamesgg: best items] Mostafa Salem, 2026-12-01.

### Toxic Bullets on top of Afterburn
- **Claim**: Toxic Bullets mid game.
- **Reason**: bleed (max-health damage) and healing reduction layered on the burn.
- **Applies when**: mid game, sustained gun fights. **Does not apply when**: not stated.
- **Checkable facts**: bleed 1.9% max health per second, -40% incoming healing, Weapon T3 3,200: matches.
- **Source**: [infernus-dodge: mid game] Dodge.gg Team, 2026-03-21, pre-patch; also listed by [infernus-gamesgg].

### Torment Pulse for close-range pressure
- **Claim**: Torment Pulse mid game.
- **Reason**: an area spirit pulse that stacks with the burn up close.
- **Applies when**: brawling range. **Does not apply when**: not stated.
- **Checkable facts**: 25 (+0.23 x SP) to the closest two enemies every 1.4 s in 9 m, +100 HP, Spirit T3 3,200: matches.
- **Source**: [infernus-dodge: mid game] Dodge.gg Team, 2026-03-21, pre-patch.

### Lifesteal sustain: Bullet Lifesteal into Leech (dodge) or Spirit Lifesteal (games.gg)
- **Claim**: Bullet Lifesteal is core sustain from constant weapon hits; Leech late makes him "nearly unkillable"
  together with Afterburn's lifesteal. games.gg lists Spirit Lifesteal after laning instead.
- **Reason**: constant hits feed lifesteal.
- **Applies when**: extended fights. **Does not apply when**: heavy anti-heal (not stated; Leech reduces enemy healing
  reduction).
- **Checkable facts**:
  - Bullet Lifesteal 15% (Vitality T2, 1,600); Spirit Lifesteal 15%; Leech 30% bullet + 30% spirit, reduces enemy
    healing reduction (Vitality T4, 6,400): matches.
  - "Afterburn's lifesteal": differs (our hero page: lifesteal comes from Napalm T2 (+20%) and the ultimate T2;
    Afterburn T2 is a spirit damage reduction. `healing_and_antiheal.md` has a loose row "Afterburn T2 / Napalm T2:
    lifesteal" that conflicts with the hero page).
  - His damage is about half abilities: matches (mid rotation share 56%, "hybrid"), so spirit lifesteal is not a
    worse fit than bullet lifesteal [inferred].
- **Source**: [infernus-dodge: mid game, late game] Dodge.gg Team, 2026-03-21, pre-patch; [infernus-gamesgg: best
  items] Mostafa Salem, 2026-12-01.

### Escalating Exposure late
- **Claim**: Escalating Exposure late game.
- **Reason**: every burn tick is spirit damage, so the stacking spirit amp builds fast on burned targets.
- **Applies when**: late game. **Does not apply when**: not stated.
- **Checkable facts**: 4.5% spirit amp per stack, 12 stacks, 12 s, one stack per 0.7 s (Spirit T4, 6,400): matches.
  Afterburn deals spirit damage: matches. "Exponentially" deadlier: differs in kind (stacks add linearly to 54%;
  capped by the 0.7 s stack cooldown).
- **Source**: [infernus-dodge: late game] Dodge.gg Team, 2026-03-21, pre-patch; also in [infernus-gamesgg].

### Unstoppable for engages
- **Claim**: Unstoppable late so CC cannot interrupt the ultimate or stop the engage.
- **Reason**: being stunned stops his dive.
- **Applies when**: heavy-CC enemies. **Does not apply when**: not stated.
- **Checkable facts**:
  - Unstoppable: immune to stun, silence, sleep, root, disarm for 5.5 s, 60 s cooldown: matches.
  - Needed to protect the ultimate: differs (Concussive Combustion "cannot be interrupted" once cast); its value is
    staying free during the dive before and after.
  - Cannot be used while stunned or slept: matches (not mentioned by the source; it must be pre-cast).
- **Source**: [infernus-dodge: late game] Dodge.gg Team, 2026-03-21, pre-patch.

### Reactive Barrier for Flame Dash engages
- **Claim**: Reactive Barrier mid game as burst protection when dashing into fights.
- **Reason**: he goes into the middle of the enemy team.
- **Applies when**: diving into CC. **Does not apply when**: not stated.
- **Checkable facts**: Reactive Barrier: 325 (+1.8 x SP) barrier when stunned, chained, immobilized, slept or
  silenced, 55 s cooldown: matches; it triggers on CC, not on raw burst damage (the source says "burst").
- **Source**: [infernus-dodge: mid game] Dodge.gg Team, 2026-03-21, pre-patch.

## Play style

### Lane bully who wins long trades; push and farm camps if they back off
- **Claim**: Infernus is an aggressive laner who wins extended trades; if the enemy backs off from the burn, push the
  wave and take camps; snowball the mid game with ganks.
- **Reason**: once the burn is ticking the opponent loses the trade even if he disengages.
- **Applies when**: laning. **Does not apply when**: shut down early (the source says he falls behind hard).
- **Checkable facts**:
  - Burn keeps ticking after disengage: matches (3 s base, up to 6 s with T3).
  - "Squishy without sustain" [infernus-dodge weaknesses]: differs (base health 785, 6th of 45).
  - "Lacks vertical mobility": not in our pages.
- **Source**: [infernus-dodge: laning, overview] Dodge.gg Team, 2026-03-21, pre-patch.

## Matchups

### dodge.gg matchup reasons
- **Claim**: Favourable vs Shiv (Napalm's slow stops a melee hero closing in), Mirage (can't sustain through the DoT),
  Holliday (Flame Dash dodges her engage). Even vs Abrams (he out-sustains short, burn wins long), Kelvin, Bebop (dodge
  his hook, punish a miss). Unfavourable vs Seven (AoE stun breaks the engage), Haze (out-bursts him close, too mobile
  to keep the burn up), Ivy (peel and healing undo the burn).
- **Reason**: as given per hero.
- **Applies when**: those heroes. **Does not apply when**: not stated.
- **Checkable facts**:
  - Seven has an area stun (Static Charge): matches (`ontology/heroes/seven.md`).
  - Haze mobility: matches (move speed 8.2, 1st of 45).
  - Bebop has a hook (Grapple Arm pulls the first target hit): matches.
  - Abrams has self-sustain (Siphon Life heals, Infernal Resilience regen): matches.
  - Ivy heals (Stone Form heals her; Kudzu replicates healing): matches.
  - Shiv "melee-focused": differs in part (his abilities include thrown Serrated Knives and a dash).
  - Kelvin "ice armor absorbs initial damage": differs (Kelvin's kit: Frost Grenade, Ice Path, Arctic Beam, Frozen
    Shelter dome; no armor ability).
  - Mirage "can't sustain": differs in part (Fire Scarabs steal life).
  - Holliday's engage (Spirit Lasso pull + stun): matches as her engage; whether Flame Dash dodges it: not in our pages.
- **Source**: [infernus-dodge: matchups] Dodge.gg Team, 2026-03-21, pre-patch.

## Where sources disagree

- **Sustain itemization.** [infernus-dodge] goes Bullet Lifesteal -> Leech; [infernus-gamesgg] lists Spirit
  Lifesteal. Both fit a hybrid damage profile.
- **Early items.** [infernus-dodge]: Headshot Booster, Extra Spirit, Healing Rite, Spirit Strike. [infernus-gamesgg]:
  Extra Spirit, Extended Magazine, Rapid Rounds. Only Extra Spirit is shared.
- **Late items.** Both have Boundless Spirit and Escalating Exposure; dodge adds Leech and Unstoppable, games.gg adds
  Superior Duration.
- **Ultimate T3 stun.** 2 s [infernus-dodge] vs +0.9 s (2.15 s total) [infernus-gamesgg]; the game files agree with
  games.gg.

## Disagrees with the game files

- [infernus-dodge] Napalm upgrades "increase the amp duration": our page has T3 raise the amount (+17%) and cut
  healing 33%; duration stays 8 s.
- [infernus-dodge] Afterburn "each rank increases DPS and max duration": T2 does neither (-35% enemy spirit damage).
- [infernus-dodge] Concussive Combustion T3 stun 2 s: our page 1.25 + 0.9 = 2.15 s.
- [infernus-dodge] Spirit Strike gives "spirit damage and healing on ability hits": `out/items.md` says it triggers on
  melee hits, deals spirit damage and lowers spirit resist 6%; no healing.
- [infernus-dodge] Afterburn has lifesteal (Leech entry): lifesteal is on Napalm T2 and the ultimate T2.
- [infernus-dodge] Unstoppable stops CC "interrupting" the ultimate: the ultimate cannot be interrupted anyway.
- [infernus-dodge] "Squishy": base health 785, 6th of 45.

## Bare recommendations

- [infernus-dodge] build: early Headshot Booster, Extra Spirit, Healing Rite, Spirit Strike; mid Torment Pulse, Toxic
  Bullets, Bullet Lifesteal, Reactive Barrier; late Boundless Spirit, Escalating Exposure, Leech, Unstoppable (all in
  current game files).
- [infernus-gamesgg] laning Extra Spirit, Extended Magazine, Rapid Rounds; after laning Improved Spirit, Spirit
  Lifesteal, Titanic Magazine, Duration Extender, Toxic Bullets; late Superior Duration, Escalating Exposure,
  Boundless Spirit (all in current game files).
- Stay aggressive: he wins by forcing fights, not playing safe. [infernus-dodge]

## Gaps

- No source explains what to change against anti-heal, Debuff Remover/Dispel on his burn, or high spirit resist.
- Whether duration items lengthen Afterburn or Napalm is not settled by our pages.
