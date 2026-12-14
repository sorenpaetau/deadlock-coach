"""Throwaway: download item icons + hero portraits listed in deadlock-api assets JSON.
Usage: python fetch_icons.py   (run from anywhere; paths are relative to the project root)
Stdlib only. Sequential, 0.2 s apart, skips existing files, logs errors and continues.
"""
import json, os, re, struct, sys, time, urllib.request, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
UA = "deadlock-ontology-hobby/0.1"
ITEM_FIELDS = [("shop", "shop_image"), ("image", "image")]
HERO_FIELDS = [("sm", "icon_image_small"), ("vert", "top_bar_vertical_image"), ("card", "icon_hero_card")]

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from game import catalog  # noqa: E402
from game import text as T  # noqa: E402
items_json = catalog.get().api_items
heroes_json = catalog.get().api_heroes

# hosts allowed = hosts that appear in the two json files' image fields
allowed = set()
for e in items_json:
    for k in ("image", "shop_image"):
        if e.get(k): allowed.add(urllib.parse.urlparse(e[k]).hostname)
for h in heroes_json:
    for u in (h.get("images") or {}).values():
        if isinstance(u, str) and u.startswith("http"): allowed.add(urllib.parse.urlparse(u).hostname)
print("allowed hosts:", allowed)

def safe(name):
    return re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9]+", "_", name)).strip("_")

slug = T.slug

def img_info(path):
    b = open(path, "rb").read(32)
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", b[16:24])
        return f"{w}x{h}", "png"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "?x?", "webp"
    return "?x?", "unknown"

def download(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return "skipped"
    if urllib.parse.urlparse(url).hostname not in allowed:
        raise ValueError("host not allowed")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    open(dest, "wb").write(data)
    time.sleep(0.2)
    return "downloaded"

# ---- targets ----
from game import item_text  # noqa: E402
names = [e["name"] for e in item_text.entries(catalog.get())]
by_name = {}
for e in items_json:
    if e["type"] == "upgrade":
        cur = by_name.get(e["name"])
        if cur is None or (cur.get("disabled") and not e.get("disabled")):
            by_name[e["name"]] = e
jobs = []  # (kind, id, name, slot, tier, variant, url, filename, dir)
nomatch = []
for n in names:
    e = by_name.get(n)
    if not e: nomatch.append(("item", n)); continue
    for var, f in ITEM_FIELDS:
        if e.get(f):
            jobs.append(("item", e["id"], n, e.get("item_slot_type", "").capitalize(), e.get("item_tier", ""), var,
                         e[f], f"{safe(n)}__{e['id']}__{var}.png", P("data", "icons", "items")))
        else:
            nomatch.append(("item-no-" + f, n))
hero_by_slug = {slug(h["name"]): h for h in heroes_json}
for st in sorted(slug(h["Name"]) for h in catalog.get().heroes.values()):
    h = hero_by_slug.get(st)
    if not h: nomatch.append(("hero", st)); continue
    for var, f in HERO_FIELDS:
        u = (h.get("images") or {}).get(f)
        if u:
            jobs.append(("hero", h["id"], h["name"], "", "", var, u, f"{safe(h['name'])}__{h['id']}__{var}.png", P("data", "icons", "heroes")))
        else:
            nomatch.append(("hero-no-" + f, h["name"]))

for d in (P("data", "icons", "items"), P("data", "icons", "heroes")):
    os.makedirs(d, exist_ok=True)

counts = {"downloaded": 0, "skipped": 0, "failed": 0}
rows = []
for kind, id_, name, slot, tier, var, url, fname, d in jobs:
    dest = os.path.join(d, fname)
    try:
        counts[download(url, dest)] += 1
        size, fmt = img_info(dest)
        rows.append((kind, id_, name, slot, tier, var, fname, size, fmt))
    except Exception as ex:
        counts["failed"] += 1
        print("FAIL", name, var, url, ex)
with open(P("data", "icons", "index.tsv"), "w", encoding="utf-8", newline="") as f:
    f.write("kind\tid\tname\tslot\ttier\tvariant\tfile\tsize\tformat\n")
    for r in rows:
        k = r[0]; sub = "items" if k == "item" else "heroes"
        f.write("\t".join(str(x) for x in (r[0], r[1], r[2], r[3], r[4], r[5], sub + "/" + r[6], r[7], r[8])) + "\n")
print(counts, "jobs", len(jobs), "rows", len(rows))
print("no match / no image:", nomatch)
