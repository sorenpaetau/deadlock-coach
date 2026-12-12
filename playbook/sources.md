# Playbook sources

Defines the bracketed tags used at the end of heuristics in `itemization.md` and `counter_buying.md`.
Video tags name a section of the video, not a timestamp (the transcripts have none), e.g. `[itemize-video: spikes]`.
Reddit tags give comment ids, e.g. `[reddit-counter-thread c:phgw4zz]`.

## 1. Read so far

### `itemize-video`
- Title: "How to Itemize Correctly | Eternus Deadlock Guide" (title is from `ontology/playbook_seed.json`; the transcript file itself has none)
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
- Author and credibility: post by NathanMC_, who promotes his own counter-item helper site. No rank stated. Comment authors state no ranks either.
- Tag format: `c:<comment id>` points to a comment in the file, e.g. `c:phgw4zz`.

### Unmatched tags
These tags appear in the playbook files but match no file in `sources/`. They look like internal, non-source tags, listed here so the labels are defined:
- `game-files@6913`: appears to be the parsed game files (deadlock-data, build 6913), per `AGENTS.md`. Not in `sources/`.
- `eternus-25`: appears to be our own measurements from 25 Eternus ranked matches (300 players), per the note in `itemization.md`. Not in `sources/`; the data is in `data/` and `out/`.
- `build-adherence`: appears to be `out/build_adherence.json` from `data_tools/analyze_builds.py`. Not in `sources/`.

## 1b. Read in v2 (2026-12-12)

Used by `macro.md`, `heroes/*.md` and the "v2 additions" sections of `itemization.md` and `counter_buying.md`.
Raw files are in `data/sources/` (gitignored); the header block of each file is the authoritative metadata. All
videos are auto-captioned transcripts without timestamps, so tags may carry a section label
(`[dew-macro: farming]`). Reddit tags may carry comment ids (`[reddit-antiheal c:<id>]`). Claimed rank is what the
title, description or speaker says; none is verified. "Pre-patch" = published before the 2026-11-26 major patch.

| tag | title (short) | author | date | claimed rank | file | used in |
|---|---|---|---|---|---|---|
| `reddit-start-building` | How do i actually start building? | u/Wuschelfy (thread) | 2026-07-15, pre-patch | none by OP; an Ascendant commenter | reddit_1uwr4g4.md | itemization, counter_buying |
| `reddit-vs-celeste` | [Hero Counter Series #03] How do you actually play against Celeste? | u/tinguwOw (thread) | 2026-09-27, pre-patch | none | reddit_1wrjxdn.md | heroes/celeste, counter_buying |
| `reddit-high-souls` | How to counter High souls players | u/sonic298 (thread) | 2026-12-03 | none (newer player) | reddit_1ybs84q.md | macro, counter_buying |
| `reddit-macro-not-counters` | A lot of the solutions to your problems is in the Macro and not Counter-buys. | u/chuby2005 (thread) | 2026-12-06 | none by OP; commenters state Phantom/Oracle | reddit_1yemlsy.md | macro |
| `reddit-antiheal` | what can I do vs massive heals and tankiness? | u/mad_katarina (thread) | 2026-12-08 | none | reddit_1yg2vzp.md | counter_buying |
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
