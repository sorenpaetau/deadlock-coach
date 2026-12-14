# What similar tools did: MOBA coaches, companion apps, trackers (research log, 2026-12-13)

Job: what have item/coaching tools for MOBAs and similar games done, what worked, what failed, and what
that means for this project's buy-time suggestion and post-match review. Sources fetched on 2026-12-13;
each claim carries the source's own date where it has one. "Stated" = the source says it. "Inferred" =
my reading. "Unverified" = could not confirm from a primary source.

---

## Summary: ten things that matter for our design

1. **Every mainstream in-game item recommender is a win-rate table keyed on hero (and sometimes enemy
   hero).** Dota Plus, Blitz/Mobalytics builds, Soulbound, Deadlock Professor/LensLock, Deadlock Build
   Advisor, Dota Coach's counter items. None reasons from mechanics. The recurring complaint is the same
   everywhere: it recommends what wins on average, not what this game needs (Lifestealer vs Phantom
   Lancer; "Khanda + Rapier as support"; "if you buy Dagon at 8 minutes you'll probably win, doesn't mean
   it's realistic"). This is the gap the project is aimed at, and nobody visible fills it.
2. **The one design that ranks items against the live enemy team *and labels why* is the one to copy.**
   Hexgate (LoL, 2026) ranks the situational items viable for your champion against the five enemies and
   tags each with a short reason ("Heavy AD", "Healing", "Heavy CC"); you still choose. That is "highlight
   the decision, give choices, say why" in one line per item.
3. **Voice/LLM live coaches have failed so far, for product reasons more than tech.** Backseat AI
   (Tyler1, 2024) shut down by mid-2025; players called it a novelty, annoying to hear mid-game, wrong
   about basic facts (misread roles), and paid by subscription. Hobby LLM coaches posted to Reddit
   (2025-26) were mostly met with "AI slop" hostility and security worries, not with feedback on advice.
4. **Silence is a feature.** The hobby builders who thought hardest (Dota "coach that knows when to shut
   up", ROSHIQ) converged on: suppress low-confidence advice, never fire stale tips after a lag, word tips
   as tendencies ("if you're not behind on farm..."), always speak for rare high-value moments. Our
   shop-open trigger already gives us the natural moment.
5. **Publishers draw the line at three things, consistently:** reading hidden client state (Valve's
   2023 Dota bans; Riot's memory block from 2026-10-06), information the player could not see
   (enemy ultimate/cooldown timers: Riot banned them 2025-03-13; Overwolf's Riot rules), and
   *conclusions drawn for you during play* (Riot: "Drawing conclusions for you during gameplay"; Overwolf
   for LoL: no "notifications that dictate player action based on the current game state"). A buy-time
   "buy X" is close to the third line in Riot's games; Riot's own carve-out is "may highlight decisions
   that are important and give multiple choices". Offering 2-3 options with reasons is both the safer
   and, per finding 2, the better design.
6. **Valve's Deadlock stance is unstated; its actions point one way.** No Valve statement on overlays or
   companion apps for Deadlock was found. In Nov 2025 Valve cut deadlock-api's data access; deadlock-api
   now relies on a volunteer-installed "ingest" tool that, by its own README, **reads match salts from the
   game's memory while Deadlock runs** (read-only, can be turned off). Our post-match pipeline depends on
   that API. Valve's 2023 Dota wording was "any application that reads data from the Dota client as you're
   playing games" can get your account banned. We never read memory; but we should never tell users to
   install the ingest tool with memory reading on, and should expect the API to be fragile.
7. **Stats layers change how people play and publishers sometimes push back on that.** Riot banned
   TFT augment win rates (patch 13.12, 2023) to reduce "solving", later called the ban "naive" and changed
   course (dotesports; details unverified). Deadlock players on Reddit (Nov 2025) guessed Valve cut the
   API because win-rate sites were shaping hero perception. This supports the owner's "rules and numbers
   first, consensus as a separate layer" choice and argues against showing win rates in the live panel.
8. **Post-match tools that players credit with actually changing behaviour nag about one concrete,
   repeated, fixable habit** (Blitz: "it kept yelling at me about warding" -> vision score up; LensLock:
   "over your last 50, one thing to work on, with a tip"; ROSHIQ: "what went well and one main mistake").
   Long reports and per-match ratings are not what people cite.
9. **The Deadlock niche is crowded on the stats side and empty on the reasoning side.** As of Dec 2026:
   Deadlock Coach (Overwolf, 42k downloads, rating 3.4, "doesn't give me any idea where to improve"),
   LensLock (ex "Deadlock Professor"), Soulbound, Statlocked Overlay, Deadlock Companion, Tracker.gg,
   Metabot, Statlocker, Tracklock, Deadlock Build Advisor (GitHub). All stats-driven. Also: the name
   **"Deadlock Coach" and the domain deadlock.coach are taken** by an existing commercial app.
10. **Chess review is the right model for "explain the better move", including its failure mode.**
    Chess.com Game Review labels moves by change in win probability and explains in words; a long-standing
    complaint is that it calls one move "best" when the top several are practically equal. For us: when
    two buys are close, say they are close; don't crown one.

---

## Per-tool notes

### Dota 2

**Dota Plus (Valve, subscription; in-game).**
- Data: first-party, inside the client; sees everything the client shows.
- Buy time: a suggested-item slot in the shop that updates during the match plus hero guides. Players
  describe it as automated from hero + win rate + the lane marker you drop on the map, drawn from players
  around your skill level ([TrueDoTA2, 2022](https://www.reddit.com/r/TrueDoTA2/comments/spuh90/dota_plus_builds/);
  [learndota2, 2024](https://www.reddit.com/r/learndota2/comments/19akwiu/dota_plus_item_recommendations/)).
  The client's own description, as quoted by a 2020 poster, calls it machine learning on a per-game basis
  ([learndota2, 2020](https://www.reddit.com/r/learndota2/comments/euzd5q/are_the_dota_plus_assistant_itemskill_build/)).
  Valve's primary description: not found (one search failed), so the mechanism is per players, unverified.
- Adapts: partially. One player saw it switch Moon Shard -> BKB after a lost fight (2022); others say
  guides don't react to matchups (Lifestealer vs Phantom Lancer got treads/armlet/deso, 2020).
- Why: no explanation. Players repeatedly say "learn why items are bought, not just follow" (2026 reply
  in the 2024 thread: dispelling Necro's ghost form with an early dispel item, never recommended).
- Complaints: skill-bracket data leaks bad builds ("Khanda + Rapier as support!"); win-rate-optimal
  is not realistic ("Dagon at 8 minutes"); role confusion when the lane marker is wrong. Praise: "80% of
  the way" for a hero you don't know ([learndota2](https://www.reddit.com/r/learndota2/comments/gu5uwb/how_good_are_dota_plus_builds/), snippet only).

**Dota Coach (dotacoach.gg, Overwolf, premium).**
- Data: Overwolf events + public profiles.
- Buy time: "counter items against each enemy hero" — a static per-enemy list, not a per-state pick
  ([features page](https://dotacoach.gg/en/app/features), fetched 2026-12-13).
- Delivery: audio and text tips about your hero and enemies, many timers (Roshan, runes, buybacks,
  enemy ultimates, glyph), pull/stack notifications, real-time KDA/GPM vs peers.
- Complaints: "buggy", overlay trimmed so the counter-item picker could not be used
  ([learndota2, 2022](https://www.reddit.com/r/learndota2/comments/uu25yh/question_about_item_build_guide_and_third_party/));
  the top reply argued such tools may make you worse "by not teaching you why".
- Note: tracking enemy ultimates/buybacks is exactly the kind of feature Riot banned in LoL in 2025.

**Dotabuff / Stratz / OpenDota (post-match web).**
- Dotabuff (2017) added a lane outcome per parsed match, judged relative to your lane opponent, not
  absolute, because a solo offlaner vs a trilane "loses" on raw numbers
  ([Dotabuff blog, 2017](https://www.dotabuff.com/blog/2017-10-09-analyze-your-laning-stage)); commenters
  pushed back on role weighting. Stratz sells "AI-powered" metrics (IMP, win probability by minute, lane
  advantages) ([Stratz KB](https://stratz.com/knowledge-base/General/What%20are%20some%20of%20the%20benefits%20to%20using%20STRATZ%20over%20Dotabuff%20or%20OpenDota%3F), snippet).
- Worth stealing: an OpenDota MCP server (third-party) that recomputes win rates from raw counts and
  attaches a 95% interval and a low-sample flag to every row "so agents quote numbers honestly"
  ([glama listing](https://glama.ai/mcp/servers/yuxiang115/opendota-mcp), snippet).

**Gosu.ai (Dota/CS AI assistant, 2017-2022).** Watched users' replays and sent post-match advice; Google
Cloud case study claims 500k+ active users. A competitor page says it shut down in March 2022
([reso-ai](https://reso-ai.com/gosu-ai-alternative), snippet; not a primary source, unverified). Its
visible community presence (2019) was human-written guides by an ex-pro analyst, not AI output
([learndota2, 2019](https://www.reddit.com/r/learndota2/comments/cdhi1c/gosuai_rlearndota2_small_introduction/)).
Inferred: even the "AI coach" leaned on expert-written content to be credible.

**What Valve banned in Dota (2023).**
- 2023-02-21: 40,000+ accounts permanently banned for software that read information the client uses
  internally but does not show; Valve planted a honeypot data region read only by such tools. Valve's
  stated rule: running "any application that reads data from the Dota client as you're playing games"
  risks a permanent ban, pros included ([Valve, dota2.com](https://www.dota2.com/newsentry/3677788723152833273)).
- 2023-02-28: an update disabled `record` and many console commands in matchmaking "that could be used
  to introspect client state", and hid player profiles during the pregame phase, which broke Overwolf
  lobby scouting (most-played heroes, smurf flags, ban suggestions)
  ([esports.gg, 2023](https://esports.gg/news/dota-2/dota-2-update-kills-third-party-applications-including-overwolf/)).
  Overwolf's Dota rules now require hiding other players' names/Steam IDs until picking ends
  ([Overwolf Dota compliance](https://dev.overwolf.com/ow-native/guides/game-compliance/dota-2/)).
- Why it crossed the line (stated): hidden information. Why scouting was cut (inferred from the patch):
  Valve disliked pregame metagaming/target banning. Note Valve did not ban Overwolf users.

**Hobby / open-source Dota coaches (2025-26).**
- "Coach that knows when to shut up" (open source, Dec 2025): confidence score on every suggestion,
  low-confidence suppressed, "farm and wait" as an explicit state, tracks whether you follow advice and
  speaks less if you do, always speaks for game-ending windows; post-game separates critical misses from
  optional ones ([r/DotA2](https://www.reddit.com/r/DotA2/comments/1pz8oru/i_built_a_realtime_dota_2_coaching_system_that/)).
  Reception: AI-written code, it asked for Steam username and password (top comment), "AI slop". No one
  reported using it.
- ROSHIQ (open source, GSI only, Nov 2026): tips "shouldn't nag or lie", no stale tips after lag,
  tendency wording; post-match "what went well and one main mistake", compared only with your own games
  in the same role. Only reply: build suggestions were "far off the meta"
  ([r/learndota2](https://www.reddit.com/r/learndota2/comments/1xra5ue/i_made_a_free_opensource_dota_2_helper_that_only/)).
- LaneMind (Apr 2026, GSI + stats APIs, LLM calls): commenters split; one said telling you who is near and
  what items enemies have "blurs the lines of too much assistance"; one wanted multi-game repeated-mistake
  feedback ([r/DotA2](https://www.reddit.com/r/DotA2/comments/1slheey/i_built_a_dota_2_coaching_overlay_looking_for/)).

### League of Legends

**Riot's policy (primary).**
- Support article (2025-02-10): forbids tools that give a measurable advantage: exposing obfuscated
  info, botting/scripting, "Drawing conclusions for you during gameplay (ie we want to see you play the
  game first, then analyze and reflect later!)", and altering field of intelligence
  ([Riot support](https://support.riotgames.com/en-us/riot/events/third-party-applications)).
- Developer policy: products "should increase, and not decrease the diversity of game decisions (builds,
  compositions...)" and "should not remove game decisions, but may highlight decisions that are important
  and give multiple choices"; no info not present in the client that gives an edge (enemy ult cooldowns
  named); no MMR calculators ([developer.riotgames.com/docs/lol](https://developer.riotgames.com/docs/lol), search snippet).
- Overwolf's Riot page (current): strictly prohibited for LoL: power-spike alerts ("X hit level 6"),
  "notifications that dictate player action based on the current game state", enemy ability and summoner
  cooldown tracking, ultimate timers; ranked champ select must be anonymised. TFT: no augment or Legend
  win rates. Valorant: no spike timers; private apps no longer accepted
  ([Overwolf Riot compliance](https://dev.overwolf.com/ow-native/guides/game-compliance/riot-games/)).
- Timeline per a vendor blog (Hexgate, 2026-10, has a stake; Riot pages linked where it could):
  2025-03-13 enemy ult timers banned (apps lose API key); 2025-05-29 no ads in overlays/loading screens;
  2025-10 streamer mode hides names in third-party apps; 2026-10-06 game-memory access blocked by default
  for unknown apps, approved apps have until April 2027 ([Hexgate](https://hexgate.app/blog/can-you-get-banned-for-lol-apps/)).
  The memory block is confirmed by Riot, which cites AI-assisted reverse engineering growing cheats and
  bot farms, and says the block itself causes no bans
  ([Riot support, 2026-09-29](https://support.riotgames.com/en-us/riot/performance/game-memory-access-removed-for-third-party-apps)).
- Player reaction to the 2025 crackdown (r/leagueoflegends, May 2025, 1.8k upvotes): broadly welcomed;
  the ad ban read as the real target ("banning your ability to make money off of overlays")
  ([thread](https://www.reddit.com/r/leagueoflegends/comments/1kzhjzg/devs_cracking_down_on_overlays_is_one_of_the_best/)).
  Many want jungle timers built into the game instead.

**Blitz, Mobalytics, Porofessor, U.GG, OP.GG.**
- Data: Riot APIs, the League client (champ select), Riot's Live Client Data API in game (served locally
  by the game). Overwolf for Mobalytics and Porofessor (Porofessor standalone since Dec 2025 per Hexgate).
- Buy time: aggregate builds chosen before the game (pro, Masters+, one-trick), with matchup notes;
  they do not re-rank against the enemy five during the game, per a competitor's comparison
  ([Hexgate vs Blitz vs Mobalytics](https://hexgate.app/blog/hexgate-vs-blitz-vs-mobalytics/), snippet; vendor claim).
- What users actually value (r/summonerschool, 2020): Porofessor lobby scouting (ranks, champ mastery,
  "invader" tag); Blitz post-game nags ("it kept yelling at me about warding" -> picks up control wards
  every back); rune import. "The build stuff and runes are whatever." Downsides: scouting used as "flame
  ammunition" and to let opponents "get into your head"
  ([thread](https://www.reddit.com/r/summonerschool/comments/iwff2k/are_apps_like_porofessor_facecheck_and_blitz_even/)).
  Overwolf apps: bloat, frame-rate complaints (snippet of [summonerschool 2023](https://www.reddit.com/r/summonerschool/comments/10nfv72/porofessor_vs_mobalytics_vs_blitz/)).
- Blitz "ban" in Feb 2025 was Marvel Rivals (NetEase classed its enemy-ult predictions as cheating), not
  League (Hexgate; secondary).
- Facecheck, iTero, Senpai: not researched in depth (budget); dropped. Senpai/iTero are older
  coaching-overlay products; unverified current status.

**Hexgate (LoL, 2026, vendor).** Live Client Data API + League client + reads your own screen with
Windows' built-in OCR for things the API lacks (ARAM augment cards, scoreboard position). In game it
ranks your situational items against the enemy five with a short reason tag per item; "You still
choose". No ads, no memory reading ([Hexgate](https://hexgate.app/blog/can-you-get-banned-for-lol-apps/)).
User reaction: not checked (no independent reviews fetched). It is the closest public design to our
buy-time panel, and a LoL precedent for screen-OCR as an accepted data source.

**Backseat AI (Tyler1, LLM + voice, 2024 - shut down by June 2025).**
- Pre-game tips, post-game analysis, live voice commentary with a Tyler1-style persona
  ([ONE Esports](https://www.oneesports.gg/league-of-legends/tyler1-backseat-ai-coaching/), snippet).
- Shutdown thread (r/loltyler1, June 2025): a novelty you use a couple of times; tiring to hear a voice
  over gameplay; monthly subscription disliked; "nonsense" output; one user noted it misread roles
  (warned about the wrong jungler) months after launch; one argued it should have started small with
  accurate core features; one noted the legal data limits make a useful live coach hard
  ([thread](https://www.reddit.com/r/loltyler1/comments/1l2769u/thoughts_on_the_shutdown_of_backseatgg/)).
  Official shutdown reason: not found (unverified).

**TFT build tools.** Riot banned stage-by-stage augment win rates on third-party sites in patch 13.12
(2023); Mortdog later called that "naive" and Riot changed course
([dotesports](https://dotesports.com/tft/news/mortdog-admits-tfts-ban-on-augment-stats-sites-was-naive-as-riot-changes-course), snippet).
Augment stats were again reduced later when augments left the post-game summary (snippet of a 2025
CompetitiveTFT thread; unverified). Takeaway: publishers treat precise "what wins" tables as
meta-flattening, and they wobble on it.

### Deadlock

**Valve's stance.** No Valve statement on overlays, companion apps or screen readers for Deadlock was
found (two searches). A Valve dev confirmed anti-cheat work on the official Discord in 2024 (thread title
only). Actions: in Nov 2025 Valve cut deadlock-api's access to match data
([r/DeadlockTheGame, 2025-11-03](https://www.reddit.com/r/DeadlockTheGame/comments/1onlsap/valve_has_cut_the_deadlock_apis_access_to_data/));
Valve gave no reason that I found. Community guesses: win rates shaping perception (Paige at 45% example),
unfinished game. Top-voted reaction: "The game is better off if statlocker is broken" (167); a security
professional warned against installing the ingest tool (155).

**deadlock-api-ingest (how deadlock-api gets data now).** Background tool on volunteers' PCs: scans
Steam's HTTP cache for replay URLs and submits match ids + salts; while Deadlock runs it also reads match
salts from the game's memory (read-only, `--no-memory` turns it off); while Deadlock is closed it logs
into Steam's Game Coordinator with saved Steam sessions to fetch friends' and missing matches
([README](https://github.com/deadlock-api/deadlock-api-ingest), fetched 2026-12-13). This is the supply
chain under our post-match review.

**Overwolf game events for Deadlock (official doc, current).** Roster per player (hero, level, K/D/A,
hero damage, healing, lane, ultimate ready, health, souls), `items` described as "list of every item
purchased by the players in the match", `incoming_damage` (panel open only), `shop_open`, `shop_tab`,
`item_draft`, `banned_heroes`, match clock
([Overwolf GEP Deadlock](https://dev.overwolf.com/ow-native/live-game-data-gep/supported-games/deadlock)).
Inferred: items cover all players (AGENTS.md said this was undocumented; the doc wording and LensLock's
"each enemy's souls and items" suggest yes). Note the roster exposes every player's health and ult
status, which the HUD does not always show for enemies; whether Valve is comfortable with that is unknown.

**Existing Deadlock apps (as listed on Overwolf, Dec 2026).**
- *Deadlock Coach* (Rho Technologies, deadlock.coach): "live stats on players and heroes" from recent
  matches. 42.2k downloads, 3.4/5 from 7 ratings. Praise: a new player liked seeing what to get against
  the enemy hero. Complaint: doesn't update in time, "doesn't give me any idea where to improve",
  hard to use ([Overwolf](https://www.overwolf.com/app/_rho_technologies_gmbh-deadlock_coach)).
- *LensLock* (formerly "Deadlock Professor"): in game a slim strip (team soul lead, your next item from
  the build you starred, next objective timer, farm pace vs similar players); pop-ups before objectives,
  when the enemy team builds heavily into gun or spirit, and when an enemy buys "something that changes
  the fight, like healing cuts or ult resets"; full panel only while you respawn or hold Tab. Desktop:
  each match vs players on your hero at your rank, and "over your last 50 one thing to work on". 327
  downloads ([Overwolf](https://www.overwolf.com/app/lenslock_team-lenslock)). The author's launch post
  (Mar 2026) pitched builds "from millions of matches, not just what some guide writer thinks"; first
  reply was "why Overwolf?"; Overwolf rejected the first submission for a bug
  ([r/DeadlockTheGame](https://www.reddit.com/r/DeadlockTheGame/comments/1ria8ap/deadlock_professor_a_free_companion_app_ingame/)).
- *Soulbound*: threat callouts (who is fed), live tips (tough lanes, "enemy ults ready", low-HP targets),
  item suggestions "what's winning on your hero right now", pre-match scouting of every enemy's win rate;
  "a steady layout that never jumps around mid-fight" ([Overwolf](https://www.overwolf.com/app/jackalope_digital-soulbound)).
- *Statlocked Overlay*, *Deadlock Companion*, *Deadlock Labs*, *Tracker.gg*, *Metabot* (second screen),
  *Statlocker*, *Tracklock*: stats and trackers; not examined further.
- *Deadlock Build Advisor* (GitHub, Nov 2026): reads the game's `console.log` (needs `-condebug`) to learn
  who is in the match and, per the author, what enemies bought, and suggests swaps ("buy X instead of Y,
  because Haze bought lifesteal"); scoring is item win rate vs these enemies minus the item's overall win
  rate, smoothed, from deadlock-api; one-click export via the in-game build-share format. Reception: mocked
  for Claude being a listed contributor; one joke reply; no usage reports
  ([r/DeadlockTheGame](https://www.reddit.com/r/DeadlockTheGame/comments/1xvdt6n/i_made_a_free_tool_that_builds_a_counterbuild/)).
  **This contradicts AGENTS.md's note that `-condebug` holds "nothing known to be useful"; worth a
  local check** (unverified; I did not test it).

### Other genres

**Chess (Game Review, DecodeChess).** Chess.com Game Review: key moves flagged, a coach bubble explains,
you can "Retry" a key move and get feedback on your choice
([chess.com help](https://support.chess.com/en/articles/8584089-how-does-game-review-work)). Move labels
come from the change in win probability and depend on rating; a long blog post explains why players are
confused when the "best" move is one of ten within 0.3 pawns, i.e. the review overstates a near-tie
([Duckfest, chess.com blog](https://www.chess.com/blog/Duckfest/game-review-common-confusion)).
DecodeChess explains engine moves in words: threats, ranked good moves, "concepts"
([decodechess.com](https://decodechess.com/)).

**Rocket League, CS, fighting games:** not researched (budget). Gosu.ai covered CS too (above).

### Research

- **TTIR** (Villa et al., 2020, LoL): Transformer that recommends items per team member from team and role
  context; contextual information and the architecture both mattered; attention weights shown as
  explanations; a small user survey found them useful for explaining recommendations
  ([arXiv:2007.15236](https://arxiv.org/abs/2007.15236), abstract only).
- **Sequential item recommendation in Dota 2** (Dallmann et al., 2022): Dota-350k dataset; purchase order
  matters most; RNNs beat Transformers there; framed as reducing mental load for new/returning players
  ([arXiv:2201.08724](https://arxiv.org/abs/2201.08724), abstract only).
- Both learn to predict *what players buy*, i.e. imitation. Neither evaluates whether the buy was good, and
  neither explains in game terms (attention weights are not reasons). Inferred: no published work found
  that recommends items from mechanics or checks recommendations against a rules model.

---

## Synthesis

### Patterns that worked
- **Contextual ranking with a reason tag, choice left to the player** (Hexgate; Riot's "give multiple
  choices"). Cheap to read, survives publisher policy, teaches the category of answer.
- **Glanceable, stable, minimal in-fight UI; full detail only when the player is not fighting**
  (LensLock: strip in fight, full panel while respawning or on Tab; Soulbound: layout never jumps).
- **Trigger on a moment the player already chose** (shop open, death, respawn) rather than interrupting.
- **Enemy-purchase alerts that matter** (LensLock: anti-heal, ult resets; Build Advisor swaps "because
  Haze bought lifesteal"). Specific, rare, and grounded in what the enemy did.
- **Post-match: one repeated habit, with a concrete cue** (Blitz warding nags; LensLock last-50; ROSHIQ
  one main mistake). Comparison to your own past games or same-hero same-rank peers, not to everyone.
- **Honest numbers** (OpenDota MCP: interval + low-sample flag per row; Build Advisor smoothing).

### Patterns that failed
- **Static win-rate builds presented as the answer**: wrong for the matchup, "unrealistic", role-confused,
  not explained, and players say they don't learn from them (Dota Plus threads 2020-2024).
- **Talking over gameplay** (Backseat AI): novelty that wears off, annoyance, and errors are more damaging
  when spoken confidently.
- **Overreach into hidden or pre-game info** (Dota 2023 bans and scouting cut; Riot ult timers).
- **Ads, subscriptions, Overwolf bloat**: recurring complaints; Riot banned in-overlay ads.
- **Launching an AI coach on Reddit without proof it works**: met with "slop" accusations; trust is lost on
  code provenance and credential asks before anyone evaluates the advice.

### What nobody does well that an LLM reasoning from mechanics could
- Explain *why* an item fits *this* state (enemy damage mix, who is fed, souls in hand, what the player's
  loaded build already covers) in game terms, and say when the common pick is wrong for this game. No
  product found does this; Dota Plus threads show players want exactly it ("what items do I need in order
  to kill them?").
- Respect the player's own plan: almost all tools either push their build or star a build and show "next
  item". None reasons about deviating from the player's loaded build only when the state demands it.
- Admit near-ties and uncertainty. Chess review is criticised for not doing this; win-rate tools can't.
- Has anyone tried? Backseat AI (live LLM voice) and several hobby LLM coaches; none published accuracy or
  user-outcome numbers; Backseat failed publicly on factual errors and annoyance. The specific combination
  "LLM + rules knowledge base + calculator, shown at the shop" was not found anywhere (absence of evidence,
  two searches).

---

## Suggestions for this project (my suggestions, not findings)

**Buy-time panel (shop open):**
1. Show **2-3 options, not one verdict**, each with a one-line reason in game terms, and mark near-ties
   ("A and B are close; B if you'll be diving their backline"). Matches Riot's "multiple choices" carve-out
   and the chess lesson.
2. **Anchor on the player's loaded build**: default line is "your build's next item is fine because...";
   only propose a deviation when the state gives a reason (enemy anti-heal, heavy spirit burst, souls
   lead/deficit). LensLock already does "next item in your build"; the reasoning layer is our addition.
3. **One reason tag per option** in a fixed small vocabulary (e.g. vs heavy gun, vs healing, vs CC,
   spike, survive), then a short sentence. Tags are glanceable; the sentence teaches.
4. **Name the triggering evidence** you read from the screen ("Haze: 2 lifesteal items; you're 4k souls
   behind") so the player can check it in a second and the misreads are visible.
5. **Say what the numbers can't see** in one clause, as the owner already wants (teammates, tempo,
   positioning). Keep it to one clause.
6. **Silent by default; text only, second screen or shop moment; no voice.** Speak unprompted only for a
   rare, high-value enemy purchase (anti-heal, ult reset, heavy resist shred), and keep a confidence gate
   so low-confidence suggestions are dropped rather than hedged.
7. **No win rates in the live panel.** Keep `stats/` and `playbook/` as an after-the-fact comparison
   (already the plan); live win rates are what publishers push back on and what flattens choices.
8. **Steal**: Hexgate's ranked-with-reason format; LensLock's "full panel only while dead / on Tab";
   OpenDota MCP's interval + low-sample flag for any number from deadlock-api; Build Advisor's export to
   the in-game build-share format (so a suggested build lands in the shop with no typing; check whether
   that format is documented).

**Post-match:**
9. Lead with **one repeated habit across recent matches** with a concrete cue, then the match details.
   Compare to the player's own past games and same-hero same-rank peers.
10. Keep timing claims from the match record only (already the plan).

**Avoid:** voice; persona; subscriptions; credential asks; enemy cooldown/ult timers; any pre-game scouting
of other players' histories; showing enemy information the HUD does not show (some Overwolf roster fields
would allow it).

**Naming:** "Deadlock Coach" / deadlock.coach is an existing commercial app. Pick another name before
posting on the subreddit.

---

## Policy risks for a screen-reading, second-screen coach in a Valve game

Known (sourced):
- Valve's ban line in Dota is reading client data during play (memory/client-state introspection), stated
  in 2023 with permanent bans and a honeypot. Screen capture of rendered frames is not that, and Valve has
  not banned screen-reading tools in any game that I found. Valve also removed pregame profile access to
  stop lobby scouting.
- Valve cut deadlock-api's access in Nov 2025 without a public reason found. The current data supply
  includes a tool that reads Deadlock's memory on volunteers' machines (opt-out flag exists).
- Riot (the most detailed published policy in the genre) forbids conclusions drawn for you during
  gameplay and action-dictating notifications, while allowing highlighting decisions with multiple
  choices. Not binding on Valve, but it is the clearest statement of where a publisher draws the line.

Unknown:
- Any Valve rule or statement specific to Deadlock overlays, companion apps, screen readers or LLM
  advice. Deadlock is still invite/early-access style; policy could appear at any time.
- Whether Valve treats live buy advice (not hidden info) as acceptable. No precedent either way in a
  Valve game. Dota Plus itself gives live item suggestions, which suggests Valve does not consider item
  suggestions inherently unfair (inferred).
- Whether using deadlock-api data could become a problem if Valve objects to how it is collected.

Practical reading (inferred): the screen-reading, shows-only-what-you-see, suggests-at-the-shop design
sits on the safe side of every line published by Valve or Riot. The live risk is not bans; it is (a) the
post-match data source disappearing, and (b) community reputation (AI-slop reaction, Overwolf distrust,
"teammates shit-talking stats"). Never ask users to install the ingest tool with memory reading on; never
read process memory; never show enemy state the HUD hides; don't auto-capture faster than needed.

---

## Search log

Budget used: about 22 searches and 24 page/thread fetches (Firecrawl search and scrape; Reddit via the
ScrapeCreators provider through Alexandria, since Firecrawl does not scrape reddit.com directly).

Queries (Firecrawl search):
1. Valve bans Dota 2 accounts third-party software 2023 hidden information overlay
2. Riot Games third-party application policy League allowed prohibited in-game overlay
3. Deadlock Overwolf app tracker overlay item build
4. Riot League developer policy "game integrity" products must not dictate player decision
5. Backseat AI League AI voice coach review
6. backseat.gg shutting down announcement reason (no primary reason found)
7. Dota Plus item suggestions how it works hero guide win rate reddit
8. Dota Coach app Overwolf item suggestions against enemy heroes
9. Gosu.ai Dota 2 AI coach post-match analysis shut down
10. Valve Deadlock third-party overlay stats tracker ban statement
11. Deadlock Valve match data access removed ... statlocker (no Valve statement found)
12. Riot cracking down third-party overlays ... jungle timers
13. Research papers: item recommendation MOBA Dota 2 League neural network purchase (Firecrawl research)
14. LLM AI coach game open source GitHub screenshot item build advice
15. Overwolf game compliance Valve Dota 2 Deadlock prohibited features
16. Mobalytics Blitz Porofessor in-game item recommendation adapts enemy team
17. chess.com Game Review explanations ... DecodeChess
18. Dota Plus Assistant ... Valve blog (failed: no relevant results)
19. Stratz/Dotabuff/OpenDota post-match analysis
20. "Deadlock" Valve developer comment overlays third-party tools (no statement found)
21. TFT patch 13.12 augment win rate ... reason

Pages read in full: Riot support third-party apps; Riot memory-access article; Overwolf Riot compliance;
Overwolf Dota compliance; Overwolf Deadlock GEP doc; Valve 2023 Dota ban post; esports.gg 2023 Dota update;
Hexgate policy blog; dotacoach.gg features; Overwolf pages for Deadlock Coach, LensLock, Soulbound;
deadlock-api-ingest README. Reddit threads (comments): Backseat shutdown; three Dota Plus threads; Dota
third-party coach 2022; deadlock-api access cut; Deadlock Professor launch; LoL overlay crackdown; Deadlock
Build Advisor; Dota "knows when to shut up"; ROSHIQ; LaneMind; summonerschool companion apps; Gosu intro.

Failed / skipped: Reddit via Firecrawl scrape (unsupported site; used the Reddit provider instead).
No Valve primary description of Dota Plus suggestions found. Backseat's official shutdown reason not found.
TTIR and Dota-350k papers read as abstracts only. Facecheck, iTero, Senpai, Rocket League / CS / fighting
game coaches, and U.GG/OP.GG specifics not researched. deadlock.wiki not touched. No accounts, sign-ins or
terms accepted.
