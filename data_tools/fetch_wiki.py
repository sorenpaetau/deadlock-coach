"""Mirror deadlock.wiki main namespace: raw wikitext + rendered plain text + index.tsv.
Usage: python fetch_wiki.py <outdir>   (stdlib only; re-run resumes)"""
import json, os, re, sys, time, urllib.request, urllib.parse, urllib.error
from html.parser import HTMLParser

API = "https://deadlock.wiki/api.php"
UA = "deadlock-ontology-hobby/0.1"
out = sys.argv[1]
for d in ("wikitext", "text"):
    os.makedirs(os.path.join(out, d), exist_ok=True)
failures = []


def api(**params):
    params.update(format="json", formatversion="2")
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(2):
        time.sleep(0.5)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt == 0:
                time.sleep(10)
                continue
            print("HTTP", e.code, params.get("page") or params.get("titles", "")[:60], flush=True)
            return None
        except Exception as e:
            print("ERR", e, flush=True)
            return None
    return None


def safe(title):
    return re.sub(r'[/\\:*?"<>|]', "_", title)


class T(HTMLParser):
    SKIP_CLASS = ("navbox", "toc", "mw-editsection", "noprint", "printfooter", "catlinks")
    BLOCK = {"p", "div", "br", "li", "ul", "ol", "dl", "dt", "dd", "table", "tr", "h1", "h2", "h3", "h4", "h5", "h6"}
    VOID = {"br", "img", "hr", "meta", "link", "input", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.o, self.stack, self.skip = [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class", "") or ""
        sk = tag in ("script", "style") or any(c in cls.split() for c in self.SKIP_CLASS) \
            or "display:none" in (a.get("style") or "").replace(" ", "")
        if tag == "br":
            self.o.append("\n")
        if tag in self.VOID:
            return
        self.stack.append((tag, sk))
        self.skip += sk
        if self.skip:
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.o.append("\n\n" + "=" * int(tag[1]) + " ")
        elif tag in ("td", "th"):
            self.o.append(" | ")
        elif tag in self.BLOCK:
            self.o.append("\n")

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        while self.stack:
            t, sk = self.stack.pop()
            self.skip -= sk
            if t == tag:
                break
        if self.skip:
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.o.append(" " + "=" * int(tag[1]) + "\n")
        elif tag in self.BLOCK:
            self.o.append("\n")

    def handle_data(self, d):
        if not self.skip:
            self.o.append(re.sub(r"\s+", " ", d))


def html_to_text(html):
    p = T()
    p.feed(html)
    s = "".join(p.o)
    s = re.sub(r"\|\s*(\|\s*)+", "| ", s)  # empty cells
    s = re.sub(r"\n[ |]+\n", "\n", s)
    lines = [re.sub(r"[ \t]+", " ", l).strip() for l in s.split("\n")]
    lines = [re.sub(r"^\|\s*", "", l) for l in lines]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"


# 1. list pages
titles, cont = [], {}
while True:
    d = api(action="query", list="allpages", apnamespace=0, apfilterredir="nonredirects", aplimit="max", **cont)
    if not d:
        sys.exit("listing failed")
    titles += [p["title"] for p in d["query"]["allpages"]]
    if "continue" not in d:
        break
    cont = d["continue"]
print("listed", len(titles), flush=True)

# 2. wikitext + categories, batched
catfile = os.path.join(out, "categories.json")
cats = json.load(open(catfile, encoding="utf-8")) if os.path.exists(catfile) else {}
todo = [t for t in titles if not os.path.exists(os.path.join(out, "wikitext", safe(t) + ".wiki")) or t not in cats]
for i in range(0, len(todo), 50):
    batch = todo[i:i + 50]
    text, bcats, cont = {}, {t: [] for t in batch}, {}
    ok = True
    while True:
        d = api(action="query", titles="|".join(batch), prop="revisions|categories", rvprop="content",
                rvslots="main", cllimit="max", **cont)
        if not d:
            ok = False
            break
        for p in d["query"]["pages"]:
            if "revisions" in p:
                text[p["title"]] = p["revisions"][0]["slots"]["main"]["content"]
            bcats.setdefault(p["title"], []).extend(c["title"].split(":", 1)[-1] for c in p.get("categories", []))
        if "continue" not in d:
            break
        cont = d["continue"]
    if not ok:
        failures += [("wikitext", t) for t in batch]
        continue
    for t in batch:
        if t in text:
            with open(os.path.join(out, "wikitext", safe(t) + ".wiki"), "w", encoding="utf-8", newline="\n") as f:
                f.write(text[t])
        else:
            failures.append(("wikitext", t))
        cats[t] = bcats.get(t, [])
    json.dump(cats, open(catfile, "w", encoding="utf-8"))
    print("wikitext", min(i + 50, len(todo)), "/", len(todo), flush=True)

# 3. rendered text
for n, t in enumerate(titles, 1):
    fn = os.path.join(out, "text", safe(t) + ".txt")
    if os.path.exists(fn):
        continue
    d = api(action="parse", page=t, prop="text")
    if not d or "parse" not in d:
        failures.append(("text", t))
        continue
    with open(fn, "w", encoding="utf-8", newline="\n") as f:
        f.write(html_to_text(d["parse"]["text"]))
    if n % 25 == 0:
        print("text", n, "/", len(titles), flush=True)

# 4. index
with open(os.path.join(out, "index.tsv"), "w", encoding="utf-8", newline="\n") as f:
    f.write("title\twikitext_bytes\ttext_bytes\tcategories\n")
    for t in titles:
        sz = []
        for d, ext in (("wikitext", ".wiki"), ("text", ".txt")):
            p = os.path.join(out, d, safe(t) + ext)
            sz.append(os.path.getsize(p) if os.path.exists(p) else 0)
        f.write(f"{t}\t{sz[0]}\t{sz[1]}\t{';'.join(cats.get(t, []))}\n")
print("FAILURES:", failures, flush=True)
