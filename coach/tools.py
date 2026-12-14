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

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from game.errors import InputError  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)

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
                   "UNSETTLED RULE (no file value, no wiki statement); [wiki] marks a rule from deadlock.wiki. A "
                   "'conditional:' line is resist counted as a share of the fight (while shielded, below 50% HP) "
                   "with the share it assumes. Heals from actives are reported apart, not in EHP. 'no "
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
    "what_answers": ("[kind: GAME FACTS about counters. How each answer is known: 'confirmed' = the game text "
                     "names this effect; 'confirmed (wiki)' = a general rule plus a wiki row naming the pair; 'by "
                     "rule' = only a general rule covers it (likely, unproven); 'inferred' = linked through a stat; "
                     "'not removed (wiki)' / 'gets through (wiki)' = a named exception. Conditions (active, "
                     "'activate before it lands', distances) are in each line or under 'detail'. For a hero: its "
                     "kit's effects, then its abilities' damage by type (base kit, no items) with what is specific "
                     "to its hits; the ranked shop answers per damage type are behind effect 'spirit damage' / "
                     "'bullet damage' / 'melee damage'.]"),
    "interaction": ("[kind: GAME FACTS about one pair, with the same answer modes as what_answers (confirmed / "
                    "confirmed (wiki) / by rule / inferred / activation blocked / unknown). Damage the source deals "
                    "is listed as its own effect, so a resist or a damage-cut proc shows up against it; a threshold "
                    "proc says at what Spirit Power the source's hit clears the threshold.]"),
    "opinion": ("[kind: OPINION, not fact: what video creators, written guides and Reddit commenters say, "
                "paraphrased, with who says it. Evidence to weigh, not instructions. Game numbers come from the fact "
                "tools, never from this page. Source ids are left out.]"),
}

KIND_SHOP = ("[kind: GAME FACTS about counters, shop form. 'confirmed' = the game text names the effect; '(wiki)' = "
             "a wiki row names the pair; 'by rule' = a general rule only (likely, unproven); 'inferred' = linked "
             "through a stat. Conditions per effect: drop 'budget'.]")
KIND_BRIEF = ("[kind: GAME FACTS + ARITHMETIC (game files, calc/deadlock_calc.py), brief form. IF [...] = rests on "
              "a fight assumption; *unsettled = a rule with no file or wiki value; 'not valued' = no number for "
              "it. Cannot see positioning, teammates or tempo. Long form: 'detail'.]")
RESULT_CAP = 12000      # characters per tool result (a cut result says so, and how to get the rest)
CUT_HINT = {
    "calculator": "fewer 'candidates' per call, or leave out 'detail' / 'full_report'",
    "opinion": "'find' with more words, or a 'section' with more of its heading",
    "what_answers": "leave out 'detail', or 'effect' (one effect) instead of 'hero', or 'interaction' for one pair; for an effect, add 'source'",
    "lookup": "'kind' to pick one card, or ability_numbers for one ability",
    "ability_numbers": "fewer list entries",
    "interaction": "leave out 'detail', or a narrower 'source'",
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
        from calc import deadlock_calc as c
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
    """Run fn with stdout / stderr captured; an InputError (the calculator's way of saying 'unknown name') or a
    SystemExit from its argument checks becomes a ToolError with its message, rewritten by `errors` into this tool's
    terms."""
    out, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            r = fn(*a, **kw)
    except (SystemExit, InputError) as e:
        code = e.code if isinstance(e, SystemExit) else str(e)
        msg = code if isinstance(code, str) else (err.getvalue().strip().splitlines() or ["exited"])[-1]
        raise ToolError(errors(msg) if errors else msg)
    return out.getvalue(), r


# ------------------------------------------------------------------ the tools
DETAIL_MAX = 2   # candidates per long-form result; the rest come back in the brief form (10k characters for 3)


def t_calculator(inp):
    cands = inp.get("candidates")
    if inp.get("detail") and not inp.get("full_report") and isinstance(cands, list) and len(cands) > DETAIL_MAX:
        # split: the long form for the first two, the brief form for the rest, said at the top
        long_ = _calculator(dict(inp, candidates=cands[:DETAIL_MAX]))
        rest = _calculator(dict(inp, candidates=cands[DETAIL_MAX:], detail=False, brief=True))
        rest = "\n".join(ln for ln in rest.splitlines() if ln.startswith("- "))
        return (f"LONG FORM FOR {', '.join(cands[:DETAIL_MAX])} ONLY (the long form takes {DETAIL_MAX} candidates "
                f"per call; ask again with the others for theirs). The others, brief form:\n{rest}\n\n{long_}")
    return _calculator(inp)


def _calculator(inp):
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
    fs = inp.get("free_slots")
    if fs is not None:
        if not (isinstance(fs, int) and 0 <= fs <= 16):
            raise ToolError("'free_slots' is the number of empty item slots, an integer 0-16 (0 = full)")
        argv += ["--free-slots", str(fs)]
    sell = _str(inp, "sell")
    if sell:
        if fs is None:
            raise ToolError("'sell' goes with 'free_slots': give free_slots (0 when the slots are full)")
        argv += ["--sell", sell]
    tiers = _own_tiers(inp)
    if tiers is not None:
        argv += ["--tiers", ",".join("L" if t < 0 else str(t) for t in tiers)]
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
    pk = _pickups(inp, "pickups")
    if pk:
        argv += ["--pickups", ",".join(f"{k}={v:g}" for k, v in pk.items())]
    th = _str(inp, "target_hero")
    if th:
        argv += ["--target", th]
        ts = _num(inp, "target_souls")
        if ts is not None:
            argv += ["--target-souls", str(int(ts))]
        ti = _list(inp, "target_items")
        if ti:
            argv += ["--target-items", *ti]
        tt = inp.get("target_tiers")
        if tt is not None:
            if not (isinstance(tt, list) and len(tt) == 4 and all(isinstance(t, int) and 0 <= t <= 3 for t in tt)):
                raise ToolError("'target_tiers' is four integers 0-3, the target's abilities 1-4, e.g. [2, 1, 1, 3]")
            argv += ["--target-tiers", ",".join(map(str, tt))]
    elif inp.get("target_items") or inp.get("target_souls") is not None or inp.get("target_tiers") is not None:
        raise ToolError("'target_items' / 'target_souls' / 'target_tiers' need 'target_hero'")
    att = inp.get("attacker_items")
    if att is not None:
        if not isinstance(att, list) or any(not isinstance(x, str) for x in att):
            raise ToolError("'attacker_items' is a list of item names (the items of the enemies hitting you); [] = none")
        argv += ["--attacker-items", *att]
    es = inp.get("enemy_shred")
    if es is not None:
        if not isinstance(es, dict) or any(k not in ("bullet", "spirit") or isinstance(v, bool) or
                                           not isinstance(v, (int, float)) or v < 0 for k, v in es.items()):
            raise ToolError("'enemy_shred' is an object of resist shred on you in percent, keys bullet / spirit, e.g. "
                            "{\"spirit\": 14} (hero abilities' shred such as Slice and Dice goes here)")
        if es:
            argv += ["--enemy-shred", ",".join(f"{k}={float(v):g}" for k, v in es.items())]
    assume = inp.get("assume") or {}
    if not isinstance(assume, dict):
        raise ToolError("'assume' must be an object of name: number")
    if assume:
        bad = [k for k in assume if k not in c.ASSUMPTIONS]
        if bad:
            raise ToolError(f"unknown assumption(s) {bad}; known: {', '.join(c.ASSUMPTIONS)}")
        argv += ["--assume", *[f"{k}={float(v):g}" for k, v in sorted(assume.items())]]
    detail = bool(inp.get("detail")) or bool(inp.get("full_report"))
    if cands and inp.get("brief") and not detail:
        argv.append("--brief")
    elif cands and not detail:
        argv.append("--compact")
    text, _ = _captured(c.main, argv, errors=_calc_error)
    if cands and detail and not inp.get("full_report"):
        lines = text.splitlines()
        keep = [ln for ln in lines if ln.startswith(("target:", "note:"))]
        head = next((ln for ln in lines if " | souls " in ln), None)
        if head:
            keep.append(head)
        i = next((n for n, ln in enumerate(lines) if ln.startswith("COMPARE for")), None)
        keep += _tight_compare(lines[i:]) if i is not None else lines
        text = "\n".join(keep)
    if inp.get("brief"):
        return text.strip()
    return f"calculator {' '.join(json.dumps(a) if ' ' in a else a for a in argv)}\n{text.strip()}"


def _own_tiers(inp):
    """'ability_tiers' [t1..t4] (0-3; -1 or null = not unlocked) and 'locked_abilities' [slots] -> a list or None."""
    tiers = inp.get("ability_tiers")
    locked = inp.get("locked_abilities") or []
    if not (isinstance(locked, list) and all(isinstance(x, int) and 1 <= x <= 4 for x in locked)):
        raise ToolError("'locked_abilities' is a list of ability slots 1-4 not unlocked yet, e.g. [4]")
    if tiers is not None:
        if not (isinstance(tiers, list) and len(tiers) == 4 and all(
                t is None or (isinstance(t, int) and not isinstance(t, bool) and -1 <= t <= 3) for t in tiers)):
            raise ToolError("'ability_tiers' must be four values for abilities 1-4 in order: 0-3 upgrades, or -1 / "
                            "null for an ability not unlocked yet, e.g. [1, 0, 1, -1]")
        tiers = [-1 if t is None else t for t in tiers]
    elif locked:
        tiers = [0, 0, 0, 0]
    if tiers is not None:
        tiers = [-1 if i + 1 in locked else t for i, t in enumerate(tiers)]
    return tiers


def _pickups(inp, key):
    """{pickup key: number} from an object argument, checked against the calculator's accepted keys."""
    v = inp.get(key)
    if v is None:
        return {}
    ok = list(calc().PICKUP_CHANNELS) + ["move_speed", "clip_pct"]
    if not isinstance(v, dict) or any(k not in ok or isinstance(x, bool) or not isinstance(x, (int, float))
                                      for k, x in v.items()):
        raise ToolError(f"'{key}' is an object of permanent pickup totals, keys {', '.join(ok)}, e.g. "
                        "{\"health\": 40, \"spirit_power\": 5} (match facts list them under 'Permanent pickups')")
    return {k: float(x) for k, x in v.items()}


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
    return (msg.replace("--tiers", "'ability_tiers'").replace("--imbue", "'imbue'").replace("--damage-mix", "'damage_mix'")
            .replace("pickups take", "'pickups' takes"))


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
                ("target_bullet_resist_pct", "target_bullet_resist_pct", True),
                ("weapon_damage_pct", "weapon_pct", False), ("light_melee", "light_melee", False),
                ("heavy_melee", "heavy_melee", False))


def _holder_build(hero, items, souls=None, level=None, tiers=None, imbue=(), pickups=None):
    """The calculator's own numbers for a build: (R, D, hero key, souls, level). Items are collapsed (an upgrade
    consumes its component), conditional items averaged with the default fight assumptions."""
    c = calc()
    D = c.Data(c.DEFAULT_DATA)

    def find(fn, n, what):
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                return fn(n)
        except InputError as e:
            raise ToolError(_calc_error(str(e)))
    hk = find(D.find_hero, hero, "hero")
    keys = [find(D.find_item, n, "item") for n in items]
    keys, notes = D.collapse_components(list(dict.fromkeys(keys)))
    _holder_build.notes = notes
    if souls is not None and level is not None:
        raise ToolError("give the holder's souls or level, not both")
    if level is not None:
        souls = D.souls_for_level(int(level))
    elif souls is None:
        souls = sum(D.shop[k]["Cost"] for k in keys)
    im = {}
    for x in imbue or []:
        k, slot = find(lambda t: c.parse_imbue(D, hk, t), x, "imbue target")
        if slot is not None:
            im[k] = slot
    R = c.compute(D, hk, keys, D.boons_from_souls(souls), tuple(tiers or (0, 0, 0, 0)), imbue=im,
                  pickups=pickups or None)
    lvl = sum(1 for r in D.souls_rows if r["RequiredSouls"] <= souls)
    return R, D, hk, keys, souls, lvl, im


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
    items = _list(inp, "holder_items")
    hsouls, hlevel = _num(inp, "holder_souls"), _num(inp, "holder_level")
    hhero = _str(inp, "holder_hero")
    head = ""
    if items or hsouls is not None or hlevel is not None or hhero:
        # the holder's Spirit Power (and ability duration / cooldown / range bonuses) from its build, through the
        # calculator's own rules, unless given
        try:
            sid = q._find(name, "ability", "item")
        except (ValueError, KeyError) as e:
            raise ToolError(str(e).strip("'\""))
        slot = q.slots.get(sid)
        owner = q._name(slot["s"]) if slot else None
        hero = hhero or owner
        if not hero:
            raise ToolError("for an item, give 'holder_hero' with 'holder_items' (whose build it is)")
        tiers = [0, 0, 0, 0]
        if slot and "tier" in kw:
            tiers[slot["q"]["slot"] - 1] = int(kw["tier"])
        R, D, hk, keys, souls, lvl, im = _holder_build(hero, items, hsouls, hlevel, tiers, _list(inp, "holder_imbue"),
                                                       _pickups(inp, "holder_pickups"))
        a = next((x for x in R["abilities"] if slot and str(x["slot"]) == str(slot["q"]["slot"])), None)
        sp = a["sp_eff"] if a else R["spirit_power"]
        panel, fight = R["panel"]["spirit_power"], R["spirit_power"]
        parts = f"stat panel {panel:.1f}"
        if abs(fight - panel) > 0.05:
            parts += f" + conditional items averaged {fight - panel:+.1f} [assumption]"
        if abs(sp - fight) > 0.05:
            parts += f" + imbued on this ability {sp - fight:+.1f} [file]"
        used = []
        if "spirit" in kw:
            used.append(f"Spirit Power {kw['spirit']:g} as given (the build gives {sp:.1f} = {parts})")
        else:
            kw["spirit"] = round(sp, 2)
            used.append(f"Spirit Power {sp:.1f} = {parts}")
        if "weapon_pct" not in kw:
            kw["weapon_pct"] = round(R["weapon_pct"], 2)
            used.append(f"bonus weapon damage {R['weapon_pct']:.0f}% (items + Weapon investment, conditional items "
                        f"averaged [assumption]; the stat panel shows {R['panel']['weapon_pct']:.0f}%)")
        if "boons" not in kw:
            kw["boons"] = R["boons"]
        for k_, lab in (("light_melee", "light melee"), ("heavy_melee", "heavy melee")):
            if k_ not in kw:
                kw[k_] = round(R[k_], 1)
        used.append(f"melee {R['light_melee']:.0f} light / {R['heavy_melee']:.0f} heavy; {R['boons']} boons")
        if a:
            if a["duration"] and "duration_pct" not in kw and a["duration"][0]:
                d = (a["duration"][1] / a["duration"][0] - 1) * 100
                if abs(d) > 1e-6:
                    kw["duration_pct"] = round(d, 3)
                    used.append(f"ability duration +{d:.1f}%")
            if a["cdr"] and "cdr_pct" not in kw:
                kw["cdr_pct"] = round(a["cdr"] * 100, 3)
                used.append(f"cooldown reduction {a['cdr'] * 100:.1f}%")
            if a["cast_range"] and "range_pct" not in kw and a["cast_range"][0]:
                r = (a["cast_range"][1] / a["cast_range"][0] - 1) * 100
                if abs(r) > 1e-6:
                    kw["range_pct"] = round(r, 3)
                    used.append(f"range +{r:.1f}%")
        imb = [D.shop[k]["Name"] for k, sl in im.items() if slot and sl == slot["q"]["slot"]]
        unimb = [D.shop[k]["Name"] for k in keys if D.shop[k].get("IsImbue") and k not in im]
        head = (f"holder build [file, through calc/deadlock_calc.py]: {D.heroes[hk]['Name']}, souls {souls:,} -> level "
                f"{lvl}, items {', '.join(D.shop[k]['Name'] for k in keys) or 'none'}"
                + (f", imbued on this ability: {', '.join(imb)}" if imb else "")
                + f" -> used: {'; '.join(used)}. Conditional items averaged over a 10 s fight [assumption]. The stat "
                  f"panel is what a match record's tech_power measures (it never includes imbues, which apply to one "
                  f"ability; for this ability use the total). A record sample can read lower than this panel when "
                  f"items were bought in the last ~60 s (their investment step shows later [record: "
                  f"calc/record_check.py]) or when owned items are counted that were bought after the sample: check "
                  f"the purchase times against the record's time."
                + (f" NOT COUNTED on this ability: {', '.join(unimb)} (imbue item with no target given: "
                   f"'holder_imbue', e.g. '{unimb[0]}:{q._name(sid)}')" if unimb else "")
                + ("" if "tier" in kw else " Tier not given: 0 assumed.")
                + "".join(f" Note: {n}." for n in _holder_build.notes) + "\n")
    if inp.get("locked"):
        return (f"NOT UNLOCKED: {name} is not learned yet (given as 'locked'): it has no numbers in a fight now. "
                f"Leave out 'locked' for what it does once unlocked.")
    if "tier" not in kw and not head:
        head = "Tier not given: 0 assumed (no upgrades); give 'tier' for the holder's real numbers.\n"
    try:
        return head + q.ability_numbers_text(name, **kw)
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
            text += "\n\n" + _upgrade_path(name, _list(inp, "owned_items"))
        elif inp.get("owned_items") and fn is q.hero_card:
            text += "\n('owned_items' is for an item lookup; ignored here)"
        return text
    raise ToolError(f"Unknown item, hero, ability, effect or hero weapon '{name}'. Give a shop item, a hero, one "
                    f"of a hero's abilities or guns (e.g. 'Busted Flush'), or an effect such as 'stun'; facts not in "
                    f"the game files are unknown.")


def _upgrade_path(name, owned):
    """What an item builds from and into, and what you pay for it given what you own [file: Components; an upgrade
    pays the difference over the owned component, record: calc/record_check.py --upgrades]."""
    c = calc()
    D = c.Data(c.DEFAULT_DATA)
    try:
        k = D.find_item(name)
        own = [D.find_item(n) for n in owned]
    except InputError as e:
        raise ToolError(str(e).replace("Try --list-items", "give item names as in the shop"))
    it = D.shop[k]
    direct = [x for x in (it.get("Components") or []) if x in D.shop]
    chain = [x for x in D.shop if k in D.builds_into.get(x, ()) and x not in direct and x != k]
    frm = direct
    into = sorted((x for x in D.builds_into.get(k, ()) if x in D.shop), key=lambda x: D.shop[x]["Cost"])
    lines = [f"Upgrade path [file: Components; an upgrade pays the difference over an owned component, record]:"]
    lines.append(f"  builds from: " + (", ".join(f"{D.shop[x]['Name']} ({D.shop[x]['Cost']:,})" for x in frm) or "nothing (a base item)")
                 + (f"; which builds from {', '.join(D.shop[x]['Name'] + ' (' + format(D.shop[x]['Cost'], ',') + ')' for x in chain)}"
                    if chain else ""))
    lines.append(f"  builds into: " + (", ".join(f"{D.shop[x]['Name']} ({D.shop[x]['Cost']:,})" for x in into) or "nothing"))
    # siblings: other upgrades of the same component; the component is consumed by whichever is bought first
    for comp in direct:
        sib = sorted((x for x in D.builds_into.get(comp, ()) if x in D.shop and x != k), key=lambda x: D.shop[x]["Cost"])
        if sib:
            lines.append(f"  same family: {', '.join(D.shop[x]['Name'] for x in sib)} also build{'s' if len(sib) == 1 else ''} from "
                         f"{D.shop[comp]['Name']}: buying one consumes it, so the other costs its full list price "
                         f"[file: Components]")
    if owned:
        res = c._candidate(D, own, it["Name"])[1]
        if isinstance(res, str):
            lines.append(f"  given your items: {it['Name']} {res}")
            for x in into:
                r2 = c._candidate(D, own, D.shop[x]["Name"])[1]
                if not isinstance(r2, str):
                    lines.append(f"  {D.shop[x]['Name']} from here: you pay {r2[1]:,}")
        else:
            lines.append(f"  given your items ({', '.join(D.shop[x]['Name'] for x in own) or 'none'}): you pay "
                         f"{res[1]:,} for {it['Name']}" + (f" (list {it['Cost']:,} less your "
                         f"{', '.join(D.shop[x]['Name'] for x in res[2])}; it is consumed and its slot freed)" if res[2]
                         else " (list price: you own none of its components)"))
            for x in into:
                r2 = c._candidate(D, own + [k] if k not in own else own, D.shop[x]["Name"])[1]
                if not isinstance(r2, str):
                    lines.append(f"  then {D.shop[x]['Name']}: {r2[1]:,} more")
    else:
        lines.append("  give 'owned_items' (your items) for what you would pay")
    return "\n".join(lines)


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
    items = _list(inp, "hero_items")
    souls, level, sp = _num(inp, "hero_souls"), _num(inp, "hero_level"), _num(inp, "spirit_power")
    tiers = inp.get("ability_tiers")
    if tiers is not None and not (isinstance(tiers, list) and len(tiers) == 4 and
                                  all(isinstance(t, int) and 0 <= t <= 3 for t in tiers)):
        raise ToolError("'ability_tiers' must be four integers 0-3, abilities 1-4 in order")
    budget = _num(inp, "budget")
    owned = _list(inp, "owned_items")
    if effect and (budget is not None or owned):
        raise ToolError("'budget' and 'owned_items' go with 'hero'")
    if effect and (items or souls is not None or level is not None or tiers or sp is not None):
        raise ToolError("'hero_items', 'hero_souls', 'hero_level', 'ability_tiers' and 'spirit_power' go with 'hero'")
    try:
        if hero:
            build = None
            if items or souls is not None or level is not None or tiers or sp is not None:
                said = []
                if sp is None and (items or souls is not None or level is not None):
                    R, D, hk, keys, s_, lvl, _ = _holder_build(hero, items, souls, level, tiers)
                    sp = R["spirit_power"]
                    said.append(f"from the build: souls {s_:,} -> level {lvl}, items "
                                f"{', '.join(D.shop[k]['Name'] for k in keys) or 'none'}, through the calculator; "
                                f"imbues not counted")
                elif sp is not None:
                    said.append("given")
                else:
                    sp = 0.0
                    said.append("not given: 0 assumed")
                said.append("tiers given" if tiers else "tiers not given: 0 assumed")
                build = {"tiers": tiers or [0, 0, 0, 0], "spirit": round(sp, 1), "said": "; ".join(said)}
            text = q.answers_for_hero(hero, compact=not inp.get("detail"), build=build, items=items)
            if budget is not None or owned:
                return _answers_at_shop(text, budget, owned)
            return text
        kind = re.sub(r"\s+", " ", effect.lower().strip()).replace("weapon", "bullet").replace("gun", "bullet")
        kind = kind[:-len(" damage")] if kind.endswith(" damage") else kind
        if kind in ("bullet", "spirit", "melee") and not source and not inp.get("detail"):
            # the damage types: the ranked shop list (the row list is long and unranked; 'detail' gives it)
            return q.damage_type_text(kind)
        return q.answers_for_effect(effect, source=source)
    except (ValueError, KeyError) as e:
        raise ToolError(str(e).strip("'\""))


def _answers_at_shop(text, budget, owned):
    """The buy-time view of answers_for_hero: every item named as an answer, with what you pay given what you own
    (an upgrade pays the difference [record]), the ones you can pay for now first, each with the effects it
    answers and how it is known; owned answers; the rest on one line. The damage section is kept as it is."""
    c = calc()
    D = c.Data(c.DEFAULT_DATA)
    try:
        own = [D.find_item(n) for n in owned]
    except InputError as e:
        raise ToolError(str(e).replace("Try --list-items", "give item names as in the shop"))
    names = sorted(((k, D.shop[k]["Name"]) for k in D.shop), key=lambda x: -len(x[1]))
    head, body, dmg = [], [], []
    lines = text.splitlines()
    i = next((n for n, ln in enumerate(lines) if ln.startswith("Damage the kit")), len(lines))
    for ln in lines[:i]:
        (body if " → " in ln else head).append(ln)
    dmg = lines[i:]
    found = {}
    for ln in body:
        what, _, ans = ln.partition(" → ")
        what = what.split(" — ")[0].strip()
        for k, nm in names:
            for m in re.finditer(r"(?<![\w'])" + re.escape(nm) + r" \(([^)]*)\)", ans):
                how = m.group(1).split(",")[0]
                found.setdefault(k, {}).setdefault(what, how)
            if re.search(r"(?<![\w'])" + re.escape(nm) + r"(?![\w'])", ans) and k not in found:
                found.setdefault(k, {}).setdefault(what, "see line")
    now, later, have, minor = [], [], [], {}
    for k, effs in found.items():
        res = c._candidate(D, own, D.shop[k]["Name"])[1]
        # a slow is minor next to damage and hard crowd control: its answers go on one short line at the end
        major = {w: h for w, h in effs.items() if not _minor_effect(w)}
        for w, h in effs.items():
            if _minor_effect(w):
                pay = "owned" if isinstance(res, str) else f"{res[1]:,}"
                minor.setdefault(w, []).append(f"{D.shop[k]['Name']} {pay}" + (f" ({h})" if h != "confirmed" else ""))
        if not major:
            continue
        eff = "; ".join(f"{w} ({h})" for w, h in list(major.items())[:3]) + (f"; +{len(major) - 3} more" if len(major) > 3 else "")
        if isinstance(res, str):
            have.append(f"{D.shop[k]['Name']} ({res}): {eff}")
            continue
        _, pay, comps = res
        row = (pay, f"{D.shop[k]['Name']} pay {pay:,}" + (f" (upgrades your {', '.join(D.shop[x]['Name'] for x in comps)}; "
                                                          f"list price {D.shop[k]['Cost']:,})" if comps else "")
               + f": {eff}")
        (now if budget is None or pay <= budget else later).append(row)
    out = [head[0].split(":")[0] + ": answers to its kit and items (shop items)"] if head else []
    out.append(f"AT THE SHOP (budget {f'{budget:,.0f}' if budget is not None else 'not given'}; "
               f"owned: {', '.join(D.shop[k]['Name'] for k in own) or 'none given'}); an upgrade pays the difference "
               f"[record].")
    # what defines the threat first: the damage its abilities deal, its channels and what breaks them; then the
    # answers to that damage; then answers to its other effects; minor effects (slows) last and short
    # (2026-12-14: the line-of-sight line sat under price-ranked answers to a slow)
    out.append("THREAT, what deals the damage:")
    out += ["  " + ln for ln in dmg]
    out += [ln for ln in head if ln.startswith("CHANNEL")]
    q = query()
    for kind, tag in (("spirit", "  spirit:"), ("bullet", "  gun:")):
        if not any(ln.startswith(tag) for ln in dmg):
            continue
        rows = []
        for ln in q.damage_type_text(kind).splitlines():
            st = ln.strip().split(" — also shreds")[0]
            k = next((k for k, nm in names if st.startswith(nm + " ")), None)
            if not k or any(k == r[0] for r in rows):
                continue
            res = c._candidate(D, own, D.shop[k]["Name"])[1]
            if isinstance(res, str):
                rows.append((k, f"{st} [{res}]"))
            elif budget is None or res[1] <= budget:
                rows.append((k, f"{st} [pay {res[1]:,}" + (f", upgrades your {D.shop[res[2][0]]['Name']}" if res[2] else "") + "]"))
        if rows:
            out.append(f"{kind} damage answers in budget or owned (ranked by size; conditions as written): "
                       + " | ".join(r for _, r in rows[:5]))
    out.append("Answers to its effects (stuns, silences, item effects), affordable now, cheapest first:"
               if now else "Answers to its effects: none affordable now")
    out += ["  " + r for _, r in sorted(now)]
    if have:
        out.append("  you already own: " + " | ".join(have))
    if later:
        out.append("  not affordable yet: " + ", ".join(r.split(":")[0].replace(" pay", "") for _, r in sorted(later)))
    for w, its in minor.items():
        out.append(f"Minor ({w}: a slow, not damage): " + ", ".join(sorted(its)[:6])
                   + (f", +{len(its) - 6} more" if len(its) > 6 else "") + " (price; how known if not confirmed)")
    return "\n".join(out)


def _minor_effect(what):
    """An effect line that is a movement slow ('Lightning Ball · T2 slow'): minor next to damage and hard crowd
    control. Fire-rate slows are not movement slows and stay."""
    return bool(re.search(r"\bslow\b", what)) and "fire rate" not in what


def t_interaction(inp):
    q = query()
    ans = _str(inp, "answer", True)
    src = _str(inp, "source", True)
    try:
        return q.interaction(ans, src, compact=not inp.get("detail"))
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


# A source id: a video (yt-...), a Reddit thread (rd-..., reddit-...) or comment (c:...), or a slug-named guide
# (counter-video, farm-danscara, lane-guide-paz). A bracket holding only ids, comma-separated, is dropped whole;
# links ([x.md](...)) and kind tags ([inferred], [text], [wiki]) are not ids (no hyphen, or followed by a link).
_ID = r"(?:yt-[A-Za-z0-9_-]+|rd-[a-z0-9]+(?:\s+c:[a-z0-9]+)?|c:[a-z0-9]+|reddit(?:-[a-z0-9]+)+(?:\s+c:[a-z0-9]+)?|[a-z0-9]+(?:-[a-z0-9]+)+)"
_SRC_TAG = re.compile(r"\s*\[\s*" + _ID + r"(?:\s*,\s*" + _ID + r")*\s*,?\s*\](?!\()")


def _strip_ids(text):
    """Drop internal source ids ([yt-...], [rd-... c:...], [lane-guide-paz], [farm-danscara, yt-...]) a model cannot
    use; the counts and names in 'Who says it' stay."""
    text = _SRC_TAG.sub("", text)
    text = re.sub(r"\b(?:rd-[a-z0-9]+|reddit(?:-[a-z0-9]+)+)\s+commenter", "Reddit commenter", text)
    text = re.sub(r"\(\s*all\s+(?:rd|yt)-[^)]*\)", "", text)
    text = re.sub(r",?\s*\bc:[a-z0-9]{6,}\b", "", text)
    text = re.sub(r"\b(?:rd-[a-z0-9]{5,}|yt-[A-Za-z0-9_-]{6,})\b,?", "", text)
    text = re.sub(r"\(\s*(?:OP)?\s*,?\s*\)", "", text)
    text = re.sub(r",\s*\)", ")", text)
    text = re.sub(r"[ \t]+([,.;:])", r"\1", text)
    return re.sub(r"[ \t]{2,}", " ", text)


def _who_short(block):
    """'Who says it' in one line: the counts, the named creators by name, Reddit commenters as a count. Each
    principle carries its own names (a short form without them led to a line credited to a creator cited on a
    different page)."""
    m = re.search(r"- \*\*Who says it\*\*:(.*?)(?=\n- \*\*|\Z)", block, re.S)
    if not m:
        return None
    text = " ".join(m.group(1).split())
    head, _, rest = text.partition("):") if "):" in text else (text, "", "")
    counts = (head + ")") if rest else head
    names = []
    rest = re.sub(r"\([^()]*\)", "", rest)          # notes in brackets after a name
    for nm in re.findall(r"(?:^|\])\s*[,;]?\s*(?:and\s+)?([^\[\],;]+?)\s*\[", rest):
        nm = nm.strip(" ,;.")
        if not nm or "reddit" in nm.lower() or "commenter" in nm.lower():
            continue
        if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)+\s+author", nm):
            nm = "an unnamed guide author"
        if nm not in names:
            names.append(nm)
    out = f"- **Who says it**: {counts.strip()}"
    if names:
        out += f"; named: {', '.join(names)}"
    return out


OPINION_LEGEND = ("How to read: 'Who says it' counts named creators (videos, written guides; how many published "
                  "after the 2026-11-26 patch; how many state a rank, unverified) and Reddit commenters (with their "
                  "threads) separately; a thread counts once. 'Reason check' = the stated reason is not supported by "
                  "our fact pages.")
SECTION_FULL = 4500     # characters: a longer opinion section comes back in short form


def t_opinion(inp):
    return _strip_ids(_opinion(inp))


def _title(header):
    m = re.search(r"^# (.*)$", header, re.M)
    return m.group(1).strip() if m else ""


def _short_principles(blocks):
    parts = []
    for title, block in blocks:
        keep = [ln for ln in re.split(r"\n(?=- \*\*)", block) if ln.startswith(("### ", "- **Principle**",
                                                                              "- **Reason check**"))]
        who = _who_short(block)
        if who:
            keep.append(who)
        parts.append("\n".join(keep))
    return parts


def _opinion(inp):
    page = _str(inp, "page", True)
    if page not in OPINION_PAGES:
        raise ToolError(f"unknown page '{page}'; pages: " + "; ".join(f"{k} ({v})" for k, v in OPINION_PAGES.items()))
    section = _str(inp, "section")
    find = _str(inp, "find")
    header, sections = _page_parts(page)
    src = f"playbook/situations/{page}.md"
    head = f"{_title(header)}\n{OPINION_LEGEND}"
    if section:
        ql = section.lower().strip()
        words = re.findall(r"[a-z0-9]+", ql)

        def score(name):
            n = name.lower()
            if n == ql:
                return 3
            if n.startswith(ql) or re.search(r"\b" + re.escape(ql) + r"\b", n):
                return 2
            if ql in n or (words and all(w in n for w in words)):
                return 1
            return 0
        scored = sorted(((score(s[0]), i) for i, s in enumerate(sections) if score(s[0])), key=lambda x: (-x[0], x[1]))
        if not scored:
            raise ToolError(f"no section matching '{section}' on {src}; sections: " + "; ".join(s[0] for s in sections))
        best = scored[0][0]
        top = [sections[i] for sc, i in scored if sc == best]
        hit, near = top[0], [s[0] for s in top[1:]] + [sections[i][0] for sc, i in scored if sc < best]
        sname, body, blocks = hit
        more = (f"\n\nOther sections matching '{section}' (ask for one by its heading): " + "; ".join(near)) if near else ""
        if len(_strip_ids(body)) > SECTION_FULL:
            intro = body.split("\n### ", 1)[0]
            return (f"{src}, section '{sname}', SHORT FORM ({len(_strip_ids(body)):,} characters in full): each "
                    f"principle with its statement and who says it. Reasons, checkable facts and who disagrees: call "
                    f"again with 'find' and words from a principle's title.\n{head}\n\n{intro}\n\n"
                    + "\n\n".join(_short_principles(blocks)) + more)
        return f"{src}, section '{sname}'\n{head}\n\n{body}{more}"
    if find:
        words = [w.lower() for w in find.split()]
        hits = []
        for sname, _, blocks in sections:
            for title, block in blocks:
                if all(w in block.lower() for w in words):
                    hits.append((sname, title, block))
        if not hits:
            raise ToolError(f"no principle on {src} contains all of {words}; try fewer words, a 'section', or no "
                            "argument for the contents")
        # principles whose title has the words first
        hits.sort(key=lambda h: not all(w in h[1].lower() for w in words))
        more = (f"\n\n{len(hits) - 3} more principles contain these words (narrow 'find'): "
                + "; ".join(t for _, t, _ in hits[3:])) if len(hits) > 3 else ""
        return (f"{src}, principles containing {words}\n{head}\n\n"
                + "\n\n".join(f"(under: {s})\n{b}" for s, _, b in hits[:3]) + more)
    toc = []
    for sname, _, blocks in sections:
        toc.append(f"## {sname}")
        toc += [f"   - {t}" for t, _ in blocks]
    # the page's own header (how to recognise the states) on the contents call only
    hdr = re.sub(r"> \*\*How to read the source lines\*\*.*?(?=\n\n)", OPINION_LEGEND, header, flags=re.S)
    hdr = re.sub(r"Opinion layer\. Paraphrased from .*?older tags[^)]*\)\.\s*", "", hdr, flags=re.S)
    return (f"{src}: contents (call again with 'section' for a whole section or 'find' for principles containing "
            f"words)\n\n{hdr}\n\n" + "\n".join(toc))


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
          "tier": {"type": "integer", "description": "ability upgrades the holder owns, 0-3 (not given: 0, said)"},
          "weapon_damage_pct": {"type": "number", "description": "the holder's bonus weapon damage % (stat panel "
                                                                "'weapon damage +N%'), for weapon-scaled damage "
                                                                "(Venator's Grenade, Rat King's Scrap Grenade...); "
                                                                "worked out from holder_items when not given"},
          "light_melee": {"type": "number", "description": "the holder's light melee damage, for melee-scaled lines"},
          "heavy_melee": {"type": "number", "description": "the holder's heavy melee damage"},
          "locked": {"type": "boolean", "description": "the ability is not unlocked yet for the holder"},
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
          "item_cdr_pct": dict(PCT, description="item cooldown reduction % (items only)"),
          "holder_items": {"type": "array", "items": {"type": "string"},
                           "description": "the holder's items (e.g. an enemy's build at a time from the record): its "
                                          "Spirit Power, ability duration, cooldown reduction and range are worked "
                                          "out with the calculator's rules and printed; a value you give wins"},
          "holder_souls": {"type": "integer", "description": "the holder's souls (net worth - 600), for its boons"},
          "holder_level": {"type": "integer", "description": "the holder's level instead of souls"},
          "holder_hero": {"type": "string", "description": "whose build it is, for an item (an ability names its hero)"},
          "holder_imbue": {"type": "array", "items": {"type": "string"},
                           "description": "the holder's imbues, 'Item:slot' or 'Item:Ability name'"},
          "holder_pickups": {"type": "object", "additionalProperties": {"type": "number"},
                             "description": "the holder's permanent map pickups so far (match facts 'Permanent "
                                            "pickups'), e.g. {\"spirit_power\": 5, \"health\": 40}"}},
          "required": ["name"], "additionalProperties": False}},
     t_ability_numbers),
    ({"name": "calculator",
      "description": (
          "The build calculator (game files, build 6913). Give a hero, total souls earned and owned items; with "
          "'candidates' it adds each candidate in turn: one row per candidate with the change in effective HP in a "
          "fight (vs bullet, spirit, melee and the given damage mix) and fight damage, then a line of the other "
          "numbers it moves, the fight assumptions it rests on and a 'no number for' list of what it does that "
          "has no number; 'detail' gives every changed number with its low..high range. With a "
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
          "pickups": {"type": "object", "additionalProperties": {"type": "number"},
                      "description": "permanent map pickups taken so far (match facts 'Permanent pickups'), keys "
                                     "health, spirit_power, weapon_pct, fire_rate_pct, cdr, range_pct, bullet_resist, "
                                     "spirit_resist, e.g. {\"health\": 40, \"spirit_power\": 5}"},
          "candidates": {"type": "array", "items": {"type": "string"},
                         "description": "items to compare, each added alone to the current build"},
          "ability_tiers": {"type": "array", "items": {"type": ["integer", "null"]},
                            "description": "upgrade tiers of your abilities 1-4, e.g. [1, 2, 0, 1]; -1 (or null) = "
                                           "not unlocked yet, e.g. [1, 0, 1, -1] before the ultimate. Not given: "
                                           "all 0 and all unlocked is assumed and the result says so"},
          "locked_abilities": {"type": "array", "items": {"type": "integer"},
                               "description": "ability slots 1-4 not unlocked yet (same as -1 in ability_tiers)"},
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
          "free_slots": {"type": "integer",
                         "description": "empty item slots now (the shop block prints it). 0 = full: each new-item "
                                        "row then says something must be sold; upgrades of an owned component need "
                                        "no slot"},
          "sell": {"type": "string",
                   "description": "with free_slots 0: the owned item you would sell; rows are shown net of that "
                                  "sale (its numbers gone, half its price back)"},
          "target_tiers": {"type": "array", "items": {"type": "integer"},
                           "description": "the target's ability tiers 1-4 (as the shop block or what_answers has "
                                          "them): threshold items such as Spellbreaker are valued on that enemy's "
                                          "own hits. Not given: T0, said, with the T3 hits shown"},
          "target_items": {"type": "array", "items": {"type": "string"}, "description": (
              "the enemy's items. Unless 'attacker_items' is given, their resist shred is also applied to YOUR "
              "resists (the target is assumed to be who hits you; the result says so)")},
          "attacker_items": {"type": "array", "items": {"type": "string"}, "description": (
              "items of the enemies hitting you (pooled): their resist shred (Mystic Vulnerability, Hollow Point...) "
              "lowers your resists before effective HP. [] = none. Not given and no target_items: no enemy shred "
              "is assumed and the result says so")},
          "enemy_shred": {"type": "object", "additionalProperties": {"type": "number"}, "description": (
              "resist shred on you in percent, keys bullet / spirit, e.g. {\"spirit\": 14}: for hero abilities' "
              "shred (Slice and Dice) or a known total; added to the attacker items' shred")},
          "assume": {"type": "object", "additionalProperties": {"type": "number"},
                     "description": "override fight assumptions, e.g. {\"fight_s\": 20, \"hs_rate\": 0.4}; the "
                                    "report lists the names in use"},
          "brief": {"type": "boolean", "description": "with candidates: one line per candidate (cost, the two "
                                                     "largest gains, what each rests on, what is not valued): the "
                                                     "form for a live buy at the shop, about 300 characters a "
                                                     "candidate"},
          "detail": {"type": "boolean", "description": "with candidates: the long form (every changed number per "
                                                       "candidate with its low..high range and each effect's line) "
                                                       "instead of one row per candidate"},
          "full_report": {"type": "boolean", "description": "with candidates: the long form plus the full current-build report (longest)"}},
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
          "source": {"type": "string", "description": "the ability or item it acts on, e.g. 'Static Charge'"},
          "detail": {"type": "boolean", "description": "every answer line per effect with its citation (default: "
                                                       "effects with the same answers together, no citations)"}},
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
                   "description": "what the name is; leave out to try each"},
          "owned_items": {"type": "array", "items": {"type": "string"},
                          "description": "with an item: your items, for what you pay for it now (an upgrade pays "
                                         "the difference over an owned component) and for what it builds into"}},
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
          "source": {"type": "string", "description": "with 'effect': the ability or item applying it, e.g. 'Static Charge'"},
          "hero_items": {"type": "array", "items": {"type": "string"},
                         "description": "with 'hero': the enemy's items. Adds what those items do to you with their "
                                        "answers, and works out its Spirit Power (calculator rules) for the damage "
                                        "hits and proc thresholds"},
          "hero_souls": {"type": "integer", "description": "with 'hero_items': the enemy's souls (net worth - 600)"},
          "hero_level": {"type": "integer", "description": "with 'hero_items': the enemy's level instead of souls"},
          "ability_tiers": {"type": "array", "items": {"type": "integer"},
                            "description": "with 'hero': the enemy's ability tiers [1-4]; hits and thresholds at "
                                           "those tiers (not given: 0)"},
          "spirit_power": {"type": "number", "description": "with 'hero': the enemy's Spirit Power, if known (wins "
                                                            "over the one worked out from 'hero_items')"},
          "budget": {"type": "integer", "description": "with 'hero': souls in hand. The answers you can pay for now "
                                                        "(counting upgrades of 'owned_items') come first with the "
                                                        "price; the rest is one line"},
          "owned_items": {"type": "array", "items": {"type": "string"},
                          "description": "with 'hero': YOUR items, so an upgrade answer shows the difference you pay"},
          "detail": {"type": "boolean", "description": "with 'hero': every answer on its own line with conditions "
                                                       "and holder costs (default: one line per effect); with "
                                                       "effect 'spirit damage' / 'bullet damage' / 'melee damage': "
                                                       "every row with its citation, heroes' own abilities included "
                                                       "(default: the shop answers ranked by size)"}},
          "additionalProperties": False}},
     t_what_answers),
]
TOOLS.sort(key=lambda t: t[0]["name"])
FUNCS = {d["name"]: f for d, f in TOOLS}
SCHEMA_KEYS = {d["name"]: list(d["input_schema"]["properties"]) for d, _ in TOOLS}
# names a model reaches for that mean an argument under another name: accepted, mapped
ALIASES = {"ability_numbers": {"target_resist_pct": "target_debuff_resist_pct", "spirit": "spirit_power",
                                "ability": "name", "item": "name", "tiers": "tier"},
           "calculator": {"tiers": "ability_tiers", "target": "target_hero", "enemy": "target_hero",
                          "enemy_items": "target_items", "imbues": "imbue", "mix": "damage_mix",
                          "enemy_tiers": "target_tiers"},
           "interaction": {"target": "source", "ability": "source", "against": "source", "item": "answer",
                           "counter": "answer"},
           "what_answers": {"items": "hero_items", "tiers": "ability_tiers", "souls": "hero_souls",
                            "level": "hero_level", "enemy": "hero", "souls_in_hand": "budget",
                            "my_items": "owned_items", "own_items": "owned_items"},
           "lookup": {"type": "kind", "my_items": "owned_items", "items": "owned_items"},
           "opinion": {"heading": "section", "query": "find", "search": "find"}}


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
    aliases = dict(ALIASES.get(name, {}))
    for k in list(inp):
        if k not in known and k not in aliases:
            # a missing or extra '_pct' ('target_spirit_resist' for 'target_spirit_resist_pct')
            for cand in (k + "_pct", k[:-4] if k.endswith("_pct") else None, k.replace("_percent", "_pct")):
                if cand and cand != k and cand in known:
                    aliases[k] = cand
                    break
    for alias, right in aliases.items():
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
    kind = KIND_BRIEF if name == "calculator" and inp.get("brief") else \
        KIND_SHOP if name == "what_answers" and (inp.get("budget") is not None or inp.get("owned_items")) else KIND[name]
    text = f"{kind}\n" + (f"(argument {', '.join(mapped)})\n" if mapped else "") + text.strip()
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
