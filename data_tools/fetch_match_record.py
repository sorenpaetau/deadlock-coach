"""Fetch one match record from deadlock-api (stdlib only, polite).

    python data_tools/fetch_match_record.py MATCH_ID [--out data/matches/MATCH_ID.json] [--tries 3] [--steam]

GET https://api.deadlock-api.com/v1/matches/{id}/metadata?disable_steam=true (all includes) with User-Agent
deadlock-ontology-hobby/0.1, through game/record.py (the same fetch coach/review.py uses). disable_steam=true: the
API answers from its own database and does not spend its Steam quota (3 per hour); --steam asks it to fetch from
Steam. A few tries at most, waiting for Retry-After (capped at 60 s) or 20 s between them; gives up with a message
when the API does not have the match yet (it has taken from 13 minutes to 2 hours after a match ended). Writes the
file only on success.
"""
import argparse
import json
import os
import sys

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from game import record as REC  # noqa: E402


def fetch(mid, tries=3, steam=False):
    """-> (record, None) or (None, why)."""
    status, obj, text, _ = REC.fetch_record(int(mid), steam, tries, log=lambda m: print(m, flush=True))
    if status == 200 and obj is not None:
        return obj, None
    if status is None:
        return None, text
    why = f"HTTP {status}: {text[:300]}"
    return None, why + (" (not in the API yet)" if status == 404 else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("match_id")
    ap.add_argument("--out")
    ap.add_argument("--tries", type=int, default=3)
    ap.add_argument("--steam", action="store_true", help="let deadlock-api fetch the match from Steam if it lacks it")
    a = ap.parse_args()
    out = a.out or REC.record_path(int(a.match_id))
    data, err = fetch(a.match_id, a.tries, a.steam)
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
