# Situations: Mid and late game by the clock, and your hero's role

Opinion layer. Paraphrased from strong-player videos and Reddit (see `playbook/sources.md`, Run 4 tags `yt-<id>` /
`rd-<postid>` and older tags). Counts are independent authors. Index: [situations.md](../situations.md).

Rank claims in the sources are unverified ("claims Eternus" etc., see `data/extracts/authors.md`). Facts are checked
against `ontology/mechanics/*.md`, `ontology/heroes/*.md` and `out/items.md`; "matches" means our page agrees.

## Mid game (about 10-25 min)
**How to recognise it**: clock roughly 10:00-25:00; lanes have broken up (Guardians falling, Urn from 10:00, Rift from
~12:00). Sources give the 20-minute mark as the turn toward Mid Boss; no souls threshold is given.

### From ~20 min, play for the Mid Boss
- **Principle**: Around 18-22 min, stop treating the map as farm: shove both side waves, look for a pick or one won
  fight (about two enemies dead), then take Mid Boss; repeat the cycle until you get it. A carry should lead this, not
  keep farming. After a won fight past 20:00, think Mid Boss before the base.
- **Reason**: Long death timers make two picks enough to take Mid Boss uncontested, and Mid Boss (Rejuvenator) is the
  usual way games end at high rank; a big soul count is worth nothing unless converted. Metro adds that a team behind
  can fight at the Rift because of its trailing bonuses.
- **Checkable facts**: "Mid Boss contestable at 18-22 min": not in our pages (Mid Boss is alive from 0:00, respawn
  7/6/5 min; when it becomes killable is a strength question, `ontology/mechanics/macro.md`). Long death timers:
  matches (38 s at 20:00, 70 s at 30:00, `macro.md`). Behind team gets Rift resistances: differs: source says the
  trailing team gets bonus resists; our page says trailing resist was removed 2026-11-30 (`macro.md`).
- **Who says it**: 4 authors (widely repeated): rangerns [yt-zERLgyPkGMg], IAmBerryBad [yt-lkK2pqSEEhk], Eskay
  [yt-mOyPbucB8NI], Metro Deadlock [yt-sY0iicBlgcs]; 2 post-patch.
- **Who disagrees**: none found. Eskay warns to check for an enemy pit-contest ultimate (Dynamo) you cannot cancel.

### Kills outpay farm after ~10 min, except near a spike
- **Principle**: Past about 10 minutes be in position to get kills rather than only farming; farm hard mainly when
  you are close to a 6,400 item. After each item spike, use the lead; from ~15 min join skirmishes near you.
- **Reason**: The kill bounty grows faster than any other soul source, so constant fighters out-soul pure farmers after
  the early game; souls exist to win fights and objectives. If the enemy deathball keeps erasing your lead, catch
  more trooper waves solo between camps.
- **Checkable facts**: kill bounty 200 + 50/min, capped at 40 min: matches (`macro.md`, 200 → 2,200 at 40:00). Kill =
  ~2 troopers at 1 min, ~4 at 5 min: matches roughly (250/102 and 450/110, `macro.md`). Kill = 12.3 crates at 3 min,
  16 at 8 min: differs: source says 12.3 / 16; our crate value 18 + 2/min gives ~14.6 / ~17.6 (`macro.md`). Kill vs
  level-1 camps: not in our pages (camp sizes unknown).
- **Who says it**: 2 authors (some): Reddit user [rd-1y61u5z c:19t80x5mt0mkg], Reddit user
  [rd-1y61u5z c:19t828kckp1dv]; 2 post-patch.
- **Who disagrees**: Reddit user [rd-1ydnfbg c:19toblsi0b29u]: a fast-clearing hero (Seven, Wraith/Haze with
  Ricochet) can farm a long stretch after lane to build a big lead first. Reddit user [rd-1ybro39]: late carries
  keep farming until they match the enemy carry.

### After lane, counter the biggest threat; cheap counters now, expensive ones after damage
- **Principle**: Counter-itemise mostly after core items, either against a trait most of their team shares (gun,
  spirit, heavy CC) or against the one problem hero (most souls, most fight damage). Cheap counters (1,600/3,200) can
  come early; expensive ones (6,400) after your damage items. When the best counter is unaffordable, buy the cheaper
  one now. Only buy counters that suit your hero.
- **Reason**: Counters work best once your damage core exists; a targeted counter beats generic stats once killing
  specific enemies matters; saving for the hard counter costs tempo the game does not yet require (GuyWita).
- **Checkable facts**: Spellbreaker 6,400: matches (`out/items.md`, Vitality T4). Unstoppable / Ethereal Shift 6,400,
  Counterspell 3,200, Slowing Hex 1,600: matches (`out/items.md`).
- **Who says it**: 3 authors (some): POSHYPOP [yt-nkpDMW4bi9Y], Ecoest [yt-QIy7P1Y4jOI], GuyWitaMustache
  [counter-guywita]; 2 post-patch.
- **Who disagrees**: HERESY [optional-items]: Knockdown (Ecoest's anti-flyer pick) is weak as a pure counter; Slowing
  Hex or Cursed Relic do the job better unless you have CC to follow up.

### Don't deathball in the mid game; spread two per lane
- **Principle**: After 8:00 default to about two players around each lane, not a six-man ball at 15 minutes.
- **Reason**: A mid-game deathball wastes map farm and pressure; the side wave goes to whoever needs souls most while
  the partner boxes nearby.
- **Checkable facts**: none.
- **Who says it**: 2 authors (some): Paz [lane-guide-paz], AndrewChicken [yt-ptd5MmdqIZE]; 0 post-patch.
- **Who disagrees**: none found (Paz calls 2-2-2 a simplification for new players).

### Walkers: never without your wave, and spread out
- **Principle**: A Guardian falls to a pushed wave plus one or two heroes; a Walker must not be hit without your wave:
  kill their wave first and spread out.
- **Reason**: The Walker's attacks hit areas; your troopers soak hits and lift backdoor protection.
- **Checkable facts**: Guardian 5,500 HP, 10% bullet resist: matches. Walker 6,000/9,000/12,000 HP, 35% bullet resist,
  up to 100% vs far attackers: matches. Area stomp/rockets and extra resist with more nearby enemies: matches (all
  `macro.md`).
- **Who says it**: 1 author (single source): Deadlock Bible editorial team [bible-objectives]; 1 post-patch.
- **Who disagrees**: none found.

### Urn contest: fight the people shooting orbs
- **Principle**: After a contested Urn delivery, if several enemies stand shooting the soul orbs, ignore the orbs and
  fight them.
- **Reason**: While they shoot orbs they are not shooting you; once the orbs are gone they can all turn on you.
- **Checkable facts**: Urn reward is released as orbs on deposit: matches (`macro.md`).
- **Who says it**: 1 author (single source): IAmBerryBad [yt-lkK2pqSEEhk]; 0 post-patch.
- **Who disagrees**: none found.

### Finish Healbane right before a big fight
- **Principle**: Healbane is strong now and best completed just before a big objective fight.
- **Reason**: It applies anti-heal and heals you on kills you contributed spirit damage to; but if several allies own
  it, only the last to deal spirit damage gets the heal, so stacking it on a team gives less than it seems.
- **Checkable facts**: −35% healing and heal on kill under the debuff (170): matches (`out/items.md`,
  `healing_and_antiheal.md`). Only the last Healbane holder gets the heal: not in our pages.
- **Who says it**: 1 author (single source): Deathy [yt-6QUckxgfuzw]; 1 post-patch.
- **Who disagrees**: none found.

### Flat-value lane items are not mid/late buys
- **Principle**: Headshot Booster, Stalker, Mystic Burst, Grit and the like are lane items; past ~14-20 min don't buy
  them unless about to upgrade; save instead.
- **Reason**: A fixed bonus is large at ~70 DPS and 800 HP and nearly nothing at 200 DPS and 2,000 HP.
- **Checkable facts**: Headshot Booster "45%": differs: our page has a flat 45 bonus damage (`out/items.md`). Stalker
  "17% DPS": differs: flat 17 DPS (`out/items.md`). Grit "~20% of 800 HP": differs: barrier 200 = 25% of 800
  (point stands). Mystic Burst 40 damage: matches (`out/items.md`).
- **Who says it**: 1 author (single source): Midknight [itemize-video]; 0 post-patch.
- **Who disagrees**: none found.

### Contest the first Rift with your team-fight ult maxed
- **Principle**: The team must contest the first Rift; max a team-fight ultimate before it and play for that fight.
- **Reason**: A big team-wide damage reduction cancels the behind team's Rift bonuses, so ahead you win more and
  behind you stop being behind.
- **Checkable facts**: Rat King ult 35% damage reduction: differs: source says 35% (pre-patch); our page says 15%, +10%
  at T3 = 25% (`ontology/heroes/rat-king.md`). Behind team's Rift resistances: differs: removed 2026-11-30 (`macro.md`).
- **Who says it**: 1 author (single source): Piggy [yt-Wc1Se8e2gzU]; 0 post-patch.
- **Who disagrees**: Tangerine [yt-zjnLopdtpdg] (other group): the behind team should skip the first Rift. Paz
  [yt-2nnVJR_gCqM]: the main carry skips the first Rift unless fed (see carry section).

## Late game (about 25+ min)
**How to recognise it**: clock roughly 25:00+ (sources say "past 30", "30 to 40+"); respawn timers near a minute or
more; most heroes own several 6,400 items. Waves come every 25 s from 20:00 and 20 s from 35:00.

### Keep the side waves pushed
- **Principle**: Late, waves are priority one: contest most waves for priority without dying, and have someone catch
  the safe side waves even while the team is grouped (skip ones that pull you deep with no sight of the enemy). Fix
  side waves before spending a Rejuvenator.
- **Reason**: Each pushed wave forces an enemy to answer it, so three shoved lanes can leave them short at the fight
  (dew); it is income plus pressure without walking into a pick (Bible); pushed side lanes make base guardians
  takeable (Midknight). With good waves even a team well behind can force mid.
- **Checkable facts**: wave every 25 s from 20:00, 20 s from 35:00: matches. Trooper HP x1.5 after 35:00: matches.
  Shrine kill makes super troopers: matches. Troopers 100 + 2/min: matches (all `macro.md`).
- **Who says it**: 4 authors (widely repeated): dew [dew-macro], Deadlock Bible editorial team [bible-waves], Metro
  Deadlock [yt-sY0iicBlgcs], Midknight [yt-zT3dcwlxufE]; 3 post-patch.
- **Who disagrees**: none found.

### Hold your decisive ability until the enemy commits
- **Principle**: In late fights don't open with everything: hold the ult or key ability until the enemy has used
  theirs or committed, then enter from the side; save a reactive ability for their obvious high-value cast.
- **Reason**: Counterable ults hit far more targets on a distracted enemy (Deathy); CC knocks you out of a channelled
  ult, so bait it first (MikeSwift); one well-timed ability decides fights when everyone is fully built (MOBA Joba);
  key enemy abilities have a sound cue you can react to (Cac2510_). Early, ults matter less, so spend freely.
- **Checkable facts**: none.
- **Who says it**: 4 authors (widely repeated): Deathy [yt-6QUckxgfuzw], MOBA Joba [yt-DLZ3Lg5a--s], MikeSwift
  [yt--k9wju_Q_pA], Cac2510_ [yt-kr7A_AvsYgQ]; 4 post-patch.
- **Who disagrees**: none found.

### Late, a death costs the game: group as six and ask what dying gives them
- **Principle**: Do not six-man at 15 min, but late do: roam as six, keep head-on fights 6v6, don't walk deep alone.
  Before a fight ask where they are, whether it is needed now, and what happens if you die; staying alive often beats
  an extra kill.
- **Reason**: Late respawns are long, so one pick lets the enemy take Mid Boss, several objectives or the base.
- **Checkable facts**: respawn 40-70 s late / "almost a minute at 30": matches (70 s at 30:00, 85 s at 40:00, `macro.md`).
- **Who says it**: 3 authors (some): AndrewChicken [yt-ptd5MmdqIZE], Tangerine [yt-zjnLopdtpdg], MOBA Joba
  [yt-DLZ3Lg5a--s]; 2 post-patch.
- **Who disagrees**: none found.

### Cooldown items: buy for what you actually wait on
- **Principle**: For a fight-deciding ultimate, Refresher (two ults in one fight) beats cooldown reduction; cooldown
  items pay most when they shorten item actives you wait for (Vortex Web), not a few seconds off an ability.
- **Reason**: Top-rank fights cluster on objective timers, so a long ult is needed about once per 4 minutes; having it
  twice in the deciding fight matters more. In fights you mostly play around item cooldowns.
- **Checkable facts**: Refresher resets all ability cooldowns, 300 s cooldown: matches. Transcendent Cooldown reduces
  ability and item cooldowns: matches (`out/items.md`). "Ult needed about once per 4 min": not in our pages.
- **Who says it**: 2 authors (some): AShires [yt-sbHLsjvtn-A], Dreamer [yt-QpUUlNRkZMM]; 0 post-patch.
- **Who disagrees**: Reddit user [rd-1y674tb c:19t8fr1ns2ude]: utility supports should prioritise cooldown reduction.

### With the Rejuvenator: don't all run at the tier-3 Walker
- **Principle**: With the buff, first fix side waves, fake pressure on the Walker so they over-rotate, and send one or
  two to the base guardians and then a Shrine.
- **Reason**: A tier-3 Walker burns all your respawns and often the fight; base guardians are the better target once
  side lanes have priority; the buff lasts about 3 minutes, so there is no rush.
- **Checkable facts**: buff lasts 3 min: matches (180 s, `macro.md`).
- **Who says it**: 1 author (single source): Midknight [yt-zT3dcwlxufE]; 1 post-patch.
- **Who disagrees**: none found (argues against the common all-in on the Walker).

### Take one Shrine, reset, come back
- **Principle**: When sieging, take one Shrine, reset, and return at full health for the second.
- **Reason**: A full-health return beats a drawn-out low-health siege.
- **Checkable facts**: Shrines invulnerable until a base guardian pair falls: matches. Shrine 5,000 then 10,000 HP:
  matches (`macro.md`).
- **Who says it**: 1 author (single source): Deadlock Bible editorial team [bible-objectives]; 1 post-patch.
- **Who disagrees**: none found.

### Fight when their carry is dead and yours is alive
- **Principle**: Focus the enemy's richest hero and trade your death for theirs; fight when their carry is down and
  yours is up, avoid fights when yours is missing.
- **Reason**: One carry holds most of a team's net worth, so removing them decides the fight.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Tangerine [yt-zjnLopdtpdg]; 1 post-patch. (MOBA Joba [yt-DLZ3Lg5a--s]
  separately says pick out-of-position or casting targets over the nearest one.)
- **Who disagrees**: none found.

### In a lull, farm safely for the deciding fight
- **Principle**: With no Urn, Rift or Mid Boss up, both teams farm boxes and camps safely and wait.
- **Reason**: The more souls you bring to the game-deciding fight, the better.
- **Checkable facts**: Mid Boss respawn 7/6/5 min, Urn every 5 min from 10:00, Rift every 7 min from ~12:00: matches
  (`macro.md`).
- **Who says it**: 1 author (single source): HERESY [think-eternus-heresy]; 0 post-patch.
- **Who disagrees**: none found.

### Re-itemise to what is killing you; try to end before 45
- **Principle**: Past ~30 min, check what killed you recently and swap vitality items to that damage type; sell and
  replace freely. Aim to finish before about 45 minutes.
- **Reason**: Items are not commitments; by ~45 min both teams are fully built, advantages vanish and hard counters
  decide.
- **Checkable facts**: "end before 45": not in our pages.
- **Who says it**: 1 author (single source): Ecoest [yt-QIy7P1Y4jOI] (self-described low rank); 1 post-patch.
- **Who disagrees**: none found.

### Unstoppable: channelled ult, crystal contest, or a capped carry
- **Principle**: Buy Unstoppable if you have a channelled high-impact ult (Seven, Dynamo), are a frontliner punching
  the Rejuvenator crystal, or are a carry capping a build; except on Dynamo, not before ~25k souls.
- **Reason**: Games are decided at the mid pit crystal, and being stunned off it or out of a channelled ult loses them.
- **Checkable facts**: immune to stun/silence/sleep/root/disarm, 5.5 s, 60 s cd, not castable while stunned: matches
  (`out/items.md`). Storm Cloud 7 s and Singularity 2.75 s channels: matches (`seven.md`, `dynamo.md`). Crystal needs
  heavy melee: matches (`macro.md`). Abrams "has no built-in CC immunity": differs: his ult T3 grants 5 s Unstoppable.
- **Who says it**: 1 author (single source): HERESY [optional-items]; 0 post-patch.
- **Who disagrees**: counter-video author [counter-video]: defaults to Indomitable vs hard CC.

### Save for Ethereal Shift late
- **Principle**: Late without Counterspell, save for Ethereal Shift; with both, shift through hard CC then parry.
- **Reason**: After the shift you keep move speed and spirit resist for 5 s, far longer safety than a 0.8 s parry.
- **Checkable facts**: invulnerable 4 s, then SP 20, 30% spirit resist, 3 m move speed for 5 s, 37 s cd: matches.
  Counterspell 0.8 s window, 23 s cd: matches (`out/items.md`).
- **Who says it**: 1 author (single source): HERESY [optional-items]; 0 post-patch.
- **Who disagrees**: none found.

### Big items have diminishing returns
- **Principle**: The first T4 is a huge spike; the fourth adds much less; same for a second T3 after the 4.8K spike.
- **Reason**: You are already strong, so each extra big item adds relatively less.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Midknight [itemize-video]; 0 post-patch.
- **Who disagrees**: none found.

### Gun out-scales spirit over a long game
- **Principle**: Weapon % items keep scaling; over a long game gun items out-scale spirit items.
- **Reason**: Weapon % bonuses multiply base weapon damage, which grows with every boon.
- **Checkable facts**: base bullet damage grows per boon: matches (e.g. Lash +0.326/boon, `ontology/heroes/lash.md`);
  the out-scaling claim is opinion.
- **Who says it**: 1 author (single source): Midknight [itemize-video]; 0 post-patch.
- **Who disagrees**: none found.

### Tankbuster gets better late; don't rush it
- **Principle**: %-health items like Tankbuster grow with enemy HP; don't rush them because they look big on
  end-game scoreboards.
- **Reason**: 7.5% of ~1,400 HP is ~105; of a few thousand it is 200+; it ignores spirit resist.
- **Checkable facts**: "percent max health": differs: our page says 7.5% of *current* health, weaker as the target
  loses HP (`out/items.md`). Ignores spirit resist: matches.
- **Who says it**: 1 author (single source): Midknight [itemize-video]; 0 post-patch.
- **Who disagrees**: none found.

## You are the carry / scaler
**How to recognise it**: your hero is a farm-dependent scaler (sources name Wraith, Victor, Seven, Warden, Venator,
Graves, gun Lady Geist, Mina); on the scoreboard you should hold the largest souls share on your team. No source gives a
share threshold; one gives a souls/min benchmark (see Bare recommendations in the summary).

### Take a solo side lane
- **Principle**: The main carry asks for a side lane and farms it alone, ideally the one with a Guardian and away from
  the first Urn drop-off; swap sides for a clearly better matchup. Until ~20 min the job is to match the enemy
  side-laner, shove and take camps.
- **Reason**: Solo waves pay one player more per wave; carries need souls and mid game is where they get them; away
  from the drop-off keeps the carry out of early fights; at high rank a bad matchup costs more.
- **Checkable facts**: trooper souls split 1.00 / 0.54 / 0.36 per player for 1 / 2 / 3 near: matches (`macro.md`).
- **Who says it**: 6 authors (widely repeated): Paz [yt-2nnVJR_gCqM], Arcus (coach) [yt-WX-j7kwZtEk], IAmBerryBad
  [yt-lkK2pqSEEhk], rangerns [yt-zERLgyPkGMg], Midknight [yt-zT3dcwlxufE], Ecoest [yt-QIy7P1Y4jOI]; 5 post-patch.
- **Who disagrees**: none found.

### Farm to your item spike, then show up and fight
- **Principle**: Before the spike (first big ~6K item, ult up), take only forced fights and keep farming; don't abandon
  an item timing to arrive late to a fight you judge lost. Once the key item lands, stop hiding: show up and fight.
  Some put the bar at matching the enemy carry's souls or a big lead first.
- **Reason**: Before the spike your death risk is high and your value low; right after it you are strongest relative
  to others, and staying off the map leaves the team a man down while the edge fades. A scaler joining a 4-5 player
  fight gets a tiny split.
- **Checkable facts**: Unstoppable, Infuser, Escalating Exposure cost 6,400: matches (`out/items.md`). Four-way kill
  split ≈140 at ~12 min: matches (0.175 x 800, `macro.md`). "~1k souls/min target": not in our pages.
- **Who says it**: 8 authors (widely repeated): Metro Deadlock [yt-sY0iicBlgcs], ftFades [yt-SntfDJYhb5Y], dew
  [dew-macro], AVG [fight-or-farm-avg], IAmBerryBad [yt-lkK2pqSEEhk], Reddit user [rd-1ybro39 c:19tkq0zbveo75],
  MikeSwift [yt--k9wju_Q_pA], Reddit user [rd-1ydnfbg c:19toblsi0b29u]; 5 post-patch.
- **Who disagrees**: Reddit user [rd-1y61u5z]: past ~10 min everyone should be positioned for kills; farm
  hard only right before a 6,400 item. Metro and ftFades warn against carries who keep farming past the spike.

### At early objectives, don't hard-commit; trade a Walker or hold the lane
- **Principle**: At the first Rift (or an Urn fight) the carry joins only if fed with a fight-winning ult ready, or if
  the fight is on the way and they are strong right now, backing out if it goes badly. Otherwise pressure or take a
  Walker on the far side, or hold your lane against a split pusher. Show up for Mid Boss (~20 min) and later Rifts.
- **Reason**: A carry with weak mid-game fights gains more from free Walker damage; a carry still needs money, so dying
  costs more than the fight gains; leaving a split pusher alone loses your Walker; by Mid Boss time the carry is
  strong and that fight decides the game.
- **Checkable facts**: none.
- **Who says it**: 5 authors (widely repeated): Paz [yt-2nnVJR_gCqM], Metro Deadlock [yt-sY0iicBlgcs], Reddit user
  [rd-1ybro39 c:19tkaztaf9iir], rangerns [yt-zERLgyPkGMg], fatc_dl [yt-vN2POqkv0fk]; 3 post-patch.
- **Who disagrees**: Piggy [yt-Wc1Se8e2gzU]: the team must contest the first Rift.

### Don't go deep blind; count the missing enemies
- **Principle**: A slow carry with no escape should not farm the jungle or split push deep when enemies are unseen;
  before taking a Walker alone or with one teammate, count how many enemies are missing. Isolated solo/duo kills on the
  enemy side-laner are the good way to grow a lead.
- **Reason**: Without mobility you get caught 2v1 and lose thousands of souls of momentum; "pressure elsewhere" does
  not make a Walker safe, the number who can arrive does; fewer sharers means more souls each.
- **Checkable facts**: kill souls per participant fall with more sharers (1.25 / 0.575 / ... of base): matches. Walker
  souls 40% to nearby heroes: matches (`macro.md`).
- **Who says it**: 3 authors (some): Tinjus [yt-fYAnjrHmCJk], fatc_dl [yt-vN2POqkv0fk], IAmBerryBad [yt-lkK2pqSEEhk];
  1 post-patch.
- **Who disagrees**: none found.

### Never let a wave die unattended
- **Principle**: Leave a camp unfinished to catch your wave; take boxes and camps only in the downtime after the wave is
  pushed. Exception: something bigger, like the 5-minute bridge buff in a hard lane.
- **Reason**: Waves are the most reliable and largest income; uncaught wave souls are gone; troopers top the soul
  breakdown of fed players.
- **Checkable facts**: bridge buff first spawns at 5:00: matches (`macro.md`). "Troopers are always the top source":
  not in our pages.
- **Who says it**: 2 authors (some): IAmBerryBad [yt-lkK2pqSEEhk], Reddit user [rd-1y61u5z c:19t828kckp1dv]; 1 post-patch.
- **Who disagrees**: none found.

### A snowballing carry takes every spare wave, camp and buff
- **Principle**: A hero that snowballs with souls keeps taking extra waves, camps and buffs even while the team is
  active.
- **Reason**: Souls are never wasted on a snowballing carry (Nik Krajnc); BasimZB has had the most success taking
  everything, and calls it a personal style.
- **Checkable facts**: none.
- **Who says it**: 2 authors (some): Nik Krajnc [yt-u_Sieyq31sQ], BasimZB [yt-ZuDZghmBX54]; 2 post-patch.
- **Who disagrees**: none found (the same Nik row says low-soul-need heroes should leave these to teammates).

### Weak early? Buy one item that lets you fight sooner
- **Principle**: On a gun build or a scaler weak early (Wraith named), pick up an early item that makes you playable
  before the late game: Trophy Collector, or Headhunter before returning to the normal build.
- **Reason**: Gun builds struggle early-mid; Trophy Collector's sprint and soul ramp carry you to late (Sensu); an early
  fighting item lets you put urgency on the game instead of waiting to scale (Parzelion).
- **Checkable facts**: Trophy Collector stacks sprint speed and souls per minute on kills/assists: matches (`out/items.md`).
- **Who says it**: 2 authors (some): Sensu [yt-zxJyhMbDtmE], Parzelion [yt-MQhxKCADVjE]; 2 post-patch.
- **Who disagrees**: none found.

### Carry counters are few and defensive
- **Principle**: A carry buys survival counters (Spellbreaker, Indomitable, Unstoppable, Ethereal Shift) right before a
  big fight, or a gun on-hit counter when one enemy is the problem (Inhibitor, Crippling Headshot), then goes back to
  damage. Healbane and Mystic Vulnerability are the named exceptions.
- **Reason**: Every utility slot on a carry is a damage item not bought, and a carry must stay alive to deal damage.
- **Checkable facts**: Inhibitor −30% outgoing damage: matches. Crippling Headshot −16% bullet and spirit resist:
  matches (`out/items.md`).
- **Who says it**: 2 authors (some): counter-video author [counter-video], GuyWitaMustache [counter-guywita]; 0 post-patch.
- **Who disagrees**: none found.

### Cultist Sacrifice: rush it, spend it on Hard camps
- **Principle**: Rush Cultist Sacrifice (~8 min) over greens and use it on Hard (tier-3) camps as soon as waves are
  shoved.
- **Reason**: Using it on the big camp every time adds up to a large soul lead (he dislikes that it ties you to farming).
- **Checkable facts**: Hard camp unit ~200-234 souls: matches (189 base +1.5%/min, ~212 at 8:00, `macro.md`). Hard camps
  first spawn at 8:00: matches. "~600 souls per camp": not in our pages (camp sizes unknown).
- **Who says it**: 1 author (single source): Tinjus [yt-fYAnjrHmCJk]; 1 post-patch.
- **Who disagrees**: none found.

### Losing lane: don't follow your partner into bad trades
- **Principle**: In a bad matchup, protect your HP and keep catching waves until your spike (item plus ult); back off
  while the enemy holds an early fight-winning ult, then punish their mistake.
- **Reason**: Dying with your partner turns one death into two and costs waves; staying alive kept him near even in
  souls with zero kills, and the lane flipped once their ult was spent.
- **Checkable facts**: his souls example (≈4.5K vs 4.9K, +1.6K from kill, wave and Guardian): not in our pages
  (match anecdote).
- **Who says it**: 1 author (single source): IAmBerryBad [yt-lkK2pqSEEhk]; 0 post-patch.
- **Who disagrees**: none found (argues against "laning does not matter").

### In fights, play behind your frontline
- **Principle**: The gun carry stays behind the frontline keeping up DPS and does not chase low-HP targets; late, hit
  the Shrine or objective instead of walking into a fight.
- **Reason**: Chasing puts the carry out of position; its damage is worth more alive.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): fineokay [yt-rFwmwQkhpl8]; 0 post-patch.
- **Who disagrees**: none found.

## You are a tempo / active hero (not the carry)
**How to recognise it**: your hero is strong early-mid or a playmaker / assassin (sources name Infernus, Bebop, Drifter,
Yamato, Shiv, Haze, Paradox, Holliday, Abrams); you need fewer souls than your carry. No souls threshold is given.

### Leave the side waves to the carry and roam
- **Principle**: Non-carries let soul-hungry carries take side lanes and solo waves; box or jungle nearby, hold waves
  when the carries are pushed, and join a kill only if needed to secure it. A playmaker who got ahead should spend the
  lead getting others ahead, not farming.
- **Reason**: Shared waves and kills split souls away from the hero who scales best with them; low-economy heroes stay
  useful poor, carries need the lead to matter; a slow-farming playmaker cannot hold a lead alone into late.
- **Checkable facts**: two players on a wave = 108% total: matches. Kill team totals 125 / 115 / 85 / 70 / 55%: matches.
  Six sharers "under half": differs: our page says 50% (`macro.md`). Killer 79% / assister 36% for two: matches
  (2.2 : 1 ratio, `macro.md` [inferred]).
- **Who says it**: 5 authors (widely repeated): Rgpenguin [yt-Cw9C_NjaWPE], AndrewChicken [yt-ptd5MmdqIZE],
  Reddit user [rd-1yazqwb c:19tir6agjqkaq], Nik Krajnc [yt-u_Sieyq31sQ], Paz [lane-guide-paz]; 3 post-patch.
- **Who disagrees**: none found.

### Tempo heroes fight constantly and try to end early
- **Principle**: Use the hero's early strength: fast camp clears between waves, gank often, take objectives off picks,
  steal jungle, join almost every fight; don't play it as a late carry, and play safer once it falls off (~30 min).
- **Reason**: Tempo heroes earn through kills, assists and pushes and want to snowball and end before counter items and
  late carries arrive; an always-on kit can press any time.
- **Checkable facts**: "falls off around 30 min": not in our pages.
- **Who says it**: 4 authors (widely repeated): Reddit user [rd-1ydnfbg c:19tobhnd6ap8i], Reddit user
  [rd-1ydnfbg c:19ttfqnpuyjb8], Reddit user [rd-1ybro39 c:19tkq0zbveo75], AVG [fight-or-farm-avg]; 3 post-patch.
- **Who disagrees**: Reddit user [rd-1ydnfbg c:19tob3a55ou9t]: calls Infernus a late-game carry.

### Assassins hunt, they don't farm hard camps
- **Principle**: A burst/assassin hero takes easy farm and spends its time hunting isolated, low-HP or overextended
  targets (solo carries, supports) with the team, while the carry farms the side lane.
- **Reason**: It clears camps badly and gains souls fastest from kills; assassins equalise through picks.
- **Checkable facts**: none.
- **Who says it**: 2 authors (some): Tangerine [yt-zjnLopdtpdg], Ecoest [yt-QIy7P1Y4jOI]; 2 post-patch.
- **Who disagrees**: none found.

### Pick heroes buy one offensive counter so the catch dies
- **Principle**: Pick heroes / roamers take one defensive green plus one offensive counter (Slowing Hex, Silence Wave,
  Cursed Relic, Knockdown, Capacitor) aimed at the enemy's most impactful player or the comp's shared dependency
  (abilities -> Silence Wave, guns -> Disarming Hex, tanks -> Decay, fliers -> Knockdown).
- **Reason**: A pick hero must convert catches into kills; roamers are always near the important enemies.
- **Checkable facts**: Capacitor slows, blocks stamina and silences movement: matches. Knockdown 0.5 s stun after 2 s:
  matches (`out/items.md`).
- **Who says it**: 2 authors (some): counter-video author [counter-video], GuyWitaMustache [counter-guywita]; 0 post-patch.
- **Who disagrees**: HERESY [optional-items]: Knockdown only on heroes with CC to follow up.

### Ult-reliant heroes anchor a side lane
- **Principle**: Always-on kits (Yamato, Drifter, Shiv) must win lane and roam with the lead; ult-reliant, slow heroes
  (Venator, Graves) anchor a side lane and let enemies come to them.
- **Reason**: A hero strong only while the ult is up has impact only then, however rich.
- **Checkable facts**: Venator ult cooldown 160 s: matches (`ontology/heroes/venator.md`).
- **Who says it**: 1 author (single source): AVG [fight-or-farm-avg]; 0 post-patch.
- **Who disagrees**: none found (AVG: roles shift with patches).

### Burst heroes: short trades, commit at half HP
- **Principle**: Use the cheap, non-committal ability on cooldown and back off; commit to a 1v1 only when the target is
  about half HP.
- **Reason**: Burst heroes lose extended trades; a lifesteal ability out-sustains over repeated short trades, and a
  half-HP target falls to one burst cycle.
- **Checkable facts**: Lash Flog 9 s cooldown: differs: our page says 26 s base, 10 s after T2 (`ontology/heroes/lash.md`).
  Flog heal 40%, 55% at T3: matches. T3 +80 damage: matches. Ground Strike ~0.5 s lock: not in our pages.
- **Who says it**: 1 author (single source): Deathy [yt-6QUckxgfuzw]; 1 post-patch.
- **Who disagrees**: none found (argues against opening with Ground Strike).

## You are a support
**How to recognise it**: your hero is a support / value player (sources name Nurse Harrow, Rem, Paige); you will
usually hold one of the smaller souls shares on your team. No threshold given.

### Stay near allies; hover the carry
- **Principle**: After lane, play around the strongest teammate from behind, leave side lanes to side-laners, and lurk
  near (not on) the carry's lane boxing and scouting; on the enemy half go quick in, quick out.
- **Reason**: Close enough to help when the carry is jumped without wasting farm time; a support with no escape dies the
  first time it is caught alone; supports multiply allies.
- **Checkable facts**: "31% of time near an ally" (one coached player): not in our pages.
- **Who says it**: 3 authors (some): Paz [yt-2nnVJR_gCqM], Coach Fel [yt-oD-pjHIWrKI], Ecoest [yt-QIy7P1Y4jOI]; 2 post-patch.
- **Who disagrees**: none found (Paz: the "support" label is misleading; value players can carry).

### Supports buy counters early
- **Principle**: Supports mostly buy counters, as early as possible, beside Rescue Beam / Heroic Aura.
- **Reason**: Supports are in every early skirmish, and early counters land before carries own Dispel.
- **Checkable facts**: none.
- **Who says it**: 2 authors (some): counter-video author [counter-video], GuyWitaMustache [counter-guywita]; 0 post-patch.
- **Who disagrees**: none found.

### Utility supports prioritise cooldown reduction
- **Principle**: A supportive spirit hero whose abilities carry utility prioritises cooldown reduction.
- **Reason**: Utility cooldowns can decide team fights, and you deal damage more often.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Reddit user [rd-1y674tb c:19t8fr1ns2ude]; 1 post-patch.
- **Who disagrees**: AShires [yt-sbHLsjvtn-A] and Dreamer [yt-QpUUlNRkZMM]: ability cooldown is weak; buy Refresher or
  shorten item actives.

### Knockdown only with CC to follow up
- **Principle**: Buy Knockdown only on supports with direct CC to follow (Paige, not Rem); as a pure counter, Slowing Hex
  or Cursed Relic do better.
- **Reason**: It is only strong when it sets up your own skill shots ("terrible win rate" otherwise).
- **Checkable facts**: 0.5 s stun after 2 s, longer vs airborne, 35 s cd, 3,200: matches (`out/items.md`). Win rate: not
  in our pages.
- **Who says it**: 1 author (single source): HERESY [optional-items]; 0 post-patch.
- **Who disagrees**: GuyWitaMustache [counter-guywita]: roamers/supports buy it early; Ecoest [yt-QIy7P1Y4jOI]: Knockdown
  vs fliers.

## You are a tank / frontline
**How to recognise it**: your hero is a frontliner (sources name Abrams, Warden, Mo & Krill); high max health (compare
the hero's max-health rank in `ontology/heroes/`). No threshold given.

### Resists on big HP pools, avoidance on small ones
- **Principle**: Tanks stack resist situationals (Plated Armor, Spirit Resilience); squishy heroes prefer items that
  avoid damage outright (Warp Stone, Counterspell, Dispel, Ethereal Shift), e.g. Ethereal Shift against a point-and-click
  ult.
- **Reason**: A resist multiplies your HP, so the same % buys more effective HP on a big pool; no defence item saves a
  fragile hero from a lethal targeted ult.
- **Checkable facts**: Mina 630 HP, lowest of 45: matches (`ontology/heroes/mina.md`). Pocket and Vindicta "squishy":
  differs: by base HP they rank 16th and 26th. The multiplication is arithmetic, not stored.
- **Who says it**: 3 authors (some): HERESY [optional-items], Xhitoman [yt--lEyasEsFZg], counter-video author
  [counter-video]; 1 post-patch.
- **Who disagrees**: GuyWitaMustache [counter-guywita]: frontliners want movement and longevity (Warp Stone, Stamina
  Mastery, Heroic Aura) rather than pure resist stacking.

### Anchor the lanes that need pushing, soak ganks
- **Principle**: In mid game a frontliner anchors lanes that need pushing and soaks ganks.
- **Reason**: Frontliners stabilise and waste enemy time.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Ecoest [yt-QIy7P1Y4jOI]; 1 post-patch.
- **Who disagrees**: none found.

### %-health and execute damage counter big-HP tanks
- **Principle**: Treat percent-health and execute abilities (Pocket's Affliction, Shiv's execute) as hard counters to a
  high-HP, shield-based tank.
- **Reason**: Their damage scales with your large pool, and Shiv's execute ignores shields.
- **Checkable facts**: Shiv's execute goes through shields: not in our pages.
- **Who says it**: 1 author (single source): fatc_dl [yt-vN2POqkv0fk]; 0 post-patch.
- **Who disagrees**: none found.

## Your hero's kit (other role signals)
**How to recognise it**: from the hero pick alone (kit features); not visible as numbers.

### Spirit Snatch on heroes whose abilities melee several enemies
- **Principle**: Spirit Snatch is far above its price on heroes whose abilities deliver melee hits to several enemies
  (Drifter, Billy, Viscous, Calico, Lash); other heroes get single-target value and risk a parry.
- **Reason**: It steals spirit resist and spirit power per hero hit, and the stolen power raises damage on the rest,
  with no parry risk when an ability delivers the melee. Lifestrike heals only once per multi-hit.
- **Checkable facts**: costs 3,200: matches. 12% spirit resist, 25 spirit power, 6 s cd, −30% on light melee: matches.
  Lifestrike 1.5x cooldown on light melee: matches (`out/items.md`). Applies to every hero hit by one melee: not in
  our pages.
- **Who says it**: 1 author (single source): Melee Infernus [yt-GIRquG8svd8]; 1 post-patch.
- **Who disagrees**: none found.

### Outrange the lane: let the wave rest on your side
- **Principle**: If your lane out-ranges theirs, delay the wave so it meets nearer your tower; against a close-range lane
  push hard or jump them instead.
- **Reason**: Enemies must leave cover to farm, so range turns into damage and zoning with a long walk back for them.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Nik Krajnc [yt-u_Sieyq31sQ]; 1 post-patch.
- **Who disagrees**: none found.

## Team composition
**How to recognise it**: the hero picks on both teams (scoreboard). States: no frontline, two or more farm carries,
a healer on your team, pick heroes vs team-fight heroes, bullet-shred plus gun heroes.

### Draft to fill your team's gaps
- **Principle**: Pick from your pool what your own team lacks: generally two side-lane farmers (one a scaling mouse-1
  carry), a frontline, a pick hero, a support, a flex. Side-lane priority goes to heroes that need early farm.
- **Reason**: A team with no mouse-1 scaler gets outscaled; zero tanks with only squishy backliners loses; the enemy can
  still change picks, so your own team is the reliable thing to plan around; fewer side-lane farmers each get more.
- **Checkable facts**: none.
- **Who says it**: 2 authors (some): Midknight [yt-zT3dcwlxufE], AVG [yt-wQCYfKbIkW4]; 1 post-patch.
- **Who disagrees**: ftFades [yt-SntfDJYhb5Y]: in solo queue avoid teammate-dependent heroes (Nurse Harrow) and pick
  high-agency ones instead.

### Several farm-hungry heroes: don't split waves
- **Principle**: With several carries, don't argue when a teammate shadows your lane; take other income (the Urn) or
  rotate to a lane you can farm alone. A flexible hero holds waves so the carries farm.
- **Reason**: You only get part of each shared wave anyway, so a delivered Urn is worth more; the flex hero stays
  useful without souls.
- **Checkable facts**: none.
- **Who says it**: 2 authors (some): IAmBerryBad [yt-lkK2pqSEEhk], Reddit user [rd-1yazqwb c:19tir6agjqkaq];
  1 post-patch.
- **Who disagrees**: none found.

### Solo queue: pick high-agency heroes
- **Principle**: Pick heroes that win 1v1s or 1v2s and are good early and late (Warden, Vyper, Lady Geist); avoid heroes
  under 50% win rate in top-rank tables.
- **Reason**: A teammate-dependent hero cannot carry a lobby you are better than; a strong hero you skip may go to the
  enemy.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): ftFades [yt-SntfDJYhb5Y]; 1 post-patch.
- **Who disagrees**: Midknight [yt-zT3dcwlxufE]: wants a support in the ideal comp.

### Pick one plan: picks or grouped objectives
- **Principle**: With pick heroes (Haze, Drifter) and team-fight heroes (Violet, Nurse Harrow, Rat King), commit to one
  plan: set up picks, or force objectives together; split 1v1s lose on both fronts.
- **Reason**: Doing neither leaves no control and the enemy takes Mid Boss.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): pot_dl [yt-_vn3iy98W3Q]; 0 post-patch.
- **Who disagrees**: none found.

### A healer behind you: trade aggressively as frontline
- **Principle**: With a healer (Nurse Harrow (?)) on your team, a frontliner can play far more aggressively.
- **Reason**: The healer keeps topping you up, so trades that would be bad become fine.
- **Checkable facts**: none.
- **Who says it**: 1 author (single source): Adam [yt-3dmdfiTiuKI]; 0 post-patch.
- **Who disagrees**: none found.

### Bullet-resist shred pairs with gun heroes
- **Principle**: Pair bullet-resist shredders (Rat King) with gun heroes (e.g. a slow gun carry like Venator), not with
  spirit heroes.
- **Reason**: Bullet resist shred only raises weapon damage.
- **Checkable facts**: Rat King's rats reduce bullet resist per bite: matches (`ontology/heroes/rat-king.md`). Example
  target at −19% / −40%: not in our pages.
- **Who says it**: 1 author (single source): Piggy [yt-Wc1Se8e2gzU]; 0 post-patch.
- **Who disagrees**: none found.

## Learning a hero or the game
**How to recognise it**: not on the scoreboard; kept short because it shapes how a build is read.

### Use strong builds, but learn why each item is there
- **Principle**: Play strong published (ideally annotated) builds and ask why each item is there and when each optional
  applies; once you know the hero, lay 3-4 builds side by side, keep the shared items and turn contested slots into
  pick-one blocks (Tesla or Toxic Bullets; Counterspell or Dispel).
- **Reason**: Each item answers a hero need (Wraith opens Monster Rounds for weak wave clear, upgrading to Cultist
  Sacrifice for the farming she must do); pick-one blocks let you adapt mid-match without scanning the shop.
- **Checkable facts**: Monster Rounds +25% weapon damage / bullet resist vs NPCs: matches. Upgrades into Cultist
  Sacrifice, 170% bonus souls: matches (`out/items.md`). "Wraith has poor lane clear": not in our pages.
- **Who says it**: 3 authors (some): Reddit user [rd-1uwr4g4 c:oxldfpo], Reddit user [rd-1uwr4g4 c:oxmk5cy],
  Reddit user [rd-1uwr4g4 c:oxleaze]; 0 post-patch.
- **Who disagrees**: three commenters [reddit-start-building c:oxlckqm, c:oxle8e9, c:oxmdmh2]: stick to top builds for
  ~100 hours first (no reason given); one [c:oxlny9z]: make builds as early as you like, the only cost is a lower rank
  for a while.
