# office-tools-jp — 小さな業務ツール集

![Excel・GASの面倒を無料で片づける](docs/assets/og/repo.png)

Excel・Googleスプレッドシート・GASまわりの「ちょっと面倒」を片づける、小さな無料ツールを置いています。
どれもインストール不要か、Python の標準ライブラリだけで動きます。

| ツール | できること | すぐ使う |
|---|---|---|
| [和暦⇔西暦 一括変換](wareki/) | 令和・平成・R6.4.1・2024/4/1 などが混ざった日付の列を、西暦・和暦・略号にそろえます | [ブラウザで使う](https://us-account.github.io/office-tools-jp/wareki/) |
| [取引先・名簿の重複チェッカー](name-dedupe/) | 「株式会社」と「(株)」、全角半角、ひらがなカタカナの違いを無視して、同じ相手らしい行をまとめます | [ブラウザで使う](https://us-account.github.io/office-tools-jp/name-dedupe/) |
| [GAS 6分の壁 分割テンプレート](gas-6min-splitter/) | 6分で止まるGASを、続きの行を覚えて自動で再開する形にするコードを書き出します | [ブラウザで作る](https://us-account.github.io/office-tools-jp/gas-6min-splitter/) |
| [インボイス登録番号 一括チェッカー](invoice-number-checker/) | 取引先一覧の登録番号（T＋13桁）の桁数・Tの抜け・全角混じり・打ち間違い・重複を一覧にします | [ブラウザで使う](https://us-account.github.io/office-tools-jp/invoice-number-checker/) |
| [VBA→GAS 移行チェッカー](vba-to-gas-checker/) | Excelマクロ（VBA）を、Googleスプレッドシート（GAS）に移せない箇所・手間がかかる箇所を行番号つきで一覧にします | [ブラウザで使う](https://us-account.github.io/office-tools-jp/vba-to-gas-checker/) |

ツールは少しずつ増やしています。Star を付けておくと追加に気づけます。

## 関連する有料・無料のもの

- [Excelマクロ（VBA）をGoogleスプレッドシート（GAS）に移す実務ガイド（Zenn・500円）](https://zenn.dev/us_tool/books/vba-to-gas-guide?utm_source=github&utm_medium=readme&utm_campaign=office-tools-jp)
- [GAS 請求書テンプレート（BOOTH）](https://smallapplab.booth.pm/items/9036314?utm_source=github&utm_medium=readme&utm_campaign=office-tools-jp) ／ [Gmail下書きテンプレート（BOOTH）](https://smallapplab.booth.pm/items/9036341?utm_source=github&utm_medium=readme&utm_campaign=office-tools-jp) ／ [Excel 転記チェック表（BOOTH・無料）](https://smallapplab.booth.pm/items/9038802?utm_source=github&utm_medium=readme&utm_campaign=office-tools-jp)
- 自分のマクロを見てほしい・直してほしい: [Excel・GASの自動化を診断します](https://coconala.com/services/4461891) ／ [GAS・Excelマクロを修正します](https://coconala.com/services/4463980)（ココナラ）

## ライセンス

MIT。業務で自由に使って構いません。作成: Us.Tool
