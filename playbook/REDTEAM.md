# Red team: the situations (opinion) layer, 2026-12-13

Adversarial read by a fresh agent. Read-only; nothing in the playbook was changed. Log of what was opened:
`logs/2026-12-13_redteam_playbook.md`. Sources are named by tag (`yt-<id>`, `rd-<postid>`), not by person.

## Summary

**How trustworthy is it as coach input?** The item and hero numbers inside the pages are mostly right: the
agents checked them against the game files and they hold. The weak part is everything around the numbers. The
author counts are presented as "independent strong players", yet the biggest ones are made up largely of anonymous
Reddit commenters from help, complaint and same-day patch-reaction threads, with almost no rank claims. And the
14-line live-prompt summary loses information in one direction: it keeps the verdict and the big number, and drops
the state qualifier, the opposing principle and the source mix. As written, the live section would make the coach
recommend anti-heal nearly every game, play passively whenever it is behind, and label both as strong-player
consensus.

**Single worst problem.** The counts. The coach prompt tells the model to write "Strong players' view (N authors)"
(`coach/snapshot_prompt.md` line 80; `live/coach_live.py` line 163 labels the block "what strong players say").
Take entry 8 (rift, "20"): 12 of its 20 authors are unnamed Reddit commenters. Seven come from one thread posted
the day the change landed (reactions and predictions, one built on a wrong 200-souls premise). Four come from a
"despise the new meta" thread and give no reason. Three of the 8 named authors posted before the change their
reason is supposed to rest on. Only 2 of the 8 named source headers state any rank, and one of those describes the
player shown in the video. That is exactly the
"pile of low-rank opinion presented as strong players agree" the owner is worried about.

**What I would cut from the live prompt today.**
- Entry 11 (anti-heal) as worded. It fires on 24 of 25 real state reads, and its "everyone buys" goes further than
  its main source.
- Entry 13 (Rejuvenator). The snapshot cannot show it, and it merges two principles that disagree on the page.
- The author counts on every line, or replace each with "N named creators + M Reddit commenters (threads)".
- The reasons of entries 3, 5 and 7 need rewording before they stay (see section 4).
- Entry 4 must get back its "team ahead or even" condition.

## The 14 live-prompt entries at a glance

| # | entry | verdict | main issue (details below) |
|---|---|---|---|
| 1 | wave crashing | fine claim, overstated count | 13 of 20 authors are Reddit commenters; 10 come from two threads, but the label says "6 from one thread" |
| 2 | lane even: clear before trading | fine | 5 of 14 are Reddit commenters (4 from one losing-lane help thread); the snapshot cannot show lane state |
| 3 | lane lost: concede the Guardian | reason wrong | a death pays the enemy less than the Guardian (4a); "≈30" includes 11 Reddit commenters from one thread that disagree among themselves |
| 4 | after lane: farm the enemy side | wrong (state dropped) | the source principle is "team ahead"; the live line drops that (3b) |
| 5 | spend before fights; bag | partly wrong | spending does not secure a bag; "no power" contradicts the index's own flag (4d) |
| 6 | far ahead / richest: don't die | fine, wording overstated | the penalty is "richer than the enemy average", not "richest player" (3e) |
| 7 | team behind: stop forcing | reason unsupported | "comeback souls are lost on death" is not in our facts (4b) |
| 8 | rift up, behind | overstated | the count (2a); the reason omits what still favours the trailing team (4c) |
| 9 | ~20 min: Mid Boss | fine | mostly named video authors; the 38 s respawn matches `macro.md` |
| 10 | spikes and ults | fine | sound reason; the snapshot shows no ult state (7a) |
| 11 | enemy heals: everyone buys anti-heal | overstated verdict | 3a, 2c, 8a; the page also lists Siphon Bullets as anti-heal, which is wrong (1a) |
| 12 | counter-buying, "0-2" | fine reason, verdict number | "0-2 in all" is a rule of thumb; the page hides its own disagreement (5b) |
| 13 | holding the Rejuvenator | overstated | merges principles that disagree (3d); the snapshot cannot see it |
| 14 | late game: group, don't die | fine | 70 s at 30:00 matches; 7 of 9 authors are named |

## 1. Wrong game facts inside advice

**1a. Siphon Bullets listed as anti-heal.** `situations/enemy_comp.md` line 184, "Everyone buys some anti-heal": it
lists "Inhibitor or Siphon Bullets (gun, late)" as anti-heal options.
- Evidence: `out/items.md` line 615. Siphon Bullets steals max HP and has no Incoming Healing stat.
- The idea traces to a score-1 reply in `rd-1yg2vzp`. The main video source `yt-X5KmzW3tbYI` does not include it
  in its anti-heal family.
- Verdict: **wrong**. Fix: delete Siphon Bullets from the anti-heal list.

**1b. Buying in small steps does not convert unsecured souls.** `situations/economy_ahead_items.md` lines 352-353
say that buying in 800-soul pieces "turns them into items you can't drop".
- Evidence: `ontology/mechanics/macro.md` line 177 and `wiki_lookups.md` section 11 say unsecured souls are spent
  after secured souls. Spending only protects a bag once you spend more than your secured balance.
- `situations.md` line 359 already lists this exact claim as disagreeing with the game files, yet the page states
  it as a principle.
- Verdict: **wrong**. Fix: "spending protects a bag only past your secured souls; otherwise play safe until it
  converts".

**1c. Stale rift numbers on four pages.** Each of these compares sources against the old reading "≈3,924 at
12:00 / ≈6,810 at 25:00":
- `situations/economy_behind_even.md` line 185
- `situations/map_ahead.md` lines 252-253, 297 and 366
- `situations/map_objectives.md` line 39

`macro.md` line 245 and `situations.md` lines 312-321 now read 1,260 + 222 per minute after 12:00 (1,482 at 13:00,
about 4,150 at 25:00). Several "differs" verdicts are now "matches": the first rift at roughly 1,500 split six ways,
and "~4,000 at 25 min".
- Verdict: **stale / contradiction**. Fix: re-run the rift fact checks against the current `macro.md` line.

**1d. One solo-Walker figure, two verdicts.** `situations/map_objectives.md` line 240 says a source's "~2,000" for
a solo Walker matches 1,837.5. `situations.md` line 343 lists the same figure as a disagreement.
- Verdict: **contradiction (minor)**. Fix: pick one verdict.

**1e. A "disagreement" that is spawn time vs arrival time.** `situations.md` line 360: "waves at 1:30 / 2:30 /
4:30" vs "spawn at 0:16 then every 30 s".
- The sources are naming when a wave reaches the lane, not when it spawns. This is not a disagreement with the
  game files.
- Verdict: **fine-but-noted**. Fix: drop the line or note spawn vs arrival.

**Checked and fine.** These numbers on the sampled pages match `out/items.md` or the hero sheets:
- Items: Healbane, Toxic Bullets, Crippling Headshot, Decay, Spirit Burn, Inhibitor, Dispel Magic, Metal Skin,
  Slowing Hex, Battle Vest, Enchanter's Emblem, Disarming Hex, Focus Lens, Cursed Relic, Superior Duration,
  Unstoppable, and the tier and costs of Healing Nova and Heroic Aura.
- Hero sheets: the Doorman's door at 45 s base.
- `macro.md`: the respawn numbers used by live entries 9 and 14.

The "Disagrees with the game files" section of `situations.md` is good practice and mostly accurate.

## 2. Fake consensus

**2a. Live entry 8, rift when behind (`situations/map_ahead.md` lines 275-280; "20 authors, 19 post-patch").**
- 12 of the 20 are unnamed Reddit commenters:
  - 7 from `rd-1y9j0iq`, dated 2026-11-30, the day the resists were removed. These are reactions and predictions
    ("feels like it'll...", "which will be losing teams dodging rifts"). One counted comment's premise is that the
    rift is worth "200 souls split six ways", which `macro.md` contradicts.
  - 4 from `rd-1ygjfcv` (title: "Anyone else despise the new meta?"), all marked "no reason given".
  - 1 from `rd-1ydlxmt`.
- 3 of the 8 named sources predate the 2026-11-30 change that the live reason depends on:
  - `yt-2nnVJR_gCqM` (11-26)
  - `yt-zjnLopdtpdg` (11-27) and `yt-QyTYqL7dbdI` (11-19)
  - `yt-p_vAPYoeyuA` (11-13)
- "Post-patch" uses the 11-26 cutoff, but for this principle the cutoff that matters is 11-30. Counted from 11-30,
  the support is 5 named video authors plus 12 Reddit commenters.
- Rank: only 2 of the 8 named source headers state any rank, both taken from video descriptions; one of them
  describes the player shown rather than the author.
- Verdict: **overstated**. Fix: show it as "5 named creators after 11-30 + 12 Reddit commenters (two reaction
  threads)", or cut the number.

**2b. Live entry 1, never let a wave die (`situations/map_objectives.md` line 402; "20, 6 from one thread").**
- 13 of the 20 are Reddit commenters:
  - 6 from `rd-1yevb15`, a thread complaining about teammates in Standard mode
  - 4 from `rd-1yarj6g`
  - the rest from three other threads
- Several are listed only as "Reddit user, Reddit user [rd-…]" with no comment id, so you cannot check whether they
  are different people.
- The claim itself is well supported by `macro.md` arithmetic (one wave is 440-640 souls).
- Verdict: **overstated count, fine claim**. Fix: label it "7 named + 13 Reddit (2 threads give 10)".

**2c. Live entry 11, anti-heal (`situations/enemy_comp.md` line 187; "25, 7 from one thread").**
- The thread, `rd-1yg2vzp`, is a help request from a player one week into the game. Replies score 1-7, and no rank
  is stated.
- Of the four commenters listed by id:
  - one only says Spirit Rend is a gun item that one hero buys, which says nothing about anti-heal
  - one says teammates should also buy counters
- These are counted as support for "everyone buys some anti-heal".
- Verdict: **unsupported for those rows, overstated overall**. Fix: recount, keeping only comments that state the
  principle.

**2d. Left alone in a 2v1 (`situations/early_game.md` line 271).**
- 11 of 12 authors are Reddit commenters, 8 of them from `rd-1yg3nb7`. Line 272 shows those same commenters
  disagree about the Guardian (stand under it / don't / hold it until about 9:00).
- This feeds the "≈30 across pages" on live entry 3.
- Verdict: **overstated**.

**2e. The grading rule turns a handful of commenters into "widely repeated".**
- `situations/mid_late_clock.md` line 222 (Rejuvenator): 9 authors, 8 from `rd-1y5eiou`. That thread is dated
  2026-11-25, before the patch; only one supporter is post-patch.
- `situations/mid_late_clock.md` line 238: 4 anonymous commenters from two threads, graded "widely repeated".
- The rule (4 or more authors = "widely repeated") ignores who the authors are.
- Verdict: **overstated**. Fix: grade on named creators, and list Reddit support separately.

**2f. "Strong players" is asserted, not shown.**
- 51 of about 175 video and guide headers in `data/sources/` state any rank, mostly from titles describing the
  player shown. Reddit threads only have ranks "mentioned in thread".
- Many of the most-cited creators state no rank in their headers.
- The coach prompt still frames every count as strong-player consensus.
- Verdict: **overstated**. Fix: change the label in `coach_live.py` and `snapshot_prompt.md` to "what video
  creators and Reddit commenters say", and show the source mix.

## 3. Paraphrase drift

**3a. Entry 11: "everyone buys some anti-heal".**
- The main video source `yt-X5KmzW3tbYI` (counter guide, the passages about anti-heal per hero) frames it as
  "having anti-heal on your team". For one hero it calls the healing a weaker part of the kit than the ult.
- The page's own next principle, "Once the team has enough anti-heal, stop adding more" (`enemy_comp.md` line 190,
  4 authors), is missing from the live line.
- Verdict: **overstated**. Fix: "someone on the team carries anti-heal matched to their damage type; check what
  teammates already hold".

**3b. Entry 4 drops its state.**
- The source principle sits under "Team ahead after lane" (`situations/map_ahead.md` lines 11-15). The index row 13
  says "after lane, ahead or even".
- The live line says only "After lane, waves handled".
- A behind team invading the enemy jungle is the throw the behind entries warn against.
- Verdict: **wrong**. Fix: "After lane, ahead or even, waves handled".

**3c. Entry 8 gives a newer reason to older advice.**
- `yt-2nnVJR_gCqM` (11-26) says to split the opposite Walker when significantly behind. Its reason is the ult count
  and how the fight looks, given before the resists were removed.
- The live reason is "resistances were removed, so the richer team wins".
- Verdict: **overstated**.

**3d. Entry 13 merges a split.**
- It joins two principles: "take their map first" (`map_ahead.md` line 374) and "take one Shrine and leave"
  (`map_ahead.md` line 405).
- The page has a third principle, "Push structures together while the window lasts" (line 392). It disagrees with
  the first, and the page says so.
- `mid_late_clock.md` line 211 adds a fourth view.
- The live line reads as settled.
- Verdict: **overstated**. Fix: show it as a split, or drop the entry (the snapshot cannot show the Rejuvenator
  anyway).

**3e. Entry 6: "you are far ahead or the richest player".**
- The penalty compares you with the enemy average (`macro.md` line 296). `economy_behind_even.md` line 148 gets
  this right.
- The richest player on a losing team may pay nothing extra.
- Verdict: **overstated**. Fix: "richer than the enemy average".

## 4. Reasons that do not hold

**4a. Entry 3: "a death gives more than the Guardian does".** Arithmetic from `macro.md`:

| | 7:00 | 9:00 |
|---|---|---|
| base kill bounty | 550 | 650 |
| solo kill, team total 125% | 687.5 | 812.5 |
| with the first-kill +175 | about 860 | about 990 |
| Guardian, total to the enemy team | 1,375 | 1,375 |

Lane income lost during a 12-14 s respawn (about 180-220) is lost to you, not paid to them. So a death gives the
enemy less than the Guardian.

The advice can still be right: in practice the death usually costs the Guardian as well. The same principle even
cites a source saying to trade your life for a Guardian only if it costs them about two kills.
- Verdict: **wrong reason**. Fix: "dying usually loses the Guardian anyway and adds about 700-1,000 in bounty".

**4b. Entry 7: "comeback souls are lost on death".**
- Only neutral (camp) souls are unsecured (`macro.md` lines 162 and 405). Trooper souls are paid as orbs.
- `economy_behind_even.md` lines 93-94 itself marks "comeback creep souls arrive unsecured" as not in our pages.
- Verdict: **unsupported**. Fix: "camp souls, boosted when behind, sit unsecured and drop on death".

**4c. Entry 8 leaves out what the trailing team still has.**
- The trailing team keeps a 6 s capture against 18 s for the leader, and up to 14 rift troopers
  (`macro.md` lines 244 and 246).
- A comment in the very thread being counted says the capture speed was kept.
- "The richer team wins the fight" is true of any fight. The resists were an equaliser, not the whole picture.
- Verdict: **overstated**. Fix: add "capture still 6 s vs 18 s; it can be taken while their team is split".

**4d. Entry 5: the reason fits poorly with the facts.**
- "Unspent souls add no power": levels count souls earned (`macro.md` line 333). `situations.md` line 370 flags this
  exact phrase as disagreeing with our pages.
- Next to "unsecured souls drop", the line suggests that spending protects a bag. It does not (see 1b).
- Verdict: **contradiction**. Fix: "unspent souls add no item power; spending does not secure a bag; with a bag,
  skip optional fights".

**4e. Entry 11: "each anti-heal is applied by one damage type".**
- Decay is a targeted active (`out/items.md` line 760).
- Verdict: **fine-but-noted**.

**4f. "Resists combine multiplicatively" (`enemy_comp.md` line 338).**
- The rule is marked unknown in `formulas.md` 3.2, and the page says so.
- Verdict: **fine-but-noted**.

## 5. Contradictions not flagged

**5a. Waves late in the game.**
- `situations/map_objectives.md` line 121 says waves "matter less" from about 20 min.
- `situations/mid_late_clock.md` line 154 says that late, waves are "priority one".
- Both pages say "Who disagrees: none found".
- Live entries 1 ("before anything else") and 9 ("don't chase or farm") inherit the tension without saying so.

**5b. How many counter items.**
- `situations/economy_ahead_items.md` line 498 ("Budget about two slots") says "none found".
- But `situations.md` split 6 and `enemy_comp.md` line 341 name three authors who buy more.

**5c. Dispel Magic.**
- `situations/any_state.md` line 146, "Dispel Magic is a default defensive buy", sits against line 60 of the same
  page, "do not buy Dispel Magic … just to press on cooldown".
- Together with live entries 11 and 12, an anti-heal plus a default Dispel fills the "0-2 counters" before the
  match is read.

**5d. Rift value across pages.** See 1c.

**5e. Stale routing in the coach prompt.**
- `coach/snapshot_prompt.md` lines 55-60 route to `economy.md` sections, but that file is now a 534-byte stub.
- It sends Mid Boss and ults to index "rows 7, 13". Row 13 is now "take the enemy's side"; ults is row 20.
- This is outside the playbook, but it breaks how the layer gets used.
- Verdict: **stale**.

## 6. Verdicts smuggled in as principles

- **Entry 11, "everyone buys some anti-heal".** A team-wide buy order with no threshold: how much healing, and on
  whom?
- **Entry 12, "one item, 0-2 counters in all".** The number is a rule of thumb from one guide
  (`economy_ahead_items.md` line 494). The "slots are limited" reason does not produce 2.
- **Item verdicts in `any_state.md` and `enemy_comp.md`.** "Dispel Magic can be bought almost any game"
  (`any_state.md` line 147) and "Slowing Hex … rarely a bad buy" (`enemy_comp.md` line 385). Both have some
  mechanics behind them. They are still "buy X" defaults, which the owner asked to keep out of the default
  context. They are not in the live section today; keep them out.
- **Behaviour data in the opinion layer.** `situations.md` lines 275-276 mix our own match statistic ("248 of 300
  had Vitality 4.8K by 18 min") into the bare-recommendations list. That belongs in `stats/` by the owner's own
  layer rule.
- Fine: the "Bare recommendations" list is clearly labelled and not loaded live.

## 7. Holes

**7a. Six of 14 live entries key on things the snapshot never shows.** These are entries 1, 2, 5 (the bag), 8, 10
and 13: wave crashing, lane trades, the unsecured bag, rift up, ults up or down, holding the Rejuvenator.

`data/screens/readings/state_reads.md` shows:
- souls, the gap %, K/D/A
- items, enemy build lean, enemy item effects
- slots, investment steps, souls in hand

It shows no waves, ults, rift, Rejuvenator or bag. The model has to assume these states or ignore the entries.

**7b. What the snapshot does show, the live section mostly ignores.** The coach's job is "what to buy", and 12 of
14 entries are map play. Missing:
- enemy team weapon-heavy or spirit-heavy (`enemy_comp.md` has a 19-author gun principle and spirit sections)
- one fed enemy's specific build
- full slots and selling
- investment steps and "your first T3/T4 should be core"

The owner's own example ("they build heavy gun and you're behind") has no live line.

**7c. No thresholds.** "Behind", "far ahead" and "fed" are undefined in the live section.
- The state read uses 5% of enemy souls.
- `macro.md` puts full comeback at 20%.
- The wiki notes the first 3k of the gap is ignored.

The match in the readings sits at -6% to -24% from 13:39 on. Is that "behind" or "far behind"? The layer gives no
way to tell.

**7d. Behind gets only "don't".** In that same match the live section offers concede, stop forcing and skip the
rift. Comeback plays that the pages hold are not in the live section:
- the Urn when behind (`economy_behind_even.md` line 158)
- the desperation Mid Boss in the pit (line 221)
- pushing a lane away from the rift (`map_objectives.md` line 43)

**Not checked:** `mid_late_role.md`, `playbook/heroes/`, most of `early_game`, `enemy_comp`, `any_state` and
`map_even_behind`. I cannot say whether those pages cover these holes.

## 8. Would it bias the coach?

Read as the model receiving it, yes, in three directions.

**8a. Anti-heal every game.** The "Enemy heals or lifesteals" trigger is true in 24 of 25 state reads. A T1 Melee
Lifesteal on one enemy is enough, and the read even lists the enemy's Healbane under heal/lifesteal. With
"everyone buys", the coach will put anti-heal in most Buy lines.

**8b. Passive play.** 8 of the 14 entries (2, 3, 5, 6, 7, 8, 13, 14) tell the player not to fight, die, chase,
contest or overstay. Only entries 4, 9 and 10 push for fights or objectives, and entry 4 has lost its "ahead"
condition. Behind gets "concede / stop forcing /
skip the rift"; ahead gets "don't die". Expect the coach to steer toward safe farming whatever the match.

**8c. Authority by number.** Every line ends in a count (up to 25), and the prompt asks the coach to print
"Strong players' view (N authors)". The model will present these as consensus. The section's own warning ("a count
made mostly of one Reddit thread is weaker than it looks") sits in the long page, which the live coach does not
load.

**8d. Anchors.** "0-2 counters" plus anti-heal plus a default Dispel leaves the model little room to reason from
the enemy's actual damage, which is the reasoning the owner wants.

## What was checked and what was not

**Checked:**
- All 14 live-prompt entries: wording, mapped principle, author list and composition.
- Spread samples from:
  - `economy_behind_even.md` (whole page)
  - `economy_ahead_items.md` (ahead, fed, unspent souls, counter budget, spikes)
  - `map_objectives.md` (objectives, rift, Urn, Mid Boss, ults, fights, waves)
  - `map_ahead.md` (rift both sides, Mid Boss, Rejuvenator, closing)
  - `enemy_comp.md` (DoTs, healing, keep dying to one hero, tanky, mobile)
  - `early_game.md` (lane trades, 2v1, freeze)
  - `mid_late_clock.md` (mid game, late game, Rejuvenator)
  - `map_even_behind.md` (even)
  - `any_state.md` (buying philosophy, Dispel default)
- Five source files opened past the header (three Reddit threads, two videos); headers of about 20 more.
- About 30 item and hero numbers against `out/items.md` and the hero sheets.

**Not checked:**
- `mid_late_role.md` beyond its "Who says it" lines.
- Most of `early_game.md`, `enemy_comp.md` (gun / spirit / CC / stealth / ult sections), `any_state.md` and
  `map_even_behind.md`.
- `playbook/heroes/`, `itemization.md`, `counter_buying.md`, `playbook/macro.md`, `sources_index.md`.
- Most video transcripts behind the named authors, so paraphrase accuracy for named creators was spot-checked on
  two videos only.
- Whether two "Reddit user" entries in different threads are the same person (they cannot be matched).

This is a targeted audit, not a full one.

**Shareability note.** `playbook/sources.md`, `sources_fetched.md`, `counter_buying.md`, `itemization.md`,
`playbook/macro.md` and `playbook/heroes/celeste.md` contain Reddit usernames (about 120 occurrences). The handoff
says to keep player names out of the repo.

## What was done about this (2026-12-13)

Applied by the playbook-fixes job; details in `logs/2026-12-13_playbook_fixes.md`. Every finding below was re-checked
against the page, the source or the fact pages before acting. None turned out wrong; two were incomplete (noted).

- **Shareability note: fixed.** Reddit usernames replaced with "Reddit user" plus the thread tag in the 7 playbook
  files (131 occurrences, slightly more than the ~120 estimated). One remains in
  `logs/2026-12-12_playbook_sources.md`, outside this job's edit scope; git history not rewritten.
- **1a Siphon Bullets as anti-heal: fixed** (removed, with a note; `out/items.md` gives it no healing reduction).
- **1b small buys convert a bag: fixed** as a visible Reason check on both principles that used it.
- **1c stale rift numbers: fixed** on the four pages named, plus a fifth the audit missed (`mid_late_clock.md`).
  Several "differs" became "matches" under 1,260 + 222 per minute after 12:00.
- **1d solo-Walker figure: fixed** (one verdict: matches).
- **1e spawn vs arrival: fixed** (noted on the line).
- **2a-2e counts and grades: fixed.** Every "Who says it" line now gives named creators (with how many postdate the
  relevant change and how many state a rank) and Reddit commenters (with threads) separately, written by
  `data_tools/recount_sources.py`. Grades go by named creators only. Widely repeated fell from 206 to 167; 30
  principles have no named creator. The 2v1 principle (2d) is now "single source: 1 named creator + 11 Reddit".
- **2f "strong players": fixed** in `situations.md`, `coach/snapshot_prompt.md` and the label in
  `live/coach_live.py` ("what video guides and Reddit threads say").
- **3a anti-heal: fixed** (team framing, "stop once the team has enough" in the live line, one off-topic Reddit
  comment removed from its count, heading reworded).
- **3b entry 4: fixed** (live line 15 keeps "ahead or even").
- **3c entry 8: partly fixed.** The live line now says 5 of its 8 creators postdate the removal and gives the
  opposing reason; the older sources' own reasons are still only on the page.
- **3d entry 13 (Rejuvenator): fixed** by dropping it from the live section (the read cannot show it).
- **3e entry 6: fixed** ("more souls than the enemy team's average, from 10:00").
- **4a entry 3: fixed** (Reason check on the page; the live line uses only the reasons that hold).
- **4b entry 7: fixed** (Reason check on the page; dropped from the live line).
- **4c entry 8: fixed** (6 s vs 18 s capture and up to 14 rift troopers in the live line).
- **4d entry 5: fixed** (live line 9 and the index row say "no item stats" and that buying does not secure a bag).
- **4e, 4f: no change needed** (fine-but-noted).
- **5a-5c contradictions: fixed** (each pair now names the other under "Who disagrees").
- **5e stale routing: fixed** (the routing list is gone; the prompt was shortened to a brief, per the owner).
- **6 verdicts as principles: fixed** for the live section (no "everyone buys", "0-2" kept as a rule of thumb with
  its disagreement, Dispel and Slowing Hex defaults not in it); the 248-of-300 statistic removed from the
  bare-recommendations list. The item verdicts stay on their pages as labelled opinion.
- **7a, 7b holes: fixed.** The live section is now ordered by what the state read shows, buy lines first; map play
  the read cannot confirm sits in a separate block that tells the coach to state the condition as an assumption.
- **7c thresholds: fixed** as far as sources allow: the live section quotes the thresholds sources give (2k / 3k
  behind; "three or more" gun heroes; "four or more" spirit heroes) and says "sources give no threshold" for fed,
  far behind and heavy healing.
- **7d behind gets only "don't": fixed** (the behind buy split: damage / control / sustain).
- **8a anti-heal every game: fixed** in the opinion layer (the trigger now fires on 2 of the 25 test reads, against
  24 before). Not fixed: the state read still lists the enemy's Healbane under heal/lifesteal; that is in
  `live/state_read.py`, outside this job.
- **8b passive play: partly fixed.** Buy lines come first; the remaining play lines still lean safe because that is
  what the sources say.
- **8c authority by number: fixed** (no bare counts; source mix shown; no mandated "N authors" phrasing).
- **8d anchors: partly fixed** (anti-heal and Dispel defaults gone from the live section; "0-2 counters" remains as a
  labelled rule of thumb).
