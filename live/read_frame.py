"""Read everything we can from one Deadlock screenshot (3440x1440 normal-mode match), naive version.

Usage:
    python live/read_frame.py ICONS_DIR OUT_DIR SCREEN [SCREEN ...]

Writes OUT_DIR/<frame>.json per frame. Methods used (each field in the JSON says which):
  - items on the Tab scoreboard: live/read_scoreboard.py (icon matching)              -> "program:icon"
  - souls / K/D/A / max health per player: live/read_digits.py (glyph templates)     -> "program:glyphs"
  - hero names, player names, clock, team souls, kills, HUD souls, damage panel text,
    shop build item names: Windows built-in OCR via live/ocr_win.py                  -> "program:ocr"
  - attacker portraits in the damage panel, HUD items: icon matching                  -> "program:icon"
Frame kinds: tab (scoreboard up), pregame (lobby scoreboard, "GAME STARTING"), shop (shop panel open),
play (a shop_ capture where B closed the shop: ordinary HUD only).
Needs pillow, numpy and the winrt-* OCR packages (see live/ocr_win.py).
"""
import csv
import difflib
import json
import os
import re
import sys
import time

import numpy as np
from PIL import Image

if __name__ == '__main__' and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from live import read_scoreboard as SB     # noqa: E402
from live import read_digits as DG        # noqa: E402
from live import read_kda as KDA          # noqa: E402
from live import read_names as NM         # noqa: E402
from live import ocr_win as OCR           # noqa: E402
from live import read_shop as RS          # noqa: E402
from live import read_abilities as RA     # noqa: E402

REF_CX = 1720.0


# ---------------------------------------------------------------- helpers
def fuzzy(word, vocab, cutoff=0.72):
    if not word:
        return None, 0.0
    w = word.strip().lower()
    best, bs = None, 0.0
    for v in vocab:
        r = difflib.SequenceMatcher(None, w, v.lower()).ratio()
        if r > bs:
            best, bs = v, r
    return (best, round(bs, 2)) if bs >= cutoff else (None, round(bs, 2))


def crop(img, box, s=1.0):
    x0, y0, x1, y1 = box
    return img.crop((int(x0 * s), int(y0 * s), int(x1 * s), int(y1 * s)))


def variants(c):
    """Image variants for short-text OCR: Windows OCR often returns nothing for an isolated number, and which
    preprocessing rescues it differs per field, so try a few and keep the first that parses."""
    from PIL import ImageOps
    g = ImageOps.autocontrast(c.convert('L')).convert('RGB')
    a = np.asarray(c.convert('RGB')).astype(int).min(-1)
    bw = Image.fromarray(np.where(a > 150, 0, 255).astype(np.uint8)).convert('RGB')
    return [(c, 3, 12), (g, 3, 12), (ImageOps.invert(g), 3, 12), (bw, 3, 12), (c, 5, 40), (bw, 5, 40)]


def ocr_try(c, parse):
    raws = []
    for im, sc, pad in variants(c):
        t = OCR.ocr(im, scale=sc, pad=pad)
        raws.append(t)
        v = parse(t)
        if v is not None:
            return v, t
    return None, ' | '.join(r for r in raws if r)


def num(txt):
    t = re.sub(r'[^0-9]', '', txt or '')
    return int(t) if t else None


# ---------------------------------------------------------------- match id
def read_match_id(img):
    """'MATCH: 154070738', small light text with a drop shadow over the game world, bottom right. Windows OCR
    misreads it in a stable way on some backgrounds (153174882 -> 133174332 by four preprocessings of the same
    frame), so one frame never settles the id: four preprocessings are read, the value is the string at least
    two of them give (9+ digits), and match_state.py settles the id only when two frames agree."""
    from PIL import ImageOps
    c = crop(img, (3200, 1395, 3440, 1420))
    g = ImageOps.autocontrast(c.convert('L'))
    outs = OCR.ocr_many([c, g, ImageOps.invert(g)], scale=3) + [OCR.ocr(c, scale=4)]
    vals = []
    for t in outs:
        t = t.replace(' ', '')
        m = re.search(r'(\d{6,})', t)
        vals.append(m.group(1) if m else None)
    from collections import Counter
    cnt = Counter(v for v in vals if v and len(v) >= 9)
    top = cnt.most_common(2)
    value = top[0][0] if top and top[0][1] >= 2 and (len(top) == 1 or top[1][1] < top[0][1]) else None
    return {'value': value, 'raw': ' | '.join(o for o in outs if o), 'reads': vals, 'agree': top[0][1] if top else 0,
            'method': 'program:ocr (4 preprocessings, 2 must agree)'}


# ---------------------------------------------------------------- frame kind
def is_shop(a):
    """Shop open (or dimmed by a dialog): the teal title bar, else the flat beige panel; see read_shop.shop_state."""
    return RS.shop_state(a) is not None


# ---------------------------------------------------------------- HUD (bottom left)
GROUPED = r'\d{1,3}(?:[,.;]\d{3})*'      # 875 / 2,317 / 3.466 (OCR reads the comma as . or ;)
HUD_SLOT = 72          # own item slots, 2 rows x 6, top-left (35 + 82c, 1260 + 82r)


def hud_grid_y(img, items):
    """The HUD block moves vertically (a 'N TO NEXT' level line, a 'N HAUNTED SOULS' line or the open shop
    push it). Three grid tops were seen in this match: 1208, 1233, 1261. Pick the one where the first slot
    best matches an item icon (edge-based search locked onto stat text when most slots were empty)."""
    best = (-9, 1261)
    for base in (1208, 1233, 1261):
        for y in range(base - 1, base + 2):
            x = 35
            big = img.crop((x - 2, y - 2, x + HUD_SLOT + 2, y + HUD_SLOT + 2)).resize((SB.CELL + 2, SB.CELL + 2), Image.LANCZOS)
            sc = SB.match_item(np.asarray(big).astype(np.float32), items, None)[0][0]
            if sc > best[0]:
                best = (sc, y)
    return best[1]


# Padlocked flex slot: NCC of the cell's gradient against a padlock template cut from HUD frames of both test
# matches (live/glyphs_shop/padlock_gradient.png). The old test (a bright blob on a flat cell) missed faint
# padlocks on bright map backgrounds (shop frames said 0 locked where the Tab frame and the record said 2).
# Own-HUD frames of both matches: padlocks score 0.41-1.0, empty and item cells <= 0.3.
PADLOCK_MIN = 0.4
_PADLOCK = None


def _zn(x):
    x = x - x.mean()
    n = np.linalg.norm(x)
    return x / n if n else x


def padlock_score(img, x, y):
    global _PADLOCK
    if _PADLOCK is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glyphs_shop', 'padlock_gradient.png')
        _PADLOCK = _zn(np.asarray(Image.open(p).convert('L')).astype(np.float64))
    cl = np.asarray(img.crop((x, y, x + HUD_SLOT, y + HUD_SLOT)).convert('L').resize((36, 36), Image.LANCZOS)).astype(np.float64)
    gy, gx = np.gradient(cl)
    gm = np.hypot(gx, gy)
    h, w = _PADLOCK.shape
    best = -1.0
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            q = gm[6 + dy:6 + dy + h, 6 + dx:6 + dx + w]
            if q.shape == _PADLOCK.shape:
                best = max(best, float(_zn(q).ravel() @ _PADLOCK.ravel()))
    return round(best, 3)


def read_spectating(img):
    """'SPECTATING' at the top right: the player is dead and the HUD (items, souls, stats) is a teammate's.
    Only True is informative: on 3 matches it was never shown while alive (0 of 45 alive frames), and it was
    missing on 13 of 80 frames while dead (death camera, fading in)."""
    t = OCR.ocr(crop(img, (3060, 20, 3440, 60)), scale=2)
    return {'value': bool(re.search(r'SPEC|ECTAT', t.upper())), 'raw': t[:40], 'method': 'program:ocr',
            'note': 'False = not seen (a death can still be missed); True = the HUD is a spectated teammate'}


RESPAWN_BOX = {'shop': (20, 20, 440, 100), 'tab': (1500, 1050, 1940, 1140)}


def read_respawn(img, kind):
    """'Respawn in: N' box (top left on the shop screen, bottom centre otherwise): the player is dead now.
    Scored on 3 matches against the records' death times: shop frames with the shop open 31 of 31 dead found, 0 of
    49 alive frames called dead (frames catching the shop opening or closing can miss it); Tab frames 79 of 80, 0
    false. N, when read, is within -1..+2 s of the record's remaining time (one Tab read off by 7)."""
    t = OCR.ocr(crop(img, RESPAWN_BOX[kind]), scale=2)
    dead = 'RESPAWN' in t.upper().replace(' ', '')
    m = re.search(r'(\d{1,3})\s*$', t.strip()) if dead else None
    return {'dead': dead, 'seconds': int(m.group(1)) if m else None, 'raw': t[:40], 'method': 'program:ocr',
            'note': 'dead False = no respawn timer seen (a death can still be missed)'}


def souls_doubt(c, w, v):
    """Why the souls-in-hand read `v` (OCR word `w` in crop `c`) is not to be trusted, or None.
    1. Ink (bright or the red the figure turns) starts 12+ px left of the OCR word: a leading digit was dropped.
    2. A second OCR pass on the inverted brightest channel gives a different, cleanly grouped figure."""
    a = np.asarray(c.convert('RGB')).astype(np.int16)
    y0, y1 = max(0, int(w['y'])), int(w['y'] + w['h'])
    band = a[y0:y1]
    ink = ((band.max(-1) > 200) | ((band[..., 0] > 190) & (band[..., 1] < 120))).sum(0)
    cols = np.where(ink >= 2)[0]
    cols = cols[cols < w['x'] + w['w']]
    if len(cols) and cols.min() < w['x'] - 12:
        return f"ink starts {w['x'] - cols.min():.0f} px left of the OCR word (a digit lost)"
    inv = Image.fromarray(np.clip(255 - a.max(-1), 0, 255).astype(np.uint8)).convert('RGB')
    for ln in OCR.ocr(inv, scale=2, words=True):
        for u in ln['words']:
            if re.fullmatch(GROUPED, u['text']) and u['h'] > 24 and num(u['text']) != v:
                return f"second OCR pass reads {u['text']}"
    return None


def read_hud(img, items):
    out = {}
    gy = hud_grid_y(img, items)
    out['grid_top_y'] = gy
    # souls in hand: the tallest number left-bottom of the screen right of the "$" sign (excluded: OCR reads it
    # as 4/6/9); the 'HAUNTED SOULS' line and the stat numbers are smaller
    lines = OCR.ocr(crop(img, (148, gy - 105, 420, gy - 25)), scale=2, words=True)
    v, raw = None, ' | '.join(l['text'] for l in lines)
    best_h = 0
    for ln in lines:
        if 'HAUNTED' in ln['text'].upper() or 'NEXT' in ln['text'].upper():
            continue
        for w in ln['words']:
            # a souls figure of 1,000+ is printed with a thousands separator; '25718' (for 2,571) and ',607' (a
            # lost leading digit) were the two wrong reads on 45 shop frames, both without a proper grouping
            m = re.fullmatch(GROUPED, w['text'])
            if m and w['h'] > best_h and w['h'] > 24:
                best_h, v, bw = w['h'], num(w['text']), w
    if v is None:
        # fallback; a 1-2 digit result here was always junk (e.g. '46' for 1,698 on a snowy background)
        def p_fb(t):
            tok = re.split(r'[^0-9,.;]', t.strip())[0] if t.strip() else ''
            n = num(tok) if re.fullmatch(GROUPED, tok) else None
            return n if n is not None and n >= 100 else None
        v, r2 = ocr_try(crop(img, (148, gy - 105, 420, gy - 25)), p_fb)
        raw += ' || ' + r2
    out['souls_in_hand'] = {'value': v, 'raw': raw, 'method': 'program:ocr'}
    if v is not None and best_h:
        why = souls_doubt(crop(img, (148, gy - 105, 420, gy - 25)), bw, v)
        if why:
            # a confident wrong souls figure is worse than none: on 3 matches the two wrong reads that passed the
            # grouping test were a lost leading digit ('991' for 1,991; '24' for 324) and the '$' read as a 1
            out['souls_in_hand'] = {'value': None, 'raw': raw, 'method': 'program:ocr', 'disputed': v, 'why': why}
    lv, raw = ocr_try(crop(img, (35, gy - 85, 105, gy - 10)), lambda t: num(t) if num(t) and num(t) <= 40 else None)
    out['level'] = {'value': lv, 'raw': raw, 'method': 'program:ocr'}
    slots = []
    for r in range(2):
        for c in range(6):
            x, y = 35 + 82 * c, gy + 82 * r
            cell = img.crop((x, y, x + HUD_SLOT, y + HUD_SLOT)).resize((SB.CELL, SB.CELL), Image.LANCZOS)
            a = np.asarray(cell).astype(np.float32)
            g = a.mean(-1)
            lock = padlock_score(img, x, y)
            if lock >= PADLOCK_MIN:
                slots.append({'row': r, 'col': c, 'state': 'locked', 'padlock': lock})
                continue
            if g[4:-4, 4:-4].std() < 9:
                slots.append({'row': r, 'col': c, 'state': 'empty', 'padlock': lock})
                continue
            big = img.crop((x - 2, y - 2, x + HUD_SLOT + 2, y + HUD_SLOT + 2)).resize((SB.CELL + 2, SB.CELL + 2), Image.LANCZOS)
            slot, _ = SB.badge_slot(a)
            sc = SB.match_item(np.asarray(big).astype(np.float32), items, slot)
            st = 'item' if sc[0][0] >= 0.6 else 'unknown'
            slots.append({'row': r, 'col': c, 'state': st, 'item': sc[0][1]['name'], 'score': round(sc[0][0], 3),
                          'padlock': lock})
    out['items'] = {'value': [s['item'] for s in slots if s['state'] == 'item'], 'slots': slots,
                    'method': 'program:icon'}
    return out


# ---------------------------------------------------------------- incoming damage panel
HERO_SM = {}


def hero_sm(icons_dir, size):
    if size not in HERO_SM:
        refs = []
        for r in csv.DictReader(open(os.path.join(icons_dir, 'index.tsv'), encoding='utf-8'), delimiter='\t'):
            if r['kind'] == 'hero' and r['variant'] == 'sm':
                im = Image.open(os.path.join(icons_dir, r['file'])).convert('RGBA')
                bg = Image.new('RGBA', im.size, (20, 20, 20, 255)); bg.alpha_composite(im)
                a = np.asarray(bg.convert('RGB').resize((size, size), Image.LANCZOS)).astype(np.float32)
                refs.append((r['name'], a))
        HERO_SM[size] = refs
    return HERO_SM[size]


def match_portrait(img, cx, cy, icons_dir, size=44):
    best = []
    for name, ref in hero_sm(icons_dir, size):
        rv = SB.zn(ref.ravel())
        b = -9
        for dy in range(-4, 5, 2):
            for dx in range(-4, 5, 2):
                x0, y0 = int(cx - size / 2 + dx), int(cy - size / 2 + dy)
                p = np.asarray(img.crop((x0, y0, x0 + size, y0 + size))).astype(np.float32)
                b = max(b, float(SB.zn(p.ravel()) @ rv))
        best.append((b, name))
    best.sort(reverse=True)
    return best[0][1], round(best[0][0], 3), round(best[0][0] - best[1][0], 3)


def read_damage_panel(img, icons_dir):
    box = (2940, 300, 3440, 900)
    lines = OCR.ocr(crop(img, box), scale=2, words=True)
    words = []
    for ln in lines:
        for w in ln['words']:
            words.append({'text': w['text'], 'x': w['x'] + box[0], 'y': w['y'] + box[1], 'w': w['w'], 'h': w['h']})
    head = ' '.join(ln['text'] for ln in lines[:3])
    if 'INCOMING' not in head.upper() and 'DAMAGE' not in head.upper():
        return None
    title = [ln['text'] for ln in lines if '(' in ln['text'] and ')' in ln['text']]
    total = None
    tw = [w for w in words if w['text'].startswith('Total')]
    if tw:
        ty = tw[0]['y'] + tw[0]['h'] / 2
        nums = [w for w in words if abs(w['y'] + w['h'] / 2 - ty) < 14 and re.fullmatch(r'[0-9][0-9,]*', w['text'])]
        total = num(nums[0]['text']) if nums else None
    # rows: anchored on amounts (right column, x > 3340)
    amounts = [w for w in words if w['x'] > 3340 and re.fullmatch(r'[0-9][0-9,]*', w['text'])]
    rows = []
    for a in sorted(amounts, key=lambda w: w['y']):
        cy = a['y'] + a['h'] / 2
        if tw and abs(cy - (tw[0]['y'] + tw[0]['h'] / 2)) < 14:
            continue
        same = [w for w in words if abs(w['y'] + w['h'] / 2 - cy) < 16 and w is not a]
        # source name: OCR the row's name area on its own (whole-panel OCR drops letters on the coloured bars)
        src, _ = ocr_try(img.crop((3085, int(cy - 17), 3255, int(cy + 17))),
                         lambda t: t if len(re.sub(r'[^A-Za-z]', '', t)) >= 3 else None)
        src = re.sub(r'\s*x\d+$', '', src or '').strip()
        common, r = fuzzy(src, ['Gun Damage', 'Melee', 'Heavy Melee', 'Spirit Damage'], 0.7)
        src = common or src
        pct = OCR.ocr(img.crop((3290, int(cy - 17), 3350, int(cy + 17))), scale=3).replace('0/0', '%').replace('O/O', '%')
        # hit count "x5": a small dark box left of the modifier, its x depends on the modifier's width
        cm = None
        for w in same:
            mm = re.fullmatch(r'[xX]([0-9]+)', w['text'])
            if mm:
                cm = mm
        if cm is None:
            v, _ = ocr_try(img.crop((3240, int(cy - 16), 3300, int(cy + 16))),
                           lambda t: (re.search(r'[xX]\s*([0-9]+)', t) or None))
            cm = v
        hero, hs, hm = match_portrait(img, 3012, cy, icons_dir)
        rows.append({'source': src, 'hits': int(cm.group(1)) if cm else None, 'modifier': pct or None,
                     'amount': num(a['text']), 'attacker': hero, 'attacker_score': hs, 'attacker_margin': hm,
                     'y': round(cy)})
    return {'title': title[0] if title else None, 'rows': rows, 'total': total,
            'method': 'program:ocr (text), program:icon (attacker portrait)'}


# ---------------------------------------------------------------- scoreboard text
def read_scoreboard_text(img, dy, layout, hero_names, T):
    out = {}
    s = img.height / 1440.0
    # header: clock, team souls, kills
    clk = OCR.ocr(crop(img, (1640, 10 + dy, 1800, 75 + dy), s), scale=3)
    m = re.search(r'(\d{1,2})[:.](\d{2})', clk)
    out['clock'] = {'value': f'{int(m.group(1))}:{m.group(2)}' if m else None, 'raw': clk, 'method': 'program:ocr'}
    ts = {}

    def p_souls(t):
        mm = re.search(r'(\d+(?:\.\d)?)', t.replace(',', '.'))
        return int(round(float(mm.group(1)) * 1000)) if mm else None    # always shown in k

    for team, box in (('left', (1580, 60, 1715, 125)), ('right', (1725, 60, 1862, 125))):
        v, raw = ocr_try(crop(img, box, s), p_souls)
        ts[team] = {'value': v, 'raw': raw, 'method': 'program:ocr'}
    out['team_souls'] = ts

    def p_kills(t):
        mm = re.search(r'(\d+)\s*K[I1Il]+[LI1]S\s*(\d+)', t.upper().replace('|', 'I'))
        return [int(mm.group(1)), int(mm.group(2))] if mm else None

    v, raw = ocr_try(crop(img, (1590, 180 + dy, 1850, 240 + dy), s), p_kills)
    if v is None:
        # the two numbers sit in separate dark boxes; read each alone
        kl, r1 = ocr_try(crop(img, (1605, 190 + dy, 1690, 236 + dy), s), lambda t: num(t))
        kr, r2 = ocr_try(crop(img, (1752, 190 + dy, 1835, 236 + dy), s), lambda t: num(t))
        if kl is not None and kr is not None:
            v, raw = [kl, kr], f'{r1} / {r2}'
    out['kills'] = {'value': v, 'raw': raw, 'method': 'program:ocr'}
    # per player: names. Player name, hero-name strip, and the hero-name strip as dark-on-white ink
    jobs, keys = [], []
    for team in ('left', 'right'):
        for p in range(SB.LAYOUTS[layout]['players']):
            x = DG.player_x(team, p, img.width, img.height) / s
            jobs.append(crop(img, (x - 24, 164 + dy, x + 102, 189 + dy), s)); keys.append((team, p, 'name'))
            hc = crop(img, (x - 24, 189 + dy, x + 102, 212 + dy), s)
            jobs.append(hc); keys.append((team, p, 'hero'))
            jobs.append(NM.ink_image(hc)); keys.append((team, p, 'hero_ink'))
    res = OCR.ocr_many(jobs, scale=3)
    players = {}
    for (team, p, f), txt in zip(keys, res):
        players.setdefault((team, p), {})[f] = txt
    NT = NM.load_templates()
    for (team, p), d in players.items():
        raw, raw_ink = d.pop('hero', ''), d.pop('hero_ink', '')
        e1, e2 = NM.exact(raw, hero_names), NM.exact(raw_ink, hero_names)
        hero, how, tsc = None, None, None
        if e1 and e2 and e1 != e2:
            how = 'conflict'                     # the two OCR passes name different heroes: unread
        elif e1 or e2:
            hero, how = e1 or e2, 'exact text'
        elif NT and s == 1.0:
            x = DG.player_x(team, p, img.width, img.height)
            th, tsc, tmg = NM.match_template(NM.strip(img, x, dy), NT)
            if th:
                hero, how = th, 'name template'
            tsc = {'score': tsc, 'margin': tmg}
        d['hero_ocr'] = {'value': hero, 'raw': raw, 'raw_ink': raw_ink, 'how': how, 'template': tsc,
                         'method': 'program:ocr' if how == 'exact text' else 'program:name-template'}
        d['name'] = {'value': d.get('name') or None, 'method': 'program:ocr'}
        for f in ('souls', 'hp'):
            txt, score = DG.read_field(img, team, p, f, dy, T)
            val = DG.parse(f, txt)
            if score is None or score < 0.5:
                val = None
            d[f] = {'value': val, 'raw': txt, 'score': score, 'method': 'program:glyphs'}
        if s == 1.0:
            d['kda'] = KDA.read_kda(img, team, p, dy)
        else:
            d['kda'] = {'value': None, 'raw': '', 'score': None, 'method': 'program:glyphs(kda v2)',
                        'problem': 'not 3440x1440'}
    out['players'] = players
    return out


# ---------------------------------------------------------------- shop
_SLOTS = None


def read_shop(img, item_names, a=None):
    """The shop's build view: live/read_shop.py (title, category boxes in order, tiles in order, owned marks)."""
    global _SLOTS
    if _SLOTS is None:
        _SLOTS = RS.item_slots()
    names = sorted(set(item_names) | set(_SLOTS))
    return RS.read(img, names, _SLOTS, a)


# ---------------------------------------------------------------- main
def read_frame(path, icons_dir, items, heroes, hero_names, item_names, T, cache):
    t0 = time.perf_counter()
    name = os.path.basename(path)
    img = Image.open(path).convert('RGB')
    a = np.asarray(img)
    rec = {'file': name, 'size': list(img.size)}
    if img.height != 1440:
        rec['kind'] = 'thumbnail'      # also any other resolution: only 3440x1440 is measured
        rec['warnings'] = [f'{img.width}x{img.height}: not read (the reader is measured on 3440x1440 only)']
        return rec
    m = re.match(r'(?:tab|shop)_(\d{6})_', name)
    if not m:
        raise ValueError(f'{name}: expected tab_HHMMSS_n.png or shop_HHMMSS_n.png (capture time is read from the name)')
    hhmmss = m.group(1)
    rec['captured'] = f'{hhmmss[:2]}:{hhmmss[2:4]}:{hhmmss[4:6]}'
    # capture order across midnight: tab_235959 sorts after tab_000011 by name. The file's write time (with its
    # date) is kept when it agrees with the name's time of day, and the capture script's sequence number too.
    seq = re.match(r'(?:tab|shop)_\d{6}_(\d+)', name)
    if seq:
        rec['seq'] = int(seq.group(1))
    try:
        mt = os.path.getmtime(path)
        lt = time.localtime(mt)
        tod = lt.tm_hour * 3600 + lt.tm_min * 60 + lt.tm_sec
        named = int(hhmmss[:2]) * 3600 + int(hhmmss[2:4]) * 60 + int(hhmmss[4:6])
        diff = (tod - named + 43200) % 86400 - 43200          # signed, wrapped: write time minus name time
        if abs(diff) <= 120:
            rec['captured_epoch'] = int(mt) - diff       # whole seconds, like the name
    except OSError:
        pass
    if img.width != 3440:
        # 1440 high but another width (16:9 2560x1440, 32:9): the centred board may read, but the clock, team
        # souls, kills, HUD and death panel are cropped at fixed 3440-wide positions and come out wrong
        rec['kind'] = 'unsupported_size'
        rec['warnings'] = [f'{img.width}x{img.height}: not read (fixed positions assume 3440 wide)']
        return rec
    mid = OCR.ocr(crop(img, (1450, 770, 1990, 860)), scale=2)
    rec['match_id'] = read_match_id(img)
    rec['spectating'] = read_spectating(img)
    rec['respawn'] = read_respawn(img, 'shop' if name.startswith('shop_') else 'tab')
    if name.startswith('shop_'):
        state = RS.shop_state(a)
        if state:
            rec['kind'] = 'shop'
            rec['shop'] = read_shop(img, item_names, a)
        else:
            rec['kind'] = 'play'
        rec['hud'] = read_hud(img, items)
    else:
        if 'GAME STARTING' in mid.upper() or 'STARTING' in mid.upper():
            rec['kind'] = 'pregame'
        else:
            rec['kind'] = 'tab'
        sb = SB.read(path, items, heroes, cache)
        dy = sb['board_dy']
        txt = read_scoreboard_text(img, dy, sb['layout'], hero_names, T)
        relayout = False
        if sb['layout'] != 'normal' and any(txt['players'][('left', i)]['hero_ocr']['how'] == 'exact text'
                                            for i in (0, 1)):
            # the layout test looks at the team-souls header only; a tooltip over the board's middle hides it and
            # the frame was read at Street Brawl columns, giving each left player the items two columns over
            # (match 3, 2 frames, 15 wrong items). Street Brawl has nobody at the 6v6 left positions 0 and 1, so an
            # exact hero name there means the 6v6 board.
            SB.FORCE_LAYOUT, keep = 'normal', SB.FORCE_LAYOUT
            try:
                sb = SB.read(path, items, heroes, cache)
            finally:
                SB.FORCE_LAYOUT = keep
            dy = sb['board_dy']
            txt = read_scoreboard_text(img, dy, sb['layout'], hero_names, T)
            relayout = True
        rec['layout'] = sb['layout']; rec['board_dy'] = dy
        rec['clock'] = txt['clock']; rec['team_souls'] = txt['team_souls']; rec['kills'] = txt['kills']
        players = []
        for p in sb['players']:
            d = txt['players'][(p['team'], p['index'])]
            ho = d['hero_ocr']
            hero = ho['value'] or p['hero']
            if ho['how'] == 'exact text':
                hero_method = 'program:ocr(hero name text)'
            elif ho['how'] == 'name template':
                hero_method = 'program:ocr(hero name template)'     # prefix kept: state_read trusts program:ocr*
            else:
                hero_method = 'program:icon(portrait)'
            its = [c for c in p['items'] if c['state'] in ('item', 'hidden')]
            col = p.get('column') or {}
            players.append({
                'team': p['team'], 'index': p['index'],
                'hero': {'value': hero, 'method': hero_method, 'how': ho['how'] or 'portrait guess',
                         'raw': ho['raw'], 'raw_ink': ho['raw_ink'], 'template': ho['template'],
                         'portrait_guess': p['hero'], 'portrait_score': p['hero_score']},
                'name': d['name'], 'souls': d['souls'], 'kda': d['kda'], 'max_health': d['hp'],
                'items': {'value': [c.get('item') if c['state'] == 'item' else '?hidden' for c in its],
                          'low_confidence': [c.get('item') for c in its if c.get('low_confidence')],
                          'list_end': col.get('list_end'), 'covered_cells': col.get('covered_cells', 0),
                          'panel_rows': col.get('panel_rows'),
                          'incomplete': col.get('incomplete'), 'overlay_y': col.get('overlay_y'),
                          'method': 'program:icon'},
                'dimmed': col.get('dimmed'),
            })
        rec['players'] = players
        if sb['layout'] == 'normal':
            # ability tiers: green bars over each player's ability icons (all 12), and the own upgrade panel
            tiers = RA.board(a, dy, players)
            for p in players:
                p['ability_tiers'] = {'value': tiers[(p['team'], p['index'])], 'method': 'program:pixel (board bars)',
                                      'note': '0 = locked or unlocked with no tier (the board does not tell)'}
            rec['ability_panel'] = RA.own_panel(a)
        rec['warnings'] = []
        if relayout:
            rec['warnings'].append('team-souls header covered (layout test said streetbrawl); read as the 6v6 board '
                                   'because exact hero names were read at the 6v6-only left positions')
        if sb['layout'] != 'normal' and all(v['value'] is not None for v in txt['team_souls'].values()):
            # Street Brawl has no team-souls header; both read means a 6v6 board whose header colours missed the
            # layout check (a ~15% darker frame is enough), so the item columns are at Street Brawl positions
            rec['warnings'].append('layout detected as streetbrawl but both 6v6 team-souls headers were read: '
                                   'probably a 6v6 board read at the wrong column positions')
        elif sb['layout'] != 'normal':
            rec['warnings'].append('streetbrawl layout: hero names, souls and K/D/A are cropped at 6v6 positions, '
                                   'so on the left team they do not line up with the item columns')
        if rec['kind'] == 'tab' and rec['clock']['value'] is None and all(not p['items']['value'] for p in players):
            rec['kind'] = 'pregame'      # lobby board: nobody owns anything and there is no clock
        n_names = sum(1 for p in players if p['hero']['method'].startswith('program:ocr'))
        if rec['kind'] == 'tab' and n_names < 4:
            # every real Tab frame of the test match had >= 7 of 12 names read; 0-1 names = no board on screen
            # (HUD only, shop, blurred, shifted window), and portrait-only guesses there are noise
            rec['kind'] = 'unreadable'
            rec['warnings'].append(f'only {n_names} hero names read: no readable scoreboard in this frame')
        rec['hud'] = read_hud(img, items)
        dmg = read_damage_panel(img, icons_dir)
        if dmg:
            rec['incoming_damage'] = dmg
    rec['seconds'] = round(time.perf_counter() - t0, 2)
    return rec


def main():
    icons_dir, out_dir = sys.argv[1], sys.argv[2]
    paths = sys.argv[3:]
    os.makedirs(out_dir, exist_ok=True)
    items, heroes = SB.load_refs(icons_dir)
    SB.prep_ref_features(items)
    hero_names = [h['name'] for h in heroes]
    item_names = sorted({i['name'] for i in items})
    T = DG.load_templates()
    cache = {}
    for p in paths:
        rec = read_frame(p, icons_dir, items, heroes, hero_names, item_names, T, cache)
        json.dump(rec, open(os.path.join(out_dir, rec['file'][:-4] + '.json'), 'w', encoding='utf-8'), indent=1)
        print(rec['file'], rec.get('kind'), rec.get('seconds'), file=sys.stderr)


if __name__ == '__main__':
    main()
