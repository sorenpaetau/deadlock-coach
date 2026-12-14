"""Ability tiers from a Tab frame (3440x1440, normal 6v6 board): plain pixel tests, no model.

What the screen shows (measured on matches 153174882 and 154070738, logs/2026-12-13_buy_moment.md, round 2):
  - the scoreboard, for every player: under the resist line, 4 ability icons (in signature order 1-4) with 3
    bars above each; a green bar = one upgrade tier bought (T1 bottom, T3 top). A locked ability and an
    unlocked one at no tier both show 0 green bars;
  - the player's own upgrade panel (opened with Tab, bottom centre): 4 columns x 3 pills; a green pill = tier
    bought, a dark pill with a number = tier not bought (the number is its cost in ability points), a pale
    green pill = affordable now; "LOCKED" over a column with no pills = not unlocked. The panel is the local
    player's own, also while dead and spectating a teammate;
  - shop frames show neither (the shop covers the board and the panel is closed): own tiers come from memory.
  - (2026-12-14) a tooltip or banner can lie over a panel column; an opaque green one passed for three bought
    pills (Bebop's ultimate read T3 while it had no upgrade). A column is read only when the panel background
    shows in the gaps between its pills and just above and below them: pills sit on the background, a cover
    does not. The next pill you can buy is drawn bright (pale green, light green or white): read as affordable.
    A locked ultimate you can unlock is one white "UNLOCK" block over the whole column: read as locked.
Record check: deadlock-api lists one item entry per ability point spent on an ability (unlock, then each tier),
so tier = entries - 1, unlocked = entries >= 1.
"""
import numpy as np

ROW0_Y = 445          # live/read_scoreboard.py: top of the first item row; the board shifts by board_dy
PLAYER_DX = 117
TEAM_X0 = {'left': 899, 'right': 1875}     # normal layout, 3440 wide
PIP_DX = 26.2         # ability icon pitch inside a column
BAR_OFF = (-7.5, -13.5, -19.5)             # bar centres relative to the icon circle's top edge (T1, T2, T3)
# own upgrade panel
PANEL_X = (1539, 1659, 1779, 1899)
PANEL_Y = (1249, 1220, 1191)               # T1 (bottom), T2, T3
PILL_BOUGHT = np.array([45, 104, 67])
PILL_OPEN = np.array([35, 35, 30])
PANEL_BG = np.array([47, 45, 40])
PANEL_GAPS = (1263, 1234, 1205, 1175)       # panel background below T1, between the pills, above T3


def _green(c):
    return c[1] - c[0] > 50 and c[1] > 130


def board_column(a, cell_x, dy):
    """Tiers of one player's 4 abilities from the scoreboard bars: list of int or None (not readable)."""
    out = []
    for i in range(4):
        x = int(round(cell_x + 1 + PIP_DX * i))
        strip = a[int(ROW0_Y + dy - 75):int(ROW0_Y + dy - 20), x - 5:x + 6].astype(np.int32)
        if strip.size == 0:
            out.append(None)
            continue
        prof = np.median(strip, axis=1)
        lum = prof.mean(1)
        y0 = int(ROW0_Y + dy - 75)
        # the icon circle: the first of 2 bright rows in the expected band (top edge ~ ROW0_Y + dy - 40 +- 6)
        top = None
        for k in range(len(lum) - 1):
            grey = all(lum[j] > 115 and np.ptp(prof[j]) < 30 for j in (k, k + 1))   # the icon is grey; a green bar is not
            if grey and abs((y0 + k) - (ROW0_Y + dy - 40)) <= 6:
                top = y0 + k
                break
        if top is None:
            out.append(None)
            continue
        bars = []
        for off in BAR_OFF:
            c = int(round(top + off))
            seg = np.median(a[c - 1:c + 1, x - 5:x + 6].reshape(-1, 3).astype(np.int32), 0)
            gap = np.median(a[c + 3:c + 4, x - 5:x + 6].reshape(-1, 3).astype(np.int32), 0)   # panel between bars
            if _green(seg):
                bars.append(True)
            elif seg.mean() < gap.mean() * 0.9 and not seg[1] > seg[0] + 30:
                bars.append(False)                     # an empty bar: darker than the panel between bars, not green
            else:
                bars.append(None)                      # washed out (death screen, banner): not readable
        # bought tiers fill from the bottom: a green bar above a non-green one is not a valid read
        if None in bars or bars[1] and not bars[0] or bars[2] and not bars[1]:
            out.append(None)
        else:
            out.append(sum(bars))
    return out


def board(a, dy, players):
    """{(team, index): [tiers]} for the players of a normal-layout reading."""
    res = {}
    for p in players:
        cx = TEAM_X0[p['team']] + PLAYER_DX * p['index']
        res[(p['team'], p['index'])] = board_column(a, cx, dy)
    return res


def _white(c):
    return c.mean() > 200 and np.ptp(c) < 40


def _close(c, ref, tol):
    return bool(np.all(np.abs(c - ref) <= tol))


def own_panel(a):
    """The local player's upgrade panel: {'tiers': [..], 'unlocked': [..], 'next_affordable': [..]} or None when
    the panel is not open / not readable. Per column: tier (0-3) or None, unlocked True/False/None."""
    cells = [[None] * 4 for _ in PANEL_Y]
    for c, x in enumerate(PANEL_X):
        gaps = [np.median(a[y - 1:y + 2, x - 40:x - 25].reshape(-1, 3).astype(np.int32), 0) for y in PANEL_GAPS]
        pills = [np.median(a[y - 3:y + 4, x - 40:x - 25].reshape(-1, 3).astype(np.int32), 0) for y in PANEL_Y]
        if all(_white(p) for p in pills + gaps[1:3]):
            for r in range(3):
                cells[r][c] = 'U'                   # one white UNLOCK block over the column: locked, unlockable
            continue
        covered = not all(_close(g, PANEL_BG, 7) for g in gaps)
        for r, p in enumerate(pills):
            if covered:
                cells[r][c] = '?'                   # something lies over the column: not read
            elif _close(p, PILL_BOUGHT, 12):
                cells[r][c] = 'B'
            elif _close(p, PILL_OPEN, 8):
                cells[r][c] = 'O'
            elif p.mean() > 150 and p[1] >= p[0]:
                cells[r][c] = 'A'                   # drawn bright (pale or light green, white): affordable now
            elif _close(p, PANEL_BG, 7):
                cells[r][c] = '-'                   # no pill (locked column)
            else:
                cells[r][c] = '?'
    tiers, unlocked, afford = [], [], []
    seen = 0
    for c in range(4):
        col = [cells[r][c] for r in range(3)]       # T1, T2, T3
        if '?' in col:
            tiers.append(None); unlocked.append(None); afford.append(None)
            continue
        seen += 1
        if col == ['U', 'U', 'U']:
            tiers.append(0); unlocked.append(False); afford.append(True)
            continue
        if col == ['-', '-', '-']:
            tiers.append(0); unlocked.append(False); afford.append(False)
            continue
        if '-' in col:
            tiers.append(None); unlocked.append(None); afford.append(None)
            continue
        n = 0
        while n < 3 and col[n] == 'B':
            n += 1
        if any(x == 'B' for x in col[n:]):
            tiers.append(None); unlocked.append(None); afford.append(None)
            continue
        tiers.append(n); unlocked.append(True); afford.append(n < 3 and col[n] == 'A')
    if seen < 2:
        return None
    return {'tiers': tiers, 'unlocked': unlocked, 'next_affordable': afford, 'cells': cells,
            'method': 'program:pixel (upgrade panel pills)'}
