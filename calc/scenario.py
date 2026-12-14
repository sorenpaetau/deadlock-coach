"""The fight model: what a build does over an assumed fight. Off by default; on only when asked for.

Everything here rests on ASSUMPTIONS (calc/deadlock_calc.py): a fight length, a headshot rate, how often casts land,
how long a buff is up, how many stacks are held, how much of the fight is spent at low health. None of them is
checked against anything. calc/deadlock_calc.py's compute() calls this module only when it is given a scenario
(compute(..., scenario={...}), the CLI's --scenario or --assume): the default path never imports it.

What moved here (2026-12-14, step 4 of the calculator audit): phase 3 of compute (procs, item damage, heals,
barriers, fight damage, effective health in a fight), casts per fight and uptime, the fight-average report and the
compare tables with their low and high ends. The numbers it prints say which assumption each rests on, and the
assumption values are printed at the top.
"""
import math  # noqa: F401
import re

from calc import item_models as IM
from game import economy  # noqa: F401
from calc.deadlock_calc import (  # noqa: F401
    ASSUMPTIONS,
    MELEE_SCALES,
    NO_RANGE,
    SELL_RATIO,
    SLOT_NAME,
    UNSETTLED,
    WEAPON_SCALES,
    _candidate,
    cannot_value,
    compute,
    deny_words,
    f,
    immune_words,
    item_status,
    shared_component_words,
    shred_words,
    target_words,
    tier_text,
)


def record_words():
    """How many record samples the stat panel is checked against, counted from the local records now."""
    from calc import record_check as RC
    n, m = RC.sample_count()
    return f"checked against {n} samples of {m} local match records" if m else "no match record is local to check it"


def header(A):
    """The assumptions in force, printed above any fight-model output."""
    return ("SCENARIO ON: fight-model numbers below rest on these assumptions, not on facts: "
            + ", ".join(f"{n}={A[n]:g}" for n in ASSUMPTIONS if n != "imbue_slot") + ".")


def ability_casts(a, mods, slot, T, hit_rate=1.0):
    """Casts of one ability in a fight of about T seconds, its uptime if cast on cooldown, and its damage in the fight
    (every cast or charge lands on the one target, times hit_rate [assumption ability_hit_rate]; a charge ability's
    charges are separate casts, so Radiant Daggers' 5 charges are 5 hits on the target at hit_rate 1)."""
    from calc import deadlock_calc as C
    cd = a["cooldown"]
    charged = a["charged"]
    imb = mods["imbue"].get(int(slot), {})
    d = a["duration"][1] if a["duration"] else None
    a["uptime"] = min(1.0, d / cd) if d and cd else None
    if cd:
        # averaged over fight lengths around T (IM.fight_count): no jump when a cooldown crosses T
        if charged and C.CHARGE_RECHARGE == "serial":
            ch, cdl = a["charges"], a["charge_delay"]
            n = IM.fight_count(T, lambda t: min(ch + int(t // cd), 1 + int(t // cdl)) if cdl else ch + int(t // cd))
        else:
            n = IM.fight_count(T, lambda t: 1 + int(t // cd))
        n += sum(mods["extra_casts"]) + (sum(mods["charged_extra_casts"]) if charged else 0)
        if imb and slot != "4":
            n += sum(imb.get("imbue_extra_casts", []))
        a["casts"] = n
    else:
        a["casts"] = None
    a["hit_rate"] = hit_rate
    a["fight_damage"] = a["per_cast"] * a["casts"] * hit_rate if a["casts"] else None
    a["fight_damage_vs"] = a["per_cast_vs"] * a["casts"] * hit_rate if a["casts"] else None


def fight(D, R, X):
    """Phase 3 of compute(): procs, item damage, heals, barriers, fight damage and effective health in a fight.
    X: compute()'s working values (effects, run_models, tot, lists, A, T, hp, barrier, resists, factors)."""
    from calc import deadlock_calc as C
    effects, run_models, tot, lists, A, T = X["effects"], X["run_models"], X["tot"], X["lists"], X["A"], X["T"]
    hp, barrier, br, sr, mr_total = X["hp"], X["barrier"], X["br"], X["sr"], X["mr_total"]
    spirit_f, falloff, bullet_f, out_m, abl, sp = (X["spirit_f"], X["falloff"], X["bullet_f"], X["out_m"], X["abl"],
                                                    X["sp"])
    R["gun_fight_dps"] = X["sustained"] * (1 + A["hs_rate"] * (X["hs"] - 1)) * falloff * bullet_f * out_m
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
    slow = C.combine(lists["enemy_fire_slow"], "multiplicative")
    e_out = C.combine(lists["enemy_out_dmg"], "multiplicative")       # positive = the enemy deals less
    e_sp = C.combine(lists["enemy_spirit_out"], "multiplicative")
    def ehp_fight(r, extra_mult, add=0.0):
        if r >= 1:
            return float("inf")
        base = hp + heal_f - drain
        b = barrier + barrier_f
        b = b / (1 - r) if C.BARRIER_REDUCED_BY_RESIST else b
        return (base / (1 - r) + b) * extra_mult + add
    R["ehp_bullet_fight"] = ehp_fight(br, 1 / (1 - immune_b) / (1 - deflect) * (1 + slow) / (1 - e_out))
    R["ehp_spirit_fight"] = ehp_fight(sr, 1 / (1 - immune_s) / (1 - e_out) / (1 - e_sp), absorb)
    R["ehp_melee_fight"] = ehp_fight(mr_total, 1 / (1 - immune_b) / (1 - e_out))
    if R["damage_mix"]:
        R["ehp_mix_fight"] = C.mixed_ehp(R["damage_mix"], R["ehp_bullet_fight"], R["ehp_spirit_fight"],
                                         R["ehp_melee_fight"])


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
          f"conditional item effects, no imbues; {record_words()}, calc/record_check.py)")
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


BRIEF_COLS = (("EHP vs this damage mix in a fight", "mix EHP"), ("EHP vs bullet in a fight", "bullet EHP"),
              ("EHP vs spirit in a fight", "spirit EHP"), ("EHP vs melee in a fight", "melee EHP"),
              ("fight total vs target", "fight damage"))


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
        cost = economy.upgrade_price(it["Cost"], comps, lambda c: D.shop[c]["Cost"])  # pay the difference [record: record_check --upgrades]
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


