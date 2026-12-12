"""Turn a saved Firecrawl alexandria_library_read result (transcript + video call pairs) into
data/sources/yt_<id>.md files. Usage: save_firecrawl_yt.py <result.json> <manifest.jsonl>
Pairs are (fiber-ai youtube/transcript, scrapecreators youtube/video) in call order; the video id
comes from the video call. Transcript text is joined unedited, one segment per space."""
import json, re, sys, datetime, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "sources")
RANK = re.compile(r"(eternus(?: ?\d)?|ascendant|rank ?#?\s?1\b|rank one|top ?\d+%?(?: na| eu| of europe)?|#1 [A-Za-z]+|radiant)", re.I)
TOPICS = [("counter", "counter-buying"), ("item", "itemization"), ("build", "itemization / builds"),
          ("macro", "macro"), ("lane", "laning"), ("farm", "farming"), ("rotation", "macro: rotations"),
          ("coach", "coaching session"), ("comeback", "macro: playing from behind"), ("meta", "meta / patch reasoning"),
          ("climb", "how to climb"), ("eternus", "how to think (Eternus)")]


def topic_of(title):
    t = title.lower()
    for k, v in TOPICS:
        if k in t:
            return v
    return "strategy / hero guide (see title)"


def main(res, manifest):
    d = json.load(open(res, encoding="utf-8"))
    calls = d["data"]["alexandria"]
    print("credits", d["data"].get("creditsCost"))
    today = "2026-12-12"
    pend = None
    for c in calls:
        cap = c.get("capability")
        dd = c.get("data")
        if cap == "youtube/transcript":
            pend = dd.get("output", {}).get("segments") if isinstance(dd, dict) and "output" in dd else None
            continue
        if cap != "youtube/video":
            continue
        vid = dd.get("id")
        if not pend:
            print("NO TRANSCRIPT", vid)
            with open(manifest, "a", encoding="utf-8") as m:
                m.write(json.dumps({"id": vid, "kind": "yt", "status": "no transcript"}) + "\n")
            pend = None
            continue
        text = " ".join(s["text"].replace("\n", " ") for s in pend)
        wc = len(text.split())
        title = dd.get("title", "")
        ch = (dd.get("channel") or {}).get("title") or (dd.get("ownerByline") or {}).get("name") or "?"
        pub = (dd.get("publishDate") or "")[:10] or "unknown"
        desc = dd.get("description") or ""
        m_ = RANK.search(title) or RANK.search(desc[:600])
        rank = f"{m_.group(0)} (from {'title' if RANK.search(title) else 'description'})" if m_ else "not stated"
        topic = topic_of(title)
        dur = dd.get("durationFormatted", "")
        hdr = f"""---
title: {title}
author_channel: {ch}
url: https://www.youtube.com/watch?v={vid}
publish_date: {pub}
claimed_rank: {rank}
type: video transcript
topic: {topic}
date_fetched: {today}
word_count: {wc}
caption_note: auto-captioned (ASR) unless the channel supplied captions; names may be misspelled
duration: {dur}
views_at_fetch: {dd.get('viewCountInt')}
---

"""
        with open(os.path.join(OUT, f"yt_{vid}.md"), "w", encoding="utf-8") as f:
            f.write(hdr + text + "\n")
        with open(manifest, "a", encoding="utf-8") as m:
            m.write(json.dumps({"id": vid, "kind": "yt", "title": title, "author": ch, "date": pub, "rank": rank,
                                "topic": topic, "words": wc, "dur": dur}, ensure_ascii=False) + "\n")
        print("ok", vid, ch, pub, wc, title[:60].encode("ascii", "replace").decode())
        pend = None


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
