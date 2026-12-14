# 取引先・名簿の重複チェッカー

![](../docs/assets/og/name-dedupe.png)

取引先マスターや顧客名簿の「同じ相手が2行ある」を探します。次の違いは無視して比べます。

- 「株式会社」「(株)」「㈱」「有限会社」「合同会社」「Co., Ltd.」などの有無と位置
- 全角・半角、空白、ハイフンや中黒
- ひらがな・カタカナ
- 末尾の「御中」「様」「殿」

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
