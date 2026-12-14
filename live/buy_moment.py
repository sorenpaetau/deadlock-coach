"""Buy moment: the shop frames' part of the match memory, and the pieces coach/snapshot.py derives a shop moment from.

    python live/buy_moment.py SHOP_FRAME.png --hero Celeste --history <tab readings dir> [--shop-readings DIR]
    (prints the Snapshot of that shop moment as JSON)

What it holds
  - the loaded build settled in the match memory from every shop read so far (st['shop']: tiles merged across
    frames by their place on screen; a tile in a one-tile box counts once it was read at the same place twice;
    headers by vote; a different set of tiles at the same places = the player loaded another build);
  - the shop moments so far (own items, souls in hand, the item lists then), for sold items, the income estimate
    and "new since the previous shop moment";
  - the own HUD under the shop (souls in hand, item cells, empty and locked cells);
  - the build's author notes from a build file fetched from deadlock-api (data/matches/builds/,
    data/matches/build_versions/; gitignored) when its name and items match what is on screen.
Facts only: no wording, no advice. The record of one moment is coach/snapshot.py; its text is coach/sections.py.

Game time: the shop covers the clock. A shop frame's time = capture time - the median (capture - clock) of the last
10 Tab reads (live/buy_memory.py).
"""
import argparse
import difflib
import glob
import json
import os
import re
import sys

if __name__ == '__main__' and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
from live import match_state as MS  # noqa: E402
from live import read_shop as RS    # noqa: E402
from live import buy_memory as BMM  # noqa: E402
from game import catalog  # noqa: E402
from game import text as T  # noqa: E402
from game.errors import exits_on_input_error  # noqa: E402

SAME_PLACE = 15          # px: a tile read at the same place in two frames
SWITCH_MIN_TILES = 6     # a build switch needs at least this many lattice tiles in the frame ...
SWITCH_SHARE = 0.5       # ... and fewer than this share of them agreeing with the settled build
BUILD_DIRS = ('data/matches/builds', 'data/matches/build_versions')


def mmss(t):
    return T.mmss(t, signed=False, none='?')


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
    try:
        return {i['id']: i['name'] for i in catalog.get().api_items if i.get('name')}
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


# ---------------------------------------------------------------- the block
def sold_items(moments, inv, unread, clock_s, I):
    """Items seen in your own HUD at an earlier shop moment and gone now without an upgrade that holds them:
    {item: (last seen held, first seen gone)}. Only moments whose own HUD was fully read count."""
    seq = [(m['clock_s'], m['inv']) for m in moments if not m.get('unread') and m.get('clock_s') is not None]
    if not unread:
        seq.append((clock_s, inv))
    out = {}
    for i, (t, held) in enumerate(seq):
        holds = set(held) | {c for x in held for c in I.comps(x)}
        for x in list(out):
            if x in holds:
                del out[x]                       # bought again
        if i:
            pt, prev = seq[i - 1]
            for x in prev:
                if x not in holds and x not in out:
                    out[x] = (pt, t)
    return out


def income_rate(moments, inv, unread, souls, clock_s, I, min_gap=150, max_gap=480):
    """Souls per minute between the latest earlier shop moment at least `min_gap` s back (and at most `max_gap`)
    and now: change in souls in hand plus what the item change cost. None when an item was sold in between (the
    refund is not known), a HUD read was incomplete, or souls were not read."""
    if souls is None or unread or clock_s is None:
        return None
    for m in reversed(moments):
        if m.get('clock_s') is None or m.get('souls') is None or m.get('unread'):
            continue
        dt = clock_s - m['clock_s']
        if dt < min_gap:
            continue
        if dt > max_gap:
            return None
        holds = set(inv) | {c for x in inv for c in I.comps(x)}
        if any(x not in holds for x in m['inv']):
            return None                          # sold in between: refund unknown
        spent = sum(I.cost(x) or 0 for x in inv) - sum(I.cost(x) or 0 for x in m['inv'])
        return (souls - m['souls'] + spent) * 60 / dt, dt, m['clock_s']
    return None


def author_notes(build, hero_id):
    """The build author's notes from a fetched build file that matches the settled build (title and items), or
    None: {version, order_check, file, categories: [{index, name, optional, description, items: [{item, note}]}]}.
    The title is used here to find the file and is not returned."""
    if not build:
        return None
    on_screen = {t['item'] for c in build['categories'] for t in c['tiles']}
    idn = id_names()
    hb, src = find_build_file(build['title'], hero_id, on_screen, idn)
    if not hb:
        return None
    cats = []
    for i, c in enumerate(hb['details']['mod_categories'], 1):
        names = [idn.get(m['ability_id'], m['ability_id']) for m in c['mods']]
        cats.append({'index': i, 'name': (c.get('name') or '').strip(), 'optional': bool(c.get('optional')),
                     'description': (c.get('description') or '').strip(),
                     'items': [{'item': n, 'note': (m.get('annotation') or '').strip()} for m, n in zip(c['mods'], names)]})
    api_order = [[x['item'] for x in c['items']] for c in cats]
    screen_order = [[t['item'] for t in c['tiles']] for c in build['categories']]
    flat_api = [x for c in api_order for x in c]
    flat_scr = [x for c in screen_order for x in c]
    if api_order == screen_order:
        check = 'same'
    elif all(x in flat_api for x in flat_scr) and \
            all(flat_api.index(x) < flat_api.index(y) for x, y in zip(flat_scr, flat_scr[1:])):
        check = 'same order, screen read incomplete'
    else:
        check = 'order differs from the screen read'
    return {'version': hb.get('version'), 'order_check': check, 'file': src, 'categories': cats}


# ---------------------------------------------------------------- offline driver (saved frames)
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


def moment(st, rd, R, clock_s, inv):
    """Append this shop moment to the match memory (after its snapshot is built: the snapshot compares with the
    moments before it)."""
    unread = sum(1 for x in (((rd.get('hud') or {}).get('items') or {}).get('slots') or []) if x.get('state') == 'unknown')
    st['shop']['moments'].append({'file': rd.get('file'), 'clock_s': clock_s, 'tab_clock': (R or {}).get('clock'),
                                  'inv': inv, 'unread': unread, 'lists': BMM.lists_snapshot(st),
                                  'souls': ((rd.get('hud') or {}).get('souls_in_hand') or {}).get('value')})


@exits_on_input_error
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('frame', help='a saved shop_*.png')
    ap.add_argument('--hero', required=True)
    ap.add_argument('--history', required=True, help='folder with the Tab readings of the same match')
    ap.add_argument('--shop-readings', help='folder of shop readings of the same match (default <history>/shop)')
    a = ap.parse_args()
    from live import coach_live as CLV
    print(json.dumps(CLV.offline_buy_snapshot(a.frame, a.hero, a.history, a.shop_readings)[0], ensure_ascii=False,
                     indent=1))


if __name__ == '__main__':
    main()
