"""Read K / D / A on the 6v6 Tab scoreboard by matching digit shapes (v2, 2026-12-13).

Why a separate reader: the v1 glyph reader (read_digits.py) binarised the crop with one threshold and one
template set for all three numbers. On the board the kills number is drawn in a BOLD weight and bright, while
deaths and assists are drawn THIN and dimmer (about half the contrast), and the board is translucent, so the
background behind them changes with the game world (amber panel, grey snow, green). Seen on crops of match
154070738: thin strokes broke into 4-connected pieces ('6' -> '6' + '.', '0' -> '0/122.1/0'), bold 9 matched
a mixed-weight '5' template (Shiv 9/4/10 read 5/4/10), and the thin '1' had no thin template ('4/1/0' scored 0).

Method:
  1. ink = min(R, G, B) minus the column median of the crop: the cream text is high in every channel; the
     coloured panel and the game world behind it are removed column by column (text covers under half of
     each column of the crop).
  2. The three groups sit at fixed x (K, D, A). The text band is found from the row profile of the strongest
     group; a band whose height is not the digit height (12 px at 3440x1440) means something covers the row.
  3. Each group: columns with ink above a share of the group's peak form runs; a run wider than one digit is
     split at its weakest column. 1-2 digits per group.
  4. Each digit: normalised cross-correlation of its ink patch (12 px high, placed in a 12x12 box) against
     per-digit prototypes, bold set for K and thin set for D and A, best over +-1 px shifts.
  5. A digit whose best score is under MIN_SCORE, or whose margin over the second digit is under MIN_MARGIN,
     makes the whole field unread. Never a guess.
Prototypes are the averages of digit patches cut from frames whose K and D are known exactly from the match
record (death_details) and A from a stats sample with no change around it. Build them with
    python live/read_kda.py build OUT_DIR RECORD READINGS SCREENS [RECORD READINGS SCREENS ...]
They are game font only (live/glyphs_kda/*.png).
"""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

if __name__ == '__main__' and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
PROTO_DIR = os.path.join(HERE, 'glyphs_kda')
CELL_X0 = {'left': 899, 'right': 1875}
PLAYER_DX = 117
X0, X1 = -14, 94                 # crop x relative to the player's first item cell
Y0, Y1 = 226, 266                # crop y at board dy 0 (text rows are 240-251)
GROUPS = ((0, 37), (37, 66), (66, 108))   # K | D | A in crop x (same split as read_digits.KDA_SPLIT + 14 offset... see below)
DIGIT_H = 13
BOX = 13                         # digit box width
MIN_SCORE = 0.80
MIN_MARGIN = 0.04
_PROTO = {}


def player_x(team, p):
    return CELL_X0[team] + p * PLAYER_DX


def ink_crop(img, team, p, dy):
    x = player_x(team, p)
    a = np.asarray(img.crop((x + X0, Y0 + dy, x + X1, Y1 + dy))).astype(np.float32)
    w = a.min(-1)
    bg = np.median(w, axis=0, keepdims=True)
    return np.clip(w - bg, 0, None), a


def find_band(ink):
    """Rows of the digit band. Uses the strongest pixels (bold kills digit, or any digit) to place a 12-row
    window; returns (y0, ok)."""
    prof = ink.max(axis=1)
    best, by = -1, None
    for y in range(0, ink.shape[0] - DIGIT_H + 1):
        inside = prof[y:y + DIGIT_H].sum()
        if inside > best:
            best, by = inside, y
    return by


def runs(cols):
    out, start = [], None
    for i, v in enumerate(cols):
        if v and start is None:
            start = i
        if not v and start is not None:
            out.append((start, i)); start = None
    if start is not None:
        out.append((start, len(cols)))
    return out


def digit_patches(ink, y0, g0, g1, bold):
    """Digit patches of one group, left to right. Returns (patches, problem)."""
    band = ink[y0:y0 + DIGIT_H, g0:g1]
    peak = band.max()
    if peak < 15:
        return [], 'no text'
    th = 0.35 * peak
    m = band > th
    rs = runs(m.any(axis=0))
    # the slash between groups is faint: drop runs far below the group's peak
    rs = [r for r in rs if band[:, r[0]:r[1]].max() >= 0.6 * peak]
    if not rs:
        return [], 'no text'

    def height(a, b):
        rows = np.where(m[:, a:b].any(axis=1))[0]
        return rows[-1] - rows[0] + 1 if len(rows) else 0
    # a thin stroke can fade below the threshold inside one digit (the diagonal of a thin 4): a run that does
    # not reach full digit height is part of its neighbour when the gap is <= 2 columns
    merged = True
    while merged and len(rs) > 1:
        merged = False
        for i in range(len(rs) - 1):
            (a0, a1), (b0, b1) = rs[i], rs[i + 1]
            if b0 - a1 <= 2 and (height(a0, a1) < DIGIT_H - 3 or height(b0, b1) < DIGIT_H - 3):
                rs[i:i + 2] = [(a0, b1)]
                merged = True
                break
    maxw = 12 if bold else 11
    out = []
    for a, b in rs:
        if b - a > maxw:
            # touching digits: split at the weakest column away from the ends
            prof = band[:, a:b].sum(axis=0)
            mid = list(range(3, b - a - 3))
            if not mid:
                return [], 'wide blob'
            k = min(mid, key=lambda i: prof[i]) + a
            out += [(a, k), (k, b)]
        else:
            out.append((a, b))
    if len(out) > 2:
        return [], f'{len(out)} blobs'
    patches = []
    for a, b in out:
        if height(a, b) < DIGIT_H - 3:
            return [], 'short blob'
        p = band[:, a:b]
        box = np.zeros((DIGIT_H, BOX), np.float32)
        w = min(BOX, b - a)
        off = (BOX - w) // 2
        box[:, off:off + w] = p[:, :w]
        patches.append(box)
    return patches, None


def zn(v):
    v = v.ravel() - v.mean()
    return v / (np.linalg.norm(v) + 1e-6)


def load_protos(d=PROTO_DIR):
    if d in _PROTO:
        return _PROTO[d]
    P = {'bold': {}, 'thin': {}}
    if os.path.isdir(d):
        for f in os.listdir(d):
            if f.endswith('.png'):
                w, ch = f[:-4].split('_')
                P[w][ch] = np.asarray(Image.open(os.path.join(d, f)).convert('L')).astype(np.float32)
    _PROTO[d] = P
    return P


def classify(patch, protos):
    best = {}
    for ch, ref in protos.items():
        rv = zn(ref)
        s = -9
        for dx in (-1, 0, 1):
            q = np.roll(patch, dx, axis=1)
            s = max(s, float(zn(q) @ rv))
        best[ch] = s
    r = sorted(best.items(), key=lambda t: -t[1])
    return r[0][0], r[0][1], r[0][1] - (r[1][1] if len(r) > 1 else -1)


def read_kda(img, team, p, dy, protos=None):
    """Returns {'value': [k, d, a] or None, 'raw': 'k/d/a' with '?' for unread digits, 'score': worst digit
    score, 'margin': worst margin, 'problem': why unread}."""
    P = protos or load_protos()
    ink, _ = ink_crop(img, team, p, dy)
    y0 = find_band(ink)
    vals, raws, worst, wm, prob = [], [], 9.0, 9.0, None
    for gi, (g0, g1) in enumerate(GROUPS):
        bold = gi == 0
        patches, problem = digit_patches(ink, y0, g0, g1, bold)
        if problem:
            prob = prob or f'{"KDA"[gi]}: {problem}'
            raws.append('?'); vals.append(None); continue
        s = ''
        ok = True
        for pt in patches:
            ch, sc, mg = classify(pt, P['bold' if bold else 'thin'])
            worst = min(worst, sc); wm = min(wm, mg)
            if sc < MIN_SCORE or mg < MIN_MARGIN:
                ok = False
                prob = prob or f'{"KDA"[gi]}: digit {ch} score {sc:.2f} margin {mg:.2f}'
            s += ch
        raws.append(s)
        vals.append(int(s) if ok and s.isdigit() else None)
    value = vals if all(v is not None for v in vals) else None
    return {'value': value, 'raw': '/'.join(raws), 'score': round(worst, 3) if worst < 9 else None,
            'margin': round(wm, 3) if wm < 9 else None, 'problem': None if value else prob,
            'band_y': int(y0 + Y0 + dy), 'method': 'program:glyphs(kda v2)'}


# ---------------------------------------------------------------- prototypes from frames with known K/D/A
def truth_kda(record_path, assets):
    from live import score_reader as SR
    return SR.Record(record_path, assets)


def labelled_cells(record, readings_dir, screens_dir):
    """Yield (img, team, p, dy, (k, d, a), file) with None for a number the record does not pin down at the
    frame's clock (K, D exact unless they change within +-8 s; A only when a stats sample bracket is flat)."""
    from live import score_reader as SR
    R = record
    rds = [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(readings_dir, 'tab_*.json')))]
    rds = [d for d in rds if d.get('kind') == 'tab']
    T = SR.frame_clocks(rds)
    truth = SR.column_truth(rds, R)
    for d in rds:
        t = T[d['file']]
        img = Image.open(os.path.join(screens_dir, d['file'])).convert('RGB')
        for pl in d['players']:
            rp = R.by_hero[truth[(pl['team'], pl['index'])]]; slot = rp['player_slot']
            ks = {R.count_at(R.kill_t[slot], t + x) for x in range(-8, 9)}
            ds = {R.count_at(R.death_t[slot], t + x) for x in range(-8, 9)}
            lo, hi, pts = R.stat_bracket(rp, 'assists', t)
            yield (img, pl['team'], pl['index'], d['board_dy'],
                   (ks.pop() if len(ks) == 1 else None, ds.pop() if len(ds) == 1 else None, lo if lo == hi else None),
                   d['file'])


def build(out_dir, triples, assets):
    sums = {'bold': {}, 'thin': {}}
    used, skip = 0, {}
    for rec_path, rd, sd in triples:
        R = truth_kda(rec_path, assets)
        for img, team, p, dy, kda, f in labelled_cells(R, rd, sd):
            ink, _ = ink_crop(img, team, p, dy)
            y0 = find_band(ink)
            for gi, (g0, g1) in enumerate(GROUPS):
                if kda[gi] is None:
                    continue
                patches, problem = digit_patches(ink, y0, g0, g1, gi == 0)
                want = str(kda[gi])
                if problem or len(patches) != len(want):
                    k = problem or f'{len(patches)} patches for {want}'
                    skip.setdefault(k.split(':')[0], []).append(f'{f} {team}{p} {"KDA"[gi]}={want}')
                    continue
                used += 1
                w = 'bold' if gi == 0 else 'thin'
                for ch, pt in zip(want, patches):
                    pt = pt / (pt.max() + 1e-6)
                    s = sums[w].setdefault(ch, [np.zeros_like(pt), 0])
                    s[0] += pt; s[1] += 1
    os.makedirs(out_dir, exist_ok=True)
    for w in sums:
        for ch, (s, n) in sums[w].items():
            Image.fromarray(np.clip(s / n * 255, 0, 255).astype(np.uint8)).save(os.path.join(out_dir, f'{w}_{ch}.png'))
    print(f'groups used {used}; skipped: ' + '; '.join(f'{k} {len(v)} (e.g. {v[:3]})' for k, v in skip.items()))
    print('prototypes: ' + '; '.join(f'{w} ' + ' '.join(f'{ch}:{sums[w][ch][1]}' for ch in sorted(sums[w])) for w in sums))


def main():
    if sys.argv[1] == 'build':
        out = sys.argv[2]
        args = sys.argv[3:]
        triples = [tuple(args[i:i + 3]) for i in range(0, len(args), 3)]
        build(out, triples, os.path.join(os.path.dirname(HERE), 'data', 'api_assets'))
    elif sys.argv[1] == 'test':
        img = Image.open(sys.argv[2]).convert('RGB')
        dy = int(sys.argv[3])
        P = load_protos(sys.argv[4]) if len(sys.argv) > 4 else None
        for team in ('left', 'right'):
            for p in range(6):
                print(team, p, read_kda(img, team, p, dy, P))


if __name__ == '__main__':
    main()
