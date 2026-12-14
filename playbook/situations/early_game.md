# Situations: Early game (laning, roughly 0-10 minutes by the clock)

> **How to read the source lines** (recounted 2026-12-13 by `data_tools/recount_sources.py`, after
> `playbook/REDTEAM.md`). Each "Who says it" gives two separate figures: *named creators* (video channels and
> written guides; how many published after the change the reason depends on, 2026-11-26 or, for the Rift,
> 2026-11-30; how many state a rank in the source header, which is unverified and often the title describing the
> player shown) and *Reddit commenters* with the number of threads they came from. A thread counts once toward
> independence. The grade counts named creators only: widely repeated 4+, some 2-3, single source 1, Reddit only
> 0; Reddit comments support a grade but never raise it. A **Reason check** marks a stated reason that our fact
> pages do not support; the principle is kept so you can see that guides say it.

Opinion layer. Paraphrased from creator videos, written guides and Reddit (see `playbook/sources.md`, Run 4 tags `yt-<id>` /
`rd-<postid>` and older tags). Index: [situations.md](../situations.md).

Timers here were checked against `ontology/mechanics/macro.md` (game build 6913). Where a source's clock differs
from our page, both are written down. Rank claims are the authors' own and unverified.

## Lane clock: timers that are decision points
**How to recognise it**: the match clock, 0:00 to about 8:00. Our page: first wave 0:16 then every 30 s; tier-1
(weak) camps 2:00, respawn 85 s; breakables (boxes, heavy crates, statues) 3:00, respawn 165 s; bridge powerups 5:00,
then every 300 s; tier-2 (medium) camps 5:00; Sinner's Sacrifice and tier-3 camps 8:00; teleporters open 8:00;
Soul Urn 10:00; Guardian resist flips by 12:00 (all `macro.md`).

### Be on time for every early timer
- **Principle**: Treat the lane as a schedule: tier-1 camp at 2:00 (and its respawn), boxes at 3:00, bridge buff at 5:00, tier-2 camps from 5:00, Sinner's Sacrifice at 8:00. Take each as it first spawns, but never trade a death or a big HP loss for one camp.
- **Reason**: each timer is free souls or permanent stats nobody else is taking; boxes and camps are worth most relative to kills when they first spawn (Klutzy-Stretch); the sooner a camp or Sinner's is taken the sooner it respawns (Tangerine); dying in lane costs more than one camp (Dreamer), and give up a contested camp rather than feed a first kill (AndrewChicken).
- **Checkable facts**: tier-1 camp 2:00: matches; respawn "about 1:25" / "1:30, next at 3:30": matches (85 s); boxes 3:00: matches (180 s); bridge buff 5:00: matches; tier-2 camps 5:00: matches; Sinner's 8:00: matches (all `macro.md`). Heal snacks at 2:30: not in our pages. "About 120 souls per camp": not in our pages (camp sizes unknown). Sinner's "worth 400 souls early" (Tangerine): differs: our page has 155 base +1.5%/min per Sinner's (≈174 at 8:00), so 400 would be more than one (`macro.md`). First kill bounty "buffed" (AndrewChicken): +175 first-kill bonus matches, the buff itself not in our pages (`macro.md`).
- **Who says it**: widely repeated: 6 named creators (4 after 2026-11-26, 2 state a rank) + 1 Reddit commenter (1
  thread): Ecoest [yt-QIy7P1Y4jOI], Dreamer [yt-QpUUlNRkZMM], Paz [lane-guide-paz], Midknight [yt-zT3dcwlxufE],
  Reddit user [rd-1y61u5z c:19t85gt8yco5h], Tangerine [yt-zjnLopdtpdg, yt-QyTYqL7dbdI], AndrewChicken
  [yt-d1csS3QTzFU].
- **Who disagrees**: none on the timers. On how much the 3:00 boxes are worth, see "Box runs" below; Dreamer says he may personally value them too highly.

### Clear the wave that comes just before a timer
- **Principle**: Push the wave before each timer so you are free when it spawns: shove the ~1:30 wave for the 2:00 camp, be healthy and shoved at ~2:30 for the 3:00 boxes, push the ~4:30 wave to stand on the 5:00 bridge buff. Paz adds: let the 4:00 wave crash so the 4:30 wave meets on your side and the buff wave is safe. Awiimot: if the 2:00 camp is on your side, push them back to their Guardian and clear it; if on theirs, stand on its spawn spot.
- **Reason**: a shoved wave gives you time off lane without losing troopers; lane space decides who contests the next camp or box; with their wave to clear, the enemy must choose between their Guardian, last hits and the camp (Awiimot, Nightlyy).
- **Checkable facts**: wave times "1:30 / 2:30 / 4:30": differs: sources count waves on the :00/:30; our page spawns them at 0:16 then every 30 s (…1:46, 2:16…), and the time they meet in lane is not in our pages (`macro.md`).
- **Who says it**: widely repeated: 6 named creators (4 after 2026-11-26, 1 state a rank): Dreamer
  [yt-QpUUlNRkZMM], Paz [lane-guide-paz], Tangerine [yt-zjnLopdtpdg, yt-QyTYqL7dbdI], Ecoest [yt-QIy7P1Y4jOI],
  Nightlyy [yt-wXBAL_3rMNw], Awiimot [yt-lgHen5ZtxOk].
- **Who disagrees**: none found.

### Bridge buff at 5:00: take it, give it to whoever uses it best, or deny it
- **Principle**: Be at the bridge when the buff spawns (leave lane about 4:40; Nightlyy: shove, then use the vent to arrive 10-15 s early and shoot whoever comes). If a teammate gets more from it (e.g. the casting buff to a spirit hero), let them take it; otherwise take even an off-role buff or at least deny it.
- **Reason**: the buff helps for the rest of laning, and almost every buff type (gun or spirit scaling) is useful on most heroes; the survival buff makes you very tanky (Tangerine).
- **Checkable facts**: first spawn 5:00: matches; four types (gun, casting, survival, movement): matches (`macro.md`, buff lasts 160 s, respawns every 300 s). Timer conflict: Eskay (row in another group) names 10:00 for the "urn/bridge buff"; our page has the bridge buff at 5:00 and the Soul Urn at 10:00, so 10:00 fits the Urn, not the bridge. Awiimot's values (spirit +15 spirit power and 12% cooldown reduction; health +200 plus regen; gun +12% fire rate and +35% ammo; lasts about 2.5 min): matches (min values, 160 s); lost on death: not in our pages (`macro.md`).
- **Who says it**: widely repeated: 5 named creators (3 after 2026-11-26, 1 state a rank): Ecoest [yt-QIy7P1Y4jOI],
  Tangerine [yt-zjnLopdtpdg, yt-QyTYqL7dbdI], Dreamer [yt-QpUUlNRkZMM], Paz [lane-guide-paz], Nightlyy
  [yt-wXBAL_3rMNw].
- **Who disagrees**: Awiimot [yt-lgHen5ZtxOk] (in part): at 5:00 choose between tier-2 camps and the buff; camps are safe souls that stick, the buff only pays if you play aggressively and is lost on death.

### From 5:00, take tier-2 camps between waves
- **Principle**: Once tier-2 camps are up, take one between waves instead of a box run; you do not have to wait for Guardians to fall. Dreamer: the 5-minute camps open up jungle invades.
- **Reason**: camps between waves are the natural rhythm for fast farm; tier-2 camps pay more than tier-1; camps are safe, guaranteed souls that stick as long as you keep the bag (Awiimot).
- **Checkable facts**: tier-2 spawn 5:00: matches; "about 100 souls each at 10 min": matches per creep (85 base +1.5%/min ≈ 98) [inferred]; "20% more souls" than before: not in our pages (`macro.md`).
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 0 state a rank) + 2 Reddit commenters (1 thread):
  Tinjus [yt-zHpRmHf_3Jo], Reddit user [rd-1yh8lkf c:19twhavo0omip], Reddit user [rd-1yh8lkf c:19tw688xvzeo3],
  Dreamer [yt-QpUUlNRkZMM], Awiimot [yt-lgHen5ZtxOk].
- **Who disagrees**: a commenter in the same thread [rd-1yh8lkf c:19tw5v684kh6q]: camps wait until Guardians are done. pot_dl [yt-AV-XutD2kfE]: not on a weak laner (see "Weak laner: no tier-2 camps during lane").

### From 6:00, the zipline boost speeds every return
- **Principle**: From about 6:00 a dead or backing hero is back in lane fast. Be careful pushing or extending; use the boost yourself for cheap base trips (weigh another box run against a full heal) and fast ganks. After a lane kill, if you cannot hurt the tower before the enemy returns, use the window to take their nearby boxes or an easy camp instead (Deathy).
- **Reason**: the zipline speed boost comes online and lets the enemy rotate back and cancel your push fast; it makes going back to heal and buy far cheaper in time.
- **Checkable facts**: boost from 6:00, +80%, 32 s, 6 min cooldown: matches (boost starts on cooldown, cooldown 360 s, `macro.md`). "Respawning heroes get a movement speed buff from 6 min" (FiveKWatts): not in our pages as a respawn buff; the 6:00 zipline boost is (`macro.md`).
- **Who says it**: widely repeated: 4 named creators (4 after 2026-11-26, 0 state a rank): Tinjus [yt-fYAnjrHmCJk],
  Awiimot [yt-lgHen5ZtxOk], FiveKWatts [yt-9SdKexOqOo8], Deathy [yt-6d-6FmQcKvI].
- **Who disagrees**: on taking their camp after a kill: FiveKWatts [yt-9SdKexOqOo8]: assume the dead enemy is back quickly and do not greed their camp.

## End of lane and leaving lane (about 8:00-10:00)
**How to recognise it**: clock near 8:00 (Sinner's Sacrifice, tier-3 camps and teleporters open; `macro.md`), or a
Guardian down in your lane. Sources put the end of laning at "about 9 minutes" or "8-15 minutes, when Guardians
fall" (not in our pages as a rule).

### At 8:00, shove your lane and take the Sinner's Sacrifices
- **Principle**: As laning ends, shove the side-lane wave into the enemy side, then take the nearest high-value target (your side's Sinner's Sacrifices at 8:00) and be back before the next wave hits your tower. Heroes with a shield or barrier can take the sacrifices aggressively.
- **Reason**: lane troopers are still the best souls, and a wave dying to your tower is lost for good; the sacrifices are mostly uncontested souls plus four permanent buffs; take them as soon as they spawn so they respawn sooner, which means arriving at 8:00 with a healthy lane (FiveKWatts, Tangerine).
- **Checkable facts**: Sinner's 8:00: matches; 4 permanent buffs: matches; "a missed wave is 500-600 souls in the mid game": matches (440 at 5:00 to 560 at 20:00); next wave ~30 s later: matches (all `macro.md`).
- **Who says it**: widely repeated: 6 named creators (2 after 2026-11-26, 2 state a rank): Metro Deadlock
  [yt-sY0iicBlgcs], Coach Fel [yt-oD-pjHIWrKI], Ecoest [yt-QIy7P1Y4jOI], HERESY [yt-Dd9EG1Zn1U8], FiveKWatts
  [yt-SaWE1oSOQwE], Tangerine [yt-QyTYqL7dbdI].
- **Who disagrees**: Awiimot [yt-lgHen5ZtxOk] (in part): make the sacrifices a deliberate choice; they hit back, so a squishy hero with no vitality items is left a target at half HP, and a fast-clearing hero may prefer camps. Sinner's hits back for 80 + 1% max HP per hit: matches (`macro.md`).

### Early structures are strong: time attacks to their resist flip
- **Principle**: Trade inside your Guardian's range and leave theirs; do not chase a low enemy under their Guardian early, and dive only when your wave is ahead and walking with you. Lane Guardians get much weaker after 12:00 and Walkers after 18:00, so time structure pushes to the clock.
- **Reason**: early the Guardian out-damages any hero and has extra resist that flips to negative at a set time; troopers next to you take its shots.
- **Checkable facts**: Guardian +50% resist falling to -50% at 12:00: matches; Walker +65% to -65% at 18:00: matches; "pushing Walkers before 15-20 min is bad": matches (resist until 18:00); Guardian out-damages a hero early: matches [inferred] (Guardian PlayerDPS 116 vs at most ~71 burst DPS for a level-1 hero, `heroes/README.md`, `kelvin.md`); Guardians preferring troopers: not in our pages (`macro.md`). POSHYPOP: back off the moment the trooper in front of you dies near their tower, or you are chipped low and the lane is over.
- **Who says it**: some: 2 named creators (2 after 2026-11-26, 0 state a rank) + 2 Reddit commenters (2 threads):
  Deadlock Bible editorial team [bible-laning], Reddit user [rd-1yar2nr], Reddit user [rd-1yg3nb7 c:19ttoofg22shs],
  POSHYPOP [yt-kthi1t_pR28].
- **Who disagrees**: Reddit user [rd-1yg3nb7 c:19ttp0qtb0fr4]: Guardians do little unless enemies tank them a long time (said about holding a 2v1).

### Leave lane only when it changes a fight
- **Principle**: Leave lane when your wave has crashed into their Guardian, a teammate is about to die and you can get there in time, or an objective is about to spawn. Clear your wave first, arrive, take value, leave. Call "missing" when your opponent leaves; then either follow or hit their empty Guardian (Nightlyy: the lane whose opponent left should hard shove and take the tower or kill the lone laner). AVG: a lane you cannot win can be left early to gank mid.
- **Reason**: a gank makes a 3v2; staying splits waves three ways, leaves your partner 1v2 and costs your lane's souls. A rotation that arrives after the fight only loses a wave and Guardian HP.
- **Checkable facts**: Urn warning 30 s: matches; Rift in-world effect 60 s and announcement 20 s: matches (`macro.md`). Ganking "through a teleporter" during lane: differs if meant before 8:00: source implies teleporter ganks in lane, our page has teleporters opening at 8:00.
- **Who says it**: widely repeated: 4 named creators (2 after 2026-11-26, 1 state a rank): Paz [lane-guide-paz],
  AVG [fight-or-farm-avg], Deadlock Bible editorial team [bible-laning], Nightlyy [yt-wXBAL_3rMNw].
- **Who disagrees**: none found.

### Gank where the numbers already favour you (new in Run 5)
- **Principle**: When your lane is over (Guardian taken or lost) and you are not the one staying to farm it, or between waves, rotate to the lane where a kill or Guardian is most likely: judge by HP and ultimates on both sides (watch the top health bars). Do not pick a lane just because enemies are pushed onto your tower.
- **Reason**: ganking is about ending a lane; one extra hero changes a lane, and arriving where your laners are healthy with ults against half-HP enemies without ults converts, while chasing the most threatened tower is reactive.
- **Checkable facts**: none checkable.
- **Who says it**: some: 2 named creators (2 after 2026-11-26, 0 state a rank): Deathy [yt-6d-6FmQcKvI], Awiimot
  [yt-lgHen5ZtxOk].
- **Who disagrees**: Deathy argues against the common habit of rotating to whichever lane is under most pressure.

### Right after lane, hunt enemies farming their jungle
- **Principle**: Look for enemies who left lane to farm the jungle; kill them while they carry big soul bags.
- **Reason**: they build large unsecured bags before they are tanky, since few have reached the 4.8K investment bonus; a kill takes the bag plus the bounty (example: 700 bag plus 600 bounty).
- **Checkable facts**: 4.8K investment spike: matches (`economy_and_slots.md`); unsecured neutral souls drop as a bag on death: matches (`macro.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Rgpenguin [yt-Cw9C_NjaWPE].
- **Who disagrees**: none found.

### Fight before 8:00, not after (new in Run 5)
- **Principle**: Fight when there is nothing worth farming: a fight just before the 8:00 Sinner's spawn costs little. Aim to have stolen their Sinner's and camps by about 10:00 while your own wait.
- **Reason**: a death after 8:00 hands the enemy the valuable resources on your side of the map.
- **Checkable facts**: Sinner's spawn 8:00: matches (`macro.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): Daniway [yt-o6LRaHE_ZUI].
- **Who disagrees**: none found.

## Early and even (default lane play)
**How to recognise it**: clock under ~8:00, your souls within a few hundred of your lane opponent's, K/D roughly
level, both Guardians up. Sources give no exact threshold for "even"; a Reddit user [rd-1ycdcpc] treats 500-800 souls up as "ahead".

### This patch, the lane result matters more and boxes less
- **Principle**: Since the 2026-11-26 patch, build an early lead and snowball it; win the lane and push the Guardian rather than leaving lane at ~3:00 for box runs. Wave control matters more than running boxes.
- **Reason**: jungle and crate value were cut, so losing lane and farming the jungle no longer works; with the Rift's comeback resists removed an early lead is not erased by one free Rift, and kills on fed players carry bigger respawn penalties; orb pickup ranges shrank, so collecting souls forces players forward.
- **Checkable facts**: crate value now 18 + 2.0/min: matches (small soul pickup 18 + 2/min); old value 23 + 1.8/min: not in our pages; tier-2 camps at 5:00: matches; Rift trailing resist removed: matches ([text] 2026-11-30); richer players respawn later: matches (+6 to +22 s from 10:00) (all `macro.md`). Midlock: never miss a wave; his rough order of soul sources is troopers, then Sinner's, kills, boxes (he is unsure): not in our pages as a ranking.
- **Who says it**: widely repeated: 4 named creators (4 after 2026-11-26, 0 state a rank): HERESY [yt-Dd9EG1Zn1U8],
  DuckFilms [yt-gwEul-FAWUk], POSHYPOP [yt-kpXw-CsLp2o], Midlock [yt-jaUUre3I1DU].
- **Who disagrees**: Chuckjoe/Joechuck [yt-cfkVK0JAH_0] (pre-patch): lane is less important in the current meta, so an early gun-spike package that mainly pays off in lane is worth less. Deadlock Aura 2bStron9er [yt-7zxDcfTBLOI] (pre-patch): the comeback system was buffed, an early kill gives little.

### Clear the wave before you trade; poke only with wave priority
- **Principle**: Kill the enemy wave (push it toward their Guardian) before trading with the laner, ideally trading at the moment they must deal with your minions. Do not fight inside their wave unless a kill is sure. Poke only when your troopers are winning; prioritise the wave over chip damage unless you play a kill-lane hero. Think of lane as transactions: kill two of theirs while they kill one of yours and you now have priority to poke safely. Treat your wave as an army: step up (to a flank angle, MikeSwift) when it is shoved forward, back off when it is about to die.
- **Reason**: early troopers deal a lot of damage, so trading while their wave shoots you loses; once your troopers win they fight for you and the HP gap evens out; minions dying unattended can be denied; a few points of damage on the laner matter less than the wave; a fast clear buys time to trade or run boxes while they still clear (Awiimot).
- **Checkable facts**: troopers hit heroes 10% harder since the patch (HERESY), "troopers were buffed" (FiveKWatts [yt-9SdKexOqOo8]), the enemy wave adds 100-200 damage to a trade (Nightlyy) / about 200 in one trade (Tangerine): not in our pages (our page: trooper damage to players ×0.5 scale, `macro.md`). Waves every 30 s (pot_dl, Awiimot): matches (`macro.md`).
- **Who says it**: widely repeated: 9 named creators (4 after 2026-11-26, 4 state a rank) + 5 Reddit commenters (2
  threads, up to 4 from one): Metro Deadlock [yt-cvj2B44dt10], Reddit user [rd-1yar2nr c:19ti53sjmxeip], Reddit
  user [rd-1ycdcpc c:19tlh4gi06bk3], Reddit user [rd-1ycdcpc c:19tlgssvq8iyt], Reddit user [rd-1ycdcpc
  c:19tlg2w0x3wg2], Paz [lane-guide-paz], Dreamer [yt-QpUUlNRkZMM], Tangerine [yt-zjnLopdtpdg, yt-QyTYqL7dbdI],
  Reddit user [rd-1ycdcpc c:19tmb42ptx81v], Deadlock Bible editorial team [bible-laning], MikeSwift
  [yt-iWpbaSo3Ilw], pot_dl [yt-AV-XutD2kfE], Nightlyy [yt-wXBAL_3rMNw], Awiimot [yt-lgHen5ZtxOk].
- **Who disagrees**: none on the rule. When clearly winning, some prefer holding the wave on your side instead of shoving (see "Early and ahead").

### Use the shoved-wave window: camps, boxes, ganks
- **Principle**: After shoving, use the time before the next wave: take your or the enemy's camp, grab boxes or gank, then come back for the next wave (a wave-camp-wave rhythm), returning when troopers threaten your Guardian. Leave only after shoving; take small camps only while your wave is pushing (Coach Fel). Shotty: leave as soon as the wave is dead rather than poke the laner.
- **Reason**: a shoved wave keeps the enemy busy clearing and buys you time; a camp gives souls, while a 200-damage trade gives nothing (side lanes have healing pickups and medic troopers, so poke is healed by the next wave, Shotty); this routine is what puts you ahead in souls and keeps waves from dying.
- **Checkable facts**: next wave every 30 s: matches; tier-1 camp respawn "about 1:30": matches (85 s) (`macro.md`); "a pushed wave buys about 20 s" (pot_dl) / "about 30 s before it crashes" (Dreamer): not in our pages (travel time); "a few heavy boxes per wave add up to items ahead in 2-3 minutes" (Shotty): not in our pages (heavy crate 36 + 4/min each, `macro.md`).
- **Who says it**: widely repeated: 9 named creators (5 after 2026-11-26, 2 state a rank) + 2 Reddit commenters (1
  thread): Tangerine [yt-zjnLopdtpdg], Tinjus [yt-fYAnjrHmCJk], pot_dl [yt-J_4lqe2WleQ], Metro Deadlock
  [yt-cvj2B44dt10], Dreamer [yt-QpUUlNRkZMM], Reddit user [rd-1yh8lkf c:19twhavo0omip], Reddit user [rd-1yh8lkf
  c:19tw688xvzeo3], AndrewChicken [yt-d1csS3QTzFU], Coach Fel [yt-p_vAPYoeyuA], Shotty [yt-NNbrCxDiS4o], Awiimot
  [yt-lgHen5ZtxOk].
- **Who disagrees**: Coach Fel [yt-oD-pjHIWrKI]: not when you hold an ability lead (stay and fight; see "ahead").

### Take the enemy's camps and boxes before your own
- **Principle**: Go for the enemy's tier-1 camp and enemy-side boxes first (yours stay up), especially after shoving them in or when their laner is nearly dead or away; tell your partner, then be back for the next wave because priority on it matters.
- **Reason**: you gain the souls and deny them at the same time; an advantage must be spent on something (Deathy); pro teams in an analysed match did this with a roamer's help, stealing a camp of close to 400 souls.
- **Checkable facts**: "close to 400 souls from one camp": not in our pages (camp sizes unknown, `macro.md`).
- **Who says it**: widely repeated: 6 named creators (5 after 2026-11-26, 1 state a rank) + 2 Reddit commenters (2
  threads): Shyerow [yt-uomBmXDOpNM], Reddit user [rd-1yh8lkf c:19twhavo0omip], Ecoest [yt-QIy7P1Y4jOI], Reddit
  user [rd-1yg3nb7], pot_dl [yt-J_4lqe2WleQ], Tangerine [yt-zjnLopdtpdg], Deathy [yt-6d-6FmQcKvI], Nightlyy
  [yt-wXBAL_3rMNw].
- **Who disagrees**: none found.

### Secure every one of your own orbs
- **Principle**: Securing your souls comes first: keep a bullet ready for the orb above every dying trooper, melee low troopers when it is safe, never leave orbs on the ground. If you are being denied, last-hit with melee.
- **Reason**: half a trooper's value is the flying orb and an orb the enemy shoots first goes entirely to them; a melee last hit claims the orb automatically; small per-wave losses add up. A denied early soul is about a 100-soul swing. Nightlyy: being denied on wave one means you cannot buy your first 800-soul item while they can, which gives them the next trade.
- **Checkable facts**: half the bounty in the orb: matches; denier gets 100%: matches; melee kill autoclaims: matches; 100-soul swing (50 lost, 50 gained at a 100 bounty): matches [inferred] (`macro.md`). Simultaneous shots go to the securing team; shooting an orb refunds the bullet; an ability kill that counts as melee secures instantly: not in our pages. First item 800: matches (T1 cost, `out/items.md`).
- **Who says it**: widely repeated: 8 named creators (5 after 2026-11-26, 2 state a rank) + 2 Reddit commenters (1
  thread): Metro Deadlock [yt-cvj2B44dt10], MikeSwift [yt--k9wju_Q_pA], zt0L [yt-potvERMntjI], Paz
  [lane-guide-paz], Reddit user [rd-1ycdcpc c:19tllx17e4tfm], Reddit user [rd-1ycdcpc c:19tmb42ptx81v], Deadlock
  Bible editorial team [bible-laning], POSHYPOP [yt-kthi1t_pR28], Nightlyy [yt-wXBAL_3rMNw], Shotty
  [yt-NNbrCxDiS4o].
- **Who disagrees**: none found.

### Deny their orbs when it is cheap
- **Principle**: Shoot the orb of your own trooper killed by the enemy hero and contest orbs they aim at; deny when the enemy fails to secure (e.g. a laner rotating away). Technique (B3C): watch the enemy's crosshair, pre-aim where the orb will appear. Some put denies, especially in the first two minutes, above everything except punishing a badly placed enemy (Shotty).
- **Reason**: every deny is souls the enemy does not get, for the whole game; a clean deny can be worth more than chip damage; one deny on wave one can decide who gets the first 800 item, and souls compound. A melee last hit cannot be denied, and some abilities (walls, accuracy debuffs) stop the enemy securing (B3C).
- **Checkable facts**: first-wave deny "30 souls": matches [inferred] for a shared lane (orb 50 × 0.54 share = 27); "60 with two charges": not in our pages; "one deny decides the first 800 item": not in our pages (`macro.md`). "A melee last hit produces no orb" (B3C): matches in effect (melee kill autoclaims the orb, `macro.md`).
- **Who says it**: widely repeated: 4 named creators (2 after 2026-11-26, 0 state a rank) + 4 Reddit commenters (1
  thread): Deadlock Bible editorial team [bible-laning], Reddit user [rd-1ycdcpc c:19tlg2sk8fd38], Reddit user
  [rd-1ycdcpc c:19tmd7kv88miq], Reddit user [rd-1ycdcpc c:19tlk91gbx2x0], Reddit user [rd-1ycdcpc c:19tmg3d1ck268],
  Paz [yt-X5KmzW3tbYI], B3C [yt-7Q5GSaFP0Wo], Shotty [yt-NNbrCxDiS4o].
- **Who disagrees**: Eskay [yt-mOyPbucB8NI]: opening on denies is low value (about 30 souls), trade damage instead. Metro Deadlock [yt-cvj2B44dt10]: only deny near your creeps or when the enemy is under pressure; waiting in the open wastes time the enemy can predict.

### HP is a resource: spend it when healthier, reset when you are the low one
- **Principle**: Decide whose turn it is from the duos' total HP and wave priority. On your turn (healthier), trade aggressively: zone, poke, go for the kill or steal their boxes and camps. Clear the wave while taking less damage than they do (cover, out of sight). On their turn (you are low, e.g. under ~30%, and they are full), stop trading: play for denies, farm boxes and healing pickups, or reset, and let your partner hold the wave; walk back up by stalling, not by trading HP.
- **Reason**: unused HP gains nothing while the enemy regenerates; count barriers and self-heals in the trade (Nightlyy: deal 100, take 120, heal 40 is a win); if both clear the wave but you take 300 and they take 200, you lost; a low-HP laner cannot contest anything, a ~50-damage poke changes nothing, and the enemy will spend their HP badly if you wait (Deathy); losing a trooper or two to a reset costs less than being useless for a minute and a half.
- **Checkable facts**: none checkable.
- **Who says it**: widely repeated: 7 named creators (5 after 2026-11-26, 4 state a rank) + 1 Reddit commenter (1
  thread): Metro Deadlock [yt-cvj2B44dt10], Reddit user [rd-1ycdcpc c:19tm762cmi3gl], Tangerine [yt-zjnLopdtpdg],
  Nik Krajnc [yt-u_Sieyq31sQ], MikeSwift [yt--k9wju_Q_pA, yt-iWpbaSo3Ilw], Deathy [yt-6d-6FmQcKvI], Coach Fel
  [yt-p_vAPYoeyuA], Nightlyy [yt-wXBAL_3rMNw].
- **Who disagrees**: none found.

### Use healing pickups and the medic trooper instead of leaving lane
- **Principle**: Learn the healing pickup ("bats", "snacks", "grapes", "apples" in captions) spots and take them every time they are up between waves, pairing them with box runs, instead of fighting low or walking to base; use the medic (healing) trooper's heal. Metro: kill the healing trooper last, after trading, so you take the heal when you need it; if you are full and your partner is low, step out so they get it alone (Deathy: and do not kill it so far forward that your low partner cannot reach it).
- **Reason**: a free heal keeps you in lane; going to base costs time and souls (Awiimot); between equal players the one using pickups wins lane; returning at full HP wins fights you would lose at 400 HP (MikeSwift); troopers hit harder since the patch, so you cannot stand in the wave low (FiveKWatts); the medic heal splits between allies in range, so picking it up at full HP wastes it.
- **Checkable facts**: pickup heal amount: sources conflict (40% max HP, HERESY [yt-l5wKOegakd4]; 14% over 4 s, POSHYPOP; 14%, pot_dl and Awiimot; 10% with 3-min respawn, HERESY [think-eternus-heresy] pre-patch): not in our pages (only the count, 36 healing snacks); spawn 2:30 and respawn 2 min (FiveKWatts: 2 min after pickup; Awiimot: 3 min after taken): not in our pages; medic trooper drops an area heal for its team: matches (13% missing HP + 150 over 4 s, `macro.md`); the heal splits between allies: not in our pages. Metro's "kill the enemy healing trooper, then take the orb": differs: source has the killer taking the heal of an enemy medic, our page says the pickup is for the medic's own team ("own team only", `macro.md`, meaning [inferred]).
- **Who says it**: widely repeated: 9 named creators (5 after 2026-11-26, 4 state a rank) + 1 Reddit commenter (1
  thread): HERESY [yt-l5wKOegakd4, think-eternus-heresy], POSHYPOP [yt-kpXw-CsLp2o], pot_dl [yt-_vn3iy98W3Q],
  Reddit user [rd-1ycdcpc c:19tllx17e4tfm], Metro Deadlock [yt-cvj2B44dt10], Paz [lane-guide-paz], Deathy
  [yt-6d-6FmQcKvI], MikeSwift [yt-iWpbaSo3Ilw], FiveKWatts [yt-9SdKexOqOo8], Awiimot [yt-lgHen5ZtxOk].
- **Who disagrees**: none on using pickups. HERESY calls buying regen without knowing pickup spots "lazy"; others still buy sustain first (see "First shop trips").

### Read the lane at spawn and set the plan from it
- **Principle**: At spawn compare the two duos' kits (wave clear, poke, all-in, sustain, base HP, range, damage type). If yours is stronger, press it; if not, play passive and skip greedy buys. Play to your duo's win condition and deny theirs (vs bad wave clear, out-push; vs low regen, out-sustain; vs squishy, burst). In a bad range matchup avoid trading, clear from behind walls and force trades only in tight spaces (Nightlyy). A duo with hard CC plus heals need not play passive: hold one enemy with the stun, fight for priority, turn it into Guardian damage (Teetwo). AVG and Nightlyy: if the lane is known to be very hard, swap hero or lanes before it starts.
- **Reason**: unwinnable fights in a weaker lane leave you so poor you are useless later (ftFades' Ivy example); every later phase builds on the lane result; a lane that only stalls can still win if the other lanes win. Damage type matters: a hero with negative spirit resist should fear short-cooldown spirit burst, not gun-only or dodgeable damage (Awiimot).
- **Checkable facts**: Pocket -15% spirit resist: matches (`pocket.md`); Viscous Splatter "about 15 s cooldown, about 150 damage": differs: our page 26 s base (12 s after T2), 55 damage +45 at T1, +0.7×SP (`viscous.md`); Dynamo's stomp T2 adds bullet shred and slow: matches (-15% bullet resist, -24% move speed for 4 s, `dynamo.md`).
- **Who says it**: widely repeated: 7 named creators (5 after 2026-11-26, 2 state a rank) + 1 Reddit commenter (1
  thread): ftFades [yt-SntfDJYhb5Y], POSHYPOP [yt-nkpDMW4bi9Y], Paz [lane-guide-paz], Reddit user [rd-1ycdcpc
  c:19tlg2sk8fd38], AVG [yt-wQCYfKbIkW4], Nightlyy [yt-wXBAL_3rMNw], Awiimot [yt-lgHen5ZtxOk], Teetwo
  [yt-qlRK8rrn55M].
- **Who disagrees**: see "Test the player, not the paper matchup" below: the opening waves can overturn the paper read. Teetwo argues against the view that support duos should play for farm.

### Test the player, not the paper matchup (new in Run 5)
- **Principle**: Use the first wave or two to measure the skill gap with your lane opponents. If you are clearly better you can bully them even in a lane you should lose on paper; against a strong laner start normally, but cut aggression as soon as you lose trades (Nightlyy).
- **Reason**: lanes are not decided in a lab: the actual players matter more than the theoretical matchup, and the opening waves show which way it goes; skill still beats matchup (Awiimot).
- **Checkable facts**: none checkable.
- **Who says it**: some: 3 named creators (3 after 2026-11-26, 0 state a rank): Deathy [yt-6d-6FmQcKvI], Awiimot
  [yt-lgHen5ZtxOk], Nightlyy [yt-wXBAL_3rMNw].
- **Who disagrees**: none found (it qualifies "Read the lane at spawn" above).

### Trade when they cannot answer
- **Principle**: Trade when the enemy steps up to last-hit (heavy melee on a trooper, aiming at troopers) or right after they spend a long-cooldown or escape ability; commit only after their dash is used. Judge a trade by what it cost you (stamina, abilities, regen), not just damage dealt.
- **Reason**: a distracted target or one without its escape cannot answer; once the lane-defining ability is spent the enemy has little damage; spending cooldowns for a small HP edge leaves you weaker for the next fight.
- **Checkable facts**: parry stuns the attacker: matches [inferred] (`effects.md`); Extra Regen T1 800, regen 2.5 (+1.5 out of combat): matches; Healing Rite 300 HP over 20 s, broken by enemy damage, 70 s cooldown: matches (`out/items.md`); Seven's abilities 2/3 "about 30 s" vs Calico's 2 "about 10-11 s": differs: our pages have Seven's Static Charge 42 s and Power Surge 50 s base (22 / 32 s after T1) and Calico's Leaping Slash 13 s (`seven.md`, `calico.md`).
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 1 state a rank): MikeSwift [yt--k9wju_Q_pA],
  Deadlock Bible editorial team [bible-laning], Paz [lane-guide-paz].
- **Who disagrees**: none found.

### Trade on your own cooldowns (new in Run 5)
- **Principle**: Go into trades when your damaging (and defensive) abilities are up; when they are down, step out of range (especially against close-range heroes) and push, take boxes or camps instead. On a hero whose damage is on-hit, extend trades rather than poke.
- **Reason**: a weak or ability-reliant laner's power is almost entirely in its cooldowns, so fighting without them is much weaker; sitting next to close-range heroes without your abilities lets them use their kits at their best (Tangerine); on-hit damage grows the longer the fight lasts (pot_dl).
- **Checkable facts**: Seven's third ability "about 31 s, about 35 s with item cooldown reduction" (Rgpenguin): differs: our page has Power Surge at 50 s base, 32 s after T1 (`seven.md`).
- **Who says it**: some: 3 named creators (1 after 2026-11-26, 2 state a rank): Tangerine [yt-QyTYqL7dbdI],
  Rgpenguin [yt-UcfJFweSrWo], pot_dl [yt-AV-XutD2kfE].
- **Who disagrees**: none found.

### Pick the lane target where your damage sticks
- **Principle**: Focus the healer/support of the enemy duo (Kelvin, Nurse Harrow) and keep them low; focus the laner with less regen and fewer shields (FiveKWatts) or without the 4.8K vitality spike (Nightlyy); do not pour damage into a hero with huge self-regen (Abrams) or one fuelled by being shot (Victor); shoot the partner instead.
- **Reason**: while the healer lives the partner sustains far more HP, and removing them makes the duo killable; damage on a high-regen hero is wasted and damage on Victor charges his pain battery; an enemy without the vitality spike is especially squishy.
- **Checkable facts**: Kelvin gun about 71 DPS: matches (burst DPS 70.9, `kelvin.md`); 4.8K investment spike: matches (`economy_and_slots.md`).
- **Who says it**: widely repeated: 5 named creators (4 after 2026-11-26, 0 state a rank): DuckFilms
  [yt-f4s_56MZ2H8], BasimZB [yt-ZuDZghmBX54], Paz [yt-X5KmzW3tbYI], FiveKWatts [yt-9SdKexOqOo8] (no reason given),
  Nightlyy [yt-m2AAaMPxBAA].
- **Who disagrees**: none found.

### Match your lane partner's tempo
- **Principle**: Be active when your partner goes in, and do not start trades they are not positioned to join, especially with no wave and their duo together. Watch your partner's HP and position as well as yours, and do not stand where they cannot back you up (Deathy). Watch the minimap for ganks. In solo queue, take camps in the window after pushing rather than brawl alone.
- **Reason**: a good engage done alone loses if both enemies collapse on you; a lone, low laner with no backup is simply run down; uncoordinated lanes produce bad trades.
- **Checkable facts**: none checkable.
- **Who says it**: some: 3 named creators (3 after 2026-11-26, 1 state a rank): Arcus (coach, Gamin4Hope video)
  [yt-WX-j7kwZtEk], pot_dl [yt-J_4lqe2WleQ], Deathy [yt-6d-6FmQcKvI].
- **Who disagrees**: on the wave when your partner engages: Arcus says do not stand clearing the wave while they fight; Deathy [yt-6d-6FmQcKvI] says shove the wave in front of you as fast as possible first, then join, because a fully pushed wave pays off even if your partner dies (your troopers are hitting their tower).

### Collapse on the hurt or isolated laner (new in Run 5)
- **Principle**: When both enemies trade with you, keep pressure on the one who is already lower instead of spreading damage; when you see an enemy separated from their partner and very hurt, run at him.
- **Reason**: a kill is close on the one already low; a lone, low laner with no backup can simply be run down.
- **Checkable facts**: none checkable.
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank): FiveKWatts [yt-SaWE1oSOQwE], Deathy
  [yt-6d-6FmQcKvI].
- **Who disagrees**: none found.

### Build the lead from farm; lane kills are a bonus (new in Run 5)
- **Principle**: Aim for a reliable soul lead from waves, camps, boxes, Sinner's, buffs and the enemy tower; treat lane kills as a bonus, not the plan. Exception: an enemy who is genuinely feeding (about five kills) can be snowballed into the mid game (Nightlyy).
- **Reason**: kills add souls that are not otherwise on the map but are unreliable; a player who dies a couple of times early can still catch up, while tower and farm raise your income every game.
- **Checkable facts**: none checkable (Nightlyy notes it may change if bounties go up).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 1 state a rank): Tangerine [yt-QyTYqL7dbdI],
  Nightlyy [yt-wXBAL_3rMNw].
- **Who disagrees**: "Ahead: press the lead and snowball" authors (POSHYPOP, Paz, HERESY and others): keep killing when ahead, since the patch an early lead is harder to erase.

### Hold your defensive tool for the abilities that can kill you
- **Principle**: At the start of lane, name the one or two enemy abilities that can kill you (a charged stun, a big burst) and keep your dodge/defensive ability (and extra points in it) for those, not for trading. Skip the extra defensive points if the lane has no kill tool.
- **Reason**: dying in lane costs far more than the trade damage you would gain.
- **Checkable facts**: none checkable.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Dreamer [yt-QpUUlNRkZMM].
- **Who disagrees**: none found.

### Step out while you carry a stacking or damage-cut debuff
- **Principle**: When an enemy's ramping debuff is stacking on you (Haze Fixation, Infernus Afterburn, Mina Love Bites, Paradox, Mirage) or you are hit by Warden's flask, break line of sight and re-engage once it falls off.
- **Reason**: these deal much more as stacks build (or burst on proc), and the flask cuts your weapon damage, so any trade taken then is lost.
- **Checkable facts**: Alchemical Flask -30% weapon damage: matches (`warden.md`); Plated Armor slows on-hit build-ups: matches in part (50% on-hit prevention; note it is a Vitality T4, 6,400 souls, `out/items.md`); Haze Fixation "ramps hard around 10 stacks, 40 then 80": not in our pages.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): DuckFilms [yt-f4s_56MZ2H8].
- **Who disagrees**: none found.

### Skip early fights that cannot end fast
- **Principle**: With no ultimates and little burst on your side, do not take drawn-out early fights; invade early only if enemies would die together quickly.
- **Reason**: early respawns are short, so kills taken one by one are undone before you can convert them.
- **Checkable facts**: early respawn "about 15 s": differs: our page has 8 s until 5:00, ramping to ≈18 s by 10:00 (`macro.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Nik Krajnc
  [yt-u_Sieyq31sQ].
- **Who disagrees**: none found.

### Throw slow AoE skillshots at the wave, not at heroes in the open (new in Run 5)
- **Principle**: If a slow AoE skillshot is also your main wave clear, use it on grouped creeps; aim it at heroes only when they are stuck under their tower clearing creeps or have overstepped and must walk back through the area.
- **Reason**: better players simply dodge a telegraphed projectile, so you lose your wave clear for nothing; they can only fail to dodge when forced to stand somewhere.
- **Checkable facts**: Radiant Daggers hitting two creeps for 125: not in our pages (Celeste's Radiant Daggers cooldown 33 s, `celeste.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): pot_dl [yt-AV-XutD2kfE].
- **Who disagrees**: pot_dl argues against the common habit of throwing it at the enemy hero in lane.

### Against a parrying laner, melee when they don't expect it (new in Run 5)
- **Principle**: Do not melee the moment you come into range or when the enemy is nearly dead; shoot, then melee after a moment in range. Against a parrying opponent prefer light melee over heavy.
- **Reason**: opponents expect the melee at those moments; light melee applies the same on-hit effect, while a heavy melee roots you in a slow animation so a parry plus a dash lets them escape.
- **Checkable facts**: light and heavy melee on-hit the same (27 on screen): not in our pages; parry stuns the attacker: matches [inferred] (`effects.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): pot_dl [yt-AV-XutD2kfE].
- **Who disagrees**: none found.

## Your lane partner is away (box runs, 2v1)
**How to recognise it**: around 3:00 (boxes) or later, one ally in your lane is missing from it on the minimap, or
the enemy duo has left their wave. On a single snapshot: the clock, and lane positions if visible; otherwise not
readable from the scoreboard.

### Box runs: shove first, keep them short, don't strand your partner
- **Principle**: Only leave for boxes after shoving the wave; prefer short routes (or just the lane boxes, or the enemy's) and come back. Break boxes on the way back to lane, not instead of lane, shoot them from range, and do not run boxes at low health (B3C). If your partner cannot hold the lane alone, take the short route; do not leave if it gets them killed.
- **Reason**: an absent partner leaves a 2v1 where they lose souls to denies and can be pushed under tower and killed; staying near lets you help and be helped; box souls are unsecured and drop if you die (B3C).
- **Checkable facts**: boxes at 3:00: matches; ~60% of crates drop souls: matches; tough crates need a heavy melee: matches; "over 500 crates": differs: our page has 431 crates plus 78 heavy crates (`macro.md`); "respawn 3 min after broken": differs: 165 s (`macro.md`); box souls unsecured: not in our pages (only neutral camp souls are listed as unsecured, `macro.md`).
- **Who says it**: widely repeated: 5 named creators (2 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1
  thread): Deadlock Aura 2bStron9er [yt-7zxDcfTBLOI], Reddit user [rd-1yg3nb7], Dreamer [yt-QpUUlNRkZMM], Ecoest
  [yt-QIy7P1Y4jOI], Tinjus [yt-fYAnjrHmCJk], B3C [yt-7Q5GSaFP0Wo].
- **Who disagrees**: see the next principle (one laner can run boxes on purpose). Clean-Elderberry argues against copying pro long box routes without their movement.

### One solo laner, one box runner
- **Principle**: From 3:00, if one partner can hold the wave safely (a stalemate lane, or your partner is not under pressure), let them clear alone (give the waves to the one who scales) while the other runs boxes or farms the nearby camps. A weak laner can win the lane economically this way. If your partner contributes nothing, ask them to run boxes so you get solo waves. Do not waste time away from lane (Awiimot).
- **Reason**: waves still get collected, boxes and camps are extra income nobody else takes, and solo waves are richer per player than shared ones; both partners on solo income maximises the duo's souls (Rgpenguin, Awiimot).
- **Checkable facts**: sharing a wave pays the team 108% vs 100% solo: matches (`macro.md`, [inferred] from the split table); HERESY's aside that splitting waves lowers team soul income: differs (our page: two sharing pay 108%); Rgpenguin and Awiimot's "more for the duo" holds only because the camp or box souls are added on top [inferred]; camp respawn "about 1:30": matches (85 s); "a box run is worth about 100-300 souls": not in our pages (`macro.md`).
- **Who says it**: widely repeated: 4 named creators (2 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1
  thread): Paz [lane-guide-paz], HERESY [think-eternus-heresy], Reddit user [rd-1yfyaja c:19ttexogkvtz8], Rgpenguin
  [yt-UcfJFweSrWo], Awiimot [yt-lgHen5ZtxOk].
- **Who disagrees**: Paz himself: not always optimal at higher levels. The box-run principle above warns against leaving a 2v1.

### Left alone in a 2v1: farm safely and concede the Guardian before dying
- **Principle**: Do not try to win the lane. Prioritise the wave over shooting heroes, buy Monster Rounds and healing, soak solo trooper souls, grab your own boxes and small camp when they push, and give up the Guardian (then farm at the Walker) rather than die. Tell the team so someone can rotate.
- **Reason**: a solo laner gets all the trooper souls; deaths feed the enemy and cost more than a Guardian; laning ends around 9 minutes and Walkers have high resists, so enemies rarely push them early.
- **Checkable facts**: Walker resist makes early Walker pushes bad: matches (+65% falling to -65% at 18:00, `macro.md`); "laning ends about 9 minutes": not in our pages.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank) + 11 Reddit commenters (2
  threads, up to 8 from one): Reddit user [rd-1yg3nb7 c:19ttonwfinj5u], Reddit user [c:19ttpit74062q], Reddit user
  [c:19ttpivrd95tt], Reddit user [c:19ttp0qtb0fr4], Reddit user [c:19ttp8pdbx6mc], Reddit user [c:19ttozgo3af9e],
  Reddit user [c:19ttoofg22shs], Reddit user [c:19ttq33ftvt8k] (all rd-1yg3nb7), Reddit user [rd-1yfyaja
  c:19ttexogkvtz8], Reddit user [c:19ty17g3yjxc1], Reddit user [c:19ttiz4916t1h], Nightlyy [yt-wXBAL_3rMNw] (do not
  dive a 1v2 into their wave when down souls and both enemy ults are up).
- **Who disagrees**: within the thread: Reddit user says stay under the Guardian; Reddit user says do not stand and fight under it, back off and farm boxes and camps instead; Reddit user says hold the Guardian close to 9:00 if you safely can.

### The enemy duo left their wave: freeze it
- **Principle**: When both enemy laners leave to run boxes (or stand away from their troopers), stop shooting so their wave crashes into yours unattended, and be there early for the next fight.
- **Reason**: troopers killed by troopers with no enemy hero near pay nobody (no orb), so the duo loses ~450-500 souls, which can decide the lane and give you the ultimate first.
- **Checkable facts**: one wave ≈440 souls at 5:00: matches; troopers dying to an objective pay 0: matches (`macro.md`); troopers killed by troopers, or dying with no hero nearby, pay nobody: not in our pages (our page only defines "near" as within 42 m for the split, `macro.md`).
- **Who says it**: some: 2 named creators (0 after 2026-11-26, 0 state a rank): Paz [lane-guide-paz], FiveKWatts
  [yt-SaWE1oSOQwE].
- **Who disagrees**: none found.

## Early and behind in lane
**How to recognise it**: clock under ~10:00 and you are down souls to your lane opponent (sources' examples: a couple
of hundred souls and one death; 0-3 in kills), or you are dying repeatedly. No source gives a hard threshold.

### Don't panic over an early death or a bad first minute
- **Principle**: An early lost kill, a brief disconnect or a rough first minute against a sustain lane is easy to play back; keep taking boxes and camps on time and punish the enemy when they overcommit.
- **Reason**: an early kill is worth little (less than a wave), and if your partner survives the souls only shift to them; sustain lanes win by making you play scared, and if you recover HP you out-damage them.
- **Checkable facts**: early kill worth less than a wave: matches [inferred] (base kill bounty 200 at 0:00, 450 at 5:00, +175 for a player's first kill, vs ≈400-440 for a full wave); respawn 8 s before 5:00: matches (`macro.md`); "the comeback system was buffed in the last patch" (2026-11-23 video): not in our pages.
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank) + 2 Reddit commenters (2 threads):
  Deadlock Aura 2bStron9er [yt-7zxDcfTBLOI], Reddit user [rd-1y61u5z c:19t85gt8yco5h], BasimZB [yt-1pnA523Or_w],
  Reddit user [rd-1ycdcpc c:19tlggtt3t5hc].
- **Who disagrees**: HERESY [yt-Dd9EG1Zn1U8] and DuckFilms [yt-gwEul-FAWUk]: since the patch an early lead is no longer easily erased. Ecoest [yt-QIy7P1Y4jOI]: above all do not lose lane, since giving the enemy their ultimate first hurts the other lanes.

### Behind or in an unwinnable lane: stop trading, bank souls, don't die
- **Principle**: Treat the lane as soul gathering, not a kill or tower race: clear the wave, take boxes, camps and solo orbs, and do not keep trading into an opponent who is ahead. Losing your tower is not losing the lane if you have more souls. Against tanky sustain lanes, don't force kills; bank souls and take the Guardian only when their ults are spent.
- **Reason**: souls are what carry into the mid and late game; each death feeds the enemy and lets them snowball, and towers fall eventually anyway. Winning lane can just mean not feeding and leaving with reasonable farm.
- **Checkable facts**: none checkable.
- **Who says it**: some: 3 named creators (3 after 2026-11-26, 2 state a rank) + 3 Reddit commenters (1 thread):
  Arcus (coach, Gamin4Hope video) [yt-WX-j7kwZtEk], Reddit user [rd-1ycdcpc c:19tlg2sk8fd38], ftFades
  [yt-SntfDJYhb5Y], Reddit user [rd-1ycdcpc c:19tmd7kv88miq], Reddit user [rd-1ycdcpc c:19tlfzldmqewy] (bare),
  Tinjus [yt-fYAnjrHmCJk].
- **Who disagrees**: DuckFilms [yt-gwEul-FAWUk]: sacking a lost lane to farm the jungle no longer works this patch (jungle and crates nerfed); win the lane instead.

### Your hero is a weak laner: survive, keep souls even, play for after lane
- **Principle**: On a hero with a poor lane (big hitbox, low early damage, small clip, low regen; e.g. Rat King, Haze, Celeste, Mina), a tied lane is a win: take the survival ability first, use it to walk up for minions, clear from cover, push the wave before small camps, take only fights with a clear edge, run boxes, and buy lane items that set up your post-lane fights. Do not follow a diving partner under the tower (Reddit user [rd-1yc8mwg c:19tl8t8f52rdx]). Pair such a hero with a strong laner who baits enemies forward; your kills come when they overstep (pot_dl).
- **Reason**: the hero's value arrives after lane (gun spike, tankiness, ultimate for ganks), so dying in lane is the only real way to lose value; forcing bad fights loses the lane. pot_dl adds: still try to win lanes while learning, to find your limits.
- **Checkable facts**: Rat King's armour barrier 15% max HP at first point, 25% at T3: matches; T2 cooldown 14 s: matches (22 - 8); "30% bullet return" (Coach Fel): differs: our page 15% base +20% at T2 = 35% (`rat-king.md`). Celeste 8-bullet clip, 1 HP/s regen, 38 s defensive cooldown: matches (`celeste.md`, Dazzling Trick 38 s).
- **Who says it**: widely repeated: 4 named creators (1 after 2026-11-26, 3 state a rank) + 2 Reddit commenters (2
  threads): Piggy [yt-Wc1Se8e2gzU], Prez [yt-TS8dnbUZlV8], Reddit user [rd-1ycdcpc c:19tlgpdzu2cxx], Coach Fel
  [yt-ymOBiB-SpvY], pot_dl [yt-AV-XutD2kfE], Reddit user [rd-1yc8mwg c:19tl8t8f52rdx].
- **Who disagrees**: none found.

### Weak laner: no tier-2 camps during lane (new in Run 5)
- **Principle**: A weak laner who clears camps slowly should not spend HP and cooldowns on tier-2 camps during laning; stay on the wave, take tier-1 camps and box runs (which cost nothing), and farm camps once laning is over.
- **Reason**: the camp costs a chunk of HP and your cooldowns; meanwhile the enemy shoves the wave, you return to your Guardian low with no abilities, and they take it. Top players of the hero do not farm camps in lane.
- **Checkable facts**: "a tier-2 camp cost about 300 HP plus a dagger charge and the shield": not in our pages (tier-2 creep 354 HP, `macro.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): pot_dl [yt-AV-XutD2kfE].
- **Who disagrees**: "From 5:00, take tier-2 camps between waves" authors, for heroes in general.

### A third enemy shows up: call it and back off
- **Principle**: When an extra enemy arrives in your lane (or four group on it), call it to the team and back off to your Guardian; secure what souls you can and run boxes, and let them shove rather than be denied or killed. With abilities and stamina down, leave even if the Guardian falls.
- **Reason**: you never win a 2v3 (or a 2v1), and at low HP even the minions finish you; a Guardian already low is lost anyway (FiveKWatts).
- **Checkable facts**: none checkable.
- **Who says it**: some: 3 named creators (3 after 2026-11-26, 0 state a rank): pot_dl [yt-J_4lqe2WleQ], FiveKWatts
  [yt-9SdKexOqOo8], Nightlyy [yt-wXBAL_3rMNw].
- **Who disagrees**: none found.

### Your partner keeps feeding: stop saving the lane (new in Run 5)
- **Principle**: If your lane partner keeps dying, deals no damage or misses souls, stop trying to win the lane with them: play for yourself (wave, camps, boxes, do not die) and gank another lane if you can.
- **Reason**: fighting alongside a feeding partner gets you killed too and feeds the enemy more souls.
- **Checkable facts**: none checkable.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Nightlyy [yt-wXBAL_3rMNw].
- **Who disagrees**: none found.

## Early and ahead in lane
**How to recognise it**: you are up souls on your lane opponent (Reddit user: 500-800 up), up kills (e.g. 4-0), or
you reached an ability unlock / ultimate before them. Snapshot reading: souls per player and levels/abilities.

### Fight in the window when you have something they don't
- **Principle**: Know your hero's lane break points and track who reaches the next unlock first (second ability, an ability upgrade that keeps a defensive up almost all the time, ultimate, a fresh item). Race to it, be aggressive in the window where you have it and they don't (e.g. ult under their Guardian to win the trade), starting the trade just before the unlock lands; play very carefully if they get it first. Kill the ~1:30 wave first to get the next point first. Before your main spike, limit aggression and focus on souls; on a weak early hero the first two waves matter little. A soul lead also lets you buy a counter before the enemy can answer (Reddit user [rd-1yjaus6 c:19u0wuol9xyf5]).
- **Reason**: an unlock or item is a temporary edge; an ultimate sharply raises kill potential, so who gets it first can decide a quiet lane; at the spike the hero beats almost anyone; soul differences matter most early. Coach Fel's example duo went from even at 3:00 to +2,900 by the end of lane after reaching the ult a minute earlier.
- **Checkable facts**: second ability at 500 souls: matches (`economy_and_slots.md`); ultimate "about 4K net worth" (Metro) / 3,800 (Paz, Coach Fel): matches [inferred]: ultimate unlocks at 3,200 souls earned, plus the 600 starting souls = 3,800 (`economy_and_slots.md`, `macro.md`). Ivy's ult "with one point" gives a 300 barrier to her and her partner (Deathy): differs: our page has the 300 barrier (+0.7×SP) at T2 (`ivy.md`). Rat King's defensive +4 s duration at T1 and -8 s cooldown at T2 (Vezdav): matches (`rat-king.md`). Lane win rates 47%/49% (Coach Fel): not in our pages (statistic).
- **Who says it**: widely repeated: 6 named creators (2 after 2026-11-26, 4 state a rank) + 3 Reddit commenters (2
  threads, up to 2 from one): Eskay [yt-mOyPbucB8NI], Paz [lane-guide-paz], Coach Fel [yt-oD-pjHIWrKI,
  yt-p_vAPYoeyuA], Metro Deadlock [yt-cvj2B44dt10], Reddit user [rd-1ycdcpc c:19tlgssvq8iyt], Reddit user
  [rd-1ycdcpc c:19tlgzusq5s76], Deathy [yt-6QUckxgfuzw, yt-6d-6FmQcKvI], Vezdav [yt-10KR0H9Ef8g], Reddit user
  [rd-1yjaus6 c:19u0wuol9xyf5].
- **Who disagrees**: none found.

### Ahead: press the lead and snowball
- **Principle**: When ahead (or in a strong matchup), keep building damage and keep killing; a soul or kill lead can override a bad matchup. Delay vitality while the lane goes well. Do not leave lane to break boxes while you hold an ability lead. Stomp a hero who needs time to scale so they never matter.
- **Reason**: souls compound, so an early lead grows; leaving lane lets the rivals catch up on abilities for free; since the patch an early lead is no longer erased by one free Rift.
- **Checkable facts**: none checkable beyond the patch facts above.
- **Who says it**: widely repeated: 5 named creators (4 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1
  thread): POSHYPOP [yt-nkpDMW4bi9Y], Reddit user [rd-1ycdcpc c:19tlggtt3t5hc], Paz [yt-X5KmzW3tbYI], WhichWireDL
  [yt-7LJTu0xNcIw], HERESY [yt-Dd9EG1Zn1U8], Coach Fel [yt-oD-pjHIWrKI].
- **Who disagrees**: Chuckjoe/Joechuck [yt-cfkVK0JAH_0] (pre-patch): lane matters less, so lane-only spikes are worth less. Nightlyy [yt-wXBAL_3rMNw] and Tangerine [yt-QyTYqL7dbdI]: lane kills are a bonus; a player who dies a couple of times early still catches up, so prioritise farm and the tower (see "Build the lead from farm").

### Convert the lane lead into the Guardian, then farm
- **Principle**: Turn a lane lead into the enemy Guardian, then take your side's Sinner's Sacrifices or the enemy's tier-2 camps. If your lane opponent roams away, take their Guardian; when their ults are spent and one is low, take it and back off.
- **Reason**: structures lock in the lead, a dead Guardian frees the lane and opens their camps; a roaming laner has effectively given up the lane.
- **Checkable facts**: Sinner's Sacrifice at 8:00: matches (`macro.md`).
- **Who says it**: widely repeated: 4 named creators (2 after 2026-11-26, 1 state a rank): Coach Fel
  [yt-oD-pjHIWrKI], DuckFilms [yt-gwEul-FAWUk], Tinjus [yt-zHpRmHf_3Jo, yt-fYAnjrHmCJk], Paz [lane-guide-paz].
- **Who disagrees**: none found.

### Winning clearly: hold the wave on your side
- **Principle**: When stronger, let the wave sit near your own tower (let them kill your trooper on your side) and stand at a choke so they cannot reach the orbs; push only when you need time to regen or buy.
- **Reason**: troopers' orbs only appear near heroes and pickup ranges shrank, so collecting forces the enemy out of their Guardian's safety into space where you can chase them down.
- **Checkable facts**: orb "near" radius 42 m after the patch: matches (`macro.md`, [text] 2026-11-26).
- **Who says it**: some: 2 named creators (2 after 2026-11-26, 1 state a rank): POSHYPOP [yt-kpXw-CsLp2o],
  MikeSwift [yt--k9wju_Q_pA].
- **Who disagrees**: the "clear the wave first" authors above push by default; this is the exception they do not discuss.

## First shop trips (what to buy in lane)
**How to recognise it**: you start with 600 souls (`macro.md`); sources put the first buy right after wave one at
about 800 souls, then T1/T2 items through lane (souls in hand on the scoreboard). Facts only in `out/items.md`.

### Pick the first buys from the lane state
- **Principle**: Taking heavy damage, behind (0-3), dying a lot or facing a strong poke laner: leave the planned build order and buy sustain and cheap vitality first (Extra Regen, Restorative Shot for gun heroes, Melee Lifesteal for melee, Mystic Regeneration for spirit; Battle Vest, Enduring Speed). Otherwise (Nightlyy) usually rush the 4.8K spike in your damage type. Winning or in a strong matchup: damage first. Sell sustain later (or upgrade Melee Lifesteal to Lifestrike). Defensive T2 counters wait until you actually need them; cheap offensive T2s can be rushed.
- **Reason**: damage is pointless if you cannot kill them and staying alive in lane comes first; survivability means you leave lane less often, and staying in lane is often worth more than damage (Midlock); sustain keeps a losing lane from feeding (Nightlyy); Extra Regen works like a permanent health potion that pays for itself and sells back for half (fineokay); Restorative Shot heals a lot per second and its damage helps shove back, easier on big hitboxes (AndrewChicken); when winning, damage keeps the pressure on.
- **Checkable facts**: Melee Lifesteal upgrades into Lifestrike: matches; Extra Regen sells for 400: matches (800 at 50%, `macro.md`); Extra Regen no longer builds into Healing Booster: matches (no upgrade listed); Restorative Shot 50 HP from heroes, 20 from NPCs/orbs, 6 s cooldown: matches (`out/items.md`); 4.8K spike: matches (`economy_and_slots.md`).
- **Who says it**: widely repeated: 8 named creators (5 after 2026-11-26, 1 state a rank) + 2 Reddit commenters (1
  thread): Metro Deadlock [yt-cvj2B44dt10], POSHYPOP [yt-nkpDMW4bi9Y], WhichWireDL [yt-7LJTu0xNcIw], Reddit user
  [rd-1ycdcpc c:19tllx17e4tfm], Reddit user [rd-1ycdcpc c:19tlh8qslmubk], Midknight [itemize-video], Midlock
  [yt-jaUUre3I1DU], AndrewChicken [yt-d1csS3QTzFU], fineokay [yt-zY3FIfvOQ2g], Nightlyy [yt-m2AAaMPxBAA].
- **Who disagrees**: ftFades [yt-SntfDJYhb5Y]: in a weaker lane avoid greedy buys (he would not open Rebuttal as the weaker laner).

### Monster Rounds for wave clear and wave priority
- **Principle**: If you struggle to clear, face summons, or want the wave pushed (also vs close-range heroes like Abrams, Billy, Holliday, McGinnis, or in a 2v1), buy Monster Rounds; prefer it (and Cultist Sacrifice) over Close Quarters for wave clear.
- **Reason**: its bonus damage vs NPCs works like base damage on troopers, its NPC bullet resist lets you clear aggressively and dive, and troopers hit harder since the patch; a pushed wave lets you fight close-range heroes from range, cheaper than a defensive item. Close Quarters needs you within 15 m.
- **Checkable facts**: +25% weapon damage vs NPCs and +25% bullet resist vs NPCs: matches; Monster Rounds and Cultist Sacrifice are the only items adding weapon damage vs NPCs: matches (Trophy Collector has -15%); Close Quarters +20% within 15 m: matches (`out/items.md`); the NPC bonus also cutting tower damage and hitting summons: not in our pages.
- **Who says it**: widely repeated: 5 named creators (4 after 2026-11-26, 2 state a rank) + 1 Reddit commenter (1
  thread): Midknight [yt-3vrr5wzCAbQ], Paz [yt-X5KmzW3tbYI], POSHYPOP [yt-kpXw-CsLp2o], Metro Deadlock
  [yt-cvj2B44dt10], HERESY [yt-l5wKOegakd4], Reddit user [rd-1yg3nb7 c:19ttp8pdbx6mc].
- **Who disagrees**: Midknight argues against the old Close Quarters plus Monster Rounds pairing for clear.

### Buy a cheap item that solves the lane's specific problem
- **Principle**: Buy to solve the lane, not in a fixed order: Rusted Barrel (or Battle Vest) vs a mouse-1 gun hero or stack builder (take short, bursty trades around it); Spirit Sap vs a spirit laner; Rebuttal vs heavy melee (Calico, Viscous, Baba, Abrams, Billy, Bebop; said to be under-rated); Suppressor if you deal steady spirit damage into a gun hero; Reactive Barrier vs lane CC (said to be under-bought); Slowing Hex vs movement abilities; Juggernaut into three or four shooters (lukas). Do not buy bullet resist into a double-spirit lane (Nightlyy).
- **Reason**: each answers one problem cheaply, and an 800 or 1,600 counter can keep you alive in a rough lane or win a kill (Nightlyy): before fire-rate items a fire-rate cut is close to a flat damage cut and the short cooldown covers most trades; Spirit Sap removes spirit scaling; Reactive Barrier blocks the CC burst; Rebuttal cuts melee damage even if you parry badly and its stats are strong for the price (Midlock, pot_dl); Juggernaut pays when many enemies shoot you.
- **Checkable facts**: Rusted Barrel 800, -32% fire rate, -8% bullet resist, 5 s, 16 s cooldown, +60 HP, +0.5 sprint: matches; "about 2 uses per 30 s wave": matches [inferred] (16 s cooldown); Spirit Sap T2 1,600, -30 spirit power, -9% spirit resist: matches; Rebuttal 800, 75 bonus health, 18% melee resist: matches; Suppressor 1,600: matches; Reactive Barrier 1,600, barrier 325 (+1.8×SP), 55 s: matches; Slowing Hex silences movement items/abilities: matches (all `out/items.md`). Juggernaut's effect vs many shooters: not in our pages (card lists Fire Rate 40% for 4 s without saying whose), and it is a Vitality T4 (6,400), not a lane-price counter (`out/items.md`).
- **Who says it**: widely repeated: 8 named creators (3 after 2026-11-26, 2 state a rank): Midknight
  [yt--KOAn9KF2ls], Paz [lane-guide-paz], counter-video author [counter-video], DuckFilms [yt-f4s_56MZ2H8], pot_dl
  [yt-AV-XutD2kfE], Midlock [yt-jaUUre3I1DU], lukas [yt-MRKAc138ry8], Nightlyy [yt-wXBAL_3rMNw].
- **Who disagrees**: reddit-vs-celeste commenter [reddit-vs-celeste c:pcd3p3s]: do not spend lane souls countering an enemy who is weak in lane (Celeste); others in that thread want early Rusted Barrel, and c:pcdkwg8 rejects it because she clears with abilities.

### Flat-value items are best in lane
- **Principle**: Early, value flat bonuses (Extra Spirit, Mystic Burst, Headshot Booster, Restorative Shot, Melee Lifesteal, Extra Health, Grit) and small items; their value fades as the game goes on. fineokay: Extra Health is the cheap stand-in for the 4.8K vitality spike while your souls go to damage.
- **Reason**: flat damage and flat heals are a large share of low early HP pools (Restorative Shot's 50 HP is a big slice of a lane HP bar; 210 health survives one or two more abilities or melees); weapon damage % does not multiply a flat bonus, so it falls off as your gun grows; small items give lane presence and frequent mini-spikes.
- **Checkable facts**: Restorative Shot 50 HP on hero hit: matches; Headshot Booster +45, 9 s: matches; Extra Health 210 health for 800, upgrades into Fortitude: matches (`out/items.md`); hero HP "about 500-600" in lane: differs: our pages have level-1 base HP 630-830 (`heroes/README.md`); lane ends at "about 6,000-8,000 souls": not in our pages.
- **Who says it**: widely repeated: 5 named creators (3 after 2026-11-26, 0 state a rank): POSHYPOP
  [yt-kpXw-CsLp2o, yt-nkpDMW4bi9Y], WhichWireDL [yt-7LJTu0xNcIw], Midknight [itemize-video], Hitscan
  [yt-UDgvtNz5TdU], fineokay [yt-zY3FIfvOQ2g].
- **Who disagrees**: pot_dl [yt-AV-XutD2kfE] on Mystic Burst: check the threshold first (see "Check a proc item's threshold").

### Buy as soon as you can afford it
- **Principle**: Spend souls as soon as you have them: the first item right after wave one when your wave pushes in and it is safe; a T1 or T2 a minute before your lane opponent is a real advantage.
- **Reason**: early items give their benefit for longer the earlier you buy them, and flat stats are strongest while HP pools are small.
- **Checkable facts**: about 800 souls after wave one: matches [inferred] (600 starting + a shared wave ≈ 216, `macro.md`).
- **Who says it**: widely repeated: 4 named creators (1 after 2026-11-26, 2 state a rank): Metro Deadlock
  [yt-cvj2B44dt10], Tangerine [yt-zjnLopdtpdg], Midknight [itemize-video], Coach Fel [yt-oD-pjHIWrKI].
- **Who disagrees**: none found.

### Extra Regen is not the best sustain buy
- **Principle**: Prefer Healing Rite (HERESY) or Battle Vest as a second item (fatc_dl) over Extra Regen.
- **Reason**: Healing Rite keeps healing while you take camps or Sinner's Sacrifices and gives sprint to reach healing pickups; Extra Regen (said HERESY) stops in combat; Battle Vest gives nearly the same regen plus bullet resist, and most early damage is bullets, plus damage and fire rate above 65% HP.
- **Checkable facts**: Healing Rite broken only by damage from enemy players or objectives (so camps don't break it): matches; Sinner's hits back for 80 + 1% max HP: matches (`macro.md`); Battle Vest "only 800 more" (1,600 vs 800): matches; Battle Vest +22% weapon damage, +7% fire rate above 65% HP, 18% bullet resist: matches; Extra Regen "stops ticking in combat with camps": differs: its 2.5 Health Regen is not out-of-combat only, just the +1.5 out-of-combat part (`out/items.md`); healing bats and jungle strongboxes "added" recently: not in our pages.
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank): HERESY [yt-Dd9EG1Zn1U8], fatc_dl
  [yt-vN2POqkv0fk].
- **Who disagrees**: Deadlock Bible editorial team [bible-laning]: early regen, Extra Regen or Healing Rite, makes trades cheaper; POSHYPOP [yt-nkpDMW4bi9Y]: Extra Regen to out-sustain a low-regen lane. Midlock [yt-jaUUre3I1DU]: Extra Regen is a good early buy, mocked unfairly; its out-of-combat part lets you heal while roaming crates near 3:00 instead of going back. fineokay [yt-zY3FIfvOQ2g]: buy it in any lane you struggle in, it pays for itself and sells for half. AndrewChicken [yt-d1csS3QTzFU]: it keeps you healthy through a poke lane.

### Early bullet defence before spirit defence
- **Principle**: Take cheap bullet sustain early (Weapon Shielding over Spirit Shielding and Reactive Barrier; Battle Vest), and replace it later if the enemy is not gun-heavy.
- **Reason**: bullet damage dominates early because players take time to build spirit; Weapon Shielding has the shortest cooldown and scales with level but falls off late.
- **Checkable facts**: cooldowns Weapon Shielding 35 s, Spirit Shielding 45 s (15% spirit resist), Reactive Barrier 55 s: matches; Weapon Shielding barrier +5/boon: matches; Battle Vest 18% bullet resist: matches (`out/items.md`).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank): SpookiShow [yt-Mb5HddaRRxU],
  fatc_dl [yt-vN2POqkv0fk].
- **Who disagrees**: AShires [ashires-macro] (no reason given): Spirit Shielding is a very good early survivability item. pot_dl [yt-AV-XutD2kfE]: upgrade Grit into Spirit Shielding in most lanes (about 70%), since almost every laner has spirit damage that triggers it; bullet-side only against gun-only laners (see "Grit early").

### Grit early, then the shield that matches the lane's damage (new in Run 5)
- **Principle**: Buy Grit as an early lane item if you will fight a lot, play melee (parry risk) or have a low early HP pool, and pair it with any self-sustain. Upgrade it by the burst you face: Spirit Shielding against spirit burst (Pocket, Calico, Lash), Weapon Shielding against gun divers (Haze, Wraith, Vindicta, Billy), when the goal is to survive lane and farm. pot_dl adds Debuff Reducer early against DoT laners if planning Unstoppable or Spellbreaker.
- **Reason**: an instant barrier on a short cooldown surprises opponents in trades and means they cannot trade with you for a few seconds; the upgraded shields pop when you take a burst of that damage type, which keeps you alive through dives. fineokay also claims nothing in the shop currently counters shields.
- **Checkable facts**: Grit 800, barrier 200 for 4 s, 60 s cooldown: matches; upgrades into Guardian Ward, Spirit Shielding, Reactive Barrier, Weapon Shielding: matches; Spirit Shielding triggers at 225 spirit damage in 3.5 s, Weapon Shielding at 250 weapon damage in 4 s: matches "a burst in a short time"; Debuff Reducer upgrades into Spellbreaker and Unstoppable: matches (all `out/items.md`). "No counter item for shields": not in our pages.
- **Who says it**: some: 2 named creators (0 after 2026-11-26, 1 state a rank): fineokay [yt-zY3FIfvOQ2g], pot_dl
  [yt-AV-XutD2kfE].
- **Who disagrees**: "Early bullet defence before spirit defence" (SpookiShow, fatc_dl): Weapon Shielding first by default.

### Cultist Sacrifice: have it for the 8:00 tier-3 camps (new in Run 5)
- **Principle**: If your build uses Cultist Sacrifice, have it by about 8:00 and use it off cooldown, ideally on tier-3 monsters.
- **Reason**: tier-3 camps spawn at 8:00 and give the most souls per creep, so the item's bonus souls are worth most there.
- **Checkable facts**: tier-3 camps at 8:00: matches; "~200 souls" per tier-3 creep: matches [inferred] (189 base +1.5%/min ≈ 212 at 8:00, `macro.md`); Cultist Sacrifice consumes an NPC for 170% bonus souls, 270 s cooldown: matches (`out/items.md`).
- **Who says it**: some: 2 named creators (2 after 2026-11-26, 0 state a rank): FiveKWatts [yt-9SdKexOqOo8],
  Awiimot [yt-lgHen5ZtxOk].
- **Who disagrees**: none found.

### Choose early gun items by what your gun does
- **Principle**: High fire-rate guns want per-bullet proc items (Tesla Bullets); Headshot Booster is an early buy; Close Quarters only for heroes who fight inside 15 m. The cheapest tier barely differs, so don't overthink it.
- **Reason**: more bullets give more procs; % damage does not multiply a flat bonus; a range-limited bonus is wasted on long-range heroes. All seven cheapest weapon items land within about 1.5 win-rate points.
- **Checkable facts**: Haze ~9.5 shots/s at ~5 damage: matches (9.52, 5.26, `haze.md`); Vindicta ~4/s at ~12: matches (4.33, 12.33, `vindicta.md`); Tesla 15% proc: matches; Headshot Booster +45, 9 s: matches; Close Quarters +20% within 15 m: matches (`out/items.md`); win-rate spread: not in our pages (statistic).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Hitscan [yt-UDgvtNz5TdU].
- **Who disagrees**: none found.

### Bullet velocity (High-Velocity Rounds, then Opening Rounds) to confirm and deny orbs
- **Principle**: High-Velocity Rounds as a near-universal lane buy, and a must on a hero with slow bullets (e.g. Paige), later Opening Rounds; Opening Rounds early is good on almost every hero (purplebunz).
- **Reason**: faster bullets make it easier to land shots and secure your souls and deny theirs; without velocity a slow gun throws away the early lane.
- **Checkable facts**: +45% bullet velocity: matches; Opening Rounds upgrades from High-Velocity Rounds, 60% velocity, +7 spirit power: matches (`out/items.md`).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1 thread):
  Reddit user [rd-1y674tb c:19t8imprzksw5], JBWestside [yt-1b4gSpJqEzI], purplebunz [yt-ww1W4N6_tsU].
- **Who disagrees**: none found.

### Fighting early: Fury Trance over Fortitude
- **Principle**: If you plan to fight early rather than power farm, Fury Trance suits heroes who land all abilities then shoot (Rat King), and beats Fortitude.
- **Reason**: its self-silence does not matter while your abilities are on cooldown.
- **Checkable facts**: Fury Trance self-silence: not in our pages (no silence on its card; Vitality T3, 3,200, `out/items.md`).
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): Reddit user [rd-1yhc3om
  c:19twfbwwwi0de].
- **Who disagrees**: none found.

### Don't rush lifesteal in lane (new in Run 5)
- **Principle**: Do not rush Bullet Lifesteal or Spirit Lifesteal early; buy survivability first, take lifesteal later and plan to upgrade it (Vampiric Burst, Fury Trance, Infuser, Spiritual Overflow) rather than holding the T2.
- **Reason**: lifesteal scales with the damage you deal, so it is weak while your damage is low.
- **Checkable facts**: Bullet Lifesteal 15% lifesteal, 90 health, 10% weapon damage, upgrades into Leech, Fury Trance, Vampiric Burst: matches; Spirit Lifesteal upgrades into Leech, Infuser, Spiritual Overflow: matches (both Vitality T2, 1,600, `out/items.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): fineokay [yt-zY3FIfvOQ2g].
- **Who disagrees**: none found.

### Check a proc item's threshold before buying it (new in Run 5)
- **Principle**: Before buying a proc item with a damage threshold, check that your abilities can trigger it at your current level; skip stat-less items on a hero that wants long trades.
- **Reason**: Mystic Burst only fires on abilities dealing more than 80 damage, which some heroes' level-1 abilities do not; Mystic Burst and Mystic Expansion give no base stats, which matters in extended trades and against enemies who dash out of the AoE.
- **Checkable facts**: Mystic Burst procs on abilities dealing more than 80 damage: matches; Mystic Burst and Mystic Expansion have no innate stats on their cards (only their passive effect): matches (`out/items.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): pot_dl [yt-AV-XutD2kfE].
- **Who disagrees**: pot_dl argues against a popular Mystic Burst / Mystic Expansion lane build; "Flat-value items are best in lane" lists Mystic Burst as a good early flat bonus.

### Mystic Regeneration: keep dealing damage between waves (new in Run 5)
- **Principle**: With Mystic Regeneration (? captions "mystic regen") in lane, keep damaging the enemy between waves to keep the regen going.
- **Reason**: damaging enemies triggers the regen.
- **Checkable facts**: differs: the source shoots the laners and the Guardian; our page says it triggers on Spirit Damage to enemy Heroes only (4 HP/s for 7 s, stacks per hero), so gunfire or Guardian hits would not trigger it (`out/items.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): POSHYPOP [yt-kthi1t_pR28].
- **Who disagrees**: none found.

### Golden Goose Egg is a tempo gamble (new in Run 5)
- **Principle**: Golden Goose Egg is a tempo item: most players pop it around 10 minutes; some hold it to about 30 minutes for the biggest payout.
- **Reason**: it lowers your damage the whole time it builds souls (and golden-statue reward gain), so holding it longer is a gamble.
- **Checkable facts**: damage penalty -12%, 80 souls per minute while alive: matches; statue-reward gain: not in our pages (enhanced line "Bonus Buffs Per Gold -50", meaning unknown); pop times: not in our pages (`out/items.md`).
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): Reddit user [rd-1y4yo29
  c:19t789xk43r0j] (pre-patch).
- **Who disagrees**: none found.
