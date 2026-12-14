"""Read the shop screen (build view) from one 3440x1440 screenshot: plain code, no vision model.

    python -X utf8 live/read_shop.py SHOP.png [SHOP2.png ...]       # prints a short summary per frame

What the shop screen gives (measured on matches 153174882 and 154070738, logs/2026-12-13_buy_moment.md):
  - a teal title bar (x 1345-2830, y ~35-100) with the loaded build's title, "Quick Buy" and "Build Browser (R)";
  - the build as category boxes flowed left to right, top to bottom, in the build's own category order; each box
    has a header (the category name, an OPTIONAL tag on optional categories, the author's description) and tiles
    flowed left to right, top to bottom; tile pitch 109 px across, 160 px down; boxes 30-40 px apart;
  - per tile: shop art, a tier badge in the top-right triangle coloured by slot (orange weapon, green vitality,
    purple spirit), the item name under the art; an OWNED stamp with a tick in the top-left corner when the item
    is owned or an upgrade of it is owned; an UPGRADE stamp when a component is owned; a red tint when it cannot
    be bought now (prices are not printed on build tiles);
  - things that cover tiles: hover tooltips (item / ability), "No Nearby Shop", the imbue dialog (dims the shop).
  - no game clock (the shop covers the scoreboard header); the HUD (souls in hand, own item slots) stays visible
    bottom left and is read by read_frame.read_hud.

Method: one Windows OCR pass over the panel (words with boxes). Lines that fuzzy-match an item name (>= 0.8,
one or two lines, small text) are candidate tile names. A candidate is a tile when another candidate sits on the
same row a whole number of pitches away, or one row pitch above/below and aligned (the lattice check; tooltip
text, tooltip titles and the Sell bubble land off it). A lone tile (a one-tile box) is returned as `unconfirmed`
with its header; the match memory (live/buy_moment.py) accepts it once read at the same place twice. (Tried and
dropped: tier-badge colour vs slot, which is washed out on owned and red-tinted tiles.) Tiles are grouped into
category boxes by geometry, boxes ordered by band then x. The header of a box is the OCR text above its first
row; the category name is told from the author's description by text colour (name cream, description beige),
optional boxes by the OPTIONAL tag or the blue-grey box colour (narrow boxes have no tag). Owned: NCC against
two UI-glyph templates cut from shop frames (live/glyphs_shop/): the tick in the tile's top-left corner (passive
items) or the OWNED stamp (green minus red; active items have only the stamp).
"""
import difflib
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PANEL = (1340, 30, 2840, 1300)
TEAL = np.array([92, 168, 184])
BEIGE = np.array([88, 77, 63])
PITCH_X, PITCH_Y = 109, 160
# tile geometry relative to the centre of the name text block (cx, cy), measured on owned/red/normal tiles
TILE_L, TILE_R, TILE_T, TILE_B = -50, 48, -124, 40
TICK_MIN, STAMP_MIN = 0.65, 0.60   # owned tick / OWNED stamp NCC cuts (cross-checked between the two matches, see the log)
ROW_TOL = 7             # names of one row: centre heights within this many px (measured spread <= 3)


# ---------------------------------------------------------------- is the shop open?
def shop_state(a):
    """'open', 'dimmed' (a modal such as the imbue dialog darkens the shop) or None (no shop). The title bar's
    teal is the most stable mark: (92,168,184) on every open frame of both matches; tooltips cover parts of it, so
    five strips are tried. The beige panel patch is the fallback (it is covered by some bottom tooltips)."""
    hits, dim = 0, 0
    for x0 in (1400, 1700, 2000, 2300, 2600):
        s = a[35:50, x0:x0 + 150].reshape(-1, 3).astype(float)
        med = np.median(s, 0)
        if np.abs(med - TEAL).max() < 12 and s.std(0).mean() < 25:
            hits += 1
        elif s.std(0).mean() < 20 and med.max() > 30:
            r = med / TEAL
            if 0.45 < r.mean() < 0.9 and r.max() - r.min() < 0.12:
                dim += 1
    if hits >= 2:
        return 'open'
    r = a[1000:1250, 2567:2817].reshape(-1, 3)
    med = np.median(r, axis=0)
    if np.abs(med - BEIGE).max() < 8 and r.std(axis=0).mean() < 10:
        return 'open'
    if dim >= 3:
        return 'dimmed'
    return None


# ---------------------------------------------------------------- helpers
def fuzzy(word, vocab, cutoff):
    w = (word or '').strip().lower()
    best, bs = None, 0.0
    for v in vocab:
        r = difflib.SequenceMatcher(None, w, v.lower()).ratio()
        if r > bs:
            best, bs = v, r
    return (best, round(bs, 2)) if bs >= cutoff else (None, round(bs, 2))


_TPL = {}


def _zn(x):
    x = x - x.mean()
    n = np.linalg.norm(x)
    return x / n if n else x


def template(name):
    """UI glyph templates cut from shop frames of both test matches (live/glyphs_shop/): the owned tick
    (luminance) and the OWNED stamp (green minus red). Stored as 8-bit images; NCC ignores the scaling."""
    if name not in _TPL:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glyphs_shop', name)
        _TPL[name] = _zn(np.asarray(Image.open(p).convert('L')).astype(np.float64))
    return _TPL[name]


def best_ncc(patch, T, shifts=9):
    h, w = T.shape
    best = -1.0
    for dy in range(shifts):
        for dx in range(shifts):
            q = patch[dy:dy + h, dx:dx + w]
            if q.shape != T.shape:
                continue
            best = max(best, float(_zn(q).ravel() @ T.ravel()))
    return round(best, 3)


def tick(a, cx, cy):
    """NCC of the tile's top-left corner against the owned tick (a white check in a grey square)."""
    x0, y0 = int(cx + TILE_L - 4), int(cy + TILE_T - 4)
    p = a[y0:y0 + 34, x0:x0 + 34].astype(np.float64).mean(-1)
    return best_ncc(p, template('owned_tick.png'))


def stamp(a, cx, cy):
    """NCC of the band across the tile art against the OWNED stamp (mint text), on green minus red."""
    x0, y0 = int(cx - 52), int(cy - 104)
    p = a[y0:y0 + 44, x0:x0 + 98].astype(np.float64)
    return best_ncc(p[..., 1] - p[..., 0], template('owned_stamp_g_minus_r.png'))


def tint(a, cx, cy):
    """Mean colour of the name strip background (red tint = cannot buy now; grey = owned; light = can buy)."""
    p = a[int(cy - 22):int(cy + 22), int(cx - 40):int(cx + 40)].reshape(-1, 3).astype(float)
    return [round(float(v)) for v in np.median(p, 0)]


# ---------------------------------------------------------------- the read
def ocr_lines(img):
    import ocr_win as OCR
    lines = OCR.ocr(img.crop(PANEL), scale=1.5, words=True)
    L = []
    for ln in lines:
        ws = [dict(w, x=w['x'] + PANEL[0], y=w['y'] + PANEL[1]) for w in ln['words']]
        if not ws:
            continue
        x0 = min(w['x'] for w in ws); x1 = max(w['x'] + w['w'] for w in ws)
        y0 = min(w['y'] for w in ws); y1 = max(w['y'] + w['h'] for w in ws)
        L.append({'text': ln['text'], 'words': ws, 'x0': x0, 'x1': x1, 'y0': y0, 'y1': y1,
                  'cx': (x0 + x1) / 2, 'cy': (y0 + y1) / 2, 'h': max(w['h'] for w in ws)})
    return L


def find_tiles(a, L, item_names, item_slot):
    used, tiles, rejected = set(), [], []
    order = sorted(range(len(L)), key=lambda i: (L[i]['y0'], L[i]['x0']))
    for i in order:
        if i in used:
            continue
        li = L[i]
        if len(li['text']) > 28 or li['h'] > 24 or 'OWNED' in li['text'].upper():
            continue
        cands = [(li['text'], [i])]
        for j in order:
            lj = L[j]
            if j != i and j not in used and 0 < lj['y0'] - li['y0'] < 30 and abs(lj['cx'] - li['cx']) < 40 \
                    and lj['h'] <= 24:
                cands.append((li['text'] + ' ' + lj['text'], [i, j]))
        best = None
        for txt, ids in cands:
            name, r = fuzzy(txt, item_names, 0.8)
            if name and (best is None or r > best[1] or (r == best[1] and len(ids) > len(best[2]))):
                best = (name, r, ids, txt)
        if not best:
            continue
        ids = best[2]
        cx = float(np.mean([L[k]['cx'] for k in ids]))
        cy = (min(L[k]['y0'] for k in ids) + max(L[k]['y1'] for k in ids)) / 2
        used.update(ids)
        tiles.append({'item': best[0], 'ocr': best[3], 'ratio': best[1], 'cx': round(cx), 'cy': round(cy)})
    # Lattice check: a tile name sits on a row with another tile name (same centre height within ROW_TOL, a gap of
    # whole tile pitches) or one row pitch above/below another, column-aligned. Tooltip titles, "builds into"
    # lines, the Sell bubble and a hovered (enlarged) tile land off the lattice. A box with a single tile (the
    # loaded build's 1-tile category) has no mate in one frame: it is kept as 'unconfirmed' and settled by the
    # match memory when two frames show it at the same place.
    def mates(t, u):
        dx, dy = abs(t['cx'] - u['cx']), u['cy'] - t['cy']
        res = dx % PITCH_X
        on_pitch = min(res, PITCH_X - res) <= 10
        if abs(dy) <= ROW_TOL and dx > 60 and on_pitch:
            return True
        return abs(abs(dy) - PITCH_Y) <= 8 and on_pitch
    ok, single = [], []
    for t in tiles:
        if any(mates(t, u) for u in tiles if u is not t):
            ok.append(t)
        else:
            single.append(t)
    for t in single:
        rejected.append({'item': t['item'], 'ocr': t['ocr'], 'x': t['cx'], 'y': t['cy'],
                         'why': 'off the tile lattice in this frame (tooltip text, hovered tile, or a 1-tile box)'})
    return ok, single, rejected


def group_boxes(tiles):
    """Tiles -> category boxes in screen (= build) order. Returns boxes [{x0c, top_cy, rows, tiles}] with each tile
    given (box, row, col)."""
    rows = []
    for t in sorted(tiles, key=lambda t: t['cy']):
        if rows and abs(t['cy'] - rows[-1][0]['cy']) <= 20:   # rows are 160 px apart; one- and two-line names differ by up to ~13
            rows[-1].append(t)
        else:
            rows.append([t])
    segs = []
    for r in rows:
        r.sort(key=lambda t: t['cx'])
        cur = [r[0]]
        for t in r[1:]:
            gap = t['cx'] - cur[-1]['cx']
            res = gap % PITCH_X
            if min(res, PITCH_X - res) <= 14 and gap > 60:
                cur.append(t)
            else:
                segs.append(cur)
                cur = [t]
        segs.append(cur)
    boxes = []
    for s in sorted(segs, key=lambda s: (s[0]['cy'], s[0]['cx'])):
        x0, cy = s[0]['cx'], s[0]['cy']
        home = None
        for b in boxes:
            dy = cy - b['last_cy']
            dx = x0 - b['x0c']
            res = dx % PITCH_X
            if 130 <= dy <= 190 and dx > -12 and min(res, PITCH_X - res) <= 14 \
                    and x0 <= b['x1c'] + 12 and s[-1]['cx'] <= b['x1c'] + 12:
                home = b
                break
        if home is None:
            boxes.append({'x0c': x0, 'x1c': s[-1]['cx'], 'top_cy': cy, 'last_cy': cy, 'tiles': list(s)})
        else:
            home['tiles'] += s
            home['last_cy'] = cy
    # band order: boxes whose first row is within 60 px of a band's first box share the band
    boxes.sort(key=lambda b: b['top_cy'])
    bands = []
    for b in boxes:
        if bands and b['top_cy'] - bands[-1][0]['top_cy'] <= 60:
            bands[-1].append(b)
        else:
            bands.append([b])
    out = []
    for band in bands:
        for b in sorted(band, key=lambda b: b['x0c']):
            out.append(b)
    for bi, b in enumerate(out):
        for t in b['tiles']:
            t['row'] = int(round((t['cy'] - b['top_cy']) / PITCH_Y))
            t['col'] = int(round((t['cx'] - b['x0c']) / PITCH_X))
        b['tiles'].sort(key=lambda t: (t['row'], t['col']))
        b['index'] = bi
        b['band'] = next(i for i, band in enumerate(bands) if b in band)
    return out


HEADER_LUM = 235      # category names are bright cream (255,239,215); the author's descriptions grey-beige
                      # (210-214,197-200,177-180) on both matches; measured on the brightest 15% of each word's pixels


def word_lum(a, w):
    p = a[int(w['y']):int(w['y'] + w['h']), int(w['x']):int(w['x'] + w['w'])].astype(np.float64)
    if p.size == 0:
        return 0.0
    lum = p.mean(-1)
    return float(lum[lum >= np.percentile(lum, 85)].mean())


OPTIONAL_BR = -20     # box padding colour, blue minus red: optional boxes are blue-grey (median -13..24 over
                      # both matches), the others beige or brown (-29..-44); narrow boxes show no OPTIONAL tag


def box_tone(a, x0c, top_cy):
    """Blue minus red of the box padding left of its first tile (median)."""
    p = a[int(top_cy) - 100:int(top_cy) + 20, int(x0c) - 60:int(x0c) - 54].reshape(-1, 3).astype(np.float64)
    m = np.median(p, 0) if p.size else (0, 0, 0)
    return int(m[2] - m[0])


def header_for(a, box, L, tile_line_ids, nxt_x0c=None):
    """OCR text of the strip above the box's first row: (name, description, optional_tag, raw). Name and
    description are told apart by text colour, word by word (they share lines when a long name wraps)."""
    x0 = box['x0c'] - 62
    x1 = (nxt_x0c - 62) if nxt_x0c else box['x1c'] + 60
    lo, hi = box['top_cy'] - 245, box['top_cy'] - 128
    cand = [ln for i, ln in enumerate(L) if i not in tile_line_ids and lo <= ln['cy'] <= hi and x0 - 10 <= ln['x0'] < x1
            and len(re.findall(r'[A-Za-z]', ln['text'])) >= 3]
    if not cand:
        return None, None, False, ''
    optional = any('OPTIONAL' in ln['text'].upper() for ln in cand)
    name, desc = [], []
    words = [w for ln in cand for w in ln['words'] if w['text'].upper() != 'OPTIONAL']
    # text lines by word centre height (a short word like 'so' sits lower than 'It's'), then left to right
    rows = []
    for w in sorted(words, key=lambda w: w['y'] + w['h'] / 2):
        c = w['y'] + w['h'] / 2
        if rows and c - rows[-1][0] <= 12:
            rows[-1][1].append(w)
        else:
            rows.append([c, [w]])
    for _, ws in rows:
        for w in sorted(ws, key=lambda w: w['x']):
            (name if word_lum(a, w) >= HEADER_LUM else desc).append(w['text'])
    raw = ' / '.join(ln['text'] for ln in cand)
    return (' '.join(name) or None), (' '.join(desc) or None), optional, raw


def marks(a, t, owned_words, state):
    """Owned evidence for one tile (in place). Owned = the tick (NCC >= TICK_MIN) or the OWNED stamp
    (NCC >= STAMP_MIN). Active items show no tick, only the stamp. No mark = not owned, unless the tile's top is
    covered (a banner or a Sell bubble over the art hides both; this is not detected, see the log)."""
    cx, cy = t['cx'], t['cy']
    t['tick'] = tick(a, cx, cy)
    t['stamp'] = stamp(a, cx, cy)
    t['owned_ocr'] = any(abs(o['cx'] - cx) < 55 and 40 < cy - o['cy'] < 110 for o in owned_words)
    t['tint'] = tint(a, cx, cy)
    by = []
    if t['tick'] >= TICK_MIN:
        by.append('tick')
    if t['stamp'] >= STAMP_MIN:
        by.append('stamp')
    t['owned_by'] = by
    t['owned_mark'] = bool(by) if state == 'open' else (True if by else None)


def read(img, item_names, item_slot, a=None):
    """One shop frame -> dict (see the module docstring). item_slot: {item name: 'weapon'|'vitality'|'spirit'}."""
    a = np.asarray(img) if a is None else a
    state = shop_state(a)
    out = {'state': state, 'method': 'program:ocr (names, headers, title) + lattice + template NCC (tick, OWNED stamp)'}
    if not state:
        return out
    L = ocr_lines(img)
    # title: the text in the teal bar left of the buttons
    tl = [ln for ln in L if ln['y1'] < 110 and ln['x1'] < 2330 and not re.search(r'Quick Buy|Build Browser', ln['text'])]
    out['build_title'] = ' '.join(ln['text'] for ln in sorted(tl, key=lambda l: l['x0'])) or None
    tiles, single, rejected = find_tiles(a, L, item_names, item_slot)
    tile_ids = set()
    for t in tiles + single:
        for i, ln in enumerate(L):
            if abs(ln['cx'] - t['cx']) < 45 and abs(ln['cy'] - t['cy']) < 22:
                tile_ids.add(i)
    owned_words = [ln for ln in L if re.fullmatch(r'[^A-Za-z]*[A-Za-z]{0,2}OW?N?N?E[DP][A-Za-z]{0,2}[^A-Za-z]*',
                                                    ln['text'].strip().upper().replace(' ', '')) or 'OWNED' in ln['text'].upper()]
    for t in tiles + single:
        marks(a, t, owned_words, state)
    boxes = group_boxes(tiles)
    cats = []
    for i, b in enumerate(boxes):
        nxt = next((o['x0c'] for o in boxes[i + 1:] if o['band'] == b['band']), None)
        name, desc, opt, raw = header_for(a, b, L, tile_ids, nxt)
        tone = box_tone(a, b['x0c'], b['top_cy'])
        cats.append({'index': b['index'], 'band': b['band'], 'header': name, 'description': desc, 'optional_tag': opt,
                     'box_tone': tone, 'optional_colour': tone > OPTIONAL_BR,
                     'header_raw': raw, 'x0c': round(b['x0c']), 'x1c': round(b['x1c']), 'top_cy': round(b['top_cy']),
                     'tiles': [{'item': t['item'], 'row': t['row'], 'col': t['col'], 'cx': t['cx'], 'cy': t['cy'],
                                'owned_mark': t['owned_mark'], 'owned_by': t['owned_by'], 'tick': t['tick'],
                                'stamp': t['stamp'], 'owned_ocr': t['owned_ocr'], 'tint': t['tint'], 'ocr': t['ocr'], 'ratio': t['ratio']}
                               for t in b['tiles']]})
    out['categories'] = cats
    out['unconfirmed'] = []
    for t in single:
        u = {k: t[k] for k in ('item', 'cx', 'cy', 'owned_mark', 'owned_by', 'tick', 'stamp', 'owned_ocr', 'tint', 'ocr', 'ratio')}
        # the header above it, as if it were a 1-tile box (the memory decides whether it is one)
        u['header'], u['description'], u['optional_tag'], u['header_raw'] = header_for(
            a, {'x0c': t['cx'], 'x1c': t['cx'], 'top_cy': t['cy']}, L, tile_ids, None)
        u['box_tone'] = box_tone(a, t['cx'], t['cy'])
        u['optional_colour'] = u['box_tone'] > OPTIONAL_BR
        out['unconfirmed'].append(u)
    out['rejected_names'] = rejected
    popups = []
    for ln in L:
        u = ln['text'].upper()
        if 'NEARBY' in u and 'SHOP' in u or u.startswith('NO NEARBY'):
            popups.append('No Nearby Shop')
        if 'CHOOSE AN ABILITY' in u:
            popups.append('imbue dialog (choose an ability)')
        if 'SEE DETAILS' in u:
            popups.append('item tooltip')
    if state == 'dimmed':
        popups.append('shop dimmed by a dialog')
    out['popups'] = sorted(set(popups))
    # backwards-compatible flat list (build_timeline.py)
    out['items'] = [{'item': t['item'], 'x': t['cx'], 'y': t['cy'], 'owned_mark': t['owned_mark'],
                     'owned_by': ' '.join(t['owned_by'])} for c in cats for t in c['tiles']]
    return out


def item_slots(icons_or_assets=None):
    """{item name: slot} from data/api_assets/items.json (the shop data dump from deadlock-api)."""
    import json
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(root, 'data', 'api_assets', 'items.json')
    items = json.load(open(p, encoding='utf-8'))
    return {i['name']: i.get('item_slot_type') for i in items if i.get('type') == 'upgrade' and i.get('shopable')}


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass
    slots = item_slots()
    names = sorted(slots)
    for p in sys.argv[1:]:
        img = Image.open(p).convert('RGB')
        r = read(img, names, slots)
        print(f"{os.path.basename(p)}: {r['state']}; title {r.get('build_title')!r}; popups {r.get('popups')}")
        for c in r.get('categories') or []:
            print(f"  [{c['index']}] {c['header']!r}{' (OPTIONAL)' if c['optional_tag'] else ''}: "
                  + ', '.join(f"{t['item']}{'*' if t['owned_mark'] else ''}@{t['row']},{t['col']}" for t in c['tiles']))
        for x in r.get('rejected_names') or []:
            print(f"  rejected {x}")


if __name__ == '__main__':
    main()
