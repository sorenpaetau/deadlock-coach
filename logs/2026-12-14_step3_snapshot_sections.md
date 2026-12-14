# Step 3: one record of the moment (Snapshot) and context as named sections (2026-12-14)

Brief (from the lead): build `coach/snapshot.py` (a plain-dict record of one moment, built from the reader's
memory), `coach/sections.py` (context as registered section functions, modes as lists of names),
`coach/request.py` (the builder: brief + "what each block is" + sections ordered session / match / turn with
cache breakpoints, `--with` / `--without` / `--list-sections`), wire the live path (`live/coach_live.py`,
`live/buy_session.py`) to it and delete the wording code it replaces. The review path stays byte-identical.
Read first: AGENTS.md (2026-12-14 bullets), audit/2026-12-14_approach.md 2-4, 6, 7, 8 (steps 5-6),
logs/2026-12-14_cleanup_2_shared.md, coach/briefs/live_buy.md, playbook/BUYING.md ("A coach needs to see"
lines), playbook/creators/poshypop_method.md.

Start: HEAD `dad73d5`, tree clean. Python 3.13 from Git Bash, `-X utf8`.

## 0. Reading (13:00-13:15)

What the old live buy request was made of (data/goldens/base/buy/match3_round5/shop_000608_079.txt, 71,804
bytes): system = snapshot_prompt.md prompt block + LIVE_ADDENDUM + two economy sections + an opinion stub;
user 1 (cached per match) = own hero sheet minus two sections, teammate lines, 5 enemy cards (regex over
`query.hero_card` text) + 1 line; user 2 = 60 full items.md entries, enemy items in play, `<buy_moment>`
(buy_moment.render: facts and wording in one pass), build author notes, `<state_read>` (state_read.render,
then three text filters in coach_live).

Where each fact of the old `<buy_moment>` is derived today:
- souls in hand, own items, empty / locked cells: the shop reading's HUD (`buy_moment.hud_items`);
- level: HUD + 1; slots: `st['buy']['slots']` (buy_memory.fold_slots);
- build tiles and marks, next item, sold, income: `buy_moment.render` locals (settled_build, sold_items,
  income_rate, upgrade price via game/economy.py);
- ability tiers: `st['buy']['own']` / `['board']`; deaths, panels, tally: `st['buy']['deaths']`, `['panels']`
  (panel_summary at fold time, it calls state_read.damage_panel), `damage_tally`;
- enemy / teammate item lists with read times: `st['buy']['lists']`;
- gap, per-enemy souls, FED marks, kills: `state_read.build` on the latest Tab reading (R).

## 1. Row functions on query.py

Added `_fact_rows(eid)`, `hero_card_rows(name)`, `item_card_rows(name)`: the compact card as dicts (each
effect row carries its compact `line` as a field). No existing function's output changed.

## 2. Match memory and buy moment: facts, not wording

- `live/buy_memory.py`: `panel_summary` also keeps `detail` rows (attacker, source, type, amount, killing blow).
  Deleted the wording functions render_abilities, age, render_slots, dead_now, damage_tally, render_deaths,
  render_lists (~180 lines); added `dead_state(st, rd, now_t)` (same same-death logic as dead_now) and
  `tally(st)` (panels, deaths, total, by type, by enemy, hidden behind Show More, killing blows).
- `live/buy_moment.py`: deleted `render` and `enemy_snapshot` (~240 lines). `author_notes()` returns a dict
  (categories, items, notes) instead of text. `main` prints the snapshot JSON.

## 3. coach/snapshot.py

Top-level keys: version, at, me, plan, allies, enemies, score, deaths, damage_taken, coverage, stakes, unknown.
`from_screen(st, rd, hero, R, D, tab, hero_id)` reads the match memory and the latest Tab state (state_read.build,
still the one place the board read is turned into per-player facts). Coverage jobs from `query.item_card_rows` /
`hero_card_rows` effect rows (anti_heal, resist_shred, lockdown = crowd_control minus displacement, cleanse =
removes/blocks/reduces crowd control or unstoppable on self, sustain, area_damage = an ability with a radius that
does damage). Stakes: respawn from the macro.md table (8 s to 5:00, 38 at 20:00, 70 at 30:00, 85 at 40:00, cap 90;
straight lines between rows, marked inferred), richer extra 6 -> 22 s from 10:00 to 25:00 scaled by % richer / 20.
`live.buy_moment` is imported lazily so sections and tests import without numpy.

## 4. coach/sections.py and coach/request.py

Sections (name, kind, cache tier, on/off): rules.economy fact session on; method.book method session off;
opinion.situations opinion session off; hero.me fact match on; enemy.kits fact match on; measured.matchups
measured match off; state.situation, plan.build moment turn on; plan.author_notes opinion turn on;
items.candidates, board.detail, deaths.detail, read.unknown, tools.args moment turn on.
Modes live_buy and live_tab (same list, same brief). request.build orders session -> match -> turn, cache
breakpoints at the ends of the system block and the match block; the brief is the text after `---` in
coach/briefs/live_buy.md, followed by one generated line per block from its `says`.

`data_tools/build_stats.py` writes stats/matchups.json (0 live calls, 3 cached), for measured.matchups.

## 5. Live path

`live/coach_live.py`: deleted the static system builder, rules_summary, relevant_items, enemy_items,
buy_request_parts, own_items_since, trim_state_for_buy, buy_body, offline_buy_block and the prompt.py hero-card
regex imports (~250 lines); --items and --buy-opinion removed (`--with opinion.situations` replaces the latter).
Tab and shop frames both build a Snapshot, then the request; `requests/<frame>.snapshot.json` is saved beside
`<frame>.request.json`. latest.json keeps state_read (now the situation block), prompt_size (old keys kept, plus
sections), warnings. `live/buy_session.py` takes the same section flags.

Bug found on the match 2 replay: `state_read.cap_of` called itself when a reading had no captured_epoch
(older readings) -> RecursionError on every Tab frame of match 2. Fixed to `T.capture_s(q)` (the else branch
was meant to be the file-name time).

Replays (dry run, scratch readings/out dirs): match 2 tab_203709_046 + shop_203924_048 and match 3
tab_000446_078 + shop_000608_079 all built; live_tab ~5.5k tokens before tools, live_buy ~7.7k.

## 6. Checks

- Nothing lost: `python -X utf8 eval/check_snapshot_moments.py data/goldens/base/buy/<m> data/buy_tests/sections_v1/<m>`
  for the three moment folders: 14 of 14 moments, every fact checked the same (souls, items, slots, level, tiers,
  alive/respawn, every build tile mark, each enemy's items with age and what is new, soul gap, deaths, tally).
  One explained difference on the way: on dead shop frames the old block said "at least N" deaths; the parser
  uses that number.
- Sizes over the 14 moments, tools excluded: old mean 59,812 chars (~14,953 tok), new 26,651 (~6,663 tok, range
  22,555-31,326). New bulk: enemy.kits 5,310, brief+says 4,887, plan.author_notes 3,910, rules.economy 2,937,
  state.situation 2,904, plan.build 2,089, board.detail 2,052. Old bulk was the hero sheets (17,721) and the
  item list (15,813).
- Goldens: the shared tree has the other agent's calc/tools work in progress, which changes review bytes and fails
  11 coach-tool tests. So the goldens ran in a git worktree of HEAD plus only this step's files (data/ joined in
  by a junction): review and facts IDENTICAL to base, tests output same as base, selfcheck same, structured
  rebuild identical. eval.test_sections: 15 tests OK.
- Fixtures: eval/fixtures/snapshots/ three snapshots (Venator alive, Bebop dead, an early moment with no panels);
  build category names and author notes replaced by placeholders, frame names blanked.
