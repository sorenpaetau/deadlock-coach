"""Behaviour layer: what players in Eternus-level lobbies did, from deadlock-api analytics + its SQL endpoint.

Writes stats/heroes/<slug>.md, stats/baselines.md, stats/README.md. Evidence to weigh, never instruction.
Kept apart from ontology/ (game facts) and playbook/ (opinion) so the coach can run with or without it.

Also writes stats/matchups.json: every hero-vs-enemy pair (whole match, and same lane), as counts, for the coach's
off-by-default `measured.matchups` section (coach/sections.py).

Usage: python data_tools/build_stats.py [--log logs/2026-12-12_behaviour_stats.md]
       python data_tools/build_stats.py --matchups-only     (only stats/matchups.json; cached responses only)
Stdlib only. Every response is cached in data/api_cache/ (sha1 of URL); re-runs reuse the cache, so to refresh,
delete the cache or move the window. Window and rank filter are the constants below.
"""
import datetime as dt
import hashlib, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from collections import defaultdict

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from game import catalog  # noqa: E402
from game import text as T  # noqa: E402
CACHE = os.path.join(ROOT, "data", "api_cache")
STATS = os.path.join(ROOT, "stats")
API = "https://api.deadlock-api.com"
UA = "deadlock-ontology-hobby/0.1"

# ---- window and rank filter -------------------------------------------------------------------------
PATCH_DATE = "2026-11-30"          # last balance patch in data/deadlock-data/data/changelogs/raw/
BUILD = "6913"                     # data/deadlock-data/data/version.txt
T0 = int(dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc).timestamp())   # first full day after the patch
T1 = int(dt.datetime(2026, 12, 12, tzinfo=dt.timezone.utc).timestamp())  # fixed end so cached URLs stay valid
WINDOW = "2026-12-01 to 2026-12-11 (UTC, start of match), i.e. since the 2026-11-30 patch"
ETERNUS, ASC = 111, 101
THIN = 100                         # under this many matches a number is marked (thin)
WIDEN_HERO_BELOW = 300             # hero with fewer Eternus matches: its item/ability sections use >=101

_last = [0.0, 0.0]                 # last request time: [any, sql]
CALLS = []                         # (url, status, rows, cached)


def api(path, **params):
    params = {k: v for k, v in params.items() if v is not None}
    url = API + path + ("?" + urllib.parse.urlencode(sorted(params.items())) if params else "")
    os.makedirs(CACHE, exist_ok=True)
    fn = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest()[:16] + ".json")
    idx_fn = os.path.join(CACHE, "index.json")
    if os.path.exists(fn):
        data = json.load(open(fn, encoding="utf-8"))
        CALLS.append((url, "cache", _rows(data), True))
        return data
    is_sql = path == "/v1/sql"
    wait = max(1.1 - (time.time() - _last[0]), (35 - (time.time() - _last[1])) if is_sql else 0)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            raw, status = r.read(), r.status
    except urllib.error.HTTPError as e:
        _last[0] = time.time()
        if is_sql:
            _last[1] = time.time()
        body = e.read()[:300].decode("utf-8", "replace")
        CALLS.append((url, f"HTTP {e.code}: {body}", 0, False))
        print(f"  !! {e.code} {url}\n     {body}", file=sys.stderr)
        return None
    _last[0] = time.time()
    if is_sql:
        _last[1] = time.time()
    data = json.loads(raw)
    json.dump(data, open(fn, "w", encoding="utf-8"))
    idx = json.load(open(idx_fn, encoding="utf-8")) if os.path.exists(idx_fn) else {}
    idx[url] = os.path.basename(fn)
    json.dump(idx, open(idx_fn, "w", encoding="utf-8"), indent=1)
    CALLS.append((url, status, _rows(data), False))
    print(f"  {status} {_rows(data)} rows {time.time()-t0:.1f}s {url[:160]}", file=sys.stderr)
    return data


def _rows(d):
    if isinstance(d, list):
        return len(d)
    if isinstance(d, dict) and "nodes" in d:
        return len(d["nodes"])
    return 1 if d else 0


def F(badge):
    return dict(game_mode="normal", match_mode="ranked", min_unix_timestamp=T0, max_unix_timestamp=T1,
                min_average_badge=badge)


def sql(q):
    return api("/v1/sql", query=" ".join(q.split()))


SQL_WHERE = ("start_time >= TIMESTAMP '2026-12-01 00:00:00+00' AND start_time < TIMESTAMP '2026-12-12 00:00:00+00' "
             "AND match_mode = 'Ranked' AND game_mode = 'Normal' AND average_badge >= 111")


# ---- formatting ---------------------------------------------------------------------------------------
def n_(n):
    return f"n={n:,}" + (", thin" if n < THIN else "")


def pct(x):
    return f"{100*x:.0f}%" if x is not None else "-"


def pct1(x):
    return f"{100*x:.1f}%"


def mmss(s):
    return T.mmss(s, signed=False)


slug = T.slug


def header(sample):
    return (f"Behaviour, not instruction: what players in Eternus-level lobbies did. Game build {BUILD} / "
            f"{WINDOW} / sample: {sample}.\n")


RANK_LINE = ("Rank filter: ranked normal-mode matches whose average badge (both teams) is >= 111 (Eternus), unless a line "
             "says >= 101 (Ascendant and above), which is used where the Eternus sample is too small.")


# ---- assets -------------------------------------------------------------------------------------------
def load_assets():
    cat = catalog.get()
    heroes, items = cat.api_heroes, cat.api_items
    heroes = {h["id"]: h for h in heroes if h.get("player_selectable") and not h.get("disabled")}
    byid = {i["id"]: i for i in items}
    bycls = {i["class_name"]: i for i in items}
    shop = {i["id"]: i for i in items if i.get("type") == "upgrade" and i.get("shopable")
            and 1 <= (i.get("item_tier") or 0) <= 4}
    return heroes, byid, bycls, shop


def item_label(i):
    slot = {"weapon": "Weapon", "vitality": "Vitality", "spirit": "Spirit"}.get(i.get("item_slot_type"), "?")
    return f"{i['name']} (T{i.get('item_tier')} {slot})"


# ---- main ---------------------------------------------------------------------------------------------
def main():
    heroes, byid, bycls, shop = load_assets()
    os.makedirs(os.path.join(STATS, "heroes"), exist_ok=True)

    hs = {b: {r["hero_id"]: r for r in api("/v1/analytics/hero-stats", **F(b))} for b in (ETERNUS, ASC)}
    player_rows = {b: sum(r["matches"] for r in hs[b].values()) for b in hs}
    matches = {b: round(player_rows[b] / 12) for b in hs}

    # all-hero item pick rates (denominator = player-matches)
    all_items = {b: {r["item_id"]: r for r in api("/v1/analytics/item-stats", min_matches=1, **F(b))} for b in hs}
    by_hero_items = {}
    for b in hs:
        d = defaultdict(dict)
        for r in api("/v1/analytics/item-stats", bucket="hero", min_matches=1, **F(b)):
            d[r["bucket"]][r["item_id"]] = r
        by_hero_items[b] = d

    counters = {b: api("/v1/analytics/hero-counter-stats", same_lane_filter="false", min_matches=1, **F(b)) or []
                for b in hs}
    lane_counters = api("/v1/analytics/hero-counter-stats", same_lane_filter="true", min_matches=1, **F(ASC)) or []
    synergy = {b: api("/v1/analytics/hero-synergy-stats", same_lane_filter="false", min_matches=1, **F(b)) or []
               for b in hs}
    generic = api("/v1/assets/generic-data") or {}
    lane_names = {}
    for i, li in enumerate(generic.get("lane_info") or []):  # list index = assigned_lane value
        lane_names[i] = f"{li.get('lane_name')} (lane {i})"

    hero_pages = 0
    for hid, h in sorted(heroes.items(), key=lambda kv: kv[1]["name"]):
        e = hs[ETERNUS].get(hid)
        a = hs[ASC].get(hid)
        ne = e["matches"] if e else 0
        ib = ETERNUS if ne >= WIDEN_HERO_BELOW else ASC
        nb = (e if ib == ETERNUS else a)["matches"] if (e if ib == ETERNUS else a) else 0
        widen_note = "" if ib == ETERNUS else f" **Widened to >= 101** (only {ne} Eternus matches on this hero)."
        L = [header(f"{ne:,} Eternus matches on {h['name']}"), "", f"# {h['name']} (hero_id {hid})", "",
             RANK_LINE, ""]

        # matches + win rate
        L.append("## Matches and win rate")
        for b, lab in ((ETERNUS, "Eternus (>= 111)"), (ASC, "Ascendant+ (>= 101)")):
            r = hs[b].get(hid)
            if r:
                k = r["total_kills"] / r["matches"]; d_ = r["total_deaths"] / r["matches"]
                L.append(f"- {lab}: {r['matches']:,} matches ({pct1(r['matches']/player_rows[b]*12)} of matches "
                         f"have this hero), win rate {pct1(r['wins']/r['matches'])} ({n_(r['matches'])}); "
                         f"avg K/D {k:.1f}/{d_:.1f}, avg final net worth {r['total_net_worth']/r['matches']:,.0f}")
        L.append("")

        # items by phase
        rows = api("/v1/analytics/item-stats", hero_id=hid, bucket="game_time_min", min_matches=1, **F(ib)) or []
        phases = [(0, 10, "0-10 min"), (10, 20, "10-20 min"), (20, 30, "20-30 min"), (30, 999, "30+ min")]
        agg = defaultdict(lambda: defaultdict(lambda: [0, 0, 0.0]))
        for r in rows:
            if r["item_id"] not in shop:
                continue
            for lo, hi, lab in phases:
                if lo <= r["bucket"] < hi:
                    x = agg[lab][r["item_id"]]
                    x[0] += r["matches"]; x[1] += r["wins"]; x[2] += r["avg_buy_time_s"] * r["matches"]
        L.append("## Most-bought items by game phase")
        L.append(f"Badge filter: >= {ib}.{widen_note} Pick rate = purchases in that phase / {nb:,} hero matches. "
                 "Win rate = share of those buyers' matches won. Time = mean purchase time (m:ss). Phases are the "
                 "minute the item was bought. Item stats endpoint, bucket=game_time_min.")
        for lo, hi, lab in phases:
            top = sorted(agg[lab].items(), key=lambda kv: -kv[1][0])[:8]
            L.append(f"\n**{lab}**\n")
            if not top:
                L.append("- (no purchases)")
                continue
            L.append("| item | pick rate | win rate | avg time | purchases |")
            L.append("|---|---|---|---|---|")
            for iid, (m, w, ts) in top:
                L.append(f"| {item_label(shop[iid])} | {pct(m/nb)} | {pct(w/m)} | {mmss(ts/m)} | {n_(m)} |")
        L.append("")

        # hero-specific core
        hi_items = by_hero_items[ib].get(hid, {})
        tot_rows = player_rows[ib]
        core = []
        for iid, r in hi_items.items():
            if iid not in shop or r["matches"] < 20:
                continue
            ar = all_items[ib].get(iid)
            if not ar:
                continue
            p_h, p_a = r["matches"] / nb, ar["matches"] / tot_rows
            if p_h >= 0.10:
                core.append((p_h / p_a, iid, p_h, p_a, r))
        core.sort(reverse=True)
        L.append("## Hero-specific core (bought far more on this hero than on the average hero)")
        L.append(f"Badge filter: >= {ib}. Lift = pick rate on this hero / pick rate across all heroes "
                 f"({tot_rows:,} player-matches). Only items with >= 10% pick rate and >= 20 purchases on the hero.")
        L.append("\n| item | lift | pick rate here | pick rate all heroes | win rate here | avg time |")
        L.append("|---|---|---|---|---|---|")
        for lift, iid, p_h, p_a, r in core[:10]:
            L.append(f"| {item_label(shop[iid])} | x{lift:.1f} | {pct(p_h)} ({n_(r['matches'])}) | {pct(p_a)} | "
                     f"{pct(r['wins']/r['matches'])} | {mmss(r['avg_buy_time_s'])} |")
        L.append("")

        # ability order
        slots = {}
        for k in ("signature1", "signature2", "signature3", "signature4"):
            ab = bycls.get(h["items"].get(k, ""))
            if ab:
                slots[ab["id"]] = (k[-1], ab["name"])
        tree = api("/v1/analytics/ability-order-tree", hero_id=hid, min_matches=10, **F(ib)) or []
        maxf = api("/v1/analytics/ability-max-first-stats", hero_id=hid, **F(ib)) or []
        L.append("## Ability upgrades")
        L.append(f"Badge filter: >= {ib}. Abilities numbered by slot (1-4, 4 = ultimate).")
        tot_mf = sum(r["matches"] for r in maxf)
        if maxf:
            L.append("\nWhich ability players maxed first (ability-max-first-stats):\n")
            for r in sorted(maxf, key=lambda r: -r["matches"]):
                nm = "none maxed" if r["ability_id"] is None else "%s %s" % slots.get(r["ability_id"], ("?", str(r["ability_id"])))
                L.append(f"- {nm}: {pct(r['matches']/tot_mf)} of players, win rate {pct(r['wins']/r['matches'])} "
                         f"({n_(r['matches'])})")
        if tree:
            nodes = {tuple(n["abilities"]): n for n in tree}
            path, steps = (), []
            while True:
                kids = [n for k, n in nodes.items() if len(k) == len(path) + 1 and k[:len(path)] == path]
                if not kids:
                    break
                best = max(kids, key=lambda n: n["matches"])
                path = tuple(best["abilities"]); steps.append(best)
                if len(path) >= 16:
                    break
            if steps:
                seq = " > ".join(slots.get(a, ("?",))[0] for a in path)
                last = steps[-1]
                L.append(f"\nMost common upgrade order (greedy walk down ability-order-tree, each step the most "
                         f"common next point among players still on the path; min 10 matches per node):\n")
                L.append(f"- `{seq}`")
                L.append(f"- Players still on this exact path after point {len(steps)}: {n_(last['matches'])}; "
                         f"after point 4: {n_(steps[min(3, len(steps)-1)]['matches'])} of {tot_mf:,}.")
                L.append("- Key: " + ", ".join(f"{s}={nm}" for s, nm in sorted(slots.values())))
        L.append("")

        # counters and synergy
        L.append("## Matchups (whole match, any lane)")
        L.append("Ranked on Ascendant+ (>= 101) because Eternus hero-vs-hero samples are mostly under 100; the Eternus "
                 "figure is shown alongside. Delta = win rate against that enemy minus this hero's overall win rate "
                 "at the same badge. Only pairs with >= 100 matches at >= 101.")
        base_a = a["wins"] / a["matches"] if a else 0.5
        ce = {r["enemy_hero_id"]: r for r in counters[ETERNUS] if r["hero_id"] == hid}
        ca = [r for r in counters[ASC] if r["hero_id"] == hid and r["matches_played"] >= THIN]
        ca.sort(key=lambda r: r["wins"] / r["matches_played"])

        def cline(r):
            en = heroes.get(r["enemy_hero_id"], {}).get("name", str(r["enemy_hero_id"]))
            w = r["wins"] / r["matches_played"]
            s = f"- vs {en}: {pct(w)} ({w-base_a:+.1%}), {n_(r['matches_played'])}"
            x = ce.get(r["enemy_hero_id"])
            if x:
                s += f"; Eternus {pct(x['wins']/x['matches_played'])} {n_(x['matches_played'])}"
            return s
        L.append("\nDoes best against:\n")
        L += [cline(r) for r in ca[::-1][:5]]
        L.append("\nDoes worst against:\n")
        L += [cline(r) for r in ca[:5]]

        se = {}
        for r in synergy[ETERNUS]:
            if hid in (r["hero_id1"], r["hero_id2"]):
                se[r["hero_id2"] if r["hero_id1"] == hid else r["hero_id1"]] = r
        sa = []
        for r in synergy[ASC]:
            if hid in (r["hero_id1"], r["hero_id2"]) and r["matches_played"] >= THIN:
                sa.append((r["wins"] / r["matches_played"], r["hero_id2"] if r["hero_id1"] == hid else r["hero_id1"], r))
        sa.sort(reverse=True)
        L.append("\nBest with (same team, any lane):\n")
        for w, other, r in sa[:5]:
            s = f"- with {heroes.get(other, {}).get('name', other)}: {pct(w)} ({w-base_a:+.1%}), {n_(r['matches_played'])}"
            x = se.get(other)
            if x:
                s += f"; Eternus {pct(x['wins']/x['matches_played'])} {n_(x['matches_played'])}"
            L.append(s)
        L.append("")

        # lane
        L.append("## Lane")
        lm = api("/v1/analytics/lane-matchup-stats", hero_ids=hid, group_by="assigned_lane", min_matches=1, **F(ETERNUS)) or []
        lm_b = ETERNUS
        if sum(r["matches_played"] for r in lm) < 300:
            lm = api("/v1/analytics/lane-matchup-stats", hero_ids=hid, group_by="assigned_lane", min_matches=1, **F(ASC)) or []
            lm_b = ASC
        L.append(f"Lane duos that include this hero, by lane (lane-matchup-stats, unstable endpoint; badge >= {lm_b}). "
                 "Net worth diff = duo minus the enemy lane duo at 15:00; win rate is for the whole match.\n")
        for r in sorted(lm, key=lambda r: -r["matches_played"]):
            ln = lane_names.get(r["assigned_lane"], f"lane {r['assigned_lane']}")
            L.append(f"- {ln}: duo net worth diff at 15:00 {r['net_worth_diff']:+,.0f} (avg over {n_(r['sample_matches'])}), "
                     f"win rate {pct(r['wins']/r['matches_played'])} ({n_(r['matches_played'])})")
        lc = [r for r in lane_counters if r["hero_id"] == hid and r["matches_played"] >= THIN]
        lc.sort(key=lambda r: r["wins"] / r["matches_played"])
        if lc:
            L.append("\nSame-lane opponents (hero-counter-stats, same_lane_filter=true, >= 101, whole-match win rate; "
                     "pairs with >= 100 matches):\n")
            fmt = lambda rs: "; ".join(f"{heroes.get(r['enemy_hero_id'],{}).get('name','?')} "
                                       f"{pct(r['wins']/r['matches_played'])} ({n_(r['matches_played'])})" for r in rs)
            if len(lc) < 6:
                L.append("- All (best first): " + fmt(lc[::-1]))
            else:
                L.append("- Best: " + fmt(lc[::-1][:3]))
                L.append("- Worst: " + fmt(lc[:3]))
        L.append("")
        L.append("Sources: api.deadlock-api.com /v1/analytics/{hero-stats, item-stats, ability-order-tree, "
                 "ability-max-first-stats, hero-counter-stats, hero-synergy-stats, lane-matchup-stats}. "
                 "Built by data_tools/build_stats.py.")
        open(os.path.join(STATS, "heroes", slug(h["name"]) + ".md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
        hero_pages += 1

    # Silver's transformed form has its own corpus page but no separate hero id
    if 80 in heroes:
        open(os.path.join(STATS, "heroes", "silver-transformed.md"), "w", encoding="utf-8").write(
            header("see silver.md") + "\n# Silver (transformed)\n\nSame hero id (80) as Silver; the API does not split "
            "the forms. All behaviour stats are in [silver.md](silver.md).\n")

    matchups_json(heroes, hs, counters, lane_counters)
    baselines(heroes, shop, matches, player_rows)
    readme(matches, player_rows, hero_pages)
    return hero_pages


def matchups_json(heroes, hs=None, counters=None, lane_counters=None):
    """stats/matchups.json: {about, window, build, badge, heroes: {name: {matches, wins, vs: {enemy: [wins,
    matches]}, vs_lane: {enemy: [wins, matches]}}}} at >= 101 (the badge the hero pages rank matchups on), every
    pair kept with its count (the reader decides what is thin). Counts, not reasons."""
    if hs is None:
        hs = {ASC: {r["hero_id"]: r for r in api("/v1/analytics/hero-stats", **F(ASC))}}
        counters = {ASC: api("/v1/analytics/hero-counter-stats", same_lane_filter="false", min_matches=1, **F(ASC)) or []}
        lane_counters = api("/v1/analytics/hero-counter-stats", same_lane_filter="true", min_matches=1, **F(ASC)) or []
    name = lambda i: heroes.get(i, {}).get("name")
    out = {}
    for hid, h in sorted(heroes.items(), key=lambda kv: kv[1]["name"]):
        a = hs[ASC].get(hid)
        out[h["name"]] = {"matches": a["matches"] if a else 0, "wins": a["wins"] if a else 0,
                          "vs": {name(r["enemy_hero_id"]): [r["wins"], r["matches_played"]]
                                 for r in counters[ASC] if r["hero_id"] == hid and name(r["enemy_hero_id"])},
                          "vs_lane": {name(r["enemy_hero_id"]): [r["wins"], r["matches_played"]]
                                      for r in lane_counters if r["hero_id"] == hid and name(r["enemy_hero_id"])}}
    doc = {"about": "deadlock-api /v1/analytics/hero-counter-stats (vs: enemy team, any lane; vs_lane: "
                    "same_lane_filter=true) and hero-stats; [wins, matches] of the hero in matches against that "
                    "enemy. Behaviour counts, not reasons. Built by data_tools/build_stats.py.",
           "window": WINDOW, "build": BUILD, "badge": f">= {ASC}", "thin_below": THIN, "heroes": out}
    with open(os.path.join(STATS, "matchups.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=0, sort_keys=True)
        f.write("\n")


# ---- baselines ----------------------------------------------------------------------------------------
def baselines(heroes, shop, matches, player_rows):
    L = [header(f"{matches[ETERNUS]:,} Eternus matches ({player_rows[ETERNUS]:,} player-matches)"), "",
         "# Baselines", "", RANK_LINE,
         "Numbers from the SQL endpoint (/v1/sql, DuckDB over the match_player table) unless a section says otherwise.",
         ""]

    # net worth by sample time
    q = f"""SELECT hero_id, t, count(*) n, quantile_cont(nw, 0.25) p25, quantile_cont(nw, 0.5) p50, quantile_cont(nw, 0.75) p75
    FROM (SELECT hero_id, unnest("stats.time_stamp_s") t, unnest("stats.net_worth") nw FROM match_player WHERE {SQL_WHERE})
    WHERE (t <= 900 AND t % 180 = 0) OR (t > 900 AND t % 300 = 0)
    GROUP BY GROUPING SETS ((t), (hero_id, t)) ORDER BY hero_id NULLS FIRST, t"""
    nw = sql(q) or []
    overall = [r for r in nw if r["hero_id"] is None]
    L.append("## Net worth by game time (souls)")
    L.append("The game records stats every 3 min to 15:00, then every 5 min; these are those sample points. Players "
             "are counted at a time only if the match lasted that long, so late points lean to long games.\n")
    L.append("| time | p25 | median | p75 | players |")
    L.append("|---|---|---|---|---|")
    for r in overall:
        L.append(f"| {mmss(r['t'])} | {r['p25']:,.0f} | {r['p50']:,.0f} | {r['p75']:,.0f} | {n_(r['n'])} |")
    times = [r["t"] for r in overall if r["t"] in (600 - 60, 900, 1200, 1800)]
    times = [540, 900, 1200, 1800]
    L.append("\nPer hero, median net worth (players at that time in brackets):\n")
    L.append("| hero | " + " | ".join(mmss(t) for t in times) + " |")
    L.append("|---|" + "---|" * len(times))
    ph = defaultdict(dict)
    for r in nw:
        if r["hero_id"] is not None:
            ph[r["hero_id"]][r["t"]] = r
    for hid in sorted(ph, key=lambda h: heroes.get(h, {}).get("name", str(h))):
        if hid not in heroes:
            continue
        cells = []
        for t in times:
            r = ph[hid].get(t)
            cells.append(f"{r['p50']:,.0f} ({r['n']}{'*' if r['n'] < THIN else ''})" if r else "-")
        L.append(f"| {heroes[hid]['name']} | " + " | ".join(cells) + " |")
    L.append("\n`*` = thin (under 100 players).\n")

    # souls by source
    pc = api("/v1/analytics/player-performance-curve", resolution=0, **F(ETERNUS)) or []
    groups = {
        "lane creeps": ["gold_lane_creep_avg", "gold_lane_creep_orbs_avg"],
        "neutral camps": ["gold_neutral_creep_avg", "gold_neutral_creep_orbs_avg"],
        "kills/assists": ["gold_player_avg", "gold_player_orbs_avg", "gold_assists_avg"],
        "objectives (boss)": ["gold_boss_avg", "gold_boss_orb_avg"],
        "other": ["gold_treasure_avg", "gold_breakable_avg", "gold_team_bonus_avg", "gold_ability_assassinate_avg",
                  "gold_item_trophy_collector_avg", "gold_item_cultist_sacrifice_avg", "gold_item_goose_egg_avg"],
    }
    L.append("## Share of souls by source over time")
    L.append("From /v1/analytics/player-performance-curve (resolution=0 = absolute game time, badge >= 111). The curve "
             "gives the average cumulative souls from each source per player at each sample time; share = that source / "
             "sum of all listed sources. Kills/assists = hero kills, their soul orbs and assist souls. Objectives = "
             "guardians, walkers, base and mid-boss (the API's `gold_boss`). Other = crates/breakables, team bonus "
             "(comeback / objective share), Assassinate-type ability souls, item souls (Trophy Collector, Cultist, Goose Egg).\n")
    if pc:
        L.append("| time | " + " | ".join(groups) + " | sources sum (avg) | net worth (avg) | samples |")
        L.append("|---|" + "---|" * (len(groups) + 3))
        for p in sorted(pc, key=lambda p: p["game_time"]):
            vals = {g: sum(p.get(k, 0) or 0 for k in ks) for g, ks in groups.items()}
            tot = sum(vals.values()) or 1
            n = p.get("samples") or 0
            L.append(f"| {mmss(p['game_time'])} | " + " | ".join(pct(vals[g] / tot) for g in groups)
                     + f" | {tot:,.0f} | {p.get('net_worth_avg', 0):,.0f} | {n_(n)} |")
    L.append("")

    # per-match: duration, first walker, first guardian, mid boss
    q = f"""WITH m AS (SELECT match_id, any_value(duration_s) d, any_value("objectives.team_objective") o,
      any_value("objectives.destroyed_time_s") t, any_value("mid_boss.destroyed_time_s") mb
      FROM match_player WHERE {SQL_WHERE} GROUP BY match_id),
    y AS (SELECT match_id, unnest(o) oo, unnest(t) tt FROM m),
    w AS (SELECT match_id, min(tt) FILTER (WHERE oo LIKE 'Tier2%' AND tt > 0) walker,
      min(tt) FILTER (WHERE oo LIKE 'Tier1%' AND tt > 0) guardian FROM y GROUP BY match_id),
    x AS (SELECT m.match_id, d, mb, walker, guardian FROM m LEFT JOIN w USING (match_id))
    SELECT count(*) n,
      quantile_cont(d, [0.1, 0.25, 0.5, 0.75, 0.9]) dur,
      count(walker) n_walker, quantile_cont(walker, [0.1, 0.25, 0.5, 0.75, 0.9]) walker_q,
      count(guardian) n_guardian, quantile_cont(guardian, [0.25, 0.5, 0.75]) guardian_q,
      count(*) FILTER (WHERE len(mb) > 0 AND mb[1] > 0) n_mb, quantile_cont(CASE WHEN len(mb) > 0 AND mb[1] > 0 THEN mb[1] END, [0.25, 0.5, 0.75]) mb_q,
      histogram(CAST(floor(d / 300) * 5 AS INTEGER)) dur_hist
    FROM x"""
    pm = sql(q)
    pm = pm[0] if pm else None
    L.append("## Match length and objective timing")
    if pm:
        dq = pm["dur"]
        L.append(f"Matches: {n_(pm['n'])}.\n")
        L.append(f"- Match length: p10 {mmss(dq[0])}, p25 {mmss(dq[1])}, median {mmss(dq[2])}, p75 {mmss(dq[3])}, p90 {mmss(dq[4])}.")
        hist = pm["dur_hist"]
        if isinstance(hist, dict):
            items = sorted((int(k), v) for k, v in hist.items())
            L.append("- Length histogram (5-min bins, matches): " + ", ".join(f"{k}-{k+5}m: {v}" for k, v in items))
        wq = pm["walker_q"]
        L.append(f"- First Walker kill in the match (either team; objective `Tier2Lane*`): p10 {mmss(wq[0])}, p25 {mmss(wq[1])}, "
                 f"median {mmss(wq[2])}, p75 {mmss(wq[3])}, p90 {mmss(wq[4])} ({n_(pm['n_walker'])} matches with one).")
        gq = pm["guardian_q"]
        L.append(f"- First Guardian kill (`Tier1Lane*`): p25 {mmss(gq[0])}, median {mmss(gq[1])}, p75 {mmss(gq[2])} "
                 f"({n_(pm['n_guardian'])}).")
        mq = pm["mb_q"]
        if mq and mq[1] is not None:
            L.append(f"- First Mid-Boss kill: p25 {mmss(mq[0])}, median {mmss(mq[1])}, p75 {mmss(mq[2])} ({n_(pm['n_mb'])} "
                     f"matches of {pm['n']:,} had one).")
    L.append("")

    # kills/deaths per 10 min
    q = f"""SELECT count(*) n, quantile_cont(k10, [0.25, 0.5, 0.75]) k, quantile_cont(d10, [0.25, 0.5, 0.75]) d,
      avg(k10) kavg, avg(d10) davg, sum(kills) * 600.0 / sum(duration_s) * 12 team_k
    FROM (SELECT kills, duration_s, kills * 600.0 / duration_s k10, deaths * 600.0 / duration_s d10
          FROM match_player WHERE {SQL_WHERE} AND duration_s >= 600)"""
    kd = sql(q)
    L.append("## Kills and deaths per 10 minutes (per player)")
    if kd:
        r = kd[0]
        L.append(f"Per player-match, kills (or deaths) x 600 / match length in seconds; matches of 10+ min. {n_(r['n'])} player-matches.\n")
        L.append(f"- Kills per 10 min: p25 {r['k'][0]:.2f}, median {r['k'][1]:.2f}, p75 {r['k'][2]:.2f}, mean {r['kavg']:.2f}")
        L.append(f"- Deaths per 10 min: p25 {r['d'][0]:.2f}, median {r['d'][1]:.2f}, p75 {r['d'][2]:.2f}, mean {r['davg']:.2f}")
        L.append(f"- Whole match (12 players): about {r['team_k']:.1f} kills per 10 min.")
    L.append("")

    # item count by minute
    ids = ",".join(str(i) for i in sorted(shop))
    tlist = [300, 600, 900, 1200, 1500, 1800, 2100, 2400]
    cols = ", ".join(f"count(*) FILTER (WHERE b <= {t}) k{t}" for t in tlist)
    outs = ", ".join(f"count(*) FILTER (WHERE d >= {t}) n{t}, quantile_cont(k{t}, [0.25, 0.5, 0.75]) FILTER (WHERE d >= {t}) q{t}, "
                     f"avg(k{t}) FILTER (WHERE d >= {t}) a{t}" for t in tlist)
    q = f"""WITH x AS (SELECT match_id, player_slot, duration_s d, unnest("items.item_id") id, unnest("items.game_time_s") b
          FROM match_player WHERE {SQL_WHERE}),
    c AS (SELECT match_id, player_slot, d, {cols} FROM x WHERE id IN ({ids}) GROUP BY match_id, player_slot, d)
    SELECT {outs} FROM c"""
    r0 = sql(q)
    ic = [dict(t=t, n=r0[0][f"n{t}"], q=r0[0][f"q{t}"], a=r0[0][f"a{t}"]) for t in tlist] if r0 else []
    L.append("## Shop items bought by game time (per player)")
    L.append("Cumulative count of normal-mode shop items bought up to that minute (156-item set; ability unlocks excluded). "
             "Counts purchases, so components later consumed by an upgrade and items later sold still count. Only "
             "players whose match lasted at least that long.\n")
    if ic:
        L.append("| time | p25 | median | p75 | mean | players |")
        L.append("|---|---|---|---|---|---|")
        for r in ic:
            L.append(f"| {mmss(r['t'])} | {r['q'][0]:.0f} | {r['q'][1]:.0f} | {r['q'][2]:.0f} | {r['a']:.1f} | {n_(r['n'])} |")
    L.append("")
    L.append("Built by data_tools/build_stats.py from api.deadlock-api.com.")
    open(os.path.join(STATS, "baselines.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def readme(matches, player_rows, hero_pages):
    L = [header(f"{matches[ETERNUS]:,} Eternus matches, {matches[ASC]:,} Ascendant+ matches"), "",
         "# stats/: the behaviour layer", "",
         "What players in high-rank lobbies **did**: pick rates, win rates, timings. It is evidence to weigh, not a rule. "
         "It is kept apart from `ontology/` (game facts from game files) and `playbook/` (opinion from guides), so the "
         "coach can run with or without it. A common buy is not a correct buy, and a win rate mixes the item with the "
         "player, the hero and the game state (winning players have more souls, so expensive late items show high win "
         "rates).", "",
         "## Window and filters", "",
         f"- Game build {BUILD}. Last balance patch in `data/deadlock-data/data/changelogs/raw/`: {PATCH_DATE}.",
         f"- Window: {WINDOW} (`min_unix_timestamp={T0}`, `max_unix_timestamp={T1}`).",
         "- `game_mode=normal`, `match_mode=ranked`, `min_average_badge=111` (Eternus; badge = tier*10 + subtier, "
         "averaged over both teams). Sections marked >= 101 use Ascendant and above where Eternus is too small.",
         f"- Sample: {matches[ETERNUS]:,} Eternus matches ({player_rows[ETERNUS]:,} player-matches); "
         f"{matches[ASC]:,} matches at >= 101.",
         f"- A hero with fewer than {WIDEN_HERO_BELOW} Eternus matches gets its item and ability sections from >= 101 "
         "(said on the line). Matchup rankings always use >= 101 (pairs are too thin at Eternus), with the Eternus "
         "figure alongside.",
         f"- `n=` is the sample behind a number; `thin` marks anything under {THIN} (in tables, `*`).", "",
         "## What each number means", "",
         "Hero pages (`heroes/<slug>.md`):",
         "- **Matches, win rate**: `/v1/analytics/hero-stats`. Matches = player-matches on the hero.",
         "- **Items by phase**: `/v1/analytics/item-stats?hero_id=..&bucket=game_time_min`, summed into 0-10, 10-20, "
         "20-30, 30+ minutes by purchase minute. Pick rate = purchases in phase / hero matches. Win rate = share of "
         "buyers' matches won. Avg time = mean purchase time (the API gives means, not medians). Normal-mode shop items "
         "only (tiers 1-4, `shopable`), so Street Brawl legendaries and ability unlocks are out.",
         "- **Hero-specific core**: lift = (pick rate on the hero, whole match) / (pick rate over all player-matches), "
         "from `/v1/analytics/item-stats?bucket=hero` and the unbucketed call. Items with >= 10% pick rate and >= 20 "
         "purchases on the hero; top 10 by lift.",
         "- **Ability upgrades**: `/v1/analytics/ability-max-first-stats` (which ability got 3 upgrades first) and "
         "`/v1/analytics/ability-order-tree` (greedy walk: at each point the most common next upgrade among players "
         "still on that path; min 10 matches per node). The count shrinks with every step; the 'after point 4' count is "
         "the useful one.",
         "- **Matchups**: `/v1/analytics/hero-counter-stats?same_lane_filter=false` (enemy team, any lane) and "
         "`/v1/analytics/hero-synergy-stats?same_lane_filter=false` (same team). Delta = pair win rate - hero's overall "
         "win rate.",
         "- **Lane**: `/v1/analytics/lane-matchup-stats?hero_ids=..&group_by=assigned_lane` (duo net worth diff vs the "
         "enemy lane duo at 15:00; marked unstable by the API) and `hero-counter-stats?same_lane_filter=true`.",
         "",
         "Baselines (`baselines.md`): net worth quartiles, item counts by minute, match length, objective times and "
         "kills/deaths per 10 min come from `GET /v1/sql` (DuckDB over the `match_player` table; the endpoint is marked "
         "deprecated in favour of the data lake at data.deadlock-api.com). Souls by source come from "
         "`/v1/analytics/player-performance-curve?resolution=0`. The exact SQL is in `data_tools/build_stats.py`.", "",
         "## What to distrust", "",
         "- Win rates are confounded: buyers of late items are often already winning; heroes picked into favourable "
         "drafts look stronger. Use differences, not absolutes, and only with the n next to them.",
         "- Phase pick rates count purchases, so an item bought then sold and rebought counts twice; components count "
         "even when quickly upgraded.",
         "- One patch window of about 11 days. Rare heroes and pairs are thin; the API's own Eternus filter uses the "
         "match's average badge, so one Eternus player in a lower lobby is not counted, and vice versa.",
         "- Lane-matchup endpoints are flagged 'subject to change' by the API.", "",
         "## Not available or not done", "",
         "- Purchase times are means (item-stats has no median). Net worth quartiles are exact (SQL).",
         "- Ability orders: full 16-point orders are too fragmented to count (the most common full order on a hero is a "
         "few dozen matches), so the page gives max-first shares and a greedy common path instead.",
         "- Souls by source are averages for all heroes, not per hero, and not quartiles.",
         "- Item count is purchases, not items held (the match data does not mark components consumed by upgrades).",
         "- The local samples (`data/sample_matches.json`, `data/eval_matches/`) were not needed: the API covered "
         "every baseline.", "",
         "Rebuild: `python data_tools/build_stats.py` (reuses `data/api_cache/`). Log: "
         "`logs/2026-12-12_behaviour_stats.md`.", ""]
    open(os.path.join(STATS, "README.md"), "w", encoding="utf-8").write("\n".join(L))


if __name__ == "__main__":
    if "--matchups-only" in sys.argv:
        matchups_json(load_assets()[0])
        print(f"stats/matchups.json; calls: {len(CALLS)} ({sum(1 for c in CALLS if not c[3])} live)")
        sys.exit(0)
    n = main()
    live = [c for c in CALLS if not c[3]]
    fails = [c for c in CALLS if isinstance(c[1], str) and c[1] != "cache"]
    print(f"hero pages: {n}; calls: {len(CALLS)} ({len(live)} live, {len(CALLS)-len(live)} cached); failures: {len(fails)}")
    if "--log" in sys.argv:
        lf = sys.argv[sys.argv.index("--log") + 1]
        with open(lf, "a", encoding="utf-8") as f:
            f.write(f"\n### Run {dt.datetime.now().isoformat(timespec='seconds')}: {len(CALLS)} calls, {len(live)} live, "
                    f"{len(fails)} failed\n")
            for url, st, rows, cached in CALLS:
                if not cached:
                    u = url.replace(API, "")
                    if "/v1/sql?" in u:
                        u = "/v1/sql?query=" + urllib.parse.unquote_plus(u.split("query=", 1)[1])[:140] + "..."
                    f.write(f"- `{u}` -> {st}, {rows} rows\n")
