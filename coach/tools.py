"""Tools the coach model can call to check its reasoning, the way a player checks a tooltip or counts souls.

Five tools, each a few arguments, each over functions that return rows or dicts (calc/shop.py, the structured
ontology, the opinion pages), rendered here in one short form with an optional `detail`:

    build      my build at the shop: stat panel, effective health, spending steps; candidates added one at a time,
               or with `together` as one purchase
    ability    one ability's (or item's) numbers for a holder, each step with its footing; what +N Spirit Power does
    lookup     the fact card and shop text of a hero, item, ability, effect or gun; what an item costs me now
    counters   what answers a hero, an ability or an effect, priced for me; or how one answer meets one source
    opinion    what creators and Reddit say (playbook/situations, playbook/BUYING.md): opinion, labelled as such

One way to describe a build everywhere: {"hero", "level" or "souls", "items", "tiers", "imbue", "pickups"}. `me`
is always the player asking; `enemy` is always the other side. A result starts with its kind and one footing legend.
`run_tool(name, input)` never raises: a bad name or argument comes back as {"content": "error: ...", "is_error":
True}, naming the valid arguments.

Bound to a moment: `bind(snapshot)` -> (definitions, run). The runner fills what the model leaves out from the
Snapshot (coach/snapshot.py): build's `me` (hero, level or souls, items, tiers), `free_slots`, `damage_mix`, and an
`enemy` given as a hero name (their souls, items, tiers as of the moment); counters' `owned`, `budget` and the
enemy's build when the target is an enemy hero; lookup's `owned`; ability's `holder` (the player, or the enemy or
ally whose ability it is, or one named). Anything the model passes explicitly wins. Each result names, in one line,
what it took from the moment.

    python coach/tools.py --list
    python coach/tools.py build '{"me": {"hero": "Celeste", "souls": 20000, "items": ["Extra Spirit"]},
                                  "candidates": ["Improved Spirit"], "enemy": {"hero": "Haze"}}'
    python coach/tools.py --item-index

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
SITUATIONS = os.path.join(PROJECT, "playbook", "situations")
BUYING = os.path.join(PROJECT, "playbook", "BUYING.md")
# The group pages (economy.md, map_ahead_behind.md, mid_late_and_role.md are stubs that link to these), and the book.
OPINION_PAGES = {
    "any_state": "true in every state: buying philosophy, counter-buying in general, how stats stack, selling, fights and spikes, farming, team play",
    "buying": "playbook/BUYING.md, how to decide a buy, synthesised from eleven creators: chapters 1-12 by number or title",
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

LEGEND = ("footing: [file] game files (stats, tooltip text) and arithmetic on them · [record] checked against match "
          "records · [wiki] deadlock.wiki · [inferred] our reading or rule, not confirmed · [unknown] not established")
KIND = {
    "build": ("[kind: GAME FACTS + ARITHMETIC: the stat panel the game shows and what each candidate changes. No fight "
              "is assumed: a line that holds only sometimes (low health, stacks, an active) is listed with its value "
              "while it holds and counted in no number. Cannot see positioning, teammates or tempo.]"),
    "ability": "[kind: GAME FACTS with their derivation: each step of each number carries its footing.]",
    "lookup": "[kind: GAME FACTS: the structured fact card and the shop text. `Tn` = needs that upgrade tier.]",
    "counters": ("[kind: GAME FACTS about answers. How each is known: confirmed = the game text names it; confirmed "
                 "(wiki) = a wiki row names the pair; by rule = only a general rule covers it (likely, unproven); "
                 "inferred = through a stat. Conditions are part of the answer.]"),
    "opinion": ("[kind: OPINION, not fact: what video creators, written guides and Reddit commenters say, "
                "paraphrased, with who says it. Evidence to weigh, not instructions. Game numbers come from the fact "
                "tools, never from this page. Source ids are left out.]"),
}
RESULT_CAP = 12000      # characters per tool result (a cut result says so, and how to get the rest)
CUT_HINT = {
    "build": "fewer 'candidates' per call, or leave out 'detail'",
    "opinion": "'find' with more words, or a 'section' with more of its heading",
    "counters": "leave out 'detail', or one effect or ability as 'target', or 'by' for one pair",
    "lookup": "leave out 'detail'",
    "ability": "leave out 'detail'",
}


# ------------------------------------------------------------------ loaders
_Q = None
_D = None


def query():
    global _Q
    if _Q is None:
        from ontology.structured import query as q
        q.load(STRUCTURED)
        _Q = q
    return _Q


def calc():
    from calc import deadlock_calc as c
    return c


def shop():
    from calc import shop as s
    return s


def data():
    """The calculator's view of the game files, loaded once."""
    global _D
    if _D is None:
        c = calc()
        _D = c.Data(c.DEFAULT_DATA)
    return _D


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


# ------------------------------------------------------------------ the item list, from the catalogue
def _items_md_entries():
    """Every shop item's text from the game files (game/item_text.py): [{name, slot, tier, cost, act, desc, stats,
    into, lines}] in page order. The name is kept for callers; out/items.md is only the same text for people."""
    from game import catalog, item_text
    return item_text.entries(catalog.get())


def _clip(s, n):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def item_index(desc_chars=120):
    """One line per shop item: name | slot tier cost | activation | first sentence (clipped) | base stats | into.
    Enhanced / Corrupted lines and the full description are left to the lookup tool."""
    head = ("Every normal-mode shop item, one line each (from the game files, build 6913): name | slot, tier, cost | "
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
    from game import catalog, item_text
    e = item_text.entry(catalog.get(), name)
    return f"{e['slot']} T{e['tier']} ({e['cost']} souls)\n" + "\n".join(e["lines"]) if e else None


# ------------------------------------------------------------------ argument helpers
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


def _obj(inp, key, keys, what):
    v = inp.get(key)
    if v is None:
        return None
    if not isinstance(v, dict):
        raise ToolError(f"'{key}' must be an object: {what}")
    bad = [k for k in v if k not in keys]
    if bad:
        raise ToolError(f"'{key}' takes {', '.join(keys)}; not {', '.join(bad)}")
    return v


def _game(fn, *a):
    """A calculator lookup (find_hero, find_item, parse_imbue) with its 'unknown name' error as a ToolError."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return fn(*a)
    except (InputError, SystemExit) as e:
        msg = str(e.code if isinstance(e, SystemExit) else e)
        raise ToolError(msg.replace("Try --list-items", "give item names as in the shop")
                        .replace("Try --list-heroes", "give a hero name"))


BUILD_KEYS = ("hero", "level", "souls", "items", "tiers", "imbue", "pickups")
ENEMY_KEYS = ("hero", "level", "souls", "items", "tiers", "shred")
BUILD_WHAT = ("{\"hero\", \"level\" or \"souls\", \"items\": [...], \"tiers\": [t1, t2, t3, t4] (-1 = not unlocked), "
              "\"imbue\": [\"Item:slot or ability\"], \"pickups\": {\"health\": 40, ...}}")


def _tiers(v, who):
    if v is None:
        return None
    if not (isinstance(v, list) and len(v) == 4 and all(t is None or (isinstance(t, int) and -1 <= t <= 3) for t in v)):
        raise ToolError(f"{who} 'tiers' must be four values 0-3 (-1 or null = not unlocked), abilities 1-4 in order")
    return tuple(-1 if t is None else t for t in v)


def _parse_build(b, who, keys=BUILD_KEYS):
    """A build object -> dict(hk, keys, souls, level, boons, tiers, tiers_given, imbue, pickups)."""
    if not isinstance(b, dict):
        raise ToolError(f"'{who}' must be an object: {BUILD_WHAT}")
    bad = [k for k in b if k not in keys]
    if bad:
        raise ToolError(f"'{who}' takes {', '.join(keys)}; not {', '.join(bad)}")
    D, c = data(), calc()
    hero = _str(b, "hero", True)
    try:
        hk = _game(D.find_hero, hero)
    except ToolError as e:
        raise ToolError(f"{e} Heroes: " + ", ".join(sorted(h["Name"] for h in D.heroes.values())))
    items = _list(b, "items")
    keys_ = []
    for n in items:
        k = _game(D.find_item, n)
        if k not in keys_:
            keys_.append(k)
    keys_, notes = D.collapse_components(keys_)
    level, souls = _num(b, "level"), _num(b, "souls")
    if level is not None and souls is not None:
        raise ToolError(f"'{who}': give level or souls, not both")
    if level is not None:
        souls = D.souls_for_level(int(level))
    elif souls is None:
        souls = sum(D.shop[k]["Cost"] for k in keys_)
    lvl = sum(1 for r in D.souls_rows if r["RequiredSouls"] <= souls)
    tiers = _tiers(b.get("tiers"), who)
    im = {}
    for x in _list(b, "imbue"):
        k, slot = _game(c.parse_imbue, D, hk, x)
        if slot is not None:
            im[k] = slot
    pk = b.get("pickups")
    if pk is not None:
        if not isinstance(pk, dict) or not all(isinstance(v, (int, float)) for v in pk.values()):
            raise ToolError(f"'{who}' pickups: an object of numbers, keys {', '.join(c.PICKUP_CHANNELS)}")
        bad = [x for x in pk if x not in c.PICKUP_CHANNELS]
        if bad:
            raise ToolError(f"'{who}' pickups: unknown {', '.join(bad)}; keys {', '.join(c.PICKUP_CHANNELS)}")
    return {"hk": hk, "keys": keys_, "souls": souls, "level": lvl, "boons": D.boons_from_souls(souls),
            "tiers": tiers or (0, 0, 0, 0), "tiers_given": tiers is not None, "imbue": im, "pickups": pk or None,
            "notes": notes, "hero": D.heroes[hk]["Name"]}


def _enemy(e):
    """An enemy build object -> (parsed build, shop.enemy_state)."""
    p = _parse_build(e, "enemy", ENEMY_KEYS)
    D = data()
    es = shop().enemy_state(D, p["hk"], p["keys"], p["souls"], p["tiers"] if p["tiers_given"] else None)
    return p, es


def _pay(own, name):
    """(souls paid, consumed components) or (None, reason) for buying `name` holding `own` [record]."""
    D = data()
    res = calc()._candidate(D, own, name)[1]
    if isinstance(res, str):
        return None, res
    return res[1], res[2]


# ------------------------------------------------------------------ build
def t_build(inp, ctx=None):
    ctx = ctx or {}
    D, S = data(), shop()
    me = _parse_build(inp.get("me"), "me")
    cands = _list(inp, "candidates")
    for n in cands:
        _game(D.find_item, n)
    sell = _str(inp, "sell")
    free = _num(inp, "free_slots")
    if sell and free is None:
        raise ToolError("'sell' goes with 'free_slots' (0 when the slots are full)")
    mix = _obj(inp, "damage_mix", ("bullet", "spirit", "melee", "other"), "{\"bullet\": 54, \"spirit\": 40, ...}")
    if mix is not None and (not all(isinstance(v, (int, float)) for v in mix.values()) or sum(mix.values()) <= 0):
        raise ToolError("'damage_mix' shares are numbers that add up to more than 0")
    head = []
    for n in me["notes"]:
        head.append(f"note: {n}")
    if not me["tiers_given"]:
        head.append("note: ability tiers not given: 0,0,0,0 assumed (ability numbers read as T0)")
    elif ctx.get("me_tiers_unread"):
        head.append(f"note: tiers not read for {', '.join(ctx['me_tiers_unread'])}: 0 assumed")
    for k in me["keys"]:
        if D.shop[k].get("IsImbue") and k not in me["imbue"]:
            head.append(f"note: imbue target not given for {D.shop[k]['Name']}: ability 1 assumed ('imbue': "
                        f"['{D.shop[k]['Name']}:<slot or ability>'])")
    enemy = es = None
    kw = {"imbue": me["imbue"], "pickups": me["pickups"], "damage_mix": mix}
    if inp.get("enemy") is not None:
        ep, es = _enemy(inp["enemy"])
        enemy = ep
        shred_fig = inp["enemy"].get("shred") or {}
        sh = calc().shred_of(D, ep["hk"], ep["keys"], ep["boons"], A={} if inp.get("scenario") else None)
        sources = {t: [x[1] for x in sh[t]] for t in ("bullet", "spirit")}
        for t, v in shred_fig.items():
            if t not in ("bullet", "spirit") or not isinstance(v, (int, float)):
                raise ToolError("enemy 'shred' takes {\"bullet\": %, \"spirit\": %}")
            sources[t].append(v)
        kw.update(enemy_shred=sources, target_br=es["R"]["bullet_resist"] * 100,
                  target_sr=es["R"]["spirit_resist"] * 100, target_dr=es["R"]["debuff_resist"] * 100,
                  target_hp=es["R"]["max_health"])
        named = ", ".join(f"{n} {t} {v:g}%" for t in ("bullet", "spirit") for n, v, _ in sh[t])
        head.append(f"enemy: {_enemy_line(es)}. Its items' resist shred applied to yours (it is taken to be who "
                    f"hits you): {named or 'none'}" + (f"; plus given {shred_fig}" if shred_fig else ""))
    if inp.get("scenario"):
        return "\n".join(head + [_scenario_build(inp, me, cands, kw, free, sell, es)])
    st = S.state(D, me["hk"], me["keys"], me["boons"], me["tiers"], souls=me["souls"], level=me["level"],
                 free_slots=free, **{k: v for k, v in kw.items() if v is not None})
    who = None
    if ctx.get("me"):
        who = (f"{me['hero']} as in this moment: level {me['level']}, {me['boons']} boons, tiers "
               f"{calc().tier_text(me['tiers'])}, the {len(me['keys'])} items held")
    out = head + [S.render_state(st, who=who, steps=not ctx.get("me"))]
    if inp.get("together") and cands:
        out.append("The candidates below are bought together, in the order given, as one purchase.")
        out.append(S.render_package(S.package(D, st, cands, sell=sell, free_slots=free), detail=bool(inp.get("detail"))))
    elif cands:
        sh = S.shared_components(D, st, cands)
        if sh:
            out.append(sh)
        out.append("Each candidate below is added alone to the build above: alternatives, not a sum.")
        for n in cands:
            out.append(S.render_candidate(S.candidate(D, st, n, sell=sell, free_slots=free, enemy=es),
                                          detail=bool(inp.get("detail"))))
    return "\n".join(out)


def _enemy_line(es):
    R = es["R"]
    sts = es["states"]
    sp = f"Spirit Power {sts[0][1]:.1f}" + "".join(f", {v:.1f} {lab}" for lab, v in sts[1:])
    if len(sts) > 1:
        sp = f"Spirit Power {sts[0][1]:.1f} {sts[0][0]}" + "".join(f", {v:.1f} {lab}" for lab, v in sts[1:])
    return (f"{es['hero']} at {es['souls'] or 0:,} souls ({es['said']}): {sp}, max health {R['max_health']:,.0f}, "
            f"bullet resist {R['bullet_resist'] * 100:.1f}%, spirit resist {R['spirit_resist'] * 100:.1f}% "
            f"[stat panel: its conditional item lines not counted]")


def _scenario_build(inp, me, cands, kw, free, sell, es):
    """The fight model (calc/scenario.py): one row per candidate, every number with the assumption it rests on."""
    c = calc()
    from calc import scenario as SC
    D = data()
    over = inp["scenario"] if isinstance(inp["scenario"], dict) else {}
    bad = [k for k in over if k not in c.ASSUMPTIONS]
    if bad:
        raise ToolError(f"unknown scenario assumption {', '.join(bad)}; known: {', '.join(c.ASSUMPTIONS)}")
    A = {k: float(v) for k, v in over.items()}
    kw = dict({k: v for k, v in kw.items() if v is not None}, A=A)
    if es:
        kw["enemy_hits"] = shop().enemy_hits_for_compute(es)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        print(SC.header(dict({n: v[0] for n, v in c.ASSUMPTIONS.items()}, **A)))
        if cands:
            SC.print_compare_brief(D, me["hk"], me["keys"], me["boons"], me["tiers"], cands, kw,
                                   {"free": free, "sell": D.find_item(sell) if sell else None})
        else:
            R = c.compute(D, me["hk"], me["keys"], me["boons"], me["tiers"], **kw)
            SC.print_report(D, R, me["keys"], me["souls"], me["tiers"])
    return out.getvalue().strip()


# ------------------------------------------------------------------ ability
HOLDER_STATS = (("spirit_power", "spirit", False), ("weapon_pct", "weapon_pct", False),
                ("light_melee", "light_melee", False), ("heavy_melee", "heavy_melee", False),
                ("duration_pct", "duration_pct", True), ("cdr_pct", "cdr_pct", True), ("range_pct", "range_pct", True),
                ("radius_pct", "radius_pct", True), ("bonus_charges", "bonus_charges", False),
                ("charge_delay_pct", "charge_delay_pct", True), ("item_cdr_pct", "item_cdr_pct", True))
HOLDER_KEYS = BUILD_KEYS + tuple(k for k, _, _ in HOLDER_STATS)


def t_ability(inp, ctx=None):
    q = query()
    name = _str(inp, "name", True)
    try:
        sid = q._find(name, "ability", "item")
    except (ValueError, KeyError) as e:
        raise ToolError(str(e).strip("'\""))
    tier = _num(inp, "tier")
    if tier is not None and tier not in (0, 1, 2, 3):
        raise ToolError("'tier' is the number of upgrades the holder owns, 0-3")
    holder = inp.get("holder") or {}
    if not isinstance(holder, dict):
        raise ToolError("'holder' must be an object: a build " + BUILD_WHAT + " and/or stats " +
                        ", ".join(k for k, _, _ in HOLDER_STATS))
    bad = [k for k in holder if k not in HOLDER_KEYS]
    if bad:
        raise ToolError(f"'holder' takes {', '.join(HOLDER_KEYS)}; not {', '.join(bad)}")
    kw = {}
    for key, arg, lst in HOLDER_STATS:
        v = _num(holder, key, allow_list=lst)
        if v is not None:
            kw[arg] = v
    if tier is not None:
        kw["tier"] = int(tier)
    tr = _obj(inp, "target_resist", ("spirit", "bullet", "debuff"), "{\"spirit\": %, \"bullet\": %, \"debuff\": %}")
    for k, arg in (("spirit", "target_spirit_resist_pct"), ("bullet", "target_bullet_resist_pct"),
                   ("debuff", "target_resist_pct")):
        if tr and tr.get(k) is not None:
            kw[arg] = _num(tr, k, allow_list=True)
    head = []
    slot = q.slots.get(sid)
    if any(k in holder for k in BUILD_KEYS):
        head.append(_holder_state(q, sid, slot, holder, kw, short=bool((ctx or {}).get("holder"))))
    elif "tier" not in kw:
        head.append("tier not given: 0 assumed (no upgrades)")
    add = _obj(inp, "add", ("spirit_power", "weapon_pct"), "{\"spirit_power\": N, \"weapon_pct\": N}")
    try:
        text = q.ability_numbers_text(name, **kw)
        if add:
            text += "\n" + _added(q, name, kw, add)
    except (ValueError, KeyError) as e:
        raise ToolError(str(e).strip("'\""))
    if not inp.get("detail"):
        text = "\n".join(ln for ln in text.splitlines() if not ln.lstrip().startswith("uptime "))
    return "\n".join(head + [text])


def _holder_state(q, sid, slot, holder, kw, short=False):
    """Fill the holder's Spirit Power, weapon %, melee and timer bonuses from its build (the stat panel, plus imbues on
    this ability); say what was used and which conditional Spirit Power lines are not in it."""
    D, c = data(), calc()
    owner = q._name(slot["s"]) if slot else None
    b = dict(holder)
    b.setdefault("hero", owner)
    if not b.get("hero"):
        raise ToolError("for an item, give the holder's 'hero' (whose build it is)")
    p = _parse_build({k: v for k, v in b.items() if k in BUILD_KEYS}, "holder")
    tiers = list(p["tiers"])
    if slot and "tier" in kw:
        tiers[slot["q"]["slot"] - 1] = kw["tier"]
    elif slot and p["tiers_given"]:
        kw["tier"] = max(0, tiers[slot["q"]["slot"] - 1])
    R = c.compute(D, p["hk"], p["keys"], p["boons"], tuple(tiers), imbue=p["imbue"], pickups=p["pickups"])
    a = next((x for x in R["abilities"] if slot and str(x["slot"]) == str(slot["q"]["slot"])), None)
    sp = a["sp_eff"] if a else R["spirit_power"]
    used = []
    if "spirit" in kw:
        used.append(f"Spirit Power {kw['spirit']:g} as given (the build's is {sp:.1f})")
    else:
        kw["spirit"] = round(sp, 2)
        used.append(f"Spirit Power {sp:.1f} (stat panel {R['spirit_power']:.1f} [record]"
                    + (f" + imbued on this ability {sp - R['spirit_power']:+.1f} [file]" if abs(sp - R['spirit_power']) > 0.05 else "") + ")")
    if "weapon_pct" not in kw:
        kw["weapon_pct"] = round(R["weapon_pct"], 2)
        used.append(f"bonus weapon damage {R['weapon_pct']:.0f}% [record]")
    kw.setdefault("boons", R["boons"])
    kw.setdefault("light_melee", round(R["light_melee"], 1))
    kw.setdefault("heavy_melee", round(R["heavy_melee"], 1))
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
    cond = [x for x in R["conditions"] if x["ch"] in ("sp", "sp_pct")]
    unimb = [D.shop[k]["Name"] for k in p["keys"] if D.shop[k].get("IsImbue") and k not in p["imbue"]]
    items = (f"the {len(p['keys'])} items of this moment" if short else
             f"items {', '.join(D.shop[k]['Name'] for k in p['keys']) or 'none'}")
    return (f"holder: {p['hero']}, level {p['level']}, {items}"
            f" -> {'; '.join(used)}" + ("" if "tier" in kw else "; tier not given: 0 assumed")
            + (". NOT in it, holds only while: " + "; ".join(f"{x['item']} +{x['on']:g} {x['when']}" for x in cond)
               + " (use 'add' for that state)" if cond else "")
            + (f". Imbue with no target, not counted here: {', '.join(unimb)}" if unimb else ""))


def _added(q, name, kw, add):
    """What +N Spirit Power / bonus weapon damage does to each number: before -> after (same steps)."""
    base = q.ability_numbers(name, **kw)
    kw2 = dict(kw)
    bits = []
    if add.get("spirit_power"):
        kw2["spirit"] = (kw.get("spirit") or 0) + add["spirit_power"]
        bits.append(f"+{add['spirit_power']:g} Spirit Power")
    if add.get("weapon_pct"):
        kw2["weapon_pct"] = (kw.get("weapon_pct") or 0) + add["weapon_pct"]
        bits.append(f"+{add['weapon_pct']:g}% weapon damage")
    new = q.ability_numbers(name, **kw2)
    rows = []
    for p0, p1 in zip(base["properties"], new["properties"]):
        if p0.get("value") is not None and p1.get("value") != p0.get("value"):
            rows.append(f"{p0['label']} {p0['value']:g} -> {p1['value']:g}")
    for r0, r1 in zip(base["effects"], new["effects"]):
        for key in ("magnitude", "duration"):
            v0, v1 = (r0.get(key) or {}).get("value"), (r1.get(key) or {}).get("value")
            if v0 is not None and v1 is not None and abs(v1 - v0) > 1e-9:
                rows.append(f"{r0['effect']}{' (' + r0['condition'] + ')' if r0.get('condition') else ''} {key} "
                            f"{v0:g} -> {v1:g}")
    return (f"with {' and '.join(bits)} [same steps]: " + ("; ".join(rows) if rows else "no number moves"))


# ------------------------------------------------------------------ lookup
def t_lookup(inp, ctx=None):
    q = query()
    name = _str(inp, "name", True)
    detail = bool(inp.get("detail"))
    gun = _weapon(name)
    if gun:
        return gun
    errors = []
    for fn in (q.hero_card, q.item_card, q.ability, q.effect):
        try:
            text = fn(name, compact=not detail) if fn in (q.hero_card, q.item_card) else fn(name)
        except (ValueError, KeyError) as e:
            errors.append(str(e).strip("'\""))
            continue
        if fn is q.item_card:
            md = items_md_entry(name) or items_md_entry(text.split(" · ", 1)[0])
            if md:
                text += "\n\nShop text ('Enhanced' / 'Corrupted' lines are changes on top of the base):\n" + md
            text += "\n\n" + _upgrade_path(name, _list(inp, "owned"))
        return text
    raise ToolError(f"unknown item, hero, ability, effect or hero gun '{name}'. Give a shop item, a hero, one of a "
                    f"hero's abilities or guns (e.g. 'Busted Flush'), or an effect such as 'stun'.")


def _upgrade_path(name, owned):
    """Price, slot and sale; what the item builds from and into; what I pay given what I own [file: Components;
    an upgrade pays the difference over every owned component at any depth, record: calc/record_check.py]."""
    D, c = data(), calc()
    k = _game(D.find_item, name)
    own = [_game(D.find_item, n) for n in owned]
    it = D.shop[k]
    direct = [x for x in (it.get("Components") or []) if x in D.shop]
    chain = [x for x in D.shop if k in D.builds_into.get(x, ()) and x not in direct and x != k]
    into = sorted((x for x in D.builds_into.get(k, ()) if x in D.shop), key=lambda x: D.shop[x]["Cost"])
    nm = lambda x: f"{D.shop[x]['Name']} ({D.shop[x]['Cost']:,})"  # noqa: E731
    lines = [f"Price: {it['Cost']:,} list; {c.SLOT_NAME.get(it['Slot'], it['Slot'])} slot; selling returns "
             f"{int(it['Cost'] * c.SELL_RATIO):,} ({c.SELL_RATIO:.0%})",
             "  builds from: " + (", ".join(nm(x) for x in direct) or "nothing (a base item)")
             + (f"; which builds from {', '.join(nm(x) for x in chain)}" if chain else ""),
             "  builds into: " + (", ".join(nm(x) for x in into) or "nothing")]
    for comp in direct:
        sib = sorted((x for x in D.builds_into.get(comp, ()) if x in D.shop and x != k), key=lambda x: D.shop[x]["Cost"])
        if sib:
            lines.append(f"  same family: {', '.join(D.shop[x]['Name'] for x in sib)} also build{'s' if len(sib) == 1 else ''} "
                         f"from {D.shop[comp]['Name']}: buying one consumes it, so the other costs its full price")
    if not owned:
        lines.append("  give 'owned' (my items) for what I would pay")
        return "\n".join(lines)
    pay, comps = _pay(own, it["Name"])
    if pay is None:
        lines.append(f"  given my items: {it['Name']} {comps}")
        base = own
    else:
        lines.append(f"  given my items: I pay {pay:,}" + (f" (list {it['Cost']:,} less my "
                     f"{', '.join(D.shop[x]['Name'] for x in comps)}, consumed; its slot is freed)" if comps
                     else " (list price: I own none of its components)") + " [record]")
        base = own + [k]
    for x in into:
        p2, _ = _pay(base, D.shop[x]["Name"])
        if p2 is not None:
            lines.append(f"  then {D.shop[x]['Name']}: {p2:,} more")
    return "\n".join(lines)


def _weapon(name):
    """A hero's gun by its display name (the match record's raw names use them: Shiv's gun is 'Busted Flush')
    [file: hero-data.json Weapon.NameKey -> english.json]."""
    D, c = data(), calc()
    n = name.lower().strip()
    for hk, h in D.heroes.items():
        key = (h.get("Weapon") or {}).get("NameKey")
        if key and D.L.get(key, "").lower() == n:
            R = c.compute(D, hk, [], 0, no_invest=True)
            return (f"{D.L[key]} is {h['Name']}'s gun [file hero-data.json#{hk}.Weapon.NameKey]. Its damage is bullet "
                    f"(weapon) damage: bullet resist reduces it, Metal Skin blocks it.\n"
                    f"Base gun, level 1, no items [file]: {R['bullet']:.2f} per bullet"
                    + (f" x {R['pellets']} pellets" if R["pellets"] > 1 else "")
                    + f", {R['rps']:.2f} shots/s, clip {R['clip']:.0f}, reload {R['reload']:.2f}s, sustained "
                    f"{R['sustained_dps']:.1f} DPS. For a build: the build tool with this hero.")
    return None


# ------------------------------------------------------------------ counters
MINOR = re.compile(r"\bslow\b")


def t_counters(inp, ctx=None):
    q = query()
    target = _str(inp, "target", True)
    by = _str(inp, "by")
    detail = bool(inp.get("detail"))
    budget = _num(inp, "budget")
    owned = _list(inp, "owned")
    own = [_game(data().find_item, n) for n in owned]
    if by:
        if inp.get("enemy") is not None or budget is not None:
            raise ToolError("'by' checks one answer against one source: 'enemy' and 'budget' do not apply")
        try:
            return q.interaction(by, target, compact=not detail)
        except (ValueError, KeyError) as e:
            raise ToolError(str(e).strip("'\""))
    kind = _kind(q, target)
    if kind != "hero" and inp.get("enemy") is not None:
        raise ToolError("'enemy' (a build) goes with a hero as 'target'")
    try:
        if kind == "hero":
            return _hero_counters(q, target, inp.get("enemy"), budget, own, detail)
        if kind == "damage":
            return _damage_counters(q, target, budget, own, detail)
        if kind == "effect":
            rows = [r for r in q.answers_for_effect_rows(target) if detail or r["answer_kind"] == "item"]
            return _rows_text(rows, f"shop items that answer {target}" + ("" if detail else
                              " (heroes' own abilities too: 'detail')"), budget, own, detail)
        return _source_counters(q, target, budget, own, detail)
    except (ValueError, KeyError) as e:
        raise ToolError(str(e).strip("'\""))


def _kind(q, name):
    n = re.sub(r"\s+", " ", name.lower().strip()).replace("weapon", "bullet").replace("gun", "bullet")
    if n.removesuffix(" damage") in ("bullet", "spirit", "melee"):
        return "damage"
    for kind in ("hero", "ability", "item", "effect"):
        try:
            q._find(name, kind)
            return kind
        except (ValueError, KeyError):
            continue
    raise ToolError(f"unknown hero, ability, item or effect '{name}'")


def _price(own, row_answer_id, cache={}):
    """'pay N' / 'owned' / '' for an item answer, given my items [record]."""
    D = data()
    if not row_answer_id or not row_answer_id.startswith("item:"):
        return None
    try:
        k = D.find_item(query()._name(row_answer_id))
    except InputError:
        return None
    if k in own:
        return ("owned", 0)
    pay, comps = _pay(own, D.shop[k]["Name"])
    if pay is None:
        return ("owned", 0)
    return (f"pay {pay:,}" + (f" (upgrades my {', '.join(D.shop[x]['Name'] for x in comps)})" if comps else ""), pay)


def _rows_text(rows, title, budget, own, detail, minor_ok=True):
    """Answer rows -> one line per answer: verb, answer (how known, part, condition), price for me."""
    out = [title + ":"]
    later = []
    for r in rows:
        if r["how"] == query().NO_SHOP:
            out.append("  no shop answer")
            continue
        pr = _price(own, r["answer_id"]) if (budget is not None or own) else None
        if pr and budget is not None and pr[0] != "owned" and pr[1] > budget:
            later.append(r["answer"])
            continue
        bits = [r["how"]] + ([r["part"]] if r["part"] else [])
        if r.get("chance_pct") is not None:
            bits.append(f"{r['chance_pct']:g}% chance")
        if r.get("tier"):
            bits.append(f"needs T{r['tier']}")
        line = f"  {r['predicate'].replace('_', ' ')}: {r['answer']} ({', '.join(bits)})"
        if pr:
            line += f" [{pr[0]}]"
        if detail or r.get("condition"):
            cond = r.get("condition") or ""
            if cond:
                line += f" — {cond if detail else _clip(cond, 90)}"
        if detail and r.get("note"):
            line += f"; {r['note']}"
        out.append(line)
    if later:
        out.append(f"  over budget ({budget:,.0f}): " + ", ".join(dict.fromkeys(later)))
    return "\n".join(out)


def _hero_counters(q, hero, enemy, budget, own, detail):
    D, S = data(), shop()
    rows = q.answers_for_hero_rows(hero)
    hname = rows[0]["hero"] if rows else hero
    es = None
    if enemy is not None:
        e = dict(enemy)
        e.setdefault("hero", hname)
        if q._name(q._find(e["hero"], "hero")) != hname:
            raise ToolError(f"'enemy' is a build of {e['hero']}, not of the target {hname}")
        _, es = _enemy(e)
    out = []
    if es:
        out.append("enemy build: " + _enemy_line(es))
    # per fact of the kit, its answers
    facts = {}
    for r in rows:
        facts.setdefault(r["fact_n"], []).append(r)
    minor = {}
    out.append(f"{hname}: what its kit does to me, and the shop answers to each [answers' footing in brackets]"
               + (f"; priced for my items, budget {budget:,.0f}" if budget is not None else
                  "; priced for my items" if own else ""))
    blocks = {}                  # the same answers under several effects are listed once, the effects joined
    for n, group in facts.items():
        r0 = group[0]
        head = f"{r0['ability']} · {r0['fact']}"
        if MINOR.search(r0["fact_effect"]) and "fire rate" not in r0["fact_effect"] and not detail:
            minor.setdefault(r0["ability"], []).extend(x["answer"] for x in group if x["answer"])
            continue
        shown = [x for x in group if x["group"] != "debuff_resist"]
        resist = [x for x in group if x["group"] == "debuff_resist"]
        if detail or budget is not None or own:
            body = _rows_text(shown, "", budget, own, detail).split("\n", 1)[1:] if shown else []
            body = body[0] if body else "  debuff resist only"
        else:
            body = f"  → {q._short_answers(shown) if shown else 'no shop answer'}"
        if resist:
            body += f"\n  debuff resist shortens it ({len(resist)} items)"
        blocks.setdefault(body, []).append(head)
    for body, heads in blocks.items():
        out.append("; ".join(heads) + ":\n" + body)
    for ab, names in minor.items():
        out.append(f"{ab} · slow → " + ", ".join(dict.fromkeys(names)) if names else f"{ab} · slow → no shop answer")
    # damage: what the kit deals by type, the threshold items at the enemy's real states
    hid = q._find(hero, "hero")
    kit = q._kit_damage(hid)
    out.append("Damage its abilities deal (base kit):")
    for kind in ("spirit", "bullet", "melee"):
        if kit.get(kind):
            out.append(f"  {kind}: " + "; ".join(f"{a} {t}" for a, t, _ in kit[kind]))
            out.append("    " + _damage_top(q, kind, budget, own))
    if es is None:
        es = S.enemy_state(D, D.find_hero(hname), (), 0, None)     # no build given: T0, no items, said so
    for item in _threshold_items(q):
        for t in S.thresholds(D, item, es):
            out.append("  " + S.threshold_text(t))
    return "\n".join(out)


def _threshold_items(q):
    return list(dict.fromkeys(q._name(r["s"]) for r in q.defenses if r["s"].startswith("item:") and r["q"].get("threshold")))


def _damage_top(q, kind, budget, own, top=3):
    rows = q.damage_answer_rows(kind)
    bits = []
    if rows["immune"] and kind != "melee":
        bits.append("immune: " + ", ".join(x["item"] for x in rows["immune"][:top]))
    if rows["resist"]:
        res = []
        for x in rows["resist"]:
            pr = _price(own, x["item_id"]) if (budget is not None or own) else None
            if pr and budget is not None and pr[0] != "owned" and pr[1] > budget:
                continue
            size = x["innate"] + max([c[0] for c in x["conditional"]] or [0])
            res.append(f"{x['item']} {size:g}%" + (f" [{pr[0]}]" if pr else ""))
            if len(res) == top:
                break
        if res:
            bits.append("resist: " + ", ".join(res))
    return "top answers: " + ("; ".join(bits) or "none in budget") + f" (all of them: counters target '{kind} damage')"


def _damage_counters(q, target, budget, own, detail):
    kind = re.sub(r"\s+", " ", target.lower().strip()).replace("weapon", "bullet").replace("gun", "bullet")
    kind = kind.removesuffix(" damage")
    rows = q.damage_answer_rows(kind)
    out = [f"answers to {kind} damage (shop items, ranked by size; conditions as written):"]
    for group, label in (("immune", "immune"), ("resist", "resist"), ("proc", "cuts a hit"), ("barrier", "barrier"),
                         ("enemy", "on the enemy")):
        xs = rows[group]
        if group == "immune" and kind == "melee":
            continue
        for x in xs[: None if detail else 6]:
            pr = _price(own, x["item_id"]) if (budget is not None or own) else None
            if pr and budget is not None and pr[0] != "owned" and pr[1] > budget:
                continue
            if group == "resist":
                size = f"{x['innate']:g}%" + "".join(f" +{m:g}% {_clip(c, 40)}" for m, c in x["conditional"])
            else:
                size = (f"{x['magnitude']:g}{x.get('unit') or ''}" if x.get("magnitude") else "")
            cond = "" if group == "resist" else (x.get("condition") or "")
            out.append(f"  {label}: {x['item']} {size}".rstrip() + (f" — {_clip(cond, 80)}" if cond else "")
                       + (f" [{pr[0]}]" if pr else "") + f" ({x['how']})")
    return "\n".join(out)


def _source_counters(q, name, budget, own, detail):
    sid = q._find(name, "ability", "item")
    effs = list(dict.fromkeys(r["o"] for r in q.applications if r["s"] == sid and r["q"]["target"] == "enemy"
                              and not r["q"].get("damage_line")))
    if not effs:
        return f"{q._label(sid)} applies no recorded effect to an enemy; its damage: counters target 'spirit damage' etc."
    return "\n".join(_rows_text([r for r in q.answers_for_effect_rows(e, sid) if detail or r["answer_kind"] == "item"],
                                f"{q._label(sid)} · {q._name(e).lower()}", budget, own, detail) for e in effs)
def _page_path(page):
    return BUYING if page == "buying" else os.path.join(SITUATIONS, page + ".md")


def _page_parts(page):
    text = _read(_page_path(page))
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


def t_opinion(inp, ctx=None):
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
    section = inp.get("section")
    if isinstance(section, int) and not isinstance(section, bool):
        section = str(section)
    inp = dict(inp, section=section)
    section = _str(inp, "section")
    find = _str(inp, "find")
    header, sections = _page_parts(page)
    src = os.path.relpath(_page_path(page), PROJECT).replace(os.sep, "/")
    if page == "buying":
        return _buying(src, header, sections, section, find)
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




def _buying(src, header, sections, section, find):
    """playbook/BUYING.md: a chapter by number or by words of its title, paragraphs containing words, or the
    contents. The book is opinion (eleven named creators); its numbers come from the fact pages."""
    head = (f"{src}: how to decide a buy, synthesised from eleven named creators. Opinion: a name in brackets is the "
            f"person who says it, not agreement; when this book and the fact tools disagree, the facts win.")
    if section:
        ql = section.lower().strip().rstrip(".")
        hits = [s for s in sections if s[0].split(".", 1)[0] == ql] or \
               [s for s in sections if all(w in s[0].lower() for w in re.findall(r"[a-z0-9]+", ql))]
        if not hits:
            raise ToolError(f"no chapter matching '{section}' in {src}; chapters: " + "; ".join(s[0] for s in sections))
        return f"{head}\n\n{_strip_ids(hits[0][1])}"
    if find:
        words = [w.lower() for w in find.split()]
        paras = []
        for sname, body, _ in sections:
            for para in re.split(r"\n\s*\n", body):
                if all(w in para.lower() for w in words):
                    paras.append(f"(chapter: {sname})\n{para.strip()}")
        if not paras:
            raise ToolError(f"no paragraph of {src} contains all of {words}; try fewer words or a chapter")
        more = f"\n\n{len(paras) - 4} more paragraphs contain these words" if len(paras) > 4 else ""
        return f"{head}\n\n" + "\n\n".join(_strip_ids(p) for p in paras[:4]) + more
    return (f"{head}\nContents (call again with 'section': a chapter number or words of its title, or 'find'):\n"
            + "\n".join(f"  {s[0]}" for s in sections))


# ------------------------------------------------------------------ definitions (sorted by name: deterministic)
BUILD = {"type": "object", "description": "a build: " + BUILD_WHAT, "properties": {
    "hero": {"type": "string"},
    "level": {"type": "integer", "description": "hero level 1-36 (or souls)"},
    "souls": {"type": "integer", "description": "souls for level: net worth minus the 600 every hero starts with"},
    "items": {"type": "array", "items": {"type": "string"}},
    "tiers": {"type": "array", "items": {"type": ["integer", "null"]},
              "description": "ability upgrade tiers 0-3, abilities 1-4; -1 = not unlocked"},
    "imbue": {"type": "array", "items": {"type": "string"}, "description": "'Item:slot' or 'Item:Ability name'"},
    "pickups": {"type": "object", "additionalProperties": {"type": "number"},
                "description": "permanent map pickups, e.g. {\"health\": 40, \"spirit_power\": 5}"}},
    "required": ["hero"], "additionalProperties": False}
ENEMY = {"type": "object", "description": "an enemy build: hero, level or souls, items, tiers; optional shred "
                                          "{\"spirit\": %} for its abilities' resist shred on me", "properties": {
    **{k: v for k, v in BUILD["properties"].items() if k in ("hero", "level", "souls", "items", "tiers")},
    "shred": {"type": "object", "additionalProperties": {"type": "number"}}},
    "additionalProperties": False}
HOLDER = {"type": "object", "description": (
    "whose ability: a build (" + BUILD_WHAT + "), from which Spirit Power, weapon damage and timer bonuses are worked "
    "out; or the stats directly: spirit_power, weapon_pct, duration_pct, cdr_pct, range_pct, bonus_charges..."),
    "properties": {**BUILD["properties"], **{k: {"type": "number"} for k, _, lst in HOLDER_STATS if not lst},
                   **{k: {"anyOf": [{"type": "number"}, {"type": "array", "items": {"type": "number"}}]}
                      for k, _, lst in HOLDER_STATS if lst}},
    "additionalProperties": False}
DETAIL = {"type": "boolean", "description": "the long form"}

TOOLS = [
    ({"name": "ability",
      "description": (
          "One ability's (or item's) numbers for its holder: damage per hit, cooldown, duration, range, charges, "
          "each with the steps that produced it and their footing. For the tooltip question: how hard does this "
          "hit me, how long am I stunned, what does +N Spirit Power do to my ability ('add')."),
      "input_schema": {"type": "object", "properties": {
          "name": {"type": "string", "description": "e.g. 'Static Charge', 'Seven/Storm Cloud', 'Sleep Dagger'"},
          "tier": {"type": "integer", "description": "upgrades the holder owns on it, 0-3"},
          "holder": HOLDER,
          "target_resist": {"type": "object", "description": "the target's resists %: spirit, bullet, debuff",
                            "properties": {k: {"type": "number"} for k in ("spirit", "bullet", "debuff")},
                            "additionalProperties": False},
          "add": {"type": "object", "description": "show each number again with this much more: spirit_power, weapon_pct",
                  "properties": {"spirit_power": {"type": "number"}, "weapon_pct": {"type": "number"}},
                  "additionalProperties": False},
          "detail": DETAIL},
          "required": ["name"], "additionalProperties": False}},
     t_ability),
    ({"name": "build",
      "description": (
          "My build as the game's stat panel shows it: Spirit Power, weapon damage, health, resists, the gun, "
          "effective health per damage type, souls to my next spending step. With 'candidates', each one added "
          "alone: what I pay, what it changes, which step it completes, what it cannot be given a number for; with "
          "'together', the candidates bought as one purchase (total price, slots, the panel after, steps crossed). "
          "Lines that hold only sometimes are listed, not counted. 'scenario' turns on the fight model (assumed "
          "fight length, hit rates), labelled as such."),
      "input_schema": {"type": "object", "properties": {
          "me": BUILD,
          "candidates": {"type": "array", "items": {"type": "string"}, "description": "items to try, each alone"},
          "together": {"type": "boolean", "description": "true: buy the candidates together as one purchase (total "
                                                         "price, slots, the panel after, steps crossed)"},
          "sell": {"type": "string", "description": "the owned item I would sell for a slot (with free_slots 0)"},
          "free_slots": {"type": "integer", "description": "empty item slots now"},
          "enemy": ENEMY,
          "damage_mix": {"type": "object", "description": "shares of the damage I take, e.g. {\"bullet\": 54, "
                                                          "\"spirit\": 40, \"melee\": 6}",
                         "properties": {k: {"type": "number"} for k in ("bullet", "spirit", "melee", "other")},
                         "additionalProperties": False},
          "scenario": {"anyOf": [{"type": "boolean"}, {"type": "object", "additionalProperties": {"type": "number"}}],
                       "description": "true, or assumption overrides such as {\"fight_s\": 20}: the fight model"},
          "detail": DETAIL},
          "required": ["me"], "additionalProperties": False}},
     t_build),
    ({"name": "counters",
      "description": (
          "What answers a threat: a hero (its kit, and with 'enemy' its build), an ability or item, an effect "
          "('stun', 'healing') or a damage type ('spirit damage'); which items block, remove or reduce it, how "
          "each is known, and what I pay given 'owned' and 'budget'. With 'by': does that one answer work on the "
          "target, and under what condition."),
      "input_schema": {"type": "object", "properties": {
          "target": {"type": "string", "description": "a hero, ability, item, effect or 'bullet / spirit / melee damage'"},
          "enemy": ENEMY,
          "by": {"type": "string", "description": "one proposed answer, e.g. 'Dispel Magic'"},
          "budget": {"type": "integer", "description": "souls in hand"},
          "owned": {"type": "array", "items": {"type": "string"}, "description": "my items"},
          "detail": DETAIL},
          "required": ["target"], "additionalProperties": False}},
     t_counters),
    ({"name": "lookup",
      "description": (
          "The fact card of a hero, item, ability, effect or hero gun, with citations. An item also gets its shop "
          "text, price, slot, what selling returns, what it builds from and into, and with 'owned' what I pay."),
      "input_schema": {"type": "object", "properties": {
          "name": {"type": "string"},
          "owned": {"type": "array", "items": {"type": "string"}, "description": "my items"},
          "detail": DETAIL},
          "required": ["name"], "additionalProperties": False}},
     t_lookup),
    ({"name": "opinion",
      "description": (
          "What video creators, written guides and Reddit commenters say: opinion, not fact, with who says it. "
          "'buying' is the book on how to decide a buy (chapters 1-12); the other pages are game states. Just "
          "'page' for the contents, 'section' for one state or chapter, 'find' for passages with some words. "
          "Pages: " + "; ".join(f"{k} ({v})" for k, v in OPINION_PAGES.items())),
      "input_schema": {"type": "object", "properties": {
          "page": {"type": "string", "enum": sorted(OPINION_PAGES)},
          "section": {"type": ["string", "integer"], "description": "a heading's words, or a chapter number"},
          "find": {"type": "string", "description": "words every returned passage must contain"}},
          "required": ["page"], "additionalProperties": False}},
     t_opinion),
]
TOOLS.sort(key=lambda t: t[0]["name"])
FUNCS = {d["name"]: f for d, f in TOOLS}
SCHEMA_KEYS = {d["name"]: list(d["input_schema"]["properties"]) for d, _ in TOOLS}


# ------------------------------------------------------------------ bound to a moment (coach/snapshot.py)
BOUND_SAYS = {
    "build": "Bound to this moment: leave out 'me' for your build as it is now; 'enemy' may be just a hero name; "
             "free_slots and damage_mix default to this moment's.",
    "counters": "Bound to this moment: 'owned' and 'budget' default to your items and souls in hand, and an enemy "
                "hero as target gets their build as of now.",
    "lookup": "Bound to this moment: 'owned' defaults to your items.",
    "ability": "Bound to this moment: 'holder' defaults to whoever has the ability in this match (you, or the enemy "
               "or teammate); a hero name as 'holder' takes that player's build as of now.",
    "opinion": "page 'buying' is the book the brief's questions come from: open a chapter when you want its reasoning.",
}


def _tiers_of(abilities):
    """Snapshot ability tiers -> (tool tiers, names not read). Snapshot: None = not read, -1 = not unlocked."""
    if not abilities or all(a.get("tier") is None for a in abilities):
        return None, []
    return [0 if a["tier"] is None else a["tier"] for a in abilities], [a["name"] for a in abilities if a["tier"] is None]


def _player(snap, hero):
    """(side, build dict) for a hero in the Snapshot: me, an enemy or an ally; (None, None) when not in it."""
    me = snap.get("me") or {}
    h = (hero or "").lower().strip()
    if h == (me.get("hero") or "").lower():
        b = {"hero": me["hero"], "items": list(me.get("items") or [])}
        if me.get("level"):
            b["level"] = me["level"]
        elif me.get("net_worth") is not None:
            b["souls"] = max(0, me["net_worth"] - START_SOULS)
        tiers, _ = _tiers_of(me.get("abilities"))
        if tiers:
            b["tiers"] = tiers
        return "me", b
    for side, rows in (("enemy", snap.get("enemies") or []), ("ally", snap.get("allies") or [])):
        for r in rows:
            if r["hero"].lower() == h:
                b = {"hero": r["hero"]}
                if r.get("items") is not None:
                    b["items"] = list(r["items"])
                if r.get("souls") is not None:
                    b["souls"] = max(0, r["souls"] - START_SOULS)
                if r.get("tiers") and all(t is not None for t in r["tiers"]):
                    b["tiers"] = list(r["tiers"])
                return side, b
    return None, None


START_SOULS = 600   # the screen and the record show net worth; the tools' 'souls' count from 0 (economy_and_slots.md)


def _fill_build(snap, given, keys):
    """A build argument filled from the Snapshot: a hero name, or an object whose missing keys come from that
    player's build as of the moment. -> (build, side or None, filled keys)."""
    if isinstance(given, str):
        given = {"hero": given}
    side, b = _player(snap, given.get("hero"))
    if b is None:
        return given, None, []
    out = {k: v for k, v in b.items() if k in keys}
    if "level" in given or "souls" in given:
        out.pop("level", None)
        out.pop("souls", None)
    out.update(given)
    return out, side, sorted(k for k in out if k not in given and k != "hero")


def _read_age(snap, hero, keys):
    """' (items as of 5:10, 7 min ago)' when the enemy build filled in rests on a read older than a minute."""
    if "items" not in keys and "souls" not in keys and "tiers" not in keys:
        return ""
    row = next((r for r in snap.get("enemies") or [] if r["hero"] == hero), None)
    if row is None:
        return ""
    from coach.sections import as_of_text
    now = (snap.get("at") or {}).get("clock_s")
    items = as_of_text(now, row.get("items_age_s")) if "items" in keys else ""
    board = as_of_text(now, (snap.get("at") or {}).get("board_age_s")) if {"souls", "tiers"} & set(keys) else ""
    if items and board and items != board:
        return f" (items {items}; souls and tiers {board})"
    return f" ({items or board})" if items or board else ""


def fill(name, inp, snap):
    """-> (input with this moment's defaults, ctx): ctx says what was taken from the moment."""
    inp, ctx, took = dict(inp), {}, []
    me = snap.get("me") or {}
    hero = me.get("hero")
    if name == "build":
        given = inp.get("me")
        if given is None or (isinstance(given, dict) and given.get("hero", hero) == hero):
            b, _, keys = _fill_build(snap, dict(given or {}, hero=hero), BUILD_KEYS)
            inp["me"] = b
            if given is None:
                ctx["me"] = True
                took.append(f"your build ({hero}: level, items, tiers)")
                ctx["me_tiers_unread"] = _tiers_of(me.get("abilities"))[1]
            elif keys:
                took.append("your " + ", ".join(keys))
        if inp.get("enemy") is not None:
            if not isinstance(inp["enemy"], (str, dict)):
                raise ToolError("'enemy' is a hero name or a build object")
            e, side, keys = _fill_build(snap, inp["enemy"], ENEMY_KEYS)
            inp["enemy"] = e
            if keys:
                took.append(f"{e['hero']}'s " + ", ".join(keys) + _read_age(snap, e["hero"], keys))
        if inp.get("free_slots") is None and (me.get("slots") or {}).get("free") is not None:
            inp["free_slots"] = me["slots"]["free"]
            took.append("free_slots")
        mix = (snap.get("damage_taken") or {}).get("mix")
        if inp.get("damage_mix") is None and mix:
            inp["damage_mix"] = mix
            took.append("damage_mix (your death panels)")
    elif name == "counters":
        if not inp.get("by"):
            if inp.get("owned") is None and me.get("items") is not None:
                inp["owned"] = list(me["items"])
                took.append("owned")
            if inp.get("budget") is None and me.get("souls_in_hand") is not None:
                inp["budget"] = me["souls_in_hand"]
                took.append("budget (souls in hand)")
            tgt = inp.get("target")
            if isinstance(inp.get("enemy"), str):
                inp["enemy"] = {"hero": inp["enemy"]}
            if isinstance(tgt, str) and (inp.get("enemy") is None or isinstance(inp["enemy"], dict)):
                side, _ = _player(snap, tgt)
                if side == "enemy":
                    e, _, keys = _fill_build(snap, dict(inp.get("enemy") or {}, hero=tgt), ENEMY_KEYS)
                    inp["enemy"] = e
                    if keys:
                        took.append(f"{e['hero']}'s " + ", ".join(keys) + _read_age(snap, e["hero"], keys))
    elif name == "lookup":
        if inp.get("owned") is None and me.get("items") is not None:
            inp["owned"] = list(me["items"])
    elif name == "ability":
        holder = inp.get("holder")
        if holder is None:
            owner = _owner(inp.get("name"))
            holder = owner or hero
        if isinstance(holder, str) or (isinstance(holder, dict) and holder.get("hero")
                                       and not any(k in holder for k in BUILD_KEYS if k != "hero")):
            hd = {"hero": holder} if isinstance(holder, str) else holder
            b, side, keys = _fill_build(snap, hd, BUILD_KEYS)
            if side is None and isinstance(holder, str):
                raise ToolError(f"holder '{holder}' is not a hero in this match: give a build object")
            inp["holder"] = b
            ctx["holder"] = bool(keys)
            if keys:
                took.append(f"holder {b['hero']}'s " + ", ".join(keys)
                            + (_read_age(snap, b["hero"], keys) if side == "enemy" else ""))
    ctx["took"] = took
    return inp, ctx


def _owner(name):
    """The hero whose ability `name` is, or None (an item, or not found)."""
    if not isinstance(name, str):
        return None
    q = query()
    try:
        slot = q.slots.get(q._find(name, "ability", "item"))
    except (ValueError, KeyError):
        return None
    return q._name(slot["s"]) if slot else None


def definitions(bound=False):
    """Tool definitions for the request (a fresh copy, sorted by name, so the cached prefix is byte-stable). Bound:
    each description gains one line on what this moment fills in, and build's 'me' is no longer required."""
    defs = json.loads(json.dumps([d for d, _ in TOOLS]))
    if bound:
        for d in defs:
            d["description"] += " " + BOUND_SAYS[d["name"]]
            if d["name"] == "build":
                d["input_schema"]["required"] = []
                d["input_schema"]["properties"]["enemy"] = {"anyOf": [{"type": "string"}, ENEMY]}
            if d["name"] == "counters":
                d["input_schema"]["properties"]["enemy"] = {"anyOf": [{"type": "string"}, ENEMY]}
            if d["name"] == "ability":
                d["input_schema"]["properties"]["holder"] = {"anyOf": [{"type": "string"}, HOLDER]}
    return defs


def bind(snap):
    """-> (definitions, run): the five tools with this moment's facts as defaults. `run(name, input)` as run_tool."""
    return definitions(bound=True), (lambda name, inp, cap=RESULT_CAP: run_tool(name, inp, cap, snap=snap))


def run_tool(name, inp, cap=RESULT_CAP, snap=None):
    """-> {"content": str, "is_error": bool}. Never raises. With `snap`, missing arguments come from the moment."""
    if not isinstance(inp, dict):
        return {"content": "error: the tool input must be a JSON object", "is_error": True}
    fn = FUNCS.get(name)
    if fn is None:
        return {"content": f"error: no tool named '{name}'. Tools: {', '.join(FUNCS)}", "is_error": True}
    known = SCHEMA_KEYS[name]
    bad = [k for k in inp if k not in known]
    if bad:
        return {"content": f"error from {name}: unknown argument(s) {', '.join(bad)}; this tool takes: "
                           f"{', '.join(known)}", "is_error": True}
    ctx = {}
    try:
        if snap is not None:
            inp, ctx = fill(name, inp, snap)
        elif name == "build" and inp.get("me") is None:
            raise ToolError("'me' is required")
        text = fn(inp, ctx)
    except ToolError as e:
        return {"content": f"error from {name}: {e}", "is_error": True}
    except Exception as e:                                   # a bug in the underlying code: report, do not crash
        return {"content": f"error from {name} (internal, {type(e).__name__}): {e}. Try other arguments or answer "
                           "without this tool.", "is_error": True}
    head = KIND[name] + ("" if name == "opinion" else "\n" + LEGEND)
    if name == "build":
        head += "\nhere: " + shop().FOOTING
    if ctx.get("took"):
        head += "\nfrom this moment: " + "; ".join(ctx["took"])
    text = f"{head}\n{text.strip()}"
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
