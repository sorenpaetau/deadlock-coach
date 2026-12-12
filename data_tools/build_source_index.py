"""Build a deterministic index of the raw opinion-layer sources.

Usage:
    python data_tools/build_source_index.py [--sources data/sources] [--out playbook]
        [--heroes ontology/heroes/README.md]

Reads every file under the sources folder (yt_*.md, reddit_*.md, web_*.md and any
legacy .txt/.json), parses its header block and body, and writes:
    <out>/sources_index.json  one object per source
    <out>/sources_index.md    totals, coverage tables, full list, problems list

Rules: no Reddit usernames are printed (author for a thread is its subreddit, and
usernames are stripped from claimed ranks); no source text beyond the title is
written; missing values are null / "unknown"; output depends only on the input
files (sorted everywhere, "as of" is the newest fetched date, not the clock).
Standard library only.
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

PATCH_DATE = "2026-11-26"   # last major patch; on/after = "post"
SHORT_BODY = 300            # words; below this a source goes on the problems list

# --- hero aliases -------------------------------------------------------------
# Extra spellings counted as mentions of a hero (short forms and common caption
# misspellings). The canonical name from ontology/heroes/README.md is always used.
HERO_ALIASES = {
    "Haze": ["Hayes"],
    "Mina": ["Mena"],
    "Holliday": ["Holiday"],
    "Mo & Krill": ["Mo and Krill", "Mo & Krill", "Mo&Krill", "Krill"],
    "Lady Geist": ["Geist"],
    "Grey Talon": ["Gray Talon", "Talon"],
    "The Doorman": ["Doorman"],
    "Deadman Danny": ["Danny"],
    "Nurse Harrow": ["Harrow"],
    "Rat King": ["Ratking"],
    "McGinnis": ["McGinnes", "Mcginnis", "McGuinness", "McGinnes"],
    "Viscous": ["Viscus"],
    "Vyper": ["Viper"],
    "Abrams": ["Abrahams"],
    "Sinclair": ["Sinclare"],
    "Bebop": ["Bebob", "Be-bop"],
    "Infernus": ["Infernis"],
    "Silver (Transformed)": ["Silver"],  # same hero as Silver in the files' sense
}
# Names that are also ordinary English words are matched case-sensitively
# (capitalised only); everything else is matched case-insensitively.
CASE_SENSITIVE = {
    "Seven", "Pocket", "Mirage", "Paradox", "Warden", "Victor", "Ivy", "Lash",
    "Shiv", "Billy", "Rem", "Haze", "Graves", "Violet", "Wraith", "Viper",
    "Holiday", "Talon", "Harrow", "Danny", "Doorman", "Silver", "Hayes", "Mena",
    "Baba", "Apollo", "Celeste", "Kelvin", "Solomon", "Drifter", "Dynamo",
}
HERO_MIN_MENTIONS = 3

# --- topics -------------------------------------------------------------------
# A topic is assigned when the title or the header's own topic field matches one
# of its title patterns, or the body has at least BODY_MIN_HITS keyword hits and
# at least BODY_MIN_PER_1K hits per 1000 words. Patterns are lower-case regexes.
TOPICS = [
    ("laning", [r"\blan(e|es|ing)\b", r"last[- ]hit", r"\bden(y|ies|ied)\b", r"\bguardians?\b"]),
    ("farming", [r"\bfarm(s|ing|ed)?\b", r"\bjungle\b", r"\bcamps?\b", r"souls? per minute"]),
    ("macro/objectives", [r"\bmacro\b", r"\brotat(e|es|ion|ions|ing)\b", r"\bobjectives?\b",
                          r"\bwalkers?\b", r"\bshrines?\b", r"mid[- ]?boss", r"\burn\b",
                          r"\brejuv(enator)?\b", r"\bpatron\b"]),
    ("itemization", [r"itemi[sz]", r"\bitems?\b", r"build order", r"\bbuild(s)?\b"]),
    ("counter-buying", [r"counter[- ]?buy", r"counter items?", r"anti[- ]?heal", r"healbane",
                        r"\bcounters?\b", r"dispel", r"debuff remover", r"\bcurse\b"]),
    ("team fights", [r"team ?fights?", r"\bengage\b", r"\bfights?\b"]),
    ("hero guide", [r"^hero:", r"\bhero guide\b", r"\bhow to play\b"]),
    ("patch review", [r"\bpatch(es)?\b", r"\bnerf(s|ed)?\b", r"\bbuff(s|ed)?\b", r"\bmeta\b"]),
    ("coaching/VOD review", [r"\bcoach(ing)?\b", r"\bvods?\b", r"\breview\b", r"commentary",
                             r"gameplay breakdown", r"\bbreakdown\b"]),
]
# Title/header patterns are stricter than body patterns for a few topics, so that
# e.g. the word "build" in a title does not alone make it an itemization source.
TITLE_ONLY_EXCLUDE = {"itemization": [r"\bitems?\b", r"\bbuild(s)?\b"],
                      "team fights": [r"\bfights?\b"], "counter-buying": [r"\bcurse\b"]}
BODY_MIN_HITS = 8
BODY_MIN_PER_1K = 3.0
# A title naming a hero together with one of these makes it a hero guide.
HERO_GUIDE_WORDS = r"\b(guide|how to play|build|builds|gameplay|commentary|play like|carries|dominates|teaches)\b"

KIND_BY_PREFIX = {"yt": "video", "reddit": "reddit", "web": "written"}
INDEX_FILES = {"sources.md", "sources_fetched.md", "sources_index.md", "sources_index.json"}

DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\b")
NULL_WORDS = {"", "unknown", "none", "n/a", "na", "null", "not stated", "none named"}


def iso_date(v):
    if v is None:
        return None
    m = DATE_RE.match(v.strip())
    return m.group(1) if m else None


def clean_null(v):
    if v is None:
        return None
    v = v.strip()
    return None if v.lower() in NULL_WORDS else v


def parse_front_matter(text):
    """'---' block of 'key: value' lines. Returns (fields, body, ok)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields = {}
    for i in range(1, len(lines)):
        ln = lines[i]
        if ln.strip() == "---":
            return fields, "\n".join(lines[i + 1:])
        m = re.match(r"^\s*([A-Za-z][A-Za-z0-9_ /]*?)\s*:\s?(.*)$", ln)
        if m:
            fields[m.group(1).strip().lower()] = m.group(2).strip()
    return None  # no closing ---


def parse_plain_header(text):
    """Legacy .txt: leading 'Key: value' lines up to the first blank line."""
    lines = text.splitlines()
    fields = {}
    i = 0
    for i, ln in enumerate(lines):
        if not ln.strip():
            break
        m = re.match(r"^\s*([A-Za-z][A-Za-z0-9_ /]*?)\s*:\s?(.*)$", ln)
        if not m:
            return None
        fields[m.group(1).strip().lower()] = m.group(2).strip()
    if not fields:
        return None
    return fields, "\n".join(lines[i + 1:])


def parse_json_source(text):
    try:
        data = json.loads(text)
    except ValueError:
        return None
    post = data
    if isinstance(data, dict) and isinstance(data.get("post"), dict):
        # ScrapeCreators Reddit shape: {"success", "post": {...}, "comments": [...], "more"}
        post = data["post"]
    elif isinstance(data, list) and data and isinstance(data[0], dict):
        # Reddit listing JSON: [post_listing, comments_listing]
        try:
            post = data[0]["data"]["children"][0]["data"]
        except (KeyError, IndexError, TypeError):
            post = data[0]
    if not isinstance(post, dict):
        return None
    fields = {}
    for k in ("title", "url", "subreddit", "author_channel", "publish_date", "date_fetched",
              "claimed_rank", "permalink", "created_utc"):
        if k in post and isinstance(post[k], (str, int, float)):
            fields[k] = str(post[k])
    if "permalink" in fields:
        fields["url"] = "https://www.reddit.com" + fields["permalink"]
    elif "subreddit" in fields and isinstance(post.get("id"), str):
        # post "url" may point at an attached image; build the thread link instead
        fields["url"] = f"https://www.reddit.com/r/{fields['subreddit']}/comments/{post['id']}/"
    if "publish_date" not in fields and "created_utc" in fields:
        try:
            ts = float(fields["created_utc"])
            fields["publish_date"] = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
        except ValueError:
            pass
    fields.pop("author_channel", None)  # never carry a poster's username
    body_parts = []

    def walk(o):
        if isinstance(o, dict):
            for k in ("selftext", "body", "text", "transcript"):
                if isinstance(o.get(k), str):
                    body_parts.append(o[k])
            for v in o.values():
                if isinstance(v, (dict, list)):
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(data)
    if not fields:
        return None
    return fields, "\n".join(body_parts)


def first(fields, *keys):
    for k in keys:
        if k in fields and fields[k].strip():
            return fields[k].strip()
    return None


RANK_RE = re.compile(
    r"\b(initiate|seeker|alchemist|arcanist|ritualist|emissary|archon|oracle|phantom|ascendant|eternus)"
    r"(\s+\d(?:/\d)?)?\b|\btop\s+\d+(?:\.\d+)?%?|\brank\s*#?\s*1\b", re.I)


def reddit_rank(s):
    """Reddit rank notes in the headers name commenters, so they are reduced to the
    rank words alone: 'mentioned in thread (unverified): Ascendant, Eternus 3/6'.
    Free text is never copied, which keeps usernames out of the output."""
    if s is None:
        return None
    s = re.sub(r"\bu/[A-Za-z0-9_-]+", "", s)
    found = []
    for m in RANK_RE.finditer(s):
        tok = re.sub(r"\s+", " ", m.group(0).strip())
        tok = tok[0].upper() + tok[1:].lower()
        if tok not in found:
            found.append(tok)
    if not found:
        return None
    return "mentioned in thread (unverified): " + ", ".join(found)


def hero_patterns(heroes):
    pats = {}
    for h in heroes:
        names = [h] + HERO_ALIASES.get(h, [])
        alts = []
        for n in sorted(set(names), key=lambda x: (-len(x), x)):
            esc = re.escape(n)
            core = rf"(?<![A-Za-z0-9]){esc}(?![A-Za-z0-9])"
            if n in CASE_SENSITIVE:
                alts.append(core)
            else:
                alts.append(rf"(?i:{core})")
        pats[h] = re.compile("|".join(alts))
    return pats


def load_heroes(readme):
    heroes = []
    for ln in readme.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*\[([^\]]+)\]\([^)]+\.md\)\s*\|", ln)
        if m:
            heroes.append(m.group(1))
    return heroes


def load_slugs(sources_md):
    """playbook/sources.md maps short citation slugs to source files."""
    slugs = defaultdict(set)
    if not sources_md.exists():
        return slugs
    # Two layouts: table rows "| `slug` | ... | file.md | ..." and sections
    # "### `slug`" followed by "- File: `sources/file.txt`".
    section = None
    for ln in sources_md.read_text(encoding="utf-8").splitlines():
        h = re.match(r"^#{2,4}\s*`([^`]+)`\s*$", ln)
        if h:
            section = h.group(1)
            continue
        if ln.startswith("#"):
            section = None
        m = re.match(r"^\|\s*`([^`]+)`\s*\|", ln)
        slug = m.group(1) if m else (section if re.match(r"^\s*-\s*File:", ln) else None)
        if not slug:
            continue
        for f in re.findall(r"((?:yt|reddit|web)_[A-Za-z0-9_.-]+?)\.(?:md|txt|json)\b", ln):
            slugs[f].add(slug)
    return slugs


def native_id(stem, kind):
    """YouTube video id (11 chars after 'yt_', may contain '_' or '-') or Reddit
    post id (up to the next '_'). Legacy names carry a suffix: yt_<id>_<label>."""
    if kind == "video" and stem.startswith("yt_") and len(stem) >= 14:
        return stem[3:14]
    if kind == "reddit" and stem.startswith("reddit_"):
        return stem[len("reddit_"):].split("_", 1)[0]
    return None


def url_from_id(kind, nid):
    """Only the YouTube link is fully determined by the id; a Reddit link also
    needs the subreddit, which the filename does not give."""
    if kind == "video" and nid:
        return f"https://www.youtube.com/watch?v={nid}"
    return None


def topics_for(title, header_topic, body, words, hero_pats):
    head = " ".join(x for x in (title, header_topic) if x).lower()
    htopic = (header_topic or "").lower()
    body_l = body.lower()
    out = []
    for name, pats in TOPICS:
        excl = set(TITLE_ONLY_EXCLUDE.get(name, []))
        hit = False
        for p in pats:
            if p in excl:
                continue
            src = htopic if p.startswith("^") else head
            if re.search(p, src):
                hit = True
                break
        if not hit and name != "hero guide":
            n = sum(len(re.findall(p, body_l)) for p in pats)
            if n >= BODY_MIN_HITS and words and n * 1000.0 / words >= BODY_MIN_PER_1K:
                hit = True
        if not hit and name == "hero guide" and title:
            if re.search(HERO_GUIDE_WORDS, title.lower()) and any(p.search(title) for p in hero_pats.values()):
                hit = True
        if hit:
            out.append(name)
    return out


def build(sources_dir, out_dir, heroes_readme):
    heroes = load_heroes(heroes_readme)
    if len(heroes) != 45:
        print(f"warning: {len(heroes)} heroes parsed from {heroes_readme}", file=sys.stderr)
    hero_pats = hero_patterns(heroes)

    playbook_files = []
    for p in sorted(out_dir.rglob("*.md")):
        if p.name in ("sources_index.md",):
            continue
        playbook_files.append((p.relative_to(out_dir).as_posix(), p.read_text(encoding="utf-8", errors="replace")))
    slugs = load_slugs(out_dir / "sources.md")

    records = []
    for p in sorted(x for x in sources_dir.rglob("*") if x.is_file()):
        if p.suffix.lower() not in (".md", ".txt", ".json"):
            continue
        rel = p.relative_to(sources_dir).as_posix()
        stem = p.stem
        prefix = stem.split("_", 1)[0].lower()
        kind = KIND_BY_PREFIX.get(prefix)
        text = p.read_text(encoding="utf-8", errors="replace")
        problems = []
        parsed = None
        if p.suffix.lower() == ".json":
            parsed = parse_json_source(text)
        else:
            parsed = parse_front_matter(text) or parse_plain_header(text)
        if parsed is None:
            # Legacy transcript with no header: the whole file is the body; only the
            # kind and (for YouTube) the link can be derived from the filename.
            problems.append("no header block (id and link from filename only)")
            fields, body = {}, text
        else:
            fields, body = parsed

        url = first(fields, "url", "link", "source")
        if url and not url.startswith("http"):
            url = None
        if url is None and parsed is None:
            url = url_from_id(kind, native_id(stem, kind))
        if kind is None:
            t = (first(fields, "type") or "").lower()
            host = urlparse(url).netloc.lower() if url else ""
            if "youtube" in host or "youtu.be" in host or "video" in t:
                kind = "video"
            elif "reddit" in host or "reddit" in t:
                kind = "reddit"
            elif url or "guide" in t:
                kind = "written"
        title = first(fields, "title")
        published = iso_date(first(fields, "publish_date", "published", "date", "upload_date"))
        fetched = iso_date(first(fields, "date_fetched", "fetched", "fetched_date"))
        rank = clean_null(first(fields, "claimed_rank", "rank claimed", "rank"))

        if kind == "reddit":
            author = None
            m = re.search(r"reddit\.com/(r/[A-Za-z0-9_]+)", url or "")
            if m:
                author = m.group(1)
            elif fields.get("subreddit"):
                author = "r/" + fields["subreddit"].removeprefix("r/")
            rank = reddit_rank(rank)
        elif kind == "written":
            author = urlparse(url).netloc.lower().removeprefix("www.") if url else clean_null(first(fields, "author"))
        else:
            author = clean_null(first(fields, "author_channel", "channel", "author"))

        if published is None:
            era = "unknown"
        elif published >= PATCH_DATE:
            era = "post"
        else:
            era = "pre"

        words = len(body.split())
        hero_hits = {}
        for h, pat in hero_pats.items():
            n = len(pat.findall(body))
            if n >= HERO_MIN_MENTIONS:
                hero_hits[h] = n
        header_topic = first(fields, "topic", "hero/topic")
        if header_topic and "(see title)" in header_topic:
            header_topic = None  # placeholder written by a fetch job, not a real topic
        topics = topics_for(title, header_topic, body, words, hero_pats)

        # citations: file stem, native id (video / thread id), slugs from sources.md
        keys = {stem} | slugs.get(stem, set())
        nid = native_id(stem, kind)
        if nid and len(nid) >= 6:
            keys.add(nid)
        cited_in = []
        for relp, txt in playbook_files:
            for k in keys:
                if re.search(rf"(?<![A-Za-z0-9_-]){re.escape(k)}(?![A-Za-z0-9_-])", txt):
                    cited_in.append(relp)
                    break

        if published is None:
            problems.append("no publish date")
        if url is None:
            problems.append("no URL")
        if title is None:
            problems.append("no title")
        if words < SHORT_BODY:
            problems.append(f"short body ({words} words)")

        records.append({
            "id": stem,
            "file": rel,
            "kind": kind,
            "title": title,
            "author": author,
            "url": url,
            "published": published,
            "fetched": fetched,
            "claimed_rank": rank,
            "patch_era": era,
            "words": words,
            "heroes": sorted(hero_hits),
            "topics": topics,
            "cited_in": sorted(cited_in),
            "problems": problems,
        })
    records.sort(key=lambda r: r["id"])
    return records, heroes


def md_escape(s):
    return (s or "").replace("|", "\\|").replace("\n", " ")


def is_page(relp):
    return relp.split("/")[-1] not in INDEX_FILES


def render_md(records, heroes):
    L = []
    fetched = [r["fetched"] for r in records if r["fetched"]]
    as_of = max(fetched) if fetched else "unknown"
    L.append("# Source index (opinion layer)")
    L.append("")
    L.append(f"Generated by `data_tools/build_source_index.py` from `data/sources/` (gitignored). "
             f"As of {as_of} (newest fetched date). Patch era: `post` = published on or after "
             f"{PATCH_DATE}, `pre` = before, `unknown` = no publish date. Claimed rank is only what "
             f"the title, description or thread says; none verified. Hero mentions count a hero "
             f"when its name (or a listed caption misspelling) appears {HERO_MIN_MENTIONS}+ times in the body. "
             f"Topics come from a keyword table in the script (title/header topic, or keyword density "
             f"in the body), so they are rough.")
    L.append("")

    # totals
    L.append("## Totals")
    L.append("")
    kinds = Counter(r["kind"] or "unknown" for r in records)
    eras = Counter(r["patch_era"] for r in records)
    authors = Counter(r["author"] for r in records if r["author"])
    L.append(f"- Sources: {len(records)}; total body words: {sum(r['words'] for r in records):,}; "
             f"distinct authors (channels, sites, subreddits): {len(authors)}")
    L.append("")
    L.append("| kind | sources | post-patch | pre-patch | unknown date | words |")
    L.append("|---|---|---|---|---|---|")
    for k in sorted(kinds):
        rs = [r for r in records if (r["kind"] or "unknown") == k]
        e = Counter(r["patch_era"] for r in rs)
        L.append(f"| {k} | {len(rs)} | {e['post']} | {e['pre']} | {e['unknown']} | {sum(r['words'] for r in rs):,} |")
    L.append(f"| **all** | {len(records)} | {eras['post']} | {eras['pre']} | {eras['unknown']} | "
             f"{sum(r['words'] for r in records):,} |")
    L.append("")
    L.append("By month published:")
    L.append("")
    L.append("| month | sources | video | reddit | written |")
    L.append("|---|---|---|---|---|")
    months = defaultdict(list)
    for r in records:
        months[r["published"][:7] if r["published"] else "unknown"].append(r)
    for m in sorted(months, key=lambda x: (x == "unknown", x)):
        c = Counter(r["kind"] for r in months[m])
        L.append(f"| {m} | {len(months[m])} | {c['video']} | {c['reddit']} | {c['written']} |")
    L.append("")

    # authors
    L.append("## Authors with more than one source")
    L.append("")
    L.append("| author | kind | sources | post-patch | newest |")
    L.append("|---|---|---|---|---|")
    multi = [(a, n) for a, n in authors.items() if n > 1]
    multi.sort(key=lambda x: (-x[1], x[0].lower(), x[0]))
    for a, n in multi:
        rs = [r for r in records if r["author"] == a]
        ks = ", ".join(sorted({r["kind"] for r in rs if r["kind"]}))
        post = sum(r["patch_era"] == "post" for r in rs)
        newest = max((r["published"] for r in rs if r["published"]), default="unknown")
        L.append(f"| {md_escape(a)} | {ks} | {n} | {post} | {newest} |")
    L.append("")

    # heroes
    L.append("## Hero coverage (thinnest first)")
    L.append("")
    L.append(f"Sources mentioning the hero {HERO_MIN_MENTIONS}+ times. Silver (Transformed) is the same "
             f"hero as Silver and shares its count.")
    L.append("")
    L.append("| hero | sources | post-patch | video | reddit | written |")
    L.append("|---|---|---|---|---|---|")
    rows = []
    for h in heroes:
        rs = [r for r in records if h in r["heroes"]]
        c = Counter(r["kind"] for r in rs)
        rows.append((len(rs), sum(r["patch_era"] == "post" for r in rs), h, c))
    rows.sort(key=lambda x: (x[0], x[1], x[2]))
    for n, post, h, c in rows:
        L.append(f"| {h} | {n} | {post} | {c['video']} | {c['reddit']} | {c['written']} |")
    L.append("")

    # topics
    L.append("## Topic coverage")
    L.append("")
    L.append("| topic | sources | post-patch |")
    L.append("|---|---|---|")
    for name, _ in TOPICS:
        rs = [r for r in records if name in r["topics"]]
        L.append(f"| {name} | {len(rs)} | {sum(r['patch_era'] == 'post' for r in rs)} |")
    L.append("")

    # full list
    L.append("## All sources (newest first)")
    L.append("")
    L.append("| published | era | kind | author | title | claimed rank | words | topics | cited by a playbook page |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    ordered = sorted(records, key=lambda r: (r["published"] is None, "" if r["published"] is None else r["published"], r["id"]))
    # newest first among dated; undated last
    dated = [r for r in ordered if r["published"]]
    dated.sort(key=lambda r: (r["published"], r["id"]), reverse=True)
    undated = sorted((r for r in records if not r["published"]), key=lambda r: r["id"])
    for r in dated + undated:
        title = md_escape(r["title"] or r["id"])
        link = f"[{title}]({r['url']})" if r["url"] else title
        pages = [c for c in r["cited_in"] if is_page(c)]
        cited = ", ".join(pages) if pages else "no"
        L.append(f"| {r['published'] or 'unknown'} | {r['patch_era']} | {r['kind'] or 'unknown'} | "
                 f"{md_escape(r['author'] or 'unknown')} | {link} | {md_escape(r['claimed_rank'] or 'not stated')} | "
                 f"{r['words']:,} | {', '.join(r['topics']) or '-'} | {cited} |")
    L.append("")

    # problems
    L.append("## Problems")
    L.append("")
    probs = [r for r in records if r["problems"]]
    if not probs:
        L.append("None.")
    else:
        L.append(f"{len(probs)} files.")
        L.append("")
        L.append("| file | problems |")
        L.append("|---|---|")
        for r in probs:
            L.append(f"| `{r['file']}` | {'; '.join(r['problems'])} |")
    L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sources", default="data/sources")
    ap.add_argument("--out", default="playbook")
    ap.add_argument("--heroes", default="ontology/heroes/README.md")
    a = ap.parse_args()
    src, out = Path(a.sources), Path(a.out)
    records, heroes = build(src, out, Path(a.heroes))
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "sources_index.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(out / "sources_index.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(render_md(records, heroes))
    probs = sum(1 for r in records if r["problems"])
    print(f"{len(records)} sources, {probs} with problems -> {out / 'sources_index.json'}, {out / 'sources_index.md'}")


if __name__ == "__main__":
    main()
