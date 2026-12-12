# 2026-12-12 match review from the record (match 153174882)

Job: builds + facts from the record, screen reader vs record, post-match review. Actions and outcomes only.
Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe -I`. Scratch scripts in the session
scratchpad (not kept in the repo): `fetch_builds_m.py`, `screen_vs_record.py`, `review_numbers.py`.

## 1. Builds (network: deadlock-api only)

- `fetch_builds_m.py <match.json> data\matches\builds`: for each entry of `hero_build_ids`, takes the hero id from
  the same match's players and requests `GET https://api.deadlock-api.com/v1/builds/{hero_id}/{build_id}`, one at a
  time, 1.1 s apart, User-Agent `deadlock-ontology-hobby/0.1`, body saved as `<build_id>.json`; skips existing files.
- 12 requests: 11 x 200, 1 x 404 (`Build not found`, a very small id). Two other small ids (4 digits) returned
  200 but the build inside is for a **different hero** than the player's: these look like default/legacy ids, not
  the player's build. The focus hero's build loaded fine (version 7, 37 items).
- No other network requests were made.

## 2. Facts script

`python -I data_tools\match_facts.py data\matches\153174882.json --hero Celeste --screens data\screens\readings --out data\reviews\153174882_facts.md`
ran first time without error (22.7 kB). Read critically; three fixes made to `data_tools/match_facts.py`:
1. **Build for the wrong hero:** a build file is now used only if its `hero_id` equals the focus player's.
2. **time_to_kill -1:** the first death has `time_to_kill_s = -1.0` (no value); printed as `n/a` now.
3. **Souls before 3:00:** `stat_at` interpolates from 0 at t=0, but the board shows the 600 starting souls, so the
   0:13 frame gave ratios up to 5.4. Frames before the first stats sample are now skipped in the souls check,
   and the text says the board rounds to the nearest 1k and that interpolation between 5-minute samples can be
   off by thousands. After: 276 cells, median ratio 0.996, range 0.892-1.095.
Regression: the test match (`152801168.json --hero Vyper`) still runs (19.9 kB).

Other things noticed in the output, left as they are:
- Damage matrix group totals equal `player_damage_taken` exactly for this player (31,767), unlike the test match.
- The `Bullet` group includes bullet-typed abilities (Haze Fixation, Rat King Scrap Grenade), so group shares
  are damage-type shares, which is what counter-buying needs.
- Dealer slot 0 = non-hero damage (troopers, camps, objectives); it is not in `player_damage_taken`.
- `average_badge_team0/1` = 0 and match_mode 1: not a ranked Eternus game, so `stats/` baselines compare poorly.
- Lethal damage (`stat_type` 4) is only usable through specific source names; group rows are empty.

## 3. Screen reader vs record

`screen_vs_record.py` (scratch) reads every `tab_*.json` with a clock, applies the same clock fix as the facts
script (median capture offset; one 23:45 replaced by 27:45), and compares per player-frame:
- items vs record inventory (bought <= t, not sold, components consumed), classifying misses as low-confidence,
  list cut short (reader list 2+ shorter than record), bought <= 20 s before, or unexplained;
- souls vs `net_worth` at samples within 30 s and interpolated; K and D vs counts from every player's
  `death_details` (time + killer); assists bracketed by samples; max HP vs `max_health` at samples;
- each distinct death panel vs the record's damage matrix in the 3-minute window holding that death (and the one
  before), by attacker and by specific source.
Results are in `data/reviews/153174882_screen_vs_record.md`; summary in `live/NOTES.md`. Headline: items 100%
precision / 97.3% recall; souls exact to the board's rounding one second from a sample; K 252/254, D 248/254;
death-panel killers 6/6, amounts equal where a source can be isolated; 26% hidden by Show More; heroes 297/300.
What did not work first time: my lethal-damage column used group rows (always 0); dropped.

Finding worth keeping: the death panel's time window is not "since respawn" for every death (death 1's panel is
much smaller than all damage since the start; death 6's reaches back > 2 min). Unsettled.

## 4. Review numbers

`review_numbers.py` (scratch): team net worth and kills per sample; unspent souls estimate (net worth minus net
spend: owned items at full cost incl. upgrades, components consumed by an upgrade bought within 1 s count 0, sold
items at half), checked against HUD souls-in-hand reads (2,225 vs 2,136 at 20:00/19:59; 4,113 vs 3,941 at
15:00/15:45 with no purchase between); every death with killer; damage dealt and taken by hero; damage-type per
window (before 18:00: 54% spirit; after: 62% bullet + melee); CC per window; soul sources per player.

Calculator runs (`calc\deadlock_calc.py Celeste`):
- `--souls 13425 --tiers 1,0,2,2 --items <7 items at 20:00> --compare "Battle Vest" "Weapon Shielding" "Metal Skin" "Bullet Resilience" "Suppressor" "Spirit Resilience" "Extra Spirit"`:
  max HP 1,962 (record at 20:00: 1,961). Battle Vest +25% EHP vs bullet, Bullet Resilience +62%, Metal Skin
  passive +20%, Spirit Resilience +51% vs spirit, Suppressor +25 SP, Extra Spirit +29 SP (crosses 4,800 Spirit).
- `--souls 26900 --tiers 3,1,2,3 --items <9 items at 29:31> --compare "Mystic Reverb" "Bullet Resilience" "Spirit Resilience" "Plated Armor" "Leech" "Suppressor" "Indomitable"`:
  max HP 2,527; Reverb +14 SP, +8% spirit lifesteal; Bullet Resilience +58% EHP vs bullet; Spirit Resilience +47%.

Pages read for the review: `ontology/heroes/celeste.md`, `haze.md`; `economy_and_slots.md` (investment steps,
flex slots); `out/items.md` (vitality T2-T4); grep of `ontology/mechanics` for Metal Skin / Fixation / Sticky
Bomb / melee resist; `playbook/situations.md`, `situations/enemy_comp.md`, `economy_ahead_items.md`,
`economy_behind_even.md`, `any_state.md`; last, `stats/baselines.md` and `stats/heroes/celeste.md`.

## Outputs

- `data/matches/builds/*.json` (12 files)
- `data/reviews/153174882_facts.md` (regenerated after the fixes)
- `data/reviews/153174882_screen_vs_record.md`
- `data/reviews/153174882_review.md`
- `live/NOTES.md`: section "Accuracy against the match record, match 1"
- `data_tools/match_facts.py`: three fixes above
