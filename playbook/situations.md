# Situations: what strong players do in a given game state, and why

This is the **opinion layer**, organised by game states that a single scoreboard snapshot can show (souls per
player and team, K/D/A, items, hero picks, clock, ult indicators). Each entry reads: "in state S, players who make
videos or post on Reddit say do X, because Y". Y is checked against our fact pages (`ontology/mechanics/*.md`,
`ontology/heroes/*.md`, `out/items.md`). These are **evidence to weigh, not instructions**. When the mechanics point
one way and the consensus points the other, that is worth showing, not hiding.

Built 2026-12-12 from 89 Run 4 sources (63 videos from 49 channels, 26 Reddit threads; mostly published after the
2026-11-26 patch) plus the entries already in `macro.md`, `itemization.md` and `counter_buying.md` (30 earlier
sources). Tags: `[yt-<id>]`, `[rd-<postid>]` and older tags, all defined in [sources.md](sources.md). Method and
counts: `logs/2026-12-12_situations.md`.

**Counting.** "Authors" means independent authors. One channel or one Reddit username counts once, however many
videos or comments it has. A comment that repeats a named video is counted under that video's author. Grades:
**widely repeated** = 4 or more authors, **some** = 2-3, **single source** = 1. "Post-patch" = authors with a
supporting source dated on or after 2026-11-26. Rank claims are unverified ("claims Eternus").

## The group pages

| page | states covered | principles (wide / some / single) |
|---|---|---|
| [situations/economy.md](situations/economy.md) | behind in souls; even; ahead (including when you are the fed one); one fed enemy; unspent souls; full slots; item timing (spike close, just bought, first T3/T4) | 26 / 15 / 5 |
| [situations/enemy_comp.md](situations/enemy_comp.md) | enemy leans gun / spirit / mixed; damage over time; heavy healing; heavy CC; you keep dying to one hero or damage type; tanky; mobile and fliers; stealth; big ultimates; enemy holds cleanses or Cheat Death; summoners; late scalers and split pushers | 37 / 18 / 13 |
| [situations/early_game.md](situations/early_game.md) | lane clock (0-10 min); end of lane; early and even / behind / ahead; lane partner away; first shop trips | 25 / 11 / 10 |
| [situations/mid_late_and_role.md](situations/mid_late_and_role.md) | mid game (about 10-25 min); late game (25+); you are the carry, a tempo hero, a support, a tank; team composition | 8 / 18 / 30 |
| [situations/map_ahead_behind.md](situations/map_ahead_behind.md) | **map advice that depends on the lead**: ahead after lane / mid / 20+ min; rift up; Rejuvenator held; even; a teammate dead; behind after lane / mid / late | 20 / 16 / 9 |
| [situations/map_objectives.md](situations/map_objectives.md) | map in any state: objective soon; rift; urn and buffs; Mid Boss; ults up or down; won or lost a fight; alone in a side lane; enemies missing; lanes shoved; waves and farming; late game | 34 / 17 / 7 |
| [situations/any_state.md](situations/any_state.md) | true in every state: buying philosophy, counter-buying in general, how stats stack, selling, fights and spikes, farming, team play | 11 / 20 / 36 |

Totals across pages: 386 principles (161 widely repeated, 115 some, 110 single source). Some ideas appear on two
pages from different angles (for example "farm the enemy's side first" is on economy, map_ahead_behind and
map_objectives), so the table below merges those and counts the union of authors.

## 1. The most repeated ideas

Cross-page merges are marked (m). For those, the author count is the union of the pages' author lists, and the
post-patch count is the number of those authors who have any post-patch source in our set (an upper bound).

| # | state | principle | authors (post-patch) | one-line reason | disagreement |
|---|---|---|---|---|---|
| 1 | early, losing lane or left alone in a 2v1 | Concede the Guardian rather than die for it, and keep catching waves (m) | 26 (23) | a death gives the enemy more than the Guardian does; waves you miss widen the gap | the in-thread question is where to stand (under the Guardian or back from it). Note that 11 of the authors are commenters in one Reddit thread. [economy](situations/economy.md), [early](situations/early_game.md) |
| 2 | any, after lane | Farm the enemy's side (their camps and boxes) before your own (m) | 22 (16) | taking their souls is a double swing, and your own camps stay up for later | Eskay: when your spike is close, farm safely first. [economy](situations/economy.md), [map_ahead_behind](situations/map_ahead_behind.md), [map_objectives](situations/map_objectives.md) |
| 3 | any | Shove (clear) your wave before you trade, leave, rotate or group for an objective (m) | 22 (18) | troopers hit hard early; a shoved wave buys time and forces an enemy to answer it | exception: POSHYPOP and MikeSwift hold the wave on their side when they are clearly winning. [early](situations/early_game.md), [map_objectives](situations/map_objectives.md) |
| 4 | enemy has heavy healing or lifesteal | Everyone buys some anti-heal, chosen by how they deal damage (Healbane for spirit, Toxic Bullets or Crippling Headshot for gun) | 22 (13) | each anti-heal is applied by one damage type, so your build decides which one stays on the target | the stacking question is open: Paz says it applies once per target, fatc_dl says Healbane now stacks. [enemy_comp](situations/enemy_comp.md) |
| 5 | you or the enemy just spiked, or an ult came up | Fight in the window right after a spike (item, 4.8K step, ult); farm while you are down (m) | 19 (14) | relative power peaks just after a spike and fades as others reach theirs | Deadlock Bible, Reddit user: the soul lead, not spikes, predicts fights. [economy](situations/economy.md), [map_objectives](situations/map_objectives.md), [any_state](situations/any_state.md) |
| 6 | you are the carry or scaler | Split the map: the soul-hungry hero takes the solo side lane, and the others leave those waves to it (m) | 16 (12) | solo waves pay more, and souls are worth most on the hero who scales | none. [map_objectives](situations/map_objectives.md), [mid_late](situations/mid_late_and_role.md) |
| 7 | about 20 min on, ahead or even | Turn a pick or a won fight into Mid Boss (m) | 16 (10) | respawns are about 38 s at 20:00; the Rejuvenator ends games | Shyerow: since the patch one pick is often not enough. [map_ahead_behind](situations/map_ahead_behind.md), [map_objectives](situations/map_objectives.md) |
| 8 | one enemy is fed / you keep dying to one hero | Counter what is actually killing you, weighted by who is fed; one item is usually enough (m) | 15 (12) | the fed player decides fights, and slots are limited | Reddit user: no single item beats a 2-3 item lead; DuckFilms: avoid single-target counters unless cheap. [enemy_comp](situations/enemy_comp.md), [economy](situations/economy.md) |
| 9 | you just won a fight | Convert it into an objective at once (Walker, Shrine, Mid Boss, enemy jungle); don't chase (m) | 14 (10) | nobody contests while dead; farming after a win drags the game out | whether to shop first (Bible: yes; pot_dl, Rgpenguin: no). [map_ahead_behind](situations/map_ahead_behind.md), [map_objectives](situations/map_objectives.md) |
| 10 | enemy leans gun | Cut their shooting: fire-rate cuts and disarms (Rusted Barrel into Disarming Hex, Suppressor, Juggernaut) | 14 (6) | fewer bullets means less damage and slower build-up of stacking effects | Paz: Juggernaut against one hero is a luxury. [enemy_comp](situations/enemy_comp.md) |
| 11 | any | Never let a wave die unattended; troopers are the income (m) | 13 (11) | troopers are the largest reliable source of souls | Reddit user: kill bounties outgrow waves after about 10 min. [map_objectives](situations/map_objectives.md) |
| 12 | team behind, mid game | Stop forcing fights; farm NPC souls safely and move as a group (m) | 13 (8) | NPC souls carry the comeback bonus; forced fights repeat the throw | DuckFilms: late, trading deaths for their carry's long respawn can pay. [economy](situations/economy.md), [map_ahead_behind](situations/map_ahead_behind.md) |
| 13 | ults up or down on either side | Count ults; fight when you have more or their key ult is down; respect an ult that is up (m) | 13 (9) | a team without its ults loses even when richer | dew: one huge ult can outweigh a count. [map_objectives](situations/map_objectives.md), [enemy_comp](situations/enemy_comp.md) |
| 14 | holding unspent souls or a soul bag | Spend before you fight, dive or invade; carrying a big bag or the Urn, skip optional fights (m) | 13 (6) | unspent souls are missing power, and a bag drops on death | AShires: if the fight is happening now, join it. [economy](situations/economy.md), [map_objectives](situations/map_objectives.md) |
| 15 | before about 20-30 min | Farm rather than chase far-away fights | 11 (7) | kill souls are split many ways, early respawns are short, and you arrive late | Reddit user, Reddit user, Rgpenguin: kills and fights pay more. [map_objectives](situations/map_objectives.md) |
| 16 | alone in a side lane while the team fights far away | Push your Walker instead of walking over | 10 (9) | it pulls enemies off the fight, or gives a free Walker and a slot | Cac2510_: leave the lone lane, because they will send two or three. [map_objectives](situations/map_objectives.md) |
| 17 | tempted to counter-buy | Keep counter items to about 0-2; a counter is a trade (m) | 10 (8) | each counter delays your own spike and weakens you against everyone else | counter-video author: everyone carries at least one survival item (compatible as a floor). [any_state](situations/any_state.md), [economy](situations/economy.md) |
| 18 | enemy very mobile | Slowing Hex is the default anti-mobility buy | 10 (5) | it locks out the movement that keeps them alive | one commenter: Slowing Bullets instead (no reason). [enemy_comp](situations/enemy_comp.md) |
| 19 | enemies missing from the map | Waves pushing toward you show where the enemy is; don't walk up to them alone | 9 (8) | enemies stand near waves they clear or play off | none. [map_objectives](situations/map_objectives.md) |
| 20 | you are far ahead | Your death is expensive: don't chase, stay grouped | 9 (5) | the richest player has the longest respawn, and his death opens the map | Reddit user: press for a fast win. [economy](situations/economy.md) |
| 21 | enemy leans spirit | Stack spirit resist into a spirit comp | 9 (4) | resist is worth far more when nearly all incoming damage is spirit | Tangerine: only against four or five spirit nukers; HERESY: Spirit Resilience in almost every build. [enemy_comp](situations/enemy_comp.md) |
| 22 | any shop visit | Use a proven build as a menu: adapt it in the match and know why each item is there (m) | 9 (5) | threats are only known in the match; a copied build is predictable | nuance from AVG (counted as an author): follow a trusted build roughly left to right and deviate only for counters. [any_state](situations/any_state.md) |
| 23 | you are the carry, before your spike | Farm to the item spike, then show up and fight | 8 (5) | high risk and low value before the spike, strongest right after | Reddit user: fight from about 10 min. [mid_late](situations/mid_late_and_role.md) |
| 24 | a teammate is dead or you are outnumbered | Don't fight a man down; regroup at full numbers (m) | 8 (6) | 5v6 loses even with a lead, and staggered deaths snowball | none. [map_ahead_behind](situations/map_ahead_behind.md), [map_objectives](situations/map_objectives.md) |
| 25 | heavy CC or debuffs | Dispel Magic is a broad pick in most games | 8 (4) | it purges every non-ultimate debuff, including item debuffs, slows and silences | AVG: hold off until a lockdown threat actually reaches you. [enemy_comp](situations/enemy_comp.md) |

## 2. Where strong players split

1. **The Unstable Rift when behind or ahead.** Side A (HERESY, GlutenSnake, Ecoest, IAmBerryBad, Tangerine for the
   second rift, Reddit user): the behind team should fight its rift, because the trailing rift pays far more souls
   and troopers. Side B (Paz, DuckFilms, POSHYPOP, Eskay, Tangerine for the first rift; all post-patch): a behind team
   loses the 6v6, so trade the rift for a Walker. A second split covers the ahead team: contest (HERESY, POSHYPOP,
   Tangerine, Eskay, Paz) or skip (IAmBerryBad, Rgpenguin, Deadlock Aura 2bStron9er, Dreamer). **Most of the "skip"
   and "behind gets resists" reasoning rests on the rift resistances that `ontology/mechanics/macro.md` says were
   removed on 2026-11-30.** At least six sources still describe them. This is the biggest stale-reasoning trap on
   the page.
2. **Farm or fight in the mid game.** The majority (11 authors on map_objectives, 8 for carries) say to farm until
   about 20 min or until your spike, because kill souls split and early respawns are short. The minority
   (Reddit user, Reddit user, Reddit user, Rgpenguin) say kill bounties (200 + 50/min, as stated)
   outgrow other income after about 10 min. Reddit user concedes that the current meta favours activity.
3. **What to buy given the lead.** Behind: buy damage (Midknight, pot_dl, Reddit user, Ecoest, Dreamer: boons
   don't supply damage when behind, and defence kills nobody), or buy control that stops a threat or a push
   (GuyWitaMustache, WhichWireDL, Chuckjoe/Joechuck). Ahead: lean defensive (Midknight, DuckFilms, Ecoest, Tinjus,
   AShires: a rich death feeds comeback souls and a long respawn), or keep buying damage to snowball (POSHYPOP,
   WhichWireDL, SpookiShow, BasimZB, Dreamer). The "damage when ahead" side mostly talks about lane, the
   "defensive" side about mid game, so part of this is a timing difference.
4. **Fed enemy: hunt him or avoid him?** Hunt as a team and cash in his long respawn and bounty (HERESY,
   DuckFilms, GlutenSnake, Tangerine, Paz, Renon). Or don't take fair fights against a much richer enemy and play
   for farm and objectives (zt0L, Dreamer, Reddit user, Reddit user). The two fit together if "hunt" means a team pick and
   "avoid" means 1v1s.
5. **Do comeback mechanics still close gaps?** Pre-patch voices (Chuckjoe/Joechuck, GlutenSnake, Metro Deadlock,
   Deadlock Aura 2bStron9er, and HERESY's earlier video) say don't panic, the gap closes. Post-patch voices (BasimZB,
   Reddit user, HERESY [yt-l5wKOegakd4], DuckFilms, POSHYPOP) say the 2026-11-26 patch cut comeback, so leads
   and lane results now stick. The date explains most of this split.
6. **How much to counter-buy, and against whom.** Most say keep counters to about 0-2 and prefer catch-all
   counters (rows 17 and 22 above). Against that: Eskay (in a repeated side-lane duel, buy what wins that duel),
   GuyWitaMustache (buy several defensive items if needed), and Paz, Reddit user and Tangerine (many problems are
   solved by play and macro, not items).
7. **Lone side laner while the team fights.** Push the Walker (10 authors), or leave the lane because the enemy
   reads the same map and sends two or three (Cac2510_). "Count who can reach you" (4 authors) bridges the two.
8. **What predicts a fight: spikes and ults, or the soul lead?** AVG, dew, Deathy and ftFades say spikes and ults.
   The Deadlock Bible and Reddit user say the soul and item gap.
9. **Anti-CC item.** Indomitable over Unstoppable against CC you can't react to (Reddit user, AShires,
   counter-video author), against HERESY: Indomitable is ill-advised on channel-ult heroes. Knockdown: a useful
   counter for fliers (DuckFilms, Xhitoman and others) or over-bought and spike-delaying (Reddit user,
   HERESY).
10. **Spending the Rejuvenator.** Take their map first and push base in the last 1-1.5 min of the buff (7
    authors), or push structures together at once and take a Shrine within about 2 min (BasimZB, Sensu, Coach Fel).

## 3. Concepts

- **Souls / net worth**: the currency and the level. Boons (levels) come from souls earned, spent or not.
- **Behind / ahead**: team or player souls compared with the enemy's. Comeback starts at about 2-3k behind by
  source claims; our pages give full comeback scaling at a 20% team deficit.
- **Comeback souls / trailing bonus**: extra NPC and objective souls, faster securing and a pity trickle for the
  team behind.
- **Respawn penalty**: extra death time for a player richer than the enemy average, from 10:00. It is why sources
  call a fed player's death "expensive".
- **Power spike / "your turn" / tempo window**: the moment an item, ability point, ult or the 4.8K investment step
  makes you briefly stronger than your opponent.
- **4.8K investment spike**: the bonus step at 4,800 souls spent in one item category, the biggest per-category jump.
- **Tempo item vs scaling item**: tempo items are strong at once and fall off (sold later); scaling items keep paying.
- **Flat vs multiplier stat**: a flat stat adds to the base; a multiplier (cooldown, duration, % amp) only multiplies
  what you already have, so flat comes first.
- **Build as a menu**: a saved build is a list to pick from, not an order (also our own build-adherence data).
- **Catch-all counter**: an item that answers a weakness several enemies share. **Hard vs soft denial**: stopping a
  threat for a window (cleanse, immunity, disable) vs weakening it (resist, anti-heal, fire-rate cut).
- **Shred vs amp**: shred lowers the target's resist for the whole team; an amp raises only the owner's damage.
- **Stat check**: an enemy who wins by raw damage, beaten by enough health and resist.
- **Wave priority / shove / crash / freeze**: your troopers winning the lane, pushing them into the enemy structure,
  or holding them on your side.
- **Secure / deny**: shooting a dying trooper's soul orb; the denier takes all of it.
- **Bounce**: after your shoved wave dies at their tower, their next wave walks back toward you.
- **Box run**: leaving lane to break crates and statues (from 3:00). **Solo laner + box runner**: a duo-lane split.
- **Carry / scaler, tempo / active hero, value player, anchor, lane janitor**: role words. The carry farms a solo side
  lane; tempo heroes earn through kills and fall off; value players hover, box and set up; an anchor holds a lane; a
  lane janitor keeps catching side waves while the team groups.
- **2-2-2 / deathball**: two players around each lane, vs all six moving together.
- **Debt (AVG)**: the impact you owe the team once you have a lead or a spike, to be repaid before farming selfishly.
- **Soul bag / unsecured souls**: neutral souls not yet secured, dropped on death.
- **Split push / ratting**: pushing an empty lane's structures to pull defenders away.
- **Backdoor protection**: structures take much less damage when no enemy troopers are near, so push with a wave.
- **Comeback rift / Urn**: objectives that pay the trailing team extra.
- **Rejuvenator**: the Mid Boss reward: revive credits plus a 180 s team buff (our page).
- **Lull**: no timed objective is up. **Turtling**: the behind team sitting in base.

## How the coach should use this

Read the snapshot, find the matching states (often several at once: behind + mid game + enemy leans spirit + one fed
enemy), and treat the principles there as hypotheses with a reason attached. The reason is the part to check against
the numbers in the snapshot and the fact pages. A principle backed by many authors but resting on a stale fact (the
rift resistances) should lose to the mechanics.

## Bare recommendations (advice given with no reason)

One line each, grouped by page. These are kept for completeness. Several also count as authors toward reasoned
principles above.

*Economy and slots*
- If you expect to lose lane, Golden Goose Egg is a reasonable buy (Reddit user [rd-1ycdcpc]); buy it early if you
  plan to farm (Danscara [farm-danscara]).
- When hopelessly behind, sell into wave-clear and speed items and keep catching waves, hoping they throw
  (Reddit user [rd-1y6tja5]).
- Counter-buy before it's too late (commenter c:19ttnkqrm10lh [rd-1yg2vzp]).

*Enemy comp*
- Metal Skin and bullet resist when gun damage focuses you (Sensu [yt-zxJyhMbDtmE]).
- Spirit Resilience (and tell the team), plus Spellbreaker, into a near all-spirit team (AShires [yt-tqdUnJ0W9s4]);
  Spirit Resilience is the go-to into spirit (counter-video author; reddit-counter-thread c:phe21y6).
- Lean gun if your own team is spirit-heavy (Deathy [yt-6QUckxgfuzw]).
- Tankbuster into a tanky team (pot_dl [yt-_vn3iy98W3Q]).
- Plated Armor as the first T4 on a frontliner into gun (Prez [yt-TS8dnbUZlV8]).
- Suppressor against several sustained-fire gun heroes (Dreamer [yt-QpUUlNRkZMM]) and against M1 carries (AShires
  [ashires-counters]).
- Full anti-gun itemisation against three gun heroes (Chuckjoe/Joechuck [yt-GdJj4eTx-4I]).
- An early-banked Spellbreaker against spirit nukers (Reddit user [rd-1y76i38]).
- Knockdown most games for ganks on mobile heroes (Reddit user [rd-1yemlsy]).
- One cheap Healbane can turn the next fight (Reddit user [rd-1yemlsy]).
- Slowing Bullets over Slowing Hex (c:phfm14a), or the reverse (c:phfvlaa) [reddit-counter-thread].
- One Juggernaut on the team against Ricochet users (AShires [ashires-counters]).
- Crippling Headshot for most gun heroes into healers, Spirit Burn on spirit heroes into healers (rd-1yg2vzp
  commenters).
- When ahead, buy Dispel or Counterspell early to pre-empt the enemy's Knockdown (Reddit user [rd-1y76i38]).
- Push side waves, find a pick, commit when the key enemy ult is down (connorDMG [yt-RBHxNcSuyew]).

*Early game*
- Spirit Shielding is a very good early survivability item (AShires [ashires-macro]).

*Mid and late game, role*
- A carry under 1,000 souls/min is doing it wrong; strong players reach 1,500-2,000 (Metro Deadlock
  [yt-sY0iicBlgcs]).
- Group up after the first enemy Walker falls; two Walkers down is the classic spike (Deadlock Bible
  [bible-objectives]).
- Vitality 4.8K by about 18 min (Midknight [itemize-video]; two reddit-start-building commenters). Our eternus-25
  data: 248 of 300 players had it by 18 min.
- Stick to top builds for about 100 hours; play Street Brawl or bots first; read item text while queueing; search
  for "annotated" builds (reddit-start-building commenters).
- Rescue Beam on supports; supports and roamers hold the auras and anti-heal (GuyWitaMustache [counter-guywita]).

*Map*
- In teamfights: initiators start and soak, carries deal damage from safety, assassins look for picks, supports
  peel (Deadlock Bible [bible-teamfights]).
- Call pivotal objectives for your team even when unsure (AVG [yt-wQCYfKbIkW4]).
- In the current fighting meta the best farm comes from fighting; keep one player on lane duty
  (Reddit user [rd-1ybvb01]).

*Any state*
- If dying repeatedly mid-build, insert one defensive item; if winning big, skip greens for damage; adjust rather
  than switch builds (POSHYPOP [yt-nkpDMW4bi9Y]).
- Don't overthink items; map play matters more (Tangerine [yt-zjnLopdtpdg]).
- Don't buy Escalating Exposure (Dreamer [yt-yEIh0cOCwYI]).
- At low rank, play a scaling hero and out-farm the lobby; review your own VODs (Danscara [farm-danscara]).
- Re-check top builds after patches (reddit-start-building commenter c:oxqpkjo).
- Know Slowing Bullets, Weighted Shots and Arctic Blast as utility counters (AShires [ashires-counters]).

## Disagrees with the game files

What a source states vs what our pages say (build 6913 plus the patch notes in `macro.md`). Grouped and
de-duplicated across pages.

*Comeback system and objectives* (`ontology/mechanics/macro.md`)
- **Trailing team gets rift resistances** (about 30%, up to 40%, or 10% + 1%/min): IAmBerryBad, Rgpenguin, Deadlock
  Aura 2bStron9er, Dreamer, GlutenSnake, Ecoest, Metro Deadlock, Piggy; also HERESY's and the Bible's "comeback
  resist". Our page: removed 2026-11-30.
- Rift capture 18 s normally (GlutenSnake). Ours: 12 s base, 6 s favoured, 18 s unfavoured. Full bonus at 15% behind
  (GlutenSnake). Ours: 20%.
- First rift base "always 1,482" (HERESY); rift "about 3k" (Midknight). Ours: 1,260 + 222/min. Note that 1,482 =
  1,260 + 222, which suggests the 222 term is per rift event, not per minute. **Worth fixing in `macro.md`.**
- Second rift at 15-18 min (Paz). Ours: about 18-20.
- Comeback bonus "up to +25%" (HERESY) or "+30% after 2k" (GlutenSnake). Ours: NPC multiplier cap 1.285, tick gold
  x1.3, formula partly unknown.
- Trailing team secures souls "up to 50% faster" (HERESY, GlutenSnake). Ours: 75%.
- Rich player keeps 30%, 70% goes to the two poorest (GlutenSnake). Ours: redirect fraction 0.8.
- Respawn penalty from 15% richer, full at 30% (GlutenSnake). Ours: 0-20% richer.
- Kill shares: "108/100/80/66%" (pot_dl), "100% split by two" (fatc_dl), "six on one is about a 1v1 kill"
  (Reddit user), "under half with six" (AndrewChicken). Ours: team totals 125/115/85/70%, 50% with six.
- A kill worth 12.3 crates at 3 min (Reddit user). Ours gives about 14.6.
- Solo Walker "about 3k" (Reddit user). Ours: 1,837.5 to the solo taker; 3,675 total.
- A crashing wave "1,100+" (Reddit user). Ours: one wave about 440-640. Denying a wave costs "about 400" (Dreamer).
  Ours: about 220-260.
- Sinner's Sacrifice "about 300 souls" (dew). Ours: 155 + 1.5%/min. Hits for 80 (Paz). Ours: 80 + 1% max HP.
- Mid Boss HP went up (Shyerow). Ours: reduced to 12,500 + 250/min on 2026-11-26. Its HP growth is "230/min"
  (DuckFilms). Ours: 250. Its roar at 25% (Paz). Ours: 30%.
- Rejuvenator lasts 2 min (Tangerine) or 4 min (Coach Fel), or gives faster respawns and stronger troopers (Bible).
  Ours: 3 revive credits and a 180 s buff.
- Unsecured soul rate "0.5% + 1.6" (Bible). Ours: 0.401% + 1.28 (+0.08/min).
- Waves at 1:30 / 2:30 / 4:30 (Dreamer, Paz, Tangerine). Ours: spawn at 0:16, then every 30 s (lane meeting time is
  not in our pages).
- Early respawn "about 15 s" (Nik Krajnc). Ours: 8 s until 5:00.
- Teleporters during lane (Paz). Ours: they open at 8:00.
- Two laners sharing a wave earn less in total (HERESY). Ours: 108% shared vs 100% solo.
- The base-Guardian zipline equals Zipline Boost (a Reddit reply). Ours: +140% vs +80%.

*Economy* (`economy_and_slots.md`)
- "2.8k souls = 3 ability points" (POSHYPOP). Ours: 4 points by 2,600.
- A limit of four active items (WhichWireDL). Ours: the cap appears removed (open question).
- Unspent souls are "zero power" (zt0L). Ours: boons count souls earned, spent or not.

*Items* (`out/items.md`, `healing_and_antiheal.md`, `channels_and_interrupts.md`, `removal_and_immunity.md`)
- Dispel Magic costs 1,600 (Paz). Ours: 3,200, Vitality T3.
- Inhibitor -35% damage (HERESY). Ours: -30%. It applies from one shot (Reddit). Ours: build-up 0.77 per shot.
- Plated Armor "stops all" of Venator's damage (AShires). Ours: 30% deflect chance.
- Tankbuster deals % max health (Midknight, Paz). Ours: 7.5% of current health.
- Spirit Burn as a %-health item (Xhitoman). Ours: flat DPS plus -70% healing.
- Silence interrupts channels (Xhitoman). Ours: Silence Wave does not.
- Decay "works only on DoTs" (Reddit). Ours: Decay is itself a DoT cutting all healing by 55%.
- Dispel still heals when it removes nothing (AShires). Ours: it heals only if something was removed.
- Indomitable answers Cursed Relic (Reddit user). Ours: Curse is not in Indomitable's cleanse list.
- Reactive Barrier is the only barrier that scales with spirit power (Paz). Ours: Indomitable's does too.
- Small number slips: Bullet Resilience 30% (35%), Spellbreaker threshold 180 (175), Witchmail 18% (22%), Spirit
  Sap every 18 s (22 s), Suppressor 5 s (4.5 s).
- Headshot Booster "45%", Stalker "17% DPS" (Midknight). Ours: flat 45 damage and flat 17 DPS. Grit "about 20%" of
  800 HP. Ours: 200 barrier = 25%.
- Juggernaut adds health (Reddit user). Ours: none listed. Fortitude gives only HP and healing (pot_dl). Ours:
  also +1.5 m/s.
- Extra Regen "stops in combat" (HERESY). Ours: only the out-of-combat part stops.

*Heroes* (`ontology/heroes/*.md`)
- Rat King ult 35% damage reduction (Piggy, pre-patch). Ours: 25% at T3. Lash Flog 9 s (Deathy). Ours: 26 s, 10 s
  after T2.
- Violet ability 1 at 8 s (Eskay). Ours: 22 s, 2 charges. Violet ult 6.8 s (pot_dl). Ours: 6 s.
- Graves summon about 15 s and 2 creeps (Reddit user). Ours: 4 charges, 13 s apart.
- Venator: 23 s after a missed shotgun (Paz). Ours: Gutshot 20 s.
- Seven, Calico cooldowns (MikeSwift); Doorman door 35-36 s (Chuckjoe/Joechuck); Ivy ult about 50 s (Dreamer): all
  shorter than our base values. Upgrades may explain them.
- Abrams has no built-in CC immunity (HERESY). Ours: his ult at T3 gives 5 s Unstoppable.
- Lane hero HP "about 500-600" (POSHYPOP). Ours: level-1 base HP 630-830.
