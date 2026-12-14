# Situations: Souls lead, fed enemies, banked souls and full slots (part 1: behind and even)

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
Part 2 (ahead, one enemy fed, unspent souls, full slots, item timing): [economy_ahead_items.md](economy_ahead_items.md).

Reading the scoreboard for this page: compare your team's total souls with the enemy's, each player's souls with
the enemy team's average, unspent souls in hand, the number of filled item slots, and the clock. Many sources
predate the 2026-11-26 patch, which changed the comeback rules.
The trailing team's Rift resistances were removed on 2026-11-30 (`ontology/mechanics/macro.md`): reasoning that
rests on them is marked "stale since 2026-11-30" and not counted.

## Behind in souls
**How to recognise it**: your team's total souls are more than about 2-3k below the enemy's (sources put the start
of the comeback bonus at 2k [yt-YpjZEX3cLDU] or 3k [yt-Dd9EG1Zn1U8, rd-1ydlxmt]); our pages give full comeback
scaling at a 20% team deficit (`ontology/mechanics/macro.md`). One source reads a 2k lane lead as 10-15% [yt--k9wju_Q_pA].

### Don't panic: the comeback system closes moderate gaps
- **Principle**: a deficit of a few thousand souls is not a lost game; keep farming NPC souls (waves, camps,
  Sinner's, objectives) and stay alive, and the gap shrinks unless the enemy actively uses its lead. Worry only if
  one enemy keeps snowballing (then play your own lane safer so you don't feed a second one); nobody should tilt.
- **Reason**: the trailing team gets bonus souls from NPC sources and objectives (not from crates, denies or hero
  orbs), secures unsecured souls faster, and its two poorest players get extra trickle souls; bonus souls earned by
  a player richer than the enemy average are mostly passed to poorer teammates. One fed enemy can be shut down;
  several are the real problem. Far behind late, the boosted income closes the item gap until you can win one fight,
  and the rich enemy's long respawns turn that fight into the game [rd-1ygjfcv].
- **Checkable facts**: bonus "up to +25%" [yt-Dd9EG1Zn1U8]: differs: our page has an NPC multiplier cap of 1.285
  and tick gold x1.3 (`macro.md`); "+30% at 20% behind" [yt-YpjZEX3cLDU]: matches (`macro.md`); "up to 28.5% extra
  PvE souls at 20%" [rd-1ydlxmt]: matches (1.285, `macro.md`); bonus starts after the first 2k / 3k: not in our
  pages; trailing team secures up to 75% faster: matches (`macro.md`, 0.75 at 20%); "secures up to 50% faster"
  [yt-l5wKOegakd4, yt-YpjZEX3cLDU]: differs (75% in `macro.md`); two poorest players get 2.5% / 1.5% of team income
  from 8:00: matches (`macro.md`); redirect "up to 80% at 20% above average": matches (`macro.md`); "keep 30%, 70%
  to the two poorest": differs (redirect fraction 0.8 in `macro.md`); comeback rate by deficit at 20 min (under 5%
  behind 43.5%, 5-10% 30.5%, 10-15% 19.5%, 15-25% 9%, over 25% 1.2%; pre rift change) [rd-1ygjfcv]: not in our
  pages; late death timers "about 2 minutes" [rd-1ygjfcv]: differs: cap 90 s (`macro.md`).
- **Who says it**: widely repeated: 7 named creators (3 after 2026-11-26, 0 state a rank) + 4 Reddit commenters (1
  thread): HERESY [yt-Dd9EG1Zn1U8], Chuckjoe/Joechuck [yt-cfkVK0JAH_0], GlutenSnake [yt-YpjZEX3cLDU], Metro
  Deadlock [yt-sY0iicBlgcs], Deadlock Aura 2bStron9er [yt-7zxDcfTBLOI], Midlock [yt-jaUUre3I1DU] (also: play for
  your late-game draft, no tilt), Sensu [yt-if_CTS0gfOA] (bare: came back from 0-6), deadlock-tracker article via
  Reddit user [rd-1ygjfcv c:19tun8lj5gkgx] (statistic, no mechanical reason), Reddit user [rd-1ygjfcv
  c:19tum907erxk4] (comeback rate steady since the rift change), Reddit user [rd-1ygjfcv c:19tuqycf8g78j], Reddit
  user [rd-1ygjfcv c:19tuo75xz5wv7] (bare: small lane deficits are fixed with box runs; the real problem is a lane
  feeding one enemy).
- **Who disagrees**: BasimZB [yt-ZuDZghmBX54]: the trailing-team resistance is gone, leads snowball and games end
  around 26-30 min; Reddit user [rd-1yazqwb]: souls are levels and currency, so a lead is hard to undo;
  HERESY himself [yt-l5wKOegakd4] says the 2026-11-26 patch cut comeback souls and leads now hold better;
  Reddit user [rd-1ygjfcv c:19tun8lj5gkgx]: comeback odds per gap held after the change, but gaps are now wider.

### Behind: buy damage, not defence
- **Principle**: when behind, lean your next buys toward offence, even if a defensive counter looks tempting.
- **Reason**: behind, your boons don't give you enough base damage; a defensive build means you can never kill
  anyone, while damage lets you trade lives, win fights and farm faster. You can't buy enough bulk to outpace a
  richer enemy's damage, and kills pay you more when behind [rd-1y6tja5]. (Ecoest also cites the trailing team's
  Rift resistances: stale since 2026-11-30; his other reason, that damage is what flips fights, still holds, so he
  is still counted.)
- **Checkable facts**: boons add per-level damage and health: matches (`macro.md`, Levels); kills on richer enemies
  pay a bonus: in our pages only as convars with an unknown formula (`macro.md`), so not in our pages.
- **Who says it**: widely repeated: 4 named creators (3 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1
  thread): Midknight [yt-3vrr5wzCAbQ], pot_dl [yt-J_4lqe2WleQ], Reddit user [rd-1y6tja5 c:19t9qwmnsljz5], Ecoest
  [yt-QIy7P1Y4jOI], Dreamer [yt-yEIh0cOCwYI] (holding much of a far-behind team's souls, switch from utility to
  damage).
- **Who disagrees**: GuyWitaMustache [counter-guywita]: behind, buy items that disable, not raw damage or
  defence (next principle); WhichWireDL [yt-7LJTu0xNcIw]: a behind damage dealer should shift to utility, and
  buy cheap vitality if dying a lot in lane; POSHYPOP [yt-nkpDMW4bi9Y]: a behind lane (0-3) takes the sustain
  build; SpookiShow [yt-Mb5HddaRRxU]: when losing, move Siphon Bullets (tankiness) earlier; Chuckjoe/Joechuck
  [yt-cfkVK0JAH_0]: 20k down at your base, buy a push-stopper (Vortex Web), not damage; Nightlyy [yt-m2AAaMPxBAA]:
  hard losing lane, take one or two sustain items before rushing the 4.8k damage spike, so you stop feeding.

### Far behind: buy control that stops a fight or a push
- **Principle**: when far behind, buy items that disable the threat (Disarming Hex, Cursed Relic, Focus Lens) or
  stop a push (Vortex Web near your base), or utility such as longer silences and anti-heal, rather than more
  stats. Ability-duration items lengthen item CC too.
- **Reason**: behind, shaving a strong enemy only takes him from "a lot" to "a decent amount"; stopping him is what
  saves the fight. A behind damage dealer can't carry, but control still wins fights.
- **Checkable facts**: Focus Lens 4.5 s, Disarming Hex 4.25 s, Cursed Relic 3.25 s: all match
  (`out/items.md`); Superior Duration +28% to abilities and items:
  matches (`out/items.md`); Doorman door cooldown 35-36 s: differs: base 45 s (`ontology/heroes/the-doorman.md`).
- **Who says it**: some: 3 named creators (1 after 2026-11-26, 1 state a rank): GuyWitaMustache [counter-guywita],
  WhichWireDL [yt-7LJTu0xNcIw], Chuckjoe/Joechuck [yt-cfkVK0JAH_0].
- **Who disagrees**: the "buy damage" sources above (Midknight, pot_dl, Reddit user, Ecoest, Dreamer).

### Behind mid game: stop forcing fights, farm safely, move as a group
- **Principle**: stop taking optional fights; fix waves and farm (camps, Sinner's, Urn), move with the team or hide
  until enemies show on the minimap, take quick picks on enemies who come too deep, and show up for the fight that
  matters. If you are not confident the team wins a fight, be the "lane janitor": clear piled-up waves across lanes
  for a few minutes. A tank who is behind power-jungles and comes back an item or two stronger.
- **Reason**: forcing fights from behind repeats the throw cycle; kill souls are split among participants so fights
  pay poorly, while waves are the biggest soul source and comeback souls reward staying alive. Dying to 2-4 enemies
  at once gives each of them less, so the gap stays small. Comeback souls from creeps sit in your unsecured bag, so
  a death while behind hands them over [rd-1ydlxmt] (**reason check: not in our pages**: only neutral camp
  souls arrive unsecured, trooper souls are paid as orbs, `macro.md`; camp souls, boosted when behind, do drop
  on death); shoved waves also keep enemies from leaving to help [rd-1yarj6g].
- **Checkable facts**: kill bounty shrinks per participant (team total 125% solo down to 50% for six): matches
  (`macro.md`); a lost Shrine makes enemy super troopers tankier and worth x0.85: matches (`macro.md`); "a 10k
  swing in about 2 minutes": not in our pages; a solo wave about 500 souls [rd-1ydtqyo]: matches (480 at 10:00,
  560 at 20:00, `macro.md`); comeback creep souls arrive unsecured: not in our pages (only neutral souls are listed
  as unsecured, `macro.md`).
- **Who says it**: widely repeated: 7 named creators (3 after 2026-11-26, 2 state a rank) + 9 Reddit commenters (7
  threads, up to 3 from one): AVG [yt-wQCYfKbIkW4], SpookiShow [yt-Mb5HddaRRxU], Metro Deadlock [yt-sY0iicBlgcs],
  Reddit user [rd-1ybro39], Reddit user [rd-1y6tja5], Dreamer [yt-yEIh0cOCwYI], Paz [yt-2nnVJR_gCqM], Reddit user
  [rd-1yc1mxr], dew [dew-macro], Tangerine [yt-QyTYqL7dbdI] (20k behind: catch up through camps, Sinner's, Urn),
  Reddit user [rd-1ydlxmt c:19tvr0pnobczo], Reddit user [rd-1yh3qiz c:19tvxu1nk8ptv] (tank), Reddit user
  [rd-1ydtqyo c:19torbexglrno] (lane janitor), Reddit user [rd-1yarj6g c:19tinuuaq04o0], Reddit user [rd-1yarj6g
  c:19tlckl2h1bj9], Reddit user [rd-1yarj6g c:19ti617uuiw80] (no general rule; behind, farm for the next fight or
  trade it for objective damage).
- **Who disagrees**: DuckFilms [yt-YUPVyxAro2Q]: from about 19-20 min a messy fight that trades your deaths for
  the enemy carry's long timer can be worth it; Reddit user [rd-1yarj6g c:19ti5xnlvga04]: stay if your team needs
  you and the fight is worth more than the objective you'd lose.

### Losing lane: concede the Guardian, never die for it, catch every wave
- **Principle**: in a lost lane stop forcing trades; stay back, deny and last-hit every wave, run boxes and camps
  only between waves, and let the Guardian go rather than die defending it. Don't lose all three Guardians without
  taking one back. One option: one laner runs a bigger box route while the other holds and denies the wave by the
  tower; take healing pickups rather than trading HP to win space back.
- **Reason**: a death hands over kill bounty and your farm, which is worth more than a Guardian (**reason
  check: this part does not hold**: a solo kill pays the enemy team about 690 at 7:00 and 810 at 9:00, about
  860-990 with first blood, against 1,375 for the Guardian, `macro.md`; the lane income you lose while dead is
  lost to you, not paid to them); missed waves are
  what push you further behind, and a lane that only loses its tower ends about even. Solo waves are richer than
  shared ones; a held wave near your Guardian protects you from dives. With the Guardian down it is safer to farm,
  and enemies rarely push the Walker that early [yt-jaUUre3I1DU]; enemies running box routes forget waves you then
  take [yt-NNbrCxDiS4o]. Only trade your life for a Guardian if it costs them about two kills [yt-d1csS3QTzFU].
- **Checkable facts**: Guardian 1,375 souls, 40% to nearby heroes, 60% to all six: matches (`macro.md`); denying a
  wave costs the enemy "about 400" (speaker unsure): differs: a fully denied wave costs the laner 2 x B, about
  220-260 at 5-15 min (`macro.md`); solo lane share 1.0 vs 0.54 each for two: matches (`macro.md`).
- **Who says it**: widely repeated: 14 named creators (10 after 2026-11-26, 5 state a rank) + 5 Reddit commenters
  (3 threads): Dreamer [yt-yEIh0cOCwYI], Reddit user [rd-1y61u5z], Paz [lane-guide-paz, yt-2nnVJR_gCqM], dew
  [dew-macro], MikeSwift [yt--k9wju_Q_pA], BasimZB [yt-ZuDZghmBX54], Arcus (coach, Gamin4Hope video)
  [yt-WX-j7kwZtEk], Reddit user [rd-1ycdcpc], Reddit user, Reddit user, Reddit user [rd-1yfyaja], IAmBerryBad
  [yt-lkK2pqSEEhk], Metro Deadlock [yt-cvj2B44dt10], Deadlock Bible [bible-waves], Midlock [yt-jaUUre3I1DU], Shotty
  [yt-NNbrCxDiS4o], AndrewChicken [yt-d1csS3QTzFU], Deathy [yt-6d-6FmQcKvI] (stall with boxes and healing pickups),
  Coach Fel [yt-ymOBiB-SpvY] (weak lane: survival ability first, stay alive).
- **Who disagrees**: none found on not dying; see the next principle on whether to stay in the lane.

### Lane lost: don't share a dead lane, go make something elsewhere
- **Principle**: after a lost lane (or a lost Guardian), leave your lanemate to solo farm and go gank another lane,
  play ahead of the wave for a pick, or solo farm the jungle; if a gank gives nothing, leave quickly.
- **Reason**: three players splitting one lane's farm starves everyone; a faster-clearing enemy wins the wave war,
  so passive clearing keeps you behind; a pick is the realistic way back. Goal: be back in the game by 10:00.
- **Checkable facts**: none.
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 1 state a rank): Eskay [yt-mOyPbucB8NI], Arcus
  (coach) [yt-WX-j7kwZtEk], fineokay [yt-rFwmwQkhpl8].
- **Who disagrees**: none found (compatible with "never die for the Guardian").

### No spike coming: make yourself useful to whoever is ahead
- **Principle**: if you have fed deaths and your hero has no big spike left, stop split pushing; rotate to your
  team's fights and become a useful piece, or pivot to buffs, heals and shields that amplify a fed teammate.
- **Reason**: one more mistake loses the game; leveraging the teammate who is now the carry is worth more than your
  own damage, and a strong buff can stand in for a carry's damage or lifesteal items.
- **Checkable facts**: maxed Tether nearly matches Vampiric Burst's lifesteal: not in our pages.
- **Who says it**: some: 2 named creators (0 after 2026-11-26, 1 state a rank): AVG [yt-wQCYfKbIkW4], Dreamer
  [yt-QpUUlNRkZMM].
- **Who disagrees**: Dreamer [yt-yEIh0cOCwYI] in another game: if you hold a large share of a far-behind team's
  souls, switch to damage and carry. Only split push alone if your hero truly scales (AVG: Wraith yes, Shiv no).

### Your death price follows your own net worth, not your team's (new in Run 5)
- **Principle**: a poor player's death costs less, so trading it for a Walker after a won Rift can be acceptable;
  a player richer than the enemy average pays the longer respawn even while his team is losing.
- **Reason**: the extra respawn time compares your net worth with the enemy team's average, not team totals.
- **Checkable facts**: +6 to +22 s, ramping from 0 to 20% richer than the enemy average, from 10:00: matches
  (`macro.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1
  thread): FiveKWatts [yt-9SdKexOqOo8] (judged the trade not worth it in his game, but possibly fine because he was
  poor), Reddit user [rd-1ydlxmt c:19u0nc3wlubgi].
- **Who disagrees**: none found.

### Behind: take the Soul Urn
- **Principle**: when behind, be at the Urn on spawn (don't burn a combat ult just before), clear enemies from the
  drop-off, pick it up and deliver it fast.
- **Reason**: the Urn has its own trailing-team bonus on top of the global one, plus speed and resists for the
  runner; bonuses are checked at pickup and delivery, and it decays if carried too long. Enemies who deny the orbs
  get the boosted value, widening the gap, and a behind team's lanes are usually pushed in, so the Urn is hard to
  reach [yt-nMzPyGWUtIc].
- **Checkable facts**: spawns 10:00 then every 5:00: matches (`macro.md`); trailing bonus at 15% behind for the
  first Urn, 10% for later ones: matches (`macro.md`, ratio 0.85 / 0.9); decays from 45 s after pickup, empty 45 s
  later: matches (`macro.md`); runner resists and speed scale with the deficit: matches (`macro.md`, [text]); "+143%
  at 40% behind", "+5 m/s and 35% resists", "2,600 instead of 1,200 at 11:00": not in our pages; carrier +2 move
  speed, +1 stamina, 10% dash, 25% stamina regen, 100% slow resist, denied orbs about 262 instead of 100
  [yt-nMzPyGWUtIc]: not in our pages.
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 0 state a rank): HERESY [yt-Dd9EG1Zn1U8],
  GlutenSnake [yt-YpjZEX3cLDU], Remmy- [yt-nMzPyGWUtIc].
- **Who disagrees**: none found.

### Behind: contest your comeback Rift (contested)
- **Principle**: when behind, still fight the Rift (even at a 40-45% fight chance) if you arrive with HP, wave
  priority and team-fight ults; if teammates don't rotate, back off rather than fight alone.
- **Reason**: the trailing team's Rift pays far more (bonus souls, extra Rift troopers, faster capture), so the
  expected value is high and giving it free raises the enemy's win chance. Pre-patch sources add resistances:
  stale since 2026-11-30 (the trailing team no longer gets them).
- **Checkable facts**: Rift troopers up to 14 when trailing: matches (`macro.md`); capture 6 s favoured / 18 s
  unfavoured: matches (`macro.md`); full bonus "at 15% behind" [yt-YpjZEX3cLDU]: differs: 20% (`macro.md`); trailing
  resistances up to 40% [yt-YpjZEX3cLDU, yt-QIy7P1Y4jOI, yt-sY0iicBlgcs], 16% shown in game [yt-jaUUre3I1DU]:
  differs: trailing resist removed 2026-11-30 (`macro.md`); first Rift base "always 1,482", trailing team got 3,602
  [yt-Dd9EG1Zn1U8]: the 1,482 matches our current reading, 1,260 + 222 per minute after 12:00 (1,482 at 13:00,
  `macro.md`; the time origin is inferred); the trailing team's 3,602: not in our pages (trailing bonus formula
  unknown).
- **Who says it**: widely repeated: 4 named creators (1 after 2026-11-30, 1 state a rank) + 1 Reddit commenter (1
  thread) (+4 stale since 2026-11-30): HERESY [yt-Dd9EG1Zn1U8], IAmBerryBad [yt-lkK2pqSEEhk], GlutenSnake
  [yt-YpjZEX3cLDU] (also capture, troopers, souls), Ecoest [yt-QIy7P1Y4jOI] (also souls and capture), Reddit user
  [rd-1yao0cg] (comebacks now hinge on Rift fights); stale since 2026-11-30 (reason was the trailing resistances
  only): Metro Deadlock [yt-sY0iicBlgcs], Piggy [yt-Wc1Se8e2gzU], Tangerine [yt-QyTYqL7dbdI] (winning teams give up
  rifts they cannot fight), Midlock [yt-jaUUre3I1DU] (the resist bonus scales with the deficit).
- **Who disagrees**: Paz [yt-2nnVJR_gCqM]: significantly behind, split push the opposite Walker instead; DuckFilms
  [yt-gwEul-FAWUk]: the trailing team no longer gets resistances, so expect the richer team to take it and clear
  the Rift wave or flip a Walker; POSHYPOP [yt-kpXw-CsLp2o]: a behind team nearly always loses a contested 6v6
  Rift, play for Walkers and comeback souls. All three are post-patch.

### Save team-fight tools for the objective fight
- **Principle**: before a Rift or objective fight, have your team-fight ultimate maxed and big team actives
  (Healing Nova, Heroic Aura) ready; don't spend them in the jungle just before.
- **Reason**: these tools can win a fight despite a moderate soul deficit; a strong team damage-reduction ult
  cancels the trailing side's edge, so team soul totals are not the whole picture (stale since 2026-11-30: that
  edge was the trailing team's Rift resistances).
- **Checkable facts**: Healing Nova and Heroic Aura are "3k" actives: matches, both 3,200 (`out/items.md`); Rat King
  ult max 35% team damage reduction (pre-patch): differs: 15% base +10% at T3 = 25% (`ontology/heroes/rat-king.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank) (+1 stale since 2026-11-30):
  HERESY [yt-Dd9EG1Zn1U8]; stale: Piggy [yt-Wc1Se8e2gzU] (his reason was cancelling the trailing Rift resistances).
- **Who disagrees**: none found.

### Enemy holds the Rejuvenator: defend at your base and don't die (new in Run 5)
- **Principle**: when the enemy has taken Mid Boss and holds the Rejuvenator and you are far behind (example about
  20k), stop fighting in the open; fight near your base, heal at the fountain and re-engage, save Shrines and the
  Patron while conceding base Guardians. While their Rejuvenator is up, the only goal is not dying.
- **Reason**: at your base going back to full HP is quick (like having your own Rejuvenator), while a death in the
  open gives them the opening to push your base.
- **Checkable facts**: Rejuvenator credits revive a dead ally in place, up to 3, team buff 180 s: matches as context
  (`macro.md`); "20k behind": game-state example.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): Tangerine [yt-QyTYqL7dbdI].
- **Who disagrees**: none found (see the next principle for a behind team taking Mid Boss itself).

### Far behind: a desperation Mid Boss in the pit can turn it (new in Run 5)
- **Principle**: even far behind, a Mid Boss fight can win the game, especially if your team has AoE or lockdown
  ults or the enemy carry has no Unstoppable; take the fight in the pit.
- **Reason**: the pit is a small enclosed space, so a coin-flip fight goes better there than in the open, where
  enemies can walk out of lockdown; the Rejuvenator then gives whoever holds it a strong push window.
- **Checkable facts**: Rejuvenator gives revive credits and a team buff: matches (`macro.md`); won from 60-70k down
  after a pit wipe: anecdote, not checkable.
- **Who says it**: Reddit only: no named creator + 3 Reddit commenters (2 threads, up to 2 from one): Reddit user
  [rd-1xz1s7e c:19ssw8p18nwhu] (claims it works "even in higher ranks"), Reddit user [rd-1xz1s7e c:19sszbrcrcugw],
  Reddit user [rd-1yifj8s c:19tyx651q6i8w].
- **Who disagrees**: none found.

## Roughly even
**How to recognise it**: team soul totals within about 2k of each other (below the comeback threshold the sources
give, see "Behind"). No source gives a separate threshold for "even".

### Even souls are not an even game: compare who scales
- **Principle**: with net worths level, check which side's carries scale better into the late game; the weaker
  scaling side should press now, the stronger one can stretch the game. A team on an early-game comp that is
  stomping should close the game before the enemy scalers catch up.
- **Reason**: some heroes farm much faster (one short-cooldown ability clears a camp) and gain more per soul late;
  tempo drafts (Yamato, Apollo) can play on the enemy side, scaling drafts (Venator, Seven, Wraith, Warden) should
  play safe. Early-impact heroes fall off while scalers grow.
- **Checkable facts**: example carries at 27k / 26k / 25k / 25k: game-state example, not checkable.
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1 thread):
  Chuckjoe/Joechuck [yt-cfkVK0JAH_0], Paz [yt-2nnVJR_gCqM], Reddit user [rd-1ygjfcv c:19tuqtp8tlf35] (ahead with
  Venator against Haze and Warden).
- **Who disagrees**: none found.

### Read the souls column, not the kills column
- **Principle**: a kill lead is not a souls lead; judge your lane and your team by souls and item timings.
  Expect a team that farmed while you fought to win the first objective. In lane, put boxes, farm and the enemy
  tower ahead of kills unless an enemy is genuinely feeding.
- **Reason**: kills don't equal souls; the farming side can be richer with half the kills (28 vs 15 kills and still
  behind, won the first Rift); forcing kills from a bad position widens the gap. Lane kills are worth little because
  a player who dies a couple of times early can still catch up [yt-wXBAL_3rMNw]; it is an objective game, and enemies
  who chase kills instead of denying, boxing or guarding camps signal an easy game [rd-1yjaus6].
- **Checkable facts**: none beyond the example.
- **Who says it**: some: 3 named creators (3 after 2026-11-26, 2 state a rank) + 3 Reddit commenters (1 thread):
  Sensu [yt-zxJyhMbDtmE], MikeSwift [yt--k9wju_Q_pA], Nightlyy [yt-wXBAL_3rMNw] (may change if bounties go up),
  Reddit user [rd-1yjaus6 c:19u0wg3oxtgg3], Reddit user [rd-1yjaus6 c:19u0w0z7zc328], Reddit user [rd-1yjaus6
  c:19u0w1r4d9abk].
- **Who disagrees**: Sensu mocks the "snowball tempo meta" label; Reddit user [rd-1yazqwb] and BasimZB
  argue early leads now decide games (see "Ahead" in part 2).

### Even: take your own farm, steal only when safe, punish an absent laner
- **Principle**: when even after lane, secure your own side's farm (default 2-2-2) and steal only when it is safe;
  in an even lane, clear, take short box routes, and if the enemy leaves after each wave, push and chip their
  Guardian. In a stalemate from 3:00, or when your partner is not under pressure, one player takes the whole wave
  while the other runs boxes or nearby camps.
- **Reason**: stealing is not always worth the risk; a held Guardian keeps your lane shop up and gives vision;
  giving the enemy free farm without punishment loses the lane slowly. Two solo incomes (one on the wave, one on
  boxes or camps) beat two players sharing the wave.
- **Checkable facts**: crates at 3:00: matches (breakables first spawn 180 s, `macro.md`); camp respawn "about
  1:30": matches the Weak camp's 85 s (`macro.md`); solo share 1.0 vs 0.54 each for two: matches (`macro.md`); a box
  run worth about 100-300 souls: not in our pages.
- **Who says it**: widely repeated: 4 named creators (3 after 2026-11-26, 1 state a rank): Paz [yt-2nnVJR_gCqM],
  Metro Deadlock [yt-cvj2B44dt10], Awiimot [yt-lgHen5ZtxOk], Rgpenguin [yt-UcfJFweSrWo].
- **Who disagrees**: none found.

### Even on a squishy hero into AoE ultimates: fight reserved
- **Principle**: when even (or behind) on a squishy hero against a comp full of AoE ults, stay back or high, poke,
  wait for the enemy to commit and avoid narrow corridors; only run in when clearly ahead.
- **Reason**: squishy heroes get one-shot diving at even souls; AoE-ult comps want you grouped in tight spaces.
- **Checkable facts**: "about 3k HP" squishy hero: not in our pages (hero and build not named).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): pot_dl [yt-J_4lqe2WleQ].
- **Who disagrees**: none found.

### Bridge buff: use it to force a real lead (new in Run 5)
- **Principle**: in a close lane, treat a bridge buff as a temporary lead and use it to force a real one: steal
  their camps, hit their boxes, chip the Guardian.
- **Reason**: a buffed hero in a tight lane is pressure the enemy has to answer.
- **Checkable facts**: bridge buffs every five minutes: matches (first 5:00, then every 300 s, buff lasts 160 s,
  `macro.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): Daniway [yt-o6LRaHE_ZUI].
- **Who disagrees**: none found.

### Contested lane: buy the bruiser item for your damage type (new in Run 5)
- **Principle**: in a back-and-forth lane where they fight back, buy Battle Vest on gun heroes and Enchanter's
  Emblem on spirit heroes (or into a lane with heavy spirit burst); if you are stomping and they can't fight back,
  skip it and be greedier.
- **Reason**: resist plus damage keeps you tanky yet threatening when trades go both ways; against a lane that
  can't fight back the resist is wasted.
- **Checkable facts**: Battle Vest 18% bullet resist, out-of-combat regen, weapon damage and fire rate above 65%
  health: matches (`out/items.md`); Enchanter's Emblem spirit resist, 15 spirit power, 5% cooldown reduction above
  65%: matches (`out/items.md`); "recently buffed": not in our pages.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): fineokay [yt-zY3FIfvOQ2g].
- **Who disagrees**: none found.
