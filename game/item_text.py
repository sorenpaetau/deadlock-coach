"""Shop item text from the game files, as people read it: one entry per item with its description, card stats,
Enhanced / Corrupted deltas and what it builds into. The coach's tools and the generated page out/items.md
(ontology/build_corpus.py) both come from here, so the page is only a view for people and nothing parses it back.

    entries(cat)          [{name, key, slot, tier, cost, act, desc, stats, into, lines}] in page order
    entry(cat, name)      one of them, by item name (case-insensitive), or None
    page(cat)             the whole page as text (out/items.md, and the review's `--items full`)

Standard library only. Text cleaning: game/catalog.py clean_text; descriptions: Catalog.item_text.
"""
import re

from game.catalog import clean_text, camel

SLOT = {"Weapon": "Weapon", "Armor": "Vitality", "Tech": "Spirit"}
TRIVIAL_SCALE = {"range", "duration", "cooldown", "charge_cooldown", "max_charges"}


def label(L, key, fallback=None):
    for k in (f"{key}_label", f"{key}_postvalue_label"):
        if L.get(k):
            return clean_text(L[k])
    return fallback or camel(key)


def unit(L, key):
    u = L.get(f"{key}_postfix", "")
    return "" if u.startswith("{") else u


def scale_str(sc):
    if not sc:
        return ""
    out = []
    for s in (sc if isinstance(sc, list) else [sc]):
        typ, v = s.get("Type"), s.get("Value")
        if typ in TRIVIAL_SCALE and v == 1:
            continue
        if typ == "spirit":
            out.append(f"+{v}×Spirit Power")
        elif typ == "weapon_damage_increase":
            out.append(f"+{v}×Weapon Damage bonus")
        elif typ == "power_increase":
            out.append(f"+{v}/boon")
        elif typ:
            out.append(f"{typ}×{v}")
    return f" ({', '.join(out)})" if out else ""


def val(L, key, v, name=None):
    if isinstance(v, dict):
        base, sc = v.get("Value"), v.get("Scale")
    else:
        base, sc = v, None
    if isinstance(base, (int, float)):
        base = round(base, 3)
        sign = "+" if (isinstance(base, (int, float)) and base > 0 and L.get(f"{key}_prefix", "").startswith("+")) else ""
    else:
        sign = ""
    u = "" if isinstance(base, str) else unit(L, key)
    return f"{name or label(L, key)} {sign}{base}{u}{scale_str(sc)}"


def deltas(L, d):
    if not d:
        return ""
    seen = []
    for k, v in d.items():
        if k == "DescKey":
            continue
        r = val(L, k, v)
        if r not in seen:
            seen.append(r)
    return "; ".join(seen)


def card_stats(L, card):
    parts = []
    for ik in sorted(k for k in card if k.startswith("Info")):
        info = card[ik] or {}
        main = info.get("Main") or []
        if isinstance(main, dict):
            main = main.get("Props", [])
        props = list(main) + list(info.get("Alt") or [])
        stats = [val(L, p["Key"], p, p.get("Name")) for p in props if p.get("Key") and p.get("Value") != -1]
        cd = info.get("Cooldown")
        if cd:
            stats.append(f"Cooldown {cd.get('Value', cd) if isinstance(cd, dict) else cd}s")
        if stats:
            parts.append(f"{info.get('Type') or 'Stats'}: " + ", ".join(stats))
    return parts


def entries(cat):
    """Every shop item in page order (slot, tier, name) with its page lines."""
    L, shop, raw = cat.L, cat.shop, cat.items_raw
    name_of = {k: v["Name"] for k, v in raw.items() if isinstance(v, dict) and v.get("Name")}
    into = {}
    for k, v in shop.items():
        for c in v.get("Components") or []:
            into.setdefault(c, []).append(v["Name"])
    out = []
    for key, v in sorted(shop.items(), key=lambda kv: (["Weapon", "Armor", "Tech"].index(kv[1]["Slot"]),
                                                       kv[1]["Tier"], kv[1]["Name"])):
        tag = " · Imbue (applies to one chosen ability)" if v.get("IsImbue") else ""
        act = f"{v.get('Activation')}{tag}"
        lines = [f"### {v['Name']} — {act}"]
        if v.get("Components"):
            lines.append("Upgrades from: " + ", ".join(name_of.get(c, c) for c in v["Components"]))
        if into.get(key):
            lines.append("Upgrades into: " + ", ".join(into[key]))
        d = cat.item_text(key)
        if d:
            lines.append(d)
        stats = card_stats(L, cat.icards.get(key, {}))
        lines += stats
        if v.get("PropertyUpgrades"):
            lines.append("Enhanced: " + deltas(L, v["PropertyUpgrades"]))
        if v.get("CorruptedUpgrades"):
            lines.append("Corrupted: " + deltas(L, v["CorruptedUpgrades"]))
        out.append({"name": v["Name"], "key": key, "slot": SLOT[v["Slot"]], "tier": str(v["Tier"]),
                    "cost": str(v["Cost"]), "act": act, "desc": d, "stats": [x.strip() for x in stats],
                    "into": ", ".join(into.get(key, [])), "lines": lines})
    return out


def page(cat):
    """The whole item page (what ontology/build_corpus.py writes to out/items.md, for people): a header, then every
    entry under its slot and tier heading."""
    vdate = re.search(r"VersionDate=(.*)", cat.version_text).group(1).strip()
    lines = [f"# Deadlock items — game build {cat.version} ({vdate})",
             "Slots: Weapon (gun/melee), Vitality (health/resists/mobility; internal name Armor), Spirit (ability "
             "power/cooldowns; internal name Tech).",
             "Format: Name — Slot Tier · Cost · Activation. 'Enhanced:' lists CHANGES added on top of base stats when "
             "the item is enhanced. 'Corrupted' = the Broker's offer: a high-tier owned item made stronger but with a "
             "randomized per-match downside; its line also lists changes vs base.", ""]
    cur = None
    for e in entries(cat):
        hdr = f"## {e['slot']} T{e['tier']} ({e['cost']} souls)"
        if hdr != cur:
            lines += ["", hdr]
            cur = hdr
        lines += e["lines"]
    return "\n".join(lines) + "\n"


def entry(cat, name):
    n = name.lower().strip()
    return next((e for e in entries(cat) if e["name"].lower() == n), None)
