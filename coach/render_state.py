"""Turn an Overwolf-shaped snapshot into the compact text block the coach LLM sees.
Only arithmetic lives here (spend per slot, team net worth); all judgment is left to the model.
Usage: python3 -I render_state.py <deadlock-data/data> <scenario.json>
"""
import json, os, sys

DATA, SCEN = sys.argv[1], sys.argv[2]
items = json.load(open(os.path.join(DATA, "json/item-data.json")))
by_name = {v["Name"]: v for v in items.values()
           if isinstance(v, dict) and v.get("Name") and v.get("Cost") and not v.get("StreetBrawl")}
SLOT = {"Weapon": "W", "Armor": "V", "Tech": "S"}
s = json.load(open(SCEN))

def split(names):
    tot = {"W": 0, "V": 0, "S": 0}
    unknown = []
    for n in names:
        it = by_name.get(n.rstrip("?"))
        if not it:
            unknown.append(n)
            continue
        tot[SLOT[it["Slot"]]] += it["Cost"]
    return tot, unknown

out = [f"MATCH STATE @ {s['match_clock']} ({s['game_mode']['match_mode']})"]
teams = {}
for p in s["roster"]:
    teams.setdefault(p["team_id"], []).append(p)
me = next(p for p in s["roster"] if p.get("is_local"))
for tid in sorted(teams, key=lambda t: t != me["team_id"]):
    nw = sum(p["souls"] for p in teams[tid])
    out.append("")
    out.append(("MY TEAM" if tid == me["team_id"] else "ENEMY TEAM") + f" — net worth {nw}")
    for p in teams[tid]:
        its = s["items"].get(p["hero_name"], [])
        sp, unk = split(its)
        ult = "" if "ultimate_ready" not in p else (" · ult READY" if p["ultimate_ready"] else " · ult down")
        tag = " (YOU)" if p.get("is_local") else ""
        out.append(f"- {p['hero_name']}{tag}: {p['kills']}/{p['deaths']}/{p['assist']}, {p['souls']} souls{ult}; "
                   f"spent W{sp['W']} V{sp['V']} S{sp['S']} | " + ", ".join(its) +
                   (f"  [unrecognized: {', '.join(unk)}]" if unk else ""))
out += ["", f"YOU: {s['local_unspent_souls']} unspent souls, {len(s['items'][me['hero_name']])}/12 base slots used"]
d = s.get("incoming_damage_last_3_deaths")
if d:
    out.append(f"Your last 3 deaths: {d['spirit_pct']}% spirit / {d['bullet_pct']}% bullet / {d['melee_pct']}% melee; "
               f"top sources: {', '.join(d['top_sources'])}")
print("\n".join(out))
