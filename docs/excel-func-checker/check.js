// Excel関数 → スプレッドシート 互換チェック（ブラウザ版とテストで共用）。規則は rules.json。
(function (root) {
  function strip(f) { return f.replace(/"(?:[^"]|"")*"/g, '""'); }
  function cells(text) {
    const out = [];
    text.split(/\r?\n/).forEach((line, i) => {
      const parts = line.split("\t");
      const fs = parts.filter(p => p.trim().startsWith("="));
      if (fs.length) fs.forEach(f => out.push({ line: i + 1, f: f.trim() }));
      else if (line.includes("(")) out.push({ line: i + 1, f: line.trim() });
    });
    return out;
  }
  function checkFormula(f, R) {
    const S = new Set(R.sheets), s = strip(f), hits = [], seen = new Set();
    const re = /(?:_xlfn\.|_xlws\.)?([A-Za-z][A-Za-z0-9._]*)\s*\(/g;
    let m;
    while ((m = re.exec(s))) {
      const prev = m.index > 0 ? s[m.index - 1] : "";
      if (/[A-Za-z0-9_.$]/.test(prev)) continue;
      const name = m[1].toUpperCase();
      if (seen.has(name)) continue;
      seen.add(name);
      const n = R.notes[name];
      if (n) {
        if (name === "REGEXEXTRACT" && argCount(s, m.index + m[0].length) <= 2) continue;
        if (name === "SORT" && !/-1/.test(argsText(s, m.index + m[0].length))) continue;
        hits.push({ level: n.level, name: name, msg: n.msg, alt: n.alt });
      } else if (!S.has(name)) {
        hits.push({ level: "unknown", name: name, msg: "スプレッドシートの関数一覧に無い名前。打ち間違い・LET/LAMBDAで付けた名前・アドインの関数でないか確かめる", alt: "" });
      }
    }
    R.syntax.forEach(x => {
      const base = x.id === "extbook" ? f : s;
      if (new RegExp(x.re, "u").test(base)) hits.push({ level: x.level, name: x.id, msg: x.msg, alt: "" });
    });
    return hits;
  }
  function argsText(s, start) {
    let d = 1, i = start;
    for (; i < s.length && d > 0; i++) { if (s[i] === "(") d++; else if (s[i] === ")") d--; }
    return s.slice(start, i - 1);
  }
  function argCount(s, start) {
    const t = argsText(s, start); let d = 0, n = t.trim() ? 1 : 0;
    for (const c of t) { if (c === "(" || c === "{") d++; else if (c === ")" || c === "}") d--; else if (c === "," && d === 0) n++; }
    return n;
  }
  function check(text, R) { return cells(text).map(c => ({ line: c.line, formula: c.f, hits: checkFormula(c.f, R) })); }
  const api = { check: check, checkFormula: checkFormula };
  if (typeof module !== "undefined") module.exports = api; else root.ExcelFuncCheck = api;
})(this);
