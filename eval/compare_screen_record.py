"""Reader check: the Snapshot read from the screen against the Snapshot cut from the match record.

Usage: python -X utf8 -I eval/compare_screen_record.py [snapshot.json ...]
Default: data/buy_tests/sections_v3/*/*.snapshot.json (14 shop moments of three matches). The record is picked by
the snapshot's hero (RECORDS below). Each field is compared at the game time the screen read it: own souls, items,
level and deaths at the shop's time; own tiers at the time each column of the upgrade panel was read (also one
ability at a time, "own tier, each"); each enemy's items at the time of that column's read; enemy souls, enemy
tiers and the team gap at the board read.

A difference is put in one of these:
- timing: the screen value equals the record at the shop time though the read was older, or the record changes
  within EDGE_S seconds of the read;
- between samples: souls only: the record has net worth every 3-5 minutes; the screen value lies between the
  record's values at the samples either side (plus the board's 1k rounding), so the record cannot say;
- differs: anything else; the line says what, for a person to put down to the reader or to from_record.
Facts only; no scores.
"""
import glob
import os
import sys

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from coach import snapshot as SNAP  # noqa: E402
from game import catalog  # noqa: E402
from game import record as REC  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORDS = {"Venator": "154141192", "Seven": "154153943", "Bebop": "154159841"}
HUD_SLACK = 50             # souls in hand: the HUD is exact; the record's estimate rounds
EDGE_S = 5                 # a change within this many seconds of a read counts as timing
GAP_SLACK = 0              # the screen's gap range already holds the board's rounding


def board_round(v):
    """The board shows souls as 5.7k under 10k and 15k above: half a step either way."""
    return 50 if v < 10000 else 500


def mmss(t):
    return "?" if t is None else f"{int(t) // 60}:{int(t) % 60:02d}"


class Record:
    def __init__(self, mid, hero, D):
        self.raw = REC.load(REC.record_path(mid))
        self.hero, self.D, self.cache = hero, D, {}
        names = catalog.get().hero_names_by_id
        self.player = {names.get(p["hero_id"]): p for p in self.raw["match_info"]["players"]}
        self.team = self.player[hero]["team"]

    def at(self, t):
        t = int(round(t))
        if t not in self.cache:
            self.cache[t] = SNAP.from_record(self.raw, self.hero, t, self.D)
        return self.cache[t]

    def worth_range(self, hero, t, slack=0):
        lo, hi = REC.stat_bracket(self.player[hero], "net_worth", t)
        return min(lo, hi) - slack, max(lo, hi) + slack

    def gap_range(self, t):
        lo = hi = 0
        for h, p in self.player.items():
            a, b = REC.stat_bracket(p, "net_worth", t)
            sign = 1 if p["team"] == self.team else -1
            lo += min(sign * a, sign * b)
            hi += max(sign * a, sign * b)
        return lo, hi


def compare(scr, R):
    """[(field, verdict, detail)]: verdict True (agrees), 'timing', 'between samples', False (differs), None (not
    read on the screen)."""
    out = []
    t = scr["at"]["clock_s"]
    tb = scr["at"].get("board_clock_s")
    tb = t if tb is None else tb
    now, board = R.at(t), R.at(tb)

    def add(field, a, b, b_other=None, close=lambda a, b: a == b, who="", edge=None):
        pre = f"{who}: " if who else ""
        if a is None:
            out.append((field, None, pre + "not read on screen"))
        elif close(a, b):
            out.append((field, True, ""))
        elif b_other is not None and close(a, b_other):
            out.append((field, "timing", f"{pre}screen {a} = the record at the shop time; at the read {b}"))
        elif edge is not None and any(close(a, x) for x in edge):
            out.append((field, "timing", f"{pre}screen {a} = the record within {EDGE_S} s of the read; at the read {b}"))
        else:
            out.append((field, False, f"{pre}screen {a}, record {b}"))

    me, rm = scr["me"], now["me"]
    # own souls in hand: the HUD exact; the record = net worth (between samples) - held items
    s, rs = me["souls_in_hand"], rm["souls_in_hand"]
    if s is not None and abs(s - rs) > HUD_SLACK:
        held = rm["net_worth"] - rs
        lo, hi = R.worth_range(me["hero"], t)
        if lo - held - HUD_SLACK <= s <= hi - held + HUD_SLACK:
            out.append(("own souls in hand", "between samples",
                        f"screen {s:,}, record {rs:,} (samples either side give {lo - held:,} to {hi - held:,})"))
        else:
            out.append(("own souls in hand", False, f"screen {s:,}, record {rs:,} (samples either side give "
                                                    f"{lo - held:,} to {hi - held:,})"))
    else:
        add("own souls in hand", s, rs, close=lambda a, b: abs(a - b) <= HUD_SLACK)
    add("own items", sorted(me["items"]) if not me.get("items_unread") else None, sorted(rm["items"]))
    add("own slots usable", (me["slots"] or {}).get("usable"), rm["slots"]["usable"])
    if me["level"] is not None and me["level"] != rm["level"]:
        lo, hi = R.worth_range(me["hero"], t)
        lv = lambda w: sum(1 for r in R.D.souls_rows if r["RequiredSouls"] <= w - REC.START_SOULS)
        if lv(lo) <= me["level"] <= lv(hi):
            out.append(("own level", "between samples", f"screen {me['level']}, record {rm['level']} (samples "
                                                         f"either side give {lv(lo)} to {lv(hi)})"))
        else:
            add("own level", me["level"], rm["level"])
    else:
        add("own level", me["level"], rm["level"])
    st = [a["tier"] for a in me["abilities"]]
    # each ability at the time its column was last read (age_s; older snapshots have one age for all four)
    tas = [t - (a.get("age_s") if a.get("age_s") is not None else me.get("abilities_age_s") or 0)
           for a in me["abilities"]]
    tier_at = lambda i, x: R.at(x)["me"]["abilities"][i]["tier"]
    tiers = lambda d=0: [tier_at(i, x + d) for i, x in enumerate(tas)]
    add("own tiers", None if any(x is None for x in st) else st, tiers(), [tier_at(i, t) for i in range(len(st))],
        edge=[tiers(-EDGE_S), tiers(EDGE_S)])
    for i, a in enumerate(me["abilities"]):          # the same, one ability at a time
        add("own tier, each", a["tier"], tier_at(i, tas[i]), tier_at(i, t), who=a["name"],
            edge=[tier_at(i, tas[i] - EDGE_S), tier_at(i, tas[i] + EDGE_S)])
    rb = {e["hero"]: e for e in board["enemies"]}
    rn = {e["hero"]: e for e in now["enemies"]}
    for e in scr["enemies"]:
        h = e["hero"]
        if h not in rb:
            out.append(("enemy items", False, f"{h} not in the record's enemies"))
            continue
        ti = t - (e.get("items_age_s") or 0)
        items_at = lambda x: sorted({y["hero"]: y for y in R.at(x)["enemies"]}[h]["items"])
        ri = items_at(ti)
        add("enemy items", sorted(e["items"]) if e.get("items") is not None else None, ri,
            sorted(rn[h]["items"]), who=h, edge=[items_at(ti - EDGE_S), items_at(ti + EDGE_S)])
        if out[-1][1] in (False, "timing"):
            miss, extra = sorted(set(ri) - set(e["items"])), sorted(set(e["items"]) - set(ri))
            out[-1] = (out[-1][0], out[-1][1], f"{h} (read {mmss(ti)}): screen lacks {miss}, has {extra} extra"
                       + (" (equal to the record at the shop time)" if out[-1][1] == "timing" else ""))
        a = e.get("souls")
        if a is not None and abs(a - rb[h]["souls"]) > board_round(a):
            lo, hi = R.worth_range(h, tb, board_round(a))
            v = "between samples" if lo <= a <= hi else False
            out.append(("enemy souls", v, f"{h}: screen {a:,}, record {rb[h]['souls']:,} (samples either side "
                                          f"{lo + board_round(a):,} to {hi - board_round(a):,})"))
        else:
            add("enemy souls", a, rb[h]["souls"], who=h, close=lambda x, y: abs(x - y) <= board_round(x))
        tt = t - (e.get("tiers_age_s") or 0)
        add("enemy tiers", e.get("tiers"), {x["hero"]: x for x in R.at(tt)["enemies"]}[h]["tiers"],
            rn[h]["tiers"], who=h)
    sc = scr["score"]
    g = sc.get("gap_range")
    if g and not (g[0] - GAP_SLACK <= board["score"]["gap"] <= g[1] + GAP_SLACK):
        lo, hi = R.gap_range(tb)
        v = "between samples" if lo <= g[1] + GAP_SLACK and g[0] - GAP_SLACK <= hi else False
        out.append(("team soul gap", v, f"screen {g[0]:+,} to {g[1]:+,}, record {board['score']['gap']:+,} "
                                        f"(samples either side {lo:+,} to {hi:+,})"))
    else:
        add("team soul gap", g, board["score"]["gap"], close=lambda a, b: a[0] - GAP_SLACK <= b <= a[1] + GAP_SLACK)
    add("deaths so far", scr["deaths"]["count"], now["deaths"]["count"], board["deaths"]["count"])
    return out


VERDICT = {True: "agree", "timing": "timing", "between samples": "between samples", False: "differ",
           None: "not read"}


def main(argv):
    paths = argv or sorted(glob.glob(os.path.join(ROOT, "data", "buy_tests", "sections_v3", "*", "*.snapshot.json")))
    D = SNAP.SR.C.Data(SNAP.SR.C.DEFAULT_DATA)
    recs, tally = {}, {}
    for path in paths:
        scr = SNAP.load(path)
        hero = scr["me"]["hero"]
        mid = RECORDS.get(hero)
        if not mid:
            print(f"{os.path.basename(path)}: no record for {hero}")
            continue
        R = recs.setdefault(mid, Record(mid, hero, D))
        name = os.path.relpath(path, ROOT).replace("\\", "/")
        print(f"\n{name}: {hero}, shop {mmss(scr['at']['clock_s'])}, board read {mmss(scr['at'].get('board_clock_s'))}")
        for field, v, detail in compare(scr, R):
            c = tally.setdefault(field, dict.fromkeys(VERDICT.values(), 0))
            c[VERDICT[v]] += 1
            if v is not True:
                print(f"  {field}: {VERDICT[v].upper()}" + (f" - {detail}" if detail else ""))
    print("\nPer field: " + " / ".join(VERDICT.values()))
    for field, c in tally.items():
        print(f"  {field:<18} " + " / ".join(f"{c[k]:>2}" for k in VERDICT.values()))


if __name__ == "__main__":
    main(sys.argv[1:])
