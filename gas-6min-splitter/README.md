# GAS 6分の壁 分割テンプレート｜スプレッドシートの長い処理を続きから自動再開

![](../docs/assets/og/gas-6min-splitter.png)

GASの「実行時間の上限（6分）を超えました」で止まる処理が、続きから自動で最後まで動きます。
Excelマクロを移したら長いループが止まった方へ。**無料・登録なし・シート名を入れるだけでコードができる**。

- 手作業の時: 止まった行を探して、範囲を変えて何度も手で実行し直す
- 使った後: 5分で区切って行番号を覚え、1分後に続きから自動で再開

✔ コピペで動くGASを書き出し  
✔ まとめて読み書きして速い  
✔ 終わったらトリガーを自動で片づけ  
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
