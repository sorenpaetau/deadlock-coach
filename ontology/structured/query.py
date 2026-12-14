"""Look up interaction facts. Each text query returns the same text as the CLI.

Stable interface for generators (see README.md "Interface"): hero_card, item_card,
answers_for_effect, answers_for_hero, answers_for_effect_rows, answers_for_hero_rows,
team_cards, effects_table, graph_for, load.
"""
import argparse
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
# A purge cannot take back a displacement that already happened (build.INSTANT).
INSTANT = {"knockback", "knockup", "pull", "swap"}
ALIASES = {"immobilize": "root", "immobilize / root": "root", "movement slow": "slow",
           "antiheal": "healing reduction", "anti-heal": "healing reduction",
           "bullets": "bullet damage", "stealth": "invisibility"}
# Answer labels. "confirmed" = a direct relation from game text or files; "confirmed (wiki)" =
# a wiki row or a rule's wiki confirmed list; "by rule" = only a general rule covers it;
# "inferred" = linked through a stat. "gets through (wiki)" / "not removed (wiki)" are wiki
# statements that a defense does NOT work on this source.
MODES = ("confirmed", "confirmed (wiki)", "by rule", "inferred", "gets through (wiki)", "not removed (wiki)")
DEFENSES = ("blocks", "removes", "reduces")
NO_SHOP = "no shop answer"
# A bonus the caster's side deals against enemies (Fixation's per-stack bullet bonus, Bloodscent's amp against
# isolated heroes). The relation's target is the caster, but the opponent is the one it hurts, so the per-hero
# answer lists include it next to the effects that land on enemies.
AGAINST_ENEMY = ("effect:outgoing_damage_amp", "effect:spirit_damage_amp")


def _read(folder, name):
    return json.loads((Path(folder) / (name + ".json")).read_text(encoding="utf-8"))


def load(folder=HERE):
    """(Re)load entities/relations/rules.json from a folder, e.g. a `build.py --out` folder."""
    global entities, relations, rules, slots, applications, defenses, wiki_links
    entities = {e["id"]: e for e in _read(folder, "entities")}
    relations = _read(folder, "relations")
    rules = _read(folder, "rules")
    slots = {r["o"]: r for r in relations if r["p"] == "has_ability"}
    applications = [r for r in relations if r["p"] == "applies" and r["tag"] != "wiki"]
    # Direct answers name an effect. Wiki rows that name an ability or item are kept apart.
    defenses = [r for r in relations if r["p"] in DEFENSES and r["o"].startswith("effect:")]
    wiki_links = [r for r in relations if r["tag"] == "wiki" and not r["o"].startswith("effect:")]


load()


def _name(eid):
    if eid.startswith("stat:"):
        return eid[5:].replace("_", " ")
    return entities[eid]["name"]


def _label(eid):
    if eid in slots:
        r = slots[eid]
        slot = "ult" if r["q"]["is_ultimate"] else str(r["q"]["slot"])
        return f"{_name(r['s'])} {slot} / {_name(eid)}"
    return _name(eid)


def _owner(eid):
    """Hero name for an ability, item name for an item."""
    return _name(slots[eid]["s"]) if eid in slots else _name(eid)


def _find(name, *kinds):
    term = name.strip().lower()
    if kinds == ("effect",):
        term = ALIASES.get(term, term)
    def norm(value):
        return re.sub("[^a-z0-9]", "", value.lower())
    hits = [eid for eid, e in entities.items() if e["type"] in kinds and
            (eid == term or norm(term) in (norm(e["name"]), norm(eid.split(":")[1])))]
    if not hits:
        raise ValueError(f"Unknown {' or '.join(kinds)} {name!r}. Missing facts are unknown.")
    if len(hits) > 1:
        raise ValueError("Specify one of " + ", ".join(hits))
    return hits[0]


def _cite(r):
    # Show the primary key. The JSON retains all supporting fields.
    first, *more = r["src"].split(" + ")
    extra = f" +{len(more)}" if more else ""
    return f"[{r['tag']} {first.rsplit('/', 1)[-1]}{extra}]"


def _stats(eid):
    props = entities[eid]["props"]
    bits = []
    for key, value in props.items():
        if value is None:
            continue
        if key == "cost":
            bits.append(f"{value:,} souls")
        elif key == "tier":
            bits.append(f"T{value}")
        elif key in ("slot", "activation", "kind"):
            bits.append(value.replace("_", " "))
        elif key == "imbue":
            bits.append("imbue")
        else:
            for suffix, unit in [("_per_s", "/s"), ("_mps", "m/s"), ("_pct", "%"), ("_s", "s"), ("_m", "m")]:
                if key.endswith(suffix):
                    bits.append(f"{key[:-len(suffix)].replace('_', ' ')} {value:g}{unit}")
                    break
            else:
                bits.append(f"{key.replace('_', ' ')} {value}")
    return ", ".join(bits) or "no listed header stats"


def _amount(q):
    if "magnitude" not in q:
        return ""
    unit = q.get("unit", "")
    return f"{q['magnitude']:g}" + ("" if unit.startswith("%") else " ") + unit


def _object(r):
    if "o_class" in r:
        q = r["q"]
        if q.get("scope"):
            return q["scope"]
        covers = r["o_class"].get("covers", [r["o_class"]["kind"]])
        return " and ".join(k.replace("_", " ") + ("" if k.endswith("control") else "s") for k in covers)
    if r["o"].startswith("effect:"):
        return _name(r["o"]).lower()
    return _label(r["o"])


def _describe(r):
    q = r["q"]
    if r["p"] == "scales_with":
        return f"{q['field']} (base {q['base']:g}) scales with {_name(r['o'])} x {q['coefficient']}"
    if r["p"] == "upgrades_into":
        return "upgrades into " + _name(r["o"])
    bits = []
    if q.get("at_tier"):
        bits.append(f"T{q['at_tier']}")
    if q.get("part"):
        bits.append(q["part"])
    bits.append(r["p"].replace("_", " ") + " " + _object(r))
    extra = " and self" if q.get("also_self") else " or self" if q.get("can_self_cast") else ""
    bits.append("on " + q["target"] + extra)
    if q.get("related_ability"):
        bits.append(f"({_name(q['related_ability'])})")
    if "magnitude" in q:
        bits.append(_amount_short(q, scaling=q.get("scaling"), spirit_only=False, short=False))
    elif q.get("magnitude_note"):
        bits.append(f"(size: {q['magnitude_note']})")
    if q.get("max_stacks"):
        bits.append(f"up to {q['max_stacks']} stacks")
    if "delay_s" in q:
        bits.append(f"after {q['delay_s']:g}s")
    if "duration_s" in q:
        bits.append("for " + _duration_text(q["duration_s"], q.get("scaling"), spirit_only=False))
        if "extension_s" in q:
            bits.append(f"(+{q['extension_s']:g}s)")
        if "duration_scales" in q:
            bits.append("(extended by duration items)" if q["duration_scales"] else f"({NO_DURATION_SCALING})")
    elif q.get("duration_note"):
        bits.append(f"(duration: {q['duration_note']})")
    if q.get("tiers"):
        bits.append(f"[{_tier_text(q)}]")
    if "chance_pct" in q:
        bits.append(f"({q['chance_pct']:g}% chance)")
    if r.get("except"):
        bits.append("except " + ", ".join(r["except"]))
    if q.get("uncleanseable"):
        bits.append("(cannot be cleansed)")
    if q.get("condition"):
        bits.append("— " + q["condition"])
    if q.get("note"):
        bits.append("— " + q["note"])
    if r.get("confirmed") or r.get("exceptions"):
        named = [e for e in r.get("confirmed", []) if "o" in e]
        notes = [e["note"] for e in r.get("confirmed", []) + r.get("exceptions", []) if "scope" in e and e.get("note")]
        notes += [f"not {_name(e['o'])}" + (f" ({_name(e['effect']).lower()})" if e.get("effect") else "")
                  for e in r.get("exceptions", []) if "o" in e]
        bits.append(f"· wiki: {len(named)} named confirmations" + "".join(f"; {n}" for n in notes))
    return " ".join(bits)


# Short names for scaling stats on compact cards ("120 +2.2/SP").
SCALE_SHORT = {"spirit": "/SP"}
# Blank-reason notes that follow from the kind of effect; cards leave these out (build.blank_notes).
ROUTINE_NOTES = {"instant", "none: on or off", "distance not recorded", "an event, no size"}
NO_DURATION_SCALING = "not extended by duration items"


def _scaling_text(scaling, of="magnitude", spirit_only=True):
    """Spirit scaling only by default (compact cards); other scaling stats (healing, weapon damage,
    per-boon) have no formula in the files and are shown in full views."""
    parts = []
    for s in scaling or []:
        if s.get("of", of) != of or (spirit_only and s["stat"] not in SCALE_SHORT):
            continue
        k = s["coefficient"]
        short = SCALE_SHORT.get(s["stat"])
        parts.append(f"+{k:g}{short}" if short else f"+{k:g}x {s['stat'].replace('_', ' ')}")
    return " ".join(parts)


def _amount_short(q, magnitude=None, scaling=None, spirit_only=True, short=True):
    """A magnitude with its unit and, directly on the number, its scaling: "22 (+0.6/SP) spirit DPS",
    "25% (+0.5/SP)", "250HP (+1.5/SP)", so a coefficient cannot be read as belonging to another value."""
    q = q if magnitude is None else {**q, "magnitude": magnitude}
    unit = q.get("unit", "")
    sc = _scaling_text(scaling, "magnitude", spirit_only)
    sc = f" ({sc})" if sc else ""
    num = f"{q['magnitude']:g}"
    if unit.startswith("%") or unit in ("m/s", "HP", "s", "m"):
        return num + ("" if short or unit.startswith("%") else " ") + unit + sc
    return num + sc + (" " + unit if unit else "")


def _duration_text(seconds, scaling, spirit_only=True):
    sc = _scaling_text(scaling, "duration", spirit_only)
    return f"{seconds:g}s" + (f" ({sc})" if sc else "")


def _tier_text(q):
    """Later upgrade tiers that change this effect, e.g. "T3 2s" or "T2 40% (+0.5/SP)"."""
    out = []
    for t in q.get("tiers", []):
        bits = []
        if "magnitude" in t:
            bits.append(_amount_short(q, t["magnitude"], t.get("scaling")))
        if "duration_s" in t:
            bits.append(f"{t['duration_s']:g}s")
        elif t.get("duration_note"):
            bits.append(t["duration_note"].split(" (")[0])
        out.append(f"T{t['tier']} " + " ".join(bits))
    return "; ".join(out)


def _compact(r):
    """One terse line: tier, verb (omitted for applies), effect, target, magnitude (+Spirit scaling),
    duration, later tiers in brackets, and a reason when the duration is blank."""
    q = r["q"]
    bits = [f"T{q['at_tier']}"] if q.get("at_tier") else []
    verb = "" if r["p"] == "applies" else r["p"].replace("_", " ") + " "
    bits.append(verb + _object(r))
    extra = "+self" if q.get("also_self") else "/self" if q.get("can_self_cast") else ""
    bits.append("→ " + q["target"] + extra)
    if "magnitude" in q:
        bits.append(_amount_short(q, scaling=q.get("scaling")))
    if q.get("max_stacks"):
        bits.append(f"x{q['max_stacks']}")
    if "duration_s" in q:
        bits.append(_duration_text(q["duration_s"], q.get("scaling")))
        if q.get("duration_scales") is False:
            bits.append(f"({NO_DURATION_SCALING})")
    elif q.get("duration_note") and q["duration_note"] not in ROUTINE_NOTES:
        bits.append(f"({q['duration_note']})")
    if q.get("tiers"):
        bits.append(f"[{_tier_text(q)}]")
    if "chance_pct" in q:
        bits.append(f"{q['chance_pct']:g}% chance")
    if r.get("except"):
        bits.append("except " + ", ".join(r["except"]))
    shown = q.get("duration_note", "") if "duration_s" not in q else ""
    if q.get("condition") and not set(re.findall(r"\w+", q["condition"].lower())) <= set(re.findall(r"\w+", shown.lower())):
        # The trigger or limit stays on the short line: a wall for Shoulder Charge's stun, Infernus-only for
        # Napalm's amp, sustained contact for Arctic Beam's maximum (unless the duration note already says it).
        bits.append("— " + q["condition"])
    return " ".join(bits)


def _upgrade_text(u):
    if u.get("text"):
        return u["text"]
    parts = []
    for c in u["changes"]:
        delta = c.get("delta")
        if isinstance(delta, (int, float)):
            amount = f"{delta:+g}{c.get('unit', '')}"
        else:
            amount = str(delta)
        scale = f" (scaling {c['scale']['type']} x{c['scale']['coefficient']:g})" if c.get("scale") else ""
        parts.append(f"{amount} {c['label']}{scale}")
    return ", ".join(parts)


def _upgrade_lines(eid, cite=True):
    for u in entities[eid].get("upgrades", []):
        changes = ", ".join(f"{c['field']} {c['delta']:+g}" if isinstance(c.get("delta"), (int, float))
                            else c["field"] for c in u["changes"])
        line = f"  T{u['tier']} upgrade: {_upgrade_text(u)}"
        if u.get("text") and changes:
            line += f" ({changes})"
        if cite:
            line += " " + _cite({"tag": "file", "src": u["src"]})
        yield line


def _confirmations(eid):
    """Wiki rule entries and wiki rows that name this ability or item as their object."""
    for r in rules:
        for entry in r.get("confirmed", []):
            if entry.get("o") == eid:
                tier = f" (from T{entry['at_tier']})" if entry.get("at_tier") else ""
                note = f" — {entry['note']}" if entry.get("note") else ""
                yield f"  confirmed (wiki): {_label(r['s'])} {r['p']} this{tier}{note} {_cite(entry)}"
        for entry in r.get("exceptions", []):
            if entry.get("o") == eid:
                note = f" — {entry['note']}" if entry.get("note") else ""
                yield f"  not removed (wiki): {_label(r['s'])}{note} {_cite(entry)}"
    for r in wiki_links:
        if r["o"] == eid:
            yield f"  {r['p'].replace('_', ' ')} (wiki): {_label(r['s'])} — {r['q'].get('note', '')} {_cite(r)}"


ROUTINE = {"stat:range", "stat:duration", "stat:cooldown", "stat:radius", "stat:max_charges",
           "stat:charge_cooldown"}


def _card(eid, *, routine=True):
    """Full card with citations. routine=False hides range/duration/cooldown scaling lines."""
    e = entities[eid]
    yield f"{_label(eid)} · {_stats(eid)} {_cite(e)}"
    if e.get("ranges"):
        yield f"  distances: {_range_text(e['ranges'])} " + _cite({"tag": "file", "src": " + ".join(r["src"] for r in e["ranges"])})
    for r in relations + rules:
        if r["s"] == eid and r["p"] != "has_ability":
            if not routine and r["p"] == "scales_with" and r["o"] in ROUTINE:
                continue
            yield f"  {_describe(r)} {_cite(r)}"
        elif r["p"] == "upgrades_into" and r["o"] == eid:
            yield f"  built from {_name(r['s'])} {_cite(r)}"
    yield from _upgrade_lines(eid)
    yield from _confirmations(eid)


# Header timers printed on a compact ability line, in order: (field, label, unit).
HEAD_TIMERS = (("AbilityCooldown", "cd", "s"), ("AbilityCharges", "charges", ""),
               ("AbilityCooldownBetweenCharge", "between charges", "s"),
               ("AbilityChannelTime", "channel", "s"), ("AbilityDuration", "lasts", "s"))


def _head_timing(e):
    """ "cd 42s, T1 22s; channel 7s": header timers with the tiers that change them. A header duration
    without the duration marker says so."""
    rows = {t["field"]: t for t in e.get("timing", []) if t["src"].endswith((".Headers", ".Upgrades"))}
    out = []
    for field, label, unit in HEAD_TIMERS:
        t = rows.get(field)
        if not t or (field == "AbilityCharges" and t["value"] <= 1 and not t.get("tiers")):
            continue
        text = f"{label} {t['value']:g}{unit}" if t["value"] else f"{label} none"
        text += "".join(f", T{x['tier']} " + ("no limit" if x["value"] == -1 else f"{x['value']:g}{unit}")
                        for x in t.get("tiers", []))
        if field == "AbilityDuration" and "duration" not in t["scales"]:
            text += f" ({NO_DURATION_SCALING})"
        out.append(text)
    return "; ".join(out)


def _compact_card(eid):
    e = entities[eid]
    if e["type"] == "hero":
        p = e["props"]
        yield f"{e['name']} · HP {p['max_health']:g}, stamina {p['stamina']:g}, move {p['move_speed_mps']:g}m/s"
        return
    p = e["props"]
    head = [k for k in ("cooldown_s", "channel_s") if p.get(k) is not None]
    # The plain-language line from the in-game description (abilities, items with an active).
    said = f" — {e['summary']['text']}" if e.get("summary") else ""
    if e["type"] == "item":
        bits = [f"{p['slot']} T{p['tier']} {p['cost']:,}", p["activation"].lower()]
        if p.get("cooldown_s"):
            bits.append(f"cd {p['cooldown_s']:g}s")
        yield f"{e['name']} · " + ", ".join(bits) + said
    else:
        slot = slots[eid]["q"]
        tag = "ult" if slot["is_ultimate"] else str(slot["slot"])
        stats = _head_timing(e) if "timing" in e else ", ".join(
            ("cd " if k == "cooldown_s" else "channel ") + f"{p[k]:g}s" for k in head)
        yield f"{tag} {e['name']}" + (f" ({stats})" if stats else "") + said
    if e.get("ranges"):
        yield "  distances (file): " + _range_text(e["ranges"])
    for r in relations + rules:
        if r["s"] == eid and (r["o"].startswith("effect:") if "o" in r else True) and r["tag"] != "wiki":
            yield "  " + _compact(r)


def _range_text(rows):
    """ "isolated = no other enemy hero within 20 m": the distance conditions build.py found for an entity."""
    def one(r):
        t = "".join(f", T{x['tier']} {x['m']:g} m" for x in r.get("tiers", []))
        return f"{r['label']} {r['m']:g} m{t}" + (f" {r['after']}" if r.get("after") else "")
    return "; ".join(one(r) for r in rows)


def _kit(hid):
    return [aid for aid, slot in slots.items() if slot["s"] == hid]


def hero_card(name, compact=False):
    """Hero kit card. compact=True: no citations or ids, one line per effect (target, magnitude,
    duration, tier); full: every relation with citations, scaling, upgrade tiers and wiki notes."""
    hid = _find(name, "hero")
    if compact:
        return "\n".join(line for eid in [hid, *_kit(hid)] for line in _compact_card(eid))
    return "\n".join(line for eid in [hid, *_kit(hid)] for line in _card(eid))


def item_card(name, compact=False):
    """Item card; compact=True as for hero_card."""
    iid = _find(name, "item")
    return "\n".join(_compact_card(iid) if compact else _card(iid))


def _fact_rows(eid):
    """The relations and rules a card shows for one entity, as dicts (the compact card's effect lines as data):
    verb, effect (lower-case name, None for a rule), effect_id, kind (the effect's kind), target, magnitude, unit,
    duration_s, tier, part, condition, scaling, tag, src, and `line`, the compact card's own line for it."""
    out = []
    for r in relations + rules:
        if r["s"] != eid or r["tag"] == "wiki" or ("o" in r and not r["o"].startswith("effect:")):
            continue
        q = r["q"]
        o = r.get("o")
        out.append({"verb": r["p"], "effect": _name(o).lower() if o else None, "effect_id": o,
                    "kind": entities[o]["props"].get("kind") if o else r["o_class"].get("kind"),
                    "covers": [] if o else list(r["o_class"].get("covers", [])),
                    "target": q.get("target"), "also_self": bool(q.get("also_self") or q.get("can_self_cast")),
                    "magnitude": q.get("magnitude"), "unit": q.get("unit", ""), "duration_s": q.get("duration_s"),
                    "tier": q.get("at_tier", 0), "part": q.get("part"), "scope": q.get("scope"),
                    "condition": q.get("condition") or "", "scaling": q.get("scaling", []), "tag": r["tag"],
                    "src": r["src"], "line": _compact(r)})
    return out


def hero_card_rows(name):
    """The hero card as data: {name, id, props (max_health, stamina, move_speed_mps), abilities: [{name, id, slot
    ('1'..'3' or 'ult'), timing (the card's cooldown / charges / channel text), props, summary, distances,
    effects (_fact_rows), upgrades [{tier, text}]}]} in slot order."""
    hid = _find(name, "hero")
    e = entities[hid]
    abilities = []
    for aid in sorted(_kit(hid), key=lambda a: (slots[a]["q"]["is_ultimate"], slots[a]["q"]["slot"])):
        a = entities[aid]
        s = slots[aid]["q"]
        abilities.append({"name": a["name"], "id": aid, "slot": "ult" if s["is_ultimate"] else str(s["slot"]),
                          "timing": _head_timing(a) if "timing" in a else "", "props": dict(a["props"]),
                          "summary": (a.get("summary") or {}).get("text"),
                          "distances": _range_text(a["ranges"]) if a.get("ranges") else "",
                          "effects": _fact_rows(aid),
                          "upgrades": [{"tier": u["tier"], "text": _upgrade_text(u)} for u in a.get("upgrades", [])]})
    return {"name": e["name"], "id": hid, "props": dict(e["props"]), "abilities": abilities}


def item_card_rows(name):
    """The item card as data: {name, id, props (slot, tier, cost, activation, cooldown_s, stats), summary,
    effects (_fact_rows)}."""
    iid = _find(name, "item")
    e = entities[iid]
    return {"name": e["name"], "id": iid, "props": dict(e["props"]),
            "summary": (e.get("summary") or {}).get("text"), "effects": _fact_rows(iid)}


def team_cards(names, compact=True):
    """Cards for several heroes, separated by blank lines."""
    if isinstance(names, str):
        names = [n.strip() for n in names.split(",")]
    return "\n\n".join(hero_card(n, compact=compact) for n in names)


def hero(name):
    hid = _find(name, "hero")
    return "\n".join(line for eid in [hid, *_kit(hid)] for line in _card(eid, routine=False))


def ability(name):
    return "\n".join(_card(_find(name, "ability")))


def item(name):
    return "\n".join(_card(_find(name, "item")))


def effect(name):
    eid = _find(name, "effect")
    sources = [r for r in applications if r["o"] == eid]
    return (f"{_name(eid)} · {_stats(eid)} · {len(sources)} recorded applications, "
            f"{sum(r['o'] == eid for r in defenses)} direct answers {_cite(entities[eid])}")


def what_applies(effect, target=None):
    eid = _find(effect, "effect")
    if target not in (None, "enemy", "ally", "self"):
        raise ValueError("Expected enemy, ally or self")
    rows = [r for r in applications if r["o"] == eid and
            (not target or r["q"]["target"] == target or target == "self" and
             (r["q"].get("can_self_cast") or r["q"].get("also_self")))]
    return "\n".join(f"{_label(r['s'])} {_describe(r)} {_cite(r)}" for r in rows) or _unknown(eid)


def _unknown(eid, source=None):
    return f"No matching evidence for {_name(eid)}. Interaction unknown. {_cite(entities[source or eid])}"


def _threat(r):
    """An opponent can answer a harmful application or a benefit to the caster's team."""
    eid = r["o"]
    kind = entities[eid]["props"]["kind"]
    if r["q"]["target"] == "enemy":
        return kind in ("debuff", "crowd_control") or eid in (
            "effect:bullet_damage", "effect:spirit_damage", "effect:melee_damage", "effect:interrupt",
            "effect:periodic_damage", "effect:execute")
    return (kind == "buff" or eid == "effect:healing") and r["q"].get("part") != "innate"


def _covers(rule, kind):
    return kind in rule["o_class"].get("covers", [rule["o_class"]["kind"]])


def _rule_status(rule, source, eid, facts, ultimate):
    """Return ("confirmed"|"exception", entry) from the rule's wiki lists, or (None, None)."""
    tiers = [f["q"].get("at_tier", 0) for f in facts] or [0]
    for entry in rule.get("exceptions", []):
        if source and entry.get("o") == source and entry.get("effect", eid) == eid:
            return "exception", entry
        if ultimate and entry.get("scope") == "ultimate debuffs":
            return "exception", entry
    for entry in rule.get("confirmed", []):
        if (source and entry.get("o") == source and entry.get("effect", eid) == eid
                and max(tiers) >= entry.get("at_tier", 0)):
            return "confirmed", entry
        if ultimate and entry.get("scope") == "ultimate debuffs":
            return "confirmed", entry
    return None, None


def _in_scope(r, eid):
    """A wiki row naming an ability or item covers every effect it applies unless it names one (`q.effect`)."""
    return r["q"].get("effect") in (None, eid)


def _through(r):
    """The wiki's "does not block" rows from the same holder on the same source as defense row r."""
    return [x for x in wiki_links if x["o"] == r["o"] and x["s"] == r["s"] and x["p"] == "does_not_block"]


def _locked_out(r, key, source_keys):
    """Why the holder of defense or rule r cannot activate it at the moment this effect lands, or "".
    Its own text (Dispel Magic, Unstoppable: "cannot activate while stunned or asleep"), or a source that locks
    items in the same cast (Cursed Relic, upgrade_glitch_desc) against an active item the holder uses itself."""
    q = r["q"]
    if key in q.get("cannot_activate_while", []):
        return q.get("condition") or "cannot activate while " + " or ".join(q["cannot_activate_while"])
    if "item_lock" in source_keys and r["s"].startswith("item:") and q.get("part") == "active" \
            and q.get("target") == "self" and not q.get("can_self_cast"):
        return "the same cast locks items, so it cannot be used then"
    return ""


BEFORE_IT_LANDS = "activate before it lands"


MELEE_NOTE = "bullet resist also reduces melee (wiki: Damage Resistance); bullet immunity does not cover melee"


DAMAGE_KEYS = ("bullet_damage", "spirit_damage", "melee_damage", "periodic_damage", "damage_over_time", "bleed")
BARRIER_NOTE = "a barrier absorbs damage of any type before health"
INVULNERABLE_NOTE = "no damage while it lasts; activate before the hit lands"


def _damage_types(key, facts):
    """Damage types of a damage event: bullet / spirit / melee from the effect, or for periodic damage, damage
    over time and bleed from the source's unit ("spirit DPS", "weapon damage per tick"). Card damage lines carry
    "spirit" in their unit (the card's tech_damage display type) [file]."""
    if key in ("bullet_damage", "spirit_damage", "melee_damage"):
        return [key[:-7]]
    units = " ".join(str(f["q"].get("unit", "")) for f in facts).lower()
    return [t for t, words in (("spirit", ("spirit",)), ("bullet", ("weapon", "bullet"))) if any(w in units for w in words)]


def _counters(key, facts):
    """(stat effect, note, side) triples that answer a damage or healing event through a stat: side "own" = the
    answer is on the holder or an ally (a resist, a barrier, invulnerability), "enemy" = applied to the enemy
    (anti-heal; their outgoing damage cut). Periodic damage and damage over time take their damage type from the
    source's unit ("spirit DPS"), so they need a source; melee takes bullet resist [wiki section 2], never a bullet
    immunity such as Metal Skin [wiki 12]. Resist counters come first; callers drop them for resist-ignoring
    damage (`ignores_resist`) and keep the barrier and invulnerability ones."""
    if key == "healing":
        return [("healing_reduction", "", "enemy")]
    if key not in DAMAGE_KEYS:
        return []
    out = []
    for t in _damage_types(key, facts):
        if t == "melee":
            out.append(("bullet_resist", MELEE_NOTE, "own"))
            continue
        tick = " per tick" if key not in ("bullet_damage", "spirit_damage") else ""
        out.append((t + "_resist", f"{t} resist{tick}" if tick else "", "own"))
    types = _damage_types(key, facts)
    if types:
        out += [("barrier", BARRIER_NOTE, "own"), ("invulnerability", INVULNERABLE_NOTE, "own")]
        out.append(("damage_reduction", "their outgoing damage cut, while it lasts on them", "enemy"))
        if "spirit" in types:
            out.append(("spirit_damage_reduction", "their outgoing spirit damage cut", "enemy"))
        if "bullet" in types or "melee" in types:
            out.append(("weapon_damage_reduction", "their weapon damage cut", "enemy"))
    return out


def _counter_applies(r, counter, side, types):
    """Is applies-row r a counter of this kind for these damage types? Own side: on self or an ally. Enemy side:
    on the enemy, and a damage cut whose condition limits it to one type (Silencer: "outgoing spirit only") only
    counts for that type."""
    if r["o"] != "effect:" + counter:
        return False
    on_enemy = r["q"]["target"] == "enemy"
    if on_enemy != (side == "enemy"):
        return False
    if counter == "damage_reduction" and side == "enemy":
        cond = (r["q"].get("condition") or "").lower()
        if "spirit only" in cond and "spirit" not in types:
            return False
    return True


def _answers_ex(eid, source=None):
    """Yield (mode, evidence, note, wiki entry or None). Broad rules stay one record each; see MODES.

    `note` is what the evidence's own description does not already say: a rule's wiki entry note, or for a
    wiki defense row the matching "gets through" rows, so one line carries both halves of a nuanced fact
    (Metal Skin blocks Fixation's bullet bonus; the stacks and the T1 spirit damage still land)."""
    kind = entities[eid]["props"]["kind"]
    key = eid.split(":")[1]
    ultimate = source in slots and slots[source]["q"]["is_ultimate"]
    facts = [r for r in applications if r["s"] == source and r["o"] == eid]
    if source and not any(_threat(r) for r in facts):
        return
    locked = any(r["q"].get("uncleanseable") for r in facts)
    bypass = any(r["q"].get("ignores_resist") for r in facts)
    # Removal is not established for an effect that keeps being reapplied (an aura or zone while in range) or
    # for permanent stacks; a wiki row naming the pair still counts. The fact says why (`removal_note`).
    sticky = any(r["q"].get("removal_note") for r in facts)
    source_keys = {r["o"][7:] for r in applications if source and r["s"] == source}
    for r in defenses:
        if r["o"] != eid or (locked and r["p"] == "removes"):
            continue
        if bypass and r["p"] == "reduces":
            continue
        why = _locked_out(r, key, source_keys)
        if why and r["p"] == "removes":
            continue
        if sticky and r["p"] == "removes":
            continue
        mode = {"wiki": "confirmed (wiki)", "inferred": "inferred"}.get(r["tag"], "confirmed")
        yield mode, r, BEFORE_IT_LANDS if why and r["p"] == "blocks" else "", None
    if source:
        for r in wiki_links:
            if r["o"] != source or not _in_scope(r, eid):
                continue
            if r["p"] in DEFENSES:
                through = "; ".join(x["q"].get("note", "") for x in _through(r))
                yield "confirmed (wiki)", r, f"gets through (wiki): {through}" if through else "", None
            elif r["p"] == "does_not_block":
                yield "gets through (wiki)", r, "", None
    # Linking a separate stat change to a threat is reasoning, not an additional file fact.
    # Only stat grants that are effects of their own (spirit resist from Spirit Resilience, Warden's Last Stand);
    # the small innate resist line most items carry is not repeated on every damage-over-time row.
    types = _damage_types(key, facts) if key in DAMAGE_KEYS else []
    for counter, note, side in _counters(key, facts):
        if bypass and counter.endswith("_resist"):
            continue
        for r in applications:
            if _counter_applies(r, counter, side, types):
                yield "inferred", r, note, None
    for r in rules:
        q = r["q"]
        # A displacement has already happened: nothing to remove, and no duration for debuff resist to shorten.
        if r["p"] in ("removes", "reduces") and key in INSTANT:
            continue
        status, entry = _rule_status(r, source, eid, facts, ultimate)
        if not _covers(r, kind):
            # A wiki row that names this very effect of this source still counts (Dispel Magic removes one
            # tick of Siphon Life's drain and Flame Dash's lingering burn, both recorded as damage events).
            if not (status == "confirmed" and entry.get("effect") == eid):
                continue
        elif key in r["except"]:
            continue
        if status == "exception":
            # A wiki exception naming this source is shown even where the rule's own text already
            # excludes it (Knockdown's stun vs Dispel); a scope-wide one only repeats the rule's text.
            if "scope" not in entry:
                yield "not removed (wiki)", r, entry.get("note", ""), entry
            continue
        if ultimate and "from ultimates" in r["except"] and status != "confirmed":
            continue
        why = _locked_out(r, key, source_keys)
        if r["p"] == "removes" and (locked or why):
            continue
        if r["p"] == "removes" and sticky and status != "confirmed":
            continue
        before = BEFORE_IT_LANDS if why and r["p"] == "blocks" else ""
        if status == "confirmed":
            note = entry.get("note", "") or entry.get("scope", "")
            yield "confirmed (wiki)", r, "; ".join(n for n in (note, before) if n), entry
        else:
            yield "by rule", r, before, None


def _answers(eid, source=None):
    """Yield (mode, evidence, note): _answers_ex without the wiki entry."""
    for mode, r, note, _ in _answers_ex(eid, source):
        yield mode, r, note


def _cost_list(sid):
    """Debuffs and crowd control a defense puts on its own holder (e.g. Cheat Death's -60% healing)."""
    out = []
    for r in applications:
        if r["s"] == sid and r["q"]["target"] == "self" and \
                entities[r["o"]]["props"]["kind"] in ("debuff", "crowd_control"):
            bits = [_name(r["o"]).lower(), _amount(r["q"])]
            if "duration_s" in r["q"]:
                bits.append(f"{r['q']['duration_s']:g}s")
            out.append(" ".join(b for b in bits if b))
    return out


def _costs(sid):
    out = _cost_list(sid)
    return f" (holder cost: {'; '.join(out)})" if out else ""


def _answer_line(mode, r, note=""):
    prefix = f"{mode} · " if mode else ""
    tail = f" — {note}" if note else ""
    cost = _costs(r["s"]) if r["p"] in DEFENSES or "o_class" in r else ""
    return f"{prefix}{_label(r['s'])} {_describe(r)}{tail}{cost} {_cite(r)}"


ROW_KEYS = ("effect", "effect_id", "source", "source_id", "answer", "answer_label", "answer_id", "answer_kind",
            "predicate", "how", "note", "tier", "part", "rule", "scope", "magnitude", "unit", "duration_s",
            "chance_pct", "condition", "via", "holder_cost", "tag", "src", "wiki_src", "text")


def _row(mode, r, note, entry, eid, source):
    """One answer as data. `how` is the mode (MODES); `note` the scope note (the wiki row's own note, a rule's
    wiki entry note, the paired "gets through" half); `tier` the upgrade tier the answer needs (abilities);
    `via` the counter effect an inferred `applies` link goes through (anti-heal against healing);
    `text` the same line what_answers prints."""
    q = r["q"]
    rule = "o_class" in r
    s = r["s"]
    notes = [q.get("note", "") if r["tag"] == "wiki" and not rule else "", note]
    return {"effect": _name(eid).lower(), "effect_id": eid,
            "source": _label(source) if source else None, "source_id": source,
            "answer": _name(s), "answer_label": _label(s), "answer_id": s, "answer_kind": entities[s]["type"],
            "predicate": r["p"], "how": mode, "note": "; ".join(n for n in notes if n),
            "tier": q.get("at_tier"), "part": q.get("part"), "rule": r["id"] if rule else None,
            "scope": q.get("scope") if rule else None, "magnitude": q.get("magnitude"), "unit": q.get("unit"),
            "duration_s": q.get("duration_s"), "chance_pct": q.get("chance_pct"), "condition": q.get("condition"),
            "via": r["o"] if not rule and r["p"] == "applies" else None,
            "holder_cost": _cost_list(s) if r["p"] in DEFENSES or rule else [],
            "tag": r["tag"], "src": r["src"], "wiki_src": entry["src"] if entry else None,
            "text": _answer_line(mode, r, note)}


def answers_for_effect_rows(effect, source=None):
    """Every answer to an effect (optionally as applied by one ability or item) as a list of dicts, keys
    ROW_KEYS: effect, answer (name, label, id, kind: item or ability), predicate (blocks, removes, reduces,
    does_not_block), how (see MODES), note, tier, part, rule id and scope for a general rule, magnitude, unit,
    holder_cost (list), tag, src, wiki_src, text. Abilities and items both; filter on answer_kind."""
    eid = _find(effect, "effect")
    sid = _find(source, "ability", "item") if source else None
    if sid and not any(r["s"] == sid and r["o"] == eid for r in applications):
        raise ValueError(f"No recorded application of {_name(eid)} by {_label(sid)}. Interaction unknown.")
    return [_row(*a, eid, sid) for a in _answers_ex(eid, sid)]


def what_answers(effect, source=None):
    """Optionally scope answers to an ability/item that applies the named effect."""
    eid = _find(effect, "effect")
    sid = _find(source, "ability", "item") if source else None
    rows = answers_for_effect_rows(eid, sid)
    lines = [f"{_label(sid)} {_describe(r)} {_cite(r)}" for r in applications
             if r["s"] == sid and r["o"] == eid] if sid else []
    return "\n".join(lines + ([row["text"] for row in rows] or [_unknown(eid, sid)]))


def answers_for_effect(effect, source=None):
    """Every answer to an effect (optionally as applied by one ability or item), each labelled
    confirmed / confirmed (wiki) / by rule / inferred, plus wiki 'gets through' notes."""
    return what_answers(effect, source)


def _hero_facts(hid, damage_lines=False):
    """(ability, applies relation) for each effect of the kit that works against enemies: applied to an enemy,
    a damage bonus on the caster's side against them (AGAINST_ENEMY), or healing on the caster's side, which
    enemy anti-heal answers (Abrams' Siphon Life). The card damage lines (`q.damage_line`, one per damage field,
    2026-12-13) are left out unless asked: answers_for_hero shows them in one damage section per damage type."""
    for aid in _kit(hid):
        for fact in applications:
            if fact["q"].get("damage_line") and not damage_lines:
                continue
            if fact["s"] == aid and _threat(fact) and (
                    fact["q"]["target"] == "enemy" or fact["o"] in AGAINST_ENEMY or fact["o"] == "effect:healing"):
                yield aid, fact


def _hero_answers(aid, fact, listed, merge_pairs=True):
    """Item answers to one hero fact as answers_for_hero shows them: ([(mode, r, note, entry)] shown,
    [debuff-resist rule records]). `listed` = the effect ids listed for this ability."""
    shown, resist, seen = [], [], set()
    for mode, r, note, entry in _answers_ex(fact["o"], aid):
        if not r["s"].startswith("item:"):
            continue
        if r["p"] == "reduces" and "o_class" in r:
            resist.append((mode, r, note, entry))
            continue
        # An innate resist stat against a damage hit is generic (every bullet-resist item), not an answer to
        # this ability; an innate reducer of a status (Juggernaut's slow resist, Leech's) is.
        if r["p"] == "reduces" and r["q"].get("part") == "innate" and fact["o"].endswith("_damage"):
            continue
        # Counter-stat links (resist against damage) are listed only for healing; an inferred
        # defense against this very effect (Unstoppable vs slow) stays.
        if mode == "inferred" and fact["o"] != "effect:healing" and r.get("o") != fact["o"]:
            continue
        # The "gets through" half already rides on its paired defense line for this ability.
        if merge_pairs and mode == "gets through (wiki)" and any(
                x["s"] == r["s"] and x["o"] == r["o"] and x["p"] in DEFENSES
                and x["q"].get("effect", fact["o"]) in listed for x in wiki_links):
            continue
        key = r["s"], r["p"], r["q"].get("part")
        if key in seen:  # the strongest mode for an item part comes first; skip the weaker repeat
            continue
        seen.add(key)
        shown.append((mode, r, note, entry))
    return shown, resist


def answers_for_hero_rows(name):
    """Per effect of the hero's kit that works against enemies (see _hero_facts), the shop items that block,
    remove or reduce it, as dicts: the ROW_KEYS of answers_for_effect_rows plus the fact they answer (hero,
    ability, ability_id, ability_label, fact (the compact card line), fact_effect, fact_effect_id, fact_target,
    fact_tier, fact_src, fact_n = position of the fact) and group ("debuff_resist" for duration-only debuff
    resist rules, else None). A fact with no item answer gets one row with how = "no shop answer" and the
    answer keys None."""
    hid = _find(name, "hero")
    out = []
    facts = list(_hero_facts(hid))
    listed = {}
    for aid, fact in facts:
        listed.setdefault(aid, set()).add(fact["o"])
    for n, (aid, fact) in enumerate(facts):
        ctx = {"hero": _name(hid), "ability": _name(aid), "ability_id": aid, "ability_label": _label(aid),
               "fact": _compact(fact), "fact_effect": _name(fact["o"]).lower(), "fact_effect_id": fact["o"],
               "fact_target": fact["q"]["target"], "fact_tier": fact["q"].get("at_tier", 0),
               "fact_src": fact["src"], "fact_n": n}
        shown, resist = _hero_answers(aid, fact, listed[aid])
        out += [{**ctx, **_row(*rec, fact["o"], aid), "group": None} for rec in shown]
        out += [{**ctx, **_row(*rec, fact["o"], aid), "group": "debuff_resist"} for rec in resist]
        if not shown and not resist:
            empty = dict.fromkeys(ROW_KEYS)
            empty.update(effect=ctx["fact_effect"], effect_id=fact["o"], source=_label(aid), source_id=aid,
                         how=NO_SHOP, holder_cost=[], text=NO_SHOP)
            out.append({**ctx, **empty, "group": None})
    return out


SHORT_MODE = {"confirmed": "confirmed", "confirmed (wiki)": "wiki", "by rule": "by rule", "inferred": "inferred"}


def _short_answers(group):
    """One line of answers for one fact: 'removes: Dispel Magic (wiki, active), Divine Barrier (by rule, active);
    blocks: ...; debuff resist shortens it (8 items)'."""
    by_pred = {}
    resist = 0
    for row in group:
        if row["how"] == NO_SHOP:
            return NO_SHOP
        if row["group"] == "debuff_resist":
            resist += 1
            continue
        mode = SHORT_MODE.get(row["how"], row["how"])
        bits = [mode] + ([row["part"]] if row["part"] else [])
        if row["chance_pct"] is not None:
            bits.append(f"{row['chance_pct']:g}% chance")
        by_pred.setdefault(row["predicate"].replace("_", " "), []).append(f"{row['answer']} ({', '.join(bits)})")
    out = [f"{p}: " + ", ".join(dict.fromkeys(xs)) for p, xs in by_pred.items()]
    if resist:
        out.append(f"debuff resist shortens it ({resist} items)")
    return "; ".join(out)


def answers_for_hero(name, compact=False, build=None, items=()):
    """Text over answers_for_hero_rows: a head line per effect (`Hero n / Ability · compact effect`), then
    one line per item answer with its mode, the debuff-resist items on one line, or "no shop answer". An answer
    block identical to an earlier one says so instead of repeating. Then the damage section (damage_section):
    what damage the kit deals, by type, and the ranked shop answers to each type.

    compact=True: one line per effect (its answers by verb, with how each is known; conditions are in the long
    form). build = {"tiers": [t1..t4], "spirit": SP, "said": how they were found}: damage hits and proc
    thresholds at that build instead of T0 / 0 Spirit Power. items = the enemy's item names: their damage and
    effects on you, with answers, are added."""
    rows = answers_for_hero_rows(name)
    hid = _find(name, "hero")
    if compact:
        out = [f"{_name(hid)}: answers per effect of the kit that works against you (shop items; one line each: "
               f"verb, item (how it is known). Conditions and holder costs: 'detail')"]
        groups = {}
        for row in rows:
            groups.setdefault(row["fact_n"], []).append(row)
        seen = {}
        for n in sorted(groups):
            g = groups[n]
            head = f"{g[0]['ability_label'].split(' / ', 1)[-1]} · {g[0]['fact']}"
            line = _short_answers(g)
            if line in seen and len(line) > 40:
                line = f"same as {seen[line]}"
            else:
                seen.setdefault(line, head.split(" · ")[0] + " " + g[0]["fact_effect"])
            out.append(f"{head} → {line}")
        out += channel_lines(hid, (build or {}).get("tiers"))
        out += item_threat_lines(items)
        out += damage_section_short(hid, build=build)
        return "\n".join(out)
    out = [f"{_name(hid)}: answers per effect that works against enemies (items only)"]
    groups, seen = {}, {}
    for row in rows:
        groups.setdefault(row["fact_n"], []).append(row)
    for n in sorted(groups):
        group = groups[n]
        head = f"{group[0]['ability_label']} · {group[0]['fact']}"
        out.append(head)
        lines = tuple(hero_answer_lines(group))
        if len(lines) > 1 and lines in seen:
            out.append(f"  same answers as: {seen[lines]}")
        else:
            seen.setdefault(lines, head.split(" · ", 1)[0] + " " + group[0]["fact_effect"])
            out += ["  " + line for line in lines]
    out += channel_lines(hid, (build or {}).get("tiers"))
    out += item_threat_lines(items, detail=True)
    out += damage_section(hid, build=build)
    return "\n".join(out)


def channel_lines(hid, tiers=None):
    """One line per channelled ability of the kit (channel of 2 s or more, or of unknown length): its channel
    time at the build's tier [file], whether its damage needs line of sight [text], and the shop items that
    interrupt it [text] or might [inferred]. What ends a channel is mostly not in the files: said, not guessed."""
    out = []
    interrupt = sorted({_name(r["s"]) for r in applications if r["o"] == "effect:interrupt" and r["s"].startswith("item:")
                        and r["q"].get("target") == "enemy"})
    stuns = sorted({_name(r["s"]) for r in applications if r["o"] == "effect:stun" and r["s"].startswith("item:")
                    and r["q"].get("target") == "enemy"})
    no_int = sorted({_name(r["s"]) for r in applications if r["o"] == "effect:silence" and r["s"].startswith("item:")
                     and "not interrupt" in str(r["q"].get("condition") or "")})
    for aid in sorted(_kit(hid), key=lambda a: slots[a]["q"]["slot"]):
        e = entities[aid]
        bits = (e.get("behaviour") or {}).get("bits") or []
        if "Channelled" not in bits:
            continue
        slot = slots[aid]["q"]["slot"]
        t = (list(tiers) + [0, 0, 0, 0])[slot - 1] if tiers else 0
        ch = e["props"].get("channel_s", (e.get("behaviour") or {}).get("channel_s"))
        if ch is not None:
            for up in e.get("upgrades") or []:
                if up["tier"] <= t:
                    ch += sum(c.get("delta") or 0 for c in up["changes"] if c.get("field") == "AbilityChannelTime")
        if ch is not None and ch < 2:
            continue
        where = "ult" if slot == 4 else f"ability {slot}"
        held = ch is not None and ch >= 9999
        bits_t = ("held until released" if held else f"{ch:g} s" + (f" at T{t}" if t else "")) if ch is not None \
            else "length not in the files"
        summ = (e.get("summary") or {}).get("text") or ""
        los = " Its damage needs line of sight [text]." if re.search(r"line[- ]of[- ]sight", summ, re.I) else ""
        unstop = [up["tier"] for up in e.get("upgrades") or [] if "unstoppable" in (up.get("text") or "").lower()]
        extra = []
        if "NotSilencable" in bits:
            extra.append("silence does not stop it [file]")
        if "RefundFullCooldownOnChannelInterrupt" in bits:
            extra.append("an interrupt refunds its full cooldown [file]")
        if "RefundHalfCooldownOnChannelInterrupt" in bits:
            extra.append("an interrupt refunds half its cooldown [file]")
        if unstop:
            extra.append(f"T{unstop[0]} makes the caster Unstoppable [text]: interrupts stop working from then")
        out.append(f"CHANNEL {e['name']} ({where}): channelled, {bits_t} [file].{los} Interrupts it: "
                   f"{', '.join(interrupt) or 'none named'} [text]; stun items {', '.join(stuns)} likely do "
                   f"[inferred: what ends a channel is not in the files]"
                   + (f"; {', '.join(no_int)} does not [text]" if no_int else "")
                   + (". " + "; ".join(extra) if extra else "") + ".")
    return out


def item_threat_lines(items, detail=False):
    """The effects the enemy's items put on you, each with its answers (one line each), and their damage by type."""
    if not items:
        return []
    out = ["Effects of the enemy's items on you (game files; damage from items is also in the record by source):"]
    for name in items:
        iid = _find(name, "item")
        # what lands on you: enemy-target rows, and the holder's damage amps (its own move speed is not on you)
        facts = [r for r in applications if r["s"] == iid and _threat(r)
                 and (r["q"]["target"] == "enemy" or r["o"] == "effect:outgoing_damage_amp")]
        if not facts:
            continue
        for fact in facts:
            shown = [(m, r, note) for m, r, note in _answers(fact["o"], iid) if entities[r["s"]]["type"] == "item"]
            if fact["o"][7:] in DAMAGE_KEYS:
                types = _damage_types(fact["o"][7:], [fact])
                ans = (f"{'/'.join(types)} damage: the answers to that type below" if types else
                       "damage type not stated: the game text says only 'damage over time' (it scales with Spirit "
                       "Power, which does not make it spirit damage), so which resist reduces it is unknown; "
                       "barriers absorb any type")
            elif not shown:
                ans = NO_SHOP
            elif detail:
                ans = "; ".join(f"{m} · {_name(r['s'])} {r['p'].replace('_', ' ')}" + (f" — {note}" if note else "")
                                for m, r, note in shown[:8])
            else:
                ans = "; ".join(dict.fromkeys(f"{_name(r['s'])} {r['p'].replace('_', ' ')} ({SHORT_MODE.get(m, m)})"
                                              for m, r, note in shown[:6]))
            out.append(f"  {_name(iid)} · {_compact(fact)} → {ans}")
    return out if len(out) > 1 else []


DAMAGE_TOP = 6          # resist items shown per damage type; the rest are named on one "left out" line


def _short_cond(text, n=48):
    """First clause of a condition, cut at a word boundary."""
    text = (text or "").split(";")[0].strip()
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0].rstrip(",") + " …"


def _item_tag(iid):
    p = entities[iid]["props"]
    act = (p.get("activation") or "").lower()
    return f"T{p['tier']}" + (", active" if act and act != "passive" else "")


def damage_answer_rows(kind):
    """Shop answers to one damage type ("bullet", "spirit" or "melee"), grouped and ranked by size:
    {"immune": [...], "resist": [...], "proc": [...], "barrier": [...], "enemy": [...]}, each entry a dict with
    item, item_id, magnitude, unit, condition, how (confirmed = the game files or text name this damage type;
    inferred = through a stat: a resist buff, a barrier, invulnerability, a cut to the enemy's damage), src.
    Resist entries carry `innate` (the item's own resist line) and `conditional` [(magnitude, condition)] and are
    sorted by innate + largest conditional, largest first."""
    eff = f"effect:{kind}_damage"
    out = {k: [] for k in ("immune", "resist", "proc", "barrier", "enemy")}
    resist = {}
    stat_eff = "effect:bullet_resist" if kind == "melee" else f"effect:{kind}_resist"
    for r in defenses:
        if not r["s"].startswith("item:"):
            continue
        q = r["q"]
        if r["o"] == eff or (kind == "melee" and r["o"] == "effect:bullet_damage" and q.get("part") == "innate"):
            if r["p"] == "blocks":
                if kind == "melee":
                    continue  # bullet-worded immunity does not cover melee [wiki 12]
                out["immune"].append(dict(item=_name(r["s"]), item_id=r["s"], magnitude=q.get("chance_pct"),
                                          unit="% chance" if q.get("chance_pct") else "", how="confirmed",
                                          condition=q.get("condition", "") or ("activate before the hit lands"
                                                                               if q.get("part") == "active" else ""),
                                          src=r["src"]))
            elif r["p"] == "reduces" and q.get("part") == "innate":
                e = resist.setdefault(r["s"], {"innate": 0.0, "conditional": [], "src": r["src"]})
                e["innate"] += q.get("magnitude") or 0
            elif r["p"] == "reduces":
                out["proc"].append(dict(item=_name(r["s"]), item_id=r["s"], magnitude=q.get("magnitude"),
                                        unit=q.get("unit", "%"), how="confirmed", condition=q.get("condition", ""),
                                        threshold=q.get("threshold"), src=r["src"]))
    for r in applications:
        if not r["s"].startswith("item:"):
            continue
        q, tgt = r["q"], r["q"]["target"]
        if r["o"] == stat_eff and tgt != "enemy":
            e = resist.setdefault(r["s"], {"innate": 0.0, "conditional": [], "src": r["src"]})
            who = "ally or self" if tgt == "ally" else ""
            cond = "; ".join(x for x in (q.get("condition", ""), who, f"{q['duration_s']:g}s" if q.get("duration_s") else "") if x)
            e["conditional"].append((q.get("magnitude") or 0, cond or q.get("part", "")))
        elif r["o"] == "effect:barrier" and tgt != "enemy":
            out["barrier"].append(dict(item=_name(r["s"]), item_id=r["s"], magnitude=q.get("magnitude"), unit="HP",
                                       how="inferred", condition=q.get("condition", "") + (" (ally or self)" if tgt == "ally" else ""),
                                       duration_s=q.get("duration_s"), src=r["src"]))
        elif r["o"] == "effect:invulnerability" and tgt != "enemy" and kind != "melee" or (
                r["o"] == "effect:invulnerability" and tgt != "enemy" and kind == "melee"):
            out["immune"].append(dict(item=_name(r["s"]), item_id=r["s"], magnitude=None, unit="", how="inferred",
                                      condition=f"invulnerable {q['duration_s']:g}s; activate before the hit lands"
                                      if q.get("duration_s") else INVULNERABLE_NOTE, src=r["src"]))
        elif r["o"] == "effect:damage_reduction" and tgt == "self" and q.get("magnitude") \
                and "Outgoing" not in q.get("field", ""):
            # Cheat Death: incoming damage cut on the holder. Outgoing penalties (Cursed Relic, Golden Goose Egg)
            # carry an Outgoing* field and are not answers.
            out["proc"].append(dict(item=_name(r["s"]), item_id=r["s"], magnitude=q["magnitude"],
                                    unit=q.get("unit", "%"), how="confirmed", condition=(q.get("condition", "")
                                    + (f", {q['duration_s']:g}s" if q.get("duration_s") else "")),
                                    threshold=None, src=r["src"]))
        elif tgt == "enemy" and (r["o"] == "effect:damage_reduction" or
                                 (r["o"] == "effect:spirit_damage_reduction" and kind == "spirit") or
                                 (r["o"] == "effect:weapon_damage_reduction" and kind != "spirit")):
            if r["o"] == "effect:damage_reduction" and "spirit only" in (q.get("condition") or "").lower() \
                    and kind != "spirit":
                continue
            out["enemy"].append(dict(item=_name(r["s"]), item_id=r["s"], magnitude=q.get("magnitude"),
                                     unit=q.get("unit", "%"), how="inferred", condition=q.get("condition", ""),
                                     duration_s=q.get("duration_s"), src=r["src"]))
    for iid, e in resist.items():
        out["resist"].append(dict(item=_name(iid), item_id=iid, innate=e["innate"],
                                  conditional=sorted(e["conditional"], key=lambda x: -x[0]), unit="%",
                                  how="confirmed" if e["innate"] else "inferred", src=e["src"]))
    out["resist"].sort(key=lambda x: (-(x["innate"] + max([c[0] for c in x["conditional"]] or [0])), x["item"]))
    out["barrier"].sort(key=lambda x: (-(x["magnitude"] or 0), x["item"]))
    return out


def barrier_line(rows):
    return "barrier (absorbs damage of any type before health): " + ", ".join(
        f"{x['item']} {x['magnitude']:g} HP" + (f" {_short_cond(x['condition'], 40)}" if x["condition"] else "")
        + f" ({_item_tag(x['item_id'])})" for x in rows)


def damage_answer_lines(kind, hits=(), top=DAMAGE_TOP, barriers=True):
    """The damage_answer_rows of one type as short lines, resist capped at `top` with the rest named on one line.
    `hits`: (label, base, coefficient) of the source's hits, for a proc threshold ("Spellbreaker: over 175")."""
    rows = damage_answer_rows(kind)
    out = []
    if rows["immune"]:
        out.append("immune · " + "; ".join(f"{x['item']} ({_item_tag(x['item_id'])})"
                                           + (f" {x['magnitude']:g}{x['unit']}" if x["magnitude"] else "")
                                           + (f" — {_short_cond(x['condition'], 60)}" if x["condition"] else "")
                                           for x in rows["immune"]))
    res = rows["resist"]
    if res:
        def one(x):
            bits = [f"{x['innate']:g}%"] if x["innate"] else []
            bits += [f"+{m:g}% {_short_cond(c, 30)}" for m, c in x["conditional"]]
            return f"{x['item']} {' '.join(bits)} ({_item_tag(x['item_id'])})"
        shown, rest = res[:top], res[top:]
        line = (f"resist (a share off every {kind} hit, multiplies with your other resist [wiki]): "
                + ", ".join(one(x) for x in shown))
        out.append(line)
        if rest:
            sizes = [x["innate"] + max([c[0] for c in x["conditional"]] or [0]) for x in rest]
            out.append(f"  left out: {len(rest)} smaller ({min(sizes):g}-{max(sizes):g}%): "
                       + ", ".join(x["item"] for x in rest))
    for x in rows["proc"]:
        extra = ""
        if x.get("threshold") and hits:
            parts = []
            built = any(len(h) > 3 for h in hits)
            for h in hits:
                label, base, k = h[:3]
                tier = f" at T{h[3]}" if len(h) > 3 else ""
                if base >= x["threshold"]:
                    parts.append(f"{label} {base:.0f}{tier} clears it")
                elif k:
                    parts.append(f"{label} needs {((x['threshold'] - base) / k):.0f}+ Spirit Power")
                else:
                    parts.append(f"{label} {base:.0f}{tier} does not")
            extra = (f" — over {x['threshold']:g} (largest listed hit, this build): " if built else
                     f" — over {x['threshold']:g} (the listed hit alone, at T0 card value; give the build for its "
                     f"tiers and Spirit Power): ") + "; ".join(parts)
        out.append(f"{x['how']} · {x['item']} ({_item_tag(x['item_id'])}) {x['magnitude']:g}{x['unit']} off "
                   f"{_short_cond(x['condition'], 60)}{extra}")
    if rows["barrier"] and barriers:
        out.append(barrier_line(rows["barrier"]))
    if rows["enemy"]:
        out.append("on the enemy (cuts their outgoing damage while applied): " + ", ".join(
            f"{x['item']} {x['magnitude']:g}{x['unit']}" + (f" {_short_cond(x['condition'], 30)}" if x["condition"] else "")
            for x in rows["enemy"]))
    return out


def _kit_damage(hid):
    """{type: [(ability label, compact text, (label, base, coefficient))]} for every damage application of the
    kit on enemies (card damage lines and reviewed damage rows)."""
    out = {}
    for aid in _kit(hid):
        for r in applications:
            if r["s"] != aid or r["q"]["target"] != "enemy" or r["o"][7:] not in DAMAGE_KEYS:
                continue
            types = _damage_types(r["o"][7:], [r])
            q = r["q"]
            k = next((x["coefficient"] for x in q.get("scaling", []) if x.get("stat") == "spirit"
                      and x.get("of", "magnitude") == "magnitude"), 0)
            unit = str(q.get("unit", ""))
            hit = None
            if "magnitude" in q and "per" not in unit and "DPS" not in unit and "%" not in unit:
                hit = (_name(aid), q["magnitude"], k)
            text = _compact(r).replace("→ enemy ", "").replace(_name(r["o"]).lower() + " ", "", 1)
            for t in types or ["unknown type"]:
                out.setdefault(t, []).append((_name(aid), text, hit))
    return out


def _build_hits(hid, build):
    """{ability name: [(label, value)]}: each damage line's hit at the build's tier and Spirit Power, through
    ability_numbers (the same routine the tool prints)."""
    out = {}
    tiers = list(build.get("tiers") or [0, 0, 0, 0])
    for aid in _kit(hid):
        t = tiers[slots[aid]["q"]["slot"] - 1] if slots[aid]["q"]["slot"] <= len(tiers) else 0
        try:
            res = ability_numbers(f"{_name(hid)}/{_name(aid)}", spirit=build.get("spirit") or 0.0, tier=t)
        except (KeyError, ValueError):
            continue
        for row in res["effects"]:
            m = row.get("magnitude") or {}
            unit = str(m.get("unit", ""))
            if row.get("damage_line") and m.get("value") is not None and "per" not in unit and "DPS" not in unit \
                    and "%" not in unit:
                out.setdefault(_name(aid), []).append((row.get("condition") or "hit", m["value"], t))
    return out


def _shred_items(kind):
    """Item ids that put resist shred of this damage kind on enemies (for marking them in answer lists)."""
    eff = f"effect:{'bullet' if kind == 'melee' else kind}_resist_shred"
    return {r["s"] for r in applications if r["o"] == eff and r["s"].startswith("item:")}


def damage_type_text(kind):
    """Every shop answer to one damage type, ranked by size, short lines ('what_answers' with effect 'spirit
    damage'): immunity, resist (innate and conditional), damage-cut procs, cuts on the enemy, barriers. Hero
    abilities' own resist is left out (not a shop answer)."""
    rows = damage_answer_rows(kind)
    shred = _shred_items(kind)
    out = [f"Shop answers to {kind} damage, ranked by size (game files for each number; 'inferred' = linked through "
           f"a stat). Resists multiply with your other resist [wiki]."]
    if kind == "melee":
        out.append("  " + MELEE_NOTE)
    if rows["immune"]:
        out.append("  immune: " + "; ".join(f"{x['item']} ({_item_tag(x['item_id'])})"
                                            + (f" {x['magnitude']:g}{x['unit']}" if x["magnitude"] else "")
                                            + (f" — {_short_cond(x['condition'], 60)}" if x["condition"] else "")
                                            for x in rows["immune"]))
    if rows["resist"]:
        out.append("  resist (innate % / + conditional %):")
        for x in rows["resist"]:
            bits = [f"{x['innate']:g}%"] if x["innate"] else []
            bits += [f"+{m:g}% {_short_cond(c, 40)}" for m, c in x["conditional"]]
            note = (f" — also shreds enemies' {'bullet' if kind == 'melee' else kind} resist: on an enemy's build it is "
                    f"a threat to you; the resist is the holder's" if x["item_id"] in shred else "")
            out.append(f"    {x['item']} {' '.join(bits)} ({_item_tag(x['item_id'])}){note}")
    for x in rows["proc"]:
        th = (f", threshold {x['threshold']:g} per hit" if x.get("threshold") and "threshold" not in x["condition"]
              else "")
        out.append(f"  {x['how']} · {x['item']} ({_item_tag(x['item_id'])}) {x['magnitude']:g}{x['unit']} off "
                   f"{_short_cond(x['condition'], 60)}{th}")
    if rows["enemy"]:
        out.append("  on the enemy (cuts their outgoing damage while applied): " + ", ".join(
            f"{x['item']} {x['magnitude']:g}{x['unit']}" + (f" {_short_cond(x['condition'], 30)}" if x["condition"] else "")
            for x in rows["enemy"]))
    if rows["barrier"]:
        out.append("  " + barrier_line(rows["barrier"]))
    if kind == "spirit":
        out.append("  not an answer: Metal Skin and Plated Armor stop bullets only [wiki 12]")
    out.append("  (each item's conditions and citations: lookup the item; the per-row source list: 'detail')")
    return "\n".join(out)


def damage_section_short(hid, build=None):
    """The compact damage part of a hero's answers: per damage type the kit's abilities deal, the hits and only
    what is specific to this hero (threshold procs against its hits, at the build), plus the top answers by name;
    the full ranked lists sit behind what_answers 'spirit damage' / 'bullet damage' / 'melee damage'."""
    kit = _kit_damage(hid)
    out = [f"Damage the kit's abilities deal (game files; base kit, no items: what this enemy actually dealt is in the "
           f"match record):"]
    bh = _build_hits(hid, build) if build else None
    if build:
        out.append(f"  build used for the hits and thresholds: tiers {','.join(str(t) for t in build.get('tiers') or [0] * 4)}, "
                   f"Spirit Power {build.get('spirit') or 0:g} ({build.get('said') or 'given'})")
    for kind in ("spirit", "bullet", "melee"):
        srcs = kit.get(kind, [])
        if not srcs:
            continue
        out.append(f"  {kind}: " + "; ".join(f"{a} {t}" for a, t, _ in srcs))
        hits = [h for _, _, h in srcs if h]
        if bh is not None:
            hits = [(a, max(v for _, v, _ in bh[a]), 0, bh[a][0][2]) for a in dict.fromkeys(h[0] for h in hits) if a in bh]
        rows = damage_answer_rows(kind)
        for line in damage_answer_lines(kind, hits, top=0, barriers=False):
            if line.startswith(("confirmed · ", "inferred · ")) and " over " in line:
                out.append("    " + line)
                if not build or "tiers not given" in (build.get("said") or ""):
                    # tiers unknown: T0 was assumed; the same check at max tiers shows the range
                    b3 = _build_hits(hid, {"tiers": [3, 3, 3, 3], "spirit": (build or {}).get("spirit") or 0.0})
                    h3 = [(a, max(v for _, v, _ in b3[a]), 0, 3) for a in dict.fromkeys(h[0] for h in
                                                                                      [x for _, _, x in srcs if x]) if a in b3]
                    for l3 in damage_answer_lines(kind, h3, top=0, barriers=False):
                        if l3.split(" — ")[0] == line.split(" — ")[0] and " over " in l3:
                            out.append("      tiers not given, so T0 was assumed above; at max tiers (T3), same Spirit "
                                       "Power: " + l3.split("this build): ", 1)[-1])
        top = []
        if rows["immune"] and kind != "melee":
            top.append("immune " + ", ".join(x["item"] for x in rows["immune"][:3]))
        if rows["resist"]:
            top.append("resist " + ", ".join(
                f"{x['item']} {x['innate'] + max([c[0] for c in x['conditional']] or [0]):g}%" for x in rows["resist"][:3]))
        out.append(f"    top answers: {'; '.join(top)} (ranked list with conditions: what_answers effect '{kind} damage')")
    out.append("  gun: bullet damage (every hero shoots" + ("" if kit.get("bullet") else "; no ability deals bullet damage")
               + "); answers: what_answers effect 'bullet damage'. Barriers absorb every type (in each type's list).")
    return out


def damage_section(hid, top=DAMAGE_TOP, build=None):
    """Lines: per damage type the kit deals (card damage lines, base kit with no items), its sources and the
    ranked shop answers (damage_answer_lines); the gun is always listed as bullet damage. With a build
    ({"tiers", "spirit", "said"}), the hits and proc thresholds are at that build."""
    kit = _kit_damage(hid)
    out = [f"Damage the kit deals (game files; base kit, no items: what this enemy actually deals in a match is in "
           f"the match record), and the shop answers to each damage type, ranked by size:"]
    bh = _build_hits(hid, build) if build else None
    if build:
        out.append(f"  build used for the hits and thresholds: tiers {','.join(str(t) for t in build.get('tiers') or [0] * 4)}, "
                   f"Spirit Power {build.get('spirit') or 0:g} ({build.get('said') or 'given'})")
    for kind in ("spirit", "bullet", "melee"):
        srcs = kit.get(kind, [])
        if kind == "bullet":
            head = "bullet: the gun (every hero shoots)" + ("; " + "; ".join(f"{a} {t}" for a, t, _ in srcs) if srcs else "")
        elif not srcs:
            continue
        else:
            head = f"{kind}: " + "; ".join(f"{a} {t}" for a, t, _ in srcs)
        out.append("  " + head)
        hits = [h for _, _, h in srcs if h]
        if bh is not None:
            hits = [(a, max(v for _, v, _ in bh[a]), 0, bh[a][0][2]) for a in dict.fromkeys(h[0] for h in hits) if a in bh]
        out += ["    " + line for line in damage_answer_lines(kind, hits, top=top, barriers=False)]
        if kind == "spirit":
            out.append("    not an answer: Metal Skin and Plated Armor stop bullets only [wiki 12]")
    out.append("  any type: " + barrier_line(damage_answer_rows("spirit")["barrier"][:top + 3]))
    out.append("  (every answer above: game files for the item's number; 'inferred' = linked through a stat. Full "
               "lists: what_answers with effect 'spirit damage' / 'bullet damage'.)")
    return out


def _gate(condition, short=False):
    """The first clause of an answer's condition, kept on the short answer line (when it works at all).
    short=True cuts at the first comma (for the one-line debuff-resist list)."""
    text = (condition or "").split(";")[0].split(" — ")[0].strip()
    if short:
        text = text.split(",")[0].strip()
    return "" if text in ("", "innate debuff resistance", "duration only", "also reduces existing debuffs") else text


def hero_answer_lines(group):
    """The answer lines answers_for_hero prints for the rows of one fact (same fact_n), without indent:
    `mode · Item predicate (part) chance — note — condition (holder cost: ...)`, one debuff-resist line with
    each source's gate (Blood Tribute 35% while toggled), or "no shop answer"."""
    out = []
    for row in group:
        if row["how"] == NO_SHOP:
            out.append(NO_SHOP)
        elif row["group"] is None:
            cost = f" (holder cost: {'; '.join(row['holder_cost'])})" if row["holder_cost"] else ""
            gate = _gate(row["condition"]) if row["rule"] is None else ""
            if gate and (gate in (row["note"] or "") or BEFORE_IT_LANDS in (row["note"] or "")):
                gate = ""
            out.append(f"{row['how']} · {row['answer']} {row['predicate']}"
                       + (f" ({row['part']})" if row["part"] else "")
                       + (f" {row['chance_pct']:g}% chance" if row["chance_pct"] is not None else "")
                       + (f" — {row['note']}" if row["note"] else "")
                       + (f" — {gate}" if gate else "") + cost)
    resist = [(f"{r['answer']} {_amount({k: r[k] for k in ('magnitude', 'unit') if r[k] is not None})}".strip()
               + (f" {_gate(r['condition'], True)}" if _gate(r["condition"], True) else ""))
              for r in group if r["group"] == "debuff_resist"]
    if resist:
        out.append("by rule · shorter duration (debuff resist): " + ", ".join(dict.fromkeys(resist)))
    return out


# Timer effects and the ability-card marker (Scale.Type) each one reaches [file: timers.md section 1].
TIMER_MARKERS = {"ability_duration": "duration", "cooldown_reduction": "cooldown", "ability_range": "range",
                 "ability_radius": "radius", "ability_charges": "max_charges",
                 "charge_cooldown_reduction": "charge_cooldown"}
RESETS = ("effect:cooldown_reset", "effect:charge_restore")
ITEM_ONLY = ("item_duration", "item_range", "item_cooldown_reduction")


def _modifiers(tool, aid):
    """How a holder's timer, reach, charge or reset effect meets one ability or item. For an ability: a reset
    only where the tool's effect is a reset; a stat bonus only on the card fields the files mark with the
    matching Scale.Type (a marker set to 0 does not count). No final arithmetic: use ability_numbers."""
    if aid in slots:
        yield from _ability_modifiers(tool, aid)
    elif entities[aid]["type"] == "item":
        yield from _item_modifiers(tool, aid)


def _ability_modifiers(tool, aid):
    timing = entities[aid].get("timing", [])
    for r in applications:
        scope = r["q"].get("ability_scope")
        if r["s"] != tool or not scope:
            continue
        key = r["o"][7:]
        if scope == "non_ultimate" and slots[aid]["q"]["is_ultimate"]:
            yield _answer_line("excluded ultimate", r)
            yield f"  {_label(aid)} {_cite(slots[aid])}"
        elif key in ITEM_ONLY:
            continue  # the item-side half of an "abilities and items" bonus; the ability half is its own row
        elif r["o"] in RESETS:
            if "cooldown_s" in entities[aid]["props"]:
                yield _answer_line("conditional reset", r)
                yield f"  {_label(aid)} · {_stats(aid)} {_cite(entities[aid])}"
        elif key in TIMER_MARKERS:
            marker = TIMER_MARKERS[key]
            hit = [t for t in timing if marker in t["scales"]]
            off = [t for t in timing if marker in t.get("scales_off", [])]
            mode = "inferred if imbued" if scope == "imbued" else "applies"
            if hit:
                yield _answer_line(mode, r)
                for t in hit:
                    unit = _timing_unit(t)
                    yield (f"  {_label(aid)} · {t['field']} (base {t['value']:g}), {t['label']} {t['value']:g}{unit}: "
                           f"files mark it {marker} [file {t['src'].rsplit('/', 1)[-1]}]")
            for t in off:
                yield f"no effect · {_label(aid)} {t['label']}: the files set its {marker} marker to 0 [file {t['src'].rsplit('/', 1)[-1]}]"
            if not hit and not off:
                note = " (bonus charges need an ability that has charges [wiki])" if marker == "max_charges" else ""
                yield f"no effect · {_label(r['s'])} {_describe(r)}: {_label(aid)} has no field marked {marker}{note} {_cite(entities[aid])}"
        else:
            stat = entities[r["o"]]["props"].get("stat")
            if stat == "spirit_power":
                stat = "spirit"
            fields = [s for s in relations if s["s"] == aid and s["o"] == "stat:" + str(stat)]
            if fields:
                yield _answer_line("inferred if imbued" if scope == "imbued" else "applies", r)
                for field in fields:
                    yield "  " + _answer_line("", field)


def _item_modifiers(tool, iid):
    """Holder stats that reach item effects [wiki section 13.3]: Ability Duration lengthens item durations except
    fixed-total heals; Ability Range reaches items; ability cooldown reduction does not change item cooldowns."""
    props = entities[iid]["props"]
    durations = [r for r in applications if r["s"] == iid and "duration_s" in r["q"]]
    for r in applications:
        if r["s"] != tool or r["s"] == iid:
            continue
        key = r["o"][7:]
        if key in ("item_duration", "ability_duration") and durations:
            if key == "ability_duration" and any(x["s"] == tool and x["o"] == "effect:item_duration"
                                                 for x in applications):
                continue  # the item-side row already says it
            yield _answer_line("applies", r)
            for d in durations:
                fixed = iid in FIXED_TOTAL_HEALS and d["o"] in HEAL_EFFECTS
                note = " — a fixed-total heal: not lengthened [wiki]" if fixed else \
                    " — a countdown to a payoff: whether Ability Duration lengthens it is not stated" \
                    if d["o"] in COUNTDOWNS else " — Ability Duration also lengthens item durations [wiki]"
                notes = [w["q"]["note"] for w in relations if w["tag"] == "wiki" and w["s"] == iid
                         and w["o"] == d["o"] and w["q"].get("note")]
                yield f"  {_describe(d)}{note}" + "".join(f"; {n} [wiki]" for n in notes)
        elif key in ("item_range", "ability_range") and props.get("range_m") and r["q"].get("ability_scope") != "imbued":
            if key == "ability_range" and any(x["s"] == tool and x["o"] == "effect:item_range" for x in applications):
                continue
            yield _answer_line("applies", r)
            yield f"  {_label(iid)} · range {props['range_m']:g}m — Ability Range also reaches items [wiki]"
        elif key == "item_cooldown_reduction" and props.get("cooldown_s"):
            yield _answer_line("applies", r)
            yield f"  {_label(iid)} · cooldown {props['cooldown_s']:g}s {_cite(entities[iid])}"
        elif key == "cooldown_reduction" and props.get("cooldown_s") and r["q"].get("ability_scope") == "all":
            yield f"no effect · {_label(r['s'])} {_describe(r)}: ability cooldown reduction does not change item cooldowns [wiki]"


def _compact_match(line):
    """An answer line without its citations and wiki-confirmation counts."""
    line = re.sub(r" · wiki: [^—\[]*", " ", line)
    line = re.sub(r" \[(?:text|file|wiki|inferred)[^\]]*\]", "", line)
    line = line.replace(" (size: none: on or off)", "").replace(" (size: a timer, no size)", "")
    line = line.replace(" (duration: instant)", "")
    return re.sub(r"\s{2,}", " ", line).strip()


def _match_key(line):
    m = re.match(r"^[^·]+· (.+?) (applies|blocks|removes|reduces|grants|does not block|ignores)\b", line)
    return m.group(1) + " " + m.group(2) if m else line


def interaction(answer, source, compact=False):
    """Check one proposed response, named ability link or upgrade, in context. compact=True: effects with the
    same answers are listed together, answer lines lose their citations, and a general-rule line is dropped where
    a stronger line of the same item and verb already answers that effect."""
    tool = _find(answer, "ability", "item")
    sid = _find(source, "ability", "item")
    pair = {tool, sid}
    source_keys = {r["o"][7:] for r in applications if r["s"] == sid}
    lines = list(_modifiers(tool, sid))
    blocks, undamped = [], []
    for r in relations:
        if r["s"] in pair and (r["q"].get("related_ability") in pair
                               or r["p"] == "upgrades_into" and r["o"] in pair):
            lines.append(_answer_line("", r))
    for r in wiki_links:
        if r["s"] == tool and r["o"] == sid:
            lines.append(_answer_line("wiki", r))
    for fact in applications:
        if fact["s"] != sid or not _threat(fact):
            continue
        eid = fact["o"]
        matches = [_answer_line(mode, r, note) for mode, r, note in _answers(eid, sid) if r["s"] == tool]
        for r in defenses + rules:
            if r["s"] != tool or r["p"] != "removes":
                continue
            kind = entities[eid]["props"]["kind"]
            if not (_covers(r, kind) if "o_class" in r else r["o"] == eid):
                continue
            if "o_class" in r and eid[7:] in INSTANT:
                continue
            why = _locked_out(r, eid[7:], source_keys)
            if fact["q"].get("uncleanseable"):
                matches.append(_answer_line("excluded by no-cleanse flag", r))
            elif why:
                matches.append(_answer_line("activation blocked", r, why if why != r["q"].get("condition") else ""))
            elif ("from ultimates" in r.get("except", []) and sid in slots and slots[sid]["q"]["is_ultimate"]):
                matches.append(_answer_line("excluded ultimate", r))
            elif fact["q"].get("removal_note") and not any(m.startswith("confirmed (wiki)") for m in matches):
                matches.append(_answer_line("unknown", r, fact["q"]["removal_note"]))
        if matches:
            hits = [(fact["q"]["magnitude"], _spirit_k(fact))] if fact["q"].get("damage_line") and \
                fact["q"].get("unit") == "spirit damage" else []
            matches = [m + (_threshold_note(tool, eid, hits) if "threshold" in m else "") for m in matches]
            head = _answer_line("", fact)
            # Several damage lines of one ability with the same answers: one block, the lines listed together.
            if fact["q"].get("damage_line") and blocks and blocks[-1][1] == matches:
                blocks[-1][0].append(head)
            else:
                blocks.append(([head], matches))
        elif eid[7:] in DAMAGE_KEYS:
            undamped.append((fact, _damage_types(eid[7:], [fact])))
    # the source's damage with no line from this answer: listed anyway, so its absence reads as "does not reduce"
    # and not as "the source deals no damage"
    dmg_lines = []
    for fact, types in undamped:
        t = "/".join(types) or "untyped"
        dmg_lines.append(f"- {_compact(fact) if compact else _answer_line('', fact)}\n    {_label(tool)} has no "
                         f"resist, immunity or damage cut against this {t} damage in the files; the answers to {t} "
                         f"damage: what_answers effect '{types[0] if types else 'spirit'} damage'")
    if compact and blocks:
        merged = []
        for heads, matches in blocks:
            short, keys = [], set()
            for m in matches:
                k = _match_key(m)
                if k in keys:
                    continue
                keys.add(k)
                short.append(_compact_match(m))
            effs = []
            for h in heads:
                pre, _, rest = h.partition(" applies ")
                tier = re.search(r" (T\d)$", pre)
                effs.append(_compact_match((tier.group(1) + " " if tier else "") + rest if rest else h))
            same = next((m for m in merged if m[1] == short), None)
            if same:
                same[0].extend(effs)
            else:
                merged.append((effs, short))
        body = " ".join(" ".join(x) for _, x in merged)
        lines = [ln for ln in lines if not (ln.startswith("wiki · ") and
                                            any(part.strip() and part.strip()[:40] in body for part in
                                                _compact_match(ln).split(" — ")[1:2]))]
        lines = [_compact_match(ln) for ln in lines]
        lines.insert(0, f"{_label(tool)} vs {_label(sid)} (short form: effects with the same answers together, no "
                        f"citations; 'detail' for every line with its source)")
        lines[1:1] = _cc_vs_source_lines(tool, sid)
        for effs, short in merged:
            lines.append("- " + " | ".join(effs))
            lines.extend("    " + m for m in short)
        return "\n".join(lines + dmg_lines)
    for heads, matches in blocks:
        lines.append(heads[0])
        lines.extend("  also: " + h.split(" applies spirit damage on enemy ", 1)[-1] for h in heads[1:])
        lines.extend("  " + line for line in matches)
    lines += _cc_vs_source_lines(tool, sid)
    if not blocks:
        lines += _type_mismatch(tool, sid)
    lines += dmg_lines
    if not lines:
        return f"Unknown interaction between {_label(tool)} and {_label(sid)}. {_cite(entities[tool])} {_cite(entities[sid])}"
    return "\n".join(lines)


CC_ON_SOURCE = ("effect:silence", "effect:stun", "effect:disarm", "effect:sleep", "effect:interrupt")


def _cc_vs_source_lines(tool, sid):
    """When the answer puts crowd control on the enemy and the source is an ability: does it stop the source,
    and if the source is a channel, does it end one already running. Said as far as the files and tooltips
    establish it, and 'not established' where they do not."""
    if not sid.startswith("ability:"):
        return []
    ccs = [r for r in applications if r["s"] == tool and r["o"] in CC_ON_SOURCE and r["q"].get("target") == "enemy"]
    if not ccs:
        return []
    e = entities[sid]
    bits = (e.get("behaviour") or {}).get("bits") or []
    chan = "Channelled" in bits
    name = e["name"]
    out = []
    for r in ccs:
        kind = r["o"][7:]
        dur = r["q"].get("duration_s")
        cond = str(r["q"].get("condition") or "")
        d = f" {dur:g} s" if dur else ""
        tag = r["tag"]
        if kind == "disarm":
            out.append(f"crowd control · {_label(tool)} disarm{d}: stops the gun, not abilities; {name} is not "
                       f"stopped by it [{tag}; effect: disarm]")
            continue
        if kind == "silence" and "NotSilencable" in bits:
            out.append(f"crowd control · {_label(tool)} silence{d}: {name} is marked not silencable [file]")
            continue
        if kind == "silence":
            line = f"crowd control · {_label(tool)} silence{d}: stops a new cast of {name} while it lasts [{tag}]"
            if chan:
                if any(x["o"] == "effect:interrupt" for x in ccs):
                    line += "; it also interrupts (next line)"
                elif "not interrupt" in cond:
                    line += f"; it does not interrupt {name} once it is channelling [{tag}]"
                else:
                    line += (f"; NOT ESTABLISHED: whether a silence interrupts an ability already channelling "
                             f"({name} is a channel [file]; open question in ontology/mechanics/"
                             f"channels_and_interrupts.md)")
            out.append(line + (f" — {cond}" if cond and "not interrupt" not in cond else ""))
        elif kind == "interrupt":
            out.append(f"crowd control · {_label(tool)} interrupts{d}: ends {name}"
                       + (" while it channels" if chan else "") + f" [{tag}]")
        elif kind in ("stun", "sleep"):
            out.append(f"crowd control · {_label(tool)} {kind}{d}: stops {name} being cast while it lasts [{tag}]"
                       + (f"; ending a channel already running: likely, not in the files [inferred]" if chan else "")
                       + (f" — {cond}" if cond else ""))
    return out


def _spirit_k(r):
    return next((x["coefficient"] for x in r["q"].get("scaling", []) if x.get("stat") == "spirit"
                 and x.get("of", "magnitude") == "magnitude"), 0)


def _threshold_note(tool, eid, hits):
    """For a proc with a damage threshold (Spellbreaker: hits over 175), the Spirit Power at which this hit clears
    it, from the card's base and Spirit scaling [file]."""
    if not hits:
        return ""
    for r in defenses:
        thr = r["q"].get("threshold")
        if r["s"] == tool and r["o"] == eid and thr:
            base, k = hits[0]
            if base >= thr:
                return f" [this hit: {base:g} at 0 Spirit Power, over {thr:g}]"
            if k:
                return f" [this hit clears {thr:g} at {((thr - base) / k):.0f}+ Spirit Power (T0 card value, the listed hit alone; per-meter or stacking extras add to it)]"
            return f" [this hit, {base:g}, never clears {thr:g}]"
    return ""


def _type_mismatch(tool, sid):
    """When the answer works on one damage type and the source deals another: say so (Metal Skin vs a spirit
    ability) instead of "Unknown interaction"."""
    answers = {r["o"][7:-7] for r in defenses if r["s"] == tool and r["o"][7:] in ("bullet_damage", "spirit_damage", "melee_damage")}
    answers |= {r["o"][7:-7] for r in applications if r["s"] == tool and r["q"]["target"] != "enemy"
                and r["o"] in ("effect:bullet_resist", "effect:spirit_resist")}
    if not answers:
        return []
    deals = set()
    executes = []
    for r in applications:
        if r["s"] == sid and r["q"]["target"] == "enemy":
            k = r["o"][7:]
            if k in DAMAGE_KEYS:
                deals.update(_damage_types(k, [r]))
            elif k == "execute":
                executes.append(r)
    out = []
    if deals and not deals & answers:
        out.append(f"Unknown interaction between {_label(tool)} and {_label(sid)} in the files. Inferred from damage "
                   f"types: no effect · {_label(tool)} works against {' and '.join(sorted(answers))} damage; "
                   f"{_label(sid)} deals {' and '.join(sorted(deals))} damage {_cite(entities[sid])}")
    for r in executes:
        out.append(f"no effect on the execute · {_label(sid)} {_describe(r)}: an execute kills below the threshold "
                   f"whatever your resist; staying above it or not being hit answers it (whether a barrier counts toward the "
                   f"threshold is not in the files)")
    return out


def matchup(hero_a, hero_b):
    """Show each kit and group specific responses. Use what_answers for the full list."""
    lines = []
    a, b = _find(hero_a, "hero"), _find(hero_b, "hero")
    for hid, opponent in ((a, b), (b, a)):
        lines.extend(_card(hid))
        responses = {}
        opposing_kit = _kit(opponent)
        for aid in _kit(hid):
            for r in applications + defenses + rules:
                if r["s"] != aid:
                    continue
                lines.append(_answer_line("", r))
                if r["p"] != "applies" or not _threat(r):
                    continue
                for mode, row, note in _answers(r["o"], aid):
                    if row["s"].startswith("item:"):
                        # Keep generic resistance stats in what_answers to avoid
                        # repeating the entire shop for every slow or bullet hit.
                        if row["p"] == "reduces" and ("o_class" in row or (
                                row["q"].get("part") == "innate" and r["o"].endswith("_damage"))):
                            continue
                        if mode == "inferred" and r["o"] != "effect:healing":
                            continue
                    elif row["s"] not in opposing_kit:
                        continue
                    entry = _answer_line(mode, row, note)
                    responses.setdefault(entry, set()).add(_name(r["o"]).lower())
        for entry, effects in responses.items():
            lines.append(f"  vs {', '.join(sorted(effects))} · {entry}")
    return "\n".join(lines)


TIMER_EFFECTS = ("ability_duration", "item_duration", "cooldown_reduction", "item_cooldown_reduction",
                 "ability_range", "ability_radius", "item_range", "ability_charges", "charge_cooldown_reduction",
                 "cooldown_reset", "charge_restore")


def timer_modifiers():
    """Every item and ability that changes durations, cooldowns, charges, charge delay or range on its
    holder, plus every debuff-resist source (shorter negative effects on the holder or an ally).

    List of dicts: holder, holder_id, kind (item / ability), effect, magnitude, unit, scope (imbued / all /
    ultimate ... from the files), condition, part, tier, target, tag, src."""
    rows = []
    for r in relations:
        if r["p"] == "applies" and r["o"][7:] in TIMER_EFFECTS and r["tag"] != "wiki":
            q = r["q"]
            rows.append(dict(holder=_label(r["s"]), holder_id=r["s"], kind=entities[r["s"]]["type"],
                             effect=r["o"][7:], magnitude=q.get("magnitude"), unit=q.get("unit", ""),
                             scope=q.get("ability_scope", ""), condition=q.get("condition", ""),
                             part=q.get("part", ""), tier=q.get("at_tier", 0), target=q["target"],
                             tag=r["tag"], src=r["src"]))
    for r in rules:
        q = r["q"]
        if r["p"] == "reduces" and r["o_class"]["kind"] == "debuff":
            rows.append(dict(holder=_label(r["s"]), holder_id=r["s"], kind=entities[r["s"]]["type"],
                             effect="debuff_resist", magnitude=q.get("magnitude"), unit=q.get("unit", "%"),
                             scope=q.get("scope", ""), condition=q.get("condition", ""), part=q.get("part", ""),
                             tier=q.get("at_tier", 0), target=q.get("target", "self"), tag=r["tag"], src=r["src"]))
    for eid, e in entities.items():
        if e["type"] == "hero" and e["props"].get("debuff_resist_pct"):
            rows.append(dict(holder=e["name"], holder_id=eid, kind="hero", effect="debuff_resist",
                             magnitude=e["props"]["debuff_resist_pct"], unit="%", scope="innate hero stat",
                             condition="", part="innate", tier=0, target="self", tag="file", src=e["src"]))
    return sorted(rows, key=lambda x: (x["effect"], x["kind"], x["holder"], str(x["magnitude"])))


def _timer_table(rows):
    head = ["effect", "holder", "magnitude", "unit", "scope", "condition", "tier", "target", "tag"]
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for row in rows:
        cells = ["" if row[h] is None else f"{row[h]:g}" if isinstance(row[h], float) else str(row[h]) for h in head]
        out.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
    return "\n".join(out)


# How each step of ability_numbers is known (see ontology/mechanics/timers.md and wiki_lookups.md section 13).
STEP_TAGS = {
    "base": "file", "tiers": "file", "spirit": "wiki", "combine": "wiki", "duration": "inferred",
    "cooldown": "wiki", "charge_cooldown": "inferred", "max_charges": "inferred", "range": "inferred",
    "radius": "inferred", "resist": "wiki", "resist_combine": "inferred", "item_duration": "wiki",
    "spirit_resist": "wiki", "bullet_resist": "wiki",
}
# Items that heal a fixed total: Ability Duration does not lengthen their heal [wiki, Superior Duration notes].
FIXED_TOTAL_HEALS = {"item:healing_rite", "item:healing_nova", "item:rescue_beam"}
HEAL_EFFECTS = {"effect:healing", "effect:health_regen"}
# A timer on the target that ends in a payoff (Static Charge's delay, Knockdown's countdown, Sticky Bomb's fuse).
# The wiki says Ability Duration lengthens item durations and debuff resist shortens debuffs, but names none of
# these countdowns except Static Charge (not shortened by debuff resist).
COUNTDOWNS = {"effect:static_charge", "effect:delayed_stun", "effect:attached_bomb"}


def _total(x):
    """A stat given as one total or as a list of sources -> (total %, list of sources)."""
    if isinstance(x, (list, tuple)):
        sources = [float(v) for v in x if v]
    else:
        sources = [float(x)] if x else []
    keep = 1.0
    for v in sources:
        keep *= 1 - v / 100
    return (1 - keep) * 100, sources


def _resist_exempt(source_id, effect_id):
    """The wiki rule (an exception entry on a debuff-resist rule) that says debuff resist does not shorten this
    effect from this source, or None. Static Charge's delay and Knockdown's stun are the recorded cases."""
    for r in rules:
        if r["p"] != "reduces" or r["o_class"]["kind"] != "debuff":
            continue
        for entry in r.get("exceptions", []):
            if entry.get("o") == source_id and entry.get("effect") in (None, effect_id):
                return entry
    return None


WEAPON_STATS = ("weapon_damage_increase", "weapon_damage")
# the unit one coefficient step is per: "+1 per 1% bonus weapon damage", not "x bonus weapon damage %"
OTHER_STAT_WORDS = {"weapon_damage_increase": "1% bonus weapon damage", "weapon_damage": "1% bonus weapon damage",
                    "weapon_power": "point of base weapon damage (Kinetic Carbine [wiki])",
                    "melee": "point of light melee damage", "heavy_melee": "point of heavy melee damage",
                    "power_increase": "boon"}
OTHER_STAT_ARG = {"weapon_damage_increase": "the holder's weapon damage % or build",
                  "weapon_damage": "the holder's weapon damage % or build",
                  "melee": "the holder's light melee or build", "heavy_melee": "the holder's heavy melee or build",
                  "power_increase": "the holder's boons or build"}


def ability_numbers(name, spirit=0.0, tier=0, duration_pct=0.0, cdr_pct=0.0, range_pct=0.0, radius_pct=None,
                    bonus_charges=0, charge_delay_pct=0.0, target_resist_pct=0.0, item_cdr_pct=0.0,
                    target_spirit_resist_pct=0.0, target_bullet_resist_pct=0.0, weapon_pct=None, light_melee=None,
                    heavy_melee=None, boons=None):
    """An ability's or item's numbers for one state, each with the steps used.

    State: spirit (Spirit Power), tier (ability upgrades owned: 0 base, 1-3, bought in order), duration_pct /
    cdr_pct / range_pct / radius_pct (caster's ability duration, ability cooldown reduction, range, radius;
    radius defaults to range), bonus_charges, charge_delay_pct (faster time between charges), target_resist_pct
    (target's debuff resist), item_cdr_pct (item cooldown reduction, items only), target_spirit_resist_pct /
    target_bullet_resist_pct (the target's resist against this damage: damage lines get a "vs target" value; a
    list of sources multiplies, 1 - (1-a)(1-b) [wiki: Damage Resistance]). Each percentage stat takes one
    total or a list of sources; a list combines as total = 1 - (1-a)(1-b)... [wiki] for duration, cooldown
    reduction and range; for debuff resist the wiki does not say, so the same formula is used [inferred].

    Applied as: Spirit base + coefficient x SP [wiki]; duration x (1 + total) [inferred]; cooldown x (1 - total)
    [wiki]; ability cooldown reduction does not change time between charges or item cooldowns [wiki]; range and
    radius x (1 + total) [inferred]; target's debuff resist: duration x (1 - resist) [wiki], except where a wiki
    exception says it is not shortened (Static Charge's delay, Knockdown's stun). Ability Duration also lengthens
    item effect durations [wiki], except fixed-total heals (Healing Rite, Healing Nova, Rescue Beam).

    weapon_pct (the holder's bonus weapon damage in % points: items + Weapon investment, the stat panel's
    'weapon damage +N%'), light_melee / heavy_melee (the holder's melee damage): a damage line whose Scale type is
    weapon_damage_increase / weapon_damage gets + k x weapon_pct, melee / heavy_melee + k x that melee damage
    [inferred: the base + k x stat form of Spirit scaling; the scale type is the game's Weapon Damage % modifier
    (english.json MODIFIER_VALUE_WEAPON_DAMAGE_INCREASE); bonus only, not base [wiki: Weapon Damage]]. Not given:
    the line says so and the number is without it. weapon_power (Kinetic Carbine) is not modelled.

    Returns {"ability", "kind", "state", "properties", "effects", "uptime"}. Every number is a dict with value,
    unit, steps (list of {step, value, tag}) and notes. Tags: file / wiki / inferred / unknown."""
    sid = _find(name, "ability", "item")
    e = entities[sid]
    is_item = e["type"] == "item"
    if radius_pct is None:
        radius_pct = range_pct
    totals, combine_steps = {}, {}
    for key, raw in (("duration", duration_pct), ("cooldown", cdr_pct), ("range", range_pct),
                     ("radius", radius_pct), ("charge_cooldown", charge_delay_pct), ("resist", target_resist_pct),
                     ("item_cooldown", item_cdr_pct), ("spirit_resist", target_spirit_resist_pct),
                     ("bullet_resist", target_bullet_resist_pct)):
        total, sources = _total(raw)
        totals[key] = total
        if len(sources) > 1:
            tag = STEP_TAGS["resist_combine"] if key in ("resist", "charge_cooldown", "radius", "item_cooldown") \
                else "wiki" if key in ("spirit_resist", "bullet_resist") \
                else STEP_TAGS["combine"]
            combine_steps[key] = dict(step="sources " + " and ".join(f"{v:g}%" for v in sources)
                                      + f" combine as 1 - (1-a)(1-b)... = {total:.4g}%", value=None, tag=tag)
    state = dict(spirit=spirit, tier=tier, weapon_pct=weapon_pct, light_melee=light_melee, heavy_melee=heavy_melee,
                 boons=boons,
                 duration_pct=duration_pct, cdr_pct=cdr_pct, range_pct=range_pct,
                 radius_pct=radius_pct, bonus_charges=bonus_charges, charge_delay_pct=charge_delay_pct,
                 target_resist_pct=target_resist_pct, item_cdr_pct=item_cdr_pct,
                 target_spirit_resist_pct=target_spirit_resist_pct, target_bullet_resist_pct=target_bullet_resist_pct)

    def scale(value, key, steps, sign, label, tag=None):
        total = totals[key]
        if not total:
            return value
        if key in combine_steps:
            steps.append(dict(combine_steps[key]))
        value *= 1 + sign * total / 100
        steps.append(dict(step=f"x (1 {'+' if sign > 0 else '-'} {total:.4g}% {label})", value=round(value, 3),
                          tag=tag or STEP_TAGS[key]))
        return value

    def mods(value, scales, steps):
        """The caster's modifiers for the markers in `scales` (cooldown only on AbilityCooldown-type fields)."""
        if "duration" in scales:
            value = scale(value, "duration", steps, 1, "ability duration")
        if "cooldown" in scales:
            value = scale(value, "cooldown", steps, -1, "cooldown reduction")
        if "charge_cooldown" in scales:
            value = scale(value, "charge_cooldown", steps, -1, "faster time between charges")
        if "max_charges" in scales and bonus_charges:
            value += bonus_charges
            steps.append(dict(step=f"+ {bonus_charges:g} bonus charges", value=value, tag=STEP_TAGS["max_charges"]))
        if "range" in scales:
            value = scale(value, "range", steps, 1, "ability range")
        if "radius" in scales:
            value = scale(value, "radius", steps, 1, "ability radius")
        return value

    def spirit_step(value, scaling, steps, of=None):
        for s in scaling or []:
            if of and s.get("of", of) != of:
                continue
            if s["stat"] == "spirit" and spirit:
                value += s["coefficient"] * spirit
                steps.append(dict(step=f"+ {s['coefficient']:g} x {spirit:g} Spirit Power", value=round(value, 3),
                                  tag=STEP_TAGS["spirit"]))
            elif s["stat"] in WEAPON_STATS and weapon_pct is not None:
                value += s["coefficient"] * weapon_pct
                steps.append(dict(step=f"+ {s['coefficient'] * weapon_pct:g} ({s['coefficient']:g} damage per 1% "
                                       f"bonus weapon damage, at {weapon_pct:g}%)",
                                  value=round(value, 3), tag="inferred"))
            elif s["stat"] == "power_increase" and boons is not None:
                value += s["coefficient"] * boons
                steps.append(dict(step=f"+ {s['coefficient']:g} x {boons:g} boons", value=round(value, 3), tag="file"))
            elif s["stat"] in ("melee", "heavy_melee") and \
                    (light_melee if s["stat"] == "melee" else heavy_melee) is not None:
                m = light_melee if s["stat"] == "melee" else heavy_melee
                value += s["coefficient"] * m
                steps.append(dict(step=f"+ {s['coefficient'] * m:g} ({s['coefficient']:g} per point of "
                                       f"{'light melee' if s['stat'] == 'melee' else 'heavy melee'} damage, at {m:g})",
                                  value=round(value, 3), tag="inferred"))
            elif s["stat"] != "spirit":
                what = OTHER_STAT_WORDS.get(s["stat"], s["stat"])
                steps.append(dict(step=f"NOT INCLUDED: +{s['coefficient']:g} per {what}"
                                       + (f" (give {OTHER_STAT_ARG[s['stat']]})" if s["stat"] in OTHER_STAT_ARG
                                          else ": not modelled, formula not in the files")
                                       + "; the number is without it",
                                  value=value, tag="unknown"))
        return value

    props = []
    for t in e.get("timing", []):
        steps, notes = [dict(step="base", value=t["value"], tag="file")], []
        value = t["value"]
        for x in t.get("tiers", []):
            if x["tier"] <= tier:
                steps.append(dict(step=_tier_step(x["tier"], value, x["value"]), value=x["value"], tag="file"))
                value = x["value"]
        if value == -1:
            props.append(dict(field=t["field"], label=t["label"], value=None, note="no limit (game value -1)",
                              unit="", scales=t["scales"], steps=steps, notes=[]))
            continue
        value = spirit_step(value, t.get("scaling"), steps)
        value = mods(value, t["scales"], steps)
        for kind in t.get("scales_off", []):
            if totals.get(kind) or (kind == "max_charges" and bonus_charges):
                notes.append(f"the files set its {kind} marker to 0: {kind} items do not change it [file]")
        if t["field"] == "AbilityCooldownBetweenCharge" and totals["cooldown"]:
            notes.append("cooldown reduction does not change the time between charges [wiki]")
        if _timing_unit(t) == "s" and totals["duration"] and "duration" not in t["scales"] \
                and t["field"] not in ("AbilityCooldown", "AbilityCooldownBetweenCharge"):
            notes.append(f"no duration marker in the files: {NO_DURATION_SCALING}")
        unit = _timing_unit(t)
        props.append(dict(field=t["field"], label=t["label"], value=round(value, 3), unit=unit,
                          scales=t["scales"], steps=steps, notes=notes))
    if is_item and e["props"].get("cooldown_s"):
        steps = [dict(step="base", value=e["props"]["cooldown_s"], tag="file")]
        value = scale(e["props"]["cooldown_s"], "item_cooldown", steps, -1, "item cooldown reduction", tag="wiki")
        notes = ["ability cooldown reduction does not change item cooldowns [wiki]"] if totals["cooldown"] else []
        props.append(dict(field="AbilityCooldown", label="Cooldown", value=round(value, 3), unit="s",
                          scales=["item_cooldown"], steps=steps, notes=notes))

    effects = []
    for r in relations:
        if r["s"] != sid or r["p"] != "applies" or r["tag"] == "wiki":
            continue
        q = r["q"]
        if q.get("at_tier", 0) > tier:
            continue
        row = dict(effect=_name(r["o"]).lower(), target=q["target"], condition=q.get("condition", ""))
        if q.get("damage_line"):
            row["damage_line"] = True
        if q.get("field"):
            row["field"] = q["field"]  # the game-file field the magnitude comes from
        enemy_debuff = q["target"] == "enemy" and entities[r["o"]]["props"]["kind"] in ("debuff", "crowd_control")
        current = {"magnitude": q.get("magnitude"), "duration_s": q.get("duration_s"), "scaling": q.get("scaling")}
        reached = []
        for x in q.get("tiers", []):
            if x["tier"] <= tier:
                current.update({k: v for k, v in x.items() if k in ("magnitude", "duration_s")})
                if x.get("duration_note"):
                    current["duration_s"], current["duration_note"] = None, x["duration_note"]
                if "scaling" in x:  # an upgrade can also take a coefficient to 0 (x0): an empty list
                    current["scaling"] = [s for s in (current["scaling"] or []) if s.get("of") != "magnitude"] \
                        + x["scaling"]
                reached.append(x["tier"])
        start = "base" if not q.get("at_tier") else f"from T{q['at_tier']}"
        if current["magnitude"] is not None:
            steps = [dict(step=start, value=q["magnitude"], tag="file")]
            prev = q["magnitude"]
            for x in q.get("tiers", []):
                if x["tier"] in reached and "magnitude" in x:
                    steps.append(dict(step=_tier_step(x["tier"], prev, x["magnitude"], x.get("multiply")),
                                      value=x["magnitude"], tag="file"))
                    prev = x["magnitude"]
            value = spirit_step(current["magnitude"], current["scaling"], steps, "magnitude")
            notes = []
            if q.get("per_boon"):
                notes.append(f"plus {q['per_boon']:g} per boon (power increase) — not in this state [file]")
            unit = str(q.get("unit", ""))
            dtype = next((t for t in ("spirit", "bullet") if r["o"][7:] in DAMAGE_KEYS and t in unit.lower()
                          and "%" not in unit), None) or ("bullet" if r["o"] == "effect:melee_damage"
                                                          and "%" not in unit else None)
            num = dict(value=round(value, 3), unit=q.get("unit", ""), steps=steps, notes=notes)
            if dtype and totals[dtype + "_resist"]:
                if q.get("ignores_resist"):
                    notes.append(f"ignores {dtype} resist [text]")
                else:
                    vs = list(steps)
                    v = scale(value, dtype + "_resist", vs, -1, f"target {dtype} resist")
                    num["vs_target"] = dict(value=round(v, 3), steps=vs[len(steps):])
            row["magnitude"] = num
        elif q.get("magnitude_note"):
            row["magnitude"] = dict(value=None, note=q["magnitude_note"])
        if current["duration_s"] is not None:
            steps = [dict(step=start, value=q["duration_s"], tag="file")]
            prev = q["duration_s"]
            for x in q.get("tiers", []):
                if x["tier"] in reached and "duration_s" in x:
                    steps.append(dict(step=_tier_step(x["tier"], prev, x["duration_s"]), value=x["duration_s"], tag="file"))
                    prev = x["duration_s"]
            notes = []
            value = spirit_step(current["duration_s"], current["scaling"], steps, "duration")
            marker = q.get("duration_scales")
            if is_item:
                if sid in FIXED_TOTAL_HEALS and r["o"] in HEAL_EFFECTS:
                    notes.append("fixed-total heal: Ability Duration does not lengthen it [wiki]")
                elif r["o"] in COUNTDOWNS and totals["duration"]:
                    steps.append(dict(step="ability duration: a countdown to the payoff, whether it is lengthened "
                                           "is not stated", value=value, tag="unknown"))
                else:
                    value = scale(value, "duration", steps, 1, "ability duration, which also lengthens items [wiki]")
                    if sid == "item:knockdown" and totals["duration"]:
                        notes.append("the bonus stun against airborne targets is not lengthened [wiki]")
            elif marker is None and totals["duration"]:
                steps.append(dict(step="duration items: no marker recorded for this field (added by an upgrade)",
                                  value=value, tag="unknown"))
            elif marker:
                value = scale(value, "duration", steps, 1, "ability duration")
            elif totals["duration"]:
                notes.append(f"no duration marker in the files: {NO_DURATION_SCALING}")
            if enemy_debuff and totals["resist"]:
                exempt = _resist_exempt(sid, r["o"])
                if exempt:
                    notes.append(f"debuff resist does not shorten it: {exempt.get('note', '')} [wiki]")
                else:
                    value = scale(value, "resist", steps, -1, "target debuff resist")
            row["duration"] = dict(value=round(value, 3), unit="s", steps=steps, notes=notes)
        elif current.get("duration_note") or q.get("duration_note"):
            row["duration"] = dict(value=None, note=current.get("duration_note") or q["duration_note"])
        effects.append(row)

    cooldown = next((p for p in props if p["field"] == "AbilityCooldown"), None)
    uptime = []
    if cooldown and cooldown["value"] > 0:
        for row in effects:
            d = row.get("duration", {}).get("value")
            if d:
                raw = d / cooldown["value"]
                charges = next((p["value"] for p in props if p["field"] == "AbilityCharges" and p["value"]), None)
                note = "duration / cooldown for one cast; ignores cast time, charges and when the effect is applied"
                if raw > 1:
                    # Lasts longer than the cooldown: recast on cooldown, it never runs out. A share over 100% is
                    # not a number anyone can use (Radiant Daggers 30s buff, 11s cooldown printed "273%").
                    note = (f"lasts {d:g}s, longer than the {cooldown['value']:g}s cooldown: always up if recast on "
                            f"cooldown; each cast refreshes or adds a stack (see the effect's stack cap), it does not "
                            f"multiply the effect")
                uptime.append(dict(effect=row["effect"], target=row["target"], duration=d,
                                   cooldown=cooldown["value"], uptime=round(min(raw, 1.0), 3),
                                   raw_ratio=round(raw, 3), charges=charges, tag="inferred", note=note))
    return dict(ability=_label(sid), kind=e["type"], state=state, properties=props, effects=effects, uptime=uptime)


def _tier_step(t, before, after, multiply=None):
    """'T1 upgrade +2 = 3': the step says what the upgrade adds (or multiplies by, when the files say Multiply),
    the value says where it lands."""
    if multiply:
        return f"T{t} upgrade x{multiply:g}"
    if isinstance(before, (int, float)) and isinstance(after, (int, float)):
        d = after - before
        if not d:
            return f"T{t} upgrade, value unchanged (its scaling changes)"
        return f"T{t} upgrade {'+' if d >= 0 else '-'}{abs(d):g}"
    return f"T{t} upgrade"


def item_numbers(name, **state):
    """Same as ability_numbers, for an item (cooldown, effect magnitudes and durations)."""
    return ability_numbers(name, **state)

TIME_UNITS = ("duration", "cast", "cooldown", "charge_cooldown")
TIME_HEADERS = ("AbilityCooldown", "AbilityCooldownBetweenCharge", "AbilityCastDelay", "AbilityChannelTime",
                "AbilityDuration")


def _timing_unit(t):
    """Unit of a timing row: the game's own postfix when the build recorded one; seconds for durations,
    cooldowns and the timer headers; metres for ranges. The display type `cast` alone is no evidence of a
    time (it also marks Afterburn's buildup % and charge counts)."""
    if t["field"] == "AbilityCharges" or "max_charges" in t["scales"]:
        return ""
    if t.get("unit"):
        return t["unit"]
    if t["field"] in TIME_HEADERS or t.get("type") in ("duration", "cooldown", "charge_cooldown"):
        return "s"
    if t.get("type") in ("range", "distance"):
        return "m"
    return ""


def ability_numbers_text(name, **state):
    """ability_numbers as readable lines."""
    res = ability_numbers(name, **state)
    def show(v):
        return "+".join(f"{x:g}" for x in v) if isinstance(v, (list, tuple)) else f"{v:g}"
    lines = [f"{res['ability']} · state: " + ", ".join(f"{k} {show(v)}" for k, v in res["state"].items() if v)]

    def fmt(label, num):
        if num.get("value") is None:
            return f"  {label}: blank ({num.get('note')})"
        path = " → ".join(f"{s['step']} = {s['value']:g} [{s['tag']}]" if s["value"] is not None
                          else f"{s['step']} [{s['tag']}]" for s in num["steps"])
        extra = "".join(f"; {n}" for n in dict.fromkeys(num.get("notes", [])))
        unit = num.get("unit", "")
        unit = " " + unit if unit[:1].isalpha() and unit not in ("s", "m") else unit
        vs = num.get("vs_target")
        if vs:
            extra += "; vs this target: " + " → ".join(f"{s['step']} = {s['value']:g} [{s['tag']}]" if s["value"] is not None
                                                      else f"{s['step']} [{s['tag']}]" for s in vs["steps"])
        return f"  {label}: {num['value']:g}{unit} ({path}){extra}"

    for p in res["properties"]:
        lines.append(fmt(p["label"], p))
    for row in res["effects"]:
        for key in ("magnitude", "duration"):
            if key not in row:
                continue
            if key == "duration" and row[key].get("value") is None and row[key].get("note") == "instant":
                continue  # a hit: "duration: instant" says nothing
            name = f"{row['effect']} → {row['target']}"
            if row.get("damage_line") and row.get("condition"):
                name += f" ({row['condition']})"
            lines.append(fmt(f"{name} {key}", row[key]))
    for u in res["uptime"]:
        if u.get("raw_ratio", 0) > 1:
            lines.append(f"  uptime {u['effect']} → {u['target']}: 100% — {u['note']} [inferred]")
        else:
            lines.append(f"  uptime {u['effect']} → {u['target']}: {u['duration']:g}s / {u['cooldown']:g}s = "
                         f"{u['uptime']:.0%} of the time if recast on cooldown [inferred]")
    return "\n".join(lines)


def effects_table():
    """Rows for every `applies` relation (game files, text and wiki), sorted stably.

    Keys: effect, source (hero or item), ability ("" for items), target, magnitude (number or
    None), unit, duration (seconds or None), tier, condition, tag, src; and (2026-12-13) scaling (list of
    {of, stat, coefficient}), tiers (later upgrade tiers that change magnitude or duration, cumulative),
    duration_scales (True / False where the files mark it, else None), duration_note and magnitude_note
    (why a blank is blank, "" when not blank or not known).
    """
    rows = []
    for r in relations:
        if r["p"] != "applies":
            continue
        q = r["q"]
        ability_name = _name(r["s"]) if r["s"] in slots else ""
        target = q["target"] + ("+self" if q.get("also_self") else "/self" if q.get("can_self_cast") else "")
        rows.append(dict(effect=_name(r["o"]).lower(), source=_owner(r["s"]), ability=ability_name,
                         target=target, magnitude=q.get("magnitude"), unit=q.get("unit", ""),
                         duration=q.get("duration_s"), tier=q.get("at_tier", 0),
                         condition=q.get("condition") or q.get("note") or "", tag=r["tag"], src=r["src"],
                         scaling=q.get("scaling", []), tiers=q.get("tiers", []),
                         duration_scales=q.get("duration_scales"), duration_note=q.get("duration_note", ""),
                         magnitude_note=q.get("magnitude_note", "")))
    return sorted(rows, key=lambda x: (x["effect"], x["source"], x["ability"], x["tier"], x["target"],
                                       x["tag"], x["src"], x["condition"], str(x["magnitude"])))


def _edge(r, **extra):
    q = r.get("q", {})
    edge = {"s": r["s"], "p": r["p"], "o": r.get("o") or r["id"], "tag": r["tag"], "src": r["src"]}
    for key in ("target", "at_tier", "magnitude", "unit", "duration_s", "condition", "note", "effect"):
        if key in q:
            edge[key] = q[key]
    edge.update(extra)
    return edge


def _rule_edge(r, holder=None):
    """has_rule edge; `at_tier` (0 = base) when the rule is on an ability, so tier-gated rules carry their tier."""
    edge = {"s": holder or r["s"], "p": "has_rule", "o": r["id"], "tag": r["tag"], "src": r["src"]}
    if "at_tier" in r["q"]:
        edge["at_tier"] = r["q"]["at_tier"]
    return edge


def _side(edge):
    """Which side an effect node sits on for this edge: applied to enemies, to own side, or defended against."""
    if edge["p"] in DEFENSES:
        return "defended"
    if edge["p"] == "applies":
        return "enemy" if edge.get("target", "enemy") == "enemy" else "own"
    return None


def graph_for(kind, name, opponent=None):
    """Nodes and edges for kind "hero", "item" or "matchup" (name vs opponent, or "A vs B").

    A general rule is ONE node (id rule:...) with ONE edge "has_rule" from its holder; it is never
    expanded into effect edges. Wiki confirmations appear as edges from the rule node to an ability
    or item only when that ability or item is already in the graph. Every edge has tag and src.
    A hero graph (and each side of a matchup) also holds the shop items that answer the kit's effects
    against enemies: the rows of answers_for_hero_rows minus inferred links and debuff-resist rules.
    Nodes: id, type, label, kind (hero, ability, item, effect, rule), slot (items), target_side (effects:
    sorted subset of enemy / own / defended, from this graph's edges), effect_kind (effects: buff, debuff,
    crowd_control, event). has_rule edges carry at_tier when the rule sits on an ability (0 = base).
    """
    nodes, edges = {}, []

    def node(eid):
        if eid not in nodes:
            if eid.startswith("rule:"):
                r = next(x for x in rules if x["id"] == eid)
                nodes[eid] = {"id": eid, "type": "rule", "label": f"{r['p']} {_object(r)}",
                              "except": r["except"], "tag": r["tag"], "kind": "rule"}
            else:
                e = entities[eid]
                nodes[eid] = {"id": eid, "type": e["type"], "label": _label(eid), "kind": e["type"]}
                if e["type"] == "item":
                    nodes[eid]["slot"] = e["props"]["slot"]
                elif e["type"] == "effect":
                    nodes[eid]["effect_kind"] = e["props"]["kind"]
        return eid

    def add(edge):
        if edge not in edges:
            edges.append(edge)

    def subject(eid):
        node(eid)
        for r in relations:
            if r["s"] == eid and r["p"] not in ("scales_with",) and r["o"].startswith(("effect:", "item:", "ability:")):
                if r["p"] == "upgrades_into" or r["o"].startswith("effect:") or r["tag"] == "wiki":
                    node(r["o"])
                    edges.append(_edge(r))
        for r in rules:
            if r["s"] == eid:
                node(r["id"])
                edges.append(_rule_edge(r))

    def hero_nodes(hid):
        node(hid)
        for aid in _kit(hid):
            edges.append(_edge(slots[aid]))
            subject(aid)

    def answers(hid):
        """Shop answers to the hero's effects against enemies: direct relations and rule holders."""
        facts = list(_hero_facts(hid))
        listed = {}
        for aid, fact in facts:
            listed.setdefault(aid, set()).add(fact["o"])
        for aid, fact in facts:
            shown, _ = _hero_answers(aid, fact, listed[aid], merge_pairs=False)
            for mode, r, note, entry in shown:
                if mode == "inferred":
                    continue
                node(r["s"])
                if "o_class" in r:
                    node(r["id"])
                    add(_rule_edge(r))
                else:
                    node(r["o"])
                    add(_edge(r))

    if kind == "hero":
        hid = _find(name, "hero")
        hero_nodes(hid)
        answers(hid)
    elif kind == "item":
        iid = _find(name, "item")
        subject(iid)
        for r in relations:
            if r["p"] == "upgrades_into" and r["o"] == iid:
                node(r["s"])
                edges.append(_edge(r))
    elif kind == "matchup":
        if opponent is None:
            name, opponent = [x.strip() for x in re.split(r"\s+vs\.?\s+", name, flags=re.I)]
        a, b = _find(name, "hero"), _find(opponent, "hero")
        hero_nodes(a)
        hero_nodes(b)
        answers(a)
        answers(b)
    else:
        raise ValueError("kind must be hero, item or matchup")
    # Wiki confirmations between a rule node and an ability or item already present.
    for r in rules:
        if r["id"] not in nodes:
            continue
        for entry in r.get("confirmed", []) + r.get("exceptions", []):
            if entry.get("o") in nodes:
                p = "confirmed_on" if entry in r.get("confirmed", []) else "exception_for"
                edge = {"s": r["id"], "p": p, "o": entry["o"], "tag": "wiki", "src": entry["src"]}
                if entry.get("note"):
                    edge["note"] = entry["note"]
                if entry.get("effect"):
                    edge["effect"] = entry["effect"]
                if entry.get("at_tier"):  # the wiki's "after Tn" (Power Surge only from T3)
                    edge["at_tier"] = entry["at_tier"]
                add(edge)
    sides = {}
    for e in edges:
        if e["o"].startswith("effect:") and _side(e):
            sides.setdefault(e["o"], set()).add(_side(e))
    for eid, n in nodes.items():
        if n["kind"] == "effect":
            n["target_side"] = sorted(sides.get(eid, ()))
    key = lambda e: (e["s"], e["p"], e["o"], json.dumps(e, sort_keys=True))
    return {"nodes": sorted(nodes.values(), key=lambda n: n["id"]), "edges": sorted(edges, key=key)}


def _table_markdown(rows):
    head = ["effect", "source", "ability", "target", "magnitude", "unit", "duration", "tier", "condition", "tag", "src"]
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for row in rows:
        cells = ["" if row[h] is None else f"{row[h]:g}" if isinstance(row[h], float) else str(row[h]) for h in head]
        out.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    simple = (hero, ability, item, effect, what_applies, what_answers, matchup, interaction,
              hero_card, item_card, answers_for_effect, answers_for_hero)
    for fn in (answers_for_effect_rows, answers_for_hero_rows):
        command = commands.add_parser(fn.__name__, help="JSON rows")
        command.set_defaults(fn=lambda name, _fn=fn, **kw: json.dumps(_fn(name, **kw), ensure_ascii=False, indent=1))
        command.add_argument("name")
        if fn is answers_for_effect_rows:
            command.add_argument("--source", help="ability or item applying the effect")
    for fn in simple:
        command = commands.add_parser(fn.__name__)
        command.set_defaults(fn=fn)
        command.add_argument("name")
        if fn is matchup:
            command.add_argument("hero_b", metavar="opponent")
        if fn is interaction:
            command.add_argument("source")
        if fn in (what_answers, answers_for_effect):
            command.add_argument("--source", help="ability or item applying the effect")
        if fn is what_applies:
            command.add_argument("--target", choices=["self", "enemy", "ally"])
        if fn in (hero_card, item_card):
            command.add_argument("--compact", action="store_true")
    team = commands.add_parser("team_cards")
    team.set_defaults(fn=team_cards)
    team.add_argument("name", nargs="+", help="hero names")
    team.add_argument("--full", dest="compact", action="store_false")
    mods = commands.add_parser("timer_modifiers", help="items and abilities that change timers, as a table")
    mods.set_defaults(fn=lambda name=None: _timer_table(timer_modifiers()), name=None)
    nums = commands.add_parser("ability_numbers", help="an ability's or item's numbers for a state, with the steps; percentages take one total or comma-separated sources")
    nums.set_defaults(fn=ability_numbers_text)
    nums.add_argument("name")
    def pcts(text):
        vals = [float(v) for v in text.split(",") if v.strip()]
        return vals[0] if len(vals) == 1 else vals
    for flag, kind in (("spirit", float), ("tier", int), ("duration_pct", pcts), ("cdr_pct", pcts),
                       ("range_pct", pcts), ("radius_pct", pcts), ("bonus_charges", int),
                       ("charge_delay_pct", pcts), ("target_resist_pct", pcts), ("item_cdr_pct", pcts)):
        nums.add_argument("--" + flag.replace("_", "-"), dest=flag, type=kind,
                          default=None if flag == "radius_pct" else 0)
    table = commands.add_parser("effects_table")
    table.set_defaults(fn=lambda name=None: _table_markdown(effects_table()), name=None)
    graph = commands.add_parser("graph_for")
    graph.set_defaults(fn=lambda name, kind, opponent: json.dumps(graph_for(kind, name, opponent),
                                                                   ensure_ascii=False, indent=1))
    graph.add_argument("kind", choices=["hero", "item", "matchup"])
    graph.add_argument("name")
    graph.add_argument("opponent", nargs="?")
    args = vars(parser.parse_args())
    fn = args.pop("fn")
    name = args.pop("name")
    try:
        print(fn(name, **args) if args else fn(name))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
