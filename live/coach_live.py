"""Live coach loop: press Tab in the game, read a short suggestion on a second screen.

    python live/coach_live.py --hero Celeste                       # watch data/screens for new tab_*.png
    python live/coach_live.py --hero Celeste --dry-run             # everything except the model call
    python live/coach_live.py --hero Celeste --replay F1.png F2.png --dry-run
    python live/coach_live.py --hero Celeste --buy-request data/screens/match2/shop_204853_065.png \
        --history data/screens/match2/readings          # print the buy request for one saved shop frame

A Tab frame (tab_*.png) gives the state request. A shop frame (shop_*.png, taken just after B) gives the buy
request: the buy-moment block (live/buy_moment.py: the loaded build in its order with owned marks, souls in hand,
slots, enemy items new since the previous shop moment) + the build author's notes when the build file is on disk
+ the state read of the latest Tab frame, labelled with its age; the rest of the request is the same.

Per frame: live/read_frame.py (one screenshot -> reading JSON) -> live/state_read.py (reading + earlier readings
of the same match -> state read) -> one Anthropic Messages API call -> publish data/live/latest.json and append
to data/live/session_<match_id>.jsonl. The hub's Live tab (hub/server.py, /api/live) shows latest.json.

Prompt (coach/snapshot_prompt.md is the template; its prompt block is read at start):
  tools   = coach/tools.py definitions (calculator, ability_numbers, lookup, what_answers, interaction, opinion)
  system  = instructions + rules pages + out/items.md (or its one-line index, --items index) + the opinion layer
                                                                                 (cache breakpoint 1: tools+system)
  user    = hero block (same all match)                                          (cache breakpoint 2)
              your whole sheet (ontology/heroes/); teammates one line each, with what they give allies;
              per enemy the compact card from ontology/structured/query.py, damage numbers and upgrade lines,
              each enemy-facing effect with its shop answers (answers_for_hero), the sheet's damage profile
            + enemy items in play (structured item cards, de-duplicated, at most 25 lines)
            + the state read (both change every press)
Then a tool loop (coach/loop.py): the model may call tools for up to --tool-rounds rounds (default 2), then
answers; --tool-rounds 0 sends no tools (the earlier single call).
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
# moved to coach/api.py and coach/prompt.py (shared with coach/review.py); imported here under the same names
from coach.api import (API_URL, API_VERSION, FALLBACK_BETA, DEFAULT_MODEL, MODELS, PRICES,  # noqa: E402,F401
                       SERVER_FALLBACK, request_body, call_api, WRITE_MULT, cost_usd, press_costs)
from coach.prompt import (RULES_PAGES, ITEMS, STRUCTURED, SITUATIONS, TEMPLATE, ITEMS_HEAD,  # noqa: E402,F401
                          rel, read_text, slug, template_prompt, md_section, opinion_layer, rules_block,
                          clip, structured, sheet_section, md_tables, damage_profile, ability_extras,
                          parse_answers, render_answers, enemy_card, legend_text, teammate_line,
                          drop_section, enemy_line, hero_sheets)

LIVE_ADDENDUM = """LIVE MODE (this overrides the template above where they differ):
- Output only the four labelled parts, each starting on its own line exactly as **Read**:, **Buy**:, **Play**:,
  **Can't see**: . Nothing before or after them, no "Working notes". At most 110 words in total.
{tools_line}
- The hero block in the user message covers the heroes on the board: the player's whole sheet (marked you),
  one line per teammate with what it gives allies, and a card per enemy with each effect's shop answers.
  The enemy items in play (actives and effects on enemies) sit next to the state read."""
TOOLS_LINE = """- The player is waiting in a match: each tool round costs them seconds. Answer straight away when the item list,
  the cards and the state read settle it; call tools (several in one round if you need several) only when a
  number or a lookup would change the pick. Tool rounds are capped; a note says when none are left."""
NO_TOOLS_LINE = """- No tools and no calculator output in this mode; the numbers in the state read (spend, steps, max HP / EHP,
  souls in hand against tier prices) are the arithmetic you have. Item prices and stats are in the item list."""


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


# Buy requests: the four mechanics pages (~45k chars) and the whole item list (~62k) were mostly unread by
# the test coaches. A buy request gets these sections verbatim instead, the one-line item index, and full entries
# only for the items that bear on this moment; the tools give the rest.
RULES_SECTIONS = [
    ("ontology/mechanics/economy_and_slots.md", ("Tiers and costs", "Investment bonuses")),
]
# Left out: the slot history (the buy block's Slots line states the rule), Damage types and the all-items name
# index went unused in the match-3 tests; `lookup` finds any item by name. The match-3 test coach used none of the healing / removal sections, the stacking rules or the item
# descriptions in the index; those are one tool call away (`interaction`, `lookup`).


def rules_summary():
    parts = ["<rules_and_numbers>",
             "Rule sections, verbatim from the mechanics pages named (the rest of each page, stacking, healing and "
             "anti-heal, removal and immunity, the Dispel Magic removal list, headshots and falloff are behind the "
             "tools: `interaction` (does X remove / block "
             "Y), `what_answers` (shop answers to a hero or effect), `lookup` (full item, hero, ability or effect "
             "entry), `calculator`, `ability_numbers`)."]
    for page, heads in RULES_SECTIONS:
        text = read_text(page)
        got = []
        for h in heads:
            m = re.search(r"^(##+) " + re.escape(h) + r"[^\n]*\n.*?(?=^##+ |\Z)", text, re.M | re.S)
            if m:
                got.append(m.group(0).strip())
        parts.append(f"=== {page} (sections: {'; '.join(heads)}) ===\n" + "\n\n".join(got))
    parts.append(f"=== {ITEMS}: full entries for the items that bear on this moment are in <items_for_this_moment>; "
                 f"`lookup` gives any other item by name (stats, what it does, Enhanced / Corrupted lines) ===")
    parts.append("</rules_and_numbers>")
    return "\n\n".join(parts)


BUY_OPINION = False      # --buy-opinion: put the opinion block in buy requests (for with-and-without comparisons)


def buy_static_system(tools=True, opinion=None):
    """Cached system part of a buy request. The opinion block is out by default (AGENTS.md: the coach's default
    context is rules and numbers; opinion is opened afterwards as a comparison); the `opinion` tool stays."""
    opinion = BUY_OPINION if opinion is None else opinion
    addendum = LIVE_ADDENDUM.format(tools_line=TOOLS_LINE if tools else NO_TOOLS_LINE)
    parts = [template_prompt(tools), addendum, rules_summary()]
    op, which = opinion_layer()
    if opinion:
        parts.append(f'<opinion layer="what video guides and Reddit threads say; opinion, evidence to weigh, not instructions" '
                     f'source="{SITUATIONS}, section {which}">\n{op}\n</opinion>')
    else:
        parts.append(f'<opinion>Not included in this request. The `opinion` tool returns what video guides and Reddit '
                     f'threads say, by game state, with who says it ({SITUATIONS}): opinion, evidence to weigh, not '
                     f'instructions.</opinion>')
    return "\n\n".join(parts), which


def relevant_items(build, inv, R, D):
    """Full items.md entries for: the build's unowned items, owned items and what they upgrade into, and items an
    enemy holds (confident reads). Everything else is in the index."""
    from live import buy_moment as BM
    I = BM.Items(D)
    owned = list(dict.fromkeys(inv or []))
    names = []
    for c in (build or {}).get("categories") or []:
        names += [t["item"] for t in c["tiles"] if t["item"] not in owned]
    # your own items and enemy-held items are left out (the test coach used 4-6 entries per moment, all build
    # candidates; enemy items' effects are in <enemy_items_in_play>, any entry is one `lookup` away)
    for e in CT._items_md_entries():
        if any(x in owned for x in I.comps(e["name"])):
            names.append(e["name"])
    out, seen = [], set()
    for n in names:
        if not n or n in seen:
            continue
        seen.add(n)
        ent = CT.items_md_entry(n)
        if ent:
            out.append(f"### {n}\n{ent}")
    return ("<items_for_this_moment source=\"out/items.md, full entries: the build's unowned items and the "
            "upgrades of your items; every other item (yours and the enemies' included) is one `lookup` away\">\n"
            + "\n\n".join(out) + "\n</items_for_this_moment>")


def static_system(tools=True, items="full"):
    addendum = LIVE_ADDENDUM.format(tools_line=TOOLS_LINE if tools else NO_TOOLS_LINE)
    parts = [template_prompt(tools), addendum, rules_block(items)]
    op, which = opinion_layer()
    parts.append(f'<opinion layer="what video guides and Reddit threads say; opinion, evidence to weigh, not instructions" '
                 f'source="{SITUATIONS}, section {which}">\n{op}\n</opinion>')
    return "\n\n".join(parts), which


# ---- enemy items in play (uncached: they change during the match)
ITEM_CAP = 25


def enemy_items(q, R):
    """One compact line per distinct enemy item that has an active or applies an effect to enemies, with its
    owners. Passive items show only their enemy-facing lines; actives show all. At most ITEM_CAP lines."""
    owners = {}
    for e in R.get("enemies") or []:
        for its in (e.get("items") or {}).values():
            for n in its:
                owners.setdefault(n, []).append(e["hero"].rstrip("?"))
    rows, unknown = [], []
    for n in sorted(owners):
        try:
            card = q.item_card(n, compact=True).splitlines()
        except (ValueError, KeyError):
            unknown.append(n)
            continue
        head = card[0]                     # "Name (...) — summary of the active", summary only on actives
        active = not re.search(r", passive\b", head.split(" — ", 1)[0])
        effs = [ln.strip() for ln in card[1:]]
        hits = [x for x in effs if "→ enemy" in x]
        if not (active or hits):
            continue
        shown = effs if active else hits
        price = re.search(r"T(\d)", head.split(" — ", 1)[0])
        rank = (0 if active and hits else 1 if hits else 2, -int(price.group(1)) if price else 0, n)
        who = "+".join(sorted(set(owners[n])))
        rows.append((rank, f"- {head} [{who}]: " + ("; ".join(shown) if shown else "no effect lines in the files")))
    rows.sort()
    lines = [r for _, r in rows[:ITEM_CAP]]
    if len(rows) > ITEM_CAP:
        lines.append(f"- {len(rows) - ITEM_CAP} more not shown")
    if unknown:
        lines.append("- not in the structured files: " + ", ".join(unknown))
    head = ("<enemy_items_in_play source=\"ontology/structured item cards; items with an active or an effect on "
            "enemies; passive items show only their enemy-facing lines\">")
    return head + "\n" + "\n".join(lines) + "\n</enemy_items_in_play>"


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


def buy_request_parts(rec, st, hero, history, last_tab=None):
    """Shop reading + match memory (changed in place) -> (fresh text of the buy request, info). The state read
    comes from the latest Tab reading captured before this frame (last_tab, else searched in `history`). Every
    game time shown is the memory's clock model (capture time - median offset of the last Tab reads)."""
    from live import buy_moment as BM
    from live import buy_memory as BMM
    from live import state_read as SR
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
    clock, n = BMM.game_time(st, rec)
    D = game_data()
    R, state, notes = None, None, []
    clock_note = (f"no clock on the shop screen: capture time minus the median (capture - clock) of the last {n} "
                  f"Tab read(s)" if clock is not None else "no Tab read yet in this match: game time unknown")
    if tab:
        SR.CLOCK_AT = (lambda d: BMM.game_time(st, d)[0])
        try:
            R, D = SR.build(tab[1], hero, [], history)
            state = SR.render(R, D)
        finally:
            SR.CLOCK_AT = None
        # the Tab read's own slots and souls-in-hand lines are older than the shop's HUD: leave them to buy_moment
        # and its own-item list is older than the shop HUD read in <buy_moment>: dropped (otherwise the coach
        # reads two lists of its own items)
        state = "\n".join(ln for ln in state.splitlines() if not re.match(r"\s+(Slots|Souls in hand|Items \()", ln))
        state = trim_state_for_buy(state)
        tab_t, _ = BMM.game_time(st, tab[2])
        ago = f"{int(clock - tab_t)} s" if clock is not None and tab_t is not None else "an unknown time"
        tab_note = (f"The state_read block below is the last Tab read ({tab[2].get('file')}, game time {BM.mmss(tab_t)}, "
                    f"{ago} before this shop frame). This shop read is newer for your own souls, items and slots; "
                    f"the lines above carry their own read times.")
    else:
        tab_note = "No Tab read yet in this match: no enemy or soul-gap state."
        state = "(no Tab read yet)"
    BMM.fold_slots(st, rec, clock)            # the HUD under the shop is the player's own
    notes += BM.fold_shop(st, rec, clock)
    block, snap, inv = BM.render(rec, st, R, D, clock, clock_note, tab_note, hero)
    if tab and state:
        state = own_items_since(state, tab[2], hero, inv, BM.Items(D))
    BM.moment(st, rec, R, clock, snap, inv)
    build = BM.settled_build(st["shop"])
    I = BM.Items(D)
    owned = set(inv) | {c for x in inv for c in I.comps(x)}
    notes_text, binfo = BM.author_notes(build, hero_api_id(D, hero), owned)
    text = (f"<buy_moment>\n{block}\n</buy_moment>\n\n" + (notes_text + "\n\n" if notes_text else "")
            + f"<state_read>\n{state}\n</state_read>\n\n"
            "The player is at the shop now. Write the message now.")
    # full enemy cards: the attackers of the last two death panels read, and the two enemies with the most souls
    full = set()
    for pn in BMM.B(st)["panels"][-2:]:
        full |= set((pn.get("summary") or {}).get("attackers") or [])
    rich = sorted((p for p in (R or {}).get("players") or [] if p.get("team") == "enemy" and p.get("souls")),
                  key=lambda p: -p["souls"])[:2]
    full |= {p["hero"].rstrip("?") for p in rich}
    return text, {"R": R, "clock": BM.mmss(clock), "block": block, "notes": notes, "build_file": binfo,
                  "inv": inv, "build": build, "full_enemies": full}


def own_items_since(state, tab_rd, hero, inv, I):
    """The state read's 'You' section is built from the older Tab read. Items held then and gone at this
    shop read without an upgrade holding them (sold) are taken out of its conditional-effects list, and the
    section says so."""
    me = next((p for p in tab_rd.get("players") or [] if ((p.get("hero") or {}).get("value") or "").lower()
               == (hero or "").lower()), None)
    then = [x for x in ((me or {}).get("items") or {}).get("value") or [] if x and x != "?hidden"]
    holds = set(inv) | {c for x in inv for c in I.comps(x)}
    gone = [x for x in dict.fromkeys(then) if x not in holds]
    if not gone or not inv:
        return state
    out = []
    for ln in state.splitlines():
        m = re.match(r"(\s+Calculator .*conditional effects not modelled: )(.*)$", ln)
        if m:
            keep = [x.strip() for x in m.group(2).split(",") if x.strip() not in gone]
            ln = m.group(1) + (", ".join(keep) or "none")
        out.append(ln)
        if ln.startswith("You ("):
            out.append(f"  Not held any more at this shop read (sold; the numbers in this section still count them): "
                       f"{', '.join(gone)}")
    return "\n".join(out)


def trim_state_for_buy(state):
    """Inside a buy request the state read drops what the buy block already has: the souls ranking (the
    block lists each enemy's souls with the FED / POOR marks) and the per-enemy item lists under 'Enemy builds'
    (the block lists every enemy's items with read times); spend shares and steps stay."""
    out, skip = [], False
    for ln in state.splitlines():
        if ln.startswith("Souls ranking"):
            skip = True
            out.append("Souls ranking: left out here (each enemy's souls and FED / POOR marks are in the buy_moment block).")
            continue
        if skip and ln.startswith("  "):
            continue
        skip = False
        if re.match(r"\s{4}W: ", ln):
            continue                    # item list of one enemy: in the buy_moment block with its read time
        out.append(ln)
    return "\n".join(out)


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


def offline_buy_block(frame, hero, history, shop_readings=None, icons=None):
    """For saved frames: the buy request (fresh text, info) for `frame`, with the memory built from every Tab and
    shop frame of the same match captured before it."""
    out = None
    tab_dir = history
    from live import buy_memory as BMM
    for rec, st in offline_memory(frame, hero, history, shop_readings, icons):
        use = BMM.B(st).get("hero_used") or hero
        if not use:
            continue                   # local player not known yet at this shop moment
        last = BM_latest_tab_path(tab_dir, rec, use)
        out = buy_request_parts(rec, st, use, history, last)
        if rec.get("file") == os.path.basename(frame):
            break
    if out is None or os.path.basename(frame) not in out[1]["block"]:
        raise InputError(f"{frame}: not a shop frame with the shop open")
    return out


def BM_latest_tab_path(history, rec, hero=None):
    from live import buy_moment as BM
    cap = MS_cap(rec)
    t = BM.latest_tab(history, cap, hero) if cap is not None else None
    return t[1] if t else None


def buy_body(a, text, info, tools, system_text):
    """The request a model gets at a buy moment: trimmed cached system (rules sections + item index + opinion),
    hero sheets without the shop-answer lists, then the fresh part (relevant item entries, enemy items in play,
    the buy moment, author notes, state read)."""
    structured()
    R = info["R"]
    if R:
        sheets, _, _ = hero_sheets(R, answers_on=False, full_enemies=info.get("full_enemies"))
        items = enemy_items(structured(), R)
    else:
        sheets, items = "<hero_sheets>\n(no Tab read yet)\n</hero_sheets>", ""
    rel_items = relevant_items(info.get("build"), info.get("inv"), R, game_data())
    fresh = rel_items + "\n\n" + (items + "\n\n" if items else "") + text
    return request_body(a.model, system_text, sheets, None, a.think, a.cache_ttl, items, tools, fresh=fresh)


def print_buy_request(a):
    """--buy-request: the whole request a model would get for one saved shop frame, as plain text."""
    text, info = offline_buy_block(a.buy_request, a.hero, a.history, None, a.icons)
    tools = CT.definitions() if a.tool_rounds > 0 else None
    system_text, _ = buy_static_system(bool(tools))
    body = buy_body(a, text, info, tools, system_text)
    if a.print_request:
        print(json.dumps(body, ensure_ascii=False, indent=1))
        return
    print("=== tools: " + (", ".join(t["name"] for t in tools) if tools else "none"))
    print("=== system\n" + body["system"][0]["text"])
    for b in body["messages"][0]["content"]:
        print("=== user\n" + b["text"])


# ------------------------------------------------------------------ the pipeline
class Coach:
    def __init__(self, a):
        self.a = a
        self.live_dir = os.path.abspath(a.out_dir)
        self.readings_dir = os.path.abspath(a.readings)
        os.makedirs(self.live_dir, exist_ok=True)
        os.makedirs(self.readings_dir, exist_ok=True)
        self.key = os.environ.get("ANTHROPIC_API_KEY") or None
        self.dry = a.dry_run or not self.key
        if not a.dry_run and not self.key:
            print("ANTHROPIC_API_KEY is not set: running as --dry-run (no model call).", flush=True)
        self.match_id = None
        t = time.perf_counter()
        self.tools = CT.definitions() if a.tool_rounds > 0 else None
        self.system_text, self.opinion_section = static_system(bool(self.tools), a.items)
        tchars = len(json.dumps(self.tools, ensure_ascii=False)) if self.tools else 0
        print(f"static context: {len(self.system_text):,} chars (~{est_tokens(len(self.system_text)):,} tokens) + "
              f"tools {tchars:,} chars (~{est_tokens(tchars):,} tokens), items {a.items}, tool rounds "
              f"{a.tool_rounds}, opinion section '{self.opinion_section}'", flush=True)
        structured()                       # the structured ontology, loaded once
        from live import read_frame as RF            # pillow / numpy / winrt OCR (the existing reader)
        from live import read_scoreboard as SB
        from live import read_digits as DG
        from live import state_read as SR
        from live import match_state as MS           # per-match memory: roster, match id, last good values (on disk)
        self.RF, self.SR, self.MS = RF, SR, MS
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
        if rec.get("kind") == "shop":
            return self.process_shop(path, rec, base, T, mtime, live, t0)
        if rec.get("kind") != "tab" or not clock:
            print(f"{name}: skipped ({rec.get('kind')}, clock {clock or 'not read'}) in {T['read_s']} s", flush=True)
            return
        rpath = os.path.join(self.readings_dir, name[:-4] + ".json")
        # fold into the per-match memory (survives restarts): settled heroes, match id, values carried from earlier
        # frames where this one could not see them (each marked with the clock it was read at)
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
        # 2. state read
        t1 = time.perf_counter()
        try:
            if not self.hero:
                print(f"{name}: local player not settled yet from the screen (give --hero to set it)", flush=True)
                return
            R, D = self.SR.build(rpath, self.hero, [], self.a.history)
            state = self.SR.render(R, D)
        except (SystemExit, InputError) as e:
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
        items = enemy_items(structured(), R)
        body = request_body(self.a.model, self.system_text, sheets, state, self.a.think, self.a.cache_ttl, items,
                            self.tools)
        user_state = body["messages"][0]["content"][1]["text"]
        tchars = len(json.dumps(self.tools, ensure_ascii=False)) if self.tools else 0
        size = {"system_chars": len(self.system_text), "tools_chars": tchars, "hero_sheets_chars": len(sheets),
                "state_chars": len(user_state), "enemy_items_chars": len(items)}
        size.update({"system_tokens_est": est_tokens(size["system_chars"]),
                     "tools_tokens_est": est_tokens(tchars),
                     "hero_sheets_tokens_est": est_tokens(size["hero_sheets_chars"]),
                     "state_tokens_est": est_tokens(size["state_chars"]),
                     "note": "tokens ~ chars/4; tools + system are cached for the session, hero sheets for the "
                             "match, the enemy items in play and the state read are new every press "
                             "(state_chars counts both); each tool round adds one more request"})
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
            self.publish(dict(base, status="dry_run", message=None, parts={}, usage=None, timings=T,
                              tool_rounds_cap=self.a.tool_rounds))
            print(f"{name} [{clock}] dry run: read {T['read_s']} s, state {T['state_s']} s, prompt "
                  f"{T['prompt_s']} s; tools ~{size['tools_tokens_est']:,} + system ~{size['system_tokens_est']:,} "
                  f"tok (cached), hero sheets ~{size['hero_sheets_tokens_est']:,} tok (cached per match), enemy "
                  f"items + state ~{size['state_tokens_est']:,} tok (items {size['enemy_items_chars']:,} chars)",
                  flush=True)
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
        res = CL.tool_loop(body, lambda b: call_api(self.key, b, self.a.timeout), CT.run_tool,
                           max_tool_rounds=self.a.tool_rounds, tail_ttl="5m" if self.tools else None,
                           on_round=lambda n, s, r, e: rounds_t.append(s))
        T["model_s"] = round(time.perf_counter() - t3, 2)
        T["model_rounds_s"] = rounds_t
        T["total_s"] = round(time.perf_counter() - t0, 2)
        if mtime and live:
            T["frame_to_publish_s"] = round(time.time() - mtime, 2)
        calls = [{k: c[k] for k in ("round", "name", "input", "is_error", "chars", "seconds")} for c in res["calls"]]
        if res["error"] and not res["text"]:
            self.publish(dict(base, status="error", error=res["error"], timings=T, tool_calls=calls,
                              requests=res["requests"]))
            print(f"{name} [{clock}] {res['error']} ({T['model_s']} s, {res['requests']} request(s))", flush=True)
            return
        usage = res["usage"]
        stop = res["stop_reason"]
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
                          tool_rounds_cap=self.a.tool_rounds, tool_calls=calls, served_by=served, stop_reason=stop,
                          cost_usd_est=round(usd, 5), timings=T))
        print(f"{name} [{clock}] {self.a.model}: {T['model_s']} s model ({res['requests']} request(s), "
              f"{len(calls)} tool call(s): {', '.join(c['name'] for c in calls) or 'none'}), {T['total_s']} s total; "
              f"tokens in {usage.get('input_tokens')} + cache write {usage.get('cache_creation_input_tokens')} + "
              f"cache read {usage.get('cache_read_input_tokens')}, out {usage.get('output_tokens')}; ~${usd:.4f}",
              flush=True)
        print(text + "\n", flush=True)

    # ---- one shop frame: the buy request
    def process_shop(self, path, rec, base, T, mtime, live, t0):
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
            text, info = buy_request_parts(rec, st, self.hero, self.a.history, self.last_tab)
        except (SystemExit, InputError) as e:
            self.publish(dict(base, kind="buy", status="error", error=f"buy moment failed: {e}", timings=T), False)
            print(f"{name}: buy moment failed: {e}", flush=True)
            return
        self.MS.save(self.state_path, st)
        T["state_s"] = round(time.perf_counter() - t1, 2)
        if getattr(self, "buy_system", None) is None:
            self.buy_system, _ = buy_static_system(bool(self.tools))
        body = buy_body(self.a, text, info, self.tools, self.buy_system)
        fresh = body["messages"][0]["content"][1]["text"]
        with open(os.path.join(self.live_dir, "last_request.json"), "w", encoding="utf-8") as f:
            json.dump(body, f, ensure_ascii=False, indent=1)
        T["total_s"] = round(time.perf_counter() - t0, 2)
        base.update(kind="buy", clock=info["clock"], buy_moment=info["block"], warnings=info["notes"])
        if self.dry:
            self.publish(dict(base, status="dry_run", message=None, parts={}, usage=None, timings=T))
            print(f"{name} [about {info['clock']}] buy moment, dry run: read {T['read_s']} s, block {T['state_s']} s; "
                  f"block {len(info['block']):,} chars, fresh part {len(fresh):,} chars (~{est_tokens(len(fresh)):,} tok)",
                  flush=True)
            print("  request outline (render order):\n    " + CL.describe_request(body).replace("\n", "\n    "),
                  flush=True)
            if self.a.print_request:
                print(json.dumps(body, ensure_ascii=False, indent=1), flush=True)
            return
        res = CL.tool_loop(body, lambda b: call_api(self.key, b, self.a.timeout), CT.run_tool,
                           max_tool_rounds=self.a.tool_rounds, tail_ttl="5m" if self.tools else None)
        T["total_s"] = round(time.perf_counter() - t0, 2)
        self.publish(dict(base, status="ok" if res["text"] else "error", message=res["text"],
                          parts=split_parts(res["text"] or ""), error=res["error"], usage=res["usage"], timings=T))
        print(f"{name} [about {info['clock']}] buy moment:\n{res['text']}\n", flush=True)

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
    ap.add_argument("--items", choices=("full", "index"), default="full",
                    help="item list in the cached prompt: the whole out/items.md (default) or one line per item")
    ap.add_argument("--out-dir", default=rel("data/live"),
                    help="where latest.json, session_<match>.jsonl and last_request.json go (the hub reads data/live)")
    ap.add_argument("--print-request", action="store_true", help="with --dry-run: print the whole request JSON")
    ap.add_argument("--poll", type=float, default=0.3, help="seconds between folder checks")
    ap.add_argument("--buy-opinion", action="store_true",
                    help="put the opinion block in buy requests (default: left out, the `opinion` tool stays)")
    ap.add_argument("--buy-request", metavar="SHOP_FRAME",
                    help="print the buy request for one saved shop frame (needs --history: that match's Tab readings); "
                         "with --print-request as JSON. No model call.")
    a = ap.parse_args()
    global BUY_OPINION
    BUY_OPINION = a.buy_opinion
    if a.model not in MODELS:
        print(f"note: {a.model} is not one of the tested ids ({', '.join(MODELS)}); sent as given", flush=True)
    a.history = os.path.abspath(a.history or a.readings)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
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
