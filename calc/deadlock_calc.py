#!/usr/bin/env python3
"""deadlock_calc.py - naive stat calculator for Deadlock (game build 6913 data).

Given a hero, a soul count (or level) and a list of items, print the hero's computed numbers:
gun damage and DPS, spirit power and ability damage, health, resists and effective health.
With --compare, print how each candidate item changes those numbers, also per 1,000 souls.

Standard library only. Formulas and their sources: ontology/mechanics/formulas.md.

Usage (from the project folder):
  python calc/deadlock_calc.py Haze --souls 9000 --items "Extended Magazine" "Rapid Rounds"
  python calc/deadlock_calc.py Haze --souls 9000 --items "Rapid Rounds" --compare "Headhunter" "Glass Cannon"
  python calc/deadlock_calc.py "Lady Geist" --level 12 --tiers 1,1,0,0
  python calc/deadlock_calc.py --selfcheck          # all heroes and items load; DPS vs file values
  python calc/deadlock_calc.py --list-heroes | --list-items
"""
import argparse, json, math, os, re, sys

# =====================================================================================================
# ASSUMPTIONS. Every rule here is [inferred], [unknown] or [wiki] (see formulas.md and its Sandbox test
# sheet). [wiki] = stated on the Deadlock Wiki, read 2026-12-12 (ontology/mechanics/wiki_lookups.md), not
# yet tested in game. When a sandbox test settles one, change the value on that line. Nothing below is from
# the game files.
# =====================================================================================================

# Headshot multiplier vs heroes: 1.65 [wiki: Weapon Damage, "Crit Multiplier"; also patch note 2025-11-21].
# The convar citadel_player_crit_multiplier 1.25 [file] is not the hero multiplier. Test S4 can confirm.
HEADSHOT_MULTIPLIER = 1.65
# How a hero's CritDamageBonusPercent (e.g. -20) changes the headshot multiplier.
#   "scale_bonus": mult = 1 + (HEADSHOT_MULTIPLIER - 1) * (1 + pct/100)   -> 1.52 at -20%   [wiki]
#   "add":         mult = HEADSHOT_MULTIPLIER + pct/100                    -> 1.45 at -20%
#   "multiply":    mult = HEADSHOT_MULTIPLIER * (1 + pct/100)              -> 1.32 at -20%
# With "scale_bonus" the target's CritDamageReceivedPercent [file] also applies:
#   mult = 1 + 0.65 * (1 + attacker bonus) * (1 - target crit reduction)  [wiki: Weapon Damage]
# (option --target-crit-reduction; Seven 55, Mo & Krill 20, Silver (Transformed) 20, Rem 10, Viscous 10).
HERO_CRIT_BONUS_RULE = "scale_bonus"

# Weapon Damage % from items and from the Weapon investment bonus. Settled "additive" [record + wiki]: the wiki
# formula (Weapon Damage page) uses one "Bonus Weapon Damage" multiplier fed by items and investment, and the
# match record's measured `weapon_power` is the plain sum of item % + investment % + pickups (calc/record_check.py:
# of 250 samples holding both, 144 match the sum and 79 the product; the rest are conditional items on at that
# moment). The record measures the stat, not a bullet; that the stat is what multiplies the bullet is the wiki's.
#   "additive": bullet = base * (1 + sum(all %)/100)
#   "multiplicative": bullet = base * (1 + items%/100) * (1 + investment%/100)
WEAPON_DAMAGE_STACKING = "additive"

# Fire Rate % from several items: bonuses add [wiki: Fire Rate]. (Slows on a target multiply, floor -50%;
# the calculator does not model slows.) "multiplicative" kept as an option for Test S7.
FIRE_RATE_STACKING = "additive"

# Resist stacking (Bullet or Spirit, from several sources): multiply [wiki: Damage Resistance].
#   "multiplicative": total = 1 - prod(1 - r_i)      (each source reduces what is left)
#   "additive":       total = sum(r_i)
# The hero's per-boon and per-Spirit-Power resists add to each other first and count as one source
# [wiki: Damage Resistance, "boon and spirit-scaled innate resists stack additively"].
RESIST_STACKING = "multiplicative"
RESIST_CAP = None          # e.g. 0.9 if a cap is found. No cap is in the data or on the wiki. [unknown]

# Shred (resist reduction such as Bullet Resist Shredder -10%) against a target's resist. Test S3.
#   "negative_source": shred is one more resist source with a negative value, stacked by RESIST_STACKING
#                      (multiplicative: 1 - (1-0.30)*(1+0.10) = 23%)
#   "subtract":        resist is stacked first, then the shreds are summed and subtracted (30% - 10% = 20%)
#   "subtract_stacked": resist is stacked; shreds are stacked separately, the same multiplicative way
#                      (25% and 20% shred -> 40%); then the shred total is subtracted from the resist total.
#                      The result can go below 0, which amplifies damage. [wiki: Damage Resistance]
SHRED_MODEL = "subtract_stacked"
# Own shred items (Bullet Resist Shredder, Mystic Vulnerability, Escalating Exposure base) are conditional
# debuffs. True = assume they are on the target when computing the "vs target" numbers.
ASSUME_OWN_SHRED_ON_TARGET = True

# Vitality investment is "% base HP" [text, patch 2026-03-21]. The base is starting health plus level-up
# (boon) health; flat bonus HP from items is added after and not scaled [wiki: Health, Items].
#   "with_boons": base = hero MaxHealth + boons * per-boon health   [wiki]
#   "level1":     base = hero MaxHealth only
# Confirmed by match records [record]: 251 of 324 measured max_health samples exact with "with_boons", 45 with
# base health only (calc/record_check.py --set VITALITY_BASE=base).
VITALITY_BASE = "with_boons"
# Colossus "+25% Base Health" (BonusBaseHealth) uses the same base as above. [inferred]

# Spirit Power % (Boundless Spirit TechPowerPercent): multiplies the total Spirit Power. Test S6.
#   "total": SP = (boon SP + item SP + investment SP) * (1 + pct/100)
#   "items_only": only item and investment SP are multiplied
# Confirmed by match records [record]: of 13 samples holding a Spirit Power % item, 8 match `tech_power` exactly
# with "total" and 0 with "items" (the other 5 have an unrelated cause).
SPIRIT_PERCENT_APPLIES_TO = "total"

# Investment bonus: step function (bonus of the highest threshold reached) or linear between thresholds.
# Settled: step [record]. Measured stats match 260 / 199 / 251 of 324 samples (SP / weapon / HP) as a step and
# 218 / 176 / 215 interpolated (calc/record_check.py --set INVESTMENT_INTERPOLATE=True). The record also shows
# the step from a fresh purchase arriving up to ~50 s after the item's own stats (see calc/README.md).
INVESTMENT_INTERPOLATE = False
# An upgraded item counts its own full cost toward its category (what you paid in total). [inferred]

# Ability upgrade with a Scale delta (e.g. {"Value": 0, "Scale": {"Value": 0.4}}): added to the base
# spirit scaling ("add") or replaces it ("replace"). [inferred] Test S8.
UPGRADE_SCALE_DELTA = "add"

# Max Ammo % rounding: "floor", "round" or "none". [unknown] Test S10.
CLIP_ROUNDING = "round"

# Falloff curve between FalloffStartRange and FalloffEndRange: linear from 100% to 10% [wiki: Weapon
# Damage, "Damage Falloff"]. "source_bias" (Source-engine Bias(t, b) = t ** (ln b / ln 0.5), [inferred]) gives
# the same straight line for FalloffBias 0.5, which every hero has; kept as an option. Test S9.
FALLOFF_CURVE = "linear"

# Lifesteal from several sources: patch notes say it stacks "diminishingly" [text] with no curve.
# "additive" here OVERSTATES the total when you have two or more sources. Test S11.
#   2026-12-13: settled by the wiki (*Lifesteal*): sources multiply, total = 1 - prod(1 - L_i), bullet and spirit
#   separately [wiki]. "additive" kept as an option.
LIFESTEAL_STACKING = "multiplicative"

# Is a barrier (shield HP) reduced by your resists? [unknown] Test S12.
BARRIER_REDUCED_BY_RESIST = True

# Glass Cannon MaxHealthLossPercent (-13%): applied to the final max health. [inferred]

# ---------------------------------------------------------------------------------- timers (2026-12-13)
# Rules from ontology/mechanics/timers.md and wiki_lookups.md section 13. Only properties that carry the matching
# Scale marker on the ability card respond [file]. Order: (base + tier deltas + k x SP) x (1 + D) x (1 - R).
# Several sources of ability duration / cooldown reduction / range: total = 1 - prod(1 - x_i) [wiki: Ability
# Duration, Ability Cooldown, Ability Range]; imbued sources join the same list [wiki, by omission].
# Applied as duration x (1 + total), cooldown x (1 - total), range x (1 + total) [inferred from "% bonus"].
CDR_STACKING = "multiplicative"         # [wiki]  options: multiplicative | additive
DURATION_STACKING = "multiplicative"    # [wiki]
RANGE_STACKING = "multiplicative"       # [wiki]
RADIUS_STACKING = "multiplicative"      # [unknown] no page states a radius rule; same as range assumed
# Ultimate-only CDR (Diviner's Kevlar) and charged-only CDR (Rapid Recharge) join the general CDR list.
# [unknown: wiki silent]  "same" | "separate" (separate = multiplied on top)
SPECIAL_CDR_POOL = "same"
# Bonus charges only on abilities that already have charges [wiki: Charges]. Kept as a switch.
EXTRA_CHARGE_NEEDS_CHARGES = True
# Charged abilities: casts in a fight = charges + one per cooldown afterwards ("serial" recharge) [inferred].
CHARGE_RECHARGE = "serial"
# Ability Duration also lengthens item effect durations, except fixed-total heals [wiki: Superior Duration notes].
ITEM_DURATION_FROM_ABILITY_DURATION = True
# Ability CDR does not touch items; Item Cooldown Reduction (Transcendent Cooldown) does, but not charge-up items
# (Mystic Burst, Tankbuster, Quicksilver, Mercurial) [wiki: Ability Cooldown].
# Debuff resist: duration x (1 - R) [wiki: Debuff Resist]; it does not shorten delays [wiki]. Several sources:
DEBUFF_RESIST_STACKING = "multiplicative"   # [unknown]  multiplicative | additive

# ---------------------------------------------------------------------------------- item rules (2026-12-13)
# Bullet build-up items (Toxic Bullets, Inhibitor, Silencer, Spiritual Overflow): BuildUpPerShot (label
# "Buildup Per Shot", "%") is added per shot that hits; the effect fires at 100%. Pellets count once.
# [unknown] whether the game scales build-up by fire rate or damage. Sandbox test T1 in calc/MODEL_NOTES.md.
BUILDUP_RULE = "per_shot"
# Escalating Exposure "Spirit Amp per Stack": multiplies spirit damage taken, (1 + amp) [inferred]. Damage amps
# "stack diminishingly" (patch 2026-11-26) with no curve; several amps are summed here. [unknown]
SPIRIT_AMP_RULE = "multiply"
# Your own outgoing damage modifiers (Golden Goose Egg -12%, Cursed Relic -25%, Rebuttal +30%): summed. [unknown]
OUT_DAMAGE_STACKING = "additive"
# Heroic Aura's bullet resist aura counts on you too. [unknown] the tooltip says "nearby friendly units".
AURA_INCLUDES_SELF = True
# Intensifying Magazine ramps linearly from 0 to max over ShootDurationForMax. [inferred]
INTENSIFY_RAMP = "linear"
# Lines that sit only in a card's hidden "Other" block (Improved Spirit +75 HP, Refresher +15/+14 resist,
# Witchmail 7% CDR): not on the tooltip. False = not counted (listed as "hidden"). Test T6. For hidden health
# lines settled [record]: max_health matches 251 of 324 samples not counting them, 211 counting them. Resist and
# CDR lines are not measured by the record and stay open.
COUNT_HIDDEN_STATS = False
# Long Range / Sharpshooter "Weapon Fall-off Range %" lengthens both falloff start and end. [inferred]
FALLOFF_RANGE_ITEMS = True
# Conditional effects (procs, actives, health-gated passives) are counted as their average over a fight of
# fight_s seconds (assumption table below). "average" is the only mode; the assumption values are printed.

# Settings that are still open (no file value, no wiki statement): numbers that pass through one of them get a
# "*" and the name is printed. Settled [wiki] rules are not listed here.
UNSETTLED = {
    "UPGRADE_SCALE_DELTA": "an upgrade's spirit coefficient adds to the base one (S8)",
    "CLIP_ROUNDING": "fractional clip rounds (S10)",
    "BARRIER_REDUCED_BY_RESIST": "resists reduce damage to barriers (S12)",
    "SPECIAL_CDR_POOL": "ultimate-only / charged-only CDR join the general CDR list",
    "RADIUS_STACKING": "radius sources combine like range",
    "DEBUFF_RESIST_STACKING": "several debuff-resist sources multiply",
    "BUILDUP_RULE": "bullet build-up: BuildUpPerShot % per shot that hits",
    "SPIRIT_AMP_RULE": "spirit amp stacks multiply damage",
    "OUT_DAMAGE_STACKING": "own damage bonuses / penalties add",
    "AURA_INCLUDES_SELF": "Heroic Aura's resist counts on you",
    "INTENSIFY_RAMP": "Intensifying Magazine ramps linearly",
    "COUNT_HIDDEN_STATS": "hidden 'Other'-block resist / CDR lines not counted (health lines settled by records)",
    "FALLOFF_RANGE_ITEMS": "falloff-range % moves start and end",
    "CHARGE_RECHARGE": "charges recharge one after another",
    "ITEM_CDR": "Transcendent's item CDR x (1 - C)",
    "CULTIST_UPTIME": "Cultist buff share = duration / cooldown",
    "EXPRESS_SHOT": "Express Shot = two shots with the bonus",
    "LUCKY_SHOT": "Lucky Shot bonus adds to the weapon multiplier",
    "REVERB_TARGETS": "Mystic Reverb hits only enemies around the target",
    "WEAPON_SCALED_ABILITY": "an ability value with a weapon_damage_increase / weapon_damage scale k adds k x the "
                             "hero's bonus weapon damage in % points (items + Weapon investment, the stat panel's "
                             "'weapon damage +N%'), the same base + k x stat form as Spirit Power scaling. The scale "
                             "type is the game's Weapon Damage % modifier [file: english.json "
                             "MODIFIER_VALUE_WEAPON_DAMAGE_INCREASE]; 'bonus only, not base' [wiki: Weapon Damage]; "
                             "additive form inferred (Fixation T3 k=0.00035 on 0.11 only makes sense added)",
    "MELEE_SCALED_ABILITY": "an ability value with a melee / heavy_melee scale k adds k x the hero's light / heavy "
                            "melee damage (boons and melee items included)",
    "HEADSHOT_FLAT_CRIT": "flat headshot bonus damage is multiplied by the crit multiplier [wiki]",
}

# =====================================================================================================
# ASSUMPTIONS about how a fight goes. Not facts. Override any with --assume name=value (repeatable).
# name: (default, low, high, meaning). Any number that depends on one is printed with the name and value;
# --compare also prints the range with the item's assumptions all at their low and all at their high end.
# =====================================================================================================
ASSUMPTIONS = {
    "fight_s": (10, 5, 20, "length of a fight, s; actives used at its start and on cooldown, procs counted in it"),
    "hs_rate": (0.25, 0.10, 0.50, "share of your bullet hits that are headshots"),
    "close_share": (0.5, 0.0, 1.0, "share of your shots within 15 m (--range sets it to 1 or 0)"),
    "hp_above_65": (0.5, 0.2, 0.9, "share of the fight you are above 65% health"),
    "hp_below_50": (0.3, 0.1, 0.6, "share of the fight you are below 50% health"),
    "target_above_50": (0.5, 0.2, 0.8, "share of your damage dealt while the target is above 50% health"),
    "target_hp_frac": (0.6, 0.3, 0.9, "target's average current health / max (current-health damage)"),
    "target_max_hp": (2500, 1500, 4000, "target max health, when no --target hero is given"),
    "stack_share": (0.5, 0.25, 1.0, "share of an item's max stacks you hold on average"),
    "kills": (2, 0, 8, "Glass Cannon kill stacks"),
    "heroes_hit": (1, 1, 3, "enemy heroes hit by one cast of an area item / ability"),
    "nearby_enemies": (1, 0, 2, "other enemies close to your target (Ricochet, Tesla jumps, Torment Pulse)"),
    "in_aura": (0.5, 0.25, 1.0, "share of the fight an enemy stays inside your aura / ground area"),
    "debuff_uptime": (1.0, 0.5, 1.0, "share of the fight your on-hit debuffs (shred, slows) are on the target"),
    "melee_hits": (1, 0, 3, "melee hits you land on a hero in a fight (counted as heavy melees in fight damage)"),
    "parries": (0.5, 0, 1, "successful parries per fight"),
    "dash_jumps": (1, 0, 2, "dash-jumps per fight"),
    "cc_taken": (1, 0, 2, "stuns / silences you take per fight"),
    "triggers": (1, 0, 1, "1 = a damage-taken or purge trigger happens in the fight (shields, Dispel, Spirit Burn)"),
    "ult_in_fight": (1, 0, 1, "you cast your ultimate in the fight"),
    "toggle_on": (1, 0, 1, "Blood Tribute toggled on for the fight"),
    "active_reload_hit": (0.5, 0.0, 1.0, "share of reloads where you hit the Active Reload window"),
    "enemy_casts_nearby": (6, 2, 15, "enemy ability casts within 32 m before you pop Restorative Locket"),
    "enemy_spirit_hit": (300, 175, 600, "size of a big enemy spirit hit (Spellbreaker)"),
    "big_spirit_hits": (2, 1, 4, "big enemy spirit hits you take per fight"),
    "ability_hit_rate": (1.0, 0.5, 1.0, "share of an ability's casts and charges that land on the target (fight damage)"),
    "imbue_slot": (1, 1, 1, "ability slot an imbue item sits on when --imbue does not say"),
}
NO_RANGE = {"imbue_slot"}

# =====================================================================================================

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
DEFAULT_DATA = os.path.join(PROJECT, "data", "deadlock-data", "data")
DEFAULT_API = os.path.join(PROJECT, "data", "api_assets")
DEFAULT_SHEETS = os.path.join(PROJECT, "out", "heroes")

SLOT_NAME = {"Weapon": "Weapon", "Armor": "Vitality", "Tech": "Spirit"}
SKIP_HEROES = {"TargetDummy", "Generic Person"}

# Item stat keys (in the card's "Innate" block) that feed the computed numbers. [file] keys, labels from
# localization: BaseAttackDamagePercent = "Weapon Damage %", TechPower = "Spirit Power", etc.
CORE_KEYS = {
    "BonusHealth": "health", "BonusBaseHealth": "base_health_pct", "MaxHealthLossPercent": "max_health_pct",
    "BaseAttackDamagePercent": "weapon_pct", "BonusFireRate": "fire_rate_pct", "BonusClipSizePercent": "clip_pct",
    "BulletResist": "bullet_resist", "TechResist": "spirit_resist",
    "TechPower": "spirit_power", "SpiritPower": "spirit_power", "SpiritPowerInnate": "spirit_power",
    "TechPowerPercent": "spirit_power_pct",
    "BulletLifestealPercent": "bullet_lifesteal", "AbilityLifestealPercentHero": "spirit_lifesteal",
    "BonusHealthRegen": "regen",
}
# Item keys that act on the enemy (shred). Counted only for the "vs target" numbers.
SHRED_KEYS = {"BulletArmorReduction": "bullet_shred", "TechArmorDamageReduction": "spirit_shred"}
# Unconditional stats that are real but do not enter DPS / EHP. They are summed and printed, not used.
LISTED_KEYS = {
    "OutOfCombatHealthRegen", "BonusSprintSpeed", "BonusMoveSpeed", "Stamina", "StaminaCooldownReduction",
    "BonusMeleeDamagePercent", "MeleeResistPercent", "TechRangeMultiplier", "BonusAbilityDurationPercent",
    "BonusBulletSpeedPercent", "NonPlayerBonusWeaponPower", "NonPlayerBulletResist", "StatusResistancePercent",
    "InnateStatusResistancePercent", "BonusAbilityCharges", "BonusSpiritForChargedAbilities", "SlideScale",
    "MeleeDistanceScale", "BonusAttackRangePercent", "CooldownReduction", "UltimateCooldownReduction",
    "CooldownBetweenChargeReduction", "CooldownReductionOnChargedAbilities", "HealAmpCastPercent",
    "AbilityLifestealPercentHeroPassive", "SlowResistancePercent", "GravityScale", "AirControlPercent",
    "ParryCooldownReduction", "BonusZoomPercent", "AirMoveIncreasePercent", "ReduceFootstepSound",
    "OutgoingDamagePenaltyPercent",
}
CONDITIONAL_FLAGS = {"ConditionallyApplied", "ConditionallyEnemyApplied"}


# ----------------------------------------------------------------------------------------- data
def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def num(v):
    """Numeric value of a prop value ('1.75m' -> 1.75); None if not numeric."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        m = re.match(r"\s*([-+]?\d+(?:\.\d+)?)", v)
        return float(m.group(1)) if m else None
    return None


def scales(sc):
    if not sc:
        return []
    return sc if isinstance(sc, list) else [sc]


def info_blocks(card):
    """Yield (info_type, cooldown, [props]) for each Info* block of an item or ability card."""
    for ik in sorted(k for k in card if k.startswith("Info")):
        info = card[ik] or {}
        main = info.get("Main") or []
        if isinstance(main, dict):
            main = main.get("Props", [])
        yield info.get("Type"), info.get("Cooldown"), list(main) + list(info.get("Alt") or [])


class Data:
    def __init__(self, data_dir, api_dir=None):
        self.data_dir = data_dir
        j = lambda p: load_json(os.path.join(data_dir, p))
        self.L = j("localizations/english.json")
        self.heroes_raw = j("json/hero-data.json")
        self.items_raw = j("json/item-data.json")
        self.icards = j("json/item-cards.json")
        self.acards = j("json/ability-cards.json")
        self.invest = j("json/item-investment-data.json")["ItemInvestments"]
        self.souls_rows = j("json/soul-unlock-data.json")
        self.api_heroes = None
        if api_dir and os.path.exists(os.path.join(api_dir, "heroes.json")):
            self.api_heroes = {h["class_name"]: h for h in load_json(os.path.join(api_dir, "heroes.json"))}
        # playable heroes: same filter as ontology/build_corpus.py (45 at build 6913)
        self.heroes = {k: h for k, h in self.heroes_raw.items()
                       if h.get("IsSelectable") and not h.get("IsDisabled") and h.get("Name") not in SKIP_HEROES}
        # shop items: same filter as build_corpus.py (156 at build 6913)
        self.shop = {k: v for k, v in self.items_raw.items()
                     if isinstance(v, dict) and v.get("Cost") and v.get("Name")
                     and not v.get("IsDisabled") and not v.get("StreetBrawl")}
        self.item_by_name = {v["Name"].lower(): k for k, v in self.shop.items()}
        # upgrades: component -> items it builds into, directly or through a chain [file: Components]
        direct = {}
        for k, v in self.shop.items():
            for c in v.get("Components") or []:
                direct.setdefault(c, set()).add(k)
        self.builds_into = {}
        for c in direct:
            seen, todo = set(), list(direct[c])
            while todo:
                u = todo.pop()
                if u not in seen:
                    seen.add(u)
                    todo.extend(direct.get(u, ()))
            self.builds_into[c] = seen

    def collapse_components(self, keys):
        """Buying an upgrade consumes its component(s). Drop every listed item that a listed item
        upgrades into (directly or through a chain). Returns (kept_keys, notes)."""
        kept, notes = [], []
        for k in keys:
            ups = [u for u in keys if u != k and u in self.builds_into.get(k, ())]
            if ups:
                notes.append(f"{self.shop[k]['Name']} is a component of {self.shop[ups[0]]['Name']}; "
                             f"counted {self.shop[ups[0]]['Name']} only")
            else:
                kept.append(k)
        return kept, notes

    def label(self, key):
        for k in (key + "_label", key + "_postvalue_label"):
            v = self.L.get(k)
            if v and not v.startswith("{"):
                return re.sub(r"<[^>]+>", "", v)
        return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", key)

    def unit(self, key):
        u = self.L.get(key + "_postfix", "")
        return "" if (not u or u.startswith("{")) else u

    def desc(self, key, maxlen=140):
        d = (self.items_raw.get(key) or {}).get("Description") or self.L.get(key + "_desc") or ""
        d = re.sub(r"\{g:citadel_inline_attribute:'([^']+)'\}", lambda m: self.label(m.group(1)), d)
        d = re.sub(r"\{[^}]*\}", "", d)
        d = re.sub(r"<[^>]+>", "", d)
        d = re.sub(r"\s+", " ", d).strip()
        return d if len(d) <= maxlen else d[:maxlen - 3].rstrip() + "..."

    def find_hero(self, name):
        n = name.lower().strip()
        for k, h in self.heroes.items():
            if n in (k.lower(), h["Name"].lower(), k.lower().replace("hero_", "")):
                return k
        cands = [k for k, h in self.heroes.items() if h["Name"].lower().startswith(n)]
        if len(cands) == 1:
            return cands[0]
        raise SystemExit(f"Unknown hero '{name}'. Try --list-heroes.")

    def find_item(self, name):
        n = name.lower().strip()
        if n in self.item_by_name:
            return self.item_by_name[n]
        cands = [k for nm, k in self.item_by_name.items() if nm.startswith(n)] or \
                [k for nm, k in self.item_by_name.items() if n in nm]
        if len(cands) == 1:
            return cands[0]
        if cands:
            raise SystemExit(f"Item '{name}' is ambiguous: " + ", ".join(self.shop[c]["Name"] for c in cands))
        raise SystemExit(f"Unknown item '{name}'. Try --list-items.")

    def boons_from_souls(self, souls):
        return sum(1 for r in self.souls_rows if r.get("PowerIncrease") and r["RequiredSouls"] <= souls)

    def souls_for_level(self, level):
        level = max(1, min(level, len(self.souls_rows)))
        return self.souls_rows[level - 1]["RequiredSouls"]

    def investment_bonus(self, slot, spent):
        rows = self.invest[SLOT_NAME.get(slot, slot)]   # file uses Weapon / Vitality / Spirit
        bonus, prev_t, prev_b = 0.0, 0, 0.0
        for r in rows:
            t, b = r["GoldThreshold"], float(r["Bonus"])
            if spent >= t:
                bonus, prev_t, prev_b = b, t, b
            else:
                if INVESTMENT_INTERPOLATE and spent > prev_t:
                    bonus = prev_b + (b - prev_b) * (spent - prev_t) / (t - prev_t)
                break
        return bonus


# ----------------------------------------------------------------------------------------- items
sys.path.insert(0, HERE)          # -I does not put the script's folder on the path
import item_models as IM          # noqa: E402


def item_lines(D, key):
    """Every stat line of an item's card, split into: generic (unconditional Innate lines with a channel),
    generic_nv (unconditional Innate lines with no number), hidden (lines only in the 'Other' block), rest."""
    gen, gnv, hidden, rest = [], [], [], []
    for k, p, bn, bt, cd, cu in IM.card_props(D.icards.get(key) or {}):
        v = IM.num(p.get("Value"))
        if bn == "Other":
            if k in IM.INNATE or k in IM.INNATE_NV:
                hidden.append((k, p))
            else:
                rest.append((k, p, bn))
            continue
        if IM.is_generic_innate(k, p, bt) and k in IM.INNATE:
            gen.append((k, p))
        elif IM.is_generic_innate(k, p, bt) and k in IM.INNATE_NV:
            gnv.append((k, p))
        else:
            rest.append((k, p, bn))
    return gen, gnv, hidden, rest


def prop_value(p, sp, boons):
    v = IM.num(p.get("Value")) or 0.0
    for s in scales(p.get("Scale")):
        if s.get("Type") == "spirit":
            v += (num(s.get("Value")) or 0) * sp
        elif s.get("Type") == "power_increase":
            v += (num(s.get("Value")) or 0) * boons
    return v


def coverage(D, key):
    """Run the item's model in all phases on a reference state; return (unaccounted keys, model reads, nvs)."""
    gen, gnv, hidden, rest = item_lines(D, key)
    fn = IM.M.get(key)
    reads, nvs = set(), []
    if fn:
        hk = next(iter(D.heroes))
        A = {n: v[0] for n, v in ASSUMPTIONS.items()}
        env = make_env(D, hk, [key], (0, 0, 0, 0), {}, 2500)
        env.update(max_hit=1000, ability_hit={1: 300}, ability_casts={1: 2})
        R = {"rps": 5, "pellets_hit": 1, "headshot_mult": 1.65, "base_bullet": 10, "max_health": 1500,
             "gun_fight_dps": 100, "heavy_melee": 100, "sustained_rps": 4}
        for ph in (1, 2, 3):
            c = IM.Ctx(D, key, ph, 50, 10, A, R, sys.modules[__name__], env)
            fn(c)
            reads |= c.reads
            nvs += c.nvs
    claimed = {k for k, _ in gen} | {k for k, _ in gnv} | {k for k, _ in hidden} | reads
    missing = [k for k, p, bn in rest if k not in claimed and k not in IM.GENERIC_SKIP
               and not (k == "ProcChance" and IM.num(p.get("Value")) == 100)]
    return sorted(set(missing)), reads, nvs


def item_status(D, key):
    gen, gnv, hidden, rest = item_lines(D, key)
    missing = coverage(D, key)[0]
    if missing:
        return "gaps"
    return "model" if key in IM.M else "innate"


def cannot_value(D, key):
    """One line: what the calculator has no number for, for this item."""
    gen, gnv, hidden, rest = item_lines(D, key)
    cats = {}
    for k, p in gnv:
        cats.setdefault(IM.INNATE_NV[k], []).append(f"{D.label(k)} {p.get('Value')}")
    for cat, note in coverage(D, key)[2]:
        if note:
            cats.setdefault(cat, []).append(note)
    out = []
    for cat, notes in cats.items():
        seen = []
        for n in notes:
            if n not in seen:
                seen.append(n)
        out.append(f"{IM.CAT.get(cat, cat)} ({'; '.join(seen)})")
    if hidden:
        out.append("hidden lines not counted (" + ", ".join(f"{D.label(k)} {p.get('Value')}" for k, p in hidden) + ")")
    return out


# ----------------------------------------------------------------------------------------- maths
def stack_resists(sources):
    """sources: resist fractions (0.3 = 30%); negative values amplify damage."""
    sources = [s for s in sources if s]
    if RESIST_STACKING == "additive":
        r = sum(sources)
    else:
        prod = 1.0
        for s in sources:
            prod *= (1 - s)
        r = 1 - prod
    if RESIST_CAP is not None:
        r = min(r, RESIST_CAP)
    return r


def resist_vs_shred(target_sources, shred_sources):
    if SHRED_MODEL == "subtract":
        return stack_resists(target_sources) + sum(shred_sources)   # shred values are negative
    if SHRED_MODEL == "subtract_stacked":
        prod = 1.0
        for s in shred_sources:                                     # shred values are negative
            prod *= (1 + s)
        return stack_resists(target_sources) - (1 - prod)           # can go below 0 (damage amp) [wiki]
    return stack_resists(list(target_sources) + list(shred_sources))


def combine(pcts, rule):
    """Several % sources (as percent numbers) -> one fraction. multiplicative: 1 - prod(1 - x)."""
    xs = [p / 100 for p in pcts if p]
    if rule == "additive":
        return sum(xs)
    prod = 1.0
    for x in xs:
        prod *= (1 - x)
    return 1 - prod


def falloff_scale(w, dist, range_mult=1.0):
    s0, s1 = w.get("FalloffStartRange", 0) * range_mult, w.get("FalloffEndRange", 0) * range_mult
    a, b = w.get("FalloffStartScale", 1.0), w.get("FalloffEndScale", 1.0)
    if dist <= s0 or s1 <= s0:
        return a
    if dist >= s1:
        return b
    t = (dist - s0) / (s1 - s0)
    bias = w.get("FalloffBias", 0.5) or 0.5
    if FALLOFF_CURVE == "source_bias":
        t = t ** (math.log(bias) / math.log(0.5))
    return a + (b - a) * t


def headshot_mult(h, target_crit_reduction=0.0):
    """target_crit_reduction: the target hero's CritDamageReceivedPercent [file] as a fraction (Seven 0.55)."""
    w = h.get("Weapon") or {}
    if not w.get("CanCrit", True):
        return 1.0
    pct = h.get("CritDamageBonusPercent", 0) or 0
    if HERO_CRIT_BONUS_RULE == "add":
        return HEADSHOT_MULTIPLIER + pct / 100
    if HERO_CRIT_BONUS_RULE == "multiply":
        return HEADSHOT_MULTIPLIER * (1 + pct / 100)
    return 1 + (HEADSHOT_MULTIPLIER - 1) * (1 + pct / 100) * (1 - target_crit_reduction)   # [wiki]


# ----------------------------------------------------------------------------------------- abilities
ABILITY_BLOCKS = ("Headers", "Duration", "Range", "Damage", "Debuff", "Health", "Cooldown", "Cast", "Buff", "Other")
CC_RE = re.compile(r"Stun|Slow|Silence|Debuff|Root|Sleep|Disarm|Immobil|Tether|Freeze|Fear|Chain|Bleed|Burn|"
                   r"Dot|Hex|Knock|Lift|Toss|Snare|Blind|Curse", re.I)


# Scale types that are not Spirit Power, boons or a timer/reach modifier [file: ability-cards.json Scale.Type].
# Modelled: weapon (+ k x bonus weapon damage %, rule WEAPON_SCALED_ABILITY) and melee (+ k x melee damage,
# rule MELEE_SCALED_ABILITY). Not modelled, said on the row: weapon_power (Paradox's Kinetic Carbine: scales on
# BASE weapon damage [wiki], unit unknown), healing (heal amp on lifesteal-type %), damage, parry_cd (no playable
# hero's card carries those two at this build).
WEAPON_SCALES = ("weapon_damage_increase", "weapon_damage")
MELEE_SCALES = ("melee", "heavy_melee")
OTHER_SCALES = WEAPON_SCALES + MELEE_SCALES + ("weapon_power", "healing", "damage", "parry_cd")
DAMAGE_TYPES = {"tech_damage": "spirit", "bullet_damage": "bullet", "melee_damage": "melee"}
# bullet-typed card lines that add to the hero's own bullets rather than hit once [file: Lash Grapple, Grey Talon
# Rain of Arrows, Haze Fixation / Bullet Dance WeaponDamage / BulletDamage]
GUN_BUFF_KEY = re.compile(r"(Bonus)?(Weapon|Bullet)Damage(Bonus)?")


# Lines typed tech_damage on the card that are durations or Spirit Power grants, not damage [file: e.g.
# hero_ghost.1 BloodSpillDuration, hero_familiar.2 BonusSpiritPower, hero_orion.4 BonusTechPowerPerKill]
NOT_A_HIT = re.compile(r"Duration|SpiritPower|TechPower|SpiritBonus")


def ability_props(card):
    """key -> dict(value, k (spirit coef), boon coef, markers set, type, name, status) from every block."""
    out = {}
    def put(k, p):
        if not k or k in out or not isinstance(p, dict):
            return
        v = num(p.get("Value"))
        if v is None:
            return
        ksp, kb, mk, oc = 0.0, 0.0, set(), {}
        for s in scales(p.get("Scale")):
            t = s.get("Type")
            if t == "spirit":
                ksp += num(s.get("Value")) or 0
            elif t == "power_increase":
                kb += num(s.get("Value")) or 0
            elif t and (num(s.get("Value")) or 0) != 0:
                mk.add(t)      # a marker with Scale.Value 0 is switched off [file: Card Trick cooldown, Lil Helpers range]
                if t in OTHER_SCALES:
                    oc[t] = oc.get(t, 0.0) + (num(s.get("Value")) or 0)
            elif t in OTHER_SCALES:
                oc.setdefault(t, 0.0)     # off at base; an upgrade can switch it on (Rend T3 heavy melee x0.55)
        out[k] = {"base": v, "k": ksp, "kb": kb, "markers": mk, "type": p.get("Type"), "oc": oc,
                  "name": p.get("Name") or k, "status": p.get("StatusEffect")}
    for ik in sorted(x for x in card if x.startswith("Info")):
        inf = card[ik] or {}
        main = inf.get("Main") or []
        if isinstance(main, dict):
            main = main.get("Props", [])
        for p in list(main) + list(inf.get("Alt") or []):
            put(p.get("Key"), p)
    for b in ABILITY_BLOCKS:
        for k, p in (card.get(b) or {}).items():
            put(k, p)
    return out


def ability_numbers(D, hkey, slot, tier, sp, boons, mods, T, t_sr_factor, target_dr, rules, hit_rate=1.0):
    """One ability after tiers, Spirit Power and the build's timer items. mods: channel totals (lists of %).
    hit_rate: share of casts / charges that land on the one target (assumption ability_hit_rate)."""
    c = (D.acards.get(hkey) or {}).get(slot)
    if not c:
        return None
    P = ability_props(c)
    for u in (c.get("Upgrades") or [])[:tier]:
        for k, d in u.items():
            if k == "DescKey":
                continue
            if k not in P:
                P[k] = {"base": 0.0, "k": 0.0, "kb": 0.0, "markers": set(), "type": None, "name": D.label(k), "status": None}
            if isinstance(d, dict):
                # "Multiply": true on the delta or on its Scale multiplies instead of adding [file:
                # ability-cards.json Upgrades, e.g. Baba's Brew T3 x1.3333 on base and coefficient]
                if d.get("Multiply"):
                    P[k]["base"] *= num(d.get("Value")) or 1
                else:
                    P[k]["base"] += num(d.get("Value")) or 0
                for s_ in scales(d.get("Scale")):
                    if s_.get("Type") == "spirit":
                        sv = num(s_.get("Value")) or 0
                        if s_.get("Multiply"):
                            P[k]["k"] *= sv
                        else:
                            rules.add("UPGRADE_SCALE_DELTA")
                            P[k]["k"] = P[k]["k"] + sv if UPGRADE_SCALE_DELTA == "add" else sv
                    elif s_.get("Type") in OTHER_SCALES:
                        t_, sv = s_["Type"], num(s_.get("Value")) or 0
                        oc = P[k].setdefault("oc", {})
                        oc[t_] = oc.get(t_, 0.0) * sv if s_.get("Multiply") else oc.get(t_, 0.0) + sv
                        (P[k]["markers"].add if oc[t_] else P[k]["markers"].discard)(t_)
            elif num(d) is not None:
                P[k]["base"] += num(d)
    imb = mods["imbue"].get(int(slot), {})
    charges = P.get("AbilityCharges", {}).get("base", 0) or 0
    # a charge ability: its Charges line carries the max_charges marker [file] (Lightning Ball T0 has 1 charge and
    # the marker; Extra Charge gives it a second), or it has 2+ charges
    charged = charges >= 2 or "max_charges" in P.get("AbilityCharges", {}).get("markers", set())
    sp_eff = sp + (sum(mods["sp_charged"]) if charged else 0) + sum(imb.get("imbue_sp", []))
    cdr_l = list(mods["cdr"]) + list(imb.get("imbue_cdr", []))
    special = (list(mods["ult_cdr"]) if slot == "4" else []) + (list(mods["cdr_charged"]) if charged else [])
    if SPECIAL_CDR_POOL == "same":
        cdr = combine(cdr_l + special, CDR_STACKING)
    else:
        cdr = 1 - (1 - combine(cdr_l, CDR_STACKING)) * (1 - combine(special, CDR_STACKING))
    if special:
        rules.add("SPECIAL_CDR_POOL")
    dur = combine(list(mods["duration_pct"]) + list(imb.get("imbue_duration", [])), DURATION_STACKING)
    rng = combine(list(mods["range_pct"]) + list(imb.get("imbue_range", [])), RANGE_STACKING)
    rad = combine(list(mods["radius_pct"]) + list(imb.get("imbue_radius", [])), RADIUS_STACKING)
    if rad and P and any("radius" in p["markers"] for p in P.values()):
        rules.add("RADIUS_STACKING")
    bonus_ch = sum(mods["bonus_charges"]) if (charged or not EXTRA_CHARGE_NEEDS_CHARGES) else 0
    cdl_red = combine(mods["charge_delay_red"], "additive")

    ctx = mods.get("_ctx") or {}
    wbonus = ctx.get("weapon_pct", 0.0)               # the hero's bonus weapon damage, % points (items + investment)
    melee = {"melee": ctx.get("light_melee"), "heavy_melee": ctx.get("heavy_melee")}
    if melee["melee"] is None:                        # older interface: the hero's own melee with boons
        hh = D.heroes[hkey]
        ls_ = hh.get("LevelScaling") or {}
        melee = {"melee": (hh.get("LightMeleeDamage", 0) or 0) + boons * ls_.get("LightMeleeDamage", 0),
                 "heavy_melee": (hh.get("HeavyMeleeDamage", 0) or 0) + boons * ls_.get("HeavyMeleeDamage", 0)}

    def val(k):
        p = P[k]
        v0 = p["base"] + p["k"] * sp_eff + p["kb"] * boons
        oc = p.get("oc") or {}
        for t_, kk in oc.items():
            if kk and t_ in MELEE_SCALES:
                v0 += kk * melee[t_]
                rules.add("MELEE_SCALED_ABILITY")
        for t_, kk in oc.items():
            if kk and t_ in WEAPON_SCALES:
                v0 += kk * wbonus
                rules.add("WEAPON_SCALED_ABILITY")
        v = v0
        m = p["markers"]
        if "duration" in m:
            v *= (1 + dur)
        if "cooldown" in m:
            v *= (1 - cdr)
        if "charge_cooldown" in m and v > 0:
            v *= (1 - cdl_red)
        if "max_charges" in m:
            v += bonus_ch
        if "range" in m:
            v *= (1 + rng)
        if "radius" in m:
            v *= (1 + rad)
        return v0, v

    fields = {k: val(k)[1] for k in P}
    out = {"fields": fields, "slot": slot, "name": c.get("Name"), "tier": tier, "sp_eff": sp_eff, "cdr": cdr, "dur_bonus": dur,
           "range_bonus": rng, "radius_bonus": rad, "imbued": bool(imb)}
    cd = val("AbilityCooldown")[1] if "AbilityCooldown" in P and P["AbilityCooldown"]["base"] > 0 else None
    out["cooldown"] = cd
    out["cooldown_base"] = val("AbilityCooldown")[0] if cd else None
    out["charges"] = val("AbilityCharges")[1] if charged else (charges or None)
    charged = charged and (out["charges"] or 0) >= 2
    out["charge_delay"] = val("AbilityCooldownBetweenCharge")[1] if charged and "AbilityCooldownBetweenCharge" in P \
        and P["AbilityCooldownBetweenCharge"]["base"] > 0 else None
    out["cast_range"] = val("AbilityCastRange") if "AbilityCastRange" in P and P["AbilityCastRange"]["base"] > 0 else None
    out["duration"] = val("AbilityDuration") if "AbilityDuration" in P and P["AbilityDuration"]["base"] > 0 else None
    dmg, durs, heals = [], [], []
    for k, p in P.items():
        if k in ("AbilityCooldown", "AbilityCharges", "AbilityCooldownBetweenCharge", "AbilityCastRange",
                 "AbilityDuration", "AbilityCastDelay", "AbilityChannelTime"):
            continue
        v0, v = val(k)
        dtype = DAMAGE_TYPES.get(p["type"])
        if not dtype and p["type"] == "damage" and any(kk for t_, kk in (p.get("oc") or {}).items()
                                                       if t_ in WEAPON_SCALES + MELEE_SCALES):
            dtype = "pure"     # a card line typed plain 'damage' with weapon scaling: Venator's burn [text: PureDamage]
        if dtype == "bullet" and GUN_BUFF_KEY.fullmatch(k) and not any((p.get("oc") or {}).values()):
            dtype = None       # a bonus on the hero's own bullets (Lash Grapple, Haze Bullet Dance), not an ability hit
        if dtype and not k.endswith("Percent") and D.unit(k) != "%" and (v or p["k"] or any((p.get("oc") or {}).values())) \
                and not NOT_A_HIT.search(k):
            per_s = k.upper().endswith("DPS") or "PerSecond" in k
            vs_f = t_sr_factor if dtype == "spirit" else 1.0 if dtype == "pure" else ctx.get("bullet_factor", 1.0)
            oc = {t_: kk for t_, kk in (p.get("oc") or {}).items() if kk}
            row = {"key": k, "name": p["name"], "base": p["base"] + p["kb"] * boons, "k": p["k"], "value": v,
                   "vs_target": v * vs_f, "per_second": per_s, "dtype": dtype, "scaled": oc,
                   "unmodelled": sorted(t_ for t_ in oc if t_ not in WEAPON_SCALES + MELEE_SCALES),
                   # scalings the value does not include (modelled weapon and melee scaling are in it)
                   "other_scaling": sorted(p["markers"] - {"duration", "range", "radius", "cooldown",
                                                           "charge_cooldown", "max_charges"}
                                           - set(WEAPON_SCALES) - set(MELEE_SCALES))}
            if per_s and out["duration"]:
                row["per_cast"] = v * out["duration"][1]
            dmg.append(row)
        elif (p["type"] == "duration" or "duration" in p["markers"]) and v > 0 and k not in ("AbilityCastDelay",):
            enemy = bool(p["status"]) or (bool(CC_RE.search(k)) and "Delay" not in k and "BuildUp" not in k)
            durs.append({"key": k, "name": p["name"], "base": v0, "value": v, "marked": "duration" in p["markers"],
                         "vs_target": v * (1 - target_dr) if enemy else None})
        elif p["type"] == "healing" and p["k"]:
            heals.append({"key": k, "name": p["name"], "value": v})
    out.update(damage=dmg, durations=durs, heals=heals)
    # passive max-health grants on the ability (Abrams Infernal Resilience T1 BonusMaxHealth 200) [file]
    out["self_health"] = val("BonusMaxHealth")[1] if "BonusMaxHealth" in P else 0.0
    out["weapon_scaled"] = [D.label(k) for k, p in P.items() if p["markers"] & {"weapon_power"}]   # not modelled
    # uptime and casts in a fight
    d = out["duration"][1] if out["duration"] else None
    out["uptime"] = min(1.0, d / cd) if d and cd else None
    if cd:
        # averaged over fight lengths around T (IM.fight_count): no jump when a cooldown crosses T
        if charged and CHARGE_RECHARGE == "serial":
            ch, cdl = out["charges"], out["charge_delay"]
            n = IM.fight_count(T, lambda t: min(ch + int(t // cd), 1 + int(t // cdl)) if cdl else ch + int(t // cd))
        else:
            n = IM.fight_count(T, lambda t: 1 + int(t // cd))
        n += sum(mods["extra_casts"]) + (sum(mods["charged_extra_casts"]) if charged else 0)
        if imb and slot != "4":
            n += sum(imb.get("imbue_extra_casts", []))
        out["casts"] = n
    else:
        out["casts"] = None
    hits = [r for r in dmg if not r["per_second"]]
    out["max_hit"] = max((r["value"] for r in hits), default=0.0)
    best = max(hits, key=lambda r: r["value"], default=None)
    pcs = [r for r in dmg if r["per_second"] and r.get("per_cast")]
    per_cast = (best["value"] if best else 0) + (max(r["per_cast"] for r in pcs) if pcs else 0)
    bpc = max(pcs, key=lambda r: r["per_cast"], default=None)
    per_cast_vs = ((best["vs_target"] if best else 0)
                   + (bpc["per_cast"] * (bpc["vs_target"] / bpc["value"] if bpc["value"] else 0) if bpc else 0))
    # every cast or charge lands on this one target, times hit_rate [assumption ability_hit_rate]; a charge ability's
    # charges are separate casts, so Radiant Daggers' 5 charges are 5 hits on the target at hit_rate 1
    out["hit_rate"] = hit_rate
    out["fight_damage"] = per_cast * out["casts"] * hit_rate if out["casts"] else None
    out["fight_damage_vs"] = per_cast_vs * out["casts"] * hit_rate if out["casts"] else None
    return out


def abilities(D, hkey, sp, boons, tiers, target_factor, T=10):
    """Abilities with no items (older interface, used by eval/ and data_tools/): target_factor = 1 - spirit resist."""
    mods = {c: [] for c in CHANNELS_LIST}
    mods["imbue"] = {}
    out = []
    for slot in ("1", "2", "3", "4"):
        tier = tiers[int(slot) - 1] if len(tiers) >= int(slot) else 0
        if tier < 0:
            continue                          # not unlocked
        a = ability_numbers(D, hkey, slot, tier, sp, boons, mods, T, target_factor, 0.0, set())
        if a:
            out.append(a)
    return out


# ----------------------------------------------------------------------------------------- compute
CHANNELS_LIST = ("bullet_resist", "spirit_resist", "bullet_shred", "spirit_shred", "cdr", "ult_cdr", "duration_pct",
                 "range_pct", "radius_pct", "debuff_resist", "cdr_charged", "sp_charged", "charge_delay_red",
                 "bonus_charges", "enemy_fire_slow", "bullet_lifesteal", "spirit_lifesteal", "extra_casts",
                 "charged_extra_casts", "spirit_amp", "out_dmg_pct", "enemy_out_dmg", "enemy_spirit_out", "item_cdr",
                 "melee_resist")
IMBUE_CH = ("imbue_cdr", "imbue_duration", "imbue_range", "imbue_radius", "imbue_sp", "imbue_extra_casts")


def base_ability_cds(D, hkey, tiers):
    cds = []
    for slot in ("1", "2", "3"):
        c = (D.acards.get(hkey) or {}).get(slot) or {}
        cd = num(((c.get("Headers") or {}).get("AbilityCooldown") or {}).get("Value"))
        if cd and cd > 0:
            t = tiers[int(slot) - 1] if len(tiers) >= int(slot) else 0
            if t is not None and t < 0:
                continue                      # not unlocked
            for u in (c.get("Upgrades") or [])[:t]:
                if num(u.get("AbilityCooldown")) is not None:
                    cd += num(u["AbilityCooldown"])
            cds.append(cd)
    return cds


def make_env(D, hkey, item_keys, tiers, imbue, target_hp, A=None):
    h = D.heroes[hkey]
    w = h.get("Weapon") or {}
    rps = w.get("RoundsPerSecondAtMaxSpin") or w.get("RoundsPerSecond", 0)
    icdr = 0.0
    for k in item_keys:
        for kk, p, bn, bt, cd, cu in IM.card_props(D.icards.get(k) or {}):
            if kk == "ItemCooldownReduction":
                icdr = 1 - (1 - icdr) * (1 - (IM.num(p.get("Value")) or 0) / 100)
    slot_default = int((A or {}).get("imbue_slot", ASSUMPTIONS["imbue_slot"][0]))
    imb = {k: int(imbue.get(k, slot_default)) for k in item_keys}
    imbue_cd = {}
    for k, s in imb.items():
        c = (D.acards.get(hkey) or {}).get(str(s)) or {}
        cd = num(((c.get("Headers") or {}).get("AbilityCooldown") or {}).get("Value")) or 0
        imbue_cd[k] = cd
    return {"base_rps": rps, "base_cds": base_ability_cds(D, hkey, tiers), "hero_weapon": w, "imbue": imb,
            "imbue_cd": imbue_cd, "item_cdr": icdr, "target_hp": target_hp, "dur_total": 0.0}


def parse_imbue(D, hkey, text):
    """'Item:slot' or 'Item:Ability name' -> (item key, slot); 'Item' alone -> (item key, None)."""
    n, sep, target = text.rpartition(":")
    if not sep:
        return D.find_item(text), None
    k = D.find_item(n)
    target = target.strip()
    if target.isdigit() and target in ("1", "2", "3", "4"):
        return k, int(target)
    cards = D.acards.get(hkey) or {}
    for s in ("1", "2", "3", "4"):
        if (cards.get(s) or {}).get("Name", "").lower() == target.lower():
            return k, int(s)
    names = ", ".join(f"{s} = {(cards.get(s) or {}).get('Name')}" for s in ("1", "2", "3"))
    raise SystemExit(f"imbue target '{target}' is not one of {D.heroes[hkey]['Name']}'s abilities; give a slot or a name "
                     f"({names}; ultimates cannot be imbued by most items)")


# pickup key (--pickups, the tools' pickups argument, calc/record_check.py) -> calculator channel. Move speed and ammo have no number here.
PICKUP_CHANNELS = {"health": "health", "spirit_power": "sp", "weapon_pct": "weapon_pct", "fire_rate_pct": "fire_rate_pct",
                   "cdr": "cdr", "range_pct": "range_pct", "bullet_resist": "bullet_resist", "spirit_resist": "spirit_resist"}


def parse_pickups(text):
    """'health=40,spirit_power=5' -> {key: value}; None for no text. Unknown keys are an error naming the accepted ones."""
    if not text:
        return None
    out = {}
    for part in str(text).replace(" ", "").split(","):
        if not part:
            continue
        n, _, v = part.partition("=")
        if n in ("move_speed", "clip_pct"):
            continue      # recorded by match records, no number in the calculator
        if n not in PICKUP_CHANNELS:
            raise SystemExit(f"pickups take {', '.join(PICKUP_CHANNELS)} (got '{n}')")
        try:
            out[n] = out.get(n, 0.0) + float(v)
        except ValueError:
            raise SystemExit(f"pickup value for {n} is not a number: '{v}'")
    return out


def enemy_spirit_hits(D, ehk, item_keys, souls, tiers, A=None):
    """The single spirit hits an enemy build deals, per ability (largest damage line that is not per second, per
    stack or per metre), at the given tiers, through compute(): what threshold items such as Spellbreaker see.
    The same filter as what_answers' threshold check (ontology/structured/query.py _build_hits)."""
    R = compute(D, ehk, item_keys, D.boons_from_souls(souls), tiers, A=A)
    hits = []
    for a in R["abilities"]:
        rows = [d for d in a["damage"] if d["dtype"] == "spirit" and not d["per_second"]
                and not re.search(r"Per(Stack|Meter|Metre|Second|Bullet|Tick)|Percent", d["key"])]
        if rows:
            hits.append((a["name"], max(d["value"] for d in rows)))
    return hits


def parse_enemy_hits(D, a, souls, A):
    """--target (+ --target-items, --target-souls, --target-tiers) -> compute's enemy_hits, with a note."""
    if not a.target:
        return None
    th = D.find_hero(a.target)
    tk = [D.find_item(n) for n in a.target_items]
    ts = a.target_souls if a.target_souls is not None else souls
    if a.target_tiers:
        try:
            tt = tuple(int(x) for x in a.target_tiers.split(","))
            assert len(tt) == 4 and all(0 <= t <= 3 for t in tt)
        except (ValueError, AssertionError):
            raise SystemExit(f"target tiers are four numbers 0-3, e.g. 2,1,1,3 (got '{a.target_tiers}')")
        hits, said = enemy_spirit_hits(D, th, tk, ts, tt, A), f"tiers {','.join(map(str, tt))} as given"
    else:
        tt = (0, 0, 0, 0)
        hits = enemy_spirit_hits(D, th, tk, ts, tt, A)
        h3 = enemy_spirit_hits(D, th, tk, ts, (3, 3, 3, 3), A)
        said = ("TARGET TIERS NOT GIVEN: T0 assumed; at max tiers the hits would be "
                + (", ".join(f"{n} {v:.0f}" for n, v in h3) or "none"))
    return {"hero": D.heroes[th]["Name"], "tiers": tt, "said": said, "hits": hits,
            "kit": enemy_kit(D, th, compute(D, th, tk, D.boons_from_souls(ts), tt, A=A))}


def enemy_kit(D, ehk, R):
    """What an enemy build deals, from its compute() result: per ability (slot, name, the damage lines with type,
    value, per second, Spirit Power coefficient), its gun DPS, and its fight-damage split by type (abilities by
    their lines' type, gun bullet, item procs spirit [assumption]). For valuing debuffs on that enemy."""
    abil, by = [], {"bullet": R["gun_fight_dps_total"] * R["A"]["fight_s"], "spirit": R["item_fight_damage"],
                    "melee": 0.0}
    for a in R["abilities"]:
        rows = [(d["name"], d["dtype"], d["value"], d["per_second"], d["k"]) for d in a["damage"] if d["dtype"]]
        abil.append({"slot": a["slot"], "name": a["name"], "tier": a["tier"], "rows": rows,
                     "cooldown": a["cooldown"]})
        if rows and a["fight_damage_vs"]:
            t = rows[0][1] if rows[0][1] in by else "spirit"
            by[t] += a["fight_damage_vs"]
    tot = sum(by.values()) or 1.0
    return {"abilities": abil, "gun_dps": R["gun_fight_dps_total"], "sp": R["spirit_power"],
            "mix": {t: v / tot for t, v in by.items()}, "hkey": ehk}


def parse_enemy_shred(D, a, hk, souls, A):
    """--attacker-items / --enemy-shred (and --target-items as the default attacker) -> compute's enemy_shred,
    with a note saying where it came from. None when nothing was given."""
    # a shred figure alone is the whole shred: the target's items are not added to it (they would count twice when
    # the figure was read from the same enemies); give attacker items with the figure to add both
    src = a.attacker_items if a.attacker_items is not None else (
        a.target_items if a.target and a.target_items and not a.enemy_shred else None)
    es, said = None, []
    if src is not None:
        ah = D.find_hero(a.target) if a.target else hk
        keys = [D.find_item(n) for n in src]
        ts = a.target_souls if a.target_souls is not None else souls
        found = shred_of(D, ah, keys, D.boons_from_souls(ts), A)
        es = {t: [x[1] for x in v] for t, v in found.items()}
        items = "; ".join(f"{n} {t} {fv:g}%" + (f" (peak {pv:g}%)" if abs(pv - fv) > 1e-9 else "")
                          for t, v in found.items() for n, fv, pv in v)
        which = "attacker items" if a.attacker_items is not None else "TARGET ITEMS USED AS THE ATTACKER'S (assumed: the target is who hits you)"
        said.append(f"{which}: {items or 'no resist shred'}")
    if a.enemy_shred:
        es = es or {"bullet": [], "spirit": []}
        for part in a.enemy_shred.replace(" ", "").split(","):
            n, _, v = part.partition("=")
            if n not in ("bullet", "spirit"):
                raise SystemExit(f"enemy shred takes bullet and spirit, e.g. bullet=10,spirit=8+10 (got '{part}')")
            try:
                es[n] += [float(x) for x in v.split("+") if x]
            except ValueError:
                raise SystemExit(f"enemy shred for {n} is not a number: '{v}'")
        said.append(f"shred figure given: {a.enemy_shred}" + (" (taken as the whole shred: target items not added)"
                                                              if a.attacker_items is None and a.target_items else ""))
    if es is not None:
        print("note: enemy shred on you from " + "; ".join(said) + ("." if getattr(a, "brief", False) else
              ". Fight-average values (uptime assumptions of the item models); hero abilities' shred is not "
              "modelled, add it as a figure."))
    return es


def compute(D, hkey, item_keys, boons, tiers=(0, 0, 0, 0), dist=None, target_br=0.0, target_sr=0.0, barrier=0.0,
            target_crit=0.0, A=None, imbue=None, target_hp=None, target_dr=0.0, no_invest=False, damage_mix=None,
            pickups=None, enemy_shred=None, invest_spent=None, enemy_hits=None, debuff_full=None):
    """enemy_shred: {"bullet": [pct, ...], "spirit": [pct, ...]} (positive percent numbers): resist shred the
    enemies put on this hero, applied to its own resists for effective health by the settled rule (resists stack
    multiplicatively, shreds stack the same way separately, then subtract [wiki: wiki_lookups.md section 2]).
    None = no enemy shred (the report says so). See shred_of() for an enemy build's shred.
    enemy_hits: {"hero", "tiers", "said", "hits": [(ability, spirit hit)]} from enemy_spirit_hits(): threshold
    items that react to enemy hits (Spellbreaker) use these instead of the enemy_spirit_hit assumption.
    debuff_full: item keys whose debuffs on the enemy (its damage or fire rate cut) are counted as held all fight,
    for the 'while it is up' figure (analyze_candidate)."""
    h = D.heroes[hkey]
    w = h.get("Weapon") or {}
    ls = h.get("LevelScaling") or {}
    ss = h.get("SpiritScaling") or {}
    A = dict({n: v[0] for n, v in ASSUMPTIONS.items()}, **(A or {}))
    if dist is not None:
        A["close_share"] = 1.0 if dist <= 15 else 0.0
    T = A["fight_s"]
    imbue = imbue or {}
    R = {"hero": h["Name"], "boons": boons, "A": A}
    rules = set()
    item_keys = D.collapse_components(item_keys)[0]   # an upgrade consumes its component
    thp = target_hp if target_hp else A["target_max_hp"]
    env = make_env(D, hkey, item_keys, tiers, imbue, thp, A)
    env["enemy_hits"] = enemy_hits
    env["debuff_full"] = set(debuff_full or ())   # item keys whose enemy debuffs are held at full uptime

    # --- generic (unconditional innate) lines
    tot = {}
    lists = {c: [] for c in CHANNELS_LIST}
    imb_by_item = {}
    hidden_listed, nv_listed = {}, {}
    spent = {"Weapon": 0, "Armor": 0, "Tech": 0}
    deferred_sp = []

    peaks = {"bullet_shred": [], "spirit_shred": []}

    def put(ch, v, key=None, peak=None):
        if ch in peaks:
            peaks[ch].append(v if peak is None else peak)
        if ch in IMBUE_CH:
            imb_by_item.setdefault(key, {}).setdefault(ch, []).append(v)
        elif ch in lists:
            lists[ch].append(v)
        else:
            tot[ch] = tot.get(ch, 0.0) + v

    for k in item_keys:
        it = D.shop[k]
        spent[it["Slot"]] += it["Cost"]
        gen, gnv, hidden, rest = item_lines(D, k)
        for kk, p in gen:
            ch = IM.INNATE[kk]
            v = IM.num(p.get("Value"))
            for s in scales(p.get("Scale")):
                if s.get("Type") == "power_increase":
                    v += num(s.get("Value")) * boons
                elif s.get("Type") == "spirit":
                    deferred_sp.append((ch, num(s.get("Value"))))
            put(ch, v)
        for kk, p in gnv:
            nv_listed[kk] = nv_listed.get(kk, 0) + (IM.num(p.get("Value")) or 0)
        if hidden:
            rules.add("COUNT_HIDDEN_STATS")
            for kk, p in hidden:
                if COUNT_HIDDEN_STATS and kk in IM.INNATE:
                    put(IM.INNATE[kk], IM.num(p.get("Value")) or 0)
                else:
                    hidden_listed.setdefault(it["Name"], []).append(f"{D.label(kk)} {p.get('Value')}")
    # Permanent pickups (power_up_buffs in the match record: map power-ups): flat additions to their channel.
    pickups = pickups or {}
    R["pickups"] = dict(pickups)
    for pk, ch in PICKUP_CHANNELS.items():
        if pickups.get(pk):
            put(ch, pickups[pk])
    R["spent"] = {SLOT_NAME[s]: v for s, v in spent.items()}
    # invest_spent {"Weapon"/"Vitality"/"Spirit": souls}: the investment bonus as at that spending instead (a compare
    # row's "from the item" part holds the step fixed at the baseline's)
    inv = {SLOT_NAME[s]: (0 if no_invest else D.investment_bonus(
        s, (invest_spent or {}).get(SLOT_NAME[s], v) if invest_spent is not None else v)) for s, v in spent.items()}
    R["investment"] = inv

    effects = []

    def run_models(phase, sp, Rpart):
        for k in item_keys:
            fn = IM.M.get(k)
            if not fn:
                continue
            c = IM.Ctx(D, k, phase, sp, boons, A, Rpart, sys.modules[__name__], env)
            fn(c)
            for e in c.effects:
                e["key"] = k
                effects.append(e)
                for rn in e["rules"]:
                    rules.add(rn.split(" ")[0])
                if e["ch"] in IMBUE_CH:
                    e["text"] += f" -> on ability {env['imbue'][k]}" + ("" if k in imbue else " [imbue_slot default; set with --imbue]")
                if e["ch"] in ("info", "gun_extra", "spirit_extra", "barrier", "heal", "other_targets",
                               "spell_absorb", "imbue_extra_casts"):
                    if e["ch"] == "imbue_extra_casts":
                        put(e["ch"], e["val"], k)
                    continue
                put(e["ch"], e["val"], k, e.get("peak"))

    # --- phase 1: Spirit Power
    run_models(1, 0.0, {})
    sp_boon = boons * ls.get("TechPower", 0)
    sp_other = tot.get("sp", 0.0) + inv["Spirit"]
    pct = tot.get("sp_pct", 0.0) / 100
    sp = (sp_boon + sp_other) * (1 + pct) if SPIRIT_PERCENT_APPLIES_TO == "total" else sp_boon + sp_other * (1 + pct)
    R["spirit_power"] = sp
    # --- phase 2: other stats. Ability Duration also lengthens item durations [wiki]: one pass to find it.
    if ITEM_DURATION_FROM_ABILITY_DURATION:
        saved = (dict(tot), {c: list(v) for c, v in lists.items()}, dict(imb_by_item), len(effects),
                 {c: list(v) for c, v in peaks.items()})
        run_models(2, sp, {})
        env["dur_total"] = combine(lists["duration_pct"], DURATION_STACKING)
        tot, imb_by_item = saved[0], saved[2]
        for c_, v_ in saved[1].items():
            lists[c_][:] = v_
        for c_, v_ in saved[4].items():
            peaks[c_][:] = v_
        del effects[saved[3]:]
    run_models(2, sp, {})
    for ch, k in deferred_sp:
        put(ch, k * sp)
    if inv["Weapon"] and tot.get("weapon_pct"):
        rules.add("WEAPON_DAMAGE_STACKING")
    if spent["Weapon"] or spent["Armor"] or spent["Tech"]:
        rules.add("INVESTMENT_INTERPOLATE")

    # --- gun
    pellets = w.get("BulletsPerShot", 1) or 1
    pellets_hit = 1 if w.get("HitOnceAcrossAllBullets") else pellets     # [file-matched] see formulas.md
    base_bullet = w.get("BulletDamage", 0) + boons * ls.get("BulletDamage", 0) + sp * ss.get("BulletDamage", 0)
    item_wpct = tot.get("weapon_pct", 0.0)
    if WEAPON_DAMAGE_STACKING == "multiplicative":
        wmult = (1 + item_wpct / 100) * (1 + inv["Weapon"] / 100)
    else:
        wmult = 1 + (item_wpct + inv["Weapon"]) / 100
    bullet = base_bullet * wmult
    rps0 = w.get("RoundsPerSecondAtMaxSpin") or w.get("RoundsPerSecond", 0)
    fr_items = tot.get("fire_rate_pct", 0.0) + sp * ss.get("FireRate", 0)
    rps = rps0 * (1 + fr_items / 100)
    clip0 = (w.get("ClipSize", 0) or 0) + sp * ss.get("ClipSize", 0)
    clip = clip0 * (1 + tot.get("clip_pct", 0.0) / 100) + tot.get("clip_flat", 0.0)
    if CLIP_ROUNDING == "floor":
        clip = math.floor(clip)
    elif CLIP_ROUNDING == "round":
        if abs(clip - round(clip)) > 1e-9:
            rules.add("CLIP_ROUNDING")
        clip = math.floor(clip + 0.5)
    ammo = w.get("AmmoConsumedPerShot", 1) or 1
    if w.get("ReloadSingle"):
        reload = (w.get("ReloadDelay", 0) or 0) + clip * w.get("ReloadTime", 0)
    else:
        reload = w.get("ReloadTime", 0)
    reload *= max(0.0, 1 + tot.get("reload_pct", 0.0) / 100)
    per_shot = bullet * pellets_hit
    burst = per_shot * rps
    if clip and rps:
        shots = clip / ammo
        sustained = per_shot * shots / (shots / rps + reload)
        sustained_rps = shots / (shots / rps + reload)
    else:
        sustained, sustained_rps = burst, rps
    hs = headshot_mult(h, target_crit / 100)
    R.update(bullet=bullet, base_bullet=base_bullet, pellets=pellets, pellets_hit=pellets_hit,
             weapon_pct=item_wpct + inv["Weapon"], weapon_mult=wmult, headshot_mult=hs, headshot_bullet=bullet * hs,
             rps=rps, clip=clip, reload=reload, burst_dps=burst, sustained_dps=sustained, headshot_dps=burst * hs,
             sustained_rps=sustained_rps)
    frange = 1 + (tot.get("falloff_range_pct", 0.0) / 100 if FALLOFF_RANGE_ITEMS else 0)
    if tot.get("falloff_range_pct"):
        rules.add("FALLOFF_RANGE_ITEMS")
    if dist is not None:
        R["falloff"] = falloff_scale(w, dist, frange)
        R["dist"] = dist
    falloff = R.get("falloff", 1.0)

    # --- target resists with own shred (lists hold positive shred %)
    # Two views: "while applied" (every shred you own is on the target, the old meaning, used for "sustained DPS
    # vs target") and "fight average" (each conditional shred x its uptime assumption, used for the fight numbers).
    on = ASSUME_OWN_SHRED_ON_TARGET
    pk_br = resist_vs_shred([target_br / 100], [s_ / 100 for s_ in peaks["bullet_shred"]] if on else [])
    pk_sr = resist_vs_shred([target_sr / 100], [s_ / 100 for s_ in peaks["spirit_shred"]] if on else [])
    t_br = resist_vs_shred([target_br / 100], [s_ / 100 for s_ in lists["bullet_shred"]] if on else [])
    t_sr = resist_vs_shred([target_sr / 100], [s_ / 100 for s_ in lists["spirit_shred"]] if on else [])
    R["target_bullet_resist"], R["target_spirit_resist"] = pk_br, pk_sr
    R["target_bullet_resist_fight"], R["target_spirit_resist_fight"] = t_br, t_sr
    R["dps_vs_target"] = sustained * (1 - pk_br) * falloff
    ign = min(1.0, sum(lists.get("bullet_ignore", [])) if "bullet_ignore" in lists else tot.get("bullet_ignore", 0.0))
    bullet_f = (1 - ign) * (1 - t_br) + ign
    if lists["out_dmg_pct"]:
        rules.add("OUT_DAMAGE_STACKING")
    out_m = max(0.0, 1 + sum(lists["out_dmg_pct"]) / 100)
    if lists["spirit_amp"]:
        rules.add("SPIRIT_AMP_RULE")
    amp = 1 + sum(lists["spirit_amp"]) / 100
    spirit_f = (1 - t_sr) * amp * out_m
    R["spirit_factor"] = spirit_f
    hs_rate = A["hs_rate"]
    R["gun_fight_dps"] = sustained * (1 + hs_rate * (hs - 1)) * falloff * bullet_f * out_m
    R["bullet_ignore"] = ign

    # --- melee
    lm = (h.get("LightMeleeDamage", 0) or 0) + boons * ls.get("LightMeleeDamage", 0)
    hm = (h.get("HeavyMeleeDamage", 0) or 0) + boons * ls.get("HeavyMeleeDamage", 0)
    R["light_melee"] = lm * (1 + tot.get("melee_pct", 0.0) / 100)
    R["heavy_melee"] = hm * (1 + (tot.get("melee_pct", 0.0) + tot.get("heavy_melee_pct", 0.0)) / 100)

    # --- abilities
    mods = {c: lists[c] for c in CHANNELS_LIST}
    imbue_slots = {}
    for k, chs in imb_by_item.items():
        s = env["imbue"].get(k)
        for ch, vals in chs.items():
            imbue_slots.setdefault(s, {}).setdefault(ch, []).extend(vals)
    mods["imbue"] = imbue_slots
    mods["_ctx"] = {"weapon_pct": item_wpct + inv["Weapon"], "light_melee": R["light_melee"], "heavy_melee": R["heavy_melee"],
                    "bullet_factor": bullet_f * out_m}
    dr = combine([target_dr], DEBUFF_RESIST_STACKING) if target_dr else 0.0
    abl = []
    R["locked"] = []
    for slot in ("1", "2", "3", "4"):
        tier = tiers[int(slot) - 1] if len(tiers) >= int(slot) else 0
        if tier is not None and tier < 0:
            # not unlocked yet (tier -1): no damage, no casts, nothing for items that need an ability hit
            R["locked"].append(((D.acards.get(hkey) or {}).get(slot) or {}).get("Name", f"ability {slot}"))
            continue
        a = ability_numbers(D, hkey, slot, tier, sp, boons, mods, T, spirit_f, dr, rules, A["ability_hit_rate"])
        if a:
            abl.append(a)
    R["abilities"] = abl
    R["imbue_slots"] = {k: env["imbue"][k] for k in imb_by_item}
    if sum(len(v) > 1 for v in (lists["cdr"], lists["duration_pct"], lists["range_pct"])):
        pass   # multiplicative [wiki]: settled
    env["max_hit"] = max((a["max_hit"] for a in abl), default=0.0)
    env["ability_hit"] = {int(a["slot"]): a["max_hit"] for a in abl}
    env["ability_hit_named"] = {int(a["slot"]): (a["name"], a["max_hit"]) for a in abl}
    env["ability_casts"] = {int(a["slot"]): a["casts"] or 0 for a in abl}

    # --- health and resists
    base_hp = h.get("MaxHealth", 0)
    boon_hp = boons * ls.get("MaxHealth", 0)
    vit_base = base_hp + boon_hp if VITALITY_BASE == "with_boons" else base_hp
    hp = base_hp + boon_hp + tot.get("health", 0.0) + sum(a.get("self_health", 0.0) for a in abl) + vit_base * (inv["Vitality"] + tot.get("health_pct_base", 0.0)) / 100
    hp *= (1 + tot.get("max_health_pct", 0.0) / 100)
    br_src = [(h.get("BulletResist", 0) or 0) / 100,
              (boons * ls.get("BulletResist", 0) + sp * ss.get("BulletResist", 0)) / 100] + [v / 100 for v in lists["bullet_resist"]]
    sr_src = [(h.get("TechResist", 0) or 0) / 100,
              (boons * ls.get("TechResist", 0) + sp * ss.get("TechResist", 0)) / 100] + [v / 100 for v in lists["spirit_resist"]]
    br_own, sr_own = stack_resists(br_src), stack_resists(sr_src)
    # enemy shred on this hero [wiki: resists multiply, shreds multiply separately, then subtract]
    es = enemy_shred or {}
    br = resist_vs_shred(br_src, [-x / 100 for x in es.get("bullet", []) if x]) if es.get("bullet") else br_own
    sr = resist_vs_shred(sr_src, [-x / 100 for x in es.get("spirit", []) if x]) if es.get("spirit") else sr_own
    R["bullet_resist_own"], R["spirit_resist_own"] = br_own, sr_own
    R["enemy_shred"] = {k: list(v) for k, v in es.items() if v} if enemy_shred is not None else None
    # Melee resist is a second layer after bullet resist [file: damage_and_stacking.md; wiki: Damage Resistance];
    # several melee resist sources stack like other resists [inferred].
    mr = stack_resists([v / 100 for v in lists["melee_resist"]])
    mr_total = 1 - (1 - br) * (1 - mr)
    R["max_health"] = hp
    # Stat-panel view: what the game's own stat numbers show at a quiet moment (match record `tech_power`,
    # `weapon_power`, `max_health`): no conditional item effects (every model effect on these channels is one: own
    # HP, stacks, buffs, distance, target HP) and no imbues (per ability, not on the panel). Checked against 324
    # player-samples of 3 match records by calc/record_check.py. Spirit-scaled innate lines use the fight SP.
    cond = {}
    for e in effects:
        if isinstance(e["val"], (int, float)) and e["ch"] in ("sp", "sp_pct", "weapon_pct", "health",
                                                                  "health_pct_base", "max_health_pct"):
            cond[e["ch"]] = cond.get(e["ch"], 0.0) + e["val"]
    p_other = sp_other - cond.get("sp", 0.0)
    p_pct = pct - cond.get("sp_pct", 0.0) / 100
    p_sp = (sp_boon + p_other) * (1 + p_pct) if SPIRIT_PERCENT_APPLIES_TO == "total" else sp_boon + p_other * (1 + p_pct)
    p_hp = (base_hp + boon_hp + tot.get("health", 0.0) - cond.get("health", 0.0)
            + sum(a.get("self_health", 0.0) for a in abl)
            + vit_base * (inv["Vitality"] + tot.get("health_pct_base", 0.0) - cond.get("health_pct_base", 0.0)) / 100)
    p_hp *= (1 + (tot.get("max_health_pct", 0.0) - cond.get("max_health_pct", 0.0)) / 100)
    R["ability_weapon_pct"] = mods["_ctx"]["weapon_pct"]   # bonus weapon damage the weapon-scaled ability lines use
    R["panel"] = {"spirit_power": p_sp, "weapon_pct": item_wpct - cond.get("weapon_pct", 0.0) + inv["Weapon"],
                  "max_health": p_hp}
    R["debuff_resist"] = combine(lists["debuff_resist"], DEBUFF_RESIST_STACKING)   # heroes have no base debuff resist [file]
    if len(lists["debuff_resist"]) > 1:
        rules.add("DEBUFF_RESIST_STACKING")

    def ehp(r, extra=0.0):
        if r >= 1:
            return float("inf")
        b = barrier / (1 - r) if BARRIER_REDUCED_BY_RESIST else barrier
        return (hp + extra) / (1 - r) + b
    def ls_tot(vals):
        return combine(vals, LIFESTEAL_STACKING) * 100
    R.update(bullet_resist=br, spirit_resist=sr, ehp_bullet=ehp(br), ehp_spirit=ehp(sr),
             melee_resist=mr, melee_resist_total=mr_total, ehp_melee=ehp(mr_total),
             regen=(h.get("BaseHealthRegen", 0) or 0) + tot.get("regen", 0.0) + sp * ss.get("BaseHealthRegen", 0),
             bullet_lifesteal=ls_tot(lists["bullet_lifesteal"]) * h.get("HeroBulletLifestealEffectiveness", 1.0),
             spirit_lifesteal=ls_tot(lists["spirit_lifesteal"]) * h.get("HeroSpiritLifestealEffectiveness", 1.0),
             barrier=barrier)

    # --- phase 3: procs, item damage, heals, barriers
    run_models(3, sp, R)
    heal_amp = 1 + tot.get("heal_amp", 0.0) / 100
    gun_x, spirit_x, other_x = [], [], 0.0
    barrier_f = heal_f = absorb = heal_active = 0.0
    for e in effects:
        if e["ch"] == "gun_extra":
            lab, dps, typ = e["val"]
            f_ = spirit_f if typ == "spirit" else falloff * bullet_f * out_m
            gun_x.append((lab, dps, dps * f_, e))
        elif e["ch"] == "spirit_extra":
            lab, dmg, typ = e["val"]
            f_ = out_m if typ == "true" else spirit_f
            spirit_x.append((lab, dmg, dmg * f_, e))
        elif e["ch"] == "other_targets":
            other_x += e["val"]
        elif e["ch"] == "barrier":
            barrier_f += e["val"]
        elif e["ch"] == "heal":
            # A heal from an item's active needs the button pressed (and often a trigger): it is reported on its
            # own, not folded into effective health as if it were resist (Dispel Magic's 250 read as "+358 EHP vs
            # bullet", 2026-12-13). Passive heals (lifesteal-like procs) stay in.
            if D.shop[e["key"]].get("Activation", "Passive") != "Passive":
                heal_active += e["val"] * heal_amp
            else:
                heal_f += e["val"] * heal_amp
        elif e["ch"] == "spell_absorb":
            absorb += e["val"]
    R["gun_extra"], R["spirit_extra"] = gun_x, spirit_x
    R["gun_fight_dps_total"] = R["gun_fight_dps"] + sum(x[2] for x in gun_x)
    R["item_fight_damage"] = sum(x[2] for x in spirit_x)
    R["item_dps"] = R["item_fight_damage"] / T
    R["ability_fight_damage"] = sum(a["fight_damage_vs"] or 0 for a in abl)
    # melee hits: melee_hits heavy melees per fight, through the target's bullet resist [wiki: bullet resist also
    # reduces melee]; the target's own melee resist is not known here. 2026-12-14: Melee Charge showed +0 for
    # Venator although Gutshot T3 blesses the next heavy melee. Light melee is not counted.
    R["melee_fight_damage"] = A["melee_hits"] * R["heavy_melee"] * bullet_f * out_m
    R["fight_damage"] = (R["gun_fight_dps_total"] * T + R["item_fight_damage"] + R["ability_fight_damage"]
                         + R["melee_fight_damage"])
    R["other_targets_damage"] = other_x
    R["fight_barrier"], R["fight_heal"] = barrier_f, heal_f
    R["fight_heal_active"] = heal_active
    # Resist counted as a share of the fight because it holds only while something is true (a barrier is up,
    # health is low, an active is running): what is counted, at full strength, and the share assumed.
    cond = []
    for e in effects:
        if e["ch"] in ("bullet_resist", "spirit_resist", "melee_resist") and isinstance(e["val"], (int, float)):
            m = re.findall(r"\bx (\d+(?:\.\d+)?)", e["text"])
            share = float(m[-1]) if m and float(m[-1]) <= 1 else None
            active = False     # the item's activation does not say which line is the active (Heroic Aura's aura is passive)
            if (share is not None and share < 1 - 1e-9) or e["uses"]:
                cond.append({"item": e["item"], "ch": e["ch"], "full": e["val"] / share if share else None,
                             "share": share, "val": e["val"], "text": e["text"], "uses": e["uses"], "active": active})
    R["conditional_resist"] = cond
    # fight EHP: max HP + heals + barriers - health drain, through resists, bullet immunity / deflect and the
    # enemy debuffs you apply (their damage / fire rate down)
    drain = tot.get("hp_drain", 0.0) * T
    # Immunity windows (Metal Skin, Ethereal Shift) are seconds of the fight, not a multiplier on health. Folding
    # them in as 1 / (1 - share) printed "+58,489 EHP" when a 5 s fight sat inside Metal Skin (2026-12-13). They
    # are reported as seconds immune ("immune to bullets 3.5 of 10 s"), and the in-a-fight EHP leaves them out.
    R["bullet_immune_s"] = min(1.0, tot.get("bullet_immune", 0.0) + tot.get("all_immune", 0.0)) * T
    R["all_immune_s"] = min(1.0, tot.get("all_immune", 0.0)) * T
    immune_b = immune_s = 0.0
    deflect = min(0.95, tot.get("bullet_deflect", 0.0) / 100)
    slow = combine(lists["enemy_fire_slow"], "multiplicative")
    e_out = combine(lists["enemy_out_dmg"], "multiplicative")       # positive = the enemy deals less
    e_sp = combine(lists["enemy_spirit_out"], "multiplicative")
    def ehp_fight(r, extra_mult, add=0.0):
        if r >= 1:
            return float("inf")
        base = hp + heal_f - drain
        b = barrier + barrier_f
        b = b / (1 - r) if BARRIER_REDUCED_BY_RESIST else b
        return (base / (1 - r) + b) * extra_mult + add
    R["ehp_bullet_fight"] = ehp_fight(br, 1 / (1 - immune_b) / (1 - deflect) * (1 + slow) / (1 - e_out))
    R["ehp_spirit_fight"] = ehp_fight(sr, 1 / (1 - immune_s) / (1 - e_out) / (1 - e_sp), absorb)
    R["ehp_melee_fight"] = ehp_fight(mr_total, 1 / (1 - immune_b) / (1 - e_out))
    # Effective HP against a given mix of damage taken (shares of bullet / spirit / melee, e.g. from the match record):
    # health lasts until the mixed damage, through each type's resist, uses it up: 1 / sum(share / EHP_type).
    # Melee goes through bullet resist and then melee resist [wiki: bullet resist also reduces melee].
    R["damage_mix"] = None
    if damage_mix:
        # "other" (pure damage, unknown source in the record) has no resist the calculator knows: left out, and said
        tot_m = sum(damage_mix.get(t, 0.0) for t in ("bullet", "spirit", "melee")) or 1.0
        shares = {t: damage_mix.get(t, 0.0) / tot_m for t in ("bullet", "spirit", "melee")}
        R["damage_mix"] = shares
        R["damage_mix_other"] = damage_mix.get("other", 0.0) / (tot_m + damage_mix.get("other", 0.0))
        def mixed(eb, es, em):
            inv = shares["bullet"] / eb + shares["spirit"] / es + shares["melee"] / em
            return 1 / inv if inv > 0 else float("inf")
        R["ehp_mix"] = mixed(R["ehp_bullet"], R["ehp_spirit"], R["ehp_melee"])
        R["ehp_mix_fight"] = mixed(R["ehp_bullet_fight"], R["ehp_spirit_fight"], R["ehp_melee_fight"])
    R["effects"] = effects
    R["rules"] = {r for r in rules if r in UNSETTLED}     # settled rules (by wiki or match records) are not flagged
    R["listed"] = nv_listed
    # older key, kept for callers (live/state_read.py): item name -> what the calculator has no number for
    R["not_modelled"] = {D.shop[k]["Name"]: cv for k in item_keys if D.icards.get(k) for cv in [cannot_value(D, k)] if cv}
    R["hidden"] = hidden_listed
    R["dur_total"] = env["dur_total"]
    R["item_cdr"] = env["item_cdr"]
    return R


def shred_of(D, hkey, item_keys, boons=0, A=None):
    """The resist shred an enemy build's items put on whoever it hits: {"bullet": [(item, fight pct, peak pct)],
    "spirit": [...]}, positive percent numbers. 'fight' = the item model's average over the fight (its uptime
    assumption, e.g. 'above 65% HP x 0.5'); 'peak' = while applied. Hero abilities' shred (Slice and Dice, Sleep
    Dagger...) is not here: the calculator does not model enemy abilities; give it as a figure."""
    R = compute(D, hkey, list(item_keys), boons, A=A)
    out = {"bullet": [], "spirit": []}
    for e in R["effects"]:
        if e["ch"] in ("bullet_shred", "spirit_shred") and isinstance(e["val"], (int, float)) and e["val"]:
            pk = e.get("peak")
            out[e["ch"].split("_")[0]].append((e["item"], abs(e["val"]), abs(pk) if pk else abs(e["val"])))
    return out


def shred_words(R):
    """One line: the enemy shred applied to this hero's resists, or that none was assumed."""
    es = R.get("enemy_shred")
    if es is None:
        return ("enemy shred on you: NONE ASSUMED (no attacker items or shred figure given): against a team carrying "
                "resist shred your resist, and every EHP gain from resist, reads too high")
    if not es:
        return "enemy shred on you: none (given as 0 / attacker items carry none)"
    parts = []
    for t in ("bullet", "spirit"):
        if es.get(t):
            own, now = R[f"{t}_resist_own"] * 100, R[f"{t}_resist"] * 100
            parts.append(f"{t} {' + '.join(f'{x:g}%' for x in es[t])} -> your {t} resist {own:.1f}% -> {now:.1f}%")
    return "enemy shred on you [wiki: resists and shreds each stack multiplicatively, then subtract]: " + "; ".join(parts)


# ----------------------------------------------------------------------------------------- output
def tier_text(tiers):
    """'1,0,2,locked'."""
    return ",".join("locked" if t is not None and t < 0 else str(t) for t in tiers)


def immune_words(R):
    """'immune to bullets 3.5 of 10 s' / 'immune to bullets for the whole 5 s fight'."""
    T = R["A"]["fight_s"]
    out = []
    for key, what in (("all_immune_s", "all damage"), ("bullet_immune_s", "bullets")):
        v = R.get(key) or 0
        if key == "bullet_immune_s":
            v -= R.get("all_immune_s") or 0
        if v > 1e-9:
            out.append(f"immune to {what} for the whole {T:g} s fight" if v >= T - 1e-9 else f"immune to {what} {v:.1f} of {T:g} s")
    return "; ".join(out) + f" [fight_s={T:g}]"


def conditional_lines(R):
    """'spirit resist 12.0% counts Spirit Shielding 15% while shielded x 0.80 [assumed]': resist that holds
    only part of the fight, so the reader does not take it as always on."""
    out = []
    for c in R.get("conditional_resist", []):
        what = c["ch"].replace("_", " ")
        full = f" {c['full']:g}%" if c["full"] is not None else ""
        why = f"[{', '.join(c['uses'])}]" if c["uses"] else "[share from its duration and cooldown]"
        out.append(f"conditional: {c['item']} {what}{full} counted as {c['val']:.1f} points = {c['text']} {why}"
                   + ("; an active: only if pressed" if c["active"] else ""))
    return out


def f(x, nd=1):
    if x is None:
        return "-"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:,.{nd}f}"


def amark(e, A):
    """'[fight_s=10, hs_rate=0.25]' for an effect's assumptions, '*' for unsettled rules."""
    parts = [f"{n}={A[n]:g}" for n in e["uses"]]
    s = f"  [{', '.join(parts)}]" if parts else ""
    rs = [r.split(" ")[0] for r in e["rules"]]
    return s + (f"  *{', '.join(rs)}" if rs else "")


def print_report(D, R, item_keys, souls, tiers):
    A = R["A"]
    level = sum(1 for r in D.souls_rows if r["RequiredSouls"] <= souls)
    print(f"\n{R['hero']} | souls {souls:,} -> level {level}, {R['boons']} boons | items: "
          + (", ".join(D.shop[k]["Name"] for k in item_keys) or "none") + f" | ability tiers {tier_text(tiers)}")
    sp_ = R["spent"]; iv = R["investment"]
    print(f"  souls spent  Weapon {sp_['Weapon']:,} (+{iv['Weapon']:g}% weapon dmg)  Vitality {sp_['Vitality']:,} "
          f"(+{iv['Vitality']:g}% base HP)  Spirit {sp_['Spirit']:,} (+{iv['Spirit']:g} SP)")
    if R.get("pickups"):
        print("  permanent pickups (input): " + ", ".join(f"{k} +{v:g}" for k, v in sorted(R["pickups"].items())))
    pn = R["panel"]
    print(f"  stat panel   spirit power {f(pn['spirit_power'])}   weapon damage +{f(pn['weapon_pct'], 0)}%   max health "
          f"{f(pn['max_health'], 0)}   (the game's own numbers at a quiet moment, as match records measure them: no "
          f"conditional item effects, no imbues; checked against 324 record samples, calc/record_check.py)")
    print("  (conditional item effects are averaged over a fight and included below; each one is listed under "
          "ITEM EFFECTS with its assumptions)" if R["effects"] else "")
    pel = f" x {R['pellets']} pellets" if R["pellets"] > 1 else ""
    if R["pellets"] > 1 and R["pellets_hit"] == 1:
        pel += " (only 1 counts per target)"
    print("GUN")
    print(f"  bullet damage   {f(R['bullet'], 2)}{pel}   (weapon damage +{f(R['weapon_pct'], 0)}%, x{R['weapon_mult']:.3f})")
    print(f"  headshot        {f(R['headshot_bullet'], 2)} per bullet (x{R['headshot_mult']:.3f})")
    print(f"  fire rate       {f(R['rps'], 3)} shots/s   clip {f(R['clip'], 0)}   reload {f(R['reload'], 2)}s")
    print(f"  DPS burst       {f(R['burst_dps'])}  (all headshots {f(R['headshot_dps'])})   sustained {f(R['sustained_dps'])}")
    if "falloff" in R:
        print(f"  at {R['dist']:g} m       falloff x{R['falloff']:.2f} -> sustained {f(R['sustained_dps'] * R['falloff'])}")
    print(f"  vs target       sustained {f(R['dps_vs_target'])}  (target bullet resist after shred "
          f"{R['target_bullet_resist']*100:.1f}%" + (", with falloff" if "falloff" in R else "") + ")")
    if abs(R["target_bullet_resist_fight"] - R["target_bullet_resist"]) > 1e-9:
        print(f"  target bullet resist averaged over the fight (conditional shred x its uptime): "
              f"{R['target_bullet_resist_fight']*100:.1f}%")
    print(f"  in a fight      {f(R['gun_fight_dps_total'])} DPS vs target = sustained with {A['hs_rate']:g} headshots "
          f"[hs_rate={A['hs_rate']:g}]" + (f", {R['bullet_ignore']*100:.0f}% resist-ignoring" if R["bullet_ignore"] else "")
          + (f" + bullet procs {f(sum(x[2] for x in R['gun_extra']))}" if R["gun_extra"] else ""))
    for lab, dps, vs, e in R["gun_extra"]:
        print(f"      + {lab}: {f(dps)}/s raw, {f(vs)}/s vs target - {e['text']}{amark(e, A)}")
    print(f"  melee           light {f(R['light_melee'], 0)}   heavy {f(R['heavy_melee'], 0)}")
    print(f"SPIRIT  power {f(R['spirit_power'])}   target spirit resist after shred {R['target_spirit_resist']*100:.1f}%"
          + (f" (fight average {R['target_spirit_resist_fight']*100:.1f}%)" if abs(R['target_spirit_resist_fight'] - R['target_spirit_resist']) > 1e-9 else "")
          + (f", x{R['spirit_factor']:.2f} on spirit damage (resist, amps, own damage modifiers)" if abs(R['spirit_factor'] - 1) > 1e-9 else ""))
    for a in R["abilities"]:
        bits = []
        if a["cooldown"]:
            bits.append(f"cd {f(a['cooldown'], 1)}s" + (f" (base {f(a['cooldown_base'], 1)}, -{a['cdr']*100:.0f}%)" if a["cdr"] else ""))
        if a["charges"] and a["charges"] >= 2:
            bits.append(f"{a['charges']:g} charges" + (f", {f(a['charge_delay'], 1)}s between" if a["charge_delay"] else ""))
        if a["cast_range"]:
            b, v = a["cast_range"]
            bits.append(f"range {v:.1f}m" + (f" (base {b:g})" if abs(v - b) > 1e-9 else ""))
        if a["duration"]:
            b, v = a["duration"]
            bits.append(f"duration {v:.2f}s" + (f" (base {b:g})" if abs(v - b) > 1e-9 else ""))
        if a["uptime"] is not None:
            bits.append(f"uptime {a['uptime']*100:.0f}%")
        if a["casts"]:
            bits.append(f"{a['casts']:.1f} casts in a {A['fight_s']:g}s fight [fight_s; averaged over fights of "
                        f"{A['fight_s'] * 0.5:g}-{A['fight_s'] * 1.5:g}s]")
        print(f"  [{a['slot']}] {a['name']} (T{a['tier']}{', imbued' if a['imbued'] else ''}) " + " | ".join(bits))
        for d in a["damage"]:
            unit = "/s" if d["per_second"] and "second" not in d["name"].lower() else ""
            spx = f" (SP {a['sp_eff']:.1f})" if abs(a["sp_eff"] - R["spirit_power"]) > 1e-9 else ""
            pc = f"; x {a['duration'][1]:.2f}s = {f(d['per_cast'])} per cast" if d.get("per_cast") else ""
            vt = f"   vs target {f(d['vs_target'])}{unit}" if abs(d["vs_target"] - d["value"]) > 1e-9 else ""
            terms = [f(d["base"])] + ([f"{d['k']:g} x SP{spx}"] if d["k"] else [])
            wp = R.get("ability_weapon_pct", R["panel"]["weapon_pct"])   # what the ability lines used
            for t_, kk in (d.get("scaled") or {}).items():
                if t_ in WEAPON_SCALES:
                    pw = R["panel"]["weapon_pct"]
                    terms.append(f"{kk * wp:g} ({kk:g} damage per 1% bonus weapon damage, at {wp:g}%)"
                                 + (f" (panel {pw:g} + conditional items averaged [assumption])" if abs(wp - pw) > 0.5 else "")
                                 + " [*WEAPON_SCALED_ABILITY]")
                elif t_ in MELEE_SCALES:
                    mv = R['light_melee' if t_ == 'melee' else 'heavy_melee']
                    terms.append(f"{f(kk * mv, 1)} ({kk:g} per point of {'light' if t_ == 'melee' else 'heavy'} "
                                 f"melee damage, at {f(mv, 0)}) [*MELEE_SCALED_ABILITY]")
            um = (f"   NOT MODELLED: also scales with {', '.join(d['unmodelled'])} (formula not in the files): "
                  f"this number is without it" if d.get("unmodelled") else "")
            print(f"      {d['name']} ({d['dtype']}): {' + '.join(terms)} = {f(d['value'])}{unit}{pc}{vt}{um}")
        for hl in a["heals"]:
            print(f"      {hl['name']} (heal): {f(hl['value'])}")
        ch = [x for x in a["durations"] if x["value"] > 0]
        if ch:
            print("      timers: " + "; ".join(
                f"{x['name']} {x['value']:.2f}s" + ("" if x["marked"] else " (not extended by duration items)")
                + (f" -> {x['vs_target']:.2f}s vs target's debuff resist" if x["vs_target"] is not None and abs(x["vs_target"] - x["value"]) > 1e-9 else "")
                for x in ch[:8]))
        if any(d["per_second"] and not d.get("per_cast") for d in a["damage"]):
            print("      per-second damage with no duration on the card (time on target unknown): not in the fight total")
        if a["fight_damage"]:
            print(f"      in a fight: {f(a['fight_damage'], 0)} damage ({f(a['fight_damage_vs'], 0)} vs target) = largest hit"
                  f" (+ DoT over its duration) x {a['casts']:.1f} casts x {a['hit_rate']:g} landing on this one target "
                  f"[fight_s={A['fight_s']:g} averaged over 0.5-1.5x; ability_hit_rate={a['hit_rate']:g}; other targets "
                  f"hit by the same cast not counted]")

    if R["spirit_extra"]:
        print(f"  item damage in a fight: {f(R['item_fight_damage'], 0)} vs target ({f(R['item_dps'])}/s)")
        for lab, dmg, vs, e in R["spirit_extra"]:
            print(f"      {lab}: {f(dmg, 0)} raw, {f(vs, 0)} vs target - {e['text']}{amark(e, A)}")
    if R["other_targets_damage"]:
        print(f"  damage to other enemies (not in the numbers above): {f(R['other_targets_damage'], 0)} per fight")
    print(f"  fight total vs target: {f(R['fight_damage'], 0)} = gun {f(R['gun_fight_dps_total'] * A['fight_s'], 0)} + "
          f"abilities {f(R['ability_fight_damage'], 0)} + items {f(R['item_fight_damage'], 0)} + melee "
          f"{f(R['melee_fight_damage'], 0)} ({A['melee_hits']:g} heavy melee x {f(R['heavy_melee'], 0)}, melee_hits) "
          f"[fight_s={A['fight_s']:g}; "
          f"ignores that shooting and casting compete for time]")
    print("DEFENCE")
    print(f"  max health {f(R['max_health'], 0)}   regen {f(R['regen'], 1)}/s   bullet resist {R['bullet_resist']*100:.1f}%   "
          f"spirit resist {R['spirit_resist']*100:.1f}%   debuff resist {R['debuff_resist']*100:.0f}%"
          + (f"   barrier {f(R['barrier'], 0)}" if R["barrier"] else ""))
    print("  " + shred_words(R))
    print(f"  effective HP   vs bullet {f(R['ehp_bullet'], 0)}   vs spirit {f(R['ehp_spirit'], 0)}   vs melee "
          f"{f(R['ehp_melee'], 0)} (bullet resist, then melee resist {R['melee_resist'] * 100:.0f}%)")
    for line in conditional_lines(R):
        print("  " + line)
    if R.get("damage_mix"):
        mx = ", ".join(f"{t} {R['damage_mix'][t] * 100:.0f}%" for t in ("bullet", "spirit", "melee"))
        print(f"  vs the given damage mix ({mx}): {f(R['ehp_mix'], 0)}; in a fight {f(R['ehp_mix_fight'], 0)} "
              f"(melee through bullet resist, then melee resist {R['melee_resist'] * 100:.0f}% [wiki]"
              + (f"; the {R['damage_mix_other'] * 100:.0f}% 'other' share left out" if R.get("damage_mix_other") else "")
              + ")")
    print(f"  in a fight     vs bullet {f(R['ehp_bullet_fight'], 0)}   vs spirit {f(R['ehp_spirit_fight'], 0)}  (+ barriers "
          f"{f(R['fight_barrier'], 0)}, passive heals {f(R['fight_heal'], 0)}, deflect, enemy debuffs) [fight_s={A['fight_s']:g}]")
    if R["fight_heal_active"]:
        print(f"  heals from actives, if pressed: {f(R['fight_heal_active'], 0)} HP in a fight (not in the EHP numbers)")
    if R["bullet_immune_s"] or R["all_immune_s"]:
        print(f"  immunity       " + immune_words(R) + " (not in the EHP numbers: the enemy waits or switches target)")
    if R["bullet_lifesteal"] or R["spirit_lifesteal"]:
        print(f"  lifesteal      bullet {f(R['bullet_lifesteal'], 0)}%   spirit {f(R['spirit_lifesteal'], 0)}%  "
              f"(sources combine 1 - prod(1 - L) [wiki])")
    if R["effects"]:
        print("ITEM EFFECTS (what each conditional line adds; [assumptions], *unsettled rules)")
        for e in R["effects"]:
            v = e["val"]
            vs = "" if isinstance(v, tuple) or e["ch"] == "info" else f" -> {e['ch']} {v:+.2f}"
            print(f"  {e['item']}: {e['text']}{vs}{amark(e, A)}")
    if R["listed"]:
        print("OTHER STATS (real, but no number here)")
        print("  " + ", ".join(f"{D.label(k)} {v:g}{D.unit(k)}" for k, v in R["listed"].items()))
    if R["hidden"]:
        print("HIDDEN LINES (in the files' 'Other' block, not on the tooltip; not counted, COUNT_HIDDEN_STATS)")
        for n, ls in R["hidden"].items():
            print(f"  {n}: " + ", ".join(ls))
    print("NO NUMBER FOR (per owned item)")
    for k in item_keys:
        cv = cannot_value(D, k)
        if cv:
            print(f"  {D.shop[k]['Name']}: " + "; ".join(cv))
    if R["rules"]:
        print("UNSETTLED RULES these numbers pass through: " + "; ".join(f"{r} ({UNSETTLED.get(r, '')})" for r in sorted(R["rules"])))


METRICS = [("bullet", "bullet damage", 2), ("headshot_bullet", "headshot bullet", 2), ("rps", "fire rate /s", 3),
           ("clip", "clip", 0), ("burst_dps", "burst DPS", 1), ("sustained_dps", "sustained DPS", 1),
           ("dps_vs_target", "sustained DPS vs target", 1), ("gun_fight_dps_total", "gun DPS in a fight vs target", 1),
           ("spirit_power", "spirit power", 1), ("item_fight_damage", "item damage in a fight vs target", 0),
           ("ability_fight_damage", "ability damage in a fight vs target", 0),
           ("melee_fight_damage", "melee damage in a fight vs target", 0), ("fight_damage", "fight total vs target", 0),
           ("max_health", "max health", 0), ("bullet_resist", "bullet resist %", 1), ("spirit_resist", "spirit resist %", 1),
           ("melee_resist", "melee resist % (after bullet resist)", 1),
           ("ehp_bullet", "EHP vs bullet", 0), ("ehp_spirit", "EHP vs spirit", 0), ("ehp_melee", "EHP vs melee", 0),
           ("ehp_bullet_fight", "EHP vs bullet in a fight", 0), ("ehp_spirit_fight", "EHP vs spirit in a fight", 0),
           ("ehp_melee_fight", "EHP vs melee in a fight", 0),
           ("fight_heal_active", "heal from actives in a fight, if pressed", 0),
           ("bullet_immune_s", "seconds immune to bullets in a fight", 1), ("all_immune_s", "seconds immune to all damage in a fight", 1),
           ("regen", "regen /s", 1), ("bullet_lifesteal", "bullet lifesteal %", 0), ("spirit_lifesteal", "spirit lifesteal %", 0),
           ("debuff_resist", "debuff resist %", 0), ("heavy_melee", "heavy melee", 0)]


def metric_rows(R):
    rows = []
    for k, name, nd in METRICS:
        v = R[k] * (100 if k.endswith("_resist") else 1)
        rows.append((name, v, nd))
    if R.get("damage_mix"):
        mx = "/".join(f"{R['damage_mix'][t] * 100:.0f}" for t in ("bullet", "spirit", "melee"))
        rows.append((f"EHP vs this damage mix (bullet/spirit/melee {mx}%)", R["ehp_mix"], 0))
        rows.append((f"EHP vs this damage mix in a fight", R["ehp_mix_fight"], 0))
    for a in R["abilities"]:
        p = f"[{a['slot']}] {a['name']}"
        if a["cooldown"]:
            rows.append((p + ": cooldown s", a["cooldown"], 2))
        if a["charges"] and a["charges"] >= 2:
            rows.append((p + ": charges", a["charges"], 0))
        if a["charge_delay"]:
            rows.append((p + ": time between charges s", a["charge_delay"], 2))
        if a["cast_range"]:
            rows.append((p + ": cast range m", a["cast_range"][1], 1))
        if a["duration"]:
            rows.append((p + ": duration s", a["duration"][1], 2))
        if a["uptime"] is not None:
            rows.append((p + ": uptime %", a["uptime"] * 100, 0))
        for x in a["durations"]:
            if x["key"] != "AbilityDuration":
                rows.append((p + f": {x['name']} s", x["value"], 2))
                if x["vs_target"] is not None and abs(x["vs_target"] - x["value"]) > 1e-9:
                    rows.append((p + f": {x['name']} s on target (its debuff resist)", x["vs_target"], 2))
        names = [d["name"] for d in a["damage"]]
        for d in a["damage"]:
            nm = d["name"] if names.count(d["name"]) == 1 else f"{d['name']} ({d['key']})"
            n = p + f": {nm}" + ("/s" if d["per_second"] and "second" not in d["name"].lower() else "")
            rows.append((n, d["value"], 1))
            rows.append((n + " vs target", d["vs_target"], 1))
        if a["casts"]:
            rows.append((p + ": casts in a fight (average)", a["casts"], 1))
        if a["fight_damage_vs"]:
            rows.append((p + ": damage in a fight vs target", a["fight_damage_vs"], 0))
    return rows


HEADLINE = ("gun DPS in a fight vs target", "fight total vs target", "EHP vs bullet in a fight", "EHP vs spirit in a fight",
            "EHP vs this damage mix in a fight")


def target_words(kw):
    """What 'vs target' means in this run."""
    if kw.get("target_br") or kw.get("target_sr") or kw.get("target_hp"):
        return (f"'vs target' = against bullet resist {kw.get('target_br') or 0:.1f}%, spirit resist "
                f"{kw.get('target_sr') or 0:.1f}%" + (f", max HP {kw['target_hp']:,.0f}" if kw.get("target_hp") else ""))
    return "'vs target' = no target given: an enemy with 0% resist and the default max HP [assumption]"


def _candidate(D, item_keys, cname):
    """(key, new item list, souls paid, replaced components) or (key, reason it is not a candidate)."""
    ck = D.find_item(cname)
    if ck in item_keys:
        return ck, "already owned"
    owned_up = [k for k in item_keys if k in D.builds_into.get(ck, ())]
    if owned_up:
        return ck, f"already part of {D.shop[owned_up[0]]['Name']}"
    comps = [c for c in item_keys if ck in D.builds_into.get(c, ())]
    return ck, ([k for k in item_keys if k not in comps] + [ck], D.shop[ck]["Cost"] - sum(D.shop[c]["Cost"] for c in comps), comps)


COMPACT_COLS = (("EHP vs this damage mix in a fight", "EHP mix fight"), ("EHP vs bullet in a fight", "EHP bullet fight"),
                ("EHP vs spirit in a fight", "EHP spirit fight"), ("EHP vs melee in a fight", "EHP melee fight"),
                ("fight total vs target", "fight dmg vs target"), ("gun DPS in a fight vs target", "gun DPS fight"))


# stats a compare row can move that no headline number (EHP, fight damage) counts: said as "not valued"
NOT_IN_NUMBERS = (("spirit lifesteal %", "spirit lifesteal"), ("bullet lifesteal %", "bullet lifesteal"),
                  ("regen /s", "regen"), ("debuff resist %", "debuff resist"))
ALTERNATIVES = ("rows are alternatives, each against the same current build: do not add them (two 800-soul "
                "items do not both get the same spending-step bonus)")


def analyze_candidate(D, hkey, item_keys, boons, tiers, kw, base, ck, res):
    """What a compare row needs, for the compact and brief forms: per headline number the gain, the part that
    comes from crossing an investment (spending) step rather than from the item, and the gain at the low end of
    the assumptions the item's lines rest on; the unsettled rules; what the item does that no number values."""
    new_items, cost, comps = res
    R = compute(D, hkey, new_items, boons, tiers, **kw)
    old = {n: v for n, v, _ in metric_rows(base)}
    new = {n: v for n, v, _ in metric_rows(R)}
    used = sorted({n for e in R["effects"] if e["key"] == ck for n in e["uses"] if n not in NO_RANGE and n in ASSUMPTIONS})
    if any("damage in a fight" in n and abs(v - old.get(n, v)) > 1e-9 for n, v in new.items()):
        used = sorted(set(used) | {"ability_hit_rate"})
    if abs(R["melee_fight_damage"] - base["melee_fight_damage"]) > 0.5:
        used = sorted(set(used) | {"melee_hits"})
    # the same build with the investment bonus held at the baseline's spending: the item's own part
    step = {}
    cat = SLOT_NAME[D.shop[ck]["Slot"]]
    if R["investment"][cat] != base["investment"][cat]:
        Rf = compute(D, hkey, new_items, boons, tiers, **dict(kw, invest_spent=base["spent"]))
        fixed = {n: v for n, v, _ in metric_rows(Rf)}
        step = {n: new[n] - fixed.get(n, new[n]) for n in new}
        step["_what"] = (f"{cat} spending {base['spent'][cat]:,} -> {R['spent'][cat]:,} souls crosses a step: "
                         f"bonus {base['investment'][cat]:g} -> {R['investment'][cat]:g}"
                         + {"Weapon": "% weapon damage", "Vitality": "% base health", "Spirit": " spirit power"}[cat])
    gains = {n: new.get(n, 0) - old.get(n, 0) for n in new}
    # the pessimistic end: the gain with the assumptions it rests on at the low ends of their ranges and at the
    # high ends, whichever is smaller (a shorter fight is not always worse: Colossus' active covers more of it).
    # Never above the headline: if both ends give more, the default itself is the worst point looked at.
    low, low_at = {}, {}
    if used:
        A0 = base["A"]
        ends = []
        for end in (1, 2):
            av = {n: ASSUMPTIONS[n][end] for n in used}
            kl = dict(kw, A=dict(A0, **av))
            bl = {n: v for n, v, _ in metric_rows(compute(D, hkey, item_keys, boons, tiers, **kl))}
            nl = {n: v for n, v, _ in metric_rows(compute(D, hkey, new_items, boons, tiers, **kl))}
            ends.append((av, {n: nl.get(n, 0) - bl.get(n, 0) for n in nl}))
        # which assumptions move which number (one at a time, both ends): the worst-end tag names only those
        # (2026-12-14: Colossus's bullet EHP printed "melee_hits=3" at its worst end)
        moves = {u: set() for u in used}
        if len(used) > 1:
            for u in used:
                for end in (1, 2):
                    kl = dict(kw, A=dict(A0, **{u: ASSUMPTIONS[u][end]}))
                    bl = {n: v for n, v, _ in metric_rows(compute(D, hkey, item_keys, boons, tiers, **kl))}
                    nl = {n: v for n, v, _ in metric_rows(compute(D, hkey, new_items, boons, tiers, **kl))}
                    moves[u] |= {n for n in gains if abs(nl.get(n, 0) - bl.get(n, 0) - gains[n]) > 1e-6}
        for n in gains:
            av, g_ = min(((av, d.get(n, 0)) for av, d in ends), key=lambda x: x[1] if gains[n] >= 0 else -x[1])
            if (g_ > gains[n]) if gains[n] >= 0 else (g_ < gains[n]):
                av, g_ = {u: A0[u] for u in used}, gains[n]
            if len(used) > 1:
                av = {u: v for u, v in av.items() if n in moves[u]} or av
            low[n], low_at[n] = g_, av
    notval = [f"{label} {f(old.get(n, 0), 0)} -> {f(new[n], 0)}{'%' if '%' in n else ''}" for n, label in NOT_IN_NUMBERS
              if n in new and abs(new[n] - old.get(n, 0)) > 1e-9]
    immune = (abs(R["bullet_immune_s"] - base["bullet_immune_s"]) > 1e-9
              or abs(R["all_immune_s"] - base["all_immune_s"]) > 1e-9)
    clears = next((re.search(r"\((cleared by: [^)]*)\)", e.get("text") or "").group(1) for e in R["effects"]
                   if e["key"] == ck and "cleared by:" in (e.get("text") or "")), "")
    # threshold items: which enemy hit the number rests on (or that it is the default hit size)
    hitnote = next((e["text"] for e in R["effects"] if e["key"] == ck and e["ch"] in ("spell_absorb", "info")
                    and ("clears" in e["text"] or "spirit hit" in e["text"] or "(over" in e["text"])), "")
    miss = [x for x in (D.shop[ck].get("Components") or []) if x in D.shop and x not in comps]
    path = (f"builds from {', '.join(D.shop[x]['Name'] + ' ' + format(D.shop[x]['Cost'], ',') for x in miss)}, "
            f"not owned: bought as the upgrade it costs the full {cost:,}" if miss else "")
    cuts = cut_words(D, hkey, new_items, boons, tiers, kw, base, ck, R)
    deny = deny_words(D, ck, kw.get("enemy_hits"))
    return {"R": R, "cost": cost, "comps": comps, "cuts": cuts, "deny": deny, "path": path, "clears": clears, "old": old, "new": new, "gains": gains, "step": step,
            "low": low, "low_at": low_at, "used": used, "hitnote": hitnote, "rules": sorted(R["rules"] - base["rules"]), "notval": notval,
            "cv": cannot_value(D, ck), "immune": immune,
            "heal": R["fight_heal_active"] - base["fight_heal_active"]}


# debuffs an item puts on the enemy that cut what it deals (channel -> what is cut), valued as your effective
# health while the debuff is up, against that enemy's own damage when a target is named
ENEMY_CUT = {"enemy_out_dmg": "all its damage", "enemy_spirit_out": "its spirit damage",
             "enemy_fire_slow": "its fire rate"}
# crowd control on the enemy: priced as what it denies, not as health. effect -> (what it stops, what gets through)
CC_DENY = {"effect:stun": ("everything: gun, abilities, items; a channel is likely interrupted [inferred]", ""),
           "effect:silence": ("abilities", "gun, melee"),
           "effect:disarm": ("gun", "abilities, melee"),
           "effect:sleep": ("everything until damaged", "")}
_QUERY = []


def _query():
    """ontology/structured/query.py, loaded once (read only)."""
    if not _QUERY:
        sys.path.insert(0, PROJECT)
        from ontology.structured import query as Q
        Q.load(os.path.join(PROJECT, "ontology", "structured"))
        _QUERY.append(Q)
    return _QUERY[0]


def ehp_vs_mix(R, mix):
    """Effective health in a fight against a damage split {bullet, spirit, melee} (shares)."""
    inv = sum(mix.get(t, 0.0) / R[f"ehp_{t}_fight"] for t in ("bullet", "spirit", "melee") if R[f"ehp_{t}_fight"])
    return 1 / inv if inv > 0 else float("inf")


def _hit_text(a):
    """'Static Charge 191' / 'Lightning Ball 145/s': an enemy ability's largest damage line."""
    if not a["rows"]:
        return ""
    n, t, v, ps, _ = max(a["rows"], key=lambda r: r[2])
    return f"{a['name']} {v:.0f}{'/s' if ps else ''}"


def cut_words(D, hkey, new_items, boons, tiers, kw, base, ck, R):
    """The item's debuffs on the enemy that cut its damage (ENEMY_CUT), as effective health: averaged with the
    uptime the model uses, and while the debuff is up; against the named target's own damage split when given.
    Spirit Power cuts on the enemy: its hits before and after, when a target is named."""
    out = []
    eh = kw.get("enemy_hits")
    # held at full uptime first: an averaged uptime of 0 (a build-up that never fills) leaves no line in R
    Rf = compute(D, hkey, new_items, boons, tiers, **dict(kw, debuff_full={ck}))
    cuts = [e for e in Rf["effects"] if e["key"] == ck and e["ch"] in ENEMY_CUT and e.get("peak")]
    if cuts:
        e = cuts[0]
        avg = next((x for x in R["effects"] if x["key"] == ck and x["ch"] == e["ch"]), None)
        u = avg["val"] / avg["peak"] if avg and avg.get("peak") else 0.0
        why = (avg or e)["text"].split(", x ")[0]
        if not avg:
            why += "; not up inside a fight_s fight"
        what = ENEMY_CUT[e["ch"]]
        # the types the cut reaches: spirit only, his gun only (fire rate), or all of it
        cols = {"enemy_spirit_out": ("spirit",), "enemy_fire_slow": ("bullet",)}.get(e["ch"], ("bullet", "spirit", "melee"))
        col = cols[0]
        k_ = f"ehp_{col}_fight"
        reach = {"enemy_spirit_out": "his spirit damage", "enemy_fire_slow": "his gun"}.get(e["ch"], "anything he deals")
        avg_words = (f"{'+' if R[k_] > base[k_] else ''}{f(R[k_] - base[k_], 0)} at the model's uptime x{u:.2f}"
                     + (" (= the item's own stats alone)" if u < 0.005 else "") + f": {why}")
        if eh:
            # the calculator's own split of his damage by type is not printed: it averages his ult over its
            # cooldown and read gun-heavy for a spirit Seven; the record's death panels are the measured split
            out.append(f"DEBUFF ON {eh['hero'].upper()}: {what} -{abs(e['peak']):g}%; your EHP vs {reach} "
                       f"{'+' if Rf[k_] > base[k_] else ''}{f(Rf[k_] - base[k_], 0)} ({(Rf[k_] / base[k_] - 1) * 100:+.0f}%) "
                       f"while it is on him (item stats included); {avg_words}")
        else:
            # no target: the cut is already in the row's EHP at the model's uptime, against a generic enemy
            out.append(f"DEBUFF: enemy {what.replace('its ', '')} -{abs(e['peak']):g}%, in the EHP above at uptime "
                       f"x{u:.2f}" + (f" ({why})" if u < 0.005 else "")
                       + f"; {col} EHP {'+' if Rf[k_] > base[k_] else ''}{f(Rf[k_] - base[k_], 0)} while up; "
                       f"target_hero values it against one enemy")
    red = D.shop[ck].get("TechPowerReduction")
    if red and eh:
        hits = [f"{a['name']} {max(r[2] for r in a['rows']):.0f} -> "
                f"{max(r[2] + r[4] * red for r in a['rows']):.0f}" for a in eh["kit"]["abilities"]
                if a["rows"] and any(r[4] for r in a["rows"])]
        if hits:
            out.append(f"DEBUFF ON {eh['hero'].upper()}: Spirit Power {red:g} while it lasts [file]: "
                       + ", ".join(hits[:4]) + " (largest line per ability)")
    elif red:
        out.append(f"DEBUFF: enemy Spirit Power {red:g} [file]; give target_hero to see what it does to his hits")
    return out


def deny_words(D, ck, eh):
    """Crowd control the item puts on an enemy, as what it denies against the named target: the abilities it
    stops for how long with their damage at the given tiers, and what gets through. Not priced as health."""
    try:
        Q = _query()
        iid = Q._find(D.shop[ck]["Name"], "item")
    except Exception:   # noqa: the structured files are optional for the calculator
        return ""
    ccs = [r for r in Q.applications if r["s"] == iid and r["o"] in CC_DENY and r["q"].get("target") == "enemy"]
    if not ccs:
        return ""
    out = []
    for r in ccs:
        kind = r["o"].split(":")[1]
        dur = r["q"].get("duration_s")
        cond = r["q"].get("condition") or ""
        head = f"{kind} {f'{dur:g} s' if dur else '(duration not in the files)'}" + (f", {cond}" if cond else "")
        stops, through = CC_DENY[r["o"]]
        if not eh:
            out.append(f"DENIES {head}: stops {stops} (give target_hero to see what that is on one enemy)")
            continue
        kit = eh["kit"]
        if r["o"] == "effect:disarm":
            what = f"his gun {kit['gun_dps']:.0f}/s"
            thru = ", ".join(x for x in (_hit_text(a) for a in kit["abilities"]) if x)
        else:
            parts = []
            for a in kit["abilities"]:
                t_ = _hit_text(a)
                if not t_:
                    continue
                try:
                    aid = next(x for x in Q._kit(Q._find(eh["hero"], "hero")) if Q.slots[x]["q"]["slot"] == int(a["slot"]))
                    ch = "Channelled" in ((Q.entities[aid].get("behaviour") or {}).get("bits") or [])
                except (StopIteration, KeyError, ValueError):
                    ch = False
                if ch and r["o"] == "effect:silence" and "not interrupt" not in cond:
                    t_ += " (a channel: stops a new cast; whether it ends one already channelling: not established)"
                parts.append(t_)
            what = "his abilities " + (", ".join(parts) or "(none dealing damage)")
            thru = f"gun {kit['gun_dps']:.0f}/s, melee" if r["o"] == "effect:silence" else ""
            if r["o"] in ("effect:stun", "effect:sleep"):
                what = (f"everything: gun {kit['gun_dps']:.0f}/s, abilities " + (", ".join(parts) or "none")
                        + "; a channel is likely interrupted [inferred: not in the files]"
                        + ("; sleep ends on damage [text]" if r["o"] == "effect:sleep" else ""))
        out.append(f"DENIES {head} on {eh['hero']}: {what}" + (f"; gets through: {thru}" if thru else "")
                   + f" [{r['tag']}; damage: his build, {eh['said']}]")
    return "; ".join(out)


SELL_RATIO = 0.5   # citadel_item_sell_price_ratio [file]; full price if sold before leaving the shop area [wiki: Items]


def slot_words(D, hkey, item_keys, boons, tiers, kw, base, ck, res, an, cols, slots):
    """What a candidate needs in slots: an upgrade of an owned component takes its slot; a new item needs a free
    one. With none free: say something must be sold, and with 'sell' given, the row's headline net of that sale
    (the sold item's numbers gone, half its price back)."""
    if not slots or slots.get("free") is None:
        return ""
    new_items, cost, comps = res
    if comps:
        return "upgrade: takes its component's slot"
    if slots["free"] > 0:
        return f"needs a slot ({slots['free']} free)"
    sk = slots.get("sell")
    if not sk:
        return "NO FREE SLOT: something must be sold first (give 'sell' to see the row net of a sale)"
    if sk not in item_keys:
        return f"NO FREE SLOT; {D.shop[sk]['Name']} is not in the build, so not sold here"
    back = int(D.shop[sk]["Cost"] * SELL_RATIO)
    if not cols:
        return f"NO FREE SLOT: net of selling {D.shop[sk]['Name']} (+{back:,} back)"
    n, short = next(((n, sh) for n, sh in cols if abs(an["gains"].get(n, 0)) > 1e-9), cols[0])
    an2 = analyze_candidate(D, hkey, item_keys, boons, tiers, kw, base, ck,
                            ([k for k in new_items if k != sk], cost - back, comps))
    parts = []
    for m, sh in [(n, short)] + [(m, sh) for m, sh in BRIEF_COLS if m != n]:
        d, v0 = an2["gains"].get(m, 0), an2["old"].get(m, 0)
        # the headline, plus any other number the sale moves away from the row's own gain
        if m == n or (abs(d - an["gains"].get(m, 0)) > max(1.0, 0.02 * abs(v0)) and
                      not (m == "EHP vs this damage mix in a fight" and not base.get("damage_mix"))):
            parts.append(f"{sh} {'+' if d > 0 else ''}{f(d, 0)}" + (f" ({d / v0 * 100:+.0f}%)" if v0 else ""))
    return (f"NO FREE SLOT: net of selling {D.shop[sk]['Name']} (+{back:,} souls back, half price; full if sold "
            f"before leaving the shop area [wiki]): {', '.join(parts[:3])}, net cost {cost - back:,}. "
            f"WITHOUT THE SALE (as if a slot were free)")


def gain_brief(an, cols, A):
    """'mix EHP +254 (+23%), bullet EHP +39% [IF debuff_uptime=1; worst end (debuff_uptime=0.5) +164] [step +59]'.
    The two largest gains, plus fight damage when it moves and is not among them (Battle Vest's weapon damage
    and Point Blank's close-range damage were invisible behind two EHP numbers)."""
    out = []
    fd = [c for c in cols[2:] if c[0] == "fight total vs target"
          and abs(an["gains"][c[0]]) >= 0.04 * (abs(an["old"].get(c[0], 0)) or 1)]
    cols = list(cols[:2]) + fd
    for i, (n, short) in enumerate(cols):
        d, v0 = an["gains"][n], an["old"].get(n, 0)
        pc = f"{d / v0 * 100:+.0f}%" if v0 else ""
        out.append(f"{short} {'+' if d > 0 else ''}{f(d, 0)}" + (f" ({pc})" if pc else "") if i == 0 else f"{short} {pc or f(d, 0)}")
    if not cols:
        return ""
    t = ", ".join(out)
    # the IF tag goes on the first shown number that rests on the assumptions (Point Blank: its melee EHP is
    # flat, its fight damage rests on close_share; the tag must not drop because the flat number came first)
    for i, (n, short) in enumerate(cols):
        d = an["gains"][n]
        lo = an["low"].get(n) if an["low"] else None
        if lo is not None and abs(lo - d) > max(1.0, 0.1 * abs(d)):
            t += (f" [IF {', '.join(f'{u}={A[u]:g}' for u in an['low_at'][n])}; worst end "
                  f"({', '.join(f'{u}={v:g}' for u, v in an['low_at'][n].items())}) "
                  + (f"{short} " if i else "") + f"{'+' if lo > 0 else ''}{f(lo, 0)}"
                  + (f" (from {'+' if d > 0 else ''}{f(d, 0)})" if i else "") + "]")
            break
    n = cols[0][0]
    st = an["step"].get(n, 0) if an["step"] else 0
    if abs(st) > 0.5:
        t += f" [{'+' if st > 0 else ''}{f(st, 0)} of it is the spending step, not the item]"
    return t


def gain_text(an, n, short, A):
    """'+414 (+39%)' with its conditions: the investment-step part, the assumption it rests on and the gain at
    that assumption's low end, an unsettled rule."""
    d, v0 = an["gains"].get(n, 0), an["old"].get(n, 0)
    if abs(d) < 1e-9:
        return ""
    t = f"{short} {'+' if d > 0 else ''}{f(d, 0)}" + (f" ({d / v0 * 100:+.0f}%)" if v0 else "")
    st = an["step"].get(n, 0) if an["step"] else 0
    if abs(st) > 0.5:
        t += f" [of which {'+' if st > 0 else ''}{f(st, 0)} from the spending step, not the item]"
    lo = an["low"].get(n) if an["low"] else None
    if lo is not None and abs(lo - d) > max(1.0, 0.1 * abs(d)):
        t += (f" [IF {', '.join(f'{u}={A[u]:g}' for u in an['low_at'][n])}; at the worse end, "
              f"{', '.join(f'{u}={v:g}' for u, v in an['low_at'][n].items())}: {'+' if lo > 0 else ''}{f(lo, 0)}]")
    return t


BRIEF_COLS = (("EHP vs this damage mix in a fight", "mix EHP"), ("EHP vs bullet in a fight", "bullet EHP"),
              ("EHP vs spirit in a fight", "spirit EHP"), ("EHP vs melee in a fight", "melee EHP"),
              ("fight total vs target", "fight damage"))


def shared_component_words(D, item_keys, cands):
    """Candidates that upgrade the same owned component: only one of them gets the discount (2026-12-14: Fortitude
    and Colossus both build from Extra Health; owning one leaves the other at full price) [file: Components;
    record: an upgrade pays the difference over the owned component]."""
    by = {}
    for cname in cands:
        try:
            ck, res = _candidate(D, item_keys, cname)
        except SystemExit:
            continue
        if isinstance(res, str):
            continue
        for comp in res[2]:
            by.setdefault(comp, []).append(ck)
    out = {}
    for comp, ks in by.items():
        if len(ks) < 2:
            continue
        for k in ks:
            others = [D.shop[x]["Name"] for x in ks if x != k]
            out.setdefault(k, []).append(
                f"SHARES your {D.shop[comp]['Name']} with {', '.join(others)}: buy one and the other costs its full "
                f"list price ({', '.join(format(D.shop[x]['Cost'], ',') for x in ks if x != k)}) [file]")
    return out


def print_compare_brief(D, hkey, item_keys, boons, tiers, cands, kw, slots=None):
    """The live form: one line per candidate (cost, the two largest gains with what each rests on, immunity,
    what is not valued), aimed at about 1.5k characters for five candidates. The long form is 'detail'."""
    base = compute(D, hkey, item_keys, boons, tiers, **kw)
    A0 = base["A"]
    print(f"COMPARE (brief), each row alone vs the current build (alternatives: do not add rows); order as given, "
          f"not ranked; IF = rests on a fight assumption, not comparable with a flat stat."
          + (" No enemy shred assumed." if base.get("enemy_shred") is None else ""))
    shared = shared_component_words(D, item_keys, cands)
    for cname in cands:
        ck, res = _candidate(D, item_keys, cname)
        name = D.shop[ck]["Name"]
        if isinstance(res, str):
            print(f"- {name}: {res}"); continue
        an = analyze_candidate(D, hkey, item_keys, boons, tiers, kw, base, ck, res)
        cols = [(n, sh) for n, sh in BRIEF_COLS if n in an["gains"] and abs(an["gains"][n]) > 1e-9
                and not (n == "EHP vs this damage mix in a fight" and not base.get("damage_mix"))]
        # the mix first when given, then the largest relative gains
        cols.sort(key=lambda x: (x[0] != "EHP vs this damage mix in a fight",
                                 -abs(an["gains"][x[0]]) / (abs(an["old"].get(x[0], 0)) or 1)))
        bits = [gain_brief(an, cols, A0)]
        if an["immune"]:
            bits.insert(0, immune_words(an["R"]).split(" [")[0] + " (not in EHP)")
        if an["heal"] > 1e-9:
            bits.append(f"active heal {f(an['heal'], 0)} if pressed")
        nv = an["notval"] + [x.split(" (")[0] for x in an["cv"]
                             if not (an["deny"] and x.startswith("crowd control"))]
        if nv:
            bits.append("not valued: " + ", ".join(nv[:3]))
        if an["rules"]:
            bits.append("*unsettled: " + ", ".join(an["rules"]))
        if an["path"]:
            bits.append(an["path"].split(", not owned")[0])
        if an["clears"]:
            bits.append("threshold " + an["clears"])
        if an["hitnote"]:
            bits.append(an["hitnote"])
        # what the item does to the enemy, next to its numbers (an item valued for what it denies must not show
        # as a small number beside a big one without it)
        bits[1:1] = an["cuts"] + ([an["deny"]] if an["deny"] else [])
        bits += shared.get(ck, [])
        sw = slot_words(D, hkey, item_keys, boons, tiers, kw, base, ck, res, an, cols, slots)
        if sw:
            bits.insert(0, sw) if sw.startswith("NO FREE") else bits.append(sw)
        pay = f"{an['cost']:,}" + (f" (replaces {', '.join(D.shop[c]['Name'] for c in an['comps'])})" if an["comps"] else "")
        print(f"- {name} {pay}: " + ("; ".join(b for b in bits if b) or "no change in these numbers"))


def print_compare_compact(D, hkey, item_keys, boons, tiers, cands, kw, slots=None):
    """One row per candidate: the change in the headline numbers, then one line of what else changed and what
    the numbers rest on. The assumptions are listed once at the end."""
    base = compute(D, hkey, item_keys, boons, tiers, **kw)
    A0 = base["A"]
    old = {n: v for n, v, _ in metric_rows(base)}
    nd = {n: d for n, _, d in metric_rows(base)}
    print(f"\nCOMPARE for {base['hero']} at {boons} boons (souls held fixed) | current items: "
          + (", ".join(D.shop[k]["Name"] for k in item_keys) or "none"))
    print("  " + target_words(kw))
    print("  " + ALTERNATIVES + "; order as given, not ranked. CONDITIONAL GAIN = rests on fight assumptions "
          "(the line says which, and the gain at the worse end of their ranges): not comparable with a flat stat")
    # equal EHP columns (two resists that happen to match) are printed once, with why, not as four equal numbers
    groups = {}
    for n, short in COMPACT_COLS:
        if n in old:
            key = round(old[n]) if short.startswith("EHP") else (n,)
            groups.setdefault(key, []).append(short)
    now = []
    for key, shorts in groups.items():
        n = next(n for n, sh in COMPACT_COLS if sh == shorts[0])
        if len(shorts) > 1:
            kinds = " = ".join(sh.replace("EHP ", "").replace(" fight", "") for sh in shorts)
            now.append(f"EHP {kinds} fight {f(old[n], 0)} (the same: equal resist against these types)")
        else:
            now.append(f"{shorts[0]} {f(old[n], 0)}")
    print("  now: " + "; ".join(now)
          + f"; bullet resist {base['bullet_resist'] * 100:.1f}%, spirit resist {base['spirit_resist'] * 100:.1f}%, "
            f"melee resist {base['melee_resist'] * 100:.0f}% on top of bullet resist (bullet resist also reduces melee "
            f"[wiki]; bullet immunity does not)")
    if base["bullet_immune_s"] > 1e-9 or base["all_immune_s"] > 1e-9:
        print(f"  now, owned immunity (not in the EHP numbers): {immune_words(base)}")
    print("  " + shred_words(base))
    for line in conditional_lines(base):
        print("  now, " + line)
    results, used_all, any_immune = [], set(), []
    shared = shared_component_words(D, item_keys, cands)
    for cname in cands:
        ck, res = _candidate(D, item_keys, cname)
        if isinstance(res, str):
            results.append((ck, res, None, None, None)); continue
        new_items, cost, comps = res
        R = compute(D, hkey, new_items, boons, tiers, **kw)
        new = {n: v for n, v, _ in metric_rows(R)}
        used = {n for e in R["effects"] if e["key"] == ck for n in e["uses"] if n not in NO_RANGE and n in ASSUMPTIONS}
        if any("damage in a fight" in n and abs(v - old.get(n, v)) > 1e-9 for n, v in new.items()):
            used.add("ability_hit_rate")
        if abs(R["melee_fight_damage"] - base["melee_fight_damage"]) > 0.5:
            used.add("melee_hits")
        used_all |= used
        results.append((ck, (cost, comps), R, new, sorted(used)))
    cols = [(n, short) for n, short in COMPACT_COLS
            if any(r[3] and abs(r[3].get(n, 0) - old.get(n, 0)) > 1e-9 for r in results)]
    print("  " + f"{'candidate':26} {'you pay':>7} " + " ".join(f"{short:>17}" for _, short in cols))
    for ck, res, R, new, used in results:
        name = D.shop[ck]["Name"]
        if R is None:
            print(f"  + {name}: {res}"); continue
        cost, comps = res
        cells = []
        for n, _ in cols:
            v0, v1 = old.get(n, 0), new.get(n, 0)
            d = v1 - v0
            cells.append(f"{'+' if d > 0 else ''}{f(d, 0)}" + (f" ({d / v0 * 100:+.0f}%)" if v0 and abs(d) > 1e-9 else "")
                         if abs(d) > 1e-9 else "-")
        immune = (abs(R["bullet_immune_s"] - base["bullet_immune_s"]) > 1e-9
                  or abs(R["all_immune_s"] - base["all_immune_s"]) > 1e-9)
        print(f"  + {name[:24]:24} {cost:>7,} " + " ".join(f"{c:>17}" for c in cells)
              + (f"  (replaces {', '.join(D.shop[c]['Name'] for c in comps)})" if comps else "")
              + ("  [IMMUNITY: not ranked on EHP]" if immune else "")
              + (f"  *rests on unsettled rule {', '.join(sorted(R['rules'] - base['rules']))}"
                 if R["rules"] - base["rules"] else ""))
        if immune:
            any_immune.append(name)
            print(f"      IMMUNITY, NOT IN THESE EHP NUMBERS: {immune_words(R)}. Damage that lands inside the window "
                  f"is avoided whole; EHP cannot price seconds, so the EHP cells above show only its other stats and "
                  f"this row does not compare with resist rows on EHP. Weigh it by when the enemy's damage lands "
                  f"(burst inside the window vs steady damage).")
        # the other numbers it moves, largest first (percent rows in points)
        shown = {n for n, _ in cols}
        other = []
        for n, v1 in new.items():
            v0 = old.get(n, 0)
            if n in shown or n.startswith(("EHP vs", "seconds immune")) or abs(v1 - v0) < 1e-9 or n.endswith(" vs target") and n[:-10] in new \
                    and abs(new[n[:-10]] - old.get(n[:-10], 0)) > 1e-9:
                continue
            size = abs(v1 - v0) / abs(v0) if v0 and "%" not in n else abs(v1 - v0) / 100 if "%" in n else 1.0
            other.append((size, f"{n} {f(v0, nd.get(n, 1))} -> {f(v1, nd.get(n, 1))}"))
        other.sort(key=lambda x: -x[0])
        bits = [t for _, t in other[:3]] + ([f"+{len(other) - 3} more"] if len(other) > 3 else [])
        notes = [x for x in (("also: " + "; ".join(bits)) if bits else "",
                             ("rests on: " + ", ".join(used)) if used else "",
                             ("no number for: " + "; ".join(cannot_value(D, ck))) if cannot_value(D, ck) else "",
                             ("unsettled rules: " + ", ".join(sorted(R["rules"] - base["rules"]))) if R["rules"] - base["rules"] else "")
                 if x]
        for line in conditional_lines(R):
            if line not in conditional_lines(base):
                notes.append(line.replace("conditional: ", "conditional, "))
        an = analyze_candidate(D, hkey, item_keys, boons, tiers, kw, base, ck, _candidate(D, item_keys, name)[1])
        if an["step"]:
            st = next(((short, an["step"][n]) for n, short in cols if abs(an["step"].get(n, 0)) > 0.5), None)
            notes.insert(0, f"SPENDING STEP (not the item): {an['step']['_what']}"
                         + (f"; {st[0]} {'+' if st[1] > 0 else ''}{f(st[1], 0)} of the row" if st else ""))
        for n, short in cols:
            d, lo = an["gains"].get(n, 0), (an["low"] or {}).get(n)
            if lo is not None and abs(d) > 1e-9 and abs(lo - d) > max(1.0, 0.1 * abs(d)):
                notes = [x for x in notes if not x.startswith("rests on: ")]
                notes.insert(0, f"CONDITIONAL GAIN: {short} {'+' if d > 0 else ''}{f(d, 0)} IF "
                             f"{', '.join(f'{u}={A0[u]:g}' for u in an['low_at'][n])}; at the worse end of their "
                             f"ranges ({', '.join(f'{u}={v:g}' for u, v in an['low_at'][n].items())}) "
                             f"{'+' if lo > 0 else ''}{f(lo, 0)}")
                break
        if an["notval"]:
            notes.append("not valued in these numbers: " + ", ".join(an["notval"]))
            notes = [x if not x.startswith("also: ") else "also: " + "; ".join(
                b for b in x[6:].split("; ") if not any(b.startswith(n + " ") for n, _ in NOT_IN_NUMBERS)) for x in notes]
        if an["path"]:
            notes.append(an["path"])
        if an["hitnote"]:
            notes.append("enemy hits: " + an["hitnote"])
        notes[0:0] = an["cuts"] + ([an["deny"]] if an["deny"] else [])
        notes += shared.get(ck, [])
        sw = slot_words(D, hkey, item_keys, boons, tiers, kw, base, ck, _candidate(D, item_keys, name)[1], an,
                        cols, slots)
        if sw:
            notes.insert(0, sw) if sw.startswith("NO FREE") else notes.append(sw)
        if an["clears"]:
            notes.append(f"ability-hit threshold {an['clears']} (at these tiers and Spirit Power; a locked "
                         f"ability does not count)")
        if R["fight_heal_active"] - base["fight_heal_active"] > 1e-9:
            notes.append(f"heal from its active, if pressed: {f(R['fight_heal_active'] - base['fight_heal_active'], 0)} HP "
                         f"(not in EHP)")
        for x in notes:
            print(f"      {x}")
    if used_all:
        print("  assumptions behind the rows (default, low..high; change with assume): " + ", ".join(
            f"{n}={A0[n]:g} ({ASSUMPTIONS[n][1]:g}..{ASSUMPTIONS[n][2]:g})" for n in sorted(used_all)))
    if any_immune:
        print(f"  ranking: {', '.join(any_immune)} give immunity for seconds; compare them with the resist rows by "
              f"the enemy's damage timing, not by the EHP columns")
    print("  detail: per-number rows, the low..high range per row and each effect's own line are in the long form")


def print_compare(D, hkey, item_keys, boons, tiers, cands, kw):
    base = compute(D, hkey, item_keys, boons, tiers, **kw)
    A0 = base["A"]
    base_rows = metric_rows(base)
    print(f"\nCOMPARE for {base['hero']} at {boons} boons (boons held fixed: you spend souls you already have)")
    print("  current items: " + (", ".join(D.shop[k]["Name"] for k in item_keys) or "none"))
    print("  " + target_words(kw))
    print("  " + shred_words(base))
    print("  " + ALTERNATIVES + "; order as given, not ranked. A change with a low..high range rests on the "
          "assumptions listed under it and is not comparable with a flat stat")
    for line in conditional_lines(base):
        print("  now, " + line)
    for cname in cands:
        ck = D.find_item(cname)
        it = D.shop[ck]
        if ck in item_keys:
            print(f"\n+ {it['Name']}: already owned"); continue
        owned_up = [k for k in item_keys if k in D.builds_into.get(ck, ())]
        if owned_up:
            print(f"\n+ {it['Name']}: already part of {D.shop[owned_up[0]]['Name']}"); continue
        comps = [c for c in item_keys if ck in D.builds_into.get(c, ())]
        new_items = [k for k in item_keys if k not in comps] + [ck]
        cost = it["Cost"] - sum(D.shop[c]["Cost"] for c in comps)      # pay the difference [record: record_check --upgrades]
        R = compute(D, hkey, new_items, boons, tiers, **kw)
        rows = metric_rows(R)
        rep = f" (replaces {', '.join(D.shop[c]['Name'] for c in comps)})" if comps else ""
        print(f"\n+ {it['Name']} - {SLOT_NAME[it['Slot']]} T{it['Tier']}, {it['Cost']:,} souls, you pay {cost:,}{rep}  "
              f"[lines accounted for: {item_status(D, ck)}]")
        cat = SLOT_NAME[it["Slot"]]
        unit = {"Weapon": "% weapon dmg", "Vitality": "% base HP", "Spirit": " SP"}[cat]
        b0, b1 = base["investment"][cat], R["investment"][cat]
        print(f"  {cat} investment {base['spent'][cat]:,} -> {R['spent'][cat]:,} souls: bonus +{b0:g}{unit} -> +{b1:g}{unit}"
              + ("   <- SPENDING STEP crossed: part of every change below comes from the step, not the item "
                 "(any item of this slot that crosses it gets the same)" if b1 != b0 else ""))
        if b1 != b0:
            an = analyze_candidate(D, hkey, item_keys, boons, tiers, kw, base, ck, (new_items, cost, comps))
            parts = [f"{n} {'+' if an['step'][n] > 0 else ''}{f(an['step'][n], 0)}" for n in HEADLINE
                     if n in an["step"] and abs(an["step"][n]) > 0.5]
            if parts:
                print("  of the changes, from the spending step: " + "; ".join(parts))
        nv = {n: v for n, v, _ in metric_rows(R)}
        ov = {n: v for n, v, _ in base_rows}
        for n, lab in NOT_IN_NUMBERS:
            if n in nv and abs(nv[n] - ov.get(n, 0)) > 1e-9:
                print(f"  not valued in EHP / damage: {lab} {f(ov.get(n, 0), 0)} -> {f(nv[n], 0)}")
        # assumptions this item's effects use: range with all of them at their low / high end
        mine = [e for e in R["effects"] if e["key"] == ck]
        used = {n for e in mine for n in e["uses"] if n not in NO_RANGE and n in ASSUMPTIONS}
        # an item that changes an ability's fight damage: that number assumes every cast lands on the target
        old0 = {n: v for n, v, _ in base_rows}
        if any("damage in a fight" in n and abs(v - old0.get(n, v)) > 1e-9 for n, v, _ in rows):
            used.add("ability_hit_rate")
        used = sorted(used)
        lo = hi = None
        if used:
            kw_lo = dict(kw); kw_hi = dict(kw)
            kw_lo["A"] = dict(A0, **{n: ASSUMPTIONS[n][1] for n in used})
            kw_hi["A"] = dict(A0, **{n: ASSUMPTIONS[n][2] for n in used})
            lo = {n: v for n, v, _ in metric_rows(compute(D, hkey, new_items, boons, tiers, **kw_lo))}
            hi = {n: v for n, v, _ in metric_rows(compute(D, hkey, new_items, boons, tiers, **kw_hi))}
            blo = {n: v for n, v, _ in metric_rows(compute(D, hkey, item_keys, boons, tiers, **kw_lo))}
            bhi = {n: v for n, v, _ in metric_rows(compute(D, hkey, item_keys, boons, tiers, **kw_hi))}
        print(f"  {'number':40} {'now':>8} {'with':>8} {'change':>8} {'per 1k':>7}" + ("   change at low..high assumptions" if used else ""))
        new = {n: v for n, v, _ in rows}
        old = {n: v for n, v, _ in base_rows}
        grouped = {}      # per-ability rows: one line per ability (now -> with, low..high), not one row per number
        # with three or more candidates the long form keeps the headline numbers and the first rows of the rest
        # (2026-12-14: three candidates ran to 10k characters); one candidate gives every row
        cap = 5 if len(cands) > 2 else None
        shown = skipped = 0
        for name, v0, nd in base_rows:
            v1 = new.get(name, v0)
            if abs(v1 - v0) < 1e-9:
                continue
            twin = "sustained DPS" if name == "sustained DPS vs target" else \
                (name[:-len(" vs target")] if name.endswith(" vs target") and "fight" not in name else None)
            if twin and twin in old and abs(v0 - old[twin]) < 1e-9 and abs(v1 - new.get(twin, old[twin])) < 1e-9:
                continue
            per = (v1 - v0) / cost * 1000 if cost > 0 else float("nan")
            pc = f"{(v1 - v0) / v0 * 100:+.1f}%" if v0 and "%" not in name else ""     # a % row changes in points
            rng = ""
            if used and name in lo and name in blo:
                dl, dh = lo[name] - blo[name], hi[name] - bhi[name]
                if abs(dl - (v1 - v0)) > 1e-6 or abs(dh - (v1 - v0)) > 1e-6:
                    rng = f"   {dl:+,.{nd}f} .. {dh:+,.{nd}f}"
            mark = " <" if name in HEADLINE else ""
            m = re.match(r"(\[\d\] [^:]+): (.+)$", name)
            if m:
                bit = f"{m.group(2)} {f(v0, nd)} -> {f(v1, nd)} ({pc or ('+' if v1 > v0 else '') + f(v1 - v0, nd)})"
                if rng:
                    bit += f" [{rng.strip()} at low..high]"
                grouped.setdefault(m.group(1), []).append(bit)
                continue
            if cap is not None and not mark and shown >= cap:
                skipped += 1
                continue
            shown += 0 if mark else 1
            print(f"  {name[:56]:40} {f(v0, nd):>8} {f(v1, nd):>8} {(f(v1 - v0, nd) if v1 - v0 < 0 else '+' + f(v1 - v0, nd)):>8} "
                  f"{f(per, 2):>7} {pc:>6}{rng}{mark}")
        for i, (ab, bits) in enumerate(grouped.items()):
            if cap is not None and i >= 2:
                skipped += len(grouped) - 2
                break
            print(f"  {ab}: " + "; ".join(bits if cap is None else bits[:3]))
        if skipped:
            print(f"  ({skipped} more changed numbers not shown with {len(cands)} candidates: give this candidate "
                  f"alone for every row)")
        if abs(R["bullet_immune_s"] - base["bullet_immune_s"]) > 1e-9 or abs(R["all_immune_s"] - base["all_immune_s"]) > 1e-9:
            words = immune_words(R)
            if used and lo is not None:
                low = immune_words(compute(D, hkey, new_items, boons, tiers, **kw_lo))
                if low != words:
                    words += f"; at the low end: {low}"
            print(f"  immunity: {words} (seconds, not in the EHP numbers)")
        for e in mine:
            v = e["val"]
            vs = "" if isinstance(v, tuple) or e["ch"] == "info" else f" ({e['ch']} {v:+.2f})"
            print(f"  effect: {e['text']}{vs}{amark(e, A0)}")
        if used:
            print("  assumptions used (default, low..high): " + ", ".join(
                f"{n}={A0[n]:g} ({ASSUMPTIONS[n][1]:g}..{ASSUMPTIONS[n][2]:g})" for n in used))
        for k, v in R["listed"].items():
            if abs(v - base["listed"].get(k, 0)) > 1e-9:
                pass
        cv = cannot_value(D, ck)
        if cv:
            print("  no number for: " + "; ".join(cv))
        newr = R["rules"] - base["rules"]
        if newr:
            print("  * passes through unsettled rules: " + ", ".join(sorted(newr)))


# ----------------------------------------------------------------------------------------- checks
def selfcheck(D, sheets_dir):
    global CLIP_ROUNDING
    print(f"Self-check: {len(D.heroes)} playable heroes, {len(D.shop)} shop items")
    fails, mism, rows = [], [], []
    for hk, h in sorted(D.heroes.items(), key=lambda x: x[1]["Name"]):
        try:
            saved, CLIP_ROUNDING = CLIP_ROUNDING, "none"
            r0 = compute(D, hk, [], 0)
            r1 = compute(D, hk, [], 1)
            CLIP_ROUNDING = saved
            compute(D, hk, [], 35, tiers=(3, 3, 3, 3), dist=30)
        except Exception as e:  # noqa
            CLIP_ROUNDING = "round"
            fails.append(f"hero {h['Name']}: {type(e).__name__}: {e}"); continue
        w, ls, ss = h["Weapon"], h["LevelScaling"], h.get("SpiritScaling") or {}
        sp_b = ls.get("TechPower", 0)
        exp = lambda k: None if ls.get(k) is None else ls[k] + sp_b * ss.get(k, 0)
        checks = [("DPS", r0["burst_dps"], w.get("DPS")), ("SustainedDPS", r0["sustained_dps"], w.get("SustainedDPS")),
                  ("DPS/boon", r1["burst_dps"] - r0["burst_dps"], exp("DPS")),
                  ("SustainedDPS/boon", r1["sustained_dps"] - r0["sustained_dps"], exp("SustainedDPS"))]
        if D.api_heroes and hk in D.api_heroes:
            a = D.api_heroes[hk]
            checks.append(("api max_health", r0["max_health"], a["starting_stats"]["max_health"]["value"]))
            checks.append(("api HP/boon", r1["max_health"] - r0["max_health"],
                           a["standard_level_up_upgrades"].get("MODIFIER_VALUE_BASE_HEALTH_FROM_LEVEL")))
            checks.append(("api SP/boon", r1["spirit_power"] - r0["spirit_power"],
                           a["standard_level_up_upgrades"].get("MODIFIER_VALUE_TECH_POWER")))
        slug = re.sub(r"[^a-z0-9]+", "-", h["Name"].lower()).strip("-")
        sp = os.path.join(sheets_dir, slug + ".md")
        if os.path.exists(sp):
            m = re.search(r"DPS ([\d.]+) \(sustained ([\d.]+)\)", open(sp, encoding="utf-8", errors="replace").read())
            if m:
                checks.append(("sheet DPS", round(r0["burst_dps"], 1), float(m.group(1))))
                checks.append(("sheet sustained", round(r0["sustained_dps"], 1), float(m.group(2))))
        bad = []
        for name, mine, ref in checks:
            if ref is None:
                continue
            tol = max(0.05, abs(ref) * 0.002) if "sheet" not in name else 0.11
            if abs(mine - ref) > tol:
                bad.append(f"{name} calc {mine:.3f} vs {ref:.3f}")
        rows.append((h["Name"], r0["burst_dps"], w.get("DPS"), r0["sustained_dps"], w.get("SustainedDPS"), len(checks), bad))
        if bad:
            mism.append(f"{h['Name']}: " + "; ".join(bad))
    print(f"\n{'hero':22} {'DPS calc':>9} {'file':>8} {'sust calc':>10} {'file':>8} checks  result")
    for n, a, b, c, d, nc, bad in rows:
        print(f"{n:22} {a:9.2f} {b:8.2f} {c:10.2f} {d:8.2f} {nc:6}  {'OK' if not bad else 'MISMATCH'}")
    print(f"\nheroes checked: {len(rows)}, with mismatches: {len(mism)}, failed to load: {len(fails)}")
    for m in mism:
        print("  MISMATCH " + m)
    fails += mism
    for hk, h in D.heroes.items():
        if not D.acards.get(hk):
            fails.append(f"hero {h['Name']}: no ability card")
    for k, it in D.shop.items():
        if not D.icards.get(k):
            fails.append(f"item {it['Name']}: no item card")
    # items: every line accounted for, and every item computes
    status = {"innate": [], "model": [], "gaps": []}
    nv_count = 0
    ref = next(iter(D.heroes))
    for k, it in sorted(D.shop.items(), key=lambda x: x[1]["Name"]):
        try:
            compute(D, ref, [k], 20, dist=25, target_br=20, target_sr=20, target_dr=20)
            st = item_status(D, k)
            status[st].append(it["Name"])
            if st == "gaps":
                fails.append(f"item {it['Name']}: lines not accounted for: {', '.join(coverage(D, k)[0])}")
            nv_count += bool(cannot_value(D, k))
        except Exception as e:  # noqa
            import traceback
            fails.append(f"item {it['Name']}: {type(e).__name__}: {e} @ {traceback.format_exc().splitlines()[-3].strip()}")
    print(f"\nitems loaded: {sum(len(v) for v in status.values())} of {len(D.shop)}")
    print(f"  only unconditional lines (generic)      {len(status['innate']):3}")
    print(f"  with an item model (conditional lines)  {len(status['model']):3}")
    print(f"  with lines not accounted for            {len(status['gaps']):3}" + (": " + ", ".join(status["gaps"]) if status["gaps"] else ""))
    print(f"  items with at least one 'no number for' entry: {nv_count}")
    # upgrade rule
    ref_h = next(k for k, h in D.heroes.items() if h["Name"] == "Haze")
    for owned, alone in ((["Headshot Booster", "Headhunter"], "Headhunter"),
                         (["Extra Spirit", "Boundless Spirit"], "Boundless Spirit")):
        both = compute(D, ref_h, [D.find_item(n) for n in owned], 14)
        one = compute(D, ref_h, [D.find_item(alone)], 14)
        same = all(both[m] == one[m] for m, _, _ in METRICS) and both["spent"] == one["spent"]
        print(f"upgrade rule: {' + '.join(owned)} == {alone} alone: {'OK' if same else 'MISMATCH'}")
        if not same:
            fails.append(f"upgrade rule: {' + '.join(owned)} differs from {alone} alone")
    print()
    fails += [f"structured cross-check: {d}" for d in structured_crosscheck(D)]
    try:
        fails += tooltip_checks(D)
    except Exception as e:  # noqa  (a missing card makes the tooltip arithmetic impossible)
        fails.append(f"tooltip checks could not run: {type(e).__name__}: {e}")
    print(f"\nfailures: {len(fails)}")
    for x in fails:
        print("  FAIL " + x)
    return not fails


def structured_crosscheck(D, verbose=True):
    """Every ability with a cooldown item, a duration item, a range item and a charge item, against
    ontology/structured query.ability_numbers (read only). Returns the list of differences."""
    try:
        sys.path.insert(0, PROJECT)
        from ontology.structured import query as Q
    except Exception as e:  # noqa
        print(f"  structured cross-check skipped: {type(e).__name__}: {e}")
        return []
    items = [D.find_item(n) for n in ("Superior Cooldown", "Superior Duration", "Greater Expansion", "Extra Charge")]
    state = dict(cdr_pct=20, duration_pct=28, range_pct=30, radius_pct=30, bonus_charges=1)
    # the state above = those four cards: CDR 20, duration 28, range and radius 30, +1 charge [file]
    diffs, n_ab, n_f = [], 0, 0
    for hk, h in sorted(D.heroes.items(), key=lambda x: x[1]["Name"]):
        for tiers in ((0, 0, 0, 0), (3, 3, 3, 3)):
            R = compute(D, hk, items, 0, tiers=tiers, no_invest=True)    # 0 boons: query has no boon scaling
            for a in R["abilities"]:
                slug = lambda x: re.sub(r"[^a-z0-9]+", "_", x.lower()).strip("_")
                try:
                    res = Q.ability_numbers(a["name"], spirit=a["sp_eff"], tier=a["tier"], **state)
                except ValueError:      # a name two heroes share (Silver's forms): use the entity id
                    try:
                        res = Q.ability_numbers(f"ability:{slug(h['Name'])}_{slug(a['name'])}", spirit=a["sp_eff"],
                                                tier=a["tier"], **state)
                    except Exception as e:  # noqa
                        diffs.append(f"{h['Name']} {a['name']}: query failed ({type(e).__name__}: {e})")
                        continue
                n_ab += 1
                for p in res["properties"]:
                    fk, qv = p.get("field"), p.get("value")
                    if fk not in a["fields"] or not isinstance(qv, (int, float)):
                        continue
                    n_f += 1
                    cv = a["fields"][fk]
                    if abs(cv - qv) > max(1e-3, abs(qv) * 1e-4):
                        diffs.append(f"{h['Name']} [{a['slot']}] {a['name']} T{a['tier']} {fk}: calc {cv:.4g} vs structured {qv:.4g}")
    if verbose:
        print(f"  structured cross-check (with Superior Cooldown, Superior Duration, Greater Expansion, Extra Charge; "
              f"T0 and T3): {n_ab} ability states, {n_f} fields, {len(diffs)} differ")
        for d in diffs[:40]:
            print("    differs: " + d)
        if len(diffs) > 40:
            print(f"    ... {len(diffs) - 40} more")
    return diffs


def card_value(D, item, key):
    for k, p, *_ in IM.card_props(D.icards[D.find_item(item)]):
        if k == key:
            return IM.num(p.get("Value"))
    raise KeyError(key)


def tooltip_checks(D):
    """The calculator's change to a stat equals the card's stated value; ability arithmetic matches the card."""
    print("\nTooltip checks (investment switched off so only the item's own line moves the number)")
    fails = []
    hk = D.find_hero("Haze")
    A = {"fight_s": 10, "hp_below_50": 0}     # Bullet Resilience's below-50% line off: only the innate 35% moves
    def R(items, hero=None, **kw):
        return compute(D, hero or hk, [D.find_item(i) for i in items], 10, no_invest=True, A=A, **kw)
    base = R([])
    sv = lambda r: r["abilities"][1]
    cases = []
    # stat items: (item, metric, expected change)
    cases.append(("Extra Health", "max_health", base["max_health"] + card_value(D, "Extra Health", "BonusHealth")))
    cases.append(("Extra Spirit", "spirit_power", base["spirit_power"] + card_value(D, "Extra Spirit", "TechPower")))
    cases.append(("Rapid Rounds", "rps", base["rps"] * (1 + card_value(D, "Rapid Rounds", "BonusFireRate") / 100)))
    cases.append(("Bullet Resilience", "bullet_resist", 1 - (1 - base["bullet_resist"]) * (1 - card_value(D, "Bullet Resilience", "BulletResist") / 100)))
    cases.append(("Extra Regen", "regen", base["regen"] + card_value(D, "Extra Regen", "BonusHealthRegen")))
    cases.append(("Glass Cannon", "bullet", base["base_bullet"] * (1 + card_value(D, "Glass Cannon", "BaseAttackDamagePercent") / 100)))
    cases.append(("Debuff Reducer", "debuff_resist", card_value(D, "Debuff Reducer", "StatusResistancePercent") / 100))
    for item, m, exp in cases:
        got = R([item])[m]
        ok = abs(got - exp) < 1e-6
        print(f"  {item:22} {m:15} calc {got:10.4f}  card arithmetic {exp:10.4f}  {'OK' if ok else 'MISMATCH'}")
        if not ok:
            fails.append(f"tooltip {item} {m}: {got} vs {exp}")
    # ability timers: Haze slot 2 (Smoke Bomb? whatever it is) with Superior Cooldown / Duration / Greater Expansion
    def ab_check(item, field, card_key, op, hero=None):
        r = R([item], hero)
        a0, a1 = R([], hero)["abilities"], r["abilities"]
        for x0, x1 in zip(a0, a1):
            v0, v1 = x0[field], x1[field]
            if v0 is None:
                continue
            v0 = v0[1] if isinstance(v0, tuple) else v0
            v1 = v1[1] if isinstance(v1, tuple) else v1
            exp = op(v0, card_value(D, item, card_key) / 100)
            ok = abs(v1 - exp) < 1e-6
            print(f"  {item:22} [{x0['slot']}] {x0['name'][:18]:18} {field:10} {v0:7.2f} -> calc {v1:7.2f}  card arithmetic {exp:7.2f}  {'OK' if ok else 'MISMATCH'}")
            if not ok:
                fails.append(f"tooltip {item} {x0['name']} {field}")
            return
    ab_check("Superior Cooldown", "cooldown", "CooldownReduction", lambda v, p: v * (1 - p))
    ab_check("Superior Duration", "duration", "BonusAbilityDurationPercent", lambda v, p: v * (1 + p))
    ab_check("Greater Expansion", "cast_range", "TechRangeMultiplier", lambda v, p: v * (1 + p), D.find_hero("Seven"))
    # Mystic Shot proc = 40 + 0.9 x SP at a chosen SP (Extra Spirit + Improved Spirit build)
    r = compute(D, hk, [D.find_item("Mystic Shot"), D.find_item("Improved Spirit")], 10, no_invest=True, A=A)
    e = next(x for x in r["effects"] if x["item"] == "Mystic Shot" and x["ch"] == "gun_extra")
    n = IM.fight_count(10, lambda t: 1 + int(t // 8))   # 1.7: fights of 5-15 s, a second proc after 8 s
    exp = (40 + 0.9 * r["spirit_power"]) * n / 10
    ok = abs(e["val"][1] - exp) < 1e-6
    print(f"  Mystic Shot at SP {r['spirit_power']:.1f}: {e['val'][1]:.3f}/s, card 40 + 0.9 x SP, {n} procs in 10 s = {exp:.3f}/s  {'OK' if ok else 'MISMATCH'}")
    if not ok:
        fails.append("tooltip Mystic Shot")
    # ability damage vs the separate ability-data.json values (base and spirit coefficient), all heroes, T0
    ad = load_json(os.path.join(D.data_dir, "json", "ability-data.json"))
    seen = agree = 0
    bad = []
    for hk2 in D.heroes:
        for slot, c in (D.acards.get(hk2) or {}).items():
            if not isinstance(c, dict) or not c.get("Key"):
                continue
            raw = ad.get(c["Key"]) or {}
            for k, p in ability_props(c).items():
                if p["type"] != "tech_damage" or not p["k"]:
                    continue
                rv = raw.get(k)
                if not isinstance(rv, dict):
                    continue
                seen += 1
                rk = sum(num(s.get("Value")) or 0 for s in scales(rv.get("Scale")) if s.get("Type") == "spirit")
                if abs((num(rv.get("Value")) or 0) - p["base"]) < 1e-6 and abs(rk - p["k"]) < 1e-6:
                    agree += 1
                else:
                    bad.append(f"{D.heroes[hk2]['Name']} {c.get('Name')} {k}: card {p['base']}+{p['k']}xSP, ability-data {rv.get('Value')}+{rk}xSP")
    print(f"  ability damage lines, card vs ability-data.json (base and SP coefficient): {agree} of {seen} agree")
    for b in bad[:10]:
        print("    differs: " + b)
    # Seven Static Charge worked example from timers.md: T3 stun 2.0 s; Duration Extender imbued +22% -> 2.44 s;
    # target 25% debuff resist -> 1.83 s
    s7 = D.find_hero("Seven")
    slot = next(s for s, c in D.acards[s7].items() if isinstance(c, dict) and c.get("Name") == "Static Charge")
    r = compute(D, s7, [D.find_item("Duration Extender")], 10, tiers=(3, 3, 3, 3), imbue={D.find_item("Duration Extender"): int(slot)},
                target_dr=25, no_invest=True)
    a = next(x for x in r["abilities"] if x["name"] == "Static Charge")
    st = next(x for x in a["durations"] if x["key"] == "StunDuration")
    ok = abs(st["value"] - 2.44) < 0.005 and abs(st["vs_target"] - 1.83) < 0.005
    print(f"  Static Charge T3 + Duration Extender vs 25% debuff resist: stun {st['value']:.3f}s, vs target {st['vs_target']:.3f}s "
          f"(timers.md example 2.44 / 1.83)  {'OK' if ok else 'MISMATCH'}")
    if not ok:
        fails.append("timers.md Static Charge example")
    dl = [x for x in a["durations"] if "Delay" in x["key"]]
    for x in dl:
        print(f"    {x['name']} {x['value']:.2f}s, vs target {x['vs_target']} (debuff resist does not shorten delays [wiki])")
    return fails


def item_notes(D):
    """Markdown, one entry per shop item: lines counted as plain stats, what the conditional lines become (on
    Haze at 20 boons with default assumptions), what has no number, hidden lines. Used for calc/MODEL_NOTES.md."""
    hk = D.find_hero("Haze")
    out = []
    for slot in ("Weapon", "Armor", "Tech"):
        out.append(f"\n## {SLOT_NAME[slot]}\n")
        for k, it in sorted(((k, v) for k, v in D.shop.items() if v["Slot"] == slot), key=lambda x: (x[1]["Tier"], x[1]["Name"])):
            gen, gnv, hidden, rest = item_lines(D, k)
            R = compute(D, hk, [k], 20, target_br=20, target_sr=20)
            lines = [f"### {it['Name']} (T{it['Tier']}, {it['Cost']:,})"]
            if gen:
                lines.append("- stats: " + ", ".join(f"{D.label(x)} {p_.get('Value')}{D.unit(x)}" for x, p_ in gen))
            eff = [e for e in R["effects"] if e["key"] == k]
            for e in eff:
                tag = []
                if e["uses"]:
                    tag.append("assumes " + ", ".join(e["uses"]))
                if e["rules"]:
                    tag.append("rule " + ", ".join(r.split(" ")[0] for r in e["rules"]))
                lines.append(f"- {e['text']}" + (f" ({'; '.join(tag)})" if tag else ""))
            for c in cannot_value(D, k):
                lines.append(f"- no number: {c}")
            out.append("\n".join(lines) + "\n")
    return "\n".join(out)


# ----------------------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description="Naive Deadlock stat calculator (see the ASSUMPTIONS block at the top).")
    ap.add_argument("hero", nargs="?", help="hero name, e.g. Haze, 'Lady Geist', hero_atlas")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--souls", type=int, help="total souls earned (sets boons). Default: total cost of --items")
    g.add_argument("--level", type=int, help="hero level 1-36 (level 1 = 0 boons)")
    ap.add_argument("--items", nargs="*", default=[], help="owned items, by name")
    ap.add_argument("--compare", nargs="*", default=[], help="candidate items to add, one at a time")
    ap.add_argument("--brief", action="store_true", help="with --compare: one line per candidate (live use)")
    ap.add_argument("--locked", type=int, nargs="*", default=[],
                    help="ability slots 1-4 not unlocked yet (same as L in --tiers)")
    ap.add_argument("--tiers", default=None, help="ability upgrade tiers for abilities 1-4, e.g. 1,2,0,1 (not given: "
                    "0,0,0,0 is assumed and said so)")
    ap.add_argument("--imbue", nargs="*", default=[], help="imbue targets, 'Item:slot' or 'Item:Ability name', e.g. "
                    "'Duration Extender:2' or 'Mystic Expansion:Radiant Daggers'")
    ap.add_argument("--damage-mix", default=None, help="damage you take, by type, e.g. bullet=54,spirit=40,melee=6 "
                    "(any scale): adds effective HP against that mix")
    ap.add_argument("--pickups", default=None, help="permanent map pickups taken, e.g. health=40,spirit_power=5,"
                    "weapon_pct=8 (keys: " + ", ".join(PICKUP_CHANNELS) + "; move_speed and clip_pct are not modelled)")
    ap.add_argument("--compact", action="store_true", help="with --compare: one row per candidate, no full report")
    ap.add_argument("--assume", nargs="*", default=[], help="override assumptions, name=value (see --assumptions)")
    ap.add_argument("--assumptions", action="store_true", help="list the assumption table and exit")
    ap.add_argument("--range", type=float, dest="dist", help="distance in metres for gun falloff (sets close_share)")
    ap.add_argument("--target", help="enemy hero: its max HP, resists, debuff resist and headshot reduction are used")
    ap.add_argument("--target-souls", type=int, help="enemy souls (default: yours)")
    ap.add_argument("--free-slots", type=int, help="free item slots now (0 = full: new items need a sale)")
    ap.add_argument("--sell", help="the item you would sell for a slot when none is free")
    ap.add_argument("--target-tiers", help="the target's ability tiers 1-4, e.g. 2,1,1,3 (its hits for Spellbreaker)")
    ap.add_argument("--target-items", nargs="*", default=[], help="enemy items")
    ap.add_argument("--attacker-items", nargs="*", default=None,
                    help="items of the enemies hitting you: their resist shred is applied to your resists (default: "
                         "--target-items when given, said so; give with no names for none)")
    ap.add_argument("--enemy-shred", default=None,
                    help="resist shred on you as a figure, e.g. bullet=10,spirit=18 (several sources: spirit=8+10); "
                         "added to the attacker items' shred")
    ap.add_argument("--target-bullet-resist", type=float, default=None, help="enemy bullet resist %% (overrides --target)")
    ap.add_argument("--target-spirit-resist", type=float, default=None, help="enemy spirit resist %% (overrides --target)")
    ap.add_argument("--target-debuff-resist", type=float, default=None, help="enemy debuff resist %% (overrides --target)")
    ap.add_argument("--target-hp", type=float, default=None, help="enemy max health (overrides --target)")
    ap.add_argument("--target-crit-reduction", type=float, default=None, dest="target_crit",
                    help="enemy headshot damage reduction %% (CritDamageReceivedPercent: Seven 55, Rem 10...)")
    ap.add_argument("--barrier", type=float, default=0.0, help="barrier HP to include in effective HP")
    ap.add_argument("--data", default=DEFAULT_DATA, help="deadlock-data/data folder")
    ap.add_argument("--api", default=DEFAULT_API, help="deadlock-api assets folder (heroes.json), used by --selfcheck")
    ap.add_argument("--sheets", default=DEFAULT_SHEETS, help="out/heroes folder, used by --selfcheck")
    ap.add_argument("--list-heroes", action="store_true")
    ap.add_argument("--list-items", action="store_true")
    ap.add_argument("--selfcheck", action="store_true", help="load every hero and item; compare DPS with file values")
    ap.add_argument("--item-notes", action="store_true", help="print, per item, what is modelled and how (markdown)")
    a = ap.parse_args(argv)
    if a.assumptions:
        print(f"{'name':20} {'default':>8} {'low':>6} {'high':>6}  meaning")
        for n, (d, lo, hi, m) in ASSUMPTIONS.items():
            print(f"{n:20} {d:>8g} {lo:>6g} {hi:>6g}  {m}")
        return

    D = Data(a.data, a.api)
    if a.list_heroes:
        print("\n".join(sorted(h["Name"] for h in D.heroes.values()))); return
    if a.list_items:
        for v in sorted(D.shop.values(), key=lambda v: (v["Slot"], v["Tier"], v["Name"])):
            print(f"{SLOT_NAME[v['Slot']]:8} T{v['Tier']} {v['Cost']:5}  {v['Name']}")
        return
    if a.item_notes:
        print(item_notes(D)); return
    if a.selfcheck:
        sys.exit(0 if selfcheck(D, a.sheets) else 1)
    if not a.hero:
        ap.error("give a hero (or --list-heroes / --selfcheck)")
    hk = D.find_hero(a.hero)
    keys = []
    for n in a.items:
        k = D.find_item(n)
        if k in keys:
            raise SystemExit(f"'{D.shop[k]['Name']}' listed twice")
        keys.append(k)
    keys, notes = D.collapse_components(keys)
    for n in notes:
        print("note: " + n)
    if a.level:
        souls = D.souls_for_level(a.level)
    elif a.souls is not None:
        souls = a.souls
    else:
        souls = sum(D.shop[k]["Cost"] for k in keys)
    boons = D.boons_from_souls(souls)
    if not a.level and a.souls and a.souls >= 1000 and a.souls % 1000 == 0:
        lo_b, hi_b = D.boons_from_souls(max(0, souls - 500)), D.boons_from_souls(souls + 499)
        if lo_b != hi_b:
            print(f"note: souls {souls:,} look rounded (the scoreboard shows 1k steps): boons {lo_b}-{hi_b} fit it, "
                  f"{boons} used; max health and ability scaling move with boons. Give the level when it is known.")
    if a.tiers is None:
        tiers = (0, 0, 0, 0)
        print("note: ABILITY TIERS NOT GIVEN: assumed 0,0,0,0 with all four abilities unlocked (the ultimate "
              "included)" + ("." if a.brief else ". Ability damage, cooldowns and items that need a big ability hit "
              "(Tankbuster, Mystic Burst) read as at T0; give the tiers (and a locked ability as L) for the real "
              "numbers."))
    else:
        try:
            tiers = tuple(-1 if x.strip().upper() in ("L", "-1", "LOCKED", "X") else int(x) for x in a.tiers.split(","))
            if len(tiers) != 4 or any(t not in (-1, 0, 1, 2, 3) for t in tiers):
                raise ValueError
        except ValueError:
            raise SystemExit(f"tiers must be four values 0-3 (or L for not unlocked) for abilities 1-4, e.g. "
                             f"1,2,0,L (got '{a.tiers}')")
    for sl in a.locked or []:
        if sl not in (1, 2, 3, 4):
            raise SystemExit(f"locked abilities are slots 1-4 (got {sl})")
        tiers = tuple(-1 if i + 1 == sl else t for i, t in enumerate(tiers))
    if any(t < 0 for t in tiers):
        nm = [((D.acards.get(hk) or {}).get(str(i + 1)) or {}).get("Name", f"ability {i + 1}")
              for i, t in enumerate(tiers) if t < 0]
        print(f"note: NOT UNLOCKED: {', '.join(nm)}: no damage or casts from it, and items that need an ability hit "
              f"cannot use it.")
    A = {}
    for s in a.assume:
        n, _, v = s.partition("=")
        if n not in ASSUMPTIONS:
            raise SystemExit(f"unknown assumption '{n}'. Known: {', '.join(ASSUMPTIONS)}.")
        try:
            A[n] = float(v)
        except ValueError:
            raise SystemExit(f"assumption {n} needs a number, e.g. {n}={ASSUMPTIONS[n][0]:g} (got '{s}')")
    imbue = {}
    for s in a.imbue:
        k, slot = parse_imbue(D, hk, s)
        if slot is not None:
            imbue[k] = slot
    for k in keys:
        if D.shop[k].get("IsImbue") and k not in imbue:
            s1 = int(A.get("imbue_slot", ASSUMPTIONS["imbue_slot"][0]))
            nm = ((D.acards.get(hk) or {}).get(str(s1)) or {}).get("Name", f"ability {s1}")
            print(f"note: IMBUE TARGET NOT GIVEN for {D.shop[k]['Name']}: ASSUMED ability {s1} ({nm}). Its numbers "
                  f"below apply to that ability; give imbue '{D.shop[k]['Name']}:<slot or ability name>'.")
    mix = None
    if a.damage_mix:
        mix = {}
        for part in a.damage_mix.replace(" ", "").split(","):
            n, _, v = part.partition("=")
            if n not in ("bullet", "spirit", "melee", "other"):
                raise SystemExit(f"damage mix takes bullet, spirit, melee (and other) shares, e.g. "
                                 f"bullet=54,spirit=40,melee=6 (got '{part}')")
            try:
                mix[n] = float(v)
            except ValueError:
                raise SystemExit(f"damage mix share for {n} is not a number: '{v}'")
        if sum(mix.values()) <= 0:
            raise SystemExit("damage mix shares add up to 0")
    t_br, t_sr, t_dr, t_hp, t_cr = 0.0, 0.0, 0.0, None, 0.0
    if a.target:
        th = D.find_hero(a.target)
        tk = [D.find_item(n) for n in a.target_items]
        ts = a.target_souls if a.target_souls is not None else souls
        TR = compute(D, th, tk, D.boons_from_souls(ts))
        t_br, t_sr, t_dr, t_hp = TR["bullet_resist"] * 100, TR["spirit_resist"] * 100, TR["debuff_resist"] * 100, TR["max_health"]
        t_cr = D.heroes[th].get("CritDamageReceivedPercent", 0) or 0
        print(f"target: {TR['hero']} at {ts:,} souls, items {', '.join(D.shop[k]['Name'] for k in tk) or 'none'}: max HP "
              f"{t_hp:,.0f}, bullet resist {t_br:.1f}%, spirit resist {t_sr:.1f}%, debuff resist {t_dr:.0f}%, "
              f"headshot reduction {t_cr:g}% (its conditional items averaged with default assumptions)")
    if a.target_bullet_resist is not None: t_br = a.target_bullet_resist
    if a.target_spirit_resist is not None: t_sr = a.target_spirit_resist
    if a.target_debuff_resist is not None: t_dr = a.target_debuff_resist
    if a.target_hp is not None: t_hp = a.target_hp
    if a.target_crit is not None: t_cr = a.target_crit
    pk = parse_pickups(a.pickups)
    es = parse_enemy_shred(D, a, hk, souls, A)
    eh = parse_enemy_hits(D, a, souls, A)
    if a.sell and a.free_slots is None:
        raise SystemExit("'sell' goes with free slots: give free_slots (0 when the slots are full)")
    slots = {"free": a.free_slots, "sell": D.find_item(a.sell) if a.sell else None}
    kw = dict(dist=a.dist, target_br=t_br, target_sr=t_sr, barrier=a.barrier, target_crit=t_cr, A=A, imbue=imbue,
              target_hp=t_hp, target_dr=t_dr, damage_mix=mix, pickups=pk, enemy_shred=es, enemy_hits=eh)
    R = compute(D, hk, keys, boons, tiers, **kw)
    if a.compare and a.brief:
        level = sum(1 for r in D.souls_rows if r["RequiredSouls"] <= souls)
        print(f"{R['hero']} | souls {souls:,} -> level {level} | ability tiers {tier_text(tiers)}")
        print_compare_brief(D, hk, keys, boons, tiers, a.compare, kw, slots)
        return
    if a.compare and a.compact:
        level = sum(1 for r in D.souls_rows if r["RequiredSouls"] <= souls)
        print(f"{R['hero']} | souls {souls:,} -> level {level}, {boons} boons | ability tiers {tier_text(tiers)}")
        print_compare_compact(D, hk, keys, boons, tiers, a.compare, kw, slots)
        return
    print_report(D, R, keys, souls, tiers)
    if a.compare:
        print_compare(D, hk, keys, boons, tiers, a.compare, kw)
    AA = R["A"]
    print("\nAssumptions in use: " + ", ".join(f"{n}={AA[n]:g}" for n in ASSUMPTIONS if n != "imbue_slot")
          + (f" (target max HP {t_hp:,.0f} from --target)" if t_hp else "") + ". Change with --assume name=value.")
    print("Rules in use: headshot x%g (%s), weapon dmg %s, resists %s, shred %s, CDR/duration/range %s [wiki], "
          "debuff resist %s. Edit the top of %s to change."
          % (HEADSHOT_MULTIPLIER, HERO_CRIT_BONUS_RULE, WEAPON_DAMAGE_STACKING, RESIST_STACKING, SHRED_MODEL,
             CDR_STACKING, DEBUFF_RESIST_STACKING, os.path.basename(__file__)))


if __name__ == "__main__":
    main()
