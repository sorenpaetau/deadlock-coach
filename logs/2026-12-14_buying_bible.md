# 2026-12-14: playbook/BUYING.md (the buying book)

Job: one book on how to decide a purchase, synthesised from the eleven creator pages, organised by the decision
and not by the creator. Output: `playbook/BUYING.md`. Side edits: Poshypop rows in `playbook/creators/README.md`,
one "source notes" line at the top of that README and of the twelve creator pages. Nothing else touched, nothing
committed, no network.

## What was read

- `AGENTS.md` (owner decisions), `playbook/REDTEAM.md` (what went wrong the last time opinion was written up).
- `playbook/creators/README.md` and all twelve pages: `poshypop.md`, `poshypop_method.md`, `midknight.md`,
  `ashires.md`, `deathy.md`, `heresy.md`, `cac2510.md`, `pot_dl.md`, `guywitamustache.md`, `andrewchicken.md`,
  `nightlyy.md`, `whichwiredl.md`. Read in full.
- Facts: `ontology/mechanics/economy_and_slots.md`, `damage_and_stacking.md` (full); `macro.md` lines 80-440;
  parts of `healing_and_antiheal.md` and `removal_and_immunity.md`; hero sheets by grep (Lash, Mina, Haze, Venator,
  Wraith, Abrams, Seven, Apollo and a few others).
- `coach/briefs/live_buy.md` for tone only (not edited).
- No raw transcript under `data/sources/` was re-read. The creator pages were detailed enough; where a page was
  thin the book says so.

## How facts were looked up (repeatable)

- Item text: `coach/tools.py` `items_md_entry(name)` for about 80 items, dumped to a scratch file, then read. Run
  with `python -X utf8` from the repo root.
- `run_tool('lookup', {'name': ...})` for Indomitable, Juggernaut, Mystic Reverb. The result is a dict; the text
  is under `'content'`. `run_tool('interaction', ...)` takes `answer`, `source`, `detail` (not `target`).
- Name check after writing: every item named in the book was tested against the `### Name —` headers of
  `out/items.md` (59 names, none missing); hero names against the files in `ontology/heroes/`.
- Spot checks after writing, by grep in the creator pages: HERESY's Unstoppable gate (about 25k souls, Dynamo
  excepted), AShires' 740 -> 1,021 health and his selling plan, Deathy's Ivy example, AndrewChicken's Drifter
  example, Cac2510's pre-game roster, Nightlyy's 5,600 figure, the trailing-team 20% landmarks in `macro.md`.

## Decisions about structure

- **Twelve chapters that follow the decision:** shape of the decision; what the hero is for; reading the game;
  build as plan and menu; spikes and spending steps; windows and tempo; ahead and behind; answering the enemy
  (whether and with what); answering the enemy (who, when, how many); slots and selling; not knowing; afterwards.
- **"Ahead and behind" got its own chapter** although the brief suggested folding it into "reading the game". It
  is the largest disagreement among the eleven and needs the mechanics, both sides and a five-way fork.
- **"Answering the enemy" was split in two** (does the answer work / who buys it and when). As one chapter it was
  a third of the book.
- **Macro is not a chapter.** Respawn, bounty, the objective clock, the catch-up rules and the rift rules appear
  where they drive a buy (chapters 1, 6, 7).
- **Every chapter:** the player's question in italics, the reasoning, the mechanics with our numbers, names
  inline, forks for disagreements, one or two credited examples as state / reasoning / buy, and one closing line
  "A coach needs to see:".
- **Forks written:** follow a build or make your own (ch. 4); cooldown items (ch. 5); buy small now or save
  (ch. 6); ahead (ch. 7); behind, by why you are behind (ch. 7); a fed gun carry (ch. 8); Unstoppable or
  Indomitable (ch. 8); Counterspell (ch. 8); when to counter (ch. 9); anti-heal (ch. 9).
- **British spelling.** One direct quote in the whole book (Midknight, nine words, chapter 5); everything else is
  paraphrase.
- **Who these people are:** one table near the end. Seven with a self-claimed level or coaching role, four
  unknown, none verified.
- **Appendix of typical answers:** 22 entries, each with who said it, pre/post-patch mark, our check and the
  condition. Labelled as a lookup, not the method.

## Things the book adds from the files that no creator states

- Unsecured souls are spent after secured ones, so "spend the bag" protects a bag only past the secured balance
  (chapter 6). This was a REDTEAM finding.
- The 20% net-worth landmarks (respawn penalty, rift trailing bonus, faster securing) as the nearest thing to a
  threshold for "behind" (chapter 3). Marked as a fact about the rules, not their advice.
- Selling lowers the category's spending count (chapters 4 and 10).

## Left out, and why

- Every creator number the files contradict (the list is README section 3). The correct value is used; the wrong
  one is not repeated. A correction is mentioned only where the reasoning leaned on it (HERESY's Healing Rite
  against Extra Regen; AndrewChicken's "everyone buys anti-heal").
- HERESY's damage-share figures (spirit share of team damage, share of a gun carry's damage that is spirit
  procs). Pre-patch, from a stats site, not checkable. The book gives his reasoning and says the figure cannot be
  checked.
- Pick rates and win rates. They belong to `stats/`.
- AShires' per-hero counter list (July 2026). Only the entries with a stated reason went into the appendix.
- The two worked moments in `poshypop_method.md`. They are our application of his method, not his examples.
- Poshypop's macro teaching that does not touch a purchase (wave management, deathball).
- Hitbox claims (Poshypop on Mina) are kept as his read and marked as not in our files.

## Problems found, not fixed (outside this job's scope)

- **Indomitable is described wrongly in two of our own pages.** `playbook/creators/nightlyy.md` (around line 113)
  and the Nightlyy row of section 3 in `playbook/creators/README.md` say Indomitable is a barrier and resists with
  no crowd-control protection. `out/items.md` does not carry the item's description, which is probably why. The
  tooltip text recorded in `ontology/mechanics/removal_and_immunity.md` (lines 117 and 181) says the next stun,
  chain, immobilise, sleep, silence or fear is cleansed automatically, once per cooldown. The book uses the
  cleanse. So Nightlyy's "Indomitable is anti-CC" holds, and that README row should be corrected.
- `out/items.md` omits description text for some passive items (Indomitable is one). Worth a look in
  `build_corpus.py` by whoever owns the code.

## Length

838 lines including blank lines, 686 lines of text, about 11,000 words, wrapped at about 115 characters. That is
above the 400 to 700 line aim. The longest parts are chapter 8 (the checks on whether an answer works) and the
appendix. If it has to shrink, cut there first: the appendix entries that only point back to a chapter fork, and
the examples in chapters 9 and 10.

## Side edits

- `playbook/creators/README.md`: top line (source notes for the book); intro sentence about Poshypop's rows;
  authors table row; "eleven authors" sentence; his order in 2a; his row in 2b (which shared questions he asks,
  and the questions of his own). The counts in 2b were left as counts of the other ten.
- One line under the H1 of each of the twelve creator pages.
