"""Live coach loop: press Tab in the game, read a short suggestion on a second screen.

    python live/coach_live.py --hero Celeste                       # watch data/screens for new tab_*.png
    python live/coach_live.py --hero Celeste --dry-run             # everything except the model call
    python live/coach_live.py --hero Celeste --replay F1.png F2.png --dry-run
    python live/coach_live.py --hero Celeste --buy-request data/screens/match2/shop_204853_065.png \\
        --history data/screens/match2/readings          # print the buy request for one saved shop frame
    python live/coach_live.py --list-sections                      # what a request can contain

Per frame: live/read_frame.py (one screenshot -> reading JSON) -> the match memory (live/match_state.py,
live/buy_memory.py, live/buy_moment.py) -> coach/snapshot.py (one record of the moment: facts, no prose) ->
coach/request.py (the mode's sections from coach/sections.py, behind the brief coach/briefs/live_buy.md) -> one
Anthropic Messages API call with the tool loop (coach/loop.py, coach/tools.py) -> publish data/live/latest.json and
append to data/live/session_<match_id>.jsonl. The hub's Live tab (hub/server.py, /api/live) shows latest.json.
Each request is saved with its Snapshot in <out-dir>/requests/ (<frame>.request.json, <frame>.snapshot.json).

A shop frame (shop_*.png, taken just after B) is mode live_buy; a Tab frame (tab_*.png) is mode live_tab (the
same sections; souls in hand from the HUD, the build from the match memory). `--with NAME` / `--without NAME`
add or drop a section for one run (the with-and-without experiment); `--list-sections` lists them.
Cache: the brief and the session sections go in the system block (cached for the session), the match sections
in the first user block (cached for the match), the turn sections in the second (new every press).
The API key is read only from the ANTHROPIC_API_KEY environment variable; it is never printed or written.
Without it the script says so once and runs as --dry-run. The only network call is to api.anthropic.com.

The script itself uses the standard library only; the frame reader it imports needs pillow, numpy and the
winrt OCR packages, as before.
"""
import argparse
import glob
import json
import os
import re
import sys
import time

if __name__ == "__main__" and not __package__:   # run by path: the repo root on the path, for the packages
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
from coach import tools as CT          # noqa: E402  (coach/tools.py, coach/loop.py)
from coach import loop as CL           # noqa: E402
from game import text as T             # noqa: E402
from game.errors import InputError, exits_on_input_error  # noqa: E402
from coach.api import (DEFAULT_MODEL, MODELS, call_api, cost_usd, press_costs)  # noqa: E402
from coach import snapshot as SNAP     # noqa: E402
from coach import sections as SEC      # noqa: E402
from coach import request as RQ        # noqa: E402


def rel(p):
    return os.path.join(PROJECT, p)


# ------------------------------------------------------------------ small helpers
def now_iso():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def est_tokens(chars):
    return round(chars / 4)


def write_json_atomic(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    for _ in range(20):                      # Windows: the hub may have the file open for a moment
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.05)
    os.replace(tmp, path)


def split_parts(text):
    """Pull the four labelled parts out of the message; anything unparsed stays in 'raw'."""
    out = {}
    # "**Read**: ...", "**Read:** ...", "Read: ...", optionally as a list item
    pat = re.compile(r"^[ \t]*(?:[-*][ \t]+)?(?:\*\*)?(Read|Buy|Play|Can.?t see)(?:\*\*)?[ \t]*:(?:\*\*)?[ \t]*",
                     re.I | re.M)
    marks = list(pat.finditer(text))
    for n, m in enumerate(marks):
        end = marks[n + 1].start() if n + 1 < len(marks) else len(text)
        label = m.group(1).lower()
        key = "cant_see" if label.startswith("can") else label
        out[key] = text[m.end():end].strip()
    return out


# ------------------------------------------------------------------ buy moments (shop frames)
def hero_api_id(D, hero):
    try:
        return (D.api_heroes or {}).get(D.find_hero(hero), {}).get("id")
    except InputError:
        return None


_DATA = None


def game_data():
    global _DATA
    if _DATA is None:
        from live import state_read as SR
        _DATA = SR.C.Data(SR.C.DEFAULT_DATA, SR.C.DEFAULT_API)
    return _DATA


def fold_tab_memory(st, rec, hero):
    """A Tab reading (after match_state.update) into the buy memory: clock offsets, ability tiers, slots, deaths,
    death panels, readable item lists. Never stops the coach."""
    from live import buy_memory as BMM
    try:
        BMM.fold_tab(st, rec, hero, game_data())
    except Exception as e:
        print(f"{rec.get('file')}: buy memory skipped: {type(e).__name__}: {e}", flush=True)


def shop_snapshot(rec, st, hero, history, last_tab=None):
    """Shop reading + match memory (changed in place) -> (Snapshot, info). The board state comes from the latest
    Tab reading captured before this frame (last_tab, else searched in `history`). Every game time is the memory's
    clock model (capture time - median offset of the last Tab reads)."""
    from live import buy_moment as BM
    from live import buy_memory as BMM
    cap = MS_cap(rec)
    tab = None
    if last_tab and os.path.exists(last_tab):
        tab = (None, last_tab, json.load(open(last_tab, encoding="utf-8")))
    elif history and cap is not None:
        tab = BM.latest_tab(history, cap, hero)
    if tab and not BMM.B(st)["clock_offs"] and history:
        # no Tab frame folded into this memory yet (a fresh offline run): take the offsets from the history folder
        for f in glob.glob(os.path.join(history, "tab_*.json")):
            try:
                BMM.note_clock(st, json.load(open(f, encoding="utf-8")))
            except (OSError, ValueError):
                pass
    clock, _ = BMM.game_time(st, rec)
    D = game_data()
    R = SNAP.tab_state(st, tab[1], hero, history) if tab else None
    BMM.fold_slots(st, rec, clock)            # the HUD under the shop is the player's own
    notes = BM.fold_shop(st, rec, clock)
    snap = SNAP.from_screen(st, rec, hero, R=R, D=D, tab=tab[2] if tab else None, hero_id=hero_api_id(D, hero))
    BM.moment(st, rec, R, clock, snap["me"]["items"])
    return snap, {"R": R, "clock": BMM.mmss(clock), "notes": notes + list((R or {}).get("flags") or [])}


def tab_snapshot(rec, st, hero, rpath, history):
    """A Tab reading (already folded into the memory) -> (Snapshot, R)."""
    R = SNAP.tab_state(st, rpath, hero, history)
    return SNAP.from_screen(st, rec, hero, R=R, D=game_data(), tab=rec), R


def MS_cap(rec):
    from live import match_state as MS
    return MS.cap_abs(rec) if rec and rec.get("captured") else None


def offline_memory(frame, hero, history, shop_readings=None, icons=None, upto=True):
    """For saved frames: read (or reuse) the frames of the folder of `frame` and fold them in capture order into a
    fresh memory: Tab readings from `history` (match_state roster + buy memory), shop frames (read and cached in
    <history>/shop, gitignored data/). Yields (shop reading, memory) at every shop frame with the shop open, up to
    `frame` when upto."""
    from live import read_frame as RF
    from live import read_scoreboard as SB
    from live import read_digits as DG
    from live import match_state as MS
    folder = os.path.dirname(os.path.abspath(frame)) if frame and frame.endswith(".png") else os.path.abspath(frame)
    shop_readings = shop_readings or os.path.join(history, "shop")
    os.makedirs(shop_readings, exist_ok=True)
    icons = icons or rel("data/icons")
    comps = MS.components_from_assets(rel("data/api_assets"))
    ev = []
    for f in glob.glob(os.path.join(history, "tab_*.json")):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if d.get("captured"):
            ev.append((MS.cap_abs(d), d.get("seq", 0), "tab", d))
    refs = None
    for f in sorted(glob.glob(os.path.join(folder, "shop_*.png"))):
        rp = os.path.join(shop_readings, os.path.basename(f)[:-4] + ".json")
        if not os.path.exists(rp) and time.time() - os.path.getmtime(f) < 3:
            continue                     # still being written by the capture
        if os.path.exists(rp):
            rec = json.load(open(rp, encoding="utf-8"))
        else:
            if refs is None:
                items, heroes = SB.load_refs(icons)
                SB.prep_ref_features(items)
                refs = (items, heroes, [h["name"] for h in heroes], sorted({i["name"] for i in items}),
                        DG.load_templates(), {})
            rec = RF.read_frame(f, icons, *refs)
            write_json_atomic(rp, rec)
        if rec.get("captured"):
            ev.append((MS.cap_abs(rec), rec.get("seq", 0), "shop", rec))
    if any(e[3].get("captured_epoch") is None for e in ev):
        # readings from an older reader without the file time: order them all by the name's time of day
        ev = [(T.hms_to_s(e[3]["captured"]), e[1], e[2], {k: v for k, v in e[3].items() if k != "captured_epoch"})
              for e in ev]
    ev.sort(key=lambda e: (e[0], e[1]))
    st = MS.new_state()
    stop = MS.cap_abs(json.load(open(os.path.join(shop_readings, os.path.basename(frame)[:-4] + ".json"),
                                  encoding="utf-8"))) if upto and frame.endswith(".png") and \
        os.path.exists(os.path.join(shop_readings, os.path.basename(frame)[:-4] + ".json")) else None
    from live import buy_memory as BMM
    pending = []                       # Tab readings of this match folded before the local player was known
    for cap, name, kind, d in ev:
        if stop is not None and cap > stop:
            break
        if kind == "tab":
            if d.get("kind") != "tab":
                continue
            before = st
            st, aug = MS.update(st, d, comps)
            if st is not before and before.get("frames"):
                pending = []           # a new match started: its own memory
            local_known(st, aug, hero, pending)
        elif d.get("kind") == "shop" and (d.get("shop") or {}).get("state"):
            yield d, st


def local_known(st, aug, hero, pending):
    """Detect the local player from this Tab reading; fold it into the buy memory as that hero (the --hero
    override wins). Readings seen before the player was known are kept in `pending` and folded once it is."""
    from live import buy_memory as BMM
    b = BMM.B(st)
    seen = BMM.detect_local(st, aug)
    use = hero or seen
    b["hero_override"] = hero
    b["hero_used"] = use
    if use is None:
        BMM.note_clock(st, aug)
        pending.append(aug)
        return
    for q in pending:
        fold_tab_memory(st, q, use)
    pending.clear()
    fold_tab_memory(st, aug, use)


def offline_buy_snapshot(frame, hero, history, shop_readings=None, icons=None):
    """For saved frames: (Snapshot, info) for the shop frame `frame`, with the memory built from every Tab and shop
    frame of the same match captured before it."""
    out = None
    from live import buy_memory as BMM
    for rec, st in offline_memory(frame, hero, history, shop_readings, icons):
        use = BMM.B(st).get("hero_used") or hero
        if not use:
            continue                   # local player not known yet at this shop moment
        last = BM_latest_tab_path(history, rec, use)
        out = shop_snapshot(rec, st, use, history, last)
        if rec.get("file") == os.path.basename(frame):
            break
    if out is None or out[0]["at"]["frame"] != os.path.basename(frame):
        raise InputError(f"{frame}: not a shop frame with the shop open")
    return out


def BM_latest_tab_path(history, rec, hero=None):
    from live import buy_moment as BM
    cap = MS_cap(rec)
    t = BM.latest_tab(history, cap, hero) if cap is not None else None
    return t[1] if t else None


def build_request(snap, mode, a, tools):
    """Snapshot -> (request parts, API body) for `mode`, with this run's --with / --without."""
    req = RQ.build(mode, SEC.Ctx(snap), a.with_, a.without)
    return req, RQ.body(req, a.model, a.think, a.cache_ttl, tools)


def prompt_size(req, tools, model, ttl):
    tchars = len(json.dumps(tools, ensure_ascii=False)) if tools else 0
    size = {"system_chars": len(req["system"]), "tools_chars": tchars, "hero_sheets_chars": len(req["match"]),
            "state_chars": len(req["turn"]), "sections": RQ.sizes(req)}
    size.update({"system_tokens_est": est_tokens(size["system_chars"]), "tools_tokens_est": est_tokens(tchars),
                 "hero_sheets_tokens_est": est_tokens(size["hero_sheets_chars"]),
                 "state_tokens_est": est_tokens(size["state_chars"]),
                 "note": "tokens ~ chars/4; tools + system (brief and session sections) are cached for the session, "
                         "the match sections (hero_sheets_*) for the match, the turn sections (state_*) are new every "
                         "press; each tool round adds one more request"})
    size["est_cost_usd"] = press_costs(model, size, ttl)
    return size


def save_request(folder, frame, snap, body):
    """<folder>/<frame>.snapshot.json and <frame>.request.json (the body only; no key, no headers)."""
    os.makedirs(folder, exist_ok=True)
    stem = os.path.join(folder, os.path.splitext(os.path.basename(frame))[0])
    SNAP.save(stem + ".snapshot.json", snap)
    with open(stem + ".request.json", "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False, indent=1)


def print_buy_request(a, out=None):
    """--buy-request: the whole request a model would get for one saved shop frame, as plain text (or JSON with
    --print-request). With `out` (a folder), the Snapshot is saved there as <frame>.snapshot.json."""
    snap, _ = offline_buy_snapshot(a.buy_request, a.hero, a.history, None, a.icons)
    tools = CT.bind(snap)[0] if a.tool_rounds > 0 else None
    req, body = build_request(snap, "live_buy", a, tools)
    if out:
        SNAP.save(os.path.join(out, os.path.basename(a.buy_request)[:-4] + ".snapshot.json"), snap)
    if a.print_request:
        print(json.dumps(body, ensure_ascii=False, indent=1))
        return req
    print("=== tools: " + (", ".join(t["name"] for t in tools) if tools else "none"))
    print(RQ.text(req), end="")
    return req


# ------------------------------------------------------------------ the pipeline
class Coach:
    def __init__(self, a):
        self.a = a
        self.live_dir = os.path.abspath(a.out_dir)
        self.readings_dir = os.path.abspath(a.readings)
        self.requests_dir = os.path.join(self.live_dir, "requests")
        os.makedirs(self.live_dir, exist_ok=True)
        os.makedirs(self.readings_dir, exist_ok=True)
        self.key = os.environ.get("ANTHROPIC_API_KEY") or None
        self.dry = a.dry_run or not self.key
        if not a.dry_run and not self.key:
            print("ANTHROPIC_API_KEY is not set: running as --dry-run (no model call).", flush=True)
        self.match_id = None
        t = time.perf_counter()
        self.tools = CT.definitions(bound=True) if a.tool_rounds > 0 else None   # the same every press: cached
        tchars = len(json.dumps(self.tools, ensure_ascii=False)) if self.tools else 0
        print(f"tools {tchars:,} chars (~{est_tokens(tchars):,} tokens), tool rounds {a.tool_rounds}; sections: "
              f"{', '.join(SEC.mode_sections('live_buy', a.with_, a.without))}", flush=True)
        from live import read_frame as RF            # pillow / numpy / winrt OCR (the existing reader)
        from live import read_scoreboard as SB
        from live import read_digits as DG
        from live import match_state as MS           # per-match memory: roster, match id, last good values (on disk)
        self.RF, self.MS = RF, MS
        self.state_path = os.path.join(self.readings_dir, "match_state.json")
        self.components = MS.components_from_assets(os.path.join(os.path.dirname(os.path.abspath(a.icons)), "api_assets"))
        self.icons = os.path.abspath(a.icons)
        self.items, self.heroes = SB.load_refs(self.icons)
        SB.prep_ref_features(self.items)
        self.hero_names = [h["name"] for h in self.heroes]
        self.item_names = sorted({i["name"] for i in self.items})
        self.T = DG.load_templates()
        self.cache = {}
        self.last_tab = None
        self.pending = []
        self.hero = a.hero
        print(f"reader loaded in {time.perf_counter() - t:.1f} s", flush=True)

    # ---- publishing
    def publish(self, rec, append=True):
        rec["published"] = now_iso()
        rec["published_ts"] = time.time()
        write_json_atomic(os.path.join(self.live_dir, "latest.json"), rec)
        if append:
            mid = rec.get("match_id") or "unknown"
            with open(os.path.join(self.live_dir, f"session_{mid}.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def resolve_match(self, mid):
        if mid and self.match_id and T.edits(mid, self.match_id) <= 2:
            return self.match_id
        if mid:
            self.match_id = mid
        return self.match_id

    # ---- one frame
    def process(self, path, skipped=0, live=True):
        t0 = time.perf_counter()
        name = os.path.basename(path)
        tm = {}
        base = {"frame": name, "hero": self.a.hero, "model": self.a.model, "dry_run": self.dry,
                "skipped_frames": skipped}
        try:
            mtime = os.path.getmtime(path)
        except OSError:
            mtime = None
        # 1. read the screenshot
        try:
            rec = self.RF.read_frame(path, self.icons, self.items, self.heroes, self.hero_names, self.item_names,
                                     self.T, self.cache)
        except Exception as e:                          # unreadable frame: publish, never crash
            self.publish(dict(base, status="error", error=f"frame not readable: {type(e).__name__}: {e}"), False)
            print(f"{name}: frame not readable: {e}", flush=True)
            return
        tm["read_s"] = round(time.perf_counter() - t0, 2)
        clock = (rec.get("clock") or {}).get("value")
        if rec.get("kind") == "shop":
            return self.process_shop(path, rec, base, tm, mtime, live, t0)
        if rec.get("kind") != "tab" or not clock:
            print(f"{name}: skipped ({rec.get('kind')}, clock {clock or 'not read'}) in {tm['read_s']} s", flush=True)
            return
        rpath = os.path.join(self.readings_dir, name[:-4] + ".json")
        # fold into the per-match memory (survives restarts): settled heroes, match id, values carried from earlier
        # frames where this one could not see them (each marked with the clock it was read at)
        st = None
        try:
            st, rec = self.MS.update(self.MS.load(self.state_path), rec, self.components)
            if st is not None:
                local_known(st, rec, self.a.hero, self.pending)
                self.hero = (st.get("buy") or {}).get("hero_used") or self.a.hero
                self.MS.save(self.state_path, st)
            for fl in (rec.get("memory") or {}).get("flags") or []:
                print(f"{name}: memory: {fl}", flush=True)
        except Exception as e:                          # the memory must never stop the coach
            print(f"{name}: match memory skipped: {type(e).__name__}: {e}", flush=True)
        write_json_atomic(rpath, rec)
        if not self.hero or any(((p.get("hero") or {}).get("value") or "").lower() == self.hero.lower()
                                for p in rec.get("players") or []):
            self.last_tab = rpath          # a frame that lost the names (banner) is not the state for the next shop
        mid = self.resolve_match((rec.get("match_id") or {}).get("carried") or (rec.get("match_id") or {}).get("value"))
        base.update(clock=clock, match_id=mid)
        # 2. the Snapshot of this moment
        t1 = time.perf_counter()
        try:
            if not self.hero:
                print(f"{name}: local player not settled yet from the screen (give --hero to set it)", flush=True)
                return
            if st is None:
                raise InputError("no match memory for this frame")
            snap, R = tab_snapshot(rec, st, self.hero, rpath, self.a.history)
        except (SystemExit, InputError) as e:
            self.publish(dict(base, status="error", error=f"state read failed: {e}", timings=tm), False)
            print(f"{name}: state read failed: {e}", flush=True)
            return
        except Exception as e:
            self.publish(dict(base, status="error", error=f"state read failed: {type(e).__name__}: {e}",
                              timings=tm), False)
            print(f"{name}: state read failed: {type(e).__name__}: {e}", flush=True)
            return
        tm["state_s"] = round(time.perf_counter() - t1, 2)
        board = [{"hero": p["hero"], "team": p["team"], "you": p.get("you", False)} for p in R.get("players") or []]
        self.answer(name, base, snap, "live_tab", tm, mtime, live, t0, list(R.get("flags", [])), board=board)

    # ---- one shop frame: the buy request
    def process_shop(self, path, rec, base, tm, mtime, live, t0):
        name = os.path.basename(path)
        rpath = os.path.join(self.readings_dir, name[:-4] + ".json")
        write_json_atomic(rpath, rec)
        if (rec.get("shop") or {}).get("state") is None:
            print(f"{name}: skipped (shop frame, but the shop is not open on it)", flush=True)
            return
        t1 = time.perf_counter()
        st = self.MS.load(self.state_path) or self.MS.new_state()
        try:
            if not self.hero:
                raise InputError("local player not settled yet from the screen (give --hero to set it)")
            snap, info = shop_snapshot(rec, st, self.hero, self.a.history, self.last_tab)
        except (SystemExit, InputError) as e:
            self.publish(dict(base, kind="buy", status="error", error=f"buy moment failed: {e}", timings=tm), False)
            print(f"{name}: buy moment failed: {e}", flush=True)
            return
        self.MS.save(self.state_path, st)
        tm["state_s"] = round(time.perf_counter() - t1, 2)
        base.update(kind="buy", clock=info["clock"])
        self.answer(name, base, snap, "live_buy", tm, mtime, live, t0, info["notes"])

    # ---- request, model, publish
    def answer(self, name, base, snap, mode, tm, mtime, live, t0, warnings, board=None):
        t2 = time.perf_counter()
        req, body = build_request(snap, mode, self.a, self.tools)
        size = prompt_size(req, self.tools, self.a.model, self.a.cache_ttl)
        tm["prompt_s"] = round(time.perf_counter() - t2, 3)
        save_request(self.requests_dir, name, snap, body)
        with open(os.path.join(self.live_dir, "last_request.json"), "w", encoding="utf-8") as f:
            json.dump(body, f, ensure_ascii=False, indent=1)       # the request body only; no key, no headers
        situation = SEC.SECTIONS["state.situation"]["fn"](SEC.Ctx(snap))
        base.update(state_read=situation, prompt_size=size, warnings=warnings, sections=req["sections"],
                    think=self.a.think)
        if board is not None:
            base["board_heroes"] = board
        clock = base.get("clock")
        if self.dry:
            tm["model_s"] = 0.0
            tm["total_s"] = round(time.perf_counter() - t0, 2)
            if mtime and live:
                tm["frame_to_publish_s"] = round(time.time() - mtime, 2)
            self.publish(dict(base, status="dry_run", message=None, parts={}, usage=None, timings=tm,
                              tool_rounds_cap=self.a.tool_rounds))
            print(f"{name} [{clock}] {mode} dry run: read {tm['read_s']} s, state {tm['state_s']} s, request "
                  f"{tm['prompt_s']} s; tools ~{size['tools_tokens_est']:,} + system ~{size['system_tokens_est']:,} tok "
                  f"(cached), match ~{size['hero_sheets_tokens_est']:,} tok (cached per match), turn "
                  f"~{size['state_tokens_est']:,} tok", flush=True)
            c = size["est_cost_usd"]
            print(f"  est. cost at {self.a.model}, cache TTL {c['ttl']}: first press ${c['first_press']}, within TTL "
                  f"${c['within_ttl']}, after TTL ${c['after_ttl']} (~{c['assumed_output_tokens']} output tokens)"
                  + (f"; each tool round adds ~${c['per_tool_round']} (cap {self.a.tool_rounds} rounds)"
                     if c["per_tool_round"] is not None else "; no tools"), flush=True)
            print("  request outline (render order):\n    " + CL.describe_request(body).replace("\n", "\n    "),
                  flush=True)
            if self.a.print_request:
                print(json.dumps(body, ensure_ascii=False, indent=1), flush=True)
            return
        t3 = time.perf_counter()
        rounds_t = []
        res = CL.tool_loop(body, lambda b: call_api(self.key, b, self.a.timeout), CT.bind(snap)[1],
                           max_tool_rounds=self.a.tool_rounds, tail_ttl="5m" if self.tools else None,
                           on_round=lambda n, s, r, e: rounds_t.append(s))
        tm["model_s"] = round(time.perf_counter() - t3, 2)
        tm["model_rounds_s"] = rounds_t
        tm["total_s"] = round(time.perf_counter() - t0, 2)
        if mtime and live:
            tm["frame_to_publish_s"] = round(time.time() - mtime, 2)
        calls = [{k: c[k] for k in ("round", "name", "input", "is_error", "chars", "seconds")} for c in res["calls"]]
        if res["error"] and not res["text"]:
            self.publish(dict(base, status="error", error=res["error"], timings=tm, tool_calls=calls,
                              requests=res["requests"]))
            print(f"{name} [{clock}] {res['error']} ({tm['model_s']} s, {res['requests']} request(s))", flush=True)
            return
        usage = res["usage"]
        text = res["text"]
        status = "ok"
        if res["status"] == "refused":
            status = "refused"
            sd = (res["last_response"] or {}).get("stop_details") or {}
            base["error"] = f"the model declined (category {sd.get('category')})"
        elif res["status"] == "max_tokens":
            warnings.append("message cut off at the max-tokens cap")
        if res["forced_final"]:
            warnings.append("the model asked for more tools than the cap; it was made to answer without them")
        if res["error"]:
            warnings.append(res["error"])
        served = res["served_by"] or self.a.model
        usd = sum(cost_usd(served, u, self.a.cache_ttl) or 0 for u in res["usages"])
        self.publish(dict(base, status=status, message=text, parts=split_parts(text), usage=usage,
                          usage_per_request=res["usages"], requests=res["requests"], tool_rounds=res["tool_rounds"],
                          tool_rounds_cap=self.a.tool_rounds, tool_calls=calls, served_by=served,
                          stop_reason=res["stop_reason"], cost_usd_est=round(usd, 5), timings=tm))
        print(f"{name} [{clock}] {mode} {self.a.model}: {tm['model_s']} s model ({res['requests']} request(s), "
              f"{len(calls)} tool call(s): {', '.join(c['name'] for c in calls) or 'none'}), {tm['total_s']} s total; "
              f"tokens in {usage.get('input_tokens')} + cache write {usage.get('cache_creation_input_tokens')} + "
              f"cache read {usage.get('cache_read_input_tokens')}, out {usage.get('output_tokens')}; ~${usd:.4f}",
              flush=True)
        print(text + "\n", flush=True)

    # ---- modes
    def replay(self, frames):
        for p in frames:
            self.process(os.path.abspath(p), live=False)

    def watch(self):
        start = time.time()
        seen = set()
        folder = os.path.abspath(self.a.screens)
        print(f"watching {folder} for new tab_*.png and shop_*.png (Ctrl+C to stop)", flush=True)
        if self.dry:
            self.publish({"status": "idle", "dry_run": True, "hero": self.a.hero, "model": self.a.model,
                          "note": "waiting for a Tab press"}, False)
        while True:
            fresh = []
            for p in glob.glob(os.path.join(folder, "tab_*.png")) + glob.glob(os.path.join(folder, "shop_*.png")):
                if p in seen:
                    continue
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                if st.st_mtime < start:
                    seen.add(p)
                    continue
                fresh.append((st.st_mtime, p, st.st_size))
            if fresh:
                fresh.sort()
                _, newest, size = fresh[-1]
                time.sleep(0.25)                          # let the capture finish writing
                try:
                    if os.path.getsize(newest) != size:
                        continue
                except OSError:
                    continue
                for _, p, _ in fresh:
                    seen.add(p)
                self.process(newest, skipped=len(fresh) - 1)  # frames that came in meanwhile: newest only
            else:
                time.sleep(self.a.poll)


@exits_on_input_error
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hero", default=None,
                    help="the local player's hero; default: read from the screen (own HUD items and upgrade panel "
                         "against the board columns), this overrides it")
    ap.add_argument("--screens", default=rel("data/screens"), help="folder capture_tab.ps1 writes to")
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"one of {', '.join(MODELS)} (default {DEFAULT_MODEL})")
    ap.add_argument("--dry-run", action="store_true", help="everything except the model call")
    ap.add_argument("--think", action="store_true", help="allow adaptive thinking (slower, more tokens)")
    ap.add_argument("--cache-ttl", choices=("5m", "1h"), default="1h",
                    help="prompt-cache lifetime for both cache points (default 1h: presses are often > 5 min apart)")
    ap.add_argument("--replay", nargs="+", metavar="FRAME", help="run the pipeline on these frames in order")
    ap.add_argument("--icons", default=rel("data/icons"))
    ap.add_argument("--readings", default=rel("data/live/readings"), help="where this run writes its readings")
    ap.add_argument("--history", default=None,
                    help="folder of earlier readings of the same match (default: the --readings folder)")
    ap.add_argument("--timeout", type=float, default=60.0, help="seconds per API request")
    ap.add_argument("--tool-rounds", type=int, default=2,
                    help="rounds of tool calls the model may make before it must answer (default 2; 0 = no tools)")
    ap.add_argument("--out-dir", default=rel("data/live"),
                    help="where latest.json, session_<match>.jsonl, last_request.json and requests/ go (the hub "
                         "reads data/live)")
    ap.add_argument("--print-request", action="store_true", help="with --dry-run: print the whole request JSON")
    ap.add_argument("--poll", type=float, default=0.3, help="seconds between folder checks")
    ap.add_argument("--buy-request", metavar="SHOP_FRAME",
                    help="print the buy request for one saved shop frame (needs --history: that match's Tab readings); "
                         "with --print-request as JSON. No model call.")
    RQ.add_arguments(ap)
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    if a.list_sections:
        print(SEC.list_sections())
        return
    try:
        SEC.mode_sections("live_buy", a.with_, a.without)
    except KeyError as e:
        raise InputError(str(e))
    if a.model not in MODELS:
        print(f"note: {a.model} is not one of the tested ids ({', '.join(MODELS)}); sent as given", flush=True)
    a.history = os.path.abspath(a.history or a.readings)
    if a.buy_request:
        print_buy_request(a)
        return
    coach = Coach(a)
    try:
        if a.replay:
            coach.replay(a.replay)
        else:
            coach.watch()
    except KeyboardInterrupt:
        print("stopped", flush=True)


if __name__ == "__main__":
    main()
