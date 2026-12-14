# インボイス登録番号 一括チェッカー｜取引先一覧のT番号の打ち間違い・重複を確認

![](../docs/assets/og/invoice-number-checker.png)

取引先一覧のT番号（インボイス登録番号）の打ち間違いが、貼るだけで見つかります。
請求書・支払の取引先マスターを管理している方へ。**無料・登録なし・ブラウザで貼るだけ**。

- 手作業の時: 13桁の数字を1件ずつ目で見比べる
- 使った後: 桁数違い・T抜け・全角混じり・打ち間違いの疑い・重複が一覧に

✔ 国税庁の検査用数字で判定  
✔ そろえた番号をそのままコピー  
✔ Excelの表をそのまま貼れる  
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
