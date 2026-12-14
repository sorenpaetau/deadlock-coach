"""Project hub for deadlock-coach: a small read-only local web app.

Serves hub/index.html plus a JSON API that reads the repo's files at request time, so the hub is always
current with no build step. Standard library only.

    python hub/server.py                 # http://127.0.0.1:8765/
    python hub/server.py --port 8799
    python hub/server.py --lan           # also reachable from other devices on the local network

Safety rules (enforced in allowed()), an allow-list:
  * only the project folders in SERVE_DIRS, README.md / AGENTS.md / CLAUDE.md at the root, and only text and image
    file types; dotfiles and dot-folders at any depth are refused, and so is anything outside the repo;
  * from the gitignored data/ folder only data/reviews/*.md and images under data/icons/ (other files there contain
    other players' names);
  * GET and HEAD only, bound to 127.0.0.1 (``--lan`` binds all interfaces; opt-in, off by default);
  * /api/live reads exactly one file, data/live/latest.json (written by live/coach_live.py).

Graph previews come from ontology/structured/query.py (graph_for), imported once and reloaded when its JSON
files change.
"""
import argparse
import json
import mimetypes
import os
import re
import subprocess
import sys
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = os.path.realpath(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HUB = os.path.join(ROOT, "hub")
GIT = r"C:\Program Files\Git\cmd\git.exe"
PATCH_DATE = "2026-11-26"
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
TEXT_EXT = {".md", ".py", ".json", ".txt", ".ps1", ".tsv", ".csv", ".html", ".js", ".css", ".jsonl"}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".claude"}

LAYERS = [
    # key, title, one sentence, folders (repo-relative)
    ("rules", "Rules and numbers",
     "How the game works: effects, removal and immunity, healing, channels, economy, damage formulas. Written from "
     "the game files and in-game text, every line tagged with where it came from.", ["ontology/mechanics"]),
    ("structured", "Structured ontology",
     "Per-entity effect facts (who applies, removes, blocks or reduces what, with target, magnitude, duration and "
     "upgrade tier) as entities, relations and rules, rebuilt by build.py from the game files. The graph previews "
     "and the hero table's effects column are drawn from it.", ["ontology/structured"]),
    ("heroes", "Hero fact sheets",
     "One page per hero: abilities, upgrades and the numbers that matter, from game build 6913.",
     ["ontology/heroes"]),
    ("stats", "Behaviour statistics",
     "What Eternus-level players actually did since the last patch: items, matchups, ability orders, baselines. "
     "Evidence to weigh, not instructions.", ["stats"]),
    ("playbook", "Opinion / playbook",
     "What good players say and why: counter-buying, itemization, macro, per-hero pages. Kept apart from the rules.",
     ["playbook"]),
    ("sources", "Sources",
     "The raw opinion inputs (videos, Reddit threads, written guides), indexed in playbook/sources_fetched.md.",
     ["sources"]),
    ("eval", "Coach tests and reviews",
     "The tests, the theorycraft runs and match reviews.", ["eval", "data/reviews"]),
    ("live", "Live reading",
     "Reading the match from the screen (scoreboard, shop) by screen capture and icon matching.", ["live"]),
    ("calc", "Calculator",
     "The maths layer: damage, effective HP and item value worked out from the numbers.", ["calc"]),
]


# ------------------------------------------------------------------ path rules
# Allow-list: only these repo folders and root files, only these file types. Anything else is refused: dotfiles and
# dot-folders at any depth, data/ apart from the two exceptions below, and anything outside the repo.
SERVE_DIRS = {"audit", "calc", "coach", "data_tools", "eval", "hub", "live", "logs", "ontology", "out", "playbook",
              "stats"}
SERVE_ROOT_FILES = {"readme.md", "agents.md", "claude.md"}


def allowed(rel):
    """Return the absolute path for a repo-relative path if it may be served, else None."""
    if rel is None or "\x00" in rel:
        return None
    rel = rel.replace("\\", "/").lstrip("/")
    full = os.path.realpath(os.path.join(ROOT, rel))
    root_l = ROOT.lower()
    if not full.lower().startswith(root_l + os.sep):
        return None
    low = [p.lower() for p in os.path.relpath(full, ROOT).replace("\\", "/").split("/")]
    if any(p.startswith(".") or p in SKIP_DIRS for p in low):
        return None
    ext = os.path.splitext(low[-1])[1]
    if ext not in TEXT_EXT and ext not in IMAGE_EXT:
        return None
    if len(low) == 1:
        return full if low[0] in SERVE_ROOT_FILES else None
    if low[0] == "data":
        ok = ((len(low) == 3 and low[1] == "reviews" and ext == ".md")
              or (len(low) >= 3 and low[1] == "icons" and ext in IMAGE_EXT))
        return full if ok else None
    return full if low[0] in SERVE_DIRS else None


def rel_of(full):
    return os.path.relpath(full, ROOT).replace("\\", "/")


def fmt_time(ts):
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))


def walk_files(rel_dir):
    """All files under a repo folder that the server allows."""
    base = os.path.join(ROOT, rel_dir)
    out = []
    if os.path.isfile(base):
        return [base] if allowed(rel_dir) else []
    for dp, dns, fns in os.walk(base):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS)
        for fn in sorted(fns):
            full = os.path.join(dp, fn)
            if allowed(rel_of(full)):
                out.append(full)
    return out


def count_lines(full):
    try:
        with open(full, "rb") as f:
            return f.read().count(b"\n")
    except OSError:
        return 0


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as f:
        return f.read()


# ------------------------------------------------------------------ markdown tree
def markdown_files():
    out = []
    for dp, dns, fns in os.walk(ROOT):
        relp = rel_of(dp)
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS)
        if relp == "data" or relp.startswith("data/"):
            pass  # filtered per file by allowed()
        for fn in sorted(fns):
            if not fn.lower().endswith(".md"):
                continue
            full = os.path.join(dp, fn)
            rel = rel_of(full)
            if allowed(rel):
                st = os.stat(full)
                out.append({"path": rel, "mtime": fmt_time(st.st_mtime), "ts": st.st_mtime,
                            "lines": count_lines(full)})
    return out


# ------------------------------------------------------------------ sources index
def parse_sources():
    rel = "playbook/sources_fetched.md"
    rows = []
    try:
        text = read_text(rel)
    except OSError:
        return {"rows": [], "by_kind": {}, "pre_patch": 0, "undated": 0}
    for line in text.splitlines():
        m = re.search(r"data/sources/(\S+?\.md)", line)
        if not line.startswith("|") or not m:
            continue
        fname = m.group(1)
        kind = ("Reddit" if fname.startswith("reddit_") else "YouTube" if fname.startswith("yt_")
                else "Written guide" if fname.startswith("web_") else "Other")
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        date = next((c for c in cells if re.fullmatch(r"\d{4}-\d{2}-\d{2}", c)), None)
        title = cells[1] if len(cells) > 1 else fname
        rows.append({"file": fname, "kind": kind, "date": date, "title": title, "raw": line})
    by_kind = Counter(r["kind"] for r in rows)
    return {"rows": rows, "by_kind": dict(by_kind),
            "pre_patch": sum(1 for r in rows if r["date"] and r["date"] < PATCH_DATE),
            "undated": sum(1 for r in rows if not r["date"])}


# ------------------------------------------------------------------ icons
def icon_map():
    rel = "data/icons/index.tsv"
    items, heroes = {}, {}
    try:
        lines = read_text(rel).splitlines()
    except OSError:
        return {"items": {}, "heroes": {}}
    hdr = lines[0].split("\t")
    for line in lines[1:]:
        row = dict(zip(hdr, line.split("\t")))
        path = "data/icons/" + row.get("file", "")
        if not allowed(path) or not os.path.exists(os.path.join(ROOT, path)):
            continue
        if row.get("kind") == "item":
            if row.get("variant") == "shop" or row["name"] not in items:
                items[row["name"]] = path
        elif row.get("kind") == "hero" and row.get("variant") == "sm":
            heroes[row["name"]] = path
    return {"items": items, "heroes": heroes}


# ------------------------------------------------------------------ overview
def git_log(n=15):
    if not os.path.exists(GIT):
        return []
    try:
        r = subprocess.run([GIT, "-C", ROOT, "log", f"-{n}", "--date=format:%Y-%m-%d %H:%M",
                            "--pretty=format:%h%x1f%ad%x1f%s"], capture_output=True, timeout=8,
                           encoding="utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError):
        return []
    if r.returncode != 0:
        return []
    out = []
    for line in r.stdout.splitlines():
        p = line.split("\x1f")
        if len(p) == 3:
            out.append({"hash": p[0], "date": p[1], "subject": p[2]})
    return out


def hero_list():
    """The 45 playable heroes, from the fact-sheet headings (Silver (Transformed) is its own entry)."""
    out = []
    d = os.path.join(ROOT, "ontology", "heroes")
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not fn.endswith(".md") or fn.lower() == "readme.md":
            continue
        slug = fn[:-3]
        first = read_text("ontology/heroes/" + fn).split("\n", 1)[0]
        name = re.sub(r"^#\s*", "", first).split(":")[0].strip() or slug
        out.append({"slug": slug, "name": name})
    return out


def overview():
    layers = []
    for key, title, blurb, folders in LAYERS:
        files = [f for fo in folders for f in walk_files(fo)]
        md = [rel_of(f) for f in files if f.lower().endswith(".md")]
        mt = max((os.stat(f).st_mtime for f in files), default=0)
        lines = sum(count_lines(f) for f in files if os.path.splitext(f)[1].lower() in TEXT_EXT)
        layers.append({"key": key, "title": title, "blurb": blurb, "folders": folders, "files": len(files),
                       "md_files": md, "lines": lines, "mtime": fmt_time(mt) if mt else None})
    src = parse_sources()
    heroes = hero_list()
    try:
        fx, meta, fx_err = sq_hero_effects(), sq_meta(), None
    except Exception as e:  # the tracker still loads if the structured files are mid-rebuild
        fx, meta, fx_err = {}, None, f"{type(e).__name__}: {e}"
    rows = []
    for h in heroes:
        names = [h["name"]] + (["Holiday"] if h["name"] == "Holliday" else []) + \
                ([h["name"][4:]] if h["name"].startswith("The ") else [])
        pat = re.compile(r"\b(" + "|".join(re.escape(n) for n in names) + r")\b")
        n_src = [r["file"] for r in src["rows"] if pat.search(r["raw"])]

        def page(rel):
            return rel if os.path.exists(os.path.join(ROOT, rel)) else None
        rows.append({"name": h["name"], "slug": h["slug"],
                     "sheet": page(f"ontology/heroes/{h['slug']}.md"),
                     "stats": page(f"stats/heroes/{h['slug']}.md"),
                     "playbook": page(f"playbook/heroes/{h['slug']}.md"),
                     "sources": len(n_src),
                     "effects": fx.get(h["name"], {}).get("effects"),
                     "effects_enemy": fx.get(h["name"], {}).get("enemy")})
    for L in layers:
        if L["key"] == "structured":
            if meta:
                t = meta["entity_types"]
                L["extra"] = (f"{meta['entities']:,} entities ({t.get('hero', 0)} heroes, {t.get('ability', 0)} "
                              f"abilities, {t.get('item', 0)} items, {t.get('effect', 0)} effects), "
                              f"{meta['relations']:,} relations, {meta['rules']} rules. {meta['wiki_rows']} "
                              f"wiki-confirmed rows ({meta['wiki_relations']} relations, {meta['wiki_confirmed']} "
                              f"rule confirmations, {meta['wiki_exceptions']} exceptions). Built {meta['built']}.")
                L["structured"] = meta
            else:
                L["extra"] = "Could not read the structured files: " + fx_err
            L["md_files"] = sorted(L["md_files"], key=lambda p: (not p.endswith("README.md"), p)) + \
                ["ontology/COMPARISON.md"] * os.path.exists(os.path.join(ROOT, "ontology", "COMPARISON.md"))
        if L["key"] == "playbook":
            L["extra"] = f"{sum(1 for r in rows if r['playbook'])} of {len(rows)} heroes have a playbook page"
        if L["key"] == "heroes":
            L["extra"] = f"{sum(1 for r in rows if r['sheet'])} of {len(rows)} heroes have a fact sheet " \
                         "(Silver's transformed form counts as its own hero, as in the game files)"
        if L["key"] == "stats":
            L["extra"] = f"{sum(1 for r in rows if r['stats'])} of {len(rows)} heroes have a statistics page"
        if L["key"] == "sources":
            plural = {"YouTube": "YouTube videos", "Reddit": "Reddit threads", "Written guide": "written guides",
                      "Other": "other"}
            L["extra"] = (f"{len(src['rows'])} fetched: " +
                          ", ".join(f"{v} {plural.get(k, k)}" for k, v in
                                    sorted(src["by_kind"].items(), key=lambda kv: -kv[1])) +
                          f". {src['pre_patch']} dated before the {PATCH_DATE} patch, {src['undated']} undated.")
            L["md_files"] = ["playbook/sources_fetched.md", "playbook/sources.md"] + L["md_files"]
    logs = []
    for f in walk_files("logs"):
        if f.lower().endswith(".md"):
            logs.append({"path": rel_of(f), "mtime": fmt_time(os.stat(f).st_mtime), "ts": os.stat(f).st_mtime})
    logs.sort(key=lambda x: -x["ts"])
    return {"layers": layers, "coverage": rows, "sources": {k: v for k, v in src.items() if k != "rows"},
            "commits": git_log(), "logs": logs, "icons": icon_map(), "patch_date": PATCH_DATE,
            "generated": fmt_time(time.time())}


# ------------------------------------------------------------------ graph data (ontology/structured/query.py)
# The graph previews are drawn from query.graph_for (the structured files are the source of truth for per-entity
# effect facts). The module is imported once and reloaded with query.load() when one of its JSON files changes.
# graph_for's nodes carry id/type/label plus kind, slot (items), target_side and effect_kind (effects); those are
# passed through as they are. The longer side-panel details (props, upgrades, a rule's wiki lists) are read from
# the same loaded data (query.entities, query.slots, query.rules); nothing is computed differently.
STRUCT = os.path.join(ROOT, "ontology", "structured")
STRUCT_FILES = ("entities", "relations", "rules")
sys.dont_write_bytecode = True  # the hub writes nothing, not even __pycache__ next to query.py
from ontology.structured import query as SQ  # noqa: E402

_sq_lock = threading.RLock()
_sq_state = {"key": None, "loaded": None}
DEFENSE_P = ("blocks", "removes", "reduces")


def sq_ready():
    """Reload the structured files when their modification time changed. Call with _sq_lock held."""
    key = tuple(os.path.getmtime(os.path.join(STRUCT, n + ".json")) for n in STRUCT_FILES)
    if _sq_state["key"] != key:
        SQ.load(STRUCT)
        _sq_state.update(key=key, loaded=time.time())
    return SQ


def sq_meta():
    """Counts for the tracker card and the graph page footer."""
    with _sq_lock:
        sq_ready()
        wiki_rel = sum(1 for r in SQ.relations if r["tag"] == "wiki")
        conf = sum(len(r.get("confirmed", [])) for r in SQ.rules)
        exc = sum(len(r.get("exceptions", [])) for r in SQ.rules)
        types = Counter(e["type"] for e in SQ.entities.values())
        built = max(os.path.getmtime(os.path.join(STRUCT, n + ".json")) for n in STRUCT_FILES)
        return {"entities": len(SQ.entities), "entity_types": dict(types), "relations": len(SQ.relations),
                "rules": len(SQ.rules), "wiki_relations": wiki_rel, "wiki_confirmed": conf, "wiki_exceptions": exc,
                "wiki_rows": wiki_rel + conf + exc, "built": fmt_time(built)}


def sq_hero_effects():
    """Per hero name: number of `applies` rows of its kit, and how many target enemies (from effects_table)."""
    with _sq_lock:
        sq_ready()
        out = {}
        for row in SQ.effects_table():
            if not row["ability"]:
                continue
            d = out.setdefault(row["source"], {"effects": 0, "enemy": 0})
            d["effects"] += 1
            d["enemy"] += row["target"].startswith("enemy")
        return out


def _ent_label(eid):
    if eid.startswith("rule:"):
        return next((f"{r['p']} {SQ._object(r)}" for r in SQ.rules if r["id"] == eid), eid)
    if eid not in SQ.entities:
        return eid
    if eid in SQ.slots:
        return f"{SQ.entities[SQ.slots[eid]['s']]['name']} · {SQ.entities[eid]['name']}"
    return SQ.entities[eid]["name"]


def _list_entry(entry):
    d = {k: entry[k] for k in ("o", "at_tier", "note", "scope", "src", "tag") if k in entry}
    if "o" in entry:
        d["label"] = _ent_label(entry["o"])
    if "effect" in entry:
        d["effect"] = _ent_label(entry["effect"])
    return d


GRAPH_NODE_KEYS = ("kind", "slot", "target_side", "effect_kind")


def node_info(eid, icons, gnode=None):
    """Everything the side panel shows for one node. `gnode` = the graph_for node: its kind, slot, target_side
    and effect_kind are copied as they are."""
    d = _node_info(eid, icons)
    for k in GRAPH_NODE_KEYS:
        if gnode and k in gnode:
            d[k] = gnode[k]
    return d


def _node_info(eid, icons):
    if eid.startswith("rule:"):
        r = next(x for x in SQ.rules if x["id"] == eid)
        q = r["q"]
        return {"id": eid, "type": "rule", "label": f"{r['p']} {SQ._object(r)}", "p": r["p"],
                "holder": r["s"], "holder_label": _ent_label(r["s"]), "scope": q.get("scope", ""),
                "covers": r["o_class"].get("covers", [r["o_class"]["kind"]]), "except": r["except"],
                "q": {k: v for k, v in q.items() if k != "scope"}, "tag": r["tag"], "src": r["src"],
                "confirmed": [_list_entry(e) for e in r.get("confirmed", [])],
                "exceptions": [_list_entry(e) for e in r.get("exceptions", [])]}
    e = SQ.entities[eid]
    d = {"id": eid, "type": e["type"], "label": e["name"], "name": e["name"], "props": e.get("props", {}),
         "tag": e.get("tag"), "src": e.get("src", "")}
    if e["type"] == "ability" and eid in SQ.slots:
        s = SQ.slots[eid]
        d.update(hero=s["s"], hero_name=SQ.entities[s["s"]]["name"], slot=s["q"].get("slot"),
                 ultimate=s["q"].get("is_ultimate", False), upgrades=e.get("upgrades", []),
                 icon=icons["heroes"].get(SQ.entities[s["s"]]["name"]))
    elif e["type"] == "item":
        d["icon"] = icons["items"].get(e["name"])
    elif e["type"] == "hero":
        d["icon"] = icons["heroes"].get(e["name"])
        sheet = "ontology/heroes/" + re.sub(r"[^a-z0-9]+", "-", e["name"].lower().replace("&", "")
                                            .replace("(", "").replace(")", "")).strip("-") + ".md"
        d["sheet"] = sheet if os.path.exists(os.path.join(ROOT, sheet)) else None
    return d


def _uniq(edges):
    seen, out = set(), []
    for e in edges:
        k = json.dumps(e, sort_keys=True)
        if k not in seen:
            seen.add(k)
            out.append(e)
    return out


def _effect_group(e):
    """Which side an effect node sits on: applied to enemies, to self/allies, or defended against."""
    if e["p"] in DEFENSE_P:
        return "def"
    return "enemy" if e.get("target", "enemy") == "enemy" else "own"


STYLE_RANK = {"file": 0, "text": 1, "wiki": 2, "rule": 3, "inferred": 4}


class Band:
    """One drawn picture: columns of node ids plus merged edges (parallel facts become one line)."""

    def __init__(self, title, heads):
        self.title, self.heads = title, heads
        self.cols = [[] for _ in heads]
        self.where = {}  # node id -> column
        self.group = {}
        self.edges = {}  # (s, o, p) -> drawn edge
        self.base = {}  # drawn id -> ontology id

    def add(self, nid, col, group="", base=None):
        if nid not in self.where:
            self.where[nid] = col
            self.cols[col].append(nid)
            self.group[nid] = group
            self.base[nid] = base or nid
        return nid

    def edge(self, s, o, fact):
        p = fact["p"]
        style = "rule" if p == "has_rule" else fact["tag"]
        k = (s, o, p)
        d = self.edges.setdefault(k, {"s": s, "o": o, "p": p, "facts": [], "style": style})
        d["facts"].append(fact)
        if STYLE_RANK.get(style, 9) < STYLE_RANK.get(d["style"], 9):
            d["style"] = style

    def out(self):
        edges = []
        for d in self.edges.values():
            tiers = {f["at_tier"] for f in d["facts"] if "at_tier" in f}
            if d["p"] == "has_rule":  # graph_for's has_rule edge carries the rule's tier (at_tier) when tier-gated
                rt = [f["at_tier"] for f in d["facts"] if "at_tier" in f]
                if rt:
                    d["rule_tier"] = rt[0]
            tiers = sorted(tiers)
            d["tiers"] = tiers
            d["tags"] = sorted({f["tag"] for f in d["facts"]})
            edges.append(d)
        return {"title": self.title, "heads": self.heads, "cols": self.cols, "groups": self.group,
                "base": self.base, "edges": edges}


def _slot_key(aid):
    s = SQ.slots.get(aid, {}).get("q", {})
    return (1 if s.get("is_ultimate") else 0, str(s.get("slot", "")))


def kit_band(selfg, hid, title, heads, with_hero=True, extra=None):
    """Hero (optional) -> abilities -> effects/rules -> answers, from graph_for("hero", H).

    graph_for("hero") has the kit and the shop items that answer the effects working against enemies (the same
    answers a matchup shows). `extra` = (graph, kit ids of the other hero) adds the other side's own abilities
    that hold a removal/block rule or a direct defense against these effects."""
    b = Band(title, heads)
    c0 = 0 if with_hero else -1
    abil_col, eff_col, ans_col = c0 + 1, c0 + 2, c0 + 3
    if with_hero:
        b.add(hid, 0)
    kit = sorted((e["o"] for e in selfg["edges"] if e["p"] == "has_ability" and e["s"] == hid), key=_slot_key)
    for aid in kit:
        b.add(aid, abil_col)
    kitset = set(kit)
    drawn = set()

    def draw(e, s, o):
        b.edge(s, o, e)
        drawn.add(json.dumps(e, sort_keys=True))

    for e in selfg["edges"]:
        s, o, p = e["s"], e["o"], e["p"]
        if p == "has_ability" and s == hid:
            if with_hero:
                draw(e, s, o)
            else:
                drawn.add(json.dumps(e, sort_keys=True))  # shown by the column heading
        elif s in kitset and o.startswith("effect:"):
            g = _effect_group(e)
            draw(e, s, b.add(f"{o}#{g}", eff_col, g, o))
        elif s in kitset and o.startswith("rule:"):
            draw(e, s, b.add(o, eff_col, "rule"))
        elif s.startswith("item:"):
            b.add(s, ans_col)
            if o.startswith("effect:"):
                g = "enemy" if p in DEFENSE_P else _effect_group(e)
                draw(e, s, b.add(f"{o}#{g}", eff_col, g, o))
            elif o.startswith("rule:"):
                draw(e, s, b.add(o, eff_col, "rule"))
            elif o in kitset:
                draw(e, s, o)
            else:  # e.g. an item relation to an ability outside the kit: still drawn
                b.add(o, ans_col)
                draw(e, s, o)
        elif s in kitset:  # wiki relation from an ability to an item or ability
            b.add(o, ans_col)
            draw(e, s, o)
    if extra:
        other_g, other_kit = extra
        for e in other_g["edges"]:
            s, o, p = e["s"], e["o"], e["p"]
            if s not in other_kit:
                continue
            if p == "has_rule":
                r = next(x for x in SQ.rules if x["id"] == o)
                if r["p"] in ("removes", "blocks"):
                    b.add(s, ans_col)
                    draw(e, s, b.add(o, eff_col, "rule"))
            elif p in ("removes", "blocks") and f"{o}#enemy" in b.where:
                b.add(s, ans_col)
                draw(e, s, f"{o}#enemy")
    # wiki confirmations / exceptions between a rule and an ability or item drawn in this band
    sources = [selfg] + ([extra[0]] if extra else [])
    for g in sources:
        for e in g["edges"]:
            if e["p"] in ("confirmed_on", "exception_for") and e["s"] in b.where and e["o"] in b.where:
                draw(e, e["s"], e["o"])
    # answers: own abilities first, then items by name
    b.cols[ans_col].sort(key=lambda n: (0 if n.startswith("ability:") else 1, _ent_label(n)))
    return b, drawn


def item_band(g, iid):
    b = Band("", ["Built from / upgrades into", "Item", "Effects, rules and named abilities"])
    b.add(iid, 1)
    drawn = set()
    for e in g["edges"]:
        s, o, p = e["s"], e["o"], e["p"]
        if p == "upgrades_into":
            b.add(s if o == iid else o, 0)
            b.edge(s, o, e)
        elif o.startswith("effect:"):
            grp = _effect_group(e)
            b.edge(s, b.add(f"{o}#{grp}", 2, grp, o), e)
        elif o.startswith("rule:"):
            b.edge(s, b.add(o, 2, "rule"), e)
        elif e["p"] in ("confirmed_on", "exception_for"):
            continue  # after the loop, when both ends are placed
        else:
            b.add(o, 2, "named")
            b.edge(s, o, e)
        drawn.add(json.dumps(e, sort_keys=True))
    for e in g["edges"]:
        if e["p"] in ("confirmed_on", "exception_for") and e["s"] in b.where and e["o"] in b.where:
            b.edge(e["s"], e["o"], e)
            drawn.add(json.dumps(e, sort_keys=True))
    return b, drawn


def _hero_graph(hid):
    g = SQ.graph_for("hero", hid)
    return {"nodes": g["nodes"], "edges": _uniq(g["edges"])}


def graph_view(kind, name, opponent=None):
    """The JSON for one graph preview: bands to draw, node details, and any relation left undrawn."""
    icons = icon_map()
    with _sq_lock:
        sq_ready()
        if kind == "hero":
            hid = SQ._find(name, "hero")
            graph = _hero_graph(hid)
            hname = SQ.entities[hid]["name"]
            band, drawn = kit_band(graph, hid, "", ["Hero", "Abilities", "Effects and rules", "Items that answer"])
            bands, gnodes = [band], [graph]
            title = f"{hname}: abilities, effects, answers"
            why = (f"What each of {hname}'s abilities applies (to enemies, or to {hname} and allies), the rules "
                   f"it carries, and the shop items that block, remove or reduce the effects that work against "
                   f"enemies (graph_for hero).")
            extra = {}
        elif kind == "item":
            iid = SQ._find(name, "item")
            graph = SQ.graph_for("item", iid)
            graph = {"nodes": graph["nodes"], "edges": _uniq(graph["edges"])}
            band, drawn = item_band(graph, iid)
            bands, gnodes = [band], [graph]
            iname = SQ.entities[iid]["name"]
            title = f"{iname}: what it touches"
            why = (f"What {iname} applies, blocks, removes or reduces, the general rules it carries (one node "
                   f"each; click a rule for its wiki-confirmed list and exceptions), and what it is built from "
                   f"or upgrades into.")
            extra = {}
        elif kind == "matchup":
            if opponent is None:
                name, opponent = (re.split(r"\s+vs\.?\s+", name, flags=re.I) + [""])[:2]
            a, b = SQ._find(name, "hero"), SQ._find(opponent, "hero")
            main = SQ.graph_for("matchup", a, b)
            graph = {"nodes": main["nodes"], "edges": _uniq(main["edges"])}
            an, bn = SQ.entities[a]["name"], SQ.entities[b]["name"]
            sa, sb = _hero_graph(a), _hero_graph(b)
            kit_a = {e["o"] for e in sa["edges"] if e["p"] == "has_ability" and e["s"] == a}
            kit_b = {e["o"] for e in sb["edges"] if e["p"] == "has_ability" and e["s"] == b}
            b1, d1 = kit_band(sa, a, f"{an} brings → {bn} answers with",
                              [an, f"{an}'s abilities", "Effects and rules", f"{bn}'s answers (own abilities, items)"],
                              extra=(main, kit_b))
            b2, d2 = kit_band(sb, b, f"{bn} brings → {an} answers with",
                              [bn, f"{bn}'s abilities", "Effects and rules", f"{an}'s answers (own abilities, items)"],
                              extra=(main, kit_a))
            bands, drawn, gnodes = [b1, b2], d1 | d2, [main, sa, sb]
            title = f"Matchup: {an} against {bn}"
            why = ("Each side's abilities, the effects they apply (enemy-facing and on their own side), and what "
                   "the other side answers them with: its own abilities that remove or block, then shop items.")
            extra = {}
        else:
            raise ValueError("kind must be hero, item or matchup")
        ids = {n for bd in bands for n in bd.where}
        by_id = {}
        for g in gnodes:
            for n in g["nodes"]:
                by_id.setdefault(n["id"], n)
        nodes = {}
        for bd in bands:
            for nid, base_id in bd.base.items():
                info = dict(node_info(base_id, icons, by_id.get(base_id)))
                info["id"], info["base"], info["group"] = nid, base_id, bd.group.get(nid, "")
                nodes[nid] = info
        drawn_keys = {json.dumps(e, sort_keys=True) for bd in bands for d in bd.edges.values() for e in d["facts"]}
        undrawn = [e for e in graph["edges"] if json.dumps(e, sort_keys=True) not in drawn_keys | drawn]
        out_bands = [bd.out() for bd in bands]
        return {"kind": kind, "title": title, "why": why, "bands": out_bands, "nodes": nodes,
                "graph_for": {"nodes": len(graph["nodes"]), "edges": len(graph["edges"]), **extra},
                "drawn": {"nodes": len(ids), "edges": sum(len(bd["edges"]) for bd in out_bands),
                          "facts": sum(len(d["facts"]) for bd in out_bands for d in bd["edges"])},
                "undrawn": undrawn, "meta": sq_meta()}


def graph_index():
    """Picker lists and counts for the graph page."""
    with _sq_lock:
        sq_ready()
        heroes = sorted(e["name"] for e in SQ.entities.values() if e["type"] == "hero")
        with_rel = {r["s"] for r in SQ.relations if r["p"] != "upgrades_into"} | {r["s"] for r in SQ.rules}
        items = sorted(e["name"] for eid, e in SQ.entities.items() if e["type"] == "item" and eid in with_rel)
        return {"heroes": heroes, "items": items, "meta": sq_meta()}


# ------------------------------------------------------------------ live coach (live/coach_live.py)
LIVE_FILE = os.path.join(ROOT, "data", "live", "latest.json")


def live_latest():
    """data/live/latest.json as written by live/coach_live.py (hero names only, no player names), or idle.

    Only this one fixed file is read; the rest of data/live/ stays unserved."""
    try:
        with open(LIVE_FILE, encoding="utf-8") as f:
            obj = json.load(f)
    except FileNotFoundError:
        return {"status": "idle", "note": "no live message yet (start live/coach_live.py)"}
    except (OSError, ValueError) as e:  # caught mid-write: the page keeps its last copy
        return {"status": "unavailable", "note": f"latest.json not readable right now: {type(e).__name__}"}
    obj["server_time"] = time.time()
    return obj


# ------------------------------------------------------------------ HTTP
class Handler(BaseHTTPRequestHandler):
    server_version = "deadlock-hub/1"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (time.strftime("%H:%M:%S"), fmt % args))

    def send(self, code, body, ctype="text/plain; charset=utf-8", head=False):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if not head:
            self.wfile.write(body)

    def send_json(self, obj, head=False):
        body = obj if isinstance(obj, bytes) else json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send(200, body, "application/json; charset=utf-8", head)

    def do_HEAD(self):
        self.do_GET(head=True)

    def do_POST(self):
        self.send(405, "read-only")

    do_PUT = do_DELETE = do_PATCH = do_POST

    def do_GET(self, head=False):
        try:
            self.route(head)
        except Exception as e:  # keep the server alive; show the error
            self.send(500, f"error: {type(e).__name__}: {e}", head=head)

    def route(self, head):
        u = urlsplit(self.path)
        path = unquote(u.path)
        q = parse_qs(u.query)
        if path in ("/", "/index.html"):
            return self.serve_file(os.path.join(HUB, "index.html"), head)
        if path == "/api/status":
            return self.send_json(json.loads(read_text("hub/status.json")), head)
        if path == "/api/overview":
            return self.send_json(overview(), head)
        if path == "/api/tree":
            return self.send_json({"files": markdown_files()}, head)
        if path == "/api/file":
            rel = (q.get("path") or [""])[0]
            full = allowed(rel)
            if not full or not rel.lower().endswith(".md"):
                return self.send(403, "forbidden", head=head)
            if not os.path.isfile(full):
                return self.send(404, "not found", head=head)
            st = os.stat(full)
            return self.send_json({"path": rel_of(full), "mtime": fmt_time(st.st_mtime),
                                   "text": read_text(rel_of(full))}, head)
        if path == "/api/graph/index":
            return self.send_json(graph_index(), head)
        if path == "/api/graph":
            kind = (q.get("kind") or ["hero"])[0]
            name = (q.get("name") or q.get("a") or [""])[0]
            opp = (q.get("b") or [None])[0]
            try:
                return self.send_json(graph_view(kind, name, opp), head)
            except ValueError as e:  # unknown or ambiguous name: say so instead of a 500
                return self.send(404, str(e), head=head)
        if path == "/api/live":
            return self.send_json(live_latest(), head)
        if path.startswith("/api/"):
            return self.send(404, "unknown endpoint", head=head)
        full = allowed(path)
        if not full:
            return self.send(403, "forbidden", head=head)
        if not os.path.isfile(full):
            return self.send(404, "not found", head=head)
        return self.serve_file(full, head)

    def serve_file(self, full, head):
        ext = os.path.splitext(full)[1].lower()
        ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
        if ext in (".md", ".py", ".ps1", ".tsv", ".txt", ".jsonl", ".csv"):
            ctype = "text/plain"
        if ctype.startswith("text/") or ctype in ("application/json", "application/javascript"):
            ctype += "; charset=utf-8"
        with open(full, "rb") as f:
            self.send(200, f.read(), ctype, head)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--lan", action="store_true",
                    help="bind to all interfaces so another device on the local network can open the hub")
    args = ap.parse_args()
    mimetypes.add_type("application/javascript", ".js")
    mimetypes.add_type("text/css", ".css")
    host = "0.0.0.0" if args.lan else "127.0.0.1"
    srv = ThreadingHTTPServer((host, args.port), Handler)
    print(f"deadlock-coach hub: http://127.0.0.1:{args.port}/  (repo {ROOT}; Ctrl+C to stop)", flush=True)
    if args.lan:
        print(f"--lan: listening on all interfaces (port {args.port}); the read-only hub is now visible to the "
              "local network.", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
