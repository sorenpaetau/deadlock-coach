# 2026-12-12 playbook v2b: written guides into the opinion layer

Job: 8 new hero pages from the Run 3 written guides, a macro section from the five deadlockbible.com guides, new
source tags. No network. No git. Lead agent wrote the macro section, sources.md and this log; four forked subagents
wrote two hero pages each (in parallel, about 4-5 minutes each) and kept log fragments in the session scratchpad,
merged below.

## Setup (lead)
- Read `playbook/heroes/celeste.md` (format), top of `playbook/macro.md`, the Run 3 table in
  `playbook/sources_fetched.md`, `playbook/sources.md`.
- Listed `data/sources/web_*.md` (48 files). Hero sources per target hero: Paige 2, Infernus 2, Drifter 2, Warden 3,
  Rem 2, Bebop 2, Rat King 2 (no dodge.gg page), Haze 2. 17 hero files + 5 Bible files used; the other 26 dodge.gg
  pages left alone as instructed.
- Tags fixed before forking: `<hero>-dodge`, `<hero>-gamesgg`, `warden-dignitas`, `ratking-powerup`, `bible-*`.

## Hero pages (forks)

### Paige + Infernus
- Read: web_dodge_...paige, web_gamesgg_...paige-hero-guide -> `playbook/heroes/paige.md`; web_dodge_...infernus,
  web_gamesgg_...infernus-...best-items -> `playbook/heroes/infernus.md`.
- Checked against `ontology/heroes/{paige,infernus}.md`, grep of `ontology/mechanics/*.md`, and a PowerShell scan of
  `out/items.md` printing each named item's block (56 item names; all found). Matchups checked against the
  ability/health lines of 9 other hero pages.
- paige.md: 18 entries. Facts 49 match, 7 differ, 13 not in our pages, 0 items missing.
- infernus.md: 18 entries. Facts 41 match, 11 differ, 7 not in our pages, 0 items missing.
- Not usable: [paige-dodge] describes a wrong kit (Temporal Rift / Chrono Shift / Time Warp / Stasis Lock vs real
  Bookwyrm / Plot Armor / Captivating Read / Rallying Charge): its skill order, ability tips and 9 matchup reasons were
  dropped; item list kept as a bare line. [paige-gamesgg] base stats stale (35 vs 33.28 bullet damage, 680 vs 650 HP);
  all its ability numbers match. [infernus-gamesgg] (2026-12-01): every number matches build 6913.
- Fact-page conflict found (not fixed): `healing_and_antiheal.md` lists Afterburn T2 as lifesteal; `ontology/heroes/infernus.md`
  says spirit damage reduction.

### Drifter + Warden
- Read fully: web_dodge_...drifter, web_gamesgg_...drifter-guide -> `drifter.md`; web_dodge_...warden,
  web_gamesgg_...warden-...best-items, web_dignitas_...warden-guide -> `warden.md`.
- Items: one PowerShell pass over `out/items.md` for 54 names. Missing: "High-Velocity Mag", "Debuff Remover".
- drifter.md: 23 entries. Facts ~47 match, ~5 differ, ~8 not in our pages, 0 items missing (keyword counts, approximate).
- warden.md: 19 entries. Facts ~35 match, ~16 differ, ~3 not in our pages, 2 items not in current game files.
- Findings: [warden-dodge] kit wrong (Last Stand as a trapping arena, Willpower as team barrier, Flask as DoT zone);
  matchups kept only as a bare line. [warden-gamesgg] matches all Warden numbers except Last Stand (70 vs 65 DPS, 12 vs
  11 m, 90% vs 70% lifesteal, T2 +50 vs +40). [warden-dignitas] (2025) numbers and Binding Word upgrade order mostly
  differ. [drifter-dodge]: Rend silence 2.3 vs 2 s; Close Quarters 1,600/T2 vs 800/T1; Shadow Weave 6,400/T4 vs
  3,200/T3. Bloodscent trigger: guides say "isolated", tooltip says "low on health" (card has Isolation Range 20 m).
- Fact-page bug found (not fixed): `effects.md` (lines ~109, ~170) and `ontology/heroes/warden.md` tag Binding Word
  (ability 3) as an ultimate, so they wrongly say Dispel Magic cannot remove it.

### Rem + Bebop
- Read: web_dodge_...rem (2026-03-22), web_gamesgg_...mastering-rem (2026-11-16) -> `rem.md`; web_dodge_...bebop,
  web_gamesgg_...bebop-guide -> `bebop.md`. Fact pages: hero pages, `channels_and_interrupts.md`, macro grep, CC lines
  of 10 other heroes. Items via a stdlib script (scratchpad `items_rb.py`): 46 named, all found.
- rem.md: 20 entries. Facts 37 match, 19 differ, 5 not in our pages.
- bebop.md: 17 entries. Facts 26 match, 4 differ, 8 not in our pages.
- Findings: [rem-gamesgg] numbers from an older patch (Pillow Toss slow 45 vs 36%, refund 4 vs 5 s; Tag Along 28/s 3 s
  vs 42/s 2 s; Lil Helpers 15/35%/14 vs 12/30%/8; Naptime cd 175 vs 200 s, sleep 4.25 vs 4 s). Both dodge pages
  describe Reactive Barrier as a burst barrier (files: CC-triggered). [bebop-dodge] Spirit Strike described wrongly
  (files: melee-triggered, spirit resist shred). [rem-dodge] Heroic Aura 1,600/T2 with lifesteal vs files Weapon T3
  3,200, no lifesteal. rem-dodge matchup placeholders (`{{content:HeroMatchup|...}}`) read for the hero name only.

### Rat King + Haze
- Read: web_gamesgg_...rat-king-guide (2026-11-26, says it matches that update), web_powerup_...rat-king (2026-10-08)
  -> `rat-king.md`; web_dodge_...haze, web_gamesgg_...haze-guide (2026-10-12, game version 6774) -> `haze.md`.
  Items via scratchpad `itemq.py`: missing "Debuff Remover" (renamed Dispel Magic 2026-01-30) and "Mystic Reach".
- rat-king.md: 16 entries. Facts 29 match, 1 differs, 10 not in our pages, 2 items not in current game files.
- haze.md: 14 entries. Facts 26 match, 9 differ, 5 not in our pages, 0 items missing.
- Findings: [haze-dodge] tiers wrong for Close Quarters, Melee Charge, Shadow Weave; names Doorman abilities that do
  not exist. [haze-gamesgg] base HP 730 vs 695. The guides' main Haze rule (stuns/silences interrupt Bullet Dance) is
  not in our pages (Bullet Dance not flagged as a channel). games.gg win/pick rates (all ranks) went to Bare
  recommendations; Spellslinger 70% WR on 1.3% pick noted as selection bias.

## Macro additions (lead)
- Read all five `data/sources/web_bible_guides-*.md` (248-596 words each, dated 2026-11-30, editorial team, no rank).
- Read for checking: `ontology/mechanics/macro.md` lines 18-357, `economy_and_slots.md`, grep of `out/items.md` for 12
  item names and the tier section headers, grep of mechanics for "parry", existing `playbook/macro.md` entries
  (lines 97-720) to cross-reference.
- Appended "v2b additions: Deadlock Bible written guides" to `playbook/macro.md`: concepts (7), 26 entries (laning 5,
  souls/shop 7, objectives 7, teamfights 3, waves 4), Where sources disagree (3), Disagrees with the game files (3),
  Bare recommendations (2), Gaps. Nothing above the new section edited.
- Facts: about 33 match or are supported by our pages, 3 differ (Rejuvenator effect; rift resist scaling with time;
  soul securing rate 0.5% + 1.6 vs file 0.401% + 1.28), 8 not in our pages (e.g. shop spends secured souls first,
  either team can take a bag, Guardians prefer troopers, Tier IV after 20 min).
- Each entry names the existing entry it agrees or disagrees with. Main disagreements: soul lead vs spikes as the fight
  predictor (vs AVG); push immediately after a won fight vs farm the map first (vs Apollo/Heresy); closest target vs
  backline (vs Heresy).

## sources.md (lead)
- Added section "1c. Read in v2b": 22 tags (5 bible + 17 hero) with title, author, date, pre-patch flag, file, use.

## Totals
- Hero pages: 8, 145 entries (fork-reported). Checkable facts: about 290 match, 72 differ, 59 not in our pages, 4
  item mentions not in current game files (3 distinct names: Debuff Remover, High-Velocity Mag, Mystic Reach).
- About 80% of checked hero facts still match build 6913. The guides dated on or after 2026-11-26 (games.gg Infernus,
  Warden, Rat King, Drifter) match almost entirely; the March dodge.gg pages are the weakest (two describe wrong kits);
  the Oct-Nov games.gg Rem/Haze/Paige pages carry older-patch numbers.
