"""Recount the "Who says it" lines on the playbook situation pages (stdlib only).

Each principle on playbook/situations/*.md has a line like
    - **Who says it**: 11 authors (widely repeated, 4 from one thread): Name [yt-..], Reddit user [rd-.. c:..], ...;
      6 post-patch.
That count mixes named video/guide creators with anonymous Reddit commenters. This script splits it:

    - **Who says it**: widely repeated: 7 named creators (6 after 2026-11-26, 2 state a rank) + 4 Reddit
      commenters (1 thread): Name [yt-..], ...

Rules (owner, 2026-12-13, after playbook/REDTEAM.md):
- A named creator is a video channel or a written-guide author (yt-, old video/guide tags, web guides). One name
  counts once per principle.
- Every "Reddit user" (and "N Reddit users", "commenter") is a Reddit commenter. Threads are counted separately;
  a thread counts once toward independence.
- The grade comes from named creators only: 4+ widely repeated, 2-3 some, 1 single source, 0 "Reddit only".
  Reddit comments can support a grade but never promote it.
- "After <date>": named creators with a supporting source dated on or after the change the reason depends on:
  2026-11-30 (rift resistances removed) for principles about the Rift, else 2026-11-26 (the comeback patch).
- "State a rank": the source header (sources_index.json `claimed_rank`) states a rank; unverified, often the
  title describing the player shown.
- Authors listed after "stale since 2026-11-30" are not counted (as before).

Usage:
  python data_tools/recount_sources.py report   # print what would change, and the grade movement
  python data_tools/recount_sources.py write    # rewrite the lines in place
  python data_tools/recount_sources.py json OUT # per-principle counts as JSON
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(ROOT, "playbook", "situations")
INDEX = os.path.join(ROOT, "playbook", "sources_index.json")
SOURCES_MD = os.path.join(ROOT, "playbook", "sources.md")

PATCH = "2026-11-26"
RIFT_CHANGE = "2026-11-30"


def load_sources():
    idx = {}
    for e in json.load(open(INDEX, encoding="utf-8")):
        stem = os.path.splitext(e["file"])[0]
        idx[stem] = e
    # old tags -> file stem
    tags = {"itemize-video": "yt_fg7HpLxL80A_eternus_itemize", "counter-video": "yt_Zb82rYYumbY_counter_buying",
            "reddit-counter-thread": "reddit_1x8gsjh_counter_items"}
    for line in open(SOURCES_MD, encoding="utf-8"):
        m = re.match(r"\|\s*`([A-Za-z0-9_-]+)`\s*\|", line)
        f = re.search(r"\b((?:yt|reddit|web)_[A-Za-z0-9_-]+)\.(?:md|txt|json)", line)
        if m and f:
            tags.setdefault(m.group(1), f.group(1))
    return idx, tags


IDX, OLDTAGS = load_sources()


def tag_stem(tag):
    if tag.startswith("yt-"):
        return "yt_" + tag[3:]
    if tag.startswith("rd-"):
        return "reddit_" + tag[3:]
    return OLDTAGS.get(tag)


def is_reddit_tag(tag):
    st = tag_stem(tag)
    return tag.startswith("rd-") or tag.startswith("reddit-") or (st or "").startswith("reddit_")


def thread_of(tag):
    st = tag_stem(tag) or ""
    m = re.match(r"reddit_([0-9a-z]+)", st)
    return "rd-" + m.group(1) if m else None


def rank_stated(stem):
    e = IDX.get(stem)
    if not e or not e.get("claimed_rank"):
        return False
    r = e["claimed_rank"].strip().lower()
    return not (r.startswith("not stated") or r.startswith("none") or r.startswith("mentioned in thread")
                or r.startswith("unknown"))


def published(stem):
    e = IDX.get(stem)
    return (e or {}).get("published") or ""


def split_top(s, seps=",;"):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        if ch in seps and depth == 0:
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def tags_in(item):
    tags = []
    for br in re.findall(r"\[([^\]]+)\]", item):
        for tok in br.split(","):
            tok = tok.strip().split(" ")[0].split(":")[0] if not tok.strip().startswith("c:") else ""
            if re.match(r"^(yt-|rd-)[A-Za-z0-9_-]+$", tok) or tok in OLDTAGS:
                tags.append(tok)
    return tags


def reddit_n(name, item):
    """How many Reddit commenters an item names (0 if it is not a Reddit item).

    "Reddit user" = 1. A plural ("Reddit users", "commenters") counts its comment ids, less any pair marked
    "(one author)", plus the OP if named; with no ids it counts 2."""
    n = 0
    cids = len(set(re.findall(r"c:([0-9a-z]+)", item)))
    for m in re.finditer(r"(\d+|two|three|four|five)?\s*(Reddit users?|commenters?)", name, re.I):
        word = (m.group(1) or "").lower()
        k = {"two": 2, "three": 3, "four": 4, "five": 5}.get(word, int(word) if word.isdigit() else 0)
        if k:
            n += k
        elif m.group(2).lower().endswith("s"):
            n += (cids - item.count("(one author)") + (1 if re.search(r"\bOP\b", item) else 0)) if cids else 2
        else:
            n += 1
    return n


def split_and(items):
    """'A [tag] and B [tag]' -> two items."""
    out = []
    for it in items:
        parts = re.split(r"(?<=[\])])\s+and\s+(?=[A-Za-z])", it)
        out += parts
    return out


def parse_block(body, rift):
    """body = the author list (after the head colon). Returns dict."""
    # the list ends at the first top-level sentence end; anything after it is a note, not authors
    depth = 0
    for k, ch in enumerate(body):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        elif ch == "." and depth == 0 and body[k + 1:k + 2] == " ":
            body = body[:k]
            break
    segs = split_top(body, ";")
    keep, stale_mode = [], False
    for s in segs:
        if re.match(r"^\d+ post-patch\.?", s):
            break  # anything after the post-patch figure is a note, not authors
        if re.match(r"^stale\b", s):
            stale_mode = True
        if stale_mode:
            continue
        keep.append(s)
    items = split_and([i for s in keep for i in split_top(s, ",")])
    named, reddit, threads, unknown = {}, [], {}, []
    cutoff = RIFT_CHANGE if rift else PATCH
    last_thread = None
    pending = 0
    for it in items:
        it = re.sub(r"^(and|also)\s+", "", it.strip()).rstrip(" .")
        if not it or re.search(r"\bstale\.?$", it):
            continue
        name = re.sub(r"\[[^\]]*\]", "", it)
        name_np = name
        while re.search(r"\([^()]*\)", name_np):
            name_np = re.sub(r"\([^()]*\)", "", name_np)
        name_np = name_np.strip()
        tags = tags_in(it)
        for bare in re.findall(r"\b(rd-[0-9a-z]{7})\b", name_np):
            tags.append(bare)
        rn = reddit_n(name_np, it)
        if rn == 0 and re.match(r"^c:[0-9a-z]+$", name_np):
            rn = 1
        if rn == 0 and tags and all(is_reddit_tag(t) for t in tags) and not name_np:
            rn = max(1, len(set(re.findall(r"c:([0-9a-z]+)", it))))
        if rn == 0 and re.search(r"\bvia Reddit user\b", name):
            rn = 1
        if rn:
            th = next((thread_of(t) for t in tags if thread_of(t)), None)
            if th is None and re.match(r"^c:", name_np) and last_thread:
                th = last_thread
            if th is None and re.search(r"\[c:", it) and last_thread:
                th = last_thread
            if th is None:
                pending += rn
                continue
            for _ in range(rn + pending):
                reddit.append(th)
            pending = 0
            last_thread = th
            threads[th] = threads.get(th, 0) + rn
            continue
        if not name_np:
            unknown.append(it)
            continue
        names = [name_np]
        if " and " in name_np and len(tags) >= 2:  # "AVG and dew [tag1, tag2]"
            names = [n.strip() for n in name_np.split(" and ")]
        for k, nm in enumerate(names):
            key = re.sub(r"\s+(himself|herself)$", "", nm).strip().lower()
            mytags = [tags[k]] if len(names) > 1 and k < len(tags) else tags
            stems = [tag_stem(t) for t in mytags if tag_stem(t)]
            d = named.setdefault(key, {"name": nm, "post": False, "rank": False, "tags": []})
            d["tags"] += mytags
            if any(published(s) >= cutoff for s in stems):
                d["post"] = True
            if any(rank_stated(s) for s in stems):
                d["rank"] = True
    if pending:
        th = last_thread or "rd-?"
        for _ in range(pending):
            reddit.append(th)
        threads[th] = threads.get(th, 0) + pending
    return {"named": named, "reddit": len(reddit), "threads": threads, "unknown": unknown, "cutoff": cutoff}


def grade(n):
    return "widely repeated" if n >= 4 else "some" if n >= 2 else "single source" if n == 1 else "Reddit only"


def new_head(r, stale):
    n = len(r["named"])
    post = sum(1 for d in r["named"].values() if d["post"])
    rank = sum(1 for d in r["named"].values() if d["rank"])
    parts = []
    if n:
        parts.append(f"{n} named creator{'s' if n != 1 else ''} ({post} after {r['cutoff']}, {rank} state a rank)")
    else:
        parts.append("no named creator")
    if r["reddit"]:
        t = len(r["threads"])
        mx = max(r["threads"].values())
        extra = f", up to {mx} from one" if t > 1 and mx > 1 else ""
        parts.append(f"{r['reddit']} Reddit commenter{'s' if r['reddit'] != 1 else ''} "
                     f"({t} thread{'s' if t != 1 else ''}{extra})")
    s = f"{grade(n)}: " + " + ".join(parts)
    if stale:
        s += f" (+{stale} stale since 2026-11-30)"
    return s


HEAD2 = re.compile(r"^- \*\*Who says it\*\*: (widely repeated|some|single source|Reddit only): "
                   r"(?:no named creator|(\d+) named creators? \([^)]*\))"
                   r"(?: \+ (\d+) Reddit commenters? \([^)]*\))?(?: \(\+\d+ stale since 2026-11-30\))?:\s*")
HEAD = re.compile(r"^- \*\*Who says it\*\*: (\d+) authors? \(([^)]*)\)((?:\s*\([^)]*\))?):\s*")


def blocks(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    i = 0
    heading = ""
    while i < len(lines):
        if lines[i].startswith("### "):
            heading = lines[i]
        if lines[i].startswith("- **Who says it**"):
            j = i + 1
            while j < len(lines) and lines[j].startswith("  ") and not lines[j].lstrip().startswith("- **"):
                j += 1
            yield i, j, heading, lines
            i = j
        else:
            i += 1


def wrap(text, first_prefix="- ", indent="  ", width=115):
    words, out, cur = text.split(" "), [], first_prefix
    for w in words:
        if len(cur) + len(w) + 1 > width and cur.strip():
            out.append(cur.rstrip()); cur = indent + w
        else:
            cur = cur + (" " if cur not in (first_prefix, indent) else "") + w
    out.append(cur.rstrip())
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "report"
    rows = []
    for path in sorted(glob.glob(os.path.join(PAGES, "*.md"))):
        page = os.path.basename(path)
        lines = open(path, encoding="utf-8").read().split("\n")
        out = list(lines)
        edits = []
        for i, j, heading, _ in blocks(path):
            blk = " ".join([lines[i]] + [l.strip() for l in lines[i + 1:j]])
            m = HEAD.match(blk)
            m2 = HEAD2.match(blk)
            if m:
                old_n, old_grade = int(m.group(1)), m.group(2)
                stale = re.search(r"\+(\d+) stale", (m.group(3) or "") + old_grade)
            elif m2:  # already in the new form (re-run): recount from the list
                m = m2
                old_grade = m2.group(1)
                stale = re.search(r"\+(\d+) stale", m2.group(0))
                old_n = int(m2.group(2) or 0) + int(m2.group(3) or 0)
            else:
                continue
            stale = int(stale.group(1)) if stale else 0
            body = blk[m.end():]
            rift = bool(re.search(r"\brift\b", heading, re.I))
            r = parse_block(body, rift)
            head = new_head(r, stale)
            # keep the author list as written (including the stale part); drop the old "; N post-patch" tail
            body_out = re.sub(r";\s*\d+ post-patch(\.?)", r"\1", body.strip(), count=1)
            if not body_out.endswith((".", ".)")):
                body_out += "."
            text = f"**Who says it**: {head}: {body_out}"
            edits.append((i, j, wrap(text)))
            old_g = re.split(r"[,;]", old_grade)[0].strip()
            rows.append({"page": page, "line": i + 1, "heading": heading[4:], "old_n": old_n, "old_grade": old_g,
                         "named": len(r["named"]), "named_post": sum(d["post"] for d in r["named"].values()),
                         "named_rank": sum(d["rank"] for d in r["named"].values()), "reddit": r["reddit"],
                         "threads": len(r["threads"]), "new_grade": grade(len(r["named"])),
                         "cutoff": r["cutoff"], "unknown": r["unknown"],
                         "named_list": [d["name"] for d in r["named"].values()]})
        for i, j, new in reversed(edits):
            out[i:j] = new
        if mode == "write":
            open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    if mode == "json":
        json.dump(rows, open(sys.argv[2], "w", encoding="utf-8"), indent=1)
    # summary
    sys.stdout.reconfigure(encoding="utf-8")
    from collections import Counter
    mv = Counter((r["old_grade"], r["new_grade"]) for r in rows)
    print(len(rows), "principles")
    for (a, b), n in sorted(mv.items(), key=lambda x: -x[1]):
        print(f"  {a:16s} -> {b:16s} {n}")
    for r in rows:
        if r["unknown"]:
            print("UNPARSED", r["page"], r["line"], r["unknown"])
    if mode == "report":
        for r in rows:
            if r["old_n"] != r["named"] + r["reddit"]:
                print(f"SUM {r['page']}:{r['line']} old {r['old_n']} vs named {r['named']} + reddit {r['reddit']}"
                      f" | {', '.join(r['named_list'])}")
    pages = Counter()
    for r in rows:
        pages[(r["page"], r["new_grade"])] += 1
    for p in sorted({r["page"] for r in rows}):
        print(p, {g: pages[(p, g)] for g in ("widely repeated", "some", "single source", "Reddit only")})


if __name__ == "__main__":
    main()
