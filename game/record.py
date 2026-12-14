"""Match records from deadlock-api: where they live, the polite fetch, and what a player held at a time.

A record is the raw response of `/v1/matches/{id}/metadata` (top-level `match_info`), saved as
data/matches/<id>.json (gitignored). The fetch sends `disable_steam=true` unless asked not to: the API then answers
from its own database and does not spend its Steam quota (3 requests per hour per IP). User-Agent
deadlock-ontology-hobby/0.1; nothing personal is sent. Standard library only.
"""
import glob
import json
import os
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MATCHES = os.path.join(ROOT, "data", "matches")
API = "https://api.deadlock-api.com"
UA = "deadlock-ontology-hobby/0.1"


# ------------------------------------------------------------------ where, and loading
def record_path(mid):
    return os.path.join(MATCHES, f"{mid}.json")


def local_records():
    """Every data/matches/<digits>.json, sorted."""
    return sorted(p for p in glob.glob(os.path.join(MATCHES, "*.json")) if os.path.basename(p).split(".")[0].isdigit())


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------ fetching
def http_get(url, timeout=120):
    """-> (status, parsed JSON or None, text, headers). Never raises for HTTP or network errors (status None for
    a network error, with the reason in text)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw, status, headers = r.read(), r.status, dict(r.headers)
    except urllib.error.HTTPError as e:
        raw, status, headers = e.read(), e.code, dict(e.headers or {})
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return None, None, f"network error: {getattr(e, 'reason', e)}", {}
    text = raw.decode("utf-8", "replace")
    try:
        obj = json.loads(text)
    except ValueError:
        obj = None
    return status, obj, text, headers


def record_url(mid, steam=False):
    return f"{API}/v1/matches/{mid}/metadata" + ("" if steam else "?disable_steam=true")


def fetch_record(mid, steam=False, tries=1, timeout=120, log=print):
    """GET the record. -> (status, parsed JSON or None, text, headers) of the last answer. Up to `tries` requests:
    a 200 or a 404 (not in the API yet) answers at once; otherwise it waits for Retry-After (at most 60 s) or 20 s
    and asks again, saying so through `log`."""
    url = record_url(mid, steam)
    for k in range(tries):
        status, obj, text, headers = http_get(url, timeout)
        if status in (200, 404) or k == tries - 1:
            return status, obj, text, headers
        ra = headers.get("Retry-After") or headers.get("retry-after")
        wait = min(float(ra), 60) if ra and ra.replace(".", "", 1).isdigit() else 20
        why = f"HTTP {status}: {text[:300]}" if status is not None else text
        log(f"try {k + 1}: {why}; waiting {wait:.0f} s")
        time.sleep(wait)


# ------------------------------------------------------------------ what a player held
def shop_buys(p, is_shop):
    """A player's shop purchases (abilities and weapons left out), in time order."""
    return [b for b in sorted(p.get("items") or [], key=lambda x: x["game_time_s"]) if is_shop(b["item_id"])]


def held_buys(p, t, is_shop, components, strict=False):
    """The purchase entries a player held at game time t: bought <= t, not sold <= t, and not a component of an
    upgrade they hold (the record sets sold_time_s for both a sale and a consumed component; a component consumed
    by a held upgrade is dropped either way). strict: just before t (bought < t, not gone < t), so a component
    consumed by an upgrade bought at t still counts. `components`: {item id: [direct component ids]}."""
    owned = [b for b in shop_buys(p, is_shop) if (b["game_time_s"] < t if strict else b["game_time_s"] <= t)
             and not (b.get("sold_time_s") and (b["sold_time_s"] < t if strict else b["sold_time_s"] <= t))]
    consumed = set()
    for b in owned:
        consumed.update(components.get(b["item_id"], []))
    return [b for b in owned if b["item_id"] not in consumed]


# ------------------------------------------------------------------ a player at a time
START_SOULS = 600          # economy_and_slots.md: thresholds count souls earned after the 600 starting souls
STEP_TIER = {1: 0, 3: 1, 7: 2, 15: 3}     # ability entry upgrade_info >> 16 -> tier (data_tools/match_facts.py)
WALKER_IDS = range(5, 9)                   # team_objective_id of the Walkers (match_facts.py obj_name)
DAMAGE_GROUP_TYPE = {"Bullet": "bullet", "Ability": "spirit", "Melee": "melee", "Misc": "untyped",
                     "UnknownAbility": "untyped"}


def _series(p, key):
    return [(0, START_SOULS if key == "net_worth" else 0)] + [(s["time_stamp_s"], s.get(key, 0) or 0)
                                                               for s in p.get("stats") or []]


def stat_at(p, key, t):
    """A stats series at t, straight between the samples either side (net worth starts at the 600 starting souls).
    Between two samples this reads the later one: an estimate of the value the game showed at t."""
    pts = _series(p, key)
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return v0 if t1 == t0 else v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return pts[-1][1]


def stat_before(p, key, t):
    """(sample time, value) of the last stats sample at or before t."""
    return max(((ts, v) for ts, v in _series(p, key) if ts <= t), key=lambda x: x[0])


def stat_bracket(p, key, t):
    """(value at the last sample at or before t, value at the first sample at or after t): what the record can say
    about t between two samples."""
    pts = _series(p, key)
    lo = max((x for x in pts if x[0] <= t), key=lambda x: x[0])
    hi = min((x for x in pts if x[0] >= t), key=lambda x: x[0], default=pts[-1])
    return lo[1], hi[1]


def tiers_at(p, t, slot_ids, is_ability):
    """[tier 0-3, or None while locked] per ability slot id at t, from the ability entries in `items`."""
    best = {}
    for b in p.get("items") or []:
        if is_ability(b["item_id"]) and b["game_time_s"] <= t:
            st = STEP_TIER.get((b.get("upgrade_info") or 0) >> 16)
            if st is not None:
                best[b["item_id"]] = max(best.get(b["item_id"], -1), st)
    return [best.get(i) for i in slot_ids]


def deaths_before(p, t):
    """A player's deaths at or before t, in time order."""
    return sorted((d for d in p.get("death_details") or [] if d["game_time_s"] <= t), key=lambda d: d["game_time_s"])


def walkers_down(match_info, team, t):
    """How many of `team`'s Walkers were destroyed by t."""
    return sum(1 for o in match_info.get("objectives") or [] if o.get("team") == team
               and o.get("team_objective_id") in WALKER_IDS and o.get("destroyed_time_s")
               and o["destroyed_time_s"] <= t)


def source_type(name, weapon_classes=()):
    """A specific damage source's type by its class name [inferred]: a weapon class bullet, melee melee, an item
    untyped (items deal either), any other ability spirit (a few abilities deal bullet damage; they count as spirit)."""
    if name.startswith("citadel_weapon_") or "primary_weapon" in name or name in weapon_classes:
        return "bullet"
    if "melee" in name:
        return "melee"
    if name.startswith("upgrade_"):
        return "untyped"
    return "spirit"


def damage_to(match_info, target_slot, stat_type, t, weapon_classes=()):
    """-> (sample time, {dealer slot: {type: damage}}): cumulative damage to a player by dealer and type at the last
    damage-matrix sample at or before t. stat_type 0 (all damage) from its group sources (DAMAGE_GROUP_TYPE); other
    stat types carry only specific sources, typed by source_type: 4 = lethal (about the 40 s before each death, per
    the API notes). Arrays are cumulative and right-aligned."""
    DM = match_info.get("damage_matrix") or {}
    ST = DM.get("sample_time_s") or []
    SD = DM.get("source_details") or {}
    idx = max((i for i, s in enumerate(ST) if s <= t), default=None)
    out = {}
    if idx is None:
        return None, out
    n = len(ST)
    for d in DM.get("damage_dealers") or []:
        for s in d["damage_sources"]:
            k = s["source_details_index"]
            name = SD["source_name"][k]
            if SD["stat_type"][k] != stat_type:
                continue
            if stat_type == 0:
                ty = DAMAGE_GROUP_TYPE.get(name)
            else:
                ty = None if name in DAMAGE_GROUP_TYPE else source_type(name, weapon_classes)
            if ty is None:
                continue
            for tp in s["damage_to_players"]:
                if tp["target_player_slot"] != target_slot:
                    continue
                arr = tp["damage"] or []
                full = [0] * (n - len(arr)) + list(arr)
                if full[idx]:
                    c = out.setdefault(d["dealer_player_slot"], {})
                    c[ty] = c.get(ty, 0) + full[idx]
    return ST[idx], out
