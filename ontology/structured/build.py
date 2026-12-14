"""Build the interaction index from a local deadlock-data/data directory."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

if __package__:
    from . import ability_effects, item_effects, audit, upgrade_ops
else:
    # run by path (test_interactions.py does): the repo root, for the game package
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    import ability_effects, item_effects, audit, upgrade_ops
from game import catalog  # noqa: E402
from game import text as T  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data/deadlock-data/data"

# Only explicit innate properties become relations automatically. Free-text
# patterns flag things to inspect, never facts. Reviewed mappings are in the two
# *_effects modules, keyed by the individual ability or item.
INNATE = {
    "BulletResist": ("reduces", "bullet_damage"),
    "TechResist": ("reduces", "spirit_damage"),
    "MeleeResistPercent": ("reduces", "melee_damage"),
    "BulletLifestealPercent": ("applies", "bullet_lifesteal"),
    "AbilityLifestealPercentHero": ("applies", "spirit_lifesteal"),
    "AbilityLifestealPercentHeroPassive": ("applies", "spirit_lifesteal"),
}
MENTIONS = {
    "stun": r"stun(?:s|ned|ning)?", "sleep": r"sleep(?:s|ing)?|asleep|slept",
    "silence": r"silenc(?:e[ds]?|ing)", "disarm": r"disarm(?:s|ed|ing)?",
    "root": r"immobiliz\w*|root(?:s|ed|ing)?", "fear": r"fear(?:s|ed)?",
    "slow": r"slow(?:s|ed|ing)?|-\d+% move speed",
    "fire_rate_slow": r"(?:reduced |-\d+% )fire rate", "curse": r"curse[ds]?",
    "healing_reduction": r"(?:reduc\w*|prevent\w*) (?:all |incoming )?healing",
    "barrier": r"barriers?", "healing": r"heal(?:s|ed|ing)?",
    "bleed": r"bleed(?:s|ing)?", "damage_over_time": r"damage over time",
    "pull": r"pull(?:s|ed|ing)?", "knockback": r"knock(?:s|ed)? ?back",
    "knockup": r"knock(?:s|ed)? ?up", "swap": r"swap(?:s|ped|ping)?",
    "freeze": r"freez\w*|frozen", "petrify": r"petrif\w*", "hex": r"hex(?:es|ed)?",
    "invisibility": r"invisib\w*", "invulnerability": r"invulnerab\w*",
    "unstoppable": r"unstoppable", "interrupt": r"interrupt(?:s|ed|ing)?",
}
# Groups are interpretations of the cited examples. A hit or a heal is
# an event, never a status that can be purged after it happens.
KINDS = {
    "crowd_control": """stun silence movement_silence disarm root sleep fear hex petrify
        freeze time_stop curse knockup knockback pull lift swap chain stamina_lock
        stamina_regen_lock item_lock banish tether""",
    "debuff": """slow fire_rate_slow damage_over_time bleed healing_reduction
        bullet_resist_shred spirit_resist_shred melee_resist_shred damage_amp
        damage_reduction spirit_damage_reduction weapon_damage_reduction
        spirit_power_reduction dash_reduction reveal shooting_penalty fixation_stacks
        max_health_steal static_charge delayed_stun attached_bomb vision_reduction accuracy_reduction action_slow""",
    "buff": """barrier lifesteal bullet_lifesteal spirit_lifesteal melee_lifesteal
        move_speed fire_rate bullet_resist spirit_resist invulnerability death_immunity
        weapon_damage spirit_power healing_amp melee_damage_bonus unstoppable
        untargetable spirit_damage_amp outgoing_damage_amp bullet_evasion invisibility
        damage_deferral self_cast_redirect item_range item_duration barrier_amp
        ability_duration ability_range ability_radius cooldown_reduction
        ability_charges charge_cooldown_reduction item_cooldown_reduction
        damage_resist max_health bullet_deflect damage_cap incoming_healing_amp action_speed melee_resist""",
    "event": """bullet_damage spirit_damage melee_damage healing interrupt cooldown_reset
        chain_lightning stamina_loss bullet_on_hit health_swap charge_restore
        ultimate_copy early_detonation extra_bounce extra_projectiles ability_trigger periodic_damage teleport
        execute""",
}
KIND = {slug: kind for kind, slugs in KINDS.items() for slug in slugs.split()}
STATS = {
    "slow": "move_speed", "fire_rate_slow": "fire_rate", "healing_reduction": "incoming_healing",
    "healing_amp": "healing", "damage_amp": "damage_taken", "damage_reduction": "damage_dealt",
    "spirit_damage_amp": "spirit_damage_dealt", "outgoing_damage_amp": "damage_dealt",
    "dash_reduction": "dash_distance", "melee_damage_bonus": "melee_damage",
    "stamina_loss": "stamina", "max_health_steal": "max_health",
    "barrier_amp": "barrier_effectiveness", "item_range": "item_range", "item_duration": "item_duration",
    "ability_duration": "duration", "ability_range": "range", "ability_radius": "radius",
    "cooldown_reduction": "cooldown", "ability_charges": "max_charges",
    "charge_cooldown_reduction": "charge_cooldown", "item_cooldown_reduction": "item_cooldown",
    "spirit_power_reduction": "spirit_power", "shooting_penalty": "move_speed",
    "weapon_damage_reduction": "weapon_damage", "spirit_damage_reduction": "spirit_damage",
    "accuracy_reduction": "accuracy", "bullet_evasion": "bullet_evasion", "vision_reduction": "vision",
    "damage_resist": "damage_taken", "max_health": "max_health", "incoming_healing_amp": "incoming_healing",
    "action_speed": "action_speed", "action_slow": "action_speed", "damage_cap": "damage_taken",
}
# A purge cannot take back a displacement that has already happened. Removal
# rules skip these; immunity ("blocks") and duration rules still apply.
INSTANT = {"knockback", "knockup", "pull", "swap"}
# In-game wording treats crowd control as debuffs: Divine Barrier removes
# "all non-stun debuffs", so a stun is a debuff. A debuff rule therefore covers
# both kinds unless its text narrows it. Buff rules cover buffs only.
COVERS = {"debuff": ["debuff", "crowd_control"], "buff": ["buff"]}
WIKI = HERE / "wiki_facts.json"
for stat in ("bullet_resist spirit_resist melee_resist move_speed fire_rate spirit_power "
             "weapon_damage lifesteal spirit_lifesteal bullet_lifesteal melee_lifesteal evasion").split():
    STATS[stat] = stat
    if stat.endswith("_resist"):
        STATS[stat + "_shred"] = stat

HEADERS = {"AbilityCooldown": "cooldown_s", "AbilityCastRange": "range_m",
           "AbilityDuration": "duration_s", "AbilityChannelTime": "channel_s",
           "AbilityCharges": "charges", "Radius": "radius_m",
           "AbilityCooldownBetweenCharge": "charge_delay_s", "AbilityCastDelay": "cast_delay_s"}
# Scale types in ability-data that mark a property as changed by timer and reach modifiers
# (Duration Extender, cooldown reduction, Extra Charge, Mystic Expansion ...).
TIMER_SCALES = ("duration", "cooldown", "charge_cooldown", "max_charges", "range", "radius")
# Card display types that are times.
TIME_TYPES = ("duration", "cast", "cooldown", "charge_cooldown")
# Why a magnitude or duration is blank, for whole classes of effect. A reviewed row can state its own
# reason (`duration_note` / `magnitude_note` in the *_effects modules), which wins.
INSTANT_NOTE = "instant"
SLOTS = {"Armor": "vitality", "Tech": "spirit", "Weapon": "weapon"}


# Distances that decide whether an effect applies (isolation, "allies within", close/long range, leash,
# reveal). Field -> (label, words in a row's condition that this distance belongs to). Found by scanning
# ability-data and item-data for range/radius/distance fields of shop items and hero abilities
# (2026-12-13, logs/2026-12-13_tools_gaps.md); pure geometry (ground-aura spacing, hit radii, cast range)
# is left out.
CONDITION_RANGES = {
    "IsolationRange": ("isolated = no other enemy hero within", r"isolat"),
    "SpottedRadius": ("revealed by enemies within", r"invis|stealth|spotted|reveal|smoke|shadow"),
    "FullInvisDistance": ("fully invisible beyond", r"invis|stealth|smoke|shadow"),
    "TetherBreakRange": ("tether breaks beyond", r"tether|break|bound|leash"),
    "AllyRadius": ("allies within", r"all(y|ies)"),
    "MaxAmpDistance": ("amp maximum at a charge distance of", r"amp|distance|charge"),
    "ExpireDistance": ("piece expires when Graves is farther than", r"expire|piece|distance"),
    "AuraRadius": ("aura radius", r"aura|within|around|nearby|enem|all(y|ies)"),
    "FlameAuraRadius": ("aura radius", r"aura|within|around|nearby|enem|fire|flame"),
    "TetherRadius": ("tether radius", r"tether|bound|leash|web"),
    "LeashRadius": ("stays within", r"leash|follow"),
    "NearbyHeroKillDistance": ("hero kill counts within", r"kill|death"),
    "RopeSnapDistance": ("chain snaps beyond", r"tether|snap|break|strain|line of sight"),
    "RopeSnapNoLOSDuration": None,      # seconds, printed with RopeSnapDistance below
    "EscapeRange": ("escape range: the effect ends if the target gets farther than", r"escape|range|leave|bound"),
    "DistanceToMaxTime": ("maximum at a swap distance of", r"distance|swap|time"),
    "MinRange": None,
    "HealRadius": ("allies within", r"heal|all(y|ies)"),
    "ShareWithFriendsRadius": ("allies within", r"all(y|ies)|share|friend"),
    "AllyDistance": ("allies within", r"all(y|ies)|nearby|bring"),
    "RangeForBonusDamage": ("bonus damage within", r"close|range|bonus"),
    "DrifterNearbyRangeCheck": ("Drifter within", r"drifter|nearby|reveal"),
    "ProcMaxRange": ("proc within", r"proc|range|within"),
    "CloseRangeBonusDamageRange": ("close range = target within", r"close|range|within"),
    "LongRangeBonusWeaponPowerMinRange": ("long range = target farther than", r"long|range|far"),
    "ActiveRadius": ("allies within", r"all(y|ies)|aura|within"),
    "DamagePulseRadius": ("pulse hits enemies within", r"pulse|enem|within|around"),
    "ProcRadius": ("proc hits enemies within", r"proc|within|enem"),
    "DebuffRadius": ("debuff reaches enemies within", r"debuff|within|enem"),
}


def range_conditions(raw, card_ups=()):
    """[{field, label, m, tiers}] for the distance conditions in one ability's or item's data [file]."""
    def metres(v):
        v = v["Value"] if isinstance(v, dict) else v
        try:
            return float(str(v).removesuffix("m"))
        except ValueError:
            return None
    out = []
    for field, spec in CONDITION_RANGES.items():
        if not spec or field not in raw:
            continue
        m = metres(raw[field])
        if m is None or m < 1 or m >= 999:      # sub-metre hit shapes and "no limit" sentinels
            continue
        row = {"field": field, "label": spec[0], "m": m}
        if field == "RopeSnapDistance" and raw.get("RopeSnapNoLOSDuration") is not None:
            row["after"] = f"or after {metres(raw['RopeSnapNoLOSDuration']):g}s out of line of sight"
        # Upgrades add or multiply as their entry says (upgrade_ops): Medicinal Specter T3 is +3 m.
        tiers = [{"tier": i + 1, "m": round(upgrade_ops.value_at(raw[field], card_ups, field, i + 1)[0], 3)}
                 for i, u in enumerate(card_ups or []) if isinstance(u, dict) and field in u]
        if tiers:
            row["tiers"] = tiers
        out.append(row)
    return out


def range_text(rows):
    def one(r):
        t = "".join(f", T{x['tier']} {x['m']:g} m" for x in r.get("tiers", []))
        return f"{r['label']} {r['m']:g} m{t}" + (f" {r['after']}" if r.get("after") else "")
    return "; ".join(one(r) for r in rows)


def slug(text):
    return T.slug(text, "_")


def sections(card):
    for key, part in card.items():
        if key.startswith("Info") and part:
            yield key, part


def properties(section):
    main = section.get("Main") or []
    if isinstance(main, dict):
        main = main.get("Props") or []
    return main + (section.get("Alt") or [])


def innate_stat(prop, loc):
    key, value = prop["Key"], prop["Value"]
    name = slug(loc.get(key + "_label") or re.sub(r"([a-z])([A-Z])", r"\1 \2", key))
    suffix = {"%": "_pct", "s": "_s"}.get(loc.get(key + "_postfix"), "")
    if isinstance(value, str) and value.endswith("m"):
        value, suffix = float(value[:-1]), "_mps" if "Speed" in key else "_m"
    if "Regen" in key:
        suffix = "_per_s"
    return name + suffix, value


def clean(text, loc):
    text = re.sub(r"<br\s*/?>", ". ", text or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\{g:citadel_inline_attribute:'([^']+)'\}",
                  lambda m: loc.get("InlineAttribute_" + m[1], m[1]), text)
    text = re.sub(r"\{g:citadel_binding:'([^']+)'\}", r"[\1]", text)
    text = re.sub(r"\{s:([^}]+)\}", r"\1", text)
    return " ".join(text.split())


def upgrade_rows(card, loc, src):
    """Each upgrade tier as field deltas from the card, plus its tooltip line when one exists.

    Deltas add to the base value. Labels come from the card's own property names or
    english.json `<Field>_label`; a field with neither keeps its key.
    """
    names = {}
    for _, sec in sections(card):
        for prop in properties(sec):
            if prop.get("Name"):
                names.setdefault(prop["Key"], prop["Name"])
    for key, header in (card.get("Headers") or {}).items():
        if header.get("Name"):
            names.setdefault(key, header["Name"])
    rows = []
    for i, up in enumerate(card.get("Upgrades") or []):
        changes = []
        for field, value in up.items():
            if field == "DescKey":
                continue
            change = {"field": field, "label": names.get(field) or loc.get(field + "_label") or field}
            # `op` "multiply" when the entry multiplies instead of adding; the scale keeps its own op (x0 too).
            change.update(upgrade_ops.describe(value))
            unit = loc.get(field + "_postfix")
            if unit:
                change["unit"] = unit.strip()
            changes.append(change)
        row = {"tier": i + 1, "changes": changes, "src": f"{src}.Upgrades.{i}"}
        if up.get("DescKey") and loc.get(up["DescKey"]):
            row["text"] = clean(loc[up["DescKey"]], loc)
            row["src"] += " + localizations/english.json#" + up["DescKey"]
        rows.append(row)
    return rows


def timing_rows(card, data, src, loc=None):
    """Every time, charge, range or radius property the card shows, with the modifier scales ability-data
    gives it and its value at each upgrade tier that changes it (deltas add to the base).

    `scales` lists the TIMER_SCALES types on the property: "duration" means the game marks it as extended by
    ability-duration modifiers; an empty list means the files give it no such marker."""
    ups = card.get("Upgrades") or []
    seen, rows = set(), []
    loc = loc or {}

    def number(val):
        val = val.get("Value") if isinstance(val, dict) else val
        if isinstance(val, str):
            val = float(re.sub(r"[^\d.\-]", "", val) or 0)
        return val

    fields = [(k, h, "Headers") for k, h in (card.get("Headers") or {}).items()]
    for part, sec in sections(card):
        fields += [(p["Key"], p, part) for p in properties(sec)]
    # A header timer that only an upgrade adds (Vyper's Slither T3 "AbilityCooldown": 8 with its barrier on
    # slide): base 0, value from the tier on.
    have = {f for f, _, _ in fields}
    for up in ups:
        for field in up:
            if field in HEADERS and field not in have:
                have.add(field)
                fields.append((field, {"Name": field.replace("Ability", ""), "Value": 0}, "Upgrades"))
    for field, prop, part in fields:
        if field in seen or prop.get("Hidden"):
            continue
        raw = data.get(field, prop)
        scales = raw.get("Scale") if isinstance(raw, dict) else None
        scales = scales if isinstance(scales, list) else [scales] if scales else []
        # A marker whose Scale.Value is 0 is switched off: Card Trick's cooldown, Lil Helpers' cast range and
        # Naptime's channel carry the type with value 0 and do not respond to the item stat [file].
        types = sorted({s.get("Type") for s in scales if s.get("Value")} & set(TIMER_SCALES))
        off = sorted({s.get("Type") for s in scales if not s.get("Value")} & set(TIMER_SCALES))
        if not types and not off and prop.get("Type") not in TIME_TYPES and field not in HEADERS:
            continue
        base = number(prop.get("Value"))
        if not isinstance(base, (int, float)):
            continue
        tiers, value = [], base
        for i, up in enumerate(ups):
            if field in up and isinstance(number(up[field]), (int, float)):
                value, _ = upgrade_ops.apply(value, {}, up[field])
                value = round(value, 4)
                tiers.append({"tier": i + 1, "value": value})
                if value == -1:  # the game's "no limit" (Kudzu Connection T3: "Ability is always active")
                    tiers[-1]["note"] = "no limit (game value -1)"
        if base in (-1, None) or (not base and not tiers):
            continue
        seen.add(field)
        row = {"field": field, "label": prop.get("Name") or field, "value": base, "scales": types,
               "src": f"{src}.{part}"}
        if off:
            row["scales_off"] = off
        # The unit the game prints after the number (english.json `<Field>_postfix`): "s", "%", "m" ...
        postfix = (loc.get(field + "_postfix") or "").strip()
        if postfix:
            row["unit"] = postfix
        other = {s.get("Type"): s.get("Value") for s in scales
                 if s.get("Type") not in TIMER_SCALES and s.get("Value")}
        if other:
            row["scaling"] = [{"stat": k, "coefficient": v} for k, v in sorted(other.items())]
        if prop.get("Type"):
            row["type"] = prop["Type"]
        if tiers:
            row["tiers"] = tiers
        rows.append(row)
    return rows


def upgrade_scaling(card, field, stype, base, coefficient):
    """Upgrade tiers that change a scaled field's base or its coefficient, cumulative, with the operation each
    entry gives (upgrade_ops): add by default, multiply where the entry or its Scale says `Multiply` [file]. An
    additive `Scale` is a delta on the coefficient (Siphon Life T3 "improved Spirit scaling": 0.6 base, +0.12)
    [inferred from the tooltip wording]."""
    rows = []
    if not isinstance(base, (int, float)):
        return rows
    coeffs = {stype: coefficient}
    for i, up in enumerate(card.get("Upgrades") or []):
        val = up.get(field)
        if val is None:
            continue
        if isinstance(val, dict):
            val = {**val, "Scale": [s for s in upgrade_ops.scales(val) if s.get("Type") == stype]}
        base, coeffs = upgrade_ops.apply(base, coeffs, val)
        base = round(base, 4)
        coeffs = {stype: round(coeffs[stype], 6)}
        rows.append({"tier": i + 1, "base": base, "coefficient": coeffs[stype]})
    return rows


# Ability damage lines (2026-12-13, logs/2026-12-13_tools_gaps.md). The same selection as calc/deadlock_calc.py
# (ability_props + the damage filter in ability_numbers): every card field whose display type is tech_damage, that
# is not a percentage, a duration or a Spirit Power grant. test_interactions checks that both pick the same fields
# and agree on the numbers. tech_damage is the game's Spirit damage icon [file], so the effect is spirit damage.
DAMAGE_BLOCKS = ("Headers", "Duration", "Range", "Damage", "Debuff", "Health", "Cooldown", "Cast", "Buff", "Other")
NOT_A_HIT = re.compile(r"Duration|SpiritPower|TechPower|SpiritBonus")
TIMER_FIELDS = {"AbilityCooldown", "AbilityCharges", "AbilityCooldownBetweenCharge", "AbilityCastRange",
                "AbilityDuration", "AbilityCastDelay", "AbilityChannelTime"}
# A damage line that only counts against a target in some health state: the condition, filled from the card's own
# fields ({Field} = its base value, with later tiers that change it) [file + text: the ability's tooltip says when].
DAMAGE_CONDITIONS = {
    ("hero_hornet", "4", "LowHealthEnemyDamageBonus"): "bonus, only against heroes below {LowHealthEnemyThresholdPct}% health",
    ("hero_fencer", "4", "DelayedDamage"): "+{BonusDamagePercent}% against heroes below {LowHealthEnemyThresholdPct}% health",
    ("hero_deadpack", "4", "Damage"): "on impact; +{BonusDamagePercent}% against heroes below {LowHealthEnemyThresholdPct}% health",
    ("hero_deadpack", "4", "DamagePerMeter"): "while falling; +{BonusDamagePercent}% against heroes below {LowHealthEnemyThresholdPct}% health",
    ("hero_viper", "2", "VenomMinDamage"): "when the target is at full health; rises with its missing health",
    ("hero_viper", "2", "VenomMaxDamage"): "when the target is at or below {VenomMaxDamageHealthPercentage}% health",
}


def card_fields(card):
    """{field: (prop, block)} in the calculator's order: Info blocks (Main props, then Alt), then DAMAGE_BLOCKS.
    The first occurrence of a field wins, as in calc ability_props."""
    out = {}
    for ik in sorted(k for k in card if k.startswith("Info")):
        sec = card[ik] or {}
        for p in properties(sec):
            k = p.get("Key") if isinstance(p, dict) else None
            if k and k not in out and upgrade_ops.number(p.get("Value")) is not None:
                out[k] = (p, ik)
    for b in DAMAGE_BLOCKS:
        for k, p in (card.get(b) or {}).items():
            if k and k not in out and isinstance(p, dict) and upgrade_ops.number(p.get("Value")) is not None:
                out[k] = (p, b)
    return out


# Card display types that are a hit of damage, and the damage type each is [file: ability-cards.json Props Type].
DAMAGE_CARD_TYPES = {"tech_damage": "spirit", "bullet_damage": "bullet", "melee_damage": "melee"}
# Scale types that change an ability's damage other than Spirit Power, boons and timers [file: Scale.Type]:
# weapon_damage_increase / weapon_damage = the game's Weapon Damage % modifier, melee / heavy_melee = the hero's
# melee damage, weapon_power = Kinetic Carbine's base-weapon-damage scaling [wiki].
# ability-data BehaviourBits about channels and interrupts, kept on the ability entity (prefix 'Behavior' dropped)
CHANNEL_BITS = ("Channelled", "CannotCancelDuringChannel", "NotSilencable", "CooldownOnChannelEnd",
                "RefundHalfCooldownOnChannelInterrupt", "RefundFullCooldownOnChannelInterrupt", "HoldsAtMaxChannel")
GUN_BUFF_KEY = re.compile(r"(Bonus)?(Weapon|Bullet)Damage(Bonus)?")
OTHER_DAMAGE_SCALES = ("weapon_damage_increase", "weapon_damage", "weapon_power", "melee", "heavy_melee")


def damage_rows(hk, slot, card, loc):
    """Every damage line of an ability card: field, label, unit, at_tier (first tier where it is non-zero), base and
    Spirit coefficient at that tier, later tiers (cumulative, upgrade_ops), per-boon coefficient, block."""
    fields = card_fields(card)
    ups = card.get("Upgrades") or []
    rows = []

    def cond_text(template):
        def fill(m):
            f = m.group(1)
            p = fields.get(f, ({}, None))[0]
            base = upgrade_ops.number(p.get("Value"))
            later, value = [], base
            for i, up in enumerate(ups):
                if f in up:
                    value, _ = upgrade_ops.apply(value, {}, up[f])
                    later.append(f"T{i + 1} {value:g}")
            return f"{base:g}" + (f" [{', '.join(later)}]" if later else "")
        return re.sub(r"\{(\w+)\}", fill, template)

    for field, (prop, block) in fields.items():
        dtype = DAMAGE_CARD_TYPES.get(prop.get("Type"))
        if field in TIMER_FIELDS or not dtype or field.endswith("Percent") \
                or (loc.get(field + "_postfix") or "").strip() == "%" or NOT_A_HIT.search(field):
            continue
        if dtype == "bullet" and GUN_BUFF_KEY.fullmatch(field) and not any(
                s.get("Type") in OTHER_DAMAGE_SCALES and upgrade_ops.number(s.get("Value"))
                for s in upgrade_ops.scales(prop)):
            continue   # a bonus on the hero's own bullets (Lash Grapple, Haze Bullet Dance), not an ability hit
        value = upgrade_ops.number(prop.get("Value"))
        keep = ("spirit",) + OTHER_DAMAGE_SCALES
        coeffs = {t: 0.0 for t in keep}
        for sc in upgrade_ops.scales(prop):
            if sc.get("Type") in keep:
                coeffs[sc["Type"]] += upgrade_ops.number(sc.get("Value")) or 0
        per_boon = sum(upgrade_ops.number(s.get("Value")) or 0 for s in upgrade_ops.scales(prop)
                       if s.get("Type") == "power_increase")

        def key(v, c):
            return (round(v or 0, 4), round(c.get("spirit", 0), 6),
                    tuple((t, round(c.get(t, 0), 6)) for t in OTHER_DAMAGE_SCALES if c.get(t)))
        states = [key(value, coeffs)]
        mult = {}
        for i, up in enumerate(ups):
            if field in up and isinstance(up[field], dict) and up[field].get("Multiply"):
                mult[i + 1] = upgrade_ops.number(up[field])
            if field in up:
                entry = up[field]
                if isinstance(entry, dict):
                    entry = {**entry, "Scale": [s for s in upgrade_ops.scales(entry) if s.get("Type") in keep]}
                value, coeffs = upgrade_ops.apply(value, coeffs, entry)
            states.append(key(value, coeffs))
        first = next((t for t, (v, k, o) in enumerate(states) if v or k or o), None)
        if first is None:
            continue
        upper = field.upper()
        per_s = upper.endswith("DPS") or "PerSecond" in field
        unit = (f"{dtype} DPS" if per_s else f"{dtype} damage per m fallen" if "PerMeter" in field
                else f"{dtype} damage per bullet" if "PerBullet" in field else f"{dtype} damage per stack"
                if "PerStack" in field else f"{dtype} damage")
        label = (loc.get(field + "_label") or prop.get("Name") or field).strip()
        row = {"field": field, "label": label, "unit": unit, "dtype": dtype, "at_tier": first,
               "base": states[first][0], "coefficient": states[first][1], "per_second": per_s, "block": block,
               "tiers": []}
        for t in range(first + 1, len(states)):
            if states[t] != states[t - 1]:
                row["tiers"].append({"tier": t, "base": states[t][0], "coefficient": states[t][1],
                                     **({"other_scaling": list(states[t][2])} if states[t][2] != states[t - 1][2]
                                        else {}),
                                     **({"multiply": mult[t]} if t in mult else {})})
        if per_boon:
            row["per_boon"] = per_boon
        other = list(states[first][2]) + [(s.get("Type"), upgrade_ops.number(s.get("Value")))
                                          for s in upgrade_ops.scales(prop)
                                          if s.get("Type") not in ("spirit", "power_increase") + OTHER_DAMAGE_SCALES
                                          + TIMER_SCALES and upgrade_ops.number(s.get("Value"))]
        if other:
            row["other_scaling"] = other
        if (hk, slot, field) in DAMAGE_CONDITIONS:
            row["condition"] = cond_text(DAMAGE_CONDITIONS[(hk, slot, field)])
        rows.append(row)
    return rows


# Damage that is a share of the target's health (2026-12-13): the calculator skips % fields, so these were only
# "other card stats". Card display type gives the damage type [file]; a field that is 0 at every tier is skipped.
HEALTH_DAMAGE = re.compile(r"(Current|Missing)Health\w*(Damage|Percent)")
HEALTH_DAMAGE_TYPES = {"tech_damage": "spirit_damage", "bullet_damage": "bullet_damage", "melee_damage": "melee_damage"}


def health_damage_rows(card, loc):
    fields = card_fields(card)
    ups = card.get("Upgrades") or []
    rows = []
    for field, (prop, block) in fields.items():
        m = HEALTH_DAMAGE.search(field)
        if not m or prop.get("Type") not in HEALTH_DAMAGE_TYPES:
            continue
        value = upgrade_ops.number(prop.get("Value"))
        coeffs = {"spirit": sum(upgrade_ops.number(x.get("Value")) or 0 for x in upgrade_ops.scales(prop)
                                if x.get("Type") == "spirit")}
        states = [(value, coeffs["spirit"])]
        for up in ups:
            if field in up:
                value, coeffs = upgrade_ops.apply(value, coeffs, up[field])
            states.append((round(value, 4), round(coeffs.get("spirit", 0), 6)))
        first = next((t for t, (v, k) in enumerate(states) if v or k), None)
        if first is None:
            continue
        label = (loc.get(field + "_label") or prop.get("Name") or field).strip()

        def sc(k):
            return {"scaling": [{"of": "magnitude", "stat": "spirit", "coefficient": k}]} if k else {}
        tiers = []
        for t in range(first + 1, len(states)):
            if states[t] != states[t - 1]:
                tiers.append({"tier": t, "magnitude": states[t][0],
                              **(sc(states[t][1]) if states[t][1] != states[t - 1][1] else {})})
        rows.append({"field": field, "label": label, "effect": HEALTH_DAMAGE_TYPES[prop["Type"]], "block": block,
                     "unit": f"% of the target's {m.group(1).lower()} health", "at_tier": first,
                     "base": states[first][0], "scaling": sc(states[first][1]), "tiers": tiers})
    return rows


SUMMARY_CAP = 160


def summary(keys, loc, values):
    """A short plain-language line from in-game description text: markup stripped, `{s:Field}` filled from
    the entry's own values where they exist, the first sentence (two when the first is short), at most
    SUMMARY_CAP characters. Returns {"text", "tag": "text", "src"} or None when no key has text."""
    keys = [k for k in dict.fromkeys(k.lstrip("#") for k in keys if k) if loc.get(k)]
    if not keys:
        return None

    def fill(m):
        value = values.get(m[1])
        if isinstance(value, dict):
            value = value.get("Value")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return f"{abs(value):g}" if m.string[max(0, m.start() - 1)] in "+-" else f"{value:g}"
        return value if isinstance(value, str) else m[1]

    parts = []
    for key in keys:
        text = re.sub(r"\{s:([^}]+)\}", fill, loc[key])
        text = re.sub(r"<br\s*/?>", " \n ", text)
        text = re.sub(r"\{g:citadel_inline_attribute:'([^']+)'\}",
                      lambda m: loc.get("InlineAttribute_" + m[1], m[1]), text)
        text = re.sub(r"\{g:citadel_binding:'([^']+)'\}", r"[\1]", text)
        text = re.sub(r"<[^>]+>", "", text)
        # A line break ends a sentence; a label line ("Active:") joins the next one.
        text = re.sub(r"(?<![.!?:])\s*\n", ".", text)
        parts.append(" ".join(text.replace("\n", " ").split()))
    text = " ".join(p for p in parts if p)
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip(" .")]
    if not sentences:
        return None
    out = sentences[0]
    if len(out) < 90 and len(sentences) > 1 and len(out) + 1 + len(sentences[1]) <= SUMMARY_CAP:
        out += " " + sentences[1]
    if len(out) > SUMMARY_CAP:
        out = out[:SUMMARY_CAP - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    used = keys[:1] if len(out.rstrip("…")) <= len(parts[0]) else keys
    return {"text": out, "tag": "text", "src": " + ".join("localizations/english.json#" + k for k in used)}


def tooltip_mentions(card, loc):
    key = card["Key"]
    keys = {k for k in loc if k.startswith(key + "_desc") and not k.endswith("_old")}
    keys.update(sec.get("DescKey") for _, sec in sections(card))
    keys.update(up.get("DescKey") for up in card.get("Upgrades", []))
    text = clean(" ".join(loc.get(k, "") for k in sorted(keys - {None})), loc)
    return {effect for effect, pattern in MENTIONS.items()
            if re.search(rf"\b(?:{pattern})\b", text, re.I)}


WIKI_PREDICATES = {"applies", "removes", "blocks", "reduces", "does_not_block", "ignores",
                   "triggered_by", "not_triggered_by", "stacks_with"}


def merge_wiki(path, entities, relations, rules):
    """Merge hand-kept facts from the wiki (see wiki_facts.json and mechanics/wiki_lookups.md).

    A row that names a `rule` attaches to that rule's `confirmed` list (or `exceptions`
    when `exception` is true) instead of becoming a relation, so the rule stays one record.
    Other rows become relations tagged `wiki`. Wiki-only rules go in `rules`.
    """
    if not path.exists():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in rules}

    def check(eid):
        if eid.startswith("effect:") and eid[7:] in KIND:
            return
        if eid not in entities:
            raise KeyError(f"{path.name}: unknown id {eid}")

    for r in data.get("rules", []):
        check(r["s"])
        if r["id"] in by_id:
            raise ValueError(f"{path.name}: duplicate rule {r['id']}")
        q = dict(r["q"])
        if r["s"].startswith("ability:"):
            q.setdefault("at_tier", 0)
        rule = {"id": r["id"], "s": r["s"], "p": r["p"],
                "o_class": {"type": "effect", "kind": r["kind"], "covers": list(r.get("covers") or COVERS[r["kind"]])},
                "q": q, "except": list(r.get("except", [])), "tag": "wiki", "src": r["src"],
                "confirmed": [], "exceptions": []}
        rules.append(rule)
        by_id[rule["id"]] = rule
    for row in data["rows"]:
        check(row["s"])
        if "o" in row:
            check(row["o"])
        if "effect" in row:
            check(row["effect"])
            if not row["effect"].startswith("effect:"):
                raise ValueError(f"{path.name}: effect scope must be an effect id, got {row['effect']}")
        if "rule" in row:
            target = by_id[row["rule"]]
            if target["s"] != row["s"]:
                raise ValueError(f"{path.name}: {row['rule']} belongs to {target['s']}, not {row['s']}")
            entry = {k: row[k] for k in ("o", "effect", "at_tier", "scope", "note") if k in row}
            entry.update(tag="wiki", src=row["src"])
            target["exceptions" if row.get("exception") else "confirmed"].append(entry)
            continue
        if row["p"] not in WIKI_PREDICATES:
            raise ValueError(f"{path.name}: unexpected predicate {row['p']}")
        q = {"target": row.get("target", "self")}
        if row["s"].startswith("ability:"):
            q["at_tier"] = row.get("at_tier", 0)
        # `effect`: the one effect of the named ability or item this row is about (absent = all of them).
        for key in ("effect", "magnitude", "unit", "duration_s", "condition", "note"):
            if key in row:
                q[key] = row[key]
        src = row["src"]
        if "branch" in row:
            # The wiki names which of the holder's own effects does the work (Plated Armor's on-hit prevention
            # against Light Eater); its chance and condition come from that file row, never typed in here.
            own = [r for r in relations if r["s"] == row["s"] and r["o"] == row["branch"] and r["tag"] != "wiki"]
            if len(own) != 1:
                raise ValueError(f"{path.name}: {row['s']} needs exactly one {row['branch']} row, has {len(own)}")
            q["branch"] = row["branch"]
            for key in ("chance_pct", "condition"):
                if key in own[0]["q"]:
                    q[key] = own[0]["q"][key]
            src += " + " + own[0]["src"].split(" + ")[-1]
        relations.append(dict(s=row["s"], p=row["p"], o=row["o"], q=q, tag="wiki", src=src))
    # A scope must be an effect the named ability or item is recorded as applying.
    applied = {(r["s"], r["o"]) for r in relations if r["p"] == "applies" and r["tag"] != "wiki"}
    for row in data["rows"]:
        if "effect" in row and not row.get("exception") and "o" in row and not row["o"].startswith("effect:"):
            if (row["o"], row["effect"]) not in applied:
                raise ValueError(f"{path.name}: {row['o']} has no recorded application of {row['effect']}")


def blank_notes(relations):
    """Say why an `applies` row has no duration or no magnitude, for the classes where the reason follows
    from the kind of effect. Reviewed rows that already carry a note keep it; other blanks stay blank."""
    for r in relations:
        if r["p"] != "applies" or r["tag"] == "wiki" or not r["o"].startswith("effect:"):
            continue
        q, key = r["q"], r["o"][7:]
        kind = KIND[key]
        if "duration_s" not in q and "duration_note" not in q and key == "periodic_damage":
            q["duration_note"] = "per second while exposed"  # a zone, trail or aura ticks; it is not one hit
        elif "duration_s" not in q and "duration_note" not in q and (kind == "event" or key in INSTANT):
            q["duration_note"] = INSTANT_NOTE
        if "magnitude" not in q and "magnitude_note" not in q:
            if key in INSTANT:
                q["magnitude_note"] = "distance not recorded"
            elif kind == "crowd_control" or key == "reveal":
                q["magnitude_note"] = "none: on or off"
            elif kind == "event":
                q["magnitude_note"] = "an event, no size"


def check_units(rows, loc):
    """A magnitude whose game field prints "%" (english.json `<Field>_postfix`) must keep a % unit: Mercurial
    Magnum's bonus is 20% of base bullet damage, not 20 damage [file]. Raises with every mismatch."""
    bad = []
    for r in rows:
        q = r["q"]
        field = q.get("field")
        if field and (loc.get(field + "_postfix") or "").strip() == "%" and "%" not in str(q.get("unit", "%")):
            bad.append(f"{r['s']} {r.get('o', r.get('id'))} {field}: unit {q.get('unit')!r}, the game prints %")
    if bad:
        raise ValueError("Percent fields stored without %:\n" + "\n".join(bad))


def build(data):
    def load(name):
        return catalog.read_game_json(data, name + ".json", cache=False)

    heroes, abilities, cards, items, shop_cards, loc = map(load, [
        "json/hero-data", "json/ability-data", "json/ability-cards",
        "json/item-data", "json/item-cards", "localizations/english"])
    shop = {k: v for k, v in items.items() if v.get("Cost") and v.get("Name")
            and not v.get("StreetBrawl") and not v.get("IsDisabled") and v.get("Tier") in (1, 2, 3, 4)}
    entities, relations, rules, mentions = {}, [], [], {}
    refs = {}
    damage_cards = []

    def entity(eid, name, props, src, tag="file"):
        if eid in entities:
            raise ValueError(f"Duplicate entity {eid}")
        entities[eid] = dict(id=eid, type=eid.split(":")[0], name=name,
                             props=props, src=src, tag=tag)

    def link(s, p, o, src, tag="file", **q):
        relations.append(dict(s=s, p=p, o=o, q=q, tag=tag, src=src))

    for hk, hero in heroes.items():
        if not hero.get("IsSelectable") or hero.get("IsDisabled") or hero["Name"] in ("TargetDummy", "Generic Person"):
            continue
        hid = "hero:" + slug(hero["Name"])
        hprops = dict(max_health=hero["MaxHealth"], stamina=hero["Stamina"], move_speed_mps=hero["MaxMoveSpeed"])
        if hero.get("DebuffResist"):
            hprops["debuff_resist_pct"] = hero["DebuffResist"]
        entity(hid, hero["Name"], hprops, "json/hero-data.json#" + hk)
        for slot in "1234":
            card = cards[hk][slot]
            name, key = card["Name"], card["Key"]
            aid = "ability:" + slug(hero["Name"] + " " + name)
            src = f"json/ability-cards.json#{hk}.{slot}"
            refs[aid] = {"@card": src, "@data": "json/ability-data.json#" + key,
                         "@text": "localizations/english.json#" + key}
            props = {HEADERS[k]: v["Value"] for k, v in card["Headers"].items()
                     if k in HEADERS and not v.get("Hidden") and v["Value"] != -1}
            entity(aid, name, props, src)
            # The tooltip the card shows (its sections' DescKeys), else the ability's `_desc` string.
            desc = [sec.get("DescKey") for _, sec in sections(card)] or []
            text = summary([k for k in desc if k] or [key + "_desc"], loc, abilities.get(key, {}))
            if text:
                entities[aid]["summary"] = text
            bits = [b[len("Behavior"):] for b in (abilities.get(key, {}).get("BehaviourBits") or [])
                    if b[len("Behavior"):] in CHANNEL_BITS]
            if bits:
                # channel / interrupt behaviour as the files mark it (what an interrupt does is not in the files)
                entities[aid]["behaviour"] = {"bits": sorted(bits), "tag": "file",
                                              "src": "json/ability-data.json#" + key + ".BehaviourBits"}
                ct = (abilities.get(key, {}).get("AbilityChannelTime") or {})
                ct = ct.get("Value") if isinstance(ct, dict) else ct
                if isinstance(ct, (int, float)) and ct > 0:
                    # ability-data's channel time, also where the card hides the header (9999 = held)
                    entities[aid]["behaviour"]["channel_s"] = ct
            entities[aid]["upgrades"] = upgrade_rows(card, loc, src)
            entities[aid]["timing"] = timing_rows(card, abilities.get(key, {}), src, loc)
            link(hid, "has_ability", aid, src, slot=int(slot), is_ultimate=slot == "4")
            damage_cards.append((aid, hk, slot, card, src))
            mentions[aid] = tooltip_mentions(card, loc)
            # The same scaled stat can appear in both a header and the body.
            seen = set()
            for part, sec in [("Headers", card["Headers"]), *sections(card)]:
                fields = sec.items() if part == "Headers" else [(p["Key"], p) for p in properties(sec)]
                for field, prop in fields:
                    scales = prop.get("Scale") or []
                    for sc in scales if isinstance(scales, list) else [scales]:
                        if prop.get("Hidden") or not sc["Value"] or prop["Value"] in (None, -1):
                            continue
                        signature = (field, sc["Type"], sc["Value"], prop["Value"])
                        if signature in seen:
                            continue
                        seen.add(signature)
                        extra = {}
                        tiers = upgrade_scaling(card, field, sc["Type"], prop["Value"], sc["Value"])
                        if tiers:
                            extra["tiers"] = tiers
                        link(aid, "scales_with", "stat:" + sc["Type"], src + "." + part,
                             field=field, base=prop["Value"], coefficient=sc["Value"], **extra)

    for key, item in shop.items():
        card = shop_cards[key]
        iid = "item:" + slug(item["Name"])
        src, csrc = "json/item-data.json#" + key, "json/item-cards.json#" + key
        refs[iid] = {"@card": csrc, "@item": src, "@text": "localizations/english.json#" + key}
        props = dict(slot=SLOTS[item["Slot"]], tier=item["Tier"], cost=item["Cost"],
                     activation=item["Activation"], cooldown_s=item.get("AbilityCooldown"))
        if item.get("IsImbue"):
            props["imbue"] = True
        if item.get("AbilityCastRange"):
            distance = item["AbilityCastRange"]
            if isinstance(distance, dict):
                distance = distance["Value"]
            props["range_m"] = float(str(distance).removesuffix("m"))
        for part, sec in sections(card):
            if sec.get("Cooldown") is not None:
                if sec["Cooldown"] != props["cooldown_s"] and props["cooldown_s"] is not None:
                    props[slug(sec["Type"]) + "_cooldown_s"] = sec["Cooldown"]
                else:
                    props["cooldown_s"] = sec["Cooldown"]
            if sec["Type"] != "Innate":
                continue
            for v in properties(sec):
                field = v["Key"]
                if v.get("UsageFlags") == "ConditionallyApplied" or field.startswith("NonPlayer"):
                    continue
                label, number = innate_stat(v, loc)
                if number in (None, ""):
                    continue
                props[label] = number
                if field in INNATE:
                    p, effect = INNATE[field]
                    link(iid, p, "effect:" + effect, csrc + "." + part, target="self",
                         magnitude=number, unit="%", part="innate")
        entity(iid, item["Name"], props, src + " + " + csrc)
        if item["Activation"] != "Passive":
            # Items with an active: the active section's tooltip, else the item's `_desc` string.
            active = [sec.get("DescKey") for _, sec in sections(card) if sec.get("Type") == "Active"]
            text = summary([k for k in active if k] or [key + "_desc"], loc, item)
            if text:
                entities[iid]["summary"] = text
        for component in item.get("Components") or []:
            link("item:" + slug(shop[component]["Name"]), "upgrades_into", iid, src + ".Components")

    def reviewed(kind, module, raw, raw_cards):
        names = Counter(e["name"] for e in entities.values() if e["type"] == kind)
        lookup = {e["name"]: eid for eid, e in entities.items()
                  if e["type"] == kind and names[e["name"]] == 1}
        if kind == "ability":
            for r in relations:
                if r["p"] == "has_ability":
                    lookup[entities[r["s"]]["name"] + "/" + entities[r["o"]]["name"]] = r["o"]

        def resolve(name, src, target, q):
            s = lookup[name]
            for token, path in refs[s].items():
                src = src.replace(token, path)
            if kind == "ability":
                q.setdefault("at_tier", 0)
                if "related_ability" in q:
                    q["related_ability"] = lookup[q["related_ability"]]
            return s, src, {"target": target, **q}

        def add(name, effect, target="enemy", p="applies", tag="text", *, src, **q):
            s, src, q = resolve(name, src, target, q)
            link(s, p, "effect:" + effect, src, tag, **q)

        def rule(name, rid, group, target="self", p="removes", tag="text", *, src, exceptions=(),
                 covers=None, **q):
            s, src, q = resolve(name, src, target, q)
            o_class = {"type": "effect", "kind": group, "covers": list(covers or COVERS[group])}
            rules.append({"id": "rule:" + rid, "s": s, "p": p, "o_class": o_class,
                          "q": q, "except": list(exceptions), "tag": tag, "src": src,
                          "confirmed": [], "exceptions": []})

        module.extract(add, rule, raw, raw_cards)

    reviewed("ability", ability_effects, abilities, cards)
    reviewed("item", item_effects, shop, shop_cards)
    # Distance conditions: on the entity, and on each of its rows whose condition names what the distance gates
    # (Bloodscent's "isolated target" gets "no other enemy hero within 20 m").
    raw_of = {}
    for hk in heroes:
        for slot in "1234":
            card = (cards.get(hk) or {}).get(slot)
            if isinstance(card, dict) and card.get("Key") in abilities:
                raw_of[card["Key"]] = (abilities[card["Key"]], card.get("Upgrades") or [])
    for eid, e in entities.items():
        ref = refs.get(eid, {})
        key = (ref.get("@data") or ref.get("@item") or "#").split("#")[1]
        raw, ups = raw_of.get(key) or (shop.get(key), [])
        rows = range_conditions(raw or {}, ups)
        dsrc = ref.get("@data") or ref.get("@item") or ""
        for x in rows:
            x["src"] = f"{dsrc}.{x['field']}"
        # A reveal radius means stealth only on something that grants invisibility (Bloodscent's is unexplained).
        stealth = any(r["s"] == eid and r["o"] == "effect:invisibility" for r in relations)
        rows = [x for x in rows if stealth or x["field"] not in ("SpottedRadius", "FullInvisDistance")]
        if not rows:
            continue
        e["ranges"] = rows
        for r in relations:
            if r["s"] != eid or r["p"] in ("has_ability", "scales_with", "upgrades_into"):
                continue
            cond = r["q"].get("condition", "")
            hit = [x for x in rows if cond and re.search(CONDITION_RANGES[x["field"]][1], cond, re.I)
                   and not re.search(rf"\b{x['m']:g} ?m\b", cond)]      # "within 15m" already says it
            if hit:
                r["q"]["condition"] = cond + " (" + range_text(hit) + ")"
    # Ability damage lines not already carried by a reviewed row of the same field (Siphon Life's DPS is a
    # periodic_damage row; Ground Strike's Stomp Damage had no row at all before 2026-12-13).
    covered = {(r["s"], r["q"].get("field")) for r in relations if r["p"] == "applies" and r["q"].get("field")}
    for aid, hk, slot, card, src in damage_cards:
        for d in damage_rows(hk, slot, card, loc):
            if (aid, d["field"]) in covered:
                continue
            q = dict(target="enemy", at_tier=d["at_tier"], magnitude=d["base"], unit=d["unit"], field=d["field"],
                     damage_line=True)
            if d["coefficient"]:
                q["scaling"] = [{"of": "magnitude", "stat": "spirit", "coefficient": d["coefficient"]}]
            if d["tiers"]:
                tl, prev_k, prev_o = [], d["coefficient"], [x for x in d.get("other_scaling", [])
                                                            if x[0] in OTHER_DAMAGE_SCALES]
                for t in d["tiers"]:
                    o = t.get("other_scaling", prev_o)
                    changed = t["coefficient"] != prev_k or o != prev_o
                    sc = ([{"of": "magnitude", "stat": "spirit", "coefficient": t["coefficient"]}]
                          if t["coefficient"] else []) + [{"of": "magnitude", "stat": st, "coefficient": k}
                                                          for st, k in o]
                    tl.append({"tier": t["tier"], "magnitude": t["base"],
                               **({"multiply": t["multiply"]} if "multiply" in t else {}),
                               **({"scaling": sc} if changed else {})})
                    prev_k, prev_o = t["coefficient"], o
                q["tiers"] = tl
            if d.get("per_boon"):
                q["per_boon"] = d["per_boon"]
            for stat, k in d.get("other_scaling", []):
                q.setdefault("scaling", []).append({"of": "magnitude", "stat": stat, "coefficient": k})
            # The card's label names which hit it is (Stomp Damage, Max Bonus Damage); a bare "Damage" says nothing.
            parts = [] if d["label"].lower() in ("damage", "dps", "damage per second") else [d["label"]]
            parts += [d["condition"]] if d.get("condition") else []
            if parts:
                q["condition"] = ": ".join(parts)
            if d["per_second"]:
                q["duration_note"] = "per second while it lasts"
            link(aid, "applies", f"effect:{d['dtype']}_damage", f"{src}.{d['block']}", "file", **q)
        for d in health_damage_rows(card, loc):
            if (aid, d["field"]) in covered:
                continue
            q = dict(target="enemy", at_tier=d["at_tier"], magnitude=d["base"], unit=d["unit"], field=d["field"],
                     damage_line=True, condition=d["label"], **d["scaling"])
            if d["tiers"]:
                q["tiers"] = d["tiers"]
            link(aid, "applies", "effect:" + d["effect"], f"{src}.{d['block']}", "file", **q)
    check_units(relations + rules, loc)
    merge_wiki(WIKI, entities, relations, rules)
    blank_notes(relations)
    for r in sorted(relations, key=lambda row: row["p"] != "applies"):
        eid = r["o"]
        if eid.startswith("effect:") and eid not in entities:
            key = eid.split(":")[1]
            props = {"kind": KIND[key]}
            if key in STATS:
                props["stat"] = STATS[key]
            entity(eid, key.replace("_", " ").capitalize(), props, r["src"], "inferred")
    return list(entities.values()), relations, rules, mentions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", type=Path, default=DATA)
    parser.add_argument("--out", type=Path, default=HERE,
                        help="folder for entities/relations/rules.json and REPORT.md (default: this folder)")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    version = catalog.Catalog(args.data).version
    entities, relations, rules, mentions = build(args.data)
    for name, rows in [("entities", entities), ("relations", relations), ("rules", rules)]:
        (out / (name + ".json")).write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n",
                                             encoding="utf-8", newline="\n")
    # Queries load the generated files. Run the competency questions on this build.
    if __package__:
        from . import query, questions
    else:
        import query, questions
    query.load(out)
    report = audit.report(HERE.parent, version, entities, relations, rules, mentions, questions.table())
    report += "\n" + "\n".join(questions.cards()) + "\n"
    (out / "REPORT.md").write_text(report, encoding="utf-8", newline="\n")
    print(report.split("\n\n")[1])


if __name__ == "__main__":
    main()
