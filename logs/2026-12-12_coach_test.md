# Coach test activity log, 2026-12-12

Closed-book item-coach test over `eval/cases/case_01..12.md`. Forbidden files (eval/labels.json, eval/make_cases.py,
data/, out/sample_examples.jsonl, out/rationales.json, out/build_adherence.json, out/graph.json,
logs/2026-12-12_eval_cases.md) were not opened. No web, no git.

## Setup (shared by all cases)
1. Listed files with a glob over eval/cases, ontology/mechanics, playbook, out/heroes, out/items.md, logs (names
   only; no forbidden file read).
2. Read `eval/cases/case_01.md`.
3. Read `playbook/itemization.md`, `playbook/counter_buying.md`, `ontology/mechanics/economy_and_slots.md`.
4. Read `out/items.md` (whole file).
5. Read `ontology/mechanics/effects.md`, `removal_and_immunity.md`, `healing_and_antiheal.md`,
   `damage_and_stacking.md`, `channels_and_interrupts.md`.
6. Printed `eval/cases/case_02.md` .. `case_12.md` (PowerShell Get-Content).
7. Python (scratchpad script `cost.py`): parsed `out/items.md` costs/slots and summed each advised player's owned
   items per category. All item names in the cases matched `out/items.md`.
8. Python (scratchpad `nw.py`): extrapolated net worth from snapshot time to match clock using the Eternus
   net-worth curve in `itemization.md` §2, scaled by each player's ratio to that curve.

## Per case (hero files opened; mechanics/playbook lookups were from the shared reads above)
- case_01 Bebop: `out/heroes/bebop.md`. Empty lookups: Bebop build norms; counters for Billy/Venator/Holliday/
  Paige/Shiv; lane opponent.
- case_02 Celeste: `out/heroes/celeste.md`. Empty: Celeste core build; resist stacking formula.
- case_03 Drifter: `out/heroes/drifter.md`. Empty: Drifter build identity; lane opponent; "ahead early" rule.
- case_04 Holliday: `out/heroes/holliday.md`. Empty: flex-slot state; sell-and-replace rule; Leech reduction
  amount; anti-heal stacking; counters for Billy/Celeste/Vindicta.
- case_05 Haze: `out/heroes/haze.md`. Empty: list of movement-based abilities for Slowing Hex; Haze core build.
- case_06 Abrams: `out/heroes/abrams.md`. Empty: Abrams core build; counters for Pocket/Paige/Shiv/Warden.
- case_07 Silver: `out/heroes/silver.md`. Empty: flex-slot state; Silver form-specific items; debuff-resist
  stacking.
- case_08 Billy: `out/heroes/billy.md`. Empty: Billy build norms; anti-heal stacking across teammates; counters
  for Paige/Pocket/Vyper.
- case_09 Mo & Krill: `out/heroes/mo-krill.md`. Empty: Mo & Krill build norms; what interrupts Combo; counters for
  Lady Geist/Celeste/Shiv.
- case_10 Venator: `out/heroes/venator.md`. Empty: anti-heal stacking (Crippling Headshot + grenade); whether
  Divine Barrier removes anti-heal; counters for Doorman/Warden/Rem.
- case_11 McGinnis: `out/heroes/mcginnis.md`. Empty: McGinnis build norms; Warden/Wraith damage profile; Curse
  defence below T4.
- case_12 Grey Talon: `out/heroes/grey-talon.md`. Empty: Grey Talon build norms; spike-path heuristic;
  Tankbuster proc rate.

Enemy and teammate hero files were not opened; enemy kits were taken from `ontology/mechanics/effects.md` and
`healing_and_antiheal.md`.

## Outputs written
- `eval/answers/case_01.md` .. `case_12.md`
- `eval/answers.json` (validated: all 36 names exist in `out/items.md`)
- `eval/coach_notes.md`
- this log
