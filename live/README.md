# Live coach: press Tab in the game, read a short suggestion on a second screen

One Tab press = one screenshot = one short message (Read / Buy / Play / Can't see, at most 110 words) in the
hub's Live tab. Each press is read on its own; the only history is what `live/state_read.py` takes from earlier
readings of the same match (the soul gap's trend, an earlier death panel). Details of the reader: `live/NOTES.md`.
Prompt template: `coach/snapshot_prompt.md`.

## Run it (three PowerShell windows, from the repo folder)

```powershell
$PY = "C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe"

# 1. capture: saves data\screens\tab_<HHMMSS>_<n>.png while Tab is held in the Deadlock window
powershell -ExecutionPolicy Bypass -File live\capture_tab.ps1

# 2. the coach: watches data\screens for new tab_*.png from now on
$env:ANTHROPIC_API_KEY = "..."      # type your own key; this lasts only for this window, nothing stores it
& $PY live\coach_live.py --hero Celeste

# 3. the hub: open http://127.0.0.1:8765/#/live (Live tab)
& $PY hub\server.py                 # add --lan to open it from a laptop on the same network
```

Run the game in borderless windowed at 3440x1440 (the only resolution the reader is measured on).
`--hero` is required: nothing on the scoreboard says which column is you.

Options: `--model claude-sonnet-5-5` (default), `claude-haiku-5-5` (fastest, cheapest), `claude-opus-5-5`,
`claude-fable-5-2`; `--think` allows adaptive thinking (slower, more tokens); `--dry-run` does everything but
the model call; `--replay F1.png F2.png ...` runs given frames in order (testing). Without `ANTHROPIC_API_KEY`
the script says so once and runs as a dry run. The key is only read from that variable; it is never printed,
logged or written to a file.

What it writes (all under the gitignored `data\`): `data\live\latest.json` (what the hub shows: clock, the
message and its four parts, the state read, model, token usage, time per stage, reading flags),
`data\live\session_<match_id>.jsonl` (every result of the match, appended), `data\live\readings\<frame>.json`
(the reader's output, used as history for later presses) and `data\live\last_request.json` (the last request
body, for checking the prompt; it holds no key).

How a press flows: frame -> `read_frame` (about 1 s) -> `state_read` with the earlier readings of the same match
(0.04 s) -> one Messages API call -> `latest.json`. Lobby frames and frames with no in-game clock are skipped.
If several frames arrive while one is being processed, only the newest is taken next. An unreadable frame, an
API error or a timeout shows up as a short status in the Live tab; the loop keeps going.

## What a press costs

Measured in dry run on three frames of the test match (chars / 4 as the token estimate, not a real count;
commands and per-frame numbers in `logs/2026-12-12_coach_structured_cards.md`):

| part of the prompt | size | cached? |
|---|---|---|
| instructions + 4 rules pages + `out/items.md` + the opinion layer (`playbook/situations.md` section "For a live prompt") | ~28,000 tokens | yes, for the session |
| heroes on the board: your whole sheet; one line per teammate with what it gives allies (heals, barriers, buffs); per enemy a card from `ontology/structured/query.py` (abilities with cooldown and a one-line plain-language summary from the in-game description, every effect with target, tier, magnitude, duration; damage numbers with scaling; upgrade lines; each effect that works against you with its shop answers from `answers_for_hero_rows()` and how each answer is known) plus the sheet's damage profile | ~8,600 tokens on frame `tab_125503_053` (34,468 chars; ~7,700 before the summaries, ~6,400 with the prose digest, ~35,600 with 12 whole sheets) | yes, for the match (second cache point) |
| enemy items in play (actives with their one-line summary and effects on enemies, one line each, at most 25) + the state read | ~1,550-2,500 tokens (items 0.1-0.6k of it; 2,462 on `tab_125503_053`) | no, new every press |
| the answer (no thinking, max 600 tokens) | ~200-300 tokens (250 assumed) | |

Both cache points use the **1-hour cache lifetime** by default (`--cache-ttl 1h`; `--cache-ttl 5m` for the
default 5-minute one). A press refreshes the timer, so with 1h the cache survives any gap under an hour.
At `claude-sonnet-5-5` prices from the `claude-api` skill (input $2 / M tokens, output $10 / M, cache read
$0.10 / M, cache write 2x input = $4 / M for 1h, 1.25x = $2.50 / M for 5m), rough, ~36.7k cached tokens:

| press | `--cache-ttl 1h` (default) | `--cache-ttl 5m` |
|---|---|---|
| first press of the session | ~$0.154 | ~$0.099 |
| within the cache lifetime of the previous press | ~$0.010-0.011 | ~$0.010-0.011 |
| after the cache lifetime (1h: gap over an hour; 5m: gap over 5 minutes) | ~$0.154 | ~$0.099 |

In a real match most presses are more than 5 minutes apart, so with 5m nearly every press is a ~$0.099 press;
with 1h only the first one is. A 35-minute match with 8 presses: about 0.154 + 7 x 0.011 = **~$0.23** with 1h
against up to ~$0.79 with 5m. A new match changes the hero block, so its first press rewrites that part
(~8.6k tokens, ~$0.035 with 1h) while the session part stays cached if the gap is under an hour.
`claude-haiku-5-5` is about 20x cheaper; `claude-opus-5-5` about 2x dearer and it always thinks (effort is set
to low). The dry run prints these three figures for the chosen model and TTL. These are estimates from list
prices; the real numbers are printed after each call (input, cache write, cache read, output tokens and dollars)
and stored in `latest.json`. **The live model call has not been run yet** (no key was available when this was
built), so the token counts, latency and the parsing of a real answer are unverified.

## What it cannot see

- Anything not on the scoreboard at the moment of the press: ult timers, objectives and their timers, the
  minimap, the lane, who is diving whom, teammates' positions.
- Sold items and items the game hides (`?` cells); damage behind "Show More" on the death panel.
- Which column is you (given by `--hero`); while you are dead the HUD shows a spectated teammate, so souls in
  hand and slots are "not read" then.
- Values the reader flags (covered cells, misread clock, implausible souls or K/D/A) are passed on as flags and
  the prompt tells the model not to build on them.
- Other resolutions than 3440x1440, and the Street Brawl layout, are untested in this loop.
