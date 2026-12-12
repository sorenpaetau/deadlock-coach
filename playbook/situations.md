# Situations: what strong players do in a given game state, and why

## For a live prompt

The short version for a coach during a game (the full pages are too long to load). One line each: state | idea |
reason | independent authors (one-thread Reddit share where it dominates). Opinion, not fact: check the reason against
the snapshot and the fact pages before using it. Counts are page counts; "≈" is a cross-page union.

1. **Any, a wave is crashing** | catch or shove it before anything else | trooper souls vanish, camps wait, and a
   shoved wave ties an enemy down | 20 (6 from one thread); shove-before-you-leave ≈26 across pages.
2. **Lane, even** | clear the wave before you trade; never fight inside their wave | early troopers hit hard and decide
   the trade | 14.
3. **Lane lost or alone in a 2v1** | concede the Guardian, never die for it, keep catching waves | a death gives more
   than the Guardian does, and missed waves widen the gap | 19 (≈30 across pages).
4. **After lane, waves handled** | farm the enemy's side (camps, boxes, Sinner's) before your own | a double swing, and
   your camps wait for later | 15 (≈26 across pages).
5. **Holding unspent souls or a big bag** | spend before any fight, dive or rift; with a bag or the Urn skip optional
   fights | unspent souls add no power, and unsecured souls drop for the enemy on death | 12-13 (≈24 across pages).
6. **You are far ahead or the richest player** | your death is the most expensive on the map: no chasing, no walking
   into missing enemies | longer respawn for the richest player hands them objectives and comeback souls | 17 (5 from
   one thread).
7. **Team behind, mid game** | stop forcing fights; farm waves and NPC souls, move as a group | waves are the largest
   income, comeback souls are lost on death | 16 (≈23 across pages).
8. **Rift up, your team behind (since 2026-11-30)** | don't take an even 6v6 there; trade it for a Walker or a pick
   across the map | the trailing team's rift resistances were removed, so the richer team wins the fight | 20 (7 from
   one thread; 19 post-patch).
9. **About 20 min on, after a pick or won fight** | go straight to Mid Boss or another objective; don't chase or farm |
   respawns are long enough (about 38 s at 20:00) and the Rejuvenator converts the lead | 17 (≈21 across pages).
10. **Spikes and ults** | fight right after your spike or when their key ult is down; farm while you are down or theirs
    is up | relative power peaks just after a spike; a fight swings on ult availability | 15 + 12 (≈23 / ≈21).
11. **Enemy heals or lifesteals** | everyone buys some anti-heal, chosen by how they deal damage | each anti-heal is
    applied by one damage type | 25 (7 from one thread).
12. **Counter-buying** | counter what is actually killing you, weighted by who is fed; one item, 0-2 counters in all |
    the fed player decides fights, and each counter delays your own spike | 15 (≈22 across pages).
13. **Holding the Rejuvenator** | fix waves and take their map first; take one Shrine and leave before credits and ults
    run out | overstaying in their base is the classic throw | 13 + 13.
14. **Late game (25+ min)** | group, farm near the team, never die alone | respawn is about 70 s at 30:00 and longer
    for the richest | 9.

## About this page

This is the **opinion layer**, organised by game states that a single scoreboard snapshot can show (souls per
player and team, K/D/A, items, hero picks, clock, ult indicators). Each entry reads: "in state S, players who make
videos or post on Reddit say do X, because Y". Y is checked against our fact pages (`ontology/mechanics/*.md`,
`ontology/heroes/*.md`, `out/items.md`). These are **evidence to weigh, not instructions**. When the mechanics point
one way and the consensus points the other, that is worth showing, not hiding.

Built 2026-12-12 from 89 Run 4 sources plus the entries already in `macro.md`, `itemization.md` and
`counter_buying.md` (30 earlier sources), then extended the same day with 70 Run 5 sources (45 videos, 25 Reddit
threads; 66 had usable content). Tags: `[yt-<id>]`, `[rd-<postid>]` and older tags, all defined in
[sources.md](sources.md) (Run 5 in section 1e). Method and counts: `logs/2026-12-12_situations.md` and
`logs/2026-12-12_situations_run5.md`.

**Counting.** "Authors" means independent authors. One channel or one Reddit username counts once, however many
videos or comments it has. A comment that repeats a named video is counted under that video's author. Grades:
**widely repeated** = 4 or more authors, **some** = 2-3, **single source** = 1. "Post-patch" = authors with a
supporting source dated on or after 2026-11-26. Rank claims are unverified ("claims Eternus"). Where two or more
authors are commenters in one Reddit thread, the count reads "N authors (M from one thread)". Authors whose reason
depends on the removed rift resistances are marked **stale since 2026-11-30** and are not counted.

## The group pages

| page | states covered | principles (wide / some / single) |
|---|---|---|
| [situations/economy_behind_even.md](situations/economy_behind_even.md) | behind in souls; roughly even | 7 / 7 / 5 |
| [situations/economy_ahead_items.md](situations/economy_ahead_items.md) | ahead (including when you are the fed one); one fed enemy; unspent souls; full slots; item timing (spike close, just bought, first T3/T4) | 23 / 6 / 8 |
| [situations/enemy_comp.md](situations/enemy_comp.md) | enemy leans gun / spirit / mixed; damage over time; heavy healing; heavy CC; you keep dying to one hero or damage type; tanky; mobile and fliers; fragile with no escape; stealth; big ultimates; cleanses or Cheat Death; summoners; late scalers and split pushers | 42 / 17 / 19 |
| [situations/early_game.md](situations/early_game.md) | lane clock (0-10 min); end of lane; early and even / behind / ahead; lane partner away; first shop trips | 32 / 15 / 15 |
| [situations/mid_late_clock.md](situations/mid_late_clock.md) | mid game (about 10-25 min); late game (25+) | 9 / 3 / 19 |
| [situations/mid_late_role.md](situations/mid_late_role.md) | you are the carry, a tempo hero, a support, a tank; team composition; learning | 8 / 14 / 19 |
| [situations/map_ahead.md](situations/map_ahead.md) | **map advice when ahead**: after lane, mid game, the Unstable Rift (both sides), Mid Boss, holding the Rejuvenator, closing the game | 18 / 7 / 3 |
| [situations/map_even_behind.md](situations/map_even_behind.md) | teams even; a teammate dead; behind after lane; behind mid and late (including the enemy holding the Rejuvenator) | 7 / 8 / 10 |
| [situations/map_objectives.md](situations/map_objectives.md) | map in any state: objective soon; rift; urn and buffs; Mid Boss; ults up or down; won or lost a fight; alone in a side lane; enemies missing; lanes shoved; waves and farming; late game | 41 / 15 / 8 |
| [situations/any_state.md](situations/any_state.md) | true in every state: buying philosophy, counter-buying in general, how stats stack, selling, fights and spikes, farming, team play | 19 / 20 / 45 |

`economy.md`, `map_ahead_behind.md` and `mid_late_and_role.md` are now stubs that link to their two halves (the
pages passed about 700 lines in Run 5 and were split by state; nothing was deleted).

Totals: 469 principles (206 widely repeated, 112 some, 151 single source); before Run 5: 386 (161 / 115 / 110).
Some ideas appear on two pages from different angles, so the table below merges those.

## 1. The most repeated ideas

"Page N" is the count on the page named. "≈ across pages" is a union of the author lists of the matching principles
on several pages, computed by a script that parses the "Who says it" lines; it is approximate (it can miss authors
written as "N Reddit users"), so read it as a rough size, not an exact count. Post-patch is the page figure.

| # | state | principle | page N (post-patch) | ≈ across pages | one-line reason | disagreement |
|---|---|---|---|---|---|---|
| 1 | enemy has heavy healing or lifesteal | Everyone buys some anti-heal, chosen by how they deal damage | 25 (15), 7 from one thread | - | each anti-heal is applied by one damage type | does Healbane stack? Paz, AShires, Chuckjoe/Joechuck, Deathy: one copy; fatc_dl, fineokay, Reddit user: copies stack (our healing page supports stacking with diminishing effect). [enemy_comp](situations/enemy_comp.md) |
| 2 | any | Never let a wave die unattended; troopers are the income | 20 (16), 6 from one thread | - | troopers are the largest reliable soul source | Reddit user: kill value outgrows waves after about 10 min; teamfight heroes should leave side waves to the carry. [map_objectives](situations/map_objectives.md) |
| 3 | rift up, team behind | Don't count on the rift; trade it elsewhere | 20 (19), 7 from one thread | - | the trailing resistances are gone, so the richer team wins the 6v6 | HERESY, GlutenSnake, Ecoest, IAmBerryBad, Deathy, Reddit user: fight it for the souls and troopers. [map_ahead](situations/map_ahead.md), [map_objectives](situations/map_objectives.md) |
| 4 | lane lost, or left alone in a 2v1 | Concede the Guardian rather than die for it; keep catching waves | 19 (15) economy; 12 (12) early | ≈30 | a death gives the enemy more than the Guardian does | where to stand while conceding. [economy_behind_even](situations/economy_behind_even.md), [early_game](situations/early_game.md) |
| 5 | enemy leans gun | Cut their shooting: fire-rate cuts and disarms | 19 (7) | - | fewer bullets, less damage and slower on-hit build-up | Paz: Juggernaut against one hero is a luxury. [enemy_comp](situations/enemy_comp.md) |
| 6 | you are far ahead | Your death is expensive: don't chase, stay grouped | 17 (12), 5 from one thread | - | the richest player has the longest respawn | Reddit user: press for a fast win. [economy_ahead_items](situations/economy_ahead_items.md) |
| 7 | about 20 min on, ahead | Turn picks and won fights into Mid Boss | 17 (11) map_ahead; 6 mid_late_clock | ≈21 | respawns are long enough; the Rejuvenator ends games | Shyerow: since the patch one pick is often not enough. [map_ahead](situations/map_ahead.md), [mid_late_clock](situations/mid_late_clock.md) |
| 8 | any | Shove your wave before you trade, leave, rotate or group | 17 (10) map_objectives; 14 (9) early | ≈26 | a shoved wave buys time and forces an answer | POSHYPOP, MikeSwift: hold the wave when clearly winning. [map_objectives](situations/map_objectives.md), [early_game](situations/early_game.md) |
| 9 | team behind, mid game | Stop forcing fights; farm NPC souls safely, move as a group | 16 (12) economy; 11 (7) map | ≈23 | NPC souls carry the comeback bonus; forced fights repeat the throw | DuckFilms: late, trading deaths for their carry's long respawn can pay; Reddit user: stay if the fight is worth more than the lost objective. [economy_behind_even](situations/economy_behind_even.md), [map_even_behind](situations/map_even_behind.md) |
| 10 | you are the carry | Split the map: the soul-hungry hero takes the solo side lane | 16 (10) | ≈18 | solo waves pay more; souls are worth most on the scaler | Reddit user: a teammate should push a wave the carry cannot reach. [map_objectives](situations/map_objectives.md), [mid_late_role](situations/mid_late_role.md) |
| 11 | you or the enemy just spiked | Fight in the window right after a spike; farm while down | 15 (8) economy; 11 (6) map | ≈23 | relative power peaks just after a spike | Deadlock Bible, Reddit user: the soul lead, not spikes, predicts fights. [economy_ahead_items](situations/economy_ahead_items.md), [map_objectives](situations/map_objectives.md) |
| 12 | one enemy fed, you keep dying to one hero | Counter what is actually killing you, weighted by who is fed; one item | 15 (10) enemy_comp; 13 (7) economy | ≈22 | the fed player decides fights; slots are limited | Reddit user: no single item beats a 2-3 item lead; Daniway, AVG: wait until the threat reaches you. [enemy_comp](situations/enemy_comp.md), [economy_ahead_items](situations/economy_ahead_items.md) |
| 13 | after lane, ahead or even | Take the enemy's side of the map, not your own | 15 (10) map_ahead; 14 map_objectives; 13 economy | ≈26 | a double swing; your camps stay up | Eskay: with a 4.8K spike close, farm safely first; FiveKWatts: after a lane kill, from 6:00 they return fast. [map_ahead](situations/map_ahead.md), [map_objectives](situations/map_objectives.md) |
| 14 | alone in a side lane while the team fights far away | Push your Walker instead of walking over | 15 (13), 4 from one thread | - | it pulls enemies off the fight or gives a free Walker | Cac2510_: leave the lone lane; they will send two or three. [map_objectives](situations/map_objectives.md) |
| 15 | before about 20-30 min | Farm rather than chase far-away fights | 15 (11), 3 from one thread | ≈21 | kill souls split, early respawns are short | Reddit users, Rgpenguin: kills pay more. [map_objectives](situations/map_objectives.md), [any_state](situations/any_state.md) |
| 16 | holding unspent souls or a bag | Spend before you fight; with a bag or the Urn skip optional fights | 12-13 (2-7) | ≈24 | unspent souls add no power; a bag drops on death | AShires: if the fight is happening now, join it. [economy_ahead_items](situations/economy_ahead_items.md), [map_objectives](situations/map_objectives.md) |
| 17 | choosing what to counter | Match your defence to the damage actually coming at you | 13 (6), 4 from one thread | ≈14 | a mismatched resist is wasted souls | none. [enemy_comp](situations/enemy_comp.md), [any_state](situations/any_state.md) |
| 18 | enemy very mobile | Slowing Hex is the default anti-mobility buy | 13 (7) | - | it locks out the movement that keeps them alive | one commenter: Slowing Bullets instead. [enemy_comp](situations/enemy_comp.md) |
| 19 | your team holds the Rejuvenator | Take their map first; don't overstay a siege, skip the last Walker for a Shrine | 13 (5); 13 (10) | ≈16 | staggered fights under their Walker waste the credits | 3 Reddit users: use it to make a play rather than farm it out. [map_ahead](situations/map_ahead.md), [mid_late_clock](situations/mid_late_clock.md) |
| 20 | ults up or down | Respect an ult that is up; fight when it is down | 12 (5) | ≈21 | a fight swings on ult availability | dew: one huge ult can outweigh a count; Tangerine: a big numbers gap beats the ult count. [enemy_comp](situations/enemy_comp.md), [map_objectives](situations/map_objectives.md) |
| 21 | you just won a fight | Convert it into an objective at once; don't chase | 12 (8) map_ahead; 8 map_objectives | ≈18 | nobody contests while dead | whether to shop first (Bible: yes; pot_dl, Rgpenguin: no). [map_ahead](situations/map_ahead.md), [map_objectives](situations/map_objectives.md) |
| 22 | any shop visit | Fit items to what your hero can actually use | 11 (5) | - | stats your kit cannot use are wasted | Reddit user: follow your playstyle instead. [any_state](situations/any_state.md) |
| 23 | an objective you cannot win | Trade it for one on the other side | 11 (7) | - | a lost 6v6 costs the objective and the deaths | none. [map_objectives](situations/map_objectives.md) |
| 24 | behind by a moderate gap | Don't panic: the comeback system closes moderate gaps | 11 (6), 4 from one thread | - | NPC and objective bonuses scale with the deficit | post-patch voices (BasimZB, HERESY, DuckFilms, POSHYPOP): leads stick more since 2026-11-26. [economy_behind_even](situations/economy_behind_even.md) |
| 25 | late game, 25+ min | A death costs the game: group, never die alone | 9 (5) | - | respawn is about 70 s at 30:00, longer for the richest | none. [mid_late_clock](situations/mid_late_clock.md) |

Biggest rises in Run 5 (page counts): don't count on the rift when behind 5 -> 20, rift only when favoured 4 -> 15,
never let a wave die 12 -> 20, match defence to damage 5 -> 13, far ahead death expensive 9 -> 17, behind stop forcing
fights 9 -> 16, Rejuvenator "don't 6v6 under their Walker" 1 -> 9 (8 from one thread), late death costs the game
3 -> 9. Several of these rises are mostly Reddit commenters; see "What to distrust" below.

## 2. Where strong players split

1. **The Unstable Rift when behind or ahead.** Since the 2026-11-30 removal of the trailing resistances the balance
   has moved. Skip-and-trade when behind: 20 authors, 19 post-patch (Paz, DuckFilms, POSHYPOP, Eskay, Tangerine,
   FiveKWatts, Coach Fel, AndrewChicken, 12 Reddit users from the post-removal threads). Fight it when behind:
   6 current (HERESY, GlutenSnake, Ecoest and IAmBerryBad on soul, capture and trooper reasons; Deathy; one Reddit
   user); Metro Deadlock, Piggy, Tangerine and Midlock are marked stale. Ahead team: "skip the comeback rift" fell to
   2 current authors (+5 stale); Sensu says take it when the enemy carries are missing. Its value is disputed too:
   "a lot of souls" (Reddit user) against "about 200 split six ways" (Reddit user); see the rift-reward finding below.
2. **Farm or fight in the mid game.** The majority (15 on map_objectives, 8 for carries) farm until about 20 min or
   the spike. The minority (several Reddit users, Rgpenguin) say kill bounties outgrow other income after about 10 min.
   Run 5 adds a lane form of the question: POSHYPOP, Paz, HERESY press for kills; Nightlyy and Tangerine say kills
   are a bonus and farm plus the tower are the lead.
3. **What to buy given the lead.** Behind: damage (Midknight, pot_dl, Ecoest, Dreamer) or control (GuyWitaMustache,
   WhichWireDL, Chuckjoe/Joechuck); Nightlyy: in a hard-lost lane, one or two sustain items first. Ahead: defensive
   (Midknight, DuckFilms, Tinjus, AShires) or more damage (POSHYPOP, WhichWireDL, SpookiShow, BasimZB). AndrewChicken
   argues both by phase: damage after a lane kill to reach your ult first, survival once rich. Much of this split is a
   timing difference.
4. **Fed enemy: hunt or avoid?** Hunt as a team (HERESY, DuckFilms, GlutenSnake, Tangerine, Paz, Renon), or avoid fair
   fights (zt0L, Dreamer, Reddit users). Midlock adds: never leave a teammate alone with him.
5. **Do comeback mechanics still close gaps?** "Don't panic" grew to 11 (Midlock, Sensu and three post-patch Reddit
   users joined), against post-patch voices that leads now stick (BasimZB, HERESY, DuckFilms, POSHYPOP). The patch
   date no longer explains the whole split.
6. **How much to counter-buy.** Most keep counters to 0-2 and prefer catch-all counters. Against: Eskay and now
   Deathy (to win a repeated duel, buy the item that wins that duel), GuyWitaMustache (several defensive items if
   needed). Timing: Daniway joins AVG (hold Dispel until the lockdown actually reaches you).
7. **Lone side laner while the team fights.** Push the Walker (15) or leave (Cac2510_). Deathy adds a third option:
   push with the side laner, then take the Walker together.
8. **Spikes and ults, or the soul lead?** AVG, dew, Deathy, ftFades: spikes and ults. Deadlock Bible, Reddit user:
   soul and item gap.
9. **Anti-CC and anti-gun items.** Indomitable over Unstoppable (Reddit user, AShires, counter-video author,
   purplebunz) vs HERESY (bad on channel-ult heroes). Bullet Resilience: weak next to disarms, Metal Skin and Plated
   (5 authors) vs always-on and best when low (fineokay) and more effective HP per soul against sustained fire
   (Reddit user). Knockdown: useful vs over-bought.
10. **Spending the Rejuvenator.** Starve them (push lanes, take their jungle, find a pick, skip the 6v6 under their
    Walker: Midknight and 8 Reddit users from one thread) vs use it to force a play now (3 Reddit users). Against an
    enemy Rejuvenator: stay alive and defend at base (Tangerine, 7 Reddit users) vs die away from base, rush the pit
    at the roar, or fight under your structures (3 Reddit users).
11. **Split push vs deathball (post-patch).** Split pushing pulls defenders (SpookiShow, Reddit user) vs one Walker is
    not worth a lost 5v6, and AoE wave-clear heroes cancel it (4 post-patch Reddit users).
12. **Following a teammate into a fight.** Commit together (HERESY, Danscara) vs don't follow a bad chase (3 Reddit
    users, one thread) vs half-commit at the edge to read the fight first (Deathy).
13. **Side waves: carry only?** Supports who clear every wave starve the carry (Reddit user) vs a crashing wave nobody
    is farming should be taken (2 Reddit users, same thread).

## 3. Concepts

- **Souls / net worth**: the currency and the level. Boons (levels) come from souls earned, spent or not.
- **Behind / ahead**: team or player souls compared with the enemy's. Comeback starts at about 2-3k behind by
  source claims; our pages give full comeback scaling at a 20% team deficit.
- **Comeback souls / trailing bonus**: extra NPC and objective souls, faster securing and a pity trickle for the
  team behind.
- **Respawn penalty**: extra death time for a player richer than the enemy average, from 10:00. It is why sources
  call a fed player's death "expensive".
- **Power spike / "your turn" / tempo window**: the moment an item, ability point, ult or the 4.8K investment step
  makes you briefly stronger than your opponent. **Whose turn** (Deathy): in lane, the side with more HP and wave
  priority presses; the other denies and keeps HP. **Passenger** (Deathy): a player who only reacts.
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
- **Split push / ratting**: pushing an empty lane's structures to pull defenders away. **Starving** (Rejuvenator):
  taking their map instead of fighting under their Walker.
- **Backdoor protection**: structures take much less damage when no enemy troopers are near, so push with a wave.
- **Comeback rift / Urn**: objectives that pay the trailing team extra (the rift's trailing resistances are gone since
  2026-11-30).
- **Rejuvenator**: the Mid Boss reward: revive credits plus a 180 s team buff (our page).
- **Lull**: no timed objective is up. **Turtling**: the behind team sitting in base.

## How the coach should use this

Read the snapshot, find the matching states (often several at once: behind + mid game + enemy leans spirit + one fed
enemy), and treat the principles there as hypotheses with a reason attached. The reason is the part to check against
the numbers in the snapshot and the fact pages. A principle backed by many authors but resting on a stale fact (the
rift resistances) should lose to the mechanics, and a count made mostly of one Reddit thread is weaker than it looks.

## What to distrust

- Counts that are mostly one Reddit thread (marked "M from one thread"): the Rejuvenator principle (8 of 9), anti-heal
  (7 of 25), behind at the rift (7 of 20). Reddit users in different threads cannot be matched by name on these
  pages, so the same person could count twice.
- Several Run 5 videos are mostly banter or voice chat (Zylbrad, Jamesey, vpizz, Saiah, cosmetical, Eskay's Holliday
  video, Sensu's two, Parzelion's): their rows are thin and often have no reason. `yt-ljHGcswETEM` is a League of
  Legends video and gave nothing.
- The "≈ across pages" unions are parsed by script and approximate.
- Rank claims are unverified; MikeSwift's and Coach Fel's titles describe the player shown, and Deathy's rank is
  only implied by the video title.

## Bare recommendations (advice given with no reason)

One line each, grouped by page. These are kept for completeness. Several also count as authors toward reasoned
principles above.

*Economy and slots*
- If you expect to lose lane, Golden Goose Egg is a reasonable buy (Reddit user [rd-1ycdcpc]); buy it early if you
  plan to farm (Danscara [farm-danscara]).
- When hopelessly behind, sell into wave-clear and speed items and keep catching waves, hoping they throw
  (Reddit user [rd-1y6tja5]).
- Counter-buy before it's too late (commenter c:19ttnkqrm10lh [rd-1yg2vzp]).
- If both teams take a bridge buff, go back to farming crates (Coach Fel [yt-ymOBiB-SpvY]).
- Tell a teammate who keeps dying to buy defensive items rather than more damage (cosmetical [yt-_IM6qho1sYk]).
- When very rich, replace T2 items with T4s first, even odd fits, and keep a truly core T3; with excess souls swap
  weaker items for similar T4s (Reddit users [rd-1y2732i]).
- Sell and rebuy Cheat Death after it triggers; the claimed cooldown reset is disputed in the same thread (Reddit
  users [rd-1y2732i]).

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
- Pure gun builds are easier to counter than mixed damage (Weaverstein [yt-v3Kk16Cq1LE]).

*Early game*
- Spirit Shielding is a very good early survivability item (AShires [ashires-macro]).
- Around 7-8 min, gank a lane that is going badly, after checking how far the enemies are pushed in (Midlock
  [yt-jaUUre3I1DU]).
- Split Shot is undervalued on heroes with weak early clear (Reddit user [rd-1ydtqyo]).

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
- With a greedy draft, still chase money from every source (Deathy [yt-6d-6FmQcKvI]).
- A duel you win at even souls flips when the enemy is 2-3K ahead with a key item (POSHYPOP [yt-kthi1t_pR28]).
- Heroic Aura is a strong team-fight item now the rift has no comeback resists (Teetwo [yt-qlRK8rrn55M]).

*Map*
- In teamfights: initiators start and soak, carries deal damage from safety, assassins look for picks, supports
  peel (Deadlock Bible [bible-teamfights]).
- Call pivotal objectives for your team even when unsure (AVG [yt-wQCYfKbIkW4]).
- In the current fighting meta the best farm comes from fighting; keep one player on lane duty
  (Reddit user [rd-1ybvb01]).
- Until the next comeback objective, take trades and objectives and use mobility to isolate enemies (Deathy
  [yt-6d-6FmQcKvI]).
- In the moment, play the objective closest to you; notice when you are being forced into reactive choices (Reddit
  users [rd-1yarj6g], [rd-1yh3qiz]).

*Any state*
- If dying repeatedly mid-build, insert one defensive item; if winning big, skip greens for damage; adjust rather
  than switch builds (POSHYPOP [yt-nkpDMW4bi9Y]).
- Don't overthink items; map play matters more (Tangerine [yt-zjnLopdtpdg]).
- Don't buy Escalating Exposure (Dreamer [yt-yEIh0cOCwYI]).
- At low rank, play a scaling hero and out-farm the lobby; review your own VODs (Danscara [farm-danscara]).
- Re-check top builds after patches (reddit-start-building commenter c:oxqpkjo).
- Know Slowing Bullets, Weighted Shots and Arctic Blast as utility counters (AShires [ashires-counters]).
- Reset your HP; when your waves are bad, stop forcing (Deathy [yt-6d-6FmQcKvI]).
- Use a defensive barrier active before the burst lands, not when nearly dead (Coach Fel [yt-p_vAPYoeyuA]).
- Spirit itemisation has been stronger for some time (Weaverstein [yt-v3Kk16Cq1LE]).

## Disagrees with the game files

What a source states vs what our pages say (build 6913 plus the patch notes in `macro.md`). Grouped and
de-duplicated across pages.

*Unstable Rift reward (checked in Run 5).* The game files hold only `citadel_koth_reward_base` 1260 and
`citadel_koth_reward_time_multiplier` 222 (`data/deadlock-data/data/json/convars.json`), with no unit for the second.
`macro.md` reads it as 1,260 + 222 per minute of game time (about 3,924 at 12:00). Our wiki notes
(`ontology/mechanics/wiki_lookups.md`, section 11) record the wiki as "1,482 + 222/min, starts scaling at minute 13,
split equally". The first pass suspected 222 per rift taken (1,482 = 1,260 + 222). The reading that fits every
number we have is **1,260 + 222 per minute after 12:00** (the rift's first spawn, `spawn_initial_delay` 720 s):
1,482 at 13:00 (HERESY's "first rift 1,482"; FiveKWatts and Daniway: about 240-250 each when split six ways), about
4,150 at 25:00 (Daniway's "about 4,000 at 25 min"). Per rift taken would give about 1,900 for the third rift; per
minute of game time would give about 6,800 at 25:00; both miss. The time origin is an inference, not in the files.
`macro.md` is not edited here; proposed edit in `logs/2026-12-12_situations_run5.md`.

*Comeback system and objectives* (`ontology/mechanics/macro.md`)
- **Trailing team gets rift resistances** (about 30%, up to 40%, 16%, or 10% + 1%/min): IAmBerryBad, Rgpenguin,
  Deadlock Aura 2bStron9er, Dreamer, GlutenSnake, Ecoest, Metro Deadlock, Piggy, Tangerine, Midlock, Daniway; also
  HERESY's and the Bible's "comeback resist". Our page: removed 2026-11-30. Post-removal sources (Teetwo, FiveKWatts,
  vpizz, Reddit 1y9j0iq) agree they are gone.
- Rift capture 18 s normally (GlutenSnake). Ours: 12 s base, 6 s favoured, 18 s unfavoured. Full bonus at 15% behind
  (GlutenSnake, Daniway). Ours: 20%.
- Rift "about 3k" (Midknight), "about 200 split six ways" (Reddit user): see the rift reward finding above.
- Second rift at 15-18 min (Paz), or 5-7 min after the first and random (Deathy). Ours: fixed 420 s later.
- Comeback bonus "up to +25%" (HERESY) or "+30% after 2k" (GlutenSnake). Ours: NPC multiplier cap 1.285, tick gold
  x1.3, formula partly unknown.
- Trailing team secures souls "up to 50% faster" (HERESY, GlutenSnake). Ours: 75%.
- Rich player keeps 30%, 70% goes to the two poorest (GlutenSnake). Ours: redirect fraction 0.8.
- Respawn penalty from 15% richer, full at 30% (GlutenSnake, Daniway). Ours: 0-20% richer. Richest hero "+10 to
  +25 s" (FiveKWatts). Ours: +6 to +22 s. Respawn "30 s at 20:00" (Daniway). Ours: 38 s. Late timers "about 2 min"
  (Reddit user). Ours: cap 90 s.
- Kill shares: "108/100/80/66%" (pot_dl), "100% split by two" (fatc_dl), "six on one is about a 1v1 kill"
  (Reddit user), "under half with six" (AndrewChicken). Ours: team totals 125/115/85/70%, 50% with six.
- Kill bounty "+200 per minute" (Tangerine), "about 175 plus scaling" (B3C). Ours: 200 + 50/min; +175 is first blood.
- A kill worth 12.3 crates at 3 min (Reddit user). Ours gives about 14.6.
- Solo Walker "about 3k" (Reddit user), "about 2,000" (Deathy). Ours: 1,837.5 to the solo taker; 3,675 total.
- A crashing wave "1,100+" (Reddit user). Ours: one wave about 440-640. Denying a wave costs "about 400" (Dreamer).
  Ours: about 220-260.
- Trooper orb split 65/35 before 8:00, all in the orb after, two sharers about 60% each (B3C). Ours: 0.5 in both
  phases; shared 0.54 each.
- Sinner's Sacrifice "about 300", "over 300" or "400 early" (dew, B3C, Tangerine). Ours: 155 + 1.5%/min (the wiki's
  310 may be the full jackpot). Hits for 80 (Paz, FiveKWatts). Ours: 80 + 1% max HP.
- Crates "over 500", respawn 3 min (B3C). Ours: 431 + 78 heavy; 165 s.
- Mid Boss HP went up (Shyerow). Ours: reduced to 12,500 + 250/min on 2026-11-26. Its HP growth is "230/min"
  (DuckFilms). Ours: 250. Its roar at 25% (Paz). Ours: 30%. Crystals float 7.5 s (Daniway). Ours: 6.5 s.
- Rejuvenator lasts 2 min, about 2:30 or 4 min (Tangerine, Reddit user, Coach Fel), gives a "4k bounty" (Reddit
  user), or faster respawns and stronger troopers (Bible). Ours: 3 revive credits and a 180 s buff; Mid Boss
  1,500 + 25/min plus crystals 500 + 9/min.
- Urn "2.3k" (Tangerine) is only true around 30:00; ours has 950 at 10:00. Urn bonus thresholds "15%, cap 40% at
  30 min" (Daniway). Ours: 15% / 10% and no cap. "A curse drops the Urn" (Coach Fel). Ours: melee, stun and death.
- Unsecured soul rate "0.5% + 1.6" (Bible), "about 1%" (B3C). Ours: 0.401% + 1.28 (+0.08/min). Buying converts
  unsecured souls (AndrewChicken). Ours: secured souls are spent first.
- Waves at 1:30 / 2:30 / 4:30 (Dreamer, Paz, Tangerine). Ours: spawn at 0:16, then every 30 s.
- Early respawn "about 15 s" (Nik Krajnc). Ours: 8 s until 5:00.
- Teleporters during lane (Paz). Ours: they open at 8:00.
- Two laners sharing a wave earn less in total (HERESY). Ours: 108% shared vs 100% solo.
- The base-Guardian zipline equals Zipline Boost (a Reddit reply). Ours: +140% vs +80%.

*Economy* (`economy_and_slots.md`)
- "2.8k souls = 3 ability points" (POSHYPOP). Ours: 4 points by 2,600.
- A limit of four active items (WhichWireDL). Ours: the cap appears removed (open question).
- Unspent souls are "zero power" (zt0L). Ours: boons count souls earned, spent or not.

*Items* (`out/items.md`, `healing_and_antiheal.md`, `channels_and_interrupts.md`, `removal_and_immunity.md`,
`effects.md`)
- Dispel Magic costs 1,600 (Paz). Ours: 3,200, Vitality T3. Its cooldown 45 s (fineokay, October). Ours: 52 s.
- Inhibitor -35% damage (HERESY). Ours: -30%. It applies from one shot (Reddit). Ours: build-up 0.77 per shot.
- Plated Armor "stops all" of Venator's damage (AShires). Ours: 30% deflect chance.
- Tankbuster deals % max health (Midknight, Paz). Ours: 7.5% of current health.
- Spirit Burn as a %-health item (Xhitoman). Ours: flat DPS plus -70% healing.
- Silence interrupts channels (Xhitoman). Ours: Silence Wave does not. Warp Stone usable while silenced (fineokay).
  Ours: Silence disables items.
- Decay "works only on DoTs" (Reddit). Ours: Decay is itself a DoT cutting all healing by 55%.
- Dispel still heals when it removes nothing (AShires). Ours: it heals only if something was removed.
- Indomitable answers Cursed Relic (Reddit user). Ours: Curse is not in Indomitable's cleanse list.
- Reactive Barrier is the only barrier that scales with spirit power (Paz). Ours: Indomitable's does too.
- Warp Stone gives as much bullet resist as Bullet Resilience (Reddit user). Ours: 30% for 6 s vs 35% always.
- Silencer is the only gun item with spirit resist (Reddit user). Ours: Blood Tribute also has 8%.
- Cultist Sacrifice about 180% (Rgpenguin). Ours: 170%. Cheat Death cooldown 90 s (fineokay). Ours: 105 s.
- Juggernaut as a lane counter-buy (lukas). Ours: Vitality T4, 6,400.
- Mystic Regeneration kept up by shooting laners and the Guardian (POSHYPOP). Ours: spirit damage to heroes only.
- Small number slips: Bullet Resilience 30% (35%), Spellbreaker threshold 180 (175), Witchmail 18% (22%), Spirit
  Sap every 18 s (22 s), Suppressor 5 s (4.5 s).
- Headshot Booster "45%", Stalker "17% DPS" (Midknight). Ours: flat 45 damage and flat 17 DPS. Grit "about 20%" of
  800 HP. Ours: 200 barrier = 25%.
- Juggernaut adds health (Reddit user). Ours: none listed. Fortitude gives only HP and healing (pot_dl). Ours:
  also +1.5 m/s.
- Extra Regen "stops in combat" (HERESY). Ours: only the out-of-combat part stops.

*Heroes* (`ontology/heroes/*.md`)
- Rat King ult 35% damage reduction (Piggy, pre-patch). Ours: 25% at T3. Rat King armour returns 30% of bullets
  (Coach Fel). Ours: 15% + 20% at T2. Lash Flog 9 s (Deathy). Ours: 26 s, 10 s after T2.
- Violet ability 1 at 8 s (Eskay). Ours: 22 s, 2 charges. Violet ult 6.8 s (pot_dl). Ours: 6 s.
- Graves summon about 15 s and 2 creeps (Reddit user). Ours: 4 charges, 13 s apart.
- Venator: 23 s after a missed shotgun (Paz). Ours: Gutshot 20 s.
- Seven, Calico cooldowns (MikeSwift); Doorman door 35-36 s (Chuckjoe/Joechuck); Ivy ult about 50 s (Dreamer); Seven
  third ability 31 s (Rgpenguin); Viscous Splatter about 15 s (Awiimot): all shorter than our base values. Upgrades
  may explain them.
- Ivy's ult barrier 300 (Deathy). Ours: at T2. Kinetic Carbine 16 s base (October). Ours: 28 s, 16 s after T2.
- Paige heavy melee 0.5x spirit, worst base HP (purplebunz). Ours: +0.45 per SP; 650 HP, 43rd of 45.
- Abrams has no built-in CC immunity (HERESY). Ours: his ult at T3 gives 5 s Unstoppable.
- Lane hero HP "about 500-600" (POSHYPOP). Ours: level-1 base HP 630-830.
