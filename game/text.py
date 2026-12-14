"""Game clock and name helpers: seconds <-> m:ss, capture times, slugs, edit distance. Standard library only.

The callers did not all format a clock the same way, and each keeps its own form through the keyword arguments
(rounded or truncated seconds, a sign for negative times or not, what None prints as).
"""
import re


def mmss(t, signed=True, trunc=False, none=None):
    """Seconds -> 'm:ss'. Default: rounded, '-0:05' for -5. signed=False: no sign handling (Python's floor
    division, so -5 -> '-1:55'). trunc=True: int() instead of round(); with signed=True the sign is taken before
    truncating ('-0:00' for -0.5). none: what None prints as (default: None is an error)."""
    if t is None and none is not None:
        return none
    if trunc:
        sign = "-" if signed and t < 0 else ""
        t = abs(int(t)) if signed else int(t)
    else:
        t = int(round(t))
        sign = "-" if signed and t < 0 else ""
        if signed:
            t = abs(t)
    return f"{sign}{t // 60}:{t % 60:02d}"


def clock_to_s(c):
    """'m:ss' -> seconds; None for an empty value. Raises ValueError on anything else."""
    if not c:
        return None
    m, s = c.split(":")
    return int(m) * 60 + int(s)


def parse_clock(c):
    """'m:ss' -> seconds, or None when the value is empty or not exactly digits:two digits."""
    if not c:
        return None
    m = re.fullmatch(r"(\d+):(\d\d)", c)
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def hms_to_s(hms):
    """A capture time of day 'hh:mm:ss' -> seconds since midnight."""
    h, m, s = (int(x) for x in hms.split(":"))
    return h * 3600 + m * 60 + s


def capture_s(rd):
    """Capture time of a reading in seconds, in an order that holds across midnight: its 'captured_epoch' (the file
    write time, kept by live/read_frame.py when it agrees with the file name), else the name's time of day."""
    return rd.get("captured_epoch") if rd.get("captured_epoch") is not None else hms_to_s(rd["captured"])


def slug(name, sep="-"):
    """'Lady Geist' -> 'lady-geist' (file names of hero pages, stats pages, icons); sep='_' for ids."""
    return re.sub(r"[^a-z0-9]+", sep, name.lower()).strip(sep)


def edits(a, b):
    """Levenshtein distance (OCR'd match ids lose or swap digits; names are matched within a few edits)."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]
