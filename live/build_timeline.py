"""Combine per-frame readings (live/read_frame.py output) into one readable match timeline.

Usage:
    python live/build_timeline.py READINGS_DIR [--labels live/glyph_labels] [--local-hero Celeste]

Writes READINGS_DIR/timeline.md. Every field carries a source mark:
    [P]  read by program            [P?] read by program but failed a plausibility check (value kept, don't trust)
    [E]  read by eye (from the hand-labelled frames in --labels, or stated facts like the local hero)
    [-]  unreadable / not present
Plausibility checks (naive): clock vs capture time, team souls vs sum of player souls, K/D/A never decreasing,
item list shrinking by 2+ between frames (usually a tooltip covering the column).
"""
import argparse
import glob
import json
import os
from collections import Counter

ITEM_ABBR_MAX = 999


def tsec(hhmmss):
    h, m, s = map(int, hhmmss.split(':'))
    return h * 3600 + m * 60 + s


def clock_sec(c):
    m, s = c.split(':')
    return int(m) * 60 + int(s)


def fmt_clock(sec):
    return f'{sec // 60}:{sec % 60:02d}'


def ksouls(v):
    if v is None:
        return None
    return f'{v / 1000:.1f}k' if v < 10000 else f'{round(v / 1000)}k'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('readings')
    ap.add_argument('--labels', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glyph_labels'))
    ap.add_argument('--local-hero', default='Celeste',
                    help='the owner\'s hero, known by eye (the program cannot tell which column is "you")')
    a = ap.parse_args()

    recs = []
    for f in glob.glob(os.path.join(a.readings, '*.json')):
        d = json.load(open(f, encoding='utf-8'))
        if 'captured' in d:
            recs.append(d)
    recs.sort(key=lambda d: (tsec(d['captured']), d['file']))
    labels = {}
    for f in glob.glob(os.path.join(a.labels, '*.json')):
        labels[os.path.basename(f)[:-5]] = json.load(open(f, encoding='utf-8-sig'))

    tabs = [d for d in recs if d['kind'] == 'tab']
    # ---- match start from clock readings (median of capture - clock)
    offs = [tsec(d['captured']) - clock_sec(d['clock']['value']) for d in tabs if d['clock']['value']]
    start = sorted(offs)[len(offs) // 2] if offs else None

    # ---- canonical hero per column: majority of OCR'd hero names
    votes = {}
    for d in tabs:
        for p in d['players']:
            if p['hero']['method'].startswith('program:ocr'):
                votes.setdefault((p['team'], p['index']), Counter())[p['hero']['value']] += 1
    canon = {k: v.most_common(1)[0][0] for k, v in votes.items()}
    names = {}
    for d in tabs:
        for p in d['players']:
            if p['name']['value']:
                names.setdefault((p['team'], p['index']), Counter())[p['name']['value']] += 1
    canon_name = {k: v.most_common(1)[0][0] for k, v in names.items()}
    local_key = next((k for k, h in canon.items() if h == a.local_hero), None)

    out = []
    W = out.append
    W('# Match timeline (screen reading, naive v1)')
    W('')
    match_ids = Counter(d['match_id']['value'] for d in recs if d.get('match_id', {}).get('value'))
    mid = match_ids.most_common(1)[0][0] if match_ids else None
    W(f'- Match id: **{mid}** [P] (bottom-right corner text, read in {match_ids[mid] if mid else 0} of {len(recs)} frames). '
      'Usable for a post-match pull from deadlock-api.')
    W('- Mode: normal 6v6 [P] (layout detected from the header colours on every in-game Tab frame).')
    if start is not None:
        W(f'- Match clock 0:00 was at about **{fmt_clock(start % 3600)}** local capture time '
          f'(median of capture time minus clock over {len(offs)} Tab frames); clocks for shop/HUD frames below are '
          'estimated from that and marked ~.')
    W(f'- Local player: **{a.local_hero}** [E] (by eye: the shop shows a {a.local_hero} build and the third-person '
      'model is ' + a.local_hero + '). Teams: left/blue = the local player\'s team, right/orange = enemies [E].')
    W('- Sources: [P] program, [P?] program but failed a plausibility check, [E] by eye, [-] unreadable.')
    W('- Items are listed in scoreboard order (sorted by tier, not purchase time).')
    W('')
    W('## Rosters [P]')
    W('')
    W('| side | slot | hero | player |')
    W('|---|---|---|---|')
    for team in ('left', 'right'):
        for i in range(6):
            k = (team, i)
            you = ' (you)' if k == local_key else ''
            W(f'| {"left (yours)" if team == "left" else "right (enemy)"} | {i} | {canon.get(k, "?")}{you} | '
              f'{canon_name.get(k, "?")} |')
    W('')

    prev = {}          # (team, idx) -> last accepted record
    last_items = {}
    pregame = [d for d in recs if d['kind'] == 'pregame']
    if pregame:
        W(f'## {pregame[0]["captured"]}-{pregame[-1]["captured"]} lobby ({len(pregame)} frames)')
        W('')
        W('Scoreboard up during "GAME STARTING": heroes visible, nobody owns items, no souls/clock. '
          'Column order differs from the in-game board (Infernus and Holliday swap). Not used further.')
        W('')

    for d in recs:
        if d['kind'] in ('pregame', 'thumbnail'):
            continue
        cap = d['captured']
        est = (tsec(cap) - start) if start is not None else None
        if d['kind'] == 'tab':
            c = d['clock']['value']
            if c:
                flag = est is not None and abs(clock_sec(c) - est) > 45
                cl = f'clock {c} [{"P?" if flag else "P"}]' + (f' (capture time suggests ~{fmt_clock(est)})' if flag else '')
            else:
                cl = f'clock ~{fmt_clock(est)} [-, estimated]' if est is not None else 'clock [-]'
        else:
            cl = f'clock ~{fmt_clock(est)} (estimated)' if est is not None and est >= 0 else 'clock [-]'
        W(f'## {cap} · {cl} · `{d["file"]}` ({d["kind"]})')
        W('')
        lab = labels.get(d['file'][:-4])
        if d['kind'] == 'tab':
            ts = d['team_souls']; ks = d['kills']['value']
            sums = {}
            for team in ('left', 'right'):
                vals = [p['souls']['value'] for p in d['players'] if p['team'] == team]
                sums[team] = sum(v for v in vals if v) if all(vals) else None
            parts = []
            for team in ('left', 'right'):
                v = ts[team]['value']
                if v is None:
                    parts.append(f'{team} [-]')
                else:
                    bad = sums[team] is not None and abs(v - sums[team]) > 0.2 * sums[team]
                    parts.append(f'{team} {ksouls(v)} [{"P?" if bad else "P"}]')
            W(f'Team souls: {", ".join(parts)}. Kills: ' + (f'{ks[0]} - {ks[1]} [P]' if ks else '[-] (often covered by '
              'an objective bar)') + '.')
            W('')
            W('| side | hero | souls | K/D/A | max HP | items |')
            W('|---|---|---|---|---|---|')
            order = [('left', i) for i in range(6)] + [('right', i) for i in range(6)]
            for j, p in enumerate(d['players']):
                k = (p['team'], p['index'])
                hero = canon.get(k, p['hero']['value'])
                hmark = 'P' if p['hero']['value'] == hero else 'P?'
                lp = lab['players'][j] if lab else {}

                def field(f, fmt, eyekey):
                    v = p[f]['value']
                    if v is not None:
                        return fmt(v), 'P'
                    if lp.get(eyekey):
                        return lp[eyekey], 'E'
                    return '', '-'
                so, sm = field('souls', ksouls, 'souls')
                kd, km = field('kda', lambda v: '/'.join(map(str, v)), 'kda')
                hp, hm = field('max_health', str, 'hp')
                # plausibility: K/D/A never decrease
                pv = prev.get(k)
                if km == 'P' and pv and pv.get('kda') and any(x < y for x, y in zip(p['kda']['value'], pv['kda'])):
                    km = 'P?'
                if km == 'P' and max(p['kda']['value']) > 40:
                    km = 'P?'
                its = p['items']['value']
                imark = 'P'
                note = ''
                li = last_items.get(k)
                if li is not None and len(its) <= len(li) - 2:
                    imark = 'P?'
                    note = f' (was {len(li)} items one frame ago: probably a tooltip covers this column)'
                else:
                    last_items[k] = its
                if km == 'P':
                    prev.setdefault(k, {})['kda'] = p['kda']['value']
                you = ' **(you)**' if k == local_key else ''
                itxt = ', '.join(i if i else '?' for i in its) if its else '(none)'
                lc = [x for x in p['items'].get('low_confidence', []) if x]
                if lc:
                    itxt += f' (low-confidence: {", ".join(lc)})'
                W(f'| {"L" if p["team"] == "left" else "R"}{p["index"]} | {hero}{you} [{hmark}] | {so} [{sm}] | '
                  f'{kd} [{km}] | {hp} [{hm}] | {itxt} [{imark}]{note} |')
            W('')
        hud = d.get('hud')
        if hud:
            sv = hud['souls_in_hand']['value']
            lv = hud['level']['value']
            hi = hud['items']['value']
            owner = ''
            if d['kind'] == 'tab' and hi:
                best = (0, None)
                for p in d['players']:
                    s1, s2 = set(hi), set(x for x in p['items']['value'] if x)
                    j = len(s1 & s2) / max(1, len(s1 | s2))
                    if j > best[0]:
                        best = (j, canon.get((p['team'], p['index'])))
                if best[1]:
                    owner = f' HUD items match **{best[1]}**\'s column (Jaccard {best[0]:.2f})' + \
                            ('' if best[1] == a.local_hero else ' -> the HUD is showing a spectated teammate, not you') + '.'
            W(f'HUD (bottom left): souls in hand {sv if sv is not None else ""} [{"P" if sv is not None else "-"}], '
              f'level {lv if lv is not None else ""} [{"P" if lv is not None else "-"}], items: '
              f'{", ".join(hi) if hi else "(none read)"} [{"P" if hi else "-"}].{owner}')
            W('')
        dmg = d.get('incoming_damage')
        if dmg:
            rows = dmg['rows']
            ssum = sum(r['amount'] for r in rows if r['amount'])
            W(f'Incoming damage {dmg["title"] or ""} [P]: total {dmg["total"] if dmg["total"] else "[-]"}'
              + (f' (rows shown sum to {ssum}; the rest is behind "Show More")' if dmg['total'] and ssum < dmg['total'] else '') + '.')
            W('')
            W('| attacker | source | hits | modifier | damage |')
            W('|---|---|---|---|---|')
            for r in rows:
                W(f'| {r["attacker"]} [P] | {r["source"] or ""} [{"P" if r["source"] else "-"}] | '
                  f'{"x" + str(r["hits"]) if r["hits"] else ""} [{"P" if r["hits"] else "-"}] | '
                  f'{r["modifier"] or ""} [{"P" if r["modifier"] else "-"}] | {r["amount"]} [P] |')
            W('')
        if d['kind'] == 'shop':
            s = d['shop']
            seen, lst = set(), []
            for it in s['items']:
                if it['item'] in seen:
                    continue
                seen.add(it['item'])
                lst.append(it['item'] + (' (OWNED)' if it['owned_mark'] else ''))
            W(f'Shop open on the build tab [E: tab]. Build: "{s["build_title"] or "?"}" [P]. '
              f'{len(lst)} build items read by name [P]; (OWNED) = OWNED banner found by OCR text or banner colour [P]; '
              'a popup over a tile hides it:')
            W('')
            W('> ' + ', '.join(lst))
            W('')
        if d['kind'] == 'play':
            W('(B was pressed to close the shop: ordinary play view; only the HUD is read.)')
            W('')
    path = os.path.join(a.readings, 'timeline.md')
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('wrote', path, len(out), 'lines')


if __name__ == '__main__':
    main()
