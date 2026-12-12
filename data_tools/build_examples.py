"""Turn match metadata into next-purchase prediction examples (the 'next token' for itemization).
Usage: python3 -I build_examples.py <deadlock-data/data> <matches.json> <out.jsonl>
Each example = state at the moment a player buys a shop item; label = that item.
State: hero, game time, souls at buy, own current items, each enemy hero + their current items.
"""
import json, os, sys
from collections import Counter

DATA, MATCHES, OUT = sys.argv[1:4]
items = json.load(open(os.path.join(DATA, "json/item-data.json")))
heroes = json.load(open(os.path.join(DATA, "json/hero-data.json")))
shop = {v["Id"]: v for v in items.values() if isinstance(v, dict) and v.get("Id") and v.get("Cost") and v.get("Name")}
hero_name = {v["Id"]: v["Name"] for v in heroes.values() if isinstance(v, dict) and v.get("Id")}
comp_of = {v["Id"]: [items[c]["Id"] for c in (v.get("Components") or []) if c in items] for v in shop.values()}

matches = json.load(open(MATCHES))
ex, unmapped, non_shop = [], Counter(), 0

def inventory(purchases, t):
    """Shop items owned at time t: bought before t, not sold before t, not consumed by an upgrade before t."""
    owned = []
    for p in purchases:
        if p["game_time_s"] > t or p["item_id"] not in shop:
            continue
        if p["sold_time_s"] and p["sold_time_s"] <= t:
            continue
        owned.append(p["item_id"])
    consumed = set()
    for i in owned:
        consumed.update(comp_of.get(i, []))
    return [i for i in owned if i not in consumed]

for m in matches:
    win = m.get("winning_team")
    for pl in m["players"]:
        buys = sorted(pl.get("items") or [], key=lambda x: x["game_time_s"])
        enemies = [e for e in m["players"] if e["team"] != pl["team"]]
        for b in buys:
            iid = b["item_id"]
            if iid not in shop:
                non_shop += 1  # ability unlocks/upgrades also appear in this list
                continue
            t = b["game_time_s"]
            ex.append({
                "match_id": m["match_id"], "patch_badge": m.get("average_badge"),
                "won": pl["team"] == win,
                "hero": hero_name.get(pl["hero_id"], pl["hero_id"]),
                "t": t, "souls_at_buy": b.get("net_worth_at_buy"),
                "own": [shop[i]["Name"] for i in inventory(buys, t - 1)],
                "enemies": {hero_name.get(e["hero_id"], e["hero_id"]):
                            [shop[i]["Name"] for i in inventory(sorted(e.get("items") or [], key=lambda x: x["game_time_s"]), t)]
                            for e in enemies},
                "label": shop[iid]["Name"],
            })

with open(OUT, "w") as f:
    for e in ex:
        f.write(json.dumps(e) + "\n")

labels = Counter(e["label"] for e in ex)
print(f"matches {len(matches)}, players {sum(len(m['players']) for m in matches)}, "
      f"shop-purchase examples {len(ex)} (~{len(ex)/max(1,sum(len(m['players']) for m in matches)):.1f}/player), "
      f"non-shop entries skipped {non_shop}")
print("distinct labels", len(labels), "| top 8:", labels.most_common(8))
mid = [e for e in ex if 900 <= e["t"] <= 1200]
if mid:
    e = mid[len(mid)//2]
    print("\nSAMPLE EXAMPLE (mid-game):")
    print(json.dumps({k: e[k] for k in ("hero", "t", "souls_at_buy", "won", "own", "enemies", "label")}, indent=1))
