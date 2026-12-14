"""Buy cases from a match record: a Snapshot and a request for each real purchase moment, the purchase kept apart.

Usage: python -X utf8 -I eval/make_buy_cases.py <match id or record path> --hero <Hero> [--out data/buy_cases]
Writes <out>/<match id>_<hero>/:
  <mm_ss>.snapshot.json   coach/snapshot.py from_record at one second before the visit's first buy
  <mm_ss>.request.txt     the live_buy request built from it (coach/request.py), as the model would read it
  answers.json            per case: what the player then bought and sold in that shop visit (the moment's answer;
                          kept out of the case files so a run cannot see it)
A shop visit is a run of shop purchases with no gap over VISIT_GAP_S seconds. A case is skipped when the record's
souls estimate at that second does not cover the visit's first purchase (net worth between the record's samples is
read on a straight line, so it can fall short); answers.json lists the skipped ones. No scoring.
"""
import argparse
import json
import os
import sys

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from coach import request as RQ  # noqa: E402
from coach import sections as SEC  # noqa: E402
from coach import snapshot as SNAP  # noqa: E402
from game import catalog  # noqa: E402
from game import record as REC  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VISIT_GAP_S = 20
LEAD_S = 1                 # the case is cut this many seconds before the visit's first buy


def visits(p, is_shop):
    """[[buy, ...], ...]: shop purchases grouped into visits."""
    out = []
    for b in REC.shop_buys(p, is_shop):
        if out and b["game_time_s"] - out[-1][-1]["game_time_s"] <= VISIT_GAP_S:
            out[-1].append(b)
        else:
            out.append([b])
    return out


def answer(p, visit, is_shop, comp, iname, icost):
    """What the visit did: items bought (a component bought and upgraded in the same visit is left as the upgrade),
    items sold, souls paid."""
    t0, t1 = visit[0]["game_time_s"], visit[-1]["game_time_s"]
    before = {b["item_id"] for b in REC.held_buys(p, t0, is_shop, comp, strict=True)}
    after = {b["item_id"] for b in REC.held_buys(p, t1, is_shop, comp)}
    bought = [iname(b["item_id"]) for b in visit if b["item_id"] in after]
    used = {c for b in visit for c in comp.get(b["item_id"], [])}
    sold = [iname(i) for i in before if i not in after and i not in used]
    return {"bought": bought, "sold": sold, "bought_all": [iname(b["item_id"]) for b in visit],
            "first_price": icost(visit[0]["item_id"])}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("match", help="match id (data/matches/<id>.json) or a record path")
    ap.add_argument("--hero", required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "buy_cases"))
    a = ap.parse_args(argv)
    path = a.match if os.path.exists(a.match) else REC.record_path(a.match)
    raw = REC.load(path)
    M = raw["match_info"]
    CAT = catalog.get()
    ITEMS, COMP = CAT.items_by_id, CAT.components_by_id
    is_shop = lambda i: ITEMS.get(i, {}).get("type") == "upgrade"
    iname = lambda i: ITEMS.get(i, {}).get("name", f"id{i}")
    icost = lambda i: int(ITEMS.get(i, {}).get("cost") or 0)
    p = next((x for x in M["players"] if CAT.hero_names_by_id.get(x["hero_id"], "").lower() == a.hero.lower()), None)
    if p is None:
        sys.exit(f"hero {a.hero!r} not in match {M['match_id']}")
    hero = CAT.hero_names_by_id[p["hero_id"]]
    out = os.path.join(a.out, f"{M['match_id']}_{hero.replace(' ', '_').replace('&', 'and')}")
    os.makedirs(out, exist_ok=True)
    D = SNAP.SR.C.Data(SNAP.SR.C.DEFAULT_DATA)
    cases, skipped = [], []
    for v in visits(p, is_shop):
        t = max(0, v[0]["game_time_s"] - LEAD_S)
        name = f"{t // 60:02d}_{t % 60:02d}"
        ans = {"case": name, "t": t, **answer(p, v, is_shop, COMP, iname, icost)}
        snap = SNAP.from_record(raw, hero, t, D)
        if snap["me"]["souls_in_hand"] < ans["first_price"]:
            skipped.append({**ans, "souls_estimate": snap["me"]["souls_in_hand"]})
            continue
        SNAP.save(os.path.join(out, name + ".snapshot.json"), snap)
        with open(os.path.join(out, name + ".request.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write(RQ.text(RQ.build("live_buy", SEC.Ctx(snap))))
        cases.append(ans)
    with open(os.path.join(out, "answers.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"match": M["match_id"], "hero": hero, "visit_gap_s": VISIT_GAP_S, "lead_s": LEAD_S,
                   "cases": cases, "skipped": skipped}, f, ensure_ascii=False, indent=1)
    print(f"{M['match_id']} {hero}: {len(cases)} cases, {len(skipped)} skipped (souls estimate short) -> "
          f"{os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    main()
