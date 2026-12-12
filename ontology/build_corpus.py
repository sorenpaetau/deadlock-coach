"""Build an LLM-readable Deadlock corpus from deadlock-wiki/deadlock-data.

Usage: python ontology/build_corpus.py <path-to-deadlock-data/data> <out-dir>
Outputs:
  items.md            every normal-mode shop item (always-in-context bundle)
  heroes/<slug>.md    one file per playable hero (looked up per match)
  patches_recent.md   raw patch notes, last ~2 months
  sizes.txt           char counts + token estimates
"""
import json, os, re, sys, glob

DATA, OUT = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(OUT, "heroes"), exist_ok=True)

def load(p):
    with open(os.path.join(DATA, p), encoding="utf-8") as f:
        return json.load(f)

L = load("localizations/english.json")
ITEMS = load("json/item-data.json")
ICARDS = load("json/item-cards.json")
HEROES = load("json/hero-data.json")
ACARDS = load("json/ability-cards.json")
VERSION = open(os.path.join(DATA, "version.txt")).read()
vdate = re.search(r"VersionDate=(.*)", VERSION).group(1).strip()
vnum = re.search(r"ClientVersion=(\d+)", VERSION).group(1)

SLOT = {"Weapon": "Weapon", "Armor": "Vitality", "Tech": "Spirit"}
TRIVIAL_SCALE = {"range", "duration", "cooldown", "charge_cooldown", "max_charges"}

def camel(s):
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", s)

def clean(text):
    if not text:
        return ""
    t = re.sub(r"\{g:citadel_inline_attribute:'([^']+)'\}", lambda m: camel(m.group(1)), text)
    t = re.sub(r"\{g:citadel_binding:'([^']+)'\}", lambda m: f"[{m.group(1).lower()}]", t)
    t = re.sub(r"\{[^}]*\}", "", t)
    t = re.sub(r"<br\s*/?>", " ", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", t).strip()

def label(key, fallback=None):
    for k in (f"{key}_label", f"{key}_postvalue_label"):
        if L.get(k):
            return clean(L[k])
    return fallback or camel(key)

def unit(key):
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

def val(key, v, name=None):
    if isinstance(v, dict):
        base, sc = v.get("Value"), v.get("Scale")
    else:
        base, sc = v, None
    if isinstance(base, (int, float)):
        base = round(base, 3)
        sign = "+" if (isinstance(base, (int, float)) and base > 0 and L.get(f"{key}_prefix", "").startswith("+")) else ""
    else:
        sign = ""
    u = "" if isinstance(base, str) else unit(key)
    return f"{name or label(key)} {sign}{base}{u}{scale_str(sc)}"

def deltas(d):
    if not d:
        return ""
    seen = []
    for k, v in d.items():
        if k == "DescKey": continue
        r = val(k, v)
        if r not in seen: seen.append(r)
    return "; ".join(seen)

# ---------------- ITEMS ----------------
shop = {k: v for k, v in ITEMS.items()
        if isinstance(v, dict) and v.get("Cost") and v.get("Name")
        and not v.get("IsDisabled") and not v.get("StreetBrawl")}
name_of = {k: v["Name"] for k, v in ITEMS.items() if isinstance(v, dict) and v.get("Name")}
upgrades_into = {}
for k, v in shop.items():
    for c in v.get("Components") or []:
        upgrades_into.setdefault(c, []).append(v["Name"])

def card_stats(card):
    parts = []
    for ik in sorted(k for k in card if k.startswith("Info")):
        info = card[ik] or {}
        main = info.get("Main") or []
        if isinstance(main, dict):
            main = main.get("Props", [])
        props = list(main) + list(info.get("Alt") or [])
        stats = [val(p["Key"], p, p.get("Name")) for p in props if p.get("Key") and p.get("Value") != -1]
        cd = info.get("Cooldown")
        if cd:
            stats.append(f"Cooldown {cd.get('Value', cd) if isinstance(cd, dict) else cd}s")
        if stats:
            parts.append(f"{info.get('Type') or 'Stats'}: " + ", ".join(stats))
    return parts

lines = [f"# Deadlock items — game build {vnum} ({vdate})",
         "Slots: Weapon (gun/melee), Vitality (health/resists/mobility; internal name Armor), Spirit (ability power/cooldowns; internal name Tech).",
         "Format: Name — Slot Tier · Cost · Activation. 'Enhanced:' lists CHANGES added on top of base stats when the item is enhanced. "
         "'Corrupted' = the Broker's offer: a high-tier owned item made stronger but with a randomized per-match downside; its line also lists changes vs base.", ""]
order = sorted(shop.values(), key=lambda v: (["Weapon", "Armor", "Tech"].index(v["Slot"]), v["Tier"], v["Name"]))
cur = None
for v in order:
    hdr = f"## {SLOT[v['Slot']]} T{v['Tier']} ({v['Cost']} souls)"
    if hdr != cur:
        lines += ["", hdr]
        cur = hdr
    key = next(k for k, x in shop.items() if x is v)
    card = ICARDS.get(key, {})
    tag = " · Imbue (applies to one chosen ability)" if v.get("IsImbue") else ""
    lines.append(f"### {v['Name']} — {v.get('Activation')}{tag}")
    if v.get("Components"):
        lines.append("Upgrades from: " + ", ".join(name_of.get(c, c) for c in v["Components"]))
    if upgrades_into.get(key):
        lines.append("Upgrades into: " + ", ".join(upgrades_into[key]))
    d = clean(v.get("Description"))
    if not d:  # fall back to any localized description keys for this item
        d = " ".join(clean(L[k]) for k in sorted(L) if k.startswith(f"{key}_desc") or k == f"{key}_active_desc")
    if d:
        lines.append(d)
    lines += card_stats(card)
    if v.get("PropertyUpgrades"):
        lines.append("Enhanced: " + deltas(v["PropertyUpgrades"]))
    if v.get("CorruptedUpgrades"):
        lines.append("Corrupted: " + deltas(v["CorruptedUpgrades"]))
items_md = "\n".join(lines) + "\n"
open(os.path.join(OUT, "items.md"), "w").write(items_md)

# ---------------- HEROES ----------------
SKIP = {"TargetDummy", "Generic Person"}
hero_sizes = {}
for hkey, h in HEROES.items():
    if not h.get("IsSelectable") or h.get("IsDisabled") or h.get("Name") in SKIP:
        continue
    w = h.get("Weapon") or {}
    ls = h.get("LevelScaling") or {}
    out = [f"# {h['Name']} ({hkey}) — build {vnum}"]
    if h.get("InDevelopment"):
        out.append("Status: new / in development hero")
    out.append(f"Health {h.get('MaxHealth')} (+{ls.get('MaxHealth')}/boon) · Regen {h.get('BaseHealthRegen')}/s · "
               f"Move {h.get('MaxMoveSpeed')} m/s, sprint +{h.get('SprintSpeed')} · Stamina {h.get('Stamina')}")
    pellets = w.get("BulletsPerShot", 1)
    out.append(f"Gun: {w.get('BulletDamage')} dmg/bullet" + (f" × {pellets} pellets" if pellets and pellets > 1 else "") +
               f", {round(w.get('RoundsPerSecond') or 0, 2)} shots/s, clip {w.get('ClipSize')}, reload {w.get('ReloadTime')}s, "
               f"falloff {round(w.get('FalloffStartRange') or 0)}–{round(w.get('FalloffEndRange') or 0)}m, "
               f"DPS {round(w.get('DPS') or 0, 1)} (sustained {round(w.get('SustainedDPS') or 0, 1)}); "
               f"per boon: +{ls.get('BulletDamage')} bullet dmg, +{ls.get('TechPower')} Spirit Power")
    out.append(f"Melee: light {h.get('LightMeleeDamage')}, heavy {h.get('HeavyMeleeDamage')}")
    extras = []
    if h.get("CritDamageBonusPercent"): extras.append(f"headshot bonus {h['CritDamageBonusPercent']:+}%")
    if h.get("CritDamageReceivedPercent"): extras.append(f"headshot dmg taken {h['CritDamageReceivedPercent']:+}%")
    for k in ("HeroBulletLifestealEffectiveness", "HeroSpiritLifestealEffectiveness"):
        if h.get(k) not in (None, 1, 1.0): extras.append(f"{camel(k)} {h[k]}")
    if extras: out.append("Quirks: " + ", ".join(extras))
    cards = ACARDS.get(hkey, {})
    for slot in ("1", "2", "3", "4"):
        c = cards.get(slot)
        if not c:
            continue
        ak = c.get("Key")
        hdr = [val(k, x, x.get("Name")) for k, x in (c.get("Headers") or {}).items()
               if x.get("Name") and k not in ("AbilityCastDelay",) and x.get("Value") not in (-1, -1.0)]
        out += ["", f"## {'Ultimate' if slot == '4' else 'Ability ' + slot}: {c.get('Name')}" + (f" — {', '.join(hdr)}" if hdr else "")]
        desc_keys = sorted(k for k in L if k.startswith(f"{ak}_desc") )
        for dk in desc_keys:
            suffix = dk[len(ak) + 5:].strip("_") or "main"
            out.append(f"{suffix}: {clean(L[dk])}")
        out += [s for s in card_stats(c)]
        for i, up in enumerate(c.get("Upgrades") or [], 1):
            txt = clean(L.get(up.get("DescKey", ""), "")) or deltas(up)
            out.append(f"T{i} upgrade: {txt}")
    md = "\n".join(out) + "\n"
    slug = re.sub(r"[^a-z0-9]+", "-", h["Name"].lower()).strip("-")
    open(os.path.join(OUT, "heroes", f"{slug}.md"), "w").write(md)
    hero_sizes[h["Name"]] = len(md)

# ---------------- PATCH NOTES ----------------
raw = sorted(glob.glob(os.path.join(DATA, "changelogs/raw/2026-1[01]-*.txt")))
pn = [f"# Recent Deadlock patch notes (raw, {os.path.basename(raw[0])[:10]} → {os.path.basename(raw[-1])[:10]})"]
for p in raw:
    pn += ["", f"## {os.path.basename(p)[:-4]}", open(p, encoding="utf-8").read().strip()]
patches_md = "\n".join(pn) + "\n"
open(os.path.join(OUT, "patches_recent.md"), "w").write(patches_md)

# ---------------- SIZES ----------------
tok = lambda n: round(n / 3.6)  # rough chars→tokens for mixed English + numbers
hs = sorted(hero_sizes.values())
rep = [f"items.md: {len(items_md)} chars ≈ {tok(len(items_md))} tokens ({len(shop)} items)",
       f"heroes: {len(hs)} files, median {hs[len(hs)//2]} chars ≈ {tok(hs[len(hs)//2])} tok, max ≈ {tok(hs[-1])} tok, all ≈ {tok(sum(hs))} tok",
       f"patches_recent.md: {len(patches_md)} chars ≈ {tok(len(patches_md))} tokens",
       f"per-match bundle (items + 12 heroes + patches) ≈ {tok(len(items_md) + 12*hs[len(hs)//2] + len(patches_md))} tokens"]
open(os.path.join(OUT, "sizes.txt"), "w").write("\n".join(rep) + "\n")
print("\n".join(rep))
