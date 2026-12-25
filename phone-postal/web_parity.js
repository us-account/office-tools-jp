// ブラウザ版（docs/phone-postal/fix.js）で cases.json を判定し、結果を JSON で出す（テスト用）
const path = require("path"), fs = require("fs");
const D = process.argv[2];
const F = require(path.resolve(D, "fix.js"));
const R = JSON.parse(fs.readFileSync(path.join(D, "rules.json"), "utf8"));
const cases = JSON.parse(fs.readFileSync(path.join(D, "cases.json"), "utf8"));
console.log(JSON.stringify(cases.map(c => { const r = F.fixOne(c.v, c.mode, R, c.sep === undefined ? "-" : c.sep); return [r.status, r.out]; })));
