"""Reproduce issue #2 with python -m unittest -v eval.test_gameplay_regressions.

The interaction cases use the checked-in JSON. The calculator cases use the
local deadlock-data dump. Expected values come from build 6913 (531e70c).
Review them against the source fields below if a balance patch changes them.
"""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import unittest
from unittest.mock import patch

from calc import deadlock_calc as calc
from ontology.structured import query


DATA = Path(__file__).resolve().parents[1] / "data" / "deadlock-data" / "data"


class InteractionTests(unittest.TestCase):
    def test_static_charge_can_be_purged_before_detonation(self):
        rows = query.answers_for_effect_rows("static charge", "Static Charge")
        self.assertIn(("Dispel Magic", "confirmed (wiki)"),
                      {(r["answer"], r["how"]) for r in rows})

    def test_knockdown_has_a_purge_window_and_a_separate_stun(self):
        # wiki_lookups §1 explicitly distinguishes both phases.
        text = query.interaction("Dispel Magic", "Knockdown")
        self.assertIn("not removed (wiki)", text)
        self.assertIn("confirmed (wiki)", text)

    def test_debuff_reducer_has_phase_specific_exceptions(self):
        # wiki_lookups §13.2 names two exceptions to the broad rule.
        for source, effect, expected in (
            ("Static Charge", "stun", True),
            ("Static Charge", "static charge", False),
            ("Knockdown", "stun", False),
        ):
            with self.subTest(source=source, effect=effect):
                rows = query.answers_for_effect_rows(effect, source)
                offered = any(r["answer"] == "Debuff Reducer" and r["predicate"] == "reduces"
                              and r["how"] in {"by rule", "confirmed", "confirmed (wiki)", "inferred"}
                              for r in rows)
                self.assertEqual(offered, expected)

    def test_sticky_bomb_removal_leaves_a_ground_bomb(self):
        text = query.interaction("Dispel Magic", "Sticky Bomb")
        self.assertIn("confirmed (wiki)", text)
        self.assertIn("ground", text.lower())

    def test_light_eater_on_hit_prevention_is_probabilistic(self):
        # upgrade_deflecting_armor.BulletProcDeflectionPercent, distinct
        # from DeflectionPercent (30% against the bullet damage itself).
        rows = query.answers_for_effect_rows("spirit damage", "Light Eater")
        chances = [r["chance_pct"] for r in rows
                   if r["answer"] == "Plated Armor" and r["predicate"] == "blocks"]
        self.assertIn(50, chances)

    def test_power_surge_graph_preserves_dispel_tier(self):
        # wiki_lookups §1 and hero_gigawatt.3.Upgrades[2].TechResistDebuff.
        edges = query.graph_for("hero", "Seven")["edges"]
        tiers = [e.get("at_tier") for e in edges
                 if e["s"] == "rule:dispel_magic_removes_debuffs"
                 and e["p"] == "confirmed_on" and e["o"] == "ability:seven_power_surge"]
        self.assertEqual(tiers, [3])

    def test_healing_query_returns_conditional_antiheal(self):
        rows = query.answers_for_effect_rows("healing", "Siphon Life")
        self.assertIn(("Healbane", "inferred", "effect:healing_reduction"),
                      {(r["answer"], r["how"], r["via"]) for r in rows})

    def test_expansion_changes_reach_without_resetting_cooldown(self):
        # upgrade_tech_range grants 30% reach. Refresher really resets.
        text = query.interaction("Greater Expansion", "Static Charge").lower()
        self.assertIn("30%", text)
        self.assertNotIn("conditional reset", text)
        self.assertIn("cooldown reset", query.interaction("Refresher", "Static Charge").lower())

    def test_extra_charge_matches_a_charge_scaled_ability(self):
        # hero_hornet.4.Headers.AbilityCharges.Scale.Type is max_charges.
        text = query.interaction("Extra Charge", "Assassinate").lower()
        self.assertNotIn("unknown interaction", text)
        self.assertIn("charge", text)

    def test_percentages_keep_their_units(self):
        # english.json *_postfix for the fields below, plus the card values.
        for source, effect, field, value in (
            ("item:mercurial_magnum", "spirit_damage", "BulletsBonusMagicDamage", 20),
            ("ability:drifter_bloodscent", "weapon_damage", "WeaponDmgPerIsolationKill", 3),
            ("ability:vindicta_assassinate", "weapon_damage", "WeaponDamageBonusPerKill", 6),
            ("ability:graves_essence_theft", "weapon_damage_reduction", "MaxStolenAttackDamage", 25),
        ):
            with self.subTest(source=source, field=field):
                units = [r["q"].get("unit", "") for r in query.applications
                         if r["s"] == source and r["o"] == "effect:" + effect
                         and r["q"].get("magnitude") == value]
                self.assertTrue(any("%" in unit for unit in units), units)


class AbilityNumbersTests(unittest.TestCase):
    """The timing API added in f050058 has its own upgrade arithmetic."""

    def test_static_charge_resist_shortens_only_the_stun(self):
        # hero_gigawatt.2 and wiki_lookups §13.2. The two views must agree.
        result = query.ability_numbers("Static Charge", target_resist_pct=25)
        timers = {p["field"]: p["value"] for p in result["properties"]}
        effects = {r["effect"]: r["duration"]["value"] for r in result["effects"]}
        self.assertAlmostEqual(effects["stun"], .9 * .75)
        self.assertEqual(timers["ShockDelay"], 3.5)
        self.assertEqual(effects["static charge"], timers["ShockDelay"])

    def test_brew_effectiveness_applies_to_burn_and_silence(self):
        result = query.ability_numbers("Baba's Brew", spirit=22, tier=3)
        effects = {r["effect"]: r for r in result["effects"]}
        burn = effects["damage over time"]["magnitude"]["value"]
        silence = effects["silence"]["duration"]["value"]
        with self.subTest(effect="burn"):
            self.assertAlmostEqual(burn, (12 + .13 * 22) * 1.3333, places=3)
        with self.subTest(effect="silence"):
            self.assertAlmostEqual(silence, 2.75 * 1.3333, places=3)

    def test_zero_scale_fields_ignore_modifiers(self):
        # Check the Scale.Value on each ability-cards.json Headers field.
        # Seven is the positive control with a nonzero cooldown coefficient.
        for ability, field, expected in (
            ("Card Trick", "AbilityCooldown", .6),
            ("Lil Helpers", "AbilityCastRange", 45),
            ("Naptime", "AbilityChannelTime", 1.9),
            ("Static Charge", "AbilityCooldown", 42 * .8),
        ):
            with self.subTest(ability=ability, field=field):
                result = query.ability_numbers(ability, cdr_pct=20, range_pct=20, duration_pct=20)
                values = {p["field"]: p["value"] for p in result["properties"]}
                self.assertAlmostEqual(values[field], expected)

    def test_always_active_connection_has_no_negative_timers(self):
        # citadel_ability_tangotether_t3_desc overrides the finite duration.
        result = query.ability_numbers("Kudzu Connection", tier=3, duration_pct=20)
        timers = [p for p in result["properties"] if p["field"] == "AbilityDuration"]
        timers.extend(r["duration"] for r in result["effects"] if r.get("duration"))
        for timer in timers:
            seconds = timer.get("value")
            if seconds is not None:
                self.assertGreaterEqual(seconds, 0)

    def test_counts_and_percentages_are_not_seconds(self):
        for ability, field in (("Assassinate", "AbilityCharges"),
                               ("Afterburn", "BuildUpBulletPercentPerHit")):
            with self.subTest(ability=ability, field=field):
                properties = query.ability_numbers(ability)["properties"]
                for prop in properties:
                    if prop["field"] == field:
                        self.assertNotEqual(prop["unit"], "s")


class CalculatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not DATA.is_dir():
            raise unittest.SkipTest(f"Calculator tests need deadlock-data at {DATA}")
        cls.data = calc.Data(DATA)

    def test_resist_and_shred_stack_separately(self):
        # wiki_lookups §2 worked example.
        self.assertAlmostEqual(calc.resist_vs_shred([.4, .2], [-.25, -.2]), .12)

    def test_tier_three_base_and_scale_have_independent_operators(self):
        # ability-cards.json Upgrades[2][field].Multiply and .Scale.Multiply.
        # Compare the two Spirit totals before and after Extra Spirit.
        for hero, slot, field, base, scale in (
            ("hero_baba", 3, "DamagePerSecond", 12 * 1.3333, .13 * 1.3333),
            ("hero_fencer", 3, "PerfectDamage", 65 + 65, 1.55 * 1.15),
            ("hero_lash", 1, "StompDamagePerMeterPrimary", 5.5 * 2.2, .04 + .04),
            ("hero_gigawatt", 2, "Damage", 35 + 160, .792137),
        ):
            tiers = [0] * 4
            tiers[slot - 1] = 3
            for spirit in (22, 39):
                with self.subTest(hero=hero, field=field, spirit=spirit):
                    ability = calc.abilities(self.data, hero, spirit, 20, tiers, 1)[slot - 1]
                    damage = {r["key"]: r["value"] for r in ability["damage"]}
                    self.assertAlmostEqual(damage[field], base + scale * spirit, places=4)

    def test_health_purchase_cannot_change_either_hotel_guest_hit(self):
        # hero_doorman.4 has two fields with the same display name, Damage. A candidate lists only what it
        # changes: Extra Health moves max health and neither Hotel Guest hit.
        from calc import shop
        st = shop.state(self.data, "hero_doorman", [], 20, (0, 0, 0, 2))
        c = shop.candidate(self.data, st, "Extra Health")
        self.assertIn("max_health", c["panel"])
        self.assertEqual([a for a in c["abilities"] if a[0] == "Hotel Guest"], [])
        # the scenario's compare table (fight model) still runs and still leaves the ability out
        from calc import scenario
        out = StringIO()
        with redirect_stdout(out):
            scenario.print_compare(self.data, "hero_doorman", [], 20, (0, 0, 0, 2), ["Extra Health"], {"A": {}})
        self.assertNotIn("Hotel Guest", out.getvalue())

    def test_passive_health_upgrade_counts_once(self):
        # hero_atlas.3.Upgrades[0].BonusMaxHealth with no vitality investment.
        def health(tier):
            return calc.compute(self.data, "hero_atlas", [], 20, (0, 0, tier, 0))["max_health"]

        for tier in (1, 3):
            with self.subTest(tier=tier):
                self.assertAlmostEqual(health(tier) - health(0), 200)

    def test_duration_and_spirit_grants_are_never_resisted_as_hits(self):
        # These Info fields use Type=tech_damage for display.
        for hero, slot, field in (
            ("hero_ghost", 1, "BloodSpillDuration"),
            ("hero_familiar", 2, "BonusSpiritPower"),
            ("hero_nurse", 1, "SpiritPowerPerLeechStack"),
            ("hero_orion", 4, "BonusTechPowerPerKill"),
            ("hero_yamato", 2, "SpiritBonus"),
        ):
            with self.subTest(hero=hero, field=field):
                ability = calc.abilities(self.data, hero, 22, 20, (3, 3, 3, 3), .6)[slot - 1]
                self.assertNotIn(field, [r["key"] for r in ability["damage"]])

    def test_alchemical_fire_shred_scales_while_applied(self):
        # upgrade_thermal_detonator.BulletArmorReduction at 20% target resist.
        item = self.data.find_item("Alchemical Fire")
        result = calc.compute(self.data, "hero_haze", [item], 20, target_br=20)
        shred = 7 + .055 * result["spirit_power"]
        self.assertAlmostEqual(result["target_bullet_resist"], (20 - shred) / 100)

    def test_selfcheck_accepts_unchanged_source(self):
        with redirect_stdout(StringIO()):
            self.assertTrue(calc.selfcheck(self.data, DATA))

    def test_selfcheck_rejects_dps_drift(self):
        weapon = self.data.heroes["hero_haze"]["Weapon"]
        with patch.dict(weapon, DPS=weapon["DPS"] + 100), redirect_stdout(StringIO()):
            self.assertFalse(calc.selfcheck(self.data, DATA))

    def test_selfcheck_rejects_missing_cards(self):
        for cards, key in ((self.data.acards, "hero_haze"),
                           (self.data.icards, self.data.find_item("Extra Spirit"))):
            with self.subTest(key=key), patch.dict(cards), redirect_stdout(StringIO()):
                del cards[key]
                self.assertFalse(calc.selfcheck(self.data, DATA))
