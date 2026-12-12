# 2026-12-12 wiki lookups (browser, page by page)

Job: settle the open questions at the bottom of `ontology/mechanics/*.md` and `ontology/heroes/*.md` from the
Deadlock Wiki. Output: `ontology/mechanics/wiki_lookups.md`.

Method: built-in browser pane only, tab `tab-5`. One `navigate` per page, then `get_page_text` (max_chars
6,000-40,000) or `find`. No scripted requests, no fetch from page JS, no other fetch tool. Pages were loaded one
at a time with reading in between; times below are from `Get-Date` calls made next to the loads (exact where
marked, otherwise estimated from neighbouring timestamps). Spacing was not timed precisely; a few gaps may have
been close to the 5 s minimum.

Budget: 30 loads allowed; 16 navigations made, plus the Dispel Magic page that was already open (17 page
views). No bot check, CAPTCHA or challenge page appeared. No page failed to load.

| # | time | page (URL) | what was found |
|---|---|---|---|
| 0 | 14:34:43 (exact, read only; tab already open) | Dispel_Magic | curated list of hero abilities and item debuffs it removes; non-ultimate rule; cooldown history |
| 1 | ~14:34:47 | Bullet_Resist → redirect Damage_Resistance | multiplicative resist formula; shred multiplied separately then subtracted; negative resist = amp; crit reduction list; resist/shred source lists |
| 2 | 14:34:54 (exact) | Weapon_Damage | bullet damage formula; 1.65 crit formula with Crit Bonus Scale / Crit Resist; linear falloff; flat weapon damage after %; melee 50% scaling; weapon investment table |
| 3 | ~14:35:00 | Healing | anti-heal multiplicative; same source no stack (Healbane diminishing); amp − reduction; exceptions (base regen, Siphon Bullets, Soul Exchange); Cheat Death −60% 4.5 s |
| 4 | 14:35:07 (exact) | Items | `find "invest"` then page text: investment table for all 3 categories with units; 9 slots + 3 extra; 4 actives max; refund rules |
| 5 | ~14:35:14 | Afterburn → redirect Infernus | Afterburn T2 = −35% spirit damage on burning enemy; lifesteal is Napalm T2 / Combustion T2 |
| 6 | ~14:35:22 | Celeste | Radiant Daggers 6%/stack × 6 (T3 +5%); Shining Wonder 8 bounces (T3 +6); Light Eater per bullet hit + melee; wiki self-conflict on Shining Wonder T2 (+90 card vs 80 in history) |
| 7 | 14:35:30 (exact) | Boon | soul thresholds incl. 600 start; ultimate at 3,800 total; tier costs 1/2/5; max boon 35 |
| 8 | ~14:35:34 | Midboss | bounty 1,500 + 25/min (cut from 3,000 on 2026-10-30); rejuv credits; crystal bounty given as 1,500 + 9/min (conflicts with Souls page 500 + 9) |
| 9 | 14:35:39 (exact) | Soul_Urn | 250 + 70/min locked at spawn; 50/50 split with ally; decay 45 + 45 s; carrier effects; Tag Along drops urn |
| 10 | ~14:35:45 | Souls | haunted soul conversion per second (0.401% + 1.28 base, up to 0.70175% trailing); soul bag rules; orb rules; soul value table; comeback |
| 11 | 14:35:51 (exact) | Tag_Along → redirect Rem | full Tag Along text and notes (untargetable while napping, heal timing) |
| 12 | ~14:35:56 | Metal_Skin | blocks weapon damage; on-hit effects and build-ups (Fixation) still apply |
| 13 | 14:36:02 (exact) | Fire_Rate | bonuses add, slows multiply, −50% floor, negative applied to cycle time |
| 14 | ~14:36:10 | Status_Effects | purge table: which cleanses remove ultimate debuffs (Divine Barrier yes, Dispel no) |
| 15 | 14:36:19 (exact) | Health | Max HP formula: vitality % scales base + boon HP only; flat HP after |
| 16 | ~14:36:24 | Damage_Amplification | amp categories; same-category additive, cross-category multiplicative; outgoing amps diminish; page marked under construction / formula outdated |

What did not settle:
- Whether Torment Pulse or other item damage triggers Celeste's Light Eater: not on the Celeste page.
- Whether item % and investment % weapon damage add: implied by the formula, not stated outright.
- Ground soul orb lifetime growth per minute, Sinner's Sacrifice value (155 vs 310), Unstable Rift base
  (1,260 vs 1,482): wiki values differ from ours without explaining why.
- Update-history subpages were not opened (cost a load each); dates used are from the summary "Update history"
  boxes on the main pages.

Files read locally for comparison: `ontology/mechanics/damage_and_stacking.md`, `healing_and_antiheal.md`,
`macro.md`, `removal_and_immunity.md`, `economy_and_slots.md` (lines 1-66), `ontology/heroes/celeste.md`,
`infernus.md` (lines 40-69), `rem.md` (lines 48-59); grep across `ontology/` for Afterburn, Tag Along,
Fixation, Metal Skin, Siphon Bullets, slot counts.
