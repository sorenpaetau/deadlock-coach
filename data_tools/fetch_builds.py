"""Fetch the starting build (hero_build_id) of every player in a matches file (stdlib only).
Usage: python fetch_builds.py <matches.json> <builds_dir>
Uses /v1/builds/{hero_id}/{build_id}, which returns the build's CURRENT version (may differ from match time).
Low ids (e.g. 59) are Valve default builds the API doesn't store -> "Build not found".
"""
import json, os, sys, time, urllib.request

matches, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
pairs = sorted({(p["hero_id"], p["hero_build_id"]) for m in json.load(open(matches))
                for p in m["players"] if p.get("hero_build_id")})
ok = 0
for hero_id, build_id in pairs:
    path = os.path.join(out, f"{build_id}.json")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        continue
    url = f"https://api.deadlock-api.com/v1/builds/{hero_id}/{build_id}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "deadlock-coach/0.1"}), timeout=30) as r:
            open(path, "wb").write(r.read())
            ok += 1
    except Exception as e:
        open(path, "w").write(json.dumps({"error": str(e)}))
    time.sleep(0.15)  # be polite to a free community API
print(f"{len(pairs)} builds referenced, {ok} newly fetched into {out}")
