// Excelの一覧から全銀形式（総合振込・給与・賞与）のファイルを作る。ブラウザ版とテストで共用。
(function (root) {
  const F = "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォャュョッヮヰヱ";
  const H = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜｦﾝｱｲｳｴｵﾔﾕﾖﾂﾜｲｴ";
  const DK = "ガギグゲゴザジズゼゾダヂヅデドバビブベボ", DKB = "カキクケコサシスセソタチツテトハヒフヘホ";
  const HK = "パピプペポ", HKB = "ハヒフヘホ";
  const HSMALL = "ｧｨｩｪｫｬｭｮｯ", HBIG = "ｱｲｳｴｵﾔﾕﾖﾂ";
  const SYM = { "（": "(", "）": ")", "(": "(", ")": ")", "．": ".", ".": ".", "・": ".", "･": ".", "，": ",", ",": ",", "、": ",", "－": "-", "-": "-", "ー": "-", "ｰ": "-", "‐": "-", "―": "-", "／": "/", "/": "/", "「": "｢", "」": "｣", "｢": "｢", "｣": "｣", "￥": "\\", "¥": "\\", "　": " ", " ": " " };
  // 1文字ずつ全銀で使える半角に直す。直せない文字は bad に入れる
  function kana(s) {
    let out = "", bad = [];
    for (let ch of String(s)) {
      let c = ch.codePointAt(0);
      if (c >= 0x3041 && c <= 0x3096) { ch = String.fromCodePoint(c + 0x60); c += 0x60; }
      if (c >= 0xff01 && c <= 0xff5e && !SYM[ch]) { ch = String.fromCodePoint(c - 0xfee0); c -= 0xfee0; }
      let i;
      if (/[0-9A-Z]/.test(ch)) out += ch;
      else if (/[a-z]/.test(ch)) out += ch.toUpperCase();
      else if (SYM[ch] !== undefined) out += SYM[ch];
      else if ((i = F.indexOf(ch)) >= 0) out += H[i];
      else if ((i = DK.indexOf(ch)) >= 0) out += H[F.indexOf(DKB[i])] + "ﾞ";
      else if ((i = HK.indexOf(ch)) >= 0) out += H[F.indexOf(HKB[i])] + "ﾟ";
      else if (ch === "ヴ") out += "ｳﾞ";
      else if ((i = HSMALL.indexOf(ch)) >= 0) out += HBIG[i];
      else if (c >= 0xff66 && c <= 0xff9f) out += ch;
      else bad.push(ch);
    }
    return { text: out, bad: bad };
  }
  function digits(s) {
    return String(s).replace(/[０-９]/g, d => String.fromCharCode(d.charCodeAt(0) - 0xfee0)).replace(/[,，¥￥円\s]/g, "");
  }
  const SHU = { "1": "1", "普通": "1", "2": "2", "当座": "2", "4": "4", "貯蓄": "4", "9": "9", "その他": "9" };
  const padR = (s, n) => (s + " ".repeat(n)).slice(0, n);
  const num = (s, n) => s.padStart(n, "0");
  // 設定と一覧（タブ区切り）から、レコードの文字列の配列と問題の一覧を返す
  function make(conf, table) {
    const errs = [], recs = [];
    const err = (row, msg) => errs.push({ row: row, msg: msg });
    const kind = conf.kind || "21";
    const nm = kana(conf.name || "");
    if (!/^\d{1,10}$/.test(digits(conf.code || ""))) err(0, "依頼人コードは数字10桁まで（銀行から指定された番号）");
    if (!nm.text.trim()) err(0, "依頼人名（カナ）を入れてください");
    if (nm.bad.length) err(0, "依頼人名に使えない文字: " + nm.bad.join(""));
    if (nm.text.length > 40) err(0, "依頼人名が40文字を超えています");
    const md = digits(conf.date || "");
    if (!/^(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])$/.test(md)) err(0, "振込指定日は月日4桁（例: 1225）");
    const fb = digits(conf.bank || ""), fs = digits(conf.branch || ""), fa = digits(conf.account || ""), ft = SHU[String(conf.shumoku || "").trim()] || " ";
    if (fb && !/^\d{1,4}$/.test(fb)) err(0, "仕向の銀行番号は数字4桁");
    if (fs && !/^\d{1,3}$/.test(fs)) err(0, "仕向の支店番号は数字3桁");
    if (fa && !/^\d{1,7}$/.test(fa)) err(0, "依頼人の口座番号は数字7桁まで");
    recs.push("1" + kind + "0" + num(digits(conf.code || ""), 10) + padR(nm.text, 40) + md + (fb ? num(fb, 4) : "    ") + padR("", 15) + (fs ? num(fs, 3) : "   ") + padR("", 15) + ft + (fa ? num(fa, 7) : "       ") + padR("", 17));
    let cnt = 0, sum = 0;
    String(table || "").split(/\r?\n/).forEach((line, i) => {
      if (!line.trim()) return;
      const c = line.split("\t").map(x => x.trim());
      const row = i + 1;
      const amt = digits(c[5] || "");
      if (i === 0 && !/^\d+$/.test(amt)) return; // 見出しの行
      const b = digits(c[0] || ""), br = digits(c[1] || ""), sh = SHU[c[2] || ""], ac = digits(c[3] || ""), n = kana(c[4] || "");
      const bn = kana(c[6] || ""), brn = kana(c[7] || "");
      const before = errs.length;
      if (!/^\d{1,4}$/.test(b)) err(row, "銀行番号は数字4桁");
      if (!/^\d{1,3}$/.test(br)) err(row, "支店番号は数字3桁");
      if (!sh) err(row, "預金種目は 普通・当座・貯蓄 か 1・2・4");
      if (!/^\d{1,7}$/.test(ac)) err(row, "口座番号は数字7桁まで");
      if (!n.text.trim()) err(row, "受取人名（カナ）が空です");
      if (n.bad.length) err(row, "受取人名に使えない文字: " + n.bad.join("") + "（漢字はカナで。株式会社は ｶ) のように）");
      if (n.text.length > 30) err(row, "受取人名が30文字を超えています（" + n.text.length + "文字）");
      if (bn.bad.length || brn.bad.length) err(row, "銀行名・支店名に使えない文字: " + bn.bad.concat(brn.bad).join(""));
      if (!/^\d{1,10}$/.test(amt) || +amt === 0) err(row, "金額は1円以上の数字（10桁まで）");
      if (errs.length > before) return;
      cnt++; sum += +amt;
      recs.push("2" + num(b, 4) + padR(bn.text, 15) + num(br, 3) + padR(brn.text, 15) + "    " + sh + num(ac, 7) + padR(n.text, 30) + num(amt, 10) + " " + padR("", 10) + padR("", 10) + " " + " " + padR("", 7));
    });
    if (!cnt) err(0, "振込の行がありません");
    recs.push("8" + num(String(cnt), 6) + num(String(sum), 12) + padR("", 101));
    recs.push("9" + padR("", 119));
    return { records: recs, errors: errs, count: cnt, amount: sum };
  }
  // 半角だけの文字列を Shift_JIS のバイトにする（ASCII はそのまま、半角カナは 0xA1〜0xDF）
  function toBytes(recs, nl) {
    const out = [];
    recs.forEach(r => {
      for (const ch of r) { const c = ch.charCodeAt(0); out.push(c >= 0xff61 && c <= 0xff9f ? c - 0xff61 + 0xa1 : c); }
      if (nl) out.push(0x0d, 0x0a);
    });
    return Uint8Array.from(out);
  }
  const api = { kana: kana, make: make, toBytes: toBytes };
  if (typeof module !== "undefined") module.exports = api; else root.ZenginMake = api;
})(this);
