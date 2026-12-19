// ブラウザ版（docs/vba-extract/extract.js）で、引数のファイルから取り出した結果を JSON で出す（テスト用）
const path = require("path"), fs = require("fs"), zlib = require("zlib");
const X = require(path.resolve(process.argv[2], "extract.js"));
X.extract(new Uint8Array(fs.readFileSync(process.argv[3])), b => Promise.resolve(new Uint8Array(zlib.inflateRawSync(b))))
  .then(m => console.log(JSON.stringify(m))).catch(e => { console.log(JSON.stringify({ error: e.message })); });
