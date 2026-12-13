/* Deadlock Coach hub. Plain JS, no libraries, no external requests. */
"use strict";

const $app = document.getElementById("app");
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g,
  c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
async function api(url) {
  const r = await fetch(url, { cache: "no-store" });
  if (!r.ok) throw new Error(url + " -> HTTP " + r.status + " " + (await r.text()));
  return r.json();
}
const readerHref = (path, anchor) => "#/reader/" + encodeURI(path) + (anchor ? "@" + encodeURIComponent(anchor) : "");
const titleCase = s => s.replace(/(^|[-_ ])(\w)/g, (m, a, b) => (a ? " " : "") + b.toUpperCase());
function sectionTitle(t, small) {
  return `<div class="section-title"><span class="diamond"></span>${esc(t)}${small ? ` <small>${esc(small)}</small>` : ""}<span class="diamond"></span></div>`;
}

/* ====================================================================== router */
function route() {
  const h = location.hash.replace(/^#\/?/, "");
  const [view, ...rest] = h.split("/");
  document.querySelectorAll(".tabs a").forEach(a => a.classList.toggle("on", a.dataset.view === (view || "tracker")));
  stopLive();
  const go = { reader: viewReader, graphs: viewGraphs, live: viewLive }[view] || viewTracker;
  go(rest.join("/")).catch(err => {
    $app.innerHTML = `<div class="frame"><h3>Something went wrong</h3><pre>${esc(err.stack || err)}</pre></div>`;
  });
}
window.addEventListener("hashchange", route);
window.addEventListener("DOMContentLoaded", route);

/* ====================================================================== tracker */
async function viewTracker() {
  const [status, ov] = await Promise.all([api("/api/status"), api("/api/overview")]);
  window.__icons = ov.icons;
  const col = (title, key, cls) => {
    const list = status[key] || [];
    return `<div class="frame status-col ${cls || ""}"><h3>${esc(title)}<span class="n">${list.length}</span></h3>
      ${list.map(x => `<div class="status-item"><b>${esc(x.title)}</b><span>${linkPaths(x.detail)}</span></div>`).join("") ||
        `<div class="muted">Nothing listed.</div>`}</div>`;
  };
  const cards = ov.layers.map(L => `
    <div class="frame card">
      <h3>${esc(L.title)}</h3>
      <div class="folders">${L.folders.map(esc).join(" · ")}</div>
      <div class="nums">
        <div><b>${L.files}</b><small>files</small></div>
        <div><b>${L.lines.toLocaleString()}</b><small>lines</small></div>
        <div class="when"><b>${esc((L.mtime || "—").slice(5))}</b><small>last change</small></div>
      </div>
      <p>${esc(L.blurb)}</p>
      ${L.extra ? `<div class="extra">${esc(L.extra)}</div>` : ""}
      <div class="links">${[...new Set(L.md_files)].slice(0, 60).map(p =>
        `<a href="${readerHref(p)}" title="${esc(p)}">${esc(p.split("/").pop().replace(/\.md$/, ""))}</a>`).join(" ") ||
        `<span class="muted">no markdown files</span>`}</div>
    </div>`).join("");
  const half = Math.ceil(ov.coverage.length / 2);
  const covTable = rows => `<table class="grid"><thead><tr><th>Hero</th><th>Fact sheet</th><th>Statistics</th><th>Playbook</th><th>Sources</th><th title="applies rows for the hero's kit in ontology/structured (all targets · on enemies)">Effects</th></tr></thead><tbody>
    ${rows.map(r => {
      const icon = ov.icons.heroes[r.name];
      const cell = (p, cls) => `<td class="c">${p ? `<a href="${readerHref(p)}" title="${esc(p)}"><span class="dot ${cls}"></span></a>` : ""}</td>`;
      return `<tr><td><span class="heroname">${icon ? `<img src="/${esc(icon)}" alt="">` : `<span style="width:26px"></span>`}
          <a href="#/graphs/hero/${encodeURIComponent(r.name)}" title="Graph preview">${esc(r.name)}</a></span></td>
        ${cell(r.sheet, "")}${cell(r.stats, "stats")}${cell(r.playbook, "play")}
        <td class="c">${r.sources ? r.sources : ""}</td>
        <td class="c">${r.effects ? `<a href="#/graphs/hero/${encodeURIComponent(r.name)}" title="${r.effects} effect rows in ontology/structured, ${r.effects_enemy} on enemies">${r.effects}<small class="muted"> · ${r.effects_enemy}</small></a>` : ""}</td></tr>`;
    }).join("")}</tbody></table>`;
  const nPlay = ov.coverage.filter(r => r.playbook).length;
  $app.innerHTML = `
    ${sectionTitle("Status", "")}
    <div class="updated">Updated <b>${esc(status.updated || "?")}</b>${status.note ? " · " + esc(status.note) : ""}</div>
    <div class="status-grid" style="margin-top:14px">
      ${col("Running now", "running")}${col("Next", "next")}${col("Needs you", "needs_you", "needs")}${col("Open questions", "open_questions")}
    </div>
    ${sectionTitle("The layers", "computed from the files just now")}
    <div class="cards">${cards}</div>
    ${sectionTitle("Hero coverage", `${ov.coverage.length} heroes · ${nPlay} with a playbook page · sources = rows in sources_fetched.md naming the hero · effects = effect rows in ontology/structured (all · on enemies)`)}
    <div class="frame cov-wrap"><div class="two">${covTable(ov.coverage.slice(0, half))}${covTable(ov.coverage.slice(half))}</div></div>
    ${sectionTitle("Recent activity")}
    <div class="two">
      <div class="frame activity"><h3 class="display" style="margin:0 0 8px;color:var(--amber);letter-spacing:.14em;text-transform:uppercase">Last commits</h3>
        ${ov.commits.length ? `<ul>${ov.commits.map(c => `<li><span class="h">${esc(c.hash)}</span><span class="t">${esc(c.date)}</span>${esc(c.subject)}</li>`).join("")}</ul>` : `<div class="muted">git not available</div>`}
      </div>
      <div class="frame activity"><h3 class="display" style="margin:0 0 8px;color:var(--amber);letter-spacing:.14em;text-transform:uppercase">Job logs</h3>
        <ul>${ov.logs.map(l => `<li><span class="t">${esc(l.mtime)}</span><a href="${readerHref(l.path)}">${esc(l.path.replace(/^logs\//, ""))}</a></li>`).join("")}</ul>
      </div>
    </div>`;
}

/* turn repo paths mentioned in status text into reader links (only .md that look like repo paths) */
function linkPaths(text) {
  return esc(text).replace(/\b((?:ontology|playbook|stats|eval|logs|live|calc|viz|coach|hub|data\/reviews|data\/screens\/readings)\/[\w\-./]+\.md)\b/g,
    m => `<a href="${readerHref(m)}">${m}</a>`);
}

/* ====================================================================== reader */
let treeCache = null;
async function viewReader(arg) {
  let [path, anchor] = arg.split("@");
  path = decodeURI(path || "");
  anchor = anchor ? decodeURIComponent(anchor) : "";
  treeCache = (await api("/api/tree")).files;
  if (!path) path = treeCache.find(f => f.path === "README.md") ? "README.md" : (treeCache[0] || {}).path;
  const prevFilter = (document.getElementById("treefilter") || {}).value || "";
  $app.innerHTML = `<div class="reader">
      <aside class="frame tree"><input id="treefilter" placeholder="Filter files…" value="${esc(prevFilter)}"><div id="treelist"></div></aside>
      <article class="frame doc"><div id="doc"><p class="muted">Loading…</p></div></article>
    </div>`;
  const input = document.getElementById("treefilter");
  const drawTree = () => {
    const f = input.value.trim().toLowerCase();
    const groups = {};
    for (const file of treeCache) {
      if (f && !file.path.toLowerCase().includes(f)) continue;
      const dir = file.path.includes("/") ? file.path.slice(0, file.path.lastIndexOf("/")) : "(repo root)";
      (groups[dir] = groups[dir] || []).push(file);
    }
    const order = Object.keys(groups).sort((a, b) => a === "(repo root)" ? -1 : b === "(repo root)" ? 1 : a.localeCompare(b));
    document.getElementById("treelist").innerHTML = order.map(dir => {
      const open = f || groups[dir].some(x => x.path === path) || dir === "(repo root)";
      return `<details ${open ? "open" : ""}><summary>${esc(dir)}<span class="n">${groups[dir].length}</span></summary>
        ${groups[dir].map(x => `<a href="${readerHref(x.path)}" class="${x.path === path ? "on" : ""}" title="${esc(x.path)} · ${esc(x.mtime)}">${esc(x.path.split("/").pop())}</a>`).join("")}
      </details>`;
    }).join("") || `<div class="muted">No match.</div>`;
  };
  input.addEventListener("input", drawTree);
  drawTree();
  const docEl = document.getElementById("doc");
  if (!path) { docEl.innerHTML = `<p class="muted">No markdown files.</p>`; return; }
  try {
    const d = await api("/api/file?path=" + encodeURIComponent(path));
    docEl.innerHTML = `<div class="docmeta"><span class="path">${esc(d.path)}</span><span>modified ${esc(d.mtime)}</span>
      <a href="/${encodeURI(d.path)}" target="_blank">raw</a></div><div class="md">${renderMarkdown(d.text, d.path)}</div>`;
    const target = anchor && document.getElementById(anchor);
    if (target) target.scrollIntoView(); else window.scrollTo(0, 0);
    const on = document.querySelector(".tree a.on");
    if (on) on.scrollIntoView({ block: "nearest" });
  } catch (e) {
    docEl.innerHTML = `<p class="muted">Could not open ${esc(path)}: ${esc(e.message)}</p>`;
  }
}

/* ====================================================================== markdown */
function slugify(s) {
  return s.toLowerCase().replace(/<[^>]+>/g, "").replace(/[^\w\- ]+/g, "").trim().replace(/\s/g, "-");
}
function resolvePath(base, rel) {
  const parts = rel.startsWith("/") ? [] : base.split("/").slice(0, -1);
  for (const p of rel.replace(/^\//, "").split("/")) {
    if (p === "" || p === ".") continue;
    if (p === "..") parts.pop(); else parts.push(p);
  }
  return parts.join("/");
}
function linkHref(url, base) {
  if (/^[a-z][a-z0-9+.-]*:/i.test(url)) return { href: url, ext: true };
  if (url.startsWith("#")) return { href: readerHref(base, url.slice(1)) };
  const [p, frag] = url.split("#");
  let path;
  try { path = resolvePath(base, decodeURI(p)); } catch (e) { path = resolvePath(base, p); }
  if (/\.md$/i.test(path)) return { href: readerHref(path, frag) };
  return { href: "/" + encodeURI(path), raw: true };
}

function inline(src, base) {
  const ph = [];
  const hold = html => "\u0001" + (ph.push(html) - 1) + "\u0001";
  let s = src;
  s = s.replace(/(`+)([\s\S]*?[^`])\1(?!`)/g, (m, t, code) => hold(`<code>${esc(code.trim())}</code>`));
  s = s.replace(/!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)/g, (m, alt, url) => {
    const L = linkHref(url, base);
    if (L.ext) return hold(`<a class="ext" href="${esc(url)}" target="_blank" rel="noopener noreferrer">[image: ${esc(alt || url)}]</a>`);
    return hold(`<img src="${esc(L.href)}" alt="${esc(alt)}">`);
  });
  s = s.replace(/\[((?:[^\[\]]|\[[^\]]*\])+)\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)/g, (m, text, url) => {
    const L = linkHref(url, base);
    const attrs = L.ext ? ` class="ext" target="_blank" rel="noopener noreferrer"` : L.raw ? ` target="_blank"` : "";
    return hold(`<a href="${esc(L.href)}"${attrs}>${emph(esc(text).replace(/\u0001(\d+)\u0001/g, (q, i) => ph[+i]))}</a>`);
  });
  s = s.replace(/<(https?:\/\/[^>\s]+)>/g, (m, u) => hold(`<a class="ext" href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(u)}</a>`));
  s = s.replace(/(^|[\s(])(https?:\/\/[^\s<)]+[^\s<).,;:!?'"])/g, (m, pre, u) => pre + hold(`<a class="ext" href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(u)}</a>`));
  s = s.replace(/<br\s*\/?>/gi, () => hold("<br>"));
  s = emph(esc(s));
  for (let k = 0; k < 3; k++) s = s.replace(/\u0001(\d+)\u0001/g, (m, i) => ph[+i]);
  return s;
}
function emph(s) {
  return s
    .replace(/\*\*(?=\S)([\s\S]*?\S)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[^\w])__(?=\S)([\s\S]*?\S)__(?=[^\w]|$)/g, "$1<strong>$2</strong>")
    .replace(/(^|[^*\w])\*(?=[^\s*])([^*]*?[^\s*])\*(?!\*)/g, "$1<em>$2</em>")
    .replace(/(^|[^\w])_(?=[^\s_])([^_]*?[^\s_])_(?=[^\w]|$)/g, "$1<em>$2</em>")
    .replace(/~~(?=\S)([\s\S]*?\S)~~/g, "<del>$1</del>");
}

function splitRow(line) {
  let s = line.trim();
  if (s.startsWith("|")) s = s.slice(1);
  if (s.endsWith("|") && !s.endsWith("\\|")) s = s.slice(0, -1);
  const cells = [];
  let cur = "", tick = 0;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (c === "\\" && s[i + 1] === "|") { cur += "|"; i++; continue; }
    if (c === "`") {
      let n = 1; while (s[i + n] === "`") n++;
      if (tick === 0) tick = n; else if (tick === n) tick = 0;
      cur += "`".repeat(n); i += n - 1; continue;
    }
    if (c === "|" && tick === 0) { cells.push(cur.trim()); cur = ""; continue; }
    cur += c;
  }
  cells.push(cur.trim());
  return cells;
}
const RE_SEP = /^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$/;
const RE_LIST = /^(\s*)([-*+]|\d{1,9}[.)])(\s+|$)/;
const RE_FENCE = /^\s{0,3}(`{3,}|~{3,})(.*)$/;
const RE_HEAD = /^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$/;
const RE_HR = /^\s{0,3}([-*_])(\s*\1){2,}\s*$/;
const indentOf = l => { let n = 0; for (const c of l) { if (c === " ") n++; else if (c === "\t") n += 4; else break; } return n; };
const isBlank = l => !l || !l.trim();
function startsBlock(lines, i) {
  const l = lines[i];
  return RE_FENCE.test(l) || RE_HEAD.test(l) || RE_HR.test(l) || /^\s*>/.test(l) || RE_LIST.test(l) ||
    (l.includes("|") && i + 1 < lines.length && RE_SEP.test(lines[i + 1]) && lines[i + 1].includes("-"));
}

function renderMarkdown(text, base) {
  const used = {};
  return blocks(text.replace(/\r\n?/g, "\n").split("\n"), base, false, used);
}
function blocks(lines, base, tight, used) {
  const out = [];
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (isBlank(line)) { i++; continue; }
    let m;
    if ((m = RE_FENCE.exec(line))) {
      const fence = m[1], body = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith(fence)) body.push(lines[i++]);
      i++;
      out.push(`<pre><code>${esc(body.join("\n"))}</code></pre>`);
      continue;
    }
    if ((m = RE_HEAD.exec(line))) {
      const lvl = m[1].length, html = inline(m[2], base);
      let id = slugify(m[2]); if (used[id] != null) id += "-" + (++used[id]); else used[id] = 0;
      out.push(`<h${lvl} id="${esc(id)}">${html}</h${lvl}>`); i++; continue;
    }
    if (RE_HR.test(line) && !RE_LIST.test(line.replace(/^(\s*)[-*]\s+[-*]/, "x"))) { out.push("<hr>"); i++; continue; }
    if (line.includes("|") && i + 1 < lines.length && RE_SEP.test(lines[i + 1]) && lines[i + 1].includes("-")) {
      const head = splitRow(line);
      const align = splitRow(lines[i + 1]).map(c => /^:-+:$/.test(c) ? "center" : /-:$/.test(c) ? "right" : "");
      i += 2;
      const rows = [];
      while (i < lines.length && !isBlank(lines[i]) && lines[i].includes("|")) rows.push(splitRow(lines[i++]));
      const n = Math.max(head.length, ...rows.map(r => r.length));
      const td = (tag, c, k) => `<${tag}${align[k] ? ` style="text-align:${align[k]}"` : ""}>${inline(c || "", base)}</${tag}>`;
      out.push(`<div class="tablewrap"><table><thead><tr>${Array.from({ length: n }, (_, k) => td("th", head[k], k)).join("")}</tr></thead><tbody>` +
        rows.map(r => `<tr>${Array.from({ length: n }, (_, k) => td("td", r[k], k)).join("")}</tr>`).join("") + `</tbody></table></div>`);
      continue;
    }
    if (/^\s*>/.test(line)) {
      const q = [];
      while (i < lines.length && !isBlank(lines[i]) && (/^\s*>/.test(lines[i]) || !startsBlock(lines, i)))
        q.push(lines[i++].replace(/^\s*> ?/, ""));
      out.push(`<blockquote>${blocks(q, base, false, used)}</blockquote>`);
      continue;
    }
    if (RE_LIST.test(line)) { const r = list(lines, i, base, used); out.push(r.html); i = r.next; continue; }
    if (/^\s*<!--/.test(line)) {
      while (i < lines.length && !lines[i].includes("-->")) i++;
      i++; continue;
    }
    const para = [line];
    i++;
    while (i < lines.length && !isBlank(lines[i]) && !startsBlock(lines, i)) para.push(lines[i++]);
    const html = para.map((l, k) => inline(l.trim(), base) + (k < para.length - 1 ? (/ {2,}$/.test(l) || /\\$/.test(l) ? "<br>" : "\n") : "")).join("");
    out.push(tight ? html : `<p>${html}</p>`);
  }
  return out.join("\n");
}
function list(lines, start, base, used) {
  const first = RE_LIST.exec(lines[start]);
  const baseIndent = first[1].replace(/\t/g, "    ").length;
  const ordered = /\d/.test(first[2]);
  const startNum = ordered ? parseInt(first[2], 10) : 1;
  const items = [];
  let i = start, cur = null, loose = false, lastBlank = false;
  while (i < lines.length) {
    const l = lines[i];
    const m = RE_LIST.exec(l);
    const ind = indentOf(l);
    if (isBlank(l)) {
      // the list continues only if the next non-blank line is indented under it or is a sibling item
      let j = i + 1; while (j < lines.length && isBlank(lines[j])) j++;
      if (j >= lines.length) break;
      const mj = RE_LIST.exec(lines[j]), ij = indentOf(lines[j]);
      if (ij > baseIndent || (mj && ij === baseIndent && /\d/.test(mj[2]) === ordered)) {
        if (cur) cur.lines.push(""); lastBlank = true; i++; continue;
      }
      break;
    }
    if (m && ind >= baseIndent && ind < baseIndent + 2) {
      if (/\d/.test(m[2]) !== ordered) break;
      if (lastBlank && cur) loose = true;
      const contentCol = ind + m[2].length + Math.max(1, Math.min(m[3].length, 4));
      cur = { lines: [l.slice(Math.min(l.length, contentCol))], col: contentCol };
      items.push(cur); lastBlank = false; i++; continue;
    }
    if (ind < baseIndent && (m || startsBlock(lines, i))) break;
    if (!cur) break;
    if (ind >= cur.col - 1 || (!lastBlank && !startsBlock(lines, i))) {
      // nested content (indented) or a lazy continuation line of the item's paragraph
      cur.lines.push(ind >= cur.col - 1 ? l.slice(Math.min(ind, cur.col)) : l.trim());
      lastBlank = false; i++; continue;
    }
    if (ind > baseIndent) { cur.lines.push(l.slice(Math.min(ind, cur.col))); i++; continue; }
    break;
  }
  const tag = ordered ? "ol" : "ul";
  const html = `<${tag}${ordered && startNum !== 1 ? ` start="${startNum}"` : ""}>` +
    items.map(it => `<li>${blocks(it.lines, base, !loose, used)}</li>`).join("") + `</${tag}>`;
  return { html, next: i };
}

/* ====================================================================== graphs */
/* Drawn from ontology/structured via the server (/api/graph, which calls query.graph_for). The server returns
   bands (columns of node ids + merged edges, each edge carrying its facts) and node details; this code lays them
   out and draws them. A general rule is one node, never fanned out into effect edges. */
let GI = null;   // /api/graph/index: picker lists and counts
let GV = null;   // the graph on screen
const P_COLOR = { applies: "#d9b45b", removes: "#7cc9a6", blocks: "#8fb0c4", reduces: "#b69be0", has_rule: "#c79be0",
  confirmed_on: "#6fc3d6", exception_for: "#e07a5f", does_not_block: "#d86a5a", has_ability: "#7d6a4c",
  upgrades_into: "#7d6a4c", ignores: "#d86a5a", triggered_by: "#a9a08c", not_triggered_by: "#a9a08c", stacks_with: "#a9a08c" };
const P_LABEL = { applies: "applies", removes: "removes", blocks: "blocks", reduces: "reduces", has_rule: "has rule",
  confirmed_on: "wiki: confirmed on", exception_for: "wiki: exception", does_not_block: "does not block",
  has_ability: "has", upgrades_into: "upgrades into", ignores: "ignores", triggered_by: "triggered by",
  not_triggered_by: "not triggered by", stacks_with: "stacks with" };
/* how the fact is known -> line style */
const STYLE = {
  file: { dash: "", w: 1.6, label: "[file] confirmed from game data" },
  text: { dash: "7 4", w: 1.6, label: "[text] from in-game item / ability text" },
  wiki: { dash: "12 3 2 3", w: 1.6, label: "[wiki] wiki-confirmed" },
  rule: { dash: "4 2", w: 2.8, label: "by rule (holder → its general rule)" },
  inferred: { dash: "1.5 4", w: 1.6, label: "[inferred] an interpretation" },
};
const GROUP = {
  enemy: { color: "#d9b45b", rx: 3, cap: "on enemies" },
  own: { color: "#7cc9a6", rx: 14, cap: "on self / allies" },
  def: { color: "#8fb0c4", rx: 3, cap: "defends its holder against" },
  rule: { color: "#c79be0", rx: 3, cap: "general rules" },
  named: { color: "#c8bb9f", rx: 3, cap: "named in a wiki row" },
};
const GROUP_ORDER = { enemy: 0, own: 1, def: 2, rule: 3, named: 4, "": 5 };
const SLOT_HEX = { weapon: "#e8833a", vitality: "#74b84f", spirit: "#a77ee0" };
const slotCls = s => s ? "slot-" + s[0].toUpperCase() + s.slice(1) : "";
const tierTxt = t => t ? "T" + t : "base";
const SIDE_TXT = { enemy: "applied to enemies", own: "applied to self or allies", defended: "defended against" };  // graph_for target_side

function nodeSpec(id) {
  const n = GV.nodes[id], s = { id, label: n.label, sub: "", color: "#c8bb9f", icon: n.icon || null, rx: 3, rule: false, group: n.group || "" };
  if (n.type === "item") {
    const p = n.props || {}, slot = n.slot || p.slot;  // graph_for node field slot
    s.color = SLOT_HEX[slot] || "#c8bb9f";
    s.sub = [slot, p.tier ? "T" + p.tier : "", p.cost ? p.cost.toLocaleString() + " souls" : ""].filter(Boolean).join(" · ");
  } else if (n.type === "ability") {
    s.color = "#8fb0c4"; s.sub = `${n.hero_name} · ${n.ultimate ? "ultimate" : "ability " + n.slot}`;
  } else if (n.type === "effect") {
    const g = GROUP[n.group] || GROUP.enemy;
    s.color = g.color; s.rx = g.rx; const ek = n.effect_kind || (n.props || {}).kind;  // graph_for node field effect_kind
    s.sub = ek ? ek.replace("_", " ") : "";
  } else if (n.type === "rule") {
    s.color = GROUP.rule.color; s.rule = true; s.label = n.label;
    s.sub = `rule · ${n.confirmed.length} wiki-confirmed` + (n.exceptions.length ? ` · ${n.exceptions.length} exception${n.exceptions.length > 1 ? "s" : ""}` : "");
  } else if (n.type === "hero") {
    s.color = "#e0a6a0"; s.sub = "hero";
  }
  if (s.label.length > 46) { s.title = s.label; s.label = s.label.slice(0, 44) + "…"; }
  return s;
}
function edgeLabel(e) {
  let l = P_LABEL[e.p] || e.p.replace(/_/g, " ");
  if (e.tiers.length && e.tiers.some(t => t > 0)) l += " · " + e.tiers.map(tierTxt).join("/");
  if (e.style !== "wiki" && e.tags.includes("wiki")) l += " +wiki";
  return l;
}

const PRESETS = [
  { label: "Celeste", hash: "hero/Celeste" },
  { label: "Dispel Magic", hash: "item/Dispel Magic" },
  { label: "Cheat Death", hash: "item/Cheat Death" },
  { label: "Warden", hash: "hero/Warden" },
  { label: "Haze", hash: "hero/Haze" },
  { label: "Celeste vs Haze", hash: "matchup/Celeste/Haze" },
];

/* ---- layout + SVG */
let measureCtx = null;
function textW(t, font) {
  measureCtx = measureCtx || document.createElement("canvas").getContext("2d");
  measureCtx.font = font; return measureCtx.measureText(t).width;
}
function layoutBand(band) {
  const cols = band.cols.map(c => c.slice());
  const pos = {};
  const nb = {};
  for (const e of band.edges) { (nb[e.s] = nb[e.s] || []).push(e.o); (nb[e.o] = nb[e.o] || []).push(e.s); }
  const colOf = {};
  cols.forEach((c, ci) => c.forEach(n => colOf[n.id] = ci));
  const idx = {};
  const reindex = () => cols.forEach(c => c.forEach((n, i) => idx[n.id] = i));
  reindex();
  const bary = (n, ci, dir) => {
    const ns = (nb[n.id] || []).filter(x => colOf[x] === ci + dir);
    return ns.length ? ns.reduce((a, x) => a + idx[x], 0) / ns.length : idx[n.id];
  };
  // groups (on enemies / on self / rules ...) stay together; inside a group, order by the neighbours' positions
  const gsort = (c, b) => c.sort((x, y) => (GROUP_ORDER[x.group] - GROUP_ORDER[y.group]) || (b[x.id] - b[y.id]));
  for (let pass = 0; pass < 3; pass++) {
    for (let ci = 1; ci < cols.length; ci++) { const b = {}; cols[ci].forEach(n => b[n.id] = bary(n, ci, -1)); gsort(cols[ci], b); reindex(); }
    for (let ci = cols.length - 2; ci >= 0; ci--) { if (cols[ci].length < 2) continue; const b = {}; cols[ci].forEach(n => b[n.id] = bary(n, ci, 1)); gsort(cols[ci], b); reindex(); }
  }
  const F = '14px "Segoe UI", system-ui, sans-serif', FS = '11.5px "Segoe UI", system-ui, sans-serif';
  const GAP = 124, VG = 12, TOP = 30, CAP = 20;
  let x = 4;
  const heights = [], caps = [];
  cols.forEach((c, ci) => {
    const headW = band.heads && band.heads[ci] ? textW(band.heads[ci].toUpperCase(), 'bold 12.5px "Segoe UI", sans-serif') * 1.2 + 6 : 0;
    const w = c.length ? Math.max(120, headW, ...c.map(n => Math.max(textW(n.label, F), n.sub ? textW(n.sub, FS) : 0) + (n.icon ? 40 : 20))) : 60;
    const multi = new Set(c.map(n => n.group)).size > 1 || c.some(n => n.group === "own" || n.group === "rule");
    let y = 0, last = null;
    c.forEach(n => {
      if (multi && n.group !== last) {
        if (last !== null) y += 6;
        caps.push({ ci, x, y, text: (GROUP[n.group] || {}).cap || "" }); y += CAP; last = n.group;
      }
      const h = n.sub ? 44 : 32; pos[n.id] = { x, y, w, h, n }; y += h + VG;
    });
    heights.push(Math.max(0, y - VG));
    c.colX = x; c.colW = w;
    x += w + GAP;
  });
  const H = Math.max(...heights, 32);
  const offs = cols.map((c, ci) => TOP + (H - heights[ci]) / 2);
  cols.forEach((c, ci) => c.forEach(n => pos[n.id].y += offs[ci]));
  caps.forEach(cp => cp.y += offs[cp.ci]);
  return { cols, pos, caps, W: x - GAP + 8, H: H + TOP + 10 };
}
function drawBand(band, key) {
  const L = layoutBand(band);
  const { pos } = L;
  const parts = [];
  const defs = Object.entries(P_COLOR).map(([k, c]) =>
    `<marker id="ar-${key}-${k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${c}"/></marker>`).join("");
  parts.push(`<defs>${defs}</defs>`);
  L.cols.forEach((c, ci) => { if (band.heads && band.heads[ci] && c.length) parts.push(`<text class="colhead" x="${c.colX}" y="14">${esc(band.heads[ci])}</text>`); });
  L.caps.forEach(cp => parts.push(`<text class="gcap" x="${cp.x + 2}" y="${cp.y + 13}">${esc(cp.text)}</text>`));
  const labels = [];
  band.edges.forEach((e, ei) => {
    const a = pos[e.s], b = pos[e.o];
    if (!a || !b) return;
    let d, lx, ly, x1;
    const col = P_COLOR[e.p] || "#aaa", st = STYLE[e.style] || STYLE.file;
    const mk = `url(#ar-${key}-${P_COLOR[e.p] ? e.p : "applies"})`;
    if (a.x === b.x) {  // same column (e.g. a rule confirmed on an item next to it): a loop on the right
      const y1 = a.y + a.h / 2, y2 = b.y + b.h / 2, xr = a.x + a.w;
      d = `M${xr},${y1} C${xr + 60},${y1} ${xr + 60},${y2} ${xr},${y2}`;
      lx = xr + 46; ly = (y1 + y2) / 2; x1 = xr;
      parts.push(`<g class="edge" data-e="${ei}" data-s="${esc(e.s)}" data-o="${esc(e.o)}"><path d="${d}" stroke="${col}" stroke-dasharray="${st.dash}" stroke-width="${st.w}" stroke-linecap="round" marker-end="${mk}"/>` +
        `<path d="${d}" stroke="transparent" stroke-width="10"/><!--L${ei}--></g>`);
    } else {
      const leftFirst = a.x < b.x;
      const L1 = leftFirst ? a : b, R1 = leftFirst ? b : a;
      x1 = L1.x + L1.w; const y1 = L1.y + L1.h / 2, x2 = R1.x, y2 = R1.y + R1.h / 2;
      const dx = (x2 - x1) * 0.5;
      const markerAttr = leftFirst ? `marker-end="${mk}"` : `marker-start="${mk}"`;
      d = `M${x1},${y1} C${x1 + dx},${y1} ${x2 - dx},${y2} ${x2},${y2}`;
      const nL = L.cols.find(c => c.includes(L1.n)).length, nR = L.cols.find(c => c.includes(R1.n)).length;
      const t = nL * 2 < nR ? 0.72 : nR * 2 < nL ? 0.28 : 0.5, u = 1 - t;
      lx = u * u * u * x1 + 3 * u * u * t * (x1 + dx) + 3 * u * t * t * (x2 - dx) + t * t * t * x2;
      ly = u * u * u * y1 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * y2;
      parts.push(`<g class="edge" data-e="${ei}" data-s="${esc(e.s)}" data-o="${esc(e.o)}"><path d="${d}" stroke="${col}" stroke-dasharray="${st.dash}" stroke-width="${st.w}" stroke-linecap="round" ${markerAttr}/>` +
        `<path d="${d}" stroke="transparent" stroke-width="10"/><!--L${ei}--></g>`);
    }
    labels.push({ ei, lx, ly, text: edgeLabel(e), col, gap: Math.round(x1) });
  });
  // nudge labels in the same column gap so they don't sit on top of each other
  const byGap = {};
  labels.forEach(l => (byGap[l.gap] = byGap[l.gap] || []).push(l));
  const gapHeads = [];
  Object.values(byGap).forEach(ls => {
    if (ls.length > 2 && new Set(ls.map(l => l.text)).size === 1) {
      ls.forEach(l => l.hide = true);
      gapHeads.push(`<text x="${ls[0].gap + 62}" y="14" text-anchor="middle" style="fill:${ls[0].col};font-size:12.5px">${esc(ls[0].text)} →</text>`);
      return;
    }
    ls.sort((p, q) => p.ly - q.ly); for (let k = 1; k < ls.length; k++) if (ls[k].ly < ls[k - 1].ly + 15) ls[k].ly = ls[k - 1].ly + 15;
  });
  let svg = parts.join("") + gapHeads.join("");
  labels.forEach(l => {
    if (l.hide) { svg = svg.replace(`<!--L${l.ei}-->`, ""); return; }
    const w = textW(l.text, '11.5px "Segoe UI", system-ui, sans-serif') + 8;
    svg = svg.replace(`<!--L${l.ei}-->`, `<rect x="${l.lx - w / 2}" y="${l.ly - 8}" width="${w}" height="15" rx="2"/><text x="${l.lx}" y="${l.ly + 4}" text-anchor="middle" style="fill:${l.col}">${esc(l.text)}</text>`);
  });
  const maxY = Math.max(L.H, ...labels.map(l => l.ly + 12));
  const maxX = Math.max(L.W, ...labels.map(l => l.lx + 70));
  const nodes = Object.values(pos).map(p => {
    const n = p.n;
    const ty = n.sub ? p.y + 19 : p.y + p.h / 2 + 5;
    const tx = p.x + (n.icon ? 36 : 10);
    return `<g class="node${n.rule ? " rule" : ""}${n.group === "own" ? " own" : ""}" data-id="${esc(n.id)}">${n.title ? `<title>${esc(n.title)}</title>` : ""}` +
      `<rect class="box" x="${p.x}" y="${p.y}" width="${p.w}" height="${p.h}" rx="${n.rx}" stroke="${n.color}"${n.rule ? ' stroke-dasharray="6 3"' : ""}/>` +
      (n.rx > 6 ? "" : `<rect x="${p.x}" y="${p.y}" width="4" height="${p.h}" fill="${n.color}"/>`) +
      (n.icon ? `<image href="/${esc(n.icon)}" x="${p.x + 8}" y="${p.y + (p.h - 24) / 2}" width="24" height="24" preserveAspectRatio="xMidYMid slice"/>` : "") +
      `<text x="${tx}" y="${ty}">${esc(n.label)}</text>` +
      (n.sub ? `<text class="sub" x="${tx}" y="${p.y + 35}">${esc(n.sub)}</text>` : "") + `</g>`;
  }).join("");
  return `<svg class="g" data-band="${key}" width="${maxX}" height="${maxY}" viewBox="0 0 ${maxX} ${maxY}">${svg}${nodes}</svg>`;
}

/* legend: only what this graph draws */
function legendHtml(v) {
  const ps = new Set(), styles = new Set(), groups = new Set(), types = new Set();
  v.bands.forEach(b => b.edges.forEach(e => { ps.add(e.p); styles.add(e.style); }));
  Object.values(v.nodes).forEach(n => { types.add(n.type === "item" ? "item:" + (n.slot || (n.props || {}).slot || "") : (n.kind || n.type)); if (n.type === "effect") groups.add(n.group); });
  const line = (k) => `<span><svg width="38" height="10"><line x1="1" y1="5" x2="37" y2="5" stroke="#efe4cc" stroke-width="${STYLE[k].w}" stroke-dasharray="${STYLE[k].dash}" stroke-linecap="round"/></svg>${esc(STYLE[k].label)}</span>`;
  const box = (color, label, rx, dash) => `<span><svg width="22" height="14"><rect x="1" y="1" width="20" height="12" rx="${rx || 2}" fill="#19130d" stroke="${color}" stroke-width="1.6" ${dash ? 'stroke-dasharray="4 2"' : ""}/></svg>${esc(label)}</span>`;
  const nodeKeys = [];
  if (types.has("hero")) nodeKeys.push(box("#e0a6a0", "hero"));
  if (types.has("ability")) nodeKeys.push(box("#8fb0c4", "ability"));
  for (const s of ["weapon", "vitality", "spirit"]) if (types.has("item:" + s)) nodeKeys.push(box(SLOT_HEX[s], s + " item"));
  if (groups.has("enemy")) nodeKeys.push(box(GROUP.enemy.color, "effect on enemies"));
  if (groups.has("own")) nodeKeys.push(box(GROUP.own.color, "effect on self / allies (buff)", 6));
  if (groups.has("def")) nodeKeys.push(box(GROUP.def.color, "effect it defends against"));
  if (types.has("rule")) nodeKeys.push(box(GROUP.rule.color, "general rule (one node; click for its wiki list)", 2, true));
  return `<div class="legend">${[...ps].sort().map(p => `<span><i style="background:${P_COLOR[p] || "#aaa"}"></i>${esc(P_LABEL[p] || p)}</span>`).join("")}</div>
    <div class="legend">${Object.keys(STYLE).filter(k => styles.has(k)).map(line).join("")}</div>
    <div class="legend">${nodeKeys.join("")}<span class="muted">T1/T2/T3 on a line = the upgrade tier that adds the effect</span></div>`;
}

async function viewGraphs(arg) {
  GI = GI || await api("/api/graph/index");
  const parts = (arg || "").split("/").map(decodeURIComponent);
  const kind = ["hero", "item", "matchup"].includes(parts[0]) ? parts[0] : "hero";
  let url, curHash;
  if (kind === "hero") { const h = parts[1] || "Celeste"; url = "/api/graph?kind=hero&name=" + encodeURIComponent(h); curHash = "hero/" + h; }
  else if (kind === "item") { const i = parts[1] || "Dispel Magic"; url = "/api/graph?kind=item&name=" + encodeURIComponent(i); curHash = "item/" + i; }
  else { const a = parts[1] || "Celeste", b = parts[2] || "Haze"; url = `/api/graph?kind=matchup&a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}`; curHash = `matchup/${a}/${b}`; }
  let v = null, err = "";
  try { v = await api(url); } catch (e) { err = e.message; }
  GV = v;
  const opt = (list, sel) => list.map(x => `<option ${x === sel ? "selected" : ""}>${esc(x)}</option>`).join("");
  const m = GI.meta;
  $app.innerHTML = `
    <div class="gbar">
      ${PRESETS.map(p => `<a class="preset ${p.hash === curHash ? "on" : ""}" href="#/graphs/${p.hash.split("/").map(encodeURIComponent).join("/")}">${esc(p.label)}</a>`).join("")}
      <a class="preset" href="/viz/index.html" target="_blank" title="Built from the earlier prose table on 2026-12-12; these previews are the current view">Old explorer (prose table) ↗</a>
    </div>
    <div class="gbar picker">
      <label>Hero <select id="pkHero">${opt(GI.heroes, kind === "hero" ? parts[1] || "Celeste" : "Celeste")}</select></label><button id="goHero">Show</button>
      <label>Item <select id="pkItem">${opt(GI.items, kind === "item" ? parts[1] || "Dispel Magic" : "Dispel Magic")}</select></label><button id="goItem">Show</button>
      <label>Matchup <select id="pkA">${opt(GI.heroes, kind === "matchup" ? parts[1] || "Celeste" : "Celeste")}</select> vs <select id="pkB">${opt(GI.heroes, kind === "matchup" ? parts[2] || "Haze" : "Haze")}</select></label><button id="goMatch">Show</button>
    </div>
    <div class="gwrap">
      <div class="frame gcanvas" id="gcanvas">${v ? `
        <h3>${esc(v.title)}</h3><p class="why">${esc(v.why)}</p>${legendHtml(v)}
        ${v.bands.map((b, k) => `${b.title ? `<div class="band">${esc(b.title)}</div>` : ""}${drawBand({ ...b, cols: b.cols.map(c => c.map(nodeSpec)) }, "b" + k)}`).join("")}
        <p class="note">Data: ontology/structured via query.graph_for · ${m.entities.toLocaleString()} entities, ${m.relations.toLocaleString()} relations, ${m.rules} rules, ${m.wiki_rows} wiki rows · built ${esc(m.built)}.
          This graph: graph_for gave ${v.graph_for.nodes} nodes and ${v.graph_for.edges} relations; drawn as ${v.drawn.nodes} boxes and ${v.drawn.edges} lines (parallel facts share a line).</p>
        <details class="skips"><summary>${v.undrawn.length ? v.undrawn.length + " relations from graph_for that this view could not draw" : "Every relation graph_for returned is drawn"}</summary>${v.undrawn.map(u => `<div>${esc(u.s)} ${esc(u.p)} ${esc(u.o)} [${esc(u.tag)}] ${esc(u.src)}</div>`).join("")}</details>`
        : `<p class="muted">Nothing to draw for that choice. ${esc(err)}</p>`}
      </div>
      <aside class="frame side" id="side"><div class="kind">Details</div><p class="muted">Click a node or a line to see its facts, the source reference and how it is known. A rule node lists its wiki-confirmed abilities and items and its exceptions. Hover a node to highlight its connections.</p></aside>
    </div>`;
  const nav = h => { location.hash = "#/graphs/" + h.split("/").map(encodeURIComponent).join("/"); };
  document.getElementById("goHero").onclick = () => nav("hero/" + document.getElementById("pkHero").value);
  document.getElementById("goItem").onclick = () => nav("item/" + document.getElementById("pkItem").value);
  document.getElementById("goMatch").onclick = () => nav(`matchup/${document.getElementById("pkA").value}/${document.getElementById("pkB").value}`);
  if (!v) return;
  const canvas = document.getElementById("gcanvas");
  canvas.addEventListener("click", ev => {
    const nodeEl = ev.target.closest(".node"), edgeEl = ev.target.closest(".edge");
    const svg = ev.target.closest("svg.g");
    if (nodeEl) {
      canvas.querySelectorAll(".node.sel").forEach(x => x.classList.remove("sel"));
      nodeEl.classList.add("sel");
      showNode(nodeEl.dataset.id);
    } else if (edgeEl && svg) {
      showEdge(v.bands[+svg.dataset.band.slice(1)].edges[+edgeEl.dataset.e]);
    }
  });
  canvas.addEventListener("mouseover", ev => {
    const nodeEl = ev.target.closest(".node");
    const svg = ev.target.closest("svg.g");
    if (!nodeEl || !svg) return;
    const id = nodeEl.dataset.id, keep = new Set([id]);
    svg.querySelectorAll(".edge").forEach(e => {
      const on = e.dataset.s === id || e.dataset.o === id;
      e.classList.toggle("dim", !on); e.classList.toggle("hot", on);
      if (on) { keep.add(e.dataset.s); keep.add(e.dataset.o); }
    });
    svg.querySelectorAll(".node").forEach(n => n.classList.toggle("dim", !keep.has(n.dataset.id)));
  });
  canvas.addEventListener("mouseout", ev => {
    const svg = ev.target.closest("svg.g");
    if (!svg || (ev.relatedTarget && ev.relatedTarget.closest && ev.relatedTarget.closest(".node"))) return;
    svg.querySelectorAll(".dim,.hot").forEach(e => e.classList.remove("dim", "hot"));
  });
  document.getElementById("side").addEventListener("click", ev => {
    const a = ev.target.closest("[data-node]");
    if (a) { ev.preventDefault(); showNode(a.dataset.node); }
  });
}

/* ---- side panel */
const tagBadge = t => t ? `<span class="tag ${esc(t)}">${esc(t)}</span>` : "";
function srcHtml(src) {
  return (src || "").split(" + ").filter(Boolean).map(s => `<span class="row">${esc(s)}</span>`).join("");
}
function nameOf(id) {
  const n = GV.nodes[id];
  if (!n) return id;
  return n.type === "ability" ? `${n.hero_name} · ${n.label}` : n.type === "effect" ? `${n.label} (${(GROUP[n.group] || {}).cap || ""})` : n.label;
}
function nodeLink(id) { return GV.nodes[id] ? `<a href="#" data-node="${esc(id)}">${esc(nameOf(id))}</a>` : esc(id); }
function factHtml(f, e) {
  const bits = [];
  if (f.target) bits.push("target: " + f.target);
  if ("at_tier" in f) bits.push(f.at_tier ? `from upgrade T${f.at_tier}` : "base (no upgrade needed)");
  else if (e && e.rule_tier !== undefined) bits.push(e.rule_tier ? `rule from upgrade T${e.rule_tier}` : "rule at base");
  if (f.magnitude !== undefined) bits.push(`${f.magnitude}${f.unit && !String(f.unit).startsWith("%") ? " " : ""}${f.unit || ""}`);
  if (f.duration_s !== undefined) bits.push(`${f.duration_s}s`);
  return `<div class="fact"><b>${esc(P_LABEL[f.p] || f.p)}</b>${tagBadge(f.tag)}${f.p === "has_rule" ? tagBadge("rule") : ""}
    ${bits.length ? `<div>${esc(bits.join(" · "))}</div>` : ""}
    ${f.condition ? `<div class="note">condition: ${esc(f.condition)}</div>` : ""}${f.note ? `<div class="note">${esc(f.note)}</div>` : ""}
    <div class="note">source:</div>${srcHtml(f.src)}</div>`;
}
function showEdge(e) {
  const side = document.getElementById("side");
  side.innerHTML = `<div class="kind">Relation · ${esc((STYLE[e.style] || {}).label || e.style)}</div>
    <h3 style="font-size:18px">${nodeLink(e.s)} <span style="color:${P_COLOR[e.p] || "#aaa"}">${esc(edgeLabel(e))}</span> ${nodeLink(e.o)}</h3>
    ${e.facts.map(f => factHtml(f, e)).join("")}`;
}
function listEntry(x) {
  const bits = [x.effect ? "effect: " + x.effect : "", x.at_tier ? `after T${x.at_tier}` : "", x.scope ? "scope: " + x.scope : ""].filter(Boolean).join(" · ");
  return `<li>${x.o ? (GV.nodes[x.o] ? nodeLink(x.o) : esc(x.label)) : "<i>whole class</i>"}${bits ? ` <span class="note">(${esc(bits)})</span>` : ""}${x.note ? `<div class="note">${esc(x.note)}</div>` : ""}<div class="note">${esc(x.src || "")}</div></li>`;
}
function propsHtml(p) {
  const ks = Object.entries(p || {}).filter(([, val]) => val !== null && val !== undefined);
  return ks.length ? `<div class="note" style="color:var(--cream2)">${ks.map(([k, val]) => `${esc(k.replace(/_/g, " "))}: <b>${esc(val)}</b>`).join(" · ")}</div>` : "";
}
function showNode(id) {
  const n = GV.nodes[id], side = document.getElementById("side");
  if (!n) return;
  let head = "", body = "";
  if (n.type === "item") {
    head = `<div class="kind">Item</div><h3 class="${slotCls(n.slot || (n.props || {}).slot)}">${esc(n.label)}</h3>`;
  } else if (n.type === "ability") {
    head = `<div class="kind">Ability · ${nodeLink(n.hero)}</div><h3>${esc(n.label)}</h3><div class="note">${n.ultimate ? "Ultimate" : "Ability " + esc(n.slot)}</div>`;
    body = (n.upgrades || []).map(u => `<div class="fact"><b>T${esc(u.tier)} upgrade</b> ${esc(u.text || "")}
      ${(u.changes || []).length ? `<div class="note">${u.changes.map(c => `${esc(c.label || c.field)} ${c.delta > 0 ? "+" : ""}${esc(c.delta)}${esc(c.unit || "")}`).join(" · ")}</div>` : ""}${srcHtml(u.src)}</div>`).join("");
  } else if (n.type === "effect") {
    head = `<div class="kind">Effect · ${esc(n.effect_kind || (n.props || {}).kind || "")} · ${esc((GROUP[n.group] || {}).cap || "")}</div><h3>${esc(n.label)}</h3>` +
      ((n.target_side || []).length ? `<div class="note">in this graph: ${esc(n.target_side.map(x => SIDE_TXT[x] || x).join(", "))}</div>` : "");
  } else if (n.type === "hero") {
    head = `<div class="kind">Hero</div><h3>${esc(n.label)}</h3>` + (n.sheet ? `<div class="note">page: <a href="${readerHref(n.sheet)}">fact sheet</a></div>` : "");
  } else if (n.type === "rule") {
    const q = n.q || {};
    head = `<div class="kind">General rule · held by ${nodeLink(n.holder)}${GV.nodes[n.holder] ? "" : " " + esc(n.holder_label)}</div><h3 style="font-size:19px">${esc(n.label)}</h3>`;
    body = `<div class="note">covers: ${esc(n.covers.join(", "))}${n.except.length ? " · except: " + esc(n.except.join(", ")) : ""}</div>` +
      `<div class="note">${esc(["target: " + (q.target || "?"), q.part ? "part: " + q.part : "", "at_tier" in q ? (q.at_tier ? "from upgrade T" + q.at_tier : "base") : "",
        q.magnitude !== undefined ? `${q.magnitude}${q.unit || ""}` : "", q.duration_s !== undefined ? q.duration_s + "s" : ""].filter(Boolean).join(" · "))}</div>` +
      (q.condition ? `<div class="note">condition: ${esc(q.condition)}</div>` : "") +
      (q.cannot_activate_while ? `<div class="note">cannot activate while: ${esc(q.cannot_activate_while.join(", "))}</div>` : "") +
      `<div class="kind" style="margin-top:10px">Wiki-confirmed (${n.confirmed.length})</div>` +
      (n.confirmed.length ? `<ul>${n.confirmed.map(listEntry).join("")}</ul>` : `<div class="note">No wiki row names a specific ability or item for this rule; every match is "by rule".</div>`) +
      `<div class="kind" style="margin-top:10px">Exceptions (${n.exceptions.length})</div>` +
      (n.exceptions.length ? `<ul>${n.exceptions.map(listEntry).join("")}</ul>` : `<div class="note">None recorded beyond the rule's own text.</div>`);
  }
  const src = `<div class="note" style="margin-top:6px">fact source ${tagBadge(n.tag)}</div>${srcHtml(n.src)}`;
  const rels = [];
  GV.bands.forEach(b => b.edges.forEach(e => { if (e.s === id || e.o === id) rels.push(e); }));
  side.innerHTML = head + propsHtml(n.props) + `<div style="margin:8px 0">${body}${src}</div>` +
    `<div class="kind" style="margin-top:12px">${rels.length} line${rels.length === 1 ? "" : "s"} in this graph</div>` +
    rels.map(e => `<div class="fact">${e.s === id ? "" : nodeLink(e.s) + " "}<b style="color:${P_COLOR[e.p] || "#aaa"}">${esc(edgeLabel(e))}</b>${e.o === id ? "" : " " + nodeLink(e.o)} ${[...new Set(e.facts.map(f => f.tag))].map(tagBadge).join("")}${e.style === "rule" ? tagBadge("rule") : ""}
      ${e.facts.map(f => [f.target ? "target " + f.target : "", f.magnitude !== undefined ? `${f.magnitude}${f.unit || ""}` : "", f.duration_s !== undefined ? f.duration_s + "s" : "", f.condition || f.note || ""].filter(Boolean).join(" · ")).filter(Boolean).map(t => `<div class="note">${esc(t)}</div>`).join("")}</div>`).join("");
  side.scrollTop = 0;
  if (window.innerWidth <= 1200) side.scrollIntoView({ block: "nearest", behavior: "smooth" });
}

/* ====================================================================== live (live/coach_live.py -> /api/live) */
let liveTimer = null, liveTick = null, liveLast = null, liveFetchedAt = 0;
function stopLive() {
  if (liveTimer) clearInterval(liveTimer);
  if (liveTick) clearInterval(liveTick);
  liveTimer = liveTick = null; liveLast = null;
}
const liveInline = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/\n/g, "<br>");
function liveAgo(d) {
  if (!d || !d.published_ts || !d.server_time) return "";
  const s = Math.max(0, Math.round(d.server_time - d.published_ts + (Date.now() - liveFetchedAt) / 1000));
  return s < 90 ? `${s} s ago` : s < 5400 ? `${Math.round(s / 60)} min ago` : `${Math.round(s / 3600)} h ago`;
}
function liveRender(d) {
  const box = document.getElementById("live");
  if (!box) return stopLive();
  const st = d.status || "idle";
  if (st === "idle" || st === "unavailable") {
    box.innerHTML = `<div class="frame live-idle"><div class="live-idle-big">Waiting for a Tab press</div>
      <div class="muted">${esc(d.note || "")}</div>
      <div class="muted">Start the capture and <code>live/coach_live.py</code>; see <a href="${readerHref("live/README.md")}">live/README.md</a>.</div></div>`;
    return;
  }
  const parts = d.parts || {};
  const P = [["read", "Read"], ["buy", "Buy"], ["play", "Play"], ["cant_see", "Can't see"]];
  const have = P.some(([k]) => parts[k]);
  let body;
  if (st === "dry_run") {
    const z = d.prompt_size || {};
    body = `<div class="live-note">No model call (dry run). The state read below is what the model would get, with
      ~${(z.system_tokens_est || 0).toLocaleString()} tokens of rules and items (cached),
      ~${(z.hero_sheets_tokens_est || 0).toLocaleString()} tokens of hero sheets (cached for the match) and
      ~${(z.state_tokens_est || 0).toLocaleString()} tokens of state read.</div>`;
  } else if (st === "error" || st === "refused") {
    body = `<div class="live-note live-err">${esc(d.error || st)}</div>`;
  } else if (have) {
    body = `<div class="live-parts">${P.map(([k, label]) => parts[k] ? `<div class="live-part live-${k}">
      <div class="live-label">${label}</div><div class="live-text">${liveInline(parts[k])}</div></div>` : "").join("")}</div>`;
  } else {
    body = `<div class="live-parts"><div class="live-part"><div class="live-text">${liveInline(d.message || "(empty message)")}</div></div></div>`;
  }
  const T = d.timings || {}, u = d.usage || {};
  const meta = [
    d.model ? esc(d.served_by && d.served_by !== d.model ? `${d.model} -> ${d.served_by}` : d.model) : "",
    T.model_s ? `model ${T.model_s} s` : "",
    T.total_s != null ? `total ${T.total_s} s` : "",
    T.frame_to_publish_s != null ? `frame to screen ${T.frame_to_publish_s} s` : "",
    u.output_tokens != null ? `${(u.input_tokens || 0) + (u.cache_read_input_tokens || 0) + (u.cache_creation_input_tokens || 0)} in / ${u.output_tokens} out` : "",
    d.cost_usd_est != null ? `~$${d.cost_usd_est}` : "",
    d.skipped_frames ? `${d.skipped_frames} older frame(s) skipped` : "",
  ].filter(Boolean).join(" · ");
  const warn = (d.warnings || []).length;
  const keepOpen = document.querySelector("#live details.live-state")?.open ? " open" : "";
  box.innerHTML = `<div class="frame live-card live-${esc(st)}">
      <div class="live-head">
        <span class="live-clock">${esc(d.clock || "--:--")}</span>
        <span class="live-ago" id="live-ago">${esc(liveAgo(d))}</span>
        ${d.dry_run ? `<span class="live-badge">dry run</span>` : ""}
        ${st === "error" ? `<span class="live-badge bad">error</span>` : st === "refused" ? `<span class="live-badge bad">declined</span>` : ""}
        <span class="live-hero">${esc(d.hero || "")}</span>
      </div>
      ${body}
      <div class="live-meta">${meta}</div>
    </div>
    ${d.state_read ? `<details class="frame live-state"${keepOpen}><summary>State read${warn ? ` · ${warn} reading flag${warn > 1 ? "s" : ""}` : ""} · ${esc(d.frame || "")}</summary><pre>${esc(d.state_read)}</pre></details>` : ""}`;
}
async function livePoll() {
  let d;
  try { d = await api("/api/live"); } catch (e) {
    const a = document.getElementById("live-ago");
    if (a) a.textContent = "hub not reachable";
    return;
  }
  if (d.status === "unavailable" && liveLast) return;        // caught mid-write: keep the last copy
  liveFetchedAt = Date.now();
  const key = d.published_ts + "|" + d.status;
  if (!liveLast || liveLast.key !== key) liveRender(d);
  liveLast = { key, d };
  const a = document.getElementById("live-ago");
  if (a) a.textContent = liveAgo(d);
}
async function viewLive() {
  $app.innerHTML = `${sectionTitle("Live coach", "one Tab press in, one short message out · refreshes every 2 s")}<div id="live"></div>`;
  await livePoll();
  liveTimer = setInterval(livePoll, 2000);
  liveTick = setInterval(() => { const a = document.getElementById("live-ago"); if (a && liveLast) a.textContent = liveAgo(liveLast.d); }, 1000);
}