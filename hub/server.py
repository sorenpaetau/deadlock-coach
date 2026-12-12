"""Project hub for deadlock-coach: a small read-only local web app.

Serves hub/index.html plus a JSON API that reads the repo's files at request time, so the hub is always
current with no build step. Standard library only.

    python hub/server.py                 # http://127.0.0.1:8765/
    python hub/server.py --port 8799
    python hub/server.py --lan           # also reachable from other devices on the local network

Safety rules (enforced in allowed()):
  * only paths inside the repo; .git is never served;
  * from the gitignored data/ folder only data/reviews/*.md, data/screens/readings/timeline.md and
    images under data/icons/ (other files there contain other players' names);
  * GET and HEAD only, bound to 127.0.0.1 (``--lan`` binds all interfaces; opt-in, off by default);
  * /api/live reads exactly one file, data/live/latest.json (written by live/coach_live.py).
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
     "Test cases, the coach's answers, scores, post-mortems and match reviews.", ["eval", "data/reviews"]),
    ("live", "Live reading",
     "Reading the match from the screen (scoreboard, shop) by screen capture and icon matching.", ["live"]),
    ("calc", "Calculator",
     "The maths layer: damage, effective HP and item value worked out from the numbers.", ["calc"]),
]


# ------------------------------------------------------------------ path rules
def allowed(rel):
    """Return the absolute path for a repo-relative path if it may be served, else None."""
    if rel is None or "\x00" in rel:
        return None
    rel = rel.replace("\\", "/").lstrip("/")
    full = os.path.realpath(os.path.join(ROOT, rel))
    root_l = ROOT.lower()
    if not (full.lower() == root_l or full.lower().startswith(root_l + os.sep)):
        return None
    parts = os.path.relpath(full, ROOT).replace("\\", "/").split("/")
    low = [p.lower() for p in parts]
    if low[0] in (".git", ".."):
        return None
    if low[0] == "data":
        ok = ((len(low) == 3 and low[1] == "reviews" and low[2].endswith(".md"))
              or low == ["data", "screens", "readings", "timeline.md"]
              or (len(low) >= 3 and low[1] == "icons" and os.path.splitext(low[-1])[1] in IMAGE_EXT))
        if not ok:
            return None
    return full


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
                     "sources": len(n_src)})
    for L in layers:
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


# ------------------------------------------------------------------ graph data (reuses viz/build_data.py)
_graph_lock = threading.Lock()
_graph_cache = {"key": None, "data": None}


def graph_inputs():
    files = [os.path.join(ROOT, "viz", "build_data.py"), os.path.join(ROOT, "out", "graph.json"),
             os.path.join(ROOT, "out", "items.md")]
    for sub in ("ontology/mechanics", "out/heroes"):
        d = os.path.join(ROOT, sub)
        files += [os.path.join(d, f) for f in os.listdir(d)] if os.path.isdir(d) else []
    return files


def graph_data():
    """Run viz/build_data.py's extraction (everything above its report section) in memory.

    The script writes viz/index.html at the end; we execute only the part that builds `data`, so nothing on
    disk changes. Cached until any input file changes."""
    key = tuple((f, os.path.getmtime(f)) for f in graph_inputs() if os.path.exists(f))
    with _graph_lock:
        if _graph_cache["key"] == key:
            return _graph_cache["data"]
        path = os.path.join(ROOT, "viz", "build_data.py")
        src = open(path, encoding="utf-8").read()
        marker = "# ---------------------------------------------------------------- report"
        cut = src.find(marker)
        if cut < 0:
            raise RuntimeError("viz/build_data.py: report marker not found")
        ns = {"__file__": path, "__name__": "hub_viz_data"}
        exec(compile(src[:cut], path, "exec"), ns)
        data = dict(ns["data"])
        data["skipped"] = [{"src": s, "reason": r, "row": row} for s, r, row in ns.get("skipped", [])]
        data["icons"] = icon_map()
        data["generated"] = fmt_time(time.time())
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        _graph_cache.update(key=key, data=body)
        return body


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
        if path == "/api/graph":
            return self.send_json(graph_data(), head)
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
