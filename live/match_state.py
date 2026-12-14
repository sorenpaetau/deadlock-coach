"""Persistent per-match state for the live reader (2026-12-13).

One screenshot is read on its own by read_frame.py and stays honest on its own: it says what it saw and what it
could not see. This module adds what code can remember between frames of ONE match, without inferring events:
  - which match this is: decided from capture order, clock continuity and the roster; the OCR'd match id is one
    more vote (it is often unread and sometimes misread in a stable way);
  - constants: the 12 heroes (a slot is settled by its first exact name read in an undimmed column; a later
    exact read that contradicts it is flagged, never averaged in), the match id (settled when two frames agree);
  - values that only grow or change slowly, kept as the last confident read with the clock it was read at:
    items held, K/D/A, souls. A new read that breaks the bound (K/D/A going down, souls halving within two
    minutes) is suspect and stays unread instead of replacing the good value.
State lives in one JSON file (default: beside the readings, match_state.json) and is rewritten after every
frame, so a restart of the capture or coach process mid-match picks it up again.

Every value handed on is marked: read now (the reading's own 'value'), or carried, with the clock and frame it
was last read at ('carried', 'carried_clock', 'carried_from'). Nothing carried is put in a 'value' field, except
the settled hero (method 'memory(settled roster)', with this frame's own read kept as 'frame_value').

Usage (replay a folder in capture order, writing augmented readings):
    python live/match_state.py READINGS_DIR OUT_DIR [--state FILE]
"""
import argparse
import copy
import glob
import json
import os
import re

VERSION = 1
NEW_MATCH_GAP_S = 3600          # captures more than an hour apart: a new session
CLOCK_RESET_TO_S = 180          # clock back to under 3:00 ...
CLOCK_RESET_FROM_S = 300        # ... from over 5:00 = a new match
ROSTER_CHANGE_SLOTS = 3         # this many settled slots contradicted by exact reads in one frame = new match


def col_key(p):
    return f"{p['team']}{p['index']}"


def secs(hms):
    h, m, s = (int(x) for x in hms.split(':'))
    return h * 3600 + m * 60 + s


def clock_s(c):
    if not c:
        return None
    m = re.fullmatch(r'(\d+):(\d\d)', c)
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def mmss(t):
    if t is None:
        return 'n/a'
    t = int(round(t))
    return f'{t // 60}:{t % 60:02d}'


def edits(a, b):
    """Levenshtein distance."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def load(path):
    if path and os.path.exists(path):
        try:
            with open(path, encoding='utf-8') as f:
                st = json.load(f)
            if isinstance(st, dict) and st.get('version') == VERSION:
                return st
        except (OSError, ValueError):
            pass
    return None


def save(path, st):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(st, f, indent=1, ensure_ascii=False)
    os.replace(tmp, path)


def new_state():
    return {'version': VERSION, 'match_id': None, 'match_id_votes': {}, 'roster': {}, 'roster_votes': {},
            'players': {}, 'frames': [], 'last_capture_s': None, 'last_clock_s': None, 'flags': []}


# ---------------------------------------------------------------- same match?
def cap_abs(rd):
    """Capture time in seconds that keeps its order across midnight: the reading's 'captured_epoch' (file write
    time, set by read_frame when it agrees with the file name), else the name's time of day."""
    return rd.get('captured_epoch') if rd.get('captured_epoch') is not None else secs(rd['captured'])


def same_match(st, rd, components=None):
    """(same, reason). A new match: captures more than an hour apart; the clock back to near zero; three or more
    settled heroes contradicted by exact name reads; or a different match id (2 preprocessings agreeing, more
    than 2 edits from the settled id) together with the clock going backwards. A frame with no clock, a pause
    (clock standing still) or a covered board is the same match."""
    if not st or not st['frames']:
        return False, 'no state yet'
    cap = cap_abs(rd)
    gap = cap - st['last_capture_s']
    if gap < -43200:
        gap += 86400                     # past midnight
    if gap > NEW_MATCH_GAP_S or gap < 0:
        return False, f'captures {gap} s apart'
    c = clock_s((rd.get('clock') or {}).get('value'))
    lc = st['last_clock_s']
    if c is not None and lc is not None and c < CLOCK_RESET_TO_S and lc > CLOCK_RESET_FROM_S:
        return False, f'clock back from {mmss(lc)} to {mmss(c)}'
    contra = []
    for p in rd.get('players') or []:
        k = col_key(p)
        h = p.get('hero') or {}
        if h.get('how') == 'exact text' and not p.get('dimmed') and k in st['roster'] \
                and st['roster'][k]['hero'] != h.get('value'):
            contra.append(f"{k}: {st['roster'][k]['hero']} -> {h.get('value')}")
    if len(contra) >= ROSTER_CHANGE_SLOTS:
        return False, 'roster changed (' + '; '.join(contra) + ')'
    mid = (rd.get('match_id') or {}).get('value')
    if mid and st['match_id'] and edits(mid, st['match_id']) > 2 and c is not None and lc is not None and c < lc - 60:
        return False, f"match id {mid} (settled {st['match_id']}) and clock back from {mmss(lc)} to {mmss(c)}"
    return True, f'same match ({gap} s after the last frame)'


# ---------------------------------------------------------------- update
def upgrade_of(item, held_now, components):
    """An item read now that lists `item` as a component (it was upgraded)."""
    for x in held_now:
        if item in components.get(x, ()):
            return x
    return None


def update(st, rd, components=None):
    """Fold one reading into the state. Returns (state, augmented reading). `components`: {item name: [component
    names]} to tell an upgrade from a vanished item (optional)."""
    components = components or {}
    rd = copy.deepcopy(rd)
    if not rd.get('captured') or rd.get('kind') != 'tab':
        return st, rd                    # not a board frame: the memory is left as it was
    flags = []
    same, why = same_match(st, rd, components)
    if not same:
        if st and st['frames']:
            flags.append(f'new match: {why}')
        st = new_state()
    cap = cap_abs(rd)
    c = clock_s((rd.get('clock') or {}).get('value'))
    # clock sanity against capture time (a misread like 27:45 -> 23:45)
    clock_used, clock_note = c, 'read'
    if st['last_clock_s'] is not None and st.get('last_clock_capture_s') is not None:
        gap = cap - st['last_clock_capture_s']
        if gap < -43200:
            gap += 86400
        est = st['last_clock_s'] + max(gap, 0)
        if c is None:
            clock_used, clock_note = None, f'not read; at most {mmss(est)} by capture time'
        elif c > est + 45 or c < st['last_clock_s'] - 45:
            clock_used, clock_note = None, (f'read {mmss(c)} disagrees with the last frame ({mmss(st["last_clock_s"])}, '
                                            f'captured {gap} s earlier): not used')
            flags.append(f'clock {mmss(c)} not used: {clock_note}')
    if rd.get('kind') != 'tab' or not rd.get('players'):
        rd['memory'] = {'same_match': why, 'flags': flags, 'clock_used': mmss(clock_used) if clock_used else None}
        return st, rd
    when = {'file': rd['file'], 'clock': mmss(clock_used) if clock_used is not None else None}

    # ---- match id: a frame value is 2 preprocessings agreeing; settled when two frames give the same string
    mid = (rd.get('match_id') or {}).get('value')
    if mid:
        v = st['match_id_votes'].setdefault(mid, [])
        if rd['file'] not in v:
            v.append(rd['file'])
        # OCR misreads of the id are stable for a given background (133174332 for 153174882 in two frames of
        # match 1), so two votes are not enough on their own: the string must also have at least twice the votes
        # of any other string. A settled id is replaced only by a string with more than twice its votes.
        others = max([len(x) for k2, x in st['match_id_votes'].items() if k2 != mid] or [0])
        cur = len(st['match_id_votes'].get(st['match_id'] or '', []))
        if len(v) >= 2 and len(v) >= 2 * others and (not st['match_id'] or (mid != st['match_id'] and len(v) > 2 * cur)):
            if st['match_id']:
                flags.append(f"match id re-settled from {st['match_id']} to {mid} ({len(v)} frames against {cur})")
            st['match_id'] = mid
            st['match_id_settled_at'] = when
        if st['match_id'] and mid != st['match_id']:
            flags.append(f"match id read {mid}, settled {st['match_id']}: kept the settled id")
    if st['match_id']:
        rd.setdefault('match_id', {})['carried'] = st['match_id']
        rd['match_id']['carried_from'] = st.get('match_id_settled_at')

    # ---- roster
    for p in rd['players']:
        k = col_key(p)
        h = p['hero']
        r = st['roster'].get(k)
        if h.get('how') == 'exact text' and not p.get('dimmed'):
            if r is None:
                taken = [kk for kk, rr in st['roster'].items() if rr['hero'] == h['value']]
                if taken:
                    flags.append(f"{k}: read {h['value']}, already settled in {taken[0]}: not settled")
                else:
                    st['roster'][k] = r = {'hero': h['value'], 'how': 'exact text', 'settled_at': when}
            elif r['hero'] != h['value']:
                flags.append(f"{k}: exact read {h['value']} contradicts the settled {r['hero']} "
                             f"(settled at {r['settled_at']['clock']}): kept {r['hero']}; a reader bug or a new match")
        elif h.get('how') == 'name template' and r is None:
            v = st['roster_votes'].setdefault(k, {})
            v[h['value']] = v.get(h['value'], 0) + 1
            if len(v) == 1 and v[h['value']] >= 2:
                taken = [kk for kk, rr in st['roster'].items() if rr['hero'] == h['value']]
                if not taken:
                    st['roster'][k] = r = {'hero': h['value'], 'how': 'name template, 2 frames agree', 'settled_at': when}
        if r is not None:
            p['hero'] = dict(h, value=r['hero'], method='memory(settled roster)', settled_how=r['how'],
                             settled_at=r['settled_at'], frame_value=h.get('value'), frame_method=h.get('method'))

    # ---- per player values
    for p in rd['players']:
        k = col_key(p)
        P = st['players'].setdefault(k, {'items': [], 'kda': None, 'souls': None})
        # K/D/A: never goes down
        kd = p.get('kda') or {}
        v = kd.get('value')
        prev = P['kda']
        if v is not None and prev and any(a < b for a, b in zip(v, prev['value'])):
            if P.get('kda_pending') == v:
                # two frames in a row read the same lower value: the earlier high read was the wrong one
                flags.append(f"{k}: K/D/A {'/'.join(map(str, v))} read twice, below the earlier "
                             f"{'/'.join(map(str, prev['value']))} at {prev['clock']}: earlier read dropped")
                P['kda_pending'] = None
            else:
                P['kda_pending'] = v
                kd['suspect'] = f"below the read at {prev['clock']} ({'/'.join(map(str, prev['value']))})"
                kd['frame_value'] = v
                kd['value'] = v = None
        elif v is not None:
            P['kda_pending'] = None
        if v is not None:
            P['kda'] = {'value': v, **when}
        elif prev:
            kd['carried'] = prev['value']; kd['carried_clock'] = prev['clock']; kd['carried_from'] = prev['file']
        p['kda'] = kd
        # souls: does not halve within two minutes
        so = p.get('souls') or {}
        v = so.get('value')
        prev = P['souls']
        if v is not None and prev and clock_used is not None and prev.get('clock_s') is not None \
                and clock_used - prev['clock_s'] <= 120 and v < 0.5 * prev['value']:
            so['suspect'] = f"under half the read at {prev['clock']} ({prev['value']:,})"
            so['frame_value'] = v
            so['value'] = v = None
        if v is not None:
            P['souls'] = {'value': v, 'clock_s': clock_used, **when}
        elif prev:
            so['carried'] = prev['value']; so['carried_clock'] = prev['clock']; so['carried_from'] = prev['file']
        p['souls'] = so
        # items
        it = p['items']
        low = set(x for x in it.get('low_confidence') or [] if x)
        read_conf = [x for x in it.get('value') or [] if x and x != '?hidden' and x not in low]
        read_all = [x for x in it.get('value') or [] if x and x != '?hidden']
        held = P['items']
        names_now = set(read_all)
        complete = it.get('list_end') == 'seen'
        carried, gone = [], []
        for h in held:
            if h['item'] in names_now:
                continue
            up = upgrade_of(h['item'], names_now, components)
            if up:
                gone.append(f"{h['item']} (upgraded into {up})")
            elif complete:
                gone.append(f"{h['item']} (not on a fully seen list: sold, or read before by mistake)")
            elif len(read_all) >= len(held):
                gone.append(f"{h['item']} (list not shorter than before: sold or replaced)")
            else:
                carried.append(h)
        new_held = [{'item': x, **when} for x in read_conf]
        new_held += [h for h in held if h['item'] in names_now and h['item'] in low]   # low-conf now, held before
        new_held += carried
        P['items'] = new_held
        if carried:
            it['carried'] = [{'item': h['item'], 'carried_clock': h['clock'], 'carried_from': h['file']} for h in carried]
        if gone:
            it['gone_since_last'] = gone
        P['last'] = when
        P['list_end'] = it.get('list_end')
        P['dimmed'] = p.get('dimmed')
    st['frames'].append({'file': rd['file'], 'captured': rd['captured'], 'clock': when['clock']})
    st['frames'] = st['frames'][-200:]
    st['last_capture_s'] = cap
    if clock_used is not None:
        st['last_clock_s'] = clock_used
        st['last_clock_capture_s'] = cap
    st['flags'] = (st['flags'] + [f"{rd['file']}: {x}" for x in flags])[-100:]
    rd['memory'] = {'same_match': why, 'frame_index': len(st['frames']), 'clock_used': when['clock'],
                    'clock_note': clock_note, 'match_id': st['match_id'], 'roster_settled': len(st['roster']),
                    'flags': flags}
    return st, rd


def components_from_assets(assets_dir):
    """{item name: [component names]} from data/api_assets/items.json, or {} when absent."""
    p = os.path.join(assets_dir, 'items.json')
    if not os.path.exists(p):
        return {}
    items = json.load(open(p, encoding='utf-8'))
    by_class = {i['class_name']: i['name'] for i in items}
    return {i['name']: [by_class[c] for c in (i.get('component_items') or []) if c in by_class]
            for i in items if i.get('type') == 'upgrade'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('readings')
    ap.add_argument('out_dir')
    ap.add_argument('--state', help='state file (default OUT_DIR/match_state.json); removed first unless --keep')
    ap.add_argument('--keep', action='store_true', help='continue from an existing state file')
    ap.add_argument('--assets', default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                    'data', 'api_assets'))
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    path = a.state or os.path.join(a.out_dir, 'match_state.json')
    if not a.keep and os.path.exists(path):
        os.remove(path)
    comps = components_from_assets(a.assets)
    files = sorted(glob.glob(os.path.join(a.readings, 'tab_*.json')),
                   key=lambda f: (os.path.basename(f).split('_')[1], f))
    for f in files:
        rd = json.load(open(f, encoding='utf-8'))
        if 'captured' not in rd:
            continue
        st = load(path)
        st, out = update(st, rd, comps)
        if st is not None:
            save(path, st)
        json.dump(out, open(os.path.join(a.out_dir, os.path.basename(f)), 'w', encoding='utf-8'), indent=1)
        m = out.get('memory') or {}
        print(f"{rd['file']}: {m.get('same_match')}; roster {m.get('roster_settled')}/12; id {m.get('match_id')}; "
              + '; '.join(m.get('flags') or []))


if __name__ == '__main__':
    main()
