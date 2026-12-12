# Live data research log, 2026-12-12

Tools: WebFetch (page read), WebSearch (standard). deadlock.wiki was not fetched. No personal info in any request.

1. WebFetch dev.overwolf.com/ow-native/.../deadlock -> OK. Features gep_internal/game_info/match_info, roster/items/item_draft/shop_open/shop_tab fields, events. No game id, no whitelisting info, items coverage not stated.
2. WebSearch "Overwolf Deadlock game events roster items shop_open GEP" -> list of docs pages; summary wrongly said shop_open unconfirmed (fetched page contradicts it; page wins).
3. WebSearch "Deadlock Valve game state integration gamestate_integration cfg" -> only CS:GO/Dota 2 GSI pages; no Deadlock GSI evidence.
4. WebFetch github.com/overwolf/events-sample-app -> README only says yarn / yarn start; nothing on Deadlock or whitelisting.
5. WebSearch Deadlock game id -> no id; found Overwolf Deadlock apps list (Deadlock Coach, Statlock, Deadlock Labs, Companion), tracker.gg desktop app.
6. WebSearch unpacked/whitelist/approval -> pointed at Rushster/sample-app README and ow-electron dev-mode page.
7. WebSearch ow-electron Deadlock -> nothing specific.
8. WebFetch dev.overwolf.com/ow-electron/.../deadlock -> page exists; sample payloads use gameId 24482; sample app link events-sample-app; no requirements.
9. WebFetch ow-electron dev-mode guide -> Windows, ow-electron-builder >=26.9.0, ow-electron >=39.8.10, Developer Console account needing approved app idea, env OW_CLI_EMAIL / OW_CLI_API_KEY, no signing for dev mode, no cost mentioned.
10. WebFetch ow-native games-ids -> 404. 
11. WebFetch Rushster/sample-app -> README: must be whitelisted as Overwolf dev to load unpacked.
12. WebSearch "24482" Deadlock -> no confirmation; listed Overwolf Deadlock apps.
13. WebFetch ow-native whitelist-your-account -> 404. whitelist-your-app -> 404. ow-native/reference/.../deadlock -> 404.
14. WebSearch -condebug/console.log/replay -> deadem (demo parser), esports.gg replay download guide, deadlocklabs replays; no console.log purchase evidence.
15. WebSearch Deadlock overlay apps -> Statlock Overlay, Deadlock Labs, MetaBot.GG Desktop, tracker.gg desktop app, Deadlock Signal, Patron's Eye.
16. WebSearch Valve third-party stance -> Tracklock restriction coverage; one reported ban anecdote via gamingdeputy (not fetched).
17. WebSearch HUD OCR github -> Patron's Eye found; no other Deadlock OCR repo.
18. WebFetch deadlocktool.github.io/PatronsEye -> OCR overlay, screen read only, borderless windowed required, claims VAC safe.
19. WebFetch gamesradar stat-tracking article -> body truncated; no Valve wording.
20. WebSearch whitelisting docs -> Electron docs: app idea submission/approval; forum thread: email dev relations (thread fetch failed: DNS error on discuss.developers.overwolf.com).
21. WebSearch events status -> status JSON endpoint game-events-status.overwolf.com/gamestatus_prod.json.
22. WebFetch status JSON -> Deadlock game_id 24482, state 1, issue code 101 "Partial availability", min GEP 314.2.4, no per-event states, no date.
23. WebFetch ow-electron Deadlock page again -> roster example is local player (is_local true, WARDEN, Sapphire); items example is one player "Bot3", steam_id "0", no is_local; coverage not stated.
24. WebFetch github.com/DeadlockTool/PatronsEye -> only index.html + logo visible, no languages, no license; source existence unconfirmed.
25. WebSearch GSI Deadlock (second) -> nothing.
26. WebSearch -condebug -> Valve launch options page: -condebug writes console.log; Deadlock cvar list note; log path for Deadlock unconfirmed.
27. WebSearch Valve overlay statement -> no official statement found; tracker restriction coverage (dotesports, pcgamer, dexerto).
28. WebFetch obsproject.com/kb/game-capture-troubleshooting -> no Deadlock content; CS2/Destiny 2 advice: windowed/borderless or Window Capture; fullscreen stops rendering when minimized.
29. WebFetch pcgamer tracker article -> body truncated. WebFetch Valve dev wiki Deadlock console list -> 403.
30. Mistake: wrote a stray placeholder file at C:\Users\Soren\deadlock-coach-placeholder, then deleted it (verified gone). No other files touched.
