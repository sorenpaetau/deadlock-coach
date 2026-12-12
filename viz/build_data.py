"""Build the ontology explorer page.

Reads ontology/mechanics/*.md (relations as markdown tables), out/graph.json (hero -> ability,
item slot/tier/cost, upgrades_into) and the stat sheets out/items.md + out/heroes/*.md, turns them into
one JSON structure (nodes + relations, every relation keeping its source file and original table row),
and inlines it into viz/template.html -> viz/index.html.

Naive on purpose: table rows are mapped to effects by section heading, sources are resolved by name, and
the removal page's prose cells are mapped to effects by keywords. Everything that can't be mapped is
printed under "SKIPPED" so it can be fixed in the markdown.

Usage:  python viz/build_data.py            (paths are relative to the repo root)
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MECH = os.path.join(ROOT, "ontology", "mechanics")
OUT = os.path.join(ROOT, "out")
VIZ = os.path.join(ROOT, "viz")

EFFECTS_MD = "ontology/mechanics/effects.md"
REMOVAL_MD = "ontology/mechanics/removal_and_immunity.md"
HEALING_MD = "ontology/mechanics/healing_and_antiheal.md"
CHANNELS_MD = "ontology/mechanics/channels_and_interrupts.md"
ECONOMY_MD = "ontology/mechanics/economy_and_slots.md"

# (id, display name, group, page, heading prefix)
EFFECTS = [
    ("stun", "Stun", "Crowd control", EFFECTS_MD, "Stun"),
    ("silence", "Silence", "Crowd control", EFFECTS_MD, "Silence"),
    ("move-silence", "Movement silence", "Crowd control", EFFECTS_MD, "Movement silence"),
    ("disarm", "Disarm", "Crowd control", EFFECTS_MD, "Disarm"),
    ("root", "Immobilize / root", "Crowd control", EFFECTS_MD, "Immobilize"),
    ("sleep", "Sleep", "Crowd control", EFFECTS_MD, "Sleep"),
    ("fear", "Fear", "Crowd control", EFFECTS_MD, "Fear"),
    ("hex", "Hex, petrify, freeze", "Crowd control", EFFECTS_MD, "Hex"),
    ("curse", "Curse", "Crowd control", EFFECTS_MD, "Curse"),
    ("displacement", "Displacement", "Crowd control", EFFECTS_MD, "Displacement"),
    ("slow", "Movement slow", "Slows", EFFECTS_MD, "Movement slow"),
    ("firerate-slow", "Fire-rate slow", "Slows", EFFECTS_MD, "Fire-rate slow"),
    ("dot", "Damage over time", "Damage and resist", EFFECTS_MD, "Damage over time"),
    ("resist-shred", "Resist shred", "Damage and resist", EFFECTS_MD, "Resist shred"),
    ("damage-amp", "Damage-taken amp", "Damage and resist", EFFECTS_MD, "Damage-taken amp"),
    ("damage-reduction", "Outgoing damage cut", "Damage and resist", EFFECTS_MD, "Outgoing damage reduction"),
    ("buff-removal", "Buff removal", "Damage and resist", EFFECTS_MD, "Buff removal"),
    ("antiheal", "Healing reduction", "Healing", HEALING_MD, "Healing reduction"),
    ("healing", "Healing and lifesteal", "Healing", HEALING_MD, "Who heals"),
]
EFFECT_NAME = {e[0]: e[1] for e in EFFECTS}

# Every debuff-type effect. Used when a removal row says "all negative effects" / "debuffs".
DEBUFFS = ["stun", "silence", "move-silence", "disarm", "root", "sleep", "fear", "hex", "curse",
           "slow", "firerate-slow", "dot", "resist-shred", "damage-amp", "damage-reduction", "antiheal"]
# The Unstoppable state per removal_and_immunity.md ("What the Unstoppable state actually is").
UNSTOPPABLE = ["stun", "silence", "sleep", "root", "disarm", "slow", "curse", "move-silence"]

KEYWORDS = [  # order matters: matched text is consumed
    ("firerate-slow", r"fire[- ]rate slow"),
    ("move-silence", r"movement silence|silencemovement|dash ?disabled"),
    ("antiheal", r"anti-?heal|healing reduction"),
    ("resist-shred", r"resist shred"),
    ("stun", r"\bstun"),
    ("silence", r"\bsilence"),
    ("sleep", r"\bsleep|\bslept"),
    ("root", r"\broot|immobiliz"),
    ("disarm", r"disarm"),
    ("fear", r"\bfear"),
    ("curse", r"\bcurse|glitch"),
    ("hex", r"\bhex\b|petrif|pigeon|rabbit"),
    ("slow", r"\bslow"),
]
GENERIC = r"debuff|negative|invulnerable|everything"
TAG_RANK = {"inferred": 0, "text": 1, "file": 2}

skipped = []  # (file, reason, row)


def skip(src, reason, row=""):
    skipped.append((src, reason, row.strip()))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("&", "and")).strip()


def tags_in(text):
    return re.findall(r"\[(file|text|inferred)", text or "")


def weakest(tags, default="text"):
    return min(tags, key=lambda t: TAG_RANK[t]) if tags else default


def strip_tags(text):
    return re.sub(r"\[(file|text|inferred)[^\]]*\]", "", text or "").strip(" ;,/")


# ---------------------------------------------------------------- markdown tables
def parse_tables(rel):
    """Yield dicts: h2, h3, header (list), rows (list of (cells, raw line)), plus section prose."""
    lines = read(rel).splitlines()
    h2 = h3 = ""
    tables, prose = [], defaultdict(list)
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            h2, h3 = line[3:].strip(), ""
        elif line.startswith("### "):
            h3 = line[4:].strip()
        elif line.strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header = [c.strip().lower() for c in line.strip().strip("|").split("|")]
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                raw = lines[i].strip()
                cells = [c.strip() for c in raw.strip("|").split("|")]
                if len(cells) != len(header):
                    skip(rel, f"row has {len(cells)} cells, header has {len(header)}", raw)
                else:
                    rows.append((dict(zip(header, cells)), raw))
                i += 1
            tables.append({"h2": h2, "h3": h3, "header": header, "rows": rows})
            continue
        elif h2 and not line.startswith("#"):
            prose[h2].append(line.rstrip())
        i += 1
    return tables, prose


# ---------------------------------------------------------------- base nodes (graph + stat sheets)
graph = json.loads(read("out/graph.json"))
BUILD = str(graph.get("build", "6913"))
heroes, items, abilities = {}, {}, {}
hero_abils = defaultdict(list)
upgrades = []
for t in graph["triples"]:
    s, p, o = t["s"], t["p"], t["o"]
    if p == "is_a" and o == "Hero":
        heroes.setdefault(s, {"id": "hero:" + s, "type": "hero", "name": s})
    elif p == "is_a" and o == "Item":
        items.setdefault(s, {"id": "item:" + s, "type": "item", "name": s})
    elif p in ("slot", "tier", "cost"):
        items.setdefault(s, {"id": "item:" + s, "type": "item", "name": s})[p] = o
    elif p == "has_ability":
        aid = f"ab:{s}/{o}"
        slot = (t.get("attrs") or {}).get("slot")
        abilities[aid] = {"id": aid, "type": "ability", "name": o, "hero": "hero:" + s,
                          "slot": "ult" if slot == "ultimate" else slot}
        hero_abils[s].append(aid)
    elif p == "upgrades_into":
        upgrades.append((s, o))

# items.md: activation + description lines
cur = None
for line in read("out/items.md").splitlines():
    m = re.match(r"^### (.+?) — (.+)$", line)
    if m:
        cur = items.get(m.group(1))
        if cur is None:
            skip("out/items.md", "item heading not in graph.json", line)
        else:
            cur["activation"] = m.group(2).strip()
            cur["text"] = []
        continue
    if line.startswith("## ") or line.startswith("# "):
        cur = None
        continue
    if cur is not None and line.strip() and not line.startswith(("Upgrades into:", "Upgrades from:")):
        cur["text"].append(line.strip())

# heroes/*.md: stat lines + ability text
for fn in sorted(os.listdir(os.path.join(OUT, "heroes"))):
    txt = read("out/heroes/" + fn).splitlines()
    m = re.match(r"^# (.+) \(hero_", txt[0])
    hname = m.group(1) if m else None
    if hname not in heroes:
        skip("out/heroes/" + fn, "hero file name not in graph.json", txt[0])
        continue
    heroes[hname]["stats"] = [l for l in txt[1:] if l.strip() and not l.startswith("#")][:4]
    heroes[hname]["file"] = "out/heroes/" + fn
    cur = None
    for line in txt:
        m = re.match(r"^## (?:Ability \d|Ultimate): (.+?)(?: — (.*))?$", line)
        if m:
            cur = abilities.get(f"ab:{hname}/{m.group(1)}")
            if cur is None:
                skip("out/heroes/" + fn, "ability heading not in graph.json", line)
            else:
                cur["text"] = [m.group(2)] if m.group(2) else []
            continue
        if cur is not None and line.strip():
            cur["text"].append(line.strip())
for h in heroes.values():
    h["abilities"] = hero_abils[h["name"]]

items_by_norm = {norm(n): n for n in items}


# ---------------------------------------------------------------- name resolution
def split_parts(cell):
    """'Chain Gang / Bashdown' -> ['Chain Gang', 'Bashdown']; returns parts with parenthetical alts."""
    out = []
    masked = re.sub(r"\([^)]*\)", lambda m: m.group(0).replace(",", "\x00").replace("/", "\x01"), cell)
    for part in re.split(r"\s+/\s+|,\s+", masked):
        part = part.replace("\x00", ",").replace("\x01", "/")
        part = part.strip().strip("*")
        alts = re.findall(r"\(([^)]*)\)", part)
        base = re.sub(r"\s*\([^)]*\)", "", part).strip()
        out.append((base, alts, part))
    return out


def find_item(name):
    n = norm(name)
    if not n:
        return None
    if n in items_by_norm:
        return items[items_by_norm[n]]
    for k, v in items_by_norm.items():
        if k.startswith(n) or n.startswith(k):
            return items[v]
    return None


def find_ability(hero_names, name):
    n = norm(re.sub(r"\s+T[123]$", "", name))
    if not n:
        return None
    pool = [a for h in hero_names for a in hero_abils.get(h, [])]
    for test in (lambda k: k == n, lambda k: k.startswith(n) or n.startswith(k),
                 lambda k: n in k or k in n):
        hits = [a for a in pool if test(norm(abilities[a]["name"]))]
        if hits:
            return abilities[hits[0]]
    return None


def owner_heroes(owner):
    owner = owner.strip()
    if owner in heroes:
        # "Silver" also searches "Silver (Transformed)" as a fallback
        return [owner] + [h for h in heroes if h != owner and h.startswith(owner + " (")]
    base = re.sub(r"\s*\(.*\)", "", owner)
    return [h for h in heroes if h == base or h.startswith(base + " (")]


def resolve(source, typ, owner, src, raw):
    """Return list of (node, tier) for a table's source cell."""
    is_item = typ.lower().startswith("item")
    parts = split_parts(source)
    owners = [o.strip() for o in re.split(r"\s+/\s+", owner)] if owner else []
    found = []
    for idx, (base, alts, orig) in enumerate(parts):
        tier = None
        m = re.search(r"\s+(T[123])$", base)
        if m:
            tier, base = m.group(1), base[:m.start()]
        if any(a.lower() == "upgrade" for a in alts):
            tier = tier or "upgrade"
        node = None
        if is_item:
            node = find_item(base)
            if node is None:  # "Slow resist (Juggernaut, Enduring Speed, Fleetfoot)"
                for alt in alts:
                    subs = [find_item(x) for x in re.split(r",\s*", alt)]
                    if subs and all(subs):
                        found.extend((s_, tier) for s_ in subs)
                        node = "multi"
        else:
            own = owners[idx] if len(owners) == len(parts) else (owners[0] if owners else "")
            hs = owner_heroes(own)
            if hs:
                node = find_ability(hs, base)
                for alt in alts:
                    node = node or find_ability(hs, alt)
        if node is None:
            skip(src, f"could not resolve source '{orig}' (owner '{owner}', type '{typ}')", raw)
        elif node != "multi":
            found.append((node, tier))
    return found


# ---------------------------------------------------------------- relations
rels = []
rel_index = {}


def add_rel(kind, node, eff, tier, fields, tag, src, raw, rule=False):
    key = (kind if kind in ("applies", "no_stop") else "answer", node["id"], eff, tier if kind == "applies" else None,
           fields.get("detail", "") if kind == "applies" else None)
    if key in rel_index:
        r = rel_index[key]
        if raw not in r["rows"]:
            r["rows"].append(raw)
            if src not in r["srcs"]:
                r["srcs"].append(src)
        if r.get("rule") and not rule:  # explicit statement beats a rule expansion
            r.update(kind=kind, tag=tag, rule=False, **{k: v for k, v in fields.items() if v})
        elif TAG_RANK[tag] > TAG_RANK[r["tag"]] and not rule:
            r["tag"] = tag
        return r
    r = {"kind": kind, "s": node["id"], "o": "eff:" + eff, "tag": tag, "srcs": [src], "rows": [raw]}
    if tier:
        r["tier"] = tier
    if rule:
        r["rule"] = True
    r.update({k: v for k, v in fields.items() if v})
    rel_index[key] = r
    rels.append(r)
    return r


def cell(row, *names):
    for n in names:
        for k, v in row.items():
            if k == n or k.startswith(n + " "):
                return v
    return ""


# --- effects.md + healing page: APPLIES
effect_prose = {}
stated_counts = {}
for page in (EFFECTS_MD, HEALING_MD):
    tables, prose = parse_tables(page)
    for e in EFFECTS:
        if e[3] == page:
            for h2, lines in prose.items():
                if h2.lower().startswith(e[4].lower()):
                    effect_prose[e[0]] = lines
    for tb in tables:
        eff = next((e[0] for e in EFFECTS if e[3] == page and tb["h2"].lower().startswith(e[4].lower())), None)
        if tb["h3"].startswith("Effect types found"):
            for row, raw in tb["rows"]:
                name = row["effect"].lower().replace("-", " ")
                for e in EFFECTS:
                    if name.startswith(e[4].lower().replace("-", " ")):
                        stated_counts.setdefault(e[0], (int(row["hero abilities"]), int(row["items"])))
                        break
            continue
        if eff is None:
            if "source" in tb["header"]:
                skip(page, f"table under '{tb['h2']}' has no effect mapping ({len(tb['rows'])} rows)")
            continue
        for row, raw in tb["rows"]:
            source = cell(row, "source")
            typ, owner = cell(row, "type"), cell(row, "owner")
            detail = cell(row, "effect", "kind", "what", "resist")
            if eff == "healing" and tb["h3"]:
                detail = (("ally: " if tb["h3"].startswith("Allies") else "self: ") + detail).strip()
            mag = cell(row, "magnitude")
            if cell(row, "resist") and cell(row, "magnitude"):
                detail = cell(row, "resist")
            note = cell(row, "note")
            trig = cell(row, "trigger")
            if trig:
                note = (trig + ("; " + note if note else "")).strip()
            tagcell = cell(row, "tag")
            tag = weakest(tags_in(tagcell), "text")
            extra = strip_tags(tagcell)
            if extra:
                note = (note + "; " + extra).strip("; ") if note else extra
            if owner.lower() == "self" or "(not " in (mag + detail):
                skip(page, "self-only or explicitly 'not' this effect", raw)
                continue
            fields = {"detail": strip_tags(detail), "magnitude": mag, "duration": cell(row, "duration"),
                      "note": note}
            kind = "applies"
            if "ignores" in detail and "caster" in detail:
                kind = "blocks"  # "Shadow Transformation: caster *ignores* it" inside an applies table
                skip(page, "row is an immunity inside an applies table -> stored as BLOCKS", raw)
            for node, tier in resolve(source, typ, owner, page, raw):
                add_rel(kind, node, eff, tier, fields, tag, page, raw)

# --- removal_and_immunity.md: REMOVES / BLOCKS / REDUCES / DOES NOT STOP


def paragraphs(lines):
    """Re-join hard-wrapped markdown lines; a blank line or a '- ' bullet starts a new paragraph."""
    out = []
    for l in lines:
        s = l.strip()
        if not s or s.startswith("|"):
            out.append("")
        elif s.startswith("- ") or not out or not out[-1]:
            out.append(s)
        else:
            out[-1] += " " + s
    return [p for p in out if p]


def find_effects(text):
    t = re.sub(r"non-\w+", " ", text.lower())  # "non-stun debuffs" names stun only to exclude it
    found = []
    for eid, pat in KEYWORDS:
        if re.search(pat, t):
            found.append(eid)
            t = re.sub(pat, " ", t)
    if "unstoppable" in t:
        found += [e for e in UNSTOPPABLE if e not in found]
    return found


def find_verb(text, default=None):
    t = text.lower()
    if re.search(r"purg|remov|dispel|cleans", t):
        return "removes"
    if re.search(r"immun|suppress|unstoppable|invulnerable|ignores|block", t):
        return "blocks"
    if re.search(r"reduc|resist|shorten", t):
        return "reduces"
    return default


def answer_row(nodes, text, tag, page, raw, notes, default_verb=None):
    if not nodes:
        return  # already reported by resolve()
    verb = find_verb(text, default_verb)
    effs = find_effects(strip_tags(text))
    rule = False
    if not effs and re.search(GENERIC, text.lower()):
        effs = [e for e in DEBUFFS if not ("non-stun" in text.lower() and e == "stun")]
        rule = True
    if not verb or not effs:
        skip(page, f"no {'verb' if not verb else 'effect'} found in '{text[:70]}'", raw)
        return
    for node, _tier in nodes:
        for e in effs:
            n = notes
            if rule:
                n = (f"rule '{text.strip()[:90]}' expanded to every debuff type; " + notes).strip("; ")
            add_rel(verb, node, e, None, {"note": n}, "inferred" if rule else tag, page, raw, rule=rule)


tables, _ = parse_tables(REMOVAL_MD)
no_stop = []
for tb in tables:
    hdr = tb["header"]
    if hdr[0] == "item":
        for row, raw in tb["rows"]:
            nodes = resolve(row["item"], "item", "", REMOVAL_MD, raw)
            note = "; ".join(x for x in (row.get("does not do / restriction", ""), row.get("numbers", ""))
                             if x and x != "—")
            answer_row(nodes, row["what it does"], weakest(tags_in(row["tag"])), REMOVAL_MD, raw, note)
    elif hdr[0] == "ability" and "effect" in hdr:
        for row, raw in tb["rows"]:
            nodes = resolve(row["ability"], "hero ability", row["hero"], REMOVAL_MD, raw)
            answer_row(nodes, row["effect"], weakest(tags_in(row["tag"])), REMOVAL_MD, raw, "")
    elif hdr[0] == "defensive tool":
        for row, raw in tb["rows"]:
            tool = row["defensive tool"]
            nodes = resolve(tool, "item", "", REMOVAL_MD, raw)
            if not nodes:
                continue
            rowtag = weakest(tags_in(row["tag"]))
            answer_row(nodes, row["blocks"], rowtag, REMOVAL_MD, raw, "", default_verb="blocks")
            for frag in row["gets through"].split(";"):
                fl = frag.lower()
                if not fl.strip() or re.search(r"isn't stated|not stated|unknown", fl):
                    continue
                if "blocked" in fl:  # "Rabbit Hex and Baba pigeon are *blocked*"
                    for node, _ in nodes:
                        for e in find_effects(strip_tags(frag)):
                            add_rel("blocks", node, e, None, {"note": strip_tags(frag)},
                                    weakest(tags_in(frag), rowtag), REMOVAL_MD, raw)
                    continue
                for e in find_effects(strip_tags(frag)):
                    for node, _ in nodes:
                        no_stop.append((node, e, strip_tags(frag), weakest(tags_in(frag), rowtag), raw))

for node, e, frag, tag, raw in no_stop:
    # a rule-expanded "removes all debuffs" is withdrawn where the page says this effect gets through
    for k in [k for k, r in rel_index.items() if k[0] == "answer" and k[1] == node["id"] and k[2] == e]:
        if rel_index[k].get("rule"):
            rels.remove(rel_index.pop(k))
    r = add_rel("no_stop", node, e, None, {"note": frag}, tag, REMOVAL_MD, raw)

# --- healing reduction answers healing (derived from the anti-heal table)
for r in [r for r in rels if r["kind"] == "applies" and r["o"] == "eff:antiheal"]:
    node = items.get(r["s"][5:]) if r["s"].startswith("item:") else abilities.get(r["s"])
    add_rel("reduces", node, "healing", None,
            {"magnitude": r.get("magnitude", ""), "duration": r.get("duration", ""),
             "note": "derived: applies healing reduction (incoming healing) to the target"},
            r["tag"], HEALING_MD, r["rows"][0])

# --- channels page: channel info on ability nodes
tables, _ = parse_tables(CHANNELS_MD)
for tb in tables:
    if tb["header"][:2] != ["hero", "ability"]:
        continue
    for row, raw in tb["rows"]:
        hits = resolve(row["ability"], "hero ability", row["hero"], CHANNELS_MD, raw)
        for node, _ in hits:
            ct = row["channel time"]
            node["channel"] = (f"channel {ct}s · " if ct not in ("—", "") else "") + row["bits"].replace("**", "")
            node["channel_src"] = CHANNELS_MD

# --- upgrades: graph.json is the source; cross-check the economy page list
eco_pairs = set()
for line in read(ECONOMY_MD).splitlines():
    if line.startswith("- ") and " → " in line:
        chain = [re.sub(r"\s*\(.*?\)", "", x).strip() for x in line[2:].split(" → ")]
        for a, b in zip(chain, chain[1:]):
            for bb in b.split(", "):
                eco_pairs.add((a, bb))
graph_pairs = set(upgrades)
upg_rels = []
for a, b in sorted(graph_pairs):
    if a in items and b in items:
        upg_rels.append({"kind": "upgrades_into", "s": "item:" + a, "o": "item:" + b, "tag": "file",
                         "srcs": ["out/graph.json"]})
    else:
        skip("out/graph.json", f"upgrade {a} -> {b} involves a non-shop item")
eco_only = sorted(p for p in eco_pairs - graph_pairs if p[0] in items and p[1] in items)
graph_only = sorted(graph_pairs - eco_pairs)

# ---------------------------------------------------------------- assemble
nodes = []
for e in EFFECTS:
    nodes.append({"id": "eff:" + e[0], "type": "effect", "name": e[1], "group": e[2], "page": e[3],
                  "text": paragraphs(effect_prose.get(e[0], []))[:8]})
nodes += sorted(heroes.values(), key=lambda n: n["name"])
nodes += sorted(abilities.values(), key=lambda n: n["id"])
nodes += sorted(items.values(), key=lambda n: (n.get("slot", ""), n.get("tier", 0), n["name"]))
has_ab = [{"kind": "has_ability", "s": abilities[a]["hero"], "o": a, "tag": "file", "srcs": ["out/graph.json"]}
          for a in sorted(abilities)]
all_rels = rels + has_ab + upg_rels
for i, r in enumerate(all_rels):
    r["id"] = i

data = {"build": BUILD, "nodes": nodes, "rels": all_rels,
        "sources": [EFFECTS_MD, REMOVAL_MD, HEALING_MD, CHANNELS_MD, ECONOMY_MD, "out/graph.json",
                    "out/items.md", "out/heroes/*.md"]}

# ---------------------------------------------------------------- report
print(f"build {BUILD}")
print("nodes:", dict(Counter(n["type"] for n in nodes)), "total", len(nodes))
print("relations:", dict(Counter(r["kind"] for r in all_rels)), "total", len(all_rels))
print("relations by tag:", dict(Counter(r["tag"] for r in all_rels)))
print("rule-expanded answer relations:", sum(1 for r in rels if r.get("rule")))
print("\napplies per effect (hero abilities / items) vs counts stated in effects.md:")
for e in EFFECTS:
    rs = [r for r in rels if r["kind"] == "applies" and r["o"] == "eff:" + e[0]]
    ab = len({r["s"] for r in rs if r["s"].startswith("ab:")})
    it = len({r["s"] for r in rs if r["s"].startswith("item:")})
    ans = len({r["s"] for r in rels if r["kind"] in ("removes", "blocks", "reduces") and r["o"] == "eff:" + e[0]})
    st = stated_counts.get(e[0])
    print(f"  {e[0]:17} {ab:3} / {it:2}   answers {ans:3}   stated {st if st else '-'}")
print(f"\nupgrades: graph.json {len(graph_pairs)} pairs; economy page {len(eco_pairs)} pairs")
print("  on economy page only:", eco_only or "none")
print("  in graph.json only:", graph_only or "none")
heroes_with = {abilities[r["s"]]["hero"] for r in rels if r["s"].startswith("ab:")}
heroes_wo = [h for h in heroes if "hero:" + h not in heroes_with]
print("heroes with no effect relations:", heroes_wo or "none")
print("items with any effect relation:", len({r["s"] for r in rels if r["s"].startswith("item:")}), "of", len(items))
print(f"\nSKIPPED ({len(skipped)}):")
for src, reason, row in skipped:
    print(f"  [{os.path.basename(src)}] {reason}" + (f"\n      {row[:150]}" if row else ""))

# ---------------------------------------------------------------- write page
with open(os.path.join(VIZ, "template.html"), encoding="utf-8") as f:
    tpl = f.read()
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = tpl.replace("/*__DATA__*/null", blob)
if html == tpl:
    sys.exit("template placeholder /*__DATA__*/null not found")
with open(os.path.join(VIZ, "index.html"), "w", encoding="utf-8", newline="\n") as f:
    f.write(html)
print(f"\nwrote viz/index.html ({len(html.encode('utf-8')) / 1024:.0f} KB, data {len(blob) / 1024:.0f} KB)")
