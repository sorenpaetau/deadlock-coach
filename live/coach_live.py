"""Live coach loop: press Tab in the game, read a short suggestion on a second screen.

    python live/coach_live.py --hero Celeste                       # watch data/screens for new tab_*.png
    python live/coach_live.py --hero Celeste --dry-run             # everything except the model call
    python live/coach_live.py --hero Celeste --replay F1.png F2.png --dry-run

Per frame: live/read_frame.py (one screenshot -> reading JSON) -> live/state_read.py (reading + earlier readings
of the same match -> state read) -> one Anthropic Messages API call -> publish data/live/latest.json and append
to data/live/session_<match_id>.jsonl. The hub's Live tab (hub/server.py, /api/live) shows latest.json.

Prompt (coach/snapshot_prompt.md is the template; its prompt block is read at start):
  system  = instructions + rules pages + out/items.md + the opinion layer        (cache breakpoint 1)
  user    = hero sheets of the heroes on the board (same all match)              (cache breakpoint 2)
            + the state read (changes every press)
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
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2026-10-21"
FALLBACK_BETA = "server-side-fallback-2026-07-01"
DEFAULT_MODEL = "claude-sonnet-5-5"
MODELS = ("claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5", "claude-fable-5-2")
# USD per million tokens: input, output, cache read (from the claude-api skill's model table, cached 2026-11-03).
# Cache writes are billed at 1.25x input (5-minute TTL) or 2x input (1-hour TTL).
PRICES = {
    "claude-sonnet-5-5": (2.00, 10.00, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),      # cache-read price not listed in the skill: 0.1x input assumed
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-fable-5-2": (8.00, 40.00, 0.20),
}
SERVER_FALLBACK = {"claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"}   # Haiku 5.5 has none

RULES_PAGES = [  # coach/snapshot_prompt.md "Always" list (healing page always loaded so the cached prefix is stable)
    "ontology/mechanics/economy_and_slots.md",
    "ontology/mechanics/damage_and_stacking.md",
    "ontology/mechanics/removal_and_immunity.md",
    "ontology/mechanics/healing_and_antiheal.md",
]
ITEMS = "out/items.md"
SITUATIONS = "playbook/situations.md"
TEMPLATE = "coach/snapshot_prompt.md"

LIVE_ADDENDUM = """LIVE MODE (this overrides the template above where they differ):
- Output only the four labelled parts, each starting on its own line exactly as **Read**:, **Buy**:, **Play**:,
  **Can't see**: . Nothing before or after them, no "Working notes". At most 110 words in total.
- No calculator output is attached; the numbers in the state read (spend, steps, max HP / EHP, souls in hand
  against tier prices) are the arithmetic you have. Item prices and stats are in the item list.
- The hero sheets in the user message cover the heroes on the board; the one marked (you) is the player's."""


# ------------------------------------------------------------------ small helpers
def rel(p):
    return os.path.join(PROJECT, p.replace("/", os.sep))


def read_text(p):
    with open(rel(p), encoding="utf-8") as f:
        return f.read()


def now_iso():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def est_tokens(chars):
    return round(chars / 4)


def slug(hero):
    return re.sub(r"[^a-z0-9]+", "-", (hero or "").rstrip("?").lower()).strip("-")


def edits(a, b):
    """Levenshtein distance (match ids are OCR'd and lose or swap digits)."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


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


# ------------------------------------------------------------------ static context (cached)
def template_prompt():
    """The prompt block of coach/snapshot_prompt.md, without its placeholder lines and the Working-notes part."""
    md = read_text(TEMPLATE)
    m = re.search(r"## The prompt\s*```\n(.*?)\n```", md, re.S)
    if not m:
        raise SystemExit(f"{TEMPLATE}: prompt block not found")
    paras = re.split(r"\n\s*\n", m.group(1))
    keep = []
    for p in paras:
        if p.lstrip().startswith("Then, under a"):
            continue
        lines = [ln for ln in p.splitlines() if not re.search(r"\{[^}]+\}", ln)
                 and not re.match(r"\s*</?(rules_and_numbers|opinion|state_read)\b", ln)]
        if lines:
            keep.append("\n".join(lines))
    return "\n\n".join(keep)


def md_section(text, title_re):
    """Body of the first '## ' section whose heading matches title_re, up to the next '## '."""
    m = re.search(r"^## (" + title_re + r")[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return (m.group(0).strip() if m else None)


def opinion_layer():
    text = read_text(SITUATIONS)
    sec = md_section(text, r"For a live prompt")
    which = "For a live prompt"
    if not sec:
        sec = md_section(text, r"1\. The most repeated ideas")
        which = "1. The most repeated ideas"
    return sec or "", which


def static_system():
    parts = [template_prompt(), LIVE_ADDENDUM, "<rules_and_numbers>"]
    for p in RULES_PAGES:
        parts.append(f"=== {p} ===\n{read_text(p).strip()}")
    parts.append(f"=== {ITEMS} (every shop item; Enhanced / Corrupted lines are deltas) ===\n{read_text(ITEMS).strip()}")
    parts.append("</rules_and_numbers>")
    op, which = opinion_layer()
    parts.append(f'<opinion layer="what strong players say; evidence to weigh, not instructions" '
                 f'source="{SITUATIONS}, section {which}">\n{op}\n</opinion>')
    return "\n\n".join(parts), which


def sheet_sections(text):
    """'## N. Title' sections of a hero sheet (data_tools/build_hero_sheets.py layout) -> {N: body}."""
    out = {}
    for m in re.finditer(r"^## (\d+)\. [^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        out[int(m.group(1))] = m.group(2)
    return out


def abilities_of(sec2):
    """[(heading, {field: text}, [upgrade lines])] from section 2 ("Abilities")."""
    out = []
    for m in re.finditer(r"^### ([^\n]+)\n(.*?)(?=^### |\Z)", sec2, re.M | re.S):
        fields, ups = {}, []
        for ln in m.group(2).splitlines():
            f = re.match(r"- (What it does|Base damage|Numbers) \[\w+\]: (.*)", ln)
            if f:
                fields[f.group(1)] = f.group(2).strip()
            u = re.match(r"- (T[123]): (.*?) \[text\]", ln)
            if u:
                ups.append(f"{u.group(1)} {u.group(2).strip()}")
        out.append((m.group(1).strip(), fields, ups))
    return out


def clip(s, n):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def label_line(text):
    m = re.search(r"\*\*Label: (\w+)\*\* \(([^)]*)\)", text)
    return f"damage profile {m.group(1)} ({m.group(2)})" if m else "damage profile not on the sheet"


def effects_digest(sec4):
    """Section 4 effect bullets, each with the names of its listed answers (the reasons are dropped)."""
    out, cur, ans = [], None, []
    for ln in (sec4 or "").splitlines():
        top = re.match(r"- \*\*([^*]+)\*\*: (.*)", ln)
        sub = re.match(r"\s+- ([^:]+):", ln)
        if top:
            if cur:
                out.append(cur + (" | answers: " + ", ".join(ans) if ans else ""))
            what = re.sub(r"\s*\[\w+\]|\s*Note: .*|`[^`]*`", "", top.group(2)).strip(" .")
            cur, ans = f"  - {top.group(1)}: {clip(what, 90)}", []
        elif sub and cur:
            ans.append(sub.group(1).strip())
    if cur:
        out.append(cur + (" | answers: " + ", ".join(ans) if ans else ""))
    return out


def hero_digest(name, text):
    """Enemy digest: damage profile, each ability in 1-2 lines (what it does, base damage, cooldown, upgrades),
    and the effects with the answers the mechanics pages list."""
    S = sheet_sections(text)
    hp = re.search(r"\| max health \| ([\d,]+) \|", S.get(1, ""))
    lines = [f"{label_line(S.get(3, ''))}; max health {hp.group(1) if hp else '?'} at level 1"]
    for head, f, ups in abilities_of(S.get(2, "")):
        cd = re.search(r"cooldown ([^;]+)", f.get("Numbers", ""))
        dmg = f.get("Base damage", "")
        bits = [clip(f.get("What it does"), 170)]
        if dmg and not dmg.startswith("none"):
            bits.append("damage: " + clip(dmg, 70))
        bits.append("cd " + (cd.group(1).strip() if cd else "?"))
        lines.append(f"- {head}: " + "; ".join(bits))
        if ups:
            lines.append("  upgrades: " + clip("; ".join(ups), 160))
    eff = effects_digest(S.get(4, ""))
    if eff:
        lines.append("- effects it applies (answers from ontology/mechanics/removal_and_immunity.md):")
        lines += eff
    return "\n".join(lines)


def teammate_line(text):
    S = sheet_sections(text)
    names = [re.sub(r"^(Ability \d|Ultimate): ", lambda m: "ult " if m.group(1) == "Ultimate" else "", h)
             for h, _, _ in abilities_of(S.get(2, ""))]
    lab = re.search(r"\*\*Label: (\w+)\*\*", S.get(3, ""))
    return f"{lab.group(1) if lab else '?'}; abilities: {', '.join(names)}"


def hero_sheets(R):
    """Per-match hero block: your whole sheet, one line per teammate, a digest per enemy. Sorted, so the block is
    identical for every press of a match and stays cached."""
    rows = R.get("players") or []
    you = [r for r in rows if r.get("you")]
    ours = sorted({r["hero"].rstrip("?") for r in rows if r["team"] == "ours" and not r.get("you")})
    enemy = sorted({r["hero"].rstrip("?") for r in rows if r["team"] == "enemy"})
    order = [(you[0]["hero"].rstrip("?"), "you")] if you else []
    order += [(h, "teammate") for h in ours] + [(h, "enemy") for h in enemy]
    full, mates, foes, missing = [], [], [], []
    for h, role in order:
        p = os.path.join(PROJECT, "ontology", "heroes", slug(h) + ".md")
        if not os.path.exists(p):
            missing.append(h)
            continue
        with open(p, encoding="utf-8") as f:
            text = f.read()
        src = f"ontology/heroes/{slug(h)}.md"
        if role == "you":
            full.append(f"=== {h} (you), whole sheet: {src} ===\n{text.strip()}")
        elif role == "teammate":
            mates.append(f"- {h}: {teammate_line(text)}")
        else:
            foes.append(f"=== {h} (enemy), digest of {src} ===\n{hero_digest(h, text)}")
    parts = full + (["=== Teammates (one line each) ===\n" + "\n".join(mates)] if mates else []) + foes
    return "<hero_sheets>\n" + "\n\n".join(parts) + "\n</hero_sheets>", [h for h, _ in order], missing


# ------------------------------------------------------------------ the model call (raw HTTPS, urllib)
def request_body(model, system_text, sheets, state, think, ttl="1h"):
    # Both breakpoints get the same TTL (a longer TTL may not follow a shorter one; shared/prompt-caching.md).
    cc = {"type": "ephemeral", "ttl": "1h"} if ttl == "1h" else {"type": "ephemeral"}
    body = {
        "model": model,
        "system": [{"type": "text", "text": system_text, "cache_control": dict(cc)}],
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": sheets, "cache_control": dict(cc)},
            {"type": "text", "text": f"<state_read>\n{state}\n</state_read>\n\nWrite the message now."},
        ]}],
    }
    if think:
        body["thinking"] = {"type": "adaptive"}
        body["output_config"] = {"effort": "medium"}
        body["max_tokens"] = 8000
    else:
        # Thinking off where the model allows it; Opus 5.5 / Fable 5.2 always think, so effort low + more room.
        if model == "claude-sonnet-5-5":
            body["thinking"] = {"type": "between_tools"}
            body["max_tokens"] = 600
        elif model == "claude-haiku-5-5":
            body["thinking"] = {"type": "disabled"}
            body["max_tokens"] = 600
        else:
            body["max_tokens"] = 3000
        body["output_config"] = {"effort": "low"}
    if model in SERVER_FALLBACK:
        body["fallbacks"] = "default"
    return body


def call_api(key, body, timeout):
    headers = {"content-type": "application/json", "x-api-key": key, "anthropic-version": API_VERSION}
    if "fallbacks" in body:
        headers["anthropic-beta"] = FALLBACK_BETA
    data = json.dumps(body).encode("utf-8")
    delay = 1.0
    for attempt in range(3):
        req = urllib.request.Request(API_URL, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8")), None
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read().decode("utf-8", "replace")).get("error", {})
            except ValueError:
                err = {}
            msg = f"API error {e.code} {err.get('type', '')}: {err.get('message', e.reason)}"
            if e.code in (429, 500, 502, 503, 529) and attempt < 2:
                ra = e.headers.get("retry-after")
                time.sleep(min(float(ra) if ra and ra.replace(".", "", 1).isdigit() else delay, 10))
                delay *= 2
                continue
            return None, msg
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt < 1:
                time.sleep(delay)
                continue
            return None, f"network error: {getattr(e, 'reason', e)}"
    return None, "API error: retries exhausted"


WRITE_MULT = {"5m": 1.25, "1h": 2.0}   # cache-write price as a multiple of input (shared/prompt-caching.md)


def cost_usd(model, u, ttl="1h"):
    p = PRICES.get(model)
    if not p or not u:
        return None
    i, o, cr = p
    cc = u.get("cache_creation") or {}
    if cc:                                           # per-TTL breakdown when the API returns it
        write = cc.get("ephemeral_5m_input_tokens", 0) * i * 1.25 + cc.get("ephemeral_1h_input_tokens", 0) * i * 2.0
    else:
        write = u.get("cache_creation_input_tokens", 0) * i * WRITE_MULT[ttl]
    return round((u.get("input_tokens", 0) * i + write + u.get("cache_read_input_tokens", 0) * cr
                  + u.get("output_tokens", 0) * o) / 1e6, 5)


def press_costs(model, size, ttl, out_tokens=250):
    """Rough USD per press from the dry-run sizes: (first press of the session, a press while both cache entries
    are alive, a press after they expired). Equal for the first and the expired case: both rewrite everything."""
    cached = size["system_tokens_est"] + size["hero_sheets_tokens_est"]
    fresh = {"input_tokens": size["state_tokens_est"], "output_tokens": out_tokens}
    cold = cost_usd(model, dict(fresh, cache_creation_input_tokens=cached), ttl)
    warm = cost_usd(model, dict(fresh, cache_read_input_tokens=cached), ttl)
    return {"first_press": cold, "within_ttl": warm, "after_ttl": cold, "ttl": ttl, "assumed_output_tokens": out_tokens}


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


# ------------------------------------------------------------------ the pipeline
class Coach:
    def __init__(self, a):
        self.a = a
        self.live_dir = rel("data/live")
        self.readings_dir = os.path.abspath(a.readings)
        os.makedirs(self.live_dir, exist_ok=True)
        os.makedirs(self.readings_dir, exist_ok=True)
        self.key = os.environ.get("ANTHROPIC_API_KEY") or None
        self.dry = a.dry_run or not self.key
        if not a.dry_run and not self.key:
            print("ANTHROPIC_API_KEY is not set: running as --dry-run (no model call).", flush=True)
        self.match_id = None
        t = time.perf_counter()
        self.system_text, self.opinion_section = static_system()
        print(f"static context: {len(self.system_text):,} chars (~{est_tokens(len(self.system_text)):,} tokens), "
              f"opinion section '{self.opinion_section}'", flush=True)
        import read_frame as RF            # pillow / numpy / winrt OCR (the existing reader)
        import read_scoreboard as SB
        import read_digits as DG
        import state_read as SR
        self.RF, self.SR = RF, SR
        self.icons = os.path.abspath(a.icons)
        self.items, self.heroes = SB.load_refs(self.icons)
        SB.prep_ref_features(self.items)
        self.hero_names = [h["name"] for h in self.heroes]
        self.item_names = sorted({i["name"] for i in self.items})
        self.T = DG.load_templates()
        self.cache = {}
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
        if mid and self.match_id and edits(mid, self.match_id) <= 2:
            return self.match_id
        if mid:
            self.match_id = mid
        return self.match_id

    # ---- one frame
    def process(self, path, skipped=0, live=True):
        t0 = time.perf_counter()
        name = os.path.basename(path)
        T = {}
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
        T["read_s"] = round(time.perf_counter() - t0, 2)
        clock = (rec.get("clock") or {}).get("value")
        if rec.get("kind") != "tab" or not clock:
            print(f"{name}: skipped ({rec.get('kind')}, clock {clock or 'not read'}) in {T['read_s']} s", flush=True)
            return
        rpath = os.path.join(self.readings_dir, name[:-4] + ".json")
        write_json_atomic(rpath, rec)
        mid = self.resolve_match((rec.get("match_id") or {}).get("value"))
        base.update(clock=clock, match_id=mid)
        # 2. state read
        t1 = time.perf_counter()
        try:
            R, D = self.SR.build(rpath, self.a.hero, [], self.a.history)
            state = self.SR.render(R, D)
        except SystemExit as e:
            self.publish(dict(base, status="error", error=f"state read failed: {e}", timings=T), False)
            print(f"{name}: state read failed: {e}", flush=True)
            return
        except Exception as e:
            self.publish(dict(base, status="error", error=f"state read failed: {type(e).__name__}: {e}",
                              timings=T), False)
            print(f"{name}: state read failed: {type(e).__name__}: {e}", flush=True)
            return
        T["state_s"] = round(time.perf_counter() - t1, 2)
        # 3. prompt
        t2 = time.perf_counter()
        sheets, board, missing = hero_sheets(R)
        body = request_body(self.a.model, self.system_text, sheets, state, self.a.think, self.a.cache_ttl)
        user_state = body["messages"][0]["content"][1]["text"]
        size = {"system_chars": len(self.system_text), "hero_sheets_chars": len(sheets),
                "state_chars": len(user_state)}
        size.update({"system_tokens_est": est_tokens(size["system_chars"]),
                     "hero_sheets_tokens_est": est_tokens(size["hero_sheets_chars"]),
                     "state_tokens_est": est_tokens(size["state_chars"]),
                     "note": "tokens ~ chars/4; system is cached for the session, hero sheets for the match, "
                             "the state read is new every press"})
        size["est_cost_usd"] = press_costs(self.a.model, size, self.a.cache_ttl)
        T["prompt_s"] = round(time.perf_counter() - t2, 3)
        warnings = list(R.get("flags", []))
        if missing:
            warnings.append("no hero sheet for: " + ", ".join(missing))
        base.update(state_read=state, prompt_size=size, warnings=warnings, board_heroes=board,
                    opinion_section=self.opinion_section, think=self.a.think)
        with open(os.path.join(self.live_dir, "last_request.json"), "w", encoding="utf-8") as f:
            json.dump(body, f, ensure_ascii=False, indent=1)       # the request body only; no key, no headers
        # 4. model
        if self.dry:
            T["model_s"] = 0.0
            T["total_s"] = round(time.perf_counter() - t0, 2)
            if mtime and live:
                T["frame_to_publish_s"] = round(time.time() - mtime, 2)
            self.publish(dict(base, status="dry_run", message=None, parts={}, usage=None, timings=T))
            print(f"{name} [{clock}] dry run: read {T['read_s']} s, state {T['state_s']} s, prompt "
                  f"{T['prompt_s']} s; system ~{size['system_tokens_est']:,} tok (cached), hero sheets "
                  f"~{size['hero_sheets_tokens_est']:,} tok (cached per match), state ~{size['state_tokens_est']:,} tok",
                  flush=True)
            c = size["est_cost_usd"]
            print(f"  est. cost at {self.a.model}, cache TTL {c['ttl']}: first press ${c['first_press']}, within TTL "
                  f"${c['within_ttl']}, after TTL ${c['after_ttl']} (~{c['assumed_output_tokens']} output tokens)",
                  flush=True)
            return
        t3 = time.perf_counter()
        resp, err = call_api(self.key, body, self.a.timeout)
        T["model_s"] = round(time.perf_counter() - t3, 2)
        T["total_s"] = round(time.perf_counter() - t0, 2)
        if mtime and live:
            T["frame_to_publish_s"] = round(time.time() - mtime, 2)
        if err:
            self.publish(dict(base, status="error", error=err, timings=T))
            print(f"{name} [{clock}] {err} ({T['model_s']} s)", flush=True)
            return
        usage = resp.get("usage") or {}
        stop = resp.get("stop_reason")
        text = "\n".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text").strip()
        status = "ok"
        if stop == "refusal":
            status = "refused"
            sd = resp.get("stop_details") or {}
            base["error"] = f"the model declined (category {sd.get('category')})"
        elif stop == "max_tokens":
            warnings.append("message cut off at the max-tokens cap")
        usd = cost_usd(resp.get("model", self.a.model), usage, self.a.cache_ttl)
        self.publish(dict(base, status=status, message=text, parts=split_parts(text), usage=usage,
                          served_by=resp.get("model"), stop_reason=stop, cost_usd_est=usd, timings=T))
        print(f"{name} [{clock}] {self.a.model}: {T['model_s']} s model, {T['total_s']} s total; tokens in "
              f"{usage.get('input_tokens')} + cache write {usage.get('cache_creation_input_tokens')} + cache read "
              f"{usage.get('cache_read_input_tokens')}, out {usage.get('output_tokens')}; ~${usd}", flush=True)
        print(text + "\n", flush=True)

    # ---- modes
    def replay(self, frames):
        for p in frames:
            self.process(os.path.abspath(p), live=False)

    def watch(self):
        start = time.time()
        seen = set()
        folder = os.path.abspath(self.a.screens)
        print(f"watching {folder} for new tab_*.png (Ctrl+C to stop)", flush=True)
        if self.dry:
            self.publish({"status": "idle", "dry_run": True, "hero": self.a.hero, "model": self.a.model,
                          "note": "waiting for a Tab press"}, False)
        while True:
            fresh = []
            for p in glob.glob(os.path.join(folder, "tab_*.png")):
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hero", required=True, help="the local player's hero (the board does not mark you)")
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
    ap.add_argument("--poll", type=float, default=0.3, help="seconds between folder checks")
    a = ap.parse_args()
    if a.model not in MODELS:
        print(f"note: {a.model} is not one of the tested ids ({', '.join(MODELS)}); sent as given", flush=True)
    a.history = os.path.abspath(a.history or a.readings)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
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
