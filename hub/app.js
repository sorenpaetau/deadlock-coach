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
  const covTable = rows => `<table class="grid"><thead><tr><th>Hero</th><th>Fact sheet</th><th>Statistics</th><th>Playbook</th><th>Sources</th></tr></thead><tbody>
    ${rows.map(r => {
      const icon = ov.icons.heroes[r.name];
      const cell = (p, cls) => `<td class="c">${p ? `<a href="${readerHref(p)}" title="${esc(p)}"><span class="dot ${cls}"></span></a>` : ""}</td>`;
      return `<tr><td><span class="heroname">${icon ? `<img src="/${esc(icon)}" alt="">` : `<span style="width:26px"></span>`}
          <a href="#/graphs/hero/${encodeURIComponent(r.name)}" title="Graph preview">${esc(r.name)}</a></span></td>
        ${cell(r.sheet, "")}${cell(r.stats, "stats")}${cell(r.playbook, "play")}
        <td class="c">${r.sources ? r.sources : ""}</td></tr>`;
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
    ${sectionTitle("Hero coverage", `${ov.coverage.length} heroes · ${nPlay} with a playbook page · sources = rows in sources_fetched.md naming the hero`)}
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
let G = null;
const KIND_COLOR = { applies: "#d9b45b", removes: "#7cc9a6", blocks: "#8fb0c4", resists: "#b69be0", counters: "#e07a5f",
  has: "#7d6a4c", "does not stop": "#d86a5a", upgrades: "#7d6a4c" };
const DASH = { file: "", text: "7 4", inferred: "1.5 4" };
const SLOT_COLOR = { Weapon: "var(--weapon)", Vitality: "var(--vital)", Spirit: "var(--spirit)" };
const SLOT_HEX = { Weapon: "#e8833a", Vitality: "#74b84f", Spirit: "#a77ee0" };
const TAG_RANK = { inferred: 0, text: 1, file: 2 };
const ANSWER = new Set(["removes", "blocks", "reduces"]);

async function loadGraph() {
  if (G) return G;
  const d = await api("/api/graph");
  const byId = {}, out = {}, inn = {};
  d.nodes.forEach(n => byId[n.id] = n);
  d.rels.forEach(r => { (out[r.s] = out[r.s] || []).push(r); (inn[r.o] = inn[r.o] || []).push(r); });
  G = { ...d, byId, out, inn };
  return G;
}
function relLabel(r) {
  if (r.kind === "reduces") return r.o === "eff:healing" && /derived/.test(r.note || "") ? "counters" : "resists";
  if (r.kind === "has_ability") return "has";
  if (r.kind === "no_stop") return "does not stop";
  if (r.kind === "upgrades_into") return "upgrades";
  return r.kind;
}
const heroOf = n => n.type === "ability" ? G.byId[n.hero] : n.type === "hero" ? n : null;
function heroIcon(name) {
  const ic = G.icons.heroes;
  return ic[name] || ic[name.replace(/\s*\(.*\)$/, "")] || null;
}
function nodeSpec(id, extra) {
  const n = G.byId[id];
  const s = { id, label: n.name, sub: "", color: "#c8bb9f", icon: null, ...extra };
  if (n.type === "item") {
    s.color = SLOT_HEX[n.slot] || "#c8bb9f"; s.icon = G.icons.items[n.name];
    s.sub = s.sub || [n.slot, n.tier ? "T" + n.tier : "", n.cost ? n.cost.toLocaleString() + " souls" : ""].filter(Boolean).join(" · ");
  } else if (n.type === "ability") {
    const h = G.byId[n.hero];
    s.label = n.name; s.color = "#8fb0c4"; s.icon = heroIcon(h.name);
    s.sub = s.sub || `${h.name} · ${n.slot === "ult" ? "ultimate" : "ability " + n.slot}`;
  } else if (n.type === "effect") {
    s.color = "#d9b45b"; s.sub = s.sub || n.group;
  } else if (n.type === "hero") {
    s.color = "#e0a6a0"; s.icon = heroIcon(n.name); s.sub = s.sub || "hero";
  }
  return s;
}
/* merge parallel relations (e.g. two "applies" rows at different tiers) into one drawn edge */
function edgeFrom(rels) {
  const r0 = rels[0];
  const tag = rels.map(r => r.tag).sort((a, b) => TAG_RANK[b] - TAG_RANK[a])[0];
  const tiers = [...new Set(rels.map(r => r.tier).filter(Boolean))];
  const allTiered = rels.every(r => r.tier);
  const label = relLabel(r0) + (allTiered && tiers.length ? " · " + tiers.join("/") : "");
  return { s: r0.s, o: r0.o, kind: relLabel(r0), label, tag, rels };
}
function groupEdges(rels) {
  const m = new Map();
  for (const r of rels) { const k = r.s + "|" + r.o + "|" + relLabel(r); (m.get(k) || m.set(k, []).get(k)).push(r); }
  return [...m.values()].map(edgeFrom);
}
function answerScore(r) { return (r.rule ? 0 : 10) + TAG_RANK[r.tag] * 2 + ({ removes: 3, blocks: 2, reduces: 1 }[r.kind] || 0); }

/* pick a readable subset of "candidate" nodes that connect to target nodes: every target gets its best one or two,
   then nodes that connect to several targets, up to a total cap */
function pickCovering(targets, candRels, keyOf, perTarget, cap) {
  const byCand = new Map();
  for (const t of targets) for (const r of candRels(t)) {
    const k = keyOf(r, t);
    if (!byCand.has(k)) byCand.set(k, { k, score: 0, targets: new Set(), rels: [] });
    const c = byCand.get(k);
    if (!c.targets.has(t)) c.score += answerScore(r);
    c.targets.add(t); c.rels.push(r);
  }
  // score sums the facts: an explicit, game-file fact outranks a rule expansion even if the rule covers more targets
  const cands = [...byCand.values()].sort((a, b) => b.score - a.score || b.targets.size - a.targets.size || a.k.localeCompare(b.k));
  const chosen = new Set(), perCount = {};
  for (let round = 0; round < perTarget; round++)
    for (const t of targets) {
      if (chosen.size >= cap) break;
      if ((perCount[t] || 0) > round) continue;
      const best = cands.filter(c => !chosen.has(c.k) && c.targets.has(t))[0];
      if (best) { chosen.add(best.k); best.targets.forEach(x => perCount[x] = (perCount[x] || 0) + 1); }
    }
  const totals = {};
  for (const t of targets) totals[t] = cands.filter(c => c.targets.has(t)).length;
  return { chosen: cands.filter(c => chosen.has(c.k)), totals };
}

function relsOk(r, opts) { return opts.rules || !r.rule; }

/* ---- the three graph kinds; each returns {title, why, bands:[{title, cols:[[spec]], edges, heads}]} */
function heroGraph(heroName, opts) {
  const hid = "hero:" + heroName, hero = G.byId[hid];
  if (!hero) return null;
  const abil = hero.abilities.slice().sort((a, b) => String(G.byId[a].slot).localeCompare(String(G.byId[b].slot)));
  const abEdges = [], effects = new Set(), applied = new Set();
  for (const a of abil) {
    const rels = (G.out[a] || []).filter(r => r.kind !== "has_ability" && relsOk(r, opts));
    rels.forEach(r => { effects.add(r.o); if (r.kind === "applies") applied.add(r.o); });
    abEdges.push(...groupEdges(rels));
  }
  const targets = [...applied];
  const { chosen, totals } = pickCovering(targets,
    t => (G.inn[t] || []).filter(r => ANSWER.has(r.kind) && r.s.startsWith("item:") && relsOk(r, opts)),
    r => r.s, 3, 14);
  const ansEdges = groupEdges(chosen.flatMap(c => c.rels));
  const shown = {};
  ansEdges.forEach(e => shown[e.o] = (shown[e.o] || new Set()).add(e.s));
  const effCol = [...effects].map(e => {
    const more = applied.has(e) ? (totals[e] || 0) - (shown[e] ? shown[e].size : 0) : 0;
    return nodeSpec(e, applied.has(e) ? { sub: `${totals[e] || 0} items answer it` + (more > 0 ? ` · ${more} not shown` : "") } : {});
  });
  return {
    title: `${heroName}: abilities, effects, answers`,
    why: `What each of ${heroName}'s abilities applies, and the shop items that remove, block or resist it (up to three per effect, items that answer several effects first).`,
    bands: [{
      heads: ["Hero", "Abilities", "Effects", "Items that answer"],
      cols: [[nodeSpec(hid)], abil.map(a => nodeSpec(a)), effCol, chosen.map(c => nodeSpec(c.k))],
      edges: [...abil.map(a => ({ s: hid, o: a, kind: "has", label: "has", tag: "file", rels: (G.out[hid] || []).filter(r => r.o === a) })),
        ...abEdges, ...ansEdges],
    }],
  };
}

function itemGraph(itemName, opts) {
  const iid = "item:" + itemName, item = G.byId[iid];
  if (!item) return null;
  const rels = (G.out[iid] || []).filter(r => r.kind !== "upgrades_into");
  const edges = groupEdges(rels);
  const effects = [...new Set(rels.map(r => r.o))];
  const answered = [...new Set(rels.filter(r => ANSWER.has(r.kind)).map(r => r.o))];
  // one example ability per answered effect (game-file facts first), each drawn only to the effect it was picked
  // for, so the picture stays a fan rather than a hairball; the panel lists every ability
  const chosen = [], chosenSet = new Set(), totals = {};
  for (const e of answered) {
    const cand = (G.inn[e] || []).filter(r => r.kind === "applies" && r.s.startsWith("ab:"));
    totals[e] = new Set(cand.map(r => r.s)).size;
    cand.sort((a, b) => TAG_RANK[b.tag] - TAG_RANK[a.tag] || G.byId[a.s].hero.localeCompare(G.byId[b.s].hero));
    const pick = cand.find(r => !chosenSet.has(r.s));
    if (pick) { chosenSet.add(pick.s); chosen.push({ k: pick.s, rels: cand.filter(r => r.s === pick.s) }); }
  }
  const abEdges = groupEdges(chosen.flatMap(c => c.rels));
  const effCol = effects.map(e => {
    if (!answered.includes(e)) return nodeSpec(e);
    const n = totals[e] || 0;
    return nodeSpec(e, { sub: n ? `${n} hero abilities apply it · 1 shown` : "no hero ability applies it" });
  });
  const ups = (G.out[iid] || []).filter(r => r.kind === "upgrades_into").map(r => G.byId[r.o].name);
  const from = (G.inn[iid] || []).filter(r => r.kind === "upgrades_into").map(r => G.byId[r.s].name);
  return {
    title: `${itemName}: what it touches`,
    why: (PRESET_WHY[itemName] || `What ${itemName} applies, removes, blocks or resists, and an example hero ability for each effect it answers (click an effect for the full list).`) +
      (from.length ? ` Built from ${from.join(", ")}.` : "") + (ups.length ? ` Upgrades into ${ups.join(", ")}.` : ""),
    bands: [{
      heads: ["Item", "Effects", "Example hero ability"],
      cols: [[nodeSpec(iid)], effCol, chosen.map(c => nodeSpec(c.k))],
      edges: [...edges, ...abEdges],
    }],
  };
}

function matchBand(A, B, opts) {
  const ha = G.byId["hero:" + A], hb = G.byId["hero:" + B];
  const abil = ha.abilities;
  const relsA = abil.flatMap(a => (G.out[a] || []).filter(r => r.kind === "applies"));
  const effects = [...new Set(relsA.map(r => r.o))];
  const bAbil = new Set(hb.abilities);
  const { chosen, totals } = pickCovering(effects,
    t => (G.inn[t] || []).filter(r => ANSWER.has(r.kind) && relsOk(r, opts) && (r.s.startsWith("item:") || bAbil.has(r.s))),
    r => r.s, 3, 14);
  const ansEdges = groupEdges(chosen.flatMap(c => c.rels));
  const shown = {};
  ansEdges.forEach(e => shown[e.o] = (shown[e.o] || new Set()).add(e.s));
  const answers = chosen.map(c => nodeSpec(c.k)).sort((x, y) => (G.byId[x.id].type === "ability" ? -1 : 0) - (G.byId[y.id].type === "ability" ? -1 : 0));
  return {
    title: `${A} brings → ${B} answers with`,
    heads: [`${A}'s abilities`, "Effects", `${B}'s answers (own abilities and items)`],
    cols: [abil.map(a => nodeSpec(a)), effects.map(e => {
      const more = (totals[e] || 0) - (shown[e] ? shown[e].size : 0);
      return nodeSpec(e, { sub: `${totals[e] || 0} answers` + (more > 0 ? ` · ${more} not shown` : "") });
    }), answers],
    edges: [...groupEdges(relsA), ...ansEdges],
  };
}
function matchupGraph(A, B, opts) {
  if (!G.byId["hero:" + A] || !G.byId["hero:" + B]) return null;
  return {
    title: `Matchup: ${A} against ${B}`,
    why: `The effects each side brings and what the other side can answer them with: its own abilities first, then items (up to three per effect).`,
    bands: [matchBand(A, B, opts), matchBand(B, A, opts)],
  };
}

const PRESET_WHY = {
  "Dispel Magic": "The removal item: an active cleanse whose list is mostly inferred from a general rule (\"removes debuffs\"), which is why many lines are dotted.",
  "Healbane": "The cheap anti-heal: applies healing reduction, which counters every hero ability that heals.",
  "Unstoppable": "The immunity item: suppresses stun, silence, sleep, root and disarm for a few seconds, and the page also records what still gets through.",
};
const PRESETS = [
  { label: "Celeste", hash: "hero/Celeste" },
  { label: "Dispel Magic", hash: "item/Dispel Magic" },
  { label: "Healbane", hash: "item/Healbane" },
  { label: "Unstoppable", hash: "item/Unstoppable" },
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
  for (let pass = 0; pass < 3; pass++) {
    for (let ci = 1; ci < cols.length; ci++) { const b = {}; cols[ci].forEach(n => b[n.id] = bary(n, ci, -1)); cols[ci].sort((x, y) => b[x.id] - b[y.id]); reindex(); }
    for (let ci = cols.length - 2; ci >= 0; ci--) { if (cols[ci].length < 2) continue; const b = {}; cols[ci].forEach(n => b[n.id] = bary(n, ci, 1)); cols[ci].sort((x, y) => b[x.id] - b[y.id]); reindex(); }
  }
  const F = '14px "Segoe UI", system-ui, sans-serif', FS = '11.5px "Segoe UI", system-ui, sans-serif';
  const GAP = 112, VG = 12, TOP = 30;
  let x = 4;
  const heights = [];
  cols.forEach((c, ci) => {
    const headW = band.heads && band.heads[ci] ? textW(band.heads[ci].toUpperCase(), 'bold 12.5px "Segoe UI", sans-serif') * 1.2 + 6 : 0;
    const w = Math.max(120, headW, ...c.map(n => Math.max(textW(n.label, F), n.sub ? textW(n.sub, FS) : 0) + (n.icon ? 40 : 20)));
    let y = 0;
    c.forEach(n => { const h = n.sub ? 44 : 32; pos[n.id] = { x, y, w, h, n }; y += h + VG; });
    heights.push(y - VG);
    c.colX = x; c.colW = w;
    x += w + GAP;
  });
  const H = Math.max(...heights, 32);
  cols.forEach((c, ci) => { const off = TOP + (H - heights[ci]) / 2; c.forEach(n => pos[n.id].y += off); });
  return { cols, pos, W: x - GAP + 8, H: H + TOP + 10 };
}
function drawBand(band, key) {
  const L = layoutBand(band);
  const { pos } = L;
  const parts = [];
  const defs = Object.entries(KIND_COLOR).map(([k, c]) =>
    `<marker id="ar-${key}-${k.replace(/\s/g, "_")}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${c}"/></marker>`).join("");
  parts.push(`<defs>${defs}</defs>`);
  L.cols.forEach((c, ci) => { if (band.heads && band.heads[ci]) parts.push(`<text class="colhead" x="${c.colX}" y="14">${esc(band.heads[ci])}</text>`); });
  const labels = [];
  band.edges.forEach((e, ei) => {
    const a = pos[e.s], b = pos[e.o];
    if (!a || !b) return;
    const leftFirst = a.x < b.x;
    const L1 = leftFirst ? a : b, R1 = leftFirst ? b : a;
    const x1 = L1.x + L1.w, y1 = L1.y + L1.h / 2, x2 = R1.x, y2 = R1.y + R1.h / 2;
    const dx = (x2 - x1) * 0.5;
    const col = KIND_COLOR[e.kind] || "#aaa";
    const mk = `url(#ar-${key}-${e.kind.replace(/\s/g, "_")})`;
    const markerAttr = leftFirst ? `marker-end="${mk}"` : `marker-start="${mk}"`;
    const d = `M${x1},${y1} C${x1 + dx},${y1} ${x2 - dx},${y2} ${x2},${y2}`;
    // put the label where the lines are spread out: near the wider column
    const nL = L.cols.find(c => c.includes(L1.n)).length, nR = L.cols.find(c => c.includes(R1.n)).length;
    const t = nL * 2 < nR ? 0.72 : nR * 2 < nL ? 0.28 : 0.5, u = 1 - t;
    const lx = u * u * u * x1 + 3 * u * u * t * (x1 + dx) + 3 * u * t * t * (x2 - dx) + t * t * t * x2;
    const ly = u * u * u * y1 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * y2;
    labels.push({ ei, lx, ly, text: e.label, col, gap: Math.round(x1) });
    parts.push(`<g class="edge" data-e="${ei}" data-s="${esc(e.s)}" data-o="${esc(e.o)}"><path d="${d}" stroke="${col}" stroke-dasharray="${DASH[e.tag] || ""}" stroke-linecap="round" ${markerAttr}/>` +
      `<path d="${d}" stroke="transparent" stroke-width="10"/><!--L${ei}--></g>`);
  });
  // nudge labels in the same column gap so they don't sit on top of each other
  const byGap = {};
  labels.forEach(l => (byGap[l.gap] = byGap[l.gap] || []).push(l));
  const gapHeads = [];
  Object.values(byGap).forEach(ls => {
    // every line in this gap says the same thing: say it once above the gap instead of on each line
    if (ls.length > 2 && new Set(ls.map(l => l.text)).size === 1) {
      ls.forEach(l => l.hide = true);
      gapHeads.push(`<text x="${ls[0].gap + 56}" y="14" text-anchor="middle" style="fill:${ls[0].col};font-size:12.5px">${esc(ls[0].text)} →</text>`);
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
  const nodes = Object.values(pos).map(p => {
    const n = p.n;
    const ty = n.sub ? p.y + 19 : p.y + p.h / 2 + 5;
    const tx = p.x + (n.icon ? 36 : 10);
    return `<g class="node" data-id="${esc(n.id)}"><rect class="box" x="${p.x}" y="${p.y}" width="${p.w}" height="${p.h}" rx="3" stroke="${n.color}"/>` +
      `<rect x="${p.x}" y="${p.y}" width="4" height="${p.h}" fill="${n.color}"/>` +
      (n.icon ? `<image href="/${esc(n.icon)}" x="${p.x + 8}" y="${p.y + (p.h - 24) / 2}" width="24" height="24" preserveAspectRatio="xMidYMid slice"/>` : "") +
      `<text x="${tx}" y="${ty}">${esc(n.label)}</text>` +
      (n.sub ? `<text class="sub" x="${tx}" y="${p.y + 35}">${esc(n.sub)}</text>` : "") + `</g>`;
  }).join("");
  return `<svg class="g" data-band="${key}" width="${L.W}" height="${maxY}" viewBox="0 0 ${L.W} ${maxY}">${svg}${nodes}</svg>`;
}

function legendHtml() {
  const kinds = ["applies", "removes", "blocks", "resists", "counters", "does not stop", "has"];
  const line = (dash, label) => `<span><svg width="34" height="10"><line x1="1" y1="5" x2="33" y2="5" stroke="#efe4cc" stroke-width="1.8" stroke-dasharray="${dash}" stroke-linecap="round"/></svg>${label}</span>`;
  return `<div class="legend">${kinds.map(k => `<span><i style="background:${KIND_COLOR[k]}"></i>${k}</span>`).join("")}</div>
    <div class="legend">${line("", "[file] from the game files")}${line("7 4", "[text] from in-game item and ability text")}${line("1.5 4", "[inferred] from a general rule")}
      <span><i style="background:var(--weapon)"></i>weapon item</span><span><i style="background:var(--vital)"></i>vitality item</span>
      <span><i style="background:var(--spirit)"></i>spirit item</span><span><i style="background:var(--effect)"></i>effect</span>
      <span><i style="background:var(--ability)"></i>ability</span><span><i style="background:var(--hero)"></i>hero</span></div>`;
}

async function viewGraphs(arg) {
  await loadGraph();
  const parts = (arg || "").split("/").map(decodeURIComponent);
  const kind = parts[0] || "hero";
  const opts = { rules: localStorage.getItem("hub.rules") !== "0" };
  let spec = null, curHash = "";
  if (kind === "hero") { spec = heroGraph(parts[1] || "Celeste", opts); curHash = "hero/" + (parts[1] || "Celeste"); }
  else if (kind === "item") { spec = itemGraph(parts[1] || "Dispel Magic", opts); curHash = "item/" + (parts[1] || "Dispel Magic"); }
  else if (kind === "matchup") { spec = matchupGraph(parts[1] || "Celeste", parts[2] || "Haze", opts); curHash = `matchup/${parts[1] || "Celeste"}/${parts[2] || "Haze"}`; }
  const heroes = G.nodes.filter(n => n.type === "hero").map(n => n.name).sort();
  const items = G.nodes.filter(n => n.type === "item" && (G.out[n.id] || []).some(r => r.kind !== "upgrades_into")).map(n => n.name).sort();
  const opt = (list, sel) => list.map(x => `<option ${x === sel ? "selected" : ""}>${esc(x)}</option>`).join("");
  const nRule = G.rels.filter(r => r.rule).length;
  $app.innerHTML = `
    <div class="gbar">
      ${PRESETS.map(p => `<a class="preset ${p.hash === curHash ? "on" : ""}" href="#/graphs/${p.hash.split("/").map(encodeURIComponent).join("/")}">${esc(p.label)}</a>`).join("")}
      <a class="preset" href="/viz/index.html" target="_blank">Full explorer ↗</a>
    </div>
    <div class="gbar picker">
      <label>Hero <select id="pkHero">${opt(heroes, kind === "hero" ? parts[1] : "Celeste")}</select></label><button id="goHero">Show</button>
      <label>Item <select id="pkItem">${opt(items, kind === "item" ? parts[1] : "Dispel Magic")}</select></label><button id="goItem">Show</button>
      <label>Matchup <select id="pkA">${opt(heroes, kind === "matchup" ? parts[1] : "Celeste")}</select> vs <select id="pkB">${opt(heroes, kind === "matchup" ? parts[2] : "Haze")}</select></label><button id="goMatch">Show</button>
      <label title="${nRule} relations come from expanding a general rule such as 'removes debuffs' or 'debuff resist' to every debuff type"><input type="checkbox" id="rules" ${opts.rules ? "checked" : ""}> include rule-expanded answers</label>
    </div>
    <div class="gwrap">
      <div class="frame gcanvas" id="gcanvas">${spec ? `
        <h3>${esc(spec.title)}</h3><p class="why">${esc(spec.why)}</p>${legendHtml()}
        ${spec.bands.map((b, k) => `${b.title ? `<div class="band">${esc(b.title)}</div>` : ""}${drawBand(b, "b" + k)}`).join("")}
        <p class="note">Data: viz/build_data.py run in memory over ${G.sources.map(esc).join(", ")} · game build ${esc(G.build)} · ${G.nodes.length} nodes, ${G.rels.length} relations · read ${esc(G.generated)}.</p>
        <details class="skips"><summary>${G.skipped.length} table rows the extractor could not map (fix them in the markdown)</summary>${G.skipped.map(s => `<div>[${esc(s.src.split("/").pop())}] ${esc(s.reason)}${s.row ? "<br>" + esc(s.row.slice(0, 220)) : ""}</div>`).join("")}</details>`
        : `<p class="muted">Nothing to draw for that choice.</p>`}
      </div>
      <aside class="frame side" id="side"><div class="kind">Details</div><p class="muted">Click a node or a line to see its facts and the source row it came from. Hover a node to highlight its connections.</p></aside>
    </div>`;
  const nav = h => { location.hash = "#/graphs/" + h.split("/").map(encodeURIComponent).join("/"); };
  document.getElementById("goHero").onclick = () => nav("hero/" + document.getElementById("pkHero").value);
  document.getElementById("goItem").onclick = () => nav("item/" + document.getElementById("pkItem").value);
  document.getElementById("goMatch").onclick = () => nav(`matchup/${document.getElementById("pkA").value}/${document.getElementById("pkB").value}`);
  document.getElementById("rules").onchange = e => { localStorage.setItem("hub.rules", e.target.checked ? "1" : "0"); route(); };
  if (!spec) return;
  const canvas = document.getElementById("gcanvas");
  const allEdges = spec.bands.map(b => b.edges);
  canvas.addEventListener("click", ev => {
    const nodeEl = ev.target.closest(".node"), edgeEl = ev.target.closest(".edge");
    const svg = ev.target.closest("svg.g");
    if (nodeEl) {
      canvas.querySelectorAll(".node.sel").forEach(x => x.classList.remove("sel"));
      nodeEl.classList.add("sel");
      showNode(nodeEl.dataset.id);
    } else if (edgeEl && svg) {
      showEdge(allEdges[+svg.dataset.band.slice(1)][+edgeEl.dataset.e]);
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
function srcLink(src) {
  return /\.md$/.test(src) ? `<a href="${readerHref(src)}">${esc(src)}</a>` : /\*/.test(src) ? esc(src) : `<a href="/${encodeURI(src)}" target="_blank">${esc(src)}</a>`;
}
const tagBadge = t => `<span class="tag ${esc(t)}">${esc(t)}</span>`;
function relFact(r, selfId) {
  const other = r.s === selfId ? r.o : r.s;
  const on = G.byId[other];
  const dir = r.s === selfId ? relLabel(r) : `${relLabel(r)} ←`;
  const oname = on ? (on.type === "ability" ? `${G.byId[on.hero].name} · ${on.name}` : on.name) : other;
  const bits = ["detail", "magnitude", "duration"].map(k => r[k]).filter(Boolean).map(esc).join(" · ");
  return `<div class="fact"><b>${esc(dir)}</b> <a href="#" data-node="${esc(other)}">${esc(oname)}</a>${r.tier ? ` <span class="note">(${esc(r.tier)})</span>` : ""}${tagBadge(r.tag)}
    ${bits ? `<div>${bits}</div>` : ""}${r.note ? `<div class="note">${esc(r.note)}</div>` : ""}
    <div class="note">source: ${(r.srcs || []).map(srcLink).join(", ")}</div>
    ${(r.rows || []).slice(0, 3).map(row => `<span class="row">${esc(row)}</span>`).join("")}</div>`;
}
function showEdge(e) {
  const side = document.getElementById("side");
  const a = G.byId[e.s], b = G.byId[e.o];
  side.innerHTML = `<div class="kind">Relation</div><h3>${esc(a.name)} <span style="color:${KIND_COLOR[e.kind]}">${esc(e.label)}</span> ${esc(b.name)}</h3>
    ${e.rels.map(r => relFact(r, r.s)).join("")}`;
}
function showNode(id) {
  const n = G.byId[id], side = document.getElementById("side");
  if (!n) return;
  const slug = s => s.toLowerCase().replace(/\s*\((.*)\)/, "-$1").replace(/&/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  let head = "", body = "";
  if (n.type === "item") {
    head = `<div class="kind">Item</div><h3 class="slot-${esc(n.slot)}">${esc(n.name)}</h3>
      <div>${[`<span class="slot-${esc(n.slot)}">${esc(n.slot)}</span>`, n.tier ? "Tier " + n.tier : "", n.cost ? n.cost.toLocaleString() + " souls" : "", esc(n.activation || "")].filter(Boolean).join(" · ")}</div>`;
    body = (n.text || []).map(t => `<div class="note" style="color:var(--cream2)">${esc(t)}</div>`).join("") + `<div class="note">source: ${srcLink("out/items.md")}</div>`;
  } else if (n.type === "ability") {
    const h = G.byId[n.hero];
    head = `<div class="kind">Ability · <a href="#" data-node="${esc(h.id)}">${esc(h.name)}</a></div><h3>${esc(n.name)}</h3><div class="note">${n.slot === "ult" ? "Ultimate" : "Ability " + esc(n.slot)}${n.channel ? " · " + esc(n.channel) : ""}</div>`;
    body = (n.text || []).map(t => `<div class="note" style="color:var(--cream2)">${esc(t)}</div>`).join("") + (h.file ? `<div class="note">source: ${srcLink(h.file)}</div>` : "");
  } else if (n.type === "effect") {
    head = `<div class="kind">Effect · ${esc(n.group)}</div><h3>${esc(n.name)}</h3>`;
    body = (n.text || []).slice(0, 4).map(t => `<div class="md" style="font-size:14.5px;line-height:1.55">${inline(t, n.page)}</div>`).join("") + `<div class="note">page: ${srcLink(n.page)}</div>`;
  } else if (n.type === "hero") {
    const s = slug(n.name);
    head = `<div class="kind">Hero</div><h3>${esc(n.name)}</h3>`;
    body = (n.stats || []).map(t => `<div class="note" style="color:var(--cream2)">${esc(t)}</div>`).join("") +
      `<div class="note">pages: <a href="${readerHref(`ontology/heroes/${s}.md`)}">fact sheet</a> · <a href="${readerHref(`stats/heroes/${s}.md`)}">statistics</a> · <a href="${readerHref(`playbook/heroes/${s}.md`)}">playbook</a> (if it exists)</div>` +
      `<div class="fact">Abilities: ${(n.abilities || []).map(a => `<a href="#" data-node="${esc(a)}">${esc(G.byId[a].name)}</a>`).join(", ")}</div>`;
  }
  const rels = [...(G.out[id] || []), ...(G.inn[id] || [])].filter(r => r.kind !== "has_ability");
  const order = { applies: 0, removes: 1, blocks: 2, reduces: 3, no_stop: 4, upgrades_into: 5 };
  rels.sort((a, b) => (order[a.kind] - order[b.kind]) || (TAG_RANK[b.tag] - TAG_RANK[a.tag]));
  const LIM = 40;
  side.innerHTML = head + `<div style="margin:8px 0">${body}</div>` +
    `<div class="kind" style="margin-top:12px">${rels.length} relations in the ontology</div>` +
    rels.slice(0, LIM).map(r => relFact(r, id)).join("") +
    (rels.length > LIM ? `<div class="note">… ${rels.length - LIM} more; see the full explorer.</div>` : "");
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