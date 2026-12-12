# Apollo playbook

This page is **opinion**: how strong players say to play and itemize Apollo, paraphrased with the reasons they give
and checked against our facts (`ontology/heroes/apollo.md`, `out/items.md`, `ontology/mechanics/*.md`). Read each entry
as "a top Apollo argues X because Y; Y is (or is not) true in build 6913". Main source: [apollo-macro] (Cac2510_,
Rank #1 Apollo, a commented game, 2026-11-22, pre-patch). Short Apollo mentions come from [dew-macro] and
[lane-guide-paz]. General macro from the same video is on [../macro.md](../macro.md).

Ability names as the captions garble them: "repost" = **Riposte** (ability 2), "fullest/flawless advance" = **Flawless
Advance** (3), the long-range slash ult = **Itani Lo Sahn**. "Max two" = Riposte with all three upgrades.

## Concepts

- **Riposte**: Apollo's deflect: it blocks incoming ability and melee damage and lets him dash to the hero he deflected.
- **Fake parry / fake punch**: starting a melee motion to bait the enemy's parry (or Riposte-bait) before the real attack.
- **Solo lane / side lane**: taking a side lane alone after the Guardian falls, farming its waves and camps.
- **Spike**: see macro.md; here the 4,800-soul spirit investment step and the maxed Riposte.
- **Counter items**: items bought against specific enemy abilities (Counterspell, Debuff Reducer, Rebuttal, Bullet
  Resilience).
- **Tank build**: buying resist/health items instead of more damage.
- **Pit**: the mid boss arena.

## Draft and itemization

### Plan counter items from the enemy roster at load-in
- **Claim**: At the start, sort the enemy team into spirit-, gun- and melee-heavy and decide counter items then. Against
  a lineup with Abrams and Paige ultimates, plan Counterspell; against several CC sources (Abrams charge, Paige
  abilities), prefer Debuff Reducer over Dispel Magic.
- **Reason**: The CC comes from many separate abilities, so reducing all debuff durations beats a one-time removal.
- **Applies when / does not apply when**: Roster-dependent.
- **Checkable facts**:
  - Counterspell: next parry protects you from the damage and effects of enemy abilities and items, 23 s cooldown:
    matches (`out/items.md`). Whether it stops those two ultimates specifically: not in our pages.
  - Debuff Reducer: −25% duration of negative effects, T2 1,600: matches.
- **Source**: [apollo-macro].

### Rebuttal against melee heroes
- **Claim**: Pick up Rebuttal (even mid game) when the enemy has several punching heroes (Yamato, Abrams), and tell your
  team you have it.
- **Reason**: A parry against a melee hero heals you for the parried damage, returns it, and buffs your damage; good in
  small fights to catch someone out.
- **Applies when / does not apply when**: Only against melee-heavy comps.
- **Checkable facts**: Rebuttal: on a successful parry, heal 100% of damage parried, return it, +30% damage for 6 s;
  T1 800: matches (`out/items.md`).
- **Source**: [apollo-macro].

### Bullet Resilience against Venator's ultimate
- **Claim**: Buy Bullet Resilience so Venator's ultimate does not one-shot you.
- **Reason**: The threat is a burst of weapon damage.
- **Applies when / does not apply when**: Against a Venator with Ira Domini.
- **Checkable facts**: Bullet Resilience 35% bullet resist (+15% below 50% HP): matches. Ira Domini deals weapon damage:
  matches (`venator.md`); its final stake adds Pure damage and executes low-health enemies, which bullet resist does not
  reduce [inferred: pure damage].
- **Source**: [apollo-macro].

### Late game: go tanky (Spirit Resilience, Witchmail)
- **Claim**: Build Apollo toward tank late (Spirit Resilience, Witchmail) rather than more damage; soak damage and Riposte
  as many enemies as possible in team fights.
- **Reason**: Apollo falls off late and dies too fast if built for damage; tankiness keeps him casting. Witchmail is a
  big power spike at that point.
- **Applies when / does not apply when**: Late game; the source still did the second-most damage on his team this way.
- **Checkable facts**:
  - Spirit Resilience 30% spirit resist (+15% below 50% HP), T3: matches.
  - Witchmail: heavy spirit hits on you cut a random ability cooldown by 4 s; 22% spirit resist, +14 SP; T4 6,400:
    matches.
  - "Apollo falls off late": not in our pages. Our sheet shows his ability share stays ~52-53% from start to late and
    his gun is 22nd of 45 (`apollo.md`); it holds no comparison of late-game power across heroes.
- **Source**: [apollo-macro].

### The 4,800 spirit spike, then Spirit Snatch
- **Claim**: After the 4,800-soul spirit spike Apollo is strong enough to dive; with Spirit Snatch and a maxed Riposte
  he can 1v1 or 1v2 most heroes. Later he aims for the 4,800 gun spike, then counter or tank items.
- **Reason**: The investment bonus jumps at 4,800; Spirit Snatch adds spirit damage to his frequent melee and steals
  spirit resist and power.
- **Applies when / does not apply when**: Mid game.
- **Checkable facts**:
  - spirit investment at 4,800 spent: +38 (from +19 at 3,200): matches (`economy_and_slots.md`). Weapon at 4,800: +46.
  - Spirit Snatch: melee hits deal 50 (+0.84×SP) spirit damage, steal 12% spirit resist and 25 spirit power, T3 3,200:
    matches (`out/items.md`).
  - Maxed Riposte: cooldown 20 → 11 s, +100 damage, 75% lifesteal against the target for 13 s: in our pages (supports
    "really strong at max two"; not quoted by the source).
- **Source**: [apollo-macro].

## Laning

### Into a strong lane, play safe until Flawless Advance
- **Claim**: Against a strong duo (Venator with Paige's shield), clear the wave fast, avoid poke, and take no risky
  trades until Flawless Advance is unlocked.
- **Reason**: Paige's shield on Venator adds a lot of effective gun damage early; Apollo has less to trade with before
  his third ability.
- **Applies when / does not apply when**: Hard early lanes.
- **Checkable facts**: Paige Plot Armor is an ally barrier, cooldown 28 s (`paige.md`): in our pages. Flawless Advance
  cooldown 30 s, up to 3 lunges: in our pages (not claimed).
- **Source**: [apollo-macro].

### Fake the punch to bait parries
- **Claim**: Fake a punch (start the melee and cancel) to bait the enemy parry, especially near the enemy, then punch
  for real.
- **Reason**: Opponents know Apollo punches a lot, so they parry early; a baited parry leaves them open. It got him
  first blood and a double kill in a lane he expected to lose.
- **Applies when / does not apply when**: Any stage of the game.
- **Checkable facts**: none.
- **Source**: [apollo-macro].

### Ahead in lane: stay present and hit the tower
- **Claim**: With kill pressure and a soul lead (2.9k vs 2k), stay in lane, fight and damage the Guardian rather than
  leaving to box.
- **Reason**: Your presence stops the enemy from boxing to equalise; the deficit keeps growing as long as you don't die.
- **Applies when / does not apply when**: Only while you have the lead and kill pressure.
- **Checkable facts**: none.
- **Source**: [apollo-macro]. Contrasting view in macro.md "Where sources disagree".

### Lane enemies fear Riposte
- **Claim**: A Mina laning against Apollo does not want to interact with him: once he Ripostes, she can be one-shot.
  She plays safe until her own spike.
- **Reason**: Riposte turns her ability damage into a dash and burst onto her.
- **Applies when / does not apply when**: Ability-reliant lane opponents.
- **Checkable facts**: Riposte deflects incoming ability and melee damage and lets Apollo dash to the deflected hero:
  matches (`apollo.md`). Mina max HP 630, 45th of 45 (`mina.md`): in our pages (supports "one-shot").
- **Source**: [dew-macro] dew, 2026-12-09, rank not stated.

### Apollo lanes are ability lanes: watch the second-ability timer
- **Claim**: Know when you hit your second ability before the enemy and start the trade as it unlocks.
- **Reason**: In ability-focused lanes, one extra ability is a decisive edge.
- **Applies when / does not apply when**: Early lane.
- **Checkable facts**: second ability unlock at 500 souls earned: in our pages.
- **Source**: [lane-guide-paz] Paz, 2026-11-06, rank not stated, pre-patch (names Apollo as an example).

### Riposte through Paige's Bookwyrm flames
- **Claim**: Standing in Paige's dragon (Bookwyrm) flames for a moment lets you Riposte and dash to Paige from range.
  The source suspects it is a bug and uses it a lot.
- **Reason**: The flames deal ability damage, which Riposte deflects, and a deflection allows the dash to its source.
- **Applies when / does not apply when**: Against Paige; may be patched.
- **Checkable facts**: Riposte deflects ability damage and dashes to the deflected hero, cast range 35 m: matches
  (`apollo.md`). Bookwyrm is Paige's ability 1 (`paige.md`): matches. Whether ground flames count as a deflectable
  attack: not in our pages.
- **Source**: [apollo-macro].

## Mid game

### Take a solo side lane after the Guardian falls
- **Claim**: Once the lane is won, let the partner rotate to help other lanes and take the side lane alone: farm camps,
  take the wave, repeat; Apollo often takes that Walker early.
- **Reason**: The source considers Apollo's early 1v1 the best in the game, so he can hold a lane alone and draw one or
  two enemies, wasting their time.
- **Applies when / does not apply when**: The source says it may not apply to every game.
- **Checkable facts**: "best 1v1 in the game": not in our pages. Apollo move speed 7.2 m/s (7th of 45), 3 stamina
  (5th of 45): in our pages (supports a mobile solo laner; not claimed).
- **Source**: [apollo-macro].

### Don't farm deep on the enemy side when they are not showing
- **Claim**: Farming the enemy side of the map while their team is not visible got him jumped; farm your back camps
  instead.
- **Reason**: Missing enemies may be on you; far from your Walker you cannot get back.
- **Applies when / does not apply when**: When enemies are unaccounted for.
- **Checkable facts**: none.
- **Source**: [apollo-macro].

### Don't dive with a bag
- **Claim**: With a 1,000 bag, spend it before looking for a fight; a greedy dive under a Walker cost him the bag.
- **Reason**: Unsecured souls drop on death; the Walker stomp stuns.
- **Applies when / does not apply when**: Always.
- **Checkable facts**: unsecured souls drop as a bag on death: matches. Walker stomp 350 + 15% max HP and a 2 s stun:
  matches (`macro.md`).
- **Source**: [apollo-macro].

### Zone divers away from the mid boss pit
- **Claim**: When the mid boss spawns and your team is set to take it, stand in front of the enemy's divers (Yamato with
  her ultimate, Abrams) and stun them so they cannot reach the pit.
- **Reason**: Each enemy who gets into the pit can steal crystals (Kelvin dome, Abrams charge).
- **Applies when / does not apply when**: When your team has the boss and you can survive the zoning.
- **Checkable facts**: crystal gives up to 3 Rejuvenator credits, claimed by heavy melee: matches (`macro.md`).
- **Source**: [apollo-macro].

### Fake an attack to hide the mid boss
- **Claim**: When your team starts the mid boss, run at the enemy as if your team were coming for them.
- **Reason**: If nobody shows on the map, the enemy assumes you are at the boss; pressure elsewhere disguises it.
- **Applies when / does not apply when**: When you can survive the feint.
- **Checkable facts**: none.
- **Source**: [apollo-macro].

## Where sources disagree

- Staying in lane to hit the tower when ahead ([apollo-macro]) vs building an indirect lead first
  ([think-eternus-heresy], see macro.md).

## Disagrees with the game files

- None found. The source's item effects all match `out/items.md`; "Apollo falls off late" is not testable with our pages.

## Bare recommendations (no reason given)

- Take the healing snacks in the side lanes; the yellow lane's double snacks are especially good. [apollo-macro]
- Repost off a Shrine (Riposte its attack) is possible but hard. [apollo-macro]
- Wait for cooldowns before re-engaging after a pick. [apollo-macro]
