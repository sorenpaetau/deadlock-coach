# Log: build methods of strong players other than Poshypop (2026-12-14)

Job: find creators who teach a *way of deciding* purchases (not build lists), fetch more within a budget
(<= 20 transcripts, ~450 Firecrawl credits), write one page per author under `playbook/creators/` and a
comparison in `playbook/creators/README.md`. Poshypop is out of scope (another agent). Written as I go.

## 1. Read first
- AGENTS.md (in context), playbook/REDTEAM.md lines 1-120 (counts inflated by anonymous Reddit, verdicts lose
  their conditions, false reasons repeated, rank unknown), logs/2026-12-12_source_fetch.md (providers: scrapecreators
  youtube/search 1 credit, fiber-ai youtube/transcript 20 credits + scrapecreators youtube/video 1 credit per video;
  option `videoId`, not `url`; batches of 4 pairs = 84 credits ran, 8 pairs was refused 402).
- playbook/sources_index.md (all 234 rows) to pick candidates.
- Helper: data_tools/save_firecrawl_yt.py (pairs -> data/sources/yt_<id>.md). Not edited; called as is.

## 2. Candidates already held (from playbook/sources_index.md, by title and kind)
Method-of-itemizing candidates: Midknight fg7HpLxL80A (legacy txt, required), 3vrr5wzCAbQ, -KOAn9KF2ls,
zT3dcwlxufE (coaching); AShires Re9kWOCJXMY (e6 counterbuying), tqdUnJ0W9s4, ErBp-9ejeMQ, Fjj10RrvaJM;
HERESY YinpOpNjpLg ("optional" items), l5wKOegakd4 ("Pro Coach" patch review), Dd9EG1Zn1U8, wjXSMp2RBiY;
GuyWitaMustache KX5pU9tOuwQ (Eternus guide to counter buying); AndrewChicken C3yn9SdVHZ8 + legacy Zb82rYYumbY;
Deathy-as-coach 6QUckxgfuzw, 6d-6FmQcKvI, 3k2qqBts5X0; Cac2510 kr7A_AvsYgQ, 5b_dVRfGRY8; WhichWireDL 7LJTu0xNcIw;
Nightlyy m2AAaMPxBAA; lukas MRKAc138ry8; coaching VODs pot_dl J_4lqe2WleQ/_vn3iy98W3Q, Nik Krajnc u_Sieyq31sQ,
zt0L potvERMntjI; Rgpenguin Cw9C_NjaWPE. Skipped: Poshypop (other agent), pure build lists (dodge.gg, games.gg),
hero guides that only list items, Paz/DuckFilms/Xhitoman per-hero counter catalogues (lookups, not methods; may
feed the "typical answers" list only).

## 3. Searches (Firecrawl, scrapecreators youtube/search, type=videos, 1 credit each)
- Batch 1 (8 credits, this_month unless noted): "Deadlock how to itemize"; "Deadlock itemization guide
  intermediate Midknight" (this_year); "Deadlock stop following builds adapt your build"; "Deadlock how to build
  items explained eternus"; "Deadlock counter building explained"; "Deadlock coaching itemization mistakes";
  "Deadlock build path when to buy what item"; "Deadlock items guide new patch what to buy". Result kept in a
  remote workspace; read with the free firecrawl bash capability (jq, unique by id, length >= 5 min): ~100 rows.
- Batch 2 (6 credits): "Deadlock what to buy when behind items"; "Deathy Deadlock coaching"; "Deadlock how I
  itemize rank 1"; "Deadlock itemization VOD review build choices"; "Deadlock pro coach explains item build";
  "Deadlock power spikes item timings guide". Same jq read. Lots of non-Deadlock noise (drama channels).
- Batch 3 (3 credits): "Midknight Eternus Deadlock Guide" (this_year); "Deadlock gun or spirit build how to
  decide"; "Deadlock item efficiency souls value explained". Returned inline (expensive in context; the third
  query was almost all non-Deadlock noise).
- Search note: the search's publishedTime is derived from relative text ("4 weeks ago"); real dates come from the
  video call and are in the file headers. Midknight's intermediate itemization part was not found as a separate
  video; -KOAn9KF2ls refers to "the first two parts", which we take to be fg7HpLxL80A and 3vrr5wzCAbQ.
- Searches total: 17 credits.

## 4. Fetches (fiber-ai youtube/transcript `videoId` 20 credits + scrapecreators youtube/video 1 credit)
Three batches of 4 pairs (84 credits each, 252 total), all OK, no 402. Each result was too large to return inline
and was saved by the tool to a local file; data_tools/save_firecrawl_yt.py wrote data/sources/yt_<id>.md; the
script stamps date_fetched 2026-12-12, corrected to 2026-12-14 with sed on the 12 new files only.
Gotcha: the scratchpad manifest.jsonl was shared with earlier runs (it already held ~100 rows incl. another
agent's Poshypop rows); the TSV was built from my 12 ids only.
1. Rk6RZUyQg0Q AShires, O0uli9kFJX0 Deathy, qUVEGfPhLIo Midknight, QnE26TTOfnM AndrewChicken.
2. tBb8SgbtNo8 AndrewChicken, K9noNs5lKwo Cac2510, a_HQWMu8GAY Cac2510, QLyEc_7hc0M The Gwen Gaming Experience.
3. g4aTwMoAJNQ beyondwilly, 4zP_MAIeo6A baxle, S7XFKJCTQic Midknight, 7aH1OFo2xxY Midknight.
Plus 2 video-metadata calls (2 credits) for the two legacy files: fg7HpLxL80A = Midknight, published 2026-11-15
(pre-patch); its description: top 500 player before being recruited to coach NA T2 and a top-3 SA pro team, now
coaching matchmaking players. Zb82rYYumbY = AndrewChicken "Counter Buying in Deadlock Made EASY!", 2026-11-08.
Running total: 17 + 252 + 2 = 271 credits; 12 new transcripts (51,952 words). List:
data/sources/new_2026-12-14_methods.tsv.


## 5. Reading and writing (six subagents, run in parallel)
Shared brief: scratchpad creator_brief.md (rules, page shape, checks, what to return). Each subagent read its
transcripts in full in word slices and checked numbers against out/items.md, ontology/heroes/*.md and
ontology/mechanics/*.md (mostly by grep; one agent found `run_tool('lookup', ...)` returns a non-string object and
its slicing failed, so files were read directly). No web access, no Poshypop material, no match-player names.
- Midknight -> playbook/creators/midknight.md (fg7HpLxL80A legacy, 3vrr5wzCAbQ, -KOAn9KF2ls, qUVEGfPhLIo,
  S7XFKJCTQic, 7aH1OFo2xxY, zT3dcwlxufE). S7XF/7aH1/zT3d had only a few buying remarks.
- AShires -> ashires.md (Rk6RZUyQg0Q core; Re9kWOCJXMY, tqdUnJ0W9s4, ErBp-9ejeMQ, Fjj10RrvaJM, sbHLsjvtn-A for
  buying passages only).
- Deathy -> deathy.md (O0uli9kFJX0; coaching 6QUckxgfuzw, 6d-6FmQcKvI; 3k2qqBts5X0). No formal procedure; order
  partly inferred from coaching.
- HERESY -> heresy.md (YinpOpNjpLg core; l5wKOegakd4, Dd9EG1Zn1U8, wjXSMp2RBiY). GuyWitaMustache ->
  guywitamustache.md (KX5pU9tOuwQ).
- AndrewChicken -> andrewchicken.md (Zb82rYYumbY legacy, C3yn9SdVHZ8, QnE26TTOfnM, tBb8SgbtNo8). Cac2510 ->
  cac2510.md (a_HQWMu8GAY, K9noNs5lKwo; kr7A_AvsYgQ is a 65-min stream with ~5 usable remarks; 5b_dVRfGRY8).
- Triage of 11 transcripts -> pages for Nightlyy (m2AAaMPxBAA), pot_dl (J_4lqe2WleQ, _vn3iy98W3Q), WhichWireDL
  (7LJTu0xNcIw). No page: Gwen (QLyEc_7hc0M, partly a method: power-spike tracking), beyondwilly (g4aTwMoAJNQ,
  five counter-buy rules, overlaps Nightlyy), lukas (MRKAc138ry8, no method), Rgpenguin (Cw9C_NjaWPE, Bebop only),
  baxle (4zP_MAIeo6A, tier list/patch notes, no purchase method; fetched transcript was not useful), Nik Krajnc
  (u_Sieyq31sQ, lane/macro), zt0L (potvERMntjI, barely).
- Gotcha: subagents shared the scratchpad and one overwrote another's helper script (pos.py); the affected agent
  re-ran with a uniquely named script and re-checked its reads.
- Fetched but low value: baxle 4zP_MAIeo6A (no purchase method), Midknight 7aH1OFo2xxY and S7XFKJCTQic (few buying
  remarks). Worth fetching: AShires Rk6RZUyQg0Q, Deathy O0uli9kFJX0, AndrewChicken pair, Cac2510 pair, Midknight
  qUVEGfPhLIo.

## 6. Comparison
playbook/creators/README.md: author table (level as established), each author's order, 15 aligned questions with
named-author counts and the facts each runs on, disagreements with both sides' reasons, contradicted facts, a
separate typical-answers lookup, gaps. Poshypop rows are placeholders.

## Totals
Credits: 17 searches + 252 transcripts/metadata (12 videos) + 2 metadata = 271 (budget ~450). 12 new transcripts
(budget 20). No 402 refusals, no terms prompts. Files created: 11 pages under playbook/creators/ (10 authors +
README), data/sources/yt_<id>.md x12, data/sources/new_2026-12-14_methods.tsv, this log. Nothing committed; no
existing page, code or index edited.
