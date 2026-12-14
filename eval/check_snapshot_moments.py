"""Nothing lost: the facts of the old <buy_moment> block (text, from before coach/snapshot.py) against the Snapshot
built for the same shop frame now.

    python -X utf8 eval/check_snapshot_moments.py OLD_DIR NEW_DIR [OLD_DIR NEW_DIR ...]

OLD_DIR holds old buy requests (<frame>.txt with a <buy_moment> block, e.g. data/goldens/base/buy/match3_round5);
NEW_DIR holds the new <frame>.snapshot.json (live/buy_session.py --write, e.g. data/buy_tests/sections_v1/...).
Compared per frame: souls in hand, own items, free slots, level, ability tiers, alive or dead and respawn seconds,
each build tile's mark, each enemy's items and their read age, the soul gap, the death count and the damage
tally (total, by type, by enemy). Prints every mismatch; exit code 1 when there is one.
Both inputs live under data/ (gitignored); the script itself has no data in it.
"""
import glob
import json
import os
import re
import sys

NUM = r"[+-]?[\d,]+"


def n(s):
    return int(s.replace(",", "").replace("+", ""))


def block(path):
    t = open(path, encoding="utf-8").read()
    m = re.search(r"<buy_moment>\n(.*?)\n</buy_moment>", t, re.S)
    return m.group(1) if m else None


def old_facts(b):
    f = {}
    m = re.search(r"^Souls in hand: (" + NUM + ")", b, re.M)
    f["souls_in_hand"] = n(m.group(1)) if m else None
    m = re.search(r"^Own items \[HUD read\]: (\d+) read(?:, (\d+) cell\(s\) not read)?: (.*)\.$", b, re.M)
    f["items"] = sorted(x.strip() for x in m.group(3).split(",")) if m and int(m.group(1)) else []
    f["items_unread"] = int(m.group(2) or 0) if m else None
    m = re.search(r"^Slots: (\d+) usable .*?, (\d+) filled, (\d+) free now", b, re.M)
    f["slots"] = (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None
    m = re.search(r"^Level: the HUD shows \d+; that is level (\d+)", b, re.M)
    f["level"] = int(m.group(1)) if m else None
    m = re.search(r"^Your abilities \[[^\]]*\]: (.*?)\. Unspent", b, re.M)
    f["tiers"] = {}
    if m:
        for part in m.group(1).split("; "):
            mm = re.match(r"(.*) (T(\d)|not unlocked|not read)$", part.strip())
            if mm:
                f["tiers"][mm.group(1)] = int(mm.group(3)) if mm.group(3) else (-1 if "unlocked" in mm.group(2) else None)
    f["alive"] = bool(re.search(r"^Alive at the shop", b, re.M))
    m = re.search(r"respawn in (\d+) s", b)
    f["respawn_in_s"] = int(m.group(1)) if m and not f["alive"] else None
    f["marks"] = {}
    for m in re.finditer(r"^  \d+\. [^:]*: (.*)$", b, re.M):
        for tile in m.group(1).split(" | "):
            mm = re.match(r"(.+?)(?: T\d)? \[(.*)\]$", tile.strip())
            if not mm:
                mm = re.match(r"(.+?) T\d$", tile.strip())
                if mm:
                    f["marks"][mm.group(1)] = None
                continue
            it, mk = mm.group(1), mm.group(2)
            f["marks"][it] = ("owned" if mk == "OWNED" else "inside" if mk.startswith("in ") else
                              "shop_owned" if mk.startswith("shop mark") else "sold" if mk.startswith("sold") else
                              "unread" if mk.startswith("?") else None)
    f["enemies"] = {}
    sec = re.search(r"^Enemy items \[.*?\n((?:  .*\n?)*)", b, re.M)
    for m in re.finditer(r"^  (\S[^\[]*?) \[as of ([\d:]+), (\d+) s before this moment\]: (.*)$",
                         sec.group(1) if sec else "", re.M):
        rest = m.group(4)
        new = None
        mm = re.search(r"; new since (?:[\d:]+|the previous shop moment): (.*)$", rest)
        if mm:
            rest = rest[:mm.start()]
            # "no newer readable list" = the same list as at the previous shop moment: nothing new
            new = [] if mm.group(1) in ("none", "no newer readable list") else sorted(x.strip() for x in mm.group(1).split(","))
        rest = re.sub(r"; covered on reads since [\d:]+$", "", rest)
        f["enemies"][m.group(1)] = {"items": sorted(x.strip() for x in rest.split(",")), "age": int(m.group(3)),
                                    "new": new}
    m = re.search(r"^Soul gap at the Tab read [\d:]+ \(us minus them\): (" + NUM + ")", b, re.M)
    f["gap"] = n(m.group(1)) if m else None
    m = re.search(r"^Your deaths: (\d+)", b, re.M)
    f["deaths"] = int(m.group(1)) if m else None
    m = re.search(r"so it is at least (\d+)\.", b)        # dead on the shop frame, the death not read yet
    if m:
        f["deaths"] = int(m.group(1))
    m = re.search(r"^Damage tally over the (\d+) death panel\(s\).*total (" + NUM + r")\.", b, re.M)
    f["tally"] = None
    if m:
        t = {"panels": int(m.group(1)), "total": n(m.group(2)), "by_type": {}, "by_enemy": {}}
        mm = re.search(r"^  By type: (.*)\.$", b[m.end():], re.M)
        for part in (mm.group(1).split("; ") if mm else []):
            p = re.match(r"(.*?) (" + NUM + r") \(", part)
            if p:
                key = "hidden" if p.group(1).startswith("hidden") else p.group(1)
                t["by_type"][key] = n(p.group(2))
        mm = re.search(r"^  By enemy: (.*)\.$", b[m.end():], re.M)
        for part in re.split(r"\); ", mm.group(1) if mm else ""):
            p = re.match(r"(.*?) (" + NUM + r") \(", part)
            if p:
                t["by_enemy"][p.group(1)] = n(p.group(2))
        f["tally"] = t
    return f


def new_facts(s):
    me = s["me"]
    f = {"souls_in_hand": me["souls_in_hand"], "items": sorted(me["items"]), "items_unread": me["items_unread"],
         "slots": (me["slots"]["usable"], me["slots"]["filled"], me["slots"]["free"])
         if me["slots"]["usable"] is not None else None,
         "level": me["level"], "tiers": {a["name"]: a["tier"] for a in me["abilities"] if a["tier"] is not None},
         "alive": me["alive"], "respawn_in_s": me["respawn_in_s"],
         "marks": {t["item"]: t["mark"] for c in (s["plan"].get("categories") or []) for t in c["tiles"]},
         "enemies": {e["hero"]: {"items": sorted(e["items"]), "age": e["items_age_s"],
                                 "new": None if e.get("new_items") is None else sorted(e["new_items"])}
                     for e in s["enemies"] if e["items"] is not None},
         "gap": s["score"].get("gap"), "deaths": s["deaths"]["count"], "tally": None}
    t = s.get("damage_taken")
    if t:
        by_type = {k: v for k, v in t["by_type"].items() if v}
        if t["hidden"]:
            by_type["hidden"] = t["hidden"]
        f["tally"] = {"panels": t["panels"], "total": t["total"], "by_type": by_type,
                      "by_enemy": {h: sum(v.values()) for h, v in t["by_enemy"].items()}}
    return f


def compare(o, nw):
    out = []
    for key in ("souls_in_hand", "items", "items_unread", "slots", "level", "alive", "respawn_in_s", "gap", "deaths"):
        if o[key] != nw[key]:
            out.append(f"{key}: old {o[key]!r} new {nw[key]!r}")
    for a, t in o["tiers"].items():
        if nw["tiers"].get(a) != t:
            out.append(f"ability {a}: old T{t} new {nw['tiers'].get(a)!r}")
    for it, mk in o["marks"].items():
        if it not in nw["marks"]:
            out.append(f"build tile {it}: in the old block, not in the Snapshot")
        elif nw["marks"][it] != mk:
            out.append(f"build tile {it}: old mark {mk!r} new {nw['marks'][it]!r}")
    for it in nw["marks"]:
        if it not in o["marks"]:
            out.append(f"build tile {it}: in the Snapshot, not in the old block")
    for h, e in o["enemies"].items():
        x = nw["enemies"].get(h)
        if x is None:
            out.append(f"enemy {h}: items in the old block, not in the Snapshot")
            continue
        for k in ("items", "age", "new"):
            if e[k] != x[k]:
                out.append(f"enemy {h} {k}: old {e[k]!r} new {x[k]!r}")
    for h in nw["enemies"]:
        if h not in o["enemies"]:
            out.append(f"enemy {h}: items in the Snapshot, not in the old block")
    if (o["tally"] is None) != (nw["tally"] is None):
        out.append(f"damage tally: old {o['tally']!r} new {nw['tally']!r}")
    elif o["tally"]:
        for k in ("panels", "total", "by_type", "by_enemy"):
            if o["tally"][k] != nw["tally"][k]:
                out.append(f"tally {k}: old {o['tally'][k]!r} new {nw['tally'][k]!r}")
    return out


def main(argv):
    if len(argv) < 2 or len(argv) % 2:
        print(__doc__)
        return 2
    bad = total = 0
    for old_dir, new_dir in zip(argv[::2], argv[1::2]):
        for p in sorted(glob.glob(os.path.join(old_dir, "shop_*.txt"))):
            frame = os.path.basename(p)[:-4]
            sp = os.path.join(new_dir, frame + ".snapshot.json")
            b = block(p)
            total += 1
            if b is None or not os.path.exists(sp):
                print(f"{frame}: {'no <buy_moment> block' if b is None else 'no snapshot'}")
                bad += 1
                continue
            diffs = compare(old_facts(b), new_facts(json.load(open(sp, encoding="utf-8"))))
            print(f"{frame}: " + ("same" if not diffs else f"{len(diffs)} mismatch(es)"))
            for d in diffs:
                print("   " + d)
            bad += bool(diffs)
    print(f"{total - bad} of {total} moments: every fact checked is the same")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
