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
