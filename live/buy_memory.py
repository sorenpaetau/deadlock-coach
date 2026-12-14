"""Match memory for buy moments: what a shop frame cannot show, carried from Tab frames.

The shop covers the scoreboard, so a buy moment needs what earlier Tab frames read. This module keeps, in the same
match-state dict as live/match_state.py (key 'buy'), only values that are labelled with the game time they were
read at:
  - the game clock model: a frame's game time = capture time - the median (capture - clock) over the last 10 Tab
    reads, so one misread clock (27:45 read as 23:45 happened) moves nothing; this is the only clock a buy request
    shows;
  - ability tiers: the own upgrade panel (Tab frames) and the scoreboard bars of all 12 players
    (live/read_abilities.py); tiers only go up, so the memory keeps the highest confident read per ability;
  - usable item slots: padlocks in the three flex cells of the own HUD (Tab frames whose HUD is the player's own,
    and shop frames); a padlock read is never false on the test frames but can be missed on a bright background,
    so a Tab frame's count is the most padlocks seen in the last 3 own-HUD reads and never goes back up; a shop
    frame (flat panel behind the HUD, 43 of 43 counts right on the test matches) sets it directly;
  - deaths: the own death count (K/D/A) with the time it first rose, and every death panel read, tied to the death
    it belongs to;
  - item lists per player: only confident reads of a fully readable column, with their time; a column that is
    covered or incomplete keeps its last readable list and says how old it is.
Facts only; no advice.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
from live import match_state as MS  # noqa: E402
from game import catalog  # noqa: E402
from game import text as T  # noqa: E402
from game import economy as ECON  # noqa: E402

FLEX_CELLS = ((0, 5), (1, 4), (1, 5))
BASE_SLOTS, FLEX_SLOTS = ECON.BASE_SLOTS, ECON.FLEX_SLOTS
SLOT_WINDOW = 3                     # own-HUD reads the padlock count is taken over


def mmss(t):
    return T.mmss(t, signed=False, none='?')


def new_buy():
    return {'clock_offs': [], 'own': {}, 'board': {}, 'slots': {'reads': [], 'locked': None},
            'deaths': {'count': None, 'times': []}, 'panels': [], 'lists': {}}


def B(st):
    b = st.setdefault('buy', new_buy())
    for k, v in new_buy().items():
        b.setdefault(k, v)
    return b


# ---------------------------------------------------------------- clock
def note_clock(st, rd):
    """Record (capture, capture - clock) of a Tab read whose clock was read."""
    c = T.parse_clock((rd.get('clock') or {}).get('value'))
    if rd.get('kind') != 'tab' or c is None or not rd.get('captured'):
        return
    cap = MS.cap_abs(rd)
    offs = B(st)['clock_offs']
    if not any(o[0] == cap for o in offs):
        offs.append([cap, cap - c])
        offs.sort()


def game_time(st, rd, last=10):
    """(game time in s, number of Tab reads used) of a reading (or a capture time 'HH:MM:SS'), or (None, 0)."""
    if not rd:
        return None, 0
    cap = MS.cap_abs(rd) if isinstance(rd, dict) else T.hms_to_s(rd)
    offs = [o for c, o in B(st)['clock_offs'] if c <= cap][-last:]
    if not offs:
        return None, 0
    offs = sorted(offs)
    return cap - offs[len(offs) // 2], len(offs)


# ---------------------------------------------------------------- one Tab frame
def own_column(rd, hero):
    return next((p for p in rd.get('players') or []
                 if ((p.get('hero') or {}).get('value') or '').lower() == hero.lower()), None)


def spectating(rd):
    return bool((rd.get('spectating') or {}).get('value'))


def hud_is_own(rd, me):
    if spectating(rd):
        return False
    hi = set(((rd.get('hud') or {}).get('items') or {}).get('value') or [])
    mine = set(x for x in ((me or {}).get('items') or {}).get('value') or [] if x and x != '?hidden')
    return bool(hi) and len(hi & mine) / max(1, len(hi | mine)) >= 0.5


def fold_slots(st, rd, t, shop=None):
    """Own HUD read (shop frame, or a Tab frame whose HUD is the player's own) -> padlocks in the flex cells."""
    sl = (((rd.get('hud') or {}).get('items') or {}).get('slots')) or []
    if len(sl) != BASE_SLOTS + FLEX_SLOTS:
        return
    cell = {(s['row'], s['col']): s.get('state') for s in sl}
    flex = [cell.get(c) for c in FLEX_CELLS]
    if any(x not in ('locked', 'empty', 'item') for x in flex):
        return                           # a flex cell not read (grid not drawn yet, covered): no slot read
    S = B(st)['slots']
    S['reads'].append({'t': t, 'file': rd.get('file'), 'locked': flex.count('locked'), 'flex_items': flex.count('item'),
                       'items': sum(1 for s in sl if s.get('state') == 'item'),
                       'unread': sum(1 for s in sl if s.get('state') == 'unknown')})
    S['reads'] = S['reads'][-30:]
    if shop is None:
        shop = rd.get('kind') == 'shop'
    if shop:
        # the HUD under the shop sits on the shop's flat panel: every shop-frame padlock count of both test matches
        # matched the record (43 of 43), so a shop read sets the count directly
        if S['locked'] is not None and S['locked'] != flex.count('locked'):
            S['opened_by'] = t
        S['locked'], S['since'], S['as_of'] = flex.count('locked'), t, t
        return
    recent = S['reads'][-SLOT_WINDOW:]
    n = max(r['locked'] for r in recent)
    n = min(n, FLEX_SLOTS - max(r['flex_items'] for r in recent[-1:]))
    if len(S['reads']) < SLOT_WINDOW:
        S['locked'], S['since'] = n, t          # first reads: the count may still go up (a missed padlock)
    elif S['locked'] is None or n < S['locked']:
        if S['locked'] is not None:
            S['opened_by'] = t
        S['locked'] = n
        S['since'] = t
    S['as_of'] = t


def fold_tab(st, rd, hero, D=None):
    """Fold one Tab reading (augmented by match_state.update for the settled roster, or plain) into st['buy']."""
    if rd.get('kind') != 'tab' or not rd.get('players'):
        return
    note_clock(st, rd)
    b = B(st)
    t, _ = game_time(st, rd)
    me = own_column(rd, hero)
    # ability tiers: own panel (exact, unlock status) and the board bars of everyone
    ap = rd.get('ability_panel')
    if ap and me is not None:
        o = b['own']
        tiers, unl = ap.get('tiers') or [None] * 4, ap.get('unlocked') or [None] * 4
        cur = o.get('tiers') or [None] * 4
        cu = o.get('unlocked') or [None] * 4
        o['tiers'] = [x if y is None else (y if x is None else max(x, y)) for x, y in zip(cur, tiers)]
        o['unlocked'] = [x if y is None else (bool(y) or bool(x)) for x, y in zip(cu, unl)]
        # each column's own read time: a column covered on this frame keeps its older value and its older time
        o['t_col'] = [x if y is None else t for x, y in zip(o.get('t_col') or [None] * 4, tiers)]
        o['t'], o['file'] = t, rd.get('file')
    for p in rd['players']:
        h = (p.get('hero') or {}).get('value')
        tiers = (p.get('ability_tiers') or {}).get('value')
        if not h or not tiers:
            continue
        e = b['board'].setdefault(h, {'tiers': [None] * 4})
        e['tiers'] = [x if y is None else (y if x is None else max(x, y)) for x, y in zip(e['tiers'], tiers)]
        e['t'] = t
    # slots: only when the HUD is the player's own (while dead it can show a spectated teammate)
    if me is not None and hud_is_own(rd, me):
        fold_slots(st, rd, t)
    # deaths
    if me is not None:
        k = (me.get('kda') or {}).get('value')
        if k:
            d = b['deaths']
            d['as_of'] = t
            if d['count'] is None or k[1] > d['count']:
                d['times'].append({'deaths': k[1], 'first_seen': t, 'file': rd.get('file')})
                d['count'] = k[1]
    # alive or dead on this Tab frame: the respawn timer (or SPECTATING) says dead; the timer gives the respawn time,
    # which identifies the death (two frames of one death have the same respawn time)
    rs = rd.get('respawn') or {}
    if t is not None:
        dead = bool(rs.get('dead')) or spectating(rd)
        b['deaths']['last_tab'] = {'t': t, 'dead': dead, 'file': rd.get('file'),
                                   'respawn_at': t + rs['seconds'] if dead and rs.get('seconds') is not None else None}
    # death panel: every distinct panel, tied to the death count when it was read
    idp = rd.get('incoming_damage')
    if idp and idp.get('rows') and me is not None:
        amounts = sorted(r['amount'] for r in idp['rows'] if isinstance(r.get('amount'), int))
        key = [idp.get('total'), amounts]
        dn = b['deaths']['count']
        if not any(x['death_no'] == dn for x in b['panels']):
            b['panels'].append({'key': key, 'death_no': b['deaths']['count'], 't': t, 'file': rd.get('file'),
                                'summary': panel_summary(rd, D, me)})
    # item lists: confident reads of a readable column only
    for p in rd['players']:
        h = (p.get('hero') or {}).get('value')
        if not h:
            continue
        it = p.get('items') or {}
        low = set(x for x in it.get('low_confidence') or [] if x)
        vals = it.get('value') or []
        conf = sorted(x for x in vals if x and x != '?hidden' and x not in low)
        readable = not it.get('incomplete') and not it.get('covered_cells')
        L = b['lists'].setdefault(h, {'team': 'ours' if me is not None and p['team'] == me['team'] else 'enemy'})
        if readable:
            L.update({'items': conf, 'unsure': sorted(low), 'hidden': sum(1 for x in vals if x == '?hidden'),
                      't': t, 'file': rd.get('file')})
            L.pop('unreadable_since', None)
        else:
            L.setdefault('unreadable_since', t)
            L['last_unreadable'] = t


def panel_summary(rd, D, me):
    """Compact summary of one death panel: total, killer, top sources with amount and type."""
    try:
        from live import state_read as SR
        d = json.loads(json.dumps(rd))
        SR.resolve_heroes(d, None, None)
        enemies = {p['_hero'].rstrip('?') for p in d['players'] if p['team'] != me['team']}
        P = SR.damage_panel(D, d, enemies) if D is not None else None
    except Exception as e:                       # summary is best effort; the raw rows stay below
        P = None
    idp = rd['incoming_damage']
    rows = (P or {}).get('rows') or [{'attacker': r.get('attacker'), 'source': r.get('source'), 'type': None,
                                       'amount': r.get('amount'), 'killing_blow': False} for r in idp['rows']]
    tot = idp.get('total')
    rs = sum(r['amount'] for r in rows if isinstance(r.get('amount'), int))
    killer = next((r['attacker'] for r in rows if r.get('killing_blow')), None)
    top = sorted((r for r in rows if isinstance(r.get('amount'), int)), key=lambda r: -r['amount'])[:4]
    parts = [f"{r['attacker'] if r.get('enemy', True) else 'attacker not read'} {r['source']} {r['amount']:,}"
             + (f" {r['type']}" if r.get('type') and r['type'] != 'unknown' else '') for r in top]
    att = sorted({r['attacker'] for r in rows if r.get('enemy') and r.get('attacker')})
    kinds = []
    for r in rows:
        if not isinstance(r.get('amount'), int):
            continue
        t = r.get('type') or ''
        k = t if t in ('bullet', 'spirit', 'melee') else 'non-hero' if t == 'non-hero damage' else 'untyped'
        kinds.append({'attacker': r['attacker'] if r.get('enemy', True) and k != 'non-hero' else None,
                      'kind': k, 'amount': r['amount']})
    detail = [{'attacker': r['attacker'] if r.get('enemy', True) else None, 'source': r.get('source'),
               'type': r.get('type') if r.get('type') and r['type'] != 'unknown' else None,
               'amount': r['amount'], 'killing_blow': bool(r.get('killing_blow'))}
              for r in rows if isinstance(r.get('amount'), int)]
    return {'total': tot, 'rows_sum': rs, 'killer': killer, 'top': parts, 'attackers': att, 'rows': kinds,
            'detail': detail, 'hidden': (tot - rs) if tot and rs <= tot else None}


# ---------------------------------------------------------------- facts for the snapshot (coach/snapshot.py)
def ability_names(hero):
    try:
        heroes, items = catalog.get().api_heroes, catalog.get().api_items
    except OSError:
        return [f'ability {i}' for i in range(1, 5)]
    by_class = {i['class_name']: i['name'] for i in items if i.get('type') == 'ability'}
    h = next((x for x in heroes if x['name'].lower() == hero.lower()), None)
    if not h:
        return [f'ability {i}' for i in range(1, 5)]
    return [by_class.get((h.get('items') or {}).get(f'signature{k}'), f'ability {k}') for k in range(1, 5)]


def dead_state(st, rd, now_t):
    """From a frame's respawn timer: None when the frame shows the player alive, else {respawn_in_s, death_read,
    death_no, deaths_at_least, panel}. Dead = the 'Respawn in' timer on screen. The death is read when the last Tab
    read was taken during the same death (same respawn time within 5 s; or dead on a Tab read under 30 s ago);
    otherwise the Tab death count is from before it."""
    rs = rd.get('respawn') or {}
    if not rs.get('dead'):
        return None
    d = B(st)['deaths']
    n_s = rs.get('seconds')
    lt = d.get('last_tab') or {}
    k = d.get('count')
    same = False
    if lt.get('dead') and now_t is not None and lt.get('t') is not None:
        if lt.get('respawn_at') is not None and n_s is not None:
            same = abs(lt['respawn_at'] - (now_t + n_s)) <= 5
        else:
            same = now_t - lt['t'] <= 30
    if same:
        panel = any(p['death_no'] == k for p in B(st)['panels'])
        return {'respawn_in_s': n_s, 'death_read': True, 'death_no': k, 'deaths_at_least': k, 'panel': panel,
                'read_at_s': lt.get('t')}
    return {'respawn_in_s': n_s, 'death_read': False, 'death_no': None,
            'deaths_at_least': None if k is None else k + 1, 'panel': False, 'read_at_s': None}


def tally(st):
    """Running tally over every death panel read this match, or None: {panels, deaths, total, by_type, by_enemy
    ({hero: {type: amount}}), hidden (behind Show More), killing_blows ({hero: n}), kb_not_read (panels with no
    killing-blow row read)}. Types: bullet, spirit, melee, untyped, non-hero."""
    b = B(st)
    P = [p for p in b['panels'] if (p.get('summary') or {}).get('rows') is not None]
    if not P:
        return None
    by_enemy, by_kind, hidden, kills = {}, {}, 0, {}
    for p in P:
        s = p['summary']
        for r in s['rows']:
            by_kind[r['kind']] = by_kind.get(r['kind'], 0) + r['amount']
            if r['attacker']:
                e = by_enemy.setdefault(r['attacker'], {})
                e[r['kind']] = e.get(r['kind'], 0) + r['amount']
        hidden += s.get('hidden') or 0
        if s.get('killer'):
            kills[s['killer']] = kills.get(s['killer'], 0) + 1
    return {'panels': len(P), 'deaths': b['deaths'].get('count'), 'total': sum(by_kind.values()) + hidden,
            'by_type': by_kind, 'by_enemy': by_enemy, 'hidden': hidden, 'killing_blows': kills,
            'kb_not_read': len(P) - sum(kills.values())}


def lists_snapshot(st):
    return {h: {'items': L.get('items'), 't': L.get('t')} for h, L in B(st)['lists'].items() if 'items' in L}


# ---------------------------------------------------------------- who is the local player
# The board does not mark the local player. Two things on a Tab frame are the player's own: the upgrade panel
# (always, even while spectating) and the HUD item grid (unless the player is dead and spectating a teammate).
# A column is the player when the HUD's confident items match that column's items (Jaccard >= 0.6, the next
# column at least 0.3 lower) and the column's board tiers confirm the panel (3+ bars read, none different), and
# the frame does not show 'SPECTATING' (then the HUD is a teammate's); settled after 2 frames
# agree and none disagrees (one frame when the panel's tiers are found in that column only). Before any items
# are owned, the panel tiers alone vote when exactly one column has the same non-zero tiers (weak, 3 frames).
LOCAL_J, LOCAL_MARGIN = 0.6, 0.3


def _conf_items(p):
    it = p.get('items') or {}
    low = set(x for x in it.get('low_confidence') or [] if x)
    return set(x for x in it.get('value') or [] if x and x != '?hidden' and x not in low)


def detect_local(st, rd):
    """Vote for the local player's column from one Tab reading; returns the settled hero or None."""
    L = B(st).setdefault('local', {'votes': {}, 'weak': {}, 'against': {}, 'hero': None, 'evidence': None})
    if rd.get('kind') != 'tab' or not rd.get('players'):
        return L['hero']
    hud = set(((rd.get('hud') or {}).get('items') or {}).get('value') or [])
    ap = rd.get('ability_panel') or {}
    pt = ap.get('tiers')
    pt = [0 if (u is False) else t for t, u in zip(pt, ap.get('unlocked') or [None] * 4)] if pt else None
    t, _ = game_time(st, rd)
    scores = []
    for p in rd['players']:
        h = (p.get('hero') or {}).get('value')
        if not h:
            continue
        its = _conf_items(p)
        j = len(hud & its) / len(hud | its) if hud and its else 0.0
        bt = (p.get('ability_tiers') or {}).get('value')
        tier_ok = None
        if pt and bt:
            both = [(x, y) for x, y in zip(bt, pt) if x is not None and y is not None]
            if any(x != y for x, y in both):
                tier_ok = False          # a read bar that is not the panel's: not this column
            elif len(both) >= 3:
                tier_ok = True
        scores.append((j, h, tier_ok, len(hud & its), len(hud | its)))
    scores.sort(reverse=True)
    ev = None
    if spectating(rd):
        L['spectating'] = L.get('spectating', 0) + 1
        hud = set()                      # the HUD is a teammate's: no HUD vote
    if hud and scores and scores[0][0] >= LOCAL_J and (len(scores) < 2 or scores[0][0] - scores[1][0] >= LOCAL_MARGIN):
        j, h, tok, a, b = scores[0]
        if tok is False:
            # the HUD matches a column whose tiers are not the panel's: spectating that teammate
            L['against'][h] = L['against'].get(h, 0) + 1
        elif tok is None:
            # too few bars read to confirm the column (match 3: 4 of 5 wrong votes were spectating frames like this)
            L.setdefault('unconfirmed', {})[h] = L.setdefault('unconfirmed', {}).get(h, 0) + 1
        else:
            same_tiers = sum(1 for x in scores if x[2])
            # HUD match plus the panel's tiers found in this column only: one frame is enough
            L['votes'][h] = L['votes'].get(h, 0) + (2 if tok and same_tiers == 1 else 1)
            ev = (f"HUD items matched the {h} column {a}/{b} (Jaccard {j:.2f}, next best {scores[1][0]:.2f} "
                  f"{scores[1][1]})" if len(scores) > 1 else f"HUD items matched the {h} column")
            if tok:
                ev += ("; its board tiers equal the own upgrade panel" +
                       (" and no other column's do" if same_tiers == 1 else ""))
    elif pt and any(pt) and None not in pt:
        same = [h for j, h, tok, a, b in scores if tok]
        if len(same) == 1:
            L['weak'][same[0]] = L['weak'].get(same[0], 0) + 1
            ev = f"only the {same[0]} column's board tiers equal the own upgrade panel ({pt})"
    if ev:
        L.setdefault('log', []).append(f"{mmss(t)} {rd.get('file')}: {ev}")
        L['log'] = L['log'][-20:]
    # settle
    if L['hero'] is None:
        strong = sorted(L['votes'].items(), key=lambda kv: -kv[1])
        if strong and strong[0][1] >= 2 and (len(strong) == 1 or strong[1][1] == 0):
            L['hero'], L['how'] = strong[0][0], 'HUD items + panel'
        else:
            weak = sorted(L['weak'].items(), key=lambda kv: -kv[1])
            if not strong and weak and weak[0][1] >= 3 and len(weak) == 1:
                L['hero'], L['how'] = weak[0][0], 'panel tiers only'
        if L['hero']:
            L['settled_at'] = {'t': t, 'file': rd.get('file')}
            L['evidence'] = (L.get('log') or [])[-3:]
    elif L['votes'] and max(L['votes'], key=L['votes'].get) != L['hero'] and \
            max(L['votes'].values()) > 2 * L['votes'].get(L['hero'], 0):
        L['conflict'] = f"later frames point at {max(L['votes'], key=L['votes'].get)} ({L['votes']})"
    return L['hero']


def local_line(st, override=None):
    L = B(st).get('local') or {}
    h = L.get('hero')
    if not h and not override:
        return "Local player: not settled yet (no frame where the HUD items or the upgrade panel single out a column)."
    s = (f"Local player: {h} (read from the screen: {L.get('how')}, settled at {mmss((L.get('settled_at') or {}).get('t'))}; "
         f"votes {L.get('votes')})" if h else "Local player: not settled from the screen")
    if override and h and override.lower() != h.lower():
        s += f". The --hero given ({override}) DISAGREES with the screen; using {override} as given."
    elif override and not h:
        s += f"; using the --hero given ({override})."
    if L.get('conflict'):
        s += f" Conflict: {L['conflict']}."
    return s + '.'
