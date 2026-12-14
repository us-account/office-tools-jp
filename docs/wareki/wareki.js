// 和暦⇔西暦 一括変換（wareki_convert.py と同じ判定。cases.json で両方を試験している）
const ERAS = [
  ["令和", "R", [2019, 5, 1]],
  ["平成", "H", [1989, 1, 8]],
  ["昭和", "S", [1926, 12, 25]],
  ["大正", "T", [1912, 7, 30]],
  ["明治", "M", [1868, 1, 25]],
];
const BY_KEY = {};
for (const e of ERAS) { BY_KEY[e[0]] = BY_KEY[e[1]] = BY_KEY[e[1].toLowerCase()] = e; }
const LIGA = { "㋿": "令和", "㍻": "平成", "㍼": "昭和", "㍽": "大正", "㍾": "明治" };
const RE_WAREKI = /^(令和|平成|昭和|大正|明治|[RHSTMrhstm])\s*(元|\d{1,2})\s*(?:年|[./\-])?\s*(?:(\d{1,2})\s*(?:月|[./\-])?\s*(?:(\d{1,2})\s*日?)?)?$/;
const RE_SEIREKI = /^(\d{4})\s*(?:年|[./\-])?\s*(?:(\d{1,2})\s*(?:月|[./\-])?\s*(?:(\d{1,2})\s*日?)?)?$/;
const RE_COMPACT = /^(\d{4})(\d{2})(\d{2})$/;
const cmp = (a, b) => (a[0] - b[0]) || (a[1] - b[1]) || (a[2] - b[2]);
function eraOf(y, m, d) {
  for (const [name, abbr, st] of ERAS) if (cmp([y, m, d], st) >= 0) return [name, abbr, y - st[0] + 1];
  return null;
}
const fmtW = (name, n) => `${name}${n === 1 ? "元" : n}年`;
const pad = n => String(n).padStart(2, "0");
function full(out, y, mo, d, expect) {
  const t = new Date(Date.UTC(y, mo - 1, d));
  if (mo < 1 || mo > 12 || t.getUTCFullYear() !== y || t.getUTCMonth() !== mo - 1 || t.getUTCDate() !== d) { out.note = "存在しない日付です"; return out; }
  const e = eraOf(y, mo, d);
  if (!e) { out.note = "明治より前は変換しません"; return out; }
  const [name, abbr, n] = e;
  out.seireki = `${y}/${pad(mo)}/${pad(d)}`;
  out.wareki = `${fmtW(name, n)}${mo}月${d}日`;
  out.abbr = `${abbr}${n}.${mo}.${d}`;
  if (expect && expect !== name) out.note = `${expect}にはない日付です（正しくは${out.wareki}）`;
  return out;
}
function convert(raw) {
  const t = raw.trim();
  let s = t.normalize("NFKC").replace(/[（）()]/g, "");
  if (LIGA[t[0]]) s = (LIGA[t[0]] + t.slice(1)).normalize("NFKC").replace(/[（）()]/g, "");
  const out = { input: t, seireki: "", wareki: "", abbr: "", note: "" };
  if (!s) return out;
  let m = s.match(RE_WAREKI);
  if (m) {
    const [name, abbr, st] = BY_KEY[m[1]];
    const n = m[2] === "元" ? 1 : Number(m[2]);
    const y = st[0] + n - 1;
    if (m[3] && m[4]) return full(out, y, Number(m[3]), Number(m[4]), name);
    if (m[3]) {
      const mo = Number(m[3]);
      if (mo < 1 || mo > 12) { out.note = "月が1〜12ではありません"; return out; }
      out.seireki = `${y}/${pad(mo)}`; out.wareki = `${fmtW(name, n)}${mo}月`; out.abbr = `${abbr}${n}.${mo}`;
      return out;
    }
    out.seireki = `${y}年`; out.wareki = fmtW(name, n); out.abbr = `${abbr}${n}`;
    return out;
  }
  m = s.match(RE_COMPACT) || s.match(RE_SEIREKI);
  if (m) {
    const y = Number(m[1]);
    if (m[2] && m[3]) return full(out, y, Number(m[2]), Number(m[3]));
    const e = eraOf(y, 12, 31);
    if (!e) { out.note = "明治より前は変換しません"; return out; }
    const [name, abbr, n] = e;
    out.seireki = `${y}年`; out.wareki = fmtW(name, n); out.abbr = `${abbr}${n}`;
    const st = BY_KEY[name][2];
    if (st[0] === y && !(st[1] === 1 && st[2] === 1)) {
      const prevDay = new Date(Date.UTC(st[0], st[1] - 1, st[2] - 1));
      const p = eraOf(prevDay.getUTCFullYear(), prevDay.getUTCMonth() + 1, prevDay.getUTCDate());
      if (p) out.note = `${st[1]}月${st[2]}日より前は${fmtW(p[0], p[2])}です`;
    }
    return out;
  }
  out.note = "日付として読めません";
  return out;
}
if (typeof module !== "undefined") module.exports = { convert };
