# GAS 6分の壁 分割テンプレート

![](../docs/assets/og/gas-6min-splitter.png)

GAS（Google Apps Script）の「実行時間の上限（6分）を超えました」を避けるためのコードを書き出します。
シートの行を1行ずつ処理し、時間が来たら**続きの行番号を覚えて止まり、数分後に自動で再開**します。
Excelマクロ（VBA）から移した長いループの置き換えに使えます。

- ブラウザで作る: https://us-account.github.io/office-tools-jp/gas-6min-splitter/
- コマンドで作る（Python 3.8 以上・標準ライブラリだけ）:

```sh
python gas_6min_splitter.py --name updateAll --sheet 明細 --start 2 -o code.gs
```

## 仕組み

- 範囲をまとめて読み（getValues）、まとめて書く（setValues）。1セルずつより大幅に速い。
- 経過時間が `--limit` 分を超えたら止め、次の行番号をスクリプトプロパティに保存。
- `--wait` 分後に動く時間主導型トリガーを1つだけ作り、最後の行まで終わったら消す。

## 注意

処理した行は値で書き戻すので、数式の入った列も値に変わります。数式の列がある時は、書き戻す範囲を値の列だけにしてください。

## 長いマクロをまとめて移すなら

6分の壁の分け方、速くする書き方、つまずき20例を1冊にまとめています:
[Excelマクロ（VBA）をGoogleスプレッドシート（GAS）に移す実務ガイド（Zenn・500円）](https://zenn.dev/us_tool/books/vba-to-gas-guide?utm_source=github&utm_medium=readme&utm_campaign=gas6min)
／ 書き換えを頼みたい: [GAS・Excelマクロを修正します（ココナラ）](https://coconala.com/services/4463980)
