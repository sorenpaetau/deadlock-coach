"""Throwaway: per-case postmortem facts for eval cases 01-12 (see eval/postmortem_v1.md). Prints a text dump.
Usage: python -I eval/postmortem_v1_facts.py > eval/postmortem_v1_facts.txt
Needs data/eval_matches/eval_12_matches.json (re-fetch with death details, damage matrix, objectives) and
data/eval_matches/builds/*.json. Unspent souls are an estimate: interpolated net worth minus souls spent
(upgrades pay the difference when the component is held; sells refund 50%, assumed)."""
import json, os, collections

ROOT = r"C:\Users\Soren\Desktop\deadlock-coach"
D = os.path.join(ROOT, "data", "deadlock-data", "data", "json")
items = json.load(open(os.path.join(D, "item-data.json"), encoding="utf-8"))
heroes = json.load(open(os.path.join(D, "hero-data.json"), encoding="utf-8"))
shop = {v["Id"]: v for v in items.values() if isinstance(v, dict) and v.get("Id") and v.get("Cost") and v.get("Name")}
key_of = {v["Id"]: k for k, v in items.items() if isinstance(v, dict) and v.get("Id")}
name_to_id = {v["Name"]: i for i, v in shop.items() if not v.get("IsDisabled")}  # two "Silencer" ids exist; the disabled one is never sold
comp_of = {i: [items[c]["Id"] for c in (v.get("Components") or []) if c in items] for i, v in shop.items()}
parents = collections.defaultdict(list)
for i, cs in comp_of.items():
    for c in cs:
        parents[c].append(i)
hname = {v["Id"]: v["Name"] for v in heroes.values() if isinstance(v, dict) and v.get("Id")}
SLOTN = {"Weapon": "Weapon", "Armor": "Vitality", "Tech": "Spirit"}
matches = {m["match_id"]: m for m in json.load(open(os.path.join(ROOT, "data", "eval_matches", "eval_12_matches.json"), encoding="utf-8"))}
L = json.load(open(os.path.join(ROOT, "eval", "labels.json")))["cases"]
A = json.load(open(os.path.join(ROOT, "eval", "answers.json")))
BD = os.path.join(ROOT, "data", "eval_matches", "builds")
THR = [800, 1600, 2400, 3200, 4800, 6400, 8000, 11200, 16000, 22400, 28800]


def clk(s):
    return f"{int(s)//60}:{int(s)%60:02d}"


def iname(i):
    return shop[i]["Name"] if i in shop else f"?{i}"


def load_build(hero_id, bid):
    p = os.path.join(BD, f"{bid}.json")
    if not bid or not os.path.exists(p):
        return None
    b = json.load(open(p, encoding="utf-8"))
    if "hero_build" not in b:
        return None
    hb = b["hero_build"]
    cats = []
    for c in hb["details"].get("mod_categories", []):
        mods = [(m.get("ability_id"), m.get("annotation")) for m in c.get("mods", [])]
        cats.append((c.get("name", ""), mods))
    return dict(name=hb.get("name"), updated=hb.get("last_updated_timestamp"), version=hb.get("version"), cats=cats)


def where_in_build(b, iid):
    """Return list of (category, how, annotation)."""
    out = []
    for ci, (cn, mods) in enumerate(b["cats"]):
        for mid, ann in mods:
            if mid == iid:
                out.append((f"#{ci+1} '{cn}'", "listed", ann))
            elif iid in comp_of.get(mid, []):
                out.append((f"#{ci+1} '{cn}'", f"component of {iname(mid)}", ann))
    return out


def snaps(pl):
    return sorted(pl.get("stats") or [], key=lambda x: x["time_stamp_s"])


def snap_at(pl, t):
    s = [x for x in snaps(pl) if x["time_stamp_s"] <= t]
    return s[-1] if s else None


def nw_interp(pl, t):
    ss = snaps(pl)
    prev = [x for x in ss if x["time_stamp_s"] <= t]
    nxt = [x for x in ss if x["time_stamp_s"] > t]
    if not prev:
        return None
    a = prev[-1]
    if not nxt:
        return a["net_worth"]
    b = nxt[0]
    f = (t - a["time_stamp_s"]) / (b["time_stamp_s"] - a["time_stamp_s"])
    return a["net_worth"] + f * (b["net_worth"] - a["net_worth"])


def buys(pl):
    return sorted(pl.get("items") or [], key=lambda x: x["game_time_s"])


def inventory(bl, t):
    owned = [p["item_id"] for p in bl if p["item_id"] in shop and not (p["sold_time_s"] and p["sold_time_s"] < t)]
    consumed = set()
    for i in owned:
        consumed.update(comp_of.get(i, []))
    return [i for i in owned if i not in consumed]


def spent_before(pl, t, inclusive=False):
    """Souls spent on shop items bought before t: upgrades pay the difference if the component was held; sells refund 50%."""
    tot = 0
    held = []
    for b in buys(pl):
        if not (b["game_time_s"] < t or (inclusive and b["game_time_s"] <= t)):
            continue
        i = b["item_id"]
        if i not in shop:
            continue
        cost = shop[i]["Cost"]
        comp_held = [c for c in comp_of.get(i, []) if c in held]
        if comp_held:
            cost -= sum(shop[c]["Cost"] for c in comp_held)
            for c in comp_held:
                held.remove(c)
        tot += cost
        held.append(i)
    # refunds for real sales (sold before t, and not consumed by an upgrade at the same second)
    for b in buys(pl):
        st = b["sold_time_s"]
        i = b["item_id"]
        if i in shop and st and st < t:
            upgraded = any(x["game_time_s"] == st and i in comp_of.get(x["item_id"], []) for x in buys(pl))
            if not upgraded:
                tot -= shop[i]["Cost"] // 2
    return tot


def invest(inv):
    c = collections.Counter()
    for i in inv:
        c[SLOTN.get(shop[i]["Slot"], shop[i]["Slot"])] += shop[i]["Cost"]
    return c


def next_thr(x):
    for t in THR:
        if x < t:
            return t
    return None


for cid, lab in L.items():
    m = matches[lab["match_id"]]
    t_target = None
    pl = [p for p in m["players"] if p["player_slot"] == lab["player_slot"]][0]
    bySlot = {p["player_slot"]: p for p in m["players"]}
    H = lambda s: hname.get(bySlot[s]["hero_id"], str(s)) if s in bySlot else ("world/creeps" if s == 0 else str(s))
    iid = name_to_id[lab["item"]]
    cand = [b for b in buys(pl) if b["item_id"] == iid and abs(b["game_time_s"] - lab["minute"] * 60) <= 6]
    t = cand[0]["game_time_s"]
    bl = buys(pl)
    idx = bl.index(cand[0])
    print("=" * 100)
    print(f"{cid} {lab['hero']} slot {pl['player_slot']} {pl['team']} buys {lab['item']} (T{lab['tier']}, {lab['cost']}, {SLOTN[shop[iid]['Slot']]}) at {clk(t)}; won={lab['team_won']} upgrade={lab['upgrade_of_held_item']}")
    print(f"  next: {lab['next_two_items']}; coach picks: {A[cid]}")
    # purchase sequence around t
    seq = [(clk(b['game_time_s']), iname(b['item_id']), (f"sold {clk(b['sold_time_s'])}" if b['sold_time_s'] else "")) for b in bl if b['item_id'] in shop]
    print("  all shop buys:", "; ".join(f"{a} {n}{' ('+s+')' if s else ''}" for a, n, s in seq))
    nonshop = [(clk(b['game_time_s']), b['item_id']) for b in bl if b['item_id'] not in shop and abs(b['game_time_s'] - t) <= 120]
    if nonshop:
        print("  non-shop (ability unlock/upgrade) entries within 2 min:", nonshop)
    same = [iname(b['item_id']) for b in bl if b['item_id'] in shop and abs(b['game_time_s'] - t) <= 30 and b is not cand[0]]
    print("  other shop buys within +-30s:", same)
    # build
    b = load_build(pl["hero_id"], pl.get("hero_build_id"))
    print(f"  hero_build_id={pl.get('hero_build_id')}")
    if b:
        import datetime
        print(f"  BUILD '{b['name']}' v{b['version']} last updated {datetime.datetime.utcfromtimestamp(b['updated']).date()} (match {m['start_time']})")
        for cn, mods in b["cats"]:
            print(f"    [{cn}] " + ", ".join(iname(x) + ("*" if a else "") for x, a in mods))
        for nm in [lab["item"]] + lab["next_two_items"] + A[cid]:
            w = where_in_build(b, name_to_id[nm])
            print(f"    -> {nm}: {w if w else 'NOT IN BUILD'}")
        # build adherence for this player
        ids_in = set()
        for cn, mods in b["cats"]:
            for x, a in mods:
                ids_in.add(x); ids_in.update(comp_of.get(x, []))
        sb = [x for x in bl if x['item_id'] in shop]
        print(f"    player's buys in build: {sum(1 for x in sb if x['item_id'] in ids_in)}/{len(sb)}; off-build: {[iname(x['item_id']) for x in sb if x['item_id'] not in ids_in]}")
    else:
        print("  BUILD: none fetchable")
    # snapshots
    ss = snaps(pl)
    print("  snapshots (t, NW, K/D/A, dmg_taken, player_dmg, death_loss):", [(clk(x['time_stamp_s']), x['net_worth'], f"{x['kills']}/{x['deaths']}/{x['assists']}", x['player_damage_taken'], x['player_damage'], x['gold_death_loss']) for x in ss if t - 400 <= x['time_stamp_s'] <= t + 200])
    s0 = [x for x in ss if x['time_stamp_s'] <= t - 270]
    s1 = [x for x in ss if x['time_stamp_s'] <= t]
    s2 = [x for x in ss if x['time_stamp_s'] > t]
    if s0 and s1:
        a, c = s0[-1], s1[-1]
        dt = (c['time_stamp_s'] - a['time_stamp_s']) / 60 or 1
        srcs = {k: c[k] - a[k] for k in c if k.startswith('gold_') and not k.startswith('gold_source') and isinstance(c[k], int)}
        print(f"  window snap {clk(a['time_stamp_s'])}->{clk(c['time_stamp_s'])}: NW +{c['net_worth']-a['net_worth']} ({(c['net_worth']-a['net_worth'])/dt:.0f}/min), dmg taken +{c['player_damage_taken']-a['player_damage_taken']}, dmg dealt +{c['player_damage']-a['player_damage']}, K/D/A +{c['kills']-a['kills']}/{c['deaths']-a['deaths']}/{c['assists']-a['assists']}, mitigated +{c['damage_mitigated']-a['damage_mitigated']}, heal_lost +{c['heal_lost']-a['heal_lost']}")
        print("     soul sources in window:", {k: v for k, v in srcs.items() if v})
    if s1 and s2:
        c, d = s1[-1], s2[0]
        print(f"  bracket snap {clk(c['time_stamp_s'])}->{clk(d['time_stamp_s'])}: NW +{d['net_worth']-c['net_worth']}, dmg taken +{d['player_damage_taken']-c['player_damage_taken']}, K/D/A +{d['kills']-c['kills']}/{d['deaths']-c['deaths']}/{d['assists']-c['assists']}")
    # unspent souls estimate
    nwi = nw_interp(pl, t)
    sp = spent_before(pl, t)
    print(f"  NW interpolated at buy {nwi:.0f}; spent before (pay-difference, 50% sell refund) {sp}; est unspent {nwi-sp:.0f}; price paid {shop[iid]['Cost'] - (sum(shop[c]['Cost'] for c in comp_of.get(iid, []) if c in inventory(bl[:idx], t)))}")
    for sn in ss:
        if sn['time_stamp_s'] <= t:
            last = sn
    print(f"  at last snapshot {clk(last['time_stamp_s'])}: NW {last['net_worth']} - spent {spent_before(pl, last['time_stamp_s'], True)} = unspent {last['net_worth']-spent_before(pl, last['time_stamp_s'], True)}")
    # deaths in window
    print("  player deaths (all, with window flag):")
    for dd in pl.get("death_details") or []:
        flag = "<<WINDOW" if t - 300 <= dd['game_time_s'] <= t else ""
        if dd['game_time_s'] <= t + 120:
            print(f"     {clk(dd['game_time_s'])} killed by {H(dd['killer_player_slot'])} ttk {dd['time_to_kill_s']:.1f}s dead {dd['death_duration_s']}s {flag}")
    # kills by player in window
    kills = []
    for q in m["players"]:
        for dd in q.get("death_details") or []:
            if dd['killer_player_slot'] == pl['player_slot'] and t - 300 <= dd['game_time_s'] <= t:
                kills.append((clk(dd['game_time_s']), H(q['player_slot'])))
    print("  kills by player in window:", kills)
    # team deaths in window
    team_d = collections.Counter(); enemy_d = collections.Counter()
    for q in m["players"]:
        for dd in q.get("death_details") or []:
            if t - 300 <= dd['game_time_s'] <= t:
                (team_d if q['team'] == pl['team'] else enemy_d)[H(dd['killer_player_slot'])] += 1
    print(f"  team deaths in window by killer: {dict(team_d)}; enemy deaths in window by killer: {dict(enemy_d)}")
    # incoming damage, whole match, by enemy & source
    inc = collections.defaultdict(collections.Counter)
    cc = collections.defaultdict(collections.Counter)
    for q in m["players"]:
        for e in q.get("damage_matrix") or []:
            if e['target_slot'] == pl['player_slot'] and e['dealer_slot'] != pl['player_slot']:
                if e['stat_type'] == 'damage' and e['source'] in ('Bullet', 'Ability', 'Melee', 'Misc', 'UnknownAbility'):
                    inc[H(e['dealer_slot'])][e['source']] += e['value']
                if e['stat_type'] == 'crowd_control':
                    cc[H(e['dealer_slot'])][e['source'].replace('Citadel_Graph_CrowdControl_', '')] += e['value']
    tot = collections.Counter()
    for k, v in inc.items():
        tot.update(v)
    print("  WHOLE-MATCH incoming damage by type:", dict(tot), " by enemy:", {k: dict(v) for k, v in sorted(inc.items(), key=lambda kv: -sum(kv[1].values()))})
    print("  WHOLE-MATCH incoming CC:", {k: dict(v) for k, v in cc.items()})
    # top named incoming sources
    named = collections.Counter()
    for q in m["players"]:
        for e in q.get("damage_matrix") or []:
            if e['target_slot'] == pl['player_slot'] and e['dealer_slot'] != pl['player_slot'] and e['stat_type'] == 'damage' and e['source'] not in ('Bullet', 'Ability', 'Melee', 'Misc', 'UnknownAbility', 'ability_unknown'):
                named[(H(e['dealer_slot']), e['source'])] += e['value']
    print("  WHOLE-MATCH top named incoming sources:", named.most_common(8))
    # enemy purchases in window + NW
    foes = [q for q in m["players"] if q['team'] != pl['team']]
    mates = [q for q in m["players"] if q['team'] == pl['team']]
    print("  enemy T2+ buys in [t-300, t]:")
    for q in foes:
        bb = [f"{clk(x['game_time_s'])} {iname(x['item_id'])}" for x in buys(q) if x['item_id'] in shop and shop[x['item_id']]['Tier'] >= 2 and t - 300 <= x['game_time_s'] <= t]
        print(f"     {hname[q['hero_id']]:<12} NW@t~{nw_interp(q, t):.0f} (5min ago {nw_interp(q, max(t-300,0)) or 0:.0f}) : {bb}")
    tnw = sum(nw_interp(q, t) for q in mates); enw = sum(nw_interp(q, t) for q in foes)
    tnw0 = sum(nw_interp(q, t - 300) or 0 for q in mates); enw0 = sum(nw_interp(q, t - 300) or 0 for q in foes)
    print(f"  team NW {tnw:.0f} vs enemy {enw:.0f} (diff {tnw-enw:+.0f}); 5 min earlier diff {tnw0-enw0:+.0f}")
    rank = sorted([(nw_interp(q, t), hname[q['hero_id']], q['team'] == pl['team']) for q in m['players']], reverse=True)
    print("  NW ranking at t:", [(f"{n:.0f}", h, 'ally' if a else 'ENEMY') for n, h, a in rank])
    # objectives
    obj = sorted([o for o in m.get("objectives") or [] if o['destroyed_time_s'] and o['destroyed_time_s'] <= t], key=lambda o: o['destroyed_time_s'])
    print("  objectives destroyed before t:", [(clk(o['destroyed_time_s']), o['team'], o['team_objective']) for o in obj])
    walkers_killed = sum(1 for o in obj if o['team'] != pl['team'] and o['team_objective'].startswith('Tier2'))
    print(f"  enemy walkers killed by player's team before t: {walkers_killed}  (flex slots = {min(walkers_killed, 2) + (1 if walkers_killed >= 3 else 0)} by the economy_and_slots.md rule)")
    print("  mid boss:", [(clk(x['destroyed_time_s']), x['team_killed'], x['team_claimed']) for x in m.get('mid_boss') or []])
    # inventory & slots
    inv_before = inventory(bl[:idx], t)
    inv_after = inventory(bl[:idx + 1], t + 0.5)
    print(f"  inventory before ({len(inv_before)}):", [iname(i) for i in inv_before])
    sold_near = [(iname(x['item_id']), clk(x['sold_time_s'])) for x in bl if x['item_id'] in shop and x['sold_time_s'] and t - 120 <= x['sold_time_s'] <= t + 60 and not any(y['game_time_s'] == x['sold_time_s'] and x['item_id'] in comp_of.get(y['item_id'], []) for y in bl)]
    print("  real sells within [-2min,+1min]:", sold_near)
    ib, ia = invest(inv_before), invest(inv_after)
    print(f"  investment (owned item cost) before {dict(ib)} after {dict(ia)}")
    cat = SLOTN[shop[iid]['Slot']]
    crossed = [x for x in THR if ib[cat] < x <= ia[cat]]
    print(f"  {cat} thresholds crossed by this buy: {crossed}; next threshold after {next_thr(ia[cat])}")
    # upgrade
    print(f"  is upgrade of held: {[iname(c) for c in comp_of.get(iid, []) if c in inv_before]}; upgrades into: {[iname(p) for p in parents.get(iid, [])]}")
