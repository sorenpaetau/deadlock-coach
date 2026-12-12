"""Fetch YouTube transcripts into data/sources/yt_<id>.md.

Usage: python data_tools/fetch_transcripts.py [--meta meta.json] VIDEO_ID [VIDEO_ID ...]

meta.json (optional): {"<id>": {"publish_date": "...", "claimed_rank": "...", "type": "...", "topic": "..."}}
Title and channel come from YouTube's public oEmbed endpoint. Waits 3 s between videos.
Stops at the first YouTube refusal / rate limit. Needs: pip install youtube-transcript-api
"""
import json, sys, time, datetime, urllib.request, urllib.parse
from pathlib import Path
from youtube_transcript_api import YouTubeTranscriptApi

OUT = Path(__file__).resolve().parent.parent / "data" / "sources"


def oembed(vid):
    u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(f"https://www.youtube.com/watch?v={vid}")
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "deadlock-ontology-hobby/0.1"}), timeout=20) as r:
        return json.load(r)


def main(argv):
    meta = {}
    if argv and argv[0] == "--meta":
        meta = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        argv = argv[2:]
    OUT.mkdir(parents=True, exist_ok=True)
    api = YouTubeTranscriptApi()
    for i, vid in enumerate(argv):
        if i:
            time.sleep(3)
        m = meta.get(vid, {})
        try:
            title, chan = "unknown", "unknown"
            try:
                o = oembed(vid)
                title, chan = o.get("title", title), o.get("author_name", chan)
            except Exception as e:
                print(vid, "oembed failed:", e)
            fetched = api.fetch(vid, languages=["en"])
            text = " ".join(s.text.replace("\n", " ") for s in fetched)
            auto = getattr(fetched, "is_generated", True)
        except Exception as e:
            name = type(e).__name__
            print(vid, "FAILED", name, str(e)[:200])
            if name in ("RequestBlocked", "IpBlocked", "TooManyRequests"):
                print("YouTube is refusing; stopping.")
                return 2
            continue
        words = len(text.split())
        hdr = [
            "---",
            f"title: {m.get('title', title)}",
            f"author_channel: {chan}",
            f"url: https://www.youtube.com/watch?v={vid}",
            f"publish_date: {m.get('publish_date', 'unknown')}",
            f"claimed_rank: {m.get('claimed_rank', 'not stated')}",
            f"type: {m.get('type', 'video transcript')}",
            f"topic: {m.get('topic', '')}",
            f"date_fetched: {datetime.date.today().isoformat()}",
            f"word_count: {words}",
            f"caption_note: {'auto-captioned (ASR); names may be misspelled' if auto else 'manual captions'}",
            "---", "", ""]
        (OUT / f"yt_{vid}.md").write_text("\n".join(hdr) + text + "\n", encoding="utf-8")
        print(vid, "OK", words, "words |", title, "|", chan)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
