"""Checks of data_tools/match_facts.py against numbers read by hand from the raw records of matches 154070738 and
153174882 (data/matches/*.json, gitignored: the tests skip when they are not local). Run:

    python -X utf8 -m unittest eval.test_match_facts
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MATCH = os.path.join(ROOT, "data", "matches", "154070738.json")
MATCH2 = os.path.join(ROOT, "data", "matches", "153174882.json")


def facts(hero, match=MATCH):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "f.md")
        p = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(ROOT, "data_tools", "match_facts.py"),
                            match, "--hero", hero, "--out", out], capture_output=True, text=True, encoding="utf-8")
        if p.returncode:
            raise AssertionError(p.stderr[-2000:])
        with open(out, encoding="utf-8") as f:
            return f.read()


@unittest.skipUnless(os.path.exists(MATCH), "match 154070738 record not local (data/ is gitignored)")
class MatchFactsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = facts("Celeste")

    def test_team_net_worth_and_rank(self):
        # raw: sum of stats[].net_worth at 1200 s per team; Celeste 6th of her team at 20:00
        self.assertIn("| 20:00 | 103,148 | 102,039 | +1,109 | 16,233 | 6 | 9 | 22 |", self.t)
        self.assertIn("the enemy team took the lead between 20:00 (+1,109) and 25:00 (-15,735)", self.t)

    def test_deaths_in_context(self):
        # death_duration_s 40+43+32+42+48+64+71+74+76+79 = 569 s
        self.assertIn("was dead for 9:29 in all", self.t)
        self.assertIn("**Death 3 at 17:12**", self.t)
        d3 = self.t.split("**Death 3 at 17:12**")[1].split("**Death 4")[0]
        # who was dead and who died in the 90 s before (all players' death_details)
        self.assertIn("Dead at this moment: own none; enemy Haze (back 17:20).", d3)
        self.assertIn("Hero deaths in the 90 s before: own Calico 16:27 (by Shiv); enemy Victor 16:29 (by Holliday), "
                      "Haze 16:34 (by Vindicta).", d3)
        self.assertIn("| -5 s 17:07 | enemy half 100 m, lane 1 | 53% |", d3)
        d4 = self.t.split("**Death 4 at 21:08**")[1].split("**Death 5")[0]
        self.assertIn("21:35 own Walker lane 4", d4)              # team_objective_id 7, team 1, 1295 s
        d6 = self.t.split("**Death 6 at 28:16**")[1].split("**Death 7")[0]
        self.assertIn("Souls lost on death in 25:00-30:00: 2,229.", d6)   # gold_death_loss 2,321 -> 4,550
        self.assertIn("time to kill n/a (no value: the record's `time_to_kill_s` is -1)", d6)

    def test_unspent_and_imbue(self):
        self.assertIn("20:00 4,233", self.t)                       # 16,233 - 12,000 of items held
        self.assertIn("| Mystic Expansion | spirit | T1 | 800 | Radiant Daggers (ability 3) |", self.t)
        self.assertIn('"imbue": ["Mystic Expansion:3"]', self.t)
        # before an upgrade its component is still held: net worth 21:24 = 16,233 + (18,601-16,233)... interpolated
        # 17,254; held 12,000 (incl. Mystic Burst) -> 5,254 (round 1 printed 6,054, the component's 800 counted spent)
        self.assertIn("| 21:24 | Tankbuster | spirit | T3 | 3,200 |  | 5,254 |", self.t)
        # Extra Charge bought and upgraded into Rapid Recharge in the same second: paid for once
        self.assertIn("| 9:33 | Rapid Recharge | spirit | T3 | 3,200 |  | 3,367 |", self.t)

    def test_damage_type_by_phase(self):
        # 21:00-24:00: Bullet group 54% of the damage Celeste took (the coach test's own figure)
        self.assertRegex(self.t, r"\| 21:00-24:00 \| 3,578 \| 54% \|")

    def test_build_json_runs_in_the_calculator(self):
        sys.path.insert(0, ROOT)
        from coach import tools as CT
        blobs = [json.loads(m) for m in re.findall(r"`(\{\"(?:hero|target_hero|holder_hero)\".*?\})`", self.t)]
        focus = [b for b in blobs if "hero" in b and "hero_items" not in b]
        target = [b for b in blobs if "target_hero" in b]
        answers = [b for b in blobs if "hero_items" in b]          # what_answers arguments
        holders = [b for b in blobs if "holder_hero" in b]         # ability_numbers holder arguments
        self.assertGreater(len(focus), 5)
        self.assertGreater(len(target), 5)
        self.assertEqual(len(answers), 12)
        self.assertEqual(len(holders), 12)
        # pickups go in as the calculator's keys; an imbued enemy's measured tech_power is not passed as spirit_power
        self.assertTrue(any("pickups" in b for b in focus))
        self.assertTrue(any("holder_pickups" in b for b in holders))
        for a, h in zip(answers, holders):
            self.assertEqual("spirit_power" in a, "holder_imbue" not in h, (a, h))
        self.assertNotIn("does not take", self.t)
        for b in focus[:3] + [{**focus[-1], **target[-1]}]:
            r = CT.run_tool("calculator", b)
            self.assertFalse(r["is_error"], r["content"][:300])
        for b in answers[:2]:
            r = CT.run_tool("what_answers", b)
            self.assertFalse(r["is_error"], r["content"][:300])
        sys.path.insert(0, os.path.join(ROOT, "ontology", "structured"))
        for b in holders[:2]:
            ab = {"Lash": "Ground Strike", "Victor": "Pain Battery", "Paige": "Conjured Fortress", "Shiv": "Serrated Knives",
                  "Haze": "Sleep Dagger", "Graves": "Grasping Hands"}.get(b["holder_hero"])
            if ab:
                r = CT.run_tool("ability_numbers", {"name": ab, "tier": 1, **b})
                self.assertFalse(r["is_error"], r["content"][:300])

    def test_aimed_damage(self):
        # Haze -> Celeste: taken 4,589 (stat_type 0 groups, target slot 7); prevented 8,951 (stat_type 7, dealer 7,
        # target Haze: Immunity 6,609 + BulletResist 1,425 + Barrier 891 + SpiritResist 26); aimed = the sum
        self.assertIn("| Haze | 4,589 | 8,951 | 13,540 |", self.t)

    def test_other_hero_runs(self):
        t = facts("Lash")
        self.assertIn("# Match 154070738: facts for Lash", t)
        self.assertIn("## Lash: deaths in context", t)


@unittest.skipUnless(os.path.exists(MATCH2), "match 153174882 record not local (data/ is gitignored)")
class MatchFacts2Tests(unittest.TestCase):
    """Match 153174882: Rem's and Drifter's position tracks are longer than the match and drift (gap report test 2)."""
    @classmethod
    def setUpClass(cls):
        cls.t = facts("Celeste", MATCH2)

    def test_kill_matrix(self):
        # killer_player_slot over all death_details: Haze 17 kills = Infernus 5, Paige 2, Victor 2, Calico 2,
        # Celeste 2, Holliday 4
        self.assertIn("| Haze | 5 (1/2/0/2) | 2 (0/1/0/1) | 2 (0/1/0/1) | 2 (0/0/1/1) | 2 (0/0/1/1) | 4 (0/2/2/0) | 17 |",
                      self.t)

    def test_track_alignment(self):
        # Rem's path has 2045 samples for a 2008 s match: +36 at the end
        self.assertRegex(self.t, r"\| Rem \| 2045 \| \+36 \| 5 of 5 \|")
        d5 = self.t.split("**Death 5 at 22:04**")[1].split("**Death 6")[0]
        # killer_pos 5.5 m from death_pos; round 1 printed "enemies none" within 30 m
        self.assertIn("Killer 6 m from the death point", d5)
        self.assertIn("| +0 s 22:04 | own half 81 m, lane 4 | 9% | Victor 64 m, Holliday 90 m | Drifter 2 m, Rem 7 m,", d5)
        d6 = self.t.split("**Death 6 at 25:57**")[1].split("**Death 7")[0]
        self.assertRegex(d6, r"\| \+0 s 25:57 \|.*\| Drifter 1 m")

    def test_resist_source_flagged(self):
        # 1,091 prevented by bullet resist at 18-21 with only a 1% pickup held
        self.assertIn("18:00-21:00 1,091 of 4,068 aimed (27%; known: pickups +1%; more than the known sources", self.t)


if __name__ == "__main__":
    unittest.main()
