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

---

## v2 additions (2026-12-12): optional-items, reddit-start-building (plus item notes from ashires-counters, one-counter-each, counter-guywita)

Opinion layer, appended; nothing above was changed. Facts were checked against `out/items.md` and
`ontology/mechanics/*.md` / `ontology/heroes/*.md` (build 6913). Counter-buying advice from the same sources
(hero-by-hero counters, hard/soft denial) is in `counter_buying.md`, v2 section. Tags are those of the shared brief;
`[optional-items: <section>]` names a part of the video, `c:<id>` a Reddit comment.

Source key: `optional-items` = HERESY, "An Eternus' Guide to Optional Items", 2026-09-11, Eternus per title,
pre-patch. `reddit-start-building` = r/DeadlockTheGame thread "How do i actually start building?", 2026-07-15,
pre-patch; one commenter states Ascendant (c:oxle8e9), others state no rank.

### Concepts (v2, new terms only)
- **Optional item box**: the block of a top build that lists situational picks (often several 3,200-soul
  Vitality items) instead of a fixed order. You take one or two from it depending on the enemy.
- **Left-to-right build**: following a published build in its listed order without changes.
- **Annotated build**: a published build whose author wrote a note on each item saying why and when to buy it.
- **Pick-one block**: a group in your own build with several alternatives, of which you buy one per game.
- **Anti-CC trio**: Dispel Magic, Counterspell and Warp Stone, treated by optional-items as one family because each
  stops crowd control in a different way (cleanse, parry, dodge).
- **Rejuv / mid pit fight**: the fight for the Rejuvenator crystal dropped by the Mid Boss, claimed by punching it.
- **Sustain item**: an item whose main job is staying healthy between fights so you need fewer trips to base
  (Fortitude, Veil Walker).
- **Effective HP**: how much raw damage it takes to kill you once resists are counted; a resist multiplies it.

### Using builds and the optional box

**Use top builds, but ask why each item is there.**
- **Claim**: New players should play strong published builds rather than invent their own, but think about every
  item: why this hero buys it, when to pick which optional, what changes at a given ability tier. Annotated builds
  answer most of this.
- **Reason**: The example given: Wraith buys Monster Rounds first because her early wave clear is weak, so the NPC
  damage bonus clears faster and she takes less tower damage; it upgrades into Cultist Sacrifice, which boosts the
  farming Wraith has to do every game.
- **Applies when**: learning a hero; not needed once you know the item interactions.
- **Checkable facts**: Monster Rounds gives +25% Weapon Damage vs NPCs and +25% Bullet Resist vs NPCs: matches
  (`out/items.md`). Monster Rounds upgrades into Cultist Sacrifice: matches (`economy_and_slots.md`). Cultist
  Sacrifice consumes an NPC for 170% bonus souls plus a buff: matches (`out/items.md`). "Wraith has poor lane clear":
  not in our pages.
- **Source**: `[reddit-start-building c:oxldfpo]` (u/TesloTorpedo, 2026-07-15, rank not stated, pre-patch).

**Counter-buying is the skill to practise, not build-making.**
- **Claim**: Even high-Eternus players mostly use existing left-to-right builds; what they adapt is counter-buys
  (Knockdown into an annoying Vindicta; Metal Skin, Disarming Hex or Return Fire into a gun hero like Haze, Wraith,
  Vyper or Venator).
- **Reason**: The commenter's reason is that counter-buying transfers across heroes while full builds are
  hero-specific. (Item reasons are not given here; see `counter_buying.md` v2 for those items.)
- **Applies when**: any rank; the claim about what Eternus players do is hearsay (one named streamer).
- **Checkable facts**: none (the item effects are checked in `counter_buying.md`).
- **Source**: `[reddit-start-building c:oxlfeqp]` (u/switzer3, 2026-07-15, rank not stated, pre-patch).
- Fits our own measurement above ("Builds are menus", `[build-adherence]`): 158 of 171 Eternus players bought almost
  only items from their build but only ~36% of what it lists.

**How to make your own build: merge several and keep pick-one blocks.**
- **Claim**: Put 3-4 existing builds that do what you want side by side; keep the items most of them share; fill the
  rest by taste; turn the contested slots into pick-one blocks (e.g. Tesla Bullets or Toxic Bullets, Counterspell or
  Dispel Magic). Another commenter adds: make a list of pivot items for situations instead of a linear order.
- **Reason**: Pick-one blocks let you adapt mid-match without scanning the whole shop. The green (Vitality) 4.8K
  spike is "non-negotiable", and even pure gun or pure spirit heroes usually gain from also hitting the other
  category's spike eventually, though the main damage spike comes first.
- **Applies when**: after you know the hero (one commenter says ~100 games on it first, `c:oxleaze`).
- **Checkable facts**: 4.8K is the big step in all three categories: matches (`economy_and_slots.md`). Tesla Bullets
  and Toxic Bullets are both Weapon items (Tesla upgrades into Capacitor; Toxic is Weapon T3): matches.
- **Source**: `[reddit-start-building c:oxmk5cy]` (u/Available-Lab4363, 2026-07-15, rank not stated, pre-patch);
  `[reddit-start-building c:oxleaze]` (u/Iulico, same thread).
- **Partly answers v1 Gap** "Are there per-hero skip-weapon / skip-spirit-4.8K rules?": this commenter's view is that
  most heroes should hit the off-category spike too, eventually. No per-hero list.

**Every good build covers the hero's weaknesses, so some "situational" items are near-core for some heroes.**
- **Claim**: Items in the optional box are situational in principle, but heroes have favourites. Top Wraiths buy
  Dispel Magic almost every game.
- **Reason**: Wraith is very weak without her teleport, so a single enemy Slowing Hex, Silence Wave or similar
  forces the Dispel. Heroes that need a movement ability to position (Wraith, Mina, Apollo, maybe Calico) are
  "practically forced" to buy Dispel when the enemy has movement disables.
- **Applies when**: you play a hero whose survival depends on a movement ability and the enemy has Slowing Hex,
  Silence Wave or similar.
- **Checkable facts**: Slowing Hex "Silences their movement-based items and abilities": matches (`out/items.md`).
  Dispel Magic purges non-ultimate negative effects: matches (`removal_and_immunity.md`). Wraith's Project Mind is a
  teleport: matches (`ontology/heroes/wraith.md`). Mina's Sanguine Retreat (untargetable flight), Apollo's leaps:
  matches as abilities; whether each counts as "movement-based" for Slowing Hex: not in our pages.
- **Source**: `[optional-items: intro, Dispel Magic]` (HERESY, 2026-09-11, Eternus per title, pre-patch).

**Rarely buy all three of the anti-CC trio in one game.**
- **Claim**: Almost every hero builds at least one of Dispel Magic, Counterspell and Warp Stone, but it is rare to
  buy all three.
- **Reason**: They overlap (each shields you from CC in a different way) and each one takes a slot from the core
  build. Which one to pick is in `counter_buying.md` v2.
- **Applies when**: always; the "at least one" part is a description of top builds.
- **Checkable facts**: all three are Vitality T3, 3,200 souls: matches (`out/items.md`).
- **Source**: `[optional-items: anti-CC trio]` (HERESY, 2026-09-11, Eternus per title, pre-patch).

### Resist items: Spirit Resilience as the default

**Spirit Resilience belongs in almost every build; Bullet Resilience rarely.**
- **Claim**: Spirit Resilience is "one of the best and least situational items in the game"; Bullet Resilience
  rarely appears in good builds. Against a fed gun carry, Metal Skin beats Bullet Resilience, and should wait until
  that carry is actually a problem.
- **Reason**: (1) Most PvP damage is spirit: data from Statlocker (summer 2026) shown in the video says that after
  minute 10 about 60% of PvP damage is spirit, rising later. (2) Almost every hero except Venator and Haze does high
  spirit damage, and it splashes over everyone in late fights, while gun damage comes in bursts from one diver (a
  Vyper, Haze or Silver on top of you). Against burst from one source, Metal Skin's full bullet immunity beats
  partial resist. (3) Even gun carries like Wraith and Warden deal close to half their damage as spirit on-hit
  effects (e.g. Mercurial Magnum), so Spirit Resilience counters a fed Wraith better than Bullet Resilience or Metal
  Skin.
- **Applies when**: default. Bullet Resilience is "viable in rare situations": a high-effective-HP hero (Warden,
  Shiv) with spare souls before an important fight such as Mid Boss who can't afford Plated Armor.
- **Checkable facts**: Spirit Resilience 30% Spirit Resist (+15 below 50% HP); Bullet Resilience 35% Bullet Resist
  (+15 below 50% HP); Metal Skin bullet immunity 5s, 24s cooldown: all match (`out/items.md`). "60% of PvP damage
  after 10 min is spirit": not in our pages. "Venator and Haze are the only low-spirit heroes": roughly matches; our
  hero labels give Haze and Venator the lowest ability-damage shares among playable heroes (17% each at mid), but
  Silver (24%, 13% transformed) is about as low, and several others are labelled "gun" (`ontology/heroes/*.md`,
  no items). "Wraith and Warden do close to half their damage as spirit": differs for Wraith without items (our
  page: gun, ability share 38%; items like Mercurial Magnum not counted), Warden is labelled spirit (67%) on our
  page.
- **Source**: `[optional-items: armor optionals]` (HERESY, 2026-09-11, Eternus per title, pre-patch).

**Resists are worth more the more HP you have; squishy heroes prefer avoidance.**
- **Claim**: On squishy heroes (Pocket, Mina, Vindicta) items that avoid damage outright (Warp Stone, Counterspell,
  Dispel Magic, maybe Ethereal Shift) are often better than resist items.
- **Reason**: A resist multiplies your HP, so the same percentage buys more effective HP on a big health pool.
- **Applies when**: low max-health heroes; the reverse for tanks.
- **Checkable facts**: Mina has the lowest max health of 45 heroes (630): matches (`ontology/heroes/mina.md`);
  Pocket 740 (16th) and Vindicta 715 (26th) are mid-pack, not squishy by base HP: differs (`pocket.md`,
  `vindicta.md`). The multiplication argument is arithmetic, not a stored fact: not in our pages.
- **Source**: `[optional-items: armor optionals]` (HERESY, 2026-09-11, Eternus per title, pre-patch).

### 6,400-soul optionals

**Unstoppable: three reasons to buy it, and usually not before ~25k souls.**
- **Claim**: Buy Unstoppable (1) so a stun can't stop your high-impact ultimate (practically core on Seven or
  Dynamo, instead of Indomitable, which is "generally ill advised" there); (2) as a frontliner without built-in CC
  immunity (e.g. Abrams) to contest the Rejuvenator; (3) to cap a carry's build so a stun or hook can't lose the game
  (e.g. on Wraith). Except on Dynamo, don't consider it before about 25k souls; other situational items come first.
- **Reason**: Games are "won and lost by punching crystals in the mid pit"; being stunned off the crystal or out of
  a channelled ult is game-losing.
- **Applies when**: channelled ult heroes; tanky heroes contesting Rejuvenator; late carry builds.
- **Checkable facts**: Unstoppable: immune to Stun, Silence, Sleep, Root, Disarm for 5.5s, 60s cooldown, can't be
  cast while Stunned or Slept: matches (`removal_and_immunity.md`). Seven's Storm Cloud (7s) and Dynamo's
  Singularity (2.75s) are channels: matches (`seven.md`, `dynamo.md`). The Rejuvenator crystal is claimed by heavy
  melee: matches (`macro.md`). Abrams' ult T3 grants 5s Unstoppable on cast, so he has some built-in immunity:
  differs slightly ("without built-in CC immunity"; `abrams.md`).
- **Source**: `[optional-items: Unstoppable]` (HERESY, 2026-09-11, Eternus per title, pre-patch).

**Ethereal Shift: the expensive, better Counterspell; save for it if you reach late game without Counterspell.**
- **Claim**: Buy Ethereal Shift for the same reasons as Counterspell; consider both together to hold the
  Rejuvenator (shift through the hard CC, then parry whoever punches after you come out).
- **Reason**: After the shift ends you keep bonus move speed and spirit resist for several seconds, so it buys five
  or more seconds of safety, against Counterspell's parry window of under a second. Its only non-cost drawback is
  the slot.
- **Applies when**: late game, surviving dives or ultimates.
- **Checkable facts**: Ethereal Shift: Invulnerable 4s, then Spirit Power 20, Spirit Resist 30%, Move Speed 3m for
  5s, 37s cooldown: matches. Counterspell parry window 0.8s, 23s cooldown: matches (`out/items.md`).
- **Source**: `[optional-items: E-Shift]` (HERESY, 2026-09-11, Eternus per title, pre-patch).

### Mobility and sustain optionals

**Warp Stone: the offensive member of the trio.**
- **Claim**: Warp Stone does each defensive job less well than Counterspell (it dodges ultimates rather than
  parrying them) or Dispel (it gives bullet resist rather than spirit resist), but the teleport also closes gaps.
  Consider it when the enemy comp doesn't pull you strongly toward Dispel or Counterspell and has enough gun damage
  to use the resist. Good on heroes that use the gap-close (Dynamo, Mo & Krill) and on heroes without strong
  movement abilities (Victor, Venator) since it gives verticality.
- **Reason**: As given above; no numbers.
- **Applies when**: see claim.
- **Checkable facts**: Warp Stone teleports straight ahead 11m and grants 30% Bullet Resist for 6s, 16s cooldown:
  matches (`out/items.md`).
- **Source**: `[optional-items: Warp Stone]` (HERESY, 2026-09-11, Eternus per title, pre-patch). Caption reads
  "Orbstone" once; mapped to Warp Stone.

**Stamina Mastery: the most offensive 3.2K optional, buy it when you can get away with it.**
- **Claim**: Stamina Mastery is pure movement. It suits heroes too squishy to make use of armor (Paige) and heroes
  that use stamina for damage (Lash, Grey Talon), and heroes that fly all game. Pocket prefers Warp Stone because he
  must reposition out of his Satchel instantly and can't afford to dash. Against many direct movement disables
  (Slowing Hex, Knockdown) take Dispel or Counterspell first.
- **Reason**: It competes for the same slot as the anti-CC trio but gives no protection.
- **Applies when**: the enemy has few movement disables.
- **Checkable facts**: Stamina Mastery: +2 Stamina, +18% Stamina Recovery, +23% Air Jump/Dash Distance, no resists:
  matches (`out/items.md`). Pocket's Enchanter's Satchel is an escape channel: matches (`pocket.md`). Paige max
  health 650 (43rd of 45): matches "squishy" (`paige.md`).
- **Source**: `[optional-items: Stamina Mastery]` (HERESY, 2026-09-11, Eternus per title, pre-patch).

**Fortitude and Veil Walker: sustain for map presence; Veil Walker was over-tuned at the time.**
- **Claim**: Both let a hero stay on the map (farm boxes, rotate to objectives) instead of walking back to heal or
  risking a solo wave. Fortitude heals more, especially on high-HP heroes; Veil Walker heals less but gives
  invisibility for ganks and rotations. Normally both are less broadly useful than the anti-CC trio or the resist
  items; at the time of the video Veil Walker was bought on most heroes because it was over-tuned (too much healing,
  move speed, and an invisibility that lasted too long and was spotted too close). After its expected nerf it still
  fits heroes with hard CC to land on the right target (Mo & Krill, Holliday).
- **Reason**: Fortitude's regen is a percent of max HP, so it scales with HP.
- **Applies when**: Veil Walker advice is tied to that patch's numbers (pre-patch).
- **Checkable facts**: Fortitude: +375 HP, regen of 2.25% max HP after 10s without damage: matches. Veil Walker: heal
  85 (+8/boon), +3.5m move speed, 8s invisibility, 15s cooldown: matches as stats (`out/items.md`). Whether it is
  still over-tuned at build 6913: not in our pages.
- **Source**: `[optional-items: Fortitude and Veil Walker]` (HERESY, 2026-09-11, Eternus per title, pre-patch).

**Knockdown is a support item; Rescue Beam is anti-hard-CC, not a heal.** See `counter_buying.md` v2 ("Knockdown",
"Rescue Beam") for the full entries. `[optional-items]`

**Item duration also stretches CC items.**
- **Claim**: When very far behind on a nuker, one Eternus player bought an ability-duration item on Lash so his CC
  items (Focus Lens, Cursed Relic) lasted longer.
- **Reason**: Duration items extend item effects too.
- **Applies when**: hard behind, playing a pick/CC role.
- **Checkable facts**: Superior Duration "Increases the duration of your abilities and items", +28%: matches
  (`out/items.md`); consistent with v1 section 1 (Rusted Barrel 5s -> 6.4s).
- **Source**: `[counter-guywita: nukers and assassins]` (GuyWitaMustache, 2026-10-23, Eternus per title,
  pre-patch).

### Where sources disagree (v2)
- **Indomitable vs Unstoppable on Seven/Dynamo**: optional-items calls Indomitable "generally ill advised" there and
  Unstoppable near-core; ashires-counters (see `counter_buying.md` v2) also says Indomitable "does not work" against
  Dynamo's ult. v1 `[counter-video: comp]` liked Indomitable against hard-to-react CC. Not a direct clash (different
  jobs), but the default differs.
- **Bullet Resilience**: optional-items says it is rarely right (Metal Skin or Spirit Resilience better); v1
  `[counter-video: comp]` lists it as the tank's "cheap Plated Armor". Same split as v1's reddit comment.
- **Metal Skin vs Wraith**: optional-items and one-counter-each say Metal Skin is the wrong answer to a fed Wraith
  (her damage is largely spirit); reddit-start-building (c:oxlfeqp) lists Metal Skin for Wraith along with Haze,
  Vyper and Venator.
- **Build-making**: most commenters in reddit-start-building say stick to top builds for a long time
  (c:oxlckqm, c:oxle8e9, c:oxmdmh2: "100 hours on one hero" first); one says start making builds as early as you
  like, the cost is just a lower rank for a while (c:oxlny9z).

### Disagrees with the game files (v2)
- "Wraith does close to half her damage as spirit": our page labels Wraith "gun" (ability share 38% at mid, no items).
  The source counts item on-hits, which our page does not, so this is a coverage difference more than a
  contradiction. (`ontology/heroes/wraith.md`)
- "Pocket and Vindicta are squishy": base max health 740 (16th of 45) and 715 (26th). Mina (630, last) fits.
  (`pocket.md`, `vindicta.md`, `mina.md`)
- "Abrams has no built-in CC immunity": Seismic Impact T3 grants 5s Unstoppable on cast. (`abrams.md`)
- (Our own pages disagree with each other: `out/items.md` lists Siphon Bullets as Vitality T4,
  `healing_and_antiheal.md` as Weapon T4. Not a source issue; flagged for the ontology.)

### Bare recommendations (v2)
- Brand-new players should play Street Brawl or bot games first to learn items before ranked. `[reddit-start-building
  c:oxlczz2, c:oxlctei, c:oxldqu6]`
- Read item descriptions while queueing; links between items and situations form over time.
  `[reddit-start-building c:oxlny9z]`
- Search the build browser for "annotated" builds (e.g. Highdocker's gun Ivy build). `[reddit-start-building
  c:oxlege6, c:oxlfpg7]`
- Re-check top builds every so often for buffed or nerfed items you missed. `[reddit-start-building c:oxqpkjo]`
- Supports should consider Rescue Beam (seen working even on Bebop). `[counter-guywita: roamers]`
- Frontliners want movement and longevity: Warp Stone, Stamina Mastery, Heroic Aura. `[counter-guywita: frontline]`

### v1 Gaps touched by v2 sources
- "Is 'buy defensive when ahead, damage when behind' right?": counter-guywita gives a different rule (ahead: soft
  denial; behind: hard denial that disables, not defensive items). See `counter_buying.md` v2.
- "Per-hero skip-4.8K rules": only the general view above (c:oxmk5cy); still open.
- Slots, Enhanced/Corrupted items, what replaces sold items: no new source answers them.
