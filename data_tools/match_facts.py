"""Post-match facts for one player: code computes the numbers, an LLM explains them later.

Usage:
  python data_tools/match_facts.py <match.json> --hero <HeroName> [--out <file.md>]
                        [--builds <dir>] [--assets <dir>] [--structured <dir>] [--screens <readings dir>]
  from data_tools import match_facts; text, values = match_facts.build(record, "Celeste", "<file name>")

<match.json> is the raw response of deadlock-api `/v1/matches/{match_id}/metadata` (top-level `match_info`,
`hero_build_ids`). Players are identified by hero name only: no player names or account ids are printed.
Builds are read from <builds>/<build_id>.json (`/v1/builds/{hero_id}/{build_id}`, current version, not the
version at match time). Effects and their answers come from ontology/structured/ (query.py). Field meanings
not obvious from the names come from the API's own notes ("Reading the data" in `/openapi.json`). Standard
library only.
"""
import argparse, glob, json, math, os, re, sys
from collections import Counter, defaultdict

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from game import catalog  # noqa: E402
from game import text as T  # noqa: E402
from game import record as REC  # noqa: E402
from game.errors import InputError, exits_on_input_error  # noqa: E402

DEFAULT_BUILDS = os.path.join(ROOT, "data", "matches", "builds")
DEFAULT_ASSETS = os.path.join(ROOT, "data", "api_assets")
DEFAULT_STRUCTURED = os.path.join(ROOT, "ontology", "structured")


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def build(record, hero, source="", builds=DEFAULT_BUILDS, assets=DEFAULT_ASSETS, structured=DEFAULT_STRUCTURED,
          screens=None):
    """The facts page for `hero` in a match record (the parsed `/v1/matches/{id}/metadata` response).
    -> (page text, values): values holds a few numbers the page is built from (match id, hero, team, result,
    duration, kills and net worth per team). `source` is the record's file name shown on the page; `screens` a
    readings folder for the screen-vs-record section. Raises InputError when the hero is not in the match."""
    A = argparse.Namespace(match=source, hero=hero, builds=builds, assets=assets, structured=structured,
                           screens=screens)
    raw = record
    M = raw["match_info"]
    CAT = catalog.get(api_dir=A.assets)
    HEROES = CAT.heroes_by_id
    HERO = CAT.hero_names_by_id
    ITEMS = CAT.items_by_id
    BY_CLASS = CAT.items_by_class
    COMP = CAT.components_by_id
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
    mmss = T.mmss
    def k1(v): return f"{v / 1000:.1f}k"

    def src_kind(cls):
        """Damage source class name -> bullet / melee / item / ability (by class-name prefix)."""
        if cls.startswith("citadel_weapon_") or "primary_weapon" in cls: return "bullet"   # e.g. Rem's bubblegun
        if (BY_CLASS.get(cls) or {}).get("type") == "weapon": return "bullet"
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
        if not i and cls.endswith("_crit") and BY_CLASS.get(cls[:-5]):
            return src_name(cls[:-5]) + " crit"
        if not i and cls.endswith("_dot") and BY_CLASS.get(cls[:-4]):      # e.g. Shiv's knife bleed
            return f"{BY_CLASS[cls[:-4]]['name']} (damage over time)"
        nm = i["name"] if i and not i["name"].startswith(("citadel_", "upgrade_", "ability_")) else cls
        return f"{nm} (item)" if k == "item" else nm

    PLAYERS = sorted(M["players"], key=lambda p: (p["team"], p["player_slot"]))
    SLOT = {p["player_slot"]: p for p in PLAYERS}
    HN = {p["player_slot"]: HERO.get(p["hero_id"], f"hero{p['hero_id']}") for p in PLAYERS}
    focus = [p for p in PLAYERS if HN[p["player_slot"]].lower() == A.hero.lower()]
    if not focus:
        raise InputError(f"hero {A.hero!r} not in match; heroes: {sorted(HN.values())}")
    F = focus[0]; FS = F["player_slot"]; FT = F["team"]; FN = HN[FS]
    ALLIES = [p for p in PLAYERS if p["team"] == FT]
    ENEMIES = [p for p in PLAYERS if p["team"] != FT]
    DUR = M["duration_s"]
    def side(p): return "own" if p["team"] == FT else "enemy"

    def buys(p):
        return sorted(p.get("items") or [], key=lambda x: x["game_time_s"])

    def shop_buys(p):
        return REC.shop_buys(p, is_shop)

    def inventory(p, t, strict=False):
        """Ids of the shop items held at time t (game/record.py held_buys: bought <= t, not sold <= t, components
    consumed by a held upgrade). strict: the inventory just before t."""
        return [b["item_id"] for b in REC.held_buys(p, t, is_shop, COMP, strict)]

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

    # ---------------------------------------------------------------- permanent power-up pickups
    PU_LAB = {"hp": "max health", "spirit": "spirit power", "wp": "weapon power", "firerate": "fire rate",
              "ammo": "ammo", "cd": "cooldown reduction", "range": "range", "movespeed": "move speed",
              "bulletresist": "bullet resist", "spiritresist": "spirit resist"}
    def pickups(p, t=None):
        """Counter stat -> summed `pickup_stat_values` of permanent pickups up to t (all if None), and the count."""
        c = Counter(); n = 0
        for b in p.get("power_up_buffs") or []:
            if not b.get("is_permanent"):
                continue
            stat = PU_LAB.get(b["type"].split("_permanent")[0], b["type"])
            for tt, v in zip(b.get("pickup_times_s") or [], b.get("pickup_stat_values") or []):
                if t is None or tt <= t:
                    c[stat] += v; n += 1
        return c, n
    PU_SHORT = {"max health": "HP", "spirit power": "SP", "weapon power": "WP", "fire rate": "FR", "ammo": "AM",
                "cooldown reduction": "CDR", "range": "RNG", "move speed": "MS", "bullet resist": "BR", "spirit resist": "SR"}
    # record pickup type -> the calculator's `pickups` keys (calc PICKUP_CHANNELS; move_speed, clip_pct accepted, unused)
    PU_KEY = {"max health": "health", "spirit power": "spirit_power", "weapon power": "weapon_pct",
              "fire rate": "fire_rate_pct", "cooldown reduction": "cdr", "range": "range_pct", "bullet resist": "bullet_resist",
              "spirit resist": "spirit_resist", "move speed": "move_speed", "ammo": "clip_pct"}
    def pu_args(p, t):
        """Permanent pickups taken up to t as the calculator's `pickups` / ability_numbers' `holder_pickups` object."""
        c = pickups(p, t)[0]     # move speed and ammo are left out: the tools accept them and do nothing with them
        return {PU_KEY[k]: (int(v) if float(v).is_integer() else round(v, 2)) for k, v in sorted(c.items())
                if k in PU_KEY and v and k not in ("move speed", "ammo")}
    def pu_str(c, short=False):
        return ", ".join(f"{PU_SHORT.get(k, k) if short else k} +{v:g}" for k, v in sorted(c.items(), key=lambda x: x[0])) or "none"
    def sample_stats(p, t):
        """The record's measured stats at the stats sample nearest t: max_health, tech_power, weapon_power."""
        s = min(p.get("stats") or [{}], key=lambda s: abs(s.get("time_stamp_s", 0) - t))
        return s.get("time_stamp_s", 0), s.get("max_health"), s.get("tech_power"), s.get("weapon_power")

    # ---------------------------------------------------------------- custom stats (undocumented, named in match_info)
    CUS_NAME = {c["id"]: c["name"] for c in M.get("custom_user_stats") or []}
    def cus(p, name):
        """End-of-match value of a named `custom_user_stats` entry for a player (None if absent)."""
        ids = [i for i, n in CUS_NAME.items() if n == name]
        for c in ((p.get("stats") or [{}])[-1].get("custom_user_stats") or []):
            if c.get("id") in ids:
                return c.get("value")
        return None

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

    # Path index -> match second. The API notes say sample i is not always second i ("a path can start late, stop early
    # or run at a different pace"). Measured on 3 matches: a third of the paths are longer than the match (by 2 to 120
    # samples) and the extra samples build up during the match, so one shift per player is wrong for those (in
    # 153174882 Rem drifted from +3 s at 3:10 to +35 s at 28:58). So each path gets a piecewise-linear offset through
    # anchors: (1) each of the player's deaths = the health drop to 0 whose dead run lasts death_duration_s (+-3 s), one
    # sample after the death second (the usual lag); Rejuvenator revives have short runs and are skipped; (2) the end of
    # the match = the last sample (not for a leaver); (3) each kill the player made: the sample nearest the victim's
    # recorded `killer_pos`, searched between the neighbouring anchors' offsets, kept if within 4 m. Between two anchors
    # the offset is interpolated linearly. Where the two offsets differ (span) the extra samples sit somewhere in
    # between; leaving each anchor out in turn and predicting it from its neighbours (73 cases with a span of 3 s or more,
    # 3 matches) the error was median 1.5 s, 90th percentile 3-5 s, worst 8 s. So: span <= 3 s = aligned; 4-10 s =
    # approximate (distances marked ~); > 10 s = not aligned (no positions).
    def _anchors(slot):
        pth = PATHS[slot]; hp = [h for _, _, h in pth]; p = SLOT[slot]
        runs = []
        for i in range(1, len(hp)):
            if hp[i - 1] > 0 and hp[i] <= 0:
                j = i
                while j < len(hp) and hp[j] <= 0:
                    j += 1
                runs.append((i, j - i, j >= len(hp)))
        an = [(0, 0)]; prev = 0; n_death = 0
        for d in p.get("death_details") or []:
            t, dd = d["game_time_s"], d.get("death_duration_s") or 0
            c = [st for st, ln, open_ in runs if prev - 3 <= st - t - 1 <= prev + 60 and (abs(ln - dd) <= 3 or open_)]
            if c:
                prev = min(c) - t - 1; an.append((t, prev)); n_death += 1
        if not p.get("abandon_match_time_s"):
            an.append((DUR, len(pth) - 1 - DUR))
        an = sorted(set(an))
        kills = [(d["game_time_s"], d["killer_pos"]) for v in PLAYERS for d in v.get("death_details") or []
                 if d.get("killer_player_slot") == slot and d.get("killer_pos")]
        used = 0
        for t, kp in sorted(kills):
            lo = max((o for a, o in an if a <= t), default=0); hi = min((o for a, o in an if a >= t), default=lo)
            best = None
            for i in range(max(0, t + min(lo, hi) - 2), min(len(pth), t + max(lo, hi) + 3)):
                x, y, h = pth[i]
                if h > 0:
                    e = math.hypot(x - kp["x"], y - kp["y"])
                    if best is None or e < best[0]:
                        best = (e, i)
            if best and best[0] <= 4 * UNIT_M:
                an = sorted(set(an + [(t, best[1] - t)])); used += 1
        return an, n_death, used, len(kills)

    ALIGN = {}
    for _s in PATHS:
        try:
            ALIGN[_s] = _anchors(_s)
        except (KeyError, TypeError):
            pass

    def off_at(slot, t):
        """(offset in samples, uncertainty in s) to index this player's path at game second t."""
        an = ALIGN.get(slot, ([(0, 0)],))[0]
        for (a, x), (b, y) in zip(an, an[1:]):
            if a <= t <= b:
                return (x if b == a else x + (y - x) * (t - a) / (b - a)), abs(y - x)
        return an[-1][1], 0

    def aligned(slot, t):
        return slot in PATHS and off_at(slot, t)[1] <= 10

    def approx(slot, t):
        return off_at(slot, t)[1] > 3

    def path_i(slot, t):
        return int(round(t + off_at(slot, t)[0]))

    def pos_at(slot, t):
        """(x, y) world units if the player is alive at game second t per its path, else None. Callers check
    aligned() first."""
        pth = PATHS.get(slot)
        if not pth:
            return None
        i = path_i(slot, t)
        if 0 <= i < len(pth) and pth[i][2] > 0:
            return pth[i][0], pth[i][1]
        return None

    def hp_at(slot, t):
        pth = PATHS.get(slot); i = path_i(slot, t)
        return pth[i][2] if pth and 0 <= i < len(pth) else None

    def last_pos(slot, t):
        """Last alive position at or up to 3 s before t (the death second itself can already read 0)."""
        for k in range(0, 4):
            q = pos_at(slot, t - k)
            if q:
                return q
        return None

    def dist_m(a, b): return math.hypot(a[0] - b[0], a[1] - b[1]) / UNIT_M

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
        """Coarse map position: own/enemy half by y (each team's lane-phase positions sit on its own side of y = 0), metres
    from the midline, and the nearest lane band by x (lane-phase mean x of each assigned lane; 'lanes a-b' = between
    two bands, more than 40 m from either)."""
        if not OWN_SIGN:
            return "position unknown"
        half = "own" if y * OWN_SIGN > 0 else "enemy"
        bands = sorted(LANE_X.items(), key=lambda kv: abs(kv[1] - x))
        lane = (f"lane {bands[0][0]}" if abs(bands[0][1] - x) < 40 * UNIT_M else
                f"lanes {bands[0][0]}-{bands[1][0]}" if len(bands) > 1 else "off the lanes")
        return f"{half} half {abs(y) / UNIT_M:.0f} m, {lane}"

    # ---------------------------------------------------------------- alignment check (summary up top, table if it fails)
    # For every death in the match: the victim's track at the death second (last alive sample) vs `death_pos`, and the
    # killer's track vs `killer_pos` (kill positions used as anchors are within 4 m by construction).
    ALIGN_ROWS, ALIGN_FAIL = [], []
    _worst_all, _koff, _kn, _kworst = 0, 0, 0, 0
    for _p in PLAYERS:
        _s = _p["player_slot"]
        if _s not in ALIGN:
            continue
        _an, _nd, _nk, _kt = ALIGN[_s]
        _worst = 0
        for _d in _p.get("death_details") or []:
            _q = last_pos(_s, _d["game_time_s"]); _dp = _d.get("death_pos")
            if _q and _dp and aligned(_s, _d["game_time_s"]):
                _worst = max(_worst, dist_m(_q, (_dp["x"], _dp["y"])))
        _bad = []
        for _v in PLAYERS:
            for _d in _v.get("death_details") or []:
                if _d.get("killer_player_slot") == _s and _d.get("killer_pos"):
                    _q = last_pos(_s, _d["game_time_s"]); _kp = _d["killer_pos"]
                    _e = dist_m(_q, (_kp["x"], _kp["y"])) if _q else None
                    _kn += 1
                    if _e is None or _e > 4:
                        _bad.append(f"{mmss(_d['game_time_s'])} " + (f"{_e:.0f} m" if _e is not None else "no sample"))
                        _koff += 1; _kworst = max(_kworst, _e or 0)
        _una = sum(1 for t in range(DUR) if not aligned(_s, t))
        _apx = sum(1 for t in range(DUR) if aligned(_s, t) and approx(_s, t))
        _worst_all = max(_worst_all, _worst)
        row = (f"| {HN[_s]} | {len(PATHS[_s])} | {_an[-1][1]:+d} | {_nd} of {len(_p.get('death_details') or [])} | "
               f"{_nk} of {_kt} | {_worst:.0f} m | {', '.join(_bad) or 'none'} | {_apx} | {_una} |")
        ALIGN_ROWS.append(row)
        if _una or _worst > 25:
            ALIGN_FAIL.append(row)
    ALIGN_NOTE = (f"Check over every death in the match: worst gap between a victim's aligned track and its `death_pos` "
                  f"{_worst_all:.0f} m; killer tracks off `killer_pos` by more than 4 m at {_koff} of {_kn} kills (worst "
                  f"{_kworst:.0f} m); " + (f"tracks with unaligned stretches or a death gap over 25 m: "
                                           f"{len(ALIGN_FAIL)} (table at the end)." if ALIGN_FAIL else
                                           "every track aligned for the whole match.")) if ALIGN else \
        "No position tracks in this record."

    out = []
    w = out.append

    # ---------------------------------------------------------------- deaths of everyone (used below)
    ALL_DEATHS = sorted((d["game_time_s"], p["player_slot"], d) for p in PLAYERS for d in p.get("death_details") or [])
    def dead_s(p): return sum(d.get("death_duration_s") or 0 for d in p.get("death_details") or [])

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

    # ---------------------------------------------------------------- header, result, roster
    tk = Counter(); tnw = Counter()
    for p in PLAYERS:
        tk[p["team"]] += p.get("kills", 0); tnw[p["team"]] += p.get("net_worth", 0)
    won = M.get("winning_team") == FT
    values = {"match_id": M.get("match_id"), "hero": FN, "team": FT, "won": won, "duration_s": DUR,
              "team_kills": dict(tk), "team_net_worth": dict(tnw)}
    w(f"# Match {M['match_id']}, hero {FN}: match facts\n")
    w(f"Source: deadlock-api `/v1/matches/{M['match_id']}/metadata` (raw response: `{os.path.basename(A.match)}`). "
      "Generated by `data_tools/match_facts.py`. Numbers only; no advice. Players are named by hero.\n")
    w("## How these numbers are made (stated once; sections refer back here)\n")
    w("- **Samples.** Net worth, level, souls by source and the measured stats come from `stats[]`, sampled every 3 min "
      "to 15:00, then every 5 min. Between samples net worth is interpolated linearly, but souls arrive in lumps (kills, "
      "objectives) and leave on deaths, so an in-between value can be off by up to the souls earned in that interval. "
      "`~` before a net worth = before the first sample (interpolated from 600 at 0:00).")
    w("- **Unspent souls (est.)** = net worth - full shop cost of the items held (an upgrade at its full price, its "
      "consumed components not at all). At a sample this rests only on net worth counting held items at full cost (held "
      "at all 324 player-samples of 3 matches: never negative). Between samples it carries the interpolation error above: "
      "at 74 of 572 buys in 3 matches the estimate just before the buy was below the price paid (median by 179, worst "
      "1,629). Ranges, where given, use the samples either side. Whether `net_worth` includes souls not yet secured is "
      "not documented and the record cannot settle it, so every unspent value may include unsecured souls.")
    w("- **Positions** (`match_paths`, one sample per second, health in % of max). Each track is mapped to match time "
      "through anchors (the hero's own deaths, the match end, and kill positions within 4 m); between anchors whose "
      "offsets differ by 4-10 s a distance is approximate (`~`, leave-one-out error up to 8 s), by more than 10 s the "
      "track counts as unaligned and no distance is printed. Distances are horizontal metres. A hero can move about "
      "20 m in one second (22 m seen, on a zipline), so a distance taken one second off can be off by that much; "
      "distances under about 20 m between moving heroes are not exact. " + ALIGN_NOTE)
    w("- **Damage matrix** (`damage_matrix`): cumulative per interval (the `to m:ss` columns). `stat_type` 0 = damage "
      "after resists. **Type** = the record's group sources: bullet (`Bullet`; bullet-delivered ability damage such as "
      "Haze's Fixation stacks is here), spirit (`Ability`: abilities and item procs alike), melee, other (`Misc`, "
      "`UnknownAbility`). **Source** = specific class names: gun (the hero's weapon, all fire modes), abilities, items "
      "(`(item)`), melee. **prevented** = `stat_type` 7 (`mitigated`; its dealer is the defender): damage the player's "
      "defences stopped, by kind (bullet / spirit / melee resist, barrier, immunity); **aimed** = taken + prevented. "
      "Non-hero units (troopers, objectives, neutrals) are dealer slot 0: shown separately.")
    w(f"- **Measured stats** (`tech_power` = spirit power, `weapon_power` = weapon damage %, `max_health`) are the hero's "
      "stat panel at the nearest sample, rounded down: they include permanent pickups and item bonuses that depend on "
      "the hero's own state and are on at that moment; they exclude imbue bonuses (those apply to one ability) and "
      "bonuses conditional on a target or distance, and can lag a purchase's investment step by up to about a minute "
      "(calc/record_check.py). For an imbued ability use the per-ability Spirit Power `ability_numbers` gives.")
    w("- **Tool arguments.** `souls` = net worth - 600 starting souls (with it the calculator's boon count equals the "
      "record's `level` - 1 at 311 of 324 player-samples in 3 matches). Ability tiers 0-3 in the hero's ability order "
      "1-4 (locked = 0). Imbues as 'Item:ability number'. `pickups` = permanent map pickups taken so far, in the "
      "calculator's keys.\n")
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
    if any(p.get("pings") for p in PLAYERS):
        fp = sorted(x["game_time_s"] for x in F.get("pings") or [])
        w("\nMap pings (`pings`; counts only, the `ping_type` codes are undocumented): " + ", ".join(
            f"{HN[p['player_slot']]} {len(p.get('pings') or [])}" for p in PLAYERS)
          + (f". {FN}'s at " + ", ".join(mmss(x) for x in fp[:12]) + ("..." if len(fp) > 12 else "") if fp else "") + ".")
    w("")

    # ---------------------------------------------------------------- kills by killer and victim
    PH = [(0, 600), (600, 1200), (1200, 1800), (1800, DUR + 1)]
    PH_LAB = "/".join(f"{a // 60}-{b // 60 if b <= DUR else 'end'}" for a, b in PH)
    w("## Kills by killer and victim\n")
    w(f"From every player's `death_details[].killer_player_slot` (the record names one killer, no assists). Cell = "
      f"kills, then in brackets by phase {PH_LAB} min. 'other' = deaths with no hero killer (troopers, objectives, "
      "falls).\n")
    for lab, killers, victims in (("Own-team killers (rows) x enemy victims", ALLIES, ENEMIES),
                                  ("Enemy killers (rows) x own-team victims", ENEMIES, ALLIES)):
        w(f"{lab}:\n")
        w("| killer | " + " | ".join(HN[v["player_slot"]] for v in victims) + " | total |")
        w("|---|" + "---|" * (len(victims) + 1))
        for kp_ in killers:
            cells = []; tot = 0
            for v in victims:
                ts = [d["game_time_s"] for d in v.get("death_details") or [] if d.get("killer_player_slot") == kp_["player_slot"]]
                tot += len(ts)
                cells.append(f"{len(ts)} ({'/'.join(str(sum(1 for t in ts if a <= t < b)) for a, b in PH)})" if ts else "-")
            w(f"| {HN[kp_['player_slot']]} | " + " | ".join(cells) + f" | {tot} |")
        oth = [sum(1 for d in v.get("death_details") or [] if d.get("killer_player_slot") not in SLOT) for v in victims]
        if any(oth):
            w("| other | " + " | ".join(str(x) for x in oth) + f" | {sum(oth)} |")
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

    # ---------------------------------------------------------------- team-wide fight timeline
    FIGHT_GAP_S, FIGHT_GAP_M, AFTER_S = 20, 60, 60
    def dpos(d):
        q = d.get("death_pos") or {}
        return (q["x"], q["y"]) if "x" in q else None
    fights = []
    for t, s_, d in ALL_DEATHS:
        q = dpos(d); f_ = fights[-1] if fights else None
        if f_ and t - f_[-1][0] <= FIGHT_GAP_S and (q is None or any(
                dpos(x) is None or dist_m(q, dpos(x)) <= FIGHT_GAP_M for _, _, x in f_)):
            f_.append((t, s_, d))
        else:
            fights.append([(t, s_, d)])
    w("## Fights: every hero death in the match, grouped\n")
    w(f"Rule: deaths (all players' `death_details`) are one fight when each is at most {FIGHT_GAP_S} s after the "
      f"previous one in the group and its `death_pos` is within {FIGHT_GAP_M} m of a death already in it; a group of one "
      "is a lone death. Per fight: clock span; where (centre of the death points); deaths per team with the killer the "
      "record names (one killer, no assists); **near** = heroes alive within "
      f"{FIGHT_GAP_M} m of that centre one second before the first death (aligned tracks; `~` approximate), nearest "
      f"first; objectives that fell from the first death to {AFTER_S} s after the last. `[same spot]` = two or more "
      "deaths of one team within 1 s and 5 m of each other. `own` = "
      f"{FN}'s team.\n")
    def near_list(cx, t, team_own):
        al = []
        for p2 in PLAYERS:
            if (p2["team"] == FT) != team_own:
                continue
            s2 = p2["player_slot"]
            q = pos_at(s2, t) if aligned(s2, t) else None
            if not q:
                continue
            dm = dist_m(q, cx)
            if dm <= FIGHT_GAP_M:
                al.append((dm, HN[s2] + (" (focus)" if s2 == FS else ""), "~" if approx(s2, t) else ""))
        al.sort()
        return ", ".join(f"{h} {a}{v:.0f} m" for v, h, a in al[:4]) + (f" +{len(al) - 4}" if len(al) > 4 else "") or "none"
    tally = defaultdict(Counter)
    DEATH_FIGHT = {}
    for n, f_ in enumerate(fights, 1):
        t0, t1 = f_[0][0], f_[-1][0]
        if len(f_) > 1:
            for t2, s2, _ in f_:
                DEATH_FIGHT[t2, s2] = (f"{mmss(t0)}-{mmss(t1)}" if t1 > t0 else mmss(t0)) + \
                    f" ({sum(1 for _, x, _ in f_ if SLOT[x]['team'] == FT)} own / {sum(1 for _, x, _ in f_ if SLOT[x]['team'] != FT)} enemy dead)"
        pts = [dpos(d) for _, _, d in f_ if dpos(d)]
        cx = (sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)) if pts else None
        def dl_(own):
            return ", ".join(f"{HN[s2]}{' (focus)' if s2 == FS else ''} {mmss(t2)}"
                             + (f" by {HN[d2['killer_player_slot']]}" if d2.get("killer_player_slot") in SLOT else " (no hero killer)")
                             for t2, s2, d2 in f_ if (SLOT[s2]["team"] == FT) == own) or "none"
        no = sum(1 for _, s2, _ in f_ if SLOT[s2]["team"] == FT); ne = len(f_) - no
        flags = []
        for own in (True, False):
            g = [(t2, dpos(d2), d2) for t2, s2, d2 in f_ if (SLOT[s2]["team"] == FT) == own and dpos(d2)]
            best = []
            for t2, q2, d2 in g:
                grp_ = [(t3, q3, d3) for t3, q3, d3 in g if abs(t3 - t2) <= 1 and dist_m(q2, q3) <= 5]
                if len(grp_) > len(best):
                    best = grp_
            if len(best) >= 2:
                ks = Counter(HN.get(d3.get("killer_player_slot"), "non-hero") for _, _, d3 in best)
                sp = max(dist_m(a[1], b[1]) for a in best for b in best)
                flags.append(f"[same spot] {len(best)} {'own' if own else 'enemy'} deaths at {mmss(best[0][0])}, within "
                             f"{max(a[0] for a in best) - min(a[0] for a in best)} s and {sp:.0f} m, killer "
                             + ", ".join(f"{k} x{v}" if v > 1 else k for k, v in ks.items()))
        ob = [f"{mmss(te)} {s}" for te, s in OBJ_EV if t0 <= te <= t1 + AFTER_S]
        if len(f_) == 1:
            t2, s2, d2 = f_[0]
            head = (f"- **{mmss(t0)}** lone death, {'own' if SLOT[s2]['team'] == FT else 'enemy'} {HN[s2]}"
                    f"{' (focus)' if s2 == FS else ''}" + (f" by {HN[d2['killer_player_slot']]}" if d2.get("killer_player_slot")
                                                         in SLOT else " (no hero killer)") + (f", {where(*cx)}." if cx else "."))
        else:
            head = (f"- **{mmss(t0)}" + (f"-{mmss(t1)}" if t1 > t0 else "") + f"** fight, {no} own / {ne} enemy dead"
                    + (f", {where(*cx)}" if cx else "") + f": own {dl_(True)}; enemy {dl_(False)}.")
        if cx and PATHS:
            head += f" Near: own {near_list(cx, t0 - 1, True)}; enemy {near_list(cx, t0 - 1, False)}."
        if ob:
            head += " Objectives after: " + "; ".join(ob) + "."
        if flags:
            head += " " + "; ".join(flags) + "."
        w(head)
        ph = min(t0 // 300, (DUR - 1) // 300)
        tally[ph]["own deaths"] += no; tally[ph]["enemy deaths"] += ne
        tally[ph]["fights"] += len(f_) > 1
    for te, s in OBJ_EV:
        ph = min(te // 300, (DUR - 1) // 300)
        if "Mid Boss" in s:
            tally[ph]["mid boss own" if "killed by own" in s else "mid boss enemy"] += 1
        elif s.startswith("own "):
            tally[ph]["own objectives lost"] += 1
        else:
            tally[ph]["enemy objectives lost"] += 1
    w("\nPer 5 minutes (deaths counted at the fight's first death; Guardians, Walkers, Shrines, Patron phases count as "
      "objectives; Mid Boss by the team that killed it):\n")
    w("| time | own deaths | enemy deaths | fights (2+ deaths) | own objectives lost | enemy objectives lost | Mid Boss |")
    w("|---|---|---|---|---|---|---|")
    for ph in range(0, (DUR - 1) // 300 + 1):
        c = tally[ph]
        mb = ", ".join(x for x in (f"own {c['mid boss own']}" if c["mid boss own"] else "",
                                   f"enemy {c['mid boss enemy']}" if c["mid boss enemy"] else "") if x) or "-"
        w(f"| {mmss(ph * 300)}-{mmss(min(ph * 300 + 300, DUR))} | {c['own deaths']} | "
          f"{c['enemy deaths']} | {c['fights']} | {c['own objectives lost']} | {c['enemy objectives lost']} | {mb} |")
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
    w("`unspent before` = est. unspent souls just before the buy. `imbued on` = "
      "`imbued_ability_id`; the calculator's ability number is in brackets.\n")
    w("| time | item | slot | tier | cost | imbued on | unspent before (est.) | sold or upgraded | in build |")
    w("|---|---|---|---|---|---|---|---|---|")
    def unspent_before(p, k):
        """Est. unspent just before the k-th shop buy: net worth minus items from the earlier buys still held (one
    bought in the same second counts, so a component bought and upgraded in one second is paid for once)."""
        sb_ = shop_buys(p); t = sb_[k]["game_time_s"]
        own = [b["item_id"] for b in sb_[:k] if not (b["sold_time_s"] and b["sold_time_s"] < t)]
        cons = set()
        for i in own:
            cons.update(COMP.get(i, []))
        return max(0, round(stat_at(p, "net_worth", t) - sum(icost(i) for i in own if i not in cons)))
    for k_, b in enumerate(shop_buys(F)):
        i = b["item_id"]
        inb = "" if not build else ("yes" if i in build_items else "comp" if i in build_with_comp else "no")
        u = unspent_before(F, k_)
        w(f"| {mmss(b['game_time_s'])} | {iname(i)} | {islot(i)} | T{itier(i)} | {icost(i):,} | {imbue_of(F, b)} | "
          f"{u:,} | {gone(F, b)} | {inb} |")
    if build:
        n = len(shop_buys(F)); y = sum(1 for b in shop_buys(F) if b["item_id"] in build_with_comp)
        w(f"\n{y} of {n} purchases are in the build (counting components). "
          f"Build items never bought: {', '.join(sorted(iname(i) for i in build_items if i not in {b['item_id'] for b in shop_buys(F)})) or 'none'}.")
    w("")

    # ---------------------------------------------------------------- unspent souls
    w(f"## {FN}: unspent souls (est.)\n")
    w("Method and error: 'How these numbers are made'. Just before an upgrade is bought its component is still "
      "held, so the estimate before the buy counts it (the buy costs the difference).\n")
    w("**Unsecured souls**, one cross-check: the record's own "
      "undocumented custom stat 'Unspent Gold Minutes' (name only; read here as unspent souls x minutes)"
      + (lambda v: f" is {v:,} for {FN}; the same integral of this estimate over the match is "
         f"{sum(unspent(F, t)[0] for t in range(0, DUR, 10)) * 10 / 60:,.0f} (ratio "
         f"{sum(unspent(F, t)[0] for t in range(0, DUR, 10)) * 10 / 60 / v:.2f}; over 36 players in 3 matches the ratio "
         f"was 0.91-1.67, median 1.10). A ratio above 1 fits net worth counting something the game's own measure does "
         f"not (unsecured souls would), but the stat's definition is unknown." if v else " is not in this record.")(cus(F, "Unspent Gold Minutes"))
      + "\n")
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

    def window_of(t):
        wi = next((i for i, st in enumerate(ST) if st >= t), len(ST) - 1)
        return wi, (ST[wi - 1] if wi > 0 else 0), ST[wi]

    # ---------------------------------------------------------------- deaths in context
    deaths = F.get("death_details") or []
    w(f"## {FN}: deaths in context\n")
    w("Per death, from `death_details` (one `killer_player_slot`, no assisters; `time_to_kill_s`; `death_duration_s` = "
      "time dead; `death_pos`, `killer_pos`) and:\n"
      "- who was dead at that second and when they came back (the deaths around it, grouped into fights, are under "
      "'Fights'; the record cannot say who started a fight);\n"
      "- lead-up table at 60, 30, 15 and 5 s before and at the death: where (own/enemy half and metres from the centre "
      "line, nearest lane band), health (% of max), the two nearest living allies and three nearest living enemies at "
      "any distance; 'moved' = path length over the 60 s;\n"
      "- souls lost = rise of `gold_death_loss` over the stats interval holding the death (not split when the interval "
      "holds several of the player's deaths);\n"
      "- damage in the matrix interval holding the death (`stat_type` 0, by enemy hero and from non-hero units) and "
      "lethal damage (`stat_type` 4: the damage of about the 40 s before each death, per the API notes). Both are "
      "interval totals: when an interval holds two or more of the player's deaths the line names them and the numbers "
      "are their sum, not per death. The per-second health trace is per death.\n")
    lethal = defaultdict(lambda: [0] * len(ST))
    for dl, tg, name, ser in dm_series(4, target=FS):
        if name in GROUPS or dl not in SLOT or SLOT[dl]["team"] == FT:
            continue
        lethal[dl] = [a + b for a, b in zip(lethal[dl], ser)]
    NONHERO = 0   # dealer slot of troopers, objectives, neutrals in the damage matrix
    nh_leth = [0] * len(ST)
    for dl, tg, name, ser in dm_series(4, target=FS):
        if dl not in SLOT and name not in GROUPS:
            nh_leth = [a + b for a, b in zip(nh_leth, ser)]
    taken_iv = defaultdict(lambda: [0] * len(ST))      # dealer slot (0 = non-hero) -> cumulative damage to the focus
    for dl, tg, name, ser in dm_series(0, target=FS):
        if name in GROUPS and (dl not in SLOT or SLOT[dl]["team"] != FT):
            taken_iv[dl if dl in SLOT else NONHERO] = [a + b for a, b in zip(taken_iv[dl if dl in SLOT else NONHERO], ser)]
    stimes = [0] + times
    leth_seen = {}
    for n, d in enumerate(deaths, 1):
        t = d["game_time_s"]; ks = d.get("killer_player_slot"); k = SLOT.get(ks)
        dur = d.get("death_duration_s") or 0
        est = "~" if times and t < times[0] else ""
        ttk = d.get("time_to_kill_s")
        ttk = ("n/a (no value: the record's `time_to_kill_s` is -1)" if ttk is not None and ttk < 0 else
               "n/a (not in the record)" if ttk is None else f"{ttk:.1f} s")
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
        dp = d.get("death_pos") or {}; kp = d.get("killer_pos") or {}
        if k and dp and kp:
            w(f"- Killer {dist_m((kp['x'], kp['y']), (dp['x'], dp['y'])):.0f} m from the death point at the kill "
              "(`killer_pos`, `death_pos`; horizontal).")
        dead_now = [(s2, t2 + (d2.get("death_duration_s") or 0)) for t2, s2, d2 in ALL_DEATHS
                    if s2 != FS and t2 <= t < t2 + (d2.get("death_duration_s") or 0)]
        w("- Dead at this moment: " + "; ".join(
            f"{lab} " + (", ".join(f"{HN[s2]} (back {mmss(b)})" for s2, b in dead_now if (SLOT[s2]["team"] == FT) == own)
                         or "none") for lab, own in (("own", True), ("enemy", False))) + ".")
        fx = DEATH_FIGHT.get((t, FS))
        if fx:
            w(f"- Part of the fight at {fx} (see 'Fights').")
        ob = [f"{mmss(te)} {s}" for te, s in OBJ_EV if t - 90 <= te < t]
        fell = [f"{mmss(te)} {s}" for te, s in OBJ_EV if t <= te <= t + dur]
        w(f"- Objectives: in the 90 s before {'; '.join(ob) or 'none'}; while dead ({mmss(t)}-{mmss(t + dur)}) "
          f"{'; '.join(fell) or 'none'}.")
        if PATHS and FS in PATHS:
            if not aligned(FS, t - 60) or not aligned(FS, t):
                w(f"- Lead-up: {FN}'s track is not aligned here (offset uncertain by {off_at(FS, t)[1]} s); no positions.")
            else:
                rows_l = []
                for dt in (-60, -30, -15, -5, 0):
                    tt = t + dt
                    me = (dp["x"], dp["y"]) if dt == 0 and dp else pos_at(FS, tt)
                    hpv = hp_at(FS, tt) if dt else hp_at(FS, t - 1)
                    if not me:
                        back = [x["game_time_s"] + (x.get("death_duration_s") or 0) for x in deaths
                                if x["game_time_s"] <= tt < x["game_time_s"] + (x.get("death_duration_s") or 0)]
                        rows_l.append(f"| {dt:+d} s {mmss(tt)} | " + (f"dead (back {mmss(back[0])})" if back else "no sample")
                                      + " | | | |"); continue
                    al, en, na = [], [], []
                    for p2 in PLAYERS:
                        s2 = p2["player_slot"]
                        if s2 == FS:
                            continue
                        if not aligned(s2, tt):
                            na.append(HN[s2]); continue
                        q = pos_at(s2, tt)
                        if q:
                            (al if p2["team"] == FT else en).append((dist_m(me, q), HN[s2], "~" if approx(s2, tt) else ""))
                    al.sort(); en.sort()
                    mk = "~" if approx(FS, tt) else ""
                    rows_l.append(f"| {dt:+d} s {mmss(tt)} | {mk}{where(*me)} | {hpv if hpv is not None else '?'}% | "
                                  + (", ".join(f"{h} {mk or a}{v:.0f} m" for v, h, a in al[:2]) or "none alive") + " | "
                                  + (", ".join(f"{h} {mk or a}{v:.0f} m" for v, h, a in en[:3]) or "none alive")
                                  + (f" (not aligned: {', '.join(na)})" if na else "") + " |")
                pth = PATHS[FS]; i0, i1 = path_i(FS, t - 60), path_i(FS, t)
                moved = sum(dist_m(pth[i], pth[i - 1]) for i in range(max(1, i0 + 1), min(len(pth), i1 + 1))
                            if pth[i][2] > 0 and pth[i - 1][2] > 0)
                hp10 = [hp_at(FS, t - k) for k in range(10, -1, -1)]
                w(f"- Lead-up: moved {moved:.0f} m in the 60 s before. Health each second {mmss(t - 10)}-{mmss(t)}: "
                  f"{', '.join(str(x) if x is not None else '?' for x in hp10)}.\n")
                w("| at | where | health | nearest allies | nearest enemies |")
                w("|---|---|---|---|---|")
                out.extend(rows_l)
                w("")
        if ST:
            wi, lo_, hi_ = window_of(t)
            same = [k for k, x in enumerate(deaths, 1) if window_of(x["game_time_s"])[0] == wi]
            iv = f"matrix interval {mmss(lo_)}-{mmss(hi_)}" + (
                f", shared by deaths {', '.join(map(str, same))}: sums, not per death" if len(same) > 1 else ", this death only")
            if wi in leth_seen:
                w(f"- Damage and lethal damage: as death {leth_seen[wi]} ({iv}).")
            else:
                leth_seen[wi] = n
                def dv_(ser): return ser[wi] - (ser[wi - 1] if wi else 0)
                tk = sorted(((dv_(ser), HN[dl]) for dl, ser in taken_iv.items() if dl in SLOT), reverse=True)
                con = sorted(((dv_(ser), HN[dl]) for dl, ser in lethal.items()), reverse=True)
                w(f"- Damage taken ({iv}): " + (", ".join(f"{h} {v:,}" for v, h in tk if v > 0) or "no hero")
                  + f"; non-hero units {dv_(taken_iv[NONHERO]):,}. Lethal damage: "
                  + (", ".join(f"{h} {v:,}" for v, h in con if v > 0) or "-") + f"; non-hero {dv_(nh_leth):,}.")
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
            pk = pu_args(p, t)
            if pk:
                d["pickups"] = pk
        return d, nw, tiers

    def level_near(p, t):
        s = min(p.get("stats") or [{}], key=lambda s: abs(s.get("time_stamp_s", 0) - t))
        return s.get("level"), s.get("time_stamp_s", 0)

    SNAP_T = [t for t in range(600, DUR, 600)] + [DUR]
    w("## Build at mm:ss (calculator arguments)\n")
    w("Items held (record inventory rules), ability tiers in the order "
      f"{', '.join(f'{n}. {nm}' for n, (_, nm) in enumerate(ability_slots(F), 1))}, imbues, pickups; conventions and what "
      "'measured' is: 'How these numbers are made'. The JSON is the calculator tool's input as is. A line that says "
      "'build as at m:ss' has the same items, tiers and imbues as that line: copy it and change `souls`. At a death the "
      "killer's build follows as `target_*` arguments.\n")
    def cj(d): return json.dumps(d, ensure_ascii=False, separators=(", ", ": "))
    prev_build = {}
    for t, why in sorted([(d["game_time_s"], f"death {n}") for n, d in enumerate(deaths, 1)] + [(t, "") for t in SNAP_T]):
        d, nw, tiers = snap_args(F, t)
        lk = [nm for (_, nm), x in zip(ability_slots(F), tiers) if x is None]
        lv, lt = level_near(F, t)
        key = json.dumps([d["items"], d["ability_tiers"], d.get("imbue")])
        u = unspent(F, t)[0]
        st_, mh, sp, wp = sample_stats(F, t)
        head = (f"- {mmss(t)}{' (' + why + ')' if why else ''}: net worth {nw:,.0f}, unspent est. {u:,}, record level {lv} "
                f"at {mmss(lt)}" + (f", locked: {', '.join(lk)}" if lk else "") + f"; measured at {mmss(st_)}: spirit power "
                f"{sp}, weapon power {wp}, max HP {mh}. ")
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

    # non-hero units (dealer slot 0): types and the few named sources
    nh_type = Counter(); nh_win = defaultdict(lambda: [0] * len(ST)); nh_named = Counter()
    for dl, tg, name, ser in dm_series(0, target=FS):
        if dl in SLOT:
            continue
        if name in GROUPS:
            nh_type[TYPE_OF[name]] += ser[-1]; nh_win[TYPE_OF[name]] = [a + b for a, b in zip(nh_win[TYPE_OF[name]], ser)]
        elif ser[-1]:
            nh_named[name] += ser[-1]
    nh_tot = sum(nh_type.values())

    w(f"\n## {FN}: damage taken\n")
    MIT = ["BulletResist", "SpiritResist", "MeleeResist", "Barrier", "Immunity"]
    mit_win = defaultdict(lambda: [0] * len(ST)); mit_by = defaultdict(Counter); mit_tg = defaultdict(lambda: [0] * len(ST))
    mit_tk = defaultdict(lambda: [0] * len(ST))      # (attacker slot, kind) -> prevented series
    for dl, tg, name, ser in dm_series(7, dealer=FS):
        if tg in SLOT and SLOT[tg]["team"] != FT and name.startswith("Citadel_Graph_Mitigation_"):
            k = name.replace("Citadel_Graph_Mitigation_", "")
            mit_win[k] = [a + b for a, b in zip(mit_win[k], ser)]
            mit_by[HN[tg]][k] += ser[-1]
            mit_tg[tg] = [a + b for a, b in zip(mit_tg[tg], ser)]
            mit_tk[tg, k] = [a + b for a, b in zip(mit_tk[tg, k], ser)]
    tot_dm = sum(sum(g.values()) for g in grp.values())
    all_type = Counter()
    for c in type_tot.values():
        all_type.update(c)
    w(f"Whole match: {tot_dm:,} from enemy heroes (type bullet / spirit / melee / other {shares(all_type, TN)}) and "
      f"{nh_tot:,} from non-hero units (troopers, objectives, neutrals: {pct(nh_tot, tot_dm + nh_tot)} of all damage "
      f"taken; type {shares(nh_type, TN)}"
      + (f"; named sources: " + ", ".join(f"{src_name(k)} {v:,}" for k, v in nh_named.most_common(4)) if nh_named else "")
      + "; the record names no unit for the rest). Tables below are hero damage unless a row says non-hero.\n")
    w("| enemy | taken | prevented | aimed | type: bullet / spirit / melee / other | source: gun / abilities / items / melee |")
    w("|---|---|---|---|---|---|")
    for e in sorted(ENEMIES, key=lambda e: -sum(type_tot[e["player_slot"]].values())):
        s_ = e["player_slot"]; tk_ = sum(type_tot[s_].values()); pv = mit_tg[s_][-1] if ST else 0
        w(f"| {HN[s_]} | {tk_:,} | {pv:,} | {tk_ + pv:,} | {shares(type_tot[s_], TN)} | {shares(src_tot[s_], SN)} |")
    tot_sp = sum(sum(c.values()) for c in src_tot.values())
    if not tot_dm == tot_sp == last_stat(F, 'player_damage_taken'):
        w(f"\nCheck: group sources sum to {tot_dm:,}, specific sources to {tot_sp:,}; `player_damage_taken` = "
          f"{last_stat(F, 'player_damage_taken'):,} (the API notes say they should agree; the difference is not explained).")

    # which owned or team source each prevented kind can come from
    DESC = {iid: re.sub("<[^>]+>", "", ((ITEMS[iid].get("description") or {}).get("desc") or "")) for iid in ITEMS}
    def held_ever(p, pred):
        out_ = []
        for b in shop_buys(p):
            if pred(b["item_id"]) and iname(b["item_id"]) not in [x[0] for x in out_]:
                fate = gone(p, b)
                out_.append((iname(b["item_id"]), f"{iname(b['item_id'])} {mmss(b['game_time_s'])}"
                             + (f" ({fate})" if fate and not fate.startswith("upgraded") else "")))
        return [x[1] for x in out_]
    is_imm = lambda i: bool(re.search(r"immune to bullets|immune to (all )?damage|invulnerab", DESC.get(i, ""), re.I))
    is_bar = lambda i: "barrier" in DESC.get(i, "").lower() or any(k in (ITEMS.get(i, {}).get("properties") or {})
                                                                   and ((ITEMS[i]["properties"][k] or {}).get("value") not in (None, "0"))
                                                                   for k in ("CombatBarrier",))
    def prop_val(i, k):
        try: return float(str(((ITEMS.get(i, {}).get("properties") or {}).get(k) or {}).get("value")).rstrip("m%s"))
        except (TypeError, ValueError): return 0.0
    from ontology.structured import query as Q  # noqa: E402
    Q.load(A.structured)
    EFF = Q.effects_table()
    own_bar = [f"{r['ability']} ({FN} ability" + (f", T{r['tier']}" if r["tier"] else "") + f", {r['magnitude']})"
               for r in EFF if r["source"] == FN and r["effect"] == "barrier" and r["ability"]]
    team_bar = sorted({f"{r['source']} {r['ability']}" for r in EFF if r["effect"] == "barrier" and "ally" in (r["target"] or "")
                       and r["source"] in {HN[a['player_slot']] for a in ALLIES if a is not F}})
    team_bar += [f"{HN[a['player_slot']]} {x}" for a in ALLIES if a is not F
                 for x in held_ever(a, lambda i: is_bar(i) and re.search(r"target|ally", DESC.get(i, ""), re.I))]
    br_items = held_ever(F, lambda i: prop_val(i, "BulletResist") > 0 or prop_val(i, "BulletResistBelowThreshold") > 0)
    sr_items = held_ever(F, lambda i: prop_val(i, "TechResist") > 0 or prop_val(i, "TechResistBelowThreshold") > 0)
    mr_items = held_ever(F, lambda i: prop_val(i, "MeleeResistPercent") > 0)
    pu_all = pickups(F)[0]
    w(f"\nWhere each prevented kind can come from (items {FN} bought, with time; the record books the kind, not the "
      "source): **immunity** " + (", ".join(held_ever(F, is_imm)) or "no item held grants damage immunity")
      + "; **barrier** " + (", ".join(held_ever(F, is_bar) + own_bar + [f"allies' {x}" for x in team_bar]) or "none known")
      + "; **bullet resist** " + (", ".join(br_items + ([f"pickups +{pu_all['bullet resist']:g}%"] if pu_all.get('bullet resist') else []))
                                   or "no item or pickup")
      + "; **spirit resist** " + (", ".join(sr_items + ([f"pickups +{pu_all['spirit resist']:g}%"] if pu_all.get('spirit resist') else []))
                                   or "no item or pickup")
      + "; **melee resist** " + ", ".join(mr_items + ["every bullet resist source (bullet resist also reduces melee, "
                                                      "damage_and_stacking.md)"])
      + ". Not attributable from the record for any kind: allied Walkers' aura (+15% bullet and spirit resist within "
      "28 m, macro.md) and allies' abilities.")
    if mit_by:
        w("\nPrevented, whole match, by attacker: " + "; ".join(
            f"{h}: " + ", ".join(f"{k} {v:,}" for k, v in c.most_common() if v) for h, c in mit_by.items()) + ".")
    if ST:
        w("\nBy phase (each damage-matrix interval): hero damage taken and its type shares (bullet / spirit / melee / other: "
          "the calculator's `damage_mix` keys), aimed (taken + prevented), prevented by kind, and non-hero damage taken.\n")
        mks = [k for k in MIT if mit_win[k][-1]] + sorted(k for k in mit_win if k not in MIT and mit_win[k][-1])
        w("| interval | taken | bullet | spirit | melee | other | from items | aimed | " + " | ".join(f"prev. {k}" for k in mks)
          + " | non-hero |")
        w("|---|---|---|---|---|---|---|---|" + "---|" * len(mks) + "---|")
        for i, t in enumerate(ST):
            def dv(sr): return sr[i] - (sr[i - 1] if i else 0)
            d = {k: dv(type_win[k]) for k in TN}
            tot = sum(d.values())
            m = [dv(mit_win[k]) for k in mks]
            w(f"| {mmss(ST[i - 1] if i else 0)}-{mmss(t)} | {tot:,} | " + " | ".join(pct(d[k], tot) for k in TN)
              + f" | {pct(dv(src_win['items']), tot)} | {tot + sum(m):,}" + (" | " + " | ".join(f"{x:,}" for x in m) if mks else "")
              + f" | {sum(dv(nh_win[k]) for k in TN):,} |")
    w("\nTop specific sources per enemy:\n")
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
    nh_ser = [sum(nh_win[k][i] for k in TN) for i in range(len(ST))]
    w(f"| non-hero units | " + " | ".join(f"{b - a:,}" for a, b in zip([0] + nh_ser[:-1], nh_ser)) + " |")
    hp = defaultdict(Counter)
    for dl, tg, name, ser in dm_series(2, target=FS):
        if dl in SLOT and SLOT[dl]["team"] != FT and ser[-1]:
            hp[HN[dl]][src_name(name)] += ser[-1]
    if hp:
        w(f"\nHealing prevented on {FN} (`stat_type` 2 `heal_prevented`, dealer = the enemy whose effect prevented it), "
          "end-of-match: " + "; ".join(f"{h} " + ", ".join(f"{k} {v:,}" for k, v in c.most_common()) for h, c in hp.items())
          + f". Sum {sum(sum(c.values()) for c in hp.values()):,} (stats `heal_lost` {last_stat(F, 'heal_lost'):,}). "
          f"{FN}'s own anti-heal prevented {sum(s[-1] for dl, tg, n, s in dm_series(2, dealer=FS) if tg in SLOT and SLOT[tg]['team'] != FT):,} "
          f"on enemies (stats `heal_prevented` {last_stat(F, 'heal_prevented'):,}). {FN}'s own healing (`player_healing`) "
          f"was {last_stat(F, 'player_healing'):,}.")

    # ---------------------------------------------------------------- resist that prevented damage vs its known sources
    RES_PROPS = {"BulletResist": "bullet resist", "BulletResistBelowThreshold": "bullet resist below HP threshold",
                 "TechResist": "spirit resist", "TechResistBelowThreshold": "spirit resist below HP threshold",
                 "MeleeResistPercent": "melee resist"}
    def res_of(t, lab):
        """[(item, value)] of resist values of kind lab in items held at t (conditional values included)."""
        return [(iname(i), prop_val(i, k)) for i in inventory(F, t) for k, l in RES_PROPS.items()
                if l.startswith(lab) and prop_val(i, k) > 0]
    def stack(vals):
        r = 1.0
        for v in vals:
            r *= 1 - v / 100
        return (1 - r) * 100
    if ST:
        w("\nResist that prevented damage, by interval, against its known sources. Implied resist = prevented / (taken of "
          "that type + prevented), a whole-interval average. Known = resist values of items held at the interval's end "
          "(conditional values counted in full, so an upper bound for those) and permanent pickups, stacked "
          "multiplicatively; for melee, bullet resist sources count too. Where the implied value is more than 5 points "
          "above the known one, the attackers it was booked against are named with their own implied rate: the record "
          "does not say which source prevented it.\n")
        EXCESS = []
        for kind, tk_ in (("BulletResist", "bullet"), ("SpiritResist", "spirit"), ("MeleeResist", "melee")):
            if not mit_win[kind][-1]:
                continue
            lab = tk_ + " resist"
            parts = []
            for i, t in enumerate(ST):
                def dv(sr): return sr[i] - (sr[i - 1] if i else 0)
                pv = dv(mit_win[kind])
                if not pv:
                    continue
                tkn = dv(type_win[tk_])
                src = res_of(t, tk_) + ([("pickups", pickups(F, t)[0].get(lab, 0))] if pickups(F, t)[0].get(lab) else [])
                if tk_ == "melee":
                    src += [(f"{n} (bullet)", v) for n, v in res_of(t, "bullet")] + (
                        [("bullet pickups", pickups(F, t)[0]["bullet resist"])] if pickups(F, t)[0].get("bullet resist") else [])
                known = stack(v for _, v in src)
                imp = pv / (tkn + pv) * 100
                txt = (f"{mmss(ST[i - 1] if i else 0)}-{mmss(t)} {pv:,} of {tkn + pv:,} aimed ({imp:.0f}%; known "
                       f"{known:.0f}%: " + (", ".join(f"{n} {v:g}" for n, v in src) or "none") + ")")
                if imp > known + 5:
                    EXCESS.append(t)
                    by = []
                    for e in ENEMIES:
                        es = e["player_slot"]; p_ = dv(mit_tk[es, kind])
                        tk_e = 0
                        for dl, tg, name, ser in dm_series(0, target=FS, dealer=es):
                            if name in GROUPS and TYPE_OF[name] == tk_:
                                tk_e += ser[i] - (ser[i - 1] if i else 0)
                        if p_ >= 50 and p_ / (p_ + tk_e) * 100 > known + 5:
                            by.append((p_, f"{HN[es]} {p_:,} of {p_ + tk_e:,} ({p_ / (p_ + tk_e) * 100:.0f}%)"))
                    if by:
                        txt += " [above known; booked against " + ", ".join(x for _, x in sorted(by, reverse=True)) + "]"
                parts.append(txt)
            w(f"- {lab}: " + "; ".join(parts) + ".")
        if EXCESS:
            imm_t = min([b["game_time_s"] for b in shop_buys(F) if is_imm(b["item_id"])] or [None])
            pre = [x for x in EXCESS if imm_t is None or x < imm_t]
            w(f"\nRows marked 'above known' ({len(EXCESS)}) are not explained by the record. "
              + (f"{len(pre)} of them {'ends' if len(pre) == 1 else 'end'} before {FN} held any damage-immunity item, so immunity booked as resist cannot "
                 "be the whole story" if pre else "All of them fall while an immunity item was held, so immunity booked as "
                 "resist is possible but not shown")
              + ". Candidates the record does not carry: an allied Walker's aura, allies' abilities, effects of the "
              "attacker's own kit.")
    w("")

    # ---------------------------------------------------------------- focus: damage dealt
    dd_src = Counter(); dd_tg = defaultdict(Counter); dd_win = [0] * len(ST); dd_kind = Counter()
    for dl, tg, name, ser in dm_series(0, dealer=FS):
        if tg not in SLOT or SLOT[tg]["team"] == FT:
            continue
        if name in GROUPS:
            dd_tg[tg][TYPE_OF[name]] += ser[-1]
            dd_win = [a + b for a, b in zip(dd_win, ser)]
        else:
            dd_src[src_name(name)] += ser[-1]; dd_kind[SRCS[src_kind(name)]] += ser[-1]
    if dd_src or dd_tg:
        tot_d = sum(sum(c.values()) for c in dd_tg.values())
        w(f"## {FN}: damage dealt to enemy heroes\n")
        w(f"From `damage_matrix` (`stat_type` 0, dealer {FN}, after the targets' resists). Total {tot_d:,} (group "
          f"sources summed over enemy heroes; the roster's `player_damage` is {last_stat(F, 'player_damage'):,}: two "
          f"places in the record for the same thing, which differ by up to ~2% in the matches checked, unexplained). "
          f"Source split: {shares(dd_kind, SN)} (gun / abilities / items / "
          "melee).\n")
        w("By source: " + ", ".join(f"{k} {v:,} ({pct(v, sum(dd_src.values()))})" for k, v in dd_src.most_common(12) if v) + ".\n")
        w("By target (type: bullet / spirit / melee / other): " + "; ".join(
            f"{HN[s_]} {sum(c.values()):,} ({shares(c, TN)})" for s_, c in sorted(dd_tg.items(), key=lambda x: -sum(x[1].values()))) + ".\n")
        if ST:
            w("Per interval: " + ", ".join(f"to {mmss(t)} {b - a:,}" for t, a, b in zip(ST, [0] + dd_win[:-1], dd_win)) + ".")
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
    w("The 'dealt to heroes' total is the damage matrix's group sources summed over the other team's heroes; the "
      "roster's `player_damage` is the stats field for the same thing (the two can differ by ~1-2%, unexplained; both "
      "shown when they differ by more than 0.5%).\n")
    w("| enemy | dealt to heroes, type: bullet / spirit / melee / other | source: gun / abilities / items / melee | "
      + " | ".join(f"held W/V/S at {mmss(t)}" for t in SNAP_T) + " |")
    w("|---|---|---|" + "---|" * len(SNAP_T))
    for e in ENEMIES:
        s_ = e["player_slot"]; pdmg = last_stat(e, "player_damage"); gs = sum(dealt[s_].values())
        note = f" (`player_damage` {pdmg:,})" if gs and abs(pdmg - gs) > 0.005 * gs else ""
        w(f"| {HN[s_]} | {split(dealt[s_], TN)}{note} | {shares(dealt_src[s_], SN)} | "
          + " | ".join(held_by_slot(e, t) for t in SNAP_T) + " |")
    w("\n### Enemy builds for the tools\n")
    w("One line per enemy per time, for every enemy: souls (= net worth - 600), ability tiers in ability order 1-4, items "
      "held, imbues, pickups, and the measured stat panel at the nearest sample. To use them: `what_answers` takes "
      "`hero`, `hero_items`, `hero_souls`, `ability_tiers` and, only when the line has no imbue, `spirit_power` = the "
      "measured SP (with an imbue leave it out: the measured value excludes the imbue and the tool works it out); "
      "`ability_numbers` takes `holder_hero`, `holder_items`, `holder_souls`, `holder_imbue`, `holder_pickups` (plus "
      "`name` and `tier`); the calculator takes `target_hero`, `target_souls`, `target_items`.\n")
    for e in sorted(ENEMIES, key=lambda e: -sum(type_tot[e["player_slot"]].values())):
        w(f"**{HN[e['player_slot']]}** (abilities: " + ", ".join(f"{n}. {nm}" for n, (_, nm) in enumerate(ability_slots(e), 1))
          + f"; damage to {FN} {sum(type_tot[e['player_slot']].values()):,}, kills {e.get('kills')})\n")
        for t in SNAP_T:
            d, nw, tiers = snap_args(e, t, prefix="target_")
            st_, mh, sp, wp = sample_stats(e, t)
            im = imbues_at(e, t); pk = pu_args(e, t)
            w(f"- {mmss(t)}: souls {d['target_souls']}; tiers {json.dumps([x or 0 for x in tiers])}; items "
              f"{json.dumps(d['target_items'], ensure_ascii=False)}" + (f"; imbue {json.dumps(im, ensure_ascii=False)}" if im else "")
              + (f"; pickups {cj(pk)}" if pk else "") + f"; measured at {mmss(st_)}: SP {sp}, weapon {wp}%, HP {mh}"
              + (" (SP excludes the imbue)" if im else ""))
        w("")
    def timeline(p):
        """Shop buys with times; components later consumed by an upgrade are left out (the upgrade carries its own time);
    T3+ in bold; sold items and imbues marked."""
        parts = []
        for b in shop_buys(p):
            g = gone(p, b)
            if g.startswith("upgraded"):
                continue
            i = b["item_id"]; x = f"{mmss(b['game_time_s'])} {iname(i)}"
            if itier(i) >= 3: x = f"**{x}**"
            if imbue_of(p, b): x += f" [imbued: {imbue_of(p, b).split(' (')[0]}]"
            if g: x += f" ({g})"
            parts.append(x)
        return ", ".join(parts) or "none"
    w("### Purchase times\n")
    w("Every shop buy with its time; a component later consumed by an upgrade is left out (the upgrade is listed at its "
      "own time). **Bold** = tier 3 or 4; `(sold m:ss)` where sold; `[imbued: ability]` where imbued.\n")
    for lab, ps in (("Own team", [a for a in ALLIES if a is not F]), ("Enemies", ENEMIES)):
        w(f"{lab}:\n")
        for p in ps:
            w(f"- {HN[p['player_slot']]} (final net worth {p.get('net_worth', 0):,}): {timeline(p)}")
        w("")

    # ---------------------------------------------------------------- soul sources
    SRC = [("lane creeps", ["gold_lane_creep", "gold_lane_creep_orbs"]),
           ("neutrals", ["gold_neutral_creep", "gold_neutral_creep_orbs"]),
           ("hero kills", ["gold_player", "gold_player_orbs"]),
           ("bosses/objectives", ["gold_boss", "gold_boss_orb"]),
           ("treasure", ["gold_treasure"]),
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

    # ---------------------------------------------------------------- permanent pickups
    w("## Permanent pickups (`power_up_buffs`)\n")
    w(f"Permanent stat pickups {FN} collected; enemies' totals are in their tool lines (the record gives type, times and the stat value per pickup, units as recorded: health in HP, resists and fire rate and cooldown in %, move speed "
      "in world units/s, 39.37 per m). Temporary powerups are listed by the record with no times and are left out.\n")
    w(f"{FN}: {pickups(F)[1]} pickups; {pu_str(pickups(F)[0])}.\n")
    ft_ = sorted(tt for b in F.get("power_up_buffs") or [] if b.get("is_permanent") for tt in b.get("pickup_times_s") or [])
    if ft_:
        w(f"\n{FN}'s pickup times: " + ", ".join(mmss(x) for x in ft_) + ".")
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
    mbn = len(M.get("mid_boss") or [])
    ck = {lab: sum(cus(p, "Comeback Gold Koth") or 0 for p in PLAYERS if (p["team"] == FT) == own) for lab, own in (("own", True), ("enemy", False))}
    w(f"Recorded events: objectives and Mid Boss ({mbn} Mid Boss kill{'s' if mbn != 1 else ''} in `mid_boss`). The record "
      "has no event list for the Unstable Rift or Soul Urn, so whether and when they were taken is not recorded. The only "
      "trace: the undocumented custom stat 'Comeback Gold Koth' ('koth' is the Rift's internal name, `info_koth_*` in the "
      f"API's map entities) summed per team: own {ck['own']:,}, enemy {ck['enemy']:,}.\n")
    dead_iv = [(d["game_time_s"], d["game_time_s"] + (d.get("death_duration_s") or 0)) for d in deaths]
    for t, s in OBJ_EV:
        flag = f" [{FN} dead]" if any(a <= t <= b for a, b in dead_iv) else ""
        w(f"- {mmss(t)} {s}{flag}")
    w("")

    # ---------------------------------------------------------------- position track check (only if something fails)
    if ALIGN_FAIL:
        w("## Position tracks (match_paths): tracks that did not align everywhere\n")
        w("Method in 'How these numbers are made'. Seconds counted as approximate (~) or unaligned (no positions).\n")
        w("| hero | samples | end offset | death anchors | kill anchors | worst victim error | kills off by > 4 m | approx. s | unaligned s |")
        w("|---|---|---|---|---|---|---|---|---|")
        out.extend(ALIGN_FAIL)
        w("")

    # ---------------------------------------------------------------- screen reading comparison
    if A.screens:
        w("## Screen reading vs match record\n")
        # Every frame in the folder is assumed to be this match (the OCR'd match id is often garbled).
        # A clock that disagrees by > 30 s with the capture time (median offset) is replaced by the capture estimate.
        raw_frames = []
        for f in sorted(glob.glob(os.path.join(A.screens, "tab_*.json"))):
            d = load(f)
            c = (d.get("clock") or {}).get("value")
            if not c:
                continue
            raw_frames.append((T.clock_to_s(c), T.hms_to_s(d["captured"]), d))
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
          "(same rules as game/record.py held_buys). Unknown = items the reader flagged low-confidence (not counted as "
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
    return text, values


@exits_on_input_error
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("match")
    ap.add_argument("--hero", required=True)
    ap.add_argument("--out")
    ap.add_argument("--builds", default=os.path.join(ROOT, "data", "matches", "builds"))
    ap.add_argument("--assets", default=os.path.join(ROOT, "data", "api_assets"))
    ap.add_argument("--structured", default=os.path.join(ROOT, "ontology", "structured"))
    ap.add_argument("--screens", help="data/screens/readings dir; adds the screen-vs-record section")
    A = ap.parse_args(argv)
    text, _ = build(load(A.match), A.hero, A.match, A.builds, A.assets, A.structured, A.screens)
    if A.out:
        os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
        with open(A.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {A.out} ({len(text):,} chars)")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)


if __name__ == "__main__":
    main()
