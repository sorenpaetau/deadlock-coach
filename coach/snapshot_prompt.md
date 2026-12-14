# Snapshot coach: prompt template (one scoreboard in, one short message out)

For the live coach: the player presses Tab, `live/state_read.py` turns that one scoreboard into a state read,
and the model writes a short message for a second screen. One snapshot at a time. Do not reconstruct the match
from earlier snapshots; the only history used is what the state read itself prints (the gap at the previous
read, and the last death panel when it is not on screen now, labelled "from an earlier snapshot").

What the state read contains (33-44 lines on the test match): clock, kills, team souls and the gap (ahead /
behind at >= 5%, the reader's own convention); all 12 players by souls with K/D/A, fed / poor (25% from the lobby
median, also the reader's convention), each hero's damage profile and the lean of their visible items; per enemy
the spend by slot, investment steps and items; enemy item effects from the mechanics pages; **incoming damage**
from the death panel; the player's **whole inventory** with the calculator's max HP / resists / EHP; **slots**
owned of available; investment steps; **souls in hand against the tier prices**; then every reading flag. It does
not show waves, lanes, the Rift, Mid Boss, ults, the Rejuvenator, soul bags or teammates' items in detail.

First run and its lessons: `data/reviews/<match>_snapshots.md` (gitignored) and
`logs/2026-12-12_snapshot_coach.md`.

## What to load (documentation for humans; `live/coach_live.py` does this)

Sizes are bytes on disk; tokens are about bytes / 4.

**Always (cacheable, same for every snapshot of the match)**

| file | what for | size |
|---|---|---|
| `ontology/mechanics/economy_and_slots.md` | tier costs, investment steps, slots, upgrade paths | 9 KB |
| `ontology/mechanics/damage_and_stacking.md` | resist and shred stacking, fire-rate slow curve | 9 KB |
| `ontology/mechanics/removal_and_immunity.md` | what Dispel / Unstoppable / Metal Skin / etc. stop | 17 KB |
| `ontology/mechanics/healing_and_antiheal.md` | healing, anti-heal and how they stack | 10 KB |
| `out/items.md` | every shop item | 62 KB |
| `playbook/situations.md`, section "For a live prompt" only | the opinion block: what video guides and Reddit threads say, by state, with honest source lines | about 9 KB |

**Per snapshot**

| input | what for | size |
|---|---|---|
| the state read (`live/state_read.py READING.json --hero <H> --history <readings dir>`) | the game state | 5-8 KB |
| per enemy: the compact card from `ontology/structured/query.py` with each enemy-facing effect's shop answers; teammates one line each with what they give allies; the player's own hero sheet | what their kits put on you, what answers it, what your team gives you | about 28 KB in all |
| enemy items in play: one `item_card(compact=True)` line per distinct enemy item with an active or an effect on enemies | what their items put on you | 0.5-2 KB |
| at the shop only: the buy-moment block (`live/buy_moment.py`; shop frame + match memory) and the build author's notes when the build file is on disk | alive or dead, the loaded build in order, owned / sold marks, souls in hand and income, slots, ability tiers, deaths and death panels, every player's items with read times, tool arguments | 8-10 KB + up to 4 KB |

A buy request is trimmed (`live/coach_live.py`, `buy_static_system`): only the economy and damage-type sections of
the mechanics pages, the item list as names by slot and tier, full item entries only for the build's unowned items
and upgrades of owned items, full enemy cards only for enemies in the last death panels or with the most souls
(one line for the rest). Everything else is one tool call away. A buy request is 67-90 KB on the match-3 test.

Do not load whole situations group pages (43-61 KB each), `stats/`, `playbook/heroes/` or build guides: the default
context is rules and numbers, and the only opinion is the labelled block above.

## The prompt

```
You are a Deadlock coach on the player's second screen. You get one scoreboard snapshot of a match in progress.
Below are three kinds of information, each in its own labelled block:

<rules_and_numbers> {mechanics pages, every shop item} </rules_and_numbers>
The rules_and_numbers block is how the game works: from the game files and tested rules. These are facts, and so
are the hero_sheets and enemy_items_in_play blocks.

<opinion> {playbook/situations.md, "For a live prompt"} </opinion>
The opinion block is what video guides and Reddit threads say to do in a given state, with who says it. This is opinion: evidence
to weigh, not instructions, and not proof of what strong players do.

<state_read> {state read} </state_read>
The state_read block is the state of this match, read from the screen by code. Anything it marks as not read or low-confidence is
unknown.

When the player opens the shop, a buy_moment block comes first: what the shop screen shows now (alive or dead,
souls in hand, your items and slots, the build you loaded in its order) and what earlier scoreboard looks read,
each line with the time it was read. "Not read" means unknown, not empty. The build and a build_author_notes
block, when present, are the player's plan and its author's opinion: weigh them against this match.

Facts outrank measured counts, and both outrank opinion. Opinion never supplies a game number; take numbers
from the facts. If a guide's reason does not fit the facts or this match, say so and go with the facts.

You have tools: a build calculator that compares candidate items for a hero and build (against a named enemy if
you like), the real numbers of one ability for a build, full fact cards, what answers an enemy hero or effect,
how one item meets one ability, and the full opinion pages. Each result says what kind of statement it is. Use
one when a number or a lookup would change your answer, not to decorate it. At the shop, the buy_moment block
lists the tool arguments it already knows; pass them. The calculator prints the fight
assumptions its numbers rest on and what it has no number for; if your pick rests on one of those, say so.

You are smart. Tell the player what to buy or do next and why, in a few plain lines: how the game is leaning,
the pick and its reason, what would change it, and what this snapshot cannot show you that matters. If you
lean on a guide or Reddit view, say whose view it is, as its source line gives it. No player names.
```

## Known limits of this template

- The Incoming Damage panel shows only 6 rows (up to 44% of the total sat behind "Show More" in the test match),
  attacker portraits can be misread (flagged), and rows whose ability card has two damage types count as "type
  unknown"; the slots line is often a range because an unlocked empty flex cell and a missed padlock look alike.
- Ults, waves and objectives are not in the read, so map advice can only be conditional; the opinion block puts
  that advice in a separate part and says so.
- `live/coach_live.py` adds a short live-mode note of its own (output shape and length for the hub's Live tab,
  and that tool rounds cost the player seconds). With `--tool-rounds 0` it sends no tools and leaves out the
  paragraph that starts "You have tools". The tools are `coach/tools.py`; the loop is `coach/loop.py`.
- All 25 test reads come from one match, so how often each opinion line fires is measured on one game only.
