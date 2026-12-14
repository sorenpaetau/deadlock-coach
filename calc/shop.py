"""What a strong player computes at the shop, on the footing each number has. The calculator's default path.

Each function returns rows or dicts; render_* turn them into a few short lines. Nothing here assumes how a fight
goes: no fight length, hit rate, uptime or share of time at low health (that is calc/scenario.py, off by default).
A line that holds only while something is true (below 50% health, at full stacks, while a buff is up) is listed with
its value while it holds and is counted in no number.

Footing: a number without a tag is [file] (the game files and arithmetic on them); the stat panel's Spirit Power,
weapon damage % and max health, and what an upgrade costs, are also checked against match records [record]
(calc/record_check.py). FOOTING says this once per result. A line carries a tag only where its footing differs:
[wiki] a rule from deadlock.wiki (resists stack by multiplying); [inferred] our reading, not confirmed; [unknown]
not established.

  state(D, hero, items, boons, tiers, ...)       the build's stat panel, effective health, spending steps
  candidate(D, st, name, sell=..., enemy=...)    one item added: price, slot, sale, what changes, its conditions
  next_steps(D, st, candidates)                  souls to the next spending step per category; who completes it
  enemy_state(D, hero, items, souls, tiers)      an enemy's spirit hits at its real states (health above/below 65%)
  thresholds(D, item, enemy)                     a threshold item (Spellbreaker 175) against those hits
"""
import re

from calc import deadlock_calc as C
from game import economy

LEGEND = ("[file] game files (stats, tooltip text) and arithmetic on them · [record] checked against match records · "
          "[wiki] deadlock.wiki · [inferred] our reading or rule, not confirmed · [unknown] not established")
# the block's own footing, said once: what an untagged line rests on
FOOTING = ("untagged = [file]; the stat panel's Spirit Power, weapon %, max health and every upgrade price are also "
           "[record]; selling returns half the price (all of it if sold before leaving the shop [wiki])")

# the stat panel numbers record_check compares with match records [record]; the rest of the panel is [file]
RECORD_CHECKED = {"spirit_power", "weapon_pct", "max_health"}
CHANNEL_WORDS = {"sp": "Spirit Power", "sp_pct": "Spirit Power %", "weapon_pct": "weapon damage %",
                 "health": "max health", "health_pct_base": "% base health", "max_health_pct": "max health %",
                 "bullet_resist": "bullet resist %", "spirit_resist": "spirit resist %", "melee_resist": "melee resist %",
                 "fire_rate_pct": "fire rate %", "cdr": "cooldown reduction %", "range_pct": "ability range %",
                 "radius_pct": "ability radius %", "spirit_shred": "spirit resist on the target %",
                 "bullet_shred": "bullet resist on the target %", "spirit_amp": "spirit damage taken by the target %",
                 "out_dmg_pct": "damage dealt %", "bullet_lifesteal": "bullet lifesteal %",
                 "spirit_lifesteal": "spirit lifesteal %", "regen": "health regen /s", "move_speed": "move speed",
                 "debuff_resist": "debuff resist %", "clip_pct": "ammo %", "duration_pct": "ability duration %",
                 "melee_pct": "melee damage %", "heavy_melee_pct": "heavy melee damage %", "reload_pct": "reload time %"}


def _n(x, nd=0):
    return C.f(x, nd)


# ------------------------------------------------------------------------------------------------ state
def state(D, hk, item_keys, boons, tiers=(0, 0, 0, 0), souls=None, level=None, free_slots=None, **kw):
    """The build as the game shows it. kw: compute()'s target, shred, pickups, imbue, damage_mix, barrier."""
    kw = {k: v for k, v in kw.items() if k not in ("A", "scenario")}
    item_keys = D.collapse_components(list(item_keys))[0]
    R = C.compute(D, hk, item_keys, boons, tiers, **kw)
    spent = {cat: R["spent"][cat] for cat in ("Weapon", "Vitality", "Spirit")}
    steps = {}
    for cat, v in spent.items():
        reached, nxt = economy.step_reached(D.invest[cat], v)
        steps[cat] = {"spent": v, "bonus": R["investment"][cat],
                      "next_at": nxt["GoldThreshold"] if nxt else None,
                      "next_bonus": float(nxt["Bonus"]) if nxt else None,
                      "to_next": nxt["GoldThreshold"] - v if nxt else None}
    return {"R": R, "D": D, "hk": hk, "hero": R["hero"], "items": list(item_keys), "boons": boons,
            "tiers": tuple(tiers), "souls": souls, "level": level, "free_slots": free_slots, "kw": kw,
            "steps": steps}


def panel(R):
    """The stat panel: what the game shows at a quiet moment. Gun numbers have no headshots, falloff or resist."""
    return {"spirit_power": R["spirit_power"], "weapon_pct": R["weapon_pct"], "max_health": R["max_health"],
            "bullet_resist": R["bullet_resist"] * 100, "spirit_resist": R["spirit_resist"] * 100,
            "debuff_resist": R["debuff_resist"] * 100, "bullet": R["bullet"], "rps": R["rps"], "clip": R["clip"],
            "reload": R["reload"], "burst_dps": R["burst_dps"], "sustained_dps": R["sustained_dps"],
            "ehp_bullet": R["ehp_bullet"], "ehp_spirit": R["ehp_spirit"], "ehp_melee": R["ehp_melee"]}


def ehp_rows(R):
    """Effective health against each damage type, with the resist that applies (no fight in it): HP / (1 - resist)
    [wiki: resists multiply], plus the health-bar split where a resist holds only below 50% health."""
    out = []
    for typ, key, rk in (("bullet", "ehp_bullet", "bullet_resist"), ("spirit", "ehp_spirit", "spirit_resist"),
                         ("melee", "ehp_melee", "melee_resist_total")):
        row = {"type": typ, "ehp": R[key], "resist": R[rk] * 100, "hp": R["max_health"]}
        hb = (R.get("ehp_health_bar") or {}).get(typ)
        if hb:
            row["health_bar"] = hb
        out.append(row)
    if R.get("ehp_mix"):
        out.append({"type": "mix", "ehp": R["ehp_mix"], "shares": R["damage_mix"]})
    return out


def render_state(st, who=None, steps=True):
    """`who`: a short line in place of the build's own (when the build is the one the request already shows);
    `steps`: the spending-steps line (left out when the request already shows it)."""
    R = st["R"]
    p = panel(R)
    lv = f", level {st['level']}" if st.get("level") else ""
    so = f"souls {st['souls']:,}{lv}, " if st.get("souls") is not None else ""
    out = [who or (f"{R['hero']}: {so}{st['boons']} boons, ability tiers {C.tier_text(st['tiers'])}; items "
                   + (", ".join(st["D"].shop[k]["Name"] for k in st["items"]) or "none"))]
    out.append(f"stat panel: Spirit Power {_n(p['spirit_power'], 1)}, "
               f"weapon damage +{_n(p['weapon_pct'])}%, max health {_n(p['max_health'])}, bullet resist "
               f"{_n(p['bullet_resist'], 1)}%, spirit resist {_n(p['spirit_resist'], 1)}%, debuff resist "
               f"{_n(p['debuff_resist'])}%")
    out.append(f"gun: {_n(p['bullet'], 2)} per bullet, {_n(p['rps'], 2)} shots/s, clip {_n(p['clip'])}, reload "
               f"{_n(p['reload'], 2)} s -> {_n(p['sustained_dps'], 1)} DPS sustained ({_n(p['burst_dps'], 1)} "
               f"without reloads); no headshots, falloff or target resist in it")
    out.append("effective health [wiki: HP / (1 - resist)]: " + "; ".join(_ehp_text(r) for r in ehp_rows(R)))
    if steps:
        out.append("spending steps: " + "; ".join(_step_text(cat, s) for cat, s in st["steps"].items()))
    if R["conditions"]:
        out.append("only while a condition holds, counted in no number above: "
                   + "; ".join(_cond_text(c) for c in R["conditions"]))
    if R["rules"]:
        out.append("unsettled rules these numbers use: " + ", ".join(sorted(R["rules"])) + " (calc/README.md)")
    if R.get("enemy_shred") is None:
        out.append("enemy shred on you: none given (against shred your resists read high)")
    return "\n".join(out)


def _ehp_text(r):
    if r["type"] == "mix":
        sh = ", ".join(f"{k} {v * 100:.0f}%" for k, v in r["shares"].items() if v)
        return f"vs your damage mix ({sh}) {_n(r['ehp'])}"
    t = f"vs {r['type']} {_n(r['ehp'])} (resist {_n(r['resist'], 1)}%)"
    hb = r.get("health_bar")
    if hb:
        t += (f", {_n(hb['ehp'])} counting {', '.join(hb['items'])} below {hb['fraction'] * 100:.0f}% health "
              f"(resist {hb['above'] * 100:.1f}% above, {hb['below'] * 100:.1f}% below: each half of the bar "
              f"through its own resist)")
    return t


def _step_text(cat, s):
    t = f"{cat} {s['spent']:,} spent, +{s['bonus']:g}{_unit(cat)}"
    if s["next_at"] is not None:
        t += f", next +{s['next_bonus']:g} at {s['next_at']:,} ({s['to_next']:,} to go)"
    return t


def _unit(cat):
    return {"Weapon": "% weapon damage", "Vitality": "% base health", "Spirit": " Spirit Power"}[cat]


def _cond_text(c, with_item=True):
    v = c["on"]
    unit = CHANNEL_WORDS.get(c["ch"], c["ch"].replace("_", " "))
    return (f"{c['item'] + ' ' if with_item else ''}{'+' if v >= 0 else ''}{_n(v, 1)} {unit} {c['when']}")


# ------------------------------------------------------------------------------------------------ candidate
def candidate(D, st, name, sell=None, free_slots=None, enemy=None):
    """One item added to the build: what it costs, what slot it needs, what changes on the panel and in effective
    health (split into the item's own part and the spending step it crosses), its conditional lines with their
    values while they hold, and what no number values. Alternatives, not a sum: each against the same build."""
    ck = D.find_item(name)
    it = D.shop[ck]
    out = {"name": it["Name"], "key": ck, "category": C.SLOT_NAME[it["Slot"]], "tier": it["Tier"],
           "price": it["Cost"], "sale_return": int(it["Cost"] * C.SELL_RATIO)}
    ck_, res = C._candidate(D, st["items"], it["Name"])
    if isinstance(res, str):
        out["skip"] = res
        return out
    new_items, pay, comps = res
    out.update(pay=pay, consumes=[D.shop[c]["Name"] for c in comps])
    free = st.get("free_slots") if free_slots is None else free_slots
    if comps:
        out["slot"] = "takes its component's slot"
    elif free is None:
        out["slot"] = "needs a free slot (free slots not given)"
    elif free > 0:
        out["slot"] = f"needs a slot ({free} free)"
    else:
        sk = D.find_item(sell) if isinstance(sell, str) else sell
        if not sk:
            out["slot"] = "NO FREE SLOT: something must be sold first"
        elif sk not in st["items"]:
            out["slot"] = f"NO FREE SLOT; {D.shop[sk]['Name']} is not in the build"
        else:
            back = int(D.shop[sk]["Cost"] * C.SELL_RATIO)
            out["slot"] = f"sells {D.shop[sk]['Name']} for a slot"
            out["sell"] = {"name": D.shop[sk]["Name"], "back": back, "net_pay": pay - back}
            new_items = [k for k in new_items if k != sk]
    kw = st["kw"]
    R0 = st["R"]
    R1 = C.compute(D, st["hk"], new_items, st["boons"], st["tiers"], **kw)
    cat = out["category"]
    p0, p1 = panel(R0), panel(R1)
    out["panel"] = {k: (p0[k], p1[k]) for k in p0 if abs(p1[k] - p0[k]) > 1e-9}
    if R1["investment"][cat] != R0["investment"][cat]:
        Rf = C.compute(D, st["hk"], new_items, st["boons"], st["tiers"], **dict(kw, invest_spent=R0["spent"]))
        pf = panel(Rf)
        out["step"] = {"category": cat, "spent": (R0["spent"][cat], R1["spent"][cat]),
                       "bonus": (R0["investment"][cat], R1["investment"][cat]),
                       "part": {k: p1[k] - pf[k] for k in out["panel"] if abs(p1[k] - pf[k]) > 1e-9}}
    hb0, hb1 = R0.get("ehp_health_bar") or {}, R1.get("ehp_health_bar") or {}
    out["health_bar"] = {t: (hb0[t]["ehp"] if t in hb0 else R0[f"ehp_{t}"], hb1[t]["ehp"]) for t in hb1}
    if R0.get("ehp_mix"):
        out["mix"] = (R0["ehp_mix"], R1["ehp_mix"])
    out["conditions"] = [c for c in R1["conditions"] if c["key"] == ck]
    out["abilities"] = _ability_changes(R0, R1)
    out["not_valued"] = C.cannot_value(D, ck)
    out["deny"] = C.deny_words(D, ck, enemy_hits_for_compute(enemy) if enemy else None)
    out["thresholds"] = thresholds(D, it["Name"], enemy) if enemy else []
    return out


def package(D, st, names, sell=None, free_slots=None):
    """Several items bought together, in the order given, as one purchase: the total price for this inventory (a
    later item that upgrades an earlier one, or a component they share, priced as the shop would), slots needed
    against slots free, the stat panel after, and the spending steps crossed. Same arithmetic as candidate()."""
    items, pay, rows = list(st["items"]), 0, []
    for n in names:
        ck, res = C._candidate(D, items, n)
        if isinstance(res, str):
            rows.append({"name": D.shop[ck]["Name"], "skip": res})
            continue
        items, p, comps = res
        pay += p
        rows.append({"name": D.shop[ck]["Name"], "pay": p, "consumes": [D.shop[c]["Name"] for c in comps],
                     "slot": not comps, "key": ck})     # an upgrade takes its component's slot
    out = {"rows": rows, "pay": pay, "price": sum(D.shop[r["key"]]["Cost"] for r in rows if r.get("key"))}
    need = sum(1 for r in rows if r.get("slot"))
    free = st.get("free_slots") if free_slots is None else free_slots
    out.update(slots_needed=need, free=free)
    if sell:
        sk = D.find_item(sell) if isinstance(sell, str) else sell
        if sk in items:
            back = int(D.shop[sk]["Cost"] * C.SELL_RATIO)
            items = [k for k in items if k != sk]
            out["sell"] = {"name": D.shop[sk]["Name"], "back": back}
            if free is not None:
                free += 1
        else:
            out["sell"] = {"name": D.shop[sk]["Name"], "missing": True}
    out["fits"] = None if free is None else need <= free
    R0 = st["R"]
    R1 = C.compute(D, st["hk"], items, st["boons"], st["tiers"], **st["kw"])
    p0, p1 = panel(R0), panel(R1)
    out["panel"] = {k: (p0[k], p1[k]) for k in p0 if abs(p1[k] - p0[k]) > 1e-9}
    out["steps"] = [(cat, R0["spent"][cat], R1["spent"][cat], R0["investment"][cat], R1["investment"][cat])
                    for cat in ("Weapon", "Vitality", "Spirit") if R1["investment"][cat] != R0["investment"][cat]]
    out["mix"] = (R0["ehp_mix"], R1["ehp_mix"]) if R0.get("ehp_mix") else None
    out["abilities"] = _ability_changes(R0, R1)
    out["items_after"] = [D.shop[k]["Name"] for k in items]
    return out


def render_package(p, detail=False):
    names = [r["name"] for r in p["rows"] if not r.get("skip")]
    out = [f"= together: {' + '.join(names) or 'nothing'}: list prices {p['price']:,}, you pay {p['pay']:,} "
           f"with what you hold"]
    for r in p["rows"]:
        if r.get("skip"):
            out.append(f"  {r['name']}: left out ({r['skip']})")
        else:
            out.append(f"  {r['name']}: you pay {r['pay']:,}" + (f" (consumes {', '.join(r['consumes'])})"
                                                                  if r["consumes"] else "")
                       + ("; needs a slot" if r["slot"] else "; no new slot"))
    s = p.get("sell")
    if s and s.get("missing"):
        out.append(f"  sell: {s['name']} is not in the build")
    elif s:
        out.append(f"  selling {s['name']} returns {s['back']:,}: net {p['pay'] - s['back']:,}; the changes below "
                   f"are net of it")
    if p["free"] is None:
        out.append(f"  slots: needs {p['slots_needed']} (free slots not given)")
    else:
        out.append(f"  slots: needs {p['slots_needed']}, {p['free']} free"
                   + ("" if p["fits"] else ": DOES NOT FIT, something must be sold first"))
    ch = [f"{label} {_n(p['panel'][k][0], nd)} -> {_n(p['panel'][k][1], nd)}" for k, label, nd in PANEL_WORDS
          if k in p["panel"]]
    out.append("  changes: " + (", ".join(ch) if ch else "none on the panel"))
    for cat, s0, s1, b0, b1 in p["steps"]:
        out.append(f"  crosses a {cat} step: spent {s0:,} -> {s1:,}, bonus +{b0:g} -> +{b1:g}{_unit(cat)}")
    if not p["steps"]:
        out.append("  crosses no spending step")
    if p.get("mix"):
        out.append(f"  EHP vs your damage mix {_n(p['mix'][0])} -> {_n(p['mix'][1])}")
    for nm, what, a, b in p["abilities"][: None if detail else 3]:
        out.append(f"  {nm} {what} {_n(a, 2)} -> {_n(b, 2)}")
    return "\n".join(out)


def _ability_changes(R0, R1):
    """Abilities whose cooldown, duration or biggest hit the item changes: (name, what, before, after)."""
    out = []
    for a0, a1 in zip(R0["abilities"], R1["abilities"]):
        for what, v0, v1 in (("cooldown", a0["cooldown"], a1["cooldown"]),
                             ("duration", a0["duration"] and a0["duration"][1], a1["duration"] and a1["duration"][1]),
                             ("biggest hit", a0["max_hit"], a1["max_hit"])):
            if v0 and v1 and abs(v1 - v0) > 1e-6:
                out.append((a1["name"], what, v0, v1))
    return out


PANEL_WORDS = (("spirit_power", "Spirit Power", 1), ("weapon_pct", "weapon damage %", 0), ("max_health", "max health", 0),
               ("bullet_resist", "bullet resist %", 1), ("spirit_resist", "spirit resist %", 1),
               ("debuff_resist", "debuff resist %", 0), ("bullet", "per bullet", 2), ("rps", "shots/s", 2),
               ("clip", "clip", 0), ("reload", "reload s", 2), ("sustained_dps", "gun DPS", 1),
               ("ehp_bullet", "EHP vs bullet", 0), ("ehp_spirit", "EHP vs spirit", 0), ("ehp_melee", "EHP vs melee", 0))


def render_candidate(c, detail=False):
    if c.get("skip"):
        return f"+ {c['name']}: {c['skip']}"
    pay = f"you pay {c['pay']:,}" + (f" (consumes {', '.join(c['consumes'])})" if c["consumes"] else "")
    head = (f"+ {c['name']}: {c['category']} T{c['tier']}, {c['price']:,} souls, {pay}; {c['slot']}; "
            f"sells for {c['sale_return']:,}")
    out = [head]
    if c.get("sell"):
        s = c["sell"]
        out.append(f"  selling {s['name']} returns {s['back']:,}: net {s['net_pay']:,}; the changes below are net of it")
    ch = []
    for k, label, nd in PANEL_WORDS:
        if k in c["panel"]:
            a, b = c["panel"][k]
            t = f"{label} {_n(a, nd)} -> {_n(b, nd)}"
            part = (c.get("step") or {}).get("part", {}).get(k)
            if part and abs(part) > 10 ** -nd / 2:
                t += f" ({'+' if part > 0 else ''}{_n(part, nd)} of it from the step)"
            ch.append(t)
    if ch:
        out.append("  changes: " + ", ".join(ch))
    else:
        out.append("  no panel number changes")
    if c.get("step"):
        s = c["step"]
        out.append(f"  crosses a {s['category']} step: spent {s['spent'][0]:,} -> {s['spent'][1]:,}, bonus "
                   f"+{s['bonus'][0]:g} -> +{s['bonus'][1]:g}{_unit(s['category'])}")
    for t, (a, b) in c.get("health_bar", {}).items():
        out.append(f"  EHP vs {t} over the health bar (resist below 50% applies to the lower half) {_n(a)} -> {_n(b)}")
    if c.get("mix"):
        out.append(f"  EHP vs your damage mix {_n(c['mix'][0])} -> {_n(c['mix'][1])}")
    for nm, what, a, b in c["abilities"][: None if detail else 3]:
        out.append(f"  {nm} {what} {_n(a, 2)} -> {_n(b, 2)}")
    if c["conditions"]:
        out.append("  only while: " + "; ".join(_cond_text(x, False) for x in c["conditions"])
                   + " (counted in no number above)")
    for t in c.get("thresholds") or []:
        out.append("  " + threshold_text(t))
    if c.get("deny"):
        out.append("  " + c["deny"])
    if c.get("not_valued"):
        out.append("  no number for: " + "; ".join(c["not_valued"]))
    return "\n".join(out)


def shared_components(D, st, names):
    """Candidates that upgrade the same owned component: only one of them gets the discount. Text, one line per
    shared component, or "" (2026-12-14: this returned shared_component_words' dict, which broke any caller that
    printed or joined it as soon as two candidates shared a component)."""
    by = {}
    for n in names:
        ck, res = C._candidate(D, st["items"], n)
        if isinstance(res, str):
            continue
        for comp in res[2]:
            if ck not in by.setdefault(comp, []):
                by[comp].append(ck)
    lines = []
    for comp, ks in by.items():
        if len(ks) > 1:
            two = len(ks) == 2
            lines.append(f"{', '.join(D.shop[k]['Name'] for k in ks[:-1])} and {D.shop[ks[-1]]['Name']} "
                         f"{'both' if two else 'all'} upgrade your {D.shop[comp]['Name']}: buy one and the "
                         f"{'other costs its' if two else 'others cost their'} full list price "
                         f"({', '.join(D.shop[k]['Name'] + ' ' + format(D.shop[k]['Cost'], ',') for k in ks)}) [file]")
    return "\n".join(lines)


# ------------------------------------------------------------------------------------------------ steps
def next_steps(D, st, names=()):
    """Per category: souls to the next spending step, and which candidates' payment completes it [file]."""
    out = []
    for cat, s in st["steps"].items():
        if s["next_at"] is None:
            out.append({"category": cat, "to_next": None, "bonus": s["bonus"], "completes": []})
            continue
        done = []
        for n in names:
            ck = D.find_item(n)
            it = D.shop[ck]
            if C.SLOT_NAME[it["Slot"]] != cat:
                continue
            ck_, res = C._candidate(D, st["items"], it["Name"])
            if isinstance(res, str):
                continue
            # spending counts what the build holds: the new item's full cost, less consumed components' cost
            add = it["Cost"] - sum(D.shop[c]["Cost"] for c in res[2] if C.SLOT_NAME[D.shop[c]["Slot"]] == cat)
            if add >= s["to_next"]:
                done.append(it["Name"])
        out.append({"category": cat, "to_next": s["to_next"], "at": s["next_at"], "bonus": s["bonus"],
                    "next_bonus": s["next_bonus"], "completes": done})
    return out


def render_steps(rows):
    parts = []
    for r in rows:
        if r["to_next"] is None:
            parts.append(f"{r['category']}: last step reached (+{r['bonus']:g}{_unit(r['category'])})")
            continue
        parts.append(f"{r['category']}: {r['to_next']:,} souls to +{r['next_bonus']:g}{_unit(r['category'])} "
                     f"(now +{r['bonus']:g})" + (f"; completed by {', '.join(r['completes'])}" if r["completes"] else ""))
    return "souls to the next spending step [file]: " + "; ".join(parts)


# ------------------------------------------------------------------------------------------------ enemy
def enemy_state(D, hero, items=(), souls=None, tiers=None, boons=None):
    """An enemy build at its real states: its stat panel, and its single spirit hits per ability at panel Spirit
    Power and with each condition that adds Spirit Power holding (Enchanter's Emblem above 65% health)."""
    ehk = D.find_hero(hero) if hero not in D.heroes else hero
    keys = D.collapse_components([D.find_item(n) if n not in D.shop else n for n in items])[0]
    said = "tiers as given" if tiers else "TIERS NOT GIVEN: T0 assumed"
    tiers = tuple(tiers) if tiers else (0, 0, 0, 0)
    boons = D.boons_from_souls(souls) if boons is None else boons
    R = C.compute(D, ehk, keys, boons, tiers)
    groups = []
    for c in R["conditions"]:
        if c["ch"] in ("sp", "sp_pct") and c["uses"] and tuple(c["uses"]) not in [g[0] for g in groups]:
            groups.append((tuple(c["uses"]), c["when"]))
    # the panel state is the complement of the conditions (Emblem's Spirit Power holds above 65%: panel = below)
    low = [COMPLEMENT[u[0]] for u, _ in groups if len(u) == 1 and u[0] in COMPLEMENT]
    base_label = " and ".join(low) if low and len(low) == len(groups) else "stat panel"
    states = [(base_label, R, ())] + [(when, C.compute(D, ehk, keys, boons, tiers, on=set(u)), u) for u, when in groups]
    hits = []
    for a in R["abilities"]:
        rows = _single_spirit_rows(a)
        if not rows:
            continue
        best = max(rows, key=lambda d: d["value"])
        vals = []
        for label, Rs, u in states:
            a_s = next(x for x in Rs["abilities"] if x["slot"] == a["slot"])
            d_s = next(d for d in a_s["damage"] if d["key"] == best["key"])
            vals.append((label, d_s["value"], Rs["spirit_power"]))
        hits.append({"ability": a["name"], "line": best["name"], "k": best["k"], "base": best["base"],
                     "values": vals})
    return {"hero": R["hero"], "hk": ehk, "R": R, "souls": souls, "tiers": tiers, "said": said,
            "states": [(lab, Rs["spirit_power"]) for lab, Rs, u in states], "hits": hits,
            "kit": C.enemy_kit(D, ehk, R)}


COMPLEMENT = {"hp_above_65": "below 65% health", "hp_below_50": "above 50% health"}


def _single_spirit_rows(a):
    return [d for d in a["damage"] if d["dtype"] == "spirit" and not d["per_second"]
            and not re.search(r"Per(Stack|Meter|Metre|Second|Bullet|Tick)|Percent", d["key"])]


def enemy_hits_for_compute(es):
    """compute()'s enemy_hits from an enemy_state: the panel-state hits (deny_words reads 'kit' and 'said')."""
    return {"hero": es["hero"], "tiers": es["tiers"], "said": es["said"], "kit": es["kit"],
            "hits": [(h["ability"], h["values"][0][1]) for h in es["hits"]]}


def thresholds(D, item, enemy):
    """A threshold item (Spellbreaker: spirit hits over 175) against an enemy's hits at each real state: the hit,
    whether it clears, and the Spirit Power at which it would (hit = base + k x SP) [file]."""
    Q = C._query()
    try:
        iid = Q._find(item, "item")
    except Exception:  # noqa
        return []
    thr = next((r["q"]["threshold"] for r in Q.defenses if r["s"] == iid and r["q"].get("threshold")), None)
    if not thr or not enemy:
        return []
    out = []
    for h in enemy["hits"]:
        k = h["k"]
        sp0 = h["values"][0][2]
        at_zero = h["values"][0][1] - k * sp0
        out.append({"item": item, "threshold": thr, "hero": enemy["hero"], "ability": h["ability"],
                    "line": h["line"], "values": h["values"],
                    "clears": [v > thr for _, v, _ in h["values"]],
                    "sp_needed": (thr - at_zero) / k if k else None, "said": enemy["said"]})
    return out


def threshold_text(t):
    vals = ", ".join(f"{_n(v, 1)} {('at ' + lab) if lab == 'stat panel' else lab} (SP {_n(sp, 1)})"
                     for lab, v, sp in t["values"])
    if all(t["clears"]):
        verdict = "clears it in every state"
    elif not any(t["clears"]):
        verdict = "clears it in no state"
    else:
        verdict = "clears it only " + " and ".join(lab for (lab, _, _), c in zip(t["values"], t["clears"]) if c)
    need = f"; clears at {t['sp_needed']:.0f}+ Spirit Power" if t["sp_needed"] else ""
    return (f"{t['item']} threshold {t['threshold']:g} vs {t['hero']}'s {t['ability']} {t['line']}: {vals}: "
            f"{verdict}{need}" + ("" if t["said"] == "tiers as given" else f" [{t['said']}]"))
