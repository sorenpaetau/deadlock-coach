# deadlock-coach — handoff for coding agents (Codex / Claude Code)

Read this whole file before doing anything. It's the state of a project started in a Claude chat on 2026-12-12.
Owner: Soren. It's a for-fun, learn-the-tech project, not a product race. Prefer running things and looking at
real output over writing specs.

## Vision (owner's words, condensed)
Two pieces that stand on their own:
1. **Deadlock ontology (public).** A versioned knowledge base of the game: heroes, abilities, items, effects and
   how they interact ("Dispel Magic removes Static Charge"). It rebuilds every patch, every fact carries its source,
   and anyone can use it (download, query, or plug into their own agent).
2. **Coach (bring-your-own API key).** An app you run while playing Deadlock. It reads the live match, asks an LLM
   "what should I buy next and why", and checks the LLM's factual claims against the ontology before showing them.
   Later: post-match coaching (farming, deaths, shop time) and a fine-tuned specialist model.

## v1 approach: naive first (owner, 2026-12-12) — this overrides anything below that conflicts
- **Do the naive thing, see where it breaks, then engineer around the break.** No snapshot/hash/rebuild machinery,
  no edge-case chasing, nothing "scalable". The game is small.
- **The ontology's storage shape is open.** Markdown, a graph, Postgres, Neo4j: whatever fits once we see how it
  gets used. What is ruled out for now is the hardening around it (perfect extraction, quote matching, strict
  verb vocabularies). First pass is readable markdown (`ontology/mechanics/*.md`, plus the generated
  `out/items.md` and `out/heroes/*.md` for raw stats), with relations written as consistent tables so they can be
  loaded into a graph or database later without re-reading the sources. "Seven has these abilities; this one is
  removed by X, except when Y." A patch means editing what changed; a new item is an addition. The structure stays.
- **Don't let consensus drown the reasoning.** The goal is a context layer good enough that the model can work
  out a strong buy from how the game functions, the way good build-makers do the maths. If the prompt is full of
  "everyone buys X", the model will just repeat X. So: mechanics and numbers come first and are the core; opinion
  (playbook) and behaviour (builds, pick rates, pro matches) are kept in separate, clearly labelled layers and are
  evidence to weigh, not instructions. When the reasoned pick and the common pick differ, that is the interesting
  output, not an error. We are not optimising a match-the-pro score.
- **Teach concepts and reasons, not verdicts; keep the layers in separate folders** (owner, 2026-12-12: "there's a
  happy medium"). Facts and arithmetic: `ontology/` (mechanics, `ontology/heroes/`, macro). Behaviour from
  deadlock-api (pick rates, timings, baselines): `stats/`. Opinion from guides: `playbook/`, each heuristic with
  its reason stated in mechanics so the model can check whether the reason holds in this match. A bare "buy X on
  Y" with no reason is only a statistic. Because the layers are separate files, the coach can be run with and
  without each one, which is how we find out whether telling it the consensus helps or hurts. Raw guide
  transcripts live in `data/sources/` (gitignored), indexed in `playbook/sources_fetched.md`.
- **The coach's default context is rules and numbers only** (owner, 2026-12-12: "I'm scared to implicitly
  instill any opinions"; "build Rem tank... that could be viable"). By default the coach gets `ontology/`
  (mechanics, hero fact sheets, macro), `out/items.md` and the calculator, and reasons from those. `stats/` and
  `playbook/` are opened only afterwards, as a comparison ("here is what people buy and say; where and why do you
  differ?"). Build-list guides with no reasoning are not worth collecting; recent videos and Reddit threads that
  explain their reasoning are. First run of this: `eval/theorycraft/`.
- **State during the game, events after it** (owner, 2026-12-12). A screenshot is used one at a time, for the
  state of the game at that moment: who is ahead in souls, who is fed, what each enemy is building, what you
  can afford (`live/state_read.py`, code only). No model pieces a match together from many screenshots; what
  happened over time (purchase times, deaths, damage) comes from the match record on deadlock-api after the game.
  The first coach review (`data/reviews/153174882_coach.md`) was stitched from screenshots as a stopgap; its
  timing claims are the weak part.
- **Situations are the unit of strategy knowledge.** The owner wants advice of the form "they are building heavy
  gun and you are behind in souls; in that state good players do X, because Y". So the opinion layer is organised
  by game state that a snapshot can show, each with the principle, its reason in mechanics, how many independent
  sources state it and who disagrees. Sources: recent videos and Reddit from strong players. Do not record the
  owner's own off-the-cuff examples as knowledge; entries come from sources.
- **Numbers are one input, not the answer** (owner, 2026-12-12). A model reaches for whatever it can quantify:
  the first coach review built two of its four recommendations on spending-step arithmetic, and the rules-only
  build test could not see value given to teammates. The game is situational. So the coach must say what its
  numbers cannot see (teammates, tempo, positioning, who is diving whom), weigh the situations layer alongside
  the arithmetic, and say what would change its mind. We are not aiming for a perfect answer; we are aiming for
  a knowledge layer good enough that the reasoning is sound and teaches the player how to think.
- **Precedence when layers disagree** (owner, 2026-12-13, after `playbook/REDTEAM.md`). Three kinds of statement,
  in this order of weight. (1) *Objective:* what the game files and tested rules say (an ability's damage, what an
  objective pays). (2) *Measured:* what deadlock-api records (win rates, pick rates, matchups); true as a count,
  not as a reason. (3) *Opinion:* what guides, videos and Reddit say. Opinion never supplies a game number; numbers
  come from layer 1. If an opinion's stated reason contradicts layer 1, the opinion is flagged on its page and the
  coach says so rather than repeating it. Source counts are reported as named creators and Reddit commenters
  separately, never as "strong players agree", and a Reddit thread counts once.
- **Trust the model like a smart person; no rule machinery around it** (owner, 2026-12-13). The order above is
  about how the information is labelled, not a rulebook the coach must follow step by step. The coach's
  instructions stay short: this is how the game works (facts, marked as facts); this is what people say (opinion,
  marked as opinion, with who said it); here are tools you can use (the calculator, ontology lookups); you are
  smart, what should I do and why. No required claim formats, no checker gating its answer, no routing tables.
  The work goes into how the information is structured and handed over. The structured-claims checker under
  "Design decisions" is shelved for the coach; it stays in the repo as a tool for auditing our own pages.
- **Where this is going** (owner, 2026-12-12): two tools on one knowledge layer, something to share in a public
  GitHub repo and post on the game's subreddit ("use this if you want to improve; this is how it works").
  *During a game:* one snapshot in, a short state-based suggestion out. *After a game:* a review from the match
  record. Keep the repo shareable as it grows: no raw transcripts, no player names, no game art committed;
  playbook entries paraphrase and cite their sources. Creators' handles, Reddit usernames and build titles are fine
  to keep and cite (owner, 2026-12-14): their authors published them; what stays out is raw transcripts, game art,
  and names or ids of ordinary players from match records.
- **Easy wins first.** Post-match review (match id -> deadlock-api -> facts -> LLM explains) needs nothing
  installed and is the first thing the owner and friends can use; live advice comes after.
- **Matches are an imperfect signal, not ground truth.** Top players don't always buy the best item. Score the
  coach on "was the real buy among its top few", and treat disagreements as cases to look at, not errors.
- **The agent session is the extraction harness.** Claude and its subagents read the wiki / game files / videos and
  write the pages directly. Don't build an automated LLM extraction pipeline; a scheduled "go update it" is enough.
- **Three layers, like teaching chess:** (1) rules — how pieces move (game files + wiki → `ontology/`);
  (2) openings and strategy — what good players think (YouTube, Reddit → `playbook/`); (3) pro games — guess the
  next buy from an Eternus match, compare with what they did, write down the lesson (→ back into `playbook/`).
  Assumption: only top-rank play matters.
- **The test of v1** is: paste a game state, ask "what should I buy next and why", and the answer is good.
  `ontology/QUESTIONS.md` lists what the knowledge has to be able to answer.
- The day-one graph (`out/graph.json`, `build_graph.py`) and the claim checker (`check_claims.py`,
  `check_playbook.py`) were removed on 2026-12-14; they live in git history (last at commit 5c91d14).
  `ontology/structured/` is the fact layer.
- The wiki is CC BY-NC-SA 4.0. Raw wiki pulls live in `data/wiki/` (gitignored). Pages written from it cite it.
- **We are just gathering context** (owner, 2026-12-14). The job: take objective facts about the game, put them in a shape that is easy to process, hand a model the facts it needs plus the state of the match and tools to calculate what a player would calculate, and ask what to do now. Adding or removing a kind of context must be one small change, so the request is a list of independent, labelled sections built from one record of the moment, each switchable.
- **The lead agent owns the codebase and keeps it clean** (owner, 2026-12-14). Audits of the approach, the code and the calculator are in `audit/`; the cleanup follows them in small steps that keep the tests passing.
- **The calculator stays small** (owner, 2026-12-14). Lookups and stated formulas by default. Anything that assumes how a fight goes (hit rates, fight length, uptime) is off by default behind an explicit scenario switch. No new modelling to close a test coach's gap list.
- **No gap-list loop.** A stand-in coach's complaints are evidence to weigh, not a work queue. Test when a context source is added or removed. One real model call is worth more than another round of stand-ins.
- **Method over verdicts** (owner, 2026-12-14: "orient more towards his way of thinking, not a specific fix... like we analyze chess decisions based on the macro of the game they're trying to forward, not 'his knight is here, I move my bishop there'"). The coach is oriented around how strong players reason toward a purchase: what is my hero's strength and job, what is this game asking of me, how do I weigh these facts, how do I stop building left to right. Those methods, written per creator in `playbook/creators/` (first: Poshypop, a pro team's coach) and checked against the game files, shape the coach's brief, attributed. Specific verdicts (typical counter-buys, "buy X on Y") are still worth collecting, but as a separate, labelled lookup the coach compares against, never the driver.
- **One book, and forks for what cannot be seen** (owner, 2026-12-14: "I kind of want to create like a beautiful
  Bible"; "I'm not asking for an LLM to take all this context in and give me one perfect answer. It's supposed
  to be a coach"). The method lives in one document, `playbook/BUYING.md`, organised by the decision and
  synthesised from all the creators; the per-creator pages in `playbook/creators/` are its source notes. When
  the choice hinges on something the coach was not shown, it gives the fork ("if this, then that") or asks the
  player one short question; it does not guess and does not hedge everything. Each chapter of the book ends
  with what a coach would need to see to answer it: that list is the spec for what context to gather. The
  coach's brief for a buy is `coach/briefs/live_buy.md`.

## Design decisions already made (don't relitigate without asking)
- **Judgment in the model, facts in the graph.** The LLM reasons; the ontology holds facts. Facts are never
  trained into weights because they change every patch.
- **The ontology is split by kind of fact** (owner, 2026-12-12, after `ontology/COMPARISON.md`). Per-entity
  effect facts (who applies, removes, blocks or reduces what, with target, magnitude, duration and upgrade tier)
  live in `ontology/structured/` (entities, relations, rules; rebuilt by `build.py` from the game files). The
  effects table, the effects section of each hero sheet, the hub's graphs and the coach's per-hero cards are
  generated from those files; do not hand-edit generated output. General rules, formulas, wiki answers and open
  questions stay in the prose pages (`ontology/mechanics/*.md`), which remain the source for those.
- **No embeddings / RAG for the fact layer.** The whole game is ~50k tokens. Put it in context (prompt-cached).
- **The prompt is a rendered view of the graph.** Every line traces back to a source.
- **The LLM outputs structured claims, and a deterministic checker verifies them**: shelved for the coach on
  2026-12-13 (see "Trust the model like a smart person"); the checker and the graph it read were removed on
  2026-12-14 and live in git history. Still: no LLM judge.
- **Recent patch notes are NOT in the coach prompt.** The corpus is regenerated from current game files, so it's
  always current. Patch notes are kept as provenance for "what changed".
- **Frequency / win-rate stats are not the core.** They may be a signal later, never the brain.
- **Start with Claude via API.** Fine-tune an open-weight model later, as an experiment. Current Claude models
  can't be fine-tuned by users.
- **Live data only through sanctioned channels.** Overwolf's official Deadlock game events, or reading the screen.
  Never read game memory, never inject into the game, never show info the game wouldn't show you.
  Valve has banned tools in Dota 2 that revealed hidden info.

## Repo layout
```
README.md, AGENTS.md, CLAUDE.md, requirements.txt (screen reader only)
ontology/   mechanics/ (rules and formulas, hand-written, cited), structured/ (effect entities, relations, rules
            built from the game files; build.py, query.py, tests), heroes/ (generated hero sheets),
            build_corpus.py (writes out/), QUESTIONS.md, COMPARISON.md and REDTEAM_codex.md (earlier reviews)
out/        items.md (every shop item, for people: the hub serves it) and heroes/*.md (raw stat dumps, read by the
            calculator's --selfcheck and linked from ontology/heroes/); no prompt reads them since step 5
game/       shared by every tool: catalog.py (the one reader of data/deadlock-data and data/api_assets), text.py
            (clocks, slugs, edit distance), economy.py (upgrade price, souls per slot, steps, slots), record.py
            (match record path, polite fetch; a player at a time: items, net worth, tiers, deaths, Walkers down,
            damage taken), item_text.py (shop text and the items page), errors.py (InputError -> exit)
calc/       deadlock_calc.py (the calculator, --selfcheck), shop.py (what a player computes at the shop),
            scenario.py (the fight model, off by default), item_models.py, record_check.py, MODEL_NOTES.md
coach/      tools.py (the model's five tools; bind(snapshot) fills what the model leaves out from the moment),
            loop.py (tool loop), api.py (Messages API client, prices),
            prompt.py (prompt pieces and hero block shared by live and review), review.py (post-match review),
            snapshot.py (one moment as a plain JSON-able dict of facts: from_screen, from the reader and match
            memory; from_record, from a match record at a game time),
            sections.py (named context blocks: a function from the snapshot to text, with a kind and a 'says'
            line; a mode is a list of names), request.py (the live request from a mode's sections, cache-ordered,
            --with/--without/--list-sections), briefs/live_buy.md (the live brief), review_prompt.md (the
            review's template)
live/       capture_tab.ps1, read_*.py + glyphs*/ (the reader), match_state.py, buy_memory.py, buy_moment.py,
            state_read.py, coach_live.py (live loop), buy_session.py (offline buy requests), score_*.py
            (reader against match records), fetch_icons.py, NOTES.md (the reader's lab notebook)
data_tools/ generators of tracked pages (build_hero_sheets, build_effects_page, build_stats, build_source_index,
            recount_sources), fetchers (fetch_api_assets, fetch_match_record; fetch_pages, fetch_transcripts,
            save_firecrawl_* record how the playbook sources were gathered), match_facts.py (post-match facts)
stats/      generated behaviour pages from deadlock-api; matchups.json (hero-vs-hero win rates for the
            off-by-default measured.matchups section)
playbook/   opinion pages by situation, per hero, sources lists
hub/        the local web page (server.py, app.js)
eval/       the test modules, make_buy_cases.py (any match record -> one Snapshot + request per shop visit, the
            purchase kept apart: the eval source from step 5 on), compare_screen_record.py (screen Snapshot vs
            record Snapshot, field by field), check_snapshot_moments.py (step 3's old-vs-new check),
            fixtures/snapshots/ (anonymised snapshots for test_sections.py) and theorycraft/ (first rules-only runs)
audit/      the 2026-12-14 audits: approach, code health, calculator and tools
logs/       one log per job
data/       gitignored: deadlock-data/, api_assets/, icons/, matches/, screens/, sources/, reviews/, buy_tests/,
            buy_cases/ (from make_buy_cases.py), goldens/ (make.sh: the regeneration baseline)
```
Every folder is a package: modules import each other by package path (`from calc import deadlock_calc`), scripts
run from the repo root by path or with `python -m`; only scripts run by path carry a guarded two-line bootstrap.
data_tools/match_facts.py is importable: `build(record, hero, ...)` returns the facts page.
Standard library only, except the screen reader (`live/read_*.py`, `ocr_win.py`: numpy, pillow, winrt; Windows
and a 3440x1440 screen). Most scripts take default paths under the repo; run them from anywhere.

## Setup (from the repo folder)
```powershell
git clone --depth 1 https://github.com/deadlock-wiki/deadlock-data.git data\deadlock-data   # MIT licensed
python data_tools\fetch_api_assets.py       # data/api_assets/ (items, heroes, modifiers)
python live\fetch_icons.py                  # data/icons/, only for the reader and the hub's icons
python -m unittest eval.test_coach_tools eval.test_gameplay_regressions eval.test_match_facts ontology.structured.test_interactions
python calc\deadlock_calc.py --selfcheck
python hub\server.py
```
After a game patch, rebuild in this order (each writes tracked files; review the diff):
```powershell
$D = "data\deadlock-data\data"
python ontology\build_corpus.py $D out                          # out/items.md, out/heroes/
python -m ontology.structured.build                             # ontology/structured/*.json, REPORT.md
python data_tools\build_effects_page.py                         # ontology/mechanics/effects.md
python data_tools\build_hero_sheets.py                          # ontology/heroes/
python calc\deadlock_calc.py --item-notes                       # body of calc/MODEL_NOTES.md (header is hand-written)
python data_tools\build_stats.py                                # stats/ (deadlock-api, cached)
```
`deadlock-data` (github.com/deadlock-wiki/deadlock-data) is a parsed dump of the game files, updated by a bot
after each patch. Snapshot used: game build 6913 (2026-12-11), repo commit 531e70c.

## What exists and what we measured
The model call itself has still not been run end to end (`hub/status.json`); everything below is the harness.
- **Structured ontology** (`ontology/structured/`): 487 entities, 2,138 relations, 28 rules from game build 6913,
  each with its source; the rebuild is deterministic and tested. `query.py` answers interaction, matchup, hero,
  item, effect and what-answers questions. Hero sheets (46 pages) and `effects.md` are generated from it.
- **Calculator** (`calc/`): the stat panel, gun, effective health per damage type, spending steps and each
  candidate's price and changes, with no fight assumed; the fight model sits behind `--scenario`
  (`calc/scenario.py`). The self-check covers every hero and item against the game files. The stat panel is
  checked against 672 match-record samples (`record_check.py`). Ability numbers come from one kernel,
  `ontology/structured/numbers.py`. Its audit (`audit/2026-12-14_calculator_and_tools.md`) says what is
  measured and what is only modelled.
- **Coach tools** (`coach/tools.py`): build, ability, lookup, counters, opinion. The live loop binds them to
  the press's Snapshot (`tools.bind`): the model names candidates and an enemy hero; the moment fills the rest.
  `build` adds each candidate alone, or with `together` prices them as one purchase (slots, panel, steps).
  The review uses them unbound (it passes builds itself, from the facts page's "Build at mm:ss" lines).
- **Screen reader**: see "Live match data" below and `live/NOTES.md`.
- **Buy requests**: the baseline is `data/goldens/base` (remade 2026-12-14 after the trial fixes): the 14 live requests of
  `data/buy_tests/`, the 3 review dry-runs and the 3 match-facts pages, made by `bash data/goldens/make.sh base`;
  a change that is not meant to move them must leave `diff -r data/goldens/base data/goldens/<new>` empty.
  `data/buy_tests/sections_v3/` holds the 14 requests with their Snapshots after the trial fixes (readings
  `data/screens/match3_out/readings_r5`: r4 with the ability panel and board bars re-read).
- **Buy cases from records** (`eval/make_buy_cases.py`): 49 cases from five records (11 / 8 / 9 / 11 / 10), no
  screenshots. The screen-vs-record check (`eval/compare_screen_record.py`, 14 moments): own items, slots, enemy
  tiers and deaths agree; souls differ only within the record's 3-5 minute sampling; own tiers agree or differ
  only by timing since the upgrade-panel reader skips columns under a tooltip and each column keeps its own read
  time (log `logs/2026-12-14_step5_bind_and_records.md`, "Trial fixes").
- **Tests**: 143 in five modules, about 10 s; they skip without the gitignored data. One is an expected
  failure: the record check's unexplained limit with the fourth record (the late investment-step question,
  open item in `calc/README.md`).
- Day-one measurements (corpus sizes, the graph and claim checker, the playbook check, the training-data volume,
  build adherence "builds are menus") are in `logs/2026-12-12_day_one_measurements.md`.

## External data sources (verified 2026-12-12)
- **deadlock-api.com:** `/v1/matches/metadata`. Filters: min/max_average_badge, timestamps, game_mode,
  match_mode. Includes: player items (game_time_s, item_id, sold_time_s, imbued_ability_id, net_worth_at_buy),
  player stats time series (lane creeps vs. available, soul sources, damage, healing, accuracy), death details,
  damage matrix. `/v1/builds/{hero_id}/{build_id}` for builds. OpenAPI spec at `/openapi.json`. Daily Parquet
  dumps exist for bulk work. Be polite: it's a free community API.
- **Overwolf live game events for Deadlock:** roster per player (hero, souls, level, K/D/A, ult ready), `items`
  (purchases by players), `shop_open`, `banned_heroes`, match clock, `incoming_damage` (only while the in-game
  damage panel is open). This is the sanctioned live pipe. Docs:
  https://dev.overwolf.com/ow-native/live-game-data-gep/supported-games/deadlock
- **deadlock.wiki:** interaction lists (what Dispel Magic / Unstoppable affect). **Not scriptable** (checked
  2026-12-12 from a home PC): a few single requests worked, then Cloudflare answered every scripted request with
  a bot challenge (HTTP 403, `cf-mitigated: challenge`). Do not work around it (no browser User-Agent spoofing,
  no challenge solving). Its robots.txt content signals say `search=yes, ai-train=no, use=reference`, and the
  content licence is CC BY-NC-SA 4.0, so wiki text must never go into training data. Treat the wiki as something
  a person looks up by hand for a specific question.
  **Update 2026-12-12 (owner: "I think we should be using the wiki"):** the wiki loads normally, with no bot
  check, in the desktop app's browser pane. So an agent may read specific pages there, one at a time, for
  specific open questions, and write the findings paraphrased and cited (`[wiki]`) in
  `ontology/mechanics/wiki_lookups.md`. Still no scripted requests, no bulk copy, no interacting with a bot
  check if one appears, and nothing from the wiki in training data. Owner decisions (2026-12-12): we are not asking the wiki
  admins for anything, and nothing from the wiki is ever trained on (training data is Eternus matches only).
  The wiki's numbers are uploaded from game files by the open-source `deadlock-wiki/deadbot`, so most of the wiki
  can be rebuilt from `deadlock-data`; only hand-written interaction lists and notes are wiki-only. Hero-ability lists on pages like Dispel Magic are template-driven
  (`{{AbilityTable|dispelmagic}}`), not in the wikitext.
- **Live match data, routes checked 2026-12-12** (details and URLs in `logs/2026-12-12_live_data_research.md`):
  - *Overwolf GEP* is the rich one: per-player roster (hero, level, K/D/A, souls, health, ult ready), per-player
    `items` (id, class_name, name, enhanced), `shop_open`, `shop_tab`, `item_draft`, match clock. Overwolf game
    id 24482; status page showed "partial availability". Whether `items` includes enemies is not documented.
    **Gate:** running your own app (unpacked, or ow-electron dev mode) needs an Overwolf developer account with
    an approved app idea. Official sample: github.com/overwolf/events-sample-app.
    **Terms read 2026-12-12 (notes in `logs/2026-12-12_overwolf_terms.md`, a close reading, not legal advice):**
    a $20 non-refundable review fee; the guidelines reject personal-use and non-monetized apps; Overwolf Ads or
    subscriptions must be kept active; published apps are exclusive to Overwolf and it takes an "exclusive"
    licence (awkward for a public repo); the game-compliance pages bar overlays during active gameplay; the app
    needs its own EULA and privacy policy. As written this does not fit a hobby, open-source, never-published
    app. Decision pending with the owner; default is to not apply and use screen reading.
  - *Screen reading* works today with no approval; run the game in borderless windowed. One community tool
    (Patron's Eye) already reads rosters by OCR.
    **First result (2026-12-12, Street Brawl 4v4 frames at 3440x1440, see `live/NOTES.md`):**
    `live/capture_tab.ps1` saves a frame while Tab is held in the Deadlock window; `live/read_scoreboard.py`
    crops item cells by fixed geometry and matches them to the full-colour shop icons from deadlock-api
    (`data/icons/`, fetched by `live/fetch_icons.py`). On clean frames it agreed with a by-eye reading on
    120 of 120 item cells, about 0.4 s per frame. Weak spots: tooltips and banners covering cells (roughly
    half the frames have some), hero portraits (Venator misread; read the name text instead), no text reading
    yet (souls, K/D/A, the Incoming Damage panel, which is legible and lists damage by enemy ability), and
    the normal 6v6 layout is unmeasured. Street Brawl shows no souls on the scoreboard.
    **Normal 6v6 result (2026-12-12, one match, 68 frames, see `live/NOTES.md`):** `live/read_frame.py
    <icons_dir> <out_dir> <frames...>` writes one JSON per frame; `live/build_timeline.py` joins them. Items:
    268 of 268 cells on three clean frames, deterministic. Small numbers (souls, K/D/A, max health): matched
    against digit images cut from the game font (`live/glyphs/`), because Windows OCR fails on them. Windows
    built-in OCR (`live/ocr_win.py`) reads hero names, clock, own souls in hand, the shop's loaded build (item
    names under the tiles) and the Incoming Damage panel (attacker, source, amount, resist modifier; hit counts
    are poor). The match id is printed on screen ("MATCH: n") and is read. About 1.6 s per scoreboard frame.
    Capture now also grabs the shop 0.7 s after B. Weak spots: covered cells are caught only by plausibility
    flags, short OCR numbers are flaky, and nothing on screen marks which column is the local player (while
    dead the HUD shows the spectated teammate), so the local hero is given by hand.
    **Checked against the match record (2026-12-12, same match, 25 scoreboard frames, `live/NOTES.md`):**
    items 2,257 confident reads with none wrong, 97.3% of the 2,320 items the record shows found; souls exact
    on 11 of 11 readings taken next to a record sample (the board rounds to 1k); kills 252/254, deaths 248/254;
    death-panel killer 6 of 6 and attacker 30 of 32 rows, with about a quarter of damage hidden behind "Show
    More"; hero names 297/300 by text. On top of the reader: `live/state_read.py` (one reading -> facts),
    `coach/request.py` and `live/coach_live.py` (Tab capture -> model -> the hub's Live tab; BYO key,
    the model call itself untested as of this date). deadlock-api had the match about 2h15m after it ended.
  - *Nothing else live:* no evidence of Valve Game State Integration for Deadlock; `-condebug` console log has
    nothing known to be useful. Post-match: replays download from match history, deadlock-api has the match.
  - No official Valve statement on overlays was found; one unverified report ties a ban to a stats overlay.
    Stay with capture-style screen reading and official events only.
- **Game data locally:** `data/deadlock-data/` is a shallow clone of deadlock-data (gitignored). Use
  `$D = "data\deadlock-data\data"` in the commands above on the Windows PC.
- **YouTube transcripts and Reddit:** pulled in the Claude chat via Firecrawl (YouTube transcript provider,
  ScrapeCreators Reddit). Locally, any transcript library or Reddit's JSON endpoints work. Auto-captions misspell
  names ("Hayes", "Mena", "Hangbuster"), so match each mention to a graph entity name.

## Open work
The structural work is in `audit/`: `2026-12-14_approach.md` section 8 (migration steps: one real model call and
saved requests first, then one game catalogue, importable packages, cards as rows, one record of the moment,
switchable context sections), `2026-12-14_code_health.md` section 5 (shared helpers, `match_facts.py` as functions,
splitting `coach_live.py`), `2026-12-14_calculator_and_tools.md` section 6 (a smaller calculator, fight assumptions
behind a scenario switch, fewer and sharper tools). Smaller known gaps:
- The day-one gap list was about `graph.json`. Cooldowns are read by `query.py` and the calculator, healing and
  bleed are effect types in `ontology/structured/`, slot counts are constants in `live/state_read.py`. Still open:
  which modifiers cannot be purged (the cleaned dump keeps few flags; `ability_effects.py` marks 4 from tooltip
  text), and per-patch validity on facts (`valid_from_build`) for a diff report.
- The record check's unexplained count is over the test's limit (20) when a fourth record is added
  (`RecordCheckTests` pins three).
- Roadmap beyond the coach: publish the ontology with a per-patch rebuild and diff; a post-match review against
  rank-matched baselines; later, learning from top-rank purchase choices. Overwolf is not planned (see its terms
  note above).

## Working style the owner wants
Direct, opinionated answers without hedging. Explain with analogies and step-by-step logic. Code is cheap and data
is cheap: run it and show real output. Ask before anything hard to reverse.
The lead agent is the architect/manager: it keeps its own context small and hands reading, scraping and coding to
subagents (Opus for coding and careful reading, Sonnet for bulk fetching). Say plainly when blocked on the owner.
**Every agent doing extraction keeps a log** in `logs/` (one markdown file per job, e.g.
`logs/2026-12-12_mechanics.md`): what it read, the commands / queries / scripts it used to find things, what
worked, what failed and why, and how long the slow parts took. Written as it goes, not reconstructed at the end.
These logs are the spec for any pipeline we build later, so the steps must be concrete enough to repeat.
The owner's main Claude Code setup is on a MacBook; this repo is also worked on from a Windows PC.
