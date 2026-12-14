"""Prompt pieces shared by the live coach and the post-match review: the template's prompt block, the rules
pages and item list, the opinion layer, and the per-match hero block (your sheet, teammates, enemy cards with
their shop answers) built from ontology/heroes/ and ontology/structured/. Standard library only.
"""
import os
import re

from coach import tools as CT
from game import text as T
from game.errors import InputError

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RULES_PAGES = [  # the review's rules pages (healing page always loaded so the cached prefix is stable)
    "ontology/mechanics/economy_and_slots.md",
    "ontology/mechanics/damage_and_stacking.md",
    "ontology/mechanics/removal_and_immunity.md",
    "ontology/mechanics/healing_and_antiheal.md",
]
ITEMS = "out/items.md"      # the name the item list goes by in a request; its text comes from the catalogue
STRUCTURED = "ontology/structured"
SITUATIONS = "playbook/situations.md"

ITEMS_HEAD = {"full": f"=== {ITEMS} (every shop item; Enhanced / Corrupted lines are deltas) ===",
              "index": f"=== {ITEMS}, one line per item (the `lookup` tool gives the full entry) ==="}


# ------------------------------------------------------------------ small helpers
def rel(p):
    return os.path.join(PROJECT, p.replace("/", os.sep))


def read_text(p):
    with open(rel(p), encoding="utf-8") as f:
        return f.read()


def slug(hero):
    """Hero name as read (a trailing '?' marks a portrait-only read) -> the hero page's file name."""
    return T.slug((hero or "").rstrip("?"))


# ------------------------------------------------------------------ static context (cached)
def template_prompt(tools=True, path="coach/review_prompt.md"):
    """The prompt block of a template (coach/review_prompt.md), without its placeholder lines and the
    Working-notes part; without tools, also without the paragraph about tools ("You have tools...")."""
    md = read_text(path)
    m = re.search(r"## The prompt\s*```\n(.*?)\n```", md, re.S)
    if not m:
        raise InputError(f"{path}: prompt block not found")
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
    if items == "full":
        from game import catalog, item_text
        body = item_text.page(catalog.get()).strip()
    else:
        body = CT.item_index()
    parts.append(f"{ITEMS_HEAD[items]}\n{body}")
    parts.append("</rules_and_numbers>")
    return "\n\n".join(parts)


def clip(s, n):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


# ---- the structured ontology (ontology/structured/query.py, its stable generator interface only)
_Q = None


def structured():
    global _Q
    if _Q is None:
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
    (answers_on=False: without the answers, which `counters` gives)."""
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
                    # buy requests: section 3 (damage profile, an [inferred] no-item rotation table) also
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
                     "one `counters` call away."))
    parts += foes
    if short:
        parts.append("=== Other enemies (one line each: not in a death panel read this match and not among the two "
                     "with the most souls; `lookup` gives the full card) ===\n" + "\n".join(short))
    return "<hero_sheets>\n" + "\n\n".join(parts) + "\n</hero_sheets>", [h for h, _ in order], missing
