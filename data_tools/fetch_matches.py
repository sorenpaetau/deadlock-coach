"""Pull ranked match metadata from deadlock-api.com (stdlib only).
Usage: python fetch_matches.py <out.json> [--days 7] [--min-badge 111] [--limit 25] [--no-stats]
Badges: tier*10 + subtier; 111+ = Eternus, 101+ = Ascendant and up.
Full includes (items + stats) are ~0.4 MB per match; keep --limit small or use the API's daily Parquet dumps for bulk.
"""
import argparse, json, time, urllib.parse, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--days", type=int, default=7)
ap.add_argument("--min-badge", type=int, default=111)
ap.add_argument("--limit", type=int, default=25)
ap.add_argument("--no-stats", action="store_true")
a = ap.parse_args()

params = {
    "include_info": "true", "include_player_info": "true", "include_player_items": "true",
    "include_player_stats": "false" if a.no_stats else "true",
    "game_mode": "normal", "match_mode": "ranked", "min_average_badge": a.min_badge,
    "min_unix_timestamp": int(time.time()) - a.days * 86400,
    "limit": a.limit, "order_by": "match_id", "order_direction": "desc",
}
url = "https://api.deadlock-api.com/v1/matches/metadata?" + urllib.parse.urlencode(params)
with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "deadlock-coach/0.1"}), timeout=120) as r:
    data = json.load(r)
json.dump(data, open(a.out, "w"))
print(f"saved {len(data)} matches to {a.out}")
