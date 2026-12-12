# deadlock-coach

A hobby project: an open knowledge layer for Valve's game Deadlock, and a coach that reasons from it
("what should I buy next, and why", "what should I have done last game").

Work in progress and changing daily. `AGENTS.md` is the full design log: what was decided, what was measured,
what is still unknown.

## What is in here

The knowledge is kept in separate layers so that fact and opinion never mix:

| Folder | What it holds | Where it comes from |
|---|---|---|
| `ontology/` | Rules and numbers: mechanics pages, a fact sheet per hero, macro (objectives, soul sources) | The game files |
| `calc/` | A calculator: damage, health and "change per 1,000 souls" for any hero and item list | The game files |
| `stats/` | What top-rank lobbies buy per hero, matchups, baselines | deadlock-api |
| `playbook/` | What strong players say, paraphrased, each idea with its reason and its sources | Videos and Reddit threads |
| `live/` | Reads one scoreboard screenshot into a "state read": who is ahead, who is fed, what each enemy is building | Your own screen |
| `hub/` | A local web page to browse all of the above, with small graphs of how things interact | This repo |
| `eval/`, `logs/` | Experiments, and a log of how every page was produced | |

The coach gets rules and numbers first. Statistics and opinion are labelled evidence it weighs, not instructions.

## Try it

Python 3.10+, no dependencies.

```
git clone --depth 1 https://github.com/deadlock-wiki/deadlock-data.git data/deadlock-data
python hub/server.py                # then open http://127.0.0.1:8765
python calc/deadlock_calc.py --selfcheck
```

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

No licence has been chosen for this repository yet. Not affiliated with Valve.
