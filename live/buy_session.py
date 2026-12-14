"""One command for a new match's saved frames: read everything, build the match memory, list the shop moments,
write a buy request for each chosen shop frame. Reading saved screenshots only; no model call, no network.

    python -X utf8 -I live/buy_session.py FRAMES_DIR --hero Celeste                 # read + list the shop moments
    python -X utf8 -I live/buy_session.py FRAMES_DIR --hero Celeste --write shop_203924_048 shop_204709_063
    python -X utf8 -I live/buy_session.py FRAMES_DIR --hero Celeste --write all

Readings go to FRAMES_DIR/buy_readings (Tab) and FRAMES_DIR/buy_readings/shop (shop); frames already read are
reused (--reread to read them again). Requests go to --out (default FRAMES_DIR/buy_requests), one .txt per frame,
the same text as `coach_live.py --buy-request`. Keep FRAMES_DIR under data/ (gitignored).
"""
import argparse
import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def read_all(frames_dir, readings, icons, reread=False):
    import read_frame as RF
    import read_scoreboard as SB
    import read_digits as DG
    refs = None
    shop_dir = os.path.join(readings, 'shop')
    os.makedirs(shop_dir, exist_ok=True)
    n = 0
    t0 = time.perf_counter()
    for f in sorted(glob.glob(os.path.join(frames_dir, 'tab_*.png')) + glob.glob(os.path.join(frames_dir, 'shop_*.png'))):
        name = os.path.basename(f)
        out = os.path.join(shop_dir if name.startswith('shop_') else readings, name[:-4] + '.json')
        if os.path.exists(out) and not reread:
            continue
        if refs is None:
            items, heroes = SB.load_refs(icons)
            SB.prep_ref_features(items)
            refs = (items, heroes, [h['name'] for h in heroes], sorted({i['name'] for i in items}),
                    DG.load_templates(), {})
        rec = RF.read_frame(f, icons, *refs)
        with open(out, 'w', encoding='utf-8') as fh:
            json.dump(rec, fh, ensure_ascii=False, indent=1)
        n += 1
    return n, time.perf_counter() - t0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('frames')
    ap.add_argument('--hero', required=True)
    ap.add_argument('--readings', help='default FRAMES_DIR/buy_readings')
    ap.add_argument('--icons', default=os.path.join(ROOT, 'data', 'icons'))
    ap.add_argument('--write', nargs='*', default=None, help="shop frame names (with or without .png), or 'all'")
    ap.add_argument('--out', help='default FRAMES_DIR/buy_requests')
    ap.add_argument('--reread', action='store_true')
    ap.add_argument('--tool-rounds', type=int, default=2)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    frames = os.path.abspath(a.frames)
    readings = os.path.abspath(a.readings or os.path.join(frames, 'buy_readings'))
    os.makedirs(readings, exist_ok=True)
    n, s = read_all(frames, readings, a.icons, a.reread)
    print(f'read {n} new frame(s) in {s:.0f} s into {readings}')
    import coach_live as CL
    import buy_memory as BMM
    shops = sorted(glob.glob(os.path.join(frames, 'shop_*.png')))
    if not shops:
        print('no shop frames')
        return
    print('shop moments (shop open; game time from the clock model; souls in hand from the HUD):')
    moments = []
    for rec, st in CL.offline_memory(shops[-1], a.hero, readings, None, a.icons):
        t, n = BMM.game_time(st, rec.get('captured'))
        souls = ((rec.get('hud') or {}).get('souls_in_hand') or {}).get('value')
        deaths = BMM.B(st)['deaths'].get('count')
        moments.append(rec['file'])
        print(f"  {rec['file']}  {BMM.mmss(t):>6}  souls {souls if souls is not None else 'not read':>8}  "
              f"deaths so far {deaths if deaths is not None else '?'}")
    if a.write is None:
        return
    want = moments if a.write == ['all'] else [w if w.endswith('.png') else w + '.png' for w in a.write]
    out = os.path.abspath(a.out or os.path.join(frames, 'buy_requests'))
    os.makedirs(out, exist_ok=True)
    for w in want:
        if w not in moments:
            print(f'  {w}: not a shop moment (shop not open), skipped')
            continue
        args = argparse.Namespace(buy_request=os.path.join(frames, w), hero=a.hero, history=readings, icons=a.icons,
                                  tool_rounds=a.tool_rounds, model=CL.DEFAULT_MODEL, think=False, cache_ttl='1h',
                                  print_request=False, items='index')
        p = os.path.join(out, w[:-4] + '.txt')
        old = sys.stdout
        with open(p, 'w', encoding='utf-8') as fh:
            sys.stdout = fh
            try:
                CL.print_buy_request(args)
            finally:
                sys.stdout = old
        print(f'  wrote {p} ({os.path.getsize(p):,} bytes)')


if __name__ == '__main__':
    main()
