"""Score shop-frame readings against the deadlock-api match record (the shop counterpart of score_reader.py).

Usage:
    python -X utf8 -I live/score_shop.py RECORD.json SHOP_READINGS TAB_READINGS --hero Celeste
                                        [--build BUILD.json] [--detail] [--json OUT]

SHOP_READINGS holds read_frame.py JSONs of shop_*.png frames; TAB_READINGS holds the Tab readings of the same match
(only used to place shop frames in game time). Ground truth per shop frame at game time t:
  - t: the shop covers the game clock, so t = capture time minus the median (capture - clock) offset of the Tab
    frames whose clock was read (capture times are whole seconds; the offset spread is reported).
  - owned marks: the shop marks a tile OWNED when the item is held or an upgrade of it is held (seen on screen:
    every lane item, consumed components included, carries the mark late in both matches). Truth = items held at t
    (record: bought <= t, not sold, components consumed by a held upgrade) plus every component, recursively, of a
    held item. A tile whose truth changes within +-IN_FLUX s of t is not scored (purchase and capture both land on
    whole seconds).
  - HUD items (the 12 own slots bottom left): the held items at t, scored like the scoreboard items.
  - souls in hand: the record has no souls-in-hand series. Net worth is sampled every 3-5 minutes; between
    samples it is bracketed. Truth bracket = [net worth at the sample before t, net worth at the sample after t]
    minus the full cost of the items held at t (net worth counts held items at their full cost: checked below on
    the frames next to a sample). A read inside the bracket is "in bracket"; frames within NEAR_SAMPLE s of a sample
    are also compared to that sample's value alone.
  - build tiles not read: with --build (a deadlock-api build JSON), every item of the build that the frame did not
    read is counted per frame as unread.
"""
import argparse
import glob
import json
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score_reader as SR      # noqa: E402  (Record, frame_clocks, mmss)

IN_FLUX = 3
NEAR_SAMPLE = 20


def secs(hms):
    h, m, s = (int(x) for x in hms.split(':'))
    return h * 3600 + m * 60 + s


def clock_offset(tab_readings):
    offs = []
    for d in tab_readings:
        c = (d.get('clock') or {}).get('value')
        if d.get('kind') == 'tab' and c and d.get('captured'):
            mm, ss = c.split(':')
            offs.append(cap(d) - (int(mm) * 60 + int(ss)))
    offs.sort()
    if not offs:
        return None, []
    med = offs[len(offs) // 2]
    good = [o for o in offs if abs(o - med) <= 30]      # a misread clock (27:45 read as 23:45) is left out
    return med, good


def cap(d):
    # file write time (kept by read_frame when it agrees with the name) orders captures across midnight
    return d['captured_epoch'] if d.get('captured_epoch') is not None else secs(d['captured'])


def game_time(d, off):
    return cap(d) - off


class Truth(SR.Record):
    def comps_closure(self, name):
        out, todo = set(), [name]
        by_name = {i['name']: iid for iid, i in self.ITEMS.items() if i.get('type') == 'upgrade'}
        while todo:
            n = todo.pop()
            for c in self.COMP.get(by_name.get(n), []):
                cn = self.iname(c)
                if cn not in out:
                    out.add(cn)
                    todo.append(cn)
        return out

    def owned_or_upgraded(self, p, t):
        inv = set(self.inventory(p, t))
        out = set(inv)
        for n in inv:
            out |= self.comps_closure(n)
        return out

    def held_value(self, p, t):
        return sum(self.ITEMS[self.by_name_id[n]]['cost'] * k for n, k in self.inventory(p, t).items()
                   if n in self.by_name_id)

    def setup(self):
        self.by_name_id = {i['name']: iid for iid, i in self.ITEMS.items() if i.get('type') == 'upgrade'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('record')
    ap.add_argument('shop_readings')
    ap.add_argument('tab_readings')
    ap.add_argument('--hero', required=True)
    ap.add_argument('--assets', default=os.path.join(SR.ROOT, 'data', 'api_assets'))
    ap.add_argument('--build', help='deadlock-api build JSON: build items the frame did not read count as unread')
    ap.add_argument('--detail', action='store_true')
    ap.add_argument('--json')
    A = ap.parse_args()
    R = Truth(A.record, A.assets)
    R.setup()
    me = R.by_hero[A.hero]
    tabs = [SR.load(f) for f in glob.glob(os.path.join(A.tab_readings, 'tab_*.json'))]
    off, good = clock_offset(tabs)
    if off is None:
        sys.exit('no Tab reading with a clock: shop frames cannot be placed in game time')
    shops = [SR.load(f) for f in sorted(glob.glob(os.path.join(A.shop_readings, 'shop_*.json')))]
    shops.sort(key=lambda d: (d.get('captured_epoch') or 0, d.get('seq') or 0, d.get('file') or ''))   # capture order, also across midnight
    build_items = None
    if A.build:
        b = json.load(open(A.build, encoding='utf-8'))['hero_build']
        build_items = [R.iname(m['ability_id']) for c in b['details']['mod_categories'] for m in c['mods']]
    S = Counter()
    errs = defaultdict(list)
    rows = []
    samples = [(0, 0)] + [(s['time_stamp_s'], s['net_worth']) for s in me['stats']]
    for d in shops:
        if d.get('kind') != 'shop':
            S['frames.not_shop'] += 1
            continue
        S['frames.shop'] += 1
        t = game_time(d, off)
        truth = R.owned_or_upgraded(me, t)
        flux = (R.owned_or_upgraded(me, t - IN_FLUX) ^ R.owned_or_upgraded(me, t + IN_FLUX))
        sh = d.get('shop') or {}
        seen = set()
        for c in sh.get('categories') or []:
            for tl in c['tiles']:
                seen.add(tl['item'])
                if tl['item'] in flux:
                    S['owned.in_flux'] += 1
                    continue
                v = tl.get('owned_mark')
                tr = tl['item'] in truth
                if v is None:
                    S['owned.unread'] += 1
                elif v == tr:
                    S['owned.right_' + ('owned' if tr else 'not_owned')] += 1
                else:
                    S['owned.wrong_' + ('missed' if tr else 'false_mark')] += 1
                    errs['owned.wrong'].append(f"{d['file']} @{SR.mmss(t)}: {tl['item']} read "
                                               f"{'OWNED' if v else 'not owned'}, record {'owned/upgraded' if tr else 'not owned'}"
                                               f" (by {tl.get('owned_by')}, tick {tl.get('tick')}, stamp {tl.get('stamp')})")
        for u in sh.get('unconfirmed') or []:
            S['tiles.unconfirmed'] += 1
        if build_items is not None:
            miss = [x for x in build_items if x not in seen]
            S['tiles.build_total'] += len(build_items)
            S['tiles.build_read'] += len(build_items) - len(miss)
            S['tiles.build_unread'] += len(miss)
            extra = sorted(seen - set(build_items))
            if extra:
                S['tiles.not_in_build'] += len(extra)
                errs['tiles.not_in_build'].append(f"{d['file']}: {extra}")
        # HUD
        hud = d.get('hud') or {}
        hi = Counter((hud.get('items') or {}).get('value') or [])
        inv_now = R.inventory(me, t)
        stable = R.inventory(me, t - 6) & R.inventory(me, t + 6)
        maybe = R.inventory(me, t - 6) | R.inventory(me, t + 6) | inv_now
        S['hud.record'] += sum(stable.values())
        S['hud.right'] += sum((stable & hi).values())
        for x in (hi - maybe).elements():
            S['hud.wrong'] += 1
            errs['hud.wrong'].append(f"{d['file']} @{SR.mmss(t)}: read {x}, record {sorted(inv_now)}")
        for x in (stable - hi).elements():
            S['hud.missing'] += 1
            errs['hud.missing'].append(f"{d['file']} @{SR.mmss(t)}: {x}")
        # souls in hand
        sih = (hud.get('souls_in_hand') or {}).get('value')
        held = R.held_value(me, t)
        lo = hi_ = None
        for (t0, v0), (t1, v1) in zip(samples, samples[1:]):
            if t0 <= t <= t1:
                lo, hi_ = v0, v1
                near = min(((abs(t - t0), v0), (abs(t - t1), v1)))
                break
        else:
            near = None
        row = {'file': d['file'], 't': SR.mmss(t), 'souls_in_hand': sih, 'held_value': held,
               'bracket': [lo - held, hi_ - held] if lo is not None else None}
        if sih is None:
            S['souls.unread'] += 1
        elif lo is None:
            S['souls.unscored'] += 1
        else:
            S['souls.total'] += 1
            if lo - held - 100 <= sih <= hi_ - held + 100:
                S['souls.in_bracket'] += 1
            else:
                S['souls.out_of_bracket'] += 1
                errs['souls.out'].append(f"{d['file']} @{SR.mmss(t)}: read {sih}, bracket {lo - held}..{hi_ - held} "
                                         f"(net worth {lo}..{hi_} minus held {held}) raw {(hud.get('souls_in_hand') or {}).get('raw')!r}")
            if near and near[0] <= NEAR_SAMPLE:
                S['souls.near_sample'] += 1
                row['near_sample'] = {'dt': near[0], 'net_worth': near[1], 'expected': near[1] - held,
                                      'diff': sih - (near[1] - held)}
        rows.append(row)
    print(f"match {R.match_id}: {S['frames.shop']} shop frames ({S['frames.not_shop']} other shop_ captures); "
          f"game time = capture - {off} s (offsets of {len(good)} Tab frames within "
          f"{min(good) - off:+d}..{max(good) - off:+d} s of the median)")
    tot = sum(v for k, v in S.items() if k.startswith('owned.') and k != 'owned.in_flux')
    print(f"owned marks: {tot} tiles scored; right {S['owned.right_owned']} owned + {S['owned.right_not_owned']} not "
          f"owned; WRONG: {S['owned.wrong_false_mark']} marked but not owned, {S['owned.wrong_missed']} owned but not "
          f"marked; unread {S['owned.unread']}; in flux (not scored) {S['owned.in_flux']}")
    if build_items is not None:
        print(f"build tiles: {S['tiles.build_read']} of {S['tiles.build_total']} read on the lattice "
              f"({S['tiles.build_unread']} not read this frame); names not in the build {S['tiles.not_in_build']}; "
              f"single-tile reads held back as unconfirmed {S['tiles.unconfirmed']}")
    print(f"HUD items: record {S['hud.record']} (stable +-6 s); right {S['hud.right']}; wrong {S['hud.wrong']}; "
          f"missing {S['hud.missing']}")
    print(f"souls in hand: read {S['souls.total'] + S['souls.unscored']} of {S['frames.shop']}; inside the net-worth "
          f"bracket {S['souls.in_bracket']}, outside {S['souls.out_of_bracket']}; unread {S['souls.unread']}")
    for r in rows:
        if r.get('near_sample'):
            n = r['near_sample']
            print(f"  near a sample: {r['file']} @{r['t']}: read {r['souls_in_hand']}, net worth {n['net_worth']} "
                  f"({n['dt']} s away) - held {r['held_value']} = {n['expected']} (diff {n['diff']:+d})")
    if A.detail:
        for k, v in errs.items():
            print(f'\n## {k} ({len(v)})')
            for x in v:
                print('  ' + x)
        print('\n## per frame')
        for r in rows:
            print(f"  {r['file']} @{r['t']}: souls in hand {r['souls_in_hand']}, bracket {r['bracket']}")
    if A.json:
        json.dump({'counts': S, 'errors': errs, 'rows': rows, 'offset': off}, open(A.json, 'w', encoding='utf-8'),
                  indent=1)


if __name__ == '__main__':
    main()
