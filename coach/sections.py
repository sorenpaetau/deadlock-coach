"""Context as named sections: what a coach request is made of, one function per kind of context.

A section is a function from a context (`Ctx`: the Snapshot of this moment, the structured ontology's query module,
optionally match facts) to text, or None when it has nothing to say. It is registered with

    @section(name, kind, says, cache="turn", default=True)

- kind: fact (game files and tested rules), moment (this moment, read from the screen by code), measured
  (deadlock-api counts), opinion (guides, build authors), method (how strong players decide);
- says: one line telling the model what the block is and where it came from (the request's "what each block is"
  paragraph is written from these lines, so it never falls out of step);
- cache: session (same all session), match (same all match), turn (new every press); the request orders blocks
  by it and puts the cache breakpoints on the boundaries (coach/request.py);
- default: on in the modes that list it, unless False (then only `--with NAME` adds it).

A mode is a list of section names (MODES). Adding a kind of context is one function and one name; removing one
is deleting a name or `--without NAME` for one run. Facts and prices only: no section ranks or advises.
"""
import json
import os

from game import text as T

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = {}
KINDS = ("fact", "moment", "measured", "opinion", "method")
TIERS = ("session", "match", "turn")


def section(name, kind, says, cache="turn", default=True):
    assert kind in KINDS and cache in TIERS, (name, kind, cache)

    def reg(fn):
        SECTIONS[name] = {"name": name, "kind": kind, "says": says, "cache": cache, "default": default, "fn": fn}
        return fn
    return reg


class Ctx:
    """What a section may look at. `snap`: the Snapshot (coach/snapshot.py); `q`: ontology/structured/query.py;
    `facts`: match facts (review only, not used yet)."""

    def __init__(self, snap, q=None, facts=None):
        self.snap = snap
        if q is None:
            from ontology.structured import query as q
        self.q = q
        self.facts = facts


def read(p):
    with open(os.path.join(PROJECT, p), encoding="utf-8") as f:
        return f.read()


def mmss(t):
    return T.mmss(t, signed=False, none="?")


def k(n):
    return "?" if n is None else f"{n:,}"


def kda(x):
    return "/".join(map(str, x)) if x else "?"


def names(xs):
    return ", ".join(xs) if xs else "none"


# ---------------------------------------------------------------- session: rules and method
@section("rules.economy", "fact", cache="session",
         says="the shop's prices and spending steps, verbatim from ontology/mechanics/economy_and_slots.md")
def rules_economy(ctx):
    from coach.prompt import md_section
    text = read("ontology/mechanics/economy_and_slots.md")
    got = [md_section(text, h) for h in (r"Tiers and costs", r"Investment bonuses")]
    return "\n\n".join(g for g in got if g) or None


@section("method.book", "method", cache="session", default=False,
         says="playbook/BUYING.md whole: how strong players decide a buy, synthesised from named creators; a "
              "way of thinking, not game facts")
def method_book(ctx):
    return read("playbook/BUYING.md").strip()


@section("opinion.situations", "opinion", cache="session", default=False,
         says="what video guides and Reddit threads say, by game state, with who says it (playbook/situations.md); "
              "opinion, evidence to weigh")
def opinion_situations(ctx):
    from coach.prompt import opinion_layer
    return opinion_layer()[0] or None


# ---------------------------------------------------------------- match: kits
def threat_heroes(snap, n_hit=2, n_rich=2):
    """Enemies that matter for this moment: the two who did the most damage on your death panels, and the two
    richest."""
    t = (snap.get("damage_taken") or {}).get("by_enemy") or {}
    out = [h for h, _ in sorted(t.items(), key=lambda kv: -sum(kv[1].values()))[:n_hit]]
    rich = sorted((e for e in snap.get("enemies") or [] if e.get("souls")), key=lambda e: -e["souls"])[:n_rich]
    out += [e["hero"] for e in rich if e["hero"] not in out]
    known = {e["hero"] for e in snap.get("enemies") or []}
    return [h for h in out if h in known]


@section("hero.me", "fact", cache="match",
         says="your hero's kit from the game files (ontology/structured): abilities, numbers per upgrade tier, "
              "what each applies")
def hero_me(ctx):
    h = (ctx.snap.get("me") or {}).get("hero")
    if not h:
        return None
    try:
        return ctx.q.hero_card(h, compact=True)
    except (KeyError, ValueError):
        return f"{h}: no card in the structured files"


@section("enemy.kits", "fact", cache="match",
         says="kits of the enemies that matter now (the two who did most damage on your death panels, the two "
              "richest) from "
              "the game files; one line for each other enemy")
def enemy_kits(ctx):
    from coach import snapshot as SNAP
    enemies = [e["hero"] for e in ctx.snap.get("enemies") or []]
    if not enemies:
        return None
    full = threat_heroes(ctx.snap)
    out = []
    for h in full:
        try:
            out.append(ctx.q.hero_card(h, compact=True))
        except (KeyError, ValueError):
            out.append(f"{h}: no card in the structured files")
    rest = [h for h in enemies if h not in full]
    if rest:
        lines = []
        for h in rest:
            kit = SNAP.kit_jobs(h)
            jobs = sorted({j for _, js in kit for j in js}, key=SNAP.JOBS.index)
            lines.append(f"- {h}: {', '.join(n for n, _ in kit) or 'no card'}"
                         + (f" (kit brings: {', '.join(SNAP.JOB_NAME[j] for j in jobs)})" if jobs else ""))
        out.append("Other enemies (full card by `lookup`):\n" + "\n".join(lines))
    return "\n\n".join(out)


@section("measured.matchups", "measured", cache="match", default=False,
         says="win rates of your hero against each enemy hero at >= 101 badge, whole match and same lane "
              "(stats/matchups.json, deadlock-api); counts, not reasons")
def matchups(ctx):
    path = os.path.join(PROJECT, "stats", "matchups.json")
    me = (ctx.snap.get("me") or {}).get("hero")
    if not me or not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    h = doc["heroes"].get(me)
    if not h or not h["matches"]:
        return None
    base = h["wins"] / h["matches"]
    rows = [f"{me} overall: {base:.0%} of {h['matches']:,} matches ({doc['window']}; under {doc['thin_below']} "
            "matches = thin)."]
    for e in (x["hero"] for x in ctx.snap.get("enemies") or []):
        cells = []
        for key, lab in (("vs", "any lane"), ("vs_lane", "same lane")):
            w, n = h[key].get(e, (None, 0))
            if n:
                cells.append(f"{lab} {w / n:.0%} ({w / n - base:+.0%}, n={n:,}{', thin' if n < doc['thin_below'] else ''})")
        rows.append(f"- vs {e}: " + ("; ".join(cells) or "no matches recorded"))
    return "\n".join(rows)


# ---------------------------------------------------------------- turn: this moment
COVER_MAX = 4      # names shown per class; the rest as "+N more"
STALE_S = 60       # a summary line resting on a read older than this says how old it is


def as_of_text(now, age_s):
    """'as of 5:10, 7 min ago' for a read older than STALE_S seconds, else ''. `age_s`: one age or several (the
    oldest is named, with the newest when they differ by a minute or more)."""
    ages = [a for a in (age_s if isinstance(age_s, (list, tuple)) else [age_s]) if a is not None]
    if now is None or not ages or max(ages) <= STALE_S:
        return ""
    old, new = max(ages), min(ages)
    ago = lambda a: f"{round(a / 60)} min ago" if a >= 90 else f"{a} s ago"
    if old - new >= 60:
        return f"as of {mmss(now - old)}-{mmss(now - new)}, up to {ago(old)}"
    return f"as of {mmss(now - old)}, {ago(old)}"


def as_of(now, age_s):
    """' (as of 5:10, 7 min ago)' or ''."""
    t = as_of_text(now, age_s)
    return f" ({t})" if t else ""


def coverage_line(cov):
    """One short line per side: each class with its source names (kit abilities marked, a name held twice as x2),
    at most COVER_MAX, then "+N more". Who holds what is in the hero lines and the cards."""
    from coach import snapshot as SNAP
    parts = []
    for j in SNAP.JOBS:
        names = {}
        for s in cov.get(j) or []:
            n = s["source"] if isinstance(s, dict) else s
            names[n] = names.get(n, 0) + 1
        if not names:
            parts.append(f"{SNAP.JOB_NAME[j]}: none")
            continue
        shown = [n + (f" x{c}" if c > 1 else "") for n, c in names.items()]
        more = len(shown) - COVER_MAX
        parts.append(f"{SNAP.JOB_NAME[j]}: " + ", ".join(shown[:COVER_MAX]) + (f", +{more} more" if more > 0 else ""))
    return " | ".join(parts)


@section("state.situation", "moment",
         says="this moment in a few lines, read from the screen by code: score and lean, souls and slots, alive "
              "or dead, what has been killing you, who is rich, what each side brings, what dying costs")
def situation(ctx):
    from coach import snapshot as SNAP
    s = ctx.snap
    at, me, sc = s["at"], s["me"], s["score"]
    L = []
    rec = at.get("source") == "record"
    when = f"Game time {mmss(at['clock_s'])} ({'at the shop' if at['kind'] == 'shop' else 'Tab press'})."
    if rec:
        when += " Cut from the match record at this time, not read from a screen: souls are net worth (exact at " \
                "the record's samples, on a straight line between them), every player's items and tiers as of now."
    if at.get("board_clock_s") is not None:
        when += f" The scoreboard figures (score, souls, items, tiers) are from the board read at " \
                f"{mmss(at['board_clock_s'])}, {at['board_age_s']} s before."
    L.append(when)
    now = at.get("clock_s")
    board_age = as_of(now, at.get("board_age_s"))
    if sc.get("gap") is not None:
        lean = sc["lean"] + ("" if sc.get("lean_settled", True) else ", within rounding of the line")
        g = f"Score{board_age}: souls {k(sc['souls'][0])} vs {k(sc['souls'][1])}, gap {sc['gap']:+,} ({sc['gap_pct']:+.1f}% " \
            f"of theirs" + ("" if sc["gap_range"][0] == sc["gap_range"][1] else
                            f"; the screen rounds, so {sc['gap_range'][0]:+,} to {sc['gap_range'][1]:+,}") + f"): {lean}"
        if sc.get("gap_was") is not None:
            g += f"; it was {sc['gap_was']:+,} at {mmss(sc['gap_was_s'])}"
        L.append(g + (f". Kills {sc['kills'][0]}-{sc['kills'][1]}." if sc.get("kills") else "."))
    elif sc.get("gap_disputed"):
        la = sc.get("last_agreed")
        L.append("Score: the soul gap on the last board is not reliable (two readings disagree)"
                 + (f"; last agreed {la['gap']:+,}, {la['age_s']} s earlier." if la else "."))
    slots = me["slots"]
    d = s["deaths"]
    kd = f"K/D/A {kda(me['kda'])}, net worth {k(me['net_worth'])}{board_age}"
    if me.get("kda") and d.get("count") is not None and d["count"] > me["kda"][1]:
        # the shop frame proves a death the older board read does not have: say so, never two counts unexplained
        kd = (f"K/D/A {kda(me['kda'])} and net worth {k(me['net_worth'])} on the board read at "
              f"{mmss(at.get('board_clock_s'))}; you have died since: {d['count']} death"
              f"{'s' if d['count'] > 1 else ''} now")
    you = (f"You: {me['hero']} level {k(me['level'])}, {k(me['souls_in_hand'])} souls in hand, "
           f"{k(slots['free'])} of {k(slots['usable'])} slots free; {kd}")
    if me.get("income_per_min"):
        you += f"; income about {me['income_per_min']:,.0f} a minute over the last {me['income_span_s'] // 60} min"
    L.append(you + ".")
    L.append(f"Your items ({len(me['items'])}): {names(me['items'])}"
             + (f"; {me['items_unread']} more cell(s) not read" if me["items_unread"] else "") + ".")
    ab = [f"{a['name']} " + ("not read" if a["tier"] is None else "locked" if a["tier"] < 0 else f"T{a['tier']}")
          for a in me["abilities"]]
    ages = {a.get("age_s") for a in me["abilities"] if a["tier"] is not None}
    if ab and len(ages) > 1 and any(x is not None and x > STALE_S for x in ages):
        # columns read at different times: each says its own age
        ab = [x + (as_of(now, a.get("age_s")) if a["tier"] is not None else "") for x, a in zip(ab, me["abilities"])]
        L.append("Your abilities: " + ", ".join(ab) + ".")
    elif ab:
        age = me.get("abilities_age_s")
        L.append("Your abilities: " + ", ".join(ab) + (as_of(now, age) if age and age > STALE_S else
                                                       f" (read {age} s before now)" if age else "") + ".")
    if me["alive"]:
        L.append("Alive." if at["kind"] == "shop" else "Alive on this frame.")
    else:
        d_ = s["deaths"]
        L.append(f"Dead now, respawn in {k(me['respawn_in_s'])} s; "
                 + (f"this death was read on the Tab screen (no. {d_['count']})." if d_.get("dead_now_read") else
                    "this death has not been read on the Tab screen (killer and damage unknown)."))
    steps = [f"{sl} {st['spent']:,} (+{st['bonus_now']:g}{st['unit']}), next +{st['bonus_next']:g} at "
             f"{st['threshold']:,}: {st['need']:,} to go" for sl, st in me["next_step"].items() if st["need"]]
    if steps:
        L.append("Your spending steps: " + "; ".join(steps) + ".")
    t = s.get("damage_taken")
    if t:
        by = sorted(t["by_enemy"].items(), key=lambda kv: -sum(kv[1].values()))
        enemy = "; ".join(f"{h} {sum(v.values()):,} (" + ", ".join(f"{ty} {n:,}" for ty, n in
                                                                    sorted(v.items(), key=lambda x: -x[1])) + ")"
                          for h, v in by[:4])
        mix = ", ".join(f"{ty} {p}%" for ty, p in sorted((t["mix"] or {}).items(), key=lambda x: -x[1]))
        kb = ", ".join(f"{h} {n}" for h, n in sorted(t["killing_blows"].items(), key=lambda x: -x[1]))
        if t.get("window"):
            L.append(f"What has killed you (damage from enemy heroes in about the 40 s before each of {t['panels']} of "
                     f"your {k(d['count'])} deaths, match record to {mmss(t['window']['to_s'])}; typed by "
                     f"{t['typed_by']}): {enemy}. Typed mix {mix}. Killing blows: {kb or 'none'}.")
        else:
            read = [p for p in d.get("panels") or [] if p.get("rows") is not None]
            nos = [p["no"] for p in read]
            later = [n for n in d.get("without_panel") or [] if nos and n > max(nos)]
            last = max((p["read_at_s"] for p in read if p.get("read_at_s") is not None), default=None)
            age = None if last is None or now is None else now - last
            cover = (f"death{'s' if len(nos) > 1 else ''} {', '.join(map(str, nos))} of your {k(d['count'])}, "
                     f"panel{'s' if len(nos) > 1 else ''} read {', '.join(mmss(p['read_at_s']) for p in read)}"
                     + (f", the last {round(age / 60)} min ago" if age is not None and age > STALE_S else "")
                     + (f"; death{'s' if len(later) > 1 else ''} {', '.join(map(str, later))} since "
                        f"{'have' if len(later) > 1 else 'has'} no panel, so who killed you then is not known"
                        if later else ""))
            L.append(f"What has killed you ({cover}; {t['hidden']:,} of {t['total']:,} damage in the panels was "
                     f"behind 'Show More'): {enemy}. Typed mix {mix}. Killing blows: {kb or 'not read'}.")
    elif d.get("count"):
        L.append(f"Deaths: {d['count']}; no damage panel read, so what killed you is not known.")
    es = s.get("enemies") or []
    if es:
        fed = [f"{e['hero']} {k(e['souls'])}" for e in es if e.get("rich") == "fed"]
        poor = [f"{e['hero']} {k(e['souls'])}" for e in es if e.get("rich") == "poor"]
        med = sc.get("lobby_median_souls")
        L.append(f"Rich{board_age}: {names(fed)}; poor: {names(poor)} (more than {SNAP.FED_PCT:g}% off the lobby "
                 f"median {k(None if med is None else round(med))}).")
    cov = s["coverage"]
    mine = {j: list(v) for j, v in cov["mine"].items()}           # yours first, then teammates'
    for j, v in cov["allies"].items():
        mine.setdefault(j, []).extend(v)
    ta = as_of_text(now, [a.get("items_age_s") for a in s.get("allies") or []])
    L.append("Your side brings (your kit and items, teammates' items" + (f"; theirs {ta}" if ta else "") + "): "
             + coverage_line(mine) + ".")
    sp = cov["enemy_spend"]
    tot = sum(sp.values())
    te = as_of_text(now, [e.get("items_age_s") for e in es])
    L.append("Enemies bring (kits and items" + (f"; items {te}" if te else "") + "): "
             + coverage_line(cov["enemies"])
             + (". Their item spend: " + ", ".join(f"{x} {v:,} ({100 * v // tot}%)" for x, v in
                                                   sorted(sp.items(), key=lambda x: -x[1])) if tot else "") + ".")
    st = s["stakes"]
    if st["respawn_s"] is not None:
        line = f"Dying now costs about {st['respawn_s']} s of respawn"
        if st["richer_pct"] is not None:
            line += (f"; you are {abs(st['richer_pct']):g}% {'richer' if st['richer_pct'] > 0 else 'poorer'} than the "
                     f"enemy average, which adds {st['richer_extra_s']} s")
        L.append(line + " (ontology/mechanics/macro.md, Respawn time; between its table rows read as straight lines).")
    return "\n".join(L)


MARK = {"owned": "owned", "shop_owned": "the shop marks it owned; not in the item cells read"}


def tile_text(t):
    m = t["mark"]
    if m == "owned":
        return f"{t['item']} [owned]"
    if m == "inside":
        return f"{t['item']} [inside {t['inside']}]"
    if m == "shop_owned":
        return f"{t['item']} [shop marks it owned]"
    head = f"{t['item']} T{t['tier']}"
    if t.get("pay") is None:
        return head
    bits = [f"{t['pay']:,}" + (f" with {', '.join(t['held_components'])} held" if t.get("held_components") else "")]
    if t.get("shares_component_with"):
        bits.append(f"shares that component with {', '.join(t['shares_component_with'])}")
    if t.get("affordable") is False:
        bits.append(f"short {t['short']:,}" + (f", ~{t['short_min']:g} min" if t.get("short_min") else ""))
    if m == "sold":
        bits.append(f"sold between {mmss(t['sold_between'][0])} and {mmss(t['sold_between'][1])}")
    if m == "unread":
        lm = t.get("last_mark")
        bits.append("tile not read on this frame" + (f"; last {'marked owned' if lm['owned'] else 'not owned'} at "
                                                     f"{mmss(lm['s'])}" if lm else ""))
    return f"{head} [{'; '.join(bits)}]"


@section("plan.build", "moment",
         says="your loaded build in its order, as read from the shop over the match: what you own, and what each "
              "missing item costs you now")
def plan_build(ctx):
    p = ctx.snap.get("plan") or {}
    if not p.get("build_read"):
        return None
    me = ctx.snap["me"]
    order = "the build file's order (the build the record names)" if ctx.snap["at"].get("source") == "record" \
        else "screen order"
    L = [f"Categories in {order}, items left to right. A price is what you pay now (less any component you "
         "hold); affordable unless marked short."]
    for c in p["categories"]:
        name = c["name"] or "(name not read)"
        L.append(f"{c['index']}. {name}{' (optional)' if c['optional'] else ''}: "
                 + " | ".join(tile_text(t) for t in c["tiles"]))
    if p.get("next"):
        L.append(f"First item not owned, in order: {p['next']['item']} (category {p['next']['category']}).")
    extra = me.get("items_not_in_build")
    if extra:
        L.append(f"Your items not in this build: {', '.join(extra)}.")
    if me.get("new_since_last_shop") is not None and me.get("last_shop_s") is not None:
        L.append(f"Since your last shop visit ({mmss(me['last_shop_s'])}): bought {names(me['new_since_last_shop'])}; "
                 f"sold {names(me['sold_since_last_shop'])}.")
    return "\n".join(L)


@section("plan.author_notes", "opinion",
         says="what the loaded build's author wrote per category and item (a deadlock-api build file matching the "
              "screen); the author's opinion, not game facts")
def plan_notes(ctx):
    p = ctx.snap.get("plan") or {}
    an = p.get("author_notes")
    if not an:
        return None
    done = {c["index"] for c in p["categories"]
            if c["tiles"] and all(t["mark"] in ("owned", "inside", "shop_owned") for t in c["tiles"])}
    L = []
    if an.get("order_check") != "same":
        L.append(f"(The file's order: {an['order_check']}.)")
    for c in an["categories"]:
        if c["index"] in done:
            continue
        notes = [f"   {x['item']}: {x['note']}" for x in c["items"] if x["note"]]
        if not (c["description"] or notes):
            continue
        L.append(f"{c['index']}. {c['name'] or '(no name)'}{' (optional)' if c['optional'] else ''}"
                 + (f" - {c['description']}" if c["description"] else ""))
        L += notes
    return "\n".join(L) or None


# ---- candidates: a menu of facts and prices, no order of preference
_COMPS = None


def components(q):
    global _COMPS
    if _COMPS is None:
        _COMPS = {}
        for r in q.relations:
            if r["p"] == "upgrades_into":
                _COMPS.setdefault(q._name(r["o"]), []).append(q._name(r["s"]))
    return _COMPS


def all_comps(q, item):
    out = []
    for c in components(q).get(item, []):
        out += [c] + all_comps(q, c)
    return out


def item_row(q, name):
    try:
        return q.item_card_rows(name)
    except (KeyError, ValueError):
        return None


def price_now(q, item, owned):
    """(pay, held components) for an item given the items held: list price less held components' list prices."""
    r = item_row(q, item)
    if not r or not r["props"].get("cost"):
        return None, []
    held = [c for c in all_comps(q, item) if c in owned]
    top = [c for c in held if not any(c in all_comps(q, h) for h in held if h != c)]   # outermost held only
    return r["props"]["cost"] - sum((item_row(q, c) or {"props": {}})["props"].get("cost") or 0 for c in top), top


def does(q, name, n=140):
    r = item_row(q, name)
    if not r:
        return ""
    from coach.prompt import clip
    lines = [e["line"] for e in r["effects"] if e["verb"] == "applies"][:2]
    stats = [stat_text(k_, v) for k_, v in r["props"].items()
             if k_ not in ("slot", "tier", "cost", "activation", "cooldown_s") and isinstance(v, (int, float))]
    return clip("; ".join(stats + ([r["summary"]] if r.get("summary") else lines)), n)


def stat_text(key, v):
    for suf, unit in (("_pct", "%"), ("_per_s", "/s"), ("_m", " m"), ("_s", " s")):
        if key.endswith(suf):
            return f"{key[:-len(suf)].replace('_', ' ')} {v:g}{unit}"
    return f"{key.replace('_', ' ')} {v:g}"


def job_items(q, job, owned):
    from coach import snapshot as SNAP
    out = []
    for eid, e in q.entities.items():
        if e["type"] != "item" or not (e["props"].get("tier") or 0) <= 4 or e["name"] in owned:
            continue
        if job in SNAP.item_jobs(e["name"]):
            out.append((e["props"].get("cost") or 0, e["name"]))
    return [n for _, n in sorted(out)]


MAX_CANDIDATES = 8


@section("items.candidates", "moment",
         says="a menu of up to eight items a player would have in mind now, by why each is listed (next in the "
              "build, completes a spending step, answers what this match shows); facts and prices, not a ranking")
def candidates(ctx):
    from coach import snapshot as SNAP
    q, s = ctx.q, ctx.snap
    me, p = s["me"], s.get("plan") or {}
    owned = set(me["items"])
    souls = me.get("souls_in_hand")
    rows, seen = [], set()

    def add(item, why, pay=None, held=()):
        if item in seen or item in owned or len(rows) >= MAX_CANDIDATES:
            return
        r = item_row(q, item)
        if not r:
            return
        if pay is None:
            pay, held = price_now(q, item, owned)
        seen.add(item)
        pr = r["props"]
        price = f"{pay:,}" + (f" ({pr['cost']:,} less {', '.join(held)} held)" if held else "")
        if souls is not None and pay is not None and pay > souls:
            price += f", short {pay - souls:,}"
        rows.append(f"- {item} ({pr.get('slot')} T{pr.get('tier')}, {price}): {why}. {does(q, item)}")

    # 1. next in the build
    tiles = [(c, t) for c in p.get("categories") or [] for t in c["tiles"]
             if t["mark"] is None or (t["mark"] == "unread" and not (t.get("last_mark") or {}).get("owned"))]
    req = [x for x in tiles if not x[0]["optional"]][:3]
    for c, t in req:
        add(t["item"], f"next in your build (category {c['index']})", t.get("pay"), t.get("held_components") or ())
    # 2. completes a spending step within the souls in hand
    for sl, st in me["next_step"].items():
        if not st["need"] or souls is None or st["need"] > souls:
            continue
        opts = sorted((t.get("pay") or 0, t["item"]) for c, t in tiles
                      if t.get("slot") == sl and (t.get("pay") or 0) >= st["need"] and (t.get("pay") or 0) <= souls)
        if opts:
            add(opts[0][1], f"in your build; reaches the {sl} step (+{st['bonus_next']:g}{st['unit']}, "
                            f"{st['need']:,} to go)")
    # 3. answers to what this match shows
    t = s.get("damage_taken") or {}
    mix = t.get("mix") or {}
    if mix:
        ty, pct = max(mix.items(), key=lambda x: x[1])
        if pct >= 50:
            res = [x for x in q.damage_answer_rows(ty)["resist"] if x["item"] not in owned]
            for x in res[:2]:
                val = " + ".join([f"{x['innate']:g}%"] * bool(x["innate"])
                                 + [f"{m:g}% {c}".strip() for m, c in x["conditional"][:1]])
                add(x["item"], f"{ty} resist {val}; {ty} is {pct}% of the typed damage on your death panels")
    cov = s["coverage"]
    mine = set(cov["mine"]) | set(cov["allies"])
    if "sustain" in cov["enemies"] and "anti_heal" not in cov["mine"]:
        n = len(cov["enemies"]["sustain"])
        for it in job_items(q, "anti_heal", owned)[:1]:
            add(it, f"anti-heal; enemies have {n} sources of healing or lifesteal"
                    + ("; a teammate already brings anti-heal" if "anti_heal" in mine else ""))
    if "lockdown" in cov["enemies"] and "cleanse" not in cov["mine"]:
        n = len(cov["enemies"]["lockdown"])
        for it in job_items(q, "cleanse", owned)[:1]:
            add(it, f"cleanse or lockdown protection; enemies have {n} sources of lockdown")
    if not rows:
        return None
    return ("Listed by reason, not by preference; prices are for your items now. Full entries by `lookup`.\n"
            + "\n".join(rows))


@section("board.detail", "moment",
         says="each player's items, souls and K/D/A from the scoreboard reads, with what is new since your last "
              "shop visit")
def board_detail(ctx):
    s = ctx.snap
    es, al = s.get("enemies") or [], s.get("allies") or []
    if not (es or al):
        return None
    board_age = s["at"].get("board_age_s")
    if s["at"].get("source") == "record":
        L = ["Items, souls (net worth) and K/D/A as of now from the match record; enemy ability tiers in slot order "
             "(0 = locked or not upgraded)."]
    else:
        L = ["Items as of the last board read unless a line says otherwise; enemy ability tiers in slot order "
             "(0 = locked or not upgraded; the board does not tell them apart)."]

    def items(x):
        if x["items"] is None:
            return "items not read"
        age = "" if x["items_age_s"] == board_age else f" (read {x['items_age_s']} s before now)"
        return ", ".join(x["items"]) + age

    for e in es:
        line = f"- {e['hero']}: {k(e['souls'])} souls{' (' + e['rich'] + ')' if e.get('rich') else ''}, K/D/A " \
               f"{kda(e['kda'])}"
        if e.get("tiers"):
            line += ", tiers " + "/".join("?" if x is None else str(x) for x in e["tiers"])
        line += f"; {items(e)}"
        if e.get("new_items") is not None:
            line += f"; new since {mmss(e['new_since_s'])}: {names(e['new_items'])}"
        L.append(line)
    if al:
        L.append("Teammates:")
        for a in al:
            L.append(f"- {a['hero']}: {k(a['souls'])} souls, K/D/A {kda(a['kda'])}; {items(a)}")
    return "\n".join(L)


@section("deaths.detail", "moment",
         says="your death panels read this match: what hit you, with which ability, how much (Tab screen, "
              "Incoming Damage panel)")
def deaths_detail(ctx):
    d = ctx.snap["deaths"]
    if not d.get("panels"):
        return None
    if all(p.get("rows") is None for p in d["panels"]):        # from a match record: the killer of each death
        return "Your deaths so far (match record: killer only; what hit you is in the situation block): " + "; ".join(
            f"{p['no']}. {mmss(p['at_s'])} {p['killer'] or 'no hero'}" for p in d["panels"]) + "."
    L = []
    for p in d["panels"]:
        rows = sorted(p["rows"], key=lambda r: -r["amount"])[:5]
        L.append(f"Death {p['no']} (panel read {mmss(p['read_at_s'])}): total {k(p['total'])}"
                 + (f", {p['hidden']:,} behind 'Show More'" if p.get("hidden") else "")
                 + f"; killer {p['killer'] or 'not read'}; "
                 + "; ".join(f"{r['attacker'] + ' ' if r['attacker'] else ''}{r['source'] or '?'} {r['amount']:,} "
                             f"{r['type'] or 'untyped'}" for r in rows))
    return "\n".join(L)


@section("read.unknown", "moment",
         says="what this read could not see: the raw material for 'if this, then that' when the choice hinges on it")
def unknown(ctx):
    u = ctx.snap.get("unknown") or []
    return "\n".join(f"- {x}" for x in u) or None


# ---------------------------------------------------------------- modes
MODES = {
    "live_buy": {"brief": "live_buy",
                 "sections": ["rules.economy", "method.book", "opinion.situations",
                              "hero.me", "enemy.kits", "measured.matchups",
                              "state.situation", "plan.build", "plan.author_notes", "items.candidates",
                              "board.detail", "deaths.detail", "read.unknown"]},
}
# A Tab press uses the same sections: the build and souls in hand come from the match memory and the HUD.
MODES["live_tab"] = dict(MODES["live_buy"])


def mode_sections(mode, with_=(), without=()):
    """The section names a request for `mode` uses: those on by default, plus `with_`, minus `without`, in the
    mode's order (a name not in the mode is appended)."""
    for n in list(with_) + list(without):
        if n not in SECTIONS:
            raise KeyError(f"unknown section {n!r}; --list-sections shows them")
    listed = MODES[mode]["sections"]
    names_ = [n for n in listed if (SECTIONS[n]["default"] or n in with_) and n not in without]
    return names_ + [n for n in with_ if n not in listed and n not in without]


def list_sections():
    out, shown = [], {}
    for m, spec in MODES.items():
        same = next((k for k, v in shown.items() if v == spec), None)
        if same:
            out.append(f"mode {m}: the same sections and brief as {same}")
            continue
        shown[m] = spec
        out.append(f"mode {m} (brief coach/briefs/{spec['brief']}.md):")
        for n in spec["sections"]:
            s = SECTIONS[n]
            out.append(f"  {n:<20} {s['kind']:<9} {s['cache']:<8} {'on ' if s['default'] else 'off'}  {s['says']}")
    return "\n".join(out)
