# VBA→GAS 移行チェッカー｜Excelマクロをスプレッドシートに移せるか一発判定

![](../docs/assets/og/vba-to-gas-checker.png)

「このマクロ、GASに移せる？」を、コードを貼るだけで行番号つきで判定します。
Google Workspaceへの切り替えでマクロの移行を任された方へ。**無料・登録なし・ブラウザで貼るだけ**。

- 手作業の時: マクロを1行ずつ読んで、移せない書き方を探す
- 使った後: ✕（移せない）△（手間）○（そのまま）が行番号つきで一覧に

✔ 29種類の書き方を判定  
✔ GASでの書き換え方を1行ずつ表示  
✔ フォルダーごとの一括チェック（Python版）  
- ブラウザで使う（貼るだけ・コードは外に送られません）: https://us-account.github.io/office-tools-jp/vba-to-gas-checker/
- コマンドで使う（Python 3.8 以上・標準ライブラリだけ）: 下のとおり

## 使い方（コマンド）

1. Excelで Alt+F11 → 左のモジュールを右クリック →「ファイルのエクスポート」で .bas / .cls / .frm を書き出します。
2. 書き出したファイルかフォルダーを指定します。

```sh
python vba2gas_check.py Module1.bas
python vba2gas_check.py ./exported/ --md report.md   # フォルダーごと・Markdownで保存
python vba2gas_check.py ./exported/ --json           # 機械で読む用
```

## 見つける物（29種類）

| 判定 | 例 |
|---|---|
| ✕ 移せない・作り直し | `Declare`（Windows API）、Outlook・Word の操作、`Shell` / `SendKeys`、PC・共有フォルダーのファイル、直接印刷、ファイル選択画面、`BeforeClose` / `BeforeSave` |
| △ 手間がかかる | ユーザーフォーム、`OnTime`、イベント、PDF書き出し、XMLHTTP、ADODB、`On Error Resume Next`、`GoTo`、グラフ・図形、ピボット、別ブック、セルで使う関数（30秒の壁）、セルを1つずつ読み書きするループ |
| ○ 書き換えやすい | Dictionary、Format、文字列関数、MsgBox、Select / Activate、ScreenUpdating、WorksheetFunction、End(xlUp) |

判定の中身は [rules.json](rules.json) にあります。足りない書き方があれば Issue で教えてください。

## 出力の例

```
- ✕ 移せない・作り直し: 3 種類
- △ 移せるが手間がかかる: 2 種類
- ○ そのまま書き換えやすい: 6 種類
判定: 移せない箇所があります。移す前に、その部分の業務のやり方を見直すかを先に決めてください。
| ✕ | Outlookを操作している | 23 | Gmail（GmailApp.sendEmail / MailApp）に置き換えます。… |
```

## このあと書き換えるときに

書き換えの対応表・6分の壁の分け方・つまずき20例・社内のマクロをまとめて移す手順書を1冊にまとめています。
[Excelマクロ（VBA）をGoogleスプレッドシート（GAS）に移す実務ガイド（Zenn・500円）](https://zenn.dev/us_tool/books/vba-to-gas-guide?utm_source=github&utm_medium=readme&utm_campaign=vba2gas_checker)

書き換えそのものを頼みたい場合: [GAS・Excelマクロを修正します（ココナラ）](https://coconala.com/services/4463980)

## 注意

書き方から見た目安です。実際に動くかは、書き換えたあとに試して確かめてください。
