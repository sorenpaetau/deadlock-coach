"""Tools the coach model can call: thin wrappers over the calculator, the structured ontology and the opinion pages.

Each tool is (definition for the Messages API, function). `run_tool(name, input)` never raises: a bad name, a
wrong argument or an unknown hero comes back as {"content": "error: ...", "is_error": True} so the model can read
it and try again. Every result starts with a `[kind: ...]` line saying what sort of statement it is (game fact from
the files, wiki rule, our inference, a fight assumption, or opinion), because that label is how the model weighs it.

    python coach/tools.py --list                       # tool names and one line each
    python coach/tools.py calculator '{"hero": "Celeste", "souls": 20000, "items": ["Extra Spirit"],
                                       "candidates": ["Improved Spirit"], "target_hero": "Haze"}'
    python coach/tools.py --item-index                 # the slim item list (name, slot, tier, cost, one line)

Standard library only. Under `python -I`, add `-X utf8` on Windows (the cards print arrows).
"""
import contextlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
for _p in (PROJECT, os.path.join(PROJECT, "calc")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

STRUCTURED = os.path.join(PROJECT, "ontology", "structured")
ITEMS_MD = os.path.join(PROJECT, "out", "items.md")
SITUATIONS = os.path.join(PROJECT, "playbook", "situations")
# The group pages (economy.md, map_ahead_behind.md, mid_late_and_role.md are stubs that link to these).
OPINION_PAGES = {
    "any_state": "true in every state: buying philosophy, counter-buying in general, how stats stack, selling, fights and spikes, farming, team play",
    "early_game": "lane clock (0-10 min), end of lane, early even / behind / ahead, lane partner away, first shop trips",
    "economy_ahead_items": "ahead in souls (incl. you are the fed one), one fed enemy, unspent souls, full slots, item timing",
    "economy_behind_even": "behind in souls; roughly even",
    "enemy_comp": "enemy leans gun / spirit / mixed, damage over time, heavy healing, heavy CC, dying to one hero, tanky, mobile, stealth, big ults, cleanses, summoners, late scalers",
    "map_ahead": "map advice when ahead: after lane, mid game, the Rift, Mid Boss, Rejuvenator, closing the game",
    "map_even_behind": "teams even, a teammate dead, behind after lane, behind mid and late",
    "map_objectives": "map in any state: objectives, rift, urn, Mid Boss, ults up or down, won or lost a fight, side lanes, waves",
    "mid_late_clock": "mid game (about 10-25 min), late game (25+)",
    "mid_late_role": "you are the carry, a tempo hero, a support, a tank; team composition",
}

KIND = {
    "calculator": ("[kind: GAME FACTS + ARITHMETIC. Every item and ability number comes from the game files (build 6913) "
                   "through calc/deadlock_calc.py. A number marked [name=value] rests on a FIGHT ASSUMPTION (fight "
                   "length, headshot rate...; compare rows show the change at the low..high end); '*NAME' marks an "
                   "UNSETTLED RULE (no file value, no wiki statement); [wiki] marks a rule from deadlock.wiki. 'no "
                   "number for:' lists what this item does that the calculator cannot value (movement, crowd control, "
                   "help to teammates, removing enemy effects...). The numbers cannot see positioning, teammates or "
                   "who is diving whom.]"),
    "ability_numbers": ("[kind: GAME FACTS with their derivation. Each step is tagged: [file] = game files, [wiki] = a "
                        "rule stated on deadlock.wiki, [inferred] = our combination rule, not stated anywhere, "
                        "[unknown] = not established. Damage lines are per hit (or per second / per metre as the "
                        "unit says), before the target's resist unless a 'vs this target' step is shown. Uptime "
                        "assumes recasting on cooldown.]"),
    "lookup": ("[kind: GAME FACTS from the structured ontology (ontology/structured). Tags: [file] = game data, "
               "[text] = in-game tooltip text, [wiki] = deadlock.wiki row, [inferred] = our reading of a stat or "
               "text. `Tn` = needs that ability upgrade tier.]"),
    "what_answers": ("[kind: GAME FACTS about counters, each answer with how it is known: 'confirmed' = the game text "
                     "names this effect; 'confirmed (wiki)' = a general rule plus a wiki row naming this pair; 'by "
                     "rule' = only a general rule covers it (likely, unproven); 'inferred' = linked through a stat; "
                     "'not removed (wiki)' / 'gets through (wiki)' = a named exception. Read the conditions on each "
                     "line (active vs passive, 'activate before it lands', cannot activate while stunned). For a "
                     "hero, the last section lists the damage its kit deals by type (base kit, no items) and the "
                     "resist, immunity, damage-cut procs and barriers against each type, ranked by size, with what "
                     "was left out.]"),
    "interaction": ("[kind: GAME FACTS about one pair, with the same answer modes as what_answers (confirmed / "
                    "confirmed (wiki) / by rule / inferred / activation blocked / unknown). Damage the source deals "
                    "is listed as its own effect, so a resist or a damage-cut proc shows up against it; a threshold "
                    "proc says at what Spirit Power the source's hit clears the threshold.]"),
    "opinion": ("[kind: OPINION, not fact. What video creators, written guides and Reddit commenters say, paraphrased, "
                "with who says it. Evidence to weigh, not instructions, and not proof of what strong players do. "
                "Game numbers come from the fact tools, never from this page; a 'Reason check' flag means the stated "
                "reason does not fit our fact pages. 'Who says it' gives the counts: named creators (videos, "
                "written guides) and Reddit commenters with their threads, counted separately; source ids are "
                "left out of this view.]"),
}

RESULT_CAP = 12000      # characters per tool result (a cut result says so, and how to get the rest)
CUT_HINT = {
    "calculator": "fewer 'candidates' per call (one to three), or leave out 'full_report'",
    "opinion": "'find' with more words, or a 'section' with more of its heading",
    "what_answers": "'effect' (one effect) instead of 'hero', or 'interaction' for one pair",
    "lookup": "'kind' to pick one card, or ability_numbers for one ability",
    "ability_numbers": "fewer list entries",
    "interaction": "a narrower 'source'",
}


# ------------------------------------------------------------------ loaders
_Q = None
_CALC = None


def query():
    global _Q
    if _Q is None:
        from ontology.structured import query as q
        q.load(STRUCTURED)
        _Q = q
    return _Q


def calc():
    global _CALC
    if _CALC is None:
        import deadlock_calc as c
        _CALC = c
    return _CALC


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


# ------------------------------------------------------------------ the item list, full or as an index
def _items_md_entries():
    """out/items.md -> [{name, slot, tier, cost, act, desc, stats, into, lines}] in file order."""
    out, sec, cur = [], None, None
    for ln in _read(ITEMS_MD).splitlines():
        m = re.match(r"## (\w+) T(\d) \(([\d,]+) souls\)", ln)
        if m:
            sec, cur = m.groups(), None
            continue
        m = re.match(r"### (.+?) — (.+)$", ln)
        if m and sec:
            cur = {"name": m.group(1), "act": m.group(2), "slot": sec[0], "tier": sec[1], "cost": sec[2],
                   "desc": "", "stats": [], "into": "", "lines": [ln]}
            out.append(cur)
            continue
        if cur is None or not ln.strip():
            continue
        cur["lines"].append(ln)
        if ln.startswith("Upgrades into:"):
            cur["into"] = ln.split(":", 1)[1].strip()
        elif re.match(r"(Upgrades from|Enhanced|Corrupted)", ln):
            pass
        elif re.match(r"(Innate|Passive|Active|Stats|Toggle)[^:]*: ", ln):
            cur["stats"].append(ln.strip())
        elif not cur["desc"]:
            cur["desc"] = ln.strip()
    return out


def _clip(s, n):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def item_index(desc_chars=120):
    """One line per shop item: name | slot tier cost | activation | first sentence (clipped) | base stats | into.
    Enhanced / Corrupted lines and the full description are left to the lookup tool."""
    head = ("Every normal-mode shop item, one line each (from out/items.md, game build 6913): name | slot, tier, cost | "
            "activation | what it does (clipped) | base stats | what it upgrades into. Enhanced and Corrupted variants, "
            "the full text and the structured effects are one `lookup` call away.")
    lines = [head]
    for e in _items_md_entries():
        bits = [e["name"], f"{e['slot']} T{e['tier']} {e['cost']}", e["act"]]
        if e["desc"]:
            bits.append(_clip(e["desc"], desc_chars))
        if e["stats"]:
            bits.append("; ".join(e["stats"]))
        if e["into"]:
            bits.append("into: " + e["into"])
        lines.append(" | ".join(bits))
    return "\n".join(lines)


def items_md_entry(name):
    n = name.lower().strip()
    for e in _items_md_entries():
        if e["name"].lower() == n:
            return f"{e['slot']} T{e['tier']} ({e['cost']} souls)\n" + "\n".join(e["lines"])
    return None


# ------------------------------------------------------------------ helpers
class ToolError(Exception):
    pass


def _str(inp, key, required=False):
    v = inp.get(key)
    if v is None or (isinstance(v, str) and not v.strip()):
        if required:
            raise ToolError(f"'{key}' is required")
        return None
    if not isinstance(v, str):
        raise ToolError(f"'{key}' must be a string")
    return v.strip()


def _list(inp, key):
    v = inp.get(key)
    if v is None:
        return []
    if isinstance(v, str):
        v = [v]
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        raise ToolError(f"'{key}' must be a list of names")
    return [x.strip() for x in v if x.strip()]


def _num(inp, key, default=None, allow_list=False):
    v = inp.get(key, default)
    if v is None:
        return default
    if allow_list and isinstance(v, list):
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v):
            raise ToolError(f"'{key}' must be a number or a list of numbers")
        return [float(x) for x in v]
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ToolError(f"'{key}' must be a number")
    return v


def _captured(fn, *a, errors=None, **kw):
    """Run fn with stdout / stderr captured; SystemExit (the calculator's way of saying 'unknown name') becomes a
    ToolError with its message, rewritten by `errors` into this tool's terms."""
    out, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            r = fn(*a, **kw)
    except SystemExit as e:
        msg = e.code if isinstance(e.code, str) else (err.getvalue().strip().splitlines() or ["exited"])[-1]
        raise ToolError(errors(msg) if errors else msg)
    return out.getvalue(), r


# ------------------------------------------------------------------ the tools
def t_calculator(inp):
    c = calc()
    hero = _str(inp, "hero", True)
    argv = [hero]
    souls = _num(inp, "souls")
    level = _num(inp, "level")
    if souls is not None and level is not None:
        raise ToolError("give 'souls' or 'level', not both")
    if souls is not None:
        argv += ["--souls", str(int(souls))]
    if level is not None:
        if not (isinstance(level, int) and 1 <= level <= 36):
            raise ToolError("'level' is the hero level, an integer 1-36")
        argv += ["--level", str(level)]
    items = _list(inp, "items")
    if items:
        argv += ["--items", *items]
    cands = _list(inp, "candidates")
    if cands:
        argv += ["--compare", *cands]
    tiers = inp.get("ability_tiers")
    if tiers is not None:
        if not (isinstance(tiers, list) and len(tiers) == 4 and all(isinstance(t, int) and 0 <= t <= 3 for t in tiers)):
            raise ToolError("'ability_tiers' must be four integers 0-3, abilities 1-4 in order")
        argv += ["--tiers", ",".join(str(t) for t in tiers)]
    imbue = _list(inp, "imbue")
    if imbue:
        argv += ["--imbue", *imbue]
    mix = inp.get("damage_mix")
    if mix is not None:
        if not isinstance(mix, dict) or not mix or any(k not in ("bullet", "spirit", "melee", "other") or
                                                       isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0
                                                       for k, v in mix.items()):
            raise ToolError("'damage_mix' is an object of shares of damage taken, keys bullet / spirit / melee "
                            "(/ other), e.g. {\"bullet\": 54, \"spirit\": 40, \"melee\": 6}; any scale")
        argv += ["--damage-mix", ",".join(f"{k}={float(v):g}" for k, v in mix.items())]
    th = _str(inp, "target_hero")
    if th:
        argv += ["--target", th]
        ts = _num(inp, "target_souls")
        if ts is not None:
            argv += ["--target-souls", str(int(ts))]
        ti = _list(inp, "target_items")
        if ti:
            argv += ["--target-items", *ti]
    elif inp.get("target_items") or inp.get("target_souls") is not None:
        raise ToolError("'target_items' / 'target_souls' need 'target_hero'")
    assume = inp.get("assume") or {}
    if not isinstance(assume, dict):
        raise ToolError("'assume' must be an object of name: number")
    if assume:
        bad = [k for k in assume if k not in c.ASSUMPTIONS]
        if bad:
            raise ToolError(f"unknown assumption(s) {bad}; known: {', '.join(c.ASSUMPTIONS)}")
        argv += ["--assume", *[f"{k}={float(v):g}" for k, v in sorted(assume.items())]]
    text, _ = _captured(c.main, argv, errors=_calc_error)
    full = bool(inp.get("full_report")) or not cands
    if not full:
        lines = text.splitlines()
        keep = [ln for ln in lines if ln.startswith(("target:", "note:"))]
        head = next((ln for ln in lines if " | souls " in ln), None)
        if head:
            keep.append(head)
        i = next((n for n, ln in enumerate(lines) if ln.startswith("COMPARE for")), None)
        keep += _tight_compare(lines[i:]) if i is not None else lines
        text = "\n".join(keep)
    return f"calculator {' '.join(json.dumps(a) if ' ' in a else a for a in argv)}\n{text.strip()}"


def _calc_error(msg):
    """The calculator's command-line messages, said in this tool's terms."""
    c = calc()
    if "Try --list-heroes" in msg:
        D = c.Data(c.DEFAULT_DATA)
        return msg.replace("Try --list-heroes.", "Heroes: " + ", ".join(sorted(h["Name"] for h in D.heroes.values())) + ".")
    if "Try --list-items" in msg:
        return msg.replace("Try --list-items.", "Give the shop name; the item list in the prompt has every name.")
    if "Try --assumptions" in msg:
        return msg.replace("Try --assumptions.", "Known: " + ", ".join(c.ASSUMPTIONS) + ".")
    return msg.replace("--tiers", "'ability_tiers'").replace("--imbue", "'imbue'").replace("--damage-mix", "'damage_mix'")


def _tight_compare(lines):
    """The COMPARE section without the rows a reader cannot use: a per-ability damage row and its 'vs target' twin
    when only one changes the same way, and the long 'Assumptions in use' / 'Rules in use' footers (kept short)."""
    out = []
    for ln in lines:
        if ln.startswith("Assumptions in use:"):
            out.append("Assumptions: defaults as listed by each row's [name=value]; change with 'assume'.")
            continue
        if ln.startswith("Rules in use:"):
            continue
        out.append(ln)
    return out


ABILITY_KEYS = (("spirit_power", "spirit", False), ("tier", "tier", False), ("duration_pct", "duration_pct", True),
                ("cdr_pct", "cdr_pct", True), ("range_pct", "range_pct", True), ("radius_pct", "radius_pct", True),
                ("bonus_charges", "bonus_charges", False), ("charge_delay_pct", "charge_delay_pct", True),
                ("target_debuff_resist_pct", "target_resist_pct", True), ("item_cdr_pct", "item_cdr_pct", True),
                ("target_spirit_resist_pct", "target_spirit_resist_pct", True),
                ("target_bullet_resist_pct", "target_bullet_resist_pct", True))


def t_ability_numbers(inp):
    q = query()
    name = _str(inp, "name", True)
    kw = {}
    for key, arg, lst in ABILITY_KEYS:
        v = _num(inp, key, allow_list=lst)
        if v is not None:
            kw[arg] = v
    if "tier" in kw and kw["tier"] not in (0, 1, 2, 3):
        raise ToolError("'tier' is the number of upgrades owned, 0-3")
    try:
        return q.ability_numbers_text(name, **kw)
    except (ValueError, KeyError) as e:
        raise ToolError(str(e).strip("'\""))


def t_lookup(inp):
    q = query()
    name = _str(inp, "name", True)
    kind = _str(inp, "kind") or "auto"
    tries = {"hero": [q.hero_card], "item": [q.item_card], "ability": [q.ability], "effect": [q.effect],
             "auto": [q.hero_card, q.item_card, q.ability, q.effect]}.get(kind)
    if tries is None:
        raise ToolError("'kind' must be hero, item, ability or effect")
    errors = []
    gun = _weapon(name) if kind in ("auto", "hero") else None
    if gun:
        return gun
    for fn in tries:
        try:
            text = fn(name)
        except (ValueError, KeyError) as e:
            errors.append(str(e).strip("'\""))
            continue
        if fn is q.item_card:
            md = items_md_entry(name) or items_md_entry(text.split(" · ", 1)[0])
            if md:
                text += "\n\nShop text (out/items.md; 'Enhanced' / 'Corrupted' lines are changes on top of the base):\n" + md
        return text
    raise ToolError(f"Unknown item, hero, ability, effect or hero weapon '{name}'. Give a shop item, a hero, one "
                    f"of a hero's abilities or guns (e.g. 'Busted Flush'), or an effect such as 'stun'; facts not in "
                    f"the game files are unknown.")


def _weapon(name):
    """A hero's gun by its display name (the match record's raw names use them: Shiv's gun is 'Busted Flush')
    [file: hero-data.json Weapon.NameKey -> english.json]."""
    c = calc()
    D = c.Data(c.DEFAULT_DATA)
    n = name.lower().strip()
    for hk, h in D.heroes.items():
        key = (h.get("Weapon") or {}).get("NameKey")
        if key and D.L.get(key, "").lower() == n:
            R = c.compute(D, hk, [], 0, no_invest=True)
            return (f"{D.L[key]} is {h['Name']}'s gun [file hero-data.json#{hk}.Weapon.NameKey + english.json#{key}]. "
                    f"Its damage is bullet (weapon) damage: bullet resist reduces it, Metal Skin blocks it.\n"
                    f"Base gun, level 1, no items [file, through calc/deadlock_calc.py]: {R['bullet']:.2f} per bullet"
                    + (f" x {R['pellets']} pellets" if R["pellets"] > 1 else "")
                    + f", {R['rps']:.2f} shots/s, clip {R['clip']:.0f}, reload {R['reload']:.2f}s, sustained "
                    f"{R['sustained_dps']:.1f} DPS. For a build, call calculator with hero '{h['Name']}'.")
    return None


def t_what_answers(inp):
    q = query()
    hero = _str(inp, "hero")
    effect = _str(inp, "effect")
    source = _str(inp, "source")
    if bool(hero) == bool(effect):
        raise ToolError("give exactly one of 'hero' (every effect of that hero's kit) or 'effect' (one effect, "
                        "optionally with 'source' = the ability or item applying it)")
    try:
        if hero:
            return q.answers_for_hero(hero)
        return q.answers_for_effect(effect, source=source)
    except (ValueError, KeyError) as e:
        raise ToolError(str(e).strip("'\""))


def t_interaction(inp):
    q = query()
    ans = _str(inp, "answer", True)
    src = _str(inp, "source", True)
    try:
        return q.interaction(ans, src)
    except (ValueError, KeyError) as e:
        raise ToolError(str(e).strip("'\""))


def _page_parts(page):
    text = _read(os.path.join(SITUATIONS, page + ".md"))
    first = re.search(r"^## ", text, re.M)
    header = text[:first.start()].strip() if first else text.strip()
    sections = []
    for m in re.finditer(r"^## ([^\n]*)\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        blocks = [(b.group(1), b.group(0).strip()) for b in
                  re.finditer(r"^### ([^\n]*)\n.*?(?=^### |\Z)", m.group(2), re.M | re.S)]
        sections.append((m.group(1).strip(), m.group(0).strip(), blocks))
    return header, sections


_SRC_TAG = re.compile(r"\s*\[(?:(?:yt|rd)-[^\]]*|[a-z0-9]+(?:-[a-z0-9]+){2,}(?:,\s*[^\]]*)?)\](?!\()")


def _strip_ids(text):
    """Drop internal source ids ([yt-...], [rd-... c:...], [lane-guide-paz]) a model cannot use; the counts and
    names in 'Who says it' stay."""
    text = _SRC_TAG.sub("", text)
    text = re.sub(r"\(\s*(?:OP)?\s*,?\s*\)", "", text)
    text = re.sub(r",\s*\)", ")", text)
    text = re.sub(r"[ \t]+([,.;:])", r"\1", text)
    return re.sub(r"[ \t]{2,}", " ", text)


SECTION_FULL = 9000     # characters: a longer opinion section comes back in short form


def t_opinion(inp):
    text = _strip_ids(_opinion(inp))
    # the page header's note on source-tag formats describes ids this view drops
    return re.sub(r"Opinion layer\. Paraphrased from .*?older tags\)\.\s*", "", text, flags=re.S)


def _opinion(inp):
    page = _str(inp, "page", True)
    if page not in OPINION_PAGES:
        raise ToolError(f"unknown page '{page}'; pages: " + "; ".join(f"{k} ({v})" for k, v in OPINION_PAGES.items()))
    section = _str(inp, "section")
    find = _str(inp, "find")
    header, sections = _page_parts(page)
    src = f"playbook/situations/{page}.md"
    if section:
        hits = [s for s in sections if section.lower() in s[0].lower()]
        if not hits:
            raise ToolError(f"no section matching '{section}' on {src}; sections: " + "; ".join(s[0] for s in sections))
        body = "\n\n".join(s[1] for s in hits[:2])
        if len(_strip_ids(body)) > SECTION_FULL:
            # too long to send whole: each principle's title, principle and source count; 'find' opens one in full
            parts = []
            for sname, text, blocks in hits[:2]:
                intro = text.split("\n### ", 1)[0]
                parts.append(intro)
                for title, block in blocks:
                    keep = [ln for ln in re.split(r"\n(?=- \*\*)", block) if ln.startswith(("### ", "- **Principle**",
                                                                                      "- **Who says it**"))]
                    who = [ln for ln in keep if ln.startswith("- **Who says it**")]
                    keep = [ln for ln in keep if not ln.startswith("- **Who says it**")]
                    if who:
                        m = re.match(r"(- \*\*Who says it\*\*:[^:]*(?::[^:]*?\)(?=:))?)", who[0].replace("\n", " "))
                        keep.append((m.group(1) if m else who[0][:200]) + " (names: 'find')")
                    parts.append("\n".join(keep))
            return (f"{src}, section(s) matching '{section}', SHORT FORM: the whole section is {len(_strip_ids(body)):,} "
                    f"characters, so each principle shows its statement and source count only. Reasons, checkable facts, "
                    f"names and who disagrees: call again with 'find' and words from a principle's title.\n\n"
                    f"{header}\n\n" + "\n\n".join(parts))
        return f"{src}, section(s) matching '{section}'\n\n{header}\n\n{body}"
    if find:
        words = [w.lower() for w in find.split()]
        hits = []
        for sname, _, blocks in sections:
            for title, block in blocks:
                if all(w in block.lower() for w in words):
                    hits.append(f"(under: {sname})\n{block}")
        if not hits:
            raise ToolError(f"no principle on {src} contains all of {words}; try fewer words, a 'section', or no "
                            "argument for the contents")
        more = f"\n\n({len(hits) - 5} more principles match; narrow 'find')" if len(hits) > 5 else ""
        return f"{src}, principles containing {words}\n\n{header}\n\n" + "\n\n".join(hits[:5]) + more
    toc = []
    for sname, _, blocks in sections:
        toc.append(f"## {sname}")
        toc += [f"   - {t}" for t, _ in blocks]
    return (f"{src}: contents (call again with 'section' for a whole section or 'find' for principles containing "
            f"words)\n\n{header}\n\n" + "\n".join(toc))


# ------------------------------------------------------------------ definitions (sorted by name: deterministic)
PCT = {"anyOf": [{"type": "number"}, {"type": "array", "items": {"type": "number"}}]}

TOOLS = [
    ({"name": "ability_numbers",
      "description": (
          "An ability's (or an item's) real numbers for one build state: cooldown, duration, range, charges, every "
          "effect's size and duration (including each damage line, and executes with their health threshold), and "
          "uptime, each with the steps that produced it and how each step is known "
          "(game file, wiki rule, our inference). Use it when the answer turns on a timer or a number of one ability "
          "(how long a stun lasts on you after debuff resist, how much a duration item extends an enemy's slow, "
          "whether cooldown reduction makes an ability's uptime matter). Percentages are totals for the holder; "
          "give a list to combine several sources. Pass the holder's state, not yours, when asking about an enemy."),
      "input_schema": {"type": "object", "properties": {
          "name": {"type": "string", "description": "ability or item name, e.g. 'Static Charge', 'Sleep Dagger', 'Cold Front'"},
          "spirit_power": {"type": "number", "description": "the holder's Spirit Power (default 0)"},
          "tier": {"type": "integer", "description": "ability upgrades the holder owns, 0-3 (default 0)"},
          "duration_pct": dict(PCT, description="holder's ability duration bonus %, e.g. 22 for Duration Extender"),
          "cdr_pct": dict(PCT, description="holder's ability cooldown reduction %"),
          "range_pct": dict(PCT, description="holder's ability range bonus %"),
          "radius_pct": dict(PCT, description="holder's ability radius bonus % (defaults to range_pct)"),
          "bonus_charges": {"type": "integer", "description": "extra charges (Extra Charge on a charged ability)"},
          "charge_delay_pct": dict(PCT, description="faster time between charges %"),
          "target_debuff_resist_pct": dict(PCT, description="the target's debuff resist % (shortens debuff durations)"),
          "target_spirit_resist_pct": dict(PCT, description="the target's spirit resist %: adds each spirit damage "
                                                            "line's value against that target"),
          "target_bullet_resist_pct": dict(PCT, description="the target's bullet resist % (bullet damage lines)"),
          "item_cdr_pct": dict(PCT, description="item cooldown reduction % (items only)")},
          "required": ["name"], "additionalProperties": False}},
     t_ability_numbers),
    ({"name": "calculator",
      "description": (
          "The build calculator (game files, build 6913). Give a hero, total souls earned and owned items; with "
          "'candidates' it adds each candidate in turn and prints what changes: gun DPS, ability cooldowns, "
          "durations, uptime and damage, item damage, max HP, resists, effective HP, per 1,000 souls, the "
          "investment threshold it crosses, the fight assumptions each number rests on with the change at their "
          "low and high end, and a 'no number for' line for what the item does that has no number. With a "
          "'target_hero' (plus its souls and items) damage is against that enemy's resists and HP. Call it when a "
          "buy decision depends on how much an item actually adds for this hero and build; skip it when the "
          "answer does not turn on a number. Without candidates it prints the full report of the current build."),
      "input_schema": {"type": "object", "properties": {
          "hero": {"type": "string", "description": "the hero whose build this is, e.g. 'Celeste'"},
          "souls": {"type": "integer", "description": (
              "the hero's souls for level purposes: net worth as the match record gives it minus the 600 every hero "
              "starts with (the record's level matches the game's soul thresholds on that number). Sets level and "
              "boons through the game's soul-unlock table; the result prints the level used. Default: cost of the "
              "items. Give this or 'level'.")},
          "level": {"type": "integer", "description": "hero level 1-36 instead of souls (level 1 = 0 boons)"},
          "items": {"type": "array", "items": {"type": "string"}, "description": "items owned now, by shop name"},
          "candidates": {"type": "array", "items": {"type": "string"},
                         "description": "items to compare, each added alone to the current build"},
          "ability_tiers": {"type": "array", "items": {"type": "integer"},
                            "description": "upgrade tiers of abilities 1-4, e.g. [1, 2, 0, 1]. Not given: all 0 "
                                           "is assumed and the result says so (ability damage then reads as T0)"},
          "imbue": {"type": "array", "items": {"type": "string"},
                    "description": "imbued items as 'Item:slot' or 'Item:Ability name', e.g. 'Mystic Expansion:3' "
                                   "or 'Mystic Expansion:Radiant Daggers'. An owned imbue item with no target is "
                                   "put on ability 1 and the result says so loudly"},
          "damage_mix": {"type": "object", "additionalProperties": {"type": "number"},
                         "description": "shares of the damage you take by type, e.g. {\"bullet\": 54, \"spirit\": 40, "
                                        "\"melee\": 6, \"other\": 0} (any scale; from the match record's window): "
                                        "adds effective HP against that mix ('other' is left out and said so)"},
          "target_hero": {"type": "string", "description": "the enemy to measure damage against"},
          "target_souls": {"type": "integer", "description": "the enemy's souls (default: same as yours)"},
          "target_items": {"type": "array", "items": {"type": "string"}, "description": "the enemy's items"},
          "assume": {"type": "object", "additionalProperties": {"type": "number"},
                     "description": "override fight assumptions, e.g. {\"fight_s\": 20, \"hs_rate\": 0.4}; the "
                                    "report lists the names in use"},
          "full_report": {"type": "boolean", "description": "with candidates, also print the full current-build report (longer)"}},
          "required": ["hero"], "additionalProperties": False}},
     t_calculator),
    ({"name": "interaction",
      "description": (
          "How one item or ability interacts with one specific ability or item: does Dispel Magic remove Static "
          "Charge, does Metal Skin block Fixation, does Duration Extender lengthen it. Prints each effect of the "
          "source with the answer's mode (confirmed / confirmed (wiki) / by rule / inferred / activation blocked / "
          "unknown) and its conditions. Use it to check a specific counter before recommending it."),
      "input_schema": {"type": "object", "properties": {
          "answer": {"type": "string", "description": "the proposed answer or modifier, e.g. 'Dispel Magic'"},
          "source": {"type": "string", "description": "the ability or item it acts on, e.g. 'Static Charge'"}},
          "required": ["answer", "source"], "additionalProperties": False}},
     t_interaction),
    ({"name": "lookup",
      "description": (
          "The full fact card of a hero, item, ability or effect from the structured ontology (game files, tooltip "
          "text, wiki rows), with citations. Items also get their shop text including Enhanced / Corrupted lines "
          "and what they upgrade into. Use it when the prompt's compact card or item line is not enough, e.g. an "
          "enemy ability's upgrade tiers or what an item's active does exactly."),
      "input_schema": {"type": "object", "properties": {
          "name": {"type": "string", "description": "a hero, item, ability or effect name, e.g. 'Haze', 'Metal Skin', 'Sleep Dagger', 'sleep'"},
          "kind": {"type": "string", "enum": ["hero", "item", "ability", "effect"],
                   "description": "what the name is; leave out to try each"}},
          "required": ["name"], "additionalProperties": False}},
     t_lookup),
    ({"name": "opinion",
      "description": (
          "Open an opinion page: what video creators, written guides and Reddit commenters say to do in a game "
          "state, with their reasons, who says it and who disagrees. Opinion, not fact. Call with just 'page' for "
          "its contents, with 'section' for one state, or 'find' for the principles containing some words. Use it "
          "when the prompt's short opinion block does not cover the state you are looking at, or to see the "
          "opposing view. Pages: " + "; ".join(f"{k} ({v})" for k, v in OPINION_PAGES.items())),
      "input_schema": {"type": "object", "properties": {
          "page": {"type": "string", "enum": sorted(OPINION_PAGES)},
          "section": {"type": "string", "description": "words from a section heading, e.g. 'Enemy leans gun'"},
          "find": {"type": "string", "description": "words every returned principle must contain, e.g. 'Metal Skin'"}},
          "required": ["page"], "additionalProperties": False}},
     t_opinion),
    ({"name": "what_answers",
      "description": (
          "What answers an enemy: give 'hero' for every effect of that hero's kit that works against you with the "
          "shop items that block, remove or reduce each one; or 'effect' (stun, sleep, slow, healing reduction, "
          "bullet resist shred...) with an optional 'source' ability or item, which adds the source's exceptions "
          "(ultimates, no-cleanse flags). Each answer carries how it is known and its conditions."),
      "input_schema": {"type": "object", "properties": {
          "hero": {"type": "string", "description": "an enemy hero, e.g. 'Haze'"},
          "effect": {"type": "string", "description": "an effect name, e.g. 'stun'"},
          "source": {"type": "string", "description": "with 'effect': the ability or item applying it, e.g. 'Static Charge'"}},
          "additionalProperties": False}},
     t_what_answers),
]
TOOLS.sort(key=lambda t: t[0]["name"])
FUNCS = {d["name"]: f for d, f in TOOLS}
SCHEMA_KEYS = {d["name"]: list(d["input_schema"]["properties"]) for d, _ in TOOLS}
# names a model reaches for that mean an argument under another name: accepted, mapped
ALIASES = {"ability_numbers": {"target_resist_pct": "target_debuff_resist_pct", "spirit": "spirit_power"},
           "calculator": {"tiers": "ability_tiers"}}


def definitions():
    """Tool definitions for the request (a fresh copy, sorted by name, so the cached prefix is byte-stable)."""
    return json.loads(json.dumps([d for d, _ in TOOLS]))


def run_tool(name, inp, cap=RESULT_CAP):
    """-> {"content": str, "is_error": bool}. Never raises."""
    fn = FUNCS.get(name)
    if fn is None:
        return {"content": f"error: no tool named '{name}'. Tools: {', '.join(FUNCS)}", "is_error": True}
    if not isinstance(inp, dict):
        return {"content": "error: the tool input must be a JSON object", "is_error": True}
    known = SCHEMA_KEYS[name]
    inp = dict(inp)
    mapped = []
    for alias, right in ALIASES.get(name, {}).items():
        if alias in inp and right not in inp:
            inp[right] = inp.pop(alias)
            mapped.append(f"'{alias}' read as '{right}'")
    bad = [k for k in inp if k not in known]
    if bad:
        return {"content": f"error from {name}: unknown argument(s) {', '.join(bad)}; this tool takes: "
                           f"{', '.join(known)}", "is_error": True}
    try:
        text = fn(inp)
    except ToolError as e:
        return {"content": f"error from {name}: {e}", "is_error": True}
    except Exception as e:                                   # a bug in the underlying code: report, do not crash
        return {"content": f"error from {name} (internal, {type(e).__name__}): {e}. Try other arguments or answer "
                           "without this tool.", "is_error": True}
    text = f"{KIND[name]}\n" + (f"(argument {', '.join(mapped)})\n" if mapped else "") + text.strip()
    if len(text) > cap:
        cut = text[:cap].rsplit("\n", 1)[0].rstrip()
        text = (cut + f"\n[RESULT CUT: {len(text) - len(cut):,} of {len(text):,} characters not shown. For the rest: "
                f"{CUT_HINT.get(name, 'a narrower question')}.]")
    return {"content": text, "is_error": False}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return
    if a[0] == "--list":
        for d in definitions():
            print(f"{d['name']}: {d['description'].split('. ')[0]}.")
        return
    if a[0] == "--item-index":
        print(item_index())
        return
    if a[0] == "--definitions":
        print(json.dumps(definitions(), indent=1, ensure_ascii=False))
        return
    try:
        inp = json.loads(a[1]) if len(a) > 1 else {}
    except ValueError as e:
        raise SystemExit(f"input is not JSON: {e}")
    r = run_tool(a[0], inp)
    print(("ERROR " if r["is_error"] else "") + r["content"])


if __name__ == "__main__":
    main()
