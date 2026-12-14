# pot_dl: how they decide a purchase

> Source notes for `playbook/BUYING.md`, the book that synthesises all eleven creators. Read that first; this page is the evidence behind it.

> One player's method, opinion layer. Not a rule. pot_dl ("Pot"), a Celeste player who posts replay-coaching
> sessions of viewers' games. Level: **self-claim only**. In J_4lqe2WleQ he says he is top 500 North America and
> around number 12-13 on Celeste; the title of _vn3iy98W3Q (his own channel) says "Top 1%". Not verified. The
> players he coaches are lower: the Celeste student says Sentinel rank; the Violet student's rank is not clear.
> Videos:
> - J_4lqe2WleQ "STOP FIGHTING LIKE THIS | CELESTE COACHING", published 2026-11-28, 7,295 words, 46:02. He says the
>   session was recorded on 11-24, so the game reviewed is **pre-patch**.
> - _vn3iy98W3Q "Bad Rotations Are Costing YOU Games | Top 1% Deadlock Coaching (VIOLET)", 2026-11-24,
>   **pre-patch**, 8,044 words, 42:53.
> Read in full: both. Most of both sessions is macro (farming between waves, objectives, rotations); purchase
> reasoning comes in short passages, collected here. Timestamps are approximate (word position / total words x
> duration). The coached players are not named here.

## How they decide a purchase

He never lists his steps; the order below is **inferred by us** from what he asks when he stops on a purchase.

1. **Who on the enemy team actually deals this damage type?** Before a resist item, he counts the enemy heroes who
   do that damage. A bullet-defence item is only worth it if enough of the damage is gun (J_4lqe2WleQ ~16:00).
2. **Which item in that category fits how the damage arrives?** Many medium spirit hits vs a few big ones decides
   between Witchmail and Spellbreaker (~17:40).
3. **Is the threat already answered?** One fed gun hero justifies one bullet-defence item; once that is bought, a
   second one for the same hero is wasted (~34:00).
4. **What do I sell?** Sell the weakest item, never the item that carries the build (~34:00).
5. **Does the item fit my hero's way of fighting?** An item whose value needs you in a bad position (Arctic Blast on
   a squishy flyer) or that does one burst on a non-burst hero is suspect (~11:00, ~13:50, ~39:00). Items that
   multiply what all your abilities already do are preferred: "the item that lets you hit more people" beats more
   damage (J_4lqe2WleQ, ~34:30).
6. **Am I ahead or behind?** Behind, do not build defensively; buy an offensive item (~20:30).
7. **Did the last item earn its price?** He reviews actives after the game: Counterspell got no value, "might as
   well have bought a damage item" (~41:40).
8. **Am I using the item the way it pays?** Fortitude pays through regen when you stop taking damage, so a
   Fortitude owner should not walk back to base to heal (_vn3iy98W3Q ~17:20).
9. **Timing: spend before the big fight** (_vn3iy98W3Q ~21:35), and buy at the nearest shop rather than the base.

## How it connects to the state of the game

- **Ahead or behind** changes the item class: ahead, a carry can play aggressively with what he has; behind,
  defensive items do not change a fight you should lose on paper, so he wants damage (J_4lqe2WleQ ~20:30).
  He also separates "ahead" fights from "even" fights for a squishy hero: running into fights works only when you
  are far ahead.
- **Who is fed** decides counter items: a bullet item is right when the only gun threat is the most-fed enemy
  (~34:00); Witchmail vs Spellbreaker "depends how fed the Paradox is" (~17:40).
- **Objectives and timing**: buy right before a rift/objective fight; after depositing the urn at an objective
  fight, sell a cheap item and buy Counterspell for the coming team fight (~27:30).
- **Enemy composition**: with many area ultimates on the enemy team he wants the squishy carry to play slower and
  airborne rather than buy more defence (~41:00).
- **Hero identity**: Violet wants cooldown items because her kit reduces cooldowns per hit (_vn3iy98W3Q ~37:50);
  Alchemical Fire is "useful, not on Celeste" (J_4lqe2WleQ ~45:30).

## Worked examples

- **Plated Armor into a mostly-spirit team** (J_4lqe2WleQ ~16:00-17:40). Celeste buys Plated Armor. He calls it a
  bad buy: of the enemy heroes only Paradox and Haze do gun damage. Witchmail would have been best because it
  procs on many spirit hits; Spellbreaker is a close second; which one depends on how fed the Paradox is.
- **Second bullet item for one fed Haze** (~34:00-35:00). Later, with Haze the most-fed enemy, Plated Armor is
  "a good idea". But the student then buys another bullet-resist item and sells Greater Expansion. Wrong twice:
  Plated already solves the only gun threat, and Greater Expansion is the best item because it enlarges every
  ability (ball, shield explosion, daggers, ultimate). Sell the green shield instead and keep or rebuy the
  Expansion line.
- **Behind, what to buy** (~20:30). Asked what to buy once the enemy has the Rejuvenator: offensive items such as
  Spellslinger, because a defensive build does not win a fight you are behind in.
- **Counterspell bought, no value** (~27:30 and ~41:40). He suggests selling extra regen for Counterspell before a
  team fight against several big ultimates, but in the review notes it got no value and is hard to use.
- **Arctic Blast on Celeste** (~11:00, ~13:50, ~39:00). Value comes from one-shotting mobile squishy heroes
  (Paradox, Haze, Pocket named). But it is a lot of souls for one burst on a hero that is not bursty, and to hit
  with it you must be in front of the enemy, which a squishy flyer should avoid. Verdict left open: "I see the
  value" when it kills Haze, "its flaws" when it drags her into bad positions.
- **Fortitude on Violet** (_vn3iy98W3Q ~17:20). The student bases at full HP. Fortitude's value is regen while
  not taking damage, so with Fortitude you should almost never base to heal.
- **Tankbuster** (~21:50). He looks at the enemy team's numbers and calls Tankbuster "not a bad buy" there.

## Principles, reasons and our check

**Count the enemy heroes of a damage type before buying resist to it.** **Their reason.** Plated Armor only helps
against the two gun heroes. **Mechanism in the files.** Plated Armor: 30% chance to deflect a bullet, 50% chance to
block bullet on-hit effects, 130 health; nothing against spirit (`out/items.md`, Plated Armor). **Our check:** holds.

**Witchmail when spirit damage comes in many hits; Spellbreaker for big hits.** **Their reason.** Witchmail "procs
on everything". **Mechanism in the files.** Witchmail triggers on spirit hits of 75+ damage (1 s internal cooldown,
4 s off a random ability), 22% Spirit Resist; Spellbreaker triggers on 175+ (9 s cooldown) for 65% reduction, 18%
Spirit Resist (`out/items.md`). **Our check:** holds.

**One counter item per threat; do not double up on a solved threat.** **Their reason.** Plated already handles the
only gun hero. **Mechanism in the files.** Resists stack with diminishing returns (`damage_and_stacking.md` lines
83-87). **Our check:** holds as a mechanism; "solved" is his judgement.

**Prefer items that make all abilities hit more targets over raw damage.** **Their reason.** Greater Expansion
procs on every ability; hitting four or five enemies stacks his daggers faster. **Mechanism in the files.**
Greater Expansion: "Increases the range and effect radius of your abilities and items", +30% Ability Range
(`out/items.md`). The base line lists only range; the radius amount is not in our file. Upgrades from Mystic
Expansion (`economy_and_slots.md`); the transcript says "mystic vulnerability", most likely a caption or slip for
Mystic Expansion. **Our check:** holds with a condition: only for AoE kits like Celeste's.

**When behind, buy offence, not defence.** **Their reason.** Defensive items do not let you win a fight you are
behind in. **Mechanism in the files.** None directly; it is a judgement about fights. **Our check:** cannot be
checked from the files. Note it disagrees with common "buy defence when behind" advice (see below).

**Fortitude pays only if you stay out.** **Their reason.** Its value is the healing. **Mechanism in the files.**
Fortitude: 375 bonus health, regen 2.25% max HP after 10 s without taking damage, and +1.5 m/s move speed
(`out/items.md`, Fortitude). **Our check:** holds for the regen logic. His side remark that Fortitude gives "no other
stats other than HP" is **contradicted**: it also gives move speed.

**Spend before the big fight.** **Their reason.** Unspent souls do nothing in the fight. **Mechanism in the files.**
Items and investment bonuses only apply once bought (`economy_and_slots.md`). **Our check:** holds.

**Tankbuster is not affected by Transcendent Cooldown.** **Their reason.** Stated as known. **Mechanism in the
files.** Tankbuster has no Cooldown field; it "charges up over time" (Corrupted line shows a Charge-Up Time)
(`out/items.md`). Transcendent Cooldown gives 25% item cooldown reduction. **Our check:** cannot be checked: the
files do not say whether item cooldown reduction shortens a charge-up.

## Conditions and limits

- Both games are **pre-patch** (2026-11-24 or earlier). He says the post-patch game is "more early game focused and
  snowbally" but the ideas still stand.
- Self-claimed level; coached games are at mid ranks (one student says Sentinel). Much of the advice is about what
  works "in these lobbies".
- He says repeatedly he does not play Violet and cannot judge her build; his Violet item remarks are hedged.
- Celeste-specific: the Greater Expansion and Arctic Blast reasoning rests on her kit (AoE abilities, squishy flyer).
- Other figure he states, not about items: hero-kill splits "108% solo, 100% two, 80% three, 66% four"
  (_vn3iy98W3Q ~41:30). The files give a team total of 125 / 115 / 85 / 70% for 1-4 participants
  (`ontology/mechanics/macro.md`, Hero kill bounty table). Same direction (splitting loses souls), different
  numbers.

## Typical specific answers they give (lookup, not method)

- Against a team whose damage is mostly spirit with two gun heroes: Witchmail, not Plated Armor, because Witchmail
  procs on every heavy spirit hit. (J_4lqe2WleQ)
- Against one very fed Haze as the only gun threat: one Plated Armor, not a second bullet item. (J_4lqe2WleQ)
- On Celeste: keep Greater Expansion; sell a cheap shield item first. (J_4lqe2WleQ)
- On Celeste behind, enemy holding the Rejuvenator: an offensive item such as Spellslinger. (J_4lqe2WleQ)
- On Celeste: Arctic Blast is good against mobile squishy heroes but pulls you into bad positions. (J_4lqe2WleQ)
- Counterspell: hard to use; check whether it earned its price. (J_4lqe2WleQ)
- On Violet: cooldown items, because of her kit. (_vn3iy98W3Q)
- Fortitude owners: do not base to heal. (_vn3iy98W3Q)
- "Fortitude gives only HP": contradicted, it also gives move speed (`out/items.md`).
