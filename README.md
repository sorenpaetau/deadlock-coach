# deadlock-coach

A hobby project for Valve's game Deadlock, in two parts on one knowledge layer:

- **An open knowledge layer** (`ontology/`): heroes, abilities, items, effects and how they interact, rebuilt from
  the game files after each patch, every fact carrying its source. Statistics (`stats/`) and players' opinions
  (`playbook/`) are kept in separate, labelled layers.
- **A coach, bring your own API key**: it reads a match (a screenshot while you play, or the match record after
  it), hands a model the facts, the state and a calculator, and asks what to buy or what went wrong, and why.

Work in progress. The model call itself has not been run end to end yet. `AGENTS.md` is the design log (decisions,
measurements, open questions); `audit/` holds the latest review of the code and the open structural work.

## Run it from a fresh clone

Python 3.10+ (tested on 3.13). Everything except the screen reader is standard library only.

```
git clone --depth 1 https://github.com/deadlock-wiki/deadlock-data.git data/deadlock-data   # game files (MIT)
python data_tools/fetch_api_assets.py      # deadlock-api item / hero lists into data/api_assets/ (3 requests)

python hub/server.py                       # local browser for everything: http://127.0.0.1:8765
python calc/deadlock_calc.py --selfcheck   # calculator against the game files
python calc/deadlock_calc.py Seven --souls 18000 --items "Extra Spirit" "Mystic Burst" --compare "Improved Spirit"
python ontology/structured/query.py interaction "Dispel Magic" "Static Charge"
python coach/tools.py --list               # the tools the coach model gets
python coach/review.py <match id> --hero <Hero> --dry-run     # post-match review request, no model call
python eval/make_buy_cases.py <match id> --hero <Hero>       # buy cases from a match record (data/buy_cases/)
python live/coach_live.py --list-sections  # the live request's context blocks; --with / --without NAME edit one run
python -m unittest eval.test_coach_tools eval.test_gameplay_regressions eval.test_match_facts ontology.structured.test_interactions eval.test_sections
```

Run everything from the repo root. Each folder is a package, so a script also runs as a module
(`python -m calc.deadlock_calc --selfcheck`, `python -m coach.review ...`).

Tests that need data you do not have (the game dump, the api assets, the owner's match records) skip and say why.
`data/` is gitignored: nothing downloaded or captured is committed.

**The screen reader** (`live/`) needs Windows (it uses Windows' built-in OCR), the game at **3440x1440** in
borderless window, `pip install -r requirements.txt`, and the icons (`python live/fetch_icons.py`). See
`live/README.md`.

## Where things live

| Folder | What it holds |
|---|---|
| `ontology/` | Facts: `mechanics/` (rules, formulas, hand-written and cited), `structured/` (effect relations built from the game files, with the query tool), `heroes/` (generated hero sheets) |
| `out/` | Generated pages for people: `items.md` (every shop item) and `heroes/` (raw stat dumps, also the calculator's self-check), from `ontology/build_corpus.py` |
| `game/` | What every tool shares: the catalogue of the game files and api assets (`catalog.py`), clock and name helpers (`text.py`), upgrade price, souls per slot and spending steps (`economy.py`), match records: path, polite fetch, inventory at a time (`record.py`), the input error (`errors.py`) |
| `calc/` | The calculator: a hero's numbers for a list of items, comparisons, the self-check, the check against match records |
| `coach/` | What talks to a model: the tools (bound to the moment in the live loop), the tool loop, the API client (`api.py`), the prompt pieces the live coach and the review share (`prompt.py`), the post-match review; the live request: one moment as a dict of facts (`snapshot.py`, from the screen or from a match record), named context blocks built from it (`sections.py`) and the builder that puts a mode's blocks in cache order (`request.py`) |
| `live/` | Screen reading: capture, the readers and their glyph templates, match memory, the state read, the live loop |
| `stats/` | What top-rank players did since the patch (deadlock-api), generated; `matchups.json` holds hero-vs-hero win rates for an optional context block |
| `playbook/` | What strong players say and why, paraphrased and cited, by game situation |
| `data_tools/` | Generators of the tracked pages, fetchers, the post-match facts (`match_facts.py`) |
| `hub/` | The local web page |
| `eval/` | The tests, anonymised snapshot fixtures, buy cases from any match record (`make_buy_cases.py`), the screen-vs-record check (`compare_screen_record.py`), the old-vs-new buy-moment check and the first rules-only theorycraft runs |
| `audit/`, `logs/` | Reviews of the approach and code; one log per job, saying how each page was produced |

## Fair play

Live data comes only from screenshots of what the game already shows you. Nothing here reads game memory,
injects into the game, or automates input.

## Sources and credit

- Game data: [deadlock-wiki/deadlock-data](https://github.com/deadlock-wiki/deadlock-data) (MIT).
- Match data and statistics: [deadlock-api.com](https://deadlock-api.com).
- A few facts are looked up on the [Deadlock Wiki](https://deadlock.wiki) (CC BY-NC-SA 4.0); they are
  paraphrased, cited and tagged `[wiki]`.
- Playbook entries paraphrase and cite the videos and threads they come from (`playbook/sources_fetched.md`).
  Raw transcripts are not in this repository.
- The glyph folders in `live/` are digit and UI-mark templates a few pixels across, cut from the game's
  scoreboard so the reader can match them. No other game art is committed.

No licence has been chosen for this repository yet. Not affiliated with Valve.
