# office-tools-jp — Excel・GASの小さな無料ツール集

![Excel・GASの面倒を無料で片づける](docs/assets/og/repo.png)

Excelやスプレッドシートの「毎回手でやっている確認・変換」が、貼るだけで終わります。
事務・経理・社内のExcel担当の方へ。**無料・登録なし・ブラウザで貼るだけ**（入力はどこにも送りません）。

- 手作業の時: 取引先一覧を1行ずつ目で見て、(株)と株式会社の重複やT番号の打ち間違いを探す
- 使った後: 一覧を貼ると、怪しい行だけが表で出る

✔ ブラウザ版とPython版の両方  
✔ インストール不要（Pythonは標準ライブラリだけ）  
✔ MITライセンスで業務に自由に使える  
| ツール | できること | すぐ使う |
|---|---|---|
| [電話番号・郵便番号 そろえ](phone-postal/) | 名簿の電話番号・郵便番号の列を貼ると、全角・ハイフンの種類・括弧・+81 を直して「03-1234-5678」「123-4567」にそろえます（市外局番の長さも自動） | [ブラウザで使う](https://us-account.github.io/office-tools-jp/phone-postal/) |
| [VBA引き継ぎ書メーカー](vba-handover/) | .xlsm などを入れると、モジュール・プロシージャ・呼び出し関係・外部参照・ボタンの登録を一覧にし、引き継ぎ書（Markdown・CSV）を保存できます。通信なし | [ブラウザで使う](https://us-account.github.io/office-tools-jp/vba-handover/) |
| [GASの権限・トリガー 一覧チェック](gas-scope-check/) | GASのコードを貼ると、許可画面で聞かれる権限（Gmail全体・ドライブ全体など）と、onEdit・時間トリガーのつまずき（単純トリガーでメール不可・everyMinutes の値・二重登録）を一覧にします | [ブラウザで使う](https://us-account.github.io/office-tools-jp/gas-scope-check/) |
| [Excelマクロ（VBA）取り出し](vba-extract/) | .xlsm などから、マクロを開かず・実行せずにVBAのコードを全モジュール分取り出します | [ブラウザで使う](https://us-account.github.io/office-tools-jp/vba-extract/) |
| [Excelから全銀形式の振込ファイル作成](zengin-make/) | 振込先の一覧を貼ると、受取人名を半角カナに直して全銀形式（総合振込・給与・賞与）のファイルを作ります | [ブラウザで使う](https://us-account.github.io/office-tools-jp/zengin-make/) |
| [全銀形式 振込データ チェッカー](zengin-check/) | 振込ファイル（総合振込・給与・賞与）の120バイトのずれ・小さいカナ・英小文字・全角・合計のずれを、銀行に出す前に一覧にします | [ブラウザで使う](https://us-account.github.io/office-tools-jp/zengin-check/) |
| [Excel関数→スプレッドシート 互換チェック](excel-func-checker/) | Excelの数式を貼ると、スプレッドシートに無い関数・引数が違う関数・別ブック参照と、代わりの関数を一覧にします | [ブラウザで使う](https://us-account.github.io/office-tools-jp/excel-func-checker/) |
| [Googleフォーム 回答通知メール](form-notify/) | フォームに回答が来たら、回答の中身つきですぐメールが届くGASを作ります（「至急」の時だけ等の条件つきも可） | [ブラウザで作る](https://us-account.github.io/office-tools-jp/form-notify/) |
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

MIT。業務で自由に使って構いません。作った人: Us.Tool（note: [SmallApp Lab](https://note.com/smallapplab?utm_source=github&utm_medium=readme&utm_campaign=maker)）
