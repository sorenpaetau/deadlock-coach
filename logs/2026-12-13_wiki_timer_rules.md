# 2026-12-13 wiki lookups: how timer / damage modifiers combine

Job: find which [inferred]/[unknown] combination rules in `ontology/mechanics/timers.md` (sections 2, 3, 5) and
`ontology/mechanics/formulas.md` (sandbox list) the Deadlock Wiki already answers.
Method: built-in browser pane, one new tab, one page at a time, read with get_page_text. No scripts, no
fetch, no scraping tools. Findings paraphrased into `ontology/mechanics/wiki_lookups.md` §13.

## Pages opened (in order)

Tab: opened a new tab (tab-1) with preview_start; the hub tab (`seed`, localhost:8765) was left alone. No bot
check on any page.

1. https://deadlock.wiki/Cooldown_Reduction -> redirected to *Ability Cooldown*. Gave: CDR sources stack
   multiplicatively, 1 − Π(1 − CRᵢ), with a worked example (20% + 5% → 24%); CDR is a % of base cooldown;
   applied retroactively to abilities already on cooldown when gained or lost; ability CDR does not touch
   items; Item Cooldown Reduction is a separate stat (only Transcendent Cooldown 25%); charge-up items
   (Tankbuster, Mercurial Magnum) unaffected by it. Separate lists for ultimate-only CDR (Diviner's Kevlar)
   and charge-only CDR (Rapid Recharge 14%); does not say how they combine with general CDR.
2. https://deadlock.wiki/Ability_Duration -> duration sources stack multiplicatively, same 1 − Π(1 − Rᵢ)
   form, worked example (15% + 15% → 27.75%). Opening line: duration "of abilities and items". Formula block
   renders garbled (wikitext leaked into the math), but the example is clear.
3. https://deadlock.wiki/Ability_Range -> same multiplicative form, example (30% + 10% → 37%); says the cap
   is +100%. Mystic Expansion and Ballistic Enchantment range only for the imbued ability. Says range covers
   abilities and items. Nothing on radius. Intro example uses Mystic Expansion 35% while the list says 20%
   (page out of date in one place).
4. https://deadlock.wiki/Debuff_Resist -> definition (30% shortens a 10 s debuff by 3 s); source list; CC
   diminishing returns mentioned for stun/sleep/chain/silence. List of abilities whose CC is shortened, with
   qualifiers: Seven Static Charge "stun duration only"; Warden Binding Word "immobilize only, escape time not
   affected". Parry stun cannot be reduced. Knockdown's stun is NOT affected by debuff resist (editor note:
   possibly unintended). No stacking formula for several debuff-resist sources. Baba listed 25% → 40% (T3).
5. https://deadlock.wiki/Spirit_Power -> scaled value = base + SP × coefficient (linear), stated as a formula
   with two worked examples (Flog 65 + 20 × 0.8 = 81; Tesla Bullets 33 + 76 × 0.19). Coefficients shown in
   game are rounded to a tenth, so exact checks may need the file values. Flat SP from all sources adds
   into one pool. % Spirit Power sources (Boundless Spirit) multiply with each other and apply to the
   player's current (total) Spirit Power at all times. Nothing on how upgrade tiers change a coefficient.
6. https://deadlock.wiki/Scaling -> scaling types: boon, Spirit Power, Weapon Damage, Melee. Scaled amount =
   coefficient × stat, added to the base value (example 20 + 0.5 × 10). Crackshot scales with SP but deals
   weapon damage; Kinetic Carbine scales with weapon damage (from base weapon damage) but deals spirit.
7. https://deadlock.wiki/Weapon_Damage (re-read; first read 2026-12-12) -> same formula as before; still
   no explicit "items and investment add". New for us: weapon-damage-scaled abilities scale on the "Bonus
   Weapon Damage" stat, described as one stat fed by items and Weapon investment (Kinetic Carbine the
   exception, scales from base weapon damage). Ability crits replace the +65%: Kinetic Carbine 14%, Ira
   Domini 30%, Assassinate 20%. "Increased Bullet Damage" debuffs multiply at the end (also boost flat).
8. https://deadlock.wiki/Charges -> bonus charges cannot be added to abilities without charges; time
   between charges is NOT affected by cooldown reduction, only by "Faster Time Between Charges" (Rapid
   Recharge); ability cooldown = time to restore one charge, one at a time. Echo Shard restores one charge,
   Refresher all; both also reset the between-charges delay.
9. https://deadlock.wiki/Superior_Duration -> item card "+28% Ability Duration", "abilities and items".
   Notes: Ability Duration lengthens ability, item, buff and debuff durations, except heal items that heal a
   fixed total (Healing Rite, Healing Nova, Rescue Beam). Upgrades from Duration Extender. History: imbue
   effect removed 2025-05-08 (it is a plain global +28% now).
10. https://deadlock.wiki/Duration_Extender -> imbue, +22% on the imbued ability; it is the COMPONENT of
    Superior Duration. Consequence for our sandbox test 1: Extender + Superior cannot both be owned (the
    upgrade replaces the component), so that pair cannot be tested; use two global sources instead.
11. https://deadlock.wiki/Compress_Cooldown -> imbue, +18% Ability CDR on the imbued ability; COMPONENT of
    Superior Cooldown (same consequence for sandbox test 2). Note: CDR bought or sold applies to abilities
    already on cooldown. 2025-07-04: CDR renamed Ability Cooldown Reduction and stopped affecting items.
12. https://deadlock.wiki/Knockdown -> 0.5 s stun after 2 s, bonus stun vs airborne targets (up to +1.5 s
    by height, plus the fall). Ability Duration lengthens only the base 0.5 s stun, not the airborne bonus.
    The stun is not shortened by debuff resist (editor: may be unintended).
13. https://deadlock.wiki/Crowd_Control -> CC diminishing returns: applies to stun, sleep, immobilize, chain,
    silence; a CC landing within 9 s of another has its duration cut, 15% rising to 35% with the count;
    one action applying several CCs counts once. Nothing on how DR combines with debuff resist. Slow resist
    formula: speed × (1 − slow × (1 − slow resist)) with a worked example (it scales the slow's size, not its
    duration). Move slow floor 2 m/s.
14. https://deadlock.wiki/Lifesteal -> lifesteal sources multiply, 1 − Π(1 − Lᵢ), with a worked example;
    bullet and spirit computed separately. Vs creeps 60% (bullet) / 40% (spirit). Rat King 75%
    effectiveness. (Example uses Fury Trance 22% while the list shows 15%: example older than list.)
15. https://deadlock.wiki/Imbue -> lists imbue items; nothing on how an imbued bonus combines with a global
    one of the same stat.
16. https://deadlock.wiki/Boon -> "Boon Scaling": some abilities and items grow with boon level (green
    arrow). No formula on the page; the Scaling page's general rule (coefficient × stat, added to base)
    covers it. Reward table matches the 12-12 lookup.
17. https://deadlock.wiki/Abrams -> checked how the wiki shows upgrades that change Spirit scaling: Siphon
    Life T3 reads only "+2m Radius and +22 DPS with improved Spirit scaling", no coefficient. So the wiki
    does not settle delta-vs-replace for upgrade coefficients. New: Shoulder Charge's stun "ignores any
    debuff resist gained from" CC diminishing returns, i.e. the wiki describes DR as a kind of debuff
    resist; it still gives no rule for combining the two. Per-ability interaction tags ("Debuff duration
    reduced by Debuff Resist", "Interacts with Ability Duration") exist on hero pages.
18. https://deadlock.wiki/Debuff_Reducer -> +25% debuff resist; component of Unstoppable and Spellbreaker
    (so Debuff Reducer cannot be stacked with either in a test). Same CC list as Debuff Resist. No stacking
    rule.

Stopped at 18 page views. No bot check, no errors. Pages not opened (already read 2026-12-12 and
recorded in wiki_lookups.md §2-4): Damage Resistance, Fire Rate, Health, Items, Healing.

## Outcome
- Settled by the wiki: duration stacking, CDR stacking, range stacking (all 1 − Π(1 − xᵢ)); CDR does not
  touch items (separate Item CDR stat); time between charges not touched by CDR; bonus charges never go on
  uncharged abilities; Ability Duration lengthens item durations (Knockdown's base stun named) except fixed
  heals; Static Charge delay not shortened by debuff resist; Knockdown stun not shortened by debuff resist;
  SP scaling is linear base + k × SP; % SP multiplies the total SP; lifesteal multiplies.
- Still open: debuff-resist stacking; debuff resist × CC diminishing returns; weapon damage items +
  investment (implied add, not stated); upgrade coefficient delta vs replace; retroactive debuff resist;
  flat CD cuts × CDR; ultimate-only / charge-only CDR pools; radius vs range stat.
- Found: two of our sandbox tests (Extender + Superior Duration, Compress + Superior Cooldown) cannot be
  run as written, because the first item is the component of the second.

Files edited: ontology/mechanics/wiki_lookups.md (§13), timers.md, formulas.md.
