# 2026-12-13 playbook fixes after the red team

Job: apply the accepted findings of `playbook/REDTEAM.md` to the opinion layer. Actions and outcomes only.

## Fix 1: Reddit usernames out of tracked files
- Built the username list from `data/sources/reddit_*.md` (`u/<name>` in post and comment headers) and the legacy
  JSON thread (`"author"` fields): 777 usernames, with the threads each appears in. Checked against every
  `author_channel` of the video and written sources: no username collides with a channel name.
- Grepped all `git ls-files` for whole-word matches: 131 occurrences in 8 files (sources.md 32, sources_fetched.md
  55, celeste.md 22, counter_buying.md 8, macro.md 8, itemization.md 4, situations/early_game.md 1,
  logs/2026-12-12_playbook_sources.md 1).
- Replaced each in the 7 playbook files with a scratch script: `u/<name>` -> "Reddit user", bare `<name>` ->
  "a Reddit user"; where the line did not already carry the thread (as `rd-<id>`, `reddit_<id>` or an old tag
  such as `reddit-antiheal` mapped through the sources.md table), appended `[rd-<postid>]`.
- Re-grep: 0 left in playbook/. 1 left in `logs/2026-12-12_playbook_sources.md` (outside this job's edit scope;
  reported to the lead). Git history not rewritten.

## Fix 2: honest source counts (script)
- Surveyed all "Who says it" lines on playbook/situations/*.md: 469, every head parses as "N authors (grade...)".
  Regular enough for a script: wrote `data_tools/recount_sources.py` (stdlib; modes report / write / json).
- Classification: an item naming "Reddit user(s)" / "commenter(s)" or carrying only rd-/reddit- tags is a Reddit
  commenter; plural items count their comment ids (less pairs marked "(one author)", plus OP if named). Anything else
  with a name is a named creator (one per name). Thread per commenter from the rd- tag, an old tag mapped through
  sources.md, or the neighbouring item for "[c:...]"-only entries. Items after "stale..." are not counted, as before.
- Dates and ranks from playbook/sources_index.json (`published`, `claimed_rank`); old tags mapped via sources.md
  tables. Cutoff 2026-11-30 for principles whose heading mentions the Rift, else 2026-11-26.
- Problems found and fixed in the parser while checking report output against the old totals: nested parentheses in
  notes; "A [tag] and B [tag]"; "Reddit users [rd-x c:a] [c:b] ..." (counts ids); notes after "; N post-patch."
  (not authors); "stale" segments inside parentheses. A second run on already-converted lines first mis-parsed a
  trailing "."; fixed and verified idempotent (a run over its own output changes nothing).
- Check against the audit: the rift-when-behind principle (map_ahead.md) now reads 8 named creators (5 after
  2026-11-30, 2 state a rank) + 12 Reddit commenters (3 threads, up to 7 from one), the audit's own figures.
- Grade movement (469 principles, old label -> new): 167 stay widely repeated, 28 widely -> some, 8 widely ->
  single source, 3 widely -> Reddit only; 21 some -> single, 11 some -> Reddit only; 16 single -> Reddit only.
  Widely repeated fell from 206 to 167; 30 principles now have no named creator.
- Added a "How to read the source lines" note at the top of each of the 10 group pages and removed the old
  "counts are independent authors / M from one thread / post-patch counts" wording.

## Fix 4: wrong facts and contradictions (scratch script fix4.py, exact-string edits, all 17 applied)
- enemy_comp.md: Siphon Bullets removed from the anti-heal list (checked: out/items.md has no healing reduction on it).
- economy_ahead_items.md: the "buy in 800 pieces so you can't drop it" add-on flagged (secured souls are spent first,
  macro.md Unsecured souls); "Spend before you fight" reason flagged the same way, plus "no power" = item stats only.
- Rift reward re-checked against macro.md line 245 (1,260 + 222 per minute after 12:00): economy_behind_even.md,
  map_ahead.md (3 places), map_objectives.md, mid_late_clock.md (the audit missed this one). Several "differs"
  became "matches" (first rift 1,482; ~247 each split six ways; ~4,000 at 25 min).
- Contradictions cross-referenced in both "Who disagrees" lines: waves late (map_objectives "From about 20 minutes"
  vs mid_late_clock "Keep the side waves pushed"); counter budget (economy_ahead_items "Budget about two slots" vs
  GuyWitaMustache / Eskay / Deathy); Dispel default vs "don't buy Dispel just to press" (any_state.md).
- Reason checks added (visible flag, not deletion): Guardian-vs-death arithmetic (economy_behind_even "Losing lane";
  checked macro.md: solo kill 687.5 at 7:00, 812.5 at 9:00, Guardian 1,375); "comeback creep souls sit in the bag"
  (only neutral souls are unsecured, macro.md lines 162/405).
- situations.md: spawn-vs-arrival note on the wave-timing line; Deathy's ~2,000 solo Walker moved to "matches";
  our own 248-of-300 behaviour statistic removed from the bare-recommendations list (belongs in stats/).

## Fix 2 follow-ups
- Parser: the author list now ends at the first top-level ". " (notes after it are not authors); "AVG and dew
  [tag1, tag2]" splits into two creators. Only change against the earlier run: "Play around your ultimate cycle"
  7 -> 8 named creators.
- enemy_comp.md anti-heal principle: heading reworded to team framing (the main source says "anti-heal on your
  team"); comment c:19ttnbrs5febm removed from its Reddit list (it only says Spirit Rend is a gun item). Now 15 named
  creators + 9 Reddit commenters (4 threads).

## Fix 3: new "For a live prompt" (playbook/situations.md)
- Rewritten from the recounted pages: header says it is opinion from videos, guides and Reddit and how to read the
  source lines; 9 buy lines keyed on what the state read shows; 3 play lines whose condition the read shows; 7 map
  lines in a block headed as unconfirmable; a "No sourced principle yet" list. Rejuvenator entry dropped.
- Facts used in reasons checked against out/items.md (Metal Skin 5 s, Disarming Hex 4.25 s, Spellbreaker 65% over
  175 / 9 s), economy_and_slots.md (9 + 3 flex, sale 50%), macro.md (respawn penalty vs enemy average, 38 s / 70 s,
  kill bounty, Guardian 1,375, rift 1,260 + 222/min after 12:00, capture 6 s / 18 s, 14 troopers). "Kills pay more
  when behind" is worded as a source claim (our page: a comeback bounty exists, formula unknown).
- Rest of situations.md: title, About, Counting rule, group-page grade table (from recount_sources.py json), index
  table rebuilt with the new figures and ordered by named creators, section 2 heading and counts, "What to distrust",
  rift history paragraph updated to macro.md's current reading.
- Trigger test (scratch triggers.py over data/screens/readings/state_reads.md; all 25 reads are one match, Celeste,
  behind from 15:49): weapon-heavy team line 12; spirit-heavy 0; an enemy marked fed 14; death panel on screen 15
  (22 counting panels carried from earlier reads); healer kit or big heal item 2 (the old "heals or lifesteals"
  trigger: 24); BEHIND 19 (play line 11 the same 19); AHEAD 0; 9+ items 6; souls in hand at or above a tier price
  9; richer than the enemy average from 10:00 1; clock 25:00+ 9. States with no sourced line: enemy resist shred
  24/25, enemy anti-heal 21/25, weapon-heavy and behind 7/25.
- Removed "What holds: dying usually loses the Guardian anyway" from economy_behind_even.md: it was this job's own
  inference, not a source's.

## Fix 5: coach wording
- coach/snapshot_prompt.md: prompt block rewritten as a short brief (three labelled blocks, three sentences of
  precedence, a loose answer shape); routing list, "Working notes", numbered rules and "Strong players' view (N
  authors)" removed; "What to load" and "Known limits" trimmed as human documentation.
- live/coach_live.py: only the opinion label text changed. Its LIVE_ADDENDUM still fixes the four-part output labels
  (**Read** / **Buy** / **Play** / **Can't see**); left as is (outside this job's scope).

## Fix 6: checks
- Dry run: `live/coach_live.py --hero Celeste --dry-run --replay data/screens/tab_124302_024.png` loads section "For
  a live prompt"; static context 117,585 chars (about 29k tokens); the opinion section is 9,503 chars (about 2.4k
  tokens). No API key set or read.
- Username grep over git ls-files: 1 left, in logs/2026-12-12_playbook_sources.md (outside scope).
