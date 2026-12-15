# Googleフォーム 回答通知メール｜回答が来たらすぐ中身つきで届くGAS

![](../docs/assets/og/form-notify.png)

Googleフォームの問い合わせ・申し込みに、翌日まで気づかないことが無くなります。
フォームで受付をしている事務・小さなお店の方へ。**無料・登録なし・宛先を入れて貼るだけ**。

- 手作業の時: 回答の表を1日に何度も開いて、新しい行が増えていないか目で見る
- 使った後: 回答が来た瞬間に、全項目の中身つきメールが届く

✔ 件名に {お名前} などを差し込み  
✔ 「至急」の時だけ等の条件つき  
✔ 返信するとそのまま回答者へ  
- ブラウザで作る: https://us-account.github.io/office-tools-jp/form-notify/
- コマンドで作る（Python 3.8 以上・標準ライブラリだけ）:

```sh
python form_notify.py --to you@example.com --subject "【問い合わせ】{お名前}様" --reply-to メールアドレス -o code.gs
python form_notify.py --to a@example.com,b@example.com --only-field 種類 --only-includes 至急 -o code.gs
```

## 使い方

1. フォームの「回答」タブ →「スプレッドシートにリンク」で回答先の表を作る。
2. その表で「拡張機能 → Apps Script」を開き、作ったコードを貼って保存。
3. `setupNotify` を1回だけ実行して権限を許可する。次の回答から自動でメールが届きます。止める時は `removeNotify`。

## 注意

- 項目名はフォームの質問文と1文字も違わずに入れてください。
- 無料のGoogleアカウントでは、1日に送れるメールの宛先は100件までです。

## 集計や表への転記もまとめて自動にするなら

回答の自動集計・別シートへの転記・担当者ごとの振り分けまで作ります:
[GASでGoogleフォームを自動集計・通知します（ココナラ）](https://coconala.com/services/4463984)
／ 作った後の小さな直しを月額で: [Excel・GASを月額で見守り小さな直しをします（ココナラ）](https://coconala.com/services/4545755)
／ GASの書き方を1冊で: [Excelマクロ（VBA）をGoogleスプレッドシート（GAS）に移す実務ガイド（Zenn・500円）](https://zenn.dev/us_tool/books/vba-to-gas-guide?utm_source=github&utm_medium=readme&utm_campaign=formnotify)
