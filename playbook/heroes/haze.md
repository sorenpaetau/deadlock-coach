# Haze: playbook (opinion layer)

What written guides say about playing Haze, paraphrased, with the reasons they give. This is opinion, not fact: the
facts live in `ontology/heroes/haze.md`, `out/items.md` and `ontology/mechanics/*.md`, and every number below is
checked against those pages. Read each entry as "a guide writer thinks this, for this reason, under these
conditions"; weigh it, do not obey it. Sources: a dodge.gg build guide [haze-dodge] (2026-03-21, says it is based on
18,000+ ranked Haze matches) and a games.gg guide by Abdalla [haze-gamesgg] (2026-10-12, says its build data is
from 25,732+ matches on game version 6774). Both predate the 2026-11-26 patch. No author states a rank. Both lean on
win-rate and pick-rate data across all ranks: that is behaviour, not reasoning, and it is not top-rank play.

Ability names: 1 = Sleep Dagger, 2 = Smoke Bomb (invisibility), 3 = Fixation (passive damage stacks),
4 = Bullet Dance (the ultimate).

## Concepts

- **Hypercarry**: a hero who needs many souls and wins the late game if fed; weak if starved.
- **Fixation stacks**: per-target stacks that raise Haze's bullet damage on that one target; switching targets
  restarts the ramp.
- **Pick / pickoff**: killing an isolated enemy before the team can help.
- **Fire-rate core**: early-to-mid items that raise fire rate (Rapid Rounds, Swift Striker, Burst Fire), which
  also add Fixation stacks faster.
- **Bait the CC**: get the enemy to use its stun or silence before you commit your key ability.
- **Win rate / pick rate**: how often games with an item are won / how often the item is bought. Not causal: a
  rarely bought item with a high win rate is often bought only when already winning.

## Kit and skill order

### Max Fixation first
- **Claim**: Put points into Fixation first; it is the base of her carry potential.
- **Reason**: it amplifies every bullet against the focused target; T2 doubles the stack cap and extends stack
  duration, turning it from a lane tool into a fight winner.
- **Applies when**: both guides, default. **Does not apply when**: not stated.
- **Checkable facts**:
  - One stack per hit, three per headshot, 6 s duration, 40 max stacks: matches (`ontology/heroes/haze.md`).
  - T1 40 spirit damage and 12% slow for 2 s every 20 stacks: matches.
  - T2 +40 max stacks (to 80) and +5 s (to 11 s): matches.
  - T3 +0.11 per stack, scaling with weapon damage: matches.
  - Dodge: "each rank increases the damage per stack and maximum stacks": differs in detail (only T3 adds damage
    per stack, only T2 adds max stacks; T1 adds a proc).
- **Source**: [haze-dodge: ability priority], Dodge.gg Team, 2026-03-21, rank not stated, pre-patch;
  [haze-gamesgg: Fixation, ability order], Abdalla, 2026-10-12, rank not stated, pre-patch.

### Sleep Dagger T2 is a duel opener
- **Claim**: Sleep Dagger T2 is its most important upgrade and comes before Smoke Bomb upgrades: it starts a duel
  with 15 Fixation stacks.
- **Reason**: the damage ramp is already partly done before the target reacts.
- **Applies when**: duels and picks. **Does not apply when**: not stated.
- **Checkable facts**:
  - T2 +1 s sleep and 15 Fixation stacks: matches.
  - Base 30 s cooldown, 2.75 s sleep, damage wakes the target: matches (wake-up delay 0.1 s).
  - T1 -10% Bullet Resist for 6 s on wake-up; T3 -17 s cooldown and -40% move and dash speed for 3 s on wake-up:
    matches.
- **Source**: [haze-gamesgg: Sleep Dagger, ability order], 2026-10-12, pre-patch.

### Make the first shot after the sleep a headshot
- **Claim**: Damage wakes the target, so the first shot after the dagger should be your best: aim for the head.
- **Reason**: a headshot adds three Fixation stacks, so the ramp starts faster.
- **Applies when**: after a landed Sleep Dagger. **Does not apply when**: not stated.
- **Checkable facts**: three stacks per headshot: matches. "Cuts ramp-up roughly in thirds": matches as arithmetic
  for all-headshot hits [inferred].
- **Source**: [haze-gamesgg: mid game, pro tips], 2026-10-12, pre-patch.

### Smoke Bomb: invisible approach and escape
- **Claim**: Smoke Bomb turns her invisible with extra sprint; use it to approach a pick or flank a fight, and the
  second charge (T2) to leave afterwards. T3 is a real survival tool because it dispels non-ultimate debuffs.
- **Reason**: attacking breaks invisibility but items and the dagger do not; very close enemies still see her.
- **Applies when**: picks, flanks, escapes. **Does not apply when**: enemies are close enough to spot her.
- **Checkable facts**:
  - 33 s cooldown, 8 s duration, attacking reveals, items do not, close enemies see through: matches (spot radius
    18 m).
  - Throwing Sleep Dagger does not break invisibility: matches (tooltip).
  - T1 +7 invisible sprint speed; T2 two charges; T3 dispels non-ult debuffs and +50% bullet lifesteal for 5 s:
    matches.
  - Dodge: "higher ranks increase the duration and add sprint speed": partly differs (T1 adds sprint; no tier adds
    duration; duration grows +0.1 s per spirit power).
- **Source**: [haze-gamesgg: Smoke Bomb, pro tips], 2026-10-12, pre-patch; [haze-dodge: ability priority],
  2026-03-21, pre-patch.

### Bullet Dance: bait the CC first
- **Claim**: Do not start Bullet Dance while a key enemy still has a stun or silence; wait for the engage, bait the
  CC, Smoke Bomb behind the enemy, then dance at close range. Buy Unstoppable against several CC heroes.
- **Reason**: stuns and silences interrupt the ultimate, wasting a 165 s cooldown; premature dancing into stuns is
  called the most common Haze mistake.
- **Applies when**: teamfights; three or more grouped enemies (games.gg). **Does not apply when**: enemy CC is
  spent.
- **Checkable facts**:
  - 165 s cooldown, 3.5 s duration, fires at nearby enemies with perfect accuracy, 16 m radius: matches.
  - T1 +7 weapon damage; T2 +10% fire rate and +3 move speed; T3 +40% evasion and -65 s (to 100 s): matches.
  - Base Bullet Evasion 30% during the dance: in our pages, not mentioned by either guide.
  - Stuns and silences interrupt it: not in our pages (Bullet Dance is not flagged as a channel in
    `channels_and_interrupts.md`, and that page says silence does not interrupt channels).
  - Unstoppable makes her immune to stun, silence, sleep for 5.5 s: matches (`out/items.md`).
- **Source**: [haze-dodge: mid game, late game], 2026-03-21, pre-patch; [haze-gamesgg: late game, FAQ],
  2026-10-12, pre-patch.

## Play style

### Weak lane: farm, do not trade
- **Claim**: Her lane is farm-focused; do not trade hard before items; last-hit, secure orbs and deny; between waves
  farm camps (dodge).
- **Reason**: mediocre gun before items and fragile.
- **Applies when**: early game. **Does not apply when**: not stated.
- **Checkable facts**:
  - Sustained DPS 26.4, 40th of 45; burst DPS 50.1, 29th: matches (weak base gun).
  - Health 695, 30th of 45: matches "fragile" loosely; differs from games.gg's 730 (see below).
  - "Lowest effective health pool among carries" (dodge): not in our pages (no carry list; 695 is mid-table).
  - Fast camp clear: not in our pages.
- **Source**: [haze-dodge: laning], 2026-03-21, pre-patch; [haze-gamesgg: early game], 2026-10-12, pre-patch.

### Do not force fights before the fire-rate core
- **Claim**: Wait for Swift Striker, Active Reload and Burst Fire before forcing fights.
- **Reason**: the difference before and after the core is noticeable in every trade (more fire rate = more hits =
  more stacks).
- **Applies when**: mid game. **Does not apply when**: not stated.
- **Checkable facts**:
  - Swift Striker +20% fire rate (Weapon T2); Active Reload up to +25% fire rate and 16% bullet lifesteal on a
    timed reload (Weapon T2); Burst Fire +32% fire rate on hero hit (Weapon T3): matches.
  - Haze fire rate 9.52 shots/s, 7th of 45: matches the "fire rate pays" lean [inferred].
- **Source**: [haze-gamesgg: mid game], 2026-10-12, pre-patch.

### Roam invisible to isolated farmers
- **Claim**: From mid game, find enemies farming alone, approach invisible, sleep, then shoot; one kill snowballs.
- **Reason**: her kit (stealth + sleep + single-target ramp) is built for isolated targets; grouped enemies are
  the job of Bullet Dance.
- **Applies when**: mid game, isolated enemies. **Does not apply when**: enemies stay grouped.
- **Checkable facts**: move speed 8.2 m/s, 1st of 45: matches (not stated by the guides, supports the roam plan).
- **Source**: [haze-dodge: mid game], 2026-03-21, pre-patch; [haze-gamesgg: mid game], 2026-10-12, pre-patch.

### Stay on one target
- **Claim**: Do not switch targets mid-fight.
- **Reason**: Fixation stacks are per target, so switching restarts the ramp.
- **Applies when**: single-target fights. **Does not apply when**: Bullet Dance (hits everyone nearby).
- **Checkable facts**: stacks are on "that target": matches (tooltip).
- **Source**: [haze-gamesgg: pro tips], 2026-10-12, pre-patch.

## Itemization

### Reasoned item picks (dodge)
- **Claim**: Slowing Bullets to stop escapes; Toxic Bullets as anti-heal and max-health shred vs tanks; Bullet
  Lifesteal then Leech for sustain through the dance; Glass Cannon as best-in-slot damage; Shadow Weave for a second
  stealth to find dance angles; Unstoppable to protect the dance.
- **Reason**: as given per item; the plan is "reach the dance alive, hit many, do not let them leave".
- **Applies when**: the dodge build. **Does not apply when**: not stated.
- **Checkable facts**:
  - Slowing Bullets (build-up slow), Toxic Bullets (bleed of max health and -40% incoming healing, Weapon T3),
    Bullet Lifesteal (15%, Vitality T2), Leech (30% bullet and spirit lifesteal, Vitality T4), Glass Cannon (+85%
    weapon damage, fire rate per kill, -13% max health, Weapon T4), Unstoppable (Vitality T4): matches.
  - Glass Cannon "permanent fire rate stacks": matches (per hero kill, max 8, lose 1 on death).
  - Shadow Weave listed as 6,400 / tier IV: differs (our file: Weapon T3, 3,200).
  - Close Quarters listed as 1,600 / tier II: differs (our file: Weapon T1, 800). Melee Charge listed as 800 /
    tier I: differs (our file: Weapon T2, 1,600).
- **Source**: [haze-dodge: recommended build], 2026-03-21, pre-patch.

### Bullet resist hurts her most; spirit burst is her other threat
- **Claim**: To counter Haze, stack bullet resist (Bullet Resilience, Metal Skin) and save a stun for her ult; as
  Haze against heavy spirit burst, pick up Spirit Resilience.
- **Reason**: her damage is all bullets, so bullet resist cuts Fixation's output; she is fragile to burst.
- **Applies when**: vs Haze / as Haze vs spirit burst. **Does not apply when**: not stated.
- **Checkable facts**:
  - Bullet Resilience +35% bullet resist (more below 50%), Metal Skin bullet immunity 5 s, Spirit Resilience +30%
    spirit resist: matches (all Vitality T3).
  - Haze damage profile 83% gun at mid: matches.
- **Source**: [haze-gamesgg: countering Haze], 2026-10-12, pre-patch.

## Matchups

### Doorman is a bad matchup
- **Claim**: Both guides list The Doorman as unfavourable. Dodge's reason: his abilities block her route to the
  carries and ruin dance positioning.
- **Reason**: as above; games.gg gives only a win rate.
- **Applies when**: vs The Doorman. **Does not apply when**: not stated.
- **Checkable facts**: dodge names his abilities "Barricade" and "Bouncer's Grip": differs (current Doorman
  abilities are Call Bell, Doorway, Luggage Cart, Hotel Guest, `ontology/heroes/the-doorman.md`).
- **Source**: [haze-dodge: matchups], 2026-03-21, pre-patch; [haze-gamesgg: matchups], 2026-10-12, pre-patch.

### CC-heavy and sustain heroes are bad matchups
- **Claim** (dodge): Billy's CC chain and Chain Gang lock her before the dance; Dynamo's Singularity interrupts the
  dance even through Unstoppable at some timings, and his heal sustains through her damage.
- **Reason**: she must channel a short ult near enemies; CC and heals undo it.
- **Applies when**: vs Billy, Dynamo. **Does not apply when**: not stated.
- **Checkable facts**:
  - Billy ultimate is Chain Gang: matches. Dynamo has Singularity and a heal (Rejuvenating Aurora): matches.
  - Singularity beating Unstoppable: not in our pages (whether Unstoppable blocks pulls is listed as unknown in
    `removal_and_immunity.md`).
- **Source**: [haze-dodge: matchups], 2026-03-21, pre-patch.

### Good matchups: squishy, immobile targets
- **Claim** (dodge): Celeste (immobile, squishy), Pocket (dies to sleep plus burst), Kelvin (outscaled; Toxic
  Bullets melts his tankiness). games.gg: squishy heroes without escapes and teams that spread out.
- **Reason**: her kit punishes isolated, low-escape targets.
- **Applies when**: as stated. **Does not apply when**: not stated.
- **Checkable facts**:
  - Celeste "immobile": differs (Celeste has 4 stamina charges, 1st of 45, though move speed 6.2 is 45th);
    "squishy": matches (health 655, 42nd).
  - Kelvin "can't stop Bullet Dance with Unstoppable": unclear as written; not checkable.
- **Source**: [haze-dodge: matchups], 2026-03-21, pre-patch; [haze-gamesgg: matchups], 2026-10-12, pre-patch.

## Where sources disagree

- **Close Quarters.** Dodge makes it a mid-game core item for close-range dancing; games.gg says not to start with
  it (and Point Blank), citing ~49-50% win rates.
- **Early items.** Dodge: Headshot Booster, Sprint Boots, Melee Charge, Healing Rite. games.gg: Rapid Rounds, Extra
  Spirit, Extra Health, Active Reload, Bullet Resist Shredder. No overlap.
- **Late items.** Dodge: Glass Cannon, Shadow Weave, Leech, Unstoppable. games.gg: Spellslinger, Healing Tempo,
  Glass Cannon, Silencer, Lucky Shot, Ricochet. Only Glass Cannon overlaps.
- **Sleep Dagger in lane.** Dodge: use it to set up ganks with the lane partner. games.gg: hold it to escape.
- **Second max.** Dodge maxes Sleep Dagger second; games.gg's order takes Bullet Dance T1-T2 and Fixation T3
  before Sleep Dagger T2.

## Disagrees with the game files

- Base health 730 [haze-gamesgg]: our page 695.
- Shadow Weave 6,400 tier IV [haze-dodge]: our file 3,200, Weapon T3.
- Close Quarters 1,600 tier II [haze-dodge]: our file 800, Weapon T1.
- Melee Charge 800 tier I [haze-dodge]: our file 1,600, Weapon T2.
- Doorman abilities "Barricade" and "Bouncer's Grip" [haze-dodge]: not his current abilities.
- Smoke Bomb ranks add duration [haze-dodge]: no tier adds duration.

## Bare recommendations

- Dodge build: Headshot Booster, Sprint Boots, Melee Charge, Healing Rite -> Slowing Bullets, Close Quarters, Bullet
  Lifesteal, Toxic Bullets -> Glass Cannon, Shadow Weave, Leech, Unstoppable. [haze-dodge]
- games.gg build by win rate (all ranks, Oct 2026): Rapid Rounds, Extra Spirit, Extra Health, Active Reload, Bullet
  Resist Shredder -> Swift Striker, Burst Fire, Surge of Power, Bullet Lifesteal, Fortitude -> Spellslinger, Healing
  Tempo, Glass Cannon, Silencer, Lucky Shot, Ricochet; situational Crippling Headshot, Slowing Hex, Siphon Bullets,
  Inhibitor; Debuff Reducer has the best early-item win rate. Spellslinger's 70% win rate rests on a 1.3% pick rate.
  [haze-gamesgg]
- Ability order: Fixation, Sleep Dagger, Smoke Bomb unlocks; Fixation T1, Dagger T1, ult; Fixation T2, Smoke T1,
  Fixation T3, ult T1-T2, Dagger T2, ult T3, Smoke T2-T3, Dagger T3. [haze-gamesgg]
- Good teammates by win rate: Seven (stun sets up the dance), Lady Geist, Wraith. Strong vs Grey Talon; weak vs
  Mina. [haze-gamesgg]
- Even matchups: Wraith, Infernus, Graves. [haze-dodge]
- Learn a tankier hero first; practise in the sandbox. [haze-gamesgg]

## Gaps

- Whether stuns/silences end Bullet Dance is the guides' central claim and is not in our pages.
- No source explains how to play Haze from behind, or what to buy against a bullet-resist stack.
