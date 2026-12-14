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
  playbook entries paraphrase and cite their sources.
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
- The existing graph.json / claim checker stay as they are. Don't extend them until the naive version shows a need.
- The wiki is CC BY-NC-SA 4.0. Raw wiki pulls live in `data/wiki/` (gitignored). Pages written from it cite it.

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
- **The LLM outputs structured claims, and a deterministic checker verifies them** (SUPPORTED / CONTRADICTED /
  UNSUPPORTED). No LLM judge. Inferences cite fact ids; answers cite inference ids.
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
AGENTS.md, CLAUDE.md, README.md
ontology/      build_corpus.py   game files -> items.md + heroes/*.md (+ patches_recent.md, provenance only)
               build_graph.py    game files + wiki_seed.json -> out/graph.json (triples with provenance)
               check_claims.py   verifies structured claims vs graph + match state
               check_playbook.py verifies facts embedded in playbook heuristics
               wiki_seed.json    hand-seeded wiki facts (Dispel Magic removal list, partial)
               playbook_seed.json 10 heuristics from a pro coach's video, with checkable facts
data_tools/    fetch_matches.py  pull ranked matches from deadlock-api (stdlib only)
               fetch_builds.py   pull each player's starting build
               build_examples.py matches -> next-purchase training examples (jsonl)
               analyze_builds.py how closely players follow their chosen build
coach/         render_state.py   Overwolf-shaped snapshot -> compact text block for the LLM
               scenario.json     mock 16-minute game state (Rat King vs spirit/stun comp)
               rationale_prompt.md prompt template for Claude-as-labeler (structured claims)
sources/       (moved out of git 2026-12-12) raw transcripts, threads and guides now live in data/sources/ (gitignored),
               indexed in playbook/sources_fetched.md and playbook/sources_index.md
out/           generated snapshot: items.md, heroes/*.md, graph.json, sample_examples.jsonl,
               rationales.json, build_adherence.json, state_bundle.txt, sizes.txt
data/          raw API pulls (gitignored): sample_matches.json = 25 Eternus ranked matches from 2026-12-12
```
All scripts are Python standard library only (3.10+). They take paths as arguments.

## Setup on Windows (PowerShell, from this folder)
```powershell
git clone --depth 1 https://github.com/deadlock-wiki/deadlock-data.git ..\deadlock-data   # MIT licensed
$D = "..\deadlock-data\data"
python ontology\build_corpus.py $D out
python ontology\build_graph.py $D ontology\wiki_seed.json out\graph.json
python data_tools\build_examples.py $D data\sample_matches.json out\sample_examples.jsonl
python ontology\check_claims.py out\graph.json out\rationales.json
python ontology\check_playbook.py out\graph.json ontology\playbook_seed.json
python coach\render_state.py $D coach\scenario.json
```
`deadlock-data` (github.com/deadlock-wiki/deadlock-data) is a parsed dump of the game files, updated by a bot
after each patch. Snapshot used: game build 6913 (2026-12-11), repo commit 531e70c.

## What exists and what we measured
**Corpus** (`build_corpus.py`): 156 normal-mode shop items (≈17k tokens) and 45 playable heroes (≈700 tokens each,
≈31k total). A per-match prompt is all items plus the 12 heroes in the match plus a ≈1k-token state, ≈26k tokens,
and the static part caches.
- Internal names: item slot `Armor` = Vitality, `Tech` = Spirit. Tier 5 = Street Brawl legendaries (excluded).
- "Enhanced" and "Corrupted" item lines are **deltas** on base stats. Corrupted = the Broker's offer: a stronger
  item with a random per-match downside.
- Ability text lives in `localizations/english.json` under `{ability_key}_desc*` and `_t1/_t2/_t3_desc`.
  Tooltip-curated stats are in `ability-cards.json` / `item-cards.json`.

**Graph** (`build_graph.py`): ≈3,500 triples. Predicates: has_ability, applies (effect detection from stat keys,
partial), has_stat, cost/tier/slot, upgrades_into, grants_immunity (parsed from item text), removes,
cannot_activate_while, plus investment bonuses (souls spent per category -> bonus).
Every triple has `src` (`game_files@6913` or the wiki seed).

**Claim checker** (`check_claims.py`): Claude-as-labeler explained 2 real top-rank purchases (Infernus → Healbane,
Sinclair → Dispel Magic). 29 of 30 honest claims were SUPPORTED; the 1 UNSUPPORTED exposed a graph gap (no
"Healing" effect type). 6 of 6 planted false claims were CONTRADICTED with evidence. Closed-world predicates:
has_ability, cost, tier, slot, upgrades_into, grants_immunity. Open-world: applies, removes.
Dispel Magic also supports a rule ("removes all non-ultimate debuffs"), so a removal can be supported by rule
inference without being on the wiki list.

**Playbook check** (`check_playbook.py`): 10 heuristics from Midnight's "How to Itemize Correctly | Eternus
Deadlock Guide" (YouTube fg7HpLxL80A). 15 of 17 embedded numbers matched the game files exactly, e.g. the 4.8K
investment spike: weapon 18→46, vitality 20→38. The 2 misses are graph gaps: item cooldowns aren't stored as
has_stat, and slot counts aren't modeled. Sources also conflict on slots: the video says 9 base up to 12; a
SteamDB guide said 12 base plus 4 flex. Flag for review.

**Training data** (`build_examples.py`): 25 Eternus ranked matches → 4,568 labeled next-purchase examples
(≈15 per player, 152 distinct items). Volume: ≈1,400 Eternus (badge ≥111) ranked matches/week and ≈6,750 at
Ascendant+ (≥101), tracked by deadlock-api. That's ≈260k Eternus-only examples per week.
Caveats: the items list also contains ability unlocks (non-shop ids, skipped). Inventory reconstruction assumes an
upgrade consumes its component, and handles sold items.

**Build adherence** (`analyze_builds.py`): of 300 players, 171 had a fetchable build. 158 of those 171 are close
followers: median 100% of buys come from their build (counting components of build items), in-order score ≈0.91,
but they buy only ≈36% of what the build lists. **Builds are menus.** So the reactive decision worth learning is
which options a player picks given the enemies. The other 129 players had no fetchable build (Valve defaults or
deleted builds) and need separate treatment. Builds are fetched at their *current* version.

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
    `coach/snapshot_prompt.md` and `live/coach_live.py` (Tab capture -> model -> the hub's Live tab; BYO key,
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

## Known gaps / bugs (good first tasks)
1. Add item and ability **cooldowns** as has_stat (they live in card `Info*.Cooldown`, not Props).
2. Add effect types **Healing** (ally heals) and **Bleed**. Effect detection is keyword-based on stat keys and
   misses prose-only effects.
3. Replace the hand-seeded wiki list with a parsed one (wikitext lists). Tag extraction method:
   deterministic / wiki_list / llm.
4. The raw game files likely mark which modifiers can't be purged (`MODIFIER_ATTRIBUTE_CANNOT_BE_PURGED` /
   `ModNoCleanse`). The cleaned dump keeps almost none of this. Parsing the raw files would make
   "Dispel removes X" fully deterministic.
5. Model slots (base, flex) and resolve the 9-vs-12 conflict.
6. Store "valid_from_build / valid_to_build" on triples and emit a per-patch diff.

## Roadmap (suggested order)
**A. Ontology as a public repo**
- A GitHub Action that watches deadlock-data, rebuilds `out/` on each new game build, and commits a versioned
  snapshot plus a diff report: which facts changed, and which playbook entries are now CONTRADICTED.
  (Re-running check_playbook after a rebuild is how stale heuristics surface. No patch-note parsing is needed for
  that.)
- Publish graph.json (and maybe SQLite) plus an MCP server with tools like get_hero, what_removes(effect),
  check_claims. Soren's other project, Almanac, already uses Neo4j + MCP; reuse that pattern if it helps.

**B. Coach (BYO key)**
- An Overwolf app capturing game events → JSON snapshot on `shop_open` → render_state → Claude API call
  (system prompt = cached corpus, user = state) → structured claims → check_claims → overlay text. The user
  supplies their own Anthropic API key, stored locally.
- Post-match: pull the match from deadlock-api and compare the player's farming, deaths and shop time against
  rank-matched baselines. Code computes the numbers; the LLM explains.

**C. Research**
- Run rationale_prompt.md over a few hundred examples. Keep only rationales whose inferences are all GROUNDED.
  Measure how often Claude's pick matches the real purchase.
- Learn from build-option choices (builds are menus), split by date, not by random example.
- Later: LoRA fine-tune of a small open-weight model on situation → rationale + item.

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
