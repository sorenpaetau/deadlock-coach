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
        self.assertIn("applies spirit damage on enemy 15 (+0.34/SP) damage", query.ability("Light Eater"))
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
            # 1200 before the ability summaries; each of the four adds at most build.SUMMARY_CAP + 3; and 400
            # for the trigger or limit each effect line now keeps (2026-12-13, after the Codex audit: the wall
            # for Shoulder Charge's stun, Infernus-only for Napalm). Rem 1964, Nurse Harrow 2220 at the time.
            self.assertLessEqual(len(compact), 1200 + 4 * (build.SUMMARY_CAP + 3) + 400, name)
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

    # Gap 1: a wiki row naming an ability is scoped to the effect it is about.
    def test_wiki_effect_scope(self):
        rows = json.loads(build.WIKI.read_text(encoding="utf-8"))["rows"]
        scoped = [r for r in rows if "effect" in r and not r.get("exception")]
        self.assertGreaterEqual(len(scoped), 10)
        applied = {(r["s"], r["o"]) for r in query.applications}
        for r in scoped:
            if not r["o"].startswith("effect:"):
                self.assertIn((r["o"], r["effect"]), applied, r)
        slow = query.answers_for_effect_rows("slow", "Fixation")
        self.assertFalse([r for r in slow if r["answer"] == "Metal Skin"])
        spirit = query.answers_for_effect_rows("spirit damage", "Fixation")
        self.assertEqual([r["how"] for r in spirit if r["answer"] == "Metal Skin"], ["gets through (wiki)"])
        haze = [r for r in query.answers_for_hero_rows("Haze") if r["ability"] == "Fixation"]
        metal = [r for r in haze if r["answer"] == "Metal Skin"]
        self.assertEqual(len(metal), 1)
        self.assertEqual((metal[0]["predicate"], metal[0]["how"]), ("blocks", "confirmed (wiki)"))
        self.assertIn("bullet damage", metal[0]["note"])
        self.assertIn("gets through (wiki): stacks still build", metal[0]["note"])
        text = query.answers_for_hero("Haze")
        self.assertEqual(len(_lines(text, "Metal Skin", "gets through")), 1)
        self.assertFalse(_lines(text, "Metal Skin does_not_block"))
        # Rule confirmations scoped to one effect: Unstoppable is confirmed on Afterburn's T2 reduction only.
        burn = query.answers_for_effect_rows("damage over time", "Afterburn")
        self.assertTrue([r for r in burn if r["answer"] == "Unstoppable" and r["how"] == "by rule"])
        reduction = query.answers_for_effect_rows("spirit damage reduction", "Afterburn")
        self.assertTrue([r for r in reduction if r["answer"] == "Unstoppable" and r["how"] == "confirmed (wiki)"])

    # Gap 2: reducers joined, caster-side amps covered, every item defense answers its effect.
    def test_answers_complete(self):
        for r in query.defenses:
            if r["s"].startswith("item:"):
                rows = query.answers_for_effect_rows(r["o"])
                self.assertTrue([x for x in rows if x["answer_id"] == r["s"] and x["predicate"] == r["p"]], r)
        slows = 0
        for hid in [e for e, x in query.entities.items() if x["type"] == "hero"]:
            groups = {}
            for row in query.answers_for_hero_rows(hid):
                groups.setdefault(row["fact_n"], []).append(row)
            for group in groups.values():
                names = {r["answer"] for r in group}
                self.assertTrue(names - {None} or group[0]["how"] == query.NO_SHOP)
                if group[0]["fact_effect_id"] == "effect:slow":
                    slows += 1
                    self.assertIn("Juggernaut", names, group[0]["fact"])
                    self.assertNotIn("Indomitable", names)  # its text lists no slow
                if group[0]["fact_effect_id"] == "effect:healing_reduction":
                    self.assertIn("Leech", names, group[0]["fact"])
        self.assertGreater(slows, 50)
        drifter = [r for r in query.answers_for_hero_rows("Drifter") if r["ability"] == "Bloodscent"]
        self.assertTrue(drifter)
        killing = [r for r in query.answers_for_hero_rows("Shiv") if r["ability"] == "Killing Blow"
                   and r["fact_effect"] == "outgoing damage amp"]
        self.assertEqual([r["how"] for r in killing], [query.NO_SHOP])
        self.assertIn("no shop answer", query.answers_for_hero("Shiv"))

    # Gap 3: magnitudes and durations named by a game field.
    def test_effect_fields(self):
        slow = next(r for r in query.applications if r["s"] == "ability:graves_borrowed_decree"
                    and r["o"] == "effect:slow")
        self.assertEqual((slow["q"]["magnitude"], slow["q"]["duration_s"]), (64, 1.25))
        self.assertIn("SlowPercent", slow["src"])
        self.assertIn("SlowDuration", slow["src"])
        fills = {("ability:drifter_stalker_s_mark", "effect:healing_reduction"),
                 ("ability:rat_king_rat_swarm", "effect:damage_over_time"),
                 ("ability:kelvin_frost_grenade", "effect:stamina_regen_lock"),
                 ("item:spirit_rend", "effect:spirit_resist_shred")}
        for s, o in fills:
            rows = [r for r in query.applications if r["s"] == s and r["o"] == o]
            self.assertTrue(rows and all("duration_s" in r["q"] for r in rows), (s, o))

    # Gap 4: a plain-language line per ability and per item with an active.
    def test_summaries(self):
        for eid, e in query.entities.items():
            if e["type"] == "ability" or e["type"] == "item" and e["props"]["activation"] != "Passive":
                s = e.get("summary")
                self.assertTrue(s and s["text"], eid)
                self.assertEqual(s["tag"], "text")
                self.assertTrue(s["src"].startswith("localizations/english.json#"), eid)
                self.assertLessEqual(len(s["text"]), build.SUMMARY_CAP, eid)
                self.assertNotRegex(s["text"], r"[<>{}]", eid)
            elif e["type"] == "item":
                self.assertNotIn("summary", e, eid)
        self.assertIn("invisible", query.entities["ability:haze_smoke_bomb"]["summary"]["text"])
        self.assertIn("escape time", query.entities["ability:warden_binding_word"]["summary"]["text"])
        card = query.hero_card("Haze", compact=True)
        self.assertTrue(_lines(card, "Smoke Bomb", "invisible"))
        self.assertIn("immune to bullets", query.item_card("Metal Skin", compact=True))

    # Gap 5: the public rows API returns data; the text functions render it.
    def test_rows_api(self):
        rows = query.answers_for_effect_rows("stun", "Static Charge")
        self.assertTrue(rows)
        for row in rows:
            self.assertEqual(set(query.ROW_KEYS) <= set(row), True)
            self.assertIn(row["answer_kind"], ("item", "ability"))
            self.assertIn(row["how"], query.MODES)
        json.dumps(rows)
        text = query.answers_for_effect("stun", "Static Charge").splitlines()
        self.assertEqual(text[-len(rows):], [r["text"] for r in rows])
        hero = query.answers_for_hero_rows("Seven")
        json.dumps(hero)
        self.assertTrue(all({"fact", "fact_n", "ability_id", "group"} <= set(r) for r in hero))
        text = query.answers_for_hero("Seven").split("\nDamage the kit deals")[0]
        heads = [ln for ln in text.splitlines()[1:] if not ln.startswith((" ", "CHANNEL "))]
        self.assertEqual(len(heads), len({r["fact_n"] for r in hero}))

    # Gap 6: hero graphs hold their answers; node kinds, item slots, effect sides, rule tiers.
    def test_graph_fields(self):
        g = query.graph_for("hero", "Haze")
        ids = {n["id"]: n for n in g["nodes"]}
        self.assertIn("item:metal_skin", ids)
        self.assertIn("item:juggernaut", ids)
        for n in g["nodes"]:
            self.assertIn(n["kind"], ("hero", "ability", "item", "effect", "rule"))
            self.assertIn("label", n)
            if n["kind"] == "item":
                self.assertIn(n["slot"], ("weapon", "vitality", "spirit"))
            if n["kind"] == "effect":
                self.assertTrue(set(n["target_side"]) <= {"enemy", "own", "defended"})
        self.assertEqual(ids["effect:slow"]["target_side"], ["defended", "enemy"])
        smoke = [e for e in g["edges"] if e["p"] == "has_rule" and e["o"] == "rule:smoke_bomb_removes_debuffs"]
        self.assertEqual([e["at_tier"] for e in smoke], [3])
        m = query.graph_for("matchup", "Haze", "Warden")
        self.assertTrue({n["id"] for n in g["nodes"]} <= {n["id"] for n in m["nodes"]})

    # Timers (2026-12-13): values checked by hand against the tooltip text in english.json.
    def _row(self, s, o):
        return next(r for r in query.applications if r["s"] == s and r["o"] == o)

    def test_timer_facts(self):
        # Static Charge: "+1.1s Stun Duration" at T3 on a 0.9s stun; the 3.5s delay has no duration marker.
        stun = self._row("ability:seven_static_charge", "effect:stun")["q"]
        self.assertEqual((stun["duration_s"], stun["tiers"], stun["duration_scales"]),
                         (0.9, [{"tier": 3, "duration_s": 2.0}], True))
        self.assertIs(self._row("ability:seven_static_charge", "effect:static_charge")["q"]["duration_scales"], False)
        timing = {t["field"]: t for t in query.entities["ability:seven_static_charge"]["timing"]}
        self.assertEqual((timing["AbilityCooldown"]["value"], timing["AbilityCooldown"]["tiers"]),
                         (42.0, [{"tier": 1, "value": 22.0}]))
        self.assertEqual(timing["ShockDelay"]["scales"], [])
        # Stalker's Mark: T2 "+3s Duration" also lengthens the T3 anti-heal (5s -> 8s).
        self.assertEqual(self._row("ability:drifter_stalker_s_mark", "effect:healing_reduction")["q"]["duration_s"], 8)
        # Telekinesis: slam debuffs 2.25s, T3 "+1.5s Debuff Duration".
        slow = self._row("ability:wraith_telekinesis", "effect:slow")["q"]
        self.assertEqual((slow["duration_s"], slow["tiers"]), (2.25, [{"tier": 3, "duration_s": 3.75}]))
        # Blank durations carry a reason.
        for r in query.applications:
            q = r["q"]
            if q["target"] == "enemy":
                self.assertTrue("duration_s" in q or q.get("duration_note"), (r["s"], r["o"]))
                self.assertTrue("magnitude" in q or q.get("magnitude_note"), (r["s"], r["o"]))
        # Timer modifiers: Superior Duration 28% on all abilities; Extra Charge +1.
        mods = {(m["holder"], m["effect"]): m for m in query.timer_modifiers()}
        self.assertEqual(mods["Superior Duration", "ability_duration"]["magnitude"], 28)
        self.assertEqual(mods["Extra Charge", "ability_charges"]["magnitude"], 1)
        self.assertEqual(mods["Debuff Reducer", "debuff_resist"]["magnitude"], 25)

    def test_ability_numbers(self):
        res = query.ability_numbers("Static Charge", tier=3, duration_pct=22, cdr_pct=20, target_resist_pct=25)
        props = {p["field"]: p for p in res["properties"]}
        self.assertAlmostEqual(props["AbilityCooldown"]["value"], 17.6)
        self.assertEqual(props["ShockDelay"]["value"], 3.5)
        stun = next(e for e in res["effects"] if e["effect"] == "stun")
        self.assertAlmostEqual(stun["duration"]["value"], 2.0 * 1.22 * 0.75, places=3)
        self.assertEqual([s["tag"] for s in stun["duration"]["steps"]], ["file", "file", "inferred", "wiki"])
        self.assertTrue(res["uptime"])
        # Wiki (Debuff Resist): only Static Charge's stun is shortened, never the 3.5 s delay.
        delay = next(e for e in res["effects"] if e["effect"] == "static charge")
        self.assertEqual(delay["duration"]["value"], 3.5)
        # Wiki (Ability Duration / Cooldown): sources combine as 1 - (1-a)(1-b); 15% + 15% -> 27.75%.
        two = query.ability_numbers("Static Charge", tier=3, duration_pct=[15, 15], cdr_pct=[20, 5])
        stun2 = next(e for e in two["effects"] if e["effect"] == "stun")["duration"]
        self.assertAlmostEqual(stun2["value"], 2.0 * 1.2775, places=3)
        self.assertIn("wiki", [s["tag"] for s in stun2["steps"]])
        cd2 = next(p for p in two["properties"] if p["field"] == "AbilityCooldown")
        self.assertAlmostEqual(cd2["value"], 22 * 0.76, places=3)
        # Cooldown reduction leaves the time between charges alone.
        ball = query.ability_numbers("Lightning Ball", tier=1, cdr_pct=20)
        self.assertEqual(next(p for p in ball["properties"] if p["field"] == "AbilityCooldownBetweenCharge")["value"], 6)
        # Items: Ability Duration lengthens Knockdown's stun; debuff resist does not shorten it (wiki).
        knock = query.ability_numbers("Knockdown", duration_pct=28, target_resist_pct=25)
        self.assertAlmostEqual(next(e for e in knock["effects"] if e["effect"] == "stun")["duration"]["value"], 0.64)
        # The game's -1 duration means no limit, not -1 s (Kudzu Connection T3 "Ability is always active").
        self.assertIn("T3 no time limit", query.hero_card("Ivy", compact=True))
        # Base state returns the file values unchanged; Spirit adds coefficient x SP.
        base = query.ability_numbers("Static Charge")
        self.assertEqual(next(e for e in base["effects"] if e["effect"] == "stun")["duration"]["value"], 0.9)
        storm = query.ability_numbers("Storm Cloud", spirit=100)
        dps = next(e for e in storm["effects"] if e["effect"] == "periodic damage")["magnitude"]
        self.assertAlmostEqual(dps["value"], 95 + 0.6 * 100)
        card = query.hero_card("Seven", compact=True)
        self.assertIn("cd 42s, T1 22s", card)
        self.assertIn("stun → enemy 0.9s [T3 2s]", card)
        self.assertIn("95 (+0.6/SP) spirit DPS", card)  # unit says spirit since 2026-12-13 (card type tech_damage)

    # 2026-12-14 (match 3, Venator): weapon- and melee-scaled damage lines. Both sides apply + k x bonus weapon
    # damage % and + k x melee damage; check they agree at a non-zero weapon bonus and melee value, every tier.
    @unittest.skipUnless(build.DATA.is_dir(), "local game dump required for the calculator")
    def test_weapon_and_melee_scaling_agree_with_calculator(self):
        import importlib.util
        path = build.HERE.parents[1] / "calc" / "deadlock_calc.py"
        spec = importlib.util.spec_from_file_location("deadlock_calc_for_test2", path)
        calc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(calc)
        D = calc.Data(str(build.DATA))
        mods = {c: [] for c in calc.CHANNELS_LIST}
        mods["imbue"] = {}
        mods["_ctx"] = {"weapon_pct": 37.0, "light_melee": 90.0, "heavy_melee": 210.0, "bullet_factor": 1.0}
        compared, wrong = 0, []
        for aid, e in query.entities.items():
            if e["type"] != "ability":
                continue
            hkey, slot = e["src"].split("#")[1].split(".")[:2]
            for tier in range(4):
                c = calc.ability_numbers(D, hkey, slot, tier, 30, 0, mods, 10, 1.0, 0.0, set())
                if not c or not any(r["scaled"] for r in c["damage"]):
                    continue
                ours = query.ability_numbers(aid, spirit=30, tier=tier, weapon_pct=37.0, light_melee=90.0,
                                             heavy_melee=210.0)
                damage = {r["key"]: r for r in c["damage"]}
                for row in ours["effects"]:
                    r = damage.get(row.get("field"))
                    if r and r["scaled"] and row.get("magnitude", {}).get("value") is not None:
                        compared += 1
                        if abs(row["magnitude"]["value"] - r["value"]) > 0.01 * max(1.0, abs(r["value"])):
                            wrong.append((aid, tier, row["field"], row["magnitude"]["value"], round(r["value"], 3)))
        self.assertGreater(compared, 40)
        self.assertEqual(wrong, [])

    # After the Codex audit (2026-12-13): the structured numbers and the calculator read the same card fields
    # and must give the same value for every ability, tier 0-3, at 0 / 22 / 80 Spirit Power, no items. Checks
    # damage rows (by card field), item-marked durations, and cooldowns. Upgrade operations (add, multiply, x0
    # on a coefficient) are the main thing this guards.
    @unittest.skipUnless(build.DATA.is_dir(), "local game dump required for the calculator")
    def test_numbers_agree_with_calculator(self):
        import importlib.util
        path = build.HERE.parents[1] / "calc" / "deadlock_calc.py"
        spec = importlib.util.spec_from_file_location("deadlock_calc_for_test", path)
        calc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(calc)
        D = calc.Data(str(build.DATA))
        mods = {c: [] for c in calc.CHANNELS_LIST}
        mods["imbue"] = {}
        compared, wrong, uncovered = 0, [], []
        for aid, e in query.entities.items():
            if e["type"] != "ability":
                continue
            hkey, slot = e["src"].split("#")[1].split(".")[:2]
            for tier in range(4):
                for sp in (0, 22, 80):
                    c = calc.ability_numbers(D, hkey, slot, tier, sp, 0, mods, 10, 1.0, 0.0, set())
                    if not c:
                        continue
                    h = D.heroes[hkey]   # melee-scaled lines: the hero's own melee at 0 boons, as the calculator
                    ours = query.ability_numbers(aid, spirit=sp, tier=tier, weapon_pct=0.0,
                                                 light_melee=h.get("LightMeleeDamage", 0) or 0,
                                                 heavy_melee=h.get("HeavyMeleeDamage", 0) or 0)
                    # Every damage line the calculator counts is a damage relation too (2026-12-13: Ground
                    # Strike's Stomp Damage had none, so what_answers never saw Lash's spirit damage).
                    have = {row.get("field") for row in ours["effects"]}
                    uncovered += [(aid, tier, r["key"]) for r in c["damage"] if r["key"] not in have]
                    pairs = []
                    damage = {r["key"]: r["value"] for r in c["damage"]}
                    pairs += [(row["field"], row["magnitude"]["value"], damage[row["field"]])
                              for row in ours["effects"] if row.get("field") in damage
                              and row.get("magnitude", {}).get("value") is not None]
                    durations = {r["key"]: r["value"] for r in c["durations"]}
                    pairs += [(p["field"], p["value"], durations[p["field"]]) for p in ours["properties"]
                              if p["field"] in durations and p["value"] is not None]
                    if c["cooldown"]:
                        cd = next((p["value"] for p in ours["properties"] if p["field"] == "AbilityCooldown"), None)
                        pairs.append(("AbilityCooldown", cd, c["cooldown"]))
                    for field, a, b in pairs:
                        compared += 1
                        if a is None or abs(abs(a) - abs(b)) > 0.01 * max(1.0, abs(b)):
                            wrong.append((aid, tier, sp, field, a, round(b, 3)))
        self.assertGreater(compared, 3000)
        self.assertEqual(wrong, [])
        self.assertEqual(uncovered, [])

    # Fix 8: an alternative output folder, and determinism.
    @unittest.skipUnless(build.DATA.is_dir(), "local game dump required to rebuild")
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
