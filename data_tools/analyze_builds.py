"""How closely do top players follow the build they started with?
Usage: python3 -I analyze_builds.py <deadlock-data/data> <matches.json> <builds_dir> <out.json>
For each player with a fetchable build: share of shop buys that are in the build, whether in-build buys
follow the build's left-to-right order, build items never bought, and off-build buys (reactive candidates).
Caveat: builds are fetched at their *current* version, which may differ from the version used in the match.
"""
import json, os, sys
from collections import Counter

DATA, MATCHES, BDIR, OUT = sys.argv[1:5]
items = json.load(open(os.path.join(DATA, "json/item-data.json")))
heroes = json.load(open(os.path.join(DATA, "json/hero-data.json")))
shop = {v["Id"]: v for v in items.values() if isinstance(v, dict) and v.get("Id") and v.get("Cost") and v.get("Name")}
key_to_id = {k: v["Id"] for k, v in items.items() if isinstance(v, dict) and v.get("Id")}
components = {v["Id"]: [key_to_id[c] for c in (v.get("Components") or []) if c in key_to_id] for v in shop.values()}
hname = {v["Id"]: v["Name"] for v in heroes.values() if isinstance(v, dict) and v.get("Id")}

def load_build(bid):
    p = os.path.join(BDIR, f"{bid}.json")
    if not os.path.exists(p):
        return None
    try:
        b = json.load(open(p))
    except Exception:
        return None
    if not isinstance(b, dict) or "hero_build" not in b:
        return None
    cats = b["hero_build"].get("details", {}).get("mod_categories", [])
    order, cat_of = [], {}
    for ci, c in enumerate(cats):
        for m in c.get("mods", []):
            iid = m.get("ability_id")
            if iid in shop and iid not in cat_of:
                order.append(iid)
                cat_of[iid] = (ci, c.get("name", "").replace("#Citadel_HeroBuilds_", ""))
    return {"name": b["hero_build"].get("name"), "order": order, "cat_of": cat_of}

def kendall_like(seq_positions):
    """Share of pairs bought in the same relative order as the build lists them (1.0 = perfectly in order)."""
    n = len(seq_positions)
    if n < 2:
        return None
    agree = sum(1 for i in range(n) for j in range(i + 1, n) if seq_positions[i] < seq_positions[j])
    return agree / (n * (n - 1) / 2)

rows = []
for m in json.load(open(MATCHES)):
    for pl in m["players"]:
        bid = pl.get("hero_build_id")
        b = load_build(bid) if bid else None
        buys = [x for x in sorted(pl.get("items") or [], key=lambda x: x["game_time_s"]) if x["item_id"] in shop]
        if not b or not b["order"] or not buys:
            rows.append({"hero": hname.get(pl["hero_id"]), "has_build": False})
            continue
        pos = {iid: i for i, iid in enumerate(b["order"])}
        for iid, i in list(pos.items()):  # a component of a build item counts as in-build, at its parent's position
            for c in components.get(iid, []):
                pos.setdefault(c, i)
        bought_ids = [x["item_id"] for x in buys]
        in_b = [i for i in bought_ids if i in pos]
        off_b = [x for x in buys if x["item_id"] not in pos]
        order_score = kendall_like([pos[i] for i in in_b])
        rows.append({
            "hero": hname.get(pl["hero_id"]), "has_build": True, "build": b["name"], "won": pl["team"] == m["winning_team"],
            "n_buys": len(bought_ids), "in_build_share": round(len(in_b) / len(bought_ids), 3),
            "order_score": None if order_score is None else round(order_score, 3),
            "build_coverage": round(len(set(in_b)) / len(b["order"]), 3),
            "off_build": [{"t": x["game_time_s"], "item": shop[x["item_id"]]["Name"], "souls": x.get("net_worth_at_buy")} for x in off_b],
        })

has = [r for r in rows if r["has_build"]]
def bucket(r):
    s = r["in_build_share"]
    return "follower (>=70% in build)" if s >= 0.7 else "loose (40-70%)" if s >= 0.4 else "freestyler (<40%)"
dist = Counter(bucket(r) for r in has)
med = lambda xs: sorted(xs)[len(xs) // 2] if xs else None
print(f"players {len(rows)} | with a fetchable build {len(has)} | without {len(rows) - len(has)}")
print("styles:", dict(dist))
print("median in-build share", med([r['in_build_share'] for r in has]),
      "| median order score", med([r['order_score'] for r in has if r['order_score'] is not None]),
      "| median build coverage", med([r['build_coverage'] for r in has]))
offc = Counter(o["item"] for r in has for o in r["off_build"])
print("most common OFF-build buys:", offc.most_common(10))
ex = max((r for r in has if 0.4 <= r["in_build_share"] < 0.7), key=lambda r: len(r["off_build"]), default=None)
if ex:
    print("\nexample loose follower:", ex["hero"], "| build:", ex["build"], "| in-build", ex["in_build_share"],
          "| order", ex["order_score"], "| off-build:", [(o["t"], o["item"]) for o in ex["off_build"]])
json.dump(rows, open(OUT, "w"), indent=1)
