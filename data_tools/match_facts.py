"""Post-match facts for one player: code computes the numbers, an LLM explains them later.

Usage:
  python match_facts.py <match.json> --hero <HeroName> [--out <file.md>]
                        [--builds <dir>] [--assets <dir>] [--structured <dir>] [--screens <readings dir>]

<match.json> is the raw response of deadlock-api `/v1/matches/{match_id}/metadata` (top-level `match_info`,
`hero_build_ids`). Players are identified by hero name only: no player names or account ids are printed.
Builds are read from <builds>/<build_id>.json (`/v1/builds/{hero_id}/{build_id}`, current version, not the
version at match time). Effects and their answers come from ontology/structured/ (query.py). Standard
library only.
"""
import argparse, glob, json, os, re, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("match")
ap.add_argument("--hero", required=True)
ap.add_argument("--out")
ap.add_argument("--builds", default=os.path.join(ROOT, "data", "matches", "builds"))
ap.add_argument("--assets", default=os.path.join(ROOT, "data", "api_assets"))
ap.add_argument("--structured", default=os.path.join(ROOT, "ontology", "structured"))
ap.add_argument("--screens", help="data/screens/readings dir; adds the screen-vs-record section")
A = ap.parse_args()

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

raw = load(A.match)
M = raw["match_info"]
HERO = {int(h["id"]): h["name"] for h in load(os.path.join(A.assets, "heroes.json"))}
ITEMS = {int(i["id"]): i for i in load(os.path.join(A.assets, "items.json"))}
BY_CLASS = {i["class_name"]: i for i in ITEMS.values()}
COMP = {iid: [int(BY_CLASS[c]["id"]) for c in (i.get("component_items") or []) if c in BY_CLASS]
        for iid, i in ITEMS.items()}
SHOP_NAME_TO_ID = {i["name"]: iid for iid, i in ITEMS.items() if i["type"] == "upgrade"}

def is_shop(iid): return ITEMS.get(iid, {}).get("type") == "upgrade"
def is_ability(iid): return ITEMS.get(iid, {}).get("type") == "ability"
def iname(iid): return ITEMS.get(iid, {}).get("name", f"id{iid}")
def icost(iid):
    try: return int(ITEMS[iid].get("cost") or 0)
    except (KeyError, ValueError): return 0
def itier(iid):
    try: return int(ITEMS[iid].get("item_tier") or 0)
    except (KeyError, ValueError): return 0
def mmss(t):
    t = int(round(t)); return f"{t // 60}:{t % 60:02d}"
def src_name(cls):
    i = BY_CLASS.get(cls)
    return i["name"] if i and not i["name"].startswith(("citadel_", "upgrade_", "ability_")) else cls

PLAYERS = sorted(M["players"], key=lambda p: (p["team"], p["player_slot"]))
SLOT = {p["player_slot"]: p for p in PLAYERS}
HN = {p["player_slot"]: HERO.get(p["hero_id"], f"hero{p['hero_id']}") for p in PLAYERS}
focus = [p for p in PLAYERS if HN[p["player_slot"]].lower() == A.hero.lower()]
if not focus:
    sys.exit(f"hero {A.hero!r} not in match; heroes: {sorted(HN.values())}")
F = focus[0]; FS = F["player_slot"]; FT = F["team"]
ALLIES = [p for p in PLAYERS if p["team"] == FT]
ENEMIES = [p for p in PLAYERS if p["team"] != FT]
DUR = M["duration_s"]

def buys(p):
    return sorted(p.get("items") or [], key=lambda x: x["game_time_s"])

def shop_buys(p):
    return [b for b in buys(p) if is_shop(b["item_id"])]

def inventory(p, t):
    """Shop items owned at time t (same rules as build_examples.py: bought <= t, not sold <= t,
    components consumed by an owned upgrade)."""
    owned = [b["item_id"] for b in shop_buys(p) if b["game_time_s"] <= t
             and not (b["sold_time_s"] and b["sold_time_s"] <= t)]
    consumed = set()
    for i in owned:
        consumed.update(COMP.get(i, []))
    return [i for i in owned if i not in consumed]

def stat_at(p, key, t):
    """Linear interpolation of a cumulative stats series (0 at t=0)."""
    pts = [(0, 0)] + [(s["time_stamp_s"], s.get(key, 0) or 0) for s in p.get("stats") or []]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return v0 if t1 == t0 else v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return pts[-1][1]

def first_owned(p, iid):
    ts = [b["game_time_s"] for b in shop_buys(p) if b["item_id"] == iid]
    return min(ts) if ts else None

def gone(p, b):
    """How a bought item left the inventory: '' (kept), 'upgraded into X m:ss' or 'sold m:ss'. The record sets
    `sold_time_s` both when an item is sold and when an upgrade consumes it; an upgrade that lists this item as a
    component, bought within 2 s of that time, is read as the upgrade (agrees with `flags & 1` on 361 of 362
    sell entries checked in 6 matches, see data_tools/REDTEAM.md)."""
    st = b.get("sold_time_s")
    if not st:
        return ""
    up = [x for x in shop_buys(p) if abs(x["game_time_s"] - st) <= 2 and b["item_id"] in COMP.get(x["item_id"], [])]
    return f"upgraded into {iname(up[0]['item_id'])} {mmss(st)}" if up else f"sold {mmss(st)}"

out = []
w = out.append

# ---------------------------------------------------------------- header, result, roster
tk = Counter(); tnw = Counter()
for p in PLAYERS:
    tk[p["team"]] += p.get("kills", 0); tnw[p["team"]] += p.get("net_worth", 0)
won = M.get("winning_team") == FT
w(f"# Match {M['match_id']}: facts for {HN[FS]}\n")
w(f"Source: deadlock-api `/v1/matches/{M['match_id']}/metadata` (raw response: `{os.path.basename(A.match)}`). "
  "Generated by `data_tools/match_facts.py`. Numbers only; no advice. Players are named by hero.\n")
w("## Result\n")
w(f"- Duration {mmss(DUR)}. {HN[FS]}'s team (team {FT}) **{'won' if won else 'lost'}**.")
for t in sorted(tk):
    tag = "own team" if t == FT else "enemy team"
    w(f"- Team {t} ({tag}): kills {tk[t]}, final net worth {tnw[t]:,}.")
for p in PLAYERS:
    if p.get("abandon_match_time_s"):
        w(f"- {HN[p['player_slot']]} ({'own' if p['team'] == FT else 'enemy'} team) left the match at "
          f"{mmss(p['abandon_match_time_s'])} (`abandon_match_time_s`); that team played a player short after it.")
w("")

def last_stat(p, k):
    s = p.get("stats") or []
    return s[-1].get(k, 0) if s else 0

w("## Roster\n")
w("Damage dealt / taken = hero damage only (`stats[-1].player_damage`, `player_damage_taken`); healing = "
  "`player_healing` (all healing done, self included).\n")
w("| team | hero | lane | net worth | K/D/A | hero dmg dealt | hero dmg taken | healing | last hits | denies | level |")
w("|---|---|---|---|---|---|---|---|---|---|---|")
for p in PLAYERS:
    tag = ("own" if p["team"] == FT else "enemy") + (" (focus)" if p is F else "")
    w(f"| {tag} | {HN[p['player_slot']]} | {p.get('assigned_lane')} | {p.get('net_worth', 0):,} | "
      f"{p.get('kills')}/{p.get('deaths')}/{p.get('assists')} | {last_stat(p, 'player_damage'):,} | "
      f"{last_stat(p, 'player_damage_taken'):,} | {last_stat(p, 'player_healing'):,} | {p.get('last_hits')} | "
      f"{p.get('denies')} | {p.get('level')} |")
w("")

# ---------------------------------------------------------------- focus: purchases + build
w(f"## {HN[FS]}: purchases\n")
build = None
bid = (raw.get("hero_build_ids") or {}).get(str(F.get("account_id")))
build_items = set()
build_why = ""
if bid:
    bp = os.path.join(A.builds, f"{bid}.json")
    if not os.path.exists(bp):
        build_why = f"not fetched: no `{bid}.json` in the builds folder"
    else:
        b = load(bp)
        # Some ids in hero_build_ids (seen: small ids like 1001, 1020) fetch a build for another hero; skip those.
        if isinstance(b, dict) and "hero_build" in b and b["hero_build"].get("hero_id") in (None, F["hero_id"]):
            build = b["hero_build"]
            for cat in build["details"].get("mod_categories") or []:
                for mod in cat.get("mods") or []:
                    build_items.add(mod["ability_id"])
        else:
            build_why = ("the saved file is a not-found response or a build for another hero (small ids such as "
                         "1001 behave like this; likely a Valve default build)")
# items in the build plus their components ("counting components of build items", as analyze_builds.py)
build_with_comp = set(build_items)
stack = list(build_items)
while stack:
    for c in COMP.get(stack.pop(), []):
        if c not in build_with_comp:
            build_with_comp.add(c); stack.append(c)
if build:
    w(f"Build loaded at match start: **{build.get('name')}** (version {build.get('version')}, fetched at its "
      f"current version, which may differ from the version used in the match). It lists {len(build_items)} "
      "shop items. `in build`: yes = listed, comp = a component of a listed item, no = neither.\n")
elif bid:
    w(f"The record has a starting build id ({bid}), but the build was not loaded: {build_why}. "
      "`in build` is blank.\n")
elif not raw.get("hero_build_ids"):
    w("This response carries no build ids for any player (`hero_build_ids` is empty). That does not mean no "
      "build was used: for two matches checked, the bulk endpoint `/v1/matches/metadata` had a `hero_build_id` "
      "for every player while this endpoint had none. `in build` is blank.\n")
else:
    w("The record has no starting build id for this player. `in build` is blank.\n")
w("| time | item | tier | cost | sold or upgraded | in build |")
w("|---|---|---|---|---|---|")
for b in shop_buys(F):
    i = b["item_id"]
    inb = "" if not build else ("yes" if i in build_items else "comp" if i in build_with_comp else "no")
    w(f"| {mmss(b['game_time_s'])} | {iname(i)} | T{itier(i)} | {icost(i):,} | {gone(F, b)} | {inb} |")
if build:
    n = len(shop_buys(F)); y = sum(1 for b in shop_buys(F) if b["item_id"] in build_with_comp)
    w(f"\n{y} of {n} purchases are in the build (counting components). "
      f"Build items never bought: {', '.join(sorted(iname(i) for i in build_items if i not in {b['item_id'] for b in shop_buys(F)})) or 'none'}.")
w("")

# ---------------------------------------------------------------- net worth snapshots
times = [s["time_stamp_s"] for s in F.get("stats") or []]
lane_opp = [e for e in ENEMIES if e.get("assigned_lane") == F.get("assigned_lane")]
w(f"## {HN[FS]}: net worth at each stats sample\n")
w(f"Sample times are the record's own (`stats[].time_stamp_s`): {', '.join(mmss(t) for t in times)}. "
  f"Lane opponents (same `assigned_lane` {F.get('assigned_lane')}): "
  f"{', '.join(HN[e['player_slot']] for e in lane_opp) or 'none found'}. Diff = focus minus enemy.\n")
w("| time | " + HN[FS] + " | " + " | ".join(f"{HN[e['player_slot']]}{' (lane)' if e in lane_opp else ''}" for e in ENEMIES) + " |")
w("|---|---|" + "---|" * len(ENEMIES))
for t in times:
    me = stat_at(F, "net_worth", t)
    cells = []
    for e in ENEMIES:
        v = stat_at(e, "net_worth", t)
        cells.append(f"{v:,.0f} ({me - v:+,.0f})")
    w(f"| {mmss(t)} | {me:,.0f} | " + " | ".join(cells) + " |")
w("")

# ---------------------------------------------------------------- soul sources
SRC = [("lane creeps", ["gold_lane_creep", "gold_lane_creep_orbs"]),
       ("neutrals", ["gold_neutral_creep", "gold_neutral_creep_orbs"]),
       ("hero kills", ["gold_player", "gold_player_orbs"]),
       ("bosses/objectives", ["gold_boss", "gold_boss_orb"]),
       ("treasure", ["gold_treasure"]),
       # meaning not documented; over 72 players it tracks the player's own denies (r 0.79), not the lane
       # opponents' denies (r -0.18), so it is not "souls lost to enemy denies"
       ("`gold_denied` (meaning unclear, follows own denies)", ["gold_denied"]),
       ("lost on death", ["gold_death_loss"])]
w(f"## {HN[FS]}: soul sources vs own-team average\n")
w("Cumulative souls by source at each sample (`stats[]` fields; each source = the `gold_*` field plus its "
  "`_orbs` field where one exists). Format: focus / own-team average (all 6, focus included). "
  "Also lane creep last hits vs `possible_creeps`.\n")
w("| time | " + " | ".join(n for n, _ in SRC) + " | creep kills / possible |")
w("|---|" + "---|" * (len(SRC) + 1))
for idx, t in enumerate(times):
    def val(p, keys):
        s = (p.get("stats") or [])
        s = s[idx] if idx < len(s) else s[-1]
        return sum(s.get(k, 0) or 0 for k in keys)
    cells = []
    for n, keys in SRC:
        avg = sum(val(a, keys) for a in ALLIES) / len(ALLIES)
        cells.append(f"{val(F, keys):,} / {avg:,.0f}")
    s = F["stats"][idx]
    w(f"| {mmss(t)} | " + " | ".join(cells) + f" | {s.get('creep_kills', 0)} / {s.get('possible_creeps', 0)} |")
w("")

# ---------------------------------------------------------------- ability order
w(f"## {HN[FS]}: ability order\n")
w("From ability entries in `players[].items` (`upgrade_info >> 16`: 1 = unlock, 3/7/15 = upgrade 1/2/3).\n")
steps = {1: "unlock", 3: "T1", 7: "T2", 15: "T3"}
ab = [f"{mmss(b['game_time_s'])} {iname(b['item_id'])} {steps.get(b['upgrade_info'] >> 16, '?' + str(b['upgrade_info'] >> 16))}"
      for b in buys(F) if is_ability(b["item_id"])]
w("; ".join(ab) if ab else "(none in record)")
w("")

# ---------------------------------------------------------------- damage matrix helpers
DM = M.get("damage_matrix") or {}
ST = DM.get("sample_time_s") or []
SD = DM.get("source_details") or {}
GROUPS = {"Bullet", "Ability", "Melee", "Misc", "UnknownAbility"}

def dm_series(stat_type, target=None, dealer=None):
    """Yield (dealer_slot, target_slot, source_name, series aligned to ST) for one stat_type."""
    n = len(ST)
    for d in DM.get("damage_dealers") or []:
        if dealer is not None and d["dealer_player_slot"] != dealer:
            continue
        for s in d["damage_sources"]:
            k = s["source_details_index"]
            if SD["stat_type"][k] != stat_type:
                continue
            for tp in s["damage_to_players"]:
                if target is not None and tp["target_player_slot"] != target:
                    continue
                arr = tp["damage"]
                full = [0] * (n - len(arr)) + list(arr)
                yield d["dealer_player_slot"], tp["target_player_slot"], SD["source_name"][k], full

def at_sample(series, t):
    """Cumulative value at the last sample <= t."""
    v = 0
    for st, x in zip(ST, series):
        if st <= t: v = x
    return v

# ---------------------------------------------------------------- deaths
w(f"## {HN[FS]}: deaths\n")
w("Granularity: each death in `death_details` has one `killer_player_slot` (a single killer, no assisters), "
  "`time_to_kill_s` and positions. Who else contributed is only available from the damage matrix's lethal "
  "damage (`stat_type` 4), which is cumulative per sample interval (samples at "
  f"{', '.join(mmss(t) for t in ST)}), so 'lethal damage in window' sums every death of {HN[FS]} in that "
  "interval. Net worth at death time is linearly interpolated between stats samples; before the first sample "
  "it is interpolated from 0 at 0:00 although players start with souls, so those values (marked `~`) are too "
  "low.\n")
lethal = defaultdict(lambda: [0] * len(ST))
for dl, tg, name, ser in dm_series(4, target=FS):
    if name in GROUPS or dl not in SLOT or SLOT[dl]["team"] == FT:
        continue
    lethal[dl] = [a + b for a, b in zip(lethal[dl], ser)]
deaths = F.get("death_details") or []
w("| # | time | killer | time to kill | NW focus | NW killer | gap (focus-killer) | killer buys in prior 3 min | focus last buy before | lethal dmg in sample window, by enemy |")
w("|---|---|---|---|---|---|---|---|---|---|")
for n, d in enumerate(deaths, 1):
    t = d["game_time_s"]; ks = d.get("killer_player_slot")
    k = SLOT.get(ks)
    me = stat_at(F, "net_worth", t)
    kn = stat_at(k, "net_worth", t) if k else None
    kb = [f"{iname(b['item_id'])} ({mmss(b['game_time_s'])})" for b in shop_buys(k)
          if t - 180 <= b["game_time_s"] <= t] if k else []
    mine = [b for b in shop_buys(F) if b["game_time_s"] <= t]
    lb = f"{iname(mine[-1]['item_id'])} ({mmss(mine[-1]['game_time_s'])})" if mine else "-"
    # window index: first sample >= t
    wi = next((i for i, st in enumerate(ST) if st >= t), len(ST) - 1)
    lo = ST[wi - 1] if wi > 0 else 0
    con = []
    for dl, ser in lethal.items():
        v = ser[wi] - (ser[wi - 1] if wi > 0 else 0)
        if v > 0: con.append((v, HN[dl]))
    con = ", ".join(f"{h} {v:,}" for v, h in sorted(con, reverse=True))
    killer = HN.get(ks, f"non-hero (slot {ks})") if k else f"non-hero/unknown (slot {ks})"
    ttk = d.get("time_to_kill_s")
    ttk = "n/a" if ttk is None or ttk < 0 else f"{ttk:.1f}s"  # the record uses -1 when it has no value
    est = "~" if times and t < times[0] else ""
    w(f"| {n} | {mmss(t)} | {killer} | {ttk} | {est}{me:,.0f} | "
      f"{'' if kn is None else f'{est}{kn:,.0f}'} | {'' if kn is None else f'{est}{me - kn:+,.0f}'} | "
      f"{', '.join(kb) or '-'} | {lb} | {mmss(lo)}-{mmss(ST[wi])}: {con or '-'} |")
if not deaths:
    w("| - | no deaths recorded | | | | | | | | |")
w("")

# ---------------------------------------------------------------- damage taken by enemy
w(f"## {HN[FS]}: damage taken, by enemy\n")
w("From `damage_matrix` (`stat_type` 0), end-of-match cumulative totals. The record gives damage per "
  "(dealer hero, target hero, source), where source is either a group (Bullet / Ability / Melee / Misc / "
  "UnknownAbility) or the specific ability, weapon or item class name; both views are shown and they are "
  "not added together. Per-interval values are in the third table.\n")
grp = defaultdict(Counter); spec = defaultdict(Counter); win = defaultdict(lambda: [0] * len(ST))
for dl, tg, name, ser in dm_series(0, target=FS):
    if dl not in SLOT or SLOT[dl]["team"] == FT:
        continue
    if name in GROUPS:
        grp[dl][name] += ser[-1]
        win[dl] = [a + b for a, b in zip(win[dl], ser)]
    else:
        spec[dl][src_name(name)] += ser[-1]
gnames = ["Bullet", "Ability", "Melee", "Misc", "UnknownAbility"]
w("| enemy | total | " + " | ".join(gnames) + " |")
w("|---|---|" + "---|" * len(gnames))
for e in sorted(ENEMIES, key=lambda e: -sum(grp[e["player_slot"]].values())):
    g = grp[e["player_slot"]]
    w(f"| {HN[e['player_slot']]} | {sum(g.values()):,} | " + " | ".join(f"{g[x]:,}" for x in gnames) + " |")
tot_dm = sum(sum(g.values()) for g in grp.values())
w(f"\nCheck: these group totals sum to {tot_dm:,}; the stats series says `player_damage_taken` = "
  f"{last_stat(F, 'player_damage_taken'):,}"
  + (" (they agree)." if tot_dm == last_stat(F, 'player_damage_taken') else
     " (the API docs say they should agree; the difference is not explained)."))
w("\nTop specific sources per enemy:\n")
for e in ENEMIES:
    s = spec[e["player_slot"]]
    if s:
        w(f"- {HN[e['player_slot']]}: " + ", ".join(f"{k} {v:,}" for k, v in s.most_common(6)))
w("\nDamage taken per sample interval (group sources summed):\n")
w("| enemy | " + " | ".join(f"to {mmss(t)}" for t in ST) + " |")
w("|---|" + "---|" * len(ST))
for e in ENEMIES:
    ser = win[e["player_slot"]]
    w(f"| {HN[e['player_slot']]} | " + " | ".join(f"{b - a:,}" for a, b in zip([0] + ser[:-1], ser)) + " |")
cc = defaultdict(Counter)
for dl, tg, name, ser in dm_series(6, target=FS):
    if dl in SLOT and SLOT[dl]["team"] != FT:
        cc[HN[dl]][name.replace("Citadel_Graph_CrowdControl_", "")] += ser[-1]
if cc:
    w("\nCrowd control received (`stat_type` 6, seconds, end-of-match totals):\n")
    for h, c in cc.items():
        w(f"- {h}: " + ", ".join(f"{k} {v / 1000:.1f}s" for k, v in c.most_common()))
w("")

# ---------------------------------------------------------------- enemy purchase timelines
w("## Enemy purchase timelines\n")
w("Grouped in 5-minute windows. **Bold** = tier 3 or 4. `(sold m:ss)` or `(upgraded into X m:ss)` where it "
  "left the inventory.\n")
for e in ENEMIES:
    w(f"### {HN[e['player_slot']]} (final net worth {e.get('net_worth', 0):,})\n")
    bucket = defaultdict(list)
    for b in shop_buys(e):
        i = b["item_id"]; t = b["game_time_s"]
        s = f"{iname(i)} {mmss(t)}"
        if itier(i) >= 3: s = f"**{s}**"
        if b["sold_time_s"]: s += f" ({gone(e, b)})"
        bucket[t // 300].append(s)
    for k in sorted(bucket):
        w(f"- {k * 5}-{k * 5 + 5} min: " + ", ".join(bucket[k]))
    w("")

# ---------------------------------------------------------------- counter-item check
# Effects and their answers come from ontology/structured/ through its query.py interface (effects_table,
# answers_for_hero_rows, answers_for_effect_rows, slots). Only debuffs and crowd control on enemies are checked.
sys.path.insert(0, ROOT)
from ontology.structured import query as Q  # noqa: E402
Q.load(A.structured)
Q_KIND = {e["name"].lower(): e["props"]["kind"] for e in Q.entities.values() if e["type"] == "effect"}
MODE_RANK = {m: i for i, m in enumerate(Q.MODES)}

def answer(row):
    """A query.py answer row -> [(mode, verb, item)]; non-item answers and counter-stat links give []."""
    if row["answer_kind"] != "item" or row["predicate"] == "applies":
        return []
    verb = "does not block" if row["predicate"] == "does_not_block" else row["predicate"]
    if row["rule"] and verb == "reduces":
        verb = "shortens"        # debuff-resist rule: shorter duration
    return [(row["how"], verb, row["answer"])]

def hero_answers(hero):
    """{(ability, tier, effect): [(mode, verb, item)]} from answers_for_hero_rows, and the ultimate's name."""
    out = {}
    for row in Q.answers_for_hero_rows(hero):
        if row["fact_target"] != "enemy":
            continue
        out.setdefault((row["ability"], row["fact_tier"], row["fact_effect"]), [])
        if row["how"] != Q.NO_SHOP:
            out[row["ability"], row["fact_tier"], row["fact_effect"]] += answer(row)
    hid = next(e for e, x in Q.entities.items() if x["type"] == "hero" and x["name"] == hero)
    ult = next((Q.entities[s["o"]]["name"] for s in Q.slots.values()
                if s["s"] == hid and s["q"]["is_ultimate"]), None)
    return out, ult

w("## Counter-item check (facts only)\n")
w("Effect sources: debuffs and crowd control on enemies in `ontology/structured/` (`query.effects_table()`, "
  "the same rows as `ontology/mechanics/effects.md`) applied by one of the six enemy heroes (hero abilities, "
  "any tier, whether or not the upgrade was taken) or by an item an enemy bought (with the first purchase "
  "time). Answers: shop items that block, remove, reduce or shorten it, from `query.answers_for_hero_rows()` / "
  "`answers_for_effect_rows()`, with the strongest evidence mode over the sources (confirmed, confirmed (wiki), "
  "by rule, inferred) and '(not all sources)' when an item answers only some of them; rules that exclude "
  "ultimates are already left out for ultimate sources. 'does not block (wiki)' / 'not removed (wiki)' are "
  f"wiki exceptions. Last column: which listed items {HN[FS]} bought, first purchase time, and whether it was "
  f"later sold or upgraded (the match ended at {mmss(DUR)}; an answer bought late or sold soon after was "
  "not an answer for most of the match). Conditions on answers (e.g. Cheat Death cleanses only when it "
  "triggers on lethal damage) are not shown here.\n")
enemy_heroes = {HN[e["player_slot"]]: e for e in ENEMIES}
enemy_item_first = {}
for e in ENEMIES:
    for b in shop_buys(e):
        nm = iname(b["item_id"])
        key = (nm, HN[e["player_slot"]])
        enemy_item_first[key] = min(enemy_item_first.get(key, 1e9), b["game_time_s"])
found = defaultdict(list)   # effect -> [(source description, [(mode, verb, item)])]
hero_ans = {h: hero_answers(h) for h in sorted(enemy_heroes)}
for r in Q.effects_table():
    if r["target"] != "enemy" or Q_KIND.get(r["effect"]) not in ("debuff", "crowd_control"):
        continue
    eff = r["effect"]
    if r["ability"] and r["source"] in enemy_heroes:
        blocks, ult = hero_ans[r["source"]]
        desc = f"{r['source']}: {r['ability']}" + (f" T{r['tier']}" if r["tier"] else "") + (
            " (ult)" if r["ability"] == ult else "")
        found[eff].append((desc, blocks.get((r["ability"], r["tier"], eff), [])))
    elif not r["ability"]:
        for (nm, h), t in sorted(enemy_item_first.items(), key=lambda x: x[1]):
            if nm == r["source"]:
                ans = [a for row in Q.answers_for_effect_rows(eff, nm) for a in answer(row)]
                found[eff].append((f"{h}: {nm} item (bought {mmss(t)})", ans))
focus_first, focus_fate = {}, {}
for b in shop_buys(F):
    focus_first.setdefault(iname(b["item_id"]), b["game_time_s"])
for nm in focus_first:
    copies = [b for b in shop_buys(F) if iname(b["item_id"]) == nm]
    focus_fate[nm] = "" if any(not b["sold_time_s"] for b in copies) else gone(F, copies[-1])
VERB_ORDER = ["blocks", "removes", "reduces", "shortens", "does not block", "removes (not removed, wiki)"]
w("| effect | enemy sources | answers (shop items, evidence) | owned by " + HN[FS] + " (first bought) |")
w("|---|---|---|---|")
for eff, srcs in found.items():
    seen = []
    for s in srcs:
        if s[0] not in [x[0] for x in seen]:
            seen.append(s)
    best, hits = {}, defaultdict(set)   # (verb, item) -> best mode; (verb, item) -> sources answered
    for desc, ans in seen:
        # Wiki rows naming an ability are scoped to one effect in query.py (Metal Skin blocks Fixation's bullet
        # bonus, not its slow), so no filtering is needed here.
        for mode, verb, item in ans:
            if mode == "not removed (wiki)":
                verb = "removes (not removed, wiki)"
            k = (verb, item)
            if k not in best or MODE_RANK[mode] < MODE_RANK[best[k]]:
                best[k] = mode
            hits[k].add(desc)
    if not best:
        w(f"| {eff} | {'; '.join(d for d, _ in seen)} | no item answer listed | - |"); continue
    listed, owned = [], []
    for verb in VERB_ORDER + sorted({v for v, _ in best} - set(VERB_ORDER)):
        its = sorted((i for v, i in best if v == verb), key=lambda i: (MODE_RANK[best[verb, i]], i))
        if not its:
            continue
        cells = []
        for i in its:
            some = "" if len(hits[verb, i]) == len(seen) else ", not all sources"
            mode = "" if verb.startswith(("does not", "removes (not")) else f" ({best[verb, i]}{some})"
            cells.append(i + mode)
        listed.append(f"{verb}: {', '.join(cells)}")
        for i in its:
            if i in focus_first and not verb.startswith(("does not", "removes (not")):
                entry = f"{i} ({mmss(focus_first[i])}" + (f", {focus_fate[i]}" if focus_fate[i] else "") + ")"
                if entry not in owned:
                    owned.append(entry)
    w(f"| {eff} | {'; '.join(d for d, _ in seen)} | {'; '.join(listed)} | {', '.join(owned) or 'none'} |")
w("")

# ---------------------------------------------------------------- objectives
OBJ = {0: "Patron (Core)", 1: "Guardian lane 1", 2: "Guardian lane 2", 3: "Guardian lane 3", 4: "Guardian lane 4",
       5: "Walker lane 1", 6: "Walker lane 2", 7: "Walker lane 3", 8: "Walker lane 4", 9: "Patron (Titan)",
       10: "Shrine 1", 11: "Shrine 2", 12: "Base Guardian lane 1", 13: "Base Guardian lane 2",
       14: "Base Guardian lane 3", 15: "Base Guardian lane 4"}
ev = []
for o in M.get("objectives") or []:
    if o.get("destroyed_time_s"):
        owner = o["team"]
        ev.append((o["destroyed_time_s"], f"team {1 - owner} destroyed team {owner}'s {OBJ.get(o['team_objective_id'], o['team_objective_id'])}"
                   + (" (own objective lost)" if owner == FT else " (enemy objective taken)")))
for mb in M.get("mid_boss") or []:
    ev.append((mb["destroyed_time_s"], f"Mid boss killed by team {mb.get('team_killed')}, Rejuvenator claimed by team {mb.get('team_claimed')}"))
w("## Objective timeline\n")
w("From `objectives` (`team` = the owning team; lane numbers as in the record, mapping of "
  "`team_objective_id` taken from the bulk endpoint's names) and `mid_boss`.\n")
for t, s in sorted(ev):
    w(f"- {mmss(t)} {s}")
w("")

# ---------------------------------------------------------------- screen reading comparison
if A.screens:
    w("## Screen reading vs match record\n")
    # Every frame in the folder is assumed to be this match (the OCR'd match id is often garbled).
    # A clock that disagrees by > 30 s with the capture time (median offset) is replaced by the capture estimate.
    def secs(hms):
        h, m, s = (int(x) for x in hms.split(":")); return h * 3600 + m * 60 + s
    raw_frames = []
    for f in sorted(glob.glob(os.path.join(A.screens, "tab_*.json"))):
        d = load(f)
        c = (d.get("clock") or {}).get("value")
        if not c:
            continue
        mm, ss = c.split(":")
        raw_frames.append((int(mm) * 60 + int(ss), secs(d["captured"]), d))
    offs = sorted(cap - t for t, cap, _ in raw_frames)
    off = offs[len(offs) // 2] if offs else 0
    frames, fixed = [], []
    for t, cap, d in raw_frames:
        if abs((cap - off) - t) > 30:
            fixed.append(f"{d.get('file')} clock read {mmss(t)}, capture time implies {mmss(cap - off)}")
            t = cap - off
        frames.append((t, d))
    by_hero = {HN[p["player_slot"]]: p for p in PLAYERS}
    match_c = miss_c = extra_c = unk_c = 0
    kinds = Counter(); souls = []
    rows_out = []
    for t, d in frames:
        fm = fx = fmi = fu = 0
        for rp in d.get("players") or []:
            hero = (rp.get("hero") or {}).get("value")
            p = by_hero.get(hero)
            if not p:
                kinds["hero not matched to record"] += 1; continue
            it = rp.get("items") or {}
            seen = it.get("value") or []; low = set(it.get("low_confidence") or [])
            rec = Counter(iname(i) for i in inventory(p, t))
            got = Counter(x for x in seen if x not in low)
            fu += len([x for x in seen if x in low])
            both = rec & got
            fm += sum(both.values())
            for x in (got - rec).elements():
                fx += 1
                iid = SHOP_NAME_TO_ID.get(x)
                ever = [b for b in shop_buys(p) if iname(b["item_id"]) == x]
                if ever and min(b["game_time_s"] for b in ever) > t:
                    kinds["reader shows an item the record has bought later (clock or timing)"] += 1
                elif ever:
                    kinds["reader shows an item the record says was sold or consumed by an upgrade"] += 1
                else:
                    kinds["reader shows an item the player never bought (icon misread)"] += 1
            for x in (rec - got).elements():
                fmi += 1
                ever = [b["game_time_s"] for b in shop_buys(p) if iname(b["item_id"]) == x]
                if ever and t - min(ever) <= 20:
                    kinds["record item bought within 20 s before the frame, not on the board"] += 1
                elif x in low or x in seen:
                    kinds["record item shown only as low-confidence"] += 1
                else:
                    kinds["record item missing from the reading"] += 1
            sv = (rp.get("souls") or {}).get("value")
            # The record has no sample before the first one (3:00) and stat_at starts at 0, but the scoreboard
            # starts at the 600 starting souls: compare only from the first sample on.
            first_s = (p.get("stats") or [{}])[0].get("time_stamp_s", 0)
            if sv and t >= first_s:
                souls.append((sv, stat_at(p, "net_worth", t), t, hero))
        match_c += fm; extra_c += fx; miss_c += fmi; unk_c += fu
        rows_out.append(f"| {mmss(t)} | {d.get('file')} | {fm} | {fmi} | {fx} | {fu} |")
    w(f"{len(frames)} scoreboard frames with a readable game clock. Record inventory at the frame's clock "
      "(same rules as build_examples.py). Unknown = items the reader flagged low-confidence (not counted as "
      "match or mismatch). Reader item names come from the same deadlock-api item list as the record's.\n")
    if fixed:
        w("Clock corrections: " + "; ".join(fixed) + ".\n")
    w(f"**Totals:** {match_c} item cells agree, {miss_c} record items missing from the reading, {extra_c} "
      f"reader items not in the record, {unk_c} unknown/low-confidence.\n")
    w("| clock | frame | agree | record-only | reader-only | unknown |")
    w("|---|---|---|---|---|---|")
    out.extend(rows_out)
    w("\nMismatch kinds (most common first):\n")
    for k, v in kinds.most_common():
        w(f"- {v} x {k}")
    if souls:
        rat = sorted(sv / nw for sv, nw, _, _ in souls if nw)
        within = sum(1 for sv, nw, _, _ in souls if nw and abs(sv - nw) <= 500 + 0.05 * nw)
        w(f"\nScoreboard souls vs record net worth (interpolated at the frame clock; frames before the first "
          f"stats sample skipped): {len(souls)} cells, "
          f"ratio reader/record median {rat[len(rat) // 2]:.3f}, range {rat[0]:.3f}-{rat[-1]:.3f}; "
          f"{within} within 500 + 5%. The scoreboard rounds to the nearest 1k above 10k (0.1k below). Net worth "
          "is not linear between samples (kills and objectives pay in lumps), so large gaps far from a sample "
          "can be interpolation error rather than reader error.\n")
        big = sorted(souls, key=lambda x: -abs(x[0] - x[1]))[:5]
        w("Largest gaps: " + "; ".join(f"{h} at {mmss(t)} reader {sv:,} vs record {nw:,.0f}" for sv, nw, t, h in big))
    w("")

text = "\n".join(out) + "\n"
if A.out:
    os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
    with open(A.out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {A.out} ({len(text):,} chars)")
else:
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
