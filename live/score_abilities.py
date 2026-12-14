"""Score ability tiers read from Tab frames (scoreboard bars for all 12 players, the own upgrade panel) against
a deadlock-api match record.

    python -X utf8 -I live/score_abilities.py RECORD.json FRAMES_DIR READINGS_DIR --hero Celeste [--detail]

READINGS_DIR holds the Tab readings of FRAMES_DIR (for board_dy, the player columns and the clock). Truth at a
frame: entries of that ability in the player's record item list up to the frame's game time (+-3 s not scored):
tier = entries - 1. Game time = capture time - the median (capture - clock) over the Tab readings.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

if __name__ == '__main__' and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
from live import read_abilities as RA  # noqa: E402
from live import score_reader as SR    # noqa: E402
from live import score_shop as SS      # noqa: E402
from game.errors import exits_on_input_error  # noqa: E402
from game import catalog  # noqa: E402


def ability_ids(assets):
    cat = catalog.get(api_dir=assets)
    heroes, items = cat.api_heroes, cat.api_items
    by_class = {i['class_name']: i for i in items if i.get('type') == 'ability'}
    out = {}
    for h in heroes:
        sig = [(h.get('items') or {}).get(f'signature{k}') for k in range(1, 5)]
        out[h['name']] = [by_class[c]['id'] if c in by_class else None for c in sig]
        out[h['name'] + '#names'] = [by_class[c]['name'] if c in by_class else None for c in sig]
    return out


def truth(player, ids, t, slack=3):
    """[(tier or None if in flux, unlocked)] per ability at game time t."""
    res = []
    for aid in ids:
        ts = sorted(i['game_time_s'] for i in player['items'] if i['item_id'] == aid)
        n_lo = sum(1 for x in ts if x <= t - slack)
        n_hi = sum(1 for x in ts if x <= t + slack)
        res.append((max(n_lo - 1, 0) if n_lo == n_hi else None, n_lo >= 1 if n_lo == n_hi else None))
    return res


@exits_on_input_error
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('record')
    ap.add_argument('frames')
    ap.add_argument('readings')
    ap.add_argument('--hero', required=True)
    ap.add_argument('--assets', default=os.path.join(ROOT, 'data', 'api_assets'))
    ap.add_argument('--detail', action='store_true')
    a = ap.parse_args()
    R = SR.Record(a.record, a.assets)
    ids = ability_ids(a.assets)
    tabs = [SR.load(f) for f in sorted(glob.glob(os.path.join(a.readings, 'tab_*.json')))]
    tabs.sort(key=lambda d: (d.get('captured_epoch') or 0, d.get('seq') or 0, d.get('file') or ''))   # capture order, also across midnight
    tabs = [d for d in tabs if d.get('kind') == 'tab' and d.get('layout', 'normal') == 'normal']
    off, _ = SS.clock_offset(tabs)
    c = {'board': [0, 0, 0, 0], 'panel': [0, 0, 0, 0], 'unlock': [0, 0, 0]}   # right, wrong, unread, flux
    errs = []
    col_hero = SR.column_truth(tabs, R)            # (team, index) -> hero, settled over all frames + the record
    for d in tabs:
        t = SS.game_time(d, off)
        img = np.asarray(Image.open(os.path.join(a.frames, d['file'])).convert('RGB'))
        dy = d.get('board_dy') or 0
        reads = RA.board(img, dy, d['players'])
        for p in d['players']:
            key = (p['team'], p['index'])
            hero = (col_hero or {}).get(key) or (p.get('hero') or {}).get('value')
            pl = R.by_hero.get(hero)
            if not pl or hero not in ids:
                continue
            tr = truth(pl, ids[hero], t)
            for k, (rd, (tt, _)) in enumerate(zip(reads[key], tr)):
                if tt is None:
                    c['board'][3] += 1
                elif rd is None:
                    c['board'][2] += 1
                elif rd == tt:
                    c['board'][0] += 1
                else:
                    c['board'][1] += 1
                    errs.append(f"board {d['file']} @{t // 60}:{t % 60:02d} {hero} {ids[hero + '#names'][k]}: read T{rd}, record T{tt}")
        own = RA.own_panel(img)
        pl = R.by_hero.get(a.hero)
        tr = truth(pl, ids[a.hero], t)
        for k, (tt, un) in enumerate(tr):
            rd = own['tiers'][k] if own else None
            ru = own['unlocked'][k] if own else None
            if tt is None:
                c['panel'][3] += 1
            elif rd is None:
                c['panel'][2] += 1
            elif rd == tt:
                c['panel'][0] += 1
            else:
                c['panel'][1] += 1
                errs.append(f"panel {d['file']} @{t // 60}:{t % 60:02d} {ids[a.hero + '#names'][k]}: read T{rd}, record T{tt}")
            if un is not None:
                if ru is None:
                    c['unlock'][2] += 1
                elif ru == un:
                    c['unlock'][0] += 1
                else:
                    c['unlock'][1] += 1
                    errs.append(f"unlock {d['file']} @{t // 60}:{t % 60:02d} {ids[a.hero + '#names'][k]}: read {ru}, record {un}")
    print(f"{os.path.basename(a.record)}: {len(tabs)} Tab frames")
    print(f"board bars (12 players x 4 abilities): right {c['board'][0]}, wrong {c['board'][1]}, unread {c['board'][2]}, "
          f"in flux {c['board'][3]}")
    print(f"own panel tiers ({a.hero}): right {c['panel'][0]}, wrong {c['panel'][1]}, unread {c['panel'][2]}, in flux {c['panel'][3]}")
    print(f"own panel unlocked: right {c['unlock'][0]}, wrong {c['unlock'][1]}, unread {c['unlock'][2]}")
    if a.detail:
        print('\n'.join(errs))


if __name__ == '__main__':
    main()
