"""Post-match facts for one player: code computes the numbers, an LLM explains them later.

Usage:
  python match_facts.py <match.json> --hero <HeroName> [--out <file.md>]
                        [--builds <dir>] [--assets <dir>] [--structured <dir>] [--screens <readings dir>]

<match.json> is the raw response of deadlock-api `/v1/matches/{match_id}/metadata` (top-level `match_info`,
`hero_build_ids`). Players are identified by hero name only: no player names or account ids are printed.
Builds are read from <builds>/<build_id>.json (`/v1/builds/{hero_id}/{build_id}`, current version, not the
version at match time). Effects and their answers come from ontology/structured/ (query.py). Field meanings
not obvious from the names come from the API's own notes ("Reading the data" in `/openapi.json`). Standard
library only.
"""
import argparse, bisect, glob, json, math, os, re, sys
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
HEROES = {int(h["id"]): h for h in load(os.path.join(A.assets, "heroes.json"))}
HERO = {i: h["name"] for i, h in HEROES.items()}
ITEMS = {int(i["id"]): i for i in load(os.path.join(A.assets, "items.json"))}
BY_CLASS = {i["class_name"]: i for i in ITEMS.values()}
COMP = {iid: [int(BY_CLASS[c]["id"]) for c in (i.get("component_items") or []) if c in BY_CLASS]
        for iid, i in ITEMS.items()}
SHOP_NAME_TO_ID = {i["name"]: iid for iid, i in ITEMS.items() if i["type"] == "upgrade"}
START_SOULS = 600      # economy_and_slots.md: thresholds count souls earned after the 600 starting souls

def is_shop(iid): return ITEMS.get(iid, {}).get("type") == "upgrade"
def is_ability(iid): return ITEMS.get(iid, {}).get("type") == "ability"
def iname(iid): return ITEMS.get(iid, {}).get("name", f"id{iid}")
def icost(iid):
    try: return int(ITEMS[iid].get("cost") or 0)
    except (KeyError, ValueError): return 0
def itier(iid):
    try: return int(ITEMS[iid].get("item_tier") or 0)
    except (KeyError, ValueError): return 0
def islot(iid): return ITEMS.get(iid, {}).get("item_slot_type") or "?"
def mmss(t):
    t = int(round(t)); s = "-" if t < 0 else ""; t = abs(t); return f"{s}{t // 60}:{t % 60:02d}"
def k1(v): return f"{v / 1000:.1f}k"

def src_kind(cls):
    """Damage source class name -> bullet / melee / item / ability (by class-name prefix)."""
    if cls.startswith("citadel_weapon_"): return "bullet"
    if "melee" in cls: return "melee"
    if cls.startswith("upgrade_"): return "item"
    return "ability"

def src_name(cls):
    """Readable, consistent damage-source names: guns are 'gun' / 'gun crit' (any weapon class of the dealer),
    melee is 'melee', items carry '(item)', abilities their display name."""
    k = src_kind(cls)
    if k == "bullet": return "gun crit" if cls.endswith("_crit") else "gun"
    if k == "melee": return "melee"
    i = BY_CLASS.get(cls)
    if not i and cls.endswith("_dot") and BY_CLASS.get(cls[:-4]):      # e.g. Shiv's knife bleed
        return f"{BY_CLASS[cls[:-4]]['name']} (damage over time)"
    nm = i["name"] if i and not i["name"].startswith(("citadel_", "upgrade_", "ability_")) else cls
    return f"{nm} (item)" if k == "item" else nm

PLAYERS = sorted(M["players"], key=lambda p: (p["team"], p["player_slot"]))
SLOT = {p["player_slot"]: p for p in PLAYERS}
HN = {p["player_slot"]: HERO.get(p["hero_id"], f"hero{p['hero_id']}") for p in PLAYERS}
focus = [p for p in PLAYERS if HN[p["player_slot"]].lower() == A.hero.lower()]
if not focus:
    sys.exit(f"hero {A.hero!r} not in match; heroes: {sorted(HN.values())}")
F = focus[0]; FS = F["player_slot"]; FT = F["team"]; FN = HN[FS]
ALLIES = [p for p in PLAYERS if p["team"] == FT]
ENEMIES = [p for p in PLAYERS if p["team"] != FT]
DUR = M["duration_s"]
def side(p): return "own" if p["team"] == FT else "enemy"

def buys(p):
    return sorted(p.get("items") or [], key=lambda x: x["game_time_s"])

def shop_buys(p):
    return [b for b in buys(p) if is_shop(b["item_id"])]

def inventory(p, t, strict=False):
    """Shop items owned at time t (same rules as build_examples.py: bought <= t, not sold <= t,
    components consumed by an owned upgrade). strict: bought before t (excludes a buy at t)."""
    owned = [b["item_id"] for b in shop_buys(p) if (b["game_time_s"] < t if strict else b["game_time_s"] <= t)
             and not (b["sold_time_s"] and b["sold_time_s"] <= t)]
    consumed = set()
    for i in owned:
        consumed.update(COMP.get(i, []))
    return [i for i in owned if i not in consumed]

def stat_at(p, key, t):
    """Linear interpolation of a cumulative stats series (0 at t=0; net worth starts at the 600 starting souls)."""
    pts = [(0, START_SOULS if key == "net_worth" else 0)] + [(s["time_stamp_s"], s.get(key, 0) or 0)
                                                             for s in p.get("stats") or []]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return v0 if t1 == t0 else v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return pts[-1][1]

def bracket(p, key, t):
    """(value at the sample at or before t, value at the sample at or after t)."""
    pts = [(0, START_SOULS if key == "net_worth" else 0)] + [(s["time_stamp_s"], s.get(key, 0) or 0)
                                                             for s in p.get("stats") or []]
    lo = max((x for x in pts if x[0] <= t), key=lambda x: x[0])
    hi = min((x for x in pts if x[0] >= t), key=lambda x: x[0], default=pts[-1])
    return lo[1], hi[1]

def unspent(p, t, before_buy=False):
    """Estimated unspent souls at t = net worth - full shop cost of the items held. At a stats sample this is
    exact if net worth counts held items at full cost (true at all 324 player-samples of 3 matches checked: never
    negative); between samples net worth is interpolated, and the range uses the samples either side."""
    held = sum(icost(i) for i in inventory(p, t, strict=before_buy))
    lo, hi = bracket(p, "net_worth", t)
    return max(0, round(stat_at(p, "net_worth", t) - held)), max(0, lo - held), max(0, hi - held)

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

# ---------------------------------------------------------------- abilities: slots, tiers, imbues
STEP_TIER = {1: 0, 3: 1, 7: 2, 15: 3}

def ability_slots(p):
    """[(ability item id, name)] for signature1..4 of the player's hero (the calculator's abilities 1-4)."""
    its = HEROES.get(p["hero_id"], {}).get("items") or {}
    out = []
    for k in ("signature1", "signature2", "signature3", "signature4"):
        i = BY_CLASS.get(its.get(k, ""))
        out.append((int(i["id"]) if i else None, i["name"] if i else k))
    return out

def tiers_at(p, t):
    """[tier or None (locked)] per ability slot at time t, from the ability entries in `items`."""
    best = {}
    for b in buys(p):
        if is_ability(b["item_id"]) and b["game_time_s"] <= t:
            st = STEP_TIER.get(b["upgrade_info"] >> 16)
            if st is not None:
                best[b["item_id"]] = max(best.get(b["item_id"], -1), st)
    return [best.get(i) for i, _ in ability_slots(p)]

def imbue_of(p, b):
    """'Ability (slot n)' for an imbued buy, else ''."""
    ab = b.get("imbued_ability_id") or 0
    if not ab:
        return ""
    for n, (i, nm) in enumerate(ability_slots(p), 1):
        if i == ab:
            return f"{nm} (ability {n})"
    return f"{iname(ab)} (not one of the hero's 4 abilities)"

def imbues_at(p, t):
    """['Item:slot'] for imbued items held at t (calculator format)."""
    held = set(inventory(p, t))
    out = []
    slots = [i for i, _ in ability_slots(p)]
    for b in shop_buys(p):
        if b["item_id"] in held and b.get("imbued_ability_id") in slots and b["game_time_s"] <= t:
            e = f"{iname(b['item_id'])}:{slots.index(b['imbued_ability_id']) + 1}"
            if e not in out:
                out.append(e)
    return out

# ---------------------------------------------------------------- positions (match_paths)
MP = M.get("match_paths") or {}
PATHS = {}
for pa in MP.get("paths") or []:
    try:
        xs = [pa["x_min"] + x / MP["x_resolution"] * (pa["x_max"] - pa["x_min"]) for x in pa["x_pos"]]
        ys = [pa["y_min"] + y / MP["y_resolution"] * (pa["y_max"] - pa["y_min"]) for y in pa["y_pos"]]
        PATHS[pa["player_slot"]] = list(zip(xs, ys, pa.get("health") or [1] * len(xs)))
    except (KeyError, TypeError, ZeroDivisionError):
        pass
UNIT_M = 39.37   # world units per metre (API notes)

def path_shift(slot):
    """Samples to add to a game second to index this player's path. The API notes: a death lines up with a health
    drop to 0 usually one sample later, but a path can start late or run at another pace; pick the shift that lines
    up the most of the player's deaths with drops (0 if it has no deaths)."""
    pth = PATHS.get(slot) or []
    drops = {i for i in range(1, len(pth)) if pth[i - 1][2] > 0 and pth[i][2] <= 0}
    ds = [d["game_time_s"] for d in SLOT[slot].get("death_details") or []]
    if not ds or not drops:
        return 0
    best = max(range(-10, 11), key=lambda s: (sum(1 for t in ds if any(t + s + k in drops for k in (0, 1, 2))), -abs(s)))
    return best

SHIFT = {s: path_shift(s) for s in PATHS}

def pos_at(slot, t):
    """(x, y) world units if the player is alive at game second t per its path, else None."""
    pth = PATHS.get(slot)
    if not pth:
        return None
    i = int(round(t)) + SHIFT.get(slot, 0)
    if 0 <= i < len(pth) and pth[i][2] > 0:
        return pth[i][0], pth[i][1]
    return None

LANE_X, TEAM_Y = {}, {}
if PATHS:
    lx, ty = defaultdict(list), defaultdict(list)
    for p in PLAYERS:
        pts = [(x, y) for x, y, h in (PATHS.get(p["player_slot"]) or [])[120:420] if h > 0]
        if pts:
            lx[p.get("assigned_lane")].append(sum(x for x, _ in pts) / len(pts))
            ty[p["team"]].append(sum(y for _, y in pts) / len(pts))
    LANE_X = {k: sum(v) / len(v) for k, v in lx.items() if k is not None}
    TEAM_Y = {k: sum(v) / len(v) for k, v in ty.items()}
OWN_SIGN = (1 if TEAM_Y.get(FT, 0) > 0 else -1) if TEAM_Y else 0

def where(x, y):
    """Coarse map position: own/enemy half by y (each team's lane-phase positions sit on its own side of y = 0) and
    the nearest lane band by x (lane-phase mean x of each assigned lane)."""
    if not OWN_SIGN:
        return "position unknown"
    half = "own half" if y * OWN_SIGN > 0 else "enemy half"
    bands = sorted(LANE_X.items(), key=lambda kv: abs(kv[1] - x))
    lane = (f"lane {bands[0][0]} band" if abs(bands[0][1] - x) < 40 * UNIT_M else
            f"between lane {bands[0][0]} and {bands[1][0]} bands" if len(bands) > 1 else "off the lane bands")
    return f"{half} ({abs(y) / UNIT_M:.0f} m from the midline), {lane}"

out = []
w = out.append

# ---------------------------------------------------------------- deaths of everyone (used below)
ALL_DEATHS = sorted((d["game_time_s"], p["player_slot"], d) for p in PLAYERS for d in p.get("death_details") or [])
def dead_s(p): return sum(d.get("death_duration_s") or 0 for d in p.get("death_details") or [])

# ---------------------------------------------------------------- header, result, roster
tk = Counter(); tnw = Counter()
for p in PLAYERS:
    tk[p["team"]] += p.get("kills", 0); tnw[p["team"]] += p.get("net_worth", 0)
won = M.get("winning_team") == FT
w(f"# Match {M['match_id']}: facts for {FN}\n")
w(f"Source: deadlock-api `/v1/matches/{M['match_id']}/metadata` (raw response: `{os.path.basename(A.match)}`). "
  "Generated by `data_tools/match_facts.py`. Numbers only; no advice. Players are named by hero. `est.` marks an "
  "estimate; how each is made is stated where it first appears.\n")
w("## Result\n")
w(f"- Duration {mmss(DUR)}. {FN}'s team (team {FT}) **{'won' if won else 'lost'}**.")
for t in sorted(tk):
    w(f"- Team {t} ({'own' if t == FT else 'enemy'} team): kills {tk[t]}, final net worth {tnw[t]:,}.")
for p in PLAYERS:
    if p.get("abandon_match_time_s"):
        w(f"- {HN[p['player_slot']]} ({side(p)} team) left the match at "
          f"{mmss(p['abandon_match_time_s'])} (`abandon_match_time_s`); that team played a player short after it.")
own_dead = [dead_s(a) for a in ALLIES]
w(f"- {FN} was dead for {mmss(dead_s(F))} in all ({dead_s(F) / DUR * 100:.0f}% of the match; sum of "
  f"`death_details[].death_duration_s`); own-team average {mmss(sum(own_dead) / len(own_dead))}.")
w("")

def last_stat(p, k):
    s = p.get("stats") or []
    return s[-1].get(k, 0) if s else 0

w("## Roster\n")
w("Damage dealt / taken = hero damage only (`stats[-1].player_damage`, `player_damage_taken`); healing = "
  "`player_healing` (all healing done, self included); time dead = sum of `death_duration_s`.\n")
w("| team | hero | lane | net worth | K/D/A | time dead | hero dmg dealt | hero dmg taken | healing | last hits | denies | level |")
w("|---|---|---|---|---|---|---|---|---|---|---|---|")
for p in PLAYERS:
    tag = side(p) + (" (focus)" if p is F else "")
    w(f"| {tag} | {HN[p['player_slot']]} | {p.get('assigned_lane')} | {p.get('net_worth', 0):,} | "
      f"{p.get('kills')}/{p.get('deaths')}/{p.get('assists')} | {mmss(dead_s(p))} | {last_stat(p, 'player_damage'):,} | "
      f"{last_stat(p, 'player_damage_taken'):,} | {last_stat(p, 'player_healing'):,} | {p.get('last_hits')} | "
      f"{p.get('denies')} | {p.get('level')} |")
w("")

# ---------------------------------------------------------------- team net worth over time
times = [s["time_stamp_s"] for s in F.get("stats") or []]
w("## Net worth over time: teams, and where " + FN + " stood\n")
w(f"Values at the record's own stats samples (`stats[].net_worth`, summed per team). Rank = {FN}'s place by net "
  "worth in the own team (of 6) and in the match (of 12). Level = the record's `stats[].level`.\n")
w(f"| time | own team | enemy team | own - enemy | {FN} | rank in team | rank in match | level |")
w("|---|---|---|---|---|---|---|---|")
diffs = []
for i, t in enumerate(times):
    nw = {p["player_slot"]: stat_at(p, "net_worth", t) for p in PLAYERS}
    own = sum(nw[a["player_slot"]] for a in ALLIES); en = sum(nw[e["player_slot"]] for e in ENEMIES)
    diffs.append((t, own - en))
    me = nw[FS]
    rt = 1 + sum(1 for a in ALLIES if nw[a["player_slot"]] > me)
    rm = 1 + sum(1 for v in nw.values() if v > me)
    w(f"| {mmss(t)} | {own:,.0f} | {en:,.0f} | {own - en:+,.0f} | {me:,.0f} | {rt} | {rm} | "
      f"{F['stats'][i].get('level', '')} |")
lead = []
for (t0, d0), (t1, d1) in zip(diffs, diffs[1:]):
    if (d0 > 0) != (d1 > 0) and d0 != 0 and d1 != 0:
        lead.append(f"the {'enemy' if d1 < 0 else 'own'} team took the lead between {mmss(t0)} ({d0:+,.0f}) and "
                    f"{mmss(t1)} ({d1:+,.0f})")
if diffs:
    first = "own" if diffs[0][1] > 0 else "enemy"
    w(f"\nLead changes (net worth, own - enemy; the record has no values between samples, so the moment is only "
      f"known to the sample interval): {first} team ahead at the first sample {mmss(diffs[0][0])}"
      + ("; " + "; ".join(lead) if lead else "; no change after that") + ".")
    big = max(diffs, key=lambda x: x[1]); small = min(diffs, key=lambda x: x[1])
    w((f"Largest own lead {big[1]:+,.0f} at {mmss(big[0])}" if big[1] > 0 else "Never ahead at a sample") + "; "
      + (f"largest deficit {small[1]:+,.0f} at {mmss(small[0])}." if small[1] < 0 else "never behind at a sample."))
lane_opp = [e for e in ENEMIES if e.get("assigned_lane") == F.get("assigned_lane")]
w(f"\nEach enemy's net worth at the same samples (lane opponents, same `assigned_lane` {F.get('assigned_lane')}, "
  "marked):\n")
w(f"| time | {FN} | " + " | ".join(f"{HN[e['player_slot']]}{' (lane)' if e in lane_opp else ''}" for e in ENEMIES) + " |")
w("|---|---|" + "---|" * len(ENEMIES))
for t in times:
    w(f"| {mmss(t)} | {stat_at(F, 'net_worth', t):,.0f} | "
      + " | ".join(f"{stat_at(e, 'net_worth', t):,.0f}" for e in ENEMIES) + " |")
w("")

# ---------------------------------------------------------------- focus: purchases + build
w(f"## {FN}: purchases\n")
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
w("`unspent before` = est. unspent souls just before the buy (method in the next section). `imbued on` = "
  "`imbued_ability_id`; the calculator's ability number is in brackets.\n")
w("| time | item | slot | tier | cost | imbued on | unspent before (est.) | sold or upgraded | in build |")
w("|---|---|---|---|---|---|---|---|---|")
for b in shop_buys(F):
    i = b["item_id"]
    inb = "" if not build else ("yes" if i in build_items else "comp" if i in build_with_comp else "no")
    u, _, _ = unspent(F, b["game_time_s"], before_buy=True)
    w(f"| {mmss(b['game_time_s'])} | {iname(i)} | {islot(i)} | T{itier(i)} | {icost(i):,} | {imbue_of(F, b)} | "
      f"{u:,} | {gone(F, b)} | {inb} |")
if build:
    n = len(shop_buys(F)); y = sum(1 for b in shop_buys(F) if b["item_id"] in build_with_comp)
    w(f"\n{y} of {n} purchases are in the build (counting components). "
      f"Build items never bought: {', '.join(sorted(iname(i) for i in build_items if i not in {b['item_id'] for b in shop_buys(F)})) or 'none'}.")
w("")

# ---------------------------------------------------------------- unspent souls
w(f"## {FN}: unspent souls (est.)\n")
w("Method: unspent = net worth - full shop cost of the items held (an upgrade counts at its full price and its "
  "consumed components not at all). At a stats sample net worth is the record's, so the value there rests only on "
  "net worth counting held items at full cost; that held at every one of 324 player-samples in 3 matches checked "
  "(the result was never negative). Between samples (every 3 min to 15:00, then every 5 min) net worth is "
  "interpolated linearly, but souls come in lumps (kills, objectives) and go on deaths, so an in-between value can "
  "be off by up to the souls earned in that interval; the range given uses the samples either side. Whether "
  "`net_worth` includes unsecured (not yet converted) souls is not documented.\n")
w("At each sample: " + "; ".join(f"{mmss(t)} {unspent(F, t)[0]:,}" for t in times) + ".\n")
sb = shop_buys(F)
stretches = []
marks = [0] + [b["game_time_s"] for b in sb] + [DUR]
for t0, t1 in zip(marks, marks[1:]):
    if t1 - t0 >= 180:
        inner = [t for t in times if t0 < t < t1]
        dd = [d["game_time_s"] for d in F.get("death_details") or [] if t0 <= d["game_time_s"] <= t1]
        u0 = unspent(F, t0 + 1)[0]; u1 = unspent(F, t1, before_buy=True)[0]
        stretches.append(f"- {mmss(t0)}-{mmss(t1)} ({mmss(t1 - t0)} with no shop purchase): est. unspent {u0:,} at the "
                         f"start" + (", " + ", ".join(f"{unspent(F, t)[0]:,} at {mmss(t)} (sample)" for t in inner) if inner else "")
                         + f", {u1:,} at the end" + ("" if t1 == DUR else " (before the next buy)")
                         + (f"; {FN} died at {', '.join(mmss(x) for x in dd)}" if dd else "") + ".")
w("Stretches of 3 minutes or more without a shop purchase:\n")
out.extend(stretches or ["- none"])
w("")

# ---------------------------------------------------------------- damage matrix helpers
DM = M.get("damage_matrix") or {}
ST = DM.get("sample_time_s") or []
SD = DM.get("source_details") or {}
GROUPS = {"Bullet", "Ability", "Melee", "Misc", "UnknownAbility"}

def dm_series(stat_type, target=None, dealer=None):
    """Yield (dealer_slot, target_slot, source_name, series aligned to ST) for one stat_type. Arrays are cumulative
    and right-aligned to ST (API notes)."""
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
                arr = tp["damage"] or []
                full = [0] * (n - len(arr)) + list(arr)
                yield d["dealer_player_slot"], tp["target_player_slot"], SD["source_name"][k], full

def at_sample(series, t):
    """Cumulative value at the last sample <= t."""
    v = 0
    for st, x in zip(ST, series):
        if st <= t: v = x
    return v

def window_of(t):
    wi = next((i for i, st in enumerate(ST) if st >= t), len(ST) - 1)
    return wi, (ST[wi - 1] if wi > 0 else 0), ST[wi]

# ---------------------------------------------------------------- objectives (also used by deaths)
# team_objective_id -> kind and lane. Lane numbers of objectives (1, 3, 4 seen) were matched to players'
# assigned_lane (1, 4, 6) by hero positions (match_paths) at each Guardian / Walker destruction in 3 matches:
# objective lane 1 = assigned lane 1 (west, x < 0), 3 = 4 (middle), 4 = 6 (east); the same for both teams.
OBJ_LANE = {1: 1, 2: None, 3: 4, 4: 6}
def obj_name(oid):
    if oid in (0, 9): return "Patron" + (" (phase 2)" if oid == 0 else " (phase 1)")
    if oid in (10, 11): return f"Shrine {oid - 9}"
    for base, kind in ((1, "Guardian"), (5, "Walker"), (12, "Base Guardian")):
        if base <= oid < base + 4:
            ln = OBJ_LANE.get(oid - base + 1)
            return f"{kind} lane {ln}" if ln else f"{kind} (record lane {oid - base + 1}, unmapped)"
    return f"objective {oid}"
OBJ_EV = []
for o in M.get("objectives") or []:
    if o.get("destroyed_time_s"):
        OBJ_EV.append((o["destroyed_time_s"], ("own " if o["team"] == FT else "enemy ") + obj_name(o["team_objective_id"])))
for mb in M.get("mid_boss") or []:
    who = lambda t: "own team" if t == FT else "enemy team"
    OBJ_EV.append((mb["destroyed_time_s"], f"Mid Boss killed by {who(mb.get('team_killed'))}, Rejuvenator claimed by "
                   f"{who(mb.get('team_claimed'))}"))
OBJ_EV.sort()

# ---------------------------------------------------------------- deaths in context
deaths = F.get("death_details") or []
w(f"## {FN}: deaths in context\n")
w("Per death, from `death_details` (one `killer_player_slot`, no assisters; `time_to_kill_s`; `death_duration_s` = "
  "time dead; positions) and:\n"
  "- net worth interpolated between stats samples (before the first sample, from 600 at 0:00; marked `~`);\n"
  "- other deaths = every hero death within 20 s either side (from all players' `death_details`); a lone death and "
  "a lost fight read differently, the record cannot say who started it;\n"
  "- positions: death point = `death_pos`; others from `match_paths` at that second (the path index aligned to each "
  "player's own deaths, API notes); own/enemy half by which side of the map centre line; distances in metres;\n"
  "- souls lost = rise of `gold_death_loss` over the stats interval holding the death (split unknown when the "
  "interval holds more than one death of the player);\n"
  "- lethal damage = damage matrix `stat_type` 4 by enemy over the matrix interval holding the death; it reaches "
  "back about 40 s before each death (API notes) and sums every death of the player in that interval.\n")
lethal = defaultdict(lambda: [0] * len(ST))
for dl, tg, name, ser in dm_series(4, target=FS):
    if name in GROUPS or dl not in SLOT or SLOT[dl]["team"] == FT:
        continue
    lethal[dl] = [a + b for a, b in zip(lethal[dl], ser)]
stimes = [0] + times
leth_seen = {}
for n, d in enumerate(deaths, 1):
    t = d["game_time_s"]; ks = d.get("killer_player_slot"); k = SLOT.get(ks)
    dur = d.get("death_duration_s") or 0
    est = "~" if times and t < times[0] else ""
    ttk = d.get("time_to_kill_s")
    ttk = "n/a" if ttk is None or ttk < 0 else f"{ttk:.1f} s"   # the record uses -1 when it has no value
    killer = HN.get(ks) if k else f"non-hero (slot {ks})"
    w(f"**Death {n} at {mmss(t)}**: killer {killer}, time to kill {ttk}; dead {dur} s (back {mmss(t + dur)}).")
    me = stat_at(F, "net_worth", t)
    line = f"- Net worth {est}{me:,.0f}"
    if k:
        kn = stat_at(k, "net_worth", t); line += f", killer {est}{kn:,.0f} ({me - kn:+,.0f})"
    u, lo, hi = unspent(F, t)
    line += f". Unspent est. {u:,} (range {lo:,}-{hi:,})."
    i1 = next((i for i, x in enumerate(stimes) if x >= t), len(stimes) - 1)
    a0, a1 = stimes[i1 - 1] if i1 else 0, stimes[i1]
    g = (F["stats"][i1 - 1].get("gold_death_loss", 0) if i1 >= 1 and i1 - 1 < len(F["stats"]) else 0) - \
        (F["stats"][i1 - 2].get("gold_death_loss", 0) if i1 >= 2 else 0)
    nd = sum(1 for x in deaths if a0 < x["game_time_s"] <= a1)
    line += (f" Souls lost on death in {mmss(a0)}-{mmss(a1)}: {g:,}" + ("" if nd == 1 else f" over {nd} deaths") + ".")
    w(line)
    near = [(t2 - t, s2) for t2, s2, _ in ALL_DEATHS if abs(t2 - t) <= 20 and s2 != FS]
    ow = [f"{HN[s2]} {dt:+d} s" for dt, s2 in near if SLOT[s2]["team"] == FT]
    en = [f"{HN[s2]} {dt:+d} s" for dt, s2 in near if SLOT[s2]["team"] != FT]
    w(f"- Other deaths within 20 s: own {', '.join(ow) or 'none'}; enemy {', '.join(en) or 'none'}.")
    dp = d.get("death_pos") or {}
    if PATHS and dp:
        x, y = dp.get("x", 0), dp.get("y", 0)
        def dist(s2):
            pp = pos_at(s2, t)
            return None if pp is None else math.hypot(pp[0] - x, pp[1] - y) / UNIT_M
        ad = sorted((dist(a["player_slot"]), HN[a["player_slot"]]) for a in ALLIES
                    if a is not F and dist(a["player_slot"]) is not None)
        ed = sorted((dist(e["player_slot"]), HN[e["player_slot"]]) for e in ENEMIES if dist(e["player_slot"]) is not None)
        nal = len(ALLIES) - 1 - len(ad)
        w(f"- Position: {where(x, y)}. Nearest living ally: " + (f"{ad[0][1]} {ad[0][0]:.0f} m" if ad else "none alive")
          + f" ({nal} allies dead or without a path). Within 30 m: allies "
          + (", ".join(f"{h} {v:.0f} m" for v, h in ad if v <= 30) or "none") + "; enemies "
          + (", ".join(f"{h} {v:.0f} m" for v, h in ed if v <= 30) or "none") + ".")
    fell = [f"{mmss(te)} {s}" for te, s in OBJ_EV if t <= te <= t + dur]
    w(f"- Objectives that fell while dead ({mmss(t)}-{mmss(t + dur)}): {'; '.join(fell) or 'none'}.")
    if ST:
        wi, lo_, hi_ = window_of(t)
        if wi in leth_seen:
            w(f"- Lethal damage {mmss(lo_)}-{mmss(hi_)}: as death {leth_seen[wi]} (same interval).")
        else:
            leth_seen[wi] = n
            con = sorted(((ser[wi] - (ser[wi - 1] if wi else 0)), HN[dl]) for dl, ser in lethal.items())
            con = [f"{h} {v:,}" for v, h in reversed(con) if v > 0]
            w(f"- Lethal damage {mmss(lo_)}-{mmss(hi_)}: {', '.join(con) or '-'}.")
if not deaths:
    w("No deaths recorded.")
if deaths:
    lost = last_stat(F, "gold_death_loss"); avg = sum(last_stat(a, "gold_death_loss") for a in ALLIES) / len(ALLIES)
    w(f"\nTotals: {len(deaths)} deaths, dead {mmss(dead_s(F))} ({dead_s(F) / DUR * 100:.0f}% of the match); souls lost "
      f"on death {lost:,} (own-team average {avg:,.0f}; `gold_death_loss`).")
w("")

# ---------------------------------------------------------------- build snapshots
def snap_args(p, t, prefix=""):
    nw = stat_at(p, "net_worth", t)
    tiers = tiers_at(p, t)
    d = {f"{prefix}hero" if prefix else "hero": HN[p["player_slot"]],
         f"{prefix}souls": max(0, int(round(nw)) - START_SOULS),
         f"{prefix}items": [iname(i) for i in inventory(p, t)]}
    if not prefix:
        d["ability_tiers"] = [x or 0 for x in tiers]
        im = imbues_at(p, t)
        if im:
            d["imbue"] = im
    return d, nw, tiers

def level_near(p, t):
    s = min(p.get("stats") or [{}], key=lambda s: abs(s.get("time_stamp_s", 0) - t))
    return s.get("level"), s.get("time_stamp_s", 0)

SNAP_T = [t for t in range(600, DUR, 600)] + [DUR]
w("## Build at mm:ss (calculator arguments)\n")
w("Items held (record inventory rules), ability upgrade tiers 0-3 in the calculator's ability order "
  f"({', '.join(f'{n}. {nm}' for n, (_, nm) in enumerate(ability_slots(F), 1))}; locked abilities count as 0 and "
  "are named), imbues as 'Item:ability'. `souls` = net worth - 600 starting souls: with it the calculator's boon "
  "count equals the record's `level` - 1 at 311 of 324 player-samples in 3 matches (net worth alone: 146); net "
  "worth between samples is interpolated. The JSON is the calculator tool's input as is. A line that says 'build "
  "as at m:ss' has the same items, tiers and imbues as that line: copy it and change `souls`. At a death the "
  "killer's build follows as `target_*` arguments.\n")
def cj(d): return json.dumps(d, ensure_ascii=False, separators=(", ", ": "))
prev_build = {}
for t, why in sorted([(d["game_time_s"], f"death {n}") for n, d in enumerate(deaths, 1)] + [(t, "") for t in SNAP_T]):
    d, nw, tiers = snap_args(F, t)
    lk = [nm for (_, nm), x in zip(ability_slots(F), tiers) if x is None]
    lv, lt = level_near(F, t)
    key = json.dumps([d["items"], d["ability_tiers"], d.get("imbue")])
    u = unspent(F, t)[0]
    head = (f"- {mmss(t)}{' (' + why + ')' if why else ''}: net worth {nw:,.0f}, unspent est. {u:,}, record level {lv} "
            f"at {mmss(lt)}" + (f", locked: {', '.join(lk)}" if lk else "") + ". ")
    body = f"build as at {mmss(prev_build[key])}, souls {d['souls']}." if key in prev_build else f"`{cj(d)}`"
    prev_build.setdefault(key, t)
    if why:
        dd = next(x for x in deaths if x["game_time_s"] == t); k = SLOT.get(dd.get("killer_player_slot"))
        if k:
            kd, _, _ = snap_args(k, t, prefix="target_"); kd = {"target_hero": HN[k["player_slot"]], **kd}
            body += f" Killer: `{cj(kd)}`"
    w(head + body)

# ---------------------------------------------------------------- damage taken
# Two views of the same damage. Type = the record's group sources: Bullet, Ability (every hero-dealt damage that is
# not bullet or melee: abilities and item procs; called spirit here), Melee, Misc + UnknownAbility (other). Haze's
# Fixation stacks sit under Bullet, so the group follows the damage type, not the source. Source = the specific
# class names: gun (weapon classes), abilities, items (upgrade_*), melee.
TYPES = [("bullet", ("Bullet",)), ("spirit", ("Ability",)), ("melee", ("Melee",)), ("other", ("Misc", "UnknownAbility"))]
TYPE_OF = {g: t for t, gs in TYPES for g in gs}
TN = [t for t, _ in TYPES]
SRCS = {"bullet": "gun", "ability": "abilities", "item": "items", "melee": "melee"}
SN = list(SRCS.values())
grp = defaultdict(Counter); spec = defaultdict(Counter); win = defaultdict(lambda: [0] * len(ST))
type_tot = defaultdict(Counter); type_win = defaultdict(lambda: [0] * len(ST))
src_tot = defaultdict(Counter); src_win = defaultdict(lambda: [0] * len(ST))
for dl, tg, name, ser in dm_series(0, target=FS):
    if dl not in SLOT or SLOT[dl]["team"] == FT:
        continue
    if name in GROUPS:
        grp[dl][name] += ser[-1]
        win[dl] = [a + b for a, b in zip(win[dl], ser)]
        ty = TYPE_OF[name]
        type_tot[dl][ty] += ser[-1]
        type_win[ty] = [a + b for a, b in zip(type_win[ty], ser)]
    else:
        spec[dl][src_name(name)] += ser[-1]
        sk = SRCS[src_kind(name)]
        src_tot[dl][sk] += ser[-1]
        src_win[sk] = [a + b for a, b in zip(src_win[sk], ser)]
def pct(c, tot): return f"{c / tot * 100:.0f}%" if tot else "-"
def shares(c, keys):
    tot = sum(c.values())
    return " / ".join(pct(c[k], tot) for k in keys)

w(f"\n## {FN}: damage taken\n")
w("From `damage_matrix` (`stat_type` 0, damage after resists), hero dealers only (slot 0, i.e. troopers, objectives "
  "and other non-hero units, is left out). Two views of the same damage. **Type** = the record's group sources: "
  "bullet (`Bullet`), spirit (`Ability`: every hero-dealt damage that is not bullet or melee, abilities and item "
  "procs alike), melee, other (`Misc`, `UnknownAbility`); bullet-delivered ability damage such as Haze's Fixation "
  "stacks is in bullet. **Source** = the specific class names: gun (the hero's weapon), abilities, items "
  "(`upgrade_*`), melee.\n")
w("| enemy | total | type: bullet / spirit / melee / other | source: gun / abilities / items / melee |")
w("|---|---|---|---|")
for e in sorted(ENEMIES, key=lambda e: -sum(type_tot[e["player_slot"]].values())):
    s_ = e["player_slot"]
    w(f"| {HN[s_]} | {sum(type_tot[s_].values()):,} | {shares(type_tot[s_], TN)} | {shares(src_tot[s_], SN)} |")
tot_dm = sum(sum(g.values()) for g in grp.values())
tot_sp = sum(sum(c.values()) for c in src_tot.values())
w(f"\nCheck: group sources sum to {tot_dm:,}, specific sources to {tot_sp:,}; `player_damage_taken` = "
  f"{last_stat(F, 'player_damage_taken'):,}"
  + (" (all agree)." if tot_dm == tot_sp == last_stat(F, 'player_damage_taken') else
     " (the API notes say group and specific should agree with it; the difference is not explained)."))
if ST:
    w("\nBy phase (each damage-matrix interval). `prevented: X` = damage that "
      f"{FN}'s defences stopped (`stat_type` 7 `mitigated_by_source`, whose dealer is the defender), by kind: resist "
      "kinds count resist from boons, abilities and items; barrier = absorbed by barriers; immunity = e.g. Metal "
      "Skin's bullet immunity.\n")
    MIT = ["BulletResist", "SpiritResist", "MeleeResist", "Barrier", "Immunity"]
    mit_win = defaultdict(lambda: [0] * len(ST)); mit_by = defaultdict(Counter)
    for dl, tg, name, ser in dm_series(7, dealer=FS):
        if tg in SLOT and SLOT[tg]["team"] != FT and name.startswith("Citadel_Graph_Mitigation_"):
            k = name.replace("Citadel_Graph_Mitigation_", "")
            mit_win[k] = [a + b for a, b in zip(mit_win[k], ser)]
            mit_by[HN[tg]][k] += ser[-1]
    mks = [k for k in MIT if mit_win[k][-1]] + sorted(k for k in mit_win if k not in MIT and mit_win[k][-1])
    w("| interval | taken | bullet | spirit | melee | other | from items | " + " | ".join(f"prevented: {k}" for k in mks) + " |")
    w("|---|---|---|---|---|---|---|" + "---|" * len(mks))
    for i, t in enumerate(ST):
        def dv(sr): return sr[i] - (sr[i - 1] if i else 0)
        d = {k: dv(type_win[k]) for k in TN}
        tot = sum(d.values())
        m = [dv(mit_win[k]) for k in mks]
        w(f"| {mmss(ST[i - 1] if i else 0)}-{mmss(t)} | {tot:,} | " + " | ".join(pct(d[k], tot) for k in TN)
          + f" | {pct(dv(src_win['items']), tot)}" + (" | " + " | ".join(f"{x:,}" for x in m) if mks else "") + " |")
    if mit_by:
        w("\nPrevented, whole match, by attacker: " + "; ".join(
            f"{h}: " + ", ".join(f"{k} {v:,}" for k, v in c.most_common() if v) for h, c in mit_by.items()) + ".")
w("\nTop specific sources per enemy (gun = the hero's weapon, all fire modes; item sources marked):\n")
for e in ENEMIES:
    s = spec[e["player_slot"]]
    if s:
        w(f"- {HN[e['player_slot']]}: " + ", ".join(f"{k} {v:,}" for k, v in s.most_common(6) if v))
w("\nDamage taken per interval, by enemy (all kinds):\n")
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
hp = defaultdict(Counter)
for dl, tg, name, ser in dm_series(2, target=FS):
    if dl in SLOT and SLOT[dl]["team"] != FT and ser[-1]:
        hp[HN[dl]][src_name(name)] += ser[-1]
if hp:
    w(f"\nHealing prevented on {FN} (`stat_type` 2 `heal_prevented`, dealer = the enemy whose effect prevented it), "
      "end-of-match: " + "; ".join(f"{h} " + ", ".join(f"{k} {v:,}" for k, v in c.most_common()) for h, c in hp.items())
      + f". Sum {sum(sum(c.values()) for c in hp.values()):,}; stats field `heal_lost` {last_stat(F, 'heal_lost'):,}. "
      f"{FN}'s own anti-heal prevented {sum(s[-1] for dl, tg, n, s in dm_series(2, dealer=FS) if tg in SLOT and SLOT[tg]['team'] != FT):,} "
      f"on enemies (matrix); stats field `heal_prevented` {last_stat(F, 'heal_prevented'):,}. (The two pairs agreed exactly for "
      f"5 of 5 players checked, so `heal_lost` = healing lost to enemy anti-heal, `heal_prevented` = healing the "
      f"player's anti-heal denied enemies.) {FN}'s own healing (`player_healing`) was {last_stat(F, 'player_healing'):,}.")
w("")

# ---------------------------------------------------------------- defences owned vs damage taken
RES_PROPS = {"BulletResist": "bullet resist", "BuffBulletResist": "bullet resist (buff)",
             "BulletResistBelowThreshold": "bullet resist below HP threshold", "TechResist": "spirit resist",
             "BuffTechResist": "spirit resist (buff)", "TechResistBelowThreshold": "spirit resist below HP threshold",
             "MeleeResistPercent": "melee resist", "CombatBarrier": "barrier", "VexBarrierCombatBarrier": "barrier",
             "GuardianWardCombatBarrier": "barrier (ally)"}
def res_props(iid):
    out_ = []
    for k, lab in RES_PROPS.items():
        v = ((ITEMS.get(iid, {}).get("properties") or {}).get(k) or {}).get("value")
        try:
            if v is not None and float(str(v).rstrip("m%s")) != 0:
                out_.append(f"{lab} {v}")
        except ValueError:
            pass
    return out_
def taken_kinds(t0, t1, kinds):
    def at(k, t): return sum(at_sample(type_win[x], t) for x in k)
    return at(kinds, t1) - at(kinds, t0)
w(f"## {FN}: defensive items owned vs damage taken\n")
w("Items the player bought whose item file has a resist or barrier value (`/v1/assets/items` properties; whether "
  "the value is always on, active-only or conditional is in the item's text: use the lookup tool). Damage of the "
  "matching kind (after resists) taken before the buy and while held, from the damage-matrix samples, so to the "
  "nearest sample: 'before' runs to the first sample after the buy, 'while held' from there to the last sample "
  "before it left. Kinds are the damage types above; a barrier alone counts every type. What the defences actually "
  "stopped is in the `prevented:` columns above.\n")
rows = []
for b in shop_buys(F):
    pr = res_props(b["item_id"])
    if not pr:
        continue
    t0 = b["game_time_s"]
    st = b.get("sold_time_s") or 0
    t1 = st if st and not gone(F, b).startswith("upgraded") else DUR
    kinds = set()
    for x in pr:      # resist values name their damage kind; a barrier alone absorbs every kind
        kinds |= {"bullet"} if "bullet" in x else {"spirit"} if "spirit" in x else {"melee"} if "melee" in x else set()
    kinds = kinds or set(TN)
    kn = "all" if kinds == set(TN) else "+".join(sorted(kinds))
    nxt = next((s for s in ST if s >= t0), DUR)
    before = taken_kinds(0, nxt, kinds) if ST else 0
    lst = max([s for s in ST if s <= t1] or [0])
    held = f"{taken_kinds(nxt, lst, kinds):,}" if ST and lst > nxt else "held less than one sample interval"
    rows.append(f"| {iname(b['item_id'])} | {mmss(t0)} | {gone(F, b) or 'kept'} | {', '.join(pr)} | {kn} | "
                f"{before:,} | {held} |")
if rows:
    w("| item | bought | fate | value in item file | kind | taken before (to next sample) | taken while held |")
    w("|---|---|---|---|---|---|---|")
    out.extend(rows)
else:
    w("None bought.")
w("")

# ---------------------------------------------------------------- enemies: measured damage profile and spending
w("## Enemies: what they dealt and what they built\n")
w("Measured in this match, not the hero's base kit (the hero cards' damage profile is computed with no items). "
  f"Damage each dealt to all heroes of the other team (the split to {FN} is in the damage-taken table), by type "
  "and by source as above. Held item value by slot = full shop cost of items held, in k souls, "
  "weapon / vitality / spirit.\n")
dealt = defaultdict(Counter); dealt_src = defaultdict(Counter)
for dl, tg, name, ser in dm_series(0):
    if dl not in SLOT or tg not in SLOT or SLOT[dl]["team"] == SLOT[tg]["team"]:
        continue
    if name in GROUPS:
        dealt[dl][TYPE_OF[name]] += ser[-1]
    else:
        dealt_src[dl][SRCS[src_kind(name)]] += ser[-1]
def split(c, keys):
    return f"{sum(c.values()):,}: {shares(c, keys)}"
def held_by_slot(p, t):
    c = Counter()
    for i in inventory(p, t):
        c[islot(i)] += icost(i)
    return "/".join(f"{c[s] / 1000:.1f}" for s in ("weapon", "vitality", "spirit"))
w("| enemy | dealt to heroes, type: bullet / spirit / melee / other | source: gun / abilities / items / melee | "
  + " | ".join(f"held W/V/S at {mmss(t)}" for t in SNAP_T) + " |")
w("|---|---|---|" + "---|" * len(SNAP_T))
for e in ENEMIES:
    s_ = e["player_slot"]
    w(f"| {HN[s_]} | {split(dealt[s_], TN)} | {shares(dealt_src[s_], SN)} | "
      + " | ".join(held_by_slot(e, t) for t in SNAP_T) + " |")
top = sorted(ENEMIES, key=lambda e: -sum(type_tot[e["player_slot"]].values()))[:2]
w(f"\nTarget builds of the two enemies who did the most damage to {FN} (calculator `target_*` arguments):\n")
for e in top:
    for t in SNAP_T:
        d, nw, _ = snap_args(e, t, prefix="target_"); d = {"target_hero": HN[e["player_slot"]], **d}
        w(f"- {HN[e['player_slot']]} at {mmss(t)} (net worth {nw:,.0f}): `{cj(d)}`")
w("")

w("### Enemy purchase timelines\n")
w("Grouped in 5-minute windows. **Bold** = tier 3 or 4. `(sold m:ss)` or `(upgraded into X m:ss)` where it "
  "left the inventory; `[imbued: ability]` where imbued.\n")
for e in ENEMIES:
    w(f"**{HN[e['player_slot']]}** (final net worth {e.get('net_worth', 0):,})\n")
    bucket = defaultdict(list)
    for b in shop_buys(e):
        i = b["item_id"]; t = b["game_time_s"]
        s = f"{iname(i)} {mmss(t)}"
        if itier(i) >= 3: s = f"**{s}**"
        if imbue_of(e, b): s += f" [imbued: {imbue_of(e, b).split(' (')[0]}]"
        if b["sold_time_s"]: s += f" ({gone(e, b)})"
        bucket[t // 300].append(s)
    for k in sorted(bucket):
        w(f"- {k * 5}-{k * 5 + 5} min: " + ", ".join(bucket[k]))
    w("")

# ---------------------------------------------------------------- counter-item check (debuffs)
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

enemy_item_first = {}
for e in ENEMIES:
    for b in shop_buys(e):
        key = (iname(b["item_id"]), HN[e["player_slot"]])
        enemy_item_first[key] = min(enemy_item_first.get(key, 1e9), b["game_time_s"])
found = defaultdict(list)   # effect -> [(source description, [(mode, verb, item)])]
for r in Q.effects_table():
    if r["target"] != "enemy" or Q_KIND.get(r["effect"]) not in ("debuff", "crowd_control"):
        continue
    eff = r["effect"]
    # Hero abilities' effects and their answers are on the enemy cards in the prompt (coach_live.hero_sheets);
    # only effects from items the enemies bought, which no card shows, are listed here.
    if not r["ability"]:
        for (nm, h), t in sorted(enemy_item_first.items(), key=lambda x: x[1]):
            if nm == r["source"]:
                ans = [a for row in Q.answers_for_effect_rows(eff, nm) for a in answer(row)]
                found[eff].append((f"{h}: {nm} item ({mmss(t)})", ans))
focus_first, focus_fate = {}, {}
for b in shop_buys(F):
    focus_first.setdefault(iname(b["item_id"]), b["game_time_s"])
for nm in focus_first:
    copies = [b for b in shop_buys(F) if iname(b["item_id"]) == nm]
    focus_fate[nm] = "" if any(not b["sold_time_s"] for b in copies) else gone(F, copies[-1])
VERB_ORDER = ["blocks", "removes", "reduces", "shortens", "does not block", "removes (not removed, wiki)"]
rows_ = []
for eff, srcs in found.items():
    seen = []
    for s in srcs:
        if s[0] not in [x[0] for x in seen]:
            seen.append(s)
    best, hits = {}, defaultdict(set)
    for desc, ans in seen:
        for mode, verb, item in ans:
            if mode == "not removed (wiki)":
                verb = "removes (not removed, wiki)"
            k = (verb, item)
            if k not in best or MODE_RANK[mode] < MODE_RANK[best[k]]:
                best[k] = mode
            hits[k].add(desc)
    full = {(v, i, m + ("" if len(hits[v, i]) == len(seen) else ", not all sources")) for (v, i), m in best.items()}
    rows_.append((eff, seen, best, full))
# The same generic answer set (Counterspell, Unstoppable, Dispel Magic, debuff-resist items...) answers most debuffs;
# print it once and per row only what differs.
cnt = Counter(x for _, _, _, full in rows_ for x in full)
COMMON = {x for x, c in cnt.items() if c > len(rows_) / 2}
def fmt(entries):
    parts = []
    for verb in VERB_ORDER + sorted({v for v, _, _ in entries} - set(VERB_ORDER)):
        its = sorted((i, m) for v, i, m in entries if v == verb)
        if its:
            parts.append(f"{verb}: " + ", ".join(i if verb.startswith(("does not", "removes (not")) else f"{i} ({m})"
                                                 for i, m in its))
    return "; ".join(parts)
w("## Debuffs and crowd control from items the enemies bought, and their shop answers\n")
w("From `ontology/structured/` (`query.effects_table()`, `answers_for_effect_rows()`), with each enemy's first "
  "purchase time. The enemies' ability effects and their answers are on the enemy hero cards, not repeated here. "
  "Evidence: confirmed, confirmed (wiki), by rule, inferred. Conditions are not shown (Cheat Death cleanses only "
  "when it triggers on lethal damage). Debuffs only; resist against raw damage is in the defensive-items section.\n")
if COMMON:
    w(f"Standard answers (apply to every row marked `std`): {fmt(COMMON)}.\n")
w(f"| effect | enemy sources | answers beyond the standard set | {FN} owned (first bought) |")
w("|---|---|---|---|")
for eff, seen, best, full in rows_:
    owned = []
    for (verb, i) in best:
        if i in focus_first and not verb.startswith(("does not", "removes (not")):
            e = f"{i} ({mmss(focus_first[i])}" + (f", {focus_fate[i]}" if focus_fate[i] else "") + ")"
            if e not in owned:
                owned.append(e)
    if not best:
        ans = "no item answer listed"
    else:
        std = COMMON <= full
        extra = full - COMMON if std else full
        ans = ("std" + ("; " + fmt(extra) if extra else "")) if std else fmt(extra)
    w(f"| {eff} | {'; '.join(d for d, _ in seen)} | {ans} | {', '.join(owned) or 'none'} |")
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
w(f"## {FN}: soul sources vs own-team average\n")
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
w(f"## {FN}: ability order\n")
w("From ability entries in `players[].items` (`upgrade_info >> 16`: 1 = unlock, 3/7/15 = upgrade 1/2/3).\n")
steps = {1: "unlock", 3: "T1", 7: "T2", 15: "T3"}
ab = [f"{mmss(b['game_time_s'])} {iname(b['item_id'])} {steps.get(b['upgrade_info'] >> 16, '?' + str(b['upgrade_info'] >> 16))}"
      for b in buys(F) if is_ability(b["item_id"])]
w("; ".join(ab) if ab else "(none in record)")
w("")

# ---------------------------------------------------------------- objectives
w("## Objective timeline\n")
laners = defaultdict(lambda: defaultdict(list))
for p in PLAYERS:
    laners[p.get("assigned_lane")][side(p)].append(HN[p["player_slot"]])
w("From `objectives` and `mid_boss`. 'own' / 'enemy' = whose objective fell. Lane numbers are players' "
  "`assigned_lane`: the record numbers objective lanes 1, 3, 4, and these were matched to assigned lanes 1, 4, 6 by "
  "where the attacking heroes stood (`match_paths`) at each Guardian and Walker destruction in 3 matches (consistent "
  "in all clear cases; one ambiguous). Laners: " + "; ".join(
      f"lane {ln}: own {', '.join(v['own']) or '-'} vs enemy {', '.join(v['enemy']) or '-'}"
      for ln, v in sorted(laners.items(), key=lambda x: (x[0] is None, x[0] or 0))) +
  f". `[{FN} dead]` marks events while the focus player was dead.\n")
dead_iv = [(d["game_time_s"], d["game_time_s"] + (d.get("death_duration_s") or 0)) for d in deaths]
for t, s in OBJ_EV:
    flag = f" [{FN} dead]" if any(a <= t <= b for a, b in dead_iv) else ""
    w(f"- {mmss(t)} {s}{flag}")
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
            # The record has no sample before the first one (3:00): compare only from the first sample on.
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
