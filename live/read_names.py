"""Hero name under each portrait on the 6v6 Tab scoreboard (2026-12-13).

The name is one of the 45 hero names, in capitals, in a fixed font at a fixed place. Order of methods:
  1. Windows OCR of the name strip (as before) and of an "ink" version of it (min channel minus the column
     median, inverted: dark text on white). Only an EXACT match to a hero name (letters only, case ignored) is
     taken. On both test matches 811 of 840 strips matched exactly, none wrongly; fuzzy matching was the source of
     the one wrong text read ("KILL" -> Billy).
  2. Else whole-word templates: the ink pattern of the name, cut from frames where step 1 read it exactly
     (live/glyphs_names/<Hero>.png, game font only). Normalised cross-correlation over small shifts; taken when
     the best score >= 0.85 and beats the second hero by >= 0.10. Windows OCR returns nothing for some short names
     on a light background (HAZE, LASH, SHIV, REM), which is where this helps.
  3. Else unread. The portrait guess is kept as a guess only (read_frame marks it program:icon(portrait)).

Build templates:  python live/read_names.py build READINGS_DIR SCREENS_DIR [READINGS_DIR SCREENS_DIR ...]
"""
import json
import glob
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(HERE, 'glyphs_names')
BOX = (-24, 189, 102, 212)          # name strip relative to (first item cell x, board dy)
MIN_SCORE, MIN_MARGIN = 0.85, 0.10
_T = {}


def strip(img, x, dy):
    return img.crop((int(x + BOX[0]), int(BOX[1] + dy), int(x + BOX[2]), int(BOX[3] + dy)))


def ink(c):
    a = np.asarray(c.convert('RGB')).astype(np.float32)
    w = a.min(-1)
    return np.clip(w - np.median(w, axis=0, keepdims=True), 0, None)


def ink_image(c):
    k = ink(c)
    k = k / max(float(k.max()), 1.0) * 255
    return Image.fromarray(np.clip(255 - k, 0, 255).astype(np.uint8)).convert('RGB')


def norm(t):
    return ''.join(ch for ch in (t or '').upper() if ch.isalpha())


def exact(text, names):
    t = norm(text)
    if len(t) < 3:
        return None
    for n in names:
        if t == norm(n):
            return n
    return None


def text_box(k):
    """Bounding box of the name's ink (the word is centred in the strip)."""
    m = k > max(12.0, 0.35 * float(k.max()))
    cols = np.where(m.sum(0) >= 1)[0]
    rows = np.where(m.sum(1) >= 1)[0]
    if len(cols) < 4 or len(rows) < 4:
        return None
    return cols[0], cols[-1] + 1, rows[0], rows[-1] + 1


def zn(v):
    v = v.ravel() - v.mean()
    return v / (np.linalg.norm(v) + 1e-6)


def load_templates(d=TEMPLATE_DIR):
    if d not in _T:
        T = {}
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith('.png'):
                    T[f[:-4].replace('_', ' ')] = np.asarray(Image.open(os.path.join(d, f)).convert('L')).astype(np.float32)
        _T[d] = T
    return _T[d]


def match_template(c, T):
    """(hero, score, margin) of the strip against the word templates, or (None, score, margin)."""
    k = ink(c)
    if k.max() < 15:
        return None, None, None
    res = []
    H, W = k.shape
    for name, t in T.items():
        th, tw = t.shape
        if tw > W or th > H:
            continue
        rt = zn(t)
        best = -9.0
        # the word is centred: search x around the centred position, all y
        x0c = (W - tw) // 2
        for y in range(0, H - th + 1):
            for x in range(max(0, x0c - 6), min(W - tw, x0c + 6) + 1):
                best = max(best, float(zn(k[y:y + th, x:x + tw]) @ rt))
        res.append((best, name))
    if not res:
        return None, None, None
    res.sort(reverse=True)
    sc, name = res[0]
    mg = sc - (res[1][0] if len(res) > 1 else -1)
    return (name if sc >= MIN_SCORE and mg >= MIN_MARGIN else None), round(sc, 3), round(mg, 3)


def build(pairs):
    sums = {}
    for rd, sd in pairs:
        for f in sorted(glob.glob(os.path.join(rd, 'tab_*.json'))):
            d = json.load(open(f, encoding='utf-8'))
            if d.get('kind') != 'tab':
                continue
            img = Image.open(os.path.join(sd, d['file'])).convert('RGB')
            for p in d['players']:
                h = p['hero']
                if h.get('how') != 'exact text' and not str(h.get('method', '')).startswith('program:ocr(hero name text)'):
                    continue
                if h.get('dimmed') or p.get('dimmed'):
                    continue
                x = (899 if p['team'] == 'left' else 1875) + 117 * p['index']
                k = ink(strip(img, x, d['board_dy']))
                bb = text_box(k)
                if not bb:
                    continue
                a0, a1, b0, b1 = bb
                w = k[b0:b1, a0:a1]
                w = w / (w.max() + 1e-6)
                s = sums.setdefault(h['value'], {})
                s.setdefault(w.shape, [np.zeros_like(w), 0])
                s[w.shape][0] += w; s[w.shape][1] += 1
    os.makedirs(TEMPLATE_DIR, exist_ok=True)
    for hero, shapes in sums.items():
        shape, (acc, n) = max(shapes.items(), key=lambda kv: kv[1][1])    # the most common box size
        Image.fromarray(np.clip(acc / n * 255, 0, 255).astype(np.uint8)).save(
            os.path.join(TEMPLATE_DIR, hero.replace(' ', '_') + '.png'))
        print(f'{hero}: {n} strips, {shape}')


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        a = sys.argv[2:]
        build([(a[i], a[i + 1]) for i in range(0, len(a), 2)])
