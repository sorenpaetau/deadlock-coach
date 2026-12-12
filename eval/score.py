import json, sys
root = sys.argv[1]
labels = json.load(open(root + r"\eval\labels.json", encoding="utf-8"))
answers = json.load(open(root + r"\eval\answers.json", encoding="utf-8"))
print("top keys:", list(labels.keys())); labels = next(v for v in labels.values() if isinstance(v, dict) and "case_01" in v); first = labels["case_01"]
print("label fields:", list(first.keys()) if isinstance(first, dict) else first)
def name(x):
    return x.get("name") if isinstance(x, dict) else x
hit1 = hit3 = hitnext = 0
for cid in sorted(answers):
    lab = labels[cid]
    bought = lab.get("bought") or lab.get("item") or lab.get("actual") or {}
    bname = name(bought) if bought else lab.get("name")
    nxt = [name(n) for n in (lab.get("next_two_items") or lab.get("next_two") or lab.get("next") or lab.get("next_items") or [])]
    picks = answers[cid]
    r = picks.index(bname) + 1 if bname in picks else 0
    later = [p for p in picks if p in nxt]
    hit1 += r == 1; hit3 += r > 0; hitnext += (r > 0 or bool(later))
    tier = bought.get("tier") if isinstance(bought, dict) else lab.get("tier")
    won = lab.get("won", lab.get("team_won"))
    print(f"{cid} | real: {bname} (T{tier}) | then: {', '.join(nxt) or '-'} | picks: {' / '.join(picks)} | rank {r or 'miss'}{' | later-hit ' + ','.join(later) if later else ''} | won={won}")
n = len(answers)
print(f"top-1 {hit1}/{n}   top-3 {hit3}/{n}   top-3 matches real buy or one of next two {hitnext}/{n}")


