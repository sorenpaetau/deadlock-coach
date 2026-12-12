# 2026-12-12 state read from one scoreboard reading (`live/state_read.py`)

Job: turn ONE Tab-scoreboard reading (`data/screens/readings/tab_*.json`, from `live/read_frame.py`) into a
facts-and-arithmetic state read (score, souls gap, who is rich, what each enemy builds, notable enemy item
effects, the local player's investment/resists/answers, reading quality). No advice.

## Read first
- `AGENTS.md` (v1 approach), `live/NOTES.md` (normal-mode section), `live/read_frame.py` (JSON shape: per field
  `value` / `raw` / `score`; items `value` list with `'?hidden'` for "?" tiles and `low_confidence` list; cells
  scoring under the cut are dropped, so a covered cell is just missing), `live/build_timeline.py` (existing
  plausibility rules: team souls vs player sum > 20%, K/D/A decreasing, item list shrinking by 2+, clock vs
  capture time).
- `calc/deadlock_calc.py`: `Data` (shop items with Cost/Slot/Tier, `invest` thresholds, `boons_from_souls`,
  `investment_bonus`), `compute()` (max HP, resists, EHP per hero + items + boons).
- `ontology/mechanics/effects.md`, `healing_and_antiheal.md`, `removal_and_immunity.md`: tables whose `type`
  column starts with `item`, plus the removal page's item table (second column is the slot/tier there).

## Survey of the 33 Tab readings (python one-liner over the JSONs)
- 8 `pregame` (lobby), 25 `tab`. `tab_122731_005` (0:13) has no items and no team souls.
- Header misreads already visible: right team souls 10,000 (`124305_025`), 1,511,000 (`125407_050`),
  1,000 (`125503_053`), 2,321,000 (`130015_062`); left team souls null in 3 frames; clock 23:45 on `125503_053`
  between 26:55 and 32:01 (NOTES says the real value was 27:45).
- `124439_028`: every right-team list cut to 2 items (tooltip), NOTES already describes this.
- No `?hidden` cells in any normal-mode reading.

## Built `live/state_read.py` (stdlib + `calc/deadlock_calc.py`)
- Costs/slots from `deadlock_calc.Data.shop` (game files, build 6913); investment steps from `Data.invest`;
  local max HP / resists / EHP from `deadlock_calc.compute(D, hero, items, boons_from_souls(souls))`.
- Effects: parse item rows of the three mechanics pages into item -> (category, wording); section heading ->
  category (Stun/Silence/.../Displacement = CC, Movement + Fire-rate slow = slow, Resist shred, Healing
  reduction = anti-heal, Who heals = heal/lifesteal minus the flat-regen row, removal page item table =
  immunity/cleanse). Answers = fixed item lists per category taken from the same pages (in the script, `ANSWERS`).
- Command per frame: `python live\state_read.py data\screens\readings\<tab>.json --hero Celeste --prev <previous tab>.json`.
  All 25 in-game readings via a scratch runner that sorts by `captured` and chains `--prev`; output
  `data\screens\readings\state_reads.md`. Every run exit 0, 29-36 lines each.

## Problems found on the first full run, and fixes
1. Souls/min rate on frames 2-3 s apart printed nonsense (-57,000/min): team totals are 1k-rounded. Now no rate
   under 60 s.
2. Portrait-only hero names were wrong (Infernus shown as "Shiv", Rem as "Vyper" on `125407_050`). Now the
   hero comes from the name text, else the same column's name text in `--prev`, else portrait + "?" and a flag.
3. HUD attribution said "another player" when the HUD had no items (0:13) or matched nobody: now requires
   Jaccard >= 0.5 with a column, else says it cannot tell.
4. Gap mixed a header on one side with a player sum on the other (`124305_025`, right header read 10,000):
   now both sides switch to player sums when one header is rejected.
5. Zero-spend lines printed "0.0k" and "800 to 800": reworded.
6. Added the calculator-vs-scoreboard max HP difference to the output line.

## Hand checks (independent script: costs from `data\api_assets\items.json`, sums straight from the JSON)
- `tab_124636_032` (19:18), `tab_125155_043` (24:37), `tab_130015_062` (32:57): all 18 enemy spend-by-slot
  splits, the 3 enemy team totals, Celeste's spend, the lobby median and the gap matched the script exactly.
  Gap source: header on 19:18 and 24:37; player sums on 32:57 (right header read 2,321,000, rejected).
- Celeste max HP: calculator 1,962 = scoreboard 1,962 (19:18); 2,272 = 2,272 (24:37); 2,527 vs 2,567 (32:57).
  At 29k souls (rounded) the calculator gives 2,527 (28 boons) or 2,578 (29 boons), neither is 2,567: unexplained
  40 HP, left as printed. At 0:13 the calculator gives 725 (2 boons from 600 souls) vs 655 read = 0 boons, so
  starting souls have not given boons yet.
- Gap by frame: within 5% 6:14-17:22 except 15:47 (-6.9%, player sums); behind from 19:18 (-10k) to 32:57 (-55k).
- Clock misread 23:45 at `125503_053` was flagged against capture time (prev 26:55, 50 s earlier) and against
  the next frame; elapsed time then uses capture time.
- K/D/A decreases flagged: Victor 2/5/7 -> 2/3/7 (19:18 -> 19:59), Bebop, Haze, Infernus on later frames.
  The script cannot tell which of the two readings is wrong.

## Timing
- One state read ~1-2 s (most of it loading the game-file JSONs in `deadlock_calc.Data`). The 25-frame run took
  under a minute.
