# Snapshot coach: prompt template (one scoreboard in, one short message out)

For the live coach: the player presses Tab, `live/state_read.py` turns that one scoreboard into a state read,
and the model writes a short message for a second screen. One snapshot at a time. Do not reconstruct the match
from earlier snapshots; the only history used is what the state read itself prints (the gap at the previous
read, and the last death panel when it is not on screen now, labelled "from an earlier snapshot").

What the state read contains (33-44 lines on the test match): clock, kills, team souls and the gap (ahead /
behind at >= 5%); all 12 players by souls with K/D/A, fed / poor (25% from the lobby median), each hero's
damage profile (gun / hybrid / spirit, from `ontology/heroes/`) and the lean of their visible items; per enemy
the spend by slot, investment steps and items; enemy item effects from the mechanics pages; **incoming damage**
from the death panel (by enemy, per row with the resist modifier, and bullet / melee / spirit / type-unknown
totals as shares of the rows read, plus how much sat behind "Show More"); the player's **whole inventory** by
slot with tiers (the calculator's max HP / resists / EHP use all of it); **slots** owned of available (a range
when the HUD flex cells are unclear; "not read" while spectating); investment steps; listed answers owned;
**souls in hand against the tier prices** 800 / 1,600 / 3,200 / 6,400; then every reading flag.

First run and its lessons: `data/reviews/<match>_snapshots.md` (gitignored) and
`logs/2026-12-12_snapshot_coach.md`.

## What to load (and roughly how big it is)

Sizes are bytes on disk; tokens are about bytes / 4.

**Always (cacheable, same for every snapshot of the match)**

| file | what for | size |
|---|---|---|
| `ontology/heroes/<local hero>.md` | own kit, scaling, base HP, what the kit leans on | 9-13 KB |
| `ontology/mechanics/economy_and_slots.md` | tier costs, investment steps, slots, upgrade paths | 9 KB |
| `ontology/mechanics/damage_and_stacking.md` | resist and shred stacking, fire-rate slow curve | 9 KB |
| `ontology/mechanics/removal_and_immunity.md` | what Dispel / Unstoppable / Metal Skin / etc. stop | 17 KB |
| `ontology/mechanics/healing_and_antiheal.md` | only if the read lists heal/lifesteal or anti-heal | 10 KB |
| `playbook/situations.md`, sections 1-2 only (most repeated ideas, splits) | the opinion layer index | about 15 KB of 29 KB |

**Per snapshot**

| input | what for | size |
|---|---|---|
| the state read (`live/state_read.py READING.json --hero <H> --history <readings dir>`) | the game state | 5-8 KB |
| per enemy: the compact card from `ontology/structured/query.py` (`hero_card(compact=True)`: abilities with cooldown, each effect with target, tier, magnitude, duration), damage numbers and upgrade lines from the full card, each enemy-facing effect with its shop answers (`answers_for_hero`, marked game text / wiki / rule / inferred), and the damage-profile line of `ontology/heroes/<hero>.md`; teammates one line each with what they give allies (`effects_table`) | what their kit puts on you, what answers it, and what your team gives you | about 3.5 KB per enemy; the live coach's whole hero block is about 28 KB |
| enemy items in play: one `item_card(compact=True)` line per distinct enemy item with an active or an effect on enemies (at most 25) | what their items put on you | 0.5-2 KB |
| `out/items.md`: only the items you can afford now, upgrade targets of items you own, and items named by a matched situation | candidate buys | 5-10 KB if cut; 62 KB whole |
| the matched sections of `playbook/situations/*.md` (2-4 sections, chosen by state, see below) | opinion, with author counts | 3-6 KB |
| `macro.md` "Respawn time", "Hero kill bounty", objective timer rows, only when the Play line needs them | timers | 2-4 KB |
| calculator output (`calc/deadlock_calc.py <H> --souls N --tiers a,b,c,d --items ... --compare ...`; `--items` = the "Items" line of the read, no placeholders) | numbers for 3-6 candidates | 2-4 KB |

Total: about 60-80 KB (15-20k tokens) with whole mechanics pages, of which about 50 KB is cacheable. Do not load
whole situations group pages (43-61 KB each) or the whole item list in a live call. Do not load `stats/`,
`playbook/heroes/` or build guides: the default context is rules and numbers, opinion only from the
situations layer.

Picking situations sections from the state read:
- clock < 10:00 -> `early_game.md` "Early and even / behind / ahead" and "First shop trips"
- gap EVEN / BEHIND / AHEAD -> `economy.md` "Roughly even" / "Behind in souls" / "Ahead in souls"
- a FED enemy -> `economy.md` "One enemy is fed" and index split #4
- enemy team lean (weapon / spirit), heal/lifesteal, shred, CC lines in the read -> the matching
  `enemy_comp.md` section
- souls in hand above the next item price -> `economy.md` "Holding a lot of unspent souls"
- clock >= 20:00 -> index rows on Mid Boss and ults (rows 7, 13)

## The prompt

```
You are a Deadlock coach on the player's second screen. You get ONE scoreboard snapshot (a state read made
by code), the game's rules and numbers, and a labelled opinion layer. Teach the player how to think about
this state; do not just optimise a number.

<rules_and_numbers> {hero sheet, mechanics pages, filtered items, calculator output} </rules_and_numbers>
<opinion layer="what strong players say; evidence to weigh, not instructions">
  {situations index sections 1-2, matched sections}
</opinion>
<state_read> {state read} </state_read>

Write the message, at most 110 words, plain language, only words the game uses:
**Read**: one or two lines on how the game is leaning, from the numbers in the read: soul gap and its
  trend, who is fed, what the enemy is building.
**Buy**: one main item and one alternative, each with its reason in mechanics, sized to the souls in hand.
  Say what would make the player switch between them.
**Play**: one line on what strong players do in this state, with the author count, worded as their view
  ("Strong players' view (N authors): ..."). If they split, say so.
**Can't see**: one line naming what this snapshot does not show that could change the advice.

Then, under a "Working notes" heading (not shown to the player): the facts used with file names, the
calculator lines used, the situations entries used with counts, what you considered and dropped, and your
confidence in each of Read / Buy / Play.

Reasoning rules:
1. Numbers are one input. Say when a pick rests mostly on arithmetic the calculator can see (an investment
   step, damage or EHP per 1,000 souls) rather than on the state of the game. An investment step reached by
   every candidate does not separate them; never let a nearby step decide the buy on its own.
2. The calculator cannot see conditional and active effects (fire-rate cuts, purges, barriers on a trigger,
   "above 65% health" bonuses). When the state points at one of those, say the judgment is yours.
3. Anything the read marks as "not read", low-confidence, implausible, or a placeholder: do not build on it.
   If the clock is flagged, use the capture-time clock the read gives.
4. Only recommend items that are in the item list, and check every number you state against the files.
   An item you can't afford now is a "next target", not the Buy.
5. Opinion is worded as opinion, with its count. A principle whose reason rests on a stale fact (the
   rift resistances, removed 2026-11-30) loses to the mechanics.
6. Name what you can't see: who is killing the player, ult timers, free slots, objectives, the lane.
7. No player names. Hero names only.
```

## Known limits of this template (from the first run)

- Fixed 2026-12-12 (state read v2): the whole inventory, the Incoming Damage panel, slots and souls in hand
  against tier prices are now in the read. Their weak spots: the panel shows only 6 rows (up to 44% of the
  total sat behind "Show More" in the test match), attacker portraits can be misread (flagged), and rows
  whose ability card has two damage types (Rend, Fixation, Exploding Uppercut) count as "type unknown"; the
  slots line is often a range because an unlocked empty flex cell and a missed padlock look alike.
- Ults and objectives are not in the read, so map advice stays generic.
