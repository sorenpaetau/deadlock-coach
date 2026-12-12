"""Fetch written guide pages and save them as plain text (stdlib only).

Usage:
  python fetch_pages.py robots <site-origin>            # print robots.txt
  python fetch_pages.py sitemap <url>                   # print URLs found in a sitemap (or index)
  python fetch_pages.py fetch <out_dir> <site_slug> <url> [<url> ...]
      -> fetches each url (robots-checked, >=3 s between requests per host),
         writes <out_dir>/web_<site_slug>_<slug>.md with a header block
         and the extracted text. Stops using a host on 403/429/challenge.
"""
import sys, re, time, json, datetime, urllib.request, urllib.error, urllib.robotparser
from urllib.parse import urlparse
from html.parser import HTMLParser

UA = "deadlock-ontology-hobby/0.1"
import os
MIN_GAP = float(os.environ.get("FETCH_GAP", "3"))  # seconds between requests to one host (never below 3)
MIN_GAP = max(MIN_GAP, 3.0)
_last = {}
_rp = {}
_blocked = set()


def http_get(url):
    host = urlparse(url).netloc
    wait = MIN_GAP - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read()
            code = r.status
            hdr = dict(r.headers)
    except urllib.error.HTTPError as e:
        body, code, hdr = e.read(), e.code, dict(e.headers)
    except Exception as e:
        _last[host] = time.time()
        return 0, {}, str(e).encode()
    _last[host] = time.time()
    return code, hdr, body


def allowed(url):
    p = urlparse(url)
    origin = f"{p.scheme}://{p.netloc}"
    if origin not in _rp:
        rp = urllib.robotparser.RobotFileParser()
        code, _, body = http_get(origin + "/robots.txt")
        if code == 200:
            rp.parse(body.decode("utf-8", "replace").splitlines())
        else:
            rp.parse([])
        _rp[origin] = rp
    return _rp[origin].can_fetch(UA, url)


class Extract(HTMLParser):
    SKIP = {"script", "style", "nav", "footer", "noscript", "svg", "form", "iframe", "header", "aside"}
    BLOCK = {"p", "div", "section", "article", "br", "tr", "table", "ul", "ol", "blockquote"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = 0
        self.title = ""
        self.in_title = False
        self.meta = {}
        self.pending = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            k = a.get("property") or a.get("name")
            if k and a.get("content"):
                self.meta.setdefault(k, a["content"])
        if tag == "title":
            self.in_title = True
        if tag in self.SKIP:
            self.skip += 1
            return
        if self.skip:
            return
        if re.fullmatch(r"h[1-6]", tag):
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if re.fullmatch(r"h[1-6]", tag) or tag in ("p", "li", "div", "tr"):
            self.out.append("\n")

    def handle_data(self, d):
        if self.in_title:
            self.title += d
        if self.skip:
            return
        self.out.append(d)

    def text(self):
        t = "".join(self.out)
        t = re.sub(r"[ \t\r\f\v ]+", " ", t)
        t = re.sub(r" *\n *", "\n", t)
        t = re.sub(r"\n{3,}", "\n\n", t)
        return t.strip()


def slugify(url):
    p = urlparse(url)
    s = (p.path.strip("/") or "index").replace("/", "-")
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", s).strip("-").lower()[:80]


def looks_challenge(code, hdr, body):
    if code in (403, 429, 503):
        return True
    if hdr.get("cf-mitigated"):
        return True
    low = body[:4000].lower()
    return b"just a moment" in low or b"captcha" in low


def fetch_one(url, out_dir, site_slug):
    host = urlparse(url).netloc
    if host in _blocked:
        return "skipped: host blocked earlier"
    if not allowed(url):
        return "skipped: robots.txt disallows"
    code, hdr, body = http_get(url)
    if looks_challenge(code, hdr, body):
        _blocked.add(host)
        return f"BLOCKED http {code}; host dropped"
    if code != 200:
        return f"failed http {code}"
    html = body.decode("utf-8", "replace")
    ex = Extract()
    ex.feed(html)
    text = ex.text()
    m = ex.meta
    title = (m.get("og:title") or ex.title or "").strip()
    author = m.get("author") or m.get("article:author") or "unknown"
    date = m.get("article:modified_time") or m.get("article:published_time") or m.get("datePublished") or ""
    if not date:
        mm = re.search(r'"(?:dateModified|datePublished)"\s*:\s*"([^"]+)"', html)
        date = mm.group(1) if mm else "unknown"
    words = len(text.split())
    header = (
        f"title: {title}\nauthor: {author}\nurl: {url}\ndate: {date}\n"
        f"patch named: (see body; fill in)\nrank claimed: (see body)\ntype: written guide\n"
        f"hero/topic: (fill in)\nfetched: {datetime.date.today().isoformat()}\nwords: {words}\n"
    )
    import os
    path = os.path.join(out_dir, f"web_{site_slug}_{slugify(url)}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("---\n" + header + "---\n\n" + text + "\n")
    return f"ok {words} words -> {path} | title={title!r} date={date}"


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "robots":
        code, _, body = http_get(sys.argv[2].rstrip("/") + "/robots.txt")
        print(code)
        print(body.decode("utf-8", "replace"))
    elif cmd == "sitemap":
        code, hdr, body = http_get(sys.argv[2])
        print(code)
        for u in re.findall(r"<loc>([^<]+)</loc>", body.decode("utf-8", "replace")):
            print(u)
    elif cmd == "fetch":
        out_dir, slug = sys.argv[2], sys.argv[3]
        for u in sys.argv[4:]:
            print(u, "=>", fetch_one(u, out_dir, slug), flush=True)

