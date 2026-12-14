# 和暦⇔西暦 一括変換

![](../docs/assets/og/wareki.png)

「令和6年4月1日」「R6.4.1」「H31/4/30」「2024/4/1」「20240401」などが混ざった日付の列を、
**西暦（2024/04/01）・和暦（令和6年4月1日）・略号（R6.4.1）** の3つにそろえます。
「平成31年5月1日」（正しくは令和元年）や「2月30日」のような、ありえない日付も知らせます。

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
