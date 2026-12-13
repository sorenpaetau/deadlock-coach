"""Look up interaction facts. Each public query returns the same text as the CLI."""
import argparse
import json
from pathlib import Path
import re


def _read(name):
    return json.loads(Path(__file__).with_name(name + ".json").read_text(encoding="utf-8"))


entities = {e["id"]: e for e in _read("entities")}
relations = _read("relations")
rules = _read("rules")
slots = {r["o"]: r for r in relations if r["p"] == "has_ability"}
applications = [r for r in relations if r["p"] == "applies"]
defenses = [r for r in relations if r["p"] in ("blocks", "removes", "reduces")]
ALIASES = {"immobilize": "root", "immobilize / root": "root", "movement slow": "slow",
           "antiheal": "healing reduction", "anti-heal": "healing reduction",
           "bullets": "bullet damage", "stealth": "invisibility"}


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
    if "o_class" in r:
        obj = q.get("scope", r["o_class"]["kind"] + "s")
    else:
        obj = _name(r["o"]).lower()
    bits.append(r["p"] + " " + obj)
    extra = " and self" if q.get("also_self") else " or self" if q.get("can_self_cast") else ""
    bits.append("on " + q["target"] + extra)
    if q.get("related_ability"):
        bits.append(f"({_name(q['related_ability'])})")
    if "magnitude" in q:
        unit = q.get("unit", "")
        bits.append(f"{q['magnitude']:g}" + ("" if unit.startswith("%") else " ") + unit)
    if q.get("max_stacks"):
        bits.append(f"up to {q['max_stacks']} stacks")
    if "delay_s" in q:
        bits.append(f"after {q['delay_s']:g}s")
    if "duration_s" in q:
        bits.append(f"for {q['duration_s']:g}s")
    if "extension_s" in q:
        bits.append(f"(+{q['extension_s']:g}s)")
    if "chance_pct" in q:
        bits.append(f"({q['chance_pct']:g}% chance)")
    if r.get("except"):
        bits.append("except " + ", ".join(r["except"]))
    if q.get("uncleanseable"):
        bits.append("(cannot be cleansed)")
    if q.get("condition"):
        bits.append("— " + q["condition"])
    return " ".join(bits)


def _card(eid, *, compact=False):
    e = entities[eid]
    yield f"{_label(eid)} · {_stats(eid)} {_cite(e)}"
    for r in relations + rules:
        if r["s"] == eid and r["p"] != "has_ability":
            if compact and r["p"] == "scales_with" and r["o"] in {
                    "stat:range", "stat:duration", "stat:cooldown", "stat:radius",
                    "stat:max_charges", "stat:charge_cooldown"}:
                continue
            yield f"  {_describe(r)} {_cite(r)}"
        elif r["p"] == "upgrades_into" and r["o"] == eid:
            yield f"  built from {_name(r['s'])} {_cite(r)}"


def _kit(hid):
    return [aid for aid, slot in slots.items() if slot["s"] == hid]


def hero(name):
    hid = _find(name, "hero")
    return "\n".join(line for eid in [hid, *_kit(hid)] for line in _card(eid, compact=True))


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
    return (rule["o_class"]["kind"] == kind or
            kind == "crowd_control" and rule["q"].get("scope") == "negative effects")


def _answers(eid, source=None):
    """Yield (interpretation, evidence). Leave broad rules as class statements."""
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
        yield "", r
    # Linking a separate stat change to a threat is reasoning, not an additional file fact.
    counter = {"healing": "healing_reduction", "bullet_damage": "bullet_resist",
               "spirit_damage": "spirit_resist"}.get(key)
    if counter and not bypass:
        for r in applications:
            if r["o"] == "effect:" + counter and (
                    (r["q"]["target"] == "enemy") == (key == "healing")):
                yield "inferred", r
    for r in rules:
        q = r["q"]
        if not _covers(r, kind):
            continue
        if key in r["except"] or (ultimate and "from ultimates" in r["except"]):
            continue
        if r["p"] == "removes" and (locked or key in q.get("cannot_activate_while", [])):
            continue
        yield "class candidate", r


def _answer_line(mode, r):
    prefix = f"{mode} · " if mode else ""
    return f"{prefix}{_label(r['s'])} {_describe(r)} {_cite(r)}"


def what_answers(effect, source=None):
    """Optionally scope answers to an ability/item that applies the named effect."""
    eid = _find(effect, "effect")
    sid = _find(source, "ability", "item") if source else None
    lines = []
    if sid:
        facts = [r for r in applications if r["s"] == sid and r["o"] == eid]
        if not facts:
            raise ValueError(f"No recorded application of {_name(eid)} by {_label(sid)}. Interaction unknown.")
        lines.extend(f"{_label(sid)} {_describe(r)} {_cite(r)}" for r in facts)
    answers = [_answer_line(mode, r) for mode, r in _answers(eid, sid)]
    return "\n".join(lines + (answers or [_unknown(eid, sid)]))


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
    for fact in applications:
        if fact["s"] != sid or not _threat(fact):
            continue
        eid = fact["o"]
        matches = [_answer_line(mode, r) for mode, r in _answers(eid, sid) if r["s"] == tool]
        for r in defenses + rules:
            if r["s"] != tool or r["p"] != "removes":
                continue
            kind = entities[eid]["props"]["kind"]
            if not (_covers(r, kind) if "o_class" in r else r["o"] == eid):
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
                for mode, row in _answers(r["o"], aid):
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
                    entry = _answer_line(mode, row)
                    responses.setdefault(entry, set()).add(_name(r["o"]).lower())
        for entry, effects in responses.items():
            lines.append(f"  vs {', '.join(sorted(effects))} · {entry}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for fn in (hero, ability, item, effect, what_applies, what_answers, matchup, interaction):
        command = commands.add_parser(fn.__name__)
        command.set_defaults(fn=fn)
        command.add_argument("name")
        if fn is matchup:
            command.add_argument("opponent")
        if fn is interaction:
            command.add_argument("source")
        if fn is what_answers:
            command.add_argument("--source", help="ability or item applying the effect")
        if fn is what_applies:
            command.add_argument("--target", choices=["self", "enemy", "ally"])
    args = vars(parser.parse_args())
    fn = args.pop("fn")
    name = args.pop("name")
    try:
        print(fn(name, *args.values()))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
