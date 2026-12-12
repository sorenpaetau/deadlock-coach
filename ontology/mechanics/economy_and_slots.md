# Economy, investment bonuses, slots and upgrade paths

Game build 6913. Tags: `[file]` = json field; `[text]` = localization string or dated patch note;
`[inferred]` = my reading.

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
- Sell price ratio: `citadel_item_sell_price_ratio 0.5` `[file]`. `[inferred]` You get back half of the cost.
  No convar for a full-refund window was found.
- Corrupted items (the Broker's offer) carry stat variance of ±15% `[file]` (convar).
- An upgrade consumes its component, and you pay the difference `[inferred]` (consistent with the shop UI;
  not stated in the data).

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
- Units are not in the file:
  - Weapon is % weapon damage `[inferred]`, from the localization "Weapon Damage" bonus.
  - Vitality is % of base HP, per patch 2026-03-21 ("reverted to % of base HP") `[text]`.
  - Spirit is flat Spirit Power `[inferred]`. It was rescaled on 2026-03-21 and 2026-05-22 `[text]`.
- `PercentOnGraph` (7-11) is a UI layout value `[inferred]`.

## Level-ups (souls earned, not spent) `[file]`

From `json/soul-unlock-data.json`: 36 rows.
- At 0, 500, 1,400 and 3,200 souls you get an ability unlock.
- Every other row gives 1 ability point.
- Every row after 0 has `PowerIncrease: true` (a boon).

Thresholds: 0, 200, 500, 900, 1400, 2000, 2600, 3200, 3900, 4600, 5300, 6000, 6800, 7600, 8400, 9200,
10100, 11000, 11900, 12800, 13800, 14900, 16100, 17400, 18900, 20600, 22500, 24600, 26900, 29400, 32100,
35000, 38100, 41400, 44900, 48600.

`[inferred]` That makes 35 boons and 32 ability points in total. Item stats scaling "/boon" grow with this
count.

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
| Total | 12 | [inferred] 9 + 3 |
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

1. **What exactly each investment bonus number means** (% weapon damage? % base HP? flat Spirit Power?).
   Units are absent; only the patch-note wording hints.
2. Whether the investment counts the full price of an upgrade or only the difference paid, and whether sold
   items stop counting.
3. **The sell-back rules** beyond the 0.5 ratio: the full-refund window after buying, and whether upgraded
   items sell for their total value.
4. Whether **flex slots** unlock per player or team-wide. The string says "You've unlocked an extra slot for
   killing one of the Enemy Walkers", which reads as team progress but isn't explicit. Also, how many Walkers
   "all" is on the current map.
5. **Active-item limits** (the 2024 "four active slots"). Is there still a cap on actives?
6. The Corrupted-item downside table (random per match). Only the ±15% stat variance convar is in the data.
