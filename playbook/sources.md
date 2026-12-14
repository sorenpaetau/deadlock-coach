# Playbook sources

Defines the bracketed tags used at the end of heuristics in `itemization.md` and `counter_buying.md`.
Video tags name a section of the video, not a timestamp (the transcripts have none), e.g. `[itemize-video: spikes]`.
Reddit tags give comment ids, e.g. `[reddit-counter-thread c:phgw4zz]`.

## 1. Read so far

### `itemize-video`
- Title: "How to Itemize Correctly | Eternus Deadlock Guide" (title is from `ontology/playbook_seed.json`, deleted 2026-12-14 and in git history; the transcript file itself has none)
- Video id: `fg7HpLxL80A` (https://www.youtube.com/watch?v=fg7HpLxL80A)
- File: `sources/yt_fg7HpLxL80A_eternus_itemize.txt`
- Date: not stated in the source file. Transcript retrieved 2026-12-12 (per the seed file).
- Author and credibility: speaker introduces himself as Midnight, a Deadlock coach for a couple of years, "both as a professional coach and as an MM coach". The transcript states no personal rank. The title says "Eternus" but that is the guide's framing, not a claim about his rank.
- Section labels used: `shop basics`, `spikes`, `economy`, `counters`, `scaling`.
- Note: auto-captions, so hero and item names are sometimes misspelled.

### `counter-video`
- Title: not stated in the source file or in the repo. (Do not invent one.)
- Video id: `Zb82rYYumbY` (https://www.youtube.com/watch?v=Zb82rYYumbY), taken from the filename
- File: `sources/yt_Zb82rYYumbY_counter_buying.txt`
- Date: not stated.
- Author and credibility: not named in the transcript. The speaker uses first person ("my Ball Seven build", "my channel", nearing 100,000 subscribers) and says he plays Seven and Viscous. No rank stated.
- Section labels used: `early game`, `comp`, `roles`, `timing`, `anti-heal`, `fed carry`, `offensive`.
- Note: auto-captions.

### `reddit-counter-thread`
- Title: "Deadlock Counter Items & Hero Guide — Item, Laning and Gameplay Counters" (r/DeadlockTheGame)
- Post id: `1x8gsjh` (https://www.reddit.com/r/DeadlockTheGame/comments/1x8gsjh/)
- File: `sources/reddit_1x8gsjh_counter_items.json`
- Date: 2026-10-17 (post `created_utc` 1792260065). 237 upvotes, 40 comments reported; the file holds 14 top-level comments (more were not fetched).
- Author and credibility: post by a Reddit user [rd-1x8gsjh], who promotes his own counter-item helper site. No rank stated. Comment authors state no ranks either.
- Tag format: `c:<comment id>` points to a comment in the file, e.g. `c:phgw4zz`.

### Unmatched tags
These tags appear in the playbook files but match no file in `sources/`. They look like internal, non-source tags, listed here so the labels are defined:
- `game-files@6913`: appears to be the parsed game files (deadlock-data, build 6913), per `AGENTS.md`. Not in `sources/`.
- `eternus-25`: appears to be our own measurements from 25 Eternus ranked matches (300 players), per the note in `itemization.md`. Not in `sources/`; the data is in `data/` and `out/`.
- `build-adherence`: our own measurement, `data_tools/analyze_builds.py` -> `out/build_adherence.json` (both deleted 2026-12-14, in git history); the result is summarised in `logs/2026-12-12_day_one_measurements.md`. Not in `sources/`.

## 1b. Read in v2 (2026-12-12)

Used by `macro.md`, `heroes/*.md` and the "v2 additions" sections of `itemization.md` and `counter_buying.md`.
Raw files are in `data/sources/` (gitignored); the header block of each file is the authoritative metadata. All
videos are auto-captioned transcripts without timestamps, so tags may carry a section label
(`[dew-macro: farming]`). Reddit tags may carry comment ids (`[reddit-antiheal c:<id>]`). Claimed rank is what the
title, description or speaker says; none is verified. "Pre-patch" = published before the 2026-11-26 major patch.

| tag | title (short) | author | date | claimed rank | file | used in |
|---|---|---|---|---|---|---|
| `reddit-start-building` | How do i actually start building? | Reddit user (thread) | 2026-07-15, pre-patch | none by OP; an Ascendant commenter | reddit_1uwr4g4.md | itemization, counter_buying |
| `reddit-vs-celeste` | [Hero Counter Series #03] How do you actually play against Celeste? | Reddit user (thread) | 2026-09-27, pre-patch | none | reddit_1wrjxdn.md | heroes/celeste, counter_buying |
| `reddit-high-souls` | How to counter High souls players | Reddit user (thread) | 2026-12-03 | none (newer player) | reddit_1ybs84q.md | macro, counter_buying |
| `reddit-macro-not-counters` | A lot of the solutions to your problems is in the Macro and not Counter-buys. | Reddit user (thread) | 2026-12-06 | none by OP; commenters state Phantom/Oracle | reddit_1yemlsy.md | macro |
| `reddit-antiheal` | what can I do vs massive heals and tankiness? | Reddit user (thread) | 2026-12-08 | none | reddit_1yg2vzp.md | counter_buying |
| `counter-guywita` | An Eternus Guide to Counter Buying (YouTube KX5pU9tOuwQ) | GuyWitaMustache | 2026-10-23, pre-patch | Eternus (title) | yt_KX5pU9tOuwQ.md | counter_buying, itemization |
| `optional-items` | An Eternus' Guide to "Optional" Items (YouTube YinpOpNjpLg) | HERESY | 2026-09-11, pre-patch | Eternus (title) | yt_YinpOpNjpLg.md | itemization, counter_buying |
| `one-counter-each` | 1 Counter For EVERY Deadlock Hero (YouTube C3yn9SdVHZ8) | AndrewChicken | 2026-11-03, pre-patch | none (aimed at beginners) | yt_C3yn9SdVHZ8.md | counter_buying |
| `ashires-counters` | An e6's guide to counterbuying versus each character (YouTube Re9kWOCJXMY) | AShires | 2026-07-16, pre-patch | Eternus 6 (title) | yt_Re9kWOCJXMY.md | counter_buying |
| `dew-macro` | The Dewamoon Macro Rant Incident (YouTube AJzcfGaYM_U) | dew | 2026-12-09 | not stated (says he was the only Eternus in that lobby) | yt_AJzcfGaYM_U.md | macro |
| `ashires-macro` | Discussing macro and micro - Eternus commentated gameplay breakdown (YouTube ErBp-9ejeMQ) | AShires | 2026-10-20, pre-patch | Eternus (title) | yt_ErBp-9ejeMQ.md | macro |
| `lane-guide-paz` | The *NEW* COMPLETE DEADLOCK Lane Guide (YouTube SUuRYHAINtI) | Paz | 2026-11-06, pre-patch | not stated | yt_SUuRYHAINtI.md | macro |
| `farm-danscara` | I focused on ONLY farming for 10 games straight (YouTube TqcFz63lRVE) | Danscara | 2026-11-25, pre-patch | not stated (low MMR) | yt_TqcFz63lRVE.md | macro |
| `fight-or-farm-avg` | Rank #1 Player Teaches You When To Fight or Farm (YouTube W22HGdxs47I) | AVG | 2026-10-08, pre-patch | Rank #1 (title) | yt_W22HGdxs47I.md | macro |
| `think-eternus-heresy` | How to Think Like an Eternus on The New Patch (YouTube wjXSMp2RBiY) | HERESY | 2026-10-03, pre-patch ("new patch" = an older one) | Eternus (title) | yt_wjXSMp2RBiY.md | macro |
| `apollo-macro` | Rank #1 Apollo Eternus Guide EP3: Master Apollo's Macro (YouTube 5b_dVRfGRY8) | Cac2510_ Deadlock | 2026-11-22, pre-patch | Rank #1 Apollo (title) | yt_5b_dVRfGRY8.md | macro, heroes/apollo |
| `victor-fivek` | Deadlock Victor 70% Winrate Gameplay Breakdown (YouTube KjiN-iYmzuc) | FiveKWatts | 2026-09-22, pre-patch | not stated | yt_KjiN-iYmzuc.md | heroes/victor |
| `calico-deathy` | Into the mind of an Eternus Calico (YouTube 3k2qqBts5X0) | Deathy | unknown | Eternus Calico (title) | yt_3k2qqBts5X0.md | heroes/calico |
| `roaming-natan` | How (NOT) To Play Roaming Heroes, Eternus Calico Coaching (YouTube iMz1HzaSwow) | Natan | 2026-10-21, pre-patch | Eternus Calico (title) | yt_iMz1HzaSwow.md | heroes/calico |
| `holliday-midlock` | Holiday is Secretly Strong in Deadlock (Full Commentary) (YouTube 5zE-xoimj8g) | Midlock | 2026-05-18, pre-patch | not stated | yt_5zE-xoimj8g.md | heroes/holliday |
| `holliday-lomein` | LOMEIN DOMINATES WITH HOLLIDAY (YouTube OEOsUnyB0C0) | Deadlock The Goat (player: Lomein) | unknown | not stated | yt_OEOsUnyB0C0.md | heroes/holliday |
| `celeste-astrui` | DEADLOCK - Rank One Celeste Guide (ft. pinnkpawz) (YouTube YYt-cIIJ8Tc) | astrui | 2026-08-18, pre-patch | Rank One Celeste (title) | yt_YYt-cIIJ8Tc.md | heroes/celeste |
| `celeste-pinnk` | how rank one CELESTE carries on new deadlock patch (YouTube fVO6O0GKUeo) | pinnkpawz | 2026-10-03, pre-patch | rank one Celeste (title) | yt_fVO6O0GKUeo.md | heroes/celeste |
| `ivy-ashires` | Play Ivy like an Eternus - Rank 1 Ivy Spirit and Support guide (YouTube Fjj10RrvaJM) | AShires | 2026-08-07, pre-patch | Rank 1 Ivy / Eternus 6 (title, description) | yt_Fjj10RrvaJM.md | heroes/ivy |
| `mirage-zerggy` | ZERGGY DOMINATES AS MIRAGE ON NEW MAP (YouTube 5ibzcDgz_bI) | Cursed Apple POVs (player: Zerggy) | 2026-10-07, pre-patch | Eternus ranked match (title) | yt_5ibzcDgz_bI.md | heroes/mirage |

Notes: 22 of 25 are pre-patch or undated; only `dew-macro` and three Reddit threads post-date 2026-11-26. Candidates
1-12 in section 2 below have now all been read (items 1-7 and 8-12 correspond to tags above).

## 1c. Read in v2b (2026-12-12): written guides

Used by `heroes/{paige,infernus,drifter,warden,rem,bebop,rat-king,haze}.md` and the "v2b additions" section of
`macro.md`. Raw files are `data/sources/web_*.md` (gitignored), fetched in Run 3 (see `sources_fetched.md`); the header
block of each file is the authoritative metadata. No author states a rank. Written guides have no timestamps, so tags
carry no section label. "Pre-patch" = published before the 2026-11-26 major patch; a guide dated after it may still
carry older numbers (each hero page says where).

| tag | title (short) | author (site) | date | claimed rank | file | used in |
|---|---|---|---|---|---|---|
| `bible-laning` | Laning 101: win the first ten minutes | Deadlock Bible editorial team (deadlockbible.com) | 2026-11-30 | not stated | web_bible_guides-laning.md | macro |
| `bible-souls` | Souls, the shop and item tiers | Deadlock Bible editorial team | 2026-11-30 | not stated | web_bible_guides-souls.md | macro |
| `bible-objectives` | Taking objectives: Walkers, Shrines, Mid-Boss and the Patron | Deadlock Bible editorial team | 2026-11-30 | not stated | web_bible_guides-objectives.md | macro |
| `bible-teamfights` | Teamfights: roles, focus and cooldowns | Deadlock Bible editorial team | 2026-11-30 | not stated | web_bible_guides-teamfights.md | macro |
| `bible-waves` | Wave management: shoving, holding and timing your exit | Deadlock Bible editorial team | 2026-11-30 | not stated | web_bible_guides-wave-management.md | macro |
| `paige-dodge` | Best Paige Build & Guide (2026) | Dodge.gg Team (dodge.gg) | 2026-03-21, pre-patch | not stated | web_dodge_deadlock-news-paige-build-2026.md | heroes/paige (ability section describes a different kit; mostly unusable) |
| `paige-gamesgg` | Deadlock Paige Hero Guide: Best Builds, Abilities, and Tips | Abdalla (games.gg) | 2026-10-12, pre-patch | not stated | web_gamesgg_deadlock-guides-deadlock-paige-hero-guide.md | heroes/paige |
| `infernus-dodge` | Best Infernus Build & Guide (2026) | Dodge.gg Team | 2026-03-21, pre-patch | not stated | web_dodge_deadlock-news-infernus-build-2026.md | heroes/infernus |
| `infernus-gamesgg` | Infernus Deadlock Guide: Abilities, Upgrades and Best Items | Mostafa Salem (games.gg) | 2026-12-01 | not stated | web_gamesgg_deadlock-guides-infernus-deadlock-guide-abilities-upgrades-best-items.md | heroes/infernus |
| `drifter-dodge` | Best Drifter Build & Guide (2026) | Dodge.gg Team | 2026-03-21, pre-patch | not stated | web_dodge_deadlock-news-drifter-build-2026.md | heroes/drifter |
| `drifter-gamesgg` | Deadlock Drifter Guide: Best Builds, Abilities & Matchups | Abdalla (games.gg) | 2026-11-26 (patch day) | not stated | web_gamesgg_deadlock-guides-deadlock-drifter-guide.md | heroes/drifter |
| `warden-dodge` | Best Warden Build & Guide (2026) | Dodge.gg Team | 2026-03-21, pre-patch | not stated | web_dodge_deadlock-news-warden-build-2026.md | heroes/warden (ability section describes a different kit) |
| `warden-gamesgg` | Warden Deadlock Guide: Abilities, Upgrades and Best Items | Abdalla (games.gg) | 2026-12-01 | not stated | web_gamesgg_deadlock-guides-warden-deadlock-guide-abilities-upgrades-best-items.md | heroes/warden |
| `warden-dignitas` | It's Time to Change the World: a Deadlock Warden Guide | unknown (dignitas.gg) | 2025-01-05, pre-patch (very old) | not stated | web_dignitas_articles-it-s-time-to-change-the-world-a-deadlock-warden-guide.md | heroes/warden |
| `rem-dodge` | Best Rem Build & Guide (2026) | Dodge.gg Team | 2026-03-22, pre-patch | not stated | web_dodge_deadlock-news-rem-build-2026.md | heroes/rem |
| `rem-gamesgg` | Rem Guide: Best Builds, Abilities & Tips for Deadlock Support | Nuwel (games.gg) | 2026-11-16, pre-patch | not stated | web_gamesgg_deadlock-guides-deadlock-guide-mastering-rem.md | heroes/rem |
| `bebop-dodge` | Best Bebop Build & Guide (2026) | Dodge.gg Team | 2026-03-21, pre-patch | not stated | web_dodge_deadlock-news-bebop-build-2026.md | heroes/bebop |
| `bebop-gamesgg` | Deadlock Bebop Guide: Best Items, Synergies, and Counters | Abdalla (games.gg) | 2026-10-12, pre-patch | not stated | web_gamesgg_deadlock-guides-deadlock-bebop-guide.md | heroes/bebop |
| `ratking-gamesgg` | Deadlock Rat King Guide: Best Build, Abilities & Tips | Abdalla (games.gg) | 2026-11-26 (patch day) | not stated | web_gamesgg_deadlock-guides-deadlock-rat-king-guide.md | heroes/rat-king |
| `ratking-powerup` | Deadlock Rat King Guide: Best Build, Abilities, Tips and More | Emily-Maisy Milburn (powerupgaming.co.uk) | 2026-10-08, pre-patch | not stated | web_powerup_2026-10-08-deadlock-rat-king-guide-best-build-abilities-tips-and-more.md | heroes/rat-king |
| `haze-dodge` | Best Haze Build & Guide (2026) | Dodge.gg Team | 2026-03-21, pre-patch | not stated | web_dodge_deadlock-news-haze-build-2026.md | heroes/haze |
| `haze-gamesgg` | Deadlock Haze Guide: Best Build, Abilities & Counters | Abdalla (games.gg) | 2026-10-12, pre-patch | not stated | web_gamesgg_deadlock-guides-deadlock-haze-guide.md | heroes/haze |

Notes: dodge.gg pages are data-driven build lists, often generic, and at least two (Paige, Warden) describe ability
kits that do not match the game files; trust their item lists as build lists only. games.gg win/pick-rate tables are
all-rank stats, kept only as bare recommendations.

## 2. Candidates to read next

Found by web search only. Nothing below has been fetched or read. "Rank" is only what the search snippet showed (title or description); verify before trusting.

### YouTube
1. "An Eternus' Guide to \"Optional\" Items" (HERESY), 2026-09-11. https://www.youtube.com/watch?v=YinpOpNjpLg
   Per-item breakdown of the optional items in every top build (Dispel Magic, Counterspell, Metal Skin, Unstoppable, Knockdown...) with chapters. Rank: Eternus per title.
2. "An Eternus Guide to Counter Buying" (GuyWitaMustache), 2026-10-23. https://www.youtube.com/watch?v=KX5pU9tOuwQ
   A second top-rank take on counter-buying to compare against `counter-video`. Rank: Eternus per title.
3. "An e6's guide to counterbuying versus each character" (AShires), 2026-07-16. https://www.youtube.com/watch?v=Re9kWOCJXMY
   Hero-by-hero counter-buy list from an Eternus 6 player; good source for hero-specific counters. 511K views.
4. "How to Think Like an Eternus on The New Patch | Educational Commentary" (HERESY), 2026-10-03. https://www.youtube.com/watch?v=wjXSMp2RBiY
   Decision-making commentary after a patch, including thinking through enemy comps. Rank: Eternus per title.
5. "Play Ivy like an Eternus - Rank 1 Ivy Spirit and Support guide" (AShires), 2026-08-07. https://www.youtube.com/watch?v=Fjj10RrvaJM
   Hero guide with a "Builds and items" section (6:40) and item choices by game phase. Rank 1 Ivy per title.
6. "ZERGGY DOMINATES AS MIRAGE ON NEW MAP | DEADLOCK ETERNUS RANKED" (Cursed Apple POVs), 2026-10-07. https://www.youtube.com/watch?v=5ibzcDgz_bI
   Real Eternus match VOD with a "Hero build and itemization" chapter (4:50); useful for the "pro games" layer. Description lists Eternus rank and a build id.
7. "1 Counter For EVERY Deadlock Hero" (AndrewChicken), 2026-11-03. https://www.youtube.com/watch?v=C3yn9SdVHZ8
   One counter per hero, recent. Aimed at beginners and intermediates and no rank stated, so lower weight.

### Reddit (r/DeadlockTheGame)
8. "How do i actually start building?", 2026-07-15. https://www.reddit.com/r/DeadlockTheGame/comments/1uwr4g4/how_do_i_actually_start_building
   Comments mention Eternus and Ascendant players saying counter-buying matters more than building from scratch.
9. "what can I do vs massive heals and tankiness?", 2026-12-08. https://www.reddit.com/r/DeadlockTheGame/comments/1yg2vzp
   Current anti-heal item list (Healbane, Toxic Bullets, Decay, Inhibitor) and numbers, to check against our anti-heal section.
10. "A lot of the solutions to your problems is in the Macro and not Counter-buys.", 2026-12-06. https://www.reddit.com/r/DeadlockTheGame/comments/1yemlsy
    A counterpoint on over-counter-buying (slot 1-2 counters, keep damage spikes).
11. "How to counter High souls players", 2026-12-03. https://www.reddit.com/r/DeadlockTheGame/comments/1ybs84q
    Short thread on counter-buying against a fed player.
12. "[Hero Counter Series #03] How do you actually play against Celeste?", 2026-09-27. https://www.reddit.com/r/DeadlockTheGame/comments/1wrjxdn
    Item and laning counters in the comments, including Dispel Magic vs Celeste; same series also covers Bebop and Wraith.

## 1d. Read in the situations job (2026-12-12): Run 4 videos and Reddit

Used by `situations.md` and `situations/*.md`. Raw files are `data/sources/` (gitignored), fetched in Run 4
(see `sources_fetched.md`); the header block of each file is the authoritative metadata. Tags: `yt-<video id>`,
`rd-<post id>` (Reddit, optionally ` c:<comment id>`). Claimed rank is unverified. Authors that count as one: see
`data/extracts/authors.md` (e.g. Midknight = `itemize-video` speaker; HERESY, AShires, Paz, AVG, Cac2510_,
AndrewChicken also have older tags above; Chuckjoe and Joechuck counted once). Reddit: OP and each commenter are
separate authors; the author column gives the OP only.

| tag | title (short) | author (canonical) | date | claimed rank | file | note |
|---|---|---|---|---|---|---|
| `yt--KOAn9KF2ls` | Explaining The Most Over & Under Statted Items / Eternus Deadlock G... | Midknight | 2026-12-08, post-patch | Eternus (from title) | yt_-KOAn9KF2ls.md |  |
| `yt-zT3dcwlxufE` | Stop Using Your Rejuv on Walkers / Eternus Mina Coaching (Ritualist... | Midknight | 2026-12-05, post-patch | Eternus (from title) | yt_zT3dcwlxufE.md |  |
| `yt-Dd9EG1Zn1U8` | This Is How The New Meta Works | HERESY | 2026-12-01, post-patch | not stated | yt_Dd9EG1Zn1U8.md |  |
| `yt-l5wKOegakd4` | Pro Coach Patch Review / The Snowballing Patch | HERESY | 2026-11-26, post-patch | not stated | yt_l5wKOegakd4.md |  |
| `yt-3vrr5wzCAbQ` | When Items are Strongest / Eternus Deadlock Guide | Midknight | 2026-12-01, post-patch | Eternus (from title) | yt_3vrr5wzCAbQ.md |  |
| `yt-2nnVJR_gCqM` | The *NEW* COMPLETE DEADLOCK Macro Guide - Everything you NEED to Kn... | Paz | 2026-11-26, post-patch | not stated | yt_2nnVJR_gCqM.md |  |
| `yt-X5KmzW3tbYI` | The OFFICIAL Deadlock Counter Guide (2026) - EVERY Single Character... | Paz | 2026-12-11, post-patch | not stated | yt_X5KmzW3tbYI.md |  |
| `yt-gwEul-FAWUk` | Fix Your Deadlock Macro in 30 Minutes (Patch Update) | DuckFilms | 2026-12-08, post-patch | not stated | yt_gwEul-FAWUk.md |  |
| `yt-YUPVyxAro2Q` | Why You Keep Losing Games You Should Have Won | DuckFilms | 2026-12-10, post-patch | not stated | yt_YUPVyxAro2Q.md |  |
| `yt-kpXw-CsLp2o` | Explaining the current Deadlock meta. | POSHYPOP | 2026-12-12, post-patch | not stated | yt_kpXw-CsLp2o.md |  |
| `yt-nkpDMW4bi9Y` | How to Stop Building Left to Right. | POSHYPOP | 2026-11-27, post-patch | not stated | yt_nkpDMW4bi9Y.md |  |
| `yt-zERLgyPkGMg` | Mistakes Even Eternus Players Make (Deadlock Macro Guide) | rangerns | 2026-12-09, post-patch | Eternus (from title) | yt_zERLgyPkGMg.md |  |
| `yt-7LJTu0xNcIw` | STOP Copying! START learning! - Deadlock Build Making Guide (beginn... | WhichWireDL | 2026-12-06, post-patch | not stated | yt_7LJTu0xNcIw.md |  |
| `yt-WX-j7kwZtEk` | I Got Coached in Deadlock 📝 | Gamin4Hope | 2026-12-10, post-patch | Eternus (from description) | yt_WX-j7kwZtEk.md | coach is Arcus (named in video) |
| `yt-u_Sieyq31sQ` | Ascendant Mina Coaching Session - Bullying, Playing For Tempo & More | Nik Krajnc | 2026-12-11, post-patch | Ascendant (from title) | yt_u_Sieyq31sQ.md | coach unnamed, assumed channel owner; Ascendant is the student |
| `yt-tqdUnJ0W9s4` | Think like the Rank 1 Eternus Lash - Stamina and pre-fight position... | AShires | 2026-11-24, pre-patch | Rank 1 (from title) | yt_tqdUnJ0W9s4.md |  |
| `yt-sbHLsjvtn-A` | The rank 1 Lash (sometimes) carries games on his way to Eternus | AShires | 2026-11-16, pre-patch | rank 1 (from title) | yt_sbHLsjvtn-A.md |  |
| `yt-1pnA523Or_w` | VENATOR FULL GAMEPLAY - Every Decision Explained / Deadlock | BasimZB | 2026-12-08, post-patch | not stated | yt_1pnA523Or_w.md |  |
| `yt-ZuDZghmBX54` | INFERNUS FULL GAMEPLAY – Every Decision Explained / Deadlock | BasimZB | 2026-12-05, post-patch | not stated | yt_ZuDZghmBX54.md |  |
| `yt-eAVaSUS2hiA` | Why I'm the #1 Vindicta in Deadlock | JAW | 2026-12-05, post-patch | #1 Vindicta (from title) | yt_eAVaSUS2hiA.md | no rows (banter) |
| `yt-zxJyhMbDtmE` | Why Gun Drifter is Running Eternus Lobbies | Sensu | 2026-12-10, post-patch | Eternus (from title) | yt_zxJyhMbDtmE.md |  |
| `yt-fYAnjrHmCJk` | The Venator is a monster. (Educational Carry) | Tinjus | 2026-12-09, post-patch | not stated | yt_fYAnjrHmCJk.md |  |
| `rd-1y674tb` | What is the one item you build on pretty much everyone, and why? | Reddit user | 2026-11-26, post-patch | not stated | reddit_1y674tb.md |  |
| `rd-1y61u5z` | How to generate a soul lead through farming when others are fighting | Reddit user | 2026-11-26, post-patch | mentioned in thread (unverified): eternus | reddit_1y61u5z.md |  |
| `rd-1yar2nr` | Some of the "unwritten rules" about how the game works that are goo... | Reddit user | 2026-12-02, post-patch | not stated | reddit_1yar2nr.md |  |
| `rd-1yazqwb` | What is the macro like in high elo? Influences from other MOBAS? | Reddit user | 2026-12-02, post-patch | not stated | reddit_1yazqwb.md |  |
| `rd-1ybro39` | People perma fight while knowing its wrong | Reddit user | 2026-12-03, post-patch | mentioned in thread (unverified): eternus | reddit_1ybro39.md |  |
| `rd-1ybvb01` | Is this game about kills or taking objectives? | Reddit user | 2026-12-03, post-patch | not stated | reddit_1ybvb01.md |  |
| `rd-1y9vh6e` | Counterbuying, just how much should you counterbuy? | Reddit user | 2026-12-01, post-patch | not stated | reddit_1y9vh6e.md |  |
| `rd-1yao0cg` | Comeback feels bad now because micro has become more important than... | Reddit user | 2026-12-02, post-patch | not stated | reddit_1yao0cg.md |  |
| `rd-1yik0a9` | Guide: How not to show on the map | Reddit user | 2026-12-11, post-patch | not stated | reddit_1yik0a9.md |  |
| `rd-1yhc3om` | So what the fuck is the point of item? | Reddit user | 2026-12-10, post-patch | not stated | reddit_1yhc3om.md |  |
| `rd-1yfw18w` | The trinity of unfun no counterplay must buy items that need nerfs | Reddit user | 2026-12-08, post-patch | not stated | reddit_1yfw18w.md |  |
| `rd-1yiudmg` | Itemization in late game | Reddit user | 2026-12-12, post-patch | not stated | reddit_1yiudmg.md |  |
| `rd-1yc1mxr` | When should I farm? | Reddit user | 2026-12-03, post-patch | not stated | reddit_1yc1mxr.md |  |
| `rd-1y76i38` | What should you buy if you accidentally end up with a bunch of soul... | Reddit user | 2026-11-27, post-patch | not stated | reddit_1y76i38.md |  |
| `rd-1y6tja5` | what the fuck do you do if you geniunely cant farm a single camp | Reddit user | 2026-11-27, post-patch | not stated | reddit_1y6tja5.md |  |
| `rd-1ybmkrq` | Best heroes to rat/push objectives | Reddit user | 2026-12-03, post-patch | not stated | reddit_1ybmkrq.md |  |
| `rd-1yg3nb7` | What to do when you're doing lane on your own? | Reddit user | 2026-12-08, post-patch | not stated | reddit_1yg3nb7.md |  |
| `rd-1ycdcpc` | How do I stop consistently losing the laning phase without having t... | Reddit user | 2026-12-04, post-patch | not stated | reddit_1ycdcpc.md |  |
| `rd-1ygt0en` | How do I reliably *practice* laning phase? | Reddit user | 2026-12-09, post-patch | not stated | reddit_1ygt0en.md |  |
| `rd-1yh8lkf` | How do you farm? | Reddit user | 2026-12-10, post-patch | not stated | reddit_1yh8lkf.md |  |
| `rd-1ydnfbg` | Why can I not use Infernus past laning phase? | Reddit user | 2026-12-05, post-patch | not stated | reddit_1ydnfbg.md |  |
| `rd-1yevb15` | Does anybody else have a complete lack of macro play in their stand... | Reddit user | 2026-12-07, post-patch | mentioned in thread (unverified): phantom, top 1 | reddit_1yevb15.md |  |
| `rd-1ybl839` | How am I supposed to improve my Macro game as a new player when no... | Reddit user | 2026-12-03, post-patch | mentioned in thread (unverified): eternus | reddit_1ybl839.md |  |
| `rd-1yhv7mh` | I have unlocked all characters for ranked! Here are some quick thou... | Reddit user | 2026-12-10, post-patch | not stated | reddit_1yhv7mh.md |  |
| `rd-1yfyaja` | What are you supposed to do in lane here? | Reddit user | 2026-12-08, post-patch | mentioned in thread (unverified): ascendant, phantom | reddit_1yfyaja.md |  |
| `rd-1y6fpdl` | Not a big deal for most of the playerbase but this change has massi... | Reddit user | 2026-11-27, post-patch | mentioned in thread (unverified): eternus | reddit_1y6fpdl.md | no rows (movement tech only) |
| `yt-zHpRmHf_3Jo` | This is why Gun Drifter is insane now. | Tinjus | 2026-12-05, post-patch | not stated | yt_zHpRmHf_3Jo.md |  |
| `yt--15uvr9T5f0` | I Tried Hybrid Mo & Krill in Eternus... It's Meta | Adam | 2026-12-05, post-patch | Eternus (from title) | yt_-15uvr9T5f0.md |  |
| `yt-cfkVK0JAH_0` | Reviewing the Best Pro Doorman, C9 Zeno | Chuckjoe/Joechuck | 2026-11-21, pre-patch | not stated | yt_cfkVK0JAH_0.md | counted with Joechuck as one author |
| `yt-6QUckxgfuzw` | I Got Coached by the Deathy #1 Lash | Masayoshi 2 | 2026-11-28, post-patch | #1 Lash (from title) | yt_6QUckxgfuzw.md | coach is Deathy (named in video) |
| `yt-3dmdfiTiuKI` | HOW THE RANK 1 ABRAMS DROPS A 24 KILL GAME IN ETERNUS | Adam | 2026-11-17, pre-patch | RANK 1 (from title) | yt_3dmdfiTiuKI.md |  |
| `yt-mOyPbucB8NI` | comprehensive always relevant violet guide | Eskay | 2026-12-11, post-patch | not stated | yt_mOyPbucB8NI.md |  |
| `yt-SntfDJYhb5Y` | ANYONE Can Hit ETERNUS (And Here's How) / Deadlock | ftFades | 2026-11-29, post-patch | ETERNUS (from title) | yt_SntfDJYhb5Y.md |  |
| `yt--k9wju_Q_pA` | How I'd Reach Top 5% If I Started Deadlock Today | MikeSwift | 2026-12-06, post-patch | Top 5% (from title) | yt_-k9wju_Q_pA.md |  |
| `yt-QIy7P1Y4jOI` | Enough Macro To Escape Deadlock Elo Hell If You Listen. | Ecoest | 2026-11-28, post-patch | not stated | yt_QIy7P1Y4jOI.md |  |
| `yt-cvj2B44dt10` | How Eternus Players Get Ahead in ANY Lane | Metro Deadlock | 2026-11-24, pre-patch | Eternus (from title) | yt_cvj2B44dt10.md |  |
| `yt-_vn3iy98W3Q` | Bad Rotations Are Costing YOU Games / Top 1% Deadlock Coaching (VIO... | pot_dl | 2026-11-24, pre-patch | Top 1% (from title) | yt__vn3iy98W3Q.md |  |
| `yt-J_4lqe2WleQ` | STOP FIGHTING LIKE THIS / CELESTE COACHING (DEADLOCK) | pot_dl | 2026-11-28, post-patch | not stated | yt_J_4lqe2WleQ.md |  |
| `yt-RBHxNcSuyew` | How I Take Control Of High Elo Games With Mirage | connorDMG | 2026-12-06, post-patch | Eternus (from description) | yt_RBHxNcSuyew.md |  |
| `yt-GIRquG8svd8` | THE MELEE PROBLEM / Deadlock | Melee Infernus | 2026-12-03, post-patch | top 0 (from description) | yt_GIRquG8svd8.md |  |
| `yt-lkK2pqSEEhk` | How to ACTUALLY Play Carry in Deadlock | IAmBerryBad | 2026-11-24, pre-patch | Eternus (from description) | yt_lkK2pqSEEhk.md |  |
| `yt-uomBmXDOpNM` | How Pros are Showing why Violet is OP / DLNS Analysis | Shyerow | 2026-11-25, pre-patch | Eternus 6 (from description) | yt_uomBmXDOpNM.md |  |
| `yt-MQhxKCADVjE` | SAVING WRAITH'S EARLY GAME / Deadlock | Parzelion | 2026-12-11, post-patch | not stated | yt_MQhxKCADVjE.md |  |
| `yt-zjnLopdtpdg` | How to SNOWBALL and CARRY your games as Drifter / Full commentary g... | Tangerine | 2026-11-27, post-patch | not stated | yt_zjnLopdtpdg.md |  |
| `yt-yEIh0cOCwYI` | How to Create a Comeback on Spirit Ivy / Deadlock Gameplay | Dreamer | 2026-11-22, pre-patch | not stated | yt_yEIh0cOCwYI.md |  |
| `yt-YpjZEX3cLDU` | I Found Deadlock's SECRET Comeback Code | GlutenSnake | 2026-11-23, pre-patch | not stated | yt_YpjZEX3cLDU.md |  |
| `yt-kr7A_AvsYgQ` | Deadlock RANK 1 OCE/ Apollo EXPLANATION VID OUT | Cac2510_ | 2026-11-28, post-patch | RANK 1 (from title) | yt_kr7A_AvsYgQ.md |  |
| `yt-Mb5HddaRRxU` | This CLASSIC Graves Build got a BIG Update | SpookiShow | 2026-12-05, post-patch | not stated | yt_Mb5HddaRRxU.md |  |
| `yt-rFwmwQkhpl8` | How I Climb Ranked With Venator - Deadlock Play-by-Play | fineokay | 2026-11-09, pre-patch | not stated | yt_rFwmwQkhpl8.md |  |
| `yt-wQCYfKbIkW4` | How To Climb In Ranked By Deadlock's #1 Player! | AVG | 2026-10-24, pre-patch | #1 Player (from title) | yt_wQCYfKbIkW4.md |  |
| `yt-Wc1Se8e2gzU` | How to Play RATKING like a ETERNUS / Full Guide + Gameplay | Piggy | 2026-10-03, pre-patch | ETERNUS (from title) | yt_Wc1Se8e2gzU.md |  |
| `yt-TS8dnbUZlV8` | I Spent 10 Hours Learning The RAT KING on Deadlock (New BEST Tank)... | Prez | 2026-10-04, pre-patch | not stated | yt_TS8dnbUZlV8.md |  |
| `yt-QpUUlNRkZMM` | The Only Spirit Ivy Guide you need to CLIMB In Deadlock | Dreamer | 2026-11-11, pre-patch | not stated | yt_QpUUlNRkZMM.md |  |
| `yt-bTmz73FkXN0` | The Dummy's Guide to Eternus Deadlock Movement | Daniel Kapadia | 2026-12-04, post-patch | Eternus (from title) | yt_bTmz73FkXN0.md |  |
| `yt--lEyasEsFZg` | NUNCA MAIS SOFRA NO DEADLOCK! COUNTER DE TODOS OS HERÓIS ATRAVÉS DE... | Xhitoman | 2026-11-27, post-patch | not stated | yt_-lEyasEsFZg.md | Portuguese (machine-translated captions) |
| `yt-ptd5MmdqIZE` | 10 Common Macro Mistakes in Deadlock | AndrewChicken | 2026-11-15, pre-patch | not stated | yt_ptd5MmdqIZE.md |  |
| `yt-UDgvtNz5TdU` | Deadlock's Best Gun Item Lost Its Damage and Still Wins | Hitscan | 2026-12-11, post-patch | not stated | yt_UDgvtNz5TdU.md |  |
| `yt-potvERMntjI` | Deadlock speed coaching but they got absolutely rolled | zt0L | 2026-12-05, post-patch | not stated | yt_potvERMntjI.md |  |
| `yt-GdJj4eTx-4I` | Stopping Deadlock's Serial Splitpusher (⁨@BrooberGaming⁩ ) | Chuckjoe/Joechuck | 2026-11-25, pre-patch | not stated | yt_GdJj4eTx-4I.md | counted with Chuckjoe as one author |
| `yt-DLZ3Lg5a--s` | Why You Keep Losing Late Game in Deadlock | MOBA Joba | 2026-12-08, post-patch | not stated | yt_DLZ3Lg5a--s.md |  |
| `yt-f4s_56MZ2H8` | How to Properly Counter Every Character in Deadlock | DuckFilms | 2026-11-24, pre-patch | not stated | yt_f4s_56MZ2H8.md |  |
| `yt-sY0iicBlgcs` | The REAL Way to Get Ahead In Deadlock (Updated Macro Guide) | Metro Deadlock | 2026-11-16, pre-patch | not stated | yt_sY0iicBlgcs.md |  |
| `yt-vN2POqkv0fk` | Warden Compendium | fatc_dl | 2026-11-19, pre-patch | not stated | yt_vN2POqkv0fk.md |  |
| `yt-7zxDcfTBLOI` | ВОТ ТАК НУЖНО АПАТЬ РАНГ на САППОРТЕ 😎 HOOT REM DEADLOCK | Deadlock Aura 2bStron9er | 2026-11-23, pre-patch | not stated | yt_7zxDcfTBLOI.md | Russian |
| `yt-Cw9C_NjaWPE` | Everyone is building Bebop WRONG! | Rgpenguin | 2026-11-28, post-patch | not stated | yt_Cw9C_NjaWPE.md |  |
| `yt-Zb-iXFxVPMg` | This Is How The Rank 1 Haze Takes Over A Lobby | Renon | 2026-11-27, post-patch | Rank 1 (from title) | yt_Zb-iXFxVPMg.md |  |
| `yt-oD-pjHIWrKI` | Paige Ends Games Fast: 22K Objective Damage / OniBy - Deadlock | Coach Fel | 2026-11-14, pre-patch | Ascendant (from description) | yt_oD-pjHIWrKI.md |  |

## 1e. Read in the situations Run 5 job (2026-12-12): Run 5 videos and Reddit

Used by `situations.md` and `situations/*.md`. Raw files are `data/sources/` (gitignored), fetched in Run 5 (see
`sources_fetched.md`). Same tag scheme as 1d. Canonical authors and identity merges: `data/extracts/authors_run5.md`
(e.g. Midlock = `holliday-midlock`, FiveKWatts = `victor-fivek`, Deathy = `calico-deathy`). Reddit rows name no
user: OP and each commenter count as separate authors, cited in pages as "Reddit user [rd-<post> c:<comment>]".
Claimed rank is unverified.

| tag | title (short) | author (canonical) | date | claimed rank | file | note |
|---|---|---|---|---|---|---|
| `yt-jaUUre3I1DU` | The Art Of Winning A Losing Game (Full Commentary) | Midlock | 2026-11-29, post-patch | not stated | yt_jaUUre3I1DU.md |  |
| `yt-iWpbaSo3Ilw` | How To Think Like An Eternus / Deadlock VOD Review / | MikeSwift | 2026-11-13, pre-patch | Eternus (from title) | yt_iWpbaSo3Ilw.md | Eternus claim describes the reviewed player |
| `yt-o6LRaHE_ZUI` | How To Abuse EVERY Lead Like An ETERNUS | Daniway | 2026-11-16, pre-patch | ETERNUS (from title) | yt_o6LRaHE_ZUI.md |  |
| `yt-if_CTS0gfOA` | How to Play Drifter When Behind (Spirit Punch Build) | Sensu | 2026-11-28, post-patch | not stated | yt_if_CTS0gfOA.md | mostly voice comms; thin |
| `yt-QyTYqL7dbdI` | VOD Reviewing my Viewers Episode 1 ! Beginner Macro Guide | Tangerine | 2026-11-19, pre-patch | eternus (from description) | yt_QyTYqL7dbdI.md |  |
| `yt-m2AAaMPxBAA` | Why You Suck at Deadlock / Itemization | Nightlyy | 2026-12-02, post-patch | not stated | yt_m2AAaMPxBAA.md |  |
| `yt-wXBAL_3rMNw` | Why You Suck at Deadlock / Laning | Nightlyy | 2026-11-26, post-patch | not stated | yt_wXBAL_3rMNw.md |  |
| `yt-L1ExvVbMWKU` | SCALING META = SEVEN META / Deadlock | Parzelion | 2026-11-24, pre-patch | Eternus (from description) | yt_L1ExvVbMWKU.md | mostly garbled voice chat; low confidence |
| `yt-ymOBiB-SpvY` | Down 9.3K Souls and Still Won - Rat King Comeback / Yappa - Deadlock | Coach Fel | 2026-11-27, post-patch | Eternus 3 (from description) | yt_ymOBiB-SpvY.md | rank is the player shown |
| `yt-p_vAPYoeyuA` | Warden Hunts the Whole Lobby: 27 Kills in 28 Min / 1Worst - Deadlock | Coach Fel | 2026-11-13, pre-patch | Eternus 6 (from description) | yt_p_vAPYoeyuA.md | rank is the player shown |
| `yt-nMzPyGWUtIc` | 40 Things About the SOUL URN in Deadlock !! - Beginner's Guide | Remmy- | 2026-12-11, post-patch | not stated | yt_nMzPyGWUtIc.md |  |
| `yt-_s2FMTkSHfA` | Just Buy Spellbreaker... | October | 2026-11-23, pre-patch | not stated (says about Emissary in video) | yt__s2FMTkSHfA.md |  |
| `yt-MRKAc138ry8` | Do Deadlock Builds Actually Matter? | lukas | 2026-11-25, pre-patch | not stated | yt_MRKAc138ry8.md |  |
| `yt-AV-XutD2kfE` | How to Lane Phase like an Eternus Celeste / Deadlock guide | pot_dl | 2026-11-16, pre-patch | Eternus (from title) | yt_AV-XutD2kfE.md |  |
| `yt-lgHen5ZtxOk` | How to ACTUALLY Dominate the Early Game on Pocket / Deadlock Guide | Awiimot | 2026-11-26, post-patch | not stated | yt_lgHen5ZtxOk.md |  |
| `yt-zY3FIfvOQ2g` | Every Item in Deadlock Explained & Contextualized (Pt. 3 - Vitality... | fineokay | 2026-11-18, pre-patch | not stated | yt_zY3FIfvOQ2g.md |  |
| `yt-UcfJFweSrWo` | Give me 29 Minutes, You'll Outscale Everyone | Rgpenguin | 2026-12-10, post-patch | not stated | yt_UcfJFweSrWo.md |  |
| `yt-SaWE1oSOQwE` | Deadlock Spirit Victor how to keep your lead / Educational Gameplay... | FiveKWatts | 2026-11-23, pre-patch | not stated | yt_SaWE1oSOQwE.md |  |
| `yt-FacOeXFs3qU` | Max Glass Cannon Stacks on Warden is INSANE in Deadlock | Zylbrad | 2026-11-29, post-patch | not stated | yt_FacOeXFs3qU.md | mostly banter |
| `yt-VEw--wlarxM` | Pros are ABUSING This ILLEGAL Warden Build... | Teetwo | 2026-12-10, post-patch | not stated | yt_VEw--wlarxM.md |  |
| `yt-6mWQhT7YkTY` | The Rem Build That BOOSTED My Win Rate / Deadlock | Not Pine Tree | 2026-11-28, post-patch | not stated | yt_6mWQhT7YkTY.md |  |
| `yt-OjS5-QKQJAY` | The Most Flawless Rem Game You'll Ever See (DEADLOCK) | Jamesey | 2026-11-20, pre-patch | not stated | yt_OjS5-QKQJAY.md | mostly banter |
| `yt-ww1W4N6_tsU` | Deadlock Build Breakdown: Cow Paige | purplebunz | 2026-11-21, pre-patch | not stated | yt_ww1W4N6_tsU.md | joke build; rows from its "why this is bad" reasoning |
| `yt-Ne2dXJbxWD8` | Paige Support Build With Max Active Slots Is Wild | Incon | 2026-11-19, pre-patch | not stated | yt_Ne2dXJbxWD8.md |  |
| `yt-10KR0H9Ef8g` | Top 1 de Rat King te Enseña a Jugarlo como un PRO | Vezdav | 2026-11-15, pre-patch | Top 1 (from title) | yt_10KR0H9Ef8g.md | transcript is an English translated track |
| `yt-umgzF_oKRWk` | Why Isn't Anyone Playing Rat King Like This? | Pod Of Greed | 2026-11-15, pre-patch | not stated | yt_umgzF_oKRWk.md |  |
| `yt-v3Kk16Cq1LE` | Deadlock: Let's Talk About Rat King | Weaverstein | 2026-11-25, pre-patch | not stated | yt_v3Kk16Cq1LE.md |  |
| `yt-d1csS3QTzFU` | How I Think About Macro in Real Time (Deadlock Guide) | AndrewChicken | 2026-12-01, post-patch | not stated | yt_d1csS3QTzFU.md |  |
| `yt-30lXEC9NgJ8` | 12 Eternus PICK their Abilities (New Patch) | GlutenSnake | 2026-11-12, pre-patch | Eternus (from title) | yt_30lXEC9NgJ8.md | ability-draft casting; few general rows |
| `yt-kthi1t_pR28` | How I'd Learn Deadlock If I Started Over | POSHYPOP | 2026-12-03, post-patch | not stated | yt_kthi1t_pR28.md | channel MORE POSHYPOP, counted as POSHYPOP |
| `yt-7Q5GSaFP0Wo` | Deadlock Economy Guide: Don't Kill Your Way to the Top | B3C | 2026-11-19, pre-patch | not stated | yt_7Q5GSaFP0Wo.md |  |
| `yt-NNbrCxDiS4o` | Do This Every 30 Seconds and You'll Out Farm Everyone | Shotty | 2026-11-17, pre-patch | not stated | yt_NNbrCxDiS4o.md |  |
| `rd-1y2732i` | What do I buy at this point in the game? | Reddit user (thread) | 2026-11-21, pre-patch | not stated | reddit_1y2732i.md |  |
| `rd-1ygjfcv` | Anyone else despise the new meta? | Reddit user (thread) | 2026-12-09, post-patch | not stated | reddit_1ygjfcv.md |  |
| `rd-1y9j0iq` | New Patch 11/30 How are feeling about Valve removing rift resist. | Reddit user (thread) | 2026-11-30, post-patch | not stated | reddit_1y9j0iq.md |  |
| `rd-1ydlxmt` | Community Feedback Topic #51 - Comeback Mechanics | Reddit user (thread) | 2026-12-05, post-patch | not stated | reddit_1ydlxmt.md |  |
| `rd-1y5hfg0` | Why do people care about builds so much? | Reddit user (thread) | 2026-11-25, pre-patch | mentioned in thread (unverified): eternus, phantom | reddit_1y5hfg0.md |  |
| `rd-1y7u934` | Deadlock isn't as strategically deep as people think it is | Reddit user (thread) | 2026-11-28, post-patch | not stated | reddit_1y7u934.md | no rows (debate, no playable advice) |
| `rd-1y6ckdc` | The more you learn about characters and items, the more fun it gets... | Reddit user (thread) | 2026-11-26, post-patch | not stated | reddit_1y6ckdc.md |  |
| `rd-1y4yo29` | Teamfighting versus farming... when do you do what? | Reddit user (thread) | 2026-11-25, pre-patch | not stated | reddit_1y4yo29.md |  |
| `rd-1yfzvob` | If you are new player and you want to learn the game/improve quickl... | Reddit user (thread) | 2026-12-08, post-patch | mentioned in thread (unverified): eternus, eternus 6, oracle, phantom, top 1 | reddit_1yfzvob.md |  |
| `rd-1y5eiou` | Please stop trying to stagger into a walker take with three rejuvs ... | Reddit user (thread) | 2026-11-25, pre-patch | mentioned in thread (unverified): oracle, phantom | reddit_1y5eiou.md |  |
| `rd-1yifj8s` | Rejuv Being Too Strong/Too Snowbally? | Reddit user (thread) | 2026-12-11, post-patch | not stated | reddit_1yifj8s.md |  |
| `rd-1y383vo` | The Rejuvenator is not an instant Win Button | Reddit user (thread) | 2026-11-23, pre-patch | not stated | reddit_1y383vo.md |  |
| `rd-1yb09pb` | Yall have GOT to be more aware of long respawn times, especially la... | Reddit user (thread) | 2026-12-02, post-patch | not stated | reddit_1yb09pb.md |  |
| `rd-1yarj6g` | How should you manage waves as a team-fight hero? | Reddit user (thread) | 2026-12-02, post-patch | not stated | reddit_1yarj6g.md |  |
| `rd-1yh3qiz` | tips on when to teamfight vs clear wave? | Reddit user (thread) | 2026-12-09, post-patch | not stated | reddit_1yh3qiz.md |  |
| `rd-1yc8mwg` | Why do you think people dont listen when you recommend to stop with... | Reddit user (thread) | 2026-12-03, post-patch | not stated | reddit_1yc8mwg.md |  |
| `rd-1y63zts` | Items are meta, not characters | Reddit user (thread) | 2026-11-26, post-patch | not stated | reddit_1y63zts.md | header rank "radiant" is the item Radiant Regen, not a rank |
| `rd-1yjaus6` | Do souls have too much of an impact in this game? | Reddit user (thread) | 2026-12-12, post-patch | not stated | reddit_1yjaus6.md |  |
| `rd-1y3mm5p` | State of the Item system and the Item update | Reddit user (thread) | 2026-11-23, pre-patch | not stated | reddit_1y3mm5p.md |  |
| `rd-1xz1s7e` | Can Someone Sell Me On Midboss? | Reddit user (thread) | 2026-11-18, pre-patch | not stated | reddit_1xz1s7e.md |  |
| `rd-1y3h3v7` | Thoughts on URNS(2026?) | Reddit user (thread) | 2026-11-23, pre-patch | not stated | reddit_1y3h3v7.md | not about urns (meme thread); no rows |
| `rd-1ybdsqi` | How do you play against enemies with rejuv late game? | Reddit user (thread) | 2026-12-02, post-patch | not stated | reddit_1ybdsqi.md |  |
| `rd-1xvh603` | Why most builds don't include resistance items | Reddit user (thread) | 2026-11-13, pre-patch | not stated | reddit_1xvh603.md |  |
| `rd-1y4rrtn` | Deadlocks design makes no sense, here is how i'd fix it. | Reddit user (thread) | 2026-11-24, pre-patch | not stated | reddit_1y4rrtn.md | parody post; no rows |
| `rd-1ydtqyo` | How to stay relevant in terms of souls while playing characters wit... | Reddit user (thread) | 2026-12-05, post-patch | not stated | reddit_1ydtqyo.md |  |
| `yt-6d-6FmQcKvI` | I Got Coached by Deathy in Deadlock.. | Deathy (coach) | 2026-11-27, post-patch | not stated (transcript: formerly played competitively) | yt_6d-6FmQcKvI.md | coach is Deathy (named by the student); counted under Deathy |
| `yt-ljHGcswETEM` | THE NICKICH COACHING EXPERIENCE... | Nickich (coach) | 2026-11-13, pre-patch | not stated | yt_ljHGcswETEM.md | League of Legends coaching, not Deadlock; no rows. Remove from the Deadlock corpus **Excluded 2026-12-12: a League of Legends video, not Deadlock.** |
| `yt-_IM6qho1sYk` | Don't Sleep on Holliday | cosmetical | 2026-11-15, pre-patch | not stated | yt__IM6qho1sYk.md | mostly duo banter |
| `yt-CgQgnmJy9F0` | is Gun Holliday the New Meta? | Eskay | 2026-11-19, pre-patch | not stated | yt_CgQgnmJy9F0.md | channel Extra Eskay, counted as Eskay; mostly banter |
| `yt-ob6P3Dszvjw` | Why Seven Ball Build Has The Highest Win Rate in Eternus | Sensu | 2026-12-07, post-patch | Eternus (from title) | yt_ob6P3Dszvjw.md | no win-rate data shown; thin |
| `yt-qlRK8rrn55M` | Why is Cloud9 SPAMMING Gun Dynamo?! | Teetwo | 2026-12-07, post-patch | not stated | yt_qlRK8rrn55M.md |  |
| `yt-7O_6-WAqi88` | An Advertiser's Guide to Seven / Deadlock | Humble Pendant | 2026-11-23, pre-patch | not stated | yt_7O_6-WAqi88.md | satirical; sincere tips only |
| `yt-9SdKexOqOo8` | Deadlock Seven Phantom Macro Breakdown / Educational Gameplay Comme... | FiveKWatts | 2026-12-07, post-patch | Phantom 3 (said in video) | yt_9SdKexOqOo8.md |  |
| `yt-5jVFL1h4-KQ` | THIS is HOW YOU can have a FLAWLESS Warden Game!!! | vpizz | 2026-12-05, post-patch | not stated | yt_5jVFL1h4-KQ.md | mostly voice chat |
| `yt-eGhHmBzDqZA` | Carrying a pro lobby on Warden. | Saiah | 2026-11-19, pre-patch | not stated | yt_eGhHmBzDqZA.md | mostly banter |
| `yt-RwLNL_n9u6g` | I Spent 10 Hours Mastering Rem in Deadlock | Not Pine Tree | 2026-11-16, pre-patch | not stated | yt_RwLNL_n9u6g.md |  |
| `yt-1b4gSpJqEzI` | This Paige Build Hands Out MASSIVE Shields in Deadlock | JBWestside | 2026-11-28, post-patch | not stated | yt_1b4gSpJqEzI.md |  |
| `yt-iNCoERLWPzg` | Spamming Grenades as Rat King Is the ONLY way to play him | Bigcat Deadlock | 2026-11-22, pre-patch | not stated | yt_iNCoERLWPzg.md |  |
