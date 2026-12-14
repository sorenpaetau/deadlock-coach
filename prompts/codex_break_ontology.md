# Brief for Codex: try to break the ontology

Start in a fresh session with no memory of building this. You built most of `ontology/structured/`; now your job is
the opposite one. Assume it is wrong and find out where. Read `AGENTS.md` first (the owner's goals and limits), then
`ontology/structured/README.md` and `ontology/COMPARISON.md`.

## What is being claimed
`ontology/structured/` (entities.json, relations.json, rules.json, wiki_facts.json, rebuilt by `build.py` from the
game files in `data/deadlock-data/data/`) claims to be a faithful model of how Deadlock's heroes, abilities, items
and effects interact: who applies what to whom, how strong, how long, at which upgrade tier, and what removes,
blocks or reduces it. A coach model is handed cards rendered from it (`query.hero_card`, `item_card`,
`answers_for_hero`) and treats them as true. Prose rules, formulas and wiki answers live in `ontology/mechanics/*.md`.

Clone https://github.com/deadlock-wiki/deadlock-data if `data/deadlock-data/` is not there (it is gitignored).

## Two different questions. Keep them apart in your report.
1. **Is it false?** Facts that contradict the game files or the in-game text.
2. **Is it the wrong model?** Things about the game that this shape cannot say at all, or says in a way that will
   mislead a model reasoning from it.

## Ways to attack it
- **Independent re-derivation.** Do not read `ability_effects.py` / `item_effects.py` first. Pick 15 heroes and 40
  items at random (state the seed), read their raw game data and tooltip text yourself, write down what each does,
  THEN compare with the cards. Report every difference, and for each say which side is right.
- **Hand-written rows.** About 600 relations come from hand-written tables in the two effect scripts. Those are the
  rows a patch will silently break. Check them against current tooltip text; list any that no longer match.
- **Target and scope errors.** Self vs ally vs enemy, single target vs area, "on hit" vs "on cast", effects that
  only exist at an upgrade tier, effects that need a condition (headshot, melee, below some health) recorded as
  unconditional.
- **The answers side.** `answers_for_effect` / `answers_for_hero` say which shop items answer an effect. Look for
  answers that would not work in a real game: an item that removes debuffs listed against something applied
  continuously, an immunity that cannot be activated while the effect is on you (stuns, silences), a resist counted
  as a counter to a thing it does not reduce. Also look for real answers that are missing.
- **Rules.** `rules.json` turns general statements ("removes all debuffs except...") into coverage. Check each rule's
  scope against the item text and against `wiki_facts.json`. Find a case where a rule claims an answer the wiki list
  denies, or the reverse.
- **Blanks.** Many relations have no magnitude or duration. Which blanks are honest (the game gives no number) and
  which are extraction misses? Note: another agent is filling timers and missing numbers tonight, so audit the
  latest commit on `main` and say which commit you looked at.
- **What the shape cannot express.** Think about what decides fights and purchases in this game and check whether
  the model has a place for it: scaling with spirit power and with items, stacking and diminishing returns, ranges
  and line of sight, cast times and travel times, cooldown against duration (uptime), abilities that change form,
  interactions between two abilities on the same hero, things that depend on the target's state. For each one that
  has no place: does it matter for buy advice, and what is the smallest change that would hold it?
- **Read a card as the coach would.** Take one enemy team of six, render `team_cards`, and read it cold. What would
  you conclude that is not true? What is missing that you would need before recommending an item?

## Rules of engagement
- Read-only on `ontology/structured/` and everything else. Write findings to `ontology/REDTEAM_codex.md` and your
  working notes to `logs/2026-12-13_codex_redteam.md`. Work on a branch and open a pull request with those two
  files, or post the findings as a comment on the GitHub issue this brief is linked from.
- Every finding: the entity, what the model says (file and id), what the game says (file, key, or tooltip text), a
  verdict (false / missing / misleading / cannot express / fine), and how sure you are.
- The owner does not want decorative numbers or a long list of nitpicks. Lead with the handful of findings that
  would change what a coach recommends. Say plainly what you did not check. If the model held up where you pushed,
  say that too.
- Do not fetch deadlock.wiki by script (it blocks scripted requests and the project does not work around that).
  The game files and the wiki answers already recorded in `ontology/mechanics/wiki_lookups.md` are your sources.
