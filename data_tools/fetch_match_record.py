"""Fetch one match record from deadlock-api (stdlib only, polite).

    python data_tools/fetch_match_record.py MATCH_ID [--out data/matches/MATCH_ID.json] [--tries 3]

GET https://api.deadlock-api.com/v1/matches/{id}/metadata (all includes) with User-Agent
deadlock-ontology-hobby/0.1. A few tries at most, waiting for Retry-After (capped at 60 s) or 20 s between them;
gives up with a message when the API does not have the match yet (it has taken from 13 minutes to 2 hours after a
match ended). Writes the file only on success.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

UA = "deadlock-ontology-hobby/0.1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fetch(mid, tries=3):
    url = f"https://api.deadlock-api.com/v1/matches/{int(mid)}/metadata"
    last = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return json.load(r), None
        except urllib.error.HTTPError as e:
            body = e.read()[:300].decode("utf-8", "replace")
            last = f"HTTP {e.code}: {body}"
            if e.code == 404:
                return None, last + " (not in the API yet)"
            wait = e.headers.get("retry-after")
            wait = min(float(wait), 60) if wait and wait.replace(".", "", 1).isdigit() else 20
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last, wait = f"network error: {e}", 20
        if k < tries - 1:
            print(f"try {k + 1}: {last}; waiting {wait:.0f} s", flush=True)
            time.sleep(wait)
    return None, last


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("match_id")
    ap.add_argument("--out")
    ap.add_argument("--tries", type=int, default=3)
    a = ap.parse_args()
    out = a.out or os.path.join(ROOT, "data", "matches", f"{int(a.match_id)}.json")
    data, err = fetch(a.match_id, a.tries)
    if data is None:
        print(f"{a.match_id}: not fetched: {err}")
        sys.exit(1)
    if not (data.get("match_info") or {}).get("players"):
        print(f"{a.match_id}: answer has no match_info.players; not saved")
        sys.exit(1)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f)
    print(f"saved {out} ({os.path.getsize(out):,} bytes)")


if __name__ == "__main__":
    main()
