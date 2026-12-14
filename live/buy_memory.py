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
sys.path.insert(0, HERE)
import match_state as MS          # noqa: E402
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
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
        import state_read as SR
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
    return {'total': tot, 'rows_sum': rs, 'killer': killer, 'top': parts, 'attackers': att, 'rows': kinds,
            'hidden': (tot - rs) if tot and rs <= tot else None}


# ---------------------------------------------------------------- render pieces (facts only)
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


def render_abilities(st, hero, now_t, enemies):
    b = B(st)
    out = []
    names = ability_names(hero)
    o = b['own']
    if o.get('tiers'):
        parts = []
        for n, tr, u in zip(names, o['tiers'], o['unlocked']):
            if tr is None:
                parts.append(f"{n} not read")
            elif u is False:
                parts.append(f"{n} LOCKED (not unlocked)")
            else:
                parts.append(f"{n} T{tr}")
        vec = ['null' if tr is None else ('-1' if u is False else str(tr)) for tr, u in zip(o['tiers'], o['unlocked'])]
        out.append(f"Your abilities [own upgrade panel on the Tab screen, last read {mmss(o.get('t'))}, "
                   f"{age(now_t, o.get('t'))}; tiers only go up, so a later upgrade is missing until the next Tab "
                   f"read]: " + '; '.join(parts) + '. Unspent ability points: not read.')
        out.append(f"  As tool arguments (calculator, ability_numbers): ability_tiers: [{', '.join(vec)}] "
                   f"(-1 = not unlocked, null = not read).")
    else:
        out.append("Your abilities: not read yet (the shop screen shows no tiers; the own upgrade panel is read "
                   "from Tab frames).")
    eb = []
    for h in enemies:
        e = b['board'].get(h)
        if not e or all(x is None for x in e['tiers']):
            eb.append(f"{h} not read")
            continue
        eb.append(f"{h} " + '/'.join('?' if x is None else str(x) for x in e['tiers']) + f" ({mmss(e.get('t'))})")
    if eb:
        out.append("Enemy ability tiers [scoreboard bars, in ability order 1/2/3/4; 0 = locked or unlocked with no "
                   "upgrade, the board does not tell them apart]: " + '; '.join(eb) + '.')
    return out


def age(now_t, t):
    if now_t is None or t is None:
        return 'age unknown'
    return f"{int(now_t - t)} s before this moment" if now_t >= t else 'read after this moment'


def render_slots(st, now_t, items_now):
    S = B(st)['slots']
    if S.get('locked') is None:
        return f"Slots: locked flex slots not read yet; {BASE_SLOTS} base + {FLEX_SLOTS} flex (one opens per enemy Walker destroyed) [game text]."
    total = BASE_SLOTS + FLEX_SLOTS - S['locked']
    filled = items_now if items_now is not None else None
    free = (total - filled) if filled is not None else None
    return (f"Slots: {total} usable ({BASE_SLOTS} base + {FLEX_SLOTS - S['locked']} flex open), "
            + (f"{filled} filled, {free} free now; " if filled is not None else "filled not read; ")
            + f"{S['locked']} flex locked (padlocks on the own HUD, settled as of {mmss(S.get('as_of'))}; a flex "
              f"slot opens per enemy Walker destroyed [game text]).")


def dead_now(st, rd, now_t):
    """From the shop frame itself: (first line of the block or None, deaths at least). Dead = the 'Respawn in'
    timer on the shop screen. The death is 'read' when the last Tab read was taken during the same death (same
    respawn time within 5 s); otherwise the Tab death count is from before it."""
    rs = rd.get('respawn') or {}
    if not rs.get('dead'):
        return None, None
    d = B(st)['deaths']
    n_s = rs.get('seconds')
    resp = f"respawn in {n_s} s" if n_s is not None else "respawn timer on screen, seconds not read"
    lt = d.get('last_tab') or {}
    k = d.get('count')
    same = False
    if lt.get('dead') and now_t is not None and lt.get('t') is not None:
        if lt.get('respawn_at') is not None and n_s is not None:
            same = abs(lt['respawn_at'] - (now_t + n_s)) <= 5
        else:
            same = now_t - lt['t'] <= 30      # dead on a Tab read under 30 s ago: the same death
    if same:
        panel = next((p for p in B(st)['panels'] if p['death_no'] == k), None)
        return (f"You are dead now ({resp}) [shop screen]. This death was read on the Tab screen at "
                f"{mmss(lt['t'])}: death no. {k}" + ("; its panel is below." if panel else "; no panel was read for it.")), k
    if k is None:
        return (f"You are dead now ({resp}) [shop screen]. This death has not been read: no panel, killer unknown; "
                f"no death count read yet."), None
    return (f"You are dead now ({resp}) [shop screen]. This death has not been read: no panel, killer unknown; the "
            f"deaths count as of {mmss(d.get('as_of'))} was {k}, so it is at least {k + 1}."), k + 1


def damage_tally(st):
    """Running tally over every death panel read this match: (lines, damage_mix or None)."""
    b = B(st)
    P = [p for p in b['panels'] if (p.get('summary') or {}).get('rows') is not None]
    n = b['deaths'].get('count')
    if not P:
        return [], None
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
    tot = sum(by_kind.values()) + hidden
    pc = lambda x: f"{x:,} ({100 * x / tot:.0f}%)" if tot else f"{x:,}"
    lines = [f"Damage tally over the {len(P)} death panel(s) read this match"
             + (f" ({n - len(P)} of your {n} deaths have no panel: not in the tally)" if n is not None and n > len(P) else '')
             + f" [Tab screen, Incoming Damage panels]: total {tot:,}."]
    lines.append("  By type: " + '; '.join(f"{k} {pc(by_kind[k])}" for k in ('bullet', 'spirit', 'melee', 'untyped', 'non-hero')
                                           if by_kind.get(k)) + (f"; hidden behind Show More {pc(hidden)}" if hidden else '') + '.')
    lines.append("  By enemy: " + '; '.join(
        f"{h} {sum(v.values()):,} (" + ', '.join(f"{k} {a:,}" for k, a in sorted(v.items(), key=lambda kv: -kv[1])) + ')'
        for h, v in sorted(by_enemy.items(), key=lambda kv: -sum(kv[1].values()))) + '.')
    nk = len(P) - sum(kills.values())
    lines.append("  Killing blows (panels only): " + (', '.join(f"{h} {c}" for h, c in sorted(kills.items(), key=lambda kv: -kv[1])) or 'none read')
                 + (f"; {nk} panel(s) with the killing-blow row not read" if nk else '')
                 + (f"; {n - len(P)} death(s) with no panel: killer not read" if n is not None and n > len(P) else '') + '.')
    typed = {k: by_kind.get(k, 0) for k in ('bullet', 'spirit', 'melee')}
    mix = {k: round(100 * v / sum(typed.values())) for k, v in typed.items()} if sum(typed.values()) else None
    return lines, mix


def render_deaths(st, now_t):
    b = B(st)
    d = b['deaths']
    out = []
    n = d.get('count')
    if n is None:
        return ["Deaths: not read yet."]
    times = ', '.join(f"no. {x['deaths']} by {mmss(x['first_seen'])}" for x in d['times'] if x['deaths'] > 0)
    out.append(f"Your deaths: {n} as of the last Tab read {mmss(d.get('as_of'))} (K/D/A; first seen{': ' + times if times else ': none'}; a time "
               f"is when the count was first seen to rise, not the death itself).")
    if not b['panels']:
        out.append("No death panel read yet: damage sources unknown; enemy builds are the only evidence.")
        return out
    out.append("Death panels read this match (one per death; total, killer, top sources by damage) [Tab screen, "
               "Incoming Damage panel; rows behind \"Show More\" are not read]:")
    for p in b['panels']:
        s = p['summary']
        hid = f", {s['hidden']:,} behind Show More" if s.get('hidden') else ''
        out.append(f"  death no. {p['death_no']} (panel read at {mmss(p['t'])}): total "
                   f"{s['total']:,}" if s.get('total') else f"  death no. {p['death_no']} (panel read at {mmss(p['t'])}): total not read")
        out[-1] += (f"{hid}; killer {s['killer'] or 'not read'}; " + '; '.join(s['top']))
    last = b['panels'][-1]['death_no']
    if last is not None and n > last:
        out.append(f"You have died again since the last panel read ({n} deaths now); no panel was read for "
                   + (f'death no. {n}.' if n - last == 1 else f'deaths no. {last + 1} to {n}.'))
    return out


def render_lists(st, now_t, team, heroes, prev=None):
    """One line per hero: confident items with their read time; 'not readable' when no readable read exists.
    `prev`: {hero: {'items', 't'}} at the previous shop moment, for 'new since' (both confident reads)."""
    b = B(st)
    out = []
    for h in heroes:
        L = b['lists'].get(h)
        if not L or 'items' not in L:
            out.append(f"  {h}: not readable (no read of this column without covered cells yet)")
            continue
        line = f"  {h} [as of {mmss(L['t'])}, {age(now_t, L['t'])}]: " + (', '.join(L['items']) or 'no items')
        if L.get('hidden'):
            line += f" + {L['hidden']} unseen cell(s)"
        if L.get('unsure'):
            line += f"; unsure (low-confidence icon match, left out): {', '.join(L['unsure'])}"
        if L.get('unreadable_since') is not None:
            line += f"; covered on reads since {mmss(L['unreadable_since'])}"
        if prev is not None:
            p = prev.get(h)
            if p is None or p.get('t') is None:
                line += "; new since the previous shop moment: no readable list then"
            elif p['t'] == L['t']:
                line += "; new since the previous shop moment: no newer readable list"
            else:
                new = [x for x in L['items'] if x not in p['items']]
                line += f"; new since {mmss(p['t'])}: " + (', '.join(new) if new else 'none')
        out.append(line)
    return out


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
