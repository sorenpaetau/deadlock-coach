"""Live coach loop: press Tab in the game, read a short suggestion on a second screen.

    python live/coach_live.py --hero Celeste                       # watch data/screens for new tab_*.png
    python live/coach_live.py --hero Celeste --dry-run             # everything except the model call
    python live/coach_live.py --hero Celeste --replay F1.png F2.png --dry-run
    python live/coach_live.py --hero Celeste --buy-request data/screens/match2/shop_204853_065.png \
        --history data/screens/match2/readings          # print the buy request for one saved shop frame

A Tab frame (tab_*.png) gives the state request. A shop frame (shop_*.png, taken just after B) gives the buy
request: the buy-moment block (live/buy_moment.py: the loaded build in its order with owned marks, souls in hand,
slots, enemy items new since the previous shop moment) + the build author's notes when the build file is on disk
+ the state read of the latest Tab frame, labelled with its age; the rest of the request is the same.

Per frame: live/read_frame.py (one screenshot -> reading JSON) -> live/state_read.py (reading + earlier readings
of the same match -> state read) -> one Anthropic Messages API call -> publish data/live/latest.json and append
to data/live/session_<match_id>.jsonl. The hub's Live tab (hub/server.py, /api/live) shows latest.json.

Prompt (coach/snapshot_prompt.md is the template; its prompt block is read at start):
  tools   = coach/tools.py definitions (calculator, ability_numbers, lookup, what_answers, interaction, opinion)
  system  = instructions + rules pages + out/items.md (or its one-line index, --items index) + the opinion layer
                                                                                 (cache breakpoint 1: tools+system)
  user    = hero block (same all match)                                          (cache breakpoint 2)
              your whole sheet (ontology/heroes/); teammates one line each, with what they give allies;
              per enemy the compact card from ontology/structured/query.py, damage numbers and upgrade lines,
              each enemy-facing effect with its shop answers (answers_for_hero), the sheet's damage profile
            + enemy items in play (structured item cards, de-duplicated, at most 25 lines)
            + the state read (both change every press)
Then a tool loop (coach/loop.py): the model may call tools for up to --tool-rounds rounds (default 2), then
answers; --tool-rounds 0 sends no tools (the earlier single call).
The API key is read only from the ANTHROPIC_API_KEY environment variable; it is never printed or written.
Without it the script says so once and runs as --dry-run. The only network call is to api.anthropic.com.

The script itself uses the standard library only; the frame reader it imports needs pillow, numpy and the
winrt OCR packages, as before.
"""
import argparse
import glob
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
if PROJECT not in sys.path:
    sys.path.insert(1, PROJECT)
from coach import tools as CT          # noqa: E402  (coach/tools.py, coach/loop.py)
from coach import loop as CL           # noqa: E402

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2026-10-21"
FALLBACK_BETA = "server-side-fallback-2026-07-01"
DEFAULT_MODEL = "claude-sonnet-5-5"
MODELS = ("claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5", "claude-fable-5-2")
# USD per million tokens: input, output, cache read (from the claude-api skill's model table, cached 2026-11-03).
# Cache writes are billed at 1.25x input (5-minute TTL) or 2x input (1-hour TTL).
PRICES = {
    "claude-sonnet-5-5": (2.00, 10.00, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),      # cache-read price not listed in the skill: 0.1x input assumed
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-fable-5-2": (8.00, 40.00, 0.20),
}
SERVER_FALLBACK = {"claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"}   # Haiku 5.5 has none

RULES_PAGES = [  # coach/snapshot_prompt.md "Always" list (healing page always loaded so the cached prefix is stable)
    "ontology/mechanics/economy_and_slots.md",
    "ontology/mechanics/damage_and_stacking.md",
    "ontology/mechanics/removal_and_immunity.md",
    "ontology/mechanics/healing_and_antiheal.md",
]
ITEMS = "out/items.md"
STRUCTURED = "ontology/structured"
SITUATIONS = "playbook/situations.md"
TEMPLATE = "coach/snapshot_prompt.md"

LIVE_ADDENDUM = """LIVE MODE (this overrides the template above where they differ):
- Output only the four labelled parts, each starting on its own line exactly as **Read**:, **Buy**:, **Play**:,
  **Can't see**: . Nothing before or after them, no "Working notes". At most 110 words in total.
{tools_line}
- The hero block in the user message covers the heroes on the board: the player's whole sheet (marked you),
  one line per teammate with what it gives allies, and a card per enemy with each effect's shop answers.
  The enemy items in play (actives and effects on enemies) sit next to the state read."""
TOOLS_LINE = """- The player is waiting in a match: each tool round costs them seconds. Answer straight away when the item list,
  the cards and the state read settle it; call tools (several in one round if you need several) only when a
  number or a lookup would change the pick. Tool rounds are capped; a note says when none are left."""
NO_TOOLS_LINE = """- No tools and no calculator output in this mode; the numbers in the state read (spend, steps, max HP / EHP,
  souls in hand against tier prices) are the arithmetic you have. Item prices and stats are in the item list."""
ITEMS_HEAD = {"full": f"=== {ITEMS} (every shop item; Enhanced / Corrupted lines are deltas) ===",
              "index": f"=== {ITEMS}, one line per item (the `lookup` tool gives the full entry) ==="}


# ------------------------------------------------------------------ small helpers
def rel(p):
    return os.path.join(PROJECT, p.replace("/", os.sep))


def read_text(p):
    with open(rel(p), encoding="utf-8") as f:
        return f.read()


def now_iso():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def est_tokens(chars):
    return round(chars / 4)


def slug(hero):
    return re.sub(r"[^a-z0-9]+", "-", (hero or "").rstrip("?").lower()).strip("-")


def edits(a, b):
    """Levenshtein distance (match ids are OCR'd and lose or swap digits)."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def write_json_atomic(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    for _ in range(20):                      # Windows: the hub may have the file open for a moment
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.05)
    os.replace(tmp, path)


# ------------------------------------------------------------------ static context (cached)
def template_prompt(tools=True, path=TEMPLATE):
    """The prompt block of a template (coach/snapshot_prompt.md), without its placeholder lines and the
    Working-notes part; without tools, also without the paragraph about tools ("You have tools...")."""
    md = read_text(path)
    m = re.search(r"## The prompt\s*```\n(.*?)\n```", md, re.S)
    if not m:
        raise SystemExit(f"{path}: prompt block not found")
    paras = re.split(r"\n\s*\n", m.group(1))
    keep = []
    for p in paras:
        if p.lstrip().startswith("Then, under a"):
            continue
        if not tools and p.lstrip().startswith("You have tools"):
            continue
        lines = [ln for ln in p.splitlines() if not re.search(r"\{[^}]+\}", ln)
                 and not re.match(r"\s*</?(rules_and_numbers|opinion|state_read)\b", ln)]
        if lines:
            keep.append("\n".join(lines))
    return "\n\n".join(keep)


def md_section(text, title_re):
    """Body of the first '## ' section whose heading matches title_re, up to the next '## '."""
    m = re.search(r"^## (" + title_re + r")[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return (m.group(0).strip() if m else None)


def opinion_layer():
    text = read_text(SITUATIONS)
    sec = md_section(text, r"For a live prompt")
    which = "For a live prompt"
    if not sec:
        sec = md_section(text, r"1\. The most repeated ideas")
        which = "1. The most repeated ideas"
    return sec or "", which


def rules_block(items="full"):
    """<rules_and_numbers>: the four mechanics pages and the item list (whole, or the one-line index)."""
    parts = ["<rules_and_numbers>"]
    for p in RULES_PAGES:
        parts.append(f"=== {p} ===\n{read_text(p).strip()}")
    body = read_text(ITEMS).strip() if items == "full" else CT.item_index()
    parts.append(f"{ITEMS_HEAD[items]}\n{body}")
    parts.append("</rules_and_numbers>")
    return "\n\n".join(parts)


# Buy requests (round 2): the four mechanics pages (~45k chars) and the whole item list (~62k) were mostly unread by
# the test coaches. A buy request gets these sections verbatim instead, the one-line item index, and full entries
# only for the items that bear on this moment; the tools give the rest.
RULES_SECTIONS = [
    ("ontology/mechanics/economy_and_slots.md", ("Tiers and costs", "Investment bonuses")),
]
# round 6: the slot history (the buy block's Slots line states the rule), Damage types and the all-items name index
# went unused in the match-3 tests; `lookup` finds any item by name.
# round 4: the match-3 test coach used none of the healing / removal sections, the stacking rules or the item
# descriptions in the index; those are one tool call away (`interaction`, `lookup`).


def rules_summary():
    parts = ["<rules_and_numbers>",
             "Rule sections, verbatim from the mechanics pages named (the rest of each page, stacking, healing and "
             "anti-heal, removal and immunity, the Dispel Magic removal list, headshots and falloff are behind the "
             "tools: `interaction` (does X remove / block "
             "Y), `what_answers` (shop answers to a hero or effect), `lookup` (full item, hero, ability or effect "
             "entry), `calculator`, `ability_numbers`)."]
    for page, heads in RULES_SECTIONS:
        text = read_text(page)
        got = []
        for h in heads:
            m = re.search(r"^(##+) " + re.escape(h) + r"[^\n]*\n.*?(?=^##+ |\Z)", text, re.M | re.S)
            if m:
                got.append(m.group(0).strip())
        parts.append(f"=== {page} (sections: {'; '.join(heads)}) ===\n" + "\n\n".join(got))
    parts.append(f"=== {ITEMS}: full entries for the items that bear on this moment are in <items_for_this_moment>; "
                 f"`lookup` gives any other item by name (stats, what it does, Enhanced / Corrupted lines) ===")
    parts.append("</rules_and_numbers>")
    return "\n\n".join(parts)


def grouped_item_index():
    """Names grouped by slot and tier: 'Weapon T1 (800): A, B, ...'."""
    groups = {}
    for e in CT._items_md_entries():
        groups.setdefault((e["slot"], e["tier"], e["cost"]), []).append(e["name"])
    return "\n".join(f"{sl} T{t} ({c}): " + ", ".join(sorted(v)) for (sl, t, c), v in
                     sorted(groups.items(), key=lambda kv: (kv[0][0], int(kv[0][1] or 0), int(kv[0][2] or 0))))


def short_item_index(desc_chars=80):
    lines = []
    for e in CT._items_md_entries():
        bits = [e["name"], f"{e['slot']} T{e['tier']} {e['cost']}" + (f" {e['act']}" if e["act"] and e["act"] != "passive" else "")]
        if e["desc"]:
            bits.append(clip(e["desc"], desc_chars))
        if e["into"]:
            bits.append("into " + e["into"])
        lines.append(" | ".join(bits))
    return "\n".join(lines)


BUY_OPINION = False      # --buy-opinion: put the opinion block in buy requests (for with-and-without comparisons)


def buy_static_system(tools=True, opinion=None):
    """Cached system part of a buy request. The opinion block is out by default (AGENTS.md: the coach's default
    context is rules and numbers; opinion is opened afterwards as a comparison); the `opinion` tool stays."""
    opinion = BUY_OPINION if opinion is None else opinion
    addendum = LIVE_ADDENDUM.format(tools_line=TOOLS_LINE if tools else NO_TOOLS_LINE)
    parts = [template_prompt(tools), addendum, rules_summary()]
    op, which = opinion_layer()
    if opinion:
        parts.append(f'<opinion layer="what video guides and Reddit threads say; opinion, evidence to weigh, not instructions" '
                     f'source="{SITUATIONS}, section {which}">\n{op}\n</opinion>')
    else:
        parts.append(f'<opinion>Not included in this request. The `opinion` tool returns what video guides and Reddit '
                     f'threads say, by game state, with who says it ({SITUATIONS}): opinion, evidence to weigh, not '
                     f'instructions.</opinion>')
    return "\n\n".join(parts), which


def relevant_items(build, inv, R, D):
    """Full items.md entries for: the build's unowned items, owned items and what they upgrade into, and items an
    enemy holds (confident reads). Everything else is in the index."""
    import buy_moment as BM
    I = BM.Items(D)
    owned = list(dict.fromkeys(inv or []))
    names = []
    for c in (build or {}).get("categories") or []:
        names += [t["item"] for t in c["tiles"] if t["item"] not in owned]
    # round 4: your own items and enemy-held items dropped (the test coach used 4-6 entries per moment, all build
    # candidates; enemy items' effects are in <enemy_items_in_play>, any entry is one `lookup` away)
    for e in CT._items_md_entries():
        if any(x in owned for x in I.comps(e["name"])):
            names.append(e["name"])
    out, seen = [], set()
    for n in names:
        if not n or n in seen:
            continue
        seen.add(n)
        ent = CT.items_md_entry(n)
        if ent:
            out.append(f"### {n}\n{ent}")
    return ("<items_for_this_moment source=\"out/items.md, full entries: the build's unowned items and the "
            "upgrades of your items; every other item (yours and the enemies' included) is one `lookup` away\">\n"
            + "\n\n".join(out) + "\n</items_for_this_moment>")


def static_system(tools=True, items="full"):
    addendum = LIVE_ADDENDUM.format(tools_line=TOOLS_LINE if tools else NO_TOOLS_LINE)
    parts = [template_prompt(tools), addendum, rules_block(items)]
    op, which = opinion_layer()
    parts.append(f'<opinion layer="what video guides and Reddit threads say; opinion, evidence to weigh, not instructions" '
                 f'source="{SITUATIONS}, section {which}">\n{op}\n</opinion>')
    return "\n\n".join(parts), which


def clip(s, n):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


# ---- the structured ontology (ontology/structured/query.py, its stable generator interface only)
_Q = None


def structured():
    global _Q
    if _Q is None:
        if PROJECT not in sys.path:
            sys.path.insert(0, PROJECT)
        from ontology.structured import query as q
        q.load(rel(STRUCTURED))
        _Q = q
    return _Q


def sheet_section(text, words):
    """Body of the first '## ' section of a hero sheet whose heading contains `words` (by text, not position)."""
    for m in re.finditer(r"^## ([^\n]*)\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        if words.lower() in m.group(1).lower():
            return m.group(2)
    return ""


def md_tables(text):
    """Markdown tables in text -> [[{header: cell}]]."""
    out, cur, head = [], None, None
    for ln in text.splitlines() + [""]:
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if head is None:
                head, cur = cells, []
            elif not all(re.fullmatch(r":?-+:?", c) for c in cells):
                cur.append(dict(zip(head, cells)))
        elif head is not None:
            out.append(cur)
            head, cur = None, None
    return out


def damage_profile(text):
    """The sheet's damage-profile label plus the 'mid' row of its two tables (gun vs ability rotation, and what
    +10 spirit power / +10% weapon damage add). Columns are found by header text."""
    sec = sheet_section(text, "damage profile")
    lab = re.search(r"\*\*Label: (\w+)\*\* \(([^)]*)\)", sec)
    line = f"damage profile {lab.group(1)} ({lab.group(2)})" if lab else "damage profile not on the sheet"
    mid = [r for t in md_tables(sec) for r in t if r.get("point") == "mid"]
    a = next((r for r in mid if "gun 10 s" in r), None)
    b = next((r for r in mid if "+10 SP: rotation" in r), None)
    if a:
        line += (f"; at mid ({a.get('souls', '?')} souls, tiers {a.get('tiers', '?')}, no items): gun {a['gun 10 s']} "
                 f"per 10 s vs ability rotation {a.get('ability rotation', '?')} (rotation share "
                 f"{a.get('rotation share', '?')}, {a.get('share without ultimate', '?')} without the ult)")
    if b:
        line += (f"; +10 spirit power adds {b.get('+10 SP: rotation', '?')} to the rotation, +10% weapon damage "
                 f"adds {b.get('+10% weapon: gun 10 s', '?')} to the gun")
    return line


CITE = re.compile(r"\s*\[(?:file|text|wiki|calc|inferred)[^\]]*\]")
DMG_KEY = re.compile(r"Damage|DPS")
NOT_DMG = re.compile(r"Pct|Percent|Threshold|Radius|Range|Reduction|Resist|Amp|Duration")


def ability_extras(full, hero):
    """From the full hero card: per ability name, the damage numbers with their scaling and the upgrade lines
    (stat-key parentheses and citations dropped)."""
    out, cur = {}, None
    for ln in full.splitlines():
        ln = CITE.sub("", ln).rstrip()
        h = re.match(re.escape(hero) + r" (?:\d|ult) / (.+?)(?: · .*)?$", ln)
        if h:
            cur = out.setdefault(h.group(1).strip(), {"dmg": [], "up": []})
            continue
        if cur is None:
            continue
        d = re.match(r"\s+(\w+) \(base ([^)]+)\) scales with (.+?) x ([-\d.]+)$", ln)
        if d and DMG_KEY.search(d.group(1)) and not NOT_DMG.search(d.group(1)):
            cur["dmg"].append(f"{d.group(1)} {d.group(2)} (+{d.group(4)} x {d.group(3)})")
        u = re.match(r"\s+(T\d) upgrade: (.*)$", ln)
        if u:
            txt = re.sub(r"\s*\((?:[A-Za-z]+ [-+][^,()]*,? ?)+\)$", "", u.group(2)).replace(" .", ".")
            cur["up"].append(f"{u.group(1)} {clip(txt, 90)}")
    return out


# Answers that a general rule gives to (nearly) every enemy debuff. Only a grouping for display: each effect's
# own answer list is checked, and a member it lacks is named ("debuff set minus X").
DEBUFF_SET = (("Dispel Magic", "removes"), ("Divine Barrier", "removes"), ("Cheat Death", "removes"),
              ("Counterspell", "blocks"), ("Unstoppable", "blocks"))
MODE_TAG = {"confirmed": "", "confirmed (wiki)": "wiki", "by rule": "rule", "inferred": "inferred",
            "gets through (wiki)": "wiki: gets through", "not removed (wiki)": "wiki: not removed"}


def parse_answers(rows):
    """answers_for_hero_rows -> ({(ability, compact effect line): [answer dict]}, legend facts). The rows are
    data (query.py's public rows API); nothing here parses answer text."""
    out, legend, resist = {}, {}, []
    for r in rows:
        cur = out.setdefault((r["ability"], r["fact"]), [])
        if r["how"] == "no shop answer":
            continue
        if r["group"] == "debuff_resist":
            if not any(a["kind"] == "debuff_resist" for a in cur):
                cur.append({"kind": "debuff_resist"})
            amt = "" if r["magnitude"] is None else f" {r['magnitude']:g}{r['unit'] or ''}"
            resist.append(f"{r['answer']}{amt}")
            continue
        part = r["part"] if r["part"] in ("active", "passive") else ""
        ans = {"kind": "item", "item": r["answer"], "verb": r["predicate"], "mode": r["how"], "act": part,
               "cost": bool(r["holder_cost"]), "note": r["note"] or ""}
        if r["holder_cost"]:
            legend.setdefault("costs", {}).setdefault(r["answer"], "; ".join(r["holder_cost"]))
        cur.append(ans)
    if resist:
        legend["debuff_resist"] = ", ".join(dict.fromkeys(resist))
    return out, legend


def render_answers(ans):
    """One effect's answers in one line: the items outside the debuff set first, then the set (with any member
    that is confirmed more strongly than by rule, and any member it lacks)."""
    items = [a for a in ans if a["kind"] == "item"]
    std = {(i, v) for i, v in DEBUFF_SET}
    have = {(a["item"], a["verb"]) for a in items}
    in_set = [p for p in DEBUFF_SET if p in have]
    use_set = len(in_set) >= 3
    bits, seen = [], set()
    for a in items:
        key = (a["item"], a["verb"])
        if key in seen:
            continue
        seen.add(key)
        if use_set and key in std and a["mode"] == "by rule" and not a["note"]:
            continue
        # A wiki row with two halves (Metal Skin blocks Fixation's bullet bonus; the stacks still land) is one
        # answer whose note carries the second half (query.py scopes wiki rows to one effect).
        verb = a["verb"].replace("does_not_", "does not ").replace("_", " ")
        tags = [t for t in (a["act"] if not (use_set and key in std) else "", MODE_TAG.get(a["mode"], a["mode"]),
                            a["note"], "holder cost" if a["cost"] and a["item"] != "Cheat Death" else "") if t]
        bits.append(f"{a['item']} {verb}" + (f" ({', '.join(tags)})" if tags else ""))
    if use_set:
        lacks = [i for i, v in DEBUFF_SET if (i, v) not in have]
        bits.append("debuff set" + (" minus " + ", ".join(lacks) if lacks else ""))
    if any(a["kind"] == "debuff_resist" for a in ans):
        bits.append("debuff resist")
    return "; ".join(bits) if bits else "no shop answer listed"


def enemy_card(q, hero, sheet_text, legend, answers_on=True):
    """Compact structured card + damage numbers + upgrade lines, each enemy-facing effect with its answers
    (answers_on=False: without the answers, which `what_answers` gives)."""
    compact = q.hero_card(hero, compact=True).splitlines()
    extras = ability_extras(q.hero_card(hero), hero)
    answers, leg = parse_answers(q.answers_for_hero_rows(hero))
    for k, v in leg.items():
        if k == "costs":
            legend.setdefault("costs", {}).update(v)
        else:
            legend[k] = v
    lines = [compact[0] + (f"; {damage_profile(sheet_text)}" if sheet_text else "")]
    used, ab = set(), None

    def close(name):
        ex = extras.get(name or "")
        if ex and ex["dmg"]:
            lines.append("  damage: " + "; ".join(ex["dmg"]))
        if ex and ex["up"]:
            lines.append("  upgrades: " + "; ".join(ex["up"]))

    for ln in compact[1:]:
        # ability line: "n Name (cd ..) — plain-language summary"; the summary is kept on the card
        h = re.match(r"(?:\d|ult) (.+?)(?: \((.*)\))?$", ln.split(" — ", 1)[0])
        if h and not ln.startswith(" "):
            close(ab)
            ab = h.group(1).strip()
            lines.append(ln)
            continue
        eff = ln.strip()
        key = (ab, eff)
        if key in answers and answers_on:
            used.add(key)
            lines.append(f"{ln} | answers: {render_answers(answers[key])}")
        else:
            lines.append(ln)
    close(ab)
    for key, ans in answers.items():          # an answered effect the compact card words differently
        if key not in used and answers_on:
            lines.append(f"  ({key[0]}) {key[1]} | answers: {render_answers(ans)}")
    return "\n".join(lines)


def legend_text(legend):
    costs = legend.get("costs", {})
    cd = costs.get("Cheat Death")
    out = ["Each enemy: the structured card (`ontology/structured`, game files; `Tn` = needs that upgrade tier),"
           " damage numbers with their scaling, upgrade lines, and after `| answers:` the shop items that block,"
           " remove or reduce that effect. No tag = the game text names it; (wiki) = a wiki row names this pair;"
           " (rule) = only a general rule covers it, a likely but unproven answer; (inferred) = linked through a stat.",
           "\"debuff set\" = the answers a general rule gives to an enemy debuff: Dispel Magic removes (active, not"
           " ultimates; it cannot be cast while stunned or asleep), Divine Barrier removes (active, on an ally or"
           " self), Cheat Death removes (passive, on the death save" + (f"; the holder then takes {cd}" if cd else "")
           + "), Counterspell blocks (passive), Unstoppable blocks (active). \"minus X\" = X is not an answer here.",
           ]
    if legend.get("debuff_resist"):
        out.append(f"\"debuff resist\" = by rule, debuff resist shortens it: {legend['debuff_resist']}.")
    return "\n".join(out)


def teammate_line(q, hero, sheet_text, table):
    names = []
    for ln in q.hero_card(hero, compact=True).splitlines()[1:]:
        h = re.match(r"(\d|ult) (.+?)(?: \(.*\))?$", ln.split(" — ", 1)[0])
        if h and not ln.startswith(" "):
            names.append(("ult " if h.group(1) == "ult" else "") + h.group(2))
    lab = re.search(r"\*\*Label: (\w+)\*\*", sheet_section(sheet_text, "damage profile"))
    gives = []
    for r in table:
        if r["source"] == hero and "ally" in r["target"]:
            unit = r["unit"] if r["unit"] in ("%", "") else " " + r["unit"]
            mag = "" if r["magnitude"] is None else f" {r['magnitude']:g}{unit}"
            dur = "" if r["duration"] is None else f" {r['duration']:g}s"
            cond = f" ({r['condition']})" if r["condition"] else ""
            tier = f"T{r['tier']} " if r["tier"] else ""
            gives.append(f"{r['ability']} {tier}{r['effect']}{mag}{dur} -> {r['target']}{cond}")
    line = f"{lab.group(1) if lab else '?'}; abilities: {', '.join(names)}"
    return line + ("; gives allies: " + "; ".join(gives) if gives else "; gives allies: nothing in the files")


def drop_section(text, words):
    """The sheet without its '## ' section whose heading contains `words`."""
    return re.sub(r"^## [^\n]*" + re.escape(words) + r"[^\n]*\n.*?(?=^## |\Z)", "", text, flags=re.M | re.S | re.I)


def enemy_line(q, hero, sheet_text):
    """One line for an enemy without a full card in a buy request: damage label and ability names."""
    names = []
    for ln in q.hero_card(hero, compact=True).splitlines()[1:]:
        h = re.match(r"(\d|ult) (.+?)(?: \(.*\))?$", ln.split(" — ", 1)[0])
        if h and not ln.startswith(" "):
            names.append(("ult " if h.group(1) == "ult" else "") + h.group(2))
    lab = re.search(r"\*\*Label: (\w+)\*\*", sheet_section(sheet_text, "damage profile"))
    return f"{lab.group(1) if lab else '?'}; abilities: {', '.join(names)}"


def hero_sheets(R, answers_on=True, full_enemies=None):
    """Per-match hero block: your whole sheet, one line per teammate (with what it gives allies), a structured
    card per enemy. Sorted, so the block is identical for every press of a match and stays cached.
    `full_enemies` (buy requests): only these enemies get the full card, the rest one line each."""
    q = structured()
    table = q.effects_table()
    rows = R.get("players") or []
    you = [r for r in rows if r.get("you")]
    ours = sorted({r["hero"].rstrip("?") for r in rows if r["team"] == "ours" and not r.get("you")})
    enemy = sorted({r["hero"].rstrip("?") for r in rows if r["team"] == "enemy"})
    order = [(you[0]["hero"].rstrip("?"), "you")] if you else []
    order += [(h, "teammate") for h in ours] + [(h, "enemy") for h in enemy]
    full, mates, foes, missing, legend, short = [], [], [], [], {}, []
    for h, role in order:
        p = os.path.join(PROJECT, "ontology", "heroes", slug(h) + ".md")
        text = ""
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                text = f.read()
        src = f"ontology/heroes/{slug(h)}.md"
        try:
            if role == "you":
                if not text:
                    raise FileNotFoundError(src)
                if answers_on:
                    full.append(f"=== {h} (you), whole sheet: {src} ===\n{text.strip()}")
                else:
                    # buy requests (round 6): section 3 (damage profile, an [inferred] no-item rotation table) also
                    # goes; the calculator gives the same numbers for the actual build
                    full.append(f"=== {h} (you), sheet without section 3 (damage profile; the calculator has it for "
                                f"your build) and section 4 (effects you apply and the enemy shop answers to them): "
                                f"{src} ===\n"
                                + drop_section(drop_section(text, 'Effects this hero applies'), 'Damage profile').strip())
            elif role == "teammate":
                mates.append(f"- {h}: {teammate_line(q, h, text, table)}")
            elif full_enemies is not None and h not in full_enemies:
                short.append(f"- {h}: {enemy_line(q, h, text)}")
            else:
                foes.append(f"=== {h} (enemy) ===\n{enemy_card(q, h, text, legend, answers_on)}")
        except (ValueError, KeyError, FileNotFoundError):
            missing.append(h)
    parts = full + (["=== Teammates (one line each; \"gives allies\" from the structured files) ===\n"
                     + "\n".join(mates)] if mates else [])
    if foes or short:
        parts.append("=== Enemies ===\n" + (legend_text(legend) if answers_on else
                     "Each enemy: the structured card (`ontology/structured`, game files; `Tn` = needs that upgrade "
                     "tier), damage numbers with their scaling and upgrade lines. The shop answers to each effect are "
                     "one `what_answers` call away."))
    parts += foes
    if short:
        parts.append("=== Other enemies (one line each: not in a death panel read this match and not among the two "
                     "with the most souls; `lookup` gives the full card) ===\n" + "\n".join(short))
    return "<hero_sheets>\n" + "\n\n".join(parts) + "\n</hero_sheets>", [h for h, _ in order], missing


# ---- enemy items in play (uncached: they change during the match)
ITEM_CAP = 25


def enemy_items(q, R):
    """One compact line per distinct enemy item that has an active or applies an effect to enemies, with its
    owners. Passive items show only their enemy-facing lines; actives show all. At most ITEM_CAP lines."""
    owners = {}
    for e in R.get("enemies") or []:
        for its in (e.get("items") or {}).values():
            for n in its:
                owners.setdefault(n, []).append(e["hero"].rstrip("?"))
    rows, unknown = [], []
    for n in sorted(owners):
        try:
            card = q.item_card(n, compact=True).splitlines()
        except (ValueError, KeyError):
            unknown.append(n)
            continue
        head = card[0]                     # "Name (...) — summary of the active", summary only on actives
        active = not re.search(r", passive\b", head.split(" — ", 1)[0])
        effs = [ln.strip() for ln in card[1:]]
        hits = [x for x in effs if "→ enemy" in x]
        if not (active or hits):
            continue
        shown = effs if active else hits
        price = re.search(r"T(\d)", head.split(" — ", 1)[0])
        rank = (0 if active and hits else 1 if hits else 2, -int(price.group(1)) if price else 0, n)
        who = "+".join(sorted(set(owners[n])))
        rows.append((rank, f"- {head} [{who}]: " + ("; ".join(shown) if shown else "no effect lines in the files")))
    rows.sort()
    lines = [r for _, r in rows[:ITEM_CAP]]
    if len(rows) > ITEM_CAP:
        lines.append(f"- {len(rows) - ITEM_CAP} more not shown")
    if unknown:
        lines.append("- not in the structured files: " + ", ".join(unknown))
    head = ("<enemy_items_in_play source=\"ontology/structured item cards; items with an active or an effect on "
            "enemies; passive items show only their enemy-facing lines\">")
    return head + "\n" + "\n".join(lines) + "\n</enemy_items_in_play>"


# ------------------------------------------------------------------ the model call (raw HTTPS, urllib)
def request_body(model, system_text, sheets, state, think, ttl="1h", items="", tools=None, fresh=None):
    # Both breakpoints get the same TTL (a longer TTL may not follow a shorter one; shared/prompt-caching.md).
    # Tools render before system, so breakpoint 1 caches tools + system together.
    cc = {"type": "ephemeral", "ttl": "1h"} if ttl == "1h" else {"type": "ephemeral"}
    if fresh is None:
        fresh = (items + "\n\n" if items else "") + f"<state_read>\n{state}\n</state_read>\n\nWrite the message now."
    body = {"model": model}
    if tools:
        body["tools"] = tools
    body.update({
        "system": [{"type": "text", "text": system_text, "cache_control": dict(cc)}],
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": sheets, "cache_control": dict(cc)},
            {"type": "text", "text": fresh},
        ]}],
    })
    if tools:
        # Breakpoint 3 (5 min): the press's own state, so a tool round re-reads it from cache instead of paying
        # full input again. The loop adds breakpoint 4 on the newest tool results. 1h entries come first.
        body["messages"][0]["content"][1]["cache_control"] = {"type": "ephemeral"}
    if think:
        body["thinking"] = {"type": "adaptive"}
        body["output_config"] = {"effort": "medium"}
        body["max_tokens"] = 8000
    else:
        # Thinking off where the model allows it; Opus 5.5 / Fable 5.2 always think, so effort low + more room.
        # With tools, the tool calls themselves are output tokens: a little more room per request.
        room = 1000 if tools else 600
        if model == "claude-sonnet-5-5":
            body["thinking"] = {"type": "between_tools"}
            body["max_tokens"] = room
        elif model == "claude-haiku-5-5":
            body["thinking"] = {"type": "disabled"}
            body["max_tokens"] = room
        else:
            body["max_tokens"] = 3000
        body["output_config"] = {"effort": "low"}
    if model in SERVER_FALLBACK:
        body["fallbacks"] = "default"
    return body


def call_api(key, body, timeout):
    headers = {"content-type": "application/json", "x-api-key": key, "anthropic-version": API_VERSION}
    if "fallbacks" in body:
        headers["anthropic-beta"] = FALLBACK_BETA
    data = json.dumps(body).encode("utf-8")
    delay = 1.0
    for attempt in range(3):
        req = urllib.request.Request(API_URL, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8")), None
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read().decode("utf-8", "replace")).get("error", {})
            except ValueError:
                err = {}
            msg = f"API error {e.code} {err.get('type', '')}: {err.get('message', e.reason)}"
            if e.code in (429, 500, 502, 503, 529) and attempt < 2:
                ra = e.headers.get("retry-after")
                time.sleep(min(float(ra) if ra and ra.replace(".", "", 1).isdigit() else delay, 10))
                delay *= 2
                continue
            return None, msg
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt < 1:
                time.sleep(delay)
                continue
            return None, f"network error: {getattr(e, 'reason', e)}"
    return None, "API error: retries exhausted"


WRITE_MULT = {"5m": 1.25, "1h": 2.0}   # cache-write price as a multiple of input (shared/prompt-caching.md)


def cost_usd(model, u, ttl="1h"):
    p = PRICES.get(model)
    if not p or not u:
        return None
    i, o, cr = p
    cc = u.get("cache_creation") or {}
    if cc:                                           # per-TTL breakdown when the API returns it
        write = cc.get("ephemeral_5m_input_tokens", 0) * i * 1.25 + cc.get("ephemeral_1h_input_tokens", 0) * i * 2.0
    else:
        write = u.get("cache_creation_input_tokens", 0) * i * WRITE_MULT[ttl]
    return round((u.get("input_tokens", 0) * i + write + u.get("cache_read_input_tokens", 0) * cr
                  + u.get("output_tokens", 0) * o) / 1e6, 5)


def press_costs(model, size, ttl, out_tokens=250, tool_out=150, tool_result_tokens=1500):
    """Rough USD per press from the dry-run sizes: (first press of the session, a press while both cache entries
    are alive, a press after they expired). Equal for the first and the expired case: both rewrite everything.
    `per_tool_round` = what one extra round adds while the cache is warm: the cached prefix read again, the state
    read, the tool call (tool_out tokens, written then re-read as input) and its results (tool_result_tokens, an
    assumption: one or two calls of 3-6k characters) as uncached input."""
    cached = size["system_tokens_est"] + size.get("tools_tokens_est", 0) + size["hero_sheets_tokens_est"]
    st = size["state_tokens_est"]
    if size.get("tools_tokens_est"):
        # with tools the state block is a 5-minute cache write (breakpoint 3), and so are the tool results
        five = {"ephemeral_5m_input_tokens": st}
        one = {"ephemeral_1h_input_tokens": cached} if ttl == "1h" else {"ephemeral_5m_input_tokens": cached + st}
        cold = cost_usd(model, {"output_tokens": out_tokens, "cache_creation": dict(five, **one)
                                if ttl == "1h" else one}, ttl)
        warm = cost_usd(model, {"output_tokens": out_tokens, "cache_read_input_tokens": cached,
                                "cache_creation": five}, ttl)
        extra = cost_usd(model, {"cache_read_input_tokens": cached + st, "output_tokens": tool_out,
                                 "cache_creation": {"ephemeral_5m_input_tokens": tool_out + tool_result_tokens}}, ttl)
    else:
        fresh = {"input_tokens": st, "output_tokens": out_tokens}
        cold = cost_usd(model, dict(fresh, cache_creation_input_tokens=cached), ttl)
        warm = cost_usd(model, dict(fresh, cache_read_input_tokens=cached), ttl)
        extra = None
    return {"first_press": cold, "within_ttl": warm, "after_ttl": cold, "per_tool_round": extra, "ttl": ttl,
            "assumed_output_tokens": out_tokens, "assumed_tool_call_tokens": tool_out,
            "assumed_tool_result_tokens": tool_result_tokens}


def split_parts(text):
    """Pull the four labelled parts out of the message; anything unparsed stays in 'raw'."""
    out = {}
    # "**Read**: ...", "**Read:** ...", "Read: ...", optionally as a list item
    pat = re.compile(r"^[ \t]*(?:[-*][ \t]+)?(?:\*\*)?(Read|Buy|Play|Can.?t see)(?:\*\*)?[ \t]*:(?:\*\*)?[ \t]*",
                     re.I | re.M)
    marks = list(pat.finditer(text))
    for n, m in enumerate(marks):
        end = marks[n + 1].start() if n + 1 < len(marks) else len(text)
        label = m.group(1).lower()
        key = "cant_see" if label.startswith("can") else label
        out[key] = text[m.end():end].strip()
    return out


# ------------------------------------------------------------------ buy moments (shop frames)
def hero_api_id(D, hero):
    try:
        return (D.api_heroes or {}).get(D.find_hero(hero), {}).get("id")
    except SystemExit:
        return None


_DATA = None


def game_data():
    global _DATA
    if _DATA is None:
        import state_read as SR
        _DATA = SR.C.Data(SR.C.DEFAULT_DATA, SR.C.DEFAULT_API)
    return _DATA


def fold_tab_memory(st, rec, hero):
    """A Tab reading (after match_state.update) into the buy memory: clock offsets, ability tiers, slots, deaths,
    death panels, readable item lists. Never stops the coach."""
    import buy_memory as BMM
    try:
        BMM.fold_tab(st, rec, hero, game_data())
    except Exception as e:
        print(f"{rec.get('file')}: buy memory skipped: {type(e).__name__}: {e}", flush=True)


def buy_request_parts(rec, st, hero, history, last_tab=None):
    """Shop reading + match memory (changed in place) -> (fresh text of the buy request, info). The state read
    comes from the latest Tab reading captured before this frame (last_tab, else searched in `history`). Every
    game time shown is the memory's clock model (capture time - median offset of the last Tab reads)."""
    import buy_moment as BM
    import buy_memory as BMM
    import state_read as SR
    cap = MS_cap(rec)
    tab = None
    if last_tab and os.path.exists(last_tab):
        tab = (None, last_tab, json.load(open(last_tab, encoding="utf-8")))
    elif history and cap is not None:
        tab = BM.latest_tab(history, cap, hero)
    if tab and not BMM.B(st)["clock_offs"] and history:
        # no Tab frame folded into this memory yet (a fresh offline run): take the offsets from the history folder
        for f in glob.glob(os.path.join(history, "tab_*.json")):
            try:
                BMM.note_clock(st, json.load(open(f, encoding="utf-8")))
            except (OSError, ValueError):
                pass
    clock, n = BMM.game_time(st, rec)
    D = game_data()
    R, state, notes = None, None, []
    clock_note = (f"no clock on the shop screen: capture time minus the median (capture - clock) of the last {n} "
                  f"Tab read(s)" if clock is not None else "no Tab read yet in this match: game time unknown")
    if tab:
        SR.CLOCK_AT = (lambda d: BMM.game_time(st, d)[0])
        try:
            R, D = SR.build(tab[1], hero, [], history)
            state = SR.render(R, D)
        finally:
            SR.CLOCK_AT = None
        # the Tab read's own slots and souls-in-hand lines are older than the shop's HUD: leave them to buy_moment
        # and its own-item list is older than the shop HUD read in <buy_moment>: dropped (round 4: the coach was
        # reading two lists of its own items)
        state = "\n".join(ln for ln in state.splitlines() if not re.match(r"\s+(Slots|Souls in hand|Items \()", ln))
        state = trim_state_for_buy(state)
        tab_t, _ = BMM.game_time(st, tab[2])
        ago = f"{int(clock - tab_t)} s" if clock is not None and tab_t is not None else "an unknown time"
        tab_note = (f"The state_read block below is the last Tab read ({tab[2].get('file')}, game time {BM.mmss(tab_t)}, "
                    f"{ago} before this shop frame). This shop read is newer for your own souls, items and slots; "
                    f"the lines above carry their own read times.")
    else:
        tab_note = "No Tab read yet in this match: no enemy or soul-gap state."
        state = "(no Tab read yet)"
    BMM.fold_slots(st, rec, clock)            # the HUD under the shop is the player's own
    notes += BM.fold_shop(st, rec, clock)
    block, snap, inv = BM.render(rec, st, R, D, clock, clock_note, tab_note, hero)
    if tab and state:
        state = own_items_since(state, tab[2], hero, inv, BM.Items(D))
    BM.moment(st, rec, R, clock, snap, inv)
    build = BM.settled_build(st["shop"])
    I = BM.Items(D)
    owned = set(inv) | {c for x in inv for c in I.comps(x)}
    notes_text, binfo = BM.author_notes(build, hero_api_id(D, hero), owned)
    text = (f"<buy_moment>\n{block}\n</buy_moment>\n\n" + (notes_text + "\n\n" if notes_text else "")
            + f"<state_read>\n{state}\n</state_read>\n\n"
            "The player is at the shop now. Write the message now.")
    # full enemy cards: the attackers of the last two death panels read, and the two enemies with the most souls
    full = set()
    for pn in BMM.B(st)["panels"][-2:]:
        full |= set((pn.get("summary") or {}).get("attackers") or [])
    rich = sorted((p for p in (R or {}).get("players") or [] if p.get("team") == "enemy" and p.get("souls")),
                  key=lambda p: -p["souls"])[:2]
    full |= {p["hero"].rstrip("?") for p in rich}
    return text, {"R": R, "clock": BM.mmss(clock), "block": block, "notes": notes, "build_file": binfo,
                  "inv": inv, "build": build, "full_enemies": full}


def own_items_since(state, tab_rd, hero, inv, I):
    """Round 7: the state read's 'You' section is built from the older Tab read. Items held then and gone at this
    shop read without an upgrade holding them (sold) are taken out of its conditional-effects list, and the
    section says so."""
    me = next((p for p in tab_rd.get("players") or [] if ((p.get("hero") or {}).get("value") or "").lower()
               == (hero or "").lower()), None)
    then = [x for x in ((me or {}).get("items") or {}).get("value") or [] if x and x != "?hidden"]
    holds = set(inv) | {c for x in inv for c in I.comps(x)}
    gone = [x for x in dict.fromkeys(then) if x not in holds]
    if not gone or not inv:
        return state
    out = []
    for ln in state.splitlines():
        m = re.match(r"(\s+Calculator .*conditional effects not modelled: )(.*)$", ln)
        if m:
            keep = [x.strip() for x in m.group(2).split(",") if x.strip() not in gone]
            ln = m.group(1) + (", ".join(keep) or "none")
        out.append(ln)
        if ln.startswith("You ("):
            out.append(f"  Not held any more at this shop read (sold; the numbers in this section still count them): "
                       f"{', '.join(gone)}")
    return "\n".join(out)


def trim_state_for_buy(state):
    """Round 6: inside a buy request the state read drops what the buy block already has: the souls ranking (the
    block lists each enemy's souls with the FED / POOR marks) and the per-enemy item lists under 'Enemy builds'
    (the block lists every enemy's items with read times); spend shares and steps stay."""
    out, skip = [], False
    for ln in state.splitlines():
        if ln.startswith("Souls ranking"):
            skip = True
            out.append("Souls ranking: left out here (each enemy's souls and FED / POOR marks are in the buy_moment block).")
            continue
        if skip and ln.startswith("  "):
            continue
        skip = False
        if re.match(r"\s{4}W: ", ln):
            continue                    # item list of one enemy: in the buy_moment block with its read time
        out.append(ln)
    return "\n".join(out)


def MS_cap(rec):
    import match_state as MS
    return MS.cap_abs(rec) if rec and rec.get("captured") else None


def MS_secs(hms):
    import match_state as MS
    return MS.secs(hms) if hms else None


def offline_memory(frame, hero, history, shop_readings=None, icons=None, upto=True):
    """For saved frames: read (or reuse) the frames of the folder of `frame` and fold them in capture order into a
    fresh memory: Tab readings from `history` (match_state roster + buy memory), shop frames (read and cached in
    <history>/shop, gitignored data/). Yields (shop reading, memory) at every shop frame with the shop open, up to
    `frame` when upto."""
    import read_frame as RF
    import read_scoreboard as SB
    import read_digits as DG
    import match_state as MS
    folder = os.path.dirname(os.path.abspath(frame)) if frame and frame.endswith(".png") else os.path.abspath(frame)
    shop_readings = shop_readings or os.path.join(history, "shop")
    os.makedirs(shop_readings, exist_ok=True)
    icons = icons or rel("data/icons")
    comps = MS.components_from_assets(rel("data/api_assets"))
    ev = []
    for f in glob.glob(os.path.join(history, "tab_*.json")):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if d.get("captured"):
            ev.append((MS.cap_abs(d), d.get("seq", 0), "tab", d))
    refs = None
    for f in sorted(glob.glob(os.path.join(folder, "shop_*.png"))):
        rp = os.path.join(shop_readings, os.path.basename(f)[:-4] + ".json")
        if not os.path.exists(rp) and time.time() - os.path.getmtime(f) < 3:
            continue                     # still being written by the capture
        if os.path.exists(rp):
            rec = json.load(open(rp, encoding="utf-8"))
        else:
            if refs is None:
                items, heroes = SB.load_refs(icons)
                SB.prep_ref_features(items)
                refs = (items, heroes, [h["name"] for h in heroes], sorted({i["name"] for i in items}),
                        DG.load_templates(), {})
            rec = RF.read_frame(f, icons, *refs)
            write_json_atomic(rp, rec)
        if rec.get("captured"):
            ev.append((MS.cap_abs(rec), rec.get("seq", 0), "shop", rec))
    if any(e[3].get("captured_epoch") is None for e in ev):
        # readings from an older reader without the file time: order them all by the name's time of day
        ev = [(MS.secs(e[3]["captured"]), e[1], e[2], {k: v for k, v in e[3].items() if k != "captured_epoch"})
              for e in ev]
    ev.sort(key=lambda e: (e[0], e[1]))
    st = MS.new_state()
    stop = MS.cap_abs(json.load(open(os.path.join(shop_readings, os.path.basename(frame)[:-4] + ".json"),
                                  encoding="utf-8"))) if upto and frame.endswith(".png") and \
        os.path.exists(os.path.join(shop_readings, os.path.basename(frame)[:-4] + ".json")) else None
    import buy_memory as BMM
    pending = []                       # Tab readings of this match folded before the local player was known
    for cap, name, kind, d in ev:
        if stop is not None and cap > stop:
            break
        if kind == "tab":
            if d.get("kind") != "tab":
                continue
            before = st
            st, aug = MS.update(st, d, comps)
            if st is not before and before.get("frames"):
                pending = []           # a new match started: its own memory
            local_known(st, aug, hero, pending)
        elif d.get("kind") == "shop" and (d.get("shop") or {}).get("state"):
            yield d, st


def local_known(st, aug, hero, pending):
    """Detect the local player from this Tab reading; fold it into the buy memory as that hero (the --hero
    override wins). Readings seen before the player was known are kept in `pending` and folded once it is."""
    import buy_memory as BMM
    b = BMM.B(st)
    seen = BMM.detect_local(st, aug)
    use = hero or seen
    b["hero_override"] = hero
    b["hero_used"] = use
    if use is None:
        BMM.note_clock(st, aug)
        pending.append(aug)
        return
    for q in pending:
        fold_tab_memory(st, q, use)
    pending.clear()
    fold_tab_memory(st, aug, use)


def offline_buy_block(frame, hero, history, shop_readings=None, icons=None):
    """For saved frames: the buy request (fresh text, info) for `frame`, with the memory built from every Tab and
    shop frame of the same match captured before it."""
    out = None
    tab_dir = history
    import buy_memory as BMM
    for rec, st in offline_memory(frame, hero, history, shop_readings, icons):
        use = BMM.B(st).get("hero_used") or hero
        if not use:
            continue                   # local player not known yet at this shop moment
        last = BM_latest_tab_path(tab_dir, rec, use)
        out = buy_request_parts(rec, st, use, history, last)
        if rec.get("file") == os.path.basename(frame):
            break
    if out is None or os.path.basename(frame) not in out[1]["block"]:
        raise SystemExit(f"{frame}: not a shop frame with the shop open")
    return out


def BM_latest_tab_path(history, rec, hero=None):
    import buy_moment as BM
    cap = MS_cap(rec)
    t = BM.latest_tab(history, cap, hero) if cap is not None else None
    return t[1] if t else None


def buy_body(a, text, info, tools, system_text):
    """The request a model gets at a buy moment: trimmed cached system (rules sections + item index + opinion),
    hero sheets without the shop-answer lists, then the fresh part (relevant item entries, enemy items in play,
    the buy moment, author notes, state read)."""
    structured()
    R = info["R"]
    if R:
        sheets, _, _ = hero_sheets(R, answers_on=False, full_enemies=info.get("full_enemies"))
        items = enemy_items(structured(), R)
    else:
        sheets, items = "<hero_sheets>\n(no Tab read yet)\n</hero_sheets>", ""
    rel_items = relevant_items(info.get("build"), info.get("inv"), R, game_data())
    fresh = rel_items + "\n\n" + (items + "\n\n" if items else "") + text
    return request_body(a.model, system_text, sheets, None, a.think, a.cache_ttl, items, tools, fresh=fresh)


def print_buy_request(a):
    """--buy-request: the whole request a model would get for one saved shop frame, as plain text."""
    text, info = offline_buy_block(a.buy_request, a.hero, a.history, None, a.icons)
    tools = CT.definitions() if a.tool_rounds > 0 else None
    system_text, _ = buy_static_system(bool(tools))
    body = buy_body(a, text, info, tools, system_text)
    if a.print_request:
        print(json.dumps(body, ensure_ascii=False, indent=1))
        return
    print("=== tools: " + (", ".join(t["name"] for t in tools) if tools else "none"))
    print("=== system\n" + body["system"][0]["text"])
    for b in body["messages"][0]["content"]:
        print("=== user\n" + b["text"])


# ------------------------------------------------------------------ the pipeline
class Coach:
    def __init__(self, a):
        self.a = a
        self.live_dir = os.path.abspath(a.out_dir)
        self.readings_dir = os.path.abspath(a.readings)
        os.makedirs(self.live_dir, exist_ok=True)
        os.makedirs(self.readings_dir, exist_ok=True)
        self.key = os.environ.get("ANTHROPIC_API_KEY") or None
        self.dry = a.dry_run or not self.key
        if not a.dry_run and not self.key:
            print("ANTHROPIC_API_KEY is not set: running as --dry-run (no model call).", flush=True)
        self.match_id = None
        t = time.perf_counter()
        self.tools = CT.definitions() if a.tool_rounds > 0 else None
        self.system_text, self.opinion_section = static_system(bool(self.tools), a.items)
        tchars = len(json.dumps(self.tools, ensure_ascii=False)) if self.tools else 0
        print(f"static context: {len(self.system_text):,} chars (~{est_tokens(len(self.system_text)):,} tokens) + "
              f"tools {tchars:,} chars (~{est_tokens(tchars):,} tokens), items {a.items}, tool rounds "
              f"{a.tool_rounds}, opinion section '{self.opinion_section}'", flush=True)
        structured()                       # the structured ontology, loaded once
        import read_frame as RF            # pillow / numpy / winrt OCR (the existing reader)
        import read_scoreboard as SB
        import read_digits as DG
        import state_read as SR
        import match_state as MS           # per-match memory: roster, match id, last good values (on disk)
        self.RF, self.SR, self.MS = RF, SR, MS
        self.state_path = os.path.join(self.readings_dir, "match_state.json")
        self.components = MS.components_from_assets(os.path.join(os.path.dirname(os.path.abspath(a.icons)), "api_assets"))
        self.icons = os.path.abspath(a.icons)
        self.items, self.heroes = SB.load_refs(self.icons)
        SB.prep_ref_features(self.items)
        self.hero_names = [h["name"] for h in self.heroes]
        self.item_names = sorted({i["name"] for i in self.items})
        self.T = DG.load_templates()
        self.cache = {}
        self.last_tab = None
        self.pending = []
        self.hero = a.hero
        print(f"reader loaded in {time.perf_counter() - t:.1f} s", flush=True)

    # ---- publishing
    def publish(self, rec, append=True):
        rec["published"] = now_iso()
        rec["published_ts"] = time.time()
        write_json_atomic(os.path.join(self.live_dir, "latest.json"), rec)
        if append:
            mid = rec.get("match_id") or "unknown"
            with open(os.path.join(self.live_dir, f"session_{mid}.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def resolve_match(self, mid):
        if mid and self.match_id and edits(mid, self.match_id) <= 2:
            return self.match_id
        if mid:
            self.match_id = mid
        return self.match_id

    # ---- one frame
    def process(self, path, skipped=0, live=True):
        t0 = time.perf_counter()
        name = os.path.basename(path)
        T = {}
        base = {"frame": name, "hero": self.a.hero, "model": self.a.model, "dry_run": self.dry,
                "skipped_frames": skipped}
        try:
            mtime = os.path.getmtime(path)
        except OSError:
            mtime = None
        # 1. read the screenshot
        try:
            rec = self.RF.read_frame(path, self.icons, self.items, self.heroes, self.hero_names, self.item_names,
                                     self.T, self.cache)
        except Exception as e:                          # unreadable frame: publish, never crash
            self.publish(dict(base, status="error", error=f"frame not readable: {type(e).__name__}: {e}"), False)
            print(f"{name}: frame not readable: {e}", flush=True)
            return
        T["read_s"] = round(time.perf_counter() - t0, 2)
        clock = (rec.get("clock") or {}).get("value")
        if rec.get("kind") == "shop":
            return self.process_shop(path, rec, base, T, mtime, live, t0)
        if rec.get("kind") != "tab" or not clock:
            print(f"{name}: skipped ({rec.get('kind')}, clock {clock or 'not read'}) in {T['read_s']} s", flush=True)
            return
        rpath = os.path.join(self.readings_dir, name[:-4] + ".json")
        # fold into the per-match memory (survives restarts): settled heroes, match id, values carried from earlier
        # frames where this one could not see them (each marked with the clock it was read at)
        try:
            st, rec = self.MS.update(self.MS.load(self.state_path), rec, self.components)
            if st is not None:
                local_known(st, rec, self.a.hero, self.pending)
                self.hero = (st.get("buy") or {}).get("hero_used") or self.a.hero
                self.MS.save(self.state_path, st)
            for fl in (rec.get("memory") or {}).get("flags") or []:
                print(f"{name}: memory: {fl}", flush=True)
        except Exception as e:                          # the memory must never stop the coach
            print(f"{name}: match memory skipped: {type(e).__name__}: {e}", flush=True)
        write_json_atomic(rpath, rec)
        if not self.hero or any(((p.get("hero") or {}).get("value") or "").lower() == self.hero.lower()
                                for p in rec.get("players") or []):
            self.last_tab = rpath          # a frame that lost the names (banner) is not the state for the next shop
        mid = self.resolve_match((rec.get("match_id") or {}).get("carried") or (rec.get("match_id") or {}).get("value"))
        base.update(clock=clock, match_id=mid)
        # 2. state read
        t1 = time.perf_counter()
        try:
            if not self.hero:
                print(f"{name}: local player not settled yet from the screen (give --hero to set it)", flush=True)
                return
            R, D = self.SR.build(rpath, self.hero, [], self.a.history)
            state = self.SR.render(R, D)
        except SystemExit as e:
            self.publish(dict(base, status="error", error=f"state read failed: {e}", timings=T), False)
            print(f"{name}: state read failed: {e}", flush=True)
            return
        except Exception as e:
            self.publish(dict(base, status="error", error=f"state read failed: {type(e).__name__}: {e}",
                              timings=T), False)
            print(f"{name}: state read failed: {type(e).__name__}: {e}", flush=True)
            return
        T["state_s"] = round(time.perf_counter() - t1, 2)
        # 3. prompt
        t2 = time.perf_counter()
        sheets, board, missing = hero_sheets(R)
        items = enemy_items(structured(), R)
        body = request_body(self.a.model, self.system_text, sheets, state, self.a.think, self.a.cache_ttl, items,
                            self.tools)
        user_state = body["messages"][0]["content"][1]["text"]
        tchars = len(json.dumps(self.tools, ensure_ascii=False)) if self.tools else 0
        size = {"system_chars": len(self.system_text), "tools_chars": tchars, "hero_sheets_chars": len(sheets),
                "state_chars": len(user_state), "enemy_items_chars": len(items)}
        size.update({"system_tokens_est": est_tokens(size["system_chars"]),
                     "tools_tokens_est": est_tokens(tchars),
                     "hero_sheets_tokens_est": est_tokens(size["hero_sheets_chars"]),
                     "state_tokens_est": est_tokens(size["state_chars"]),
                     "note": "tokens ~ chars/4; tools + system are cached for the session, hero sheets for the "
                             "match, the enemy items in play and the state read are new every press "
                             "(state_chars counts both); each tool round adds one more request"})
        size["est_cost_usd"] = press_costs(self.a.model, size, self.a.cache_ttl)
        T["prompt_s"] = round(time.perf_counter() - t2, 3)
        warnings = list(R.get("flags", []))
        if missing:
            warnings.append("no hero sheet for: " + ", ".join(missing))
        base.update(state_read=state, prompt_size=size, warnings=warnings, board_heroes=board,
                    opinion_section=self.opinion_section, think=self.a.think)
        with open(os.path.join(self.live_dir, "last_request.json"), "w", encoding="utf-8") as f:
            json.dump(body, f, ensure_ascii=False, indent=1)       # the request body only; no key, no headers
        # 4. model
        if self.dry:
            T["model_s"] = 0.0
            T["total_s"] = round(time.perf_counter() - t0, 2)
            if mtime and live:
                T["frame_to_publish_s"] = round(time.time() - mtime, 2)
            self.publish(dict(base, status="dry_run", message=None, parts={}, usage=None, timings=T,
                              tool_rounds_cap=self.a.tool_rounds))
            print(f"{name} [{clock}] dry run: read {T['read_s']} s, state {T['state_s']} s, prompt "
                  f"{T['prompt_s']} s; tools ~{size['tools_tokens_est']:,} + system ~{size['system_tokens_est']:,} "
                  f"tok (cached), hero sheets ~{size['hero_sheets_tokens_est']:,} tok (cached per match), enemy "
                  f"items + state ~{size['state_tokens_est']:,} tok (items {size['enemy_items_chars']:,} chars)",
                  flush=True)
            c = size["est_cost_usd"]
            print(f"  est. cost at {self.a.model}, cache TTL {c['ttl']}: first press ${c['first_press']}, within TTL "
                  f"${c['within_ttl']}, after TTL ${c['after_ttl']} (~{c['assumed_output_tokens']} output tokens)"
                  + (f"; each tool round adds ~${c['per_tool_round']} (cap {self.a.tool_rounds} rounds)"
                     if c["per_tool_round"] is not None else "; no tools"), flush=True)
            print("  request outline (render order):\n    " + CL.describe_request(body).replace("\n", "\n    "),
                  flush=True)
            if self.a.print_request:
                print(json.dumps(body, ensure_ascii=False, indent=1), flush=True)
            return
        t3 = time.perf_counter()
        rounds_t = []
        res = CL.tool_loop(body, lambda b: call_api(self.key, b, self.a.timeout), CT.run_tool,
                           max_tool_rounds=self.a.tool_rounds, tail_ttl="5m" if self.tools else None,
                           on_round=lambda n, s, r, e: rounds_t.append(s))
        T["model_s"] = round(time.perf_counter() - t3, 2)
        T["model_rounds_s"] = rounds_t
        T["total_s"] = round(time.perf_counter() - t0, 2)
        if mtime and live:
            T["frame_to_publish_s"] = round(time.time() - mtime, 2)
        calls = [{k: c[k] for k in ("round", "name", "input", "is_error", "chars", "seconds")} for c in res["calls"]]
        if res["error"] and not res["text"]:
            self.publish(dict(base, status="error", error=res["error"], timings=T, tool_calls=calls,
                              requests=res["requests"]))
            print(f"{name} [{clock}] {res['error']} ({T['model_s']} s, {res['requests']} request(s))", flush=True)
            return
        usage = res["usage"]
        stop = res["stop_reason"]
        text = res["text"]
        status = "ok"
        if res["status"] == "refused":
            status = "refused"
            sd = (res["last_response"] or {}).get("stop_details") or {}
            base["error"] = f"the model declined (category {sd.get('category')})"
        elif res["status"] == "max_tokens":
            warnings.append("message cut off at the max-tokens cap")
        if res["forced_final"]:
            warnings.append("the model asked for more tools than the cap; it was made to answer without them")
        if res["error"]:
            warnings.append(res["error"])
        served = res["served_by"] or self.a.model
        usd = sum(cost_usd(served, u, self.a.cache_ttl) or 0 for u in res["usages"])
        self.publish(dict(base, status=status, message=text, parts=split_parts(text), usage=usage,
                          usage_per_request=res["usages"], requests=res["requests"], tool_rounds=res["tool_rounds"],
                          tool_rounds_cap=self.a.tool_rounds, tool_calls=calls, served_by=served, stop_reason=stop,
                          cost_usd_est=round(usd, 5), timings=T))
        print(f"{name} [{clock}] {self.a.model}: {T['model_s']} s model ({res['requests']} request(s), "
              f"{len(calls)} tool call(s): {', '.join(c['name'] for c in calls) or 'none'}), {T['total_s']} s total; "
              f"tokens in {usage.get('input_tokens')} + cache write {usage.get('cache_creation_input_tokens')} + "
              f"cache read {usage.get('cache_read_input_tokens')}, out {usage.get('output_tokens')}; ~${usd:.4f}",
              flush=True)
        print(text + "\n", flush=True)

    # ---- one shop frame: the buy request
    def process_shop(self, path, rec, base, T, mtime, live, t0):
        name = os.path.basename(path)
        rpath = os.path.join(self.readings_dir, name[:-4] + ".json")
        write_json_atomic(rpath, rec)
        if (rec.get("shop") or {}).get("state") is None:
            print(f"{name}: skipped (shop frame, but the shop is not open on it)", flush=True)
            return
        t1 = time.perf_counter()
        st = self.MS.load(self.state_path) or self.MS.new_state()
        try:
            if not self.hero:
                raise SystemExit("local player not settled yet from the screen (give --hero to set it)")
            text, info = buy_request_parts(rec, st, self.hero, self.a.history, self.last_tab)
        except SystemExit as e:
            self.publish(dict(base, kind="buy", status="error", error=f"buy moment failed: {e}", timings=T), False)
            print(f"{name}: buy moment failed: {e}", flush=True)
            return
        self.MS.save(self.state_path, st)
        T["state_s"] = round(time.perf_counter() - t1, 2)
        if getattr(self, "buy_system", None) is None:
            self.buy_system, _ = buy_static_system(bool(self.tools))
        body = buy_body(self.a, text, info, self.tools, self.buy_system)
        fresh = body["messages"][0]["content"][1]["text"]
        with open(os.path.join(self.live_dir, "last_request.json"), "w", encoding="utf-8") as f:
            json.dump(body, f, ensure_ascii=False, indent=1)
        T["total_s"] = round(time.perf_counter() - t0, 2)
        base.update(kind="buy", clock=info["clock"], buy_moment=info["block"], warnings=info["notes"])
        if self.dry:
            self.publish(dict(base, status="dry_run", message=None, parts={}, usage=None, timings=T))
            print(f"{name} [about {info['clock']}] buy moment, dry run: read {T['read_s']} s, block {T['state_s']} s; "
                  f"block {len(info['block']):,} chars, fresh part {len(fresh):,} chars (~{est_tokens(len(fresh)):,} tok)",
                  flush=True)
            print("  request outline (render order):\n    " + CL.describe_request(body).replace("\n", "\n    "),
                  flush=True)
            if self.a.print_request:
                print(json.dumps(body, ensure_ascii=False, indent=1), flush=True)
            return
        res = CL.tool_loop(body, lambda b: call_api(self.key, b, self.a.timeout), CT.run_tool,
                           max_tool_rounds=self.a.tool_rounds, tail_ttl="5m" if self.tools else None)
        T["total_s"] = round(time.perf_counter() - t0, 2)
        self.publish(dict(base, status="ok" if res["text"] else "error", message=res["text"],
                          parts=split_parts(res["text"] or ""), error=res["error"], usage=res["usage"], timings=T))
        print(f"{name} [about {info['clock']}] buy moment:\n{res['text']}\n", flush=True)

    # ---- modes
    def replay(self, frames):
        for p in frames:
            self.process(os.path.abspath(p), live=False)

    def watch(self):
        start = time.time()
        seen = set()
        folder = os.path.abspath(self.a.screens)
        print(f"watching {folder} for new tab_*.png and shop_*.png (Ctrl+C to stop)", flush=True)
        if self.dry:
            self.publish({"status": "idle", "dry_run": True, "hero": self.a.hero, "model": self.a.model,
                          "note": "waiting for a Tab press"}, False)
        while True:
            fresh = []
            for p in glob.glob(os.path.join(folder, "tab_*.png")) + glob.glob(os.path.join(folder, "shop_*.png")):
                if p in seen:
                    continue
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                if st.st_mtime < start:
                    seen.add(p)
                    continue
                fresh.append((st.st_mtime, p, st.st_size))
            if fresh:
                fresh.sort()
                _, newest, size = fresh[-1]
                time.sleep(0.25)                          # let the capture finish writing
                try:
                    if os.path.getsize(newest) != size:
                        continue
                except OSError:
                    continue
                for _, p, _ in fresh:
                    seen.add(p)
                self.process(newest, skipped=len(fresh) - 1)  # frames that came in meanwhile: newest only
            else:
                time.sleep(self.a.poll)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hero", default=None,
                    help="the local player's hero; default: read from the screen (own HUD items and upgrade panel "
                         "against the board columns), this overrides it")
    ap.add_argument("--screens", default=rel("data/screens"), help="folder capture_tab.ps1 writes to")
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"one of {', '.join(MODELS)} (default {DEFAULT_MODEL})")
    ap.add_argument("--dry-run", action="store_true", help="everything except the model call")
    ap.add_argument("--think", action="store_true", help="allow adaptive thinking (slower, more tokens)")
    ap.add_argument("--cache-ttl", choices=("5m", "1h"), default="1h",
                    help="prompt-cache lifetime for both cache points (default 1h: presses are often > 5 min apart)")
    ap.add_argument("--replay", nargs="+", metavar="FRAME", help="run the pipeline on these frames in order")
    ap.add_argument("--icons", default=rel("data/icons"))
    ap.add_argument("--readings", default=rel("data/live/readings"), help="where this run writes its readings")
    ap.add_argument("--history", default=None,
                    help="folder of earlier readings of the same match (default: the --readings folder)")
    ap.add_argument("--timeout", type=float, default=60.0, help="seconds per API request")
    ap.add_argument("--tool-rounds", type=int, default=2,
                    help="rounds of tool calls the model may make before it must answer (default 2; 0 = no tools)")
    ap.add_argument("--items", choices=("full", "index"), default="full",
                    help="item list in the cached prompt: the whole out/items.md (default) or one line per item")
    ap.add_argument("--out-dir", default=rel("data/live"),
                    help="where latest.json, session_<match>.jsonl and last_request.json go (the hub reads data/live)")
    ap.add_argument("--print-request", action="store_true", help="with --dry-run: print the whole request JSON")
    ap.add_argument("--poll", type=float, default=0.3, help="seconds between folder checks")
    ap.add_argument("--buy-opinion", action="store_true",
                    help="put the opinion block in buy requests (default: left out, the `opinion` tool stays)")
    ap.add_argument("--buy-request", metavar="SHOP_FRAME",
                    help="print the buy request for one saved shop frame (needs --history: that match's Tab readings); "
                         "with --print-request as JSON. No model call.")
    a = ap.parse_args()
    global BUY_OPINION
    BUY_OPINION = a.buy_opinion
    if a.model not in MODELS:
        print(f"note: {a.model} is not one of the tested ids ({', '.join(MODELS)}); sent as given", flush=True)
    a.history = os.path.abspath(a.history or a.readings)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    if a.buy_request:
        print_buy_request(a)
        return
    coach = Coach(a)
    try:
        if a.replay:
            coach.replay(a.replay)
        else:
            coach.watch()
    except KeyboardInterrupt:
        print("stopped", flush=True)


if __name__ == "__main__":
    main()
