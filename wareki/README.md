# 和暦⇔西暦 一括変換｜Excelの令和・平成・R6.4.1が混ざった日付をそろえる

![](../docs/assets/og/wareki.png)

「R6.4.1」「平成31年4月30日」「20240401」が混ざった日付の列が、貼るだけで同じ形にそろいます。
書類やExcelで和暦と西暦が混ざって困っている方へ。**無料・登録なし・ブラウザで貼るだけ**。

- 手作業の時: 1件ずつ元号を調べて手で打ち直す
- 使った後: 西暦・和暦・略号の3列がそろって出る

✔ 混ざった形式をまとめて変換  
✔ 平成31年5月1日などの誤りも指摘  
✔ 結果をExcelにそのまま貼り戻せる  
- ブラウザで使う（Excelの列を貼るだけ・どこにも送りません）: https://us-account.github.io/office-tools-jp/wareki/
- コマンドで使う（Python 3.8 以上・標準ライブラリだけ）:

```sh
python wareki_convert.py 日付.txt               # 1行に1つ
python wareki_convert.py 日付.txt --csv 結果.csv
```

元号の始まり: 令和 2019/5/1、平成 1989/1/8、昭和 1926/12/25、大正 1912/7/30、明治 1868/1/25（明治元年=1868年として数える）。
試験の例は [docs/wareki/cases.json](../docs/wareki/cases.json) にあり、Python版とブラウザ版の両方で同じ結果になることを確かめています。

## Excelの数式や書式も直したいときは

- [Excel・エクセルの数式エラー1か所を直します（ココナラ）](https://coconala.com/services/4478748)
- [Excel・GASを月額で見守り小さな直しをします（ココナラ）](https://coconala.com/services/4545755)
