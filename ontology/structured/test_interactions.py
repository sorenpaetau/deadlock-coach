"""Run with python -m unittest ontology.structured.test_interactions from the repo root."""
from collections import Counter
import json
import unittest

from . import build, query, questions


class InteractionTests(unittest.TestCase):
    def test_competency_questions(self):
        for case in questions.CASES:
            with self.subTest(question=case[0]):
                self.assertEqual(questions.check(case), [])

    def test_links_and_qualifiers(self):
        endpoints = {
            "has_ability": ({"hero"}, "ability"), "upgrades_into": ({"item"}, "item"),
            "scales_with": ({"ability"}, "stat"),
            **{p: ({"ability", "item"}, "effect") for p in ("applies", "removes", "blocks", "reduces")},
        }
        counts = Counter()
        seen = set()
        for r in query.relations:
            s, p, o, q = r["s"], r["p"], r["o"], r["q"]
            subjects, obj = endpoints[p]
            self.assertIn(query.entities[s]["type"], subjects)
            if obj == "stat":
                self.assertTrue(o.startswith("stat:"))
                self.assertNotEqual(q["coefficient"], 0)
            else:
                self.assertEqual(query.entities[o]["type"], obj)
            if p == "has_ability":
                counts[s, q["slot"]] += 1
                self.assertEqual(q["is_ultimate"], q["slot"] == 4)
            if obj == "effect":
                self.assertIn(q["target"], ("self", "ally", "enemy"))
                if s.startswith("ability:"):
                    self.assertIn(q["at_tier"], range(4))
                if "related_ability" in q:
                    self.assertIn(q["related_ability"], query.slots)
            signature = s, p, o, json.dumps(q, sort_keys=True)
            self.assertNotIn(signature, seen)
            seen.add(signature)
        for eid, e in query.entities.items():
            if e["type"] == "hero":
                self.assertEqual([counts[eid, slot] for slot in range(1, 5)], [1] * 4)
            if e["type"] == "item":
                self.assertIn(e["props"]["tier"], range(1, 5))
        self.assertEqual(len({r["id"] for r in query.rules}), len(query.rules))
        for r in query.rules:
            self.assertIn(r["s"], query.entities)
            self.assertIn(r["o_class"]["kind"], ("buff", "debuff", "crowd_control"))
            self.assertNotIn("o", r)

    def test_rules_stay_general(self):
        dispels = [r for r in query.rules + query.relations
                   if r["s"] == "item:dispel_magic" and r["p"] == "removes"]
        self.assertEqual(len(dispels), 1)
        self.assertEqual(dispels[0]["except"], ["from ultimates"])
        self.assertNotIn("Dispel Magic", query.what_answers("damage over time", "Affliction"))
        self.assertNotIn("Indomitable", query.what_answers("stun", "Singularity"))
        self.assertNotIn("innate reduces spirit damage", query.what_answers("spirit damage", "Tankbuster"))

    def test_names_and_ambiguity(self):
        with self.assertRaisesRegex(ValueError, "Specify one"):
            query.ability("Lycan Curse")
        self.assertIn("Silver (Transformed)", query.ability("ability:silver_transformed_lycan_curse"))
        self.assertEqual(query.what_applies("immobilize"), query.what_applies("root"))
        with self.assertRaisesRegex(ValueError, "unknown"):
            query.what_answers("sleep", "Binding Word")

    def test_all_queries_cite_evidence(self):
        lookups = {"hero": [query.hero], "item": [query.item], "ability": [query.ability],
                   "effect": [query.effect, query.what_applies, query.what_answers]}
        for eid, e in query.entities.items():
            for fn in lookups[e["type"]]:
                for line in fn(eid).splitlines():
                    self.assertRegex(line, r"\[(?:file|text|inferred) [^\]]+#[^\]]+\]")

    @unittest.skipUnless(build.DATA.is_dir(), "local game dump required for source checks")
    def test_source_paths(self):
        files = {}
        for row in [*query.entities.values(), *query.relations, *query.rules]:
            self.assertIn(row["tag"], ("file", "text", "inferred"))
            for ref in row["src"].split(" + "):
                filename, path = ref.split("#")
                if filename not in files:
                    files[filename] = json.loads((build.DATA / filename).read_text(encoding="utf-8"))
                node = files[filename]
                for key in path.split("."):
                    node = node[key]
                self.assertIsNotNone(node, ref)


if __name__ == "__main__":
    unittest.main()
