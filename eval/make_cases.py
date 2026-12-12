"""Throwaway: build 12 'guess the top player's next purchase' cases.
Usage: python -I eval/make_cases.py
Writes eval/cases/case_NN.md (no answer) and eval/labels.json (answers).
"""
import json, os, random

SEED = 20261212
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data", "deadlock-data", "data", "json")
items = json.load(open(os.path.join(D, "item-data.json"), encoding="utf-8"))
heroes = json.load(open(os.path.join(D, "hero-data.json"), encoding="utf-8"))
shop = {v["Id"]: v for v in items.values()
        if isinstance(v, dict) and v.get("Id") and v.get("Cost") and v.get("Name")}
name_to_id = {v["Name"]: i for i, v in shop.items()}
hero_name = {v["Id"]: v["Name"] for v in heroes.values() if isinstance(v, dict) and v.get("Id")}
comp_of = {i: [items[c]["Id"] for c in (v.get("Components") or []) if c in items] for i, v in shop.items()}
matches = {m["match_id"]: m for m in json.load(open(os.path.join(ROOT, "data", "sample_matches.json"), encoding="utf-8"))}
examples = [json.loads(l) for l in open(os.path.join(ROOT, "out", "sample_examples.jsonl"), encoding="utf-8")]


def sorted_buys(pl):
    return sorted(pl.get("items") or [], key=lambda x: x["game_time_s"])  # stable


def inventory(buys, t):
    """Shop items held after applying `buys` at time t: sold removed (sold strictly before t: a component sold at t is the upgrade consuming it, so still held at decision time), upgraded components consumed."""
    owned = [p["item_id"] for p in buys
             if p["item_id"] in shop and not (p["sold_time_s"] and p["sold_time_s"] < t)]
    consumed = set()
    for i in owned:
        consumed.update(comp_of.get(i, []))
    return [i for i in owned if i not in consumed]


def inv_before(pl, t):  # others: only purchases strictly before t
    return inventory([b for b in sorted_buys(pl) if b["game_time_s"] < t], t)


def snapshot(pl, t):
    s = [x for x in (pl.get("stats") or []) if x["time_stamp_s"] <= t]
    return s[-1] if s else None


def clock(s):
    return f"{int(s)//60}:{int(s)%60:02d}"


pool = []
for ex in examples:
    if not (480 <= ex["t"] <= 1800):
        continue
    iid = name_to_id.get(ex["label"])
    if iid is None:
        continue
    it = shop[iid]
    if it["Tier"] not in (2, 3, 4) or it.get("IsDisabled") or it.get("StreetBrawl"):
        continue
    m = matches[ex["match_id"]]
    cands = [p for p in m["players"] if hero_name.get(p["hero_id"]) == ex["hero"]]
    if len(cands) != 1:
        continue
    pl = cands[0]
    buys = sorted_buys(pl)
    idx = [k for k, b in enumerate(buys) if b["item_id"] == iid and b["game_time_s"] == ex["t"]]
    if len(idx) != 1:
        continue
    idx = idx[0]
    inv = inventory(buys[:idx], ex["t"])  # everything bought before this purchase (same-second earlier buys included)
    is_upgrade = any(c in inv for c in comp_of.get(iid, []))
    pool.append(dict(ex=ex, iid=iid, pl=pl, m=m, idx=idx, inv=inv, upgrade=is_upgrade))

rng = random.Random(SEED)
rng.shuffle(pool)
picked, heroes_used, matches_used = [], set(), set()
n_up = n_win = n_loss = 0
for c in pool:
    if len(picked) == 12:
        break
    h, mid, won = c["ex"]["hero"], c["ex"]["match_id"], c["ex"]["won"]
    if h in heroes_used or mid in matches_used:  # one per match -> 12 matches
        continue
    if c["upgrade"] and n_up >= 4:
        continue
    if (won and n_win >= 7) or (not won and n_loss >= 7):
        continue
    picked.append(c); heroes_used.add(h); matches_used.add(mid)
    n_up += c["upgrade"]; n_win += won; n_loss += (not won)
assert len(picked) == 12, len(picked)
print("pool", len(pool), "picked", len(picked), "non-upgrade", 12 - n_up, "wins", n_win, "losses", n_loss)

os.makedirs(os.path.join(ROOT, "eval", "cases"), exist_ok=True)
labels = {}
for n, c in enumerate(picked, 1):
    cid = f"case_{n:02d}"
    ex, pl, m = c["ex"], c["pl"], c["m"]
    t = ex["t"]

    def line(p, label, inv_ids):
        snap = snapshot(p, t)
        inv = [shop[i]["Name"] for i in inv_ids]
        nw = f"net worth {snap['net_worth']} (snapshot at {clock(snap['time_stamp_s'])})" if snap else "net worth unavailable"
        kd = f"K/D/A {snap['kills']}/{snap['deaths']}/{snap['assists']}" if snap else "K/D/A unavailable"
        return f"- {label}{hero_name.get(p['hero_id'], p['hero_id'])} | {nw} | {kd} | items: {', '.join(inv) if inv else '(none)'}"

    mates = sorted([p for p in m["players"] if p["team"] == pl["team"] and p is not pl], key=lambda p: hero_name.get(p["hero_id"], ""))
    foes = sorted([p for p in m["players"] if p["team"] != pl["team"]], key=lambda p: hero_name.get(p["hero_id"], ""))
    text = [f"# {cid}: what does the player buy next?", "",
            "Fields unavailable: souls available (unspent) is not in the data, only net worth from periodic snapshots.", "",
            "Notes:",
            "- Net worth and K/D/A come from stat snapshots taken about every 3 minutes. Each value is the latest snapshot at or "
            "before the match clock (its time is shown), so it can lag by up to 3 minutes.",
            "- Inventories are reconstructed from purchase logs: sold items removed, components already upgraded into a bigger "
            "item not listed. Ability unlocks are not listed.", "",
            f"Match clock: {clock(t)}",
            "Lobby: top-tier ranked (Eternus-level).", "",
            "## The player to advise",
            line(pl, "", c["inv"]),
            "- Souls available to spend: unavailable", "",
            "## The player's team (5 teammates)", *[line(p, "", inv_before(p, t)) for p in mates], "",
            "## Enemy team (6 players)", *[line(p, "", inv_before(p, t)) for p in foes], "",
            "Question: which single shop item (tier 2 or higher) does the first player buy next?", ""]
    open(os.path.join(ROOT, "eval", "cases", cid + ".md"), "w", encoding="utf-8").write("\n".join(text))

    buys = sorted_buys(pl)
    later = [shop[b["item_id"]]["Name"] for b in buys[c["idx"] + 1:] if b["item_id"] in shop][:2]
    it = shop[c["iid"]]
    labels[cid] = dict(item=it["Name"], tier=it["Tier"], cost=it["Cost"], next_two_items=later,
                       match_id=m["match_id"], player_slot=pl["player_slot"], hero=ex["hero"], minute=round(t / 60, 1),
                       team_won=ex["won"], upgrade_of_held_item=c["upgrade"])
    print(cid, ex["hero"], clock(t), "upgrade" if c["upgrade"] else "new", "win" if ex["won"] else "loss")

json.dump(dict(seed=SEED, cases=labels), open(os.path.join(ROOT, "eval", "labels.json"), "w", encoding="utf-8"), indent=1)

