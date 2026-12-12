"""One scoreboard reading -> a compact "state of the game" block (facts and arithmetic only, no advice).

Usage:
    python live/state_read.py READING.json --hero LocalHero [--prev EARLIER_READING.json] [--json]

READING.json is one Tab frame read by live/read_frame.py. The local player's team is the team whose column
shows --hero (the program cannot tell which column is "you").

Thresholds (all printed again in the output where they are used):
  * ahead / behind: team souls gap >= GAP_PCT (5%) of the enemy team's souls; otherwise "even".
  * fed / poor: player souls > FED_PCT (25%) above / below the median of the souls read in the lobby.
  * build lean: a slot (Weapon / Vitality / Spirit) with >= LEAN_PCT (50%) of a player's visible item spend
    is "<slot>-heavy"; otherwise "mixed". Spend = sum of the shop cost of the items visible now (sold items
    and items behind a covered cell are not counted; an upgrade is counted at its own full cost, which is
    what the investment bonus counts).
  * implausible team souls: header value more than TEAM_SUM_PCT (20%) away from the sum of its 6 players.
  * implausible clock (with --prev): game-time change differs from capture-time change by > CLOCK_SLACK s.
  * covered cells (with --prev): a player's item list is 2+ shorter than in the previous reading.
  * a souls or K/D/A value lower than in the previous reading is flagged (both only go up in a match).
Values the reader did not get print as "not read"; nothing is filled in.

Effects of enemy items are a lookup of item name -> the row wording in ontology/mechanics/effects.md,
healing_and_antiheal.md and removal_and_immunity.md (item rows only). "Answers" for the local player are the
items those pages list against each effect type (ANSWERS below); owning one is reported, not judged.
"""
import argparse
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PROJECT, 'calc'))
import deadlock_calc as C  # noqa: E402

GAP_PCT = 5.0
FED_PCT = 25.0
LEAN_PCT = 50.0
TEAM_SUM_PCT = 20.0
CLOCK_SLACK = 45
SLOTS = ('Weapon', 'Vitality', 'Spirit')
SLOT_OF = {'Weapon': 'Weapon', 'Armor': 'Vitality', 'Tech': 'Spirit'}
INV_UNIT = {'Weapon': '% weapon dmg', 'Vitality': '% base HP', 'Spirit': ' spirit power'}
MECH = os.path.join(PROJECT, 'ontology', 'mechanics')

# effect type per (page, section heading prefix)
SECTION_CAT = [
    ('effects.md', 'Stun', 'CC'), ('effects.md', 'Silence', 'CC'), ('effects.md', 'Movement silence', 'CC'),
    ('effects.md', 'Disarm', 'CC'), ('effects.md', 'Immobilize', 'CC'), ('effects.md', 'Sleep', 'CC'),
    ('effects.md', 'Fear', 'CC'), ('effects.md', 'Hex', 'CC'), ('effects.md', 'Curse', 'CC'),
    ('effects.md', 'Displacement', 'CC'), ('effects.md', 'Buff removal', 'buff removal'),
    ('effects.md', 'Movement slow', 'slow'), ('effects.md', 'Fire-rate slow', 'slow'),
    ('effects.md', 'Resist shred', 'resist shred'),
    ('healing_and_antiheal.md', 'Healing reduction', 'anti-heal'),
    ('healing_and_antiheal.md', 'Allies', 'heal/lifesteal'), ('healing_and_antiheal.md', 'Self only', 'heal/lifesteal'),
    ('removal_and_immunity.md', 'Item cleanses', 'immunity/cleanse'),
]
CAT_ORDER = ['anti-heal', 'heal/lifesteal', 'resist shred', 'CC', 'slow', 'immunity/cleanse', 'buff removal']

# What the pages list as an answer to each effect type (by item name). Sources:
#   anti-heal      <- healing_and_antiheal.md: Leech "Reduces the effect of enemy applied healing reduction"
#   heal/lifesteal <- healing_and_antiheal.md, "Healing reduction" table (all item rows except Cheat Death)
#   CC, slow       <- removal_and_immunity.md, item table + "What gets through each defensive tool"
#   immunity/cleanse <- effects.md "Buff removal on enemies" (Cursed Relic)
#   resist shred, buff removal: the pages list no item that answers them.
ANSWERS = {
    'anti-heal': ['Leech'],
    'heal/lifesteal': ['Toxic Bullets', 'Crippling Headshot', 'Healbane', 'Inhibitor', 'Decay', 'Spirit Burn'],
    'CC': ['Dispel Magic', 'Unstoppable', 'Divine Barrier', 'Cheat Death', 'Indomitable', 'Reactive Barrier',
           'Debuff Reducer', 'Frenzy', 'Scourge', 'Weighted Shots', 'Blood Tribute', 'Ethereal Shift'],
    'slow': ['Juggernaut', 'Enduring Speed', 'Fleetfoot', 'Magic Carpet', 'Unstoppable', 'Dispel Magic',
             'Debuff Reducer'],
    'immunity/cleanse': ['Cursed Relic'],
}


# ------------------------------------------------------------------ helpers
def k(v):
    """souls -> '13k' / '3.8k'."""
    if v is None:
        return 'not read'
    if v == 0:
        return '0'
    return f'{v / 1000:.1f}k' if abs(v) < 10000 else f'{v / 1000:.0f}k'


def signed_k(v):
    return ('+' if v > 0 else '-' if v < 0 else '') + k(abs(v))


def clock_sec(c):
    if not c:
        return None
    m, s = c.split(':')
    return int(m) * 60 + int(s)


def fmt_sec(s):
    sign = '-' if s < 0 else ''
    s = abs(int(s))
    return f'{sign}{s // 60}:{s % 60:02d}'


def cap_sec(c):
    h, m, s = map(int, c.split(':'))
    return h * 3600 + m * 60 + s


def val(field):
    return field.get('value') if isinstance(field, dict) else None


def parse_pages():
    """item name -> list of (category, page, short wording)."""
    eff = {}
    for page in ('effects.md', 'healing_and_antiheal.md', 'removal_and_immunity.md'):
        cat = None
        for line in open(os.path.join(MECH, page), encoding='utf-8'):
            if line.startswith('#'):
                head = line.strip('#').strip()
                cat = next((c for p, pre, c in SECTION_CAT if p == page and head.startswith(pre)), None)
                continue
            if cat is None or not line.startswith('|') or line.startswith('|---'):
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) < 3 or cells[0] in ('source', 'item'):
                continue
            if cat == 'immunity/cleanse':
                rest = cells[2:]                      # item | tier/slot | what | not | numbers | tag
            elif cells[1].lower().startswith('item'):
                if cells[2] == 'self':                # Cheat Death's own drawback, not an enemy effect
                    continue
                rest = cells[3:]                      # source | type | owner | ...
            else:
                continue
            words = [re.sub(r'[`*]', '', c) for c in rest if c and not c.startswith('[')]
            wording = '; '.join(words)
            if cat == 'heal/lifesteal' and 'regen' in wording and 'heal' not in wording:
                continue                              # flat-regen row (Extra Regen, Battle Vest, ...): not listed
            names = re.sub(r'\s*\([^)]*\)', '', cells[0])
            for n in re.split(r'\s*/\s*|,\s*', names):
                n = n.strip()
                if n:
                    eff.setdefault(n.lower(), []).append((cat, page, wording))
    return eff


def short(s, n=70):
    s = re.sub(r'\s+', ' ', s)
    return s if len(s) <= n else s[:n - 3].rstrip() + '...'


# ------------------------------------------------------------------ core
def team_state(d, D):
    """Per-side numbers from one reading, with flags."""
    out = {'flags': []}
    for side in ('left', 'right'):
        ps = [p for p in d['players'] if p['team'] == side]
        vals = [val(p['souls']) for p in ps]
        read = [v for v in vals if v is not None]
        header = val(d['team_souls'][side])
        hdr_ok = header is not None
        if hdr_ok and len(read) == len(ps) and read:
            psum = sum(read)
            if abs(header - psum) > TEAM_SUM_PCT / 100 * psum:
                hdr_ok = False
                out['flags'].append(f'{side} team souls header {header:,} is >{TEAM_SUM_PCT:g}% from its players\' '
                                    f'sum {psum:,} (implausible, not used)')
        elif hdr_ok and read and header < sum(read):
            hdr_ok = False
            out['flags'].append(f'{side} team souls header {header:,} is below the sum of the players read '
                                f'({sum(read):,}) (implausible, not used)')
        out[side] = {'header': header, 'header_ok': hdr_ok, 'player_sum': sum(read) if read else None,
                     'players_read': len(read), 'players': len(ps)}
    return out


def side_total(ts, side):
    """Best team-souls figure for a side: (value, source) or (None, reason)."""
    s = ts[side]
    if s['header_ok']:
        return s['header'], 'header'
    if s['players_read'] == s['players'] and s['player_sum'] is not None:
        return s['player_sum'], 'sum of player souls'
    return None, 'not read'


def gap_of(d, D, mine, theirs):
    ts = team_state(d, D)
    a, sa = side_total(ts, mine)
    b, sb = side_total(ts, theirs)
    # compare like with like: if one side has to fall back to its player sum, use player sums for both
    if sa != sb and 'not read' not in (sa, sb):
        s1, s2 = ts[mine], ts[theirs]
        if s1['players_read'] == s1['players'] and s2['players_read'] == s2['players']:
            a, sa, b, sb = s1['player_sum'], 'sum of player souls', s2['player_sum'], 'sum of player souls'
    return ts, a, sa, b, sb


def resolve_heroes(d, pv, flags):
    """Hero per column: OCR'd name text; else the OCR'd name in the same column of --prev; else the portrait
    guess marked with '?'. Adds a flag for every non-OCR case."""
    prevmap = {}
    if pv:
        for q in pv['players']:
            if q['hero']['method'].startswith('program:ocr'):
                prevmap[(q['team'], q['index'])] = q['hero']['value']
    for p in d['players']:
        h = p['hero']
        if h['method'].startswith('program:ocr'):
            p['_hero'] = h['value']
            continue
        ph = prevmap.get((p['team'], p['index']))
        if ph:
            p['_hero'] = ph
            if h.get('portrait_guess') != ph:     # portrait agreeing with --prev is not worth a flag
                flags.append(f'{ph}: name text not read; hero taken from the same column in --prev '
                         f'(portrait alone said {h.get("portrait_guess")}, score {h.get("portrait_score")})')
        else:
            p['_hero'] = f'{h["value"]}?'
            flags.append(f'{h["value"]}?: hero from portrait only (score {h.get("portrait_score")}); may be wrong')


def item_info(D, name):
    key = D.item_by_name.get((name or '').lower())
    if not key:
        return None
    it = D.shop[key]
    return {'key': key, 'name': it['Name'], 'cost': it['Cost'], 'slot': SLOT_OF[it['Slot']], 'tier': it.get('Tier')}


def spend(D, items):
    by = {s: 0 for s in SLOTS}
    names = {s: [] for s in SLOTS}
    hidden = unknown = 0
    for n in items:
        if n is None or n == '?hidden':
            hidden += 1
            continue
        ii = item_info(D, n)
        if not ii:
            unknown += 1
            continue
        by[ii['slot']] += ii['cost']
        names[ii['slot']].append(n)
    return by, names, hidden, unknown


def lean(by):
    tot = sum(by.values())
    if not tot:
        return 'no items read'
    top = max(SLOTS, key=lambda s: by[s])
    return f'{top.lower()}-heavy' if by[top] / tot * 100 >= LEAN_PCT else 'mixed'


def pct_str(by):
    tot = sum(by.values()) or 1
    return ' '.join(f'{s[0]} {k(by[s])} ({by[s] * 100 / tot:.0f}%)' for s in SLOTS)


def step_now(D, slot, spent):
    rows = D.invest[slot]
    reached = [r for r in rows if spent >= r['GoldThreshold']]
    nxt = next((r for r in rows if spent < r['GoldThreshold']), None)
    return (reached[-1] if reached else None), nxt


def step_str(D, slot, spent):
    cur, _ = step_now(D, slot, spent)
    if not cur:
        return f'{slot[0]} none'
    return f'{slot[0]} {cur["GoldThreshold"]:,}(+{cur["Bonus"]:g}{INV_UNIT[slot].replace(" spirit power", "SP")})'


def build(reading, hero, prev=None):
    D = C.Data(C.DEFAULT_DATA, C.DEFAULT_API)
    d = json.load(open(reading, encoding='utf-8'))
    pv = json.load(open(prev, encoding='utf-8')) if prev else None
    eff = parse_pages()
    R = {'file': os.path.basename(reading), 'local_hero': hero, 'flags': [], 'thresholds': {
        'gap_pct': GAP_PCT, 'fed_pct': FED_PCT, 'lean_pct': LEAN_PCT, 'team_sum_pct': TEAM_SUM_PCT,
        'clock_slack_s': CLOCK_SLACK}}
    F = R['flags']
    if d.get('kind') != 'tab':
        raise SystemExit(f'{reading}: kind is {d.get("kind")!r}, not an in-game Tab frame')
    players = d['players']
    resolve_heroes(d, pv, F)
    me = next((p for p in players if p['_hero'].rstrip('?').lower() == hero.lower()), None)
    if not me:
        raise SystemExit(f'{hero} not found on the board')
    mine = me['team']
    theirs = 'right' if mine == 'left' else 'left'

    # ---- reader flags carried through
    for p in players:
        h = p['_hero']
        for f in ('souls', 'kda', 'max_health'):
            if val(p[f]) is None:
                raw = p[f].get('raw')
                F.append(f'{h}: {f} not read' + (f' (raw "{raw}", score {p[f].get("score")} under the cut)' if raw else ''))
        lc = [x for x in p['items'].get('low_confidence', []) if x]
        if lc:
            F.append(f'{h}: low-confidence item match: {", ".join(lc)}')
        unk = [x for x in p['items']['value'] if x and x != '?hidden' and not item_info(D, x)]
        if unk:
            F.append(f'{h}: item not in the shop data (no cost): {", ".join(unk)}')
    if val(d['clock']) is None:
        F.append('clock not read')
    if val(d['kills']) is None:
        F.append('kills not read (often covered by the objective bar)')

    # ---- clock and score
    ts, a, sa, b, sb = gap_of(d, D, mine, theirs)
    F.extend(ts['flags'])
    R['clock'] = val(d['clock'])
    R['kills'] = {'mine': val(d['kills'])[0 if mine == 'left' else 1], 'theirs': val(d['kills'])[1 if mine == 'left' else 0]} \
        if val(d['kills']) else None
    R['team_souls'] = {'mine': a, 'mine_source': sa, 'theirs': b, 'theirs_source': sb,
                       'mine_player_sum': ts[mine]['player_sum'], 'theirs_player_sum': ts[theirs]['player_sum'],
                       'mine_players_read': ts[mine]['players_read'], 'theirs_players_read': ts[theirs]['players_read']}
    if a is not None and b is not None:
        gap = a - b
        gp = gap * 100 / b
        R['gap'] = {'souls': gap, 'pct_of_enemy': round(gp, 1),
                    'call': 'ahead' if gp >= GAP_PCT else 'behind' if gp <= -GAP_PCT else 'even'}
    else:
        R['gap'] = None
    if pv:
        pts, pa, psa, pb, psb = gap_of(pv, D, mine, theirs)
        c0, c1 = clock_sec(val(pv['clock'])), clock_sec(val(d['clock']))
        dcap = cap_sec(d['captured']) - cap_sec(pv['captured'])
        dclock = (c1 - c0) if c0 is not None and c1 is not None else None
        clock_ok = dclock is not None and abs(dclock - dcap) <= CLOCK_SLACK
        if dclock is not None and not clock_ok:
            F.append(f'clock change {fmt_sec(dclock)} vs capture-time change {fmt_sec(dcap)}: one clock is misread '
                     f'(>{CLOCK_SLACK}s apart); using capture time')
        R['since_prev'] = {'file': os.path.basename(prev), 'clock': val(pv['clock']),
                           'elapsed_s': dclock if clock_ok else dcap,
                           'elapsed_source': 'game clock' if clock_ok else 'capture time'}
        if pa is not None and pb is not None and R['gap']:
            R['since_prev']['gap_was'] = pa - pb
            R['since_prev']['gap_change'] = R['gap']['souls'] - (pa - pb)
        # per-player plausibility vs previous reading
        pmap = {(p['team'], p['index']): p for p in pv['players']}
        for p in players:
            q = pmap.get((p['team'], p['index']))
            if not q:
                continue
            h = p['_hero']
            s1, s0 = val(p['souls']), val(q['souls'])
            if s1 is not None and s0 is not None and s1 < s0:
                F.append(f'{h}: souls {k(s1)} lower than previous reading {k(s0)} (implausible)')
            k1, k0 = val(p['kda']), val(q['kda'])
            if k1 and k0 and any(x < y for x, y in zip(k1, k0)):
                F.append(f'{h}: K/D/A {"/".join(map(str, k1))} lower than previous {"/".join(map(str, k0))} (implausible)')
            n1, n0 = len(p['items']['value']), len(q['items']['value'])
            if n1 <= n0 - 2:
                F.append(f'{h}: {n1} items vs {n0} in the previous reading: cells probably covered (tooltip/banner)')

    # ---- who is rich
    read = [val(p['souls']) for p in players if val(p['souls']) is not None]
    med = statistics.median(read) if read else None
    R['median_souls'] = med
    rows = []
    for p in players:
        s = val(p['souls'])
        mark = ''
        if s is not None and med:
            if s > med * (1 + FED_PCT / 100):
                mark = 'fed'
            elif s < med * (1 - FED_PCT / 100):
                mark = 'poor'
        rows.append({'hero': p['_hero'], 'team': 'ours' if p['team'] == mine else 'enemy', 'souls': s,
                     'kda': val(p['kda']), 'mark': mark, 'you': p is me})
    rows.sort(key=lambda r: -(r['souls'] if r['souls'] is not None else -1))
    R['players'] = rows

    # ---- enemies
    enemies = []
    team_by = {s: 0 for s in SLOTS}
    team_eff = {}
    for p in players:
        if p['team'] != theirs:
            continue
        by, names, hidden, unknown = spend(D, p['items']['value'])
        for s in SLOTS:
            team_by[s] += by[s]
        h = p['_hero']
        for n in p['items']['value']:
            for cat, page, wording in eff.get((n or '').lower(), []):
                team_eff.setdefault(cat, {}).setdefault(n, {'wording': wording, 'page': page, 'owners': []})
                if h not in team_eff[cat][n]['owners']:
                    team_eff[cat][n]['owners'].append(h)
        enemies.append({'hero': h, 'souls': val(p['souls']), 'spend': by, 'total_spend': sum(by.values()),
                        'lean': lean(by), 'steps': {s: (step_now(D, s, by[s])[0] or {}).get('GoldThreshold') for s in SLOTS},
                        'items': names, 'hidden_cells': hidden, 'unknown_items': unknown})
    R['enemies'] = enemies
    R['enemy_team'] = {'spend': team_by, 'total': sum(team_by.values()), 'lean': lean(team_by)}
    R['enemy_effects'] = team_eff
    hid = sum(e['hidden_cells'] for e in enemies)
    R['enemy_hidden_cells'] = hid

    # ---- local player
    my_items = me['items']['value']
    by, names, _, _ = spend(D, my_items)
    loc = {'hero': hero, 'souls': val(me['souls']), 'spend': by, 'items': names, 'steps': {}}
    for s in SLOTS:
        cur, nxt = step_now(D, s, by[s])
        loc['steps'][s] = {'spent': by[s], 'bonus_now': cur['Bonus'] if cur else 0,
                           'next_threshold': nxt['GoldThreshold'] if nxt else None,
                           'souls_to_next': (nxt['GoldThreshold'] - by[s]) if nxt else None,
                           'next_bonus': nxt['Bonus'] if nxt else None}
    keys = [item_info(D, n)['key'] for n in my_items if n and n != '?hidden' and item_info(D, n)]
    if loc['souls'] is not None:
        hk = D.find_hero(hero)
        boons = D.boons_from_souls(loc['souls'])
        Rc = C.compute(D, hk, keys, boons)
        loc['calc'] = {'boons': boons, 'max_health': round(Rc['max_health']),
                       'bullet_resist_pct': round(Rc['bullet_resist'] * 100, 1),
                       'spirit_resist_pct': round(Rc['spirit_resist'] * 100, 1),
                       'ehp_bullet': round(Rc['ehp_bullet']), 'ehp_spirit': round(Rc['ehp_spirit']),
                       'not_modelled_items': sorted(Rc['not_modelled'])}
    else:
        loc['calc'] = None
    loc['max_health_read'] = val(me['max_health'])
    owned = {(n or '').lower() for n in my_items}
    ans = {}
    for cat in team_eff:
        lst = ANSWERS.get(cat)
        if lst is None:
            ans[cat] = None                       # pages list no answer
            continue
        got = []
        for n in lst:
            if n.lower() in owned:
                w = next((w for c, pg, w in eff.get(n.lower(), []) if c in ('immunity/cleanse', 'anti-heal', 'buff removal')),
                         None) or next((w for c, pg, w in eff.get(n.lower(), [])), '')
                got.append({'item': n, 'wording': w})
        ans[cat] = got
    loc['answers'] = ans
    hud = d.get('hud') or {}
    hi = set(val(hud.get('items', {})) or [])
    j = len(hi & set(x for x in my_items if x)) / max(1, len(hi | set(x for x in my_items if x))) if hi else 0
    loc['hud_is_you'] = bool(hi) and j >= 0.5
    loc['souls_in_hand'] = val(hud.get('souls_in_hand', {})) if loc['hud_is_you'] else None
    if hi and not loc['hud_is_you']:
        jac = lambda p: len(hi & set(p['items']['value'])) / max(1, len(hi | set(p['items']['value'])))
        best = max(players, key=jac)
        if jac(best) >= 0.5:
            loc['hud_shows'] = best['_hero']
    R['local'] = loc
    return R, D


# ------------------------------------------------------------------ text
def render(R, D):
    L = []
    W = L.append
    loc = R['local']
    W(f'STATE READ {R["file"]} | clock {R["clock"] or "not read"} | local: {R["local_hero"]} '
      f'(facts from one scoreboard; no advice)')
    kk = R['kills']
    ts = R['team_souls']
    W(f'Score: kills {kk["mine"]}-{kk["theirs"]} (us-them)' if kk else 'Score: kills not read')
    W(f'  Team souls: us {k(ts["mine"])} ({ts["mine_source"]}), them {k(ts["theirs"])} ({ts["theirs_source"]}); '
      f'player sums {k(ts["mine_player_sum"])} ({ts["mine_players_read"]}/6 read) vs {k(ts["theirs_player_sum"])} '
      f'({ts["theirs_players_read"]}/6 read)')
    g = R['gap']
    if g:
        W(f'  Gap: {signed_k(g["souls"])} ({g["pct_of_enemy"]:+.1f}% of enemy souls) -> {g["call"].upper()} '
          f'(rule: ahead/behind at >= {GAP_PCT:g}% of enemy souls, else even; totals are shown to the nearest 1k)')
    else:
        W('  Gap: not read (a team total is missing or implausible and its player sum is incomplete)')
    sp = R.get('since_prev')
    if sp:
        line = f'  Since {sp["file"]} (clock {sp["clock"] or "not read"}, {fmt_sec(sp["elapsed_s"])} earlier by {sp["elapsed_source"]}): '
        if 'gap_was' in sp:
            line += f'gap was {signed_k(sp["gap_was"])}, change {signed_k(sp["gap_change"])}'
            if sp['elapsed_s'] >= 60:
                line += f' (~{round(sp["gap_change"] * 60 / sp["elapsed_s"], -2):+,.0f} souls/min)'
            else:
                line += ' (under 60 s apart: no per-minute rate, the 1k rounding dominates)'
        else:
            line += 'gap then not read'
        W(line)
    med = R['median_souls']
    W(f'Souls ranking (lobby median {k(med)}; fed > +{FED_PCT:g}% = {k(med * (1 + FED_PCT / 100)) if med else "-"}, '
      f'poor < -{FED_PCT:g}% = {k(med * (1 - FED_PCT / 100)) if med else "-"}; E = enemy, * = you):')
    cells = []
    for r in R['players']:
        kda = '/'.join(map(str, r['kda'])) if r['kda'] else 'K/D/A not read'
        tag = ('*' if r['you'] else '') + ('E' if r['team'] == 'enemy' else '')
        cells.append(f'{r["hero"]}{"(" + tag + ")" if tag else ""} {k(r["souls"])} {kda}'
                     + (f' {r["mark"].upper()}' if r['mark'] else ''))
    for i in range(0, 12, 4):
        W('  ' + ' | '.join(cells[i:i + 4]))
    W(f'Enemy builds (visible item spend by slot; lean: a slot >= {LEAN_PCT:g}% of spend = <slot>-heavy, '
      f'else mixed; step = investment bonus reached):')
    for e in R['enemies']:
        st = ' '.join(step_str(D, s, e['spend'][s]) for s in SLOTS)
        hid = f', {e["hidden_cells"]} unseen "?" cells' if e['hidden_cells'] else ''
        W(f'  {e["hero"]} {k(e["souls"])}: spent {k(e["total_spend"])} = {pct_str(e["spend"])} -> {e["lean"]}; '
          f'steps {st}{hid}')
        W('    ' + ' | '.join(f'{s[0]}: {", ".join(e["items"][s]) or "-"}' for s in SLOTS))
    et = R['enemy_team']
    W(f'Enemy team: spent {k(et["total"])} = {pct_str(et["spend"])} -> {et["lean"]}'
      + (f'; {R["enemy_hidden_cells"]} unseen item cells (the game hides items you have not seen)'
         if R['enemy_hidden_cells'] else '; 0 unseen "?" cells'))
    W('Enemy item effects (wording from ontology/mechanics/*.md):')
    for cat in CAT_ORDER:
        its = R['enemy_effects'].get(cat)
        if not its:
            continue
        parts = [f'{n} [{"+".join(v["owners"])}]: {short(v["wording"], 48)}' for n, v in its.items()]
        W(f'  {cat}: ' + ' ; '.join(parts))
    W(f'You ({loc["hero"]}, {k(loc["souls"])}): spent {k(sum(loc["spend"].values()))} = {pct_str(loc["spend"])}')
    parts = []
    for s in SLOTS:
        x = loc['steps'][s]
        u = INV_UNIT[s]
        if x['next_threshold']:
            parts.append(f'{s} {x["spent"]:,} (+{x["bonus_now"]:g}{u}), {x["souls_to_next"]:,} more for step '
                         f'{x["next_threshold"]:,} (+{x["next_bonus"]:g}{u})')
        else:
            parts.append(f'{s} {x["spent"]:,} (+{x["bonus_now"]:g}{u}), top step')
    W('  Investment: ' + '; '.join(parts))
    c = loc['calc']
    if c:
        mh = loc['max_health_read']
        diff = '' if mh is None or mh == c['max_health'] else \
            f', off by {c["max_health"] - mh:+,}: boons are estimated from rounded souls, EHP below uses the calculator HP'
        W(f'  Calculator ({c["boons"]} boons from {k(loc["souls"])}): max HP {c["max_health"]:,} (scoreboard '
          f'{mh if mh is not None else "not read"}{diff}), bullet resist '
          f'{c["bullet_resist_pct"]:g}% -> EHP {c["ehp_bullet"]:,}, spirit resist {c["spirit_resist_pct"]:g}% -> EHP {c["ehp_spirit"]:,}'
          + (f'; conditional effects not modelled: {", ".join(c["not_modelled_items"])}' if c['not_modelled_items'] else ''))
    else:
        W('  Calculator: not run (your souls were not read, so boons are unknown)')
    ap = []
    for cat in CAT_ORDER:
        if cat not in loc['answers']:
            continue
        a = loc['answers'][cat]
        if a is None:
            ap.append(f'{cat}: no item answer listed on the pages')
        elif a:
            ap.append(f'{cat}: ' + ', '.join(f'{x["item"]} ("{short(x["wording"], 40)}")' for x in a))
        else:
            ap.append(f'{cat}: none owned')
    W('  Listed answers you own: ' + ('; '.join(ap) if ap else 'no enemy item effects listed'))
    if loc['hud_is_you']:
        W(f'  Souls in hand (HUD): {loc["souls_in_hand"]:,}' if loc['souls_in_hand'] is not None else '  Souls in hand: not read')
    elif loc.get('hud_shows'):
        W(f'  Souls in hand: not read (HUD items match {loc["hud_shows"]}\'s column: a spectated teammate while you are dead)')
    else:
        W('  Souls in hand: not read (HUD items empty or unread, so whose HUD it is cannot be told)')
    W('Reading quality: ' + ('; '.join(R['flags']) if R['flags'] else 'no flags'))
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('reading')
    ap.add_argument('--hero', required=True, help='local player\'s hero (its column sets "our" team)')
    ap.add_argument('--prev', help='an earlier reading of the same match, for changes and plausibility checks')
    ap.add_argument('--json', action='store_true', help='print the numbers as JSON instead of text')
    a = ap.parse_args()
    R, D = build(a.reading, a.hero, a.prev)
    if a.json:
        print(json.dumps(R, indent=1, default=str))
    else:
        sys.stdout.reconfigure(encoding='utf-8')
        print(render(R, D))


if __name__ == '__main__':
    main()
