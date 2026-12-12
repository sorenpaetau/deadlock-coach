"""Check the factual claims embedded in playbook heuristics against the graph.
Usage: python3 -I check_playbook.py <graph.json> <playbook.json>
Heuristics are judgment (never auto-verified); their embedded facts are checked, so a heuristic can be marked
'facts verified', 'has unverifiable facts', or 'built on a contradicted fact' (stale or wrong -> review).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling import under -I
import check_claims as cc

pb = json.load(open(sys.argv[2]))
dummy_state = {"hero": None, "own": [], "enemies": {}}
src = pb["source"]
print(f"Source: {src['title']} — {src['speaker']} ({src['type']} {src['id']}, {src['transcript']})\n")
for e in pb["entries"]:
    vs = [(f, *cc.check(f, dummy_state)) for f in e["facts"]]
    if not vs:
        status = "judgment only (no checkable facts)"
    elif any(v == "CONTRADICTED" for _, v, _ in vs):
        status = "BUILT ON A CONTRADICTED FACT -> review"
    elif all(v == "SUPPORTED" for _, v, _ in vs):
        status = "facts verified"
    else:
        status = "has unverifiable facts -> review"
    print(f"{e['id']} [{status}] {e['heuristic']}")
    for f, v, why in vs:
        val = f" = {f['value']}" if "value" in f else ""
        print(f"     {v:12} {f['s']} {f['p']} {f['o']}{val} — {why}")
