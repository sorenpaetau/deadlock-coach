"""Turn a saved Firecrawl bash-jq result (array of rendered reddit threads) into data/sources/reddit_<id>.md.
Usage: save_firecrawl_reddit.py <result.json> <manifest.jsonl>
Each element: {id,title,author,created,score,nc,selftext,body}; body is the flattened comment tree
(--- c:<id> u/<author> score N parent <id> + text), text unedited."""
import json, re, sys, os, datetime

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "sources")
RANK = re.compile(r"\b(eternus(?: ?[IVX\d]+)?|ascendant(?: ?[IVX\d]+)?|oracle|phantom|top ?\d+|rank ?#?1|radiant)\b", re.I)


def main(res, manifest):
    d = json.load(open(res, encoding="utf-8"))
    stdout = d["data"]["alexandria"][0]["data"]["stdout"]
    threads = json.loads(stdout)
    for t in threads:
        tid = t["id"]
        if not t.get("body") and not t.get("selftext"):
            print("EMPTY", tid, t.get("title"))
            with open(manifest, "a", encoding="utf-8") as m:
                m.write(json.dumps({"id": tid, "kind": "reddit", "status": "empty"}) + "\n")
            continue
        created = datetime.datetime.fromtimestamp(t["created"], datetime.timezone.utc).strftime("%Y-%m-%d") if t.get("created") else "unknown"
        full = (t.get("selftext") or "") + "\n" + t["body"]
        ranks = sorted({m.group(0).lower() for m in RANK.finditer(full)})
        rank = ("mentioned in thread (unverified): " + ", ".join(ranks[:8])) if ranks else "not stated"
        ncomm = t["body"].count("--- c:")
        text = f"POST (u/{t['author']}, id {tid}):\n{t.get('selftext') or ''}\n\n{t['body']}\n"
        wc = len(text.split())
        hdr = f"""---
title: {t['title']}
author_channel: u/{t['author']} (post); commenters listed per comment
url: https://www.reddit.com/r/DeadlockTheGame/comments/{tid}/
publish_date: {created}
claimed_rank: {rank}
type: Reddit thread
topic: strategy discussion (see title)
date_fetched: 2026-12-12
word_count: {wc}
score: {t['score']} (ups), {t['nc']} comments reported, {ncomm} comments fetched (incl. replies; no more-pages fetched)
caption_note: n/a
---

"""
        with open(os.path.join(OUT, f"reddit_{tid}.md"), "w", encoding="utf-8") as f:
            f.write(hdr + text)
        with open(manifest, "a", encoding="utf-8") as m:
            m.write(json.dumps({"id": tid, "kind": "reddit", "title": t["title"], "author": "u/" + str(t["author"]), "date": created,
                                "rank": rank, "topic": "strategy discussion (see title)", "words": wc, "dur": f"{ncomm} comments"}, ensure_ascii=False) + "\n")
        print("ok", tid, created, wc, ncomm, t["title"][:60].encode("ascii", "replace").decode())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
