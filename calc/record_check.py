"""record_check.py - the calculator against the match record's measured stats.

deadlock-api match records carry, per player and stats sample, the hero's measured `tech_power` (Spirit Power),
`weapon_power` (weapon damage bonus, percent points) and `max_health`, plus the level, the items bought (with imbue
targets), the ability upgrades and permanent pickups (`power_up_buffs`). This script rebuilds the calculator's
inputs from the record at each sample, runs deadlock_calc.compute, compares the calculator's stat-panel numbers
(R["panel"]: no conditional item effects, no imbues) with the measured ones, and sorts every mismatch by cause.

    python -X utf8 -I calc/record_check.py --all                      # every data/matches/<digits>.json
    python -X utf8 -I calc/record_check.py data/matches/154070738.json --hero Lash --rows
    python -X utf8 -I calc/record_check.py --all --set INVESTMENT_INTERPOLATE=True   # test an open setting
    python -X utf8 -I calc/record_check.py --all --legacy --no-pickups   # the old comparison (fight averages)

What the measured fields are (established on these records, see calc/README.md "Checked against match records"):
stat-panel values at the sample instant, floored to an integer; permanent pickups included; imbue bonuses not
included (they are per ability); item effects that depend on the hero's own state at that instant included when
on (own HP above a threshold, stacks, buffs), effects that depend on a target or a distance not included.

Causes, tried in this order for a sample that does not match:
  own-state item  the difference equals the full value of one or more held items whose bonus depends on the
                  hero's own state (Battle Vest, Hollow Point, Enchanter's Emblem, Cultist Sacrifice ...): on
                  at that instant. Not a calculator error; the calculator's fight numbers weight these by an
                  assumption.
  investment lag  the difference equals the investment bonus step of item(s) bought in the last 60 s: the record
                  shows item stats at once but the investment step later. The record cannot say why.
  pickup timing   the difference equals pickups taken in the last 30 s.
  partial stacks  a stacking or ramping own-state item explains part of the difference (stack count unknown).
  hero ability    the measured value is higher and one of the hero's abilities has a key in the game files that
                  raises this stat (a self buff such as Paige's Plot Armor, a per-kill stack such as Vindicta's
                  Assassinate or Drifter's Bloodscent): not modelled on the calculator's panel.
  dead at sample  none of the above, and the hero was dead at the sample (values recorded while dead often differ).
  unexplained     listed with the build, for a person to look at.
Inputs from the record use data_tools/match_facts.py's rules (bought <= t, not sold <= t, components consumed by a
held upgrade); level = the sample's `level`; ability tiers from `upgrade_info >> 16`; pickups = permanent
`power_up_buffs` taken <= t. Standard library only; no network. Without a local record it says so and exits 0.
"""
import argparse, ast, itertools, json, os, re, sys
from collections import Counter

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
from calc import deadlock_calc as C  # noqa: E402
from game.errors import exits_on_input_error  # noqa: E402
from game import catalog           # noqa: E402
from game import text as T         # noqa: E402
from game import economy as ECON   # noqa: E402
from game import record as REC     # noqa: E402

ASSETS = catalog.API_ASSETS
STEP_TIER = {1: 0, 3: 1, 7: 2, 15: 3}
LAG_S, PICKUP_LAG_S = 60, 30
# permanent pickup type prefix -> calculator pickup key (deadlock_calc.PICKUP_CHANNELS)
PICKUP_KEY = {"hp": "health", "spirit": "spirit_power", "wp": "weapon_pct", "firerate": "fire_rate_pct",
              "ammo": "clip_pct", "cd": "cdr", "range": "range_pct", "movespeed": "move_speed",
              "bulletresist": "bullet_resist", "spiritresist": "spirit_resist"}
# (key, label, record field, calculator panel key, pickup key, investment slot)
STATS = (("sp", "spirit power", "tech_power", "spirit_power", "spirit_power", "Tech"),
         ("wp", "weapon damage %", "weapon_power", "weapon_pct", "weapon_pct", "Weapon"),
         ("hp", "max health", "max_health", "max_health", "health", "Armor"))
EFFECT_CH = {"sp": ("sp",), "wp": ("weapon_pct",), "hp": ("health", "health_pct_base")}
# assumptions that describe the target or the distance: such bonuses are not on the hero's stat panel
TARGET_SIDE = {"close_share", "target_above_50", "target_hp_frac"}
STACKING = {"stack_share", "heroes_hit"}


load = REC.load


class Assets:
    """deadlock-api's ids for the record, from the game catalogue (game/catalog.py)."""
    def __init__(self, folder=ASSETS):
        cat = catalog.get(api_dir=folder)
        self.heroes = cat.heroes_by_id
        self.items = cat.items_by_id
        self.by_class = cat.items_by_class
        self.comp = cat.components_by_id
        self.is_shop = cat.is_shop

    def slots(self, hero_id):
        its = self.heroes.get(hero_id, {}).get("items") or {}
        out = []
        for k in ("signature1", "signature2", "signature3", "signature4"):
            i = self.by_class.get(its.get(k, ""))
            out.append(int(i["id"]) if i else None)
        return out


def held_at(AS, p, t):
    return REC.held_buys(p, t, AS.is_shop, AS.comp)


def pickups_at(p, t, after=None):
    """Permanent pickups taken <= t (and > after, if given): {calculator key: summed value}."""
    pick = Counter()
    for b in p.get("power_up_buffs") or []:
        if not b.get("is_permanent"):
            continue
        key = PICKUP_KEY.get(b["type"].split("_permanent")[0])
        for tt, v in zip(b.get("pickup_times_s") or [], b.get("pickup_stat_values") or []):
            if key and tt <= t and (after is None or tt > after):
                pick[key] += v
    return dict(pick)


def inputs_at(AS, p, t):
    """(item class names held, {class: slot} imbues, tiers [4], pickups {key: value}) at time t."""
    held = held_at(AS, p, t)
    slots = AS.slots(p["hero_id"])
    imbue = {}
    for b in held:
        ab = b.get("imbued_ability_id")
        if ab and ab in slots:
            imbue[AS.items[b["item_id"]]["class_name"]] = slots.index(ab) + 1
    best = {}
    for b in p.get("items") or []:
        if AS.items.get(b["item_id"], {}).get("type") == "ability" and b["game_time_s"] <= t:
            st = STEP_TIER.get(b.get("upgrade_info", 0) >> 16)
            if st is not None:
                best[b["item_id"]] = max(best.get(b["item_id"], -1), st)
    tiers = [max(0, best.get(i, 0)) for i in slots]
    names = list(dict.fromkeys(AS.items[b["item_id"]]["class_name"] for b in held))
    return names, imbue, tiers, pickups_at(p, t)


def boons_at_level(D, level):
    """Power increases reached at a level: level n = the first n rows of the souls table (row 1 = 0 souls)."""
    return sum(1 for r in D.souls_rows[:max(1, level)] if r.get("PowerIncrease"))


def IM_INNATE_PCT(D, k):
    """An item's unconditional Spirit Power % (TechPowerPercent) from its innate lines."""
    return sum(float(p.get("Value") or 0) for kk, p in C.item_lines(D, k)[0] if C.IM.INNATE.get(kk) == "sp_pct")


def spent_by_slot(D, AS, p, t):
    keys = [AS.items[b["item_id"]]["class_name"] for b in held_at(AS, p, t)]
    return Counter(ECON.spent_by_slot((D.shop[k]["Slot"], D.shop[k]["Cost"]) for k in keys if k in D.shop))


def classify(D, AS, r, key, slot, tol):
    """(cause, detail) for one stat of one sample."""
    p, R, (cv, mv) = r["p"], r["R"], r[key]
    if mv is None:
        return "no measurement", ""
    d = mv - cv
    if abs(d) <= tol:
        return ("exact" if int(cv + 1e-6) == mv or abs(d) < 0.5 else "within rounding"), ""
    own = []
    for e in R["effects"]:
        if e.get("cond") and e["ch"] in EFFECT_CH[key] and isinstance(e["val"], (int, float)) \
                and not set(e["uses"]) & TARGET_SIDE:
            fv = e["full"]
            if e["ch"] == "health_pct_base":
                fv = fv / 100 * r["vit_base"]
            if key == "sp" and C.SPIRIT_PERCENT_APPLIES_TO == "total":
                fv *= 1 + r["sp_pct"]
            own.append((D.shop[e["key"]]["Name"], fv,
                        bool(set(e["uses"]) & STACKING) or "up to" in e["text"] or "stack" in e["text"]))
    t = r["t"]
    lags = [0.0]      # investment as of just before a purchase in the last LAG_S seconds
    for bt in sorted({b["game_time_s"] for b in p.get("items") or [] if AS.is_shop(b["item_id"])
                      and t - LAG_S < b["game_time_s"] <= t}):
        dinv = (D.investment_bonus(slot, spent_by_slot(D, AS, p, t)[slot])
                - D.investment_bonus(slot, spent_by_slot(D, AS, p, bt - 0.5)[slot]))
        if dinv:
            lags.append(-dinv * (r["vit_base"] / 100 if key == "hp" else 1))
    pk = dict(STATS_PK)[key]
    pk_late = pickups_at(p, t, after=t - PICKUP_LAG_S).get(pk, 0.0)
    for n in range(len(own) + 1):
        for sub in itertools.combinations(own, n):
            s = sum(x[1] for x in sub)
            for li, lag in enumerate(lags):
                for pl in ((0.0, -pk_late) if pk_late else (0.0,)):
                    # shares are printed to 2 decimals in effect texts, so a recovered full value can be ~1% off
                    if (sub or li or pl) and abs(cv + s + lag + pl - mv) <= tol + 0.01 * abs(s):
                        parts = ([f"on: {', '.join(x[0] for x in sub)}"] if sub else []) \
                            + ([f"investment step {lag:+.0f} not yet applied"] if li else []) \
                            + ([f"pickup {pl:+.0f} from the last {PICKUP_LAG_S} s not counted"] if pl else [])
                        return ("own-state item" if sub else "investment lag" if li else "pickup timing"), "; ".join(parts)
    stk = [x for x in own if x[2]]
    if stk and 0 < d <= sum(x[1] for x in stk) + tol:
        return "partial stacks", ", ".join(x[0] for x in stk)
    hab = hero_ability_keys(D, r["hcls"]).get(key)
    if hab and d > 0:
        return "hero ability", hab
    if r["dead"]:
        return "dead at sample", ""
    return "unexplained", ""


HERO_KEY_RE = {"wp": r"Weapon(Power|Dmg|Damage)|AttackDamage", "sp": r"TechPower|SpiritPower",
               "hp": r"MaxHealth|BonusHealth"}
_HAB = {}


def hero_ability_keys(D, hcls):
    """{stat key: 'Ability: FileKey, ...'} for the hero's abilities whose game-file data has a key that raises
    that stat (a self buff, a per-kill stack): the calculator does not put these on the stat panel."""
    if hcls in _HAB:
        return _HAB[hcls]
    if "ability_data" not in _HAB:
        try:
            _HAB["ability_data"] = catalog.get(C.DEFAULT_DATA).ability_data
        except FileNotFoundError:
            _HAB["ability_data"] = {}
    ad, out = _HAB["ability_data"], {}
    for ab in (D.heroes[hcls].get("BoundAbilities") or {}).values():
        txt = json.dumps(ad.get(ab.get("Key"), {}))
        for k, rx in HERO_KEY_RE.items():
            hits = sorted({m for m in re.findall(r'"([A-Za-z]+)"', txt) if re.search(rx, m)
                           and not m.startswith(("Behavior", "Display"))})
            if hits:
                out.setdefault(k, []).append(f"{ab.get('Name')}: {', '.join(hits)}")
    _HAB[hcls] = out = {k: "; ".join(v) for k, v in out.items()}
    return out


STATS_PK = [(k, pk) for k, _, _, _, pk, _ in STATS]


def rows_for(D, AS, path, hero_filter=None, use_pickups=True, legacy=False):
    raw = load(path)
    M = raw.get("match_info", raw)
    out = []
    for p in M["players"]:
        hcls = AS.heroes.get(p["hero_id"], {}).get("class_name")
        if hcls not in D.heroes:
            continue
        h = D.heroes[hcls]
        if hero_filter and h["Name"].lower() != hero_filter.lower():
            continue
        deaths = [(d["game_time_s"], d["game_time_s"] + (d.get("death_duration_s") or 0))
                  for d in p.get("death_details") or []]
        for s in p.get("stats") or []:
            t = s["time_stamp_s"]
            if s.get("tech_power") is None or s.get("level") is None:
                continue
            names, imbue, tiers, pick = inputs_at(AS, p, t)
            keys = [k for k in names if k in D.shop]
            boons = boons_at_level(D, s["level"])
            R = C.compute(D, hcls, keys, boons, tuple(tiers), imbue=imbue, pickups=pick if use_pickups else None,
                          scenario={} if legacy else None)
            ls = h.get("LevelScaling") or {}
            src = R if legacy else R["panel"]
            out.append(dict(match=os.path.basename(path).split(".")[0], hero=h["Name"], hcls=hcls, slot=p["player_slot"], t=t,
                            level=s["level"], items=[D.shop[k]["Name"] for k in keys],
                            unknown=[k for k in names if k not in D.shop],
                            imbue={D.shop[k]["Name"]: v for k, v in imbue.items() if k in D.shop}, tiers=tiers,
                            sp_pct=sum(IM_INNATE_PCT(D, k) for k in keys) / 100,
                            pickups=pick, dead=any(a <= t < b for a, b in deaths), p=p, R=R,
                            vit_base=h.get("MaxHealth", 0) + (boons * ls.get("MaxHealth", 0)
                                                              if C.VITALITY_BASE == "with_boons" else 0),
                            **{k: (src[ck], s.get(mk)) for k, _, mk, ck, _, _ in STATS}))
    return out


def sample_count(paths=None):
    """(player-samples, records) the stat panel check covers in these records (default: every local one): stats
    samples with tech_power and level, of heroes the game files know. Counted, never written down."""
    paths = REC.local_records() if paths is None else paths
    paths = [p for p in paths if os.path.exists(p)]
    if not paths or not os.path.exists(os.path.join(ASSETS, "items.json")):
        return 0, 0
    heroes = catalog.get(api_dir=ASSETS).heroes_by_id
    known = set(catalog.get().heroes)
    n = 0
    for path in paths:
        m = load(path)
        m = m.get("match_info", m)
        for p in m.get("players") or []:
            if heroes.get(p["hero_id"], {}).get("class_name") in known:
                n += sum(1 for s in p.get("stats") or [] if s.get("tech_power") is not None and s.get("level") is not None)
    return n, len(paths)


def summarize(D, AS, rows, tol=1.0):
    """{stat label: Counter(cause)} and [(label, row, cause, detail, key)] for every sample."""
    tab, detail = {}, []
    for key, lab, mk, ck, pk, slot in STATS:
        c = Counter()
        for r in rows:
            cause, why = classify(D, AS, r, key, slot, tol)
            c[cause] += 1
            detail.append((lab, r, cause, why, key))
        tab[lab] = c
    return tab, detail


ORDER = ["exact", "within rounding", "own-state item", "investment lag", "pickup timing", "partial stacks",
         "hero ability", "dead at sample", "unexplained"]


def upgrade_payment(AS, paths):
    """Does an upgrade cost its list price or the difference over the owned component? At every stats sample of
    every player, souls paid for items so far under each rule against the net worth then (souls earned: held +
    spent). Paying more than you have earned is impossible, so a rule that needs it is wrong. Sales refund half
    the price, or all of it when sold within 15 s of buying (the shop's undo window)."""
    cost = {iid: (i.get("cost") or 0) for iid, i in AS.items.items()}
    out = {"difference": [0, 0, None], "list price": [0, 0, None]}
    upgrades = 0
    for path in paths:
        m = load(path)
        m = m.get("match_info", m)
        for p in m.get("players") or []:
            buys = sorted((b for b in p.get("items") or [] if AS.is_shop(b["item_id"])), key=lambda b: b["game_time_s"])
            for s in p.get("stats") or []:
                t, nw = s["time_stamp_s"], s["net_worth"]
                held, paid_d, paid_f = set(), 0, 0
                for b in buys:
                    if b["game_time_s"] > t:
                        break
                    c = cost.get(b["item_id"], 0)
                    pay, comps = ECON.price_for(b["item_id"], held, AS.comp.get, lambda x: cost.get(x, 0))
                    paid_f += c
                    paid_d += pay
                    held -= set(comps)
                    held.add(b["item_id"])
                refund = sum(cost.get(b["item_id"], 0) // (1 if b["sold_time_s"] - b["game_time_s"] <= 15 else 2)
                             for b in buys if b["game_time_s"] <= t and b.get("sold_time_s") and b["sold_time_s"] <= t)
                upgrades += paid_f != paid_d
                for k, paid in (("difference", paid_d), ("list price", paid_f)):
                    slack = nw + refund - paid
                    o = out[k]
                    o[0] += 1
                    o[1] += slack < 0
                    o[2] = slack if o[2] is None else min(o[2], slack)
    return out, upgrades


def mmss(t):
    return T.mmss(t, signed=False, trunc=True)


@exits_on_input_error
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("records", nargs="*")
    ap.add_argument("--all", action="store_true", help="every data/matches/<digits>.json")
    ap.add_argument("--hero")
    ap.add_argument("--rows", action="store_true", help="print every player-sample, not only the unexplained")
    ap.add_argument("--causes", action="store_true", help="also print the explained mismatches with their cause")
    ap.add_argument("--tol", type=float, default=1.0, help="|calc - measured| counted as rounding (default 1)")
    ap.add_argument("--no-pickups", action="store_true", help="leave permanent pickups out (to see their effect)")
    ap.add_argument("--legacy", action="store_true", help="compare the fight-average numbers instead of the panel")
    ap.add_argument("--upgrades", action="store_true",
                    help="check whether an upgrade pays the difference over its owned component (net worth test)")
    ap.add_argument("--set", action="append", default=[], metavar="NAME=VALUE",
                    help="override a deadlock_calc setting for this run, e.g. INVESTMENT_INTERPOLATE=True")
    a = ap.parse_args(argv)
    for kv in a.set:
        name, _, val = kv.partition("=")
        if not hasattr(C, name):
            sys.exit(f"record_check: deadlock_calc has no setting {name!r}")
        try:
            val = ast.literal_eval(val)
        except (ValueError, SyntaxError):
            pass
        setattr(C, name, val)
    paths = list(a.records)
    if a.all:
        paths += REC.local_records()
    paths = [p for p in paths if os.path.exists(p)]
    if not paths or not os.path.exists(os.path.join(ASSETS, "items.json")):
        print("record_check: no local match record or data/api_assets (data/ is not in git); nothing to check.")
        return 0
    AS = Assets()
    if a.upgrades:
        out, n = upgrade_payment(AS, paths)
        print(f"upgrade payment, {len(paths)} record(s); {n} player-samples include an upgrade bought over an owned "
              f"component")
        for k, (tot, bad, low) in out.items():
            print(f"  upgrade pays the {k}: {bad} of {tot} samples would have spent more souls than earned "
                  f"(smallest margin {low:,})")
        return 0
    D = C.Data(C.DEFAULT_DATA)
    rows = []
    for p in paths:
        rows += rows_for(D, AS, p, a.hero, not a.no_pickups, a.legacy)
    print(f"{len(rows)} player-samples from {len(paths)} record(s), {len({(r['match'], r['slot']) for r in rows})} "
          f"players; compared: {'fight-average numbers' if a.legacy else 'stat panel (R[panel])'}"
          f"{', no pickups' if a.no_pickups else ''}{', ' + ', '.join(a.set) if a.set else ''}")
    tab, detail = summarize(D, AS, rows, a.tol)
    labs = [f"{lab} ({mk})" for _, lab, mk, *_ in STATS]
    w = max(len(o) for o in ORDER)
    print(f"\n{'':{w}}  " + "  ".join(f"{x:>26}" for x in labs))
    for o in ORDER:
        print(f"{o:{w}}  " + "  ".join(f"{tab[lab][o]:>26}" for _, lab, *_ in STATS))
    show = [x for x in detail if a.rows or x[2] in ("unexplained", "dead at sample") or (a.causes and x[2] not in ("exact", "within rounding"))]
    if show:
        print(f"\nper sample (calc = calculator {'fight average' if a.legacy else 'stat panel'}; d = measured - calc):")
    for lab, r, cause, why, key in show:
        cv, mv = r[key]
        print(f"  {lab:15} {r['match']} {r['hero']:12} {mmss(r['t']):>5} L{r['level']:<2} calc {cv:8.1f} meas {mv!s:>5} "
              f"d {(mv or 0) - cv:+7.1f} [{cause}{': ' + why if why else ''}]{' dead at sample' if r['dead'] else ''}"
              f" | {', '.join(r['items'])}" + (f" | imbue {r['imbue']}" if r["imbue"] else "")
              + (f" | not in shop: {r['unknown']}" if r["unknown"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
