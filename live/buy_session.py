"""One command for a new match's saved frames: read everything, build the match memory, list the shop moments,
write a buy request for each chosen shop frame. Reading saved screenshots only; no model call, no network.

    python -X utf8 -I live/buy_session.py FRAMES_DIR                                  # read + list the shop moments
    python -X utf8 -I live/buy_session.py FRAMES_DIR --write shop_203924_048 shop_204709_063
    python -X utf8 -I live/buy_session.py data/screens/match3 --readonly \
        --readings data/screens/match3_out/readings --out data/screens/match3_out/requests --write all

The local player is read from the screen (own HUD items and upgrade panel against the board columns); --hero
overrides it. A folder can hold several matches (split on a clock reset, a roster change or a 1 h gap); each is
listed with its own memory. Frames are taken in capture order (file time with the date, then the sequence
number), so a capture across midnight works. Safe to re-run while the capture is still writing: frames already
read are reused, frames younger than 3 s are left for the next run, --readonly refuses to write inside FRAMES_DIR.
Readings go to --readings (default FRAMES_DIR/buy_readings, shop frames in its shop/ subfolder); requests go to
--out (default FRAMES_DIR/buy_requests), one .txt per frame (the same text as `coach_live.py --buy-request`) and its
Snapshot beside it (<frame>.snapshot.json). --with / --without / --list-sections as in coach_live.py.
Keep everything under data/ (gitignored).
"""
import argparse
import glob
import json
import os
import sys
import time

if __name__ == '__main__' and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from game.errors import InputError, exits_on_input_error  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def read_all(frames_dir, readings, icons, reread=False):
    from live import read_frame as RF
    from live import read_scoreboard as SB
    from live import read_digits as DG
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
        if time.time() - os.path.getmtime(f) < 3:
            continue                     # still being written by the capture: picked up on the next run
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


@exits_on_input_error
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('frames')
    ap.add_argument('--hero', default=None, help='override; default: the local player read from the screen')
    ap.add_argument('--readings', help='default FRAMES_DIR/buy_readings')
    ap.add_argument('--icons', default=os.path.join(ROOT, 'data', 'icons'))
    ap.add_argument('--write', nargs='*', default=None, help="shop frame names (with or without .png), or 'all'")
    ap.add_argument('--out', help='default FRAMES_DIR/buy_requests')
    ap.add_argument('--reread', action='store_true')
    ap.add_argument('--readonly', action='store_true', help='refuse to write anything inside FRAMES_DIR (a live capture folder)')
    ap.add_argument('--tool-rounds', type=int, default=2)
    from coach import request as RQ
    from coach import sections as SEC
    RQ.add_arguments(ap)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    if a.list_sections:
        print(SEC.list_sections())
        return
    try:
        SEC.mode_sections('live_buy', a.with_, a.without)
    except KeyError as e:
        raise SystemExit(str(e))
    frames = os.path.abspath(a.frames)
    readings = os.path.abspath(a.readings or os.path.join(frames, 'buy_readings'))
    if os.path.commonpath([readings, frames]) == frames and a.readonly:
        raise SystemExit('--readonly: put --readings (and --out) outside FRAMES_DIR')
    os.makedirs(readings, exist_ok=True)
    n, s = read_all(frames, readings, a.icons, a.reread)
    print(f'read {n} new frame(s) in {s:.0f} s into {readings}')
    from live import coach_live as CL
    from live import buy_memory as BMM
    shops = sorted(glob.glob(os.path.join(frames, 'shop_*.png')))
    if not shops:
        print('no shop frames')
        return
    print('shop moments (shop open; game time from the clock model; souls in hand from the HUD):')
    moments = []
    cur, k = None, 0
    for rec, st in CL.offline_memory(shops[0], a.hero, readings, None, a.icons, upto=False):
        if st is not cur:
            cur, k = st, k + 1
            print(f"match {k} in this folder (match id {st.get('match_id') or 'not settled yet'}):")
        t, n = BMM.game_time(st, rec)
        souls = ((rec.get('hud') or {}).get('souls_in_hand') or {}).get('value')
        deaths = BMM.B(st)['deaths'].get('count')
        moments.append(rec['file'])
        print(f"  {rec['file']}  {BMM.mmss(t):>6}  souls {souls if souls is not None else 'not read':>8}  "
              f"deaths so far {deaths if deaths is not None else '?':>2}  local {BMM.B(st).get('hero_used') or '?'}")
    if cur is not None:
        print(BMM.local_line(cur, a.hero))
        print(f"match id settled: {cur.get('match_id') or 'no'}; votes {cur.get('match_id_votes')}")
    if a.write is None:
        return
    want = moments if a.write == ['all'] else [w if w.endswith('.png') else w + '.png' for w in a.write]
    out = os.path.abspath(a.out or os.path.join(frames, 'buy_requests'))
    if a.readonly and os.path.commonpath([out, frames]) == frames:
        raise SystemExit('--readonly: put --out outside FRAMES_DIR')
    os.makedirs(out, exist_ok=True)
    for w in want:
        if w not in moments:
            print(f'  {w}: not a shop moment (shop not open), skipped')
            continue
        args = argparse.Namespace(buy_request=os.path.join(frames, w), hero=a.hero, history=readings, icons=a.icons,
                                  tool_rounds=a.tool_rounds, model=CL.DEFAULT_MODEL, think=False, cache_ttl='1h',
                                  print_request=False, with_=a.with_, without=a.without)
        p = os.path.join(out, w[:-4] + '.txt')
        old = sys.stdout
        with open(p, 'w', encoding='utf-8') as fh:
            sys.stdout = fh
            try:
                CL.print_buy_request(args, out)
                ok = None
            except (SystemExit, InputError) as e:      # e.g. the local player not known yet at this moment
                ok = str(e)
            finally:
                sys.stdout = old
        if ok:
            os.remove(p)
            if os.path.exists(p[:-4] + '.snapshot.json'):
                os.remove(p[:-4] + '.snapshot.json')
            print(f'  {w}: skipped ({ok})')
            continue
        print(f'  wrote {p} ({os.path.getsize(p):,} bytes)')


if __name__ == '__main__':
    main()
