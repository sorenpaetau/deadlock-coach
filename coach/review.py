"""Post-match review in one command: match id -> deadlock-api record -> match facts -> a model with tools -> markdown.

    python -X utf8 coach/review.py 153174882 --hero Celeste                 # needs ANTHROPIC_API_KEY
    python -X utf8 coach/review.py 153174882 --hero Celeste --dry-run       # everything except the model call
    python -X utf8 coach/review.py 153174882 --hero Celeste --dry-run --print-request

Steps:
1. The record: data/matches/<id>.json if it is there, else GET api.deadlock-api.com/v1/matches/<id>/metadata
   (User-Agent deadlock-ontology-hobby/0.1; nothing personal is sent). By default with disable_steam=true, which
   only reads the API's own database and does not spend its 3-per-hour Steam quota; --steam asks it to fetch
   from Steam. A match is usually not there for a while after it ends (about two hours for one match): the script
   says so and stops. The player's starting build is fetched too if it is not local (one request).
2. data_tools/match_facts.py -> data/reviews/<id>_<hero>_facts.md (numbers only).
3. One Messages API request with the tools (coach/tools.py), looped by coach/loop.py up to --tool-rounds rounds:
   system = coach/review_prompt.md's prompt block + the mechanics pages cut to this match (table rows for its heroes
   only; upgrade paths, headshot / falloff tables and open questions left out) + items (the player's in full, the
   enemies' and the rest by name) + the review sections of macro.md (objective rewards, unsecured souls, Mid Boss,
   respawn / bounty / comeback; the Rift only when the record has a Rift trace) + an index line of what was left
   out and which tool gives it (economy and slots page, Dispel / cleanse tables, shop items nobody bought) +
   opinion block, reframed for a review (REVIEW_OPINION_SWAPS) (breakpoint 1); --whole-rules sends the live
   coach's whole block; user = the heroes in the match (the live coach's block without the focus sheet's sections
   3-5, enemy cards cut to kit and numbers, no per-effect answers) + the match facts (breakpoint 2).
4. data/reviews/<id>_<hero>_review.md (the review, then the tool calls it made) and _review_transcript.json.

The API key is read only from ANTHROPIC_API_KEY at call time; it is never printed or written. Standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
for _p in (PROJECT, os.path.join(PROJECT, "live")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import coach_live as LV                 # noqa: E402  (prompt pieces, hero block, API call, prices)
from coach import loop as CL            # noqa: E402
from coach import tools as CT           # noqa: E402

API = "https://api.deadlock-api.com"
UA = "deadlock-ontology-hobby/0.1"
TEMPLATE = "coach/review_prompt.md"
DEFAULT_MODEL = "claude-opus-5-5"
NOT_YET = ("deadlock-api does not have match {mid} yet ({why}). Matches usually appear some time after they end "
           "(about two hours for one match checked on 2026-12-12). Try again later{steam}.")


def rel(p):
    return os.path.join(PROJECT, p.replace("/", os.sep))


def get(url, timeout=120):
    """-> (status, parsed JSON or None, text, headers). Never raises for HTTP or network errors."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw, status, headers = r.read(), r.status, dict(r.headers)
    except urllib.error.HTTPError as e:
        raw, status, headers = e.read(), e.code, dict(e.headers or {})
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return None, None, f"network error: {getattr(e, 'reason', e)}", {}
    text = raw.decode("utf-8", "replace")
    try:
        obj = json.loads(text)
    except ValueError:
        obj = None
    return status, obj, text, headers


def fetch_match(mid, path, steam=False):
    url = f"{API}/v1/matches/{mid}/metadata" + ("" if steam else "?disable_steam=true")
    print(f"fetching {url}", flush=True)
    status, obj, text, headers = get(url)
    if status == 200 and isinstance(obj, dict) and "match_info" in obj:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False)
        print(f"saved {path} ({os.path.getsize(path):,} bytes)", flush=True)
        return None
    if status is None:
        return f"could not reach deadlock-api: {text}"
    err = obj.get("error") if isinstance(obj, dict) else None
    why = f"HTTP {status}: " + (json.dumps(err) if isinstance(err, dict) else str(err or text[:200]))
    ra = headers.get("Retry-After") or headers.get("retry-after")
    if ra:
        why += f"; Retry-After {ra} s"
    with open(path[:-5] + "_fetch_error.json", "w", encoding="utf-8") as f:
        json.dump({"status": status, "url": url, "body": obj if obj is not None else text[:2000],
                   "when": time.strftime("%Y-%m-%d %H:%M:%S")}, f, ensure_ascii=False, indent=1)
    if status in (404, 429, 503) or status == 200:
        return NOT_YET.format(mid=mid, why=why, steam="" if steam else
                              ", or add --steam to let the API fetch it from Steam (3 requests per hour per IP)")
    return f"deadlock-api answered {why}"


def load_assets():
    with open(rel("data/api_assets/heroes.json"), encoding="utf-8") as f:
        return {int(h["id"]): h["name"] for h in json.load(f)}


def roster(match, hero):
    """-> (focus player dict, R for coach_live.hero_sheets, names by team) or SystemExit if the hero is absent."""
    names = load_assets()
    players = match["match_info"]["players"]
    by = [(p, names.get(p["hero_id"], f"hero{p['hero_id']}")) for p in players]
    focus = [p for p, n in by if n.lower() == hero.lower()]
    if not focus:
        raise SystemExit(f"hero {hero!r} is not in match {match['match_info'].get('match_id')}; heroes: "
                         + ", ".join(sorted(n for _, n in by)))
    F = focus[0]
    R = {"players": [{"hero": n, "team": "ours" if p["team"] == F["team"] else "enemy",
                      **({"you": True} if p is F else {})} for p, n in by]}
    return F, R, next(n for p, n in by if p is F)


def fetch_build(match, F, builds_dir):
    bid = (match.get("hero_build_ids") or {}).get(str(F.get("account_id")))
    if not bid:
        return "no starting build id in the record"
    path = os.path.join(builds_dir, f"{bid}.json")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return f"build {bid}: local"
    os.makedirs(builds_dir, exist_ok=True)
    status, obj, text, _ = get(f"{API}/v1/builds/{F['hero_id']}/{bid}", timeout=30)
    with open(path, "w", encoding="utf-8") as f:
        if status == 200 and obj is not None:
            f.write(text)
        else:
            json.dump({"error": f"HTTP {status}: {text[:300]}"}, f)
    return f"build {bid}: fetched (HTTP {status})"


def run_facts(match_path, hero, out):
    cmd = [sys.executable, "-I", "-X", "utf8", rel("data_tools/match_facts.py"), match_path, "--hero", hero,
           "--out", out]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0 or not os.path.exists(out):
        raise SystemExit(f"match_facts.py failed ({p.returncode}): {(p.stderr or p.stdout).strip()[-1500:]}")
    with open(out, encoding="utf-8") as f:
        return f.read()


MACRO = "ontology/mechanics/macro.md"
# The macro sections a post-match review leans on: what objectives pay, unsecured souls, the Rift and Mid Boss
# rewards, respawn time, kill bounty and comeback. The opinion block quotes these numbers; without them in the
# request the coach cannot tell they are facts (data/reviews/154070738_context_gaps.md, section 3).
MACRO_SECTIONS = ["What destroying each objective gives", "Unsecured souls", "Unstable Rift", "Mid Boss and Rejuvenator",
                  "Death, kill bounty and comeback"]


def md_heading_section(text, title):
    """A section from its heading (any level) to the next heading of the same or a higher level."""
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        m = re.match(r"(#+) (.*)", ln)
        if m and m.group(2).startswith(title):
            lvl = len(m.group(1))
            j = next((k for k in range(i + 1, len(lines))
                      if re.match(r"#{1,%d} " % lvl, lines[k])), len(lines))
            return "\n".join(lines[i:j]).strip()
    return None


def macro_block(include_rift=True):
    text = LV.read_text(MACRO)
    titles = [t for t in MACRO_SECTIONS if include_rift or t != "Unstable Rift"]
    secs = [s for s in (md_heading_section(text, t) for t in titles) if s]
    head = text.split("\n## ", 1)[0].split("\nConventions:", 1)[0].strip()   # title + tag legend
    return f"=== {MACRO} (sections: {', '.join(titles)}) ===\n{head}\n\n" + "\n\n".join(secs)


SHEET_DROP = ["## 3. Damage profile", "## 5. What the kit leans on", "## 4. Effects this hero applies"]


def trim_sheets(sheets):
    """Drop the focus hero's whole-sheet sections 3 (base-kit damage profile) and 5 (kit leans): both are arithmetic
    on the base kit with no items, and the match record measures what happened (gap reports: never used); and
    section 4 (the effects the player's own kit applies, with the items enemies would answer them with: test-3 gap
    reports, unused in a review of the player)."""
    for h in SHEET_DROP:
        while True:
            i = sheets.find("\n" + h)
            if i < 0:
                break
            j = sheets.find("\n## ", i + 1)
            k = sheets.find("\n=== ", i + 1)
            ends = [x for x in (j, k) if x > 0]
            sheets = sheets[:i] + sheets[min(ends) if ends else len(sheets):]
    return sheets


# ------------------------------------------------------------------ the request, cut to this match
# Two review tests (data/reviews/*_context_gaps_test2.md) listed what of the ~105k-char system block they never
# used. With a match given, the rules block keeps the general rule pages but drops those parts, keeps table rows only
# for the heroes in the match, and lists items bought in the match in full and the rest by name; everything cut
# is one tool call away (named in the index line).
REVIEW_SKIP_PAGES = {"ontology/mechanics/economy_and_slots.md"}   # test-3 gap reports: unused post-match
PAGE_DROP = {   # page -> level-2 sections dropped (their "### Settled from the wiki" subsection is kept)
    "ontology/mechanics/economy_and_slots.md": ["Upgrade paths", "Not in the game files"],
    "ontology/mechanics/damage_and_stacking.md": ["Headshots / crits", "Falloff", "Not in the game files"],
    "ontology/mechanics/removal_and_immunity.md": ["Not in the game files", "Dispel Magic: what it removes",
                                                   "Item cleanses and immunities", "Hero abilities that cleanse"],
    "ontology/mechanics/healing_and_antiheal.md": ["Not in the game files"],
}


def custom_stat(match, name):
    """Sum over players of a named `custom_user_stats` entry (undocumented names in match_info), or None."""
    M = match["match_info"]
    ids = {c["id"] for c in M.get("custom_user_stats") or [] if c.get("name") == name}
    vals = [c["value"] for p in M["players"] for c in ((p.get("stats") or [{}])[-1].get("custom_user_stats") or [])
            if c.get("id") in ids]
    return sum(vals) if vals else None


def match_scope(match, hero=None):
    """(hero names in the match, every hero name, shop items the focus hero bought, shop items the other team
    bought; without a hero: none, everyone's)."""
    with open(rel("data/api_assets/heroes.json"), encoding="utf-8") as f:
        allh = {h["name"] for h in json.load(f)}
    with open(rel("data/api_assets/items.json"), encoding="utf-8") as f:
        items = {int(i["id"]): i["name"] for i in json.load(f) if i.get("type") == "upgrade"}
    names = load_assets()
    M = match["match_info"]
    heroes = {names.get(p["hero_id"], "") for p in M["players"]}
    me = [p for p in M["players"] if hero and names.get(p["hero_id"], "").lower() == hero.lower()]
    fteam = me[0]["team"] if me else None
    def bought(ps):
        return {items[b["item_id"]] for p in ps for b in p.get("items") or [] if b["item_id"] in items}
    return heroes, allh, bought(me), bought([p for p in M["players"] if p["team"] != fteam])


def trim_page(path, text, heroes, allh):
    """Drop the PAGE_DROP sections (keeping their 'Settled from the wiki' subsection) and, in every table, rows that
    name a hero who is not in the match (rows naming no hero stay)."""
    for title in PAGE_DROP.get(path, []):
        sec = md_heading_section(text, title)
        if not sec:
            continue
        settled = md_heading_section(sec, "Settled from the wiki")
        text = text.replace(sec, ("## " + title + " (cut for the review)\n\n" + settled) if settled else "")
    other = allh - heroes
    keep = []
    for ln in text.splitlines():
        if ln.startswith("|") and not ln.startswith("|---"):
            cells = {c.strip() for c in ln.strip("|").split("|")}
            if cells & other and not cells & heroes:
                continue
        keep.append(ln)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(keep)).strip()


def item_block(mine, enemy):
    """Items the player bought: one index line each. Items the enemies bought, and every other shop item: name
    (slot tier cost) only; `lookup` gives the full entry. (Review tests used about ten item lines.)"""
    lines = CT.item_index().splitlines()
    head, rows = lines[0], lines[1:]
    full = [r for r in rows if r.split(" | ")[0] in mine]
    def names(sel):
        return "; ".join(f"{r[0]} ({r[1]})" for r in (x.split(" | ") for x in rows) if sel(r[0]))
    return (f"=== {LV.ITEMS}: the {len(full)} items the player bought, one line each ===\n"
            + head.split(": ", 1)[1] + "\n" + "\n".join(full)
            + "\n\nItems the enemies bought (name, slot tier cost; `lookup` for the entry): "
            + names(lambda n: n in enemy and n not in mine))


def review_rules_block(match, hero=None):
    heroes, allh, mine, enemy = match_scope(match, hero)
    parts = ["<rules_and_numbers>"]
    for p in LV.RULES_PAGES:
        if p in REVIEW_SKIP_PAGES:
            continue
        parts.append(f"=== {p} (cut to this match's heroes; see the index line at the end) ===\n"
                     + trim_page(p, LV.read_text(p).strip(), heroes, allh))
    parts.append(item_block(mine, enemy))
    koth = custom_stat(match, "Comeback Gold Koth")
    parts.append(macro_block(include_rift=bool(koth)))
    parts.append("Left out of this request, one tool call away: the Dispel Magic, item-cleanse and hero-cleanse "
                 "tables and other heroes' healing rows (`interaction`, `what_answers`, `lookup`); the economy and "
                 "slots page (investment steps, slots, level thresholds: the calculator applies them; the page is "
                 "ontology/mechanics/economy_and_slots.md); upgrade paths, headshot and falloff numbers, open "
                 "questions (`lookup`; ontology/mechanics/); full item entries and every shop item nobody in this "
                 "match bought (`lookup`); the effects the player's own kit applies, and the items that answer each "
                 "enemy effect (`what_answers`, `interaction`); hero sheets' base-kit damage profile and kit-lean "
                 "sections (`ability_numbers`, `calculator`)"
                 + ("" if koth else "; the Unstable Rift section of macro.md (no Rift trace in this record)") + ".")
    parts.append("</rules_and_numbers>")
    return "\n\n".join(parts)


# The opinion block is written for the live coach, which sees one screenshot ("the read"). For a review the match
# record is the state, and it shows lanes, Mid Boss, positions and souls lost on death. Until playbook/situations.md
# has a review section (its owner writes it), these phrase swaps reframe the live block; each is reported by the
# dry run if the playbook text no longer has it. Nothing else in the block changes.
REVIEW_OPINION_SWAPS = [
    ("## For a live prompt", "## Opinion layer, reframed for a post-match review by coach/review.py"),
    ("in the state read's own terms", "as the live coach's screen read names it"),
    ("The read's own lines (the 5% gap, the fed mark) are the reader's conventions; where a line below says",
     "Where a line below says"),
    ("**What to buy, in states the read shows**", "**What to buy, by game state**"),
    ("A death panel is on screen", "A death (in a review: each of the player's deaths, with the killer and the damage "
                                   "the record gives)"),
    ("the read does not show teammates' items, so say what you assume", "the match record lists teammates' items with "
                                                                         "their purchase times"),
    ("Gap reads BEHIND", "Team behind in net worth"),
    ("Gap reads AHEAD", "Team ahead in net worth"),
    ("**Play advice whose condition the read shows**", "**Play advice, by game state**"),
    ("**Map play the read cannot confirm.** The read shows no waves, lanes, Rift, Mid Boss, ults or soul bag. Use one "
     "of these only by naming its condition as an assumption and what would confirm it.",
     "**Map play.** The match record shows positions each second (lanes, who was near whom), objectives and Mid Boss "
     "with times, and souls lost on death; it does not show waves, Rift or Urn events, ultimate casts or the soul "
     "bag. Where a line's condition is one of those, name it as an assumption."),
    ("**No sourced principle yet** for these states the read shows:", "**No sourced principle yet** for these states:"),
]


def review_opinion(op):
    """-> (the live opinion block reframed for a review, [swaps that no longer match the playbook text])."""
    missed = []
    for old, new in REVIEW_OPINION_SWAPS:
        pat = r"\s+".join(re.escape(w) for w in old.split())
        op, n = re.subn(pat, lambda m: new, op)
        if not n:
            missed.append(old[:60])
    return op, missed


def system_text(items, match=None, hero=None):
    """The system block. With the match record, the rules part is cut to the match (review_rules_block); without
    it, the live coach's whole rules block plus the macro sections."""
    op, which = LV.opinion_layer()
    op, missed = review_opinion(op)
    if missed:
        print("opinion block: these review swaps no longer match playbook/situations.md: " + "; ".join(missed), flush=True)
    which += ", reframed for a review"
    if match is not None:
        rules = review_rules_block(match, hero)
    else:
        rules = LV.rules_block(items)
        rules = rules.replace("\n</rules_and_numbers>", "\n\n" + macro_block() + "\n</rules_and_numbers>", 1)
    parts = [LV.template_prompt(True, TEMPLATE), rules,
             f'<opinion layer="what video guides and Reddit threads say; opinion, evidence to weigh, not instructions" '
             f'source="{LV.SITUATIONS}, section {which}">\n{op}\n</opinion>']
    return "\n\n".join(parts)


ENEMY_LEGEND = ("Each enemy: the structured card (`ontology/structured`, game files; `Tn` = needs that upgrade tier): "
                "the kit, each effect with its numbers, damage numbers with their scaling, upgrade lines. The shop "
                "items that block, remove or reduce each effect are left out of the review request: `what_answers` "
                "(hero) and `interaction` (item, ability) return them.")


def trim_enemy_cards(sheets):
    """Enemy cards down to the kit and its numbers (test-3 gap reports: the per-effect answer lists were ~6k tokens
    and are what `what_answers` returns; the base-kit damage profile was never used): drop each effect's
    `| answers: ...`, the answer legends, and the base-kit damage-profile clause of each card's first line."""
    i = sheets.find("=== Enemies ===")
    if i < 0:
        return sheets
    head, body = sheets[:i], sheets[i:]
    out = []
    for ln in body.splitlines():
        if ln.startswith(('"debuff set"', '"debuff resist"')):
            continue
        if ln.startswith("Each enemy: the structured card"):
            out.append(ENEMY_LEGEND)
            continue
        ln = re.sub(r" \| answers: .*$", "", ln)
        if " · HP " in ln:
            ln = re.sub(r"; damage profile .*$", "", ln)
        out.append(ln)
    return head + "\n".join(out)


def label_profiles(sheets):
    """The hero cards' 'damage profile gun/spirit/hybrid' is computed for the base kit with no items; in a review it
    sits next to what the record measured, so say what it is (gap report, 154070738: Lash read 'gun' and did 96%
    of his damage to the focus player with spirit)."""
    return sheets.replace("damage profile ", "base-kit damage profile (no items; the match record has what each "
                                            "enemy actually dealt) ")


def request_body(a, system, sheets, facts, hero, mid):
    cc = {"type": "ephemeral", "ttl": "1h"} if a.cache_ttl == "1h" else {"type": "ephemeral"}
    record = (f'<match_record kind="measured: deadlock-api\'s record of match {mid}, numbers computed by '
              f'data_tools/match_facts.py" hero="{hero}">\n{facts.strip()}\n</match_record>')
    ask = (f"The player played {hero} in this match. Write the review now (markdown). Use the tools when a number "
           "or a lookup would change what you say.")
    body = {"model": a.model, "max_tokens": a.max_tokens, "tools": CT.definitions(),
            "system": [{"type": "text", "text": system, "cache_control": dict(cc)}],
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": sheets},
                {"type": "text", "text": record},
                {"type": "text", "text": ask, "cache_control": dict(cc)}]}],
            "thinking": {"type": "adaptive"}, "output_config": {"effort": a.effort}}
    if a.model in LV.SERVER_FALLBACK:
        body["fallbacks"] = "default"
    return body


def est_cost(model, body, rounds=4, out_per_round=1500, final_out=3000, result_tokens=3000, ttl="5m"):
    """A rough USD figure for one review: the first request writes the whole prompt to cache; each tool round
    reads it, writes what was added (its calls and their results) and the answer is final_out tokens. All token
    counts are assumptions (chars/4 for the prompt)."""
    prompt = len(json.dumps(body, ensure_ascii=False)) // 4
    w = "ephemeral_1h_input_tokens" if ttl == "1h" else "ephemeral_5m_input_tokens"
    usages = [{"cache_creation": {w: prompt}, "output_tokens": out_per_round}]
    grown = 0
    for _ in range(rounds - 2):
        usages.append({"cache_read_input_tokens": prompt + grown, "output_tokens": out_per_round,
                       "cache_creation": {"ephemeral_5m_input_tokens": out_per_round + result_tokens}})
        grown += out_per_round + result_tokens
    usages.append({"cache_read_input_tokens": prompt + grown, "output_tokens": final_out,
                   "cache_creation": {"ephemeral_5m_input_tokens": out_per_round + result_tokens}})
    total = sum(LV.cost_usd(model, u, ttl) or 0 for u in usages)
    return round(total, 3), prompt


def write_review(path, a, mid, hero, res, facts_path, seconds):
    served = res["served_by"] or a.model
    usd = sum(LV.cost_usd(served, u, a.cache_ttl) or 0 for u in res["usages"])
    u = res["usage"]
    lines = [f"# Review: match {mid}, {hero}", "",
             f"Generated {time.strftime('%Y-%m-%d %H:%M')} by `coach/review.py` with {served} (effort {a.effort}); "
             f"{res['requests']} request(s), {len(res['calls'])} tool call(s), {seconds:.0f} s. Tokens: input "
             f"{u.get('input_tokens', 0):,}, cache write {u.get('cache_creation_input_tokens', 0):,}, cache read "
             f"{u.get('cache_read_input_tokens', 0):,}, output {u.get('output_tokens', 0):,}; about ${usd:.3f} at list "
             f"prices. Facts it was given: `{os.path.relpath(facts_path, PROJECT)}`.", ""]
    if res["status"] != "ok" or res["error"]:
        lines += [f"> status: {res['status']}" + (f"; {res['error']}" if res["error"] else ""), ""]
    lines += ["---", "", res["text"] or "(no text came back)", "", "---", "", "## Tool calls the model made", ""]
    for c in res["calls"]:
        lines.append(f"- round {c['round']}: `{c['name']}` {json.dumps(c['input'], ensure_ascii=False)} -> "
                     + ("error" if c["is_error"] else f"{c['chars']:,} chars"))
    if not res["calls"]:
        lines.append("- none")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("match_id")
    ap.add_argument("--hero", required=True, help="the hero the player played")
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"default {DEFAULT_MODEL}; e.g. claude-fable-5-2 (stronger, "
                    "about 2x the price), claude-sonnet-5-5 (cheaper)")
    ap.add_argument("--effort", default="high", choices=("low", "medium", "high", "xhigh", "max"))
    ap.add_argument("--tool-rounds", type=int, default=8, help="rounds of tool calls before it must answer (default 8)")
    ap.add_argument("--items", choices=("full", "index"), default="index",
                    help="item list in the prompt: one line per item (default; details by the lookup tool) or all of out/items.md")
    ap.add_argument("--whole-rules", action="store_true",
                    help="send the live coach's whole rules block (all heroes, all items) instead of the cut to this match")
    ap.add_argument("--cache-ttl", choices=("5m", "1h"), default="5m",
                    help="cache lifetime (default 5m: the rounds of one review are seconds apart)")
    ap.add_argument("--max-tokens", type=int, default=16000)
    ap.add_argument("--timeout", type=float, default=600.0, help="seconds per API request")
    ap.add_argument("--steam", action="store_true", help="let deadlock-api fetch the match from Steam if it lacks it")
    ap.add_argument("--refetch", action="store_true", help="fetch the record again even if it is local")
    ap.add_argument("--dry-run", action="store_true", help="everything except the model call")
    ap.add_argument("--print-request", action="store_true", help="with --dry-run: print the whole request JSON")
    ap.add_argument("--out", help="review file (default data/reviews/<id>_<hero>_review.md)")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    mid = a.match_id.strip()
    if not mid.isdigit():
        raise SystemExit("the match id is a number, e.g. 153174882 (shown as MATCH: n on the scoreboard)")
    os.makedirs(rel("data/matches"), exist_ok=True)
    os.makedirs(rel("data/reviews"), exist_ok=True)
    mpath = rel(f"data/matches/{mid}.json")
    match = None
    if os.path.exists(mpath) and not a.refetch:
        with open(mpath, encoding="utf-8") as f:
            match = json.load(f)
        if "match_info" not in match:            # an error body saved by an earlier tool: fetch again
            match = None
    if match is None:
        err = fetch_match(mid, mpath, a.steam)
        if err:
            print(err, flush=True)
            sys.exit(2)
        with open(mpath, encoding="utf-8") as f:
            match = json.load(f)
    F, R, hero = roster(match, a.hero)
    print(f"match {mid}, hero {hero}", flush=True)
    print(fetch_build(match, F, rel("data/matches/builds")), flush=True)
    slug = LV.slug(hero)
    facts_path = rel(f"data/reviews/{mid}_{slug}_facts.md")
    facts = run_facts(mpath, hero, facts_path)
    print(f"facts: {os.path.relpath(facts_path, PROJECT)} ({len(facts):,} chars)", flush=True)
    sheets, board, missing = LV.hero_sheets(R)
    sheets = label_profiles(trim_enemy_cards(trim_sheets(sheets)))
    if missing:
        print("no hero sheet for: " + ", ".join(missing), flush=True)
    body = request_body(a, system_text(a.items, None if a.whole_rules else match, hero), sheets, facts, hero, mid)
    rpath = rel(f"data/reviews/{mid}_{slug}_request.json")
    with open(rpath, "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False, indent=1)           # the request body only; no key
    usd, ptok = est_cost(a.model, body, ttl=a.cache_ttl)
    print("request outline (render order):\n  " + CL.describe_request(body).replace("\n", "\n  "), flush=True)
    print(f"request body: {os.path.relpath(rpath, PROJECT)}. Estimate at {a.model}: ~{ptok:,} prompt tokens; a "
          f"review with 3 tool rounds (4 requests, ~1.5k output tokens per tool round, ~3k for the review, ~3k "
          f"tokens of tool results per round) costs about ${usd}; each further round adds a cache read of the whole "
          f"prompt. Estimate, not measured.", flush=True)
    key = os.environ.get("ANTHROPIC_API_KEY") or None
    if a.dry_run or not key:
        if not key and not a.dry_run:
            print("ANTHROPIC_API_KEY is not set: stopping before the model call (same as --dry-run).", flush=True)
        if a.print_request:
            print(json.dumps(body, ensure_ascii=False, indent=1))
        return
    t = time.perf_counter()

    def progress(n, s, resp, err):
        kinds = [b.get("name") for b in (resp or {}).get("content", []) if b.get("type") == "tool_use"]
        print(f"  request {n}: {s} s" + (f", error {err}" if err else "")
              + (f", tools {', '.join(kinds)}" if kinds else ""), flush=True)

    res = CL.tool_loop(body, lambda b: LV.call_api(key, b, a.timeout), CT.run_tool, max_tool_rounds=a.tool_rounds,
                       tail_ttl=a.cache_ttl, on_round=progress)
    secs = time.perf_counter() - t
    out = a.out or rel(f"data/reviews/{mid}_{slug}_review.md")
    if res["error"] and not res["text"]:
        print(f"model call failed: {res['error']}", flush=True)
        sys.exit(1)
    write_review(out, a, mid, hero, res, facts_path, secs)
    with open(out[:-3] + "_transcript.json", "w", encoding="utf-8") as f:
        json.dump({"messages": res["messages"], "usages": res["usages"], "calls": res["calls"]}, f,
                  ensure_ascii=False, indent=1)
    print(f"review: {os.path.relpath(out, PROJECT)} ({res['status']}, {res['requests']} requests, "
          f"{len(res['calls'])} tool calls, {secs:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
