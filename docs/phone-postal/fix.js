// 電話番号・郵便番号 そろえ（ブラウザ版とテストで共用）。区切り方は rules.json（libphonenumber 由来）。
// Python 版（phone-postal/phone_postal.py）と同じ結果にそろえている。
(function (root) {
  const digits = s => s.replace(/[^0-9]/g, "");
  function phone(d, R, sep) {
    if (!d.startsWith("0")) return { status: "check", note: "0から始まっていません（市外局番の0が抜けている？）" };
    if (d.length !== 10 && d.length !== 11) return { status: "check", note: "桁数が" + d.length + "桁です（固定電話・0120は10桁、携帯・050・0800は11桁）" };
    const nsn = d.slice(1);
    for (const f of R.formats) {
      const m = new RegExp("^(?:" + f.pattern + ")$").exec(nsn);
      if (!m || !new RegExp("^(?:" + f.leading + ")").test(nsn)) continue;
      return { status: "ok", out: ["0" + m[1], m[2], m[3]].join(sep) };
    }
    return { status: "check", note: "この局番の区切り方が見つかりません（番号を確かめてください）" };
  }
  function fixOne(raw, mode, R, sep) {
    const v = raw.trim();
    if (!v) return { kind: "", status: "empty", out: "", note: "" };
    const n = v.normalize("NFKC");
    if (/内線|ext|#|[0-9]\s*x\s*[0-9]/i.test(n)) return { kind: "phone", status: "check", out: v, note: "内線などが付いているので、そのままにしました" };
    let d;
    if (/^\+\s*81/.test(n)) { const rest = digits(n.replace(/^\+\s*81/, "")); d = rest.startsWith("0") ? rest : "0" + rest; }
    else d = digits(n);
    const kind = mode === "auto" ? (/〒/.test(n) || d.length === 7 ? "postal" : "phone") : mode;
    let r;
    if (kind === "postal") {
      r = d.length === 7 ? { status: "ok", out: d.slice(0, 3) + sep + d.slice(3) } : { status: "check", note: "郵便番号は7桁です（" + d.length + "桁）" };
    } else r = phone(d, R, sep);
    if (r.status === "check") return { kind: kind, status: "check", out: v, note: r.note };
    return { kind: kind, status: r.out === v ? "ok" : "fixed", out: r.out, note: "" };
  }
  function fixAll(text, mode, R, sep) {
    const lines = text.replace(/\r\n?/g, "\n").replace(/\n$/, "").split("\n");
    return lines.map((l, i) => Object.assign({ line: i + 1, raw: l }, fixOne(l, mode, R, sep)));
  }
  const api = { fixOne: fixOne, fixAll: fixAll };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.PhonePostal = api;
})(this);
