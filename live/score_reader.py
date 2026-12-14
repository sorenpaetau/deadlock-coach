"""Score screen readings of one match against the deadlock-api match record, field by field.

Usage:
    python -X utf8 -I live/score_reader.py RECORD.json READINGS_DIR --hero Celeste [--memory] [--json OUT]
                                          [--detail]

READINGS_DIR holds read_frame.py JSONs (tab_*.json). Only frames of kind 'tab' are scored.
Ground truth, per frame clock t (the clock read on the frame; replaced by capture time minus the median
offset when they disagree by > 30 s, as in data_tools/match_facts.py):
  - items: the record's inventory (bought <= t, not sold, components consumed by an owned upgrade). An item
    that changes within +-6 s of t is "in flux" and not counted either way (the board and the clock are both
    whole seconds and the purchase can land between them).
  - K and D: exact, from every player's death_details (killer_player_slot, game_time_s). A value equal to the
    count at any time within +-4 s of t is right.
  - A: only bracketed by the 3-minute stats samples (assists before / after t). Outside the bracket = wrong.
  - souls: the board shows net worth rounded (nearest 1k from 10k, 0.1k below). Right if inside the bracket
    of the rounded net worth at the stats samples before and after t (+-1 rounding step), else wrong.
  - hero: per column. Board columns are ordered by lane (6, 4, 1) but not by player slot, so the column ->
    hero map is the per-column majority of the name text over in-game frames, checked against the record's
    team and lane (the script stops if the majority breaks either).
  - match id: the record's match id.
Unread = the reader gave no value (value None). With --memory, values carried from the per-match memory
(fields named 'carried' / method 'memory') are scored as a separate column; without it only this frame's own
reading counts.
"""
import argparse
import glob
import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def mmss(t):
    t = int(round(t))
    return f'{t // 60}:{t % 60:02d}'


class Record:
    def __init__(self, path, assets):
        raw = load(path)
        self.M = raw['match_info']
        self.match_id = str(self.M['match_id'])
        H = {int(h['id']): h['name'] for h in load(os.path.join(assets, 'heroes.json'))}
        self.ITEMS = {int(i['id']): i for i in load(os.path.join(assets, 'items.json'))}
        by_class = {i['class_name']: i for i in self.ITEMS.values()}
        self.COMP = {iid: [int(by_class[c]['id']) for c in (i.get('component_items') or []) if c in by_class]
                     for iid, i in self.ITEMS.items()}
        self.players = sorted(self.M['players'], key=lambda p: (p['team'], p['player_slot']))
        self.hero = {p['player_slot']: H.get(p['hero_id'], f"hero{p['hero_id']}") for p in self.players}
        self.by_hero = {self.hero[p['player_slot']]: p for p in self.players}
        # kill and death times, exact
        self.kill_t = defaultdict(list)
        self.death_t = defaultdict(list)
        for p in self.players:
            for d in p.get('death_details') or []:
                self.death_t[p['player_slot']].append(d['game_time_s'])
                if d.get('killer_player_slot') in self.hero:
                    self.kill_t[d['killer_player_slot']].append(d['game_time_s'])

    def iname(self, iid):
        return self.ITEMS.get(iid, {}).get('name', f'id{iid}')

    def inventory(self, p, t):
        shop = [b for b in sorted(p.get('items') or [], key=lambda x: x['game_time_s'])
                if self.ITEMS.get(b['item_id'], {}).get('type') == 'upgrade']
        owned = [b['item_id'] for b in shop if b['game_time_s'] <= t
                 and not (b['sold_time_s'] and b['sold_time_s'] <= t)]
        consumed = set()
        for i in owned:
            consumed.update(self.COMP.get(i, []))
        return Counter(self.iname(i) for i in owned if i not in consumed)

    def count_at(self, times, t):
        return sum(1 for x in times if x <= t)

    def stat_bracket(self, p, key, t):
        pts = [(0, 0)] + [(s['time_stamp_s'], s.get(key, 0) or 0) for s in p.get('stats') or []]
        lo = hi = None
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            if t0 <= t <= t1:
                lo, hi = v0, v1
                break
        if lo is None:
            lo = hi = pts[-1][1]
        return lo, hi, pts


def board_round(v):
    if v >= 10000:
        return int(round(v / 1000.0)) * 1000, 1000
    return int(round(v / 100.0)) * 100, 100


def frame_clocks(readings):
    def secs(hms):
        h, m, s = (int(x) for x in hms.split(':'))
        return h * 3600 + m * 60 + s
    def capd(d):          # file write time orders captures across midnight (read_frame keeps it)
        return d['captured_epoch'] if d.get('captured_epoch') is not None else secs(d['captured'])
    raw = []
    for d in readings:
        c = (d.get('clock') or {}).get('value')
        if c:
            mm, ss = c.split(':')
            raw.append((int(mm) * 60 + int(ss), capd(d)))
    offs = sorted(cap - t for t, cap in raw)
    off = offs[len(offs) // 2] if offs else 0
    out = {}
    for d in readings:
        cap = capd(d)
        c = (d.get('clock') or {}).get('value')
        t = None
        if c:
            mm, ss = c.split(':')
            t = int(mm) * 60 + int(ss)
        if t is None or abs((cap - off) - t) > 30:
            t = cap - off
        out[d['file']] = t
    return out


def column_truth(readings, R):
    """Column -> hero: majority of the name-text reads over in-game frames (portrait guesses and values carried
    from memory do not vote), checked against the record: each side holds one team's six heroes, in lane order
    6, 4, 1. Exits when the check fails."""
    votes = defaultdict(Counter)
    for d in readings:
        for p in d['players']:
            h = p['hero']
            m = str(h.get('method', ''))
            v = h.get('frame_value', h.get('value')) if m.startswith('memory') else h.get('value')
            if m.startswith('memory'):
                m = str(h.get('frame_method', ''))
            if v and not m.startswith('program:icon') and m:
                votes[(p['team'], p['index'])][v] += 1
    GT = {k: v.most_common(1)[0][0] for k, v in votes.items()}
    lane_order = {6: 0, 4: 1, 1: 2}
    for side in ('left', 'right'):
        heroes = [GT.get((side, i)) for i in range(6)]
        teams = {R.by_hero[h]['team'] for h in heroes if h in R.by_hero}
        if len(teams) != 1:
            sys.exit(f'column ground truth: {side} side mixes teams: {heroes}')
        team = teams.pop()
        rec = sorted([p for p in R.players if p['team'] == team], key=lambda p: lane_order.get(p['assigned_lane'], 9))
        recl = [p['assigned_lane'] for p in rec]
        got = [R.by_hero[h]['assigned_lane'] if h in R.by_hero else None for h in heroes]
        if sorted(h for h in heroes if h) != sorted(R.hero[p['player_slot']] for p in rec) or got != recl:
            sys.exit(f'column ground truth fails the record check on the {side} team: {heroes} lanes {got} vs {recl}')
    return GT


def kda_value(p, memory):
    v = (p.get('kda') or {}).get('value')
    if v is None and memory:
        return None, False      # K/D/A changes during a match: memory never fills it
    return v, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('record')
    ap.add_argument('readings')
    ap.add_argument('--hero', required=True, help='local hero (its team is the left board team)')
    ap.add_argument('--assets', default=os.path.join(ROOT, 'data', 'api_assets'))
    ap.add_argument('--memory', action='store_true', help='also score values carried from the match memory')
    ap.add_argument('--json')
    ap.add_argument('--detail', action='store_true', help='print every error')
    A = ap.parse_args()
    R = Record(A.record, A.assets)
    readings = [load(f) for f in sorted(glob.glob(os.path.join(A.readings, 'tab_*.json')))]
    readings.sort(key=lambda d: (d.get('captured_epoch') or 0, d.get('seq') or 0, d.get('file') or ''))   # capture order, also across midnight
    readings = [d for d in readings if d.get('kind') == 'tab']
    T = frame_clocks(readings)

    GT = column_truth(readings, R)

    S = Counter()
    errs = defaultdict(list)
    per_frame = []
    for d in readings:
        t = T[d['file']]
        f = Counter()
        # match id
        mid = (d.get('match_id') or {}).get('value')
        mid_c = (d.get('match_id') or {}).get('carried')
        for mode in ('single', 'memory'):
            v = mid if mode == 'single' else (mid_c or mid)
            if mode == 'memory' and not A.memory:
                continue
            S[f'{mode}.match_id.total'] += 1
            if v is None:
                S[f'{mode}.match_id.unread'] += 1
            elif v != R.match_id:
                S[f'{mode}.match_id.wrong'] += 1
                errs[f'{mode}.match_id'].append(f"{d['file']}: {v}")
        for p in d['players']:
            key = (p['team'], p['index'])
            truth = GT[key]
            rp = R.by_hero[truth]
            slot = rp['player_slot']
            h = p['hero']
            single_h = h['value'] if not str(h.get('method', '')).startswith('memory') else h.get('frame_value')
            if str(h.get('method', '')).startswith('program:icon'):
                single_h_src = 'portrait'
            else:
                single_h_src = 'text'
            for mode in ('single', 'memory'):
                if mode == 'memory' and not A.memory:
                    continue
                v = single_h if mode == 'single' else h['value']
                S[f'{mode}.hero.total'] += 1
                # the reader's own answer: a portrait-only guess is a guess, it is marked '?' downstream;
                # we count it as unread when it is right and as wrong when it is wrong (it was shown)
                if v is None:
                    S[f'{mode}.hero.unread'] += 1
                elif v != truth:
                    S[f'{mode}.hero.wrong'] += 1
                    errs[f'{mode}.hero'].append(f"{d['file']} {key}: {v} ({single_h_src if mode == 'single' else h.get('method')}) truth {truth}")
                elif mode == 'single' and single_h_src == 'portrait':
                    S[f'{mode}.hero.portrait_only_right'] += 1
            # K/D/A
            kd = p.get('kda') or {}
            kv = kd.get('value')
            S['kda.total'] += 1

            def kda_ok(v):
                k_ok = any(v[0] == R.count_at(R.kill_t[slot], t + dt) for dt in range(-4, 5))
                d_ok = any(v[1] == R.count_at(R.death_t[slot], t + dt) for dt in range(-4, 5))
                lo, hi, _ = R.stat_bracket(rp, 'assists', t)
                return k_ok and d_ok and lo <= v[2] <= hi
            if A.memory:
                if kd.get('suspect'):
                    S['memory.kda.suspect_' + ('right' if kda_ok(kd['frame_value']) else 'wrong')] += 1
                if kv is None and kd.get('carried'):
                    S['memory.kda.carried_' + ('right_now' if kda_ok(kd['carried']) else 'stale')] += 1
                elif kv is None:
                    S['memory.kda.unread'] += 1
                sc = (p.get('souls') or {})
                if sc.get('value') is None and sc.get('carried') is not None:
                    S['memory.souls.carried'] += 1
                if sc.get('suspect'):
                    S['memory.souls.suspect'] += 1
            if kv is None:
                S['kda.unread'] += 1
                errs['kda.unread'].append(f"{d['file']} {key} {truth}: raw {(p.get('kda') or {}).get('raw')!r} score {(p.get('kda') or {}).get('score')}")
            else:
                k_ok = any(kv[0] == R.count_at(R.kill_t[slot], t + dt) for dt in range(-4, 5))
                d_ok = any(kv[1] == R.count_at(R.death_t[slot], t + dt) for dt in range(-4, 5))
                lo, hi, _ = R.stat_bracket(rp, 'assists', t)
                a_ok = lo <= kv[2] <= hi
                if not (k_ok and d_ok and a_ok):
                    S['kda.wrong'] += 1
                    errs['kda.wrong'].append(
                        f"{d['file']} {key} {truth}: read {kv} truth K{R.count_at(R.kill_t[slot], t)} "
                        f"D{R.count_at(R.death_t[slot], t)} A{lo}-{hi} raw {(p.get('kda') or {}).get('raw')!r}")
            # souls
            sv = (p.get('souls') or {}).get('value')
            S['souls.total'] += 1
            if sv is None:
                S['souls.unread'] += 1
            else:
                lo, hi, pts = R.stat_bracket(rp, 'net_worth', t)
                if t < pts[1][0]:
                    S['souls.unscored_early'] += 1
                else:
                    a, sa = board_round(min(lo, hi))
                    b, sb = board_round(max(lo, hi))
                    if a - sa <= sv <= b + sb:
                        S['souls.right'] += 1
                    else:
                        S['souls.wrong'] += 1
                        errs['souls.wrong'].append(f"{d['file']} {key} {truth}: read {sv} bracket {lo}-{hi} raw {(p.get('souls') or {}).get('raw')!r}")
            # items
            it = p.get('items') or {}
            seen = Counter(x for x in (it.get('value') or []) if x and x != '?hidden')
            low = Counter(x for x in (it.get('low_confidence') or []) if x)
            carried = Counter(c['item'] for c in (it.get('carried') or []))
            covered = int(it.get('covered_cells') or 0) > 0 or bool(it.get('incomplete'))
            inv_now = R.inventory(rp, t)
            stable = R.inventory(rp, t - 6) & R.inventory(rp, t + 6)    # owned across the whole window
            maybe = R.inventory(rp, t - 6) | R.inventory(rp, t + 6) | inv_now
            conf = seen - low
            for x in (conf - maybe).elements():
                S['items.wrong'] += 1
                errs['items.wrong'].append(f"{d['file']} {key} {truth} @{mmss(t)}: read {x}, record {sorted(inv_now)}")
            for x in ((seen & low) - maybe).elements():
                S['items.lowconf_wrong'] += 1
                errs['items.lowconf_wrong'].append(f"{d['file']} {key} {truth}: {x}")
            S['items.lowconf_right'] += sum(((seen & low) & maybe).values())
            S['items.record'] += sum(stable.values())
            miss = stable - seen
            S['items.read_right'] += sum((stable & conf).values())
            for x in miss.elements():
                if covered:
                    S['items.missing_flagged'] += 1
                else:
                    S['items.missing_silent'] += 1
                    errs['items.missing_silent'].append(f"{d['file']} {key} {truth} @{mmss(t)}: {x}")
            if A.memory:
                for x in (carried - maybe).elements():
                    S['memory.items.carried_wrong'] += 1
                    errs['memory.items.carried_wrong'].append(f"{d['file']} {key} {truth}: carried {x}")
                S['memory.items.carried_right'] += sum((carried & maybe).values())
                still = miss - carried
                S['memory.items.missing'] += sum(still.values())
        per_frame.append((d['file'], mmss(t)))

    def pct(a, b):
        return f'{a}/{b}'
    print(f"match {R.match_id}: {len(readings)} tab frames, {len(GT)} columns")
    print('column truth: ' + ', '.join(f'{k[0]}{k[1]}={v}' for k, v in sorted(GT.items())))
    print(f"items: record items (stable +-6 s) {S['items.record']}; read right (confident) {S['items.read_right']}; "
          f"confident wrong {S['items.wrong']}; low-confidence right {S['items.lowconf_right']} / wrong "
          f"{S['items.lowconf_wrong']}; missing silent {S['items.missing_silent']}, missing on a player flagged "
          f"covered/incomplete {S['items.missing_flagged']}")
    if A.memory:
        print(f"  with memory: carried right {S['memory.items.carried_right']}, carried wrong "
              f"{S['memory.items.carried_wrong']}, still missing {S['memory.items.missing']}")
    print(f"K/D/A: {S['kda.total']} cells, wrong {S['kda.wrong']}, unread {S['kda.unread']}")
    if A.memory:
        print(f"  with memory: unread with nothing carried {S['memory.kda.unread']}; carried and still right "
              f"{S['memory.kda.carried_right_now']}; carried and out of date {S['memory.kda.carried_stale']}; "
              f"reads set aside as going down: wrong {S['memory.kda.suspect_wrong']}, right {S['memory.kda.suspect_right']}")
        print(f"  souls with memory: carried {S['memory.souls.carried']}, reads set aside {S['memory.souls.suspect']}")
    for mode in ('single', 'memory'):
        if mode == 'memory' and not A.memory:
            continue
        print(f"hero ({mode}): {S[f'{mode}.hero.total']} cells, wrong {S[f'{mode}.hero.wrong']}, unread "
              f"{S[f'{mode}.hero.unread']}" + (f", portrait-only but right {S['single.hero.portrait_only_right']}" if mode == 'single' else ''))
        print(f"match id ({mode}): {S[f'{mode}.match_id.total']} frames, wrong {S[f'{mode}.match_id.wrong']}, "
              f"unread {S[f'{mode}.match_id.unread']}")
    print(f"souls: {S['souls.total']} cells, right {S['souls.right']}, wrong {S['souls.wrong']}, unread "
          f"{S['souls.unread']}, before first sample (not scored) {S['souls.unscored_early']}")
    if A.detail:
        for k, v in errs.items():
            print(f'\n## {k} ({len(v)})')
            for x in v:
                print('  ' + x)
    if A.json:
        json.dump({'counts': S, 'errors': errs, 'truth': {f'{k[0]}{k[1]}': v for k, v in GT.items()}},
                  open(A.json, 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
