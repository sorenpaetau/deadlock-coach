"""Run with python -m unittest ontology.structured.test_interactions from the repo root."""
from collections import Counter
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from . import build, query, questions

WIKI_ENDPOINTS = {"applies": "effect", "ignores": "effect", "triggered_by": "effect", "not_triggered_by": "effect",
                  "blocks": "ability item effect", "does_not_block": "ability item effect",
                  "stacks_with": "item ability", "removes": "ability item effect", "reduces": "ability item effect"}


def _lines(text, *needles):
    return [line for line in text.splitlines() if all(n in line for n in needles)]


class InteractionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        query.load()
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
            if r["tag"] == "wiki":
                self.assertIn(query.entities[s]["type"], ("ability", "item"))
                self.assertIn(query.entities[o]["type"], WIKI_ENDPOINTS[p].split())
                self.assertTrue(r["src"].startswith("deadlock.wiki/"))
                self.assertTrue(q.get("note"))
                continue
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
            self.assertTrue(set(r["o_class"]["covers"]) <= set(build.KINDS))
            self.assertTrue(r["q"].get("scope"), r["id"])
            self.assertNotIn("o", r)
            for entry in r["confirmed"] + r["exceptions"]:
                self.assertEqual(entry["tag"], "wiki")
                self.assertTrue(entry["src"].startswith("deadlock.wiki/"))
                self.assertTrue("o" in entry or "scope" in entry)
                if "o" in entry:
                    self.assertIn(entry["o"], query.entities)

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
                    self.assertRegex(line, r"\[(?:file|text|inferred|wiki) [^\]]+#[^\]]+\]")

    @unittest.skipUnless(build.DATA.is_dir(), "local game dump required for source checks")
    def test_source_paths(self):
        files = {}
        rows = [*query.entities.values(), *query.relations, *query.rules]
        rows += [u for e in query.entities.values() for u in e.get("upgrades", [])]
        rows += [entry for r in query.rules for entry in r["confirmed"] + r["exceptions"]]
        for row in rows:
            self.assertIn(row.get("tag", "file"), ("file", "text", "inferred", "wiki"))
            for ref in row["src"].split(" + "):
                if ref.startswith("deadlock.wiki/"):
                    continue
                filename, path = ref.split("#")
                if filename not in files:
                    files[filename] = json.loads((build.DATA / filename).read_text(encoding="utf-8"))
                node = files[filename]
                for key in path.split("."):
                    node = node[int(key)] if isinstance(node, list) else node[key]
                self.assertIsNotNone(node, ref)

    # Fix 1: each broad cleanse's scope follows its own text.
    def test_cleanse_scopes(self):
        silence = query.what_answers("silence", "Binding Word")
        root = query.what_answers("root", "Entangling Thorns")
        stun = query.what_answers("stun", "Static Charge")
        # Divine Barrier and Cheat Death: "all non-stun debuffs" covers silence and root, not stun.
        for name in ("Divine Barrier", "Cheat Death"):
            self.assertTrue(_lines(silence, name, "removes"), name)
            self.assertTrue(_lines(root, name, "removes"), name)
            self.assertFalse(_lines(stun, name, "removes"), name)
        # Non-ultimate ability cleanses cover crowd control from non-ultimates (ultimates: next test).
        for name in ("Smoke Bomb T3", "Frozen Shelter T3", "The Cube T3", "Wretched Vapors T3"):
            self.assertTrue(_lines(silence, name, "removes"), name)
            self.assertTrue(_lines(stun, name, "removes"), name)
        # Kingside Knight: "Remove all debuffs" has no ultimate exception.
        self.assertTrue(_lines(silence, "Kingside Knight T3", "removes all debuffs"))
        # Debuff-resist rules cover crowd control too.
        self.assertTrue(_lines(stun, "Debuff Reducer", "reduces"))
        self.assertTrue(_lines(stun, "Infernal Resilience T3", "reduces"))
        # Displacement already happened: no removal rule answers a knockup.
        knockup = list(query._answers("effect:knockup", "ability:billy_rising_ram"))
        self.assertTrue(knockup)
        self.assertFalse([r["id"] for _, r, _ in knockup if r["p"] == "removes"])
        # Unstoppable's suppression covers what its named list does not (slow).
        self.assertTrue(_lines(query.what_answers("slow", "Scrap Grenade"), "Unstoppable active blocks slow"))

    def test_cleanse_vs_ultimates(self):
        name = next(r["s"] for r in query.relations if r["p"] == "applies" and r["o"] == "effect:stun"
                    and query.slots.get(r["s"], {}).get("q", {}).get("is_ultimate"))
        text = query.what_answers("stun", name)
        self.assertFalse(_lines(text, "Smoke Bomb T3"))
        self.assertFalse(_lines(text, "Dispel Magic", "by rule"))
        self.assertTrue(_lines(text, "Kingside Knight T3", "by rule"))
        self.assertTrue(_lines(text, "Shocking Reanimation", "confirmed (wiki)"))

    # Fix 2: wiki confirmations and exceptions, and the mode each answer rests on.
    def test_wiki_facts(self):
        self.assertIn("confirmed (wiki)", query.interaction("Dispel Magic", "Static Charge"))
        knock = query.what_answers("stun", "Knockdown")
        self.assertTrue(_lines(knock, "not removed (wiki)", "Dispel Magic"))
        dispel = next(r for r in query.rules if r["id"] == "rule:dispel_magic_removes_debuffs")
        owner = {r["o"]: r["s"] for r in query.relations if r["p"] == "has_ability"}
        heroes = {owner[e["o"]] for e in dispel["confirmed"] if e.get("o", "").startswith("ability:")}
        self.assertEqual(len(heroes), 44)
        self.assertTrue(any(e.get("at_tier") == 3 and e["o"] == "ability:drifter_rend" for e in dispel["confirmed"]))
        # A rule without a confirmation answers "by rule"; a matching tier gate matters.
        self.assertTrue(_lines(query.what_answers("slow", "Scrap Grenade"), "by rule", "Divine Barrier"))
        self.assertTrue(_lines(query.what_answers("silence", "Binding Word"), "confirmed (wiki)", "Dispel Magic"))
        metal = query.interaction("Metal Skin", "Fixation")
        self.assertIn("gets through (wiki)", metal)
        self.assertIn("confirmed (wiki)", metal)
        self.assertIn("healing reduction on self", query.item("Cheat Death"))
        self.assertTrue(_lines(query.item("Cheat Death"), "[wiki Healing#"))
        rows = json.loads(build.WIKI.read_text(encoding="utf-8"))["rows"]
        self.assertTrue(all(len(r.get("note", "")) <= 120 for r in rows))

    # Fix 3: Unstoppable.
    def test_unstoppable(self):
        card = query.item("Unstoppable")
        self.assertIn("blocks negative status effects", card)
        self.assertIn("active blocks slow on self", card)
        self.assertIn("SlowImmune", card)

    # Fix 4: effects named as missing in COMPARISON.md.
    def test_missing_effects(self):
        self.assertIn("applies spirit damage on enemy 15 damage", query.ability("Light Eater"))
        self.assertIn("damage resist on self 30%", query.ability("Naptime"))
        self.assertIn("max health on self", query.item("Siphon Bullets"))
        self.assertIn("spirit resist on self 15%", query.item("Spirit Shielding"))
        self.assertIn("damage resist on ally 15%", query.ability("Rule, Ratannia!"))
        self.assertIn("T1 applies spirit damage on enemy 40", query.ability("Fixation"))

    # Fix 5: self and ally buffs carry a target and the known losses are back.
    def test_self_and_ally_buffs(self):
        effects = [r for r in query.relations if r["o"].startswith("effect:") and r["tag"] != "wiki"]
        self.assertTrue(all(r["q"]["target"] in ("self", "ally", "enemy") for r in effects))
        self.assertGreater(sum(r["q"]["target"] in ("self", "ally") for r in effects), 400)
        self.assertIn("spirit damage amp on self 6%", query.ability("Radiant Daggers"))
        self.assertIn("weapon damage on ally", query.ability("Time Wall"))

    # Fix 6: upgrade tiers on the cards.
    def test_upgrade_lines(self):
        card = query.hero_card("Haze")
        for tier in (1, 2, 3):
            self.assertIn(f"T{tier} upgrade:", card)
        self.assertEqual(len(_lines(query.ability("Radiant Daggers"), "upgrade:")), 3)
        self.assertIn("Upgrades.1", query.ability("Radiant Daggers"))

    # Fix 7: the interface for the next agents.
    def test_interface(self):
        for name in ("Haze", "Warden", "Bebop", "Drifter", "Rem", "Rat King", "Celeste", "Seven"):
            compact = query.hero_card(name, compact=True)
            self.assertLessEqual(len(compact), 1200, name)
            self.assertNotRegex(compact, r"\[(?:file|text|inferred|wiki) ")
            self.assertNotIn("ability:", compact)
        self.assertNotIn("[file", query.item_card("Dispel Magic", compact=True))
        team = query.team_cards(["Haze", "Warden"])
        self.assertIn("Haze", team)
        self.assertIn("Warden", team)
        rows = query.effects_table()
        self.assertEqual(rows, query.effects_table())
        keys = ("effect", "source", "ability", "target", "magnitude", "duration", "tier", "tag", "src")
        self.assertTrue(all(set(keys) <= set(row) for row in rows))
        self.assertTrue(any(r["source"] == "Celeste" and r["effect"] == "spirit damage amp" for r in rows))
        answers = query.answers_for_hero("Seven")
        self.assertIn("confirmed (wiki)", answers)
        self.assertIn("by rule", answers)
        self.assertIn("static charge", answers)
        self.assertEqual(query.answers_for_effect("sleep"), query.what_answers("sleep"))
        for kind, args in (("hero", ("Seven",)), ("item", ("Dispel Magic",)), ("matchup", ("Seven", "Haze"))):
            graph = query.graph_for(kind, *args)
            self.assertTrue(graph["nodes"] and graph["edges"])
            ids = {n["id"] for n in graph["nodes"]}
            for edge in graph["edges"]:
                self.assertTrue(edge["tag"] and edge["src"], edge)
                self.assertIn(edge["s"], ids)
                self.assertIn(edge["o"], ids)
            rule_nodes = [n for n in graph["nodes"] if n["id"] == "rule:dispel_magic_removes_debuffs"]
            self.assertLessEqual(len(rule_nodes), 1)
            rule_edges = [e for e in graph["edges"] if e["o"] == "rule:dispel_magic_removes_debuffs"]
            self.assertLessEqual(sum(e["p"] == "has_rule" for e in rule_edges), 1)
        item = query.graph_for("item", "Dispel Magic")
        self.assertEqual(sum(e["p"] == "has_rule" for e in item["edges"]), 1)

    # Fix 8: an alternative output folder, and determinism.
    def test_build_out_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            outs = [Path(tmp, "a"), Path(tmp, "b")]
            for out in outs:
                subprocess.run([sys.executable, str(build.HERE / "build.py"), "--out", str(out)],
                               check=True, capture_output=True)
            for name in ("entities.json", "relations.json", "rules.json"):
                self.assertEqual((outs[0] / name).read_bytes(), (outs[1] / name).read_bytes(), name)
                self.assertEqual((outs[0] / name).read_bytes(), (build.HERE / name).read_bytes(), name)
        query.load()


if __name__ == "__main__":
    unittest.main()
