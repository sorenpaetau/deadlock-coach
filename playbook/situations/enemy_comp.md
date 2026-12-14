# Situations: What the enemy team is built around

> **How to read the source lines** (recounted 2026-12-13 by `data_tools/recount_sources.py`, after
> `playbook/REDTEAM.md`). Each "Who says it" gives two separate figures: *named creators* (video channels and
> written guides; how many published after the change the reason depends on, 2026-11-26 or, for the Rift,
> 2026-11-30; how many state a rank in the source header, which is unverified and often the title describing the
> player shown) and *Reddit commenters* with the number of threads they came from. A thread counts once toward
> independence. The grade counts named creators only: widely repeated 4+, some 2-3, single source 1, Reddit only
> 0; Reddit comments support a grade but never raise it. A **Reason check** marks a stated reason that our fact
> pages do not support; the principle is kept so you can see that guides say it.

Opinion layer. Paraphrased from creator videos, written guides and Reddit (see `playbook/sources.md`, Run 4 and Run 5 tags `yt-<id>` / `rd-<postid>` and older tags). Index: [situations.md](../situations.md).

Read this page against one scoreboard: the enemy hero picks, their items, souls and K/D/A. It covers archetypes, not hero-by-hero counters. Fact checks cite `out/items.md` (items) and `ontology/mechanics/*.md`; "matches" means our page says the same, "differs" gives both, "not in our pages" means we cannot check it yet.

## Mixed damage, or choosing what to counter
**How to recognise it**: no damage type dominates (fewer than three enemies clearly building weapon or clearly building spirit items), or you are deciding which counter to buy. The sources give no exact split.

### Match your defence to the damage actually coming at you
- **Principle**: pick defensive items by the threat the enemy really has (gun, spirit, CC, healing); skip a resist the enemy does not threaten (almost no enemy gun damage: skip Battle Vest, buy offense). Read each enemy's build direction from their items and ability points, but judge by the damage type that actually lands, not the build category. Decide whether your problem is one duelist or AoE damage in fights.
- **Reason**: each item answers one damage or control type; a mismatched resist is wasted souls (DuckFilms: a Metal Skin into a hero whose gun does not scale is "a loss of 3200"). Anti-heal is applied by your own damage type. Paradox's Kinetic Carbine scales with weapon damage but hits as spirit (October). Guides leave resists out of the core because they can't know the comp (Reddit thread rd-1xvh603).
- **Checkable facts**: Metal Skin 3,200: matches (`out/items.md`); Healbane -35% via spirit, Toxic Bullets -40% via bullets: matches (`healing_and_antiheal.md`); Spirit Resilience 30% (+15 below 50% HP), Bullet Resilience 35% (+15): matches (`out/items.md`); Spellbreaker 6,400: matches (`out/items.md`); Kinetic Carbine damage also scales with weapon power: matches (`ontology/heroes/paradox.md`); Deathy's "Armor Piercer does nothing against Metal Skin": consistent (Armor Piercer ignores bullet resist, Metal Skin is immunity; `damage_and_stacking.md`, `removal_and_immunity.md`), not stated directly.
- **Who says it**: widely repeated: 9 named creators (6 after 2026-11-26, 0 state a rank) + 4 Reddit commenters (1
  thread): WhichWireDL [yt-7LJTu0xNcIw], Deadlock Bible [bible-souls], DuckFilms [yt-f4s_56MZ2H8], POSHYPOP
  [yt-nkpDMW4bi9Y], Ecoest [yt-QIy7P1Y4jOI], Deathy [yt-6d-6FmQcKvI], October [yt-_s2FMTkSHfA], Nightlyy
  [yt-m2AAaMPxBAA], Bigcat Deadlock [yt-iNCoERLWPzg], Reddit user [rd-1xvh603 c:19sl6x9ma1ktd], Reddit user
  [rd-1xvh603 c:19sl6ws101axw], Reddit user [rd-1xvh603 c:19sl73qks4y3n], Reddit user [rd-1xvh603 c:19sl92hkcofqb].
- **Who disagrees**: none found.

### Prefer the counter that hits several enemies
- **Principle**: when choosing a counter, buy the catch-all that answers a weakness most of the enemy team shares (movement, flight, spirit burst, DoTs, guns) over an item that answers one hero. Offensive counters: buy when three or four enemies are affected (Midknight).
- **Reason**: a catch-all is used every fight; a single-hero counter only pays when that hero shows up. Value scales with how many enemies share the archetype.
- **Checkable facts**: Spirit Sap -30 spirit power, -9% spirit resist: matches (`out/items.md`); Divine Barrier removes all non-stun debuffs: matches (`removal_and_immunity.md`). "Three to four targets": not in our pages.
- **Who says it**: widely repeated: 6 named creators (1 after 2026-11-26, 2 state a rank) + 1 Reddit commenter (1
  thread): GuyWitaMustache [counter-guywita], AShires [ashires-counters], DuckFilms [yt-f4s_56MZ2H8], Midknight
  [itemize-video], counter-video author [counter-video], POSHYPOP [yt-nkpDMW4bi9Y], Reddit user [rd-1y9vh6e].
- **Who disagrees**: Eskay [yt-mOyPbucB8NI]: if you spend the game in a side lane against one hero, buy the item that wins that duel even if it is useless in team fights. Deathy [yt-6d-6FmQcKvI]: if you want to win the 1v1 against a specific hero, buy the item that wins that duel (Inhibitor in his example).

### Buy a single-type resist only when the enemy is lopsided
- **Principle**: a damage hero buys Bullet or Spirit resist only when the enemy is heavily skewed to that type; otherwise survive with mobility and keep buying damage. Do not buy Plated Armor when only one or two enemies shoot.
- **Reason**: one-type resist only answers the heroes of that type; a non-tank escapes rather than absorbs. Witchmail and Spellbreaker cover a spirit comp better than bullet resist against two gunners; Escalating Resilience only works if you keep shooting the gun heroes.
- **Checkable facts**: Escalating Resilience up to 30% bullet resist, 2% per hero hit: matches (`out/items.md`); thresholds "three or four gun carries / four or five spirit nukers": not in our pages; Battle Vest (bullet resist, regen, weapon damage) at the 4,800 vitality spike (JBWestside): matches (`out/items.md`, `economy_and_slots.md`); a Glass Cannon death costs a stack (Zylbrad): not re-checked here.
- **Who says it**: widely repeated: 6 named creators (5 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1
  thread): Tangerine [yt-zjnLopdtpdg], pot_dl [yt-J_4lqe2WleQ], Prez [yt-TS8dnbUZlV8], SpookiShow [yt-Mb5HddaRRxU],
  Reddit user [rd-1y9vh6e], JBWestside [yt-1b4gSpJqEzI] (Battle Vest into a very heavy gun team), Zylbrad
  [yt-FacOeXFs3qU] (a far-ahead Glass Cannon carry with no frontline takes bullet resist into heavy gun, since a
  death costs a stack and a big bounty).
- **Who disagrees**: HERESY [optional-items]: Spirit Resilience belongs in almost every build (see spirit section).

### Counter-buy mostly after your core
- **Principle**: build your damage core first; then spend 0-2 slots on counters. Cheap counters (800-1,600) can come early, expensive ones (Spellbreaker 6,400) after damage. Do not counter a lane-weak hero in lane; counter later. A counter must suit your hero.
- **Reason**: counters work once your damage exists; a counter your hero cannot use is wasted; early component counters roll into their upgrade so the souls are not lost (Midknight); a fixed item order every game makes carrying harder (IAmBerryBad). Late, damage alone does not hold up: a Spellbreaker bought after core saved a player from a burst (MikeSwift).
- **Checkable facts**: Spellbreaker 6,400: matches; Reactive Barrier upgrades into Indomitable: matches (`ontology/mechanics/economy_and_slots.md`).
- **Who says it**: widely repeated: 5 named creators (2 after 2026-11-26, 2 state a rank) + 2 Reddit commenters (2
  threads): POSHYPOP [yt-nkpDMW4bi9Y], IAmBerryBad [yt-lkK2pqSEEhk], Ecoest [yt-QIy7P1Y4jOI], Reddit user
  [rd-1y9vh6e], Midknight [itemize-video], reddit-vs-celeste commenter [reddit-vs-celeste c:pcd3p3s], MikeSwift
  [yt-iWpbaSo3Ilw].
- **Who disagrees**: Reddit user [rd-1y76i38] (no reason): an early-banked Spellbreaker hard-counters spirit nukers before they expect it. Paz [yt-X5KmzW3tbYI]: many heroes are countered by draft and play, not items.

### Read a hero's build path to know which threat to respect
- **Principle**: heroes with several build paths play differently by game state; read the path from their items.
- **Reason**: a hero that is behind often switches to a pick or utility style (Doorman kidnapping) instead of damage.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Paz [yt-X5KmzW3tbYI].
- **Who disagrees**: none found.

## Enemy leans gun
**How to recognise it**: three or more enemy heroes are gun carries or show weapon items (Toxic Bullets, Ricochet, Siphon Bullets...) on the scoreboard. Tangerine's line is "three or four gun carries"; no other source gives a number.

### Cut their shooting: fire-rate cuts and disarms
- **Principle**: against gun heroes, especially those whose damage or power comes from landing many bullets, cut fire rate or disarm: Rusted Barrel in lane into Disarming Hex, Suppressor if you deal steady spirit damage, Juggernaut when most enemies shoot. Pair Plated Armor with a fire-rate cut.
- **Reason**: fewer bullets means less damage and slower stack build-up (fixation, afterburn, marks); early, before fire-rate items, a fire-rate cut is close to a flat damage cut; Rusted Barrel's 5 s outlasts a short gun window (a flight); a disarm stops gun damage and on-hit procs for its duration. Most gun-hero damage is on-hit, so a fire-rate slow beats reflecting bullets (Weaverstein); Juggernaut gets more value the more enemies shoot you (lukas).
- **Checkable facts**: Rusted Barrel 800, -32% fire rate, -8% bullet resist, 5 s, 16 s cd: matches; Disarming Hex builds from Rusted Barrel (so 800 cheaper), 4.25 s disarm: matches; Suppressor -28% fire rate for 4.5 s: matches (Chuckjoe's "5 s": differs, 4.5 s); Juggernaut cuts attackers' fire rate, +melee resist, move speed: matches (all `out/items.md`); fire-rate slows diminish when stacked: matches (`damage_and_stacking.md`); Grey Talon flight 4 s / 13 s cd: not in our pages.
- **Who says it**: widely repeated: 17 named creators (6 after 2026-11-26, 4 state a rank) + 2 Reddit commenters (2
  threads): DuckFilms [yt-f4s_56MZ2H8], Paz [yt-X5KmzW3tbYI], Xhitoman [yt--lEyasEsFZg], Tinjus [yt-fYAnjrHmCJk],
  Midknight [yt--KOAn9KF2ls], AndrewChicken [one-counter-each], AShires [ashires-counters], Shyerow
  [yt-uomBmXDOpNM], reddit-counter-thread commenter [reddit-counter-thread c:phgw4zz], counter-video author
  [counter-video], Ecoest [yt-QIy7P1Y4jOI], Dreamer [yt-QpUUlNRkZMM], Chuckjoe/Joechuck [yt-GdJj4eTx-4I], Reddit
  user [rd-1y674tb], Nightlyy [yt-m2AAaMPxBAA] (Disarming Hex against gun carries), GlutenSnake [yt-30lXEC9NgJ8]
  (early Disarming Hex on the scary gun carry), Weaverstein [yt-v3Kk16Cq1LE], lukas [yt-MRKAc138ry8], fineokay
  [yt-zY3FIfvOQ2g] (Plated Armor with Juggernaut).
- **Who disagrees**: Paz [yt-X5KmzW3tbYI]: Juggernaut against Haze is a luxury, not an answer. Reddit user [rd-1yb09pb c:19tkou69yjp6s]: even Disarming Hex and Juggernaut may not save you from a gun carry (see the walker principle below).

### Negate the burst: Metal Skin or Plated Armor
- **Principle**: against gun burst and gun divers, Metal Skin (active immunity) or Plated Armor (passive deflect) are the strongest defences; Return Fire punishes high fire-rate heroes. Metal Skin beats Bullet Resilience against a fed gun carry, bought once that carry is a problem. Metal Skin (like Fury Trance) is a stand-and-fight button, not an escape.
- **Reason**: gun damage arrives in bursts from one diver (Haze's ult), where full immunity beats partial resist; Plated Armor makes gun carries without it lose 1v1s and forces shred buys; Return Fire sends bullet damage back. Metal Skin slows you and shortens dashes, and Fury Trance silences you, so neither gets you out (fineokay).
- **Checkable facts**: Metal Skin bullet immunity 5 s, 24 s cd: matches; Metal Skin -1.5 m move speed, 20% gravity, -20% dash distance while active: matches (`out/items.md`); spirit and bullet on-hit effects get through Metal Skin: matches (`removal_and_immunity.md`); Plated Armor 30% deflect, 50% on-hit prevention: matches; AShires' "stops all of Venator's damage": differs (30% deflect chance, `out/items.md`); Return Fire returns 65% bullet damage: matches; Plated Armor doubling Haze's stack time: not in our pages.
- **Who says it**: widely repeated: 9 named creators (3 after 2026-11-26, 3 state a rank): Paz [yt-X5KmzW3tbYI],
  Xhitoman [yt--lEyasEsFZg], fatc_dl [yt-vN2POqkv0fk], counter-video author [counter-video], HERESY
  [optional-items], AShires [ashires-macro, ashires-counters], Sensu [yt-zxJyhMbDtmE], Prez [yt-TS8dnbUZlV8],
  fineokay [yt-zY3FIfvOQ2g].
- **Who disagrees**: AndrewChicken [one-counter-each] and HERESY [optional-items]: not Metal Skin against a gun carry whose damage is mostly spirit on-hits (Wraith); disarm or cut fire rate. Xhitoman: Plated Armor alone is not worth it against Drifter's gun build. Weaverstein [yt-v3Kk16Cq1LE]: don't count on reflecting bullets, since reflect does not stop on-hit effects.

### Plated Armor against on-hit gun carries (new in Run 5)
- **Principle**: when the enemy's gun carries do their damage through on-hit effects (Haze, Wraith, Infernus, Seven; items like Toxic Bullets, Siphon Bullets, Tesla Bullets), Plated Armor is the anti-gun buy; a tank who dives late pairs it with Juggernaut. Into sustained-fire guns without on-hits (Venator, Rat King, Billy), plain bullet resist is better value.
- **Reason**: Plated can deflect a bullet entirely or block its on-hit effect, so procs (afterburn, stacks, bleeds) don't land; raw resist only shrinks the damage. Gun threat grows late, when Plated's price matters less (Reddit user c:19sl7b3yw0o0y); per soul, bullet resist gives more effective HP against plain shooting (Reddit user c:19sl99inqb1cy).
- **Checkable facts**: Plated Armor 130 health, 30% deflect, 50% on-hit prevention: matches (`out/items.md`); "about 65% total" (Reddit user): consistent if the two rolls apply in turn, combination rule not in our pages; Metal Skin by contrast lets bullet on-hit effects through: matches (`removal_and_immunity.md`); lower headshot damage (Rgpenguin) and Venator's Ira Domini execute being deflectable: not in our pages.
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank) + 4 Reddit commenters (1 thread):
  fineokay [yt-zY3FIfvOQ2g], Rgpenguin [yt-UcfJFweSrWo], Reddit user [rd-1xvh603 c:19sl7b3yw0o0y], Reddit user
  [rd-1xvh603 c:19sruvg77nfl1], Reddit user [rd-1xvh603 c:19sl99inqb1cy], Reddit user [rd-1xvh603 c:19sur0r93i8bm].
- **Who disagrees**: none found on the on-hit case; see Xhitoman above (Plated alone not worth it against Drifter's gun build).

### Generic Bullet Resilience is a weak anti-gun buy
- **Principle**: for the same 3,200, Disarming Hex or Metal Skin does more than flat bullet resist.
- **Reason**: a disarm stops all of one target's gun damage for its duration; gun damage comes in bursts. HERESY keeps Bullet Resilience for high-health heroes with spare souls who cannot afford Plated Armor. Metal Skin, Juggernaut and Plated Armor also stop on-hit procs, which raw resist does not; three easy bullet-shred items exist (Reddit thread rd-1xvh603).
- **Checkable facts**: Bullet Resilience 35% (+15 below 50%): matches; the commenter's "30%": differs (35%, `out/items.md`); Disarming Hex and Bullet Resilience both 3,200: matches; a disagreeing commenter's "Warp Stone gives as much bullet resist as the bullet resist item": differs (Warp Stone 30% for 6 s on use, Bullet Resilience 35% always, `out/items.md`).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 1 state a rank) + 3 Reddit commenters (2 threads, up
  to 2 from one): HERESY [optional-items], reddit-counter-thread commenter [reddit-counter-thread c:phgw4zz],
  Xhitoman [yt--lEyasEsFZg], Reddit user [rd-1xvh603 c:19sl7b3yw0o0y], Reddit user [rd-1xvh603 c:19sllif0aanxh].
- **Who disagrees**: counter-video author [counter-video]: Bullet Resilience is a "cheap Plated Armor" for tanks. fineokay [yt-zY3FIfvOQ2g]: Bullet Resilience is underrated into a fed gun hero or heavy gun comp: always on, no active to miss, and stronger when you are low. Reddit user [rd-1xvh603 c:19sl99inqb1cy]: into most (sustained-fire) guns bullet resist gives more effective HP than Plated for half the price; you can also juke gun and break line of sight.

### Inhibitor against late-game gun carries
- **Principle**: Inhibitor is now one of the strongest items into late gun carries, even on heroes that don't otherwise build it.
- **Reason**: outgoing-damage reductions now apply to all damage types (they used to miss some).
- **Checkable facts**: damage penalties and outgoing reductions now stack diminishingly and apply to all spirit damage (2026-11-26): matches (`damage_and_stacking.md`); "-35% outgoing damage": differs (-30%, `out/items.md`).
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): HERESY [yt-l5wKOegakd4].
- **Who disagrees**: none found.

### When you are the carry facing an enemy gun carry
- **Principle**: buy Metal Skin for yourself and let a teammate not in immediate danger carry the Disarming Hex.
- **Reason**: the carry's slot is for surviving and dealing damage; protecting the team with a disarm is a support's job.
- **Checkable facts**: Metal Skin 5 s, Disarming Hex 4.25 s, 32 m range: matches (`out/items.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): AShires [ashires-counters].
- **Who disagrees**: none found.

### Your walker won't save you from a gun carry (new in Run 5)
- **Principle**: when an enemy gun carry (Haze) comes at you near your walker, don't count on the walker to protect you or to be a good place to take the fight; even defensive buys may not save you.
- **Reason**: the commenter finds the walker attacker-biased; Haze's kit carries its own cleanse, and gun damage is hard to counter.
- **Checkable facts**: Haze has a cleanse: consistent (Smoke Bomb T3 is listed as a purge that does not remove ultimate debuffs, `removal_and_immunity.md`); walker bias: not in our pages.
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): Reddit user [rd-1yb09pb
  c:19tkou69yjp6s].
- **Who disagrees**: Reddit users [rd-1ybdsqi c:19tjdcelhzq85, c:19tjdgmngh94z]: the base is defender-sided and your structures defend you.

## Enemy leans spirit
**How to recognise it**: four or more enemies are spirit or ability heroes, or show spirit items; burst casters (Lady Geist, Mina, Seven, Paradox, Pocket). Tangerine's line is "four or five spirit nukers".

### Stack spirit resist into a spirit comp
- **Principle**: into a spirit-heavy comp buy Spirit Resilience (tell teammates too) and go tanky with spirit resist. Some say Spirit Resilience belongs in almost every game.
- **Reason**: spirit resist is worth much more when nearly all incoming damage is spirit; without it stacked burns fry you. HERESY: late, most PvP damage is spirit and it splashes over everyone, and even gun carries deal much of their damage as spirit on-hits. fineokay, Pod Of Greed and a Reddit user: the current cast and meta are full of spirit users, so it nearly always gets value, for tanks eating AoE and for carries dived by spirit.
- **Checkable facts**: Spirit Resilience 30% (+15 below 50% HP), 3,200: matches (`out/items.md`); "about 60% of PvP damage is spirit after 10 min": not in our pages; Tinjus' "1,000 damage from one burn": not in our pages.
- **Who says it**: widely repeated: 7 named creators (2 after 2026-11-26, 2 state a rank) + 4 Reddit commenters (3
  threads, up to 2 from one): Reddit user [rd-1y674tb c:19t8968pu1tmq], Reddit user [rd-1y674tb c:19t8p66e72pts],
  HERESY [optional-items], counter-video author [counter-video], reddit-counter-thread commenter
  [reddit-counter-thread c:phe21y6], AShires [yt-tqdUnJ0W9s4], Tinjus [yt-fYAnjrHmCJk], Rgpenguin [yt-Cw9C_NjaWPE],
  fineokay [yt-rFwmwQkhpl8, yt-zY3FIfvOQ2g], Pod Of Greed [yt-umgzF_oKRWk], Reddit user [rd-1xvh603
  c:19sl7b3yw0o0y].
- **Who disagrees**: Tangerine [yt-zjnLopdtpdg]: a non-tank damage hero should only buy it against four or five spirit nukers, otherwise rely on mobility.

### Spellbreaker against spirit burst
- **Principle**: into burst casters, Spellbreaker is the top buy; rush it (move it up to a tier-3 slot) or avoid fights until it is done. Debuff Reducer builds into it.
- **Reason**: it sharply cuts each big spirit hit, which is how burst heroes kill; finishing it is a power spike against that lineup. Witchmail covers sustained casting better (next principle).
- **Checkable facts**: Spellbreaker 65% reduction on the next spirit hit over 175, 9 s cd, 6,400, from Debuff Reducer: matches (`out/items.md`); Rgpenguin's threshold "180": differs (175).
- **Who says it**: widely repeated: 8 named creators (4 after 2026-11-26, 3 state a rank) + 2 Reddit commenters (2
  threads): DuckFilms [yt-f4s_56MZ2H8], IAmBerryBad [yt-lkK2pqSEEhk], Rgpenguin [yt-Cw9C_NjaWPE], Reddit user
  [rd-1y76i38], AShires [yt-tqdUnJ0W9s4], Tangerine [yt-zjnLopdtpdg], pot_dl [yt-J_4lqe2WleQ, yt-AV-XutD2kfE], Paz
  [yt-X5KmzW3tbYI], purplebunz [yt-ww1W4N6_tsU], Reddit user [rd-1xvh603 c:19sl7b3yw0o0y].
- **Who disagrees**: Xhitoman [yt--lEyasEsFZg]: against damage-over-time heroes Spellbreaker is the wrong item (no burst to catch). Reddit user [rd-1yfw18w]: the attacker can play around it (see "enemy holds answers"). October [yt-_s2FMTkSHfA] (against pot_dl's "strong into Paradox"): it won't shut down a poke hero like Paradox's carbine; late, many abilities pass 175 (each Celeste dagger charge, Mystic Shot), so other damage spends the proc and its 9 s cooldown; he guesses it blocks about 40% of carbine shots. Our files: Kinetic Carbine cooldown 28 s base, 16 s after T2 (his "16 s base": differs, `ontology/heroes/paradox.md`).

### Witchmail or Spellbreaker
- **Principle**: Witchmail when spirit damage is heavy and spread over many casts; Spellbreaker for a few big hits. If your own kit keeps a barrier or armor buff up, prefer Witchmail.
- **Reason**: Witchmail procs on every heavy spirit hit and refunds your cooldowns; Spellbreaker only on the big one. Neither triggers while your own barrier absorbs the hit (Prez, tested on Rat King). fineokay: Witchmail is the aggressive pick against long spirit DoTs and auras (Infernus afterburn, Pocket ult, Victor aura), but it only pays if you live through the fight; Spellbreaker is the defensive pick.
- **Checkable facts**: Witchmail 22% spirit resist, 4 s off a random cooldown per hit over 75: matches; Rgpenguin's "18%": differs (22%, `out/items.md`); Spellbreaker 65% off a big spirit hit every 9 s: matches (`out/items.md`); triggers blocked by own barrier: not in our pages.
- **Who says it**: widely repeated: 5 named creators (3 after 2026-11-26, 0 state a rank): Prez [yt-TS8dnbUZlV8],
  pot_dl [yt-J_4lqe2WleQ], Rgpenguin [yt-Cw9C_NjaWPE], fineokay [yt-zY3FIfvOQ2g], JBWestside [yt-1b4gSpJqEzI].
- **Who disagrees**: none found.

### Silence an ability-reliant comp
- **Principle**: against heroes who live on their abilities, buy silence: Silencer on a gun hero, Silence Wave on a spirit or diving hero.
- **Reason**: silence switches off every ability; Silencer also cuts the target's spirit damage by 25% before the silence procs.
- **Checkable facts**: Silencer -25% spirit damage 6 s, 2.5 s silence, 10 s immunity, 6,400: matches; Silence Wave 3 s silence: matches (`out/items.md`); "Silencer lost 20% weapon damage 2025-05-08": not in our pages.
- **Who says it**: widely repeated: 7 named creators (4 after 2026-11-26, 1 state a rank): DuckFilms
  [yt-f4s_56MZ2H8], BasimZB [yt-1pnA523Or_w], Hitscan [yt-UDgvtNz5TdU], AShires [ashires-counters], Xhitoman
  [yt--lEyasEsFZg], counter-video author [counter-video], Ecoest [yt-QIy7P1Y4jOI].
- **Who disagrees**: none found.

### Dodge the telegraphed burst with an active
- **Principle**: a squishy hero beats a lethal targeted ult or burst by dodging it (Ethereal Shift) or popping a resist active just before it lands (Fury Trance), not by stacking defence.
- **Reason**: defence items do not save a fragile hero from a lethal targeted ult; untargetability avoids it; Fury Trance's active gives 40% spirit resist for the window; Ethereal Shift's after-buff buys 5+ s of safety.
- **Checkable facts**: Fury Trance active +40% spirit resist, +32% fire rate, 6.5 s: matches; it silences you: matches (`healing_and_antiheal.md`); Ethereal Shift 4 s invulnerable then 30% spirit resist: matches.
- **Who says it**: some: 3 named creators (1 after 2026-11-26, 1 state a rank) + 2 Reddit commenters (1 thread):
  Reddit user [rd-1yhc3om], Reddit user [rd-1yhc3om c:19twelxc2uteo], DuckFilms [yt-f4s_56MZ2H8], Xhitoman
  [yt--lEyasEsFZg], HERESY [optional-items].
- **Who disagrees**: Reddit user [rd-1yhc3om]: avoid Fury Trance when you must chase mobile heroes (see mobile).

### Against a spirit "stat check", don't skip vitality
- **Principle**: when an enemy's burst simply kills low-health targets, take Spirit Shielding early and Spirit Resilience later, plus Slowing Hex or Silence Wave. Against a diver who can kill you in one combo, buy shields (Reactive Barrier, Spirit Shielding; Weapon Shielding against gun burst) rather than a cleanse.
- **Reason**: a stat check is beaten by enough health and resist; a shield soaks the burst so the one-shot fails, while a cleanse does not stop damage (Incon); the shields keep a squishy alive through dives while it farms (fineokay).
- **Checkable facts**: Spirit Shielding barrier 300 after 225 spirit damage in 3.5 s, 15% resist: matches.
- **Who says it**: widely repeated: 4 named creators (0 after 2026-11-26, 1 state a rank): AShires
  [ashires-counters], AndrewChicken [one-counter-each], Incon [yt-Ne2dXJbxWD8], fineokay [yt-zY3FIfvOQ2g].
- **Who disagrees**: none found.

### Spirit Sap against spirit casters
- **Principle**: Spirit Sap early against spirit laners and burst casters.
- **Reason**: it lowers their spirit power and resist, and removes scaling from heroes that gain spirit from abilities; they rarely spend Dispel Magic on it.
- **Checkable facts**: -30 spirit power, -9% spirit resist, 12 s, 22 s cd, 1,600: matches; the commenter's "once every 18 s": differs (22 s, `out/items.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1
  thread): reddit-counter-thread commenter [reddit-counter-thread c:phj1txo], DuckFilms [yt-f4s_56MZ2H8].
- **Who disagrees**: none found.

### Restorative Locket into ability spam (new in Run 5)
- **Principle**: against heroes with many charges or low cooldowns (Holliday, Lady Geist), Restorative Locket is good, especially on a low-stamina hero who fights a lot.
- **Reason**: it stores a stack from each nearby enemy cast and spends them as a burst heal plus stamina, which can decide a chase or an escape.
- **Checkable facts**: 25 max stacks, 16 HP per stack, up to 3 stamina, 8% spirit resist: matches (`out/items.md`, `healing_and_antiheal.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): fineokay [yt-zY3FIfvOQ2g].
- **Who disagrees**: none found.

### Exploit the enemy's damage-type weakness
- **Principle**: aim your damage type at the enemy's weak resist: spirit burst into a low-spirit-resist hero, gun into a spirit-reliant one; a pure gun hero is a good matchup into an enemy that steals spirit power.
- **Reason**: some heroes start with negative resist; losing spirit power does not hurt a hero that doesn't use it.
- **Checkable facts**: Pocket starts at -15 spirit resist, Baba at -4 bullet / +8 spirit: matches (`formulas.md` 3.2).
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 1 state a rank): Paz [yt-X5KmzW3tbYI], fineokay
  [yt-rFwmwQkhpl8], Deathy [yt-6QUckxgfuzw].
- **Who disagrees**: none found.

## Damage over time and stacking debuffs
**How to recognise it**: several enemies whose damage is burns, bleeds or marks (Infernus, Shiv, Mirage, Haze, Celeste, Lady Geist), or items Toxic Bullets, Spirit Burn, Decay on the scoreboard. HERESY counts DoT sources.

### Shorten or cleanse DoTs rather than buy Spellbreaker
- **Principle**: with several DoT sources, Dispel Magic (cleanses them all at once), Debuff Reducer or debuff resist (Weighted Shots on a gun hero) and flat spirit resist; Spellbreaker is for burst. With one or two DoTs, prioritise other counters.
- **Reason**: a cleanse removes all stacked burns at once; debuff resist shortens them; Spellbreaker only catches one big hit, which a DoT hero never deals.
- **Checkable facts**: Dispel purges all non-ultimate negative effects: matches; Afterburn, Serrated Knives, Fire Scarabs, Djinn's Mark are non-ultimate: matches (`removal_and_immunity.md`); Weighted Shots 22% debuff resist, Debuff Reducer 25%: matches (`out/items.md`); Debuff Reducer +90 health, shortens all negative effects (CC and DoT), builds into Spellbreaker and Unstoppable: matches (`out/items.md`); "damage resist makes a burn last less": not in our pages; whether item debuffs (Decay, Toxic Bullets) are purgeable: not in our pages.
- **Who says it**: widely repeated: 6 named creators (4 after 2026-11-26, 1 state a rank): Xhitoman
  [yt--lEyasEsFZg], HERESY [optional-items], Rgpenguin [yt-Cw9C_NjaWPE], fineokay [yt-rFwmwQkhpl8, yt-zY3FIfvOQ2g],
  Paz [yt-X5KmzW3tbYI], BasimZB [yt-1pnA523Or_w].
- **Who disagrees**: none found.

### Dispel the hero whose power comes from stacks on you
- **Principle**: against a hero that debuffs or marks you to power itself (stack builders, marks, amp zones), buy Dispel Magic and use it right after the debuff lands; without it, don't fight in their amplification.
- **Reason**: the hero wants max stacks fast, and one Dispel wipes them along with the bonus damage or stolen power; Dispel also heals and gives move speed to escape.
- **Checkable facts**: Dispel heal 250 and +2 m move speed if it removed something: matches (`out/items.md`); Dispel 10% spirit resist: matches.
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1 thread):
  connorDMG [yt-RBHxNcSuyew], Xhitoman [yt--lEyasEsFZg], AndrewChicken [one-counter-each], Reddit user
  [rd-1y9vh6e].
- **Who disagrees**: none found.

## Heavy healing or lifesteal
**How to recognise it**: enemy picks with self-heal or ally-heal kits (Abrams, Nurse Harrow, Victor, Mo & Krill, Kelvin, Mina) and lifesteal or heal items on the scoreboard (Leech, Vampiric Burst, Healing Nova, Rescue Beam). No source gives a number.

### Into heavy healing, the team carries anti-heal, each buyer choosing by damage type
- **Principle**: into heavy healing, the team should have anti-heal (the main video source frames it as "anti-heal
  on your team", not one per player; this heading said "everyone buys" until 2026-12-13), and each buyer's form follows
  their damage type: Healbane (spirit, cheap default, good with area damage), Toxic Bullets or Crippling Headshot (gun), Decay (one big healer), Spirit Burn (spirit builds late), Inhibitor (gun, late). (Siphon Bullets was listed here from one Reddit reply; it steals max HP and has no healing reduction, `out/items.md`, so it is not anti-heal.) One cheap Healbane can turn the next fight. An anti-heal on your own ability upgrade counts: rush that upgrade into a healing comp, not otherwise (Awiimot).
- **Reason**: each anti-heal is applied by a specific damage type, so your build decides which one stays on the target; area damage spreads Healbane on everyone; Decay is a single cast a ready Dispel removes; Spirit Burn only works for builds that reach its threshold. Heavy passive regen undoes any damage that is not burst (GlutenSnake); a healer plus self-healing brawler pair runs down teams that skip anti-heal in the mid game (Rgpenguin).
- **Checkable facts**: Healbane -35% 8 s, 1,600; Toxic Bullets -40% with % max-health bleed; Crippling Headshot -40% and -16% resists; Decay -55% 12 s, % current health; Spirit Burn -70% 7 s after 500 spirit damage in 5 s; Inhibitor -40%: all match (`healing_and_antiheal.md`, `out/items.md`); Pocket's Affliction T3 prevents all healing and is non-lethal: matches (`healing_and_antiheal.md`, `ontology/heroes/pocket.md`); Kelvin at 62 HP/s regen from 13 stacks: not in our pages; "Decay works only on DoTs": differs (Decay is itself a DoT cutting all healing 55%); Inhibitor proc "from one shot": differs (build-up 0.77 per shot).
- **Who says it**: widely repeated: 15 named creators (6 after 2026-11-26, 2 state a rank) + 9 Reddit commenters (4
  threads, up to 4 from one): Paz [yt-X5KmzW3tbYI], counter-video author [counter-video], Reddit user, Reddit user,
  Reddit user [rd-1yg2vzp], Deadlock Bible [bible-souls], DuckFilms [yt-f4s_56MZ2H8], fineokay [yt-rFwmwQkhpl8,
  yt-zY3FIfvOQ2g], fatc_dl [yt-vN2POqkv0fk], Dreamer [yt-QpUUlNRkZMM], Chuckjoe/Joechuck [yt-cfkVK0JAH_0], Xhitoman
  [yt--lEyasEsFZg], Deadlock Aura 2bStron9er [yt-7zxDcfTBLOI], Reddit user [rd-1yemlsy], AndrewChicken
  [one-counter-each], reddit-vs-celeste commenter [reddit-vs-celeste c:pcdck77], rd-1yg2vzp commenters
  c:19ttn6t5lkqbo, c:19ttng27j6wxw, c:19ttnd17rov9c [rd-1yg2vzp] (c:19ttnbrs5febm removed 2026-12-13: it only says
  Spirit Rend is a gun item), Reddit user [rd-1ygt0en], Deathy [yt-6QUckxgfuzw], GlutenSnake [yt-30lXEC9NgJ8],
  Rgpenguin [yt-UcfJFweSrWo], Awiimot [yt-lgHen5ZtxOk].
- **Who disagrees**: Reddit user [rd-1yemlsy] (OP, as cited in that thread's rows): counters are over-rated compared with macro. DuckFilms: Decay is the weak pick because one Dispel removes it.

### Once the team has enough anti-heal, stop adding more
- **Principle**: don't stack a second copy of the same anti-heal; once several teammates hold anti-heal, buy your own core (or Unstoppable) instead of another one.
- **Reason**: Healbane and Toxic Bullets apply once per target (Paz); stacked anti-heal overlaps so more adds little; Healbane's heal-on-kill only goes to the last holder who dealt spirit damage (Deathy).
- **Checkable facts**: the same anti-heal twice (two Toxic Bullets) does not stack: matches; but Healbane from several players does stack, with diminishing effect: differs from Paz's "once per target" for Healbane (`healing_and_antiheal.md`, from the wiki); Healbane heal-on-kill going to the last holder vs to every holder: not in our pages.
- **Who says it**: widely repeated: 4 named creators (2 after 2026-11-26, 2 state a rank): Paz [yt-X5KmzW3tbYI],
  AShires [yt-sbHLsjvtn-A], Chuckjoe/Joechuck [yt-cfkVK0JAH_0], Deathy [yt-6QUckxgfuzw].
- **Who disagrees**: fatc_dl [yt-vN2POqkv0fk]: Healbane was changed to stack with teammates' anti-heal. Reddit user [rd-1yg2vzp]: Healbane stacks with diminishing returns, so ask teammates to buy it too. fineokay [yt-zY3FIfvOQ2g]: Healbane copies stack multiplicatively, so a third still adds (he guesses 60-80% total with three), and its kill heal now goes to every ally holding it.

### Attack where their healing comes from
- **Principle**: find the source of a hero's sustain and cut that: silence the heal ability, cut the fire rate of a healer who heals by shooting, dodge the leeches that build a healer's stacks, damage an aura healer's team from outside the aura, and don't shoot a hero whose kit charges from damage taken.
- **Reason**: removing the source beats raw counter-stats; a gun healer who shoots less heals less (Paz calls this under-rated); damage from outside an aura is not turned into healing.
- **Checkable facts**: Victor heals from Jumpstart and Pain Battery T3: matches (`healing_and_antiheal.md`), "mostly from Pain Battery": not in our pages; Nurse Harrow "zero regen without leech stacks": not in our pages.
- **Who says it**: some: 3 named creators (3 after 2026-11-26, 0 state a rank) + 6 Reddit commenters (3 threads):
  Paz [yt-X5KmzW3tbYI], Reddit user [rd-1yhv7mh], Xhitoman [yt--lEyasEsFZg], Reddit user, Reddit user, Reddit user
  [rd-1yg2vzp], Reddit user, Reddit user [rd-1yfyaja], Rgpenguin [yt-UcfJFweSrWo] (stay out of Victor's large area
  ability, where his healing and much of his damage come from).
- **Who disagrees**: none found.

### Pressure the healer or shield support first
- **Principle**: spend damage on the healer or shield support (in lane and in fights), or dive them so they spend their saves on themselves.
- **Reason**: while the healer lives the partner sustains far more; a shield support is hard to stop casting, so force its resources inward.
- **Checkable facts**: none.
- **Who says it**: some: 3 named creators (2 after 2026-11-26, 0 state a rank): Xhitoman [yt--lEyasEsFZg],
  DuckFilms [yt-f4s_56MZ2H8], BasimZB [yt-ZuDZghmBX54].
- **Who disagrees**: none found.

### Don't duel a self-healer alone
- **Principle**: make a self-healing hero engage into several of you or under a Walker; add CC (Cursed Relic, Knockdown, Silence Wave) with anti-heal; disarm lifesteal gun heroes; split the counter-buys across teammates.
- **Reason**: healing beats one source of damage; it loses to focus and to being unable to act.
- **Checkable facts**: Lifestrike 120 + 35% of melee damage: matches (`healing_and_antiheal.md`); Cursed Relic disarms and silences: matches (`out/items.md`).
- **Who says it**: Reddit only: no named creator + 3 Reddit commenters (1 thread): Reddit user, Reddit user, Reddit
  user [rd-1yg2vzp].
- **Who disagrees**: none found.

### Against melee bruisers that heal
- **Principle**: against punch-heavy, high-health, self-healing bruisers, buy melee resist early (Rebuttal, Juggernaut), %-health anti-heal (Toxic Bullets, Decay), Reactive Barrier or Warp Stone for the engage; keep distance and make them waste their big buff. AShires: don't buy Indomitable into them.
- **Reason**: Rebuttal turns their melee into your heal; %-health damage scales with their pool; an engage that stuns twice eats Indomitable's single charge and still stuns.
- **Checkable facts**: Rebuttal 18% melee resist, Juggernaut 25%: matches; Toxic Bullets % max health, Decay % current health: matches (`out/items.md`); "the engage counts as two stuns": not in our pages.
- **Who says it**: widely repeated: 4 named creators (1 after 2026-11-26, 1 state a rank): AShires
  [ashires-counters], AndrewChicken [one-counter-each], Xhitoman [yt--lEyasEsFZg], DuckFilms [yt-f4s_56MZ2H8].
- **Who disagrees**: Midknight [itemize-video] counts Abrams' charge as a reason for Reactive Barrier (agrees on that item, not on avoiding Indomitable).

## Heavy crowd control and pick tools
**How to recognise it**: several enemies with stuns, hooks, swaps, lassos or holds (Bebop, Holliday, Paradox, Mo & Krill, Doorman, Lady Geist, Sinclair), or Knockdown, Slowing Hex, Silence Wave, Cursed Relic on enemy item rows. The sources give no count.

### Pick the anti-CC item by the kind of CC
- **Principle**: Reactive Barrier against reliable non-ult CC from several heroes; Indomitable against CC you can't react to; Counterspell against telegraphed, parryable abilities; Dispel Magic for debuffs left after; Unstoppable when you must finish a channel or there is simply too much CC.
- **Reason**: each item handles CC a different way (barrier, auto-cleanse, parry, cleanse, immunity window), so the right one depends on how the enemy's CC lands.
- **Checkable facts**: Reactive Barrier triggers on Stun/Chain/Immobilize/Sleep/Silence: matches; Indomitable auto-cleanses the next Stun/Chain/Immobilize/Sleep/Silence/Fear, 55 s: matches; Counterspell 0.8 s window, 23 s: matches; Unstoppable 5.5 s, 60 s, can't be cast while stunned: matches (`removal_and_immunity.md`).
- **Who says it**: widely repeated: 4 named creators (2 after 2026-11-26, 0 state a rank): counter-video author
  [counter-video], WhichWireDL [yt-7LJTu0xNcIw], DuckFilms [yt-f4s_56MZ2H8], Ecoest [yt-QIy7P1Y4jOI].
- **Who disagrees**: none found.

### Dispel Magic is a broad pick most games
- **Principle**: Dispel Magic can be bought almost any game; buy it because of what enemies tend to buy (Slowing Hex, Knockdown, Capacitor, stacking debuffs), and treat it as near-core if your hero lives on a movement ability. Prefer it over Counterspell if your hero already has a dodge.
- **Reason**: it purges every non-ultimate negative effect, including item debuffs, slows and silences; one Slowing Hex shuts a movement hero down; its 10% spirit resist keeps it useful with little to cleanse.
- **Checkable facts**: purges non-ult negatives, 10% spirit resist, 52 s cd, can't be used while stunned or slept: matches (`removal_and_immunity.md`); costs 3,200: matches; Paz's "1,600": differs (3,200, `out/items.md`); whether every item debuff is purgeable: not in our pages.
- **Who says it**: widely repeated: 7 named creators (3 after 2026-11-26, 2 state a rank) + 2 Reddit commenters (2
  threads): DuckFilms [yt-f4s_56MZ2H8], HERESY [optional-items], AShires [ashires-counters], zt0L [yt-potvERMntjI],
  Tangerine [yt-zjnLopdtpdg], fineokay [yt-rFwmwQkhpl8, yt-zY3FIfvOQ2g], Ecoest [yt-QIy7P1Y4jOI], Reddit user
  [rd-1y9vh6e], Reddit user [rd-1ygjfcv c:19tumdvzus0pv] (no reason: cleanses are now close to mandatory).
- **Who disagrees**: AVG [yt-wQCYfKbIkW4]: greed it until a lockdown threat actually reaches you (see next state). Daniway [yt-o6LRaHE_ZUI]: Dispel is great against a debuff lockdown hero but wasted if that hero is elsewhere; hold it until the threat is real.

### Late, when CC keeps stopping your play, buy the anti-CC item over more damage
- **Principle**: late game, if enemy CC keeps interrupting your channelled ult, your crystal punch or your carry, buy Unstoppable (or Indomitable) instead of another damage or anti-heal item. If the enemy has little CC, skip Unstoppable. Own it before you rely on a channelled ult into heavy CC, pop it before you start channelling, and channel from a spot that sees enemies without exposing you; pop it while your team takes the mid-boss crystal.
- **Reason**: being CC'd and killed late is catastrophic; a kidnapped carry means the team fights without its damage; games are won and lost at the mid-boss crystal. Two sources call skipping it their biggest mistake of a match. CC cancels the channel and you can't activate items mid-channel (Humble Pendant).
- **Checkable facts**: Unstoppable immune to Stun/Silence/Sleep/Root/Disarm, 5.5 s, 60 s cd, passive 25% debuff resist, 6,400, builds from Debuff Reducer: matches (`out/items.md`); it also nullifies slows: our page adds this (`removal_and_immunity.md`); Storm Cloud only hits enemies in line of sight: matches (`ontology/heroes/seven.md`); "no items mid-channel": not in our pages; "silence doesn't cancel an ult already in motion": not in our pages; "Unstoppable with Frenzy gives about 65% debuff resist" (stated as a guess): not in our pages.
- **Who says it**: widely repeated: 8 named creators (3 after 2026-11-26, 2 state a rank): AShires [yt-tqdUnJ0W9s4,
  yt-sbHLsjvtn-A], Chuckjoe/Joechuck [yt-GdJj4eTx-4I], Tinjus [yt-zHpRmHf_3Jo, yt-fYAnjrHmCJk], Tangerine
  [yt-zjnLopdtpdg], HERESY [optional-items], fineokay [yt-rFwmwQkhpl8, yt-zY3FIfvOQ2g], Humble Pendant
  [yt-7O_6-WAqi88], Rgpenguin [yt-UcfJFweSrWo].
- **Who disagrees**: AShires [ashires-counters]: against one hero's CC, Indomitable is the 1v1 pick; Unstoppable only when more than one enemy calls for it. purplebunz [yt-ww1W4N6_tsU]: not on a low-sustain hero (next principle).

### Indomitable over Unstoppable against CC you can't react to
- **Principle**: when the enemy CC is instant or hard to read (hooks, swaps, sleep combos, Cursed Relic), take Indomitable rather than Unstoppable. The same on a hero with little sustain.
- **Reason**: Unstoppable must be pressed before the CC lands and can't be cast while stunned; Indomitable triggers on its own. CC immunity is useless if you die during it, while Indomitable adds bullet and spirit resist and a one-time save (purplebunz).
- **Checkable facts**: Unstoppable can't be cast while stunned or slept: matches; Indomitable cleanses Sleep and Stun, but not Curse: matches (`removal_and_immunity.md`), so Cursed Relic in the commenter's list: differs; Indomitable 10% bullet and spirit resist, barrier 325 + 2.0 x spirit power: matches (`out/items.md`); "about 800 with Boundless": not checked (depends on spirit power).
- **Who says it**: some: 3 named creators (0 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1 thread):
  Reddit user [rd-1y76i38], AShires [ashires-counters], counter-video author [counter-video], purplebunz
  [yt-ww1W4N6_tsU].
- **Who disagrees**: HERESY [optional-items]: Indomitable is "ill advised" on channel-ult heroes (Seven, Dynamo); Unstoppable is near-core there.

### Counterspell for a telegraphed, fight-deciding ability
- **Principle**: when an enemy ult or pick tool will be in every fight and is telegraphed (a slam, a hook, a lasso), decide on Counterspell early, even in the loading screen.
- **Reason**: one parry blocks the fight-deciding ability, on about half Dispel's cooldown, and a successful parry also heals and gives spirit power and move speed; it works best on abilities you see coming (Lash, Billy, Abrams ults, visible grenades) (fineokay). It is skill-gated: new players forget to use it (Paz).
- **Checkable facts**: Counterspell 0.8 s, 23 s cd vs Dispel 52 s: matches; parry heals 150, +20 spirit power, +1.75 m move speed for 6 s: matches (`out/items.md`).
- **Who says it**: widely repeated: 6 named creators (2 after 2026-11-26, 1 state a rank) + 1 Reddit commenter (1
  thread): counter-video author [counter-video], reddit-counter-thread commenter [reddit-counter-thread c:pheednx],
  HERESY [optional-items], DuckFilms [yt-f4s_56MZ2H8], Paz [yt-X5KmzW3tbYI], fineokay [yt-zY3FIfvOQ2g], Nightlyy
  [yt-m2AAaMPxBAA].
- **Who disagrees**: reddit-counter-thread commenter [reddit-counter-thread c:phgvxil]: a good player delays the ult to play around Counterspell; Knockdown or Spirit Resilience cover more of the kit. zt0L [yt-potvERMntjI]: prefer Dispel. pot_dl [yt-J_4lqe2WleQ]: hard to get value from.

### Reactive Barrier against reliable CC that sets up a kill
- **Principle**: count enemy CC by how reliably it lands and whether they need it to kill you; against that, buy the cheap Reactive Barrier (under-bought) and put the rest into damage. Weigh ult CC less. Upgrade to Indomitable against pick heroes whose burst follows a hook, charge or dagger (fineokay).
- **Reason**: the barrier lands exactly when the combo starts; ult CC is on long, unreliable cooldowns; the threat closest to you is the one that can combo you. Indomitable cleanses the first hard CC, so the pick fails.
- **Checkable facts**: Reactive Barrier 1,600, 55 s cooldown, upgrades to Indomitable: matches; Indomitable 10% bullet and spirit resist: matches; "the only barrier that scales with spirit power": differs (Indomitable's barrier also scales, `out/items.md`).
- **Who says it**: widely repeated: 6 named creators (2 after 2026-11-26, 1 state a rank): Midknight
  [itemize-video], AVG [yt-wQCYfKbIkW4], Paz [yt-X5KmzW3tbYI], counter-video author [counter-video], fineokay
  [yt-zY3FIfvOQ2g], Nightlyy [yt-wXBAL_3rMNw] (Reactive Barrier against stun-heavy lanes).
- **Who disagrees**: Paz's row notes a view that Reactive Barrier against Seven or Holliday is "a crutch".

### Supports: carry a save for picked teammates
- **Principle**: against hooks, lassos and hold-in-place ults, a support takes Rescue Beam (or Divine Barrier) rather than more healing; Warp Stone escapes after a displacement.
- **Reason**: Rescue Beam pulls a teammate out even mid-combo; pulling an ally from Mo & Krill's ult drags Mo toward your team and cancels it; Healing Nova is only healing.
- **Checkable facts**: Rescue Beam heals 20% max HP, one pull, 35 m, 3,200: matches (`out/items.md`); pulling a stunned ally: not in our pages.
- **Who says it**: widely repeated: 5 named creators (1 after 2026-11-26, 2 state a rank): DuckFilms
  [yt-f4s_56MZ2H8], Paz [yt-X5KmzW3tbYI], HERESY [optional-items], AShires [ashires-counters], fineokay
  [yt-zY3FIfvOQ2g] (Rescue Beam against Bebop hook and Mo & Krill ult).
- **Who disagrees**: none found.

### Supports: Divine Barrier cleanses the debuff on your carry
- **Principle**: a support playing around a carry buys Divine Barrier to strip the key debuff (anti-heal ult, disables, Curse) off them; it can come before more spirit power. Against debuff ultimates (Pocket's ult) it is the cleanse to own; buy it sooner rather than later.
- **Reason**: cleansing the carry's debuff can decide the fight, and the barrier on top makes it a near-certain save. Sources call it the only item that removes Pocket's ult (JBWestside: apart from a perfectly timed Counterspell).
- **Checkable facts**: barrier 600, removes all non-stun debuffs, cooldown halved on allies (55 s, so about 27 s): matches (`out/items.md`); removes ultimate debuffs, and is the only item on our list that does (the others are hero abilities): matches (`removal_and_immunity.md`, from the wiki); Counterspell parrying Pocket's ult: not in our pages.
- **Who says it**: widely repeated: 9 named creators (3 after 2026-11-26, 2 state a rank): Deadlock Aura 2bStron9er
  [yt-7zxDcfTBLOI], Shyerow [yt-uomBmXDOpNM], Dreamer [yt-QpUUlNRkZMM], Xhitoman [yt--lEyasEsFZg], Paz
  [yt-X5KmzW3tbYI], AShires [ashires-counters], fineokay [yt-zY3FIfvOQ2g], purplebunz [yt-ww1W4N6_tsU], JBWestside
  [yt-1b4gSpJqEzI].
- **Who disagrees**: none found.

### Hold your answer for the ability that decides the fight
- **Principle**: don't spend your cleanse, invulnerability or reactive ability on the first harmless stun; hold it for the enemy's win condition and play on prediction.
- **Reason**: a stun that can't kill you is not worth the cooldown; if the only way you lose is their big ult, cancelling it is the best use of your key cooldown.
- **Checkable facts**: Dispel can't remove ultimate effects: matches; AShires' "it still gives the HP": differs (the heal only comes if something was removed, `out/items.md`).
- **Who says it**: some: 3 named creators (1 after 2026-11-26, 2 state a rank): AShires [yt-tqdUnJ0W9s4], Dreamer
  [yt-QpUUlNRkZMM], Cac2510_ [yt-kr7A_AvsYgQ].
- **Who disagrees**: none found.

### Most heroes need one of the anti-CC trio, rarely all three
- **Principle**: build one of Dispel Magic, Counterspell, Warp Stone. Warp Stone when the comp doesn't push you to the other two and has gun damage; Stamina Mastery only when the enemy has few movement disables.
- **Reason**: they overlap (cleanse, parry, dodge) and each takes a core slot; Warp Stone also closes gaps.
- **Checkable facts**: all three 3,200: matches; Warp Stone 11 m, 30% bullet resist 6 s, 16 s: matches; Stamina Mastery +2 stamina, no resists: matches (`out/items.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): HERESY [optional-items].
- **Who disagrees**: none found.

### Warp Stone to escape silences and lingering zones (new in Run 5)
- **Principle**: if you must escape often, or keep getting silenced or caught in a lingering zone (Haze ult, Violet's ult threshold), Warp Stone is the escape; it also works to initiate into gun heroes.
- **Reason**: an item active still works while you are silenced (fineokay); teleporting round a corner breaks Haze's line of sight or skips the damaging threshold; its bullet resist cuts damage as you jump in.
- **Checkable facts**: 11 m teleport, 30% bullet resist for 6 s, 16 s cooldown: matches (`out/items.md`); "usable while silenced": differs: our page heads Silence as "abilities and items disabled" (`effects.md`).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank): fineokay [yt-zY3FIfvOQ2g], Nightlyy
  [yt-m2AAaMPxBAA].
- **Who disagrees**: none found.

### Don't rely on a channelled ult to escape into stuns (new in Run 5)
- **Principle**: if your only escape is a channelled or cast-time ultimate, don't count on it against heroes with stuns or sleeps (Ivy).
- **Reason**: they interrupt you during the cast and you lose the ult.
- **Checkable facts**: a stun interrupts a channel: matches ([inferred] in `channels_and_interrupts.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): Vezdav [yt-10KR0H9Ef8g]
  (claims top 1 Rat King).
- **Who disagrees**: none found.

### Knock-ups are answered by position, not items
- **Principle**: against knock-ups, play around them positionally rather than expecting anti-CC to help.
- **Reason**: knock-ups can't be cleansed and aren't shortened by debuff resist.
- **Checkable facts**: whether knock-ups are cleansable or blocked by Unstoppable: not in our pages (`removal_and_immunity.md` lists it as open); Rat King ult knock-up +35%: not in our pages.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): HERESY [yt-l5wKOegakd4].
- **Who disagrees**: none found.

### Bank stamina against stamina-drain lockdowns
- **Principle**: against a catch that first burns your stamina (Warden's flask then Binding Word), keep two bars in reserve and travel with stamina-free movement (slides, wall jumps). When that hero is missing from the map, don't walk alone into unseen areas; "just play back and keep your distance" is not enough against a creeping Warden (Teetwo).
- **Reason**: with stamina banked you can dash out the moment they commit; mobile heroes escape with dashes and jumps, and stamina drain plus slows and a cage leave them unable to move.
- **Checkable facts**: Alchemical Flask T1 removes 1 stamina on hit, Binding Word T3 silences: matches (`ontology/heroes/warden.md`); Warden's health pool "second largest at max boons": not in our pages.
- **Who says it**: some: 2 named creators (2 after 2026-11-26, 1 state a rank): Daniel Kapadia [yt-bTmz73FkXN0],
  Teetwo [yt-VEw--wlarxM].
- **Who disagrees**: none found.

## You keep dying to one hero or one damage type
**How to recognise it**: one enemy has far more kills or souls than the rest, or your deaths come from the same hero or damage type (death recap). No source gives a kill or soul threshold.

### Counter what is actually killing you, weighted by who is fed
- **Principle**: stop saving for damage and buy the one item that answers the hero who keeps killing you (Metal Skin against a fed gun diver), or swap your vitality to the damage type killing you. Do it once the threat really reaches you; until then greed, and avoid their side of the map.
- **Reason**: a counter only pays against enemies who decide fights; souls on a counter are souls not on your power, so it must beat a much stronger or more impactful enemy (GuyWitaMustache); timing matters (Reddit user). A counter bought early against a hero you never meet only delays your power items (Daniway); one counter of about 3.2k can decide whether you die, and an active you never press is wasted (Nightlyy). In a bad lane, a counter the build doesn't list (Spirit Shielding instead of the usual vitality item) can change the game (Reddit user rd-1yfzvob).
- **Checkable facts**: Cursed Relic removes non-ult buffs, so it can strip Metal Skin: matches (`out/items.md`), "the only thing that can": not in our pages; Dispel Magic purges every non-ultimate negative effect: matches (`removal_and_immunity.md`); typical counter "about 3.2k": matches the T3 price (`out/items.md`).
- **Who says it**: widely repeated: 12 named creators (7 after 2026-11-26, 3 state a rank) + 3 Reddit commenters (3
  threads): BasimZB [yt-1pnA523Or_w], Midknight [itemize-video], AVG [yt-wQCYfKbIkW4], counter-video author
  [counter-video], GuyWitaMustache [counter-guywita], POSHYPOP [yt-nkpDMW4bi9Y], Ecoest [yt-QIy7P1Y4jOI], pot_dl
  [yt-J_4lqe2WleQ], Eskay [yt-mOyPbucB8NI], rd-1yemlsy commenter [rd-1yemlsy c:19trfyrexecio], Reddit user
  [rd-1y9vh6e], Daniway [yt-o6LRaHE_ZUI], Sensu [yt-if_CTS0gfOA] (no reason: check what kills you; spirit resist or
  Dispel), Reddit user [rd-1yfzvob c:19ttlaheh3z5t], Nightlyy [yt-m2AAaMPxBAA].
- **Who disagrees**: DuckFilms [yt-f4s_56MZ2H8]: don't buy a counter for a single enemy unless it is cheap.

### Don't stack a second item against the same threat
- **Principle**: one item solves one threat; a second resist or counter against the same hero adds little.
- **Reason**: resists combine multiplicatively, so stacking gives less than the sum (ten 10% items give about 65%).
- **Checkable facts**: resist stacking is multiplicative, settled from the wiki (`ontology/mechanics/wiki_lookups.md` section 2, `damage_and_stacking.md`); ten 10% items give 1 - 0.9^10 = 65%, so the figure holds.
- **Who says it**: some: 3 named creators (3 after 2026-11-26, 1 state a rank): pot_dl [yt-J_4lqe2WleQ], Midknight
  [yt-3vrr5wzCAbQ], WhichWireDL [yt-7LJTu0xNcIw].
- **Who disagrees**: GuyWitaMustache [counter-guywita]: buy several defensive items if needed.

### Hard counters and shutdowns over soft resists (new in Run 5)
- **Principle**: when one ability, debuff or hero keeps killing you, prefer a hard counter that fully negates it (Counterspell, Dispel Magic, Metal Skin, Ethereal Shift) or a tool that shuts the enemy down (Disarming Hex, silences, Silencer, Inhibitor) over a resist.
- **Reason**: resists are soft counters that only lower the enemy's effectiveness overall; a hard counter removes the specific threat. Much of the game's damage is debuff-based, and Dispel also gives spirit resist.
- **Checkable facts**: Dispel Magic 10% spirit resist: matches (`out/items.md`, `removal_and_immunity.md`).
- **Who says it**: Reddit only: no named creator + 3 Reddit commenters (1 thread): Reddit user [rd-1xvh603
  c:19slqhhxohxuq], Reddit user [rd-1xvh603 c:19sl8dh2nftep], Reddit user [rd-1xvh603 c:19sl7irs5wdk0].
- **Who disagrees**: none found.

## Very tanky or high-HP enemies
**How to recognise it**: big health bars, several vitality items, or resist items stacked across the enemy rows (BasimZB's example: four enemies with Battle Vest). No source gives an HP number except examples.

### Shred their resists or ignore them
- **Principle**: against stacked resist, buy shred (Weakening into Crippling Headshot, Spirit Rend) or resist-ignoring damage (Armor Piercer against bullet resist, Plated Armor or Metal Skin).
- **Reason**: the same shred is a bigger percentage gain against a high-resist target; team-wide shred helps every teammate shooting them, a self-only amp does not (WhichWireDL).
- **Checkable facts**: Weakening Headshot -12% 12 s; Crippling Headshot -16% bullet and spirit; Armor Piercer 60% chance to ignore bullet resist; Spirit Rend -7% per stack: all match (`out/items.md`); Midknight's shred arithmetic (50% resist to 34%): not in our pages (`formulas.md` 3.3: shred model unknown).
- **Who says it**: widely repeated: 8 named creators (6 after 2026-11-26, 1 state a rank): DuckFilms
  [yt-f4s_56MZ2H8], Midknight [yt--KOAn9KF2ls], BasimZB [yt-1pnA523Or_w, yt-ZuDZghmBX54], Tinjus [yt-fYAnjrHmCJk],
  fineokay [yt-rFwmwQkhpl8], Xhitoman [yt--lEyasEsFZg], Hitscan [yt-UDgvtNz5TdU], WhichWireDL [yt-7LJTu0xNcIw].
- **Who disagrees**: none found.

### Pivot your damage type into stacked resist (new in Run 5)
- **Principle**: if you build spirit and the enemies all hold about 40%+ spirit resist and Spellbreaker, or are very tanky, pivot: to gun, Siphon Bullets or an amplifier like Escalating Exposure, not another 6.4k spirit damage item such as Mystic Reverb. On a flex hero, build the damage type your team lacks and keep a second option ready.
- **Reason**: against high resist, more raw damage of that type adds little for its price; a team with one damage type lets the enemy stack one resist against everyone.
- **Checkable facts**: Mystic Reverb 6,400: matches (`out/items.md`); the 40% threshold: not in our pages.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Nightlyy [yt-m2AAaMPxBAA].
- **Who disagrees**: none found; compare "Shred their resists" above, which answers the same state with shred.

### Percent-health damage against big pools
- **Principle**: against high-HP heroes use damage that scales with their health (Toxic Bullets, Tankbuster, Decay) and Siphon Bullets; move Siphon earlier when several enemies are big.
- **Reason**: flat damage barely dents a huge pool; Siphon steals max HP, heals you and shrinks the next barrier.
- **Checkable facts**: Toxic Bullets 1.9% max HP per s, Siphon 2.5% max HP per hit for 17 s: matches; Tankbuster 7.5% "max health": differs (current health, so it weakens as they drop; `out/items.md`); Spirit Burn as a %-health item (Xhitoman): differs (flat DoT); Tankbuster not helped by cooldown reduction: not in our pages.
- **Who says it**: widely repeated: 8 named creators (4 after 2026-11-26, 1 state a rank): Paz [yt-X5KmzW3tbYI],
  Xhitoman [yt--lEyasEsFZg], AndrewChicken [one-counter-each], pot_dl [yt-_vn3iy98W3Q], Tinjus [yt-fYAnjrHmCJk],
  SpookiShow [yt-Mb5HddaRRxU], DuckFilms [yt-f4s_56MZ2H8], Midknight [itemize-video].
- **Who disagrees**: Midknight [itemize-video]: Tankbuster gets better late; don't rush it because it looks big on end-game scoreboards.

### Don't pour team-fight damage into the giant
- **Principle**: unless there is nothing else to shoot, kill the other enemies first; a tank who has used its ult can be ignored.
- **Reason**: flat damage barely moves the giant pool; a hero whose value is its ult is "one and done" after it.
- **Checkable facts**: Mo & Krill about 6,000 HP late: not in our pages.
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 1 state a rank): Paz [yt-X5KmzW3tbYI], HERESY
  [think-eternus-heresy].
- **Who disagrees**: HERESY's row notes Deadlock Bible (row R12-98, another group) says focus the closest high-damage hero.

## Very mobile enemies, divers and fliers
**How to recognise it**: enemy picks whose safety or engage is a dash, teleport, grapple or flight (Lash, Vindicta, Grey Talon, Mina, Wraith, Apollo, Calico, Shiv, Deadman Danny, Kelvin); assassins who hunt isolated targets (Drifter, Haze, Calico). No source gives a count.

### Slowing Hex is the default anti-mobility buy
- **Principle**: against heroes whose engage or escape is a movement ability, buy Slowing Hex early; it is the most flexible offensive counter and rarely a bad buy. Disarming Hex is better against heroes who move with their gun.
- **Reason**: it locks them out of the movement that keeps them alive, so they can't engage or escape; if they answer with Dispel Magic they paid more for the counter than you did, and your team gains.
- **Checkable facts**: Slowing Hex 1,600, 16% slow, -26% dash, silences movement items and abilities, raises gravity, 3.5 s, 29 s cd: matches (`out/items.md`); Paz's "Dispel Magic 1,600": differs (3,200).
- **Who says it**: widely repeated: 11 named creators (6 after 2026-11-26, 1 state a rank) + 2 Reddit commenters (2
  threads): DuckFilms [yt-f4s_56MZ2H8], Paz [yt-X5KmzW3tbYI], POSHYPOP [yt-kpXw-CsLp2o], Xhitoman [yt--lEyasEsFZg],
  Midknight [itemize-video], counter-video author [counter-video], Ecoest [yt-QIy7P1Y4jOI], GuyWitaMustache
  [counter-guywita], Reddit user [rd-1ygt0en], reddit-counter-thread commenter [reddit-counter-thread c:phfvlaa],
  Nightlyy [yt-m2AAaMPxBAA] (offensive counters to trap and pick movement heroes), lukas [yt-MRKAc138ry8] (Slowing
  Hex to kill a fed Mina early), JBWestside [yt-1b4gSpJqEzI] (supports buy the team's utility actives).
- **Who disagrees**: reddit-counter-thread commenter [reddit-counter-thread c:phfm14a] (no reason): every Slowing Hex recommendation should be Slowing Bullets.

### Ground the fliers and fight them indoors
- **Principle**: against fliers and airborne ults, Knockdown or Phantom Strike pulls them down; fight them in enclosed spaces. (Against bounce or area heroes do the opposite and avoid tight rooms.)
- **Reason**: Knockdown's stun is longer on airborne targets and grounding stops the flight or channel; fliers want open sky, indoors half their kit is weak.
- **Checkable facts**: Knockdown 0.5 s stun after 2 s, longer vs airborne, raises gravity, 3,200: matches; Phantom Strike teleports to the target, pulls to the ground and disarms, 35 s cooldown: matches (`out/items.md`); Kelvin falling off his ice path when stunned, Arctic Beam uptime: not in our pages; indoor weakness: not in our pages.
- **Who says it**: widely repeated: 11 named creators (5 after 2026-11-26, 0 state a rank): DuckFilms
  [yt-f4s_56MZ2H8], HERESY [yt-l5wKOegakd4], Xhitoman [yt--lEyasEsFZg], counter-video author [counter-video],
  AndrewChicken [one-counter-each], Ecoest [yt-QIy7P1Y4jOI], Deadlock Aura 2bStron9er [yt-7zxDcfTBLOI], fineokay
  [yt-zY3FIfvOQ2g] (Phantom Strike against Vindicta, Lash, Celeste, Holliday), purplebunz [yt-ww1W4N6_tsU] (Phantom
  Strike), Nightlyy [yt-m2AAaMPxBAA] (Knockdown, better Phantom Strike), Teetwo [yt-VEw--wlarxM] (Knockdown into an
  airborne comp, no reason).
- **Who disagrees**: see next principle. Paz [yt-X5KmzW3tbYI]: Knockdown is weak against Deadman Danny and Grey Talon (they fly again, short duration).

### Knockdown is over-bought
- **Principle**: treat Knockdown as a last resort; Slowing Hex, Rusted Barrel or Disarming Hex, or Cursed Relic do the job better. HERESY: only on supports with direct CC to follow up.
- **Reason**: it is expensive, can't be rushed and has weak stats, so it delays your spike; it is only strong when it sets up your own skill shots.
- **Checkable facts**: Knockdown 3,200, 35 s cd, 2 s delay: matches (`out/items.md`); "a pretty terrible win rate": not in our pages.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank) + 2 Reddit commenters (1
  thread): Reddit user [rd-1yemlsy c:19tqswwmsiuoz], rd-1yemlsy commenter [rd-1yemlsy c:19trmk9b25zab], HERESY
  [optional-items].
- **Who disagrees**: Reddit user [rd-1yemlsy] (no reason): slots Knockdown most games for ganks on mobile heroes. The grounding principle above (7 authors).

### Freeze or slow squishy mobile heroes
- **Principle**: Arctic Blast (or Capacitor on a gun hero) is good value into mobile, squishy heroes that die to a burst, less so into heroes that don't.
- **Reason**: its value is catching and killing a mobile target; you must stand close to proc it.
- **Checkable facts**: Arctic Blast freezes 1 s then slows and freezes stamina regen, 6,400; Capacitor stops stamina and silences movement: matches (`out/items.md`).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank): pot_dl [yt-J_4lqe2WleQ], DuckFilms
  [yt-f4s_56MZ2H8].
- **Who disagrees**: none found.

### Buy a gap-closer when you can't catch them (new in Run 5)
- **Principle**: if your hero cannot close the gap on several mobile enemies (Vindicta, Grey Talon, Mina, Haze), buy a gap-closing mobility item (Warp Stone) before your next damage amplifier.
- **Reason**: without it he could not chase down the higher-mobility heroes (the source gives no further mechanics).
- **Checkable facts**: Warp Stone 11 m teleport, 16 s cooldown: matches (`out/items.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): FiveKWatts
  [yt-SaWE1oSOQwE].
- **Who disagrees**: none found.

### Bait the escape or defensive cooldown, then commit
- **Principle**: force out the enemy's escape, untargetable or CC cooldown first, then commit your burst or ult in the window; call teammates.
- **Reason**: with the escape down they can't leave; a defensive ability used in response wastes your ult; enemy CC pulls you out of a channel.
- **Checkable facts**: Mina's Sanguine Retreat 32 s base cooldown: matches (`ontology/heroes/mina.md`); Stone Form 3 s: not re-checked here.
- **Who says it**: widely repeated: 4 named creators (3 after 2026-11-26, 1 state a rank): dew [dew-macro], Paz
  [lane-guide-paz, yt-X5KmzW3tbYI], AndrewChicken [one-counter-each], MikeSwift [yt--k9wju_Q_pA].
- **Who disagrees**: none found.

### Against isolation assassins and pick comps, don't be alone
- **Principle**: move in twos or more; when marked, walk toward your team, not away; if several enemies are missing, assume they are coming and back off earlier; a slow carry farms carefully while enemies are unseen.
- **Reason**: these heroes are built to kill a lone or slightly separated target; a second player removes most of their potential, and long team fights favour you.
- **Checkable facts**: Drifter's kit rewarding isolated targets: not in our pages.
- **Who says it**: widely repeated: 5 named creators (3 after 2026-11-26, 0 state a rank) + 2 Reddit commenters (1
  thread): DuckFilms [yt-f4s_56MZ2H8], Xhitoman [yt--lEyasEsFZg], Reddit user, Reddit user [rd-1y6tja5],
  AndrewChicken [one-counter-each], Tinjus [yt-fYAnjrHmCJk], Rgpenguin [yt-UcfJFweSrWo] (a fed carry farming jungle
  alone with a big bag gets hunted at higher ranks; one death erased much of his lead).
- **Who disagrees**: none found.

### Don't take Fury Trance to chase jukers
- **Principle**: against heroes who parkour and juke, skip Fury Trance; Blood Tribute does the same job mid-late.
- **Reason**: losing stamina means you can't follow over a wall or round a corner; Blood Tribute's drain matters less later and it gives debuff resist and move speed.
- **Checkable facts**: Blood Tribute 50 HP/s, +35% debuff resist, +2 m move speed: matches (`out/items.md`); Fury Trance removing stamina: not in our pages.
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): Reddit user [rd-1yhc3om].
- **Who disagrees**: none found.

## Fragile enemies with no escape
**How to recognise it**: several enemy heroes are fragile or have no escape ability (examples Nurse Harrow (?), McGinnis), and you play a burst or pick hero. The source gives no threshold.

### As a pick hero, hunt the ones who can't run (new in Run 5)
- **Principle**: as an assassin (Haze), hunt isolated kills from their jungle instead of farming for long stretches; drop the gank without shame when the target escapes and you would be outnumbered.
- **Reason**: heroes with nowhere to run die easily to burst, and an assassin's lead comes from picks; staying after the target escapes is a 1vX.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): MikeSwift [yt-iWpbaSo3Ilw].
- **Who disagrees**: none found.

## Stealth and unseen enemies
**How to recognise it**: not readable from the scoreboard alone. The sources' cue is your lane's troopers dying fast with no enemy visible, or several enemies missing from the map.

### Read unseen clears from your troopers
- **Principle**: watch how fast your lane's troopers die; if they vanish with nobody visible, someone is there.
- **Reason**: an enemy clearing with spirit damage is not revealed on the map.
- **Checkable facts**: spirit clears not revealing the clearer: not in our pages.
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): Reddit user [rd-1yik0a9].
- **Who disagrees**: none found.

## Big ultimates: channelled, AoE and zones
**How to recognise it**: enemy picks with channelled ults (Seven, Dynamo, Mo & Krill, Lash, Bebop, Nurse Harrow, Kelvin) or AoE team-fight ults (Kelvin dome, Paradox, Violet, Rat King); the ult-ready icon under each portrait.

### Bring an interrupt for channelled ults
- **Principle**: buy Knockdown or keep stuns ready to cancel channelled ults; use Cursed Relic instead if the ulting hero holds Unstoppable or Counterspell.
- **Reason**: a stun cancels the channel and wipes out the souls they put into the ult; it forces them to buy Unstoppable.
- **Checkable facts**: Storm Cloud 7 s, Singularity 2.75 s, Combo 2.4 s, Death Slam 2.3 s channels: matches; a stun interrupts: matches ([inferred] in `channels_and_interrupts.md`); Xhitoman's "silence" as an interrupt: differs (Silence Wave does not interrupt channels); some ults (Doorman Hotel Guest) make the caster Unstoppable: matches; Rat King stunned before placing his banner loses it to cooldown: not in our pages.
- **Who says it**: widely repeated: 4 named creators (2 after 2026-11-26, 0 state a rank): DuckFilms
  [yt-f4s_56MZ2H8], Paz [yt-X5KmzW3tbYI], Deadlock Aura 2bStron9er [yt-7zxDcfTBLOI], Xhitoman [yt--lEyasEsFZg].
- **Who disagrees**: HERESY [optional-items]: Knockdown as a pure counter is out-competed by Slowing Hex or Cursed Relic. Our page notes several ults refund cooldown when interrupted (Paige, Rem, Venator, Graves, Violet).

### Respect an ult that is up; fight when it is down
- **Principle**: don't take 1v1s or drop low near a hero whose decisive ult is ready (check before approaching; stay away unless you can silence or curse them); before an objective find that hero and kill them or force the ult, even at the risk of dying; commit when key enemy ults are down (take the rift fight right after they spend them) and when you have yours and they don't.
- **Reason**: pick heroes go hunting as soon as the ult is up; an ult is down for a long time, so the window is real even when slightly behind; low HP is only a short window because waves bring heals. Removing the ult holder takes the fight-winning ult out of the next fight (MikeSwift); an engage is safe only when the enemy's tool for punishing it is down and your damage is high enough (GlutenSnake).
- **Checkable facts**: waves every 30 s until 20:00: matches (`macro.md`); ultimate at about 4K souls: not in our pages; ult-ready shown as an eye icon under the hero (Tangerine): not in our pages.
- **Who says it**: widely repeated: 12 named creators (5 after 2026-11-26, 5 state a rank): DuckFilms
  [yt-f4s_56MZ2H8], Paz [yt-X5KmzW3tbYI], Tinjus [yt-zHpRmHf_3Jo], POSHYPOP [yt-nkpDMW4bi9Y], connorDMG
  [yt-RBHxNcSuyew], fineokay [yt-rFwmwQkhpl8], Metro Deadlock [yt-cvj2B44dt10], MikeSwift [yt-iWpbaSo3Ilw],
  Tangerine [yt-QyTYqL7dbdI], Rgpenguin [yt-UcfJFweSrWo], cosmetical [yt-_IM6qho1sYk], GlutenSnake
  [yt-30lXEC9NgJ8].
- **Who disagrees**: none found.

### Spread out against AoE and bounce damage
- **Principle**: keep spacing between teammates and away from creeps; as a squishy hero facing AoE ults while even, fight slower from range or height, wait for them to commit, and avoid narrow corridors.
- **Reason**: bounce and AoE get full value from clustered targets; AoE comps want you grouped in tight spaces.
- **Checkable facts**: none checked.
- **Who says it**: widely repeated: 4 named creators (3 after 2026-11-26, 0 state a rank): DuckFilms
  [yt-f4s_56MZ2H8], pot_dl [yt-J_4lqe2WleQ], Paz [yt-X5KmzW3tbYI], Xhitoman [yt--lEyasEsFZg].
- **Who disagrees**: none found.

### Fight outside the enemy's zones
- **Principle**: never fight inside an enemy team-buffing zone; leave and re-engage outside. Against ground-effect damage, fight from the air or high ground.
- **Reason**: the zone hands their team large buffs; ground effects act on the ground.
- **Checkable facts**: none checked.
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank): Xhitoman [yt--lEyasEsFZg],
  AndrewChicken [one-counter-each].
- **Who disagrees**: none found.

### Wait out a powered-up or counter stance
- **Principle**: don't fight an enemy in a timed power state (full stacks, rage, wolf form), and stop shooting into a riposte; kite, let it expire, then trade.
- **Reason**: the state is a big temporary damage bonus; a counter stance only punishes damage it receives and is then on a long cooldown.
- **Checkable facts**: Pocket's "about 40%" bonus: not in our pages.
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1 thread):
  DuckFilms [yt-f4s_56MZ2H8], Reddit user [rd-1yhv7mh], Xhitoman [yt--lEyasEsFZg].
- **Who disagrees**: none found.

## Enemy holds the answers: cleanses, Cheat Death, defensive items
**How to recognise it**: enemy item rows show Dispel Magic, Counterspell, Indomitable, Unstoppable, Cheat Death, Plated Armor, Spellbreaker, Witchmail or Juggernaut; or heroes that habitually build them.

### Bring two disables, not one
- **Principle**: against a target who holds a cleanse or immunity, the team needs two copies of the disable (a second Slowing Hex, two Knockdowns), two different movement debuffs, or a tool they can't react to (Phantom Strike, Cursed Relic); chain them across teammates.
- **Reason**: one cleanse per cooldown absorbs the first disable, so a lone counter item is wasted unless followed up.
- **Checkable facts**: Indomitable cleanses one effect per cooldown: matches; Dispel 52 s cooldown: matches; Knockdown's 2 s delay is reactable: matches (`out/items.md`, `removal_and_immunity.md`).
- **Who says it**: widely repeated: 5 named creators (2 after 2026-11-26, 1 state a rank): Xhitoman
  [yt--lEyasEsFZg], Paz [yt-X5KmzW3tbYI], AShires [ashires-counters], AndrewChicken [one-counter-each], DuckFilms
  [yt-f4s_56MZ2H8].
- **Who disagrees**: none found.

### Bait their cleanse before you commit
- **Principle**: force out the enemy's Dispel or Divine Barrier with a lesser threat, then commit your anti-heal, DoTs and kill tools. Lead with cheap debuffs (slow, stamina drain) and hold the decisive lockdown (Warden's tier-3 cage) until the cleanse is spent.
- **Reason**: Dispel removes your debuffs and gives a burst heal; once spent nothing removes them; a lockdown thrown before the cleanse is wasted (Teetwo).
- **Checkable facts**: Dispel heals 250 when it removes something: matches; Binding Word T3 silences until the target escapes or is immobilized, and is on Dispel's removed list: matches (`ontology/heroes/warden.md`); whether Dispel removes Toxic Bullets: not in our pages (`healing_and_antiheal.md` lists it as unknown).
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1 thread):
  fatc_dl [yt-vN2POqkv0fk], Reddit user [rd-1ydnfbg], Teetwo [yt-VEw--wlarxM] (describing a pro scrim).
- **Who disagrees**: none found.

### Cursed Relic against Cheat Death, after it procs
- **Principle**: against a hero who buys Cheat Death, keep Cursed Relic ready, and curse only after Cheat Death has triggered.
- **Reason**: Curse shuts Cheat Death down and forces Unstoppable buys; cursing too early lets it proc afterwards.
- **Checkable facts**: Cursed Relic removes all non-ultimate buffs, 3.25 s, 55 s, 6,400: matches; that this removes Cheat Death's death immunity: not in our pages.
- **Who says it**: some: 2 named creators (1 after 2026-11-26, 0 state a rank): DuckFilms [yt-f4s_56MZ2H8], Tinjus
  [yt-zHpRmHf_3Jo].
- **Who disagrees**: none found.

### Know what Cursed Relic can't do, and check items before your ult
- **Principle**: an ally's Divine Barrier removes Curse; Curse does nothing to an Unstoppable target. Check enemy items on Tab before committing your ult.
- **Reason**: order of application decides who wins; an unseen Curse can cancel your ult.
- **Checkable facts**: Curse no longer dispels Unstoppable (2025-12-16): matches; Divine Barrier removes non-stun debuffs: matches (`removal_and_immunity.md`); passives (Plated Armor) surviving Curse: not in our pages.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 1 state a rank): AShires [ashires-counters,
  yt-tqdUnJ0W9s4].
- **Who disagrees**: none found.

### When several enemies own Dispel, don't build around one debuff
- **Principle**: if many enemies bought Dispel or other removal, drop a build centred on one removable debuff for one that keeps its value (tank items).
- **Reason**: the counter to that plan is cheap and common.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 0 state a rank): Rgpenguin [yt-Cw9C_NjaWPE].
- **Who disagrees**: none found.

### Enemy Plated Armor, Spellbreaker or Juggernaut have counterplay
- **Principle**: Plated Armor is mitigated by one tier-4 weapon item; against Spellbreaker use Escalating Exposure, or let a teammate pop it with spirit damage and shoot someone else. Against Juggernaut buy more fire rate; Debuff Reducer does not help.
- **Reason**: Spellbreaker only reduces the next big hit; fire rate scales better than a fire-rate cut, and debuff resist shortens a debuff, it doesn't weaken it.
- **Checkable facts**: Spellbreaker 9 s cooldown after a proc: matches; Debuff Reducer reduces duration: matches (`out/items.md`).
- **Who says it**: Reddit only: no named creator + 4 Reddit commenters (1 thread): Reddit user, Reddit user, Reddit
  user, Reddit user [rd-1yfw18w].
- **Who disagrees**: the thread's OP (per the rows) argued these items have no counterplay.

### Enemy Witchmail feeds on your spirit damage
- **Principle**: when an enemy has Witchmail, remember your heavy spirit hits refund their cooldowns.
- **Reason**: Witchmail cuts a random cooldown on each heavy spirit hit.
- **Checkable facts**: 4 s off a random ability per hit over 75: matches (`out/items.md`).
- **Who says it**: Reddit only: no named creator + 1 Reddit commenter (1 thread): reddit-counter-thread commenter
  [reddit-counter-thread c:phfm14a].
- **Who disagrees**: none found.

### Keep hitting a Metal Skin target with spirit on your bullets (new in Run 5)
- **Principle**: when an enemy pops Metal Skin in a fight, an imbue like Mercurial Magnum keeps your damage going: use the imbued ability and your bullets carry spirit damage through it.
- **Reason**: Metal Skin blocks bullets, but the bonus spirit damage Mercurial Magnum puts on bullets still lands.
- **Checkable facts**: Mercurial Magnum 6,400, bullets deal bonus spirit damage until your next reload: matches (`out/items.md`); spirit damage gets through Metal Skin: matches (`removal_and_immunity.md`).
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Jamesey [yt-OjS5-QKQJAY]
  (the speaker may be a voice-chat teammate).
- **Who disagrees**: none found.

### If nobody has bought your counter, build greedy
- **Principle**: if no enemy has the item that counters your hero, build greedily and bully; once a counter appears, stop pushing deep.
- **Reason**: unanswered strength should be cashed; with the counter present an unneeded push is just risk.
- **Checkable facts**: none.
- **Who says it**: single source: 1 named creator (1 after 2026-11-26, 1 state a rank): Nik Krajnc
  [yt-u_Sieyq31sQ].
- **Who disagrees**: none found.

## Summoners
**How to recognise it**: enemy picks whose damage comes from turrets, ghouls or helpers (McGinnis, Graves, Rem).

### Clear the summons with NPC damage
- **Principle**: Monster Rounds (or Cultist Sacrifice), and Ricochet on gun heroes, to clear summons fast; punch grouped summons; use high ground against summons that can't climb.
- **Reason**: the summons are the damage (or sustain), and killing them also pays souls.
- **Checkable facts**: Monster Rounds +25% weapon damage and +25% bullet resist vs NPCs, 800: matches (`out/items.md`); summons counting as NPCs: not in our pages (Midknight calls it unstable across patches).
- **Who says it**: widely repeated: 4 named creators (1 after 2026-11-26, 2 state a rank): DuckFilms
  [yt-f4s_56MZ2H8], AShires [ashires-counters], AndrewChicken [one-counter-each], Midknight [yt-3vrr5wzCAbQ].
- **Who disagrees**: AShires: Ricochet only fits gun heroes.

## Late scalers, farmers and split pushers
**How to recognise it**: from the draft, an enemy carry that is weak early and strong late (Seven, Wraith, Victor, Haze); souls level but their carries scale harder; an enemy alone in a side lane.

### Punish the scaler early
- **Principle**: read the carry's win condition from the draft; send gankers into their lane, invade and kill them while they farm the jungle. Even souls do not mean an even game if their carries scale harder.
- **Reason**: they need time and farm; every reset costs them minutes, and a fed carry can't be itemised against late.
- **Checkable facts**: none.
- **Who says it**: widely repeated: 4 named creators (2 after 2026-11-26, 0 state a rank) + 1 Reddit commenter (1
  thread): Paz [yt-X5KmzW3tbYI], AndrewChicken [one-counter-each], Reddit user [rd-1yemlsy], Chuckjoe/Joechuck
  [yt-cfkVK0JAH_0], Rgpenguin [yt-UcfJFweSrWo] (call the team to jump the enemy hyper carry in the jungle,
  repeatedly, to take his bags).
- **Who disagrees**: rd-1yemlsy commenter [rd-1yemlsy c:19trtqtev4p9f]: the gank plan fails against a carry with Magic Carpet and Unstoppable; the OP adds that after 10 minutes it is too late.

### Answer a split pusher by cutting his wave
- **Principle**: clear the trooper wave on his lane and otherwise ignore him; send a hero who can reposition or out-duel him.
- **Reason**: without his own troopers he does almost no damage to objectives.
- **Checkable facts**: none checked.
- **Who says it**: single source: 1 named creator (0 after 2026-11-26, 0 state a rank): Chuckjoe/Joechuck
  [yt-GdJj4eTx-4I].
- **Who disagrees**: none found.

### If they don't take camps, out-farm them
- **Principle**: in lobbies where the enemy leaves camps, take every camp and uncontested objectives while they deathball; out-farm their best killer. Prefer a carry with an escape.
- **Reason**: being a couple of tier-3 items ahead outweighs mechanics (stated for low-rank lobbies).
- **Checkable facts**: none.
- **Who says it**: Reddit only: no named creator + 2 Reddit commenters (1 thread): Reddit user, Reddit user
  [rd-1ybl839].
- **Who disagrees**: none found.
