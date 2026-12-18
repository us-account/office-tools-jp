// ブラウザ版（docs/zengin-make/make.js）で cases.json を処理し、結果を JSON で出す（テスト用）
const path = require("path"), fs = require("fs");
const D = process.argv[2];
const M = require(path.resolve(D, "make.js"));
const C = JSON.parse(fs.readFileSync(path.join(D, "cases.json"), "utf8"));
console.log(JSON.stringify({
  kana: C.kana.map(k => { const r = M.kana(k[0]); return [r.text, r.bad.join("")]; }),
  make: C.make.map(c => { const r = M.make(c.conf, c.table); return { hex: Buffer.from(M.toBytes(r.records, true)).toString("hex"), errors: r.errors.map(e => e.row), count: r.count, amount: r.amount }; })
}));
