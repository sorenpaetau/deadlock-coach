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
ASSETS = all(os.path.exists(os.path.join(ROOT, "data", "api_assets", f)) for f in ("items.json", "heroes.json"))
needs_assets = unittest.skipUnless(ASSETS, "needs data/api_assets/: run python data_tools/fetch_api_assets.py")


def facts(hero, match=MATCH):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "f.md")
        p = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(ROOT, "data_tools", "match_facts.py"),
                            match, "--hero", hero, "--out", out], capture_output=True, text=True, encoding="utf-8")
        if p.returncode:
            raise AssertionError(p.stderr[-2000:])
        with open(out, encoding="utf-8") as f:
            return f.read()


@needs_assets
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
        # who was dead at that second (all players' death_details)
        self.assertIn("Dead at this moment: own none; enemy Haze (back 17:20).", d3)
        self.assertIn("| -5 s 17:07 | enemy half 100 m, lane 1 | 53% |", d3)
        d4 = self.t.split("**Death 4 at 21:08**")[1].split("**Death 5")[0]
        self.assertIn("21:35 own Walker lane 4", d4)              # team_objective_id 7, team 1, 1295 s
        d6 = self.t.split("**Death 6 at 28:16**")[1].split("**Death 7")[0]
        self.assertIn("Souls lost on death in 25:00-30:00: 2,229.", d6)   # gold_death_loss 2,321 -> 4,550
        self.assertIn("time to kill n/a (no value: the record's `time_to_kill_s` is -1)", d6)
        # non-hero damage in the 27:00-30:00 matrix interval (dealer slot 0, groups) and its lethal part
        self.assertIn("this death only): Lash 286; non-hero units 3,424. Lethal damage: Lash 221; non-hero 1,565.", d6)
        d2 = self.t.split("**Death 2 at 15:42**")[1].split("**Death 3")[0]
        self.assertIn("shared by deaths 2, 3: sums, not per death", d2)
        self.assertIn("Part of the fight at 20:54-21:08 (3 own / 1 enemy dead)", d4)

    def test_fights(self):
        # death_details 1254-1268 s: Holliday, Calico (Lash), Celeste (Shiv); Haze (Celeste)
        self.assertIn("- **20:54-21:08** fight, 3 own / 1 enemy dead", self.t)
        self.assertIn("own Holliday 20:54 by Lash, Calico 21:04 by Lash, Celeste (focus) 21:08 by Shiv; enemy Haze 21:02 "
                      "by Celeste.", self.t)
        # 2055 s: Celeste, Dynamo, Holliday killed by Lash, death_pos within 0.9 m
        self.assertIn("[same spot] 3 own deaths at 34:15, within 0 s and 1 m, killer Lash x3", self.t)
        # deaths 1200-1499 s: 7 own, 1 enemy
        self.assertIn("| 20:00-25:00 | 7 | 1 |", self.t)

    def test_purchase_times_pings_nonhero(self):
        self.assertIn("22:08 Spirit Burn", self.t.split("- Solomon (final net worth")[1].split("\n")[0])  # 1328 s
        self.assertIn("Victor 77", self.t.split("Map pings")[1].split("\n")[0])
        self.assertIn("and 16,219 from non-hero units", self.t)     # dealer slot 0, stat_type 0 groups, to slot 7
        self.assertIn("**immunity** Metal Skin 23:34", self.t)      # bought 1414 s

    def test_unspent_and_imbue(self):
        self.assertIn("20:00 4,233", self.t)                       # 16,233 - 12,000 of items held
        self.assertIn("| Mystic Expansion | spirit | T1 | 800 | Radiant Daggers (ability 3) |", self.t)
        self.assertIn('"imbue": ["Mystic Expansion:3"]', self.t)
        # before an upgrade its component is still held: net worth 21:24 = 16,233 + (18,601-16,233)... interpolated
        # 17,254; held 12,000 (incl. Mystic Burst) -> 5,254 (a first version printed 6,054, the component's 800 counted spent)
        self.assertIn("| 21:24 | Tankbuster | spirit | T3 | 3,200 |  | 5,254 |", self.t)
        # Extra Charge bought and upgraded into Rapid Recharge in the same second: paid for once
        self.assertIn("| 9:33 | Rapid Recharge | spirit | T3 | 3,200 |  | 3,367 |", self.t)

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
        self.assertTrue(any("pickups" in b for b in focus))
        self.assertNotIn("does not take", self.t)
        # enemy tool lines: one per enemy per snapshot, turned into what_answers / ability_numbers arguments
        sec = self.t.split("### Enemy builds for the tools")[1].split("### Purchase times")[0]
        answers, holders = [], []
        for hero, body in re.findall(r"\*\*([^*]+)\*\* \(abilities:.*?\n\n((?:- .*\n)+)", sec):
            for ln in body.splitlines():
                m = re.match(r"- [\d:]+: souls (\d+); tiers (\[[^]]*\]); items (\[[^]]*\])(?:; imbue (\[[^]]*\]))?"
                             r"(?:; pickups (\{[^}]*\}))?; measured at [\d:]+: SP (\w+)", ln)
                self.assertTrue(m, ln)
                souls, tiers, items, imb, pk, sp = m.groups()
                a = {"hero": hero, "hero_items": json.loads(items), "hero_souls": int(souls), "ability_tiers": json.loads(tiers)}
                if not imb and sp != "None":
                    a["spirit_power"] = int(sp)
                h = {"holder_hero": hero, "holder_items": json.loads(items), "holder_souls": int(souls)}
                if imb: h["holder_imbue"] = json.loads(imb)
                if pk: h["holder_pickups"] = json.loads(pk)
                answers.append(a); holders.append(h)
        self.assertEqual(len(answers), 24)                          # 6 enemies x 4 times
        self.assertTrue(any("holder_pickups" in h for h in holders))
        for b in focus[:3] + [{**focus[-1], **target[-1]}]:
            r = CT.run_tool("calculator", b)
            self.assertFalse(r["is_error"], r["content"][:300])
        for b in answers[:2]:
            r = CT.run_tool("what_answers", b)
            self.assertFalse(r["is_error"], r["content"][:300])
        sys.path.insert(0, os.path.join(ROOT, "ontology", "structured"))
        for b in [h for h in holders if h["holder_hero"] in ("Lash", "Victor")][:3]:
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
        self.assertIn("# Match 154070738, hero Lash: match facts", t)
        self.assertIn("## Lash: deaths in context", t)


@needs_assets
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
        # killer_pos 5.5 m from death_pos; a first version printed "enemies none" within 30 m
        self.assertIn("Killer 6 m from the death point", d5)
        self.assertIn("| +0 s 22:04 | own half 81 m, lane 4 | 9% | Victor 64 m, Holliday 90 m | Drifter 2 m, Rem 7 m,", d5)
        d6 = self.t.split("**Death 6 at 25:57**")[1].split("**Death 7")[0]
        self.assertRegex(d6, r"\| \+0 s 25:57 \|.*\| Drifter 1 m")

    def test_resist_source_flagged(self):
        # 1,091 prevented by bullet resist at 18-21 with only a 1% pickup held; Haze: 1,078 prevented, 1,849 taken
        self.assertIn("18:00-21:00 1,091 of 4,068 aimed (27%; known 1%: pickups 1) [above known; booked against Haze "
                      "1,078 of 2,927 (37%)]", self.t)
        # melee: bullet resist counts (Metal Skin 12 + pickup 1 -> 13%), so 16% is not flagged
        self.assertIn("21:00-24:00 244 of 1,541 aimed (16%; known 13%: Metal Skin (bullet) 12, bullet pickups 1);", self.t)
        self.assertIn("and 7,712 from non-hero units", self.t)      # dealer slot 0 groups to slot 11


class ReviewRequestTests(unittest.TestCase):
    """coach/review.py's assembly: the live opinion block reframed, enemy cards cut to the kit (test-3 gap reports)."""
    def test_opinion_reframed_and_cards_cut(self):
        sys.path.insert(0, ROOT)
        from coach import review as RV
        op, missed = RV.review_opinion(RV.LV.opinion_layer()[0])
        self.assertEqual(missed, [])
        self.assertNotIn("the read shows", op)
        self.assertIn("The match record shows positions each second", op)
        cards = ("=== Enemies ===\nEach enemy: the structured card x\n\"debuff set\" = y\n=== Lash (enemy) ===\n"
                 "Lash · HP 740, stamina 3, move 7.2m/s; damage profile hybrid (z)\n"
                 "  T2 slow → enemy 40% 3s | answers: Unstoppable blocks; debuff set\n")
        out = RV.trim_enemy_cards(cards)
        self.assertNotIn("answers:", out)
        self.assertNotIn("debuff set", out)
        self.assertIn("Lash · HP 740, stamina 3, move 7.2m/s\n", out)
        self.assertIn("  T2 slow → enemy 40% 3s", out)


if __name__ == "__main__":
    unittest.main()
