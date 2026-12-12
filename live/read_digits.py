"""Read the small numeric fields of the normal-mode Tab scoreboard by glyph template matching.

Why: Windows' built-in OCR (live/ocr_win.py) reads names and big text well, but drops most of the small,
isolated numbers on the scoreboard (K/D/A, souls boxes). The game font is fixed, so we cut glyphs from frames we
read by eye, store them under live/glyphs/, and classify each glyph of a new crop by nearest template.

    python live/read_digits.py harvest FRAME LABELS.json     # add labelled glyphs (see LABELS format below)
    python live/read_digits.py test FRAME                    # print what it reads

LABELS.json: {"dy": 11, "players": [{"souls": "20k", "kda": "2/6/10", "hp": "2461"}, ...12 entries]}
Player order: left 0..5 then right 0..5. A field whose glyph count does not match its label is skipped.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GLYPH_DIR = os.path.join(HERE, 'glyphs')
REF_CX = 1720.0
CELL_X0 = {'left': 899, 'right': 1875}
PLAYER_DX = 117
# field boxes at board dy = 0, relative to the player's first item cell x (3440x1440 pixels)
FIELDS = {
    'souls': (17, 128, 62, 152),     # inside the coloured souls box under the portrait ("20k", "3.8k")
    'kda': (-14, 232, 94, 259),      # "K / D / A"; slashes are too faint to survive the threshold
    'hp': (12, 322, 92, 349),        # max health; the heart icon is read as glyph 'h' and dropped
}
KDA_SPLIT = (37, 66)                 # crop x separating the K | D | A groups (labels at +8, +38, +67)
GW, GH = 10, 14   # normalised glyph size


def player_x(team, p, W=3440, H=1440):
    s = H / 1440.0
    return W / 2.0 + (CELL_X0[team] + p * PLAYER_DX - REF_CX) * s


def field_crop(img, team, p, field, dy, H=1440):
    s = img.height / 1440.0
    x = player_x(team, p, img.width, img.height)
    a, b, c, d = FIELDS[field]
    cr = img.crop((int(x + a * s), int((b + dy) * s), int(x + c * s), int((d + dy) * s)))
    if s != 1.0:
        cr = cr.resize((c - a, d - b), Image.LANCZOS)
    return cr


def _otsu(v):
    hist, edges = np.histogram(v, bins=64, range=(0, 256))
    w = hist.cumsum(); mu = (hist * edges[:-1]).cumsum()
    tot, mut = w[-1], mu[-1]
    best, th = -1, 128
    for i in range(1, 63):
        w0, w1 = w[i], tot - w[i]
        if w0 == 0 or w1 == 0:
            continue
        m0, m1 = mu[i] / w0, (mut - mu[i]) / w1
        b = w0 * w1 * (m0 - m1) ** 2
        if b > best:
            best, th = b, edges[i + 1]
    return th


def text_mask(crop, box=False):
    """Boolean mask of text pixels plus the 'ink' image (text bright). Text is usually light on a darker panel;
    on bright souls boxes (orange enemy box, teal local-player box) it is dark. Polarity: whichever side of the
    median has more strongly deviating pixels is the background's opposite... in practice: count pixels far
    brighter vs far darker than the median; the text is the side with the strong deviations."""
    a = np.asarray(crop.convert('RGB')).astype(np.float32)
    lum = a.mean(axis=-1)
    med = np.median(lum)
    bright = (lum > med + 45).sum()
    dark = (lum < med - 45).sum()
    mr = np.median(a.reshape(-1, 3), axis=0)
    box_dark_text = box and ((mr[0] > mr[2] + 30) or med > 180)   # orange (enemy) or teal (team's top souls) box
    if (dark > bright and med > 90) or box_dark_text:   # dark text on a bright box
        v = 255 - lum
    else:
        v = a.min(axis=-1)              # white/cream text: high in every channel; coloured panels are not
    th = max(_otsu(v), 60)
    return v > th, v


def _split_wide(m, x0, x1, ch_w):
    """Split a run of columns that holds touching glyphs at the weakest column(s)."""
    w = x1 - x0
    if w <= 1.35 * ch_w:
        return [(x0, x1)]
    n = int(round(w / ch_w))
    if n < 2:
        return [(x0, x1)]
    cols = m[:, x0:x1].sum(axis=0).astype(float)
    cut = None
    best = None
    for k in range(int(0.3 * w), int(0.7 * w) + 1) if n == 2 else range(int(ch_w * 0.6), w - int(ch_w * 0.6)):
        if best is None or cols[k] < best:
            best, cut = cols[k], k
    if cut is None or cut <= 0 or cut >= w:
        return [(x0, x1)]
    return _split_wide(m, x0, x0 + cut, ch_w) + _split_wide(m, x0 + cut, x1, ch_w)


def _components(m):
    """4-connected components of a small boolean mask -> list of (x0, x1, y0, y1, pixel mask)."""
    H, W = m.shape
    lab = np.zeros((H, W), np.int32)
    comps = []
    n = 0
    for y in range(H):
        for x in range(W):
            if m[y, x] and not lab[y, x]:
                n += 1
                stack = [(y, x)]; lab[y, x] = n; pts = []
                while stack:
                    cy, cx = stack.pop(); pts.append((cy, cx))
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = n; stack.append((ny, nx))
                ys = [p[0] for p in pts]; xs = [p[1] for p in pts]
                comps.append((min(xs), max(xs) + 1, min(ys), max(ys) + 1, lab == n, len(pts)))
    return comps


def segment(crop, min_h=4, box=False):
    """Glyphs = 4-connected components of the text mask, merged when they overlap horizontally (none of the
    glyphs we read has two parts side by side), wide ones split at the thinnest column (touching digits).
    A small blob sitting on the baseline is returned as a '.' glyph (souls "3.8k").
    Returns [(x0, x1, y0, y1, patch, kind)] with kind 'glyph' or 'dot'; patch is binary 0/255."""
    m, v = text_mask(crop, box)
    rows = m.sum(axis=1)
    if rows.max() == 0:
        return []
    ys = np.where(rows > 0.15 * rows.max())[0]
    th = ys[-1] - ys[0] + 1
    base = ys[-1]
    ch_w = max(4.0, 0.62 * th)
    W = m.shape[1]
    comps = [c for c in _components(m) if c[5] >= 3]
    comps.sort(key=lambda c: c[0])
    # merge horizontal overlaps
    merged = []
    for c in comps:
        if merged and c[0] < merged[-1][1] - 1:
            a = merged[-1]
            merged[-1] = (min(a[0], c[0]), max(a[1], c[1]), min(a[2], c[2]), max(a[3], c[3]), a[4] | c[4], a[5] + c[5])
        else:
            merged.append(c)
    out = []
    for x0, x1, y0, y1, cm, npx in merged:
        if box and (x0 == 0 or x1 == W):          # box borders cut by the crop edge
            continue
        h = y1 - y0
        if h <= 0.4 * th and y1 >= base - 1 and (x1 - x0) <= 0.6 * ch_w:
            out.append((x0, x1, y0, y1, (cm[y0:y1, x0:x1] * 255).astype(np.float32), 'dot'))
            continue
        if h < min_h or npx < 6:
            continue
        for a, b in _split_wide(cm, x0, x1, ch_w):
            sub = cm[:, a:b]
            yy = np.where(sub.any(axis=1))[0]
            if len(yy) == 0:
                continue
            out.append((a, b, yy[0], yy[-1] + 1, (sub[yy[0]:yy[-1] + 1] * 255).astype(np.float32), 'glyph'))
    return out


def norm_patch(p):
    im = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).resize((GW, GH), Image.BILINEAR)
    a = np.asarray(im).astype(np.float32).ravel()
    a -= a.mean()
    return a / (np.linalg.norm(a) + 1e-6)


def load_templates():
    T = []
    if not os.path.isdir(GLYPH_DIR):
        return T
    for f in sorted(os.listdir(GLYPH_DIR)):
        if not f.endswith('.png'):
            continue
        ch = f.split('_')[1]
        ch = {'slash': '/', 'dot': '.'}.get(ch, ch)
        im = Image.open(os.path.join(GLYPH_DIR, f)).convert('L')
        a = np.asarray(im).astype(np.float32)
        T.append({'ch': ch, 'vec': norm_patch(a), 'h': a.shape[0], 'w': a.shape[1], 'field': f.split('_')[0]})
    return T


def classify(g, T, field=None):
    x0, x1, y0, y1, p = g[:5]
    if len(g) > 5 and g[5] == 'dot':
        return '.', 1.0, 0.0
    vec = norm_patch(p)
    h, w = p.shape
    best = []
    for t in T:
        sc = float(vec @ t['vec'])
        # aspect / size penalty: '1' vs '7', '.' vs anything
        sc -= 0.03 * abs(h - t['h']) + 0.03 * abs(w - t['w'])
        if field and t['field'] != field:
            sc -= 0.05
        best.append((sc, t['ch']))
    best.sort(reverse=True)
    return best[0][1], best[0][0], (best[1][0] if len(best) > 1 else -1)


def field_glyphs(crop, field):
    gl = segment(crop, box=(field == 'souls'))
    if field == 'hp' and gl:
        # the heart icon sits left of the number, separated by a wider gap than any digit gap: keep the last
        # cluster of glyphs
        start = 0
        for i in range(1, len(gl)):
            if gl[i][0] - gl[i - 1][1] >= 4:
                start = i
        gl = gl[start:]
    return gl


def read_field(img, team, p, field, dy, T):
    """Returns (text, worst glyph score). K/D/A comes back as 'K/D/A', grouped by fixed x positions."""
    crop = field_crop(img, team, p, field, dy)
    gl = field_glyphs(crop, field)
    chars, scores = [], []
    for g in gl:
        ch, sc, _ = classify(g, T, field)
        chars.append(ch); scores.append(sc)
    if field == 'kda':
        groups = ['', '', '']
        for g, ch in zip(gl, chars):
            cx = (g[0] + g[1]) / 2
            groups[0 if cx < KDA_SPLIT[0] else (1 if cx < KDA_SPLIT[1] else 2)] += ch
        txt = '/'.join(groups)
    else:
        txt = ''.join(chars).replace('h', '')
    return txt, (round(min(scores), 3) if scores else None)


def parse(field, txt):
    """Turn raw glyph strings into values; None when the shape is wrong."""
    try:
        if field == 'kda':
            parts = txt.split('/')
            if len(parts) == 3 and all(q.isdigit() for q in parts):
                return [int(q) for q in parts]
            return None
        if field == 'souls':
            # "20k", "3.8k"; the faint 'k' is sometimes lost, and under 1000 there is no 'k'
            t = txt.rstrip('k')
            if not t or t.count('.') > 1 or not t.replace('.', '').isdigit() or t.startswith('.'):
                return None
            val = float(t)
            if txt.endswith('k') or '.' in t or val < 100:
                val *= 1000
            return int(round(val))
        if field == 'hp':
            return int(txt) if txt.isdigit() else None
    except ValueError:
        return None
    return None


def harvest(frame, labels_path):
    lab = json.load(open(labels_path, encoding='utf-8-sig'))
    dy = lab['dy']
    img = Image.open(frame).convert('RGB')
    os.makedirs(GLYPH_DIR, exist_ok=True)
    n_ok = n_skip = 0
    tag = os.path.basename(frame)[:-4]
    order = [('left', i) for i in range(6)] + [('right', i) for i in range(6)]
    for (team, p), pl in zip(order, lab['players']):
        for field, val in pl.items():
            if field not in FIELDS or val is None:
                continue
            gl = field_glyphs(field_crop(img, team, p, field, dy), field)
            want = val.replace('/', '')
            if len(gl) != len(want) and field == 'souls' and len(gl) == len(want) - 1:
                want = want.rstrip('k')          # 'k' too faint to segment: harvest the digits only
            if len(gl) != len(want):
                print(f'skip {team}{p} {field}: {len(gl)} glyphs for "{val}"')
                n_skip += 1
                continue
            for k, (g, ch) in enumerate(zip(gl, want)):
                name = {'/': 'slash', '.': 'dot'}.get(ch, ch)
                if g[5] == 'dot' or ch == '.':
                    continue                  # dots are found by size, no template needed
                Image.fromarray(np.clip(g[4], 0, 255).astype(np.uint8)).save(
                    os.path.join(GLYPH_DIR, f'{field}_{name}_{tag}_{team}{p}_{k}.png'))
            n_ok += 1
    print(f'harvested {n_ok} fields, skipped {n_skip}')


def evaluate(frame, labels_path, T):
    lab = json.load(open(labels_path, encoding='utf-8-sig'))
    img = Image.open(frame).convert('RGB')
    order = [('left', i) for i in range(6)] + [('right', i) for i in range(6)]
    ok = tot = 0
    for (team, p), pl in zip(order, lab['players']):
        for field, val in pl.items():
            if field not in FIELDS or val is None:
                continue
            txt, sc = read_field(img, team, p, field, lab['dy'], T)
            good = parse(field, txt) == parse(field, val)
            ok += good; tot += 1
            if not good:
                print(f'  MISS {team}{p} {field}: read {txt!r} want {val!r} (score {sc})')
    print(f'{os.path.basename(frame)}: {ok}/{tot} fields exact')
    return ok, tot


def main():
    cmd = sys.argv[1]
    if cmd == 'harvest':
        harvest(sys.argv[2], sys.argv[3])
    elif cmd == 'eval':
        T = load_templates()
        evaluate(sys.argv[2], sys.argv[3], T)
    elif cmd == 'test':
        T = load_templates()
        img = Image.open(sys.argv[2]).convert('RGB')
        dy = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        for team in ('left', 'right'):
            for p in range(6):
                row = []
                for f in FIELDS:
                    txt, sc = read_field(img, team, p, f, dy, T)
                    row.append(f'{f}={txt!r}({sc})')
                print(team, p, ' '.join(row))


if __name__ == '__main__':
    main()
