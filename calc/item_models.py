"""item_models.py - what each shop item does, line by line, for deadlock_calc.py.

Every number is read from the item's card (data/deadlock-data/data/json/item-cards.json) by its key; this file
only says what each line MEANS (which calculator channel it feeds, under which condition). Conditional lines
are multiplied by a named assumption from deadlock_calc.ASSUMPTIONS (fight length, headshot rate, time above
65% health ...), and the assumption is printed next to the result. Lines the calculator cannot put a number on
are declared with nv(category, keys, note) so that `--selfcheck` can prove every line of every item is either
used or explained.

A model runs three times (phases): 1 = Spirit Power channels, 2 = every other stat, 3 = damage, heals and
barriers that need the finished numbers (fire rate, bullet damage, abilities). ctx.add() keeps a contribution
only in the phase its channel belongs to, so a model is written once, top to bottom.
"""
import math, re

# channel -> phase
PHASE = {"sp": 1, "sp_pct": 1}
for _c in ("weapon_pct fire_rate_pct clip_pct clip_flat reload_pct bullet_resist spirit_resist health "
           "health_pct_base max_health_pct regen bullet_lifesteal spirit_lifesteal bullet_shred spirit_shred "
           "spirit_amp cdr ult_cdr item_cdr duration_pct range_pct radius_pct bonus_charges charge_delay_red "
           "cdr_charged sp_charged imbue_cdr imbue_duration imbue_range imbue_radius imbue_sp debuff_resist "
           "melee_pct heavy_melee_pct out_dmg_pct heal_amp falloff_range_pct bullet_ignore enemy_out_dmg "
           "enemy_spirit_out enemy_fire_slow bullet_deflect bullet_immune all_immune hp_drain melee_resist").split():
    PHASE[_c] = 2
for _c in ("gun_extra spirit_extra barrier heal other_targets extra_casts imbue_extra_casts "
           "charged_extra_casts info spell_absorb").split():
    PHASE[_c] = 3

CAT = {"move": "movement", "vision": "stealth / vision", "team": "help to teammates", "cc": "crowd control",
       "econ": "souls / economy", "melee": "melee defence", "npc": "damage or resist vs NPCs only",
       "oof": "regen between fights", "aim": "aim (bullet speed, zoom)", "counter": "removing or blocking "
       "enemy effects", "enemy_heal": "enemy healing reduced", "reactive": "depends on damage the enemy deals",
       "survive": "surviving a lethal hit", "timing": "timing details"}

# Keys that are engine or display parameters on every kind of card; not stat lines.
GENERIC_SKIP = {"AbilityUnitTargetLimit", "AbilityCooldownBetweenCharge", "ChannelMoveSpeed", "ThinkRate",
                "TickRate", "AbilityCastDelay", "ProcChance_100", "Radius_1m", "ParticleRadius", "HeightOffGround",
                "DamageHeight", "VisualContractRadius", "ModelScaleGrowthTooltip", "InvisAlertWhenFading",
                "SkipFrames", "NonHeroAbilityLifestealTooltipOnly", "AbilityPostCastDuration", "AbilityCooldown",
                "AbilityChargeUpTime", "StatusEffectInvisible", "StatusEffectDisarmed", "StatusEffectEMP"}

# Unconditional Innate keys -> channel (the old CORE_KEYS / LISTED_KEYS, now mostly valued)
INNATE = {
    "BonusHealth": "health", "BonusBaseHealth": "health_pct_base", "MaxHealthLossPercent": "max_health_pct",
    "BaseAttackDamagePercent": "weapon_pct", "BonusFireRate": "fire_rate_pct", "BonusClipSizePercent": "clip_pct",
    "BulletResist": "bullet_resist", "TechResist": "spirit_resist",
    "TechPower": "sp", "SpiritPower": "sp", "SpiritPowerInnate": "sp", "TechPowerPercent": "sp_pct",
    "BulletLifestealPercent": "bullet_lifesteal", "AbilityLifestealPercentHero": "spirit_lifesteal",
    "AbilityLifestealPercentHeroPassive": "spirit_lifesteal", "BonusHealthRegen": "regen",
    "TechRangeMultiplier": "range_pct", "BonusAbilityDurationPercent": "duration_pct", "CooldownReduction": "cdr",
    "UltimateCooldownReduction": "ult_cdr", "BonusAbilityCharges": "bonus_charges",
    "BonusSpiritForChargedAbilities": "sp_charged", "CooldownBetweenChargeReduction": "charge_delay_red",
    "CooldownReductionOnChargedAbilities": "cdr_charged", "StatusResistancePercent": "debuff_resist",
    "InnateStatusResistancePercent": "debuff_resist", "BonusMeleeDamagePercent": "melee_pct",
    "HealAmpCastPercent": "heal_amp", "OutgoingDamagePenaltyPercent": "out_dmg_pct",
    "BonusAttackRangePercent": "falloff_range_pct",
    # Melee resist: a second layer after bullet resist [file: damage_and_stacking.md; wiki: Damage Resistance]
    "MeleeResistPercent": "melee_resist",
}
# Unconditional Innate keys that are real but have no number in this calculator -> category
INNATE_NV = {
    "OutOfCombatHealthRegen": "oof", "BonusSprintSpeed": "move", "BonusMoveSpeed": "move", "Stamina": "move",
    "StaminaCooldownReduction": "move", "SlideScale": "move", "GravityScale": "move", "AirControlPercent": "move",
    "AirMoveIncreasePercent": "move", "SlowResistancePercent": "move",
    "MeleeDistanceScale": "melee", "ParryCooldownReduction": "melee", "ReduceFootstepSound": "vision",
    "NonPlayerBonusWeaponPower": "npc", "NonPlayerBulletResist": "npc", "BonusBulletSpeedPercent": "aim",
    "BonusZoomPercent": "aim",
}
CONDITIONAL_FLAGS = {"ConditionallyApplied", "ConditionallyEnemyApplied"}


def num(v):
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    m = re.match(r"\s*([-+]?\d+(?:\.\d+)?)", str(v))
    return float(m.group(1)) if m else None


def scales(sc):
    return [] if not sc else (sc if isinstance(sc, list) else [sc])


def card_props(card):
    """[(key, prop, block_name, block_type, block_cd, chargeup)] in card order; Info blocks then Other."""
    out = []
    for ik in sorted(k for k in card if k.startswith("Info")):
        inf = card[ik] or {}
        main = inf.get("Main") or []
        if isinstance(main, dict):
            main = main.get("Props", [])
        for p in list(main) + list(inf.get("Alt") or []):
            if p.get("Key"):
                out.append((p["Key"], p, ik, inf.get("Type"), inf.get("Cooldown"), inf.get("ChargeUp")))
    for k, p in (card.get("Other") or {}).items():
        if isinstance(p, dict):
            out.append((k, p, "Other", "Other", None, None))
    return out


# Assumptions that say where an item sits, not how a fight goes: a line that uses only these is a plain stat.
STRUCTURAL = {"imbue_slot"}


def is_generic_innate(key, prop, btype):
    return btype == "Innate" and prop.get("UsageFlags") not in CONDITIONAL_FLAGS and num(prop.get("Value")) is not None



# Casts and procs in a fight (2026-12-13). Counting 1 + floor(T / cooldown) for one fight length T makes a step:
# a 0.25 s cooldown cut moved Light Eater from 1 to 2 casts in a 10 s fight, "+111%" in --compare. Real fights
# vary in length, so the count is averaged over fight lengths spread evenly from (1 - FIGHT_SPREAD) x T to
# (1 + FIGHT_SPREAD) x T [assumption, printed with the count]. A cooldown cut then gains in proportion.
FIGHT_SPREAD = 0.5
_SAMPLES = 400


def fight_count(T, count):
    """Average of count(t) over fight lengths t spread evenly over [T(1 - FIGHT_SPREAD), T(1 + FIGHT_SPREAD)]."""
    lo, hi = T * (1 - FIGHT_SPREAD), T * (1 + FIGHT_SPREAD)
    if hi <= 0:
        return count(0.0)
    step = (hi - lo) / _SAMPLES
    return round(sum(count(lo + (i + 0.5) * step) for i in range(_SAMPLES)) / _SAMPLES, 4)

class Ctx:
    """What a model sees. S = the deadlock_calc module (settings and ASSUMPTIONS values)."""

    def __init__(self, D, key, phase, sp, boons, A, R, S, env):
        self.D, self.key, self.phase, self.sp, self.boons, self.Aval, self.R, self.S, self.env = \
            D, key, phase, sp, boons, A, R, S, env
        self.card = D.icards.get(key) or {}
        self.name = D.shop[key]["Name"]
        self.props = {}
        for k, p, bn, bt, cd, cu in card_props(self.card):
            self.props.setdefault(k, (p, bn, bt, cd, cu))
        self.reads, self.nvs, self.used, self.rules, self.effects = set(), [], set(), set(), []
        # True for a model whose lines hold only part of the time without naming an assumption (a buff's
        # duration over its cooldown, a ramp over a clip): such lines are conditions, not panel stats
        self.conditional = False

    def held(self, u):
        """An uptime share, or 1.0 when the caller asks for the debuff held on the target (compute's
        debuff_full): the 'while it is up' figure next to the averaged one."""
        return 1.0 if self.key in (self.env.get("debuff_full") or ()) else u

    # ---- reading the card
    def has(self, k):
        return k in self.props

    def v(self, k, default=None):
        """Numeric value of a line, with its '+k x Spirit Power' and '+k/boon' scaling applied."""
        self.reads.add(k)
        if k not in self.props:
            if default is None:
                raise KeyError(f"{self.name}: no line {k}")
            return default
        p = self.props[k][0]
        val = num(p.get("Value"))
        if val is None:
            return default if default is not None else 0.0
        for s in scales(p.get("Scale")):
            t, sv = s.get("Type"), num(s.get("Value")) or 0.0
            if t == "spirit":
                val += sv * self.sp
            elif t == "power_increase":
                val += sv * self.boons
        return val

    def read(self, *ks):
        """Mark lines as used as parameters (thresholds, ranges) without a value of their own."""
        for k in ks:
            self.reads.add(k)

    def nv(self, cat, *keys, note=""):
        for k in keys:
            self.reads.add(k)
        shown = []
        for k in keys:
            if k in self.props and self.D.label(k) not in shown:
                shown.append(self.D.label(k))
        self.nvs.append((cat, note or ", ".join(shown)))

    def block_cd(self, k=None):
        """Cooldown of the block that holds line k (or the first block with one), then Other.AbilityCooldown."""
        if k and k in self.props and self.props[k][3]:
            cd = num(self.props[k][3])
        else:
            cd = next((num(x[3]) for x in self.props.values() if x[3]), None)
            if cd is None:
                cd = next((num(x[4]) for x in self.props.values() if x[4]), None)
            if cd is None and "AbilityCooldown" in self.props:
                cd = num(self.props["AbilityCooldown"][0].get("Value"))
        if cd is None:
            return None
        icdr = self.env.get("item_cdr", 0.0)
        if any(x[4] for x in self.props.values()):
            icdr = 0.0     # charge-up items (Mystic Burst, Tankbuster, Quicksilver, Mercurial) ignore item CDR [wiki]
        if icdr:
            self.rules.add("ITEM_CDR (Transcendent Cooldown on item cooldowns, x (1 - C) [inferred])")
        return cd * (1 - icdr)

    # ---- assumptions and fight arithmetic
    def a(self, name):
        self.used.add(name)
        return self.Aval[name]

    def T(self):
        return self.a("fight_s")

    def procs(self, cd, wait=0.0):
        """Times an effect with cooldown cd fires in a fight, if its trigger is met at once (plus `wait`
        seconds after each cooldown); averaged over fight lengths (fight_count)."""
        T = self.T()
        if not cd or cd <= 0:
            return 1
        return fight_count(T, lambda t: 1 + int(t // (cd + wait)))

    def uptime(self, dur, cd):
        """Share of a fight a buff of length dur is up, used at the start of the fight and again on cooldown."""
        T = self.T()
        if dur is None or dur <= 0:
            return 0.0
        if not cd or cd <= dur:
            return 1.0
        n, cov = 0, 0.0
        while n * cd < T:
            cov += min(dur, T - n * cd)
            n += 1
        return min(1.0, cov / T)

    def rule(self, name):
        self.rules.add(name)

    def add(self, ch, val, text, peak=None, full=None):
        """One line's contribution. `full`: its value while its condition holds (a health-gated passive's own
        number), when the model knows it; otherwise compute() recovers it from the shares the text names."""
        if PHASE[ch] != self.phase or val is None:
            return
        if isinstance(val, (int, float)) and abs(val) < 1e-12 and ch not in ("info",):
            return
        cond = self.conditional or bool(self.used - STRUCTURAL) or self.phase == 3
        self.effects.append({"item": self.name, "ch": ch, "val": val, "text": text, "peak": peak,
                             "uses": sorted(self.used), "rules": sorted(self.rules), "cond": cond, "full": full})

    # ---- hero helpers usable before phase 3
    def base_rps(self):
        """Fire rate: with the build's fire-rate items in phase 3, the hero's base before that."""
        if self.phase == 3 and self.R.get("rps"):
            return self.R["rps"]
        return self.env["base_rps"]

    def base_casts(self):
        """Non-ultimate ability casts in a fight, from base cooldowns (no CDR): for stacking-on-cast items."""
        T = self.T()
        return sum(fight_count(T, lambda t, cd=cd: 1 + int(t // cd)) for cd in self.env["base_cds"] if cd)

    def imbued(self):
        slot = self.env["imbue"].get(self.key) or int(self.a("imbue_slot"))
        return slot


def pct(x):
    return f"{x:g}%"


# =========================================================================================================
# Models. Each takes ctx and declares every non-generic line of its card.
# =========================================================================================================
M = {}


def model(key):
    def deco(fn):
        M[key] = fn
        return fn
    return deco


def _hp_gated(c, share_name, lines, cond_text):
    """lines: [(key, channel, unit_text)]: a passive that holds while a health condition is true."""
    s = c.a(share_name)
    for k, ch, u in lines:
        v = c.v(k)
        c.add(ch, v * s, f"{u} {v:g} {cond_text}, counted x {s:.2f} ({share_name})", full=v)


def _barrier(c, k, cd, trigger=None, text=""):
    b = c.v(k)
    n = c.procs(cd)
    if trigger:
        n = min(n, c.a(trigger))
    c.add("barrier", b * n, f"barrier {b:,.0f} x {n:g} per fight{text}")


# ---------------------------------------------------------------- Vitality
@model("upgrade_grit")
def _(c):
    _barrier(c, "CombatBarrier", c.block_cd("CombatBarrier"), text=" (active, used on cooldown)")
    c.nv("timing", "BarrierDuration", note="barrier lasts 4 s (decay not modelled)")


@model("upgrade_health_stimpak")
def _(c):
    h = c.v("TotalHealthRegen")
    c.add("info", 0, f"heals {h:,.0f} over {c.v('RegenDuration'):g}s, but is dispelled by enemy damage: out-of-fight sustain, "
                     f"not counted in a fight")
    c.nv("oof", "TotalHealthRegen", "RegenDuration", note="heal over time that breaks on enemy damage")
    c.nv("move", "BonusSprintSpeed")
    c.nv("team", "AbilityCastRange", note="can be cast on an ally (30 m)")


@model("upgrade_lifestrike_gauntlets")
def _(c):
    n = min(c.a("melee_hits"), c.procs(c.block_cd("LifestrikeHeal")))
    h = c.v("LifestrikeHeal")
    c.add("heal", h * n, f"melee heal {h:g} x {n:g} melee hits")
    c.read("LightMeleeCooldownMult", "NonHeroHealPct")


@model("upgrade_melee_rebuttal")
def _(c):
    p = c.a("parries")
    b = c.v("BonusDamagePercent")
    up = min(c.v("BuffDuration"), c.T()) / c.T() * p
    c.add("out_dmg_pct", b * up, f"+{b:g}% damage for {c.v('BuffDuration'):g}s after a parry, x {up:.2f} (parries)")
    c.nv("reactive", "ParrySuccessHealPercentage", note="heal and damage return equal to the parried hit")


@model("upgrade_regenerating_bullet_shield")
def _(c):
    c.read("LifeThreshold")
    _hp_gated(c, "hp_above_65", [("BaseAttackDamagePercent", "weapon_pct", "weapon damage %"),
                                 ("BonusFireRate", "fire_rate_pct", "fire rate %")], "above 65% health")


@model("upgrade_debuff_reducer")
def _(c):
    v = c.v("StatusResistancePercent")
    c.add("debuff_resist", v, f"debuff resist {v:g}%")


@model("upgrade_magic_shield")
def _(c):
    c.read("LifeThreshold")
    _hp_gated(c, "hp_above_65", [("TechPower", "sp", "Spirit Power"), ("CooldownReduction", "cdr", "cooldown reduction %")],
              "above 65% health")


@model("upgrade_cardio_calibrator")
def _(c):
    c.nv("move", "SlowResistancePercent")


def _ward(c, k):
    _barrier(c, k, c.block_cd(k), text=" (self-cast on cooldown)")
    c.nv("move", "BonusMoveSpeed")
    c.nv("team", "AbilityCastRange", "CooldownReductionPctOnOthers", "BuffDuration",
         note="can shield an ally instead (cooldown halved when cast on others)")
    c.read("TechRadiusMultiplier")


@model("upgrade_guardian_ward")
def _(c):
    _ward(c, "GuardianWardCombatBarrier")


@model("upgrade_healbane")
def _(c):
    v = c.v("HealAmpReceivePenaltyPercent")
    c.nv("enemy_heal", "HealAmpReceivePenaltyPercent", "HealAmpRegenPenaltyPercent", "AbilityDuration",
         "StackingPenaltyAnchorPercent", note=f"enemy healing {v:g}% for 8 s after your spirit damage")
    c.add("info", 0, f"heal {c.v('HealOnKill'):,.0f} when a debuffed enemy dies (kill-dependent, not counted)")


@model("upgrade_healing_booster")
def _(c):
    v = c.v("HealAmpCastPercent")
    c.add("heal_amp", v, f"outgoing healing +{v:g}%")
    c.read("HealAmpRegenPercent")


@model("upgrade_vex_barrier")
def _(c):
    _barrier(c, "VexBarrierCombatBarrier", c.block_cd("VexBarrierCombatBarrier"), trigger="cc_taken",
             text=" when you are stunned/silenced (cc_taken)")
    c.nv("timing", "AbilityDuration", note="barrier lasts 10 s")


@model("upgrade_restorative_locket")
def _(c):
    st = min(c.a("enemy_casts_nearby"), c.v("MaxStacks"))
    h = c.v("HealPerStack")
    c.add("heal", h * st, f"heal {h:.1f} x {st:g} stacks (enemy_casts_nearby), once per fight")
    c.nv("move", "MaxStaminaRestore")
    c.read("Radius", "AbilityCastRange")


@model("upgrade_return_fire")
def _(c):
    c.nv("reactive", "BulletDamageReflectedPct", "SpiritDamageReflectedPct", "AbilityDuration",
         note="returns 65% of bullet / 25% of spirit damage taken for 6.5 s")


def _shield(c, res_key, res_ch):
    trig = c.a("triggers")
    cd = c.block_cd("CombatBarrier")
    b = c.v("CombatBarrier")
    n = c.procs(cd) if trig else 0
    c.add("barrier", b * n, f"barrier {b:,.0f} x {n:g} (needs {c.v('DamageThreshold'):g} damage taken in "
                            f"{c.v('DamageWindow'):g}s; triggers={trig:g})")
    r = c.v(res_key)
    up = c.uptime(c.v("BarrierDuration"), cd) * trig
    c.add(res_ch, r * up, f"+{r:g}% resist while shielded, x {up:.2f}")


@model("upgrade_spirit_bubble")
def _(c):
    _shield(c, "TechResist", "spirit_resist")


@model("upgrade_weapon_shielding")
def _(c):
    _shield(c, "BulletResist", "bullet_resist")


@model("upgrade_trophy_collector")
def _(c):
    st = c.v("MaxStacks") * c.a("stack_share")
    r = c.v("StackingTechRangeMultiplier")
    c.add("range_pct", r * st, f"ability range +{r:g}% x {st:.1f} stacks (stack_share)")
    c.add("radius_pct", c.v("StackingTechRadiusMultiplier") * st, "ability radius, same stacks")
    c.nv("econ", "StackingGoldPerMinute")
    c.nv("move", "StackingBonusSprintSpeed")


@model("upgrade_improved_bullet_armor")
def _(c):
    c.read("HealthThreshold")
    _hp_gated(c, "hp_below_50", [("BulletResistBelowThreshold", "bullet_resist", "bullet resist %")], "below 50% health")


@model("upgrade_tech_purge")
def _(c):
    c.read("HealthThreshold")
    _hp_gated(c, "hp_below_50", [("TechResistBelowThreshold", "spirit_resist", "spirit resist %")], "below 50% health")


@model("upgrade_counterspell")
def _(c):
    p = c.a("parries")
    sp = c.v("SpiritPower")
    up = min(c.v("BuffDuration"), c.T()) / c.T() * p
    c.add("sp", sp * up, f"+{sp:g} Spirit Power for 6 s after a spell parry, x {up:.2f} (parries)")
    c.add("heal", c.v("HealOnSuccess") * p, f"heal {c.v('HealOnSuccess'):g} per spell parry x {p:g}")
    c.nv("counter", "SpellParryDuration", note="parry blocks one enemy ability")
    c.nv("move", "BonusMoveSpeed")


@model("upgrade_reduce_debuff_duration")
def _(c):
    t = c.a("triggers")
    h = c.v("HealOnActivate")
    c.add("heal", h * t, f"heal {h:g} when it purges something (triggers={t:g})")
    c.nv("counter", note="purges your non-ultimate debuffs")
    c.nv("move", "ActiveBonusMoveSpeed", "BuffDuration")


@model("upgrade_chonky")
def _(c):
    c.nv("oof", "RestoreDelay", "HealLifePercentOutOfCombat",
         note=f"{c.v('HealLifePercentOutOfCombat'):g}% max HP/s after {c.v('RestoreDelay'):g}s without damage")
    c.nv("move", "BonusMoveSpeed", "HealthThreshold")


@model("upgrade_fury_trance")
def _(c):
    cd = c.block_cd("ActiveBonusFireRate")
    up = c.uptime(c.v("AbilityDuration"), cd)
    f, r = c.v("ActiveBonusFireRate"), c.v("TechResist")
    c.add("fire_rate_pct", f * up, f"+{f:g}% fire rate active {c.v('AbilityDuration'):g}s/{cd:g}s, x {up:.2f}")
    c.add("spirit_resist", r * up, f"+{r:g}% spirit resist active, x {up:.2f}")
    c.add("info", 0, "while active you are Silenced (no abilities): cost not counted")
    c.nv("move", "ActiveBonusMoveSpeed", "MoveWhileShootingSpeedPenaltyReductionPercent")


@model("upgrade_health_nova")
def _(c):
    h = c.v("TotalHealthRegen")
    n = c.procs(c.block_cd("TotalHealthRegen"))
    c.add("heal", h * n, f"self heal {h:,.0f} x {n:g} casts")
    c.nv("team", "AuraRadius", "RegenDuration", note="heals allies in 18 m too")
    c.read("TechRadiusMultiplier")


@model("upgrade_boxing_glove")
def _(c):
    n = min(c.a("melee_hits"), c.procs(c.block_cd("LifestealHeal")))
    flat, p = c.v("LifestealHeal"), c.v("LifestealHealPercent")
    hm = c.R.get("heavy_melee", 0.0) if c.phase == 3 else 0.0
    c.add("heal", (flat + p / 100 * hm) * n, f"heal {flat:.0f} + {p:.1f}% of a heavy melee ({hm:.0f}) x {n:g} melee hits")
    c.nv("cc", "SlowPercent", "SlowDuration")
    c.read("LightMeleeCooldownMult", "NonHeroHealPct")


@model("upgrade_rocket_booster")
def _(c):
    _barrier(c, "CombatBarrier", c.block_cd("CombatBarrier"), text=" (if the leap is used in the fight)")
    c.nv("move", "InterruptCooldown", "BarrierDuration", "AirControlPercentBarrier", "JumpVelocityHidden",
         "AirControlPercent", "SlamDownRadius", "VerticalDifferenceTolerance", "TossSpeed", "SlowPercent",
         "SlowDuration", "DropDownSpeed", "MaxLandingSpeed", "ImpactHeight", "MinAimAngle", note="leap, slam slow")


@model("upgrade_metal_skin")
def _(c):
    cd = c.block_cd("AbilityDuration")
    up = c.uptime(c.v("AbilityDuration"), cd)
    c.add("bullet_immune", up, f"immune to bullets {c.v('AbilityDuration'):g}s/{cd:g}s, x {up:.2f} of the fight")
    c.nv("move", "ActiveMoveSpeedPenalty", "GravityScale", "GroundDashReductionPercent")


@model("upgrade_rescue_beam")
def _(c):
    hp = c.R.get("max_health", 0.0) if c.phase == 3 else 0.0
    p = c.v("HealPercentAmount")
    n = c.procs(c.block_cd("HealPercentAmount"))
    c.add("heal", p / 100 * hp * n, f"self heal {p:g}% of max HP x {n:g} (if self-cast)")
    c.nv("team", "AbilityChannelTime", "AbilityCastRange", "BonusMoveSpeed", "SelfModifier", "HealInterval",
         note="heals and pulls an ally")
    c.read("TechRadiusMultiplier")


@model("upgrade_veil_walker")
def _(c):
    c.nv("vision", "StatusEffectInvisible", "InvisDuration", "AbilityDuration", "InvisFadeToDuration", "SpottedRadius",
         "RevealOnDamageDuration", "RevealOnSpottedDuration", note="stealth after walking through a veil")
    c.nv("move", "BonusMoveSpeed", "BonusSprintSpeed")
    c.add("info", 0, f"heal {c.v('HealOnVeil'):,.0f} per veil (map-dependent, not counted)")


@model("upgrade_warp_stone")
def _(c):
    cd = c.block_cd("BulletResist")
    up = c.uptime(c.v("CasterBuffDuration"), cd)
    r = c.v("BulletResist")
    c.add("bullet_resist", r * up, f"+{r:g}% bullet resist {c.v('CasterBuffDuration'):g}s after the teleport, x {up:.2f}")
    c.nv("move", "AbilityCastRange", note="11 m teleport")


@model("upgrade_cheat_death")
def _(c):
    c.nv("survive", "DeathImmunityDuration", "DeathImmunityDamageReduction", "HealAmpReceivePenaltyPercent",
         "HealAmpRegenPenaltyPercent", "BonusMoveSpeed", note="4.5 s of death immunity once per 105 s")


@model("upgrade_colossus")
def _(c):
    cd = c.block_cd("BuffBulletResist")
    up = c.uptime(c.v("AbilityDuration"), cd)
    for k, ch in (("BuffBulletResist", "bullet_resist"), ("BuffTechResist", "spirit_resist")):
        c.add(ch, c.v(k) * up, f"+{c.v(k):g}% {ch.split('_')[0]} resist active {c.v('AbilityDuration'):g}s/{cd:g}s, x {up:.2f}")
    c.add("melee_pct", c.v("BonusMeleeDamagePercent") * up, f"melee +{c.v('BonusMeleeDamagePercent'):g}% active, x {up:.2f}")
    c.nv("cc", "SlowPercent", "Radius", "GroundDashReductionPercent", note="slow on nearby enemies")
    c.read("ModelScaleGrowth")


@model("upgrade_divine_barrier")
def _(c):
    _ward(c, "CombatBarrier")
    c.nv("counter", note="purges non-stun debuffs on the target")


@model("upgrade_diviners_kevlar")
def _(c):
    u = c.a("ult_in_fight")
    up = min(c.v("BuffDuration"), c.T()) / c.T() * u
    c.add("sp", c.v("TechPower") * up, f"+{c.v('TechPower'):g} Spirit Power for 20 s after your ult, x {up:.2f} (ult_in_fight)")
    b = c.v("CombatBarrier")
    c.add("barrier", b * u, f"barrier {b:,.0f} on ult cast x {u:g}")


@model("upgrade_healbuff")
def _(c):
    t = c.a("triggers")
    up = min(c.v("BuffDuration"), c.T()) / c.T() * t
    c.add("fire_rate_pct", c.v("BonusFireRate") * up, f"+{c.v('BonusFireRate'):g}% fire rate 7 s after you heal, x {up:.2f} (triggers)")
    c.nv("move", "BonusMoveSpeed")
    c.nv("team", note="the buff also goes to an ally you heal")
    c.read("AbilityCooldown", "MinimumHealAmount", "HealAmpRegenPercent")


@model("upgrade_auto_cleanse")
def _(c):
    _barrier(c, "VexBarrierCombatBarrier", c.block_cd("VexBarrierCombatBarrier"), trigger="cc_taken",
             text=" when it cleanses a stun/silence (cc_taken)")
    c.nv("counter", "AbilityDuration", note="cleanses the next stun / chain / sleep / silence / fear")
    c.add("info", 0, f"cuts your ability cooldowns by {c.v('CooldownReductionOnProc'):g}% when it cleanses (not counted)")


@model("upgrade_infuser")
def _(c):
    cd = c.block_cd("BonusSpirit")
    up = c.uptime(c.v("AbilityDuration"), cd)
    c.add("sp", c.v("BonusSpirit") * up, f"+{c.v('BonusSpirit'):g} Spirit Power active 7 s/{cd:g}s, x {up:.2f}")
    c.add("spirit_lifesteal", c.v("AbilityLifestealPercentHero") * up,
          f"+{c.v('AbilityLifestealPercentHero'):g}% spirit lifesteal active, x {up:.2f}")


def _buildup_uptime(c, per_key="BuildUpPerShot"):
    """Share of the fight after the bullet build-up first fills (100%), firing non-stop with every bullet hitting."""
    c.rule("BUILDUP_RULE")
    per = c.v(per_key)
    shots = math.ceil(100 / per)
    rps = c.base_rps()
    t = shots / rps if rps else 1e9
    T = c.T()
    if t >= T:
        c.add("info", 0, f"build-up needs {shots} hits ({t:.1f}s of firing at {rps:.1f}/s): never fills in a {T:g}s fight")
    return max(0.0, T - t) / T, shots, t


@model("upgrade_inhibitor")
def _(c):
    up, shots, t = _buildup_uptime(c)
    c.read("BuildUpDuration", "DebuffDuration")
    v = c.v("OutgoingDamagePenaltyPercent")
    up = c.held(up)
    c.add("enemy_out_dmg", -v * up, f"target deals {v:g}% damage for {c.v('DebuffDuration'):g}s after {shots} shots "
                                     f"({t:.1f}s of firing), x {up:.2f}", peak=-v)
    c.nv("enemy_heal", "HealAmpReceivePenaltyPercent", "HealAmpRegenPenaltyPercent")


@model("upgrade_juggernaut")
def _(c):
    u = c.held(c.a("debuff_uptime"))
    c.add("enemy_fire_slow", c.v("FireRateSlow") * u, f"enemies shooting you: fire rate -{c.v('FireRateSlow'):g}%, x {u:.2f}",
          peak=c.v("FireRateSlow"))
    c.read("FireRateSlowDuration")


@model("upgrade_phantom_strike")
def _(c):
    d = c.v("ImpactDamage")
    n = c.procs(c.block_cd("ImpactDamage"))
    c.add("spirit_extra", ("Phantom Strike hit", d * n, "spirit"), f"{d:.0f} spirit damage x {n:g} casts")
    c.nv("cc", "StatusEffectDisarmed", "SlowPercent", "SlowDuration", note="disarm and slow")
    c.nv("move", "AbilityCastRange", note="25 m teleport")


@model("upgrade_deflecting_armor")
def _(c):
    c.add("bullet_deflect", c.v("DeflectionPercent"), f"{c.v('DeflectionPercent'):g}% of bullets deflected")
    c.nv("counter", "BulletProcDeflectionPercent", note="50% of bullet on-hit effects blocked")
    c.read("AbilityCooldown", "DeflectionRandomness")


@model("upgrade_siphon_bullets")
def _(c):
    n = c.procs(c.block_cd("HealthStealPctHero"))
    p = c.v("HealthStealPctHero")
    thp = c.env["target_hp"]
    c.add("heal", p / 100 * thp * n / 2, f"steals {p:g}% of target max HP ({thp:,.0f}) per hit, {n:g} steals; "
                                         f"half counted (average over the fight)")
    c.read("StealDuration", "StealPerHit", "StealPerKill", "StackLostPerDeath", "MaxStacks", "ParticleRadius")


@model("upgrade_spellbreaker")
def _(c):
    n = min(c.procs(c.block_cd("SpiritDamageReductionProc")), c.a("big_spirit_hits"))
    thr = c.v("DamageThreshold")
    r = c.v("SpiritDamageReductionProc")
    eh = c.env.get("enemy_hits")
    if eh:
        # the target's own hits at its build and tiers (calculator), not the default hit size
        over = [(nm, v) for nm, v in eh["hits"] if v > thr]
        under = ", ".join(f"{nm} {v:.0f}" for nm, v in eh["hits"] if v <= thr)
        if over:
            nm, hit = max(over, key=lambda x: x[1])
            c.add("spell_absorb", r / 100 * hit * n,
                  f"blocks {r:g}% of {eh['hero']}'s {nm} {hit:.0f} (over {thr:g}) x {n:g} (big_spirit_hits)"
                  + (f"; under {thr:g}: {under}" if under else "") + f" [{eh['said']}]")
        else:
            c.add("info", 0, f"no hit of {eh['hero']} clears {thr:g} at its build: "
                                       f"{under or 'no single spirit hit'} [{eh['said']}]; only its passive resist counts")
        return
    hit = max(c.a("enemy_spirit_hit"), thr)
    c.add("spell_absorb", r / 100 * hit * n, f"blocks {r:g}% of a {hit:g} spirit hit x {n:g} (enemy_spirit_hit "
                                             f"DEFAULT, no enemy given: give target_hero and its tiers; big_spirit_hits)")


@model("upgrade_unstoppable")
def _(c):
    c.nv("counter", "AbilityDuration", note="immune to stun / silence / sleep / root / disarm for 5.5 s")


@model("upgrade_surging_power")
def _(c):
    cd = c.block_cd("ActiveBonusFireRate")
    up = c.uptime(c.v("AbilityDuration"), cd)
    c.add("fire_rate_pct", c.v("ActiveBonusFireRate") * up, f"+{c.v('ActiveBonusFireRate'):g}% fire rate active 5 s/{cd:g}s, x {up:.2f}")
    c.add("bullet_lifesteal", c.v("ActiveBonusLifesteal") * up, f"+{c.v('ActiveBonusLifesteal'):g}% bullet lifesteal active, x {up:.2f}")
    c.nv("timing", "ActiveReloadPercent", note="+75% ammo beyond the clip (not counted)")


@model("upgrade_absorbing_armor")
def _(c):
    c.nv("reactive", "CooldownReductionPerHit", "DamageThreshold",
         note="-4 s on a random ability per enemy spirit hit over 75")


# ---------------------------------------------------------------- Spirit
@model("upgrade_goose_egg")
def _(c):
    c.nv("econ", "BonusGoldPerMinute", "AbilityChannelTime", "StartingGold", "BonusBuffsPerGold")


def _needs_ability_hit(c, thr):
    """True if some ability of the hero deals more than thr in one hit (per the cards)."""
    best = c.env.get("max_hit", 0.0) if c.phase == 3 else thr + 1
    return best > thr, best


def _who_clears(c, thr):
    """' (cleared by: Shining Wonder 125; not: Radiant Daggers 62)': which of the hero's unlocked abilities hit
    over an item's threshold, at this build."""
    named = c.env.get("ability_hit_named") or {}
    if c.phase != 3 or not named:
        return ""
    yes = [f"{n} {h:.0f}" for n, h in named.values() if h > thr]
    no = [f"{n} {h:.0f}" for n, h in named.values() if 0 < h <= thr]
    return (f" (cleared by: {', '.join(yes) or 'none'}" + (f"; not: {', '.join(no)}" if no else "") + ")")


@model("upgrade_magic_burst")
def _(c):
    thr = c.v("MinimumDamage")
    ok, best = _needs_ability_hit(c, thr)
    d = c.v("Damage")
    n = c.procs(c.block_cd("Damage")) if ok else 0
    c.add("spirit_extra", ("Mystic Burst", d * n, "spirit"), f"+{d:g} on an ability hit over {thr:g} x {n:g}"
                                                             + _who_clears(c, thr))


@model("upgrade_magic_reach")
def _(c):
    c.add("imbue_range", c.v("TechRangeMultiplier"), f"imbued ability range +{c.v('TechRangeMultiplier'):g}%")
    c.add("imbue_radius", c.v("TechRadiusMultiplier"), f"imbued ability radius +{c.v('TechRadiusMultiplier'):g}%")


@model("upgrade_mystic_regeneration")
def _(c):
    h = c.a("heroes_hit")
    r = c.v("Regeneration")
    u = c.a("debuff_uptime")
    c.add("regen", r * h * u, f"+{r:g} HP/s per enemy hero hit by spirit damage, x {h:g} heroes x {u:.2f}")
    c.read("RegenerationDuration")


@model("upgrade_withering_whip")
def _(c):
    cd = c.block_cd("BulletArmorReduction")
    up = c.uptime(c.v("AbilityDuration"), cd)
    c.add("bullet_shred", c.v("BulletArmorReduction") * up, f"target bullet resist {c.v('BulletArmorReduction'):g}% active 5 s/{cd:g}s, x {up:.2f}", peak=c.v("BulletArmorReduction"))
    c.add("enemy_fire_slow", c.v("FireRateSlow") * c.held(up), f"target fire rate -{c.v('FireRateSlow'):g}%, "
          f"x {c.held(up):.2f}", peak=c.v("FireRateSlow"))
    c.read("AbilityCastRange")


@model("upgrade_acolytes_glove")
def _(c):
    n = min(c.a("melee_hits"), c.procs(c.block_cd("SpiritDamage")))
    d = c.v("SpiritDamage")
    c.add("spirit_extra", ("Spirit Strike", d * n, "spirit"), f"{d:.0f} spirit damage x {n:g} melee hits")
    up = min(1.0, n * c.v("AbilityDuration") / c.T())
    c.add("spirit_shred", c.v("TechArmorDamageReduction") * up, f"spirit resist {c.v('TechArmorDamageReduction'):g}% for 6 s per melee hit, x {up:.2f}", peak=c.v("TechArmorDamageReduction"))
    c.read("LightMeleeCooldownMult")


@model("upgrade_arcane_surge")
def _(c):
    dj = c.a("dash_jumps")
    casts = max(1, c.base_casts())
    s = min(1.0, dj / casts)
    c.add("sp", c.v("SpiritPower") * s, f"+{c.v('SpiritPower'):g} SP on the cast after a dash-jump: {dj:g} of {casts} casts")
    c.add("duration_pct", c.v("BonusAbilityDurationPercent") * s, "duration bonus, same share")
    c.add("range_pct", c.v("TechRangeMultiplierBuff") * s, "range bonus, same share")
    c.add("radius_pct", c.v("TechRadiusMultiplierBuff") * s, "radius bonus, same share")
    c.read("AbilityDuration")


def _shred_passive(c, k, ch, text):
    u = c.a("debuff_uptime")
    v = c.v(k)
    c.add(ch, v * u, f"{text} {v:g}%, x {u:.2f} (debuff_uptime)", peak=v)   # file values are negative


@model("upgrade_bullet_resist_shredder")
def _(c):
    _shred_passive(c, "BulletArmorReduction", "bullet_shred", "target bullet resist after your spirit damage")
    c.read("AbilityDuration")


def _nuke(c, k, label, cc_keys=(), cc_note=""):
    d = c.v(k)
    n = c.procs(c.block_cd(k))
    h = c.a("heroes_hit")
    c.add("spirit_extra", (label, d * n, "spirit"), f"{d:.0f} spirit damage x {n:g} casts (on the target)")
    if h > 1:
        c.add("other_targets", d * n * (h - 1), f"same on {h - 1:g} more heroes (heroes_hit)")
    if cc_keys:
        c.nv("cc", *cc_keys, note=cc_note)


@model("upgrade_cold_front")
def _(c):
    _nuke(c, "Damage", "Cold Front", ("MovementSpeedSlow", "AbilityDuration", "EndRadius", "SpreadDuration",
                                      "StartRadius"), "48% slow for 4 s")
    c.read("NPCDamageMult")


@model("upgrade_magic_tempo")
def _(c):
    c.add("imbue_cdr", c.v("CooldownReduction"), f"imbued ability cooldown -{c.v('CooldownReduction'):g}%")


@model("upgrade_arcane_extension")
def _(c):
    c.add("imbue_duration", c.v("BonusAbilityDurationPercent"), f"imbued ability duration +{c.v('BonusAbilityDurationPercent'):g}%")


@model("upgrade_magic_slow")
def _(c):
    c.nv("cc", "MovementSpeedSlow", "GroundDashReductionPercent", "AbilityDuration")


@model("upgrade_magic_vulnerability")
def _(c):
    _shred_passive(c, "TechArmorDamageReduction", "spirit_shred", "target spirit resist after your spirit damage")
    c.read("AbilityDuration")


@model("upgrade_quick_silver")
def _(c):
    cd = c.block_cd("Damage")
    d = c.v("Damage")
    n = c.procs(cd)
    c.add("spirit_extra", ("Quicksilver Reload", d * n, "spirit"), f"+{d:.0f} on the imbued ability's cast x {n:g}")
    up = c.uptime(c.v("BuffDuration"), cd)
    c.add("fire_rate_pct", c.v("BonusFireRate") * up, f"+{c.v('BonusFireRate'):g}% fire rate 12 s after the imbued cast, x {up:.2f}")
    c.nv("timing", "AmmoReloadPercent", note="reloads your clip on the imbued cast")


@model("upgrade_containment")
def _(c):
    c.nv("cc", "SlowPercent", "GroundDashReductionPercent", "AbilityCastRange", "AbilityDuration",
         note="slow and movement-item silence")


@model("upgrade_spirit_sap")
def _(c):
    cd = c.block_cd("MagicResistReduction")
    up = c.uptime(c.v("AbilityDuration"), cd)
    c.add("spirit_shred", c.v("MagicResistReduction") * up, f"target spirit resist {c.v('MagicResistReduction'):g}% 12 s/{cd:g}s, x {up:.2f}", peak=c.v("MagicResistReduction"))
    c.add("info", 0, f"target Spirit Power {c.v('TechPowerReduction'):g} for 12 s (their damage not modelled)")
    c.read("AbilityCastRange")


@model("upgrade_suppressor")
def _(c):
    u = c.held(c.a("debuff_uptime"))
    c.add("enemy_fire_slow", c.v("FireRateSlow") * u, f"target fire rate -{c.v('FireRateSlow'):g}% after your spirit "
          f"damage, x {u:.2f}", peak=c.v("FireRateSlow"))
    c.read("AbilityDuration")


@model("upgrade_rupture")
def _(c):
    cd = c.block_cd("DotHealthPercent")
    p = c.v("DotHealthPercent")
    dur = min(c.v("AbilityDuration"), c.T())
    f = c.a("target_hp_frac")
    thp = c.env["target_hp"]
    n = c.procs(cd)
    d = p / 100 * thp * f * dur * n
    c.add("spirit_extra", ("Decay", d, "spirit"), f"{p:.2f}% of current HP per s (current = {f:.2f} x {thp:,.0f}) for {dur:g}s x {n:g}; non-lethal")
    c.nv("enemy_heal", "HealAmpReceivePenaltyPercent", "HealAmpRegenPenaltyPercent")
    c.read("AbilityCastRange")


@model("upgrade_greater_withering_whip")
def _(c):
    cd = c.block_cd("BulletArmorReduction")
    up = c.uptime(c.v("AbilityDuration"), cd)
    c.add("bullet_shred", c.v("BulletArmorReduction") * up, f"target bullet resist {c.v('BulletArmorReduction'):g}% active, x {up:.2f}", peak=c.v("BulletArmorReduction"))
    c.nv("cc", note="disarm 4.25 s")
    c.read("AbilityCastRange")


@model("upgrade_tech_range")
def _(c):
    c.add("range_pct", c.v("TechRangeMultiplier"), f"ability range +{c.v('TechRangeMultiplier'):g}%")
    c.add("radius_pct", c.v("TechRadiusMultiplier"), f"ability radius +{c.v('TechRadiusMultiplier'):g}% (tooltip: 'range and effect radius')")


@model("upgrade_target_stun")
def _(c):
    c.nv("cc", "StunDuration", "AbilityCastRange", "StunDelay", "MaxBonusDuration", "MaxHeightForBonus",
         note="0.5 s stun after 2 s")
    c.read("TechRadiusMultiplier")


@model("upgrade_resonant_healing")
def _(c):
    h, u = c.a("heroes_hit"), c.a("debuff_uptime")
    r = c.v("Regeneration")
    c.add("regen", r * h * u, f"+{r:.1f} HP/s per hero hit by spirit damage x {h:g} x {u:.2f}")
    n = min(c.base_casts(), c.procs(c.block_cd("HealingPerCast")))
    hp = c.v("HealingPerCast")
    c.add("heal", hp * n, f"heal {hp:.0f} per ability cast (cd 6 s) x {n:g}")
    c.nv("move", "BonusMoveSpeed")
    c.read("RegenerationDuration", "AbilityDuration")


@model("upgrade_targeted_silence")
def _(c):
    _nuke(c, "Damage", "Silence Wave", ("AbilityDuration", "AbilityCastRange", "GrowthPerMeter", "InitialWidth"),
          "silence 3 s")
    c.read("CooldownOnMiss")


@model("upgrade_spirit_snatch")
def _(c):
    n = min(c.a("melee_hits"), c.procs(c.block_cd("SpiritDamage")))
    d = c.v("SpiritDamage")
    c.add("spirit_extra", ("Spirit Snatch", d * n, "spirit"), f"{d:.0f} spirit damage x {n:g} melee hits")
    up = min(1.0, n * c.v("AbilityDuration") / c.T())
    c.add("sp", c.v("TechPowerGain") * up, f"steals {c.v('TechPowerGain'):g} SP for 10 s, x {up:.2f}")
    c.add("spirit_resist", c.v("TechArmorGain") * up, f"+{c.v('TechArmorGain'):g}% spirit resist stolen, x {up:.2f}")
    c.add("spirit_shred", c.v("TechArmorDamageReduction") * up, f"target spirit resist {c.v('TechArmorDamageReduction'):g}%, x {up:.2f}", peak=c.v("TechArmorDamageReduction"))
    c.read("TechPowerReduction", "LightMeleeReduction")


@model("upgrade_cooldown_reduction")
def _(c):
    c.add("cdr", c.v("CooldownReduction"), f"ability cooldown -{c.v('CooldownReduction'):g}%")


@model("upgrade_imbued_duration_extender")
def _(c):
    c.add("duration_pct", c.v("BonusAbilityDurationPercent"), f"ability duration +{c.v('BonusAbilityDurationPercent'):g}%")


@model("upgrade_magic_storm")
def _(c):
    c.add("imbue_sp", c.v("ImbuedTechPower"), f"imbued ability +{c.v('ImbuedTechPower'):g} Spirit Power")
    up = c.uptime(c.v("MovementSpeedBonusDuration"), c.block_cd("FireRateBonus"))
    c.add("fire_rate_pct", c.v("FireRateBonus") * up, f"+{c.v('FireRateBonus'):g}% fire rate 8 s after the imbued cast, x {up:.2f}")
    c.nv("move", "BonusMoveSpeed", "MoveWhileShootingSpeedPenaltyReductionPercent", "MoveWhileZoomedSpeedPenaltyReductionPercent")


@model("upgrade_magic_shock")
def _(c):
    thr = c.v("MinimumDamage")
    ok, best = _needs_ability_hit(c, thr)
    n = c.procs(c.block_cd("Damage")) if ok else 0
    f = c.a("target_hp_frac")
    thp = c.env["target_hp"]
    d = c.v("Damage") + c.v("CurrentHealthDamage") / 100 * thp * f
    c.add("spirit_extra", ("Tankbuster", d * n, "true"), f"{c.v('Damage'):g} + {c.v('CurrentHealthDamage'):g}% of current HP "
          f"({f:.2f} x {thp:,.0f}) on an ability hit over {thr:g}, x {n:g}; ignores spirit resist" + _who_clears(c, thr))
    c.read("ReProcLockoutTime", "WatcherMaxDuration")


@model("upgrade_tech_damage_pulse")
def _(c):
    cd = c.block_cd("DamagePulseAmount")
    d = c.v("DamagePulseAmount")
    ia = c.a("in_aura")
    total = d * (c.T() / cd) * ia
    c.add("spirit_extra", ("Torment Pulse", total, "spirit"), f"{d:.0f} every {cd:g}s to enemies within 9 m, x {ia:.2f} (in_aura)")
    ne = min(1, c.a("nearby_enemies"))
    c.add("other_targets", total * ne, "second pulse target (nearby_enemies)")
    c.read("DamagePulseRadius")


@model("upgrade_arctic_blast")
def _(c):
    _nuke(c, "Damage", "Arctic Blast", ("FreezeDuration", "EndRadius", "SpreadDuration", "StartRadius", "SlowPercent",
                                        "SlowDuration"), "1 s freeze then 48% slow")
    c.read("NPCDamageMult")


@model("upgrade_glitch")
def _(c):
    cd = c.block_cd("AbilityDuration")
    up = c.uptime(c.v("AbilityDuration"), cd)
    c.add("out_dmg_pct", c.v("OutgoingDamagePenaltyPercent") * up, f"your damage {c.v('OutgoingDamagePenaltyPercent'):g}% while the curse is on, x {up:.2f}")
    c.nv("cc", "StatusEffectEMP", "StatusEffectDisarmed", "AbilityCastRange", note="silence, disarm, item lock, buff purge 3.25 s")


@model("upgrade_ability_power_shard")
def _(c):
    cdi = c.env["imbue_cd"].get(c.key, 0.0)
    cd = (c.block_cd("ImbuedCooldownMultiplier") or 0) + cdi * c.v("ImbuedCooldownMultiplier") / 100
    n = c.procs(cd)
    c.add("imbue_extra_casts", n, f"+{n:g} cast of the imbued ability per fight (item cd {cd:.0f}s incl. the ability's {cdi:.0f}s)")


@model("upgrade_escalating_exposure")
def _(c):
    _shred_passive(c, "TechArmorDamageReduction", "spirit_shred", "target spirit resist after your spirit damage")
    st = c.v("MaxStacks") * c.a("stack_share")
    a = c.v("MagicIncreasePerStack")
    c.rule("SPIRIT_AMP_RULE")
    c.add("spirit_amp", a * st, f"spirit amp {a:g}% x {st:.1f} stacks (stack_share)")
    c.read("AbilityDuration")


@model("upgrade_self_bubble")
def _(c):
    cd = c.block_cd("BonusSpirit")
    d = c.v("AbilityDuration")
    up = c.uptime(d, cd)
    c.add("all_immune", up, f"invulnerable {d:g}s/{cd:g}s, x {up:.2f} (you cannot act meanwhile: cost not counted)")
    bu = c.uptime(c.v("BuffDuration"), cd)
    c.add("sp", c.v("BonusSpirit") * bu, f"+{c.v('BonusSpirit'):g} SP for 5 s after, x {bu:.2f}")
    c.add("spirit_resist", c.v("TechResist") * bu, f"+{c.v('TechResist'):g}% spirit resist for 5 s after, x {bu:.2f}")
    c.nv("move", "BonusMoveSpeed", "FloatMoveSpeed", "DampingFactor", "LiftHeight")


@model("upgrade_focus_lens")
def _(c):
    cd = c.block_cd("PercentDamage")
    n = c.procs(cd)
    d = c.v("AbilityDuration")
    p = c.v("PercentDamage")
    if c.phase == 3:
        dps = c.R.get("gun_fight_dps", 0.0)
        c.add("spirit_extra", ("Focus Lens echo", p / 100 * dps * d * n, "spirit"),
              f"{p:g}% of your gun damage ({dps:.0f}/s) over the {d:g}s silence, x {n:g} (abilities not included)")
    up = c.uptime(c.v("ResistReductionDuration"), cd)
    c.add("spirit_shred", c.v("MagicResistReduction") * up, f"target spirit resist {c.v('MagicResistReduction'):g}% 12 s, x {up:.2f}", peak=c.v("MagicResistReduction"))
    c.nv("cc", "AbilityCastRange", note="silence 4.5 s")
    c.add("info", 0, f"target Spirit Power {c.v('TechPowerReduction'):g}")


@model("upgrade_ultimate_burst")
def _(c):
    u = c.a("ult_in_fight")
    h = c.a("heroes_hit")
    d = c.v("Damage")
    c.add("spirit_extra", ("Lightning Scroll", d * u, "spirit"), f"{d:.0f} spirit damage after your ult hits, x {u:g} (ult_in_fight)")
    if h > 1:
        c.add("other_targets", d * u * (h - 1), "same on other heroes your ult hits")
    c.nv("cc", "StunDuration", "DelayBeforeStun", "MovementSpeedSlow", "SlowPercent", "GroundDashReductionPercent",
         "AbilityDuration", note="0.75 s stun 3 s after your ult, Mystic Slow")


@model("upgrade_magic_carpet")
def _(c):
    c.nv("move", "AbilityDuration", "FlyMoveSpeed", "SummonDuration", note="12 s flight")


@model("upgrade_ethereal_bullets")
def _(c):
    cd = c.block_cd("Damage")
    n = c.procs(cd)
    d = c.v("Damage")
    c.add("spirit_extra", ("Mercurial Magnum cast", d * n, "spirit"), f"+{d:.0f} on the imbued cast x {n:g}")
    w = c.env["hero_weapon"]
    clip_t = (w.get("ClipSize") or 0) / c.base_rps() if c.base_rps() else 0
    dur = min(clip_t, c.v("BuffDuration"))
    up = c.uptime(dur, cd)
    c.add("fire_rate_pct", c.v("BonusFireRate") * up, f"+{c.v('BonusFireRate'):g}% fire rate for one clip ({dur:.1f}s) per cast, x {up:.2f}")
    p = c.v("BulletsBonusMagicDamage")
    if c.phase == 3:
        bb = c.R.get("base_bullet", 0.0) * c.R.get("pellets_hit", 1) * c.R.get("rps", 0.0)
        c.add("gun_extra", ("Mercurial bullets", p / 100 * bb * up, "spirit"),
              f"bullets +{p:.1f}% of base bullet damage as spirit for that clip, x {up:.2f}")
    c.nv("timing", "AmmoReloadPercent", note="reloads on the imbued cast")


@model("upgrade_mystic_reverb")
def _(c):
    c.rule("REVERB_TARGETS")
    if c.phase == 3:
        slot = c.imbued()
        hit = c.env["ability_hit"].get(slot, 0.0)
        thr = c.v("MinimumDamage")
        n = min(c.procs(c.block_cd("TechDamagePercent")), c.env["ability_casts"].get(slot, 0))
        ne = c.a("nearby_enemies")
        p = c.v("TechDamagePercent")
        d = p / 100 * hit * n * ne if hit >= thr else 0
        c.add("other_targets", d, f"{p:g}% of the imbued ability's hit ({hit:.0f}) to {ne:g} enemies around the target, x {n:g} casts")
    else:
        c.read("TechDamagePercent", "MinimumDamage")
    c.nv("cc", "MovementSpeedSlow", "Radius", "DelayDuration")
    c.add("info", 0, f"imbued ability lifesteal {c.v('ImbueAbilityLifesteal'):g}% (not counted)")
    c.nv("timing", "MaxHealthDamage", note="hidden MaxHealthDamage 10% line (meaning unclear)")


@model("upgrade_ability_refresher")
def _(c):
    n = c.procs(c.block_cd())
    c.add("extra_casts", n, f"+{n:g} cast of every ability per fight (resets all cooldowns)")


@model("upgrade_discord")
def _(c):
    cd = c.block_cd("MaxHealthPercentAsDPS")
    up = c.uptime(c.v("AbilityDuration"), cd)
    p = c.v("MaxHealthPercentAsDPS")
    thp = c.env["target_hp"]
    ia = c.a("in_aura")
    c.add("spirit_extra", ("Scourge aura", p / 100 * thp * c.T() * up * ia, "spirit"),
          f"{p:.2f}% of target max HP ({thp:,.0f}) per s within 10 m, x {up:.2f} uptime x {ia:.2f} (in_aura); self-cast")
    c.add("spirit_resist", c.v("TechResist") * up, f"+{c.v('TechResist'):g}% spirit resist on the target (self), x {up:.2f}")
    c.add("debuff_resist", c.v("StatusResistancePercent") * up, f"+{c.v('StatusResistancePercent'):g}% debuff resist, x {up:.2f}")
    c.nv("team", "AbilityCastRange", "AuraRadius", note="can go on an ally")


@model("upgrade_spirit_burn")
def _(c):
    t = c.a("triggers")
    cd = c.v("ImmunityDuration")
    n = c.procs(cd) * t
    d = c.v("ExplosionDamage") + c.v("DPS") * c.v("DebuffDuration")
    c.add("spirit_extra", ("Spirit Burn", d * n, "spirit"), f"{c.v('ExplosionDamage'):g} + {c.v('DPS'):.1f}/s x 7 s once you deal "
          f"{c.v('DamageThreshold'):g} spirit damage in 5 s; {n:g} per fight (triggers)")
    c.nv("enemy_heal", "HealAmpReceivePenaltyPercent", "HealAmpRegenPenaltyPercent")
    c.read("DamageThresholdDuration", "ExplosionRadius", "DamagePctVsNonHeroes", "TechRadiusMultiplier")


@model("upgrade_transcendent_cooldown")
def _(c):
    c.add("cdr", c.v("CooldownReduction"), f"ability cooldown -{c.v('CooldownReduction'):g}%")
    c.add("item_cdr", c.v("ItemCooldownReduction"), f"item cooldown -{c.v('ItemCooldownReduction'):g}%")


@model("upgrade_aoe_root")
def _(c):
    c.nv("cc", "TetherDuration", "CaptureRadius", "SlowPercent", "AbilityDuration", "GroundDashReductionPercent",
         "AbilityCastRange", "TetherRadius", note="pull and slow")
    c.read("TechRadiusMultiplier")


# ---------------------------------------------------------------- Weapon
def _range_gated(c, k, close):
    s = c.a("close_share")
    s = s if close else 1 - s
    v = c.v(k)
    c.add("weapon_pct", v * s, f"+{v:g}% weapon damage {'within' if close else 'beyond'} 15 m, x {s:.2f} (close_share)")


@model("upgrade_close_range")
def _(c):
    _range_gated(c, "CloseRangeBonusWeaponPower", True)
    c.read("CloseRangeBonusDamageRange")


def _headshot_bonus(c, k):
    hs = c.a("hs_rate")
    if c.phase != 3:
        c.read(k)
        return
    rps = c.R.get("rps", 0.0) * c.R.get("pellets_hit", 1)
    wait = 1 / (hs * rps) if hs > 0 and rps > 0 else 1e9
    n = c.procs(c.block_cd(k), wait) if hs > 0 else 0
    d = c.v(k) * c.R.get("headshot_mult", 1.0)
    c.add("gun_extra", (c.name, d * n / c.T(), "bullet"), f"+{c.v(k):.0f} on a headshot (x{c.R.get('headshot_mult', 1):.2f} crit) "
          f"x {n:g} per fight (hs_rate {hs:g})")


@model("upgrade_headshot_booster")
def _(c):
    _headshot_bonus(c, "HeadShotBonusDamage")
    c.read("ProcChance")


@model("upgrade_medic_bullets")
def _(c):
    n = c.procs(c.block_cd("HealFromHero"))
    c.add("heal", c.v("HealFromHero") * n, f"heal {c.v('HealFromHero'):g} per proc x {n:g}")
    c.nv("npc", "HealFromNPC")
    c.read("Radius", "ProcChance")


@model("upgrade_active_reload")
def _(c):
    p = c.a("active_reload_hit")
    up = c.uptime(c.v("AbilityDuration"), c.block_cd("BonusFireRate")) * p
    c.add("fire_rate_pct", c.v("BonusFireRate") * up, f"+{c.v('BonusFireRate'):g}% fire rate after a perfect reload, x {up:.2f} (active_reload_hit)")
    c.add("bullet_lifesteal", c.v("BulletLifestealPercent") * up, f"+{c.v('BulletLifestealPercent'):g}% bullet lifesteal, same")
    c.nv("move", "BonusMoveSpeed")
    c.add("info", 0, "a perfect reload also finishes the reload at once (not counted)")


@model("upgrade_fleetfoot_boots")
def _(c):
    c.nv("move", "ActiveBonusMoveSpeed", "SlowResistancePercent", "AbilityDuration",
         "MoveWhileShootingSpeedPenaltyReductionPercent", "MoveWhileZoomedSpeedPenaltyReductionPercent")


@model("upgrade_intensifying_clip")
def _(c):
    c.rule("INTENSIFY_RAMP")
    c.conditional = True     # a ramp while firing: not on the stat panel
    w = c.env["hero_weapon"]
    t = (w.get("ClipSize") or 0) / c.base_rps() if c.base_rps() else 0
    tm = c.v("ShootDurationForMax")
    avg = (t / tm / 2) if t <= tm else (1 - tm / (2 * t))
    m = c.v("BaseAttackDamagePercentAtMaxDuration")
    c.add("weapon_pct", m * avg, f"up to +{m:g}% after {tm:g}s of firing; a clip lasts {t:.1f}s, average x {avg:.2f}")
    c.read("BaseAttackDamagePercent")   # empty value in the files


@model("upgrade_kinetic_sash")
def _(c):
    dj = c.a("dash_jumps")
    up = min(1.0, dj * c.v("AbilityDuration") / c.T())
    c.add("fire_rate_pct", c.v("BonusFireRate") * up, f"+{c.v('BonusFireRate'):g}% fire rate after a dash-jump, x {up:.2f} (dash_jumps)")
    c.nv("timing", "BonusClipSize", note="+6 ammo after a dash-jump")


@model("upgrade_long_range")
def _(c):
    _range_gated(c, "LongRangeBonusWeaponPower", False)
    c.read("LongRangeBonusWeaponPowerMinRange")


@model("upgrade_melee_charge")
def _(c):
    c.add("heavy_melee_pct", c.v("BonusHeavyMeleeDamage"), f"next heavy melee +{c.v('BonusHeavyMeleeDamage'):g}% (cd 5 s)")


@model("upgrade_crackshot")
def _(c):
    if c.phase != 3:
        c.read("ProcBonusMagicDamage")
        return
    n = c.procs(c.block_cd("ProcBonusMagicDamage"))
    d = c.v("ProcBonusMagicDamage")
    c.add("gun_extra", ("Mystic Shot", d * n / c.T(), "spirit"), f"+{d:.0f} spirit on a bullet every {c.block_cd('ProcBonusMagicDamage'):g}s, x {n:g} per fight")
    c.read("Radius", "ProcChance", "ProcCooldown")


@model("upgrade_pristine_emblem")
def _(c):
    s = c.a("target_above_50")
    v = c.v("BaseAttackDamagePercentBonus")
    c.add("weapon_pct", v * s, f"+{v:g}% weapon damage vs targets above 50% HP, x {s:.2f} (target_above_50)")
    c.read("EnemyLifeThreshold")


@model("upgrade_rechargingbullets")
def _(c):
    n = c.procs(c.block_cd("DamageThreshold"))
    c.read("DamageThreshold")
    c.add("charged_extra_casts", n, f"+{n:g} charge of each charged ability per fight (after 200 weapon damage in 3.5 s)")
    c.read("DamageWindow")


@model("upgrade_slowing_bullets")
def _(c):
    c.nv("cc", "SlowPercent", "GroundDashReductionPercent", "SlowDuration", "BuildUpPerShot", "BuildUpDuration")


@model("upgrade_tech_defense_shredders")
def _(c):
    _shred_passive(c, "TechArmorDamageReduction", "spirit_shred", "target spirit resist from your bullets")
    u = c.a("debuff_uptime")
    c.add("spirit_lifesteal", c.v("AbilityLifestealPercentHero") * u, f"+{c.v('AbilityLifestealPercentHero'):g}% spirit lifesteal vs the target")
    c.read("DebuffDuration")
    c.nv("team", note="allies also get the spirit lifesteal")


@model("upgrade_split_shot")
def _(c):
    h = c.a("heroes_hit")
    cd = c.block_cd("WeaponDamagePerStack")
    if h > 1:
        st = min(c.v("MaxStacks"), (h - 1) * c.v("BonusShotsDuration") * c.base_rps() * c.a("stack_share"))
        up = c.uptime(c.v("WeaponDamageBonusDuration"), cd)
        c.add("weapon_pct", c.v("WeaponDamagePerStack") * st * up, f"+{c.v('WeaponDamagePerStack'):g}% per stack x {st:.1f} (heroes_hit, stack_share), x {up:.2f}")
    else:
        c.read("WeaponDamagePerStack", "MaxStacks", "BonusShotsDuration", "WeaponDamageBonusDuration")
        c.add("info", 0, "multishot only pays when it hits 2+ heroes (heroes_hit = 1): nothing counted")
    c.nv("timing", "BulletSplitShot", "SpreadAngleDegrees", note="extra bullets go to other targets")


@model("upgrade_weapon_backstabber")
def _(c):
    s = c.a("close_share")
    up = c.uptime(c.v("DebuffDuration"), c.block_cd("DPS")) * s
    c.add("spirit_extra", ("Stalker wound", c.v("DPS") * c.T() * up, "spirit"), f"{c.v('DPS'):g} spirit DPS wound, x {up:.2f} (close_share)")
    c.add("bullet_shred", c.v("BulletResistReduction") * up, f"target bullet resist {c.v('BulletResistReduction'):g}%, x {up:.2f}", peak=c.v("BulletResistReduction"))
    c.nv("vision", "AbilityDuration", "DebuffRadius", note="wounded enemies are revealed")
    c.nv("move", "BonusMoveSpeed")
    c.read("ProcRadius")


@model("upgrade_headshot_booster2")
def _(c):
    hs = c.a("hs_rate")
    u = c.a("debuff_uptime") if hs > 0 else 0
    c.add("bullet_shred", c.v("BulletResistReduction") * u, f"target bullet resist {c.v('BulletResistReduction'):g}% for 12 s after a headshot, x {u:.2f}", peak=c.v("BulletResistReduction"))
    c.read("DebuffDuration", "DiminishingMultiplier")


@model("upgrade_thermal_detonator")
def _(c):
    cd = c.block_cd("DPS")
    d0, inc, mx = c.v("DPS"), c.v("DPSIncrease"), c.v("DPSMax")
    dur = c.v("AbilityDuration")
    t1 = min(dur, (mx - d0) / inc) if inc > 0 else dur
    per = d0 * t1 + inc * t1 * t1 / 2 + mx * max(0.0, dur - t1)
    n = c.procs(cd)
    ia = c.a("in_aura")
    c.add("spirit_extra", ("Alchemical Fire", per * n * ia, "spirit"), f"{d0:.0f}/s rising {inc:.1f}/s to {mx:.0f}/s for {dur:g}s = {per:.0f} per cast x {n:g} x {ia:.2f} (in_aura)")
    up = c.uptime(dur, cd) * ia
    c.add("bullet_shred", c.v("BulletArmorReduction") * up, f"target bullet resist {c.v('BulletArmorReduction'):.1f}% inside, x {up:.2f}", peak=c.v("BulletArmorReduction"))
    c.read("Radius", "NonHeroReductionPercent")


@model("upgrade_bulletshredimbue")
def _(c):
    c.add("imbue_range", c.v("TechRangeMultiplier"), f"imbued ability range +{c.v('TechRangeMultiplier'):g}%")
    c.add("imbue_radius", c.v("TechRadiusMultiplier"), "imbued ability radius, same")
    h = c.a("heroes_hit")
    cdi = c.env["imbue_cd"].get(c.key) or 0
    up = c.uptime(c.v("AbilityDuration"), cdi)
    c.add("weapon_pct", c.v("WeaponPowerPerStack") * h * up, f"+{c.v('WeaponPowerPerStack'):g}% weapon damage per hero hit by the imbued ability x {h:g}, uptime {up:.2f}")
    c.nv("npc", "WeaponPowerPerStackNonHero", "NonHeroStackLimit")


def _stacks(c, per_key, max_key, ch, text):
    st = c.v(max_key) * c.a("stack_share")
    v = c.v(per_key)
    c.add(ch, v * st, f"{text} {v:g} per stack x {st:.1f} stacks (stack_share)")


@model("upgrade_berserker")
def _(c):
    _stacks(c, "WeaponPowerPerStack", "MaxStacks", "weapon_pct", "+% weapon damage per 120 damage taken:")
    c.read("DamageToStack", "DamageDuration")


@model("upgrade_blood_tribute")
def _(c):
    t = c.a("toggle_on")
    c.add("fire_rate_pct", c.v("BonusFireRate") * t, f"+{c.v('BonusFireRate'):g}% fire rate while toggled on (toggle_on {t:g})")
    c.add("debuff_resist", c.v("StatusResistancePercent") * t, f"+{c.v('StatusResistancePercent'):g}% debuff resist while on")
    c.add("hp_drain", c.v("HealthDrainedPerSecond") * t, f"costs {c.v('HealthDrainedPerSecond'):g} HP/s while on")
    c.nv("move", "BonusMoveSpeed")


@model("upgrade_burst_fire")
def _(c):
    cd = c.block_cd("ActivatedFireRate")
    up = c.uptime(c.v("AbilityDuration"), cd)
    c.add("fire_rate_pct", c.v("ActivatedFireRate") * up, f"+{c.v('ActivatedFireRate'):g}% fire rate {c.v('AbilityDuration'):g}s/{cd:g}s on a hero hit, x {up:.2f}")
    c.nv("move", "BonusMoveSpeed")


@model("upgrade_non_player_bonus_sacrifice")
def _(c):
    cd = c.block_cd("BaseAttackDamagePercent")
    s = min(1.0, c.v("AbilityDuration") / cd)
    c.rule("CULTIST_UPTIME (buff share = duration / cooldown over a game, not a fight)")
    c.conditional = True     # a buff after eating an NPC: not on the stat panel
    c.add("weapon_pct", c.v("BaseAttackDamagePercent") * s, f"+{c.v('BaseAttackDamagePercent'):.1f}% weapon damage buff {c.v('AbilityDuration'):g}s/{cd:g}s, x {s:.2f}")
    c.add("health", c.v("BonusHealth") * s, f"+{c.v('BonusHealth'):.0f} HP buff, x {s:.2f}")
    c.add("range_pct", c.v("TechRangeMultiplier") * s, "ability range buff, same share")
    c.add("radius_pct", c.v("TechRadiusMultiplier") * s, "ability radius buff, same share")
    c.nv("econ", "BonusSoulsPct", "AbilityCastRange", note="eats an NPC for 170% souls")
    c.nv("timing", "BonusAbilityCharges", note="+1 ability charge during the buff")


@model("upgrade_reinforcing_casings")
def _(c):
    _stacks(c, "BulletResistPerStack", "MaxArmorStacks", "bullet_resist", "bullet resist % per hero hit:")
    c.read("BulletResistDuration")


@model("upgrade_express_shot")
def _(c):
    c.rule("EXPRESS_SHOT (two shots each with +X% weapon damage)")
    if c.phase != 3:
        c.read("ProcBaseAttackDamagePercent")
    else:
        n = c.procs(c.block_cd("ProcBaseAttackDamagePercent"))
        p = c.v("ProcBaseAttackDamagePercent")
        b = c.R.get("base_bullet", 0.0) * c.R.get("pellets_hit", 1)
        c.add("gun_extra", ("Express Shot", 2 * b * p / 100 * n / c.T(), "bullet"), f"two shots with +{p:.0f}% weapon damage each, x {n:g} per fight")
    c.nv("aim", "ProcBulletVelocity", "ProcAmmoConsumed", "ProcBaseAttackDamagePercentAltFire", note="alt-fire version and bullet speed")


@model("upgrade_headhunter")
def _(c):
    _headshot_bonus(c, "HeadShotBonusDamage")
    hs = c.a("hs_rate")
    if c.phase == 3 and hs > 0:
        rps = c.R.get("rps", 0.0) * c.R.get("pellets_hit", 1)
        n = c.procs(c.block_cd("HeadShotBonusDamage"), 1 / (hs * rps) if rps else 1e9)
        h = c.v("HealPercentPerHeadshot") / 100 * c.R.get("max_health", 0)
        c.add("heal", h * n, f"heal {c.v('HealPercentPerHeadshot'):.1f}% max HP per proc x {n:g}")
    else:
        c.read("HealPercentPerHeadshot")
    c.nv("move", "BonusMoveSpeed", "MovementSpeedBonusDuration")
    c.read("ProcChance")


@model("upgrade_dps_aura")
def _(c):
    c.rule("AURA_INCLUDES_SELF")
    c.add("bullet_resist", c.v("BulletResist"), f"+{c.v('BulletResist'):g}% bullet resist aura (counted on you too)")
    cd = c.block_cd("BonusFireRate")
    up = c.uptime(c.v("AbilityDuration"), cd)
    c.add("fire_rate_pct", c.v("BonusFireRate") * up, f"+{c.v('BonusFireRate'):g}% fire rate active 7 s/{cd:g}s, x {up:.2f}")
    c.nv("team", "Radius", "ActiveRadius", "NonHeroMult", note="the aura and the active also cover allies in 35 m")
    c.nv("move", "ActiveBonusMoveSpeed")


@model("upgrade_hollow_point_rounds")
def _(c):
    c.read("LifeThreshold", "DebuffDuration")
    s = c.a("hp_above_65")
    c.add("weapon_pct", c.v("BaseAttackDamagePercent") * s, f"+{c.v('BaseAttackDamagePercent'):g}% weapon damage above 65% HP, x {s:.2f} (hp_above_65)")
    c.add("bullet_shred", c.v("BulletArmorReduction") * s, f"target bullet resist {c.v('BulletArmorReduction'):g}% above 65% HP, x {s:.2f}", peak=c.v("BulletArmorReduction"))


@model("upgrade_bullet_armor_reduction_aura")
def _(c):
    ia = c.a("in_aura")
    m1 = c.v("SingleTargetPlayerMultiplier")
    m = m1 if c.a("nearby_enemies") < 1 else 1
    c.add("bullet_shred", c.v("BulletArmorReduction") * m * ia, f"enemy bullet resist {c.v('BulletArmorReduction'):g}% x{m:g} (one enemy near) in 15 m, x {ia:.2f} (in_aura)", peak=c.v("BulletArmorReduction") * m)
    c.add("enemy_fire_slow", c.v("FireRateSlow") * m * c.held(ia), f"enemy fire rate -{c.v('FireRateSlow'):g}% "
          f"x{m:g}, x {c.held(ia):.2f}", peak=c.v("FireRateSlow") * m)
    c.read("Radius")


@model("upgrade_close_quarter_combat")
def _(c):
    _range_gated(c, "CloseRangeBonusWeaponPower", True)
    c.nv("cc", "SlowPercent", "SlowDuration")
    c.read("CloseRangeBonusDamageRange")


@model("upgrade_cloaking_device_active")
def _(c):
    cd = c.block_cd("AbilityDuration")
    up = c.uptime(c.v("AmbushDuration"), cd)
    c.add("weapon_pct", c.v("AmbushBonusWeaponDamage") * up, f"+{c.v('AmbushBonusWeaponDamage'):g}% weapon damage for 5 s after you leave stealth, x {up:.2f}")
    c.add("sp", c.v("AmbushBonusTechPower") * up, f"+{c.v('AmbushBonusTechPower'):g} SP for the ambush, x {up:.2f}")
    c.nv("vision", "StatusEffectInvisible", "AbilityDuration", "SpottedRadius", "InvisMoveSpeedMod", "AmbushBuildUpDuration",
         "InvisCancelOnDamage", "InvisFadeToDuration", "RevealOnDamageDuration", "RevealOnSpottedDuration", "FullInvisDistance",
         note="13 s stealth")


@model("upgrade_sharpshooter")
def _(c):
    _range_gated(c, "LongRangeBonusWeaponPower", False)
    c.read("LongRangeBonusWeaponPowerMinRange")


@model("upgrade_spellslinger_headshots")
def _(c):
    _shred_passive(c, "TechArmorDamageReduction", "spirit_shred", "target spirit resist from your bullets")
    u = c.a("debuff_uptime")
    c.add("spirit_lifesteal", c.v("AbilityLifestealPercentHero") * u, f"+{c.v('AbilityLifestealPercentHero'):g}% spirit lifesteal vs the target")
    hs = c.a("hs_rate")
    st = c.v("MaxStacks") * c.a("stack_share") if hs > 0 else 0
    c.add("spirit_shred", c.v("MagicResistReduction") * st, f"headshot stacks {c.v('MagicResistReduction'):g}% x {st:.1f} (stack_share)", peak=c.v("MagicResistReduction") * c.v("MaxStacks"))
    c.read("DebuffDuration")
    c.nv("team", note="allies also get the spirit lifesteal")


def _tesla(c, chance_key):
    if c.phase != 3:
        c.read("DamagePerChain", chance_key, "BonusPerChain")
    else:
        cd = c.block_cd("DamagePerChain")
        rate = min(c.R.get("sustained_rps", 0.0) * c.R.get("pellets_hit", 1) * c.v(chance_key) / 100, 1 / cd)   # with reloads
        d = c.v("DamagePerChain")
        c.add("gun_extra", ("Tesla shock", d * rate, "spirit"), f"{d:.0f} spirit, {c.v(chance_key):g}% of hits (max one per {cd:g}s) = {rate:.2f}/s")
        ne = min(c.a("nearby_enemies"), c.v("ChainCount"))
        c.add("other_targets", c.v("BonusPerChain") * rate * c.T() * ne, f"jumps to {ne:g} nearby enemies (nearby_enemies)")
    c.read("ChainCount", "ChainRadius", "ChainTickRate")


@model("upgrade_chain_lightning")
def _(c):
    _tesla(c, "ProcChance")


@model("upgrade_toxic_bullets")
def _(c):
    up, shots, t = _buildup_uptime(c)
    p = c.v("DotHealthPercent")
    thp = c.env["target_hp"]
    c.add("spirit_extra", ("Toxic Bullets bleed", p / 100 * thp * c.T() * up, "spirit"),
          f"bleed {p:.2f}% of target max HP ({thp:,.0f}) per s after {shots} shots ({t:.1f}s), x {up:.2f}")
    c.nv("enemy_heal", "HealAmpReceivePenaltyPercent", "HealAmpRegenPenaltyPercent")
    c.read("DotDuration", "BuildUpDuration", "DotMultiplerTroopers")


@model("upgrade_weighted_shots")
def _(c):
    c.nv("cc", "SlowPercent", "GroundDashReductionPercent", "SlowDuration", "BuildUpPerShot", "BuildUpDuration")


@model("upgrade_aprounds")
def _(c):
    c.add("bullet_ignore", c.v("ProcChance") / 100, f"{c.v('ProcChance'):g}% of bullets ignore bullet resist (and pierce)")


@model("upgrade_capacitor")
def _(c):
    _tesla(c, "ProcChance")
    d = c.v("Damage")
    n = c.procs(c.block_cd("Damage"))
    c.add("spirit_extra", ("Capacitor shot", d * n, "spirit"), f"{d:.0f} spirit x {n:g} casts")
    c.nv("cc", "MaxSlowPercent", "SlowDuration", note="strong slow, no stamina")


@model("upgrade_banshee_slugs")
def _(c):
    hs = c.a("hs_rate")
    u = c.a("debuff_uptime") if hs > 0 else 0
    c.add("bullet_shred", c.v("BulletResistReduction") * u, f"target bullet resist {c.v('BulletResistReduction'):g}% after a headshot, x {u:.2f}", peak=c.v("BulletResistReduction"))
    c.add("spirit_shred", c.v("MagicResistReduction") * u, f"target spirit resist {c.v('MagicResistReduction'):g}%, x {u:.2f}", peak=c.v("MagicResistReduction"))
    c.nv("enemy_heal", "HealAmpRegenPenaltyPercent", "HealAmpReceivePenaltyPercent")
    c.read("DebuffDuration", "DiminishingMultiplier")


@model("upgrade_crushing_fists")
def _(c):
    c.add("heavy_melee_pct", c.v("BonusHeavyMeleeDamage"), f"next heavy melee +{c.v('BonusHeavyMeleeDamage'):g}%")
    m = c.a("melee_hits")
    st = min(c.v("MaxStacks"), m * c.v("HeavyMeleeMultiplier"))
    up = min(1.0, m * c.v("DebuffDuration") / c.T()) if m else 0
    c.add("bullet_shred", c.v("BulletResistReduction") * st * up, f"target bullet resist {c.v('BulletResistReduction'):g}% x {st:g} stacks (melee_hits heavy), x {up:.2f}", peak=c.v("BulletResistReduction") * c.v("MaxStacks"))
    c.nv("cc", "StunDuration", note="stun at max stacks")
    c.nv("timing", "LightMeleeAmmo", note="melee restores ammo")
    c.read("LightMeleeStacks")


@model("upgrade_fervor")
def _(c):
    s = c.a("hp_below_50")
    c.add("fire_rate_pct", c.v("FervorFireRate") * s, f"+{c.v('FervorFireRate'):g}% fire rate below 50% HP, x {s:.2f} (hp_below_50)")
    c.add("debuff_resist", c.v("FervorStatusResistancePercent") * s, f"+{c.v('FervorStatusResistancePercent'):g}% debuff resist below 50% HP, x {s:.2f}")
    c.nv("move", "FervorMovespeed")
    c.read("AbilityDuration", "LowHealthThreshold")


@model("upgrade_glass_cannon")
def _(c):
    k = min(c.a("kills"), c.v("MaxStacks"))
    c.add("fire_rate_pct", c.v("FireRatePerKill") * k, f"+{c.v('FireRatePerKill'):g}% fire rate per kill x {k:g} (kills)")
    c.nv("timing", "BonusClipPerKill", "SlowPercent", "SlowDuration", "BuildUpDuration", "BuildUpPerShot",
         note="hidden lines (ammo per kill, a slow) not on the tooltip")


@model("upgrade_critshot")
def _(c):
    c.rule("LUCKY_SHOT (bonus = +100% weapon damage on that bullet, added to the multiplier, no crit)")
    if c.phase != 3:
        c.read("CritDamagePercent", "ProcChance")
    else:
        p, ch = c.v("CritDamagePercent"), c.v("ProcChance")
        b = c.R.get("base_bullet", 0.0) * c.R.get("pellets_hit", 1) * c.R.get("sustained_rps", 0.0)
        c.add("gun_extra", ("Lucky Shot", b * p / 100 * ch / 100, "bullet_nocrit"), f"{ch:g}% of bullets +{p:g}% weapon damage")
    c.read("Radius")


@model("upgrade_ricochet")
def _(c):
    ne = min(c.a("nearby_enemies"), c.v("RicochetTargets"))
    if c.phase == 3:
        c.add("other_targets", c.R.get("gun_fight_dps", 0.0) * c.v("RicochetDamagePercent") / 100 * ne * c.T(),
              f"{c.v('RicochetDamagePercent'):g}% of each bullet to {ne:g} nearby enemies (nearby_enemies)")
    else:
        c.read("RicochetDamagePercent")
    c.read("RicochetRadius")


@model("upgrade_proc_silence")
def _(c):
    # the -25% spirit debuff lasts DebuffDuration after the bullet build-up fills; the target is then immune to
    # build-up for ImmunityDuration after the silence, so one debuff per fight [text: upgrade_proc_silence_desc]
    _, shots, t = _buildup_uptime(c)
    T, d = c.T(), c.v("DebuffDuration")
    u = c.held(min(max(0.0, T - t), d) / T if T else 0.0)
    c.add("enemy_spirit_out", -c.v("TechDamageReduction") * u,
          f"target spirit damage {c.v('TechDamageReduction'):g}% for {d:g}s once the build-up fills ({shots} hits, "
          f"{t:.1f}s of firing with every bullet hitting), x {u:.2f} of a {T:g}s fight (fight_s)",
          peak=-c.v("TechDamageReduction"))
    c.nv("cc", "SilenceDuration", "ImmunityDuration", "BuildUpPerShot", "BuildUpDuration", note="build-up silence 2.5 s")
    c.read("DebuffDuration")


@model("upgrade_enchanted_holsters")
def _(c):
    st = min(c.v("MaxStacks"), c.base_casts()) * c.a("stack_share")
    c.add("fire_rate_pct", c.v("BonusFireRate") * st, f"+{c.v('BonusFireRate'):g}% fire rate per cast stack x {st:.1f} (casts, stack_share)")
    c.add("reload_pct", c.v("ReloadSpeedMultipler") * st, f"reload time {c.v('ReloadSpeedMultipler'):g}% per stack x {st:.1f}")
    c.read("BuffDuration")


@model("upgrade_tech_overflow")
def _(c):
    up, shots, t = _buildup_uptime(c)
    up = min(up, c.v("AbilityDuration") / c.T())
    c.add("fire_rate_pct", c.v("BonusFireRate") * up, f"+{c.v('BonusFireRate'):g}% fire rate once charged ({shots} shots, {t:.1f}s), x {up:.2f}")
    c.add("sp", c.v("BonusSpirit") * up, f"+{c.v('BonusSpirit'):g} SP once charged, x {up:.2f}")
    c.add("spirit_lifesteal", c.v("BonusSpiritLifesteal") * up, f"+{c.v('BonusSpiritLifesteal'):g}% spirit lifesteal once charged, x {up:.2f}")
    c.read("BuildUpDuration")
