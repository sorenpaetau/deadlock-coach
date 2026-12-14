# Postmortem v1: what did the player know that the coach didn't? (2026-12-12)

_Moved from `eval/` on 2026-12-14. The experiment files it names (`eval/cases/`, `eval/answers/`, `answers.json`,
`labels.json`, `make_cases.py`, `score.py`, `postmortem_v1_facts.*`) were deleted then and are in git history. Build
titles replaced by letters._

Question: for each of the 12 eval cases, what information did the Eternus player have at the moment of the purchase
that the coach (`eval/cases/case_NN.md`) did not, and where does it live? Facts per case come from
`eval/postmortem_v1_facts.py` → `eval/postmortem_v1_facts.txt` (raw dump, all numbers below are from it).

Data used: the 12 matches re-fetched with death details, damage matrix, objectives and mid-boss
(`data/eval_matches/eval_12_matches.json`; `data/sample_matches.json` has **none** of these blocks), 8 player builds
(`data/eval_matches/builds/`), `item-popularity.json` from deadlock-data. Activity log: `logs/2026-12-12_postmortem.md`.

**Result: 6 clear, 5 plausible, 1 unexplained.** The single biggest missing input is the player's build: where it was
fetchable (8 cases), the real purchase was in it 7 of 8 times and was the *next unbought item in list order* in 5.
The coach's first pick was in the build 3 of 8 times (15 of its 24 picks overall).

## Summary table

| Kind of information | Decisive | Contributed | Where it lives | Present for all 12? |
|---|---|---|---|---|
| Player's build menu (items, section, order, author annotations) | 6 (03, 05, 06, 07, 08, 09) | 1 (10); 01 shows a player ignoring it | `players[].hero_build_id` → `/v1/builds/{hero}/{build}` | **No: 8/12.** 02 and 12 use Valve default builds (ids 41, 72 → 404); 04 and 11 have no build id |
| Exact unspent souls (affordability) | 0 | 6 (04, 05, 06, 08, 09, 11) | Not in the record. Estimated: net worth interpolated between `stats[]` snapshots minus souls spent from `items[]` | Derivable for 12/12, roughly ±500 (snapshots every 180-300 s; 50% sell refund assumed) |
| Investment threshold (4.8K in a category) | 2 (11, 12: vitality 4.8K) | 1 (06: weapon 4.8K) | Item costs + slot from `item-data.json` over `items[]` | Yes |
| Held / just-bought component (upgrade completion) | 1 (08) | 2 (02, 04) | `items[]` with `sold_time_s` | Yes (coach saw inventory, but not that the component was bought 66 s earlier) |
| Hero-specific core items | 1 (02) | 1 (04) | `deadlock-data/.../item-popularity.json` (per-hero pick %, early/mid/late, snapshot 2026-11-23); also the build | Yes, 12/12 heroes |
| Enemy item purchases with timing | 0 | 2 (10, 12) | `items[]` of enemy players (coach saw inventories, not *when* bought) | Yes |
| Enemy damage type / CC mix | 0 | 2 (10, 12) | `damage_matrix` (re-fetch only). **Whole-match totals, no timestamps**, so it leaks the future and can't show the pre-purchase window | 12/12 after re-fetch; 0/12 in `sample_matches.json` |
| Recent deaths and killers | 0 | 3 (04, 06, 12): mostly *timing* (shop while dead / on respawn) | `death_details` (re-fetch only): killer slot, positions, time-to-kill. No ability or damage type | 12/12 after re-fetch; 0/12 in sample |
| Slot / flex state | 0 | 2 (04 last free slot; 10 room for a new item) | Enemy Walkers (`objectives[]` Tier2) + rule in `ontology/mechanics/economy_and_slots.md` | 12/12 after re-fetch; 0/12 in sample |
| Game phase (enemy Patron falling) | 0 | 1 (08) | `objectives[]` Titan / Core times | 12/12 after re-fetch |
| Label noise (buy undone within seconds) | 1 (03) | 0 | `items[].sold_time_s` | Yes |
| Other (habit, voice comms, Valve default build contents) | — | 01 | Not in the record | — |

Counts per case can sum to more than 12; "decisive" means the case's explanation fails without it.

Two bookkeeping findings for the eval itself:
- **case_03's label was sold back 2 s later** (Bullet Resist Shredder bought 8:21, sold 8:23, no upgrade). Filter
  buys sold within ~10 s from future case sets.
- **"upgrade_of_held_item" is wrong for 01 and 04**: the component was bought 0-1 s before the upgrade, so the player
  bought the T3 outright. Same for Silver's Mystic Burst → Tankbuster in 07.

## Cases

### case_01 Bebop, Fortitude at 9:47 (won) — **unexplained**
- Build A (title not kept) (updated 11-28, before the match): Fortitude **not in build**. Next two: Slowing
  Bullets not in build, Sprint Boots yes (component of Enduring Speed, "Mid Game Core"). Coach picks: Titanic Magazine
  no, Battle Vest yes ("Early Game Core"), Healbane no. This player bought only 6 of 13 items from the build.
- Bought Extra Health at 9:46 and upgraded at 9:47, i.e. Fortitude from scratch (3,200), not an upgrade of a held item.
- Last 5 min: no kills, 1 death at 5:52 (Venator, ttk 12 s). 3:00→9:00 snapshots: 0/1/4, +2,213 damage taken,
  NW +5.4k. NW ~8.0k at the buy, est. unspent ~4.0k.
- Whole-match incoming hero damage ~72% ability (Paige 4.2k, Mo & Krill 2.5k, Billy 2.8k).
- Enemies: Holliday Bullet Resist Shredder + Rapid Recharge at 9:41, Billy Cultist Sacrifice at 9:23. Team +6.1k NW
  (was +2.4k 5 min earlier).
- Vitality 0 → 3.2K, no 4.8K threshold. 2 items held, no flex slots, no slot pressure.
- Explanation: nothing in the record singles out Fortitude; the player was off his own build. Habit or something seen
  in lane. Item-popularity has Fortitude only at 11% mid-game for Bebop.

### case_02 Celeste, Greater Expansion at 16:38 (won) — **plausible**
- No build: id 41 is a Valve default build (API 404). Next two: Tankbuster (20:27), Dispel Magic (21:28).
- In-place upgrade of Mystic Expansion (held since 4:15). Sold Extra Regen 1 s earlier (+400 souls, est.).
- Last 5 min: 1 death at 12:01 (Yamato), 1 kill (Infernus 13:34), NW +3.6k from 12:00 to 15:00 (1,200/min).
  Est. unspent ~1.6k before the buy plus the sale; price 2,400. Tight, so the Extra Regen sale probably paid for it.
- Enemies: Apollo Dispel Magic + Healbane, Yamato Lifestrike + Healbane at 16:36. Team +13.2k NW, up from +1.0k.
- Spirit 9.6K → 12K (crosses 11.2K). 9 items, 1 flex → 10 slots, so the in-place upgrade cost no slot.
- The coach's first pick (Tankbuster) costs the same here (Mystic Burst held) and was bought 4 min later.
- Explanation: a hero-core upgrade done before another core upgrade. Celeste's item-popularity has Greater Expansion
  #3 in mid game (37% pick) vs Tankbuster #13 (15%). The order between two equal-cost upgrades is the open question.

### case_03 Drifter, Bullet Resist Shredder at 8:21 (won) — **clear** (label is noise)
- Build B (title not kept) (updated 11-29): BRS listed in the left-to-right core with the annotation **"this or slowing
  hex"**. Next two: Spirit Snatch (core, next in list), Slowing Hex (listed, "buy if needed"). Coach: Titanic Magazine
  no, Enchanter's Emblem yes (3rd section), Spirit Snatch yes. 11 of 12 buys in build.
- **BRS sold 2 s later (8:23)**; Slowing Hex bought at 9:14 instead. Same minute: Spirit Strike 8:20 → Spirit Snatch
  8:46.
- Last 5 min: 3 kills (McGinnis 5:19, Yamato 7:53, McGinnis 8:04), 0 deaths, NW +4.4k between 6:00 and 9:00.
  Est. unspent ~3.0k.
- Enemies: Lash BRS 7:03, Infernus Titanic Magazine 8:09. Team +6.0k.
- Spirit 800 → 2.4K. 4 items, no flex.
- Explanation: the player picked one branch of an explicit "A or B" build choice, undid it in 2 s and took B. The real
  decision was the build's spirit line (Spirit Strike → Spirit Snatch, then Slowing Hex).

### case_04 Holliday, Superior Duration at 26:56 (lost) — **plausible**
- No build id on this player. Next: Superior Cooldown (27:13, upgrade of Compress Cooldown). Coach had Superior
  Duration as pick 3.
- Bought Duration Extender and Superior Duration in the same second: a fresh 3,200 purchase, not an upgrade.
- Last 5 min: 2 deaths (Seven 22:05; Celeste 25:43, dead 56 s → respawned ~26:39, **bought 17 s after respawn**),
  0 kills, +8.4k damage taken 20:00→25:00. NW ~25.9k; est. unspent ~5.1k; spent 4.8k in 17 s (SD 3.2k + SC 1.6k).
- Whole-match incoming: McGinnis 6.9k (turret), Drifter 11.8k, Celeste 3.9k; ~60% ability. Celeste killed 5 allies
  in the window.
- Enemies: Celeste Greater Expansion 25:31, Drifter Metal Skin 26:19, Vindicta Titanic Magazine 26:34. Team −27.3k
  (was −14.4k). Holliday is last in NW of all 12.
- Slots: 2 enemy Walkers down → 11 slots; 10 items before → **SD took the last free slot**; SC then upgraded in place.
- Explanation: banked souls spent at the fountain on her duration/cooldown line, using the last slot for the one item
  that needed it. Item-popularity has both in Holliday's late top 11. Why not defense while 27k behind: not visible.

### case_05 Haze, Recharging Rush at 20:15 (won) — **clear**
- Build C (title not kept) (updated 11-25): Mid Game = Surge of Power, BRS, Burst Fire, **Recharging Rush**, Lucky Shot,
  Silencer. The player bought exactly that sequence; next two (Lucky Shot, Silencer) are the next two in the list.
  16 of 16 buys in build. Coach: Slowing Hex yes ("BRS Alternative"), Silence Wave no, Spirit Resilience yes.
- Shopping spree: BRS 20:11, Burst Fire 20:12, Recharging Rush 20:15. At the 20:00 snapshot, NW 19,429 minus spent
  12,800 = **~6.6k unspent**; the three items cost 6.4k.
- Last 5 min: 1 death (Seven 16:18), 0 kills, 0/1/2, +5.1k damage taken, NW +5.9k (1,189/min, 1,007 from boss).
- Enemies: Seven Unstoppable 18:52 and Rapid Recharge 20:13 (Seven 29.5k, top NW). Team +5.7k (was −4.4k).
- Weapon 8K → 9.6K, no threshold. 1 flex slot; 8 items before, 11 after the spree.
- Explanation: the player was walking the build's mid-game list with a full wallet. Build order + unspent souls.

### case_06 Abrams, Stalker at 9:05 (lost) — **clear**
- Build D (title not kept) (updated 11-24): Early Game = R. Shot, Close Quarters, Melee Lifesteal, Battle Vest, Melee Charge,
  **Stalker** (annotation: "skip stalker if u can rush hunter's aura instead"), Hunter's Aura, Warp Stone. Next two:
  BRS (Core), Battle Vest (Early). Coach: Battle Vest yes, Point Blank no, Healbane no. 10 of 11 buys in build.
- **Died at 9:03 (Lash, ttk 9.9 s) and bought 2 s later**, while dead.
- Est. unspent ~1.8k: enough for Stalker (1.6k), not for Hunter's Aura (3.2k). So the annotation's condition fails.
- Weapon 3.2K → **4.8K** (bonus 18 → 46).
- Last 5 min: 2 kills (Warden 4:39, Bebop 8:44), NW +4.8k (3:00→9:00).
- Enemies: Lash Headhunter 8:34, Paige Healbane + Weapon Shielding 8:42. Team −8.6k (was −2.5k). Pocket 11.4k top.
- Explanation: next item in the build list, chosen by the author's own if-then note plus exact souls, and it completes
  the weapon 4.8K spike.

### case_07 Silver, Greater Expansion at 19:19 (won) — **clear**
- Build E (title not kept) (updated 12-06): Mid Game = Warp Stone, Mystic Expansion, **Greater Expansion**, Berserker,
  Tankbuster, Weighted Shots. Player: Warp Stone 17:00 → GE 19:19 → Mystic Burst/Tankbuster 20:53-55 → Weighted
  Shots 23:13. Next two in build (Mystic Burst as Tankbuster's component). 16 of 16 buys in build.
  Coach: Point Blank no, Weighted Shots yes, Unstoppable yes ("Lategame green optionals").
- Last 5 min: 1 death (Lady Geist 15:16), 2 kills (Seven 17:56, Holliday 18:25). NW +6.6k 15:00→20:00.
  Est. unspent ~4.5k.
- Whole-match: Lady Geist 12.1k ability-heavy damage on him; Venator 9.0k stun.
- Enemies: Lady Geist bought Tankbuster, Mystic Vulnerability, Healbane, Spirit Lifesteal at 14:51; Holliday Arctic
  Blast 18:04. Team +15.8k.
- First spirit item: spirit 0 → 3.2K. 9 items, 1 flex → the 10th slot.
- Explanation: next item in the build's mid-game list, bought in order. Silver's popularity list does not even contain
  GE, so popularity alone would have missed it.

### case_08 Billy, Rapid Recharge at 22:44 (won) — **clear**
- Build F (title not kept) (updated 11-15): Rapid Recharge in Mid Game (Healbane, **Rapid Recharge**,
  Spirit Resilience, ...). No later purchases. Coach: Point Blank no, Rapid Recharge yes (pick 2), Cultist Sacrifice yes.
- **Bought Extra Charge at 21:38 and upgraded it 66 s later.** Est. unspent ~2.4k = the 2,400 upgrade price.
- Game state: enemy Titan fell at 22:24, Core at 24:24 (match end). Team +51.1k NW; all 3 enemy Walkers down.
- Last 5 min: 1 death (Shiv 17:54), 0 kills; 0/1/6 from 20:00 to 24:25.
- Spirit 5.6K → 8K. 10 items, 12 slots.
- Explanation: finishing a component bought a minute earlier, from the build, with exactly the souls in hand, during
  the final push. The coach saw Extra Charge in inventory but not that it was a fresh, deliberate stepping stone.

### case_09 Mo & Krill, Cold Front at 16:22 (lost) — **clear**
- Build G (title not kept) (v202, updated 11-29): Early Stuff = Mystic Burst, Monster Rounds, Quicksilver Reload, Sprint
  Boots, Torment Pulse, Enduring Speed, Healbane, Enchanter's Emblem, **Cold Front**, Warp Stone. The player bought
  this list item for item (plus Slowing Hex from "Situational"). Next two: Warp Stone (next in list), Phantom Strike
  ("Vit Items"). 14 of 14 in build. Coach: Spirit Resilience, Tankbuster, Spirit Sap: all in optional sections.
- Est. unspent ~1.6k = a T2 exactly.
- Last 5 min: 3 kills (Shiv 13:07, Celeste 14:24, Shiv 16:01), 0 deaths. NW +7.0k (9:00→15:00).
- Enemies: Celeste Healbane + Opening Rounds 16:04, Mina Dispel Magic 15:26, Lady Geist Tankbuster 13:51.
  Team +2.6k (was +4.9k).
- Spirit 7.2K → 8.8K. 8 items, no flex.
- Explanation: next line of a scripted build, at the price the wallet allowed.

### case_10 Venator, Dispel Magic at 22:26 (lost) — **plausible**
- Build H (title not kept) (updated 11-03): Dispel Magic in "OPTIONAL ITEMS" (one of 28). Next: Debuff Reducer (optional;
  component of Spellbreaker/Unstoppable in the T4 list). Coach: Point Blank no, Crippling Headshot yes, Juggernaut yes.
  15 of 15 buys in build. The build says *what kind*, not *which*.
- Last 5 min: 0 deaths (last at 15:12 to Warden; next at 23:15), 1 kill (Silver 20:56). +6.8k damage taken 15:00→20:00.
- Enemy buys 17:26-22:26: The Doorman Slowing Hex + Greater Expansion, Drifter Arctic Blast + Spirit Snatch, Warden
  Toxic Bullets + Spirit Lifesteal, Rem Divine Barrier, Lash Siphon Bullets + Sharpshooter.
- Whole-match incoming: 55% bullet; CC from Warden (5.5 s stun, 39 s slow), Doorman (root/stun/slow), Silver (30 s slow).
- Team −15.4k (was −12.1k). 3 enemy Walkers down → 12 slots; 10 items → room for a new item. Vitality 8K → 11.2K.
- Explanation: a defensive cleanse against a stack of new enemy debuffs (Slowing Hex, Arctic Blast, Toxic Bullets) and
  heavy CC; the follow-up Debuff Reducer supports it. Not provable from timed data: the damage matrix has no time axis.

### case_11 McGinnis, Enchanter's Emblem at 26:37 (lost) — **plausible**
- No build id. Healbane bought the same second. Next: Escalating Exposure (28:40, upgrade of Mystic Vulnerability),
  Duration Extender. Coach: Weapon Shielding, Metal Skin, Escalating Exposure (bought next).
- **Vitality 3.2K → 4.8K**: the 4.8K vitality spike, 8 minutes later than the "by ~18 min" rule. The coach saw the
  same gap but picked Weapon Shielding (also a 1.6k vitality item).
- Est. unspent ~3.5k; spent 3.2k on Healbane + Emblem; then saved for Escalating Exposure.
- Last 5 min: 1 death (Yamato 24:42, dead 53 s → respawn ~25:35), 0 kills, 0/1/5; 1/8/8 at 25:00.
- Enemies: Shiv Tankbuster 25:06, Sinclair Greater Expansion + Compress Cooldown 25:23, Warden Spirit Resilience
  26:33. Team −27.4k. Whole-match: Shiv 10.8k on her, ~66% ability.
- Slots: 2 Walkers → 11; 9 items before, 11 after the two buys.
- Explanation: hitting the vitality 4.8K with the cheapest item that also gives spirit, while saving for Escalating
  Exposure. Emblem over Weapon Shielding: popularity has Emblem #9 mid for McGinnis; Weapon Shielding isn't listed.

### case_12 Grey Talon, Dispel Magic at 17:19 (lost) — **plausible**
- No build: id 72 is a Valve default (404). Next: Boundless Spirit, Tankbuster. Coach: Spirit Resilience,
  Tankbuster, Superior Cooldown.
- **Vitality 2.4K → 5.6K at 17:19**: the 4.8K vitality spike right at the "~18 min" rule. The coach's Spirit
  Resilience would have done the same; the open question is which vitality T3.
- Last 5 min: 1 death (Mina 13:36; Mina also at 11:27), 0 kills, 0/1/4 from 12:00 to 15:00; dealt only +302
  damage in that span.
- Enemies: Infernus bought Escalating Exposure **19 s before** (17:00), plus Toxic Bullets/Superior Duration 14:14;
  Shiv Decay 15:50; Mina Tankbuster 14:35, Boundless Spirit 16:32. Mina 21.5k top NW, Infernus 19.9k second.
  Team swung from +0.5k to −2.6k.
- Whole-match incoming: Mina 7.1k (ability), Viscous 6.5k (gun), Infernus 3.7k; ~49% ability, 47% bullet.
- Slots: 1 Walker → 10; 7 items, no pressure. Est. unspent ~3.5k for a 3.2k item.
- Explanation: time for the vitality spike, and the two fed enemies stack debuffs (Infernus EE/Toxic Bullets, Mina),
  so the cleanse beats flat spirit resist. Plausible, not shown.

## Not recoverable from match data

- **The contents of Valve default builds** (cases 02, 12) and which build, if any, players 04 and 11 had open. The
  API returns 404 for low build ids.
- **Build version at match time.** We get the current version. All 8 fetched builds were last updated before their
  match (11-03 to 12-06), so they are probably what was used, but that isn't guaranteed.
- **Unspent souls at the exact second.** Net worth is sampled every 180-300 s; the sell refund rate is assumed.
- **What was killing the player in the 5 minutes before.** `damage_matrix` is whole-match; `death_details` gives
  killer and time-to-kill but no ability or damage type. Per-window incoming damage by type does not exist in the
  record (Overwolf's `incoming_damage` only fires while the in-game damage panel is open).
- **What the player saw:** enemy positions, cooldowns, who was missing, which enemy hero was in his lane right now.
- **Team communication** ("I'll buy Dispel", "they have Curse") and role splits (who on the team covers anti-heal).
- **Intent and habit:** case 01's player ignored most of his own build; nothing in the record says why.
- **Why an item was sold** (making room vs. replacing), and whether a buy was a misclick (case 03 is only detectable
  because it was undone).

(Recoverable but not examined here: `assigned_lane` per player, which gives the lane opponent for the early cases
01, 03, 06.)
