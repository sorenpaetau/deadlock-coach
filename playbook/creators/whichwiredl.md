# WhichWireDL: how they decide a purchase

> Source notes for `playbook/BUYING.md`, the book that synthesises all eleven creators. Read that first; this page is the evidence behind it.

> One player's method, opinion layer. Not a rule. WhichWireDL ("Witchwire" as spoken), a build-maker who teaches
> how to make your own build instead of copying one. Level: **unknown**. He states 900 hours played and over 100
> builds made; no rank is given in the video or in the source header (`claimed_rank: not stated`). Hours and build
> count are experience, not level.
> Videos: 7LJTu0xNcIw "STOP Copying! START learning! - Deadlock Build Making Guide (beginner friendly)",
> 2026-12-06, **post-patch**, 6,176 words, 29:08. He notes one remark ("in this previous patch... a lot of spirit
> damage") refers to the patch before. Read in full: 7LJTu0xNcIw.
> Timestamps are approximate (word position / total words x duration).

## How they decide a purchase

His method is mostly **before** the game: he builds a menu of items arranged so that in-game choices are quick.
The order is explicit in the video (hero profile, then a four-step "build cheat sheet", then a post-game review).
The in-game choices (steps 6-8) come from how he lays out and explains the build.

1. **Hero identity** (~5:54). First question: "what in my character's identity makes them annoying to play
   against?" (7LJTu0xNcIw). Build around that.
2. **Hero profile** (~6:20-7:45). Gun damage, vitality, how spirit scales; tankiness (how do I sustain?), movement
   (can I escape?), how the gun feels; abilities (escape? crowd control? do they combo?); economy role (hyper carry
   that needs souls, or support that works on few, how fast and from where you farm); agency (can I act alone or do
   I need the team?); when the spikes come (early or late).
3. **Pick a direction** and read the scaling (~7:00-8:40). Gun, spirit, melee or one ability (his example: three
   ways to build Holliday). Check which abilities scale with spirit, gun or melee, and which stats grow with boons.
4. **Selection** (~10:20). Pull in every item that might help, cheap to expensive, which maps roughly to early to
   late: lane sustain, the core stat you chose, mid-game resists, late counters, enough off-category items to reach
   the 4.8k spike there, and green items for the hero's weaknesses (McGinnis is slow, so movement items).
5. **Organization** (~12:00). Lane items first; greens kept on one side to grab as needed; mid and late main damage;
   the off-category items that get you to its 4.8k; an "experimental" section for niche items.
6. **Refinement: how the game should go** (~14:20-17:15).
   - First buys are sustain matched to your damage: Restorative Shot for gun, Melee Lifesteal for melee, Mystic
     Regeneration for spirit.
   - Early, flat damage matters most because enemy health pools are small; it matters less later.
   - Greens: if the lane goes well, delay them to keep pressure; if you die a lot, buy Enduring Speed, Battle Vest
     or lifesteal early so you do not have to leave lane.
   - Plan to reach 4.8k in each category; he buys and sells in the shop to check his totals.
   - Lane phase is planned at about 6,000-8,000 souls.
7. **Counters by what the enemy does** (~23:50). From the green and "stat stick" sections: Plated Armor against big
   gun, Witchmail against big spirit, Spellbreaker against bursting spirit, Spirit Resilience for a small boost;
   Juggernaut if gun carries keep catching you; slow, fire-rate and shred items if enemies move a lot, shoot a lot
   or stack resist.
8. **Backup plan** (~24:45). A section for when the main plan fails. His example: Drifter with no kills out of
   lane, so damage is weak; switch to longer silence, healing denial and team utility.
9. **Ability points last** (~17:30), timed against the item plan.
10. **Review after games** (~26:10-27:50). Souls per minute vs what the build expects at lane end (stat sites record
    lane to 9 minutes), mid and late; many lane deaths means greens earlier; were there awkward gaps between buys;
    did you wait too long for spikes; did you feel strong when needed. Play a build at least three times before
    judging, and separate "the build is bad" from your own macro and micro.

## How it connects to the state of the game

- **Lane going well vs badly** -> hold greens to keep pressure, or buy them early to stay in lane.
- **Game length and souls** -> a build that needs 70,000+ souls may never come online; check the build's costs
  against souls per minute.
- **Hero's economy role** -> a soul-hungry carry and a low-soul support get different builds.
- **Enemy composition** -> which green and debuff items to take from the menu (big gun, big spirit, burst spirit,
  mobile enemies, resist stackers).
- **Teammates** -> he values items that also help allies or turrets (Healing Rite into Healing Nova, Heroic Aura).

## Worked examples

- **Gun McGinnis, from scratch** (~10:20-17:30). Wants to "shoot fast and often". Lane: Restorative Shot, mag and
  fire rate; Extra Charge (into Rapid Recharge) for turrets in lane, which he values for wave clear and Guardian
  damage; just enough spirit to reach the 4.8k Spirit spike; Bullet Resist Shredder; Surge of Power for fire rate
  and turret spirit. Greens: movement (she is slow), lifesteal. Late: Juggernaut (speed, less fire rate at him),
  Unstoppable (block ultimates and CC up close), Inhibitor.
- **Turret McGinnis, cleaning up someone else's build** (~18:30-24:50). Tests whether Medicinal Specter and Healing
  Nova heal turrets (his test: Nova does, Specter does not), so Healing Rite goes back in the lane section. Core:
  turret items; "turret buff" section; late: Healing Tempo, Transcendent Cooldown, Boundless Spirit, Escalating
  Exposure. Fewer movement greens this time, because this build sits behind turrets and walls; more resist instead.
- **Drifter without lane kills** (~24:45). Backup plan: longer silence, healing denial, help the team.

## Principles, reasons and our check

**Resists multiply, shred adds the same way, then shred is subtracted.** **Their reason.** His examples: 40% and
20% resist give 52%; shreds of 25% and 20% give 40%; 52% - 40% leaves 12%. **Mechanism in the files.** Exactly the
wiki rule in `ontology/mechanics/damage_and_stacking.md` lines 83-87. **Our check:** holds. His "90% resist feels like
10 times the health" is arithmetic (1 / 0.1) and holds.

**4.8k in a category is a power spike; aim for it in each category.** **Their reason.** Biggest single step.
**Mechanism in the files.** Weapon 18 -> 46%, Spirit 19 -> 38, Vitality 20 -> 38% at 3,200 -> 4,800
(`economy_and_slots.md`). His example "base gun damage 50 becomes 72" is close; 50 x 1.46 = 73. **Our check:** holds.

**Item counts and categories.** He says 53 weapon, 49 spirit, 54 vitality, 156 total. **Mechanism in the files.**
Weapon 7+16+19+11 = 53, Spirit 8+12+13+16 = 49, Vitality 8+15+14+17 = 54 (`economy_and_slots.md`). **Our check:** holds.

**Selling returns half, unless sold before you leave the shop.** **Mechanism in the files.** Sell ratio 0.5; full
price before leaving the shop area (wiki) (`economy_and_slots.md`). **Our check:** holds.

**Upgrades: the component's cost counts toward the upgrade, and stats do not stack.** **Their reason.** Buying the
cheap part makes you stronger earlier. **Mechanism in the files.** An upgrade consumes its component and you pay
the difference (`economy_and_slots.md`, checked against match records). **Our check:** holds.

**Team-wide vs personal effects.** He says resist shred on an enemy helps the whole team; damage or resist on you
helps only you; Escalating Exposure's amp is yours only. **Mechanism in the files.** Bullet Resist Shredder and
Mystic Vulnerability reduce the enemy's resist; Escalating Exposure's stacking amp "increases your Spirit Damage
to the target" (`out/items.md`). **Our check:** holds. Escalating Exposure also carries -8% Spirit Resist on the
enemy, which does help the team.

**Conditional items.** Hollow Point works above a health threshold, Frenzy below one, Fortitude's speed above one.
**Mechanism in the files.** Hollow Point: above 65% health (`out/items.md`). Frenzy and Fortitude: the base text in
our file gives no threshold (Fortitude's Corrupted line has a Health Threshold field). **Our check:** holds for
Hollow Point; cannot be checked for Frenzy and Fortitude from our item text.

**Flat damage matters most early.** **Their reason.** Enemy health pools are small early. **Mechanism in the
files.** Hero HP grows with boons and Vitality investment (`economy_and_slots.md`), so a fixed amount is a larger
share early. **Our check:** holds as a mechanism.

**Counter greens by how the damage arrives.** Plated vs big gun, Witchmail vs big spirit, Spellbreaker vs burst
spirit, Spirit Resilience as a smaller answer. **Mechanism in the files.** Plated: bullet deflect chance; Witchmail
22% Spirit Resist and procs on 75+ spirit hits; Spellbreaker 65% off one 175+ spirit hit; Spirit Resilience 30%
Spirit Resist, more below 50% HP (`out/items.md`). **Our check:** holds with a condition: Spirit Resilience is cheaper
(3,200 vs 6,400) but has **more** flat spirit resist than Witchmail, so "small boost" describes its price, not its
resist.

**At most four active items.** **Mechanism in the files.** "Active items: at most 4" from the wiki; the same file
notes the limit may have been removed (`economy_and_slots.md`). **Our check:** cannot be checked from game files.

## Conditions and limits

- Level unknown. The method is for building and reviewing builds, aimed at beginners; it is not about reading a
  live match in depth.
- He stresses it is his taste: "a build that you enjoy" will do better than one you are told to use; regular
  players of a hero may disagree with his McGinnis choices.
- Soul expectations (6-8k in lane, lane to 9 minutes) come from stat-site averages, not the game files; we did not
  check them.
- His "previous patch had a lot of spirit damage, so I keep Spirit Resilience ready" is a pre-patch read.
- His turret-healing test (Healing Nova heals turrets, Medicinal Specter does not) is his own test; not checked.

## Typical specific answers they give (lookup, not method)

- First lane buy: Restorative Shot on gun heroes, Melee Lifesteal on melee heroes, Mystic Regeneration on spirit
  heroes. (7LJTu0xNcIw)
- Against big gun: Plated Armor. Against big spirit: Witchmail. Against burst spirit: Spellbreaker. (7LJTu0xNcIw)
- Against gun carries that keep catching you: Juggernaut, his reason being speed and a lower enemy fire rate.
  Our file lists Move Speed, Slow Resist, Melee Resist and "Fire Rate 40%, Duration 4s" without saying whose fire
  rate it changes, so the fire-rate part cannot be checked (`out/items.md`). (7LJTu0xNcIw)
- Against big ultimates and CC up close: Unstoppable. (7LJTu0xNcIw)
- Against enemies easy to read or applying debuffs: Counterspell or Dispel Magic ready in the build. (7LJTu0xNcIw)
- Against resist stacking: shred items. (7LJTu0xNcIw)
- McGinnis turret builds: Healing Rite in lane, upgraded to Healing Nova later, because it heals turrets and allies
  (his test). (7LJTu0xNcIw)
- Drifter behind after lane: longer silence and healing denial instead of damage. (7LJTu0xNcIw)
