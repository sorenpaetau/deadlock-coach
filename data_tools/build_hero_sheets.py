#!/usr/bin/env python3
"""build_hero_sheets.py - one facts-and-numbers page per hero, for the coach.

Writes ontology/heroes/<slug>.md (45 heroes) and ontology/heroes/README.md.
Facts and arithmetic only: no opinions, pick rates or play advice.

Inputs (defaults relative to the project folder):
  data/deadlock-data/data         game files (hero-data, ability-cards, localization)
  calc/deadlock_calc.py           all DPS / health / ability-damage numbers come from here
  ontology/structured/ (section 4, through query.py), ontology/mechanics/removal_and_immunity.md,
  channels_and_interrupts.md

Usage:  python data_tools/build_hero_sheets.py [--data DIR] [--out DIR] [--structured DIR]
A new game patch means: update data/deadlock-data, re-run this script.
Standard library only.
"""
import argparse, math, os, re, sys

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
from calc import deadlock_calc as dc  # noqa: E402
from game.errors import exits_on_input_error  # noqa: E402
from ontology.structured import query as Q  # noqa: E402
from game import catalog  # noqa: E402
from game import text as T  # noqa: E402

MECH = os.path.join(PROJECT, "ontology", "mechanics")

# ----------------------------------------------------------------------------------------- settings
# Three points in a match. Souls -> boons via soul-unlock-data.json [file]. Ability tiers are what the
# ability points earned by then can buy, assuming tier costs 1/2/5 points [not in the files; wiki: Boon].
MATCH_POINTS = [("start", 3200, (1, 1, 1, 1)), ("mid", 10100, (2, 2, 2, 2)), ("late", 32100, (3, 3, 3, 2))]
TIER_COST = (1, 2, 5)
GUN_WINDOW = 10.0          # seconds of sustained gun fire compared with one ability rotation
PROBE_SP = 10.0            # "+10 spirit power"
PROBE_WPN = 10.0           # "+10% weapon damage"

# Damage-profile label (section 3), decided at the "mid" point:
#   spirit share = rotation / (rotation + gun 10 s)
LABEL_SPIRIT = 0.60        # share >= this -> spirit
LABEL_GUN = 0.40           # share <= this -> gun, otherwise hybrid
UTILITY_MAX_DAMAGING = 1   # utility if at most this many abilities have modelled rotation damage ...
UTILITY_GUN_RANK = 30      # ... and the gun's sustained DPS rank is worse than this (bottom third of 45)

# Damage rows whose total depends on a count the files don't give (hits, stacks, metres, bounces).
COUNT_RE = re.compile(r"Per(Bullet|Stack|Meter|Chain|Rocket|Bite|Projectile|Kill|Tick)|HealthToDamage|LowHealth|"
                      r"BonusTechPower", re.I)
COUNT_TITLE_RE = re.compile(r"bullet hit|per ", re.I)

# Section 5 rules. Each is (name, test description); the tests are in lean_rules() below.
health_growth, health_late = {}, {}   # per hero: max health per boon, max health at 30 boons (filled in main)
STAT_WORDS = {"TechResist": "spirit resist %", "BulletResist": "bullet resist %", "MaxHealth": "max health"}
THIRD = 15                 # "top third" / "bottom third" of 45


# ----------------------------------------------------------------------------------------- helpers
def num(v):
    return dc.num(v)


def fmt(x, nd=1):
    if x is None:
        return "-"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    if abs(x - round(x)) < 1e-9 and abs(x) >= 1:
        return f"{int(round(x)):,}"
    s = f"{x:,.{nd}f}"
    return s


def g(x):
    """compact number for raw file values"""
    if isinstance(x, float):
        return f"{x:g}"
    return str(x)


def ordinal(n):
    if 10 <= n % 100 <= 20:
        suf = "th"
    else:
        suf = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"


slug = T.slug


def clean(D, text):
    if not text:
        return ""
    t = re.sub(r"\{g:citadel_inline_attribute:'([^']+)'\}", lambda m: D.label(m.group(1)), text)
    t = re.sub(r"\{g:citadel_binding:'([^']+)'\}", lambda m: f"[{m.group(1).lower()}]", t)
    t = re.sub(r"\{[^}]*\}", "", t)
    t = re.sub(r"<br\s*/?>", " ", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", t).strip()


def first_sentences(t, maxlen=260):
    if len(t) <= maxlen:
        return t
    parts = re.split(r"(?<=[.!?])\s+", t)
    out = ""
    for p in parts:
        if len(out) + len(p) + 1 > maxlen and out:
            break
        out = (out + " " + p).strip()
    return out if out else t[:maxlen - 3] + "..."


def scales(sc):
    return dc.scales(sc)


def spirit_k(sc):
    return sum(num(s.get("Value")) or 0 for s in scales(sc) if s.get("Type") == "spirit")


def card_props(card):
    """all props of an ability card: (prop dict, info block name)"""
    out = []
    for ik in sorted(k for k in card if k.startswith("Info")):
        info = card[ik] or {}
        main = info.get("Main") or []
        if isinstance(main, dict):
            main = main.get("Props", [])
        for p in list(main) + list(info.get("Alt") or []):
            out.append(p)
    return out


def header_val(card, key):
    h = (card.get("Headers") or {}).get(key)
    if not h:
        return None
    v = num(h.get("Value"))
    return None if v is None or v < 0 else v


def tier_delta(card, key, tier):
    tot = 0.0
    for u in (card.get("Upgrades") or [])[:tier]:
        d = u.get(key)
        if isinstance(d, dict):
            tot += num(d.get("Value")) or 0
        elif num(d) is not None:
            tot += num(d)
    return tot


def ability_duration(card, tier):
    """seconds a damage-per-second effect lasts; (value, source) or (None, reason)."""
    d = header_val(card, "AbilityDuration")
    if d:
        return d + tier_delta(card, "AbilityDuration", tier), "Duration header"
    ch = header_val(card, "AbilityChannelTime")
    if ch and ch < 100:
        return ch + tier_delta(card, "AbilityChannelTime", tier), "channel time"
    for p in card_props(card):
        k = p.get("Key") or ""
        if p.get("Type") == "duration" and ("Duration" in k or "Lifetime" in k) and num(p.get("Value")):
            return num(p["Value"]) + tier_delta(card, k, tier), f"card stat {p.get('Name') or k}"
    return None, "no duration on the card"


def prop_title(card, key):
    for p in card_props(card):
        if p.get("Key") == key:
            return p.get("Title") or ""
    return ""


# Damage props the calculator skips because the card does not type them as tech_damage (Solomon's whole
# kit, Holliday Crackshot). Same arithmetic as the calculator: base + upgrade deltas + k x SP.
UNTYPED_DAMAGE_RE = re.compile(r"(Impact|Explosion|Stomp)?Damage")


def untyped_damage(card, sp, tier):
    rows = []
    for p in card_props(card):
        k = p.get("Key") or ""
        if p.get("Type") not in (None, "bullet_damage") or not UNTYPED_DAMAGE_RE.fullmatch(k):
            continue
        kk = spirit_k(p.get("Scale"))
        if not kk:
            continue
        base = num(p.get("Value")) or 0
        for u in (card.get("Upgrades") or [])[:tier]:
            d = u.get(k)
            if isinstance(d, dict):
                base += num(d.get("Value")) or 0
                kk += spirit_k(d.get("Scale"))
            elif num(d) is not None:
                base += num(d)
        rows.append({"key": k, "name": p.get("Name") or k, "base": base, "k": kk, "value": base + kk * sp,
                     "per_second": False, "other_scaling": [], "untyped": True})
    return rows


# Ability props that raise the hero's own gun output (the calculator does not apply them).
GUN_BOOST_SKIP = re.compile(r"Slow|Debuff|PerKill|Isolation|Friendly|NonPlayer|Summon|Stolen|Shrapnel|Explosion|"
                            r"Accuracy|Amp|^Damage$|BonusDamage|DPS|PerHero|PerLeech|CurrentHealth", re.I)


def gun_boosts(card):
    out = []
    for p in card_props(card):
        if p.get("Type") in ("bullet_damage", "fire_rate") and (num(p.get("Value")) or 0) > 0 \
                and not GUN_BOOST_SKIP.search(p.get("Key") or ""):
            out.append(f"{p.get('Name') or p.get('Key')} {g(p.get('Value'))}")
    return out


# ----------------------------------------------------------------------------------------- probes
def add_probes(D):
    """Zero-cost fake shop items, so the calculator's own rules give '+10 SP' and '+10% weapon damage'.
    Cost 0 keeps the investment bonus unchanged."""
    D.shop["__probe_sp"] = {"Name": "probe +10 Spirit Power", "Cost": 0, "Slot": "Tech", "Tier": 0}
    D.icards["__probe_sp"] = {"Info1": {"Type": "Innate", "Main": {"Props": [{"Key": "TechPower", "Value": PROBE_SP}]}}}
    D.shop["__probe_wpn"] = {"Name": "probe +10% weapon damage", "Cost": 0, "Slot": "Weapon", "Tier": 0}
    D.icards["__probe_wpn"] = {"Info1": {"Type": "Innate", "Main": {"Props": [{"Key": "BaseAttackDamagePercent",
                                                                             "Value": PROBE_WPN}]}}}


def ability_points(D, souls):
    return sum(r.get("AbilityPoints", 0) or 0 for r in D.souls_rows if r["RequiredSouls"] <= souls)


# ----------------------------------------------------------------------------------------- rotation
def rotation(D, hk, R, tiers):
    """One cast of every damaging ability that has a cooldown. Returns (total, per-ability list)."""
    rows, total = [], 0.0
    for a in R["abilities"]:
        card = D.acards[hk][a["slot"]]
        tier = tiers[int(a["slot"]) - 1]
        e = {"slot": a["slot"], "name": a["name"], "cooldown": a["cooldown"], "total": 0.0, "parts": [],
             "skipped": [], "in_rotation": False, "gun_boost": gun_boosts(card), "no_damage": False}
        dmg = list(a["damage"]) + untyped_damage(card, R["spirit_power"], tier)
        if e["gun_boost"]:
            e["skipped"].append("boosts the hero's own gun (" + ", ".join(e["gun_boost"]) +
                                "): not modelled by the calculator")
        for p in card_props(card):
            k = p.get("Key") or ""
            if p.get("Type") == "tech_damage" and (k.endswith("Percent") or D.unit(k) == "%") \
                    and (num(p.get("Value")) or 0) > 0:
                e["skipped"].append(f"{p.get('Name') or k} {g(p.get('Value'))}%: damage as a percent of something "
                                    "else, not modelled")
            if re.fullmatch(r"(Max)?Bounces", k) and (num(p.get("Value")) or 0) > 0:
                e["skipped"].append(f"{p.get('Name') or k} {g(p.get('Value'))}: bounces; only one hit on one "
                                    "target is counted")
        if not dmg and not a["weapon_scaled"]:
            e["no_damage"] = True
            if not e["gun_boost"]:
                e["skipped"].append("no damage number on the card")
            rows.append(e)
            continue
        for w in a["weapon_scaled"]:
            e["skipped"].append(f"{w}: scales with base weapon damage [wiki: Weapon Damage], unit not in the files: "
                                f"not modelled")
        hits, dots = [], []
        for d in dmg:
            title = prop_title(card, d["key"])
            if COUNT_RE.search(d["key"]) or COUNT_TITLE_RE.search(title):
                e["skipped"].append(f"{d['name']} {fmt(d['value'])}"
                                    + (f" (= {fmt(d['base'])} + {g(d['k'])} x SP, at the mid-game point's Spirit Power)"
                                       if d.get("k") else "")
                                    + (f" ({title.strip(':')})" if title else "")
                                    + ": per hit/stack/metre, the count is not in the files")
            elif d["other_scaling"]:
                e["skipped"].append(f"{d['name']}: also scales with {', '.join(d['other_scaling'])}, not applied")
            elif d["per_second"]:
                dots.append(d)
            else:
                hits.append(d)
        if a["cooldown"] is None:
            for d in hits + dots:
                e["skipped"].append(f"{d['name']} {fmt(d['value'])}{'/s' if d['per_second'] else ''}: "
                                    "passive (no cooldown), not part of a rotation")
            rows.append(e)
            continue
        if hits:
            h = max(hits, key=lambda d: d["value"])
            ut = " [card prop not typed as damage; calculator skips it, added here]" if h.get("untyped") else ""
            sc = h.get("scaled") or {}
            terms = ([f"{g(h['k'])} x SP"] if h.get("k") or not sc else []) + \
                [f"{g(k)} damage per 1% bonus weapon damage" for t_, k in sc.items() if t_ in dc.WEAPON_SCALES] + \
                [f"{g(k)} x {'light' if t_ == 'melee' else 'heavy'} melee" for t_, k in sc.items() if t_ in dc.MELEE_SCALES]
            kind = f" {h['dtype']}" if h.get("dtype") not in (None, "spirit") else ""
            e["parts"].append((f"{h['name']} {fmt(h['value'])}{kind} ({fmt(h['base'])} + {' + '.join(terms)}){ut}",
                               h["value"]))
            for d in hits:
                if d is not h:
                    e["skipped"].append(f"{d['name']} {fmt(d['value'])}: a second hit row; only the largest hit "
                                        "is counted (can't tell if both land)")
        if dots:
            dd = max(dots, key=lambda d: d["value"])
            dur, src = ability_duration(card, tier)
            if dur:
                used = min(dur, GUN_WINDOW)   # same 10 s window as the gun
                cap = f", capped at the {g(GUN_WINDOW)} s window" if used < dur else ""
                e["parts"].append((f"{dd['name']} {fmt(dd['value'])}/s x {g(round(used, 2))} s ({src} "
                                   f"{g(round(dur, 2))} s{cap})", dd["value"] * used))
            else:
                e["skipped"].append(f"{dd['name']} {fmt(dd['value'])}/s: {src}, so no total")
        e["total"] = sum(v for _, v in e["parts"])
        e["in_rotation"] = e["total"] > 0
        total += e["total"]
        rows.append(e)
    return total, rows


def profile_point(D, hk, souls, tiers):
    boons = D.boons_from_souls(souls)
    base = dc.compute(D, hk, [], boons, tiers)
    sp = dc.compute(D, hk, ["__probe_sp"], boons, tiers)
    wp = dc.compute(D, hk, ["__probe_wpn"], boons, tiers)
    rot, rows = rotation(D, hk, base, tiers)
    rot_sp, _ = rotation(D, hk, sp, tiers)
    rot_wp, _ = rotation(D, hk, wp, tiers)
    gun = base["sustained_dps"] * GUN_WINDOW
    rot_noult = sum(r["total"] for r in rows if r["slot"] != "4")
    return {"souls": souls, "boons": boons, "tiers": tiers, "R": base, "rot": rot, "rows": rows, "gun": gun,
            "rot_noult": rot_noult,
            "gun_sp": sp["sustained_dps"] * GUN_WINDOW - gun, "rot_sp": rot_sp - rot,
            "gun_wp": wp["sustained_dps"] * GUN_WINDOW - gun, "rot_wp": rot_wp - rot,
            "sp": base["spirit_power"]}


def label_for(mid, gun_rank):
    damaging = sum(1 for r in mid["rows"] if r["in_rotation"])
    boosts = any(r["gun_boost"] for r in mid["rows"])
    share = mid["rot"] / (mid["rot"] + mid["gun"]) if (mid["rot"] + mid["gun"]) else 0
    if damaging <= UTILITY_MAX_DAMAGING and gun_rank > UTILITY_GUN_RANK and not boosts:
        return "utility", share, damaging
    if share >= LABEL_SPIRIT:
        return "spirit", share, damaging
    if share <= LABEL_GUN:
        return "gun", share, damaging
    return "hybrid", share, damaging


# ----------------------------------------------------------------------------------------- mechanics pages
def parse_tables(path):
    """yield (section heading, header list, row dict) for every markdown table row."""
    sec, header = None, None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("## ") or line.startswith("### "):
                sec, header = line.lstrip("#").strip(), None
                continue
            if not line.startswith("|"):
                header = None
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if header is None:
                header = [c.lower() for c in cells]
                continue
            if all(set(c) <= set("-: ") for c in cells):
                continue
            yield sec, header, dict(zip(header, cells))


# Hero facts that are not in the game files but are on the Deadlock Wiki (read 2026-12-12; paraphrased, see
# ontology/mechanics/wiki_lookups.md). Printed in section 6 of the hero's page. Keep each line short and cited.
WIKI_NOTES = {
    "Celeste": [
        "Light Eater (from the wiki, not the files): the on-hit Damage (15 + 0.34 x SP) is dealt each time "
        "Celeste's bullet hits a flared enemy, and on her light and heavy melee, for the 8 s debuff; how many "
        "hits land depends on the fight. Plated Armor's on-hit prevention blocks it [wiki: Celeste]. Whether item "
        "damage (Torment Pulse and the like) triggers it is not known (formulas.md sandbox test S14).",
        "Radiant Daggers (from the wiki): Spirit Amp per Stack is a buff on Celeste, +6% spirit damage per stack "
        "gained by hitting enemy heroes, 6 stacks = 36%; T3 adds +5% per stack (66% at 6) and +9% fire rate per "
        "stack; lasts 30 s; since 2026-11-26 it also amplifies flat spirit damage from items such as Stalker "
        "[wiki: Celeste]. The calculator does not apply it.",
        "Shining Wonder (from the wiki): 8 bounces, 14 with T3, as in the files [wiki: Celeste]. T2 damage: the "
        "files say +90; the wiki's update history says it was cut from 90 to 80 on 2026-11-04 while its own "
        "card still shows +90. Not settled.",
    ],
    "Infernus": [
        "Afterburn (from the wiki): ticks every 0.5 s; build-up per bullet is reduced by distance falloff; light "
        "melee adds 20% build-up (+1.5 s), heavy 35% (+3 s); debuff resist shortens the burn but not the "
        "build-up. T2 makes the burning enemy deal -35% spirit damage (not lifesteal), and Unstoppable "
        "suppresses that reduction while active [wiki: Infernus].",
        "Infernus's lifesteal comes from Napalm T2 (+20%, only against napalmed targets) and Concussive "
        "Combustion T2 (explosion lifesteal) [wiki: Infernus].",
    ],
}

def load_mechanics():
    chans = []
    for sec, hdr, row in parse_tables(os.path.join(MECH, "channels_and_interrupts.md")):
        if "channel time" in hdr and "hero" in hdr:
            chans.append(row)
    return chans


# ----------------------------------------------------------------------------------------- section 4 (structured)
# Effects a hero applies, and the shop answers to the ones on enemies, come from ontology/structured/ through
# its query.py interface: effects_table() and answers_for_hero_rows(). The ontology is split by kind of fact
# (AGENTS.md): per-entity effect facts live there; this script only renders them.
MAGNITUDE_EFFECTS = {"slow", "fire rate slow", "bullet resist shred", "spirit resist shred", "damage amp"}


def structured_effects(Q, name):
    """(rows from effects_table() for this hero, {(ability, tier, effect, on enemy): [answer lines]}) from
    answers_for_hero_rows; the lines are query.hero_answer_lines, as answers_for_hero prints them."""
    rows = [r for r in Q.effects_table() if r["source"] == name and r["ability"]]
    groups = {}
    for row in Q.answers_for_hero_rows(name):
        groups.setdefault(row["fact_n"], []).append(row)
    blocks = {}
    for n in sorted(groups):
        g = groups[n][0]
        key = (g["ability"], g["fact_tier"], g["fact_effect"], g["fact_target"] == "enemy")
        if key not in blocks:   # same ability, tier and effect again: answers are the same, keep the first
            blocks[key] = Q.hero_answer_lines(groups[n])
    return rows, blocks


def short_cite(tag, src):
    first, *more = src.split(" + ")
    return f"[{tag} {first.rsplit('/', 1)[-1]}" + (f" +{len(more)}" if more else "") + "]"


def effect_line(r, slot):
    bits = []
    if r["target"] != "enemy":
        bits.append(r["target"])
    unit = r["unit"] or ""
    if r["magnitude"] is not None:
        # The Spirit coefficient sits on the number it scales, as on the cards: "95 (+0.6/SP) spirit DPS".
        sp = "".join(f" (+{s['coefficient']:g}/SP)" for s in r.get("scaling", [])
                     if s["stat"] == "spirit" and s.get("of") == "magnitude")
        bits.append(f"{r['magnitude']:g}" + sp + ("" if unit.startswith("%") and not sp or not unit else " ")
                    + unit)
    if r["duration"] is not None:
        bits.append(f"{r['duration']:g}s" + (" (not extended by duration items)"
                                             if r.get("duration_scales") is False else ""))
    elif r.get("duration_note") and r["duration_note"] != "instant":
        bits.append(f"duration: {r['duration_note']}")
    bits.append(f"T{r['tier']}" if r["tier"] else "base")
    for t in r.get("tiers", []):
        later = [f"{t['magnitude']:g}" + ("" if unit.startswith("%") or not unit else " ") + unit] \
            if "magnitude" in t else []
        later += [f"{t['duration_s']:g}s"] if "duration_s" in t else []
        bits.append(f"T{t['tier']} " + " ".join(later))
    if r["condition"]:
        bits.append(r["condition"])
    where = f"slot {slot}" if slot != "4" else "ultimate"
    return (f"- **{r['effect']}** · {r['ability']} ({where}): " + ", ".join(bits) + " " +
            short_cite(r["tag"], r["src"]))


def load_dispel_list():
    """hero name -> [(ability name, qualifier or '')] from the wiki's curated Dispel Magic list, as tabulated in
    removal_and_immunity.md ("| hero | removed by Dispel Magic |"). [wiki: Dispel Magic]"""
    out = {}
    for sec, hdr, row in parse_tables(os.path.join(MECH, "removal_and_immunity.md")):
        if hdr[:2] != ["hero", "removed by dispel magic"]:
            continue
        items = []
        # split on commas that are not inside parentheses
        for part in re.split(r",\s*(?![^()]*\))", row["removed by dispel magic"]):
            m = re.match(r"\s*([^(]+?)\s*(?:\((.*)\))?\s*$", part)
            if m:
                items.append((m.group(1), m.group(2) or ""))
        out[row["hero"]] = items
    return out


# ----------------------------------------------------------------------------------------- page parts
STAT_TYPES_RANGE = ("range", "distance")


def ability_block(D, hk, slot, card, base_R):
    L = D.L
    out = []
    title = "Ultimate" if slot == "4" else f"Ability {slot}"
    out.append(f"### {title}: {card.get('Name')}")
    desc = clean(D, L.get(card.get("DescKey") or "", "") or L.get(card["Key"] + "_desc", ""))
    if desc:
        out.append(f"- What it does [text]: {first_sentences(desc)}")
    hd = card.get("Headers") or {}
    nums = []
    a = next(x for x in base_R["abilities"] if x["slot"] == slot)
    for d in a["damage"]:
        t = prop_title(card, d["key"])
        sc = d.get("scaled") or {}
        nums.append(f"{d['name']} {fmt(d['base'])}" + (f"/s" if d["per_second"] else "")
                    + (f" {d['dtype']}" if d.get("dtype") and d["dtype"] != "spirit" else "")
                    + (f" (+{g(d['k'])} x SP)" if d["k"] else "")
                    + "".join(f" (+{g(k)} damage per 1% bonus weapon damage)" for t_, k in sc.items() if t_ in dc.WEAPON_SCALES)
                    + "".join(f" (+{g(k)} x {'light' if t_ == 'melee' else 'heavy'} melee)" for t_, k in sc.items()
                              if t_ in dc.MELEE_SCALES)
                    + (f" [{t.strip(':')}]" if t else ""))
    for d in untyped_damage(card, 0, 0):
        t = prop_title(card, d["key"])
        nums.append(f"{d['name']} {fmt(d['base'])}" + (f" (+{g(d['k'])} x SP)" if d["k"] else "")
                    + (f" [{t.strip(':')}]" if t else "") + " (card prop not typed as damage)")
    for w in a["weapon_scaled"]:
        nums.append(f"{w} (scales with base weapon damage: not modelled)")
    gb = gun_boosts(card)
    if gb:
        nums.append("boosts own gun: " + ", ".join(gb))
    if nums:
        out.append("- Base damage [file]: " + "; ".join(nums))
    else:
        out.append("- Base damage [file]: none on the card")
    cd = header_val(card, "AbilityCooldown")
    line = []
    line.append(f"cooldown {g(cd)} s" if cd else "cooldown: none (passive or charge-based)")
    rng = []
    for k, h in hd.items():
        if h.get("Type") in STAT_TYPES_RANGE and num(h.get("Value")) and num(h.get("Value")) > 0:
            rng.append(f"{h.get('Name') or k} {g(num(h['Value']))} m")
    for p in card_props(card):
        if p.get("Type") == "distance" and num(p.get("Value")) and (p.get("Name") or p.get("Key")) not in \
                " ".join(rng):
            rng.append(f"{p.get('Name') or p.get('Key')} {g(num(p['Value']))} m")
    line.append(("range " + ", ".join(rng)) if rng else "range: none on the card")
    dur = header_val(card, "AbilityDuration")
    ch = header_val(card, "AbilityChannelTime")
    if dur:
        line.append(f"duration {g(dur)} s")
    if ch:
        line.append("channel " + ("held (9999 = until released or ended)" if ch >= 100 else f"{g(ch)} s"))
    chg = header_val(card, "AbilityCharges")
    cbc = header_val(card, "AbilityCooldownBetweenCharge")
    if chg:
        line.append(f"charges {g(chg)}" + (f", {g(cbc)} s between charges" if cbc else ""))
    out.append("- Numbers [file]: " + "; ".join(line))
    sk = []
    for p in card_props(card):
        k = spirit_k(p.get("Scale"))
        if k:
            sk.append(f"{p.get('Name') or p.get('Key')} +{g(k)} x SP")
    for k, h in hd.items():
        kk = spirit_k(h.get("Scale"))
        if kk and not any((h.get("Name") or k) in s for s in sk):
            sk.append(f"{h.get('Name') or k} +{g(kk)} x SP")
    out.append("- Spirit scaling [file]: " + ("; ".join(sk) if sk else "none on the card"))
    other = []
    shown = {d["key"] for d in a["damage"]} | {d["key"] for d in untyped_damage(card, 0, 0)}
    for p in card_props(card):
        if p.get("Type") == "distance" or p.get("Key") in shown or num(p.get("Value")) in (None, -1, 0):
            continue
        u = "" if isinstance(p.get("Value"), str) else D.unit(p.get("Key", ""))
        other.append(f"{p.get('Name') or D.label(p.get('Key', ''))} {g(p.get('Value'))}{u}")
    if other:
        out.append("- Other card stats [file]: " + "; ".join(other))
    # running value per field through the tiers, by the same operations ability_numbers uses
    # (ontology/structured/upgrade_ops.py: a number adds, a dict entry may multiply), so the sheet states the total
    # (Radiant Daggers T1: AbilityCharges +2 -> 3 charges), not a bare delta that reads as the new value
    from ontology.structured import upgrade_ops as UO
    run = {k: num(h.get("Value")) for k, h in hd.items()}
    run.update({p.get("Key"): num(p.get("Value")) for p in card_props(card) if p.get("Key")})
    for i, up in enumerate(card.get("Upgrades") or [], 1):
        txt = clean(D, L.get(up.get("DescKey", ""), ""))
        parts = []
        for k, v in up.items():
            if k == "DescKey":
                continue
            before = run.get(k)
            after, _ = UO.apply(before, {}, v)
            run[k] = after
            mult = isinstance(v, dict) and v.get("Multiply")
            dv = num(v)
            delta = (f"x{g(dv)}" if mult else f"{'+' if (dv or 0) >= 0 else ''}{g(dv)}") if dv is not None else ""
            parts.append(f"{k} {delta}" + (f" -> {g(after)}" if after is not None and before not in (None, 0)
                                            and dv is not None else "")
                         + (f" (spirit scale +{g(spirit_k(v.get('Scale')))})" if isinstance(v, dict)
                            and spirit_k(v.get("Scale")) else ""))
        deltas = ", ".join(parts)
        s = f"- T{i}: "
        if txt:
            s += f"{txt} [text]"
        if deltas:
            s += ("; " if txt else "") + f"file: {deltas} [file]"
        out.append(s)
    return out


def damage_section(D, hk, pts, label, share, damaging):
    out = ["## 3. Damage profile [inferred]", "",
           f"No items. Gun = sustained DPS x {g(GUN_WINDOW)} s (reloads included). Rotation = one cast of every "
           "damaging ability that has a cooldown, ultimate included, one target, no resists. All per-cast numbers "
           "come from `calc/deadlock_calc.py`. Per ability, only the largest single-hit row counts, plus the "
           "largest damage-per-second row times its duration. Tiers at each point are what the ability points "
           "earned by then can buy (see README).", ""]
    out.append("| point | souls | boons | tiers | spirit power | gun 10 s | ability rotation | rotation share | "
               "rotation without ultimate | share without ultimate |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for name, p in pts:
        tot = p["rot"] + p["gun"]
        sh = p["rot"] / tot if tot else 0
        tot2 = p["rot_noult"] + p["gun"]
        sh2 = p["rot_noult"] / tot2 if tot2 else 0
        out.append(f"| {name} | {p['souls']:,} | {p['boons']} | {','.join(map(str, p['tiers']))} | {fmt(p['sp'])} | "
                   f"{fmt(p['gun'], 0)} | {fmt(p['rot'], 0)} | {sh*100:.0f}% | {fmt(p['rot_noult'], 0)} | "
                   f"{sh2*100:.0f}% |")
    out.append("")
    mid = dict(pts)["mid"]
    out.append(f"Rotation at mid ({mid['souls']:,} souls, tiers {','.join(map(str, mid['tiers']))}), the arithmetic:")
    for r in mid["rows"]:
        cdt = f"cd {g(r['cooldown'])} s" if r["cooldown"] else "no cooldown"
        if r["parts"]:
            parts = " + ".join(p for p, _ in r["parts"])
            out.append(f"- [{r['slot']}] {r['name']} ({cdt}): {parts} = **{fmt(r['total'], 0)}**")
        else:
            out.append(f"- [{r['slot']}] {r['name']} ({cdt}): 0 counted")
        for s in r["skipped"]:
            out.append(f"  - not counted: {s}")
    out.append(f"- Gun: {fmt(mid['R']['sustained_dps'])} sustained DPS x {g(GUN_WINDOW)} s = **{fmt(mid['gun'], 0)}**")
    out.append("")
    out.append(f"What +{g(PROBE_SP)} spirit power and +{g(PROBE_WPN)}% weapon damage add (no items otherwise; "
               "investment bonus unchanged):")
    out.append("")
    out.append("| point | +10 SP: gun 10 s | +10 SP: rotation | +10% weapon: gun 10 s | +10% weapon: rotation |")
    out.append("|---|---|---|---|---|")
    for name, p in pts:
        def pc(d, b):
            return f"+{fmt(d)} ({d / b * 100:+.1f}%)" if b else f"+{fmt(d)}"
        out.append(f"| {name} | {pc(p['gun_sp'], p['gun'])} | {pc(p['rot_sp'], p['rot'])} | "
                   f"{pc(p['gun_wp'], p['gun'])} | {pc(p['rot_wp'], p['rot'])} |")
    out.append("")
    out.append("Weapon damage also raises weapon-scaled ability damage (+k per 1% bonus weapon damage; unsettled "
               "rule WEAPON_SCALED_ABILITY in calc/deadlock_calc.py), so the rotation columns include it; Kinetic "
               "Carbine's base-weapon scaling is not modelled.")
    out.append("")
    rule = {"spirit": f"rotation share at mid >= {LABEL_SPIRIT*100:.0f}%",
            "gun": f"rotation share at mid <= {LABEL_GUN*100:.0f}%",
            "hybrid": f"rotation share at mid between {LABEL_GUN*100:.0f}% and {LABEL_SPIRIT*100:.0f}%",
            "utility": f"at most {UTILITY_MAX_DAMAGING} ability with counted damage, no ability that boosts the gun, "
                       f"and gun DPS rank worse than {UTILITY_GUN_RANK}th"}[label]
    # The label is the base kit's, computed with no items: not what this hero deals in a given match (2026-12-13 gap
    # report: Lash read "gun" and built spirit). The words sit inside the parentheses that live/coach_live.py copies.
    out.append(f"**Label: {label}** (base kit with no items, not what this hero deals in a match: {rule}; share "
               f"{share*100:.0f}%, {damaging} abilities with counted damage).")
    nm = [r["name"] for r in mid["rows"] if r["skipped"] and not (r["no_damage"] and not r["gun_boost"])]
    if nm:
        out.append(f"Caution, not counted in full: {', '.join(nm)} (reasons listed above). The rotation and gun "
                   "totals are a floor.")
    return out


# ----------------------------------------------------------------------------------------- main build
METRICS = [  # key in R, label, decimals, higher_is_better
    ("bullet", "bullet damage", 2, True), ("rps", "fire rate (shots/s)", 2, True), ("clip", "clip", 0, True),
    ("reload", "reload (s)", 2, False), ("burst_dps", "burst DPS", 1, True), ("sustained_dps", "sustained DPS", 1, True),
    ("max_health", "max health", 0, True), ("regen", "health regen (/s)", 1, True),
]
HERO_METRICS = [("MaxMoveSpeed", "move speed (m/s)", True), ("SprintSpeed", "sprint bonus (m/s)", True),
                ("Stamina", "stamina charges", True)]


def rank_of(vals, hk, higher=True):
    v = vals[hk]
    better = sum(1 for x in vals.values() if (x > v + 1e-9 if higher else x < v - 1e-9))
    return better + 1


@exits_on_input_error
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=dc.DEFAULT_DATA)
    ap.add_argument("--out", default=os.path.join(PROJECT, "ontology", "heroes"))
    ap.add_argument("--structured", default=os.path.join(PROJECT, "ontology", "structured"))
    a = ap.parse_args(argv)
    Q.load(a.structured)
    os.makedirs(a.out, exist_ok=True)
    D = dc.Data(a.data)
    add_probes(D)
    vtxt = catalog.get(a.data).version_text
    build = re.search(r"ClientVersion=(\d+)", vtxt).group(1)
    vdate = re.search(r"VersionDate=(.*)", vtxt).group(1).strip()
    chans = load_mechanics()
    dispel = load_dispel_list()

    heroes = sorted(D.heroes, key=lambda k: D.heroes[k]["Name"])
    base = {hk: dc.compute(D, hk, [], 0) for hk in heroes}
    one = {hk: dc.compute(D, hk, [], 1) for hk in heroes}
    vals = {m[0]: {hk: base[hk][m[0]] for hk in heroes} for m in METRICS}
    health_growth.update({hk: (D.heroes[hk].get("LevelScaling") or {}).get("MaxHealth", 0) or 0 for hk in heroes})
    health_late.update({hk: dc.compute(D, hk, [], 30)["max_health"] for hk in heroes})
    for k, _, _ in HERO_METRICS:
        vals[k] = {hk: D.heroes[hk].get(k, 0) or 0 for hk in heroes}
    pts = {hk: [(n, profile_point(D, hk, s, t)) for n, s, t in MATCH_POINTS] for hk in heroes}
    # per-hero data used by rank-based rules
    ult_cd = {hk: header_val(D.acards[hk].get("4") or {}, "AbilityCooldown") or 0 for hk in heroes}
    def mean_cd(hk):
        c = [header_val(D.acards[hk][s], "AbilityCooldown") for s in "123" if D.acards[hk].get(s)]
        c = [x for x in c if x]
        return sum(c) / len(c) if c else 0
    nonult_cd = {hk: mean_cd(hk) for hk in heroes}
    falloff = {hk: D.heroes[hk]["Weapon"].get("FalloffStartRange", 0) for hk in heroes}
    index = []

    for hk in heroes:
        h = D.heroes[hk]
        w = h["Weapon"]
        ls = h.get("LevelScaling") or {}
        ss = h.get("SpiritScaling") or {}
        R0, R1 = base[hk], one[hk]
        P = pts[hk]
        mid = dict(P)["mid"]
        gun_rank = rank_of(vals["sustained_dps"], hk)
        hp_rank = rank_of(vals["max_health"], hk)
        label, share, damaging = label_for(mid, gun_rank)
        name = h["Name"]
        cards = D.acards.get(hk) or {}
        names = {s: cards[s]["Name"] for s in "1234" if cards.get(s)}
        o = [f"# {name}: facts and numbers", "",
             f"Game build {build} ({vdate}). Generated by `data_tools/build_hero_sheets.py` from the game files "
             f"(`hero-data.json`, `ability-cards.json`, `localizations/english.json`), `calc/deadlock_calc.py`, "
             f"`ontology/structured/` (section 4) and `ontology/mechanics/*.md`. Facts and arithmetic only. Tags: [file] game data, [text] in-game tooltip "
             f"text, [inferred] arithmetic or reading, [wiki: Page] Deadlock Wiki page, paraphrased (via "
             f"`ontology/mechanics/`), [unknown]. Raw stat dump: `out/heroes/{slug(name)}.md`.", ""]

        # ---- 1. numbers at a glance
        o += ["## 1. Numbers at a glance [file]", "",
              "No items, level 1 (0 boons). Rank is among the 45 heroes, 1st = highest (for reload, 1st = fastest). "
              "DPS figures are the calculator's, which match `hero-data.json` `Weapon.DPS` / `SustainedDPS`.", "",
              "| stat | value | rank |", "|---|---|---|"]
        pel = w.get("BulletsPerShot", 1) or 1
        for k, lab, nd, hi in METRICS:
            v = R0[k]
            extra = ""
            if k == "bullet" and pel > 1:
                extra = f" x {pel} pellets" + (" (only 1 counts per target)" if R0["pellets_hit"] == 1 else "")
            if k == "bullet" and R0["headshot_mult"] != 1.65:
                extra += f"; headshot x{R0['headshot_mult']:.3f} (hero crit bonus {g(h.get('CritDamageBonusPercent'))}%)"
            o.append(f"| {lab} | {fmt(v, nd)}{extra} | {ordinal(rank_of(vals[k], hk, hi))} of 45 |")
        for k, lab, hi in HERO_METRICS:
            o.append(f"| {lab} | {g(h.get(k))} | {ordinal(rank_of(vals[k], hk, hi))} of 45 |")
        o.append(f"| gun falloff | full damage to {g(round(w.get('FalloffStartRange', 0), 1))} m, "
                 f"x{g(w.get('FalloffEndScale'))} at {g(w.get('FalloffEndRange'))} m | "
                 f"{ordinal(rank_of(falloff, hk))} of 45 (start range) |")
        o.append(f"| melee | light {g(h.get('LightMeleeDamage'))}, heavy {g(h.get('HeavyMeleeDamage'))} | |")
        o.append("")
        o.append("Growth per boon (level-up) [file]: "
                 f"+{g(ls.get('BulletDamage', 0))} bullet damage, +{g(ls.get('MaxHealth', 0))} health, "
                 f"+{g(ls.get('TechPower', 0))} spirit power; burst DPS +{fmt(R1['burst_dps'] - R0['burst_dps'], 2)}, "
                 f"sustained DPS +{fmt(R1['sustained_dps'] - R0['sustained_dps'], 2)} per boon (calculator).")
        if ss:
            gunk = {k: v for k, v in ss.items() if k in ("BulletDamage", "RoundsPerSecond", "ClipSize")}
            rest = {k: v for k, v in ss.items() if k not in gunk}
            if gunk:
                o.append("Spirit power also feeds the gun [file] (`SpiritScaling`): " +
                         ", ".join(f"{k} +{g(v)} per SP" for k, v in gunk.items()))
            if rest:
                o.append("Spirit power also raises other hero stats [file] (`SpiritScaling`): " +
                         ", ".join(f"{STAT_WORDS.get(k, k)} +{g(v)} per SP" for k, v in rest.items()))
        o.append("")
        o.append("| point | souls | boons | bullet | burst DPS | sustained DPS | max health | spirit power |")
        o.append("|---|---|---|---|---|---|---|---|")
        o.append(f"| level 1 | 0 | 0 | {fmt(R0['bullet'], 2)} | {fmt(R0['burst_dps'])} | {fmt(R0['sustained_dps'])} | "
                 f"{fmt(R0['max_health'], 0)} | 0 |")
        for n, p in P:
            R = p["R"]
            o.append(f"| {n} | {p['souls']:,} | {p['boons']} | {fmt(R['bullet'], 2)} | {fmt(R['burst_dps'])} | "
                     f"{fmt(R['sustained_dps'])} | {fmt(R['max_health'], 0)} | {fmt(R['spirit_power'])} |")
        o.append("")
        qu = []
        if h.get("CritDamageReceivedPercent"):
            red = h["CritDamageReceivedPercent"]
            qu.append(f"headshot crit reduction {g(red)}% (`CritDamageReceivedPercent`): headshots against this "
                      f"hero deal x{1 + (dc.HEADSHOT_MULTIPLIER - 1) * (1 - red / 100):.3f} from a hero with no "
                      f"crit bonus, by the wiki formula 1 + 0.65 x (1 + crit bonus) x (1 - crit reduction) "
                      f"[wiki: Weapon Damage]")
        for k in ("HeroBulletLifestealEffectiveness", "HeroSpiritLifestealEffectiveness"):
            if h.get(k) not in (None, 1, 1.0):
                qu.append(f"{k} {g(h[k])}")
        if h.get("BulletResist") or h.get("TechResist"):
            qu.append(f"base bullet resist {g(h.get('BulletResist') or 0)}%, spirit resist {g(h.get('TechResist') or 0)}%")
        if qu:
            o += ["Quirks [file]: " + "; ".join(qu), ""]

        # ---- 2. abilities
        o += ["## 2. Abilities", "",
              "Numbers are base values before Spirit Power, upgrades or items. `x SP` and `/SP` = added per point of "
              "Spirit Power.", ""]
        for s in "1234":
            if cards.get(s):
                o += ability_block(D, hk, s, cards[s], R0) + [""]

        # ---- 3. damage profile
        o += damage_section(D, hk, P, label, share, damaging) + [""]

        # ---- 4. effects
        o += ["## 4. Effects this hero applies", "",
              "Generated from `ontology/structured/` through `query.py`: `effects_table()` rows for this hero "
              "(effect, ability, target if not an enemy, magnitude, duration, first upgrade tier, condition, "
              "[tag source]) and, under each effect that works against enemies, `answers_for_hero_rows()`: the shop items that "
              "block, remove or reduce it, each marked confirmed / confirmed (wiki) / by rule / inferred / "
              "gets through (wiki) / not removed (wiki). Rules and modes: `ontology/mechanics/effects.md`.", ""]
        srows, ablocks = structured_effects(Q, name)
        slot_of = {v: k for k, v in names.items()}
        order = lambda r: (slot_of.get(r["ability"], "9"), r["effect"], r["tier"], r["target"], r["condition"])
        chan_rows = [c for c in chans if c.get("hero") == name]
        unknown_effects = []
        on_enemy = sorted((r for r in srows if r["target"] == "enemy"), key=order)
        on_friend = sorted((r for r in srows if r["target"] != "enemy"), key=order)
        o.append("On enemies:")
        if not on_enemy:
            o.append("- none recorded")
        for r in on_enemy:
            o.append(effect_line(r, slot_of.get(r["ability"], "?")))
            o += [f"  - {x}" for x in ablocks.get((r["ability"], r["tier"], r["effect"], r["target"] == "enemy"), [])]
            if r["magnitude"] is None and r["effect"] in MAGNITUDE_EFFECTS:
                unknown_effects.append(f"{r['effect']} from {r['ability']}: magnitude not in the structured files")
        o += ["", "On self and allies:"]
        if not on_friend:
            o.append("- none recorded")
        for r in on_friend:
            o.append(effect_line(r, slot_of.get(r["ability"], "?")))
            # damage bonuses on the caster's side against enemies (Fixation, Bloodscent) carry answers too
            o += [f"  - {x}" for x in ablocks.get((r["ability"], r["tier"], r["effect"], r["target"] == "enemy"), [])]
        o.append("")
        o.append("Channels and interrupt flags (`channels_and_interrupts.md`, [file]):")
        if chan_rows:
            for c in chan_rows:
                o.append(f"- {c.get('ability')} (slot {c.get('slot')}): channel {c.get('channel time')} s; "
                         f"{c.get('bits')}")
        else:
            o.append("- none of this hero's slot abilities is a channel")
        o.append("")

        # ---- 5. what the kit leans on
        o += ["## 5. What the kit leans on [inferred]", "",
              "Each line: the lean, the rule (see README), and the number that triggered it.", ""]
        leans = lean_rules(D, hk, h, R0, mid, ult_cd, nonult_cd, falloff, vals, cards, chan_rows, P)
        o += [f"- {x}" for x in leans] if leans else ["- no rule fired"]
        o.append("")

        # ---- 6. not known
        o += ["## 6. Not known from the files", ""]
        nk = []
        for r in mid["rows"]:
            for s in r["skipped"]:
                if s != "no damage number on the card":
                    nk.append(f"{r['name']}: {s}")
        nk += unknown_effects
        for c in chan_rows:
            if c.get("channel time") in ("—", "-", ""):
                nk.append(f"{c.get('ability')}: channel time missing in the files")
        nk += WIKI_NOTES.get(name, [])
        hero_list = dispel.get(name, [])
        dl = ", ".join(a + (f" ({q})" if q else "") for a, q in hero_list) or "none of this hero's abilities"
        nk += ["Ability damage against more than one target, bounces, and how many ticks of a damage-per-second "
               "effect really land.",
               "Cooldown reduction, ability range and duration items are not applied anywhere on this page.",
               "Headshot multiplier: x1.65 with the hero crit bonus scaling the +0.65 part, as the calculator uses, "
               "is from the wiki, not the files (a convar says 1.25, which the wiki says is not the hero "
               "multiplier) [wiki: Weapon Damage].",
               "Ability upgrade tier costs (1/2/5 points) are not in the files; the wiki states them [wiki: Boon].",
               f"Dispel Magic: the files only give its text rule. The wiki's removed list for this hero: {dl} "
               "[wiki: Dispel Magic]. An ability missing from the list is unconfirmed, not proven immune."]
        o += [f"- {x}" for x in nk] + [""]

        with open(os.path.join(a.out, slug(name) + ".md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(o))
        partial = [r["name"] for r in mid["rows"] if r["skipped"] and not (r["no_damage"] and not r["gun_boost"])]
        index.append((name, gun_rank, R0["sustained_dps"], hp_rank, R0["max_health"], label, share, partial))

    write_readme(a.out, build, vdate, index, D)
    print(f"wrote {len(index)} hero pages + README to {a.out}")
    from collections import Counter
    print("labels:", dict(Counter(x[5] for x in index)))


def lean_rules(D, hk, h, R0, mid, ult_cd, nonult_cd, falloff, vals, cards, chan_rows, P):
    out = []
    # L1 cooldown reduction
    if rank_of(ult_cd, hk) <= THIRD:
        out.append(f"cooldown reduction (ultimate): ultimate cooldown {g(ult_cd[hk])} s, "
                   f"{ordinal(rank_of(ult_cd, hk))} longest of 45")
    if nonult_cd[hk] and rank_of(nonult_cd, hk) <= THIRD:
        out.append(f"cooldown reduction (abilities): mean base cooldown of abilities 1-3 is "
                   f"{fmt(nonult_cd[hk])} s, {ordinal(rank_of(nonult_cd, hk))} longest of 45")
    # L2 ammo
    w = h["Weapon"]
    empty = R0["clip"] / R0["rps"] if R0["rps"] else 0
    if R0["clip"] <= 12 or empty <= 2.5:
        out.append(f"ammo: clip {fmt(R0['clip'], 0)} rounds, empties in {fmt(empty, 2)} s of fire "
                   f"(rule: clip <= 12 or empties in <= 2.5 s)")
    if R0["reload"] >= 2.5 and R0["reload"] >= empty:
        out.append(f"reload: reload {fmt(R0['reload'], 2)} s is at least as long as the {fmt(empty, 2)} s it takes "
                   "to empty the clip (rule: reload >= 2.5 s and >= time to empty)")
    # L3 many bullets per second
    if R0["rps"] * (R0["pellets_hit"]) >= 8:
        out.append(f"on-hit / build-up effects: {fmt(R0['rps'] * R0['pellets_hit'], 1)} hits per second "
                   "(rule: >= 8)")
    # L4 big bullets
    if R0["bullet"] * R0["pellets_hit"] >= 15:
        out.append(f"per-shot damage (headshots): {fmt(R0['bullet'] * R0['pellets_hit'], 1)} damage per shot "
                   "(rule: >= 15)")
    # L5 pellets / close range
    pel = w.get("BulletsPerShot", 1) or 1
    if pel > 1 or falloff[hk] <= 15:
        out.append(f"close range: {pel} pellet(s) per shot, full damage only to "
                   f"{g(round(falloff[hk], 1))} m (rule: pellets > 1 or falloff starts <= 15 m)")
    elif rank_of(falloff, hk) <= THIRD:
        out.append(f"gun range: full damage to {g(round(falloff[hk], 1))} m, "
                   f"{ordinal(rank_of(falloff, hk))} of 45 (rule: top third)")
    # L6 ability range
    for s in "123":
        c = cards.get(s)
        if not c:
            continue
        cr = header_val(c, "AbilityCastRange")
        if cr and cr <= 12 and any(r["slot"] == s and r["in_rotation"] for r in mid["rows"]):
            out.append(f"range (ability): {c['Name']} cast range is {g(cr)} m (rule: damaging ability "
                       "with cast range <= 12 m)")
        if cr and cr >= 30:
            out.append(f"range (ability): {c['Name']} reaches {g(cr)} m (rule: cast range >= 30 m)")
    # L7 spirit power
    if mid["rot"] and mid["rot_sp"] / mid["rot"] >= 0.05:
        out.append(f"spirit power: +10 SP adds {fmt(mid['rot_sp'])} to the mid rotation "
                   f"(+{mid['rot_sp'] / mid['rot'] * 100:.1f}%; rule: >= 5%)")
    if mid["gun_sp"] > 0.5:
        out.append(f"spirit power (gun): +10 SP adds {fmt(mid['gun_sp'])} to 10 s of gun fire at mid "
                   f"(SpiritScaling in hero-data)")
    # L8 weapon damage
    tot = mid["rot"] + mid["gun"]
    if tot and mid["gun"] / tot >= 0.5:
        out.append(f"weapon damage: gun is {mid['gun'] / tot * 100:.0f}% of the mid damage profile; +10% weapon "
                   f"damage adds {fmt(mid['gun_wp'])} per 10 s (rule: gun share >= 50%)")
    # L9 duration
    for s in "1234":
        c = cards.get(s)
        if not c:
            continue
        d = header_val(c, "AbilityDuration")
        if d and d >= 6:
            out.append(f"ability duration: {c['Name']} lasts {g(d)} s (rule: duration >= 6 s)")
    # L10 charges
    for s in "1234":
        c = cards.get(s)
        if not c:
            continue
        chg = header_val(c, "AbilityCharges") or 1
        up = [i + 1 for i, u in enumerate(c.get("Upgrades") or []) if "AbilityCharges" in u]
        if chg >= 2 or up:
            out.append(f"charges: {c['Name']} has {g(chg)} charge(s)" + (f", +charges at T{up[0]}" if up else "")
                       + " (rule: >= 2 charges or an upgrade adds charges)")
    # L11 channels
    for c in chan_rows:
        t = c.get("channel time", "")
        tv = num(t)   # "∞" (held until released) gives None and is left out
        if tv and tv >= 2 and "Channelled" in c.get("bits", ""):
            out.append(f"staying uninterrupted: {c.get('ability')} channels {t} s (rule: channel >= 2 s)")
    # L12 health
    hr = rank_of(vals["max_health"], hk)
    # what the rank is of, said in the line (2026-12-14: a build author's "low hp" read against "10th of 45" could
    # not tell whether base, growth or late health was meant): base at level 1, growth per boon, and at 30 boons
    growth = (f"; health per boon +{g(health_growth[hk])}, {ordinal(rank_of(health_growth, hk))} of 45; at 30 "
              f"boons, no items, {fmt(health_late[hk], 0)} HP, {ordinal(rank_of(health_late, hk))} of 45 "
              f"(health only: no resist, no items)")
    if hr > 45 - THIRD:
        out.append(f"low base health: level 1, no items, {fmt(R0['max_health'], 0)} HP, {ordinal(hr)} of 45 "
                   f"(rule: bottom third){growth}")
    elif hr <= THIRD:
        out.append(f"high base health: level 1, no items, {fmt(R0['max_health'], 0)} HP, {ordinal(hr)} of 45 "
                   f"(rule: top third){growth}")
    else:
        out.append(f"health: level 1, no items, {fmt(R0['max_health'], 0)} HP, {ordinal(hr)} of 45 (middle "
                   f"third){growth}")
    # L13 lifesteal effectiveness quirks
    for k in ("HeroBulletLifestealEffectiveness", "HeroSpiritLifestealEffectiveness"):
        if h.get(k) not in (None, 1, 1.0):
            out.append(f"lifesteal: {k} = {g(h[k])} (rule: not 1.0)")
    return out


def write_readme(out_dir, build, vdate, index, D):
    pts = ", ".join(f"{n} = {s:,} souls ({D.boons_from_souls(s)} boons, {ability_points(D, s)} ability points, "
                    f"tiers {','.join(map(str, t))})" for n, s, t in MATCH_POINTS)
    o = [f"# Hero sheets: facts and numbers (game build {build}, {vdate})", "",
         "One page per playable hero (45, counting Silver (Transformed) separately, as the game files do). "
         "Generated by `data_tools/build_hero_sheets.py`; re-run it after a patch. Facts and arithmetic only: "
         "opinions, pick rates and play advice live elsewhere.", "",
         "Each page: 1 numbers at a glance with ranks, 2 abilities, 3 damage profile, 4 effects applied and "
         "their answers, 5 what the kit leans on, 6 not known from the files.", "",
         "Tags: [file] game data, [text] in-game tooltip text, [inferred] arithmetic or reading, [wiki: Page] "
         "Deadlock Wiki page, paraphrased (via ontology/mechanics/), [unknown].", "",
         "## Rules used in section 3 (damage profile)", "",
         f"- Match points: {pts}. Tier costs 1/2/5 ability points are not in the files; the wiki states them "
         "[wiki: Boon]. No items at any point, "
         "so the souls only buy boons.",
         f"- Gun = calculator sustained DPS x {g(GUN_WINDOW)} s.",
         "- Rotation = one cast of each ability that has a cooldown (ultimate included), one target, no resists. "
         "Per ability: the largest single-hit damage row, plus the largest damage-per-second row times its "
         "duration (Duration header, else channel time, else the first card stat named *Duration or *Lifetime), "
         f"capped at {g(GUN_WINDOW)} s so both sides use the same window. Not counted: "
         "passive abilities (no cooldown), rows that depend on a count (per bullet, per stack, per metre, per "
         "bounce, 'On Bullet Hit'), weapon-scaled damage, and damage-per-second rows with no duration. Each "
         "page lists what it left out, so the rotation is a floor.",
         f"- +{g(PROBE_SP)} SP and +{g(PROBE_WPN)}% weapon damage: a zero-cost probe item is added to the "
         "calculator, so its own stacking rules apply and the investment bonus stays the same.",
         f"- Label (at the mid point): share = rotation / (rotation + gun). **spirit** if share >= "
         f"{LABEL_SPIRIT*100:.0f}%, **gun** if <= {LABEL_GUN*100:.0f}%, otherwise **hybrid**. **utility** "
         f"overrides when at most {UTILITY_MAX_DAMAGING} ability has counted damage, no ability boosts the hero's "
         f"own gun, and the gun's sustained DPS rank is worse than {UTILITY_GUN_RANK}th "
         f"(this build: {sum(1 for x in index if x[5] == 'utility')} heroes).",
         "- Damage props the card does not type as damage (all of Solomon's, Holliday Crackshot) are skipped by "
         "the calculator; this script adds them with the same arithmetic (base + upgrades + k x SP) and marks them.",
         "- Ability props that raise the hero's own fire rate or bullet damage (Haze Bullet Dance, Wraith Full "
         "Auto, Silver Lycan Curse...) are listed as 'boosts own gun' and not counted.",
         "",
         "## Rules used in section 5 (what the kit leans on)", "",
         "Rank-based rules use the 45 heroes; 'top third' = rank 1-15.", "",
         "| lean | fires when |", "|---|---|",
         "| cooldown reduction (ultimate) | ultimate base cooldown in the top third |",
         "| cooldown reduction (abilities) | mean base cooldown of abilities 1-3 in the top third |",
         "| ammo | clip <= 12 rounds, or the clip empties in <= 2.5 s |",
         "| reload | reload >= 2.5 s and at least as long as emptying the clip |",
         "| on-hit / build-up effects | >= 8 counted hits per second (fire rate x pellets that count) |",
         "| per-shot damage (headshots) | >= 15 damage per shot |",
         "| close range | more than 1 pellet, or falloff starts <= 15 m |",
         "| gun range | falloff start range in the top third (only if not close range) |",
         "| range (ability) | a damaging ability 1-3 with cast range <= 12 m, or any ability 1-3 with cast range >= 30 m |",
         "| spirit power | +10 SP raises the mid rotation by >= 5%; or SP also raises gun damage (SpiritScaling) |",
         "| weapon damage | the gun is >= 50% of the mid damage profile |",
         "| ability duration | any ability with a base Duration >= 6 s |",
         "| charges | an ability has >= 2 charges, or an upgrade adds charges |",
         "| staying uninterrupted | a Channelled ability with channel time >= 2 s (from channels_and_interrupts.md) |",
         "| low / high base health | max health rank in the bottom / top third |",
         "| lifesteal | hero lifesteal effectiveness is not 1.0 |",
         "",
         "## Section 4 answers", "",
         "Effects and answers come from `ontology/structured/` through `query.py` (`effects_table()`, "
         "`answers_for_hero_rows()`); the same facts are tabulated per effect in `ontology/mechanics/effects.md`. "
         "Each answer is marked: confirmed (the game text or files name the effect), confirmed (wiki) (a wiki "
         "row names it, e.g. the Dispel Magic list), by rule (only a general rule such as \"removes non-ultimate "
         "debuffs\" covers it), inferred (through a stat), gets through / not removed (wiki) (the wiki names an "
         "exception). Debuff-resist items share one 'shorter duration' line.", "",
         "## Index", "",
         "Gun DPS and health ranks are at level 1 with no items. 'Not counted' lists abilities whose damage or "
         "gun boost the calculator could not count; with entries there, the label leans toward 'gun' more than "
         "the kit may deserve.", "",
         "| hero | gun sustained DPS rank | health rank | damage profile | rotation share at mid | not counted |",
         "|---|---|---|---|---|---|"]
    for name, gr, gd, hr, hp, lab, sh, partial in index:
        o.append(f"| [{name}]({slug(name)}.md) | {ordinal(gr)} ({fmt(gd)}) | {ordinal(hr)} ({fmt(hp, 0)}) | {lab} | "
                 f"{sh*100:.0f}% | {', '.join(partial) or '-'} |")
    o.append("")
    with open(os.path.join(out_dir, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(o))


if __name__ == "__main__":
    main()
