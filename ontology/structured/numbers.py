"""The one routine for an ability's numbers: which card fields are damage lines, and how a field's value moves with
Spirit Power, boons, weapon damage, melee damage and the caster's timer items. Each step can be recorded with its
footing tag.

Why here (ontology side): the rules are facts about the game files (card fields, scale types, markers), not about a
build, and the ontology is the public piece others use without the calculator. upgrade_ops.py (next to this file)
applies upgrade tiers; this file applies a state on top of them. Three callers use it:
  ontology/structured/build.py   which card fields are damage lines (damage_rows)
  ontology/structured/query.py   ability_numbers(): the value with tagged steps, for people and the coach's tools
  calc/deadlock_calc.py          ability_numbers(): the value for a build (no step text)

Tags: file (the game files), wiki (deadlock.wiki), inferred (our reading), unknown (not modelled).
Standard library only.
"""
import re

from ontology.structured import upgrade_ops

# --------------------------------------------------------------------------------------------- which fields
# Card blocks after the Info sections, in the order the first occurrence of a field is taken from.
DAMAGE_BLOCKS = ("Headers", "Duration", "Range", "Damage", "Debuff", "Health", "Cooldown", "Cast", "Buff", "Other")
TIMER_FIELDS = {"AbilityCooldown", "AbilityCharges", "AbilityCooldownBetweenCharge", "AbilityCastRange",
                "AbilityDuration", "AbilityCastDelay", "AbilityChannelTime"}
# Lines typed tech_damage on the card that are durations or Spirit Power grants, not damage [file: e.g.
# hero_ghost.1 BloodSpillDuration, hero_familiar.2 BonusSpiritPower, hero_orion.4 BonusTechPowerPerKill]
NOT_A_HIT = re.compile(r"Duration|SpiritPower|TechPower|SpiritBonus")
# bullet-typed card lines that add to the hero's own bullets rather than hit once [file: Lash Grapple, Grey Talon
# Rain of Arrows, Haze Fixation / Bullet Dance WeaponDamage / BulletDamage]
GUN_BUFF_KEY = re.compile(r"(Bonus)?(Weapon|Bullet)Damage(Bonus)?")
# Card display types that are a hit of damage, and the damage type each is [file: ability-cards.json Props Type]
DAMAGE_CARD_TYPES = {"tech_damage": "spirit", "bullet_damage": "bullet", "melee_damage": "melee"}
# Scale types that change damage other than Spirit Power, boons and timers [file: Scale.Type]: weapon_damage_increase /
# weapon_damage = the game's Weapon Damage % modifier, melee / heavy_melee = the hero's melee damage, weapon_power =
# Kinetic Carbine's base-weapon-damage scaling [wiki].
OTHER_DAMAGE_SCALES = ("weapon_damage_increase", "weapon_damage", "weapon_power", "melee", "heavy_melee")
WEAPON_STATS = ("weapon_damage_increase", "weapon_damage")
MELEE_STATS = ("melee", "heavy_melee")


def properties(section):
    main = section.get("Main") or []
    if isinstance(main, dict):
        main = main.get("Props") or []
    return main + (section.get("Alt") or [])


def card_fields(card):
    """{field: (prop, block)}: Info blocks (Main props, then Alt), then DAMAGE_BLOCKS. The first occurrence of a field
    wins."""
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


def damage_type(field, card_type, unit, other_scaled):
    """The damage type of a card field if it is a damage line, else None: a damage display type, not a timer, not a
    percentage, not a duration or Spirit Power grant, and not a bonus on the hero's own bullets (a bullet-typed
    WeaponDamage with no weapon or melee scaling). `unit`: its localisation postfix; `other_scaled`: it has a
    non-zero weapon / melee scale."""
    dtype = DAMAGE_CARD_TYPES.get(card_type)
    if not dtype or field in TIMER_FIELDS or field.endswith("Percent") or (unit or "").strip() == "%" \
            or NOT_A_HIT.search(field):
        return None
    if dtype == "bullet" and GUN_BUFF_KEY.fullmatch(field) and not other_scaled:
        return None
    return dtype


# --------------------------------------------------------------------------------------------- one value
STEP_TAGS = {
    "base": "file", "tiers": "file", "spirit": "wiki", "combine": "wiki", "duration": "inferred",
    "cooldown": "wiki", "charge_cooldown": "inferred", "max_charges": "inferred", "range": "inferred",
    "radius": "inferred", "resist": "wiki", "resist_combine": "inferred", "item_duration": "wiki",
    "item_cooldown": "wiki", "spirit_resist": "wiki", "bullet_resist": "wiki",
}
# the unit one coefficient step is per: "+1 per 1% bonus weapon damage", not "x bonus weapon damage %"
OTHER_STAT_WORDS = {"weapon_damage_increase": "1% bonus weapon damage", "weapon_damage": "1% bonus weapon damage",
                    "weapon_power": "point of base weapon damage (Kinetic Carbine [wiki])",
                    "melee": "point of light melee damage", "heavy_melee": "point of heavy melee damage",
                    "power_increase": "boon"}
OTHER_STAT_ARG = {"weapon_damage_increase": "the holder's weapon damage % or build",
                  "weapon_damage": "the holder's weapon damage % or build",
                  "melee": "the holder's light melee or build", "heavy_melee": "the holder's heavy melee or build",
                  "power_increase": "the holder's boons or build"}


def _step(steps, **kw):
    if steps is not None:
        steps.append(kw)


def add_scaling(value, scaling, state, steps=None, of=None):
    """value + each scaling term the state gives: Spirit Power (base + k x SP [wiki]), boons [file], bonus weapon
    damage % and melee damage (+ k x stat [inferred]). scaling: [{"stat", "coefficient", "of"?}]; state: spirit,
    weapon_pct, boons, light_melee, heavy_melee (None = not given: the term is left out and, with steps, said)."""
    spirit = state.get("spirit") or 0
    weapon_pct, boons = state.get("weapon_pct"), state.get("boons")
    light, heavy = state.get("light_melee"), state.get("heavy_melee")
    for s in scaling or []:
        if of and s.get("of", of) != of:
            continue
        k = s["coefficient"]
        if s["stat"] == "spirit" and spirit:
            value += k * spirit
            _step(steps, step=f"+ {k:g} x {spirit:g} Spirit Power", value=round(value, 3), tag=STEP_TAGS["spirit"])
        elif s["stat"] in WEAPON_STATS and weapon_pct is not None:
            value += k * weapon_pct
            _step(steps, step=f"+ {k * weapon_pct:g} ({k:g} damage per 1% bonus weapon damage, at {weapon_pct:g}%)",
                  value=round(value, 3), tag="inferred")
        elif s["stat"] == "power_increase" and boons is not None:
            value += k * boons
            _step(steps, step=f"+ {k:g} x {boons:g} boons", value=round(value, 3), tag="file")
        elif s["stat"] in MELEE_STATS and (light if s["stat"] == "melee" else heavy) is not None:
            m = light if s["stat"] == "melee" else heavy
            value += k * m
            _step(steps, step=f"+ {k * m:g} ({k:g} per point of "
                              f"{'light melee' if s['stat'] == 'melee' else 'heavy melee'} damage, at {m:g})",
                  value=round(value, 3), tag="inferred")
        elif s["stat"] != "spirit":
            what = OTHER_STAT_WORDS.get(s["stat"], s["stat"])
            _step(steps, step=f"NOT INCLUDED: +{k:g} per {what}"
                              + (f" (give {OTHER_STAT_ARG[s['stat']]})" if s["stat"] in OTHER_STAT_ARG
                                 else ": not modelled, formula not in the files") + "; the number is without it",
                  value=value, tag="unknown")
    return value


def scale_step(value, total, sign, label, tag, steps=None, combine_step=None):
    """value x (1 +/- total%): one caster modifier [tag]."""
    if not total:
        return value
    if combine_step:
        _step(steps, **dict(combine_step))
    value *= 1 + sign * total / 100
    _step(steps, step=f"x (1 {'+' if sign > 0 else '-'} {total:.4g}% {label})", value=round(value, 3), tag=tag)
    return value


MARKERS = (("duration", 1, "ability duration"), ("cooldown", -1, "cooldown reduction"),
           ("charge_cooldown", -1, "faster time between charges"), ("max_charges", 0, "bonus charges"),
           ("range", 1, "ability range"), ("radius", 1, "ability radius"))


def apply_markers(value, markers, totals, bonus_charges=0, steps=None, combine_steps=None):
    """The caster's modifiers for the markers the field carries [file: Scale types]: duration x (1 + total)
    [inferred], cooldown x (1 - total) [wiki], time between charges x (1 - total) [inferred] (only on a positive
    value), + bonus charges, range and radius x (1 + total) [inferred]. totals: {marker: total %}."""
    combine_steps = combine_steps or {}
    for name, sign, label in MARKERS:
        if name not in markers:
            continue
        if name == "max_charges":
            if bonus_charges:
                value += bonus_charges
                _step(steps, step=f"+ {bonus_charges:g} bonus charges", value=value, tag=STEP_TAGS["max_charges"])
            continue
        if name == "charge_cooldown" and value <= 0:
            continue
        value = scale_step(value, totals.get(name) or 0, sign, label, STEP_TAGS[name], steps, combine_steps.get(name))
    return value
