# 2026-12-12 apply wiki answers (wiki_lookups.md -> mechanics pages, calculator, hero sheets)

Source: `ontology/mechanics/wiki_lookups.md` only (no network). Tag added: `[wiki: Page]`.
Python: `C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` (`$py`).

## Self-check
- Before (`& $py calc\deadlock_calc.py --selfcheck`): 45 heroes, 0 mismatches, 0 load failures; 156 items
  (19 full, 120 partial, 17 none); both upgrade-rule checks OK.
- After the calculator edits: output byte-identical to before (Compare-Object: no differences).
- After the hero-sheet regeneration: same (0 mismatches, 0 load failures, upgrade rules OK).
- No number the self-check compares against the game files changed.

## calc/deadlock_calc.py (settings block, code)
| setting / code | old | new | wiki_lookups section |
|---|---|---|---|
| header comment | "Every rule here is [inferred] or [unknown]" | adds `[wiki]` meaning | - |
| `HEADSHOT_MULTIPLIER` | 1.65, comment "[unknown] which one" | 1.65, tagged [wiki: Weapon Damage]; 1.25 convar "not the hero multiplier" | 4 |
| `HERO_CRIT_BONUS_RULE` | "scale_bonus" [unknown] | "scale_bonus" [wiki] | 4 |
| `headshot_mult()` | no target term | `× (1 − target crit reduction)` for "scale_bonus"; new CLI `--target-crit-reduction` (kw `target_crit` in `compute`) | 4 |
| `WEAPON_DAMAGE_STACKING` | "additive" [unknown] | "additive", comment: wiki implies additive, not stated; still open | 3 |
| `FIRE_RATE_STACKING` | "additive" [unknown] | "additive" [wiki: Fire Rate]; note slows multiply, floor −50%, not modelled | 12 |
| `RESIST_STACKING` | "multiplicative" (assumed) | "multiplicative" [wiki: Damage Resistance] | 2 |
| innate resist sources in `compute()` | hero base, per-boon, per-SP = 3 separate factors | per-boon + per-SP summed into one factor [wiki: boon and spirit-scaled innate resists add]; base separate [inferred] | 2 |
| `SHRED_MODEL` | "negative_source" | "subtract_stacked" (new option in `resist_vs_shred`: shreds multiplied together, then subtracted from stacked resist; can go < 0). Old options kept | 2 |
| `VITALITY_BASE` | "with_boons" [unknown] | "with_boons" [wiki: Health, Items] | 6 |
| `FALLOFF_CURVE` | "source_bias" [inferred] | "linear" [wiki: Weapon Damage] (same numbers at bias 0.5) | 3 |

calc/README.md: replaced the "Guessed rules" bullet with a [wiki] rules bullet + a "still guessed" bullet + the
new option; added a line under Checks with the re-run result.

Numbers that moved (Haze, 15,000 souls, Bullet Resilience + Battle Vest + Bullet Resist Shredder,
`--target-bullet-resist 30 --range 30`):
- Own EHP vs bullet: 4,069 before, 4,069 after (resists already multiplied; Haze has no innate resist growth).
- Target bullet resist after shred: 23.0% before (negative_source) → 20.0% after (subtract_stacked).
- Sustained DPS vs that target at 30 m: 26.6 → 27.7.
- Shred against 0% resist: −10% before and after (amp). Headshot vs Seven (`--target-crit-reduction 55`): x1.292.

## ontology/mechanics/damage_and_stacking.md
| where | old | new | section |
|---|---|---|---|
| tag line | no [wiki] | adds `[wiki: Page]` | - |
| Damage types, Melee row | "Melee Resist (...)" | adds "Bullet Resist also reduces melee; Melee Resist is a second layer" [wiki: Damage Resistance] | 2 |
| Headshots table | convar 1.25 row, trooper 1.5 row | new rows: 1.65 vs heroes/troopers/neutrals/guardians; per-hero formula; convar 1.25 "not the hero multiplier"; trooper 1.5 vs wiki 1.65 kept as conflict | 4 |
| "Conflict" paragraph | 1.25 vs 1.65 unresolved, flag for test | "Settled from the wiki" + table of `CritDamageBonusPercent` / `CritDamageReceivedPercent` heroes (file values match the wiki lists exactly); cannot-crit list; flat weapon damage order | 2, 3, 4 |
| Falloff | "[inferred] drops on a curve (bias 0.5)" | "drops linearly [wiki: Weapon Damage]; bias 0.5 is a straight line [inferred]" | 3 |
| Stacking table, fire-rate slows | "diminishing" | + wiki curve: slows multiply, bonuses add, net floored −50% | 12 |
| Stacking table, damage amps | "diminishing" | + Damage Amplification page summary, marked under construction/outdated | 3 |
| Resist stacking paragraph | "no formula in the data" | wiki formula, worked example 52 − 40 = 12, can go negative, innate resists add, Pure Damage Resist, Walker aura | 2 |
| Not in the game files | 7 items (#1 headshot, #2 resists, #5 falloff ...) | #1-#2 and #5 moved to "Settled from the wiki 2026-12-12"; list renumbered 1-6; added #5 weapon damage items vs investment (open), #6 trooper crit conflict | 2, 3, 4, 12 |
| Cannot-crit sentence | - | Graves conflict: wiki says cannot crit, `hero-data.json` has `CanCrit` true (found while checking) | 4 |

## ontology/mechanics/healing_and_antiheal.md
| where | old | new | section |
|---|---|---|---|
| tag line | no [wiki] | adds `[wiki: Page]` | - |
| Cheat Death row, tag | [text] | [text]; [wiki: Healing] | 12 |
| Stacking paragraph | "[inferred: unknown]" | different sources multiply; same source no stack; Healbane diminishing; amps net; outgoing add; exceptions; Affliction T3; Dispel removes the 6 anti-heal items + 5 abilities; medic/snack/base heal numbers | 1, 5 |
| Self-only row "Afterburn T2 / Napalm T2 \| lifesteal" | Afterburn T2 / Napalm T2 | "Napalm T2 / Concussive Combustion T2", Napalm +20% vs napalmed, Afterburn T2 is −35% enemy spirit damage | 7 |
| Siphon Bullets row | item (Weapon T4) | item (Vitality T4); ignores healing reduction (slot also checked in out/items.md: Vitality T4) | 12 |
| Not in the game files | 6 items | #1 (stacking) and #5 (Dispel) moved to "Settled from the wiki"; #3 (what anti-heal reduces) kept, partly answered; list renumbered 1-4 | 1, 5 |

## ontology/mechanics/removal_and_immunity.md
| where | old | new | section |
|---|---|---|---|
| tag line | no [wiki] | adds `[wiki: Page]` | - |
| "Bottom line" + patch-note exception bullets | text rule + 4 dated notes as the only evidence | text rule kept; same notes condensed into one paragraph; new subsection "Dispel Magic: what it removes" with a `hero \| removed by Dispel Magic` table (44 rows), item debuff lists, not-on-list items, who purges ultimate debuffs | 1 |
| Item table, Divine Barrier | "Remove all non-stun debuffs" | + "includes ultimate debuffs" [wiki: Status Effects] | 1 |
| Item table, Metal Skin | "spirit and melee get through [inferred from wording]" | spirit and melee get through; bullet on-hit effects and build-ups still land; no evasion [wiki: Metal Skin, Weapon Damage] | 12 |
| Hero table, Shadow Transformation | Unstoppable + Invulnerable ... | + purges debuffs including ultimate ones [wiki] | 1 |
| Hero table | - | new row: Victor, Shocking Reanimation, purges incl. ultimate debuffs [wiki] | 1 |
| Defensive tools, Divine Barrier / Cheat Death | remove non-stun debuffs once | + Divine Barrier also removes ultimate debuffs | 1 |
| Defensive tools, Metal Skin | "spirit, melee [inferred], all status effects" | "spirit (incl. Paradox Kinetic Carbine), melee, bullet on-hit effects and build-ups (e.g. Haze Fixation stacks)" | 12 |
| Not in the game files #1-#3 | exception list, item debuffs, delayed effects unknown | replaced by one open item (#1: anything not on the wiki list); old #1-#3 moved to "Settled from the wiki"; #4-#10 keep their numbers | 1 |

## ontology/mechanics/economy_and_slots.md
| where | old | new | section |
|---|---|---|---|
| tag line | no [wiki] | adds `[wiki: Page]` | - |
| Sell price bullet | "[inferred] half; no full-refund window found" | half; full price if sold before leaving the shop area [wiki: Items] | 6 |
| Investment units | weapon %, spirit flat both [inferred] | confirmed [wiki: Items]; vitality base = starting + boon HP, item HP added after [wiki: Health]; selling loses investment | 6 |
| Level-ups | "At 0, 500, 1,400 and 3,200" | + sub-bullet: HUD-total equivalents 600 / 1,100 / 2,000 / 3,800 [wiki: Boon]; first three unlocks non-ult; losing souls keeps level | 9 |
| 35 boons / 32 points | [inferred] | confirmed, tier costs 1/2/5 [wiki: Boon] | 9 |
| Slot table, Total | 12 [inferred] | 12, + [wiki: Items]; new row "Active items: at most 4" | 6 |
| Not in the game files | 6 items | #1 and #5 settled; #2, #3 narrowed; "Settled from the wiki" list added (incl. AGENTS.md 9-vs-12) | 6, 9 |

## ontology/mechanics/macro.md
| where | old | new | section |
|---|---|---|---|
| tag line | no [wiki] | adds `[wiki: Page]` | - |
| Trooper table, crit | 1.5 [file] | 1.5 (convar) vs 1.65 (wiki), conflict not settled | 4 |
| Medic trooper | 13% + 150 + 2/min | + divided by nearby heroes [wiki: Healing] | 5 |
| Unsecured souls, Rate | unit [unknown] | per second; 6.34/s and 9.34/s examples [wiki: Souls] | 11 |
| Unsecured souls, Trailing | +75% | + 0.401 → 0.70175% (written without an arrow) [wiki agrees] | 11 |
| Unsecured souls | - | new row: spent after secured souls [wiki: Souls] | 11 |
| Soul Urn, Runner bonus | +35% [text] | kept; + "not on the wiki; ally-secured orbs split 50/50" | 10 |
| Mid Boss, Bounty | conflict unresolved | 1,500 + 25/min current; 3,000 was before 2026-10-30 [wiki: Midboss] | 10 |
| Rejuvenator credit | one credit per ally | + revive at 100% HP after 3 s; either team can claim | 10 |
| Rejuvenator bounty | 500 + 9/min | + Souls page agrees, Midboss page 1,500 likely typo | 10 |
| Timed objectives, Urn | "plus a 35% runner bonus" | + "(localization only; not on the wiki)" | 10 |
| Not in the game files | #3, #7 open; #10 refund window | #3, #7 marked settled (numbers kept); #10 narrowed to shop locations; #14 + wiki gives no rate; new #15 unsettled wiki differences (Sinner's 310, Rift 1,482, shield unit); "Settled from the wiki" list | 10, 11 |

## ontology/mechanics/formulas.md
| where | old | new | section |
|---|---|---|---|
| tag list | - | `[wiki: Page]` definition | - |
| 1.2 table | items + investment add [unknown] | still [unknown], + what the wiki formula implies; new row flat weapon damage order [wiki] | 3 |
| 1.4 fire rate | two items add [unknown]; slows "not modelled" | add [wiki: Fire Rate]; slow rule with −50% floor, `rps / (1 − net)` reading [inferred] | 12 |
| 1.7 headshots | formula without target term; 1.25 vs 1.65 unknown; `CritDamageReceivedPercent` "all 0 at this build" | formula with target term; 1.65 [wiki]; crit lists; corrected: `CritDamageReceivedPercent` is non-zero for 5 heroes (Seven 55 ...) and matches the wiki; cannot-crit row with Graves conflict | 2, 4 |
| 1.8 falloff | Bias() straight line [inferred] | linear [wiki]; setting "linear" | 3 |
| 3.1 max health | hp_base assumed; "what base HP means" [unknown] | starting + boon health [wiki: Health], wiki formula quoted | 6 |
| 3.2 resists | multiplicative assumed [unknown] | multiplicative [wiki]; innate boon + SP resists summed | 2 |
| 3.3 shred | negative-source formula (assumed) | R − S with separately stacked shreds, worked example, older options listed, Mid Boss 50% shred note | 2, 10 |
| 4 anti-heal | combine [unknown] | wiki rule | 5 |
| 5 investment | units [text]; sold items stop counting [unknown] | units confirmed [wiki]; sold items stop counting [wiki] | 6 |
| Sandbox test sheet | no status | one **Status** line per test (S2, S3, S4, S5a/b, S6b, S7, S9 settled by the wiki; S1, S5c, S6, S8, S10-S13 still worth doing); new S14 (item damage vs Light Eater) and S15 (trooper crit 1.5 vs 1.65) | 2-12 |

## ontology/mechanics/effects.md
- Resist shred section intro sentence: "How bullet resist shreds from different sources combine is not stated
  anywhere" → wiki rule, cited. No table row changed; no row added (see "Not applied").

## data_tools/build_hero_sheets.py (generator) and regenerated pages
- New `WIKI_NOTES` dict (Celeste: Light Eater per bullet hit/melee, Radiant Daggers amp 36%/66% as a buff on
  Celeste, Shining Wonder 14 bounces and the T2 90-vs-80 conflict; Infernus: Afterburn details, T2 is not
  lifesteal, lifesteal sources), printed in section 6.
- New `load_dispel_list()` / `dispel_listed()`: reads the new `hero | removed by Dispel Magic` table in
  removal_and_immunity.md; section 4 says "X is on the wiki's removed list (qualifier)" when the effect's
  source ability is on it, otherwise the text rule plus "not on the wiki's removed list (unconfirmed)".
  Source names split on "/" and matched by contains ("Uppercut" → "Exploding Uppercut").
- Ultimate rows: Dispel line adds "no ultimate is on the wiki's removed list"; Divine Barrier line adds "also
  removes ultimate debuffs [wiki: Status Effects]".
- Section 6 fixed lines: headshot "Unsettled" → settled [wiki: Weapon Damage]; tier costs → "not in the files;
  the wiki states them [wiki: Boon]"; Dispel line → lists the hero's wiki entries.
- Quirk "headshot damage taken N%" was a misreading of `CritDamageReceivedPercent` (it is a reduction): now
  "headshot crit reduction N% ... headshots against this hero deal xM" (Seven x1.292, Mo & Krill / Silver (T)
  x1.520, Rem / Viscous x1.585).
- Tag line on every page and the README now list `[wiki: Page]`; README section-4 rule text and the tier-cost
  rule updated.
- Run: `& $py data_tools\build_hero_sheets.py` → "wrote 45 hero pages + README"; labels unchanged
  (hybrid 19, spirit 7, gun 19). Changed: 45 of 45 hero pages + README. Diff check: every changed line is one
  of the tag line, section-4 intro, Dispel / Divine Barrier answers, section-6 lines, the crit-reduction quirk,
  or the WIKI_NOTES lines; no number in sections 1-3 or 5 moved. Section 4 answers now: 203 "on the wiki's
  removed list", 17 "not on the list". `celeste.md` line "Headshot multiplier ... Unsettled" is gone;
  Light Eater per-hit line now has the wiki note next to it.

## Not applied, and why
- `effects.md`: no Radiant Daggers row. Per the wiki it is a buff on Celeste (outgoing spirit amp), and
  effects.md only has tables of effects put on targets; a row under "Damage-taken amp on target" would be wrong
  and the hero-sheet generator and viz/build_data.py would treat it as a debuff Dispel removes. Put it in the
  hero sheet via WIKI_NOTES instead. No Cheat Death row either: effects.md has no healing table (it points to
  healing_and_antiheal.md, whose Cheat Death row was already right and now carries the wiki tag).
- `effects.md` Spirit Rend row (−8% + −7%/stack ×4) vs wiki "total −33% with the component": neither
  additive (36%) nor multiplicative (31%) gives 33; left as is (wiki_lookups also did not check it).
- `AGENTS.md` known gap #5 (9 vs 12 slots): AGENTS.md is off limits; the settlement is recorded in
  economy_and_slots.md.
- `WEAPON_DAMAGE_STACKING`: left "additive" and [unknown]; the wiki implies it but does not state it.
- Trooper crit 1.5 vs 1.65, ground-orb growth, Sinner's 310 vs 155, Rift base 1,482 vs 1,260, Mid Boss shield
  unit, Shining Wonder T2 90 vs 80: kept as open conflicts, both values written.
- Graves can-crit: wiki says no, file says `CanCrit` true; calculator follows the file.
- Mystical Piano (Street Brawl) left out of the Dispel "not on the list" items (not normal mode).
- `viz/build_data.py` reads `[file|text|inferred]` tags only; `[wiki: ...]` tags there default to "text".
  Not changed (outside this job).
- `celeste.md` line 96 "Bounces 8: only one hit counted": still true of the calculator's rotation, kept.
