# Celeste: playbook (opinion layer)

What good Celeste players and the people who play against her say, paraphrased, with the reasons they give. This is
opinion, not fact: the facts live in `ontology/heroes/celeste.md`, `out/items.md` and `ontology/mechanics/*.md`, and
every number below is checked against those pages. Read each entry as "a strong player thinks this, for this reason,
under these conditions"; weigh it, do not obey it. Sources: a guide by astrui with a second speaker (PJ, "disruptor"
Celeste) [celeste-astrui], a commentated ranked game by pinnkpawz [celeste-pinnk], and a Reddit thread on playing
against her [reddit-vs-celeste]. All three predate the 2026-11-26 patch.

Ability names used here: 1 = Light Eater, 2 = Dazzling Trick (the shield), 3 = Radiant Daggers, 4 = Shining Wonder
(the ultimate orb). Captions call the ultimate "old"/"ball" and the hero "Slasher"; mapped by context.

## Concepts

- **Max an ability**: put all three upgrade tiers (T1-T3) into it. "Max 1" = Light Eater fully upgraded.
- **Power spike**: the moment an item or upgrade makes the hero suddenly much stronger, so the right time to fight.
- **4.8K gun**: owning 4,800 souls of Weapon items; that crosses the biggest investment step (see
  `economy_and_slots.md`).
- **Side lane / carry style**: one player holds a side lane alone and takes its souls, plus nearby boxes and camps.
- **Box running**: breaking crates and statues around the map for souls and permanent pickups.
- **Disruptor**: a style that builds health and utility to break up the enemy team rather than to top the damage chart.
- **Wave clear / shove**: killing a trooper wave fast so it pushes toward the enemy side.
- **Walker**: the second objective in each lane; pushing a lane means taking its Walker.
- **Wall bouncing / down dash**: movement tech; Celeste has low gravity, so these are how she stays controllable.
- **1v1 / duel**: a fight against one enemy hero.
- **Anti-heal**: effects that cut the target's incoming healing (Healbane, Toxic Bullets, Inhibitor, Decay...).
- **Hard CC**: crowd control that takes away control entirely (stun, freeze, sleep), as opposed to slows.
- **Delta split**: spreading out so a bouncing ability can't chain between teammates.
- **Broker / corrupted items**: late-game shop offers of stronger versions of owned items with a random downside.

## Kit and skill order

### Rush max Light Eater
- **Claim**: Whatever the build, max ability 1 (Light Eater) first.
- **Reason**: Light Eater is most of Celeste's damage every game: enemies hit by the flare take extra spirit damage
  from her attacks and feed her spirit lifesteal. Its duration also grows with spirit power, and the second upgrade
  lengthens its range.
- **Applies when**: both carry and disruptor styles (the second speaker also ties his spike to "max one").
  **Does not apply when**: the lane plan from [reddit-vs-celeste c:pcdkwg8] (2 points into Radiant Daggers first
  for wave clear) is used; see "Where sources disagree".
- **Checkable facts**:
  - Light Eater adds damage on Celeste's attacks and gives spirit lifesteal: matches (Damage 15 +0.34 x SP on
    bullet hit, Spirit Lifesteal 18%, `ontology/heroes/celeste.md`).
  - Duration scales 0.05 per spirit power: matches (Duration +0.05 x SP, base 8 s).
  - Two points make the range longer: matches (T2 +3 m cast range, base 10 m; T2 also -10 s cooldown).
- **Source**: [celeste-astrui: kit] astrui, 2026-08-18, top-3 / former rank-1 Celeste, pre-patch.

### Mystic Expansion on Light Eater for range
- **Claim**: When playing a gun ("M1") build, he sometimes imbues Mystic Expansion on Light Eater.
- **Reason**: Light Eater is a short cone; more range makes it easier to land.
- **Applies when**: gun-leaning Celeste. **Does not apply when**: not stated.
- **Checkable facts**:
  - Mystic Expansion is an imbue that raises one ability's range: matches (Ability Range 20%, `out/items.md`, Spirit T1).
  - Light Eater is short range: matches (cast range 10 m; flagged "range (ability) <= 12 m" in the hero page).
- **Source**: [celeste-astrui: kit] astrui, 2026-08-18, pre-patch.

### The shield (Dazzling Trick) wins duels
- **Claim**: When Dazzling Trick's barrier breaks it hits nearby enemies for half the barrier and silences them; at
  max it silences longer, and you can throw your ultimate orb so it bounces off your own shield, which lets you win
  1v1s against anyone.
- **Reason**: shown with numbers: a 106 barrier exploded for 53 damage. Each bounce off the shield refreshes the
  shield's duration (but does not refill it).
- **Applies when**: a 1v1; the bounce needs the T3 upgrade (see facts). **Does not apply when**: not stated.
- **Checkable facts**:
  - Explosion = half the barrier (106 -> 53): matches (Barrier Damage 50%; Barrier 100 +0.8 x SP).
  - Silences on break: matches (Debuff Duration 1.75 s, explosion radius 14 m).
  - Longer silence at max: matches (T3 +0.75 s silence, -20 s cooldown).
  - The orb bouncing off the shield: matches, but only from T3 ("Allows Shining Wonder Bounce" is on Dazzling Trick T3).
  - Bounce refreshes shield duration, not the barrier: not in our pages.
- **Source**: [celeste-astrui: kit] astrui, 2026-08-18, pre-patch.

### Radiant Daggers stacks amp spirit damage
- **Claim**: Radiant Daggers builds up to 6 stacks; fully stacked it amps her spirit damage a lot, more at max
  upgrade, plus fire rate.
- **Reason**: the stacks are a spirit amp buff, so keeping them up raises all her ability damage.
- **Applies when**: always. **Does not apply when**: not stated.
- **Checkable facts**:
  - 6 max stacks: matches (Max Stacks 6, buff 30 s).
  - 48% amp at base: differs (source 48%; our page 6% per stack x 6 = 36%, `ontology/heroes/celeste.md`).
  - 66% at max: matches (T3 +5% per stack -> 11% x 6 = 66%).
  - Fire rate at max: matches (T3 FireRatePerStack 9).
- **Source**: [celeste-astrui: kit] astrui, 2026-08-18, pre-patch.

### Ultimate: duel tool early, teamfight tool late
- **Claim**: Early on, throw the ultimate at one enemy and pop your shield to win the 1v1. Late, once maxed, it is a
  teamfight ultimate because it bounces many more times, including off minions.
- **Reason**: more bounces at max means it hits many targets.
- **Applies when**: early = 1v1 with shield up; late = maxed ultimate, grouped enemies.
- **Checkable facts**:
  - 8 bounces base: matches (Bounces 8).
  - 16 bounces at max: differs (source 16; our page 8 + 6 (T3) = 14, `ontology/heroes/celeste.md`).
  - Bounces off minions: not in our pages.
- **Source**: [celeste-astrui: kit] astrui, 2026-08-18, pre-patch.

## Play style

### Carry Celeste: own a side lane and push Walkers
- **Claim**: The carry style takes a side lane alone, runs boxes, picks fights it likes, and can rotate mid to finish a
  fight and still catch the side wave. You should abuse pushing Walkers.
- **Reason**: her mobility lets her be in two places; low gravity and wall bouncing make her hard to catch while
  she hits a Walker.
- **Applies when**: carry style; you can control her movement. **Does not apply when**: you can't control low
  gravity yet (astrui says she is not a beginner hero: weak players crash into walls or float up and die).
- **Checkable facts**:
  - Low gravity: not in our pages.
  - Celeste's mobility: partly matches (4 stamina charges, 1st of 45; but base move speed 6.2 m/s is 45th of 45).
- **Source**: [celeste-astrui: play styles] astrui, 2026-08-18, pre-patch.

### Disruptor Celeste: farm alone until Radiant Regeneration + Torment Pulse
- **Claim**: The tank/disruptor style runs boxes and cycles camps, farming solo in a lane until its two core items,
  Radiant (Regeneration) and Torment (Pulse). It spikes hard on Radiant Regeneration because that lines up with
  maxing ability 1; then almost nobody beats her in a duel.
- **Reason**: big health pool and late damage scaling around the ultimate; the heal-on-cast item comes online with
  max Light Eater.
- **Applies when**: disruptor build. **Does not apply when**: not stated.
- **Checkable facts**:
  - Radiant Regeneration heals on ability cast: matches (Healing on Ability Cast 40 (+1.4/boon), cooldown 6 s,
    plus regen; Spirit T3, 3,200 souls).
  - Torment Pulse damages the closest two enemies periodically: matches (25 +0.23 x SP every 1.4 s, 9 m radius,
    +100 HP; Spirit T3).
  - "Super HP pool": differs as a base stat (Celeste base health 655, 42nd of 45); the claim is about the
    built-up tank variant, not her base.
- **Source**: [celeste-astrui: second speaker, disruptor] PJ ("Innocence"), in astrui's video, 2026-08-18, rank not
  stated, pre-patch.

### Carry spike order
- **Claim**: First get the 4.8K gun (weapon items); the first real fighting spike is Torment Pulse, which is also the
  spirit spike; then Spellslinger; then Spiritual Overflow for the "unkillable" late game.
- **Reason**: only "spike" given; the 4.8K step is the investment threshold.
- **Applies when**: astrui's carry build. **Does not apply when**: not stated.
- **Checkable facts**:
  - 4.8K is a big investment step: matches (`economy_and_slots.md`: weapon bonus 18 -> 46 at 4,800).
  - Spellslinger: fire rate and reload stacks per ability/item cast: matches (Fire Rate 11%, Reload -10%, 6 stacks).
  - Spiritual Overflow: fire rate, spirit power and spirit lifesteal from shooting heroes: matches (Fire Rate 25%,
    Spirit Power 30, Spirit Lifesteal 10% charged; +90 HP innate).
- **Source**: [celeste-astrui: power spikes] astrui, 2026-08-18, pre-patch.

### Run boxes first, spend, then fight
- **Claim**: Open the game box running; once souls are spent (he calls 2.4K, then 4K) the team can fight.
- **Reason**: implied: fight when your souls are turned into items.
- **Applies when**: early game. **Does not apply when**: an enemy invades your box route (a Vyper did in this game).
- **Checkable facts**: breakables first spawn at 3:00: matches (`macro.md`, 180 s first spawn).
- **Source**: [celeste-pinnk] pinnkpawz, 2026-10-03, rank-1 Celeste, pre-patch.

### Plated Armor against a gun Victor
- **Claim**: Plated Armor was very good in this game because the enemy Victor built gun.
- **Reason**: it blocks gun damage from the main threat.
- **Applies when**: a gun-built enemy carry. **Does not apply when**: the enemies are mostly spirit damage.
- **Checkable facts**: Plated Armor deflects bullets: matches (30% chance to deflect all weapon damage, 50% chance to
  stop on-hit effects, +130 HP; Vitality T4).
- **Source**: [celeste-pinnk] pinnkpawz, 2026-10-03, pre-patch.

## Matchups

### Lady Geist is hard for movement heroes
- **Claim**: Movement heroes that avoid damage by dodging can't play into Lady Geist: her damage can't be dodged,
  and Dispel only clears one application before she casts another.
- **Reason**: undodgeable spirit damage removes the value of mobility.
- **Applies when**: Celeste (or another dodge hero) vs Lady Geist. **Does not apply when**: not stated.
- **Checkable facts**: Dispel removes effects already on you, once per cast: matches (purges current non-ultimate
  negative effects, cooldown 52 s, `out/items.md`).
- **Source**: [celeste-pinnk] pinnkpawz (or a teammate on stream; speaker unclear in captions), 2026-10-03, pre-patch.

## Playing against Celeste

### Don't counter her in lane; she is weak there
- **Claim**: Celeste is weak in lane, so just play lane normally.
- **Reason**: none given beyond "weak in lane"; a reply (a new Drifter player) disputes it because her bullets curve,
  her abilities hit behind cover, and she is ranged.
- **Applies when**: laning. **Does not apply when**: see the dispute in "Where sources disagree".
- **Checkable facts**: weak base gun and health: matches as numbers (burst DPS 32.3, 43rd of 45; health 655, 42nd).
  Curving bullets: not in our pages.
- **Source**: [reddit-vs-celeste c:pcd3p3s] u/CertainDerision_33, 2026-09-27, rank not stated, pre-patch.

### Her lane plan is 2 points in Radiant Daggers, so gun debuffs matter less there
- **Claim**: In lane Celeste now rushes 2 points into Radiant Daggers and spams it to clear waves; Light Eater matters
  less in lane, so Rusted Barrel is not a good lane answer.
- **Reason**: Rusted Barrel hurts her gun trades, but her lane damage comes from Daggers.
- **Applies when**: laning vs Celeste. **Does not apply when**: later, when Light Eater carries her damage.
- **Checkable facts**: Daggers T1 adds a charge and T2 cuts cooldown by 22 s and adds 70 damage: matches
  (`ontology/heroes/celeste.md`; base cooldown 33 s).
- **Source**: [reddit-vs-celeste c:pcdkwg8] u/CertainDerision_33, 2026-09-27, pre-patch.

### Dispel Magic late: it removes Light Eater
- **Claim**: Dispel Magic is one of her strongest late counters.
- **Reason**: it removes the Light Eater mark, which cripples her damage.
- **Applies when**: late game. **Does not apply when**: not stated.
- **Checkable facts**: Dispel purges non-ultimate negative effects already on you: matches by the text rule; Light
  Eater is a non-ultimate effect on the enemy [inferred] (`removal_and_immunity.md` lists only the rule, not Light
  Eater by name).
- **Source**: [reddit-vs-celeste c:pcd3p3s] u/CertainDerision_33, 2026-09-27, pre-patch.

### Anti-heal is mandatory
- **Claim**: Bring healing reduction against Celeste; stack it.
- **Reason**: she has very strong sustain: the common build has Radiant Regeneration and Healing Booster, plus her
  Daggers amp and her shield; one commenter says she out-heals everyone otherwise. Another adds Healbane/healing
  reduction "on the defensive".
- **Applies when**: always vs Celeste. **Does not apply when**: not stated.
- **Checkable facts**:
  - Light Eater gives spirit lifesteal: matches (18%, T1 +15%).
  - Radiant Regeneration heals per ability cast: matches (40 per cast, 6 s cooldown).
  - Healing Booster raises outgoing healing: matches (+20%).
- **Source**: [reddit-vs-celeste c:pcd3p3s] u/CertainDerision_33; [reddit-vs-celeste c:pctwoky] u/boxweb;
  [reddit-vs-celeste c:pcdck77] u/TheProphetofCthulu; all 2026-09-27, pre-patch.

### Restorative Locket early
- **Claim**: Restorative Locket is great early against her.
- **Reason**: she casts abilities constantly, which charges it; it also gives spirit resist.
- **Applies when**: early, laning against her. **Does not apply when**: not stated.
- **Checkable facts**: stacks when an enemy uses an ability near you, heals per stack and restores stamina: matches
  (16 HP per stack, max 25 stacks, up to 3 stamina, Spirit Resist 8%; Vitality T2).
- **Source**: [reddit-vs-celeste c:pcd17hw] u/Lamazing1021, reason by [reddit-vs-celeste c:pcf5eyw] u/BaseLordBoom,
  2026-09-27, pre-patch.

### Barriers against her abilities (Spirit Shielding, Grit)
- **Claim**: Spirit Shielding saves a good chunk because nearly all her abilities trigger it; Grit lets you block her
  telegraphed abilities and trade into her while her own shield is up.
- **Reason**: her damage is ability (spirit) burst; a barrier timed into it absorbs it.
- **Applies when**: laning and early. **Does not apply when**: not stated.
- **Checkable facts**:
  - Spirit Shielding triggers on heavy spirit damage: matches (300 barrier after 225 spirit damage in 3.5 s, 45 s
    cooldown, Spirit Resist 15%).
  - Her abilities deal spirit damage: matches for Light Eater, Radiant Daggers, Shining Wonder (all "Spirit Damage" in
    their text); damage type of the Dazzling Trick explosion: not in our pages.
  - Grit: barrier 200 for 4 s, 60 s cooldown: matches (`out/items.md`).
- **Source**: [reddit-vs-celeste c:pcd1qho] u/Which_Replacement524, 2026-09-27, pre-patch.

### Rusted Barrel early for trades
- **Claim**: Rusted Barrel is a good early buy against her.
- **Reason**: it lowers her fire rate and bullet resist, making her bullet resist and her so-so trades worse.
- **Applies when**: early trades. **Does not apply when**: disputed (see disagreements).
- **Checkable facts**: Rusted Barrel cuts fire rate and bullet resist: matches (-32% fire rate, -8% bullet resist,
  5 s, 16 s cooldown). Celeste's own bullet resist: not in our pages.
- **Source**: [reddit-vs-celeste c:pcd1qho], [reddit-vs-celeste c:pcd3hev] u/Which_Replacement524, 2026-09-27,
  pre-patch.

### Late game: spread out, pin her down, cut her damage
- **Claim**: Late, it is about coordination: don't stand in one ball giving her free stacks; split to escape her
  ultimate but stay close enough to stop her chasing someone. Knockdown and Curse pin her; Spirit Strike too;
  Suppressor and Spellbreaker cut her damage. Arctic Blast and other hard CC are good.
- **Reason**: her ultimate bounces between nearby targets; she escapes by movement, so stuns and silences stop her;
  her damage is spirit, so spirit-damage reduction helps.
- **Applies when**: late game, fed Celeste. **Does not apply when**: not stated.
- **Checkable facts**:
  - Ultimate bounces to enemies within 15 m: matches (Bounce Range 15 m).
  - Knockdown stuns after 2 s, longer on airborne targets, raises gravity: matches (0.5 s stun).
  - Cursed Relic interrupts, silences, disarms and blocks items: matches (3.25 s).
  - Spellbreaker cuts the next big spirit hit: matches (65% reduction above 175 damage, 9 s cooldown).
  - Suppressor lowers fire rate when you deal spirit damage: matches (-28%); note it affects her gun, not her spells.
  - Arctic Blast freezes: matches (1 s freeze, 175 damage).
  - Spirit Strike lowers spirit resist on melee: matches (-6%); how it "pins her down" is not explained.
- **Source**: [reddit-vs-celeste c:pcd1qho] u/Which_Replacement524; [reddit-vs-celeste c:pctwoky] u/boxweb;
  2026-09-27, pre-patch.

### Slowing Hex against her movement
- **Claim**: Slowing Hex is miserable for her to play against.
- **Reason**: (from the post) it restricts her movement.
- **Applies when**: she relies on movement. **Does not apply when**: not stated.
- **Checkable facts**: Slowing Hex slows, silences movement items/abilities and raises gravity: matches (16% slow,
  -26% dash distance, 3.5 s).
- **Source**: [reddit-vs-celeste] u/tinguwOw (post), u/Which_Replacement524 [c:pcd1qho], 2026-09-27, pre-patch.

### Immobilize her
- **Claim**: Your immobilize is good against her.
- **Reason**: she is a close-range hero, because she needs to land Light Eater.
- **Applies when**: you have an immobilize. **Does not apply when**: not stated.
- **Checkable facts**: Light Eater range 10 m: matches.
- **Source**: [reddit-vs-celeste c:pcdck77] u/TheProphetofCthulu, 2026-09-27, pre-patch.

## Where sources disagree

- **Is Celeste weak in lane?** u/CertainDerision_33 [reddit-vs-celeste c:pcd3p3s] says yes, play normally. A new
  Drifter player [reddit-vs-celeste c:phnf6gd] finds her hard: curving bullets, abilities behind cover, ranged.
- **Rusted Barrel vs Celeste.** u/Which_Replacement524 [c:pcd1qho, c:pcd3hev] recommends it early.
  u/CertainDerision_33 [c:pcdkwg8] says no in lane, because her lane damage is Radiant Daggers, not gun.
- **Debuff Reducer / Indomitable / Unstoppable.** The post (u/tinguwOw) suggests them. u/SunnyJJC [c:pce6roj] says
  they are pointless because she has no hard CC. (Our pages: she has a 1.75 s silence from Dazzling Trick, which
  Unstoppable and Indomitable block, and a 28% slow from the ultimate. No stun.)
- **First max: Light Eater or Radiant Daggers?** astrui [celeste-astrui] maxes Light Eater first; the Reddit lane
  plan [c:pcdkwg8] puts 2 points in Daggers first for wave clear. They may describe different phases.
- **Core items.** astrui's carry build spikes on Torment Pulse -> Spellslinger -> Spiritual Overflow; PJ's
  disruptor build is Radiant Regeneration + Torment Pulse; Reddit [c:pctwoky] calls Radiant Regeneration + Healing
  Booster "the meta build".

## Disagrees with the game files

- Radiant Daggers amp at base: source 48%; our page 6% x 6 stacks = 36% (`ontology/heroes/celeste.md`).
- Shining Wonder bounces at max: source 16; our page 8 + 6 = 14 (`ontology/heroes/celeste.md`).
- "Super HP pool" (PJ): Celeste's base health is 655, 42nd of 45 (`ontology/heroes/celeste.md`); only true of a
  tank build.
- "She has no hard CC" (u/SunnyJJC): true of stuns, but she silences 1.75 s (Dazzling Trick), which counts for
  Unstoppable/Indomitable (`ontology/heroes/celeste.md` section 4).

## Bare recommendations

- Learn down dashing before playing her. [celeste-astrui]
- Builds worth copying: Idol Fanz (gun), astrui's disruptor build, Oasis, Doose, Disco (contents shown on screen,
  not read out). [celeste-astrui]
- Learn movement from the YouTuber "Laf". [celeste-astrui]
- Take Dazzling Trick T2 before an objective fight. [celeste-pinnk]
- Healbane was the item that won a mid-game fight (vs a Mina team). [celeste-pinnk]
- Shove the side wave, then teleport to the fight. [celeste-pinnk]
- Wait for the Broker's corrupted items late rather than ending early (said as a joke). [celeste-pinnk]
- Early Grit / Reactive Barrier and Slowing Hex vs Celeste; Plated Armor or Unstoppable later if she is fed.
  [reddit-vs-celeste post, u/tinguwOw]
- Learn Mo & Krill and ult her every time. [reddit-vs-celeste c:pcdczaq]
- Healing reduction "on the defensive" with Healbane. [reddit-vs-celeste c:pcdck77]

## Gaps

- No source explains her shop order before the 4.8K gun, or what changes vs heavy anti-heal.
- Low gravity and curving bullets are claimed but not in our pages.
