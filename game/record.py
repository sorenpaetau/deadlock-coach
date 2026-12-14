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
