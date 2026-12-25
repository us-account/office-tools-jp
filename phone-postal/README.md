# 電話番号・郵便番号 そろえ｜名簿の全角・ハイフンのばらつきをまとめて直す

![](../docs/assets/og/phone-postal.png)

名簿の電話番号が「０３（1234）5678」「090 1234 5678」「+81 3-…」とばらばら、を列ごと貼るだけでそろえられます。
名簿・取引先一覧を整える事務の方へ。**無料・登録なし・列を貼るだけ**。

- 手作業の時: 1件ずつ全角を直し、市外局番の長さを調べてハイフンを入れ直す
- 使った後: 列を貼ると「03-1234-5678」「123-4567」にそろい、そのままExcelに貼り戻せる

✔ 市外局番の長さ（03・045・0465・04992 など）に合わせて区切る  
✔ 全角数字・ー − ‐・括弧・空白・+81・〒 を直す  
✔ 桁数が合わない・0が抜けている番号は「要確認」で理由つき  
- ブラウザで使う: https://us-account.github.io/office-tools-jp/phone-postal/
- コマンドで使う（Python 3.8 以上・標準ライブラリだけ）:

```sh
python phone_postal.py samples/list.txt
python phone_postal.py 列.txt --mode postal --nosep
python phone_postal.py 列.txt --csv > result.csv
```

## 判定

| 判定 | 例 |
|---|---|
| 直した | `０３－１２３４－５６７８` → `03-1234-5678`、`+81 (0)3 1234 5678` → `03-1234-5678`、`〒１００ー０００１` → `100-0001` |
| そのまま | すでに正しい形 |
| 要確認 | 桁数が違う（`045-123-456`）、0が抜けている（`312345678`）、内線つき（`03-1234-5678 内線12`） |

電話番号の区切り方は、Google の [libphonenumber](https://github.com/google/libphonenumber)（Apache License 2.0、Copyright (C) 2009 The Libphonenumber Authors）の `PhoneNumberMetadata.xml` から日本の国内向けの区切り方だけを `make_rules.py` で取り出した物です（`rules.json`、2026年12月25日取得）。
番号が実際に使われているか、郵便番号が実在するかは調べません。

## 名簿をもっと楽にするなら

- 同じ相手が2行ある名簿は [取引先・名簿の重複チェッカー](../name-dedupe/) で
- 2つの表の違いを毎回探しているなら: [ExcelとCSVの差分を自動で洗い出します（ココナラ）](https://coconala.com/services/4462066?utm_source=github&utm_medium=readme&utm_campaign=phonepostal)
