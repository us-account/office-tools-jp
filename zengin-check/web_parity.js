// ブラウザ版（docs/zengin-check/check.js）で、標準入力の16進のファイル群を判定してコードを出す（テスト用）
const path = require("path"), fs = require("fs");
const D = process.argv[2];
const C = require(path.resolve(D, "check.js"));
const S = JSON.parse(fs.readFileSync(path.join(D, "spec.json"), "utf8"));
const list = JSON.parse(fs.readFileSync(0, "utf8"));
console.log(JSON.stringify(list.map(h => C.check(Uint8Array.from(Buffer.from(h, "hex")), S).issues.map(x => x.rec + ":" + x.code))));
