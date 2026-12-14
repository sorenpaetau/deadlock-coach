# Situations: Souls lead, fed enemies, banked souls and full slots (part 2: ahead, fed enemy, souls and slots)

> **How to read the source lines** (recounted 2026-12-13 by `data_tools/recount_sources.py`, after
> `playbook/REDTEAM.md`). Each "Who says it" gives two separate figures: *named creators* (video channels and
> written guides; how many published after the change the reason depends on, 2026-11-26 or, for the Rift,
> 2026-11-30; how many state a rank in the source header, which is unverified and often the title describing the
> player shown) and *Reddit commenters* with the number of threads they came from. A thread counts once toward
> independence. The grade counts named creators only: widely repeated 4+, some 2-3, single source 1, Reddit only
> 0; Reddit comments support a grade but never raise it. A **Reason check** marks a stated reason that our fact
> pages do not support; the principle is kept so you can see that guides say it.

Opinion layer. Paraphrased from creator videos, written guides and Reddit (see `playbook/sources.md`, Run 4/5 tags `yt-<id>` /
`rd-<postid>` and older tags). Index: [situations.md](../situations.md).
Part 1 (behind in souls, roughly even): [economy_behind_even.md](economy_behind_even.md).

Reading the scoreboard for this page: compare your team's total souls with the enemy's, each player's souls with
the enemy team's average, unspent souls in hand, the number of filled item slots, and the clock. Many sources
predate the 2026-11-26 patch, which changed the comeback rules.
The trailing team's Rift resistances were removed on 2026-11-30 (`ontology/mechanics/macro.md`): reasoning that
rests on them is marked "stale since 2026-11-30" and not counted.

## Ahead in souls (including "you are the fed one")
**How to recognise it**: your team's souls clearly above the enemy's, or your own souls above the enemy team's
average. From 10:00 a player richer than the enemy average gets a longer respawn, scaling from 0% to 20% richer and
fully applied by 25:00 (+6 to +22 s) (`macro.md`; DuckFilms and HERESY give the same 0-20% band).

### Far ahead: your death is expensive, so don't chase and stay grouped
- **Principle**: when you are the richest player, play your life more carefully: stay grouped with teammates near
  you, don't trickle in, don't be first to engage, don't chase uncertain kills, don't walk alone into the enemy
  jungle to shop, and don't push into five missing enemies (or assume only the enemies on the minimap are there).
  When the enemy is about to force a hard push, fix the waves and don't die; take more care still after 20-25 min.
- **Reason**: a rich player's respawn is the longest on the map, so a death gives the enemy a free window for
  objectives and lets them steal jungle and catch up; chasing also wastes farming time. Late timers reach a minute
  or more and grow with your lead, so one careless death can cost Walkers and a wipe (one Reddit anecdote: a 20k
  lead lost this way [rd-1yb09pb]).
- **Checkable facts**: penalty ramps 0% to 20% richer, from 10:00, full at 25:00, +6 to +22 s: matches
  (`macro.md`); "was 15-30%": not in our pages; "from 15% richer, full only at 30%" [yt-YpjZEX3cLDU]: differs
  (0-20% in `macro.md`); timers of 45-80 s around 17-26 min: consistent with 38 s at 20:00 and 70 s at 30:00 plus up
  to 22 s (`macro.md`); respawn 8 s at 5 min and 70 s at 30 min [yt-o6LRaHE_ZUI]: matches; 30 s at 20 min: differs:
  38 s (`macro.md`); "longer once more than 15% richer" [yt-o6LRaHE_ZUI]: differs (0-20% ramp); "+10 to +25 s for the
  richest" [yt-9SdKexOqOo8]: differs: +6 to +22 s (`macro.md`); "about 18 s to 80 s", "60-80+ s late" [rd-1yb09pb]:
  consistent with 70 s at 30:00 and the 90 s cap (`macro.md`).
- **Who says it**: widely repeated: 12 named creators (7 after 2026-11-26, 4 state a rank) + 5 Reddit commenters (1
  thread): DuckFilms [yt-gwEul-FAWUk, yt-YUPVyxAro2Q], Tinjus [yt-fYAnjrHmCJk, yt-zHpRmHf_3Jo], IAmBerryBad
  [yt-lkK2pqSEEhk], GlutenSnake [yt-YpjZEX3cLDU], Rgpenguin [yt-Cw9C_NjaWPE], MOBA Joba [yt-DLZ3Lg5a--s], Adam
  [yt--15uvr9T5f0], fineokay [yt-rFwmwQkhpl8], Dreamer [yt-yEIh0cOCwYI], FiveKWatts [yt-SaWE1oSOQwE,
  yt-9SdKexOqOo8] (the carry keeps the lead by not dying), Sensu [yt-ob6P3Dszvjw], Daniway [yt-o6LRaHE_ZUI], Reddit
  user [rd-1yb09pb OP], Reddit user [rd-1yb09pb c:19tiqwny4k3sw], Reddit user [rd-1yb09pb c:19tiv6f2zk404], Reddit
  user [rd-1yb09pb c:19tj1ocwrqfk3], Reddit user [rd-1yb09pb c:19tkf1t10vdxf] (don't jump into a fight one or two
  hits from death).
- **Who disagrees**: Reddit user [rd-1yazqwb]: press an early lead into a fast win rather than play slow.

### Convert a lead by taking the enemy's farm, not by farming your own side
- **Principle**: with a lead, invade and steal the enemy's camps, boxes and Sinner's, help other lanes take
  Guardians, and track respawns to loop back; don't AFK-farm your own jungle. 8:00 is a strong moment to invade.
  After taking their Guardian (or a lane kill you can't turn into tower damage), take their side's boxes and camps
  first; one laner can roam while the other holds the lane, but only if he can survive alone.
- **Reason**: stealing is a double swing (you gain, they lose); every soul is worth more to the trailing team, so if
  both sides just farm the trailing team catches up; letting a far-behind enemy farm safely is how leads are thrown.
  A downed Guardian means their wave walks further, which buys time; a roam that only splits souls in another lane
  does nothing, and a feed by the one left behind gives the lead back [yt-o6LRaHE_ZUI].
- **Checkable facts**: Sinner's and Strong camps first spawn at 8:00, teleporters open at 8:00: matches
  (`macro.md`); lane minion camp at 2:00 (respawn "1:30") and boxes at 3:00: matches (Weak camp 2:00 / 85 s,
  breakables 180 s, `macro.md`).
- **Who says it**: widely repeated: 11 named creators (9 after 2026-11-26, 4 state a rank) + 2 Reddit commenters (2
  threads): HERESY [yt-Dd9EG1Zn1U8], ftFades [yt-SntfDJYhb5Y], Nik Krajnc [yt-u_Sieyq31sQ], Reddit user
  [rd-1ydnfbg], Eskay [yt-mOyPbucB8NI], AVG [fight-or-farm-avg], Paz [yt-2nnVJR_gCqM, lane-guide-paz], DuckFilms
  [yt-gwEul-FAWUk], Ecoest [yt-QIy7P1Y4jOI], Reddit user [rd-1yc1mxr], Daniway [yt-o6LRaHE_ZUI], Deathy
  [yt-6d-6FmQcKvI] (an advantage must be spent on something), Not Pine Tree [yt-6mWQhT7YkTY] (bare: lane won by 7
  min, take Sinner's and camps on their side, then rotate).
- **Who disagrees**: Eskay [yt-mOyPbucB8NI]: if a big spike is close, farm safely on your side until it lands;
  Tinjus [yt-zHpRmHf_3Jo]: with a huge lead against pick tools, taking it slowly is fine.

### A lead is worth what you convert it into: impact, not solo farm
- **Principle**: after winning lane, roam: gank other lanes, help losing ones; once ahead, turn kills into
  Walkers, Mid Boss or a lane push, and join the team for Rifts and Mid Boss. Farm selfishly only once you have
  "repaid" the team with impact. Once your core spikes are done and the team holds a big lead, stop farming and end.
- **Reason**: an unpressured enemy carry in another lane farms freely and overtakes you; kills alone don't win,
  objectives do; at 20 min a pick leaves the enemy unable to contest Mid Boss. Fights are the fastest way to grow a
  lead (taking a 1,000-soul bag is a 2,000 swing) [yt-UcfJFweSrWo]; kills are worth much more around 20 min, so one
  fight the fed player skips can turn a tie into 10k behind [yt-QyTYqL7dbdI]; a 30K lead is hard to come back from
  [yt-9SdKexOqOo8].
- **Checkable facts**: "2k souls up in lane is a 10-15% lead": not checkable in our pages; 1,000-soul bag = 2,000
  swing: arithmetic, consistent (a bag is the victim's dropped unsecured souls, `macro.md`); kills "+200 per minute"
  (speaker unsure) [yt-QyTYqL7dbdI]: differs: base bounty 200 + 50/min (`macro.md`).
- **Who says it**: widely repeated: 8 named creators (6 after 2026-11-26, 3 state a rank) + 3 Reddit commenters (3
  threads): MikeSwift [yt--k9wju_Q_pA], Rgpenguin [yt-Cw9C_NjaWPE, yt-UcfJFweSrWo], AVG [fight-or-farm-avg],
  Danscara [farm-danscara], Reddit user [rd-1y61u5z], MOBA Joba [yt-DLZ3Lg5a--s], Tangerine [yt-zjnLopdtpdg,
  yt-QyTYqL7dbdI] (the fed player groups for urn, Rift and Mid Boss), Deadlock Bible [bible-teamfights] (after a
  won fight, spend, then push), FiveKWatts [yt-9SdKexOqOo8], Reddit user [rd-1y6ckdc c:19t8kf35xd18l] (20k up: push
  to end instead of jungling idle), Reddit user [rd-1y4yo29 c:19t5ivmdrdvgh] (the richest player owes the team
  fights).
- **Who disagrees**: BasimZB [yt-1pnA523Or_w]: as the carry, keep being the richest, take souls over kills;
  Danscara himself says pure farming wins more often at low MMR.

### A lead is a timing window, and it holds better since the 2026-11-26 patch
- **Principle**: spend a soul lead while you are ahead of the enemy's next spike; don't throw an early lead with
  risky plays, and don't concede the game to late-game scalers. Any advantage counts (HP, ultimate up, items, the
  enemy having used his zipline boost): make them feel it, and use a lead to buy your counter before they can
  buy theirs.
- **Reason**: 500 souls is a big share of 2.5k and nothing at 50k; the patch cut comeback souls and jungle bounty,
  removed the trailing team's Rift resistances and raised the first-kill bonus, so leads snowball more. An unused
  advantage disappears (they heal, their ult comes back), and the trailing team gets more souls from everything, so
  an idle lead closes by itself [yt-o6LRaHE_ZUI].
- **Checkable facts**: first-kill bonus 175 (from 125): 175 matches (`macro.md`), the old value not in our pages;
  trailing Rift bonus full at a 20% deficit: matches (`macro.md`); trailing resistances removed: matches
  (`macro.md`); jungle bounty -5%: not in our pages; "2.8k souls gives 3 ability points": differs: thresholds give
  4 points by 2,600 (`economy_and_slots.md`); games end around 26-30 min in high elo: not in our pages; trailing
  team earns more from NPC sources: matches (`macro.md`).
- **Who says it**: widely repeated: 5 named creators (4 after 2026-11-26, 1 state a rank) + 2 Reddit commenters (2
  threads): POSHYPOP [yt-nkpDMW4bi9Y], HERESY [yt-l5wKOegakd4, yt-Dd9EG1Zn1U8], BasimZB [yt-ZuDZghmBX54], Reddit
  user [rd-1yazqwb], Daniway [yt-o6LRaHE_ZUI], Deathy [yt-6d-6FmQcKvI], Reddit user [rd-1yjaus6 c:19u0wuol9xyf5]
  (soul gaps matter most early, even out late).
- **Who disagrees**: Tinjus [yt-zHpRmHf_3Jo]: 41-50k ahead, growing the lead slowly and not dying was right; the
  comeback-closes-gaps sources under "Behind" (part 1, mostly pre-patch).

### Mid game ahead: lean your buys defensive
- **Principle**: when well ahead, tilt purchases toward vitality and defensive actives (not exclusively), and get
  the item that protects you (e.g. Unstoppable against kidnap/pick tools) before pressing the lead. Once your main
  damage items are done, spend the lead on survival (Cheat Death, Unstoppable, Infuser); a Glass Cannon carry far
  ahead into heavy gun damage with no frontline should take bullet resist before more damage.
- **Reason**: your boons already supply base damage, while a death gives the enemy comeback souls and you a long
  respawn; the answers to instant-kill combos are in the shop, not in more damage. With more souls you already
  out-damage enemies who have less health [yt-d1csS3QTzFU]; a death also costs a Glass Cannon stack and a big
  bounty [yt-FacOeXFs3qU].
- **Checkable facts**: Unstoppable blocks stun, silence, sleep, root and disarm: matches (`out/items.md`); Infuser
  active +30 spirit power: matches (`out/items.md`); Glass Cannon loses 1 of max 8 stacks on death, -13% max health:
  matches (`out/items.md`); "a bounty of about 3,000": not in our pages (base 1,200 at 20:00, comeback formula
  unknown, `macro.md`).
- **Who says it**: widely repeated: 7 named creators (6 after 2026-11-26, 2 state a rank) + 1 Reddit commenter (1
  thread): Midknight [yt-3vrr5wzCAbQ], DuckFilms [yt-YUPVyxAro2Q], Ecoest [yt-QIy7P1Y4jOI], Tinjus
  [yt-zHpRmHf_3Jo], AShires [yt-sbHLsjvtn-A] (died to a burst Unstoppable or Divine Barrier would have stopped),
  Reddit user [rd-1y76i38] (bare: pre-empt Knockdown with Dispel / Counterspell), AndrewChicken [yt-d1csS3QTzFU],
  Zylbrad [yt-FacOeXFs3qU].
- **Who disagrees**: POSHYPOP [yt-nkpDMW4bi9Y]: ahead in lane, take the damage build and keep killing, skip the
  greens; WhichWireDL [yt-7LJTu0xNcIw]: a winning lane delays vitality; SpookiShow [yt-Mb5HddaRRxU]: ahead, skip
  Siphon Bullets for damage; BasimZB [yt-1pnA523Or_w]: once you have enough vitality, buy damage; Dreamer
  [yt-QpUUlNRkZMM]: Tankbuster is a buy only when far ahead; AndrewChicken [yt-d1csS3QTzFU] in lane: after a kill
  gives you a soul lead, switch to damage buys (you reach your ult first, spirit items make it hit harder); Reddit
  user [rd-1xvh603 c:19spkamm90yw4] (bare): if you kill fast enough not to need counters you don't need resists, and
  offensive items already give a little. Most of the "damage" side is about the lane phase.

### Won lane: keep shoving and take the Guardian (contested)
- **Principle**: in a winning lane, keep shoving, chip the Guardian and punish enemies who peek; don't leave for
  boxes at 3:00, and push the wave the moment the enemy walks back. Don't tower-dive. Turn an HP lead into Guardian
  damage rather than poke unless you can finish someone; when the Guardian is low, don't dive for the last hits.
- **Reason**: an uncashed lead decays as the enemy catches up; easing off gives them healing troopers and a way
  back; a dead Guardian opens their side of the map. Monster Rounds speeds objective damage. Poked enemies just
  heal, Guardian damage is permanent, and a low Guardian dies to the next wave anyway [yt-o6LRaHE_ZUI].
- **Checkable facts**: Monster Rounds +25% weapon damage vs NPCs: matches (`out/items.md`); Guardians count as
  NPCs: not in our pages; boxes at 3:00: matches (`macro.md`).
- **Who says it**: widely repeated: 5 named creators (0 after 2026-11-26, 4 state a rank): Paz [lane-guide-paz],
  Cac2510_ [apollo-macro], Metro Deadlock [yt-cvj2B44dt10], pot_dl [yt-_vn3iy98W3Q], Daniway [yt-o6LRaHE_ZUI].
- **Who disagrees**: HERESY [think-eternus-heresy]: don't spend every free second on chip damage; steal boxes,
  build a soul lead, then take the Guardian in one push; Eskay [yt-mOyPbucB8NI]: with the wave pushed, take the
  neutral and heavy boxes; Nik Krajnc [yt-u_Sieyq31sQ]: don't waste time shooting a tower you cannot take.

### Ahead: don't take the enemy's comeback Rift (mostly stale since 2026-11-30)
- **Principle**: as the ahead team, especially the carry, skip the Rift fight and take something on the other side
  of the map (a Walker, a side wave) while the enemy is drawn to it.
- **Reason**: as stated, the behind team gets resistance buffs at the Rift, so a carry dying there throws the lead
  (stale since 2026-11-30: those resistances were removed). Still holding: an objective that pulls players to one
  side leaves the other side open.
- **Checkable facts**: behind team gets Rift resistances: differs: trailing resist removed 2026-11-30 (`macro.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-30, 1 state a rank) (+2 stale since 2026-11-30):
  IAmBerryBad [yt-lkK2pqSEEhk] (still counted for the open-side reason); stale: Rgpenguin [yt-Cw9C_NjaWPE]
  (resistances made the Rift a near-certain loss), Tangerine [yt-QyTYqL7dbdI] (far-ahead teams skip later Rifts
  because of the resistances).
- **Who disagrees**: HERESY [yt-l5wKOegakd4]: the winning team should contest Rifts now that trailing resists are
  cut and shown; DuckFilms [yt-gwEul-FAWUk]: the richer team usually gets the Rift for free now; Paz
  [yt-2nnVJR_gCqM]: treat it as an even fight and scout their split push; Sensu [yt-ob6P3Dszvjw]: very fed with
  the enemy carries dead or missing, take the Rift fight, even joining late.

### The richest player can hand waves to poorer teammates
- **Principle**: when you are far richer than your teammates (or a slow-farming playmaker), leave side-lane waves
  to poorer teammates or your carry and take jungle, Sinner's or fights yourself.
- **Reason**: several heroes on the team need farm; a playmaker can't hold a lead into the late game alone, so
  feeding the carries is worth more.
- **Checkable facts**: the game already redirects part of a rich player's comeback souls to the two poorest
  teammates: matches as context (`macro.md`).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank): Metro Deadlock [yt-sY0iicBlgcs],
  Rgpenguin [yt-Cw9C_NjaWPE].
- **Who disagrees**: BasimZB [yt-1pnA523Or_w]: as the carry, keep being the richest.

### Don't respect a rich enemy who is not online yet
- **Principle**: an enemy with high souls whose hero has not come online (or a tank you cannot kill) is not a
  reason to back off; farm in front of him and force the duel you want, or hit the supports near the tank.
- **Reason**: if he engages you are in your range with escapes; if not, you take his farm.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Nik Krajnc
  [yt-u_Sieyq31sQ].
- **Who disagrees**: zt0L (see "One enemy is fed": don't fight a much richer enemy).

### In their base with one Rejuvenator charge left: take what you can and back out (new in Run 5)
- **Principle**: when pushing their base with only one Rejuvenator charge left and short enemy respawns, take what
  you can and back out rather than staying, even with a large lead (example about 40k).
- **Reason**: one charge and roughly 30 s respawns make staying in their base risky.
- **Checkable facts**: Rejuvenator credits, up to 3, one per ally, revive in place: matches (`macro.md`); 30 s
  respawn and 40k lead: game-state example.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Midlock [yt-jaUUre3I1DU].
- **Who disagrees**: none found.

### Fed: call the fights you want (new in Run 5)
- **Principle**: use voice and pings to say which fights you want and which you don't; when fed, call the shots;
  when your team is behind, tell teammates to play safe and fight only in numbers; if they won't follow, go farm.
- **Reason**: otherwise teammates decide for you and drag you into fights you didn't want (the example ended in a
  lost Mid Boss).
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): Tangerine [yt-QyTYqL7dbdI].
- **Who disagrees**: none found.

## One enemy is fed
**How to recognise it**: one enemy's souls stand well above the rest of his team, or above your team's average
(sources: "more net worth than your team's average", "two or three items ahead", one enemy holding a large share
of their team's souls). No source gives a fixed number.

### Hunt the richest enemy as a team, then cash in his respawn
- **Principle**: build fights around picking the enemy's richest player (predict where he farms, focus him in
  fights, trade your death for his), then turn his long respawn into a Walker, Guardian, camps, Urn or Mid Boss. In
  a team fight, wait for it to develop and pick the highest-bounty enemy rather than the nearest; an overfed enemy
  tends to overextend alone, so catch him there.
- **Reason**: killing a player above your team's average pays a bonus bounty shared with assisters, he drops his
  unsecured bag, and his respawn is the longest on his team; one such kill can undo an 8-9k deficit. His team can't
  fight without him; past about 25 min no single hero beats a whole team, but an early lead makes players think
  they can [yt-jaUUre3I1DU]. Kills matter more than before relative to farming [yt-9SdKexOqOo8].
- **Checkable facts**: respawn penalty from 10:00, 0-20% richer, +6 to +22 s: matches (`macro.md`); "+10 to +25 s"
  [yt-9SdKexOqOo8]: differs (+6 to +22 s, `macro.md`); killer gets 30% of the bonus, assisters a 1.5x share: matches
  the convar values (killer_fraction 0.3, assister_ratio 1.5; meaning inferred, `macro.md`); "up to +92%" bounty,
  "cap 1.6x before 8:00 and 2.4x after", a fed enemy's bounty of about 1,800-2,100 [yt-iWpbaSo3Ilw]: not in our pages
  (base 200 + 50/min, comeback formula unknown, `macro.md`).
- **Who says it**: widely repeated: 8 named creators (6 after 2026-11-26, 1 state a rank): HERESY [yt-Dd9EG1Zn1U8],
  DuckFilms [yt-YUPVyxAro2Q, yt-gwEul-FAWUk], GlutenSnake [yt-YpjZEX3cLDU], Tangerine [yt-zjnLopdtpdg], MikeSwift
  [yt-iWpbaSo3Ilw], Midlock [yt-jaUUre3I1DU], FiveKWatts [yt-9SdKexOqOo8], Nightlyy [yt-m2AAaMPxBAA] (Cursed Relic
  on him, then Mid Boss or siege).
- **Who disagrees**: Reddit user [rd-1ybs84q c:19tkbll8cbgip]: don't fight someone two or three items ahead; defend
  and split push until you catch up; zt0L and Reddit user (next principle).

### Don't take fair fights against a much richer enemy
- **Principle**: check souls before engaging; against a far richer enemy (or a fed laner), don't take the fight,
  poke and leave, deny and farm passively, push lanes where he isn't, and count your own unspent souls as no power.
- **Reason**: an item gap decides fights even 1v1; a death to him hands over more (half a Walker in lane), while
  comeback mechanics pay you if you stop getting picked; early and mid-game kills on him mostly just stall his
  economy for a while [rd-1yjaus6].
- **Checkable facts**: trailing team secures souls up to 75% faster at a 20% deficit: matches (`macro.md`);
  "banked souls give nothing": differs in part: level-ups (boons) count souls earned, spent or not
  (`macro.md`, `economy_and_slots.md`).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank) + 3 Reddit commenters (3 threads):
  zt0L [yt-potvERMntjI], Dreamer [yt-yEIh0cOCwYI], Reddit user [rd-1ybs84q], Reddit user [rd-1ybro39] (bare: farm
  and play objectives instead of joining), Reddit user [rd-1yjaus6 c:19u0wa31hd0n8].
- **Who disagrees**: the hunt-him sources above (HERESY, DuckFilms, GlutenSnake, Tangerine) when the team can set up
  a pick; Nik Krajnc [yt-u_Sieyq31sQ] if the rich enemy is not yet online.

### Cursed Relic belongs on supports and pick heroes, aimed at the fed carry
- **Principle**: when one enemy is running away with the game and nobody has an answer, a support or pick hero
  (Paradox, Bebop, Kelvin, Dynamo named) buys Cursed Relic for him; carries rarely buy team-wide debuff items.
- **Reason**: one cast shuts the target down completely; it also cuts your own damage while it lasts, which suits a
  support more than a damage dealer, and a debuff on the enemy helps every teammate in the fight.
- **Checkable facts**: Spirit T4, 6,400: matches (`out/items.md`); interrupt, silence, disarm, no items, removes
  non-ult buffs for 3.25 s: matches (`out/items.md`, `effects.md`); own damage -25%, 55 s cooldown: matches
  (`out/items.md`); breaks Viscous's cube and counters Cheat Death: not in our pages.
- **Who says it**: widely repeated: 7 named creators (4 after 2026-11-26, 2 state a rank) + 2 Reddit commenters (1
  thread): Paz [yt-X5KmzW3tbYI], AShires [yt-sbHLsjvtn-A] (bare), Reddit user [rd-1y9vh6e], Reddit user
  [rd-1y9vh6e], counter-video author [counter-video], HERESY [yt-Dd9EG1Zn1U8], GuyWitaMustache [counter-guywita]
  (roamers hard-deny the most impactful enemy early), Nightlyy [yt-m2AAaMPxBAA] (make picking the hyperfed enemy
  the team's priority), JBWestside [yt-1b4gSpJqEzI] (bare: a good late buy into one very fed enemy).
- **Who disagrees**: none found.

### Aim counters at the one fed enemy, and one item is enough
- **Principle**: when one hero is the big threat, switch from countering the comp to countering him (e.g. Metal
  Skin or Disarming Hex against a fed gun carry); several teammates can each cover part of his build; don't stack a
  second item against the same threat. If the team can already handle him, buy for your own job. If you can't
  deal damage to him, buy the shutdown item rather than more damage.
- **Reason**: the fed player decides fights, so resist against the rest of the comp matters less; slots are
  limited, so each counter forces him to avoid you or spend a slot answering it; one item already solves one threat.
  Shutting down their most-farmed hero leaves the rest of the field roughly even [yt-jaUUre3I1DU]; catching a fed
  hero early stops the snowball [yt-MRKAc138ry8].
- **Checkable facts**: 9 base slots + 3 flex: matches (`economy_and_slots.md`); Spirit Resilience 30% spirit
  resist, +15% below 50% health: matches (`out/items.md`); Bullet Resilience 35% bullet resist, +15% below 50%
  health: matches (`out/items.md`); "Seven 41k vs Drifter 23k", "Mina 27k then about 40k": game-state examples.
- **Who says it**: widely repeated: 9 named creators (3 after 2026-11-26, 2 state a rank) + 4 Reddit commenters (3
  threads, up to 2 from one): counter-video author [counter-video], POSHYPOP [yt-nkpDMW4bi9Y], Reddit user
  [rd-1y9vh6e], pot_dl [yt-J_4lqe2WleQ], Reddit user [rd-1ybs84q], Reddit user [rd-1y9vh6e] (bare), commenter
  c:19trfyrexecio [rd-1yemlsy] (bare: "Metal Skin vs a fed Haze"), HERESY [optional-items] (Metal Skin once a fed
  gun carry is actually a problem), Midknight [itemize-video] (counter what is killing you, weighted by who is
  fed), Midlock [yt-jaUUre3I1DU] (Knockdown, Curse (?), Healbane if he heals), lukas [yt-MRKAc138ry8] (Slowing Hex
  and Spirit Resilience into a fed Mina; learn Slowing Hex, Counterspell, Metal Skin), GlutenSnake [yt-30lXEC9NgJ8]
  (early Disarming Hex into the scary gun carry), fineokay [yt-zY3FIfvOQ2g] (Bullet Resilience, not only Metal
  Skin, into a very fed gun hero: always on, stronger when low).
- **Who disagrees**: Reddit user [rd-1ybs84q]: no item beats a two- or three-item lead; the next principle's authors
  on when a counter is worth it at all.

### A counter is a trade: buy it only if he will decide your fights
- **Principle**: before countering one enemy, compare his impact (not just his souls) with yours; buy only if he is
  much stronger than you and you will meet him in fights that matter. Try playing differently first.
- **Reason**: souls and a slot on a narrow answer are power you don't have against everyone else; a 65k support or
  a fed carry farming a side lane may not decide fights.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank) + 3 Reddit commenters (2
  threads, up to 2 from one): GuyWitaMustache [counter-guywita], Reddit user [rd-1y9vh6e], Reddit user
  [rd-1y9vh6e], Reddit user [rd-1yemlsy] (most problems are macro; counters delay your spikes).
- **Who disagrees**: the "counter the fed one" sources above lean toward buying sooner.

### A favourable matchup doesn't survive the countered hero getting fed
- **Principle**: if the hero your kit counters gets far ahead, stop relying on the matchup; play for the lead.
- **Reason**: once he has enough items he out-damages you before your kit's edge matters.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Deathy [yt-6QUckxgfuzw].
- **Who disagrees**: none found.

### Don't leave a teammate alone with the fed enemy (new in Run 5)
- **Principle**: if a teammate is fighting the fed enemy near you, go help rather than greedily take Sinner's or
  camps.
- **Reason**: a teammate dying to the fed hero feeds him further; being there could have saved him.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Midlock [yt-jaUUre3I1DU]
  (his own mistake).
- **Who disagrees**: none found.

## Holding a lot of unspent souls
**How to recognise it**: souls in hand well above the next item price, or a large unsecured ("haunted") amount
shown on the HUD. Sources call 2k unsecured a big bag mid game, and 3-3.7k at 12-15k net worth "must not die";
Run 5 examples of bags that changed decisions: 700, 1,200, 1,800, 2,000. Unsecured souls drop as a bag on death if
at least 50 + 5/min (`macro.md`).

### Spend before you fight, dive or invade
- **Principle**: buy before walking into a fight, Rift, dive or invade, using a nearby shop; with a short gap
  before a planned objective fight, spend first. Glance at your souls about every 15 s so you know when the next
  item is affordable; after a big farm, go back and buy before the next play, and don't stand in the shop undecided.
- **Reason**: unspent souls are missing power in the fight, and unsecured souls drop for the enemy if you die;
  items can't be lost. Fights are won by being ahead in items (one example died in a fight holding 9k)
  [yt-QyTYqL7dbdI]. **Reason check**: "unspent souls are missing power" holds for item stats only (levels count
  souls earned, spent or not, `macro.md`); and spending does not secure a bag, because secured souls are spent
  first (`macro.md`, Unsecured souls). With a bag, the safer play is to skip optional fights (next principle).
- **Checkable facts**: bag drops at >= 50 + 5/min, heavy melee to pick up, lasts 180 s: matches (`macro.md`);
  secure rate "0.5% + 1.6": differs: file 0.401% + 1.28 (`macro.md`); "about 1%, faster when holding a lot"
  [yt-7Q5GSaFP0Wo]: differs in part: 0.401% of the remainder per second plus a flat part, so larger bags do secure
  faster (`macro.md`); Infuser 6,400: matches (`out/items.md`).
- **Who says it**: widely repeated: 12 named creators (2 after 2026-11-26, 6 state a rank): Danscara
  [farm-danscara], AShires [ashires-macro, yt-tqdUnJ0W9s4], Cac2510_ [apollo-macro], Dreamer [yt-yEIh0cOCwYI,
  yt-QpUUlNRkZMM], Deadlock Bible [bible-souls], AVG [yt-wQCYfKbIkW4], Deathy [yt-6d-6FmQcKvI] ("bag of doom": with
  a bag you can't do anything), Daniway [yt-o6LRaHE_ZUI], Tangerine [yt-QyTYqL7dbdI], B3C [yt-7Q5GSaFP0Wo],
  Parzelion [yt-L1ExvVbMWKU] (bare: after a lost Walker, go back, spend, return), Saiah [yt-eGhHmBzDqZA] (bare:
  don't fight with a 2K bag).
- **Who disagrees**: AShires [yt-tqdUnJ0W9s4] limits it: if the fight is happening now, join it; being a body in
  the fight beats the item.

### Carrying a big bag: skip optional fights and play back
- **Principle**: with a large unsecured bag, avoid optional fights (even 1v1s you would win), play further back or
  teleport out when the enemy is grouped near you, and cycle the bag through side shops more often. Don't force a
  dive or split push deep alone with a bag; farm the jungle alone only while you know where enemies and teammates
  are; stay near your own Walker, and if you must die, die on your side of the map.
- **Reason**: the bag makes your death worth far more to the enemy (one example: about 500 extra souls), the
  visible enemy probably has backup, and full resets waste time. Your bag plus your bounty go to the enemy carry
  who kills you [yt-d1csS3QTzFU]; high-rank enemies hunt hyper carries farming alone (one death erased much of a
  ~20K lead) [yt-UcfJFweSrWo]; a rich hero's long timer means teammates who die later respawn with him
  [yt-30lXEC9NgJ8]; your Walker buffs your defence nearby and an enemy must reach your side to take the bag
  [yt-9SdKexOqOo8].
- **Checkable facts**: "about 500 extra souls" example: not in our pages; Neutral (side) shop exists: matches
  (`macro.md`); Walker aura +15% bullet and +15% spirit resist to allied heroes within 28 m: matches (`macro.md`);
  a bag needs a heavy melee to pick up: matches (`macro.md`).
- **Who says it**: widely repeated: 12 named creators (6 after 2026-11-26, 4 state a rank) + 1 Reddit commenter (1
  thread): Midknight [yt-zT3dcwlxufE], Deadlock Aura 2bStron9er [yt-7zxDcfTBLOI], Metro Deadlock [yt-sY0iicBlgcs],
  Renon [yt-Zb-iXFxVPMg] (bare), fineokay [yt-rFwmwQkhpl8], Reddit user [rd-1y6tja5], Tinjus [yt-fYAnjrHmCJk],
  AndrewChicken [yt-d1csS3QTzFU], FiveKWatts [yt-9SdKexOqOo8], Rgpenguin [yt-UcfJFweSrWo], GlutenSnake (casting)
  [yt-30lXEC9NgJ8], Daniway [yt-o6LRaHE_ZUI] (getting caught with unsecured souls is the fastest way to throw),
  cosmetical [yt-_IM6qho1sYk] (bare: don't die holding a bag).
- **Who disagrees**: none found.

### Buy what you can afford now rather than wait for the big item
- **Principle**: with a fight coming, buy the best item you can afford now (a 3,200 instead of waiting for a
  6,400); early on, buy as soon as you have 800 unless you are saving for a specific T2. **Reason check: the
  source's add-on "buying in 800-soul pieces turns unsecured souls into items you can't drop" does not hold**:
  secured souls are spent first, so a purchase protects a bag only once it spends more than your secured souls
  (`ontology/mechanics/macro.md`, Unsecured souls). Otherwise play safe until the bag converts.
- **Reason**: the fight is now; a smaller item in hand beats a bigger one later, and banked souls give no item
  stats.
- **Checkable facts**: tier prices 800 / 1,600 / 3,200 / 6,400: matches (`economy_and_slots.md`); "buying secures
  unsecured souls" [yt-d1csS3QTzFU]: differs in part: secured souls are spent first, so a purchase only uses
  unsecured souls once the secured ones run out (`macro.md`).
- **Who says it**: widely repeated: 7 named creators (5 after 2026-11-26, 1 state a rank): AShires
  [yt-tqdUnJ0W9s4], Tinjus [yt-fYAnjrHmCJk], zt0L [yt-potvERMntjI], BasimZB [yt-ZuDZghmBX54], Deadlock Bible
  [bible-souls] and Midknight [itemize-video] (while saving for an upgrade, buy its cheaper component first so you
  are weak for less time), AndrewChicken [yt-d1csS3QTzFU].
- **Who disagrees**: POSHYPOP [yt-nkpDMW4bi9Y]: in a lane you can't win, play safe and save for one big item
  (Tesla Bullets 3,200) that gives a large jump.

### Have a target item: farm to it, then go play (new in Run 5)
- **Principle**: farm toward a specific next item, the one that lets you make plays rather than a minor one; if
  you are short, farm until you have it, buy it, then go do something. Don't farm aimlessly with a bag.
- **Reason**: souls only help once they are items and the next play needs that item; farming without a target
  carries unsecured souls with no purpose and delays your power.
- **Checkable facts**: example "Capacitor rather than Fleetfoot; Capacitor makes Tesla Bullets much stronger":
  Capacitor upgrades from Tesla Bullets: matches (`out/items.md`).
- **Who says it**: some: 2 named creators (2 after 2026-11-26, 0 state a rank): Deathy [yt-6d-6FmQcKvI],
  AndrewChicken [yt-d1csS3QTzFU].
- **Who disagrees**: none found.

### Don't run a queued build blindly: buy what this match needs (new in Run 5)
- **Principle**: when you pick up a bag (1-2k) and the next item in a left-to-right queued build costs 6.4k, spend
  it on a smaller situational item instead; a fixed top-player build can't see that a careless snowballing enemy
  can be punished with a spike now, or that you can't land aim-dependent items.
- **Reason**: a fixed order leaves souls unspent and may not hold the counter you need (in one example it kept him
  from buying Slowing Hex and Spirit Resilience while a fed Mina reached about 40k) [yt-MRKAc138ry8]; the right buy
  depends on the match state and your own skills [rd-1yfzvob].
- **Checkable facts**: T4 price 6,400: matches (`economy_and_slots.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1
  thread): lukas [yt-MRKAc138ry8], Reddit user [rd-1yfzvob c:19ttshkqyx135].
- **Who disagrees**: the thread's OP [rd-1yfzvob] argues for following a top build (no reasoning in our rows).

### Early bank: split it into core items and investment steps, not one big item
- **Principle**: an unexpected early bank (e.g. 6.4k) usually buys more as core small items that reach the 4.8k
  category spike (a 3,200 plus two 1,600s) than as one T4. Exceptions: heroes whose big item is defining (Victor,
  McGinnis), or a big item that farms T3 camps fast.
- **Reason**: more effects per soul across several slots plus investment bonuses; early bulk also lets you keep
  fighting before enemy counters arrive.
- **Checkable facts**: 4.8k is the big investment step in every category: matches (`economy_and_slots.md`);
  3,200 + 2 x 1,600 = 6,400: matches tier prices (`economy_and_slots.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank) + 4 Reddit commenters (1
  thread): Reddit user, Reddit user, Reddit user, Reddit user [rd-1y76i38], Midknight [itemize-video] (build small
  to big; T1-T2 are the most stat-efficient per soul and saving for a T4 in lane leaves you weak the whole time).
- **Who disagrees**: Reddit user and Reddit user [rd-1y76i38]: buy whatever is your hero's biggest spike, sometimes
  an early T4 (Refresher on Dynamo to win a Rift), and an early Ricochet on farm heroes keeps a soul lead.

### Late, full build and floating souls: upgrade, then sell-and-rebuy actives
- **Principle**: with full slots and souls piling up late, first replace T2s and T3s with better T4s (even
  odd-looking ones, keeping a truly core T3); after that, sell and rebuy long-cooldown actives (Refresher, Cheat
  Death) to reset them. Very long games: everyone owns Unstoppable, Cheat Death and Cursed Relic. Golden Goose Egg
  no longer works as a soul dump.
- **Reason**: selling and rebuying resets the item's cooldown; the Egg stopped giving buffs for its first 400 souls.
- **Checkable facts**: Refresher cooldown 300 s: matches (`out/items.md`); Cheat Death cooldown 105 s: matches
  (`out/items.md`); sell-back 50%, so each reset costs half the item: matches (`economy_and_slots.md`); rebuy resets
  cooldown, Egg's 400 souls: not in our pages.
- **Who says it**: Reddit only: no named creator + 7 Reddit commenters (2 threads, up to 4 from one): Reddit user,
  Reddit user, Reddit user [rd-1yiudmg], Reddit user [rd-1y2732i c:19szl6vt7p0xs], Reddit user [rd-1y2732i
  c:19szkc71z4f0j] (bare: when unsure, add vitality), Reddit user [rd-1y2732i c:19t06kn2gvjer], Reddit user
  [rd-1y2732i c:19szkgjby6hhc].
- **Who disagrees**: Reddit user [rd-1y2732i c:19szkreb613wh]: tried it, Cheat Death kept its cooldown after rebuy.

### Reset to base only when HP and the next item line up
- **Principle**: when low and close to an item price, reset to base, grabbing boxes on the way; when low with
  nothing to buy, use healing snacks; when you have souls but HP, buy at side shops instead of walking home.
- **Reason**: a purchase is your spike, so you want to be on the map right after it; a reset costs little when
  health, souls and the next spike all point home, and a low-HP player in lane can contest nothing.
- **Checkable facts**: 3,200 = T3 price: matches (`economy_and_slots.md`); 36 healing snacks on the map: matches
  (`macro.md`, "about 30 or more"); snack spawn 2:30 / respawn timers and heal amounts: not in our pages.
- **Who says it**: widely repeated: 6 named creators (3 after 2026-11-26, 6 state a rank): AVG [fight-or-farm-avg],
  HERESY [think-eternus-heresy], Cac2510_ [apollo-macro], Deathy [yt-6QUckxgfuzw], Midknight [yt-zT3dcwlxufE], Nik
  Krajnc [yt-u_Sieyq31sQ].
- **Who disagrees**: AVG rejects snacks when you are near an item price; HERESY and Cac2510_ prefer snacks to a full
  reset when nothing is to be bought.

## Item slots full / selling
**How to recognise it**: count filled item slots against the limit: 9 base slots, plus one flex slot for each enemy
Walker your team kills, 12 in all (`economy_and_slots.md`). One source: no more than 3 empty slots after 22 min.

### Sell flat early items first; keep what scales
- **Principle**: when slot-locked, sell flat or tempo early items first (Headshot Booster, Stalker, Restorative Shot,
  Quicksilver Reload, Cold Front, Trophy Collector, small shields, Slowing Hex); keep multiplying utility, weapon-%
  and radius items. Around 40 min, sell items whose value comes from boon scaling before items that scale with your
  stats. Selling a cheap item right before a fight to buy what you need is fine.
- **Reason**: flat bonuses stop gaining value as the game goes on (a flat +40 on one ability is small at 40 min);
  boons come fast early and slow later, so boon-scaling items peak mid game; a larger radius hits more enemies. A
  sold item returns half toward the new one, and unspent souls do nothing in a fight [yt-m2AAaMPxBAA]; 800 vitality
  items give their value early and mid, and their upgrades often cost more than a better counter [yt-zY3FIfvOQ2g].
- **Checkable facts**: boon thresholds widen as you go (200-souls gaps early, 3,000+ late): matches
  (`economy_and_slots.md`); sell-back 50%: matches (`economy_and_slots.md`); selling a 1.6k leaves 5.6k to find for a
  6.4k: matches (6,400 - 800). Our own data (eternus-25, not an author) shows Restorative Shot as the most-sold item,
  around 23 min.
- **Who says it**: widely repeated: 8 named creators (5 after 2026-11-26, 3 state a rank): Midknight
  [yt-3vrr5wzCAbQ, itemize-video], AShires [yt-tqdUnJ0W9s4], BasimZB [yt-ZuDZghmBX54], Tinjus [yt-zHpRmHf_3Jo],
  pot_dl [yt-J_4lqe2WleQ], Tangerine [yt-QyTYqL7dbdI], Nightlyy [yt-m2AAaMPxBAA], fineokay [yt-zY3FIfvOQ2g].
- **Who disagrees**: none found. AShires adds: sell earlier than feels natural, to have the key late item in time.

### Near slot lock, build taller
- **Principle**: as slots run out, value big items and upgrade paths more; if your team won't take Walkers, go
  straight to a big item (Plated Armor) instead of cheap counters. Treat a pure stat upgrade like Close Quarters
  to Point Blank as a slot-locked buy, except on melee heroes who use all of it.
- **Reason**: the slot limit is why big items exist; one big item blunts several threats in one slot; an upgrade
  price only buys the stats it adds on top of an already efficient 800 item.
- **Checkable facts**: Point Blank 3,200, upgrade pays 2,400 over Close Quarters 800: matches (`out/items.md`,
  `economy_and_slots.md`); Point Blank +75 health, 30% melee resist, 50% close-range weapon damage, slow; Close
  Quarters 20% / 20%: matches (`out/items.md`).
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 1 state a rank): Midknight [itemize-video,
  yt--KOAn9KF2ls], Ecoest [yt-QIy7P1Y4jOI], Prez [yt-TS8dnbUZlV8] (bare: plan upgrades so you are not slot-locked
  at your first T4).
- **Who disagrees**: none found.

### Walkers open slots: take them to keep turning souls into power
- **Principle**: when slot-locked, push to take an enemy Walker to open slots; take and defend Walkers in the mid
  game, especially after killing some of theirs; keep pushing Walkers between other objectives.
- **Reason**: each enemy Walker killed opens a slot, so a fed player can keep converting souls; an enemy locked out
  of slots can't spike as high and can't match the item edge until they take Walkers back; Walkers also pay well.
- **Checkable facts**: +1 flex slot per enemy Walker, 3 in all: matches (`economy_and_slots.md`); whether the slot
  is per player or team-wide ("for everyone" [yt-o6LRaHE_ZUI]): not in our pages (open question,
  `economy_and_slots.md`).
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1 thread):
  Tinjus [yt-zHpRmHf_3Jo], Ecoest [yt-QIy7P1Y4jOI], Reddit user [rd-1yao0cg], Daniway [yt-o6LRaHE_ZUI].
- **Who disagrees**: none found.

### Don't leave slots empty while stacking T4s
- **Principle**: never have more than 3 empty slots after 22 min (unless stomping with early flex slots); rushing
  several T4s with empty slots is a misplay.
- **Reason**: slots are the scarce resource; empty ones could hold efficient small items.
- **Checkable facts**: our data (eternus-25) shows a median of 9 shop items at 21.5-23 min, in line; slot count
  9 + 3: matches (`economy_and_slots.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Midknight [itemize-video].
- **Who disagrees**: none found.

### Budget about two slots for counters
- **Principle**: plan 0-2 (at most 3) counter items in a build; swap a situational item you won't use for a counter
  that reaches the same breakpoint.
- **Reason**: the narrower an item's use, the more you must weigh how likely its situation is; a counter is souls
  and a slot not spent on your own power. Many heroes need a fixed core and have only 1-2 slots left to adapt
  [rd-1y3mm5p].
- **Checkable facts**: "only 6 items give ability duration" [rd-1y3mm5p c:19t2unee6s8o0]: matches (six shop items
  list Ability Duration, `out/items.md`).
- **Who says it**: some: 3 named creators (0 after 2026-11-26, 1 state a rank) + 4 Reddit commenters (2 threads):
  Reddit user, Reddit user (bare), Reddit user (bare) [rd-1y9vh6e], Midknight [itemize-video] (about two, never
  more than three, supports excepted), counter-video author [counter-video] (at least one situational survival item
  for everyone), HERESY [optional-items] (one of Dispel Magic / Counterspell / Warp Stone, rarely all three: they
  overlap), Reddit user [rd-1y3mm5p c:19t2tn17xlntu] (design complaint).
- **Who disagrees**: defaults differ (1 as a floor, 2 as normal, 4+ too many). Against a number at all:
  GuyWitaMustache [counter-guywita] (buy several defensive items if needed) and Eskay, Deathy (buy the item that
  wins a repeated duel); see `enemy_comp.md`, "Don't stack a second item against the same threat", and
  `situations.md`, split 6. The "2" is a rule of thumb; "slots are limited" does not produce the number.

### Misbuys: sell back before you leave the shop
- **Principle**: if you misbuy, sell it before leaving the shop; plan around the cap on active items.
- **Reason**: as stated, selling refunds fully only within the same shop visit, half afterwards; only four actives
  can be held.
- **Checkable facts**: half refund afterwards: matches (`economy_and_slots.md`); full refund before leaving the shop
  area: matches (`economy_and_slots.md`, from the wiki; no convar found); limit of four actives: differs: our page
  reads the 2024 active cap as removed (inferred, open question, `economy_and_slots.md`); 156 shop items, 53 weapon /
  54 vitality / 49 spirit: matches (`economy_and_slots.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): WhichWireDL
  [yt-7LJTu0xNcIw].
- **Who disagrees**: none found.

## Item timing: a power spike close, just bought, first T3 or T4
**How to recognise it**: from the snapshot, your souls in hand against the next item's price, how close your main
category is to 4,800 souls spent, whether you just completed a T3/T4, and whether your ultimate is up. Sources'
example: the 4.8k main-tree spike around 6k total souls, 8-13 min.

### Fight right after a spike
- **Principle**: right after you complete a big item (first T2, first T3, first T4, a defining item) or gain an
  ability point or ultimate before your opponent, leave the jungle and use it: call a fight, invade, push a Walker,
  take their tower. Once core items plus your key ability rank are in, start taking 1v1s and kills; before that,
  survive and tie.
- **Reason**: your relative power peaks just after a spike and fades as enemies buy theirs; farming passively for
  another 5-10 minutes wastes the window. The side that reaches a spike first wins trades for a short while; one
  test showed the final ability upgrade roughly halving time-to-kill [yt-AV-XutD2kfE].
- **Checkable facts**: ultimate at 3.8K souls [yt-wXBAL_3rMNw, yt-p_vAPYoeyuA]: matches (3,800 on the HUD,
  `economy_and_slots.md`); time-to-kill about 64 to 30: not in our pages.
- **Who says it**: widely repeated: 8 named creators (3 after 2026-11-26, 2 state a rank) + 7 Reddit commenters (5
  threads, up to 2 from one): AndrewChicken [yt-ptd5MmdqIZE], Midknight [itemize-video], zt0L [yt-potvERMntjI],
  Reddit user [rd-1yc1mxr], Reddit user and Reddit user [rd-1ycdcpc], Reddit user [rd-1yemlsy], Metro Deadlock
  [yt-sY0iicBlgcs], Reddit user [rd-1y61u5z], Eskay [yt-mOyPbucB8NI], Coach Fel [yt-oD-pjHIWrKI, yt-p_vAPYoeyuA],
  Nightlyy [yt-wXBAL_3rMNw], pot_dl [yt-AV-XutD2kfE], Reddit user [rd-1y4yo29 c:19t5j1ezylls4] (sync your team's
  spikes, delay theirs), Reddit user [rd-1y4yo29 c:19t5ivmdrdvgh].
- **Who disagrees**: none found. Reddit user: gun carries whose first spike is a T4 should stay in a side lane and
  fight less early.

### Spike close: farm safely until it lands, then take risks
- **Principle**: if your 4.8k category spike or the next key item is close, take the nearby farm and avoid risky
  fights until you have it; rush the main-tree spike as early as you can. Skip this if you are already far stronger.
  A carry with the team's lowest net worth should stop following the team into every pick and farm to his spike.
- **Reason**: 4.8k in one category is every hero's biggest step, so fighting just before it wastes the coming
  advantage; before the spike your risk of dying is high and your value low (a poor carry who joined a Rift without
  his spike achieved nothing and died [yt-9SdKexOqOo8]).
- **Checkable facts**: 4.8k is the biggest investment step in all three categories: matches
  (`economy_and_slots.md`); "spike at about 6k total with one green item": not in our pages; "Seven at about 13K,
  same as the supports": game-state example.
- **Who says it**: widely repeated: 8 named creators (5 after 2026-11-26, 1 state a rank): Eskay [yt-mOyPbucB8NI],
  AVG [fight-or-farm-avg], Metro Deadlock [yt-sY0iicBlgcs], zt0L [yt-potvERMntjI], dew [dew-macro] (spike heroes
  farm to the spike, then fight), Midknight [itemize-video] (count the souls to the next 4.8k: the item that
  completes it buys the spike too), FiveKWatts [yt-9SdKexOqOo8], Midlock [yt-jaUUre3I1DU] (behind, finish the
  investment step before a farming item; self-doubted).
- **Who disagrees**: Metro Deadlock adds that carries who keep farming after the spike miss the timings the team
  needs.

### Play around your ultimate cycle
- **Principle**: when your playmaking ultimate is up, force a play or join a nearby winnable fight; while it is on
  cooldown, play slow and farm, even when ahead (let a Walker go rather than defend it without ult). Judge your
  strength by your spikes, not your soul count.
- **Reason**: without your key tool your kill pressure is much lower and risky plays throw a regained lead; each
  cycle adds resources, so a comeback compounds. Some heroes' fight-winning power is one ability (Dynamo with ult
  down is little stronger a few thousand souls ahead), others are always a threat (Abrams) [yt-o6LRaHE_ZUI].
- **Checkable facts**: Ivy ult "about 50 s cooldown": differs: base 100 s (`ontology/heroes/ivy.md`; the source
  may include upgrades or cooldown items).
- **Who says it**: widely repeated: 8 named creators (3 after 2026-11-26, 2 state a rank): Dreamer
  [yt-yEIh0cOCwYI], Tinjus [yt-fYAnjrHmCJk], AndrewChicken [yt-ptd5MmdqIZE], Metro Deadlock [yt-sY0iicBlgcs], Eskay
  [yt-mOyPbucB8NI], AVG and dew [fight-or-farm-avg, dew-macro] (judge fights by who is spiked and whose ult is up,
  not by net worth), Daniway [yt-o6LRaHE_ZUI].
- **Who disagrees**: Deadlock Bible [bible-teamfights]: the soul lead is the best predictor of a fight; fight after
  their key ults are used and when you have more souls in the fight. Tinjus notes his team held that Walker.

### Your first T3 and T4 should be core, not counters
- **Principle**: never make your first T3 or T4 a counter item (supports excepted); allow at most one situational
  item before a major spike and rush your hero's defining item. Cheap T2 counters with kill potential (Slowing Hex)
  and early components that upgrade into something you want (Reactive Barrier into Indomitable) are fine early.
- **Reason**: the first T3 and T4 are your biggest spikes; each extra situational item delays the spike that wins
  fights; counters work best once your damage core exists.
- **Checkable facts**: Reactive Barrier upgrades into Indomitable: matches (`economy_and_slots.md`); Spellbreaker
  6,400: matches (`out/items.md`).
- **Who says it**: some: 3 named creators (1 after 2026-11-26, 0 state a rank): Midknight [itemize-video],
  counter-video author [counter-video], POSHYPOP [yt-nkpDMW4bi9Y]. Reddit user [rd-1ygt0en] supports only the
  cheap-early-counter clause.
- **Who disagrees**: Reddit user [rd-1y76i38] (bare): when ahead, buy Dispel Magic or Counterspell early to pre-empt
  Knockdown; counter-video author adds that a threat you will meet every fight (Haze ult, Lash ult) is worth
  pre-empting fairly early.

### Knockdown is overbought: it delays your spike
- **Principle**: treat Knockdown as a last-resort counter; Slowing Hex and Rusted Barrel / Disarming Hex do more now.
- **Reason**: it is expensive, can't be built toward, and has weak stats, so it pushes back your spike.
- **Checkable facts**: Knockdown is a Spirit T3 (3,200) with +75 health and 5% ability range as its only stats:
  matches "expensive, weak stats" (`out/items.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank) + 2 Reddit commenters (1
  thread): Reddit user, commenter c:19trmk9b25zab [rd-1yemlsy], Tangerine [yt-QyTYqL7dbdI] (bare: pick one of
  Knockdown and Slowing Hex, Slowing Hex most games).
- **Who disagrees**: Reddit user (OP, [rd-1yemlsy]) slots Knockdown most games for ganks on mobile heroes.
