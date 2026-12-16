// ブラウザ版（docs/excel-func-checker/check.js）で cases.json を判定し、結果を JSON で出す（テスト用）
const path = require("path"), fs = require("fs");
const D = process.argv[2];
const C = require(path.resolve(D, "check.js"));
const R = JSON.parse(fs.readFileSync(path.join(D, "rules.json"), "utf8"));
const cases = JSON.parse(fs.readFileSync(path.join(D, "cases.json"), "utf8"));
console.log(JSON.stringify(cases.map(c => C.checkFormula(c.f, R).map(h => h.level + ":" + h.name))));
