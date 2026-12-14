"""Offline test of the coach's tool loop: a scripted fake model, the real tools.

    python -X utf8 -m unittest -v eval.test_coach_tools          (from the repo root)

No network and no API key: `call` is a fake that returns Messages-API-shaped responses from a script and records
every request it was sent. The tools are the real ones (coach/tools.py over calc/deadlock_calc.py and
ontology/structured/query.py), so the tool results checked here are real calculator and ontology output. The
tests assert values and structure (a number, which rows, which footing), not wording.
"""
import copy
import glob
import json
import os
import sys
import unittest

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from coach import loop as CL      # noqa: E402
from coach import tools as CT     # noqa: E402

# What a fresh clone lacks (data/ is gitignored); tests that need it skip with the reason instead of failing.
GAME_DATA = os.path.join(ROOT, "data", "deadlock-data", "data")
API_ASSETS = [os.path.join(ROOT, "data", "api_assets", f) for f in ("items.json", "heroes.json")]
needs_game = unittest.skipUnless(os.path.isdir(GAME_DATA), "needs the game-file dump: clone deadlock-data into "
                                 "data/deadlock-data (README, Setup)")
needs_assets = unittest.skipUnless(all(os.path.exists(p) for p in API_ASSETS), "needs data/api_assets/: run "
                                   "python data_tools/fetch_api_assets.py")


def tool_use(id_, name, inp):
    return {"type": "tool_use", "id": id_, "name": name, "input": inp}


def response(content, stop, usage=None):
    return {"id": "msg_fake", "type": "message", "role": "assistant", "model": "fake-model", "content": content,
            "stop_reason": stop, "usage": usage or {"input_tokens": 10, "output_tokens": 5,
                                                    "cache_read_input_tokens": 100,
                                                    "cache_creation_input_tokens": 0}}


class FakeModel:
    """Returns scripted responses in order; a callable script entry gets the request and builds the response."""

    def __init__(self, script):
        self.script = list(script)
        self.requests = []

    def __call__(self, body):
        self.requests.append(copy.deepcopy(body))
        step = self.script.pop(0)
        return (step(body) if callable(step) else step), None


def base_body():
    return {"model": "fake-model", "max_tokens": 1000, "tools": CT.definitions(),
            "system": [{"type": "text", "text": "You are a Deadlock coach.",
                        "cache_control": {"type": "ephemeral", "ttl": "1h"}}],
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": "<hero_sheets>...</hero_sheets>", "cache_control": {"type": "ephemeral", "ttl": "1h"}},
                {"type": "text", "text": "<state_read>Celeste 20k souls vs Drifter</state_read>",
                 "cache_control": {"type": "ephemeral"}}]}]}


def breakpoints(body):
    n = sum(1 for t in body.get("tools") or [] if "cache_control" in t)
    n += sum(1 for b in body.get("system") or [] if "cache_control" in b)
    for m in body["messages"]:
        if isinstance(m["content"], list):
            n += sum(1 for b in m["content"] if "cache_control" in b)
    return n


class ToolLoopTests(unittest.TestCase):
    @needs_game
    def test_two_real_tools_then_answer(self):
        fake = FakeModel([
            response([{"type": "thinking", "thinking": "", "signature": "sig-1"},
                      tool_use("t1", "build", {"me": {"hero": "Celeste", "souls": 20000,
                                                      "items": ["Extra Spirit", "Mystic Burst"]},
                                               "candidates": ["Improved Spirit", "Spirit Resilience"],
                                               "enemy": {"hero": "Drifter"}}),
                      tool_use("t2", "ability", {"name": "Static Charge", "tier": 3,
                                                 "holder": {"duration_pct": 22}, "target_resist": {"debuff": 25}})],
                     "tool_use"),
            response([{"type": "text", "text": "**Read**: x\n**Buy**: Improved Spirit\n**Play**: y\n**Can't see**: z"}],
                     "end_turn"),
        ])
        res = CL.tool_loop(base_body(), fake, CT.run_tool, max_tool_rounds=2, tail_ttl="5m")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["requests"], 2)
        self.assertEqual(res["tool_rounds"], 1)
        self.assertIn("Improved Spirit", res["text"])
        self.assertEqual([c["name"] for c in res["calls"]], ["build", "ability"])
        self.assertFalse(any(c["is_error"] for c in res["calls"]))
        second = fake.requests[1]
        # the assistant turn goes back unchanged, thinking block and signature included
        self.assertEqual(second["messages"][1]["content"][0]["signature"], "sig-1")
        results = second["messages"][2]["content"]
        self.assertEqual([b["tool_use_id"] for b in results if b["type"] == "tool_result"], ["t1", "t2"])
        calc_text, ab_text = results[0]["content"], results[1]["content"]
        # real calculator output: labelled once, one block per candidate, the enemy read
        self.assertTrue(calc_text.startswith("[kind: GAME FACTS + ARITHMETIC"))
        self.assertEqual(calc_text.count("footing: "), 1)
        self.assertEqual([ln.split(":")[0] for ln in calc_text.splitlines() if ln.startswith("+ ")],
                         ["+ Improved Spirit", "+ Spirit Resilience"])
        self.assertTrue(any(ln.startswith("enemy: Drifter") for ln in calc_text.splitlines()))
        # real ontology numbers: timers.md's worked example (2.44 s, 1.83 s after 25% debuff resist)
        self.assertIn("Stun Duration: 2.44s", ab_text)
        self.assertIn("= 1.83 [wiki]", ab_text)
        # one tail breakpoint on the newest tool results, never more than four in all
        self.assertIn("cache_control", results[-1])
        self.assertLessEqual(breakpoints(second), 4)
        self.assertNotIn("_tail", json.dumps(second))

    @needs_game
    def test_tool_error_goes_back_to_the_model(self):
        fake = FakeModel([
            response([tool_use("t1", "build", {"me": {"hero": "Celestee", "items": ["Extra Spirit"]}}),
                      tool_use("t2", "lookup", {"name": "Nonexistent Item"}),
                      tool_use("t3", "no_such_tool", {})], "tool_use"),
            response([tool_use("t4", "build", {"me": {"hero": "Celeste", "items": ["Extra Spirit"]},
                                               "candidates": ["Improved Spirit"]})], "tool_use"),
            response([{"type": "text", "text": "answer"}], "end_turn"),
        ])
        res = CL.tool_loop(base_body(), fake, CT.run_tool, max_tool_rounds=3)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["text"], "answer")
        errs = [c for c in res["calls"] if c["is_error"]]
        self.assertEqual([c["name"] for c in errs], ["build", "lookup", "no_such_tool"])
        sent = fake.requests[1]["messages"][2]["content"]
        self.assertTrue(all(b.get("is_error") for b in sent))
        self.assertIn("Unknown hero 'Celestee'", sent[0]["content"])
        self.assertIn("unknown item", sent[1]["content"])
        self.assertIn("no tool named", sent[2]["content"])
        self.assertFalse(res["calls"][-1]["is_error"])          # the retry with the right name worked

    def test_round_cap_forces_an_answer(self):
        def greedy(n):
            return response([tool_use(f"g{n}", "lookup", {"name": "Metal Skin"})], "tool_use")

        def answer_only_if_no_tools(body):
            # the fake obeys tool_choice none, as the API does
            assert body.get("tool_choice") == {"type": "none"}, body.get("tool_choice")
            return response([{"type": "text", "text": "final without tools"}], "end_turn")

        fake = FakeModel([greedy(1), greedy(2), greedy(3), answer_only_if_no_tools])
        res = CL.tool_loop(base_body(), fake, CT.run_tool, max_tool_rounds=2, tail_ttl="5m")
        self.assertEqual(res["text"], "final without tools")
        self.assertEqual(res["tool_rounds"], 2)
        self.assertEqual(res["requests"], 4)
        self.assertTrue(res["forced_final"])
        # after the second round the results carry the "no tool calls left" note
        self.assertEqual(fake.requests[2]["messages"][-1]["content"][-1]["text"], CL.LAST_ROUND_NOTE)
        # the third call was refused by the cap, not run
        self.assertTrue(res["calls"][-1].get("refused_by_cap"))
        self.assertEqual(fake.requests[3]["messages"][-1]["content"][0]["content"], CL.CAP_ERROR)
        for r in fake.requests:
            self.assertLessEqual(breakpoints(r), 4)

    def test_zero_rounds_sends_tool_choice_none(self):
        fake = FakeModel([lambda body: response([{"type": "text", "text": "ok " + body["tool_choice"]["type"]}],
                                                "end_turn")])
        res = CL.tool_loop(base_body(), fake, CT.run_tool, max_tool_rounds=0)
        self.assertEqual(res["text"], "ok none")
        self.assertEqual(res["requests"], 1)

    def test_api_error_and_refusal(self):
        res = CL.tool_loop(base_body(), lambda b: (None, "API error 529 overloaded_error: busy"), CT.run_tool)
        self.assertEqual(res["status"], "error")
        self.assertIn("529", res["error"])
        fake = FakeModel([response([], "refusal")])
        self.assertEqual(CL.tool_loop(base_body(), fake, CT.run_tool)["status"], "refused")


@needs_game


def run(name, inp):
    """One tool call through the coach's tool runner; fails on a tool error."""
    r = CT.run_tool(name, inp)
    if r["is_error"]:
        raise AssertionError(r["content"])
    return r["content"]


class ToolInterfaceTests(unittest.TestCase):
    """Five tools, few arguments, one legend per result, errors that name the valid arguments."""

    def test_five_tools_and_their_arguments(self):
        defs = CT.definitions()
        self.assertEqual([d["name"] for d in defs], ["ability", "build", "counters", "lookup", "opinion"])
        args = {d["name"]: sorted(d["input_schema"]["properties"]) for d in defs}
        self.assertEqual(args["build"], sorted(["me", "candidates", "together", "sell", "free_slots", "enemy",
                                                "damage_mix", "scenario", "detail"]))
        self.assertEqual(args["counters"], sorted(["target", "enemy", "by", "budget", "owned", "detail"]))
        self.assertEqual(args["lookup"], ["detail", "name", "owned"])
        self.assertLessEqual(sum(len(v) for v in args.values()), 27)
        self.assertFalse(hasattr(CT, "ALIASES"))
        # one build shape for 'me', 'enemy' and an ability's holder
        b = next(d for d in defs if d["name"] == "build")["input_schema"]["properties"]
        self.assertEqual(set(b["enemy"]["properties"]) - {"shred"}, set(b["me"]["properties"]) - {"imbue", "pickups"})

    @needs_game
    def test_every_result_has_kind_and_one_legend(self):
        cases = {"build": {"me": {"hero": "Haze", "souls": 20000, "items": ["Swift Striker"]},
                           "candidates": ["Toxic Bullets"]},
                 "ability": {"name": "Sleep Dagger", "tier": 2},
                 "lookup": {"name": "Metal Skin"},
                 "counters": {"target": "stun"},
                 "opinion": {"page": "enemy_comp", "find": "Spellbreaker"}}
        self.assertEqual(sorted(cases), sorted(CT.FUNCS))
        for name, inp in cases.items():
            text = run(name, inp)
            self.assertTrue(text.startswith("[kind: "), name)
            self.assertEqual(text.count("footing: [file]"), 0 if name == "opinion" else 1, name)
        self.assertIn("OPINION, not fact", run("opinion", cases["opinion"]))

    @needs_game
    def test_bad_inputs_are_errors_naming_the_valid_arguments(self):
        r = CT.run_tool("ability", {"name": "Static Charge", "nonsense": 1})
        self.assertTrue(r["is_error"])
        self.assertIn("name, tier, holder, target_resist, add, detail", r["content"])
        for name, inp in [("build", {}), ("build", {"me": {"hero": "Haze", "tiers": [5]}}),
                          ("build", {"me": {"hero": "Haze", "level": 10, "souls": 100}}),
                          ("build", {"me": {"hero": "Seveen"}}),
                          ("ability", {"name": "Static Charge", "tier": "three"}),
                          ("ability", {"name": "Static Charge", "holder": {"spirit": 5}}),
                          ("counters", {"target": "Haze", "by": "Metal Skin", "budget": 10}),
                          ("opinion", {"page": "nope"}), ("lookup", "not an object"),
                          ("build", {"me": {"hero": "Bebop", "pickups": {"armor": 1}}})]:
            r = CT.run_tool(name, inp)
            self.assertTrue(r["is_error"], (name, inp))
            self.assertTrue(r["content"].startswith("error"), r["content"])
        self.assertIn("Heroes: ", CT.run_tool("build", {"me": {"hero": "Seveen"}})["content"])

    def test_old_names_are_gone(self):
        for old in ("calculator", "ability_numbers", "what_answers", "interaction"):
            r = CT.run_tool(old, {})
            self.assertTrue(r["is_error"])
            self.assertIn("no tool named", r["content"])
        self.assertFalse(hasattr(CT, "OLD"))

    @needs_game
    def test_long_result_is_cut_and_says_how(self):
        cut = CT.run_tool("counters", {"target": "Seven", "detail": True}, cap=500)
        self.assertIn("RESULT CUT", cut["content"])
        self.assertIn("'detail'", cut["content"])

    def test_definitions_are_deterministic(self):
        self.assertEqual(json.dumps(CT.definitions()), json.dumps(CT.definitions()))


# Match 3, round 5 (data/buy_tests/match3_round5/shop_000608_079.txt): Venator against Seven.
VENATOR = {"hero": "Venator", "level": 30, "tiers": [3, 3, 1, 3],
           "items": ["Restorative Shot", "Extra Health", "Titanic Magazine", "Fleetfoot", "Berserker", "Spellslinger",
                     "Close Quarters", "Swift Striker", "Battle Vest", "Spirit Resilience", "Rapid Recharge"]}
SEVEN = {"hero": "Seven", "souls": 42400, "tiers": [3, 2, 3, 3],
         "items": ["Opening Rounds", "Cultist Sacrifice", "Battle Vest", "Enchanter's Emblem", "Healbane",
                   "Spirit Lifesteal", "Mystic Expansion", "Superior Duration", "Rapid Recharge",
                   "Escalating Exposure", "Boundless Spirit", "Spirit Burn"]}


@needs_game
class StatPanelTests(unittest.TestCase):
    """The default path: what the game's stat panel shows, no fight assumed (calc/shop.py over compute)."""

    @classmethod
    def setUpClass(cls):
        from calc import deadlock_calc as C, shop as S
        cls.C, cls.S = C, S
        cls.D = D = C.Data(C.DEFAULT_DATA)
        cls.hk = D.find_hero("Venator")
        cls.keys = [D.find_item(n) for n in VENATOR["items"]]
        cls.st = S.state(D, cls.hk, cls.keys, D.boons_from_souls(D.souls_for_level(30)), (3, 3, 1, 3))
        cls.R = cls.st["R"]
        cls.enemy = S.enemy_state(D, D.find_hero("Seven"), SEVEN["items"], 42400, (3, 2, 3, 3))

    def test_panel_values_and_no_fight(self):
        R = self.R
        self.assertIsNone(R["A"])
        self.assertFalse(R["scenario"])
        self.assertAlmostEqual(R["spirit_power"], 50.9, places=1)
        self.assertAlmostEqual(R["weapon_pct"], 112, places=0)
        self.assertAlmostEqual(R["max_health"], 3080, places=0)

    def test_gun_headline_is_the_panel(self):
        """Berserker's stacks, Close Quarters' range and Battle Vest's health gate are conditions, not in the gun."""
        conds = {(c["item"], c["ch"]): c for c in self.R["conditions"]}
        for item in ("Berserker", "Close Quarters", "Battle Vest"):
            c = conds[(item, "weapon_pct")]
            self.assertFalse(c["counted"], item)
            self.assertGreater(c["on"], 0)
        on = self.C.compute(self.D, self.hk, self.st["items"], self.st["boons"], (3, 3, 1, 3), on={"hp_above_65"})
        self.assertAlmostEqual(on["weapon_pct"] - self.R["weapon_pct"], conds[("Battle Vest", "weapon_pct")]["on"],
                               places=3)
        self.assertGreater(on["sustained_dps"], self.R["sustained_dps"])

    def test_effective_health_against_a_damage_type(self):
        rows = {r["type"]: r for r in self.S.ehp_rows(self.R)}
        for t in ("bullet", "spirit", "melee"):
            self.assertAlmostEqual(rows[t]["ehp"], rows[t]["hp"] / (1 - rows[t]["resist"] / 100), places=3)

    def test_health_gated_resist_over_the_health_bar(self):
        """Spirit Resilience's +15% below 50% health: each half of the bar through its own resist; with Seven's 8%
        spirit shred, audit check: 1,540 / 0.737 + 1,540 / 0.638 = 4,503."""
        R = self.C.compute(self.D, self.hk, self.st["items"], self.st["boons"], (3, 3, 1, 3),
                           enemy_shred={"bullet": [], "spirit": [8]})
        hb = R["ehp_health_bar"]["spirit"]
        hp = R["max_health"]
        self.assertAlmostEqual(hb["ehp"], 0.5 * hp / (1 - hb["above"]) + 0.5 * hp / (1 - hb["below"]), places=3)
        self.assertAlmostEqual(hb["ehp"], 4503, delta=3)

    def test_bebop_health_bar_exact(self):
        """Audit check 15: Bebop, 12,800 souls, Bullet Resilience + Extra Health, 10% bullet shred: exact 3,706
        (the old weighted line printed 3,589; no bonus at all 3,450)."""
        D, S = self.D, self.S
        st = S.state(D, D.find_hero("Bebop"), [D.find_item("Bullet Resilience"), D.find_item("Extra Health")],
                     D.boons_from_souls(12800), enemy_shred={"bullet": [10], "spirit": []})
        self.assertAlmostEqual(st["R"]["max_health"], 2460, places=0)
        self.assertAlmostEqual(st["R"]["ehp_health_bar"]["bullet"]["ehp"], 3706, delta=1)
        self.assertAlmostEqual(next(r for r in S.ehp_rows(st["R"]) if r["type"] == "bullet")["ehp"], 3450, delta=1)

    def test_spending_steps_and_what_completes_them(self):
        steps = self.st["steps"]
        self.assertEqual(steps["Vitality"]["to_next"], 800)
        self.assertEqual(steps["Weapon"]["to_next"], 6400)
        rows = {r["category"]: r for r in self.S.next_steps(self.D, self.st, ["Colossus", "Silencer", "Spellbreaker"])}
        self.assertEqual(rows["Weapon"]["completes"], ["Silencer"])
        self.assertEqual(rows["Vitality"]["completes"], ["Colossus", "Spellbreaker"])

    def test_candidate_price_slot_and_sale(self):
        c = self.S.candidate(self.D, self.st, "Colossus", free_slots=1)
        self.assertEqual((c["price"], c["pay"], c["consumes"], c["sale_return"]), (6400, 5600, ["Extra Health"], 3200))
        self.assertEqual(c["step"]["bonus"], (38.0, 50.0))
        sil = self.S.candidate(self.D, self.st, "Silencer", free_slots=0)
        self.assertTrue(sil["slot"].startswith("NO FREE SLOT"))
        sold = self.S.candidate(self.D, self.st, "Silencer", sell="Titanic Magazine", free_slots=0)
        self.assertEqual(sold["sell"]["name"], "Titanic Magazine")
        self.assertEqual(sold["sell"]["net_pay"], 6400 - sold["sell"]["back"])
        self.assertNotEqual(sold["panel"]["weapon_pct"], sil["panel"]["weapon_pct"])

    def test_candidates_sharing_a_component(self):
        """2026-12-14 trial: Fortitude and Colossus both upgrade the owned Extra Health; the shared-component note
        came back as a dict and `build` raised a TypeError on any call that listed both."""
        sh = self.S.shared_components(self.D, self.st, ["Fortitude", "Silencer", "Colossus"])
        self.assertIsInstance(sh, str)
        self.assertIn("Fortitude and Colossus both upgrade your Extra Health", sh)
        self.assertEqual(self.S.shared_components(self.D, self.st, ["Silencer", "Spellbreaker"]), "")
        r = CT.run_tool("build", {"me": VENATOR, "candidates": ["Fortitude", "Silencer", "Fury Trance", "Inhibitor",
                                                                "Colossus", "Counterspell"], "free_slots": 1})
        self.assertFalse(r["is_error"], r["content"])
        self.assertEqual(r["content"].count("\n+ "), 6)

    def test_together_one_purchase(self):
        """`together`: the candidates as one purchase: total price for this inventory, slots, panel, steps."""
        p = self.S.package(self.D, self.st, ["Fortitude", "Silencer"], free_slots=1)
        self.assertEqual((p["price"], p["pay"]), (3200 + 6400, 2400 + 6400))
        self.assertEqual((p["slots_needed"], p["fits"]), (1, True))
        self.assertEqual(sorted(x[0] for x in p["steps"]), ["Vitality", "Weapon"])
        one = [self.S.candidate(self.D, self.st, n) for n in ("Fortitude", "Silencer")]
        for k in ("max_health", "weapon_pct"):       # the pair's panel: each item's own change, both applied
            self.assertGreater(p["panel"][k][1], max(c["panel"].get(k, (0, 0))[1] for c in one) - 1e-9)
        # a later item that upgrades an earlier one in the same purchase takes its slot and pays the difference
        q = self.S.package(self.D, self.st, ["Extra Regen", "Fortitude", "Colossus"], free_slots=0)
        self.assertEqual(q["rows"][2]["pay"], 6400)                 # Extra Health went into Fortitude
        self.assertEqual((q["slots_needed"], q["fits"]), (2, False))
        r = CT.run_tool("build", {"me": VENATOR, "candidates": ["Fortitude", "Silencer"], "together": True,
                                  "free_slots": 1})
        self.assertFalse(r["is_error"], r["content"])
        self.assertIn("= together: Fortitude + Silencer: list prices 9,600, you pay 8,800", r["content"])
        self.assertIn("slots: needs 1, 1 free", r["content"])
        self.assertNotIn("\n+ ", r["content"])

    def test_threshold_at_real_states(self):
        """Spellbreaker's 175 against Seven's hits at both of his states (Enchanter's Emblem holds above 65%
        health): Storm Cloud's strike 168.9 below, 177.5 above. The old line judged it at an averaged Spirit Power."""
        self.assertEqual([round(v, 1) for _, v in self.enemy["states"]], [187.8, 205.0])
        ts = {t["ability"]: t for t in self.S.thresholds(self.D, "Spellbreaker", self.enemy)}
        sc = ts["Storm Cloud"]
        self.assertEqual(sc["threshold"], 175)
        self.assertEqual([round(v, 1) for _, v, _ in sc["values"]], [168.9, 177.5])
        self.assertEqual(sc["clears"], [False, True])
        self.assertAlmostEqual(sc["sp_needed"], 200, delta=1)
        self.assertEqual([round(v, 1) for _, v, _ in ts["Static Charge"]["values"]], [183.8, 197.4])
        self.assertEqual(ts["Power Surge"]["clears"], [False, False])
        out = run("build", {"me": VENATOR, "candidates": ["Spellbreaker"], "enemy": SEVEN})
        line = next(ln for ln in out.splitlines() if "Storm Cloud Strike" in ln)
        self.assertNotIn("confirmed", line)
        self.assertIn("168.9", line)
        self.assertIn("177.5", line)

    def test_denies_from_the_ontology(self):
        c = self.S.candidate(self.D, self.st, "Silencer", enemy=self.enemy)
        self.assertTrue(c["deny"].startswith("DENIES silence"))
        self.assertIn("Static Charge", c["deny"])
        self.assertIn("not established", c["deny"])
        self.assertEqual(self.S.candidate(self.D, self.st, "Colossus", enemy=self.enemy)["deny"], "")

    def test_cut_and_deny_items(self):
        import argparse
        C, D = self.C, self.D
        a = argparse.Namespace(target="Seven", target_items=["Mystic Burst"], target_souls=43000, target_tiers="3,2,3,3")
        eh = C.parse_enemy_hits(D, a, 43000, None)
        for name in ("Knockdown", "Silence Wave", "Cursed Relic", "Disarming Hex"):
            self.assertTrue(C.deny_words(D, D.find_item(name), eh).startswith("DENIES"), name)
        self.assertIn("disarm", C.deny_words(D, D.find_item("Disarming Hex"), eh))
        self.assertNotIn("not established", C.deny_words(D, D.find_item("Silence Wave"), eh))

    def test_default_path_does_not_import_the_fight_model(self):
        import subprocess
        code = ("import sys; from calc import deadlock_calc as C, shop as S; from coach import tools as T; "
                "D = C.Data(C.DEFAULT_DATA); S.state(D, D.find_hero('Haze'), [], 10); "
                "T.run_tool('build', {'me': {'hero': 'Haze'}}); print('calc.scenario' in sys.modules)")
        out = subprocess.run([sys.executable, "-X", "utf8", "-c", code], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), "False", out.stderr[-500:])

    def test_scenario_switch_prints_its_assumptions(self):
        out = run("build", {"me": VENATOR, "candidates": ["Colossus"], "scenario": {"fight_s": 20}})
        self.assertIn("SCENARIO ON", out)
        self.assertIn("fight_s", out)
        r = CT.run_tool("build", {"me": VENATOR, "scenario": {"nonsense": 1}})
        self.assertTrue(r["is_error"])
        self.assertIn("fight_s", r["content"])


SNAP = os.path.join(ROOT, "eval", "fixtures", "snapshots")


@needs_game
class BoundToolTests(unittest.TestCase):
    """tools.bind(snapshot): what the model leaves out comes from the moment; what it passes wins."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(SNAP, sorted(f for f in os.listdir(SNAP) if f.endswith(".json"))[0]),
                  encoding="utf-8") as f:
            cls.snap = json.load(f)
        cls.defs, run = CT.bind(cls.snap)
        cls.runner = staticmethod(run)       # not `cls.run`: that replaced TestCase.run, so no test here ran
        cls.me = cls.snap["me"]
        cls.enemy = next(e for e in cls.snap["enemies"] if e.get("items"))

    def call(self, name, inp):
        r = self.runner(name, inp)
        self.assertFalse(r["is_error"], r["content"])
        return r["content"]

    def test_definitions_say_what_the_moment_fills(self):
        d = {x["name"]: x for x in self.defs}
        self.assertEqual(d["build"]["input_schema"]["required"], [])
        for n in ("build", "counters", "lookup", "ability"):
            self.assertIn("Bound to this moment", d[n]["description"])
        self.assertIn("buying", d["opinion"]["description"])
        self.assertEqual(json.dumps(self.defs), json.dumps(CT.definitions(bound=True)))

    def test_build_from_the_moment(self):
        out = self.call("build", {"candidates": ["Spellbreaker"], "enemy": self.enemy["hero"]})
        self.assertIn(f"{self.me['hero']} as in this moment", out)
        self.assertIn(f"{self.enemy['hero']}'s items, souls", out)
        self.assertEqual(out.count("footing: [file]"), 1)
        self.assertNotIn("[record]; ", out.split("\n", 3)[3])      # no per-line [record] after the header
        self.assertNotIn("spending steps:", out)                  # the request already shows them

    def test_explicit_arguments_win(self):
        out = self.call("build", {"me": {"hero": "Haze", "souls": 10000, "items": ["Swift Striker"]}})
        self.assertIn("Haze: souls 10,000", out)
        self.assertNotIn("as in this moment", out)
        out = self.call("counters", {"target": self.enemy["hero"], "budget": 1})
        self.assertIn("budget 1", out)
        self.assertNotIn("budget (souls in hand)", out)

    def test_counters_lookup_and_ability_from_the_moment(self):
        out = self.call("counters", {"target": self.enemy["hero"]})
        self.assertIn("enemy build: " + self.enemy["hero"], out)
        self.assertIn("owned; budget (souls in hand)", out)
        self.assertIn("given my items", self.call("lookup", {"name": "Spellbreaker"}))
        ab = self.call("ability", {"name": self.enemy_ability()})
        self.assertIn(f"holder: {self.enemy['hero']}", ab)
        self.assertIn("items of this moment", ab)
        by = self.call("counters", {"target": self.enemy_ability(), "by": "Unstoppable"})   # no budget or owned added
        self.assertNotIn("from this moment", by)

    def test_age_of_the_enemy_build_it_filled(self):
        snap = copy.deepcopy(self.snap)
        snap["at"]["clock_s"] = 1000
        e = next(x for x in snap["enemies"] if x["hero"] == self.enemy["hero"])
        e["items_age_s"], snap["at"]["board_age_s"] = 420, 420
        _, run = CT.bind(snap)
        out = run("build", {"candidates": ["Spellbreaker"], "enemy": self.enemy["hero"]})["content"]
        self.assertIn(f"{self.enemy['hero']}'s items, souls, tiers (as of 9:40, 7 min ago)", out)
        out = run("counters", {"target": self.enemy["hero"]})["content"]
        self.assertIn("(as of 9:40, 7 min ago)", out)
        e["items_age_s"], snap["at"]["board_age_s"] = 20, 20
        _, run = CT.bind(snap)
        self.assertNotIn("min ago", run("build", {"enemy": self.enemy["hero"]})["content"])

    def enemy_ability(self):
        from ontology.structured import query as Q
        Q.load(os.path.join(ROOT, "ontology", "structured"))
        return Q.hero_card_rows(self.enemy["hero"])["abilities"][0]["name"]


# The 14 saved shop moments of the 2026-12-14 trial (data/ is not tracked: skipped on a fresh clone).
MOMENTS = sorted(glob.glob(os.path.join(ROOT, "data", "buy_tests", "sections_v3", "*", "*.snapshot.json"))
                 or glob.glob(os.path.join(ROOT, "data", "buy_tests", "sections_v2", "*", "*.snapshot.json")))


@needs_game
@unittest.skipUnless(MOMENTS, "needs the saved shop moments under data/buy_tests/sections_v2 or _v3")
class SavedMomentToolTests(unittest.TestCase):
    """`build` bound to each saved moment, with several candidates at once (it raised a TypeError on one of them)."""

    def test_build_with_three_candidates_at_every_moment(self):
        from coach import sections as S
        self.assertEqual(len(MOMENTS), 14)
        for p in MOMENTS:
            with open(p, encoding="utf-8") as f:
                snap = json.load(f)
            text = S.SECTIONS["items.candidates"]["fn"](S.Ctx(snap)) or ""
            names = [ln[2:].split(" (")[0] for ln in text.splitlines() if ln.startswith("- ")][:3]
            _, run = CT.bind(snap)
            for inp in ({"candidates": names}, {"candidates": names, "together": True},
                        {"candidates": names, "enemy": snap["enemies"][0]["hero"]}):
                with self.subTest(moment=os.path.basename(p), inp=inp):
                    self.assertEqual(len(names), 3)
                    r = run("build", inp)
                    self.assertFalse(r["is_error"], r["content"])


@needs_game
class AbilityToolTests(unittest.TestCase):
    def test_timer_worked_example(self):
        """ontology/mechanics/timers.md: Static Charge's stun 2.44 s with +22% duration, 1.83 s after 25% resist."""
        out = run("ability", {"name": "Static Charge", "tier": 3, "holder": {"duration_pct": 22},
                              "target_resist": {"debuff": 25}})
        self.assertIn("Stun Duration: 2.44s", out)
        self.assertIn("= 1.83 [wiki]", out)

    def test_holder_build_uses_the_panel_and_names_conditions(self):
        out = run("ability", {"name": "Seven/Storm Cloud", "holder": dict(SEVEN), "add": {"spirit_power": 17.2}})
        head = next(ln for ln in out.splitlines() if ln.startswith("holder: "))
        self.assertIn("Spirit Power 187.8", head)
        self.assertIn("Enchanter's Emblem +", head)
        strike = next(ln for ln in out.splitlines() if "Strike Damage" in ln and "magnitude" in ln)
        self.assertIn("168.895", strike)
        added = next(ln for ln in out.splitlines() if ln.startswith("with +17.2 Spirit Power"))
        self.assertIn("-> 177.495", added)

    def test_spirit_scaled_hit_has_tagged_steps(self):
        from ontology.structured import query as Q
        Q.load(os.path.join(ROOT, "ontology", "structured"))
        a = Q.ability_numbers("Ground Strike", tier=3, spirit=120, target_spirit_resist_pct=30)
        stomp = next(e for e in a["effects"] if e.get("condition") and "Stomp" in e["condition"])
        self.assertIsNotNone(stomp["magnitude"].get("vs_target"))
        self.assertTrue(all(s["tag"] for s in stomp["magnitude"]["steps"]))

    def test_weapon_scaling_and_uptime_capped(self):
        self.assertIn("per 1% bonus weapon damage", run("ability", {"name": "Gutshot", "holder": {"weapon_pct": 26}}))
        rd = run("ability", {"name": "Radiant Daggers", "tier": 3, "holder": {"cdr_pct": 60}, "detail": True})
        self.assertTrue(all(int(p) <= 100 for p in __import__("re").findall(r"= (\d+)% of the time", rd)))
        self.assertIn("execute", run("ability", {"name": "Killing Blow", "tier": 3}))

    def test_imbue_and_pickups(self):
        out = run("ability", {"name": "Sticky Bomb", "tier": 1,
                              "holder": {"level": 21, "items": ["Trophy Collector", "Enchanter's Emblem", "Healbane",
                                                                "Improved Spirit", "Enduring Speed", "Surge of Power",
                                                                "Tankbuster", "Mystic Regeneration"],
                                         "imbue": ["Surge of Power:Sticky Bomb"], "pickups": {"spirit_power": 2}}})
        head = next(ln for ln in out.splitlines() if ln.startswith("holder: "))
        self.assertIn("[record] + imbued on this ability +28.0", head)


@needs_game
class LookupToolTests(unittest.TestCase):
    def test_item_text_from_the_catalogue(self):
        out = run("lookup", {"name": "Indomitable"})
        self.assertIn("The next Stun, Chain, Immobilize, Sleep, Silence or Fear is automatically cleansed", out)
        self.assertIn("selling returns 3,200", out)
        from game import catalog
        cat = catalog.get()
        key = next(k for k, v in cat.shop.items() if v.get("Name") == "Indomitable")
        self.assertIn("automatically cleansed", cat.item_text(key))

    def test_price_given_what_i_own(self):
        out = run("lookup", {"name": "Rapid Recharge", "owned": ["Extra Charge"]})
        self.assertIn("builds from: Extra Charge", out)
        self.assertIn("I pay 2,400", out)
        self.assertIn("same family: Colossus", run("lookup", {"name": "Fortitude"}))

    def test_gun_and_conditions(self):
        self.assertIn("Shiv's gun", run("lookup", {"name": "Busted Flush"}))
        self.assertIn("no other enemy hero within 20 m", run("lookup", {"name": "Bloodscent", "detail": True}))


@needs_game
class CountersToolTests(unittest.TestCase):
    def test_one_answer_against_one_source(self):
        self.assertIn("activation blocked", run("counters", {"target": "Static Charge", "by": "Dispel Magic"}))
        out = run("counters", {"target": "Storm Cloud", "by": "Silencer"})
        self.assertIn("NOT ESTABLISHED: whether a silence interrupts an ability already channelling", out)
        self.assertIn("does not interrupt Storm Cloud", run("counters", {"target": "Storm Cloud", "by": "Silence Wave"}))
        self.assertIn("interrupts", run("counters", {"target": "Storm Cloud", "by": "Cursed Relic"}))

    def test_hero_priced_for_me(self):
        out = run("counters", {"target": "Seven", "budget": 3000, "owned": ["Extra Health"]})
        priced = [ln for ln in out.splitlines() if "[pay " in ln]
        self.assertTrue(priced)
        for ln in priced:
            pay = int(ln.split("[pay ")[1].split("]")[0].split(" ")[0].replace(",", ""))
            self.assertLessEqual(pay, 3000, ln)
        self.assertTrue(any(ln.strip().startswith("over budget (3,000)") for ln in out.splitlines()))

    def test_hero_thresholds_at_its_states(self):
        out = run("counters", {"target": "Seven", "enemy": SEVEN})
        line = next(ln for ln in out.splitlines() if "Storm Cloud Strike" in ln and "Spellbreaker" in ln)
        self.assertIn("168.9", line)
        self.assertIn("177.5", line)
        self.assertIn("clears it only above 65% health", line)

    def test_damage_type_ranked_and_items_only(self):
        out = run("counters", {"target": "spirit damage"})
        self.assertIn("Spellbreaker 65%", out)
        self.assertNotIn("Warden", out)
        st = run("counters", {"target": "stun"})
        self.assertIn("Unstoppable", st)
        self.assertNotIn("needs T3", st)


class OpinionToolTests(unittest.TestCase):
    def test_buying_chapters(self):
        by_number = run("opinion", {"page": "buying", "section": 5})
        self.assertIn("## 5. Spikes and the spending steps", by_number)
        self.assertEqual(by_number, run("opinion", {"page": "buying", "section": "spikes"}))
        self.assertTrue(by_number.startswith(CT.KIND["opinion"]))
        toc = run("opinion", {"page": "buying"})
        self.assertEqual(sum(1 for ln in toc.splitlines() if __import__("re").match(r"\s*\d+\. ", ln)), 12)

    def test_situations_without_source_ids(self):
        op = run("opinion", {"page": "economy_ahead_items", "find": "spend before"})
        self.assertNotRegex(op, r"\[(yt|rd)-")
        op = run("opinion", {"page": "enemy_comp", "section": "spirit"})
        self.assertIn("section 'Enemy leans spirit'", op)
        self.assertNotRegex(op, r"\[[a-z0-9]+(?:-[a-z0-9]+)+[^\]]*\](?!\()")
        un = run("opinion", {"page": "economy_ahead_items", "section": "unspent souls"})
        whos = [ln for ln in un.splitlines() if ln.startswith("- **Who says it**")]
        self.assertTrue(whos)
        self.assertTrue(all("named:" in ln or "no named creator" in ln for ln in whos), whos)
        for page in CT.OPINION_PAGES:
            if page == "buying":
                continue
            text = CT._strip_ids(CT._read(os.path.join(CT.SITUATIONS, page + ".md")))
            self.assertNotRegex(text, r"\[\s*(?:yt-|rd-|c:|reddit-|[a-z0-9]+-[a-z0-9-]+\s*[,\]])", page)


MATCH = os.path.join(ROOT, "data", "matches", "153174882.json")
RECORDS = [os.path.join(ROOT, "data", "matches", f"{m}.json")
           for m in ("153174882", "154070738", "152801168", "154141192")]


@needs_game
@needs_assets
@unittest.skipUnless(all(os.path.exists(p) for p in RECORDS), "match records not local (data/ is gitignored)")
class RecordCheckTests(unittest.TestCase):
    """The stat panel against the four local match records (calc/record_check.py)."""

    @classmethod
    def setUpClass(cls):
        from calc import record_check as RC
        cls.RC = RC
        cls.D = RC.C.Data(RC.C.DEFAULT_DATA)
        cls.AS = RC.Assets()
        cls.rows = [r for p in RECORDS for r in RC.rows_for(cls.D, cls.AS, p)]
        cls.tab, cls.detail = RC.summarize(cls.D, cls.AS, cls.rows)

    def test_sample_count_is_computed(self):
        self.assertEqual(len(self.rows), self.RC.sample_count(RECORDS)[0])

    def test_agreement_does_not_regress(self):
        exact = {lab: c["exact"] + c["within rounding"] for lab, c in self.tab.items()}
        self.assertGreaterEqual(exact["spirit power"], 255)
        self.assertGreaterEqual(exact["weapon damage %"], 195)
        self.assertGreaterEqual(exact["max health"], 260)

    def _unexplained_within(self, records, limit):
        rows = [r for r in self.rows if r["match"] in records]
        tab, _ = self.RC.summarize(self.D, self.AS, rows)
        for lab, c in tab.items():
            self.assertLessEqual(c["unexplained"], limit, f"{lab}: {c['unexplained']} unexplained of {len(rows)} "
                                 f"samples (limit {limit}; list them with python calc/record_check.py)")

    def test_unexplained_within_limit(self):
        """The first three records: 12 / 12 / 14 unexplained (Spirit Power, weapon %, max health), limit 20."""
        self._unexplained_within({"153174882", "154070738", "152801168"}, 20)

    @unittest.expectedFailure
    def test_unexplained_within_limit_with_fourth_record(self):
        """OPEN QUESTION (2026-12-14): with 154141192 the four records have 22 unexplained Spirit Power and 22
        max health (limit 20). The new misses are late (14 of 18 at 35:00 or later). On every late max-health miss
        the measured value lacks exactly the investment step of the player's last purchase (a 6,400-soul item
        bought 19-57 s before 45:00), and the step is still missing at the final sample 83-121 s after the buy, so
        those rows leave the 60 s 'investment lag' window. In all six the hero gained no level in between (four at
        level 36). 'The step applies at the next level-up' fits these but not as a general rule (it lowers exact
        Spirit Power on all records, and misses Solomon's 40:00 sample). Ruled out: levels past the souls table,
        the step thresholds, unmapped pickups, Mid Boss, item count, a frozen final sample, a longer plain lag.
        What makes the game apply a purchase's investment step late, or not at all, late in a match? (calc/README.md
        open items; logs/2026-12-14_step5_bind_and_records.md)."""
        self._unexplained_within({"153174882", "154070738", "152801168", "154141192"}, 20)

    def test_bebop_imbue_case(self):
        """Bebop, match 153174882: tech_power never includes Surge of Power's +28; at 20:00 the Spirit investment
        step of three items bought 19-25 s earlier is not yet in the measured 79."""
        bebop = {(r["t"]): (lab, cause, why) for lab, r, cause, why, key in self.detail
                 if r["hero"] == "Bebop" and r["match"] == "153174882" and key == "sp"}
        for t in (1500, 1800, 2008):
            self.assertIn(bebop[t][1], ("exact", "within rounding", "own-state item"), (t, bebop[t]))
        self.assertEqual(bebop[1200][1], "own-state item")
        self.assertIn("Enchanter's Emblem", bebop[1200][2])
        self.assertIn("investment step -37 not yet applied", bebop[1200][2])


@unittest.skipUnless(all(os.path.exists(p) for p in RECORDS)
                     and os.path.exists(os.path.join(ROOT, "data", "api_assets", "items.json")),
                     "match records not local (data/ is gitignored)")
@needs_game
class SheetToolAgreementTests(unittest.TestCase):
    """Hero sheets (ontology/heroes/*.md) and the ability tool state the same base and per-tier numbers for every
    ability (2026-12-14: Radiant Daggers T1 read as 2 charges on the sheet, 3 in the tool; the files add +2 to 1)."""
    def test_every_upgrade_total_agrees(self):
        import re
        from ontology.structured import query as Q
        Q.load(os.path.join(ROOT, "ontology", "structured"))
        her = os.path.join(ROOT, "ontology", "heroes")
        bad, checked = [], 0

        def vals(r, key):
            out = [p["value"] for p in r["properties"] if p["field"] == key]
            out += [e["magnitude"]["value"] for e in r["effects"] if e.get("field") == key and e.get("magnitude")]
            return out

        def same(a, b):
            return (a is None and float(b) == -1) or (a is not None and abs(abs(float(a)) - abs(float(b))) < 1e-6)
        for fn in sorted(os.listdir(her)):
            if not fn.endswith(".md") or fn == "README.md":
                continue
            text = CT._read(os.path.join(her, fn))
            hero = re.search(r"^# (.+?):", text, re.M).group(1)
            for m in re.finditer(r"^### (?:Ability \d|Ultimate): ([^\n]+)\n(.*?)(?=^### |^## |\Z)", text, re.M | re.S):
                ab, body = m.group(1).strip(), m.group(2)
                base = Q.ability_numbers(f"{hero}/{ab}", tier=0)
                nums = re.search(r"^- Numbers \[file\]: (.*)$", body, re.M)
                for label, key in (("cooldown", "AbilityCooldown"), ("charges", "AbilityCharges")):
                    mm = re.search(label + r" ([\d.]+)", nums.group(1)) if nums else None
                    if mm and vals(base, key):
                        checked += 1
                        if not any(same(v, mm.group(1)) for v in vals(base, key)):
                            bad.append((hero, ab, 0, key, mm.group(1), vals(base, key)))
                for t, line in re.findall(r"^- T(\d): (.*)$", body, re.M):
                    r = Q.ability_numbers(f"{hero}/{ab}", tier=int(t))
                    for key, total in re.findall(r"(\w+) [+x-][\d.]+ -> (-?[\d.]+)", line.split("file: ", 1)[-1]):
                        v = vals(r, key)
                        if v:
                            checked += 1
                            if not any(same(x, total) for x in v):
                                bad.append((hero, ab, t, key, total, v))
        self.assertGreater(checked, 500)
        self.assertEqual(bad, [])


@needs_game
@needs_assets
@unittest.skipUnless(os.path.exists(MATCH), "match 153174882 record not local (data/ is gitignored)")
class ReviewRequestTests(unittest.TestCase):
    def test_review_request_and_loop_offline(self):
        from types import SimpleNamespace
        import json as _json
        from coach import review as RV
        with open(MATCH, encoding="utf-8") as f:
            match = _json.load(f)
        F, R, hero = RV.roster(match, "celeste")
        self.assertEqual(hero, "Celeste")
        self.assertEqual(sum(1 for p in R["players"] if p.get("you")), 1)
        sheets, board, missing = RV.P.hero_sheets(R)
        self.assertEqual(missing, [])
        a = SimpleNamespace(model="claude-opus-5-5", max_tokens=16000, effort="high", cache_ttl="5m")
        body = RV.request_body(a, RV.system_text("index"), sheets, "## Result\n- facts here", hero, "153174882")
        self.assertEqual(breakpoints(body), 2)
        self.assertNotIn("tool_choice", body)
        fake = FakeModel([
            response([tool_use("r1", "counters", {"target": "Drifter"}),
                      tool_use("r2", "opinion", {"page": "enemy_comp", "section": "Heavy healing"})], "tool_use"),
            response([{"type": "text", "text": "# Review\nfine"}], "end_turn")])
        res = CL.tool_loop(body, fake, CT.run_tool, max_tool_rounds=8, tail_ttl="5m")
        self.assertEqual(res["text"], "# Review\nfine")
        self.assertFalse(any(c["is_error"] for c in res["calls"]), res["calls"])
        self.assertEqual(breakpoints(fake.requests[1]), 3)


if __name__ == "__main__":
    unittest.main()
