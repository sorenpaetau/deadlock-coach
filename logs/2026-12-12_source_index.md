# 2026-12-12 source index (`data_tools/build_source_index.py`)

Job: a deterministic index of the raw opinion-layer sources in `data/sources/` (gitignored), written to
`playbook/sources_index.json` and `playbook/sources_index.md`. No network, no git. Python:
`C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe` (not on PATH).

## Rerun

```powershell
& C:\Users\Soren\AppData\Local\Programs\Python\Python313\python.exe data_tools\build_source_index.py
# defaults: --sources data/sources --out playbook --heroes ontology/heroes/README.md
```

## Header formats found

Census by a scratch script (first line of every file; every `key:` inside a leading `---` block, grouped by
filename prefix). Files kept arriving during the job (162 at start, 197 at the last run); the census was rerun
at the end and showed no new formats.

| prefix | count (last run) | header | publish date key | fetched key | rank key | author key |
|---|---|---|---|---|---|---|
| `yt_*.md` | 115 | `---` block | `publish_date` | `date_fetched` | `claimed_rank` | `author_channel` |
| `reddit_*.md` | 31 | `---` block | `publish_date` | `date_fetched` | `claimed_rank` | `author_channel` (poster username: not used) |
| `web_*.md` | 48 | `---` block | `date` | `fetched` | `rank claimed` | `author` (byline; often `unknown`) |
| `legacy/yt_*_label.txt` | 2 | none: the file is the bare transcript | - | - | - | - |
| `legacy/reddit_1x8gsjh_counter_items.json` | 1 | ScrapeCreators JSON: `{success, post, comments, more}` | `post.created_utc` | none | none | `post.subreddit` |

Other keys seen (not used): `type`, `topic` / `hero/topic`, `word_count` / `words`, `caption_note`, `duration`,
`views_at_fetch` / `views`, `score`, `patch named`. Dates are `YYYY-MM-DD` except two `publish_date: unknown (...)`
values (yt_3k2qqBts5X0, yt_OEOsUnyB0C0), which become null (the hint in brackets is not used).
62 headers have the placeholder topic `strategy discussion (see title)` / `... (see title)`.

## Decisions in the script

- id = filename stem; kind from prefix (`yt` video, `reddit` reddit, `web` written), fallback from URL host.
- author: video = channel; reddit = subreddit from the URL (`r/DeadlockTheGame`); written = site host from
  the URL (`dodge.gg`, `games.gg`, ...), because many bylines are `unknown`.
- Reddit claimed_rank: the header text names commenters (e.g. "Phantom (name)"), so it is reduced to rank words
  only: `mentioned in thread (unverified): Phantom, Oracle`, or null. First attempt stripped parentheses and
  `u/` tokens; that still leaked one bare commenter name, so it was replaced by the rank-word extractor.
  Final grep of both outputs for `u/` and the known usernames: 0 hits.
- `not stated`, `unknown`, `none` -> null.
- patch_era: `post` if published >= 2026-11-26, `pre` if earlier, `unknown` if no date.
- words: whitespace split of the body (after the closing `---`; for the JSON, post selftext + comment bodies,
  not `body_html`). Matches the header `word_count` / `words` on every spot-checked row.
- heroes: 45 names parsed from the index table in `ontology/heroes/README.md`, plus an alias table (Hayes,
  Mena, Holiday, Krill, Geist, Talon, Doorman, Danny, Harrow, ...). Names that are English words (Seven,
  Pocket, Mirage, Warden, Ivy, ...) match capitalised only; others case-insensitive. Threshold 3 mentions.
  Silver (Transformed) uses Silver's aliases, so its row equals Silver's.
- topics: keyword table at the top of the script; a topic is assigned from the title or header topic, or from
  body keyword density (>= 8 hits and >= 3 per 1000 words). Header topics containing `(see title)` are ignored
  (first run tagged a "how to reach top 5%" video as a hero guide from that placeholder).
- cited_in: playbook files that contain the stem, the native id (YouTube id = 11 chars after `yt_`; Reddit id up
  to the next `_`), or a citation slug that `playbook/sources.md` maps to the file (table rows `| \`slug\` | ... |
  file.md |` and sections `### \`slug\`` + `- File:`). The md column "cited by a playbook page" leaves out the
  index files `sources.md` and `sources_fetched.md`.
- Determinism: everything sorted; "as of" = newest fetched date. Two consecutive runs gave identical SHA-256
  for both outputs.

## Runs

1. First run: 165 sources, 6 problems; the 3 legacy files showed as "unparsed header" (the `legacy/` folder
   appeared after the initial listing). Also noticed Reddit claimed_rank leaking commenter names.
2. Added: ScrapeCreators JSON parsing (post title, subreddit, created_utc -> date, thread URL built from
   subreddit + id because `post.url` is an image link), headerless `.txt` handling (YouTube link from the id in
   the filename; title, date, channel left null), the `### slug` layout in sources.md. 181 sources, 5 problems.
3. Rank-word extractor for Reddit; `(see title)` placeholder ignored. Last run: 197 sources, 5 problems.

Hero check: Mina at the top (31 sources at run 1) looked suspicious; a per-file match dump showed real uses
("Mina", 3-21 per file), not word collisions.

## Problems list (last run, 5)

- `web_bible_guides-teamfights.md`: short body (248 words; the header also says 248).
- `yt_3k2qqBts5X0.md`, `yt_OEOsUnyB0C0.md`: no publish date (header says unknown).
- `legacy/yt_Zb82rYYumbY_counter_buying.txt`, `legacy/yt_fg7HpLxL80A_eternus_itemize.txt`: no header block;
  no title, date or channel in the file (playbook/sources.md has a title for fg7HpLxL80A from
  ontology/playbook_seed.json; not copied into the index, since the index reads only the source files).

The legacy JSON has no fetched date (null), not listed as a problem.

## Spot-check (10 rows against their file headers, by a scratch script that printed both side by side)

| id | result |
|---|---|
| yt_-15uvr9T5f0 | title, channel, date 2026-12-05 (post), rank, words 1221 match. Heroes: only Paige; checked the body: the transcript never names Mo & Krill (only the title does), so correct. |
| yt__vn3iy98W3Q | all fields match; date 2026-11-24 -> pre (two days before the patch). |
| yt_3k2qqBts5X0 | date null / era unknown as intended; cited by heroes/calico.md, heroes/victor.md. |
| reddit_1yemlsy | subreddit as author; rank reduced to "Phantom, Oracle" (no names); cited by macro.md. |
| reddit_1yiudmg | rank null ("not stated"); 520 words matches; not cited yet. |
| web_bible_guides-teamfights | site deadlockbible.com; 248 words, flagged short. |
| web_powerup_2026-10-08-... | date 2026-10-08 pre; byline replaced by site host; cited by heroes/rat-king.md. |
| web_gamesgg_...warden... | date 2026-12-01 post; hero Warden; cited by heroes/warden.md. |
| reddit_1x8gsjh_counter_items (legacy JSON) | title and date 2026-10-17 match playbook/sources.md (created_utc 1792260065); fetched null; cited by counter_buying.md via slug `reddit-counter-thread`. |
| yt_-k9wju_Q_pA | fields match; before the fix it was tagged "hero guide" from the `(see title)` placeholder; after: no hero-guide tag from the header. |

Topic tags are rough (keyword density); hero guide / team fights / itemization fire broadly.
