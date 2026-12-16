# Excel関数→スプレッドシート 互換チェック｜動かない関数と代わりの関数が分かる

![](../docs/assets/og/excel-func-checker.png)

ExcelをGoogleスプレッドシートに移したら #NAME? だらけ、を移す前に防げます。
Excelのファイルをスプレッドシートへ移す担当の方へ。**無料・登録なし・数式を貼るだけ**。

- 手作業の時: 移した後に #NAME? のセルを1つずつ探し、関数を1個ずつ検索する
- 使った後: 数式を貼ると、動かない関数と代わりの関数（TEXTSPLIT→SPLIT など）が一覧で出る

✔ Google公式の関数一覧515個と照合  
✔ 引数の違いも指摘（SORTの-1など）  
✔ 別ブック参照・A1#・@も検出  
- ブラウザで使う: https://us-account.github.io/office-tools-jp/excel-func-checker/
- コマンドで使う（Python 3.8 以上・標準ライブラリだけ）:

```sh
python excel_func_check.py samples/formulas.txt
python excel_func_check.py formulas.txt --csv > result.csv
```

## 判定

| 判定 | 意味 | 例 |
|---|---|---|
| スプレッドシートに無い | そのままでは #NAME? になる。代わりの関数を出す | TEXTSPLIT・TEXTBEFORE・AGGREGATE・TAKE・SORTBY・PHONETIC・JIS・WEBSERVICE |
| 引数が違う | 同じ名前でも引数の意味が違い、結果が変わる | SORT の -1（降順）、IMAGE、REGEXEXTRACT の3番目以降 |
| 要確認 | 動くこともあるが結果が変わりやすい | TEXT の和暦書式、CELL、@、テーブル参照 |
| 一覧に無い名前 | 打ち間違い・LET/LAMBDAで付けた名前・アドインの関数 | — |

ほかのブックへの参照（`[売上.xlsx]Sheet1!A1`）とスピル範囲の参照（`A1#`）も「無い」として出します。
関数の一覧は [Googleスプレッドシートの関数リスト](https://support.google.com/docs/table/25273)（2026年12月16日時点）を元にしています（`rules.json`）。

## マクロ（VBA）もまとめて移すなら

関数の置き換え、VBA→GASの書き換え、つまずき20例を1冊にまとめています:
[Excelマクロ（VBA）をGoogleスプレッドシート（GAS）に移す実務ガイド（Zenn・500円）](https://zenn.dev/us_tool/books/vba-to-gas-guide?utm_source=github&utm_medium=readme&utm_campaign=excelfunc)
／ 数式のエラーを直してほしい: [Excelの数式エラー1か所を直します（ココナラ）](https://coconala.com/services/4478748)
／ マクロは [VBA→GAS 移行チェッカー](../vba-to-gas-checker/) で調べられます。
