# 2026-12-12 live coach: enemy block from the structured ontology

Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` (`$PY`). No API key in this session:
every run is `--dry-run`. Scratch output (gitignored): `data\scratch\coach_cards\`.

## What changed in `live/coach_live.py`
- Enemy digest (prose, cut from sheet sections by number) replaced by `enemy_card()`: first line of
  `query.hero_card(h, compact=True)` + the damage-profile line from the sheet; then the compact card's ability and
  effect lines; under each ability `damage:` (keys with Damage/DPS from the full `hero_card`, base + scaling) and
  `upgrades:` (the full card's `Tn upgrade:` lines, stat-key parentheses and citations dropped, 90 chars each).
  Each enemy-facing effect line gets `| answers:` from `query.answers_for_hero(h)`, matched on (ability, effect
  text); unmatched answer groups would be appended as `(ability) effect | answers:` lines (none occur on any of
  the 45 heroes).
- Answer compression: the five general-rule answers that appear on most debuffs (Dispel Magic, Divine Barrier,
  Cheat Death, Counterspell, Unstoppable) print as `debuff set` when at least three are present, `debuff set minus
  X` when one is absent (ultimates: minus Dispel Magic; sleep: minus Dispel Magic). A member confirmed more strongly
  than "by rule" is printed by name with its tag. The ~8-item debuff-resist list prints once in a legend;
  per effect only `debuff resist`. Cheat Death's holder cost is taken from the query output into the legend.
  Contested wiki rows (Metal Skin vs Fixation: one "blocks", one "gets through") print as "wiki rows disagree".
- Damage profile: sheet section found by heading text "damage profile"; the Label line plus the `mid` row of both
  tables, columns found by header text (gun 10 s, ability rotation, rotation share, share without ultimate, +10 SP:
  rotation, +10% weapon: gun 10 s). No line positions or section numbers are used anywhere now.
- Teammates: label + ability names from the compact card + `gives allies:` from `query.effects_table()` rows with
  `ally` in the target (ability, tier, effect, magnitude, duration, condition).
- Enemy items in play (`enemy_items()`): distinct item names from the state read's enemy rows, `item_card(compact=True)`
  per item, kept if the head line is not `passive` (active) or a line has `→ enemy`; passive items show only
  their enemy-facing lines. Sorted: active with enemy effect, enemy effect, active self-only; then tier desc.
  Cap 25 lines. Placed in the uncached user block before `<state_read>`.
- `structured()` imports `ontology.structured.query` once and calls `query.load(ontology/structured)`.
- LIVE_ADDENDUM and the docstring describe the new blocks; dry-run print adds the items size.

## Static block and effects.md
`RULES_PAGES` = economy_and_slots, damage_and_stacking, removal_and_immunity, healing_and_antiheal.
`Select-String -Path live\coach_live.py, coach\snapshot_prompt.md -Pattern 'effects\.md'` -> no hits.
effects.md is not loaded, so nothing was replaced with rules.json. Static size moved only by the addendum
wording: 111,948 -> 112,141 chars (~27,987 -> ~28,035 tokens). (The README's earlier ~29,300 was before
`playbook/situations.md` got its "For a live prompt" section.)

## Commands
```
Copy-Item live\coach_live.py data\scratch\coach_cards\coach_live_before.py
foreach ($f in "tab_124057_022","tab_124716_034","tab_125503_053") {
  & $PY live\coach_live.py --hero Celeste --dry-run --history data\screens\readings --readings data\scratch\coach_cards\readings --replay "data\screens\$f.png"
  Copy-Item data\live\last_request.json "data\scratch\coach_cards\<before|after>_$f.json"
  & $PY data\scratch\coach_cards\dump_prompt.py <json> <txt> }      # readable prompt + per-block chars
& $PY data\scratch\coach_cards\check_all_heroes.py                   # card + teammate line for all 45 heroes
& $PY live\coach_live.py ... --cache-ttl 5m ; ... --model claude-haiku-5-5   # cost lines
```
`check_all_heroes.py`: 45 heroes, no exception, no unmatched answer group, damage profile parsed for all; card
1,277 chars (Sinclair) to 2,860 (Rem), median 2,160. Worst case six largest cards + largest own sheet stays under
~8.5k tokens.

## Sizes (chars, ~tokens = chars/4)
| frame | static before -> after | per-match before -> after | uncached before -> after (of which enemy items) |
|---|---|---|---|
| 13:39 `tab_124057_022` | 111,948 (~27,987) -> 112,141 (~28,035) | 25,706 (~6,426) -> 28,366 (~7,092) | 5,645 (~1,411) -> 6,155 (~1,539) (508) |
| 19:59 `tab_124716_034` | same | same | 6,955 (~1,739) -> 7,970 (~1,992) (1,013) |
| 23:45 `tab_125503_053` | same | same | 7,358 (~1,840) -> 9,287 (~2,322) (1,927; 14 items) |

Per-match block is identical on all three frames (checked by string compare), so it stays cached.
Cost (Sonnet 5.5, 250 output tokens assumed): 1h TTL first press $0.146-0.148, within TTL $0.0091-0.0107;
5m TTL first press $0.094; Haiku 5.5 1h first $0.0074, within $0.0007.

## Comparison, old digest vs new block, six enemies (frames 034 and 053, same hero block)
Files: `data\scratch\coach_cards\before_tab_124716_034.txt` / `after_...txt` (and `_125503_053`).

New has, old lacked:
- Magnitudes the prose left blank. Haze old: `Resist shred: Sleep Dagger (after): bullet | answers: ...`;
  new: `T1 bullet resist shred → enemy 10% 6s | answers: Dispel Magic removes (wiki); debuff set; debuff resist`.
  Bebop old: `Fire-rate slow: Uppercut | answers: ...`; new: `fire rate slow → enemy 14% 5s`.
- Effects the prose missed: Rat King `bullet resist shred → enemy 1% 4s` (Rat Swarm), `bullet deflect → self 15% 6s`,
  `T3 damage cap → self 250 damage per hit`, banner `damage resist → ally 15%` and `knockup → enemy 1.2s`;
  Haze `bullet evasion → self 30% 3.5s`, `T3 removes non-ultimate debuffs → self` (Smoke Bomb);
  Drifter `T3 healing reduction → enemy 40%`, Eternal Night `vision reduction → enemy 6.5s`;
  Warden Last Stand `bullet resist → self 50%`, `spirit resist → self 50%`; Rem `healing → ally+self 15% missing HP`,
  Lil Helpers `spirit resist → ally 12% 8s`, Naptime `T1 stamina loss → enemy 1 stamina`.
- Per-effect answers that differ by effect and say how they are known: sleep now `debuff set minus Dispel Magic`
  (Dispel cannot be cast while asleep; old listed Dispel Magic first for Sleep Dagger and Naptime); ult debuffs
  `Divine Barrier removes (wiki, also removes ultimate debuffs); debuff set minus Dispel Magic`; slows add
  Magic Carpet; Bullet Dance `Metal Skin blocks (active, holder cost); Plated Armor blocks (passive)`;
  Fixation T1 `Spellbreaker reduces (passive)`.
- Numbers for weapon-scaled damage: Rat King old `Damage (weapon-scaled)`, new
  `damage: Damage 200 (+1.2 x weapon damage increase)`; Scrap Grenade `DamagePerShrapnel 60 (+0.6 x weapon damage increase)`.
- Damage profile with the split: old `damage profile spirit (... share 85% ...)`; new adds `gun 595 per 10 s vs
  ability rotation 3,404 (rotation share 85%, 32% without the ult); +10 spirit power adds +272.1 (+8.0%) ...`.
- Full upgrade lines (old dropped tiers without [text] lines, e.g. Bebop Sticky Bomb old `T3` only; new `T1 -8s
  Cooldown; T2 +85 Damage; T3 ...`).
- Teammates: Paige `gives allies: Plot Armor barrier 125 HP 5s -> ally; ... Rallying Charge healing 125 HP -> ally`.
- Enemy items in play (frame 053): `Crushing Fists ... [Drifter]: stun → enemy 0.75s; bullet resist shred → enemy 5% 8s`,
  `Fury Trance ... [Rem]: ... spirit resist → self 40% 6.5s; fire rate → self 32% 6.5s`.

Old had, new lacks:
- Plain-language ability text, e.g. Haze old `Smoke Bomb: Fade out of sight ... Attacking removes invisibility,
  but using items does not. Close enemies can see through your invisibility.`; Warden old `Binding Word: ... If
  they don't move away from their initial position within the escape time, they will be damaged and immobilized.`
  New has only `root → enemy 1.75s` (the escape mechanic is gone).
- Juggernaut and Indomitable as slow answers: old `Slow resist (Juggernaut, Enduring Speed, Fleetfoot)` and
  Indomitable on every slow; new slow lines list Enduring Speed and Fleetfoot only (Juggernaut appears 11 times
  old, 0 new, although `item_card("Juggernaut")` has `reduces slow → self 50%`). A gap in `answers_for_hero`.
- Drifter Bloodscent old `Damage-taken amp: Bloodscent: 15% | answers: Dispel Magic, ...`; new
  `outgoing damage amp → self 15%` with no answers (structured models it as Drifter's own buff).
- Displacements: old listed Dispel Magic / Divine Barrier for knock back and pull; new lists only Counterspell and
  Unstoppable by rule (structured treats a displacement as instant, so a purge cannot undo it).
- "max health ... at level 1" wording (new: `HP 760`, same number).

## Final recheck (19:06)
Hero sheets still dated 14:48 (the effects-section regeneration had not landed). `check_all_heroes.py` and the
three-frame replay rerun: per-match block 28,366 chars unchanged; uncached ~1,514 / ~1,924 / ~2,182 tokens when
the three frames run in one replay (the state read's history lines differ slightly from single-frame runs).
When the sheets are regenerated, only the local hero's whole sheet (and so the per-match size) changes; the
damage-profile line is found by heading text.

## Not tested
The model call (no key): whether the model uses the answer tags and the legend as intended is unmeasured.
