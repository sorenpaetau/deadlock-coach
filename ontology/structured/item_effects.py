"""Reviewed item interactions. Card section numbers distinguish active and passive text.

The rows select fields rather than copying the numbers. Magnitudes are unsigned
when the effect already names the direction. Item variants are deltas, not included.
"""


def extract(add, rule, items, cards):
    keys = {item["Name"]: key for key, item in items.items()}

    def mark(name, effect, value=None, duration=None, *, info=2, target="enemy",
             p="applies", unit="%", condition=None, tag="text", kind=None,
             extra_src=None, **q):
        key = keys[name]
        item = items[key]
        section = cards[key][f"Info{info}"]
        loc = (section.get("DescKey") or "").lstrip("#")
        # Cite the exact item-data field each number comes from.
        fields = [f for f in (value, duration) if f]
        refs = [f"json/item-data.json#{key}.{f}" for f in fields] or [f"json/item-data.json#{key}"]
        if loc and tag != "file":
            refs.insert(0, f"localizations/english.json#{loc}")
        else:
            refs.append(f"json/item-cards.json#{key}.Info{info}")
        if extra_src:
            refs.append(extra_src)

        q["part"] = (section["Type"] or item["Activation"]).lower()
        if condition:
            q["condition"] = condition.format_map(item)
        if duration:
            q["duration_s"] = item[duration]
            q["duration_field"] = duration
        if value:
            raw = item[value]
            scales = raw.get("Scale") if isinstance(raw, dict) else None
            scales = scales if isinstance(scales, list) else [scales] if scales else []
            scaling = [{"of": "magnitude", "stat": s["Type"], "coefficient": s["Value"]}
                       for s in scales if s.get("Value")]
            if scaling:
                q["scaling"] = scaling
            if isinstance(raw, dict):
                raw = raw["Value"]
            if isinstance(raw, str) and raw.endswith("m"):
                raw = float(raw[:-1])
            q.update(magnitude=abs(raw), unit=unit, field=value)
        q.update(target=target, p=p, src=" + ".join(refs), tag=tag)
        if kind:
            rule(name, effect, kind, **q)
        else:
            add(name, effect, **q)

    def own(name, effect, *args, **q):
        mark(name, effect, *args, target="self", **q)

    def friendly(name, effect, *args, **q):
        """A friendly target spell explicitly marked as self-castable."""
        mark(name, effect, *args, target="ally", can_self_cast=True, **q)

    # General effects stay as one rule. A trigger is not itself a cleanse.
    time = "AbilityDuration"
    debuff = "DebuffDuration"
    buff = "BuffDuration"
    locked = dict(cannot_activate_while=["stun", "sleep"],
                  condition="cannot activate while stunned or asleep")
    # Scopes paraphrase each tooltip. "Debuffs" include crowd control in the game's
    # own wording, so each debuff rule covers both kinds (build.COVERS).
    own("Dispel Magic", "dispel_magic_removes_debuffs", p="removes", kind="debuff",
        scope="all non-ultimate negative effects", exceptions=("from ultimates",), **locked)
    own("Dispel Magic", "healing", "HealOnActivate", unit="HP", condition="if anything was purged")
    own("Dispel Magic", "move_speed", "ActiveBonusMoveSpeed", buff, unit="m/s",
        condition="if anything was purged")
    friendly("Divine Barrier", "divine_barrier_cleanse", p="removes", kind="debuff",
             scope="all non-stun debuffs", exceptions=("stun",))
    own("Cheat Death", "cheat_death_cleanse", p="removes", kind="debuff",
        scope="all non-stun debuffs", exceptions=("stun",), condition="on otherwise lethal damage")
    for effect, value in (("death_immunity", None), ("healing_reduction", "HealAmpReceivePenaltyPercent"),
                          ("damage_reduction", "DeathImmunityDamageReduction")):
        own("Cheat Death", effect, value, "DeathImmunityDuration", condition="on otherwise lethal damage")
    mark("Cursed Relic", "cursed_relic_strips_buffs", info=1, p="removes", kind="buff",
         scope="all non-ultimate buffs", exceptions=("from ultimates",))
    own("Counterspell", "counterspell_parry", duration="SpellParryDuration", kind="debuff",
        p="blocks", scope="damage and effects of the parried ability or item",
        condition="enemy ability or item caught by next parry (includes its damage)")
    own("Counterspell", "healing", "HealOnSuccess", unit="HP", condition="successful spell parry")
    own("Counterspell", "spirit_power", "SpiritPower", buff, unit="power", condition="successful spell parry")
    own("Counterspell", "move_speed", "BonusMoveSpeed", buff, unit="m/s", condition="successful spell parry")

    # Unstoppable names five immunities and also suppresses other negative status
    # effects while active. Suppression is a block for the duration, not a purge.
    for effect in ("stun", "silence", "sleep", "root", "disarm"):
        own("Unstoppable", effect, duration=time, p="blocks", **locked)
    own("Unstoppable", "unstoppable_suppresses_debuffs", duration=time, p="blocks", kind="debuff",
        scope="negative status effects (suppressed while active)", **locked)
    # The item's modifier is not in the dump. Every "Unstoppable" class modifier that is
    # (e.g. Seismic Impact T3) carries SlowImmune in its state mask.
    own("Unstoppable", "slow", duration=time, p="blocks", tag="inferred",
        condition="Unstoppable state mask includes SlowImmune",
        extra_src="json/ability-data.json#citadel_ability_bull_leap.ImmunityModifier.EnabledStateMask")
    for effect in ("stun", "chain", "root", "sleep", "silence", "fear"):
        own("Indomitable", effect, p="removes", condition="next qualifying effect, automatically")
    own("Indomitable", "barrier", "VexBarrierCombatBarrier", time, unit="HP",
        condition="after automatically cleansing stun, chain, root, sleep, silence or fear")
    own("Reactive Barrier", "barrier", "VexBarrierCombatBarrier", time, unit="HP",
        condition="when stunned, chained, rooted, slept or silenced")
    own("Metal Skin", "bullet_damage", duration=time, p="blocks")
    own("Metal Skin", "slow", "ActiveMoveSpeedPenalty", time, unit="m/s", tag="file",
        condition="holder's movement penalty", extra_src="localizations/english.json#ActiveMoveSpeedPenalty_label")
    own("Metal Skin", "dash_reduction", "GroundDashReductionPercent", time, tag="file",
        extra_src="localizations/english.json#GroundDashReductionPercent_label")
    own("Ethereal Shift", "invulnerability", duration=time, info=1)
    own("Magic Carpet", "slow", duration=time, p="blocks", condition="while flying, ends on any action")
    own("Leech", "healing_reduction", p="reduces", info=1, condition="enemy-applied only",
        extra_src="localizations/english.json#upgrade_damage_recycler_desc")
    # Two separate chances in the files; the tooltip says "either ... or". How they combine is untested.
    for effect, chance, what in (("bullet_damage", "DeflectionPercent", "deflects the bullet and all its weapon damage"),
                                 ("bullet_on_hit", "BulletProcDeflectionPercent", "stops the bullet's on-hit effects")):
        own("Plated Armor", effect, p="blocks", condition=f"chance per bullet: {what}",
            chance_pct=items[keys["Plated Armor"]][chance], extra_src=f"json/item-data.json#{keys['Plated Armor']}.{chance}")
    own("Spellbreaker", "spirit_damage", "SpiritDamageReductionProc", p="reduces",
        condition="next high spirit hit (threshold {DamageThreshold})",
        threshold=items[keys["Spellbreaker"]]["DamageThreshold"])
    resist = "debuff duration"
    own("Debuff Reducer", "debuff_reducer_duration", "StatusResistancePercent", p="reduces",
        kind="debuff", scope="duration of all negative effects", condition="duration only")
    for name in ("Spellbreaker", "Unstoppable", "Weighted Shots", "Blood Tribute"):
        field = "InnateStatusResistancePercent" if name == "Blood Tribute" else "StatusResistancePercent"
        own(name, name.lower().replace(" ", "_") + "_resist", field, info=1,
            p="reduces", kind="debuff", scope=resist, condition="innate debuff resistance", tag="file",
            extra_src=f"localizations/english.json#{field}_label")
    own("Blood Tribute", "blood_tribute_active_resist", "StatusResistancePercent", scope=resist,
        p="reduces", kind="debuff", condition="while toggled, costs {HealthDrainedPerSecond} HP/s")
    own("Frenzy", "frenzy_resist", "FervorStatusResistancePercent", time, p="reduces", scope=resist,
        kind="debuff", condition="below {LowHealthThreshold}% HP, also reduces existing debuffs")
    friendly("Scourge", "scourge_resist", "StatusResistancePercent", time, p="reduces", scope=resist,
             kind="debuff", condition="also reduces existing debuffs")
    own("Enduring Speed", "slow", "SlowResistancePercent", p="reduces", condition="enemy movement penalties")
    own("Juggernaut", "slow", "SlowResistancePercent", p="reduces", info=1, tag="file")
    own("Fleetfoot", "slow", "SlowResistancePercent", time, info=3, p="reduces")
    own("Fleetfoot", "move_speed", "ActiveBonusMoveSpeed", time, info=3, unit="m/s")
    own("Fleetfoot", "shooting_penalty", p="removes", condition="movement penalty while firing")
    own("Fury Trance", "shooting_penalty", duration=time, p="removes")

    # Control. Do not assign a slow's duration to a separate disarm or silence.
    # Two phases, like Static Charge: a countdown on the target, then the stun. Answers differ per phase.
    mark("Knockdown", "delayed_stun", duration="StunDelay", condition="countdown, then the stun",
         magnitude_note="a timer, no size")
    mark("Knockdown", "stun", duration="StunDuration",
         condition="after {StunDelay}s, lasts longer on airborne targets")
    mark("Crushing Fists", "stun", duration="StunDuration", info=3,
         condition="at {MaxStacks} melee stacks, heavy melee applies two")
    mark("Lightning Scroll", "stun", duration="StunDuration",
         condition="{DelayBeforeStun}s after ultimate damage, once per target per ultimate",
         extra_src="localizations/english.json#upgrade_ultimate_burst_hint")
    mark("Arctic Blast", "freeze", duration="FreezeDuration")
    mark("Arctic Blast", "slow", "SlowPercent", "SlowDuration", condition="after freeze")
    mark("Arctic Blast", "stamina_regen_lock", duration="SlowDuration", condition="while slowed after freeze")
    mark("Silence Wave", "silence", duration=time, condition="does not interrupt channeled abilities")
    mark("Focus Lens", "silence", duration=time,
         condition="{PercentDamage}% of damage dealt during silence reapplied when it ends")
    mark("Silencer", "silence", duration="SilenceDuration", info=3,
         condition="bullet buildup, immune to more buildup for {ImmunityDuration}s after silence")
    mark("Silencer", "damage_reduction", "TechDamageReduction", debuff, condition="bullets, outgoing spirit only")
    mark("Disarming Hex", "disarm", duration=time)
    mark("Phantom Strike", "disarm", duration_note="not stated in files")
    mark("Phantom Strike", "pull", condition="to ground")
    mark("Phantom Strike", "slow", "SlowPercent", "SlowDuration")
    for effect in ("curse", "silence", "disarm", "item_lock"):
        mark("Cursed Relic", effect, duration=time, info=1)
    mark("Cursed Relic", "interrupt", info=1)
    own("Cursed Relic", "damage_reduction", "OutgoingDamagePenaltyPercent", time, info=1)
    for effect in ("silence", "stamina_lock", "stamina_regen_lock"):
        own("Fury Trance", effect, duration=time)
    mark("Slowing Hex", "movement_silence", duration=time,
         condition="movement items and abilities, does not affect stamina usage")
    mark("Capacitor", "slow", "MaxSlowPercent", "SlowDuration", info=3, condition="decays from maximum")
    mark("Capacitor", "stamina_lock", info=3, duration_note="not stated in files")
    mark("Capacitor", "movement_silence", info=3, condition="movement items and abilities", duration_note="not stated in files")
    mark("Vortex Web", "pull", condition="enemies in capture area")
    mark("Vortex Web", "root", duration="TetherDuration", tag="file")
    mark("Vortex Web", "movement_silence", duration=time, tag="inferred",
         condition="if applied Slowing Hex inherits its silence",
         extra_src="localizations/english.json#upgrade_containment_desc")
    mark("Rescue Beam", "pull", target="ally", condition="optional, once while healing")
    mark("Cold Front", "slow", "MovementSpeedSlow", time)
    mark("Mystic Reverb", "slow", "MovementSpeedSlow", condition="imbued ability hit", duration_note="not stated in files")
    mark("Lightning Scroll", "slow", "MovementSpeedSlow", info=1, tag="file",
         condition="spirit damage", extra_src="localizations/english.json#LightningScrollMysticSlow_label",
         duration_note="not stated on the card")
    mark("Point Blank", "slow", "SlowPercent", "SlowDuration",
         condition="bullet hits within {CloseRangeBonusDamageRange}")
    mark("Lifestrike", "slow", "SlowPercent", "SlowDuration", condition="melee hit")
    for name, info, field, dur, trigger in (
        ("Slowing Bullets", 1, "SlowPercent", "SlowDuration", "bullet buildup"),
        ("Weighted Shots", 2, "SlowPercent", "SlowDuration", "bullet buildup"),
        ("Mystic Slow", 2, "MovementSpeedSlow", time, "spirit damage"),
        ("Slowing Hex", 2, "SlowPercent", time, "also increases gravity"),
        ("Colossus", 2, "SlowPercent", time, "within {Radius} of caster"),
        ("Vortex Web", 2, "SlowPercent", time, "Slowing Hex in capture area"),
    ):
        mark(name, "slow", field, dur, info=info, condition=trigger)
        mark(name, "dash_reduction", "GroundDashReductionPercent", dur, info=info, condition=trigger,
             tag="file", extra_src="localizations/english.json#GroundDashReductionPercent_label")
    mark("Juggernaut", "fire_rate_slow", "FireRateSlow", "FireRateSlowDuration", condition="enemies shooting you")
    mark("Rusted Barrel", "fire_rate_slow", "FireRateSlow", time)
    mark("Suppressor", "fire_rate_slow", "FireRateSlow", time, condition="spirit damage")
    for effect, field in (("fire_rate_slow", "FireRateSlow"), ("bullet_resist_shred", "BulletArmorReduction")):
        mark("Hunter's Aura", effect, field, condition="within {Radius}, doubled vs a lone hero",
             duration_note="while within the aura",
             removal_note="an aura: reapplied while in range, so lasting relief from a purge is not established")

    # Outgoing damage, healing, resistance and periodic effects. The area
    # durations below belong to their aura, not a lingering hero debuff.
    burn = "{DamageThreshold} spirit damage in {DamageThresholdDuration}s, per enemy"
    wound = "weapon damage within {ProcRadius}"
    for name, info, dur, trigger in (
        ("Crippling Headshot", 2, debuff, "headshot"),
        ("Decay", 2, time, "on target"),
        ("Healbane", 2, time, "spirit damage"),
        ("Inhibitor", 2, debuff, "bullet buildup"),
        ("Spirit Burn", 2, debuff, burn),
        ("Toxic Bullets", 1, "DotDuration", "bullet buildup, while bleeding"),
    ):
        mark(name, "healing_reduction", "HealAmpReceivePenaltyPercent", dur, info=info,
             condition=trigger, tag="file" if name == "Decay" else "text")
    mark("Inhibitor", "damage_reduction", "OutgoingDamagePenaltyPercent", debuff, condition="bullet buildup")
    mark("Decay", "damage_over_time", "DotHealthPercent", time, unit="% current HP/s",
         condition="nonlethal, does not proc items")
    mark("Toxic Bullets", "bleed", "DotHealthPercent", "DotDuration", info=1,
         unit="% max HP/s", condition="bullet buildup")
    mark("Spirit Burn", "damage_over_time", "DPS", debuff, unit="damage/s", condition=burn)
    mark("Stalker", "damage_over_time", "DPS", debuff, unit="spirit damage/s", condition=wound)
    mark("Stalker", "reveal", duration=debuff, condition=wound + ", through walls")
    mark("Siphon Bullets", "max_health_steal", "HealthStealPctHero", "StealDuration",
         condition="bullet hit, health restored on expiry")
    own("Siphon Bullets", "max_health", "HealthStealPctHero", "StealDuration", unit="% of victim max HP",
        condition="stolen by bullet hits on heroes, kept until each stack expires")
    mark("Scourge", "periodic_damage", "MaxHealthPercentAsDPS", time, unit="% max HP/s",
         condition="while in the friendly target's {AuraRadius} aura")
    mark("Torment Pulse", "spirit_damage", "DamagePulseAmount", unit="damage",
         condition="periodic hit on the closest two enemies within {DamagePulseRadius}")
    mark("Tankbuster", "spirit_damage", "Damage", unit="damage", ignores_resist=True,
         condition="when charged, abilities over {MinimumDamage} damage. Adds {CurrentHealthDamage}% current HP and ignores spirit resist")
    mark("Alchemical Fire", "periodic_damage", "DPS", time, unit="spirit damage/s",
         condition="increases while in the area")
    mark("Alchemical Fire", "bullet_resist_shred", "BulletArmorReduction", condition="while in the burning area",
         duration_note="while in the burning area",
         removal_note="a ground zone: reapplied while inside, so lasting relief from a purge is not established")
    mark("Crushing Fists", "bullet_resist_shred", "BulletResistReduction", debuff, info=3,
         condition="per melee stack up to {MaxStacks}, heavy melee applies two")
    mark("Hollow Point", "bullet_resist_shred", "BulletArmorReduction", debuff,
         condition="bullet hit while above {LifeThreshold}% HP")
    mark("Bullet Resist Shredder", "bullet_resist_shred", "BulletArmorReduction", time,
         condition="spirit damage")
    for name in ("Weakening Headshot", "Crippling Headshot", "Stalker"):
        mark(name, "bullet_resist_shred", "BulletResistReduction", debuff,
             condition=wound if name == "Stalker" else "headshot")
    for name in ("Disarming Hex", "Rusted Barrel"):
        mark(name, "bullet_resist_shred", "BulletArmorReduction", time)
    mark("Crippling Headshot", "spirit_resist_shred", "MagicResistReduction", debuff, condition="headshot")
    mark("Mystic Vulnerability", "spirit_resist_shred", "TechArmorDamageReduction", time,
         condition="spirit damage")
    mark("Focus Lens", "spirit_resist_shred", "MagicResistReduction", "ResistReductionDuration", tag="file")
    mark("Focus Lens", "spirit_power_reduction", "TechPowerReduction", tag="file", unit="power",
         duration_note="not stated: silence (AbilityDuration) or resist (ResistReductionDuration) timer")
    mark("Spirit Sap", "spirit_resist_shred", "MagicResistReduction", time)
    mark("Spirit Sap", "spirit_power_reduction", "TechPowerReduction", time, unit="power")
    mark("Spirit Strike", "spirit_resist_shred", "TechArmorDamageReduction", time, info=1,
         condition="melee hero hit, light melee doubles cooldown")
    steal = "melee hero hit, {LightMeleeReduction}% less on light hits"
    mark("Spirit Snatch", "spirit_resist_shred", "TechArmorDamageReduction", time, condition=steal)
    mark("Spirit Snatch", "spirit_power_reduction", "TechPowerReduction", time, unit="power", condition=steal)
    own("Spirit Snatch", "spirit_resist", "TechArmorGain", time, condition=steal)
    own("Spirit Snatch", "spirit_power", "TechPowerGain", time, unit="power", condition=steal)
    for name, info, dur in (("Spirit Shredder", 1, debuff), ("Spirit Rend", 2, debuff)):
        mark(name, "spirit_resist_shred", "TechArmorDamageReduction", dur, info=info, condition="bullet hit")
        for target in ("self", "ally"):
            mark(name, "spirit_lifesteal", "AbilityLifestealPercentHero", dur, info=info,
                 target=target, condition="against the enemy the holder shot")
    mark("Spirit Rend", "spirit_resist_shred", "MagicResistReduction", debuff, info=3,
         condition="per additional headshot stack, up to {MaxStacks}")
    mark("Escalating Exposure", "damage_amp", "MagicIncreasePerStack", time,
         condition="only your spirit damage, per spirit hit stack up to {MaxStacks}")
    mark("Escalating Exposure", "spirit_resist_shred", "TechArmorDamageReduction", info=1,
         tag="file", condition="spirit damage",
         extra_src="localizations/english.json#EscalatingExposureTechArmorDamageReduction_label",
         duration_note="not stated in files")
    for name, info in (("Tesla Bullets", 1), ("Capacitor", 2)):
        mark(name, "chain_lightning", "DamagePerChain", info=info, unit="damage",
             condition="{ProcChance}% chance on bullet hit, jumps to nearby enemies")

    # Healing, barriers, and bonuses granted to others. Delayed and conditional
    # triggers matter here, particularly for buying into healing reduction.
    own("Healbane", "healing", "HealOnKill", unit="HP", condition="enemy hero dies under its healing reduction")
    own("Headhunter", "healing", "HealPercentPerHeadshot", condition="headshot against a hero")
    own("Restorative Shot", "healing", "HealFromHero", unit="HP", condition="next bullet hits a hero")
    own("Restorative Locket", "healing", "HealPerStack", unit="HP",
        condition="per stack from enemy ability casts within {Radius}, up to {MaxStacks}")
    own("Rebuttal", "healing", "ParrySuccessHealPercentage", unit="% of damage parried",
        condition="successful parry against hero")
    own("Melee Lifesteal", "healing", "LifestrikeHeal", unit="HP", condition="next melee hit on hero")
    own("Lifestrike", "healing", "LifestealHeal", unit="HP",
        condition="melee hit on hero, plus {LifestealHealPercent[Value]}% of melee damage")
    own("Veil Walker", "healing", "HealOnVeil", unit="HP", condition="crossing a cosmic veil")
    own("Veil Walker", "invisibility", duration="InvisDuration", condition="crossing a cosmic veil")
    own("Shadow Weave", "invisibility", duration=time,
        condition="damage briefly reveals, attack or ability ends stealth",
        extra_src="localizations/english.json#upgrade_cloaking_device_active_ambush_desc")
    own("Shadow Weave", "weapon_damage", "AmbushBonusWeaponDamage", "AmbushDuration", info=3,
        condition="ambush after breaking stealth with attack or ability")
    for name in ("Mystic Regeneration", "Radiant Regeneration"):
        own(name, "healing", "Regeneration", "RegenerationDuration", unit="HP/s",
            condition="spirit damage to a hero, stacks on distinct heroes")
    own("Radiant Regeneration", "healing", "HealingPerCast", info=3, unit="HP",
        condition="ability cast in combat")
    for name, info in (("Healing Booster", 2), ("Healing Tempo", 1)):
        own(name, "healing_amp", "HealAmpCastPercent", info=info, tag="file", condition="outgoing heals")
    friendly("Healing Rite", "healing", "TotalHealthRegen", "RegenDuration", info=1, unit="HP",
             condition="total over duration, broken by enemy player or objective damage")
    friendly("Rescue Beam", "healing", "HealPercentAmount", "AbilityChannelTime", unit="% max HP",
             condition="target and caster over channel")
    for name, field in (("Divine Barrier", "CombatBarrier"), ("Guardian Ward", "GuardianWardCombatBarrier")):
        friendly(name, "barrier", field, buff, unit="HP", condition="half cooldown on another hero")
        friendly(name, "move_speed", "BonusMoveSpeed", buff, unit="m/s")
    for name, info, field, dur, trigger in (
        ("Diviner's Kevlar", 2, "CombatBarrier", buff, "on ultimate cast"),
        ("Grit", 2, "CombatBarrier", "BarrierDuration", None),
        ("Majestic Leap", 1, "CombatBarrier", "BarrierDuration", "locked for {InterruptCooldown}s after hero attack"),
        ("Weapon Shielding", 2, "CombatBarrier", "BarrierDuration", "{DamageThreshold} weapon damage from enemy heroes in {DamageWindow}s"),
        ("Spirit Shielding", 2, "CombatBarrier", "BarrierDuration", "{DamageThreshold} spirit damage from enemy heroes in {DamageWindow}s"),
    ):
        own(name, "barrier", field, dur, info=info, unit="HP", condition=trigger)
    # The card lists a resist in the same triggered section as the barrier
    # (ConditionallyApplied). The tooltip names only the barrier, hence tag file.
    for name, effect, field, kind in (("Weapon Shielding", "bullet_resist", "BulletResist", "weapon"),
                                      ("Spirit Shielding", "spirit_resist", "TechResist", "spirit")):
        own(name, effect, field, info=2, tag="file",
            condition=f"granted with the barrier on {{DamageThreshold}} {kind} damage from enemy heroes in {{DamageWindow}}s")
    mark("Heroic Aura", "bullet_resist", "BulletResist", target="ally", condition="friendly units within {Radius}")
    on_heal = "when healed by holder, excludes innate regen and passive bullet/spirit lifesteal"
    for target in ("self", "ally"):
        mark("Healing Tempo", "fire_rate", "BonusFireRate", buff, condition=on_heal, target=target)
        mark("Healing Tempo", "move_speed", "BonusMoveSpeed", buff, condition=on_heal, target=target, unit="m/s")
        mark("Healing Nova", "healing", "TotalHealthRegen", "RegenDuration", unit="HP",
             target=target, condition="total over duration, self and allies within {AuraRadius}")
        mark("Heroic Aura", "fire_rate", "BonusFireRate", time, info=3, target=target,
             condition="self and allies within {ActiveRadius}")
        mark("Heroic Aura", "move_speed", "ActiveBonusMoveSpeed", time, info=3, unit="m/s",
             target=target, condition="self and allies within {ActiveRadius}")

    # Selected conditional defenses and sustain. Unlike innate stats, each
    # of these requires an activation, hit or state.
    friendly("Scourge", "spirit_resist", "TechResist", time)
    own("Warp Stone", "bullet_resist", "BulletResist", "CasterBuffDuration", info=1, condition="after teleport")
    own("Ethereal Shift", "spirit_resist", "TechResist", buff, condition="after void state")
    own("Ethereal Shift", "spirit_power", "BonusSpirit", buff, unit="power", condition="after void state")
    own("Ethereal Shift", "move_speed", "BonusMoveSpeed", buff, unit="m/s", condition="after void state")
    # Self buffs whose numbers sit in a passive or active card section (found by a field scan).
    own("Enchanter's Emblem", "spirit_power", "TechPower", unit="power", condition="above {LifeThreshold}% health")
    own("Enchanter's Emblem", "cooldown_reduction", "CooldownReduction", condition="above {LifeThreshold}% health")
    own("Spiritual Overflow", "spirit_power", "BonusSpirit", time, unit="power",
        condition="after charging by shooting heroes")
    own("Infuser", "spirit_power", "BonusSpirit", time, unit="power")
    own("Diviner's Kevlar", "spirit_power", "TechPower", buff, unit="power", condition="on ultimate cast")
    own("Shadow Weave", "spirit_power", "AmbushBonusTechPower", "AmbushDuration", info=3, unit="power",
        condition="ambush after breaking stealth with attack or ability")
    own("Opening Rounds", "weapon_damage", "BaseAttackDamagePercentBonus",
        condition="against enemies above {EnemyLifeThreshold}% health")
    own("Rebuttal", "outgoing_damage_amp", "BonusDamagePercent", buff, condition="successful parry against hero")
    own("Arcane Surge", "ability_duration", "BonusAbilityDurationPercent", condition="next ability within {AbilityDuration}s of dash-jump")
    own("Fury Trance", "spirit_resist", "TechResist", time)
    own("Colossus", "bullet_resist", "BuffBulletResist", time)
    own("Colossus", "spirit_resist", "BuffTechResist", time)
    own("Colossus", "melee_damage_bonus", "BonusMeleeDamagePercent", time)
    own("Bullet Resilience", "bullet_resist", "BulletResistBelowThreshold", condition="additional below {HealthThreshold}% HP")
    own("Spirit Resilience", "spirit_resist", "TechResistBelowThreshold", condition="additional below {HealthThreshold}% HP")
    own("Escalating Resilience", "bullet_resist", "BulletResistPerStack", "BulletResistDuration",
        condition="per hero hit, one stack per shot up to {MaxArmorStacks}% resist",
        extra_src="localizations/english.json#MaxArmorStacks_label")
    own("Active Reload", "bullet_lifesteal", "BulletLifestealPercent", time, condition="successful timed reload")
    own("Vampiric Burst", "bullet_lifesteal", "ActiveBonusLifesteal", time,
        extra_src="localizations/english.json#ActiveBonusLifesteal_label")
    own("Infuser", "spirit_lifesteal", "AbilityLifestealPercentHero", time)
    own("Spiritual Overflow", "spirit_lifesteal", "BonusSpiritLifesteal", time,
        condition="after charging by shooting heroes")
    own("Mystic Reverb", "lifesteal", "ImbueAbilityLifesteal", condition="imbued ability only")
    own("Refresher", "cooldown_reset", info=1, ability_scope="all",
        condition="all abilities, restores all charges")
    own("Recharging Rush", "charge_restore",
        condition="one charge per charged ability on {DamageThreshold} weapon damage in {DamageWindow}s")
    own("Echo Shard", "cooldown_reset", ability_scope="non_ultimate",
        condition="imbued non-ultimate only, adds its cooldown to Echo Shard's cooldown")
    for name, slug, key in (
        ("Duration Extender", "ability_duration", "BonusAbilityDurationPercent"),
        ("Compress Cooldown", "cooldown_reduction", "CooldownReduction"),
        ("Mystic Expansion", "ability_range", "TechRangeMultiplier"),
        ("Mystic Expansion", "ability_radius", "TechRadiusMultiplier"),
        ("Ballistic Enchantment", "ability_range", "TechRangeMultiplier"),
    ):
        own(name, slug, key, info=1, ability_scope="imbued", condition="imbued ability only")
    # Timer modifiers on the holder (non-imbued). "abilities and items" is the tooltip's own scope;
    # each item has one field for both, so the item-side row repeats the field.
    for name, slug, key in (
        ("Superior Duration", "ability_duration", "BonusAbilityDurationPercent"),
        ("Superior Duration", "item_duration", "BonusAbilityDurationPercent"),
        ("Superior Cooldown", "cooldown_reduction", "CooldownReduction"),
        ("Transcendent Cooldown", "cooldown_reduction", "CooldownReduction"),
        ("Transcendent Cooldown", "item_cooldown_reduction", "ItemCooldownReduction"),
        ("Greater Expansion", "ability_range", "TechRangeMultiplier"),
        ("Greater Expansion", "ability_radius", "TechRadiusMultiplier"),
        ("Greater Expansion", "item_range", "TechRangeMultiplier"),
    ):
        own(name, slug, key, info=2, ability_scope="all")
    # Innate card stats (no tooltip sentence): tag file.
    for name, slug, key, condition in (
        ("Diviner's Kevlar", "ability_duration", "BonusAbilityDurationPercent", None),
        ("Diviner's Kevlar", "cooldown_reduction", "UltimateCooldownReduction", "ultimate only"),
        ("Magic Carpet", "ability_duration", "BonusAbilityDurationPercent", None),
        ("Spiritual Overflow", "ability_duration", "BonusAbilityDurationPercent", None),
        ("Spellslinger", "cooldown_reduction", "CooldownReduction", None),
        ("Rapid Recharge", "cooldown_reduction", "CooldownReductionOnChargedAbilities", "abilities with charges"),
        ("Rapid Recharge", "charge_cooldown_reduction", "CooldownBetweenChargeReduction", "time between charges"),
        ("Knockdown", "ability_range", "TechRangeMultiplier", None),
        ("Vortex Web", "ability_range", "TechRangeMultiplier", None),
        ("Divine Barrier", "ability_range", "TechRangeMultiplier", None),
        ("Guardian Ward", "ability_range", "TechRangeMultiplier", None),
        ("Healing Nova", "ability_range", "TechRangeMultiplier", None),
        ("Rescue Beam", "ability_range", "TechRangeMultiplier", None),
        ("Spirit Burn", "ability_range", "TechRangeMultiplier", None),
    ):
        own(name, slug, key, info=1, tag="file", condition=condition)
    for name, count in (("Extra Charge", "one"), ("Rapid Recharge", "two")):
        own(name, "ability_charges", "BonusAbilityCharges", info=1, unit="charges", ability_scope="all",
            tag="text" if name == "Extra Charge" else "file",
            condition="max charges; abilities the files mark as charge-scaled (max_charges)")
    own("Arcane Surge", "ability_range", "TechRangeMultiplierBuff", info=2,
        condition="next ability within {AbilityDuration}s of dash-jump")
    own("Cultist Sacrifice", "ability_range", "TechRangeMultiplier", "AbilityDuration", info=2,
        condition="after consuming an enemy NPC")
    own("Trophy Collector", "ability_range", "StackingTechRangeMultiplier", info=2, unit="per stack",
        condition="per kill or assist, up to {MaxStacks} stacks, kept through death",
        removal_note="permanent stacks: whether a buff strip removes them is not established",
        magnitude_note="the files give no unit for this number")
    own("Indomitable", "cooldown_reduction", "CooldownReductionOnProc", info=2,
        condition="all ability cooldowns, once, when it cleanses")
    own("Witchmail", "cooldown_reduction", "CooldownReductionPerHit", info=2, unit="s",
        condition="one random ability, per {DamageThreshold}+ spirit damage hit from an enemy")
    for name in ("Divine Barrier", "Guardian Ward"):
        own(name, "cooldown_reduction", "CooldownReductionPctOnOthers", info=2,
            condition="this item, when cast on another hero")

    # Bullet, ability and item triggers. Resist bypass is not a debuff on the target.
    mark("Armor Piercer", "bullet_damage", ignores_resist=True, magnitude_note="a chance per bullet, not a size",
         condition="{ProcChance}% chance for a bullet to be unavoidable, pierce and ignore bullet resistance")
    mark("Ricochet", "bullet_damage", "RicochetDamagePercent", unit="% original damage",
         condition="up to {RicochetTargets} nearby targets within {RicochetRadius}, applies bullet procs")
    mark("Mystic Shot", "spirit_damage", "ProcBonusMagicDamage", unit="damage", condition="bonus on next bullet")
    mark("Mystic Burst", "spirit_damage", "Damage", info=1, unit="damage",
         condition="when charged, abilities dealing over {MinimumDamage} damage")
    mark("Mercurial Magnum", "spirit_damage", "BulletsBonusMagicDamage", unit="% of base bullet damage",
         condition="added to each bullet as spirit damage after imbued ability use, until next reload")
    for name, info in (("Quicksilver Reload", 1), ("Mercurial Magnum", 2)):
        mark(name, "spirit_damage", "Damage", info=info, unit="damage", condition="charged imbued ability")
        own(name, "fire_rate", "BonusFireRate", info=info, condition="charged imbued ability use")
    own("Golden Goose Egg", "damage_reduction", "OutgoingDamagePenaltyPercent", info=1,
        tag="file", condition="holder's outgoing damage while carrying egg")
    own("Lucky Shot", "weapon_damage", "CritDamagePercent",
        condition="{ProcChance}% chance on bullet hit, bonus cannot crit")
    own("Intensifying Magazine", "weapon_damage", "BaseAttackDamagePercentAtMaxDuration",
        condition="maximum after firing continuously for {ShootDurationForMax}s")
    own("Split Shot", "weapon_damage", "WeaponDamagePerStack", "WeaponDamageBonusDuration", info=1,
        condition="per multishot hitting multiple heroes, up to {MaxStacks} stacks")
    own("Ballistic Enchantment", "weapon_damage", "WeaponPowerPerStack", time, info=1,
        condition="per unique hero damaged with imbued ability")
    own("Berserker", "weapon_damage", "WeaponPowerPerStack", "DamageDuration",
        condition="per {DamageToStack} damage taken, up to {MaxStacks} stacks")
    for name in ("Battle Vest", "Hollow Point"):
        own(name, "weapon_damage", "BaseAttackDamagePercent", condition="above {LifeThreshold}% health")
    own("Battle Vest", "fire_rate", "BonusFireRate", condition="above {LifeThreshold}% health")
    own("Spellslinger", "fire_rate", "BonusFireRate", buff,
        condition="per ability or item cast in combat, up to {MaxStacks} stacks, refreshes duration")
    own("Glass Cannon", "fire_rate", "FireRatePerKill",
        condition="permanent, per hero kill up to {MaxStacks} stacks, lose one on death",
        removal_note="permanent stacks: whether a buff strip removes them is not established")
    own("Kinetic Dash", "fire_rate", "BonusFireRate", time, condition="after dash-jump until next reload")
    own("Arcane Surge", "spirit_power", "SpiritPower", unit="power",
        condition="next ability within {AbilityDuration}s of dash-jump")
    own("Surge of Power", "spirit_power", "ImbuedTechPower", info=1, unit="power", ability_scope="imbued",
        condition="imbued ability only")
    own("Surge of Power", "move_speed", "BonusMoveSpeed", "MovementSpeedBonusDuration", info=1,
        unit="m/s", condition="when imbued ability is used")
    for name, field, dur, trigger in (
        ("Fury Trance", "ActiveBonusFireRate", time, None),
        ("Vampiric Burst", "ActiveBonusFireRate", time, None),
        ("Active Reload", "BonusFireRate", time, "successful timed reload"),
        ("Burst Fire", "ActivatedFireRate", time, "bullet hits a hero"),
        ("Spiritual Overflow", "BonusFireRate", time, "after charging by shooting heroes"),
        ("Blood Tribute", "BonusFireRate", None, "while toggled, costs {HealthDrainedPerSecond} HP/s"),
        ("Frenzy", "FervorFireRate", time, "below {LowHealthThreshold}% health"),
    ):
        own(name, "fire_rate", field, dur, condition=trigger)
    own("Fortitude", "healing", "HealLifePercentOutOfCombat", unit="% max HP regen",
        condition="after {RestoreDelay}s without taking damage")
    own("Fortitude", "move_speed", "BonusMoveSpeed", info=3, unit="m/s",
        condition="above {HealthThreshold}% health")
