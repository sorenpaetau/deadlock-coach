"""The tool loop around one Messages API request (manual loop, standard library only).

    result = tool_loop(body, call, max_tool_rounds=2)

`body` is a complete request (model, system, tools, messages...). `call(body) -> (response_dict, error_str)` sends
it; the live coach and the review pass a urllib sender, the offline test passes a scripted fake model. Each round:
send, append the assistant turn unchanged (thinking blocks included, as the API requires), run every tool_use
block through `run_tool`, and send all results back in one user message. A tool error goes back to the model as
an `is_error` result; it never stops the loop.

The cap: after `max_tool_rounds` rounds of tool calls, the last tool-result message carries a short note that no
calls are left. If the model asks for a tool anyway, each call is answered with an error and one more request is
sent with `tool_choice: none` (forced `any` / `tool` are 400s on the current models; `none` is allowed), so the
loop always ends with text. `max_tool_rounds=0` sends `tool_choice: none` from the start.

Caching: the caller places its own breakpoints (system, per-match block). With `tail_ttl` set, the last block of
the newest tool-result message gets one more breakpoint (moved forward each round, so at most one tail marker is
ever present: the API allows four in all).
"""
import copy
import json
import time

LAST_ROUND_NOTE = "(No tool calls are left for this answer. Write it now from what you have.)"
CAP_ERROR = "error: no tool calls are left for this answer; answer without it."
USAGE_KEYS = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")


def _strip_tail_markers(messages):
    for m in messages:
        if m.get("role") != "user" or not isinstance(m.get("content"), list):
            continue
        for b in m["content"]:
            if b.get("_tail") and "cache_control" in b:
                del b["cache_control"]


def _clean(messages):
    """The request copy without our private bookkeeping keys."""
    out = copy.deepcopy(messages)
    for m in out:
        if isinstance(m.get("content"), list):
            for b in m["content"]:
                b.pop("_tail", None)
    return out


def add_usage(total, u):
    for k in USAGE_KEYS:
        total[k] = total.get(k, 0) + (u.get(k) or 0)
    cc = u.get("cache_creation") or {}
    for k, v in cc.items():
        if isinstance(v, (int, float)):
            total.setdefault("cache_creation", {})
            total["cache_creation"][k] = total["cache_creation"].get(k, 0) + v
    return total


def tool_loop(body, call, run_tool, max_tool_rounds=2, tail_ttl=None, on_round=None):
    """-> dict: text, status (ok / refused / max_tokens / error), error, stop_reason, requests, tool_rounds,
    calls [{round, name, input, is_error, chars, seconds}], usage (summed), usages (per request), messages
    (the final conversation, for the record), last_response, served_by."""
    messages = copy.deepcopy(body["messages"])
    res = {"text": "", "status": "error", "error": None, "stop_reason": None, "requests": 0, "tool_rounds": 0,
           "calls": [], "usage": {}, "usages": [], "messages": None, "last_response": None, "served_by": None,
           "forced_final": False}
    forced = max_tool_rounds <= 0 and bool(body.get("tools"))
    while True:
        req = dict(body, messages=_clean(messages))
        if forced:
            req["tool_choice"] = {"type": "none"}
        t = time.perf_counter()
        resp, err = call(req)
        res["requests"] += 1
        if on_round:
            on_round(res["requests"], round(time.perf_counter() - t, 2), resp, err)
        if err:
            res["error"] = err
            break
        res["last_response"] = resp
        res["served_by"] = resp.get("model")
        u = resp.get("usage") or {}
        res["usages"].append(u)
        add_usage(res["usage"], u)
        content = resp.get("content") or []
        messages.append({"role": "assistant", "content": content})
        stop = res["stop_reason"] = resp.get("stop_reason")
        text = "\n".join(b.get("text", "") for b in content if b.get("type") == "text").strip()
        uses = [b for b in content if b.get("type") == "tool_use"]
        if stop == "refusal":
            res.update(status="refused", text=text)
            break
        if stop != "tool_use" or not uses:
            res.update(status="max_tokens" if stop == "max_tokens" else "ok", text=text)
            break
        if forced:                                     # tool_choice none was sent and it still asked: stop here
            res.update(status="ok", text=text, error="the model asked for a tool after the cap")
            break
        results = []
        if res["tool_rounds"] >= max_tool_rounds:      # it ignored the note: answer with errors, force text
            for b in uses:
                results.append({"type": "tool_result", "tool_use_id": b["id"], "content": CAP_ERROR,
                                "is_error": True})
                res["calls"].append({"round": res["tool_rounds"] + 1, "name": b.get("name"), "input": b.get("input"),
                                     "is_error": True, "chars": len(CAP_ERROR), "seconds": 0.0, "refused_by_cap": True})
            forced = res["forced_final"] = True
        else:
            res["tool_rounds"] += 1
            for b in uses:
                t = time.perf_counter()
                r = run_tool(b.get("name"), b.get("input"))
                block = {"type": "tool_result", "tool_use_id": b["id"], "content": r["content"]}
                if r["is_error"]:
                    block["is_error"] = True
                results.append(block)
                res["calls"].append({"round": res["tool_rounds"], "name": b.get("name"), "input": b.get("input"),
                                     "is_error": r["is_error"], "chars": len(r["content"]),
                                     "seconds": round(time.perf_counter() - t, 3)})
            if res["tool_rounds"] >= max_tool_rounds:
                results.append({"type": "text", "text": LAST_ROUND_NOTE})
        if tail_ttl:
            _strip_tail_markers(messages)
            cc = {"type": "ephemeral", "ttl": "1h"} if tail_ttl == "1h" else {"type": "ephemeral"}
            results[-1]["cache_control"] = cc
            results[-1]["_tail"] = True
        messages.append({"role": "user", "content": results})
    res["messages"] = _clean(messages)
    return res


def describe_request(body):
    """A readable outline of a request: blocks in render order (tools, system, messages) with sizes and cache
    breakpoints. Sizes are characters; tokens ~ chars / 4 (an estimate, not a count)."""
    lines, total, marks = [], 0, 0

    def cc(b):
        nonlocal marks
        c = b.get("cache_control")
        if c:
            marks += 1
            return f"  <-- cache breakpoint {marks} (ttl {c.get('ttl', '5m')})"
        return ""

    tools = body.get("tools") or []
    tchars = len(json.dumps(tools, ensure_ascii=False))
    total += tchars
    lines.append(f"model {body.get('model')}, max_tokens {body.get('max_tokens')}, thinking {body.get('thinking')}, "
                 f"output_config {body.get('output_config')}, tool_choice {body.get('tool_choice', 'auto (default)')}"
                 + (f", fallbacks {body['fallbacks']}" if "fallbacks" in body else ""))
    lines.append(f"tools: {len(tools)} ({', '.join(t['name'] for t in tools)}), {tchars:,} chars (~{tchars // 4:,} tok)"
                 + "".join(cc(t) for t in tools))
    for i, b in enumerate(body.get("system") or []):
        n = len(b.get("text", ""))
        total += n
        lines.append(f"system[{i}] text {n:,} chars (~{n // 4:,} tok): {b.get('text', '')[:90]!r}..." + cc(b))
    for mi, m in enumerate(body.get("messages") or []):
        content = m["content"] if isinstance(m["content"], list) else [{"type": "text", "text": m["content"]}]
        for bi, b in enumerate(content):
            s = b.get("text") if b.get("type") == "text" else json.dumps(b, ensure_ascii=False)
            n = len(s or "")
            total += n
            lines.append(f"messages[{mi}] {m['role']} {b.get('type')}[{bi}] {n:,} chars (~{n // 4:,} tok): "
                         f"{(s or '')[:90]!r}..." + cc(b))
    lines.append(f"total {total:,} chars (~{total // 4:,} tokens, estimate); {marks} cache breakpoint(s)")
    return "\n".join(lines)
