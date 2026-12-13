# viz/ (old explorer)

`viz/index.html` was built on 2026-12-12 by `viz/build_data.py` from the earlier prose table
(`ontology/mechanics/effects.md` plus `out/graph.json` and `out/items.md`), keyword-matched into graph data.
It is kept as it was and is no longer current: the hub's graph previews (`hub/`, `#/graphs/...`) are the current
view and are drawn from `ontology/structured/` through `query.graph_for`.

Known problems of this page's data, all fixed in the structured files: one general rule ("removes all debuffs")
expands into 16 edges; Celeste's Radiant Daggers shows no effect; Cheat Death both removes and applies healing
reduction; upgrade tiers are lost on removal relations; 20 table rows could not be mapped.

The page was not regenerated from the structured files because its data shape (one flat relation list with
rule-expanded rows, nodes keyed by display name) would need more than a small change. A notice at the top of the
page (also in `template.html`, so a rebuild keeps it) says the same.

Files: `build_data.py` (extractor and page writer), `template.html` (page template), `index.html` (built page).
