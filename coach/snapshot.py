"""One record of a moment: the facts a coach takes in at the shop (or at a Tab press), as a plain dict.

Built by code from what the screen reader and the match memory hold (live/match_state.py, live/buy_memory.py,
live/buy_moment.py, live/state_read.py). Facts only: no prose, no advice. JSON round-trippable. A value that was
not read is None and has one entry in `unknown`. Times are game seconds; an `*_age_s` is seconds before
`at.clock_s`. Slot names are weapon / vitality / spirit. Hero names are kept; player names, match ids and the
loaded build's title are not.

Snapshot = {
  "version": 1,
  "at":      {clock_s, source: "screen", kind: "shop" | "tab", frame, clock_reads (Tab reads in the clock model),
              board_clock_s (the last scoreboard read), board_age_s},
  "me":      {hero, level (the souls table's level: HUD + 1), souls_in_hand, net_worth (board souls at the board
              read), kda [k, d, a], alive (bool), respawn_in_s, items [name], items_unread (HUD cells not read),
              items_not_in_build, new_since_last_shop, sold_since_last_shop, last_shop_s,
              slots {usable, filled, free, flex_locked}, abilities [{name, tier}] (tier None = not read, -1 = not
              unlocked), abilities_age_s, spend {slot: souls}, next_step {slot: {spent, bonus_now, threshold,
              need, bonus_next, unit}}, income_per_min, income_span_s, max_health (calculator), max_health_read
              (board), resists {bullet, spirit} (%), ehp {bullet, spirit}},
  "plan":    {build_read (bool), shop_reads, tiles_seen_now, categories [{index, name, optional, tiles [{item,
              tier, slot, cost, mark: owned | inside | shop_owned | sold | unread | None, inside (the held item
              it is in), sold_between [s, s], last_mark {owned, s}, pay, held_components, missing_components,
              shares_component_with, affordable, short, short_min}]}], next {item, category}, next_any {item,
              category}, author_notes {version, order_check, categories [{index, name, optional, description,
              items [{item, note}]}]} | None},
  "allies":  [{hero, souls, kda, items, items_age_s, items_unsure}],
  "enemies": [{hero, souls, kda, rich: "fed" | "poor" | None, items, items_age_s, new_items, new_since_s,
              items_unsure, hidden_cells, items_covered_since_s, tiers [4], tiers_age_s, spend, next_step}],
  "score":   {kills [us, them], souls [us, them], gap, gap_pct, gap_range [lo, hi], lean: ahead | even | behind,
              lean_settled, gap_was, gap_was_s, gap_change, gap_disputed, last_agreed {gap, s},
              enemy_avg_souls, lobby_median_souls, enemy_walkers_destroyed},
  "deaths":  {count, first_seen [{no, s}], panels [{no, read_at_s, total, hidden, killer, rows [{attacker,
              source, type, amount, killing_blow}]}], without_panel [no], dead_now_read (bool)},
  "damage_taken": {panels, deaths, total, by_type, by_enemy {hero: {type: n}}, hidden, killing_blows,
                   kb_not_read, mix {bullet, spirit, melee} (% of typed damage)} | None,
  "coverage": {mine {job: [source]}, allies {job: [{hero, source}]}, enemies {job: [{hero, source}]},
               enemy_spend {slot: souls}},
  "stakes":  {respawn_s, richer_pct, richer_extra_s},
  "unknown": [str]
}

Reader conventions (the text says them once): lean = the team soul gap against GAP_PCT of the enemy's souls;
rich = FED_PCT above / below the lobby median. Coverage jobs (JOBS) are classed from ontology/structured rows
(verb, effect, target, kind; for a heal, the row's short condition says whether it is a one-off), never from
shop text.
"""
import re

from game import economy as ECON
from live import buy_memory as BMM
from live import state_read as SR

VERSION = 1
SLOTS = ("weapon", "vitality", "spirit")
STEP_UNIT = {"weapon": "% weapon damage", "vitality": "% base health", "spirit": " spirit power"}
GAP_PCT = SR.GAP_PCT            # ahead / behind: team gap >= 5% of the enemy team's souls (reader convention)
FED_PCT = SR.FED_PCT            # fed / poor: souls 25% above / below the lobby median (reader convention)
FIX_NOTE = "the reader's own convention, not a game rule"

# Respawn time [ontology/mechanics/macro.md, "Respawn time"]: rows of (game time s, respawn s), straight lines
# between rows [inferred], the 90 s cap [file].
RESPAWN_ROWS = ((0, 8), (300, 8), (1200, 38), (1800, 70), (2400, 85))
RESPAWN_CAP = 90
# Richer than the enemy average: "+6 -> +22 s. It ramps from 0 -> 20% richer, only from 10:00, fully by 25:00"
# [macro.md]. Read here as: the most it adds grows from 6 s at 10:00 to 22 s at 25:00, scaled by how much richer
# (0 at 0%, all of it at 20% or more) [inferred reading of the rule].
RICHER_FROM, RICHER_FULL, RICHER_MIN, RICHER_MAX, RICHER_PCT = 600, 1500, 6, 22, 20.0

# ---------------------------------------------------------------- coverage jobs (from ontology/structured rows)
JOBS = ("anti_heal", "resist_shred", "lockdown", "cleanse", "sustain", "area_damage")
JOB_SAYS = {"anti_heal": "anti-heal (healing reduction on enemies)",
            "resist_shred": "resist shred on enemies",
            "lockdown": "lockdown (stops an enemy acting or moving: stun, sleep, root, silence, disarm and the like; "
                        "displacement, movement silence and stamina locks left out)",
            "cleanse": "cleanse or lockdown protection (removes or blocks crowd control on self or allies; shorter "
                       "debuffs and an ability's own unstoppable while it runs left out)",
            "sustain": "lifesteal, healing or regen on self or allies in a fight (one-off heals on a kill, a parry, "
                       "a purge or out of combat left out)",
            "area_damage": "area damage (an ability with a radius that damages enemies)"}
JOB_NAME = {"anti_heal": "anti-heal", "resist_shred": "resist shred", "lockdown": "lockdown",
            "cleanse": "cleanse or CC protection", "sustain": "healing or lifesteal", "area_damage": "area damage"}
DISPLACEMENT = {"knockback", "knockup", "pull", "swap", "lift"}
# Crowd control that limits movement abilities or stamina but leaves the enemy free to act and walk: not lockdown.
SOFT_CC = {"movement silence", "stamina lock", "stamina regen lock"}
# A heal on one of these triggers is a bonus, not sustain in a fight (Healbane's heal on a kill, Dispel's on a purge).
ONE_OFF = re.compile(r"\b(kill|dies|death|parr\w*|purged|without taking damage|on transform|on completion)\b", re.I)
SUSTAIN = {"healing", "health regen", "lifesteal", "spirit lifesteal", "bullet lifesteal", "melee lifesteal"}
DAMAGE = {"spirit damage", "bullet damage", "melee damage", "periodic damage", "damage over time", "bleed"}
SUSTAIN_PROPS = ("spirit_lifesteal_pct", "bullet_lifesteal_pct", "health_regen_per_s")

_Q = None
_JOB_CACHE = {}


def query():
    global _Q
    if _Q is None:
        from ontology.structured import query as q
        _Q = q
    return _Q


def jobs_of(card, ability=False):
    """{job: True} for one item card or one ability of a hero card (query.item_card_rows / hero_card_rows)."""
    out = set()
    rows = card.get("effects") or []
    for r in rows:
        eff, tgt, verb = r.get("effect"), r.get("target"), r["verb"]
        covers = set(r.get("covers") or []) | ({r.get("kind")} if r.get("kind") else set())
        if verb == "applies" and tgt == "enemy":
            if eff == "healing reduction":
                out.add("anti_heal")
            elif eff and eff.endswith("resist shred"):
                out.add("resist_shred")
            elif r.get("kind") == "crowd_control" and eff not in DISPLACEMENT and eff not in SOFT_CC:
                out.add("lockdown")
        elif verb == "applies" and tgt in ("self", "ally"):
            if eff in SUSTAIN and not ONE_OFF.search(r.get("condition") or ""):
                out.add("sustain")
            if eff == "unstoppable" and (tgt == "ally" or not ability):     # Naptime's, Chain Gang's: only while it runs
                out.add("cleanse")
        elif verb in ("removes", "blocks") and tgt in ("self", "ally", None) and "crowd_control" in covers:
            out.add("cleanse")
    if any((card.get("props") or {}).get(k) for k in SUSTAIN_PROPS):
        out.add("sustain")
    if ability and (card.get("props") or {}).get("radius_m") and any(
            r["verb"] == "applies" and r.get("target") == "enemy" and r.get("effect") in DAMAGE for r in rows):
        out.add("area_damage")
    return out


def item_jobs(name):
    key = ("item", name)
    if key not in _JOB_CACHE:
        try:
            _JOB_CACHE[key] = jobs_of(query().item_card_rows(name))
        except (KeyError, ValueError):
            _JOB_CACHE[key] = set()
    return _JOB_CACHE[key]


def kit_jobs(hero):
    """[(ability name, jobs)] for a hero's kit."""
    key = ("hero", hero)
    if key not in _JOB_CACHE:
        try:
            card = query().hero_card_rows(hero)
            _JOB_CACHE[key] = [(a["name"], jobs_of(a, ability=True)) for a in card["abilities"]]
        except (KeyError, ValueError):
            _JOB_CACHE[key] = []
    return _JOB_CACHE[key]


def coverage_of(items, hero=None):
    """{job: [source]} for a list of items and, given a hero, its kit (abilities named '<ability> (kit)')."""
    out = {}
    for name, jobs in (kit_jobs(hero) if hero else []):
        for j in jobs:
            out.setdefault(j, []).append(f"{name} (kit)")
    for it in items or []:
        for j in sorted(item_jobs(it)):
            out.setdefault(j, []).append(it)
    return {j: out[j] for j in JOBS if j in out}


# ---------------------------------------------------------------- rules: steps, stakes
def respawn_s(clock_s):
    """Respawn time at a game time [macro.md], or None."""
    if clock_s is None:
        return None
    rows = RESPAWN_ROWS
    for (t0, r0), (t1, r1) in zip(rows, rows[1:]):
        if clock_s <= t1:
            return round(r0 + (r1 - r0) * max(0, clock_s - t0) / (t1 - t0))
    return min(RESPAWN_CAP, rows[-1][1])


def richer_extra_s(clock_s, pct):
    """Extra respawn seconds for being `pct` % richer than the enemy average at `clock_s` [macro.md, read as in
    RICHER_*]."""
    if clock_s is None or pct is None:
        return None
    if pct <= 0 or clock_s < RICHER_FROM:
        return 0
    most = RICHER_MIN + (RICHER_MAX - RICHER_MIN) * min(1.0, (clock_s - RICHER_FROM) / (RICHER_FULL - RICHER_FROM))
    return round(most * min(1.0, pct / RICHER_PCT))


def item_facts(D, name):
    """(key, list price, tier, slot) for a shop item name, or None."""
    k = D.item_by_name.get((name or "").lower())
    if not k:
        return None
    it = D.shop[k]
    return k, it["Cost"], it.get("Tier"), ECON.SLOT_NAME[it["Slot"]].lower()


def spend_of(D, items):
    """{slot: souls} over the items that are in the shop data (an upgrade counts at its own price)."""
    pairs = [(f[3], f[1]) for f in (item_facts(D, n) for n in items or []) if f]
    return ECON.spent_by_slot(pairs, SLOTS)


def steps_of(D, spend):
    out = {}
    for s in SLOTS:
        cur, nxt = ECON.step_reached(D.invest[s.capitalize()], spend[s])
        out[s] = {"spent": spend[s], "bonus_now": cur["Bonus"] if cur else 0,
                  "threshold": nxt["GoldThreshold"] if nxt else None,
                  "need": (nxt["GoldThreshold"] - spend[s]) if nxt else None,
                  "bonus_next": nxt["Bonus"] if nxt else None, "unit": STEP_UNIT[s]}
    return out


def _age(now, t):
    return None if now is None or t is None else int(now - t)


# ---------------------------------------------------------------- the build
def plan_of(st, rd, D, inv, unread, souls, clock_s, rate, owned_marked):
    """The loaded build with marks and prices for this inventory (buy_moment's settled build)."""
    from live import buy_moment as BM          # imported here: it pulls in the shop reader (numpy)
    I = BM.Items(D)
    sh = st.get("shop") or {}
    build = BM.settled_build(sh)
    s = rd.get("shop") or {}
    if not build or not build["categories"]:
        return {"build_read": False, "shop_reads": (build or {}).get("frames"), "tiles_seen_now": None,
                "categories": [], "next": None, "next_any": None, "author_notes": None}, build
    owned = set(inv)
    held_comps = {c: x for x in inv for c in I.comps(x)}
    sold = BM.sold_items(sh.get("moments") or [], inv, unread, clock_s, I)
    names_now = {t["item"] for c in s.get("categories") or [] for t in c["tiles"]}
    unowned_b = [t["item"] for c in build["categories"] for t in c["tiles"]
                 if t["item"] not in owned and t["item"] not in held_comps]
    cats, next_req, next_any = [], None, None
    for c in build["categories"]:
        tiles = []
        for t in c["tiles"]:
            it = t["item"]
            f = item_facts(D, it)
            cost, tier, slot = (f[1], f[2], f[3]) if f else (None, None, None)
            now = next((x for cc in s.get("categories") or [] for x in cc["tiles"] if x["item"] == it), None) \
                or next((x for x in s.get("unconfirmed") or [] if x["item"] == it), None)
            row = {"item": it, "tier": tier, "slot": slot, "cost": cost, "mark": None}
            if it in owned:
                row["mark"] = "owned"
            elif it in held_comps:
                row["mark"], row["inside"] = "inside", held_comps[it]
            elif now is not None and now.get("owned_mark"):
                row["mark"] = "shop_owned"
            elif it in sold:
                row["mark"], row["sold_between"] = "sold", list(sold[it])
            elif now is None:
                pm = t["pos"].get("mark")
                row["mark"] = "unread"
                row["last_mark"] = {"owned": bool(pm["owned"]), "s": pm["clock_s"]} if pm else None
            if row["mark"] in (None, "unread", "sold") and cost:
                have = [x for x in I.comps(it) if x in owned]
                pay = ECON.upgrade_price(cost, have, lambda x: I.cost(x) or 0)
                row["pay"] = pay
                row["held_components"] = have
                row["missing_components"] = [] if have else [x for x in I.comps(it)
                                                             if x not in owned and x not in held_comps]
                row["shares_component_with"] = [y for y in unowned_b if y != it and set(I.comps(y)) & set(have)]
                if souls is not None:
                    row["affordable"] = pay <= souls
                    row["short"] = max(0, pay - souls)
                    row["short_min"] = round((pay - souls) / rate, 1) if rate and pay > souls else None
                counts = not (row["mark"] == "unread" and (row.get("last_mark") or {}).get("owned")) \
                    and row["mark"] != "sold"
                if counts:
                    if next_any is None:
                        next_any = {"item": it, "category": c["index"]}
                    if next_req is None and not c["optional"]:
                        next_req = {"item": it, "category": c["index"]}
            tiles.append(row)
        cats.append({"index": c["index"], "name": c["header"], "optional": c["optional"], "tiles": tiles})
    return {"build_read": True, "shop_reads": build["frames"],
            "tiles_seen_now": sum(1 for c in build["categories"] for t in c["tiles"] if t["item"] in names_now)
            if s.get("categories") else None,
            "categories": cats, "next": next_req, "next_any": next_any, "author_notes": None}, build


# ---------------------------------------------------------------- the record
def tab_state(st, tab_path, hero, history):
    """state_read.build on a Tab reading with every reading's clock replaced by the match memory's clock model
    (capture time - median (capture - clock) of the last Tab reads), so a misread clock is never used."""
    SR.CLOCK_AT = (lambda d: BMM.game_time(st, d)[0])
    try:
        R, _ = SR.build(tab_path, hero, [], history)
    finally:
        SR.CLOCK_AT = None
    return R


def from_screen(st, rd, hero, R=None, D=None, tab=None, hero_id=None):
    """The Snapshot of one frame. `st`: the match memory (folded up to and including `rd`; for a shop frame, its
    shop moment not yet appended); `rd`: the shop or Tab reading; `R`: state_read.build of the latest Tab reading
    (None when there is none yet); `tab`: that Tab reading (dict); `D`: the calculator's game data;
    `hero_id`: the hero's deadlock-api id, for the build file's author notes."""
    from live import buy_moment as BM          # imported here: it pulls in the shop reader (numpy)
    b = BMM.B(st)
    unknown = []
    U = unknown.append
    kind = rd.get("kind")
    clock_s, nreads = BMM.game_time(st, rd)
    board_s = BMM.game_time(st, tab)[0] if tab else None
    snap = {"version": VERSION,
            "at": {"clock_s": clock_s, "source": "screen", "kind": kind, "frame": rd.get("file"),
                   "clock_reads": nreads, "board_clock_s": board_s, "board_age_s": _age(clock_s, board_s)}}
    if clock_s is None:
        U("game time: no Tab read yet in this match, so no clock model")
    if tab is None:
        U("scoreboard: no Tab read yet in this match (no score, souls or enemy state)")

    # ---- me
    hud = rd.get("hud") or {}
    loc = (R or {}).get("local") or {}
    if kind == "shop":
        inv, unread_cells, empty, locked, ncells = BM.hud_items(rd)
        unread = len(unread_cells)
        souls = (hud.get("souls_in_hand") or {}).get("value")
        lv = (hud.get("level") or {}).get("value")
    else:
        inv = [x["name"] for s in SR.SLOTS for x in (loc.get("inventory") or {}).get(s, [])]
        unread = (loc.get("unseen_cells") or 0) + (loc.get("unmatched_cells") or 0)
        ncells = None
        souls = loc.get("souls_in_hand")
        lv = (hud.get("level") or {}).get("value") if loc.get("hud_is_you") else None
    me_row = next((p for p in (R or {}).get("players") or [] if p.get("you")), None)
    me = {"hero": hero, "level": lv + 1 if lv is not None else None, "souls_in_hand": souls,
          "net_worth": (me_row or {}).get("souls"), "kda": (me_row or {}).get("kda"),
          "items": list(inv), "items_unread": unread}
    if lv is None:
        U("your level: not read on this frame")
    if souls is None:
        U("your souls in hand: not read on this frame")
    if unread:
        U(f"{unread} of your item cells not read: they may hold an item")
    # alive or dead
    dead = BMM.dead_state(st, rd, clock_s)
    me["alive"] = dead is None
    me["respawn_in_s"] = (dead or {}).get("respawn_in_s")
    if dead and dead["respawn_in_s"] is None:
        U("respawn seconds: the timer is on screen but its number was not read")
    # slots
    S = b["slots"]
    filled = (len(inv) + unread) if (ncells or kind != "shop") else None
    if S.get("locked") is None:
        me["slots"] = {"usable": None, "filled": filled, "free": None, "flex_locked": None}
        U("locked flex slots: not read yet (so free slots are not known)")
    else:
        usable = ECON.BASE_SLOTS + ECON.FLEX_SLOTS - S["locked"]
        me["slots"] = {"usable": usable, "filled": filled,
                       "free": (usable - filled) if filled is not None else None, "flex_locked": S["locked"]}
    # abilities
    names = BMM.ability_names(hero)
    o = b["own"]
    if o.get("tiers"):
        me["abilities"] = [{"name": n, "tier": (None if t is None else -1 if u is False else t)}
                           for n, t, u in zip(names, o["tiers"], o["unlocked"])]
        me["abilities_age_s"] = _age(clock_s, o.get("t"))
        if any(a["tier"] is None for a in me["abilities"]):
            U("your ability tiers: " + ", ".join(a["name"] for a in me["abilities"] if a["tier"] is None)
              + " not read")
    else:
        me["abilities"] = [{"name": n, "tier": None} for n in names]
        me["abilities_age_s"] = None
        U("your ability tiers: not read yet (the own upgrade panel is read on Tab frames)")
    me["spend"] = spend_of(D, inv)
    me["next_step"] = steps_of(D, me["spend"])
    # income, items since the last shop moment
    I = BM.Items(D)
    moms = (st.get("shop") or {}).get("moments") or []
    rate = BM.income_rate(moms, inv, unread, souls, clock_s, I) if kind == "shop" else None
    me["income_per_min"] = round(rate[0], -1) if rate and rate[0] > 0 else None
    me["income_span_s"] = round(rate[1]) if rate and rate[0] > 0 else None
    prev = moms[-1] if moms else None
    me["last_shop_s"] = prev.get("clock_s") if prev else None
    if prev and kind == "shop" and not unread and not prev.get("unread"):
        marked = {t["item"] for c in (rd.get("shop") or {}).get("categories") or [] for t in c["tiles"]
                  if t.get("owned_mark")}
        me["new_since_last_shop"] = [x for x in inv if x not in (prev.get("inv") or [])]
        me["sold_since_last_shop"] = [x for x in prev.get("inv") or [] if x not in inv and x not in marked
                                      and not any(x in I.comps(y) for y in inv)]
    else:
        me["new_since_last_shop"] = me["sold_since_last_shop"] = None
    # calculator numbers for the items held now (boons from the board's souls)
    me.update(max_health=None, max_health_read=loc.get("max_health_read"), resists=None, ehp=None)
    if me["net_worth"] is not None:
        try:
            C = SR.C
            keys = [f[0] for f in (item_facts(D, n) for n in inv) if f]
            Rc = C.compute(D, D.find_hero(hero), keys, D.boons_from_souls(me["net_worth"]))
            me["max_health"] = round(Rc["max_health"])
            me["resists"] = {"bullet": round(Rc["bullet_resist"] * 100, 1), "spirit": round(Rc["spirit_resist"] * 100, 1)}
            me["ehp"] = {"bullet": round(Rc["ehp_bullet"]), "spirit": round(Rc["ehp_spirit"])}
        except Exception:                                   # a calculator gap must not stop the record
            U("your max health and resists: the calculator could not run on these items")

    # ---- the plan
    owned_marked = set()
    plan, build = plan_of(st, rd, D, inv, unread, souls, clock_s, rate[0] if rate and rate[0] > 0 else None,
                          owned_marked)
    if plan["build_read"]:
        in_build = {t["item"] for c in plan["categories"] for t in c["tiles"]}
        me["items_not_in_build"] = [x for x in inv if x not in in_build]
        an = BM.author_notes(build, hero_id)
        if an:
            plan["author_notes"] = {k: an[k] for k in ("version", "order_check", "categories")}
    else:
        me["items_not_in_build"] = None
        U("loaded build: not read yet (no clean shop read in this match)")
    snap["me"] = me
    snap["plan"] = plan

    # ---- players: allies and enemies
    players = (R or {}).get("players") or []
    lists = b["lists"]
    if players:
        enemies = [p["hero"].rstrip("?") for p in players if p.get("team") == "enemy"]
        mates = [p["hero"].rstrip("?") for p in players if p.get("team") == "ours" and not p.get("you")]
    else:
        enemies = sorted(h for h, L in lists.items() if L.get("team") == "enemy")
        mates = sorted(h for h, L in lists.items() if L.get("team") == "ours" and h.lower() != (hero or "").lower())
    prow = {p["hero"].rstrip("?"): p for p in players}
    prevl = (prev or {}).get("lists") if prev else None

    def items_of(h, row):
        L = lists.get(h)
        if not L or "items" not in L:
            row.update(items=None, items_age_s=None, items_unsure=[], hidden_cells=None)
            U(f"{h}'s items: no read of the column without covered cells yet")
            return
        row.update(items=list(L["items"]), items_age_s=_age(clock_s, L["t"]), items_unsure=list(L.get("unsure") or []),
                   hidden_cells=L.get("hidden") or 0)
        if L.get("unreadable_since") is not None:
            row["items_covered_since_s"] = L["unreadable_since"]
        if row["items_unsure"]:
            U(f"{h}: low-confidence item reads left out: {', '.join(row['items_unsure'])}")
        if row["hidden_cells"]:
            U(f"{h}: {row['hidden_cells']} item cell(s) hidden by the game (not yet seen)")
        return L

    allies = []
    for h in mates:
        p = prow.get(h) or {}
        row = {"hero": h, "souls": p.get("souls"), "kda": p.get("kda")}
        items_of(h, row)
        allies.append(row)
    enemy_rows = []
    for h in enemies:
        p = prow.get(h) or {}
        row = {"hero": h, "souls": p.get("souls"), "kda": p.get("kda"), "rich": p.get("mark") or None}
        if players and p.get("souls") is None:
            U(f"{h}'s souls: not read")
        L = items_of(h, row)
        if L is not None and prevl is not None:
            pl = prevl.get(h)
            if pl is None or pl.get("t") is None:
                row["new_items"], row["new_since_s"] = None, None
            elif pl["t"] == L["t"]:
                row["new_items"], row["new_since_s"] = [], pl["t"]       # no newer readable list since then
            else:
                row["new_items"], row["new_since_s"] = [x for x in L["items"] if x not in pl["items"]], pl["t"]
        else:
            row["new_items"], row["new_since_s"] = None, None
        e = b["board"].get(h)
        if e and any(x is not None for x in e["tiers"]):
            row["tiers"], row["tiers_age_s"] = list(e["tiers"]), _age(clock_s, e.get("t"))
        else:
            row["tiers"], row["tiers_age_s"] = None, None
            U(f"{h}'s ability tiers: not read")
        row["spend"] = spend_of(D, row["items"]) if row["items"] is not None else None
        row["next_step"] = steps_of(D, row["spend"]) if row["spend"] else None
        enemy_rows.append(row)
    snap["allies"], snap["enemies"] = allies, enemy_rows

    # ---- score
    score = {"board_clock_s": board_s}
    if R:
        g = R.get("gap") or {}
        k = R.get("kills")
        ts = R.get("team_souls") or {}
        score["kills"] = [k["mine"], k["theirs"]] if k else None
        score["souls"] = [ts.get("mine"), ts.get("theirs")]
        if k is None:
            U("team kills: not read on the last board (often covered by the objective bar)")
        if g.get("disputed"):
            la = g.get("last_agreed")
            score.update(gap=None, gap_pct=None, gap_range=None, lean=None, lean_settled=None, gap_disputed=g["disputed"],
                         last_agreed={"gap": la["souls"], "age_s": round(la["age_s"])} if la else None)
            U("the soul gap on the last board: two readings disagree (" + g["disputed"] + ")")
        elif g.get("souls") is not None:
            score.update(gap=g["souls"], gap_pct=g.get("pct_of_enemy"), gap_range=list(g.get("range") or ()),
                         lean=g.get("call"), lean_settled=g.get("call_settled", True), gap_disputed=None)
        else:
            score.update(gap=None, gap_pct=None, gap_range=None, lean=None, lean_settled=None, gap_disputed=None)
            U("the soul gap: a team total was not read")
        sp = R.get("since_prev") or {}
        score["gap_was"] = sp.get("gap_was")
        score["gap_was_s"] = None
        if sp.get("gap_was") is not None and sp.get("elapsed_s") is not None and board_s is not None:
            score["gap_was_s"] = int(board_s - sp["elapsed_s"])
        score["gap_change"] = sp.get("gap_change")
        es = [p["souls"] for p in players if p.get("team") == "enemy" and p.get("souls") is not None]
        score["enemy_avg_souls"] = round(sum(es) / len(es)) if es else None
        score["lobby_median_souls"] = R.get("median_souls")
    else:
        score.update(kills=None, souls=None, gap=None, gap_pct=None, gap_range=None, lean=None, lean_settled=None,
                     gap_disputed=None, gap_was=None, gap_was_s=None, gap_change=None, enemy_avg_souls=None,
                     lobby_median_souls=None)
    # a flex slot opens per enemy Walker destroyed [economy_and_slots.md]: open flex = their Walkers down (3 = all)
    score["enemy_walkers_destroyed"] = (ECON.FLEX_SLOTS - S["locked"]) if S.get("locked") is not None else None
    snap["score"] = score

    # ---- deaths and the damage that killed me
    d = b["deaths"]
    n = d.get("count")
    if dead and dead.get("deaths_at_least") is not None and (n is None or dead["deaths_at_least"] > n):
        n_now = dead["deaths_at_least"]
    else:
        n_now = n
    panels = []
    for p in b["panels"]:
        s = p.get("summary") or {}
        rows = s.get("detail")
        if rows is None:                       # a memory saved before panels kept their rows: kinds only
            rows = [{"attacker": r["attacker"], "source": None, "type": r["kind"], "amount": r["amount"],
                     "killing_blow": False} for r in s.get("rows") or []]
        panels.append({"no": p["death_no"], "read_at_s": p.get("t"), "total": s.get("total"),
                       "hidden": s.get("hidden"), "killer": s.get("killer"), "rows": rows})
    with_panel = {p["no"] for p in panels}
    without = [i for i in range(1, (n_now or 0) + 1) if i not in with_panel]
    snap["deaths"] = {"count": n_now, "first_seen": [{"no": x["deaths"], "s": x["first_seen"]} for x in d["times"]
                                                     if x["deaths"] > 0],
                      "panels": panels, "without_panel": without,
                      "dead_now_read": (dead or {}).get("death_read")}
    if n is None:
        U("your death count: not read yet")
    if dead and not dead["death_read"]:
        U("this death (you are dead now) has not been read on a Tab frame: killer and damage unknown")
    if without:
        U(f"{len(without)} of your {n_now} deaths have no death panel read (no. {', '.join(map(str, without))}): "
          "killer and damage not known")
    t = BMM.tally(st)
    if t:
        typed = {k: t["by_type"].get(k, 0) for k in ("bullet", "spirit", "melee")}
        tot = sum(typed.values())
        t["mix"] = {k: round(100 * v / tot) for k, v in typed.items()} if tot else None
        if t["hidden"]:
            U(f"{t['hidden']:,} of the {t['total']:,} damage in the panels read was behind 'Show More' (not read)")
        if t["by_type"].get("untyped"):
            U(f"{t['by_type']['untyped']:,} damage in the panels read has no type (the source's card has two types "
              "or it was not matched)")
    snap["damage_taken"] = t

    # ---- coverage: what each side brings, by job
    ecov = {}
    for r in enemy_rows:
        for job, srcs in coverage_of(r["items"] or [], r["hero"]).items():
            ecov.setdefault(job, []).extend({"hero": r["hero"], "source": s} for s in srcs)
    acov = {}
    for r in allies:
        for job, srcs in coverage_of(r["items"] or []).items():
            acov.setdefault(job, []).extend({"hero": r["hero"], "source": s} for s in srcs)
    espend = {s: sum((r["spend"] or {}).get(s, 0) for r in enemy_rows) for s in SLOTS}
    snap["coverage"] = {"mine": coverage_of(inv, hero), "allies": {j: acov[j] for j in JOBS if j in acov},
                        "enemies": {j: ecov[j] for j in JOBS if j in ecov}, "enemy_spend": espend}

    # ---- stakes
    avg = score.get("enemy_avg_souls")
    pct = round(100 * (me["net_worth"] - avg) / avg, 1) if avg and me["net_worth"] is not None else None
    snap["stakes"] = {"respawn_s": respawn_s(clock_s), "richer_pct": pct, "richer_extra_s": richer_extra_s(clock_s, pct)}

    # ---- what nobody read (the forks' raw material)
    U("enemy ultimates: whether each is up or on cooldown is not on the screens read")
    U("Mid Boss: alive, respawning or being taken is not read")
    U("Walkers: which of ours are standing is not read (enemy Walkers destroyed = your open flex slots)")
    U("where the next fight is, and whether your team groups or splits: not read")
    U("your role on this team (front or back line, diving or being dived): not read")
    if any((query_item_props(x) or {}).get("imbue") for x in inv):
        U("the imbue target of your imbue item(s): not shown on the screens read")
    snap["unknown"] = unknown
    return snap


def query_item_props(name):
    try:
        return query().item_card_rows(name)["props"]
    except (KeyError, ValueError):
        return None


def save(path, snap):
    import json
    with open(path, "w", encoding="utf-8") as f:
        json.dump(snap, f, ensure_ascii=False, indent=1)


def load(path):
    import json
    with open(path, encoding="utf-8") as f:
        return json.load(f)


