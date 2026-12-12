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

## 2. Candidates to read next

Found by web search only. Nothing below has been fetched or read. "Rank" is only what the search snippet showed (title or description); verify before trusting.

### YouTube
1. "An Eternus' Guide to \"Optional\" Items" (HERESY), 2026-09-11. https://www.youtube.com/watch?v=YinpOpNjpLg
   Per-item breakdown of the optional items in every top build (Dispel Magic, Counterspell, Metal Skin, Unstoppable, Knockdown...) with chapters. Rank: Eternus per title.
2. "An Eternus Guide to Counter Buying" (GuyWitaMustache), date not shown in the result (listed as new, around early Dec 2026). https://www.youtube.com/watch?v=KX5pU9tOuwQ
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
10. "A lot of the solutions to your problems is in the Macro and not Counter-buys.", 2026-11-06. https://www.reddit.com/r/DeadlockTheGame/comments/1yemlsy
    A counterpoint on over-counter-buying (slot 1-2 counters, keep damage spikes).
11. "How to counter High souls players", 2026-11-03. https://www.reddit.com/r/DeadlockTheGame/comments/1ybs84q
    Short thread on counter-buying against a fed player.
12. "[Hero Counter Series #03] How do you actually play against Celeste?", 2026-09-27. https://www.reddit.com/r/DeadlockTheGame/comments/1wrjxdn
    Item and laning counters in the comments, including Dispel Magic vs Celeste; same series also covers Bebop and Wraith.
