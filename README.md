# deadlock-coach

An open Deadlock knowledge base (heroes, abilities, items and how they interact, rebuilt from the game files
every patch) plus an LLM coach that uses it to tell you what to buy next, and why, with every factual claim
checked against the knowledge base.

Early prototype. See `AGENTS.md` for the full design, findings and roadmap.

Quick start (Python 3.10+, no dependencies):

```
git clone --depth 1 https://github.com/deadlock-wiki/deadlock-data.git ../deadlock-data
python ontology/build_corpus.py ../deadlock-data/data out
python ontology/build_graph.py ../deadlock-data/data ontology/wiki_seed.json out/graph.json
python ontology/check_claims.py out/graph.json out/rationales.json
```

Game data via [deadlock-wiki/deadlock-data](https://github.com/deadlock-wiki/deadlock-data) (MIT).
Match data via [deadlock-api.com](https://deadlock-api.com). Not affiliated with Valve.
