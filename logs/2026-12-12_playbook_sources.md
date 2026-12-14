# Activity log: playbook sources (2026-12-12)

1. Read `AGENTS.md` lines 14-43 (v1 approach section). OK.
2. Grep for bracketed tags `[...]` in `playbook/`. Result: 2 files, 6 distinct labels: itemize-video, counter-video, reddit-counter-thread, eternus-25, build-adherence, game-files@6913.
3. Glob `sources/**`: 3 files (1 reddit json, 2 YouTube transcripts). Glob `playbook/*`: itemization.md, counter_buying.md (no sources.md yet).
4. Grep `AGENTS.md` for "v1 approach": found at line 16.
5. Read first 25 lines of both transcripts (each is one long line, so whole text was returned). OK. Neither has a title, author name for the counter video, date or rank.
6. Read the first 40 lines of the reddit json via PowerShell. Parsed it with ConvertFrom-Json: post title, author (a Reddit user), created_utc 1792260065 (2026-10-17), 14 comments, has_more=true. Listed `logs/` (existing: 2026-12-12_mechanics.md).
7. Read the top of both playbook files for tag definitions (itemization.md lines 1-16, counter_buying.md 1-14). Grep on itemization.md found the line saying tags are defined in playbook/sources.md.
8. Grep `ontology/playbook_seed.json` for the video id/title: found title "How to Itemize Correctly | Eternus Deadlock Guide", speaker Midnight, for fg7HpLxL80A only. Nothing for Zb82rYYumbY.
9. ToolSearch to load WebSearch and Parallel `web_search`. Loaded both. Used only the Parallel `web_search` tool (mcp 80412ada...).
10. web_search (Parallel), 3 queries in one call: "Deadlock itemization guide Eternus 2026", "Deadlock counter items guide youtube", "Deadlock advanced itemization guide Midnight part 2". Returned 10 results. Kept 6 YouTube (YinpOpNjpLg, Re9kWOCJXMY, wjXSMp2RBiY, Fjj10RrvaJM, 5ibzcDgz_bI, C3yn9SdVHZ8); also took KX5pU9tOuwQ (GuyWitaMustache counter-buying) from the related-videos list inside the sjymmnMc3tY result. Dropped: KTrfhCy_M-E and SOJAxLLCtyI (Graves-only guides, no stated rank), sjymmnMc3tY (Apollo build, not itemization-focused), gamesfuze.com counter-item article (not YouTube/Reddit, auto-generated style). Other related-video titles in the snippets had unclear dates, so I did not list them.
11. web_search (Parallel), 3 queries in one call: "reddit DeadlockTheGame itemization guide Eternus", "reddit DeadlockTheGame what to buy against counter items", "site:reddit.com DeadlockTheGame item build guide Ascendant". Returned 10 results. Kept 5 Reddit threads (1uwr4g4, 1yg2vzp, 1yemlsy, 1ybs84q, 1wrjxdn). Dropped: 1s7ysp4 (earlier post by the same tool author as the source thread, 2026-03-30), 1up6k51 (defensive item count, July), 1yf4db0 and 1yf4cyo (beginner question, no answers shown), 1ygziuk and 1ygtmkl (undated, beginner questions).
12. Wrote `playbook/sources.md` (3 matched sources, 3 unmatched tags, 12 candidates). Wrote this log.

Failures: none. Limits: no web page was fetched. The KX5pU9tOuwQ upload date and all candidate rank claims come from search snippets only. Counter-video title and author are not available in the repo, so they are left blank.
