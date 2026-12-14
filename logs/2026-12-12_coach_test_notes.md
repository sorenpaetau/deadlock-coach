# Coach notes: closed-book test over 12 Eternus cases (2026-12-12)

_Moved from `eval/` on 2026-12-14. The experiment files it names (`eval/cases/`, `eval/answers/`, `answers.json`,
`labels.json`, `make_cases.py`, `score.py`, `postmortem_v1_facts.*`) were deleted then and are in git history._

Knowledge used: `out/items.md`, the 12 advised heroes' `out/heroes/*.md`, `ontology/mechanics/*.md` (6 files),
`playbook/itemization.md`, `playbook/counter_buying.md`. Answers in `eval/answers/`, picks in `eval/answers.json`.
Overall confidence: 0 high, 2 medium (11, 12), the rest medium-low or low.

## Recurring gaps, ranked by how many cases they hurt

| # | gap | cases hurt | effect on the answer |
|---|---|---|---|
| 1 | **No per-hero build norms** (core items, which 4.8K spikes a hero skips, gun vs spirit vs tank identity) | 12/12 | Every pick between two "fine" items was a guess. `itemization.md` §3 says some heroes skip a spike but not which. |
| 2 | **Unspent souls are a guess** (snapshot lag up to 4:19; net worth definition undocumented; income rate per minute only via the 25-match baseline) | 12/12; 7 cases had owned items > snapshot net worth | Affordability decided pick 1 vs 2 in at least 5 cases (02, 03, 07, 09, 11). |
| 3 | **No counter advice for most heroes in these lobbies** (Billy, Venator, Holliday, Paige, Shiv, Pocket, Warden, Doorman, Rem, Sinclair, Violet, Baba, Celeste, Lady Geist, Wraith) | 11/12 | Counters had to be chosen from item text plus my own read of each enemy's damage type. |
| 4 | **Flex-slot state unknown** (walkers killed isn't in the case) | 5 cases (04, 07, 08, 10, 11) at 9-11 items | Decides "new item" vs "upgrade in place" vs "sell first". |
| 5 | **No enemy damage profile / what is killing me** (K/D/A only, no damage breakdown; no per-hero "mostly spirit / mostly gun" tag) | 9/12 | `counter_buying.md` §0's first rule ("counter what is actually killing you") can't be applied directly. |
| 6 | **Upgrade economics** (pay-the-difference is inferred; whether investment bonus counts the full upgrade price) | 8/12 (every upgrade pick) | Spike counting across upgrades is uncertain. |
| 7 | **Sell-and-replace rules** ("what replaces sold lane items", `itemization.md` Gaps) | 5 cases (04, 07, 08, 10, 11) | No standard swap; I defaulted to slot-free upgrades. |
| 8 | **Stacking: anti-heal across items/teammates, resist, debuff resist** | 6 cases (01, 02, 04, 07, 08, 10) | Can't tell whether a 2nd/4th anti-heal or a 2nd resist item is worth a slot. |
| 9 | **No rule for choosing between generic T2 weapon items** (Titanic Magazine vs Swift Striker vs Active Reload vs Fleetfoot) per gun | 3 cases (01, 03, 06) | Early-game picks are coin flips once the "hit 4.8K" logic is satisfied. |
| 10 | **Ahead/behind adjustments** ("how far behind is too far", "defensive when ahead?") | 4 cases (03, 04, 08, 11) | No rule for a 1/8 player vs a 37k carry or a fed lane winner. |
| 11 | Lane matchup unknown (early cases) | 3 cases (01, 03, 06) | `counter_buying.md` §2 is keyed on the lane opponent. |
| 12 | Which abilities are "movement-based" for Slowing Hex | 1 case (05), touched 09 | Can't count the "3-4 targets" the playbook asks for. |
| 13 | Hero-item interactions (Rapid Recharge vs Bashdown charges; protecting your own channel ult) | 2 cases (08, 09) | |

## What I used most

1. **`itemization.md` §3, the 4.8K investment table and the "vitality by ~18 min" rule.** The single most
   decisive fact: it produced the two medium-confidence answers (case 11: vitality 3,200 at 26 min; case 12:
   2,400 at 17 min) and the weapon-spike logic in 01, 03, 06.
2. **`out/items.md` cost, tier and "Upgrades from".** Used in every case for the souls estimate and for
   slot-free upgrades (Point Blank, Tankbuster, Superior Duration/Cooldown, Rapid Recharge, etc.).
3. **`itemization.md` §6-7 (flat items fall off; sell order).** Drove "upgrade Mystic Burst / Close Quarters /
   Monster Rounds" in 02, 06, 07, 08, 09, 10, 12.
4. **`counter_buying.md` §0 (roles, fed-weighting), §4 (Spirit Resilience go-to), §6 (anti-heal), §7 (fed carry:
   Metal Skin).** Spirit Resilience appears in 5 answers.
5. **`economy_and_slots.md`** (9 base + 3 flex, upgrade tree). Needed for every slot check.
6. `itemization.md` §2 Eternus net-worth curve: the only way to extrapolate stale snapshots.

## Used rarely or never

- `damage_and_stacking.md`: only to note that resist stacking is unknown. Headshot multipliers, falloff, barrier
  decay never mattered.
- `channels_and_interrupts.md`: one caveat (Silence Wave vs Seven's Storm Cloud) and one gap (case 09). None of the
  12 decisions turned on it.
- `effects.md`: used as a lookup for enemy CC lists (cases 01, 07). Its big tables were not needed in detail.
- `removal_and_immunity.md`: only for Unstoppable vs Silence/Curse/hex (cases 05, 07, 11). Dispel Magic's
  exception list never came up.
- `healing_and_antiheal.md`: the anti-heal table and the "stacking unknown" note; the "who heals" tables were
  useful to name enemy sustain.
- Hero files: only the advised hero's file was needed. Enemy kits came from `effects.md` instead.
- Never needed: Corrupted/Enhanced lines, level-up thresholds, Street Brawl notes, CC diminishing returns,
  `playbook` "where sources disagree" sections.

## What would raise accuracy most (in order)

1. A per-hero core-build table (even 4-6 items per hero, from the deadlock-api builds already fetched, or a
   frequency table from the 25 Eternus matches).
2. Unspent souls in the case (or at least a per-minute income estimate per player, and walkers killed for flex
   slots).
3. Per-hero damage-profile tags (gun / spirit / melee share) and counter notes for the ~30 uncovered heroes.
4. A sell-and-replace rule set for 20-25 min.
5. Stacking rules for anti-heal and resists.
