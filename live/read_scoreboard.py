"""Read the Deadlock Tab scoreboard from a screenshot, deterministically (no OCR, no ML).

Usage:
    python live/read_scoreboard.py ICONS_DIR SCREENSHOT [SCREENSHOT ...] [--out OUT.json] [--debug DIR]

ICONS_DIR is data/icons (needs index.tsv, items/*__shop.png, heroes/*__card.png).
Prints / writes one JSON object per screenshot: for each player column the team, the hero, and the item
grid (cell state, best match, score, runner-up, slot read from the badge colour, enhanced flag).

Geometry was measured on 3440x1440 captures of a Street Brawl (4v4) match, see live/NOTES.md.
The UI is assumed to scale with screen height and stay centred horizontally (unverified at other sizes).
Needs pillow + numpy.
"""
import argparse
import csv
import json
import os
import sys
import time

import numpy as np
from PIL import Image

if __name__ == '__main__' and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from game import catalog  # noqa: E402

# ---- geometry, in 3440x1440 pixels, x measured from the screen centre (1720) ----
REF_H = 1440.0
REF_CX = 1720.0
CELL = 36                     # item icon size
CELL_DX = 46                  # second column of the item grid
CELL_DY = 46                  # row pitch of the item grid
ROW0_Y = 445                  # top of the first item row (the whole board can shift down ~11 px, searched)
PLAYER_DX = 117               # pitch between player columns
# Two layouts. Street Brawl (4v4) measured on data/screens/streetbrawl_1215; normal (6v6) on the 2026-12-12
# 12:27-13:00 match. Same cell size, row pitch and player pitch; normal mode just has two more columns per
# team (the left team starts two pitches further left, the right team grows rightwards) and sits at dy ~ +11.
LAYOUTS = {
    'streetbrawl': {'players': 4, 'x0': {'left': 1135 - REF_CX, 'right': 1875 - REF_CX}, 'rows': 5},
    # normal: 12 item slots max seen as 6 rows of 2 (flex slots included); 8 rows allowed for safety
    'normal': {'players': 6, 'x0': {'left': 899 - REF_CX, 'right': 1875 - REF_CX}, 'rows': 8},
}
GRID_ROWS = 5                 # overwritten per frame from the layout
TEAM_X0 = dict(LAYOUTS['streetbrawl']['x0'])
PLAYERS_PER_TEAM = 4


def detect_layout(img, s, ox):
    """Normal mode has solid team-souls boxes in the header: blue left of centre, orange right of centre
    (x 1600-1640 / 1800-1840, y 85-105 at 3440x1440). Street Brawl has a brown round header there."""
    def med(x0, x1):
        a = img[int(85 * s):int(105 * s), int(ox + (x0 - REF_CX) * s):int(ox + (x1 - REF_CX) * s)]
        return np.median(a.reshape(-1, 3), axis=0)
    b, o = med(1600, 1640), med(1800, 1840)
    blue = b[2] > 170 and b[0] < 150
    orange = o[0] > 150 and o[2] < 60
    return 'normal' if (blue and orange) else 'streetbrawl'


def set_layout(name):
    global GRID_ROWS, PLAYERS_PER_TEAM
    L = LAYOUTS[name]
    GRID_ROWS, PLAYERS_PER_TEAM = L['rows'], L['players']
    TEAM_X0.clear(); TEAM_X0.update(L['x0'])
# hero portrait: card art scaled to ~95 px wide, top-left near (cell_x - 8, 0)
CARD_W = 95
CARD_OX, CARD_OY = -8, 0
PORTRAIT_PATCH = (-5, 40, 85, 120)  # region compared, relative to (cell_x, 0); avoids name text and frame

SLOT_HUE = {'Weapon': 30, 'Vitality': 85, 'Spirit': 285}   # badge colours (degrees)


def load_refs(icons_dir):
    rows = list(csv.DictReader(open(os.path.join(icons_dir, 'index.tsv'), encoding='utf-8'), delimiter='\t'))
    items, heroes = [], []
    for r in rows:
        if r['kind'] == 'item' and r['variant'] == 'shop':
            im = Image.open(os.path.join(icons_dir, r['file'])).convert('RGB').resize((CELL, CELL), Image.LANCZOS)
            items.append({'name': r['name'], 'id': r['id'], 'slot': r['slot'], 'tier': int(r['tier']),
                          'img': np.asarray(im).astype(np.float32)})
        elif r['kind'] == 'hero' and r['variant'] == 'card':
            heroes.append({'name': r['name'], 'file': os.path.join(icons_dir, r['file'])})
    load_active_flags(icons_dir, items)
    return items, heroes


def cell_mask():
    y, x = np.mgrid[0:CELL, 0:CELL]
    m = np.ones((CELL, CELL), bool)
    m &= ~((x - y) > 0.42 * CELL)                   # tier badge triangle, top right
    m &= ~((x > 0.58 * CELL) & (y > 0.58 * CELL))   # "enhanced" blue arrow, bottom right
    m &= ~(y > 0.78 * CELL)                         # "ACTIVE" pill, bottom band
    m[:2, :] = m[-2:, :] = m[:, :2] = m[:, -2:] = False   # frame
    return m


MASK = cell_mask()


def round_mask(r=16.0):
    """Active items are drawn ROUND on the scoreboard: the art sits in a disc with dark corners, and an
    "ACTIVE" pill covers the bottom from about row 26 of 36 (seen on Guardian Ward, Cold Front, Grit, Healing
    Rite crops of both matches). The square mask cut the pill only from row 28, so two rows of dark pill and the
    dark corners entered the comparison: pale active icons scored 0.54-0.62 against their own reference
    (Guardian Ward 0.55, Cold Front 0.58) and came out low-confidence every frame. Active references are compared
    inside the disc and above the pill; on the same crops the scores become 0.89-0.97 with the same top match."""
    y, x = np.mgrid[0:CELL, 0:CELL]
    c = (CELL - 1) / 2.0
    return MASK & (np.hypot(x - c, y - c) <= r) & (y <= 0.72 * CELL)


MASK_ROUND = round_mask()


def grad(a):
    g = a.mean(axis=-1)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    return np.hypot(gx, gy)


def zn(v):
    v = v - v.mean()
    return v / (np.linalg.norm(v) + 1e-6)


def load_active_flags(icons_dir, items):
    """is_active_item from data/api_assets/items.json (beside data/icons); absent file = all passive."""
    cat = catalog.get(api_dir=os.path.join(os.path.dirname(os.path.abspath(icons_dir)), 'api_assets'))
    if not cat.has_api('items.json'):
        return False
    act = {str(i['id']): bool(i.get('is_active_item')) for i in cat.api_items}
    for it in items:
        it['active'] = act.get(str(it['id']), False)
    return True


def prep_ref_features(items):
    for it in items:
        m = MASK_ROUND if it.get('active') else MASK
        it['f_rgb'] = zn(it['img'][m].ravel())
        it['f_grad'] = zn(grad(it['img'])[m].ravel())


def hue_deg(rgb):
    r, g, b = [c / 255.0 for c in rgb]
    mx, mn = max(r, g, b), min(r, g, b)
    if mx - mn < 1e-6:
        return None, 0.0
    d = mx - mn
    if mx == r:
        h = ((g - b) / d) % 6
    elif mx == g:
        h = (b - r) / d + 2
    else:
        h = (r - g) / d + 4
    return h * 60, d / (mx + 1e-6)


def badge_slot(cell):
    """Slot from the colour of the tier badge (top-right triangle)."""
    y, x = np.mgrid[0:CELL, 0:CELL]
    tri = (x - y) > 0.62 * CELL
    px = cell[tri]
    px = px[(px.max(axis=1) - px.min(axis=1)) > 60]          # saturated pixels only (skip the white numeral)
    if len(px) < 8:
        return None, 0.0
    h, s = hue_deg(np.median(px, axis=0))
    if h is None:
        return None, 0.0
    best = min(SLOT_HUE, key=lambda k: min(abs(h - SLOT_HUE[k]), 360 - abs(h - SLOT_HUE[k])))
    dist = min(abs(h - SLOT_HUE[best]), 360 - abs(h - SLOT_HUE[best]))
    return (best if dist < 35 else None), round(float(h), 1)


# white "?" glyph of an unseen enemy item, cut from a 3440x1440 capture (36x36, rows 9..24)
_Q = ["             ###                    ",
      "            ########                ",
      "              #######               ",
      "                  ###               ",
      "                  ###               ",
      "                  ###               ",
      "                  ###               ",
      "                 ###                ",
      "               ####                 ",
      "               ###                  ",
      "               ##                   ",
      "                                    ",
      "                                    ",
      "                #                   ",
      "               ###                  ",
      "               ###                  "]
Q_MASK = np.zeros((CELL, CELL), bool)
for _i, _row in enumerate(_Q):
    Q_MASK[9 + _i] = [ch == '#' for ch in _row]
Q_RING = np.zeros((CELL, CELL), bool)          # the area around the glyph, which should be dark/flat
Q_RING[6:28, 10:26] = True
Q_RING &= ~Q_MASK
Q_MASK_DIL = Q_MASK.copy()
for _d in (-2, -1, 1, 2):
    Q_MASK_DIL |= np.roll(Q_MASK, _d, 0) | np.roll(Q_MASK, _d, 1)


def is_hidden(cell):
    """'?' tile: the glyph pixels are much brighter than their surroundings."""
    g = cell.mean(axis=-1)
    best = 0.0
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            m = np.roll(np.roll(Q_MASK, dy, 0), dx, 1)
            r = np.roll(np.roll(Q_RING, dy, 0), dx, 1)
            best = max(best, g[m].mean() - g[r].mean())
    return best


def classify_cell(cell):
    """empty / hidden ('?') / item, plus enhanced flag."""
    v = cell.mean(axis=-1)
    inner = v[4:-4, 4:-4]
    std = inner.std()
    dark = (cell[4:-4, 4:-4].max(axis=-1) < 50).mean()
    white = (cell[4:-4, 4:-4].min(axis=-1) > 200).mean()
    br = cell[int(0.6 * CELL):, int(0.6 * CELL):]
    # the "enhanced" arrow is cyan (~50,160,170) outlined in dark blue (~12,21,78)
    blue = ((br[..., 2] > 140) & (br[..., 0] < 90) & (br[..., 2] - br[..., 0] > 80)).mean()
    enhanced = bool(blue > 0.04)
    if std < 6 and inner.mean() < 60:
        return 'empty', enhanced
    # '?' tiles: dark (black, or blue when enhanced) with a white glyph
    if is_hidden(cell) > 70 and inner.mean() < 110:
        # a real '?' has its bright pixels on the glyph only. In tab_204701_060 a white HUD bar across the bottom of a
        # cell passed the glyph test (the only '?' in both normal matches, and it was wrong).
        wm = cell.min(axis=-1) > 200
        outside = wm[~Q_MASK_DIL].mean()
        if outside < 0.04:
            return 'hidden', enhanced
        return 'item', enhanced
    return 'item', enhanced


REF_MATS = {}
FORCE_LAYOUT = None


def match_item(big, items, slot):
    """big: (CELL+2)x(CELL+2) crop; try the 9 one-pixel shifts (a 1 px misalignment costs ~0.25 score)."""
    key = id(items)
    if REF_MATS.get('key') != key:
        REF_MATS.clear(); REF_MATS['key'] = key
        for kind, m in (('sq', MASK), ('round', MASK_ROUND)):
            idx = [i for i, it in enumerate(items) if bool(it.get('active')) == (kind == 'round')]
            REF_MATS[kind] = (np.array(idx, int), m,
                              np.stack([items[i]['f_rgb'] for i in idx]) if idx else None,
                              np.stack([items[i]['f_grad'] for i in idx]) if idx else None)
    best = np.full(len(items), -9.0)
    for oy in range(3):
        for ox in range(3):
            c = big[oy:oy + CELL, ox:ox + CELL]
            gc = grad(c)
            for kind in ('sq', 'round'):
                idx, m, R_rgb, R_grad = REF_MATS[kind]
                if R_rgb is None:
                    continue
                sc = 0.5 * (R_rgb @ zn(c[m].ravel())) + 0.5 * (R_grad @ zn(gc[m].ravel()))
                best[idx] = np.maximum(best[idx], sc)
    scores = [(float(best[i]), it) for i, it in enumerate(items)]
    scores.sort(key=lambda t: -t[0])
    if slot:
        same = [t for t in scores if t[1]['slot'] == slot]
        if same:
            scores = same + [t for t in scores if t[1]['slot'] != slot]
    return scores


def header_shift(img, s=1.0, ox=REF_CX):
    """The 6v6 header's solid blue team-souls box (x 1605-1635) has its top edge at y 60 or y 71 on every
    in-game frame of both test matches (76 frames): the whole board sits either at its base position or 11 px
    lower (dead / spectating). Returns 0, 11 or None (no box: Street Brawl, covered header)."""
    if s != 1.0:
        return None
    x0, x1 = int(ox + (1605 - REF_CX)), int(ox + (1635 - REF_CX))
    col = img[30:140, x0:x1]
    blue = ((col[..., 2] > 170) & (col[..., 0] < 150)).mean(1)
    ys = np.where(blue > 0.8)[0]
    if not len(ys):
        return None
    top = int(ys.min()) + 30
    for base in (0, 11):
        if top == 60 + base:
            return base
    return None


def find_dy(img, s, ox):
    """Vertical offset of the board (it shifts ~11 px in some states). Pick dy that maximises edge strength
    along the top edges of all item cells. When the header box gives the board state (0 or 11), the search is
    limited to that state -1..+2: with few items on the board (first minutes) the free search picked dy 5 or 7,
    between the two states, which shifted every text crop and item cell (match 154070738, 0:18 and 0:22)."""
    g = img.mean(axis=-1)
    best = (-1, 0)
    hs = header_shift(img, s, ox)
    for dy in (range(hs - 1, hs + 3) if hs is not None else range(-6, 21)):
        tot = 0.0
        for team in TEAM_X0:
            for p in range(PLAYERS_PER_TEAM):
                x = int(round(ox + (TEAM_X0[team] + p * PLAYER_DX) * s))
                for r in range(2):
                    y = int(round((ROW0_Y + dy + r * CELL_DY) * s))
                    for c in range(2):
                        xx = x + int(round(c * CELL_DX * s))
                        w = int(round(CELL * s))
                        top = np.abs(g[y + 1, xx + 3:xx + w - 3] - g[y - 2, xx + 3:xx + w - 3]).mean()
                        bot = np.abs(g[y + w - 2, xx + 3:xx + w - 3] - g[y + w + 1, xx + 3:xx + w - 3]).mean()
                        left = np.abs(g[y + 3:y + w - 3, xx + 1] - g[y + 3:y + w - 3, xx - 2]).mean()
                        tot += min(top, bot) + left   # a real cell has both a top and a bottom edge
        if tot > best[0]:
            best = (tot, dy)
    return best[1]


def match_hero(img, s, ox, x_cell, heroes, cache, dy=0):
    x0 = int(round(x_cell))
    px0, py0, px1, py1 = PORTRAIT_PATCH
    patch = img[int(py0 * s):int(py1 * s), x0 + int(px0 * s):x0 + int(px1 * s)]
    if s != 1.0:
        patch = np.asarray(Image.fromarray(patch.astype(np.uint8)).resize((px1 - px0, py1 - py0))).astype(np.float32)
    p = zn(patch.ravel())
    out = []
    for h in heroes:
        best = -9
        for w in (90, 95, 100):
            key = (h['name'], w)
            if key not in cache:
                card = Image.open(h['file']).convert('RGBA')
                bg = Image.new('RGBA', card.size, (0, 0, 0, 255)); bg.alpha_composite(card)
                hh = round(card.size[1] * w / card.size[0])
                cache[key] = np.asarray(bg.convert('RGB').resize((w, hh), Image.BILINEAR)).astype(np.float32)
            c = cache[key]
            for ox_ in range(CARD_OX - 6, CARD_OX + 7, 2):
                for oy_ in range(CARD_OY + dy - 6, CARD_OY + dy + 7, 2):
                    sx, sy = px0 - ox_, py0 - oy_
                    if sx < 0 or sy < 0 or sx + (px1 - px0) > c.shape[1] or sy + (py1 - py0) > c.shape[0]:
                        continue
                    q = c[sy:sy + (py1 - py0), sx:sx + (px1 - px0)]
                    v = float(p @ zn(q.ravel()))
                    if v > best:
                        best = v
        out.append((best, h['name']))
    out.sort(reverse=True)
    return out


PANEL_PHASE = 4        # panel bottom = ROW0_Y + dy + 46 * rows + 4 (measured on both test matches, +-2 px)


def panel_end(g, x, dy):
    """Where the column's frosted panel ends, as an offset from the first item row (or None).
    The panel behind a player's items is a blurred copy of the game world: down its margins (left of the first
    icon column, between the two icon columns, right of the second) the brightness changes by a few units per
    row. Where the panel stops, the sharp world (or a tooltip's edge) starts. The first row where two of the
    three margin strips jump by > 8 is the end. When the world below is as smooth as the panel, the end is not
    found at the right place (a later break or none)."""
    x = int(round(x))
    strips = [g[:, x - 12:x - 4].mean(1), g[:, x + 37:x + 45].mean(1), g[:, x + 84:x + 92].mean(1)]
    top = int(ROW0_Y + dy)
    for y in range(top + 20, min(g.shape[0] - 3, top + 46 * 8 + 30)):
        n = sum(1 for st in strips if abs(st[y + 1:y + 3].mean() - st[y - 2:y].mean()) > 8)
        if n >= 2:
            return y - top
    return None


def _runs(row, minlen):
    d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
    st, en = np.where(d == 1)[0], np.where(d == -1)[0]
    return [(a, b) for a, b in zip(st, en) if b - a >= minlen]


def overlay_edges(g, dy, x0=850, x1=3000, y1=1150):
    """Straight horizontal edges at least 280 px long below the first item row: the top, bottom or inner rules of
    a tooltip or the death panel. The board's own panels are 108 px wide with gaps between them and their insides
    are blurred, so no edge of the board itself runs this long; the bottom-centre HUD bar (x 1500-1800) is
    excluded by position. On the two test matches this flagged 26 of the 27 columns that had items hidden, and
    29 of 813 columns that were in fact complete."""
    y0 = int(ROW0_Y + dy)
    r = g[y0:y1, x0:x1]
    dv = r[3:] - r[:-3]
    out = []
    for sign in (1, -1):
        m = sign * dv > 10
        for y in range(m.shape[0]):
            for a, b in _runs(m[y], 280):
                if not (1500 <= a + x0 <= 1530 and 1780 <= b + x0 <= 1800):
                    out.append((y + y0 + 1, int(a + x0), int(b + x0)))
    return out


def column_status(cells, e):
    """List end for one column: 'seen' (the panel ends right after the last read row), 'covered' (the panel
    goes on for more rows than were read: the cells in between are covered), or 'not_seen' (no panel end at a
    row boundary: a tooltip edge, or a smooth world below the panel). Changes the state of covered cells."""
    n = sum(1 for c in cells if c['state'] in ('item', 'hidden'))
    rows_read = (n + 1) // 2
    k = None
    if e is not None:
        kk = int(round((e - PANEL_PHASE) / CELL_DY))
        if abs(e - (PANEL_PHASE + CELL_DY * kk)) <= 3 and 0 <= kk <= GRID_ROWS:
            k = kk
    st = {'panel_end_offset': e, 'panel_rows': k, 'items_read': n, 'covered_cells': 0}
    if k is not None and k == rows_read:
        st['list_end'] = 'seen'
    elif k is not None and k > rows_read:
        st['list_end'] = 'covered'
        for i, c in enumerate(cells):
            if i >= n and i < 2 * k:
                c['state'] = 'covered' if i < 2 * k - 1 else 'covered_or_empty'
                st['covered_cells'] += 1 if i < 2 * k - 1 else 0
    else:
        st['list_end'] = 'not_seen'
    return st


def dimmed(img, x, dy):
    """A dead player's column: the portrait is drawn grey with a red respawn number over it. Median saturation
    of the portrait's non-red pixels <= 0.08 and >= 80 strongly red pixels. (Grey heroes such as Victor and
    Graves read 0.13-0.16 alive.)"""
    reg = img[int(25 + dy):int(95 + dy), int(x + 5):int(x + 75)]
    mx, mn = reg.max(-1), reg.min(-1)
    red = (reg[..., 0] > 170) & (reg[..., 1] < 90) & (reg[..., 2] < 90)
    sat = ((mx - mn) / (mx + 1))[~red & (mx > 40)]
    s = float(np.median(sat)) if len(sat) else 1.0
    return bool(s <= 0.08 and red.sum() >= 80), round(s, 3), int(red.sum())


def read(path, items, heroes, hero_cache, debug=None):
    t0 = time.perf_counter()
    im = Image.open(path).convert('RGB')
    W, H = im.size
    s = H / REF_H
    ox = W / 2.0
    img = np.asarray(im).astype(np.float32)
    layout = FORCE_LAYOUT or detect_layout(img, s, ox)
    set_layout(layout)
    dy = find_dy(img, s, ox)
    players = []
    for team in ('left', 'right'):
        for p in range(PLAYERS_PER_TEAM):
            xc = ox + (TEAM_X0[team] + p * PLAYER_DX) * s
            hero_scores = match_hero(img, s, ox, xc, heroes, hero_cache, dy) if heroes else []
            cells = []
            ended = False
            for r in range(GRID_ROWS):
                # The grid is filled contiguously (row-major, sorted by tier), so once a row is not all
                # recognised items, every later row is outside the list. (The panel is translucent, so
                # "is the panel there" cannot be read from its background.)
                if r >= 1 and any(cc['state'] not in ('item', 'hidden') for cc in cells[-2:]):
                    ended = True
                for c in range(2):
                    x = int(round(xc + c * CELL_DX * s))
                    y = int(round((ROW0_Y + dy + r * CELL_DY) * s))
                    w = int(round(CELL * s))
                    if ended:
                        cells.append({'row': r, 'col': c, 'box': [x, y, x + w, y + w], 'state': 'after_end'})
                        continue
                    crop = im.crop((x, y, x + w, y + w))
                    if w != CELL:
                        crop = crop.resize((CELL, CELL), Image.LANCZOS)
                    a = np.asarray(crop).astype(np.float32)
                    state, enh = classify_cell(a)
                    rec = {'row': r, 'col': c, 'box': [x, y, x + w, y + w], 'state': state, 'enhanced': enh}
                    if state == 'item':
                        slot, hue = badge_slot(a)
                        bigc = im.crop((x - 1, y - 1, x + w + 1, y + w + 1))
                        if w != CELL:
                            bigc = bigc.resize((CELL + 2, CELL + 2), Image.LANCZOS)
                        sc = match_item(np.asarray(bigc).astype(np.float32), items, slot)
                        top, second = sc[0], sc[1]
                        rec.update({'slot_from_badge': slot, 'badge_hue': hue,
                                    'item': top[1]['name'], 'score': round(top[0], 3),
                                    'runner_up': second[1]['name'], 'runner_up_score': round(second[0], 3),
                                    'margin': round(top[0] - second[0], 3)})
                        rec['low_confidence'] = bool(top[0] < 0.6 or top[0] - second[0] < 0.05 or slot is None)
                        # real items scored >= 0.62 on the Street Brawl frames, background <= 0.45; in normal mode
                        # Guardian Ward (ACTIVE pill, pale art) scored 0.54-0.56, so the cut is 0.50
                        if top[0] < 0.50:
                            # nothing in the 156 normal-mode refs fits: a Street Brawl-only item, or the cell is
                            # covered (tooltip, animation). The guess is kept but should not be used.
                            rec['state'] = 'no_reference_or_occluded'
                    if debug:
                        crop.resize((144, 144), Image.NEAREST).save(
                            os.path.join(debug, f"{os.path.basename(path)[:-4]}_{team}{p}_{r}{c}.png"))
                    cells.append(rec)
            pl = {'team': team, 'index': p,
                  'hero': hero_scores[0][1] if hero_scores else None,
                  'hero_score': round(hero_scores[0][0], 3) if hero_scores else None,
                  'hero_runner_up': hero_scores[1][1] if len(hero_scores) > 1 else None,
                  'hero_margin': round(hero_scores[0][0] - hero_scores[1][0], 3) if len(hero_scores) > 1 else None,
                  'items': cells}
            pl['hero_low_confidence'] = bool(pl['hero_margin'] is not None and pl['hero_margin'] < 0.1)
            if layout == 'normal' and s == 1.0:
                if 'g' not in locals():
                    g = img.mean(axis=-1)
                    edges = overlay_edges(g, dy)
                pl['column'] = column_status(cells, panel_end(g, xc, dy))
                ys = [y for y, a, b in edges if a < xc + 82 and b > xc]
                if ys:
                    pl['column']['overlay_y'] = min(ys)
                    if pl['column']['list_end'] == 'seen':
                        pl['column']['list_end'] = 'not_seen'      # a panel end next to an overlay proves nothing
                pl['column']['incomplete'] = bool(ys) or pl['column']['list_end'] == 'covered'
                dm, sat, red = dimmed(img, xc, dy)
                pl['column'].update({'dimmed': dm, 'portrait_saturation': sat, 'portrait_red_px': red})
            players.append(pl)
    return {'file': os.path.basename(path), 'size': [W, H], 'layout': layout, 'board_dy': dy,
            'seconds': round(time.perf_counter() - t0, 2), 'players': players}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('icons_dir')
    ap.add_argument('screens', nargs='+')
    ap.add_argument('--out')
    ap.add_argument('--debug')
    ap.add_argument('--no-heroes', action='store_true')
    ap.add_argument('--layout', choices=sorted(LAYOUTS), help='skip layout detection')
    a = ap.parse_args()
    global FORCE_LAYOUT
    FORCE_LAYOUT = a.layout
    t0 = time.perf_counter()
    items, heroes = load_refs(a.icons_dir)
    prep_ref_features(items)
    if a.no_heroes:
        heroes = []
    print(f'loaded {len(items)} item refs, {len(heroes)} hero refs in {time.perf_counter() - t0:.2f}s', file=sys.stderr)
    if a.debug:
        os.makedirs(a.debug, exist_ok=True)
    cache = {}
    res = [read(p, items, heroes, cache, a.debug) for p in a.screens]
    txt = json.dumps(res, indent=1)
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(txt)
    else:
        print(txt)
    for r in res:
        print(f"{r['file']}: dy={r['board_dy']} {r['seconds']}s", file=sys.stderr)
        for p in r['players']:
            cells = ' | '.join(
                (c['item'] + ('*' if c['enhanced'] else '') + ('?' if c.get('low_confidence') else '') + f" {c['score']:.2f}")
                if c['state'] == 'item' else ('NOREF(' + c['item'] + ')' if 'item' in c else c['state'])
                for c in p['items'])
            print(f"  {p['team']}{p['index']} {p['hero']} ({p['hero_score']}, m={p['hero_margin']}): {cells}", file=sys.stderr)


if __name__ == '__main__':
    main()
