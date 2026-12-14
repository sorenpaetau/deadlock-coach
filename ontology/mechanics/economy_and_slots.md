# Economy, investment bonuses, slots and upgrade paths

Game build 6913. Tags: `[file]` = json field; `[text]` = localization string or dated patch note;
`[inferred]` = my reading; `[wiki: Page]` = stated on that Deadlock Wiki page (CC BY-NC-SA 4.0, paraphrased;
read 2026-12-12, see [wiki_lookups.md](wiki_lookups.md)).

## Tiers and costs `[file]`

From `item-data.json` `Tier` / `Cost`, and the shop-item counts in `out/items.md`:

| tier | cost (souls) | Weapon | Vitality | Spirit | total |
|---|---|---|---|---|---|
| 1 | 800 | 7 | 8 | 8 | 23 |
| 2 | 1,600 | 16 | 15 | 12 | 43 |
| 3 | 3,200 | 19 | 14 | 13 | 46 |
| 4 | 6,400 | 11 | 17 | 16 | 44 |
| 5 | 9,999 (Street Brawl legendaries, excluded) | | | | 17 |

Notes:
- Internal slot names: `Armor` = Vitality, `Tech` = Spirit.
- Activation types across all upgrade entries: Passive 124, InstantCast 30, Press 19, InstantCastToggle 1.
- Sell price ratio: `citadel_item_sell_price_ratio 0.5` `[file]`. You get back half of the cost; the full
  price if you sell before leaving the shop area `[wiki: Items]`. No convar for that window was found.
- Corrupted items (the Broker's offer) carry stat variance of ±15% `[file]` (convar).
- An upgrade consumes its component, and you pay the difference `[record]`. Checked 2026-12-14 with
  `python -X utf8 -I calc/record_check.py --all --upgrades` on the three local match records: at every stats
  sample (324 player-samples, 242 with an upgrade bought over an owned component), the souls paid for items so
  far under "pays the difference" never exceed the net worth (smallest margin 85 souls); under "pays the list
  price" 59 samples would have spent more than was earned (by up to 3,486). Sales counted as half back, all back
  when sold within 15 s (stand-in for the shop-area undo above). Not stated in the game files.

## Investment bonuses (souls spent per category) `[file]`

From `json/item-investment-data.json`. "Spent" means souls spent on items of that slot category.

| souls spent | Weapon bonus | Vitality bonus | Spirit bonus |
|---|---|---|---|
| 800 | 9 | 9 | 7 |
| 1,600 | 12 | 12 | 11 |
| 2,400 | 15 | 15 | 15 |
| 3,200 | 18 | 20 | 19 |
| **4,800** | **46** | **38** | **38** |
| 6,400 | 54 | 42 | 45 |
| 8,000 | 62 | 46 | 52 |
| 11,200 | 74 | 50 | 59 |
| 16,000 | 86 | 54 | 66 |
| 22,400 | 100 | 60 | 75 |
| 28,800 | 115 | 66 | 100 |

- The 4,800 step is the big spike in all three categories `[file]`. This is the "4.8K investment spike" from
  the playbook.
- Units are not in the file. The wiki's table has the same numbers and gives the units `[wiki: Items]`:
  - Weapon is % weapon damage (was `[inferred]`, from the localization "Weapon Damage" bonus).
  - Vitality is % of base HP, per patch 2026-03-21 ("reverted to % of base HP") `[text]`. Base HP means
    starting health plus level-up (boon) health only; flat bonus HP from items is added after and is not
    scaled: max HP = (starting + boons × HP per boon) × (1 + vitality %) + bonus HP `[wiki: Health]`.
  - Spirit is flat Spirit Power (was `[inferred]`). It was rescaled on 2026-03-21 and 2026-05-22 `[text]`.
- Selling an item loses its investment `[wiki: Items]`.
- `PercentOnGraph` (7-11) is a UI layout value `[inferred]`.

## Level-ups (souls earned, not spent) `[file]`

From `json/soul-unlock-data.json`: 36 rows.
- At 0, 500, 1,400 and 3,200 souls you get an ability unlock.
  - These count souls earned after the 600 starting souls. The wiki counts the total including the start,
    so it gives 600, 1,100, 2,000 and **3,800** for the ultimate: the same points, read against the HUD
    total `[wiki: Boon]`. The first three unlocks can only go to non-ultimate abilities `[wiki: Boon]`.
- Every other row gives 1 ability point.
- Every row after 0 has `PowerIncrease: true` (a boon).
- A player who loses unsecured souls keeps their level but loses progress toward the next `[wiki: Boon]`.

Thresholds: 0, 200, 500, 900, 1400, 2000, 2600, 3200, 3900, 4600, 5300, 6000, 6800, 7600, 8400, 9200,
10100, 11000, 11900, 12800, 13800, 14900, 16100, 17400, 18900, 20600, 22500, 24600, 26900, 29400, 32100,
35000, 38100, 41400, 44900, 48600.

That makes 35 boons and 32 ability points in total (was `[inferred]`; the wiki says the same, and that
upgrade tiers cost 1, 2 and 5 points `[wiki: Boon]`). Item stats scaling "/boon" grow with this count.

## Item slots: 9 base + 3 flex = 12 total

**This resolves the 9-vs-12 conflict.** Both numbers are right: 9 is base slots, 12 is the total once all
flex slots are unlocked.

| fact | value | tag |
|---|---|---|
| Base item slots | 9 | [text] patch 2025-11-21: "base slot count 8 → 9" |
| Flex slots | 3 (was 4) | [text] patch 2025-11-21 |
| Flex slot 1 unlock | kill your first enemy Walker | [text] `Citadel_FlexSlotUnlockedSlot02` |
| Flex slot 2 unlock | kill a second enemy Walker | [text] `Citadel_FlexSlotUnlockedSlot03` |
| Flex slot 3 unlock | kill all enemy Walkers | [text] `Citadel_FlexSlotUnlockedSlot04` |
| `Citadel_FlexSlotUnlockedSlot01` | empty string (legacy slot removed) | [file] |
| Total | 12 (9 of any type, plus 3 extra slots from destroying enemy Walkers) | [inferred] 9 + 3; [wiki: Items] |
| Active items | at most 4 | [wiki: Items] |
| Street Brawl | no slot limit (2026-03-06) | [text] |

- The older "12 base + 4 flex" claim (SteamDB guide) predates 2025-11-21. The 2024-09-12 patch notes
  mention "all four active slots"; active-item slot limits seem to have been removed since `[inferred]`.
- There is no slot-count field in any json `[file: absent]`. The numbers come from patch notes and from the
  four localization strings.

## Upgrade paths (component → upgrade) `[file]`

From `item-component-tree.txt`. One line each, grouped by the component.

- Monster Rounds → Cultist Sacrifice
- Tesla Bullets → Capacitor
- High-Velocity Rounds → Opening Rounds, Sharpshooter, Armor Piercer, Express Shot
- Slowing Bullets → Weighted Shots
- Long Range → Sharpshooter
- Headshot Booster → Headhunter
- Spirit Shredder → Spirit Rend
- Weakening Headshot → Crippling Headshot
- Close Quarters → Point Blank
- Ricochet → Apex Combat (Street Brawl)
- Extra Health → Fortitude, Colossus
- Bullet Lifesteal → Leech, Fury Trance, Vampiric Burst
- Spirit Lifesteal → Leech, Spiritual Overflow, Infuser
- Sprint Boots → Trophy Collector, Enduring Speed, Shadow Weave
- Enduring Speed → Juggernaut
- Extra Stamina → Stamina Mastery, Kinetic Dash, Arcane Surge
- Stamina Mastery → Aerial Supremacy (Street Brawl)
- Grit → Weapon Shielding, Spirit Shielding, Guardian Ward, Reactive Barrier
- Guardian Ward → Divine Barrier
- Reactive Barrier → Indomitable
- Extra Spirit → Improved Spirit, Surge of Power
- Improved Spirit → Boundless Spirit
- Mystic Expansion → Greater Expansion, Ballistic Enchantment
- Mystic Burst → Tankbuster
- Mystic Vulnerability → Escalating Exposure
- Extra Charge → Rapid Recharge
- Compress Cooldown → Superior Cooldown → Transcendent Cooldown → Timeless Emblem (Street Brawl)
- Spirit Sap → Focus Lens
- Rusted Barrel → Disarming Hex
- Healing Rite → Rescue Beam, Healing Nova
- Slowing Hex → Vortex Web
- Debuff Reducer → Unstoppable, Spellbreaker
- Cold Front → Arctic Blast
- Duration Extender → Superior Duration
- Melee Lifesteal → Lifestrike
- Spirit Strike → Spirit Snatch
- Melee Charge → Crushing Fists
- Mystic Regeneration → Radiant Regeneration
- Rapid Rounds → Burst Fire, Swift Striker
- Quicksilver Reload → Mercurial Magnum
- Extended Magazine → Escalating Resilience, Titanic Magazine
- Mystic Slow → Lightning Scroll
- Healing Booster → Healing Tempo

`[inferred]` Dispel Magic is *not* an upgrade of Debuff Reducer in this build. Debuff Reducer leads to
Unstoppable and Spellbreaker.

## Not in the game files

2. Whether the investment counts the full price of an upgrade or only the difference paid. (Sold items stop
   counting: settled, below.)
3. Whether upgraded items sell for their total value. (The full-refund window: settled, below.)
4. Whether **flex slots** unlock per player or team-wide. The string says "You've unlocked an extra slot for
   killing one of the Enemy Walkers", which reads as team progress but isn't explicit. Also, how many Walkers
   "all" is on the current map.
6. The Corrupted-item downside table (random per match). Only the ±15% stat variance convar is in the data.

(Numbers kept from the earlier list so older references still point at the right item.)

### Settled from the wiki 2026-12-12

- Old #1, investment units: % weapon damage, % base HP (starting + boon health, item HP added after), flat
  Spirit Power `[wiki: Items, Health]`.
- Part of old #2: selling an item loses its investment `[wiki: Items]`.
- Part of old #3: full refund if sold before leaving the shop area `[wiki: Items]`.
- Old #5, active items: at most 4 `[wiki: Items]`.
- Slots: 9 + 3 = 12 confirmed (the 9-vs-12 conflict in AGENTS.md) `[wiki: Items]`.
- Ultimate unlock: 3,200 souls earned = 3,800 on the HUD total (section "Level-ups") `[wiki: Boon]`.
