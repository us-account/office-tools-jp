// 全銀形式（総合振込・給与・賞与）の振込データ チェック。ブラウザ版とテストで共用。項目の定義は spec.json。
(function (root) {
  const SYM = new Set([0x20, 0x28, 0x29, 0x2c, 0x2d, 0x2e, 0x2f, 0x5c, 0xa2, 0xa3]);
  const isLead = b => (b >= 0x81 && b <= 0x9f) || (b >= 0xe0 && b <= 0xfc);
  const isDigit = b => b >= 0x30 && b <= 0x39;
  const allSp = a => a.every(b => b === 0x20);
  function records(bytes) {
    let b = Array.from(bytes);
    while (b.length && (b[b.length - 1] === 0x1a)) b.pop();
    const out = [];
    if (b.includes(0x0a) || b.includes(0x0d)) {
      let cur = [];
      for (let i = 0; i < b.length; i++) {
        if (b[i] === 0x0d || b[i] === 0x0a) { if (b[i] === 0x0d && b[i + 1] === 0x0a) i++; out.push(cur); cur = []; }
        else cur.push(b[i]);
      }
      if (cur.length) out.push(cur);
      while (out.length && out[out.length - 1].length === 0) out.pop();
    } else {
      for (let i = 0; i < b.length; i += 120) out.push(b.slice(i, i + 120));
    }
    return out;
  }
  // 名前の欄の文字を調べる。見つかった問題を [code, 位置, 説明] で返す
  function chars(a, S) {
    const res = [];
    for (let i = 0; i < a.length; i++) {
      const c = a[i];
      if (isLead(c)) { res.push(["char_zenkaku", i, "全角文字（漢字・全角カナ・全角英数）は使えない。半角カナ・半角英数に"]); i++; continue; }
      if (isDigit(c) || (c >= 0x41 && c <= 0x5a) || SYM.has(c) || c === 0xa6 || (c >= 0xb1 && c <= 0xdf)) continue;
      if (c >= 0x61 && c <= 0x7a) res.push(["char_lower", i, "英小文字は使えない。大文字に"]);
      else if (c >= 0xa7 && c <= 0xaf) { const k = String.fromCharCode(0xff61 + c - 0xa1); res.push(["char_small", i, "小さいカナ「" + k + "」は使えない。「" + S.small_kana[k] + "」に"]); }
      else if (c === 0xb0) res.push(["char_long", i, "長音「ｰ」は金融機関によって使えない。「-」にするか確かめる"]);
      else if (c === 0xa5) res.push(["char_dot", i, "中黒「･」は使えない。「.」に"]);
      else res.push(["char_bad", i, "使えない記号（0x" + c.toString(16).toUpperCase() + "）。使えるのは ( ) . - / , ¥ ｢ ｣ とスペース"]);
    }
    const seen = new Set();
    return res.filter(x => !seen.has(x[0]) && seen.add(x[0]));  // 同じ欄の同じ種類の問題は1つにまとめる
  }
  function check(bytes, S) {
    const recs = records(bytes), issues = [];
    const add = (rec, level, field, code, msg) => issues.push({ rec: rec, level: level, field: field, code: code, msg: msg });
    let state = "start", cnt = 0, sum = 0, total = { count: 0, amount: 0, groups: 0 };
    recs.forEach((r, idx) => {
      const n = idx + 1, t = String.fromCharCode(r[0] || 0x20);
      if (r.length !== 120) add(n, "ng", "レコード", "len", "長さが " + r.length + " バイト（120 バイトでないといけない。全角や余分な空白が混ざっていないか）");
      const ok = { start: "1", "1": "28", "2": "28", "8": "19", "9": "" }[state];
      if (!S.records[t]) { add(n, "ng", "データ区分", "order", "先頭が 1・2・8・9 のどれでもない"); return; }
      if (!ok.includes(t)) add(n, "ng", "データ区分", "order", "並びが違う（ヘッダー1→データ2…→トレーラ8→エンド9 の順）");
      state = t;
      if (t === "1") { cnt = 0; sum = 0; total.groups++; }
      if (t === "2") { cnt++; total.count++; }
      const edi = t === "2" && r[112] === 0x59;
      S.records[t].forEach(f => {
        const a = r.slice(f.start, f.start + f.len), s = a.map(x => String.fromCharCode(x)).join("");
        if (a.length < f.len) return;
        const digits = a.every(isDigit), sp = allSp(a);
        switch (f.type) {
          case "KIND": if (!S.kinds[s]) add(n, "ng", f.name, "kind", "「" + s + "」は 21（総合）・11（給与）・12（賞与）のどれでもない"); break;
          case "N": if (!digits) add(n, "ng", f.name, "digit", "半角数字だけで、桁を0で埋める"); break;
          case "N?": if (!digits && !sp) add(n, "ng", f.name, "digit", "半角数字か、全部スペースに"); break;
          case "MMDD": { const m = +s.slice(0, 2), d = +s.slice(2); if (!digits || m < 1 || m > 12 || d < 1 || d > 31) add(n, "ng", f.name, "date", "月日4桁（MMDD）になっていない"); break; }
          case "SHUMOKU": if (!S.shumoku[s]) add(n, "ng", f.name, "shumoku", "1（普通）・2（当座）・4（貯蓄）・9（その他）のどれか"); break;
          case "SHUMOKU?": if (!S.shumoku[s] && !sp) add(n, "ng", f.name, "shumoku", "1（普通）・2（当座）・4（貯蓄）・9（その他）か、スペース"); break;
          case "AMOUNT": if (!digits) add(n, "ng", f.name, "digit", "半角数字10桁（右詰め・0埋め）"); else if (+s === 0) add(n, "ng", f.name, "amount", "金額が0円"); else { sum += +s; total.amount += +s; } break;
          case "CUST": if (edi) chars(a, S).forEach(x => add(n, x[0] === "char_long" ? "check" : "ng", f.name, x[0], x[2])); else if (!digits && !sp) add(n, "ng", f.name, "digit", "半角数字か、全部スペースに（文字を入れるなら識別表示を Y に）"); break;
          case "EDI": if (s !== "Y" && s !== " ") add(n, "ng", f.name, "edi", "Y かスペース"); break;
          case "X?": if (!sp && !/^[0-9A-Z]$/.test(s)) add(n, "ng", f.name, "digit", "半角英数字1字かスペース"); break;
          case "K": case "K?":
            if (f.type === "K" && sp) add(n, "ng", f.name, "empty", "空になっている");
            chars(a, S).forEach(x => add(n, x[0] === "char_long" ? "check" : "ng", f.name, x[0], x[2]));
            break;
          case "S": if (!sp) add(n, "check", f.name, "space", "空き欄にスペース以外が入っている（ずれていないか）"); break;
        }
      });
      if (t === "8" && r.length >= 19) {
        const num = a => a.every(isDigit) ? +String.fromCharCode(...a) : -1, c = num(r.slice(1, 7)), m = num(r.slice(7, 19));
        if (c !== cnt) add(n, "ng", "合計件数", "total_count", "合計件数 " + c + " と、データの件数 " + cnt + " が合わない");
        if (m !== sum) add(n, "ng", "合計金額", "total_amount", "合計金額 " + m + " と、データの合計 " + sum + " が合わない");
      }
    });
    if (recs.length && state !== "9") add(recs.length, "ng", "エンド", "no_end", "最後がエンドレコード（9）で終わっていない");
    return { records: recs.length, issues: issues, total: total };
  }
  const api = { check: check, records: records };
  if (typeof module !== "undefined") module.exports = api; else root.ZenginCheck = api;
})(this);
