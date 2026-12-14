"""The request builder on saved Snapshots: every section renders, --without drops exactly its block, an
off-by-default section appears with --with, the request is deterministic. Needs only tracked files
(eval/fixtures/snapshots/, ontology/, playbook/, stats/matchups.json): no game data, no screenshots.

    python -X utf8 -m unittest eval.test_sections
"""
import glob
import json
import os
import unittest

from coach import request as RQ
from coach import sections as S
from coach import snapshot as SNAP

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = sorted(glob.glob(os.path.join(HERE, "fixtures", "snapshots", "*.json")))


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load(name):
    return read(os.path.join(HERE, "fixtures", "snapshots", name))


def blocks(req):
    """{section name: its wrapped text} from a built request."""
    text = "\n\n".join([req["system"], req["match"], req["turn"]])
    out = {}
    for n in req["sections"]:
        start = text.index(f"<{n} kind=")
        out[n] = text[start:text.index(f"</{n}>", start) + len(n) + 3]
    return out


class Fixtures(unittest.TestCase):
    def test_fixtures_present(self):
        self.assertGreaterEqual(len(FIXTURES), 2)

    def test_round_trip(self):
        for p in FIXTURES:
            s = read(p)
            self.assertEqual(json.loads(json.dumps(s)), s)
            for key in ("version", "at", "me", "plan", "allies", "enemies", "score", "deaths", "damage_taken",
                        "coverage", "stakes", "unknown"):
                self.assertIn(key, s, f"{os.path.basename(p)}: {key}")

    def test_no_build_title_or_player_names(self):
        for p in FIXTURES:
            s = read(p)
            self.assertNotIn("title", s["plan"])
            text = json.dumps(s).lower()
            for word in ("account", "steam", "match_id"):
                self.assertNotIn(word, text)


class Sections(unittest.TestCase):
    def test_every_section_renders(self):
        for p in FIXTURES:
            ctx = S.Ctx(read(p))
            for name, sec in S.SECTIONS.items():
                with self.subTest(fixture=os.path.basename(p), section=name):
                    out = sec["fn"](ctx)
                    self.assertTrue(out is None or (isinstance(out, str) and out.strip()))

    def test_default_sections_all_present_on_a_full_moment(self):
        req = RQ.build("live_buy", S.Ctx(load("venator_shop_alive.json")))
        want = [n for n in S.MODES["live_buy"]["sections"] if S.SECTIONS[n]["default"]]
        self.assertEqual(req["sections"], want)

    def test_without_removes_exactly_its_block(self):
        ctx = S.Ctx(load("venator_shop_alive.json"))
        full = RQ.build("live_buy", ctx)
        fb = blocks(full)
        for name in full["sections"]:
            with self.subTest(section=name):
                req = RQ.build("live_buy", ctx, without=[name])
                self.assertEqual(req["sections"], [n for n in full["sections"] if n != name])
                b = blocks(req)
                self.assertNotIn(f"<{name} kind=", req["system"] + req["match"] + req["turn"])
                self.assertEqual(b, {n: t for n, t in fb.items() if n != name})

    def test_off_by_default_appears_with_with(self):
        ctx = S.Ctx(load("venator_shop_alive.json"))
        base = RQ.build("live_buy", ctx)
        off = [n for n in S.MODES["live_buy"]["sections"] if not S.SECTIONS[n]["default"]]
        self.assertIn("measured.matchups", off)
        self.assertIn("method.book", off)
        for name in off:
            with self.subTest(section=name):
                self.assertNotIn(name, base["sections"])
                req = RQ.build("live_buy", ctx, with_=[name])
                self.assertIn(name, req["sections"])
                self.assertIn(f"<{name} kind=\"{S.SECTIONS[name]['kind']}\">", req["system"] + req["match"])
                self.assertIn(f"- {name} (", req["system"])          # the "what each block is" line

    def test_matchups_names_each_enemy(self):
        s = load("venator_shop_alive.json")
        text = S.SECTIONS["measured.matchups"]["fn"](S.Ctx(s))
        for e in s["enemies"]:
            self.assertIn(f"vs {e['hero']}:", text)

    def test_deterministic(self):
        for p in FIXTURES:
            s = read(p)
            a = RQ.text(RQ.build("live_buy", S.Ctx(s)))
            b = RQ.text(RQ.build("live_buy", S.Ctx(json.loads(json.dumps(s)))))
            self.assertEqual(a, b)

    def test_cache_order(self):
        req = RQ.build("live_buy", S.Ctx(load("venator_shop_alive.json")))
        tiers = [S.SECTIONS[n]["cache"] for n in req["sections"]]
        self.assertEqual(tiers, sorted(tiers, key=S.TIERS.index))
        body = RQ.body(req, "claude-sonnet-5-5")
        self.assertIn("cache_control", body["system"][0])
        self.assertIn("cache_control", body["messages"][0]["content"][0])

    def test_unknown_section_name(self):
        with self.assertRaises(KeyError):
            S.mode_sections("live_buy", with_=["no.such.section"])

    def test_candidates_capped_and_unranked(self):
        for p in FIXTURES:
            text = S.SECTIONS["items.candidates"]["fn"](S.Ctx(read(p))) or ""
            rows = [ln for ln in text.splitlines() if ln.startswith("- ")]
            self.assertLessEqual(len(rows), S.MAX_CANDIDATES)

    def test_brief_body_only(self):
        self.assertNotIn("Status:", RQ.brief("live_buy"))


class Rules(unittest.TestCase):
    def test_respawn_table(self):
        # ontology/mechanics/macro.md, Respawn time: 8 s to 5:00, 38 s at 20:00, 70 s at 30:00, 85 s at 40:00
        self.assertEqual([SNAP.respawn_s(t) for t in (0, 300, 1200, 1800, 2400)], [8, 8, 38, 70, 85])
        self.assertEqual(SNAP.respawn_s(750), 23)                 # halfway between 5:00 and 20:00
        self.assertIsNone(SNAP.respawn_s(None))

    def test_richer_extra(self):
        self.assertEqual(SNAP.richer_extra_s(500, 50), 0)         # before 10:00: none
        self.assertEqual(SNAP.richer_extra_s(1500, 20), 22)       # 25:00, 20% richer: all of it
        self.assertEqual(SNAP.richer_extra_s(2000, -10), 0)       # poorer: none
        self.assertEqual(SNAP.richer_extra_s(600, 20), 6)         # 10:00: the smallest


RECORD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "matches", "154141192.json")


@unittest.skipUnless(os.path.exists(RECORD), "match record not on disk (data/ is not in git)")
class FromRecord(unittest.TestCase):
    """The second producer: the same Snapshot shape from a match record at a time, nothing after it."""

    @classmethod
    def setUpClass(cls):
        from game import record as REC
        cls.raw = REC.load(RECORD)
        cls.snap = SNAP.from_record(cls.raw, "Venator", 2065)

    def test_same_shape_as_the_screen(self):
        scr = load("venator_shop_alive.json")
        self.assertEqual(set(scr) - {"version"}, set(self.snap) - {"version"})
        self.assertLessEqual(set(scr["me"]) - {"max_health_read"}, set(self.snap["me"]))
        self.assertEqual(self.snap["at"]["source"], "record")
        json.dumps(self.snap)

    def test_as_of_t(self):
        s = self.snap
        self.assertNotIn("Silencer", s["me"]["items"])          # bought at 34:27, two seconds later
        self.assertEqual(s["deaths"]["count"], 5)
        self.assertTrue(all(p["rows"] is None and p["killer"] for p in s["deaths"]["panels"]))
        self.assertEqual(s["damage_taken"]["window"]["to_s"], 1980)  # the last damage sample before 34:25

    def test_renders(self):
        req = RQ.build("live_buy", S.Ctx(self.snap))
        text = RQ.text(req)
        self.assertIn("Cut from the match record", text)
        self.assertIn("killer only", text)
        self.assertNotIn("screen rounds", text)


class CoverageClasses(unittest.TestCase):
    """What a player means by each class (step 5): lockdown stops an enemy acting or moving; cleanse or protection
    removes or blocks it on yourself or allies; sustain is healing or lifesteal in a fight."""

    def kit(self, hero, ability):
        return dict(SNAP.kit_jobs(hero))[ability]

    def test_own_unstoppable_while_casting_is_not_protection(self):
        self.assertNotIn("cleanse", self.kit("Rem", "Naptime"))
        self.assertNotIn("cleanse", self.kit("Billy", "Chain Gang"))
        self.assertIn("cleanse", self.kit("Kelvin", "Frozen Shelter"))       # removes debuffs on allies
        for it in ("Dispel Magic", "Unstoppable", "Divine Barrier", "Indomitable"):
            self.assertIn("cleanse", SNAP.item_jobs(it), it)
        for it in ("Debuff Reducer", "Spellbreaker", "Weighted Shots"):    # shorter debuffs only
            self.assertNotIn("cleanse", SNAP.item_jobs(it), it)

    def test_one_off_heals_are_not_sustain(self):
        self.assertNotIn("sustain", SNAP.item_jobs("Healbane"))           # heal on a kill
        self.assertNotIn("sustain", SNAP.item_jobs("Dispel Magic"))       # heal on a purge
        self.assertIn("sustain", SNAP.item_jobs("Bullet Lifesteal"))
        self.assertIn("anti_heal", SNAP.item_jobs("Healbane"))

    def test_soft_cc_is_not_lockdown(self):
        self.assertNotIn("lockdown", SNAP.item_jobs("Slowing Hex"))
        self.assertIn("lockdown", SNAP.item_jobs("Knockdown"))
        self.assertIn("lockdown", self.kit("Rem", "Naptime"))             # the sleep

    def test_line_is_short(self):
        cov = {"sustain": [{"hero": "x", "source": f"I{n}"} for n in range(7)] + [{"hero": "y", "source": "I0"}]}
        self.assertIn("I0 x2, I1, I2, I3, +3 more", S.coverage_line(cov))


if __name__ == "__main__":
    unittest.main()
