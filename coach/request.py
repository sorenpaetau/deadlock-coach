"""The request builder: a mode's sections (coach/sections.py) -> the text a model gets, and the API body.

    build(mode, ctx, with_=(), without=())   -> {"system", "match", "turn", "blocks": [{name, kind, cache, chars}]}
    body(req, model, think, ttl, tools)       -> the Messages API body (coach/api.py request_body)

Order: the brief (coach/briefs/<mode's brief>.md, the part after its first '---' line) and a "what each block
is" paragraph written from the sections' `says` lines; then the session sections (system: cached for the
session), the match sections (first user block: cached for the match), the turn sections (second user block: new
every press). Empty sections are dropped. Each block is wrapped as <name kind="...">...</name>.
"""
import os

from coach import sections as S

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIND_SAYS = {"fact": "game fact", "moment": "this moment", "measured": "measured count", "opinion": "opinion",
             "method": "method"}
CLOSE = "Write the answer now."
# What decides a buy; the "what each block is" paragraph tells the reader to start here (the order stays by cache).
START_FROM = ("state.situation", "plan.build", "items.candidates")


def brief(name):
    """The brief text: everything after the first line that is exactly '---' (the part above it is notes for
    maintainers), or the whole file when there is none."""
    with open(os.path.join(PROJECT, "coach", "briefs", name + ".md"), encoding="utf-8") as f:
        text = f.read()
    lines = text.splitlines()
    if "---" in lines:
        text = "\n".join(lines[lines.index("---") + 1:])
    return text.strip()


def wrap(sec, text):
    return f'<{sec["name"]} kind="{sec["kind"]}">\n{text.strip()}\n</{sec["name"]}>'


def build(mode, ctx, with_=(), without=()):
    names = S.mode_sections(mode, with_, without)
    got = {t: [] for t in S.TIERS}
    blocks = []
    for n in names:
        sec = S.SECTIONS[n]
        text = sec["fn"](ctx)
        if not text:
            continue
        got[sec["cache"]].append(wrap(sec, text))
        blocks.append({"name": n, "kind": sec["kind"], "cache": sec["cache"], "chars": len(got[sec["cache"]][-1])})
    shown = [b["name"] for b in blocks]
    says = "\n".join(f"- {n} ({KIND_SAYS[S.SECTIONS[n]['kind']]}): {S.SECTIONS[n]['says']}." for n in shown)
    start = [n for n in START_FROM if n in shown]
    lead = (f" They are ordered for caching (what stays the same comes first), not by importance: start from "
            f"{', '.join(start[:-1]) + ' and ' + start[-1] if len(start) > 1 else start[0]} and treat the rest as "
            f"reference." if start else "")
    head = brief(S.MODES[mode]["brief"]) + "\n\nThe blocks below, in order." + lead + "\n" + says
    system = "\n\n".join([head] + got["session"])
    turn = "\n\n".join(got["turn"] + [CLOSE])
    return {"mode": mode, "sections": shown, "system": system, "match": "\n\n".join(got["match"]), "turn": turn,
            "blocks": blocks}


def body(req, model, think=False, ttl="1h", tools=None):
    """The API body: system (cached), the match block (cached; left out when empty), the turn block."""
    from coach.api import request_body
    b = request_body(model, req["system"], req["match"] or "(none)", None, think, ttl, tools=tools, fresh=req["turn"])
    if not req["match"]:
        b["messages"][0]["content"].pop(0)
    return b


def text(req):
    """The request as plain text, the way it is saved beside each frame."""
    out = ["=== system\n" + req["system"]]
    if req["match"]:
        out.append("=== user (match)\n" + req["match"])
    out.append("=== user (turn)\n" + req["turn"])
    return "\n".join(out) + "\n"


def sizes(req):
    """{section name: chars} plus the brief and the totals per part."""
    out = {b["name"]: b["chars"] for b in req["blocks"]}
    out["_system"], out["_match"], out["_turn"] = len(req["system"]), len(req["match"]), len(req["turn"])
    return out


def add_arguments(ap):
    """--with / --without / --list-sections on a command line."""
    ap.add_argument("--with", dest="with_", action="append", default=[], metavar="NAME",
                    help="add a section for this run (one that is off by default); repeatable")
    ap.add_argument("--without", action="append", default=[], metavar="NAME",
                    help="leave a section out for this run; repeatable")
    ap.add_argument("--list-sections", action="store_true", help="print the sections: name, kind, cache, on/off, says")
