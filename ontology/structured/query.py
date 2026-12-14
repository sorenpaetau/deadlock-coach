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
    rows = {t["field"]: t for t in e.get("timing", []) if t["src"].endswith(".Headers")}
    out = []
    for field, label, unit in HEAD_TIMERS:
        t = rows.get(field)
        if not t or (field == "AbilityCharges" and t["value"] <= 1 and not t.get("tiers")):
            continue
        text = f"{label} {t['value']:g}{unit}"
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
    for r in relations + rules:
        if r["s"] == eid and (r["o"].startswith("effect:") if "o" in r else True) and r["tag"] != "wiki":
            yield "  " + _compact(r)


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
            "effect:bullet_damage", "effect:spirit_damage", "effect:melee_damage", "effect:interrupt")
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
    for r in defenses:
        if r["o"] != eid or (locked and r["p"] == "removes"):
            continue
        if bypass and r["p"] == "reduces":
            continue
        mode = {"wiki": "confirmed (wiki)", "inferred": "inferred"}.get(r["tag"], "confirmed")
        yield mode, r, "", None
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
    counter = {"healing": "healing_reduction", "bullet_damage": "bullet_resist",
               "spirit_damage": "spirit_resist"}.get(key)
    if counter and not bypass:
        for r in applications:
            if r["o"] == "effect:" + counter and (
                    (r["q"]["target"] == "enemy") == (key == "healing")):
                yield "inferred", r, "", None
    for r in rules:
        q = r["q"]
        # A displacement has already happened: nothing to remove, and no duration for debuff resist to shorten.
        if not _covers(r, kind) or (r["p"] in ("removes", "reduces") and key in INSTANT):
            continue
        if key in r["except"]:
            continue
        status, entry = _rule_status(r, source, eid, facts, ultimate)
        if status == "exception":
            # A wiki exception naming this source is shown even where the rule's own text already
            # excludes it (Knockdown's stun vs Dispel); a scope-wide one only repeats the rule's text.
            if "scope" not in entry:
                yield "not removed (wiki)", r, entry.get("note", ""), entry
            continue
        if ultimate and "from ultimates" in r["except"] and status != "confirmed":
            continue
        if r["p"] == "removes" and (locked or key in q.get("cannot_activate_while", [])):
            continue
        if status == "confirmed":
            yield "confirmed (wiki)", r, entry.get("note", "") or entry.get("scope", ""), entry
        else:
            yield "by rule", r, "", None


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


def _hero_facts(hid):
    """(ability, applies relation) for each effect of the kit that works against enemies: applied to an enemy,
    or a damage bonus on the caster's side against them (AGAINST_ENEMY)."""
    for aid in _kit(hid):
        for fact in applications:
            if fact["s"] == aid and _threat(fact) and (
                    fact["q"]["target"] == "enemy" or fact["o"] in AGAINST_ENEMY):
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


def answers_for_hero(name):
    """Text over answers_for_hero_rows: a head line per effect (`Hero n / Ability · compact effect`), then
    one line per item answer with its mode, the debuff-resist items on one line, or "no shop answer"."""
    rows = answers_for_hero_rows(name)
    out = [f"{_name(_find(name, 'hero'))}: answers per effect that works against enemies (items only)"]
    groups = {}
    for row in rows:
        groups.setdefault(row["fact_n"], []).append(row)
    for n in sorted(groups):
        group = groups[n]
        out.append(f"{group[0]['ability_label']} · {group[0]['fact']}")
        out += ["  " + line for line in hero_answer_lines(group)]
    return "\n".join(out)


def hero_answer_lines(group):
    """The answer lines answers_for_hero prints for the rows of one fact (same fact_n), without indent:
    `mode · Item predicate (part) — note (holder cost: ...)`, one debuff-resist line, or "no shop answer"."""
    out = []
    for row in group:
        if row["how"] == NO_SHOP:
            out.append(NO_SHOP)
        elif row["group"] is None:
            cost = f" (holder cost: {'; '.join(row['holder_cost'])})" if row["holder_cost"] else ""
            out.append(f"{row['how']} · {row['answer']} {row['predicate']}"
                       + (f" ({row['part']})" if row["part"] else "")
                       + (f" — {row['note']}" if row["note"] else "") + cost)
    resist = [f"{r['answer']} {_amount({k: r[k] for k in ('magnitude', 'unit') if r[k] is not None})}".strip()
              for r in group if r["group"] == "debuff_resist"]
    if resist:
        out.append("by rule · shorter duration (debuff resist): " + ", ".join(dict.fromkeys(resist)))
    return out


def _modifiers(tool, aid):
    """Match the item's scope to a slot or exact card Scale.Type. No final stat arithmetic."""
    if aid not in slots:
        return
    for r in applications:
        scope = r["q"].get("ability_scope")
        if r["s"] != tool or not scope:
            continue
        if scope == "non_ultimate" and slots[aid]["q"]["is_ultimate"]:
            yield _answer_line("excluded ultimate", r)
            yield f"  {_label(aid)} {_cite(slots[aid])}"
        elif scope in ("all", "non_ultimate"):
            if "cooldown_s" in entities[aid]["props"]:
                yield _answer_line("conditional reset", r)
                yield f"  {_label(aid)} · {_stats(aid)} {_cite(entities[aid])}"
        else:
            stat = entities[r["o"]]["props"]["stat"]
            if stat == "spirit_power":
                stat = "spirit"
            fields = [s for s in relations if s["s"] == aid and s["o"] == "stat:" + stat]
            if fields:
                yield _answer_line("inferred if imbued", r)
                for field in fields:
                    yield "  " + _answer_line("", field)


def interaction(answer, source):
    """Check one proposed response, named ability link or upgrade, in context."""
    tool = _find(answer, "ability", "item")
    sid = _find(source, "ability", "item")
    pair = {tool, sid}
    lines = list(_modifiers(tool, sid))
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
            if fact["q"].get("uncleanseable"):
                matches.append(_answer_line("excluded by no-cleanse flag", r))
            elif eid[7:] in r["q"].get("cannot_activate_while", []):
                matches.append(_answer_line("activation blocked", r))
            elif ("from ultimates" in r.get("except", []) and sid in slots and slots[sid]["q"]["is_ultimate"]):
                matches.append(_answer_line("excluded ultimate", r))
        if matches:
            lines.append(_answer_line("", fact))
            lines.extend("  " + line for line in matches)
    if not lines:
        return f"Unknown interaction between {_label(tool)} and {_label(sid)}. {_cite(entities[tool])} {_cite(entities[sid])}"
    return "\n".join(lines)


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
}
# Items that heal a fixed total: Ability Duration does not lengthen their heal [wiki, Superior Duration notes].
FIXED_TOTAL_HEALS = {"item:healing_rite", "item:healing_nova", "item:rescue_beam"}
HEAL_EFFECTS = {"effect:healing", "effect:health_regen"}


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


def ability_numbers(name, spirit=0.0, tier=0, duration_pct=0.0, cdr_pct=0.0, range_pct=0.0, radius_pct=None,
                    bonus_charges=0, charge_delay_pct=0.0, target_resist_pct=0.0, item_cdr_pct=0.0):
    """An ability's or item's numbers for one state, each with the steps used.

    State: spirit (Spirit Power), tier (ability upgrades owned: 0 base, 1-3, bought in order), duration_pct /
    cdr_pct / range_pct / radius_pct (caster's ability duration, ability cooldown reduction, range, radius;
    radius defaults to range), bonus_charges, charge_delay_pct (faster time between charges), target_resist_pct
    (target's debuff resist), item_cdr_pct (item cooldown reduction, items only). Each percentage stat takes one
    total or a list of sources; a list combines as total = 1 - (1-a)(1-b)... [wiki] for duration, cooldown
    reduction and range; for debuff resist the wiki does not say, so the same formula is used [inferred].

    Applied as: Spirit base + coefficient x SP [wiki]; duration x (1 + total) [inferred]; cooldown x (1 - total)
    [wiki]; ability cooldown reduction does not change time between charges or item cooldowns [wiki]; range and
    radius x (1 + total) [inferred]; target's debuff resist: duration x (1 - resist) [wiki], except where a wiki
    exception says it is not shortened (Static Charge's delay, Knockdown's stun). Ability Duration also lengthens
    item effect durations [wiki], except fixed-total heals (Healing Rite, Healing Nova, Rescue Beam).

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
                     ("item_cooldown", item_cdr_pct)):
        total, sources = _total(raw)
        totals[key] = total
        if len(sources) > 1:
            tag = STEP_TAGS["resist_combine"] if key in ("resist", "charge_cooldown", "radius", "item_cooldown") \
                else STEP_TAGS["combine"]
            combine_steps[key] = dict(step="sources " + " and ".join(f"{v:g}%" for v in sources)
                                      + f" combine as 1 - (1-a)(1-b)... = {total:.4g}%", value=None, tag=tag)
    state = dict(spirit=spirit, tier=tier, duration_pct=duration_pct, cdr_pct=cdr_pct, range_pct=range_pct,
                 radius_pct=radius_pct, bonus_charges=bonus_charges, charge_delay_pct=charge_delay_pct,
                 target_resist_pct=target_resist_pct, item_cdr_pct=item_cdr_pct)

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
            elif s["stat"] != "spirit":
                steps.append(dict(step=f"scales with {s['stat']} x {s['coefficient']:g}: stat not in this state",
                                  value=value, tag="unknown"))
        return value

    props = []
    for t in e.get("timing", []):
        steps, notes = [dict(step="base", value=t["value"], tag="file")], []
        value = t["value"]
        for x in t.get("tiers", []):
            if x["tier"] <= tier:
                value = x["value"]
                steps.append(dict(step=f"T{x['tier']} upgrade", value=value, tag="file"))
        if value == -1:
            props.append(dict(field=t["field"], label=t["label"], value=None, note="no limit (game value -1)",
                              unit="", scales=t["scales"], steps=steps, notes=[]))
            continue
        value = spirit_step(value, t.get("scaling"), steps)
        value = mods(value, t["scales"], steps)
        if t["field"] == "AbilityCooldownBetweenCharge" and totals["cooldown"]:
            notes.append("cooldown reduction does not change the time between charges [wiki]")
        if t.get("type") in ("duration", "cast") and totals["duration"] and "duration" not in t["scales"]:
            notes.append(f"no duration marker in the files: {NO_DURATION_SCALING}")
        unit = "" if t["field"] == "AbilityCharges" or "max_charges" in t["scales"] \
            else "s" if t.get("type") in TIME_UNITS or t["field"] in ("AbilityCooldown", "AbilityCooldownBetweenCharge") \
            else "m" if t.get("type") in ("range", "distance") else ""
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
        enemy_debuff = q["target"] == "enemy" and entities[r["o"]]["props"]["kind"] in ("debuff", "crowd_control")
        current = {"magnitude": q.get("magnitude"), "duration_s": q.get("duration_s"), "scaling": q.get("scaling")}
        reached = []
        for x in q.get("tiers", []):
            if x["tier"] <= tier:
                current.update({k: v for k, v in x.items() if k in ("magnitude", "duration_s")})
                if x.get("duration_note"):
                    current["duration_s"], current["duration_note"] = None, x["duration_note"]
                if x.get("scaling"):
                    current["scaling"] = [s for s in (current["scaling"] or []) if s.get("of") != "magnitude"] \
                        + x["scaling"]
                reached.append(x["tier"])
        start = "base" if not q.get("at_tier") else f"from T{q['at_tier']}"
        if current["magnitude"] is not None:
            steps = [dict(step=start, value=q["magnitude"], tag="file")]
            steps += [dict(step=f"T{x['tier']} upgrade", value=x["magnitude"], tag="file")
                      for x in q.get("tiers", []) if x["tier"] in reached and "magnitude" in x]
            value = spirit_step(current["magnitude"], current["scaling"], steps, "magnitude")
            row["magnitude"] = dict(value=round(value, 3), unit=q.get("unit", ""), steps=steps, notes=[])
        elif q.get("magnitude_note"):
            row["magnitude"] = dict(value=None, note=q["magnitude_note"])
        if current["duration_s"] is not None:
            steps = [dict(step=start, value=q["duration_s"], tag="file")]
            steps += [dict(step=f"T{x['tier']} upgrade", value=x["duration_s"], tag="file")
                      for x in q.get("tiers", []) for t in [x["tier"]] if t in reached and "duration_s" in x]
            notes = []
            value = spirit_step(current["duration_s"], current["scaling"], steps, "duration")
            marker = q.get("duration_scales")
            if is_item:
                if sid in FIXED_TOTAL_HEALS and r["o"] in HEAL_EFFECTS:
                    notes.append("fixed-total heal: Ability Duration does not lengthen it [wiki]")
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
                uptime.append(dict(effect=row["effect"], target=row["target"], duration=d,
                                   cooldown=cooldown["value"], uptime=round(d / cooldown["value"], 3),
                                   tag="inferred", note="duration / cooldown for one cast; ignores cast time, "
                                                        "charges and when the effect is applied"))
    return dict(ability=_label(sid), kind=e["type"], state=state, properties=props, effects=effects, uptime=uptime)


def item_numbers(name, **state):
    """Same as ability_numbers, for an item (cooldown, effect magnitudes and durations)."""
    return ability_numbers(name, **state)

TIME_UNITS = ("duration", "cast", "cooldown", "charge_cooldown")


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
        return f"  {label}: {num['value']:g}{unit} ({path}){extra}"

    for p in res["properties"]:
        lines.append(fmt(p["label"], p))
    for row in res["effects"]:
        for key in ("magnitude", "duration"):
            if key in row:
                lines.append(fmt(f"{row['effect']} → {row['target']} {key}", row[key]))
    for u in res["uptime"]:
        lines.append(f"  uptime {u['effect']} → {u['target']}: {u['duration']:g}s / {u['cooldown']:g}s = "
                     f"{u['uptime']:.0%} [inferred]")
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
