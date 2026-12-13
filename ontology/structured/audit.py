"""Compare the generated interactions with local prose. Nothing here creates facts."""

from collections import Counter, defaultdict
import re


# The prose groups several distinct effects in a single table.
FAMILIES = {
    "Stun": "stun",
    "Silence": "silence",
    "Movement silence": "movement_silence",
    "Disarm": "disarm",
    "Immobilize / root": "root",
    "Sleep": "sleep",
    "Fear": "fear",
    "Hex / transform, petrify, freeze, time stop": "hex petrify freeze time_stop banish",
    "Curse": "curse",
    "Displacement": "knockup knockback pull lift swap drag",
    "Movement slow": "slow",
    "Fire-rate slow": "fire_rate_slow",
    "Damage over time / bleed": "damage_over_time periodic_damage bleed burn",
    "Resist shred": "bullet_resist_shred spirit_resist_shred",
    "Damage-taken amp on target": "damage_amp spirit_damage_amp bullet_damage_amp",
    "Outgoing damage reduction on target": "damage_reduction spirit_damage_reduction weapon_damage_reduction",
    "Buff removal on enemies": "buff",
}


def source_rows(path):
    """Return one check per source in each table row, preserving the original line number."""
    aliases = {"Uppercut": "Exploding Uppercut", "Swap": "Paradoxical Swap"}
    heading = ""
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            heading = line[3:].split(" (")[0]
        if not line.startswith("| ") or not ("| hero ability" in line or "| item (" in line):
            continue
        label, _, owner, detail, *_ = (x.strip() for x in line.strip("|").split("|"))
        names = label.removesuffix(" / toxic mess").split(" / ")
        owners = owner.split(" / ")
        for i, name in enumerate(names):
            tier = re.search(r" T([123])\b", name)
            base = re.split(r" T[123]\b| \(", name)[0]
            key = (owners[i] if len(owners) > 1 else owner, aliases.get(base, base))
            effects = FAMILIES.get(heading, "").split()
            if heading == "Resist shred":
                known = [e for e in effects if e.split("_")[0] in detail.split(",")[0]]
                effects = known or effects
            action, target = ("applies",), "enemy"
            if heading == "Buff removal on enemies":
                action = ("removes", "reduces")
            elif "DisabledStateMask" in line:
                action, target = ("blocks",), "self"
            elif "pull an ally" in line:
                target = "ally"
            yield number, heading, key, action, target, effects, int(tier[1]) if tier else None


def compare(path, names, links):
    """Match on source, effect family, direction, target and any tier named in the row."""
    index = defaultdict(list)
    for i, r in enumerate(links):
        index[names[r["s"]]].append(i)

    checked, missed, matched = set(), [], set()
    checks = 0
    for n, heading, key, actions, target, effects, tier in source_rows(path):
        checks += 1
        checked.add(n)
        found = False
        for i in index[key]:
            r = links[i]
            q = r.get("q", {})
            if (r["p"] in actions and effect(r) in effects and q.get("target") == target
                    and (tier is None or q.get("at_tier") == tier)):
                found = True
                matched.add(i)
        if not found:
            who = " / ".join(filter(None, key))
            level = f" T{tier}" if tier else ""
            missed.append(f"- [L{n}](../mechanics/effects.md#L{n}) {who}{level} — {heading}")

    extra = defaultdict(list)
    for i, r in enumerate(links):
        if i in matched:
            continue
        q = r.get("q", {})
        label = " / ".join(filter(None, names[r["s"]]))
        if q.get("at_tier"):
            label += f" T{q['at_tier']}"
        if q.get("part"):
            label += " " + q["part"]
        extra[r["p"], effect(r), q.get("target", "?")].append(label)

    yield "## Comparison with [effects.md](../mechanics/effects.md)"
    yield ""
    yield (f"Matched {checks - len(missed)} of {checks} sources in {len(checked)} rows after splitting grouped names. "
           "A match needs the same owner, source, effect family, action, target and any explicit tier in "
           "the source name. Pulls and lifts both count under displacement. Values, timing and other "
           "conditions still need review. The prose can also be wrong.")
    yield ""
    yield (f"Compared {len(links)} effect relations and class rules. {len(matched)} have a row. "
           "Ownership, scaling and upgrades fall outside these tables. The summary counts are skipped, "
           "so healing reduction has no source table here.")
    yield ""
    yield f"### Unmatched prose sources ({len(missed)})"
    yield ""
    yield from missed or ["None."]
    yield ""
    yield f"### Relations and rules without a row ({len(links) - len(matched)})"
    yield ""
    yield "Grouped by action, effect or class, and target. Many benefits and defenses have no table."
    yield ""
    for (verb, obj, target), labels in sorted(extra.items()):
        grouped = [f"{k} ×{n}" if n > 1 else k for k, n in sorted(Counter(labels).items())]
        yield f"- **{verb} {obj} ({target})** — " + ", ".join(grouped)
    if not extra:
        yield "None."


# Tooltip words reviewed by hand (2026-12-12) and judged not to be a missing effect relation.
# Key: ability id -> {word: reason}. A word that is not listed here still shows up as a gap.
REVIEWED = {
    "ability:apollo_itani_lo_sahn": {"slow": "slow motion, recorded as time stop"},
    "ability:deadman_danny_chimera_mk1": {"slow": "slows affect Danny while airborne; a weakness, not an effect he applies"},
    "ability:drifter_stalker_s_mark": {"damage_over_time": "recorded as bleed",
                                       "healing": "T3 healing reduction is recorded"},
    "ability:haze_sleep_dagger": {"interrupt": "text says it does not interrupt channels",
                                  "invisibility": "text says it does not break invisibility"},
    "ability:infernus_napalm": {"healing": "T3 healing reduction is recorded"},
    "ability:kelvin_arctic_beam": {"freeze": "flavour for the slow, recorded as slow and fire rate slow"},
    "ability:kelvin_frost_grenade": {"freeze": "flavour; T2 is recorded as stamina regen lock"},
    "ability:kelvin_frozen_shelter": {"freeze": "the wording is about objectives",
                                      "invulnerability": "the wording is about objectives"},
    "ability:lady_geist_soul_exchange": {"swap": "recorded as health swap"},
    "ability:lash_grapple": {"pull": "pulls Lash himself"},
    "ability:mcginnis_mini_turret": {"damage_over_time": "turret DPS is recorded as spirit damage"},
    "ability:mirage_traveler": {w: "the T3 interrupt conditions and the base heal area, recorded as blocks interrupt"
                                for w in ("healing", "root", "silence", "sleep", "stun")},
    "ability:nurse_harrow_wretched_vapors": {"healing": "T2 incoming healing bonus is recorded"},
    "ability:pocket_affliction": {"healing_reduction": "T3 healing block is recorded as blocks healing"},
    "ability:rem_lil_helpers": {"healing": "the healing goes to troopers"},
    "ability:rem_tag_along": {"barrier": "recorded as barrier amp",
                              "stun": "the attached Rem is knocked off by an ultimate stun; a condition"},
    "ability:silver_lycan_curse": {"curse": "the ability's name"},
    "ability:silver_transformed_lycan_curse": {"curse": "the ability's name"},
    "ability:sinclair_rabbit_hex": {"interrupt": "text says it does not interrupt"},
    "ability:venator_consecrating_grenade": {"healing": "healing reduction is recorded"},
    "ability:vindicta_crow_familiar": {"healing": "T1 healing reduction is recorded"},
    "ability:vyper_lethal_venom": {"healing": "T2 healing reduction is recorded",
                                   "petrify": "names the Petrifying Bola exception"},
    "ability:warden_binding_word": {"curse": "wording only"},
    "ability:yamato_crimson_slash": {"slow": "its fire rate slow, which is recorded"},
}


def effect(r):
    if "o_class" in r:
        return r["o_class"]["kind"]
    return r["o"].removeprefix("effect:")


def questions(path, entities, relations, rules):
    """Use examples from this build and explicitly separate lookup from judgement."""
    props = {e["id"]: e["props"] for e in entities}
    answers = {
        1: "Yes for lookup — `hero` / `hero_card` show the kit, scaling, cooldowns, ranges and each upgrade tier. "
           "Damage type per ability is not a separate field.",
        2: "Yes for lookup — `item` / `item_card` show cost, components, upgrades, actives, passives and recorded "
           "effects. Some durations are unknown.",
        3: "No — inventory limits and unlocks are outside this model.",
        4: "No — category investment thresholds are outside this model.",
        5: "No — there is no damage calculation here.",
        6: "No — no general stacking formulas or caps.",
        7: "Partial — `what_applies` lists recorded sources. Missing sources remain unknown.",
        8: "Mostly — `what_answers` / `answers_for_hero` mark each answer confirmed, confirmed (wiki), by rule or "
           "inferred, and show wiki exceptions. Exceptions the wiki does not list remain unknown.",
        9: "Partial — `item` lists stated protections and wiki 'gets through' notes (Metal Skin). Most defensive "
           "items have no recorded bypass list.",
        10: "Partial — `what_applies` gives sources, targets and amounts; the wiki row on Healbane stacking is "
            "recorded. No general stacking formula.",
        11: "Partial — `ability` shows channel times and some interrupt conditions. No complete list by channel.",
        12: "Partial — `hero` identifies ultimate slots, the no-cleanse flag is recorded where the files keep it, "
            "and wiki exceptions (Knockdown's stun) are shown. No universal test for removability.",
        13: "Partial — `answers_for_hero` and `matchup` list the items that answer each effect and on what "
            "evidence. Choosing among them is judgement.",
        14: "Partial — `what_answers` and `item` show options and prices. No team ranking.",
        15: "Partial — `item` shows price. Inventory and the intended build are unknown.",
        16: "No — needs economy rules and match data.",
        17: "No — needs game state and a judgement about timing.",
        18: "No — upgrades do not establish sale patterns.",
        19: "No — needs observed build choices.",
        20: "No — player opinion is separate from mechanics.",
        21: "No — map objectives are out of scope.",
    }
    word = props.get("ability:warden_binding_word", {})
    if word.get("range_m") and word.get("cooldown_s"):
        answers[1] += f" Binding Word has {word['range_m']:g} m range and a {word['cooldown_s']:g} s cooldown."
    for n, item in [(2, "Metal Skin"), (14, "Unstoppable"), (15, "Healbane")]:
        price = props.get("item:" + item.lower().replace(" ", "_"), {}).get("cost")
        if price:
            answers[n] += f" {item} costs {price:,} souls."
    sleep_sources = set()
    for r in relations:
        q = r["q"]
        if r["s"] == "ability:haze_sleep_dagger" and r["p"] == "applies" and r["o"] == "effect:sleep":
            answers[7] += " Haze’s Sleep Dagger applies sleep."
            sleep_sources.add("Haze")
        if r["s"] == "item:unstoppable" and r["p"] == "blocks" and r["o"] == "effect:sleep":
            sleep_sources.add("Unstoppable")
        if r["s"] == "item:metal_skin" and r["p"] == "blocks" and r["o"] == "effect:bullet_damage":
            answers[9] += " Metal Skin blocks bullet damage."
        if r["s"] == "item:healbane" and r["o"] == "effect:healing_reduction" and q.get("target") == "enemy":
            if q.get("magnitude") is not None:
                answers[10] += f" Healbane’s enemy healing reduction is {abs(q['magnitude']):g}{q.get('unit', '')}."
        if r["p"] == "has_ability" and r["o"] == "ability:warden_binding_word":
            answers[12] += f" Warden’s Binding Word occupies slot {q['slot']}."
    if sleep_sources == {"Haze", "Unstoppable"}:
        answers[13] += " An active Unstoppable blocks the sleep from Haze’s Sleep Dagger."
    for r in rules:
        if r["s"] == "item:dispel_magic" and r["p"] == "removes" and r.get("except"):
            answers[8] += " Dispel Magic excludes effects " + ", ".join(r["except"]) + "."

    yield "## [Coach questions](../QUESTIONS.md)"
    yield ""
    yield "| # | Question | What the queries can answer |"
    yield "|---|---|---|"
    text = re.sub(r"\n[ \t]+", " ", path.read_text(encoding="utf-8"))
    for n, question in re.findall(r"^(\d+)\. (.+)$", text, re.M):
        answer = answers.get(int(n), "Unreviewed — new question.")
        yield f"| {n} | {question} | {answer} |"


def report(root, version, entities, relations, rules, mentions, checks):
    by_id = {e["id"]: e for e in entities}
    owners = {r["o"]: by_id[r["s"]]["name"] for r in relations if r["p"] == "has_ability"}
    names = {i: (owners.get(i, ""), e["name"]) for i, e in by_id.items()}
    connected = {x for r in relations for x in (r["s"], r["o"])}
    isolated = sorted(by_id.keys() - connected)
    links = [r for r in relations if r["o"].startswith("effect:")]
    covered = defaultdict(set)
    for r in links:
        covered[r["s"]].add(effect(r))
        if effect(r) == "periodic_damage":
            covered[r["s"]].add("damage_over_time")
    gaps, reviewed = [], []
    for key, words in sorted(mentions.items()):
        missing = words - covered[key]
        notes = REVIEWED.get(key, {})
        open_words = sorted(w for w in missing if w not in notes)
        if open_words:
            gaps.append(f"- {' / '.join(names[key])} — " + ", ".join(open_words))
        done = sorted(w for w in missing if w in notes)
        if done:
            reviewed.append(f"- {' / '.join(names[key])} — " + "; ".join(f"{w}: {notes[w]}" for w in done))

    counts = defaultdict(Counter)
    for r in relations:
        counts[r["p"]][r["tag"]] += 1
        counts["Total"][r["tag"]] += 1
    kinds = Counter(e["type"] for e in entities)
    breakdown = ", ".join(f"{t} × {n}" for t, n in sorted(kinds.items()))
    rows = [
        f"# Interaction audit · build {version}", "",
        f"{len(entities)} entities ({breakdown}), {len(relations)} relations and {len(rules)} general rules.", "",
        "[Interaction questions](#interaction-questions) · [Review decisions](README.md#review-decisions) · "
        "[Six reference cards](#six-reference-cards)", "",
        "| Relation | file | text | inferred | wiki | Total |", "|---|---:|---:|---:|---:|---:|",
    ]
    for p in sorted(counts.keys() - {"Total"}) + ["Total"]:
        c = counts[p]
        rows.append(f"| {p} | {c['file']} | {c['text']} | {c['inferred']} | {c['wiki']} | {c.total()} |")
    confirmed = sum(len(r.get("confirmed", [])) for r in rules)
    excepted = sum(len(r.get("exceptions", [])) for r in rules)
    rows.extend(["", f"Rules carry {confirmed} wiki confirmations and {excepted} wiki exceptions "
                     "(`wiki_facts.json`); they are not counted as relations."])
    rows.extend([
        "", *checks, "",
        f"## Entities with no incoming or outgoing relation ({len(isolated)})", "",
        "Class rules are counted separately. An item may still have stats or a rule.", "",
        ", ".join(f"`{i}`" for i in isolated) or "None.", "",
        f"## Ability tooltip mentions without a matching effect relation ({len(gaps)} abilities)", "",
        "Review candidates only. Text can describe a restriction, immunity or trigger. "
        "Class rules are never expanded into effect relations. The scan looks for words, including "
        "negations and mentions of other targets. For example, Frozen Shelter's freeze and "
        "invulnerability wording concerns objectives. Sleep Dagger says it does not interrupt channels.",
        "", *(gaps or ["None."]), "",
        f"## Tooltip mentions reviewed and judged not to be a missing effect ({len(reviewed)} abilities)", "",
        "From `REVIEWED` in audit.py. Remove an entry if a patch changes the tooltip.", "",
        *(reviewed or ["None."]),
    ])
    for filename, section, args in [
        ("mechanics/effects.md", compare, (names, links + rules)),
        ("QUESTIONS.md", questions, (entities, relations, rules)),
    ]:
        if (root / filename).exists():
            if section is compare and "GENERATED by" in (root / filename).read_text(encoding="utf-8")[:300]:
                # effects.md is now generated from these files (data_tools/build_effects_page.py): comparing
                # them with it would be circular.
                rows.extend(["", "## Comparison with [effects.md](../mechanics/effects.md)", "",
                             "Skipped: effects.md is generated from these files by "
                             "`data_tools/build_effects_page.py`, so the comparison would be circular."])
                continue
            rows.extend(["", *section(root / filename, *args)])
    return "\n".join(rows) + "\n"
