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

# Weapon Damage % from items and from the Weapon investment bonus. Test S1. Still open: the wiki formula
# (Weapon Damage page) uses one "Bonus Weapon Damage" multiplier fed by items and investment, which implies
# "additive", but it does not say so in words. [unknown, wiki implies additive]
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
VITALITY_BASE = "with_boons"
# Colossus "+25% Base Health" (BonusBaseHealth) uses the same base as above. [inferred]

# Spirit Power % (Boundless Spirit TechPowerPercent): multiplies the total Spirit Power. Test S6.
#   "total": SP = (boon SP + item SP + investment SP) * (1 + pct/100)
#   "items_only": only item and investment SP are multiplied
SPIRIT_PERCENT_APPLIES_TO = "total"

# Investment bonus: step function (bonus of the highest threshold reached) or linear between thresholds.
INVESTMENT_INTERPOLATE = False        # [inferred] Test S5.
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
LIFESTEAL_STACKING = "additive"

# Is a barrier (shield HP) reduced by your resists? [unknown] Test S12.
BARRIER_REDUCED_BY_RESIST = True

# Glass Cannon MaxHealthLossPercent (-13%): applied to the final max health. [inferred]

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
def scale_text(s):
    t, v = s.get("Type"), s.get("Value")
    if t == "spirit":
        return f" (+{v} x Spirit Power)"
    if t == "power_increase":
        return f" (+{v}/boon)"
    return f" ({t} x{v})"


def classify_item(D, key):
    """Split an item's card into modelled stats and not-modelled effects.

    Returns (core, shred, listed, not_modelled), where core/shred/listed are lists of
    (key, value, scale_list) and not_modelled is a list of human-readable strings."""
    card = D.icards.get(key) or {}
    core, shred, listed, nm = [], [], [], []
    for itype, cd, props in info_blocks(card):
        leftovers = []
        for p in props:
            k, v, flag = p.get("Key"), p.get("Value"), p.get("UsageFlags")
            if not k or num(v) is None or num(v) == -1:
                continue
            if k in SHRED_KEYS:
                shred.append((k, num(v), scales(p.get("Scale"))))
                continue
            if itype == "Innate" and flag not in CONDITIONAL_FLAGS:
                if k in CORE_KEYS:
                    core.append((k, num(v), scales(p.get("Scale"))))
                    continue
                if k in LISTED_KEYS:
                    listed.append((k, num(v), scales(p.get("Scale"))))
                    continue
            sc = "".join(scale_text(s) for s in scales(p.get("Scale"))
                         if s.get("Type") not in ("duration", "range", "cooldown", "radius", "charge_cooldown", "max_charges"))
            u = "" if isinstance(v, str) else D.unit(k)
            leftovers.append(f"{D.label(k)} {v}{u}{sc}" + (" (conditional)" if flag in CONDITIONAL_FLAGS else ""))
        if leftovers:
            head = (itype or "Effect") + (f", cooldown {cd}s" if cd else "")
            nm.append(f"{head}: " + "; ".join(leftovers))
    if nm:
        d = D.desc(key)
        if d:
            nm.insert(0, f'"{d}"')
    return core, shred, listed, nm


def item_status(D, key):
    core, shred, listed, nm = classify_item(D, key)
    modelled = core or shred or listed
    if modelled and not nm:
        return "full"
    if modelled:
        return "partial"
    return "none"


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


def falloff_scale(w, dist):
    s0, s1 = w.get("FalloffStartRange", 0), w.get("FalloffEndRange", 0)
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


def compute(D, hkey, item_keys, boons, tiers=(0, 0, 0, 0), dist=None, target_br=0.0, target_sr=0.0, barrier=0.0,
            target_crit=0.0):
    h = D.heroes[hkey]
    w = h.get("Weapon") or {}
    ls = h.get("LevelScaling") or {}
    ss = h.get("SpiritScaling") or {}
    R = {"hero": h["Name"], "boons": boons}
    item_keys = D.collapse_components(item_keys)[0]   # an upgrade consumes its component

    # --- item stats
    tot = {v: 0.0 for v in set(CORE_KEYS.values())}
    shred = {"bullet_shred": [], "spirit_shred": []}
    listed, not_modelled = {}, {}
    spent = {"Weapon": 0, "Armor": 0, "Tech": 0}
    deferred = []   # props that scale with Spirit Power: added after SP is known
    for k in item_keys:
        it = D.shop[k]
        spent[it["Slot"]] += it["Cost"]
        core, sh, li, nm = classify_item(D, k)
        for key, v, scl in core:
            for s in scl:
                if s.get("Type") == "power_increase":
                    v += num(s.get("Value")) * boons
                elif s.get("Type") == "spirit":
                    deferred.append((CORE_KEYS[key], num(s.get("Value"))))
            tot[CORE_KEYS[key]] += v
        for key, v, scl in sh:
            shred[SHRED_KEYS[key]].append(v / 100)
        for key, v, scl in li:
            listed[key] = listed.get(key, 0) + v
        if nm:
            not_modelled[it["Name"]] = nm
    R["spent"] = {SLOT_NAME[s]: v for s, v in spent.items()}
    inv = {SLOT_NAME[s]: D.investment_bonus(s, v) for s, v in spent.items()}
    R["investment"] = inv

    # --- spirit power: boons * per-boon [file] + items [file] + Spirit investment (flat SP) [text]
    sp_boon = boons * ls.get("TechPower", 0)
    sp_other = tot["spirit_power"] + inv["Spirit"]
    pct = tot["spirit_power_pct"] / 100
    sp = (sp_boon + sp_other) * (1 + pct) if SPIRIT_PERCENT_APPLIES_TO == "total" else sp_boon + sp_other * (1 + pct)
    for target, k in deferred:
        tot[target] += k * sp
    R["spirit_power"] = sp

    # --- gun
    pellets = w.get("BulletsPerShot", 1) or 1
    pellets_hit = 1 if w.get("HitOnceAcrossAllBullets") else pellets     # [file-matched] see formulas.md
    base_bullet = w.get("BulletDamage", 0) + boons * ls.get("BulletDamage", 0) + sp * ss.get("BulletDamage", 0)
    item_wpct = tot["weapon_pct"]
    if WEAPON_DAMAGE_STACKING == "multiplicative":
        wmult = (1 + item_wpct / 100) * (1 + inv["Weapon"] / 100)
    else:
        wmult = 1 + (item_wpct + inv["Weapon"]) / 100
    bullet = base_bullet * wmult
    rps0 = w.get("RoundsPerSecondAtMaxSpin") or w.get("RoundsPerSecond", 0)
    fr_items = tot["fire_rate_pct"] + sp * ss.get("FireRate", 0)
    rps = rps0 * (1 + fr_items / 100)       # LevelScaling has no per-boon fire rate
    clip0 = (w.get("ClipSize", 0) or 0) + sp * ss.get("ClipSize", 0)
    clip = clip0 * (1 + tot["clip_pct"] / 100)
    if CLIP_ROUNDING == "floor":
        clip = math.floor(clip)
    elif CLIP_ROUNDING == "round":
        clip = math.floor(clip + 0.5)
    ammo = w.get("AmmoConsumedPerShot", 1) or 1
    if w.get("ReloadSingle"):
        reload = (w.get("ReloadDelay", 0) or 0) + clip * w.get("ReloadTime", 0)
    else:
        reload = w.get("ReloadTime", 0)
    per_shot = bullet * pellets_hit
    burst = per_shot * rps
    if clip and rps:
        shots = clip / ammo
        sustained = per_shot * shots / (shots / rps + reload)
    else:
        sustained = burst
    hs = headshot_mult(h, target_crit / 100)
    R.update(bullet=bullet, pellets=pellets, pellets_hit=pellets_hit, weapon_pct=item_wpct + inv["Weapon"],
             weapon_mult=wmult, headshot_mult=hs, headshot_bullet=bullet * hs, rps=rps, clip=clip, reload=reload,
             burst_dps=burst, sustained_dps=sustained, headshot_dps=burst * hs)
    if dist is not None:
        R["falloff"] = falloff_scale(w, dist)
        R["dist"] = dist

    # --- target (enemy) resists with own shred
    own_bs = shred["bullet_shred"] if ASSUME_OWN_SHRED_ON_TARGET else []
    own_ss = shred["spirit_shred"] if ASSUME_OWN_SHRED_ON_TARGET else []
    t_br = resist_vs_shred([target_br / 100], own_bs)
    t_sr = resist_vs_shred([target_sr / 100], own_ss)
    R["target_bullet_resist"], R["target_spirit_resist"] = t_br, t_sr
    R["dps_vs_target"] = sustained * (1 - t_br) * R.get("falloff", 1.0)

    # --- abilities
    R["abilities"] = abilities(D, hkey, sp, boons, tiers, 1 - t_sr)

    # --- health
    base_hp = h.get("MaxHealth", 0)
    boon_hp = boons * ls.get("MaxHealth", 0)
    vit_base = base_hp + boon_hp if VITALITY_BASE == "with_boons" else base_hp
    hp = base_hp + boon_hp + tot["health"] + vit_base * (inv["Vitality"] + tot["base_health_pct"]) / 100
    hp *= (1 + tot["max_health_pct"] / 100)
    # resists: each source is one factor. hero base [file] + (per-boon + per-SP, summed into one source:
    # "boon and spirit-scaled innate resists stack additively" [wiki: Damage Resistance]) + items [file]
    br_src = [(h.get("BulletResist", 0) or 0) / 100,
              (boons * ls.get("BulletResist", 0) + sp * ss.get("BulletResist", 0)) / 100]
    sr_src = [(h.get("TechResist", 0) or 0) / 100,
              (boons * ls.get("TechResist", 0) + sp * ss.get("TechResist", 0)) / 100]
    for k in item_keys:
        for key, v, scl in classify_item(D, k)[0]:
            if CORE_KEYS[key] == "bullet_resist":
                br_src.append(v / 100)
            elif CORE_KEYS[key] == "spirit_resist":
                sr_src.append(v / 100)
    br, sr = stack_resists(br_src), stack_resists(sr_src)
    def ehp(r):
        if r >= 1:
            return float("inf")
        b = barrier / (1 - r) if BARRIER_REDUCED_BY_RESIST else barrier
        return hp / (1 - r) + b
    R.update(max_health=hp, bullet_resist=br, spirit_resist=sr, ehp_bullet=ehp(br), ehp_spirit=ehp(sr),
             regen=(h.get("BaseHealthRegen", 0) or 0) + tot["regen"] + sp * ss.get("BaseHealthRegen", 0),
             bullet_lifesteal=tot["bullet_lifesteal"] * h.get("HeroBulletLifestealEffectiveness", 1.0),
             spirit_lifesteal=tot["spirit_lifesteal"] * h.get("HeroSpiritLifestealEffectiveness", 1.0),
             barrier=barrier)
    R["listed"] = listed
    R["not_modelled"] = not_modelled
    return R


def abilities(D, hkey, sp, boons, tiers, target_factor):
    out = []
    cards = D.acards.get(hkey) or {}
    for slot in ("1", "2", "3", "4"):
        c = cards.get(slot)
        if not c:
            continue
        tier = tiers[int(slot) - 1] if len(tiers) >= int(slot) else 0
        ups = (c.get("Upgrades") or [])[:tier]
        cd = ((c.get("Headers") or {}).get("AbilityCooldown") or {}).get("Value")
        cd = num(cd)
        rows, other = [], []
        for itype, _, props in info_blocks(c):
            for p in props:
                k, v = p.get("Key"), num(p.get("Value"))
                if v is None:
                    continue
                if p.get("Type") == "tech_damage" and not k.endswith("Percent") and D.unit(k) != "%":
                    base, kk, extra = v, 0.0, []
                    for s in scales(p.get("Scale")):
                        if s.get("Type") == "spirit":
                            kk += num(s.get("Value")) or 0
                        elif s.get("Type") == "power_increase":
                            base += (num(s.get("Value")) or 0) * boons
                        elif s.get("Type") not in ("duration", "range", "radius"):
                            extra.append(s.get("Type"))
                    for u in ups:
                        d = u.get(k)
                        if isinstance(d, dict):
                            base += num(d.get("Value")) or 0
                            for s in scales(d.get("Scale")):
                                if s.get("Type") == "spirit":
                                    kk = kk + num(s.get("Value")) if UPGRADE_SCALE_DELTA == "add" else num(s.get("Value"))
                        elif num(d) is not None:
                            base += num(d)
                    if base == 0 and kk == 0:
                        continue
                    rows.append({"key": k, "name": p.get("Name") or D.label(k), "base": base, "k": kk,
                                 "value": base + kk * sp, "vs_target": (base + kk * sp) * target_factor,
                                 "per_second": k.upper().endswith("DPS") or "PerSecond" in k, "other_scaling": extra})
                elif p.get("Type") == "bullet_damage" and any(s.get("Type") in ("weapon_damage_increase", "weapon_power", "weapon_damage")
                                                              for s in scales(p.get("Scale"))):
                    other.append(p.get("Name") or k)
        for u in ups:
            if num(u.get("AbilityCooldown")) is not None and cd is not None:
                cd += num(u["AbilityCooldown"])
        out.append({"slot": slot, "name": c.get("Name"), "tier": tier, "cooldown": cd, "damage": rows,
                    "weapon_scaled": other})
    return out


# ----------------------------------------------------------------------------------------- output
def f(x, nd=1):
    if x is None:
        return "-"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:,.{nd}f}"


def print_report(D, R, item_keys, souls, tiers):
    print(f"\n{R['hero']} | souls {souls:,} -> {R['boons']} boons | items: "
          + (", ".join(D.shop[k]["Name"] for k in item_keys) or "none") + f" | ability tiers {','.join(map(str, tiers))}")
    sp_ = R["spent"]; iv = R["investment"]
    print(f"  souls spent  Weapon {sp_['Weapon']:,} (+{iv['Weapon']:g}% weapon dmg)  Vitality {sp_['Vitality']:,} "
          f"(+{iv['Vitality']:g}% base HP)  Spirit {sp_['Spirit']:,} (+{iv['Spirit']:g} SP)")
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
    show_t = R["target_bullet_resist"] or R["target_spirit_resist"] or "falloff" in R
    if show_t:
        print(f"  vs target       sustained {f(R['dps_vs_target'])}  (target bullet resist after shred "
              f"{R['target_bullet_resist']*100:.1f}%" + (", with falloff" if "falloff" in R else "") + ")")
    print(f"SPIRIT  power {f(R['spirit_power'])}")
    for a in R["abilities"]:
        cd = f", cd {f(a['cooldown'], 1)}s (no CDR applied)" if a["cooldown"] else ""
        print(f"  [{a['slot']}] {a['name']} (T{a['tier']}{cd})")
        for d in a["damage"]:
            unit = "/s" if d["per_second"] and "second" not in d["name"].lower() else ""
            extra = f"  (+ scales with {', '.join(d['other_scaling'])}: not applied)" if d["other_scaling"] else ""
            vt = f"   vs target {f(d['vs_target'])}{unit}" if R["target_spirit_resist"] else ""
            print(f"      {d['name']}: {f(d['base'])} + {d['k']:g} x SP = {f(d['value'])}{unit}{vt}{extra}")
        if a["weapon_scaled"]:
            print(f"      not modelled: weapon-scaled damage ({', '.join(a['weapon_scaled'])})")
        if not a["damage"] and not a["weapon_scaled"]:
            print("      (no spirit damage number on the card)")
    print("DEFENCE")
    print(f"  max health {f(R['max_health'], 0)}   regen {f(R['regen'], 1)}/s   bullet resist {R['bullet_resist']*100:.1f}%   "
          f"spirit resist {R['spirit_resist']*100:.1f}%" + (f"   barrier {f(R['barrier'], 0)}" if R["barrier"] else ""))
    print(f"  effective HP   vs bullet {f(R['ehp_bullet'], 0)}   vs spirit {f(R['ehp_spirit'], 0)}")
    if R["bullet_lifesteal"] or R["spirit_lifesteal"]:
        print(f"  lifesteal      bullet {f(R['bullet_lifesteal'], 0)}%   spirit {f(R['spirit_lifesteal'], 0)}%  "
              f"(sources summed; game diminishes them)")
    if R["listed"]:
        print("OTHER STATS (real, but not used in the numbers above)")
        print("  " + ", ".join(f"{D.label(k)} {v:g}{D.unit(k)}" for k, v in R["listed"].items()))
    if R["not_modelled"]:
        print("NOT MODELLED (conditional, active or proc effects of owned items)")
        for n, lines in R["not_modelled"].items():
            print(f"  {n}: " + " | ".join(lines))


METRICS = [("bullet", "bullet damage", 2), ("headshot_bullet", "headshot bullet", 2), ("rps", "fire rate /s", 3),
           ("clip", "clip", 0), ("burst_dps", "burst DPS", 1), ("sustained_dps", "sustained DPS", 1),
           ("dps_vs_target", "sustained DPS vs target", 1), ("spirit_power", "spirit power", 1),
           ("max_health", "max health", 0), ("bullet_resist", "bullet resist %", 1), ("spirit_resist", "spirit resist %", 1),
           ("ehp_bullet", "EHP vs bullet", 0), ("ehp_spirit", "EHP vs spirit", 0), ("regen", "regen /s", 1),
           ("bullet_lifesteal", "bullet lifesteal %", 0), ("spirit_lifesteal", "spirit lifesteal %", 0)]


def metric_rows(R):
    rows = []
    for k, name, nd in METRICS:
        v = R[k] * (100 if k.endswith("_resist") else 1)
        rows.append((name, v, nd))
    for a in R["abilities"]:
        for d in a["damage"]:
            n = f"[{a['slot']}] {a['name']}: {d['name']}" + ("/s" if d["per_second"] and "second" not in d["name"].lower() else "")
            rows.append((n, d["value"], 1))
            rows.append((n + " vs target", d["vs_target"], 1))
    return rows


def print_compare(D, hkey, item_keys, boons, tiers, cands, kw):
    base = compute(D, hkey, item_keys, boons, tiers, **kw)
    base_rows = metric_rows(base)
    print(f"\nCOMPARE for {base['hero']} at {boons} boons (boons held fixed: you spend souls you already have)")
    print("  current items: " + (", ".join(D.shop[k]["Name"] for k in item_keys) or "none"))
    for cname in cands:
        ck = D.find_item(cname)
        it = D.shop[ck]
        if ck in item_keys:
            print(f"\n+ {it['Name']}: already owned"); continue
        owned_up = [k for k in item_keys if k in D.builds_into.get(ck, ())]
        if owned_up:
            print(f"\n+ {it['Name']}: already part of {D.shop[owned_up[0]]['Name']}"); continue
        # owned items it upgrades from, directly or through a chain: consumed, and their cost is deducted
        comps = [c for c in item_keys if ck in D.builds_into.get(c, ())]
        new_items = [k for k in item_keys if k not in comps] + [ck]
        cost = it["Cost"] - sum(D.shop[c]["Cost"] for c in comps)      # pay the difference [inferred]
        R = compute(D, hkey, new_items, boons, tiers, **kw)
        rows = metric_rows(R)
        rep = f" (replaces {', '.join(D.shop[c]['Name'] for c in comps)})" if comps else ""
        print(f"\n+ {it['Name']} - {SLOT_NAME[it['Slot']]} T{it['Tier']}, {it['Cost']:,} souls, you pay {cost:,}{rep}  "
              f"[item's own stats modelled: {item_status(D, ck)}]")
        cat = SLOT_NAME[it["Slot"]]
        unit = {"Weapon": "% weapon dmg", "Vitality": "% base HP", "Spirit": " SP"}[cat]
        b0, b1 = base["investment"][cat], R["investment"][cat]
        print(f"  {cat} investment {base['spent'][cat]:,} -> {R['spent'][cat]:,} souls: bonus +{b0:g}{unit} -> +{b1:g}{unit}"
              + ("   <- threshold crossed" if b1 != b0 else ""))
        print(f"  {'number':50} {'now':>10} {'with':>10} {'change':>10} {'per 1k souls':>13}")
        new = {n: v for n, v, _ in rows}
        old = {n: v for n, v, _ in base_rows}
        for name, v0, nd in base_rows:
            v1 = new.get(name, v0)
            if abs(v1 - v0) < 1e-9:
                continue
            twin = "sustained DPS" if name == "sustained DPS vs target" else \
                (name[:-len(" vs target")] if name.endswith(" vs target") else None)
            if twin and abs(v0 - old[twin]) < 1e-9 and abs(v1 - new.get(twin, old[twin])) < 1e-9:
                continue   # no target resist, shred or falloff: same as the plain number
            per = (v1 - v0) / cost * 1000 if cost > 0 else float("nan")
            pc = f"{(v1 - v0) / v0 * 100:+.1f}%" if v0 else ""
            print(f"  {name[:50]:50} {f(v0, nd):>10} {f(v1, nd):>10} {(f(v1 - v0, nd) if v1 - v0 < 0 else '+' + f(v1 - v0, nd)):>10} "
                  f"{f(per, 2):>13}  {pc}")
        for k, v in R["listed"].items():
            if abs(v - base["listed"].get(k, 0)) > 1e-9:
                print(f"  other stat: {D.label(k)} {v - base['listed'].get(k, 0):+g}{D.unit(k)} (not in the numbers above)")
        nm = classify_item(D, ck)[3]
        if nm:
            print("  not modelled: " + " | ".join(nm))
        if classify_item(D, ck)[1]:
            print("  note: its shred is " + ("assumed always on the target" if ASSUME_OWN_SHRED_ON_TARGET else "ignored")
                  + " (ASSUME_OWN_SHRED_ON_TARGET)")


# ----------------------------------------------------------------------------------------- checks
def selfcheck(D, sheets_dir):
    global CLIP_ROUNDING
    print(f"Self-check: {len(D.heroes)} playable heroes, {len(D.shop)} shop items")
    fails, mism, rows = [], [], []
    for hk, h in sorted(D.heroes.items(), key=lambda x: x[1]["Name"]):
        try:
            # The file's own per-boon/per-SP numbers treat clip size as fractional (Haze, Yamato gain
            # 0.5 / 0.15 clip per Spirit Power), so the check runs with clip rounding off.
            saved, CLIP_ROUNDING = CLIP_ROUNDING, "none"
            r0 = compute(D, hk, [], 0)
            r1 = compute(D, hk, [], 1)
            CLIP_ROUNDING = saved
            compute(D, hk, [], 35, tiers=(3, 3, 3, 3), dist=30)
        except Exception as e:  # noqa
            fails.append(f"hero {h['Name']}: {type(e).__name__}: {e}"); continue
        w, ls, ss = h["Weapon"], h["LevelScaling"], h.get("SpiritScaling") or {}
        # A boon also adds LevelScaling.TechPower Spirit Power; heroes with SpiritScaling.DPS gain DPS from that.
        # The file lists the two parts separately, so the expected per-boon gain is their sum.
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
    # items
    status = {"full": [], "partial": [], "none": []}
    ref = next(iter(D.heroes))
    for k, it in sorted(D.shop.items(), key=lambda x: x[1]["Name"]):
        try:
            compute(D, ref, [k], 20, dist=25, target_br=20, target_sr=20)
            status[item_status(D, k)].append(it["Name"])
        except Exception as e:  # noqa
            fails.append(f"item {it['Name']}: {type(e).__name__}: {e}")
    print(f"\nitems loaded: {sum(len(v) for v in status.values())} of {len(D.shop)}")
    print(f"  fully modelled  {len(status['full']):3}: " + ", ".join(status["full"]))
    print(f"  partly modelled {len(status['partial']):3}")
    print(f"  not modelled    {len(status['none']):3}: " + ", ".join(status["none"]))
    # upgrade rule: a component listed with its upgrade (direct or chained) adds no stats and no souls
    ref_h = next(k for k, h in D.heroes.items() if h["Name"] == "Haze")
    for owned, alone in ((["Headshot Booster", "Headhunter"], "Headhunter"),
                         (["Extra Spirit", "Boundless Spirit"], "Boundless Spirit")):
        both = compute(D, ref_h, [D.find_item(n) for n in owned], 14)
        one = compute(D, ref_h, [D.find_item(alone)], 14)
        same = all(both[m] == one[m] for m, _, _ in METRICS) and both["spent"] == one["spent"]
        print(f"upgrade rule: {' + '.join(owned)} == {alone} alone: {'OK' if same else 'MISMATCH'}")
        if not same:
            fails.append(f"upgrade rule: {' + '.join(owned)} differs from {alone} alone")
    print(f"\nload failures: {len(fails)}")
    for x in fails:
        print("  FAIL " + x)
    return not fails


# ----------------------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description="Naive Deadlock stat calculator (see the ASSUMPTIONS block at the top).")
    ap.add_argument("hero", nargs="?", help="hero name, e.g. Haze, 'Lady Geist', hero_atlas")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--souls", type=int, help="total souls earned (sets boons). Default: total cost of --items")
    g.add_argument("--level", type=int, help="hero level 1-36 (level 1 = 0 boons)")
    ap.add_argument("--items", nargs="*", default=[], help="owned items, by name")
    ap.add_argument("--compare", nargs="*", default=[], help="candidate items to add, one at a time")
    ap.add_argument("--tiers", default="0,0,0,0", help="ability upgrade tiers for abilities 1-4, e.g. 1,2,0,1")
    ap.add_argument("--range", type=float, dest="dist", help="distance in metres for gun falloff")
    ap.add_argument("--target-bullet-resist", type=float, default=0.0, help="enemy bullet resist %% (for 'vs target')")
    ap.add_argument("--target-spirit-resist", type=float, default=0.0, help="enemy spirit resist %% (for 'vs target')")
    ap.add_argument("--target-crit-reduction", type=float, default=0.0, dest="target_crit",
                    help="enemy headshot damage reduction %% (CritDamageReceivedPercent: Seven 55, Rem 10...)")
    ap.add_argument("--barrier", type=float, default=0.0, help="barrier HP to include in effective HP")
    ap.add_argument("--data", default=DEFAULT_DATA, help="deadlock-data/data folder")
    ap.add_argument("--api", default=DEFAULT_API, help="deadlock-api assets folder (heroes.json), used by --selfcheck")
    ap.add_argument("--sheets", default=DEFAULT_SHEETS, help="out/heroes folder, used by --selfcheck")
    ap.add_argument("--list-heroes", action="store_true")
    ap.add_argument("--list-items", action="store_true")
    ap.add_argument("--selfcheck", action="store_true", help="load every hero and item; compare DPS with file values")
    a = ap.parse_args(argv)

    D = Data(a.data, a.api)
    if a.list_heroes:
        print("\n".join(sorted(h["Name"] for h in D.heroes.values()))); return
    if a.list_items:
        for v in sorted(D.shop.values(), key=lambda v: (v["Slot"], v["Tier"], v["Name"])):
            print(f"{SLOT_NAME[v['Slot']]:8} T{v['Tier']} {v['Cost']:5}  {v['Name']}")
        return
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
    tiers = tuple(int(x) for x in a.tiers.split(","))
    kw = dict(dist=a.dist, target_br=a.target_bullet_resist, target_sr=a.target_spirit_resist, barrier=a.barrier,
              target_crit=a.target_crit)
    R = compute(D, hk, keys, boons, tiers, **kw)
    print_report(D, R, keys, souls, tiers)
    if a.compare:
        print_compare(D, hk, keys, boons, tiers, a.compare, kw)
    print("\nAssumptions in use: headshot x%g (%s), weapon dmg %s, resists %s, shred %s. Edit the top of %s to change."
          % (HEADSHOT_MULTIPLIER, HERO_CRIT_BONUS_RULE, WEAPON_DAMAGE_STACKING, RESIST_STACKING, SHRED_MODEL,
             os.path.basename(__file__)))


if __name__ == "__main__":
    main()
