"""Check an LLM rationale's structured claims against the fact graph and the match state. No LLM judge.
Usage: python3 -I check_claims.py <graph.json> <rationales.json>
Rationale format: {"example": {...state...}, "label": item, "facts": [{"id","s","p","o",("value")}],
                   "inferences": [{"id","text","uses":[fact ids]}], "answer": {"item","uses":[inference ids]}}
Verdicts: SUPPORTED, CONTRADICTED (graph or state says otherwise), UNSUPPORTED (graph can't decide).
"""
import json, sys
from collections import defaultdict

G = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "out/graph.json"))
idx = defaultdict(list)
for t in G["triples"]:
    idx[(t["s"].lower(), t["p"])].append(t)
entities = {t["s"].lower() for t in G["triples"]}
kind = {t["s"].lower(): t["o"] for t in G["triples"] if t["p"] == "is_a"}
CLOSED = {"has_ability", "upgrades_into", "cost", "tier", "slot", "grants_immunity"}  # graph is complete for these

def objs(s, p):
    return [t for t in idx[(s.lower(), p)]]

def check(f, state):
    s, p, o = f["s"], f["p"], f.get("o")
    if p == "owns":  # checked against the match state, not the graph
        inv = state["enemies"].get(s) if s in state["enemies"] else (state["own"] if s == state["hero"] else None)
        if inv is None:
            return "UNSUPPORTED", f"{s} not in this match"
        return ("SUPPORTED", f"{s} holds {o}") if o in inv else ("CONTRADICTED", f"{s} holds {inv}")
    if s.lower() not in entities:
        return "UNSUPPORTED", f"unknown entity '{s}'"
    if p == "has_stat":
        hits = [t for t in objs(s, "has_stat") if f["o"].lower() in t["o"].lower()]
        if not hits:
            return "UNSUPPORTED", f"no stat like '{f['o']}' on {s}"
        vals = [t["attrs"]["value"] for t in hits]
        ok = any(abs(v - f["value"]) <= max(0.05 * abs(v), 1e-9) for v in vals)
        return ("SUPPORTED" if ok else "CONTRADICTED"), f"graph: {hits[0]['o']} = {vals}"
    if p == "removes":
        direct = [t for t in objs(s, "removes") if t["o"].lower() == str(o).lower()]
        if direct:
            c = direct[0].get("attrs", {}).get("condition")
            return "SUPPORTED", f"{direct[0]['src']}" + (f" (condition: {c})" if c else "")
        rules = {t["o"] for t in objs(s, "removes")}
        if "NonUltimateDebuffs" in rules:
            if kind.get(str(o).lower()) == "Ultimate":
                return "CONTRADICTED", f"{s} only removes non-ultimate effects; {o} is an ultimate"
            if objs(o, "applies"):
                return "SUPPORTED", f"by rule: {s} removes non-ultimate debuffs, and {o} applies {sorted({t['o'] for t in objs(o, 'applies')})} (rule-inferred, not listed)"
        return "UNSUPPORTED", "no removal fact or rule covers this"
    if p == "applies":
        hits = [t for t in objs(s, "applies") if t["o"].lower() == str(o).lower()]
        if hits:
            via = hits[0].get("attrs", {})
            return "SUPPORTED", f"via {via.get('via')}" + (f", needs {via['requires_upgrade']}" if via.get("requires_upgrade") else "")
        return "UNSUPPORTED", f"graph lists {sorted({t['o'] for t in objs(s, 'applies')}) or 'no effects'} for {s} (effect detection is partial)"
    if p in CLOSED:
        vals = [t["o"] for t in objs(s, p)]
        if not vals and p == "grants_immunity":
            return "UNSUPPORTED", f"{s} has no immunity facts"
        ok = any(str(v).lower() == str(o).lower() for v in vals)
        return ("SUPPORTED", f"{p}: {vals}") if ok else ("CONTRADICTED", f"graph says {p} = {vals}")
    return "UNSUPPORTED", f"predicate '{p}' not modeled"

def main():
  data = json.load(open(sys.argv[2]))
  totals = defaultdict(int)
  for r in data:
      st = r["example"]
      print(f"\n=== {st['hero']} @ {st['t']//60}:{st['t']%60:02d}, {st['souls_at_buy']} souls — actually bought: {r['label']}")
      verdict = {}
      for f in r["facts"]:
          v, why = check(f, st)
          verdict[f["id"]] = v
          totals[v] += 1
          o = f.get("o", "")
          val = f" = {f['value']}" if "value" in f else ""
          print(f"  [{v:12}] {f['id']}: {f['s']} {f['p']} {o}{val}  — {why}")
      for inf in r["inferences"]:
          bad = [u for u in inf["uses"] if verdict.get(u) not in ("SUPPORTED",)]
          status = "GROUNDED" if not bad else ("BROKEN (uses contradicted fact)" if any(verdict.get(u) == "CONTRADICTED" for u in bad)
                                              else "PARTLY GROUNDED (uses unverifiable fact)")
          print(f"  -> {inf['id']} [{status}] {inf['text']}")
      a = r["answer"]
      print(f"  ANSWER: {a['item']} (matches label: {a['item'] == r['label']})")
  print("\nTOTAL:", dict(totals))


if __name__ == "__main__":
  main()
