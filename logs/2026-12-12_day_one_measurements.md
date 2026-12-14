# Day-one measurements (2026-12-12)

_Moved here from AGENTS.md ("What exists and what we measured") on 2026-12-14, when the day-one pipeline it
describes (build_corpus side files, build_graph, check_claims, check_playbook, the training-data scripts and
analyze_builds) was deleted. The scripts and their outputs are in git history (last at commit 5c91d14). Kept as the
record of what was measured; `playbook/` cites the build-adherence result as `[build-adherence]`._

**Corpus** (`build_corpus.py`): 156 normal-mode shop items (≈17k tokens) and 45 playable heroes (≈700 tokens each,
≈31k total). A per-match prompt is all items plus the 12 heroes in the match plus a ≈1k-token state, ≈26k tokens,
and the static part caches.
- Internal names: item slot `Armor` = Vitality, `Tech` = Spirit. Tier 5 = Street Brawl legendaries (excluded).
- "Enhanced" and "Corrupted" item lines are **deltas** on base stats. Corrupted = the Broker's offer: a stronger
  item with a random per-match downside.
- Ability text lives in `localizations/english.json` under `{ability_key}_desc*` and `_t1/_t2/_t3_desc`.
  Tooltip-curated stats are in `ability-cards.json` / `item-cards.json`.

**Graph** (`build_graph.py`): ≈3,500 triples. Predicates: has_ability, applies (effect detection from stat keys,
partial), has_stat, cost/tier/slot, upgrades_into, grants_immunity (parsed from item text), removes,
cannot_activate_while, plus investment bonuses (souls spent per category -> bonus).
Every triple has `src` (`game_files@6913` or the wiki seed).

**Claim checker** (`check_claims.py`): Claude-as-labeler explained 2 real top-rank purchases (Infernus → Healbane,
Sinclair → Dispel Magic). 29 of 30 honest claims were SUPPORTED; the 1 UNSUPPORTED exposed a graph gap (no
"Healing" effect type). 6 of 6 planted false claims were CONTRADICTED with evidence. Closed-world predicates:
has_ability, cost, tier, slot, upgrades_into, grants_immunity. Open-world: applies, removes.
Dispel Magic also supports a rule ("removes all non-ultimate debuffs"), so a removal can be supported by rule
inference without being on the wiki list.

**Playbook check** (`check_playbook.py`): 10 heuristics from Midnight's "How to Itemize Correctly | Eternus
Deadlock Guide" (YouTube fg7HpLxL80A). 15 of 17 embedded numbers matched the game files exactly, e.g. the 4.8K
investment spike: weapon 18→46, vitality 20→38. The 2 misses are graph gaps: item cooldowns aren't stored as
has_stat, and slot counts aren't modeled. Sources also conflict on slots: the video says 9 base up to 12; a
SteamDB guide said 12 base plus 4 flex. Flag for review.

**Training data** (`build_examples.py`): 25 Eternus ranked matches → 4,568 labeled next-purchase examples
(≈15 per player, 152 distinct items). Volume: ≈1,400 Eternus (badge ≥111) ranked matches/week and ≈6,750 at
Ascendant+ (≥101), tracked by deadlock-api. That's ≈260k Eternus-only examples per week.
Caveats: the items list also contains ability unlocks (non-shop ids, skipped). Inventory reconstruction assumes an
upgrade consumes its component, and handles sold items.

**Build adherence** (`analyze_builds.py`): of 300 players, 171 had a fetchable build. 158 of those 171 are close
followers: median 100% of buys come from their build (counting components of build items), in-order score ≈0.91,
but they buy only ≈36% of what the build lists. **Builds are menus.** So the reactive decision worth learning is
which options a player picks given the enemies. The other 129 players had no fetchable build (Valve defaults or
deleted builds) and need separate treatment. Builds are fetched at their *current* version.
