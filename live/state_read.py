"""One scoreboard reading -> a compact "state of the game" block (facts and arithmetic only, no advice).

Usage:
    python live/state_read.py READING.json --hero LocalHero [--prev EARLIER.json ...] [--history DIR] [--json]

READING.json is one Tab frame read by live/read_frame.py. The local player's team is the team whose column
shows --hero (the program cannot tell which column is "you").

Earlier readings (for the change since the last read, plausibility checks and an earlier death panel):
  * --prev FILE, may be given several times.
  * --history DIR: every in-game Tab reading in DIR of the same match, captured before READING. Same match =
    match ids within MATCH_EDITS (2) character edits of each other (the OCR drops or swaps digits); a reading
    whose id was not read takes the id of the reading captured just before it.
  The latest-captured earlier reading is the one used for "since" and the plausibility checks.

Thresholds (all printed again in the output where they are used):
  * ahead / behind: team souls gap >= GAP_PCT (5%) of the enemy team's souls; otherwise "even".
  * fed / poor: player souls > FED_PCT (25%) above / below the median of the souls read in the lobby.
  * build lean: a slot (Weapon / Vitality / Spirit) with >= LEAN_PCT (50%) of a player's visible item spend
    is "<slot>-heavy"; otherwise "mixed". Spend = sum of the shop cost of the items visible now (sold items
    and items behind a covered cell are not counted; an upgrade is counted at its own full cost, which is
    what the investment bonus counts).
  * damage profile: the "Label" of ontology/heroes/<hero>.md (no items, mid-game point, share of damage from
    one ability rotation: spirit >= 60%, gun <= 40%, else hybrid).
  * implausible team souls: header value more than TEAM_SUM_PCT (20%) away from the sum of its 6 players.
  * implausible clock: game-time change differs from capture-time change by > CLOCK_SLACK s.
  * covered cells: a player's item list is 2+ shorter than in the previous reading.
  * a souls or K/D/A value lower than in the previous reading is flagged (both only go up in a match).
  * incoming damage source text is matched to "Gun Damage", "Melee", the attacker's 4 abilities and the
    attacker's items with similarity >= SRC_MATCH (0.6); below that the row is "unmatched".
Values the reader did not get print as "not read"; nothing is filled in.

Damage type of an ability or item row = the damage rows on its card in the game files (ability-cards.json /
item-cards.json): tech_damage = spirit, bullet_damage = bullet, melee_damage = melee, counting only stat keys
that are damage amounts. A card with two of these types prints "type unknown". Melee is listed apart; per
ontology/mechanics/damage_and_stacking.md bullet resist also reduces melee.

Effects of enemy items are a lookup of item name -> wording: crowd control, slows, resist shred and buff strips
from ontology/structured/ (query.py effects_table() and rules, the facts behind ontology/mechanics/effects.md);
heals and anti-heal from healing_and_antiheal.md; cleanses from removal_and_immunity.md (item rows only).
"Answers" for the local player are the items listed against each effect type (ANSWERS below); owning one is
reported, not judged.
Slots: 9 base + 3 flex (one per enemy Walker killed, the 3rd when all are down), from
ontology/mechanics/economy_and_slots.md; the padlocked flex slots are counted on the HUD when the HUD is yours.
"""
import argparse
import difflib
import glob
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PROJECT, 'calc'))
import deadlock_calc as C  # noqa: E402
sys.path.insert(0, PROJECT)
from ontology.structured import query as Q  # noqa: E402

GAP_PCT = 5.0
FED_PCT = 25.0
LEAN_PCT = 50.0
TEAM_SUM_PCT = 20.0
CLOCK_SLACK = 45
SRC_MATCH = 0.6
MATCH_EDITS = 2
BASE_SLOTS, FLEX_SLOTS = 9, 3
# HUD item grid is 2 rows x 6 (row, col). Flex slots are the cells seen padlocked in match 153174882's HUD frames
# (13:39, 14:41, 20:56, 23:15: (0,5), (1,4), (1,5)); at 32:01 (1,4) held an item and the other two were padlocked.
FLEX_CELLS = ((0, 5), (1, 4), (1, 5))
SLOTS = ('Weapon', 'Vitality', 'Spirit')
SLOT_OF = {'Weapon': 'Weapon', 'Armor': 'Vitality', 'Tech': 'Spirit'}
INV_UNIT = {'Weapon': '% weapon dmg', 'Vitality': '% base HP', 'Spirit': ' spirit power'}
MECH = os.path.join(PROJECT, 'ontology', 'mechanics')
HEROES_DIR = os.path.join(PROJECT, 'ontology', 'heroes')

# effect type per (page, section heading prefix)
# Item effects on enemies (CC, slow, resist shred, buff removal) come from ontology/structured/ through query.py:
# crowd-control effects -> CC; these effects -> slow / resist shred; item buff-strip rules -> buff removal.
STRUCT_SLOW = ('slow', 'fire rate slow')
STRUCT_SHRED = ('bullet resist shred', 'spirit resist shred', 'melee resist shred')
SECTION_CAT = [
    ('healing_and_antiheal.md', 'Healing reduction', 'anti-heal'),
    ('healing_and_antiheal.md', 'Allies', 'heal/lifesteal'), ('healing_and_antiheal.md', 'Self only', 'heal/lifesteal'),
    ('removal_and_immunity.md', 'Item cleanses', 'immunity/cleanse'),
]
CAT_ORDER = ['anti-heal', 'heal/lifesteal', 'resist shred', 'CC', 'slow', 'immunity/cleanse', 'buff removal']

# What the pages list as an answer to each effect type (by item name). Sources:
#   anti-heal      <- healing_and_antiheal.md: Leech "Reduces the effect of enemy applied healing reduction"
#   heal/lifesteal <- healing_and_antiheal.md, "Healing reduction" table (all item rows except Cheat Death)
#   CC, slow       <- removal_and_immunity.md, item table + "What gets through each defensive tool"
#   immunity/cleanse <- the item buff-strip rule in ontology/structured/rules.json (Cursed Relic)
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

CARD_TYPE = {'tech_damage': 'spirit', 'bullet_damage': 'bullet', 'melee_damage': 'melee'}
DMG_KEY = re.compile(r'Damage|DPS$|^Dot', re.I)
NOT_DMG_KEY = re.compile(r'Percent|Pct|Power|Threshold|Amp|Gain|Resist|Reduction', re.I)
KILL_STAMP = re.compile(r'(?i)[kcj]?i?\(?il+i[no]g|bl[o0q]w|biow')
# the 'Killing Blow' stamp printed over the end of the source text, as OCR reads it glued on ('StorrrKi11ing:BloW',
# 'GrouncJI(i11iög.BloW', 'Toxic qailingBIow'): cut at 'blow', then strip the 'killing' remains off the end
# damage that is not from a hero (objectives, troopers, the jungle vault); checked before the wide hero match so a
# guardian is not read as an item ('nple Guardian' = Temple Guardian, 'oper' = Trooper, 'neres Sacrifice')
NON_HERO = ['Trooper', 'Guardian', 'Temple Guardian', 'Base Guardian', 'Walker', 'Shrine', 'Patron', 'Mid-Boss',
            "Sinner's Sacrifice"]
KB_BLOW = re.compile(r'(?i)b[l1i][o0q]w')
KB_TAIL = re.compile(r'(?i)[\W_]*[kqcj]?[aijl1!|(]+[nñöo]?[gq9]?[\W_]*$')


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


def cap_of(q):
    """Capture time of a reading that keeps its order across midnight (file time when read_frame kept it)."""
    return q['captured_epoch'] if q.get('captured_epoch') is not None else cap_of(q)


def cap_sec(c):
    h, m, s = map(int, c.split(':'))
    return h * 3600 + m * 60 + s


def val(field):
    return field.get('value') if isinstance(field, dict) else None


def edits(a, b):
    """Levenshtein distance."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def effect_cat(effect, kind):
    """Category of a structured effect on enemies (see SECTION_CAT for the prose pages)."""
    if effect in STRUCT_SLOW:
        return 'slow'
    if effect in STRUCT_SHRED:
        return 'resist shred'
    return 'CC' if kind == 'crowd_control' else None


def structured_wording(r):
    bits = [r['effect']]
    if r['magnitude'] is not None:
        unit = r['unit'] or ''
        bits.append(f"{r['magnitude']:g}" + ('' if unit.startswith('%') or not unit else ' ') + unit)
    if r['duration'] is not None:
        bits.append(f"{r['duration']:g}s")
    out = ' '.join(bits)
    return out + (f" ({r['condition']})" if r['condition'] else '')


def parse_structured(eff):
    """Item effects on enemies from ontology/structured/ (query.effects_table) and item buff-strip rules
    (query.rules): adds (category, 'structured', wording) per item, one entry per item and category."""
    kinds = {e['name'].lower(): e['props']['kind'] for e in Q.entities.values() if e['type'] == 'effect'}
    found = {}
    for r in Q.effects_table():
        if r['ability'] or r['target'] != 'enemy':
            continue
        cat = effect_cat(r['effect'], kinds.get(r['effect']))
        if cat:
            found.setdefault((r['source'], cat), []).append(structured_wording(r))
    for r in Q.rules:
        if r['s'].startswith('item:') and r['p'] == 'removes' and r['o_class']['kind'] == 'buff':
            found.setdefault((Q.entities[r['s']]['name'], 'buff removal'), []).append(
                f"{r['p']} {r['q'].get('scope', 'buffs')}")
    for (name, cat), words in sorted(found.items()):
        eff.setdefault(name.lower(), []).append((cat, 'structured', '; '.join(dict.fromkeys(words))))


def parse_pages():
    """item name -> list of (category, page, short wording)."""
    eff = {}
    parse_structured(eff)
    for page in ('healing_and_antiheal.md', 'removal_and_immunity.md'):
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


_PROFILE = {}


def profile(hero):
    """Damage-profile label from ontology/heroes/<hero>.md ('gun' / 'hybrid' / 'spirit'), or None."""
    h = (hero or '').rstrip('?')
    if h not in _PROFILE:
        slug = re.sub(r'[^a-z0-9]+', '-', h.lower()).strip('-')
        lab = None
        p = os.path.join(HEROES_DIR, slug + '.md')
        if os.path.exists(p):
            m = re.search(r'\*\*Label: (\w+)\*\*', open(p, encoding='utf-8').read())
            lab = m.group(1) if m else None
        _PROFILE[h] = lab
    return _PROFILE[h]


def short(s, n=70):
    s = re.sub(r'\s+', ' ', s)
    return s if len(s) <= n else s[:n - 3].rstrip() + '...'


def card_type(card):
    """Damage type of an ability/item card: 'spirit' / 'bullet' / 'melee', or 'unknown (a+b)' / 'unknown'."""
    types = set()
    for _, _, props in C.info_blocks(card or {}):
        for p in props:
            t, key = CARD_TYPE.get(p.get('Type')), p.get('Key') or ''
            if t and DMG_KEY.search(key) and not NOT_DMG_KEY.search(key):
                types.add(t)
    if len(types) == 1:
        return types.pop()
    return f'unknown ({"+".join(sorted(types))} on the card)' if types else 'unknown (no damage row on the card)'


def tier_prices(D):
    out = {}
    for it in D.shop.values():
        out.setdefault(it.get('Tier'), set()).add(it['Cost'])
    return {t: sorted(c) for t, c in sorted(out.items()) if t is not None}


# ------------------------------------------------------------------ earlier readings
# Optional clock model, set by a caller that has one (the buy request: game time = capture time - the median
# (capture - clock) of the last Tab reads). When set, every reading's clock is replaced by the model's value, so a
# misread clock (27:45 read as 23:45) is never shown; the frame's own read stays in 'frame_value'.
CLOCK_AT = None


def load(path):
    d = json.load(open(path, encoding='utf-8'))
    d['_path'] = os.path.abspath(path)
    if CLOCK_AT is not None and d.get('kind') == 'tab' and d.get('captured'):
        t = CLOCK_AT(d)
        if t is not None:
            c = d.get('clock') or {}
            d['clock'] = {'value': f'{int(t) // 60}:{int(t) % 60:02d}', 'frame_value': c.get('value'),
                          'method': 'median of (capture - clock) over the last Tab reads'}
    return d


def earlier_readings(cur, prev_paths, hist_dir, notes):
    """Readings captured before `cur`: the --prev files plus same-match Tab readings from --history."""
    got = {}
    for p in prev_paths or []:
        q = load(p)
        got[q['_path']] = q
    if hist_dir:
        tabs = []
        for p in glob.glob(os.path.join(hist_dir, '*.json')):
            try:
                q = load(p)
            except (ValueError, OSError):
                continue
            if q.get('kind') == 'tab' and q.get('captured'):
                tabs.append(q)
        if cur['_path'] not in {q['_path'] for q in tabs}:
            tabs.append(cur)
        tabs.sort(key=lambda q: cap_of(q))
        last, lastq = None, None
        for q in tabs:                                # carry the last read id over readings with none
            mid = val(q.get('match_id'))
            if not mid and lastq is not None:
                # not across a match boundary: the game clock went back by > 5 min, or > 1 h between captures (a
                # new match whose first frame had no id took the previous match's id and its readings as history:
                # "gap change +55k" over "658:45")
                c0, c1 = clock_sec(val(lastq.get('clock'))), clock_sec(val(q.get('clock')))
                if (c0 is not None and c1 is not None and c1 < c0 - 300) or \
                        cap_of(q) - cap_of(lastq) > 3600:
                    last = None
            q['_mid'] = mid if mid else last
            q['_mid_carried'] = not mid
            last = q['_mid'] or last
            lastq = q
        me = next(q for q in tabs if q['_path'] == cur['_path'])
        if me['_mid'] is None:
            notes.append('history: match id not read here or earlier; no history used')
        else:
            if me['_mid_carried']:
                notes.append(f'match id not read in this snapshot; taken as {me["_mid"]} from the reading before it')
            n = 0
            for q in tabs:
                if q['_path'] != cur['_path'] and q['_mid'] and cap_of(q) < cap_of(cur) \
                        and edits(q['_mid'], me['_mid']) <= MATCH_EDITS:
                    got.setdefault(q['_path'], q)
                    n += 1
            notes.append(f'history: {n} earlier readings of match {me["_mid"]} (ids within {MATCH_EDITS} OCR '
                         f'character errors)')
    out = [q for q in got.values() if q['_path'] != cur['_path'] and q.get('captured')
           and cap_of(q) < cap_of(cur)]
    return sorted(out, key=lambda q: cap_of(q))


# ------------------------------------------------------------------ core
def team_state(d, D):
    """Per-side numbers from one reading, with flags."""
    out = {'flags': []}
    lobby = [val(p['souls']) for p in d['players'] if val(p['souls']) is not None]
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
        if hdr_ok and len(read) < len(ps):
            # not every player read: check the header against the lobby median x team size (a squashed frame
            # gave headers of 261k and 25k with two player souls read, and a +944% "AHEAD")
            if lobby:
                est = statistics.median(lobby) * len(ps)
                if not 0.4 * est <= header <= 2.5 * est:
                    hdr_ok = False
                    out['flags'].append(f'{side} team souls header {header:,} is far from {len(ps)} x the lobby '
                                        f'median of the souls read ({est:,.0f}) (implausible, not used)')
            else:
                out['flags'].append(f'{side} team souls header {header:,} not cross-checked (no player souls read)')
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


# Soul-gap plausibility (round 6). Each on-screen souls figure is rounded (to 1k at 10k and up), so a header and
# the sum of its six players agree within ROUND_EACH per figure. Between two reads a team total can rise by at
# most TEAM_RATE souls a minute plus one lump (objective bounties arrive at once: a Walker pays 3,675 [file],
# plus kill bounties), and can fall only by death losses (the record's per-player death loss was under 1.3k for
# a whole match). Bounds are generous on purpose: they catch misreads, not real swings.
ROUND_EACH = 500
TEAM_RATE = 6 * 3000
TEAM_LUMP = 8000
TEAM_DROP = 3000


def side_agreement(ts, side):
    """(ok, note) for one side's total: header and complete player sum must agree within the rounding."""
    s = ts[side]
    if s['header'] is not None and s['players_read'] == s['players'] and s['player_sum'] is not None:
        tol = ROUND_EACH * (s['players'] + 1)
        if not 0.5 * s['player_sum'] <= s['header'] <= 2 * s['player_sum']:
            # a digit lost or gained (351,000 for 35,200; 10,000 for 70,900): the header is not read, not a second
            # opinion; the complete player sum is the one source
            return True, f"one source only (player sum; header read as {s['header']:,}, a digit lost or gained)"
        if abs(s['header'] - s['player_sum']) > tol:
            return False, (f"header {s['header']:,} and the sum of its players {s['player_sum']:,} differ by more "
                           f"than the rounding ({tol:,})")
        return True, 'header and player sum agree'
    if s['header_ok'] or (s['players_read'] == s['players'] and s['player_sum'] is not None):
        return True, 'one source only (' + ('header' if s['header_ok'] else 'player sum') + ')'
    return False, 'not read'


def gap_check(d, D, mine, theirs, pv=None, elapsed=None):
    """(gap or None, disputed reason or None, notes) for one reading, against the previous one when given."""
    ts, a, sa, b, sb = gap_of(d, D, mine, theirs)
    notes, bad = [], []
    for side, lab in ((mine, 'our'), (theirs, 'their')):
        ok, n = side_agreement(ts, side)
        if not ok and n != 'not read':
            bad.append(f'{lab} side: {n}')
        notes.append(f'{lab} side: {n}')
    if pv is not None and elapsed is not None and elapsed > 0 and not bad:
        _, pa, _, pb, _ = gap_of(pv, D, mine, theirs)
        for now, was, lab in ((a, pa, 'our'), (b, pb, 'their')):
            if now is None or was is None:
                continue
            up = TEAM_RATE * elapsed / 60 + TEAM_LUMP + 2 * ROUND_EACH * 2
            if now - was > up:
                bad.append(f'{lab} total rose {now - was:,} in {elapsed:.0f} s (more than {up:,.0f}: '
                           f'6 x 3,000/min plus one objective-sized lump)')
            elif was - now > TEAM_DROP + 2 * ROUND_EACH * 2:
                bad.append(f'{lab} total fell {was - now:,} in {elapsed:.0f} s (team souls only fall by death losses)')
    gap = (a - b) if a is not None and b is not None else None
    return gap, ('; '.join(bad) or None), notes


def apply_memory(players, flags):
    """Values the per-match memory (live/match_state.py) carried into this reading. A carried value was read in an
    earlier frame of the same match and is used only where this frame could not read it; every use is flagged
    with the clock it was read at, so nothing carried passes as read now."""
    for p in players:
        h = p.get('_hero') or (p.get('hero') or {}).get('value')
        for f in ('souls', 'kda'):
            q = p.get(f) or {}
            if q.get('suspect'):
                flags.append(f'{h}: {f} read {q.get("frame_value")} set aside: {q["suspect"]}')
            if q.get('value') is None and q.get('carried') is not None:
                q['value'] = q['carried']
                q['carried_note'] = f'carried from {q.get("carried_clock")}'
                flags.append(f'{h}: {f} not read in this frame; {q["carried"]} carried from {q.get("carried_clock")}')
        it = p.get('items') or {}
        car = it.get('carried') or []
        if car:
            it['value'] = list(it.get('value') or []) + [c['item'] for c in car]
            flags.append(f'{h}: {len(car)} item(s) not visible now, carried from earlier frames: '
                         + ', '.join(f'{c["item"]} ({c.get("carried_clock")})' for c in car))
        elif it.get('incomplete'):
            flags.append(f'{h}: something is drawn over this item list (tooltip or panel); items below it may be missing')


def resolve_heroes(d, pv, flags):
    """Hero per column: OCR'd name text; else the OCR'd name in the same column of the previous reading; else
    the portrait guess marked with '?'. Adds a flag for every non-OCR case."""
    prevmap = {}
    if pv:
        for q in pv['players']:
            if q['hero']['method'].startswith(('program:ocr', 'memory')):
                prevmap[(q['team'], q['index'])] = q['hero']['value']
    for p in d['players']:
        h = p['hero']
        if h['method'].startswith(('program:ocr', 'memory')):
            # memory(settled roster): the slot was settled by an exact name read earlier in this match
            p['_hero'] = h['value']
            continue
        ph = prevmap.get((p['team'], p['index']))
        if ph:
            p['_hero'] = ph
            if flags is not None and h.get('portrait_guess') != ph:
                flags.append(f'{ph}: name text not read; hero taken from the same column in the previous reading '
                             f'(portrait alone said {h.get("portrait_guess")}, score {h.get("portrait_score")})')
        else:
            p['_hero'] = f'{h["value"]}?'
            if flags is not None:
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
    if sum(1 for s in SLOTS if by[s] == by[top]) > 1:
        return 'mixed'                 # a tie (800 weapon + 800 vitality was called "weapon-heavy")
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


# ------------------------------------------------------------------ incoming damage
def match_source(D, src, attacker, att_items, enemy, pool=None):
    """Panel source text -> (name, kind, type, killing_blow, score). kind: gun / melee / ability / item / None.
    `pool`: {enemy hero: items} of this match; when the attacker's own kit gives no match (or the portrait is not an
    enemy), the source is matched against every enemy's abilities and items (a closed list), and taken only when
    one name clearly wins (score >= SRC_MATCH, 0.1 above the next different name); the name then says whose it is."""
    raw = src or ''
    kb = bool(KILL_STAMP.search(raw))
    mb = KB_BLOW.search(raw)
    if mb:
        clean = KB_TAIL.sub('', raw[:mb.start()]).strip()
    else:
        clean = KILL_STAMP.split(raw)[0]
    clean = re.sub(r'[^A-Za-z0-9\' ]+$', '', clean).strip()
    low = clean.lower()
    if low.startswith('gun'):
        return 'Gun Damage', 'gun', 'bullet', kb, 1.0
    if low.startswith('melee'):
        return 'Melee', 'melee', 'melee', kb, 1.0
    cands = []
    if enemy:
        hk = None
        try:
            hk = D.find_hero(attacker)
        except SystemExit:
            pass
        for s, c in sorted((D.acards.get(hk) or {}).items()):
            if s in '1234' and c.get('Name'):
                cands.append((c['Name'], 'ability', c))
    for n in att_items:
        ii = item_info(D, n)
        if ii:
            cands.append((ii['name'], 'item', D.icards.get(ii['key'])))

    def score(name, loose=False):
        nm = name.lower()
        best = difflib.SequenceMatcher(None, low, nm).ratio()
        words = low.split()
        # the killing-blow stamp covers the end of the name: a prefix as long as the name's first word is enough
        ref = len(nm.split()[0]) if loose and nm.split() else len(nm)
        for i in range(1, len(words) + 1):          # a source cut short or ending in garbage
            part = ' '.join(words[:i])
            if len(part) >= 5:
                r = difflib.SequenceMatcher(None, part, nm[:len(part)]).ratio()
                best = max(best, r * (0.6 + 0.4 * min(1, len(part) / ref)))
        return best
    scored = sorted(((score(n), n, kd, c) for n, kd, c in cands), key=lambda x: -x[0])
    if mb and cands and (not scored or scored[0][0] < SRC_MATCH):
        # second pass only when the stamp cut the name and nothing matched: a prefix as long as the first word
        scored = sorted(((score(n, True), n, kd, c) for n, kd, c in cands), key=lambda x: -x[0])
    if not scored or scored[0][0] < SRC_MATCH:
        nh = max(((max(difflib.SequenceMatcher(None, low, n.lower()).ratio(),
                       difflib.SequenceMatcher(None, low, n.lower()[-len(low):]).ratio() if len(low) >= 4 else 0), n)
                  for n in NON_HERO), key=lambda x: (x[0], -len(x[1])), default=(0, None))   # tie: shortest name
        if nh[0] >= 0.75:
            return f'{nh[1]} (not a hero)', 'non-hero', 'non-hero damage', kb, round(nh[0], 2)
    if (not scored or scored[0][0] < SRC_MATCH) and pool and len(low) >= 3:
        wide = []
        for h, its in pool.items():
            try:
                hk = D.find_hero(h)
            except SystemExit:
                hk = None
            for sl, c in sorted((D.acards.get(hk) or {}).items()):
                if sl in '1234' and c.get('Name'):
                    wide.append((score(c['Name']), f"{c['Name']} ({h})", 'ability', c))
            for n in its or []:
                ii = item_info(D, n) if n else None
                if ii:
                    wide.append((score(ii['name']), f"{ii['name']} ({h}'s item)", 'item', D.icards.get(ii['key'])))
        wide.sort(key=lambda x: -x[0])
        if wide and wide[0][0] >= SRC_MATCH:
            nxt = next((x[0] for x in wide[1:] if x[1].split(' (')[0] != wide[0][1].split(' (')[0]), 0)
            if wide[0][0] - nxt >= 0.1:
                sc, n, kd, c = wide[0]
                return n + ' [matched over all enemies]', kd, card_type(c), kb, round(sc, 2)
    if not scored or scored[0][0] < SRC_MATCH:
        return None, None, 'unknown (source not matched)', kb, scored[0][0] if scored else 0
    top = [x for x in scored if x[0] >= scored[0][0] - 1e-9 and x[1] != scored[0][1]]
    sc, n, kd, c = scored[0]
    t = card_type(c)
    if top:                                        # a tie between different names
        types = {t} | {card_type(x[3]) for x in top}
        n = ' / '.join([n] + [x[1] for x in top])
        t = types.pop() if len(types) == 1 else 'unknown (tie between sources)'
    return n, kd, t, kb, round(sc, 2)


def damage_panel(D, d, enemies_on_board):
    """Structured view of a reading's incoming_damage block, or None."""
    idp = d.get('incoming_damage')
    if not idp or not idp.get('rows'):
        return None
    items_by_hero = {p['_hero'].rstrip('?'): p['items']['value'] for p in d['players'] if '_hero' in p}
    rows, flags = [], []
    for r in idp['rows']:
        att = r.get('attacker')
        enemy = att in enemies_on_board
        name, kind, typ, kb, sc = match_source(D, r.get('source'), att, items_by_hero.get(att, []) if enemy else [],
                                               enemy, {h: items_by_hero.get(h, []) for h in enemies_on_board})
        m = re.search(r'([+\-—–])\s*(\d+)%', r.get('modifier') or '')
        mod = (('+' if m.group(1) == '+' else '-') + m.group(2) + '%') if m else None
        if not enemy:
            flags.append(f'damage panel: attacker portrait {att} (score {r.get("attacker_score")}) is not on the '
                         f'enemy team; row "{r.get("source")}" {r.get("amount")} kept as attacker unknown')
        elif name is None:
            flags.append(f'damage panel: source "{r.get("source")}" ({att}) matched nothing >= {SRC_MATCH:g}')
        rows.append({'attacker': att if enemy else f'{att}? (not an enemy on the board)', 'enemy': enemy,
                     'source_raw': r.get('source'), 'source': name or f'"{r.get("source")}" (unmatched)',
                     'kind': kind, 'type': typ, 'killing_blow': kb, 'amount': r.get('amount'), 'modifier': mod,
                     'match_score': sc})
    amounts = [x['amount'] for x in rows if isinstance(x['amount'], int)]
    return {'title': idp.get('title'), 'total': idp.get('total'), 'rows': rows, 'rows_sum': sum(amounts),
            'flags': flags, 'key': (idp.get('total'), tuple(sorted(amounts)))}


def damage_section(D, d, earlier, enemies_on_board):
    """Panel in this reading (with when it was first seen), else the most recent earlier one."""
    P = damage_panel(D, d, enemies_on_board)
    if P:
        P['from'] = 'this snapshot'
        P['_reading'] = d
        first = None
        for q in reversed(earlier):                   # walk back while the same panel is on screen
            if not q.get('incoming_damage'):
                continue
            resolve_heroes(q, None, None)
            Q = damage_panel(D, q, enemies_on_board)
            if Q and Q['key'] == P['key']:
                first = q
            else:
                break
        if first:
            P['first_seen'] = {'clock': val(first['clock']), 'file': os.path.basename(first['_path']),
                               'captured_before_s': cap_of(d) - cap_of(first)}
        return P
    for q in reversed(earlier):
        if q.get('incoming_damage'):
            resolve_heroes(q, None, None)
            Q = damage_panel(D, q, enemies_on_board)
            if Q:
                Q['from'] = 'an earlier snapshot'
                Q['_reading'] = q
                Q['source_file'] = os.path.basename(q['_path'])
                Q['clock'] = val(q['clock'])
                Q['captured_before_s'] = cap_of(d) - cap_of(q)
                return Q
    return None


def damage_totals(P):
    by_enemy, by_type = {}, {'gun': 0, 'bullet ability/item': 0, 'melee': 0, 'spirit': 0, 'type unknown': 0}
    for r in P['rows']:
        a = r['amount'] if isinstance(r['amount'], int) else 0
        key = r['attacker'] if r['enemy'] else 'attacker unknown'
        by_enemy[key] = by_enemy.get(key, 0) + a
        if r['kind'] == 'gun':
            by_type['gun'] += a
        elif r['type'] == 'bullet':
            by_type['bullet ability/item'] += a
        elif r['type'] in ('melee', 'spirit'):
            by_type[r['type']] += a
        else:
            by_type['type unknown'] += a
    return by_enemy, by_type


# ------------------------------------------------------------------ build
def build(reading, hero, prevs=None, hist_dir=None):
    D = C.Data(C.DEFAULT_DATA, C.DEFAULT_API)
    d = load(reading)
    if d.get('kind') != 'tab':
        raise SystemExit(f'{reading}: kind is {d.get("kind")!r}, not an in-game Tab frame'
                         + (f' ({"; ".join(d["warnings"])})' if d.get('warnings') else ''))
    if d.get('layout', 'normal') != 'normal':
        # Street Brawl (4v4): names / souls / K/D/A are cropped at 6v6 positions and the left team's names land on
        # the wrong item columns; team totals and thresholds assume 6 a side. A 6v6 board misdetected as Street
        # Brawl (a darker frame) gave the local player another player's items.
        raise SystemExit(f'{reading}: layout {d.get("layout")!r}; only the 6v6 board is supported'
                         + (f' ({"; ".join(d["warnings"])})' if d.get('warnings') else ''))
    notes = []
    earlier = earlier_readings(d, prevs, hist_dir, notes)
    pv = earlier[-1] if earlier else None
    eff = parse_pages()
    R = {'file': os.path.basename(reading), 'local_hero': hero, 'flags': [], 'history': notes, 'thresholds': {
        'gap_pct': GAP_PCT, 'fed_pct': FED_PCT, 'lean_pct': LEAN_PCT, 'team_sum_pct': TEAM_SUM_PCT,
        'clock_slack_s': CLOCK_SLACK, 'source_match': SRC_MATCH, 'match_id_edits': MATCH_EDITS}}
    F = R['flags']
    players = d['players']
    resolve_heroes(d, pv, F)
    if pv:
        resolve_heroes(pv, None, None)
    me = next((p for p in players if p['_hero'].rstrip('?').lower() == hero.lower()), None)
    if not me:
        raise SystemExit(f'{hero} not found on the board')
    mine = me['team']
    theirs = 'right' if mine == 'left' else 'left'
    for side in ('left', 'right'):
        names = [p['_hero'].rstrip('?') for p in players if p['team'] == side]
        dups = sorted({n for n in names if names.count(n) > 1})
        if dups:
            F.append(f'{side} team shows {", ".join(dups)} in two columns (a name or portrait is misread)')
    apply_memory(players, F)
    # only confident item reads count as items: a low-confidence icon match (Shadow Weave read on a Warden who
    # never bought it, match 153174882 at 15:47) is moved to 'unsure' and kept out of spend, lean, effects and deltas
    for p in players:
        lc = set(x for x in p['items'].get('low_confidence', []) if x)
        if lc:
            p['items']['unsure'] = sorted(lc)
            p['items']['value'] = [x for x in p['items']['value'] if x not in lc]
    # visible item value far below the player's souls: cells covered (tooltip, banner) or not read. Over the 25
    # real Tab readings of the test match, the lowest share with an uncovered board was 0.55; a covered board
    # (tab_124439_028) gave 0.11-0.25.
    short_items = set()
    for p in players:
        s = val(p['souls'])
        if s is not None and s >= 6000:
            by, _, hidden, _ = spend(D, p['items']['value'])
            vis = sum(by.values()) + 800 * hidden
            if vis < 0.4 * s:
                short_items.add(id(p))
                F.append(f'{p["_hero"]}: visible items worth {k(vis)} against {k(s)} souls (under 40%): item cells '
                         f'probably covered or not read, so this player\'s spend, lean and steps are incomplete')

    # ---- reader flags carried through
    for p in players:
        h = p['_hero']
        for f in ('souls', 'kda', 'max_health'):
            if val(p[f]) is None:
                raw = p[f].get('raw')
                F.append(f'{h}: {f} not read' + (f' (raw "{raw}", score {p[f].get("score")} under the cut)' if raw else ''))
        lc = [x for x in p['items'].get('low_confidence', []) if x]
        if lc:
            F.append(f'{h}: low-confidence item match, left out of the item lists: {", ".join(lc)}')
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
        # each total is rounded to the nearest 1k on screen (header or a sum of six rounded player values), so the
        # true gap is within +-1k (header totals) or +-6k (player sums) of the read value
        err = (500 if sa == 'header' else 500 * ts[mine]['players_read']) + \
              (500 if sb == 'header' else 500 * ts[theirs]['players_read'])
        lo, hi = gap - err, gap + err
        R['gap'] = {'souls': gap, 'pct_of_enemy': round(gp, 1),
                    'call': 'ahead' if gp >= GAP_PCT else 'behind' if gp <= -GAP_PCT else 'even',
                    'range': (lo, hi), 'range_pct': (round(lo * 100 / b, 1), round(hi * 100 / b, 1)),
                    'range_note': ('the screen rounds each total to 1k' if sa == sb == 'header' else
                                   'summed from per-player values each rounded to 1k')}
        callof = lambda x: 'ahead' if x * 100 / b >= GAP_PCT else 'behind' if x * 100 / b <= -GAP_PCT else 'even'
        R['gap']['call_settled'] = callof(lo) == callof(hi)
    else:
        R['gap'] = None
    # plausibility: two sources must agree, and the change since the previous read must be possible
    el = None
    if pv:
        c0, c1 = clock_sec(val(pv['clock'])), clock_sec(val(d['clock']))
        dc = cap_of(d) - cap_of(pv)
        el = (c1 - c0) if c0 is not None and c1 is not None and abs((c1 - c0) - dc) <= CLOCK_SLACK else dc
    _, why, gnotes = gap_check(d, D, mine, theirs, pv, el)
    if R['gap'] is not None:
        R['gap']['sources'] = gnotes
    if why:
        last = None
        for i in range(len(earlier) - 1, -1, -1):
            q = earlier[i]
            gq, wq, _ = gap_check(q, D, mine, theirs, earlier[i - 1] if i else None,
                                  (cap_of(q) - cap_of(earlier[i - 1])) if i else None)
            if gq is not None and not wq:
                last = {'souls': gq, 'clock': val(q['clock']), 'age_s': cap_of(d) - cap_of(q)}
                break
        R['gap'] = {'disputed': why, 'last_agreed': last, 'read_value': R['gap']['souls'] if R['gap'] else None}
        F.append(f'soul gap not reliable on this read: {why}')
    if pv:
        pts, pa, psa, pb, psb = gap_of(pv, D, mine, theirs)
        c0, c1 = clock_sec(val(pv['clock'])), clock_sec(val(d['clock']))
        dcap = cap_of(d) - cap_of(pv)
        dclock = (c1 - c0) if c0 is not None and c1 is not None else None
        clock_ok = dclock is not None and abs(dclock - dcap) <= CLOCK_SLACK
        if dclock is not None and not clock_ok:
            F.append(f'clock change {fmt_sec(dclock)} vs capture-time change {fmt_sec(dcap)}: one clock is misread '
                     f'(>{CLOCK_SLACK}s apart); using capture time')
        R['since_prev'] = {'file': os.path.basename(pv['_path']), 'clock': val(pv['clock']),
                           'elapsed_s': dclock if clock_ok else dcap,
                           'elapsed_source': 'game clock' if clock_ok else 'capture time'}
        if pa is not None and pb is not None and R['gap'] and not R['gap'].get('disputed'):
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

    # ---- who is rich, with damage profile and build lean for everyone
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
        by, _, _, _ = spend(D, p['items']['value'])
        rows.append({'hero': p['_hero'], 'team': 'ours' if p['team'] == mine else 'enemy', 'souls': s,
                     'kda': val(p['kda']), 'mark': mark, 'you': p is me, 'profile': profile(p['_hero']),
                     'lean': lean(by)})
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
                        'lean': lean(by), 'profile': profile(h),
                        'steps': {s: (step_now(D, s, by[s])[0] or {}).get('GoldThreshold') for s in SLOTS},
                        'items': names, 'hidden_cells': hidden, 'unknown_items': unknown,
                        'items_incomplete': id(p) in short_items})
    R['enemies'] = enemies
    R['enemy_team'] = {'spend': team_by, 'total': sum(team_by.values()), 'lean': lean(team_by),
                       'incomplete': [e['hero'] for e in enemies if e['items_incomplete']]}
    R['enemy_effects'] = team_eff
    R['enemy_hidden_cells'] = sum(e['hidden_cells'] for e in enemies)

    # ---- incoming damage
    enemy_names = {p['_hero'].rstrip('?') for p in players if p['team'] == theirs}
    P = damage_section(D, d, earlier, enemy_names)
    my_key = (me['team'], me['index'])

    def my_deaths(rd):
        q = next((x for x in rd.get('players') or [] if (x['team'], x['index']) == my_key), None)
        v = val(q['kda']) if q else None
        return v[1] if v else None
    R['deaths_now'] = my_deaths(d)
    if P:
        F.extend(P['flags'])
        P['by_enemy'], P['by_type'] = damage_totals(P)
        src = P.pop('_reading', None) or d
        # the panel belongs to the death the player had just died when it was read
        P['death_no'] = my_deaths(src)
        P['panel_clock'] = val(src.get('clock'))
    R['incoming_damage'] = P

    # ---- local player
    my_items = me['items']['value']
    by, names, hidden, unknown = spend(D, my_items)
    lc = set(x for x in me['items'].get('low_confidence', []) if x)
    inv = {s: [] for s in SLOTS}
    for n in my_items:
        ii = item_info(D, n)
        if ii:
            inv[ii['slot']].append({'name': n, 'tier': ii['tier'], 'cost': ii['cost'], 'low_confidence': n in lc})
    loc = {'hero': hero, 'souls': val(me['souls']), 'spend': by, 'items': names, 'inventory': inv,
           'items_read': sum(len(v) for v in inv.values()), 'unseen_cells': hidden, 'unmatched_cells': unknown,
           'low_confidence': sorted(lc), 'profile': profile(hero), 'lean': lean(by), 'steps': {},
           'items_incomplete': id(me) in short_items}
    for s in SLOTS:
        cur, nxt = step_now(D, s, by[s])
        loc['steps'][s] = {'spent': by[s], 'bonus_now': cur['Bonus'] if cur else 0,
                           'next_threshold': nxt['GoldThreshold'] if nxt else None,
                           'souls_to_next': (nxt['GoldThreshold'] - by[s]) if nxt else None,
                           'next_bonus': nxt['Bonus'] if nxt else None}
    keys = [item_info(D, n)['key'] for n in my_items if n and n != '?hidden' and item_info(D, n)]
    loc['calc_items'] = [D.shop[x]['Name'] for x in keys]
    if loc['souls'] is not None:
        hk = D.find_hero(hero)
        boons = D.boons_from_souls(loc['souls'])
        Rc = C.compute(D, hk, keys, boons)
        loc['calc'] = {'boons': boons, 'items': len(keys), 'max_health': round(Rc['max_health']),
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
    loc['hud_is_you'] = bool(hi) and j >= 0.5 and not (d.get('spectating') or {}).get('value')
    loc['souls_in_hand'] = val(hud.get('souls_in_hand', {})) if loc['hud_is_you'] else None
    if loc['hud_is_you']:
        # the HUD shows your own grid: an item there but not in your board column means board cells were covered
        # (a tooltip over the lower cells cut a 9-item list to 7 and moved the investment steps by a tier)
        miss = sorted(hi - set(x for x in my_items if x))
        if miss:
            loc['items_incomplete'] = True
            F.append(f'{hero}: the HUD shows {", ".join(miss)}, missing from your scoreboard column (cells covered?); '
                     f'your spend, steps and calculator use the scoreboard column only')
    if hi and not loc['hud_is_you']:
        jac = lambda p: len(hi & set(p['items']['value'])) / max(1, len(hi | set(p['items']['value'])))
        best = max(players, key=jac)
        if jac(best) >= 0.5 and best is not me:
            loc['hud_shows'] = best['_hero']
        elif (d.get('spectating') or {}).get('value'):
            loc['hud_shows'] = 'a teammate (the screen says SPECTATING)'
    # slots: padlocked flex slots on the HUD, only when the HUD is yours
    sl = (hud.get('items') or {}).get('slots') or []
    owned_n = loc['items_read'] + hidden + unknown
    slots = {'owned': owned_n, 'base': BASE_SLOTS, 'flex': FLEX_SLOTS, 'available': None}
    if loc['hud_is_you'] and len(sl) == BASE_SLOTS + FLEX_SLOTS:
        st = {(s['row'], s['col']): s['state'] for s in sl}
        flex = [st.get(c) for c in FLEX_CELLS]
        locked = flex.count('locked')
        used = flex.count('item')                 # an item in a flex cell proves that slot is unlocked
        undecided = FLEX_SLOTS - locked - used    # empty or unreadable: unlocked-and-empty and a missed padlock look alike
        slots.update({'padlocks': locked, 'flex_with_item': used, 'flex_undecided': undecided,
                      'available': (BASE_SLOTS + used, BASE_SLOTS + used + undecided)})
        stray = sum(1 for c, s in st.items() if s == 'locked' and c not in FLEX_CELLS)
        if stray:
            F.append(f'HUD: {stray} padlock(s) read outside the flex cells (implausible; slots range kept)')
    loc['slots'] = slots
    if loc['souls_in_hand'] is not None:
        loc['tier_prices'] = tier_prices(D)
        if loc['souls'] is not None and loc['souls_in_hand'] > loc['souls'] - sum(by.values()) + 1000:
            F.append(f'souls in hand {loc["souls_in_hand"]:,} is more than your souls minus visible spend '
                     f'({loc["souls"] - sum(by.values()):,}, +1k for rounding) (implausible)')
    R['local'] = loc
    return R, D


# ------------------------------------------------------------------ text
def render_damage(P):
    L = []
    W = L.append
    if not P:
        W('Incoming damage: no death panel in this snapshot or any earlier reading given')
        return L
    tot, rs = P['total'], P['rows_sum']
    title = (P['title'] or '').strip('() ') or 'damage'
    if P['from'] == 'this snapshot':
        fs = P.get('first_seen')
        head = f'Incoming damage, {title} panel in this snapshot' + \
            (f' (same panel already in the reading at clock {fs["clock"] or "not read"}, captured '
             f'{fmt_sec(fs["captured_before_s"])} earlier)' if fs else '')
    else:
        head = (f'Incoming damage, {title} panel from an earlier snapshot ({P["source_file"]}, clock '
                f'{P["clock"] or "not read"}, captured {fmt_sec(P["captured_before_s"])} before this one; not on screen now)')
    if P.get('death_no') is not None:
        head += f'; it belongs to your death no. {P["death_no"]} (read at clock {P.get("panel_clock") or "not read"})'
    if P.get('deaths_now') is not None and P.get('death_no') is not None and P['deaths_now'] > P['death_no']:
        head += (f'. YOU HAVE DIED AGAIN SINCE ({P["deaths_now"]} deaths now); no panel was read for '
                 + ('that death' if P['deaths_now'] - P['death_no'] == 1 else 'those deaths'))
    if tot is None:
        hid = 'panel total not read, so the part behind "Show More" is unknown'
    elif rs > tot:
        hid = f'rows sum {rs:,} exceeds the panel total {tot:,} (a number is misread)'
    else:
        hid = f'{tot - rs:,} ({(tot - rs) * 100 / tot:.0f}%) behind "Show More", not attributed'
    W(f'{head}: {len(P["rows"])} rows read = {rs:,} of panel total {tot if tot is None else format(tot, ",")}; '
      f'{hid}. Shares are of the rows read.')
    rs = rs or 1
    W('  By enemy: ' + ' | '.join(f'{h} {v:,} ({v * 100 / rs:.0f}%)'
                                 for h, v in sorted(P['by_enemy'].items(), key=lambda x: -x[1])))
    cells = []
    for r in P['rows']:
        t = {'gun': 'gun', 'melee': 'melee'}.get(r['kind']) or \
            (f'{r["kind"]}, {r["type"]}' if r['kind'] else r['type'])
        a = r['amount'] if isinstance(r['amount'], int) else 0
        cells.append(f'{r["attacker"].split("?")[0] + "?" if not r["enemy"] else r["attacker"]} {r["source"]} '
                     f'[{t}] {a:,} {a * 100 / rs:.0f}%, modifier {r["modifier"] or "not read"}'
                     + (' (killing-blow stamp)' if r['killing_blow'] else ''))
    W('  Rows: ' + '; '.join(cells[:3]))
    if cells[3:]:
        W('        ' + '; '.join(cells[3:]))
    bt = P['by_type']
    bullet = bt['gun'] + bt['bullet ability/item']
    W(f'  By type: bullet {bullet:,} ({bullet * 100 / rs:.0f}%: gun {bt["gun"]:,}, bullet abilities/items '
      f'{bt["bullet ability/item"]:,}) | melee {bt["melee"]:,} ({bt["melee"] * 100 / rs:.0f}%; bullet resist also '
      f'reduces melee) | spirit {bt["spirit"]:,} ({bt["spirit"] * 100 / rs:.0f}%) | type unknown '
      f'{bt["type unknown"]:,} ({bt["type unknown"] * 100 / rs:.0f}%)')
    return L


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
    if g and g.get('disputed'):
        la = g.get('last_agreed')
        W(f'  Gap: soul gap not reliable on this read ({g["disputed"]}); '
          + (f'last agreed value {signed_k(la["souls"])} at clock {la["clock"]} ({fmt_sec(la["age_s"])} earlier)'
             if la else 'no earlier agreed value'))
    elif g:
        lo, hi = g['range']
        W(f'  Gap: {signed_k(g["souls"])} ({g["pct_of_enemy"]:+.1f}% of enemy souls), honest range {signed_k(lo)} to '
          f'{signed_k(hi)} ({g["range_pct"][0]:+.1f}% to {g["range_pct"][1]:+.1f}%): {g["range_note"]} -> '
          f'{g["call"].upper()}{"" if g["call_settled"] else " (the call changes within the range)"} by this reader\'s own convention (ahead/behind at >= {GAP_PCT:g}% of enemy souls, else '
          f'even; a reading convention, not a game rule)')
    else:
        W('  Gap: not read (a team total is missing or implausible and its player sum is incomplete)')
    sp = R.get('since_prev')
    if sp:
        line = f'  Since {sp["file"]} (clock {sp["clock"] or "not read"}, {fmt_sec(sp["elapsed_s"])} earlier by {sp["elapsed_source"]}): '
        if 'gap_was' in sp:
            line += f'gap was {signed_k(sp["gap_was"])}, change {signed_k(sp["gap_change"])}'
            if sp['elapsed_s'] >= 60:
                rate = round(sp['gap_change'] * 60 / sp['elapsed_s'], -2) + 0.0
                line += f' (~{rate:+,.0f} souls/min)' if rate else ' (~0 souls/min to the nearest 100)'
            else:
                line += ' (under 60 s apart: no per-minute rate, the 1k rounding dominates)'
        else:
            line += 'gap then not read'
        W(line)
    med = R['median_souls']
    W(f'Souls ranking (lobby median {k(med)}; FED / POOR are this reader\'s own convention, not a game rule: fed > '
      f'+{FED_PCT:g}% = {k(med * (1 + FED_PCT / 100)) if med else "-"}, '
      f'poor < -{FED_PCT:g}% = {k(med * (1 - FED_PCT / 100)) if med else "-"}; E = enemy, * = you; '
      f'[hero damage profile from ontology/heroes (no-item ability share of damage: spirit >= 60%, gun <= 40%, '
      f'else hybrid); lean of the visible items]):')
    cells = []
    for r in R['players']:
        kda = '/'.join(map(str, r['kda'])) if r['kda'] else 'K/D/A not read'
        tag = ('*' if r['you'] else '') + ('E' if r['team'] == 'enemy' else '')
        cells.append(f'{r["hero"]}{"(" + tag + ")" if tag else ""} {k(r["souls"])} {kda} '
                     f'[{r["profile"] or "profile n/a"}; {r["lean"]}]' + (f' {r["mark"].upper()}' if r['mark'] else ''))
    for i in range(0, 12, 3):
        W('  ' + ' | '.join(cells[i:i + 3]))
    W(f'Enemy builds (visible item spend by slot; lean: a slot >= {LEAN_PCT:g}% of spend = <slot>-heavy, '
      f'else mixed; step = investment bonus reached):')
    for e in R['enemies']:
        st = ' '.join(step_str(D, s, e['spend'][s]) for s in SLOTS)
        hid = f', {e["hidden_cells"]} unseen "?" cells' if e['hidden_cells'] else ''
        inc = ' [ITEM LIST INCOMPLETE: visible items under 40% of souls, see flags]' if e['items_incomplete'] else ''
        W(f'  {e["hero"]} [base kit, no items: {e["profile"] or "n/a"}] {k(e["souls"])}: spent {k(e["total_spend"])} = '
          f'{pct_str(e["spend"])} -> {e["lean"]}; steps {st}{hid}{inc}')
        W('    ' + ' | '.join(f'{s[0]}: {", ".join(e["items"][s]) or "-"}' for s in SLOTS))
    et = R['enemy_team']
    W(f'Enemy team: spent {k(et["total"])} = {pct_str(et["spend"])} -> {et["lean"]}'
      + (f'; {R["enemy_hidden_cells"]} unseen item cells (the game hides items you have not seen)'
         if R['enemy_hidden_cells'] else '; 0 unseen "?" cells')
      + (f'; item lists incomplete for {", ".join(et["incomplete"])}, so this split is not the team\'s build'
         if et.get('incomplete') else ''))
    effl = []
    for cat in CAT_ORDER:
        its = R['enemy_effects'].get(cat)
        if its:
            effl.append(f'  {cat}: ' + ' ; '.join(f'{n} [{"+".join(v["owners"])}]: {short(v["wording"], 48)}'
                                                 for n, v in its.items()))
    W('Enemy item effects (wording from ontology/structured and ontology/mechanics/*.md):' + ('' if effl else ' none listed'))
    L.extend(effl)
    if R['incoming_damage'] is not None:
        R['incoming_damage']['deaths_now'] = R.get('deaths_now')
    L.extend(render_damage(R['incoming_damage']))
    W(f'You ({loc["hero"]} [base kit, no items: {loc["profile"] or "n/a"}], {k(loc["souls"])}): spent '
      f'{k(sum(loc["spend"].values()))} = {pct_str(loc["spend"])} -> {loc["lean"]}'
      + (' [ITEM LIST INCOMPLETE (see flags); investment steps and calculator below are from the visible items '
         'only]' if loc.get('items_incomplete') else ''))
    inv = loc['inventory']
    extra = []
    if loc['unseen_cells']:
        extra.append(f'{loc["unseen_cells"]} unseen "?" cells')
    if loc['unmatched_cells']:
        extra.append(f'{loc["unmatched_cells"]} cells not in the shop data')
    if loc['low_confidence']:
        extra.append(f'low-confidence (marked ?): {", ".join(loc["low_confidence"])}')
    W(f'  Items ({loc["items_read"]} read{"; " + "; ".join(extra) if extra else "; 0 unseen or unmatched cells"}): '
      + ' | '.join(f'{s[0]}: ' + (', '.join(f'{x["name"]}{"?" if x["low_confidence"] else ""} T{x["tier"]}'
                                            for x in inv[s]) or '-') for s in SLOTS))
    sl = loc['slots']
    rule = f'{sl["base"]} base + {sl["flex"]} flex: one per enemy Walker killed, the 3rd when all are down'
    if sl['available']:
        lo, hi = sl['available']
        av = f'{hi}' if lo == hi else f'{lo}-{hi}'
        W(f'  Slots: {sl["owned"]} items owned of {av} available ({rule}); HUD flex cells: {sl["padlocks"]} '
          f'padlocked, {sl["flex_with_item"]} holding an item'
          + (f', {sl["flex_undecided"]} empty or unreadable (a missed padlock looks the same)'
             if sl['flex_undecided'] else ''))
    else:
        why = f'the HUD shows {loc["hud_shows"]}, a spectated teammate' if loc.get('hud_shows') else \
            'whose HUD it is cannot be told'
        W(f'  Slots: {sl["owned"]} items owned; slots available not read ({why}; {rule})')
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
        W(f'  Calculator (all {c["items"]} items above, {c["boons"]} boons from {k(loc["souls"])}): max HP '
          f'{c["max_health"]:,} (scoreboard {mh if mh is not None else "not read"}{diff}), bullet resist '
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
        sih = loc['souls_in_hand']
        if sih is not None:
            tp = loc['tier_prices']
            parts = [f'T{t} {p:,} ' + ('at or above' if sih >= p else f'below ({p - sih:,} short)')
                     for t, cs in tp.items() for p in cs]
            W(f'  Souls in hand (HUD): {sih:,}; against the shop tier prices: ' + '; '.join(parts))
        else:
            W('  Souls in hand: not read')
    elif loc.get('hud_shows'):
        W(f'  Souls in hand: not read (HUD items match {loc["hud_shows"]}\'s column: a spectated teammate while you are dead)')
    else:
        W('  Souls in hand: not read (HUD items empty or unread, so whose HUD it is cannot be told)')
    W('Reading quality: ' + ('; '.join(R['flags'] + R['history']) if (R['flags'] or R['history']) else 'no flags'))
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('reading')
    ap.add_argument('--hero', required=True, help='local player\'s hero (its column sets "our" team)')
    ap.add_argument('--prev', action='append', default=[],
                    help='an earlier reading of the same match (may be repeated)')
    ap.add_argument('--history', help='folder of readings; earlier Tab readings of the same match id are used')
    ap.add_argument('--json', action='store_true', help='print the numbers as JSON instead of text')
    a = ap.parse_args()
    R, D = build(a.reading, a.hero, a.prev, a.history)
    if a.json:
        print(json.dumps(R, indent=1, default=str))
    else:
        sys.stdout.reconfigure(encoding='utf-8')
        print(render(R, D))


if __name__ == '__main__':
    main()
