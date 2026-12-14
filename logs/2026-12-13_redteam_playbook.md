# 2026-12-13 red-team of the playbook situations layer

Read-only audit; outputs are this log and playbook/REDTEAM.md. Actions and outcomes only.

- Read AGENTS.md (in context), playbook/situations.md in full (410 lines; live-prompt section = lines 3-38, 14 entries).
- Listed playbook/situations/ (13 files, 3 are stubs), playbook/heroes/, data/sources/ (234 files), logs/.
- Read ontology/mechanics/macro.md in full (ground truth for timers, bounties, objective values, unsecured souls).
- Read playbook/situations/economy_behind_even.md in full; economy_ahead_items.md lines 1-60, 245-355, 483-525;
  map_objectives.md lines 1-60, 100-224, 385-435 plus all headings and "Who says it" lines; map_ahead.md lines
  196-464 plus headings; enemy_comp.md lines 165-224, 320-400; early_game.md lines 100-124, 260-279;
  mid_late_clock.md lines 1-60, 150-239; map_even_behind.md lines 1-60; any_state.md lines 1-60, 140-159.
  Not read: mid_late_role.md body, the rest of early_game / enemy_comp / any_state / map_even_behind, playbook/heroes/,
  playbook/itemization.md, counter_buying.md, playbook/macro.md.
- Wrote scratchpad script who.py (parses every "Who says it" line on the situation pages: N, rough count of
  "Reddit user" entries outside parentheses, rd-thread tags). Outcome: undercounts Reddit where the line wraps;
  used only to pick entries to read by hand.
- Mapped each of the 14 live-prompt entries to its page principle (map_objectives:398, early_game:108,
  economy_behind_even:106 + early_game:267, map_ahead:15, economy_ahead_items:308/328, economy_ahead_items:19,
  economy_behind_even:81, map_ahead:260, map_ahead:312, economy_ahead_items:516 + enemy_comp:470,
  enemy_comp:183, enemy_comp:329, map_ahead:374/405, mid_late_clock:177).
- Source checks (data/sources, read-only, PowerShell Get-Content / regex):
  - reddit_1yevb15 header + first 25 comments: a thread about teammates ignoring waves in Standard mode; 6 of the
    wave principle's authors come from it. Claim itself is fine.
  - reddit_1yg2vzp in full: a 1-week player's help thread, replies at score 1-7. One counted "author" only says
    Spirit Rend is a gun item; Siphon Bullets as anti-heal comes from a score-1 reply.
  - reddit_1y9j0iq: 7 counted comments, all posted the day of the 2026-11-30 change; reactions and predictions,
    one with a wrong 200-souls premise, one noting capture speed still favours the trailing team.
  - Header lines (title, date, claimed rank) of reddit_1yg3nb7, 1ycdcpc, 1ygjfcv, 1y5eiou (dated 2026-11-25,
    pre-patch), 1yb09pb and 15 yt_ files behind the rift / Mid Boss / comeback principles.
  - yt_X5KmzW3tbYI (counter guide): anti-heal passages say "have anti-heal on your team", and for one hero call
    healing a weaker part of the kit; Siphon Bullets is not in its anti-heal family.
  - yt_2nnVJR_gCqM (macro guide, 2026-11-26): rift passage matches the paraphrase; its reason is ult count and
    economy, not the 2026-11-30 resist removal.
  - Counted source files with any claimed rank: 61 of 233 headers; most from video titles.
- Game-file checks against out/items.md: Siphon Bullets (no healing reduction), Healbane, Toxic Bullets, Crippling
  Headshot, Decay, Spirit Burn, Inhibitor, Dispel Magic, Metal Skin, Slowing Hex, Battle Vest, Enchanter's Emblem,
  Golden Goose Egg, Healing Nova, Heroic Aura, Cultist Sacrifice, Knockdown, Unstoppable, Superior Duration, Focus
  Lens, Disarming Hex, Cursed Relic, Fury Trance, Juggernaut, Plated Armor, Tankbuster: all page numbers matched
  except Siphon listed as anti-heal. ontology/heroes/the-doorman.md door 45 s: page verdict correct.
- ontology/mechanics/wiki_lookups.md section 11: unsecured souls spent after secured; bag pickable by either team.
- Arithmetic from macro.md for "a death gives more than the Guardian": kill at 7:00-9:00 pays the enemy team
  about 690-810 (+175 first kill) vs Guardian 1,375. The stated reason fails.
- data/screens/readings/state_reads.md (25 readings): fields shown = souls, gap %, K/D/A, items, enemy lean, enemy
  item effects, slots, investment steps, souls in hand. No ults, waves, rift, Rejuvenator or bag. The heal/lifesteal
  line appears in 24 of 25 readings.
- live/coach_live.py lines 130-165 and coach/snapshot_prompt.md lines 25-89: the live coach loads only the
  "For a live prompt" section, labelled "what strong players say"; the prompt asks for "Strong players' view
  (N authors)". snapshot_prompt routes to economy.md sections (now stubs) and index rows 7 and 13 (row 13 is no
  longer the ults row).
- Grep of playbook/ for Reddit usernames: 121 occurrences across 6 files (sources.md, sources_fetched.md,
  counter_buying.md, itemization.md, macro.md, heroes/celeste.md). Not repeated in the report.
- Wrote playbook/REDTEAM.md. No other files changed. No network, no git.
