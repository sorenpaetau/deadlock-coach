# 2026-12-12 snapshot coach: first live-style test (one state read in, one message out)

Job: four state reads of match 153174882 (local hero Celeste), one short coach message each, written in time
order; then "what happened", a reusable prompt (`coach/snapshot_prompt.md`) and a gaps list. Output:
`data/reviews/153174882_snapshots.md` (gitignored). No network, no git, no other files edited.
Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe`.

## Picking the snapshots

- `Grep "^STATE READ"` over `data/screens/readings/state_reads.md` gives the 25 clocks without reading the
  reads. Nearest to 7:00 / 13:00 / 20:00 / 29:00: 6:14 (`tab_123332_010`), 13:39 (`tab_124057_022`), 19:59
  (`tab_124716_034`), and `tab_125503_053`, which prints 23:45 but is 27:45 (capture 12:55:03 minus match start
  12:27:18 from `live/NOTES.md`; the read itself flags the clock and uses capture time). 27:45 is nearer 29:00
  than 32:01.
- Each read opened with `Read offset/limit` on just its block (lines 39-75, 76-112, 306-344, 863-903), and only
  after the previous answer was written to the output file.
- Caveat: `live/NOTES.md` (read first for the format) states the later soul gaps (-18k at 24:37, -55k at 32:57).
  So the "no later snapshots" rule was not perfectly blind. It did not change any message: each Read line uses
  only its own state read.

## Files read, per snapshot

Shared, once (about 200 KB on disk in total, much of it skimmed):
- `live/NOTES.md` (format and weak spots), `ontology/heroes/celeste.md`, `calc/README.md`,
  `playbook/situations.md` (whole index), `ontology/mechanics/economy_and_slots.md`, `damage_and_stacking.md`,
  `healing_and_antiheal.md`, `removal_and_immunity.md`, `macro.md` lines 238-427 (rift, Mid Boss, respawn,
  bounty, comeback, income arithmetic).
- `out/items.md`: two Grep calls with an item-name alternation and `-A 6/7` (about 60 items), not the whole file.
- Section headings of all situations group pages by `Grep "^#+ "`.

Snapshot 1 (6:14): `early_game.md` lines 1-160 and 289-362; `enemy_comp.md` lines 1-82.
Snapshot 2 (13:39): `economy.md` 155-196 and 395-446; `map_ahead_behind.md` 355-386.
Snapshot 3 (19:59): `economy.md` 10-77.
Snapshot 4 (27:45): Grep of "What it does" and "Dispel Magic:" lines from the six enemy sheets (haze, drifter,
warden, rem, bebop, rat-king); everything else from files already read.
Not opened: `stats/`, `playbook/heroes/`, `data/reviews/` (other than the output), any build guide,
`wiki_lookups.md`, `formulas.md`, `effects.md`, `channels_and_interrupts.md`.

## Commands (calculator)

All from the project folder, each well under 1 s:
```
calc\deadlock_calc.py Celeste --souls 4900  --tiers 1,1,1,0 --compare "Extra Spirit" "Rusted Barrel" "Extra Health"
calc\deadlock_calc.py Celeste --souls 9400  --tiers 2,1,2,1 --items "Opening Rounds" "Mystic Burst" "Mystic Expansion" "Spirit Shielding" "Extra Stamina" "Extra Regen" "Sprint Boots" --compare "Battle Vest" "Suppressor" "Extra Health" "Rusted Barrel" "Return Fire" "Improved Spirit"
calc\deadlock_calc.py Celeste --souls 13000 --tiers 2,1,2,1 --items "Opening Rounds" "Healbane" "Tankbuster" "Mystic Expansion" "Spirit Shielding" "Extra Stamina" "Extra Regen" "Sprint Boots" --compare "Improved Spirit" "Suppressor" "Battle Vest" "Extra Spirit" "Return Fire" "Mystic Vulnerability"
calc\deadlock_calc.py Celeste --souls 24000 --tiers 2,2,2,2 --items "Opening Rounds" "Healbane" "Tankbuster" "Greater Expansion" "Spirit Shielding" "Metal Skin" "Improved Spirit" "Extra Stamina" "Extra Regen" "Sprint Boots" --compare "Dispel Magic" "Surge of Power" "Bullet Resilience" "Rapid Recharge" "Echo Shard" "Boundless Spirit"
```
Output filtered with `Select-String` on the lines needed (max health, spirit power, ability damage, EHP,
investment).
- What worked: `--compare` shows investment-step crossings explicitly ("<- threshold crossed"), which made it
  easy to see when a "per 1k souls" lead was only the step.
- What failed / needed a workaround: the state read names only conditional items, so vitality T1 placeholders
  with no HP (Extra Stamina, Extra Regen, Sprint Boots) were added to reproduce the spend by slot. The
  calculator's max HP then matched the scoreboard within 48-90 HP, which was the sanity check. Ability tiers are
  guesses (not on the scoreboard). The first run (snapshot 1) used invented items and was redone without them.
- Word counts of each message checked with a PowerShell split (`($m -split '\s+' | ? {$_ -match '\w'}).Count`):
  107-110 words after trimming; every first draft was 111-121.

## After the four

- `Grep "STATE READ|^You \(Celeste|conditional effects not modelled|Souls in hand"` over all reads: her spend and
  named items over time, used for the "what happened" lines. Also showed three deaths while holding 3.5-4k
  unspent (15:45, 20:56, 24:37 reads, followed by a spectating HUD).
- Next buys vs messages: 0 of 4 exact; direction matched twice (spirit item after 6:14; bullet defence after
  19:59 via Metal Skin).

## Time

Started about 14:25, finished about 15:05 (about 40 min). Slow parts: reading the situations sections (the
group pages are 43-61 KB, so locating 2-4 relevant sections by heading grep and then reading line ranges took
the most time); trimming messages to 110 words (two or three passes each).
