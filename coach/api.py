"""The model API client: one Messages API call over raw HTTPS (urllib), the request body shape, prices.

Shared by the live coach (live/coach_live.py) and the post-match review (coach/review.py). The API key is
passed in by the caller (read from ANTHROPIC_API_KEY there); nothing here prints or stores it. Standard
library only.
"""
import json
import time
import urllib.error
import urllib.request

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


# ------------------------------------------------------------------ the model call (raw HTTPS, urllib)
def request_body(model, system_text, sheets, state, think, ttl="1h", items="", tools=None, fresh=None):
    # Both breakpoints get the same TTL (a longer TTL may not follow a shorter one; shared/prompt-caching.md).
    # Tools render before system, so breakpoint 1 caches tools + system together.
    cc = {"type": "ephemeral", "ttl": "1h"} if ttl == "1h" else {"type": "ephemeral"}
    if fresh is None:
        fresh = (items + "\n\n" if items else "") + f"<state_read>\n{state}\n</state_read>\n\nWrite the message now."
    body = {"model": model}
    if tools:
        body["tools"] = tools
    body.update({
        "system": [{"type": "text", "text": system_text, "cache_control": dict(cc)}],
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": sheets, "cache_control": dict(cc)},
            {"type": "text", "text": fresh},
        ]}],
    })
    if tools:
        # Breakpoint 3 (5 min): the press's own state, so a tool round re-reads it from cache instead of paying
        # full input again. The loop adds breakpoint 4 on the newest tool results. 1h entries come first.
        body["messages"][0]["content"][1]["cache_control"] = {"type": "ephemeral"}
    if think:
        body["thinking"] = {"type": "adaptive"}
        body["output_config"] = {"effort": "medium"}
        body["max_tokens"] = 8000
    else:
        # Thinking off where the model allows it; Opus 5.5 / Fable 5.2 always think, so effort low + more room.
        # With tools, the tool calls themselves are output tokens: a little more room per request.
        room = 1000 if tools else 600
        if model == "claude-sonnet-5-5":
            body["thinking"] = {"type": "between_tools"}
            body["max_tokens"] = room
        elif model == "claude-haiku-5-5":
            body["thinking"] = {"type": "disabled"}
            body["max_tokens"] = room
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


def press_costs(model, size, ttl, out_tokens=250, tool_out=150, tool_result_tokens=1500):
    """Rough USD per press from the dry-run sizes: (first press of the session, a press while both cache entries
    are alive, a press after they expired). Equal for the first and the expired case: both rewrite everything.
    `per_tool_round` = what one extra round adds while the cache is warm: the cached prefix read again, the state
    read, the tool call (tool_out tokens, written then re-read as input) and its results (tool_result_tokens, an
    assumption: one or two calls of 3-6k characters) as uncached input."""
    cached = size["system_tokens_est"] + size.get("tools_tokens_est", 0) + size["hero_sheets_tokens_est"]
    st = size["state_tokens_est"]
    if size.get("tools_tokens_est"):
        # with tools the state block is a 5-minute cache write (breakpoint 3), and so are the tool results
        five = {"ephemeral_5m_input_tokens": st}
        one = {"ephemeral_1h_input_tokens": cached} if ttl == "1h" else {"ephemeral_5m_input_tokens": cached + st}
        cold = cost_usd(model, {"output_tokens": out_tokens, "cache_creation": dict(five, **one)
                                if ttl == "1h" else one}, ttl)
        warm = cost_usd(model, {"output_tokens": out_tokens, "cache_read_input_tokens": cached,
                                "cache_creation": five}, ttl)
        extra = cost_usd(model, {"cache_read_input_tokens": cached + st, "output_tokens": tool_out,
                                 "cache_creation": {"ephemeral_5m_input_tokens": tool_out + tool_result_tokens}}, ttl)
    else:
        fresh = {"input_tokens": st, "output_tokens": out_tokens}
        cold = cost_usd(model, dict(fresh, cache_creation_input_tokens=cached), ttl)
        warm = cost_usd(model, dict(fresh, cache_read_input_tokens=cached), ttl)
        extra = None
    return {"first_press": cold, "within_ttl": warm, "after_ttl": cold, "per_tool_round": extra, "ttl": ttl,
            "assumed_output_tokens": out_tokens, "assumed_tool_call_tokens": tool_out,
            "assumed_tool_result_tokens": tool_result_tokens}
