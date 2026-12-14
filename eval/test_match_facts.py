"""Checks of data_tools/match_facts.py against numbers read by hand from the raw record of match 154070738
(data/matches/154070738.json, gitignored: the tests skip when it is not local). Run:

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


def facts(hero):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "f.md")
        p = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(ROOT, "data_tools", "match_facts.py"),
                            MATCH, "--hero", hero, "--out", out], capture_output=True, text=True, encoding="utf-8")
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
        self.assertIn("Other deaths within 20 s: own none; enemy none.", d3)
        d4 = self.t.split("**Death 4 at 21:08**")[1].split("**Death 5")[0]
        self.assertIn("21:35 own Walker lane 4", d4)              # team_objective_id 7, team 1, 1295 s
        d6 = self.t.split("**Death 6 at 28:16**")[1].split("**Death 7")[0]
        self.assertIn("Souls lost on death in 25:00-30:00: 2,229.", d6)   # gold_death_loss 2,321 -> 4,550

    def test_unspent_and_imbue(self):
        self.assertIn("20:00 4,233", self.t)                       # 16,233 - 12,000 of items held
        self.assertIn("| Mystic Expansion | spirit | T1 | 800 | Radiant Daggers (ability 3) |", self.t)
        self.assertIn('"imbue": ["Mystic Expansion:3"]', self.t)

    def test_damage_type_by_phase(self):
        # 21:00-24:00: Bullet group 54% of the damage Celeste took (the coach test's own figure)
        self.assertRegex(self.t, r"\| 21:00-24:00 \| 3,578 \| 54% \|")

    def test_build_json_runs_in_the_calculator(self):
        sys.path.insert(0, ROOT)
        from coach import tools as CT
        blobs = [json.loads(m) for m in re.findall(r"`(\{\"(?:hero|target_hero)\".*?\})`", self.t)]
        focus = [b for b in blobs if "hero" in b]
        target = [b for b in blobs if "target_hero" in b]
        self.assertGreater(len(focus), 5)
        self.assertGreater(len(target), 5)
        for b in focus[:3] + [{**focus[-1], **target[-1]}]:
            r = CT.run_tool("calculator", b)
            self.assertFalse(r["is_error"], r["content"][:300])

    def test_other_hero_runs(self):
        t = facts("Lash")
        self.assertIn("# Match 154070738: facts for Lash", t)
        self.assertIn("## Lash: deaths in context", t)


if __name__ == "__main__":
    unittest.main()
