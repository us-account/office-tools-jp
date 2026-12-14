# 取引先・名簿の重複チェッカー｜Excelの(株)・全角半角の表記ゆれを無視して名寄せ

![](../docs/assets/og/name-dedupe.png)

「株式会社 山田商事」と「(株)山田商事 御中」、同じ取引先が2行ある問題が、貼るだけで見つかります。
取引先マスター・顧客名簿・会員名簿を管理している方へ。**無料・登録なし・ブラウザで貼るだけ**。

- 手作業の時: 並べ替えて目で探すが、(株)や全角半角の違いで並びが離れて見落とす
- 使った後: 同じ相手らしい行が組になって一覧に

✔ (株)・㈱・株式会社の違いを無視  
✔ 全角半角・かなカナ・御中様を無視  
✔ 名前の列は自動で選ぶ  
- ブラウザで使う（Excelから貼るだけ・どこにも送りません）: https://us-account.github.io/office-tools-jp/name-dedupe/
- コマンドで使う（Python 3.8 以上・標準ライブラリだけ）:

```sh
python name_dedupe.py 取引先.csv                 # 名前の列は見出しから自動で選ぶ
python name_dedupe.py 取引先.csv --col 会社名 --csv 重複.csv
```

消す言葉は [rules.json](rules.json) で足せます。「同じ相手らしい」は表記からの目安なので、住所や電話番号でも確かめてからまとめてください。

## 集計や照合も楽にしたいときは

- 2つの表の違いを毎回探している: [ExcelとCSVの差分を自動で洗い出します（ココナラ）](https://coconala.com/services/4462066)
- 売上を取引先別・月別にまとめたい: [売上を貼るだけで「取引先×月」の集計表ができるExcel](https://coconala.com/contents_market/pictures/cmvv05jh602md6w0i35oruenn?utm_source=github&utm_medium=readme&utm_campaign=namededupe)
