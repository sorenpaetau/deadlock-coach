"""Offline test of the coach's tool loop: a scripted fake model, the real tools.

    python -X utf8 -m unittest -v eval.test_coach_tools          (from the repo root)

No network and no API key: `call` is a fake that returns Messages-API-shaped responses from a script and records
every request it was sent. The tools are the real ones (coach/tools.py over calc/deadlock_calc.py and
ontology/structured/query.py), so the tool results checked here are real calculator and ontology output.
"""
import copy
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
                      tool_use("t1", "calculator", {"hero": "Celeste", "souls": 20000,
                                                    "items": ["Extra Spirit", "Mystic Burst"],
                                                    "candidates": ["Improved Spirit", "Spirit Resilience"],
                                                    "target_hero": "Drifter"}),
                      tool_use("t2", "ability_numbers", {"name": "Static Charge", "tier": 3, "duration_pct": 22,
                                                         "target_debuff_resist_pct": 25})], "tool_use"),
            response([{"type": "text", "text": "**Read**: x\n**Buy**: Improved Spirit\n**Play**: y\n**Can't see**: z"}],
                     "end_turn"),
        ])
        res = CL.tool_loop(base_body(), fake, CT.run_tool, max_tool_rounds=2, tail_ttl="5m")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["requests"], 2)
        self.assertEqual(res["tool_rounds"], 1)
        self.assertIn("Improved Spirit", res["text"])
        self.assertEqual([c["name"] for c in res["calls"]], ["calculator", "ability_numbers"])
        self.assertFalse(any(c["is_error"] for c in res["calls"]))
        second = fake.requests[1]
        # the assistant turn goes back unchanged, thinking block and signature included
        self.assertEqual(second["messages"][1]["content"][0]["signature"], "sig-1")
        results = second["messages"][2]["content"]
        self.assertEqual([b["tool_use_id"] for b in results if b["type"] == "tool_result"], ["t1", "t2"])
        calc_text, ab_text = results[0]["content"], results[1]["content"]
        # real calculator output: labelled, the compare section, the assumptions it rests on
        self.assertTrue(calc_text.startswith("[kind: GAME FACTS + ARITHMETIC"))
        self.assertIn("+ Improved Spirit", calc_text)
        self.assertIn("+ Spirit Resilience", calc_text)
        self.assertIn("target: Drifter", calc_text)
        self.assertIn("assumptions behind the rows (default, low..high", calc_text)
        self.assertIn("no number for:", calc_text)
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
            response([tool_use("t1", "calculator", {"hero": "Celestee", "items": ["Extra Spirit"]}),
                      tool_use("t2", "lookup", {"name": "Nonexistent Item", "kind": "item"}),
                      tool_use("t3", "no_such_tool", {})], "tool_use"),
            response([tool_use("t4", "calculator", {"hero": "Celeste", "items": ["Extra Spirit"],
                                                    "candidates": ["Improved Spirit"]})], "tool_use"),
            response([{"type": "text", "text": "answer"}], "end_turn"),
        ])
        res = CL.tool_loop(base_body(), fake, CT.run_tool, max_tool_rounds=3)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["text"], "answer")
        errs = [c for c in res["calls"] if c["is_error"]]
        self.assertEqual([c["name"] for c in errs], ["calculator", "lookup", "no_such_tool"])
        sent = fake.requests[1]["messages"][2]["content"]
        self.assertTrue(all(b.get("is_error") for b in sent))
        self.assertIn("Unknown hero 'Celestee'", sent[0]["content"])
        self.assertIn("Unknown item", sent[1]["content"])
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
class ToolTests(unittest.TestCase):
    def test_every_tool_labels_its_kind(self):
        cases = {
            "calculator": {"hero": "Haze", "souls": 20000, "items": ["Swift Striker"], "candidates": ["Toxic Bullets"]},
            "ability_numbers": {"name": "Sleep Dagger", "tier": 2},
            "lookup": {"name": "Metal Skin"},
            "what_answers": {"effect": "stun", "source": "Static Charge"},
            "interaction": {"answer": "Dispel Magic", "source": "Static Charge"},
            "opinion": {"page": "enemy_comp", "find": "Spellbreaker"},
        }
        self.assertEqual(sorted(cases), sorted(CT.FUNCS))
        for name, inp in cases.items():
            r = CT.run_tool(name, inp)
            self.assertFalse(r["is_error"], (name, r["content"][:300]))
            self.assertTrue(r["content"].startswith("[kind: "), name)
        op = CT.run_tool("opinion", cases["opinion"])["content"]
        self.assertIn("OPINION, not fact", op)
        self.assertIn("How to read:", op)      # a one-line legend instead of the page's long header

    def test_bad_inputs_are_readable_errors(self):
        for name, inp in [("calculator", {}), ("calculator", {"hero": "Haze", "ability_tiers": [5]}),
                          ("ability_numbers", {"name": "Static Charge", "tier": "three"}),
                          ("what_answers", {"hero": "Haze", "effect": "stun"}), ("opinion", {"page": "nope"}),
                          ("lookup", "not an object")]:
            r = CT.run_tool(name, inp)
            self.assertTrue(r["is_error"], name)
            self.assertTrue(r["content"].startswith("error"), r["content"])

    # 2026-12-13 gap report 154070738 (logs/2026-12-13_tools_gaps.md): the calls that went wrong.
    def test_gap_report_calls(self):
        def run(name, inp):
            r = CT.run_tool(name, inp)
            self.assertFalse(r["is_error"], r["content"])
            return r["content"]
        # an unknown argument is refused with the accepted list; a common alias is mapped and said so
        r = CT.run_tool("ability_numbers", {"name": "Static Charge", "nonsense": 1})
        self.assertTrue(r["is_error"])
        self.assertIn("target_debuff_resist_pct", r["content"])
        self.assertIn("read as 'target_debuff_resist_pct'", run("ability_numbers", {"name": "Static Charge", "target_resist_pct": 25}))
        # ability damage, against the target's resist; uptime never over 100%
        gs = run("ability_numbers", {"name": "Ground Strike", "tier": 3, "spirit_power": 120, "target_spirit_resist_pct": 30})
        self.assertIn("Stomp Damage", gs)
        self.assertIn("target spirit resist", gs)
        rd = run("ability_numbers", {"name": "Radiant Daggers", "tier": 3, "cdr_pct": 60})
        self.assertNotIn("273%", rd)
        self.assertTrue(all(int(p) <= 100 for p in __import__("re").findall(r"= (\d+)% of the time", rd)))
        # executes are effects
        self.assertIn("execute", run("ability_numbers", {"name": "Killing Blow", "tier": 3}))
        # spirit-damage answers for Lash; Spellbreaker's proc against Ground Strike
        la = run("what_answers", {"hero": "Lash"})
        self.assertIn("Spirit Resilience", la)
        self.assertIn("what_answers effect 'spirit damage'", la)
        self.assertIn("Spirit Power", run("interaction", {"answer": "Spellbreaker", "source": "Ground Strike"}))
        # a hero's gun by its display name
        self.assertIn("Shiv's gun", run("lookup", {"name": "Busted Flush"}))
        # opinion: no internal source ids
        op = run("opinion", {"page": "economy_ahead_items", "find": "spend before"})
        self.assertNotRegex(op, r"\[(yt|rd)-")
        # calculator: loud assumptions, immunity in words, no near-infinite EHP, a damage mix, cuts say how
        cal = run("calculator", {"hero": "Celeste", "souls": 18500, "items": ["Mystic Expansion", "Tankbuster"],
                                 "candidates": ["Metal Skin"], "damage_mix": {"bullet": 54, "spirit": 40, "melee": 6},
                                 "assume": {"fight_s": 5}})
        self.assertIn("ABILITY TIERS NOT GIVEN", cal)
        self.assertIn("IMBUE TARGET NOT GIVEN", cal)
        self.assertIn("immune to bullets for the whole 5 s fight", cal)
        self.assertIn("EHP mix fight", cal)
        self.assertNotIn("58,489", cal)
        ok = run("calculator", {"hero": "Celeste", "souls": 18500, "items": ["Mystic Expansion"],
                                "imbue": ["Mystic Expansion:Radiant Daggers"], "ability_tiers": [3, 0, 2, 3]})
        self.assertNotIn("IMBUE TARGET NOT GIVEN", ok)
        self.assertIn("level ", ok)
        cut = CT.run_tool("calculator", {"hero": "Celeste", "items": ["Extra Spirit"], "full_report": True}, cap=500)
        self.assertIn("RESULT CUT", cut["content"])
        self.assertIn("candidates", cut["content"])
        self.assertIn("Heroes: ", CT.run_tool("calculator", {"hero": "Seveen"})["content"])

    def test_gap_report_calls_round2(self):
        """The tool calls that went wrong in data/reviews/*_context_gaps_test2.md (2026-12-13)."""
        def run(name, inp):
            r = CT.run_tool(name, inp)
            self.assertFalse(r["is_error"], r["content"])
            return r["content"]
        # a distance condition is on the effect (Bloodscent's isolation range)
        self.assertIn("no other enemy hero within 20 m", run("lookup", {"name": "Bloodscent"}))
        # no Reddit thread or comment ids in the opinion view
        op = run("opinion", {"page": "enemy_comp", "section": "dying to one hero"})
        self.assertNotRegex(op, r"\brd-|\bc:[a-z0-9]{5,}|reddit-[a-z]")
        # compare: one row per candidate; conditional resist explained; an active's heal is not EHP; melee resist counted
        cal = run("calculator", {"hero": "Celeste", "souls": 18400, "items": ["Spirit Shielding"],
                                 "candidates": ["Dispel Magic", "Rebuttal", "Spirit Resilience"],
                                 "damage_mix": {"bullet": 48, "spirit": 12, "melee": 39}, "ability_tiers": [1, 1, 1, 0]})
        self.assertIn("now, conditional: Spirit Shielding spirit resist 15%", cal)
        self.assertIn("heal from its active, if pressed: 250 HP (not in EHP)", cal)
        self.assertIn("melee resist % (after bullet resist) 0.0 -> 18.0", cal)
        self.assertLess(len(cal), 5000)
        # an enemy's Spirit Power from its items; thresholds at the build's tiers
        sb = run("ability_numbers", {"name": "Sticky Bomb", "tier": 2, "holder_items": ["Extra Spirit"],
                                     "holder_souls": 20000})
        self.assertIn("used: Spirit Power", sb)
        wa = run("what_answers", {"hero": "Bebop", "ability_tiers": [0, 2, 0, 0], "spirit_power": 10})
        self.assertIn("Sticky Bomb 185 at T2 clears it", wa)
        self.assertLess(len(wa), 7000)
        self.assertIn("Cold Front · slow", run("what_answers", {"hero": "Shiv", "hero_items": ["Cold Front"]}))
        self.assertLess(len(run("interaction", {"answer": "Unstoppable", "source": "Death Slam"})), 2000)
        self.assertIn("[text", run("interaction", {"answer": "Unstoppable", "source": "Death Slam", "detail": True}))

    def test_pickups_and_imbued_spirit_breakdown(self):
        """Pickups are an input; ability_numbers splits an imbued ability's Spirit Power into the stat
        panel (what a match record's tech_power measures), the conditional average and the imbue."""
        def run(name, inp):
            r = CT.run_tool(name, inp)
            self.assertFalse(r["is_error"], r["content"])
            return r["content"]
        sb = run("ability_numbers", {"name": "Sticky Bomb", "tier": 1, "holder_level": 21,
                                     "holder_items": ["Trophy Collector", "Enchanter's Emblem", "Healbane",
                                                      "Improved Spirit", "Enduring Speed", "Surge of Power",
                                                      "Tankbuster", "Mystic Regeneration"],
                                     "holder_imbue": ["Surge of Power:Sticky Bomb"], "holder_pickups": {"spirit_power": 2}})
        self.assertIn("Spirit Power 136.5 = stat panel 101.0 + conditional items averaged +7.5 [assumption] + "
                      "imbued on this ability +28.0 [file]", sb)
        cal = run("calculator", {"hero": "Bebop", "level": 21, "items": ["Healbane"], "pickups": {"health": 40}})
        self.assertIn("permanent pickups (input): health +40", cal)
        self.assertIn("stat panel", cal)
        bad = CT.run_tool("calculator", {"hero": "Bebop", "level": 21, "pickups": {"armor": 1}})
        self.assertTrue(bad["is_error"])
        self.assertIn("'pickups' is an object", bad["content"])

    def test_buy_moment_calls_round5(self):
        """The calls the buy-moment coaches complained about (data/buy_tests/m1_gaps.md, m2_gaps.md, 2026-12-14)."""
        def run(name, inp):
            r = CT.run_tool(name, inp)
            self.assertFalse(r["is_error"], r["content"])
            return r["content"]
        cel = ["Extra Regen", "Headshot Booster", "Mystic Expansion", "Opening Rounds"]
        # a locked ultimate: said, and it cannot clear an item's ability-hit threshold
        out = run("calculator", {"hero": "Celeste", "souls": 1848, "items": ["Extra Regen"],
                                 "ability_tiers": [0, 0, 1, -1], "candidates": ["Mystic Burst"]})
        self.assertIn("NOT UNLOCKED: Shining Wonder", out)
        self.assertIn("cleared by: none", out)
        out = run("calculator", {"hero": "Celeste", "souls": 1848, "items": ["Extra Regen"],
                                 "locked_abilities": [4], "candidates": ["Mystic Burst"]})
        self.assertIn("NOT UNLOCKED", out)
        self.assertIn("ABILITY TIERS NOT GIVEN", run("calculator", {"hero": "Celeste", "souls": 4000,
                                                                       "candidates": ["Extra Spirit"]}))
        # brief: one line per candidate, short; rows are alternatives; the step and the assumptions on the line
        inp = {"hero": "Celeste", "souls": 5717, "items": cel, "imbue": ["Mystic Expansion:Radiant Daggers"],
               "ability_tiers": [1, 0, 1, 0], "damage_mix": {"bullet": 65, "spirit": 30, "melee": 5},
               "candidates": ["Suppressor", "Spirit Shielding", "Spirit Lifesteal", "Battle Vest", "Rusted Barrel"],
               "brief": True}
        out = run("calculator", inp)
        self.assertLess(len(out), 1800)     # budget includes the debuff line and fight damage
        self.assertIn("do not add rows", out)
        rows = {ln[2:].split(" 1,")[0].split(" 800")[0]: ln for ln in out.splitlines() if ln.startswith("- ")}
        self.assertIn("debuff_uptime=1", rows["Suppressor"])
        self.assertIn("triggers=1", rows["Spirit Shielding"])
        self.assertIn("spending step, not the item", out)
        self.assertIn("not valued: spirit lifesteal", out)
        compact = run("calculator", dict(inp, brief=False))
        self.assertIn("CONDITIONAL GAIN", compact)
        self.assertIn("SPENDING STEP (not the item)", compact)
        self.assertIn("not valued in these numbers: spirit lifesteal", compact)
        out = run("calculator", {"hero": "Celeste", "souls": 14000, "items": cel, "ability_tiers": [2, 1, 1, 1],
                                 "candidates": ["Mystic Reverb", "Juggernaut", "Reactive Barrier"], "brief": True})
        self.assertIn("*unsettled: REVERB_TARGETS", out)
        self.assertIn("builds from Enduring Speed", out)
        self.assertIn("cc_taken=1", out)
        self.assertIn("look rounded", out)
        # shred figure alone is the whole shred
        out = run("calculator", {"hero": "Celeste", "souls": 16000, "items": cel, "target_hero": "Shiv",
                                 "target_items": ["Escalating Exposure"], "enemy_shred": {"spirit": 10},
                                 "candidates": ["Spirit Resilience"]})
        self.assertIn("target items not added", out)
        self.assertNotIn("8% + 10%", out)
        # what_answers at the shop: affordable first with the price, the rest on one line
        out = run("what_answers", {"hero": "Drifter", "budget": 2317, "owned_items": cel})
        self.assertIn("affordable now", out)
        self.assertIn("not affordable yet:", out)
        self.assertLess(len(out), 3500)
        # enemy thresholds at tier 0: the max-tier result shown too
        self.assertIn("at max tiers (T3)", run("what_answers", {"hero": "Victor"}))
        # lookup: upgrade path and what you pay
        out = run("lookup", {"name": "Rapid Recharge", "owned_items": ["Extra Charge"]})
        self.assertIn("builds from: Extra Charge", out)
        self.assertIn("you pay 2,400", out)
        out = run("ability_numbers", {"name": "Celeste/Radiant Daggers"})
        self.assertIn("Tier not given: 0 assumed", out)
        self.assertIn("NOT UNLOCKED", run("ability_numbers", {"name": "Celeste/Shining Wonder", "locked": True}))
        # Decay's damage type is said to be unstated, not 'a type the files do not name'
        out = run("what_answers", {"hero": "Shiv", "hero_items": ["Decay"]})
        self.assertIn("damage type not stated", out)

    def test_gap_report_calls_round4(self):
        """The tool calls that went wrong in data/reviews/*_context_gaps_test3.md (2026-12-13)."""
        def run(name, inp):
            r = CT.run_tool(name, inp)
            self.assertFalse(r["is_error"], r["content"])
            return r["content"]
        base = {"hero": "Celeste", "souls": 16460, "items": ["Spirit Shielding"], "ability_tiers": [1, 1, 1, 0],
                "candidates": ["Spirit Resilience", "Metal Skin"], "damage_mix": {"bullet": 40, "spirit": 52, "melee": 8}}
        # no enemy shred given: said; given as items or a figure: applied by the settled rule (12% - 8% = 4%)
        self.assertIn("NONE ASSUMED", run("calculator", base))
        att = run("calculator", dict(base, attacker_items=["Mystic Vulnerability"]))
        self.assertIn("spirit 8% -> your spirit resist 12.0% -> 4.0%", att)
        fig = run("calculator", dict(base, enemy_shred={"spirit": 8}))
        self.assertIn("-> 4.0%", fig)
        # an immunity candidate is flagged on its row and not ranked on EHP
        self.assertIn("Metal Skin", att)
        self.assertIn("[IMMUNITY: not ranked on EHP]", att)
        self.assertIn("immune to bullets 5.0 of 10 s", att)
        # equal EHP columns are printed once with why
        eq = run("calculator", {"hero": "Celeste", "souls": 18400, "items": ["Metal Skin"], "candidates": ["Fortitude"],
                                "ability_tiers": [1, 1, 1, 0]})
        self.assertIn("(the same: equal resist against these types)", eq)
        # what_answers by hero: no generic bullet list, no 'left out' line; the ranked lists behind the effect query
        sh = run("what_answers", {"hero": "Shiv"})
        self.assertLess(len(sh), 4000)
        self.assertNotIn("left out", sh)
        self.assertIn("Spellbreaker", sh)
        sd = run("what_answers", {"effect": "spirit damage"})
        self.assertIn("Mystic Vulnerability 8% (T2) — also shreds enemies' spirit resist", sd)
        self.assertNotIn("Warden", sd)                       # heroes' own resist is not a shop answer
        # interaction lists the source's damage even when the answer does nothing to it
        ds = run("interaction", {"answer": "Unstoppable", "source": "Death Slam"})
        self.assertIn("105", ds)
        self.assertIn("Unstoppable has no resist, immunity or damage cut against this spirit damage", ds)
        # argument names: aliases and a missing '_pct' are read and said
        self.assertIn("'target' read as 'source'", run("interaction", {"answer": "Metal Skin", "target": "Fixation"}))
        self.assertIn("'target_spirit_resist' read as 'target_spirit_resist_pct'",
                      run("ability_numbers", {"name": "Sticky Bomb", "tier": 2, "spirit_power": 100,
                                              "target_spirit_resist": 16}))
        # opinion: one section, near matches by title, names on every principle, no source tags of any shape
        op = run("opinion", {"page": "enemy_comp", "section": "spirit"})
        self.assertIn("section 'Enemy leans spirit'", op)
        self.assertLess(len(op), 6000)
        self.assertNotRegex(op, r"\[[a-z0-9]+(?:-[a-z0-9]+)+[^\]]*\](?!\()")
        un = run("opinion", {"page": "economy_ahead_items", "section": "unspent souls"})
        whos = [ln for ln in un.splitlines() if ln.startswith("- **Who says it**")]
        self.assertTrue(whos)
        self.assertTrue(all("named:" in ln or "no named creator" in ln for ln in whos), whos)
        self.assertNotIn("names: 'find'", un)
        for page in CT.OPINION_PAGES:
            text = CT._strip_ids(CT._read(os.path.join(CT.SITUATIONS, page + ".md")))
            self.assertNotRegex(text, r"\[\s*(?:yt-|rd-|c:|reddit-|[a-z0-9]+-[a-z0-9-]+\s*[,\]])", page)

    def test_definitions_are_deterministic(self):
        self.assertEqual(json.dumps(CT.definitions()), json.dumps(CT.definitions()))
        self.assertEqual([d["name"] for d in CT.definitions()], sorted(CT.FUNCS))


MATCH = os.path.join(ROOT, "data", "matches", "153174882.json")
RECORDS = [os.path.join(ROOT, "data", "matches", f"{m}.json") for m in ("153174882", "154070738", "152801168")]


@unittest.skipUnless(all(os.path.exists(p) for p in RECORDS)
                     and os.path.exists(os.path.join(ROOT, "data", "api_assets", "items.json")),
                     "match records not local (data/ is gitignored)")
@needs_game
class SheetToolAgreementTests(unittest.TestCase):
    """Hero sheets (ontology/heroes/*.md) and ability_numbers state the same base and per-tier numbers for every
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
class CalculatorRound6Tests(unittest.TestCase):
    """Match 3 (Venator, 2026-12-14): the calculator's low end, threshold items against the enemy's real hits,
    slots, weapon-scaled ability damage."""

    @classmethod
    def setUpClass(cls):
        from calc import deadlock_calc as C
        cls.C = C
        cls.D = C.Data(C.DEFAULT_DATA)

    def test_low_end_never_above_headline(self):
        """For every shop item bought onto a mid-game build, the worse-end gain never beats the headline gain
        (Colossus printed 'low end +3,361' under a headline of +2,457)."""
        C, D = self.C, self.D
        hk = D.find_hero("Venator")
        items = [D.find_item(n) for n in ("Titanic Magazine", "Headshot Booster", "Extra Charge", "Battle Vest")]
        boons, tiers = D.boons_from_souls(22500), (3, 2, 2, 1)
        kw = {}
        base = C.compute(D, hk, items, boons, tiers, **kw)
        bad, checked = [], 0
        for ck, it in D.shop.items():
            res = C._candidate(D, items, it["Name"])[1]
            if isinstance(res, str):
                continue
            an = C.analyze_candidate(D, hk, items, boons, tiers, kw, base, ck, res)
            for n, lo in an["low"].items():
                g = an["gains"].get(n, 0)
                checked += 1
                if (g >= 0 and lo > g + 1e-6) or (g < 0 and lo < g - 1e-6):
                    bad.append((it["Name"], n, round(g), round(lo)))
        self.assertGreater(checked, 100)
        self.assertEqual(bad, [])

    def test_weapon_scaled_grenade(self):
        """Venator's grenade scales with bonus weapon damage: 35 + 1 x bonus weapon damage %."""
        C, D = self.C, self.D
        hk = D.find_hero("Venator")
        R = C.compute(D, hk, [D.find_item("Titanic Magazine")], 0, (0, 0, 0, 0), no_invest=True)
        g = next(a for a in R["abilities"] if a["slot"] == "1")
        row = next(d for d in g["damage"] if d["key"] == "Damage")
        self.assertEqual(row["dtype"], "bullet")
        wp = R["weapon_pct"]
        self.assertAlmostEqual(row["value"], 35 + wp, places=3)
        self.assertGreater(wp, 0)

    def test_spellbreaker_reads_enemy_hits(self):
        out = CT.run_tool("calculator", {"hero": "Venator", "level": 27, "items": ["Titanic Magazine"],
                                         "ability_tiers": [3, 2, 2, 1], "target_hero": "Seven",
                                         "target_tiers": [0, 0, 0, 3], "candidates": ["Spellbreaker"], "brief": True})["content"]
        self.assertIn("Seven", out.split("Spellbreaker", 1)[1])
        self.assertNotIn("enemy_spirit_hit=300", out)
        out = CT.run_tool("calculator", {"hero": "Venator", "level": 27, "items": ["Titanic Magazine"],
                                         "candidates": ["Spellbreaker"], "brief": True, "ability_tiers": [1, 1, 1, 0]})["content"]
        self.assertIn("DEFAULT", out)

    def test_channel_line(self):
        out = CT.run_tool("what_answers", {"hero": "Seven", "ability_tiers": [0, 0, 0, 3], "budget": 6400})["content"]
        line = next(l for l in out.splitlines() if l.startswith("CHANNEL Storm Cloud"))
        self.assertIn("14 s at T3", line)
        self.assertIn("line of sight", line)
        self.assertIn("Cursed Relic", line)
        self.assertIn("Silence Wave does not", line)

    def test_health_rank_says_what_it_ranks(self):
        text = CT._read(os.path.join(ROOT, "ontology", "heroes", "venator.md"))
        line = next(l for l in text.splitlines() if "base health" in l and "of 45" in l and "level 1" in l)
        self.assertIn("health per boon", line)
        self.assertIn("at 30 boons", line)

    def test_free_slots(self):
        args = {"hero": "Venator", "level": 27, "items": ["Titanic Magazine", "Extra Health"],
                "ability_tiers": [3, 2, 2, 1], "candidates": ["Colossus", "Silencer"], "brief": True, "free_slots": 0}
        out = CT.run_tool("calculator", args)["content"]
        col = next(l for l in out.splitlines() if l.startswith("- Colossus"))
        sil = next(l for l in out.splitlines() if l.startswith("- Silencer"))
        self.assertIn("takes its component's slot", col)
        self.assertIn("NO FREE SLOT", sil)
        out = CT.run_tool("calculator", dict(args, sell="Titanic Magazine"))["content"]
        sil = next(l for l in out.splitlines() if l.startswith("- Silencer"))
        self.assertIn("net of selling Titanic Magazine", sil)


@needs_game
@needs_assets
@unittest.skipUnless(all(os.path.exists(p) for p in RECORDS), "match records not local (data/ is gitignored)")
class RecordCheckTests(unittest.TestCase):
    """The calculator's stat panel against the three local match records (calc/record_check.py)."""

    @classmethod
    def setUpClass(cls):
        from calc import record_check as RC
        cls.RC = RC
        cls.D = RC.C.Data(RC.C.DEFAULT_DATA)
        cls.AS = RC.Assets()
        cls.rows = [r for p in RECORDS for r in RC.rows_for(cls.D, cls.AS, p)]
        cls.tab, cls.detail = RC.summarize(cls.D, cls.AS, cls.rows)

    def test_agreement_does_not_regress(self):
        self.assertEqual(len(self.rows), self.RC.C.RECORD_CHECK_SAMPLES,
                         "the records changed: update RECORD_CHECK_SAMPLES in calc/deadlock_calc.py (it is printed "
                         "in every calculator report)")
        exact = {lab: c["exact"] + c["within rounding"] for lab, c in self.tab.items()}
        self.assertGreaterEqual(exact["spirit power"], 255)
        self.assertGreaterEqual(exact["weapon damage %"], 195)
        self.assertGreaterEqual(exact["max health"], 260)
        for lab, c in self.tab.items():
            self.assertLessEqual(c["unexplained"], 20, f"{lab}: {c['unexplained']} unexplained of {len(self.rows)} "
                                 f"samples (limit 20; list them with python calc/record_check.py)")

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
            response([tool_use("r1", "what_answers", {"hero": "Drifter"}),
                      tool_use("r2", "opinion", {"page": "enemy_comp", "section": "Heavy healing"})], "tool_use"),
            response([{"type": "text", "text": "# Review\nfine"}], "end_turn")])
        res = CL.tool_loop(body, fake, CT.run_tool, max_tool_rounds=8, tail_ttl="5m")
        self.assertEqual(res["text"], "# Review\nfine")
        self.assertFalse(any(c["is_error"] for c in res["calls"]), res["calls"])
        self.assertEqual(breakpoints(fake.requests[1]), 3)


def run(name, inp):
    """One tool call through the coach's tool runner; fails on a tool error."""
    r = CT.run_tool(name, inp)
    if r["is_error"]:
        raise AssertionError(r["content"])
    return r["content"]


@needs_game
class CalculatorRound7Tests(unittest.TestCase):
    """Match 3 (Venator vs Seven, data/buy_tests/match3_round3/gaps.md, 2026-12-14): items valued for what
    they deny, silence vs channel, melee in the fight, upgrade families."""

    M5 = {"hero": "Venator", "level": 30,
          "items": ["Restorative Shot", "Extra Health", "Titanic Magazine", "Fleetfoot", "Berserker", "Spellslinger",
                    "Close Quarters", "Swift Striker", "Battle Vest", "Spirit Resilience", "Rapid Recharge"],
          "ability_tiers": [3, 3, 1, 3], "free_slots": 1, "target_hero": "Seven", "target_souls": 43000,
          "target_items": ["Opening Rounds", "Cultist Sacrifice", "Battle Vest", "Enchanter's Emblem", "Healbane",
                           "Spirit Lifesteal", "Mystic Expansion", "Superior Duration", "Rapid Recharge",
                           "Escalating Exposure", "Boundless Spirit", "Spirit Burn"],
          "target_tiers": [3, 2, 3, 3], "brief": True}

    def rows(self, cands):
        out = run("calculator", dict(self.M5, candidates=cands))
        return {ln[2:].split(" ")[0]: ln for ln in out.splitlines() if ln.startswith("- ")}

    def test_silencer_debuff_and_denial_against_seven(self):
        r = self.rows(["Silencer", "Inhibitor", "Colossus"])
        self.assertIn("DEBUFF ON SEVEN: its spirit damage -25%", r["Silencer"])
        self.assertIn("while it is on him", r["Silencer"])
        self.assertIn("DENIES silence", r["Silencer"])
        self.assertIn("Static Charge", r["Silencer"])
        self.assertIn("not established", r["Silencer"])
        self.assertNotIn("crowd control", r["Silencer"].split("DENIES")[0])
        self.assertIn("DEBUFF ON SEVEN: all its damage -30%", r["Inhibitor"])
        self.assertNotIn("DEBUFF", r["Colossus"])

    def test_cut_and_deny_items(self):
        from calc import deadlock_calc as C
        D = C.Data(C.DEFAULT_DATA)
        import argparse
        a = argparse.Namespace(target="Seven", target_items=["Mystic Burst"], target_souls=43000, target_tiers="3,2,3,3")
        eh = C.parse_enemy_hits(D, a, 43000, dict((k, v[0]) for k, v in C.ASSUMPTIONS.items()))
        for name in ("Knockdown", "Silence Wave", "Cursed Relic", "Disarming Hex"):
            self.assertTrue(C.deny_words(D, D.find_item(name), eh).startswith("DENIES"), name)
        self.assertIn("disarm", C.deny_words(D, D.find_item("Disarming Hex"), eh))
        self.assertNotIn("not established", C.deny_words(D, D.find_item("Silence Wave"), eh))

    def test_silence_vs_channel_interaction(self):
        out = run("interaction", {"answer": "Silencer", "source": "Storm Cloud"})
        self.assertIn("NOT ESTABLISHED: whether a silence interrupts an ability already channelling", out)
        out = run("interaction", {"answer": "Silence Wave", "source": "Storm Cloud"})
        self.assertIn("does not interrupt Storm Cloud", out)
        out = run("interaction", {"answer": "Cursed Relic", "source": "Storm Cloud"})
        self.assertIn("interrupts", out)

    def test_melee_counted_and_family(self):
        out = run("calculator", {"hero": "Venator", "souls": 5800, "items": ["Extra Health"],
                                 "ability_tiers": [0, 2, 0, 0], "candidates": ["Melee Charge"], "brief": True})
        self.assertIn("melee_hits=1", out)
        self.assertIn("fight damage +", out)
        out = run("calculator", {"hero": "Venator", "souls": 30000, "items": ["Extra Health"],
                                 "ability_tiers": [1, 1, 1, 1], "candidates": ["Fortitude", "Colossus"], "brief": True})
        self.assertEqual(out.count("SHARES your Extra Health"), 2)
        self.assertIn("same family: Colossus", run("lookup", {"name": "Fortitude"}))

    def test_what_answers_leads_with_threat(self):
        out = run("what_answers", {"hero": "Seven", "budget": 7866, "owned_items": ["Extra Health"],
                                   "ability_tiers": [3, 2, 3, 3]})
        self.assertLess(out.index("THREAT"), out.index("Answers to its effects"))
        self.assertLess(out.index("CHANNEL Storm Cloud"), out.index("Answers to its effects"))
        minor = [ln for ln in out.splitlines() if ln.startswith("Minor (")]
        self.assertTrue(minor)
        self.assertNotIn("T2 slow", out.split("Minor (")[0])

    def test_weapon_scaling_wording(self):
        out = run("ability_numbers", {"name": "Gutshot", "weapon_damage_pct": 26})
        self.assertIn("per 1% bonus weapon damage", out)
        self.assertNotIn("x bonus weapon damage %", out)


if __name__ == "__main__":
    unittest.main()
