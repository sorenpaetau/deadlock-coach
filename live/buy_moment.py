"""Buy moment: one shop frame + the match memory -> one text block of facts for the coach.

    python live/buy_moment.py SHOP_FRAME.png --hero Celeste --history <tab readings dir> [--shop-readings DIR]

What it joins
  - the shop read of this frame (live/read_shop.py through read_frame): build title, category boxes in screen
    order, tiles in order, owned marks; the HUD under the shop: souls in hand, own item cells, empty and locked
    slots;
  - the loaded build settled in the match memory from every shop read so far (tiles merged across frames by their
    place on screen; a tile in a one-tile box counts once it was read at the same place twice; headers by vote;
    a different set of tiles at the same places = the player loaded another build);
  - the latest Tab read (live/state_read.py) for enemies, souls and the gap, labelled with its age;
  - prices, tiers and components from the game files (calc Data), and the build's author notes from a build file
    fetched from deadlock-api (data/matches/builds/, data/matches/build_versions/; gitignored) when its name and
    items match what is on screen.
Facts only: no advice. Each line says where it comes from.

Game time: the shop covers the clock. A shop frame's time = capture time - the median (capture - clock) of the last
10 Tab reads (live/buy_memory.py). Ability tiers, slots, deaths, death panels and item lists come from the
match memory in live/buy_memory.py, each with the game time it was read.
"""
import argparse
import difflib
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import match_state as MS          # noqa: E402
import read_shop as RS            # noqa: E402
import buy_memory as BMM          # noqa: E402

SAME_PLACE = 15          # px: a tile read at the same place in two frames
SWITCH_MIN_TILES = 6     # a build switch needs at least this many lattice tiles in the frame ...
SWITCH_SHARE = 0.5       # ... and fewer than this share of them agreeing with the settled build
BUILD_DIRS = ('data/matches/builds', 'data/matches/build_versions')


def mmss(t):
    return MS.mmss(t) if t is not None else '?'


def clean_title(t):
    t = re.sub(r'\s+i$', '', (t or '').strip())
    return t or None


def title_sim(a, b):
    if not a or not b:
        return 0.0
    a, b = a.lower(), b.lower()
    m = sum(x.size for x in difflib.SequenceMatcher(None, a, b).get_matching_blocks())
    return m / max(1, min(len(a), len(b)))


def vote(d, k, n=1):
    if k:
        d[k] = d.get(k, 0) + n


def top(d):
    return max(d.items(), key=lambda kv: kv[1])[0] if d else None


# ---------------------------------------------------------------- memory
def new_shop():
    return {'build': None, 'previous_builds': [], 'moments': []}


def new_build(first):
    return {'title_votes': {}, 'positions': [], 'first': first, 'last': first, 'frames': 0}


def frame_tiles(rd):
    sh = rd.get('shop') or {}
    out = []
    for c in sh.get('categories') or []:
        for t in c['tiles']:
            out.append(dict(t, lattice=True, header=c.get('header'), description=c.get('description'),
                            optional_tag=c.get('optional_tag'), optional_colour=c.get('optional_colour')))
    for t in sh.get('unconfirmed') or []:
        out.append(dict(t, lattice=False))
    return out


def find_pos(b, t):
    for p in b['positions']:
        if abs(p['cx'] - t['cx']) <= SAME_PLACE and abs(p['cy'] - t['cy']) <= SAME_PLACE:
            return p
    return None


def fold_shop(st, rd, clock_s):
    """Fold one shop reading into st['shop'] (in place). Returns a list of notes (build switch etc.)."""
    sh = st.setdefault('shop', new_shop())
    notes = []
    s = rd.get('shop') or {}
    if s.get('state') != 'open':
        return notes
    tiles = frame_tiles(rd)
    lat = [t for t in tiles if t['lattice']]
    b = sh['build']
    if b and len(lat) >= SWITCH_MIN_TILES:
        agree = sum(1 for t in lat if (p := find_pos(b, t)) and top(p['votes']) == t['item'])
        if agree < SWITCH_SHARE * len(lat):
            notes.append(f"build switch at {mmss(clock_s)}: {agree} of {len(lat)} tiles match the build settled since "
                         f"{mmss(b['first'])}")
            sh['previous_builds'].append({'title': top(b['title_votes']), 'first': b['first'], 'last': b['last']})
            b = None
    if b is None:
        b = sh['build'] = new_build(clock_s)
    b['frames'] += 1
    b['last'] = clock_s
    if b['first'] is None:
        b['first'] = clock_s
    vote(b['title_votes'], clean_title(s.get('build_title')))
    for t in tiles:
        p = find_pos(b, t)
        if p is None:
            p = {'cx': t['cx'], 'cy': t['cy'], 'votes': {}, 'lattice': 0, 'single': 0, 'hdr': {}, 'desc': {}, 'opt': {}}
            b['positions'].append(p)
        vote(p['votes'], t['item'])
        p['lattice' if t['lattice'] else 'single'] += 1
        vote(p['hdr'], t.get('header'))
        vote(p['desc'], t.get('description'))
        vote(p['opt'], str(bool(t.get('optional_tag') or t.get('optional_colour'))))
        if t.get('owned_mark') is not None:
            p['mark'] = {'owned': bool(t['owned_mark']), 'clock_s': clock_s, 'file': rd.get('file')}
    return notes


def settled_build(sh):
    """The build as far as it is settled: [{index, header, description, optional, tiles: [{item, pos}]}] in order."""
    b = (sh or {}).get('build')
    if not b:
        return None
    # a place counts once read twice (a 1-tile box only ever reads as a single); in the first frame, once. An
    # item at two places (a hovered, enlarged tile; tooltip text on the lattice) keeps the place read most often.
    need = 2 if b['frames'] >= 2 else 1
    best = {}
    for p in b['positions']:
        n = p['lattice'] + p['single']
        if (p['lattice'] >= need or p['single'] >= 2 or (need == 1 and p['lattice'])) and n >= need:
            it = top(p['votes'])
            if it not in best or n > best[it][0]:
                best[it] = (n, p)
    # a place read once on the lattice also counts when it sits on the lattice of the places already settled
    # (same row, whole pitches apart): early in a match, and tiles often covered. Tooltip text that passed the
    # lattice check in one frame (two 'builds into' names side by side) sits off the settled rows.
    rows = [p for _, p in best.values()]
    for p in b['positions']:
        it = top(p['votes'])
        if it in best or not p['lattice']:
            continue
        for q in rows:
            dx = abs(p['cx'] - q['cx']) % RS.PITCH_X
            if abs(p['cy'] - q['cy']) <= 20 and min(dx, RS.PITCH_X - dx) <= 14:
                best[it] = (p['lattice'] + p['single'], p)
                break
    pts = [{'cx': p['cx'], 'cy': p['cy'], 'item': it, 'p': p} for it, (n, p) in best.items()]
    boxes = RS.group_boxes(pts)
    cats = []
    for i, bx in enumerate(boxes):
        hv, dv, ov = {}, {}, {}
        for t in bx['tiles']:
            for k, n in t['p']['hdr'].items():
                vote(hv, k, n)
            for k, n in t['p']['desc'].items():
                vote(dv, k, n)
            for k, n in t['p']['opt'].items():
                vote(ov, k, n)
        order = sorted(bx['tiles'], key=lambda t: (t['row'], t['col']))
        cats.append({'index': i + 1, 'header': top(hv), 'description': top(dv), 'optional': top(ov) == 'True',
                     'tiles': [{'item': t['item'], 'pos': t['p']} for t in order]})
    return {'title': top(b['title_votes']), 'first': b['first'], 'last': b['last'], 'frames': b['frames'],
            'categories': cats}


# ---------------------------------------------------------------- the build file (author notes)
def find_build_file(title, hero_id, items_on_screen, id_to_name):
    """Newest version of a fetched build whose name matches the title and whose items match the screen."""
    best = None
    for d in BUILD_DIRS:
        for f in glob.glob(os.path.join(ROOT, d, '*.json')):
            try:
                data = json.load(open(f, encoding='utf-8'))
            except (OSError, ValueError):
                continue
            for x in (data if isinstance(data, list) else [data]):
                hb = x.get('hero_build') if isinstance(x, dict) else None
                if not hb or (hero_id and hb.get('hero_id') != hero_id):
                    continue
                if title_sim(title, hb.get('name')) < 0.8:
                    continue
                names = {id_to_name.get(m['ability_id']) for c in hb['details']['mod_categories'] for m in c['mods']}
                share = len(names & items_on_screen) / max(1, len(items_on_screen))
                if share < 0.9:
                    continue
                key = (hb.get('version') or 0, hb.get('last_updated_timestamp') or 0)
                if best is None or key > best[0]:
                    best = (key, hb, os.path.relpath(f, ROOT))
    return (best[1], best[2]) if best else (None, None)


def id_names():
    p = os.path.join(ROOT, 'data', 'api_assets', 'items.json')
    try:
        return {i['id']: i['name'] for i in json.load(open(p, encoding='utf-8')) if i.get('name')}
    except (OSError, ValueError):
        return {}


# ---------------------------------------------------------------- facts per item
class Items:
    def __init__(self, D):
        self.D = D

    def key(self, name):
        return self.D.item_by_name.get((name or '').lower())

    def cost(self, name):
        k = self.key(name)
        return self.D.shop[k]['Cost'] if k else None

    def tier(self, name):
        k = self.key(name)
        return self.D.shop[k].get('Tier') if k else None

    def comps(self, name):
        """Every component under an item, recursively (names)."""
        k = self.key(name)
        out, todo = [], list(self.D.shop[k].get('Components') or []) if k else []
        while todo:
            c = todo.pop()
            if c in self.D.shop:
                out.append(self.D.shop[c]['Name'])
                todo.extend(self.D.shop[c].get('Components') or [])
        return out


def hud_items(rd):
    """Own item cells from the HUD under the shop: (items read, cells not read, empty, locked)."""
    slots = (((rd.get('hud') or {}).get('items') or {}).get('slots')) or []
    read = [s['item'] for s in slots if s.get('state') == 'item']
    unread = [s for s in slots if s.get('state') == 'unknown']
    empty = sum(1 for s in slots if s.get('state') == 'empty')
    locked = sum(1 for s in slots if s.get('state') == 'locked')
    return read, unread, empty, locked, len(slots)


def enemy_snapshot(R):
    return {e['hero']: sorted({i for v in (e.get('items') or {}).values() for i in v}) for e in (R or {}).get('enemies') or []}


# ---------------------------------------------------------------- the block
def render(rd, st, R, D, clock_s, clock_note, tab_note, hero=None):
    sh = st.get('shop') or {}
    I = Items(D)
    out = []
    s = rd.get('shop') or {}
    build = settled_build(sh)
    souls = ((rd.get('hud') or {}).get('souls_in_hand') or {}).get('value')
    inv, unread, empty, locked, ncells = hud_items(rd)
    out.append(f"Shop open at game time about {mmss(clock_s)} ({clock_note}). Frame {rd.get('file')}.")
    out.append(BMM.local_line(st, (st.get('buy') or {}).get('hero_override')))
    if s.get('state') == 'dimmed':
        out.append("The shop is dimmed by a dialog (e.g. choosing an ability to imbue); owned marks not read.")
    if s.get('popups'):
        out.append("On screen over the shop: " + ', '.join(s['popups']) + '.')
    # souls and slots
    prices = {1: 800, 2: 1600, 3: 3200, 4: 6400}
    try:
        import state_read as SR
        prices = {t: v[0] for t, v in SR.tier_prices(D).items()}
    except Exception:
        pass
    lv = ((rd.get('hud') or {}).get('level') or {}).get('value')
    out.append(f"Level: {lv} [HUD read]." if lv is not None else "Level: not read on this frame.")
    if souls is not None:
        aff = [f"T{t} {p:,}: {souls // p}" for t, p in sorted(prices.items())]
        out.append(f"Souls in hand: {souls:,} [HUD read]. Items of each tier affordable now (price: count): "
                   + '; '.join(aff) + " [prices: game files].")
    else:
        out.append("Souls in hand: not read on this frame.")
    out.append(f"Own items [HUD read]: {len(inv)} read" + (f", {len(unread)} cell(s) not read" if unread else '')
               + ": " + (', '.join(inv) or 'none') + '.')
    out.append(BMM.render_slots(st, clock_s, len(inv) + len(unread) if ncells else None)
               + (f" This frame: {locked} padlock(s), {empty} empty cell(s)." if ncells else ''))
    owned = set(inv)
    held_comps = {c: x for x in inv for c in I.comps(x)}
    # the build
    if not build or not build['categories']:
        out.append("Loaded build: not read yet (no clean shop read in this match).")
    else:
        names_now = {t['item'] for c in s.get('categories') or [] for t in c['tiles']}
        n_tiles = sum(len(c['tiles']) for c in build['categories'])
        seen_now = sum(1 for c in build['categories'] for t in c['tiles'] if t['item'] in names_now)
        out.append(f"Loaded build: \"{build['title']}\" (title and order settled from {build['frames']} shop read(s) "
                   f"since {mmss(build['first'])}: {n_tiles} tiles so far, a tile never read clearly is not listed; "
                   f"this read saw {seen_now} of them).")
        out.append("Build in its order (category by category; inside a category left to right, top to bottom). "
                   "Marks: OWNED = in your items; in X = consumed into X you hold (the shop stamps it OWNED); "
                   "shop mark = stamped OWNED, not in the HUD read; comp Y held = Y is a component, the upgrade "
                   "costs the difference [record, economy_and_slots.md]; buy = affordable now; short N; "
                   "? = tile not read this frame (last mark and when).")
        next_req, next_any = None, None
        for c in build['categories']:
            parts = []
            for t in c['tiles']:
                it = t['item']
                cost, tier = I.cost(it), I.tier(it)
                tag = f"T{tier}" if tier else ''
                mark = None
                now = next((x for cc in s.get('categories') or [] for x in cc['tiles'] if x['item'] == it), None) \
                    or next((x for x in s.get('unconfirmed') or [] if x['item'] == it), None)
                shop_owned = now.get('owned_mark') if now else None
                if it in owned:
                    mark = 'OWNED'
                elif it in held_comps:
                    mark = f"in {held_comps[it]}"
                elif shop_owned:
                    mark = 'shop mark (owned)'
                elif now is None:
                    pm = t['pos'].get('mark')
                    mark = f"? (last read {'owned' if pm and pm['owned'] else 'not owned'} at {mmss(pm['clock_s'])})" \
                        if pm else '? (not read)'
                if mark is None or mark.startswith('?'):
                    have = [x for x in I.comps(it) if x in owned]
                    pay = cost - sum(I.cost(x) or 0 for x in have) if cost else None
                    m2 = (f"comp {', '.join(have)} held, pays {pay:,}" if have else f"{cost:,}") if cost else ''
                    lack = [x for x in I.comps(it) if x not in owned and x not in held_comps]
                    if cost and lack and not have:
                        m2 += f" (component {', '.join(lack)} not held)"
                    if souls is not None and pay is not None:
                        m2 += ', buy' if pay <= souls else f", short {pay - souls:,}"
                    mark = (mark + '; ' if mark else '') + m2
                    if not (mark.startswith('?') and 'last read owned' in mark):
                        if next_any is None:
                            next_any = (it, c['index'])
                        if next_req is None and not c['optional']:
                            next_req = (it, c['index'])
                parts.append(f"{it} {tag} [{mark}]")
            hdr = c['header'] or '(name not read)'
            opt = ' (OPTIONAL)' if c['optional'] else ''
            out.append(f"  {c['index']}. {hdr}{opt}: " + ' | '.join(parts))
        if next_req or next_any:
            out.append("First not-yet-owned item in build order: "
                       + (f"{next_req[0]} (category {next_req[1]}, first non-optional)" if next_req else 'none in non-optional categories')
                       + (f"; counting optional categories: {next_any[0]} (category {next_any[1]})"
                          if next_any and next_any != next_req else '') + '.')
        in_build = {t['item'] for c in build['categories'] for t in c['tiles']}
        extra = [x for x in inv if x not in in_build]
        if extra:
            out.append("Your items not in the loaded build as read so far: " + ', '.join(extra) + '.')
    # sold / gone since the previous shop moment
    prev = (sh or {}).get('moments', [])[-1] if (sh or {}).get('moments') else None
    if prev:
        marked = {t['item'] for c in s.get('categories') or [] for t in c['tiles'] if t.get('owned_mark')}
        gone = [x for x in prev.get('inv') or [] if x not in owned and x not in marked
                and not any(x in I.comps(y) for y in owned)]
        newi = [x for x in inv if x not in (prev.get('inv') or [])]
        if unread or prev.get('unread'):
            out.append(f"Your items since the previous shop moment ({mmss(prev['clock_s'])}): not compared "
                       f"({len(unread)} own cell(s) not read now, {prev.get('unread') or 0} then; a delta needs two full reads).")
        else:
            out.append(f"Since the previous shop moment ({mmss(prev['clock_s'])}): your new items: {', '.join(newi) or 'none'}; "
                       f"gone without an upgrade read (sold): {', '.join(gone) or 'none'} [HUD reads].")
    snap = enemy_snapshot(R)
    # abilities, deaths, enemies, teammates, the gap: from the match memory (Tab frames), each with its time
    enemies = [p['hero'].rstrip('?') for p in (R or {}).get('players') or [] if p.get('team') == 'enemy']
    mates = [p['hero'].rstrip('?') for p in (R or {}).get('players') or [] if p.get('team') == 'ours' and not p.get('you')]
    if not enemies:
        lists = BMM.B(st)['lists']
        enemies = sorted(h for h, L in lists.items() if L.get('team') == 'enemy')
        mates = sorted(h for h, L in lists.items() if L.get('team') == 'ours' and h.lower() != (hero or '').lower())
    if hero:
        out.extend(BMM.render_abilities(st, hero, clock_s, enemies))
    out.extend(BMM.render_deaths(st, clock_s))
    prevl = prev.get('lists') if prev else None
    out.append("Enemy items [confident icon reads of a column with no covered cell; each list is as of its own read]"
               + ("" if prev else "; no earlier shop moment in this match") + ":")
    out.extend(BMM.render_lists(st, clock_s, 'enemy', enemies, prevl if prev else None))
    if mates:
        out.append("Teammates' items [same rule]:")
        out.extend(BMM.render_lists(st, clock_s, 'ours', mates))
    if R:
        g = R.get('gap') or {}
        sp = R.get('since_prev') or {}
        if g.get('souls') is not None:
            lo, hi = g.get('range') or (g['souls'], g['souls'])
            trend = (f"; it was {sp['gap_was']:+,} at {sp['clock']}" if sp.get('gap_was') is not None else '')
            out.append(f"Soul gap at the Tab read {R.get('clock')} (us minus them): {g['souls']:+,} "
                       f"({g.get('pct_of_enemy')}% of enemy souls), honest range {lo:+,} to {hi:+,} because the "
                       f"screen rounds souls to 1k{trend}. Called {str(g.get('call')).upper()} by this reader's own "
                       f"convention (5% of enemy souls), not a game rule"
                       + ("" if g.get('call_settled', True) else "; the call changes within the range") + ".")
        else:
            out.append(f"Soul gap at the Tab read {R.get('clock')}: not read.")
        out.append("Per enemy (souls at that read; FED/POOR = this reader's convention, +-25% of the lobby median): "
                   + '; '.join(f"{p['hero']} {p['souls']:,}" + (f" {p['mark'].upper()}" if p.get('mark') else '')
                               for p in R.get('players') or [] if p.get('team') == 'enemy' and p.get('souls')) + '.')
    out.append(tab_note)
    # what the read cannot show
    cannot = ["the shop shows no clock (game time is capture time minus the median offset of earlier Tab reads)",
              "the shop shows no ability tiers, kills or enemy items (those lines come from Tab frames, with their time)",
              "the imbue target of Mystic Expansion-type items (not shown on either screen as read)",
              "a tile covered by a tooltip, banner or the Sell bubble keeps its last mark",
              "HUD cells marked not read may hold an item"]
    if unread:
        cannot.append(f"{len(unread)} own item cell(s) not read on this frame")
    out.append("This read cannot show: " + '; '.join(cannot) + '.')
    out.append("Tool arguments for this moment: budget: " + (f"{souls}" if souls is not None else "null")
               + " (souls in hand) and owned_items: [" + ', '.join(f'"{x}"' for x in inv + [
                   t['item'] for c in s.get('categories') or [] for t in c['tiles']
                   if t.get('owned_mark') and t['item'] not in owned and t['item'] not in held_comps])
               + "] for `what_answers` and `lookup` (affordable answers first, with the price to pay given what is owned);"
               " the calculator's `brief: true` gives one line per candidate.")
    return '\n'.join(out), snap, inv


def author_notes(build, hero_id, owned=()):
    if not build:
        return '', None
    on_screen = {t['item'] for c in build['categories'] for t in c['tiles']}
    idn = id_names()
    hb, src = find_build_file(build['title'], hero_id, on_screen, idn)
    if not hb:
        return '', None
    lines = []
    owned = set(owned or ())
    skipped = 0
    for i, c in enumerate(hb['details']['mod_categories'], 1):
        names = [idn.get(m['ability_id'], m['ability_id']) for m in c['mods']]
        if names and all(n in owned for n in names):
            skipped += 1
            continue                     # every item of this category is owned: its notes no longer bear on a buy
        head = f"{i}. {c['name']}" + (' (optional)' if c.get('optional') else '')
        if c.get('description'):
            head += f" - {c['description'].strip()}"
        lines.append(head)
        for m, n in zip(c['mods'], names):
            if m.get('annotation') and n not in owned:
                lines.append(f"   {n}: {m['annotation'].strip()}")
    if skipped:
        lines.append(f"({skipped} categor{'y' if skipped == 1 else 'ies'} left out: every item in it is owned)")
    api_order = [[idn.get(m['ability_id']) for m in c['mods']] for c in hb['details']['mod_categories']]
    screen_order = [[t['item'] for t in c['tiles']] for c in build['categories']]
    flat_api = [x for c in api_order for x in c]
    flat_scr = [x for c in screen_order for x in c]
    if api_order == screen_order:
        check = 'same categories and item order as the screen read'
    elif all(x in flat_api for x in flat_scr) and \
            all(flat_api.index(x) < flat_api.index(y) for x, y in zip(flat_scr, flat_scr[1:])):
        check = (f'the screen read so far ({len(flat_scr)} of its {len(flat_api)} items) is in the same order; '
                 'the screen list above is what was read')
    else:
        check = 'its order differs from the screen read; the screen list above is what was read'
    text = (f"<build_author_notes source=\"deadlock-api build file, version {hb.get('version')}; {check}\">\n"
            "What the build's author wrote per category and item. This is the author's opinion, not a game fact.\n"
            + '\n'.join(lines) + "\n</build_author_notes>")
    return text, {'version': hb.get('version'), 'order_check': check, 'file': src}


# ---------------------------------------------------------------- offline driver (saved frames)
def clock_from_tab(shop_rd, tab_rd):
    c = MS.clock_s((tab_rd.get('clock') or {}).get('value'))
    if c is None:
        return None, None
    gap = MS.cap_abs(shop_rd) - MS.cap_abs(tab_rd)
    if gap < -43200:
        gap += 86400
    return c + gap, gap


def clock_from_history(hist, captured_s, last=10):
    """Game time of a capture from the Tab readings before it: median of (capture - clock) over the last `last`
    of them, so one misread clock (27:45 read as 23:45 happened) does not move it. Returns (clock_s, n)."""
    offs = []
    for f in glob.glob(os.path.join(hist or '', 'tab_*.json')):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError):
            continue
        c = MS.clock_s((d.get('clock') or {}).get('value'))
        if d.get('kind') != 'tab' or c is None or not d.get('captured'):
            continue
        cs = MS.cap_abs(d)
        if cs <= captured_s:
            offs.append((cs, cs - c))
    if not offs:
        return None, 0
    offs = [o for _, o in sorted(offs)[-last:]]
    offs.sort()
    return captured_s - offs[len(offs) // 2], len(offs)


def latest_tab(hist, captured_s, hero=None):
    """The last Tab reading captured at or before captured_s with a clock read (and, given the local hero, with
    that hero read on the board: a frame half covered by a banner can lose the names)."""
    best = None
    for f in glob.glob(os.path.join(hist, 'tab_*.json')):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if d.get('kind') != 'tab' or not (d.get('clock') or {}).get('value') or not d.get('captured'):
            continue
        cs = MS.cap_abs(d)
        if hero and not any(((p.get('hero') or {}).get('value') or '').lower() == hero.lower()
                            for p in d.get('players') or []):
            continue
        if cs <= captured_s and (best is None or cs > best[0]):
            best = (cs, f, d)
    return best


def moment(st, rd, R, clock_s, snap, inv):
    unread = sum(1 for x in (((rd.get('hud') or {}).get('items') or {}).get('slots') or []) if x.get('state') == 'unknown')
    st['shop']['moments'].append({'file': rd.get('file'), 'clock_s': clock_s, 'tab_clock': (R or {}).get('clock'),
                                  'inv': inv, 'enemies': snap, 'unread': unread, 'lists': BMM.lists_snapshot(st),
                                  'souls': ((rd.get('hud') or {}).get('souls_in_hand') or {}).get('value')})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('frame', help='a saved shop_*.png')
    ap.add_argument('--hero', required=True)
    ap.add_argument('--history', required=True, help='folder with the Tab readings of the same match')
    ap.add_argument('--shop-readings', help='folder of shop readings of the same match (default <history>/shop)')
    a = ap.parse_args()
    import coach_live as CLV
    print(CLV.offline_buy_block(a.frame, a.hero, a.history, a.shop_readings)[0])


if __name__ == '__main__':
    main()
