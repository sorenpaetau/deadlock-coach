# Warden: playbook (opinion layer)

What written guides say about playing Warden, paraphrased, with the reasons they give. This is opinion, not fact: the
facts live in `ontology/heroes/warden.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number below is
checked against those pages. Read each entry as "a guide writer thinks this, for this reason, under these conditions";
weigh it, do not obey it. Sources: a games.gg guide [warden-gamesgg] (2026-12-01, after the 2026-11-26 patch; it says
its values match that update, and nearly all do), a data-driven build page from dodge.gg [warden-dodge] (2026-03-21,
pre-patch), and a Dignitas guide [warden-dignitas] (2025-01-05, nearly two years old, pre-patch) written with a player
it calls a top-5 Warden ("misclicked"). No author states their own rank.

**Trust warning.** [warden-dodge] describes Warden's kit wrongly in several places (a Last Stand "arena" that traps
enemies, a Willpower barrier for allies, a damage-over-time Flask); see "Disagrees with the game files". Its item and
positioning advice built on those descriptions is weak evidence. [warden-dignitas] has the right shape of the kit but
almost every number and the upgrade order are from an old patch.

Ability names used here: 1 = Alchemical Flask, 2 = Willpower, 3 = Binding Word, 4 = Last Stand (ultimate).

## Concepts

- **Binding Word / "jail" / "cage"**: Warden curses a target; if they do not get far enough away before the escape
  time runs out, they are damaged and immobilized. Players call it jailing.
- **Immobilize / root**: the target cannot move (it can still shoot unless also silenced or disarmed).
- **Channel**: a cast where the hero must stand and charge before the effect starts; Last Stand charges for 2 s.
- **Barrier**: temporary extra health that absorbs damage before health.
- **Stamina**: dash charges; escaping Binding Word usually costs stamina, and Flask T1 drains one.
- **Imbue**: an item applied to one chosen ability (Quicksilver Reload, Mercurial Magnum).
- **Gun Warden / spirit Warden**: builds that lean on weapon items or on spirit items. Warden's gun fire rate grows with
  spirit power, so the line is blurry.
- **Kite**: move away from an enemy while they cannot reach you, e.g. leave Last Stand's radius.
- **Parry**: a timed melee block; [warden-dignitas] uses it for Guardian (tower) hits.

## Kit and skill order

### First point in Alchemical Flask
- **Claim**: Most Warden players put their first ability point into Alchemical Flask.
- **Reason**: its slow and its cut to enemy weapon damage decide early lane trades.
- **Applies when**: laning. **Does not apply when**: not stated.
- **Checkable facts**:
  - Flask: 60 damage, 5.5 m radius, 16% slow for 3 s, -30% weapon damage for 7 s, 12 s cooldown: matches
    (`ontology/heroes/warden.md`).
  - Upgrades T1 -1 stamina, T2 +35 damage and a further -25% weapon damage, T3 -7 s cooldown, +2 m radius, -30% fire
    rate: matches.
- **Source**: [warden-gamesgg] Abdalla, 2026-12-01, rank not stated.

### Max order: Last Stand always, then Willpower, Binding Word, Flask
- **Claim**: Upgrade the ultimate whenever possible; max Willpower first among the rest for more barrier, Binding Word
  second for a longer immobilize, Flask last because it scales less.
- **Reason**: the ultimate is the game-changer; barrier keeps the team alive in trades; a longer root gives more
  follow-up.
- **Applies when**: the dodge.gg tank build. **Does not apply when**: see "Where sources disagree" (games.gg starts
  with Flask).
- **Checkable facts**:
  - Willpower upgrades add barrier: matches (T1 +50 barrier and +20% move speed; T3 improved barrier scaling).
  - Binding Word upgrades lengthen the immobilize: matches (T2 +0.75 s; base 1.75 s).
  - The reasoning rests on Willpower shielding the team: differs (our text: Warden gains the barrier himself; nothing
    about allies).
- **Source**: [warden-dodge] Dodge.gg Team, 2026-03-21, rank not stated, pre-patch.

### Flask before you shoot
- **Claim**: Throw the Flask at the start of a trade, then shoot.
- **Reason**: it lowers the target's weapon damage for 7 s, so their return fire is weaker for the whole trade.
- **Applies when**: trading with a gun hero. **Does not apply when**: the target deals mostly spirit damage
  [inferred: the debuff only cuts weapon damage].
- **Checkable facts**: -30% weapon damage for 7 s: matches (Weapon Debuff Duration 7 s).
- **Source**: [warden-gamesgg] 2026-12-01, rank not stated.

### Cast Binding Word when the target cannot run
- **Claim**: Use Binding Word when the target has spent stamina, is slowed by the Flask, or is boxed in by walls.
  [warden-dignitas] adds: Flask them when they dash (T1 drains a stamina charge) and the jail almost always lands.
- **Reason**: the target escapes simply by getting far enough away in time; take away their movement first.
- **Applies when**: always. **Does not apply when**: the target has Unstoppable or a movement ability up.
- **Checkable facts**:
  - Escape time 2.8 s, escape range 20 m, cast range 15 m, 110 damage, 1.75 s immobilize, 34 s cooldown: matches
    ([warden-gamesgg] values). [warden-dignitas] gives 120 damage (ours 110), 2.6 x SP (ours 2.44), 37 s cooldown
    (ours 34): differs.
  - Flask T1 drains 1 stamina: matches.
- **Source**: [warden-gamesgg] 2026-12-01, rank not stated; [warden-dignitas] 2025-01-05, rank not stated (credits a
  top-5 Warden), pre-patch.

### Follow Binding Word with your gun
- **Claim**: Shoot a jailed target straight away.
- **Reason**: from T1, trapped heroes take 20% more bullet damage from Warden for 5 s, so the immobilize is a kill
  window.
- **Applies when**: Binding Word T1 or higher. **Does not apply when**: not stated.
- **Checkable facts**:
  - T1 +20% bullet damage to trapped heroes for 5 s: matches. [warden-dignitas] puts this bonus at T3: differs (our
    T3 is -14 s cooldown and a silence until escape or immobilize).
- **Source**: [warden-gamesgg] 2026-12-01, rank not stated; [warden-dignitas] 2025-01-05, pre-patch.

### Willpower to engage (or rotate)
- **Claim**: Time Willpower for the engage: the barrier and speed help close the gap. From T2 it is up in most fights.
  [warden-dignitas] also uses it when rotating between lanes; [warden-dodge] pops it when the enemy winds up burst.
- **Reason**: speed to reach the target, barrier to survive the trade.
- **Applies when**: engaging. **Does not apply when**: not stated.
- **Checkable facts**:
  - 125 barrier, +20% move speed, 5 s, 40 s cooldown: matches.
  - Cooldown 16 s at T2: matches (40 - 24 = 16).
  - [warden-dignitas]: 42 s cooldown, +15% speed, a 150 HP spirit-only shield, T2 -19 s, T3 +200 shield and 3.9 x SP:
    differs on every number (ours 40 s, 20%, 125 general barrier, T2 -24 s, T3 +30% debuff resist and +2.1 x SP
    barrier scaling).
- **Source**: [warden-gamesgg] 2026-12-01; [warden-dignitas] 2025-01-05, pre-patch; [warden-dodge] 2026-03-21,
  pre-patch; all rank not stated.

### Start Last Stand safely
- **Claim**: The 2 s channel comes before any damage and only T3 makes Warden Unstoppable while channelling, so before
  T3 start it near cover or after the enemy has used their crowd control. [warden-dignitas]: hide behind corners or
  veils if you keep getting shot or stunned out of it.
- **Reason**: a stun during the channel wastes the ultimate.
- **Applies when**: before Last Stand T3. **Does not apply when**: T3 (Unstoppable while channelling) or you own
  Unstoppable ([warden-dodge] pops Unstoppable before engaging).
- **Checkable facts**:
  - 2 s charge, then pulses: matches (text "after charging for 2s").
  - T3 Unstoppable and +30% resists while channelling: matches (T3 `UnstoppableCastDelay 1`, +30% bullet and spirit
    resist).
  - Base resists while channelling: 50% bullet and spirit: matches ([warden-gamesgg]); [warden-dignitas] says 30%:
    differs.
  - Being stunned out of the channel cuts the cooldown to 20 s ([warden-dignitas]): not in our pages.
- **Source**: [warden-gamesgg] 2026-12-01; [warden-dignitas] 2025-01-05, pre-patch; [warden-dodge] 2026-03-21,
  pre-patch; all rank not stated.

### Hit heroes with Last Stand, not minions
- **Claim**: Aim the ultimate so it hits several enemy heroes at once.
- **Reason**: its heal comes mostly from damage to heroes.
- **Applies when**: always. **Does not apply when**: [warden-dignitas] suggests it in lane under the enemy Guardian to
  leech from minions, the tower and the laner (see "Where sources disagree").
- **Checkable facts**:
  - Lifesteal from heroes is much higher than from non-heroes: matches (70% vs 15% base; T2 +20% hero lifesteal).
  - [warden-gamesgg] says 90% from heroes at base: differs (ours 70% base, 90% only with T2). Dated after the patch;
    content may predate build 6913.
  - Last Stand 70 damage per second, 12 m radius ([warden-gamesgg]): differs (ours 65/s, 11 m). T2 +50/s
    ([warden-gamesgg]): differs (ours +40/s). 6 s duration, 0.5 s pulses, 180 s cooldown, T1 +4 m, T3 +4 s: matches.
- **Source**: [warden-gamesgg] 2026-12-01, rank not stated.

## Play style and builds

### Gun Warden: build around the gun
- **Claim**: In November 2026 Warden players mostly build around his gun: High-Velocity Rounds and Opening Rounds in
  lane, Quicksilver Reload and Titanic Magazine mid, Mercurial Magnum and Spiritual Overflow late.
- **Reason**: not given beyond popularity (a behaviour signal, not a reason). Our pages suggest why it works: his
  gun's fire rate scales with spirit power, and Quicksilver/Mercurial reload the gun on cast [inferred].
- **Applies when**: default per the site's data. **Does not apply when**: not stated.
- **Checkable facts**:
  - All six items exist: matches (High-Velocity Rounds W1, Opening Rounds W2, Titanic Magazine W2, Quicksilver Reload
    S2 imbue, Mercurial Magnum S4 imbue, Spiritual Overflow W4).
  - Our hero page labels Warden "spirit" (abilities are 67% of his mid damage profile): differs in emphasis from "builds
    mostly around his gun"; the item list is in fact hybrid (two spirit imbues, Spiritual Overflow gives spirit power).
- **Source**: [warden-gamesgg] 2026-12-01, rank not stated.

### Spirit or gun, Warden wants cooldowns, duration and speed
- **Claim**: Warden can be built gun or spirit (the guide follows a spirit build); either way he likes cooldown
  reduction, duration, speed and spirit items.
- **Reason**: more casts of his abilities, and nobody escapes his reach.
- **Applies when**: either build. **Does not apply when**: not stated.
- **Checkable facts**:
  - Ultimate cooldown is long: matches (180 s, 13th longest of 45; kit lean "cooldown reduction (ultimate)").
  - Last Stand lasts 6 s: matches (kit lean "ability duration").
  - Spirit power raises his gun's fire rate: matches (FireRate +0.21 per SP); [warden-dignitas] says 0.22: differs.
- **Source**: [warden-dignitas] 2025-01-05, rank not stated (credits a top-5 Warden), pre-patch.

### Weak gun early, so buy velocity and melee creeps
- **Claim**: His gun starts weak (slow projectiles) and scales later; a bullet-velocity item helps in lane, and you
  can melee creeps instead of shooting.
- **Reason**: slow bullets are hard to land; the gun improves with spirit power.
- **Applies when**: laning. **Does not apply when**: not stated.
- **Checkable facts**:
  - "Weak gun": differs as base numbers (burst DPS 66.1, 8th of 45; sustained 40.0, 12th of 45). Bullet speed: not
    in our pages.
  - The item named, "High-Velocity Mag": item not in current game files (the current T1 bullet-velocity item is
    High-Velocity Rounds: +45% bullet velocity, +8% weapon damage [inferred as the successor]).
- **Source**: [warden-dignitas] 2025-01-05, pre-patch.

### Quicksilver Reload imbued on the Flask
- **Claim**: Imbue Quicksilver Reload on the Flask; the Flask is also good for farming jungle camps.
- **Reason**: the Flask gains damage and its cast reloads your gun.
- **Applies when**: early-mid game. **Does not apply when**: not stated.
- **Checkable facts**: Quicksilver Reload charges bonus spirit damage on the imbued ability and reloads 100% of
  bullets on use: matches (Spirit T2, 1,600). Flask 12 s cooldown, 5.5 m radius: matches.
- **Source**: [warden-dignitas] 2025-01-05, pre-patch. ([warden-gamesgg] also lists Quicksilver Reload as a mid-game
  buy.)

### Tank Warden: health, sustain, Colossus
- **Claim**: Extra Health, Melee Lifesteal, Sprint Boots and Healing Rite early; Enduring Speed, Heroic Aura, Reactive
  Barrier, Bullet Lifesteal mid; Colossus, Unstoppable, Leech, Metal Skin late. Colossus and Metal Skin together make
  him very hard to kill inside his ultimate.
- **Reason**: he is a front-liner who absorbs damage; Unstoppable lets him cast the ultimate through CC.
- **Applies when**: the dodge.gg tank build. **Does not apply when**: not stated.
- **Checkable facts**:
  - Colossus: +25% base health, 35% bullet and spirit resist active: matches (Vitality T4, 6,400).
  - Metal Skin: bullet immunity 5 s: matches (Vitality T3, 3,200).
  - Unstoppable blocks stun and silence: matches (Vitality T4, 6,400).
  - Heroic Aura "boosts nearby allies' damage": partly matches (passive 17% bullet resist to allies; active +26% fire
    rate and move speed to allies); listed at 1,600, Tier II: differs (Weapon T3, 3,200).
  - Reactive Barrier "triggers when enemies focus you": differs (it triggers when you are stunned, chained,
    immobilized, slept or silenced: 325 barrier, 55 s cooldown; Vitality T2, 1,600).
  - Enduring Speed gives permanent move speed: matches (+2 m/s, 25% slow resist; Vitality T2, 1,600).
  - Extra Health, Melee Lifesteal, Sprint Boots, Healing Rite at 800; Bullet Lifesteal at 1,600; Leech 6,400:
    matches.
- **Source**: [warden-dodge] 2026-03-21, rank not stated, pre-patch.

### Laning: be aggressive into melee lanes
- **Claim**: Play aggressively into melee lanes; Flask the wave to zone the enemy while you last-hit; Binding Word an
  enemy who commits to a melee trade.
- **Reason**: his durability and sustain win long trades; the root gives free damage to you and your partner.
- **Applies when**: laning. **Does not apply when**: not stated.
- **Checkable facts**: Warden base health 765 (12th of 45) and growth +67 per boon: matches as "durable" (kit lean
  "high base health").
- **Source**: [warden-dodge] 2026-03-21, pre-patch.

### Use Last Stand even when low, and to win 1v1s and objectives
- **Claim**: Don't be afraid to use the ultimate when a little low, or to win a 1v1, especially if it gets a Walker
  or the Mid-Boss. In lane you can charge it around a corner, then go under the enemy Guardian and parry its shot,
  leeching from minions, tower and the laner.
- **Reason**: the ultimate heals him for most of the damage it deals, so it turns fights.
- **Applies when**: the ultimate is up. **Does not apply when**: not stated.
- **Checkable facts**:
  - Heals from damage dealt: matches (70% hero, 15% non-hero). [warden-dignitas] says 80% and 20%: differs.
  - Damage numbers in [warden-dignitas] (90 per 0.5 s pulse, 1.4 x SP, 13 m, 140 s cooldown, T1 +3 m, T2 +70 per
    pulse and -35 s, T3 +2.5 s and 50% resists): differs from ours (65/s, 1.3 x SP, 11 m, 180 s; T1 +4 m; T2 +40/s,
    -40 s, +20% hero lifesteal; T3 +4 s, Unstoppable, +30% resists).
  - Whether Guardian damage can be parried and whether lifesteal works on Guardians: not in our pages.
- **Source**: [warden-dignitas] 2025-01-05, pre-patch.

### Majestic Leap into the ultimate
- **Claim**: With Majestic Leap, cast it before the ultimate so you channel while flying in; jump pads do the same.
- **Reason**: the channel happens on the way into the middle of the fight.
- **Applies when**: Majestic Leap owned. **Does not apply when**: not stated.
- **Checkable facts**:
  - Majestic Leap launches you up with a barrier: matches (200 +12/boon barrier, 45 s cooldown; Vitality T3, 3,200).
  - That Last Stand can be channelled in the air: not in our pages.
- **Source**: [warden-dignitas] 2025-01-05, pre-patch.

### Slowing Hex against mobile heroes
- **Claim**: Against mobility heroes like Pocket and Mirage, Slowing Hex is often a must-buy.
- **Reason**: it stops them escaping Binding Word.
- **Applies when**: mobile enemies. **Does not apply when**: not stated.
- **Checkable facts**: Slowing Hex slows 16%, -26% dash distance and silences movement items and abilities for 3.5 s:
  matches (Spirit T2, 1,600).
- **Source**: [warden-dignitas] 2025-01-05, pre-patch.

### Teamfight opener
- **Claim**: Engage, ultimate to catch the enemy, Willpower, then Binding Word their carry; save the ultimate for
  fights where both teams are committed; Binding Word the carry before the fight starts.
- **Reason**: a rooted carry dies; committed enemies cannot leave.
- **Applies when**: late teamfights. **Does not apply when**: not stated.
- **Checkable facts**: the "trap" premise: differs (our Last Stand text has damage pulses and lifesteal, no trap or
  slow). Binding Word immobilize: matches.
- **Source**: [warden-dodge] 2026-03-21, pre-patch.

## Playing against Warden

### Extra Stamina, Debuff Reducer, and kite the ultimate
- **Claim**: Buy Extra Stamina (often in builds anyway) and Debuff Reducer/Remover; one well-timed jump escapes
  Binding Word. Most important: when he starts channelling, run as far from him as you can. Stuns and slows applied
  from range also work.
- **Reason**: Binding Word is escaped by distance and his ultimate has a fixed radius; the debuffs on Flask and
  Binding Word can be shortened.
- **Applies when**: facing Warden. **Does not apply when**: not stated.
- **Checkable facts**:
  - Extra Stamina: +1 stamina, +12% stamina recovery: matches (Vitality T1, 800).
  - Debuff Reducer: 25% debuff resist: matches (Vitality T2, 1,600). "Debuff Remover": item not in current game files.
  - Last Stand radius 11 m (15 m at T1): matches as a number to kite out of.
  - Dispel Magic vs Binding Word: Binding Word is ability 3, so non-ultimate [inferred]; our `effects.md` tags it
    "(ult)" (see "Disagrees with the game files").
- **Source**: [warden-dignitas] 2025-01-05, pre-patch.

## Where sources disagree

- **First ability.** [warden-gamesgg]: first point in Flask. [warden-dodge]: max Willpower first, Flask last.
- **Build direction.** [warden-gamesgg]: gun items (High-Velocity Rounds, Opening Rounds, Titanic Magazine, Mercurial
  Magnum...). [warden-dodge]: tank items (Extra Health, Colossus, Leech, Metal Skin). [warden-dignitas]: a spirit
  build with cooldown and duration, plus a gun variant.
- **What the ultimate is for.** [warden-dodge]: area control that traps enemies (wrong per our pages).
  [warden-gamesgg] and [warden-dignitas]: damage pulses that heal Warden, so hit heroes and use it to win fights.
- **Last Stand into minions and towers.** [warden-dignitas] leeches from minions and the Guardian in lane;
  [warden-gamesgg] says the heal comes mostly from heroes. Both fit our numbers (15% vs 70%); the lane trick is about
  survival, not big healing.

## Disagrees with the game files

- [warden-dodge] Last Stand "creates an arena that traps all enemies inside and applies a heavy slow": our text is a
  2 s charge then damage pulses that heal Warden; no trap, no slow.
- [warden-dodge] Willpower "barrier for Warden and nearby allies": our text gives the barrier to Warden only.
- [warden-dodge] Alchemical Flask as a "lingering AoE ... spirit damage over time": our card is a one-hit 60 damage,
  16% slow for 3 s and -30% weapon damage for 7 s.
- [warden-dodge] Heroic Aura at 1,600 (Tier II); `out/items.md` 3,200, Weapon T3. Reactive Barrier described as
  triggering when focused; it triggers on stun/chain/immobilize/sleep/silence.
- [warden-gamesgg] (dated after the patch, content may predate build 6913): Last Stand 70 DPS (ours 65), 12 m (ours
  11 m), 90% hero lifesteal at base (ours 70%, 90% with T2), T2 +50 DPS (ours +40). Its 26 Nov note "lifesteal 75% ->
  90%" does not match our 70% base either. Every other Warden number in it matches.
- [warden-dignitas] (2025): Flask 65 damage, 0.8 x SP (ours 60, 0.63), slow and weapon-debuff durations swapped (it
  says slow 7 s and weapon 3 s by its own sentence order; ours slow 3 s, weapon 7 s), T2 +50 (ours +35), T3 -6.5 s and
  35% fire rate slow (ours -7 s, 30%); Willpower 42 s, +15%, 150 spirit-only shield (ours 40 s, 20%, 125 barrier), T2
  -19 s (ours -24 s), T3 +200 shield (ours +30% debuff resist, better scaling); Binding Word 120 damage, 37 s, upgrades
  T1 +1 s root / T2 -19 s / T3 +20% bullet damage (ours T1 +20% bullet damage, T2 +0.75 s, T3 -14 s and silence);
  Last Stand numbers as listed above; gun fire rate 0.22 x SP (ours 0.21).
- Our own pages: `ontology/mechanics/effects.md` (lines 109, 170) and `heroes/warden.md` section 4 tag Binding Word as
  an ultimate, so they answer "Dispel Magic does not purge it". Binding Word is ability 3. Flag for the ontology.

## Bare recommendations

- Builds: [warden-dodge] Extra Health, Melee Lifesteal, Sprint Boots, Healing Rite -> Enduring Speed, Heroic Aura,
  Reactive Barrier, Bullet Lifesteal -> Colossus, Unstoppable, Leech, Metal Skin. [warden-gamesgg] High-Velocity Rounds,
  Opening Rounds -> Quicksilver Reload, Titanic Magazine -> Mercurial Magnum, Spiritual Overflow. [warden-dignitas]
  "misclicked spirit warden" and "misclicked gun warden" builds (contents not listed).
- Flask choke points during objective fights to slow rotations. [warden-dodge]
- Position Last Stand to catch 3-4 heroes. [warden-dodge]
- Matchups: good vs Haze, Shiv, Ivy; even vs Abrams, Dynamo, Doorman; bad vs Vindicta, Grey Talon, Wraith (range and
  air mobility). [warden-dodge] (its reasons lean on the "arena" description, so not kept as entries.)
- Ranked tier B, 49-51% win rate in November 2026. [warden-gamesgg]
- Pulses keep going and follow your aim even if you are stunned once they start. [warden-dignitas] (not in our pages)

## Gaps

- No source from a stated top-rank player explains Warden's item choices against specific enemy comps.
- Whether Last Stand pulses are a cone that follows the camera ([warden-dignitas]) or a circle around Warden
  ([warden-gamesgg]) is not in our pages.
