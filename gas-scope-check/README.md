# GASの権限・トリガー 一覧チェック｜許可画面の中身と、トリガーが動かない理由が分かる

![](../docs/assets/og/gas-scope-check.png)

GASを動かしたら許可画面に「Gmailのすべてのメールを読む・送る・消す」と出た、onEdit に書いたメールが届かない、を貼るだけで調べられます。
GASを書いた・引き継いだ方へ。**無料・登録なし・コードを貼るだけ**。

- 手作業の時: 許可画面の文言とリファレンスの Authorization 欄を1つずつ見比べ、トリガーの設定画面を開いて確かめる
- 使った後: コードを貼ると、聞かれる権限（とても広い物は赤）と狭める方法、トリガーごとのつまずきが一覧で出る

✔ Google公式リファレンスの権限（スコープ）と照合  
✔ 単純トリガーで使えない処理を、呼び出し先の関数までたどって指摘  
✔ appsscript.json の oauthScopes の不足・余分も比べられる  
- ブラウザで使う: https://us-account.github.io/office-tools-jp/gas-scope-check/
- コマンドで使う（Python 3.8 以上・標準ライブラリだけ）:

```sh
python gas_scope_check.py samples/sample.gs
python gas_scope_check.py コード.gs --manifest appsscript.json
python gas_scope_check.py コード.gs --json
```

直す所があると終了コード 1 を返します。

## 出す物

| 種類 | 例 |
|---|---|
| 権限（とても広い） | GmailApp → Gmail全体（送るだけなら MailApp で「送信だけ」に）、DriveApp → ドライブ全体（読むだけなら drive.readonly に） |
| 権限（ふつう・このファイルだけ） | SpreadsheetApp → `/** @OnlyCurrentDoc */` で「このファイルだけ」に狭まるか、openById があって狭められないか |
| 単純トリガー | onEdit・onOpen から（呼んだ先の関数も含めて）メール・外部接続・ほかのファイルを使っていて止まる |
| インストール型トリガー | everyMinutes が 1・5・10・15・30 以外、atHour に everyDays が無い、.create() が無い、関数名の打ち間違い、onEdit という名前で二重に動く |
| ほか | トリガーを作るのに消す処理が無い（2回実行で二重）、高度なサービスを使っている |

権限と制限は、Google の [Apps Script リファレンス](https://developers.google.com/apps-script/reference)の各クラスの Authorization 欄、[Simple triggers](https://developers.google.com/apps-script/guides/triggers)、[Quotas](https://developers.google.com/apps-script/guides/services/quotas)（2026年12月21日時点）を元にしています（`rules.json`）。
コードの読み方は簡単な物で、`const g = GmailApp` のように変数に入れた後の呼び出しは見落とすことがあります。

## マクロ（VBA）から移したGASなら

VBA→GASの書き換え、トリガー・権限のつまずきをまとめた1冊があります:
[Excelマクロ（VBA）をGoogleスプレッドシート（GAS）に移す実務ガイド（Zenn・500円）](https://zenn.dev/us_tool/books/vba-to-gas-guide?utm_source=github&utm_medium=readme&utm_campaign=gasscope)
／ 動かないGASを直してほしい: [GAS・Excelマクロを修正します（ココナラ）](https://coconala.com/services/4463980?utm_source=github&utm_medium=readme&utm_campaign=gasscope)
／ 移す前の確認は [VBA→GAS 移行チェッカー](../vba-to-gas-checker/) で。
