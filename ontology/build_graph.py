"""Build a small fact graph (triples with provenance) for claim checking.
Usage: python3 -I build_graph.py <deadlock-data/data> <wiki_seed.json> <out graph.json>
Lane 1 (game files, deterministic): hero HAS_ABILITY ability; item UPGRADES_INTO item; item/ability HAS_STAT;
  item/ability APPLIES effect (derived from stat keys); item GRANTS_IMMUNITY effect (parsed from item text).
Lane 2 (wiki lists): item REMOVES ability/item  -- seeded file, provenance = wiki URL.
"""
import json, os, re, sys

DATA, SEED, OUT = sys.argv[1:4]
L = json.load(open(os.path.join(DATA, "localizations/english.json")))
items = json.load(open(os.path.join(DATA, "json/item-data.json")))
icards = json.load(open(os.path.join(DATA, "json/item-cards.json")))
heroes = json.load(open(os.path.join(DATA, "json/hero-data.json")))
acards = json.load(open(os.path.join(DATA, "json/ability-cards.json")))
build = re.search(r"ClientVersion=(\d+)", open(os.path.join(DATA, "version.txt")).read()).group(1)
GAME = f"game_files@{build}"

triples, seen = [], set()
def add(s, p, o, src=GAME, **attrs):
    key = (s, p, json.dumps(o), json.dumps(attrs, sort_keys=True) if p != "applies" else "")
    if key in seen:
        return
    seen.add(key)
    triples.append({"s": s, "p": p, "o": o, "src": src, **({"attrs": attrs} if attrs else {})})
IMMUNITY_VOCAB = {"stun": "Stun", "silence": "Silence", "sleep": "Sleep", "root": "Immobilize", "disarm": "Disarm",
                  "slows": "Slow", "slow": "Slow", "bullets": "WeaponDamage"}

# Effect detection from stat keys/labels (deterministic keyword map).
EFFECTS = [
    (r"Stun", "Stun"), (r"Silence", "Silence"), (r"Sleep", "Sleep"), (r"Immobiliz|Root", "Immobilize"),
    (r"Disarm", "Disarm"), (r"HealAmpReceivePenalty|HealAmpRegenPenalty|Incoming Healing", "HealReduction"),
    (r"Lifesteal", "Lifesteal"), (r"Barrier", "Barrier"), (r"Invis|Stealth", "Invisibility"),
]
def effects_from(key, label, value):
    out = set()
    text = f"{key} {label}"
    for pat, eff in EFFECTS:
        if re.search(pat, text) and not (eff == "HealReduction" and value in (0, 0.0)):
            out.add(eff)
    if re.search(r"BulletResist|Bullet Resist", text) and isinstance(value, (int, float)) and value < 0:
        out.add("BulletResistReduction")
    if re.search(r"TechArmor|Spirit Resist", text) and isinstance(value, (int, float)) and value < 0:
        out.add("SpiritResistReduction")
    if re.search(r"Slow|MoveSpeed|Move Speed", text) and re.search(r"Slow", text):
        out.add("Slow")
    return out

def props_of(card):
    for ik in sorted(k for k in card if k.startswith("Info")):
        info = card[ik] or {}
        main = info.get("Main") or []
        if isinstance(main, dict):
            main = main.get("Props", [])
        for p in list(main) + list(info.get("Alt") or []):
            if p.get("Key"):
                yield p
    for k, h in (card.get("Headers") or {}).items():
        if isinstance(h, dict) and h.get("Name"):
            yield {"Key": k, **h}

def label(p):
    return p.get("Name") or L.get(f"{p['Key']}_label") or p["Key"]

# Items
shop = {k: v for k, v in items.items() if isinstance(v, dict) and v.get("Cost") and v.get("Name")
        and not v.get("IsDisabled") and not v.get("StreetBrawl")}
for k, v in shop.items():
    n = v["Name"]
    add(n, "is_a", "Item")
    add(n, "slot", {"Weapon": "Weapon", "Armor": "Vitality", "Tech": "Spirit"}[v["Slot"]])
    add(n, "tier", v["Tier"]); add(n, "cost", v["Cost"])
    for c in v.get("Components") or []:
        if c in items and items[c].get("Name"):
            add(items[c]["Name"], "upgrades_into", n)
    for p in props_of(icards.get(k, {})):
        val = p.get("Value")
        if isinstance(val, (int, float)) and val != -1:
            add(n, "has_stat", label(p), value=val)
        for e in effects_from(p["Key"], label(p), val):
            add(n, "applies", e, via=label(p))
    raw = (v.get("Description") or "") + " " + " ".join(L[x] for x in sorted(L) if x.startswith(f"{k}_desc") or x.startswith(f"{k}_active_desc"))
    desc = re.sub(r"\s+", " ", re.sub(r"<[^>]+>|\{[^}]*\}", " ", raw))
    for m in re.finditer(r"immune (?:to|from) ([A-Za-z ,]+)", desc):
        if re.search(r"victims?\W+(?:are\W+)?$", desc[max(0, m.start() - 16):m.start()], re.I):
            continue  # immunity granted to the enemy, not to you
        for w in re.findall(r"[A-Za-z]+", m.group(1)):
            if w.lower() in IMMUNITY_VOCAB:
                add(n, "grants_immunity", IMMUNITY_VOCAB[w.lower()])
    if re.search(r"remove all non-stun debuffs", desc, re.I):
        add(n, "removes", "NonStunDebuffs")
    if re.search(r"purge all non-ultimate negative effects", desc, re.I):
        add(n, "removes", "NonUltimateDebuffs")

# Heroes and abilities
for hk, h in heroes.items():
    if not isinstance(h, dict) or not h.get("IsSelectable") or h.get("IsDisabled") or h.get("Name") in ("TargetDummy", "Generic Person"):
        continue
    hn = h["Name"]
    add(hn, "is_a", "Hero")
    for slot in ("1", "2", "3", "4"):
        c = (acards.get(hk) or {}).get(slot)
        if not c:
            continue
        an = c["Name"]
        add(hn, "has_ability", an, slot=("ultimate" if slot == "4" else int(slot)))
        add(an, "is_a", "Ultimate" if slot == "4" else "Ability")
        for p in props_of(c):
            val = p.get("Value")
            if isinstance(val, (int, float)) and val != -1:
                add(an, "has_stat", label(p), value=val)
            for e in effects_from(p["Key"], label(p), val):
                add(an, "applies", e, via=label(p))
        for i, up in enumerate(c.get("Upgrades") or [], 1):
            txt = L.get(up.get("DescKey", ""), "")
            for pat, eff in EFFECTS:
                if re.search(pat, txt):
                    add(an, "applies", eff, via=f"T{i} upgrade", requires_upgrade=f"T{i}")

# Investment bonuses (souls spent per category -> bonus), from item-investment-data.json
inv = json.load(open(os.path.join(DATA, "json/item-investment-data.json")))["ItemInvestments"]
for cat, rows in inv.items():
    for r in rows:
        add(f"{cat} investment", "has_stat", f"bonus at {r['GoldThreshold']} souls", value=r["Bonus"])

# Lane 2: wiki seed
seed = json.load(open(SEED))
for t in seed["triples"]:
    add(t["s"], t["p"], t["o"], src=seed["source"], **t.get("attrs", {}))

json.dump({"build": build, "triples": triples}, open(OUT, "w"))
from collections import Counter
print(f"{len(triples)} triples | by predicate:", dict(Counter(t['p'] for t in triples).most_common()))
print("sample applies:", [f"{t['s']} -> {t['o']}" for t in triples if t['p'] == 'applies' and t['s'] in ('Static Charge', 'Toxic Bullets', 'Binding Word', 'Sleep Dagger')])
print("immunities:", [f"{t['s']} -> {t['o']}" for t in triples if t['p'] == 'grants_immunity'])
