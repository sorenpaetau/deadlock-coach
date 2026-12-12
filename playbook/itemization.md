# Itemization playbook: buying well (v1)

Openings and strategy, not rules. The rules (what each item does, costs, builds into) live in `out/items.md` and
`out/heroes/*.md`. This file is what good players *think* about buying, and why. It answers QUESTIONS 15-18.

How to read it:
- Each heuristic ends with a source tag. Labels are defined in `playbook/sources.md`. The transcripts have no
  timestamps, so video tags name the section of the video instead of a time (e.g. `[itemize-video: spikes]`).
- **Fact** lines were checked against the game files at build 6913. Everything else is **opinion** from a coach or a
  player, and is marked as such when it isn't obvious.
- `(source says X; game files at build 6913 say Y)` marks a place where a source disagrees with the current files.
- `[eternus-25]` lines are measurements from our own 25 Eternus ranked matches (300 players), not opinion. They show
  what top players *do*, which is not always what coaches *say*.

---

## 1. The shop in five facts

- **Fact.** Three item categories: Weapon (orange), Vitality (green; internal name Armor), Spirit (purple; internal
  name Tech). Four tiers in normal mode: T1 800, T2 1,600, T3 3,200, T4 6,400 souls. `[game-files@6913]`
  `[itemize-video: shop basics]` agree.
- **Fact.** Many items upgrade from a cheaper item: Rapid Rounds into Swift Striker or Burst Fire; Extended Magazine
  into Escalating Resilience or Titanic Magazine; Grit into Reactive Barrier, Spirit Shielding, Weapon Shielding or
  Guardian Ward; Reactive Barrier into Indomitable; Debuff Reducer into Unstoppable or Spellbreaker.
  `[game-files@6913]`
- **Fact.** Active items have a cooldown and must be pressed. Imbue items attach to one chosen ability (Surge of
  Power, Mystic Expansion, Compress Cooldown, Duration Extender, Quicksilver Reload, Echo Shard, ...).
  `[game-files@6913]` `[itemize-video: shop basics]`
- **Fact.** Ability duration and range bonuses also stretch item effects. Rusted Barrel lasts 5s; with Superior
  Duration (+28% ability duration) it lasts 6.4s. Ability cooldown reduction does *not* touch item cooldowns; only
  Transcendent Cooldown gives Item Cooldown Reduction (25%). `[itemize-video: shop basics]` `[game-files@6913]`
- **Fact.** Weapon damage bonuses are a percentage of *base* weapon damage, and base damage grows with every boon
  (level). Spirit Power is a flat number added to abilities through their scaling (e.g. +10 Spirit Power on a
  0.9x ability = +9 damage). `[itemize-video: scaling]` (Haze's file shows +0.143 bullet damage and +0.5 Spirit Power
  per boon, consistent with this.) `[game-files@6913]`

## 2. Economy: small before big

- **Build small to big. Don't rush tier 4s.** Per soul, T1-T2 items are the most stat-efficient in the shop; the only
  reason builds don't stop at T2 is the slot limit. Saving 6,400 souls for one item (the example is Ricochet) leaves
  you weak for the whole time you save, and at the end you are only about as strong as someone who bought several
  small items with the same souls. *Opinion, strongly held.* `[itemize-video: economy]`
- **Builds that rush several T4s with empty slots are a misplay**, not a style. (He cites a streamer known for buying
  four T4s and leaving slots empty.) `[itemize-video: economy]`
- **Even in a comeback meta, lane is small items.** They give lane presence and more frequent mini-spikes.
  `[itemize-video: economy]`
- **Prefer items that are components of what you'll want later.** Upgradable items let you "min-max" souls: buy the
  1,600 component while saving for the 3,200 item and you are weak for less time, and the component's souls aren't
  wasted. `[itemize-video: shop basics]`
- **Cheap-now vs save (QUESTION 17), the rule of thumb the sources give:**
  - Early game: buy now. A T1 or T2 a minute before your lane opponent is a real advantage, and flat-stat items are at
    their best while health pools are small. `[itemize-video: spikes]` `[itemize-video: scaling]`
  - If the cheap item is a component of your next big item, buying it now costs nothing later.
    `[itemize-video: shop basics]`
  - A cheap *flat-value* item bought late (Headshot Booster, Stalker, Mystic Burst, Grit after ~14-20 min) is bad
    value unless you are about to upgrade it. Save instead. `[itemize-video: scaling]`
  - Don't sit on souls for a T4 in lane. `[itemize-video: economy]`
- **What Eternus players actually do** `[eternus-25]` (median over 300 players):
  - First T1 at ~1 min, first T2 at ~4.8 min, first T3 at ~11.3 min, first T4 at ~22.4 min (222 of 300 players
    bought a T4 at all).
  - Net worth at time of purchase: ~1.8k at 5 min, ~6.9k at 10, ~11.7k at 15, ~16.1k at 20, ~21.8k at 25,
    ~29.2k at 30 min. Use this as the "on schedule" baseline for an Eternus lobby.

## 3. Investment spikes: the 4.8K rule

- **Fact.** Every category pays a bonus for souls spent in it. Bonus by souls spent (game files at build 6913; the
  file stores numbers without units; the video reads the weapon line as % weapon damage):

  | Souls spent | 800 | 1.6k | 2.4k | 3.2k | **4.8k** | 6.4k | 8k | 11.2k | 16k | 22.4k | 28.8k |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | Weapon   | 9 | 12 | 15 | 18 | **46** | 54 | 62 | 74 | 86 | 100 | 115 |
  | Vitality | 9 | 12 | 15 | 20 | **38** | 42 | 46 | 50 | 54 | 60 | 66 |
  | Spirit   | 7 | 11 | 15 | 19 | **38** | 45 | 52 | 59 | 66 | 75 | 100 |

  `[game-files@6913]`. The video's numbers match exactly: weapon +28 for the last 1,600 souls, vitality 20 -> 38.
  `[itemize-video: spikes]`
- **The 4.8K step is the biggest single jump in every category**, which is why many builds rush their first 4.8K in
  one or more categories. Hitting 4.8K in a category is always a power spike. (Fact for the size of the step; the
  "always rush it" part is opinion.) `[itemize-video: spikes]`
- **Your first, second and (less so) third 4.8K spikes are among your biggest early-game power spikes.**
  `[itemize-video: spikes]`
- **Not every hero buys every spike.** Many skip either the weapon or the spirit 4.8K. `[itemize-video: spikes]`
- **Every hero should have the 4.8K vitality spike, at the latest around 18 minutes.** Ivy is the one exception he
  names (her base kit is strong enough). Heroes that go for both weapon and spirit spikes will be later to vitality;
  rushing vitality first is rarer. `[itemize-video: spikes]`
  - Checked against top play `[eternus-25]`: 298 of 300 players reached 4.8K of owned Vitality items; median at
    ~14.5 min; 248 of 300 (83%) by 18 min. Weapon 4.8K: 247 of 300, median ~11.3 min. Spirit 4.8K: 272 of 300,
    median ~13.0 min. (Proxy: total cost of owned items per category, so it ignores sold items.)
- **When planning a buy, count how far you are from the next 4.8K step.** A 1,600 item that completes 4.8K in a
  category buys the item *and* the spike. Example from the video: on a Haze build, Surge of Power is both the 4.8K
  spirit spike and the first T3, so it is a big spike. `[itemize-video: spikes]` (Source also says the build gets
  spirit early "because Haze has ammo scaling with spirit power"; Haze's file at build 6913 shows no ammo stat that
  scales with Spirit Power. Possibly a mis-captioned hero name or an old patch. Unverified.)

## 4. Power spikes and when to fight

- **Spikes are simple: you spike when you finish a big purchase.** In lane that is your first T2 (or even T1 if you
  got it before your opponent thanks to denies); then your first T3; then, mid to late-mid game, your first T4.
  Those are the moments to look for a fight. `[itemize-video: spikes]`
- **Diminishing returns on big items.** The first T4 is a huge spike; the fourth T4 adds much less to your build,
  because you're already strong. Same for a second T3 after you already have the 4.8K spike. `[itemize-video: spikes]`
- **Some heroes have one defining item.** Victor's biggest spike is Escalating Exposure (also his first T4): it turns
  him into a hero that can brawl and kill. Infuser, his second T4, is another big one. Seven builds treat
  Escalating Exposure as *the* key spike to rush. `[itemize-video: spikes]` `[counter-video: timing]`
- **Don't delay a major spike by more than one situational item.** See `counter_buying.md`, "Timing".
  `[counter-video: timing]`

## 5. Slot pressure

- **Fact (partly unverified).** The video says you start with 9 slots and gain 1 per enemy Walker killed, up to 12.
  `[itemize-video: economy]` (Slot counts are not in `out/items.md`, so this is unverified at build 6913. Another
  source noted in AGENTS.md (a SteamDB guide) says 12 base plus 4 flex. The sources disagree; treat as open.)
- **After 22 minutes, never have more than 3 empty slots**, unless you are stomping and got your flex slots early.
  *Opinion.* `[itemize-video: economy]`
  - `[eternus-25]`: players buying something between 21.5 and 23 min owned a median of 9 shop items before that buy
    (range 7-12), so top players are roughly in line with this.
- **The slot limit is the whole reason big items exist.** Without it, everyone would buy only over-statted T2s.
  So the value of a big item rises as you approach slot-lock. `[itemize-video: economy]`
- **Builds are menus, not scripts.** Of 171 Eternus players with a fetchable build, 158 bought almost only items from
  their build (median 100% of buys), roughly in order (order score ~0.91), but bought only ~36% of what the build
  lists. The choice of *which* options to take is the decision that matters. `[build-adherence]`
  - The most common off-build buys were cheap lane items: Restorative Shot (10), Enchanter's Emblem (7), Battle Vest,
    Rapid Rounds, Bullet Resist Shredder (6 each), Warp Stone, Swift Striker, Monster Rounds, Extra Spirit (5 each).
    `[build-adherence]`

## 6. Scaling: what falls off and what grows

- **Flat-value items are lane items.** Items that add a fixed number (Headshot Booster's 45 bonus damage per headshot
  on a 9s cooldown; Stalker's 17 DPS; Mystic Burst's 40 bonus damage; Grit's 200 barrier) are great when your gun
  does ~70 DPS and you have 800 HP, and nearly worthless when you do 200 DPS and have 2,000 HP. Don't buy them in the
  mid or late game unless you're about to upgrade them. `[itemize-video: scaling]`
  - (Source says "45% extra damage per headshot" in one place and "45 extra" in another; game files at build 6913
    say Headshot Booster gives a flat 45 Head Shot Bonus Damage, 9s cooldown.)
  - (Source says Stalker gives "17% damage per second"; game files at build 6913 say a flat Damage Per Second 17.)
  - (Source implies Grit adds ~20% HP to an 800-HP hero; game files at build 6913 say Barrier 200, which is 25% of
    800 and 10% of 2,000. The point stands.)
- **Percentage weapon damage is not flat.** It multiplies base weapon damage, which grows with boons, so weapon items
  keep scaling. This is why the video says gun items fundamentally out-scale spirit items over a long game.
  *The out-scaling claim is opinion; the mechanism is fact.* `[itemize-video: scaling]`
- **Raw Spirit Power is not "flat damage" in this sense.** It boosts every ability and every spirit-scaling item you
  own or will buy, so it stays useful. `[itemize-video: scaling]`
- **Buying Stalker at ~14 min is a common mistake.** Its flat DPS is no longer worth much by then; the bullet shred
  and move speed are still decent, so it's not a dead item, just an inefficient one. `[itemize-video: scaling]`
- **%-health items get better late.** Tankbuster looks huge on an end-of-game scoreboard, which tempts people to rush
  it. Early, when enemies average ~1,400 HP, its 7.5% is only ~105 damage; once they have a few thousand HP it's
  200+. It also ignores Spirit Resist, so it gains value as enemies stack resist. `[itemize-video: scaling]`
  (Source calls it "percent max health"; game files at build 6913 say "Current Health Damage 7.5%", so it is a % of
  *current* health and gets weaker as the target loses HP.)
- **Boon-scaling items keep growing with your level.** Spirit Shielding's barrier is 300 + 5 per boon (350 at 10
  boons). Reactive Barrier scales with Spirit Power (+1.8x). Venator's Gutshot scales 0.7x/0.8x with weapon damage
  bonus. The tooltip icon tells you which: hero icon = per boon, orange = weapon, purple = spirit.
  `[itemize-video: scaling]` `[game-files@6913]` (The video says the boon cap is 35; not in our files, unverified.)

## 7. What gets sold late (QUESTION 18)

- **Sell priority goes to flat, non-scaling items first:** Headshot Booster, Stalker, Mystic Burst, and similar. When
  you're slot-locked, these are the first out. `[itemize-video: scaling]`
- **Flat weapon-damage % items are *not* in that group**, because base weapon damage keeps scaling.
  `[itemize-video: scaling]`
- **What Eternus players actually sold** `[eternus-25]` (215 sells inferred across 300 players; an item counts as sold
  if it left the inventory without being upgraded; median minute of the sale):

  | Item | Sells | Median minute |
  |---|---|---|
  | Restorative Shot | 49 | 23 |
  | Extra Regen | 17 | 20 |
  | Monster Rounds | 12 | 23 |
  | Close Quarters | 10 | 27 |
  | Extra Spirit | 10 | 13 |
  | Melee Lifesteal | 9 | 21 |
  | Headshot Booster | 7 | 14 |
  | Mystic Burst, Extra Charge | 6 each | 22, 30 |

  Pattern: T1 lane sustain and farm items (Restorative Shot, Extra Regen, Monster Rounds, Melee Lifesteal) go first,
  around 20-23 minutes, roughly when the 22-minute slot rule starts to bite. Headshot Booster goes early (~14 min),
  matching the video. *The data says what was sold, not why.*
- **What replaces them:** the sources don't say directly. The implied answer is "the next big item in your build",
  since you sell to make room. See Gaps.

## 8. Actives

- **Don't cut actives from your build because you forget to press them.** Actives are strong in general and some
  change how a hero plays (example: Vyper with Split Shot). If you struggle with actives, practise them; it's a core
  skill. `[itemize-video: shop basics]`

## 9. Situational items, in one paragraph

- **Budget: about two counter or situational items, never more than three** (supports excepted: their build is
  mostly counters). `[itemize-video: counters]` The counter video says *at least one* situational item for everyone.
  `[counter-video: comp]` These agree on the floor (1) and the ceiling (3).
- **Never make your first T3 or first T4 a counter item** (supports excepted): those are your biggest spikes and
  they should be core. Cheap T2 counters with kill potential (Slowing Hex) are fine to buy early.
  `[itemize-video: counters]`
- Details, by problem, are in `counter_buying.md`.

## Where the sources disagree

- **Slot count:** 9 base +1 per Walker up to 12 `[itemize-video: economy]` vs 12 base + 4 flex (SteamDB guide cited in
  AGENTS.md). Unresolved.
- **How many situational items:** "about two, never more than three" `[itemize-video: counters]` vs "at least one,
  in addition to your regular build" `[counter-video: comp]`. Compatible, but they set different defaults: the
  itemize video treats 2 as normal; the counter video treats 1 as the floor.

## Gaps (questions for the next sources)

- What replaces sold lane items, and is there a standard "sell X for Y" swap at 20-25 min?
- Is "buy defensive when ahead, damage when behind" (a Reddit claim, see candidates in `sources.md`) what top players
  do? Our match data could test it.
- How do Enhanced and Corrupted (Broker) items fit into slot and economy decisions? None of the sources mention them.
- Are there per-hero "skip weapon 4.8K" or "skip spirit 4.8K" rules? The video says some heroes skip one but doesn't
  say which.
- Net worth by minute is from 25 matches only; does it hold at Ascendant, and how far behind is "too far" before you
  change the plan?
- How do slot unlocks (Walkers) change what to buy? (QUESTION 3, 21.)
- The video promised a part two on shred, amp and advanced topics; it isn't in our sources yet.
