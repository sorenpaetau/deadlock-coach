# Log: opinion source fetch (2026-12-12)

Tools: Firecrawl connector (alexandria library). Providers found: fiber-ai youtube/transcript (2 Fiber credits = 20 Firecrawl credits per call), scrapecreators youtube/search, youtube/video, reddit/post-comments, reddit/search-posts (1 credit each).
Patch dates (data/deadlock-data/data/changelogs/raw): last major patch 2026-11-26 (27.9 KB); hotfixes 11-27, 11-29, 11-30; earlier 2026-11-04, 10-14, 10-05, 09-16. Prefer sources after 2026-11-26.

## Actions
1. alexandria_library_search (grep youtube/reddit in /library): found providers listed above. Read contracts for scrapecreators reddit/post-comments, youtube/video, fiber-ai youtube/transcript. OK.
2. Listed changelogs under data/deadlock-data/data/changelogs/raw to find patch dates. Read heroes.json (45 selectable heroes). OK.
3. alexandria_library_read [fiber-ai youtube/transcript + scrapecreators youtube/video] for YinpOpNjpLg. OK (~22 credits). Result was >50 KB so the tool saved it to a local file; save_yt.py (scratchpad) wrote data/sources/yt_YinpOpNjpLg.md.
4. alexandria_library_read, 6 pairs (KX5pU9tOuwQ, Re9kWOCJXMY, wjXSMp2RBiY, Fjj10RrvaJM, 5ibzcDgz_bI, C3yn9SdVHZ8): REFUSED before running, HTTP 402 insufficient_credits ("needs up to 126 credits"). No credits spent.
5. alexandria_library_read reddit/post-comments for 1uwr4g4 (trim=true): OK, 1 credit, result inline.
6. alexandria_library_read reddit/post-comments x5 (1uwr4g4, 1yg2vzp, 1yemlsy, 1ybs84q, 1wrjxdn): OK, 5 credits (1uwr4g4 repeated). Result kept in remote workspace; read back with firecrawl bash capability (jq), 0 credits, 2 calls (first jq had a precedence bug, second worked).
7. alexandria_library_read pair for KX5pU9tOuwQ: OK, 21 credits, returned inline (not saved to disk), so the transcript was written to data/sources/yt_KX5pU9tOuwQ.md by hand from the returned segments (text unedited; timestamps dropped).
8. alexandria_library_read 2 pairs (KX5pU9tOuwQ, Re9kWOCJXMY): REFUSED, 402 insufficient_credits (needs up to 42). Tool hint: daily MCP credits refresh in about 22h. Stopped fetching: no further retries.
9. Wrote the 5 Reddit threads into data/sources/reddit_<id>.md from the returned text (bodies unedited; metadata fields and replies' html dropped; "more" replies not fetched).
10. finalize.py computed word counts and wrote playbook/sources_fetched.md.

## Totals
- Requests that ran: 7 provider batches (+2 free jq reads); 2 refused with 402. Provider calls executed: 3 transcript/video calls (2 videos) + 6 reddit calls (one repeat of 1uwr4g4).
- Credits reported by tools: about 22 + 1 + 5 + 21 = 49.
- Not fetched: YouTube Re9kWOCJXMY, wjXSMp2RBiY, Fjj10RrvaJM, 5ibzcDgz_bI, C3yn9SdVHZ8. No YouTube/Reddit search done (no discovery queries), so no macro guides and no per-hero guides.
- Date corrections vs playbook/sources.md: reddit 1yemlsy created 2026-12-06 (listed as 11-06), 1ybs84q created 2026-12-03 (listed as 11-03); video KX5pU9tOuwQ published 2026-10-23.
- Lesson for later runs: transcript calls cost 20 credits each (Fiber); only results over about 50 KB are saved to a local file, so batch 2+ pairs per call so a script can write files without re-typing text.

## Run 2 (free routes)

Tools: youtube-transcript-api (pip install), YouTube oEmbed (title/channel), Parallel Search connector (web_search, web_fetch) for finding videos and upload dates, Exa web_search_exa (1 query). No Firecrawl tools used.

### Search queries (Parallel web_search unless noted; note it returns only the first 5 of a 6-query list)
1. 5 queries: macro guide Eternus; farming routes objectives; mid boss when to fight; laning phase; climb macro rotations.
2. 5 of 6 queries: hero guides Eternus for Victor, Calico, Celeste, Holliday, Paige (Infernus dropped by the 5-query cap).
3. 5 of 6 queries: hero guides Eternus for Drifter, Warden, Rem, Bebop, Rat King (Haze dropped).
4. Exa: "Deadlock Holliday hero guide youtube Eternus Ascendant" (6 results, no dates for most).
5. 5 queries: Holliday/Paige/Warden/Bebop/Haze guides rank 1 Dec 2026 (results were mostly stats and build sites).
6. 5 queries: Victor/Calico/Infernus/Rem/Drifter after-patch guides (same: mostly stats sites).
7. 4 queries: dew macro guide, mid boss guide, Eternus educational commentary macro, rank 1 explains decisions (returned written guides on deadlockhandbook.com, deadlockbible.com, guides-factory.com, senseos.gg; not saved).
8. 5 queries "How to Play X like an ETERNUS" for Paige, Warden, Bebop, Haze, Infernus.
Parallel web_fetch on 9 YouTube watch URLs (AJzcfGaYM_U, W22HGdxs47I, wQCYfKbIkW4, ErBp-9ejeMQ, 5b_dVRfGRY8, Wc1Se8e2gzU, iMz1HzaSwow, VK-Uk2LNkZA, KjiN-iYmzuc) to get exact upload dates: OK, all 9 returned a date.

### Fetches
- `pip install youtube-transcript-api`: OK. Wrote data_tools/fetch_transcripts.py (3 s between videos, stops on IpBlocked/RequestBlocked/TooManyRequests).
- Batch 1: Re9kWOCJXMY, wjXSMp2RBiY, Fjj10RrvaJM, 5ibzcDgz_bI, C3yn9SdVHZ8: all OK (4.4k-7.3k words each).
- Batch 2 (40 ids with metadata from search results; first 5 re-fetched to add dates): 18 OK in order up to OEOsUnyB0C0 (macro: AJzcfGaYM_U, W22HGdxs47I, ErBp-9ejeMQ, 5b_dVRfGRY8, SUuRYHAINtI, TqcFz63lRVE; heroes: KjiN-iYmzuc, iMz1HzaSwow, 3k2qqBts5X0, fVO6O0GKUeo, YYt-cIIJ8Tc, 5zE-xoimj8g, OEOsUnyB0C0). Next id LvjI9qPFFaA: FAILED, IpBlocked ("YouTube is blocking requests from your IP"). Stopped the YouTube part as instructed; no retry, no proxy or cookies. Not fetched: LvjI9qPFFaA, NN9EFHTVrpU, 2gp9m8HbNx4, FiSCVK-Q_5s, 1i02SXE3GIo, OaTSOTAxdpg, ZwpywNxbVbw, 6v0MWPL001k, VK-Uk2LNkZA, 7MF7pO2tvfs, TwvhXSV1NsQ, TS8dnbUZlV8, Wc1Se8e2gzU, eec9S-d6OqM, B21LgwQnLQA, CBZwZamWwG8, 7z7KKpnwzXQ, QpUUlNRkZMM, sbHLsjvtn-A, Mb5HddaRRxU, rFwmwQkhpl8, kr7A_AvsYgQ. Metadata for them is still in the scratchpad meta.json used for the run (dates and ranks as listed in playbook/sources_fetched.md).
- Reddit: GET https://www.reddit.com/r/DeadlockTheGame/search.json?q=macro+guide... with User-Agent deadlock-ontology-hobby/0.1: HTTP 403. Stopped Reddit, no retry.
- Written guides: not fetched. The fetch tools available return extracted or summarised text, not the raw page, so they do not fit the "unedited body" format.
- Date fixes applied to playbook/sources.md: Reddit 1yemlsy 2026-12-06, 1ybs84q 2026-12-03, video KX5pU9tOuwQ 2026-10-23.
- Header caveats: title/channel come from oEmbed (so YYt-cIIJ8Tc shows channel astrui, title "ft. pinnkpawz"); transcripts are auto-captions where YouTube marks them generated; dates for 3k2qqBts5X0 and OEOsUnyB0C0 are unknown.


## Run 3 (written guides)

Tool: data_tools/fetch_pages.py (stdlib; UA deadlock-ontology-hobby/0.1; robots.txt checked per URL; >=3 s per host, 10 s for powerupgaming.co.uk which sets Crawl-delay 10; stops a host on 403/429/challenge).

### robots.txt
- deadlockbible.com: 200. User-agent * Allow /; Disallow /matchedge/?d=, /*?theme=, /search/, /data/. Sitemap https://deadlockbible.com/sitemap.xml. No AI signals. Guides and hero pages allowed.
- deadlockhandbook.com (and www): https failed with SSL WRONG_VERSION_NUMBER; plain http returned a network-security block page ("This site could be risky", from the local network filter), not the site. robots.txt not obtained. Site dropped, not worked around.
- games.gg: 200. Content-Signal ai-train=yes, search=yes, ai-input=yes; Disallow /api/, /profile etc. Guides allowed.
- mobalytics.gg: robots 200, Allow /. First page fetch (/deadlock/paige-guide) HTTP 403; site dropped per rules.
- dodge.gg (www): 200. Allow /; Disallow /api/, /auth/.
- powerupgaming.co.uk: 200. User-agent * disallows /wp-admin/ only, Crawl-delay 10 (honoured); many named bots blocked, not ours.
- dignitas.gg: 200, User-agent * with no Disallow.
- esports.gg: 200, checked, nothing fetched. 1v9.gg: robots request timed out; not used.
- deadlock.wiki, youtube.com, reddit.com, Firecrawl tools: not touched.

### Searches (WebSearch tool, used for URLs only)
1. Deadlock Paige guide written Eternus Ascendant build tips
2. Deadlock Infernus guide steam community guide high rank
3. Deadlock Rat King guide how to play
4. Deadlock Haze guide how to play tips blog
5. Deadlock Warden guide build abilities tips
6. Deadlock Rem guide build abilities tips
Results were mostly guide/stat sites; no Steam community guides or personal high-rank blogs surfaced.

### Fetches
- deadlockbible.com sitemap.xml -> sitemaps/en.xml (2,364 URLs: guides, heroes, items, matchups, patches). Fetched guides: laning, souls, objectives, teamfights, wave-management: all OK (248-596 words). Fetched /heroes/paige/ and /heroes/paige/laning/: OK but stat tables plus 3-4 templated tips; deleted, skipped as stat pages (so no other deadlockbible hero pages fetched).
- mobalytics.gg/deadlock/paige-guide: 403, host dropped (7 other URLs skipped).
- games.gg: deadlock-<hero>-guide guessed URLs: 404 for paige, infernus, warden, rem; OK for rat-king, haze, drifter, bebop. Then URLs from search: paige-hero-guide OK, infernus-deadlock-guide-abilities-upgrades-best-items OK, warden-deadlock-guide-abilities-upgrades-best-items OK, deadlock-guide-mastering-rem OK.
- dodge.gg: /news/deadlock/<hero>-build-2026: all 404 (wrong path). /deadlock/news/<hero>-build-2026: OK for paige, infernus, warden, rem, bebop, haze, drifter and 26 other heroes (seven vindicta lady-geist abrams wraith mcginnis paradox dynamo kelvin holliday calico grey-talon shiv ivy yamato lash viscous pocket mirage vyper sinclair mina venator victor billy graves); 404 for rat-king, mo-and-krill, the-doorman.
- powerupgaming.co.uk Rat King guide (2026-10-08): OK, 10 s gap.
- dignitas.gg Warden guide (dated 2025-01-05): OK.
- Total saved: 48 pages (5 bible, 8 games.gg + ... see playbook/sources_fetched.md Run 3 table). Priority heroes all have 1-2 sources; Rat King has games.gg + Power Up Gaming only.
- Header fields for patch/topic filled by a regex pass; rank is "not stated" everywhere.


## Run 4 (Firecrawl)

Tools: Firecrawl connector, alexandria providers scrapecreators youtube/search (1 credit), fiber-ai youtube/transcript (20 credits) + scrapecreators youtube/video (1 credit) per video, scrapecreators reddit/search-posts and reddit/post-comments (1 credit each). No direct youtube.com or reddit.com requests. deadlock.wiki not touched. Helper scripts: data_tools/save_firecrawl_yt.py (transcript+video pairs -> data/sources/yt_<id>.md) and data_tools/save_firecrawl_reddit.py (jq-rendered threads -> reddit_<id>.md). Large results were saved by the tool to a local file; the video-search and reddit-search/post results were kept in a remote workspace and read back with the free firecrawl bash (jq) capability (0 credits).

### YouTube searches (all type=videos; 1 credit each, running total after the batch)
1. Batch of 10 (uploadDate this_month): "Deadlock macro guide eternus" (over_20_min and between_3_and_20_min), "Deadlock itemization guide how to think", "Deadlock coaching session ascendant review", "Deadlock how to climb rank eternus tips", "Deadlock laning phase guide", "Deadlock farming guide jungle souls", "Deadlock when to fight teamfight decision making", "Deadlock counter building items explained", "Deadlock VOD review commentary rank 1". 10 credits, total 10. Result: about 190 videos, filtered to length >= 6 min by jq.
2. Batch of 8: this_week "Deadlock guide eternus", "Deadlock coaching", "Deadlock macro explained", "Deadlock items build explained why", "Deadlock new patch analysis tier list reasoning"; this_month "Deadlock ascendant gameplay breakdown explained", "Deadlock mid boss rotations objectives guide", "Deadlock how to play from behind comeback". 8 credits, total 18.
3. Hero batch of 5 (this_month): "Deadlock Warden guide eternus", "Deadlock Rem guide support", "Deadlock Bebop guide", "Deadlock Haze guide how to play", "Deadlock Paige guide how to play". 5 credits.
Search note: publishedTime in search results is derived from a relative string; the header dates in the files come from the video metadata call.

### Reddit searches (reddit/search-posts, trim, 8 credits in one batch)
"Deadlock itemization what to buy" (top and relevance, month), "Deadlock macro rotations objectives" (top, relevance), "Deadlock counter items how to beat" (top), "Deadlock laning farming tips eternus ascendant" (relevance), "Deadlock patch November 26 items meta discussion" (top), "Deadlock guide how to climb" (top). Search is site-wide, so many results were off topic (other subreddits); jq filtered to subreddit matching deadlock and >= 6 comments. Only r/DeadlockTheGame produced usable threads (r/DeadlockGame results were small). Note: sort=top for the month mostly returned memes and hero concepts; strategy threads came from relevance.

### Fetches
- Video pairs, 63 videos fetched, all OK, 21 credits each (1323 total): -KOAn9KF2ls zT3dcwlxufE Dd9EG1Zn1U8 l5wKOegakd4 (84); 3vrr5wzCAbQ 2nnVJR_gCqM X5KmzW3tbYI gwEul-FAWUk YUPVyxAro2Q kpXw-CsLp2o nkpDMW4bi9Y zERLgyPkGMg (168); 7LJTu0xNcIw WX-j7kwZtEk u_Sieyq31sQ tqdUnJ0W9s4 sbHLsjvtn-A 1pnA523Or_w ZuDZghmBX54 eAVaSUS2hiA (168, first save script run crashed on a console encoding error for an emoji title, fixed and rerun, no extra credits); zxJyhMbDtmE fYAnjrHmCJk (42); zHpRmHf_3Jo -15uvr9T5f0 cfkVK0JAH_0 6QUckxgfuzw; 3dmdfiTiuKI mOyPbucB8NI SntfDJYhb5Y -k9wju_Q_pA; QIy7P1Y4jOI cvj2B44dt10 _vn3iy98W3Q J_4lqe2WleQ; RBHxNcSuyew GIRquG8svd8 lkK2pqSEEhk uomBmXDOpNM; MQhxKCADVjE zjnLopdtpdg yEIh0cOCwYI YpjZEX3cLDU; kr7A_AvsYgQ Mb5HddaRRxU rFwmwQkhpl8 wQCYfKbIkW4; Wc1Se8e2gzU TS8dnbUZlV8 QpUUlNRkZMM bTmz73FkXN0; -lEyasEsFZg ptd5MmdqIZE UDgvtNz5TdU potvERMntjI; GdJj4eTx-4I DLZ3Lg5a--s f4s_56MZ2H8 sY0iicBlgcs; vN2POqkv0fk 7zxDcfTBLOI Cw9C_NjaWPE Zb-iXFxVPMg oD-pjHIWrKI (hero guides, 105). Each 8-call batch of 4 videos cost 84.
- Failure: one batch of 8 videos (168 credits) was refused before running with HTTP 402 insufficient_credits ("needs up to 168 credits"), no credits spent. A batch of 2 videos (42) then ran, and every later batch of 4 videos (84) ran. The daily credit pool message said it refreshes in about 21 h. Not re-tried unchanged; batches were made smaller.
- Reddit threads, 26 new fetched OK (1 credit each, 28 credits for 28 calls): 1y674tb 1y61u5z 1yar2nr 1yazqwb 1ybro39 1ybvb01 1y9vh6e 1yao0cg 1yik0a9 1yhc3om 1yfw18w 1yiudmg 1yc1mxr 1y76i38 1y6tja5 1ybmkrq 1yg3nb7 1ycdcpc 1ygt0en 1yh8lkf 1ydnfbg 1yevb15 1ybl839 1yhv7mh 1yfyaja 1y6fpdl. 1ycqbaf ("For begginers: do not counter buy") returned an empty post and no comments (1 credit, not saved). 1yar2nr was requested twice by mistake (1 credit wasted).
- Videos not saved: none failed. Videos skipped on purpose: gameplay VODs (Cursed Apple POVs, Deadlock Pro), build lists, tier lists, under 6 minutes, non-English other than Xhitoman (Portuguese counter guide) and one Russian-language rank guide (7zxDcfTBLOI).

### Totals
- Credits: YouTube searches 23, Reddit searches 8, transcripts and video metadata 1323, Reddit threads 28 = 1382 (reported by the tool per call; the 402 refusal cost 0).
- New sources: 63 videos (49 distinct channels, at most 3 per channel) + 26 Reddit threads = 89. Date range: videos 2026-10-03 to 2026-12-12, threads 2026-11-26 to 2026-12-12 (all post-patch). 41 of the videos are dated 2026-11-26 or later; 22 are 2026-10-03 to 2026-11-25 (pre-patch).
- Sources table: playbook/sources_fetched.md, section "Run 4 (Firecrawl, recent videos and Reddit)".


## Run 5 (Firecrawl, filling thin spots)

Same providers and helper scripts as Run 4 (data_tools/save_firecrawl_yt.py for transcript+video pairs, data_tools/save_firecrawl_reddit.py for jq-rendered threads). No direct youtube.com or reddit.com requests; deadlock.wiki not touched; no provider terms accepted. Large results were saved by the tool to a local file; the fiber-ai transcript option is `videoId` (not `url`). Reddit threads were rendered in the Firecrawl bash workspace with jq (AutoModerator removed, replies flattened); for the second Reddit batch a padding field was added to the jq output so the result was large enough to be saved to a local file.

### YouTube searches (scrapecreators youtube/search, type=videos, 1 credit each; 28 credits)
Batch of 12 (this_month unless noted): "Deadlock mid game decision making guide" (over_20_min and between_3_and_20_min), "Deadlock Soul Urn guide when to take", "Deadlock Mid Boss Rejuvenator timing guide", "Deadlock playing from behind comeback guide", "Deadlock playing with a lead how to close out game", "Deadlock teamfight target priority positioning guide", "Deadlock how I think about builds itemization", "Deadlock coaching session VOD review mistakes", "Deadlock lane trading harass guide", "Deadlock counter buying after patch November 26", "Deadlock coaching review ranked game explained" (this_week; returned 1 non-Deadlock result). 12 credits.
Batch of 10: hero guides for Warden, Rem, Paige, Rat King; "Deadlock Dynamo Seven Sinclair Shiv guide eternus"; "Deadlock Eternus coaching explained mistakes" (this_week, empty); "Deadlock Eternus coaching session" (over_20_min); "Deadlock objectives walkers patron rotations explained"; "Deadlock Haze Bebop Infernus Holliday guide after patch"; "Deadlock itemization reasoning why buy this item eternus" (this_week, empty). 10 credits.
Batch of 6: "Deadlock Holliday guide", "Deadlock Dynamo guide how to play", "Deadlock Seven guide how to play", "Deadlock rank 1 coaches viewer game mistakes explained", "Deadlock Mina Lady Geist Yamato Vindicta guide eternus", "Deadlock Mid Boss fight timing Rejuvenator decision" (3-20 min). 6 credits.
Results were read back with the free firecrawl bash capability (jq): filtered to length >= 6 min and not already in data/sources. The searches were noisy (non-Deadlock results mixed in).

### Reddit searches (reddit/search-posts, trim, 8 credits, one batch)
"Deadlock itemization theory build why" (relevance), "Deadlock macro mid game objectives rotations high elo", "Deadlock patch November 26 itemization changes impact", "Deadlock behind in souls what to do comeback snowball" and "Deadlock Warden Rem Paige Rat King how to play tips" (comment_count), "Deadlock Mid Boss Rejuvenator when to take", "Deadlock Soul Urn", "Deadlock teamfight positioning target priority" (relevance); all timeframe month. Search is site-wide; jq kept r/DeadlockTheGame, r/DeadlockGame and r/SilverMainsDeadlock posts with >= 8 comments that were not already saved. Only the first two subreddits yielded threads taken (r/DeadlockGame: 1y5hfg0).

### Fetches
- Videos, 45 saved, all OK, 21 credits each (945 credits): jaUUre3I1DU iWpbaSo3Ilw o6LRaHE_ZUI if_CTS0gfOA; QyTYqL7dbdI m2AAaMPxBAA wXBAL_3rMNw L1ExvVbMWKU; ymOBiB-SpvY p_vAPYoeyuA nMzPyGWUtIc _s2FMTkSHfA; MRKAc138ry8 AV-XutD2kfE lgHen5ZtxOk zY3FIfvOQ2g; UcfJFweSrWo SaWE1oSOQwE FacOeXFs3qU VEw--wlarxM; 6mWQhT7YkTY OjS5-QKQJAY ww1W4N6_tsU Ne2dXJbxWD8; 10KR0H9Ef8g umgzF_oKRWk v3Kk16Cq1LE d1csS3QTzFU; 30lXEC9NgJ8 kthi1t_pR28 7Q5GSaFP0Wo NNbrCxDiS4o; 6d-6FmQcKvI ljHGcswETEM _IM6qho1sYk CgQgnmJy9F0; ob6P3Dszvjw qlRK8rrn55M 7O_6-WAqi88 9SdKexOqOo8; 5jVFL1h4-KQ eGhHmBzDqZA RwLNL_n9u6g 1b4gSpJqEzI iNCoERLWPzg (batch of 5 = 105). Batches of 4 videos (84) all ran; no 402.
- Failure: the first batch of 4 pairs used the option `url` for fiber-ai youtube/transcript, which needs `videoId`; the 4 transcript calls were rejected (400 missing_option, no charge) but the 4 youtube/video calls ran (4 credits wasted); the batch was rerun with videoId.
- Reddit threads, 25 saved (1 credit each, 25 credits): 1y2732i 1ygjfcv 1y9j0iq 1ydlxmt 1y5hfg0 1y7u934 1y6ckdc 1y4yo29 1yfzvob 1y5eiou 1yifj8s 1y383vo 1yb09pb 1yarj6g 1yh3qiz 1yc8mwg 1y63zts 1yjaus6 1y3mm5p 1xz1s7e 1y3h3v7 1ybdsqi 1xvh603 1y4rrtn 1ydtqyo. Thread 1ygjfcv is an image post (title and a short self text only).
- Skipped on purpose: gameplay VODs (Deadlock Pro, Cursed Apple, Coach Fel stat-title videos beyond three), tier lists, build showcases and videos from channels that already had 3 sources (Midknight, DuckFilms, AndrewChicken beyond d1cs, pot_dl beyond AV-XutD2kfE), videos under 6 minutes, non-Deadlock results. One saved video is Spanish (10KR0H9Ef8g).

### Totals
- Credits (reported per call): YouTube searches 28, Reddit searches 8, transcripts and video metadata 945 + 4 wasted video-only calls, Reddit threads 25 = 1010. Running tally after each stage: searches 12 -> 22 -> 28 (+4 wasted), 8 videos 110, 12 videos 194, 16 videos 278 ... 36 videos 698 (+8 Reddit searches), Reddit threads 731, final 1010.
- New sources: 45 videos from 39 distinct channels in total across the run's videos and threads (channel count counts the video authors), 25 Reddit threads = 70 sources. 34 of 70 are dated 2026-11-26 or later (19 videos, 15 threads). Date range: videos 2026-11-12 to 2026-12-11, threads 2026-11-13 to 2026-12-12.
- Sources table: playbook/sources_fetched.md, section "Run 5 (Firecrawl, filling thin spots)".
