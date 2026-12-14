"""Download the deadlock-api asset lists into data/api_assets/ (gitignored): items.json, heroes.json, modifiers.json.

    python data_tools/fetch_api_assets.py            # skips files already there
    python data_tools/fetch_api_assets.py --force    # fetch again (after a game patch)

The calculator's record check, the post-match review and facts, the stats builder, the icon fetcher and the whole
screen reader look items and heroes up by id in these files. Three GETs to https://api.deadlock-api.com/v1/assets/,
one at a time, a second apart, with a generic User-Agent. It is a free community API: do not loop this. Standard
library only.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "api_assets")
API = "https://api.deadlock-api.com/v1/assets/"
UA = "deadlock-ontology-hobby/0.1"
NAMES = ("items", "heroes", "modifiers")


def fetch(name, path):
    req = urllib.request.Request(API + name, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
    rows = json.loads(body)                      # refuse to save an error page
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"expected a non-empty JSON list, got {type(rows).__name__}")
    tmp = path + ".part"
    with open(tmp, "wb") as f:
        f.write(body)
    os.replace(tmp, path)
    return len(rows), len(body)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--force", action="store_true", help="fetch even if the file exists")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    failed = 0
    for i, name in enumerate(NAMES):
        path = os.path.join(OUT, name + ".json")
        if os.path.exists(path) and not a.force:
            print(f"{name}.json: already there, skipped (--force to fetch again)")
            continue
        if i:
            time.sleep(1)
        try:
            n, size = fetch(name, path)
            print(f"{name}.json: {n} entries, {size:,} bytes")
        except (urllib.error.URLError, OSError, ValueError) as e:
            failed += 1
            print(f"{name}.json: failed ({e})", file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
