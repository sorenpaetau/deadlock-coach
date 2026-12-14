"""Reviewed ability interactions. The table selects fields, the dump supplies numbers.

An upgrade is recorded at the tier that *introduces* the effect. Later deltas to
an existing magnitude belong on the ability card. Don't turn an unused modifier
or a mention of a teammate's debuff into a new enemy application.
"""


if __package__:
    from . import upgrade_ops
else:
    import upgrade_ops

TIMER_SCALES = ("duration", "cooldown", "charge_cooldown", "max_charges", "range", "radius")


def extract(add, rule, data, cards):
    by_name = {c["Name"]: c for kit in cards.values() for c in kit.values()
               if isinstance(c, dict) and "Name" in c and "Key" in c}

    def effect(name, slug, amount=None, duration=None, when=None, *, target="enemy",
               tier=0, unit="%", src=None, tag=None, p="applies", later_tiers=True, **q):
        """`later_tiers=False`: a later upgrade that changes the field does not apply to this row's target
        (Ice Path T1's extra move speed is Kelvin's only, so the ally row stays at the shared value)."""
        card = by_name[name.split("/")[-1]]
        base = data[card["Key"]]
        upgrade = card["Upgrades"][tier - 1] if tier else {}
        if src is None:
            if not tier:
                src = "@text_desc"
            elif upgrade.get("DescKey"):
                src = "localizations/english.json#" + upgrade["DescKey"]
            else:
                src = f"@card.Upgrades.{tier - 1}"
                tag = tag or "file"
        refs = [src]
        ups = card.get("Upgrades") or []

        def number(val):
            val = val["Value"] if isinstance(val, dict) else val
            # Victor's Pain Battery upgrade includes the unit in its value.
            return float(val.removesuffix("s")) if isinstance(val, str) else (val or 0)

        def value_at(key, t):
            """Base value after the upgrades up to tier t, each with its own operation (upgrade_ops): most
            add ("+1.1s Stun Duration" on Static Charge T3 is StunDuration 1.1 over a 0.9 base); some multiply
            (Baba's Brew T3 x1.3333 on its burn, silence, barrier and shred) [file]."""
            value = number(base.get(key))
            for i in range(t):
                if key in ups[i]:
                    entry = ups[i][key]
                    if isinstance(entry, str):
                        entry = number(entry)
                    value, _ = upgrade_ops.apply(value, {}, entry)
            return round(value, 4)

        def stat(key):
            if key not in base and not any(key in ups[i] for i in range(tier)):
                raise KeyError(f"{name}: no field {key} at tier {tier}")
            if key in base:
                refs.append("@data." + key)
            for i in range(tier):
                if key in ups[i]:
                    refs.append(f"@card.Upgrades.{i}.{key}")
            return value_at(key, tier)

        def scale_types(key):
            """Modifier markers on the field; a marker with Scale.Value 0 is switched off [file]."""
            return {s.get("Type") for s in upgrade_ops.scales(base.get(key)) if s.get("Value")}

        def coefficients(key, t):
            """Non-modifier scalings of a field (Spirit Power and the like) at tier t, each upgrade with its
            own operation (upgrade_ops): an additive Scale is a delta on the base coefficient (Siphon Life T3
            "improved Spirit scaling" is 0.12 over a 0.6 base [inferred]); a Multiply scale multiplies it
            (Baba's Brew T3 x1.3333) [file]. A coefficient taken to 0 (x0) drops out."""
            _, out = upgrade_ops.value_at(base.get(key), ups, key, t, keep=lambda k: k not in TIMER_SCALES)
            return {k: round(v, 6) for k, v in out.items() if v}

        scaling = []
        for of, key in (("magnitude", amount), ("duration", duration)):
            if key:
                scaling += [{"of": of, "stat": k, "coefficient": v} for k, v in coefficients(key, tier).items()]
        if scaling:
            q["scaling"] = scaling
        if amount:
            q.update(magnitude=abs(stat(amount)), unit=unit, field=amount)
        if duration:
            q["duration_s"] = stat(duration)
            q["duration_field"] = duration
            # Whether the game marks this duration as one that duration items extend. Only stated
            # when ability-data has the field at base; a field that only an upgrade adds has no marker.
            if duration in base:
                q["duration_scales"] = "duration" in scale_types(duration)
        # Later tiers that change this effect's number (cumulative values, as the card shows them).
        later = []
        for t in range(tier + 1, len(ups) + 1 if later_tiers else tier + 1):
            row = {}
            if amount and amount in ups[t - 1]:
                row["magnitude"] = abs(value_at(amount, t))
                if coefficients(amount, t) != coefficients(amount, t - 1):
                    row["scaling"] = [{"of": "magnitude", "stat": k, "coefficient": v}
                                      for k, v in coefficients(amount, t).items()]
            if duration and duration in ups[t - 1]:
                row["duration_s"] = value_at(duration, t)
                if row["duration_s"] == -1:
                    # The game's -1 means no time limit (Kudzu Connection T3 "Ability is always active").
                    del row["duration_s"]
                    row["duration_note"] = "no time limit (game value -1)"
            if row:
                later.append({"tier": t, **row})
                refs.append(f"@card.Upgrades.{t - 1}")
        if later:
            q["tiers"] = later
        if when:
            q["condition"] = when
        src = " + ".join(dict.fromkeys(refs))
        if slug == "debuff_resist":
            rule(name, card["Key"] + "_debuff_resist", "debuff", p="reduces", scope="debuff duration",
                 target=target, at_tier=tier, tag=tag or "text", src=src, **q)
        else:
            add(name, slug, p=p, target=target, at_tier=tier, tag=tag or "text", src=src, **q)

    def buff(*args, **kwargs):
        effect(*args, target="self", **kwargs)

    def ally(*args, **kwargs):
        effect(*args, target="ally", **kwargs)

    # Damage units: "spirit DPS" where the card field's display type is tech_damage [file: ability-cards.json
    # Info Props Type], so spirit resist can be matched to the damage.
    # Abrams
    effect("Siphon Life", "periodic_damage", "DPS", "AbilityDuration", "nearby enemies", unit="spirit DPS")
    buff("Siphon Life", "healing", "HealingFactor", "AbilityDuration", "of damage to heroes")
    effect("Shoulder Charge", "pull", when="during charge", duration_note="while carried by the charge")
    effect("Shoulder Charge", "stun", duration="StunDuration", when="drive hero into wall")
    effect("Shoulder Charge", "slow", "SlowPercent", "SlowDuration", tier=1)
    buff("Shoulder Charge", "weapon_damage", "WeaponDamageBonus", "WeaponPowerIncreaseDuration", "on hero collide",
         tier=3, unit="weapon damage")
    buff("Infernal Resilience", "max_health", "BonusMaxHealth", tier=1, unit="HP")
    buff("Infernal Resilience", "healing", "RegenIncomingDamagePercent", "RegenIncomingDamageDuration",
         "regenerate a portion of incoming damage")
    buff("Infernal Resilience", "melee_lifesteal", "MeleeLifesteal", tier=2)
    buff("Infernal Resilience", "debuff_resist", "StatusResistancePercent", tier=3)
    effect("Seismic Impact", "stun", duration="StunDuration", when="landing")
    buff("Seismic Impact", "unstoppable", duration="ImmunityDuration", when="on cast", tier=3)

    # Apollo
    effect("Disengaging Sigil", "slow", "SlowPercent", "SlowDuration")
    buff("Disengaging Sigil", "fire_rate", "BonusFireRate", "BuffDuration", tier=1)
    buff("Riposte", "melee_damage", duration="ParryWindow", when="while deflecting", p="blocks")
    buff("Riposte", "spirit_damage", duration="ParryWindow", when="ability damage while deflecting; bullets are reflected",
         p="blocks")
    buff("Riposte", "invulnerability", when="after successful deflection")
    effect("Riposte", "knockback", when="counterattack hits")
    effect("Riposte", "slow", "SlowPercent", "SlowDuration", "counterattack hits")
    effect("Riposte", "stamina_lock", when="counterattack hits", duration_note="not stated in files")
    buff("Riposte", "lifesteal", "TargetLifesteal", "TargetLifestealDuration", "against Riposte target", tier=3)
    buff("Flawless Advance", "healing", "HealFixedHealth", when="perfect hit on hero", tier=1, unit="HP")
    buff("Flawless Advance", "bullet_resist", "BulletResist", when="during lunge", tier=2)
    effect("Itani Lo Sahn", "time_stop", duration="DebuffDuration", when="cannot act during slow motion",
           src="@text_desc + @data.TargetModifier", uncleanseable=True)
    for slug in ["disarm", "silence", "movement_silence", "curse"]:
        effect("Itani Lo Sahn", slug, duration="DebuffDuration", when="during slow motion",
               src="@data.TargetModifier", tag="file", uncleanseable=True)
    effect("Itani Lo Sahn", "healing", duration="DebuffDuration", when="during slow motion", p="blocks")
    buff("Itani Lo Sahn", "invulnerability", when="during slow motion")
    effect("Itani Lo Sahn", "damage_resist", "IncomingDamageReductionPercent", "DebuffDuration",
           "struck enemies take less damage while in slow motion", uncleanseable=True)

    # Baba
    effect("Threadsap", "spirit_power_reduction", "TechPowerGain", "DebuffDuration", "steal Spirit", unit="Spirit")
    effect("Threadsap", "pull", "PullDistance", "PullDuration", "on hit", tier=3, unit="m")
    buff("Granny Long Legs", "debuff_resist", "StatusResistancePercent", "AbilityDuration")
    buff("Granny Long Legs", "move_speed", "BonusMoveSpeed", "AbilityDuration", unit="m/s")
    buff("Granny Long Legs", "melee_lifesteal", "MeleeLifesteal", tier=3)
    buff("Granny Long Legs", "melee_resist", "MeleeResist", "AbilityDuration")
    effect("Granny Long Legs", "knockback", duration="KickKnockbackDuration", when="light melee")
    effect("Granny Long Legs", "knockup", duration="GroundPoundKnockUpDuration", when="heavy melee")
    effect("Granny Long Legs", "slow", "HeavyMeleeSlowPercent", "HeavyMeleeSlowDuration", "heavy melee")
    ally("Baba's Brew", "barrier", "CombatBarrier", "BarrierDuration", "barrier brew", unit="HP", tag="inferred")
    effect("Baba's Brew", "silence", duration="SilenceDuration", when="silence brew")
    effect("Baba's Brew", "damage_over_time", "DamagePerSecond", "BurnDuration", "burn brew", unit="spirit DPS")
    effect("Baba's Brew", "spirit_resist_shred", "SpiritResistReduction", "BurnDuration", "burn brew")
    effect("Feed The Birds", "slow", "MaxSlow", when="maximum while stacking bread",
           duration_note="builds during the channel")
    effect("Feed The Birds", "hex", duration="HexDuration", when="maximum at end of channel, scales with bread count")

    # Bebop
    effect("Exploding Uppercut", "knockback", duration="TossDuration")
    ally("Exploding Uppercut", "knockback", duration="TossDurationFriendly")
    effect("Exploding Uppercut", "fire_rate_slow", "BonusFireRate", "ExplodeDebuffDuration", "other enemies near landing")
    buff("Exploding Uppercut", "healing", "MissingHPHeal", when="of missing health on hero hit", tier=3)
    buff("Exploding Uppercut", "cooldown_reset", when="on hero hit", tier=3, related_ability="Grapple Arm")
    effect("Sticky Bomb", "attached_bomb", duration="FuseTime", when="explodes at the end for spirit damage around it",
           magnitude_note="a timer, no size", src="@text_desc + @data.FuseTime")
    buff("Sticky Bomb", "debuff_resist", "StatusResistancePercent", "MovementSpeedBonusDuration", "on cast", tier=3)
    buff("Sticky Bomb", "move_speed", "MovementSpeedBonus", "MovementSpeedBonusDuration", "on cast", tier=3, unit="m/s")
    effect("Grapple Arm", "pull", when="first character hit")
    ally("Grapple Arm", "pull", when="first character hit")
    effect("Grapple Arm", "movement_silence", duration="RestrictionDuration",
           src="@data.TargetModifier.RestrictionModifier", tag="file")
    effect("Grapple Arm", "slow", "SlowPercent", "RestrictionDuration",
           src="@data.TargetModifier.RestrictionModifier", tag="file")
    buff("Grapple Arm", "outgoing_damage_amp", "BulletAmp", "BulletAmpDuration", "weapon damage against victim", tier=1)
    effect("Hyper Beam", "slow", "SlowPercent", "SlowTargetDuration", "beam contact")
    buff("Hyper Beam", "healing", "BeamLifesteal", when="of beam damage to heroes", tier=3)

    # Billy
    effect("Bashdown", "pull", duration="PullDownDuration", when="slam pulls down")
    effect("Bashdown", "knockup", duration="TossDuration", when="shockwave")
    effect("Rising Ram", "knockup", when="charge impacts")
    buff("Rising Ram", "weapon_damage", "WeaponDamageBurst", "WeaponDamageBurstDuration", "on impact", tier=1)
    buff("Rising Ram", "max_health", "MaxHealthBuffPct", "MaxHealthBuffDuration", tier=3)
    effect("Blasted", "damage_amp", "BulletDamageAmp", "BulletDamageAmpDuration", "Wrecked on melee hit, bullets only")
    buff("Blasted", "charge_restore", "GainSlamOnUse", when="on use", tier=2, unit="charge", related_ability="Bashdown")
    effect("Chain Gang", "movement_silence", when="tether intact", duration_note="while chained, until the yank")
    effect("Chain Gang", "slow", "MoveSpeedSlowMaxPct", when="maximum when straining chain",
           duration_note="while chained, until the yank")
    effect("Chain Gang", "pull", duration="PullDuration", when="delayed, broken by losing line of sight")
    buff("Chain Gang", "unstoppable", duration="UnstoppablePerHero", when="per hero pulled", tier=3)
    buff("Chain Gang", "bullet_resist", "BulletResist", when="during Chain Gang", tier=1)
    buff("Chain Gang", "spirit_resist", "TechResist", when="during Chain Gang", tier=1)

    # Calico
    effect("Gloom Bombs", "melee_resist_shred", "MeleeResistReduction", "MeleeResistReductionDuration", "per bomb touch", tier=2)
    buff("Leaping Slash", "healing", "HealAmount", when="hit at least one hero", unit="HP")
    buff("Ava", "move_speed", "MaxBonusMoveSpeedPercent", "BuffDuration", "maximum, reset by enemy hero damage")
    buff("Ava", "healing", "HealthRegen", when="while possessing Ava", tier=2, unit="HP/s")
    buff("Ava", "outgoing_damage_amp", "OutgoingDamagePercent", "DamageAmpDuration", "maximum, duration is linger time", tier=3)
    buff("Return to Shadows", "untargetable", when="in shadows")
    buff("Return to Shadows", "move_speed", "BonusMoveSpeedPercent", when="in shadows")
    buff("Return to Shadows", "healing", "HealAmount", when="on completion", tier=3, unit="HP")

    # Celeste
    buff("Light Eater", "spirit_lifesteal", "AbilityLifestealPercentHero", "AbilityDuration", "attacking blasted heroes")
    effect("Light Eater", "spirit_damage", "Damage", "AbilityDuration", "each Celeste attack on a blasted enemy",
           unit="damage", src="@text_desc + @card.Info2")
    buff("Dazzling Trick", "barrier", "CombatBarrier", "BuffDuration", unit="HP")
    effect("Dazzling Trick", "silence", duration="DebuffDuration", when="barrier destroyed, nearby enemies")
    buff("Dazzling Trick", "extra_bounce", when="allows a bounce", tier=3, related_ability="Shining Wonder")
    buff("Dazzling Trick", "move_speed", "BonusMoveSpeed", tier=1, unit="m/s")
    buff("Radiant Daggers", "spirit_damage_amp", "MagicIncreasePerStack", "BuffDuration", "Spirit damage per enemy hero hit",
         max_stacks=data[by_name["Radiant Daggers"]["Key"]]["BuffMaxStacks"], src="@text_desc + @data.BuffMaxStacks")
    buff("Radiant Daggers", "fire_rate", "FireRatePerStack", "BuffDuration", "per stack on hero hit", tier=3)
    effect("Shining Wonder", "slow", "SlowPercent", "SlowDuration", "orb impact")
    effect("Shining Wonder", "dash_reduction", "GroundDashReductionPercent", "SlowDuration", "orb impact")

    # Deadman Danny
    effect("Strix Salvo", "slow", "CoatedSlowPercent", "CoatedSlowDuration", "fades after charged shot consumes mark")
    effect("Chimera Mk1", "knockup", duration="TossDuration", when="dive impact")
    buff("Chimera Mk1", "stun", duration="OverheatStunDurationSelf", when="dive misses all heroes")
    buff("Chimera Mk1", "healing", "HealOnHit", when="on hero hit", tier=2, unit="HP")
    effect("Jettison Fuel", "bullet_resist_shred", "BulletResistReduction", "DebuffDuration")
    effect("Jettison Fuel", "periodic_damage", "DPS", when="in fuel spray", unit="weapon DPS")
    buff("Jettison Fuel", "fire_rate", "BonusFireRate", "BuffDuration", "backblast hits", tier=2)
    effect("Close The Deal", "lift", when="grabbed enemy", duration_note="until the crash landing")
    effect("Close The Deal", "periodic_damage", "DamagePerMeter", when="both heroes take Spirit damage while falling",
           unit="damage per m fallen", duration_note="while falling")
    effect("Close The Deal", "stun", duration="StunDuration", src="@data.StunDuration", tag="file")


    # Drifter
    effect("Rend", "silence", duration="DebuffDuration", when="close range", tier=3)
    effect("Stalker's Mark", "bleed", "DotHealthPercent", "AbilityDuration", "first target", unit="% current HP/s")
    effect("Stalker's Mark", "bullet_resist_shred", "BulletResistReduction", "AbilityDuration", tier=1)
    effect("Stalker's Mark", "healing_reduction", "HealAmpReceivePenaltyPercent", "AbilityDuration", tier=3)
    buff("Bloodscent", "outgoing_damage_amp", "AmpDamagePercent", when="isolated target per passive card",
         src="@text_passive_desc")
    buff("Bloodscent", "healing", "HealOnKillPct", when="missing health on isolated hero death", tier=2)
    buff("Bloodscent", "move_speed", "BonusMoveSpeed", when="around an isolated enemy hero", tier=1, unit="m/s")
    buff("Bloodscent", "weapon_damage", "WeaponDmgPerIsolationKill", when="permanent, per isolated hero death nearby",
         unit="% weapon damage", src="@text_passive_desc + @card.Info2", removal_note="permanent stacks: whether a buff strip removes them is not established")
    effect("Eternal Night", "vision_reduction", "SmallVisionDistance", "AbilityDuration",
           "nearby enemy heroes; vision limited to this distance", unit="m")
    effect("Eternal Night", "reveal", duration="RevealDuration", when="to Drifter")

    # Dynamo
    effect("Kinetic Pulse", "knockup", duration="TossDuration")
    effect("Kinetic Pulse", "slow", "SlowPercent", "SlowDuration", "on hit", tier=2)
    effect("Kinetic Pulse", "bullet_resist_shred", "BulletResistReduction", "SlowDuration", "on hit", tier=2)
    buff("Quantum Entanglement", "untargetable", when="teleporting")
    ally("Quantum Entanglement", "teleport", when="alt cast brings nearby allies along",
         src="@text_desc", duration_note="instant")
    rule("Quantum Entanglement", "quantum_entanglement_reduces_debuffs", "debuff", p="reduces", target="self",
         magnitude=by_name["Quantum Entanglement"]["Upgrades"][2]["ReduceDebuffs"], unit="%", at_tier=3,
         scope="non-ultimate debuffs", exceptions=("from ultimates",),
         src="@text_t3_desc + @card.Upgrades.2.ReduceDebuffs")
    ally("Rejuvenating Aurora", "healing", "HealingPerSecond", "AbilityChannelTime", "nearby", unit="HP/s", also_self=True)
    ally("Rejuvenating Aurora", "move_speed", "MovementSpeedBonus", when="aura during channel", tier=1, unit="m/s")
    ally("Rejuvenating Aurora", "healing", "HealMaxHealthPercent", when="nearby, per second", tier=3,
         unit="% max HP/s", also_self=True)
    for slug in ["pull", "stun"]:
        effect("Singularity", slug, when="within channel radius", uncleanseable=True,
               src="@text_desc + @data.VacuumAuraModifier.ProvidedByAura",
               duration_note="while inside the radius during the channel")
    effect("Singularity", "periodic_damage", "DPS", "AbilityChannelTime", "within channel radius", unit="spirit DPS")

    # Graves
    buff("Jar of Dead", "healing", "HealPerPickup", when="per death pickup", unit="HP", tier=1)
    effect("Jar of Dead", "slow", "SlowPercent", "SlowDuration", "on hit", tier=2)
    effect("Grasping Hands", "root", duration="ImmobilizeDuration", when="passes through rift")
    effect("Essence Theft", "spirit_resist_shred", "MaxStolenSpiritResist", when="maximum stolen per target",
           duration_note="not stated on the card")
    effect("Essence Theft", "weapon_damage_reduction", "MaxStolenAttackDamage",
           when="maximum weapon damage stolen per target, over time", unit="% weapon damage",
           duration_note="not stated on the card")
    effect("Borrowed Decree", "slow", "SlowPercent", "SlowDuration", "innate ghoul explosion", src="@text_desc_1")

    # Grey Talon
    effect("Charged Shot", "spirit_damage", "Damage", when="piercing shot", unit="damage",
           src="@card.Info1 + @text_desc", tag="file")
    buff("Charged Shot", "early_detonation", when="hit the trap to detonate it with increased radius",
         related_ability="Spirit Snare", src="localizations/english.json#ability_immobilize_trap_desc")
    effect("Rain of Arrows", "slow", "SlowPercent", "SlowDuration", "airborne weapon damage", tier=1)
    buff("Rain of Arrows", "bullet_lifesteal", "BulletLifestealPercent", when="airborne", tier=3)
    buff("Rain of Arrows", "weapon_damage", "WeaponDamageBonus", when="airborne", unit="weapon damage")
    buff("Rain of Arrows", "bullet_evasion", "EvasionPercent", when="airborne", tier=3)
    buff("Rain of Arrows", "spirit_lifesteal", "TechLifestealPercent", when="airborne", tier=3)
    for slug in ["curse", "silence", "disarm"]:
        effect("Spirit Snare", slug, duration="TetherDuration", when="trap triggers, interrupts and prevents item use")
    effect("Spirit Snare", "interrupt", when="trap triggers")
    effect("Spirit Snare", "slow", "SlowPercent", when="trap triggers",
           duration_note="not stated in files; probably the curse duration")
    effect("Spirit Snare", "bullet_resist_shred", "BulletArmorReduction", "DebuffDuration", tier=2)
    effect("Guided Owl", "stun", duration="StunDuration", when="explosion")

    # Haze
    effect("Sleep Dagger", "sleep", duration="SleepDuration",
           when="damage wakes after a delay, does not interrupt channels or break Haze's invisibility")
    effect("Sleep Dagger", "bullet_resist_shred", "BulletResistReduction", "BulletResistReductionDuration", "wake-up", tier=1)
    effect("Sleep Dagger", "fixation_stacks", "FixationStacks", tier=2, unit="stacks", related_ability="Fixation",
           duration_note="the stacks keep Fixation's own duration")
    effect("Sleep Dagger", "slow", "SlowPercent", "DebuffDuration", "wake-up", tier=3)
    effect("Sleep Dagger", "dash_reduction", duration="DebuffDuration",
           when="wake-up, text and field differ on magnitude", tier=3,
           magnitude_note="text says -40%, the card field says -45%")
    buff("Smoke Bomb", "invisibility", duration="AbilityDuration", when="attack breaks it, item use does not, visible up close")
    buff("Smoke Bomb", "bullet_lifesteal", "BulletLifesteal", "PostInvisBuffDuration", tier=3)
    rule("Smoke Bomb", "smoke_bomb_removes_debuffs", "debuff", target="self", p="removes", at_tier=3,
         scope="non-ultimate debuffs", exceptions=("from ultimates",), src="@text_t3_desc")
    buff("Fixation", "outgoing_damage_amp", "DamageBonusFixedPerStack", "AbilityDuration",
         "per stack against target, one per bullet or three per headshot", unit="bullet damage",
         max_stacks=data[by_name["Fixation"]["Key"]]["MaxStacks"], src="@text_desc + @data.MaxStacks")
    effect("Fixation", "slow", "SlowPercent", "SlowDuration", "every 20 stacks", tier=1)
    effect("Fixation", "spirit_damage", "ProcDamage", when="every 20 stacks", tier=1, unit="damage")
    buff("Bullet Dance", "fire_rate", "BonusFireRate", "AbilityDuration", src="@card.Info1", tag="file")
    buff("Bullet Dance", "bullet_evasion", "EvasionPercent", "AbilityDuration", src="@card.Info1", tag="file")
    effect("Bullet Dance", "bullet_damage", "WeaponDamageBonus", "AbilityDuration",
           "added to weapon fire against nearby enemies", unit="bonus damage")

    # Holliday
    effect("Powder Keg", "knockup", duration="TossDuration", when="barrel explodes")
    effect("Powder Keg", "damage_over_time", "DPS", "BurnDuration", "burn stacks across barrels", unit="spirit DPS")
    effect("Bounce Pad", "knockup", when="any hero on pad")
    ally("Bounce Pad", "knockup", when="any hero on pad", also_self=True)
    ally("Bounce Pad", "move_speed", "SpeedOnLand", "SpeedOnLandDuration", "landing", tier=2, unit="m/s", also_self=True)
    effect("Bounce Pad", "stun", duration="StompStunDuration", when="stomp", tier=3)
    effect("Crackshot", "slow", "FadingSlowPercent", "DebuffDuration", "fading penalty on headshot off cooldown")
    effect("Crackshot", "bullet_resist_shred", "BulletResistReduction", "BulletResistReductionDuration", "headshot", tier=2)
    for slug in ["pull", "stun"]:
        effect("Spirit Lasso", slug, duration="AbilityDuration", when="extended when using Bounce Pad",
               related_ability="Bounce Pad", extension_s=data[by_name["Spirit Lasso"]["Key"]]["BouncePadExtendDuration"],
               src="@text_desc + @data.BouncePadExtendDuration")

    # Infernus
    effect("Napalm", "slow", "SlowPercent", "SlowDuration")
    effect("Napalm", "damage_amp", "IncomingDamagePercentFromCaster", "DebuffDuration",
           "from Infernus only", src="@data.IncomingDamagePercentFromCaster", tag="file")
    buff("Napalm", "lifesteal", "LifestealPercentHero", when="against coated heroes", tier=2)
    effect("Napalm", "healing_reduction", "HealAmpReceivePenaltyPercent", "DebuffDuration", "coated targets", tier=3)
    buff("Flame Dash", "slow", "SlowResistance", "AbilityDuration", "during dash", p="reduces")
    effect("Flame Dash", "periodic_damage", "DPS", when="in flame trail", unit="spirit DPS")
    effect("Afterburn", "damage_over_time", "DPS", "BurnDurationBase",
           "weapon buildup, abilities refresh and weapon hits extend", unit="spirit DPS")
    effect("Afterburn", "spirit_damage_reduction", "OutgoingTechDamagePercent", "BurnDurationBase", "burning",
           tier=2)
    buff("Concussive Combustion", "interrupt", when="once cast, for this ability only", p="blocks")
    effect("Concussive Combustion", "stun", duration="StunDuration", when="delayed explosion, cannot interrupt once cast")
    buff("Concussive Combustion", "lifesteal", "LifeStealPercentOnHit", when="explosion", tier=2)

    # Ivy
    effect("Entangling Thorns", "slow", "SlowPercent", when="inside thorns", duration_note="while inside the thorns")
    effect("Entangling Thorns", "periodic_damage", "DPS", when="inside thorns", unit="spirit DPS")
    effect("Entangling Thorns", "root", duration="EntangleDuration", when="2s in thorns", tier=3)
    for slug, key in [("fire_rate", "BonusFireRate"), ("bullet_lifesteal", "BulletLifestealPercent"), ("healing", "TetherSharedHealPct")]:
        ally("Kudzu Connection", slug, key, "AbilityDuration", "linked with line of sight, healing replicated", also_self=True)
    ally("Kudzu Connection", "move_speed", "MoveSpeedBonus", when="linked", tier=1, unit="m/s", also_self=True)
    buff("Stone Form", "invulnerability", when="stone form", tag="inferred")
    effect("Stone Form", "stun", duration="StunDuration", when="landing")
    buff("Stone Form", "healing", "MaxHealthRegen", when="of maximum health")
    ally("Air Drop", "damage_reduction", "AllyOutgoingDamagePercent", when="carried ally deals less damage and cannot attack")
    ally("Air Drop", "outgoing_damage_amp", "AirDropOutgoingDamagePercent", "BuffDuration", "flight ends", also_self=True)
    effect("Air Drop", "slow", "SlowPercent", "DebuffDuration", "on hit", tier=1)
    ally("Air Drop", "barrier", "AirDropBulletShield", when="flight ends", tier=2, unit="HP", also_self=True)
    effect("Air Drop", "silence", duration="SilenceDuration", when="on hit", tier=3)
    buff("Air Drop", "cooldown_reduction", "CooldownReductionPctOnOthers", when="this ability, when used on an ally")

    # Kelvin
    ally("Frost Grenade", "healing", "HealAmount", unit="HP")
    effect("Frost Grenade", "slow", "SlowPercent", "SlowDuration")
    effect("Frost Grenade", "stamina_regen_lock", duration="SlowDuration", when="grenade debuff", tier=2)
    ally("Ice Path", "move_speed", "MoveSpeedBonus", when="on path", unit="m/s", also_self=True, later_tiers=False)
    buff("Ice Path", "move_speed", "MoveSpeedBonus", when="Kelvin only, on path", tier=1, unit="m/s",
         src="localizations/english.json#ability_icepath_t1_desc")
    buff("Ice Path", "spirit_power", "BonusSpirit", when="Kelvin on Ice Path", tier=3, unit="Spirit")
    buff("Ice Path", "spirit_power", "BonusSpiritPct", when="Kelvin on Ice Path", tier=3)
    buff("Ice Path", "slow", "SlowResistancePercent", "AbilityDuration", p="reduces")
    buff("Ice Path", "bullet_resist", "BulletResist", when="on path", tier=1)
    effect("Arctic Beam", "slow", "MaxSlowPercent", "SlowDuration", "maximum after sustained beam")
    effect("Arctic Beam", "fire_rate_slow", "MaxFireRateSlowPercent", "SlowDuration", "maximum after sustained beam")
    effect("Arctic Beam", "dash_reduction", "MaxGroundDashReductionPercent", "SlowDuration",
           "maximum after sustained beam", src="@card.Info1", tag="file")
    effect("Frozen Shelter", "slow", "SlowPercent", when="inside dome", duration_note="while inside the dome")
    ally("Frozen Shelter", "healing", "BonusHealthRegen", when="inside dome", unit="HP/s")
    effect("Frozen Shelter", "fire_rate_slow", "FireRateSlow", when="inside dome", tier=2,
           duration_note="while inside the dome")
    rule("Frozen Shelter", "frozen_shelter_removes_debuffs", "debuff", target="ally", also_self=True,
         p="removes", at_tier=3, scope="non-ultimate debuffs", exceptions=("from ultimates",),
         src="@text_t3_desc")

    # Lady Geist
    effect("Essence Bomb", "periodic_damage", "BloodSpillDPSPercent", "BloodSpillDuration", "in spill", tier=3, unit="% original damage/s")
    effect("Life Drain", "periodic_damage", "LifeDrainPerSecond", "AbilityDuration", "in range with line of sight", unit="HP/s")
    buff("Life Drain", "healing", when="draining enemy")
    ally("Life Drain", "healing", when="alternate cast")
    effect("Malice", "slow", "MoveSpeedPenaltyPerStack", "SlowDuration", "fading per stack")
    effect("Malice", "damage_amp", "VulnerabilityPerStack", "DebuffDuration", "per stack, from Lady Geist only")
    effect("Soul Exchange", "health_swap", when="enemy and caster floors apply",
           magnitude_note="swaps health levels, with floors")
    effect("Soul Exchange", "silence", duration="SilenceDuration", when="within 25m", tier=2)
    buff("Soul Exchange", "spirit_resist", "TechResist", "SelfBuffDuration", "on cast", tier=3)
    buff("Soul Exchange", "fire_rate", "BonusFireRate", "SelfBuffDuration", "on cast", tier=3)
    buff("Soul Exchange", "spirit_power", "BonusSpirit", "SelfBuffDuration", "on cast", tier=3, unit="Spirit")


    # Lash
    effect("Ground Strike", "knockup", duration="TossDuration", tier=2)
    effect("Ground Strike", "slow", "EnemySlowPct", "SlowDuration", tier=2)
    buff("Grapple", "weapon_damage", "WeaponDamageBonus", "WeaponDamageBonusDuration", tier=2, unit="weapon damage")
    buff("Flog", "healing", "HealPctVsHeroes", when="of damage dealt to heroes")
    effect("Flog", "slow", "EnemySlowPct", "EnemySlowDuration", tier=1)
    effect("Flog", "fire_rate_slow", "FireRateSlow", "EnemySlowDuration", tier=2)
    for slug in ["lift", "stun"]:
        effect("Death Slam", slug, when="latched in sight and range through channel",
               duration_note="while lifted, until the slam")
    effect("Death Slam", "slow", "SlowPercent", "SlowDuration", "victims and landing zone")
    effect("Death Slam", "stun", duration="StunDuration", when="landing radius", tier=3)

    # McGinnis
    effect("Mini Turret", "spirit_damage", "TurretDPS", when="turret shoots the target", unit="spirit DPS")
    ally("Medicinal Specter", "healing", "ExternalBonusHealthRegen", when="nearby", unit="HP/s")
    ally("Medicinal Specter", "spirit_resist", "SpiritResist", when="nearby", tier=3)
    ally("Medicinal Specter", "healing", "MaxHealthRegenPct", when="nearby, per second", tier=3, unit="% max HP/s")
    effect("Spectral Wall", "slow", "SlowPercent", "SlowDuration", "wall passes through")
    effect("Spectral Wall", "damage_amp", "BonusDamagePercent", "DebuffDuration", "from McGinnis only", tier=1)
    buff("Heavy Barrage", "slow", when="during barrage, can still use stamina")
    effect("Heavy Barrage", "slow", "MoveSlowPercent", "MoveSlowDuration", tier=1)
    effect("Heavy Barrage", "dash_reduction", "EnemyDashSlowPercent", "MoveSlowDuration", tier=1)

    # Mina
    buff("Rake", "healing", "RakeHealPerKill", when="per kill", unit="HP")
    # Damage that grows with the target's missing health (the % field is not a damage line of its own).
    effect("Rake", "spirit_damage", "MissingHealthDamagePercentage", when="plus this share of the target's missing health",
           unit="% of missing health")
    buff("Sanguine Retreat", "untargetable", duration="AbilityDuration", when="during flight")
    buff("Sanguine Retreat", "fire_rate", "BonusFireRate", "BuffDuration", "cast", tier=1)
    effect("Love Bites", "slow", "SlowPercent", "SlowDuration", "bite procs", tier=1)
    buff("Love Bites", "fire_rate", "BonusFireRate", "BuffDuration", "bite procs", tier=3)
    effect("Nox Nostra", "silence", duration="DebuffDuration", when="bat hit")
    buff("Nox Nostra", "extra_projectiles", "BonusBatsPerProc", unit="bats", related_ability="Love Bites",
         when="permanent increase per Love Bites proc against a hero", removal_note="permanent stacks: whether a buff strip removes them is not established")

    # Mirage
    effect("Fire Scarabs", "damage_reduction", "OutgoingDamagePenaltyPercent", "StealDuration")
    effect("Fire Scarabs", "damage_over_time", "DPS", "StealDuration", unit="DPS", src="@data.DPS", tag="file")
    effect("Dust Devil", "slow", "SlowPercent", "SlowDuration")
    effect("Dust Devil", "lift", duration="HoldInPlaceDuration", src="@text_desc + @card.Info1")
    buff("Dust Devil", "bullet_evasion", "WhirlwindEvasionChance", "WhirlwindDuration", "after emerging")
    effect("Djinn's Mark", "reveal", duration="RevealDuration", when="on map after mark consumed or expired", src="@text_passive_desc")
    effect("Djinn's Mark", "slow", "MovementSpeedSlow", "SlowDuration", "fading on proc", tier=1)
    effect("Djinn's Mark", "stun", duration="StunDuration", when="maximum marks", tier=3)
    buff("Traveler", "teleport", when="during the wait, damage, stun, root, sleep or movement silence interrupts it")
    buff("Traveler", "interrupt", when="damage only, while waiting to teleport", tier=3, p="blocks")
    buff("Traveler", "barrier", "CombatBarrier", when="after teleport", unit="HP")
    buff("Traveler", "fire_rate", "BonusFireRate", tier=1)
    buff("Traveler", "move_speed", "BonusMoveSpeed", tier=1, unit="m/s")

    # Mo & Krill
    buff("Scorn", "healing", "DamageHealMult", when="damage dealt to heroes", unit="x")
    effect("Scorn", "damage_amp", "DamageBonus", "DebuffDuration", "stacking, Mo & Krill only", tier=3)
    buff("Burrow", "bullet_resist", "BulletResist", when="underground")
    buff("Burrow", "spirit_resist", "TechResist", when="underground")
    buff("Burrow", "move_speed", "BonusMoveSpeed", when="underground, reduced by hero damage", unit="m/s")
    effect("Burrow", "knockup", duration="TossDuration", when="emerging")
    effect("Burrow", "slow", "SpinSlowPercent", "SpinSlowDuration", "emerging")
    effect("Sand Blast", "disarm", duration="AbilityDuration")
    effect("Sand Blast", "slow", "SlowPercent", "AbilityDuration", tier=2)
    effect("Sand Blast", "dash_reduction", "GroundDashReductionPercent", "AbilityDuration", tier=2)
    effect("Combo", "stun", duration="AbilityChannelTime", when="during channel")
    effect("Combo", "periodic_damage", "DPS", "AbilityChannelTime", "during channel", unit="spirit DPS")
    buff("Combo", "lifesteal", "LifeStealPercentOnHit", tier=1)
    buff("Combo", "bullet_resist", "BulletResist", tier=2)

    # Nurse Harrow
    effect("Leech Therapy", "damage_over_time", "DPS", "AbilityDuration", "leeches attached", unit="spirit DPS")
    rule("Leech Therapy", "leech_therapy_reduces_buffs", "buff", p="reduces", target="enemy",
         magnitude=data[by_name["Leech Therapy"]["Key"]]["LeechEatDurationPerSecond"], unit="s/s",
         scope="enemy buff durations", condition="shortens buff durations while attached", src="@text_desc + @data.LeechEatDurationPerSecond")
    buff("Leech Therapy", "healing", "HealPercentOfLeechDamage", when="of drained health on pickup", src="@text_leech_desc")
    buff("Leech Therapy", "healing", "RegenPerLeechPickup", when="permanent regen per leech picked up",
         unit="HP/s", src="@text_leech_desc + @card.Info2", removal_note="permanent stacks: whether a buff strip removes them is not established")
    buff("Leech Therapy", "fire_rate", "FireRatePerLeechPickup", when="permanent per leech picked up",
         src="@text_leech_desc + @card.Info2", removal_note="permanent stacks: whether a buff strip removes them is not established")
    buff("Leech Therapy", "spirit_power", "SpiritPowerPerLeechStack", when="per leech stack", tier=2, unit="Spirit")
    ally("Wretched Vapors", "damage_deferral", "DeferredDamagePercent", "AbilityDuration",
         "rush, healing clears specters first, remaining damage amplified on crash", can_self_cast=True)
    rule("Wretched Vapors", "wretched_vapors_removes_debuffs", "debuff", p="removes",
         target="ally", can_self_cast=True, at_tier=3, scope="non-ultimate debuffs",
         exceptions=("from ultimates",), src="@text_t3_desc")
    ally("Wretched Vapors", "action_speed", "RushTimeScaleBonusPercent", "AbilityDuration",
         "specter rush, all actions faster", can_self_cast=True)
    ally("Wretched Vapors", "action_slow", "CrashTimeScalePenaltyPercent", "CrashDuration",
         "specter crash after the rush, all actions slower", can_self_cast=True)
    ally("Wretched Vapors", "incoming_healing_amp", "HealingEffectivenessPercent", tier=2, can_self_cast=True)
    ally("Healing Needles", "healing", "HealRegen", when="per syringe hit", unit="HP")
    effect("Lurking Terrors", "movement_silence", when="looking at Harrow",
           duration_note="while looking at Harrow during the channel")
    effect("Lurking Terrors", "periodic_damage", "DPS", when="in front, half damage facing away unless feared", unit="spirit DPS")
    effect("Lurking Terrors", "stamina_lock", when="looking at Harrow",
           duration_note="while looking at Harrow during the channel")
    effect("Lurking Terrors", "fear", duration="DebuffDuration", when="maximum terror, longer with more leeches")
    effect("Lurking Terrors", "slow", "SlowPercent", src="@card.Info1", tag="file", duration_note="not stated in files")
    effect("Lurking Terrors", "fire_rate_slow", "FireRateSlow", src="@card.Info1", tag="file",
           duration_note="not stated in files")
    buff("Lurking Terrors", "damage_resist", "DamageResistPctWhileChanneling", when="while channeling", tier=3)

    # Paige
    effect("Bookwyrm", "periodic_damage", "DPS", when="in burning trail", unit="spirit DPS")
    ally("Plot Armor", "barrier", "CombatBarrier", "AbilityDuration", unit="HP")
    ally("Plot Armor", "outgoing_damage_amp", "BaseAttackDamagePercent", when="weapon damage while barrier holds")
    ally("Plot Armor", "fire_rate", "BonusFireRate", when="while barrier holds", tier=1)
    effect("Captivating Read", "slow", "SlowPercent", "SlowDuration")
    effect("Captivating Read", "root", duration="ImmobilizeDuration", when="delayed detonation")
    effect("Captivating Read", "spirit_resist_shred", "TechArmorDamageReduction", "DebuffDuration", "on hit", tier=3)
    ally("Rallying Charge", "healing", "HealAmount", when="increases with distance traveled", unit="HP")
    effect("Rallying Charge", "stun", duration="StunDuration", src="@card.Info1", tag="file")

    # Paradox
    effect("Pulse Grenade", "damage_amp", "DamageAmplificationPerStack", "DebuffDuration", "per pulse, Paradox only")
    effect("Pulse Grenade", "slow", "SlowPercent", "MovementSlowDuration", "time slow per pulse")
    effect("Time Wall", "slow", "MovementSlowPct", when="touch wall", duration_note="brief; not stated in files")
    effect("Time Wall", "silence", duration="DebuffDuration", when="touch wall", tier=2)
    ally("Time Wall", "weapon_damage", "FriendlyBulletDamageBonus", when="friendly bullets through the wall",
         also_self=True)
    effect("Kinetic Carbine", "time_stop", duration="MaxSlowDuration", when="maximum on charged shot")
    buff("Kinetic Carbine", "move_speed", when="charging")
    effect("Paradoxical Swap", "swap", when="projectile hits hero")
    buff("Paradoxical Swap", "barrier", "CombatBarrier", "BarrierDuration", tier=1, unit="HP")

    # Pocket
    effect("Barrage", "slow", "MoveSlowPercent", "SlowDuration", "near impact, Flying Cloak does not cancel the channel",
           related_ability="Flying Cloak")
    buff("Barrage", "outgoing_damage_amp", "AmpPercentPerStack", "AmpDuration", "per projectile hitting a hero")
    buff("Flying Cloak", "outgoing_damage_amp", "WeaponDamageBonus", "WeaponDamageBonusDuration", tier=2, unit="weapon damage")
    effect("Enchanter's Satchel", "slow", "MoveSlowPercent", "DebuffDuration", tier=3)
    effect("Enchanter's Satchel", "fire_rate_slow", "FireRateSlow", "DebuffDuration", tier=3)
    effect("Affliction", "damage_over_time", "DPS", "DebuffDuration", "non-lethal, no item procs", unit="spirit DPS")
    effect("Affliction", "healing", when="afflicted", tier=3, p="blocks")

    # Rat King
    effect("Scrap Grenade", "slow", "SlowPercent", "SlowDuration", "regular detonation")
    effect("Scrap Grenade", "slow", "BigExplosionSlowPercent", "SlowDuration", "final detonation",
           src="@text_big_explosion_desc")
    effect("Rat Swarm", "bullet_resist_shred", "ArmorReductionPerBite", "DebuffDuration", "per bite")
    effect("Rat Swarm", "damage_over_time", "DamagePerBite", "DebuffDuration", when="per bite of each attached rat, dash shakes one off",
           unit="spirit damage per bite")
    buff("Royal Pestments", "barrier", "MaxHealthPct", "AbilityDuration", "does not benefit from resists", unit="% max HP")
    buff("Royal Pestments", "bullet_deflect", "ReturnFireChance", "AbilityDuration",
         "chance per bullet while the armor holds, deflected back at the attacker")
    buff("Royal Pestments", "damage_cap", "MaxDamagePerHit", when="any single hit capped while wearing it",
         tier=3, unit="damage per hit")
    ally("Rule, Ratannia!", "slow", when="near banner", p="blocks")
    ally("Rule, Ratannia!", "damage_resist", "AllyDamageReduction", when="near banner", src="@text_desc + @card.Info1")
    ally("Rule, Ratannia!", "move_speed", "BonusMoveSpeed", when="near banner", unit="m/s")
    ally("Rule, Ratannia!", "fire_rate", when="planted banner", src="@text_flag_desc")
    effect("Rule, Ratannia!", "knockup", duration="TossDuration", when="banner slam", src="@text_slam_desc")
    effect("Rule, Ratannia!", "slow", "SlowPercent", when="banner slam", src="@text_slam_desc",
           duration_note="not stated in files")
    effect("Rule, Ratannia!", "ability_trigger", when="rats from the banner slam hit enemies",
           related_ability="Rat Swarm", src="@text_slam_desc")


    # Rem
    buff("Tag Along", "self_cast_redirect",
         when="while napping, self-casts target the attached ally instead. Ultimate stuns knock Rem off")
    for slug, field in [("item_range", "BonusItemRangePercent"), ("item_duration", "BonusItemDurationPercent"),
                        ("barrier_amp", "BonusBarrierAmpPercent")]:
        buff("Tag Along", slug, field, when="while napping", tier=2)
    buff("Tag Along", "spirit_power", "BonusSpiritPower", "HopOffEffecDuration", "while napping and after", tier=3,
         unit="Spirit")
    buff("Tag Along", "spirit_power", "TechPowerPercent", "HopOffEffecDuration", "while napping and after", tier=3)
    effect("Pillow Toss", "knockback", duration="TossDuration")
    effect("Pillow Toss", "slow", "FadingSlowPercent", "EffectDuration", "fading", src="@card.Info1", tag="file")
    effect("Pillow Toss", "fire_rate_slow", "FireRateSlow", "EffectDuration", tier=2)
    ally("Tag Along", "healing", "MissingHealthBurstPct", when="burst once per ally", unit="% missing HP", also_self=True)
    ally("Tag Along", "healing", "HealingPerSecond", "HealthRegenDuration", "after burst", unit="HP/s", also_self=True)
    ally("Lil Helpers", "spirit_resist", "TechArmorGain", "PlayerInfestDuration",
         "following hero, can be cast during Tag Along", related_ability="Tag Along")
    ally("Lil Helpers", "move_speed", "BonusMoveSpeed", "PlayerInfestDuration", "fading on followed hero", unit="m/s")
    effect("Naptime", "slow", "MoveSpeedAndDashSlowPct", when="in gaze", duration_note="while in the gaze")
    effect("Naptime", "dash_reduction", "MoveSpeedAndDashSlowPct", when="in gaze", duration_note="while in the gaze")
    effect("Naptime", "movement_silence", when="in gaze", duration_note="while in the gaze")
    effect("Naptime", "sleep", duration="SleepDuration", when="channel ends")
    effect("Naptime", "stamina_regen_lock", duration="SleepDuration", when="asleep", tier=1)
    buff("Naptime", "unstoppable", when="channeling", tier=3)
    buff("Naptime", "damage_resist", "DamageResistPctWhileChanneling", when="while channeling",
         src="@card.Info1", tag="file")
    effect("Naptime", "stamina_loss", "ConsumeStaminaOnWake", when="on waking", tier=1, unit="stamina")

    # Seven
    effect("Lightning Ball", "slow", "SlowPercent", when="on hit", tier=2, duration_note="not stated in files")
    effect("Static Charge", "static_charge", duration="ShockDelay", when="on initial target before detonation",
           magnitude_note="a timer, no size")
    effect("Static Charge", "stun", duration="StunDuration", when="within radius at detonation")
    buff("Power Surge", "move_speed", "BonusMoveSpeed", tier=2, unit="m/s")
    effect("Power Surge", "spirit_resist_shred", "TechResistDebuff", tier=3, duration_note="not stated in files")
    effect("Storm Cloud", "periodic_damage", "DPS", "AbilityChannelTime", "in radius and line of sight", unit="spirit DPS")
    effect("Storm Cloud", "knockback", when="lightning strike during channel", src="@text_lightning_strike_desc")
    buff("Storm Cloud", "bullet_resist", "BulletResistOnActive", when="channeling", tier=1)

    # Shiv
    effect("Serrated Knives", "bleed", "BleedDPSPerStack", "BleedDuration", "per stack, hits refresh", unit="spirit DPS")
    effect("Serrated Knives", "slow", "MovementSlow", when="ultimate unlocked, full rage, bleeding target",
           src="@text_max_rage_desc", duration_note="while the target bleeds")
    effect("Slice and Dice", "spirit_resist_shred", "TechArmorDamageReduction", "DebuffDuration", "stacking on hit")
    buff("Bloodletting", "damage_deferral", "DamagePctDeferred", "DeferredDamageDuration", "activation clears a portion")
    buff("Killing Blow", "outgoing_damage_amp", "BuffDamage", when="full rage", src="@text_passive_desc")
    # Executes (2026-12-13): a health threshold below which the hit kills instead of dealing damage.
    effect("Killing Blow", "execute", "EnemyHealthPercent", unit="% health",
           when="the leap's first enemy hero below this health share is executed instead of damaged; no hero hit "
                "adds 30% to the cooldown", src="@text_active_desc")

    # Silver and her transformed kit share the same ultimate key.
    buff("Slam Fire", "fire_rate", "BonusFireRate", "AbilityDuration", "limited shots, reduced accuracy")
    effect("Boot Kick", "damage_reduction", "OutgoingDamagePercent", "DebuffDuration", "on kick", tier=3)
    effect("Entangling Bola", "slow", "SlowPercent", "DebuffDuration")
    effect("Entangling Bola", "stamina_regen_lock", duration="DebuffDuration", src="@data.DebuffModifier", tag="file")
    for slug in ["movement_silence", "stamina_lock"]:
        effect("Entangling Bola", slug, duration="DebuffDuration")
    for name in ["Silver/Lycan Curse", "Silver (Transformed)/Lycan Curse"]:
        buff(name, "fire_rate", "BonusFireRate", when="maximum, stacking on enemy heroes in wolf form")
        buff(name, "max_health", "BonusHealth", when="in wolf form", unit="HP")
        buff(name, "move_speed", "BonusMoveSpeed", when="in wolf form", unit="m/s", src="@card.Info1", tag="file")
        buff(name, "healing", "MissingHealthPercentHeal", when="of missing health on transform",
             src="@card.Info1", tag="file")
        buff(name, "bullet_resist", "BulletResist", when="in wolf form", tier=1)
        buff(name, "spirit_resist", "TechResist", when="in wolf form", tier=1)
    buff("Go For The Throat", "healing", "LifeStealPercentOnHit", when="of damage dealt")
    effect("Mauling Leap", "bullet_resist_shred", "BulletArmorReduction", "DebuffDuration")
    effect("Mauling Leap", "damage_over_time", "DPS", "DebuffDuration", unit="spirit DPS")
    effect("Tail Whack", "disarm", duration="DisarmDuration")
    effect("Tail Whack", "slow", "SlowPercent", "SlowDuration")

    # Sinclair
    buff("Audience Participation", "ultimate_copy", duration="CopiedUltWindow",
         when="recast to use the enemy ultimate with this ability's upgrade points")
    effect("Vexing Bolt", "fire_rate_slow", "FireRateSlow", "DebuffDuration", tier=1)
    buff("Spectral Assistant", "swap", when="recast to swap with Assistant")
    effect("Rabbit Hex", "hex", duration="HexDuration", when="most actions blocked, does not interrupt abilities")
    effect("Rabbit Hex", "damage_amp", "DamageAmpPercentage", "HexDuration", "transformed targets")
    effect("Rabbit Hex", "move_speed", "MoveSpeedBonusPct", "HexDuration", "transformed targets")

    # Solomon
    effect("Setup Bishop", "slow", "FadingSlowPercent", "SlowDuration", "fading on move through enemy")
    effect("Setup Bishop", "spirit_resist_shred", "TechArmorDamageReductionPerStack", "StackDuration", "per impact, stacks five times", tier=3)
    ally("Kingside Knight", "barrier", "CombatBarrier", "BuffDuration", unit="HP")
    buff("Kingside Knight", "barrier", duration="BuffDuration", when="double ally barrier, no stamina")
    ally("Kingside Knight", "invulnerability", when="piece moving before landing", can_self_cast=True)
    rule("Kingside Knight", "kingside_knight_removes_debuffs", "debuff", p="removes", target="self",
         scope="all debuffs", condition="after a move", at_tier=3, src="@text_t3_desc")
    effect("Rook Battery", "root", duration="ImmobilizeDuration")
    effect("Rook Battery", "fire_rate_slow", "FireRateSlow", "DebuffDuration", "on hit", tier=1)
    effect("Develop Queen", "stun", duration="StunDuration", when="delayed squares", src="@text_desc_active")
    effect("Develop Queen", "execute", "CheckmateThreshold", unit="HP", src="@text_desc_active",
           when="heroes hit by the squares at or below this health are checkmated (executed)")
    effect("Develop Queen", "slow", "SlowPercent", "SlowDuration", src="@data.SlowPercent", tag="file")

    # The Doorman
    effect("Call Bell", "slow", "SlowPercent", "AbilityDuration", "explosion", src="@text_desc + @card.Info2")
    effect("Call Bell", "accuracy_reduction", "DebuffAccuracy", "AbilityDuration", "explosion", src="@text_desc + @card.Info2")
    buff("Doorway", "barrier", "CombatBarrier", "BarrierDuration", "first trip through doors", unit="HP", tier=2, tag="inferred")
    effect("Luggage Cart", "pull", when="along cart path")
    ally("Luggage Cart", "pull", when="alternate cast")
    effect("Luggage Cart", "stun", duration="StunDuration", when="wall impact", tier=3)
    effect("Hotel Guest", "banish", duration="AbilityDuration", when="until checkout or time limit")
    effect("Hotel Guest", "stun", duration="LateCheckoutStun", when="failed checkout", tier=2)
    buff("Hotel Guest", "unstoppable", when="hotel occupied", tier=3)

    # Venator
    effect("Consecrating Grenade", "healing_reduction", "HealAmpReceivePenaltyPercent", "BurnDuration", "burning target")
    effect("Consecrating Grenade", "periodic_damage", "DPS", when="enemies near burning target", unit="pure DPS")
    effect("Gutshot", "knockback")
    effect("Gutshot", "stun", duration="StunDuration", when="enemy near wall")
    effect("Hex-Lined Snap Trap", "root", duration="ImmobilizeDuration", when="first enemy after arming")
    effect("Hex-Lined Snap Trap", "reveal", duration="RevealDuration", when="trap springs")
    effect("Hex-Lined Snap Trap", "damage_amp", "IncomingDamagePercentFromCaster", when="revealed target, Venator only", tier=3,
           duration_note="while the target is revealed")
    buff("Ira Domini", "move_speed", "BonusMoveSpeed", when="while active", tier=1, unit="m/s")
    effect("Ira Domini", "execute", "ExecuteThreshold", unit="% health",
           when="the final, blessed stake executes heroes below this health share; T3 blesses every stake")


    # Victor
    effect("Pain Battery", "slow", "SlowPercent", "SlowDuration", "on hit", tier=1)
    buff("Pain Battery", "healing", "MissingHealthPercentHeal", when="missing health on hero hit", tier=3)
    buff("Jumpstart", "healing", "TotalHealthRegen", "AbilityDuration", "decaying regen after self damage", unit="HP total")
    buff("Jumpstart", "move_speed", "BonusMoveSpeed", "AbilityDuration", "decaying", unit="m/s")
    buff("Jumpstart", "debuff_resist", "StatusResistancePercent", tier=3)
    effect("Aura of Suffering", "periodic_damage", "MaxDPS", when="ramps up to this maximum while channeling",
           unit="spirit DPS", duration_note="while in the aura during the channel")
    buff("Aura of Suffering", "periodic_damage", "SelfDamagePercentage", when="self damage during channel",
         unit="% of the aura DPS")
    effect("Aura of Suffering", "slow", "SlowPercent", when="in aura", tier=1, duration_note="while in the aura")
    effect("Aura of Suffering", "dash_reduction", "EnemyDashSlowPercent", when="in aura", tier=1,
           duration_note="while in the aura")
    effect("Aura of Suffering", "damage_amp", "IncomingDamagePercent", when="in aura", tier=3,
           duration_note="while in the aura")
    effect("Shocking Reanimation", "slow", "SlowPercent", "SlowDuration", "diminishing, after lethal damage")
    effect("Shocking Reanimation", "stun", duration="StunDuration", when="nearby upon reanimation")
    buff("Shocking Reanimation", "invulnerability", when="reviving", src="@data.RevivingModifier", tag="file")
    buff("Shocking Reanimation", "fire_rate", "BonusFireRate", when="on cooldown", tier=1)
    buff("Shocking Reanimation", "bullet_on_hit", "BonusDamagePerBullet", when="while on cooldown", tier=1,
         unit="spirit damage")

    # Vindicta
    effect("Stake", "tether", duration="ChainDuration", when="movement limited to tether length")
    effect("Stake", "slow", "SlowPercent", src="@card.Info1", tag="file",
           duration_note="not stated in files; shares the card section with the tether")
    buff("Flight", "bullet_on_hit", "MagicDamagePerBullet", "AbilityDuration", "in flight", unit="spirit damage")
    effect("Crow Familiar", "bleed", "DotHealthPercent", "DebuffDuration", unit="% current HP")
    effect("Crow Familiar", "bullet_resist_shred", "BulletResistReduction", "DebuffDuration")
    effect("Crow Familiar", "spirit_resist_shred", "TechArmorDamageReduction", "DebuffDuration", src="@card.Info1", tag="file")
    effect("Crow Familiar", "healing_reduction", "HealAmpReceivePenaltyPercent", "DebuffDuration", tier=1)
    buff("Assassinate", "weapon_damage", "WeaponDamageBonusPerKill", when="per killing blow on hero", unit="% weapon damage")

    # Violet
    buff("Living Ink", "fire_rate", "BonusFireRatePerStack", "StackDuration", "per Empower stack, up to five", tier=2)
    buff("Living Ink", "cooldown_reduction", "CooldownReductionPerHit", unit="s", src="@text_desc_active",
         when="per empowered bullet hit on a hero, all ability cooldowns; half as much for item cooldowns")
    effect("Flow State", "slow", "FadingSlowPercent", "SlowDuration", "fading on brush contact")
    buff("Flow State", "outgoing_damage_amp", "OutgoingDamagePercent", "DamageAmpDuration", "maximum on slide", tier=3)
    effect("Still Life", "periodic_damage", "DPS", when="looking at subject", unit="spirit DPS")
    effect("Still Life", "stun", duration="StunDuration", when="sketch completed")
    effect("Still Life", "damage_reduction", "OutgoingDamagePercent", when="subject while drawing", tier=2,
           duration_note="while being drawn")
    buff("Still Life", "healing", "HealthRegen", "BuffDuration", "while drawing", tier=1, unit="HP/s")
    buff("Still Life", "move_speed", "BonusMoveSpeedPercent", tier=3)
    effect("Abstract Landscape", "reveal", when="inside", duration_note="while inside the ink")
    effect("Abstract Landscape", "silence", duration="SilenceDuration", when="leaving")
    effect("Abstract Landscape", "slow", "SlowPercent", when="leaving", duration_note="not stated in files")
    ally("Abstract Landscape", "spirit_power", "TechPower", when="inside", unit="Spirit")
    ally("Abstract Landscape", "spirit_lifesteal", "AbilityLifestealPercentHero", when="buffed", tier=2)

    # Viscous
    effect("Splatter", "slow", "SlowPercent", when="in goo puddle", duration_note="while in a goo puddle")
    ally("The Cube", "invulnerability", duration="AbilityDuration", when="damage protection, cannot act, can exit early",
         can_self_cast=True, tag="inferred")
    ally("The Cube", "healing", "BonusHealthRegen", "AbilityDuration", "while cubed", can_self_cast=True, unit="HP/s")
    ally("The Cube", "move_speed", "BonusMoveSpeed", "PostCubeBuffDuration", "on exit", can_self_cast=True, tier=1,
         unit="m/s", src="@text_buff_desc + @text_t1_desc")
    rule("The Cube", "the_cube_removes_debuffs", "debuff", p="removes", target="ally", can_self_cast=True,
         at_tier=3, scope="all non-ultimate debuffs", exceptions=("from ultimates",), src="@text_t3_desc")
    effect("Puddle Punch", "knockup", duration="TossDuration", when="can be parried")
    ally("Puddle Punch", "knockup", when="within punch area", also_self=True)
    effect("Puddle Punch", "slow", "SlowPercent", "ImpactDuration", "can be parried", src="@text_desc + @card.Info1")
    buff("Puddle Punch", "lifesteal", "LifeStealPercentOnHit", tier=2)
    effect("Goo Ball", "stun", duration="StunDuration", when="impact")
    buff("Goo Ball", "bullet_resist", "BulletResist", "AbilityDuration")
    buff("Goo Ball", "spirit_resist", "TechResist", "AbilityDuration")

    # Vyper
    effect("Screwjab Dagger", "slow", "SlowPercent", "SlowDuration", "increases on repeated hits")
    effect("Screwjab Dagger", "bullet_resist_shred", "BulletResistReduction", "StackDuration", "initial hit",
           tier=2)
    effect("Screwjab Dagger", "bullet_resist_shred", "BulletResistReductionPerStack", "StackDuration",
           "per stack", tier=2)
    effect("Lethal Venom", "healing_reduction", "HealAmpReceivePenaltyPercent", tier=2, duration_note="not stated in files")
    buff("Slither", "barrier", "CombatBarrier", "BuffDuration", "on slide", tier=3, unit="HP")
    effect("Petrifying Bola", "slow", "SlowPercent", "SlowDuration", "explosion without direct hit, before T3")
    effect("Petrifying Bola", "petrify", duration="PetrifyDuration", when="direct hit, blocks damage except Lethal Venom",
           related_ability="Lethal Venom", src="@text_desc + localizations/english.json#ability_viper_venom_desc")
    effect("Petrifying Bola", "petrify", duration="PetrifyDuration", when="all enemies in area", tier=3)

    # Warden. The T1 wording overrides the misleading BulletArmorReduction key.
    effect("Alchemical Flask", "slow", "MoveSpeedSlowPct", "SlowDuration")
    effect("Alchemical Flask", "weapon_damage_reduction", "WeaponPowerDebuff", "DebuffDuration")
    effect("Alchemical Flask", "stamina_loss", "StaminaReduction", tier=1, unit="stamina")
    effect("Alchemical Flask", "fire_rate_slow", "FireRateSlow", tier=3,
           duration_note="not stated: slow (SlowDuration) or weapon debuff (DebuffDuration) timer")
    buff("Willpower", "barrier", "CombatBarrier", "AbilityDuration", unit="HP")
    buff("Willpower", "move_speed", "MoveSpeedBonusPct", "AbilityDuration")
    buff("Willpower", "debuff_resist", "StatusResistancePercent", "AbilityDuration", tier=3)
    effect("Binding Word", "root", duration="ImmobilizeDuration", when="target fails to escape",
           delay_s=data[by_name["Binding Word"]["Key"]]["EscapeTime"], src="@text_desc + @data.EscapeTime")
    buff("Binding Word", "outgoing_damage_amp", "BulletArmorReduction", "BulletArmorReductionDuration",
         "Warden's bullets against trapped heroes only", tier=1)
    effect("Binding Word", "silence", when="until escape or immobilization", tier=3,
           duration_note="until the target escapes or is rooted")
    buff("Last Stand", "healing", "HealthStealPctHero", "AbilityDuration", "of pulse damage to heroes")
    buff("Last Stand", "bullet_resist", "BulletResist", when="channeling")
    buff("Last Stand", "spirit_resist", "TechResist", when="channeling")
    buff("Last Stand", "fear", when="active", p="blocks")
    buff("Last Stand", "unstoppable", when="channeling", tier=3)

    # Wraith
    effect("Card Trick", "slow", "ClubSlowPercent", "ClubSlowDuration", "club or joker",
           src="@card.Info3 + localizations/english.json#ability_header_card_toss_suits_desc", tag="file")
    for slug in ["bullet_resist_shred", "spirit_resist_shred"]:
        effect("Card Trick", slug, "DiamondResistShred", "DiamondResistShredDuration", "diamond or joker",
               src="@card.Info2 + localizations/english.json#ability_header_card_toss_suits_desc", tag="file")
    buff("Card Trick", "healing", "HeartHeal", when="heart or joker hits hero", unit="HP",
         src="@card.Info3 + localizations/english.json#ability_header_card_toss_suits_desc", tag="inferred")
    buff("Project Mind", "barrier", "CombatBarrier", "BarrierDuration", tier=2, unit="HP")
    buff("Full Auto", "fire_rate", "BonusFireRate", "AbilityDuration")
    effect("Telekinesis", "lift", duration="LiftDuration")
    effect("Telekinesis", "stun", duration="AbilityChannelTime", when="lifted", src="@data.LiftModifier + @card.Info1",
           tag="file")
    effect("Telekinesis", "silence", when="lift modifier", src="@data.LiftModifier.SilenceModifier", tag="file",
           duration_note="during the lift")
    effect("Telekinesis", "disarm", when="lift modifier", src="@data.LiftModifier.DisarmModifier", tag="file",
           duration_note="during the lift")
    effect("Telekinesis", "slow", "SlowPercent", "AbilityDuration", "on slam", src="@text_slam_desc + @card.Info2")
    for slug in ["movement_silence", "stamina_lock"]:
        effect("Telekinesis", slug, duration="AbilityDuration", when="on slam", src="@text_slam_desc + @card.Info2")

    # Yamato
    buff("Power Slash", "bullet_resist", "BulletResist", src="@card.Info1", tag="file")
    effect("Power Slash", "slow", "SlowPercent", "SlowDuration", tier=1)
    effect("Flying Slash", "slow", "SlowPercent", "SlowDuration", "on arrival")
    buff("Flying Slash", "spirit_power", "SpiritBonus", "BuffDuration", tier=2, unit="Spirit")
    effect("Crimson Slash", "fire_rate_slow", "FireRateSlow", "DebuffDuration")
    buff("Crimson Slash", "healing", "HealFixedHealth", when="hit hero", unit="HP")
    buff("Crimson Slash", "melee_damage_bonus", "BuffMeleeDamage", "BuffDuration", "on hit", tier=1)
    buff("Crimson Slash", "healing", "HealMaxHealth", when="on hero hit", tier=2, unit="% max HP")
    buff("Shadow Transformation", "invulnerability", when="initial transformation only")
    buff("Shadow Transformation", "weapon_damage", "WeaponDamageBonus", tier=1, unit="weapon damage")
    buff("Shadow Transformation", "move_speed", "BonusMoveSpeed", tier=2, unit="m/s")
    buff("Shadow Transformation", "healing", "MaxHealthRegen", when="hero kill", unit="% max HP")
    buff("Shadow Transformation", "bullet_resist", "BulletResist", "AbilityDuration")
    buff("Shadow Transformation", "spirit_resist", "TechResist", "AbilityDuration")
    rule("Shadow Transformation", "shadow_transformation_blocks_debuffs", "debuff", p="blocks", target="self",
         scope="negative status effects", condition="during transformation", src="@text_desc + @data.BuffModifier")

