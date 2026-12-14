# インボイス登録番号 一括チェッカー

![](../docs/assets/og/invoice-number-checker.png)

取引先の一覧に書かれた、適格請求書発行事業者の登録番号（T＋13桁）を1行ずつ確かめます。

- 桁数の間違い、先頭の T の抜け、全角・空白・ハイフンの混じり
- 法人番号の検査用数字（先頭1桁）と合わない番号（打ち間違いの可能性）
- 同じ番号が2回以上出ている所

そろえた番号を添えて一覧にするので、そのまま取引先マスターに戻せます。

- ブラウザで使う（貼るだけ・どこにも送りません）: https://us-account.github.io/office-tools-jp/invoice-number-checker/
- コマンドで使う（Python 3.8 以上・標準ライブラリだけ）:

```sh
python invoice_no_check.py 取引先.csv
python invoice_no_check.py 取引先.csv --csv 結果.csv   # Excelで開けるCSVで保存
```

## 注意

- 番号が実際に登録されているか（取り消し・失効を含む）は、国税庁の[適格請求書発行事業者公表サイト](https://www.invoice-kohyo.nta.go.jp/)で確かめてください。このツールは形だけを見ます。
- 検査用数字は[国税庁「法人番号の検査用数字」](https://www.houjin-bangou.nta.go.jp/documents/checkdigit.pdf)の計算です。個人事業者の番号は合わないことがあるため「要確認」として出します。

## 請求書づくりも楽にしたいときは

- [税率ごとの消費税を自動で計算する請求書（Excel・関数だけ）](https://coconala.com/contents_market/pictures/cmvuzo9dr02c9980i8tbvm7ay?utm_source=github&utm_medium=readme&utm_campaign=invoiceno)
- [請求書テンプレート（GAS・BOOTH）](https://smallapplab.booth.pm/items/9036314?utm_source=github&utm_medium=readme&utm_campaign=invoiceno)
- 自社の様式のまま自動にしたい: [事務の請求書作りをGAS自動化でボタン1つにします（ココナラ）](https://coconala.com/services/4461805)
